"""Plays Act 1 from the start to its boss. picks.py decides outside of fights, agent.py inside.

A copy of a fight has to be repeated from its start for every plan, and repeating the whole run each time
would be far too slow. So each fight is played on a second engine: same enemies, deck, relics, potions and HP,
with its own card draws. Afterwards the run continues with the HP and potions that are left.
"""
import json
import random

import picks
from agent import Agent
from engine.fight import POWER_CARDS, Fight, potions_used, summary
from sts2env.protocol import parse


# What the last choice was decides what a card is selected for. Everything else is an upgrade or an enchantment.
GIVE_AWAY = ("REMOVAL", "LET_GO", "REACH_INTO_THE_FLESH", "GROUP", "BATHE", "HUG", "BIRD", "TORUS", "DARK", "JELLY_LIVER",
             "PRECISE_SCISSORS", "PRECARIOUS_SHEARS", "NEW_LEAF")
GET_CARD = ("SHARE_KNOWLEDGE", "RIP", "GORGE", "CARDS", "HEFTY_TABLET", "LEAD_PAPERWEIGHT")
CURSES = {"ASCENDERS_BANE", "INJURY", "CLUMSY", "POOR_SLEEP", "GUILTY", "SPORE_MIND", "GREED", "WRITHE", "DOUBT", "REGRET"}
GROUPS = {name: set(cards.split()) for name, cards in {
    "poison": "POISONED_STAB DEADLY_POISON SNAKEBITE BOUNCING_FLASK HAZE NOXIOUS_FUMES BUBBLE_BUBBLE OUTBREAK CORROSIVE_WAVE ENVENOM ACCELERANT MIRAGE",
    "blade": "BLADE_DANCE LEADING_STRIKE CLOAK_AND_DAGGER INFINITE_BLADES HIDDEN_DAGGERS UP_MY_SLEEVE BLADE_OF_INK STORM_OF_STEEL FAN_OF_KNIVES KNIFE_TRAP ACCURACY PHANTOM_BLADES",
    "attack": "DAGGER_THROW DAGGER_SPRAY SUCKER_PUNCH PREDATOR DASH POUNCE SKEWER BACKSTAB ASSASSINATE STRANGLE SLICE RICOCHET FLICK_FLACK PRECISE_CUT MEMENTO_MORI PINPOINT FINISHER FLECHETTES ECHOING_SLASH THE_HUNT",
    "block": "LEG_SWEEP BACKFLIP DODGE_AND_ROLL DEFLECT BLUR PIERCING_WAIL UNTOUCHABLE ESCAPE_PLAN MALAISE HAND_TRICK",
}.items()} | {"power": POWER_CARDS}


class ReplayedFight:
    """The real fight on the same engine that also tries the plans: after each choice it is repeated from its start."""

    def __init__(self, engine, problem, seed):
        self.engine, self.problem, self.seed, self.moves = engine, problem, seed, []

    def look(self):
        return self.engine.start(self.problem, self.seed, self.moves)


def fight(engine, problem, seed, rng):
    real, agent = ReplayedFight(engine, problem, seed), Agent(engine, rng)
    seen = real.look()
    first = last = summary(seen)
    while not seen["finished"] and len(real.moves) < 600:
        real.moves.append(agent.choose(problem, seed, real.moves, seen))
        seen = real.look()
        now = summary(seen)
        last = {**now, "turn": max(last["turn"], now["turn"]), "enemy_hp": now["enemy_hp"] if seen.get("enemies") else last["enemy_hp"]}
    return first, last


def best_way(rooms, place, elites=0, can_avoid=True):
    """Most room points on the way from this room to the boss.

    elites: how many elites I am ready for now. can_avoid: another room can be taken if I am no longer ready then."""
    room, following = rooms[place]
    wanted = room == "Elite" and elites > 0 and can_avoid
    after = [(row, col) for row, col in ((place[0] + 1, col) for col in following) if (row, col) in rooms]
    other = any(rooms[p][0] != "Elite" for p in after)
    points = picks.ELITE_READY_POINTS if wanted else picks.ROOM_POINTS.get(room, 0)
    return points + max((best_way(rooms, p, elites - wanted, other) for p in after), default=0)


