"""Run policy/dagger_distill.py unchanged, but save EVERY round's student.

Why: dagger_distill only saves a round when its sim gate beats the best so far.
A rig-fine-tuned teacher (ft3) scores 0 in the sim even though it balances on
the rig (08: 0.943), so every gate is 0 and the trained students are never
saved. Training itself is untouched: same rollouts, labels, retrain. Only the
save decision changes. The real sim gate is not computed (it is meaningless
for this teacher and costs time); rounds are picked on the rig with 08.

Each round r is written to <out-dir>_r<r>/student.pt (r0 = the BC warm start),
so 08_test_policy / 10_export_weights list them (they glob
runs/*/distill_h*_dagger_*/student.pt).

Usage (from policy/): uv run python <this> <same args as dagger_distill.py>
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))

import torch  # noqa: E402

import dagger_distill as dd  # noqa: E402

_round = {"n": -1}
_out = {"dir": None}


def _gate(*_a, **_k) -> float:
    _round["n"] += 1
    return float(_round["n"])          # strictly increasing -> every round is "new best"


_real_save = torch.save


def _save(obj, path, *a, **k):
    _real_save(obj, path, *a, **k)
    path = Path(path)
    dst = path.parent.with_name(f"{path.parent.name}_r{_round['n']}")
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(path, dst / "student.pt")
    print(f"[nogate] round {_round['n']} saved -> {dst / 'student.pt'}", flush=True)


dd.gate = _gate
dd.torch.save = _save

if __name__ == "__main__":
    raise SystemExit(dd.main(sys.argv[1:]))
