#!/usr/bin/env python3
"""Rebuild the original hand-defined Layer4 reference qLPV from source constants.

This is the sparse reference realization described in Layer4/README.md, not an
identified aircraft model, trajectory dataset, trained ROM or Pareto policy.
Factory reset deletes its generated NPZ/metadata; this source recipe is kept.
"""
import json
from pathlib import Path
import numpy as np


def reference_arrays():
    arrays = {}
    A = np.zeros((2, 19, 19), dtype=np.float64)
    A[0, 0, 0] = 1.0
    A[0, 0, 3] = 1.0
    A[0, 1, 1] = 1.0
    A[0, 1, 4] = 1.0
    A[0, 2, 2] = 1.0
    A[0, 2, 5] = 1.0
    A[0, 3, 3] = 0.92
    A[0, 3, 6] = 0.044000000000000004
    A[0, 3, 12] = 0.036000000000000004
    A[0, 4, 4] = 0.92
    A[0, 4, 7] = 0.044000000000000004
    A[0, 4, 13] = 0.036000000000000004
    A[0, 5, 5] = 0.92
    A[0, 5, 8] = 0.044000000000000004
    A[0, 5, 14] = 0.036000000000000004
    A[0, 6, 6] = 1.0
    A[0, 7, 7] = 1.0
    A[0, 8, 8] = 1.0
    A[0, 9, 9] = 1.0
    A[0, 10, 10] = 1.0
    A[0, 11, 11] = 1.0
    A[0, 12, 12] = 0.998
    A[0, 13, 13] = 0.998
    A[0, 14, 14] = 0.998
    A[0, 15, 15] = 1.0
    A[0, 16, 16] = 1.0
    A[0, 17, 17] = 1.0
    A[0, 18, 18] = 1.0
    A[1, 0, 0] = 1.0
    A[1, 0, 3] = 1.0
    A[1, 1, 1] = 1.0
    A[1, 1, 4] = 1.0
    A[1, 2, 2] = 1.0
    A[1, 2, 5] = 1.0
    A[1, 3, 3] = 0.96
    A[1, 3, 6] = 0.022000000000000002
    A[1, 3, 12] = 0.018000000000000002
    A[1, 4, 4] = 0.96
    A[1, 4, 7] = 0.022000000000000002
    A[1, 4, 13] = 0.018000000000000002
    A[1, 5, 5] = 0.96
    A[1, 5, 8] = 0.022000000000000002
    A[1, 5, 14] = 0.018000000000000002
    A[1, 6, 6] = 1.0
    A[1, 7, 7] = 1.0
    A[1, 8, 8] = 1.0
    A[1, 9, 9] = 1.0
    A[1, 10, 10] = 1.0
    A[1, 11, 11] = 1.0
    A[1, 12, 12] = 0.995
    A[1, 13, 13] = 0.995
    A[1, 14, 14] = 0.995
    A[1, 15, 15] = 1.0
    A[1, 16, 16] = 1.0
    A[1, 17, 17] = 1.0
    A[1, 18, 18] = 1.0
    arrays["A"] = A
    Ba = np.zeros((2, 19, 5), dtype=np.float64)
    Ba[0, 6, 0] = 0.4
    Ba[0, 6, 4] = 0.45
    Ba[0, 7, 3] = 0.2
    Ba[0, 8, 1] = -0.5
    Ba[0, 8, 2] = 0.2
    Ba[0, 9, 0] = 0.3
    Ba[0, 9, 4] = 0.7
    Ba[0, 10, 2] = 0.5
    Ba[0, 11, 3] = 0.55
    Ba[1, 6, 0] = 0.4
    Ba[1, 6, 4] = 0.45
    Ba[1, 7, 3] = 0.2
    Ba[1, 8, 1] = -0.5
    Ba[1, 8, 2] = 0.2
    Ba[1, 9, 0] = 0.3
    Ba[1, 9, 4] = 0.7
    Ba[1, 10, 2] = 0.5
    Ba[1, 11, 3] = 0.55
    arrays["Ba"] = Ba
    Bd = np.zeros((2, 19, 6), dtype=np.float64)
    Bd[0, 3, 0] = 1.0
    Bd[0, 4, 1] = 1.0
    Bd[0, 5, 2] = 1.0
    Bd[0, 12, 3] = 1.0
    Bd[0, 13, 4] = 1.0
    Bd[0, 14, 5] = 1.0
    Bd[1, 3, 0] = 1.0
    Bd[1, 4, 1] = 1.0
    Bd[1, 5, 2] = 1.0
    Bd[1, 12, 3] = 1.0
    Bd[1, 13, 4] = 1.0
    Bd[1, 14, 5] = 1.0
    arrays["Bd"] = Bd
    b = np.zeros((2, 19), dtype=np.float64)
    arrays["b"] = b
    return arrays


def build(root=None):
    root = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    metadata = json.loads((root / "resources/reference_qlpv_metadata.json").read_text())
    output = root / "resources/edge_model"
    output.mkdir(parents=True, exist_ok=True)
    paths = [output / "qlpv_model.npz", output / "qlpv_model.json"]
    if any(p.exists() for p in paths):
        raise FileExistsError("Reference build refuses to overwrite existing model products; reset first or use fit-qlpv for identification")
    np.savez_compressed(paths[0], **reference_arrays())
    paths[1].write_text(json.dumps(metadata, indent=2) + "\n")
    return paths


if __name__ == "__main__":
    print("\n".join(str(p) for p in build()))
