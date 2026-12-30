# capnight: the timing night for groups at fixed places, prepared

Branch `lane/capnight`, 2026-12-29. Nothing under `src/`, `cli/`, `lib/`, `memfn/` or `tests/` changed. No time that counts was taken.

## Summary

- **Ready to run:** the set, three arms a pattern with every group checked against libpcre2, the rule as a program, the job script, and a second part for the VM's stores.
- **Machine time: about 5 minutes**, not the 1.8 to 4 hours of the design. The design priced the bench's tier; I propose our own programs instead (question 1).
- **Premise test passed:** `(\d{4})-(\d{2})-(\d{2})` reads `RX_VM_SEARCH "vm"` by default and `"dfa"` with the lever; its groups equal libpcre2's from every start.
- **`\b(\d{4})\b` is still about three times slower on text without a match** (757 to 2,248 ns, rehearsal, busy box), and nothing planned
  before the night repairs it. Lane capwhy counted on the loop's own function (D240) for that; since D240 addendum 1 (today) the default gets a macro, with today's machine code.

**Questions for main, before any data**

1. **Harness.** Section 6 says "pinned tier". Proposal: the same rule on our own programs, 16 code layouts instead of 5 trials. Reason: lane capwhy found one of six reported losses (1.21) to be code placement, 1.01 over 48 layouts; one build a pattern cannot tell the two apart. One effect to accept: row 2's quartile range is then over layouts, so it holds placement noise too.
2. **`class-string-search`.** Row 2 lets seven no-match guards lose if the owner said yes "on the wider count". His yes of 2026-12-24 was on six patterns, and the design's page still lists the wider count as open. D242 covers `([^a-z ])` only. As delivered, the other six go to the owner if they lose. If his yes covers them, take the `?` off `class-string-search?` in `set.tsv`.
   This one decides the night: `\b(\d{4})\b` is among the six and will lose. The question to him could go out before the night.
3. **A second re-run.** The text gives a cell one re-run. If a cell's run decides nothing and its re-run reads SLOWER, I give that one confirming run more, as the design's own model (`rule3.py`) does. Is that right?
4. **`landmark-walk` has grown from 3 patterns to 10** and section 6 leaves it unjudged as too small. I time 9 of them as `watch` rows: shown, never a verdict. Enough?
5. **Default patterns moved by repair 1** (D241: "timed in the same night"; list in `capture_repairs.md` section 3) are not in my brief and not in the job. Still wanted?

## The set

`capnight_evidence/set.tsv`: 72 judged patterns (58 in cells, 14 guards) and 22 `watch` rows. Line 1 carries the sha256 of `manifest.tsv`, the 532 splitting patterns with their search form (`d0a7ec5cd319f664`); `night.py` refuses to build if they disagree.

- **Selected by the design's own scripts, unchanged** (`select.sh`: `recount.py`, `classes.py`, `split3.py`, `timeset.py`; a small stand-in, `trial.sh`, plays the trial binary). Command: `bash select.sh TREE BENCH OUT`, 3 minutes; then `python3 pick.py TREE OUT`.
- **Census today: 532 patterns, 471 on 24 December.** By form: window search 182, `unanchored` 166, start-anchored 93, reverse from the end 71, landmark 10, empty 10.
- **Changed class (4):** `(^a|b)+` and `(^a|b)c` from start-anchored to `unanchored`; `(?m)(\n^)` and `(?m)(a\n^)` from start-anchored to window search.
- **The set against the design's:** 11, 10, 10 and 11 of the four twelves are the same. One left because its class changed (`(^a|b)+`), the other five because new corpus patterns sort before them. All names: `changes.txt`.
- **The bench's ten:** `timeset.py` finds nine, because the corpus now holds `(cat)` too. I kept it in the bench's class.
- **"The two worst class strings" are other ones now:** `([aeiou])[bcdfg][hjklm]...` (x1.83 in instructions) and the nine-class string (x1.66). The two `[\x23\x25...]` strings fell from 2.33 to 1.16; they are `watch` rows.
- **One repair to the texts:** for patterns whose match never stands alone, such as `(?:\Gab|x)(cat)(?=dog)`, the census counted an empty text. They get a text that holds a match.

