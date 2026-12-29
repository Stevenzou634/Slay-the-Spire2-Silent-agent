# Slay the Spire 2 Silent agent

A small program that plays the card game Slay the Spire 2 on its own. It uses no machine learning: it tries many ways to play a turn in a simulator with the real rules and picks the best one with hand-written scoring rules.

**The game in short:** Slay the Spire 2 is a single-player strategy game. The player starts with a small deck of weak cards, fights monsters in turns, and picks new cards along the way. The game has three parts, called acts, and each act ends with a boss, a much stronger enemy. Losing one fight ends the whole run. Much is hidden or random, such as the order of the cards and the rewards, so the program has to decide without knowing what comes next.

**The task here:** the program plays one character, the Silent, at a high difficulty level (Ascension 10). The current goal is to win Act 1, which means reaching its boss and beating it. This is work in progress.

## How it works

1. **Fights** (`agent.py`): every turn the agent tries 100 random plans on a copy of the fight and plays the one with the best score. What a player cannot know, such as the order of the draw pile, is replaced by other luck in the copy.
2. **Scoring** (`score.py`): the rules that say what a good turn is, such as HP lost, damage, poison, potions used and power cards played.
3. **Choices outside of fights** (`picks.py`): cards, upgrades, rest sites, routes, shops and events.

## Results

| Test | Result |
|---|---|
| Act 1 boss fights, exam set, version 1 | 142/182 (78%) |
| Act 1 boss fights, exam set, version 3 | 155/182 (85%) |
| Act 1 boss fights, exam set, random play | 19/182 (10%) |
| All of Act 1 alone, practice runs, version 4 | 32/100 (32%) |
| All of Act 1 alone, practice runs, between versions 4 and 5 (corrected card list) | 110/300 (37%) |
| All of Act 1 alone, practice runs, version 5 | 130/300 (43%) |
| All of Act 1 alone, practice runs, version 6 | 136/300 (45%) |
| All of Act 1 alone, practice runs, version 7 | 155/300 (52%) |
| All of Act 1 alone, new exam runs, version 6 | 39/100 (39%) |
| All of Act 1 alone, new exam runs, version 7 | 46/100 (46%) |

**Boss fights.** The exam set has 91 fights, each played with 2 different card draws. The decks in these fights come from runs played by AlphaDefect, a much stronger program trained with reinforcement learning. The rules were tuned on separate practice fights.

**Compared with AlphaDefect.** AlphaDefect won 87 of the same 91 boss fights (96%) in its own runs, with other card draws. Version 3 of this agent won 85%, so there is still a clear gap.

**All of Act 1.** The practice runs were used to choose the rules. The 100 exam runs were played only after the rules of version 7 were written, but their result was also considered when choosing version 7 over version 6. On these 100 runs version 7 won 46 and version 6 won 39. This difference alone is too small to be sure that version 7 is better (p = 0.19). On the 300 practice runs the difference is clearer (155 against 136 wins, p = 0.03).

Version 6 adds rules for single bosses. On the 106 practice runs with Lagavulin Matriarch, letting her sleep raised the wins from 35 to 44.

Version 7 is the current version. It finishes normal monsters one after the other instead of spreading damage, and has its own rule for the two Cultists.

Details of each version are in `versions/*/RESULTS.md`.

## Files

| Path | What it is |
|---|---|
| `agent.py`, `score.py`, `picks.py` | The agent and its rules |
| `run_fights.py` | Plays Act 1 boss fights and counts the wins |
| `run_act1.py` | Plays all of Act 1 |
| `engine/` | Connection to the simulator and the scripts that collected the fights |
| `data/` | The practice and exam fights |
| `versions/` | A copy of each saved version with its results |
| `play/`, `play.bat` | A local page to play the agent's boss fights by hand and compare every turn with it |
| `ingame/`, `play_in_game.bat` | Service that gives suggestions inside the game, for every screen outside of fights. It needs a separate game mod, which is not included here |

## How to run

This repository does not run on its own. It needs [AlphaDefect](https://github.com/hmty-CHEN/AlphaDefect-Public), set up by its own instructions at `~/sts2-ai/AlphaDefect-Public` on Linux or WSL, and your own copy of the game.

```
python run_fights.py --fights 30
python run_act1.py --runs 12
```

## How this project was made

Laien (Steven) Zou set the goals, designed the playing style, contributed many of the rules and several of the main scoring weights, and decided which versions to keep. [Claude Code](https://claude.com/claude-code), an AI coding tool, wrote the code, ran the experiments, and suggested other rules and the remaining weights, under that direction.

## Credits

- The simulator is [AlphaDefect](https://github.com/hmty-CHEN/AlphaDefect-Public) by Qiyue Chen (MIT license, see `NOTICE.md`). Its code and model are not included here.
- Slay the Spire 2 is a game by Mega Crit. This project is not affiliated with or endorsed by Mega Crit, and contains no game files.
