"""Optional data preparation (Python stdlib only). No Python needed by DT5 runtime."""
import csv,math,sys
from pathlib import Path
base=Path(__file__).resolve().parent
cols=['time_s','sample_id','current_A','voltage_V','temp_K','current_quality','voltage_quality','temperature_quality','propulsion_demand_W','auxiliary_W','legacy_wing_power_W','reference_energy_Wh']
with (base/'battery_bench.csv').open('w') as f:
 w=csv.writer(f);w.writerow(cols);s=.9;vp=0;last_i=0;last_p=None;e=0
 for k in range(301):
  t=k;T=283.15 if k<100 else 293.15 if k<200 else 303.15
  i=5 if k<60 else 10 if (k//20)%2 else 5
  if k:s-=last_i/18000;vp=vp*math.exp(-1/15)+.03*last_i*(1-math.exp(-1/15))
  u=(9.6+3.6*s if s<=.5 else 11.4+2.4*(s-.5))+.002*(T-293.15)
  v=u-.05*i-vp;p=v*i
  if last_p is not None:e+=(last_p+p)/7200
  w.writerow([t,k+1,i,v,T,1,1,1,'','','',e]);last_i=i;last_p=p
source=Path(sys.argv[1]) if len(sys.argv)>1 else base/'energy_history_excerpt.csv'
with source.open() as f,(base/'energy_replay.csv').open('w') as o:
 w=csv.writer(o);w.writerow(cols)
 for r in csv.DictReader(f):
  i=r['battery_current_a'];v=r['battery_voltage_v'];w.writerow([r['flight_elapsed_s'],r['cycle'],i,v,'',int(bool(i)),int(bool(v)),0,'','',r['predicted_power_w'],r['telemetry_energy_integral_covered_wh']])
