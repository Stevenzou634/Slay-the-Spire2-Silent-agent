"""MY AGENT. How it thinks:

1. Copy the fight and replace everything I cannot know (draw order, later luck).
2. In the copy, try PLANS random ways to play this turn, up to the start of my next turn.
3. Give every result points with score.py and keep the best plan.
4. Play that plan. As soon as something turns out differently (a card was drawn), think again.
"""
import random

import score
from engine.fight import card_name, summary

PLANS = 100          # ways to play that are tried each time the agent thinks
STOP_EARLY = 0.1     # chance to end the turn although cards could still be played
POTION_PLANS = 0.5   # share of the plans that may use potions; the others show how the turn goes without
MAX_MOVES = 25       # moves in one plan


def random_option(seen, rng, potions=True):
    options = seen["choices"]
    end = [i for i, option in enumerate(options) if option[0] == "end_turn"]
    skip = ("end_turn", "discard_potion") if potions else ("end_turn", "discard_potion", "potion")
    other = [i for i, option in enumerate(options) if option[0] not in skip]
    if end and (not other or rng.random() < STOP_EARLY):
        return end[0]
    return rng.choice(other or range(len(options)))


class Agent:
    def __init__(self, copy, rng):
        self.copy, self.rng, self.plan = copy, rng, []

    def try_plan(self, problem, seed, moves, luck):
        """One random way to play this turn. Returns (points, [(option, what I expect to see next)])."""
        seen = self.copy.start(problem, seed, moves, new_luck=luck)
        before, steps, cards = summary(seen), [], []
        potions = self.rng.random() < POTION_PLANS
        while not seen["finished"] and seen.get("player_turn") == before["turn"] and len(steps) < MAX_MOVES:
            option = random_option(seen, self.rng, potions)
            cards += card_name(seen, option)
            seen = self.copy.play(option)
            steps.append((option, seen))
        after = summary(seen)
        after["cards_played"] = cards
        return score.score(before, after), steps

    def choose(self, problem, seed, moves, seen):
        if self.plan and self.plan[0][0] == seen:       # everything as expected: keep going
            option, expected = self.plan[0][1]
        else:
            luck = self.rng.randrange(2**31)            # the same luck for all plans, so they compare fairly
            tries = [self.try_plan(problem, seed, moves, luck) for _ in range(PLANS)]
            best = max(tries, key=lambda t: t[0])[1]
            views = [seen] + [view for _, view in best]
            self.plan = list(zip(views, best))
            option, expected = best[0]
        self.plan = self.plan[1:]
        return option


class RandomAgent:
    """The comparison: plays any allowed option."""
    def __init__(self, copy, rng):
        self.rng = rng

    def choose(self, problem, seed, moves, seen):
        return random_option(seen, self.rng)
