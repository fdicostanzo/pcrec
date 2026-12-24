# `^` on the ordinary scan: architecture note
STATUS: DRAFT (lane caretarch, 2026-12-23)
FORM: full   (trigger: 17 site-map rows, 13 of them changed; mechanisms added: one declared table, the scan-choice table; one context row)
TREE: T = 2445eaca0c3335d18cd9cc05e3d5534e37322da8   REQUIREMENTS: D228 (decisions.md @T); [ENG-ABS-CARET], [LINE-START-LOCATE], [MATCH-SPLIT] (plan.md @T); K199, K202, K238 (known_issues.md @T); docs/design/search_reread.md §5.2 @T
REGISTER READ: docs/dev/guide/architecture.md register @T

**The question.** Where does "`^` on only some branches takes a slower search than `\b` in the same place" live in
today's code, and what changes shape first so that `^` is searched like its relatives?

**The answer in short.**

1. **The owner's premise holds.** "There is no character before this position" is one more one-character look back:
   the set it asks about is *every byte*. In a scratch copy it is ONE new row of the context table plus one changed
   read. No state machine gets a special arm for `^`.
2. **What it buys** (54 patterns of the test corpus and realistic list, whose search tries every position): on 256 KiB of
   ordinary text a median of about 0.4 of today's instructions; the quadratic texts of K199 and of `(?:^|b)[a-c]+\d` become
   linear; match-here stops at the first wrong byte (K238). On each pattern's own worst short text it costs a median of
   1.17 times today, 2.55 at most.
3. **Three groups must NOT simply move**, and each is named by a property, never by a list:
   - *start-pinned* (`^abc`): every match begins at the start. Stays on today's single attempt.
   - *start arm beside an end arm* (`^\s+|\s+$`): today a "split" that reads both ends and not the middle. Stays, and
     its admission question must be reworded FIRST, or it is lost silently: about 11,000 times dearer on 256 KiB.
   - *line start on every branch* (`(?m)^abc`): stays until the ordinary scan can jump to a newline; then it moves too.
4. **`\G` keeps the attempt scan** when it is on only some branches. So the attempt emitter is not deleted.
5. **[OPT-ATTEMPT-SPLIT] falls away only in part**: the "start arm beside a free arm" case does, the shipped split does not.

"Attempt scan" is today's loop that tries one start position after another; "ordinary scan" is the one-pass search.
Commands `C-n` and probes `P-n` are at the end. Instruction counts are from this box; no time is quoted.

## Goals served

- **Goal 1 (one home per question).** "Which scan does this pattern take?" is today a side effect of "does it hold a
  start anchor?" (`pcrec_bot_node`). They become two questions with one home each.
- **Goal 2 (build the general form).** `^` joins `\b`, `(?<!x)` and `(?<=\n)` in one table.
- **Goal 3 (no existing regex gets slower).** Served by the scan-choice table, whose first rows keep today's form where it wins.
- **Traded against:** the same gate, on short adversarial texts for the 54 patterns that move (point 2), and object size,
  a median of 1.12 times for them. Put to the owner below (`worst-text`).

## Requirements read

