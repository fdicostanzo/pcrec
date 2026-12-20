# Review r258 — flipcand-unit4 (CODE): [FLIP-LOSSES] unit 4, option (b)1

DRAFT by the coordinator, 2026-12-20. Dispositions are PROPOSED; the manager rules.

## Subject
- Branch `lane/unit4`, SUBJECT 4270f6a56 (4270f6a562d6327f66c5ccfcf44215c18f3c3600); BASE 96f8bdae3 (the lane's parent on
  main, = merge-base). Main and origin/main at the freeze and at hand-back: b096a5b8d (no drift; decisions.md, plan.md,
  the design and `src/` unchanged on main during the round).
- What it is: two new E2 facts in `src/facts/landctx.c` (`lookbehind_descs`, `landmark_ctx`); `req_pres_spans`
  (emit_dfa.c) states each PRE presence entry's landmark context to the kit, which renders an early-reject filter
  (kit R-55 LC-0/1a/1b, already on main); abi 116 -> 117; internal lever `--harness=no-landmark-ctx` (XAXIS 20);
  sabotage rows S4699-S4714, S3048 re-anchored, S693 re-aimed; the H6 timing instrument
  `docs/dev/lanes/unit4_evidence/timing.py`.
- Design of record: flipcand_design.md rev 2.4 (unchanged by the subject); kit side landctx_design.md rev 3.1.
- FREEZE NOTE: the manager's rulings to the lane (`unit4_rulings.md`) were denied to the round; findings that rest on
  "the design text says X" may already be settled by a ruling there (F2, F3 in particular).

## Coordinator setup results (inputs every lens used)
- DUAL IDENTITY SWEEP, 6,250 corpus patterns x {byte, utf8} x {default engine, `--engine=vm`} = 25,000 cells (rx.c + rx.h +
  stderr + rc; abi digits normalized on abi-naming lines only): SUBJECT `--memfn=no-pres-ctx` == BASE default 25,000/25,000;
  SUBJECT `--harness=no-landmark-ctx` == BASE default 25,000/25,000; no rc move. Movers (SUBJECT default vs BASE):
  byte/auto 161, byte/vm 7, utf8/auto 188, utf8/vm 3 — equal to the subject's abi_changelog figures. The harness lens
  extended arm-A identity to `-fmemfn-simd` on the 21 representatives (42/42).
- FACTS SWEEP (`--emit-facts=byte,utf8`, the two new rows filtered): BASE == SUBJECT 6,250/6,250; SUBJECT == SUBJECT
  under `--harness=no-landmark-ctx` 6,250/6,250 — the unit-4 GATE's facts clause holds.
- `tests/ci/cloud_population.sh` rc 0; `scripts/m6read_check_sab_anchors.py` rc 0; 18 plants built (every declared edit,
  exact SAB_COUNT), all rc 0; trace builds base/subject.
- Answer driver: find-all with two-sided PROT_NONE guard pages vs libpcre2 find-all; positive control plant:S4699 DIFF,
  SUBJECT AGREE.

## Lenses as run
| lens | model | question | why chosen |
|---|---|---|---|
| soundlb | opus | do lookbehind-derived contexts ever over-check (find-all vs libpcre2)? + the placement walk vs H1, per AST kind | reject-only filter: an over-check loses matches; placement is the new derivation |
| soundpc | opus | do consumed-piece contexts over-check? + the derivation's cost bound (owner's o(n^2) item), measured | the other half of LC; forks over user-sized alternations |
| emit | opus | emitted vs replaced on the movers + the spec hunks (contract) + abi/D207 and the rulings; the two standing questions | emitted C, an abi step the design said was not planned, caller-facing spec |
| checks | opus | per sabotage row: detector reds, witness reaches, row is the design's; fixtures from the TEXT; re-pins | 18 rows moved (> 5: opus), "ids at the go" mapping |
| harness | opus | timing.py: is the timed thing the gated/keyed/recorded thing; verdict code vs the frozen rule | a measurement harness decides the unit's landing |
No separate house-rules lens (5-critic cap); its one item surfaced under EMIT-4(e).

