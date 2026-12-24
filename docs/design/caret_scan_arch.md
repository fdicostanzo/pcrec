# `^` on the ordinary scan: architecture note
STATUS: DRAFT, revision 2 (2026-12-23, lane caretarch2), answering review r329 (docs/dev/reviews/2026-12-23-r329-caretarch-arch.md); not re-checked yet
FORM: full   (trigger: 21 site-map rows, 12 of them changed; mechanisms added: one declared table, the scan-choice table; one context row; one fallback rung)
TREE: T = 2445eaca0c3335d18cd9cc05e3d5534e37322da8. Main was merged for this revision: both grep scripts print the same lines on the merged tree, line numbers aside, so T stays.
REQUIREMENTS: D228 (decisions.md @T); [ENG-ABS-CARET], [LINE-START-LOCATE], [MATCH-SPLIT] (plan.md @T); K199, K202, K238 (known_issues.md @T), K242, K243 (merged tree); docs/design/search_reread.md §5.2 @T
REGISTER READ: docs/dev/guide/architecture.md register @T, and the roadmap areas of docs/design/stream/roadmap.md @T

**The question.** Where does "`^` on only some branches takes a slower search than `\b` in the same place" live in
today's code, and what changes shape first so that `^` is searched like its relatives?

**The answer in short.**

1. **The owner's premise holds.** "There is no character before this position" is one more one-character look back:
   the set it asks about is *every character*. It is one new row of the context table. No state machine gets an arm for `^`.
   That includes the character-stepped machine, once the row's set there is every CHARACTER and not every byte (tried against libpcre2).
2. **What moves:** 54 corpus patterns in each encoding change their search. On ordinary text the median is 0.38 of today's instructions, and the
   quadratic texts of K199 and of `(?:^|b)[a-c]+\d` become linear. On the text that suits each pattern worst, the median is 1.26 times today and the largest 3.00.
3. **What stays is byte-identical, with no exception in the corpus:** start-pinned patterns (`^abc`), patterns with `\G`, and line
   starts on every branch (`(?m)^abc`). Only a pattern that the new table sends to the ordinary scan gets the new row at all.
4. **No pattern goes from the DFA to the VM by this feature.** Where the ordinary scan's machines do not fit, the pattern keeps the attempt scan.
5. **Two small remodels land first** (no byte moves), then the feature, U-A. The line-start part, U-B, is a later step with its own question to the owner.

"Attempt scan" is today's loop that tries one start position after another; "ordinary scan" is the one-pass search.
Commands `C-n`, `D-n` and probes `P-n` are at the end. All numbers are instruction counts from this box; nothing was timed.

**What revision 2 changed:** the row's set (F2); the table's scope, its input and its fallback row (F3, F5, F6, F14); "stays" now means
byte identity, and one remodel fell away because of it (F4, F25); every cost was measured again (F8, F32); the newline jump stays (F7); an off switch (F9).

## Goals served

- **Goal 1 (one home per question).** "Which scan does this pattern take?" is today a side effect of "does it hold a
  start anchor?" (`pcrec_bot_node`). They become two questions with one home each.
- **Goal 2 (build the general form).** `^` joins `\b`, `(?<!x)` and `(?<=\n)` in one table.
- **Goal 3 (no existing regex gets slower).** Served by the scan-choice table, whose first rows keep today's form.
- **Traded against:** the same gate, for the 54 patterns that move, on text full of matches or near-matches, and their object size
  (median 1.12 times in byte, 1.18 in utf8). The gate allows a slowdown the user can turn off, so the row gets a public switch. Put to the owner (`worst-text`).

## Requirements read

