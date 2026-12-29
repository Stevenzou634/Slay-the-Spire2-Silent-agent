# Version 7 (2026-12-27, Toronto): finish normal monsters one after the other

Version 6 plus two fight rules: focus the monster with the least HP, and Steven's way to fight the two Cultists.

| Test | Version 6 | Version 7 |
|---|---|---|
| Whole Act 1, 300 practice runs | 136 won (45%) | 155 won (52%) |
| Reached the boss | 219 | 242 |
| Died to normal monsters | 63 | 44 |
| HP at the boss | 47.0 | 50.1 |
| 120 fights against the Cultists | 84 won | 101 won (focus rule alone: 96) |

45 runs changed to a win, 26 to a loss (p 0.03). Focus rule in 292 fights with several enemies: 18 deaths before, 8 after.
Thinking one turn further (NEXT_TURN_FOR) did not help against The Kin (102/132 with and without) and is off.
Practice only; the exam runs of Act 1 (`--exam`) were never used.

## Exam (2026-12-27, first use of ACTEXAM0-99)

46/100 won (careful range 36-56%), boss reached in 80. Per boss: Soul Fysh 11/15, Waterfall Giant 6/9, Vantom 9/15, Ceremonial Beast 7/12, Lagavulin Matriarch 7/13, The Kin 6/16.
Do not change rules because of these runs and then take the same exam again: use other numbers (`--exam --first 100`).

## Version 6 on the same 100 exam runs (only to compare)

Version 6: 39/100, boss reached in 68. Version 7: 46/100, boss reached in 80. 14 runs changed to a win, 7 to a loss (p 0.19), so this alone is not clear.