## Which lens caught what
- The `lc_push` overflow (F1, the round's one answer defect): soundpc, emit and checks, independently, three witnesses.
- Unplaced nested / width-0-repeat lookbehinds (F2): soundlb, emit.
- Sabotage-row reach/naming (F4-F9): checks. Listing/registry contract (F10): emit. Docs (F11): emit.
- Compile memory (F12): soundpc. Timing instrument (F13-F21): harness.

## Findings (consolidated) with PROPOSED dispositions

### F1 — ANSWER: `lc_push` overflow drops the NEAREST pending item, so farther material is placed too near the entry (over-check, lost matches) [SOUNDPC-1, EMIT-2, CHECKS-5] — FIX-NOW
- src/facts/landctx.c:527-535: at `nst == LC_STACK` (48) it overwrites `st[0]` (the farthest item) with LI_STOP and DROPS
  the item being pushed, which is the next one popped (A_CAT pushes `r` last, :735-736; path edges :687-700). Later
  pops place farther bytes at the current distance, marked EXACT. The comment and tests/registry/limits_check.sh's
  allowlist text ("on overflow the material beyond is left unread ... the same sound omission") state the opposite.
- VERIFIED (coordinator, inline): checks' 49-level witness (`checks/stk/WITNESS_pattern_n49.txt` on `checks/stk/x49`):
  libpcre2 `2 52`, SUBJECT `END 0` on both guard sides; BASE, SUBJECT `--harness=no-landmark-ctx` and `--engine=vm` AGREE.
  soundpc's witness (`soundpc/tmp/deep9.pat`, the `zz...QXZJKqxzjk` line): libpcre2 `0 62`, SUBJECT no match on the
  default engine AND `--engine=vm`; BASE AGREE. emit's 55-level `(a(b(...)))Z` states `90=8:[79]!..[86]!` (true
  `VWXY0123`), and loses its match under the public `-fno-req-run`. 47-48 levels correct; wrong from 48-49.
- Not reachable from the corpus (the dual sweep is identity-only); machine-generated nesting reaches it.
- Fix shape (all three lenses agree): on overflow END THE LINE where it stands (no further pops; the map ends at the
  current distance), never drop the pushed item; correct the comment and the limits_check allowlist text; add the
  49-level witness as a landctx_answers row (libpcre2 expectation) and a fixture; a sabotage row that restores the
  drop must red it. Defect class: a "sound truncation" that drops at the wrong end of an ordered container; sibling
  sites: `lc_push` is the only stack (9 call sites, left and right lines both); the LI_COPIES clamp (:722-724) pushes
  STOP first and is right.

### F2 — LC does not place a lookbehind nested in a positive lookaround body, nor one under an `rmin >= 1` width-0 repeat, contrary to design H1; the fact lists them PLACED [SOUNDLB-1, EMIT-1] — FIX-NOW (doc, by ruling) + PLAN (placement)
- Design rev 2.4 H1 (flipcand_design.md, THE PLACEMENT RULE / THE ALIGNMENTS): "Positive-in-positive nesting places
  normally (`(?<=(?<=a)b)cd`: LC (-1 {b}, -2 {a}), held in r248)"; a width-0 body under `rmin >= 1` "as `(?:(?<=ab))+cd`
  ... placed"; a lookbehind NESTED in a POSITIVE lookaround's body "goes at its own cursor". Units 4.2 names only the GAP
  bucket as (b)1's omission. landctx.c:22-28 instead declares three more "(b)1 limits".
- VERIFIED: `(?=(?<=ab)c)cd` -> descs `L1@=2:[97][98]!`, LC `100=1:[99]!;99=empty;run=empty`; `(?<=(?<=a)b)cd` -> LC
  `100=2:[98][99]!;99=1:[98];run=1:[98]` (no -2 {a}); `(?:(?<=ab))+cd` -> `99=empty`.
- Sound (under-check), answers unaffected (soundlb: 12/12 AGREE); a weaker filter than the design promises, the listed
  placement is a value no reader honours, the fixtures pin only `lookbehind_descs` for these shapes, and
  facts_listing.md ¶8e does not tell a reader a short context can be an omission.
- Proposed: the manager rules (it may already be in the denied rulings file). Absent a ruling: FIX-NOW the record
  (design amendment naming these as staged (b)1 omissions, ¶8e clause, the header consistent with the fact, landmark_ctx
  fixtures pinning today's values for the design's three witnesses) and a PLAN row to place them, triggered by H6's
  timing showing a nested-lookbehind cell UNDECIDED/LOSE or a bench cell of that shape.