def ready_for_elites(run, fought):
    """How many elites to walk to on purpose, with the HP and the deck I have now."""
    early = sum(card["id"] in picks.EARLY for card in run["deck"])
    ready = run["hp"] >= picks.ELITE_MIN_HP * run["max_hp"] and early >= picks.ELITE_MIN_EARLY
    return max(0, picks.ELITES_WANTED - fought) if ready else 0


class Run:
    def __init__(self):
        self.engine, self.fights = Fight(), Fight()

    def ask(self, request):
        """Send a move to the run. Returns what the engine says about a fight that has just started, or None."""
        return (parse(self.engine._ask(request)).extra or {}).get("combat")

    def see(self, what):
        return json.loads(self.engine._ask({"op": what}))

    def points(self, option, seen, rooms, last):
        """last: the option chosen just before, which tells what a card is being selected for."""
        kind, *what = option
        run = seen["run"]
        deck, health = [c["id"] for c in run["deck"]], run["hp"] / run["max_hp"]
        relics = [relic.split(".")[-1] for relic in run["relics"]]
        if kind in ("potion", "discard_potion"):
            return -10**6                                    # potions are only for fights
        if kind == "reward":
            return 2000 if what[0] != "CARDS" else 1000      # open every reward, cards last
        if kind == "card_reward":
            return picks.card_points(what[0], deck, relics, self.boss)
        if kind == "card_alt":
            return picks.SKIP_CARD
        if kind == "map":
            return best_way(rooms, tuple(what[:2]), self.elites) if tuple(what[:2]) in rooms else 0
        if kind == "rest":
            rest = picks.REST_BELOW is not None and health < picks.REST_BELOW
            return 0 if picks.REST_BELOW is None else 2 if what[0] == ("HEAL" if rest else "SMITH") else 1 if what[0] == "HEAL" else 0
        if kind == "event":
            return self.event_points(what[0], health)
        if kind == "buy":
            if what[0] == "CARD" and picks.card_points(what[1], deck, relics, self.boss) < picks.BUY_FROM:
                return -1
            return 2 if what[0] == picks.SHOP_FIRST else 1
        if kind == "relic":
            return 1
        if kind == "select":
            return self.select_points(what[0], deck, last, relics)
        if kind == "confirm":
            return 500
        return 0 if kind != "cancel" else -100

    @staticmethod
    def event_points(key, health):
        event, _, choice = key.partition(".pages.")
        page, _, choice = choice.partition(".options.")
        if event == "NEOW":
            return 2 if choice in picks.NEOW_FIRST else 0 if choice in picks.NEOW_NEVER else 1
        if event not in picks.EVENTS:
            return 0
        wanted, when_low = picks.EVENTS[event]
        if when_low and health < picks.HP_FOR_EVENTS:
            wanted = when_low
        leave = any(word in choice for word in ("EXIT", "GIVE_UP", "LEAVE", "OVERCOME"))
        return 1 if (choice == wanted if page == "INITIAL" else leave) else 0

    def select_points(self, card, deck, last, relics):
        """Which card to upgrade, to give away or to take."""
        why = " ".join(str(x) for x in last)
        if any(word in why for word in GIVE_AWAY):
            order = picks.REMOVE_FIRST
            return 100 if card in CURSES else 50 - order.index(card) if card in order else -picks.card_points(card, deck, relics, self.boss)
        if any(word in why for word in GET_CARD):
            return picks.card_points(card, deck, relics, self.boss)
        groups = [card] + [group for group, cards in GROUPS.items() if card in cards]
        places = [picks.UPGRADE_FIRST.index(g) for g in groups if g in picks.UPGRADE_FIRST]
        return 100 - min(places, default=len(picks.UPGRADE_FIRST))

    def play(self, seed, bosses=()):
        """bosses: play only if the boss is one of these. Returns None for the others."""
        rng = random.Random(seed)
        combat = self.ask({"op": "reset", "mode": "run", "character": "SILENT", "ascension": 10, "seed": seed,
                           "snapshots": True, "loop_cut": True, "stall_turns": 20})
        info = {"seed": seed, "won": False, "reached_boss": False, "died_to": "", "floor": 0, "fights": [], "taken": [], "offered": [], "rooms": [], "elites": [], "choices": [], "note": ""}
        plan = self.see("runinfo")
        self.boss = info["boss"] = plan["acts"][plan["act"]]["boss"]        # the map shows it to the player too
        if bosses and self.boss not in bosses:
            return None
        before, last_option = None, []
        for _ in range(3000):
            if combat:
                problem = {"encounter": combat["encounter"], "snapshot": json.dumps(before["snapshot"]) if not isinstance(before["snapshot"], str) else before["snapshot"]}
                boss = combat["room"] == "Boss"
                if boss:                                     # kept, so that this fight can be tried again alone
                    info["boss_fight"] = {"from_seed": seed, "hp": json.loads(problem["snapshot"])["current_hp"], "alpha_won_in_run": False, **problem}
                seen = self.see("state")
                while seen["decision"] != "Combat":          # a relic asks something first
                    self.ask({"op": "step", "action": 0})
                    seen = self.see("state")
                first, last = fight(self.fights, problem, f"{seed}F{combat['floor']}", rng)
                info["fights"].append({"room": combat["room"], "encounter": combat["encounter"], "floor": combat["floor"], "hp": first["my_hp"], "hp_in_run": seen["player"]["hp"],
                                       "hp_after": last["my_hp"] if last["won"] else 0, "won": last["won"], "turns": last["turn"], "enemy_hp_left": 0 if last["won"] else last["enemy_hp"]})
                info["floor"], info["reached_boss"] = combat["floor"], boss
                if boss or not last["won"]:
                    info["won"], info["died_to"] = bool(last["won"]), "" if last["won"] else combat["encounter"]
                    return info
                used = potions_used(first, last)
                combat = self.ask({"op": "resolve", "hp": last["my_hp"], "potions": used})
                continue
            seen = self.see("state")
            if seen["over"] or not seen.get("choices"):
                info["note"] = seen["decision"]
                info["died_to"] = "event or stuck"
                return info
            info["floor"], info["deck"], info["relics"] = seen["run"]["floor"], [c["id"] + "+" * c["up"] for c in seen["run"]["deck"]], seen["run"]["relics"]
            before = self.see("player")
            rooms = {(row, col): (room, following) for row, col, room, following in self.see("runinfo")["map"]} if seen["decision"] == "Map" else {}
            self.elites = ready_for_elites(seen["run"], info["rooms"].count("Elite"))
            points = [self.points(option, seen, rooms, last_option) for option in seen["choices"]]
            action = rng.choice([i for i, p in enumerate(points) if p == max(points)])
            option = seen["choices"][action]
            if seen["decision"] != "CardSelect":
                last_option = option
            if option[0] in ("event", "rest", "buy", "select", "bundle"):
                info["choices"].append([seen["run"]["floor"], round(seen["run"]["hp"] / seen["run"]["max_hp"], 2), last_option[1:3], option, [o[1:3] for o in seen["choices"]]])
            if seen["decision"] == "CardReward":
                info["offered"].append([o[1] for o in seen["choices"]])
                info["taken"].append(option[1])
            if option[0] == "map" and tuple(option[1:3]) in rooms:
                info["rooms"].append(rooms[tuple(option[1:3])][0])
                if info["rooms"][-1] == "Elite":
                    info["elites"].append([seen["run"]["floor"], round(seen["run"]["hp"] / seen["run"]["max_hp"], 2), bool(self.elites)])
            combat = self.ask({"op": "step", "action": action})
        info["note"] = "too many moves"
        return info

    def close(self):
        self.engine.close()
        self.fights.close()
