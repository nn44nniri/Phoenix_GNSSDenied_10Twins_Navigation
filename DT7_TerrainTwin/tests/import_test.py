import pathlib, tempfile, subprocess, numpy as np, rasterio
from rasterio.transform import from_origin
root=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
 d=pathlib.Path(d);a=np.arange(25,dtype='float32').reshape(5,5);a[1,2]=-9999
 with rasterio.open(d/'s.tif','w',driver='GTiff',width=5,height=5,count=1,dtype='float32',crs='EPSG:32613',transform=from_origin(100,200,2,3),nodata=-9999) as f:f.write(a,1)
 subprocess.run([str(root/'build/terrain_import'),str(d/'s.tif'),'1',str(d/'s.grid')],check=True);tokens=(d/'s.grid').read_text().split();assert tokens[:6]==['5','5','101','186.5','2','3'];assert tokens[6:11]==['20','21','22','23','24'];assert tokens[6+3*5+2]=='null'
 with rasterio.open(d/'bad.tif','w',driver='GTiff',width=5,height=5,count=1,dtype='float32',crs='EPSG:4326',transform=from_origin(0,1,.1,.1)) as f:f.write(a,1)
 assert subprocess.run([str(root/'build/terrain_import'),str(d/'bad.tif'),'1',str(d/'bad.grid')]).returncode!=0
 print('Projected north-up metric pixel centres, row orientation, NoData, geographic rejection PASS')