- D228: the general form is the point; losers keep today's route by a general rule, never a list; no build before the owner has seen the design.
- [LINE-START-LOCATE], from the owner's remark "couldn't this then be a search for "a" then check behind to see if line break? We do those".
- D66 (optimize the core look-behind form, not `^`), D42.7, D168, D203, D210 (SIMD is not the answer), D212 addendum 4 (the kit's stay-skip steps are out of the hold up to U5).
- **REQ-OPEN: none.** One premise was narrower than told: `(?:(?<![\s\S])|b)[a-c]+\d` takes the `landmark-walk` form of the
  ordinary scan, not its plain loop (P-1).
- **Vocabulary** (each grepped, C-1 to C-31): start anchor, BOT node, context row, atom, boundary start, interior dead, attempt route, start pin.
  "Scan choice" has no hit: it is the new table.

## Site map

| # | site | command | today | class | goal/rule |
|---|---|---|---|---|---|
| S1 | `pcrec_bot_node`, src/core/internal.h | C-1 | "is `\G`, or reads *no character before*"; asked by the route AND by the anchor questions | ACCESSOR: two questions, two names | One home per question |
| S2 | the fork in `compile_driver`, src/core/compile.c, on `pcrec_nfa_has_bot` | C-2 | any such node anywhere sends the pattern to the attempt scan | CHAIN->TABLE: the scan-choice table | Decisions are declared tables |
| S3 | `ctx_rows[]`, src/ir/dfa.c | C-5 | two contributor rows | ROW: `present`, its set every byte | Build the general form |
| S4 | the context arm of the closure, src/ir/dfa.c, `Sides.left_abs` | C-6, C-7 | "no character before" comes from a flag beside the table | SHARED: read from S3's row; the flag goes | One question, one primitive |
| S5 | `pcrec_dfa_interior_dead`, `dfa_gstart_dead` | C-8, C-9 | "every start after the first is dead", as a loop over ALL atoms, written twice | SHARED: "the atoms some byte maps to", once | One question, one primitive |
| S6 | `cand_bound_bot_applies`, `emit_attempt`, src/gen/emit_dfa.c | C-11, C-15 | one attempt when S5 says dead | AS-IS; reached by S2's `pinned` row | Act through the row |
| S7 | `compound.c` conjunct A1 | C-20 | "the plain form is the attempt route and its bound row is NAMED `all`" | ACCESSOR: "a start-pinned arm beside others" | Act through the row (register row 2) |
| S8 | the split's start part, `PCREC_PB_ONE_ATTEMPT` | C-21, C-27 | asks for one attempt, answered by the attempt route's `attempt-gstart` row | AS-IS; S2 must send it to `pinned` | One table per slot |
| S9 | `unanch_start`, `pf_open`, `dfa_s0_cell`, src/gen/emit_dfa.c | C-16, C-17 | the skip to a candidate start opens in the START state, which a pattern with `(?m)^` never re-enters | WIDEN: "the state the scan is parked in" | A shape states the inputs it covers |
| S10 | `pick_skip_states` (kit site STAY) | C-19 | in the parked state a byte-by-byte loop, even where only ONE byte ends it | AS-IS here; the kit's U5 makes it a one-byte search | Facts to the kit, methods from it |
| S11 | `mline_find_of`, NEXT row `pred-memchr`, kit site MLINE | C-12 to C-14 | the attempt scan's own jump to a newline | AS-IS until S9 and S10 land, then deleted | No special case |
| S12 | `cc_entry` (C6), src/gen/known.c | C-24 | asks one entry state for the start and for the bytes; `(?m)^ERROR` has two, so it misses the `cover` form its look-behind spelling gets (P-1) | AS-IS; the design decides | - |
| S13 | `island_excls[]` row `ix_start_anchor`; analysis row `attempt-look` | C-22, C-4 | a start anchor bars the character-stepped form, and sends a look-behind product to the VM, because both need the ordinary scan | ACCESSOR: ask S2, not S1 | One question, one primitive |
| S14 | FINISH row `verify-at`; `build_anchored_dfa` | C-26 | match-here has its own machine on the ordinary scan only (K238) | AS-IS: admits `^` as soon as S2 does | Act through the row |
| S15 | `start_pinned_assert_routing`; the "reverse machine met *absent before*" invariant | C-23, C-6 | assert that the ordinary scan never holds `^` | deleted or restated with S3 | A check states a live fact |
| S16 | `CTX_PIN_START` readers (eight files and the definition) | C-31 | facts about widths, starts and ends | AS-IS: they read the tree, not the scan | - |
| S17 | the spec's scan stamps and region rules | C-30 | say `^` is searched by attempts | text, in the feature's change (D80) | - |

`CAND_ROUTE_ATTEMPT` has 62 lines (C-10). They stay: the route survives for S2's first rows.

### The scan-choice table (S2), first match

| row | the property | scan | who |
|---|---|---|---|
| `gstart` | a `\G` outside every lookaround body | attempt | today's behaviour |
| `pinned` | every match begins at the start, or the caller asked for one attempt | one attempt | `^abc`, the split's start part |
| `line-start` | every start after the first follows ONE byte value | attempt with its newline jump | `(?m)^abc`; the row is deleted when S9 and S10 land |
| `ordinary` | everything else | ordinary | `(?:^\|b)[a-c]+\d` and all patterns without a start anchor |

- **`pinned` is known before any machine is built.** The tree fact `pcrec_fact_start_anchor` and the finished machine
  agree on all 416 attempt patterns asked, 325 pinned and 91 not (P-7).
- **Why pinned patterns stay.** Answering them from the match-here machine is right everywhere (0 different on 145
  patterns in byte, 148 in utf8) but costs a median of 30 instructions more a call, and between 0.67 and 1.45 times per byte on a long
  match (P-6). That fails "no existing regex gets slower" on a very common form, and the attempt emitter must live for `\G` anyway.

## The five questions of the brief

**(a) `\G`.** Yes: the only user of the attempt LOOP over positions. In the corpus 24 patterns (18 DFA, 6 VM) have `\G` on some
branches only; 28 more are `\G`-pinned, one attempt each (P-8). A non-zero start and find-all's next start need no attempt scan: the ordinary scan
already starts in a state picked by the byte before, as for `\b`. The single attempt also serves `pinned`. What can go
is under "What is deleted".

**(b) `(?m)^` at the front.** The owner's idea works, and it takes two general pieces, neither about `^` (P-4, P-5). 34 patterns,
256 KiB of text, instructions against today:

| tried by hand | median | over 1.25 times | over 4 times |
|---|---|---|---|
| the new row alone | 14.8 | 30 | 28 |
| + one-byte jump to the newline while parked (S10) | 1.16 | 5 | 2 |
| + search for the body, then look one byte back (S9) | 1.15 | 12 | 5 |
| the better of the two, per pattern | 1.11 | 2 | 0 |

`(?m)^ERROR` falls to 0.77 of today by the owner's route. The worst left is `(?m)^[^c]*`, 2.7 times. K202's `(?m)^a[^q]*q$`
at 64 KiB falls from 8.6 billion instructions to 0.8 million with the row alone.

**(c) [OPT-ATTEMPT-SPLIT].** It was folded into [MATCH-SPLIT]. A start arm beside a FREE arm (`^x|y`) needs no split any more: one pass
serves both. A start arm beside an END arm (`^\s+|\s+$`) does: 31 corpus patterns ship that way, and on the ordinary
scan every one gets dearer, a median of 11,500 times on a full find-all (P-3). [MATCH-SPLIT]'s parked remainder shrinks accordingly.

**(d) K238.** Cured for these patterns by S2 and S3 themselves: they get a match-here machine like any other
(`(?:^|b)[a-c]+\d`, 16 KiB: 327,782 instructions to 103). It is NOT wide_class_arch.md's S14 unit. Both reach the
same FINISH row, but S14 builds match-here for the character-stepped form. `\G` on some branches and `line-start` keep K238 until they move.

**(e) The population** (P-2; corpus plus realistic patterns with `^` or `\A`; byte encoding, 1,048 patterns):

| group | patterns | realistic ones | under the table above |
|---|---|---|---|
| start-pinned | 326 | 18 | stay |
| tries every position | 54 | 1 | **move** |
| line start on every branch | 36 | 0 | stay, then move |
| split | 31 | 0 | stay |
| takes no attempt scan today | 508 | - | untouched |
| refused today | 93 | - | untouched |

Two of the 36 line-start patterns also hold `\G` and stay for that reason. Of 5,723 patterns with no start anchor, none changes a byte (P-2).
One pattern that is on the VM today, K199's own witness, moves to the DFA; none goes the other way.
**The 15 that "fell to the VM"** in the first study fell by its spelling: it wrote `(?!\z)`, which is not a one-character
look-ahead, so `pcrec_look_rows[]` has no DFA row for it. The table's own `(?m)^` row is unaffected: no site needs a change.

## Register rows looked up

| register row | why it matches | outcome |
|---|---|---|
| 17 (`^` absorbed) | this feature | closes at landing |
| 2 (engine identity by name) | `strcmp(..., "all")` in compound.c | its compound.c slice RIDES FIRST (RM-3); the rest not carried: other files |
| 52 (one "pure stay" question) | S9 changes `dfa_s0_reentered`, `cand_from_escapes`' caller and `pick_skip_states`' argument | rides with the S9 unit, not before |
| 1 (rows carry their act) | no new recover or finish act | not carried |
| 10 (signed start offsets) | the look one byte back is a seed read, not a wider window | not carried |
| 21, 22 (resume; asking cadence) | S9 re-enters the skip at the parked state: a member of 21's question, not a new form | not carried; the design confirms |
| 54 (recorded-value column) | no analysis row gains a recorded value | not carried |

Noted deviations: 6c (emitters write back to the planner) is on the same files; no new back-flow is added. Search run:
the register for each file in the site map and for "deviation".

**Row proposed:** "Which scan: one table" | One home per question; Decisions are declared tables | `compile_driver`'s fork | this feature | S, no-mover | the fork's boolean.

## Remodels that land first

Each is meant to move no emitted byte, with byte identity over the corpus in both encodings as its gate, and each lands without the feature.

- **RM-1, two questions and a table (S1, S2, S13).** "Holds a start anchor" and "which scan" get separate names; the fork
  becomes the table, whose third row at first reads "any start anchor". Size S-M. Deletes: the fork's boolean.
- **RM-2, one meaning of "a start after the first" (S5).** Both loops ask only atoms that a byte maps to. Needed first: with S3's
  row, atom 0 means "no character", and today's loops then refuse `\A\Gx` with an internal error (found by the trial). "Skip atom
  0" is NOT the fix: without the row atom 0 is an ordinary byte's, and that version miscompiled `\Ga`. Size S.
- **RM-3, the split's admission (S7).** A1 asks the pattern's property, not the route's name. Without it the split vanishes with no
  error, since a failing conjunct just ends the row. Size S. Its witness list is the 31 patterns.

Then the feature, in two units: **U-A** the `present` row and the `ordinary` row for `^` (S3, S4, S15); **U-B** the parked-state
start skip and the one-byte jump (S9, S10), after which the `line-start` row goes. U-B waits for the kit's U5; U-A does not.

## The general form and its siblings

**General form:** a one-character look back is a set and a truth table over {in the set, not in it, no character}. *No
character* is itself "not in the set of every byte", so nothing stands outside the table. Members: `\b`, `\B`, `(?<=x)`, `(?<!x)`, `(?m)^`, `^`.
The mirror, "no character AFTER", still has its own mechanism (the end views); it is not widened here, since end views carry `$`'s two positions too.

Planned rows that fit: a look-behind product beside `^` (today the VM, `attempt-look`); the character-stepped form with a start
anchor, `^\p{L}+` (wide_class_arch.md's unlock).
**Unlocks:** K199 and K238 for these patterns at U-A; K202's line-start case at U-B; other one-byte look-behinds at the
front, `(?<=,)x`, share S9 and S10. S9 is not specific to `^`.

## Seams

| seam | writer | readers | facts down | facts up | new calls | text round trip |
|---|---|---|---|---|---|---|
| scan choice | the driver, from S2's table | selection (S13), driver, emitter, compound | the row | none | selection asks the table (driver layer, downward) | none |
| `present` bit | src/ir/dfa.c | the closure only | the atom | none | none | none |
| parked state | the machine | emitter's skip, scan-edge pass | the state | none | one accessor in src/ir | none |
| one-byte exit | pcrec, the stay set | kit site STAY | the set (already sent) | the verdict | none | none |

## What is deleted

- RM-1/U-A: `Sides.left_abs`, the reverse-machine invariant, `start_pinned_assert_routing`'s premise, and `^`'s share of the island and `attempt-look` refusals.
- RM-3: the name-string admission.
- U-B: the `line-start` row, `mline_find_of`, NEXT row `pred-memchr`, kit site MLINE.
- **Not deleted:** `emit_attempt` (for `\G` and the single attempt), the split client, BOUND rows `bot` and `attempt-gstart`.

## What the design step must decide

1. (S2) The table's input for the VM's DFA pre-check, whose machine may be a simplified one: ask the tree or the NFA. 199 of the 447 patterns that take an attempt scan today are such.
2. (S2) `line-start`'s test before a machine exists; today's is read off the finished machine.
3. (S9) The definition of "parked" when several states qualify, and its agreement with the scan-edge pass. The trial took the
   state with the most staying bytes: a heuristic, not a proof.
4. (S12) Whether two entry states with one future should merge, giving `(?m)^ERROR` the `cover` form.
5. (S3) One more set per machine against `PCREC_MAX_CTX_SETS`: does any pattern now pass the limit? None did here.
6. (S9 against S10) Which of the two cures a pattern gets, chosen by a rule stated before the timing.
7. The answer change in ill-formed UTF-8, next section: its spec sentence and tests.
8. **Standing question 1, regime:** every number here is instructions; the gate needs a timing. The attempt scan uses computed jumps and the ordinary scan table loads, so instructions may flatter either.
   **2, control:** answers were compared with today's artifact, which is not independent; the corpus run is checked against stored oracle answers.
   **3, what moves:** generated bytes of the 54, their stamps, the size log; an abi event only if scaffolding changes (D207).

## Found on the way (bugs, not part of the feature)

- **Today's `(?m)^` breaks match_api.md §9.5¶1.** With `-e utf8` on `61 0a a9` from 1 it reports `(2,2)`, a match beginning
  at a stray continuation byte. `(?<=\n)` and the prototype do not. Needs a known-issue entry; U-B fixes it.
- **K199's witness gives up in utf8.** Today it returns `PCREC_ERR_FRAMES` at 2,304 bytes of `key=maad\n`; the prototype and python `re` find the match.

## Open questions for the owner

- **`worst-text`.** TODAY: patterns like `(?:^|b)foo` are tried at each position. The new scan is about 2.5 times cheaper on ordinary text and removes the
  quadratic cases, but on a short text built to be worst for one pattern it can cost up to 2.55 times more (median 1.17). Is
  that inside "a few percent on rare forms"? It is more than a few percent, on 54 of the 1,048 patterns with `^`.
  LEANING: accept, with a timing on the bench first; the gain includes the worst texts that matter, the quadratic ones.

## Commands and probes

`docs/dev/lanes/caretarch_evidence/` = `E`. `C-1` to `C-31`: `bash E/sites.sh TREE` (output `E/results/sites.txt`; hits are lines, comments included, so they are upper bounds for uses).
OLD is T built from `git archive`; ROW is OLD + `E/row_patch.py`; ROW2 is ROW + `E/park_patch.py` + `E/interior_patch.py`. All are scratch copies.

| probe | command | output in `E/results/` |
|---|---|---|
| P-1 | the five premise patterns and the look-behind spellings, `RX_DFA_SCAN` / `RX_DFA_MATCH` read from the C file | quoted above |
| P-2 | `E/two.py OLD ROW [--enc utf8]`; `E/forms.py OLD ROW`; `E/two.py OLD ROW --rest 0/1`; `E/sum.py FILE` | `two_byte.txt`, `two_utf8.txt`, `forms_byte.txt`, `rest_byte.txt` |
| P-3 | `E/two.py OLD ROW2 --class split [--enc utf8]` | `split_byte.txt`, `split_utf8.txt` |
| P-4 | `E/two.py OLD ROW --class line --jump` | `line_jump.txt` |
| P-5 | `E/two.py OLD ROW2 --class line` (and `some`) | `park_line.txt`, `park_some.txt` |
| P-6 | `E/pinned.py OLD ROW2 [--enc utf8]`; `E/pinned_growth.c` | `pinned_byte.txt`, `pinned_utf8.txt`, `pinned_growth.txt` |
| P-7 | `E/pin_fact.py E DBG OUT`, DBG = OLD printing both answers in `emit_attempt` | `pin_fact.txt` |
| P-8 | `E/gstart_forms.py E OLD DIR` | quoted above |
| corpus | `tests/harness/run.sh` on ROW2 over tests/assertions, tests/base, tests/lookaround: 37,445 cases pass, 0 fail (stored oracle answers) | `corpus_row2.txt` |
| growth | `E/growth.sh OLD ROW DIR` | `growth.txt` |
