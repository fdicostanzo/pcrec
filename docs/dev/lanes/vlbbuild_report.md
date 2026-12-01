# vlbbuild — [VLOOKBEHIND] stage 2 build (2026-12-01, lane vlbbuild, opus)

Backreferences inside a lookbehind, built as `docs/design/vlookbehind.md` rev 5.4
§6.2 specifies: units V1-V6 of §6.2.9, the §6.2.7 sabotage rows, the gates of §6.2.6
and the describe path (§6.2.4). Base 8ff7e28c9, branch `lane/vlbbuild`. The stage-1
report this file replaces is in git history (`git show c44649a69:docs/dev/lanes/vlbbuild_report.md`).

## STATE AT HANDOFF

- **Last R-n applied: R-1** (`vlbbuild_rulings.md`: the sabotage range S3693-S3712; V7
  is the manager's). Re-read at every checkpoint; nothing after R-1.
- **OWED: none** from this lane. Cloud runs dispatched as the last act (CLOUD RUNS
  below); their verdicts are the manager's to read.
- **V7 (the D27 stage-0 author): chartered by the manager.** Per R-1 the branch lands
  only after V7's cells are merged and green against it.
- **lb-budget: side A** as answered (no cap). The k = 20 and k = 2000 doubling chains
  compile and match; k = 2001 compiles too (a stated pcrec-only accept, `budget` class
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
| 2 identity | run_recursion_identity.sh | PENDING-ID1 |
| 3 accept set | `vlb_accept.py`, §6 | `total=472 both=255 divergent=31 pcre2only=4 bad=0`; `lb=255 ceil0=3 budget=1 pcre2bug=2 refuse=bound:61,callout:2,cap:6,ceiling:9,dup:9,reentry:33,resolve:6,s1:50`; every divergent and pcre2only cell is a stated class (§6.2.5 sweep: branch reset unbuilt, the pcre2bug DEFINE cells, G4 `ceil0`, the zw-ref cells, `${v}`, verbs, the G5/DC-3 offset classes, resolution @7 vs @8) |
| 7 refusals | tests/reject | GREEN, 290 / 128 / 0 / 156 (gated 115 -> 156, controls 127 -> 128) |
| 8 facts | §8 (b) | `(a\|bc)\1$` and `(a\|bc)(?<=\1)\1$` both `RX_END_WINDOW "none"` |
| 10 (a) | §8 (c) | k = 2000 compiles under 60 s, LB 0 |
| 10 (b) | `run_growth.py --doubling --doubling-only vlb2` | 24 points, 0 REPORT, 0 FAIL; every step x1.4-x2.0 except `manylbrev.G` x2.91 / x3.50 at 0.06 / 0.22 s (under the 0.25 s floor; the call graph's eligibility term, K164). Doubling chain 0.020 -> 0.147 s at 500 -> 4000; the bidirectional chain (the nontrivial component) 0.003 -> 0.018 s, linear under the saturation shortcut |
| lbsweep | `make test-recursion-lbsweep` | 1,406 patterns, 20,108 cells, all agree; pcrec_refuses 0, both_refuse 492, pcrec_only 0 |
| strict | `make strict` | clean |
| make test | box lock | PENDING-MT |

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

PENDING-CLOUD
