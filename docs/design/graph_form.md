# The graph form's first units ([GRAPH-FORM]): design
STATUS: PROPOSED rev 0 (lane graphdesign, 2026-12-01). Design only: no build go. Written against the ACCEPTED architecture note `docs/design/graph_form_arch.md` (rev 2; cited as ARCH, its site rows as S1..S36, its proposed register rows as PR-1..PR-4). Not reviewed; the critic round reads the lane report's READINGS TO TEST.
TREE: base B = 2930c53ba (main at the lane's start). `git diff --stat 7f65af6f6 2930c53ba -- src cli lib memfn/src | wc -l` -> 0 and the same from f90cb23b7 -> 0, so every `src/` cite and every binary run the note made at T or T2 holds at B; this design cites those by the note's command number (C-n). Its own runs are R-1..R-3 below, on `build/pcrec` built once at B in the lane's worktree (`timeout 900 nice make -j2`, rc 0, after `scripts/boxlock status` read "free"). Every "today" sentence here is a note command, an R-n run, a `git grep` at B given inline, or marked READING.

Runs at B (`P=build/pcrec`, scratch under `$PCREC_TMPDIR/scratch/graphdesign/`):
- R-1 `$P -p rx --features all -o X.c --pattern PAT`, then `grep -E '^#define RX_ENGINE(_WHY)? ' X.c`: every one of `bar(?=baz)` (offset 3), `item(?= done)` (4), `(?<=foo)bar` (0), `a(?=bc)b?` (1), `x(?!ab)..` (1), `(?:a(?=a*b))*` (4), `(?=ab)ac` (0), `ab(?<=cb)` (2), `a(?=b+c)|ab` (1) is `"vm"` with why `"(\?=...)"`/`"(\?!...)"`/`"(\?<=...)" at pattern offset N`; `(?:a|b)*a(?:a|b){20}` is `"vm"`, `"dfa overflowed: >32000 states at pattern offset 0"`. With `--engine=dfa`, `(?<=foo)bar`: rc 1, "(?<=...) requires the VM engine, which --engine=dfa excludes (pattern offset 0)".
- R-2 `$P -p rx --features all --emit-main -o m.c --pattern PAT; gcc -O1 -o m m.c; ./m SUBJ`: `bar(?=baz)` `barbaz` -> `match 0 3`; `(?<=foo)bar` `foobar` -> `match 3 6`; `a(?=bc)b?` `abc` -> `match 0 2`, `abd` -> `nomatch`, `ab` -> `nomatch`; `a(?=b+c)|ab` `abd` -> `match 0 2`; `x(?!ab)..` `xab` -> `nomatch`, `xac` -> `match 0 3`.
- R-3 `git -C <worktree> grep -c 'case A_LOOK' -- src` summed -> 76 in 28 files (C-6 holds at B); `git grep -n 'ast_bare(' -- src/ir/nfa.c | wc -l` -> 11 (C-16).
INPUTS: ARCH (all sections); reviews r120, r121, r122, r123 with their manager rulings; `docs/dev/pred/graph_form_findings.md` (GFF) §4, §6.4-6.5, §8.2-8.3; `docs/dev/pred/building_blocks.md` (BB) §3.1, §4; `docs/design/dfa_captures_research.md` §3; `docs/dev/eng_look_census.md`; `docs/design/lookaround_design.md` §3.1; `docs/design/stream/arev.md` §2.3-2.4, §4.1; `docs/design/endmark.md` §1, §2.2, §3.1, §4; plan row [ENG-LOOK] (`scripts/entry -l 2 ENG-LOOK`); `src/ir/dfa.c` (header, `clo_walk`, `dhash`/`intern`/`view_same`, `make_state`), `src/core/internal.h` (`NState`, `Nfa`, `DView`, `DState`, `Dfa`, `u.look`, `PcrecLookRow`, `EolLower`), `src/core/kindrow.def`, `src/parse/mod_lookaround.c` (the port).

## Goals

Priority order for conflicts: G1 > G2 > G3 > G4.

- **G1. No existing regex gets slower or changes its answer** (the owner's gate, architecture.md 2026-11-17). Who: every user. Measure: every unit except the engine move is BYTE-IDENTICAL by `scripts/emit_sweep.py` (REF = the unit's base) plus `make test-axes`; the engine move's non-movers are byte-identical and its movers pass the timing check (no moved bench cell slower beyond the gate's "few percent on rare forms", else its deny is public and the slowdown is the user's to turn off, D195).
- **G2. One home for "how is this condition evaluated"** (ARCH goal 1). Who: maintainers and the predicate side. Measure: after the engine move, the lowering of a lookaround is decided at ONE site (the lowering table's walk), and nfa.c, dfa.c, the engine verdict and the erasure read the recorded row; count of lowering-decision sites for lookarounds outside the table = 0 (today at least three, a floor from a list: the table, nfa.c's kind-level erase through `pcrec_ast_row`, the registry's VM_ONLY stamp at the port).
- **G3. Capture-free regular lookarounds leave the VM** ([ENG-LOOK], D196 add. 2). Who: users of lookaround patterns (394 VM patterns whose only cause is a capture-free lookaround, 12 on the bench: `dfa_captures_research.md` §3.1, its census at 61dffa16a, not re-run; the D193 re-count is owed). Measure: movers counted by the re-count before the move, and answer-identical to libpcre2 and the forced VM on the expanded corpus.
- **G4. Captures in the DFA and the predicate's set 1 plug into the same state identity with no second widening** (the owner, shared-with-main: "it will be harder to retrofit"). Who: [ENG-TDFA], the predicate front end. Measure: the tag unit (U5) adds a payload member and a transition-operation column and touches no key code the mechanism unit (U2) wrote (a diff-scope check at U5's review: `dhash`/`intern`/`view_same` unchanged by U5).

Non-goals: the refinement algorithm ([DFA-MIN-FAST]'s); register allocation for tags ([ENG-TDFA]'s); the predicate front end, holes, the place-walk and `--compare` (interfaces only, Part 7); lockstep or lazy products (size-policy, REQ-OPEN); A-REV S3's build (placed only); any schedule (main orders, D193 add. 6).

## Standing questions (docs/design/CLAUDE.md)

1. **Measurement regime: RELEVANT to the engine move (U3) only.** U3 moves engines; its timing check runs the moved bench cells in a Frank-cleared window on the dev box (7700X, gcc 15.2), throughput regime on the bench's own subjects, VM-forced (the new deny) against default; a different regime (latency on short subjects) could flip a cell, so both of the bench's sizes are read. No other unit produces a number; the state counts in this note are the census's (cited with source and date).
2. **Independent control: RELEVANT.** (a) Answers: libpcre2 (the M7 differential) and the forced VM, never the product itself: the three-way self-oracle the [ENG-LOOK] row names ("the expanded-corpus three-way self-oracle is this row's acceptance test"), on `tests/lookaround/` and its D27 corpus `tests/lookaround/d27/`, run through `tests/lookaround/run_lookaround_diff.sh` with the product row on and denied. (b) A D27 spec-first author for the mechanism (ARCH "the tests"), blinded from `src/`. (c) The mover list of U3 is predicted by the re-count (a classifier over pattern text and stamps, `docs/design/dfa_captures/classify.py` lineage), NOT by the new row's `applies` code, and the sweep's actual diff list is checked against it (K35: the population is counted by something other than the subject). (d) Byte identity is `scripts/emit_sweep.py` against a REFERENCE built from the unit's base (C-58), never a pinned historical commit. (e) Every new sabotage row is checked for REACH (`REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh`) so a witness that stops reaching its site reads red ([MECH-REACH]).
3. **What moves when data is regenerated: NOT RELEVANT.** No table, measure set or oracle store is read or written; the lowering table's rows and the new `kindrow.def` row are hand-declared.

## The rulings that bound this design, and the open ones

Bound by: D196 add. 2 (internal operators; lookarounds and XOR the first clients); D193 add. 6 (main orders and integrates as it goes); the gate (G1); lookaround-pause-lift (confirmed 2026-12-01: [VLOOKBEHIND] stage 2 and [REQ-LOOKAROUND] L2/L3 outside; A-REV S1-S2 on their own triggers; A-REV S3 is this mechanism's VM-host row, placed here, not built); FAMILY-3 (r122: the first STORED checker machine is S1M's trigger; no interim Job field); the lands-first set is empty (r120 F2); D62 (kinds encode structure, fields encode parse-resolved state); D67; D70; D164 add. 1-5; D77; the owner's memories (first-match tables; general mechanisms; no silent defaults; simplification is a benefit).

REQ-OPEN, each designed on both sides or marked at its site:
- **e2-placement** (owner): both sides in Part 6.4.
- **vm-fallback-regex-text** (owner CONFIRM): designed on the confirm side (Part 3.7); the other side named.
- **compare-means** (owner): not in this design's units; the tool's interface (Part 7.4) holds for both answers.
- **size-policy**, **and-edge-mark**, **minus-i-over-result**, **case-relation-beyond-ascii**, **ahead-placement**, **look-label-past-stretch** (predicate semantics, GFF §8.1): each marked at its site; none changes a unit before U7.
- **the D193 re-count**: owed before U3 (the engine move), not before U1-U2.

## In one page

**The family is one evaluation, not one AST kind.** A condition is a TRUTH FUNCTION over the verdicts of CHECKER ROWS, each row a checker automaton plus a (start, read) pair (ARCH "The general form"). What differs between a lookahead, a lookbehind and a written `&` is the row's (start, read) pair and the node's STRUCTURE: a lookaround is zero-width with one child (its body); a written `&` consumes its host's text and has two operands. By D62 those are two kinds (Part 1): `A_LOOK` stays the zero-width member, and a new consuming kind (`A_BOOL`, a placeholder name) is added when its first writer (the predicate front end) lands. Both lower through ONE lowering table into ONE checker mechanism in dfa.c. So "A_LOOK becomes the node or lowers into it": it LOWERS INTO the family's checker rows; it does not become the consuming kind.

**The mechanism is two new parts of dfa.c's state identity, symmetric under direction.** A checker reads either text the machine has ALREADY CONSUMED or text it is ABOUT TO CONSUME:

| checker reads | its component | example (forward machine) | example (reverse machine) |
|---|---|---|---|
| text already consumed (a suffix ending here) | a GLOBAL component: one checker state per consumed-side checker, part of the DFA state, independent of threads; seeded before the scan by running the checker over the bytes before the scan's start ("priming") | `(?<=L)`: Σ*·L | `(?=L)`: Σ*·reverse(L) |
| text about to be consumed (a prefix starting here) | a PER-THREAD component: the thread carries a pending OBLIGATION (checker id, checker state) started where the thread crossed the node; resolved as the thread reads on | `(?=L)`: L anchored | `(?<=L)`: reverse(L) anchored |
| the stretch between two points of the host (exact span) | a per-thread component started at the host's entry, TESTED at the host's exit | written `&` (U7) | the same, reversed |
| one character either side | today's A_CTX: the consumed atom and the per-atom views (width 1 of both rows above) | `\b`, one-character lookarounds | the same, `sides_of` swapped |

Today's `\b`/`(?m)^` machinery (the consumed context atom in the identity, the per-upcoming-atom views) is exactly the width-1 instance of the first two rows; A_CTX stays the context home (D168 add. 1/3, S33) and width-1 checkers keep lowering into it.

**A thread that reaches ACCEPT with an obligation pending holds a TENTATIVE accept** with a distance counter (the bytes read since its accept); its lower-priority threads are NOT pruned until it resolves; when it resolves positively the state's accept VALUE is that distance, which is D164 B3's accept-value mechanism (`DView.accept` distinguishes values, `view_same`, dfa.c) carried to the forward machine. That is also exactly what D164's E2 is for a path-final lookahead (endmark.md §2.2's `ACC(b)`), so E2's DFA half is this mechanism's degenerate case (Part 6.4).