- D228: the general form is the point; losers keep today's route by a general rule, never a list; no build before the owner has seen the design.
- [LINE-START-LOCATE], from the owner's remark "couldn't this then be a search for "a" then check behind to see if line break? We do those".
- **Rulings this note crosses:**
  - D8 (left `^` on the attempt scan because the reverse machine had no form for it): its reason ends here; D8 is marked at landing.
  - D42.7 and D137 (this row's home and its place under [OPTLOOP]): kept. D66: its direction (optimize the core look-behind form, not `^`) stands; its dependency is void by D168 addendum 2.
  - D63: foresaw that the newline jump keeps `\G` patterns as customers after `^` moves. Followed (S11).
  - D156 (a search is a locate choice and a finish choice): the scan choice sits one step before the locate choice. D163: the split is a compound whose second part is the pattern with `^` neutralised; unchanged.
  - D161, D168, D221: facts about bytes before a span come from ONE producer, and which side to search is the kit's. See S9 and S12.
  - D195: a public switch for a mechanism that can be slower. D207: program text alone is not an `abi` step. D80: the spec moves with the feature.
  - D147: a search change is read with the kit's vector forms off and on. D210: SIMD is not offered as a cure. D225: the attempt engine stays as it is.
  - D191 addendum 2: the small refactors are listed in the briefing before a go: RM-1, RM-3, and later RM-4.
  - D203: K242 and K243 are bugs with their own fixes; neither waits for this feature. D212 addendum 1 (the hold) and addendum 4: D228 lifts the hold for `^` on the ordinary scan as far as the design; it does not lift it for [LINE-START-LOCATE].
- **REQ-OPEN `line-start-go`:** U-B carries [LINE-START-LOCATE], which starts on the owner's word. It is asked when U-B is ready. U-A does not depend on it.
- One premise was narrower than told: `(?:(?<![\s\S])|b)[a-c]+\d` takes the `landmark-walk` form of the ordinary scan, not its plain loop (P-1).
- **Vocabulary** (each grepped, C-1 to C-31, D-1 to D-11): start anchor, BOT node, context row, atom, boundary start, interior dead, attempt route, start pin,
  fit rung. "Scan choice" has no hit: it is the new table.

## Site map

| # | site | command | today | class | goal/rule |
|---|---|---|---|---|---|
| S1 | `pcrec_bot_node`, src/core/internal.h | C-1 | "is `\G`, or reads *no character before*"; asked by the route AND by the anchor questions | ACCESSOR: two questions, two names | One home per question |
| S2 | the fork in `compile_driver`, src/core/compile.c, on `pcrec_nfa_has_bot` | C-2 | any such node in the NFA sends the pattern to the attempt scan | CHAIN->TABLE: the scan-choice table | Decisions are declared tables |
| S3 | `ctx_rows[]`, src/ir/dfa.c, and the readers that assume two kinds of row | C-5, D-1 | two contributor rows; `CTXROW_` is read in the row enum, the entry comparison, the class test and the island's vectors | ROW `present`, plus those readers; and a statement of which machines take the row | Build the general form |
| S4 | `sides_of`, src/ir/dfa.c (`left_abs`, `up_abs`) | D-2 | "no character before" is the walk's own flag, false on a reverse machine; `up_abs` copies it there | SHARED: `sides_of` is the one home; where the machine has the row, its bit answers | One question, one primitive |
| S5 | readers of atom 0 as "an ordinary byte's" (`pcrec_dfa_interior_dead`, `dfa_gstart_dead`, `pcrec_dfa_needs_seed`, `pcrec_dfa_gseed_varies`, `pcrec_dfa_boundary_start`, `emit_attempt`'s targets; at least six) | C-8, C-9, D-3 | right on today's machines | AS-IS: no attempt machine takes the row, so none of them meets it | - |
| S6 | `cand_bound_bot_applies`, `emit_attempt`, src/gen/emit_dfa.c | C-11, C-15 | one attempt when S5 says dead | AS-IS; reached by S2's `pinned` row | Act through the row |
| S7 | `compound.c` conjunct A1 | C-20, D-6 | "the DFA was chosen, the plain form is the attempt route, its bound row is NAMED `all`, and LOCATE hands to NEXT" | ACCESSOR: asks the pattern's property | Act through the row (register row 2) |
| S8 | the split's start part, `PCREC_PB_ONE_ATTEMPT` | C-21, C-27 | asks for one attempt, answered by the attempt route's `attempt-gstart` row | AS-IS; S2 sends it to `pinned` | One table per slot |
| S9 | `unanch_start`, `pf_open`, `dfa_s0_cell`, src/gen/emit_dfa.c | C-16, C-17 | the skip to a candidate start opens in the START state, which a pattern with `(?m)^` never re-enters | WIDEN (U-B): "the state the scan is parked in" | A shape states the inputs it covers |
| S10 | `pick_skip_states` (kit site STAY) | C-19 | in the parked state a byte-by-byte loop, even where only ONE byte ends it | AS-IS here; the kit's U5 makes it a one-byte search | Facts to the kit, methods from it |
| S11 | `mline_find_of`, NEXT row `pred-memchr`, kit site MLINE | C-12 to C-14, D-8 | the attempt scan's own jump to a newline | AS-IS in this feature, U-B included: `(?m)^a\|\Gb` reads it and stays. K242's fix changes it first, on its own | No special case |
| S12 | `cc_entry` (C6), src/gen/known.c | C-24 | asks one entry state for the start and for the bytes; `(?m)^ERROR` has two, so it misses the `cover` form its look-behind spelling gets (P-1) | AS-IS; U-B's design decides | - |
| S13 | `analyses[]` row `attempt-look`; `island_excls[]` row `ix_start_anchor`, src/opt/select_engine.c | C-22, C-4 | a start anchor sends a look-behind product to the VM, and bars the character-stepped form, because both need the ordinary scan | ACCESSOR: `attempt-look` asks the table's tree-level bound, in U-A. `ix_start_anchor` stays as it is | One question, one primitive |
| S14 | FINISH row `verify-at`; `build_anchored_dfa` | C-26 | match-here has its own machine on the ordinary scan only (K238) | AS-IS: admits `^` as soon as S2 does | Act through the row |
| S15 | the "reverse machine meets no *absent before* test" invariant, src/ir/dfa.c; `start_pinned_assert_routing` | C-23, C-6 | assert that the ordinary scan never holds `^` | ACCESSOR: restated as "only a pattern the table sent there" | A check states a live fact |
| S16 | `CTX_PIN_START` readers (eight files and the definition) | C-31 | facts about widths, starts and ends | AS-IS: they read the tree, not the scan | - |
| S17 | the spec's scan stamps, region rules, options and listing | C-30 | say `^` is searched by attempts | text, in the feature's change (D80) | - |
| S18 | `fit_rungs[]`, src/core/compile.c | D-4 | rungs for a machine that does not fit; the last ones leave the DFA | ROW: "the moved pattern's machines do not fit: attempt scan", asked before any rung that leaves the DFA | Decisions are declared tables |
| S19 | what only the ordinary arm builds or reads: the reverse machine, scan edge, reverse-from-end form, `cover`, landmark walk, `never_matches`' pair proof (src/facts/kset.c) | D-5, D-7 | never met `^` | AS-IS; each needs a witness in U-A (below) | - |
| S20 | the option axes, the decision trace and the facts listing | C-30 | no way to see or deny the scan choice | ROW each: a public deny, a trace record, a listing row | Decisions are declared tables |
| S21 | tests that name these sites | D-8, D-9 | stamp witnesses, kit site manifest, sabotage rows | text, per unit, under "Remodels" | - |

`CAND_ROUTE_ATTEMPT` has 62 lines (C-10). They stay: the route survives for the table's first rows.

**S3, which machines take the row.** Only the machines of a pattern the table sent to the ordinary scan. Revision 1 gave the row to every machine;
that changed the C of nearly every start-pinned pattern, and used up one of the 16 context atoms on machines that gain nothing. With the rule above both are gone.

**S3, the set.** On a byte-stepped machine: every byte. On a character-stepped machine: every code point, and the two atoms of a byte that
decodes to none. With the set of every BYTE there, `^` holds after a non-ASCII character. `(*UCP)(?:^|a)\Bb` on bytes `c2a1 31 c3a9 61 c3a9 62`: the trial matched at (8,9), libpcre2 finds nothing.
Ten hand patterns, 35,814 questions: all ten wrong with the set of bytes, all ten right with the set of characters (P-11). So the stepped form needs
the right set, not an arm of its own. **U-A does not lift the refusal** (`ix_start_anchor`): the wider set is its own later unit, named under "The general form".

**S9 and S12, whose choice.** "Every start follows one of these bytes" is D168's per-offset record at offset -1; its "absent" part was left
unbuilt until a reader needs it, and U-B is that reader ([CTX-FACTS-NEG]). Whether to search the newline or the body is the kit's span choice
([LOOK-LOCATE], D221), not a pcrec rule. What is left to pcrec is S9: re-entering that search from the parked state. [START-D2B] (the pin is not seen through a call) limits `pinned` and is not cured here.

### The scan-choice table (S2), first match

Asked of the NFA. Every row but the first is about a pattern that HOLDS a start anchor (`^`, `\A`, `\G`, `(?m)^`) in its NFA.

| row | the property | scan | example | corpus, byte / utf8 |
|---|---|---|---|---|
| `no-anchor` | the NFA holds no start anchor | ordinary | `(?<=,)x`, `(?<![\s\S])abc`, `(?:\G){0}[a-z]+@x` | 4,491 / 4,556 |
| `gstart` | it holds a `\G` | attempt | `(?m)^a\|\Gb`, `\A\Gx` | 61 / 61 |
| `pinned` | every match begins at the start, or the caller asked for one attempt | one attempt | `^abc`, the split's start part | 333 / 335 |
| `line-start` | every start after the first follows ONE byte value | attempt, with its newline jump | `(?m)^abc`, `(?:\A\|(?<=\n)(?!\z))x` | 36 / 36 |
| `does-not-fit` | the ordinary scan's machines passed a limit (S18) | attempt | `^[ab]{14}a[ab]*c\|d` | 0 / 0 |
| `ordinary` | everything else | ordinary | `(?:^\|b)[a-c]+\d` | 95 / 96 |

- **The drill** (P-9): 6,520 corpus and realistic patterns, each compiled today and with the feature in. The remaining 1,504 / 1,436 never reach the fork (578 / 504 refused, the rest served elsewhere).
  **All 430 / 432 patterns on the three attempt rows are byte-identical**, as are all with no anchor.
- **The 95 / 96 on `ordinary`:** 54 / 54 change their search. 10 / 10 are proven-empty matchers that change only housekeeping (an unneeded `#include <string.h>`; in utf8 also how one function is
  declared). 31 / 32 are splits: 7 / 7 the same, 21 / 16 with only the `#include`, 3 / 9 changed inside, at the same cost (P-10). The three in byte are `a{0,4}\A`, `[a-c]*^a*`, `a{0,4}^`. The design decides whether the `#include` can be left out.
- **Engines.** K199's witness goes from the VM to the DFA; one more does in utf8. None goes the other way.
- **`pinned` reads the property** (the walk `pcrec_start_anchor`), not the fact: the fact is emptied by the test lever for the VM's bound (D-10), and that lever
  would then move the DFA's scan too. The walk may miss a pinned pattern; it never calls an unpinned one pinned (0 of 6,520, both encodings, in the review's run).
- **`line-start` is a walk over the pattern's leading factors.** It also covers the two spellings with a product look-ahead, `(?:\A|(?<=\n)(?!\z))x` and
  `(?m)(?:\A|(?<=\n)(?!\z))ERROR$`. A test for `(?m)^` alone misses both; the first then costs 8.01 times today on ordinary text.
- **Selection asks earlier,** before an NFA exists (S13). It needs a tree-level form of the same question that may say "attempt" too often and never too seldom. These are two readers, not one call.
- **Why pinned patterns stay.** Answering them from the match-here machine is right everywhere (0 different on 145 patterns in byte, 148 in utf8) but costs
  a median of 30 instructions more a call, and between 0.67 and 1.45 times per byte on a long match (P-6).

## The five questions of the brief

**(a) `\G`.** Yes: once `^` has moved, it is the main user of the attempt LOOP over positions. In the corpus 24 patterns (18 DFA, 6 VM) have `\G` on some
branches only; 28 more are `\G`-pinned, one attempt each (P-8). A non-zero start and find-all's next start need no attempt scan: the ordinary scan
already starts in a state picked by the byte before, as for `\b`.

**(b) `(?m)^` at the front.** The owner's idea works on most texts, and takes two general pieces, neither about `^` (P-12). 34 patterns, instructions against today:

| tried by hand | ordinary text: median | over 1.25 | largest | worst of all texts: median | over 1.25 | largest |
|---|---|---|---|---|---|---|
| the row + a one-byte jump to the newline while parked (S10) | 1.16 | 5 | 24.47 | 1.46 | 30 | 8.65 |
| the row + search for the body, then look one byte back (S9) | 1.15 | 12 | 30.53 | 1.44 | 28 | 5.34 |
| per pattern, the one better on ordinary text | 1.11 | 2 | 2.69 | 1.44 | 29 | 5.50 |

`(?m)^ERROR` falls to 0.77 of today on ordinary text by the owner's route. But with the better cure per pattern 24 of 34 are still more than 5 % dearer
there, and 33 of 34 on some text. **No rule found so far says which line-start patterns do not lose.** So `line-start` keeps today's scan, and
a pattern leaves the row only where U-B's rule shows no loss. K202's `(?m)^a[^q]*q$` therefore stays quadratic until then.

**(c) [OPT-ATTEMPT-SPLIT].** It was folded into [MATCH-SPLIT]. A start arm beside a FREE arm (`^x|y`) needs no split any more: one pass
serves both. A start arm beside an END arm (`^\s+|\s+$`) does. On the ordinary scan alone the shipped splits would get dearer by a median of about 11,500 times on a full find-all (P-3), so they stay splits.
*The size comparison the plan row asks for,* on its bench witness, the ModSecurity pattern: the object grows from 197,784 to 266,422 bytes, 1.35 times;
the split was recorded at 0.92 to 1.21. Its ordinary text costs a third of today (10.1 to 3.4 million instructions), its worst text 2.36 times. The ordinary scan
is still the better choice: one mechanism, which also cures K199 and K238. [MATCH-SPLIT] loses that witness for its trigger, which is restated at landing.

**(d) K238 and K199.** K238 is cured where the match-here machine fits: `(?:^|b)[a-c]+\d`, 64 KiB, 1,310,822 instructions to 103. It is NOT cured for the
ModSecurity pattern in utf8: that passes the emitted-size cap, drops the match-here machine, and still reads the subject (606,286 to 213,113 at 16 KiB). In byte it is cured (622,660 to 140).
K199 is cured for `^`: its own witness on a text of near-matches goes from 766,726,227 to 120 at 16 KiB. **It stays open for line starts and for `\G` on some branches:** `(?:\G|b)[a-c]+\d` costs 67 million at 4 KiB and
1,074 million at 16 KiB, before and after. Both issues are re-scoped at landing (P-13).

**(e) The population** is the table's last column. Of the 525 patterns in byte whose NFA holds a start anchor, about one in ten changes its search; of the 19 realistic ones, one. By the plan row's
own count, every position is attempted by 83 of 3,587 corpus DFA artifacts (2.3 %).
K199's witness and `^x|\n(?m:^)a$` become splits, because RM-3 asks the property. Right answers, and cheaper.

## Answers checked

Against libpcre2, which shares nothing with pcrec: a search from every start and a match-here at every position. **All 95 / 96 patterns on `ordinary`: 274,140 / 272,882
questions, 0 different** (P-11). The six corpus patterns refused today for `^` beside a Unicode word boundary were compiled with the refusal lifted and asked with the other moved ones: 96 patterns, 364,100 questions, 0 different.
Revision 1 left out what is refused today, so it could not see the wrong set.

## Register rows looked up

| register row | why it matches | outcome |
|---|---|---|
| 17 (`^` absorbed) | this feature | rides [ENG-ABS-CARET] at U-A; closes at U-B; its "deletes" narrows to the routing fork |
| 2 (engine identity by name) | `strcmp(..., "all")` in compound.c (at :247, the register says :210) | that conjunct RIDES FIRST (RM-3), all three of its engine reads; not carried in emit_dfa.c: no function edited there reads the engine |
| 19 (one first-row walker) | a new declared table, and compile.c's `fit_walk` is still a hand loop | RIDES FIRST with RM-1 if `fit_walk`'s label and deny filter fit the shared walker, else not carried for that reason; the new table uses the shared walker and ends in a row that cannot be denied |
| 52 (one "pure stay" question) | U-B touches the skip and the scan-edge pass | its remainder RIDES FIRST in U-B, with RM-4; not touched by U-A |
| 3 (refusal table) | `compile_driver` | not carried: its event is a new FORCE flag; this is a deny |
| 16 (A_BOL/A_EOL into A_CTX) | the mirror, "no character after" | not carried; its A_BOL half is already done at T, so the row is stale there |
| 1, 10, 54 | recover/finish acts, start offsets, recorded values | not carried: none is added |
| 21, 22 (resume; asking cadence) | S9 re-enters the skip at the parked state | not carried: 21 has a new member at U-B, which its design confirms; 22's event is the dense-hit feature |
| 53 (the end mark beside tags) | src/ir/dfa.c | noted deviation, other functions; not carried |
| 30, 6c (landmark move; emitters write back) | same files | noted deviations. 30: other functions. 6c: S18 reads machine limits, not emitted text, so no new back-flow |

Roadmap areas: **A-DFATOP** names [ENG-ABS-CARET] as a ride-along trigger. Its next step (the DFA top level as records, size L, after another step) is not carried: U-A adds no
top-level form, so nothing has to be undone. **A-ENTRY** (through [MATCH-SPLIT]): not carried, its retry rule is untouched. **H-COUNTS:** U-A re-pins the
manifests that count strategies. **H-SITES:** untouched, since MLINE stays. **H-ABI:** D207 governs (no step for program text); the hub's "every byte-moving change" is stale.

**Rows proposed,** in the register's columns:

| # | remodel | shape (rule) | where | event | size, gate | deletes | status |
|---|---|---|---|---|---|---|---|
| next | "Which scan" is one declared table | One home per question; Decisions are declared tables | compile.c, the fork on `pcrec_nfa_has_bot` | [ENG-ABS-CARET]'s build, else the next edit of that fork | S-M, no-mover | the fork's boolean | open |
| next | NOTED: line starts keep the attempt scan's own newline jump beside the ordinary scan's start skip | Build the general form; One question, one primitive | scan-choice row `line-start`; `mline_find_of`; kit site MLINE | U-B, for the patterns its rule shows do not lose | small: no new mechanism, today's path kept | the row `line-start`; the jump only when no `\G` pattern reads it | noted |

## Remodels that land first

Each moves no emitted byte, with byte identity over the corpus in both encodings as its gate, and lands without the feature. RM-1 and RM-3 were built together in a scratch
copy with the feature off: 0 of 6,520 patterns differ in either encoding (P-9).

- **RM-1, two questions and a table (S1, S2).** "Holds a start anchor" and "which scan" get separate names; the fork becomes the table, with one row "any start anchor" for the attempt scan at first.
  It is asked of the NFA: six patterns such as `(?:\G){0}[a-z]+@x` have the anchor in the tree and not in the NFA. The table and its walks live at or below the lowest layer that asks them (selection, src/opt), never in the driver. S13 is
  not in it: its two walks differ, and moving them changes which diagnostic a refused pattern gets. Size S-M. Deletes the fork's boolean. Binding checks: S1157, S3032, S306, S440.
- **RM-3, the split's admission (S7).** A1 asks: *the DFA was chosen; some but not every way to match passes `^`, `\A` or `\G`; the plain compile is not proven empty.* It is not about arms: `a{0,4}\A` is a split and has none.
  Without this the feature loses every such split with no error. Size S. Deletes the name-string admission. Witnesses: the 36 splits in byte and 37 in utf8, and as controls the proven-empty patterns (`a\Gb`, `ab\A`). Binding checks: tests/compound/declines.tsv (33 lines name A1) and `a1_reads[]`.
- **RM-2 of revision 1 is withdrawn.** It taught the readers of atom 0 about the new row. No attempt machine takes the row now, so they never meet it: `\A\Gx` compiles to today's bytes.

**The feature, U-A** (S3, S4, S13's `attempt-look`, S15, S18, S19, S20 and their text). S4 has no unit of its own: with no row to read, there is nothing to move.

- *Gate:* every pattern on `gstart`, `pinned`, `line-start` and `does-not-fit` is byte-identical, exceptions named one by one (today: none); no pattern goes from the DFA to the VM; the moved ones answer as libpcre2 does.
- *The switch (S20):* a public deny for the `ordinary` row's start-anchor patterns, which then keep today's scan (D195: it can be slower). The trace records the winning row; the listing prints it.
- *Binding checks:* S1160 (its text says no reverse machine meets `^`; that changes, so its verdict flips), S3794, S4193, S341, S4022, S4428, S71; S4413 and S223 stay, on the restated assertion.
- *Witnesses for S19:* `(?:^|b)[a-c]+\d` landmark walk, `(?:^|\b)foo` cover, `(?:^|,)x` handoff; `(?:^|b)[a-z]*x$` for the reverse-from-end form, which needs the split denied. The scan edge and the pair proof still need one each.

**RM-4, before U-B only (S9):** the accessor "the state the scan is parked in", which answers the start state on every machine at first. No-mover, S. Register row 52's remainder rides with it. Binding check: S4620.
**U-B** then widens that answer, uses the kit's one-byte step (U5), and takes from `line-start` only the patterns its rule shows do not lose. It needs `line-start-go`.
Binding checks if a pattern leaves the row: the `(?m)^ERROR` witnesses in tests/codegen. S9 also joins K242's class (an act that moves the start must test where it lands).

## The general form and its siblings

**General form of the row:** a one-character look back is a set and a truth table over {in the set, not in it, no character}. *No
character* is itself "not in the set of every character", so nothing stands outside the table. Members: `\b`, `\B`, `(?<=x)`, `(?<!x)`, `(?m)^`, `^`.
The mirror, "no character AFTER", still has its own mechanism (the end views, which carry `$`'s two positions too); it is not widened here.

**General form of the table:** a scan is chosen by which forms can HOST the pattern, then by which is cheapest. It is a sibling of the locate choice, one step earlier because it decides which machines are built.

**Unlocks,** each with its trigger:

- *Start anchors on the character-stepped form* (`^` on some branches beside a Unicode word boundary, six corpus patterns): the set of every character, as its own unit after U-A.
- *Start-PINNED patterns there* (`^\p{L}+`): not by this feature. `pinned` keeps them on the attempt scan, which the stepped form does not have. Trigger: its anchored entry lands (wide_class_arch.md).
- *A product look-behind beside a pinned `^`* (`^\w+(?<=ab)c`, on the VM before and after). A row above `pinned` for it was tried: it caught one corpus pattern, which `ordinary` already moves. Struck from U-A. Trigger: a corpus or bench pattern of that shape.
- *Other one-byte look-behinds at the front* (`(?<=,)x`): share S9 and S10 at U-B.

## Seams

| seam | writer | readers | facts down | facts up | new calls | could it be written as text and read back? |
|---|---|---|---|---|---|---|
| scan choice | the table, asked at the fork | driver, emitter, compound, listing | the row | none | driver and emitter ask downward | yes: the row's name |
| its tree-level bound | a walk beside the table | selection (S13) | "may take the attempt scan" | none | selection asks at its own layer or below | yes: one bit |
| `present` bit | src/ir/dfa.c | `sides_of` only | the atom | none | none | yes: a set in the machine's context list |
| does not fit | the driver's ladder (S18) | the table's row | one bit for the next attempt | none | none | yes: one bit |
| newline jump (MLINE) | pcrec, as today | the kit | unchanged | unchanged | none | yes, as today |
| parked state (U-B) | the machine | emitter's skip, scan-edge pass | the state | none | one accessor in src/ir | yes: a state number |
| one-byte exit (U-B) | pcrec, the stay set | kit site STAY | the set (already sent) | the verdict | none | yes: a byte set |

## What is deleted

- RM-1: the fork's boolean. RM-3: the name-string admission. U-A: `^`'s share of the `attempt-look` refusal; the premise of S15's two checks.
- U-B: from `line-start`, the patterns that do not lose; the row itself only if none is left.
- **Not deleted:** `emit_attempt`, the walk's own flag behind `left_abs` (it is still the attempt machine's answer), `mline_find_of`, `pred-memchr` and kit site MLINE (`(?m)^a|\Gb` and `\Ga|(?m)^b` use them), the split client, the island's refusal.

## What the design step must decide

1. (S2) `line-start`'s exact test, and whether an NFA question can replace the walk over leading factors.
2. (S18) The rung's place. The trial asked it before every rung that leaves the DFA and started the ladder again; the machines are then today's, byte for byte. Two limits lead there: machine states (`^[ab]{14}a[ab]*c|d`, `^\w{16}\d\w*:|d$`) and the
   context sets and atoms, 32 and 16 (`^z|(?<=[bdfhjlnp])1|(?<=[cdghklop])2|(?<=[efghmnop])3|(?<=[i-p])4`). **Under `--engine=dfa` no rung ran in the trial:** `^[ab]{14}a[ab]*c|d` is accepted today and was refused. It must fall back too.
3. (S18) The size cap: a pattern that newly reaches a size rung keeps the ordinary scan in the trial and loses its match-here machine (one corpus pattern in utf8, the ModSecurity one). Which is better, the smaller ordinary form or the attempt scan?
4. (S13) How far the tree-level bound may over-answer.
5. (S3) How "which machines take the row" is stated in the table. (S7) The unneeded `#include`.
6. (S20) The switch's name, by what the caller sees.
7. U-B only: (S9) what "parked" means when several states qualify (the trial took the state with the most staying bytes: a heuristic); (S12) whether two entry states with one future merge; the rule for leaving `line-start`.
8. **Standing question 1, regime:** every number here is instructions; the gate needs a timing, with the kit's vector forms off and on. The attempt scan jumps to a computed label and the ordinary scan loads from a table, so instructions may flatter either.
   **2, control:** answers are checked against libpcre2; costs against today's compiler, which is the thing compared. The stepped form's witnesses must have a non-ASCII character before the `^`.
   **3, what moves:** the generated bytes of the `ordinary` patterns, their stamps, the size log, the strategy pins; an `abi` step only if interface or scaffolding changes (D207).

**At landing, corrected elsewhere:** search_reread.md §5.2 and K202's text (they say this feature does nothing for K202; true for U-A, U-B could cure its line-start case); D8; K199 and K238 re-scoped; [MATCH-SPLIT]'s trigger.

## Found on the way (bugs, not part of the feature)

- **K242:** `(?m)^` can report a match that begins at a stray continuation byte (match_api.md §9.5¶1). Its fix comes first and does not wait for U-B: the jump it is in stays.
- **K243:** match-here on some splits reports a match that starts further on. Its own fix; this feature adds splits, so it should land first.
- **K199's witness gives up in utf8.** Today it returns `PCREC_ERR_FRAMES` at 2,304 bytes of `key=maad\n`; the trial and python `re` find the match.

## Open questions for the owner

- **`worst-text`: may patterns with `^` on only some branches change to the one-pass search, with a switch to go back?**
  - TODAY. For `(?:^|\s)foo(?:\s|$)` pcrec tries a match at every position, one after another. Most other patterns are searched in one pass over the text.
  - THE CHANGE. These patterns get the one-pass search too. Patterns that begin with `^` on every branch are not touched, not by one byte.
  - HOW MANY. 54 patterns of our test corpus and realistic list, about one in ten of those with `^`, `\A` or `\G`. One of them is realistic: the ModSecurity rule.
  - ORDINARY TEXT (256 KiB of our own documentation, all matches). The median pattern does 0.38 of today's work. Five of the 54 do more, at most 1.22 times. The ModSecurity rule does a third. A few patterns that today take time growing with the SQUARE of the text no longer do.
  - THE WORST TEXT FOR EACH PATTERN. This is where it loses. On text packed with matches or near-matches, of any length, the median pattern does 1.26 times today's work; 28 of 54 do more than 1.25 times, 9 more than twice, and the largest is 3.00 times
    (`\x00|^\s*$` on lines of blanks). EXAMPLE: the pattern above on a text that is nothing but `foo`s with blanks between does 2.52 times today's work; on the documentation it does an eighth.
  - SIZE. The compiled code grows by a median of 1.12 times, at most 1.62; for UTF-8 by 1.18, at most 2.05.
  - THE SWITCH. A public option keeps today's search for a pattern. Looking at a sample of the text would not choose for you: the loss depends on how dense the matches are.
  - WHY ASK. You said "a few percentage on rare forms was ok". This is more than a few percent, on a rare form, on texts full of matches.
  - LEANING: yes, with the switch, and a timing on the bench before it lands. These are counts of instructions, not times.
- **`line-start-go`** is not asked now. It comes when the line-start step is ready.

## Commands and probes

`docs/dev/lanes/caretarch_evidence/` = `E`, `docs/dev/lanes/caretarch2_evidence/` = `E2`; outputs are in each one's `results/`. `C-1` to `C-31`: `bash E/sites.sh TREE` (`sites.txt`). `D-1` to `D-11`: `sh E2/sites2.sh WORKTREE T` (`sites2.txt`).
Hits are lines, comments included. Sabotage rows by code range: `scripts/anchor_map.py` (`E2/results/anchors.txt`).
OLD is T built from `git archive`. NEW is OLD + `E2/feature_patch.py`, a scratch trial and not proposed code. ROW, ROW2 are revision 1's trials.

| probe | command | output |
|---|---|---|
| P-1 | the premise patterns and the look-behind spellings, `RX_DFA_SCAN` / `RX_DFA_MATCH` read from the C file (revision 1) | quoted above |
| P-3 | `E/two.py OLD ROW2 --class split [--enc utf8]` (revision 1) | `split_byte.txt`, `split_utf8.txt` |
| P-6 | `E/pinned.py OLD ROW2 [--enc utf8]`; `E/pinned_growth.c` (revision 1) | `pinned_*.txt` |
| P-8 | `E/gstart_forms.py E OLD DIR` (revision 1) | quoted above |
| P-9 | `E2/drill.py OLD NEW OUT.tsv --enc byte` / `utf8`; with `CARET_ROW=0` the remodels alone; the same files under PYTHONHASHSEED 1 and 2 | `drill_*.tsv`, `drill_*.txt`, `drill_remodels_only.txt` |
| P-10 | `E2/price.py OLD NEW DRILL ordinary OUT --skip-split`, summed by `E2/psum.py`; the largest ratio over ALL texts, texts in a fixed order; the changed splits apart | `price_*.tsv`, `price_*.txt`, `price_split_*.tsv` |
| P-11 | `E2/orc.py NEW ENC --file DRILL ordinary,does-not-fit`; with `CARET_ISL=1` (refusal lifted) or `CARET_ISL=bytes` (the set of bytes) and `(*UCP)` | `orc.txt`, `orc_ucp.txt`, `drill_ucp_open.tsv` |
| P-12 | `CARET_ALL=1 E2/price.py ... line-start OUT`, with `--jump`, or NEW + `E/park_patch.py` | `line_jump.tsv`, `line_park.tsv`, `line.txt` |
| P-13 | `E2/growth.py OLD NEW` | `growth.txt` |

Not run: any test suite on NEW; any timing. Revision 1's corpus run (37,445 cases pass) was on ROW2.

## Appendix: census of declared tables

`sh E2/tables.sh WORKTREE T` (`E2/results/tables.txt`): a floor, since it reads one line at a time. Classed against "which scan can host this pattern, and which is cheapest":

| class | tables |
|---|---|
| the form's own home | none: the fork is an `if` (S2) |
| same question, one step later | `cand_rows[]` (LOCATE, NEXT, FINISH and the other slots), `lmwalk_conj[]`, `cover_conj[]`, `revend_forms[]` |
| same question, engine or machine kind | `analyses[]`, `engine_answer_rows[]`, `island_excls[]`, `pf_admits[]` |
| read or extended here | `ctx_rows[]`, `fit_rungs[]`, `split_conj[]`, `a1_reads[]`, `AXIS_DESC[]`, `analyses[]` |
| read, unchanged | `build_kinds[]`, `decline_kinds[]`, `acc_admit[]`, `pflw_rows[]`, `st_whys[]`, `pcrec_look_rows[]`, `dfa_seeds[]`, `dfa_edges[]`, `dfa_reprs[]`, `dfa_views[]`, `dfa_accs[]`, `iter_retry_rows[]`, `stamp_rows[]`; the truth functions of ctxfn.def (10) |
| other decisions, no contact | the remaining row tables of src/core, src/facts, src/gen, src/opt, and all of memfn/src |
| data or text | Unicode, case and fold tables, the registry's construct rows, class bitmaps, encoding texts, dump word lists |

`DELEG_SITE`: 12 rows; MLINE and STAY are the two this note reads, neither changes in U-A. `MF_H_*`: 7 values (ADVANCE, ASSIGN, BOOL, ON_CAND, ON_DIFF, ON_MISS, RETURN), what a kit site does on a hit or a miss; none chooses a scan.
