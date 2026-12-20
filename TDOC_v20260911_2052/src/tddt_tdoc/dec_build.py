"""Source builds and FMI inspection using the existing package CMake projects."""
from datetime import datetime,timezone
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
import uuid
from zipfile import ZipFile,ZIP_DEFLATED

from .dec_fmi import file_hash


def load_registry(cfg):
    p=cfg.package_root/str(cfg.get('architecture.registry','configs/dec_registry.json'))
    return json.loads(p.read_text())


def source_identity(root):
    root=Path(root);out={}
    for p in sorted(root.rglob('*')):
        rel=p.relative_to(root)
        if any(s in rel.parts for s in ('build','results','reports','bin','.git','__pycache__')):continue
        if p.is_file() and (p.suffix in ('.cpp','.c','.h','.hpp','.cmake','.xml','.cfg','.yaml','.py','.sh','.json')
                            or p.name=='CMakeLists.txt'):
            out[rel.as_posix()]=file_hash(p)
    # DT1/DT2 share the original FMI implementation and vehicle configuration.
    # rglob does not descend directory links: capture these declared inputs
    # explicitly so splitting domain ownership never weakens source identity.
    for folder in ('src/common','config'):
        base=root/folder
        if base.is_symlink():
            for p in sorted(base.rglob('*')):
                if p.is_file() and p.suffix in ('.cpp','.h','.hpp','.yaml','.json'):
                    out[p.relative_to(root).as_posix()]=file_hash(p)
    return out


def run_command(command,*,cwd,log):
    start=time.perf_counter()
    with Path(log).open('w') as f:
        f.write(json.dumps({'command':command,'cwd':str(cwd)})+'\n');f.flush()
        p=subprocess.run(command,cwd=cwd,stdout=f,stderr=subprocess.STDOUT,check=False)
    return {'status':'PASS' if p.returncode==0 else 'FAIL','returncode':p.returncode,
            'elapsed_s':time.perf_counter()-start,'log':str(log),'command':command}


def package_fmu(entry,root,build,destination):
    binary=build/(entry['model_identifier']+'.so')
    # MicroMet's original CMake target and original FMI modelIdentifier coincide.
    if not binary.is_file():raise FileNotFoundError(binary)
    if platform.system()!='Linux' or platform.machine() not in ('x86_64','amd64'):
        raise RuntimeError('This packager requires verified Linux x86-64; ARM64 requires target qualification')
    before=source_identity(root)
    candidates=[root/'fmu/modelDescription.xml',root/'modelDescription.xml',
                root/'resources'/(entry['model']+'_modelDescription.xml')]
    xml_path=next((p for p in candidates if p.is_file()),None)
    if xml_path is None:raise FileNotFoundError('Source modelDescription.xml required: '+str(root))
    import xml.etree.ElementTree as ET
    xml=xml_path.read_bytes()
    if entry['twin_id'] in ('DT1','DT2','DT3'):
        doc=ET.fromstring(xml);structure=doc.find('ModelStructure');unknowns=structure.find('InitialUnknowns')
        if unknowns is None:unknowns=ET.SubElement(structure,'InitialUnknowns')
        for item in list(unknowns):unknowns.remove(item)
        for index,v in enumerate(doc.find('ModelVariables'),1):
            if v.attrib.get('causality')=='output' and v.attrib.get('initial','calculated') in ('calculated','approx'):
                ET.SubElement(unknowns,'Unknown',index=str(index))
        xml=ET.tostring(doc,encoding='utf-8',xml_declaration=True)
    resources={}
    for folder in (root/'fmu/resources',root/'resources'):
        if folder.is_dir():
            for p in sorted(folder.rglob('*')):
                if p.is_file() and p.suffix not in ('.fmu','.so','.pyc'):
                    resources['resources/'+p.relative_to(folder).as_posix()]=p
    semantic_schema=root/'docs/fmi_semantic_schema.json'
    if semantic_schema.is_file():
        resources['resources/fmi_semantic_schema.json']=semantic_schema
    if entry['twin_id'] in ('DT1','DT2'):
        for suffix,filename in [('formula_catalog.json','formula_catalog.json'),('signal_schema.json','signal_schema.json')]:
            resources['resources/'+filename]=root/'resources'/(entry['model']+'_'+suffix)
        resources['resources/phoenix_drone_v3.yaml']=root/'config/phoenix_drone_v3.yaml'
        tep=root/'resources/tddt_layer2'/entry['model']
        for p in sorted(tep.rglob('*')):
            if p.is_file():resources['resources/tddt_layer2/'+p.relative_to(tep).as_posix()]=p
    with ZipFile(destination,'w',ZIP_DEFLATED) as out:
        out.writestr('modelDescription.xml',xml)
        for name,p in resources.items():
            if name!='resources/dec_source_manifest.json':out.write(p,name)
        out.write(binary,'binaries/linux64/'+entry['model_identifier']+'.so')
        for rel in before:out.write(root/rel,'sources/'+rel)
        out.writestr('resources/dec_source_manifest.json',json.dumps(before,sort_keys=True))
    if before!=source_identity(root):raise ValueError('Sources changed while packaging')
    return before


