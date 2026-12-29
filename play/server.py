"""Play the agent's own boss fights by hand in the browser and compare every turn with what the agent would do.

Start with play.bat (or in WSL: python play/server.py) and open http://127.0.0.1:8765. Nothing here touches the real game.
"""
import json
import os
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import agent as my_agent  # noqa: E402
from engine.fight import Fight, summary  # noqa: E402

PORT = 8765
HELPERS = 8                                    # engines that try plans at the same time
TEXT = Path(os.environ.get("STS2_TEXT", Path.home() / "sts2-ai/my_agent/text/localization/zhs"))
T = {n: json.loads((TEXT / f"{n}.json").read_text(encoding="utf-8")) for n in ("cards", "monsters", "potions", "powers", "relics", "encounters", "enchantments")}
FIGHTS = json.loads((HERE / "fights.json").read_text())
WANTS = {"Buff": "强化自己", "Debuff": "给你负面状态", "DebuffStrong": "给你很强的负面状态", "CardDebuff": "影响你的牌", "Defend": "防御", "StatusCard": "塞废牌",
         "Sleep": "睡觉", "Stun": "晕住了", "Summon": "叫帮手", "Heal": "回血", "Escape": "逃跑", "DeathBlow": "自爆", "Hidden": "看不出来", "Unknown": "看不出来"}


def name(table, key, part="title"):
    return T[table].get(f"{key}.{part}", key)


def card(c):
    return name("cards", c["id"]) + "+" * c["up"]


class Helpers:
    """Thinks exactly like agent.py (same number of random plans, same points), only on several engines at once."""

    def __init__(self):
        self.agents = [my_agent.Agent(Fight(), random.Random(i)) for i in range(HELPERS)]
        self.pool = ThreadPoolExecutor(HELPERS)

    def best(self, problem, seed, moves):
        luck = random.randrange(2**31)
        part = lambda i: [self.agents[i].try_plan(problem, seed, moves, luck) for _ in range(i, my_agent.PLANS, HELPERS)]
        return max((t for tries in self.pool.map(part, range(HELPERS)) for t in tries), key=lambda t: t[0])[1]


