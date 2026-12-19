# CRITIC checks: memfn-landctx2-design (r252)

## Status of r251 findings

- I (SLOTS-9): FIXED — every trigger names its producer: LC-2 (665: the kit at V2, card `dins_check`, G2 reference loop in count mode, MFPRES unit-4 `ctx_*`), U-a (666: the unit-4 lane, flipcen instrument + handoff column), U-b (667: unit-4 lane population run, `REQ_WHY` x `ctx_w`), U-c (668: `why=rung` count). Caveat (not a finding): `ctx_*` beyond `ctx_w` (674-676) is unnamed, so LC-2's reference-loop input (the sets) rests on unit 4 printing them.
- Q (EVIDENCE-1): PARTLY — the choice is derived from stated facts and both plants exist (587-598, 647-650), but the comparison is not stated EXACT and today's family check is one-sided (CHECKS-1), the run arm needs the reply extent (CHECKS-2), and the derivation omits `on_miss_leaves` (CHECKS-4).
- R (EVIDENCE-2): FIXED — the PC2 identity gate (600-604) with plant `pctx-loop-under-deny` (651-652); its cause list misses generic-by-`on_miss_leaves` (in CHECKS-4), and its member arm has no generated site yet (CHECKS-3).
- S (EVIDENCE-3, EVIDENCE-8): PARTLY — rows (a)-(e) all present (621-655) with layouts; (b) origin and (c) floor-run are red one-sided; (a) chain-short/skip-inner are GREEN unless the oracle is exact (CHECKS-1); (d) wrong-entry on a member and (e) bound-member-only have no reachable member-landmark site in today's generator (CHECKS-3).
- T (EVIDENCE-4): FIXED — information only, hold-rate axis, entry-kind axis, 0-bit cells, one metric (515, 519-527); a definitional bias in `dins_hit` is CHECKS-7 (SUSPECTED).
- U (EVIDENCE-7): PARTLY — flipspike dropped and `(?<=ab)c+` excluded (203-206), but six C-b1-stated patterns (five K>0 handoffs incl. both RUN-site ones, and the control) are neither in the goal nor excluded (CHECKS-6).
- V (EVIDENCE-6): FIXED — 459-462 `8 - ceil(log2 |S|)` per position, `bits` the sum, matches flipcen_report.md :58 verbatim in formula; 278-279's EXACT 5,876 / HULL 812 / 6 all-256 match :58-59.
- X (EVIDENCE-8): FIXED — layouts U/L/A reused from g2_pres_run.c (615-617; driver :345-355, :722-753) and each row names its layout.
- X (EVIDENCE-9): FIXED — 111-114 and 514 say "the same predicate ... NOT the same instruction mix ... one run per cell", matching flipcen :19 and :82-84.

## Findings

### CHECKS-1 — CONFIRMED — the G2 oracle's comparison is not stated as EXACT; today's driver holds an ASSIGN answer only ONE-SIDED, and under that form chain-short, skip-inner, never-pc1 and trace-lies are GREEN
- Subject: THE ORACLE / THE EXPECTED CHOICE (lines 582-598: "the kit's ANSWER is held to it"); rows `pctx-chain-short`,
  `pctx-skip-inner` (627-629), `pctx-never-pc1` (649-650), `pctx-trace-lies` (645-646); ASSIGN rule 401-405 (which itself
  says a SUBSET check is "also sound").
- Code: today's only ASSIGN-answer check in the family, memfn/tests/g2/g2_pres_run.c `pres_check` (:650-672 at the review
  tree), is the SOUND direction only: `out >= floor && out <= want` (want = least whole occurrence). Exact equality exists
  only for the fixed §3.5 witnesses (P0, whole extent).
- Every under-checking plant returns an EARLIER candidate (a superset): sound, so (i) pcrec + libpcre2 can never see it
  (the DFA verifies), and (ii) a one-sided kit-level check cannot either. Only `out == expected` reds them.
- Repro (kit level, the run FUNC called directly, 2,496,457 calls, subjects 0..23 bytes over "abxyzq", every pos):
  `gcc-16 -DRXC='"$S/p/<ID>/ms.c"' $S/tools/kexact.c` (checks/tools/kexact.c; plants by checks/tools/splice.py on
  `(?<=ab)xyzq`, CTX 'a|b'):
    R2 (PC1 as designed)   exact_diffs=0      one_sided_diffs=0
    R2short (omit -w)      exact_diffs=62962  one_sided_diffs=0      <- GREEN one-sided
    R2skipinner (omit -1)  exact_diffs=62954  one_sided_diffs=0      <- GREEN one-sided
    unspliced (= never-pc1 / trace-lies text)  exact_diffs=462496  one_sided_diffs=0  <- GREEN one-sided
    R2origin2 (scan origin) exact_diffs=12306 one_sided_diffs=12306  (red both ways)
  Matcher level (kit/splice drill, guard pages, vs libpcre2): M1short 508 runs 0 diffs, M1skipinner 506/0, M1never
  498/0, R2short 504/0, R2skipinner 492/0 — all GREEN, as expected for a filter.
