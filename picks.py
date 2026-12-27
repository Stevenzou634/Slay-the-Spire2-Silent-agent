"""MY RULES OUTSIDE OF FIGHTS: which card to take, where to walk, rest or upgrade. This is a file to change.

Every option gets points and the agent takes the option with the most points (equal points: by luck).
"""

# ---------- CARDS: points = the list the card is in
#            + PER_FRIEND for every card of the same system in my deck + EARLY_POINTS while my deck lacks early cards ----------
TAKE_FIRST = """
DEADLY_POISON SNAKEBITE BOUNCING_FLASK NOXIOUS_FUMES BLADE_DANCE LEADING_STRIKE CLOAK_AND_DAGGER DAGGER_THROW
DASH SKEWER FOOTWORK LEG_SWEEP ADRENALINE AFTERIMAGE BACKFLIP BLADE_OF_INK
ECHOING_SLASH OUTBREAK PIERCING_WAIL WELL_LAID_PLANS
""".split()
TAKE = """
DAGGER_SPRAY SUCKER_PUNCH PREDATOR POUNCE STRANGLE PRECISE_CUT PINPOINT FLECHETTES
THE_HUNT HIDDEN_DAGGERS UP_MY_SLEEVE FAN_OF_KNIVES SERPENT_FORM TOOLS_OF_THE_TRADE ABRASIVE DODGE_AND_ROLL
DEFLECT BLUR ESCAPE_PLAN MALAISE EXPOSE ASSASSINATE BACKSTAB HAND_TRICK
HAZE INFINITE_BLADES POISONED_STAB
""".split()
WITH_SYSTEM = """
ACCELERANT BUBBLE_BUBBLE MIRAGE BURST ENVENOM CORROSIVE_WAVE ACCURACY PHANTOM_BLADES
KNIFE_TRAP STORM_OF_STEEL FINISHER REFLEX TACTICIAN PREPARED CALCULATED_GAMBLE MASTER_PLANNER
SHADOW_STEP EXPERTISE BULLET_TIME SLICE RICOCHET FLICK_FLACK MEMENTO_MORI ACROBATICS
SIDESTEP UNTOUCHABLE
""".split()
NEVER = """
GRAND_FINALE MURDER NIGHTMARE TRACKING ANTICIPATE SHADOWMELD SPEEDSTER
""".split()

EARLY = """
POISONED_STAB DEADLY_POISON SNAKEBITE BOUNCING_FLASK HAZE BLADE_DANCE LEADING_STRIKE CLOAK_AND_DAGGER
DAGGER_THROW DAGGER_SPRAY SUCKER_PUNCH PREDATOR DASH POUNCE SKEWER BACKSTAB
ASSASSINATE STRANGLE SLICE RICOCHET FLICK_FLACK PRECISE_CUT MEMENTO_MORI ECHOING_SLASH
THE_HUNT FLECHETTES PINPOINT
""".split()              # good enough alone to win the first fights, better than Strikes
EARLY_POINTS = 10        # extra points for an EARLY card ...
EARLY_ENOUGH = 4         # ... until my deck has this many of them

SYSTEMS = {              # a card can be in several systems
    "poison": """
        DEADLY_POISON POISONED_STAB SNAKEBITE BOUNCING_FLASK HAZE NOXIOUS_FUMES BUBBLE_BUBBLE OUTBREAK
        ACCELERANT MIRAGE BURST ENVENOM CORROSIVE_WAVE ADRENALINE BACKFLIP""".split(),
    "poison_draw": """
        CORROSIVE_WAVE ACROBATICS BACKFLIP PREPARED EXPERTISE ADRENALINE CALCULATED_GAMBLE ESCAPE_PLAN
        TOOLS_OF_THE_TRADE REFLEX SPEEDSTER BULLET_TIME MIRAGE BURST SIDESTEP TACTICIAN""".split(),
    "blade": """
        BLADE_DANCE LEADING_STRIKE CLOAK_AND_DAGGER HIDDEN_DAGGERS UP_MY_SLEEVE BLADE_OF_INK STORM_OF_STEEL INFINITE_BLADES
        FAN_OF_KNIVES KNIFE_TRAP ACCURACY PHANTOM_BLADES FINISHER AFTERIMAGE SERPENT_FORM ENVENOM
        ADRENALINE BACKFLIP BULLET_TIME""".split(),
    "sly": """
        REFLEX TACTICIAN FLICK_FLACK RICOCHET UNTOUCHABLE ABRASIVE HAND_TRICK MASTER_PLANNER
        ACROBATICS PREPARED DAGGER_THROW HIDDEN_DAGGERS CALCULATED_GAMBLE STORM_OF_STEEL SHADOW_STEP MEMENTO_MORI
        TOOLS_OF_THE_TRADE ADRENALINE BACKFLIP CORROSIVE_WAVE ESCAPE_PLAN SIDESTEP SLICE SPEEDSTER""".split(),
}
TAKE_FIRST_POINTS, TAKE_POINTS, WITH_SYSTEM_POINTS = 20, 10, 0
PER_FRIEND = 4           # for every card in my deck that shares a system with the new card
MOST_FRIENDS = 5         # more friends than this count no further