**Tags join the same per-thread payload** (Part 4): a thread entry becomes (NFA state, payload id), the payload an interned record of {pending obligations, tentative distance, tag versions}. Transitions gain an operation-list column only when tags exist. Untagged machines carry the empty payload everywhere and are byte-identical.

**The first client, [ENG-LOOK]**, moves capture-free lookarounds whose bodies are regular, BOUNDED, free of nested lookarounds and context nodes, in any direction, positive or negative: their reach is bounded in both directions, so every machine of the artifact (forward, reverse, anchored, retry, landmark) can host them exactly (one lowering per artifact, D164 add. 4). Unbounded lookahead bodies wait for the tag register (U6) or stay on the VM.

## Part 1. The family's node(s) (S1, S2, S3, S20, S32)

### 1.1 The choice: two kinds by structure, one payload shape, one table

The note's option list: one operator kind with an operator field and a (start, read) row field, or several kinds; whether `A_LOOK` becomes that kind or lowers into it.

Decision: **`A_LOOK` stays the family's zero-width member and lowers into the family's checker rows; the consuming member is a second kind, added with its first writer.** Reasons:
- **D62 and the one-kind precedent cut the same way.** lookaround_design.md §3.1(a): "a kind's failure mode is a build diagnostic and a flag's is the silent bug ... Four kinds would make three of them silently handled by a `case` written for the first ... node KINDS encode structure, node FIELDS encode parse-resolved state". Lookahead and lookbehind share a structure (zero width, one child), so they are one kind. A written `&` does not: it has a host and a checker operand and the host's width. Folding it into `A_LOOK` as a `read = SPAN` field value would leave every one of the 76 `case A_LOOK` arms (C-6) silently wrong on it (each assumes zero width over `.l`), which is the failure the precedent names, one level in.
- **The unification the owner asked for is at the evaluation, not the AST.** "Declared variants of ONE mechanism: exact span, lookahead's prefix form, lookbehind's backward form" (D196 add. 2) is met by one lowering table (Part 2) whose rows name a (start, read) row of one checker mechanism (Part 3), one checker builder (3.3), one state-identity widening (3.2). Two AST kinds feeding one table is the shape `A_CTX` and `A_LOOK` already have today (`pcrec_look_rows[]` builds either).
- **Cost.** Renaming `A_LOOK` into a general kind would touch 76 arms in 28 files (C-6) for no answer change; keeping it costs nothing.

### 1.2 `A_LOOK`'s payload, widened by one field

`u.look` (internal.h, D70 union member) gains ONE field in U1: `row`, the chosen lowering row (Part 2), an index into the table stored as index + 1 so the arena's zero means UNDECIDED. Every reader of `row` (nfa.c's arm, the engine-answer table, the erase column) fails loudly on UNDECIDED (`pcrec_ctx_fail`-class internal error), never treats it as row 0: the owner's no-silent-defaults rule. `behind`, `neg`, `atomic`, `widths`, `nbranch`, `at` stay as they are (their readers are the VM's and the width table's). The as-written copy (`u.ctx.written`, S28) is unaffected.

Fields DESIGNED here and built with their first reader (not in U1, because nothing reads them before):
- `eval_at` (WHERE_WRITTEN / WHERE_PLACED, zero = unset): the evaluation point by ORIGIN, read by the place-walk's stop set (r121 F3). Regex text writes WHERE_PLACED; the predicate's `^A` writes per REQ-OPEN ahead-placement. Built with the place-walk (U9).

### 1.3 The consuming kind (`A_BOOL`, placeholder name), built with its first writer (U7)

- Structure: `l` = the host operand (an `Ast *`, its text is the node's text); `u.bool` (D70): `Ast *chk[2]` (checker bodies), `uint8_t nchk` (1 or 2), `uint16_t fn` (a truth table over the checkers' verdicts, `ctxfn.def`'s representation: 3^nchk cells of in / out / absent, a bit per cell), `uint8_t row` (as 1.2), `uint8_t eval_at` (as 1.2), and the place's case closure as a FIELD (Part 5.4; category 2; zero = none).
- Instances: `A & B` = host A, one checker B (read SPAN), fn "in"; `A & ~B` (difference) = fn "out"; a node-level XOR is `fn` = in XOR in over two SPAN checkers with host Σ* (no client: the equivalence tool needs no node, ARCH R4). `\b` as a family node would be host empty, two width-1 checkers, `fn` = ctxfn's `\b` row: the representation is shared with A_CTX's; whether `ctxfn.def`'s rows become this table's rows is register row 16's direction, not this design's.
- `kindrow.def` row (S2), proposed: `KIND_ROW(A_BOOL, OWN, TRANSPARENT, NONE, NFA_ERASED_LOOK, BODY)`. TEXT OWN: it consumes its host's text. PATH TRANSPARENT through `l`: the node's language is a SUBSET of the host's, so a path reader that sees the host reads a sound superset (READING: the PATH column's definition, kindrow.def's header, admits a superset reader; a reviewer checks each of the 13 S19 arms against "superset is sound for this fact"). ERASE `NFA_ERASED_LOOK`, reinterpreted as "a checker row was erased to its host" (the kind-level default; the per-node value is the row's column, Part 2.3). NEVER BODY: never if the host is never; a positive checker that is never also makes the node never, which the BODY answer misses, a conservative miss (prune only what is proven), so `pcrec_ast_row` gains no third branch (ARCH "What is deleted").
- `pcrec_ast_visit` (S32): visits `l`, then `chk[0..nchk)`. Its arm states the child shape.
- The 80 exhaustive switches (C-5) each get an arm or a decline (S3); the `-Wswitch` alarm enumerates them; a pass whose arm would restate a kindrow column reads it (register row 5, whose second event, desc.c's `pcrec_ph_node` switching on TEXT, FIRES on this kind, ARCH register row 5).
- S19 arms (rules, not code): width of `A & B` = the intersection of the two width ranges, empty intersection = never; minimum and nullable from that range; required run = the UNION of both sides' required runs ([REQ-LOOKAROUND]'s "both constraints hold: intersect" at the run level); for a negated checker the host's facts alone. Each new reader is declared under [FACT-READS].

