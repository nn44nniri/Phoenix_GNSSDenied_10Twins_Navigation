#!/usr/bin/env python3
"""Deterministic analytical input fixtures, NOT Phoenix/SITL/bench measurements."""
import csv,math,pathlib
root=pathlib.Path(__file__).resolve().parents[1]
fields='source_timestamp_s,dc_bus_voltage_V,dc_bus_current_A,shaft_speed_rpm,shaft_torque_Nm,motor_temperature_K,motor_current_A,motor_voltage_V,motor_power_independent_W,axial_air_speed_m_s,air_density_kg_m3,oblique_deg,sensor_valid,receive_timestamp_s,auxiliary_power_W,mechanical_demand_W'.split(',')
for case in ('motor_bench','powertrain_replay'):
    with (root/'data'/f'{case}.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(fields)
        for k in range(401 if case=='motor_bench' else 601):
            t=k/10; N=1 if case=='motor_bench' else 2
            rpm=0 if k<20 else 3000 if k<100 else 4500 if k<220 else 6000 if k<340 else 3200
            im=.5 if rpm==0 else 6+rpm/1500
            omega=rpm*math.pi/30; tau=.025*(im-.5); vm=.025*omega+.12*im
            pm=N*vm*im; dc=pm/.94; V=24 if case=='motor_bench' else 24-.02*t
            torque=tau+(.002*math.sin(t) if rpm else 0) if case=='motor_bench' else ''
            temp=300+t*.1 if k<380 or case=='powertrain_replay' else 350
            health='' if 260<=k<=265 else 1
            w.writerow([t,V,dc/V,rpm,torque,temp,im,vm,pm if case=='motor_bench' and k<300 else '', '', '', '',health,t+.01,8 if case=='powertrain_replay' else 0,N*tau*omega*1.05 if case=='powertrain_replay' else ''])
