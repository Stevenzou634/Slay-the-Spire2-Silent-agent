"""Collects the Act 1 boss fights that the agent reached on its own into fights.json: python make_fights.py <results.json> ..."""
import json
import sys
from pathlib import Path

fights = []
for name in sys.argv[1:]:
    for run in json.load(open(name)):
        if not run["reached_boss"]:
            continue
        end, fight = run["fights"][-1], run["boss_fight"]
        fights.append({"seed": f"{run['seed']}F{end['floor']}", "encounter": fight["encounter"], "snapshot": fight["snapshot"], "deck": run["deck"], "hp": end["hp"],
                       "agent": {"won": end["won"], "turns": end["turns"], "hp_after": end["hp_after"], "enemy_hp_left": end["enemy_hp_left"]}})
(Path(__file__).parent / "fights.json").write_text(json.dumps(fights))
print(len(fights), "fights")
