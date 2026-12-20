#!/usr/bin/env python3
"""Create a small report revision, sharing only immutable large saved artifacts."""
from pathlib import Path
import argparse,shutil,os,subprocess,sys
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--previous',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--source',type=Path,required=True);a=p.parse_args()
old=a.previous.resolve();new=a.output.resolve();new.mkdir(parents=True,exist_ok=False)
shared={'RAW_CYCLE_RECORDS.jsonl.gz','LAYER3_SNAPSHOTS.jsonl.gz','LAYER32_DETAILS.jsonl.gz','TWIN_OUTPUTS.csv','LAYER3_NETWORK_EDGES.csv','DECISION_POINT_DETAILS.json.gz'}
for item in old.rglob('*'):
 relative=item.relative_to(old);target=new/relative
 if item.is_dir():target.mkdir(parents=True,exist_ok=True);continue
 target.parent.mkdir(parents=True,exist_ok=True)
 if relative.parts[0]=='assets' or item.name in shared:target.symlink_to(item.resolve())
 else:shutil.copy2(item,target)
subprocess.run([sys.executable,str(Path(__file__).with_name('refresh_dec_mission_views.py')),'--reports',str(new),'--source',str(a.source.resolve())],check=True)
print('New view revision:',new)
