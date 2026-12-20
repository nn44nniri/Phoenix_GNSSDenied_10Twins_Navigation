"""Create test-only replay inputs in the CMake build tree, never deployed data/."""
from pathlib import Path
import sys

output = Path(sys.argv[1]).resolve()
output.mkdir(parents=True, exist_ok=True)
grid = output / "controlled.grid"
with grid.open("w") as handle:
    handle.write("21 21 0 0 2 2\n")
    for j in range(21):
        handle.write(" ".join(str(100 + .2 * (2 * i) - .1 * (2 * j)) for i in range(21)) + "\n")
(output / "replay.cfg").write_text(
    "crs=controlled_local_metric_grid\ndatum=unknown\nquery_datum=unknown\n"
    "source=SYNTHETIC_INTERFACE_TEST; manufactured plane, not survey or mission data\n"
    "map_version=controlled-plane-v1\nmap_hash=not-a-deployment-map\n"
    f"dem={grid}\nfrom=0\nto=59\nstep=1\nsave_every=1\n")