## Part 2. The one lowering table (S6, S7, S8, S14, S27, S36; PR-2)

### 2.1 The table, widened

`pcrec_look_rows[]` (ctxnode.c) is today two rows (`ctx-node`, `lookaround`), action `bool ctx`, evidence `PcrecCpSet *`, the fallback's `A_LOOK` built by the CALLER (mod_lookaround.c:590). Widened (U1 for the shape, U3 for the `product` row's admission), first-match:

| # | name | applies when (evidence) | builds | DFA host | VM host | erase (DFA artifact / VM artifact) | engine mask | reach | deny |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `ctx-node` | body is a set of single byte-expressible characters (today's predicate, unchanged) | A_CTX (replaces the node) | A_CTX | A_CTX | 0 / 0 | ANY (unstamped, today) | 1 for a lookbehind | `PCREC_NO_CTX_NODE` (today) |
| 2 | `end-mark` | REQ-OPEN **e2-placement** (Part 6.4): present only if the owner places E2 as a row | A_LOOK, `row` = 2 | the product (its path-final case) | E1's `A_ENDMARK` rewrite | 0 / 0 | ANY | 0 (a lookahead) | E2's own lever |
| 3 | `product` | body REGULAR (no `A_BREF`, `A_VAR`, `A_CALL`, `A_CALLOUT`, `A_KRESET`, `A_CAP`), no nested `A_LOOK`/`A_CTX`/`A_EOL`/`A_GSTART` in the body, `pcrec_cwmax(body)` bounded | A_LOOK, `row` = 3 | checker components (Part 3) | `vm_look`/`vm_look_behind` (today's inline code) | 0 / `NFA_ERASED_LOOK` | ANY | `cwmax(body)` (lookbehind); 0 (lookahead) | new (Part 6.3) |
| 4 | `lookaround` | always (fallback) | A_LOOK, `row` = 4 | none (excluded) | inline (today) | `NFA_ERASED_LOOK` / `NFA_ERASED_LOOK` | VM_ONLY (today's registry stamp) | the width table's (today's `la_lb_raise`) | none |
| later | `vm-checker` | A-REV S3's admission rows (arev.md §3.1, owned by vlookbehind.md) | A_LOOK | as row 3 | a checker PART called from the body (S16/S30) | as row 3 | ANY | as row 3 | A-REV S3's lever |
| later | `tagged-product` | row 3's admission with `A_CAP` allowed | A_LOOK | tagged checker (U6) | inline | 0 / `NFA_ERASED_LOOK` | ANY | as row 3 | its own |

- **The action record replaces `bool ctx`**: `PcrecLookAct act` (BUILD_CTX, BUILD_LOOK) plus the row's per-host columns above; the fallback's construction moves INTO its row's action (ARCH S6: "the fallback's construction moves into its row"), so every row builds its node and writes `row`.
- **The evidence type** replaces `PcrecCpSet *` with a `PcrecLookEvidence` struct filled by `applies`: the set (row 1's), `maxw` (row 3's `cwmax`), and the admission verdict's decline reason (a short const string, for `--explain`-class listings; listable under `--list-axes` as today, axes_dump.c:891).
- **The reach column (S36, family member 12)**: the row's action raises `pcrec_lb_raise` with the column's value. Rows 1 and 4 raise what the port raises today (mod_lookaround.c:570 and `la_lb_raise`), so `_VALID_LB` (emit_dfa.c:3720, emitted text) does not move; the A_LOOK-side writers move into the rows; `\A`'s writers (mod_assertions.c:89, :106) stay at their module (the reach is a fact of the spelling there). A front-end-written backward checker raises through the same column (the S36 trigger).
- **The byte-expressibility answer's one owner (S27)**: row 1's conjunct (`pcrec_enc_set_bytes`, ctxnode.c:107) stays row 1's. Row 3 does not ask it: a checker over a UTF-8 body is a byte automaton whose suffix test is correct at character boundaries (UTF-8 is self-synchronizing; READING, an oracle case per encoding in U2's suite), so the product needs no island for a lookaround body. The island stays the host for a context set that is not one byte (A_CTX under UCP); making it a per-node host is FAMILY-4's unlock with [UCP] U4's trigger, not this design's.

### 2.2 Where the walk runs: today's port; PR-2 does NOT fire for row 3

Row 3's admission reads only the body's own kinds and `pcrec_cwmax` over a call-free body, all known at the port (`pcrec_laport_group`, mod_lookaround.c:566). It reads NO post-resolution fact: it declines any `A_CALL` (so no linkage from `pcrec_callgraph_build` is needed) and any `A_CAP` (so `br_strip_caps`'s later strip, C-63, is never consulted). So the table keeps its parse-time walk; PR-2 ("the first lowering row that reads a post-resolution fact") does not fire at [ENG-LOOK]'s first move. It fires with the first row that admits a spliced call body or a stripped capture (`a(?=(b))` under `--no-captures`, C-63), and then follows PR-2's sub-position exactly as ARCH states it. This differs from ARCH's dependency row ("[ENG-LOOK] needs ... PR-2 (its trigger fires)"), which was conditional; reported in OPEN QUESTIONS.

Consequences checked against the passes that read `A_LOOK` before the engine verdict (READING, from ARCH PR-2's per-pass list): `pcrec_discharge_atomic` reads `A_LOOK` through possessify's "0xff plus nullable" arm (C-33) whatever the row, so `(?>a+)(?=b)` keeps its discharge (dfa today) and no engine moves at U1; `anf_head`, derive.c's walks and the composer's walks see the same kinds as today.

### 2.3 What reads the recorded row

- **nfa.c's arm (S8)** `case A_LOOK:` reads `row` and the build's lowering record (Part 3.1): `row` in {2, 3} and the build's look mode = PRODUCT -> the checker node (Part 3.1); otherwise today's `frag_row` superset. It never re-decides.
- **The erase bit (S14)**: the arm ORs the row's erase column for the artifact's engine into `Nfa.erased` (the column above); `pcrec_ast_row`'s two hand branches stay. Every deciding reader (compile.c:556, emit_vm.c:3871, known.c:260, lmwalk.c:183) asks the same question as today ("was a filter erased?"), so A-FACTS is NOT carried. The EMITTED-text reader emit_vm.c:11663 prints from the same bit; it moves only where the bit moves (U3's DFA movers, which have no VM body to print it).
- **The engine verdict (S7), CHAIN->TABLE**: one first-match table `engine_answer_rows[]` (select_engine.c) of "a node whose registry stamp is conservative" with its per-node mask:

  | row | node | mask | replaces |
  |---|---|---|---|
  | `splice` | `A_CALL` with `link == CALL_SPLICE` | ANY | the hand test `if (a->k == A_CALL && a->u.call.link == CALL_SPLICE) return;` (:246) |
  | `look-row` | `A_LOOK` | its lowering row's mask column | the registry's VM_ONLY for admitted rows |
  | `ctx-unstamped` | `A_CTX` with no stamp | ANY, except the island's case below | today's implicit unstamped path |
  | `island` | an `A_CTX` whose set is not one byte under UCP | DFA_ONLY (excludes the VM) | `forces_island`'s per-node answer, its `analyses[]` row :468 joins as this row |
  | `discharged` | the atomic discharge's rewritten nodes | ANY | the born-unstamped rule (D67) |

  The mask column states exclusion in both directions (r122 FAMILY-2). `forces_registry` and `earliest_dfa_excluding` read the table. The stamp at the port: row 4 stamps as today (`pcrec_ast_stamp(a, rw, at)`, mod_lookaround.c, the D67 producer); rows 2 and 3 do NOT stamp VM_ONLY, so `Ctx.first_vmonly_pos` is never set by an admitted node and `RX_ENGINE_WHY` keeps pointing at a construct the tree still has (endmark.md §4.3's hazard, avoided by deciding at the port).
- **D67's revisit trigger ("a per-pattern answer the discharge-before-consultation order cannot express")**: NOT met. A product overflow (Part 3.7) sends the artifact to the VM, which lowers row 3 by its VM column (today's inline code) over the SAME tree; the atomic discharge is answer-preserving on both engines, so nothing un-discharges (READING: the discharge's soundness argument is engine-independent; checked by U3's oracle on `(?>...)` + lookaround cells under `-fno-atomic-discharge`).

### 2.4 U1's binding checks and what it deletes

U1 (the table's shape, rows 1 and 4 only, plus the engine-answer table) moves no byte. Gate: `scripts/emit_sweep.py` REF = U1's base over the corpus, `--no-captures` included in its flag set, plus `make test-axes`; reruns `tests/codegen/run_lookaround_identity.sh` and the `ctxnode`, `callouts` suites. Binding checks: S1668, S1669 (inside the as-written construction the action now owns) re-anchored; S413, S1985-S1987, S128 (`pcrec_laport_group`) re-run; S338, S339, S342 (ctxnode.c's table) re-run and re-anchored if the action column moves their anchor; the `select_engine.c` rows that anchor the `CALL_SPLICE` hand test and `forces_island` found by `python3 scripts/m6read_check_sab_anchors.py` and re-anchored. New sabotage rows (ids: the next numbers at landing): "nfa.c reads UNDECIDED as row 0" (must fail loudly), "the engine table ignores `look-row`" (an admitted node stamps VM_ONLY: red on U3's movers, so this row is U3's witness and is written in U1 with a lever-built witness). Deletes: the `CALL_SPLICE` hand test; the caller-side construction of the fallback `A_LOOK`; nfa.c's reading of the lookaround's erase from the kind row (it reads the node's row).

## Part 3. The checker product and the lookahead obligation: one mechanism in dfa.c (S9, S10, S12, S13, S21, S25, S26)

### 3.1 The NFA side: one new node kind and one lowering record

- **The lowering record (S26)**: `EolLower` (internal.h:8054, D164 B3's NFA-build parameter) becomes the build's LOWERING RECORD `NfaLower` with two members: the end-mark tails (today's three fields, unchanged) and `look` (ERASE / PRODUCT). It is the lowering-variant mechanism ARCH S26 names, gaining its second variant as a member, not a second mechanism. Every machine of an artifact is built with the artifact's one record (D164 add. 4: one lowering per artifact; the DFA engine's machines take PRODUCT, a VM artifact's prefilter machines take ERASE). Before S1M the record is a build parameter; with S1M it is the table's lowering fact (arev.md §2.4, "the lowering is a table-level fact").
- **The node kind `N_CHK`** (NKind, beside `N_CTX`): an epsilon-like node carrying `chk` (an index into the build's checker list), `side` (CONSUMED / UPCOMING, relative to THIS machine's direction: a lookbehind in a forward build and a lookahead in a reverse build are CONSUMED; the other two are UPCOMING, the one place direction appears, as `sides_of` is for A_CTX today) and `pol` (holds-if-in / holds-if-out). A SPAN row (U7) lowers to an `N_CHK` pair (START at the host's entry, TEST at its exit) around the host's fragment.
- **No fourth NFA entry (S25)**: the checker's NFA is `pcrec_build_nfa` over the body (wrapped with `pcrec_nfa_wrap_unanchored`'s self-loop for the suffix form Σ*·X), `reverse` as the side requires. A watched count (three entries) stays three.

### 3.2 The state identity (S9): a payload per thread, a vector per state, a widened accept value

Today (dfa.c, internal.h): a DFA state is, per context atom, a VIEW = {priority-ordered list of NFA state ids, `uint8_t accept`}, plus `eolvar`/`endvar`; `dhash`/`intern`/`view_same` compare exactly that; `clo_walk` dedups threads by NFA state (`seen0[s]`, or `pmemo_add(s, ctx)` under an open loop).

Widened (U2):
1. **The thread entry becomes (NFA state, payload id).** A payload is an INTERNED, immutable record in a per-build table (arena), id 0 = the empty payload. Its members: `obl`, the sorted set of pending obligations (checker id, checker state, polarity); `dist`, the tentative-accept distance (absent unless the thread holds a tentative accept); and, reserved for U5, `tags`, a tag-version vector id (absent until U5). A view's list stores entries; on an untagged machine with no checker every payload is 0, and the list is stored exactly as today (the build keeps the bare-int list encoding when the build's checker list is empty and tags are off), so no untagged, checker-free machine changes size, state count, order or bytes.
2. **The state gains the GLOBAL vector `gchk`**: an interned tuple of the consumed-side checkers' states (one per consumed-side checker; id 0 = no consumed-side checker). It is part of the key (`dhash`, `intern`, `tab_insert`) beside `eolvar`/`endvar`, and is what lets a lookbehind read text the closure no longer has: unlike the consumed context ATOM, which the transition's byte class recomputes, a k-byte checker's state must persist across bytes.
3. **The accept VALUE** (`DView.accept`, `uint8_t` today, a distance SET on D164 B3 tagged machines) is widened to a declared accept record: {B3's distance set (unchanged meaning), the forward DISTANCE of the first certain accept in priority order}. `view_same` compares the whole record (it already compares values, not truth: "The accept VALUES are compared, not their truth (D164 B3)"), and minimize.c already keys its partition on accept values (D164 B3, minimize.c:120), so a minimized machine never merges two states reporting different ends.
4. **The memo key (dfamemo.c, a feature obligation)**: every new construction INPUT joins `nstate_same`/`entry_matches` (:64/:73) in the same change: the lowering record's `look` member, the build's checker list (each checker's body node identity, side, polarity, form), the `N_CHK` fields (they are NFA states the memo already compares field by field: the new fields join that compare). The whole-struct copies (:104/:112) copy the new `Dfa` fields; the payload and vector tables are arena-owned and immutable, so a shallow copy shares them safely (READING: dfamemo's copy outlives no arena it points into; checked against its header at build). PR-4 does not fire here (the key reaches no cross-file reader, ARCH S9).

### 3.3 The checkers: one builder, construction-local machines

- **One builder**: `checker_build(Ctx, body, form, direction)` -> a minimized DFA, `form` = SUFFIX (Σ*·X) or ANCHORED (X), `X` = the body or its reverse by direction; it is `pcrec_build_nfa` + `pcrec_build_min_dfa` with `prune` OFF (set semantics: an untagged checker answers membership, not a priority match; reverse machines are built prune-off today, dfa.c's header), over the body with the artifact's lowering record minus `look` (no nested checkers: row 3 declines nested lookarounds).
- **Where the machines live**: a DFA-host checker is CONSTRUCTION-LOCAL: built by the product build that needs it, held in the compile's arena for that build, never walked or emitted on its own (its states are folded into the product's identity). It is therefore not a STORED machine, needs no Job field and no S1M entry, exactly as arev.md §2.4 keeps `xprio` "a driver-local build" (FAMILY-3: S1M is a dependency only of a STORED checker machine). The checker builds charge K7's per-compile subset budget like any build (no caller-side save/restore: they are part of a mandatory machine's construction).
- **S13's entries in A-REV S1M's table**: only the VM-host row (`vm-checker`, A-REV S3 and its forward twin) STORES a checker: an entry (site = the node, role = "checker", direction, form = SUFFIX or ANCHORED), requested by the row, built by the one builder above, its facts the realized `Nfa.erased` and the language fact of arev.md §2.5. The DFA-host rows request no entry.
- **A tagged checker** (U6) is not a DFA: it is B's ordered tagged thread list (GFF §4.3), carried in the payload's obligation member as a nested thread list rather than a checker state id. Determinizing, completing, complementing and minimizing hold for untagged checkers only (r121 F10).

### 3.4 The closure and the step: the rules, as declared tables

The closure (`clo_walk`) carries a CURRENT PAYLOAD beside its open-loop context (`ctx`) and dedups on (NFA state, payload) instead of NFA state. Its `N_CHK` arm, by (side, polarity), first-match:

| side | node event | rule |
|---|---|---|
| CONSUMED | crossing `N_CHK` | read `gchk`'s state for this checker: accepting XOR (pol = out) -> pass; else the thread dies here |
| UPCOMING | crossing `N_CHK` | add (chk, the checker's start state, pol) to the current payload's `obl`, then apply the resolution table below at once (an empty body resolves immediately) |
| SPAN START (U7) | crossing | add (chk, start, pol) to `obl` marked span-pending |
| SPAN TEST (U7) | crossing | the span obligation's checker state accepting XOR (pol = out) -> drop it and pass; else die |

Obligation resolution (after every addition and after every byte step), per pending obligation, first-match:

| obligation | checker state | result |
|---|---|---|
| pol = in | accepting | DISCHARGED: removed from `obl` |
| pol = in | dead | the THREAD dies |
| pol = out | accepting | the THREAD dies |
| pol = out | dead | DISCHARGED |
| span-pending | any | kept (resolved only at its TEST) |
| any | live, not accepting | kept |

At the END view (`end_ok`, `pos == n`, the existing third view): every remaining non-span obligation resolves as if its checker died (pol = in: the thread dies; pol = out: discharged). No new view.

ACCEPT and priority (the first-path rule for UNTAGGED obligations; GFF §4.3: pure obligations "may be decided by any accept"):

| a thread reaches `N_ACCEPT` with | effect |
|---|---|
| `obl` empty | today's rule: a certain accept; record its distance (0, or B3's); under `prune`, stop the walk (lower threads pruned) |
| `obl` non-empty | a TENTATIVE accept: the thread is kept as (ACCEPT, payload with `dist` = 0); lower-priority threads are NOT pruned (they are the SHADOW: they decide the match if this one dies) |

On each byte step a tentative thread's `dist` grows by one and its obligations step; when its `obl` empties, it becomes a certain accept with distance `dist` and every lower-priority thread is pruned in the same closure; when it dies, the threads below it stand. The state's accept value is the distance of the FIRST certain accept in priority order (a tentative thread above it does not cancel it: if the tentative one later succeeds, the scan's last-accept rule records the later, higher-priority end, overwriting; if it fails, the recorded lower end stands). READING: that "a later recorded accept always comes from a higher-or-equal-priority thread" holds with shadows as it does today; it is the load-bearing claim, and U2's oracle (libpcre2 and the forced VM, on the D27 lookaround corpus plus the cases `a(?=bc)b?`, `(?:a(?=a*b))*`, `x(?!ab)..`, `a+(?=a?b)`, `a+?(?=a?b)`) is its control.

Canonicalization of the payload (the merge GFF §4.3 requires: "Without that merge, a lookahead pending in a loop has no finite DFA"): `obl` is a SET (a duplicate (chk, state, pol) collapses); a lower-priority entry (s, P2) is dropped when a higher-priority entry (s, P1) exists with P1's obligations a subset of P2's and neither holds a tentative accept with a different `dist` (whenever the lower would succeed the higher succeeds first). Finiteness: `obl` ranges over sets of (checker, state) pairs and `dist` is bounded by `max cwmax(body)` (row 3 admits bounded bodies only), so the payload table is finite. READING: the subsumption rule's soundness, oracle-checked as above; a sabotage row drops the subsumption (must stay answer-correct but may overflow: the row's witness is a state-count pin on `(?:a(?=a*b))*`-class patterns).

The transition: for a byte class, `gchk' = step(gchk, class)` per consumed-side checker, then the closure of the stepped threads, each obligation stepped and resolved.

### 3.5 The alphabet (S10): a fourth `refine_by` call kind

Each checker's own byte sets (its minimized DFA's byte classes) refine the product's partition, the expected fourth `refine_by` call kind (ARCH S10), beside NFA class edges (:352) and live context sets (:355, :362). No new partition mechanism; `ctx_atoms`/`island_atoms` unchanged. Whether PR-1's primitive later serves this call is PR-1's.

### 3.6 Priming: the start state depends on the bytes before the scan

A consumed-side checker at the scan's first position must reflect the subject before `from` (lookbehinds read before the match start). Today the same need is met for one byte by the context atom of the previous byte (mechanism 4 in [ENG-LOOK]'s text: "the context seeded from the bytes before startpos by running the component over the prefix (mechanism 4 generalized)"). Generalized: the emitted scan runs each consumed-side checker over `subject[max(0, from - reach) .. from)` (reach = the row's column, Part 2.1) and selects the start state by the resulting `gchk` through a start-index table; with every reach <= 1 the existing previous-byte start selection is the whole of it and the emitted text does not change. A reverse scan primes over `subject[end .. min(n, end + reach))` in reverse. Bounded reach in both directions is why row 3 admits bounded bodies only. The priming walk and the start-index table are NEW EMITTED TEXT: an abi event, the next number at U3's landing (the first default compile that emits them).

### 3.7 Size and the cap (S21; REQ-OPEN size-policy; vm-fallback-regex-text)

- **Regex text, the confirm side (the leaning)**: the product is charged to the EXISTING caps (32,000 table states, 10,000 computed-goto states, 2,000,000 table entries, K7's 48,000,000 subset elements, the auto route's 30,000,000; `limits.def`, GFF §6.5) and the emitted-size caps. An overflow is `intern()`'s existing RESULT: under `--engine=auto` the artifact declines to the VM, which lowers row 3 by its VM column (today's inline code, the same answers); under `--engine=dfa` it is refused with today's message ("pattern too complex for the DFA engine ... try --engine=vm", C-61). No new rung (H-LADDER not fired), no new cap, no new limit row; optional machines keep their own rungs. The cap counts states, plan-independent (register row 6c NOT carried). No size estimate on the admission path (D158's "no build on the admission path is mandatory" holds: the cap is the estimate).
- **The other side (if the owner does not confirm)**: a product overflow with a non-silent outcome would need a new droppable rung ("drop-look-product": the artifact retried with row 3 demoted to row 4), H-LADDER's trigger verbatim, its append shape, and a `--harness=`/public stamp. Not designed further.
- **Predicate programs** (size-policy, REQ-OPEN; ROUTED to the predicate manager, r121 F11): the outcomes touch different sites. One product: this design as is. k lockstep: k checker machines STORED (S1M entries, role "lockstep checker"), a new emission form (k table steps per byte, GFF §6.4's measured shape), a rung between the product and the VM; S9 unchanged. Lazy: an on-demand subset construction emitted into the artifact, which collides with "self-contained, no runtime interpreter" (READING of the root CLAUDE.md promise; the owner's word if ever proposed). Refuse: the predicate's compile error at the cap. This design builds none of them.

### 3.8 Never-match (S12)

The fact stays ONE (`never_matches`, kset.c). Under U3, a moved artifact's machines are the product's, so `pcrec_dfa_accepts_nowhere` already proves `ab(?<=cb)` and `(?=ab)ac` (today `never_matches no`, vm, C-30/C-64): the product JOINS the fact as one more prover through the machine layer, with no new code. `pcrec_dfa_accepts_nowhere` scans every state, reachable or not (C-55); construction-built machines are reachable by construction, so it is exact on them (READING). [NEVER-DEAD] stays its own row for what req.c's run walk proves on VM artifacts.

## Part 4. Tag edges in the same state key (S15; [ENG-TDFA]; BB `tag-edges`)

Designed now, built under [ENG-TDFA] or predicate set 1 (first-build-engine (b)), whichever main orders first (D194 add.: "chained so the checker product's state identity carries tags").

- **The NFA**: a build with `tags` on (a lowering-record member, U5) lowers `A_CAP` to `N_TAG(slot, OPEN/CLOSE)` epsilons around its body instead of `ast_bare`'s invisibility; the capture-erased build stays for prefilters (`dfa_captures_research.md` §5.2). `ast_bare`'s 11 call lines (C-16) read the record's `tags` member.
- **The key**: the payload's `tags` member (reserved in 3.2) holds the thread's tag-VERSION vector (Laurikari-style: which register version each tag currently names); dedup and subsumption treat two payloads with different version vectors as different until the register allocator's equivalence (capspike F4's fixed-offset classes plus union-find colouring, GFF §4.3) says otherwise. No change to `dhash`/`intern`/`view_same` is needed beyond hashing the payload id, which U2 already does (G4's check).
- **The transitions**: `DState` gains a parallel `ops` column (per class: an interned operation-list id, 0 = none) beside `tr`; the accept record gains the final operation-list id. Untagged machines have every id 0 and the column is not emitted.
- **The refinement input (S10/PR-1, the owner's retrofit concern)**: YES, the refinement takes a per-transition operation list: Moore's (or PR-1's) signature for a state becomes (accept record, for each class: (target block, op-list id)). Two states with equal targets and different operations never merge. The algorithm stays [DFA-MIN-FAST]'s; this is its INPUT contract, stated now so PR-1's primitive is built with it (r121 F9).
- **PR-4 fires here**: transition operations are the first OUTPUT field that survives minimization and a reader outside dfa.c (minimize.c keys on it, emit_dfa.c emits it) must carry: PR-4's trigger verbatim ("first candidate: [ENG-TDFA]'s transition operations").
- **The tagged checker (U6)**: an obligation whose body carries captures is B's ordered tagged thread list, not a state id (GFF §4.3 (1)); the first-path rule replaces "any accept" for it (decided by its FIRST path; the tentative accept held until every higher thread has died; a SHADOW set of tags written later on the path that a late resolution must not overwrite, GFF §4.3 (2)); it is the payload's `obl` member generalized from (chk, state) to (chk, nested thread list), which is why `obl` is a payload member and not a key field of its own. Its direction question (GFF §8.2, the forward first-path obligation vs [ENG-LOOK]'s reverse pass) is answered for untagged rows by symmetry (3.1: each row is consumed-side in one direction and an obligation in the other) and for tagged rows by U6's design.
- **Unbounded lookahead bodies (U6)**: a tentative accept whose `dist` is unbounded is a TAG (the tentative end's register), not a distance; until U5 exists, row 3's bound keeps them on the VM. The [ENG-LOOK] charter's "unbounded lookahead in the forward pass DROPPED (superset) and resolved in the reverse pass or by the VM" is the VM-hybrid prefilter's route (row 3's erase column for VM artifacts), not a DFA-host lowering: a superset forward machine reports a wrong end under leftmost-first (READING; witness: `a(?=b+c)|ab` on `abd` is `match 0 2` today, R-2, while a forward machine with the lookahead dropped would take the first alternative's end `0 1`, hand-worked).

## Part 5. The case mark on edges (S4, S5, S28, S31)

Designed now, built when the predicate front end needs it (BB `char-edge-case-mark`, phase 1). **No pcrec mover was found that needs it earlier**: searched at B with `git grep -n '\.written\b\|->written\b' -- src` for an as-written reader: the hits are `u.ctx.written` (callout.c:128, altnf.c:471, written at mod_lookaround.c:580; C-42), which is a lookaround's, not a class's, and rxt_source.c's `RxtRow.written` (:3291, :3389, :5136), an `.rxt` declaration row's as-written value, not a pattern edge; no reader of an unfolded class spelling exists (C-28: `casemark|case_mark|caseless_mark` 0 hits); `--emit-composed` (the text printer) is planned only (C-27). A floor: a reader spelled otherwise would change this.

### 5.1 Layout

- One enum `CaseMark` (internal.h): `CASE_UNRECORDED = 0`, `CASE_OPEN`, `CASE_FILE`, `CASE_OWN`. Zero is UNRECORDED, never OPEN: a node a pass built without writing the mark reads as unrecorded, and its consumer (the place-walk, U9) fails loudly on it (no silent default; derive.c's never pass is the precedent for a loud refusal on a missing row).
- `A_CLASS` `u.cls` gains `CaseMark mark` and `const PcrecCpRange *written; int nwritten` (the as-written set, NULL when the fold changed nothing). The folded set stays what every pcrec reader reads (R8: the fold stays at parse, D23).
- `A_BREF` (`u.bref`) and `A_VAR` (`u.var`) gain `CaseMark mark` BESIDE their existing `caseless` bool. Not one representation with the class's: `caseless` is the parse-resolved VALUE every existing reader reads (D62); the mark is its ORIGIN, read only by the place-walk. Merging them would move every existing reader for no answer (READING: their readers are the VM's and possessify's).
- **S28, the one as-written slot**: "what did the user write here" is answered by `u.ctx.written` for a lookaround's evaluation and by `u.cls.written` for a class's fold; both are read through ONE accessor `pcrec_ast_written(a)` (returns the as-written node or set), the declared slot S28 names. Its readers: the callout `once` rule, altnf's merge guard, the place-walk, the text printer.
- **Writer (S31, AS-IS)**: the parser writes the mark where it already reads `cx->mods->caseless`: `CASE_OWN` when the state was set by an inline `(?i)`/`(?-i)` (mod_modifiers.c's `ns.caseless` writes :492, :500 gain the origin), `CASE_FILE` when it came from the compile option (`.flags`, C-31), `CASE_OPEN` otherwise.
- **NFA**: NO change in set 1. `NState` gains `CaseMark mark` on `N_CLASS` only when U9 (the closure) needs it at lowering; then it joins dfamemo's key.

### 5.2 The generic copies checked

| site | what it does | verdict |
|---|---|---|
| altcls.c:157, :165 | whole-node `Ast` copy | copies `mark`/`written` with the struct: correct |
| derive.c:169 | whole-node copy | correct, same reason |
| revdet.c:267 | whole-node copy | correct |
| altcls's class MERGE (a new class from two) | writes a union set | must write a mark: equal marks -> that mark; different marks -> the merge is REFUSED only inside a region a place closure will read (a family node with a closure field, U9); outside such a region the mark has no reader after the front end, so pcrec text merges as today (byte identity). Its guard joins altnf.c:471's (S28) |
| `pcrec_lower_enc` / derive.c builders of NEW classes | build classes from scratch | must copy the source's mark; a debug walk at U8 ("no UNRECORDED mark reaches the place-walk") is the check, run under the predicate corpus |

### 5.3 What set 1 carries and what category 2 adds

Set 1 (U8): every edge's mark and as-written set at the AST, written at parse, carried by the copies; the explicit flag at a place is refused as under construction (explicit-case-category). Category 2 (U9, after and-edge-mark and minus-i-over-result are ruled): Part 5.4.

### 5.4 The place's closure: where the product carries it (design only; U9)

The place's explicit `i` acts on the RESULT of an `&` evaluated where written (r121 F2: closure does not commute with `&`). In this design the result's edges exist only inside the product, so the closure is a FIELD on the family node (D62: modifier state; its argument is an operation on a set, but the operation is fixed, the field selects whether it applies), applied by the product: a thread inside the node's scope carries a payload flag "closure live"; while it is live, the product's step on byte c follows the union, over every re-casing c' of c, of the JOINT step on c' (host and checkers together), never each side's own closure (that would admit `ax` and `AX` for `[a-z]x & [A-Z]x`, r121 F2's witness). The alphabet is refined by each case orbit where a closure is live (a `refine_by` call kind, 3.5). Only `open`/`file` edges widen (`own` edges keep their set: the per-edge mark is read here, from `NState.mark`); the result's mark is and-edge-mark (REQ-OPEN). Beyond ASCII the orbit is REQ-OPEN case-relation-beyond-ascii (a byte-level orbit cannot close `k` to U+212A; under UTF-8 the orbit is a multi-byte relation over code points, which a byte DFA expresses only through the island's character alphabet or a code-point range set, GFF §8.2).

## Part 6. [ENG-LOOK]: pcrec's own lookarounds move to the DFA (the first client)

### 6.1 Which shapes move (row 3's admission)

| shape | moves at U3? | why / what it waits for |
|---|---|---|
| capture-free lookbehind, regular body (all lookbehinds are bounded) | YES | consumed-side checker forward, obligation in reverse; reach = `cwmax` |
| capture-free lookahead, regular BOUNDED body | YES | obligation forward (tentative accept with `dist` <= `cwmax`), consumed-side checker in reverse with bounded priming |
| capture-free lookahead, UNBOUNDED body | NO | the tentative end is a tag (U6); stays VM |
| a body with a nested lookaround, or `^`/`$`/`\b`/`\G` inside | NO (first build) | a checker is built without its own checker components; trigger: the re-count shows such a population |
| a body with captures (88 corpus patterns, census) | NO | the tagged-checker row (U6), its trigger: U5 built and a D77 re-count of those 88 (r121 F7) |
| a body with a backreference, a non-splicing call, a callout, a variable, `\K` | NO, never by this mechanism | no automaton |
| a one-character body | unchanged | row 1 (A_CTX), byte-identical |
| an artifact with another VM cause (captures outside, backreferences) | NO engine move | the artifact stays VM; its lookarounds keep the inline code and the superset prefilter (row 3's VM erase column). Regaining an exact prefilter for them is ARCH's S14 unlock, its own unit with its trigger |
| under `-e utf8` | YES where the body lowers to a byte NFA | 2.1's S27 reading; island artifacts (UCP `\b`) excluded: their per-pattern mask stays (FAMILY-4's unlock) |

Positive and negative, atomic and non-atomic (`(?*`, `(*napla:`) alike: without captures the four are one set test (endmark.md §1.2: "the lookahead's atomicity is unobservable" where nothing reads its captures).

### 6.2 The D77 re-count (owed before U3, not before U1-U2)

- Population: every pattern of today's main through `pcrec --list-source` plus the bench's patterns, as `docs/design/dfa_captures/census.py` built it (5,769 at 61dffa16a), re-run at U3's base (it predates [UCP] U2, D193).
- Classifier: `docs/design/dfa_captures/classify.py`'s "capture-FREE, lookaround only" class (394 at 61dffa16a), split by an INDEPENDENT text classifier into 6.1's rows (direction, bounded, nested, context inside, encoding), never by row 3's `applies` code (the control must not share a source with the subject).
- Output: movers per row, bench and corpus separately; the bench cells named.
- Gate (D193): "the lookaround re-count finds no mover" -> U3 is not built. Otherwise its count is U3's PREDICTED mover list.

### 6.3 Its identity and timing gate (U3)

- **Bytes**: `scripts/emit_sweep.py` REF = U3's base over the corpus and `make test-axes`: every NON-mover byte-identical; the sweep's diff list equals the re-count's predicted movers (a difference either way is a finding).
- **Answers**: the three-way self-oracle on the expanded corpus (row 3 on; row 3 denied, i.e. today's VM; libpcre2), `tests/lookaround/run_lookaround_diff.sh` in both builds, the D27 corpus `tests/lookaround/d27/` and a D27 spec-first author's new cases for the shapes 6.1 admits (blinded from `src/`).
- **Timing**: the moved bench cells (at most 12 by the census, the re-count's number governs), default vs the deny, in a Frank-cleared window, never 20:00-01:00. No moved cell slower beyond the gate's allowance -> the deny is INTERNAL (register row 15, D195: no public flag for a change that cannot be slower); any slower cell -> the deny is PUBLIC (one bit; 6 free at T, C-54, leaving 5, above register row 8's hard trigger of 4) and the cell is named in the spec.
- **abi**: the priming walk, the start-index table and the forward distance table are new emitted text in moved artifacts: one abi bump, the next number at landing, with every reader of the number found by grep (D76/D94) and `make test-codegen`, registry, codegen and rxtsource suites run.
- **Spec (D80)**: the moved `RX_ENGINE` values (A-VERDICT: "a later value change is a D80 event"), the deny (`docs/spec/` axes and, if public, the options page), and the lookaround module's engine sentence, in the same change.
- **Sabotage**: plants (ids the next numbers at landing): the payload dropped from the key (wrong answers on `(?=ab)` vs `(?!ab)` merges); the tentative accept treated as certain (prunes the shadow or accepts unresolved: `a(?=bc)b?` on `ab` must stay `nomatch`, R-2); the END view skipping resolution; priming skipped (`(?<=foo)bar` from `from = 3` on `foobar`); the accept distance ignored (reports the tentative point's scan position). Each with a witness REACH-checked.
- **Deletes**: for every moved artifact, the VM's inline lookaround body and the superset erasure; nothing else (A_CTX, `vm_look` and the fallback row stay for the rest).

### 6.4 e2-placement, both sides (REQ-OPEN)

What E2 is (endmark.md §1.3, §2.2, §4): a path-final positive lookahead `X(?=Y)`, Y bounded, rewritten at the AST to `X END_MARK Y'` (pass after `pcrec_discharge_atomic`, before `pcrec_callgraph_build`, §4.1; node `A_ENDMARK`, §4.2), the forward machine giving each lowered path an `ACC(b)` with the mark distance (variable Y through a distance-counter product, §2.2); the VM reporting the mark; captures inside Y "lower naturally" (D164 add. 1).

The fact this design adds: **on the DFA side, E2's machine is this mechanism's path-final case.** A path-final lookahead is an obligation whose host thread reaches ACCEPT immediately after crossing `N_CHK`; the thread then holds a tentative accept whose `dist` counts Y's bytes, and its discharge reports `pos - dist`: endmark.md §2.2's `ACC(b)` and "pos − b[state]", by another route (READING: the two DFAs are language- and end-equivalent; an oracle comparison of the two at U4, if built, is the control). So the DFA half of E2 is not a second mechanism to build once U2 exists.

- **Side A, E2 a ROW (the manager's lean; this design's leaning, refined)**: row 2 of the table (2.1), chosen before row 3 for a path-final bounded positive lookahead, PER ARTIFACT (D164 add. 4/5: every path-final bounded lookahead of the artifact, and a `$` in it lowers too). Its DFA column is the product (no `EolLower`-tail lowering of Y, no second NFA construction); its VM column is E1's `A_ENDMARK` rewrite, whose pass ACTS on the recorded row and never re-decides (one decision site). What row 2 buys that row 3 does not: (a) a VM artifact (captures elsewhere, a backreference) whose path-final lookahead becomes consumption, so its hybrid prefilter is exact (`pcrec_cand_lang_exact` holds, endmark.md §2.2) and `Vm.mrl_win` can arm; (b) captures inside Y on the VM report naturally; (c) the necessary run grows by Y's bytes (endmark.md §3.1: `item` -> `item done`). U4 needs E1's node and pass (unbuilt) and moves VM artifacts' bytes (a mover unit of its own: its own re-count of endmark.md §3.1's populations, 22 corpus + 2 bench, refreshed).
- **Side B, E2 SUPERSEDED**: row 2 is not added; row 3 takes every path-final bounded lookahead in DFA artifacts (U3 moves `item(?= done)` and the 22 corpus patterns where nothing else holds them on the VM); `A_ENDMARK` is never built; (a)-(c) above are lost for VM artifacts, and captures in Y wait for the tagged-checker row (U6).
- **Leaning: A**, because (a)-(c) are reachable by no other row and the row costs one decision site, not a mechanism. U4 is independent of U3 except through the table and U2's machine.

## Part 7. Interfaces for the predicate-only pieces (what they need from the node and the product)

### 7.1 Holes (S17, S29)

From this design they need: a place to stand in the tree before resolution (a hole is resolved before lowering, resolve-then-insert, so the product never sees one); the case field of the family node (5.4) for an explicit flag at the hole (category 2). The design-level choice between a forced-splice call (`CALL_SPLICE`) and a tree copy stays the hole unit's (S17's hazard: a copy duplicates the callee's `A_CAP` nodes). The engine-answer table (2.3) already answers a spliced call's mask, so a hole as a forced splice needs no new engine row. `${X}` inside a predicate literal vs module `vars` (`A_VAR`) is the front end's literal parser's choice (S29).

### 7.2 The front end (S24)

It needs: the two node kinds (1.2, 1.3) with their payloads; the lowering table to accept a front-end-written node (it writes `row` by calling the same table walk, never a row number of its own); the case mark writer contract (5.1: every class it builds carries a recorded mark); for formability at the DEFINITION (collision 2), the checker builder (3.3) and an emptiness test on a product of two DFAs (`pcrec_dfa_pair_matches_nothing`'s shape, completed and reachable-only): a call into `ir`, so the front end sits ABOVE `ir` in the layer order or that edge is written down by name (C-57). The contract document for the AST as a two-writer seam and its binding test are the front end's (S24).

### 7.3 The place-walk (S5)

It needs: `eval_at` on both kinds (1.2, 1.3) as its stop set (it descends into WHERE_PLACED nodes, r121 F3, and stops at WHERE_WRITTEN ones, setting their closure field); the mark (5.1) on every edge it widens or narrows; the fold table's inputs recorded on the node (`ClsContrib`, the UCP and encoding state) so it asks `fold_rows[]` unnarrowed (S5, category 2).

### 7.4 The equivalence tool (`--compare`, S12, S22)

It needs no node (ARCH R4). It needs: two whole-pattern DFAs from the existing builders; a COMPLETE operation and accept inversion (the toolkit's complement), a pair product and a reachable-only emptiness walk (S12's machine layer: `pcrec_dfa_accepts_nowhere` on the product, or the pair test). It holds for both answers of compare-means: SET mode is (X & ~Y) and (Y & ~X) both empty; a reported-match mode is a second, priority-aware construction (the product of the two priority DFAs comparing reported ends), its own unit if ruled. Its CLI surface waits for [IFACE-PUSH] (register row 8). Its first client is its trigger (ARCH unlocks).

## The units, in dependency order

"Needs" only; main orders (D193 add. 6). Every unit runs `python3 scripts/m6read_check_sab_anchors.py` and re-anchors what it names.

| unit | content | needs | gate | binding checks | deletes |
|---|---|---|---|---|---|
| **U1** lowering-row record | 2.1's table SHAPE (action record, evidence struct, `row` on A_LOOK, reach column, rows 1 and 4 only), 2.3's readers (nfa.c's arm reads `row`; erase column; `engine_answer_rows[]`) | nothing | byte identity: `emit_sweep.py` REF = base (with `--no-captures`) + `make test-axes`; no abi event | 2.4's list | the `CALL_SPLICE` hand test; the caller-side fallback construction; the kind-level erase read for A_LOOK |
| **U2** the mechanism, dark | 3.1 (`NfaLower`, `N_CHK`), 3.2 (payload, `gchk`, accept record, memo-key join), 3.3 (checker builder), 3.4 (closure/step tables), 3.5 (fourth `refine_by`), 3.6 (priming and the start-index and distance tables in the emitter); row 3 present but reached ONLY through a test-only lever (`--harness=` arm, the owner's flag-follows-caller-effect rule: a wrongness-risk change gets a test-only lever) | U1 | default compiles byte-identical (`emit_sweep.py` + `make test-axes`); the lever's three-way oracle over `tests/lookaround/` + `d27/` + 6.3's cases; a D27 spec-first author; a state-count table (lever on) for the census's 98 fixed-width cases against eng_look_census.md's numbers (an INDEPENDENT model: lookbehind 3-10 states) | `clo_walk` S341, `clo_open` S262, `ctx_vec_of_byte` S337, `isl_set_index` S3034 (dfa.c; re-run, re-anchored if moved); S3599 (minimize.c keys on the widened accept value); emit_dfa.c's 205 rows (anchor check); 6.3's new plants written here with lever witnesses | none (dark) |
| **U3** [ENG-LOOK] engine move | row 3 admitted by default (2.1); the deny; spec hunks; abi bump | U2; the D193 re-count (6.2) finding at least one mover; PR-2 NOT needed (2.2) | 6.3 in full | U1's `look-row` sabotage row now reaches its default witness; 6.3's plants re-aimed to default witnesses | the inline VM body and the superset erasure for every mover |
| **U4** E2 as a row (only if e2-placement = row) | row 2; E1's `A_ENDMARK` node and pass acting on the recorded row; the VM reporting the mark | U1, U2 (its DFA column), E1 (endmark.md §4.1-4.2), the owner's placement | its own mover gate (endmark.md §3.1's populations re-counted); bytes; three-way oracle | endmark.md §R.7.2's plants | the VM's lookaround code for path-final bounded lookaheads in VM artifacts |
| **U5** tag edges ([ENG-TDFA] / set 1) | Part 4: `tags` in the lowering record, `N_TAG`, payload `tags`, `ops` column, accept final ops, the refinement's op-list input; PR-4 fires | U2 (the payload); PR-1 if [DFA-MIN-FAST] has landed (it takes op lists), else Moore takes them | default byte identity; [ENG-TDFA]'s own oracle | `ast_bare`'s readers; PR-4's list (emit_dfa.c 205 rows, S3599) | `ast_bare`'s invisibility in tag-on builds |
| **U6** tagged checker; unbounded lookahead | the obligation's nested thread list, the first-path rule, the shadow set (Part 4); the tentative end as a tag | U5; the re-count of the 88 capture-in-body patterns (r121 F7) | its own mover gate | its own | the VM body for moved capture-bodied lookarounds |
| **U7** the consuming kind and the SPAN row | 1.3 (`A_BOOL`, kindrow row, 80 switch arms, visit arm, S19 rules under [FACT-READS]); the SPAN `N_CHK` pair; the table's SPAN row | U2; its first writer (the predicate front end, S24) | default byte identity (no pcrec writer) + the front end's oracle (andspike's callout oracle, the spikes' backtracker, GFF §5.1) | register row 5's per-pass rows; desc.c `pcrec_ph_node` | none |
| **U8** case mark, set 1 | 5.1-5.3 | the front end's first writer (BB phase 1) | default byte identity; the "no UNRECORDED mark" walk | mod_modifiers.c's rows by the anchor check | none |
| **U9** the place's closure (category 2) | 5.4: `NState.mark`, the closure field, the orbit refinement, the place-walk's stop set (`eval_at`) | U7, U8; and-edge-mark and minus-i-over-result ruled | the predicate side's witnesses (r121's model, r123's runs) | its own | none |
| placed, not built: **vm-checker** (A-REV S3 and its forward twin) | the table's `vm-checker` row; its machine an S1M entry (3.3) | U1, U2's builder; A-REV S3's own chain (S1, S1M, [ROWCONJ], vlookbehind's adopting revision; arev.md §4.1) | A-REV S3's | arev.md's | arev.md's |

## The design step's checklist (ARCH "What the design step must decide"), answered

| item | answer | where |
|---|---|---|
| S1/S3/S20/S32: one kind or several; A_LOOK becomes or lowers into it; evaluation point by origin; case closure field or kind; kindrow rows; visit's child shape | two kinds by structure (A_LOOK stays, `A_BOOL` added with its first writer); A_LOOK LOWERS INTO the family's checker rows; `eval_at` a field by origin, built with the place-walk; the closure a FIELD; `A_BOOL`'s kindrow row proposed; visit arm stated | 1.1-1.3 |
| S4/S28/S31: mark and as-written layout; one as-written slot; class mark vs `u.bref.caseless`; generic copies | `CaseMark` with UNRECORDED = 0; `u.cls.mark/written`; one accessor over `u.ctx.written` and `u.cls.written`; the mark BESIDE `caseless`, not merged; copies checked | 5.1-5.2 |
| S5 (category 2): fold inputs on the node; the place-walk | OUT OF SCOPE (interface only); owner: U9 / the place-walk unit | 7.3 |
| S6/PR-2: action record, evidence type, chosen row on the node; product and VM-checker admission; byte-expressibility owner; E2 | 2.1; the walk stays at the port, PR-2 does not fire for row 3; row 1 owns byte-expressibility, row 3 does not need it; E2 both sides | 2.1, 2.2, 6.4 |
| S7: mask per row; un-discharge on overflow | `engine_answer_rows[]` with both-direction masks; no un-discharge (D67 trigger not met) | 2.3 |
| S9: component slot and kinds; per-edge marks in the product; memo key; payload slot; obligation component | per-thread payload (obligations, `dist`, `tags`) + per-state `gchk` + accept record; marks on `N_CLASS` and a payload closure flag + orbit refinement (U9); memo join listed; obligation rules as two tables | 3.2, 3.4, 5.4 |
| S10/PR-1: algorithm; alphabet refiners one primitive; op-list input | algorithm: [DFA-MIN-FAST]'s (out of scope); the checker sets are a fourth `refine_by` call kind; YES, op lists are the refinement's input | 3.5, Part 4 |
| the automaton type | functions over today's `Dfa` for the DFA host (checkers are minimized `Dfa`s built by today's builder, prune off); [AUTOMATON-KIT]'s plain automaton is NOT needed by U1-U4; its complement/completion pieces are the equivalence tool's (7.4) | 3.3, 7.4 |
| S12: which never-match layer the tool calls | the machine layer on a reachable product; the fact stays one, the product joins as a prover | 3.8, 7.4 |
| S13/S26: roles and requests of a checker entry; add. 4 for the product; one rung | only the VM-host row stores (role "checker", direction, form); one lowering per artifact holds with no exception; no new rung | 3.1, 3.3, 3.7 |
| S14: erase column values; readers restated | the column per (row, engine) in 2.1; readers ask the same question, A-FACTS not carried | 2.3 |
| S16/S30: VM-call record; part mechanism | OUT OF SCOPE (placed): A-REV S3's design (arev.md §2.3's part, the four MEMBERS) is the record; one part mechanism | units table |
| S17/S29: hole as splice or copy; `${X}`; several/zero values | OUT OF SCOPE: the hole unit's; the interface it needs | 7.1 |
| S19: width and required-run rules for an operator node | intersection of ranges; union of required runs; declared under [FACT-READS] | 1.3 |
| S21: size-policy outcomes and their sites; plan units vs bytes; new rung or existing | regex text: existing caps and declines, no rung (vm-fallback confirm side); the other outcomes' sites listed; states, not plan units | 3.7 |
| S22/S23: `--compare` spelling; deny rows public or internal | `--compare`: OUT OF SCOPE (the tool's unit, [IFACE-PUSH]); the product deny: internal unless the timing check finds a slower cell (D195) | 6.3, 7.4 |
| S24: front end layer, formability call, contract, text form | OUT OF SCOPE: the front end's; the interface it needs | 7.2 |
| Unicode alphabet; case closure under UTF-8 | byte classes plus the checker's byte sets (no island for a lookaround body); the closure's orbit beyond ASCII is REQ-OPEN case-relation-beyond-ascii | 2.1, 5.4 |
| the tests | libpcre2 + forced VM three-way, the D27 corpus and a new D27 author, andspike's oracle for `A_BOOL` | standing question 2, 6.3, units |

## Open questions for the owner (also in the lane report)

1. **e2-placement** (refined both sides in 6.4; leaning A, a row whose DFA column is the product and whose VM column is E1's rewrite).
2. **vm-fallback-regex-text** (CONFIRM; designed on the confirm side, 3.7).
