#!/usr/bin/env python3
"""Optional offline-data preparation; network only when executed by user. Pinned source, no repo mutation."""
import argparse, hashlib, pathlib, subprocess, urllib.request
p=argparse.ArgumentParser();p.add_argument('--output',default='data/terrain_obstacles.tif');p.add_argument('--expected-sha256',default=None);a=p.parse_args()
commit='ef41e9c3ef8c8ed7dc55b09e16fd2572245f91a6'
path='boulder_multilayer_map_builder_v20260814_1215/outputs/region_v1_map/terrain_obstacles.tif'
url=f'https://raw.githubusercontent.com/nn44nniri/TDDT_phoenixdrone_navigation_GPSdenied/{commit}/{path}'
blob=urllib.request.urlopen(url,timeout=60).read();gitsha=hashlib.sha1(f'blob {len(blob)}\0'.encode()+blob).hexdigest();assert gitsha=='accb700535fb40eaab8b4743261ecad83fea86ec', 'Git blob mismatch';sha=hashlib.sha256(blob).hexdigest();assert not a.expected_sha256 or a.expected_sha256==sha,'SHA256 mismatch';dest=pathlib.Path(a.output);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(blob);print('source:',url,'sha256:',sha,'git blob:',gitsha)
