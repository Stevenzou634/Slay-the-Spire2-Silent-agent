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


def work(seeds, bosses=()):
    from engine.run import Run
    run, results = Run(), []
    for seed in seeds:
        start = time.time()
        try:
            r = run.play(seed, bosses) if bosses else run.play(seed)
            if r is None:
                results.append({"seed": seed, "skipped": True})
                continue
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
    ap.add_argument("--first", type=int, default=0, help="number of the first run")
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--bosses", nargs="*", default=[], help="play only the runs with these bosses, such as THE_KIN_BOSS")
    ap.add_argument("--resume", action="store_true", help="keep the runs that were finished before it was stopped")
    a = ap.parse_args()
    seeds = [f"{'ACTEXAM' if a.exam else 'ACTPRACTICE'}{i}" for i in range(a.first, a.first + a.runs)]
    start = time.time()
    saved, done = HERE / "data" / "last_act1_runs.jsonl", {}     # every run is saved as soon as it ends
    if a.resume and saved.exists():
        for line in saved.read_text(encoding="utf-8").splitlines():
            if line.endswith("}"):
                r = json.loads(line)
                if r["seed"] in seeds and r.get("died_to") != "error":
                    done[r["seed"]] = r
        print(f"{len(done)} runs were finished before", flush=True)
    with ProcessPoolExecutor(a.workers) as pool, open(saved, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r) + "\n" for r in done.values())
        f.flush()
        for part in as_completed([pool.submit(work, [s], a.bosses) for s in seeds if s not in done]):
            for r in part.result():
                done[r["seed"]] = r
                f.write(json.dumps(r) + "\n")
                f.flush()
    results = [r for r in done.values() if not r.get("skipped")]
    n = len(results)
    print(f"{'exam' if a.exam else 'practice'}: Act 1 boss beaten in {sum(r['won'] for r in results)}/{n} runs, boss reached in {sum(r['reached_boss'] for r in results)}/{n}, {time.time() - start:.0f} s")
    print("died to:", ", ".join(f"{name} {k}" for name, k in Counter(r["died_to"] for r in results if not r["won"]).most_common(8)))
    with open(HERE / "data" / "last_act1_results.json", "w", encoding="utf-8") as f:
        json.dump(sorted(results, key=lambda r: r["seed"]), f, indent=1)


if __name__ == "__main__":
    main()
