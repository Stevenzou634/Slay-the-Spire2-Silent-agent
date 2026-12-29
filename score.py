"""MY SCORING RULES. This is the file to change.

The agent tries many ways to play the current turn in a copy of the fight, lets the enemy act,
and then asks this file: how good is the result? It plays the way with the highest score.
"""

# ---------- CHANGE THESE ----------
PER_HP_I_LOSE = -2       # should be negative: losing HP is bad
PER_DAMAGE = 0.3         # for every HP the enemies lose
PER_POISON = 3           # for every poison on the enemies after their turn
PER_POTION_USED = -20    # should be negative: -20 is worth 10 HP, as I pay -2 per HP
PER_EARLY_POTION = 10    # for the potions below instead: positive, so they are used as soon as possible
EARLY_POTIONS = [        # they help again every turn, so the earlier the better
    "STRENGTH_POTION", "DEXTERITY_POTION", "FYSH_OIL", "MAZALETHS_GIFT", "POWER_POTION",
    "HEART_OF_IRON", "LIQUID_BRONZE", "POWDERED_DEMISE", "TOUCH_OF_INSANITY",
]
POWER_CARD_HP = 3.5      # how many HP I would give up to play a power card on turn 1
POWER_CARD_HP_LESS = 0   # and how many HP less for every later turn (0 = the same on every turn)
POWER_CARD_OTHER_HP = {  # power cards with another number for turn 1, for example "SERPENT_FORM": 2,
}
MINION_DAMAGE_TIMES = 2  # damage to minions counts this many times (1 = same as the boss)
WEAKEST_MINION_TIMES = 3 # the same, but for the minion with the least HP left: finish it first
PER_MINION_KILLED = 6    # extra points for every minion that dies

# Fights against several normal monsters (no boss with minions): finish one after the other
WEAKEST_MONSTER_TIMES = 3    # damage to the monster with the least HP left counts this many times (1 = no difference)
PER_MONSTER_KILLED = 6       # extra points for every monster that dies

# The two Cultists only: first the one that hits hard from the start (11 damage, about 40 HP), then the other (3 damage,
# about 53 HP). Both get stronger every turn, so be quick: damage counts more than usual
CULTIST_PER_DAMAGE = 0.6     # used instead of PER_DAMAGE in this fight
CULTIST_FIRST_TIMES = 3      # damage to the first one counts this many times (used instead of WEAKEST_MONSTER_TIMES)

# The Kin only: kill one follower, then the other, then the priest. Damage counts this many times while a follower lives:
KIN_OTHER_FOLLOWER_TIMES = 2 # the follower that is not the first target. 1 (stricter order) won 95 instead of 102 of 132
KIN_PRIEST_TIMES = 1         # the priest. 0.3 was part of the same test

# Waterfall Giant only: it explodes one turn after its HP reaches 0
WEAK_BEFORE_BLAST = 24   # the giant is Weak when my last turn before the explosion starts
GIANT_PER_HP_I_LOSE = -3 # used instead of PER_HP_I_LOSE in this fight
GIANT_PER_DAMAGE = 0.6   # used instead of PER_DAMAGE in this fight
GIANT_PER_POTION_USED = -30  # also worth 10 HP, as I pay -3 per HP in this fight

# Lagavulin Matriarch only: she sleeps for 3 turns, and losing any HP wakes her (poison too)
PER_SLEEP_TURN_LOST = -30    # woken too early: for every turn she would have slept longer. Her last turn asleep is free
POWER_CARD_HP_ASLEEP = 3.5   # used instead of POWER_CARD_HP while she sleeps
# ----------------------------------

WIN = 1000               # the fight is won
LOSE = -1000             # I am dead

from engine.fight import POWER_CARDS, damage_to_weakest, potions_used  # noqa: E402


def score(before, after):
    """before: the fight now. after: the same fight when my next turn starts."""
    if after["lost"]:
        return LOSE
    points = WIN if after["won"] else 0
    giant = before["boss"] == "WATERFALL_GIANT"
    per_hp = GIANT_PER_HP_I_LOSE if giant else PER_HP_I_LOSE
    per_potion = GIANT_PER_POTION_USED if giant else PER_POTION_USED
    per_damage = GIANT_PER_DAMAGE if giant else PER_DAMAGE
    cultists = before["boss"] in ("CALCIFIED_CULTIST", "DAMP_CULTIST")
    if cultists:
        per_damage = CULTIST_PER_DAMAGE
    kin = before["boss"] == "KIN_PRIEST" and before["minions"]
    if kin:
        per_damage *= KIN_PRIEST_TIMES
    points += per_hp * (before["my_hp"] - after["my_hp"])
    points += per_damage * (before["boss_hp"] - after["boss_hp"])
    weakest = damage_to_weakest(before, after)
    others = before["minion_hp"] - after["minion_hp"] - weakest
    points += PER_DAMAGE * WEAKEST_MINION_TIMES * weakest
    points += PER_DAMAGE * (KIN_OTHER_FOLLOWER_TIMES if kin else MINION_DAMAGE_TIMES) * others
    points += PER_MINION_KILLED * max(0, len(before["minions"]) - len(after["minions"]))
    if cultists:
        first = min(before["others"])                # the one with the lower max HP
        left = [enemy for enemy in after["others"] if enemy[0] == first[0]]
        if first[0] < 50:
            points += per_damage * (CULTIST_FIRST_TIMES - 1) * (first[1] - (left[0][1] if left else 0))
    elif len(before["others"]) > 1:
        points += PER_DAMAGE * (WEAKEST_MONSTER_TIMES - 1) * damage_to_weakest(before, after, "others")
    if len(before["others"]) > 1:
        points += PER_MONSTER_KILLED * max(0, len(before["others"]) - len(after["others"]))
    if after["blast"] and after["enemy_weak"]:
        points += WEAK_BEFORE_BLAST
    points += PER_POISON * after["poison"]
    if before["asleep"] > 1 and not after["asleep"]:
        points += PER_SLEEP_TURN_LOST * (before["asleep"] - 1)
    for card in after["cards_played"]:
        if card in POWER_CARDS:
            hp = POWER_CARD_OTHER_HP.get(card, POWER_CARD_HP_ASLEEP if before["asleep"] else POWER_CARD_HP) - POWER_CARD_HP_LESS * (before["turn"] - 1)
            points += -per_hp * max(0, hp)
    for name in potions_used(before, after):
        points += PER_EARLY_POTION if name in EARLY_POTIONS else per_potion
    return points

# More things you can use later, in both before and after:
#   enemy_hp (boss and minions together), my_block, my_strength, my_dexterity, enemy_weak, enemy_vulnerable, enemy_strength, turn, cards_in_deck,
#   cards_played (only in after), boss (its name), blast (damage of the explosion if it comes next, else 0)