- Expected: the design states the comparison is EQUALITY (out == the oracle's c, NOMATCH iff the oracle's NOMATCH) in
  every pass, and names it as a NEW check (not today's `pres_check`, which it must not be mistaken for).
- Severity: design (the check cannot fail on 4 of its 17 rows as the family's existing check would be read). Effort: S
  (text) + the build's driver. Blast radius: S(a), Q's two plants, the untraced half of trace-lies.

### CHECKS-2 — CONFIRMED (by code) — an EXACT oracle at a RUN landmark needs the kit's reply extent, which line 583 says the oracle never reads
- Subject: line 582-585 ("reads none of the kit's derived terms, ranks, text or trace records"), the ASSIGN rule line 402
  ("E's own positions hold AS TODAY").
- Code: on P3 (OPTIONAL pick) the derived run part verifies only the reply's extent `[ver_lo, ver_lo + ver_len)`, which
  may be PARTIAL (g2_pres.h:51-55 and g2_pres_run.c header: "the reply's extent may be partial (P3's)"; the driver reads
  it off `mf_class.run`, FAM-2). "Today's own positions hold" at a run landmark therefore means "the VERIFIED positions
  hold": a kit decision (finder.c's P3 pick), not a stated fact. An oracle over "its sets, w, lo, omin" alone predicts the
  least WHOLE-run occurrence, and on a partial-extent site must either mis-predict (false red) or fall back to the
  one-sided form (CHECKS-1).
- Expected: the design names the ONE kit reply the oracle may read (the run's verified extent, FAM-2's house practice,
  itself already controlled by the C2 EXTENT classifier) and says why that input is independent of the CONTEXT decision;
  or restricts exact run-landmark checks to whole-extent (P0) sites with a counted floor and says so.
- Severity: design. Effort: XS text. Blast radius: every run-landmark row (origin-scan, floor-run, bound-run-only,
  chain rows at a run).

### CHECKS-3 — CONFIRMED (by code) — today's G2 presence generator never produces a MEMBER-landmark site; every member-landmark row's witness needs an unnamed new layout
- Subject: THE GENERATED SPACE (606-614: "g2_pres_gen.c, extended"); rows `pctx-bound-member-only` (623), `pctx-floor-lo`
  ("a member re-entry", 632), `pctx-wrong-entry` ("a set pick on a later member", 636), `pctx-pick-leak` (641),
  `pctx-loop-under-deny` (651); the PC2 identity gate's cause "the generic row by `no-precheck-assign-byte`" (602); THE
  EXPECTED CHOICE's member arm (588, 592).
- Code: g2_pres_gen.c lays out an ASSIGN site ONLY on the run part: `if (tested) { preds[np].fn_ref = 1; if (g->assign)
  keepi = (int)np; ...}` (:895-899) and `s.handoff = keepi >= 0 ? MF_H_ASSIGN : MF_H_ON_MISS; s.ret_pred = keepi ...`
  (:986-987). A declined/untested run is laid out members-only and ON_MISS (:916-948). Every site states a run as its
  LAST pspans entry (header :10-13). So `ret_pred` never names a byte part, `byte_landmark` never holds, and
  `precheck_assign_byte` (the member landmark's ONLY row, P3) is never chosen by this family today.
- Consequence: the member render's `kit_ctx_chain` call site, its bound, its re-entry use and the member loop-vs-memchr
  identity are reached by NO generated site until the generator gains a new layout (ASSIGN, `ret_pred` 0 on the head's
  byte part, the run absent or untested; pcrec's `if (handoff && !nrun)`). The design does not name that layout, nor a
  reach counter/floor for it (K35, [MECH-REACH]), nor that today's site stream is hash-pinned byte-identical
  (run_g2_pres.sh :193-195), which the new layout must not disturb.
- Expected: the GENERATED SPACE names "member-landmark ASSIGN sites (no tested run)" as a new layout with its own reach
  counter and floor, and each member row names it as its witness's site class.
- Severity: design (half of the rows have no reachable witness in the family named as their detector). Effort: S text.
  Blast radius: 5 sabotage rows + the member arm of Q and R.

### CHECKS-4 — CONFIRMED (by code) — THE EXPECTED CHOICE's inputs omit `on_miss_leaves` (and the precheck rows' other contract cells); G2's own GENERIC pass would be mis-predicted PC1
- Subject: lines 587-592 ("render admitted at the scalar layer (ASSIGN handoff, `precheck-assign-byte` not denied for a
  member landmark)"); the PC2 identity gate's cause list (601-602).
- Code: every precheck row's common `serves` holds `[FLD_on_miss_leaves] = CM(YES)` and `[FLD_denies] = CM(NONE) |
  CM(RUN_OVERLAP)` (memfn/src/precheck.c :442, :444). G2's presence family runs a whole GENERIC pass with
  `on_miss_leaves` 0 where "no pre-check row admits the site, so the generic row renders it" (g2_pres_gen.c :1019-1028;
  run_g2_pres.sh :38, FLOOR_GENERIC=318). On that pass P3 fails at every landmark (PC2), but the stated derivation
  (ASSIGN + not denied) says PC1 for every run landmark: a false red, or a driver that "fixes" it by reading the kit's
  form id (`mf_defined`'s form_id, a kit reply — the shared-source control Q removed).
- Expected: the derivation names the STATED facts that decide the render row (handoff, `on_miss_leaves`, the deny set,
  and the gate cells the precheck rows decline on), and the identity gate lists "generic by `on_miss_leaves` 0" beside
  "generic by `no-precheck-assign-byte`" as a PC2 cause (it is the family's existing generic population, 318+ sites).
- Severity: design (control independence). Effort: XS. Blast radius: Q, R, `pctx-deny-ignored`/`never-pc1` on the generic pass.

### CHECKS-5 — CONFIRMED (by code) — enumerating check (d) cannot go red on its own omission either; the design says only (c) is silent
- Subject: line 567 ("A missed one goes red there (or, for (c), silently)") and (d) at 577-578.
- Code: the exit REACH walk is a HAND-ENUMERATED list of four tables, memfn/src/gate.c `reach_print` :909-912
  (`kit_arm_contract`, `rc_row_contract`, `fn_row_contract`, `fd_row_contract`); rows_check.py check A compares only
  those REACH lines with rows.tsv. Tables walked by `kit_walk` outside that list already exist (window_stop.c:244
  `wf_atable`, window_frame.c:179, window_margin.c:86, window_span.c:191), so a new `pc` table that is neither added to
  `reach_print` nor to rows.tsv passes rows_check silently (its `chosen` counts land in a slot nobody prints; only slot
  overflow reaches REACH_DROPPED).
- Expected: (d) is listed with (c) as silent and carried as an LC-1b brief rule, or the design adds the self-check (e.g.
  `pc`'s rows asserted by a G2/C5 fixture grep of `MFTRACE REACH table=pc`).
- Severity: maintenance. Effort: XS. Blast radius: rows.tsv/row_floors.tsv for PC1/PC2.

### CHECKS-6 — CONFIRMED (records) — G2 goal (r251 U) covers only the eight K3 member-landmark patterns; six other C-b1-STATED patterns, including both RUN-site ones, are neither measured nor excluded
- Subject: lines 197-206.
- Record: flipcen_report.md (at 6c2473822) "Patterns:" (:86-89) — C-b1's 14 patterns are the five K>0 handoffs
  (`(?<=ab)c?d`, `b?(?<=ab)c`, `(?<=qz)x?a:`, `(?<=ab)\d{4,8}c`, `(?<=ab)d|xd`), the eight K3 representatives, the control
  `(?<=foo)(?i)bar`, and two NOT stated (`(?<!xc)x(?!ab)...`, `(?<=ab)c+`). Per-pattern B/A (:99-103) gives ratios for all
  twelve stated ones; `(?<=qz)x?a:` and `(?<=ab)\d{4,8}c` are the RUN-site cells (x0.78-1.005, x0.89-1.004), and the
  control x0.79-1.017.
- The goal reads "on each (b)1 cell of a pattern whose LC census C-b1 STATED (its eight K3 representatives ...)": the
  parenthesis names 8 of 12. The EXCLUDED list names `(?<=ab)c+` (correct), `(?<=ab)(?<=b)c` (not one of C-b1's 14) and
  flipspike, but not the five K>0 handoffs nor the control. So the RUN landmark render (half of LC-1b, the P4 rung rule
  included: the control is the design's own vrun example, 252-260) has NO goal reading at all.
- Expected: either the goal covers all 12 stated patterns (with their own census ratios), or the six are excluded with
  reasons (e.g. the control: PC2 by P4 at `-fmemfn-simd`).
- Severity: doc/design. Effort: XS. Blast radius: G2's goal; the run render's evidence.

### CHECKS-7 — SUSPECTED — the kit card's `dins_hit` conflates the check's cost with the per-call cost PC1 saves; its driver loop is unstated
- Subject: lines 515, 519-527.
- Under PC2 every landmark hit is RETURNED to the card's caller (one call per hit in any find-all loop); under PC1 the
  rejected hits are consumed INSIDE one call. `(PC1 - PC2) instructions / landmark hits` therefore subtracts the
  call/return and loop overhead of every rejected hit from the check's cost, so `breakeven = dins_hit / reject_rate` reads
  low at low hold rates (it can go negative at 0 % hold) even though the card claims "a synthetic site has no consumer".
- What would confirm: the card's driver spec (one call per accepted candidate from c + 1, or one call per lo) and a
  PC1/PC2 count at hold 0 % on `(?<=abc)z`-shaped sites; a negative or near-zero `dins_hit` confirms.
- Expected: the card names its driver loop and counts the harness's per-call instructions separately (or uses a
  "PC2 + reference-loop rejection" arm so both arms make the same calls).
- Severity: doc (information-only card, no verdict). Effort: XS. Blast radius: the card's break-even table shown to the owner at V2.

## PROBED-AND-HELD

Plant classification (my splice modes, checks/tools/splice.py: ok, nobound, off1, floorlo, short, skipinner, never,
origin:K; drill = kit/splice drill, both guard pages, vs libpcre2; kexact = kit-level direct FUNC call, exact vs one-sided):
- `pctx-no-bound`, `pctx-bound-*-only`: RED (layout L faults; r251's nobound splice 19 crashes on M1, e.g. "xz"); witness
  c < w reaches. Member arm subject to CHECKS-3.
- `pctx-off-by-one`: RED at the stated witness (M1off1: 4 diffs / 506 runs, e.g. "abcz" START 0 -> end vs 3 4).
- `pctx-chain-short`, `pctx-skip-inner`: GREEN-ON-WITNESS under a one-sided check, RED exact (CHECKS-1 numbers).
- `pctx-origin-scan`: RED both ways on its witness (scan at run offset 2, `(?<=ab)xyzq`; drill 3 diffs / 516, e.g.
  "abxyzq"; kexact 12,306).
- `pctx-floor-lo`, `pctx-floor-run`, `pctx-rest-leak`, `pctx-deny-ignored`: over-rejecting plants, RED even one-sided
  (r251's floorlo splice: 3 diffs, min "abcz" START 3); floor-run's witness (omin < 0) is producible (the generator
  draws omin of either sign, W-L1/W-K1 omin -3).
- `pctx-never-pc1`, `pctx-trace-lies` (untraced half): RED only exact (CHECKS-1: the unspliced text 462,496 exact, 0 one-sided).
- `pctx-loop-under-deny`: NOT EXPRESSIBLE as an answer change (a true chain = same answer); the byte-identity gate reds it by
  construction, on member sites (CHECKS-3).
- `pctx-pick-leak`: NOT EXPRESSIBLE in emitted C (kit-internal); detection is STRONGER than stated: `pres_layout_check`'s
  two `span_byte` reads go through the same accessor (line 129-132), so a widened head whose outermost context byte !=
  its own byte is REFUSED at define (G2 fails on `mf_define`), independent of whether P3's pick moves.
- `pctx-run-view`: NOT EXPRESSIBLE in emitted C; the firewall control sees `mf_class.run`'s scan/extent shift by w (the
  only frame difference with w = 0), so it reds on any widened run.
- `pctx-rung-checked`: NOT EXPRESSIBLE (define-time state); the `kit_fail` assertion plus per-level answer identity reach it.
- `pctx-wrong-entry`: expressible only with two entries carrying distinct contexts; at run landmarks reachable today
  (members precede the run), at member landmarks CHECKS-3.
Enumerating checks: (a) memfn_arm.py exists and its key-set equality reds a missing MEMFN_CLASS pair (memfn_arm.py :16-32);
(b) cloud_population.sh is a `make test` section that reds an axes job in no shard (:1-8); (c) silent as the design says.
Firewall control (442-445): a differential (kit with vs without a statement) — independent of the context decision; held.
G2 goal ratios: x0.43-0.52 dense/LIT and x0.82-0.83 rare match flipcen :99 for the K3 set; for K3 patterns (no gap alignment) B1 = B2.
Counts: drill 7 plant builds x ~500 runs = 3,534 runs (+ 2 bases); kexact 5 builds x 2,496,457 calls.
Witness range: w 2-3; subject length 0-40 (drill), 0-23 (kexact). Compiles used: 22 of 150 (3 pcrec + 19 gcc).

## End
CRITIC COMPLETE