def build(cfg,*,include_baseline=True):
    if os.environ.get('TDDT_COMPILATION_ALLOWED')=='0':
        raise RuntimeError('Compilation is closed after the build phase; use resource packaging with the accepted binaries')
    if cfg.profile=='legacy':raise ValueError('Select an isolated --profile before dec-build')
    registry=load_registry(cfg);run_id='build-'+uuid.uuid4().hex
    # Compiled domain artifacts live under the existing external Layer2 package,
    # preserving TDOC's established prohibition on vendored backend binaries.
    work=cfg.path_value('TDDT_TWINS_ROOT',required=True)/'build/dec_profiles'/cfg.profile
    out=work/'qualification'/run_id;out.mkdir(parents=True,exist_ok=False)
    # Source owners also own their versioned compiled and FMU products.
    report={'schema':'DEC-TDDT-build-v1','run_id':run_id,'profile':cfg.profile,
            'started_at':datetime.now(timezone.utc).isoformat(),'platform':platform.platform(),
            'machine':platform.machine(),'results':{},'status':'PARTIAL','flight_authority':False}
    selected=[e for e in registry['twins'] if e['twin_id'] in cfg.get('architecture.twin_ids',[]) and
              (include_baseline or e['twin_id'] not in ('DT1','DT2','DT3'))]
    built={}
    for entry in selected:
        tid=entry['twin_id'];root=cfg.path_value(entry['root_env'],required=True)
        b=root/'build/profiles'/cfg.profile;r={};report['results'][tid]=r
        if root not in built:
            source_before=source_identity(root)
            r['configure']=run_command(['cmake','-S',str(root),'-B',str(b),'-DCMAKE_BUILD_TYPE=Debug',
                '-DCMAKE_CXX_FLAGS=-O2','-DPython3_EXECUTABLE='+sys.executable],cwd=root,log=out/(tid+'-configure.log'))
            if r['configure']['status']=='PASS':
                r['build']=run_command(['cmake','--build',str(b),'-j2'],cwd=root,log=out/(tid+'-build.log'))
            else:continue
            if r['build']['status']!='PASS':continue
            if source_identity(root)!=source_before:
                r['source_unchanged']={'status':'FAIL','error':'Sources changed during compilation; rebuild required'}
                continue
            built[root]=tid
            r['ctest']=run_command(['ctest','--test-dir',str(b),'--output-on-failure','--output-junit',str(out/(tid+'-ctest.xml'))],
                                  cwd=root,log=out/(tid+'-ctest.log'))
            if 'No tests were found' in Path(r['ctest']['log']).read_text():r['ctest']['status']='NOT_RUN'
        else:r['shared_build_with']=built[root]
        try:
            artifacts=root/'fmus/profiles'/cfg.profile/run_id;artifacts.mkdir(parents=True,exist_ok=False)
            dest=artifacts/(entry['model']+'.fmu');r['source_identity']=package_fmu(entry,root,b,dest)
            from fmpy.validation import validate_fmu
            errors=validate_fmu(str(dest));r['xsd']={'status':'FAIL' if errors else 'PASS','errors':errors}
            from fmpy import read_model_description,extract
            from fmpy.fmi2 import FMU2Slave
            import tempfile
            with tempfile.TemporaryDirectory() as temp:
                md=read_model_description(str(dest),validate=True);extract(str(dest),temp)
                slave=FMU2Slave(guid=md.guid,unzipDirectory=temp,modelIdentifier=md.coSimulation.modelIdentifier)
                slave.instantiate();slave.freeInstance()
            r['independent_fmpy_load']={'status':'PASS','scope':'instantiate/free only; see package parity for execution'}
            r['artifact']={'path':str(dest),'sha256':file_hash(dest),'bytes':dest.stat().st_size,
                           'fmi_version':md.fmiVersion,'model_identifier':md.coSimulation.modelIdentifier}
        except Exception as exc:r['packaging_or_host']={'status':'FAIL','error':repr(exc)}
        (out/'BUILD_REPORT.json').write_text(json.dumps(report,indent=2))
    failures=[tid for tid,r in report['results'].items() if 'artifact' not in r or
              any(isinstance(v,dict) and v.get('status')=='FAIL' for v in r.values())]
    report['status']='FAIL' if failures else 'PASS';report['failed_twins']=failures
    report['scope']='Source build, available package CTest, XSD and independent FMI instantiate; no mission qualification'
    if not failures:publish_fmu_aliases(cfg,report)
    (out/'BUILD_REPORT.json').write_text(json.dumps(report,indent=2))
    pointer=cfg.runtime_root/'dec_build_latest.json'
    if not failures:pointer.write_text(json.dumps({'report':str(out/'BUILD_REPORT.json'),'run_id':run_id},indent=2))
    return report



