# Lane flipdes2 report: flipcand_design.md rev 2 from review r242

STATE: done (design only; no src/, cli/, lib/ or memfn/ edit; no timing run).

## Summary

docs/design/dfa_engine/flipcand_design.md is now rev 2 (PROPOSED, "rev 2 (lane flipdes2, 2026-12-15), from r242"). Every
r242 finding is disposed as the manager ruled it (the review's closing "Manager's rulings").

- F1 and F2 (answer): LC is stated on EVERY presence entry, each relative to its own position 0. It is the per-offset
  UNION over every ALIGNMENT of the entry, with a position kept only if every alignment constrains it. An alignment is
  one pattern position the entry stands for (every branch, every copy of a repeated byte) x one width group of every
  bounded variable-width piece on EITHER side of the position x one width group of each lookbehind body. Alignments
  whose meet is empty are dropped. The rule is spliced into the real emitted rx.c: 17 of 17 drill arms come out as
  expected. Every union arm has 0 diffs and every rev 1 / one-width reading goes red. Both shapes the ruling named are
  included: a byte required by two positions, and a variable-width piece on each side ("Answer witnesses" below).
- F5: the arch note's reading stands. LC is the item's second reader, and arch RM-7 rides first (separable,
  no-mover). The alignment union is LC's own rule. The item keeps its exact width groups.
- F6: the one-span form. The entry's span widens left, as in the owner's "foobar" at -3. No real reason for two spans
  survived, so there is no owner question.
- F8: the verdict rule is now total: a statistic, a 4-way cell outcome, a regime precedence, one metric per cell kind,
  an A/A re-run rule and SIMD handling. x1.010 is dropped for D206 add. 4's x1.044.
- F3, F4, F7, F9-F19 and the smaller items: text, records and checks, each listed below.
- What was withdrawn: rev 1's R-b0, the MFWSTMT append, the separate SEED fact and the `lc-union-into-set` row.

## Premise test

The F1 loss on rev 1's rule reproduces. The splice drill is the r242 soundness critic's `splice.py` + `cmpdrv`
against libpcre2 10.46, copied to `$PCREC_TMPDIR/scratch/flipdes2/` and repointed at the main tree's build/pcrec,
built after bc8134b68, the last code commit. The critic's build tree no longer exists.

Command: `. scripts/tmpdir.sh; python3 -I $PCREC_TMPDIR/scratch/flipdes2/premise.py`. Pattern `(?<=ab)d|xd`, 100,659
subjects (exhaustive to 7 over `abdxe`, 3,000 random to 40, plus edge subjects).

| arm | LC | control diffs | spliced diffs |
|---|---|---|---|
| rev 1 one-branch reading | (-1 {b}, -2 {a}) | 0 | 97,454 |
| union reading | (-1 {b,x}) | 0 | 0 |

- The first diff is `subj="xd" off=0 pcrec -1--1 pcre2 0-2`, as r242 reported.
- r242 counted 97,453 on its pool. This pool appends "xd" as an edge subject, hence one more.

## Finding by finding (F1-F19 and smaller items)

- F1 (LC on one position; answer): FIXED. Design H1 "THE ENTRIES", "THE POSITIONS AN ENTRY STANDS FOR", "THE
  ALIGNMENTS", "THE FACT":
  - LC is stated per entry, attached in the existing shared per-entry loop (emit_dfa.c 1583-1591).
  - P(e) is every position the entry's hit can be.
  - The union is taken with keep-only-if-all.
  - H2's true-world bullet is re-argued over every position.
  - KR-1 reduces to "the kit checks the context of the entry it picks" (question (3)).
  - C-b1 counts per entry.
  - T-WIN gains `(?<=ab)d|xd`, `(?<=ab)d|(?<=cd)d`, `(?<=foo)bar|baz` and the other shapes.
  - Sabotage row `lc-one-branch` (subject "xd").
  - The mechanism relied on is named: the walk's meet (`rr_cat`). `rr_alt`'s common-tail guard is not used for LC.
  - Witness: "Answer witnesses".
- F2 (gap right of P; answer): FIXED. The alignments include a bounded variable-width piece on EITHER side of the
  position (H1 "THE ALIGNMENTS"; worked `dx?(?<=ad|zdx)` -> (-1 {a,z}) and `(?<=a)[bc]?dx?(?<=bd|cdx|ad)` ->
  (-1 {a,b,c})). Added to T-WIN, with a sabotage row `lc-right-gap-wmin` ("zdx"). Witness: "Answer witnesses".
- F3 (RM-1 names two units): FIXED.
  - Header "NAMES": "arch RM-1" (the seed iterator, pcrec) vs "kit RM-1" (the M2.1 delegation). D211's uses are the
    kit's, and no unqualified RM-1 remains.
  - The walker-kind field and `MF_SITE_ABI` appear only on kit RM-1 (Units 3).
  - The membership accessor moves to unit 6 (E wiring, its first reader).
  - The seed is the walker kind's `forward-seed` VALUE. KR-2 item (2) is merged into one fact.
  - The event class of adding the value is stated: an `MF_SITE_ABI` step by the kit's GATE rule, which KR-2 asks the
    kit to confirm.
- F4 (false seed gloss): FIXED. The gloss is withdrawn. The value is stated as membership only ("q CAN be a re-entry
  state"), with the counts as C-T6 (re-run, below). C-E1 counts runs per ENTRY kind and the NEXT-target seed states.
- F5 (LC is the item's second reader): FIXED as ruled.
  - Arch RM-7 rides first in Units 2 ("Small refactors" ARCH RM-7 bullet): req.c -> desc.c, a stored fact, no-mover.
  - H1 "THE ITEM AND RM-7" answers the ambiguity: the union is LC's own rule, outside the item.
  - The item keeps its exact width groups. The arch note's S15 WIDEN is read as "the item exposes its width groups;
    the reader unites them".
  - This is not a departure: it keeps every item term exact, and arch S15 is the site.
- F6 (two spans on a RUN entry): FIXED, the one-span form (H7 "WHAT CROSSES").
  - The widened entry carries context positions with their own marks and no `omin` floor, and the entry's positions
    as today.
  - It is argued against `context-producer-home`, the arch note and D191 item 3. KR-1 (3) asks whether the kit's run
    recognizer takes the widened layout.
  - No real reason for two spans was found: the recognizer question is a kit fact, not a reason against the form. So
    there is no owner question (see "Owner questions raised").
- F7 (no exactness mark): FIXED. H1 "EXACTNESS": a position is EXACT only when one alignment remains and its set is
  exact, and HULL otherwise. Marks cross in KR-1; MFPRES gains `ctx_exact`; sabotage row `lc-hull-marked-exact`, with
  check 7 as its detector.
- F8 (verdict rule not total; x1.010): FIXED (the "THE VERDICT RULE" paragraph).
  - The statistic is the median of 5 runs with an IQR conjunct (D206 add. 4 row 2's form).
  - Cell outcome, first match: UNDECIDED (A/A above x1.044 after one re-run) > LOSE > RECOVERED > NEUTRAL.
  - Regime precedence: LOSE > UNDECIDED > PASS > NEUTRAL.
  - One judging metric per cell kind. A SIMD loss is reported and never decides a verdict. x1.010 is DROPPED (it had
    no record and no derivation) for x1.044.
- F9 (goal ranking; no deleted list): FIXED. Goals rank G1 = G3 (the gate) > G2 > G4. A new "What is deleted" section
  records that `pick_skip_states` stays (DIS-3) and only the 192 rule leaves.
- F10 (arch RM-1 plants): FIXED. Three named rows: `seedit-unanch-rows` (answer-red), `seedit-reseed-live` (S4484's
  witness) and `seedit-pre8-s1g` (REACH-only, a counting witness, named so). The iterator's ORDER is atom-major with
  `s1g` interleaved.
- F11 (start_readers.tsv rows): FIXED.
  - The `unanch_start` row trades `+pcrec_dfa_seed_rows` for the iterator.
  - The `dfa_form_derive` row goes from `s0,s1g` to `s0`.
  - The iterator gets its own row. The accessor gets an ACCESSOR row at unit 6 and joins SEED_FACTS.
  - The arch note's "touched at its skip-selection call only" is reported as wrong (header, for the arch owner).
- F12 (identity holds; coverage): FIXED.
  - Kit RM-1's gate adds the cap/tie witness `a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f` with a K35 count.
  - The DIS-3 trigger names its population: the flip population plus the bench's pinned set, not the corpus, which
    holds synthetic cap witnesses.
  - The census proxy is "more than 4 eligible states of stay >= break-even".
  - The SUSPECTED layer/opts conditioning becomes a KR-2 question ("does it?"); if it does, those arms join the gate.
- F13 (census stops cannot fire; per-consumer control):
  - FIXED for C-b1: STOP if no cell is RECOVERED; go to the owner if a regime moves only the wrong way.
  - FIXED for C-E1: mass-weighted, "< 5% of bytes in seed-entered runs longer than B = 6", with the 5% labelled
    (D149).
  - FIXED for C-E2: "still stuck" means table steps >= 50% of the subject length (labelled).
  - FIXED for the controls (H1 "THE CONTROL, PER CONSUMER"): the machine reading for DFA entries, including the D206
    checker's tables; a libpcre2 differential for VM, hybrid and FIRST-slot entries.
- F14 (multi-axis arms): FIXED. An arm-by-axis table: each verdict comparison changes one axis. The G2 deny comparison
  is a GOAL READING, never a verdict. B is split into B1 (render) and B2 (gap alignments), with E against DELEG and the
  2x2 for b+E.
- F15 (MFPRES append has no reader): FIXED (H7 "THE TRACE AND ITS CHECK").
  - (b)1 extends run_deleg_sites.sh CHECK 7 from `$3..$7` to `$3..$11` (rev 1 said check 5).
  - Three fixtures: `(?<=abc)z`, `(?<=abcdefghij)z` and `(?<=ab)c?d`.
  - The planted-fixture control gets a ctx swap.
  - The MFWSTMT append is dropped (no in-tree reader).
- F16 (PF_FACT spec readers): FIXED (Units 4).
  - The row is DERIVED with DENY mask 0, like `req_landmark_maxoff`. Its inputs are named, so no tuning.md "Facts
    emptied" line moves.
  - If a non-zero mask is chosen at the build, the listed §2.27¶5 / §2.28¶8 lines move in the same change.
  - facts_listing.md §4.1.2 gains a value paragraph; `used` reads `no` (§4.1¶2).
  - The row's NAME is left to the build. The brief allows no new ids, and rev 1 named none.
- F17 (sabotage rows that cannot red as named): FIXED.
  - Every LC row names its witness, subject and detector.
  - `lc-gap-one-width` is split into wmax-only ("abd") and wmin-only ("abcd").
  - `lc-core-off` is planted on pcrec's statement (REACH-only, counting witness "bcz"); the kit's render belongs to the
    kit, and asan detects a render with no bounds test.
  - `lc-cut-silent` is added, with the w > 8 fixture.
  - `lc-union-into-set` is withdrawn: the union never lives in `RbRuns`, so the row has no site.
  - `stay-primitive-neighbour` gets two detectors: the test-codegen presence fixture, and a new .rxt row `.*=.*` on
    "x\na=b" -> 2 5.
  - `seed-kind-all`'s detector is a test-codegen structural fixture.
- F18 (RM-5 home and joiners): FIXED.
  - HOME: emit_dfa.c, so site_manifest.tsv's STAY companions stay under src/gen and C17 stays green.
  - JOINERS: two, `pick_skip_states`' count (5562) and `cand_from_escapes` (4843). The six non-joiners are named.
  - The binding checks are trimmed to S01, S78, S614, S72 plus the new anchor.
- F19 (R-b0; the shared helper): DOC. R-b0 is WITHDRAWN: the per-entry attach point exists, and its four anchors stay
  put. COVER's `cover_window` side spans are named as the sibling. Whether they move to the one-span form is
  [CTX-SIDES-PRODUCER]'s question at its start (D77); no helper is built now.
- SOUND-3:
  - (i) LC is contiguous from -1: the first free offset ends it, and H7's "interior 256" sentence is gone.
  - (ii) W is the SET of width groups (`(?:xy){0,4}` gives five groups); that pattern is added to T-WIN.
  - (iii) Unequal alternatives and mixed-width UTF-8 are covered as item width groups in the alignments.
  - (iv) K < 0: "LC is not stated" on an entry with any position before the match start, counted by C-b1.
  - RULING-10: H7 cites D161 add. 16 "at K = 0", and `context-producer-home` in general.
- SOUND-4: the bound is stated. Alignments are capped by `PCREC_MAX_REQ_PIECES` (10, MEASURED; over it LC is not
  stated), and each alignment is read at -1..-8 before the union: at most 10 x 8 unions per entry.
- ESTATE-2: C-T5 is corrected and re-run (command in the design's "Today numbers"):
  - 263 primed forward machines; best-stay bins 13 / 228 / 17 / 1 / 4.
  - Of the four at 192+, 2 are picked and 2 are scan-edge declines. Rev 1's fifth was `s0` itself.
  - One of the 3 stay artifacts is a non-seed pick.
  - C-E1 reads `s0` and the head range from the artifact.
- ESTATE-4: the bound IS the `more` hook, stated per direction: a forward ceiling; a reverse/landmark floor, with a
  RESOLVE machine's moving floor and the view rule on pcrec's entry guard. KR-2 says a form stops by `more`.
- READY-12: the abi sentence now reads "a stamp, interface or SCAFFOLDING byte (the kit's render states which, D207)".
- RULING-2: the quote is completed ("In particular we should do the flag cleanup next session"); [FLAG-DEMOTE] is
  "scheduled next session".
- RULING-9: a new "Register and roadmap rows" table covers 10, 21/30/24, 40, 47, 52, H-SITES, A-KIND, A-PLAN,
  H-ABI/H-COUNTS. KR-1 (5) asks whether the two `MF_SITE_ABI` steps are one event and how they order against
  [FLAG-DEMOTE].
- MEAS-6: the census is costed at a lane-day, with the pattern as the parallel unit.
- MEAS-7: C-E1 has ONE HOME, [CLASS-RUN-SKIP]'s census (whichever runs first); this design adds two requirements to it.
  LC is R-53's fact shape at negative offsets, and KR-1 (1) keeps one statement path.
- Manager record actions (r242):
  - RULING-11 (a): KR-2 now amends R-54 (3) BY NAME ("the 192 rule retires; `pick_skip_states` keeps eligibility,
    order and cap").
  - RULING-11 (b): the delegation is "BYTE-IDENTICAL; a mover is a STOP" (D186 table, ORDER, KR-2).
  - The plan row [CLASS-RUN-SKIP]'s `next:` line and flipcand_arch's "What is deleted" are the manager's to align at
    landing. Both are named in the design header and "What is deleted".

## Answer witnesses

Method, pool and the 17-arm table are in the design's own "Answer witnesses" section.

Commands (each run from a plain shell):
- `. /home/pcrec/projects/pcrec/scripts/tmpdir.sh; python3 -I $PCREC_TMPDIR/scratch/flipdes2/drill.py`: 17 arms,
  "cases 17 bad 0", 68 compiles; log `$PCREC_TMPDIR/scratch/flipdes2/drill.log`.
- `python3 -I $PCREC_TMPDIR/scratch/flipdes2/drill2.py` (log drill2.log): the two per-branch mandatory-position LCs of
  `(?<=ab)dyd|xd` both give 0 diffs. The three `--engine=vm` byte arms printed SPLICE-FAIL. The VM byte artifact has no
  landing hit, only a presence memchr (rx.c line 269 of `d2-vm-f1-alt-union_lc`). So those arms are not witnesses, and
  the design says LC has no reader there.
- `(cd $PCREC_TMPDIR/scratch/flipdes2 && python3 -I tools/twin.py)` (log twin.log): "TWIN claims 84 violating 0".

Results:

| shape | union arm diffs | rev 1 / one-width arm |
|---|---|---|
| `(?<=ab)d\|xd` | 0 | 96,777 |
| `(?<=ab)d\|(?<=cd)d` | 0 | 24,999 |
| `(?:(?<=ab)\|x)d` | 0 | - |
| `(?<=foo)bar\|baz` | 0 | 5,773 |
| two positions: `(?<=ab)dyd\|(?<=yz)xd` | 0 | 1,156 (K's position alone) |
| two positions: `(?<=ab)dyd\|xd` | 0 | - |
| a run over a repeat: `(?<=ab)(?:dc)+` | 0 | - |
| right gap: `dx?(?<=ad\|zdx)` | 0 | 20,249 |
| each side: `(?<=a)[bc]?dx?(?<=bd\|cdx\|ad)` | 0 | 3,045 (right at min); 23,284 (left at min); 118,645 (left at max) |

- Every control: 0 diffs.
- The STOP RULE did not trigger: both F1's union rule and F2's two-sided rule are 0-diff on every drilled shape. No
  narrowing was needed.

## Owner questions raised

None.
- F6 found no real reason for two spans. Whether the kit's run recognizer and `kit_pres_picks` take the widened layout
  is a kit fact, asked as KR-1 (3); it is not a reason against the owner's one-span record.
- F8's x1.010 is dropped for the frozen x1.044, as the ruling allowed, so no new threshold goes to the owner.
- The design's two labelled census cuts are answer-free census thresholds (the manager's call, D149 labelled): C-E1's
  5% and C-E2's 50%.
- `exit-set-form` stays the owner's open CONFIRM, unchanged.

## STATE AT HANDOFF

- Rulings file: worktrees/flipdes2/docs/dev/lanes/flipdes2_rulings.md was re-read before each commit and is EMPTY.
  Last R-n applied: none.
- Committed on lane/flipdes2: docs/design/dfa_engine/flipcand_design.md rev 2 and this report.
- Scratch at `$PCREC_TMPDIR/scratch/flipdes2/` (not committed): the drill scripts (premise.py, drill.py, drill2.py),
  their logs, the copied tools/ and estate/ scripts, and the spans_arch.md copy.
- Owed: none. No timing was run, and every compile was a single pattern under nice.
- For the manager:
  - Two flipcand_arch sentences are reported wrong: "What is deleted" still retires `pick_skip_states`, and RM-1's
    "`dfa_form_derive` touched at its skip-selection call only".
  - KR-1 and KR-2 are drafted in the design and are the manager's to file.
  - The r242 re-check (soundness and readiness on (b)1/(b)2, plus the ruling lens for F3/F5) is next.
