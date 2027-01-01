# r71fix: review r451's ruled findings applied to R-71's timing rule, job and reader (kit lane, opus)

Lane r71fix, 2026-12-31, on `lane/memfn-r71` (the r71 lane's worktree, tip d7f15e17a at start). Charter: `r71_rulings.md`
R-1 (review r451 ruled); R-0 still binds. No figure was read: nothing was timed (the self-test times stub figures only).
The rule stays a DRAFT (line 1 unchanged): the manager freezes it.

## Finding -> commit -> proof
| id | ruled | what was done | commit | proof |
|---|---|---|---|---|
| RULE-1 | FIX-NOW | The closing line reads each leg's whole AND FRESH line: gcc's FRESH FAILS makes it FAILS even where the whole leg is VOID; n = the distinct gcc cells failing on either line. Rule mark 3 and §BOTH LEGS rewritten; the false "can only add a VOID" sentence struck; reader docstring corrected. | fb7a9b9ac, FINAL | selftest case `c1voidfreshfail` (the critic's C1): FINAL FAILS 1 with `gcc-16 VOID prose` and `gcc-16 FRESH FAILS 1`; mutant `nofreshfail` red |
| RULE-2 | FIX-NOW | The closing VOID names, per leg, every text VOID on its whole line or its FRESH line. | fb7a9b9ac | `c2freshvoidnamed` (C2): `FINAL VOID gcc-16:shfox clang:source`; `c5freshonlyvoid`; mutant `nofreshvoid` red |
| RULE-3 | FIX-NOW | Crafted populations (40 old + 20 fresh rows) in the reader's own selftest: c1-c6 (the critic's C1, C2, C3, the own-VOID control C4, a FRESH-only VOID over two whole HOLDS, FAILS counting the distinct cells of both lines), plus `prefail`/`nopre` (RULE-4). 27 -> **35 of 35**. Each of mark 3's folds reversed by a mutant goes red (below). | fb7a9b9ac, FINAL | `r71_evidence/time/selftest.mac.txt`, `r71fix_evidence/mut.py` + `mut.mac.txt` |
| RULE-4 | FIX-NOW | R-70's pre-job checks RESTORED, in BOTH jobs, over all 684 rows, before `build`: `pre71.sh` runs `answers71.sh` (R-70's `answers.sh`, R-71's arms, R-70's `ans.c`: guard pages, every subject of 0-3 tokens) and `jumps71.sh` (R-70's `jumpsall.sh`, R-71's arms, R-70's `jumps.py`); jumps GATED on gcc (E must read 1.00), RECORDED on clang. The reader reads `<leg>/pre/pre.txt` first (a STOP naming it). Job `expect parts=3`, `est 1700`, `found()` lists the new files; copyrun's check follows. "What differs" completed (items 1-10) and the closing sentence narrowed to what is true. | fb7a9b9ac, FINAL | Mac, the 128 fresh rows, gcc-16 arm64 + clang x86-64: `answers-fail 0`, gcc-16 E 1.00 on 128/128 (`r71fix_evidence/pre_fresh.mac.txt`); and all 684 rows per Mac compiler in the build run (below) |
| RULE-5 | FIX-NOW | "R-70's R-10", "R-70's R-6" (rule), "R-70's R-11"/"R-70's R-6" (jobs). | fb7a9b9ac | `grep -n 'R-[0-9]'` on the rule and jobs: no bare R-70 id |
| FORM-1 | FIX-NOW | S6030/S6031 REACH pass `--memfn=walk-rotated`; S6032/S6034 pass it and grep the rotated line (S6076's shape). | fb7a9b9ac | each plant BUILT (in place, see "Borrowtree" below): new REACH `plant silent / clean printed` on all four; the rows' old REACH `printed / printed` on the same builds (`r71fix_evidence/plants.mac.txt`, `plants.sh`, `reach.sh`) |
| FORM-2 | FIX-NOW | S6030/S6031 Detector comments: "the witness's FORCED artifact holds a rotated loop, and the lever moves it". | fb7a9b9ac | the comment text |
| FORM-3 | DOC | tuning.md §2.66¶1, the registry.md `walk-rotated` row and the options.def comment: the deny wins when both are given in ONE `--memfn=` string; across two flags the later wins (`cli.md` §1.16¶4). | fb7a9b9ac | spec hunks |
| DRAW-1 | NOTED | The draw script NOT edited. The draw re-run at the draw commit 270c497a5 (a no-checkout clone in scratch with HEAD at 270c497a5, OUT inside it at the lane's path): fresh71.tsv `bccfd217...a81eb` (144 draws) and fresh71_i.tsv `fb617289...ec80e` (168 draws), both equal to the committed files; `r71t.py units` from them reproduces pop.tsv's sha `b981fead...ce1a9` (git diff empty). | FINAL | `r71fix_evidence/draw.mac.txt`, `units.mac.txt` |
| FID-1 | NOTED | nothing changed | - | - |

FINAL = the commit that carries this report (the robust FAILS union, copyrun, the evidence files).

## Mutants (RULE-3: each fold reversed must turn the selftest red)
`python3 -I docs/dev/lanes/r71fix_evidence/mut.py docs/dev/lanes/r71_evidence/time/r71t_read.py SCRATCH` (review r451's
mut.py shape: the mutant exec'd in-process with the original `__file__`). Results in `r71fix_evidence/mut.mac.txt`:
| mutant | selftest | the cases that go WRONG |
|---|---|---|
| nofreshvoid (old l.178) | 33 of 35 | c2freshvoidnamed c5freshonlyvoid |
| ownvoid | 30 of 35 | c1voidfreshfail c2freshvoidnamed c4ownvoid c5freshonlyvoid c6failunion |
| nofreshstop (old l.177) | 33 of 35 | nofresh c3nofreshfail |
| nofreshfail (RULE-1) | 34 of 35 | c1voidfreshfail |
| sumfails | 29 of 35 | fails freshloss twoofour overbar fail>void fail>voidclang |
| nopre (RULE-4) | 33 of 35 | prefail nopre |

All six red (`mut-rc=0`). One caveat, recorded: nopre's FIRST run also read `voidclang` WRONG while the 684-row build
loaded the box; a re-run alone did not reproduce it, and the unmutated selftest read 35 of 35 twice. Its cause was not
read (the stub path runs the real programs under a 120 s timeout; a load-induced `bad` is the likeliest); if a
selftest ever reads a lone WRONG under load, re-run it on a quiet box before reading it as a reader fault.
`nofreshvoid` is the old l.178 fold (a FRESH VOID reaches the closing line), `ownvoid` the FRESH VOID read over all
cells, `nofreshstop` the old l.177 fold (the third), `nofreshfail` RULE-1's new fold, `sumfails` the distinct-cell
count, `nopre` the pre-check read.

## The pre-checks (RULE-4)
- Fresh 128 on the Mac (gcc-16 arm64, clang x86-64 under Rosetta): 512 answer lines, 0 units differ; jumps: gcc-16 B
  2.00 on 120 and 1.00 on 8, **E 1.00 on 128 of 128**; clang x86 B 1.00 on 128, E 1.00 on 75 and `?` on 53 (jumps.py's
  "branch je before a test of the probed value": it cannot read clang x86's multi-probe exp1 layout on those rows).
  That is why the jumps count is gated on gcc only: R-70's own report set the bar as "gcc `new` must read 1.00 on every
  row", and r71c read clang on Linux with its own walkstop.py, not with jumps.py alone.
- All 684 rows on the Mac, one compiler each as the job runs it: gcc-16 arm64 (gated): `answers-fail 0` over 1,368 lines, B 2.00 on 651 and 1.00 on 33, **E 1.00 on 684 of 684**,
  `verdict ok`; clang arm64 (recorded): `answers-fail 0`, B and E 1.00 on 684 of 684 (`r71fix_evidence/build.mac.txt`).
- RISK for the Linux gcc job, named: the gated count on x86 gcc 15.2 is predicted 1.00 on the 556 by r71c's Linux census
  (perbyte 1.00 on all 556, read through the same jumps.py functions) and is UNMEASURED on the 128 fresh rows. A `?` or
  a 2.00 there STOPs the gcc leg before `build` (R-70's rule: "a row that fails is a STOP and a finding"); main can
  pre-read it on Linux, compile only, in about two minutes: `PRE_SRC=fresh71,fresh71_i bash
  docs/dev/lanes/r71_evidence/time/pre71.sh build/pcrec docs/dev/lanes/r71_evidence/time/pop.tsv OUT gcc`.

## Mac runs (R-1 item 5)
- Self-test: `selftest: 35 of 35` (gcc-16, clang), `r71_evidence/time/selftest.mac.txt`.
- Copy proof: `copyrun: PASS` (boxqueue stage SKIP on the Mac, as before), `r71_evidence/time/copyrun.mac.txt`.
- Build of all 684 rows on both Mac compilers, pre-checks first as in the job: `pre gcc-16 ... verdict ok`, `build gcc-16 COMPLETE programs 684 not-ok 0`; `pre clang ... verdict ok`,
  `build clang COMPLETE programs 684 not-ok 0` (`r71fix_evidence/build.mac.txt`).

## Borrowtree refuses on the Mac (a finding for the tool, not fixed here)
`scripts/borrowtree --lane r71fix ...` exits 125: "/var/tmp/pcrec-claude: Not a directory (a link, or not there)" (on
macOS /var is a link to /private/var); with `PCREC_TMPDIR=/private/var/tmp/pcrec-claude` it refuses "the root ... is
neither /var/tmp/pcrec-claude nor a test root". So the four plants were made IN PLACE in this worktree (`plants.sh`:
the planted file saved, each build into `build/plant-ID`, the file restored after each build and on exit; `cmp`
confirmed the restore; `git status src` clean).

## What to re-send (code and mech rows touched)
- Mech rows changed: **S6030, S6031, S6032, S6034** (REACH lines, S6030/31 comments): a `mechrows` run. Local:
  `m6read_check_sab_anchors.py` rc 0 (all anchors resolve), `check_sab_reach_arms.py` green, `reach_shape.py --all` 0
  refused.
- Code: **memfn/src/options.def, a COMMENT only** (FORM-3); no byte of any artifact, option row or help text moves.
  Spec: tuning.md §2.66¶1, registry.md §6¶8a's `walk-rotated` row (text only).
- The jobs, the reader, the rule and `copyrun.sh` changed: the copy proof should be re-run on Linux (its boxqueue stage).
- No `.rxt` file, no emitted byte, no pin moved.

## Patterns for the suite
None: no pattern answered wrongly or needed arguing (the 128 fresh rows' answers agree in both arms under both Mac
compilers).

## Summary drift
`summary_lint.py --drift`: docs/summary/search_kit.md (memfn/docs/requests.md) and docs/summary/testing.md
(tests/codegen/run_landmark_walk.sh): neither file was touched by this lane; not mine to fix.

## STATE AT HANDOFF
- STATE: delivered. Last ruling applied: **R-1** (`r71_rulings.md`, re-read at each checkpoint; R-0 still binds).
- OWED: none by this lane. For the manager (R-1): the freeze (line 1, RULE_SHA, POP_SHA, NOT_BEFORE), the cloud test
  kind and `mechrows S6030,S6031,S6032,S6034`, the Linux copy proof, and optionally the Linux gcc pre-read of the 128
  fresh rows (above).
- Mac file lock released at hand-off.
