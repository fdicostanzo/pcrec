# fixes: critic round u7span2 (r270)

## Status by id

F2 FIXED : "Checker identity" keys on (owning node, operand index); true of nfa.c:868 (`chk_find` keys on the node today). The other readers of the entry (`checker_build` dfamemo.c:332-336, `look_lb_pass` :447, product_check.c:960) fall under U7a item 1 or are skipped.
F3 FIXED : "the memo bypass ... must stay" agrees with dfamemo.c:142 (`nstate_same` ignores `chk`) and :486; U7c tests for no `memo=hit`.
F4 PARTLY : `prod_open` (dfa.c:1689-1691) and the "already right" rows are true, but the table misses dfa.c:3754, the other test that must decide about a third side (FIXES-3).
F5 FIXED : the survey runs before engine selection (atomic.c, compile.c's pass order); `fst_row` widens for a transparent kind with its own text, as the text says; the witness is a U7b plant.
F12 PARTLY : the ladder table's readers are complete and one accessor returning false is safe for each (see held); the code-byte cap, `-fprefilter`, `--emit-ir`, one wrong cell and the island's noun are missing (FIXES-1, -2, -5).
F13 PARTLY : the row is stated and its counts reproduce, but only for a program ending in `\z`; whether the row runs at all depends on an unnamed line (FIXES-3); checkers.md 3.4 still says the opposite (FIXES-8).
F14 FIXED : one START and one TEST per node; checkers.md still describes one pair per entry (FIXES-8).
F15 PARTLY : the table exists; two of its five bounds are false (FIXES-6).
F20 FIXED : the machine list matches the build sites (dfamemo.c:70-93); the attempt limit is right as a number but is not the limit met first (FIXES-1).
F24 FIXED : "after the tree hooks and before `pcrec_altcls`" is a real slot (compile.c, hooks then `pcrec_callout_sites` then `pcrec_altcls`); the reasons against the other slots hold. The tree CHECK beside it cannot decide row 3 (FIXES-4).
F26 FIXED : counts are pinned, not the file; the listed functions match the sabotage anchors in the kit's map.
F27 FIXED : the review list replaces the switch dump. "165 in 28 files" has no command; my greps give 163 to 168, 28 files.
F28 FIXED : stated as a later condition with the one-source rule.
F32 FIXED : his 2026-12-15 words are exact (from_main.md M-21) and only time and spelling are asked.
F33 PARTLY : operand-world is cited, but both quotations are cut (FIXES-7).
F34 PARTLY : S6, S7, S8, S14, S32 added and the register rows answered; S27 is missing (FIXES-9).
F35 PARTLY : the U7 row, 7.5 and U9 are repaired; 3.4, 3.10 and one cell of the U7 row still disagree (FIXES-8).
F36 PARTLY : tuning.md 2.32 is in U7d and the pages are listed; the list is incomplete (FIXES-9).
F37 FIXED : agrees with D193 addendum 3 (`a =~ /Y/` = any Y any).
F38 PARTLY : beneficiaries, the full 2026-12-05 remark, the first/last-set wording and the one-pass sentence are done; a record's text is again quoted unmarked, under row 6 (FIXES-7).

## Findings

### FIXES-1  The limits table omits the 500,000 emitted-CODE-byte cap, and that cap, not "10,000 states", stops the attempt machine
CONFIRMED.  Severity: size.  Effort: S.  Unit: U7d.  From: F12, F20.
Where: span_row.md "Size and limits", rows "states, attempt machine" and "emitted C source"; src/core/compile.c:3759, :3885-3908; limits.def:190.
Evidence: `cap_code` (PCREC_MAX_VM_EMIT_CODE_BYTES, 500,000) is tested on every artifact, DFA included, whatever its name says. `pcrec --features all --engine=dfa '^(?:a|b)*a(?:a|b){11}c'`: attempt machine 4,097 states, refused "690886 bytes of emitted code (limit 500000) ... try --unroll=1, or raise --max-emit-code-bytes". `{10}`: 2,049 states, builds. That is about 170 code bytes a state, so with `^` outside the span the refusal comes near 3,000 states at 4 classes. `--max-dfa-states-goto=N`, the table's only advice, does not help there. The table twin without `^` builds at 4,097 states. grep: "emit-code" and "500,000" have no hit in span_row.md.
Two smaller gaps in the same table: (a) the context-set and context-atom caps (32 and 16, dfa.c `refuse_list`, reachable with `\b` or one-character lookarounds BESIDE an `&`) have no row; (b) the 2,000,000-entry cap has no message of its own: dfa.c:3792 turns it into a lower state limit (2,000,000 / classes), so above 62 classes the drafted fixed text "needs more than 32000 DFA states" would be false.
Fix: add rows for `--max-emit-code-bytes` (its text also carries `--unroll=1`) and for the context caps; print the limit actually crossed; one refusal test with `^` before the span.

### FIXES-2  Three ways to be told "--engine=vm" for an `&` are not in the list of sites, and one table cell calls such a text right
CONFIRMED (sites read, texts run on plain patterns).  Severity: design.  Effort: S.  Unit: U7b/U7d.  From: F12.
Where: span_row.md "What the first build refuses" and "How a limit must reach the user".
Evidence:
- `-fprefilter`: selection picks the DFA, then select_engine.c:1247-1252 refuses. `pcrec -fprefilter 'a+b'` prints "... (pass --engine=vm, or drop -fprefilter)". With an `&`, `--engine=vm` is row 12's refusal. With a lookaround beside the `&`, `-fprefilter` makes the lookaround's row yield, so row 11 blames the lookaround and never the flag.
- `--emit-ir`: compile.c:3626-3663. `pcrec --emit-ir 'a+b'` prints "... nothing in it needs the VM. Pass --engine=vm for the VM program". The island already has its own arm there for exactly this reason (r231 F3); an `&` needs one too.
- `refuse_k7` (dfa.c:327): "try --engine=vm, or raise with --max-subset-elems". The limits table says of subset elements "today's text, which is right"; the ladder table lists `refuse_k7` among the wrong-advice sites. Only the automatic-route text (`refuse_auto`) is right.
U7d's test is "one test per limit, checked for both wrong advices", so the first two would ship unseen.
Fix: add both options to the refusal table (or to row 12) and to the site table; correct the subset-elements cell; make the plant's check a grep for "--engine=vm" over every refusal of a program with an `&`.

### FIXES-3  The end-of-subject row depends on a reader nobody names: dfa.c:3754, which decides whether an end view exists
CONFIRMED by a prototype run.  Severity: size.  Effort: S.  Unit: U7c.  From: F13, F4, F17.
Where: span_row.md "The rows" (end of subject), "Which code asks the wrong question", "Pins"; src/ir/dfa.c:3754-3756 (`side == CHK_UPCOMING` sets `has_end`).
Evidence: a checker node makes the `pos == n` view live only when its side is UPCOMING. With a third side for spans the test is false, so the end-of-subject row runs only when something else (`\z`, `(?m)$`, a lookahead) creates the view. The natural repair, letting a span set `has_end` because its row speaks about the end, grows every span machine. Copy of r266's prototype with only that line changed (SPAN_END=1; 303,813 cases, 0 wrong either way), search built/minimized:

| program | line as today | span sets `has_end` |
|---|---|---|
| `(a+ & (aa)*)b` (U7c's pin) | 5/4 | 6/5 |
| `^([ab]+ & ~/.*ab/)` | 3 minimized | 6 |
| `([ab]+ & ~/.*ab/)$` | 10/8 | 21/17 |
| `(?:([ab]+ & ~/.*ab/)c)+` | 8/6 | 21/8 |
| `([ab]+ & ~/.*ab/)\z` | 15/4 | 15/4 |

So "the row is kept: one walk, a smaller emitted table" is true for the `\z` case it was measured on; elsewhere the row is unreached or makes the machine larger. The first pin holds under one of the two readings only.
Fix: add dfa.c:3754 to the table: "leave: a span does not ask for the end view", and say the row runs only where another construct has asked for it.

### FIXES-4  Row 3 cannot be decided in the tree check: the tree does not record an inline `(?i)`
CONFIRMED.  Severity: answer.  Effort: S.  Unit: U7b.  From: new (F9's fix).
Where: span_row.md refusal table row 3, "decided in: the tree check"; src/parse/parse.c (the fold, D23); src/core/internal.h:2966 ("UNRECORDED until U8's writer").
Evidence: case is folded into each class while parsing. No class node keeps the flag; only backreferences and variables have a `caseless` field. After parsing, `(?i)${/[abAB]{2}/ & ~/ab/}` is the tree of `[abAB]{2} & ~[aA][bB]`, the same tree as when `(?i)` is written inside each operand, which row 3's own message recommends and the text admits. A tree check can see only the whole-pattern option (PCREC_CASELESS). It would therefore pass the inline form and answer "no match" on `ab`, where core.md:2567 says it holds.
Fix: move row 3 to "the writer" (like row 1), which knows the flag in force where it meets the `&`; or have the writer record it on the `A_BOOL`. State it as a duty of every writer, U7e included.

### FIXES-5  An `&` beside a Unicode word boundary is refused today's way, with a message about a lookaround the program does not have
CONFIRMED (code; text run with a lookaround).  Severity: design.  Effort: S.  Unit: U7a/U7b.  From: F12, F34.
Where: span_row.md ladder table, `ix_product` row; refusal table (no row); src/opt/select_engine.c:460, :477-485, :640.
Evidence: the site table sends `ix_product` to the accessor "bears any checker". Under `-e utf8`, `(*UCP)\b${A & B}` then prints ISLAND_PRODUCT_WHY: "a lookaround beside a word boundary over the Unicode word set is not supported yet; restrict the word set with (?aW)" (run with `(*UCP)\b\w+(?=ab)`). The advice works, the noun is wrong, and none of rows 1-13 covers the case: it is not a VM need, so row 11 does not match. Also `ix_product` returns a NODE, whose `reg_at` becomes the printed offset, so a yes/no accessor does not serve it. The text never says who records that a span is present, though three sites read it.
Fix: one refusal row and an exclusion row with its own noun; define the record (the attempt's earliest `A_BOOL`, a sibling of `Ctx.product`, written by the resolver) and derive both accessors and the `fit_sel1_eligible` conjunct from it.

### FIXES-6  Two of the five bounds are false
CONFIRMED.  Severity: doc.  Effort: S.  Unit: text.  From: F15.
Where: span_row.md "Bounds".
Evidence:
- "product states: up to the left operand's subsets times the product of the checkers' states". The document's own Size table refutes it: `/.*/ & /a.{13}/` builds 8,193 search states, while `cells.py '.*' 'a.{13}'` shows the anchored machine at 15 and a left operand `.*` with a handful of subsets. One DFA state is an ordered LIST of (NFA state, joint checker state) threads, one per live start, so the bound is exponential in (left positions x joint states). `a.{6}`, `{9}`, `{13}`: 65, 513, 8,193.
- "resolver: O(n), a loop body visited twice". The model's resolver recomputes a body's contents at every level: nested loops with 31, 61, 121, 241 nodes cost 475, 1,850, 7,300, 29,000 visits (quadratic). A C resolver that really visits each loop body twice costs 2^depth, and groups may nest 250 deep.
What stops the first (states, entries) is named correctly.
Fix: state the exponential bound; require the resolver to compute each node's contents once, bottom-up, and store it.

### FIXES-7  The two quotations under row 6 are cut where the cut matters
CONFIRMED.  Severity: doc.  Effort: S.  Unit: text.  From: F33, F38.
Where: span_row.md, "Row 6 is one refusal for two situations".
Evidence (COND-FAMILY.md, operand-context and the zero-place entry; core.md operand-world):
- Quoted: "ANY piece that MIGHT look outside the matched text is a COMPILE ERROR". The record's sentence begins "**in a filter operand**, ANY piece ...". The cut turns a rule about filters into a rule about both operands, just before the text says the left operand is open. It is also the RECORD's wording, not marked as such, which F38 asked for; his words are "any piece that might look outside is a compiler error".
- Quoted: "There is no outside subject ... That's its whole world". The dots remove "(unless we allow context, etc)", his own exception, and the part that bears on this row's "later" column.
Fix: restore both; mark the first as the record's text.

### FIXES-8  checkers.md still contradicts span_row.md in four places outside the section that defers to it
CONFIRMED.  Severity: doc.  Effort: S.  Unit: text.  From: F35, F13, F34.
Where: docs/design/checkers/checkers.md. The "it wins" note is in 1.3 and covers "the rest of this section" only.
Evidence:
- 3.4 (lifetime paragraph): "the END view resolves only non-span obligations", and the resolution table keeps a span-pending member in "any other" state. span_row.md's end-of-subject row resolves it. This difference is not in 1.3's list of points either.
- 3.4's table and lifetime paragraph, and 3.10's admission row (line 569: host anchors "lowered to `N_CHK` members"), still describe the host `^` member that the resolver removes.
- The U7 unit row still lists "S19 rules under [FACT-READS] and register rows 4/23" as U7's content; Part 8's rows, edited in the same change, say 4 and 23 are DECLINED at U7, and facts come from the left operand alone.
- 3.1 and 3.4 have a START/TEST pair for one list entry; span_row.md has one pair per node for a LIST of filters. `NState.chk` holds one index, so the node must name a range, which neither file says.
Fix: put the "it wins" sentence at 3.4 and 3.10 too, add the end row and the one-pair-per-node form to the list, and strike the two items from the U7 row.

### FIXES-9  The contract-page list and the architecture site list each miss entries that this design makes false or changes
CONFIRMED by grep.  Severity: doc.  Effort: S.  Unit: text (U7e).  From: F36, F34.
Where: span_row.md "U7e's pages" and "Architecture note"; checkers_arch.md's revision note.
Evidence, sentences that stop being true once an `&` can be written:
- limits.md 3.3.3 para 1 (under auto, an overflow falls back to the VM) and 3.9 para 4 ("`--engine=auto` compiles the pattern on the VM"); 3.3.4a para 2 (any limit declines the lookaround DFA), beside the para 1 already named.
- tuning.md 2.5 para 2 (`-fprefilter`), 2.11 (engine route and its retry), 2.57 (the lookaround deny).
- ir_listing.md 1 para 3 (a DFA artifact's refusal names `--engine=vm`) and cli.md 2.10 (`--emit-ir`).
- `--count-groups`: compile.c's describe stop returns before engine selection and rests on a written proof that nothing after it refuses a pattern on that route. Rows 9 and 11 refuse there, so a count would be given for a program the compile refuses.
Architecture: the text says "nothing outside the map" and lists S1-S3, S6-S9, S12, S14, S19-S21, S32. Its own ladder table changes `ix_product`, which is S27 (the island); S27 is missing in both files.
Fix: add the pages and S27; name the describe stop as a U7e item.

## PROBED-AND-HELD

- **One accessor returning "false when a span is present".** Every reader traced: `look_cells_charge` (still counts for the trace, never declines), `look_lb_pass`'s gate (skipped), `fit_decline_product_applies` (never fires), the trace invariant at compile.c:3231 (can only become easier to satisfy). `attempt-look` reads `first_lb` directly and `look-declined` reads its carried text, so neither moves. `refuse_look_cells` is then unreachable, as stated.
- **The ladder.** With `fit_sel1_eligible` false, `sel1-collapse`, `sel1-drop` and `decline-dfa-size` are all off. The remaining DFA size rows only drop optional parts and end in `refuse`. `unroll-rescue`, the collapse, handoff, prefilter and VM-island rows need a VM artifact. No path to the VM is left.
- The automatic-route element budget refuses with its own text, which names no VM.
- End-marked and landmark builds decline before building (`revend_build_one` tests `erased` first).
- Row order 9, 10, 11 agrees with `island_refuse`'s choice (a construct's reason before the captures advice).
- Quotations checked word for word and exact: D196 item 1, join-order, D212 addendum 1, the 2026-12-05 and 2026-12-15 remarks, limits.md 3.3.4a's phrase. D191 addendum 2, D195, D206 and D213 are used as they read; "a lookaround beside an `&` is not budgeted either" is marked as the writer's own reading.
- Prototype, copied and rebuilt: 15 named programs, 303,813 cases, 0 wrong in each of 4 settings (subjects to length 10; shortest witness length 0). `(a+ & (aa)*)b` reproduces 5/4 and 4/4.
- pcrec compiles used: about 30.
- Not covered: spans beside multi-character lookarounds in the C prototype. Its driver does not run the reverse resolve phase or primed starts, so my try at it proves nothing. `a+ & ~a`'s pin was not reproduced either, because the driver's stand-in turns a one-character filter into a context node.

## End
CRITIC COMPLETE
