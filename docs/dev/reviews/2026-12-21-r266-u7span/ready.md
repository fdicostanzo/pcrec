# CRITIC ready: u7span (r266)

## Findings

Paths below are relative to `R/tree`. "The model" is my copy, `R/ready/x/docs/m/spanmodel.py`, with extra PLANT values (`R/ready/plant.py`, `plant2.py`); unplanted it still gives 0 wrong of 82,560 on ctx.

### READY-1  U7c's state-count pin (2 for `/^a|b/ & /./` SEARCHED) goes red under none of U7c's own plants
CONFIRMED.  Severity: design (a check that cannot fail).  Effort: S.  Blast radius: U7c's gate.
Where: span_row.md "Build units", U7c gate cell; checkers.md:791 (the row it was copied from).
Evidence: `R/ready/x/docs/m/pin.py`, built/minimized states of the search machine:
| plant | `^a\|b & .` | `a+ & (aa)*` | `(a+ & (aa)*)b` |
|---|---|---|---|
| none | 2/2 | 4/4 (reverse 3/3) | 5/4 (reverse 4/4) |
| TEST keeps its member | **2/2** | 4/4 | 4/0 |
| dead rows swapped | **2/2** | 4/4 | 5/4 |
| accept resolves early | **2/2** | 2/2 | 3/3 |
| reverse pair dropped | **2/2** | 4/4 (reverse 2/2) | 5/4 (reverse 3/3) |
The bare host `[ab]` also reads 2/2. The pin was written for the PEEK member ("which overflows without the drop", r136 K1); this design resolves `^` before lowering, so there is no PEEK member and the pin now says nothing about the span rows.
Fix: pin `(a+ & (aa)*)b` (search and reverse) and `a+ & ~a` as well; say the old pin only guards the resolver.