POISON = """
DEADLY_POISON POISONED_STAB SNAKEBITE BOUNCING_FLASK HAZE NOXIOUS_FUMES OUTBREAK
""".split()
BLOCK = """
DEFLECT DODGE_AND_ROLL BACKFLIP FOOTWORK LEG_SWEEP BLUR ESCAPE_PLAN DASH PIERCING_WAIL MALAISE HAND_TRICK ABRASIVE AFTERIMAGE
""".split()
BLADES = """
BLADE_DANCE LEADING_STRIKE CLOAK_AND_DAGGER INFINITE_BLADES HIDDEN_DAGGERS UP_MY_SLEEVE BLADE_OF_INK STORM_OF_STEEL FAN_OF_KNIVES
""".split()
ATTACKS = """
DAGGER_THROW DAGGER_SPRAY SUCKER_PUNCH PREDATOR POUNCE SKEWER BACKSTAB ASSASSINATE STRANGLE SLICE RICOCHET FLICK_FLACK
PRECISE_CUT MEMENTO_MORI ECHOING_SLASH THE_HUNT PINPOINT FLECHETTES
""".split()
POISON_POINTS = 8        # extra points for the POISON cards
BLOCK_POINTS = 8         # extra points for the BLOCK cards
ATTACKS_ENOUGH = 2       # with this many ATTACKS and BLADES together, no more EARLY_POINTS for them ...
TOO_MANY_ATTACKS_POINTS = -10    # ... and this instead
BLADE_POINTS = -10       # blades need help. This and the line above do not count for blades once I have one of these:
BLADE_HELPERS = ["ACCURACY"]
BLADE_RELICS = """
ORNAMENTAL_FAN VAJRA KUNAI SHURIKEN HELICAL_DART KUSARIGAMA DAUGHTER_OF_THE_WIND NUNCHAKU
""".split()

# The map shows the boss from the start, so cards can be picked for it.
BOSS_MORE = {
    "THE_KIN_BOSS": """
        ECHOING_SLASH NOXIOUS_FUMES DAGGER_SPRAY FLICK_FLACK HAZE OUTBREAK FAN_OF_KNIVES CORROSIVE_WAVE""".split(),
    "WATERFALL_GIANT_BOSS": POISON,
    "LAGAVULIN_MATRIARCH_BOSS": POISON + """          # power cards: she sleeps for 3 turns, time to play them
        SERPENT_FORM FOOTWORK AFTERIMAGE WELL_LAID_PLANS TOOLS_OF_THE_TRADE""".split(),
}
BOSS_LESS = {
    "THE_KIN_BOSS": [c for c in ATTACKS if c not in BOSS_MORE["THE_KIN_BOSS"]] + ["DEADLY_POISON", "POISONED_STAB", "SNAKEBITE"],
    "LAGAVULIN_MATRIARCH_BOSS": BLADES,          # does not count once I have Accuracy
}
BOSS_MORE_POINTS = 10
WEAK_CARDS = "LEG_SWEEP HAZE SUCKER_PUNCH MALAISE".split()    # besides Neutralize, which every Silent has
WEAK_ENOUGH = 2          # Waterfall Giant: BOSS_MORE_POINTS for these too, until I have this many (Weak for its explosion)
BOSS_LESS_POINTS = -8

SKIP_CARD = 5            # taking no card. So a WITH_SYSTEM card needs two friends, or has to be an EARLY card while they lack
OTHER_CARD = 6           # cards in none of the lists, such as colorless ones
BUY_FROM = 20            # cards with at least this many points are bought

# ---------- CAMPFIRE ----------
REST_BELOW = 0.6         # rest if my HP is below this share, else upgrade a card. None = by luck
UPGRADE_FIRST = ["poison", "blade", "NEUTRALIZE", "power", "attack", "block", "SURVIVOR", "DEFEND_SILENT", "STRIKE_SILENT"]

# ---------- MAP: the agent walks the way to the boss with the most points in total ----------
ROOM_POINTS = {"Monster": 1, "Elite": -3, "Unknown": 1, "RestSite": 3, "Shop": 1, "Treasure": 0}
ELITES_WANTED = 0        # walk to an elite on purpose until I have fought this many. 0 = always avoid them
ELITE_READY_POINTS = 5   # points for that elite, instead of the Elite points above, but only if ...
ELITE_MIN_HP = 0.7       # ... my HP is at least this share now
ELITE_MIN_EARLY = 3      # ... and my deck has at least this many EARLY cards

# ---------- SHOP ----------
SHOP_FIRST = "REMOVAL"   # REMOVAL, CARD, RELIC or POTION: what to buy first
REMOVE_FIRST = ["STRIKE_SILENT", "DEFEND_SILENT"]    # curses always go first

