# u3fixd2 report: checkers.md REVISION 12.1, U3 step 3d per review r199

Lane u3fixd2 (opus), 2026-12-09. Branch lane/u3fixd2 (off lane/u3fixd f70e30c3c; main a062e9d86
merged in at 1d9251121, a clean merge, so D207 and the r199 review files are in the lane's tree).
DESIGN ONLY: nothing under src/, cli/, lib/, memfn/src/ changed.

## Summary

- `docs/design/checkers.md` step 3d is now REVISION 12.1 (it replaces REVISION 12 in place, which
  stays in git at 2f2cffdc1). It answers every r199 finding inline, marked `[r199 ID]`, and adds a
  REVISION 12.1 block and a status line at the head of the note.
- K182 (lane/k182fix) is a PREREQUISITE and lands first. THE CENSUS paragraph and the seeded
  GENERAL FORM sentence are rewritten from its outcome:
  - The seeded half is fixed by K182's conditional reseed (`pf_emit_ofs_land`).
  - On PRIMED machines the conditional rule does NOT suffice. This is argued by a reaching drill,
    not by analogy. F-4 (`docs/dev/lanes/u3fixd2_evidence/`, RUN at the K182 build) re-runs F-3's
    move-only re-entry patch with no fact, plus two primed twins of r199's `CTX L(?:S L)* T`
    family. Every fact-FAILS row goes wrong: c1 254, c2 254, w1 58 and w5 1,235 wrong of 20,000,
    with 10,168-15,532 moves. The fact-HOLDS control reads 0 wrong over 5,235 moves.
  - c1 is hand-worked: `(?<!bc)XYZ(?:bcXYZ)*d` on `XYZbcXYZd`, with one traced move q = 4 -> L = 5.
    The step of K182's argument that fails is "every q' > q carries its true context". That step
    holds only for a ONE-byte context. A primed window of W bytes lets a stale completion start up
    to W-1 bytes past q while having read the bytes before q as empty.
  - Outcome: 3d-B REUSES K182's landing rule. Every primed landing reseeds only where it moved, so a
    no-move landing pays no priming walk. 3d-B also KEEPS `s0-fresh` as the admission of every
    primed re-seeding row.
  - The seeded K < 0 general form now reads: "no fact needed (K182's one-byte premise) but B-1's
    re-test rides along". It stays NOT BUILT, with a named drill for its trigger.
  - A further general form is named but not built and is HAND: a primed move of at least `before`
    bytes is sound without the fact for K >= 0 rows, and a shorter move could be walked instead of
    reseeded.
- The owner's `parity-naming: b` (R-1 of the rulings file) is applied:
  - The bench section's verdict row 2 gains the noise-floor conjunct.
  - It is recorded as D206 addendum 4 in `docs/dev/decisions.md`.
  - THE ACCEPTANCE item 3 states both floor sources as facts, Part C (x1.044) and Part B (x1.084),
    and marks "floor source: manager to confirm".
- Checks: `make -s test-plan-lint` PASS and `make -s test-spec-history` PASS, both RUN in the
  worktree at 8e212cb9a.

## Finding map

The r199 Manager rulings section, quoted verbatim (`docs/dev/reviews/2026-12-09-r199-u3fixd.md`):

> - Verdict: NOT READY for a build go, as proposed. Every PROPOSED disposition is RULED as proposed, with these notes:
> - ANS-1: FIX-NOW as its own bug lane (k182fix, opus), independent of 3d and AHEAD of it; filed as K182 by that lane. Reproduced by the manager on main b8ef92974 with plain `build/pcrec -p rx --features all --emit-main` (no lever): all three of `(?<!b)XYZ(?:bXYZ)*c` / `XYZbXYZc`, `\bab(?:cab)*d` / `abcabd`, `(?<![a-z])abc(?:dabc)*e` / `abcdabce` print nomatch; python `re` gives (0,8), (0,6), (0,8). The fact-vs-conditional choice is the lane's to state with evidence; the class and every sibling row are the lane's scope (D203).
> - B-1..B-6, A-1, A-2, C-1..C-3, D-1, M-2, G-1: FIX-NOW in one design revision lane (u3fixd2) AFTER k182fix delivers (3d-B's census paragraph and general-form sentence are rewritten from the fix's outcome). B-6: state the bound and carry it as an instruction card under the lever (no amortization design now; D77).
> - M-1: FIX-NOW text in u3fixd2, except the parity reading, which goes to the owner as `parity-naming`.
> - Open questions: `sync-guard` settled by standing rules as proposed; `fresh-fact-seeded` settled (ANS-1, D203); `hat-primed` HOLD (D77), named a premise decline; `split-name`: split only EXPORTED entries and use the existing `<prefix>__<entry>` family (answer-free, manager's choice, C-2).
> - Step 4b's abi ground re-derived under D207: PLAN, onto step 4's revision.
> - Recommendation (a D27 spec-first test author for the seeded/primed restart family, promise "a scan restart never drops a match"): ACCEPTED; launched after k182fix's design is known, in a cell.
> - Process changes: both ACCEPTED (critic SKILL §4 soundness row; COMMON re-run command quote).

Other rulings in force: Frank 2026-12-09 "u3-fix-first: yes"; "abi-interface: yes" (D207); R-1
"parity-naming: b" (this lane's rulings file, owner 2026-12-09).

| r199 id (critic ids) | answer in checkers.md step 3d (REVISION 12.1) |
|---|---|
| ANS-1 (SOUNDB-1/1a/1b, SLOTS-10) | Head paragraph: K182 is THE PREREQUISITE. 3d-B "THE SEEDED HALF IS K182" replaces THE CENSUS. "DOES K182'S RULE SUFFICE ON A PRIMED MACHINE? NO" gives the F-4 drill and the hand-worked c1. "SO 3d-B REUSES K182'S RULE AND KEEPS THE FACT". The seeded GENERAL FORM is rewritten under THE K < 0 VERDICT. |
| B-1 (SOUNDB-2/2a) | 3d-B "THE ACCEPT BIT AT A MOVED LANDING": the one reseed body re-tests the accept bit, emitted where the column has an accepting cell. The re-test was chosen over the viewed order. Witness cell `s|xabccabc|0|8,8|(?<=abc)(?<!xabc)y*`. Plant S-NEW-11 is the re-test, not the fact. THE PROOF now names the observed-event proviso. |
| B-2 (SLOTS-4) | 3d-B "WHERE THE FACT IS COMPUTED": `pcrec_build_min_dfa`, after the last minimization and before any `tr` rewrite (edge_read's slot), stored as `PcrecDfaFacts.s0_fresh` and traced. An island is handled at the same point. Plant S-NEW-10 "walk on the unminimized machine". |
| B-3 (SLOTS-1) | 3d-B "ONE PREDICATE, READ BY ALL THREE SITES": `pcrec_dfa_reseed_writes(d)` is read by `pf_emit_ofs_reseed`, `pcrec_dfa_scan_state_written` and `dfa_form_derive` (the last also iterates the column). Witness `(?<=ab)[^y]*y` on `zabqqy`; plant S-NEW-12. |
| B-4 (SLOTS-3, SLOTS-5) | (a) THE K < 0 VERDICT: `req_k_reentry_sound` = "K >= 0 OR the machine is PRIMED", and the fact is read by the decline row alone. (b) THE FIX, rows: WINDOW_RESEED is re-declared a `cost` row and S4416 is retired. "WHICH ROWS GAIN": three rows, `run-pinned[-bounded]` and `handoff-reentry`; the offset-set pair stays dead via the window. The head paragraph's non-goal lift says the same. |
| B-5 (SLOTS-2 + addendum) | 3d-B "EVERY READER OF THE DECLINE SPLIT, BY GREP": product_check.c `want[]` (compile break; `s0-fresh` read independently from the EMITTED tables), start_readers_check.py `EXPECT_ROLE`, start_readers.tsv's `dfa_reseed_exact` row, S3884's anchor, run_product_emit.sh's id map and pins, `PLANT_PINS`, tests/lookaround/CLAUDE.md, internal.h, and the `REACH_ONLY=1` matrix. |
| B-6 (PRIMEA-1) | Standing question (1) plus 3d-B "THE RUN-TIME BOUND": O(landings x min(before, distance to the last synchronizing byte)), set beside 3.6's term. Instruction card under the lever: `(?<=b[!a]{N})!` at N and N/2 on a subject and its double, failing above x2.2 per doubling. Amortization is named, not designed (D77). |
| A-1 (PRIMEA-2..5) | 3d-A PLANTS: S-NEW-3 flips `abcx`, and S-NEW-3b (`+ 1`) flips `abx`. S-NEW-4 is the answer witness `(?<=ab|xyz)c` on `abc` with the unclamped-bound spelling; the ASan witness is withdrawn. S-NEW-5 is the non-equivalent mutant (the reverse walk steps left to right), with walked witnesses `a+(?=baz)` and `a+(?!bc)`; `bar(?=baz)` is withdrawn. 3d-B THE COMPILE-COST WITNESS: the cells budget binds; the witness is the largest admitted member (n = 11); the rows x 256 start term is charged. |
| A-2 (PRIMEA-6) | 3d-A LENGTH FOLD: `row = min(k, before)` with the compile-time fact pair and no table. Where the pair fails, the walk stays. REVISION 12's `after[]` table is listed under DELETED. |
| C-1 (ENTRYCD-1, -2; MEASURE-8) | 3d-C SIBLING SITES: TEN by grep in three files (emit_comb.c 6, emit_iter.c 2, emit_dfa.c 2). Per-form edge counts: DFA 7/8/5 (utf8), rev-end tie +1, VM 4/7. The card's floor names one artifact per form. The FORWARD-rung two-direction split is stated. |
| C-2 (ENTRYCD-3) | 3d-C THE FIX: only EXPORTED entries split. Bodies use `<prefix>__<entry>` (`split-name` RULED), with a collision check. |
| C-3 (ENTRYCD-4, -5) | 3d-C DEFECT CLASS names gcc/ELF default semantic interposition (clang and Mach-O noted). WHAT EACH CALLER PAYS covers the static-link/clang cost, accepted and read once on the card's static arm. TEXT READERS RE-AIMED: S-FB5, run_rev_end.sh, S183/S1070/S1072. SPEC: no interposition promise; only the abi step's own readers move. |
| D-1 (ENTRYCD-6, -7) | 3d-D: "THE FACT IS OVER THE VERIFIED POSITIONS" (the kit's site facts across D157; the converse of G1). THE FIX covers three loop shapes and the scan-edge goto replacement. Four side effects are listed, each safe. The general form is corrected to a VERIFIED-STRETCH FAST-FORWARD. DEFAULT MOVERS: about 100 per arm, declared. S-NEW-8 is withdrawn as equivalent. |
| M-1 (MEASURE-3, -4, -5; SLOTS-9) | THE ACCEPTANCE "Its rules are fixed HERE": the extra re-run is DROPPED; rows 2-4 apply per cell and row 1 per class; per-trial values are asked near the line; WHAT EACH OUTCOME DOES lists (i)-(v), with 3d-caused regressions and worse-than-b154 cells going to the owner before step 4. `parity-naming` was answered `b` by the owner (R-1) and is applied: row 2's floor conjunct, the floor's two sources, "manager to confirm". "The sixteenth is noise" now reads "row 2 fired; u3slow found no mechanism". |
| M-2 (MEASURE-1, -2, -6, -7, -8, -9) | 3d-C: `lka-pos` x1.18 (tsv), "after" figures HAND-from-report, and `lka-nonatomic` static x1.50 so C is not its main cause (x1.16-x1.50 expected). 3d-D's figure is HAND-from-report. 3d-B: only the handoff row was measured, and earlier first-match rows may serve. 3d-A: "the four growers" (layered-k4 220, reach-dense fold). F-1: utf8 has 5 edges, 17 distinct artifacts. THE DIAL: only budgets <= 9,173 decline layered-k4; 9,174..16,383 move nothing; the SLOWER range starts at 95; the re-open path is chartered by the manager via u3dial's join. |
| G-1 (SLOTS-6, -7, -8, -11) | Head paragraph: 3.10 is quoted verbatim, the trigger fired for `handoff-reentry` only, and the others ride along. GOALS PER UNIT, with the widening flagged to the owner. THE abi READING restated from D207 verbatim. General forms: RUN FOLD is the scan-edge pass on the priming machine; RESEED/HAT_RESEED/WINDOW_RESEED are one family with three reasons; 3d-D's fact is the converse of G1. 3d-A abi is "none now; the declaration counts at step 4". 3d-D's no-step holds on a bound (no comment, no layout). |
| G-1 PLAN (step 4b abi) | Step 4's 4b bullet carries a PLAN note: the ground must be re-derived under D207 at step 4's revision. Step 4 is not rewritten. |
| Open questions (SLOTS-12) | `sync-guard`: settled (3d-A COST CAVEAT). `fresh-fact-seeded`: settled (K182 paragraph). `hat-primed`: HOLD, a premise decline (THE FIX, rows). `split-name`: RULED (3d-C). |
| Recommendation (D27 author) | Not this lane's: ACCEPTED by the manager, launched after k182fix. The drills named in 3d-B (F-4's rows, the `CTX L(?:S L)* T` families) are inputs it may use. |

## Revision

What changed, by file:
- `docs/design/checkers.md`:
  - The status line (rev 12.1).
  - A new "REVISION 12.1" block at the head.
  - The units table's U3 row.
  - Step 3d rewritten in place (from "**Step 3d." to before "**Step 4.").
  - The bench section's verdict row 2 (noise floor, D206 add. 4).
  - Step 4's 4b PLAN note.
- `docs/dev/decisions.md`: D206 addendum 4, holding the verbatim ruling, the question as asked, the
  rule frozen before data, both floor sources and "manager to confirm".
- `docs/dev/lanes/u3fixd2_evidence/`: README, `scripts/primed_cond.sh` and its output
  `primed_cond.txt` (F-4).

Every "today the tree does X" number, with its source:
- My grep counts are RUN on lane/k182fix 987aaf1b2 with `git grep`; the commands are quoted in the
  text: the ten 3d-C sites, the reseed call sites after K182, 7 `CAND_DECLINE_RESEED` rows, the
  readers' lines and 0 spec interposition lines.
- F-4 is RUN. The command is
  `docs/dev/lanes/u3fixd2_evidence/scripts/primed_cond.sh worktrees/k182fix/build/pcrec-harness $PCREC_TMPDIR/scratch/u3fixd2/drill`,
  run under `scripts/watchdog`, nice 19, with 10 compiles.
- Lever artifact identity between the K182 build and main b8ef92974 is RUN (cmp after the `#include`
  name).
- Witness answers are RUN with python3 `re`, except `(?<=ab|xyz)c`, which python cannot compile;
  libpcre2's `2 3` there is r199 primeA's RUN.
- Critic figures are cited as r199's RUN, by critic file.
- u3slow prose-only figures are marked HAND-from-report.

Choices this lane made that a reviewer should check:
- (1) B-4 (b) offered two options, and I took (ii): WINDOW_RESEED stays on `DFACT_PRIMED` as a
  `cost` row, and S4416 is retired. Reasons: D77 (no cell needs offset-set on a primed machine) and
  the price question stays at the kit's seam. Option (i), one hazard bit for the window too, is the
  named trigger.
- (2) B-1 uses the re-test, not the viewed order: it is local to the one reseed body.
- (3) M-1 drops the extra alnum36 re-run rather than giving it a combination rule.
- (4) r199's ruling note says "9" sibling sites. The grep prints TEN. I wrote ten and explained the
  difference (the two rev-end lines).
- (5) 3d-D: after D-1, S-NEW-9 (a cost plant) is the only plant, because forcing the fact is
  answer-free.

Not run (no build go; no box work needed beyond F-4): none of the plants or witnesses has been run
against a built 3d. Each is marked HAND or cites the critic run it rests on.

## STATE AT HANDOFF

- STATE: delivered. Tip: see the final commit on lane/u3fixd2.
- Rulings file: last entry applied R-1 ("parity-naming: b").
- Readiness, as I judge it:
  - 3d-C: ready for a build go, after K182 lands.
  - 3d-A: ready.
  - 3d-B: ready for a light re-check first. It has the most new text: B-1's rule, B-2's site,
    B-3's predicate, the `cost` choice, the run-time card.
  - 3d-D: ready. Its fact needs the kit's verified-positions site facts, which exist in precheck's
    site description; a kit request is owed only if pcrec cannot read them today (HAND, the
    builder checks).
  - THE ACCEPTANCE: ready, except the floor source.
- Open questions:
  - (1) Floor source for row 2: Part C x1.044 or Part B x1.084. Manager to confirm (R-1 said not
    to pick).
  - (2) The B-4 (b) choice above, if the manager prefers option (i).
  - (3) The "9 vs 10" site count, for the record.
- Owed: none. No queued jobs. Scratch: `$PCREC_TMPDIR/scratch/u3fixd2/`.
