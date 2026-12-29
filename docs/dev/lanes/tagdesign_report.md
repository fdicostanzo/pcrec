# tagdesign: moving groups on the DFA, design and model (2026-12-28, opus)

Page: `docs/design/dfa_engine/tag_design.md` (its first part is the owner's page). Design and model only; no line of src/, tests/ or memfn/ changed.

## Result

1. **The large patterns fit.** 28 patterns: at most 186 states (nginx error line) and 48 saved positions (access log with dots). Eight comma fields: 9 states, 7 saved. Twelve: 13 and 11.
2. **Why:** a state stays what it is today, its ordered thread list. Where each thread came from is written beside the step. So raw states equal those of the pattern without
   groups, 358 of 358. With the usual construction the access log takes 7,813 states.
3. **The saving, in instructions, not time:** find-all 0.001 to 0.67 of today, middle 0.39. Match-here 0.001 to 1.06. No match: equal.
4. **The matcher's size:** 24 of 28 smaller, middle 0.62; four larger (access log 13,341 to 21,644 bytes, nginx 107,952 to 158,646, kv-quoted, userpass).
5. **First step that serves them:** T2, `--engine=dfa` accepts them. The default moves only at T4, after a timing night whose rule is written (section 6).

## Checks

| check | command (`E=docs/dev/lanes/tagdesign_evidence`) | result |
|---|---|---|
| groups against libpcre2 10.46, large | `verify.py big` | 28 patterns, 283,814 matches, 0 wrong |
| the same, hard cases | `verify.py cases` | 70, 1,189,535, 0 wrong |
| the same, the study's 375 | `verify.py pop` | 355 of 375 (17 outside the parser, 3 refused by libpcre2), 3,789,884, 0 wrong |
| the same, random | `random.txt` | 7,500, 31,458,939, 0 wrong |
| planted mistakes | `plants.txt`, `random.txt`, `verify_pieces.txt` | all five caught somewhere; `shift` ONLY by random patterns (3 of 3,000) |
| sizes, growth, population | `sizes.py`, `grow.py`, `ratio.py` | page, sections 1 and 2 |
| instructions | `instr.py`, 4 modes | page, section 3; answers equal to today's |
| today refuses | `build/pcrec --features all --engine=dfa -p rx -o x.c --pattern '(\w+)=(\d+)'` | rc 1, "requires captures" |

- A mistake of mine, found by reading: a self-loop ran register copies once at its exit. No named pattern showed it. Fixed; all answers, plants and counts above are from after the fix.
- `verify.py pop`, `cases` and `big` ran at 2 processes. No timing was taken.

## Where the design leaves the brief or the accepted note

- `tdfa_arch.md` and `checkers.md` Part 4 put the marks into the state's identity. The page says why not, with the counts (section 9). Those notes are not edited.
- "Copy-free" as a condition is dropped: 13 of the 28 need copies.

## Patterns for the suite (tests/ was closed to me)

- The 11 in `witness.txt`, with subject and groups; today's pcrec is right on all. The 28 of `big.py`.
- `(?:(a+)+b|(a+)c)` on 30 a's and a c: today gives up (rc -2); the marked DFA finds the match (group 2 only).

## Not done

- Time; compile time of large finishes; the notempty retry's start; captures in atomic groups; clang.
- The page has had no critic round.

## STATE AT HANDOFF

- Branch lane/tagdesign, cut from lane/stack5; not merged with main. Last ruling applied: R-1.
- Owed runs: none. No process left running. Scratch: `/var/tmp/pcrec-pcrec/scratch/tagdesign/`, may go; also one stray log of mine, `/var/tmp/pcrec-pcrec/tagd_build.log`.
- Next: critic round (design), then the owner's `groups-on-dfa-build`.