# ---------- EVENTS ----------
HP_FOR_EVENTS = 0.5      # below this share of my HP, never choose an option that costs HP
EVENTS = {               # event: (my choice, choice when my HP is low)
    "AROMA_OF_CHAOS": ("MAINTAIN_CONTROL", None), "BYRDONIS_NEST": ("EAT", None),
    "DENSE_VEGETATION": ("TRUDGE_ON", "REST"), "JUNGLE_MAZE_ADVENTURE": ("JOIN_FORCES", None),
    "LUMINOUS_CHOIR": ("REACH_INTO_THE_FLESH", None), "MORPHIC_GROVE": ("LONER", None),
    "SAPPHIRE_SEED": ("EAT", None), "SUNKEN_STATUE": ("GRAB_SWORD", None),
    "TABLET_OF_TRUTH": ("SMASH", None), "UNREST_SITE": ("REST", None),
    "WELLSPRING": ("BOTTLE", None), "WHISPERING_HOLLOW": ("GOLD", None), "WOOD_CARVINGS": ("TORUS", None),
    "ABYSSAL_BATHS": ("ABSTAIN", None), "DROWNING_BEACON": ("BOTTLE", None),
    "ENDLESS_CONVEYOR": ("OBSERVE_CHEF", None), "PUNCH_OFF": ("NAB", None),
    "SPIRALING_WHIRLPOOL": ("OBSERVE", "DRINK"), "SUNKEN_TREASURY": ("FIRST_CHEST", None),
    "DOORS_OF_LIGHT_AND_DARK": ("LIGHT", None), "TRASH_HEAP": ("GRAB", None),
    "WATERLOGGED_SCRIPTORIUM": ("BLOODY_INK", None), "BRAIN_LEECH": ("SHARE_KNOWLEDGE", None),
    "ROOM_FULL_OF_CHEESE": ("GORGE", None), "SLIPPERY_BRIDGE": ("OVERCOME", None),
    "TEA_MASTER": ("BONE_TEA", None), "THE_LEGENDS_WERE_TRUE": ("NAB_THE_MAP", None),
    "SELF_HELP_BOOK": ("READ_THE_BACK", None), "THIS_OR_THAT": ("PLAIN", "ORNATE"),
}

# ---------- START OF THE RUN: Neow's gifts ----------
NEOW_FIRST = "SMALL_CAPSULE LOST_COFFER SCROLL_BOXES PRECISE_SCISSORS NEOWS_TALISMAN POMANDER GOLDEN_PEARL PHIAL_HOLSTER".split()
NEOW_NEVER = "CURSED_PEARL NEOWS_BONES PRECARIOUS_SHEARS LEAFY_POULTICE SILKEN_TRESS NEOWS_SACRIFICE DOWSING_ROD HEFTY_TABLET LARGE_CAPSULE SILVER_CRUCIBLE".split()
# --------------------------------------------------------------


def card_points(card, deck, relics=(), boss=""):
    """deck, relics: names of the cards and relics I have now. boss: the boss that the map shows."""
    if card in NEVER:
        return 0
    points = (TAKE_FIRST_POINTS if card in TAKE_FIRST else TAKE_POINTS if card in TAKE
              else WITH_SYSTEM_POINTS if card in WITH_SYSTEM else OTHER_CARD)
    friends = max((sum(c in cards for c in deck) for cards in SYSTEMS.values() if card in cards), default=0)
    points += PER_FRIEND * min(friends, MOST_FRIENDS)
    if card not in WITH_SYSTEM:
        points += POISON_POINTS * (card in POISON) + BLOCK_POINTS * (card in BLOCK)
    wants_weak = boss == "WATERFALL_GIANT_BOSS" and card in WEAK_CARDS and sum(c in WEAK_CARDS for c in deck) < WEAK_ENOUGH
    if card in BOSS_MORE.get(boss, []) or wants_weak:
        points += BOSS_MORE_POINTS
    if card in BOSS_LESS.get(boss, []) and not (card in BLADES and any(c in BLADE_HELPERS for c in deck)):
        points += BOSS_LESS_POINTS
    attacks = sum(c in ATTACKS or c in BLADES for c in deck)
    is_attack = card in ATTACKS or card in BLADES
    blades_work = any(c in BLADE_HELPERS for c in deck) or any(r in BLADE_RELICS for r in relics)
    if card in EARLY and sum(c in EARLY for c in deck) < EARLY_ENOUGH and not (is_attack and attacks >= ATTACKS_ENOUGH):
        points += EARLY_POINTS
    if card in BLADES and blades_work:
        return points
    if card in BLADES:
        points += BLADE_POINTS
    if is_attack and attacks >= ATTACKS_ENOUGH:
        points += TOO_MANY_ATTACKS_POINTS
    return points
