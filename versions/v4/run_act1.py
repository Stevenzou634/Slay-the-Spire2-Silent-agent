"""Let the agent play Act 1 on its own, from the first floor to the boss.

python run_act1.py                a quick test
python run_act1.py --runs 100     more runs. The same number always means the same maps and rewards
python run_act1.py --exam         other runs, never used while changing the rules
"""
import argparse
import json
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent


def work(seeds):
    from engine.run import Run
    run, results = Run(), []
    for seed in seeds:
        start = time.time()
        try:
            r = run.play(seed)
        except Exception as e:
            r = {"seed": seed, "won": False, "reached_boss": False, "died_to": "error", "floor": 0, "fights": [], "taken": [], "offered": [], "rooms": [], "note": repr(e)[:300]}
            run = Run()
        r["seconds"] = round(time.time() - start)
        print(f"  {'BOSS BEATEN' if r['won'] else 'died on floor ' + str(r['floor']):18} {r['died_to']:28} {len(r['fights'])} fights, {r['seconds']} s {r['note']}", flush=True)
        results.append(r)
    run.close()
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exam", action="store_true")
    ap.add_argument("--runs", type=int, default=12)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    seeds = [f"{'ACTEXAM' if a.exam else 'ACTPRACTICE'}{i}" for i in range(a.runs)]
    start = time.time()
    with ProcessPoolExecutor(a.workers) as pool:
        results = [r for part in as_completed([pool.submit(work, [s]) for s in seeds]) for r in part.result()]
    n = len(results)
    print(f"{'exam' if a.exam else 'practice'}: Act 1 boss beaten in {sum(r['won'] for r in results)}/{n} runs, boss reached in {sum(r['reached_boss'] for r in results)}/{n}, {time.time() - start:.0f} s")
    print("died to:", ", ".join(f"{name} {k}" for name, k in Counter(r["died_to"] for r in results if not r["won"]).most_common(8)))
    with open(HERE / "data" / "last_act1_results.json", "w", encoding="utf-8") as f:
        json.dump(sorted(results, key=lambda r: r["seed"]), f, indent=1)


if __name__ == "__main__":
    main()
