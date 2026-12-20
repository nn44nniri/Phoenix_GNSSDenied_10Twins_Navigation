#!/usr/bin/env python3
import sys,pathlib,tempfile,subprocess,json,csv,hashlib,math,shutil
P=pathlib.Path(__file__).resolve().parents[1];exe=pathlib.Path(sys.argv[1]).resolve()
def invoke(*a,ok=True):
    r=subprocess.run([str(exe),*map(str,a)],cwd=P,capture_output=True,text=True,timeout=90);assert (r.returncode==0)==ok,(a,r.stdout,r.stderr);return r
with tempfile.TemporaryDirectory() as t:
    d=pathlib.Path(t);msh=next((P/'data/phoenix').glob('*.msh'));prep=d/'prep';invoke('prepare','--config','configs/phoenix.cfg','--root',prep,'--mesh',msh);assert (prep/'prepared.cfg').exists();g=json.loads((prep/'geometry_binding.json').read_text());assert g['solid_cells']==237,g
    root=d/'run';invoke('run','--config',prep/'prepared.cfg','--root',root,'--duration','.03','--frame-dt','.03','--mac-snapshots','1','--gradient-mode','one-sided','--feature-length','.2','--feature-time','.1');p=root/'phoenix';invoke('verify','--case','phoenix','--root',root);m=json.loads((p/'field_manifest.json').read_text());assert m[0]['uncertainty'] is None and m[0]['reliability_posterior'] is None and m[1]['feature_resolution_ratios']['time']>0;perf=json.loads((p/'performance.json').read_text());assert len(perf['mac_mass_checks'])==2 and perf['coverage'][1]['gradient_fraction']>.65;assert all(x['max_cell_divergence_reconstruction_error_s_inv']<1e-8 for x in perf['mac_mass_checks']);rows=list(csv.DictReader((p/'step_timeline.csv').open()));assert abs(float(rows[-1]['t1_s'])-.03)<1e-9 and float(rows[0]['t0_s'])==0
    invoke('report','--case','phoenix','--root',root,'--view','3d');invoke('verify','--case','phoenix','--root',root);assert (p/'report.html').is_file();invoke('report','--case','phoenix','--root',root,'--geometry',P/'data/dem/report_geometry.json',ok=False)
    invoke('run','--config',prep/'prepared.cfg','--root',d/'wronggrid','--dx','.041',ok=False)
    # A direct MSH path supersedes old mask; test automatic preparation in run itself.
    direct=d/'direct';invoke('run','--config','configs/phoenix.cfg','--root',direct,'--mesh',msh,'--duration','.015','--frame-dt','.015');assert (direct/'phoenix'/'geometry_binding.json').exists()
    # Tampered mask and frame must fail closed.
    with (prep/'mask.txt').open('a') as f:f.write('0 0 0\n')
    invoke('run','--config',prep/'prepared.cfg','--root',d/'tampered',ok=False)
    with (p/'frame_0.json').open('a') as f:f.write(' ')
    invoke('verify','--case','phoenix','--root',root,ok=False)
    # Failed checkpoint cannot publish completion; report cannot bypass missing manifest.
    fail=d/'fail';invoke('run','--config','configs/verification.cfg','--root',fail,'--duration','.01','--checkpoint-out',d/'missing'/'cp',ok=False);assert not (fail/'verification'/'run_summary.json').exists();invoke('report','--case','verification','--root',fail,ok=False)
    # Use the optional DEM regression sample when available. A source-only
    # checkout instead creates an explicitly manufactured flat raster in this
    # temporary directory; it never becomes a deployment/environment input.
    try:
        import rasterio,numpy as np
        from rasterio.transform import from_origin
    except ImportError:
        print('DEM adapter test SKIPPED (rasterio unavailable)');sys.exit(0)
    cfg=dict(l.split('=',1) for l in (P/'configs/dem.cfg').read_text().splitlines() if l and not l.startswith('#'));nx,ny=int(cfg['nx']),int(cfg['ny']);dx,dy=float(cfg['dx']),float(cfg['dy']);ox,oy=float(cfg['origin-x']),float(cfg['origin-y']);f=d/'sample.tif';profile=dict(driver='GTiff',height=ny,width=nx,count=1,dtype='float64',crs='EPSG:32613',transform=from_origin(ox,oy+ny*dy,dx,dy),nodata=-9999.)
    sample=P/'data/dem/elevation_sample.csv'
    if sample.is_file():
        a=np.loadtxt(sample,delimiter=',');expected_dem_cells=1405;dem_scope='optional historical sample regression'
    else:
        a=np.full((ny,nx),float(cfg['origin-z'])+2.5*float(cfg['dz']));expected_dem_cells=nx*ny*3;dem_scope='SYNTHETIC_INTERFACE_TEST; flat surface, three solid layers'
    with rasterio.open(f,'w',**profile) as ds:ds.write(a[::-1,:],1)
    dem=d/'demrun';invoke('run','--config','configs/dem.cfg','--root',dem,'--dem',f,'--geometry-crs','EPSG:32613','--duration','1','--frame-dt','1');assert json.loads((dem/'dem/geometry_binding.json').read_text())['solid_cells']==expected_dem_cells
    invoke('prepare','--config','configs/dem.cfg','--root',d/'wrongcrs','--dem',f,'--geometry-crs','EPSG:4326',ok=False)
    a[1,1]=-9999.;bad=d/'bad.tif'
    with rasterio.open(bad,'w',**profile) as ds:ds.write(a[::-1,:],1)
    invoke('prepare','--config','configs/dem.cfg','--root',d/'nodata','--dem',bad,'--geometry-crs','EPSG:32613',ok=False)
    print(json.dumps({'status':'PASS','mesh_cells':g['solid_cells'],'DEM_cells':expected_dem_cells,'DEM_scope':dem_scope,'mac_checks':perf['mac_mass_checks'],'gradient_coverage':perf['coverage'],'rejections':['geometry mismatch','mask tamper','frame tamper','checkpoint failure','wrong CRS','NoData']}))
