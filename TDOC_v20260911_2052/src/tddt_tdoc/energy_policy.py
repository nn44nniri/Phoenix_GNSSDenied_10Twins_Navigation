"""Source-scoped propulsion conversion and DT5 mission budget, not cell calibration.

Electrical conversion uses the retained profile's motor/ESC efficiencies. The
propeller torque already supplies shaft power; propeller efficiency is not
applied a second time. Usable energy already contains the profile's derating.
"""
import math
from .model_compatibility import digest


def terminal_from_shaft(profile,shaft_power_W):
    prop=profile['propulsion'];bat=profile['battery'];eta=prop['motor_efficiency']*prop['inverter_efficiency']
    p=max(0.,float(shaft_power_W))/eta;v0=float(bat['full_voltage_V']);r=float(bat['internal_resistance_ohm_estimated'])
    disc=v0*v0-4*r*p
    if disc<0:raise ValueError('Source Rint model cannot deliver requested propulsion power')
    current=2*p/(v0+math.sqrt(disc));voltage=v0-r*current
    return {'power_W':p,'voltage_V':voltage,'current_A':current,'shaft_power_W':float(shaft_power_W),
        'conversion_efficiency_assumed':eta,'auxiliary_load':'not modelled in this simulation bus',
        'scope':'SOURCE_PROFILE_SIMULATION_ONLY; estimated efficiency/Rint, no calibrated OCV/1RC'}


def hover_reference(profile):
    motor=profile['propulsion']['source_motor_model'];thrust=profile['mass']['empty_or_flight_mass_kg']*profile['model']['gravity_m_s2']
    omega=math.sqrt(thrust/(2*motor['motor_constant_N_per_rad_s_squared']))
    return terminal_from_shaft(profile,thrust*motor['moment_constant_m']*omega)


def preflight(profile,distance_m,speed_m_s,height_m):
    power=hover_reference(profile)['power_W'];duration=distance_m/speed_m_s+180. # existing mission-cap allowance
    needed=power*duration/3600.;available=profile['battery']['usable_energy_Wh']
    return {'schema':'DT5-mission-preflight-v1','distance_m':distance_m,'planning_speed_m_s':speed_m_s,
        'source_hover_power_W':power,'cycle_cap_time_budget_s':duration,'required_energy_cap_Wh':needed,
        'usable_energy_Wh':available,'margin_Wh':available-needed,'sufficient':needed<=available,
        'scope':'conservative source-model time-cap budget; not hardware endurance qualification',
        'capacity_modified':False,'uncertainty':None}


def mission_budget(profile,energy_packet,nav,phase,goal_ne,speed_m_s,prior=None):
    out=energy_packet.get('outputs') or {};used=out.get('energy_delivered_Wh');available=float(profile['battery']['usable_energy_Wh'])
    remaining=available-(used if used is not None else 0.)
    distance=math.hypot(nav['position_ned_m'][0]-goal_ne[0],nav['position_ned_m'][1]-goal_ne[1]);height=max(0.,-nav['position_ned_m'][2])
    source_power=hover_reference(profile)['power_W'];observed=out.get('power_observed_W')
    prior_power=(prior or {}).get('phase_terminal_power_p95_W',{}).get(phase)
    power=max([source_power]+[v for v in (observed,prior_power) if isinstance(v,(int,float)) and math.isfinite(v) and v>=0])
    if phase in ('vertical_landing','landing_flare','contact_settle'):
        eta_time=height/(.25 if phase=='landing_flare' else .8)+8.
    else:eta_time=distance/speed_m_s+height/.8+8.+(max(0.,10.-height)/1.2 if phase=='vertical_takeoff' else 0.)
    cruise_power=max(source_power,(prior or {}).get('phase_terminal_power_p95_W',{}).get('cruise_vtol',source_power))
    cruise_time=distance/speed_m_s if phase not in ('vertical_landing','landing_flare','contact_settle') else 0.
    covered_s=out.get('covered_s')
    if phase=='cruise_vtol' and used is not None and covered_s and covered_s>0:cruise_power=max(cruise_power,used*3600./covered_s)
    required=(cruise_power*cruise_time+power*max(0.,eta_time-cruise_time))/3600.;margin=remaining-required
    valid=used is not None and out.get('energy_coverage') is not None and out['energy_coverage']>=.95
    value={'schema':'DT5-route-energy-budget-v1','usable_budget_Wh':available,'delivered_Wh':used,'remaining_budget_Wh':remaining,
        'remaining_distance_m':distance,'time_to_goal_and_support_s':eta_time,'forecast_power_W':power,'cruise_forecast_power_W':cruise_power,'required_to_goal_Wh':required,
        'margin_to_goal_Wh':margin,'sufficient':margin>=0.,'accounting_covered':valid,'energy_coverage':out.get('energy_coverage'),
        'policy_action':'CONTINUE' if margin>=0. or not valid else 'LAND_AT_CURRENT_ESTIMATED_POSITION',
        'physical_soc':None,'budget_fraction':remaining/available,'source_sample_ids':energy_packet.get('sample_ids'),
        'source_time_s':energy_packet.get('time_s'),'source_kind':energy_packet.get('source_kind'),
        'prior_knowledge_hash':(prior or {}).get('knowledge_hash'),'scope':'declared usable-budget accounting and conservative model forecast; not calibrated battery SoC',
        'U':None,'Q':None,'V':None,'R':None}
    value['budget_hash']=digest(value);return value


def consume_mission_policy(policy,source_transaction_id,phase,position_ned_m,target):
    """Apply an assessed previous-cycle mission choice, using estimated position only.

    This changes the existing mission reference, never sends an actuator command.
    A missing/invalid budget cannot trigger an energy contingency.
    """
    if not policy:return phase,target,None
    original_phase=phase;next_target=target.copy();applied=False
    if (policy.get('accounting_covered') is True
            and policy.get('policy_action')=='LAND_AT_CURRENT_ESTIMATED_POSITION'
            and phase not in ('vertical_landing','landing_flare','contact_settle')):
        next_target[:2]=position_ned_m[:2];phase='vertical_landing';applied=True
    receipt={'source_transaction_id':source_transaction_id,'budget_hash':policy['budget_hash'],
        'requested_action':policy['policy_action'],'applied_contingency':applied,
        'phase_before':original_phase,'phase_after':phase,'reference_position_source':'MESA estimated NED; no SIM_STATE',
        'command_route':'existing Layer6 gateway'}
    return phase,next_target,receipt
