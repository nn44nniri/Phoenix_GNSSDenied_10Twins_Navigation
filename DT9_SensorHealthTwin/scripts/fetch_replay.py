#!/usr/bin/env python3
import urllib.request,json,csv,hashlib,pathlib,sys
url='https://raw.githubusercontent.com/nn44nniri/TDDT_phoenixdrone_navigation_GPSdenied/ef41e9c3ef8c8ed7dc55b09e16fd2572245f91a6/integration_realtime_20261104_1855/attempt10_sensor_ekf_hover/native_session/origin_bootstrap_wire.jsonl'
raw=urllib.request.urlopen(url,timeout=30).read()
assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()=='83ee225c4c3cb652fc2ca294b321312119de93fa'
out=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else 'data/replay_downloaded.csv')
with out.open('w',newline='') as f:
 w=csv.writer(f);w.writerow('line,received_monotonic,time_usec,xacc,xgyro,abs_pressure,wire_sha256'.split(','))
 for i,l in enumerate(raw.splitlines(),1):
  r=json.loads(l);d=r['data']
  if r['type']=='HIGHRES_IMU':
   assert hashlib.sha256(bytes.fromhex(r['wire_hex'])).hexdigest()==r['wire_sha256'];w.writerow([i,r['received_monotonic'],d['time_usec'],d['xacc'],d['xgyro'],d['abs_pressure'],r['wire_sha256']])
print(out)