class Game:
    """The fight on screen. All moves of the player go through play(); advice is worked out in the background."""

    def __init__(self):
        self.real, self.helpers = Fight(), Helpers()
        self.lock, self.wake = threading.RLock(), threading.Condition()
        self.fight, self.jobs, self.number = None, [], 0
        threading.Thread(target=self.think, daemon=True).start()

    def start(self, which):
        with self.lock:
            self.number += 1
            self.which, self.fight, self.moves = which, FIGHTS[which], []
            self.seen = self.real.start(self.fight, self.fight["seed"])
            self.first = self.seen
            self.followers = {}
            for e in self.seen.get("enemies", []):
                self.followers.setdefault(e["id"], []).append(e["max_hp"])
            self.advice, self.expected, self.turns = None, [], []
            self.file = HERE / "records" / f"{time.strftime('%Y%m%d_%H%M%S')}_{self.fight['encounter']}_{which}.json"
            self.new_turn()
            self.ask()

    def new_turn(self):
        p = self.seen["player"]
        self.turns.append({"turn": self.seen["player_turn"], "hp": p["hp"], "enemies": [f"{self.who(e)} {self.hp(e)}" for e in self.living()], "hand": [card(c) for c in self.seen["hand"]],
                           "mine": [], "agent": None, "agent_open": False, "note": ""})

    # ---------- what the agent would do ----------
    def ask(self):
        """Use the plan that is already there if everything went as the agent expected, otherwise think again."""
        if self.seen["finished"]:
            self.advice = None
            return
        if self.expected and self.expected[0][0] == self.seen:
            self.advice = self.words(self.expected)
            return
        self.advice = None
        first = not self.turns[-1]["mine"]
        with self.wake:
            self.jobs.append((self.number, list(self.moves), self.seen, len(self.turns) - 1 if first else None))
            self.wake.notify()

    def think(self):
        while True:
            with self.wake:
                while not self.jobs:
                    self.wake.wait()
                number, moves, seen, turn = self.jobs.pop(0)
                late = bool(self.jobs)
            if number != self.number or (late and turn is None):
                continue
            try:
                with self.lock:
                    fight = self.fight
                steps = self.helpers.best(fight, fight["seed"], moves)
            except Exception as problem:
                print("could not think:", repr(problem), flush=True)
                continue
            plan = list(zip([seen] + [view for _, view in steps], steps))
            plan = [(view, option, after) for view, (option, after) in plan]
            with self.lock:
                if number != self.number:
                    continue
                if turn is not None:
                    self.turns[turn]["agent"], self.turns[turn]["agent_open"] = self.words(plan)
                    self.save()
                if moves == self.moves:
                    self.expected, self.advice = plan, self.words(plan)

    def words(self, plan):
        """The plan in words, up to the first unknown card: ([words], True if it wants to see new cards first)."""
        said = []
        for view, option, after in plan:
            said.append(self.say(view, view["choices"][option]))
            if view["choices"][option][0] != "end_turn" and not after["finished"] and len(after.get("draw", [])) != len(view.get("draw", [])):
                return said, True
        return said, False

    # ---------- what the player does ----------
    def play(self, option, count):
        with self.lock:
            if self.fight is None or count != len(self.moves) or self.seen["finished"] or not 0 <= option < len(self.seen["choices"]):
                return                          # an old click
            before, choice = self.seen, self.seen["choices"][option]
            self.turns[-1]["mine"].append(self.say(before, choice))
            follows = bool(self.expected) and self.expected[0][0] == before and self.expected[0][1] == option
            self.expected = self.expected[1:] if follows else []
            self.moves.append(option)
            self.seen = self.real.play(option)
            if self.seen["finished"]:
                self.turns[-1]["hp_after"] = summary(self.seen)["my_hp"] if self.seen["won"] else 0
            elif self.seen["player_turn"] != before["player_turn"]:
                self.turns[-1]["hp_after"] = self.seen["player"]["hp"]
                self.new_turn()
            self.ask()
            self.save()

    def note(self, turn, text):
        with self.lock:
            if self.fight and 0 <= turn < len(self.turns):
                self.turns[turn]["note"] = text[:2000]
                self.save()

    def save(self):
        if self.moves:
            self.file.write_text(json.dumps({"fight": self.which, "seed": self.fight["seed"], "encounter": self.fight["encounter"], "moves": self.moves, "finished": self.seen["finished"],
                                             "won": bool(self.seen["finished"] and self.seen["won"]), "agent_result": self.fight["agent"], "turns": self.turns}, ensure_ascii=False, indent=1), encoding="utf-8")

    # ---------- words ----------
    def living(self):
        return [e for e in self.seen.get("enemies", []) if e["alive"]]

    def who(self, e):
        twins = sorted(self.followers.get(e["id"], []))
        same = len(twins) > 1 and len(set(twins)) == len(twins) and e["max_hp"] in twins
        return name("monsters", e["id"], "name") + ("甲乙丙丁戊"[twins.index(e["max_hp"])] if same else "")

    @staticmethod
    def hp(e):
        return "快爆炸了" if e["hp"] >= 100_000 else e["hp"]

    def say(self, view, choice):
        kind, a, b = (list(choice) + [None, None])[:3]
        on = f"，打{self.who(view['enemies'][b])}" if kind in ("play", "potion") and b is not None else ""
        if kind == "play":
            return card(view["hand"][a]) + on
        if kind in ("potion", "discard_potion"):
            return ("喝" if kind == "potion" else "扔掉") + name("potions", view["player"]["potions"][a]) + on
        if kind == "select":
            return "选" + name("cards", a) + "+" * (b or 0)
        return {"end_turn": "结束回合", "confirm": "选好了", "cancel": "不选"}.get(kind, kind)

    @staticmethod
    def powers(who):
        return [f"{name('powers', k)} {n}" for k, n in who.get("powers", []) if k != "MINION_POWER"]

    def view(self):
        with self.lock:
            if self.fight is None:
                return {"playing": False}
            s = self.seen
            pile = lambda n: sorted(card(c) for c in s.get(n, []))
            p = s.get("player") or {}
            foes = [{"index": i, "name": self.who(e), "hp": self.hp(e), "share": min(1, e["hp"] / max(1, e["max_hp"])), "block": e["block"], "powers": self.powers(e),
                     "wants": "，".join(f"打 {hit}" + (f"×{times}" if times > 1 else "") if kind in ("Attack", "DeathBlow") and hit else WANTS.get(kind, "其他") for kind, hit, times in e.get("intents", []))}
                    for i, e in enumerate(s.get("enemies", [])) if e["alive"]]
            choices = [{"i": i, "kind": c[0], "at": c[1] if len(c) > 1 else None, "target": c[2] if c[0] in ("play", "potion") else None, "words": self.say(s, c)} for i, c in enumerate(s.get("choices", []))]
            return {"playing": True, "number": self.number, "count": len(self.moves), "boss": name("encounters", self.fight["encounter"]), "turn": s.get("player_turn"), "finished": s["finished"],
                    "won": bool(s["finished"] and s["won"]), "hp": p.get("hp"), "max_hp": p.get("max_hp"), "block": p.get("block"), "energy": p.get("energy"), "powers": self.powers(p),
                    "potions": [x and name("potions", x) for x in p.get("potions", [])], "relics": [name("relics", r) for r in self.first["player"]["relics"]],
                    "hand": [{"name": card(c), "cost": c.get("cost"), "ench": name("enchantments", c["ench"]) if c.get("ench") else ""} for c in s.get("hand", [])],
                    "draw": pile("draw"), "discard": pile("discard"), "exhaust": pile("exhaust"), "enemies": foes, "choices": choices,
                    "advice": self.advice and {"steps": self.advice[0], "open": self.advice[1]}, "turns": self.turns, "agent": self.fight["agent"]}