### F3 — A fixture value is the BUILT value, not the design text's: `(?<=(?<=a)b)c` pins `L1@=1:[98]` (no `!`) [CHECKS-3] — FIX-NOW (ruling, then one cell)
- tests/lookaround/landctx_fixtures.tsv:29, flagged "DISAGREES" in the file; Units 4.1 states `L1@=1:[98]!;L2@=1:[97]!`
  and allows a built-value fix only after a ruling. The exactness rule is also inconsistent across equivalent shapes
  (`(?<=\ba)c` loses `!`; `(?<=(?:\b){0,2}a)c` keeps it). No answer or byte effect today (the kit never renders `exact`:
  soundpc read ofsskip.c/compose.c; S4703 moves 0/26 blocks). Proposed: the manager rules text vs build; the fixture
  carries the ruling's value; the `zero`-vs-`unit` exactness split is documented or unified.

### F4 — S4700, S4701, S4707 plant the FACT only; LC never reads what they move, so their SAB_DESC consequence cannot happen; the design's LC-side rows (lc-pos-in-negative, lc-optional-lookbehind-placed, lc-branch-path-ignored) are unplanted [CHECKS-1] — FIX-NOW
- VERIFIED: plant:S4700 on `(?!(?<=ab))cd` moves `lookbehind_descs` (`L1@=2:[97][98]!` vs `unplaced:under-negative`),
  `landmark_ctx` identical. checks: 0/26 answer blocks move under S4700/S4701/S4707. Cause: LC reads only `place` and the
  node (landctx.c:658-663, `path` never read) and never descends a lookaround body (:465, :756-757).
