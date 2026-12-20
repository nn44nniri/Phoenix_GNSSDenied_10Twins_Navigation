"""Physical ownership of the two baseline domains; no shared FMU aliases."""
from pathlib import Path
OWNERS={'MESA_NAV':'DT1_MESA_NAV','WingMPET':'DT2_WingMPET'}
def domain_root(shared,model):return Path(shared).resolve().parent/OWNERS[model]
def domain_fmu(shared,model):return domain_root(shared,model)/'fmus'/(model+'.fmu')
