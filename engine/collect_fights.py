"""Collect real Act 1 boss fights: the deck, relics, potions and HP just before the boss.

The 1000 measured AlphaDefect runs are replayed move by move from their logs, up to the Act 1 boss.
No network is needed. A fight is kept only if the replay matches the log at the boss door.
Usage: python collect_fights.py LOG_FOLDER OUT_FILE [FIRST LAST]   (a range of log files, so parts can run side by side)
"""
import glob
import gzip
import json
import sys
import time
from pathlib import Path

ALPHA = Path.home() / "sts2-ai/AlphaDefect-Public/game-v0.111.0"
sys.path.insert(0, str(ALPHA / "python"))
from sts2env.env import Sts2Env  # noqa: E402
from sts2env.protocol import parse  # noqa: E402

logs, out = sys.argv[1], Path(sys.argv[2])
first, last = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, None)
done = {json.loads(line)["from_seed"] for line in open(out, encoding="utf-8")} if out.exists() else set()
env = Sts2Env()


def ask(request):
    env._proc.send(request)
    return parse(env._proc.recv())


count, bad, start = 0, 0, time.time()
with open(out, "a", encoding="utf-8") as f:
    for path in sorted(glob.glob(logs + "/*.jsonl.gz"))[first:last]:
        with gzip.open(path, "rt", encoding="utf-8") as g:
            head, *moves = [json.loads(line) for line in g]
        boss = next((c for c in head["combats"] if c["room"] == "Boss" and c["act"] == 0), None)
        if boss is None or head["seed"] in done:
            continue
        obs = ask({"op": "reset", "mode": "run", "character": "SILENT", "ascension": 10, "seed": head["seed"],
                   "snapshots": True, "loop_cut": True, "stall_turns": 20})
        snap = found = None
        for move in moves:
            extra = obs.extra or {}
            snap = extra.get("snapshot") or snap
            found = extra.get("combat")
            if found and found["room"] == "Boss":
                break
            if obs.done or move["a"] >= obs.num_actions:
                break
            obs = ask({"op": "step", "action": move["a"]})
        if found != boss:
            bad += 1
            print("no match", head["seed"], found, boss, flush=True)
            continue
        f.write(json.dumps({"from_seed": head["seed"], "encounter": boss["encounter"], "hp": boss["hp"], "max_hp": boss["max_hp"],
                            "alpha_won_in_run": head["act"] > 0 or head["win"], "snapshot": snap}) + "\n")
        f.flush()
        count += 1
        if count % 50 == 0:
            print(count, "fights", bad, "bad", round(time.time() - start), "s", flush=True)
env.close()
print("done:", count, "fights,", bad, "bad,", round(time.time() - start), "s")