- Fix: re-describe the three as the fact-listing rows they are (lbdesc-placement-dropped's halves); either add LC-side
  plants (e.g. `lc_pwalk` descends A_LOOK; LI_COPIES places `lo..hi` as `hi` copies) on the landctx_answers rows that
  bind them, or record in the design that these LC classes are structural with the .rxt witnesses as their binding.
  Interacts with F2: if F2 places nested lookbehinds, `under-negative` gains a reader and the plant becomes live.

### F5 — S4709 reds only on a label: the K < 0 refusal is shadowed by THE EMPTY CLAUSE [CHECKS-2] — FIX-NOW
- VERIFIED: `(?<=foo)bar --engine=vm`: SUBJECT `run=not:k-neg`, plant `run=empty`, every member identical. The plant
  states no context, so no answer/kit/MFPRES consequence. Fix: describe the row as a listing-reason row, or plant the
  hazard where it bites; note in the design that (i) is belt-and-braces behind the EMPTY clause.

### F6 — Five design answer witnesses are in no corpus file; `lc-wall-read-through` is unbound at fact level [CHECKS-4] — FIX-NOW
- VERIFIED absent from the corpus: `(?<=ab)x*dq`, `(ab)(?i:\1)dq`, `(?<=ab)d|(?<!x)yd`, `(?=[ab])bd|q(?=[ab])bd`,
  `(?<=ab{1,2})c` (the design: "Answer-red rows land their subject as a .rxt row if the corpus lacks one"). SUBJECT
  answers all five correctly. No landmark_ctx fixture holds a wall node (A_BREF/A_VAR/A_CALL/A_KRESET/A_GSTART/A_EOL).
  Fix: five p2gen blocks in landctx_answers.gen.py + one wall fixture (`(ab)(?i:\1)dq`).

### F7 — S3048's SAB_REACH greps a fact stamp the planted writer never touches: it prints on BASE, SUBJECT and the plant [CHECKS-6; coordinator setup] — FIX-NOW (one line)
- VERIFIED at setup (REACH prints on plant:S3048 and on SUBJECT). Pre-existing, carried by the re-anchor. The plant does
  reach the site (the pair block goes) and reqcube's check reds, so the row is DETECTED; the REACH line is not evidence.
  Fix: REACH on an emitted byte the planted statement produces (the vm witness's pair `memchr(subject + ha, 74`).
  The sibling context writer is planted by S4713 (reds 3/26 blocks).

### F8 — S4710 is not the design's `lc-core-off` [CHECKS-7] — FIX-NOW (rename/record)
- S4710 plants "statement dropped" (seen by run_deleg_sites check 7 only); the design's row (a context stated outside
  the CORE, REACH-only counting witness `(?<=abc)z` on "bcz") names the need/floor site, which has no row (its
  over-check direction is bound by the .rxt EDGES block). Fix: rename S4710 (`lc-statement-dropped`) and either land
  the design's row or record what the name now means.

### F9 — Floor slack and provenance [CHECKS-8] — FIX-NOW (XS)
- run_landctx_fixtures.sh floors `lookbehind_descs:20` against 28 rows (8 could vanish green; landmark_ctx's 16 is exact).
- d3_census.tsv / d3_floor.tsv provenance changed from a build id to prose: name the build. (The re-pin only adds members.)

### F10 — `--list-axes`: x20 hangs on `req-admit`'s FALLBACK row `emitted`, against registry.md §6¶2's column contract; no spec hunk (D80) [EMIT-3] — FIX-NOW
- VERIFIED: `build/pcrec --list-axes` prints `req-admit 6 emitted ... PCREC_XKEY(LANDMARK_CTX) x20 ... --harness=no-landmark-ctx`.
  §6¶2: `deny_macro` is the bit that removes the candidate; its carve-out names only the two fact denials that empty a
  row's population; `cli_flag` is empty for a fallback. x20 removes no population (the first `fact_xdeny` user that
  does not). Proposed: (a) extend §6¶2's carve-out with a STATEMENT-deny kind (smaller), or (b) give statement levers
  their own home in the dump; the manager picks.

### F11 — Doc cluster [EMIT-4] — FIX-NOW (XS each) except (e)'s second half (NOTED)
- (a) abi_changelog 117 entry: the run comment moves only under `-fcomments` (the 54-mover default sample moved no
  comment byte); "PC1: a memchr loop" describes the member form only. Abi step itself: AGREES with D207/D76 (scaffolding
  moves under `-fcomments`); site list complete (D94 grep).
- (b) flipcand_design.md Units 4.2 still says "an abi step ... None planned (H10)"; point it at landctx_design.md's
  ownership of the step.
- (c) tuning.md section 2.58 (new on lane/unit4)¶1 "THE eight offsets" -> up to eight, contiguous from -1; ¶2 add "its `abi` digits aside".
- (d) facts_listing.md ¶8e: one clause that a stated context may be shorter than the true one (sound under-statement).
- (e) memfn_sites.h:162-168: the new comment+declaration splits `pcrec_memfn_term_set`'s comment from its prototype
  (FIX-NOW). `pcrec_memfn_term_bits` is a second SET-term constructor differing only in input spelling (NOTED: one
  caller each; fold when a third appears).

### F12 — SIZE: every member entry allocates a fixed 16x16 LcMap array (zero-filled) [SOUNDPC-2] — PLAN (or ride F1's change)
- VERIFIED: the 224-byte literal `\x20..\xff`: BASE 43,888 KB max RSS, SUBJECT 62,816 KB (+43%); time 0.08 -> 0.09 s.
  Fix: size `maps` by what an entry produces, or one scratch array reused across entries. Proposed PLAN with the
  trigger "a compile-memory budget reading or a bench compile cell"; cheap enough to ride F1's landctx.c change if the
  manager prefers.

### F13-F21 — the H6 timing instrument (timing.py) [HARNESS-1..9] — FIX-NOW before the queued `main-unit4-timing` job runs (not before 2026-12-21 01:00), except F19 (part NOTED)
- F13 [HARNESS-1] No COMPARISON VERDICT (V1-V4) is computed and V1 INVALID (B's emit diff outside the axis) is never
  checked; the reader combines regime lines by hand. VERIFIED (no V1-V4/INVALID/OWNER/STOP in the file). Fix: a V-line
  from the recorded rows + a per-mover V1 pre-check (every hunk is the PRE-site context clause).
- F14 [HARNESS-2] `regime_verdict([])` is NEUTRAL (VERIFIED, timing.py:77-81); PERF-FAIL/BUILD-FAIL cells drop out of
  their regime; an all-fail run ends `TIMING DONE` all-NEUTRAL = V4 STOP by the design's table. Fix: INCOMPLETE outranks
  every verdict, nonzero exit; `--dry-run` probes one perf + one compile.
- F15 [HARNESS-3] The representative set is not the design's: the spike's K3 representatives are absent; `lkb-pos`
  runs on lookflip throughput subjects containing no `item done`; representative cells get no regimes and pool into one
  line per layer. Fix: add the six K3 representatives, run lkb-pos on its syntax subjects, regime the rep cells.
- F16 [HARNESS-4] The answer check is arm A vs arm B only, does not gate the verdict, and is vacuous where the generated
  subjects hold no match (`(?<=item )done` 0 matches in all 8 regime cells). Fix: ANSWER-DIFF -> INVALID.
- F17 [HARNESS-5] A worker exception surfaces only after every queued key runs, then kills the run with no rep phase or
  verdict; a None in the rep re-run reaches `sorted()`. Fix: per-key ERROR rows; guard the re-run.
- F18 [HARNESS-6] Rule 1's first round is not reported (overwritten by the re-run); representative instructions:u is
  discarded; "every ratio above 1.000 is listed" is only counted. Fix: XS each.
- F19 [HARNESS-7, SUSPECTED] perf wraps the whole driver process (loading, fread, printf): a constant that pulls every
  B/A toward 1.000 against the x1.044 floor (consistent with the census, which used the same driver); representative
  order A1x5, A2x5, Bx5 exposes B to drift. Proposed: interleave A, A', B per round (FIX-NOW XS); record one empty-subject
  baseline cell per arm so the constant is visible (FIX-NOW XS); whether the constant changes any verdict: NOTED.
- F20 [HARNESS-8] No per-arm provenance (flags, artifact hash, reps) in pop.tsv/rep.tsv; the verdict reads the recorded
  verdict column, never recomputes it. Fix: sha256(rx.c) per arm, assert arm A equals a `--harness=no-landmark-ctx`
  compile, recompute verdicts from the numbers.
- F21 [HARNESS-9] "6 workers each pinned to its own core": the core is fixed per SUBMISSION (`1 + i % 6`), so two perf'd
  processes can share a core (instructions:u unaffected: doc mismatch). Fix: pin per thread or fix the docstring.

### NOTED (no action proposed)
- soundpc (b): fork loops keep issuing `lc_fork` (a 1.45 KB LcLine copy) after `over` until the branch list ends; the
  lookbehind lookup is a linear search (O(L^2) for L lookbehinds). Measured: no delta vs BASE at n, 2n, 4n on five
  families; the pre-existing superlinear families ((i) nested alternations, (v) long literal) are equal in BASE.
- emit standing questions: SIBLING — landctx.c's `lc_pwalk` width interval is a sibling of `pcrec_cwmax`, `pcrec_lbw_lo/_hi`
  and `pcrec_width_walk`; register row 57 should also name it (trigger: a second width-interval reader or a width bug
  fixed in one of them). GENERAL FORM — a per-position two-sided necessary neighbourhood; readers it would unlock: member
  ranking by context rarity (trigger: a bench loss on a common chosen member), vrun's second filter position (SIMD,
  D210-last), E's seed set (unit 6), [CTX-FACTS-NEG]. The left-only `member[256]` + `run` shape admits ranking and the
  negative complement, not a right side.

## PROBED-AND-HELD (summary; full lists in review/<lens>.md)
- soundlb: 192 lookbehind-shape patterns x {byte, utf8} x {default, vm} = 768 find-all cells, 744 AGREE, 24 clean
  refusals, 0 DIFF; filter actually rendered on 101 patterns; restart-offset 21 cells and subject-start 50 cells AGREE;
  every switch over the 17 AST kinds in landctx.c is exhaustive with no `default:`; the walk reads the lowered E2 tree.
- soundpc: random-grammar and sampler fuzz (byte 470 + utf8 260 patterns, subjects sampled from the patterns) 0 DIFF;
  instance-vs-node, merged positions, walls, calls/DEFINE/backrefs, run cut at WSTMT_POS (keeps the nearest) all AGREE;
  the kit never renders `exact`, so an exact mark cannot move an answer today.
- emit: 54 movers classified line by line (only abi digits and the context check move; no comment at default flags);
  guard-page find-all on movers and 46 hand edge cases AGREE; object size -336..+424 bytes; every spec worked example
  reproduces; abi step and D94 site list complete; D195, D212 add. 3, D149, D77 agree.
- checks: SUBJECT 44/44 fixtures, 26/26 answer blocks AGREE; 11/26 blocks red under at least one plant; every Units 4.1
  fixture present (one value differs, F3); r250 F7 owed arms present; landctx_answers.rxt is libpcre2-derived (p2gen);
  c10_presence 13/13 reproduce; re-pins only add members; memfn_arm.py witnesses move under the deny.
- harness: arm A == BASE on the representatives incl. `-fmemfn-simd` (42/42); the cell statistic and rules 1-4 match the
  frozen text on 13 constructed cells incl. drill (G) and the exact-floor edge; regime set and D210 handling as frozen.

## By-id completeness
SOUNDLB-1 -> F2. SOUNDPC-1 -> F1; SOUNDPC-2 -> F12. EMIT-1 -> F2; EMIT-2 -> F1; EMIT-3 -> F10; EMIT-4 -> F11.
CHECKS-1 -> F4; CHECKS-2 -> F5; CHECKS-3 -> F3; CHECKS-4 -> F6; CHECKS-5 -> F1; CHECKS-6 -> F7; CHECKS-7 -> F8;
CHECKS-8 -> F9. HARNESS-1..9 -> F13..F21. Verification: all inline by the coordinator (each CONFIRMED item was a quote
or a one-call repro; calls in .coord/process.md); no verifier agent.

## Lessons for the guide (proposed)
1. A new walk with a BOUNDED WORK STACK or queue: one soundness lens drills its OVERFLOW at cap-1, cap, cap+1 with an
   answer witness whose material NEAREST the entry differs from the farthest (r258 F1: three lenses found it unprompted;
   no brief named it, so it was luck).
2. When a subject's code declares its own "limits"/omissions (a header list), COMMON's staged-facts section diffs them
   against the design's staged list at setup, and hands each extra one to ONE lens (r258 F2: two lenses found the same
   three extra omissions).
