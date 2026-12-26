"""MY RULES OUTSIDE OF FIGHTS: which card to take, where to walk, rest or upgrade. This is a file to change.

Every option gets points and the agent takes the option with the most points (equal points: by luck).
"""

# ---------- CARDS ----------
TAKE_FIRST = """
POISONED_STAB DEADLY_POISON SNAKEBITE BOUNCING_FLASK HAZE NOXIOUS_FUMES
BLADE_DANCE LEADING_STRIKE CLOAK_AND_DAGGER INFINITE_BLADES
DAGGER_THROW DAGGER_SPRAY SUCKER_PUNCH PREDATOR DASH POUNCE SKEWER BACKSTAB ASSASSINATE STRANGLE
FOOTWORK LEG_SWEEP ADRENALINE
""".split()
TAKE = """
SLICE RICOCHET FLICK_FLACK PRECISE_CUT MEMENTO_MORI PINPOINT FINISHER FLECHETTES ECHOING_SLASH THE_HUNT
BUBBLE_BUBBLE OUTBREAK CORROSIVE_WAVE ENVENOM ACCELERANT MIRAGE
HIDDEN_DAGGERS UP_MY_SLEEVE BLADE_OF_INK STORM_OF_STEEL FAN_OF_KNIVES KNIFE_TRAP ACCURACY PHANTOM_BLADES
SERPENT_FORM AFTERIMAGE WELL_LAID_PLANS TOOLS_OF_THE_TRADE SPEEDSTER ABRASIVE
BACKFLIP DODGE_AND_ROLL DEFLECT BLUR PIERCING_WAIL UNTOUCHABLE ACROBATICS ESCAPE_PLAN MALAISE EXPOSE
""".split()
NEVER = """
ANTICIPATE BULLET_TIME BURST CALCULATED_GAMBLE EXPERTISE SIDESTEP GRAND_FINALE HAND_TRICK MASTER_PLANNER MURDER
NIGHTMARE PREPARED REFLEX SHADOW_STEP SHADOWMELD TACTICIAN TRACKING
""".split()
SKIP_CARD = 5            # taking no card. The lists above are worth 20, 10 and 0
OTHER_CARD = 6           # cards in none of the lists, such as colorless ones

# ---------- CAMPFIRE ----------
REST_BELOW = 0.6         # rest if my HP is below this share, else upgrade a card. None = by luck
UPGRADE_FIRST = ["poison", "blade", "NEUTRALIZE", "power", "attack", "block", "SURVIVOR", "DEFEND_SILENT", "STRIKE_SILENT"]

# ---------- MAP: the agent walks the way to the boss with the most points in total ----------
ROOM_POINTS = {"Monster": 1, "Elite": -3, "Unknown": 1, "RestSite": 3, "Shop": 1, "Treasure": 0}

# ---------- SHOP ----------
SHOP_FIRST = "REMOVAL"   # REMOVAL, CARD, RELIC or POTION: what to buy first. Only cards from TAKE_FIRST are bought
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


def card_points(card, deck):
    """deck: names of the cards I have now, so a rule can look at them, for example at deck.count(card)."""
    return 20 if card in TAKE_FIRST else 10 if card in TAKE else 0 if card in NEVER else OTHER_CARD
