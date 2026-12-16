"""Run the course's 07_finetune, but start from ft19 and carry ft19's replay buffer.

07 only continues the highest-numbered ftN. This reuses 07 unchanged (direction check,
reward check, numbering, saved settings) and swaps in the starting model. `--dry` shows
the final command without moving the rig.
"""
import importlib.util
import json
import sys
from pathlib import Path

LIB = Path(__file__).resolve().parents[1] / "tools" / "_lib"
sys.path.insert(0, str(LIB))
spec = importlib.util.spec_from_file_location("finetune07", LIB / "07_finetune.py")
ft = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ft)

SRC = ft.RUNS / "ft19"
BUFFER = SRC / "replay_buffer.pkl"
DRY = "--dry" in sys.argv

ft.FIRST_EPISODES = 30
ft.EPISODE_LENGTH_S = 8.0
ft.teachers = lambda: [SRC / "last.zip", SRC / "best_model.zip"]  # default = last one

_ask_yes, _run = ft.ask_yes, ft.run_policy_script
started = []


def ask_yes(prompt, default=True):
    if prompt.startswith("要從 Step 1 的模型重新開始"):
        print("起點改用 ft19（帶上 ft19 的 replay buffer）。")
        return True
    return _ask_yes(prompt, default)


def run_policy_script(args, **kw):
    args = [*args, "--resume-buffer", ft.rel(BUFFER)]
    started.append(args[args.index("--run-name") + 1])
    if DRY:
        print("DRY RUN:", " ".join(args))
        return 1, ""
    return _run(args, **kw)


ft.ask_yes, ft.run_policy_script = ask_yes, run_policy_script
if DRY:
    ft.require_or_exit = lambda *a, **k: None
    ft.wait_enter = lambda *a, **k: None
    ft.get_port = lambda *a, **k: "COM?"

if __name__ == "__main__":
    if not BUFFER.exists():
        sys.exit("ft19/replay_buffer.pkl is missing")
    code = ft.main()
    if code == 0 and started:  # 07 records no buffer for a fresh chain; store the one really used
        p = ft.RUNS / started[-1] / "07_settings.json"
        s = json.loads(p.read_text(encoding="utf-8"))
        s["resume_buffer"] = ft.rel(BUFFER)
        p.write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if DRY:
        sys.exit(code)
    ft.finish(code)