3. A design whose sabotage rows are "planted on LC's derivation" vs "on the fact": the by-row table at setup records,
   per delivered row, WHICH layer the plant edits; a fact-layer plant named for a derivation-layer class is a finding
   at setup, not a critic's discovery (r258 F4).
4. A timing instrument queued to decide a landing is reviewed BEFORE its queue slot: the launcher holds the job until
   the FIX-NOW items land (r258 F13-F21; the job is not-before 01:00).

## Manager's rulings (2026-12-20, main session 162)

- F1 FIX-NOW as proposed (defect class: a bounded ordered work stack whose overflow drops at the wrong end; `lc_push` is the only such stack in landctx.c; fix shape: on overflow end the line where it stands, never drop the pushed item; correct the comment and the limits_check allowlist text; 49-level witness as a landctx_answers row + fixture; a sabotage row restoring the drop must go red).
- F2 FIX-NOW (record) + PLAN, as proposed. The manager's ruling (no owner ruling exists; the lane's rulings file was empty): the three extra omissions are STAGED (b)1 omissions, answer-safe (under-check); amend the design to say so, add the facts_listing ¶8e clause, make the header and the fact agree (the fact must not list them PLACED), pin today's values for the three design witnesses. PLAN row: place them, trigger = the H6 timing showing a nested-lookbehind cell UNDECIDED/LOSE, or a bench cell of that shape.
- F3: the BUILT value stands (no `!`: conservative, and nothing reads `exact` today); amend the design text to match; document the zero-vs-unit exactness split. Unifying it waits for the first reader of `exact` ([MATCH-KNOWN], parked). Manager's call: an answer-free choice.
- F4-F9, F11 (a)-(e first half) FIX-NOW as proposed. F11 (e) second half NOTED.
- F10 FIX-NOW, option (a): extend registry.md §6¶2's carve-out with a STATEMENT-deny kind (the smaller change), with the spec hunk.
- F12: rides F1's landctx.c change (one scratch array reused across entries, or sized by what an entry produces).
- F13-F21 FIX-NOW before any timing run, including F19's interleave and per-arm empty-subject baseline cell; whether the constant changes a verdict is NOTED. The queued main-unit4-timing and main-unit4-mech jobs were CANCELLED; the fix lane re-queues them (timing not before 01:00, outside 20:00-01:00).
- NOTED items accepted. Register row 57 ([DESC-NODE-FACT]): NOT built now (the lane's recommendation); the row stays OPEN and also names landctx.c's `lc_pwalk` width interval as a sibling (trigger: a second width-interval reader or a width bug fixed in one of them).
- Lessons 1-4: ACCEPTED into the pcrec-critic skill and docs/dev/guide/critics.md.
