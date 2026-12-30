# capnight: the timing night for groups at fixed places, prepared

Branch `lane/capnight`, 2026-12-29. Nothing under `src/`, `cli/`, `lib/`, `memfn/` or `tests/` changed. No time that counts was taken.

## Summary

- **Ready to run:** the set, three arms a pattern with every group checked against libpcre2, the rule as a program, the job script,
  a part for the default patterns captures repair 1 moved, and a part for the VM's stores.
- **Machine time: 6 to 7 minutes, at most about 11** if every cell is run again; the design's 1.8 to 4 hours were for the bench's tier.
- **Premise test passed:** `(\d{4})-(\d{2})-(\d{2})` reads `RX_VM_SEARCH "vm"` by default and `"dfa"` with the lever; its groups equal libpcre2's from every start.
- **`\b(\d{4})\b` is still about three times slower on text without a match** (757 to 2,248 ns, rehearsal, busy box), and nothing planned
  before the night repairs it. Lane capwhy counted on the loop's own function (D240) for that; since D240 addendum 1 (today) the default gets a macro, with today's machine code.

**The five questions, as ruled** (`capnight_rulings.md`)

| question | ruling | where it is |
|---|---|---|
| our programs instead of the bench's tier | R-1: yes, 16 layouts each. One build a pattern cannot tell a loss from code placement (capwhy: 1.21 was 1.01) | `fixcap_design.md` section 6, "What is compared" |
| the six class-string guards | R-2: they go to the owner if they lose; the night does not wait for his answer | `class-string-search?` stays in `set.tsv` |
| a confirming run after a run that decided nothing | R-3: yes, one | same place as R-1; `rule.py` |
| patterns only watched, `landmark-walk` among them | R-4: no cell verdict; above 1.2 in the run and in one re-run goes to the owner | `rule.py`, four self-test cases |
| the default patterns moved by repair 1 | R-5: wanted | "The default patterns", below |

One effect of R-1: row 2's quartile range is over layouts, so it holds placement noise too.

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

`rule.py` is section 6's table; no number in it is mine. `python3 -I rule.py --selftest` runs it on made-up results (`rule_selftest.txt`): every row fires, none wrong.

- **One clause cannot fire:** row 0's "TWIN2 reads SLOWER than TWIN". The floor is taken from the same ratios, so it grows with the shift: 0 of 400 made-up shifts of 0 to 5 %. Harmless, since a shift above 3 % is caught by the floor's own limit. No amendment proposed.
- **The builder** (`night.py build`) makes TWIN, TWIN2 and SPLIT from one tree, 48 layouts each. A search from every start, match-here at 0 and the whole find-all are compared with libpcre2, every group. All 94 patterns pass; a group moved by one byte by hand is caught.
- **Also shown, never judged:** find-all by the copying loop (D245), and cycles beside ns.

## The default patterns

Part two of the job (R-5): what repair 1 did to patterns at default options. `movers.tsv` has the 40, `moverule.py` the reading, frozen by its commit before any time of it.

- **The one change:** today's C against the same C with repair 1's spelling undone, by the repair's own `sweep.py`. All answers equal libpcre2's.
- **Timed: 40.** The 14 that `capture_repairs.md` section 3 names, and 26 where gcc had really joined start and end, the lowest by sha256.
- **Left out: 77** of the 103 other corpus patterns with a joined store: 48 by the limit of 40, 29 because a text of their words holds few matches. Not counted
  here: the roughly 3,000 whose machine code moved without a join (`capture_repairs.md` section 4), of which only the named 14 are timed.
- **Three callers are judged, not one:** a loop over `_search`, `_next` and `_next_n`, all reading the end. R-5 asks for one; most of the moved machine code is in the
  iterators, which a search loop does not reach. The copying loop is shown, not judged.
- **Slower** means over 1.044 and over its own noise, in cycles a match, in the run and in one re-run; then it goes to the owner.
- Most of the 26 match the empty text at nearly every byte (`(?!a)`, `a{0,0}`). That is where the joins were, not what users write.

## The VM stores

Part three of the same job, for [VM-CAP-STORES]: 52 VM patterns (12 ordinary ones written here, 12 of the corpus, the 28 large ones of `finish_big.py`).

- **The one change:** in `_report_captures` each end is stored through the unsigned type, as repair 1 does. In `(a)(b)?(c)?` that takes the 16-byte joins in gcc's output from 32 to 0. In the 28 large patterns there is usually one join to remove.
- **Five callers:** one that reads the end, one that reads every group, the copying loop, one that copies a match behind, and `_next`.
- **The reading rule is frozen in `vmrule.py`'s header**, with its own self-test (all rows fire). It was changed once, after a rehearsal: on my first text the control `(a)(b)?(c)?` showed no gain, because wrong branch guesses hid the wait. It now runs on r66why's kind of text and shows it. That rehearsal also showed two other cells of the control, so its figures below are hints
  and nothing is concluded from them (R-6).
- **What to expect:** a trade, not a clean win. Control, cycles a match, busy box: reading every group 50 to 45, one behind 48 to 43, **the copying loop 49 to 80**, `_next` 43 to 45.

## Rehearsal

Five small runs on a box other lanes were using, at most five patterns of part one and two of each other part; the whole set was never timed.

| step | measured | whole set |
|---|---|---|
| build and check, 4 processes | 100 s for all 186 programs | the same |
| section 6, 16 layouts | 48 programs in 4 s | 1,504 programs, about 2 minutes; each re-run at most as long |
| default patterns | 32 programs in 5 s | 640 programs, under 2 minutes; its re-run at most as long |
| VM stores | 32 programs in 5 s | 832 programs, about 2 minutes |

The job script ran end to end on such a small build, re-run included. A second start on the same directory is refused. It was not given to `boxqueue`.
In that run `([+-])\d`, a watched pattern, read 1.48 and 1.38 on find-all: expect it on the owner's list (R-4).

## How to run the night

From the main tree, after this branch and the kit's macro are on main:

    M=/home/pcrec/projects/pcrec; E=$M/docs/dev/lanes/capnight_evidence; O=/var/tmp/pcrec-pcrec/scratch/capnight/night
    make -j16
    scripts/boxlock run --label capnight-build -- python3 -B $E/night.py build $M $O -j 8
    #   must end "programs 186 red 0 moved N"; read each "CLASS MOVED" line (the pattern stays in its class of set.tsv)
    bash $E/capnight-timing.job --dry-run
    scripts/boxqueue add --name 290-main-capnight-timing $E/capnight-timing.job      # not before 2026-12-31T01:05

- **`$O` must be a new directory.** For a second try use another name, there and in the job's line `O=`.
- **Read:** the last `$O/verdictN.txt` (cells, guards, then each regime in ns before, after and noise), the last
  `$O/moversN.txt` and `$O/stores.txt`. "open N" in the last line counts what needs a ruling or the owner.
- **A loss goes to the owner only with its cause** (D233): the three C texts are in `$O/set/ID/`.

## STATE AT HANDOFF

- Last ruling applied: R-6 (R-1 to R-6, all).
- Nothing queued, nothing running, no borrowed tree. Scratch `/var/tmp/pcrec-pcrec/scratch/capnight` can go.
- The job waits only for the kit's macro on main and the build from it.
- OWED: none