def fight_list():
    played = {}
    for file in sorted((HERE / "records").glob("*.json")):
        try:
            r = json.loads(file.read_text(encoding="utf-8"))
            played[r["seed"]] = "赢了" if r["won"] else "输了" if r["finished"] else "没打完"
        except (ValueError, KeyError):
            pass
    names = lambda deck: [name("cards", c.rstrip("+")) + "+" * c.count("+") for c in deck]
    return [{"i": i, "boss": name("encounters", f["encounter"]), "hp": f["hp"], "agent": f["agent"], "played": played.get(f["seed"], ""), "deck": names(f["deck"])} for i, f in enumerate(FIGHTS)]


class Web(BaseHTTPRequestHandler):
    def reply(self, body, kind="application/json"):
        body = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        """Only pages opened from this computer, so that no other website can send moves."""
        origin = self.headers.get("Origin")
        good = {f"localhost:{PORT}", f"127.0.0.1:{PORT}"}
        return self.headers.get("Host") in good and (origin is None or origin.split("//")[-1] in good)

    def do_GET(self):
        if not self.allowed():
            return self.send_error(403)
        if self.path == "/":
            return self.reply((HERE / "page.html").read_bytes(), "text/html")
        if self.path == "/fights":
            return self.reply(fight_list())
        if self.path == "/state":
            return self.reply(GAME.view())
        self.send_error(404)

    def do_POST(self):
        if not self.allowed():
            return self.send_error(403)
        try:
            sent = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 10_000)))
            if self.path == "/start" and 0 <= int(sent["fight"]) < len(FIGHTS):
                GAME.start(int(sent["fight"]))
            elif self.path == "/play":
                GAME.play(int(sent["option"]), int(sent["count"]))
            elif self.path == "/note":
                GAME.note(int(sent["turn"]), str(sent["text"]))
        except (ValueError, KeyError, TypeError):
            return self.send_error(400)
        self.reply(GAME.view())

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    GAME = Game()
    print(f"ready: http://127.0.0.1:{PORT}   Keep this window open while you play, close it to stop.", flush=True)
    ThreadingHTTPServer(("127.0.0.1", PORT), Web).serve_forever()