### READY-2  The plant "TEST not dropping its member" is invisible to the largest family, and is seen only through text AFTER the span
CONFIRMED.  Severity: design.  Effort: S.  Blast radius: U7c's plant list.
Where: U7c plants; "The rows", ACCEPT line ("cannot occur: assert").
Evidence: `PLANT=nodrop run_span.py core 2` -> machine-wrong=0 of 289,304. ctx -> 2,435 of 82,560 (first: `${a? & a*}[abc]?` on `b`). anch -> 13,670 of 169,592. The model disables its own ACCEPT assertion under any plant, so these are answer counts. In the build the assertion would catch it on core, but only if it is there: `pay_pending` at ACCEPT today means a TENTATIVE accept (dfa.c, `pay_pending`'s comment), not an error.
Fix: name the ACCEPT assertion as part of U7c's content, and give this plant a ctx witness, with the assertion's own plant separate.

### READY-3  The callout oracle must switch off three PCRE2 optimizations; copied from product_check.c as told, it gives wrong expected answers
CONFIRMED.  Severity: answer (of the oracle).  Effort: S.  Blast radius: U7c and U7d gates, the D27 cells.
Where: U7c "product_check's shape with a libpcre2 callout oracle"; tests/core/product_check.c compiles its reference with options 0 (or PCRE2_UTF).
Evidence: `R/ready/opt.py`, host `(H)(?C1)`, operand judged in the callout:
| host & operand, subject | NO_AUTO_POSSESS, NO_START_OPTIMIZE, NO_DOTSTAR_ANCHOR | default options |
|---|---|---|
| `.*` & `b.*`, `ab` | (1,2) | no match |
| `.*?` & `b`, `ab` | (1,2) | no match |
| `.*` & `b`, `aab` | (2,3) | no match |
| `a+` & `a`, `baab` | (1,2) | (2,3) |
The model used them (studies/andspike/p2cb.py:33 `NO_OPT`); span_row.md never says so.
Fix: one sentence in the U7c gate naming the three options, and `.*` & `b.*` on `ab` as the oracle's own control row.

### READY-4  No unit builds the test-only entry that U7a, U7b, U7c and U7d all need
CONFIRMED.  Severity: design.  Effort: M.  Blast radius: every unit's tests.
Where: "First writer" (test-only entry, "leaning" for U7a-U7d) against the "Build units" table, whose content cells never list it.
Evidence: U7a wants "a unit test that builds two" bodies, U7b "a unit test per refusal", U7c three enumerated families, U7d "emitted code run end to end" and D27 cases. product_check.c's hook does not carry over: it runs inside a compile forced to `PCREC_ENGINE_VM`, frees its machines, and lets the original tree finish on the VM. An `A_BOOL` tree cannot finish there (refused), so refusals, engine selection and emission need a hook that RETURNS the new tree. The D27 author, denied `src/` and `tests/`, needs a textual way to write `H & [~]B`; none is named.
Fix: put the entry in U7b's content: its input form, that it returns the tree into the ordinary pipeline, and how it reaches emitted C.

### READY-5  Three plants have no witness that reaches their site in the unit that lists them
CONFIRMED (a, b by reading and by run; c by reading).  Severity: design.  Effort: S.  Blast radius: U7a-U7c sabotage rows.
Where: the plants column.
Evidence:
(a) U7a, "entry keyed by source alone, so two bodies collapse": in U7a every source is an `A_LOOK` with exactly one body (`chks[k].look->l`), so keying by source and keying by body are the same function. `nfa_chk` and `chk_find` are static (src/ir/nfa.c:870, :899). Only a node with two bodies shows it, and that is U7b's kind.
(b) U7b, "the discharge ignoring TEST (witness `(?>\d+) & /^\d$/` on `12`)": there is no span machine until U7c, so no subject can be run. What U7b can observe is refused-naming-the-group versus not refused. Since U7b has no lowering, every `A_BOOL` program must be refused there for some reason, so the test must compare the REASON, not the exit code.
(c) U7c, "an erased checker accepted": U7b already refuses every operand that would erase (atomic, lookaround, callout), and `checker_build` passes `collapse = false` (src/opt/dfamemo.c:336), so the remaining erasure, a collapsed count, cannot arise. Deleting `bn->erased == 0` stays green. In the model an erased counted operand is visible (core 11,323 wrong of 289,304; ctx 0 of 82,560, no counted operand there), so the witness exists only if the test enters below U7b's refusals.
Fix: move (a) to U7b; restate (b) as a refusal-text test and keep the `12` subject for U7d; for (c) name the bypass (a tree built below the refusals, body `(?>a|ab)`) or drop it.

### READY-6  "Possessify is not exposed until a VM route exists" is wrong: the atomic discharge runs its survey on every program that has a cut
CONFIRMED (code and today's behaviour).  Severity: answer.  Effort: S.  Blast radius: any `(?>X)` or `X++` standing BEFORE an `&`.
Where: "The first path is not enough", last paragraph; U7b plant "a PATH reader treating the node as absent" (no witness given).
Evidence: `pcrec_discharge_atomic` (src/opt/atomic.c) calls `pcrec_poss_survey`, whose follow comes from `first_of` and the position automaton, the two PATH readers (possessify.c:479, :1036). It runs before engine selection (compile.c:3151 against :3221). Today: `(?>a+)b` -> `dfa` (discharged), `(?>a+)(?:a)b` -> `vm` (kept). So for `(?>a+)${a & a}b`, a reader that sees the `&` as absent takes the follow as {b}, discharges, and the program answers (0,3) on `aab` where the cut forbids any match.
Fix: delete the sentence; name `(?>a+)${a & a}b` as the plant's witness (must be refused naming the group; the plant compiles it).

### READY-7  Two of the four readers told to "ask about sides instead" must not change: the memo bypass and kset's frontier
CONFIRMED by reading.  Severity: answer.  Effort: S.  Blast radius: U7a refactor 3, harmless in U7a and live from U7c.
Where: "What is not needed" ("the machine-fact record, `prime_build`, the memo bypass, kset.c's frontier"); refactor 3.
Evidence: the memo bypass (dfamemo.c, `nfa->nchk ? NULL : cx->dfa_memo`) has nothing to do with priming or distances. Its comment gives the reason: the payload table and checkers live in the attempt's arena, so a restore "would point at freed storage". And `nstate_same` does not compare `chk`, "by construction", because a checker-bearing NFA never enters the memo, so two NFAs that differ only in an operand compare equal. A span-only NFA let in breaks both. kset.c's `wdrain` passes `N_CHK` as an assertion and sets `asrt`; a TEST is an assertion too, so that arm is already right for spans.
U7a's byte gate cannot see this (no span-only machine exists), and no U7c plant covers it.
Fix: strike those two from the list; add a U7c check that a span-only build reports no `memo=hit` on the build trace.

### READY-8  Refactor 4 makes one record answer two different questions, and `decline-product` would then fire on a span
CONFIRMED by reading.  Severity: design.  Effort: M.  Blast radius: U7a (the split) and U7d (the behaviour).
Where: refactor 4, "The product record says 'a checker source', not 'a lookaround'".
Evidence: readers of `Ctx.product` / `pcrec_look_product_bearing`, by what a span-only program needs:
| reader | wants spans counted? |
|---|---|
| `look_cells_charge` (src/ir/dfa.c:479) | yes, or `&` has no 16,384 budget |
| `look_lb_pass` gate (src/opt/dfamemo.c:511) | no ("must skip span checkers") |
| `fit_decline_product_applies` (src/core/compile.c:1393) | no: its retry denies the lookaround row, the span is still there, and nothing was gained |
| the CAND_TRACE invariant "after the decline, not product-bearing" (compile.c:3231) | no: it would fail on every program with a span |
| `ix_product` (island exclusion) (src/opt/select_engine.c:480) | yes |
| `forces_attempt_look` via `first_lb` (select_engine.c:557) | no |
Fix: two accessors, "bears any checker" and "bears a lookaround product", with this table in U7a. Add a mixed U7d witness: a lookbehind over budget beside an `&`.

### READY-9  Keying `chk_find` on the body alone merges checkers that must stay apart
CONFIRMED in the model, SUSPECTED for the build (needs a writer that places one body pointer twice; a predicate binding used twice is the natural case).  Severity: answer.  Effort: S.  Blast radius: U7a refactor 1.
Where: refactor 1, "`chk_find` keys on the body".
Evidence: keyed by body, ctx gives 3,540 wrong of 82,560 (`A & ~B & B` loses a polarity). Keyed by body and polarity, still 292 wrong: a nested span with the same operand shares its member, and the inner START replaces the outer one (`${${a+ & (aa)*}a+ & (aa)*}` on `aaa`: definition no match, machine (0,3)).
Fix: key on (source node, operand index). That is still answer-identical for lookarounds, and repeat copies still share an entry.

### READY-10  Refactor 5 misses the refusal that `&` will meet most: the cells-budget text has its own wrong advice
CONFIRMED.  Severity: doc (user-facing advice).  Effort: S.  Blast radius: U7a refactor 5, U7d's budget refusal and plant.
Where: refactor 5 and "Engines and refusals" name only `dfa_way_out`.
Evidence: `refuse_look_cells` (src/ir/dfa.c:372-380) does not call `dfa_way_out`. It prints "the lookaround DFA exceeds its cells budget (... raise with --max-lookaround-dfa-cells, or deny it with -fno-long-lookaround-dfa)". For `&` the noun and the second advice are both false, and the U7d plant "a refusal advising `--engine=vm`" does not look for it.
Fix: refactor 5 covers `refuse_list`, `refuse_states`, `refuse_k7` and `refuse_look_cells`; U7d's test greps for both wrong advices.

### READY-11  A lookaround or `\b` in the HOST, or beside the span, is neither refused nor tested
CONFIRMED (absence).  Severity: answer risk.  Effort: M.  Blast radius: U7c's families.
Where: "Lookarounds and `\b` inside an operand" covers operands only ("anything to its right"); checkers.md:406 says a non-span obligation pending at TEST "cannot occur: ... refused before lowering".
Evidence: nothing in span_row.md refuses `/a+(?=b)/ & ~/aa/` or `(?<=ab)c${...}`. All 13,768 programs in run_span.py's three families contain no lookaround and no `\b`, and the model has no node for one. So one thread carrying a lookahead obligation AND a span member, priming with a span in the machine, and the two tables' different accept rows meeting in one `obl` list are all untested by U7c as written.
Fix: either refuse a host-side lookaround in U7b, or add a mixed family to U7c (pending lookahead across TEST; lookbehind before START; both directions; nonzero start).

### READY-12  "All five machines" does not match the tree: there is no whole-match machine, and three builds are unnamed
CONFIRMED.  Severity: design.  Effort: S.  Blast radius: U7c's gate.
Where: "Where it applies"; U7c content "all five machines".
Evidence: dfamemo.c's build sites are search, attempt, match-here, retry, reverse, three revend builds and landmark. None is a whole match; D77 rules that the idiom `(?:P)\z` stands for it. product_check.c has no whole machine either. An outer `\z` is not a span anchor, so it stays a context node beside the span nodes, a mix no listed family contains. Not named by the design: ENG_ATTEMPT (`^x${...}`), and the revend builds, where pcrec_build_nfa makes end-mark tails with `look = PRODUCT` an internal error (src/ir/nfa.c:1312), so `${...}$` must take the unmarked route.
Fix: say WHOLE is tested as `(?:P)\z`; add one `^`-headed and one `$`-tailed program per family, and state the lowering record each build site uses for a span.

### READY-13  The libpcre2 oracle shares the anchor resolver for host anchors, and the build drops the arm that did not
CONFIRMED.  Severity: design.  Effort: S.  Blast radius: U7c and U7d gates.
Where: Standing question 2 admits that the host pattern goes through the resolver; the U7c gate lists the callout oracle alone.
Evidence: spanmodel.py `P2` renders `hostprep(a)`, which calls the same `resolve`. In the model the definition arm covered this. With "some paths" resolved as "every path", anch gives 6,835 wrong of 220,160; as "no path", 16,626. An oracle built from the resolved host would agree with the error wherever the anchor is in the host.
Fix: keep the definition arm as the second oracle for host-anchored programs (checkers.md's U7 row already asks for a backtracker beside the callout), or judge a host anchor in a callout by position.

### READY-14  U7a's "product_check unchanged" and its silent list of sabotage rows are both wrong
CONFIRMED.  Severity: maintenance.  Effort: S.  Blast radius: U7a's landing.
Where: U7a gate; no unit names an existing sabotage row.
Evidence: `reach_agree` reads `k->look` (tests/core/product_check.c:960). It stops compiling if the field is replaced, and once a span entry exists `pcrec_look_reach_chars` is an internal error on it (ctxnode.c:236). Its `sd = k->side == CHK_UPCOMING` also counts a third side as consumed. Rows anchored in what U7a moves (anchor_map.py): S3789, S4414 (`nfa_chk`); S746 (`nfa_look`); S3995 (`pcrec_nfa_side_reach`); S3893, S3897, S3996 (`checker_build`); S4436, S4437 (`look_lb_pass`); S4480 (`pcrec_build_min_dfa`); S3896, S4006 (the `ix_product` exclusion row). S3897, S3995 and S3996 spell `->look` in their edit text, so they fail to apply or to compile even where their anchor line survives. U7c adds S3782 (`chk_resolve`), S3816 (`resolve_into`), S3790/S3796 (the marked pair).
Fix: list these rows in U7a and U7c; the gate reads "product_check's counts unchanged", not the file.

### READY-15  The third side is read wrongly by two-way tests the design does not list
CONFIRMED by reading.  Severity: answer.  Effort: S.  Blast radius: refactor 3 and U7c.
Where: refactor 3's list of readers.
Evidence: `pr->upcoming |= !cons` in `prod_open` (src/ir/dfa.c:1691) treats every side that is not CONSUMED as UPCOMING. Then `facts.resolves = sc.pr->upcoming` (:4040) gives a span-only reverse machine a RESOLVE phase and edge reads. A span also makes `d->facts` run the distance walk. Other side readers: dfa.c:1841, 1849, 2052, 2093, 2689 (a switch, compiler-checked), 3755; dfamemo.c:354 (right by luck: only CONSUMED gets the suffix wrap); nfa.c:917, 1660.
U7c's "reads as unprimed with no distances" does not mention `resolves`.
Fix: refactor 3 lists `prod_open`; the U7c gate reads "unprimed, no distances, no RESOLVE states".

### READY-16  What checkers.md's U7 row binds and the five units drop
CONFIRMED (row compared cell by cell).  Severity: design.  Effort: S.  Blast radius: the split.
Where: checkers.md:791 against the "Build units" table.
| binding in the U7 row | in the new units |
|---|---|
| the `attempt-look` helper's `A_BOOL` arm, witness `/(?<=ab)c${/^x/ & /x/}/` SEARCHED `abcx` (2,4) [r136 K2] | named in the "sketch says" table, then in no unit; witness gone. It matters if the resolver runs after selection, since `bot_outside_looks` would see the inner `^`; the design says only "before lowering" |
| desc.c `pcrec_ph_node` | same: in no unit's content, gate or plant |
| possessify's two PATH readers | a plant, no witness (READY-6) |
| register row 5's per-pass rows ("RIDES FIRST, per pass"), rows 4 and 23 | not mentioned |
| the spikes' backtracker and GFF §5.1 beside the callout oracle | one oracle left (READY-13) |
| the PEEK drop's pin | kept, now empty (READY-1) |
| `/(?:${/^a/ & /./})+/`, `/^a\|b/ & /./`, the nested-span cell | kept, through U7d's "the U7 row's cells" |
Fix: one line per dropped item: which unit carries it, or why it is void. State the resolver's place in the pass order (before the discharge at compile.c:3151).

### READY-17  Content sits in two units or in the wrong one
CONFIRMED (text).  Severity: doc.  Effort: S.  Blast radius: the briefs for U7b and U7d.
Evidence:
- "altnf's rewrites keep path order by my reading ...; U7b's D27 cells check it": the U7b row has no D27 cells, and U7b cannot run a match. The D27 author is in U7d. So the one claim made "by my reading" has no check in the unit that relies on it.
- "the refusals" (U7b) and "VM refusals, the budget refusal", "one refusal test per reason" (U7d) overlap. A surviving cut in a host is "refused because it needs the VM", which is U7d's, yet U7b's plant depends on it.
- "an arm or a decline in every kind switch" (U7b) and "host-only fact arms" (U7d) name the same arms in req.c, widths.c, startset.c, startanch.c, endwin.c and desc.c. The discharge in U7b reads widths and first sets, so they cannot wait for U7d.
Fix: U7b owns all arms (host-only) and every refusal that is not a size; U7d owns size, the engine row and emission. Move the altnf check to U7d, or to U7c with a named `&`-over-alternation family.

### READY-18  An `&` inside an operand is not in the refusal list
CONFIRMED (absence).  Severity: design.  Effort: S.  Blast radius: U7b refusals.
Where: "Interim" refusals across "The mechanism"; the table's "nested spans" row nests in the HOST only.
Evidence: an operand holding a span lowers under `checker_build`'s record with `look = NFA_LOOK_ERASE`. By the proposed kind row that records `NFA_ERASED_LOOK`, so `bn->erased == 0` fails and the user gets "internal error: a checker body outside the product's admission". checkers.md:235 promises "recurse once" for nested bodies, triggered by lookarounds and `\b` only. The model cannot express it (`txt` renders `${`).
Fix: refuse it by name in U7b, or say that a pure `A & (B & C)` is flattened to a chain by the writer.

### READY-19  U7c's families at the model's size, run the way product_check runs, are serial and run twice
CONFIRMED (structure); no time measured.  Severity: speed (of the suite).  Effort: S.  Blast radius: `make test`.
Evidence: product_check is one process that walks its cases in a loop, about 98 case lines today, under a 900 s bound, then runs again as `collide` (tests/core/run_core_tests.sh:282-297). The model's families are 13,768 programs, 12,592 after refusals, and newline and UTF-8 variants come on top: over 100 times the programs, twice, and again under each sanitizer. Its pins are one PASS line per case, which does not scale to this.
Fix: a separate `span_check` with a job count and a serial control, one count line per family (programs, cases, positives, refused), a small slice in `make test` and the full families in an opt-in target.

### READY-20  U7b's "dump of every switch that reaches `A_BOOL` with no arm" duplicates the compiler and misses the sites the compiler cannot see
CONFIRMED.  Severity: design.  Effort: S.  Blast radius: U7b's completeness claim ("U7b visits all of them").
Evidence: with `A_BOOL` appended to a copy of `src/`, `gcc -Wswitch` names 83 AKind switches and `-Wswitch-enum` finds none with a `default:`. So `make strict` already fails on every missing arm, and the 85 grep lines are those 83 plus two comments (internal.h:1464, :2208). Not covered by any switch: 163 lines in 27 files that test the kind with `==` or `!=` (for example nfa.c:111/:120, altnf.c:539-548, emit_vm.c:1431, req.c:1001, :1390, :1493-1550, select_engine.c:254-318). There a new kind silently takes the "not that kind" branch.
Fix: replace the dump with "strict is clean", and list the equality sites with one word each (right / needs a test).

## PROBED-AND-HELD

- Counts the design cites: `case A_LOOK` 85 lines in 29 files reproduces exactly; the kindrow proposal compiles in place.
- Kind switches: 83, all without `default:`, so none can miss `A_BOOL` silently (gcc on a copy with the new kind).
- Plants the model expresses, on the rows as designed: dead rows swapped is red on core (115,415 of 289,304) and ctx (25,749 of 82,560); the reverse pair dropped is red on core (8,655) as well as ctx; an anchor on some paths called "every path" is red (6,835 of 220,160). These three U7b/U7c plants are well chosen.
- Unplanted controls: ctx 0 wrong of 82,560 on my modified copy. Shortest witnesses found were 0 to 3 characters; the pool is every subject to length 4 over two letters plus 12 longer ones, at most 8 characters.
- Order U7a, U7b, U7c, U7d, U7e: apart from the test entry (READY-4) and the shared arms (READY-17), no unit needs something only a later one builds.
- Default bytes through U7d: no unit gives a public writer, so byte identity is reachable; refactors 1, 2, 3 and 5 are answer-identical for lookarounds as written (each entry has one source, one body, one side). `A_LOOK` nodes are made at two sites (ctxnode.c:281, :312), and the whole-node copies I read (altcls.c, derive.c, revdet.c) do not leave two hosted lookarounds sharing a body, so keying on the body moves no byte today.
- UTF-8 is within product_check's reach: its header says it "cannot see UTF-8", but it has a CK_UTF8 case kind and the checker build runs with the wrap gate off. The header is stale, U7c's request is not blocked.
- Not probed: run time of any gate; the emitted text; whether 16,384 is the right budget.

### Verdict per unit
- **U7a: NOT READY.** Refactor 3 names two readers that must not change (READY-7) and omits one that must (READY-15); refactor 4 needs two accessors (READY-8); refactor 1's key is wrong for its purpose (READY-9); its one plant cannot be reached (READY-5a). All are text fixes, but they change what gets built.
- **U7b: NOT READY.** The test entry has no owner (READY-4), the possessify statement is wrong (READY-6), its answer-level witness has no machine to run on (READY-5b), the resolver has no place in the pass order (READY-16), and host lookarounds and nested operands are undecided (READY-11, READY-18).
- **U7c: NOT READY.** The state pin and one plant do not test what they claim (READY-1, READY-2), the oracle recipe gives wrong answers as written (READY-3), and mixed lookaround and span machines are uncovered (READY-11).
- **U7d: READY WITH LISTED TEXT FIXES.** READY-8's mixed witness, READY-10's second wrong advice, READY-13's second oracle, READY-17's split with U7b.
- **U7e: READY WITH LISTED TEXT FIXES** as a placeholder: it waits on the owner's `first-writer` answer; its gate should say which U7d refusals become user-visible and need spec text.

## End
CRITIC COMPLETE
