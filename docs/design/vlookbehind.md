# Variable-width (bounded) lookbehind — design

**Status: stage 1 BUILT (c44649a69, D189); stage 2 PROPOSED rev 5.4** (lane vlbrev54, opus,
2026-12-01; plan row [VLOOKBEHIND]). Rev 5.4 applies the RULED fix-induced check
`docs/dev/reviews/2026-12-01-r127-vlb6.md` (its "Manager rulings"); read the REVISION 5.4 block
first, then §6.2. The lane report is `docs/dev/lanes/vlbrev54_report.md`. After rev 5.4 no further
design round runs: the build lane follows, and its CODE round carries a soundness lens on the
saturation argument and on the node-keyed mark (the r127 rulings). Before it, rev 5.3 (lane
vlbrev53, opus, 2026-12-01). Rev 5.3 applies the RULED readiness re-check
`docs/dev/reviews/2026-12-01-r124-vlb5.md` (its "Manager rulings"); read the REVISION 5.3 block
first, then §6.2. Its runs are named inline with their commands; the lane report is
`docs/dev/lanes/vlbrev53_report.md`. One question is open for the owner: REQ-OPEN **lb-budget**
(§6.2.2). Before it, rev 5.2 (lane vlbrev52, opus,
2026-11-10). Rev 5.2 applies the RULED readiness review
`docs/dev/reviews/2026-11-10-r6-vlb4-readiness.md`; read the REVISION 5.2 block first, then §6.2.
Its evidence is `docs/dev/lanes/vlbrev52_evidence/`. Before it, rev 5.1 (lane vlbrev51, opus,
2026-11-10). Rev 5.1 applies the RULED re-check
`docs/dev/reviews/2026-11-10-r5-vlb3.md`; read the REVISION 5.1 block first, then §6.2. Its evidence is
`docs/dev/lanes/vlbrev51_evidence/`. Before it, rev 5 (lane vlbrev5, opus, 2026-11-10). Rev 5 applies the RULED re-check `docs/dev/reviews/2026-11-10-r3-vlb2.md`
to stage 2 only; read the REVISION 5 block first, then §6.2. Rev 5's evidence is
`docs/dev/lanes/vlbrev5_evidence/`. Before it: rev 4 + erratum r3-1106 (the stage-1 build lane vlbbuild applied review r3's text fixes; block below) (lane vlbrev4, opus, 2026-11-06). Rev 4 applies
the RULED re-check `docs/dev/reviews/2026-11-06-r2-vlookbehind-recheck.md` (READY WITH LISTED TEXT
FIXES); read the REVISION 4 block first, then REVISION 3. Rev 4's evidence is
`docs/dev/lanes/vlbrev4_evidence/`. Rev 3 (lane vlbrev3, opus, 2026-11-06) re-spelled
§5.1's loop in the cursor-rung shape (Frank's ruling, 2026-11-06).
Rev 3's evidence is `docs/dev/lanes/vlbrev3_evidence/`. Rev 2 was lane vlbrev2's (opus,
2026-11-05). Rev 0 was lane vlbdesign's, rev 1 lane vlbrev1's. Rev 2 applies the RULED re-check
`docs/dev/reviews/2026-11-05-r6-vlookbehind-recheck.md` (READY WITH LISTED TEXT FIXES). It is text
only: no build go. Rev 1 applied the RULED review `docs/dev/reviews/2026-11-05-r3-vlookbehind.md`
(NOT READY, text-only rev 1). Rev 2's evidence is `docs/dev/lanes/vlbrev2_evidence/premise.out`.
Starts from the investigation `docs/dev/lanes/vlbinv_report.md`
(its §1 semantics are not repeated here) and its owner addendum (candidate D). Evidence: rev 0's
`docs/dev/lanes/vlbdesign_evidence/`, rev 1's `docs/dev/lanes/vlbrev1_evidence/` (`probe.c`, a
libpcre2 10.46 library probe; `cells.out`, every cell rev 1 adds). PCRE2 facts come from the
installed libpcre2-8 10.46 used as a library and from public docs. The pinned source copy was not
opened (D181). One question for a pcre2-reader is in §12.

## REVISION (owner ruling 2026-12-02, "zero-count-accept: width") — read first

The owner ruled that inside a lookbehind a `{0}` section is judged by its real width: it vanishes
from the match ("a(?:b){0}c in lookbehind is effectively ac"), so pcrec accepts more than PCRE2
here (D26 floor addendum, 2026-11-06), stated in pattern_language.md §7.4¶5 beside the `(?:)*`
class. This SUPERSEDES the lexical bound wherever the text below states it (§0 G1 [vlb2 F5],
§6.2.1's "a maximum of 0 counts as 1", the SV3 sabotage, review r146's CONTRACT-3 ruling): `hs`
counts a repeat maximum of 0 as 0, arithmetic like `hi`, and differs from `hi` only in counting a
match-time length as one character. Built by lane vlbfix2 (docs/dev/lanes/vlbfix2_report.md) in
three places, the text below NOT rewritten: mrl.c's `A_REP` arm (the `lexical` walk flag deleted);
callgraph.c's `cg_wedges`, which no longer follows an edge under `{0}`, so a cycle closed only
under `{0}` (`(a(?1){0})`) is not a component and settles to its true width, and "a cycle saturates
to UNBOUNDED with no cycle test" stays exact (every cycle the column sees passes a count of at
least 1); and the judging walk, which no longer enters a `{0}` body (its ceiling-free flag deleted),
SEARCHES a plain one for lookbehinds as it searches a lookahead, and skips a DEFINITION-ONLY one
(the mark's one reader left). The 65535 ceiling is unchanged: pcrec never sums a `{0}` body, and
libpcre2's per-body lexical ceiling stays §0 G1's stated divergence. SV3 (S3695) is retired with
its site; S3776-S3779 plant the four sites.

## REVISION 5.4 (fix-induced check r127 vlb6, ruled) — read first

Stage 2 only, text only. Changes are marked inline as `[r127 <ID>]`. Review r127 vlb6 checked rev
5.3's CLEAN mark and its cost statements. It found the mark SOUND and the judging walk linear
(r124's COMPLEXITY-1 is closed), with three text fixes, and ONE new cost hole: the followed
column's in-component Gauss-Seidel loop is quadratic on a family the critic built. The manager
ruled every disposition (the review's "Manager rulings"). No answer is re-ruled and no mechanism
is added. In summary:

- **COST-1 + COST-2, ruled: the SATURATION SHORTCUT** (§6.2.1, "The iteration"). A NONTRIVIAL
  component of the references-FOLLOWED column is not iterated. Right after Tarjan its rows are
  set to the top of every column in O(|S|), with no round. The written argument beside it: every
  pattern whose followed column has a nontrivial component is REFUSED, and no verdict reads such
  a row's `lo`/`hi`; its `hs` is UNBOUNDED, which is the exact fixpoint. So every member's value
  is the refusal's whatever the iteration order. The argument rests on two stated dependencies
  (the column's edges are a subset of the walk's, and every deferred lookbehind is walked). The
  in-component Gauss-Seidel loop remains only for the OPAQUE call columns (`minw`, published
  `cwmax`). There it is pre-existing work, and its quadratic term joins K164 (PLAN, the
  manager's). "A component whose rows descend one per round … is not known" is WITHDRAWN: r127's
  family reaches |S| rounds. SV14 carries the critic's opaque-`minw` witness. Gate 10(b) gains the
  mid-base bidirectional chain as a fifth family, the shortcut's growth witness.
- **SOUNDNESS-1: SV21's witness is replaced** by `(?<=(x(?<=\2)))(b\1)y` (libpcre2 125 @6, run
  here). The correct walk stops on the INNER @6 with order 3, and a mark set at entry is a SILENT
  ACCEPT. The old witness `(?<=(x\2(?<=c+)))(b\1)y` did not discriminate: by the design's own
  skip rule the at-entry mutant also stops @0. All four readers move: §6.2.2 "Why at return",
  the §6.2.5 cell row, gate 7's note and the SV21 row. The old cell stays as a plain @0 gate-7
  row.
- **SOUNDNESS-2, ruled: the CLEAN mark is keyed by NODE, not group number** (§6.2.2, "The mark").
  The key is the region root for a reference or call, and the written `A_CAP` node for inline
  descent. Under `(?|` two nodes share a number, and the number key would skip the second one
  unwalked (`(?<=(?|(a)|(b+))(?1))x` would be a silent accept; libpcre2 125 @0, run here). Without
  `(?|` the keys coincide. Soundness case 1 is qualified per node, and the mark joins the
  duplicate-number PLAN row's readers.
- **SOUNDNESS-3:** step 2 gains the inline-descent clause (the CLEAN test at inline descent, then
  the group item's checks and its table maximum either way).
- **COST-3:** the WHOLE judging walk is iterative, with frame kinds and fields stated, and no frame
  cap. Gate 10(a)'s k = 2000 cell is the stack witness.
- **COST-4:** (a) `pcrec_cwmin` has 7 saturating sites, not 8 (re-counted here); (b) the site-list
  publish sentence, which is true again for the followed column under the shortcut; (c) the
  lookahead SEARCH's depth factor in the walk's cost, O(D·N + R + C) with D ≤ 125; (d) the
  group → index array lives in `struct CallGraph`, and V1 names `pcrec_callgraph_index` and its
  five emit_vm.c callers.
- **COST-5:** the one loop's round-bound comment states per column which way a truncation errs
  (`lo`/`minw`: unsafe; `hi`/`hs`/`cwmax`: safe). callgraph.c's `minw` round comment, which states
  the wrong direction today, joins V1's readers.
- **COST-6 (NOTED/DOC):** the walk's on-path bit and CLEAN mark are possessify's
  `CF_BUSY`/`CF_DONE`: the sibling is named in §6.2.1's family paragraph, and the general form
  (one group-graph DFS driver) with its unlocks joins G21's list (§16f).
- **lb-budget stays the owner's question.** Until he rules, the build REFUSES as today: no new
  acceptance past libpcre2's budget (§6.2.2, the manager's conservative, reversible default).
- **§16i** maps every finding.

## REVISION 5.3 (readiness re-check r124 vlb5, ruled) — read first

Stage 2 only. Changes are marked inline as `[r124 <ID>]`. Review r124 vlb5 re-checked rev 5.2
against main 2930c53ba, 4,850 commits after the freeze. Every acceptance cell still held (247 cells
of §6.2.5, 93 more HEAD cells), and the core stage-2 sites had not moved. It found ONE
design-level hole and one false cost premise, and the rest was reader lists, re-cites, labels and
register dispositions. The manager ruled every disposition (the review's "Manager rulings"). Today
numbers in this revision carry their command; hand-worked claims say so. In summary:

- **COMPLEXITY-1 + COMPLEXITY-6, ruled: a per-group CLEAN mark, shared across lookbehinds**
  (§6.2.2). Rev 5.2's judging walk entered a group's body at EVERY reference, so on the
  zero-width doubling chain `()(\1\1)(\2\2)...(?<=\k)x` it entered about 2^k bodies. libpcre2
  compiles k = 2000 in 0.017 s; HEAD refuses the family, so stage 2 would have turned a refusal
  into a compile that does not end. A group is now marked CLEAN when its walk RETURNS, and a
  CLEAN group is not entered again, from any lookbehind. §6.2.2 writes the SOUNDNESS ARGUMENT
  (the on-path stop, the item-local faults, order 3 against order 4 and its dependence on L, the
  running sums) and one witness for why the mark is set at return, not at entry. The walk's total
  cost is stated: O(N + R + C). The path lives on an explicit stack. The rows closure is a FIFO
  worklist (§6.2.1). A growth witness joins the gates (gate 10, SV20, SV21).
- **libpcre2's err 135 budget is an owner question: REQ-OPEN lb-budget** (§6.2.2). libpcre2
  refuses the doubling chain at k = 2001 ("lookbehind is too complicated"). Both sides are
  written: accept past the budget with correct answers (a stated D26 divergence), or refuse at a
  cap matching it. Whether pcrec refuses what PCRE2 refuses decides answers, so this note does
  not decide it.
- **COMPLEXITY-2, ruled, the general form: the SCC condensation in reverse topological order**
  (§6.2.1). The column loop no longer runs Jacobi rounds over every row. It evaluates the
  strongly connected components callees first, once each, and iterates only inside a nontrivial
  component. No row cap. "The parser bounds" the group count is STRUCK: limits.def has no
  group-count row. The three code comments that repeat that premise move with V1. The publish
  step writes a per-target site list instead of a whole-tree visit per round.
- **COMPLEXITY-7:** the loop runs until a round changes nothing; a change at the bound round is
  an internal error. **COMPLEXITY-3 term 3:** every column read and edge mark indexes by group
  number; `cg_index` survives only behind a group → index array built once. Terms 1-2 are K164
  (cited, not fixed). Possessify's O(T·N) fixpoint is K165 (cited).
- **The clamp's form, V12-3 + AGG-2** (§6.2.1, §6.2.3): a guarded wrapper over
  `pcrec_sat_add`/`pcrec_sat_mul` (unbounded is absorbing, `UNB × 0 = 0` kept), selected by one
  walk parameter, with a `sat_arith_check.c` row. `pcrec_sat_add(a, b, U − 1)` alone would map
  UNBOUNDED to finite.
- **The describe path, COMPLEXITY-5 + V3-1 + V3-2 + AGG-4 row 20** (§6.2.4): the route names the
  feature-gate hand-off, the `allow_code` grant, `want_caps`, an explicit stop mode, and that it
  DELETES `pcrec_count_groups`' own `Ctx`/`setjmp` copy. Its cost measurement adds growth
  families and run_vm_identity.sh's population. Whether it may stop before
  `pcrec_select_engine` is a manager choice the build informs.
- **AGG-3:** the edge step reads the kind row's READS column, not a private `A_BREF` arm.
  **AGG-1, ruled:** §6.2.9's "register rows" paragraph IS the architecture note register row 4
  waits for (paragraph form; stage 2 sits outside the product family, checkers/checkers_arch.md).
  **AGG-4:** rows 3, 5, 6a, 11 and 20 are disposed of there. **AGG-6:** a D189 addendum at
  landing. **AGG-5:** the build go is cited from the plan row, without quotation marks.
  **AGG-7:** unlocks (8) and (9) join G21's list, and (7) loses its C-stack premise.
- **Reader lists and re-cites** (V12-1/2/4/5/6/7/8, V3-2/3/4/7, TESTS-3), **HEAD annotations**
  (V3-5, V3-6 + TESTS-2, TESTS-1) and **the D27 re-cut** (TESTS-4) are applied in §6.2.1-§6.2.9.
- **§16h** maps every finding.

## REVISION 5.2 (readiness r6 vlb4, ruled) — read first

Stage 2 only. Changes are marked inline as `[vlb4 RDY-n]`. The readiness review r6 vlb4 checked rev
5.1 unit by unit (V1-V7) and found every unit READY WITH TEXT FIXES, with no new mechanism needed.
One finding was answer-tier (RDY-3) and one was a manager choice (RDY-1). The manager ruled both
(the review's RULINGS block) and took every other item as proposed. Rev 5.2's cells:
`docs/dev/lanes/vlbrev52_evidence/` (libpcre2 10.46 with offsets; pcrec at main's source, single
compiles). In summary:

- **RDY-1, ruled: the FIRST fault in WRITTEN order** (§6.2.2). Rev 5.1's post-order is withdrawn.
  It is not libpcre2's order: it moved two call cells that agree at HEAD
  (`(a(?<=b+(?<=(?1))))x` @2) to the inner's offset. libpcre2 measures a lookbehind item by item
  and measures any lookbehind it meets on the way (nested, inside a lookahead, or inside a group
  a reference or call reaches) at that point. The first fault met is reported, blamed on the
  innermost lookbehind being measured. A pcre2-reader note confirms that reading
  (`lookbehind_check_order`). Stage 2 adds a JUDGING WALK in that order. It decides WHICH
  lookbehind is reported. The rule table still decides WHY. It runs at both timings, so stage 1's
  nested offsets move too (`(?<=b+(?<=c+))x` @6 → @0, libpcre2's).
- **RDY-3, ruled: the re-entry walk meets lookbehinds nested in LOOKAHEADS** (§6.2.1, §6.2.2). It
  never follows a lookahead's own references or calls. That closes a new pcrec-only accept,
  `((?=(?<=\2)))(a(?=(?<=\1)))` (libpcre2 125 @4). The call twin
  `((?=(?<=(?2))))(a(?=(?<=(?1))))` compiles at HEAD and gives up ("frames") at match time on
  `aa`. It is a known_issues row (drafted in the lane report), and its fix rides V1.
- **RDY-2: the clamp prints an honest figure** (§6.2.1). Finite values clamp at
  `PCREC_W_UNBOUNDED − 1`, not at 65536. The clamp sits in the lookbehind walk's arithmetic,
  under the lexical flag, at both timings. The ceiling sentence prints the true length below the
  clamp and "more than 65535" at it. Stage 1's `(?<=(?:(?:a{65535}){65535}){65535})x` gets the
  ceiling sentence (libpcre2 187), not "unbounded".
- **RDY-4:** S172 is on the moving-rows list. Under the ruled order its anchor, the ascending sort,
  STAYS. Its header's libpcre2 claim gains the in-walk clause.
- **RDY-5:** order 4 tests `hs` FIRST, whatever `hi` is. That changes HEAD's nesting and is
  stated. The within-one-lookbehind reason order is the K-row's (with G5 and G17).
- **RDY-6:** the DEFINE mark has two builders. rxt_compose.c's definitions injection sets it too
  (one fact, every builder).
- **RDY-7:** the describe path's obstacle is `cx->job`, not `want_caps`. The route is
  `compile_driver`'s front half.
- **RDY-8:** the table's row for target t IS row t. `cg_index` stays only for `struct
  CallGraph`'s own arrays. The opaque columns keep publishing per round.
- **RDY-9:** the D27 extract is re-cut. **RDY-10:** spec ¶5a is re-worded to the re-entry fact.
  **RDY-11:** gate 3 pins `pcre2only=4` (every latent-accept row; the diff check's DC-4 counted
  the `(*ACCEPT)` row). SV9's second witness is dropped.
- **The diff check** (one critic, `[vlb4 DC-n]` inline) found no design-level problem and nine text
  fixes, all applied: the clamp covers `lo`/`hi`/`hs` in the lookbehind entries (DC-1), running
  sums per branch at every level (DC-2), the hold's widening of G5's class (DC-3), the pin's
  count and a declared PCRE2-bug class (DC-4), unmet lookbehinds at parse (DC-5), SV17's witness
  (DC-6), G2's new refusal (DC-7), the stop mapping (DC-8), and the walk's one home (DC-9).
- **Found here:** libpcre2 never measures a lookbehind written inside a `(?(DEFINE)...)` body
  inside another lookbehind. It accepts `(?<=a(?(DEFINE)(?<=b+)))x`, and through a call it
  answers wrongly (`(?<=a(?(DEFINE)(?<g>(?<=b+))))x(?&g)` matches `axb` at [1-2)). pcrec refuses
  both at HEAD and keeps refusing (memory pcrec-compatible-unless-pcre2-bug). It is stated in
  §0 G1, and an upstream issue is drafted in the lane report.
- **§6.2.9's readiness column** is re-cut for rev 5.2. **§16g** maps every finding.

## REVISION 5.1 (review 2026-11-10 r5 vlb3, ruled) — read first

Stage 2 only. Changes are marked inline as `[vlb3 Gn]`. Review r5 vlb3 re-checked rev 5 and found
no answer bug where stage 2 accepts. It found four new classes that rev 5's own fixes brought in:
a dead rule (G2), an AST conflation libpcre2 does not share (G1), an untested sibling of a
measured rule (G4), and a column that was a second loop (G11). The manager ruled G1, G4, G9, G11
and G14 and took every other FIX-NOW as proposed (the review's RULINGS block). Rev 5.1's cells:
`docs/dev/lanes/vlbrev51_evidence/` (libpcre2 10.46 with offsets; pcrec at main `3a190b8d7`'s
source). In summary:

- **G1, ruled: a DEFINE MARK** (§6.2.1). libpcre2 skips a `(?(DEFINE)...)` body in a lookbehind's
  length and checks a `{0}` body. pcrec builds both as `A_REP{0,0}`. The DEFINE port now marks its
  node "definition only", a fact on the node. Edge walks do not enter a marked node, and the
  lexical bound counts it 0. Region searches still look inside it. Stage-1 patterns such as
  `(?<=a(?(DEFINE)(?<g>b+)))x` keep compiling, and the HEAD divergence `((?<=x(?(DEFINE)(?1)))a)`
  closes. atomic.c's "not a DEFINE rule" stays: its question has the same answer for both nodes.
- **G2, G3: one rule table in HEAD's own control flow** (§6.2.2). Rev 5's rule 1 read `hb`, so
  rule 0 could never fire. Rule 1 now reads `hs`, rules 2-3 read `hi` on finite-`hi` branches, and
  rule 0 is "`hi` unbounded, `hs` finite". `hb` is dropped (three values per row, not four), and
  `hs` is the lexical bound, at every timing (parse-time lookbehinds included).
- **The emptiness drill** (the review's lesson 1). §6.2.2's table now gives, per row, a cell that
  no earlier row takes. The latent branch-reset row is the one declared exception. §5.1b's and
  §5.4's tables pass.
- **G4, ruled: STATE the ceiling-under-`{0}` divergence** (§0 G1, §6.2.8). libpcre2's 65535 ceiling
  is lexical per `{0}` body. pcrec's is not, and stage 2 adds one new pcrec-only accept,
  `(a(?:b{40000}c{40000}){0})(?<=\1)x`.
- **G5: which diagnostic wins, stated honestly** (§6.2.4). A deferred refusal loses to every
  diagnostic raised before postresolve (a later parse error, the callout pass, engine selection),
  where libpcre2 reports the first lookbehind's fault. Rev 5's "as libpcre2 does" is withdrawn.
  The cells are pinned with pcrec's answers, and a K-row (calls and references together) is
  drafted.
- **G6:** rule 0 is worded by LENGTH ("depends on a variable or a consuming callout, directly or
  through a backreference or a call"), and the 7 → 5 call-side moves are listed.
- **G7: an inner lookbehind is judged before the one containing it** (§6.2.2). `[vlb4 RDY-1]` SUPERSEDED
  by rev 5.2's written-order walk; post-order is not libpcre2's order. This is the parse
  hook's own order, so the refusal lands at libpcre2's offset (`(a(?<=b(?<=\1)))x` @7). It also
  closes HEAD's `(a(?<=b(?<=(?1))))x` offset divergence. The re-entry walk still follows nested
  lookbehinds (K127's `((?<=(?2)))(a(?<=(?1)))` @1).
- **G8:** re-entry is per lookbehind, from its own body, not over the union of rows.
- **G9, ruled: re-entry gets its own sentence**, "a lookbehind's length may not depend on a group
  that contains it", and K127's call arm takes it too.
- **G10:** (`[vlb4 RDY-2]`: the clamp moves to `PCREC_W_UNBOUNDED − 1`) the table's finite values clamp at the ceiling + 1, so a finite length past 2^40 is not
  read as unbounded (the 25-step chain is err 187, not "unbounded").
- **G11, ruled: ONE table** (§6.2.1). It is callgraph's table keyed by group number and built at
  `pcrec_callgraph_build`'s position, with ONE loop function whose reference treatment is a
  parameter. The `cwmin` fixpoint, which has no reader left, is RETIRED with `cg_cwmin_publish`,
  `u.call.cwmin` and sabotage S-U10. **That retirement is a simplification, and it is listed as
  one.**
- **G12:** the sabotage rows are re-aimed: SV4's witness has a lookbehind; SV8's witnesses move,
  and SV8 joins S1455; SV2 names both reds. New rows SV12-SV16 cover the mark, the region search,
  the round bound, the clamp and the order. The moving existing rows are S171, S-U10, S1454,
  S1455, S1490, S170 and S1981.
- **G13:** the `(?|` rule reads reached rows too. A PLAN row for duplicate-number rows is drafted.
- **G14, ruled: `--count-groups` runs the checks** (§6.2.4). The describe path runs the compile's
  passes through postresolve, so cli.md §2.13¶1's promise stays true and today's call hole
  closes. The build lane measures the cost and reports it. cli.md gets a hunk.
- **G15** (PLAN): `(*ACCEPT)` truncates a referenced group's width. A note for the verbs row is
  drafted in the lane report.
- **G16-G20 (doc):** the reader lists are corrected (`cx->callgraph`'s readers are emit_vm.c,
  nfa.c and lower_enc.c, and not select_engine). `make test-recursion-lbsweep` is a run the build
  owes BY NAME. Gate 3's `pcre2only` becomes 1, not 0. Gate 7 discriminates by four sentences.
  The spec hunks gain the stage-1 lexical clause and duplicate name through a reference. The D27
  extract is re-cut and carries the spec text itself, because its author works at stage 0.
- **§6.2.9's units** now carry a readiness column. V1-V7 are READY once the one readiness critic
  has checked this diff. **§16f** maps every finding.

## REVISION 5 (review 2026-11-10 r3 vlb2, ruled) — read first

Stage 2 only. Changes are marked inline as `[vlb2 Fn]`. The review found no answer bug where
stage 2 accepts (27 shapes, 774,000+ answers against libpcre2). Every gap was in WHICH patterns
stage 2 accepts or refuses, and in naming what moves. The manager ruled F1, F2, F3 and F13
(the review's RULINGS block) and took every other disposition as proposed. Rev 5 replaces rev
1-4's stage-2 text with §6.2. The old text stays in §6 under a SUPERSEDED heading, as the
record. In summary:

- **F1, F16: one group width COLUMN, not a memo and not a fourth walker** (§6.2.1). Callgraph's
  table gains a column keyed by GROUP NUMBER: each group's character width `[lo, hi]` and its
  LEXICAL bound. Its rows are the groups a deferred lookbehind's length reaches. Its edges are
  calls AND references on the width path. One Kleene iteration fills it, started at the top and
  descending, exactly as `pcrec_callgraph_build`'s cwmax fixpoint does today. Built at
  `pcrec_postresolve` over the final tree, after altcls has rebuilt `A_CAP` nodes.
  - **A cycle saturates to UNBOUNDED, with no cycle test.** That holds even under `{0}`, because
    the bound that refuses is LEXICAL: libpcre2 refuses `(a(?1){0})(?<=\1)x`,
    `(a+)(?<=\1{0}x)y` and `(?<=(?:a+){0}x)y` (err 125), though each length is finite. So the
    bound counts a repeat's maximum of 0 as 1. The width that is emitted still counts it as 0:
    libpcre2 accepts `(a)(?<=\1{0}x)y` with lb 1. Measured: `vlbrev5_evidence/cells.out`,
    `cells4.out`, `cells6.out`.
  - "Recursive group", "self-reference", "mutual reference" and "reference to an unbounded
    group" stop being separate rules (G3). Each one is "a reached group has no lexical bound",
    and each prints err 125's one sentence.
  - Re-entry is the one rule left beside the bound: the lookbehind's length reaches a group that
    contains it (`(a(?<=\1))x`). K127's walk answers it. Its edge walk gains reference edges,
    and it runs for call-free patterns (§6.2.2).
- **F2 (a): references reached THROUGH A CALL are in scope** (§6.2.1). A call inside a
  lookbehind reads its callee's row of the same column. Cells: `(a)(\1)(?<=(?2))x` and
  `(a)(?(DEFINE)(?<g>\1b))(?<=(?&g))x` ACCEPT; READYR-1's three accepts and four refusals.
  - **Correction to the review:** its "order-dependent" cell `(?(DEFINE)(?<g>\1))(a)(?<=(?&g))x`
    (REJECT 125) is a SELF-reference: `g` is group 1, so its `\1` names `g` itself. Moving the
    reference to group 2 gives `(?(DEFINE)(?<g>\2))(a)(?<=(?&g))x`, which libpcre2 ACCEPTS, lb 1
    (`cells3.out`). libpcre2 shows no order dependence here; the cell is the cycle rule's, and
    it stays in the table as a refusal control, with its twin as an accept cell.
- **F3: lookbehind-scoped** (§6.2.3). The column is read only through a parameter of the width
  walk, beside the `any` value that `pcrec_cwmax_static` passes today. `A_BREF`'s kind row stays
  ANY. `pcrec_cwmax`/`pcrec_cwmin` with no column answer exactly what they answer today, so
  endwin, startanch and every other reader keep their answers. Control: `(a|bc)\1$` keeps
  `RX_END_WINDOW "none"`. A global reference-aware end/start window is its own plan row
  (drafted in the lane report).
- **F4: stage 2 SPLITS stage 1's shared shape-5 verdict** (§6.2.4). A backreference leaves rule 0
  and goes through rules 1-3. Rule 0's sentence drops "a backreference". Shape moves 5 → 7 for
  `(a+)(?<=\1)x`, `(a(?1)?)(?<=\1)x`, `(?<=(a\1))x` and the duplicate-name cells. Spec hunks
  are re-cut from HEAD's text (§6.2.8).
- **F5: the HEAD accept-set divergence** `(a(?1){0})(?<=(?1))x` (pcrec compiles it and matches
  `aax` at 1..3; libpcre2 refuses, 125) is fixed by the lexical bound. So is its stage-1 sibling
  `(?<=(?:a+){0}x)y`, which rev 5 found (`cells6.out`): the same arithmetic (0 × unbounded = 0)
  that libpcre2 does not do. A known_issues row is drafted in the lane report. G1 is stated
  false at HEAD until stage 2 lands (§0).
- **F6:** "self" means ON THE WIDTH PATH. A lookahead body is off it
  (`(a(?=\1)|b)(?<=\1)x` ACCEPT). A nested lookbehind body is on it for the re-entry walk.
- **F7:** the `(?|` rule covers only references INSIDE a lookbehind, is read pattern-wide at the
  deferred pass, and is UNTESTED until module `branch-reset` exists.
- **F8:** three refusal sentences cover stage 2's classes. There is one `reject_gated` row per
  class, so a refusal given for the wrong reason turns a row red.
- **F9:** boundary cells through SUMMED references (cap and ceiling), and the zero-width
  divergence restated as "a group CONTAINING one", with the spec clause.
- **F10:** gate 3 compares `rx_VALID_LB` with `PCRE2_INFO_MAXLOOKBEHIND` per accepted cell. A
  sabotage row (the column's `hi` + 1) only that check sees.
- **F11, F14: the stage-2 build-unit table** V1-V7 with readers, abi/identity events, spec hunks,
  tests and sabotage rows; V1-V4 land together (§6.2.9).
- **F12, F15 (doc):** stale targets retargeted; generator axes, floors and the recount (5 corpus
  rows, not 4).
- **F13: a D27 author is CHARTERED for stage 2.** §9's list gains F1/F2/F5/F6's classes. Rev 5
  writes the extract `docs/design/vlb_d27_extract.md`, and re-cuts `la_d27_extract.md`'s
  backreference lines from their source (`lookaround_design.md` §2.5, §7.1 G3, §10.1).
- **§16e** maps every finding to its section.

## ERRATUM r3-1106 (review 2026-11-06 r3, ruled) — read first

`[vlbbuild R2 erratum]` (manager ruling R2, 2026-11-06): §5.5 named the WORK budget as the one
gate 4's worst case gives up on; it is the STEP budget (§5.5's bullet carries the measurement).

A text pass applied by the stage-1 BUILD lane (vlbbuild) as its first commit, per the r3 RULING
(`docs/dev/reviews/2026-11-06-r3-vlookbehind-ready.md`: every disposition accepted). Changes are
marked inline as `[r3-1106 ID]`. No mechanism changes. Each item, and where it now lives:

- **FIXIND-1 (rule (b) keyed by what a row stands for).** DD12a(i)'s rule (b) cannot key presence
  by entry: byte's `SPAN_CASELESS_UCP` is a SUBSTITUTE entry (in the mask instead of
  `SPAN_CASELESS`, enc.h) and defines the same symbols. The reader prints a `stands-for` column
  (`SPAN_CASELESS_UCP` → `SPAN_CASELESS`); the counter key is the entry a row stands for, so a
  substitute and its original count as one key, and rule (b) admits one-sided presence only for a
  key that one backend alone carries. The head matcher accepts ANY return tokens, `unsigned char`
  included (the pre-existing excision hole the critic found) (§5.6 item 3).
- **FIXIND-2 (UCP witness).** `(*UCP)(?i)(a)\1x` joins DD12a(i)'s explicit witness list, so the
  derived floor reaches the byte-only UCP row on a default (250-block) run (§5.6 item 4).
- **FIXIND-3 / READY-2 (more hand lists, exact guards).** U6 gains: the [M5-SEAM] `resid_backdecl`
  exact guard 7 → 9 (`run_codegen_tests.sh`, the `-ne 7` line) with its header ("one per
  top-level branch" becomes "one per back-step SITE"); an exact `fwd_step` guard of its own (= 2:
  `residlbrange` and its `-e utf8` twin, the existing per-entry guard's precedent);
  `tests/partlayout/writers.tsv`'s A4 class map gains `fwd_step`; `run_partlayout.py`'s `sec_seam`
  name regex gains `fwd_step`; the [LOSS-REVIEW c1] `-fPIC` nm arm gains the `residlbrange`
  fixture (§6 U6).
- **FIXIND-4.** `size_t <p>_lb_count = 0;` (the `span_cursor`/`rv` precedent), not uninitialised
  (§5.6).
- **FIXIND-5 (W-low's plant).** W-low's sabotage row uses the 1-edit equivalent: `vm_set_line`
  renders an UNTRAILED write (`slot_values[x] = v;`) for `SLOT_LB_LO*` slots. Same semantics
  (untrailed `LO_i`); the answer cell and the codegen detector see it (§7 W-low).
- **FIXIND-6 (stated, not derived).** `pcrec_enc_entry_symbols` and the emitter share ONE predicate
  for the UCP side emission, so the condition has one spelling. The general per-row side-emission
  hook is FILED as a plan row, trigger: a second side emission (§5.6 item 1).
- **READY-1 (S133/S134 re-cut).** S133's `SAB_BEFORE` is a 6-line block (seek, note, sentinel branch
  to `pcrec_vm_tgt_fail()`); the `range` row's `lo_i` sentinel goes to `L_n_i` with its own note.
  So "one shared line, `SAB_COUNT=1` unchanged" is false: U8 re-cuts S133 and S134's
  `SAB_BEFORE`/`SAB_AFTER` and `SAB_DOC_FIGURE`s on the shared builder line (§5.6, §7).
- **READY-3 (oracle).** U6 owes in `pcre2_ctypes.py`: UTF-8 encoding of `str` patterns under
  `PCRE2_UTF` (the `utfcheck_arm.py` precedent), a `PCRE2_MATCH_INVALID_UTF` constant, and a
  compile context with `pcre2_set_max_varlookbehind` so gate 3's `max_varlookbehind = 0` control
  is askable; `tests/backrefs/CLAUDE.md` is a reader (§6 gate 1, U6).
- **READY-4 (owed items assigned).** W-low's asan confirmation + `--work-budget` compile → U8;
  gate 3's accept-set/classification harness and gate 4's budget cell → U6; DD12a(i)
  re-validation plants (§5.6 item 5) → U6; W-low's codegen detector and K49's member floor → U6.
- **READY-5.** Gate 6 runs under `make test-encoding-checks` (not `make test-codegen`).
- **READY-6 (function names).** The totals step is in `vm_plan`; `VmFrame` is built in
  `vm_emit_search_body`; the `$_back_step` mask OR is in `vm_look_behind` (§5.1b, §5.6, U3-U5).
- **READY-7 (U1 readers).** U1 changes the stored widths representation (`const int *widths`,
  internal.h, and its comment) to a pair per branch, and its readers move: `la_lb_raise`, the
  hook and `pcrec_lookaround_fix_widths`, `vm_look_behind`, `vm_count_slots_look`,
  `vm_cost_look`; `LA_MSG_MAX`'s comment is re-read (§6 U1).
- **READY-8 (U7 readers).** Flipped `refused.rxt` cells move `run_lookaround_diff.sh`'s exact
  `NPO` guard; S136's `SAB_DOC_FIGURE` moves (§6 U7).
- **READY-9 (U4/U6 readers).** `docs/design/stream/arev.md`'s "today's four" `VmSeek` members (five
  after); K49's header in `run_encoding_checks.sh` ("spelled TWICE", "linked next_pos").
- **READY-10 (K49 independence).** The utf8 `fwd_step` row is its OWN literal text, never built from
  `next_pos`'s text or a shared macro and never calling it, so K49's tie compares two sources
  (§5.6).
- **READY-11 (lblow, answer-neutral).** A `vm_slot_lblow` off-by-one or a collision with a span low
  has no answer witness. It is caught by the slot legend (`SLOT_LB_LO<j>` names) and by the
  emitter's check that the count pass's two sub-totals equal the emitter's own. Stated, not
  witnessed (§5.1b).

## REVISION 4 (review 2026-11-06 r2, ruled) — read first

Changes are marked inline as `[r2-1106 Fn]`. The review found no answer bug in rev 3's loop. Every
fix is text, plus harness work the build owes. In summary:

- **F1: the forward step is a seam ENTRY, `$_fwd_step` (the manager's ruling).** Rev 3 spliced the
  encoding's `advance` TEXT into the VM body. That was a second encoding splice inside the matcher,
  so DD12a(i) went red on every correct `range` build, the body's length (and so the entry shape)
  could differ by encoding, and the utf8 text carried a K49 comment that is false here and survives
  `-fno-comments`. Rev 4 makes the step a residual entry like `$_back_step`: one row per backend,
  `engine_callable`, `inline_def`, in the mask only when an artifact has a `range` branch. The body
  then holds one CALL line, the same text under both encodings. Its contract is `next_pos` over the
  prefix `[0, bound)`. No existing artifact moves a byte (the STOP RULE is not triggered, §5.6).
  - DD12a(i) reads its region (1) entry list FROM THE SEAM (a seam function names the symbols each
    entry defines; a test reader prints them), instead of the hand-written `SIG_RE` alternation.
    K49 reads its agreement sites from a seam-declared mask of the entries that spell the boundary
    rule. §5.6 states both concretely. The derivation is proportionate to stage 1, so the named-region
    fallback is not taken (§5.6 says why, and what the fallback would cost).
  - W14's byte-step arm gets two named detectors: the [M5-SEAM] per-site count and K49's tie (§7).
- **F2: W-low has an answer-level cell.** `(?:(?*.*(?<*a?))b)*$` on `bc` is [2-2] in libpcre2 (byte
  and UTF, every start; `vlbrev4_evidence/premise.out`). With `LO_i` untrailed, the loop runs away.
  Rev 3's "only a later evaluation on a forward path" argument was false: a non-atomic lookahead
  re-evaluates the lookbehind at an EARLIER cursor while an older evaluation's frame is live.
  Trailing `LO_i` is what keeps the loop sound (§5.1, §7).
- **F3:** `K_i` is ONE artifact-wide local, `<p>_lb_count`, declared from a `VmFrame` bool that the
  count pass's `range` count sets; its name has one source (§5.6).
- **F4:** `LO_i` slots are an ARITHMETIC SUB-BLOCK at the top of the `low` family, with no owner list
  (§5.1b).
- **F5:** sabotage anchors (S133, S123), the builder shapes, the W-low plant, S-U4's re-aim cell
  `(?<=ab)x` and W12(a)'s mechanism are spelled (§5.6, §7).
- **F6:** gate 1's harness gains three named modes, `byte`, `utf8` and `utf8-invalid`, each with its
  own counted population (§6).
- **F7:** [VMREC]'s member list lives in `docs/design/plan_row_bodies/VMREC.md`, written by the
  stage-1 build commit (§5.6). §13 Q5 and Q6 are ANSWERED (rulings 7 and 8).
- **F8, F9 (doc):** §5.1a's model claim is restated as "the candidate SEQUENCE"; the stale 160-byte
  note and the rev-1 sentence are corrected.
- **§6 gains the complete stage-1 build-unit list**, with every reader of what each unit changes.
- **§16d** maps every finding to its section.

## REVISION 3 (owner ruling 2026-11-06: the cursor-rung shape)

Changes are marked inline as `[r-cursor]`. The owner's ruling: "if it's able to always be true then
do it. if it's occasionally true then it should use a decision table". "It" is the CURSOR-RUNG
shape for §5.1's loop (`vlookbehind_pieces.md` §6): the candidate START POSITION lives in the retry
frame, and one trailed value is written per evaluation, instead of rev 2's trailed counter `D_i`
rewritten per candidate.

**Verdict: ALWAYS.** The cursor shape is sound for every lookbehind body this design admits, at
stage 1 and at stage 2. So it is the `range` row's one spelling, and no decision table between the
two shapes is needed (§5.1a). The manager's argument holds, with two refinements that are SPELLING
conditions, not body classes:
- **The farthest start is not "hi characters back, clamped at the subject start".** Under UTF-8 the
  back-step also stops at a run it cannot validate. The farthest start is the farthest position
  `$_back_step` reaches within `hi` characters. The loop finds it with rev 2's own retry
  (count − 1 on the sentinel), run once per evaluation instead of once per candidate.
- **The one-character step must be bounded by the cursor.** The encoding's own forward step (the
  `advance` text, K49; `[r2-1106 F1]` in rev 4 the seam entry `$_fwd_step`) skips continuation
  bytes up to a bound. With the subject length as the bound,
  a stray continuation byte AT the cursor makes the step jump past the cursor, and the loop never
  ends. Bounded by the cursor, the step lands exactly on the back-step's own character boundaries,
  on every input, ill-formed ones included.

Evidence (`vlbrev3_evidence/`, README in §15):
- an exhaustive byte-level check of the two loops' candidate sequences. It covers 8,583,480 cells
  (every subject over an 8-byte alphabet of UTF-8 leads, continuations and 0xFF up to length 5,
  and over 5 bytes at lengths 6-7, × every cursor × nine `[lo, hi]` ranges). Result: 0 differences
  between the cursor shape and rev 2's counter shape. Each of the three wrong spellings differs
  (unbounded step: 288,168 cells, a runaway among them; sentinel → subject start: 3,398,699;
  sentinel → nearest start: 591,194);
- the byte-mode model with a literal `cursor` evaluator. Over vlbpieces' two sweeps it differs from
  libpcre2 on 0 of 54,579 cells (the `range` control also 0);
- 52 libpcre2 cells (bytes, UTF-8, caseless multi-width, ill-formed subjects under
  `PCRE2_MATCH_INVALID_UTF`, `\G`, stage-2 backreferences), each a witness or a control (§7).

What rev 3 changes, in summary:
- **§5.1 re-sketched.** One trailed slot `LO_i` (the nearest start) per `range` branch, and one
  untrailed local `K_i` (the far step's count). The frame saves the candidate start, and exhaustion
  restores the cursor from `POS`. §5.1c re-traces the four F1 cells, W12, and three UTF-8 and
  ill-formed cells.
- **Deleted:** `D_i` and its `SLOT_COUNTER` slot (V4's ruling has no object). Also: the
  per-candidate back-step and its run-time count rendered from a slot (V3); the per-candidate
  `RX_CHARGE_WORK(D_i)`; the trail term `Σ_range (hi_i − lo_i + 1)` (V1); the `growable` and `pt`
  ceiling proposal; the trail checkpoint on every `range` loop (it remains only where the body
  itself writes the trail, §5.1b); and §5.5's "alternative" paragraph (it is now the design).
- **The trail term is `2 + (number of range branches)`**, independent of `hi − lo`. So a raised cap
  is a one-row change in storage as well as in acceptance (§5.2, §5.5).
- **Work per evaluation** is at most `hi + (hi − lo)` back-step and step units, instead of
  `(hi + lo)(hi − lo + 1)/2` (§5.5).
- **The seam:** no new entry. It uses `$_back_step` twice per `range` branch (`lo` literal, and the
  far count from a local) and the encoding's existing `advance` text, bounded by the cursor. That
  is a new caller of an existing field, and `advance`'s `@N` operand comment widens (§5.1a, §5.6).
  `[r2-1106 F1]` SUPERSEDED: the step is a new entry, `$_fwd_step`, and `advance` is untouched.
- **Record vocabulary** (§5.6): one new `VmLocalKind` member, one new `VmSeek` member and a local
  count operand on `VSK_BACKSTEP`. No new `VmKind`. Whether D153's remodel-first ruling covers
  sub-kind members is the manager's call (§13 Q5). The slot's family is the manager's answer-free
  call too (§13 Q6; leaning: the `low` family).
- **Witnesses re-aimed:** W6, W11, W12. New: W13-W16 (§7).
- Owner questions 1 and 2 are ANSWERED (A; the ceiling rides stage 1), and §13 records them.
- **§16c** maps the ruling to every section it changed. **arev.md's pick-up list** is §16c's tail.

## REVISION 2 (review 2026-11-05 r6) — read first

Corrections are marked inline as `[r6 Vn]`. No mechanism changes: §5.1's statements, their order
and §5.1c's traces stand. In summary:

- **The trail is sized for the loop (V1, answer level).** Each `range` candidate leaves one live
  trail entry (`D_i`'s write), and today's cost pass charges the lookbehind a constant 2. A literal
  rev 1 build gives up with `PCREC_ERR_FRAMES` on `(?<=a{1,2})x` / `bax`, where libpcre2 answers
  [2-3]. `vm_cost_look`'s trail term becomes `2 + Σ_range (hi_i − lo_i + 1)` (§5.5, derived from the
  code). §5.1b's table gains a trail column, and §7 gains witness W12. The loop is also a trail
  cycle, so K134's rule puts a trail checkpoint on its back edge (§5.1b).
- **§5.1b's table declares every reader (V2, V4, V5).** The rewrite claim gains a 5th item, the
  negative end-check, which is a SELECTION and not a rewrite. The table gains columns for labels
  (allocated only for `range` branches) and for role texts (which are C comments under
  `-fcomments`). `D_i` is a `SLOT_COUNTER` slot (RULED, V4): no new slot family.
- **Operand meanings (V3).** The back-step and the work charge read `D_i`'s VALUE,
  `(size_t)slot_values[<slot>]`, never the slot index.
- **Accept set (V6, RULED).** pcrec keeps accepting an unbounded repeat of a zero-width body inside
  a lookbehind (`(?<=(?:)*a)x`), which libpcre2 refuses. It is a stated divergence: G1, gate 3 and a
  spec hunk name it.
- **Gates and rows that move (V7, V8, V12).** Gate 1 names its harness (`run_lookaround_diff.sh`).
  Gate 2 names its instrument and the re-pin. S133/S134, S-U4 and S136's branch are listed, and a
  `range` codegen fixture is added.
- **Limits rows in the table's own schema (V9).**
- **Rulings and readers (V10).** Stage 1 deliberately reverses [DD-14.LB]'s ruled refusal. The two
  D27 extracts are re-cut, and the D27-owned corpora get an owner.
- **Doc items (V11, V13-V16).** INTERNAL's second producer; how §5.1 composes with `vm_look`;
  §5.1c's framing sentence; G1's dependency on owner Q2, and the `max_varlookbehind` candidate filed
  at [IFACE-PUSH]; a verbs line in §14.
- **§16b** maps every r6 finding to its section.

Owner question 1 (keep today's bytes by a declared selection, or the loop everywhere plus an abi
event) stays OPEN (§13). Rev 2 states each fix under both answers.

## REVISION 1 (review 2026-11-05 r3)

Corrections are marked inline as `[r3 Fn]`. Rev 0's refuted claims are recorded where they stood,
not edited away. In summary:

- **§5.1 re-sketched (F1).** The retry frame is pushed BEFORE the back-step and saves the CURSOR.
  Each candidate re-steps `d` back from that cursor, and the next branch always starts from it.
  Rev 0's frame saved the candidate, which sent the next branch the wrong cursor. Three libpcre2
  cells (`(?<=a{1,2}|b)x` on `bx` = [1-2], and two more) were nomatch under rev 0's sketch. §5.1c
  hand-executes the new sketch literally on four cells.
- **The fold is a declared selection, not a constant fold (F12).** The one-length emission (today's
  bytes) is SELECTED by the width fact `lo == hi`, a row of a declared two-row emission table
  (§5.1b). The table states the work amount per candidate and the slot allocation. Owner question 1
  is RE-ASKED with this (§13).
- **Two lookbehind limits (F4).** PCRE2's absolute 65535-character branch ceiling joins the 255
  cap. The cap is restated as accept-set POLICY, per the owner's answer: correctness needs no cap
  (§5.2). Each limit gets a `limits.def` row.
- **Stage 2 rewritten (F2, F3, F5).** A reference counts its group's exact [min, max] at both
  ends. Duplicate-name references, any `(?|`, unbounded or recursive groups and self-reference are
  refused. Forward references need DD-14.LB's deferral and a per-group width memo. The acceptance
  table is the ruling lens's (§6). The fixed-group half needs none of stage 1's loop.
- **Gate 1 names D142's stated UTF divergence (F7).** Spec hunks are completed (F6). Witnesses are
  repaired or added: W6 (F8), S136 (F9), W3b (F10), W11 (F1). WD6 is noted (F11).
- **Text fixes.** The consequences of D58 and D153/[VMREC] (F13), the goals and population text
  (F14), R03 as in-body precedent (F15), and the LOCATE × FINISH family with the [ENG-LOOK]
  existence form plus a HELD plan row [LB-EXIST] (F16).
- **§16** maps every finding to its section.

**The decision, in one paragraph.** There is one mechanism. For each top-level branch, in written
order, try CANDIDATE STARTS FARTHEST FIRST. At each candidate, run the branch's body FORWARD through
`vm_emit` and keep it only if it ends exactly at the cursor. This test is the end-check, and it now
backtracks into the body.

B and D are the same mechanism with two different SOURCES of candidate starts:
- B takes every position whose distance from the cursor is inside the branch's width range.
- D takes the accepting positions of a reverse DFA of the branch, run back from the cursor.

So the source is a declared first-match CHOICE ROW (D186), and this is a LOCATE × FINISH instance
(D156) `[r3 F16]`. `range` (B) ships in stage 1 and is the total fallback. `reverse-dfa` (D) is a
HELD row with a written evidence requirement and two prerequisites (§5.4). Its home is the stream's
one reverse `AUTO` kind (roadmap A-REV), hosted in a VM body. Lookbehind is A-REV's first client
(Frank, 2026-11-05).

Today's fixed-width lookbehinds keep their exact bytes because the emitter SELECTS the one-length
emission by the declared width fact `lo == hi`. This is a declared row, not a constant fold
`[r3 F12]` (§5.1b; owner question 1, re-asked).

## 0. Goals

Ranked: the higher goal wins a conflict.

1. **G1 Answers (PCRE2 users porting patterns).**
   - The promise: every lookbehind that libpcre2 10.46 accepts at its default `max_varlookbehind`
     (255), and whose body uses only constructs pcrec implements in a lookbehind, compiles in pcrec
     with the `lookaround` module and answers identically.
   - Out of scope `[r3 F14]`: pcrec refuses callouts, `(?|` and verbs inside a lookbehind today,
     and they stay refused.
   - Measurable: a libpcre2 differential over the generated cell set of §6 has 0 differing answers
     (match, every group, nomatch), outside D142's stated class (§6 gate 1). The accept set stays
     inside PCRE2's: 0 patterns that pcrec compiles and libpcre2 refuses, over the same generator
     plus the boundary cells of both limits, outside the one stated accept-set divergence below.
   - **G1's accept-set clause is false TODAY** `[r3 F4, F14]`. pcrec compiles `(?<=a{65535}b)x` and
     `(?<=(?:a{1000}){66})x`, which libpcre2 refuses (err 187). Stage 1 restores it with the 65535
     ceiling (§5.2). G1 outranks G2, so this refuses patterns that compile today. There are none in
     the population.
   - **That holds at stage 1 only if the ceiling rides stage 1** `[r6 V15]` (owner question 2). If
     the ceiling gets its own row, G1's measurable is false when stage 1 lands, and gate 3's
     ceiling cells move to that row.
   - **The stated accept-set divergence** `[r6 V6, RULED]`. A lookbehind branch containing an
     UNBOUNDED repeat of a body that matches no characters (`(?<=(?:)*a)x`, `(?<=(?:\b)*a)x`,
     `(?<=(?:)+a)x`) is refused by libpcre2 (err 125, at every `max_varlookbehind`). pcrec compiles
     it today as one-length, by design (the zero-width repeat consumes nothing:
     `pcrec_cwmax`'s A_REP arm, src/opt/mrl.c), and keeps accepting it. D26's addendum: accepting
     more than PCRE2 is not a defect. Gate 3 counts the class on its own line, and the spec says so
     (§10). No pattern in the population uses it. Stage 2 inherits the same choice for references
     to such groups. `[vlb2 F9]` The class is a group CONTAINING such a repeat, not only one made
     of it: `((?:)*a)(?<=\1)x` and `(a(?:\b)*)(?<=\1)x` are refused by libpcre2 (err 125) and
     accepted by stage 2 (`vlbrev5_evidence/cells.out`).
   - **`[vlb2 F5]` G1's accept-set clause is false AT HEAD, a second time.** pcrec compiles
     `(a(?1){0})(?<=(?1))x` (and matches `aax` at 1..3), `(?(DEFINE)(?<g>a(?&g){0}))(?<=(?&g))x`,
     `(a(?1)?)(?<=(?1){0}x)y` and `(?<=(?:a+){0}x)y`. libpcre2 refuses each one (err 125)
     (`vlbrev5_evidence/pcrec_head.out`, `cells*.out`). The cause is one fact: pcrec's
     boundedness is ARITHMETIC (a repeat of maximum 0 contributes 0, whatever it holds), and
     PCRE2's is LEXICAL. Gate 3's generator never emitted the shape. It is a known issue (row
     drafted in the lane report), and stage 2's lexical bound fixes both the call side and the
     direct side (§6.2.1). The fix refuses patterns that compile today: a G1-over-G2 exception,
     like the 65535 ceiling. The build counts them in the corpus (gate 2's manifest; 0 expected).
   - **`[vlb3 G1]` The same class, more members, and one exception.** pcrec at HEAD also compiles
     `((?<=x(?:\1){0})a)`, `(?J)(?<n>a)(?<n>b)?(?<=x(?:\k<n>){0})y` and `(?<=(?:\1+){0}x)(b)y`, which
     libpcre2 refuses (err 125); stage 2's lexical rule refuses them too
     (`vlbrev51_evidence/cells51.out`, `pcrec_head51.out`). The exception is `(?(DEFINE)...)`:
     libpcre2 SKIPS a DEFINE body where it checks a `{0}` body (`(?<=a(?(DEFINE)(?<g>b+)))x` ACCEPT,
     lb 1; `(?<=a(?:b+){0})x` REJECT 125). pcrec builds both as `A_REP{0,0}`, so stage 2 marks the
     DEFINE node (§6.2.1) and keeps every DEFINE-bearing lookbehind that compiles today compiling.
     The mark also closes a HEAD divergence the other way: pcrec refuses `((?<=x(?(DEFINE)(?1)))a)`,
     which libpcre2 accepts (lb 1).
   - **`[vlb3 G4]` A second STATED accept-set divergence (manager ruling G4: state it).** libpcre2
     applies its 65535 ceiling to each `{0}` body on its own (lexically, per body, not summed:
     `(?<=(?:a{30000}b{35536}){0}x)y` REJECT 187, `(?<=(?:a{30000}){0}(?:b{30000}){0}(?:c{30000}){0}x)y`
     ACCEPT). pcrec's ceiling reads the length, where a `{0}` body counts 0. So pcrec accepts
     `(?<=(?:a{30000}b{35536}){0}x)y` and `(a{40000}b{40000})(?<=\1{0}x)y` (both compile at HEAD)
     and, after stage 2, `(a(?:b{40000}c{40000}){0})(?<=\1)x` (HEAD refuses it by rule 0, so this
     one is a NEW pcrec-only accept). libpcre2 refuses all three (err 187). It needs a `{0}` body
     longer than 65535 characters (memory pcrec-ninety-percent). Gate 3 counts the class on its own
     line, and the spec states it (§6.2.8). Closing it would take a per-row "largest `{0}` body"
     value (a max, not a sum): an unlock with its trigger in §16f.
   - **`[vlb4 RDY-3]` A lookbehind nested in a LOOKAHEAD closes a cycle.** libpcre2 meets a
     lookbehind written inside a lookahead (either polarity, at any depth) when it measures the
     lookbehind that reaches that lookahead. It never follows the lookahead's own references or
     calls. Rev 5.1's re-entry walk skipped lookahead bodies whole, so it would have COMPILED
     `((?=(?<=\2)))(a(?=(?<=\1)))` (libpcre2 125 @4), a new pcrec-only accept. Rev 5.2's walk meets
     those lookbehinds (§6.2.1), so stage 2 refuses it. **The call twin is a HEAD divergence:**
     `((?=(?<=(?2))))(a(?=(?<=(?1))))` compiles at HEAD, because K127's walk does not descend
     into the lookahead. Its matcher answers no match on `a` and GIVES UP (`frames`, rc 3) on
     `aa` (`vlbrev52_evidence/k_calltwin_run.out`), where libpcre2 refuses the pattern (125 @4).
     It is a known_issues row (drafted in the lane report), closed by V1.
   - **`[vlb4]` A PCRE2 bug, followed by the standard: a lookbehind in a DEFINE inside another
     lookbehind.** libpcre2 10.46 never measures a lookbehind written inside a `(?(DEFINE)...)`
     body that sits on another lookbehind's length path. Its length check skips the DEFINE, and
     its pattern scan jumps over the outer lookbehind (pcre2-reader note `lookbehind_check_order`).
     So it ACCEPTS `(?<=a(?(DEFINE)(?<=b+)))x` (lb 1), and through a call it answers wrongly:
     `(?<=a(?(DEFINE)(?<g>(?<=b+))))x(?&g)` matches `axb` at [1-2), although no `b` precedes the
     call's position (`cells52_definelb.out`). pcrec refuses both at HEAD (the unbounded
     sentence) and keeps refusing them: every lookbehind is judged (§6.2.2; memory
     pcrec-compatible-unless-pcre2-bug). This is a REFUSE-side divergence from G1's promise.
     The spec states it (§6.2.8), and an upstream issue is drafted in the lane report. It is
     not a stage-2 change.
2. **G2 Stability (callers with today's artifacts).**
   - The promise: no pattern that compiles today changes bytes. The one exception is G1's ceiling.
     `[vlb2 F5]` Stage 2 adds a second refusal-only exception: the lexical-bound class of §0 G1
     (an unbounded construct or a recursive group hidden under `{0}`). Refusing moves no compiled
     bytes. `[vlb2 F3]` Stage 2 moves no byte of any artifact that compiles today, inside or
     outside a lookbehind, because the reference width is read only by the lookbehind rule
     (§6.2.3).
     `[vlb3 G1, G11]` That includes artifacts with a DEFINE (the mark is not emitted) and artifacts
     with calls (the published `minw`/`cwmax` keep their values when their loops fold into one).
     `[vlb4 RDY-3, DC-7]` A third refusal-only exception: the lookahead-nested call cycle
     (`((?=(?<=(?2))))(a(?=(?<=(?1))))`, the K-row's class) compiles at HEAD and is refused by
     V1. The build counts it in the corpus with the lexical-bound class (gate 2; 0 expected).
   - Measurable: the identity gate over every corpus artifact containing a lookbehind shows 0 bytes
     differ.
   - This holds only if owner question 1 is answered "keep the bytes" (§13). That question must be
     closed before the build go `[r3 F14]`. `[r2-1106 F9]` CLOSED: answered (A), 2026-11-06.
3. **G3 One mechanism (maintainers, Frank's general-mechanisms rule).**
   - The promise: one candidate loop, and fixed width is its one-length case. The one-length bytes
     are a declared emission row selected by the width fact (§5.1b) `[r3 F12]`, not a second
     mechanism, and the stream ratchet does not grow. (Rev 0 said "no parallel path" with no
     qualifier; the review showed the bytes need a selection.)
   - Measurable: stage 1 adds no new row to `docs/design/stream/roadmap.md` §5's inventory. The
     refusal arm for bounded bodies is deleted: the deleted special case is the benefit.
4. **G4 Bounded cost (every caller).**
   - Body runs: a lookbehind evaluation runs a branch's body at most (hi − lo + 1) times.
     `[r-cursor]` The loop's own charge per evaluation is at most `hi + (hi − lo)` units: the two
     back-steps once, then one unit per one-character step (§5.5). Rev 2 charged `d` per candidate.
   - Frames: at most ONE LOOP FRAME per branch is live `[r3 F14]`. A non-atomic `(?<*` also
     leaves the body's own choice points live, as today.
   - Trail `[r-cursor]`: ONE lookbehind-owned entry per `range` branch per evaluation (its `LO_i`
     write), beside today's two, whatever `hi − lo` is. The cost pass charges exactly that (§5.5).
     Rev 2's `hi_i − lo_i + 1` per branch `[r6 V1]` is retired with the counter it counted.
   - Compile time: no blow-up. Per site there is one body copy per branch, as today, plus a
     constant number of records.
   - Measurable: the work charge in the emitted text. `[r-cursor]` A varying branch's emission is
     within **one slot, one local and about 20 emitted C lines** of the same branch made
     one-length. `[r2-1106 F1]` The forward step is one call line under both encodings; the
     `$_fwd_step` definition (about five code lines, its doc halves only under `-fcomments`) comes
     once per artifact, ahead of the program, as `$_back_step`'s does. Rev 3 said "under UTF-8, the
     encoding's step adds two more lines"; the spliced text was about eight. Rev 1's "8 lines" bound
     `[r3 F14]` was the counter shape's. A trail checkpoint appears on the loop's back edge only
     where the body itself writes the trail. Where one does, K134's helpers come once per artifact:
     38 lines measured on an existing checkpoint artifact (`vlbrev2_evidence/premise.out`). The
     per-branch figure is an UNMEASURED design bound, checked from the emitted text at build.
5. **G5 Speed where measured (later, D).**
   - The `reverse-dfa` source ships only where per-regime evidence shows no regime slower than
     `range` beyond noise (the D186 choice bar).

**Non-goals.**
- A reverse VM (Frank, 2026-11-05: "I'm certainly not going to try a reverse vm just for this").
- Speed of variable lookbehind beyond the loop in stage 1 (one bench pattern uses it).
- Exposing the 255 cap as a setting: owner ruling, deferred to [IFACE-PUSH]. That row now carries
  it as a dated CANDIDATE line in its long-form body,
  `docs/design/plan_row_bodies/IFACE-PUSH.md` `[r6 V15]`.
- Lookaround inside the DFA engine ([ENG-LOOK]).
- `\K` inside a lookaround: both libraries refuse it (err 199).
- Unbounded lookbehind. Its reason is restated `[r3 F16]`: PCRE2 refusing it (err 125) is the
  weakest argument after D26's addendum. The real reasons are zero demand and the `range` row's
  O(n³) worst case without an automaton filter. It is filed HELD as [LB-EXIST] (§5.4), with the
  trigger "a real pattern needs it".

## 1. Premise, verified on this branch

Rev 0 (`vlbdesign_evidence/premise.txt`, `build/pcrec --features all` at `4e35534af`):
- `(?<=a|bc)x` compiles.
- `(?<=a{1,3})b` is refused, with "variable-length lookbehind is not implemented ... (this one can
  match 1..3 characters)".

Rev 1 premise test (`vlbrev1_evidence/premise.out`, libpcre2 10.46): F1's three cells match in
libpcre2, so rev 0's sketch was wrong where the review says it was:

| pattern | subject | libpcre2 |
|---|---|---|
| `(?<=a{1,2}\|b)x` | `bx` | [1-2] |
| `(?<=a{2,3}\|b)x` | `bx` | [1-2] |
| `(?<=a{1,2}\|bc)x` | `bcx` | [2-3] |

The code facts rev 1 adds were READ at main `2056360d7`:
- `vm_look_behind_branch`'s prologue order in `src/gen/emit_vm.c`: guard, NEXT-BRANCH push at the
  cursor, `vm_work(k)`, `VSK_BACKSTEP`, sentinel.
- `VSK_BACKSTEP` renders a literal count (`vm_r_seek`, src/gen/vm_stmt.c), while `VK_SEEK` already
  carries a `slotx` operand.
- The seam's `$_back_step` takes a run-time `size_t k` in both encodings (src/enc/enc_byte.c,
  src/enc/enc_utf8.c).

The STOP RULE was not triggered: every fix is sound in text.

## 2. Semantics to reproduce (new cells only; vlbinv §1 has the rest)

All MEASURED with libpcre2 10.46. Rev 0's cells are in `vlbdesign_evidence/d_match.out`,
`d_utf.out`, `w_match.out` and `startpos.out`. Rev 1's are in `vlbrev1_evidence/cells.out`.

- **Atomic and possessive parts SHRINK the body's set of strings.** So a machine built over the body
  with the atomicity dropped is a SUPERSET.
  - `(?<=(?>a|ab)b)x` on `abbx` is nomatch; the non-atomic `(?<=(?:a|ab)b)x` matches (3,4).
  - `(?<=a{1,2}+a)x` on `aax` is nomatch where `(?<=a{1,2}a)x` matches.
  - The negative forms flip: `(?<!(?>a|ab)b)x` on `abbx` matches.
- **Context before the candidate start is read.**
  - `(?<=\ba{1,2})x` matches on ` aax`, not on `aaax` or `baax`.
  - `(?<=^a{0,2})x` matches on `aax`, not on `aaax`.
  - These are byte-mode facts at startpos 0. Under `PCRE2_UTF` with startpos > 0, see the D142
    bullet below `[r3 F7]`.
- **A nested lookahead may look past the cursor**: `(?<=a{1,2}(?=xy))x` matches on `aaxy`, not on
  `aaxz`.
- **Non-atomic retry walks every viable length, gaps included**: `(?<*(a|aaa))c\1` on `aaaca` is
  (3,5) g1=(2,3), trying length 3 first, then length 1. The atomic `(?<=` form is nomatch.
- **Branch order beats length.**
  - `(?<=(ab)|(b{1,2}))c` on `abbc` is g2=(1,3): branch 1 fails, branch 2 matches at its longest.
  - `(?<=(a)|(aa))c` on `aac` is g1=(1,2): branch 1 wins though branch 2 is longer.
- **The next branch starts from the cursor, after a varying branch** `[r3 F1]`:
  - `(?<=a{1,2}|b)x` on `bx` is [1-2]: branch 1 exhausts its candidates.
  - `(?<=a{2,3}|b)x` on `bx` is [1-2]: too little subject for branch 1's minimum.
  - `(?<=a{1,2}|bc)x` on `bcx` is [2-3]: branch 1 exhausts at length 1, and branch 2 needs 2.
- **Before `startpos`**: from offset 2, `(?<=a{1,2})b` on `aab` is (2,3) and `(?<!a{1,2})b` is
  nomatch.
- **UTF-8 counts characters.**
  - `(?<=(é{1,2}))x` on `aééx` (UTF) is (5,6) g1=(1,5).
  - `(?<=(é{1,2}))x` on `éx` is [2-3,0-2] `[r3 F8]`. Fewer characters than `hi` precede the
    cursor, but at least `hi` bytes do.
- **The end-check's witnesses.**
  - `(?<=a{1,2})x` on `abx` is nomatch: at length 2 the body ends at 1, not 2.
  - `(?<!ab?)x` on `acx` matches (2,3): length 2's body ends early, and length 1 fails.
- **The body backtracks into its trailing greedy quantifier** `[r3 F10]`:
  - `(?<=a{1,2})a` on `aaa` is [1-2][2-3]. At cursor 1, `a{1,2}` from 0 takes two characters and
    must give one back.
  - `(?<!a{1,2})a` on `aaa` is [0-1].
- **D142's stated UTF divergence (not new semantics)** `[r3 F7]`:
  - `(?<=\ba{1,2})x` on `baax` from offset 3 is nomatch in byte mode and [3-4] under `PCRE2_UTF`.
    libpcre2 clips backward reads at `startpos − LB`; pcrec deliberately does not (D142 item 3,
    `match_api.md` §9.4¶8).
  - The fixed twin `(?<=\baa)x` diverges the same way today.
  - A varying body widens the exposed set. Any candidate at distance `hi` whose `\b`, `\B` or
    nested lookbehind reads one character further is exposed.

## 3. The two candidates, side by side

**B, the step-back loop** (vlbinv §3; `lookaround_design.md` §2.5's sketch). For each branch, the
candidate starts are the positions `lo..hi` characters before the cursor, farthest first. They are
clamped by the subject start: absolute, never `startpos` (S135). Each candidate is tried in three
steps: back-step, forward body, end-check. A failure resumes the next candidate through a retry
frame, then the next branch.

**D, reverse DFA then forward VM** (owner addendum).
- A reverse DFA of the branch runs back from the cursor, at most the branch's width. It gives the
  positions where the branch can start.
- The farthest is tried first: one forward anchored VM run from it, required to end at the cursor,
  sets the captures.
- The addendum proposed that capture-free and negative lookbehinds need the DFA only.

| vetting item | B (range source) | D (reverse-dfa source) |
|---|---|---|
| **order** (branch, then longest) | The loop's order, by construction. | Per-branch machines work: the farthest accept IS the longest step-back, the output today's reverse block already records (`emit_reverse_block`: the smallest accepting position). One machine for all branches needs priority tags (`alt_dispatch_study.md` (c)). The union without tags is WRONG: `(?<=(a)\|(aa))c` on `aac`. |
| **non-atomic retry** | The retry frame stays live; the next candidate is one character nearer. | Needs EVERY accepting start in order ([LANDWALK-ALLACC]'s output, "every accepting start ascending" = farthest first). Two forms: a re-walk from the cursor to the last tried start (stateless, O(width) per retry), or a 255-bit set per evaluation (frame storage). Re-walk recommended: retries happen only on a non-atomic form whose follow fails. |
| **captures inside** | Trail rewind per failed candidate, as today. | The forward VM run sets them; the DFA cannot. |
| **atomic / possessive inside** | `vm_emit` as today. | The machine is a SUPERSET (`Nfa.erased` & `NFA_ERASED_ATOMIC`, src/ir/nfa.c `compile_ast`'s A_ATOMIC arm), so its accepts are candidates to CONFIRM, never answers. Witness: §2 row 1. |
| **nested lookaround** | `vm_emit` as today. | Erased (`NFA_ERASED_LOOK`): a superset, confirmed by the VM. A lookahead can read past the cursor (§2). |
| **capture-free, negative "DFA only"** | n/a | TRUE only where the machine is EXACT (`erased == 0`) and the body has no observable side effect. Otherwise the DFA is a sound FILTER for both polarities (no accept in the superset means none in the truth), never the answer. pcrec refuses callouts in a lookbehind today (`pattern_language.md` §7.11¶3), so the side-effect conjunct guards a refused construct. It is kept as a fact for the day callouts are admitted there `[r3 F14]`. |
| **backreference inside** (stage 2) | The group's exact width at both ends; DD-14.LB's deferral for references not yet parsed; refusals (§6 stage 2) `[r3 F2, F5]`. (Rev 0: "needs only a width": refuted.) `[vlb2 F1]` The width is the group's row of one group width column, read through the lookbehind-scoped walk; the refusals are one lexical bound plus re-entry (§6.2). | No machine: the NFA builder has no lowering for `A_BREF` (src/ir/nfa.c, `compile_ast`'s A_BREF arm, "NO MACHINE"). The row declines and `range` serves. |
| **`\K` inside** | Refused by both libraries (err 199), unchanged. | Same. |
| **UTF-8** | `[r-cursor]` The nearest start is `lo` characters back; the far step's count is clamped to `min(hi − lo, LO)`, an upper bound (bytes ≥ characters). A far step that returns the seam's sentinel is retried one shorter, once per evaluation. Each later candidate is one character nearer, by the encoding's own forward step bounded at the cursor. The EXISTING `$_back_step` entry; `[r2-1106 F1]` the forward step is a new entry, `$_fwd_step` (rev 3 said "the `advance` text, so no new seam entry") (§5.1, §5.1a, §5.6; `[r3 F13]`). | Byte machine over UTF-8. Accepts fall on character boundaries for valid input. The 255 cap is a compile-time character count, so no run-time count is needed. |
| **start of subject** | The clamp, absolute. | The walk's floor is 0, not `search_from` (the landmark walk's floor, `dfa_dir_landmark`'s `at_bound`): §4 G3. |
| **context at the start** (`\b`, `^`) | The forward body reads it. | The reverse machine's views at the floor, as the RECOVER pass reads them (`rx_reverse_accepts_class`, an emitted name). |
| **budgets / give-ups** | `[r-cursor]` The two back-steps charged once per evaluation, then 1 per candidate step (§5.5). Frames are visible to D42's bound. | Fewer body runs, so fewer give-ups: a ONE-WAY give-up change, which [GIVEUP-DIFF] must cover before the row ships. |
| **machine size per site** (proxy, `revdfa_sizes.tsv`) | None. | Bench body `\bnot\s{1,3}(?:\w{1,12}\s{1,3}){0,3}`: ~61 states × 6 classes. `(?:a\|bc)`: 3 × 4. `a{1,255}`: ~257 × 3. `é{1,255}`: ~511 × 3 (byte). |
| **compile cost** | None beyond today. | One optional subset construction per variable branch, under its own state cap with the subset budget restored (`revend_build_one`'s shape, src/core/compile.c). |
| **host in a VM artifact** | VM record kinds that exist today: `VK_BRANCH`, `VK_PUSH`, `VK_SEEK`, `VK_SET` (TRAILED: `LO_i` must be restored by a pop), `VK_LSET` (the far count `K_i`, untrailed, dead before the first push), `VK_WORK`. `[r3 F13]`: rev 0 used `VK_LSET` for the LOOP slot, which is wrong. `[r-cursor]` Two new sub-kind members, one `VmSeek` and one `VmLocalKind`, and no new kind (§5.6). | No record kind runs an automaton (`VmKind`, src/gen/vm_stmt.h); see §4 G5. |
| **speed, short bodies** (every population row but the `1..255` cap pin: widths ≤ 3, four rows with minimum 0) `[r3 F14]` | ≤ 3 tiny body runs. | A walk of ≤ 3 bytes plus one run, plus tables. No expected win (INFERRED). |
| **speed, the bench pattern** (negative, 4..51) | Up to 48 candidates per evaluation, but each fails at the body's first byte unless it is `n`. | One walk of ≤ 51 bytes. INFERRED small difference, since the lookbehind is evaluated only where `\bavailable\b` can follow. |
| **stream ratchet** | Adds no parallel mechanism. | If built now, a reverse walk inside the VM body would be a new hand-written walk beside R03/R10 (roadmap §5). D185's ratchet rejects it unless it IS the reverse `AUTO` kind. |

**What the table shows.** D needs B's finisher on every body it cannot answer alone: captures,
atomic parts, nested lookaround and backreferences. Callouts are not on this list, since pcrec
refuses them here `[r3 F14]`. D's finisher is exactly B's per-candidate step: back-step to a
position, run forward, end-check. So B is not a parallel path to D. It is D's second half plus the
trivial candidate source. D's own contribution is the candidate filter (fewer body runs) and, on
exact side-effect-free bodies, an existence answer with no VM run.

## 4. Is D a second client of the landmark walk?

**Not of the walk as it stands. Yes of its parts. And its true home is the reverse `AUTO` kind.**

**The family** `[r3 F16]`.
- The candidate-source row is a LOCATE × FINISH instance (D156, `docs/design/locate_finish.md`):
  - `range` is the trivial LOCATE: every position in a window of `[lo, hi]` characters before the
    cursor.
  - `reverse-dfa` is a reverse LOCATE.
  - §5.1's back-step + forward body + end-check is an anchored FINISH with a REQUIRED end.
- The per-branch width range `[lo_i, hi_i]` is the RANGED sibling of the landmark walk's fixed
  K-back distance. A one-length range IS a K-back: roadmap P-d asks "whether FIND takes the landmark
  and K-back position as operands".
- So D's later home is a row in an existing family, with D156's vocabulary (finisher route, give-up
  posture through [GIVEUP-DIFF]), not a new mechanism.
- The general EXISTENCE form is [ENG-LOOK]'s forward `Σ*·L` machine. It is a third candidate-source
  or filter row (§5.4).

**The walk today (D184).**
- `emit_landmark_walk` (src/gen/emit_dfa.c) is the body of the LOCATE row `landmark-walk`. It is
  registered for the DFA route only (`.u.locate.emit = { [CAND_ROUTE_DFA] = emit_landmark_walk }`)
  and emitted into the DFA artifact's search entry.
- Its machine is a Job singleton: `Job.lmnfa`/`Job.lmdfa`, built once by `lmwalk_build` in
  src/core/compile.c from the cut `PcrecLmwalk.pl` that `lmwalk_conj[]` chose (src/gen/lmwalk.c).
- Its admission is about landmark soundness (`exclusion`: P never consumes a byte of L), which has
  no meaning for a lookbehind.
- Its finisher is the anchored DFA `Job.adfa` (`dfa_dir_lmverify`), not a VM.

So D cannot call the walk. What D shares is what the walk is MADE of:

| part | where | reusable by D as is? |
|---|---|---|
| reverse NFA of an AST subtree | `pcrec_build_nfa(cx, ast, nfa, true, ...)` (src/ir/nfa.c), used by `lmwalk_build` on the cut | Yes: the lookbehind branch is a subtree. |
| optional machine build with its own cap, budget restored | `revend_build_one` (src/core/compile.c) | Yes. It is static today; this would be one more call site. |
| exactness as a recorded fact | `Nfa.erased` (internal.h, `NFA_ERASED_*`) | Yes: it is D's "answer vs filter" fact. |
| the reverse scan renderer | `emit_reverse_block` → `emit_scan_loop` over a `DfaForm` (src/gen/emit_dfa.c). Its callers are RECOVER's pass, the rev-end walk and the landmark walk. | Yes in kind, but needs G2-G4 below. |
| the walk's direction strings | `struct DfaDir` (`statev`, `posv`, `recv`, `at_bound`, `seed_cond`, ...), one `static const` per direction (`dfa_dir_landmark`) | Needs G3. |
| the farthest-accept output | `match_start_position` = the smallest accepting position | Yes: it is the longest step-back. |

**What would have to be generalized.** Each item is already named somewhere; none is built.

- **G1 machine per site.** `Job.lmdfa` is one machine per artifact. D needs one machine (or one
  tagged machine) per variable lookbehind branch, keyed by the `A_LOOK` node. Roadmap A-REV's "one
  reverse `AUTO` kind" is where this becomes an operand rather than a Job field.
- **G2 floor and seed as operands.** The landmark walk floors at `search_from` and seeds one past a
  hit. A lookbehind floors at 0 (S135's lesson: never `startpos`) and seeds at the VM cursor.
  `DfaDir.at_bound` and the caller's seed already carry both as strings; they become operands.
- **G3 names per instance.** `DfaDir`s are file-scope constants, and `emit_reverse_block`'s comment
  says "the names stay RECOVER's spellings: the one caller that would need others (rev-inner, D151)
  is filed". Two lookbehinds in one artifact need two name sets.
- **G4 the exits.** Today there is one: the farthest accept. D needs three:
  - farthest (atomic);
  - every accept, farthest first ([LANDWALK-ALLACC]);
  - existence (exact negative or capture-free bodies), which may stop at the first accept.

  These are three of the manifesto's declared automaton exits (manifesto §2: "commit to one end,
  enumerate ends in preference order, act as a gate, test existence, or report a tagged end").
- **G5 hosting in a VM body.**
  - The VM body is written only by typed records (D182).
  - There is an in-body precedent for a REVERSE CURSOR between choice points `[r3 F15]`: R03's
    backward walk renders through `VK_CONSUME_BACK` (src/gen/vm_stmt.h), emitted by `vm_revdet_rep`
    over `revdet.c`'s reversed AST. So a backward cursor written by records is not new.
  - What is new is an AUTOMATON (table-driven) step there, and `VmKind` has no automaton kind.
  - The precedent for DFA TEXT in a VM artifact is the hybrid prefilter (`pcrec_emit_dfa_engine`
    emitted with `static` storage as a separate part, called from the search loop; src/gen/emit_vm.c's
    entry shape `.hybrid`). It is outside the matcher body.
  - D sits INSIDE the body, between choice points. So it needs either a record kind (the reverse
    `AUTO` kind generalizing R03's in-body walk) or a per-site static helper part called from an
    expression record. Either is a new crossing between the VM body and DFA text. That is exactly
    the question of roadmap A-REV and [LANDWALK-VM] (the walk with a VM finisher, "the VM hat").
- **G6 the finisher on the VM route.** The walk's finisher is the anchored DFA. D's is the VM body
  with the end-check, which is B's per-candidate step. B builds it.

**Why not now.**
- Building G1-G5 for this one row, ahead of roadmap A-REV's P-d step, would add a third hand-written
  reverse walk beside R03 (`revdet.c`) and R10 (`emit_landmark_walk`). P-d is the landmark walk as
  records, with prerequisites P-b and [VMREC] (b). D185's ratchet rejects such a walk.
- There is no measured need (§3's speed rows, D77).
- Built after A-REV, D is the reverse `AUTO` kind's first VM-hosted client, with
  [LANDWALK-ALLACC]'s enumerate exit, and it costs one choice row.
- R03 already shows the record shape for a backward cursor. That is consistent with the owner's
  "no reverse VM": R03 is a restricted reverse walk over a mirrored AST, not a reverse VM
  `[r3 F15]`.

## 5. The mechanism

### 5.1 One branch, candidate starts farthest first `[r3 F1: re-sketched]` `[r-cursor: re-spelled]`

Per top-level branch `i`, with character range `[lo_i, hi_i]` from `pcrec_cwmin`/`pcrec_cwmax` (an
EXACT range, §5.2), in written order. `POS` is the lookbehind's position slot, which the entry
records (today's `pslot`). `L_b(m)` for the last branch means `rx_fail`. `[r-cursor]` The loop owns
two values per `range` branch:
- `LO_i`, the NEAREST candidate start (`lo_i` characters back). It is a matcher slot written by
  `VK_SET`, so it is TRAILED, and it is written ONCE per evaluation (§5.1b: the slot family).
- `K_i`, the far step's character count. It is an untrailed matcher local written by `VK_LSET`. It
  is read only before the loop's first push, so no frame ever needs it restored.

The candidate start itself is not stored anywhere but `scan_position` and the retry frame's own
position field. That is the cursor rung's discipline (`vm_cursor_rep`'s header: "the cursor is a
plain local; the resume frame's own `pos` field is its save point ... written once per loop ENTRY,
so the mechanism designed to avoid per-iteration trail entries does not quietly reintroduce one").
`[r-cursor: PREMISE, read]` That rung's frame saves the span cursor (`VPOS_SPAN`). Its retreat
re-seeds from the popped position and steps one stride. Its one trailed slot, the low-water mark,
is written once per entry, and the reach test reads it after every retreat. The lookbehind loop is
the same three parts, mirrored: the frame saves the candidate start, a retry steps one character
nearer, and the trailed `LO_i` is the bound the step tests against.

**How it composes with `vm_look` `[r6 V13]`.** The branch chain sits inside today's `vm_look`
wiring, unchanged (src/gen/emit_vm.c):
- the assertion's mark and `POS` writes come first;
- the negative form's `L_neg_ok` frame is pushed below every `L_adv_i` frame;
- `L_ok` is today's success label, where the atomic and negative forms cut to the mark;
- the last branch's exhaustion is `rx_fail`, which on the negative form pops `L_neg_ok`.

The literal interpreter of review r6 imported exactly this wiring and got 0 differences.

```
L_b_i:    if (scan_position < lo_i) goto L_b_(i+1)       // guard; not emitted when lo_i == 0
          RX_CHARGE_WORK(lo_i)                            // not emitted when lo_i == 0
          scan_position = $_back_step(subject, subject_length, scan_position, lo_i)
                                                          // VSK_BACKSTEP, the literal lo_i
          if (scan_position == $_BACK_STEP_NONE) goto L_n_i
                                                          // fewer than lo_i characters precede
                                                          //   (UTF-8 only; dead under byte)
          RX_SET(LO_i, scan_position)                     // VK_SET: the NEAREST start, trailed,
                                                          //   once per evaluation
          K_i = min(hi_i - lo_i, scan_position)           // VK_LSET: exact (byte), an upper
                                                          //   bound (UTF-8)
L_far_i:  RX_CHARGE_WORK(K_i)
          scan_position = $_back_step(subject, subject_length, scan_position, K_i)
                                                          // VSK_BACKSTEP, count from the local
          if (scan_position != $_BACK_STEP_NONE) goto L_try_i
          scan_position = (size_t)slot_values[LO_i]       // VSK_RESTORE    } the far retry:
          K_i = K_i - 1                                   // VK_LSET        } UTF-8 only, dead
          goto L_far_i                                    //                } under byte
L_try_i:  RX_PUSH(&&L_adv_i, scan_position)               // the retry frame saves the CANDIDATE
          goto L_body_i
L_body_i: <B_i forward, vm_emit unchanged>  -> L_end_i
L_end_i:  if (scan_position != (size_t)slot_values[POS]) goto rx_fail
                                                          // decline: backtracks into B_i, then
                                                          //   L_adv_i
          goto L_ok
L_adv_i:  // reached ONLY by popping L_try_i's frame: scan_position = that candidate's start
          if (scan_position == (size_t)slot_values[LO_i]) goto L_n_i
                                                          // the nearest start was tried: exhausted
          scan_position = $_fwd_step(subject, (size_t)slot_values[POS], scan_position)
                                                          // VSK_STEP_CHAR [r2-1106 F1]: the seam
                                                          //   entry, one character nearer, never
                                                          //   past the cursor (byte: `pos + 1`)
          RX_CHARGE_WORK(1)
          goto L_try_i
L_n_i:    scan_position = (size_t)slot_values[POS]        // VSK_RESTORE: back to the cursor
          goto L_b_(i+1)                                  // the LAST branch: `goto rx_fail` alone
```

**Properties of the sketch** `[r-cursor]`:
- **Same candidates, same order, same body runs, same end-check as rev 2.** The candidates are
  `$_back_step(POS, d)` for `d` from the farthest reachable down to `lo_i`, farthest first. Rev 2
  stepped `d` characters back from the cursor once per candidate. This loop steps back once and
  then forward. §5.1a shows the two sequences are equal on every input. Each candidate runs `B_i`
  from the same start and state, so the answers are rev 2's.
- **Every way out of branch `i` leaves `scan_position` at the cursor**, as rev 2 required. The guard
  moves nothing. The two exits through `L_n_i` (`LO_i`'s sentinel, exhaustion) restore it from
  `POS`, which is trailed and holds this evaluation's cursor (the next bullet). So `L_b_(i+1)` needs
  no re-read. Rev 2 kept this invariant through the frame. This loop keeps it with one restore,
  which is not emitted on the last branch: there `rx_fail` pops a frame that restores its own
  position.
- **Trail.** `LO_i` is written once, BEFORE the first push. So every frame of the loop has its trail
  mark above `LO_i`'s entry. A pop inside the evaluation never rewinds `LO_i`, and a pop below the
  assertion (an outer backtrack) restores the older evaluation's value. That is the cursor rung's
  reason for trailing its low-water mark. `[r2-1106 F2]` The trail is NECESSARY, not a discipline
  kept for its own sake. An older evaluation's `L_adv_i` frame can stay live (a non-atomic form)
  while a NEWER evaluation of the same site runs at an EARLIER cursor: backtracking into a
  non-atomic lookahead's `.*` re-evaluates the lookbehind nearer the subject start. Untrailed, that
  evaluation's `LO_i` survives the pops back to the older frame, whose candidates are then past
  the stale bound: the exhaustion test never fires and the step runs past the cursor. W-low's cell
  (§7) is exactly this. The body's own writes sit above the frame's mark and are
  rewound at each pop. So the loop adds ONE live entry per `range` branch tried, whatever
  `hi_i − lo_i` is. An exhausted branch's entry stays live while the next branch runs. §5.5 sizes
  this.
- **`K_i` is untrailed, safely.** It is written and read only between `L_b_i` and the first push,
  which is straight-line code with no choice point or call. No pop ever lands where `K_i` is read,
  so no frame needs it.
- **Atomic forms** cut every frame at `L_ok` (`vm_cut`, unchanged).
- **Non-atomic forms** leave `L_adv_i`'s frame live, which IS PCRE2's measured retry-shorter
  behaviour. A pop from the follow lands at `L_adv_i` with that candidate's start, and with `LO_i`
  and `POS` as this evaluation wrote them.
- **The last branch** sends its exhaustion to `rx_fail`, as today.

**The UTF-8 far step `[r3 F13]` `[r-cursor]`.**
- `K_i`'s first value is `min(hi_i − lo_i, LO_i)`. That is exact under the byte encoding (so the
  first far step never returns the sentinel, and the retry is dead code, as today's sentinel is). It
  is an upper bound under UTF-8, because a character is at least one byte. Rev 2 clamped with
  `min(hi_i, cursor)`. Counting from `LO_i` saves `lo_i` steps per try.
- Where the far step returns `$_BACK_STEP_NONE`, the count drops by one and the step is retried
  from `LO_i`. This is rev 2's sentinel retry, run before the first candidate instead of as
  candidates. It terminates: `$_back_step(·, 0)` never returns the sentinel.
- The back-steps go through the EXISTING seam entry. Its C signature already takes `size_t k` in
  both encodings. So:
  - no new BACK-step entry is introduced;
  - the [M5-SEAM] per-site count is TWO back-step calls per `range` branch (the `lo_i` step and the
    far step), one per `one-length` branch as today (§7 S133/S134);
  - `[r2-1106 F1]` the one-character FORWARD step is a new entry, `$_fwd_step` (§5.6), one call
    per `range` branch. Rev 3 spliced the existing `advance` text (enc.h, K49) instead; that
    splice is withdrawn. Like `$_back_step` in [M6.6.2] wave D, the new entry is one enumerator
    and one row per backend: no field of `PcrecEncEntry`, no signature of the seam's functions and
    no line of the third-encoding recipe changes.
- Rev 0 left two spellings open: a loop of one-character steps, or a new `back_step_upto` entry.
  Rev 1 retired both. Rev 3 keeps them retired. `back_step_upto` would replace the far retry with one
  call, and it is filed as a measured-trigger candidate in §5.5. A new entry would need a measured
  reason (D77), plus the D58 contract change in the same commit. (`$_fwd_step` is not that entry: it
  replaces no loop and changes no contract; it is the step's home, ruled for the reasons of §5.6.)

**What rev 3 removed from rev 2's sketch** (it is in git at main `7feb7d641`, §5.1): the `D_i` slot
and its two write sites, the per-candidate back-step with its count rendered from a slot (V3), the
per-candidate `RX_CHARGE_WORK(D_i)`, and the sentinel's per-candidate pop. What it added: `LO_i`,
`K_i`, the far retry, `L_adv_i`'s exhaustion test against `LO_i`, the one-character step and
`L_n_i`'s restore. Rev 4 changes the step's SPELLING only (a call of `$_fwd_step` for the spliced
`advance` text); its result is the same position on every input (§5.1a).

### 5.1a Totality: is the cursor shape sound for every body? `[r-cursor]` (new)

The owner's rule asks whether the shape is ALWAYS sound, else for a declared table. The answer is
always. The argument has three parts: the candidates, the state at each candidate, and the exits.

**1. The candidates are positions, and both loops produce the same list.** A lookbehind candidate
is a start position whose character distance to the cursor is in `[lo_i, hi_i]`. It is not an
iteration count of anything in the body. So nothing about the BODY can make the list depend on the
loop shape. What can is the encoding. The claim, with `back_step` and `advance` the emitted text:

> On every subject (any bytes), every cursor `POS` and every `lo < hi`: the list
> `[back_step(POS, d) for d = min(hi, POS) .. lo, skipping NONE]` (rev 2) equals the list the
> cursor loop tries: `far`, then `advance` bounded at `POS`, repeatedly, ending at `LO`.

Why it holds:
- `back_step`'s sentinel is MONOTONE in its count. A walk of `k + 1` characters repeats the first
  `k` steps, so if `k` fails, every longer count fails too. So rev 2's list is a contiguous range of
  `d` values, from `d*` (the largest that succeeds, capped at `hi`) down to `lo`, and the far retry
  finds exactly `d*`.
- If `back_step(POS, d*)` returns `q`, then `s[q .. POS)` is exactly `d*` length-consistent runs
  (the entry's own invariant, enc_utf8.c's entry-4 block). Each run is a non-continuation lead
  byte followed by its declared continuation bytes. So from a run's lead, "one byte, then skip
  continuation bytes, but never past `POS`" lands on the next run's lead, or on `POS`. That is the
  next candidate in rev 2's list.
- The bound matters only at the LAST run. A stray continuation byte AT the cursor
  (`é` + `0xA9`, with the lookbehind evaluated after `é`) is skipped by an advance bounded at the
  subject length. The step then jumps past `POS`, never equals `LO`, and runs away. Bounded at
  `POS`, it stops on `LO`. This is W13.
- MEASURED: `vlbrev3_evidence/candidates.py`, 8,583,480 cells, 0 differences. It uses literal ports
  of `$_back_step` (enc_utf8.c, entry 4) and `advance_utf8`, over every subject of an 8-byte
  alphabet (ASCII `a`, the 2/3/4-byte leads `C3`/`E2`/`F0`, the continuations `A9`/`82`/`9F`, and
  `FF`) up to length 5, and of a 5-byte alphabet at lengths 6-7, × every cursor × nine ranges with
  `lo` 0..2 and `hi` up to 4. The control: the three wrong spellings each differ (unbounded
  advance 288,168 cells; sentinel mapped to the subject start 3,398,699; sentinel mapped to the
  nearest start 591,194). So the check can fail. The NONE-monotone premise: 0 violations.
- `[r2-1106 F1]` The check still covers rev 4's spelling. The utf8 `$_fwd_step` body is
  `next_pos`'s body with the bound as its length (`i = pos + 1; while (i < bound && (s[i] & 0xC0)
  == 0x80) i++; return i;`), and the ported `advance_utf8` with `@N` = `POS` computes the same
  position statement for statement (`@P++`, then the same bounded skip). The byte body is
  `pos + 1`, as the byte `advance` was.
- Under the byte encoding, `back_step(p, k) = p − k` and the advance is `p + 1`, so the claim is
  arithmetic. The byte-mode model's `cursor` evaluator differs from libpcre2 on 0 of 54,579 cells
  of vlbpieces' two sweeps (`sweep_cursor_summary.txt`; the `range` control also 0).
  `[r2-1106 F8]` Rev 3 said the evaluator "runs the sketch's statements in order". It runs the
  CANDIDATE SEQUENCE only: no frames, trail, `POS`/`LO` slots, `L_n_i` restore or charges, byte mode
  only (`model.py` `cursor_branch`). So it validates which candidates are tried, in which order, and
  cannot move under W11-W15 or W-low. The stronger evidence for the statements themselves is the
  review's literal interpreter of §5.1 (frames, trail, `POS`, the ported `$_back_step`, the bounded
  step): equal to libpcre2 on rev 3's 52 cells, 33,000 byte and 15,000 UTF-8 fuzz cells, and about
  12,800 ill-formed ones (review r2 `sound.md`).

**2. The state at each candidate is the same.** At `L_try_i`, before candidate `p`, both loops have
`scan_position = p` and the same groups, marks and slots below the frame's trail mark. A body run
that fails is undone by the pop: the trail rewinds to the mark, and the frame restores `p`. The
loops differ only in what they keep below the mark: rev 2 keeps `D_i`, this loop keeps `LO_i`. Each
is read only by its own loop's exhaustion test. The body never reads either. So each candidate's
body run starts from identical state, and its outcome (match, groups, end position) is identical.
This holds for every body `vm_emit` produces, because it rests only on the engine's frame
discipline (a pop restores its position and rewinds the trail to its mark). It does not rest on what
the body contains. Checked against each body class the design admits:
- **alternation, nested quantifiers, possessive and atomic parts**: their frames and cuts sit above
  the loop's frame (an atomic group's mark is taken after the push), so they never cut it;
- **nested lookarounds, including a nested `range` lookbehind**: its own `POS`, `LO` and `K` are its
  own slots and local, written inside the body and rewound with it;
- **`\b`, `^`, `\A`, `(?m)^`, `\G`**: they read the subject or `startpos` at a candidate start, which
  is the same position in both loops. `\G` (review r5 F1) and `^`/`\A` (r5 F2) are reverse-MACHINE
  hazards. They do not arise here, since no machine runs (cells: `(?<=\Ga{1,2})b` from 0/1/2,
  `(?<=^a{0,2})x`, `(?<=\Aa{0,2})x`, measured against libpcre2 directly). `[r2-1106 F8]` Rev 3 said
  "all equal to libpcre2" of the model too; it is not: the model cannot express `\G` (n/a) and
  answers `(?<=\Aa{0,2})x` on `aax` nomatch where libpcre2 answers [2-3]
  (`cells_byte_model.out`). The review's literal interpreter equals libpcre2 on all of them;
- **`\K`**: refused in a lookaround by both libraries (err 199). Unchanged;
- **stage-2 backreferences**: a reference inside the body is a forward compare from the candidate
  start, exactly as in rev 2. Its group's width only feeds `lo_i`/`hi_i` (§6 stage 2). If a later
  stage ever needs a width known only at run time, both counts here are already run-time operands
  of the existing entry. So the cursor shape takes it with no new mechanism;
- **caseless and multi-width characters**: candidates count SUBJECT characters, whatever the pattern
  folds. The Kelvin sign (3 bytes) is one step (cell `(?i)(?<=(k{1,2})|(b))x` on `b` + U+212A + `x`:
  libpcre2 [4-5,1-4]).

**3. The exits are the same.** Exhaustion goes to the next branch at the cursor (restored from
`POS`), the last branch's to `rx_fail`, and success to `L_ok`. These are rev 2's targets with rev 2's
cursor. The non-atomic re-entry pops into `L_adv_i` with the popped candidate and continues from it.

**The limits.** The 255 cap bounds every `range` branch's `hi` at stage 1. The 65535 ceiling then
bites only on `one-length` branches, which this loop never runs (ruling A). Neither limit enters the
loop's storage: one `LO_i` and one `K_i` per branch whatever `hi` is. The work does grow with `hi`
(§5.5).

**One corner the shape does not improve, stated.** The far retry runs where fewer than
`hi − lo` characters precede `LO_i`, or a run the back-step rejects lies within reach (UTF-8 only).
Let `e` be the number of characters the far step can take (`d* − lo`) and `K_0 ≤ hi − lo` the
first count. Then the retries take `K_0 − e` failing walks of about `e + 1` steps each, and they
are charged `Σ K` from `K_0` down to `e`, at most `(hi − lo)(hi − lo + 1)/2` units. Rev 2 paid the
same retries, inside its candidate loop. At the 255 cap that is at most about 16,000 steps
(32,640 charged) per evaluation, and only within `hi` characters of the subject start or of an
ill-formed run. §5.5 files the one-call alternative with its trigger.

**What the totality does NOT cover:** answers. It shows the cursor shape answers as rev 2's loop
does. That rev 2's loop answers as libpcre2 does is gate 1's job, which stage 1's build runs. The
cells of §7 are measured against libpcre2 directly.

**STOP RULE:** not triggered. No class needs the counter shape, so no detectable-class table is
proposed (owner ruling's second arm). For the record, if one had: lookbehind's rows would have been
a member of [DEC-RUNG]'s "fact-selected emission with a total fallback" family (review r6 V17). §5.1b's
two-row table already is that member.

### 5.1b The emission table: one-length or range, selected by the width fact `[r3 F12]`

**Rev 0's claim, refuted.** Rev 0 said: "the fold for `lo_i == hi_i` is natural ... the emitter
evaluates that test at compile time". The review showed that today's bytes differ from the loop at
`lo == hi` in several ways (SOUND-2):
- statement order;
- the pushed position;
- the work amount;
- the sentinel;
- a new slot family.

It also showed that "fixed width %d" is an `--emit-ir` LISTING label. `[r6 V5]` corrects that: the
same role string is ALSO emitted as a C comment under `-fcomments` (`vm_lbl` writes both in one
call), so it is emitted C in a commented artifact and a listing label always.

The rev 1 sketch closed the order and position differences: at `lo == hi` it had today's order and
pushed at the cursor. (`[r2-1106 F9]` HISTORY: that was rev 1's sketch. Rev 3's cursor shape pushes
at the CANDIDATE, after the back-step; rewrite 3 of the `[r-cursor]` list below is what reconciles
it with today's order.) Even so, today's bytes follow from the loop only after four rewrites that the
emitter does NOT perform in general:
1. `D_i` becomes the constant `k`. The guard makes `min(k, scan_position) = k`.
2. `L_adv_i`, whose test is then always true, is threaded to its target `L_b_(i+1)`.
3. A frame whose continuation is only `rx_fail` (the last branch's) is elided.
4. The slot is dropped.

`[r-cursor]` Those four rewrites were the counter shape's. The cursor shape at `lo = hi = k` reduces
to today's bytes by these instead:
1. `K_i = min(0, LO_i) = 0`, so the far step is the identity and the far retry is unreachable. Both
   are dropped, and so is `K_i`.
2. `LO_i` is the only candidate. `L_adv_i`'s test is then always true, so `L_adv_i` is threaded to
   `L_n_i`, and the `LO_i` slot is dropped.
3. A frame `(L_n_i, candidate)` whose target first restores `POS` is the same frame as today's
   `(L_b_(i+1), cursor)` pushed before the back-step. (The order of push and back-step changes, not
   the state at any pop.)
4. A frame whose continuation is only `rx_fail` (the last branch's) is elided.

And two differences that are NOT rewrites `[r6 V2]`:
5. **The negative arm's failed end-check.** `one-length` returns `RX_R_INTERNAL`; `range` declines.
   This preserves answers only on the premise that a one-length end-check cannot fail on a correct
   compiler. S136's re-aim is exactly where the two spellings give different answers. So it is a
   SELECTION by the same fact, the table's "end-check fail, negative arm" column (§5.3), not a
   rewrite.
6. **Labels.** After rewrite 2, `L_try_i` has no referrer, but the renderer emits every label it is
   given (`rx_Ln: __attribute__((unused));`). The table's label column covers this: `L_try_i` and
   `L_adv_i` are allocated ONLY for `range` branches. `vm_look_behind` allocates `bl`/`bodl`/`endl`
   per branch in one loop. If the two new labels were allocated in that loop for every branch,
   every later label in an all-fixed artifact would renumber, and G2 would move under answer (A).

So the emitter SELECTS the one-length bytes by the width fact. Stated honestly, this is a DECLARED
emission row chosen by a fact that is already stored (`u.look.widths`, a pair per branch from
stage 1). It is not a constant fold, and not a hidden `if`. The table, in two parts. The first part
is what the branch executes:

| row (first match) | applies when | guard | retry frame (target, position) | work per candidate | back-step count | end-check fail, negative arm | `L_adv_i` block |
|---|---|---|---|---|---|---|---|
| `one-length` | `lo_i == hi_i` (= k) | `scan_position < k` (not emitted when k = 0) | `L_b_(i+1)` at the cursor, not pushed on the last branch | `k` (one candidate), today's `RX_CHARGE_WORK(k)` | the literal `k` | `RX_R_INTERNAL` (§5.3) | none |
| `range` `[r-cursor]` | `lo_i < hi_i` | `scan_position < lo_i` (not emitted when lo_i = 0) | `L_adv_i` at the CANDIDATE, pushed per candidate on every branch including the last | per evaluation: `lo_i` and `K_i` (each try); then 1 per candidate step | `lo_i` (literal), then `K_i` (the local) | decline (`rx_fail`) | emitted: exhaustion test against `LO_i`, the bounded one-character step |

The second part is what every OTHER reader sees `[r6 V1, V2, V4, V5]`. Each column names the pass
that reads it:

| row | loop slot (count pass, layout) | matcher locals | push sites (count pass `npush`) | trail entries per evaluation (`vm_cost_look`) | labels (`vm_look_behind`) | trail checkpoint (`vm_goto`, K134) | seam sites ([M5-SEAM] per-site count) | role and note texts (`vm_lbl`/`vm_ev`: `-fcomments` C and the listing) |
|---|---|---|---|---|---|---|---|---|
| `one-length` | none | none | 1 if not last, else 0 | 0 (beyond the assertion's own 2, charged once per lookbehind) | `bl`, `bodl`, `endl` (today's) | none | 1 back-step | today's seven texts, unchanged |
| `range` `[r-cursor]` | one `LO_i` slot (the `low` family, RULED (ruling 8), in its lookbehind sub-block `[r2-1106 F4]`; below) | the ONE artifact-wide `<p>_lb_count` (`VL_LB_COUNT`), declared iff the count pass found a `range` branch (`VmFrame.lb_count`, §5.6) `[r2-1106 F3]` | 1 (the `L_try_i` push, last branch included) | 1 (`LO_i`), whatever `hi_i − lo_i` is | today's three plus `L_far_i`, `L_try_i`, `L_adv_i`, `L_n_i` (`L_n_i` not on the last branch) | NOT declared by the row: `vm_goto`'s rule places one on `L_adv_i`'s `goto L_try_i` iff the body writes the trail (below) | 2 back-steps and 1 `fwd_step` `[r2-1106 F1]` | the `range` texts listed below |

The table's properties:
- **Answer-free.** Substituting `lo = hi = k` into the `range` row and applying rewrites 1-4 (the
  `[r-cursor]` list above) gives the `one-length` row's statements. Every rewrite preserves answers. Item 5 is a selection, and
  item 6 is the label column.
- **Not cost-free.** The elided frame changes the frame and step counts by one per evaluation, and
  the `one-length` row is the cheaper side. It is also today's row, so nothing moves for today's
  patterns.
- **Checked against libpcre2, not by construction.** Both rows run §7's shared witnesses and gate 1's
  differential. Gate 2's identity check proves the `one-length` row is today's bytes.
- **One row choice, read by every column `[r6 V4, V17]`.** The key is one predicate on the stored
  pair, "branch `i` of this lookbehind varies" (`lo_i < hi_i`). It follows the
  `vm_look_needs_mark`/`vm_look_needs_pos` precedent, and every pass reads it rather than re-deriving
  it: `vm_count_slots_look`, `vm_cost_look`, `vm_look_behind_branch` and the role texts. This is the
  hazard the rung ladder's header names ("the SAME rung decision read a second time"). Here the
  decision is made once.
- **Work amount `[r-cursor]`.** Each back-step is charged its character count, which is today's
  rule ("the back-step, charged as the compile-time width"): `k` for a one-length branch; `lo_i`
  and each far try's `K_i` for a range branch, once per evaluation. Each one-character step is
  charged 1. §5.5 gives the totals. `RX_CHARGE_WORK` charges only a positive amount, so a zero
  count charges nothing. (Rev 2 charged `D_i` per candidate.)
- **Slot allocation `[r-cursor]`.** Rev 2's ruling V4 (`D_i` in the `SLOT_COUNTER` family) has no
  object any more: there is no counter. `LO_i` is a POSITION, written once per evaluation, which the
  loop's retry tests against and an outer backtrack must restore. That is word for word the `low`
  family's contract (emit_vm.c's layout comment: "what a span loop cannot recover from its own
  resume frame ... written once per loop ENTRY ... O(1) trail per entry"). The choice is
  answer-free, so it was the manager's (§13 Q6). RULED (ruling 8, 2026-11-06): the `low` family.
  - `[r2-1106 F4]` **An arithmetic sub-block, no owner list.** Rev 3 proposed "one owner record per
    `low` index" so the legend could name a lookbehind's slot. That is the parallel list
    `vm_slot_name`'s header forbids ("deliberately not a second table ... a parallel list would be a
    second source of truth"). Instead the family is two sub-blocks, read off the index:
    - indices `0 .. nlow_total − nlblow_total − 1` are span-loop lows, allocated as today
      (`vm_slot_low(v, v->nlow++)`);
    - indices `nlow_total − nlblow_total .. nlow_total − 1` are lookbehind lows, one per `range`
      branch, through a new `vm_slot_lblow(v, j) = vm_slot_low(v, v->nlow_total − v->nlblow_total
      + j)` with `j = v->nlblow++`.
  - The count pass keeps two counters: `vm_count_slots_rep` adds to `v->nlow` (span loops, today)
    and `vm_count_slots_look` adds to a new `v->nlblow` per `range` branch (the table's one
    predicate). The totals step (`vm_plan` `[r3-1106 READY-6]`, where `nlow_total` is saved today) sets
    `nlow_total = nlow + nlblow` and `nlblow_total = nlblow`, and resets both running counters.
    `nlow_total` keeps its meaning (the WHOLE family), so every base above `low` keeps its formula.
    The two SUB-totals must each agree between the count pass and the emitter.
  - `[r3-1106 READY-11]` A `vm_slot_lblow` off-by-one or collision has no answer witness: it is
    caught by the slot legend (`SLOT_LB_LO<j>` names in the artifact) and the emitter's check that
    the count pass's two sub-totals equal the emitter's. Stated, not witnessed.
  - An artifact with no varying branch has `nlblow_total = 0`: its slot legend and numbering are
    unchanged (ruling A).
- **The `low` family's readers, by grep (src/gen/emit_vm.c), and what each needs:**
  - the base chain: `low` sits just above `guard`, so in an artifact WITH a `range` branch every
    family above it shifts by the number of `range` branches (`mark`, `revdet`, the counter, look
    and splice families). New artifacts only;
  - `vm_slot_name` `[r2-1106 F4]`: today names every `low` slot `SLOT_SPAN_LOW<i>`. Its `low` arm
    splits on the sub-block boundary, by the same arithmetic read backwards: below
    `base_low + nlow_total − nlblow_total`, `SLOT_SPAN_LOW<i>` as today; at or above it,
    `SLOT_LB_LO<j>`. It is emitted C, in new artifacts only;
  - the `--emit-ir` `slots` section (`vm_listing_slots`, family `low`): today one call for the whole
    family with one `holds` text ("span-loop low-water / the loop's entry position"). It becomes two
    calls, the span sub-block as today and a second over `nlblow_total` through `vm_slot_lblow`,
    label "lookbehind nearest start", holds "a `range` lookbehind branch's nearest candidate start
    (vlookbehind §5.1)", no "none" note. The family name stays `low`, so `ir_listing.md` §3.2¶2's
    vocabulary does not grow (no hunk). The first call's "none" note ("no cursor rung in this
    program") stays true, since it now counts span lows only;
  - the totals block and `RX_NSLOTS`: `nlow_total` is the whole family, summed as today;
  - `VmSnap`/`vm_w_range` `[r2-1106 F4]`: a region's per-copy ranges are read from the RUNNING
    counters, so the lookbehind sub-block needs its own: `VmSnap` gains `lblow` (`vm_snap` reads
    `v->nlblow`), and `vm_build_region_saves` gains one `vm_w_range` over
    `vm_slot_lblow(before.lblow) .. vm_slot_lblow(after.lblow)`. Without it a callee's `LO_i` would
    fall outside its save set; with it `LO_i` rides there, which is harmless and keeps S153's
    "every family" rule. The call arm's `2·|W|` term reads `W`, so it counts `LO_i` with no further
    change;
  - the listing stamp (`VmStamp.nlow`): counts `LO_i` too. Listing only;
  - one comment widens: the layout comment's `nlow` paragraph, from "cursor low-water marks" to
    "loop bound positions: a span loop's entry, or a `range` lookbehind branch's nearest start".
  - The alternatives, for the ruling: the counter family needs no new reader, because it has no
    listing row and a generic legend. But it holds a position under a counter's name and contract.
    The `lookpos` family (the assertion's own cursor) is a position, but its contract is "the cursor
    at the assertion's entry", one per lookaround, and its readers count it per lookaround
    (`vm_look_needs_pos`).
- **The count pass's push count** becomes: one per non-last `one-length` branch (today's
  `nbranch − 1`) plus one per `range` branch. A varying LAST branch pushes `L_adv`.
- **The trail checkpoint `[r6 V1]` `[r-cursor: now derived, not declared]`.** `vm_goto` places a
  K134 checkpoint on a backward jump iff a trailed write (`SET`, `SNAPSHOT` or `RESTORE`) was
  emitted between the target label and the jump (`vm_jump_closes_trail_cycle`, reading
  `lbl_nset`). The loop's two backward jumps:
  - `L_far_i`'s retry `goto`: its span holds a `VSK_RESTORE` seek and a `VK_LSET`, neither of which
    is a trailed write. So it never gets a checkpoint, and none is needed: that cycle writes no
    trail;
  - `L_adv_i`'s `goto L_try_i`: `LO_i`'s write precedes `L_try_i`, so the loop itself contributes
    none. The span holds the BODY, so a checkpoint appears exactly when the body's emission writes
    the trail. That includes a capture group, a quantifier on the cursor or counter rung (their
    `low`/counter `SET`), an atomic group's mark, a nested lookaround's mark and `POS`, and a
    callee's park. It excludes literals, classes, fixed alternations, anchors and possessified
    span loops.

  So the brief's "K134 helpers on capture-free bodies" is narrower than it sounds. EXACTLY: an
  artifact whose `range` bodies write no trail, and which has no other checkpoint, gets no
  `vm_emit_trail_compact` helpers (`ncheck == 0`). `(?<=(?:ab|c))x` is one: its `range` body is
  an alternation of literals, which pushes frames and writes no slot. A capture-free body with a backtracking quantifier
  (`(?<=a{1,9})x`) still writes its rung's `low` slot and keeps the checkpoint. That checkpoint is
  structurally harmless: the pop before the jump has already rewound the body's writes, so the
  trail does not grow around this cycle, and compaction finds nothing to do. Rev 2's checkpoint on
  EVERY `range` loop (it counted the `D_i` decrement) and the two `D_i` sites it added to the
  margin `nset` are gone. CAVEAT (INFERRED, checked at build): which rung a body quantifier
  inside a lookbehind takes is the ladder's choice, so "this body writes the trail" is read off
  the emitted text, not predicted here.
- **Role and note texts `[r6 V5]`.** These are C comments under `-fcomments` and listing text
  always. Under (B) their moves are inside the abi event. Seven of today's texts in
  `vm_look_behind_branch` are false on a `range` branch, so the `range` row writes its own:
  1. label: "lookbehind branch %d of %d, width %d..%d: candidates farthest first". It never carries
     the suffix "(the LAST branch: no retry frame)", because a `range` last branch pushes `L_adv_i`;
  2. the negative END-CHECK role: the positive role's text on both polarities ("... this candidate
     declines"). The "FALSE MATCH ... returns HARD" text stays `one-length`'s;
  3. the end-check note: "end-check FAILED -- this candidate declines";
  4. the back-step notes `[r-cursor]`: "the ENCODING SEAM's back-step to the NEAREST start, %d
     characters" (`lo_i`), and "... to the FARTHEST start, `K_i` characters (a run-time count)";
  5. the sentinel notes `[r-cursor]`: for `lo_i`'s step, "fewer than %d characters precede: try the
     next branch -- dead under the byte backend, where the guard above is exact"; for the far
     step, "retry one shorter -- dead under the byte backend, where the count `min(hi - lo, LO)` is
     exact";
  6. the work role: "charged as the back-step's count", not "as the compile-time width";
  7. the guard notes: printed with `lo_i`, not `k`.

  New `range` texts `[r-cursor]`: the `LO_i` set, the `K_i` set and decrement, the `L_far_i`,
  `L_try_i`, `L_adv_i` and `L_n_i` labels, the exhaustion test, the one-character step ("one
  CHARACTER nearer, never past the cursor") and the restore. `[r2-1106 F9]` Rev 3 said "the
  160-byte `vm_rolef` limit and its truncation note apply to each": there is no such limit
  (`vm_rolef` is arena-owned, over `pcrec_sb_fragfv`, which measures then allocates). The stale
  comment saying so in `vm_look_behind_branch` (src/gen/emit_vm.c, above its label text) is one of
  the texts the `range` row's text-1 rewrite touches, so it is corrected in the same change.
  - **Gate 3's classification control reads the per-branch judgment through text 1** (the listing
    label, present without `-fcomments`): "fixed width %d" against "width %d..%d". `ir_listing.md`
    §3.4¶1 specifies role text only as "the role text the walk recorded", so this needs no spec
    hunk. The control pins the two phrasings itself, and a rewording is a re-pin of that control.

**The alternative (owner question 1, ANSWERED (A) 2026-11-06 `[r-cursor]`).** One loop shape for
every branch: the `range` row everywhere, plus an abi event. §13 gives both costs. Under Frank's open "VM base" frame
(roadmap.md A-VERDICT, used here as a lens, not a rule), the `range` row is the reference matcher
and `one-length` is an admission row substituting a cheaper section where it is sound. That is
exactly this table's shape.

### 5.1c Hand-execution of §5.1, literally `[r3 F1]` `[r-cursor: re-traced]`

Each cell lists what each pushed frame SAVES and what popping it RESTORES. Subject positions are
byte offsets. The matcher attempt shown is the one that matches. The other attempts fail
elsewhere `[r6 V14]`. In cells 1 and 2 they fail before the lookbehind or at its first guard. In
cell 3, the attempt at 1 runs branch 0, exhausts it, and fails at branch 1's guard. In cell 4, the
attempts at 1 and 2 pass the lookbehind and fail at the follow's `c`, after the non-atomic retries.
(Whether a prefilter skips those starts depends on the artifact.) `[r-cursor]` Trail depths ARE
traced now, because the loop's sizing is one line (§5.5). "Trail n" counts the lookbehind-owned
entries: the atomic positive form writes the mark and `POS` (2), the non-atomic form `POS` only (1,
`vm_cost_look`'s header).

**Cell 1: `(?<=a{1,2}|b)x` on `bx`, libpcre2 [1-2].** Cursor 1, `POS = 1`, trail 2. Branch 0 is
`range` [1,2]; branch 1 (`b`) is `one-length` k=1, last.
1. `L_b_0`: guard `1 < 1` is false. Charge 1. Back-step 1 → 0, not the sentinel. `LO_0 = 0`
   (trail 3). `K_0 = min(2 − 1, 0) = 0`.
2. `L_far_0`: charge 0 (nothing). Back-step 0 → 0, not the sentinel: goto `L_try_0`.
3. `L_try_0`: push F1 = (`L_adv_0`, saves 0; trail mark 3). Body `a{1,2}` at 0 reads `b` and fails:
   `rx_fail` pops F1, restoring position 0 and trail 3.
4. `L_adv_0`: `0 == LO_0`, so goto `L_n_0`: `scan_position = POS = 1`, goto `L_b_1`.
5. `L_b_1` (one-length): guard `1 < 1` is false. Last branch, so no push. Charge 1. Back-step 1 → 0.
6. Body `b` matches → 1. End-check `1 == POS` → `L_ok`. `x` at 1 matches → **[1-2]**, equal to
   libpcre2.

Under rev 0's sketch, branch 1 started at 0 and its guard `0 < 1` failed: nomatch. Under the
cursor shape the same failure is W11(a): drop `L_n_0`'s restore, and branch 1 starts at 0.

**Cell 2: `(?<=a{2,3}|b)x` on `bx`, libpcre2 [1-2].** Cursor 1. Branch 0 is `range` [2,3].
1. `L_b_0`: guard `1 < 2` is true, so goto `L_b_1` with `scan_position = 1`. Nothing was pushed,
   written or moved.
2. Branch 1 runs as in cell 1 → **[1-2]**.

**Cell 3: `(?<=a{1,2}|bc)x` on `bcx`, libpcre2 [2-3].** Cursor 2, trail 2. Branch 0 is `range`
[1,2]; branch 1 (`bc`) is `one-length` k=2, last.
1. `L_b_0`: guard false. Charge 1. Back-step 1 → 1. `LO_0 = 1` (trail 3). `K_0 = min(1, 1) = 1`.
2. `L_far_0`: charge 1. Back-step 1 → 0: goto `L_try_0`.
3. Push F1 = (`L_adv_0`, saves 0; mark 3). Body `a` reads `b` and fails. Pop F1: position 0.
4. `L_adv_0`: `0 ≠ 1`. Step one character → 1. Charge 1. Goto `L_try_0`, with no checkpoint: the
   body `a` writes no trail.
5. Push F2 = (`L_adv_0`, saves 1; mark 3). Body `a` reads `c` and fails. Pop F2: position 1.
6. `L_adv_0`: `1 == LO_0`, so `L_n_0`: `scan_position = 2`, goto `L_b_1`.
7. Guard `2 < 2` is false. No push. Charge 2. Back-step 2 → 0. Body `bc` → 2. End-check `2 == POS`.
   `x` matches → **[2-3]**.

The trail never exceeds 3 plus the body's own entries. Rev 2's loop reached 4 here (`D_0` = 2, 1).

**Cell 4 (non-atomic retry from OUTSIDE, with a gap): `(?<*(a|aaa))c\1` on `aaaca`, libpcre2
[3-5,2-3].** Cursor 3, `POS = 3`, trail 1. One branch, `range` [1,3], last.
1. Guard false. Charge 1. Back-step 1 → 2. `LO = 2` (trail 2). `K = min(2, 2) = 2`. Charge 2.
   Back-step 2 → 0.
2. Push F1 = (`L_adv`, saves 0; mark 2). The body opens g1. Alternative `a` (body frame Fb1 saved
   at 0 for `aaa`) → 1. End-check `1 ≠ 3`: pop Fb1.
3. `aaa` → 3, g1=(0,3). End-check passes. `L_ok` (non-atomic: no cut).
4. The follow: `c` at 3 → 4. `\1` (`aaa`) at 4 runs off the end and fails. Pop F1: position 0,
   trail 2 (g1 rewound; `LO` stays).
5. `L_adv`: `0 ≠ 2`. Step → 1. Charge 1. Checkpoint, because the body wrote g1 (§5.1b). Goto
   `L_try`.
6. Push F2 = (`L_adv`, saves 1). `a` (Fb2 saved at 1) → 2. End-check `2 ≠ 3`: pop Fb2. `aaa` from 1
   reads `c` at 3 and fails. Pop F2: position 1. This is the gap at length 2.
7. `L_adv`: `1 ≠ 2`. Step → 2. Charge 1. Checkpoint. Push F3 = (`L_adv`, saves 2).
8. `a` → 3, g1=(2,3). End-check passes. `L_ok`. `c` → 4. `\1` = `a` at 4 → 5.
9. **[3-5, g1 2-3]**, equal to libpcre2. Peak lookbehind-owned trail: 2 (`POS`, `LO`) under g1's
   pair.

**Cell 5 (W12): `(?<=a{1,9})x` on `bbbbbbbbbax`, libpcre2 [10-11].** The matching attempt is at
10, trail 2.
1. Guard `10 < 1` is false. Charge 1. Back-step 1 → 9. `LO = 9` (trail 3). `K = min(8, 9) = 8`.
   Charge 8. Back-step 8 → 1.
2. For `p` = 1 .. 8: push (`L_adv`, saves p; mark 3). Body `a{1,9}` at `p` reads `b` and fails. Its
   rung's low-water write sits at trail 4 and is rewound by the pop. Pop → p. `p ≠ 9`: step → p+1.
   Charge 1. Checkpoint (the rung's `SET` is in the body). Goto `L_try`.
3. `p` = 9: push. The body reads `a` → 10. End-check passes. `L_ok` cuts. `x` → **[10-11]**.

The peak is 4 entries (mark, `POS`, `LO`, the body rung's low-water). The cost term charges
`2 + 1 + body (1) = 4`, and the capacity is 5 (§5.5). A spelling that writes one trailed value per
candidate (rev 2's `D_i`, or `LO` written at `L_try` instead of before it), sized by the new term,
reaches 2 + 9 entries and gives up with `PCREC_ERR_FRAMES`. That is W12(a).

**Cell 6 (W6, the UTF-8 far retry): `(?<=(é{0,2}))x` on `éx` (UTF-8), libpcre2 [2-3,0-2].** Bytes
`C3 A9 78`. Cursor 2. Range [0,2], one branch, last.
1. No guard and no charge at `lo = 0`. Back-step 0 → 2. `LO = 2`. `K = min(2, 2) = 2`: two bytes,
   but one character.
2. `L_far`: charge 2. Back-step 2: the first character → 0, then `pos == 0` → the sentinel. Restore
   `scan_position = LO = 2`. `K = 1`. Goto `L_far`. Charge 1. Back-step 1 → 0: goto `L_try`.
3. Push (`L_adv`, saves 0). The body opens g1, `é{0,2}` takes `é` → 2 (a second `é` fails at `x`),
   and closes g1 = (0,2). End-check `2 == POS`. `x` → **[2-3, g1 0-2]**.

Sabotaged with the sentinel ending the branch: nomatch. Sabotaged with the sentinel taken as "start
at `LO`": the one candidate is 2, g1 = (2,2), so [2-3,2-2]. Rev 2's W6 cell
(`(?<=(é{1,2}))x` on `éx`) no longer reaches the retry: there `LO = 0` and `K = min(1, 0) = 0`.

**Cell 7 (W13, the step's bound): `é(?<=(a?))` on `C3 A9 A9` (`é` and a stray continuation byte),
`PCRE2_MATCH_INVALID_UTF`, libpcre2 [0-2,2-2].** The attempt at 0 takes `é` → 2. Cursor 2, `POS = 2`.
Range [0,1].
1. `LO = 2`. `K = min(1, 2) = 1`. Charge 1. Back-step 1: back over `A9` to the lead `C3` at 0, which
   declares 2 bytes = the run walked, so → 0.
2. Push (`L_adv`, saves 0). Body `(a?)` at 0: `C3` is not `a`, so zero iterations, g1 = (0,0),
   ending at 0. End-check `0 ≠ 2`: pop → 0.
3. `L_adv`: `0 ≠ 2`. The step: `P = 1`; `s[1]` is a continuation byte and `1 < POS`, so `P = 2`;
   `2 < POS` is false, so stop at 2. Charge 1.
4. Push (`L_adv`, saves 2). Body `(a?)` at 2: `A9` is not `a`, so g1 = (2,2), ending at 2 = `POS`.
   **[0-2, g1 2-2]**.

With the step bounded by the subject length (3) instead, step 3 goes on over `s[2] = A9` to 3. 3 is
never `LO`, every later step adds one, and the loop runs until the work or step budget gives up.

**Cell 8 (W15, the back-step's own clamp): `(?<=(a{0,2}))b` on `FF 61 62`,
`PCRE2_MATCH_INVALID_UTF`, libpcre2 [2-3,1-2].** Cursor 2. `LO = 2`. `K = min(2, 2) = 2`.
Back-step 2: `a` → 1, then the lead `FF` → the sentinel. Retry `K = 1` → 1. Push (`L_adv`, saves
1). `a{0,2}` takes `a` → 2, g1 = (1,2). End-check passes. `b` → **[2-3, g1 1-2]**. Sabotaged with the
sentinel taken as "start at `LO`": g1 = (2,2). Taken as "start at the subject start" (the naive
"clamped at the subject start" reading): candidate 0 fails (no body consumes `FF`), the step lands
on 1, and the answer is the same. That spelling is answer-neutral, but it can cost O(subject) per
evaluation after an ill-formed byte. So it is excluded by the work, not the answer (§5.1a).

### 5.2 The width rule and the two limits `[r3 F4, F2]`

`la_widths` (src/parse/mod_lookaround.c) stores a range per branch (`lo`, `hi`) instead of one
`int`. It refuses exactly what libpcre2 refuses. PCRE2's rule has two tiers, both measured
(premise lens; `vlbrev1_evidence/cells.out`):

1. **The absolute ceiling: 65535 characters per branch, on EVERY lookbehind, fixed or varying.**
   - libpcre2 gives err 187 "lookbehind assertion is too long", at every `max_varlookbehind`
     setting. It is NOT a caller setting in PCRE2.
   - Boundary cells: `(?<=a{65535})x` and `(?<=(?:a{1000}){65})x` ACCEPT (maxlookbehind 65535 /
     65000). `(?<=a{65535}b)x` and `(?<=(?:a{1000}){66})x` REJECT 187.
   - pcrec compiles the refused two today (`la_widths` refuses only unbounded and `> INT_MAX`).
     Stage 1 refuses them: G1's exception to G2 (§0).
   - New `limits.def` row `[r6 V9]`: `LA_LOOKBEHIND_BRANCH_MAX`, 65535 (§5.2a).
2. **The variable cap: 255 characters, on every branch's MAXIMUM once ANY branch of that
   lookbehind varies.**
   - libpcre2 gives err 200 "branch too long in variable-length lookbehind assertion".
   - Examples: `(?<=a{300}|b{1,2})x` REJECT, `(?<=a{300}|b)x` ACCEPT (all branches fixed).
   - How widths count: in characters under UTF and bytes in byte mode; nested quantifiers
     multiply; sums add; a nested lookbehind is capped on its own and never summed into the outer
     branch; a nested lookahead contributes 0.
   - New `limits.def` row `[r6 V9]`: `LA_LOOKBEHIND_VAR_MAX`, 255 (§5.2a). No override until
     [IFACE-PUSH] (owner ruling).

What the rows mean:
- **Both are POLICY, not mechanism (owner's answer, review r3).** Correctness needs no cap, not even
  boundedness. `[r-cursor]` §5.1's candidate start strictly moves toward `LO_i`, which is clamped
  by the subject start (and by the back-step's own validation), and the emission is one body copy
  per branch whatever `hi_i` is.
- So nothing in §5.1's CONTROL depends on `hi_i`'s magnitude:
  - `K_i` is a local as wide as a subject position (`size_t`);
  - nothing is unrolled per length;
  - both back-step counts are operands (`lo_i` literal, `K_i` run-time).
- **Nor does its STORAGE `[r-cursor]`.** The loop writes one trailed entry per `range` branch per
  evaluation, whatever `hi_i − lo_i` is (§5.1, §5.5). So raising the cap at [IFACE-PUSH] is a
  one-row change in ACCEPTANCE and in storage alike. Only the work grows with the cap (§5.5).
  Rev 2's `[r6 V1]` storage paragraph is retired: it sized a counter written once per candidate,
  up to 65,536 entries per branch at a raised cap, above `VM_MAX_AUTO_TRAIL_FRAMES` (3072).
- The 255 cap exists for accept-set EQUALITY with PCRE2's default (G1, gate 3). Under D26's addendum,
  accepting more than PCRE2 would not be a defect, so 255 is a choice. The setting (PCRE2's
  `max_varlookbehind`) waits for [IFACE-PUSH], where raising it is a one-row change.
- In pcrec the run-time work budget, not the cap, bounds the work (§5.5). PCRE2's cost grows with
  the cap: measured O(n·hi²) per scan, 0.22 s at hi=255 and 22.6 s at hi=4000 on a 4000-byte
  subject.
- `lb_max` takes the widest branch maximum, raised by the judging walk (`lj_walk`) when it settles a table, through the node's row's reach column; that is PCRE2's `max_lookbehind`.
- The refusal sentence for bounded bodies is deleted: the special case is retired.

**The range must be EXACT wherever it decides the cap or the emission row `[r3 F2]`.**
- `la_widths`' comment says that `pcrec_cwmin` may UNDER-estimate "for free". That premise is RETIRED
  for this consumer. Under the old fixed-only rule, looseness could only refuse.
- The same premise is the stated CONTRACT of both width functions' headers in src/opt/mrl.c
  `[r6 V12]`: `pcrec_cwmax`'s ("This function may OVER-estimate for free"), which also restates
  `pcrec_cwmin`'s ("`pcrec_cwmin` may under-estimate for free"). Stage 1 corrects both headers and
  `la_widths`' comment, not only stage 2's A_BREF sentence. New text: exact for the lookbehind
  consumer; a loose answer is the wrong emission row and a wrong cap.
- Now an under-estimated `lo` (or an over-estimated `hi`) makes a fixed branch "varying", which
  has two effects:
  - it switches the 255 cap on for EVERY branch of the lookbehind, refusing patterns libpcre2
    accepts;
  - it moves the branch from the `one-length` row to `range`, so G2's bytes move.
- Stage 1's constructs already agree with libpcre2: 57/57 cells (premise lens, pcrec's judgment
  against libpcre2 at `max_varlookbehind = 0`).
- Gate 3 adds that comparison as a permanent control (§6). Stage 2 makes `A_BREF` exact at both
  ends.

**Refusal shapes `[r3 F6]`.** After stage 1, every lookbehind width refusal that remains is one
libpcre2 also makes:
- unbounded (err 125);
- the variable cap (err 200);
- the ceiling (err 187);
- a call that re-enters its own lookbehind, §7.4¶5a (err 125).

So all four are shape 7 of `pattern_language.md` §2.4's refusal-shape table ("PCRE2 refuses it
too"), not shape 5, and none names a raise flag. Shape 7's "means" cell says "the pattern is not
well-formed", which the cap and the ceiling are not: they are length LIMITS (§5.2a). So the §2.4
hunk widens that cell to "not well-formed, or over a PCRE2 length limit; PCRE2 refuses it too"
`[r6 V12]`. Their sentences change to say what is refused, per D26's functional tier:
- unbounded: "every alternative of a lookbehind must have a bounded length (this one is unbounded)";
- the cap: "... at most 255 characters once any alternative's length varies (this one can match
  up to N)";
- the ceiling: "... at most 65535 characters (this one has N)".

The unbounded arm's current text, "variable-length lookbehind is not implemented", becomes false at
stage 1. K127's `recurses` refusal prints the same text and moves with it. The readers of the old
text are listed in §10.

`[vlb2 F4]` **What stage 1 actually shipped, and what stage 2 does to it.** After this note froze,
review r4 F1 (lane vlbfix) added a FIFTH refusal: `la_widths`' rule 0, `LBW_NOTBUILT`
(src/parse/mod_lookaround.c, `la_widths` and `la_width_refusal`). It is shape 5, one sentence for
three constructs: "a lookbehind containing a backreference, a variable or a consuming callout is
not implemented (its length is known only when matching)". It fires when a branch is unbounded
under `pcrec_cwmax` but bounded under `pcrec_cwmax_static` (src/opt/mrl.c, every match-time
length counted as one character). At HEAD it is also what `(a+)(?<=\1)x`, `(a(?1)?)(?<=\1)x`,
`(?<=(a\1))x` and the duplicate-name cells print, though libpcre2 refuses them (err 125). Stage 2
SPLITS it: references leave rule 0, and rule 0 keeps variables and consuming callouts (§6.2.4).

`la_widths`' `hi > INT_MAX` arm ("this lookbehind is too long") becomes unreachable under the 65535
ceiling, which refuses first. It is DELETED `[r6 V9]`, not kept as a dead arm, and `LA_MSG_MAX`'s
length comment in mod_lookaround.c is re-read with it.

### 5.2a The two `limits.def` rows, in the table's schema `[r6 V9]`

The row shape is `PCREC_LIMIT(name, value, unit, kind, override, anchor, desc, home)`
(src/core/limits.def's header):

| name | value | unit | kind | override | anchor | home |
|---|---|---|---|---|---|---|
| `LA_LOOKBEHIND_BRANCH_MAX` | 65535 | `"chars"` | `"compile budget"` | `NONE` | `"3.11"` | `MOD_LOOKAROUND` |
| `LA_LOOKBEHIND_VAR_MAX` | 255 | `"chars"` | `"compile budget"` | `NONE` | `"3.11"` | `MOD_LOOKAROUND` |

- **Name and home.** C symbols beside `LA_MSG_MAX`, in the module file that reads them
  (`la_widths`). The `MOD_LOOKAROUND` home expands each row to a constant there.
- **Unit.** `"chars"` is in the unit vocabulary (`PCREC_UPROP_NAME_MAX` uses it). "Characters under
  UTF, bytes in byte mode" goes in `desc`, since one cell cannot carry the reading.
- **Kind: an existing token, no schema change.** `"compile budget"` reads "crossing it can REFUSE a
  pattern". The precedent is `PCREC_MAX_GROUP_DEPTH`, PCRE2's own nesting ceiling, which carries
  that kind with `NONE`. The `desc` says these are PCRE2's language limits (the ceiling) and policy
  matching PCRE2's default (the cap), not a resource bound. A sixth kind would be a schema change to
  three texts: limits.def's header, the dump's printed header (`src/dump/limits_dump.c`, the public
  `--list-limits`/`pcrec_limits_tsv` self-description), and `limits.md`. Rev 1's "a LANGUAGE limit"
  is withdrawn.
- **Readers that move in the same change:**
  - `tests/registry/limits_check.sh`: its `EXPECT_NAMES` manifest gains the two names, and its
    literal row count 78 becomes 80;
  - the new `limits.md` subsection (§10 of this note) spells each anchored value the way the check
    finds it, comma-grouped:
    "65,535" and "255".

### 5.3 The end-check and the negative arm

The end-check is load-bearing for a varying branch: on a correct compiler, a body may end before
the cursor.
- On the negative arm today, a failed end-check returns `RX_R_INTERNAL` (ASK 2: a decline would be
  a false match).
- For a `range` branch, a failed end-check is an ordinary decline on both polarities.
- For a `one-length` branch it stays the hard return. It cannot fail on a correct compiler, and it
  is part of the byte-identity row.

The predicate is the emission table's own key: "this branch's end-check can fail on a correct
compiler" iff `lo_i < hi_i`. `PCREC_ERR_INTERNAL`'s spec sentence narrows accordingly (§10).

**`PCREC_ERR_INTERNAL` has TWO producers today, not one `[r6 V11]`:**
- this end-check;
- D72's region-exit guard (`if (<p>_call_frame >= run->resume_cap) return <P>_R_INTERNAL;`,
  rendered by src/gen/vm_stmt.c at every subroutine region exit).

`match_api.md` §4¶6's "its one producer" is pre-existing drift, and so is `emit_vm.c`'s comment
naming the end-check as "its one producer today". The §10 hunk repairs it rather than carrying it
forward. Two comments read the end-check's redundancy, and both are scoped to `one-length` in the
same change:
- `src/enc/enc_utf8.c`, the back-step's header ("the end-check's redundancy argument ...
  unconditional and RX_R_INTERNAL unreachable");
- `vm_look_behind`'s header, note 3 ("THE END-CHECK IS PROVABLY REDUNDANT FOR THE SUBSET THIS
  MODULE SHIPS"). The build rewrites it. S136's anchor is in mod_lookaround.c, not here.

### 5.4 The candidate source: a declared choice row (D186; LOCATE rows, D156 `[r3 F16]`)

| order | row | applies when | exit | status |
|---|---|---|---|---|
| 1 | `reverse-dfa` | The branch varies (`lo < hi`); its reverse machine builds under its own cap; no backreference or variable in the body; no side-effecting construct (none reaches a lookbehind today, §3); the host can run it (G5). | Exact machine and no capture: EXISTENCE (no VM run). Otherwise candidates farthest first, each confirmed by §5.1's step. | HELD (not built) |
| 2 | `range` | Always: the total fallback. | §5.1 | stage 1 |

- Fixed branches never take row 1: there is one candidate, so nothing to filter. Row 1's first
  conjunct is a fact, not a special case.
- Exactness is read from `Nfa.erased == 0`, the existing fact.

**The general existence form `[r3 F16]` (HELD, plan row [LB-EXIST]).**
- [ENG-LOOK]'s forward machine answers `(?<=L)` at `p` iff `subject[..p] ∈ Σ*·L`, unbounded `L`
  included. As a filter row in front of `range`'s finisher (`forward-existence`) over the superset
  machine, it is sound for both polarities: no accept means the positive fails and the negative
  holds, with no candidate run.
- On exact capture-free bodies it is the answer.
- Its cost model differs from row 1's. It does not depend on the width, but it pays one forward pass
  whether or not the lookbehind is reached. So it loses on early-match calls and wins on scans that
  evaluate the lookbehind at many positions.
- **Unlocks**, each with its trigger:
  - (a) unbounded lookbehind, linear per scan for exact bodies and filtered for the rest. Trigger: a
    real pattern needing `(?<=X+)` or a width over 255, from the [UTF-RW] harvest or a user.
  - (b) one machine per body shared with [ENG-LOOK]'s DFA-engine product construction. Trigger:
    that row opens.
- Unbounded semantics are the bounded semantics continued: `(?<=a+)` on n characters is
  `(?<=a{1,n})`. So libpcre2 at `max_varlookbehind = 65535` on the bounded twin is its oracle.
- Not proposed for any stage here (D77).

**Evidence requirement for row 1 (the D186 choice bar).** Per regime, `reverse-dfa` versus `range`
must be answer-identical, with no regime slower beyond noise:
- (a) short bodies: every population row but the `1..255` cap pin `[r3 F14]`, hit and miss;
- (b) the bench pattern `negation-scope-lookbehind-var` on the bench's own subjects;
- (c) a wide body whose candidates do NOT fail at the first byte (e.g. `(?<=\w{1,64}x)y`);
- (d) a random-like subject regime (D186 addendum 2's condition).

A losing regime narrows the row's condition (e.g. a minimum width), never adds a parallel path. If
the row can be slower anywhere, it also gets a public deny flag (the flag follows the caller
effect).

**Prerequisites and trigger.**
- Prerequisites:
  - roadmap A-REV's reverse `AUTO` kind, with operands for machine, seed and floor and the three
    exits (§4 G1-G4), hosted in a VM body (G5, [LANDWALK-VM]);
  - [GIVEUP-DIFF], since the row removes work: a one-way give-up change.
- Lookbehind is A-REV's first client (Frank, 2026-11-05).
- Trigger (D77): a measured cell where the lookbehind's candidate tries dominate. For example, the
  bench's `negation-scope-lookbehind-var` slower than libpcre2 with the lookbehind as the cause, or
  any regime (c) cell in a real workload.

**One tagged machine instead of per-branch machines** is a later refinement of row 1: one walk per
evaluation instead of up to m. It would ride [LANDWALK-ALLACC]'s multi-branch form and the
priority-tagged accepts of `alt_dispatch_study.md`. Not designed here.

### 5.5 Budgets and frames `[r3 F12, F14]` `[r-cursor: work and trail re-derived]`

**Work `[r-cursor]`.** Each back-step is charged its count, and each one-character step 1. For a
`one-length` branch that is today's `k` per evaluation, unchanged. For a `range` branch, per
evaluation:
- `lo_i` for the nearest step, then `K_i` per far try, then 1 per step to the next candidate.
- On the common path (at least `hi_i` characters, all well-formed, precede the cursor) there is
  one far try, so the charge is at most `lo + (hi − lo) + (hi − lo) = 2·hi − lo`. `{1,255}`: 509.
  The bench pattern (4..51): 98. Rev 2 charged `(hi + lo)(hi − lo + 1)/2` here: 32,640 and 1,320.
- In the far-retry corner (§5.1a: near the subject start, or just after an ill-formed run, UTF-8
  only), the far tries add at most `(hi − lo)(hi − lo + 1)/2`. That is rev 2's own bound, paid in
  the same place.
- On SMALL ranges the new charge can exceed rev 2's by one unit (`(?<=a{0,1})` charges 2 where
  rev 2 charged 1). MEASURED over the candidate check's cells (`workdiff.out`): 852,406 of
  8,583,480 cells charge more, every one by exactly 1; 3,138,528 charge less, by up to 9 at these
  small widths. The work budget is a give-up bound, not an
  answer. The give-up it sets is the cursor shape's own, and gate 4 measures it.
- The BODY runs are charged by the body, as today. Up to `hi − lo + 1` runs of up to `hi`
  characters each remain the inherent O(hi²) per evaluation, which PCRE2 also pays (measured
  O(n·hi²) per scan, §5.2).
- At the default work budget of 1,000,000,000 (`limits.md` §3.1¶2), the loop's own charge allows
  about 1,960,000 worst-case `{1,255}` evaluations per match call on the common path. The bodies'
  charge, not the loop's, is what gate 4's cell gives up on. `[vlbbuild R2 erratum]` That charge
  is the STEP budget, not the work budget: a body failing on a candidate is a backtrack. Gate 4
  MEASURED `(?<=a{1,254}b)` on all-`a` subjects answering through 7,889 bytes and giving up with
  `PCREC_ERR_STEPS` from 7,890 (30,843 at `{1,127}`, 120,236 at `{1,64}`, 473,507 at `{1,32}`:
  about `K²` steps per position), never `PCREC_ERR_FRAMES`; libpcre2 answers no match.
- Gate 4 states the subject size at which a worst-case leading `{1,255}` gives up.
- **Filed as a measured-trigger candidate (D77), not proposed:** a seam entry `back_step_upto`
  ("the farthest position at most `k` characters back"). It would replace the far retry with one
  call of at most `hi − lo` steps. It is a D58 contract change (two backends, the third-encoding
  recipe, the [M5-SEAM] fixture). Trigger: the 255 cap is raised at [IFACE-PUSH] (the corner's
  `(hi − lo)²/2` grows with it), or a measured cell gives up in the corner where libpcre2 answers.
- Rev 2's "alternative" paragraph (a second trailed slot plus a forward step) is retired. The cursor
  shape IS that alternative, minus the slot: the candidate lives in the frame.

**Trail `[r6 V1]`: the term, derived from the code.**
- Today, `vm_cost_look` (src/gen/emit_vm.c) returns the body's cost plus `frames += 1 + nbranch`
  and `trail += 2`. The 2 is the assertion's own two trailed writes, the cut mark and the `POS`
  save. That constant is CONFIRMED on this branch: `(?<=aa)x`, `(?<!aa)x`, `(?<*aa)x` and
  `(?<=a|bc)x` all emit `RX_TRAIL_FRAMES 3` (`vlbrev2_evidence/premise.out`).
- The body's cost is `vm_cost_alt`'s field-wise MAX over the branches.
- `vm_plan_capacities` sizes a bounded pattern's trail at `cost.trail + 1`, clamped at
  `VM_MAX_AUTO_TRAIL_FRAMES` (3072).
- The emitted `RX_TRAIL` returns `RX_R_FRAMES` when `trail_depth >= trail_cap`, BEFORE the write.
  No tier grows a bounded pattern's trail.

**The new term `[r-cursor]`:** `trail += 2 + (the number of range branches)`, read off the stored
width pairs through the table's one predicate (§5.1b). Rev 2's `2 + Σ_range (hi_i − lo_i + 1)`
`[r6 V1]` is retired. The derivation, from every write the loop makes (the r6 lesson: size the
storage from the writes, not from the slot's readers):
1. `LO_i` (`VK_SET`, trailed): written once per evaluation per `range` branch tried, at `L_b_i`,
   before the first push.
2. `K_i` (`VK_LSET`): a local, not the trail. `scan_position`: the cursor, not the trail.
3. The retry frame: one push per candidate, a frame and not a trail entry. Each push takes its trail
   mark ABOVE `LO_i`, and each pop rewinds to it, so the body's writes never accumulate across
   candidates.
4. Branches run in order, and an exhausted branch's `LO_i` stays live. So the lookbehind-owned
   peak, `2 + (range branches tried)`, is bounded by `2 + (number of range branches)`.
5. The body's own entries sit on top. They are charged as the max over branches, which is a safe
   bound, since the branch running at the peak need not be the widest.

How tight the term is:
- **Exact** where it can be. `(?<=a{1,2})x` on `bax` peaks at 3 lookbehind-owned entries (mark,
  `POS`, `LO`), and the term charges 2 + 1. Cell 5 of §5.1c (W12) peaks at 4 with its body's one.
- A safe OVER-charge elsewhere: a branch that exits at its guard writes no `LO_i`, and the
  negative and non-atomic forms over-charge the 2 by one, as today.

**The frames term `1 + nbranch` stays a safe bound** (say so in its header). At most one
lookbehind-owned retry frame is live at once, `L_adv_i` or today's next-branch frame, plus
`L_neg_ok` on the negative form. The last `range` branch now pushes, so the term is still at least
the exact count. Rev 1 named only `vm_count_slots_look`. `vm_cost_look` is the second pass that
must agree with the emitter, and its header gains the `range` paragraph.

Further consequences:
- **A lookbehind inside a loop.** `vm_cost_rep`'s arms read `body.trail` per iteration, so the
  same term corrects the per-iteration charge (one more entry per `range` branch than today's
  constant). Without it, the stamped `subject_ceiling` of a pattern like `(?:(?<=a{1,9})b)+`
  over-promises.
- **Beyond the clamp `[r-cursor]`: no longer a lookbehind question.** Rev 2 proposed `growable` and
  `pt += (number of range branches)` because its term could pass the 3072 clamp with about twelve
  full-width branches. The new term grows with the number of BRANCHES on a path, as today's
  constant 2 grows with the number of lookbehinds. So the existing sizing and its honest-stamp rule
  cover it, and the proposal is withdrawn.

**Frames.**
- The retry frames are ordinary frames, counted by D42's frame bound.
- Live LOOP frames: at most one per branch per active lookbehind. `[r-cursor]` Each candidate's
  frame is popped before the next candidate's is pushed, and branch exhaustion moves on without a
  frame.
- A non-atomic `(?<*` also keeps the body's own choice points live past `L_ok`, as today's fixed
  `(?<*` does.
- Steps: every retry is one backtrack resumption, counted by the step budget.

**The per-position note.** `lookaround_design.md` §3.7's per-position note grows from `n·Σk_i` to
`n·Σ(hi_i − lo_i + 1)·hi_i` in the worst case. The long-subject leading-lookbehind cell it asked
for gains a variable twin (stage 1, gate 4).

### 5.6 Overlap with the VM record remodel (D153, [VMREC]) `[r3 F13]` `[r-cursor: re-mapped]` `[r2-1106 F1, F3, F5, F7]`

Stage 1 is a capability row, so D153's sequencing rule does not bind it formally. It does add a VM
body shape that [VMREC] steps (b) and (c) must model `[r-cursor]`:
- a trailed bound slot `LO_i`, written once per evaluation;
- an untrailed local `K_i`, dead before the first push;
- a retry frame that saves a CANDIDATE position, whose target steps it one character.

Every statement maps to an existing KIND. Three need a new member or operand inside one:

| statement | kind | new? |
|---|---|---|
| guard, both sentinel tests, exhaustion test | `VK_BRANCH` | no |
| `LO_i`'s write | `VK_SET`, trailed, slot `vm_slot_lblow(v, j)` (§5.1b) | no |
| `K_i`'s writes | `VK_LSET` on a new `VmLocalKind` member, `VL_LB_COUNT`: ONE artifact-wide local `<p>_lb_count` `[r2-1106 F3]`. The first write is `VLO_ASSIGN` with a src text that names no local (`scan_position < D ? scan_position : D`, `D` the literal `hi_i − lo_i`); the decrement is `VLO_ASSIGN` with src `<name> - 1` | a sub-kind MEMBER |
| the frame | `VK_PUSH` at `VPOS_CURSOR` | no |
| the charges | `VK_WORK`: the literal `lo_i`, the local's name, the literal 1 | no |
| the `lo_i` back-step | `VK_SEEK` `VSK_BACKSTEP`, literal count (today's record), built by the SAME builder line as the `one-length` row's back-step `[r2-1106 F5]` | no |
| the far back-step | `VK_SEEK` `VSK_BACKSTEP` with a LOCAL count operand `[r2-1106 F5]`: the `seek` operand gains `bool byloc; VmLocal x;`, set only by a new builder `pcrec_vm_b_seek_local(sb, sk, x)`; `vm_r_seek` renders `x`'s name iff `byloc`, else `k` as today | an OPERAND |
| the two restores | `VK_SEEK` `VSK_RESTORE` from `LO_i` and from `POS` (today's record) | no |
| the one-character step | `VK_SEEK` with a new `VmSeek` member, `VSK_STEP_CHAR` `[r2-1106 F1]`: rendered `scan_position = <p>_fwd_step(subject, (size_t)slot_values[<slotx>], scan_position);` with `slotx` = `POS`, the same text under every encoding | a sub-kind MEMBER |

Notes on the three:
- **No new `VmKind`.** The review r5 ruling ("the step adding a VM record kind waits for the
  remodel's analysis stage") is about a new KIND (`VK_AUTO`). `[r2-1106 F7]` RULED (ruling 7,
  2026-11-06): new members of the closed lists `VmSeek` and `VmLocalKind` are row additions and do
  not wait for [VMREC], but [VMREC] must list them (below).
- **Rev 2's `slotx`-as-value arm on `VSK_BACKSTEP` `[r6 V3]` is not needed.** The far count lives in
  a local, so the operand is typed as a local, and `slotx` keeps its one meaning (an index, as
  `VSK_RESTORE` reads it). V3's warning still applies to the new operand: render the local's VALUE
  (its name), never an index.
- **The `one-length` row's records are unchanged** (ruling A).

**Builder shapes and the two sabotage anchors that read builder TEXT `[r2-1106 F5]`.**
- S133's `SAB_BEFORE` is the exact line `    pcrec_vm_b_seek(v->sb, VSK_BACKSTEP, NULL, k);`, with
  `SAB_COUNT=1`. Stage 1 keeps exactly one such line: `vm_look_behind_branch` computes the first
  back-step's literal count once (`k` for `one-length`, `lo_i` for `range`) and emits it through
  that one line, so the existing builder's signature and its six call sites do not move. S133's
  sabotage then inlines the first back-step of BOTH rows, and the `residlbrange` fixture's
  per-site count sees it (§7). The far step is the new builder's only call, so it has an anchor of
  its own (S133's `range` twin).
- S123's `SAB_BEFORE` is `            pcrec_vm_b_seek(v->sb, VSK_RESTORE, sl, 0);` in `vm_look`,
  `SAB_COUNT=1`. The `range` row's two restores live in `vm_look_behind_branch` and name their
  slot through their own variables (`posx`, `lox`), never `sl`, so S123's exact line still matches
  once. The build confirms both counts with the matrix's field validation (`VALIDATE_ONLY=1`).

**`K_i`'s declaration and name `[r2-1106 F3]`.**
- ONE local serves every `range` branch of the artifact. It is written and read only between
  `L_b_i` and the branch's first push, which is straight-line code with no choice point and no
  call, so no two `K` values are ever live at once, in any nesting, recursion or splice. So there
  is no `<n>` and no per-branch numbering (rev 3's `<p>_lb<n>_count` is withdrawn).
- Its sizing pass: `VmFrame` gains `bool lb_count` (the `span_cursor` precedent). `vm_emit_search_body`
  `[r3-1106 READY-6]` sets it from the count pass's `nlblow_total > 0`, the SAME count that sizes the `LO_i`
  sub-block (§5.1b), so the local exists exactly when a `LO_i` slot does. `pcrec_vm_stmt_frame`
  declares `size_t <p>_lb_count = 0;` `[r3-1106 FIXIND-4]` from it. Every `range` branch reads the local, so no `(void)`
  suppression row is needed.
- Its name has ONE source: `vm_local_name` gains the arm `VL_LB_COUNT` → `<p>_lb_count`
  (`VmLocal`'s `loop`/`j`/`half` unused, 0). The frame's declaration row and the two TEXT reads (the
  decrement's src, the far `VK_WORK` count) take the name from the same function, exported from
  `vm_stmt.c` as `pcrec_vm_local_name` and declared in `vm_stmt.h`. That closes the
  declaration/use split [M6-READ] records as a past break ("the rename moved the uses and left the
  declarations").

**The forward step is a seam ENTRY, `$_fwd_step` `[r2-1106 F1]` (the manager's ruling).** Rev 3
spliced the encoding's `advance` text into the VM body as a new caller of an existing field. The
review traced its readers: DD12a(i) went red (a second encoding splice, outside every named
region); the advance-agreement check never read the new site, so W14's byte-step arm had no
detector; the body's length, which the entry-shape knee reads (`pcrec_vm_stmt_program_bytes` →
`pcrec_sb_len_decide` against `VM_INLINE_CHAIN_MAX_BYTES`), would differ by encoding; and the utf8
text carries a K49 comment that is false at a lookbehind and survives `-fno-comments` (measured,
`vlbrev4_evidence/premise.out`). Rev 4's form:

- **The entry.** `PCREC_ENCE_FWD_STEP` (the next free bit, `1u << 8`), one row in `entries_byte[]`
  and one in `entries_utf8[]`, placed after `PCREC_ENCE_BACK_STEP`. `engine_callable` true,
  `inline_def` true, `requires` 0. Contract (its `decls_doc`, the inline entry's contract doc):
  `$_fwd_step(s, n, pos)` returns the position one CHARACTER after `pos`, never past `n`; the
  caller guarantees `pos < n <= subject_length`; it reads `s` only in `[pos + 1, n)`. It is
  `next_pos` over the prefix `[0, n)`, which is what K49's tie checks. Bodies:
  - byte: `(void)s; (void)n; return pos + 1;`
  - utf8: `size_t i = pos + 1; while (i < n && (s[i] & 0xC0) == 0x80) i++; return i;` (`[r3-1106 READY-10]` its own
    literal, never `next_pos`'s text or a call of it; `next_pos`'s body; §5.1a shows it equals rev 3's bounded `advance` on every input).
- **Why it may be engine-callable when `next_pos` is not.** `next_pos`'s `false` rests on
  unanchoredness being the automaton's own self-loop, so an engine has no external advance to route
  through (enc.h). A lookbehind's candidate step has no automaton representation, which is exactly
  `$_back_step`'s and the span compare's case. The entry's id comment says so.
- **The mask, and the STOP RULE.** `vm_look_behind_branch` consults
  `pcrec_enc_entry_engine_callable(..., PCREC_ENCE_FWD_STEP)` and ORs the bit only when it emits a
  `range` branch (the `$_back_step` precedent in `vm_look_behind` `[r3-1106 READY-6]`). Inline definitions are emitted only
  for entries in the mask (`enc_emit_inline_defs` tests `mask & t->id`), and a lookbehind-free
  artifact carries no `rx_back_step` today (measured, `premise.out`): the same gate keeps
  `$_fwd_step` out of every artifact without a `range` branch. Every such artifact is a pattern
  refused today. So NO EXISTING ENCODING'S OUTPUT MOVES A BYTE, and the STOP RULE is not triggered.
  The build confirms by grep that no emitted text reads the mask's numeric value (none is known).
- **What the entry form removes from the owed list.**
  1. The second splice: the matcher body holds one CALL line, the same text under `byte` and
     `utf8`, so DD12a(i)'s body comparison is satisfied as it is for `$_back_step` today.
  2. The entry-shape knee: the body's length counts the call line only. The definition is emitted
     ahead of the program by `pcrec_enc_emit_inline_defs`, outside `VmBody`, as `$_back_step`'s
     is: `(?<=a|bc)x` stamps `RX_VM_PROGRAM_BYTES 2628ULL` under both encodings today
     (`premise.out`). So the entry-shape decision never reads the step's encoding-dependent
     length. A regression would change the body text or the `<PREFIX>_VM_PROGRAM_BYTES` stamp
     line, and DD12a(i) compares both.
  3. The K49 comment: the step's prose is its own D112 doc pair (`decls_doc`, `defs_doc`), emitted
     through `PCREC_CMT_NONESSENTIAL`, so a `-fno-comments` artifact carries none of it. The retry
     loop's `advance` text and its comment are untouched.
  4. The "one splice" sentences stay TRUE (DD12a(i)'s header item (2), emit_vm.c's K49 comment,
     enc.h's `advance` contract, src/gen/CLAUDE.md), and rev 3's widening of `advance`'s `@N`
     comment is withdrawn. None of them is edited.
- **What it adds:** a third spelling of the boundary rule (`next_pos`, `advance`, `fwd_step`), tied
  by K49 below; one bullet in `match_api.md` §3¶2 (§10); src/enc/CLAUDE.md's entry list; a
  decision-log line at landing recording the entry (the `$_back_step` precedent: no D58 contract
  change, since no `PcrecEncEntry` field, seam signature or recipe line moves).

**DD12a(i) reads region (1) FROM THE SEAM `[r2-1106 F1]`.** Today region (1) is `SIG_RE`
(`tests/codegen/run_encoding_checks.sh`, the DD12a(i) Python block): a hand-written alternation of
ten entry and helper NAMES and of nine RETURN TYPES, plus the hand lists `TWINNED`, the
`span_ci_helper` mapping, and the residual keys of `agg` and of the floor tuple. Its own comments
record three drifts of those lists ([VAR]'s `int` return type, the `span_ci_` rename's KeyError,
[CLS-TREE]'s `decode`). Stage 1 replaces them with the seam's own answer:
1. **A seam function** (enc.h/enc.c) `[r3-1106 FIXIND-6: the side-emission condition is one predicate both the emitter and this function call]`: `void pcrec_enc_entry_symbols(const PcrecEnc *e, unsigned id,
   void (*each)(const char *sym, void *u), void *u)`. It names every file-scope symbol entry `id`'s
   emission DEFINES: each `$_<ident>` that opens a column-0 declarator (a function head or a table)
   in the row's `defs` text, plus what enc.c itself emits beside a row (today only
   `SPAN_CASELESS_UCP`'s Latin-1 fold table, written by `enc_emit_latin1_fold_table`). It sits beside
   the code that emits those symbols, so the list cannot drift from the emission.
2. **A test reader**, `tests/codegen/enc_entry_list.c`, linked against `build/libpcrec.a` (the
   `tests/utf8/startbnd_backend_check.c` precedent, which reads backend rows directly). For every
   backend in the registry and every row it prints `backend <TAB> id <TAB> inline|outline <TAB>
   symbols...`, and a member column for `PCREC_ENC_BOUNDARY_ENTRIES` (K49, below).
3. **DD12a(i)'s Python reads that table** (its path is an argument) and derives:
   - the head matcher: a column-0 line whose declarator is `<prefix>_<sym>` or `<prefix>__<sym>`
     followed by `(` or `[`, after ANY return-type tokens. Both of `SIG_RE`'s alternations go;
   - `TWINNED` = the `outline` entries' symbols;
   - the counter KEY = the entry, so a helper symbol counts under the entry whose text defines it
     (the `span_ci_helper` mapping goes);
   - `[r3-1106 FIXIND-1]` rule (b) is keyed by the entry a row STANDS FOR (the reader's `stands-for`
     column: `SPAN_CASELESS_UCP` → `SPAN_CASELESS`), so a substitute row and its original count as
     one key. As first written: rule (b)'s per-pair symmetry compares, per entry, PRESENCE on each side, and admits presence on
     one side only where the reader lists the entry in that backend alone (today `var_valid` and
     `decode`, utf8 only, and the UCP caseless compare, byte only);
   - rule (a)'s floor: every entry the reader lists is reached at least once across the run, on the
     side(s) that carry it. The residual keys of `agg` and of the floor tuple come from the reader.
   Regions (2)-(5) are fields, stamps and selections, not entries, and are unchanged.
   The legacy `span_ci_decode` alias goes too: DD12a(i) re-emits every pair from the current
   compiler, so no artifact from before [CLS-TREE] S4 reaches it.
4. **One witness joins the explicit list:** `(?<=a{1,2})x` (and `[r3-1106 FIXIND-2]` `(*UCP)(?i)(a)\1x`, for the byte-only UCP row). It reaches `back_step` and `fwd_step`
   under both encodings. Without it the derived floor is red, which is the point: a new entry
   cannot pass DD12a(i) without a witness.
5. **Re-validation (the section's own (d))**, in a throwaway tree: the existing plant before
   `_accept:` stays red; a plant that drops one symbol from `pcrec_enc_entry_symbols` turns the
   section red (the unexcised definitions differ); the `fwd_step`-inlined plant of §7 turns it red
   under `-e utf8`.
- **Proportion.** About 40 lines in enc.c, a reader of about 60 lines, and one Python block whose
  hand lists shrink. That is proportionate to stage 1, and it deletes the lists whose drift the
  file records three times, so the named-region fallback is NOT taken. Had it been, the entry
  form would still make the step a member of region (1): the fallback is "add `fwd_step` to
  `SIG_RE`, `agg` and the floor tuple by hand", the `$_back_step` precedent, not a region (6).

**K49 reads its agreement sites FROM THE SEAM `[r2-1106 F1]`.**
1. enc.h declares, beside the entry enum, `PCREC_ENC_BOUNDARY_ENTRIES` = `PCREC_ENCE_NEXT_POS |
   PCREC_ENCE_FWD_STEP`: the entries that spell the boundary rule, with the contract each member
   meets, `entry(s, n, pos) == next_pos(s, n, pos)` for every `pos < n`. A new boundary-spelling
   entry joins the mask where its contract is written. (A `PcrecEncEntry` column was the
   alternative; a mask does not touch every positional row of both backends, D58 addendum 2 item
   2's reason.)
2. The reader prints the mask's members and their symbols per backend.
3. The check compiles one witness per encoding that carries every member (`(?<=a{1,2})x`,
   `--engine=vm`; `next_pos` is always in the mask). Its driver `#include`s the artifact rather
   than linking it, so the `static inline` members are callable. For every cell of today's
   alphabet sweep and every member other than `next_pos`, it sweeps every bound `b` in `(pos, n]`
   and requires `member(s, b, pos) == next_pos(s, b, pos)`.
4. Non-vacuity per member, as today per encoding: under `byte` every answer is `pos + 1`; under
   `utf8` at least one is not. The member count is printed and floored (2 per encoding today), so
   a member that leaves the witness's mask is red (K35).
5. The retry advance keeps its own extraction, anchored on the retry loop's guard line. `advance`
   is a FIELD, not an entry, and making it one would move every byte artifact (enc.h's own reason
   it is text). This is the one site K49 still finds by anchor, and it is the one splice DD-12 (7)
   admits.

**Other readers of the new entry.**
- DD12a(ii) (the signature-identity check, same file): its `sigs_of` name list comes from the same
  reader (entries both backends carry), and a second witness, `(?<=a{1,2})x`, is compared beside
  `(?i)(?<=ab)(b)\1x`, so `fwd_step`'s signature is compared too.
- [M5-SEAM] (`tests/codegen/run_codegen_tests.sh`): `INLINE_RESID` gains `rx_fwd_step` BY HAND.
  That check states its expectation from the test on purpose (its header, R32 E7/C2: "the
  expectation comes from the test, not from the artifact"), so it is not derived. The new fixture
  `residlbrange` declares `fwd_step:1` (§7); existing fixtures are unchanged, since the entry is
  absent from their masks.

**[VMREC]'s member list, and its home `[r2-1106 F7]`.** Ruling 7 makes the list a condition. Its
home is a new long-form body, `docs/design/plan_row_bodies/VMREC.md`, written directly as a body
(the `BOXQUEUE.md` and `CAP-SPAN.md` precedent) by the stage-1 build commit, when the members
exist. The same commit adds it to the [VMREC] row's refs line and to that directory's CLAUDE.md.
Its entries, each with the declared effect (c) will read:
- `VSK_STEP_CHAR`: writes the subject cursor; reads the cursor, one slot (`POS`) and the subject;
  calls the seam entry `$_fwd_step`;
- `VL_LB_COUNT`: an untrailed local, one per artifact, live only between a `range` branch's guard
  and its first push;
- the `VSK_BACKSTEP` local count operand (`byloc`, `x`): reads that local;
- two operands that read the local through TEXT rather than as a record field: the decrement's
  src and the far `VK_WORK` count. Existing `rv` locals have the same shape, so (c)'s rule "every
  analysed operand is printed by its renderer or carried as a record field" lists them with the
  `rv` reads rather than treating them as new.

## 6. Staging and acceptance gates

**Stage 0 (no code): D27 extract and tests first.** A spec-first author (D27, recommended: §9)
writes the cells from §7.4's revised spec text and a `vlb_d27_extract.md` cut from this note. The
oracle is libpcre2 10.46.

**Stage 1: `range` (B), capability.** Scope:
- the width rule (§5.2), with both lookbehind ceilings;
- the loop (§5.1) and the emission table (§5.1b);
- the end-check split (§5.3) and budgets (§5.5), the trail term included `[r6 V1]` (`[r-cursor]`:
  `2 + range branches`);
- the two `limits.def` rows (§5.2a);
- spec hunks (§10);
- 32 corpus rows (24 distinct) flipped from refusal to match cells (vlbinv §4; population.tsv's
  `B_loop` = `yes` and `yes(deferred path)`) `[r6 V12]`. Rev 1 said 36, which counted the 4
  backreference rows (`(a)(?<=\1)x` ×2, `(a|bc)(?<=\1)x` ×2). Those stay refused until stage 2. The
  `${v}` row stays refused;
- **the [DD-14.LB] amendment's ruled refusal is REVERSED, deliberately** `[r6 V10]`. The
  amendment (2026-08-24, `sr_d27_extract.md` §3.4(d), recorded "as a RULING";
  plan_completed.md [DD-14.LB]: "a RULED perr (tier 2)") refuses a call that is a lookbehind's one
  top-level branch when its callee has different fixed widths, though PCRE2 accepts it. That
  refusal was a consequence of the missing candidate loop. With the loop, the two deferred-path
  rows compile and answer as libpcre2 does: `^(?(DEFINE)(?<g>a|ab))ab(?<=(?&g))$` (ACCEPT, lb 2)
  and `^(?:(?<g>a|ab)){0}ab(?<=(?&g))$` (ACCEPT, lb 2; both [0-2] on `ab`). The build owes a
  decision entry that says so (text in §10);
- **the D27 material that states the refusal moves, through its owners** `[r6 V10]`:
  - both existing extracts are RE-CUT from their sources (docs/design/CLAUDE.md: never edited
    independently). They are `docs/design/la_d27_extract.md` (the G2 row, "pcrec REFUSES these
    too ... the author must not write a match expectation", and its §2.5 refusal lines) and
    `docs/design/sr_d27_extract.md` §3.4(d) (the amendment). The manager cuts them, as for the
    existing extracts, beside the new `vlb_d27_extract.md`;
  - the D27-owned corpora pin the refusal: `tests/lookaround/d27/` (`gen_refusals.py`,
    `refusals.rxt`, `spellings.rxt`) and `tests/recursion/d27/` (`sr_interactions.rxt`'s
    [DD-14.LB] cell and its `sr_gen.py`/`sr_check.py` entries, `sr_wrapped.rxt`). They are
    flipped by stage 0's D27 author from the re-cut extracts, not by the build lane. If no author
    is chartered, the manager rules each flip in the landing commit and names the cells.

Gates:
1. **Oracle differential, libpcre2 10.46**, run by `tests/lookaround/run_lookaround_diff.sh` (every
   start offset, every group span), extended by a section for these cells `[r6 V12]`. Rev 1 said
   "PC-3's harness". PC-3 is `tests/registry/pcre2_check.c`, the registry's COMPILE check, not a
   match differential.
   - The cell set: every spelling × {capturing, non-capturing} × {group alternation, bounded
     quantifier, nested quantifier, nested lookaround, atomic/possessive inside, call to a bounded
     group}. Subjects hit:
     - each length, and the clamp;
     - the end-check backtrack, including a greedy tail quantifier (W3b);
     - the non-atomic retry;
     - a varying branch followed by another branch (W11);
     - `startpos > 0`;
     - byte and UTF-8;
     - `[r-cursor]` ill-formed UTF-8 subjects: a stray continuation byte AT the cursor, and an
       ill-formed run within `hi` characters before it. These are compared against libpcre2 under
       `PCRE2_MATCH_INVALID_UTF`, which is pcrec's own reading of an ill-formed subject
       (utf8_design.md §2.6). The cells are W13 and W15's (§7).
   - 0 differences, outside one named class `[r3 F7]`: `PCRE2_UTF` × `startpos > 0` × a body whose
     backward reach exceeds LB (`\b`/`\B` or a nested lookbehind at a candidate's far edge). That is
     D142 item 3's STATED DIVERGENCE (`match_api.md` §9.4¶8; `CLIP` in `tests/utfcheck`).
   - Those cells stay IN the population as expected-divergent. They are compared against D142's
     rule (pcrec gives the byte-mode answer) and counted on their own line, so the population count
     stays honest. The simulate lens measured 7,776 such cells at offset 3 and 5,012 at offset 4.
   - The generator counts its own population and its expected-divergent subset (K35). Both are
     pinned with floors.
   - `[r2-1106 F6]` **The harness's encoding modes.** `run_lookaround_diff.sh` and its shared oracle
     `tests/backrefs/bref_oracle.py` have no encoding option today (rev 3 named them anyway). The
     build extends the shared oracle with a per-cell MODE column and the diff script with the
     matching pcrec flag. Three modes, named:
     - `byte`: libpcre2 options 0, pcrec `-e byte`. Today's behaviour, and the default when the
       column is absent, so the backrefs and atomic-groups callers of the oracle do not move;
     - `utf8`: libpcre2 `PCRE2_UTF`, pcrec `-e utf8`, well-formed subjects only (the generator
       asserts each subject is valid UTF-8 in this mode; an oracle UTF error is a harness failure,
       not a cell);
     - `utf8-invalid`: libpcre2 `PCRE2_UTF | PCRE2_MATCH_INVALID_UTF`, pcrec `-e utf8`, the
       ill-formed subjects (W13, W15 and the generated ill-formed cells), pcrec's own reading
       (utf8_design.md §2.6).
     The ctypes binding (`pcre2_ctypes.py`) already takes compile `options`; its `PCRE2_UTF`
     constant is marked "not used" today. In both UTF modes the start-offset sweep covers
     character boundaries only (a mid-character start is K50's domain, `tests/utf8`), and the
     skipped offsets are counted. The population is counted and floored PER MODE (K35), with the
     D142 expected-divergent subset counted per UTF mode.
   - A `PCREC_ERR_FRAMES` is a difference, not a give-up to excuse `[r6 V1]`: no gate-1 cell is
     near the trail clamp, so the trail term makes every cell fit.
2. **Identity, by `tests/codegen/run_recursion_identity.sh`** `[r6 V7]`. Every corpus artifact
   containing a lookbehind is byte-identical (G2; owner question 1). That instrument compares every
   call-free corpus pattern against `$FILEPIN` (whole file) and `$ABASEPIN` (program region). It
   HARD-FAILS a call-free pattern that one build accepts and the other refuses. Stage 1 flips 22
   distinct call-free patterns (30 rows) from refused to compiled, so the gate is red BY
   CONSTRUCTION on the landing until it is re-pinned. The procedure:
   - run it against the pre-landing pins;
   - require `differing = 0`;
   - require the refusal-mismatch set to equal EXACTLY the flipped manifest. The build counts that
     manifest from `vlbinv_evidence/population.tsv` (K35), and 22/30 is the expected value at this
     freeze. The 2 call-bearing deferred rows are compared by the gate's call-bearing arm;
   - then re-pin `$FILEPIN`/`$ABASEPIN` in the landing's own commit, the gate's documented
     "moves on purpose" route. Under (A) that is not an abi bump.
   - Under (B), the same re-pin carries the abi number, and the `differing` population is every
     lookbehind artifact.
   - `tests/lookaround/run_lookaround_identity.sh` (default `STRICT_ALL=0`) compares only the
     lookaround-FREE bucket, so it does not carry G2.
3. **Accept set ⊆ PCRE2's, and the classification control `[r3 F2, F4]`.**
   - Every cell pcrec compiles, libpcre2 compiles: 0 exceptions, outside the one stated
     divergence `[r6 V6]`. That is an unbounded repeat of a zero-width body in a lookbehind branch
     (`(?:)*`, `(?:\b)*`, `(?:)+`, `(?:(?=b))*`, `(?:a{0})*`), which pcrec accepts and libpcre2
     refuses (err 125). The generator crosses "nested lookaround" and "bounded quantifier" with
     such a repeat, so the class is IN the population. Its cells are counted on their own line, like
     gate 1's D142 cells. The classification control excludes them by the same rule, since
     libpcre2 at `max_varlookbehind = 0` refuses them for a reason that is not width.
   - **G1's accept-set measurable holds at stage 1 only if the 65535 ceiling rides stage 1**
     `[r6 V15]` (owner question 2). If it does not, the ceiling cells move to the ceiling's own row,
     and G1 is stated false until that row lands.
   - The boundary cells are in the set:
     - cap: `a{1,255}`/`a{1,256}`, `a{255}|b{1,2}`/`a{256}|b{1,2}`, UTF `é{1,255}`/`é{1,256}`;
     - ceiling: `(?<=a{65535})x`/`(?<=a{65535}b)x` and `(?:a{1000}){65}`/`{66}`.
   - For every cell, pcrec's per-branch "one length" judgment must equal libpcre2's accept/refuse at
     `max_varlookbehind = 0`. libpcre2 at 0 accepts exactly the lookbehinds with no varying branch.
     This is the independent check that §5.2's range is exact. pcrec's judgment is read from the
     `--emit-ir` label role (§5.1b, role text 1: "fixed width %d" against "width %d..%d")
     `[r6 V5]`.
4. **Budget cell.** The variable twin of §3.7's long-subject leading-lookbehind cell gives the same
   answer as libpcre2, or a documented `PCREC_ERR_WORK` at a stated subject size (§5.5). It never
   gives `PCREC_ERR_FRAMES` (the trail term, §5.5) `[r6 V1]`.
5. **Sabotage.** The rows of §7 are each red in their sabotaged build and green in the correct one.
   S136 is re-aimed as §7 spells it (F9). S133, S134 and S-U4 move as §7 lists `[r6 V8]`.
   `[r2-1106 F5]` S123 keeps its one anchored site (§5.6), and the new `fwd_step` rows of §7 are
   in the set.
6. **`[r2-1106 F1]` The encoding checks.** `make test-encoding-checks`'s `run_encoding_checks.sh` `[r3-1106 READY-5]` is green
   with the derivations of §5.6: DD12a(i) (region (1) from the seam reader, the derived floor met
   by `(?<=a{1,2})x`, the re-validation plants red), DD12a(ii) (`fwd_step`'s signature identical),
   and K49 (both boundary members agree with `next_pos`, member count 2 per encoding).

**The stage-1 build units, complete `[r2-1106]`.** Each unit names what it changes and every
reader of that change. "New" means a file the unit adds. The landing is one change (D80: the spec
hunks ride it).

| unit | changes | readers that move with it |
|---|---|---|
| U1 width rule and limits | `pcrec_cwmin`/`pcrec_cwmax` as an exact range per branch; the 255 cap and 65535 ceiling (§5.2); two `limits.def` rows (§5.2a) | `src/parse/mod_lookaround.c`'s refusal arm (deleted for bounded bodies) and the refusal TEXT readers of §10; `--list-limits`/`pcrec_limits_tsv`, `limits_check.sh`'s name manifest and its count 78 → 80; the mrl.c header sentences of §5.2; `[r3-1106 READY-7]` the stored widths representation (`const int *widths` → a pair per branch, internal.h and its comment) and its readers `la_lb_raise`, the hook, `pcrec_lookaround_fix_widths`, `vm_look_behind`, `vm_count_slots_look`, `vm_cost_look`; `LA_MSG_MAX`'s comment |
| U2 the loop and the emission table | `vm_look_behind_branch` (the `range` row: guard, `lo_i` back-step through the one existing builder line, `LO_i`, `K`, far step and retry, `L_try`/`L_body`/`L_end`/`L_adv`/`L_n`), `vm_look_behind`'s label allocation (`range` branches only), the end-check split (§5.3) | the count pass (`vm_count_slots_look`: push count, `nlblow`), `vm_cost_look` (trail `2 + range branches`, header paragraph), the role and note texts (§5.1b) and the stale 160-byte comment, gate 3's label phrasing, `match_api.md` §4¶6's INTERNAL comments (§10) |
| U3 slot sub-block | `nlblow`/`nlblow_total`, `vm_slot_lblow`, the totals step (§5.1b) | `vm_slot_name`'s `low` arm, the listing's second `low` call, `VmSnap.lblow` and `vm_build_region_saves`' range, the layout comment's `nlow` paragraph, `VmStamp.nlow` (counts both, listing only) |
| U4 record vocabulary | `VSK_STEP_CHAR`, `VL_LB_COUNT`, the `seek` operand `byloc`/`x` and `pcrec_vm_b_seek_local`, `VmFrame.lb_count`, `pcrec_vm_local_name` exported (§5.6) | `vm_r_seek` (two arms), `vm_local_name`, `pcrec_vm_stmt_frame`'s declarations, `vm_emit_search_body` (the frame's producer) `[r3-1106 READY-6]`, `docs/design/stream/arev.md`'s VmSeek member count `[r3-1106 READY-9]`, `vm_stmt.h`'s enum comments; NEW `docs/design/plan_row_bodies/VMREC.md` + the [VMREC] refs line + that directory's CLAUDE.md |
| U5 the seam entry | `PCREC_ENCE_FWD_STEP`, a row in each backend, `PCREC_ENC_BOUNDARY_ENTRIES`, `pcrec_enc_entry_symbols` (§5.6) | the mask OR in `vm_look_behind_branch`; src/enc/CLAUDE.md; `match_api.md` §3¶2 (§10); the landing's decision entry |
| U6 checks | DD12a(i) derivation, DD12a(ii) list and witness, K49 boundary sites (§5.6); NEW `tests/codegen/enc_entry_list.c`; [M5-SEAM]'s `INLINE_RESID` and the `residlbrange` fixtures (§7); gate 1's oracle modes (`bref_oracle.py`, `run_lookaround_diff.sh`) and its new cell section | tests/codegen/CLAUDE.md (the new reader), tests/lookaround/CLAUDE.md, `docs/testing.md` where it describes DD12a(i), K49 or gate-1's harness; `[r3-1106 FIXIND-3, READY-2..4, READY-9]` the `resid_backdecl` guard 7 → 9 and its header, an exact `fwd_step` guard (= 2), `writers.tsv` A4, `run_partlayout.py`'s `sec_seam`, the c1 nm arm's fixture list, K49's header; `pcre2_ctypes.py` (UTF-8 pattern encoding, `PCRE2_MATCH_INVALID_UTF`, a compile context for `max_varlookbehind`) and `tests/backrefs/CLAUDE.md`; gate 3's accept-set/classification harness, gate 4's budget cell, DD12a(i)'s re-validation plants, W-low's codegen detector, K49's member floor |
| U7 corpus and pins | 32 rows (24 distinct) flipped from refusal to match cells; gate 2's re-pin of `$FILEPIN`/`$ABASEPIN` (§6 gate 2) | the start-set mover manifests, axes allowances and size tripwires a corpus change moves (found by `make test`, BOILERPLATE's delivery bar); the D27 extracts and corpora (§6 stage 1, owned as stated there); `[r3-1106 READY-8]` `run_lookaround_diff.sh`'s exact `NPO` guard, S136's `SAB_DOC_FIGURE` |
| U8 sabotage rows | §7's new rows (W1-W16, W-low, the `fwd_step` rows), S133/S134 twins, S136 re-aimed, S-U4 re-aimed, W12's mechanism confirmed | `tests/mech/` row headers and their `SAB_DOC_FIGURE`s; `REACH_ONLY=1` run for moved witnesses; `[r3-1106 READY-1]` S133/S134's `SAB_BEFORE`/`SAB_AFTER` re-cut; `[r3-1106 READY-4]` W-low's asan confirmation and `--work-budget` compile |
| U9 spec hunks | §10's list | `make test-spec-history`, the spec's own anchors |

**Stage 2 as rev 1-4 wrote it: SUPERSEDED by §6.2 (rev 5) `[vlb2]`, kept as the record.** Review
2026-11-10 r3 vlb2 refuted or completed every bullet below. §6.2 is the stage-2 design; where a
bullet here disagrees with §6.2, §6.2 holds. The main refutations: the "per-group memo" is a
fixpoint over calls AND references (F1); references through a call are accepted by libpcre2
(F2); the width was not scoped to the lookbehind (F3); the refusal list misses reference cycles
and refuses a self-reference that is off the width path (F1, F6); K127 is not a home for a
recursive group (F5); the mrl.c sentence the last bullet schedules no longer exists (F12).

**Stage 2: backreferences in a lookbehind (B+) `[r3 F2, F3, F5]`.** Rev 0 said: "`pcrec_cwmax(A_BREF)`
= the widest group it can name (union over duplicate names)". That is refuted: it sets one end
only, and it accepts what libpcre2 refuses. Rev 1:

- **Width: both ends from the named group.** Inside a lookbehind body, an `A_BREF` counts its
  group's own `[cwmin, cwmax]`. A reference to a FIXED group is a FIXED item, outside the 255 cap.
  An unset group fails rather than matching empty (absent `PCRE2_MATCH_UNSET_BACKREF`), so it does
  not pull the minimum to 0. The width is EXACT (§5.2). The mrl.c header sentence that
  "`pcrec_cwmin` answers 0 EXACTLY" for `A_BREF` is retired for this consumer.
- **Timing: the deferral and a memo.**
  - A reference may name a group not yet parsed at the parse hook: a forward reference
    (`(?<=\1)(a)`) or one written before its group inside the body (`(?<=\1(a))x`).
  - So DD-14.LB's deferral predicate widens from "the body has a call" (`pcrec_has_call`,
    src/parse/mod_lookaround.c) to "the body has a call or a backreference". The pending state is
    `widths == NULL`, filled by `pcrec_lookaround_fix_widths` in `pcrec_postresolve`.
  - That pass reads a per-group `[cwmin, cwmax]` memo. Callgraph computes callee widths today, but a
    group named only by a reference has no memo, so stage 2 adds it.
- **Refusals (libpcre2 err 125, shape 7), each with its cells:**
  - a BY-NAME reference whose name is duplicated (`(?J)`). A NUMBERED reference to such a group is
    accepted. Documented in `man pcre2pattern`; not a PCRE2 bug, so D26's addendum does not apply;
  - ANY reference in a pattern that uses `(?|` anywhere. Latent until the `branch-reset` MODULE
    lands (`pattern_language.md` §8.1's table; it is not a plan row) `[r6 V12]`, but the rule is
    written now so it refuses then;
  - a reference to an unbounded group;
  - a reference to a recursive group (K127's `recurses` is the existing home);
  - a reference inside the group it names (self-reference, directly or through a call). Without this
    rule, a naive "width of group 1" recurses or reads a half-built memo.
- **The acceptance table** (the ruling lens's, re-run in `vlbrev1_evidence/cells.out` where marked
  †):

  | shape | cell | libpcre2 10.46 | stage 2 |
  |---|---|---|---|
  | back, varying group | `(a\|bc)(?<=\1)x` † | ACCEPT, lb 2 | accept, `range` [1,2] |
  | back, fixed group | `(a)(?<=\1)x` | ACCEPT, lb 1 | accept, `one-length` 1 |
  | back, fixed group over the cap | `(a{300})(?<=\1)x` † | ACCEPT, lb 300 | accept, `one-length` 300 |
  | fixed reference beside a long fixed branch | `(a)(?<=\1\|b{300})x` † | ACCEPT, lb 300 | accept (no branch varies) |
  | fixed reference beside a varying branch | `(a{300})(?<=\1\|b{1,2})x` † | REJECT 200 | refuse (cap) |
  | back, cap boundary | `(a{1,255})(?<=\1)x` / `(a{1,256})…` | ACCEPT 255 / REJECT 200 | same |
  | inside | `(?<=(a\|bc)\1)x` † | ACCEPT, lb 4 | accept, [2,4] |
  | inside, fixed | `(?<=(a)\1)x` † | ACCEPT, lb 2 | accept, `one-length` 2 |
  | inside, written before its group | `(?<=\1(a))x` † | ACCEPT, lb 2 | accept (deferral) |
  | forward | `(?<=\1)(a)` †, `(?<=\g{+1})(a)x` | ACCEPT, lb 1 | accept (deferral) |
  | forward, fixed over the cap | `(?<=\1)(a{300})x` † | ACCEPT, lb 300 | accept (deferral) |
  | unset group | `(a)?(?<=\1)x` † | ACCEPT, lb 1 | accept, [1,1] |
  | numbered reference to a duplicate-named group | `(?J)(?<n>a)\|(?<n>bc)(?<=\1)x` † | ACCEPT, lb 1 | accept |
  | duplicate name | `(?J)(?:(?<n>a)\|(?<n>b))(?<=\k<n>)x` †, `(?J)(?<n>a)(?<n>b)?(?<=\k<n>)x` †, `(?J)(?<n>a)\|(?<n>bc)(?<=\k<n>)x` † | REJECT 125 | refuse |
  | branch reset anywhere | `(?\|(a)\|(b))(?<=\1)x` †, `(?\|x)(a)(?<=\1)x` †, `(?\|(a)\|(b))(c)(?<=\2)x` † | REJECT 125 | refuse (latent) |
  | unbounded group | `(a+)(?<=\1)x` † | REJECT 125 | refuse |
  | recursive group | `(a(?1)?)(?<=\1)x` † | REJECT 125 | refuse |
  | self-reference | `(?<=(a\1))x` † | REJECT 125 | refuse |

  The full 40-row table with match answers is `docs/dev/reviews/2026-11-05-r3-vlookbehind/ruling.md`.
  Every row there matches this rule. Gates 1-3 run over these cells plus generated reference cells.
  A reference to a group made only of an unbounded zero-width repeat inherits stage 1's stated
  divergence (§0 G1, `[r6 V6]`): accepted, and counted on its own line.
- **The fixed-group half needs none of stage 1's loop.** A branch made only of one-length items and
  references to fixed groups is a `one-length` branch: today's emission. Only the width memo, the
  deferral and the refusals are new. Stage 2 also closes a gap on FIXED-width lookbehinds: pcrec
  accepts no backreference lookbehind today, though libpcre2 accepts 23 of the 29 shapes probed.
  The owner's ordering ruling stands (the range loop first); this records that the order is a
  choice, not a dependency.
- **The `pcrec_cwmax` header comment** (src/opt/mrl.c) claims a lookbehind branch containing a
  backreference "is therefore never fixed-width — which is the answer libpcre2 gives too". That is
  false at 10.46: `(a)(?<=\1)x` is accepted, lb 1. The fix rides the stage-2 build (PLAN).

### 6.2 Stage 2 (rev 5.4): backreferences in a lookbehind `[vlb2]` `[vlb3]` `[vlb4]` `[r124]` `[r127]`

The build lane's input for stage 2. `[r124 AGG-5]` The owner's build go is recorded in the plan
row [VLOOKBEHIND] (build go: Frank 2026-11-10); no verbatim record of his words exists, so this note
quotes none. The owner lifted the lookaround pause on 2026-12-01 (lookaround-pause-lift: confirm),
and the accepted `docs/design/checkers/checkers_arch.md` ("Placing the lookaround work") places stage 2
OUTSIDE the lookaround product family; review r124's aggregation lens found no second mechanism
(§6.2.9's register paragraph). `[r124]` Rev 5.3 is briefed to the build after ONE fix-induced
critic has checked the CLEAN mark's soundness argument, the evaluation order and a complexity
re-derivation (the review's rulings). `[vlb3]` The lane is briefed after rev 5.1 lands and ONE
readiness critic has checked the rev 5.1 diff (review r5 vlb3's recommendation). `[vlb4]` That
critic (review r6 vlb4) found every unit READY WITH TEXT FIXES; the lane is briefed after rev 5.2
lands and ONE critic has diff-checked it (the review's RULINGS). `[r127]` That critic (review
r127 vlb6) found the CLEAN mark SOUND and the walk linear, and found one cost hole that rev 5.4
closes (the saturation shortcut). After rev 5.4 the build lane follows with no further design
round; its code round carries a soundness lens on the saturation argument and on the node-keyed
mark. Stage 2 adds NO
emission row: a branch whose items are one-length items and references to fixed groups is stage
1's `one-length` row, and any other bounded branch is its `range` row (§5.1b). The review's
soundness lens ran stage 1's real emitted loop with the reference compare spliced in: 27 shapes,
774,000+ answers, 0 divergences where stage 2 accepts. So everything new is WHICH patterns
compile, and what moves when they do.

Rev 5.1's own cells: `docs/dev/lanes/vlbrev51_evidence/` (`cells51*.out`: libpcre2 10.46 with the
refusal OFFSET, `ora2.py`; `pcrec_head51*.out`: pcrec at main `3a190b8d7`'s source, single
compiles, `--features all`). Where a cell below gives an offset, it is from those files. `[vlb4]` Rev
5.2's cells: `docs/dev/lanes/vlbrev52_evidence/` (`cells52_*.out`, libpcre2 10.46 through the same
`ora2.py`; `pcrec_head52_*.out`, pcrec built from main's source at 06:59 on 2026-11-10, before
`e813451b6`, whose changes do not touch the lookbehind code; `k_calltwin_run.out`, the K-row's
matcher run).

#### 6.2.1 The width: one group table `[vlb2 F1, F2, F16]` `[vlb3 G1, G3, G10, G11]`

**The family it joins (F16).** Four mechanisms in the tree answer "what is group g's X, where X
composes through g's body, a call to h reads h's X, and a reference to h reads h's X":
1. callgraph's per-target fixpoints, `minw`, `cwmin` and `cwmax` (src/opt/callgraph.c,
   `pcrec_callgraph_build`). Rows are CALL TARGETS, values are published onto `A_CALL` nodes, and
   a reference is opaque (the `A_BREF` arms of `pcrec_cwmin`/`pcrec_cwmax` answer 0 / ANY);
2. possessify's capture fact (src/opt/possessify.c, `struct PossCap`, `cap_build`,
   `[r124 V12-5]` first_eval's `FK_CAPG` frames: since K147 group resolution runs on an explicit
   stack, and `cap_group` is gone). Rows are GROUP NUMBERS (lookaround and DEFINE bodies
   included), a reference cycle answers WIDEN through a `CF_BUSY` in-progress state, and
   `PCREC_MAX_POSS_REF_DEPTH` bounds that explicit stack's frames (before K147 it bounded the C
   stack);
3. K127's length reachability (callgraph.c, `cg_length_calls` and
   `pcrec_callgraph_lookbehind_recurses`). It follows calls on the width path, and its `A_BREF`
   arm returns;
4. stage 2's width, which must see both edge kinds.

Stage 2 builds the fourth as COLUMNS OF THE FIRST'S TABLE, with the third's edge walk widened,
and not as a fourth walker (the manager's F1 ruling; memory
pcrec-general-mechanisms-not-special-cases). Possessify's capture fact is the house precedent for
keying by group number. It stays its own fold: its lattice is a first-character set, and its
`CF_BUSY` mark answers a question a Kleene iteration does not need to ask (review r5 vlb3
re-checked this).

`[r127 COST-6]` **That argument is about the TABLE. The judging WALK (§6.2.2) is possessify's
sibling.** possessify.c keeps a per-group three-state `CF_UNKNOWN`/`CF_BUSY`/`CF_DONE` on an
explicit frame stack (`FK_REP`, `FK_CAT`, `FK_ALT`, `FK_BREF`, `FK_CAPG`), capped by
`PCREC_MAX_POSS_REF_DEPTH`. The judging walk keeps the same state: its on-path bit is `CF_BUSY`,
its CLEAN mark is `CF_DONE` (set at return, as `CF_DONE` is), and it too runs on an explicit stack
(uncapped). With V1's Tarjan (also a DFS over the group graph on an explicit stack), the tree will
hold three group-graph DFS drivers. Stage 2 builds them as written. The general form (one driver,
explicit frames, per-group UNKNOWN/BUSY/DONE, edges = READS restricted by a parameter) and its
unlocks are NOTED in G21's list (§16f); nothing is built for it.

`[vlb3 G11]` **Rev 5's column was a second loop, not a column.** It shared only the root index and
the loop's shape with callgraph's table. Its row set, index, storage, timing and loop were its
own, and it existed when `cx->callgraph` was NULL. So `cwmax(target)` would have existed twice for
a pattern with calls and a deferred lookbehind, and callgraph's `cwmin` fixpoint would have lost
its only reader. The manager ruled ONE table (G11). Rev 5.1 specifies it:

**The table, concretely.**
- **One table, keyed by GROUP NUMBER** (0 is the whole pattern, the `(?R)` target, as in
  `struct CallGraph`). Its rows are the call targets plus the groups a deferred lookbehind's
  width path reaches (below). `[vlb4 RDY-8]` Target t's row IS row t: the per-target COLUMN
  arrays (`minw`, `cwmax`) move into the table, indexed by group number. `cg_index` stays only
  for `struct CallGraph`'s own target-indexed arrays (`reach`, `site`, `splice`, `exp`, `body`),
  which do not move. Duplicate numbers arise only under `(?|`, which is refused (§6.2.2's
  latent rule; G13's PLAN row).
  - `[r124 COMPLEXITY-3]` **Every column read and every edge mark indexes by group number,
    O(1).** The publish step and the widened edge walk stop calling `cg_index`, which is a
    LINEAR search over the targets (callgraph.c `cg_index`), called today inside every publish
    callback (`cg_minw_publish`, `cg_cwmax_publish`, `cg_cwmin_publish`) for every `A_CALL`,
    every round, and in `cg_length_calls`' `A_CALL` arm: T rounds × C calls × T (the review's
    term 3). Where `struct CallGraph`'s own target-indexed arrays need a target's index, they
    read a group → index array built ONCE (O(G)), never a scan. `[r127 COST-4(d)]` **The array
    lives IN `struct CallGraph`**, not in the build's locals, because emission reads a target's
    index too: the exported wrapper `pcrec_callgraph_index` (callgraph.c, declared in internal.h)
    is `cg_index`'s linear scan today, and src/gen/emit_vm.c calls it per `A_CALL` at five sites
    (`grep -n pcrec_callgraph_index src/gen/emit_vm.c`, run here: 5 hits). The wrapper reads the
    array, O(1); left on the scan, emission keeps an O(C·T) term. The review's terms 1 and 2 (the
    Warshall closure and `cg_eligibility`'s rounds, cubic in T: 5.74 s CPU at T = 2000) are
    pre-existing and are K164's; V1 keeps `reach`, `site` and the eligibility evaluation, so
    they stay until K164 lands.
- **Built once, at `pcrec_callgraph_build`'s position**, over the FINAL tree. src/core/compile.c
  runs `pcrec_callout_sites`, `pcrec_altcls`, `pcrec_discharge_atomic`, then
  `pcrec_callgraph_build`, `pcrec_facts_seal_e1`, `pcrec_select_engine` and `pcrec_postresolve`.
  That position is the one callgraph.c's header and compile.c's comment argue for `.body` (the
  passes above it rebuild `A_CAP` nodes), so the region roots are the existing ones (`groot`,
  filled by `cg_roots`) at the existing timing. Nothing is lifted to a second timing.
- **The early return widens.** Today `pcrec_callgraph_build` returns at `if (sc.ncall == 0)
  return;`. After stage 2 it returns when the pattern has no call AND no deferred lookbehind
  (`pcrec_lookaround_width_pending`, counted by the same first scan). A pattern with neither
  still pays one walk and one array, as today.
- **Storage: the table is its own Ctx field.** `cx->callgraph` is still set only when the pattern
  has a call, because its readers must not move for a call-free pattern: `src/gen/emit_vm.c`
  (`v->cg = cx->callgraph`), `src/ir/nfa.c` (the splice bound,
  `pcrec_callgraph_ntargets(b->cx->callgraph)`) and `src/opt/lower_enc.c` (the
  `root != was && cx->callgraph` internal-error assert). `[vlb3 G16]` Rev 5's list named
  select_engine as a reader. It is not one: it reads the linkage published on `A_CALL` nodes.
  - `[r124 AGG-4]` (register row 6a's rule, applied to the one new field) **The new field has an
    accessor and named writer and readers.** callgraph.c owns it and exports an accessor (its name
    is the build's); the field's declaration in `struct Ctx` names its writer
    (`pcrec_callgraph_build`) and its readers (`pcrec_postresolve`, the judging walk and the
    lookbehind entries). The parse-layer readers (mod_lookaround.c) reach the table through the
    accessor and the entries' table parameter, never through its layout, so the parse → opt
    back-edge register row 4 names is not deepened by a layout read.
  - `[r124 V12-4]` `Ctx.callgraph`'s own comment ("Arena-owned and opaque: its readers are the
    emitter and nothing else") is false at HEAD already (nfa.c, lower_enc.c and
    `pcrec_callgraph_lookbehind_recurses` read it); V1 corrects it beside the new field.
    `tests/codegen/run_recursion_identity.sh`'s failure message ("A pattern with no call has no
    call graph — `pcrec_callgraph_build` returns at its first scan") keeps a true assertion
    (`cx->callgraph` stays NULL) with a moved reason: a call-free pattern with a deferred
    lookbehind no longer returns at the first scan.
  - `[r124 V12-7]` **The table's columns are a bound encoding of their own:** a finite value
    clamps at `PCREC_W_UNBOUNDED − 1` and `PCREC_W_UNBOUNDED` means unbounded, unlike `WidthIv`'s
    reading, where a saturated finite value reads as unbounded. facts.h's [BOUND-ENCODINGS]
    census ("The tree spells 'a bound that may be none or unbounded' three ways") gains the line.
- **One loop, and the reference treatment is a PARAMETER of it.** One Kleene loop function fills
  one column over the rows, given a recurrence and whether references are followed:
  - `minw` (bytes, references opaque): today's, published onto `A_CALL` (`cg_minw_publish`);
  - `cwmax` with references OPAQUE: today's `u.call.cwmax`/`cwmax_known`, published for the
    global readers (`pcrec_cwmax`'s `A_CALL` arm: endwin.c, startanch.c). Its values do not move;
  - with references FOLLOWED, only when a deferred lookbehind exists: `lo`, `hi` and `hs`
    (below). These are published nowhere; the lookbehind entry takes the table as a parameter
    (§6.2.3).
  - `[vlb4 RDY-8]` **Two read mechanisms, one loop.** The opaque columns KEEP publishing onto
    `A_CALL` (`cg_minw_publish`, `cg_cwmax_publish`), so `pcrec_minw` and
    `pcrec_cwmax` read the node as today, and V2 does not touch `pcrec_minw`. `[r124 COMPLEXITY-2]`
    They publish a row when its value changes, through a per-target SITE LIST (below, "The
    iteration"), not by a whole-tree visit per round. The followed
    column passes the table to its recurrence instead. The loop function takes the publish step
    as a parameter (NULL for the followed column). **Row sets:** the opaque columns fill the
    call-target rows; the followed column fills the closure from the deferred lookbehinds
    (below), call targets included.
  Today's three loops are three copies of one text (callgraph.c's `minw`, `cwmin` and `cwmax`
  blocks), so folding `minw`'s and `cwmax`'s into the one function moves no value.
- **Retired, in the same unit: the references-opaque `cwmin` fixpoint.** That is callgraph.c's
  "THE `cwmin` FIXPOINT" block, `cg_cwmin_publish` and the `u.call.cwmin` field. After stage 2
  nothing reads them. `u.call.cwmin` is read only by `pcrec_cwmin`'s `A_CALL` arm (src/opt/mrl.c).
  `pcrec_cwmin` has three callers: that fixpoint, `la_widths` (src/parse/mod_lookaround.c), which
  moves to the table's `lo`, and `tests/mrl/cwmax_check.c`, which only parses
  (`pcrec_parse_info`, no call graph) and so reads the arena's 0 today. With no table,
  `pcrec_cwmin`'s `A_CALL` arm answers 0, the safe direction callgraph.c's cwmin header already
  names. **This is a simplification and is listed as one:** one fixpoint, one publish callback
  and one `Ast` field go, and sabotage S-U10 retires with them (§6.2.7).
- **Edges: the width-path edge walk is K127's `cg_length_calls`, widened.** An `A_BREF` marks every
  group in its `u.bref.refs` set (one group, since `nrefs > 1` is refused first), and an `A_CALL`
  marks its target. `[r124 AGG-3]` **The edge step reads the kind row's READS column**
  (`pcrec_ast_row(a).reads`, src/core/kindrow.def), not a private `A_BREF`/`A_CALL` arm:
  `KREADS_REFS` (`u.bref.refs[0..nrefs)`) and `KREADS_TARGET` (`u.call.target`) are edges;
  `KREADS_ALL` and `KREADS_NONE` are not. The one difference from the column's other reader
  (atomic.c's `bref_mark_reads`, "marks the groups node `a` reads, by its kind ROW's READS
  column") is stated, not hidden: a callout (`KREADS_ALL`) reads every group, but its WIDTH does
  not depend on them (its width is its TEXT column: ANY under `consume`), so the width path's
  edge set is READS restricted to REFS and TARGET. Register row 5 rides here (§6.2.9). A
  lookahead's own references and calls are not followed (it contributes 0,
  mrl.c's `A_LOOK` arm). A repeat of maximum 0 is followed (lexical, as the walk already does for
  calls).
  - `[vlb3 G1]` A DEFINITION-ONLY node (below) is NOT followed.
  - `[vlb3 G7]` `[vlb4 RDY-1, RDY-3]` **Lookbehinds met on the way.** A lookbehind body nested in
    the walked body, or `[vlb4 RDY-3]` written inside a LOOKAHEAD there (either polarity, at any
    depth), is followed ONLY by the judging walk (§6.2.2), which answers re-entry too (one walk,
    `[vlb4 DC-9]`). Inside a
    lookahead the walk looks for lookbehinds at any depth and enters nothing else; a DEFINE body
    inside the lookahead is searched too, as libpcre2's pattern scan does
    (`((?<=\2))(a(?=(?(DEFINE)(?<=\1))))` is 125 @1, while `((?<=\2))(a(?(DEFINE)(?<=\1)))`
    compiles; pcre2-reader note `lookbehind_check_order` §4). For the bound and the
    duplicate-name rule a met lookbehind is off the path: it contributes 0 and has its own
    verdict.
  - Today the walk's `A_BREF` arm returns, and `[r124 V12-6]` its `A_LOOK` arm returns for a
    LOOKAHEAD (it follows a nested lookbehind: callgraph.c's `case A_LOOK: if
    (a->u.look.behind) { a = a->l; continue; } return;`, so `((?<=(?2)))(a(?<=(?1)))` is
    refused at HEAD). So K127 misses the lookahead-nested cycle (the HEAD call twin, §0 G1).
    The widened walk keeps the lookbehind-follow it already has, now through the judging walk.
- **Rows: the closure of those edges from every deferred lookbehind's body.** `[r124
  COMPLEXITY-6]` A FIFO WORKLIST builds it: a row is pushed when it is first marked, popped once,
  and its region's edges are read once. That costs O(rows + edges + Σ|region|). It is NOT K127's
  shape: `pcrec_callgraph_lookbehind_recurses` rescans all n targets on every `grew` pass, which
  is O(n²) per lookbehind when callees are indexed before callers, and nothing is shared across
  lookbehinds (the review measured L·G²: postresolve's share 1.60 s at G = 800 and 5.86 s at
  G = 1600, L = 2000, `manylbrev`, COMPLEXITY.md). That function retires (V1). The closure is
  built ONCE per compile, so no lookbehind count multiplies it. Call the row count n. For a
  pattern with calls, the call-target rows are the same rows the table already carries.
- **Values per row, references followed** (all in CHARACTERS, the unit of §5.2):
  - `lo` and `hi`: the group's width, `pcrec_cwmin`'s and `pcrec_cwmax`'s recurrences with
    references and calls read from the table. Emission and the two limits read these;
  - `hs`, the BOUND, which is LEXICAL. It is `hi`'s recurrence with three changes:
    - a repeat's maximum of 0 counts as 1;
    - a match-time length (a variable, a consuming callout) counts as one character
      (`pcrec_cwmax_static`'s `any` value today);
    - a definition-only node counts 0 and is not entered.
    Rule 1 (unbounded) reads `hs`, and rule 0 reads `hi` and `hs` together (§6.2.2).
  - `[vlb3 G3]` **Rev 5's `hb` is dropped.** Once rule 1 reads `hs` (G2), `hb`'s one reader was
    rule 0. Reading `hb` there, rev 5 would have refused `(?<=(?:${v}){0}x)y` and
    `(?<=(?(DEFINE)${v})x)y`, which compile at HEAD (`pcrec_head51.out`). Rule 0 on `hi` keeps them
    compiling and keeps every rule-0 verdict. Three values, not four.
- **`[vlb3 G1]` The DEFINE mark (manager ruling G1).** pcrec's DEFINE port builds `A_REP{rmin =
  rmax = 0}` (src/parse/mod_recursion.c, `pcrec_rcport_define`). The `{0}` idiom builds the same
  node. libpcre2 does not treat the two alike in a lookbehind's length: it checks a `{0}` body
  and SKIPS a DEFINE body. `(?<=a(?:b+){0})x` is REJECT 125 @0, and `(?<=a(?(DEFINE)(?<g>b+)))x`
  is ACCEPT, lb 1. Rev 5's lexical rule would have refused the second, which compiles at HEAD (a
  stage-1 regression). So:
  - the node the DEFINE port builds carries a DEFINITION-ONLY mark: a field of the `A_REP`
    payload (the name is the build's). It is a fact about the node (its body is never matched
    where it is written; it exists to be called or referenced). It is not a test of DEFINE's
    shape;
  - `[vlb4 RDY-6]` **every builder of such a node sets it:** `pcrec_rcport_define` and the
    `.rxt` definitions injection (src/parse/rxt_compose.c), which builds the same
    `A_REP{0,0}(A_CAP{base}(body))`. Its comment says the two "produce structurally identical
    trees and a check can ASSERT that"; with the mark set in both, that stays true. The
    injection sits at the ROOT today (on group 0's path only), so no answer moves that the
    review could construct; the mark goes there because it is the same fact (one fact, every
    builder);
  - every EDGE walk (the bound, the duplicate-name walk, the re-entry edges) does not enter a
    marked node, and `hs` counts it 0. `lo`/`hi` count it 0 already (its maximum is 0);
  - REGION searches still look inside it. `(a(?(DEFINE)(?<g>(?<=\1)b)))x` is REJECT 125 @17 in
    libpcre2, because group 1's region contains the lookbehind;
  - src/opt/atomic.c's group-liveness predicate ("IT IS NOT A `DEFINE` RULE, and that is
    deliberate") stays as it is. Its question is "does this node emit code", and both nodes give
    the same answer. The mark answers a different question, the lookbehind length rule's, and
    libpcre2 answers that one differently (measured above). That measurement is the problem
    scenario that justifies a discriminator (memory pcrec-general-mechanisms-not-special-cases);
  - every pass that rebuilds an `A_REP` node keeps the mark (the build checks it; SV12's witness
    fails if one drops it);
  - it closes a HEAD divergence: pcrec refuses `((?<=x(?(DEFINE)(?1)))a)` today, because K127's
    walk enters the DEFINE, and libpcre2 ACCEPTS it, lb 1. The `{0}` twin `((?<=x(?:(?1)){0})a)`
    stays refused by both (125 @1).
- **The iteration: one loop function, run per column.** `hi` and `hs` start at
  `PCREC_W_UNBOUNDED`, `lo` at `PCREC_MINW_MAX`, and each descends. The recurrence is the scoped
  walk of §6.2.3 over the row's region root, with the table passed in, so an `A_BREF` reads
  `tab[ref]` and an `A_CALL` reads `tab[target]`. Rev 5.2's "Each round reads the previous
  round's values. The loop runs n + 1 rounds" is withdrawn. `[r124 COMPLEXITY-2,
  ruled: the general form, no row cap]` **The evaluation order is the SCC condensation, in
  reverse topological order.** Rev 5.2's Jacobi rounds over all n rows need n rounds for a
  reference chain of length n (`(a)(\1)(\2)...(\{n−1})(?<=\n)x`), each round walking every row's
  region: O(n·Σ|region|), with Σ|region| ≤ 250·N because no node lies in more than
  `PCREC_MAX_GROUP_DEPTH` regions. Instead:
  - the loop function computes the strongly connected components of the column's row graph
    (calls for the opaque columns; calls and references for the followed one), by Tarjan's
    algorithm on an explicit stack, in O(rows + edges). Tarjan emits the components in reverse
    topological order, callees first, and the loop evaluates them in that order;
  - a TRIVIAL component (one row with no edge to itself) is evaluated ONCE: its recurrence reads
    only rows already settled. A DAG of rows therefore settles in one pass, O(rows + edges +
    Σ|region|);
  - `[r127 COST-1, COST-2, ruled: the shortcut]` a NONTRIVIAL component S (two or more rows,
    or one row with an edge to itself) of the references-FOLLOWED column is **SATURATED, not
    iterated**: right after Tarjan, every row of S keeps the top of every column (`hs = hi =
    PCREC_W_UNBOUNDED`, `lo` at its start value) and is marked settled, in O(|S|), with no round.
    Components after S read those values as they read any settled row. The argument is below
    ("Why saturating a followed component is exact"). In the OPAQUE call columns recursion is
    legal and the values are published, so there:
  - a NONTRIVIAL component S iterates inside itself only, Gauss-Seidel (a row reads the values
    this round has already written), in Tarjan's finishing order, `[r124 COMPLEXITY-7]` **until
    a round changes nothing**. A change at round |S| + 1 is an internal error (the
    superior-function round bound stated at the minw fixpoint, applied per component).
    `[r127 COST-5]` **Which way a truncation errs, per column.** Every column descends from its
    top, so a round loop stopped early leaves values ABOVE the fixpoint. For a MAXIMUM (`hi`,
    `hs`, the published `cwmax`) that over-estimate is safe; for a MINIMUM (`lo`, `minw`) it is
    UNSAFE: an over-estimated `minw` published on an `A_CALL` can make a min-length reader
    reject a matching subject. So the internal error at round |S| + 1 is a correctness guard for
    `minw`, not a nicety, and V1's one loop function carries ONE round-bound comment that says
    this per column. Today's `minw` round comment in callgraph.c ("an under-run `minw` is an
    under-estimate (safe)") states the wrong direction: the loop starts every target at
    `PCREC_MINW_MAX` and descends. The `cwmax` header's twin sentence is right for a maximum. V1
    rewrites the `minw` comment (§6.2.9). Rev 5.2's
    "the loop runs n + 1 rounds" read as a fixed round count whose only exit is the size bound
    (K159's shape); today's three loops already exit at the first unchanged round
    (callgraph.c's `if (!changed) break;`) and fail only if round n still changes, and the one
    loop keeps that;
  - **the fixpoint does not move.** Every recurrence is monotone (sums, maxima, minima, products
    by non-negative counts, the clamp) and the iteration descends from the top, so each
    Gauss-Seidel round's values lie between the Jacobi round's and the greatest fixpoint, and
    both reach the same fixpoint. Gauss-Seidel needs no more rounds than Jacobi, so the per-
    component bound holds. Gate 2's call population checks that the published `minw` and
    `cwmax` move no byte (§6.2.6);
  - **the publish step writes a SITE LIST.** The opaque columns' recurrences read a callee's
    value from its `A_CALL` nodes, so a settled row must be on its call sites before a later
    component reads them. A whole-tree publish per component would cost O(components · N), the
    cost being removed. So the first scan (which counts the `A_CALL` nodes today) also groups
    them by target, O(C), and the loop publishes a row by writing its own sites when its value
    changes. `[r127 COST-4(b)]` That is O(C) per column for trivial components. Inside a nontrivial
    OPAQUE component a row republishes its sites in every round it changes: O(Σ changes × sites),
    at most O(|S| × C_S), inside the component's stated O(|S| · Σ_S|region|). The followed column
    publishes nothing, and under the shortcut it has no in-component rounds. This replaces today's per-round
    `pcrec_ast_visit(root, cg_*_publish, ...)` visits (S171's anchor moves, §6.2.7);
  - hand-worked, not run: a forward chain `(\2)(\3)...(\n)(a)(?<=\1)x` (callee written last,
    Jacobi's worst order, n rounds today's way) is a DAG: n trivial components, one evaluation
    each. A cycle closed only under `{0}`, `(\2a)(\3a)...(b(?:\1){0})(?<=\1)x` with n groups, is
    one component; Tarjan from row 1 finishes row n first, row n's `hi` is 1 whatever row 1 holds
    (`0 × hi(1) = 0`), and Gauss-Seidel in finishing order settles every `hi` in round 1 and
    confirms in round 2 (its `hs` saturates: the `{0}` edge counts 1). Under the shortcut this
    component is followed-column and is saturated, not iterated. `[r127 COST-1]` **WITHDRAWN:**
    rev 5.3's "a component whose rows descend one per round in finishing order is not known". Review
    r127 built one: a bidirectional reference chain whose only base sits mid-chain (group i =
    `(x\g{i+1}|x\g{i-1})`, the middle group adds the alternative `a`, closed by `(?<=\g{1})y`;
    the review's `cost/gen.py ref N`). In the critic's model of the rev 5.3 text it needs n/2 + 2
    rounds under either Tarjan root order, about 2n² item visits (×3.92-3.99 per doubling,
    n = 125 to 2000; the review's model, not re-run here). libpcre2 refuses the family in
    ≤ 9 ms, and HEAD refuses it at parse in 0.00 s (the review's runs). So the stated worst case
    O(|S| · Σ_S|region|) is REACHED, and no cap binds first: lb-budget side B's row sits in the
    judging walk, which runs after the table is filled. The shortcut removes it from the followed
    column. The opaque call twin (the same groups in a DEFINE, with calls) keeps the loop. That
    term is pre-existing (today's `minw` loop is Jacobi over all targets), and K164's cubic term
    dominates it today (the review: HEAD 0.05 / 0.10 / 0.57 / 4.18 s CPU at n = 250 to 2000).
    It joins K164's row (PLAN, the manager's). Its fix shape is Knuth's generalisation of
    Dijkstra, O(E log V), which callgraph.c's `minw` comment already names as the bound's
    source.
  - `[r127 COST-1, COST-2]` **Why saturating a followed component is exact, whatever the
    iteration order.** The claim: if the followed column has a nontrivial component S, then (1)
    the pattern is REFUSED; (2) no verdict reads the `lo` or `hi` of a row of S, or of any row that
    reaches S; and (3) the only value any verdict reads there, `hs`, is UNBOUNDED, which is its
    exact fixpoint. So every member's value is the refusal's: the Gauss-Seidel fixpoint, a
    truncated round, or the top all give the same answer, blame, offset and sentence. The
    argument (reasoning; the build's code round checks it):
    - **Two dependencies, stated as facts.** (D1) Every edge of the followed column is an edge of
      the judging walk: both follow the width path's REFS and TARGET edges (`{0}` followed, a
      definition-only node not entered, a lookahead's own references and calls not followed), and
      the walk follows the edges of met lookbehinds on top. (D2) Every row of the column lies in
      the edge closure of some deferred lookbehind's body ("Rows", above), and every deferred
      lookbehind is walked (§6.2.2 step 1: judged where met, or at its own turn). **A later change
      that makes the table follow an edge the walk does not, or that skips walking a deferred
      lookbehind, breaks the shortcut.** V1's and V3's code comments name each other as this
      dependency's readers.
    - **(1) Refused.** Take a row r of S and a deferred lookbehind L whose body reaches r by column
      edges, hence by walk edges (D1, D2). No group on that route can be CLEAN: by §6.2.2's
      invariant everything reachable from a CLEAN group is CLEAN, so r would be CLEAN; but r
      reaches itself by walk edges, so r's own walk could not have returned without a stop. It
      re-reaches r either as a group on the path (r was entered by reference or call), or by a
      reference written inside r (the enclosure test), or as an inline-open group, which (F2)(b)
      shows stops. By (F1) a returned walk met no stop, a contradiction. So L's walk enters every
      group on the route unless something stops it first, and then it cannot return from r
      without a stop. Either way the compile stops: the pattern is refused.
    - **(2) No `lo`/`hi` of S is read.** Emission, gate 3's `VALID_LB` and every published fact
      never run on a refused pattern, and the followed column is published nowhere (above). In
      the refusal itself: the walk adds a group's table maximum to a running sum only after that
      group's walk RETURNS, and a group that reaches S never returns without a stop. So no running
      sum reads a row that reaches S. A lookbehind judged and passed before the stop reaches no
      row of S (its walk would have stopped), so its entries read only rows that do not reach S,
      and those settle before S or independently of it, with exact values. For the refused
      lookbehind (L, or the innermost M being walked at the stop): orders 1-3 read no width; in
      the per-branch loop of orders 4-6, a branch that reaches S has `hs` UNBOUNDED, so order 4
      refuses there before order 5 or 6 reads its `hi`; a branch that does not reach S reads
      exact values; orders 7 and 8 run only after that loop, which refuses first.
    - **(3) `hs` is exact.** A row on a cycle reads its own top value through a sum, a maximum
      or a product by a count ≥ 1 (`hs` counts a maximum of 0 as 1), so its greatest fixpoint
      is UNBOUNDED (§6.2.1, "A cycle saturates to UNBOUNDED"), and so is every row that reaches
      one. The saturation writes exactly that.
    - So the followed column's in-component loop is dead quadratic work, and the shortcut deletes
      it; the column's whole cost is O(rows + edges + Σ|region|).
  - **Sibling sites that repeat the struck premise** (below, "Termination and cost") move with
    V1: callgraph.c's Warshall comment ("needs no cap of its own — `PCREC_MAX_GROUP_DEPTH` and
    the parser's group numbering already bound it": nesting depth does not bound the count; it
    points at K164); postresolve.c's `pr_collect` comment ("bounded by a term the parser already
    bounds"; the true reason the insertion costs nothing is that `pcrec_ast_visit` is pre-order,
    so the nodes arrive in ascending `u.look.at` and the insert shifts nothing: the review's
    held probe, 8000 lookbehinds in 0.05 s); and callgraph.c's file header ("a memoised fixpoint
    over the SCC-condensed graph"), which becomes TRUE of the column loop and stays false of the
    Warshall closure and `cg_eligibility` until K164. K164's fix shape (an SCC closure) can reuse
    the loop's condensation: an unlock, not stage 2's work.
- **`[vlb3 G10]` `[vlb4 RDY-2]` Finite values clamp, so a finite length is never read as
  unbounded.** `PCREC_W_UNBOUNDED` is also the saturation value (2^40), so without a clamp a
  FINITE length past 2^40 reads as unbounded. A 25-step doubling chain gets there:
  `(a{65535})(\1\1)(\2\2)...(\25\25)(?<=\26)x` is REJECT 187 @192 in libpcre2, and rev 5 would
  print the unbounded sentence, a true refusal for a false reason (F8's class).
  - `[vlb4 RDY-2]` **Rev 5.1's clamp at the ceiling + 1 (65536) is withdrawn.** It had a reader
    rev 5.1 denied: `la_width_refusal`'s ceiling arm prints "(this one has %lld)" from `hi`. With
    rows clamped at 65536, `(a{65535})(\1\1)(?<=\2)x` (row 2 is 131070) would print "this one has
    65536", a false figure. Branch sums were not clamped (`(a{40000})(?<=\1\1)x` prints 80000),
    so the figure would be honest for some cells and false for others.
  - **The clamp is `PCREC_W_UNBOUNDED − 1`, the largest finite value, and it lives in the
    lookbehind ENTRIES' arithmetic** (§6.2.3), for every value they compute: `lo`, `hi` and `hs`,
    with or without a table. (`[vlb4 DC-1]` Not "under the lexical flag": that flag makes only
    `hs` lexical, and a clamp on `hs` alone would leave `hi` saturated, so order 5 would mark the
    branch and print rule 0's false sentence.) There, a sum or a product of two finite values
    saturates at `PCREC_W_UNBOUNDED − 1`, and only an unbounded operand (a `+`, `*` or `{n,}`
    repeat, a cycle, a match-time length) gives `PCREC_W_UNBOUNDED`. `lo` clamps the same way, so
    `lo ≤ hi` holds (today `pcrec_cwmin` saturates at `PCREC_MINW_MAX`, which equals
    `PCREC_W_UNBOUNDED`; no reader is harmed, since order 6 refuses first, but it is now stated).
    The table is filled by those entries, so its values clamp too. It is ONE place for both
    timings: a lookbehind settled at parse calls the same entries. The global `pcrec_cwmax` keeps
    `pcrec_sat_add`/`pcrec_sat_mul` as they are, so endwin and startanch do not move.
  - `[r124 V12-3, AGG-2]` **The clamp's FORM: a guarded wrapper over the house primitive, not a
    new spelling.** It cannot be `pcrec_sat_add(a, b, PCREC_W_UNBOUNDED − 1)`: `pcrec_sat_add` is
    `min(a + b, cap)` (mrl.c), so an UNBOUNDED operand would come out as U − 1, finite, and a
    cycle would read as bounded. mrl.c gains ONE clamped pair beside `pcrec_sat_add`/
    `pcrec_sat_mul`: the sum is "either operand ≥ U gives U, else `pcrec_sat_add(a, b, U − 1)`";
    the product checks a zero operand FIRST ("either operand 0 gives 0", so `UNB × 0 = 0` holds
    and §0 G1's `(?:)*` divergence survives), then the same guard over `pcrec_sat_mul(a, b, U −
    1)`. That guard is the one [PATFACTS] 3.6 deleted from callgraph.c's old copy as redundant
    (mrl.c's own note); here it is not redundant. It is THE clamped form: src/opt/CLAUDE.md's
    rule ("ONE derivation per fact ... saturating arithmetic is `pcrec_sat_add`/`pcrec_sat_mul`
    in mrl.c (ceiling as parameter) ... Do not add a second spelling") names it, and
    src/facts/desc.c's `ph_wmul` (`pcrec_sat_mul` with its ceiling one past U, plus a test) is
    its named sibling. **How the shared walk selects it:** `cwmax_walk` and `pcrec_cwmin` serve
    the global entries too, which keep the plain pair, so the arithmetic is ONE walk parameter
    beside the table and the lexical flag (the three travel together; their spelling is the
    build's), read at every arithmetic site: 9 in `cwmax_walk` and `[r127 COST-4(a)]` 7 in
    `pcrec_cwmin`, 16 in all (re-counted here at c47b241c7 by counting `pcrec_sat_add(` and
    `pcrec_sat_mul(` occurrences inside each function: `cwmax_walk` 7 + 2, `pcrec_cwmin` 6 + 1;
    rev 5.3 said 8 from review r124's count; the build re-counts). **Its check:** tests/core/sat_arith_check.c
    gains a row for the clamped pair (an unbounded operand stays U; a finite sum or product past
    U − 1 gives U − 1; `U × 0 = 0`; `0 × U = 0`), beside its existing `pcrec_vm_fadd`/`fmul`
    comparisons. Readers: src/opt/CLAUDE.md's rule, internal.h's record of the [PATFACTS] 3.6
    unification, and `PCREC_W_UNBOUNDED`'s header (internal.h: "a SATURATED-but-finite maxw is
    indistinguishable from a genuinely unbounded one ... A consumer asks `w >=
    PCREC_W_UNBOUNDED`"), which gains the one exception and its home (`[r124 V12-8]`), so a later
    reader does not "fix" the clamp back to `pcrec_sat_add`.
  - **The ceiling sentence's figure.** Below the clamp it is the true length:
    `(a{65535})(\1\1)(?<=\2)x` prints "(this one has 131070)". At the clamp the arm prints "(this
    one has more than 65535)": the 25-step chain, about 2^41 long, prints that. Gate 7 pins
    both figures (§6.2.6).
  - **Stage 1's twin closes too.** `(?<=(?:(?:a{65535}){65535}){65535})x` (about 2^48) is libpcre2
    187 @0. HEAD prints the unbounded sentence (`cells52_clamp.out`). Under the clamp it prints
    the ceiling sentence, "more than 65535". This is a stage-1 REASON move (D26 tier 2, the same
    error number class): it refuses a pattern that is refused today, with a true sentence.
  - The same chain spelled with calls is a HEAD divergence. pcrec prints the unbounded sentence;
    libpcre2 gives 187 @292 (`chain_call.txt`, `chain_call.out`). It closes too, because a call in
    a lookbehind reads the table.
  - The published references-opaque `cwmax` keeps today's values, because its global readers do
    not move.
- **No references-followed value is published onto a node.** The existing fixpoints publish onto
  `A_CALL` nodes because their readers are global (`pcrec_cwmax`'s `A_CALL` arm). The new
  column's one reader is the walk that takes the table as a parameter. That leaves no arena-zero
  hazard (callgraph.c's `cwmax_known` exists only because a bare published 0 would under-estimate)
  and no fact whose answer depends on WHEN a lazy fact was first asked (review r3 READYW-4).
- **A cycle saturates to UNBOUNDED, with no cycle test.** A row on a cycle reads its own top value
  through `pcrec_sat_add` and never descends: callgraph.c's cwmax header ("A TARGET IN A CYCLE IS
  A FIXED POINT AT UNBOUNDED, WITH NO CYCLE TEST") applies unchanged. A row that merely REACHES a
  cycle saturates too, which that header also argues.
  - **The arithmetic `hi` misses one case, and that is why `hs` is lexical.** Under `{0}`,
    `pcrec_sat_mul(0, PCREC_W_UNBOUNDED)` is 0 (mrl.c's `A_REP` arm), so `(a(?1){0})` has `hi` 1.
    libpcre2 refuses every lookbehind whose length reaches it (`(a(?1){0})(?<=\1)x`,
    `(a\1{0})(?<=\1)x`, `(a(?1){0})(?<=(?1))x`: err 125). It also refuses an unbounded construct
    hidden the same way (`(a+)(?<=\1{0}x)y`, `(?<=(?:a+){0}x)y`: err 125). PCRE2's boundedness is
    LEXICAL. Counting a maximum of 0 as 1 gives `hs` exactly that: `(a(?1){0})` has `hs`
    UNBOUNDED by saturation.
  - Lengths count `{0}` as 0: libpcre2 accepts `(a)(?<=\1{0}x)y` with lb 1, and
    `(?<=(?:a{1,300}){0}x|b{1,2})y` with lb 2 (no cap). So `lo`/`hi` keep the arithmetic.
  - `[vlb3 G4]` **Rev 5 said "only boundedness is lexical". That is not quite true.** libpcre2's
    65535 CEILING is lexical under `{0}` too, per `{0}` body and not summed:
    `(?<=(?:a{30000}b{35536}){0}x)y` is REJECT 187 @0 and its 35535 twin ACCEPTS (lb 1), while
    `(?<=(?:a{30000}){0}(?:b{30000}){0}(?:c{30000}){0}x)y` ACCEPTS (lb 1). The cap (255) is
    arithmetic, as rev 5 said. The manager ruled to STATE this class, not to close it (G4). It
    is §0 G1's second stated divergence, with its cells in §6.2.5 and its spec clause in §6.2.8.
  - The stated zero-width divergence (§0 G1) survives `hs`: `(?:)*` is `UNBOUNDED × 0 = 0` in both
    recurrences, so `((?:)*)(?<=\1)x` is still accepted.
- **Termination and cost.** Every arm is a sum, a max, a min, a product by a non-negative count or
  a constant, so the iteration is the same superior-function system as the existing columns, and
  descending from the top it terminates. `[r124 COMPLEXITY-2]` Rev 5.2 said "n is at most the
  group count, which the parser bounds" and costed the column at O(n²·size). **That premise is
  STRUCK: nothing bounds the group count.** limits.def has no pattern-wide group-COUNT row: its
  group rows are `PCREC_MAX_GROUP_DEPTH` (nesting), `PCREC_MAX_TEMPLATE_GROUP` (substitution
  templates), `PCREC_MAX_GROUP_NAME` (name bytes) and `PCREC_MAX_REVDET_BODY_GROUPS` (one
  [ENG-BREP] body's groups). The parser's two `cx->ncap++` sites (src/parse/parse.c,
  src/parse/mod_named_groups.c) check nothing (run here at e5128a7a5: `grep -n GROUP
  src/core/limits.def`, `grep -n "ncap++" src/parse/*.c`). The cost per column is now: the condensation, O(rows + edges); one evaluation
  per trivial component; per nontrivial component S at most |S| + 1 rounds over S's regions. A
  DAG of rows costs O(rows + edges + Σ|region|) ≤ O(rows + edges + 250·N); the stated worst case
  is one large nontrivial component, O(|S| · Σ_S|region|) (above). `[r127 COST-1, COST-2]` That
  worst case is REACHED (r127's family), and after rev 5.4 it applies only to the OPAQUE call
  columns: a followed-column component is saturated in O(|S|), so the followed column costs
  O(rows + edges + Σ|region|) on every pattern. The opaque columns' in-component term is
  pre-existing and joins K164 (PLAN). The opaque columns move to
  the same order, so their round count can only fall; their values do not change. The Warshall
  closure and `cg_eligibility` stay cubic in call targets until K164.
- **Contract: `lo` and `hi` EXACT up to the ceiling** (§5.2: both directions move the emission row
  or drop candidates). `hs` is exact as "bounded or not". A loose-HIGH `hi` on a varying row
  changes no answer and moves `<PREFIX>_VALID_LB`. Gate 3's new compare is what sees it (F10).

**References through a call (F2 (a)).** A call inside a lookbehind body reads its callee's row of
the same table, through the scoped walk's `A_CALL` arm. So a callee whose body holds a reference
is measured like a referenced group, and the K127 residual named in `la_widths`' rule-0 comment
("through a CALL the callee's published `cwmax` is unbounded ... stage 2's") closes. The
callgraph's own published `u.call.cwmax` stays what it is for its global readers (§6.2.3). Calls
the lookbehind makes today read the same widths as before, except three classes: the lexical
bound (§0 G1), a DEFINE on the path (`[vlb3 G1]`, now not entered) and a finite length past 2^40
(`[vlb3 G10]`).

#### 6.2.2 The refusals: one order, one bound, one re-entry walk, two named rules `[vlb2 F1, F5, F6, F7, F8]` `[vlb3 G2, G7, G8, G9, G13]`

**Which lookbehind is reported `[vlb3 G7]` `[vlb4 RDY-1, ruled]`.** Rev 5.1 judged an inner
lookbehind before the one containing it (post-order). Review r6 vlb4 RDY-1 showed that this is not
libpcre2's order either. The manager ruled: **a refused pattern reports the FIRST fault in WRITTEN
order, as libpcre2 does.** Post-order is dropped.

- **libpcre2's order.** It is measured (`vlbrev52_evidence/cells52_*.out`) and read by a
  pcre2-reader (note `lookbehind_check_order`, in the lane scratch for the manager to commit as
  `docs/dev/pcre2_notes/lookbehind_check_order.md`; it passes `scripts/check_pcre2_note.sh`).
  - libpcre2 scans the pattern for lookbehinds left to right. It measures each one's branches
    first-written-first, item by item.
  - A lookbehind it MEETS while measuring another is measured at that point, before the later
    items. That covers a lookbehind nested in it, one inside a lookahead in it, and one inside a
    group that a reference or a call reaches.
  - A fault is met at its item: an unbounded item; the item at which the branch's running maximum
    passes 65535; a reference by a duplicated name; a reference or call to a group that encloses
    it, or that the current path already entered by reference. Only the 255 cap waits until every
    branch is measured.
  - The first fault met ends the compile. It is blamed on the INNERMOST lookbehind being measured.
- **Counter-cells to post-order.** In each, the outer's own fault is written first. Answers are
  libpcre2 / HEAD / rev 5.1's post-order:
  - `(a(?<=b+(?<=(?1))))x` @2 / @2 / @7 and `(a(?<=c+|(?<=(?1))))x` @2 / @2 / the inner's. These
    two AGREE at HEAD, and post-order would have moved them;
  - `(a(?<=b+(?<=\1)))x` @2 / @8 / @8; `(a)(?<=b+(?<=\1+))x` @3 / @9 / @9;
    `(?J)(?<n>a)(?<n>b)?(?<=c+(?<=\k<n>))x` @19 / @25 / @25; `(a(?<=b+(?=(?<=\1))))x` @2 / @11;
  - stage 1, settled at parse: `(?<=b+(?<=c+))x` @0 / @6, `(?<=b+(?<=c+)d)x` @0 / @6,
    `(?<=b+|(?<=c+))x` @0 / @7, `(?<=b+(?=(?<=c+)))x` @0 / @9, `(?<=(?:b+|(?<=c+)))x` @0 / @10;
  - a ceiling met at its item: `(?<=a{60000}b{6000}(?<=c+))x` is 187 @0 (HEAD: 125 @19), and
    `(?<=(?:a{60000}|b)c{6000}(?<=d+))x` is 187 @0 (HEAD @25).
- **Cells where the inner IS first** (written before the outer's first fault). Written order keeps
  them:
  - nested: `(a(?<=b(?<=\1)))x` @7, `(a(?<=b(?<=(?1))))x` @7 (HEAD @2), `(a(?<=b(?<=(?1))c+))x` @7
    (HEAD @2), `(a(?<=(?<=(?1))|c+))x` @6 (HEAD @2), `(a)(?<=b(?<=\1+)c+)x` @8,
    `(?<=x(a(?<=b(?<=\1))))y` @12, `(?<=(a(?<=\1)))x` @6, `(?<=b(?<=(a\1)))x` @5;
  - the cap waits for the branches: `(?<=a{1,300}(?<=c+))x` 125 @12, `(?<=a{1,300}|(?<=c+))x` @13,
    `(?<=a{1,300}(?<=c{1,300}))x` 200 @12;
  - reached through a group: `(?<=\1b+)(c(?<=\1))x` @11 (HEAD @0), `(?<=a(?1)b+)(c(?<=\1))x` @14,
    `(?<=\1)(c(?<=\1))x` @9 `[r124 V3-5]` (HEAD @0), `(?<=\1)(a(?<=\1))x` @9 (HEAD @0),
    `(?J)(?<=\3)(?<n>a)(?<n>b)?(c(?<=\k<n>))x` @28 (HEAD @4) (the
    inner's duplicate name, met inside group 3);
  - the innermost is blamed: `((?<=\2))(a(?<=\1))` @1, `((?<=(?2)))(a(?<=(?1)))` @1,
    `(?<=\1)(b(?<=\2))(c(?<=\1))x` @19 (the THIRD lookbehind; `[r124 V3-5]` HEAD @0),
    `(a(?<=\2))(b\1)x` @2.
  - `[r124 V3-5]` The four HEAD offsets above (the review's runs, kit/pc.sh at 2930c53ba; HEAD
    gives the shape-5 sentence at each) differ because HEAD refuses every reference-bearing
    lookbehind AT PARSE, so the first-written one wins. They are OFFSET moves of refused patterns
    (D26 tier 2), covered by class by §6.2.4's "Shape moves 5 → 7". Reading the evidence: SV19's
    mutant predicts @0 for `(?<=\1)(b(?<=\2))(c(?<=\1))x`, which is ALSO HEAD's answer, so a build
    that never wired the judging walk into the deferred path would look like SV19 firing. Gate 7
    pins @19 and is red in both cases.

**The judging walk.** Stage 2 reports by a walk in libpcre2's order. The walk decides WHICH
lookbehind is reported. The rule table below decides WHY (its sentence). Item widths come from the
table and the lookbehind entries (§6.2.1, §6.2.3); the walk adds them into running sums and
derives no width of its own.
1. **The pass.** Every lookbehind is visited in ascending `u.look.at`. That is postresolve's sort,
   today's order, kept (S172's site). A lookbehind an earlier walk already judged is skipped. One
   that no walk met is judged at its own turn. That is how pcrec judges a lookbehind in a DEFINE
   inside another lookbehind, which libpcre2 never measures (§0 G1).
2. **Walking L.** L's branches are walked first-written-first, and each branch's items in written
   order, descending into groups. `[r127 SOUNDNESS-3]` **A capture group written in the walked
   body (inline descent):** if its NODE is marked CLEAN (below), it is not descended; otherwise
   the walk descends into it, and marks the node CLEAN when that walk returns. Either way the
   group item then takes the fourth bullet's checks and adds its table maximum to the enclosing
   branch's running sum, exactly as a reference or call does. At each item, in this order:
   - **a lookbehind M met there**, not yet judged: M is walked NOW, on the current path. M is
     nested in L, or inside a lookahead (at any depth, §6.2.1's edges), or inside a group entered
     below. If M is refused, that refusal is the answer. M may be a lookbehind whose walk is
     still open further down: libpcre2 measures it again. `[r124 COMPLEXITY-7]` That second walk
     always STOPS (fact (F2) of the CLEAN mark, below: it reaches again the first reference or
     call by which its open walk left M, whose target is now on the path), and a stop ends the
     compile. Rev 5.2's "the path bounds this" was a DEPTH statement; it is not the walk's
     termination or cost argument, which is the CLEAN mark's (below);
   - **a reference or call whose target group encloses the item, or is ON THE PATH** (the groups
     entered by reference or call in the walks now open, L's and the ones below it): a fault of
     L, the innermost lookbehind being walked;
   - **a reference or call to any other group:** `[r124 COMPLEXITY-1]` if the group's region
     root is marked CLEAN (below; `[r127 SOUNDNESS-2]` keyed by node), the walk does NOT enter it; otherwise the walk enters that group's body (the
     region root of §6.2.1; a definition-only node is not entered), adds the group to the path,
     and meets what lies there. Either way the item then takes the next bullet's checks and adds
     the group's table maximum to the branch's running sum;
   - **an item that is a fault by itself:** its `hs` is unbounded; the branch's running `hi`
     passes 65535 at it; it is a reference by a duplicated name; or it is a reference under the
     latent `(?|` rule. Each is a fault of L.
   - `[vlb4 DC-2]` **Running sums are per branch, at every level.** Every branch walked (L's, or a
     group's, inline or entered by reference) has its own running sum. A group item adds its
     maximum to the enclosing branch's sum after the group's walk returns, and the 65535 check
     runs there. So `(?<=a{30000}(?:a{40000}(?<=c+)))x` is refused by the inner @23 (libpcre2 and
     HEAD), not by the outer's ceiling, while `(?<=(?:a{40000}a{40000}(?<=c+)))x` is the ceiling
     @0 (libpcre2 187 @0; HEAD @23). `[vlb4 DC-8]` The sum is checked only while it is finite: an
     item with a match-time length (`hi` unbounded, `hs` finite) stops the check for that branch,
     and it is met only after the branches, at rule 0. So `(?<=${v}(?<=c+))x` reports the inner
     (pcrec-only; no oracle).
   After L's branches come L's cap (order 7) and rule 0 (order 8). A lookbehind whose walk ends
   with no fault is judged, and it passes.
3. **The walk decides WHETHER and WHICH; the table decides WHY.** A lookbehind is refused when
   its walk stops on one of its own faults, or at its end on its cap or rule 0. Its sentence is
   the first row of the table below that holds for it.
   - **Every stop kind is covered by a row.** The build asserts it: a stop that no row covers is an
     internal error, never a silent accept or a silent pass. An unbounded item maps to order 4.
     A running sum over 65535 maps to order 6, or to order 8 when the branch's `hi` is unbounded
     and its `hs` finite. A duplicate name maps to order 1. A reference or call to an enclosing
     group, or to a group on the path, maps to order 3 when the target or a group on the path
     contains L. Otherwise the groups form a width cycle, L's `hs` saturates, and it maps to
     order 4. `[vlb4 DC-8]` A latent `(?|` stop maps to order 2. A running sum over 65535 on a
     branch whose `hs` is unbounded maps to order 4, which comes first. Each stop maps to the
     FIRST row that holds, which may be an earlier row than its own kind (step 4).
   - **Order 3 is DEFINED by the walk** (`[vlb4 RDY-3]`), not by rev 5.1's closure. A closure that
     follows every lookbehind body it reaches, and asks whether a reached group's REGION contains
     L, refuses one cell libpcre2 accepts: `((?<=\2))(a(?(DEFINE)(?<=\1)))` (ACCEPT, lb 1). There
     the second lookbehind's closure runs through the first one's body to group 2, whose region
     holds it inside the DEFINE. No walk stops: the walk enters no DEFINE body, and the first
     lookbehind has already passed. The ENCLOSURE test stays lexical (DEFINE bodies included), so
     `(a(?(DEFINE)(?<g>(?<=\1)b)))x` still stops: its reference names the group that encloses it
     (125 @17).
   - A lookbehind already judged is not walked again. That is safe: re-walking a lookbehind that
     passed could stop only on a cycle through its own body, and its own walk would have met
     that cycle first.
4. **Within L, the REASON stays the table's.** The table's branch loop runs last-written-first,
   and its rows are ordered by kind. So the sentence may name a later fault of L than the one the
   walk stopped at:
   - `(?<=(?:b{60000}){2}|c+)x`: libpcre2 187, pcrec "unbounded" (G17);
   - `(?<=(?:a{40000}){2}(?:a+){0})y`: libpcre2 187, pcrec "unbounded", because order 4 runs before
     order 6 (`[vlb4 RDY-5]`). `[r124 V3-6, TESTS-2]` This one is CREATED by stage 2: HEAD agrees
     with libpcre2 here (the ceiling sentence, "(this one has 80000)", @0), because HEAD tests
     `hi` first and the `{0}` arm's arithmetic 0 leaves `hi` at 80000. Its twin
     `(?<=(?:a+){0}(?:a{40000}){2})y` moves the other way (libpcre2 125; HEAD the ceiling
     sentence; stage 2 "unbounded"). Testing `hs` first trades one reason divergence for the
     other, and that trade is what closes the silent accept `(?<=(?:a+){0}x)y` (K140's class).
   Both sentences are true facts about L. This is D26 tier 2 and the one K-row's, together with
   G5's class (drafted in the lane report). The walk carries the fault's kind, so a later fix
   reads the stop's kind instead of the table's first row. That is an unlock, not stage 2's work.
5. **Both timings.** The parse hook settles a lookbehind whose subtree holds no reference and no
   call. It now judges it at the close of the OUTERMOST lookbehind (one inside no other
   lookbehind's body, lookaheads included), by the same walk. A nested lookbehind's refusal is
   HELD until then, so `(?<=b+(?<=c+))x` reports @0, libpcre2's offset, not @6. `[vlb4 DC-5]`
   After that walk, every lookbehind in the outermost's subtree that the walk did not meet (one
   in a DEFINE on the length path) is judged, ascending, as step 1 does at postresolve. So
   `(?<=a(?(DEFINE)(?<=b+))c+)x` reports @0 (libpcre2 @0, HEAD @15), and
   `(?<=a(?(DEFINE)(?<=b+)))x` is still refused @15. A lookbehind nested in a DEFERRED outermost
   is judged in that one's walk at postresolve, though its own widths can be settled at parse. This is a stage-1 OFFSET move: D26 tier 2, refused patterns
   only, the stage-1 cells above, pinned in gate 7.
6. **What the walk does not fix: diagnostics raised before postresolve** (G5's class, §6.2.4). A
   top-level lookbehind settled at parse is refused at parse, before an earlier deferred one is
   walked. `(?<=b+\1)(c(?<=d+))x` is libpcre2 125 @0 and pcrec @11. `(a)(?<=\1|b+)(?<=c+)x` is
   libpcre2 @3 and pcrec @13. Both belong to the same K-row.
   - `[vlb4 DC-3]` **Step 5's hold WIDENS that class, and it is stated.** A nested lookbehind
     settled at parse, inside a deferred outermost, now waits for postresolve. So its refusal
     loses to every diagnostic raised before postresolve, on cells that AGREE at HEAD:
     `(a)(?<=\1(?<=c+))x\2` and `(a)(?<=(?1)(?<=c+))x\2` (libpcre2 and HEAD: 125 @9, @11) give the
     `\2` resolution error after stage 2; `(a)(?<=\1(?<=c+)(?C1))x` (125 @9) gives the callout
     sentence; `(a)(?<=\1|(?<=c+))x\3` (125 @10) gives the resolution error. These are D26 tier 2
     (which error) and go on the same K-row; gate 7 pins `(a)(?<=\1(?<=c+))x\2` with pcrec's
     predicted answer and a comment naming the row. The row's own fix (record the first parse-time
     fault, compare at postresolve) would restore them; it is not stage 2's work. The trade is
     the ruling's: holding the nested refusal is what makes `(a)(?<=b+(?<=\1+))x` report @3.

**The CLEAN mark: each group's body is walked once per compile `[r124 COMPLEXITY-1, COMPLEXITY-6,
ruled]`.** Rev 5.2 skipped only judged LOOKBEHINDS (step 1, step 3's last bullet). It entered a
group's body at EVERY reference, and the path is a stack, which bounds the walk's DEPTH, not its
number of entries: with no visited set a depth-first walk enumerates every path of the reference
graph. On the zero-width doubling chain `()(\1\1)(\2\2)...(\{k−1}\{k−1})(?<=\k)x` (each group
references the previous one twice; every width 0) the walk from `(?<=\k)` enters group j
2^(k−j) times, 2^k − 1 bodies in all (hand-worked; group 1 alone 2^(k−1) times, the review's
figure). No running sum fires (every sum is 0) and nothing else
stops it. Zero-width stand-ins (`(\b)`, `(a{0})`, `(?=a)`) behave the same; at width 1 the 65535
check stops the walk after about 2^17 entries (the review's held probe), so the hazard is the
zero- and small-width class. Today:
- libpcre2 10.46 compiles the family at k = 2000 (21,787 bytes) in 0.014-0.017 s CPU (two runs) and at k = 20 in
  under 1 ms (`python3 -I docs/dev/lanes/vlbrev53_evidence/lbbudget.py <worktree>`, run here; the
  review measured 0.03 s wall). It does not re-walk a measured group.
- HEAD refuses the family: k = 20 (`()(\1\1)...(\19\19)(?<=\20)x`) prints the rule-0 sentence
  @136, in 0.00 s (`build/pcrec -p rx --features all -o OUT --pattern "$(cat
  docs/dev/lanes/vlbrev53_evidence/premise_k20.pat)"`, output `premise_k20.out`; built from e5128a7a5 in this lane's worktree, run here).
- So stage 2 as rev 5.2 wrote it would turn a refusal into a compile that does not end, where
  libpcre2 answers in 17 ms.

**The mark.**
- `[r127 SOUNDNESS-2, ruled]` The walk keeps one bit per walked group NODE, CLEAN: the REGION
  ROOT for a reference or call (§6.2.1's `groot`), and the written `A_CAP` node for inline
  descent. Rev 5.3 keyed it by GROUP NUMBER. Under `(?|` two `A_CAP` nodes share a number, so
  the number key would let a second node met inline be skipped UNWALKED because the first one
  returned. `(?<=(?|(a)|(b+))(?1))x` would be a silent accept: `b+` is never met, where libpcre2
  gives 125 @0 (run here). Its twins `(?<=(?|(a)|(b(?<=c+)))d+(?1))x` (125 @13, run here) and
  `(?<=(?|(a)|(b{40000}))c{30000}(?1))x` (187, "lookbehind assertion is too long", run here) would
  have moved blame and passed. Branch reset is refused today, so this was LATENT. Without `(?|`
  each number has exactly one `A_CAP` node and that node is its region root, so the two keys
  coincide: review r127's model found 0 diffs over 23,444 patterns without `(?|` (the review's
  run, not re-run here). The array is indexed by an `A_CAP` node index the O(N) enclosure
  numbering (below) assigns (G + 1 entries without `(?|`; the index is the build's). The
  `pcrec_postresolve` call allocates it, zeroed, and shares it across EVERY lookbehind of the
  pass: a group node that a previous lookbehind's walk cleared is not entered again. It is a
  reader of the duplicate-number PLAN row (§6.2.2, "The `(?|` rule"): on the branch-reset module's
  day the node key needs no change, and the soundness argument's case 1 already reads per node.
- A group node is marked CLEAN when its body walk RETURNS: entered by reference or call, or
  descended into inline (a group written in a walked body). It is NEVER set at entry (why: the
  last bullet of the soundness argument).
- A CLEAN node is not walked again, whether it is met by reference, by call or inline. For a
  reference or call the test sits in step 2's third bullet, AFTER the second (enclosure, on the
  path); for inline descent it sits in step 2's inline-descent clause (`[r127 SOUNDNESS-3]`). In
  both, the item's own checks (the fourth bullet) and its addition to the running sum run after
  it, exactly as for an entered group: the skipped group adds its TABLE maximum to the enclosing
  branch's sum, and the 65535 check runs there.
- The search inside a lookahead (step 2: it looks for lookbehinds at any depth and enters nothing
  else) walks no group as a width item, so it neither sets nor reads the mark.
- The parse-time call carries no mark: a lookbehind settled at parse has no reference and no
  call, so its walk enters no group by reference and visits each item of the outermost
  lookbehind's subtree once. Nothing there needs memoising.

**Soundness: the mark changes no verdict, no blame and no offset.** The claim: with the mark, the
walk meets the same FIRST stop, at the same item, blamed on the same lookbehind, with the same
stop kind, as rev 5.2's walk without it. Two facts first.
- **(F1) Any stop ends the compile** ("the first fault met ends the compile", libpcre2's rule,
  step 2). So in a compile still running, every walk that returned returned with no stop:
  CLEAN means "its walk returned".
- **(F2) A re-met OPEN unit always stops.** Call a lookbehind or a group OPEN while its walk is
  running. (a) A lookbehind M met while its own walk is open is walked again (step 2, first
  bullet). Its open walk reached the present point through at least one reference or call (only
  those leave M's text), and the first such edge out of M, r, targets a group that is now on the
  path. Items, edges and table values do not depend on the path, so M's second walk meets the
  same items in the same order and reaches r, unless something earlier stops it; at r the
  target is on the path, a stop. (b) A group h whose INLINE walk is open is not on the path
  (inline descent adds nothing to it) and is not CLEAN yet, so a reference that reaches h enters
  it and walks its body again; by the same argument the second walk reaches the first edge by
  which the current route left h's region, whose target is on the path: a stop. So a walk that
  returns with no stop met no re-met open unit.

Then the INVARIANT, by induction over the order in which marks are set: **every group reachable
from a CLEAN group by the walk's edges at this moment is CLEAN, and no CLEAN group is on the path
or open.** `[r127 SOUNDNESS-2]` "Group" here and below means a group NODE (the mark's key);
without `(?|` a node and a number are the same thing. The walk's edges out of a group are the references and calls on its width path
(§6.2.1's edges: no DEFINE body, no lookahead's own references or calls), plus the edges of every
NOT-YET-JUDGED lookbehind met in it (lookbehinds inside lookaheads included).
- When g is marked: g's walk returned, so by (F1) and (F2) every edge it examined went to a group
  that was then entered and returned (now CLEAN) or that was skipped as CLEAN; none went to a
  group on the path or open (that is a stop). Every lookbehind met in g is judged by the end of
  g's walk (walked and passed, or skipped as already judged), so no edge through an unjudged
  lookbehind is left out of g. g itself is now neither open nor on the path.
- Afterwards edges only disappear (a judged lookbehind stays judged, so its edges stop counting)
  and marks are only added, so the invariant keeps holding.

Now take any later arrival at a CLEAN group g, from any lookbehind L2, on any path P2. Rev 5.2's
walk would enter g's body. Each stop it could meet there:
1. **Item-local faults** (an unbounded `hs`; a duplicate name; the latent `(?|` rule; a running
   sum over 65535 inside one of g's branches or an inline group below them): each reads only the
   item, the table and the branch the item lies in, never the path and never L2. g's first walk
   met the same items and did not stop, so none fires. `[r127 SOUNDNESS-2]` "The same items"
   holds because the mark is keyed by NODE: a later arrival at g walks the same node's body. Keyed
   by number it would fail under `(?|`, where a second node of g's number holds other items.
2. **Enclosure** (a target that encloses the item): lexical, the same at every arrival; it did
   not fire the first time.
3. **On the path:** the walk inside g reaches only groups reachable from g, all CLEAN by the
   invariant, and no CLEAN group is on the path. So no target is on P2, nor on the part of the
   path the walk inside g would add.
4. **A met lookbehind:** every lookbehind g's walk meets is judged (the invariant's first
   bullet), so it is skipped, as rev 5.2's step 3 already skips it; none is open (an open
   lookbehind is not judged yet, and a judged one is never walked again).

So rev 5.2's walk of g ends with no stop and judges no lookbehind: skipping it removes nothing
from the walk's sequence of stops, and the first stop, its lookbehind and its offset are
unchanged. The three questions the review asked the argument to cover:
- **Order 3 against order 4, and its dependence on L.** Step 3 maps a path or enclosure stop to
  order 3 when the target or a group on the path contains L, and to order 4 otherwise, so the
  stop's SENTENCE depends on L. WHETHER the stop happens does not: step 2's second bullet (the
  target encloses the item, or is on the path) does not name L. The mark skips only bodies in
  which no stop happens, from any L, so no stop exists whose kind could depend on which L
  arrived.
- **The running sums.** Running sums are per branch, at every level (`[vlb4 DC-2]`). A group's own
  branch sums live inside its body walk and read only its items; the enclosing branch adds the
  group's table maximum after the group item, walked or skipped. The mark moves no sum and no
  65535 check, and the "only while finite" rule (`[vlb4 DC-8]`) reads the same values.
- **The on-path stop and the item-local faults:** cases 3 and 1 above.
- **Why the mark is set at RETURN, not at entry.** Set at entry, it would skip case (F2)(b), the
  inline-open group reached by reference, which rev 5.2's walk re-enters and stops in.
  `[r127 SOUNDNESS-1]` Witness: `(?<=(x(?<=\2)))(b\1)y`. L is the lookbehind @0, group 1 is
  inline in L, and M = `(?<=\2)` @6 lies inside group 1. Marked at return (hand-worked from the
  steps): L's walk descends into group 1, meets M and walks it now; M's `\2` enters group 2
  (path {2}); group 2's `\1` finds group 1 inline-open, not on the path and not CLEAN, and
  enters it (path {2, 1}); inside it the walk meets M again, still open, and walks it again;
  `\2` targets group 2, which is on the path: STOP, blamed on the innermost lookbehind being
  walked, M @6, order 3 (group 1, on the path, contains M). libpcre2 gives `ERR 125 @6` ("length
  of lookbehind assertion is not limited"; `python3 -I
  docs/dev/lanes/vlbrev53_evidence/ora1.py <worktree> PATTERN`, run here at c47b241c7). Marked at
  entry (hand-worked): group 1 is CLEAN from L's inline descent, so `\1` skips it; `hs(1)` = 1
  and `hs(2)` = 2 are finite (M is off the width path, so groups 1 and 2 form no width cycle);
  group 2 returns, M passes, L passes: a SILENT ACCEPT. A wrong-answer mutant, not an offset move.
  HEAD gives the shape-5 sentence @6 (it refuses every reference-bearing lookbehind at parse;
  `build/pcrec -p rx --features all -o OUT --pattern PATTERN`, built from c47b241c7 in this lane's
  worktree, run here). The cell is SV21's witness and a gate 7 row.
  - Rev 5.3's witness, `(?<=(x\2(?<=c+)))(b\1)y`, did NOT discriminate (review r127
    SOUNDNESS-1, confirmed by its model and by hand). Marked at entry, the skipped `\1` still
    takes the fourth bullet's check, `hs(1)` is UNBOUNDED (groups 1 and 2 form a width cycle,
    which saturates), and the walk stops on L @0 with order 4, the correct build's answer. Rev
    5.3's "@8 at entry" was false. The cell stays a valid gate-7 row (libpcre2 125 @0, run here;
    the outer, order 4), but it is no one's sabotage witness.

**The walk's total cost.** With the mark:
- each group's body is walked at most once across ALL lookbehinds of the pass, plus at most once
  more inside the one walk that stops ((F2)), and that walk ends the compile;
- each lookbehind is walked at most once (step 1's judged skip), plus the same one stopping
  re-walk;
- each item is visited once per walk of the innermost group or lookbehind containing it, and
  `[r127 COST-4(c)]` once per lookahead SEARCH containing it (step 2: the search looks for
  lookbehinds at any depth, walks no group, and neither sets nor reads the mark). An item inside
  `g1( … (?= g2( … (?= g3( … x)))))`, with g1, g2 and g3 all referenced, is visited by g1's
  search, g2's search and g3's walk: once per alternating group/lookahead level. With D such
  levels, D ≤ `PCREC_MAX_GROUP_DEPTH` / 2 = 125, the item visits are at most D·N. A reference or
  call costs O(1): the on-path test is a bit per group, set on entry and cleared on
  return; the CLEAN test is the mark; the enclosure test is O(1) after one O(N) numbering of the
  tree (an interval of pattern offsets or a pre/post-order number: the build's choice);
- so all the walks of a compile together cost **O(D·N + R + C)** `[r127 COST-4(c)]`: N nodes,
  R references, C calls, D ≤ 125 the lookahead factor above. That is linear, with its factor
  stated as §6.2.1 states its 250·N (rev 5.3 wrote O(N + R + C), the review r124 figure, which
  left out the search). COMPLEXITY-6's L factor is gone.
- `[r127 COST-3]` **The WHOLE judging walk is iterative**, on an explicit frame stack in the
  arena, not on the C stack. Rev 5.3 said only that "the path lives on an EXPLICIT stack", which
  names the path's depth and not the walk's frames. If only the path were explicit and each
  entered body were walked by a recursive C call, the C depth would be O(G × inline depth), and
  nothing bounds G (§6.2.1, "Termination and cost").
  - **Frame kinds:** an entered group body (by reference or call); an inline group or a branch
    level inside a walked body; a met lookbehind walked now (nesting once per reference hop,
    L1 → `\g` → a group holding L2 → …, so this too is bounded by G, not by
    `PCREC_MAX_GROUP_DEPTH`).
  - **Fields of a frame:** the node cursor (which branch, which item); the branch's running sum
    and whether it is still finite (`[vlb4 DC-8]`'s "checked only while finite"); the blamed
    lookbehind (the innermost one being walked); and, for an entered group, the on-path bit,
    cleared when the frame pops (a returning group or inline frame also sets its node's CLEAN
    mark at pop).
  - **No frame cap is needed:** the frames are O(G + nesting) arena entries, and the cost argument
    above bounds the work. This differs from its precedent: possessify's `FK_CAPG` frames are
    capped by `PCREC_MAX_POSS_REF_DEPTH` (64) and widen past it; this stack is uncapped, because
    a refusal at a depth would be a new refusal libpcre2 does not make.
  - **The stack witness** is gate 10(a)'s k = 2000 cell (a path 2000 deep, run on the normal
    stack). tests/thread/run_compile_stack.sh's nesting families (the [DD-10] stack budget's
    measurement) do not cover reference chains, so they are not its witness.
- Hand-worked, not run (no build): on the doubling chain the walk from `(?<=\k)` enters group k,
  then group k − 1 at its first `\(k−1)`, and so down to group 1; on the way back each SECOND
  reference finds its group CLEAN. k entries and 2(k − 1) + 1 reference tests.

**libpcre2's budget, err 135 "lookbehind is too complicated": REQ-OPEN lb-budget `[r124
COMPLEXITY-1, ruled: both sides, the owner decides]`.** libpcre2 caps the work of measuring a
lookbehind; pcrec has no such row in limits.def, and with the mark it needs none for its own
cost. Today (libpcre2 10.46, `python3 -I docs/dev/lanes/vlbrev53_evidence/lbbudget.py <worktree>`,
run here):
- the doubling chain compiles at k = 2000 (0.014-0.017 s CPU (two runs)) and is refused at k = 2001, "lookbehind is
  too complicated", at offset 21788, the lookbehind's own;
- the single-reference chain `(a)(\1)(\2)...(\{k−1})(?<=\k)x` compiles at k = 2000 and is refused
  at k = 2001 @12896, the lookbehind's offset;
- it is not a depth-only count: a 1500-group chain with 1000 lookbehinds is refused at the FIRST
  lookbehind's offset, 14900, while 100 lookbehinds compile (the review's runs, COMPLEXITY.md,
  kit/ora.py; not re-run here).

Whether pcrec refuses what PCRE2 refuses decides which patterns compile, so the choice is the
owner's (D26: whether a construct compiles is the exact tier). Both sides:
- **Side A: accept past the budget, answers correct.** The marked walk is linear, so k = 2001 and
  beyond compile, with the table's widths and the matcher's answers. This is a THIRD stated
  accept-set divergence (§0 G1's list, §6.2.8's §9¶2a clause, gate 3's DECLARED classes: a
  pcrec-only accept, every answer correct). No limits.def row. Gate 10's witness is a compile
  cell past 2000.
- **Side B: refuse at a cap matching it.** A limits.def row (D90's schema, §5.2a's shape) refuses
  a lookbehind whose measurement passes the budget, at the lookbehind's offset, with err 125's
  error class (its wording D26 tier 2). Matching libpcre2 EXACTLY needs the quantity it counts:
  the 1500 × 1000 cell shows it is not the path depth or the group count alone. That is one named
  question for a pcre2-reader (D181), "what does err 135 count, per lookbehind or per pattern?",
  asked only if B is chosen. A cap on a different quantity diverges near the boundary, in both
  directions, and that divergence is then stated. Gate 10's witness becomes a `limit` /
  `stability` pair at the cap (tests/growth's pair kinds).
- **Run example (for the owner's question).** `()(\1\1)(\2\2)...(\2000\2000)(?<=\2001)x`, 21,799
  bytes. libpcre2: refused, "lookbehind is too complicated", offset 21788 (run here). Side A:
  pcrec compiles it, the lookbehind's length is 0, and on the subject `x` it matches [0, 1)
  (hand-worked; libpcre2 gives no answer to compare). Side B: pcrec refuses it at offset 21788.
- This note leans neither way (the brief: an owner question, not decided here). The site is the
  judging walk's postresolve entry (V3); its build waits for the answer only in the limits.def row
  and gate 10's cell kind. The mark is built either way.
- `[r127, manager ruling: the interim]` **Until the owner rules, the build refuses as today: no
  new acceptance past libpcre2's budget.** HEAD refuses every reference-bearing lookbehind, so a
  pattern libpcre2 refuses with err 135 is refused at HEAD; the interim keeps it refused. That is
  side B's shape (a refusal at the lookbehind's offset, err 125's class), chosen as the
  conservative, reversible default, not as the owner's answer. Its cells are side B's: the
  k = 2000 doubling chain compiles and the k = 2001 twin refuses @21788. Where the interim cap's
  quantity cannot be shown to refuse everything libpcre2 refuses (the 1500 × 1000 cell), it errs
  toward refusing, and the divergence is stated as a pcrec-only REFUSAL near the boundary, never
  an acceptance. The quantity is the open question this lane hands to the manager (its report's
  OPEN QUESTIONS): the D181 question above was to be asked only if B is chosen, and the interim
  needs its answer, or a stated conservative proxy. If the owner then rules side A, the cap row is
  deleted and the k = 2001 cell flips to an accept; that is the reversal.

**Per lookbehind, the ordered rules** (the first that holds refuses, at the lookbehind's own
offset). `[vlb3 G2]` Rev 5's table had rule 1 read `hb`, which a variable makes unbounded. Rule 0's
condition ("`hb` unbounded and `hs` finite") then implied rule 1's, so rule 0 could never fire.
`(?<=${v})x`, `(${v})(?<=\1)x` and `(?<=a(?C"c,consume"))x` would have printed "unbounded", where
HEAD prints shape 5. Rev 5.1's table follows HEAD's control flow in `la_widths`, with
`pcrec_cwmax` → `hi` and `pcrec_cwmax_static` → `hs`, with ONE change `[vlb4 RDY-5]`: HEAD tests
`hi >= UNB` first and the static width only inside that branch. Substituted literally, a branch
with `hi` finite and `hs` unbounded (`(?<=(?:a+){0}x)y`: `hi` 1, `hs` UNB) would pass. Order 4 tests
`hs` FIRST, whatever `hi` is, and rule 0 (orders 5 and 8) then reads `hi`. **The emptiness drill** (review r5 vlb3's
lesson 1): the "population" column gives, for each row, a cell that holds it and that NO EARLIER
ROW takes.

| order | rule | holds when | population no earlier row takes | sentence (D26 functional tier) | libpcre2 |
|---|---|---|---|---|---|
| 1 | duplicate name | an `A_BREF` with `nrefs > 1` lies on the width path of the body or of any reached row (lookahead bodies, nested lookbehind bodies and definition-only bodies are off the path) | `(?J)(?<n>a)(?<n>b)?(?<=\k<n>)x` | "a lookbehind may not contain a backreference by a duplicated group name" (new) | err 125 |
| 2 | branch reset (LATENT) | the pattern uses `(?\|` anywhere AND an `A_BREF` lies on the width path of the body `[vlb3 G13]` or of any reached row | EMPTY TODAY, by construction: every `(?\|` is refused by module `branch-reset` ("is enabled but (?\|...) is not implemented yet"). The drill's one declared exception; its cells wait for that module | "a lookbehind may not contain a backreference in a pattern that uses (?\|" (new) | err 125 |
| 3 | re-entry | `[vlb4 RDY-1, RDY-3]` THIS lookbehind's judging walk `[vlb3 G8]` (above: §6.2.1's edges; lookbehinds met on the way are walked, those inside lookaheads included; a lookahead's own references and calls, and definition-only bodies, are not followed) stops on a reference or call whose target encloses it or is on the path, and the target or a group on the path contains the lookbehind | `(a(?<=\1))x` (every width finite, no duplicate name) | `[vlb3 G9]` NEW: "a lookbehind's length may not depend on a group that contains it" | err 125 |
| 4 | bound (`la_widths` rule 1) | a branch's `hs` is unbounded (`[vlb4 RDY-5]` tested FIRST, whatever the branch's `hi`) | `(a+)(?<=\1)x`; `(?<=(?:a+){0}x)y` | today's unbounded sentence | err 125 |
| 5 | not built (`la_widths` rule 0, the mark) | a branch's `hi` is unbounded and its `hs` is finite: the branch is SKIPPED here and reported at order 8 | (a mark, not a refusal) | none here | |
| 6 | ceiling (`la_widths` rule 2) | a branch whose `hi` is finite and over 65535 | `(a{65535})(?<=\1b)x` | today's ceiling sentence | err 187 |
| 7 | cap (`la_widths` rule 3) | once any finite-`hi` branch varies, a finite-`hi` branch's maximum is over 255 | `(a{1,256})(?<=\1)x` | today's cap sentence | err 200 |
| 8 | rule 0 | some branch was marked at order 5 | `(?<=${v})x`; `(${v})(?<=\1)x` | rule 0's sentence, re-worded (§6.2.4) | n/a (pcrec-only syntax) |

- Orders 4-6 run per branch, last-written first (`la_widths`' loop, unchanged). Order 7 runs over
  every branch with a finite `hi`, then order 8. So `(?<=a+|${v})x` still prints the unbounded
  sentence, as today: the `${v}` branch is marked, then `a+` refuses at order 4.
- **`[vlb3 G17]` Stated, pre-existing:** within one lookbehind the REASON follows pcrec's
  last-written-first branch order, and libpcre2's follows first-written-first.
  `(?<=(?:b{60000}){2}|c+)x` is REJECT 187 @0 in libpcre2 and prints "unbounded" in pcrec, at HEAD
  and after stage 2. Both sentences are true facts. Flipping the loop is a reject-table byte move,
  filed as a K-row (drafted in the lane report), not stage 2's. `[vlb4 RDY-5]` The same row takes
  the within-one-BRANCH twin: `(?<=(?:a+){0}(?:a{40000}){2})y` is 125 and
  `(?<=(?:a{40000}){2}(?:a+){0})y` is 187 @0 in libpcre2. pcrec says "unbounded" for both after
  stage 2, because order 4 runs before order 6. `[r124 V3-6, TESTS-2]` "Pre-existing" is true of
  G17's own cell only: at HEAD both RDY-5 cells print the CEILING sentence @0, so the first
  AGREES with libpcre2 today and stage 2 makes it diverge, and the second diverges today and
  stage 2 makes it agree (step 4). Gate 7 pins the first cell's "unbounded" with a comment naming
  K142, so the move is on purpose. Rev 5.2 drafts ONE K-row for G5, G17 and RDY-5
  ("which fault's REASON is reported"). RDY-1's class (which LOOKBEHIND is reported) is not on it:
  the judging walk fixes it.
- Other rule tables in this note pass the drill. §5.1b's two emission rows split on `lo == hi`
  against `lo < hi`. §5.4's `reverse-dfa` row is HELD (declared empty), and `range` takes every
  branch.

What collapses (G3). Rev 1-4 listed five reference refusals. Three of them, plus two classes the
list missed, are now ONE fact: "a reached group has no lexical bound" (order 4). That covers a
reference to an unbounded group (`(a+)(?<=\1)x`), a recursive group (`(a(?1)?)(?<=\1)x`,
`(a(?1){0})(?<=\1)x`), a self-reference (`(?<=(a\1))x`, `(a|b\1)(?<=\1)x`), a mutual reference
cycle (`(a|\2)(b|\1)(?<=\1)x`), and a cycle through a call (`(a(?2)?)(b\1)(?<=\2)x`). The
unbounded sentence is true for each of them: the group's length is not limited, which is
libpcre2's own err-125 text. Orders 1, 2 and 3 are kept apart from it because their lengths ARE
bounded. Printing "unbounded" there would be a false fact (F8), the class review r4 F1 and S1981
exist to stop.

**Re-entry (F5, F6) `[vlb3 G8, G9]` `[vlb4 RDY-1, RDY-3]`.** Order 3 is K127's question with five
changes:
- `[vlb4 RDY-1, RDY-3]` it is ANSWERED BY THE JUDGING WALK (above). That walk is K127's worklist
  re-specified in written order with a path. It replaces both `pcrec_callgraph_lookbehind_recurses`'
  walk and rev 5.1's per-lookbehind closure; it is not a second walker beside them. It meets the
  lookbehinds nested in LOOKAHEADS on the way, as libpcre2 does, and it never follows a
  lookahead's own references or calls:
  - `((?<=\2))(a(?=(?<=\1)))`, `((?<=\2))(a(?!(?<=\1)))`, `((?<=\2))(a(?=(?=(?<=\1))))` and
    `((?<=\2))(a(?=x|(?<=\1)))` are 125 @1: the FIRST lookbehind is blamed;
  - the accept-set cell `((?=(?<=\2)))(a(?=(?<=\1)))` is 125 @4. Rev 5.1 would have compiled it;
  - the call twin `((?=(?<=(?2))))(a(?=(?<=(?1))))` is 125 @4. HEAD compiles it, and it is the
    K-row this closes (§0 G1). `((?<=(?2)))(a(?=(?<=(?1))))` is 125 @1, where HEAD says @16;
  - the controls compile: `((?<=\2))(a(?=\1))` and `((?<=(?2)))(a(?=(?1)))` (a reference or call
    written directly in the lookahead is not followed; lb 1 each), and
    `((?<=\2))(a(?(DEFINE)(?<=\1)))` (lb 1; step 3 above);
  - the duplicate-name walk is unaffected: `(?J)(?<n>a)(?<n>b)?(?<=\3)(c(?=(?<=\k<n>)))x` is 125
    @31, the inner's offset;
- its edge walk is §6.2.1's (references are edges; definition-only bodies are not entered);
- it runs for call-free patterns. Today `pcrec_callgraph_lookbehind_recurses` returns false when
  the pattern has no call target (`if (n == 0) return false;`), so `(a(?<=\1))x` never reaches it;
- `[vlb3 G8]` the walk starts from THIS lookbehind's body, as K127's worklist does today. "It
  walks the column's rows" (rev 5) read as the union of every lookbehind's rows. A union build
  would refuse three cells libpcre2 accepts (lb 1 each): `(a)(b(?<=\1))(?<=\2)x`,
  `(?<=\2)(a)(b(?<=\1))x` and `(a(?<=\2))(b)(?<=\1)x`;
- `[vlb3 G9]` it prints its OWN sentence: "a lookbehind's length may not depend on a group that
  contains it" (the manager's ruling G9). By the F8 standard rev 5 applied to orders 1-2,
  "unbounded" is false here: in `(a(?<=\1))x` every width is finite. The sentence is one more
  arm of `la_width_refusal` (one home), and K127's call arm takes it too: the `recurses` branch of
  `pcrec_lookaround_fix_widths` prints the unbounded sentence today (`la_width_refusal(...,
  LBW_UNBOUNDED, ...)`), so `((?<=(?1))a)x` moves to the new sentence. K127's corpus rows
  (`tests/recursion/inlookaround_self.rxt`) are `perr` rows and pin no sentence. The reject
  table gains the re-entry rows (gate 7). The build greps for any other pin of K127's sentence.

Re-entry cannot be folded into the bound: in `(a(?<=\1))x` the lookbehind contributes 0 to group
1, so every width is finite (group 1 is one character). The rule is lexical, like K127's.
- `(a(?=\1)|b)(?<=\1)x` ACCEPTS (lb 1): the reference to group 1 inside group 1 sits under a
  lookahead, which is off the width path. pcrec compiles `(a(?=\1)|b)x` today, so a literal "a
  reference inside the group it names" rule would have been a new over-refusal (F6).
- `(a(?<=\1)|b)x`, `(?<=(a(?<=\1)))x` and `((?<=\2)a)(b(?1))?x` refuse by re-entry.
- `(a(?<=\2))(b)(?<=\1)x` accepts (lb 1): the inner lookbehind reaches group 2, which does not
  contain it.
- `[vlb3 G1]` `((?<=x(?(DEFINE)\1))a)` ACCEPTS (lb 1; it compiles at HEAD too): the reference sits
  in a definition-only body. Its `{0}` twin `((?<=x(?:\1){0})a)` is REJECT 125 @1. pcrec compiles
  it at HEAD; stage 2 refuses it.

**The `(?|` rule (F7) `[vlb3 G13]`.** It covers only references INSIDE a lookbehind's length:
`(?<=(?|(a)|(b)))\1x` (the reference outside) is ACCEPTED, lb 1. A `(?|` written AFTER the
lookbehind still refuses (`(a)(?<=\1)(?|b|c)x`, err 125). So the fact is read at the deferred
pass, pattern-wide, which the widened deferral gives every reference-bearing lookbehind anyway.
- `[vlb3 G13]` Like order 1, it reads the body AND every reached row. Rev 5 read the body only.
  `(?|(a)|(bc))(?(DEFINE)(?<g>\1))(?<=(?&g))x` (REJECT 125 @31) and `(?|(a)|(bc))(d\1)(?<=\2)x`
  (REJECT 125 @17) reach a reference only through a call or a chain. On the module's day, the
  body-only rule would have let them through, and `cg_roots`' first-declaration-wins root would
  have given an UNDER-estimate: a latent silent miscompile.
- First-declaration-wins is right for CALLS: `(?|(a)|(bc))(?<=(?1))x` is lb 1 and
  `(?|(bc)|(a))(?<=(?1))x` lb 2. Rows over every `A_CAP` of one number are a PLAN row, triggered
  by the branch-reset module's charter (drafted in the lane report). `[r127 SOUNDNESS-2]` The
  judging walk's CLEAN mark is one of that row's readers: it is keyed by NODE, so it needs no
  change on the module's day, but the module's cells must include
  `(?<=(?|(a)|(b+))(?1))x` (libpcre2 125 @0), `(?<=(?|(a)|(b(?<=c+)))d+(?1))x` (125 @13) and
  `(?<=(?|(a)|(b{40000}))c{30000}(?1))x` (187 @0), all run here, which a number-keyed mark would
  get wrong.
- pcrec refuses every `(?|` today ("module 'branch-reset' is enabled but (?|...) is not
  implemented yet"), so **the rule is UNTESTED until that module exists**: no gate can turn red on
  it. Its cells (the table's, the two above and G13's two) are attached to the branch-reset
  module's own tests when that module is chartered (`pattern_language.md` §8.1's table). The rule
  is a row in the table above. It is not an `if` inside the walk, so the module's day adds a
  witness and no new code.

**Duplicate names (F8).** By name only: `(?J)(?<n>a)|(?<n>bc)(?<=\1)x` (numbered) ACCEPTS, lb 1.
Same-width duplicates refuse too (`(?J)(?<n>a)(?<n>a)?(?<=\k<n>)x`, err 125), so the rule is about
the name, not about widths that disagree. It holds through a call
(`(?J)(?<n>a)(?<n>b)?(?(DEFINE)(?<g>\k<n>))(?<=(?&g))x`) and through a reference
(`(?J)(?<n>a)(?<n>b)?(c\k<n>)(?<=\3)x`, REJECT 125 @27), both err 125. It does not hold under a
lookahead (`(?J)(?<n>a)(?<n>b)?(?<=x(?=\k<n>))y` ACCEPTS). `[vlb3 G1]` Nor in a definition-only
body (`(?J)(?<n>a)(?<n>b)?(?<=x(?(DEFINE)\k<n>))y` ACCEPTS, lb 1, and compiles at HEAD), though
under `{0}` it does (`(?J)(?<n>a)(?<n>b)?(?<=x(?:\k<n>){0})y`: REJECT 125 @19, which compiles at
HEAD). So the edge walk of §6.2.1 is what finds it. `nrefs > 1` is the node's own record of "a
reference to a duplicated name" (internal.h's `u.bref.refs` comment: a SET, filled by the
end-of-parse resolution pass). Review r5 vlb3 confirmed `nrefs > 1` for all five name spellings.

#### 6.2.3 Scoping: the lookbehind-scoped walk `[vlb2 F3]` `[vlb3 G1, G3, G11]`

`pcrec_cwmax` has readers outside the lookbehind rule: `pcrec_end_window` and the end mark's tail
width (src/facts/endwin.c), the zero-width factor test (src/facts/startanch.c), and callgraph's
fixpoints. So the reference width is read through a PARAMETER of the walk, never through the kind
row and never through a value on the node:
- `cwmax_walk(a, any)` (src/opt/mrl.c) already takes `any`, the value of an ANY-row kind:
  `pcrec_cwmax` passes `PCREC_W_UNBOUNDED` and `pcrec_cwmax_static` passes 1. It gains the table
  (NULL for every existing entry) and the LEXICAL flag. `pcrec_cwmin` becomes the same shape,
  with the table only;
- `A_BREF` gets its own arm in both walks. With a table it reads `tab[ref]`; without one it
  answers exactly today's value (`row_cwmax(a, any)` above, 0 below). `A_CALL`'s arm reads
  `tab[target]` with a table. Without one, `pcrec_cwmax`'s reads `u.call.cwmax` as today, and
  `[vlb3 G11]` `pcrec_cwmin`'s answers 0 (`u.call.cwmin` is retired, §6.2.1);
- `[vlb3 G1, G3]` the `A_REP` arm under the lexical flag counts a maximum of 0 as 1, unless the
  node carries the definition-only mark, which counts 0. **The lexical flag does not need the
  table.** A lookbehind settled at PARSE time (no call, no reference) reads `hs` too, so
  `(?<=(?:a+){0}x)y` is refused at parse, by the same `la_widths`, at whichever timing settles the
  lookbehind (review r5 vlb3 RDYR-9). That is the stage-1 half of §0 G1's lexical-bound fix;
- `[vlb4 RDY-2, DC-1]` **The lookbehind entries clamp finite values at `PCREC_W_UNBOUNDED − 1`**
  (§6.2.1), for `lo`, `hi` and `hs` alike, with or without a table. Their saturating sum and
  product return `PCREC_W_UNBOUNDED` only for an unbounded operand. The entries without the
  lookbehind's parameters (`pcrec_cwmax`, `pcrec_cwmin` as every other reader calls them) keep
  `pcrec_sat_add`/`pcrec_sat_mul` unchanged. `[r124 V12-3, AGG-2]` The clamped arithmetic is
  mrl.c's one guarded wrapper over `pcrec_sat_add`/`pcrec_sat_mul` (§6.2.1, "The clamp's FORM"),
  chosen by the walk's arithmetic parameter, which travels with the table and the lexical flag;
- **`A_BREF`'s kind row stays ANY**, so the row's other readers (the alternation owner, the NFA
  builder, the required-byte walk, the start set) see no change;
- the lookbehind entries (names are the build's) are the walk with the table and the lexical
  flag. `la_widths` asks for `lo`, `hi` and `hs` per branch. `pcrec_cwmax_static`'s one caller is
  `la_widths`, so it FOLDS into the lookbehind entry's `any` argument and is deleted. Its "not
  built" role for references retires with it (F12);
- `[vlb3 G16]` mrl.c's header says "two units are two functions, not a parameter" (the switch
  per analysis is the alarm when a kind is added). The table and the lexical flag are not units:
  every arm still answers one question, the width in characters. They change only what an edge
  (`A_BREF`, `A_CALL`) or a `{0}` repeat reads. The header gains that sentence. `[r124 V12-3]`
  The arithmetic parameter is not a unit either: it changes only where a finite value saturates
  (at U − 1, distinguishable from unbounded, or at U). The header's sentence names all three
  parameters;
- `[r124 AGG-3]` `pcrec_cwmin`'s restated ZERO leaf list (`A_EMPTY, A_EOL, A_CTX, A_BREF, A_VAR,
  A_CALLOUT, A_GSTART, A_KRESET, A_LOOK -> return acc`) is replaced by a read of the kind row's
  TEXT column, as `cwmax_walk` already does through `row_cwmax`, before `A_BREF` gets its own
  table arm. Register row 5 rides here (§6.2.9).

**The control (F3).** `(a|bc)\1$` has no lookbehind. Today `--emit-facts` gives
`RX_END_WINDOW "none"`, while the reference-free twin `(a|bc)bc$` gives `"5"` and `(a|bc)bc\z`
gives `"4"` (`pcrec_head51_misc.out`). After stage 2 the first must still say "none", byte for
byte. A global reference-aware end/start window (`(a|bc)\1$` bounded by 5) is a speed row with its
own G2/abi argument. It is FILED as its own plan row, trigger: a bench cell with a
trailing-anchored backreference (review r3 F16 unlock 2; the row text is in vlbrev5's report).

#### 6.2.4 Splitting stage 1's shape-5 verdict `[vlb2 F4]` `[vlb3 G5, G6, G14]`

- A reference branch LEAVES rule 0. Today rule 0 `continue`s past such a branch and leaves its
  table entry at the arena's [0, 0], which rule 3 never refuses. After stage 2 the entry is
  filled and goes through orders 4-7.
- A branch with a reference AND a variable (`(a)(?<=\1${v})x`) stays in rule 0, whatever the arm
  order: `hs` counts the reference at its group's width, not as one character.
- `[vlb3 G6]` **Rule 0's sentence is worded by LENGTH:** "a lookbehind whose length depends on a
  variable or a consuming callout, directly or through a backreference or a call, is not
  implemented (its length is known only when matching)". Rev 5's "a lookbehind CONTAINING a
  variable" was false for `(${v})(?<=\1)x`, whose body is `\1`. Its readers are §6.2.9 V3/V5 and
  §6.2.8's hunks.
- **Shape moves 5 → 7** (each was the shape-5 sentence at HEAD, `vlbrev5_evidence/pcrec_head.out`;
  libpcre2 gives err 125): `(a+)(?<=\1)x`, `(a(?1)?)(?<=\1)x`, `(?<=(a\1))x` (unbounded sentence);
  `(a(?<=\1))x`, `((?<=\2)a)(b(?1))?x` (`[vlb3 G9]` the re-entry sentence); the duplicate-name
  cells (the new order-1 sentence). Readers: the reject table, S1981, the call sweep's classifier
  (`tests/recursion/run_lookbehind_call_sweep.py`).
- `[vlb3 G6]` **Shape moves 7 → 5, on the call side.** `(${v})(?<=(?1))x` and
  `(?(DEFINE)(?<g>${v}))(?<=(?&g))x` print the UNBOUNDED sentence at HEAD (`pcrec_head51.out`): a
  call reads the published `cwmax`, which is unbounded, and HEAD's rule 0 cannot see why. After
  stage 2 the call reads the table (`hi` unbounded, `hs` finite), so both print rule 0's sentence.
  It is a true fact replacing a false one. Gate 7 pins one of them.
- **Diagnostic timing moves** (F11). The deferral predicate widens from "the body has a call" to
  "the body has a call or a backreference". It is a predicate of mod_lookaround.c's own:
  `pcrec_has_call || pcrec_has_bref` (both in src/opt/atomic.c), NOT a widened `pcrec_has_call`,
  which possessify also reads (`pss_run`'s call test, src/opt/possessify.c). So every width
  refusal of a reference-bearing lookbehind moves from parse time to `pcrec_postresolve`,
  including the ordinary-reason ones (`(a)(?<=\1|b+)x`, refused at offset 3 today).
  - The text and the offset are the same by construction (`la_width_refusal`, one home).
  - Passes between parse and postresolve (altcls, the atomic discharge, the table build, engine
    selection) now see a pending lookbehind in call-free patterns. A pending lookbehind is
    `widths == NULL`, and only the VM emitter reads `widths` (it fails loudly on a pending one).
  - A reference inside a NESTED LOOKAHEAD of a lookbehind (`(a)(?<=a(?=\1))x`, compiles today,
    lb 1) is deferred too. It gets the same table and the same bytes, the over-deferral the hook
    comment already accepts for calls.
- **`[vlb3 G5]` Which diagnostic wins, stated honestly.** Rev 5 said "a LATER parse error now wins
  over it, as libpcre2 does". That is false. libpcre2 reports the FIRST lookbehind's fault in
  pattern order. pcrec's deferred refusal loses to EVERY diagnostic raised before
  `pcrec_postresolve`. Each class below already diverges at HEAD for CALL-bearing lookbehinds
  (`pcrec_head51_misc.out`, the call twins); stage 2 widens it from rare to every
  reference-bearing lookbehind. pcrec's answers below are PREDICTED from those twins (the build
  pins them):
  - a later PARSE error: `(a)(?<=\1|b+)(?<=c+)x` is libpcre2 125 @3, and pcrec refuses the second
    lookbehind at parse, @13. `(a)(?<=\1|b+)x\2` is libpcre2 125 @3, and pcrec gives the `\2`
    resolution error ("\2 refers to capture group 2, but this pattern has 1") @14, a different
    error class;
  - the callout pass (`pcrec_callout_sites`, which compile.c runs before `pcrec_altcls`):
    `(a)(?<=\1|b+(?C1))x` is libpcre2 125 @3, and pcrec gives "a callout inside a lookbehind is
    not supported" @12. `(a)(?<=\1(?C"c,consume"))x` moves from rule 0 to that callout sentence
    @9. So rule 0's "consuming callout" clause is reachable only in lookbehinds with no
    reference and no call (`(?<=a(?C"c,consume"))x`, settled at parse);
  - engine selection: under `--engine=dfa`, `(a)(?<=\1|b+)x` gives "(?<=...) requires the VM
    engine, which --engine=dfa excludes" @3 instead of today's unbounded sentence @3;
  - where the reference error does win in libpcre2 too: `(a)(?<=\2|b+)x` is libpcre2 115 @8. pcrec
    gives its resolution error at its own offset convention (`(a)x\2` is pcrec @4, libpcre2 115
    @5). The doc's old example was this case;
  - nested lookbehinds: fixed by §6.2.2's judging walk (`(a)(?<=b(?<=\1+)c+)x` @8 on both sides,
    where rev 5's ascending sort gave @3, a regression; `[vlb4 RDY-1]` and
    `(a)(?<=b+(?<=\1+))x` @3 on both sides, which rev 5.1's post-order would have given @9).
  - These are D26 tier 2 (which error, which offset), not answers. One K-row covers calls and
    references together: "a deferred lookbehind refusal loses to diagnostics raised before
    postresolve" (drafted in the lane report). A fix, for example recording the first parse-time
    fault's offset and comparing at postresolve, is that row's business, not stage 2's.
- **`[vlb3 G14]` `--count-groups` runs the checks (manager ruling G14).** cli.md §2.13¶1 promises
  "A pattern pcrec refuses is refused with the diagnostic a compile would give". The describe
  path, `pcrec_count_groups` (src/core/compile.c; the CLI's `--count-groups` calls it), runs the
  parse only. At HEAD that is already false for calls: `(a)(?<=(?1)|b+)x` prints `1`, while
  `(a)(?<=\1|b+)x` prints the refusal (`pcrec_head51_misc.out`). Stage 2's deferral would add
  every reference-bearing width refusal to the hole.
  - **The choice:** `pcrec_count_groups` runs the compile's own passes through
    `pcrec_postresolve` (`pcrec_callout_sites` .. `pcrec_postresolve`, in compile.c's order),
    emitting nothing. Its refusal set is then `pcrec_compile`'s by construction, for the deferred
    lookbehind checks and for the earlier passes' refusals too. It closes today's call hole.
  - **What the build must settle `[vlb4 RDY-7]`.** Rev 5.1 said the table would lack `A_CAP` region
    roots because the path parses with `want_caps = false`. That premise is wrong, and harmless:
    under `want_caps = false`, `pcrec_bref_resolve` (mod_backrefs.c) keeps the `A_CAP` of every
    group a reference or a call names (`pcrec_bref_mark`'s keep set, atomic.c). Those are exactly
    the table's rows and the walk's regions, and parse.c's comment says the wrappers are built
    unconditionally. The REAL obstacle is the job: the passes need `cx->job` (`pcrec_altcls`
    writes `cx->job->altcls_*`; facts.c reads `cx->job->pf`), and `pcrec_count_groups` has none.
    So the route is to drive `compile_driver`'s front half (which owns a job), stopping after
    `pcrec_postresolve`. It is NOT to re-parse with the compile's settings. The comment's own
    argument (an AST that differs between the two paths is one more way for them to drift) points
    the same way.
  - `[r124 V3-1, V3-2, COMPLEXITY-5, AGG-4 row 20]` **What the route must name, beyond the job.**
    - **The feature gate.** `pcrec_count_groups` takes no options today: it sets
      `cx.enabled_features = pcrec_enabled_mask()` (the PROCESS-GLOBAL gate the CLI installs from
      `--features`) `| pcrec_code_describe_mask()`. `compile_driver` resolves its gate ONLY from
      `opt->features` (NULL is the EMPTY mask, [REL-1.11]'s rule against a global) plus the
      `allow_code` grant. A front-half drive with today's signature would run at the empty mask
      and refuse every module-gated pattern, or, reading the global, break [REL-1.11]. So the
      route HANDS THE GATE OVER: `pcrec_count_groups` gains the caller's resolved `features`
      spec, its one library caller (cli/main.c) passes its `opt.features`, and `allow_code` is
      `pcrec_code_describe_grant()`, as `pcrec_emit_ir` does. The review's probe: `--count-groups
      --pattern '(a)(?<=b)x'` refuses "(?<...) requires module 'lookaround'" with no `--features`
      and prints `1` with `--features all` (at 2930c53ba). The signature change is internal:
      `pcrec_count_groups` is declared in src/core/internal.h, not lib/pcrec.h (`grep -n
      pcrec_count_groups lib/pcrec.h src/core/internal.h`, run here), and the CLI's behaviour
      under each `--features` value stays cli.md §2.13's.
    - **`want_caps`.** The describe path clears it; `compile_driver` seeds it from
      `PCREC_NO_CAPTURES`. The route keeps the describe path's `false`: the count is the parser's
      group count either way, and the table's rows survive it (`pcrec_bref_resolve` keeps the
      `A_CAP` of every group a reference or call names, RDY-7).
    - **The stop.** `compile_driver` returns "invalid arguments" on `out == NULL`. The route adds
      an explicit STOP MODE to the driver ("stop after `pcrec_postresolve`"), not a dummy `out`,
      so the driver states what it skips. Its pre-parse resolutions (tune, part layout, window
      width, the memfn alias, the prefix check, the encoding gate, `pcrec_memfn_opts_check`,
      `pcrec_find_resolve`, `pcrec_meas_resolve`, the memfn measures and analysis builds) split
      by one rule: a resolution that can REFUSE a pattern runs, because the describe contract is
      the compile's refusal set; one whose result only emission reads is skipped. The build lists
      each with its side.
    - **One wrapper, not five.** The route DELETES `pcrec_count_groups`' own `Ctx`, `setjmp` and
      arena set-up (compile.c, `if (setjmp(cx.jb))` in `pcrec_count_groups`) by calling the
      driver, the tree's other `setjmp` (`grep -n "setjmp(cx.jb)" src/core/compile.c`: two hits at
      e5128a7a5, run here). Copying the driver's set-up instead would add a fifth copy, register
      row 20's event. Row 20 rides (§6.2.9). The `[ARENA-SCOPES]` unwind in the driver's handler
      then covers this route too (src/parse/mod_uprops.c's "teardown only on the
      count_groups/syntax_dump routes" sentence moves).
  - **The cost is measured by the build lane and reported** (memory
    pcrec-build-under-measurement): the describe path's wall time, before and after, over its
    callers' populations (`tests/spec_mod0/check02_capture_count.c`, the
    `tests/registry/axes_registry_check.sh` spelling probe, `[r124 V3-2]` and
    `tests/codegen/run_vm_identity.sh`, which calls `--count-groups` once per corpus pattern of
    the identity gate: the largest population the describe path runs in `make test`).
    `[r124 COMPLEXITY-5]` **Those populations hold only short patterns, so they cannot see a
    superlinear term, and the front half has two.** It contains `pcrec_callgraph_build` (cubic in
    call targets, K164) and `pcrec_select_engine` → possessify (O(T·N) time and arena memory,
    K165). On the review's witness files, each refused AT postresolve so that a full compile costs
    exactly the front half (COMPLEXITY.md, `complexity/gen/`; not re-run here):

    | pattern file | `--count-groups` today (parse only) | the front half |
    |---|---|---|
    | `filler_30000_1600.pat` (59,811 bytes) | 0.01 s CPU, 23 MB | 11.80 s CPU, 1.78 GB |
    | `chain_2000_0.pat` (37,811 bytes) | 0.01 s, 8 MB | 6.67 s, 402 MB (5.74 s with `-fno-possessify`) |

    So the measurement adds the two GROWTH FAMILIES (`filler`, a T-target call chain then N
    one-byte items then a refusing deferred lookbehind; `chain`, a T-target call chain), at
    doubling sizes, with an acceptance bound the build states from its own measurement and the
    manager rules. Rev 5.2's fallback ("run the passes only when the parse recorded a deferred
    lookbehind") does not help here: every witness has one.
  - **Manager choice, handed on and not decided here `[r124 COMPLEXITY-5]`:** whether the describe
    route may stop BEFORE `pcrec_select_engine` (running `pcrec_callgraph_build` and
    `pcrec_postresolve`, skipping engine selection and with it K165's possessify cost). It may
    only if `pcrec_select_engine` raises no refusal the describe contract needs (cli.md §2.13¶1:
    "refused with the diagnostic a compile would give") and `pcrec_postresolve` reads nothing it
    writes. The build greps `pcrec_select_engine`'s refusals (the `pcrec_ctx_fail` sites
    reachable from it) and its writes that postresolve reads, and reports both lists with the
    choice. Stopping there would also re-order the passes for one route, which the build reports
    as a cost of that choice.
  - If the cost is not acceptable, the
    fallback is running the passes only when the parse recorded a deferred lookbehind, with ¶1
    narrowed for the rest; the build reports that choice to the manager and does not make it on
    its own.
  - The spec hunk is §6.2.8's cli.md entry: ¶1 says "parse only" today.

#### 6.2.5 The acceptance table (rev 5.2) `[vlb2 F1, F2, F5, F6, F7, F8, F9]` `[vlb3]`

Every libpcre2 cell was run against libpcre2 10.46 through the repo's ctypes binding. Rev 5's
cells are `vlbrev5_evidence/ora.py`, `cells*.out`, and rev 5.1's are `vlbrev51_evidence/ora2.py`,
`cells51*.out`, with the offset (lb = `PCRE2_INFO_MAXLOOKBEHIND`). "Stage 2" is the design's
answer: `one-length` / `range [lo, hi]` / the refusing ORDER of §6.2.2 (rev 5.1 renumbered the
rules into one order; "order 4" is rev 5's "rule 4"'s bound). Rev 1-4's 25 cells are re-run in the
first block. `[vlb3]` marks rev 5.1's rows.

| shape | cell | libpcre2 10.46 | stage 2 |
|---|---|---|---|
| back, varying | `(a\|bc)(?<=\1)x` (on `bcx`: [0-3], g1 [0-2]) | ACCEPT, lb 2 | range [1,2] |
| back, fixed | `(a)(?<=\1)x` (on `aax`: [1-3]) | ACCEPT, lb 1 | one-length 1 |
| back, fixed over the cap | `(a{300})(?<=\1)x` | ACCEPT, lb 300 | one-length 300 |
| beside a long fixed branch | `(a)(?<=\1\|b{300})x` | ACCEPT, lb 300 | one-length (no branch varies) |
| beside a varying branch | `(a{300})(?<=\1\|b{1,2})x` | REJECT 200 | order 7 (cap) |
| cap boundary | `(a{1,255})(?<=\1)x` / `(a{1,256})(?<=\1)x` | ACCEPT 255 / REJECT 200 | same |
| inside | `(?<=(a\|bc)\1)x` / `(?<=(a)\1)x` | ACCEPT 4 / ACCEPT 2 | range [2,4] / one-length 2 |
| inside, before its group | `(?<=\1(a))x` | ACCEPT, lb 2 | one-length 2 (deferral) |
| forward | `(?<=\1)(a)`, `(?<=\g{+1})(a)x`, `(?<=\1)(a{300})x` | ACCEPT 1, 1, 300 | one-length (deferral) |
| unset group | `(a)?(?<=\1)x` (on `ax`: [0-2]) | ACCEPT, lb 1 | one-length 1 (unset fails) |
| numbered ref, duplicate name | `(?J)(?<n>a)\|(?<n>bc)(?<=\1)x` | ACCEPT, lb 1 | one-length 1 |
| duplicate name | `(?J)(?:(?<n>a)\|(?<n>b))(?<=\k<n>)x`, `(?J)(?<n>a)(?<n>b)?(?<=\k<n>)x`, `(?J)(?<n>a)\|(?<n>bc)(?<=\k<n>)x`, same width `(?J)(?<n>a)(?<n>a)?(?<=\k<n>)x` | REJECT 125 | order 1 (dup name) |
| duplicate name, through a call / a reference | `(?J)(?<n>a)(?<n>b)?(?(DEFINE)(?<g>\k<n>))(?<=(?&g))x` / `(?J)(?<n>a)(?<n>b)?(c\k<n>)(?<=\3)x` | REJECT 125 (@27 for the second) | order 1 |
| duplicate name, off the path | `(?J)(?<n>a)(?<n>b)?(?<=x(?=\k<n>))y` | ACCEPT, lb 1 | one-length 1 |
| `[vlb3 G1]` duplicate name, DEFINE / `{0}` | `(?J)(?<n>a)(?<n>b)?(?<=x(?(DEFINE)\k<n>))y` / `(?J)(?<n>a)(?<n>b)?(?<=x(?:\k<n>){0})y` | ACCEPT 1 / REJECT 125 @19 (pcrec compiles BOTH at HEAD) | one-length 1 / order 1 |
| branch reset | `(?\|(a)\|(b))(?<=\1)x`, `(?\|x)(a)(?<=\1)x`, `(?\|(a)\|(b))(c)(?<=\2)x`, after the lookbehind `(a)(?<=\1)(?\|b\|c)x`, `(?\|b\|c)(a)(?<=\1)x` | REJECT 125 | order 2 (latent; today refused by the module) |
| `[vlb3 G13]` branch reset, reached | `(?\|(a)\|(bc))(?(DEFINE)(?<g>\1))(?<=(?&g))x` / `(?\|(a)\|(bc))(d\1)(?<=\2)x` | REJECT 125 @31 / @17 | order 2 (latent) |
| `[vlb3 G13]` branch reset, calls only | `(?\|(a)\|(bc))(?<=(?1))x` / `(?\|(bc)\|(a))(?<=(?1))x` | ACCEPT 1 / ACCEPT 2 | latent accept (the duplicate-number PLAN row's cells) |
| branch reset, reference outside | `(?<=(?\|(a)\|(b)))\1x` (on `aax`: [1-3]) | ACCEPT, lb 1 | latent (accept on the module's day) |
| unbounded group | `(a+)(?<=\1)x`; chained `(a+)(b\1)(?<=\2)x`; quantified ref `(a\|bc)(?<=\1{2,})x` | REJECT 125 | order 4 (bound) |
| recursive group | `(a(?1)?)(?<=\1)x`, `(a(?1){0})(?<=\1)x`, `(a(?2){0})(b(?2)?){0}(?<=\1)x` | REJECT 125 | order 4 (bound; `hs` saturates) |
| self, on the width path | `(?<=(a\1))x`, `(a\|b\1)(?<=\1)x`, `(a(?:\1)?)(?<=\1)x`, `(a\1?)x(?<=\1)`, `(a\1{0})(?<=\1)x`, `(a(?:\1){0})(?<=\1)x` | REJECT 125 | order 4 (bound) |
| self, off the width path | `(a(?=\1)\|b)(?<=\1)x` (on `bbx`: [1-3]), `(a(?=\1))(?<=\1)x`, `(a(?=(?1)))(?<=\1)x`, `(a(?=\2))(b\1)?(?<=\1)x` | ACCEPT, lb 1 | one-length 1 |
| mutual cycle | `(a\2)?(b\1)?(?<=\1)x`, `(a\|\2)(b\|\1)(?<=\1)x`, `(a\|\2)(b\|\1)(?<=\2)x`, `(a\2)(b\1)(?<=\1)x`, `(a(?:\2){0})(b\1)(?<=\2)x` | REJECT 125 | order 4 (bound) |
| cycle not reached | `(a\|\3)(b\|\1)(c)(?<=\3)x` (on `abcx`: [0-4]) | ACCEPT, lb 1 | one-length 1 |
| call + reference cycle | `(a(?2)?)(b\1)(?<=\2)x` | REJECT 125 | order 4 (bound) |
| chained | `(a)(\1)(?<=\2)x` (on `aax`: [0-3]), `(a)(b\1)(?<=\2)x`, `(a\|bc)(d\1)(?<=\2)x`, `((a\|bc)\2)(?<=\1)x`, `(?<=(a\|bc)(d\1))x`, `(a\|bc)(\1)(?<=\2)x` (on `bcbcx`: [0-5]) | ACCEPT 1, 2, 3, 4, 5, 2 | one-length 1, one-length 2, range [2,3], range [2,4], range [3,5], range [1,2] |
| `[vlb3 G11]` forward chain (the round witness) | `(\2)(\3)(a)(?<=\1)x`, `(\2)?(\3)?(a\|bc)(?<=\1)x`, `(?<=\1)(\2)(\3)(a)x` | ACCEPT 1, 2, 1 | one-length 1, range [1,2], one-length 1 (row 1 settles in round 3) |
| chained over the cap | `(a{300})(\1)(?<=\2)x` / `(a{300})(\1)(?<=\2\|b{1,2})x` | ACCEPT 300 / REJECT 200 | one-length / order 7 (cap) |
| forward inside the referenced group | `(a\2)?(b)(?<=\1)x`, `(a\|\2)(b)(?<=\1)x`, `(b\2)(a)(?<=\1)x` | ACCEPT 2, 1, 2 | one-length 2, 1, 2 |
| referenced group holds a call | `(a(?2))(b){0}(?<=\1)x` (on `abx`: [0-3]) | ACCEPT, lb 2 | one-length 2 |
| through a call | `(a)(\1)(?<=(?2))x` (on `aaax`: [1-4]), `(a)(?(DEFINE)(?<g>\1b))(?<=(?&g))x`, `(?(DEFINE)(?<g>a\2))(b)(?<=(?&g))x`, `(?(DEFINE)(?<g>a\2))(b\|cd)(?<=(?&g))x`, `(b)(?(DEFINE)(?<g>a\1))(?<=(?&g))x`, `(?(DEFINE)(?<g>\2))(a)(?<=(?&g))x` (on `aax`: [1-3]) | ACCEPT 1, 2, 2, 3, 2, 1 | one-length / range [2,3] for the `b\|cd` cell |
| through a call, refused | `(?(DEFINE)(?<g>a\2))(b+)(?<=(?&g))x`; self through a call `(?(DEFINE)(?<g>a\1))(?<=(?&g))x`, `(?(DEFINE)(?<g>\1))(a)(?<=(?&g))x` (the review's "order-dependent" cell: `g` IS group 1); `(?<=(a(?2)))x(b\1)?`, `(?<=(a(?2)))x(?(DEFINE)(b\1))` | REJECT 125 | order 4 (bound) |
| through a call, cap | `(a)(?(DEFINE)(?<g>\1{1,300}))(?<=(?&g))x` | REJECT 200 | order 7 (cap) |
| call to a recursive group (HEAD divergence, K-row) | `(a(?1){0})(?<=(?1))x`, `(?(DEFINE)(?<g>a(?&g){0}))(?<=(?&g))x`, `(a(?1)?)(?<=(?1){0}x)y` | REJECT 125 (pcrec COMPILES all three today) | order 4 (bound) |
| call, not recursive | `(?<=(?1))(a(?2){0})(b)x`, `(a)(?<=(?1))x` (on `aax`: [1-3]), `(a)(?<=\1(?1))x`, `(a\|bc)(?<=\1(?1))x` | ACCEPT 1, 1, 2, 4 | one-length / range [2,4] |
| re-entry | `(a(?<=\1))x`, `(a(?<=\1)\|b)x`, `(?<=(a(?<=\1)))x`, `((?<=\2)a)(b(?1))?x` | REJECT 125 | order 3 (re-entry; `[vlb3 G9]` its own sentence) |
| `[vlb3 G9]` re-entry through a call (K127, sentence moves) | `((?<=(?1))a)x` | REJECT 125 @1 | order 3, the re-entry sentence (HEAD: the unbounded sentence) |
| nested lookbehind, no re-entry | `(a(?<=\2))(b)(?<=\1)x` | ACCEPT, lb 1 | one-length 1 |
| `[vlb3 G8]` per lookbehind, not the union | `(a)(b(?<=\1))(?<=\2)x`, `(?<=\2)(a)(b(?<=\1))x` | ACCEPT 1, 1 | one-length 1 each |
| `[vlb3 G7]` `[vlb4 RDY-1]` nested, the inner's fault written first | `(a(?<=b(?<=\1)))x`, `(?J)(?<n>a)(?<n>b)?(?<=c(?<=\k<n>))x`, `(a(?<=b(?<=(?1))))x`, `(a)(?<=b(?<=\1+)c+)x`, `(?<=x(a(?<=b(?<=\1))))y`, `(?<=(a(?<=\1)))x`, `(?<=b(?<=(a\1)))x`; `(a(?<=b(?<=(?1))c+))x`, `(a(?<=(?<=(?1))\|c+))x` | REJECT 125 @7, @24, @7, @8, @12, @6, @5; @7, @6 | the inner's order (3, 1, 3, 4, 3, 3, 4; 3, 3), at the inner's offset, met first by the judging walk (HEAD gives @2 for the three `(?1)` cells) |
| `[vlb4 RDY-1]` nested, the OUTER's fault written first (post-order's counter-cells) | `(a(?<=b+(?<=(?1))))x`, `(a(?<=c+\|(?<=(?1))))x` (both AGREE at HEAD), `(a(?<=b+(?<=\1)))x`, `(a)(?<=b+(?<=\1+))x`, `(?J)(?<n>a)(?<n>b)?(?<=c+(?<=\k<n>))x`, `(a(?<=b+(?=(?<=\1))))x` | REJECT 125 @2, @2, @2, @3, @19, @2 | the OUTER, at its offset (HEAD: @2, @2, @8, @9, @25, @11). Sentence: the outer's table row (K-row for the reason) |
| `[vlb4 RDY-1]` stage 1, settled at parse (an OFFSET move) | `(?<=b+(?<=c+))x`, `(?<=b+(?<=c+)d)x`, `(?<=b+\|(?<=c+))x`, `(?<=b+(?=(?<=c+)))x`, `(?<=(?:b+\|(?<=c+)))x`, `[vlb4 DC-5]` `(?<=a(?(DEFINE)(?<=b+))c+)x`; controls `(?<=b(?<=c+)d+)x`, `(?<=(?<=c+)\|b+)x`, `(?<=(?=(?<=c+))b+)x` | REJECT 125 @0 each; controls @5, @4, @7 | the outer @0 (HEAD: @6, @6, @7, @9, @10, @15); the controls unmoved |
| `[vlb4 DC-2]` running sums per branch, at every level | `(?<=a{30000}(?:a{40000}(?<=c+)))x`, `(?<=b{30000}\1)(a{40000}(?<=c+))x`, `(a{40000}(?<=c+))(?<=a{30000}\1)x`, `(?<=a(?:b(?:c{40000}(?<=d+))c{30000}))x`; `(?<=(?:a{40000}a{40000}(?<=c+)))x` | REJECT 125 @23, @24, @9, @20; 187 @0 | the inner each (the group's sum is added when the group is complete); the ceiling @0 (HEAD @23) |
| `[vlb4 DC-3]` the hold widens G5's class (cells that agree at HEAD) | `(a)(?<=\1(?<=c+))x\2`, `(a)(?<=(?1)(?<=c+))x\2`, `(a)(?<=\1(?<=c+)(?C1))x`, `(a)(?<=\1\|(?<=c+))x\3` | REJECT 125 @9, @11, @9, @10 (HEAD agrees) | PREDICTED: the `\2`/`\3` resolution error, or the callout sentence. K-row, D26 tier 2 |
| `[vlb4 RDY-1]` the item-local ceiling and the waiting cap | `(?<=a{60000}b{6000}(?<=c+))x`, `(?<=(?:a{60000}\|b)c{6000}(?<=d+))x`; `(?<=a{1,300}(?<=c+))x`, `(?<=a{1,300}\|(?<=c+))x`, `(?<=a{1,300}(?<=c{1,300}))x` | REJECT 187 @0, 187 @0; 125 @12, 125 @13, 200 @12 | order 6 @0, @0 (HEAD: unbounded @19, @25); the inner @12, @13, @12 (unmoved) |
| `[vlb3 G7]` `[vlb4 RDY-1]` met inside a reached group | `(?J)(?<=\3)(?<n>a)(?<n>b)?(c(?<=\k<n>))x`, `(?<=\1)(c(?<=\1))x`, `(?<=\1)(a(?<=\1))x`, `(?<=\1b+)(c(?<=\1))x`, `(?<=a(?1)b+)(c(?<=\1))x`; the innermost is blamed: `((?<=(?2)))(a(?<=(?1)))`, `((?<=\2))(a(?<=\1))`, `(?<=\1)(b(?<=\2))(c(?<=\1))x`, `(a(?<=\2))(b\1)x` | REJECT 125 @28, @9, @9, @11, @14; @1, @1, @19, @2 | order 1 @28 (`[r124 V3-5]` HEAD @4), order 3 @9 (HEAD @0), @9 (HEAD @0), @11 (HEAD @0), @14; order 3 @1, @1, @19 (HEAD @0), @2 |
| `[r124 COMPLEXITY-1]` the zero-width doubling chain (the CLEAN mark's witness; HEAD refuses every k, rule 0) | `()(\1\1)(\2\2)(?<=\3)x`; k = 20; k = 2000 (21,787 bytes); k = 2001 | ACCEPT (k = 3, k = 20, k = 2000; k = 2000 in 0.014-0.017 s CPU (two runs)); k = 2001 "lookbehind is too complicated" @21788 (`ora1.py`, `lbbudget.py`, run here) | one-length 0 each (hand-worked: every group is empty), walked in k group entries; k = 2001: REQ-OPEN **lb-budget** (side A: one-length 0; side B: refused @21788) |
| `[r127 SOUNDNESS-1]` mark at RETURN, not at entry (SV21's witness) | `(?<=(x(?<=\2)))(b\1)y` | REJECT 125 @6 (run here, c47b241c7) | order 3 @6, the INNER (group 1, on the path, contains it) (HEAD: the shape-5 sentence @6, run here; a mark set at entry is a SILENT ACCEPT, hand-worked) |
| `[r124 COMPLEXITY-1]` `[r127 SOUNDNESS-1]` a width cycle through an inline-open group (rev 5.3's SV21 witness, which does not discriminate) | `(?<=(x\2(?<=c+)))(b\1)y` | REJECT 125 @0 (run here) | order 4 @0, the OUTER (HEAD: unbounded @8, the inner at parse). A mark set at entry ALSO gives @0 (review r127), so this row is not SV21's witness |
| `[vlb4 RDY-3]` a lookbehind nested in a LOOKAHEAD closes the cycle | `((?<=\2))(a(?=(?<=\1)))`, `((?<=\2))(a(?!(?<=\1)))`, `((?<=\2))(a(?=(?=(?<=\1))))`, `((?<=\2))(a(?=x\|(?<=\1)))`, `((?<=\2))(a(?=(?(DEFINE)(?<=\1))))`; `((?<=(?2)))(a(?=(?<=(?1))))`; `(a(?=(?<=\1)))x`, `(a(?<=b(?=(?<=\1))))x`, `(?<=\1)(a(?=(?<=\1)))x` | REJECT 125 @1 each; @1; @5, @10, @12 | order 3 at the first lookbehind; order 3 @1 (HEAD @16); order 3 @5, @10, @12 |
| `[vlb4 RDY-3]` the accept-set cell, and its call twin (HEAD divergence, K-row) | `((?=(?<=\2)))(a(?=(?<=\1)))` / `((?=(?<=(?2))))(a(?=(?<=(?1))))` | REJECT 125 @4 / @4 | order 3 @4 / order 3 @4. Rev 5.1 would have compiled the first. HEAD COMPILES the second, answers no match on `a` and gives up (`frames`) on `aa` |
| `[vlb4 RDY-3]` controls: a lookahead's own reference or call is not followed; a DEFINE on the path is not entered | `((?<=\2))(a(?=\1))`, `((?<=(?2)))(a(?=(?1)))`, `((?=(?<=\2)))(a(?=\1))`, `((?<=\2))(a(?(DEFINE)(?<=\1)))`, `((?<=(?2)))(a(?(DEFINE)(?<=(?1))))`, `(?<=\1)(a(?=(?<=b)))x` | ACCEPT 1 each | one-length 1 each (HEAD compiles only the second: it refuses every reference cell by rule 0, and the fifth as unbounded) |
| `[vlb4]` a lookbehind in a DEFINE inside a lookbehind (PCRE2 bug; pcrec follows the standard) | `(?<=a(?(DEFINE)(?<=b+)))x`, `(?<=a(?(DEFINE)(?<g>(?<=b+))))x(?&g)` | ACCEPT 1, 1 (never measured; the second matches `axb` at [1-2)) | REFUSED, order 4, at the inner's own turn, as at HEAD (§0 G1, stated) |
| `{0}` hides an unbounded construct (stage-1 HEAD divergence) | `(?<=(?:a+){0}x)y`, `(?<=(a+){0}x)y`, `(?<=(?:a\|b+){0}x)y`, `(a+)(?<=\1{0}x)y`, `[vlb3]` `(?<=(?:\1+){0}x)(b)y` (@0) | REJECT 125 (`[r124 TESTS-1]` pcrec COMPILES ALL FIVE today: `(a+)(?<=\1{0}x)y` too, the review's run at 2930c53ba; K140's witness list lacks it) | order 4 (bound) |
| `[vlb3 G1]` `{0}` re-entry (HEAD divergence) | `((?<=x(?:\1){0})a)` / the call twin `((?<=x(?:(?1)){0})a)` | REJECT 125 @1 / @1 (pcrec COMPILES the first today, refuses the second) | order 3 / order 3 |
| `{0}`, bounded | `(a)(?<=\1{0}x)y`, `(?<=(?:a{0,2}){0}x)y`, `(?<=(?:a{1,300}){0}x\|b{1,2})y`, `(a{1,300})(?<=\1{0}x\|b{1,2})y` | ACCEPT 1, 1, 2, 2 | the `{0}` part counts 0 (no cap from it) |
| `[vlb3 G1]` DEFINE is skipped (stage 1; pcrec compiles each at HEAD) | `(?<=a(?(DEFINE)(?<g>b+)))x`, `(?<=a(?(DEFINE)b+))x`, `(?<=a(?(DEFINE)(?<g>(?&g)b)))x`, `(?<=(?(DEFINE)a+)x)y`; the `{0}` control `(?<=a(?:b+){0})x` | ACCEPT 1 each; the control REJECT 125 @0 | one-length 1 each; the control order 4 |
| `[vlb3 G1]` DEFINE, references and calls | `(a(?(DEFINE)(?<g>b+)))(?<=\1)x`, `(?<=(?1))(a(?(DEFINE)(b+)))x`, `(a(?(DEFINE)(?<g>\1)))(?<=\1)x`, `((?<=x(?(DEFINE)\1))a)`, `(a(?(DEFINE)(?<g>b{40000}c{40000})))(?<=\1)x` | ACCEPT 1 each | one-length 1 each |
| `[vlb3 G1]` DEFINE call (HEAD divergence, closed) | `((?<=x(?(DEFINE)(?1)))a)` | ACCEPT, lb 1 (pcrec REFUSES it today) | one-length 1 |
| `[vlb3 G1]` DEFINE region search | `(a(?(DEFINE)(?<g>(?<=\1)b)))x` | REJECT 125 @17 | order 3 (the region search looks inside the DEFINE) |
| `[vlb3 G4]` ceiling under `{0}` (STATED divergence) | `(?<=(?:a{30000}b{35536}){0}x)y` / its 35535 twin / three bodies `(?<=(?:a{30000}){0}(?:b{30000}){0}(?:c{30000}){0}x)y`; through a reference `(a{40000}b{40000})(?<=\1{0}x)y`, `(a(?:b{40000}c{40000}){0})(?<=\1)x` | REJECT 187 @0 / ACCEPT 1 / ACCEPT 1; REJECT 187 @18, REJECT 187 @26 | ACCEPT, one-length 1, for all five: §0 G1's second stated divergence. pcrec compiles the first and fourth at HEAD; it refuses the fifth at HEAD (rule 0), so the fifth is a NEW pcrec-only accept |
| ceiling through references `[F9]` | `(a{65535})(?<=\1)x` / `(a{65535})(?<=\1b)x`; SUMMED `(a{30000})(?<=\1\1)x` / `(a{40000})(?<=\1\1)x` | ACCEPT 65535 / REJECT 187; ACCEPT 60000 / REJECT 187 | one-length / order 6 (ceiling) |
| `[vlb3 G10]` ceiling through a doubling chain | `(a{65535})(\1\1)(\2\2)(?<=\3)x`; 25 steps `(a{65535})(\1\1)...(\25\25)(?<=\26)x`; 25 call steps (`chain_call.txt`) | REJECT 187 @22; 187 @192; 187 @292 | order 6 (ceiling). `[vlb4 RDY-2]` The figure: "(this one has 262140)" for the first; "(this one has more than 65535)" for both 25-step chains (the clamp). HEAD prints the unbounded sentence for the call chain |
| `[vlb4 RDY-2]` the ceiling figure through a reference; stage 1 past 2^40 | `(a{65535})(\1\1)(?<=\2)x`; `(?<=(?:(?:a{65535}){65535}){65535})x`, `(?<=(?:(?:(?:a{65535}){65535}){65535}){2})x` | REJECT 187 @16; 187 @0, 187 @0 | order 6, "(this one has 131070)"; order 6, "(this one has more than 65535)" for both (HEAD: the unbounded sentence) |
| cap through SUMMED references `[F9]` | `(a{1,127})(?<=\1\1)x` / `(a{1,128})(?<=\1\1)x`; fixed `(a{200})(?<=\1\1)x` | ACCEPT 254 / REJECT 200; ACCEPT 400 | range [2,254] / order 7 (cap); one-length 400 |
| quantified reference `[F9]` | `(a\|bc)(?<=\1{2})x`, `(a\|bc)(?<=\1?)x` | ACCEPT 4, 2 | range [2,4], range [0,2] |
| zero-width group, accepted by both | `()(?<=\1a)x`, `(a{0})(?<=\1)x`, `(a?)(?<=\1)x` | ACCEPT 1, 0, 1 | one-length 1, one-length 0, range [0,1] |
| zero-width divergence through a reference `[F9]` | `((?:)*)(?<=\1)x`, `((?:)*a)(?<=\1)x`, `(a(?:\b)*)(?<=\1)x` | REJECT 125 | ACCEPT: §0 G1's stated divergence, counted on its own line |
| spellings | `\k<n>`, `\k{n}`, `\k'n'`, `(?P=n)`, `\g{n}` on `(?<n>a\|bc)`; `\g1`, `\g{1}`, `\g{-1}` on `(a\|bc)` | ACCEPT, lb 2 each | range [1,2] |
| polarity, caseless | `(a\|bc)(?<!\1)x`, `(a\|bc)(?<*\1)x` (on `bcbcx`: [2-5], g1 [2-4]), `(?i)(a\|bc)(?<=\1)x` (on `BCx`: [0-3]) | ACCEPT, lb 2 each | range [1,2] |
| `[vlb3 G20]` UTF, caseless, different byte lengths | `(?i)(k)(?<=\1)x` under UTF on `kKx` (K = U+212A) → [1-3) characters; `(?i)(s)(?<=\1)x` on `sſx` (U+017F) → [1-3); on `Kkx` (U+212A first) → [1-3) (`cells51u.out`; the binding reports byte spans) | ACCEPT, lb 1 each | one-length 1 (CHARACTERS) |
| nested lookahead (compiles today) | `(a)(?<=a(?=\1))x` | ACCEPT, lb 1 | one-length 1 (now deferred) |
| `[vlb3 G12]` nested lookahead inside a referenced group (SV8's witnesses) | `(a(?<=b(?=\1)))x`; `(?J)(?<n>a)(?<n>b)?(?<=x(?=\k<n>))y` | ACCEPT 1 each (pcrec compiles both at HEAD) | one-length 1 each |
| nonexistent group | `(a)(?<=\2)x` | REJECT 115 | the reference resolution error (§6.2.4) |
| ordinary-reason refusal | `(a)(?<=\1\|b+)x` | REJECT 125 @3 | order 4, at offset 3 (moved to postresolve) |
| `[vlb3 G5]` which diagnostic wins (pcrec's answers predicted, §6.2.4) | `(a)(?<=\1\|b+)(?<=c+)x`; `(a)(?<=\1\|b+)x\2`; `(a)(?<=\1\|b+(?C1))x`; `(a)(?<=\2\|b+)x` | REJECT 125 @3; 125 @3; 125 @3; 115 @8 | unbounded @13 (the second lookbehind, at parse); the `\2` resolution error @14; the callout sentence @12; the resolution error. K-row, D26 tier 2 |
| `[vlb3 G15]` `(*ACCEPT)` in a referenced group (LATENT) | `(?=(a(*ACCEPT)bc))\w+(?<=\1)x` (on `zzzax`: [3-5)) | ACCEPT, lb 1 | latent: `(*ACCEPT)` requires module `verbs` today. On that module's day `lo`/`hi` must stop at the verb (the table would say [3,3]: a false no-match). PLAN note on the verbs row |
| `[vlb3 G17]` `[vlb4 RDY-5]` reason follows the table's order (`[r124 V3-6, TESTS-2]` pre-existing for G17's cell only; RDY-5's pair TRADES one divergence for the other: HEAD prints the ceiling sentence @0 for both, agreeing with libpcre2 on the first) | `(?<=(?:b{60000}){2}\|c+)x`; `(?<=(?:a{40000}){2}(?:a+){0})y` / `(?<=(?:a+){0}(?:a{40000}){2})y` | REJECT 187 @0; 187 @0 / 125 @0 | order 4 (the unbounded sentence) for all three, at the right offset. K142 (the reason only); gate 7 pins the second cell's sentence with K142 named |
| pcrec-only (no oracle) | `(${v})(?<=\1)x` / `(?<=a+\|${v})x` | n/a | order 8 (rule 0) / order 4 (both as today) |
| `[vlb3 G6]` pcrec-only, through a call (7 → 5) | `(${v})(?<=(?1))x`, `(?(DEFINE)(?<g>${v}))(?<=(?&g))x` | n/a | order 8 (rule 0; HEAD prints the unbounded sentence) |
| `[vlb3 G3]` pcrec-only, compiles as today | `(?<=(?:${v}){0}x)y`, `(?<=(?(DEFINE)${v})x)y` | n/a | one-length 1 (rule 0 reads `hi`, which is finite) |

#### 6.2.6 Gates for stage 2 `[vlb2 F8, F10, F11, F15]` `[vlb3 G1, G5, G16, G18]`

1. **Gate 1, the oracle differential** (`run_lookaround_diff.sh`, stage 1's three modes), extended
   by a stage-2 section. Its generator's axes (F15), crossed pairwise rather than as a full
   product, each axis value reached at least once per mode:
   - reference position: before the lookbehind, inside, inside but written before its group,
     forward, inside a called group, inside a referenced group (chained), `[vlb3 G1]` inside a
     DEFINE on the width path;
   - the referenced group's class: fixed, varying, fixed over the cap, zero-width (empty,
     `{0}`), `[vlb3 G1]` holding a DEFINE body, unset-able, quantified, containing a reference,
     containing a call, containing a lookaround;
   - spelling: `\N`, `\gN`, `\g{N}`, `\g{-N}`, `\g{+N}`, `\k<n>`, `\k'n'`, `\k{n}`, `(?P=n)`,
     `\g{n}`;
   - `(?i)` off and on; polarity `(?<=`, `(?<!`, `(?<*`; modes `byte`, `utf8` (and
     `utf8-invalid` for one cell per class).

   It counts its own population per mode and the D142 expected-divergent subset (K35), each
   against a pinned floor. The review measured no new D142 class from references (READYR: 328
   cells, 1 difference, the stated class).
2. **Gate 2, identity** (`run_recursion_identity.sh`), stage 1's procedure. The flipped manifest
   is the corpus's reference-lookbehind `perr` rows, counted by the build (5 rows, 2 distinct at
   rev 5's freeze, §8). The newly-refused set (the lexical-bound class, and `[vlb4 DC-7]` the
   lookahead-nested call cycle) must be exactly the build's own count of it (0 expected). Then the re-pin goes in the landing commit, with no abi
   number (§6.2.9). `[F3]` G2's population for stage 2 is every corpus artifact containing a
   backreference, inside a lookbehind or not, since the scoping (§6.2.3) is what keeps the
   non-lookbehind ones still. The build confirms that the gate's call-free arm already covers
   them, and states the count. `[vlb3 G1, G11]` It also covers every corpus artifact with a DEFINE
   (the mark must move no byte) and every call-bearing artifact (the published `cwmax` and
   `minw` must not move when their loops fold into one function).
3. **Gate 3, the accept set and the classification control** (`vlb_accept.py`):
   - EXTRA gains §6.2.5's cells `[vlb3 G18]` minus the LATENT REFUSE rows (branch reset) and
     the pcrec-only rows (`${v}` is literal text to libpcre2, so `(${v})(?<=\1)x` would be
     pcre2-only if added mechanically). The two DECLARED divergent classes (a reference to a group
     containing an unbounded zero-width repeat; `[vlb3 G4]` a `{0}` body over the ceiling) are
     declared by the generator and counted on their own lines. The classifier looks through the
     reference into the group (F9);
   - both-refuse cells are counted per DECLARED class, so a class that vanishes from the
     population is visible (K35). The REASON for a refusal is the reject table's (gate 7);
   - `[F10]` **new: `rx_VALID_LB == PCRE2_INFO_MAXLOOKBEHIND`** for every cell both accept,
     stage-1 cells included. The ctypes binding gains one `pcre2_pattern_info` call
     (`pcre2_ctypes.py`; rev 5's `ora.py` uses it with info code 15). That is the only check that
     sees an over-estimated `hi` on a varying branch BELOW the cap: gate 1 is silent there (the
     extra candidates fail the end-check), and the classification control sees it only at the
     cap;
   - `run_lookaround_diff.sh`'s exact pin `VLB_ACC_EXPECT` is re-pinned. `[vlb3 G18]` `[vlb4 RDY-11]`
     `pcre2only=2` (today: `(a)(?<=\1)x` and `(a|bc)(?<=\1)x`, which stage 2 compiles) becomes
     **4** `[vlb4 DC-4]`: EXTRA carries EVERY latent-ACCEPT row, each declared LATENT by the
     generator, so a module's day moves the pin on purpose. They are `(?<=(?|(a)|(b)))\1x` (the
     reference outside a branch-reset lookbehind), G13's two calls-only cells
     `(?|(a)|(bc))(?<=(?1))x` and `(?|(bc)|(a))(?<=(?1))x` (libpcre2 ACCEPT; pcrec refuses by
     module `branch-reset`), and G15's `(?=(a(*ACCEPT)bc))\w+(?<=\1)x` (libpcre2 ACCEPT, lb 1;
     pcrec refuses by module `verbs`). Rev 5.1's pin of 1 counted one latent row while excluding
     the others; the pin no longer depends on a reading. The latent REFUSE rows (branch reset)
     stay out: both refuse them, for a reason gate 3 cannot see.
   - `[vlb4 DC-4]` **A third DECLARED class:** the PCRE2-bug cells `(?<=a(?(DEFINE)(?<=b+)))x` and
     `(?<=a(?(DEFINE)(?<g>(?<=b+))))x(?&g)` (libpcre2 ACCEPT; pcrec refuses, §0 G1). The generator
     declares them and counts them on their own line, beside the two divergent accept classes, so
     they never enter `pcre2only`.
   - `[vlb4 RDY-3]` EXTRA gains the accept-set cell `((?=(?<=\2)))(a(?=(?<=\1)))` (both refuse)
     and its controls `((?<=\2))(a(?=\1))`, `((?<=(?2)))(a(?=(?1)))` and
     `((?<=\2))(a(?(DEFINE)(?<=\1)))` (both accept, lb 1). The call twin
     `((?=(?<=(?2))))(a(?=(?<=(?1))))` is the HEAD divergence the K-row names: today it is a
     pcrec-only ACCEPT (the "bad" side), so it goes in with the landing, when it flips.
4. **Gate 4 (budget): nothing new.** A reference compare's work is charged at its own emission
   site, as outside a lookbehind (`vm_cost`'s `A_BREF` arm costs nothing; `vm_cost_look` sizes
   from the stored pair).
5. **Gate 5, sabotage** (§6.2.7).
6. **Gate 6 (encoding checks): unchanged.** No seam entry is added.
7. **Gate 7 (new), the reject table** (`tests/reject/run_reject_tests.sh`): one `reject_gated`
   row per refusal class, with its sentence and its offset (F8).
   - `[vlb3 G18]` The rows discriminate by SENTENCE and by OFFSET. There are four sentences:
     unbounded, duplicate name, re-entry (`[vlb3 G9]`, new) and rule 0. Most of the classes share
     the unbounded sentence; those rows are compile-against-refuse witnesses (the G3 collapse, as
     intended), not reason witnesses.
   - The classes: duplicate name (direct, through a call, through a reference, under `{0}`),
     unbounded group, recursive group (with and without `{0}`), self-reference, mutual cycle,
     cycle through a call, re-entry (through a reference, through a call: `((?<=(?1))a)x`), the
     lexical-bound class (`(?<=(?:a+){0}x)y`), the DEFINE region-search cell, the moved rule-0
     rows, and `[vlb3 G6]` one 7 → 5 call row (`(${v})(?<=(?1))x`).
   - `[vlb3 G7]` `[vlb4 RDY-1]` The judging walk's cells, BOTH directions: the inner first
     (`(a(?<=b(?<=\1)))x` @7, `(a(?<=b(?<=(?1))c+))x` @7) and the outer first
     (`(a(?<=b+(?<=(?1))))x` @2, `(a)(?<=b+(?<=\1+))x` @3); met in a reached group
     (`(?<=\1b+)(c(?<=\1))x` @11); the innermost blamed (`(?<=\1)(b(?<=\2))(c(?<=\1))x` @19); the
     stage-1 offset move (`(?<=b+(?<=c+))x` @0, `(?<=b+|(?<=c+))x` @0) and the item-local ceiling
     (`(?<=a{60000}b{6000}(?<=c+))x`, the ceiling sentence @0). One sabotage per direction
     (SV16, SV18). `[vlb4 DC-2]` A group's own running sum: `(?<=a{30000}(?:a{40000}(?<=c+)))x`
     @23 (the inner) and `(?<=(?:a{40000}a{40000}(?<=c+)))x` (the ceiling @0). `[vlb4 DC-5]` An
     unmet lookbehind at parse: `(?<=a(?(DEFINE)(?<=b+))c+)x` @0. `[vlb4 DC-3]` The hold's G5
     widening: `(a)(?<=\1(?<=c+))x\2`, pinned with pcrec's predicted answer (the `\2` resolution
     error) and a comment naming the K-row.
   - `[vlb4 RDY-3]` The lookahead-nested cycle `((?=(?<=\2)))(a(?=(?<=\1)))` @4 with the re-entry
     sentence, its call twin @4, and the DEFINE-in-a-lookahead cell
     `((?<=\2))(a(?=(?(DEFINE)(?<=\1))))` @1.
   - `[vlb4]` The DEFINE-in-a-lookbehind cell `(?<=a(?(DEFINE)(?<=b+)))x`, refused with the
     unbounded sentence, with a comment naming the stated PCRE2 divergence (§0 G1).
   - `[vlb3 G10]` `[vlb4 RDY-2]` The ceiling sentence WITH ITS FIGURE: `(a{65535})(\1\1)(?<=\2)x`
     pins "(this one has 131070)", and the 25-step chain and stage 1's
     `(?<=(?:(?:a{65535}){65535}){65535})x` pin "(this one has more than 65535)". The row pins
     which figure, so SV15 can tell a clamped figure from an honest one.
   - `[vlb3 G5]` The precedence cells, pinned with pcrec's post-stage-2 answers and a comment
     naming the K-row, so a fix of that row moves them on purpose.
   - `[r124 V3-6, TESTS-2]` `(?<=(?:a{40000}){2}(?:a+){0})y`, pinned with stage 2's "unbounded"
     @0 and a comment naming K142: HEAD agrees with libpcre2 here, and stage 2's reason move is on
     purpose.
   - `[r127 SOUNDNESS-1]` The CLEAN mark's order witness `(?<=(x(?<=\2)))(b\1)y`, the INNER @6
     with the re-entry sentence (order 3) (SV21: a mark set at entry COMPILES it, a silent
     accept). `[r124 COMPLEXITY-1]` Rev 5.3's cell `(?<=(x\2(?<=c+)))(b\1)y` stays as a plain row,
     the outer @0 with the unbounded sentence; it discriminates nothing about the mark.
   - `(a)(?<=\1)x` becomes an accept control. Today's two err-125 controls stay. The coverage
     count line moves (§6.2.9 V5).
8. **The facts control (F3):** `--emit-facts '(a|bc)\1$'` prints `RX_END_WINDOW "none"`. It is
   one cell in the stage-2 section of `tests/lookaround`. `[vlb3 G12]` SV4's re-aimed witness
   (`(a|bc)(?<=\1)\1$`, below) is a second cell, which the scoping plant turns red.
9. **`[vlb3 G16]` The call sweep, run BY NAME.** `tests/recursion/run_lookbehind_call_sweep.py`
   (`make test-recursion-lbsweep`) is OPT-IN, so `make test` does not run it. The build lane's
   brief names it as a run the lane owes (its population gains rev 5's through-a-call cells, its
   classifier moves, §6.2.9 V5). Its `docs/testing.md` paragraph ("`test-recursion-lbsweep`, and
   why its verdict is ...") is the testing reader that moves. `docs/testing.md` has no gate-3
   text, so rev 5's "where it describes gate 3" had no target.
10. `[r124 COMPLEXITY-1, COMPLEXITY-2, COMPLEXITY-6]` **Gate 10 (new), the growth witnesses.** Two
   halves, because the two failure classes differ by kind:
   - **(a) the EXPONENTIAL class, red in `make test`.** One compile, in the stage-2 section of
     `tests/lookaround`, of the zero-width doubling chain at k = 2000 (21,787 bytes, generated by
     the section, not stored), under the harness's `$TIMEOUT_BIN`. Rev 5.2's walk enters about
     2^2000 bodies and never ends; the marked walk is linear; libpcre2 takes 0.014-0.017 s CPU (two runs) (run here). The
     firing timeout is the red, and its size is not a tuning constant (memory
     pcrec-suspect-tuning-constants): the gap it reads is exponential against linear, so any
     timeout the section already uses discriminates. Expected under lb-budget side A: COMPILE,
     length 0, and `x` matches at [0, 1); under side B the k = 2000 cell compiles (the limit's
     last legal size) and a k = 2001 twin refuses at 21788 (`[r127]` also the INTERIM's cells,
     §6.2.2, until the owner rules). SV20's detector. `[r127 COST-3]` It is also the judging
     walk's STACK witness (a path 2000 deep on the normal stack).
   - **(b) the POLYNOMIAL class, the growth sweep's per-doubling report** (tests/growth,
     `make test-growth`, opt-in; `run_growth.py --doubling`, with its own constants
     `DOUBLING_RATIO` 3.0 and `DOUBLING_MIN_CPU` 0.25 s; a REPORT line, never a red, by the owner's
     ruling growth-doubling-report). New axes, each a `limit` family in `cells.tsv` at doubling
     sizes (DOUBLING_START 500 up): the doubling chain (to 4000 under side A, to the cap under
     B); the single-reference chain `(a)(\1)...(\{k−1})(?<=\k)x`; the many-lookbehinds shape
     written callee-first (COMPLEXITY-6's `manylbrev`: G = 400 with L doubling, and L = 2000
     with G doubling); and the forward reference chain `(\2)(\3)...(\n)(a)(?<=\1)x`, Jacobi's
     worst order (COMPLEXITY-2: rev 5.2's column was O(n·Σ|region|) here, the SCC order is one
     evaluation per row). `[r127 COST-1, COST-2]` A FIFTH family: the mid-base bidirectional
     reference chain (group i = `(x\g{i+1}|x\g{i-1})`, the middle group adds the alternative
     `a`, closed by `(?<=\g{1})y`; review r127's `cost/gen.py ref N`). It is the only family
     with a NONTRIVIAL component: the four above are DAGs of rows and never reach the in-component
     loop. Under the saturation shortcut it must stay linear; with the shortcut removed it is
     quadratic (×3.99 per doubling in the review's model). Its cells run under
     `scripts/watchdog -m` (a review run of a call twin reached 27.6 GB). Today's `spine` units repeat one text, so a NUMBERED-unit generator is
     new in the runner (test code, the build's). The SCC order moves no value, so this report is
     its only detector (no sabotage row can go red on time alone; stated, not hidden).
   - **(c) the describe path's growth families** (§6.2.4: `filler`, `chain`), measured by the
     build and reported against the bound the manager rules.

#### 6.2.7 Sabotage rows (ids from the build lane's range) `[vlb2 F10, F11]` `[vlb3 G1, G7, G10, G11, G12]`

Every witness below routes VM (lookaround rows are `VM_ONLY`), except SV4's, which is a facts
cell. Each row names what makes it fail.

| id | sabotage | witness | detector |
|---|---|---|---|
| SV1 | the scoped walk's `A_BREF` arm reads the kind row (today's ANY) | `(a\|bc)(?<=\1)x` refused | gate 3's `VLB_ACC_EXPECT` (pcre2only grows), gate 1 |
| SV2 | the table's `hi` + 1 on a varying row (`lo < hi`) | `(a\|bc)(?<=\1)x`: `rx_VALID_LB` 3, libpcre2 2 | gate 3's VALID_LB compare, the only red on cells below the cap (F10). `[vlb3 G12]` Not the ONLY red overall: EXTRA's cap cells `(a{1,255})(?<=\1)x` and `(a{1,127})(?<=\1\1)x` cross 255 under the plant, so `VLB_ACC_EXPECT` goes red too. The mech row names BOTH reds; the compare's own failability is its per-cell line on `(a\|bc)(?<=\1)x` |
| SV3 | `[vlb3 G3]` `hs` read arithmetically (a maximum of 0 counted as 0) | `(a(?1){0})(?<=\1)x`, `(a(?1){0})(?<=(?1))x`, `(?<=(?:a+){0}x)y` compile | gate 3 (accept set), gate 7 |
| SV4 | scoping leak: the reference width published on `A_BREF` nodes and read by `pcrec_cwmax` with no table | `[vlb3 G12]` `(a\|bc)(?<=\1)\1$` gains `RX_END_WINDOW "5"` (honest: "none"). `(a\|bc)\1$` stays the plain no-lookbehind CONTROL: with no deferred lookbehind the table is not built, so the plant cannot reach it | gate 8's facts cells; gate 2's backreference population |
| SV5 | the duplicate-name rule dropped | `(?J)(?:(?<n>a)\|(?<n>b))(?<=\k<n>)x` compiles | gate 3, gate 7 |
| SV6 | the re-entry walk's `A_BREF` arm returns (today's) | `(a(?<=\1))x` compiles | gate 3, gate 7 |
| SV17 | `[vlb4 RDY-3]` the walk skips lookahead bodies whole (K127's `A_LOOK` arm today), so it never meets a lookbehind nested in a lookahead | `((?=(?<=\2)))(a(?=(?<=\1)))` COMPILES (the accept-set cell), and `[vlb4 DC-6]` so does `((?<=\2))(a(?=(?<=\1)))` (the first lookbehind passes, and the second meets it already judged) | gate 3 (accept set: a pcrec-only accept), gate 7. It is the opposite plant to S1455/SV8 (which follow a lookahead's OWN references), so the pair brackets the rule |
| SV7 | the re-entry walk keeps its call-free early return | `(a(?<=\1))x` compiles while `((?<=\2)a)(b(?1))?x` stays refused | gate 7's call-free row (the pair discriminates) |
| SV8 | the edge walk follows lookahead bodies | `[vlb3 G12]` `(a(?<=b(?=\1)))x` refused (re-entry fires) and `(?J)(?<n>a)(?<n>b)?(?<=x(?=\k<n>))y` refused (duplicate name fires); both ACCEPT lb 1 in libpcre2 and compile at HEAD. Rev 5's witness `(a(?=\1)\|b)(?<=\1)x` cannot go red: following a lookahead changes no VALUE (the scoped walk's `A_LOOK` arm is 0) | gate 3, gate 7. **Not a new id:** it is S1455's plant (`cg_length_calls` descends into every `A_LOOK`), so the two witnesses join S1455 |
| SV9 | rule 0 keeps references | `(a+)(?<=\1)x` prints the rule-0 sentence. `[vlb4 RDY-11]` Rev 5.1's second witness (`(a)(?<=\1)x` refused) is dropped: rule 0 reads `hi`, which comes from the table and is finite there, so the plant does not refuse it | gate 7 (`[vlb3 G2]` it pins order 4's sentence) |
| SV10 | the deferral predicate stays `pcrec_has_call` | `(?<=\1)(a)` refused at parse | gate 3, gate 1 |
| SV11 | the cycle saturation bypassed: the table starts at 0 (or at the arena zero) instead of the top | `(a\|\2)(b\|\1)(?<=\1)x` compiles (rows read [0,0]: an UNDER-estimate) | gate 3, gate 7 |
| SV12 | `[vlb3 G1]` the definition-only mark ignored (a DEFINE read as `{0}`) | `(?<=a(?(DEFINE)(?<g>b+)))x` refused (a stage-1 regression), `((?<=x(?(DEFINE)\1))a)` refused | gate 3 (accept set), gate 1 |
| SV13 | `[vlb3 G1]` the region search skips a marked node too | `(a(?(DEFINE)(?<g>(?<=\1)b)))x` compiles | gate 7, gate 3 |
| SV14 | `[vlb3 G11]` the table's loop runs ONE round (S171's shape, on the one loop). `[r124 COMPLEXITY-2]` Under the SCC order a DAG needs no second round, so the plant is RE-AIMED: the components are evaluated once each in TOPOLOGICAL order (callers first) instead of reverse topological | `(\2)(\3)(a)(?<=\1)x` refused (row 1 reads rows 2 and 3 while they are still at the top) | gate 3, gate 7. S171 re-anchors here, keeping its `inlookaround.rxt` witnesses. `[r127 COST-1]` A plant on the IN-COMPONENT round loop (stop after Gauss-Seidel round 1) now concerns the OPAQUE columns only (the followed column saturates). Its witness is review r127's `(?(DEFINE)(x(?2))(x(?3)\|x(?1))(a\|x(?4)\|x(?2))(x(?5)\|x(?3))(x(?4)))(?1)(?5)` (libpcre2 COMPILE OK, run here; `xxaxxa` matches [0,6), `xxaxx` no match, the review's runs): the `minw` fixpoint is {3,2,1,2,3} in 4 rounds, and after ONE round either Tarjan root order leaves two rows at the top (rows 4-5 or rows 1-2), published on a reachable `A_CALL` (the review's model). The VALUE move is confirmed by that model; whether an ANSWER moves depends on `pcrec_minw`'s readers, so it is SUSPECTED until the build runs it. Rev 5.3's "no known witness" is withdrawn |
| SV15 | `[vlb3 G10]` `[vlb4 RDY-2]` the clamp removed, or put back at 65536 | removed: the 25-step chain and `(?<=(?:(?:a{65535}){65535}){65535})x` print the unbounded sentence. At 65536: `(a{65535})(\1\1)(?<=\2)x` prints "(this one has 65536)" | gate 7 (its rows pin the ceiling sentence AND its figure) |
| SV16 | `[vlb3 G7]` `[vlb4 RDY-1]` a met lookbehind is not judged as itself: its body is walked as part of the walking lookbehind, so its faults are charged to the outer (rev 5's ascending order with a closure) | `(a(?<=b(?<=\1)))x` refused @2 (the outer's re-entry), `(?<=\1b+)(c(?<=\1))x` refused @0 | gate 7 (its rows pin @7 and @11) |
| SV18 | `[vlb4 RDY-1]` post-order: every nested lookbehind judged before the one containing it (rev 5.1's order) | `(a(?<=b+(?<=(?1))))x` refused @7, `(?<=b+(?<=c+))x` @6 | gate 7 (its rows pin @2 and @0) |
| SV19 | `[vlb4 RDY-1]` a path stop blamed on the lowest open walk, not the innermost | `(?<=\1)(b(?<=\2))(c(?<=\1))x` refused @0 | gate 7 (its row pins @19) |
| SV20 | `[r124 COMPLEXITY-1]` the CLEAN test removed: every group entered at every reference (rev 5.2's walk) | the zero-width doubling chain at k = 2000 does not finish | gate 10 (a): its timeout is the red. `[r124 V3-5]` Note SV19's prediction: @0 is also HEAD's answer for its cell, so read SV19's red with gate 7's pin, not alone |
| SV21 | `[r124 COMPLEXITY-1]` the CLEAN mark set at ENTRY instead of at return | `[r127 SOUNDNESS-1]` `(?<=(x(?<=\2)))(b\1)y` COMPILES (a silent accept, hand-worked) instead of refused @6 (libpcre2 125 @6, run here). Rev 5.3's witness `(?<=(x\2(?<=c+)))(b\1)y` gives @0 under the mutant too, so it could not fail | gate 7 (its row pins @6, order 3) |

**Existing rows that move** `[vlb3 G12]` (each re-anchored or retired in the landing, with
`REACH_ONLY=1` for every moved witness, BOILERPLATE's delivery bar):
- `[vlb4 RDY-4]` **S172** (postresolve.c's insertion sort by `u.look.at`): under the ruled order
  (§6.2.2) the pass KEEPS that ascending sort, so its anchor does not move. Its witnesses are
  two non-nested lookbehinds, which tells "pass order" from the in-walk judging that SV16 plants,
  so it stays its own row. Its header's claim ("ascending pattern offset ... what libpcre2
  does") gains the in-walk clause: ascending is libpcre2's order for lookbehinds no walk meets,
  and a lookbehind met inside another's walk is judged there. Its `SAB_REACH` probes call-bearing
  lookbehinds and stay valid. The build re-runs `REACH_ONLY=1` for it with the others.
- **S1981** loses its `(a)(?<=\1)x` row, which compiles after stage 2. Its reach falls to the
  variable row, and its anchor (the `pcrec_cwmax_static` call in `la_widths`) moves with the fold
  into the lookbehind entry. It is re-anchored and its `SAB_DOC_FIGURE` updated.
- **S171** (the `cwmax` fixpoint runs one round) and **S-U10** (the `cwmin` fixpoint runs one
  round) are witnessed ONLY through the lookbehind rule (`tests/recursion/inlookaround.rxt`).
  After stage 2 a call in a lookbehind reads the table, so both would go undetected
  ([MECH-REACH]). S-U10 RETIRES with the fixpoint it plants (§6.2.1). S171 re-anchors to the
  one loop function (SV14's site), where the table's round bound and the published `cwmax`'s
  share one text. `[r124 COMPLEXITY-2]` Its anchor today is the per-round whole-tree publish visit, which the
  site-list publish replaces, so it re-anchors to the one loop's component order (SV14's site);
  with the SCC order a DAG of rows has no second round to cut, so a one-round plant on a DAG
  reaches nothing (SV14 is re-aimed to the order). The build re-aims S171's witnesses with
  `REACH_ONLY=1`.
- **S1454** (postresolve.c's call of `pcrec_callgraph_lookbehind_recurses`) re-anchors to
  postresolve's call of the judging walk (`[vlb4 DC-9]`: the re-entry query is that walk).
- **S1455** and **S1490** (`cg_length_calls`' `A_LOOK` arm) re-anchor to the widened edge walk.
  S1455 gains SV8's two witnesses.
- **S170** (the `la_widths` call in `pcrec_lookaround_fix_widths`) re-anchors to the lookbehind
  entry's call.
- `tests/recursion/inlookaround_self.rxt` and `inlookaround_self.gen.py`: the rule comment (the
  K127 walk) moves.
- `[r124 V3-7]` **S413** (`S413_utf_lb_lookbehind_not_raised.sh`) deletes the parse hook's SETTLE
  arm's `la_lb_raise(cx, w, info.nbr);` (mod_lookaround.c), the arm V3 rewrites (it judges at the
  OUTERMOST close and holds nested refusals). Whether the line survives, and whether LB is still
  raised at parse for a held nested lookbehind, is the build's; it re-checks the anchor and the
  row's `(?<=..)b` reach.
- `[r124 V3-7]` **S136** (`S136_width_rule_accepts_variable.sh`) plants on `out[i].lo = (int)lo;`
  / `out[i].hi = (int)hi;` in `la_widths`, which V3 rewrites to read `lo`/`hi`/`hs` with order 4
  first. It likely survives textually; listed so the build checks it ([MECH-REACH]).
- `[r124 V3-7]` **S169** plants on `pcrec_postresolve(&cx, root);` in compile.c with
  `SAB_COUNT=1`. It stays single-sited only because the describe route reaches postresolve
  through the SAME `compile_driver` line (§6.2.4); a separate call in `pcrec_count_groups` would
  break its count. Its description ("its body carries a call") is a reader that moves with the
  deferral predicate.

#### 6.2.8 Spec hunks, re-cut from HEAD's text `[vlb2 F4, F9]` `[vlb3 G1, G4, G6, G9, G14, G19]`

D80: these ride the landing. Rev 1-4's §10 stage-2 bullets were written against rev 3's text,
and two of them target clauses that do not exist at HEAD.
- **`pattern_language.md` §2.4**, the refusal-shape table. Shape 5's example "(a backreference
  inside a lookbehind, §7.4; ...)" becomes `[vlb3 G6]` "(a lookbehind whose length depends on a
  variable or a consuming callout, §7.4; ...)". Shape 7's parenthetical gains "a backreference by
  a duplicated name, or `[vlb3 G9]` a length that depends on a group containing the lookbehind".
- **§7.3¶6.** "A backreference inside a lookbehind is refused (§7.4)" becomes: a backreference
  inside a lookbehind counts its group's length (§7.4¶5c); by name, to a duplicated name, it is
  refused (`(?J)(?:(?<n>a)|(?<n>b))(?<=\k<n>)x`), and a numbered reference to such a group is
  not (`(?J)(?<n>a)|(?<n>bc)(?<=\1)x` compiles). (Rev 1's hunk put the duplicate-name sentence in
  §7.3¶5. It lives in ¶6, beside the rule it qualifies, and §7.3¶5 is unchanged.)
- **§7.4¶5.**
  - `[vlb3 G6]` The three-member sentence becomes, by length: "So is a lookbehind whose length
    depends on a module `vars` variable or a consuming callout, directly or through a
    backreference or a call (`(?<=${v})`, `(?<=a(?C"c,consume"))`, `(${v})(?<=\1)`, shape 5),
    unless an alternative is unbounded without them (`(?<=a+|${v})`: shape 7)". `(a)(?<=a+|\1)`
    and `(?<=(a)\1{2,})` leave this sentence: with references counted, they are simply unbounded.
  - `[vlb3 G19, G1]` **¶5 gains the lexical rule, a stage-1 change** (it holds for lookbehinds
    with no reference and no call; ¶5's own sentence now implies `(?<=(?:a+){0}x)y` compiles):
    "Whether a length is bounded is read from the pattern's text: an unbounded construct under
    `{0}` still makes the alternative unbounded (`(?<=(?:a+){0}x)y` is refused), though its
    length counts 0 (`(?<=(?:a{1,300}){0}x|b{1,2})y` compiles, and the 255 cap does not apply).
    A `(?(DEFINE)...)` body is not part of the length at all (`(?<=a(?(DEFINE)(?<g>b+)))x`
    compiles)."
  - The zero-width divergence sentence gains "or a backreference to a group containing one
    (`((?:)*a)(?<=\1)x`)".
  - `[vlb3 G4]` **A second stated divergence:** "pcrec also accepts a lookbehind with a `{0}`
    repeat whose body could match more than 65535 characters (`(?<=(?:a{30000}b{35536}){0}x)y`,
    `(a(?:b{40000}c{40000}){0})(?<=\1)x`), which libpcre2 refuses: it applies its 65535 ceiling
    to each `{0}` body. The length pcrec checks, 1 here, is within the ceiling."
- **§7.4¶5c (new): backreferences.** It states:
  - a reference counts its group's length at both ends, with examples (`(a|bc)(?<=\1)x` on `bcx`
    → `[0, 3)`; a fixed group is one length; forward, chained and through-a-call references);
  - sums count against the cap and the ceiling (`(a{1,128})(?<=\1\1)x`, `(a{40000})(?<=\1\1)x`
    refused);
  - an unset group fails the reference;
  - a lookbehind is refused when its length reaches a group whose length is not bounded. That
    includes a group that depends on itself through references or calls, and anything under
    `{0}`: `(a+)(?<=\1)x`, `(a|\2)(b|\1)(?<=\1)x`, `(a(?1){0})(?<=\1)x`, `(?<=(?:a+){0}x)y`;
  - `[vlb3 G9]` it is refused, with its own sentence, when its length reaches a group that
    contains it, through a reference or a call (`(a(?<=\1))x`, `((?<=(?1))a)x`). `[vlb4 RDY-3]`
    Lookbehinds met on the way count, including one written inside a lookahead:
    `((?=(?<=\2)))(a(?=(?<=\1)))` is refused, while a reference written directly in a lookahead
    is not followed (`((?<=\2))(a(?=\1))` compiles);
  - it is refused in a pattern that uses `(?|` (§8.1: latent);
  - by name to a duplicated name, `[vlb3 G19]` directly or through a referenced or called group
    (`(?J)(?<n>a)(?<n>b)?(c\k<n>)(?<=\3)x`);
  - a reference inside a nested lookahead, or `[vlb3 G1]` inside a `(?(DEFINE)...)` body, is not
    followed (`(a(?=\1)|b)(?<=\1)x`, `((?<=x(?(DEFINE)\1))a)` compile); one under `{0}` is
    (`((?<=x(?:\1){0})a)` is refused).
- **§7.4¶5a.** Gains the call twin of the `{0}` rule: `(a(?1){0})(?<=(?1))x` is refused.
  `[vlb4 RDY-10]` Its re-entry sentence says such a lookbehind "has no length". G9 ruled that
  false (its length is finite), so the sentence is re-worded to the re-entry fact: "A lookbehind
  whose length depends, through a call, on a group containing that lookbehind ... is refused, as
  libpcre2 refuses it". `[vlb4 RDY-3]` The nested clause "a call inside a nested lookbehind is
  (followed)" becomes "a call inside a lookbehind nested in it, or nested in one of its
  lookaheads, is (`((?<=(?2)))(a(?<=(?1)))` and `((?=(?<=(?2))))(a(?=(?<=(?1))))` are refused)".
  The lookahead clause keeps its two compiling examples: a call written DIRECTLY in a lookahead is
  not followed.
- **§9¶2.** "a lookbehind containing a backreference, a variable or a consuming callout (§7.4)"
  becomes `[vlb3 G6]` "a lookbehind whose length depends on a variable or a consuming callout
  (§7.4)".
- **§9¶2a.** The divergence clause gains "or a backreference to a group containing one" and
  `[vlb3 G4]` the `{0}` ceiling divergence. `[vlb4]` It also gains the refuse-side clause, which
  describes behaviour at HEAD that the spec never stated: "pcrec refuses a lookbehind written
  inside a `(?(DEFINE)...)` body inside another lookbehind when its own length is unbounded
  (`(?<=a(?(DEFINE)(?<=b+)))x`); libpcre2 10.46 does not check that lookbehind, compiles the
  pattern, and through a call can answer wrongly". This is pre-existing behaviour, not a stage-2
  change.
- **`vars.md` §6**, its refusal table's lookbehind row: the sentence becomes rule 0's re-worded
  one (`[vlb3 G6]`).
- **`match_api.md` §9.4¶2** (LB): re-read. A reference counts its group's width in libpcre2's
  `max_lookbehind` and in pcrec's, so the wording holds.
- `[vlb3 G14]` **`cli.md` §2.13¶1** (`--count-groups`). "Runs the real parser, parse only, nothing
  emitted" becomes: "Runs the real parser and the compile's checks that follow it, up to (not
  including) building and emitting the matcher, and prints the capturing-group count". The
  sentence "A pattern pcrec refuses is refused with the diagnostic a compile would give" stays,
  and is now true for a lookbehind whose length is decided after parsing. If the build lane's
  measurement forces the fallback (§6.2.4), ¶1 is narrowed instead, and the manager rules the
  words.
- **Not spec:** `docs/pcre2_compliance.md` and the annotation store, through the
  compliance-refresh skill after landing (they quote the shape-5 sentence today).

#### 6.2.9 The stage-2 build units `[vlb2 F11, F14]` `[vlb3 G1, G11, G14, G16, G20]`

"New" means a file the unit adds. Rev 5's readers were found by grep at main `eb83f0902`; rev
5.1's at main `3a190b8d7` (the same `src/`, `cli/`, `tests/` and `docs/spec/`); rev 5.2's additions at
main `d600e06fc`. The build re-greps them (K35).

| unit | changes | readers that move with it | readiness after rev 5.3 `[r124]` |
|---|---|---|---|
| V1 the table (src/opt/callgraph.c) | `[vlb3 G11]` ONE table keyed by group number, built at `pcrec_callgraph_build`'s position, its early return widened to "no call and no deferred lookbehind"; storage on its own Ctx field (`cx->callgraph` still NULL for call-free patterns); ONE loop function parameterised by recurrence and reference treatment (`minw` and the published `cwmax` become calls of it, values unchanged); the references-followed column `lo`/`hi`/`hs` (its clamp is V2's walk arithmetic, `[vlb4 RDY-2]`); `[vlb4 RDY-8]` the opaque columns keep per-round publishing (the loop takes the publish step as a parameter), and the followed column passes the table; the width-path edge walk (`cg_length_calls` widened: references as edges, the duplicate-name flag, definition-only nodes not entered, met lookbehinds, `[vlb4 RDY-3]` those inside lookaheads included, walked only by the judging walk); the row closure; the region-root lookup the judging walk reads (`groot`, by group number); `[vlb4 RDY-1, DC-9]` `pcrec_callgraph_lookbehind_recurses` RETIRES: its walk becomes V3's judging walk, which answers order 3 (rev 5.1's per-lookbehind closure is not built), and its call-free early return goes with it; RETIRED as well: the `cwmin` fixpoint, `cg_cwmin_publish`, `u.call.cwmin` | internal.h's declarations (K127's at the callgraph block; the `u.call.cwmin` field and its comment); callgraph.c's file header (what the graph answers), the cwmax fixpoint header's and `cg_cwmin_publish`'s "safe" sentences (F12); compile.c's comments at `pcrec_callgraph_build` ("a call-free pattern returns from it having allocated one array") and at `pcrec_select_engine` ("returns at its first scan with `cx.callgraph` NULL, having written nothing"); mrl.c's `pcrec_cwmin` `A_CALL` comment ("filled by src/opt/callgraph.c's third fixpoint"); src/opt/CLAUDE.md's callgraph, postresolve and mrl.c entries (the last says the width pair's "only caller is module `lookaround`'s width rule", false at HEAD already); `cx->callgraph`'s readers, unchanged and checked: `emit_vm.c` (`v->cg = cx->callgraph`), `nfa.c` (the splice bound), `lower_enc.c` (the assert) | `[r124]` READY once the r124 fix-induced critic passes (listed text fixes applied, additions below). Was: READY once the rev 5.2 diff check passes: RDY-3 (the lookahead descent, the K-row's fix), RDY-8 (rows, publish) and RDY-1's walk are specified |
| V2 the scoped walk (src/opt/mrl.c) and `[vlb3 G1]` the DEFINE mark (src/parse/mod_recursion.c, internal.h's `A_REP` payload) | `cwmax_walk`/`pcrec_cwmin` take the table and the lexical flag; `A_BREF`'s own arm; `A_CALL` reads the table when given one, and `pcrec_cwmin`'s reads 0 without one; the `A_REP` arm's lexical `{0}` and the definition-only mark; the lookbehind entries; `pcrec_cwmax_static` folded and deleted; `pcrec_rcport_define` sets the mark, and `[vlb4 RDY-6]` so does rxt_compose.c's definitions injection; `[vlb4 RDY-2, DC-1]` in the lookbehind entries, finite sums and products clamp at `PCREC_W_UNBOUNDED − 1` for `lo`, `hi` and `hs` (one place, both timings) | the `pcrec_cwmax` header's `A_BREF` paragraph ("unbounded, deliberately ... pcrec does not build that yet ([VLOOKBEHIND] stage 2)"); `[vlb3 G16]` `cwmax_walk`'s `A_BREF` label comment and the "[INLINE-C] 1a" shared-arm comment; `row_cwmax`'s header (names `pcrec_cwmax_static`); the file header's "WHY TWO UNITS ARE TWO FUNCTIONS AND NOT A PARAMETER" (gains §6.2.3's sentence); the `A_CALL` arm's "`A_BREF`'s arm one up stops there" sentence; `pcrec_cwmin`'s "0 EXACTLY" (gains "for the readers without a table"); internal.h's width-pair comment ("may UNDER-estimate for free ... may OVER-estimate for free", F12) and `pcrec_cwmax_static`'s declaration; `A_VAR`'s justification in internal.h, which leans on `A_BREF`'s arm; mod_recursion.c's port comment ("builds it as an A_REP `{0}` node") gains the mark; `[vlb4 RDY-6]` src/parse/rxt_compose.c's injection and its "Not a new shape ... structurally identical trees" comment (the mark is set there too); `pcrec_sat_add`/`pcrec_sat_mul` (re-read, unchanged: the clamp is the lookbehind entry's); atomic.c's "IT IS NOT A `DEFINE` RULE" (re-read, unchanged, §6.2.1); unchanged and checked: endwin.c, startanch.c, `tests/mrl/cwmax_check.c` (its entries take no table) | `[r124]` READY once the r124 fix-induced critic passes (listed text fixes applied, additions below). Was: READY once the diff check passes (RDY-6: both builders; RDY-2: the clamp's one place) |
| V3 the rule (src/parse/mod_lookaround.c, src/opt/postresolve.c) and `[vlb3 G14]` the describe path (src/core/compile.c) | the deferral predicate (call or backreference); `la_widths` on `lo`/`hi`/`hs` in HEAD's control flow (§6.2.2 orders 4-8); rule 0's sentence by length (`[vlb3 G6]`); the duplicate-name, branch-reset (body and reached rows, `[vlb3 G13]`) and re-entry (`[vlb3 G9]` its own sentence, K127's call arm included) verdicts in `la_width_refusal`; `pcrec_lookaround_fix_widths` takes the table; `[vlb4 RDY-1, DC-9]` the JUDGING WALK (§6.2.2: written order, the path, met lookbehinds judged where met) is ONE function in mod_lookaround.c, the rule's home. The parse hook calls it with no table (a subtree settled at parse holds no reference and no call, so there is no edge and no path), and `pcrec_postresolve` calls it with V1's table and region roots. `pcrec_postresolve` keeps its ascending pass and runs the walk per lookbehind, skipping judged ones; the parse hook judges at the OUTERMOST lookbehind's close and holds a nested refusal until then (a stage-1 offset move); `[vlb4 RDY-5]` order 4 tests `hs` first; `[vlb4 RDY-2]` `la_width_refusal`'s ceiling arm prints "more than 65535" at the clamp; `pcrec_count_groups` runs the passes through `pcrec_postresolve` by driving `compile_driver`'s front half (`[vlb4 RDY-7]`: the obstacle is `cx->job`) | the hook's deferral comment ("`pcrec_has_call` IS THE TEST"); `la_widths`' header (rule 0's residual sentence); `la_width_refusal`'s header; `[vlb3 G16]` `pcrec_laport_group`'s "EVERY REFUSAL HERE BUT ONE" comment, and `pcrec_lookaround_fix_widths`' "`pcrec_cwmax` IS THE SAME FUNCTION" comment; src/parse/NOTES.md's lookaround line ("deferral test is `pcrec_has_call`"); internal.h's `u.look.widths` comment (pending "because the body carries an `A_CALL`"), `u.look.at`, `lb_max`, and `pcrec_has_bref`'s "Read by src/opt/select_engine.c" (it gains a second reader); postresolve.c's header (its customer list and "ORDER IS PART OF THE CONTRACT": `[vlb4 RDY-1]` ascending is kept, the in-walk judging is added); `[vlb4 RDY-4]` S172's header (the libpcre2 claim gains the in-walk clause; the anchor stays); the parse hook's settle comment (it judges at the outermost close) and `pcrec_postresolve`'s comment ("a lookbehind is only ever recorded when its body carries an `A_CALL`"); atomic.c's "BOTH ARE ASKED OF THE POST-DISCHARGE TREE" (`pcrec_has_bref` is now also asked at parse); compile.c's `pcrec_count_groups` comment ("Parse-only entry"); the describe path's callers, re-run with the cost measured: `tests/spec_mod0/check02_capture_count.c`, `tests/registry/axes_registry_check.sh` | `[r124]` NOT READY at rev 5.2 (COMPLEXITY-1); READY once the r124 fix-induced critic passes the CLEAN mark's soundness argument, the evaluation order and the cost re-derivation (lb-budget open: only the limits.def row and gate 10's cell kind wait). Was: READY once the diff check passes: RDY-1 is ruled (written order) and specified, RDY-5 and RDY-7 are stated |
| V4 spec | §6.2.8's hunks, `[vlb3]` including cli.md §2.13¶1 and the two stated divergences; `[vlb4 RDY-10, RDY-3]` ¶5a re-worded (the re-entry fact, the lookahead-nested lookbehind), ¶5c's lookahead clause, §9¶2a's refuse-side DEFINE clause | `make test-spec-history`; the spec's anchors | `[r124]` READY once the r124 fix-induced critic passes (listed text fixes applied, additions below). Was: READY once the diff check passes |
| V5 corpus and pins | `tests/lookaround/refused.rxt` ×2 and `gated.rxt` ×1 flipped to match cells (gated.rxt's row is its capability-tier holder: a replacement capability cell, a variable or a consuming callout in a lookbehind, keeps the file's three tiers); their generator `tests/lookaround/gen_corpus.py` (three cells); gate 2's manifest and re-pin | `tests/lookaround/d27/refusals.rxt` ×2 and `d27/gen_refusals.py` (the D27 author's, V7); `vlb_accept.py`'s EXTRA and its "stage-2 backreference rows" comment; `run_lookaround_diff.sh`'s `VLB_ACC_EXPECT` (`[vlb4 RDY-11, DC-4]` `pcre2only=4`, every latent-accept row, and the declared PCRE2-bug line) and its ok text; `tests/recursion/run_lookbehind_call_sweep.py`'s population claim (no callee "holds a backreference (stage 2's one remaining refusal)"), and its population gains rev 5's call-through cells. `[vlb3 G16]` It is OPT-IN: the build lane runs `make test-recursion-lbsweep` by name. Also `tests/reject/run_reject_tests.sh` (the `LBN` sentence, the `(a)(?<=\1)x` row → an accept control, gate 7's new rows, the coverage count line); S1981; the compliance page and annotation store (skill); the start-set manifests, axes allowances and size tripwires a corpus change moves (`make test`); `[vlb4]` the RDY-1/RDY-3 cells (§6.2.5) in gate 3's EXTRA and gate 7 | `[r124]` READY once the r124 fix-induced critic passes (listed text fixes applied, additions below). Was: READY once the diff check passes |
| V6 checks | gate 1's stage-2 section and generator; gate 3's cells, VALID_LB compare and per-class counts; `pcre2_ctypes.py`'s `pattern_info`; gate 8's facts cells; SV1-SV19 (`[vlb4]` SV16 re-aimed, SV17-SV19 new) and the moved rows of §6.2.7, S172 included | tests/lookaround/CLAUDE.md, tests/reject's header comment, `[vlb3 G16]` `docs/testing.md`'s `test-recursion-lbsweep` paragraph (not a gate-3 paragraph: there is none); tests/mech row headers | `[r124]` READY once the r124 fix-induced critic passes (listed text fixes applied, additions below). Was: READY once the diff check passes |
| V7 D27 (stage 0) | the author's cells from `docs/design/vlb_d27_extract.md`, in `tests/lookaround/d27/`. `[vlb3 G20]` The extract is RE-CUT from rev 5.1 (G1's and G4's choices change the promise) and carries §6.2.8's hunk text itself, because the author works at stage 0, before V4's spec lands | the D27 corpora's flips of the two reference rows (their owner's, as §6 stage 1 states) | `[r124 TESTS-4]` READY TO BRIEF after the re-cut below (the DEFINE-not-met sentence and DC-5's cell; the Kelvin-first cell). Was: READY TO BRIEF: `[vlb4 RDY-9]` re-cut again from rev 5.2 |

**`[r124]` Additions to the units** (the review's reader greps at 2930c53ba, K35 gaps that mostly
predate rev 5.2; the build re-greps). **The rule that finds the role sentences `[r124 V12-1]`:**
grep the ROLE, not the symbol: `grep -n "consumer\|parse hook" src/opt/mrl.c src/opt/callgraph.c
src/core/internal.h src/core/compile.c`, read in `u.call`'s and the width pair's blocks. Earlier greps
ran on symbol names and missed sentences that name the lookbehind rule as "the ONE consumer".
- **V1:** changes: the FIFO rows closure (COMPLEXITY-6); the SCC-ordered loop with the
  in-component Gauss-Seidel rounds and the first-unchanged-round exit (COMPLEXITY-2, -7); the
  per-target site list and its publish (COMPLEXITY-2); group-number indexing everywhere, with a
  group → index array for `struct CallGraph`'s own arrays (COMPLEXITY-3 term 3); the edge step on
  the READS column (AGG-3); the field's accessor and named writer/readers (AGG-4 row 6a).
  `[r127 COST-1, COST-2]` The followed column's nontrivial components are SATURATED after Tarjan
  (no in-component loop for that column), with a comment naming the dependency (D1, D2 of
  §6.2.1's argument) and V3's walk as its other reader; the in-component Gauss-Seidel loop stays
  for the opaque columns. `[r127 COST-4(d)]` The group → index array lives in `struct CallGraph`,
  and `pcrec_callgraph_index` reads it. `[r127 COST-5]` The one loop's round-bound comment says per
  column which way a truncation errs. Readers: `[r127 COST-4(d)]` `pcrec_callgraph_index`
  (callgraph.c; its internal.h declaration) and its five callers in src/gen/emit_vm.c (`grep -n
  pcrec_callgraph_index src/gen/emit_vm.c`); `[r127 COST-5]` callgraph.c's `minw` round comment
  ("TERMINATION AND THE ROUND BOUND … an under-run `minw` is an under-estimate (safe)"), whose
  direction is wrong today; callgraph.c's cwmax fixpoint header ("its only transitive consumer was module `lookaround`'s
  width rule"), file header ("a memoised fixpoint over the SCC-condensed graph": true of the
  column loop only) and Warshall comment ("needs no cap"); internal.h's `u.call` comment ("the
  consumer, module `lookaround`'s fixed-width rule", "THE CONSUMER RUNS AT TWO TIMINGS"; its
  "WRITTEN by ... three fixpoints" list loses `cwmin`) and `pcrec_callgraph_build`'s declaration
  ("IT DOES FOUR THINGS ... and runs [M5.0] stage 2's `cwmin` fixpoint beside them") (V12-1);
  compile.c's `[DD-14.LB]` comment at `pcrec_postresolve` ("a lookbehind whose body carries a call
  — `pcrec_cwmax`'s `A_CALL` arm cannot answer at parse time") (V12-1, V3-3); `Ctx.callgraph`'s
  comment and run_recursion_identity.sh's failure message (V12-4); facts.h's [BOUND-ENCODINGS]
  census (V12-7); postresolve.c's `pr_collect` comment (COMPLEXITY-2); K164 cited, not fixed.
- **V2:** changes: the clamped pair in mrl.c and the walk's arithmetic parameter; a
  `sat_arith_check.c` row (V12-3, AGG-2); `pcrec_cwmin` reads the TEXT row (AGG-3). Readers:
  mrl.c's file header ("the CHARACTER pair module `lookaround`'s fixed-width rule consumes", "its
  ONLY consumer was the rule"), `pcrec_cwmax`'s header ("its ONE consumer"), the `A_CALL` arm's
  "`cwmax_known` IS WHAT MAKES READING IT SAFE AT EVERY TIMING. This function is called from
  module `lookaround`'s parse hook" (the hook calls the lookbehind entry after V2), and
  `pcrec_cwmin`'s header ("Its one consumer is the lookbehind width rule", with the paragraph on
  `u.call.cwmin`'s arena zero) (V12-1); three "DEFINE IS the `{0}` node" sentences the mark makes
  false: mod_recursion.c's "SO THIS PORT PRODUCES THE NODE THE `{0}` IDIOM PRODUCES AND NOTHING
  ELSE ... NOT ONE LINE was added to any of them", its "structurally identical trees and the
  corpus can assert that" at the node build (a comparison against `p_rep`'s `{0}`, which rev
  5.2's rxt_compose sentence does not cover), and internal.h's `pcrec_rcport_define` declaration
  ("so no pass below the parser gained a line for it") (V12-2; src/parse/NOTES.md's "artifact
  identical to `(?:BODY){0}`" still holds: the mark is not emitted); src/opt/CLAUDE.md's
  ONE-derivation rule, internal.h's [PATFACTS] 3.6 record and `PCREC_W_UNBOUNDED`'s header
  (V12-3, V12-8). `pcrec_sat_add`/`pcrec_sat_mul` themselves stay unchanged (the new pair wraps
  them).
- **V3:** changes: the CLEAN mark, its array and the explicit path stack in the judging walk
  (COMPLEXITY-1); `[r127 SOUNDNESS-2, SOUNDNESS-3, COST-3]` the mark keyed by NODE (region root
  for a reference or call, the written `A_CAP` for inline descent), the inline-descent clause, and
  the WHOLE walk iterative on arena frames (frame kinds and fields as §6.2.2 states, no cap); a
  comment naming V1's saturation as the walk's dependent (the walk's edge set must stay a
  superset of the followed column's); the describe route's gate hand-off, stop mode and the deletion of
  `pcrec_count_groups`' own `Ctx`/`setjmp` (V3-1, AGG-4 row 20); the limits.def row only if
  lb-budget is answered B. Readers: internal.h's `pcrec_postresolve` declaration ("ORDER IS PART OF
  THE CONTRACT ... ASCENDING PATTERN OFFSET", gains the in-walk clause; "a NO-OP for a call-free
  pattern", false once a call-free reference-bearing lookbehind records) and
  `pcrec_lookaround_fix_widths`' declaration ("K127: `recurses` is the call graph's answer ... true
  refuses as UNBOUNDED": the signature and the sentence change) (V3-3); `pcrec_has_bref`'s
  comment ("Read by src/opt/select_engine.c") is RE-POINTED: its direct reader is
  src/facts/kinds.c (the `PF_KIND_BREF` bit, which select_engine.c reads), and V3 adds
  mod_lookaround.c's deferral predicate as a second; the predicate asks a SUBTREE, so it cannot
  read the sealed root bit instead (one sentence, so the build does not try) (V3-4); the describe
  path's callers: cli/main.c (the one library caller), tests/codegen/run_vm_identity.sh,
  tests/spec_mod0/check12_modifier_semantics.c, check11_modifier_syntax.c,
  tests/cli/run_cli_tests.sh (case10), tests/code/run_code_tests.sh (the describe-mask hand-off),
  tests/callouts/run_callouts_tests.sh, tests/codegen/run_facts_checks.sh,
  tests/altcls/run_altcls_tests.sh (its "--count-groups ... is parse-only and the pass never runs
  there" becomes false: `pcrec_altcls` runs there), tests/subst/d27/cli/cli.sh,
  tests/subst/cli_option_census.py; the sentences that say "parse only": internal.h's `want_caps`
  ("Cleared for pcrec_count_groups and the syntax-query surfaces, which never emit") and
  `user_prefix` ("NULL on a compile that emits nothing (`pcrec_count_groups`)"), parse.c's
  `want_caps` sentence, src/parse/enabled.c's customer list, src/parse/mod_code.c's "the mask
  entries (`--count-groups`, ...) OR in", src/dump/syntax_dump.c's "opens them as
  `--count-groups`", src/parse/mod_uprops.c's "teardown only on the count_groups/syntax_dump
  routes" (V3-2).
- **V5:** `tests/fuzz/fuzz.py`'s stage-2 known class RETIRES in the landing, as its own comment
  says ("THIS CLASS RETIRES when [VLOOKBEHIND] stage 2 lands: delete `_VLB_STAGE2_MSG`,
  `is_known_vlookbehind_stage2_refusal`, its stats key, its printed line and its self-test rows (the
  stage-2 brief is told to)"): five sites. Rule 0's re-worded sentence would never match its
  constant again, and its self-test asserts on the constant itself, a control sharing its source
  with what it controls (TESTS-3). K140's witness list gains `(a+)(?<=\1{0}x)y` at the landing's
  known_issues update (TESTS-1; the manager's record).
- **V6:** gate 10 and its numbered-unit generator in tests/growth; SV20, SV21; SV14 re-aimed;
  `[r127]` SV21 on its new witness `(?<=(x(?<=\2)))(b\1)y` and its gate-7 row pinned @6; SV14's
  in-component plant on the opaque `minw` witness; gate 10(b)'s fifth family (the mid-base
  bidirectional chain);
  S413, S136 and S169 on the re-run list (V3-7).
- **V7 `[r124 TESTS-4]`:** the extract is RE-CUT from rev 5.3 (docs/design/CLAUDE.md: never edited on
  its own). Two of its rules read together predict @15 for DC-5's `(?<=a(?(DEFINE)(?<=b+))c+)x`
  (§2's "A lookbehind met on the way is read at that point ... at the offset of the innermost
  lookbehind being read" and §5 item 5's DEFINE-nested refusal "at the inner lookbehind's offset");
  the promise is @0. The re-cut adds to §2 the sentence "a lookbehind inside a `(?(DEFINE)...)`
  body is not met on the way: `(?<=a(?(DEFINE)(?<=b+))c+)x` is refused @0 (the outer)" with the
  cell, and restores §4's Kelvin-FIRST UTF cell (`Kkx` with U+212A first → [1-3) characters),
  which the extract lost by listing `kKx` twice. The re-cut is stage 0's, before the build; this
  revision does not edit the extract.

**Register rows: the architecture note register row 4 waits for, in the architect skill's
paragraph form `[r124 AGG-1, ruled; AGG-3, AGG-4]`.**

```
STATUS: part of vlookbehind.md rev 5.3 (manager ruling r124 AGG-1: this paragraph IS register row 4's event)
FORM: paragraph   (below the trigger, as ruled: one decision site; mechanisms added: none)
TREE: e5128a7a5   REQUIREMENTS: §6.2 (rulings F1, G11, RDY-1, RDY-3, r124) @e5128a7a5   REGISTER READ: docs/dev/guide/architecture.md register @e5128a7a5
```

Stage 2's one decision site is the lookbehind width rule, `la_widths` and `la_width_refusal` in
src/parse/mod_lookaround.c (`grep -n "^static.*la_widths\|^static.*la_width_refusal"
src/parse/mod_lookaround.c`), class WIDEN: its rows read `lo`/`hi`/`hs` and gain the
duplicate-name, branch-reset and re-entry verdicts, with WHICH lookbehind decided by the judging
walk. The accepted docs/design/checkers/checkers_arch.md ("Placing the lookaround work") places it
OUTSIDE the lookaround product family, and review r124's aggregation lens found no second
mechanism: the table is columns of callgraph's table, and the judging walk REPLACES K127's walker.
Register rows matched (`grep -n "mrl.c\|callgraph.c\|mod_lookaround\|compile_driver\|mod_recursion\|kindrow.def\|struct Ctx\|pcrec_compile_in"
docs/dev/guide/architecture.md`, the register's rows 3, 4, 5, 6a, 11 and 20): **row 4** (measure
library below parse) JOINS, riding in part: V2's fold of `pcrec_cwmax_static` into `cwmax_walk`'s
`any` and V1's one loop function (callgraph.c's three copies of one Kleene loop) are two of its
"2-3 walks" deletions, and the clamp is a guarded wrapper over `pcrec_sat_*`, so the "sat twin"
does not grow; NOT CARRIED: moving the library below parse, `lm_maxw`'s unsaturated multiply,
`pcrec_vm_fmul`, `cc_width` and `vm_general_min_width`, because stage 2 touches none of those sites
and checkers_arch S19's operator arm is the row's other named rider; the landing updates row 4
in the register (the manager's ruling). **Row 5** (kind defaults, per pass) RIDES for the two
switches stage 2 edits: the edge step reads `pcrec_ast_row(a).reads`, and `pcrec_cwmin` reads the
TEXT row as `cwmax_walk` does, before `A_BREF` gets its table arm; its status gains "riding
[VLOOKBEHIND]" for those two passes at landing. **Row 6a** (a field's writer and readers): its
event does not fire, and its rule is applied to the one new field (an accessor; writer and readers
named at the declaration; the parse layer reads no opt layout). **Row 20** (one
Ctx/longjmp/arena wrapper) RIDES: the describe route deletes `pcrec_count_groups`' own copy by
calling `compile_driver`, and a fifth copy is not built. **Row 3** (refusal table) NOT CARRIED:
stage 2 adds three sentences to `la_width_refusal`, an existing one-home refusal function, and
changes no refusal-table shape; the row's event is [FLAG-DEMOTE] or the next force flag (its
WHERE's `compile_driver` line has moved: `grep -n "^static int compile_driver" src/core/compile.c`
gives 2059 at e5128a7a5, run here). **Row 11** (one reference grammar) NOT CARRIED: stage 2
edits mod_recursion.c's DEFINE port (the mark), not reference syntax. **No remodel lands first:**
every touched site is rebuilt inside V1-V3, which land together (Sequencing below), and each
rider above deletes code rather than adding a copy.

- `[r124 AGG-6]` **At landing: a D189 addendum, or a new D-row**, recording the stage-2 accept set,
  the stated divergences (zero-width through a reference; the ceiling under `{0}`; and, if lb-budget
  is answered A, past libpcre2's err-135 budget), the refuse-side PCRE2-bug class (a lookbehind in
  a DEFINE in a lookbehind), the written-order reporting rule and the stage-1 moves (the lexical
  bound, the nested offsets, the ceiling reason past 2^40). D189's revisit trigger IS this build.
  Every item is already ruled except lb-budget; the build lane drafts the text in its report and
  the manager writes it.

- **abi and identity.** No abi event. No artifact that compiles today moves a byte (the
  CONTRACT-3 exception of review r146 was withdrawn by the owner's "zero-count-accept: width"
  REVISION block). New artifacts
  are new output for newly compiling patterns (§14's argument for stage 1). Newly refused
  patterns move no bytes. `[vlb3 G1, G11]` The DEFINE mark and the folded loops are not emitted
  and move no published value (gate 2's DEFINE and call populations check it). Gate 2's re-pin is
  its "moves on purpose" route. The manager confirms at landing, with readers found by grep.
- **Measurement card: none.** Stage 2 adds no find, scan, skip or verify method (memory
  pcrec-new-method-needs-measurement-card); the emission rows are stage 1's. `[vlb3 G14]` The
  describe path's cost is a one-off measurement the build reports, not a card.
- **Sequencing (F14).** V1, V2 and V3 land TOGETHER. The bound is a precondition of the width
  (without it the table cannot be computed on a cycle). Without the duplicate-name and re-entry
  rules, gate 3 goes red. V4 rides the same commit (D80). V5 and V6 ride the same landing (gate 2
  is red by construction until the re-pin). V7 comes FIRST, as stage 0. The one separable piece is
  the `(?|` row (latent). The fixed-group half is separable from stage 1's RANGE half (rev 1's
  claim, which held), not from the refusals.

**Stage 3 (HELD): `reverse-dfa`**, under §5.4's evidence and prerequisites. It brings its own abi
event (new emitted text in artifacts that took `range`), a tuning.md section, a deny decision and
witnesses WD1-WD6.

## 7. Sabotage witnesses (each can fail; floors and domains stated)

Every witness is a lookbehind, so it routes VM in both builds (all lookaround rows are `VM_ONLY`).
No admission floor applies to `range`, the total fallback. Each row names the fact that makes it
fail.

| id | sabotage | witness (libpcre2 10.46 answer) | why it reaches and fails |
|---|---|---|---|
| W1 | candidates shortest first | `(?<=(a\|aa))c` on `aac`: (2,3) g1=(0,2) | Range 1..2 varies (the `range` row). The capture makes the chosen length observable: sabotaged g1=(1,2). A capture-free order sabotage changes no answer and is NOT a witness. |
| W2 | end-check removed | `(?<=a{1,2})x` on `abx`: nomatch | At length 2 the body succeeds ending at 1. Without the check: a false match (2,3). |
| W3 | end-check without backtracking into the body | `(?<=(a\|ab)(b\|))x` on `abbx`: (3,4) g1=(0,2) g2=(2,3) | The first path at length 3 ends at 2; only a later path ends at 3. |
| W3b `[r3 F10]` | the body's trailing greedy quantifier gives nothing back (tail possessified: no frame inside it) | `(?<=a{1,2})a` on `aaa`: [1-2][2-3] | At cursor 1, `a{1,2}` from 0 takes two characters and ends at 2. Only giving one back ends at 1. Sabotaged: [2-3] only. W3's alternation does not reach this site. |
| W4 | negative arm keeps the hard return on a varying branch | `(?<!ab?)x` on `acx`: (2,3) | Length 2's body ends at 1. Sabotaged: returns `PCREC_ERR_INTERNAL`. |
| W5 | non-atomic retry frames cut | `(?<*(a{1,3}))c\1` on `aaaca`: (3,5) g1=(2,3); `(?<*(a\|aaa))c\1` on `aaaca`: (3,5) g1=(2,3) | The follow `\1` fails at length 3; only a retry reaches length 1. The second row has a gap at length 2, which distinguishes "every length" from "next accept" (§5.1c cell 4). |
| W6 `[r3 F8]` `[r-cursor: re-aimed]` | the UTF-8 far retry broken: (a) a far step that returns the sentinel ends the branch; (b) it is taken as "start at `LO_i`" (no retry) | `(?<=(é{0,2}))x` on `éx`, `-e utf8`: [2-3, g1 0-2] | Two bytes but one character precede the cursor, so `K = min(2, 2) = 2` and the far step returns the sentinel; only the retry at `K = 1` reaches 0. (a) nomatch; (b) [2-3, g1 2-2] (§5.1c cell 6). Rev 2's cell (`(?<=(é{1,2}))x` on `éx`) no longer reaches: `LO = 0` makes `K = 0`. UTF-8 only: under bytes the count is exact and the retry dead (S134's status). |
| W7 | clamp relative to `startpos` (S135 carried) | `(?<=a{1,2})b` on `aab` from 2: (2,3) | The body's bytes lie before `startpos`. |
| W8 | cap applied only to varying branches | `(?<=a{300}\|b{1,2})x`: refused (err 200) | Sabotaged compiles a pattern libpcre2 refuses (gate 3). |
| W9 | cap off by one | `(?<=a{1,255})x` compiles, `(?<=a{1,256})x` refused | The boundary cell pair. |
| W9b `[r3 F4]` | ceiling missing or off by one | `(?<=a{65535})x` compiles, `(?<=a{65535}b)x` refused (err 187); `(?<=(?:a{1000}){65})x` compiles, `{66}` refused | The ceiling boundary pairs: fixed, and through a product. |
| W10 | branch order lost (longest over all branches) | `(?<=(a)\|(aa))c` on `aac`: g1=(1,2) | Branch 2 is longer. Sabotaged: sets g2. |
| W11 `[r3 F1]` `[r-cursor: re-aimed]` | (a) exhaustion does not restore the cursor (`L_n_i`'s `VSK_RESTORE` dropped on the exhaustion path); (b) the same restore dropped on `LO_i`'s sentinel path | (a) `(?<=a{1,2}\|b)x` on `bx`: [1-2], and `(?<=a{1,2}\|bc)x` on `bcx`: [2-3]; `(?<=a{2,3}\|b)x` on `bx`: [1-2] stays as the guard's control. (b) `(?<=é{2,3}\|é)x` on `éx`, `-e utf8`: [2-3] | (a) The next branch starts from the nearest candidate, and its guard fails: nomatch (§5.1c cells 1 and 3). (b) Two bytes, one character: the guard passes, `LO`'s back-step returns the sentinel, and without the restore branch 1 back-steps from `(size_t)-1`. UTF-8 only (under bytes the guard is exact). Rev 2's (a) "the frame saves the candidate" is now the DESIGN: the restore at `L_n_i` is what replaces the frame's cursor. |
| W12 `[r6 V1]` `[r-cursor: re-aimed]` | (a) a trailed write per candidate under the O(1) term (rev 2's `D_i` kept, or `LO_i` written at `L_try_i` instead of before it); (b) the term charged one short per `range` branch (today's constant 2) | (a) `(?<=a{1,9})x` on `bbbbbbbbbax`: [10-11]; UTF-8 twin `(?<=a{1,9})x` on `éééééééééax`: [19-20]. (b) `(?<=a{1,2}\|b{1,2})x` on `abx`: [2-3] | At default options, a bounded pattern's trail is `cost.trail + 1`. (a) Nine candidates: 2 + 9 live entries against a capacity of 5 (§5.1c cell 5): `PCREC_ERR_FRAMES`. `[r2-1106 F5]` THE MECHANISM, stated: under the "`LO_i` at `L_try_i`" spelling the write sits inside the cycle, so `goto L_try_i` carries a K134 checkpoint, and `<prefix>_trail_compact` drops later same-slot entries once (depth 4 → 3) and then declines to re-arm (its trigger stops after one round), so the fourth candidate's write hits `RX_R_FRAMES`. Red, but because the trigger stops; a K134 change that re-arms compaction would turn (a) green. The build confirms (a) red, and the row's header names this dependency so a K134 change re-aims it. Rev 2's `bax` cell has two candidates and no longer overflows under a per-candidate write (2 + 2 against 4 + 1). (b) Both branches write `LO`: peak 2 + 2 plus the body's; one short per branch sizes it two short, past the `+ 1`. A single `range` branch one short is MASKED by the `+ 1`, so (b) keeps two `range` branches. The exact body share is INFERRED (the ladder picks the body's rung), so (b)'s margin is confirmed at build. |
| W13 `[r-cursor]` | the one-character step bounded by the subject length instead of the cursor | `é(?<=(a?))` on `C3 A9 A9`, `-e utf8`: [0-2, g1 2-2]; `é(?<=a{0,1})` on the same: [0-2] (libpcre2 under `PCRE2_MATCH_INVALID_UTF`) | A stray continuation byte sits AT the cursor. The unbounded step jumps from 0 past the cursor to 3, never meets `LO = 2`, and runs until a budget gives up (§5.1c cell 7). UTF-8 only: the byte step `pos + 1` reads no bound. `[r2-1106 F1]` The plant is now "the call passes `subject_length` as `$_fwd_step`'s bound instead of `POS`" (one argument in `vm_r_seek`'s `VSK_STEP_CHAR` arm). |
| W14 `[r-cursor]` | the step skips a candidate (two characters, or two bytes under UTF-8 where it should be one character) | `(?<=\Ga{1,2})b` on `aab` from 1: [2-3] (from 0: [2-3]; from 2: nomatch); `-e utf8` `(?<=\Gé{1,2})b` on `ééb` from 2: [4-5]; `-e utf8` `(?i)(?<=(k{1,2})\|(b))x` on `b` U+212A `x`: [4-5, g1 1-4] | `\G` pins the ONE candidate that can succeed to the second one tried, so a skipped candidate is nomatch. The Kelvin cell needs one step over a 3-byte character from `b` to the Kelvin sign. A BYTE step under UTF-8 only adds mid-character candidates, which fail (no body starts inside a character): answer-neutral, so no cell sees it. `[r2-1106 F1]` Rev 3 named the advance-agreement check as its detector; that check never read the lookbehind site. The byte-step arm now has two plants, each with a named detector: (i) the emitter writes `scan_position += 1` (`VSK_ADVANCE 1`) instead of calling `$_fwd_step`, and drops the mask bit: [M5-SEAM]'s per-site count on `residlbrange` and its `-e utf8` twin (`fwd_step:1` → 0, and the declared inline-entry set), S133's shape; (ii) the utf8 backend's `$_fwd_step` body returns `pos + 1`: K49's boundary tie (§5.6) disagrees with `next_pos`, and its utf8 non-vacuity fails. |
| W15 `[r-cursor]` | the back-step's own clamp lost: a far-step sentinel taken as "start at `LO_i`" | `(?<=(a{0,2}))b` on `FF 61 62`: [2-3, g1 1-2]; `(?<=(é{0,2}))b` on `A9 C3 A9 62`: [3-4, g1 1-3] (both under `PCRE2_MATCH_INVALID_UTF`) | An ill-formed run lies within `hi` characters before the cursor. The retry finds the farthest VALID start (§5.1c cell 8). Sabotaged: g1 = (2,2), (3,3). The other naive reading, "start at the subject start", is answer-neutral here (no body consumes an ill-formed byte). It is excluded by work (§5.1a), not by a witness. |
| W16 `[r-cursor]` | the nearest candidate never tried (exhaustion tested after the step, or `LO_i` one character too far) | `(?<=a{1,2})x` on `bax`: [2-3]; non-atomic re-entry into the next branch: `(?<*(a{1,2})\|(aa))\2` on `aaaa`: [2-4, -, 0-2] | Only the nearest candidate (`a` at 1) matches in the first cell. In the second, the follow `\2` fails for both of branch 0's candidates (g2 unset), the exhaustion restores the cursor, and branch 1 sets g2. |
| W-low `[r-cursor]` `[r2-1106 F2, F5]` `[r3-1106 FIXIND-5: the plant is `vm_set_line` rendering an untrailed write for `SLOT_LB_LO*`]` | `LO_i` held in an untrailed LOCAL (a second `VmLocalKind` member beside `VL_LB_COUNT`, written by `VK_LSET` and read by the exhaustion test), the natural mistake, since `K_i` is held that way. (Rev 3 spelled the plant "`LO_i` written by `VK_LSET`", which the vocabulary cannot build: an LSET targets only a `VmLocal`, never a slot.) | ANSWER LEVEL: `(?:(?*.*(?<*a?))b)*$` on `bc`: [2-2] (libpcre2 10.46, byte and UTF, every start; `vlbrev4_evidence/premise.out`). Second detector: a codegen check on `residlbrange` that `LO_i`'s write is an `RX_SET` of an `SLOT_LB_LO<j>` slot | Iteration 1 evaluates the non-atomic lookbehind at cursor 2 (`LO = 2`) and leaves its `L_adv` frame live. Iteration 2's `b` fails, so its lookahead's `.*` backtracks and re-evaluates the lookbehind at cursor 1, writing `LO = 1`. When iteration 2 and then `$` fail, the pop returns to iteration 1's frame at candidate 2. Trailed, `LO` is rewound to 2 and the branch is exhausted. Untrailed, `LO` stays 1: the exhaustion test never fires and the step runs past the cursor and the subject. Rev 3's argument ("a stale bound only comes from a later evaluation on a forward path") was false: a non-atomic lookahead moves the cursor BACKWARD. The review's literal interpreter: 652 of 2,904 such cells move. What a real artifact does on the overrun: each step charges 1 work unit and each retry is one backtrack resumption, and the body's character tests guard `scan_position < subject_length`, so the EXPECTED outcome is a give-up (`PCREC_ERR_STEPS` or `PCREC_ERR_WORK`, whichever budget ends first), never an out-of-bounds read. The build confirms that under `make asan`'s compilee axis, and compiles the witness with a small `--work-budget=N` (limits.md §3.1¶2) so the sabotaged run ends fast. |

**Stage 3's witnesses** (row `reverse-dfa`). Admission floor: each body below varies and its machine
is a few states, far under any cap, so the row reaches in both builds.
- WD1 (exactness conjunct dropped): `(?<=(?>a|ab)b)x` on `abbx` is nomatch (sabotaged: a false
  match), and `(?<!(?>a|ab)b)x` on `abbx` is (3,4) (sabotaged: missed).
- WD2 (one untagged machine for all branches): W10's cell.
- WD3 (nearest accept instead of farthest): W1's cell.
- WD4 (farthest only on the non-atomic form): W5's gap cell.
- WD5 (floor at `search_from`): W7's cell.
- WD6 (context at the floor ignored): `(?<=\ba{1,2})x` on ` aax` is (3,4), and on `baax` is
  nomatch. `[r3 F11, NOTED]`: only the `baax` cell discriminates (the ` aax` cell is green under
  the sabotage). Keep the pair together; never split it.

**Existing rows that move.**
- **S136** (design row S-LA11, "the width rule accepts a branch that is not fixed width") tests a
  premise that stage 1 removes: its `perr` cells become match cells.
  - Its header says it is the ONLY thing in the tree that exercises the negative arm's
    `RX_R_INTERNAL` return, which stage 1 keeps for `one-length` branches (§5.3). It is re-aimed so
    that it still does.
  - **The sabotage is spelled exactly `[r3 F9]`: the STORED one-length pair of one branch becomes
    K+1 at BOTH ends.** This is an edit to `la_widths`' stored pair, not to `pcrec_cwmin` or
    `pcrec_cwmax` alone. An over-reporting `pcrec_cwmax` alone (the "free" direction S136 chose
    today) makes the branch `range` [K, K+1]. It then declines instead of returning INTERNAL, and
    both cells stay green.
  - Positive cell: `(?<=bc|d)x` on `abcx`, libpcre2 (3,4). The sabotaged body starts at `a` and
    fails, so nomatch.
  - Negative cell: `(?<!bc|d)x` on `bcax`, libpcre2 (3,4). The sabotaged body matches `bc` from 0
    and ends at 2, not 3. The end-check fires and the matcher returns `PCREC_ERR_INTERNAL`.
  - A negative cell where the body fails outright, such as `abcx`, would not reach the end-check.
    It declines before it: a false match, not the hard return.
  - **Which branch `[r6 V8]`: every branch, or branch 0, never only the last.** Sabotaging only `d`
    (the last branch) leaves both cells green: the positive cell still matches through `bc`, and in
    the negative cell `d` from 1 reads `c` and `bc` from 1 reads `ca`, so both decline. The natural
    edit, `la_widths`' loop (today's S136 anchor), hits every branch, which works.
- **W1** then catches the variable-branch half (`hi` reported as `lo`).
- **S135** carries unchanged; W7 is its variable twin. Under (B) its anchor (`if (k > 0)`) sits in
  rewritten code and is re-anchored.
- **S133 and S134** `[r6 V8]` anchor the one literal-`k` back-step
  (`pcrec_vm_b_seek(v->sb, VSK_BACKSTEP, NULL, k)`) and its sentinel branch, each with
  `SAB_COUNT=1`. Their detector is `tests/codegen/run_codegen_tests.sh`'s fixture-declared per-site
  count, and every `residlb*` fixture is fixed-width.
  - `[r-cursor]` Under (A), the `range` row adds TWO back-step sites (the `lo_i` step, a literal
    count, and the far step, a local count) and two sentinel sites, which no anchor names.
    Inlining either step (`scan_position - lo_i`, `- K_i`) changes no byte-mode answer, and
    dropping the far sentinel is caught only by W6, a UTF-8 cell. So each row gains a `range` twin
    per site (`SAB_COUNT` on each site's own anchor). `[r2-1106 F5]` Exactly: the `lo_i` step shares
    S133's one builder line (§5.6), so S133 itself now covers it and keeps `SAB_COUNT=1`; the twin
    S133 owes is the FAR step's, anchored on the new builder's one call
    (`pcrec_vm_b_seek_local(v->sb, VSK_BACKSTEP, ...)`). S134's sentinel branch is anchored the
    same way: today's `== $_BACK_STEP_NONE` test carries both rows' `lo_i` sentinel, and its twin is
    the far step's `!=` test. A fall-through spelling of "drop the far sentinel" underflows `K` and
    breaks every `range` cell, so the twin's plant is the `goto L_try_i` spelling, which only W6
    sees (review r2 `sound.md`).
  - Codegen gains a `range` fixture: `residlbrange (?<=a{1,2}|bc)x --features lookaround`, with
    `back_step:3` (the `range` branch's two sites and the `one-length` branch's one; libpcre2
    ACCEPT, lb 2) and `[r2-1106 F1]` `fwd_step:1`. That makes §5.1's per-site counts checked
    statements. `[r-cursor]` A UTF-8 twin (`-e utf8`) carries the same counts. `[r2-1106 F1]` Rev 3
    said the twin "gives the advance-agreement check the bounded step to read, and it is W14's
    byte-step detector": false, since that check compiles only `a*`. W14's detectors are now the
    `fwd_step` count here and K49's boundary tie (§5.6, W14 row). W-low's codegen check (`LO_i`
    written by an `RX_SET` of a `SLOT_LB_LO<j>` slot) reads the same fixture.
  - `[r2-1106 F1]` **Two new rows for the entry** (ids from the build lane's range): (i)
    "`$_fwd_step` inlined": the `VSK_STEP_CHAR` arm renders `scan_position += 1;` and the mask
    bit is dropped (S133's shape; detector: [M5-SEAM]'s `fwd_step` count and declared inline set on
    `residlbrange`, both encodings; answers green); (ii) "utf8 step by one byte": the utf8 row's
    body returns `pos + 1` (detector: K49's boundary tie and its utf8 non-vacuity; DD12a(i) stays
    green, since the region is excised either way).
  - `[r2-1106 F5]` **S123** (`vm_look`'s `VSK_RESTORE`, `SAB_COUNT=1`) is not moved: the `range` row's
    two restores are spelled through their own slot variables (§5.6), so its anchor matches once.
    The build's field validation confirms the count.
  - Under (B), both anchors sit in rewritten code and are re-cut.
- **S-U4** `[r6 V8]` (`pcrec_cwmax(A_CLASS)` × 4) loses its STATED detector. Its
  `SAB_DOC_FIGURE` predicts that every class-bearing lookbehind refuses. After stage 1, a
  class-bearing lookbehind of two characters or more becomes `range` with today's answers: the
  extra candidates fail the end-check and the true one answers.
  - `[r2-1106 F5]` Rev 3 re-aimed it on `(?<=a)x`, which cannot carry it: a ONE-character body is a
    T3 context node, built before any width rule (src/parse/mod_lookaround.c, "T3 FIRST ... No
    width rule is asked of it"), and its `--emit-ir` has no lookbehind label at all (measured,
    `vlbrev4_evidence/premise.out`). Re-aimed on `(?<=ab)x`: its label reads "lookbehind branch 1
    of 1, fixed width 2" today, and under S-U4 (×4) the judgment becomes "width 2..8".
  - It is re-aimed at gate 3's classification control on that cell. Its figure is updated, and so
    is its own `SAB_DESC`/header text ("`(?<=a)x` included"), which is already stale today for the
    same T3 reason.
  - The verifier notes that it likely still goes red on the cap and ceiling boundary cells, where ×4
    crosses 255 or 65535. So the figure is wrong rather than the detection gone. The row is run at
    build to confirm.
- **W12** is new (the trail term). Its sabotage edits `vm_cost_look`, a site no existing row
  reaches. `[r-cursor]` W13-W16 are new with the cursor shape. W13 and W15 are UTF-8 cells over
  ill-formed subjects, and their oracle mode is `PCRE2_MATCH_INVALID_UTF`, so the harness that runs
  them needs that option. W14 and W16 have byte and UTF-8 cells. Every row of W1-W16 was measured
  against libpcre2 10.46 (`vlbrev3_evidence/cells_*.out`; rev 0-2's cells as cited before).
- Ids are the build lane's, from the range its brief names.

## 8. The population

vlbinv §4, unchanged in its counts:
- The 37 corpus rows are pcrec's OWN refusal pins: 27 distinct patterns, 36 real, and 1 false
  positive (`(?<=${v})x`, pcrec's own variable syntax).
- Widths: one row is the `1..255` cap pin, four rows have a 0 minimum, and the rest are ≤ 3
  `[r3 F14]`.
- Outside demand: ONE bench pattern (`negation-scope-lookbehind-var`, widths 4..51).
- The case is completeness against PCRE2 (the scoreboard's rank 1 gap), not measured demand.

Stage 1 covers 32 rows (24 distinct) and the bench pattern. Stage 2 brings 36. Stage 2 also closes
the FIXED-width backreference lookbehinds, a population the corpus count does not separate
(§6 stage 2).

`[vlb2 F15]` **Recount at rev 5 (main `eb83f0902`), reproducible by grep.** "Stage 2 brings 36" is
CUMULATIVE: stage 1's 32 rows plus vlbinv's 4 backreference rows (2 distinct, its population
rows 24-25) make 36 of the 36 real rows. The source of "23 of the 29 shapes" (§6, rev 1-4) is
vlbinv's `ruling.md`: pcrec refused 29 reference shapes and libpcre2 accepted 23. The tree holds
5 reference-lookbehind `perr` rows today, 2 distinct (`(a)(?<=\1)x`, `(a|bc)(?<=\1)x`):
`tests/lookaround/refused.rxt` ×2, `gated.rxt` ×1 (it predates vlbinv's count) and
`d27/refusals.rxt` ×2. The command is `grep -n -F '(?<=\1' tests/lookaround/{refused,gated}.rxt
tests/lookaround/d27/refusals.rxt`. Gate 2's manifest is those 5 rows (§6.2.6). §6.2.5's table
has 47 rows, which replace rev 1-4's 25 cells. All 25 old cells were re-run and hold.

## 9. A D27 spec-first author: recommended

- **Why.** The level-2 order (longest first) runs against the emitter's usual preference-first
  direction. It is the rule that tests derived from code inherit wrong (`lookaround_design.md` §2.5
  reason 1: the [M4.6d] counter-rung defect a blinded author found).
- **Where.** `tests/lookaround/d27/` exists to extend.
- **What the author gets.** The revised §7.4 text and a `vlb_d27_extract.md`, re-cut from this note
  and never edited independently (docs/design/CLAUDE.md rule). The author does not get this note's
  §5.
- **What the extract must carry `[r3 review recommendation]`:**
  - stage 2's refusal list (duplicate names, `(?|`, unbounded or recursive groups,
    self-reference);
  - D142's UTF startpos class (§6 gate 1);
  - `[r6 V6, V10]` the zero-width-repeat accept-set divergence (§0 G1), and the reversal of
    [DD-14.LB]'s ruled refusal, which the re-cut `la_`/`sr_` extracts carry too (§6 stage 1).

  Without them, the author writes red cells for ruled divergences.
- **`[vlb2 F13]` Stage 2: the author is CHARTERED (manager ruling 2026-11-10).** The extract is
  `docs/design/vlb_d27_extract.md` (written at rev 5, the promise only). It is re-cut from §6.2.2,
  §6.2.5 and §6.2.8 and never edited on its own. Beyond the list above, it carries the classes this
  review found:
  - F1: chained references, mutual reference cycles, a cycle through a call, a cycle not reached,
    and the lexical bound under `{0}` (the stage-1 sibling `(?<=(?:a+){0}x)y` included);
  - F2: references reached through a call, accepted and refused;
  - F5: recursive groups, and re-entry through a reference (call-free);
  - F6: a self-reference ON the width path versus one under a lookahead;
  - the three new sentences' classes and the moved diagnostic timing.

  The author's cells are V7 (§6.2.9), written BEFORE the build. The same revision re-cut the
  backreference lines of `la_d27_extract.md` and its source, `lookaround_design.md` (§2.5's
  banner and bullet, §7.1's G3 row, §10.1's refusal row).
- **`[vlb3 G20]` Re-cut at rev 5.1, and briefed only after G1's and G4's choices** (they change the
  promise). The extract now carries §6.2.8's hunk text itself, since the author works at stage 0,
  before V4's spec lands, and the spec at that point still says a reference in a lookbehind is
  refused. It promises LB as libpcre2's `max_lookbehind` (match_api.md §9.4¶2), observable through
  `_valid_upto` under `-futf-check`, not the internal `<PREFIX>_VALID_LB` stamp (§6.3.1¶10). Its
  classes gain the DEFINE skip against `{0}` (G1), the ceiling-under-`{0}` divergence (G4), the
  re-entry sentence (G9), the nested-lookbehind offsets (G7) and the cells rev 5's cut dropped.
  Both accept-set classes review r5 vlb3 found (DEFINE, the ceiling under `{0}`) are ones neither
  the table nor the extract had listed, which is the D27 argument again.
- **`[vlb4 RDY-9]` Re-cut at rev 5.2.** The rev 5.1 cut carried three false promises: the nested
  offset rule as "the inner one's offset", the "never unbounded for a finite length" fact (false
  past 2^40 at stage 1), and no lookahead-nested lookbehind. The re-cut states the written-order
  rule, puts nested cells with TWO faults under §6's known-issue rule (one fault per cell
  otherwise), carries ¶5a's re-worded text and RDY-3's cells, and lists the PCRE2 DEFINE case as
  a divergence.

## 10. Spec impact (D80; hunks the build owes) `[r3 F6: completed]`

`[vlb2 F4]` **Stage 2's bullets below are SUPERSEDED by §6.2.8.** They were written against rev
3's spec text. §6.2.8 re-cuts them from HEAD's text (stage 1 landed, plus review r4 F1's shape-5
verdict). Two of them target clauses that do not exist at HEAD: §9¶2's "or containing a
backreference", and a §7.3¶5 home for the duplicate-name sentence. The stage-1 bullets stand as
built.

- **`pattern_language.md` §7.4¶5.** The rule becomes: "each alternative may match a bounded number
  of characters, at most 65535; at most 255 once any alternative's length varies". Three sentences
  move with it:
  - the shape-5 refusal examples `(?<=(a|bc))x` and `(?<=(?:a|bc))x` become match examples;
  - `(?<=a+)x` stays as the unbounded refusal (shape 7);
  - the backreference sentence (`(a)(?<=\1)`) changes at stage 2.

  The preference order (written order, then longest first, the body backtracking until it ends at
  the position) and the non-atomic retry each get a paragraph with an example.

  **The stated divergence `[r6 V6, RULED]`** gets a sentence in the same paragraph: "An alternative
  containing an unbounded repeat of something that matches no characters, such as `(?:)*` or
  `(?:\b)*`, counts as zero characters, so `(?<=(?:)*a)x` is accepted. PCRE2 refuses such a
  lookbehind (its error 125); accepting it is a deliberate divergence." This is D26's addendum:
  accepting more than PCRE2 is not a defect.
- **`pattern_language.md` §9¶2.** Stage 1 deletes the clause "a lookbehind alternative of varying
  length ... including `(?<=(?:a|bc))x`". Stage 2 deletes the clause "or containing a backreference
  (§7.4)". Both clauses are refusals of accepted syntax that the stages retire.
- **`pattern_language.md` §7.11¶3.** The parenthetical "a `consume` site there is refused first, as
  a lookbehind whose length is not fixed" is re-read against the width the analysis gives a consume
  site. If that width is unbounded, the parenthetical says "... whose length is unbounded". If it is
  bounded, the site now passes the width rule and reaches the callout-in-lookbehind refusal itself,
  and the parenthetical is deleted. Either way the refusal stands. Only the reason it names moves.
- **`pattern_language.md` §7.3¶5 and §7.3¶6** (stage 2).
  - §7.3¶6 ("A backreference inside a lookbehind is refused") becomes the stage-2 rule with its
    refusals.
  - §7.3¶5 (duplicate names) gains: "inside a lookbehind, a by-name reference to a duplicated name
    is refused".
- **`pattern_language.md` §2.4's refusal-shape table.** Shape 5's "variable-length lookbehind"
  example is removed. The unbounded, cap, ceiling and lookbehind re-entry refusals are shape 7 (PCRE2
  refuses them too), with the sentences of §5.2. None names a raise flag. Shape 7's "means" cell
  widens to "not well-formed, or over a PCRE2 length limit; PCRE2 refuses it too" `[r6 V12]`.
  §2.4¶2's courtesy (follow PCRE2's wording where pcrec has some) is available for the three
  sentences. That is D26 tier 3, so it is optional.
- **`limits.md` §3.** A new subsection, §3.11 "Lookbehind length", holds the two rows (§5.2a)
  `[r6 V9]`:
  - `LA_LOOKBEHIND_BRANCH_MAX` = 65,535 and `LA_LOOKBEHIND_VAR_MAX` = 255, spelled comma-grouped as
    `limits_check.sh` finds them;
  - unit `chars`: characters under UTF, bytes in byte mode;
  - kind `compile budget`, override none (the `PCREC_MAX_GROUP_DEPTH` precedent): crossing either
    refuses the pattern;
  - the cap's setting is [IFACE-PUSH]'s (a dated CANDIDATE line in
    `docs/design/plan_row_bodies/IFACE-PUSH.md`).

  `--list-limits`/`pcrec_limits_tsv` gain the two rows. The table's kind vocabulary is unchanged,
  so the dump's header is unchanged.
- **`match_api.md` §4¶6** (`PCREC_ERR_INTERNAL`) `[r6 V11]`.
  - It has two producers: the end-check of a `one-length` branch on the negative arm, and D72's
    subroutine region-exit guard. This repairs the pre-existing "its one producer" drift rather
    than carrying it forward.
  - The stale `pcrec_maxw` becomes the stored width pair (`pcrec_cwmin`/`pcrec_cwmax`).
  - "Redundant for the width class the module ships" becomes "redundant for one-length branches; a
    varying branch's end-check declines instead".
  - The code comments that read it move in the same change (§5.3): `src/enc/enc_utf8.c`'s back-step
    header, `vm_look_behind`'s note 3, and the `emit_vm.c` comment naming the end-check as INTERNAL's
    "one producer today".
- **`match_api.md` §9.4¶2.** LB is the widest branch's maximum. The wording already covers the
  variable case; re-read it.
- **`match_api.md` §9.4¶8** (D142's clip divergence). Re-read: its class grows with varying bodies,
  and its "three patterns in the pinned set" count is a reader (gate 1).
- **Readers of the refusal TEXT** that move in the same change, found by grep at build time:
  - exact text: `tests/recursion/run_lookbehind_call_sweep.py` (a classifier whose population flips
    when bounded-call cells start compiling) and `tests/recursion/inlookaround.rxt`;
  - mentions without the exact text: `tests/lookaround/lookbehind_group_alt.{rxt,gen.py}` and
    `tests/recursion/gen_corpus.py` (a `kind='capability'` cell);
  - also `tests/reject/run_reject_tests.sh` and `tests/mech/sabotages/S172_postresolve_walk_order.sh`
    (the ruling lens's grep);
  - the D27 material `[r6 V10]`: the two extracts (`la_d27_extract.md`, `sr_d27_extract.md`
    §3.4(d)) are re-cut from their sources, and the D27-owned corpora (`tests/lookaround/d27/`,
    `tests/recursion/d27/`) are flipped by their owner (§6 stage 1).
- **No `ir_listing.md` hunk** `[r6 V4]` `[r-cursor: same conclusion, new reason]`. `LO_i` joins the
  `low` family (RULED, ruling 8; its own sub-block, §5.1b `[r2-1106 F4]`), which the `slots` section lists, so the listing gains rows in
  new artifacts. The family NAME stays `low`, so §3.2¶2's vocabulary is not extended, and `holds`
  is "the role text" class of cell, not specified per family. Under the counter-family alternative
  there would be no listing row at all, as rev 2 said.
- **`limits.md` §3.1 `[r-cursor]`.** §3.1 states per-construct work charges (§3.1¶4's literal runs).
  The lookbehind's charge becomes caller-visible in the give-up point, so the build adds one
  sentence: "a lookbehind alternative is charged each back-step's character count and, when its
  length varies, one unit per further candidate start". Rev 2 changed the charge too and owed the
  same sentence.
- **Not spec: enc.h's `advance` contract** `[r-cursor]` widens `@N` to "the bound the step never
  passes" (§5.6). enc.h is internal, so this is a comment change in the same commit.
  `[r2-1106 F1]` WITHDRAWN: `advance` gains no caller, so its contract does not change.
- **`match_api.md` §3¶2** `[r2-1106 F1]`. The paragraph names the `static inline` encoding-residual
  helpers an artifact may carry. It gains `<prefix>_fwd_step` ("a lookbehind-bearing artifact
  whose lookbehind has an alternative of varying length"), beside `<prefix>_back_step`, under the
  same terms: defined ahead of the engine body, declared nowhere, not exported, not a caller entry.
  Every artifact that carries it is new output for a newly compiling pattern, so this moves no
  existing artifact and is no abi event (§14).
- **The decision entry the build owes** `[r6 V10]` (the next D-number at landing; text to adapt):
  "[VLOOKBEHIND] stage 1 SUPERSEDES the [DD-14.LB] amendment's ruled refusal (2026-08-24,
  `sr_d27_extract.md` §3.4(d)). That ruling refused a call that is a lookbehind's one top-level
  branch to a callee of different fixed widths, which PCRE2 accepts. It was a consequence of the
  missing candidate loop. With the loop, `^(?(DEFINE)(?<g>a|ab))ab(?<=(?&g))$` compiles and answers
  as libpcre2 10.46 does (ACCEPT, lb 2). The extracts are re-cut and the D27 cells flipped in the
  same landing. The same entry records the zero-width-repeat accept-set divergence (V6, D26
  addendum) and the loop's cursor-rung shape (rev 3: one trailed bound per alternative, the trail
  term `2 + range alternatives`)." The manager acknowledges the supersession when ruling.
- **Stage 3 only:** a `tuning.md` §2 section for the row and its stamp, and the abi event.
- **`docs/pcre2_compliance.md`**, via the compliance-refresh skill after landing (not spec). It
  records that pcrec answers at libpcre2's DEFAULT `max_varlookbehind` only.

## 11. The standing questions

1. **Measurement regime.**
   - Stage 1: RELEVANT ONLY AS A BOUND, not a decision input. No number selects anything: the
     emission row is selected by a width fact, not a measurement. G4 is a count of body runs and
     work units in the emitted text.
   - §5.5's give-up arithmetic is a worst case per evaluation, at the default budgets. Gate 4
     measures the leading-lookbehind subject size on the dev box (7700X, gcc 15.2, glibc), and a
     different box moves only time, not the count.
   - Stage 3: RELEVANT. The row's evidence is the per-position cost of a lookbehind evaluation, hit
     vs miss, throughput over a subject, on the dev box, through both VM entries (the tiered default
     entry and `_search_in`; the architecture rule for VM capacity changes).
   - Two regimes would flip the row: candidates that fail at the first byte (the bench pattern)
     versus candidates that do not. That is why both are required.
2. **Independent control.** RELEVANT.
   - Answers are checked against libpcre2 10.46, a separate implementation sharing no source with
     pcrec.
   - The new classification control (gate 3) checks pcrec's one-length judgment against libpcre2's
     accept at `max_varlookbehind = 0`. It is independent of `pcrec_cwmin`/`pcrec_cwmax`, which is
     what makes §5.2's exactness checkable.
   - Who counts: the cell generator is written from the spec and §2's cells. It counts its own
     population and its D142 expected-divergent subset (K35), each against a pinned floor.
   - Witness reach: each witness in §7 states why it reaches its site in both builds (all VM, no
     admission floor on `range`). W6, W3b, W11 and S136's spelling were re-derived in rev 1 so that
     each can fail. The stage-3 witnesses state the row's admission they clear, and WD6 names its
     one discriminating cell.
   - The rev 1 sketch was hand-executed literally (§5.1c), per the review's lesson 1: a simulation
     of the rule's intent does not validate the sketch.
   - `[r6 V1]` review r6's lesson: a model that omits a resource bound validates answers, not the
     build. The trail term is derived from the passes that SIZE the storage (`vm_cost_look`,
     `vm_plan_capacities`), not only from the slot's readers (§5.5). W12 is its witness, and it
     fails on today's constant.
   - `[r-cursor]` The cursor shape's totality has two controls, neither derived from rev 3's
     sketch:
     - libpcre2 10.46, over vlbpieces' two sweeps re-run through a literal `cursor` evaluator
       (`vlbrev3_evidence/sweep_cursor.py`: 54,579 cells, 0 differences), plus 52 hand-picked
       cells (`cells_*.out`);
     - rev 2's counter loop as the reference candidate sequence (`candidates.py`: 8,583,480 UTF-8
       cells, exhaustive over its alphabet, with literal ports of the emitted `back_step` and
       `advance` text). Rev 2's sketch was hand-executed and libpcre2-checked in rev 2. The control
       can fail: three one-line variants differ on 288,168, 3,398,699 and 591,194 cells. Its
       population is the generator's own count, printed in its output.
   - `[r2-1106 F1]` **The encoding checks' own controls.** DD12a(i)'s region (1) and K49's boundary
     sites now come from the SEAM (§5.6), which is what declares what is encoding-owned. That is
     not a shared source with what DD12a(i) controls: the subject is the SHARED emitter text, which
     the seam does not write, and anything outside the seam's declared symbols that differs by
     encoding is still red. The derivation can fail in both directions, and each has a plant: a
     symbol dropped from the seam's list turns DD12a(i) red, and an entry with no witness fails the
     derived floor (K35). K49 ties each boundary member to `next_pos` through a compiler, as it
     ties `advance` today, and counts its members.
   - `[r2-1106 F2]` W-low is now an ANSWER witness, found by literal execution (review r2): a
     model that has no trail could never have moved under a trail sabotage, which is why rev 3
     found "no cell".
3. **What moves when data is regenerated.** MOSTLY NOT RELEVANT: stage 1 adds no table, calibration
   or generated file.
   - The new data are the two `limits.def` rows (§5.2a). `--list-limits` and `pcrec_limits_tsv`
     gain two lines, so their readers move in the same change: `limits_check.sh`'s name manifest
     and its count 78 → 80, plus any other pin found by grep at build time.
   - The refusal text's readers (§10) are text readers, not data, and also move in the same change.
   - Owner question 1 was answered (A) (2026-11-06), so no existing lookbehind artifact moves.
   - Stage 3's reverse machines are generated per artifact from the pattern, so a rebuilt machine
     moves only that artifact's bytes.

**Stage 2 (rev 5) `[vlb2]`.**
1. **Measurement regime: NOT RELEVANT.** No number selects anything. The column is a width fact,
   the emission rows are stage 1's, and no find, scan, skip or verify method is added (§6.2.9: no
   measurement card). The column's cost is a compile-time bound (O(n²·size), only for patterns
   with a deferred lookbehind), not a measurement.
2. **Independent control: RELEVANT.**
   - Which patterns compile, and with what `lb`, is checked against libpcre2 10.46 (gate 3, the
     VALID_LB compare, F10), which does not share the column's source.
   - Which REASON a refusal gives is checked by the reject table's per-class rows (gate 7). Those
     sentences are pcrec's, so their control is the class each row DECLARES (written from §6.2.2)
     against the sentence the compiler prints. The pairing of rows to classes is checked by
     sabotage (SV5-SV7, SV9), each of which turns a different class red.
   - The scoping is checked against today's facts output (gate 8; SV4). The control is pcrec at
     HEAD, a pinned value that predates the column, so the two share no source.
   - Who counts: gate 1's generator counts per axis value and per declared refusal class (K35).
     Gate 2's manifest is counted by the build (§8's grep, 5 rows).
   - Witness reach: SV1-SV11 each name the cell that turns red and the gate that sees it. SV2 is
     visible ONLY to the VALID_LB compare, and that is the reason the compare exists. SV7 states
     its discriminating pair.
   - The D27 author (§9) tests the promise from `vlb_d27_extract.md`, not from this note.
3. **What moves when data is regenerated: NOT RELEVANT.** Stage 2 adds no table, calibration or
   generated file. The column is computed per pattern at compile time. Text readers (the rule-0
   sentence, the new sentences, the spec) move in the landing commit (§6.2.9).

`[vlb3]` Rev 5.1 keeps all three answers. The table is still computed per pattern (G11 changes
where it lives, not what it is). The independent control gains three things. The emptiness drill
(§6.2.2) is checked against the design's own cells, not against the code. The new sabotage rows
(SV12-SV16) each name their cell and gate. And SV2's detector is restated: the VALID_LB compare is
the only red BELOW the cap, and `VLB_ACC_EXPECT` goes red too through EXTRA's cap cells (G12).

`[vlb4]` Rev 5.2 keeps all three answers. The judging walk is computed per pattern at compile time
and reads the table; it introduces no data. Its order is checked against libpcre2's offsets (gate
7's cells, both directions), which are measured from the oracle, not derived from the walk. The
pcre2-reader note explains the order but is not the control. Each direction has its own plant
(SV16, SV18, SV19), and SV17 brackets the lookahead rule against S1455.

## 12. The question for a pcre2-reader (D181)

Kept from vlbinv §7. One question: "In PCRE2 10.46, when a lookbehind has at least one variable-length
branch, which branches does `max_varlookbehind` limit, and how does the matcher run a variable-length
branch: does it try each step-back length from longest to shortest, re-running the branch forward
each time and backtracking inside it until it ends at the assertion point?"

Its answer confirms the cap rule that §5.2 copies and the cost model that §5.5 assumes. Every
observable behaviour is already measured, including the 65535 ceiling (rev 1). No second question is
needed: D's vetting rests on measured cells (§2), not on PCRE2's internals.

## 13. Questions for Frank (plain words; leanings are not rulings)

1. **ANSWERED (A), 2026-11-06 `[r-cursor]`. Kept as asked, for the record.** The (A)/(B) costs
   below are rev 2's. Under rev 3 the range loop carries a position slot, not a counter slot, and
   a trail checkpoint only where its body writes the trail (§5.1b). (B)'s per-branch extras change
   accordingly; nothing about (A) does.

   RE-ASKED `[r3 F12]`: should today's fixed-width lookbehinds keep their exact code?

   **What changed since you were asked.** The earlier answer assumed the new loop turns into today's
   code by itself when a branch has only one possible length. The review showed it does not. The
   compiler has to CHOOSE the old code when it sees "this branch has one length". So it comes down
   to two honest choices.

   **(A) Keep today's code, and write the choice down as a two-line table.**
   - The table: "one length → today's code; a range of lengths → the loop" (§5.1b).
   - Cost: one declared choice in the lookbehind emitter, read off a fact the compiler already
     stores, with both lines tested by the same witnesses and the libpcre2 comparison.
   - Nothing that compiles today changes, and no abi event is owed.
   - The "one mechanism" goal holds for the mechanism (one candidate loop), not for the text.
   - `[r6]` The table now lists, for each line, every place the compiler reads it: the counter
     slot, the frames, the trail size, the labels and the comments. So the two lines cannot drift
     apart unnoticed. New patterns that use the loop also carry a trail checkpoint and about 38
     lines of trail-compaction helpers, which today's code already has for other loops.

   **(B) Use the loop for every branch, fixed ones too, and take an abi event.**
   - Every artifact with a lookbehind changes: about 826 lookbehind lines in 40 `.rxt` files feed
     the identity gate, and all are re-pinned.
   - Each changed artifact gains one counter slot per lookbehind branch, which renumbers the slots
     after them.
   - The last branch keeps one more frame per evaluation, which shifts frame and step counts by one.
   - Each fixed branch emits about 4-5 more C lines, plus a trail checkpoint `[r6 V1]`.
   - Every lookbehind artifact gains K134's trail-compaction helpers (about 38 lines), and its trail
     grows by at least one entry per branch.
   - Sabotage rows S133, S134 and S135 are re-anchored, because the code they point at is rewritten.
   - The negative-lookbehind hard error stays tied to "one length". Retiring that too would remove
     one of `PCREC_ERR_INTERNAL`'s two producers, and S136, which is a further contract change.
   - Speed: unmeasured, expected negligible.
   - Benefit `[r6 V2]`: one loop for every branch, plus a one-column choice for the negative
     end-check (hard error at one length, decline otherwise). Rev 1 said "no table", which was
     wrong unless the hard error is retired too.

   **Leaning: (A).** Stability outranks textual unity in the goals. The choice is declared, keyed on
   an existing fact and answer-free. Under your open "VM base" frame it is exactly an admission row:
   the plain loop is the reference, and the one-length code is a cheaper section substituted where
   sound.
2. **ANSWERED: stage 1, 2026-11-06 `[r-cursor]`.** The 65535 ceiling. It refuses two patterns pcrec compiles today, which nobody uses: fixed
   lookbehinds longer than 65535 characters. Does it ride stage 1, or get its own small row?
   Leaning: stage 1, since nothing in the population comes near it. `[r6 V15]` The goal "pcrec
   accepts nothing PCRE2 refuses" is only true at stage 1 if the ceiling rides stage 1. With its
   own row, that goal is stated false until the row lands.
3. **Answered (review r3; recorded, not re-asked).**
   - The 255 limit is a policy for matching PCRE2's default: correctness needs none. 255 stays the
     default, and a setting waits for [IFACE-PUSH].
   - Backreferences inside a lookbehind follow the acceptance table of §6 stage 2: back, inside and
     forward are accepted; duplicate names, any `(?|`, unbounded or recursive groups and
     self-reference are refused.
     `[vlb2]` Refined by the 2026-11-10 rulings, with nothing re-asked: §6.2.5's table is the
     acceptance table. References through a call are accepted (F2 (a)). "Self-reference" means on
     the width path (F6). `(?|` covers only references inside the lookbehind (F7). Unbounded,
     recursive, self and cyclic groups are one rule (F1). Re-entry through a reference is refused.
     The width is lookbehind-scoped (F3). A D27 author is chartered (F13).
   - The loop ships first. The reverse-DFA row stays HELD, with its home in the stream roadmap's
     A-REV area, and lookbehind is its first client.
   - Unbounded lookbehind, with the automaton filter that makes it cheap, is filed HELD as
     [LB-EXIST].
4. **Answered (review r6, manager rulings; recorded, not re-asked).**
   - The loop's counter uses the existing counter slots. No new kind of slot is added.
     `[r-cursor]` SUPERSEDED: there is no counter. The loop's one slot is a position (Q6 below).
   - pcrec keeps accepting a lookbehind with an unbounded repeat of something that matches nothing,
     like `(?<=(?:)*a)x`, which PCRE2 refuses. The spec says so as a deliberate difference.
   - Stage 1 deliberately undoes the 2026-08-24 ruling that refused a call to a group like `(a|ab)`
     inside a lookbehind. That refusal existed only because the loop did not. The decision entry
     at the build says so.

5. **ANSWERED `[r2-1106 F7]` (manager, ruling 7, 2026-11-06): no.** New members of `VmSeek` and
   `VmLocalKind` are row additions and do not wait for [VMREC]; [VMREC] must list them, in
   `docs/design/plan_row_bodies/VMREC.md` (§5.6). Kept as asked:
   **NEW `[r-cursor]`, the manager's call: does the "wait for the remodel" rule cover a new member
   of an existing statement family?** The loop needs no new kind of VM statement. It needs a new
   member in two closed lists that existing kinds carry: one more kind of cursor move (step one
   character, never past the cursor) and one more kind of matcher-local variable (the far count),
   plus one optional operand on the existing back-step (§5.6). The review r5 rule held back a new
   KIND until the remodel's analysis stage. Leaning: it does not cover members, because each is a
   one-row addition to the effects table that stage will read.
6. **ANSWERED `[r2-1106 F7]` (manager, ruling 8, 2026-11-06): the span-loop low-water family**, its
   legend and listing text owed by the build (delivered arithmetically, §5.1b). Kept as asked:
   **NEW `[r-cursor]`, the manager's call (answer-free): which slot family holds the loop's one
   position?** Every choice gives the same answers and the same cost. Leaning: the span-loop
   low-water family, because its stated contract (a position the frame cannot carry, written once
   per entry, trailed) is exactly this slot's. It costs per-slot legend and listing text, so a
   lookbehind's slot is not called a span-loop low-water mark. The counter family needs no reader
   changes but names a position as a counter. §5.1b lists every reader.

## 14. What this note does not decide

- Whether stage 1 owes an abi bump at all.
  - Under question 1 (A), `match_api.md` §6¶18 says a bump is owed for "any change to the emitted
    scaffolding for identical inputs", so none is owed when no previously compiling pattern moves
    `[r6 V12]`. Rev 1 cited §6¶19, which says what is fixed WITHIN one abi. The 65535 ceiling
    only refuses; it moves no compiled bytes. A `range` artifact's new text (the loop, the
    checkpoint, K134's helpers) is new output for a newly compiling pattern, not a change for an
    identical input. The manager confirms at landing, with readers found by grep.
  - Under (B), it is an abi event: the next number at landing.
- The `reverse-dfa` row's design detail: tagged vs per-branch machines, re-walk vs stored set for
  non-atomic retries, record kind vs helper part. These are A-REV's and [LANDWALK-VM]'s.
- [LB-EXIST]'s design (the existence filter and unbounded lookbehind).
- [ENG-LOOK] (lookaround inside the DFA engine), [CTX-PREFILTER] and conditional groups
  ([CONDITIONALS]) are untouched; vlbinv §5's overlap check stands.
- S-ids, the file layout of tests, the generator's cell count.
- Rev 1 retires one item from this list: rev 0 left the UTF-8 clamp's spelling open. It is now the
  existing `$_back_step` entry with a run-time count (§5.1).
- **Verbs in a lookbehind body `[r6 V16]`** (latent; owned by the `verbs` module). libpcre2's branch
  length stops at `(*ACCEPT)`: `(?<=a(*ACCEPT)b{1,2})x` is ACCEPT, lb 1, a fixed length and not
  [2,3]. pcrec refuses `(*` today ("requires module 'verbs'"). When that module meets a lookbehind,
  its width rule stops at the verb, and an `(*ACCEPT)` that jumps to `L_ok` must not bypass the
  end-check. The pcre2-reader question in review r6's `sound.md` rides that module.
- **The rung ladder's migration to the same declared shape `[r6 V17, the manager's call]`.** The
  quantifier rung ladder (`vm_rep`) re-derives its choice in `vm_count_slots_rep`, which is the
  hazard §5.1b's one-row-choice rule avoids. A trigger-gated row (trigger: the next rung, or the
  next count/emit disagreement found in the ladder) is the manager's to file.

## 15. Measured vs inferred

- MEASURED, libpcre2 10.46 as a library on the dev box:
  - rev 0: every cell in §2 and §7's witness answers (`vlbdesign_evidence/*.out`) and the premise
    (`premise.txt`);
  - rev 1: F1's cells, the ceiling cells, W3b, the new W6 cell, the D142 cell and the stage-2
    acceptance cells marked † (`vlbrev1_evidence/cells.out`, `premise.out`, probe `probe.c`);
  - rev 2 (`vlbrev2_evidence/premise.out`, with rev 1's probe): W12's cells, the codegen fixture's
    accept, the zero-width-repeat refusals (err 125), and the two [DD-14.LB] rows.
- MEASURED from pcrec at this branch (`build/pcrec --features all`), rev 2:
  - today's trail capacity of four fixed lookbehind spellings (`RX_TRAIL_FRAMES 3`), confirming
    `vm_cost_look`'s constant 2;
  - pcrec compiling the zero-width-repeat class today;
  - the 38-line K134 helper span on an existing checkpoint artifact.
- MEASURED PROXY: reverse-machine sizes (`revdfa_sizes.tsv`). These are the whole-pattern reverse DFA
  of a pattern equal to the body, from pcrec's own artifact tables. A lookbehind machine is the same
  language reversed and anchored at the cursor, so the proxy is close but not the object.
- READ from code, not executed:
  - §4's evidence (file:function), §3's host and erasure rows;
  - rev 1's prologue order, `VK_SEEK`'s `slotx` operand and the seam's run-time `k` (§1);
  - the count-pass and slot-family facts (§5.1b);
  - rev 2: the trail term's derivation (`vm_cost_look`, `vm_cost_alt`, `vm_plan_capacities`, the
    emitted `RX_TRAIL`), the counter family's readers, K134's checkpoint rule (`vm_goto`,
    `vm_jump_closes_trail_cycle`, `vm_emit_trail_compact`), `VSK_RESTORE`'s rendering of `slotx`,
    and the `limits.def` schema.
- HAND-EXECUTED: §5.1c's four cells; rev 2: W12's trail peaks (4 and 6 entries).
  `[r-cursor]` Rev 3 re-traced §5.1c under the cursor shape: eight cells (the four F1 cells, W12,
  W6's UTF-8 retry, W13's bound, W15's clamp), each with its trail depth.
- `[r-cursor]` MEASURED, rev 3 (`docs/dev/lanes/vlbrev3_evidence/`, README below):
  - libpcre2 10.46: 52 cells (`cells_byte.out` 30, `cells_utf.out` 14, `cells_fold.out` 3,
    `cells_invalid.out` 5, the last under `PCRE2_MATCH_INVALID_UTF`); the model's cursor evaluator
    agrees on every cell it can express (`cells_byte_model.out`; `\1` inside a lookbehind and `\A`
    are outside the model and marked n/a);
  - the vlbpieces sweeps re-run through the cursor evaluator: 30,099 + 24,480 cells, 0 differences
    from libpcre2 (`sweep_cursor_summary.txt`);
  - the exhaustive UTF-8 candidate check: 8,583,480 cells, 0 differences, `back_step`'s sentinel
    monotone in its count, and the three refuting variants (`candidates.out`);
  - the work-charge difference distribution (`workdiff.out`).
- `[r-cursor]` READ from code, not executed: the `low` family's readers (§5.1b), `vm_goto`'s
  checkpoint predicate, `vm_r_seek`'s arms, enc_utf8.c's `back_step` and `advance` texts (ported
  line by line into `candidates.py`).
- `[r2-1106]` MEASURED, rev 4 (`docs/dev/lanes/vlbrev4_evidence/premise.out`; libpcre2 10.46
  through `tests/lib/p2probe.c`, pcrec built at this lane's worktree, main `a8f5d4721`):
  - F2's cell `(?:(?*.*(?<*a?))b)*$` on `bc`: [2-2] at every start, byte and UTF (with
    `PCRE2_MATCH_INVALID_UTF`); pcrec refuses it today (0..1 characters);
  - S-U4's re-aim: `(?<=a)x` has no lookbehind label in `--emit-ir`, `(?<=ab)x` has "fixed width
    2";
  - the retry advance's `[K49]` comment is emitted under `-e utf8 -fno-comments` (`a*`);
  - `(?<=a|bc)x` stamps `RX_VM_PROGRAM_BYTES 2628ULL` under both encodings, with `rx_back_step`
    defined ahead of the matcher; a lookbehind-free pattern carries no `rx_back_step`.
- `[r2-1106]` READ from code, not executed: the seam's entry table, `enc_emit_inline_defs`' mask
  test, `next_pos`'s utf8 body, DD12a(i)'s `SIG_RE`/`TWINNED`/`agg` lists and K49's extraction,
  `VmSnap`/`vm_build_region_saves`, `vm_slot_name`, the S133/S123/S-U4 anchors.
- INFERRED:
  - `[r2-1106]` that the new seam function and the derived DD12a(i)/K49 fit in the sizes §5.6 gives
    (estimates);
  - the speed rows of §3 (no timing was run);
  - the `one-length` row's answer equivalence to the `range` row, argued by four rewrites (§5.1b)
    and checked by gates 1-2 at build;
  - `[r-cursor]` the work totals of §5.5 (arithmetic, with the small-width difference measured);
  - G4's line and one-slot bound (UNMEASURED);
  - `[r-cursor]` which rung the body quantifier inside a lookbehind takes, so whether a given
    body writes the trail (§5.1b caveat, confirmed at build); W12(b)'s exact margin;
  - the "4-5 lines per branch" and "speed negligible" costs of question 1's option (B).

**Evidence README (`docs/dev/lanes/vlbrev3_evidence/`) `[r-cursor]`.**

| file | what it is |
|---|---|
| `probe.c` | the libpcre2 probe (vlbrev1's, plus flag `i` = UTF + `PCRE2_MATCH_INVALID_UTF`, `x` = `\xNN` subject decoding) |
| `model.py` | vlbpieces' model plus the `cursor` evaluator (byte mode, rev 3's statements literally) |
| `sweep_cursor.py`, `sweep_cursor_summary.txt` | vlbpieces' sweeps re-run through `cursor` and `range` |
| `candidates.py`, `candidates.out` | the exhaustive UTF-8 candidate-sequence check and its refuting variants |
| `workdiff.py`, `workdiff.out` | the cursor-minus-counter work distribution over the same cells |
| `mrun.py` | runs the model per cell line (n/a where it cannot express the cell) |
| `cells_*.txt`, `cells_*.out`, `cells_byte_model.out` | the hand-picked cells and their libpcre2 / model answers |

Reproduce: `gcc -O1 -o $S/probe probe.c -lpcre2-8`; `(cd $S && python3 -I .../sweep_cursor.py
$S/probe $S/out.tsv)`; `python3 -I candidates.py`; `python3 -I workdiff.py <evidence dir>`.

**Rev 5's evidence `[vlb2]`, `docs/dev/lanes/vlbrev5_evidence/`.**

| file | what |
|---|---|
| `ora.py` | libpcre2 10.46 through the repo's ctypes binding (`docs/design/eng_brep_measurements/probes/pcre2_ctypes.py`), plus `pcre2_pattern_info` code 15 (`PCRE2_INFO_MAXLOOKBEHIND`, the `lb` of §6.2.5) |
| `cells.txt`/`.out`, `cells2`-`cells8` | every libpcre2 cell of §6.2.5 and REVISION 5, with answers on the stated subjects |
| `pcrec_head.out` | pcrec at main `eb83f0902` (the worktree's own `build/pcrec`), single compiles: the refusal each cell prints today, the patterns that compile today (§0 G1's divergences), and the `(a\|bc)\1$` facts control |

Reproduce: `PCREC_PCRE2_PATH= python3 -I ora.py docs/design/eng_brep_measurements/probes cells.txt`.
MEASURED in rev 5: every libpcre2 cell, and pcrec's HEAD output. INFERRED: the column's
behaviour, which is a design and not built. Its claims rest on the cells and on the existing
fixpoints' arguments, read at main `eb83f0902`. The SOUND lens's 774,000+ answers (review
`2026-11-10-r3-vlb2/`) are the evidence for "no new emission row".

**Rev 5.1's evidence `[vlb3]`, `docs/dev/lanes/vlbrev51_evidence/`.**

| file | what |
|---|---|
| `ora2.py` | `ora.py` with the refusal OFFSET (from the binding's error text) |
| `cells51.txt`/`.out`, `cells51b`-`cells51e` | every rev 5.1 libpcre2 cell (G1, G4, G5, G7, G8, G10, G12, G13, G15, G17, G19), with offsets |
| `cells51u.txt`/`.out` | the UTF caseless cells (through `vlbrev5_evidence/ora.py`'s `u:` prefix; spans in bytes) |
| `chain_call.txt`/`.out` | the 25-step call doubling chain (G10) |
| `head.sh`, `pcrec_head51.out`, `pcrec_head51c.out`, `pcrec_head51_misc.out` | pcrec built from main `3a190b8d7`'s source (`--features all`, single compiles): HEAD's verdicts, the call twins of G5's precedence cells, `--count-groups`, `--emit-facts` end windows |

Reproduce: `python3 -I ora2.py docs/design/eng_brep_measurements/probes cells51.txt`;
`bash head.sh build/pcrec cells51_pc.txt`. MEASURED in rev 5.1: every libpcre2 cell with its
offset, and pcrec's HEAD output. PREDICTED (not measured): pcrec's post-stage-2 offsets in G5's
precedence cells, derived from their call twins at HEAD. INFERRED: the table's behaviour, which is
a design and not built.

**Rev 5.2's evidence `[vlb4]`, `docs/dev/lanes/vlbrev52_evidence/`.**

| file | what |
|---|---|
| `ora2.py`, `head.sh` | rev 5.1's oracle and HEAD scripts (head.sh's scratch path renamed) |
| `cells52_review.txt`/`.out`, `pcrec_head52_review.out` | review r6 vlb4's probe cells (its c1-c3, c5-c9), re-run: libpcre2 and HEAD agree with the review on every cell |
| `cells52_order.txt`/`.out`, `pcrec_head52_order.out` | RDY-1: the outer-first and inner-first cells, the reached-group cells, the item-local ceiling and the waiting cap, the stage-1 offsets, RDY-5's two within-branch cells |
| `cells52_walk.txt`/`.out`, `pcrec_head52_walk.out` | the walk model's distinguishing cells: the three-lookbehind innermost blame (@19), a lookbehind re-met through a reference (@2), DEFINE inside a lookbehind and inside a lookahead, the nested-group ceiling, the inner's cap |
| `cells52_rdy3.txt`/`.out`, `pcrec_head52_rdy3.out` | RDY-3: the lookahead-nested lookbehinds, the accept-set cell, its call twin, the controls, DEFINE inside a lookahead |
| `cells52_clamp.txt`/`.out`, `pcrec_head52_clamp.out` | RDY-2: the figures HEAD prints and the stage-1 cells past 2^40 |
| `cells52_definelb.txt`/`.out` | the PCRE2 bug: a lookbehind in a DEFINE in a lookbehind is never measured, and a call to it matches `axb` |
| `k_calltwin_run.out` | the K-row's call twin compiled at HEAD (`--emit-main`, `gcc -O1`) and run: no match on `a` and `ba`, `frames` (rc 3) on `aa` and `aaa` |

Reproduce: `python3 -I ora2.py docs/design/eng_brep_measurements/probes cells52_order.txt`;
`bash head.sh build/pcrec cells52_order.txt`. MEASURED in rev 5.2: every libpcre2 cell and
pcrec's HEAD output. READ (D181): libpcre2's check order, from the pcre2-reader note
`lookbehind_check_order` (lane scratch, for the manager to commit under docs/dev/pcre2_notes/).
INFERRED: the judging walk's answers. They are traced by hand from §6.2.2's steps on every cell
above, and the build pins them in gate 7.

## 16. Disposition table (review 2026-11-05 r3)

| finding | disposition | where in rev 1 |
|---|---|---|
| F1 (SOUND-1, PREMISE-3) | FIX-NOW: re-sketched in today's order, frame saves the cursor; three cells added | §5.1, §5.1c, §2 (branch-transition bullet), §7 W11, §6 gate 1 |
| F2 (PREMISE-4, RULING-2) | FIX-NOW: both ends from the group; exactness stated, "free" premise retired; classification control | §5.2 (exactness), §6 stage 2 (width), §6 gate 3 |
| F3 (RULING-1) | FIX-NOW: duplicate-name and `(?|` refusals, five cells | §6 stage 2 (refusals, table), §10 (§7.3¶5) |
| F4 (PREMISE-1) | FIX-NOW: 65535 ceiling, `limits.def` row, gate-3 cells; owner sub-question kept | §5.2 tier 1, §0 G1, §6 gate 3, §7 W9b, §10, §13 Q2 |
| F5 (RULING-3) | FIX-NOW: deferral, per-group memo, self-reference and recursive refusals; PLAN: the mrl.c comment fix rides stage 2 | §6 stage 2 (timing, refusals, comment), §3 backref row |
| F6 (RULING-4) | FIX-NOW: hunks completed, shape 7, cap/ceiling sentences, refusal-text readers | §10, §5.2 (refusal shapes), §11.3 |
| F7 (PREMISE-2, SIM-1) | FIX-NOW: gate 1 names the D142 class, cells kept as expected-divergent, §9.4¶8 cited | §6 gate 1, §2 (D142 bullet), §9, §10, §11.2 |
| F8 (SOUND-3) | FIX-NOW: W6 cell replaced (`éx`), "why" corrected | §7 W6, §2 (UTF bullet) |
| F9 (SOUND-4) | FIX-NOW: the S136 re-aim spelled as the stored pair K+1 at both ends | §7 (existing rows that move) |
| F10 (SIM-2) | FIX-NOW: W3b added | §7 W3b, §2, §6 gate 1 |
| F11 (SOUND-5) | NOTED: WD6's discriminating cell named, pair kept | §7 (stage 3 witnesses) |
| F12 (SOUND-2, PREMISE-3(a)) | FIX-NOW: the declared emission table (selection by the width fact), work amount, slot allocation; owner Q1 re-asked | §5.1b, §5.3, §5.5, §0 G3, §13 Q1, §14 |
| F13 (RULING-5) | DOC: existing seam entry with a run-time count (no new entry, no D58 change); [VMREC] overlap, `D_i` as a record field; `VK_SET` not `VK_LSET` | §5.1 (UTF-8 clamp), §5.6, §3 host row |
| F14 (PREMISE-6/7/9) | DOC: G1 scoped and stated false today; G2's dependency on Q1; G4's constant and "one loop frame"; the population text; the callout conjunct | §0, §3 (capture-free and short-bodies rows), §5.4, §5.5, §8 |
| F15 (PREMISE-5) | DOC: R03's `VK_CONSUME_BACK` cited as in-body precedent | §4 G5, §4 "why not now" |
| F16 (PREMISE-8) | DOC: LOCATE × FINISH and the K-back sibling named; [ENG-LOOK] existence form; PLAN: HELD row [LB-EXIST] filed | §4 (the family), §5.4, §0 non-goals, docs/dev/plan.md [LB-EXIST] |
| review lesson 1 | applied: the pseudo-code hand-executed literally | §5.1c, §11.2 |
| review D27 recommendation | applied: the extract carries the stage-2 refusals and the D142 class | §9 |

## 16b. Disposition table (review 2026-11-05 r6)

Every disposition was ruled ACCEPTED by the manager (the review's RULING block).

| finding | disposition | where in rev 2 |
|---|---|---|
| V1 (SOUND-1, FIX-1, READY-1) | FIX-NOW: trail term `2 + Σ_range (hi_i − lo_i + 1)` derived from the code (exact on `bax`), trail column, "Trail" bullet, frames term stated safe, `vm_cost_look` named beside `vm_count_slots_look`; K134 checkpoint and the beyond-clamp `growable` rule (fix-induced, for the diff check); witness W12 | REVISION 2, §0 G4, §5.1 (trail bullet), §5.1b (second table, checkpoint), §5.2 (storage), §5.5 (Trail), §6 gates 1/4, §7 W12, §11.2 |
| V2 (SOUND-2) | FIX-NOW: item 5 (negative end-check) is a selection; item 6 labels, allocated only for `range`; (B)'s benefit line corrected | §5.1b (items 5-6, label column), §13 Q1 (B) |
| V3 (FIX-5) | FIX-NOW: the back-step and the work charge render the slot's VALUE, `(size_t)slot_values[<slotx>]` | §5.1b (first table), §5.6 |
| V4 (FIX-3, READY-4, FIX-8) | FIX-NOW, RULED: `D_i` is a `SLOT_COUNTER` slot; each counter-family reader and its disposition; one shared predicate; no `ir_listing.md` hunk | §5.1, §5.1b (slot allocation, readers, one row choice), §10 |
| V5 (FIX-6) | FIX-NOW: role and note texts are C comments under `-fcomments`; the seven `range` texts; gate 3 reads the label role | §5.1b (role texts), §6 gate 3 |
| V6 (READY-2) | FIX-NOW, RULED (i): keep accepting; a stated divergence in G1, gate 3, the spec hunk, the extract; stage 2 inherits it | §0 G1, §6 gate 3, §6 stage 2, §9, §10 (§7.4¶5), §13 Q4 |
| V7 (READY-3, PARTLY: 22 distinct / 30 rows) | FIX-NOW: gate 2 names `run_recursion_identity.sh`, `differing = 0`, the refusal-mismatch set = the flipped manifest (K35), the re-pin in the landing | §6 gate 2 |
| V8 (FIX-2, READY-5, PARTLY) | FIX-NOW: S133/S134 `range` twins, the `residlbrange` fixture, S-U4 re-aimed (figure, run at build), S136 "every branch or branch 0", S135 under (B) | §5.1 (UTF-8 clamp), §6 gate 5, §7 (existing rows) |
| V9 (FIX-4, READY-8) | FIX-NOW: symbols, `"chars"`, existing kind `compile budget` (`PCREC_MAX_GROUP_DEPTH` precedent), manifest +2, 78 → 80, "65,535", dead `INT_MAX` arm deleted | this note's §5.2, §5.2a, §10 (the new limits subsection) and §11.3 |
| V10 (READY-6) | FIX-NOW, RULED: [DD-14.LB]'s refusal reversed deliberately; decision-entry text; both extracts re-cut; D27 corpora flipped by their owner | §6 stage 1, §9, §10, §13 Q4 |
| V11 (FIX-7) | DOC: two INTERNAL producers; three comments join the reader list | this note's §5.3, §10 (the INTERNAL hunk) and §13 Q1 (B) |
| V12 (READY-7/9/10, PARTLY items 2-3) | FIX-NOW: gate 1's harness; §6¶18; both mrl.c headers; `branch-reset` is a module; 32 rows (24 distinct); shape 7 widened | §5.2, §6 stage 1, gate 1, stage 2, §10, §14 |
| V13 (SIMLIT-2) | DOC: one paragraph on composing with `vm_look` | §5.1 |
| V14 (SOUND-3) | DOC: §5.1c's framing sentence corrected per cell | §5.1c |
| V15 (READY-11) | DOC: G1 at stage 1 depends on owner Q2; PLAN: a dated CANDIDATE line in [IFACE-PUSH]'s long-form body (the row's own charter is at plan_lint's 6-line limit) for the `max_varlookbehind` setting | §0 G1 and non-goals, §6 gate 3, §13 Q2, docs/design/plan_row_bodies/IFACE-PUSH.md |
| V16 (SOUND-4) | DOC/PLAN: latent `(*ACCEPT)` width line, owned by the verbs module | §14 |
| V17 (standing questions) | NOTED: stage 1 takes the per-row columns and one row choice; PLAN (manager's call): the rung ladder's trigger-gated row | §5.1b (one row choice), §14 |
| SIMLIT-1, SIMLIT-3 | NOTED | none |
| review lesson 1 (size the storage) | applied: the trail term is derived from the sizing passes | §5.5, §11.2 |

## 16c. Disposition map (owner ruling 2026-11-06: the cursor-rung shape) `[r-cursor]`

The ruling, quoted in the REVISION 3 block, has one object: the loop's shape. Its condition ("able
to always be true") was tested (§5.1a): ALWAYS, so the second clause (a decision table) has no
object, and [DEC-RUNG]'s general table is not grown by this note.

| what changed | disposition | where in rev 3 |
|---|---|---|
| the loop's shape | APPLIED: cursor rung; the frame saves the candidate, `LO_i` trailed once per evaluation, `K_i` untrailed | REVISION 3, §5.1 |
| totality | MEASURED ALWAYS, with two spelling conditions (the far retry; the step bounded by the cursor) | §5.1a, §15 |
| `D_i` and V4's counter-family ruling | DELETED (no object); slot family re-asked as an answer-free manager's call | §5.1b, §13 Q4/Q6 |
| V3 (render the slot's value) | its arm on `VSK_BACKSTEP` DELETED; the rule kept for the new local operand | §5.6 |
| V1 (trail term) | RE-DERIVED from every write: `2 + range branches`; growable/`pt` withdrawn; §5.2's storage paragraph retired | §5.2, §5.5 |
| K134 checkpoint on every `range` loop | DELETED; derived by `vm_goto` from the body's trailed writes (exactly which bodies: §5.1b) | §0 G4, §5.1b |
| work charge | RE-DERIVED: `2·hi − lo` on the common path; corner bound unchanged; +1 at small widths measured | §5.5, `workdiff.out` |
| §5.5's alternative (second slot + forward step) | RETIRED: it is the design, minus the slot | §5.5 |
| a `back_step_upto` seam entry | FILED as a measured-trigger candidate, not proposed | §5.5 |
| record vocabulary | one `VmSeek` member, one `VmLocalKind` member, one local operand; D153 coverage asked | §5.6, §13 Q5 |
| `advance`'s `@N` | a new caller; enc.h comment widens (`[r2-1106 F1]` WITHDRAWN in rev 4: the step is `$_fwd_step`) | §5.6, §10 |
| `limits.md` §3.1 | one sentence on the lookbehind's work charge | §10 |
| §5.1b rewrites 1-4 | RE-STATED for the cursor shape at `lo = hi` | §5.1b |
| §5.1c | RE-TRACED: 8 cells with trail depths | §5.1c |
| witnesses | W6, W11, W12 RE-AIMED; W13-W16 NEW; W-low becomes a codegen row; S133/S134 twins per site, `back_step:3` | §7 |
| gate 1 | ill-formed UTF-8 subjects added, under `PCRE2_MATCH_INVALID_UTF` | §6 |
| owner Q1, Q2 | ANSWERED (A), stage 1 | §13 |
| `\K`, `\G`, `^` (review r5 F1/F2) | checked per body class: `\K` refused (err 199); `\G`/`^` cells pass; F1/F2 remain reverse-machine hazards, not the loop's | §5.1a |
| the fixed-tail hoist, the backward span count | still HELD (the ruling did not lift them) | none |

**What `docs/design/stream/arev.md` must pick up** (main at `0f7d79795`, arev rev 1; line numbers
are that file's; this lane did not edit it):
1. **Lines 401-402, "NOT YET RULED by Frank"**: RULED 2026-11-06 and adopted by vlookbehind rev 3. The
   paragraph "Under rev 2's spelling, if the cursor-rung spelling is NOT adopted" (lines 422-430)
   becomes history, and the reader table's bracketed rev-2 entries (line 438) can go.
2. **Line 379, row 4 `range`: "rev 2 §5.1"** → rev 3 §5.1. The reference's candidates are
   unchanged; its statements are not (`LO_i`, `K_i`, `L_far_i`, `L_n_i`).
3. **Line 259, the finisher contract, "rev 2 §5.1's body and end-check"**: still true, but the
   finisher's operand is a POSITION carried by the frame (`L_try_i`'s push), not a count. Rev 3's
   `L_try_i`/`L_body_i`/`L_end_i` are exactly row 3's, so row 3 shares them, not just their shape.
4. **Line 462, work: "`k + (candidates − 1)` (cursor-rung spelling)"** → `lo_i + Σ K (the far
   tries) + (candidates − 1)`: at most `2·hi_i − lo_i` on the common path, plus the far retry's
   `(hi − lo)(hi − lo + 1)/2` only in the UTF-8 corner (rev 3 §5.5). The one-way give-up argument
   then needs restating on TOTALS: row 3 charges at most its non-empty candidates, a subset of
   range's, and range's total is at least its number of non-empty candidates (`2K + lo ≥ K + 1`
   when `K ≥ 1` or `lo ≥ 1`; when both are 0 the one candidate is empty and both charge 0). The
   argument "every range candidate below the cursor is charged at least one" no longer reads
   per candidate, because the cursor shape's charges are per step, not per candidate.
5. **Line 438, the reader table's trail column**: range now charges 1 per branch (`LO_i`), and row 3
   writes no `LO_i`. If the term stays `2 + (number of varying branches)`, a row-3 branch is
   over-charged by one, which is safe. A per-row term (row 3: 0) is the exact form. Either way the
   column for row 3 is "0", and rev 2's "`hi_i − lo_i + 1`" bracket is dead.
6. **Lines 243-244, "vlookbehind rev 2 §5.6 V3's rule, pickup 4"**: rev 3 deleted V3's `slotx`-value
   arm. The RULE (render a reference as its value, never its index) survives in rev 3 §5.6, for the
   back-step's local operand. Cite rev 3 §5.6.
7. **Line 249, "vlookbehind rev 2 §5.5's own spelling"** (`VK_WORK` beside the call): unchanged in
   rev 3. Only the citation's revision moves.
8. **Line 667, "Moving floors, three members (..., the lookbehind's bound, ...)"**: in rev 3 range's
   own floor is not a moving `bound` but a FIXED nearest start `LO_i` with a one-character step
   toward it. Row 3's moving `bound = scan_position + 1` is unaffected. The member is row 3's, not
   range's.
9. **Line 458, soundness of row 3**: "candidates replace the back-step, so the `$_back_step` sentinel
   and `$_next_pos` are not used": add the bounded `advance` step (rev 3 §5.6 `VSK_STEP_CHAR`),
   which row 3 does not use either. `[r2-1106 F1]` In rev 4 that step is the seam entry
   `$_fwd_step` (rev 4 §5.6), not the `advance` text; cite it by that name. Under rev 3 the UTF-8
   far clamp (the sentinel retry) is range's only, so row 3's "the byte machine accepts only at character boundaries of valid input" is the
   fact that replaces both.
10. **Lines 526-528, W-trail "the concrete cell is owed by the build"**: range's own cell is now rev
    3's W12(a) (`(?<=a{1,9})x` on `bbbbbbbbbax`). Row 3's cell is still owed, and it needs a
    superset machine with at least four accepts that fail the confirm (an exact capture-free body
    takes row 2), so W12(a)'s pattern is not it.
11. **Line 424, "a trailed candidate-POSITION slot ... no existing family's contract fits it
    (... the low-water family is written once per entry)"**: rev 3's `LO_i` IS written once per
    entry, which is why rev 3 recommends the low-water family for it (§5.1b, §13 Q6). That is a
    different slot from the one line 423 rejected (a per-candidate one), so the sentence stays true;
    only its neighbourhood should not read as "the low family was rejected".
12. `[r2-1106]` **Any arev text that says the lookbehind adds "no new seam entry"** (rev 3's
    claim): rev 4 adds one, `$_fwd_step`, in the mask only for `range` branches. A row-3 producer
    does not use it (its candidates come from the machine).

## 16d. Disposition table (review 2026-11-06 r2) `[r2-1106]`

Every FIX-NOW (F1-F7) was ruled ACCEPTED by the manager (the review's RULING block), with F1's
design choice made by the manager: a seam entry, and DD12a(i)/K49 derived from the seam.

| finding | disposition | where in rev 4 |
|---|---|---|
| F1 (FIXIND-1, READY-1/2, SOUND-1/2) | FIX-NOW, RULED form: the step is the entry `$_fwd_step` (engine-callable, inline, masked per `range` branch; no existing byte moves); DD12a(i) region (1) from `pcrec_enc_entry_symbols` via a test reader; K49 sites from `PCREC_ENC_BOUNDARY_ENTRIES`; the knee reads a call line only; the step's prose obeys `-fno-comments`; W14's byte-step arm has two named detectors; the "one splice" sentences stay true; fallback stated, not taken | REVISION 4, §0 G4, §5.1, §5.1a, §5.1b (seam column), §5.6, §6 gate 6 and the build units, §7 (W13, W14, S133/S134, new rows), §10, §11.2 |
| F2 (SOUND-4) | FIX-NOW: W-low's answer cell (premise reproduced), trailing stated as necessary, the plant made buildable, the overrun's expected outcome and its build check | §5.1 (trail bullet), §7 W-low, §11.2, §15 |
| F3 (FIXIND-2, READY-5) | FIX-NOW: one artifact-wide `<p>_lb_count`, `VmFrame.lb_count` from the count pass's `nlblow_total`, one name source (`pcrec_vm_local_name`) | §5.1b (locals column), §5.6 |
| F4 (READY-6) | FIX-NOW: the arithmetic sub-block (`vm_slot_lblow`, two sub-totals), and its readers (`vm_slot_name`, the listing, `VmSnap.lblow`) | §5.1b |
| F5 (FIXIND-3/4, READY-3/9) | FIX-NOW: S133 keeps one builder line (the far step has its own builder and twin), S123's anchor kept at one, the operand's absent spelling (`byloc`), W-low's plant, S-U4 on `(?<=ab)x`; DOC: W12(a)'s K134 mechanism stated, confirmed at build | §5.6, §6 gate 5, §7 |
| F6 (READY-4) | FIX-NOW: gate 1's oracle and diff script gain the `byte`, `utf8` and `utf8-invalid` modes, populations counted per mode | §6 gate 1 |
| F7 (FIXIND-3, READY-8) | FIX-NOW: `docs/design/plan_row_bodies/VMREC.md`, written by the build commit, with the entries and effects; §13 Q5/Q6 ANSWERED, "recommended" → "ruled" | §5.1b, §5.6, §13 |
| F8 (SOUND-3) | DOC: the model validates the candidate SEQUENCE; the literal interpreter cited as the stronger evidence | §5.1a |
| F9 (READY-7, FIXIND P&H) | DOC: the 160-byte claim deleted and the stale comment listed; rev 1's sentence marked history; G2's question closed | §0 G2, §5.1b |
| F10 (sound P&H) | NOTED (out of delta; the compliance page check is the manager's) | none |
| completeness ask (brief) | the stage-1 build units with every reader | §6 |

## 16e. Disposition table (review 2026-11-10 r3 vlb2) `[vlb2]`

The manager ruled F1, F2, F3, F5's plan item and F13 (the review's RULINGS block). Every other
item was taken as proposed.

| finding | disposition | where in rev 5 |
|---|---|---|
| F1 (READYR-2, SOUND-1/2, PREMISE-6/8/9) | FIX-NOW, RULED: one Kleene fixpoint over group numbers, with calls and references on the width path as edges, a column of callgraph's table, built at postresolve over the final tree; cycles saturate to UNBOUNDED with no cycle test, and the LEXICAL bound `hb` makes that hold under `{0}`; the separate rules collapse (G3) | REVISION 5, §6.2.1, §6.2.2, §6.2.5 |
| F2 (READYR-1, READYW-2, SOUND-1, PREMISE-4) | FIX-NOW, RULED (a): references through a call read the callee's row; READYR-1's cells in; the "order-dependent" cell is CORRECTED to a self-reference (its `\2` twin accepts) and kept as a refusal control; the plan row's note replacement drafted in the lane report | REVISION 5, §6.2.1, §6.2.5 |
| F3 (READYW-4, READYR-4, PREMISE-4) | FIX-NOW, RULED: a walk parameter (the column), the kind row stays ANY, `pcrec_cwmax`/`pcrec_cwmin` without a column unchanged; the `(a\|bc)\1$` control; unlock 2 drafted as a PLAN row in the lane report | §0 G2, §6.2.3, §6.2.6 gate 8, SV4 |
| F4 (READYW-1, READYR-5, PREMISE-1) | FIX-NOW: stage 1's shipped shape-5 verdict stated; stage 2 splits it; shape moves 5 → 7 listed; diagnostic timing stated; spec hunks re-cut from HEAD | §5.2 note, §6.2.4, §6.2.8, §10 banner |
| F5 (READYW-3, PREMISE-3) | FIX-NOW: the recursive group is the bound's (no K127 home needed); re-entry through a reference is K127's widened walk, call-free included; HEAD divergence stated with a second witness and a stage-1 sibling (`(?<=(?:a+){0}x)y`); known_issues row drafted in the lane report | §0 G1, §6.2.1, §6.2.2, §6.2.5 |
| F6 (SOUND-3) | FIX-NOW: "self" = on the width path; a lookahead body is off it; the cells | §6.2.2, §6.2.5, SV8 |
| F7 (READYR-7/8) | FIX-NOW: scope (inside only), timing (pattern-wide, deferred pass), LATENT and untested until module `branch-reset`; the cells go to that module | §6.2.2, §6.2.5 |
| F8 (READYR-7) | FIX-NOW: two new sentences; one reject row per class (gate 7) | §6.2.2, §6.2.6 gate 7 |
| F9 (READYR-3, SOUND-4) | FIX-NOW: cap and ceiling through summed references; quantified references; the zero-width class restated as "a group containing one" with its spec clause | §0 G1, §6.2.5, §6.2.8 |
| F10 (READYW-5) | FIX-NOW: gate 3's `rx_VALID_LB == PCRE2_INFO_MAXLOOKBEHIND`; SV2 (`hi` + 1) visible only to it | §6.2.6 gate 3, §6.2.7 |
| F11 (READYW-6, READYR-6, PREMISE-2/7) | FIX-NOW: the V1-V7 unit table with readers, abi/identity, spec hunks, tests, sabotage, measurement card (none) | §6.2.9 |
| F12 (READYW-1, READYR-10, PREMISE-5) | DOC: retargeted to mrl.c's "does not build that yet" header and `pcrec_cwmax_static`'s fold; internal.h's "for free" comment and callgraph.c's "safe" headers listed as readers | §6 banner, §6.2.9 V1/V2 |
| F13 (READYR-10) | FIX-NOW, RULED: the D27 author chartered; §9's list extended; `vlb_d27_extract.md` written; `la_d27_extract.md` and `lookaround_design.md` re-cut | §9, `docs/design/vlb_d27_extract.md` |
| F14 (READYW-7) | DOC: V1-V3 land together; V7 first; only `(?\|` separable | §6.2.9 |
| F15 (READYR-9) | FIX-NOW (axes + floors), DOC (counts): the generator's axes; counts reproduced by grep (5 rows, 2 distinct; "36" is cumulative) | §6.2.6 gate 1, §8 |
| F16 (PREMISE-9/10) | NOTED / PLAN: the family named and joined (F1); unlock 1 = F2 (a); unlock 2 drafted as a PLAN row; unlocks 3 and 4 noted (a `${v}` with a declared maximum leaves rule 0 at [IFACE-PUSH]; stage 3 treats a fixed-group reference as a fixed wall); altcls.c's promise to this row goes in the plan row's refs (lane report) | §6.2.1, §6.2.3, lane report |
| Not adopted | PREMISE-2's select_engine claim and READYW-5's check.py claim were refuted by the round; nothing to do | none |
| Lessons 1-3 | for the guide; not this note's (the manager files them) | none |

## 16f. Disposition table (review 2026-11-10 r5 vlb3) `[vlb3]`

The manager ruled G1, G4, G9, G11 and G14 (the review's RULINGS block). Every other FIX-NOW
(G2, G3, G5-G7, G10, G12, G13, G19, G20) was taken as proposed, and G15 is a PLAN note on the
verbs row. The FREEZE NOTE items (the build go, F2's plan-row note, K140, [REF-WINDOW]) are
main's, at the first plan pass after the suite.

| finding | disposition | where in rev 5.1 |
|---|---|---|
| G1 (FIX-1, FIX-6, FIX-7) | FIX-NOW, RULED: the DEFINE port's node carries a definition-only mark; edge walks and the lexical bound treat it 0 and do not enter it; region searches still do; atomic.c's predicate unchanged; the HEAD divergence `((?<=x(?(DEFINE)(?1)))a)` closes; cells and controls in; SV12/SV13 | REVISION 5.1, §0 G1, §6.2.1, §6.2.2, §6.2.5, §6.2.7, §6.2.8 |
| G2 (FIX-2, RDYW-3, RDYR-3) | FIX-NOW: order 4 reads `hs`, orders 6-7 read `hi` on finite-`hi` branches, rule 0 = `hi` unbounded and `hs` finite (HEAD's control flow); the emptiness drill on every rule table | §6.2.2 |
| G3 (FIX-3, RDYW-4, RDYR-9) | FIX-NOW: `hb` dropped (three values); `hs` is the lexical bound at every timing, parse-time lookbehinds included; SV3 re-aimed to `hs` | §6.2.1, §6.2.3, §6.2.5, SV3 |
| G4 (FIX-4) | FIX-NOW, RULED (state it): the ceiling-under-`{0}` class is §0 G1's second stated divergence, with five cells, gate 3's own line and the spec clause; closing it is an unlock (below) | §0 G1, §6.2.1, §6.2.5, §6.2.6 gate 3, §6.2.8 |
| G5 (RDYR-1, RDYR-2, RDYR-5 addendum, FIX-5) | FIX-NOW: "as libpcre2 does" withdrawn; the four precedence classes stated with predicted pcrec answers and pinned in gate 7; the nested class fixed by G7's order. PLAN: one K-row for calls and references (drafted in the lane report) | §6.2.4, §6.2.5, §6.2.6 gate 7 |
| G6 (RDYR-4) | FIX-NOW: rule 0 worded by length; the 7 → 5 call-side moves listed, with a gate-7 row; the words carried into §6.2.8's hunks | §6.2.4, §6.2.5, §6.2.8 |
| G7 (RDYR-5) | FIX-NOW: post-order judging (inner first, the parse hook's order); nested lookbehinds off the outer's path for the bound and duplicate names and followed by re-entry; the cells, plus the reached-lookbehind cells; HEAD's call-twin offset divergence named as closed; SV16 | §6.2.1, §6.2.2, §6.2.5, §6.2.7 |
| G8 (RDYW-7) | DOC: re-entry from THIS lookbehind's body; the union-refusing cells added | §6.2.2, §6.2.5 |
| G9 (RDYR-8) | FIX-NOW, RULED: a new re-entry sentence, one more `la_width_refusal` arm, K127's call arm included | §6.2.2, §6.2.4, §6.2.5, §6.2.8 |
| G10 (FIX-9) | FIX-NOW: finite values clamp at the ceiling + 1; the 3-, 25- and call-25-step cells; SV15 | §6.2.1, §6.2.5, §6.2.7 |
| G11 (FIX-10, FIX-8 part, FIX-14) | FIX-NOW, RULED: ONE table keyed by group number at `pcrec_callgraph_build`'s position, one loop function with the reference treatment as a parameter, its own Ctx field; the `cwmin` fixpoint, `cg_cwmin_publish`, `u.call.cwmin` and S-U10 RETIRED (a simplification, listed); SV14 | REVISION 5.1, §6.2.1, §6.2.3, §6.2.7, §6.2.9 V1 |
| G12 (RDYW-2/5/6, RDYT-1, RDYR-6, FIX-8) | FIX-NOW: SV4 re-aimed (`(a\|bc)(?<=\1)\1$`, window "5"); SV8's witnesses replaced and folded into S1455; SV2 names both reds; S171, S-U10, S1454, S1455, S1490, S170, S1981 and inlookaround_self's comment listed with re-anchor or retire | §6.2.6 gate 8, §6.2.7 |
| G13 (FIX-11) | FIX-NOW: the `(?\|` rule reads reached rows; G13's two cells and the calls-only controls added. PLAN: duplicate-number rows on the branch-reset charter (drafted) | §6.2.2, §6.2.5 |
| G14 (FIX-13) | FIX-NOW, RULED (run the checks): `pcrec_count_groups` runs the passes through postresolve; `want_caps` noted; the cost is measured by the build and reported, with the fallback the manager's call; the cli.md §2.13¶1 hunk | §6.2.4, §6.2.8, §6.2.9 V3/V4 |
| G15 (FIX-12) | PLAN: the latent cell is in §6.2.5; the verbs row note is drafted in the lane report | §6.2.5, lane report |
| G16 (RDYW-1/8, RDYT-9, RDYR-9) | DOC: `cx->callgraph`'s readers corrected; mrl.c's, mod_lookaround.c's, internal.h's, postresolve.c's, atomic.c's and src/opt/CLAUDE.md's readers added; `make test-recursion-lbsweep` owed by name; the testing.md reader corrected | §6.2.1, §6.2.6 gate 9, §6.2.9 |
| G17 (RDYR-7) | DOC: stated in §6.2.2 with its cell; PLAN: K-row drafted in the lane report | §6.2.2, §6.2.5 |
| G18 (RDYT-2, RDYT-8) | DOC: EXTRA minus the latent and pcrec-only rows; `pcre2only=1`; gate 7 discriminates by four sentences and by offset | §6.2.6 gates 3 and 7 |
| G19 (RDYT-6, RDYT-7) | FIX-NOW: §7.4¶5 gains the stage-1 lexical clause and the DEFINE fact; ¶5c gains duplicate names through a referenced group; plus G1/G4/G6/G9/G14's words | §6.2.8 |
| G20 (RDYT-3/4/5) | FIX-NOW: the extract is re-cut from rev 5.1, carries §6.2.8's text, promises LB as `max_lookbehind` (not the internal stamp), adds the dropped cells; the UTF caseless cells moved into §6.2.5 | `docs/design/vlb_d27_extract.md`, §6.2.5, §6.2.9 V7 |
| G21 (FIX-10, FIX-14) | NOTED: the general form is one per-group fact table over typed {call, reference} edges, with each walk parameterised by the edges it follows (width path; `{0}` followed, DEFINE not; region search follows all). Unlocks and triggers: (1) the `cwmin` fixpoint retired, now (G11); (2) the reference-aware end/start window reads the table with references followed, trigger as filed ([REF-WINDOW]); (3) the DEFINE mark, now (G1); (4) a per-row largest `{0}` body closes G4, trigger: a decision to close G1's last `{0}` class; (5) duplicate-number rows, trigger: the branch-reset charter (G13); (6) `(*ACCEPT)`-truncated widths, trigger: module verbs builds `(*ACCEPT)` (G15); (7) `[r124 AGG-7]` MOVED: possessify's first machine already runs on an explicit stack (K147; `cap_group` is gone, `FK_CAPG` frames), so the C-stack premise is gone and the unlock reduces to: possessify's capture fact becomes a column of the table (a first-set lattice, references followed), trigger: a third reader of a per-group first set; `[r124 AGG-7]` (8) desc.c's head (`pcrec_ph_node`) reads a referenced or called group's widths from the table instead of walling `A_BREF`/`A_CALL`, trigger: a run-walk or alternation-fold cell measured where a backreference or call is the wall that stops a head; (9) a references-followed `minw` column (stage 2 builds `lo` in characters; `pcrec_minw` is bytes, references opaque), so [FIND-MINW]'s search stop and the minimum-width facts see `(a+)\1` as width >= 2, trigger: a bench cell with a backreference whose search is bounded by minw. Nothing is built for (7)-(9). `[r127 COST-6]` The general form of the WALK: one group-graph DFS driver (explicit frames per AST level, per-group UNKNOWN/BUSY/DONE, edges = READS restricted by a parameter), whose clients are possessify's capture fact (widen at BUSY), the judging walk (stop at BUSY, skip at DONE) and Tarjan's lowlink (BUSY = on Tarjan's stack). Unlocks: (10) K164's SCC closure reuses the column loop's condensation, trigger: K164 scheduled; (11) the followed column's saturation falls out of the same condensation, trigger: the stage 2 build (it is built there as written, not through the driver); (12) possessify's 64-deep cap becomes the driver's uncapped explicit stack, removing a WIDEN that exists only for depth, trigger: a measured possessify loss on a deep reference chain; (13) Knuth's generalised Dijkstra, O(E log V), replaces Gauss-Seidel inside an opaque `minw` component, trigger: K164 lands and r127's call family becomes the dominant term. Nothing is built for (10)-(13) | §6.2.1 (the family), this row |
| HEAD divergences | the review's list goes to known_issues through main: the DEFINE call (closed by G1), the `{0}` re-entry and duplicate-name cells (F5's class, K140's draft widened in the lane report), the ceiling under `{0}` (G4, stated), the call doubling chain's reason (G10), the branch-order reason (G17), the nested call offset (G7, closed), the precedence cells (G5), `--count-groups` (G14, closed) | lane report |
| Lessons 1-3 | for the guide (the manager files them). Lesson 1 (the emptiness drill) is applied to this note's own tables | §6.2.2 |

## 16g. Disposition table (readiness review 2026-11-10 r6 vlb4) `[vlb4]`

Review `docs/dev/reviews/2026-11-10-r6-vlb4-readiness.md`. The manager ruled RDY-1 (the first fault
in written order) and RDY-3 (the re-entry walk follows lookbehinds nested in lookaheads; the HEAD
call twin is a K-row whose fix rides V1). Every other item was taken as proposed.

| finding | disposition | where in rev 5.2 |
|---|---|---|
| RDY-1 (order; ruled) | FIX-NOW: post-order withdrawn. A judging walk in libpcre2's order decides WHICH lookbehind is reported, at both timings; the rule table decides WHY. Counter-cells (outer first, two HEAD-agreeing call cells among them), inner-first cells, reached-group cells, innermost blame, the item-local ceiling and the waiting cap, the stage-1 offset move. Order 3 is defined by the walk (one cell, `((?<=\2))(a(?(DEFINE)(?<=\1)))`, separates it from rev 5.1's closure). SV16 re-aimed, SV18 and SV19 new. The reason within one lookbehind joins G5 and G17 on ONE K-row (drafted in the lane report) | REVISION 5.2, §6.2.2 (the walk, row 3, re-entry), §6.2.4, §6.2.5, §6.2.6 gate 7, §6.2.7, §6.2.9 V1/V3 |
| RDY-2 (the clamp's figure) | FIX-NOW, option (b) with (a)'s wording: the clamp moves to `PCREC_W_UNBOUNDED − 1`, in the lookbehind walk's arithmetic under the lexical flag (one place, both timings); the ceiling arm prints the true figure, and "more than 65535" at the clamp. Stage 1's `(?<=(?:(?:a{65535}){65535}){65535})x` moves to the ceiling sentence. Gate 7 pins the figures; SV15 gains the 65536 plant | §6.2.1, §6.2.5, §6.2.6 gate 7, §6.2.7, §6.2.9 V2/V3 |
| RDY-3 (lookahead-nested cycle; ruled) | FIX-NOW: the edge walk meets lookbehinds inside lookaheads (any depth, either polarity, a DEFINE inside the lookahead searched), never a lookahead's own references or calls; the accept-set cell refused; controls accepted; the call twin a K-row (drafted), closed by V1; ¶5a/¶5c hunks; SV17 | §0 G1, §6.2.1, §6.2.2, §6.2.5, §6.2.6 gates 3 and 7, §6.2.7, §6.2.8, §6.2.9 |
| RDY-4 (S172) | FIX-NOW: listed. Under the ruled order its anchor (the ascending sort) STAYS; its header gains the in-walk clause; kept distinct from SV16 | §6.2.7, §6.2.9 V3 |
| RDY-5 (order 4's phrasing) | FIX-NOW: order 4 tests `hs` first, whatever `hi` is, a stated change from HEAD's nesting; the within-branch reason cells go on the one K-row | §6.2.2, §6.2.5 |
| RDY-6 (second DEFINE builder) | FIX-NOW: rxt_compose.c's definitions injection sets the mark too; its comment is a V2 reader | §6.2.1, §6.2.9 V2 |
| RDY-7 (`want_caps`) | FIX-NOW: the premise withdrawn; the obstacle is `cx->job`; the route is `compile_driver`'s front half. The extract carries the cli.md hunk | §6.2.4, §6.2.9 V3, `vlb_d27_extract.md` §0 |
| RDY-8 (rows, publish) | FIX-NOW: row t IS target t; `cg_index` only for `struct CallGraph`'s own arrays; the opaque columns keep per-round publishing (no `pcrec_minw` change); row sets stated | §6.2.1, §6.2.9 V1 |
| RDY-9 (D27 extract) | FIX-NOW: re-cut from rev 5.2 (the written-order rule, two-fault nested cells under §6's rule, the finite-length fact with the clamp, the lookahead cells, ¶5a's text, the PCRE2 DEFINE divergence) | `docs/design/vlb_d27_extract.md`, §9, §6.2.9 V7 |
| RDY-10 (¶5a "has no length") | FIX-NOW: re-worded to the re-entry fact, with RDY-3's clause | §6.2.8 |
| RDY-11 (`pcre2only`, SV9) | FIX-NOW: pin 4 (every latent-accept row, declared; DC-4 added the `(*ACCEPT)` row); SV9's second witness dropped | §6.2.6 gate 3, §6.2.7, §6.2.9 V5 |
| Found by this lane: a lookbehind in a DEFINE in a lookbehind | STATED: libpcre2 never measures it (accepts `(?<=a(?(DEFINE)(?<=b+)))x`; through a call it matches `axb` wrongly). pcrec refuses, as at HEAD. A PCRE2 bug: follow the standard, upstream issue drafted in the lane report. §9¶2a hunk; gate 7 pins it | §0 G1, §6.2.2 step 1, §6.2.5, §6.2.6 gate 7, §6.2.8 |
| Diff check DC-1..DC-9 (one critic, `/var/tmp/pcrec-pcrec/scratch/vlbrev52/diffcheck.md`) | FIX-NOW, all text, one round: DC-1 the clamp in the lookbehind entries for `lo`/`hi`/`hs` (§6.2.1, §6.2.3, V2); DC-2 per-branch running sums at every level, with cells (§6.2.2 step 2, §6.2.5, gate 7, extract §2); DC-3 the hold's widening of G5's class stated and pinned (§6.2.2 step 6, §6.2.5, gate 7); DC-4 `pcre2only=4` and the declared PCRE2-bug class (gate 3, V5); DC-5 unmet lookbehinds judged after the outermost's walk at parse (§6.2.2 step 5, §6.2.5, gate 7); DC-6 SV17's witness; DC-7 G2's third refusal-only exception and gate 2; DC-8 the stop mapping and rule 0's timing (§6.2.2 steps 2-3); DC-9 one walk, its home in mod_lookaround.c (V1, V3, S1454). No design-level problem | as listed |

## 16h. Disposition table (readiness re-check 2026-12-01 r124 vlb5) `[r124]`

Review `docs/dev/reviews/2026-12-01-r124-vlb5.md`; critic texts in its sibling directory. The manager
ruled every disposition (its "Manager rulings"): COMPLEXITY-1/6 as proposed with the soundness
argument, lb-budget to the owner, COMPLEXITY-2 in the general form with no row cap, AGG-1's
paragraph as row 4's note, AGG-5 without quotation marks, and every other text fix as proposed.

| finding | disposition | where in rev 5.3 |
|---|---|---|
| COMPLEXITY-1 (ruled) | FIX-NOW: the per-group CLEAN mark, set at RETURN, shared across lookbehinds; soundness argument (F1, F2, the invariant, the four stop kinds, order 3/4 vs L, running sums, why not at entry, with a witness run against libpcre2); total cost O(N + R + C); explicit path stack; gate 10 (a), SV20, SV21; the err-135 budget REQ-OPEN **lb-budget**, both sides and a run example | REVISION 5.3, §6.2.2, §6.2.5, §6.2.6 gate 7 and gate 10, §6.2.7 |
| COMPLEXITY-6 | FIX-NOW: FIFO rows closure (no rescan); the L factor removed by the mark | §6.2.1 (Rows), §6.2.2 (cost), gate 10 (b) |
| COMPLEXITY-2 (ruled: general form) | FIX-NOW: SCC condensation (Tarjan, explicit stack), reverse topological order, one evaluation per trivial component, Gauss-Seidel inside a nontrivial one; no row cap; "the parser bounds" STRUCK (limits.def greps run); the three sibling comments move with V1; the site-list publish; SV14 re-aimed; K164 cited | §6.2.1 (The iteration, Termination and cost), §6.2.7, §6.2.9 |
| COMPLEXITY-7 | FIX-NOW: exit at the first unchanged round, internal error at the bound; "the path bounds this" re-stated as depth only | §6.2.1, §6.2.2 step 2 |
| COMPLEXITY-3 term 3 | FIX-NOW: group-number indexing, a group → index array; terms 1-2 are K164 (cited) | §6.2.1 (The table) |
| COMPLEXITY-3 terms 1-2, COMPLEXITY-4 | PLAN, filed by the manager as K164 and K165; cited, not fixed | §6.2.1, §6.2.4 |
| COMPLEXITY-5 + V3-1 + V3-2 + AGG-4 row 20 | FIX-NOW: the gate hand-off, `allow_code`, `want_caps`, an explicit stop mode, the deleted `Ctx`/`setjmp` copy; growth families and run_vm_identity.sh's population in the measurement; the stop-before-select_engine choice handed to the manager with the greps the build runs | §6.2.4, §6.2.9 V3 |
| V12-3 + AGG-2 | FIX-NOW: the clamped pair as a guarded wrapper over `pcrec_sat_*`, one walk parameter, a sat_arith_check.c row; `ph_wmul` named as its sibling | §6.2.1, §6.2.3, §6.2.9 V2 |
| AGG-3 | FIX-NOW: the edge step on the READS column; `pcrec_cwmin` on the TEXT row; register row 5 rides | §6.2.1 (Edges), §6.2.3, §6.2.9 |
| AGG-1 (ruled) | FIX-NOW: the register paragraph in the architect skill's paragraph form IS row 4's note; the landing updates row 4 | §6.2.9 |
| AGG-4 (rows 3, 6a, 11, 20) | FIX-NOW: each disposed of (3, 11 not carried with reasons; 6a's rule applied; 20 rides) | §6.2.1 (Storage), §6.2.9 |
| AGG-5 | DOC: the quotation marks dropped; the plan row cited | §6.2 |
| AGG-6 | FIX-NOW: the D189 addendum line at landing | §6.2.9 |
| AGG-7 | NOTED: (7) re-worded, (8) and (9) added with triggers | §16f G21 |
| AGG-8 | DOC: the plan row, the manager's (done by the manager per the rulings) | none here |
| V12-1, V12-2, V12-4, V12-7, V12-8 | FIX-NOW: reader lists, with the grep-the-role rule | §6.2.1, §6.2.9 |
| V12-5, V12-6 | FIX-NOW: possessify re-cited (`FK_CAPG` frames); the `A_LOOK` arm stated as it is | §6.2.1 |
| V3-3, V3-4 | FIX-NOW: reader list; `pcrec_has_bref`'s reader re-pointed to kinds.c | §6.2.9 V3 |
| V3-5 | FIX-NOW: four HEAD offsets marked; SV19's reading note | §6.2.2, §6.2.5, §6.2.7 |
| V3-6 + TESTS-2 | FIX-NOW: RDY-5's pair labelled as a trade, not pre-existing; gate 7 pins the created divergence with K142 | §6.2.2 step 4 and the G17 bullet, §6.2.5, §6.2.6 gate 7 |
| V3-7 | FIX-NOW: S413, S136, S169's count condition on the re-run list | §6.2.7, §6.2.9 V6 |
| TESTS-1 | FIX-NOW: "all five" compile at HEAD; K140's list noted for the manager | §6.2.5, §6.2.9 V5 |
| TESTS-3 | FIX-NOW: fuzz.py's stage-2 class RETIRES in the landing | §6.2.9 V5 |
| TESTS-4 | FIX-NOW: the extract's re-cut specified (the DEFINE-not-met sentence, DC-5's cell, the Kelvin-first cell); the extract is re-cut at stage 0, not in this revision | §6.2.9 V7 |

## 16i. Disposition table (fix-induced check 2026-12-01 r127 vlb6) `[r127]`

Review `docs/dev/reviews/2026-12-01-r127-vlb6.md`; critic texts in its sibling directory. The
manager ruled every disposition (its "Manager rulings"): the saturation shortcut for COST-1+2, the
node key for SOUNDNESS-2, every other text fix as proposed, no further design round after rev 5.4,
and lb-budget's interim (refuse as today).

| finding | disposition | where in rev 5.4 |
|---|---|---|
| COST-1 + COST-2 (ruled: the shortcut) | FIX-NOW: a nontrivial followed-column component is saturated after Tarjan in time linear in its size, with the written argument (refused; no `lo`/`hi` read; `hs` exact) and its two dependencies; the in-component loop stays for the opaque columns only; "is not known" withdrawn; the worst case stated as reached for the opaque columns; gate 10(b)'s fifth family | REVISION 5.4, §6.2.1 (The iteration, Termination and cost), §6.2.6 gate 10(b), §6.2.9 V1, V6 |
| COST-1, opaque part | PLAN: the opaque `minw` in-component term joins K164 (the manager's row), fix shape Knuth's generalised Dijkstra; SV14 carries the critic's opaque-`minw` witness, SUSPECTED until built | §6.2.1, §6.2.7 SV14 |
| SOUNDNESS-1 | FIX-NOW: SV21's witness is `(?<=(x(?<=\2)))(b\1)y` (libpcre2 125 @6, run here; HEAD shape-5 @6, run here); all four readers moved; the old cell kept as a plain @0 row | §6.2.2 (Why at return), §6.2.5, §6.2.6 gate 7, §6.2.7 SV21 |
| SOUNDNESS-2 (ruled: node key) | FIX-NOW: the mark keyed by NODE; case 1 qualified; the mark named as a reader of the duplicate-number PLAN row, with its three cells | §6.2.2 (The mark, the invariant, case 1, the `(?|` rule), §6.2.9 V3 |
| SOUNDNESS-3 | FIX-NOW: the inline-descent clause in step 2 | §6.2.2 step 2, The mark |
| COST-3 | FIX-NOW: the whole walk iterative, frame kinds and fields, no cap, gate 10(a) as the stack witness | §6.2.2 (cost), §6.2.6 gate 10(a), §6.2.9 V3 |
| COST-4 (a-d) | FIX-NOW: 7 sites in `pcrec_cwmin` (16 in all, re-counted); the site-list sentence; O(D·N + R + C); the index array in `struct CallGraph` with `pcrec_callgraph_index` and its five callers | §6.2.1, §6.2.2 (cost), §6.2.9 V1 |
| COST-5 | FIX-NOW: per-column truncation direction in the one loop's comment; callgraph.c's `minw` round comment on V1's reader list | §6.2.1 (The iteration), §6.2.9 V1 |
| COST-6 | DOC + NOTED: the sibling named; the general form and unlocks (10)-(13) in G21's list | §6.2.1 (the family), §16f G21 |
| lb-budget (owner's, REQ-OPEN) | the interim stated: refuse as today, no new acceptance past libpcre2's budget; the cap's quantity handed to the manager | §6.2.2 (lb-budget), §6.2.6 gate 10(a) |
| Process change (watchdog for generated families) | ACCEPTED by the manager for the next skill-edit lane; applied here to gate 10(b)'s fifth family | §6.2.6 gate 10(b) |
