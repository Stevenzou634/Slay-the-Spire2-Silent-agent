"""Connects the agent to the real game rules (the unmodified AlphaDefect engine)."""
import json
import sys
from pathlib import Path

ALPHA = Path.home() / "sts2-ai/AlphaDefect-Public/game-v0.111.0"
sys.path.insert(0, str(ALPHA / "python"))
from sts2env.env import Sts2Env  # noqa: E402


POWER_CARDS = set((Path(__file__).parent / "power_cards.txt").read_text().split())


class Fight:
    """One engine process that plays one fight at a time."""

    def __init__(self):
        self.env = Sts2Env()

    def _ask(self, request):
        self.env._proc.send(request)
        return self.env._proc.recv()

    def start(self, problem, seed, moves=(), new_luck=None):
        """Start a fight and repeat `moves`. With new_luck, everything the player cannot know
        (order of the draw pile, all later random results) is then replaced by other luck."""
        request = {"op": "reset", "mode": "combat", "loop_cut": True, "stall_turns": 20, "replay": list(moves),
                   "spec": {"character": "SILENT", "ascension": 10, "seed": seed, "act": 0, "room": "Boss",
                            "encounter": problem["encounter"], "player_snapshot": problem["snapshot"]}}
        if new_luck is not None:
            request["reseed"] = new_luck
        self._ask(request)
        return self.look()

    def play(self, option):
        self._ask({"op": "step", "action": option})
        return self.look()

    def look(self):
        """What a player can see. The order of the draw pile is hidden by sorting it."""
        seen = json.loads(self._ask({"op": "state"}))
        seen.pop("rng_counters", None)
        if "draw" in seen:
            seen["draw"] = sorted(seen["draw"], key=str)
        seen["finished"] = bool(seen["over"] or not seen["in_combat"] or not seen.get("choices"))
        return seen

    def close(self):
        self.env.close()


def power(creature, name):
    return sum(amount for key, amount in creature.get("powers", []) if key == name)


def card_name(seen, option):
    """[name] of the card that this option plays, or [] if it is not a card."""
    kind, *where = seen["choices"][option]
    return [seen["hand"][where[0]]["id"]] if kind == "play" else []


def potions_used(before, after):
    """Names of the potions that are gone."""
    left = list(after["potion_names"])
    return [p for p in before["potion_names"] if not (p in left and (left.remove(p) or True))]


def damage_to_weakest(before, after, group="minions"):
    """HP lost by the enemy of this group that had the least HP. Dead enemies vanish, so they are matched by max HP."""
    if not before[group]:
        return 0
    place = min(range(len(before[group])), key=lambda i: before[group][i][1])
    max_hp, hp = before[group][place]
    if len(after[group]) == len(before[group]):
        return hp - after[group][place][1]
    twins = sum(m == max_hp for m, _ in before[group])
    left = [h for m, h in after[group] if m == max_hp]
    return hp - left[0] if left and twins == 1 else hp    # with twins, assume the weaker one died


def summary(seen):
    """The few numbers that score.py works with."""
    me = seen.get("player") or seen.get("run") or {}
    # Waterfall Giant gets a placeholder of a billion HP in its last phase: count that as 0.
    enemies = [e for e in seen.get("enemies", []) if e["alive"]]
    won = seen["finished"] and bool(seen["won"])
    minions = [] if won else [(e["max_hp"], e["hp"]) for e in enemies if power(e, "MINION_POWER") and e["hp"] < 100_000]
    minion_hp = sum(hp for _, hp in minions)
    enemy_hp = 0 if won else sum(e["hp"] for e in enemies if e["hp"] < 100_000)
    others = [] if won else [(e["max_hp"], e["hp"]) for e in enemies if not power(e, "MINION_POWER") and e["hp"] < 100_000]
    cards = [c for pile in ("hand", "draw", "discard") for c in seen.get(pile, [])]
    return {
        "won": won, "lost": seen["finished"] and not won,
        "my_hp": me.get("hp", 0), "my_block": me.get("block", 0),
        "my_strength": power(me, "STRENGTH_POWER"), "my_dexterity": power(me, "DEXTERITY_POWER"),
        "enemy_hp": enemy_hp, "minions": minions, "others": others, "minion_hp": minion_hp, "boss_hp": enemy_hp - minion_hp,
        "boss": next((e["id"] for e in enemies if not power(e, "MINION_POWER")), ""),
        "blast": 0 if won else sum(i[1] for e in enemies if e.get("move") == "EXPLODE_MOVE" for i in e["intents"]),
        "poison": 0 if won else sum(power(e, "POISON_POWER") for e in enemies),
        "asleep": sum(power(e, "ASLEEP_POWER") for e in enemies),     # turns until Lagavulin wakes up
        "enemy_weak": sum(power(e, "WEAK_POWER") for e in enemies),
        "enemy_vulnerable": sum(power(e, "VULNERABLE_POWER") for e in enemies),
        "enemy_strength": sum(power(e, "STRENGTH_POWER") for e in enemies),
        "potions": sum(p is not None for p in me.get("potions", [])),
        "potion_names": [p for p in me.get("potions", []) if p],
        "turn": seen.get("player_turn", 0), "cards_in_deck": len(cards),
    }
