# vlbbuild — [VLOOKBEHIND] stage 2 build (2026-12-01, lane vlbbuild, opus)

Backreferences inside a lookbehind, built as `docs/design/vlookbehind.md` rev 5.4
§6.2 specifies: units V1-V6 of §6.2.9, the §6.2.7 sabotage rows, the gates of §6.2.6
and the describe path (§6.2.4). Base 8ff7e28c9, branch `lane/vlbbuild`. The stage-1
report this file replaces is in git history (`git show c44649a69:docs/dev/lanes/vlbbuild_report.md`).

## STATE AT HANDOFF

- **Last R-n applied: R-4** (`vlbbuild_rulings.md`: R-1 the sabotage range S3693-S3712 and
  V7 is the manager's; R-2 merge and wire the vlbd27 cells; R-3 K167 for the held chain
  cells and the refused-ceiling condition; R-4 (by message, recorded here) the ceiling's slack
  stays 24: 655). Re-read at every checkpoint; nothing after R-4.
- **OWED: none** from this lane. Cloud runs dispatched as the last act (CLOUD RUNS
  below); their verdicts are the manager's to read.
- **V7 (the D27 stage-0 author): chartered by the manager.** Per R-1 the branch lands
  only after V7's cells are merged and green against it.
- **lb-budget: side A** as answered (no cap). The k = 20 doubling chain compiles and
  matches; k = 2000 and k = 2001 pass the lookbehind judgment and compile with the emit
  caps raised (gate 10 (a)), but **their matchers do NOT run at default settings** (R-2
  section, HELD: 3.7 MB of emitted C, refused by the default size cap, and gcc -O1 does not
  finish inside 300 s of CPU). k = 2001 is a stated pcrec-only accept (a stated pcrec-only accept, `budget` class
  in gate 3).
