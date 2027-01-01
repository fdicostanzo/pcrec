# r451 memfn-r71time (CODE): R-71's hinted rotated walk, its lever and its timing rule/job/reader

## Subject
- SUBJECT: `lane/memfn-r71` at `0d1d0763df19e449ee553b95c7de5efd745e2ede`. The launcher expected c2e2d3531. The tip carries one
  more commit, 0d1d0763d, which touches only the denied `docs/dev/lanes/r71_report.md`, so the reviewed content is c2e2d3531's.
- BASE: `be94f89686ada66d1be8c8c44b40b37a99d650af`, R-70's frozen tip and the lane's parent.
- Freeze: 21:25, main `feb75f7a4`. Drift check at hand-back (21:50): the subject tip, main, decisions.md and plan.md are all
  unchanged. No FREEZE DRIFT.
- Rulings: `docs/dev/lanes/r71_rulings.md` R-0 (main's GO).
- Lane commits (subject lines only): a90c5c60c the form, lever and pins; 270c497a5 the draw script (the draw commit);
  1d6ba6445 THE DRAW; c2e2d3531 the DRAFT rule, writer, reader, jobs and Mac evidence.

## Lenses as run
| lens | model | question | why chosen |
|---|---|---|---|
| rule | opus | Is the rule + job pair + reader R-70's word for word, is every difference named, and does mark 3 read correctly? (It is also the quote lens for R-0.) | central question 1; the reader's new verdict logic is the subject's only new judging code |
| draw | sonnet | Was the draw made after the form's commit, is it reproducible, and is the 684-row population what the rule says? | central question 1 (order, seeds, re-run) |
| form | opus | Do the default, the force and the deny give the pre-R-70 bytes, exactly exp1, and the old text (deny wins)? Does some check bind each fact? | central question 2 (form, lever, pins, G2, options.def, spec) |
| fidelity | sonnet | Do the timing arms compile and time the forms they claim? | central question 3 (arm/flag plumbing in the jobs and r71t.py) |
| verifier | sonnet | Re-check every CONFIRMED finding plus the two SUSPECTED ones | skill §6.2 |

Coordinator jobs, at setup:
- A DUAL identity sweep, emit_sweep over the whole corpus (9,633 rows), c-default and c-vm, byte and utf8, under the Mac
  file lock 21:28-21:45. It ran four pairs:
  - A: SUBJECT default vs BASE deny.
  - B: SUBJECT deny vs BASE deny.
  - C: SUBJECT force, with exp1's `__builtin_expect(C, 1)` written back to `C`, vs BASE default (R-70's unhinted rotated text).
  - D: SUBJECT force+deny vs BASE deny.

  Result: movers=0 and asymmetric=0 in all 16 cells. So the default and the deny are BASE's deny bytes, and the force is
  R-70's rotated text plus the hint and nothing else. FORM-3 caveat: D passes two flags, so it tests the CLI's later-wins
  rule.
- The lane's own whole-stream sweep against 190e82816 (census/ident_default_vs_190e82816.log) shows rc=1 from a single
  mover, the `--list-axes` dump's new walk-rotated row, which is expected.
- 10 plants built: the 7 moved rows plus the coordinator's V1 (the deny rotates), V2 (the hint dropped) and V3 (the hint
  `, 0)`). Each row's REACH was run on its plant and on the unplanted tree.

## Which lens caught what
- rule: RULE-1..5, all 5 findings; the two answer-tier findings of the round (RULE-1, RULE-2) are its alone.
- form: FORM-1..3; FORM-1 comes from the coordinator's STATUS REACH-on-both observation.
- draw: DRAW-1 (minor).
- fidelity: FID-1 (minor).
- There was no overlap.

