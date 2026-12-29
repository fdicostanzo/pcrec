# tagdesign2: the group-marks design revised after review r412 (2026-12-29, opus)

Page: `docs/design/dfa_engine/tag_design.md` rev 2 (its first part is the owner's page; section 13 says where each of F1 to F25 is closed). Design and
model only; no line of src/, cli/, lib/, memfn/ or tests/ changed. No build go.

## Result

1. **The construction holds.** The model was rebuilt on pcrec's own views and starts. Against libpcre2 10.46, every group: 0 wrong in 191.9 million matches and retries (34.5 million of them also through gcc; page, section 8).
   The committed model was wrong as r412 says: `(?:(a)\b|.)` 1,325 of 10,401 matches, `(a(?:$|b))(?!c)` 130 of 1,161; both 0 now.
2. **Keeping the views' marks apart (F3) costs no state.** The finish keeps every view's slots. The review's own mend, counted with pcrec's interning rule: 0 more states on the 28, 2 of 357 study
   patterns and 48 of 2,998 anchored random ones gain a few.
3. **Sizes** (merged states): nginx 185 (was 186), access log 55; at most 48 registers. No large pattern passes a limit; the stop rule was not met.
4. **Saving**, find-all, of today: middle 0.38 (was 0.39), least gain 0.65 (was 0.67). The loop rule (F14) brings long prose from 1.31 to 1.36 down to 0.86 to 0.89. Still above today: text of commas only 1.22, twelve
   `(.+)` over 64 KB 1.07.
5. **Under `--engine=dfa`** 24 of 28 are smaller (middle 0.57). By default the VM stays, so all grow (middle 1.08, access log 2.14). Rev 1 gave only the first.
6. **The timing rule** is code (`drill.py`), run on 17 made-up outcomes with the verdict written first. Fed with this study's counts it says "ask the owner", because of the comma-only text.

## Checks

| check | command (`E=docs/dev/lanes/tagdesign_evidence`) | result |
|---|---|---|
| groups, the machine interpreted | `lab.py POP [SEED N]`, `answers.txt` | 0 wrong; reach red at zero |
| groups, the emitted C | `verify.py POP [SEED N]`, `emitted.txt` | 0 wrong |
| 16 planted mistakes | `plants.py`, `plants.txt` | each red by at least one NAMED pattern |
| pcrec's own state counts for the 28 | `today.py`, `today.txt` | model equal on 24; 4 listed on the page |
| sizes, growth, population, analysis, gcc's cost | `sizes.py`, `grow.py`, `ratio.py`, `visits.py`, `cost.py` | page, sections 1 and 2 |
| instructions | `instr.py`, 5 modes | page, section 3; groups equal to today's |
| match-here that misses | `miss.py` | 3,426 today at any length; DFA 384,912 at 40 KB |

## Findings refuted or changed

- None refuted. F18's figures are smaller with the new loop rule and views: `^(?:(\w+)[,;]?){1,34}$` 185 KB and 7.8 G instructions of gcc (review: 432 KB, 99.6 G).
- F5's first witness `(|a)` is a group at a FIXED place for pcrec and compiles today under `--engine=dfa`; the moving witness is `(|a)(b)?`.

## Not done

- One cap came into the model late (a closure over 200,000 steps is left out; 4 of 10,000 random patterns; two of them had killed a run). It changes no machine that is built, so only the anchored and UTF-8 runs are from after it.
- The first lane's `random.txt` and `verify_*.txt` are replaced by `answers.txt` and `emitted.txt`.
- Time; clang; patterns of section 4's first three rows are declined, not modelled. `instr.py`'s texts repeat a few shapes.

## Patterns for the suite (tests/ was closed to me)

- `pops.py`'s `NAMED` (29, with the finding each one is for), its 693-pattern family, the 28 of `big.py`, the 11 of `witness.txt`; F6's two that must stay refused.

## STATE AT HANDOFF

- Branch lane/tagdesign2, cut from lane/tagdesign 6b429f1c5; not merged with main. Rulings file empty; last entry applied: none.
- Owed runs: none. No process left running. Scratch `/var/tmp/pcrec-pcrec/scratch/tagdesign2/` may go.
- Next: r412's re-check by two critics (fix-induced; the owner's page), then the owner's `groups-on-dfa-build`.