- **For the manager, the three things to read first:**
  1. **A FLAGGED MOVER (judged inside the predicted class, toward libpcre2):**
     `(?<=(?:a{0})*)x` and its three other spellings are now REFUSED (libpcre2 refuses
     them too, err 125). Stage 1 listed them in the zw divergent class (design line
     2092). Under the lexical rule (§0 G1 [vlb2 F5]: a maximum of 0 counts as 1) a
     `{0}` inside an unbounded repeat is the lexical-bound class, but the design does
     not name this cell. I moved it out of `zw` in `vlb_accept.py`. If the manager
     reads it as an unpredicted mover, the STOP RULE applies to it.
  2. **Design predictions that did not hold** (each still DETECTED, see CHECKS AND
     PLANTS): SV3, SV11 and SV8's second witness do not COMPILE under their plants
     (the judging walk's own checks still stop them; the red becomes an internal
     error at the same or a moved offset); SV18's first offset is @8, not @7; SV21's
     site was re-aimed (the reference arm tests the path before the mark).
  3. **The describe path costs more on call-heavy patterns** (GATES, "Describe
     path"): `--count-groups` now runs the front half of the driver, so a pattern
     whose call graph is expensive (K164) pays it. No full compile got slower.

## WHAT LANDED

Commits (oldest first):

| commit | unit | what |
|---|---|---|
| f6b360cfe | V1-V3 core | the group table (`PcrecGroupTab`, `pcrec_group_table`) and ONE loop `cg_loop` (Tarjan SCC, reverse topological; trivial components once; the followed column saturates a nontrivial one; opaque columns Gauss-Seidel to the first unchanged round); the width walk under a mode (`WMode` in mrl.c) with the clamped pair `pcrec_wclamp_add/_mul` and the lookbehind entries `pcrec_lbw_lo/hi/hs`; the DEFINE mark `u.rep.defonly`; the judging walk in mod_lookaround.c (explicit frame stack, CLEAN mark, path bits, rule table `lb_sentence`) |
| e8e458e13 | V2 check | tests/core/sat_arith_check.c CHECK 7: the clamped pair, 126 cells |
| 7c77248c4 | readers | comments that named the retired width machinery (internal.h, src/opt/CLAUDE.md, src/parse/NOTES.md, the inlookaround_self rule comment, patfacts inventory) |
| 60e2078b8 | V3 + V4 | the describe route through the driver's front half (`compile_driver(..., describe_ncap)`, `pcrec_count_groups(pattern, features, err)`); the spec hunks (pattern_language.md §2.4, §7.3¶6, §7.4¶5/¶5a/¶5c, §9¶2/¶2a; cli.md §2.13¶1; vars.md) including the side-A divergence sentence (err 135) |
| 0be688409 | V5 | corpus flips (gen_corpus.py: refused backreference cells to `lookbehind_variable.rxt`), gate 1 `vlb2_cells.py`, gate 3 re-pins, gate 8 facts cells, gate 10 (a) |
| a3b6907f2 | V5 | gate 7: 46 reject rows replace review r4 F1's five; coverage 290/128/0/156 |
| 910024411 | V5/V6 | sabotage rows S3693-S3712 (SV1-SV7, SV9-SV21), 15 rows re-anchored, S-U10 retired; fuzz.py's stage-2 known class retired (with its self-test, which held nothing else); lbsweep gains three backreference callees; the S171 witness cell in `tests/recursion/mrl.rxt`; cloud mech shard table regenerated |
| 982cdb366 | V6 | gate 10 (b): six report axes in tests/growth/run_growth.py |
| (this commit) | report | this file, the history index line |

**The width walks: touched, as the brief asked me to say.** V2 folded
`pcrec_cwmax_static` into the lookbehind entry `hs` (deleted), and V1 made the minw,
cwmax and table fixpoints ONE loop function (`cg_loop`); the cwmin fixpoint is retired.
The global entries (`pcrec_cwmax`, `pcrec_cwmin`, `pcrec_minw`) keep the plain pair and
read no table, so endwin.c and startanch.c do not move (gate 8's control cells).

**Choices the design left to the build:**
- **Order 2 (branch reset) is a stub.** `lb_sentence`'s order-2 row has no producer:
  every `(?|` is refused by module `branch-reset` today, so the predicate answers false
  and its cells (`latent` in gate 3) wait for that module (`pattern_language.md` §8.1).
  The sentence and the `LBW_BRESET` arm exist so the row is in the table.
- **No ceiling check under a repeat of maximum 0.** The judging walk checks the running
  sum against 65535 only outside a `{0}` (`JFrame.zero`); `hs` still counts the `{0}`
  as 1, so an unbounded body under `{0}` is refused, but a bounded body over 65535
  under `{0}` is accepted. That is the stated G4 divergence (`ceil0`, 3 cells;
  pattern_language.md §7.4¶5).
- **Composite items walk as ALT frames.** A `(?:...)`, an alternation and an atomic
  group met as an item push one ALT frame over their alternatives (one entry when not
  an alternation), so every nesting shape uses the same two frame kinds and the sums
  stay per branch.
- **select_engine is not a stop point for the describe route.** It raises
  user-facing refusals (the engine refusals and six in possessify), so stopping after
  it would make `--count-groups` refuse patterns the compile refuses for reasons that
  are not about groups. The route stops right after `pcrec_postresolve`; describe
  refusals equal compile refusals on 925 patterns (0 mismatches).
- **`--count-groups` now honours `--features` and ignores `-f` flags** (only features
  are handed over). A `-fno-possessify` comparison of describe cost is therefore
  meaningless; the numbers below are default flags.
- **Gate 10 (a) compiles only.** The k = 2000 chain's artifact gives up FRAMES (-3) on
  `x` from k ~ 1500 at the default VM budgets, exactly as its lookbehind-free twin
  `()(\1\1)...x` does: the pre-existing give-up class (pattern_language.md §9), not
  this gate's question. The section checks the compile (21,787 bytes, under 60 s) and
  `#define rx_VALID_LB 0`; gcc on the artifact takes ~59 s, so it is not built.
- **The libpcre2 -52 cell.** `((?<=(?2)))(a(?=(?1)))` compiles in both, so it is a
  gate-3 accept cell; libpcre2's MATCH answers -52 ("nested recursion at the same
  subject position") on some subjects, so it is not an answer cell.

**D189 addendum (draft, for the manager to file):**

> **Addendum (2026-12-01, [VLOOKBEHIND] stage 2, lane vlbbuild; design rev 5.4 §6.2):**
> a lookbehind may contain a backreference, and its length counts the referenced
> group's length at both ends (`pattern_language.md` §7.4¶5c); a call reads the same
> group table. The bound is lexical, libpcre2's: a maximum of 0 counts as 1 except on
> a DEFINE body. Refused, in this order: a reference by a duplicated name; a reference
> in a pattern that uses `(?|` (latent until module `branch-reset`); a length that
> depends on a group containing the lookbehind (K127's re-entry, now one walk for
> references and calls); then the stage-1 width table (unbounded, ceiling, 255 cap,
> and the capability sentence for a variable or consuming callout, read through a
> reference or a call too). lb-budget side A (owner): no cap on the walk, which is
> linear by the CLEAN mark; a pattern libpcre2 refuses as too complicated (err 135)
> may compile here, a stated divergence (§9). The width rule's sentence moved from
> "containing a backreference, a variable or a consuming callout" to "whose length
> depends on a variable or a consuming callout, directly or through a backreference or
> a call". Revisit-when: module `branch-reset` lands (order 2's producer), or an owner
> ruling on lb-budget side B.

## GATES

STOP-RULE status: no answer change on anything libpcre2 compiles (gates 1, 3, 8 and
lbsweep); one flagged mover, judged predicted (STATE item 1); no slowdown.

| gate (§6.2.6) | instrument | result |
|---|---|---|
| 1 cells | run_lookaround_diff.sh §8 (a), `vlb2_cells.py` | byte 129,408 / utf8 4,770 / utf8-invalid 261 cells over 195 patterns, all agree with libpcre2 10.46 (floors 128,113 / 4,722 / 258; population pin `byte=96 utf8=90 utf8-invalid=9 dropped=1`) |
| 2 identity | run_recursion_identity.sh, both pins at base 8ff7e28c9 | (B) whole-file 0 differing and (A) program region 0 differing on all four axes (default 4912 same, vm 4913, noprefilter 4912, nocaptures 4912); linkage 4914 same; positive control and elision PASS. The only FAILs are the 2 predicted acceptances `(a)(?<=\1)x` and `(a\|bc)(?<=\1)x` (refused by base, compiled here) on each of the four axes; newly refused 0. FILEPIN and ABASEPIN self-pinned to 8f1cdbe10 (last src commit; over 60e2078b8 only the A_WCLASS arm split, no emitted change) with a history clause; the landing re-pins to the merge |
| 3 accept set | `vlb_accept.py`, §6 | `total=472 both=255 divergent=31 pcre2only=4 bad=0`; `lb=255 ceil0=3 budget=1 pcre2bug=2 refuse=bound:61,callout:2,cap:6,ceiling:9,dup:9,reentry:33,resolve:6,s1:50`; every divergent and pcre2only cell is a stated class (§6.2.5 sweep: branch reset unbuilt, the pcre2bug DEFINE cells, G4 `ceil0`, the zw-ref cells, `${v}`, verbs, the G5/DC-3 offset classes, resolution @7 vs @8) |
| 7 refusals | tests/reject | GREEN, 290 / 128 / 0 / 156 (gated 115 -> 156, controls 127 -> 128) |
| 8 facts | §8 (b) | `(a\|bc)\1$` and `(a\|bc)(?<=\1)\1$` both `RX_END_WINDOW "none"` |
| 10 (a) | §8 (c) | k = 2000 compiles under 60 s, LB 0 |
| 10 (b) | `run_growth.py --doubling --doubling-only vlb2` | 24 points, 0 REPORT, 0 FAIL; every step x1.4-x2.0 except `manylbrev.G` x2.91 / x3.50 at 0.06 / 0.22 s (under the 0.25 s floor; the call graph's eligibility term, K164). Doubling chain 0.020 -> 0.147 s at 500 -> 4000; the bidirectional chain (the nontrivial component) 0.003 -> 0.018 s, linear under the saturation shortcut |
| lbsweep | `make test-recursion-lbsweep` | 1,406 patterns, 20,108 cells, all agree; pcrec_refuses 0, both_refuse 492, pcrec_only 0 |
| strict | `make strict` | clean |
| make test | boxqueue `5-vlbbuild-maketest` | GREEN at 2490c26d1: RUN-STAMP tree=2490c26d1 (clean) sections=87/87 duration=6114s; 0 `*** [...test-X] Error` lines; corpus 117,873 cases passed, 0 failed (the first run at 9a262f154 was red in six sections, triaged in the R-2 section) |

**Describe path (§6.2.4, gate 10 (c)); the cost the brief asked for.** `--count-groups`
used to stop after parse; it now runs to `pcrec_postresolve`, so it pays the call
graph.
- Short patterns: 925 patterns, 0.60 s on main, 0.68 s on the branch.
- `filler` (a T-target call chain, 30,000 items, a refusing lookbehind):
  T = 200 / 400 / 800 / 1600: main 0.14 / 0.14 / 0.13 / 0.14 s; branch 0.60 / 1.33 /
  3.19 / 7.99 s, up to 1.78 GB.
- `chain` (a T-target call chain): T = 250 / 500 / 1000 / 2000: main ~0.1 s; branch
  0.13 / 0.22 / 1.0 / 6.4 s, 402 MB at the top.
- perf: `pcrec_callgraph_build`'s Warshall/eligibility term (K164) dominates; the
  judging walk does not show.
- Full compile (no slowdown; the judging walk replaces stage 1's per-lookbehind
  K127 scan): filler_800 main 2.9 s, branch 2.2 s; filler_1600 main 10.8 s, branch
  6.6 s; chain_1000 main 145 s, branch 139 s.
- The bound the manager rules for gate 10 (c) is open; these are the figures.

## R-2: THE D27 CELLS (vlbd27, 640861c6e)

Merged alone (`git merge vlbd27`, clean, 263c0f0bf), wired by the default corpus walk beside the
sibling `d27/` files (answers ride test-corpus; README.md and tests/lookaround/CLAUDE.md say
so). No EXPECTED value was changed.

- **Harness:** `vlb2_match.rxt` + `vlb2_refuse.rxt`: 751 cases passed, 0 failed, after the
  hold below (the first run was 751 passed / 17 failed, all 17 in the five held blocks).
- **The author's own checker** (`vlb2_gen.py` against this build, in a scratch copy; it
  regenerated both `.rxt` files byte-identically): match 508 hold, 10 n/a-startpos, 17 not
  (the held five); perr 93 hold, 7 latent (`(?|`), 7 not (the DISPUTED shape/offset cells
  below, which `make test` cannot see: `perr` checks only that pcrec exits 1); the 8
  `--count-groups` rows all hold.
- **HELD, for the manager's ruling (not an answer change; a size limit):** the five chain
  blocks D(2000), D(2001), D(5000), S(2000), S(2001) (17 cases) moved verbatim to
  `tests/known_fail/vlb2_chain_emit_size.rxt` (the known-fail ratchet: still failing,
  expected). Stage 2's judgment accepts each one. The whole compile does not produce a usable matcher: at
  default settings pcrec refuses each with "pattern too large" (2.3 to 9.3 MB of
  emitted C against the 500,000-byte cap). With the caps raised, gcc -O1 does not finish
  inside 300 s of CPU (measured; D45 budget 10 s). The extract (§5 class 6, "`D(2000)`,
  `D(2001)` and `D(5000)` compile ... with correct answers") and the lb-budget answer
  ("k=2000 compiles and matches correctly") promise more than the pipeline delivers.
  Main refused all five too (the stage-1 backreference sentence), so no
  libpcre2-compiled pattern lost an answer. S(2000) and D(2000) are libpcre2-compiled patterns
  pcrec still refuses, now for size. **K167** (R-3; owning row [VLOOKBEHIND]), cited in the
  held file and in pattern_language.md §7.4¶5 and §9 (its divergence list) (the lookbehind check accepts; the
  default emit-size cap then refuses, shape 6).
- **R-2/R-3 make test triage** (the first full run at 9a262f154 was red in six sections):
  - test-cpset-structure (wclass census 5b): this lane's two judging-walk switches ran
    A_WCLASS in one arm with A_CLASS; each now has its own arm (8f1cdbe10, no emitted
    change; the identity self-pin moved there).
  - test-corpus: the old D27 `refusals.rxt` still held `(a)(?<=\1)x` and `(a|bc)(?<=\1)x`
    as `perr`. They are the predicted acceptances and now answer from libpcre2 10.46, via
    `gen_refusals.py` spliced block by block (stage 1's precedent, d27/README.md).
  - test-rxtsource and verify_rxt.py: the vlbd27 files used file-head `description`/`tag`
    and per-block `oracle` lines, which the corpus has never carried (verify_rxt.py reads
    bodies only; the keyword census reads them as collisions). Demoted to `# ` comments;
    no expectation changed. Census pins re-derived from this run.
  - test-rxtsource C1 (leg A != leg B): the 7 vlbd27 `pattern-esc "...\xc3\xa9..."` lines,
    the corpus's first `pattern-esc` with bytes >= 0x80. `run.sh --dump` and
    `verify_rxt.py --dump` project those bytes as latin-1 characters re-encoded in UTF-8
    (`Ã©`), while pcrec's `--list-source` gives the bytes (`é`). Raw UTF-8 `pattern` lines
    agree on all three legs. The 7 lines are rewritten as `pattern` with the same bytes
    (no expectation changed; harness and verifier green). **FINDING for the manager:** the
    two `--dump` projections mishandle a `pattern-esc` high byte. It is latent and
    pre-existing, and not fixed here.
  - test-startset (vmhat diff): the vlbd27 cell `(a{30000})(?<=\1\1)x` timed out (120 s)
    on every arm. The diff searches every subject at EVERY startpos, so a subject's cost is
    quadratic in its length, and the derived variants of the 60,001-byte own subject are
    120,001 bytes: about half an hour per arm. pcrec is not slow here: 121 searches over
    the 120,001-byte subject take 1.57 s against libpcre2's 21.96 s. Own subjects over
    4,096 bytes now run as written without the derived variants, counted in a REACH line
    (6 subjects). The one block then passes in 2.3 s.
  - test-rxtsource C3: the python verifier's population pins re-derived from this check
    (PASS 39494 -> 39631, SKIP 77483 -> 78166, pcre2-only 36297 -> 36973, no-python 3329 ->
    3337, perr-python-accepts 14 -> 13, verifiable 42837 -> 42981).
  - **A false GREEN, this lane's fault:** the two section re-run jobs (`5-vlbbuild-sections`,
    `5-vlbbuild-rxts`) wrote each section's rc to a scratch file, always exited 0, and
    declared `expect none`. The queue's verdict reads the job's exit and its own log, so
    both scored GREEN while sections were red. The verdicts above come from each section's
    own log (make's `*** [...test-X] Error` lines). The make test job below runs make as
    its last command, so its rc and output are the queue's.
  - test-lookaround: the §1 pin 117 -> 118 (`lookbehind_variable.rxt`'s `(a|bc)(?<=\1)x`
    answers since 0be688409; the extractor's diff against base is that one row).
  - test-startset: the mover manifests re-derived by census_s1.py on the lane build
    (corpus rows only, bench rows untouched): auto +136/-3, forced +166/-15. The added rows
    are the vlb2 cells and refusals.rxt's two rows, plus re-keyed rows; every removed row is
    an id move (same pattern and options, new line).
  - test-codegen (DD-13): the refused ceiling. Per R-3, against base 8ff7e28c9 (526 refused)
    the branch refuses 631. All 107 extra refusals are new corpus cells refused by design:
    unbounded 43, contains-it 20, duplicated name 11, branch-reset unbuilt 7, the cap or
    ceiling 13, variable or consuming callout 5, K167 size 5, and missing group 3. **0
    previously accepted patterns are refused**, and 2 base refusals now compile (the
    predicted acceptances). Ceiling 550 -> 655 (**R-4**, manager, 2026-12-02: 745 left 114 of slack where the old pin had 24 over base's 526; the script has no formula, so the pin is the measured 631 + 24).
- **DISPUTED (7 perr cells; shape/offset tags only, so `make test` is green on them):**
  - R077 `(${v})(?<=\1)x` and R079 `(${v})(?<=(?1))x`: the cells say @5, pcrec says @6. Extract
    §2: "A lookbehind is refused (at the lookbehind's own offset)". The lookbehind opens at
    6; 5 is the group's `)`.
  - R102 `(?<=a(?(DEFINE)(?<g>(?<=b+))))x(?&g)`: the cell says @0, pcrec says @20. Extract §5
    class 5: "pcrec refuses both (shape 7, unbounded, at the inner lookbehind's offset)". The
    inner lookbehind is at 20.
  - R097 `(?<=\1b+)(c(?<=\1))x`: the offset @11 agrees; the cell's shape is unbounded, and pcrec
    says contains-it. The lookbehind at 11 reaches group 1, which contains it. Extract §2:
    "These cells promise the OFFSET. When one lookbehind has two faults of its own, the
    SHAPE it reports is not promised", and §6: "§2's last paragraph promises their OFFSET
    (not the shape)".
  - R105 `(a)(?<=\2)x`, R106 `(a)(?<=\g{3})x`, R107 `(?<=\k<nope>)x`: the cells take libpcre2's
    err-115 offset (@8, @11, @7). pcrec gives its standing reference error at the start
    of the escape (@7, @7, @4), the same offset it gives outside a lookbehind (`(a)\2x`
    @3). Extract §2: "A reference to a group that does not exist reports the reference
    error, not a lookbehind refusal". No offset is promised, and pattern_language.md §7.3¶3
    owns that error.
- **The author's findings, settled or listed:**
  1. A `perr` cannot pin shape or offset. **SPEC GAP** (rxt_format.md §1.5¶6). Today the
     shape/offset promise is checked only by `vlb2_gen.py`, outside `make test`. The DISPUTED
     cells above are exactly what that hides.
  2. D142, whose UTF answer: **SETTLED** by match_api.md §9.4¶8 as it stands. pcrec reads the
     real bytes under UTF too: `(?<=\ba{1,2})x` on `baax` from 3 is nomatch in both modes, and
     `[3-4)` is libpcre2's UTF answer. The author's hand cell (nomatch) is right and passes.
     No reference-specific sentence is needed; §9.4¶8 covers every lookbehind whose reach
     exceeds LB.
  3. The shape of `(?<=(?R))x`: **SETTLED** in pattern_language.md §7.4¶5a, which now says
     it is refused with the contains-it sentence because the whole pattern contains every
     lookbehind. The build says exactly that @0; `((?<=(?1))a)x` @1 is the same.
  4. "unbounded" for a finite length over the ceiling: **SETTLED by the build.** R070
     (cap) and R075 (ceiling, "more than 65535") hold.
  5. The latent `(?|` cells' shape: **SPEC GAP**, owned by module `branch-reset`.
     §7.4¶5c promises the refusal and not its sentence. This build's order-2 rule-table
     stub has no sentence to give yet.
  6. Invalid-UTF subjects cannot be written: **SPEC GAP** (rxt_format.md: a match cell
     cannot state a typed bad-UTF error). Gate 1's `utf8-invalid` population (261 cells,
     all agree with libpcre2) covers this mode outside the `.rxt` tier.
  7. Alpha spellings taken from `--list-syntax`: no gap; all pass.
  8. Forward-reference cells that never match: no gap. pattern_language.md §7.3¶4
     (an unset group fails the reference) is the promise, and the loop-shaped positives pass.
  - Also: 9 (a numbered reference to a duplicated name) is the spec's own §7.3¶6 example
    and passes. 10 (size) is the HELD item. 11 (`features all`) is accepted by the harness.
    12: 244 new `# pcre2-only` marks (239 in the corpus, 5 held) rest on python `re`'s fixed-width lookbehind.
    rxt_format.md §3¶3 asks for an upstream_issues.md entry for that divergence. That
    file is the manager's, and the entry is OWED there, not by this lane.

## CHECKS AND PLANTS

Hand-measured with `tools/review/plant.sh` (planted compiler, the row's own witnesses
or harness target); the matrix figure is owed at the cloud mech run. `REACH_ONLY=1`
over the 37 touched rows: 23 reached, 0 unreached, 14 without a probe.
`m6read_check_sab_anchors.py`: all 1,524 anchor sites resolve.

**New rows (§6.2.7), S3693-S3712:**

| id | SV | plant | measured on the planted compiler | detector |
|---|---|---|---|---|
| S3693 | SV1 | the scoped walk's `A_BREF` arm reads the kind row | `(a\|bc)(?<=\1)x` refused (not implemented @6) | lookaround, reject |
| S3694 | SV2 | table `hi` + 1 on a varying row | `rx_VALID_LB 3` (libpcre2 2) | lookaround |
| S3695 | SV3 | `hs` counts a maximum of 0 as 0 | NOT a compile: `(a(?1){0})(?<=\1)x` stays refused @10 (the cycle saturates), `(?<=(?:a+){0}x)y` becomes an internal error @0 (the walk's item check still stops) | lookaround, reject (gate 7's sentence pin) |
| S3696 | SV4 | the table leaks into the global walk (a file-static) | `(a\|bc)(?<=\1)\1$` gains `RX_END_WINDOW "5"` | lookaround §8 (b) |
| S3697 | SV5 | the duplicate-name stop dropped | the witness compiles | lookaround, reject |
| S3698 | SV6 | the walk's `A_BREF` arm is a leaf | `(a(?<=\1))x` compiles | lookaround, reject |
| S3699 | SV7 | the call-free early return kept | `(a(?<=\1))x` compiles; `((?<=\2)a)(b(?1))?x` stays refused @1 | reject |
| S3700 | SV9 | rule 0 keeps references (`hs` reads ANY) | `(a+)(?<=\1)x` prints the rule-0 sentence | reject |
| S3701 | SV10 | the deferral predicate stays `pcrec_has_call` | the compiler SEGFAULTS on `(?<=\1)(a)` (parse-time walk, unresolved reference) | lookaround, reject |
| S3702 | SV11 | the followed column starts at 0 | NOT a compile: internal error @12 (the walk's path stop still meets the cycle) | lookaround, reject |
| S3703 | SV12 | the DEFINE mark never set | `(?<=a(?(DEFINE)(?<g>b+)))x` refused @0, `((?<=x(?(DEFINE)\1))a)` refused @1 | lookaround, reject |
| S3704 | SV13 | the numbering skips a DEFINE subtree | `(a(?(DEFINE)(?<g>(?<=\1)b)))x` compiles | lookaround, reject |
| S3705 | SV14 | components in topological order | `(\2)(\3)(a)(?<=\1)x` refused @11 | lookaround, reject |
| S3706 | SV15 | the clamp removed | the ceiling cell prints the unbounded sentence | lookaround, reject, sat_arith_check |
| S3707 | SV16 | a met lookbehind's body walked as the outer's | @2 and @0 (pins @7 and @11) | reject |
| S3708 | SV17 | the walk skips a lookahead whole | both witnesses compile | lookaround, reject |
| S3709 | SV18 | post-order | @8 and @6 (pins @2 and @0); the design's @7 is the nested lookbehind's offset, which is 8 | reject |
| S3710 | SV19 | a path stop blamed on the lowest open walk | internal error @0 (pin @19) | reject |
| S3711 | SV20 | the CLEAN test removed | not hand-measured (gate 10 (a)'s timeout is the red) | lookaround |
| S3712 | SV21 | the CLEAN mark set at entry | `(?<=(x(?<=\2)))(b\1)y` compiles, LB 2 (a silent accept). RE-AIMED to the inline-group arm: at a reference the walk tests the path bit before the mark, so an entry-time mark there is never read | reject |

**Existing rows that moved (§6.2.7):** S907 (the driver's new argument), S-U4, S136,
S318, S319 (anchors only); S170 (the deferred judge accepts every refusal with zero
widths: inlookaround.rxt 3 FAIL); S1454 (re-aimed to the walk's re-entry stop: a
postresolve-call plant leaves the lookbehind unjudged, an internal error and still a
refusal; inlookaround_self.rxt 14 FAIL); S1455 (the walk follows a lookahead's
references; 9 FAIL; SV8's witnesses join it: `(a(?<=b(?=\1)))x` refused @2,
`(?J)(?<n>a)(?<n>b)?(?<=x(?=\k<n>))y` an internal error @19, not the duplicate-name
sentence the design predicted); S1490 (a met lookbehind accepted unjudged; 5 FAIL);
S1985/S1986/S1987 and S413 (the settle moved to the judging walk's end: 5 / 1 / 2 FAIL;
LB 2 no longer raised); S1981 (la_widths' order-4 test: `(?<=${v})x` prints unbounded);
S171 (re-aimed to the in-component round loop; its inlookaround witnesses read the
table now, so its witness is review r127's five-group cycle, a new block in
`tests/recursion/mrl.rxt`: `xxaxxa` answers no match under the plant, 6 FAIL);
S172 (header gains the in-walk clause; anchor unchanged); S169 (description).
**S-U10 RETIRED** with the cwmin fixpoint (its codegen reader comment updated).

**Other checks touched:** fuzz.py's `vlookbehind-stage2` known class retired (all five
sites; its `--self-test` held only that class and went with it);
`run_lookbehind_call_sweep.py` gains `bref_fix`, `bref_var`, `bref_star` callees and
its stage-2 measurement; docs/testing.md's lbsweep paragraph.

## CLOUD RUNS

Dispatched with `scripts/cloudrun --owner main --kind K --name vlbbuild-a279ecb7e --ref
a279ecb7ec51b34a135702d03d2ccea1c4abdb4e` (the code tip; this report's later commit
changes only this section), each `cloudrun: DONE rc=0`. Verdicts reach main as CLOUD-DONE;
not waited for. Proof, `git ls-remote origin 'refs/heads/cloud/main/*/vlbbuild*'`:

    a279ecb7ec51b34a135702d03d2ccea1c4abdb4e	refs/heads/cloud/main/axes/vlbbuild-a279ecb7e
    a279ecb7ec51b34a135702d03d2ccea1c4abdb4e	refs/heads/cloud/main/mech/vlbbuild-a279ecb7e
    a279ecb7ec51b34a135702d03d2ccea1c4abdb4e	refs/heads/cloud/main/test/vlbbuild-a279ecb7e

- test: `cloud/main/test/vlbbuild-a279ecb7e`
- mech: `cloud/main/mech/vlbbuild-a279ecb7e` (the matrix figure for S3693-S3712 and the
  re-anchored rows is read there)
- axes: `cloud/main/axes/vlbbuild-a279ecb7e`
