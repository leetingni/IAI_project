#!/bin/sh
# usage: distill_last.sh RUN SEED   (distil RUN/last.zip, e.g. ft18 1, then screen the student in simulation)
cd /c/rip-course/policy || exit 1
export PYTHONUTF8=1
r=$1; s=$2; R=runs/$r; D=$R/distill_h16_dagger_dev_last_s${s}_lat25-60_g36-51-56
echo "######## $r/last SEED $s ########"
uv run python -u distill.py --teacher $R/last.zip --out-dir $R/distill_h16_aug_last_s$s --hidden 16 --epochs 800 --seed $s --buffer $R/replay_buffer.pkl 2>&1 &&
uv run python -u dagger_distill.py --teacher $R/last.zip --bc-dir $R/distill_h16_aug_last_s$s --out-dir $D --transport device --rounds 5 --steps-per-round 40000 --seed $s --dr-obs-staleness-min 0.025 --dr-obs-staleness-max 0.060 --gate-obs-staleness 0.036 0.051 0.056 2>&1 &&
uv run python eval_latency.py $D/student.pt --extra-ms 0 20 25 30 35 37 40 42 --episodes 20 --workers 12 2>&1
rc=$?; echo "SEED $s DONE exit=$rc"; exit $rc