## The rule as code

`rule.py` is section 6's table; no number in it is mine. `python3 -I rule.py --selftest` runs it on made-up results (`rule_selftest.txt`): 23 cases, each row fires, none wrong.

- **One clause cannot fire:** row 0's "TWIN2 reads SLOWER than TWIN". The floor is taken from the same ratios, so it grows with the shift: 0 of 400 made-up shifts of 0 to 5 %. Harmless, since a shift above 3 % is caught by the floor's own limit. No amendment proposed.
- **The builder** (`night.py build`) makes TWIN, TWIN2 and SPLIT from one tree, 48 layouts each. A search from every start, match-here at 0 and the whole find-all are compared with libpcre2, every group. All 94 patterns pass; a group moved by one byte by hand is caught.
- **Also shown, never judged:** find-all by the copying loop (D245), and cycles beside ns.

## The VM stores

Part two of the same job, for [VM-CAP-STORES]: 52 VM patterns (12 ordinary ones written here, 12 of the corpus, the 28 large ones of `finish_big.py`).

- **The one change:** in `_report_captures` each end is stored through the unsigned type, as repair 1 does. In `(a)(b)?(c)?` that takes the 16-byte joins in gcc's output from 32 to 0. In the 28 large patterns there is usually one join to remove.
- **Five callers:** one that reads the end, one that reads every group, the copying loop, one that copies a match behind, and `_next`.
- **The reading rule is frozen in `vmrule.py`'s header**, with its own self-test (all rows fire). It was changed once, after a rehearsal: on my first text the control `(a)(b)?(c)?` showed no gain, because wrong branch guesses hid the wait. It now runs on r66why's kind of text and shows it. That rehearsal also showed two other cells of the control, so its figures below are hints.
- **What to expect:** a trade, not a clean win. Control, cycles a match, busy box: reading every group 50 to 45, one behind 48 to 43, **the copying loop 49 to 80**, `_next` 43 to 45.

## Rehearsal

Four small runs of at most five patterns of part one and two of part two, on a box other lanes were using; the whole set was never timed.

| step | measured | whole set |
|---|---|---|
| build and check, 4 processes | 49 s for all 146 programs | 1 minute |
| part one, 16 layouts | 80 programs in 6 s | 1,504 programs, about 2 minutes |
| one re-run | 16 programs in under 1 s | at most as long as part one |
| part two | 32 programs in 5 s | 832 programs, about 2 minutes |

The job script ran end to end on such a small build: run, verdict, one re-run of the one guard named, second verdict, part two. A second start on the same directory is refused. It was not given to `boxqueue`.

## How to run the night

From the main tree, after this branch and the kit's macro are on main:

    M=/home/pcrec/projects/pcrec; E=$M/docs/dev/lanes/capnight_evidence; O=/var/tmp/pcrec-pcrec/scratch/capnight/night
    make -j16
    scripts/boxlock run --label capnight-build -- python3 -B $E/night.py build $M $O -j 8
    #   must end "programs 146 red 0 moved N"; read each "CLASS MOVED" line (the pattern stays in its class of set.tsv)
    bash $E/capnight-timing.job --dry-run
    scripts/boxqueue add --name 290-main-capnight-timing $E/capnight-timing.job      # not before 2026-12-31T01:05

- **`$O` must be a new directory.** For a second try use another name, there and in the job's line `O=`.
- **Read:** the last `$O/verdictN.txt` (cells, guards, then each regime in ns before, after and noise) and `$O/stores.txt`. "open N" in the last line counts what needs a ruling or the owner.
- **A loss goes to the owner only with its cause** (D233): the three C texts are in `$O/set/ID/`.

## STATE AT HANDOFF

- Rulings file: empty at every reading.
- Nothing queued, nothing running, no borrowed tree. Scratch `/var/tmp/pcrec-pcrec/scratch/capnight` can go.
- For [ENG-TDFA]'s timing: questions 1 and 2 need a ruling before the job is queued; 3 to 5 stand as described unless ruled otherwise.
- OWED: none