def publish_fmu_aliases(cfg, report):
    """Expose accepted artifacts in each owner's fmu directory as atomic copies."""
    if report['status'] != 'PASS':
        raise ValueError('Only accepted FMUs can be published')
    pending=[]
    for entry in load_registry(cfg)['twins']:
        tid=entry['twin_id']
        if tid not in report['results']:continue
        owner=cfg.path_value(entry['root_env'],required=True).resolve()
        artifact=report['results'][tid]['artifact'];source=Path(artifact['path']).resolve(strict=True)
        if not source.is_relative_to(owner) or file_hash(source)!=artifact['sha256']:
            raise ValueError('FMU artifact identity changed: '+tid)
        alias=owner/'fmu'/(entry['model']+'.fmu')
        if alias.parent.is_symlink():raise ValueError('FMU directory must be owned by this twin: '+str(alias.parent))
        if alias.is_dir():raise ValueError('FMU alias is a directory: '+str(alias))
        pending.append((tid,alias,source))
    for tid,alias,source in pending:
        alias.parent.mkdir(exist_ok=True)
        temporary=alias.with_name('.'+alias.name+'.'+uuid.uuid4().hex)
        try:
            # Independent copies prevent legacy build scripts from modifying a
            # versioned accepted artifact through an output symlink.
            shutil.copyfile(source,temporary)
            if file_hash(temporary)!=report['results'][tid]['artifact']['sha256']:
                raise ValueError('FMU changed during publication: '+tid)
            temporary.replace(alias)
        finally:
            temporary.unlink(missing_ok=True)
        report['results'][tid]['artifact']['canonical_path']=str(alias)
    return {tid:str(alias) for tid,alias,_ in pending}


def built_artifacts(cfg):
    pointer=json.loads((cfg.runtime_root/'dec_build_latest.json').read_text())
    report=json.loads(Path(pointer['report']).read_text())
    if report['status']!='PASS':raise ValueError('Current build is not accepted')
    return {tid:r['artifact'] for tid,r in report['results'].items()}
