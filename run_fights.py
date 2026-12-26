"""Let the agent fight real Act 1 bosses and count the wins.

python run_fights.py                 a quick practice test
python run_fights.py --exam          the exam: fights that are never used while changing the rules
python run_fights.py --random        the same fights, played at random
"""
import argparse
import json
import random
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent


def work(job):
    problems, use_random, draws = job
    from agent import Agent, RandomAgent
    from engine.fight import Fight, summary
    real, copy = Fight(), None if use_random else Fight()
    results = []
    for problem in problems:
        start, rng = time.time(), random.Random(problem["from_seed"] * draws)
        agent = (RandomAgent if use_random else Agent)(copy, rng)
        seed, moves = "MY" * draws + problem["from_seed"], []
        seen = real.start(problem, seed)
        last = summary(seen)
        while not seen["finished"] and len(moves) < 600:
            option = agent.choose(problem, seed, moves, seen)
            seen = real.play(option)
            moves.append(option)
            now = summary(seen)
            last = {**now, "enemy_hp": now["enemy_hp"] if seen.get("enemies") else last["enemy_hp"], "turn": max(last["turn"], now["turn"])}
        results.append({"from_seed": problem["from_seed"], "boss": problem["encounter"], "won": bool(last["won"]), "hp_before": problem["hp"],
                        "hp_after": last["my_hp"] if last["won"] else 0, "enemy_hp_left": 0 if last["won"] else last["enemy_hp"], "turns": last["turn"],
                        "alpha_won": problem["alpha_won_in_run"], "seconds": round(time.time() - start, 1)})
        if not use_random:
            r = results[-1]
            print(f"  {'won ' if r['won'] else 'lost'} {r['boss']:26} HP {r['hp_before']} -> {r['hp_after']}, enemy HP left {r['enemy_hp_left']}, {r['turns']} turns", flush=True)
    for engine in (real, copy):
        if engine:
            engine.close()
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exam", action="store_true")
    ap.add_argument("--random", action="store_true")
    ap.add_argument("--fights", type=int)
    ap.add_argument("--boss", default="", help="only bosses with this in the name, such as KIN")
    ap.add_argument("--draws", type=int, default=1, help="2, 3, ...: the same fights with other card draws")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    name = "exam" if a.exam else "practice"
    problems = [json.loads(line) for line in open(HERE / "data" / f"{name}.jsonl", encoding="utf-8")]
    problems = [p for p in problems if a.boss in p["encounter"]][:a.fights]
    start = time.time()
    with ProcessPoolExecutor(a.workers) as pool:
        parts = pool.map(work, [(problems[k::a.workers], a.random, a.draws) for k in range(a.workers)])
        results = [r for part in parts for r in part]
    n, wins = len(results), sum(r["won"] for r in results)
    print(f"{name}, {'random play' if a.random else 'my agent'}: {wins}/{n} bosses beaten ({wins / n:.0%}), {time.time() - start:.0f} s")
    for boss in sorted({r["boss"] for r in results}):
        some = [r for r in results if r["boss"] == boss]
        print(f"  {boss:28} {sum(r['won'] for r in some)}/{len(some)}   enemy HP left on average {sum(r['enemy_hp_left'] for r in some) / len(some):.0f}")
    print(f"AlphaDefect beat {sum(r['alpha_won'] for r in results)}/{n} of these bosses in its own runs (same deck and HP, other card draws)")
    with open(HERE / "data" / "last_results.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1)


if __name__ == "__main__":
    main()