## Findings and PROPOSED dispositions
| id | what | verifier | proposed | reason |
|---|---|---|---|---|
| RULE-1 | A FRESH FAIL is masked by a whole-leg VOID. VOID is computed per population, so a text can be VOID over 684 rows and not VOID over the 128 fresh rows. A fresh-row loss there gives `FRESH FINAL FAILS 1` but `FINAL VOID gcc-16:prose` (reader `r71t_read.py:176-178` folds the FRESH line only when fin is HOLDS). The rule's "the FRESH line can only add a VOID, never lift a FAIL" is false. | HOLDS (craft C1 re-run) | **FIX-NOW** | A failed mark is a verdict, and FAIL > VOID. The fix is needed before the freeze: one rule sentence (a FRESH FAILS on gcc makes the closing line FAILS), one reader fold, and the selftest case. About 20 min. |
| RULE-2 | The closing VOID line drops a VOID that exists only on the FRESH line (C2: the FRESH line names `gcc-16:shfox` and the closing line names `clang:source` only), so the wrong leg is re-run. | HOLDS | **FIX-NOW** | The same fold as RULE-1. The closing VOID should name the union of both lines' VOID texts per leg, and the rule's §BOTH LEGS should say so. Lands with RULE-1. |
| RULE-3 | Two of mark 3's three fold rules are reversed by no selftest case. The l.178 deletion and the FRESH VOID read over all cells both still pass 27/27. With 3 rows, a fresh-only VOID cannot be constructed. | HOLDS (both mutants 27/27) | **FIX-NOW** | The selftest is the reader's only check and the rule is frozen after this round. Add crafted-dir cases (C1, C2, C3, and a fresh-only VOID over a whole HOLDS; ≥ 20 rows, the critic's `rule/tools/craft.py` shape). Lands with RULE-1. |
| RULE-4 | "What differs" is incomplete and its "Everything else is R-70's frozen text" is false. (a) R-70's pre-job checks, `jumps.py` and `answers.sh` (guard pages, subjects of 0-3 tokens, clang x86-64), are DROPPED, so the 128 fresh rows get less answer checking than R-70's fresh rows had. (b)-(e) Other unnamed edits: the no-fresh STOP, the R-71 BOTH LEGS sentence, the outcomes section, the leg-minutes estimate replacing a measured wall, and the dropped models citation. | HOLDS | **FIX-NOW (doc)**; the restore is the kit's choice | Naming the edits is a rule-text edit before the freeze. Restoring `answers.sh` over the 128 fresh rows (or all 684) is the kit's/main's choice. R-0 binds the bars, not the pre-checks. The job's own build does check answers against libpcre2 on every text. |
| RULE-5 | R-70 ruling ids appear bare in R-71's rule and jobs (R-6, R-10, R-11), while r71_rulings.md holds only R-0. | HOLDS | **FIX-NOW (doc)** | Trivial; write "R-70's R-n". |
| FORM-1 | The SAB_REACH of S6030, S6031, S6032 and S6034 probes the DEFAULT artifact, but since R-71 their plants move only the FORCED artifact, so REACH prints on plant and clean alike (r144 GATE-1). S6030/31 drifted in this lane; S6032/34 never discriminated (pre-existing). | HOLDS (S6030 run) | **FIX-NOW** | XS, row files only. Add `--memfn=walk-rotated` to the four REACH lines, and grep the rotated line for S6032/34 as S6076 does. Detection is unaffected: every plant is red on §5. |
| FORM-2 | The Detector comments of S6030/S6031 still say "its deny no longer equals the default", which is false under the R-71 plant. | (hand-applied §5 by the critic) | **FIX-NOW (doc)** | XS; lands with FORM-1. |
| FORM-3 | "The deny wins over the force" holds only within one `--memfn=` string; across two flags the later wins (cli.md §1.16¶4). The spec hunks (tuning.md section 2.66 of lane/memfn-r71¶1, registry.md, options.def) say it flatly. | HOLDS | **DOC** | This is the contract as written (span-loop has the same shape), so it is not a defect. Precision in the spec hunk: "given in one `--memfn=` string". |
| DRAW-1 | `seen()` in gen_pop.py/gen_pop71.py ignores git's rc. With OUT outside REPO the pathspec is fatal and the unseen filter silently passes everything. | HOLDS (minor) | **NOTED** | Not on this draw: the lane's OUT was inside REPO and the re-run reproduced both shas. It is a robustness note for the next draw script (an rc check). |
| FID-1 | The census proves the lever's text under prefix `ta`; the timed `tn.c` is equal to it only by compiler determinism. | HOLDS (low) | **NOTED** | The critic hand-checked tn == `force` on 4 rows. A prefix-normalized cmp would be one line, but nothing is wrong. |

Counts: FIX-NOW 7 (RULE-1, RULE-2, RULE-3, RULE-4 as doc, RULE-5, FORM-1, FORM-2), DOC 1 (FORM-3), NOTED 2 (DRAW-1, FID-1),
PLAN 0, REJECTED 0. RULE-1, -2 and -3 are one unit: the reader fold, the rule sentences and their selftest cases, about
30 min. The rest are rule/row/comment text, about 15 min. No FIX-NOW needs more than about 30 min.

## PROBED-AND-HELD (condensed; full lists in review/<lens>.md)
- **R-0 quotes**, checked word for word against r71_rulings.md (rule lens): items 1, 2, 3 and 5 are faithful, and the
  prediction is written before the freeze.
- **Bars and verdict machinery.** Bars, marks 1-2, noise, LOSS/GAIN/UNDECIDED, VOID, STOP and PRECEDENCE are R-70's frozen
  sentences word for word. The only changes are N→E, the counts, and the r70→r71 / R70T→R71T renames.
- **Jobs.** They differ from R-70's only in names, T, O, the pin slots, R71T_STUB and est. The gcc and clang jobs differ
  only in line 2 and LEG. `frozen()` is byte-identical to R-70's, and the current line 1 reads frozen=no.
- **Selftest.** Re-run: 27 of 27.
- **Draw.** Order: a90c5c60c < 270c497a5 < 1d6ba6445. No src/lib/cli/memfn/src byte moved after the form's commit. Both
  draws were re-run once at the draw commit: the shas bccfd217…/fb617289…, the draw counts 144/168 and the seeds all match.
- **Population.** pop.tsv rows 1-556 are R-70's frozen pop.tsv byte for byte. The fresh rows' set/enc/icase match the flags
  on 128 of 128 and follow R-70's derivation. 5,902 cells, 1,150 fresh, 127 rows without words (1 fresh): all as stated.
  The unseen filter can fail: it flags 555 of R-70's 556 patterns as seen.
- **Form.** `kit_opt_state` gives deny -1 / unset 0 / force 1, and only `> 0` rotates. On 6 witnesses, identity holds both
  ways, default = BASE deny and force minus the hint = BASE default, and the dual sweep extends this to the corpus.
- **Plants.** §5 of run_landmark_walk.sh passes 35/35 on the SUBJECT (hand-applied). Every plant is red on §5: S6030..S6076
  and V1/V2/V3.
  - V1 is also bound by the ASSERT_ZEROs in emit_sweep and memfn_arm.
  - V2 is also bound by residlmwalk and G2 WALKROT.
  - V3 is also bound by residlmwalk's `, 1))` regex. G2 WALKROT alone would miss V3, but V3 is bound twice elsewhere.
  - Every fact has a check: default identity, force = exp1 exactly, deny-wins (the single-string form), and the hint
    present and correct.
- **Pins.** FILEPIN/ABASEPIN go back to 029d24b38, which is exactly the pin R-70 replaced; no other live reader was found.
  There is no abi event (D207: matcher program only; abi 121 in all arms; MF_SITE_ABI 32 unchanged).
- **Arms.** ta/tb are the default (`while (C) landmark_position++;` once) and tn is exp1 exactly once. ta and tn differ in
  that line only. Every timed function has one direct caller, and the arms sit in separate TUs with the same flags. On
  gcc-16 arm64 the hint changes the walk's layout against V2 (unhinted). x86 gcc facts were not checkable on the Mac.

## By-id completeness
RULE-1..5, FORM-1..3, DRAW-1 and FID-1 are all in the table above, each with a verifier verdict, except FORM-2. FORM-2 is a
comment claim that rests on the critic's hand-applied §5 and was not separately verified.

## Lessons for the guide
1. A subject that adds a sub-population verdict ("the fresh rows by themselves") next to a whole-population one needs a
   lens that crafts inputs where the two populations' VOID/FAIL states DIFFER. A 3-row selftest cannot construct them, and
   both answer-tier findings of this round live exactly there (RULE-1/2/3).
2. An off-by-default flip that turns a former default-moving row into a force-only lever leaves every REACH line that
   probed the default artifact non-discriminating (FORM-1). The setup step "REACH on plant and unplanted" found it in
   seconds, so keep it on every lever-shape change.

## RULINGS (kit manager, 2026-12-31 21:55; r71_rulings.md R-1)
- FIX-NOW, all 7 as proposed: RULE-1/2/3 as one unit. RULE-4 is ruled as a RESTORE: R-70's answers.sh and jumps.py pre-checks return, over all 684 rows, the 128 fresh included. Also RULE-5, FORM-1 and FORM-2.
- DOC, applied in the same lane: FORM-3.
- NOTED: DRAW-1 (the draw script is not edited after the draw; its reproduction is re-shown) and FID-1.
- Fix lane: r71fix, on lane/memfn-r71.
