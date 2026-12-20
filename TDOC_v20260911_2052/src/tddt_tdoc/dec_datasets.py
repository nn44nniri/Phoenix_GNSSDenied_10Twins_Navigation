"""Preserve and catalogue cached sources and existing generated knowledge products.

This inventory is deliberately distinct from generating/qualifying ten-twin TEP,
CRP or SETD. Undocumented provenance/coverage is not inferred from file names.
"""
import json
from pathlib import Path
import uuid
from .dec_fmi import file_hash
from .dec_build import load_registry


def catalogue(cfg):
    targets={name:cfg.path_value(key) for name,key in {
        'internet_cache':'TDDT_INTERNET_DATASETS_ROOT','map':'TDDT_MAP_ROOT',
        'CRP':'TDDT_CRP_ROOT','SARG':'TDDT_SARG_ROOT',
        'SS_SETD_Layer5':'TDDT_LAYER5_KSTORE_ROOT','Layer7_KStore':'TDDT_LAYER7_KSTORE_BASE'}.items()}
    twins=cfg.path_value('TDDT_TWINS_ROOT',required=True)
    climate=cfg.path_value('TDDT_CLIMATE_ROOT',required=True)
    for name in ('MESA_NAV','WingMPET'):targets['TEP_'+name]=twins/'resources/tddt_layer2'/name
    targets['TEP_MicroMetTwin']=climate/'resources/tddt_layer2'
    registry=load_registry(cfg)
    for e in registry['twins'][3:]:
        root=cfg.path_value(e['root_env'],required=True)
        targets['package_data_'+e['twin_id']]=root/'data'
        targets['package_config_'+e['twin_id']]=root/('configs' if (root/'configs').is_dir() else 'config')
    out=cfg.reports_root/'datasets'/('inventory-'+uuid.uuid4().hex);out.mkdir(parents=True,exist_ok=False)
    products={}
    with (out/'FILES.jsonl').open('x') as stream:
        for name,root in targets.items():
            count=0;nbytes=0;metadata=[]
            if root and root.exists():
                for p in sorted(root.rglob('*')):
                    if not p.is_file():continue
                    count+=1;nbytes+=p.stat().st_size
                    stream.write(json.dumps({'product':name,'path':str(p.resolve()),'bytes':p.stat().st_size,
                        'sha256':file_hash(p),'symlink_target':str(p.resolve()) if p.is_symlink() else None})+'\n')
                    if p.suffix in ('.json','.md') and any(s in p.name.lower() for s in ('manifest','provenance','source','quality')):
                        metadata.append(str(p))
            products[name]={'status':'PASS' if count else 'BLOCKED','scope':'existence and content hashes only',
                'root':str(root) if root else None,'files':count,'bytes':nbytes,'metadata_refs':metadata,
                'coverage':'UNKNOWN_UNTIL_SOURCE_METADATA_REVIEW','physical_calibration_qualified':False}
    missing={e['twin_id']:{'status':'BLOCKED','reason':'No qualified Phoenix-specific TEP and calibration manifest bound',
                         'tep_ref':e['tep_ref']} for e in registry['twins'][3:]}
    report={'schema':'DEC-TDDT-dataset-inventory-v1','status':'PARTIAL','profile':cfg.profile,
        'products':products,'new_twin_TEP':missing,'MRG':{'status':'NOT_RUN','reason':'No materialized MRG identified'},
        'new_CRP_SARG_joint_products':{'status':'NOT_RUN'},'full_ten_twin_dataset_chain':'BLOCKED',
        'offline_network_access_used':False,'files':str(out/'FILES.jsonl'),'output':str(out)}
    (out/'DATASET_REPORT.json').write_text(json.dumps(report,indent=2));return report
