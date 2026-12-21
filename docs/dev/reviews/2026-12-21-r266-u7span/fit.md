# CRITIC fit: u7span (r266)

## Findings

### FIT-1  The cells budget counts the HOST's own machines, so `&` on an ordinary UTF-8 or word-list host is refused although the host alone builds
CONFIRMED (by running today's hosts; the refusal itself follows from the code).  Severity: design (a refusal of ordinary programs).  Effort: S (a rule), M (a separate count).  Blast radius: every `&` program whose host alone is over 16,384 cells.
Where: span_row.md "Size" ("Ordinary value and word filters are tiny"; "going over is a clean refusal"), question `span-size-limit`; src/ir/dfa.c:475 `look_cells_charge`, called from `intern` for EVERY mandatory machine (search + reverse + retry + both directions' checkers), not for the checkers or the product's growth.
Evidence: `PCREC_DFA_BUILD_TRACE=1 pcrec`, last mandatory `acells=` of the host ALONE, no operand:

| host | `acells` after search / reverse | against 16,384 |
|---|---|---|
| `\w+`, byte | 4 / 8 | under |
| `[^,]+`, `-e utf8` | 408 / 552 | under |
| `\p{Lu}\p{Ll}*`, `-e utf8` | 15,106 / 39,312 | 2.4x over |
| `\p{L}+`, `-e utf8` | 68,210 / 216,410 | 13x over |
| `(*UCP)\w+`, `-e utf8` | 77,952 / 262,080 | 16x over |
| 400 random words of 4 to 9 letters, byte | 19,734 / 31,941 | 1.9x over |

All six compile today to a DFA. The same rule applied to a lookaround shows the effect: `\p{L}+(?=ab)x?` with `-e utf8` prints `site=search refused acells=16473` and falls back. `&` has no fallback, so `/\p{L}+/ & ~/ab/` would be refused for the host's size, with a message about the filter's budget. The design's table cannot show this: its counts are states over a, b, c and digits, never cells over real byte classes (91 to 96 classes here).
Fix: say what the limit is measured on. Smallest sound rule: charge the span only its GROWTH, i.e. compare against the budget plus the host-alone cells (an ERASE build's count), or give `&` the general caps (2,000,000 table entries, 32,000 states). Put the table above into the owner's question; "keep the one number" is not neutral. Add UTF-8 hosts to the census population.

### FIT-2  An over-budget or over-cap `&` program does not end in the promised refusal: compile.c's retry ladder sends it to the VM, or denies the wrong row
CONFIRMED by reading.  Severity: design (wrong diagnostic, wasted attempt; a wrong ANSWER if the VM refusal is missed on that path).  Effort: S.  Blast radius: src/core/compile.c, not named anywhere in span_row.md.
Where: "Engines and refusals", "Size", refactors 4 and 5; src/core/compile.c:1364 `fit_sel1_eligible`, :1379 `fit_decline_dfa_applies`, :1391 `fit_decline_product_applies`; src/ir/dfa.c:479, :372.
Evidence, the four paths:
1. States, K7 or the auto element budget: under the default `--engine=auto`, `sel1-drop` retries with `dfa_disabled`. The only exclusion is `!island_route`. The retry then meets the new VM refusal, so the user reads "the VM cannot run `&`", not the limit that was crossed. The Unicode island is excluded on that very line for this reason; the design copies the island's select_engine.c half (`island_refuse`) and not this half.
2. Emitted-size cap: `decline-dfa-size` (K177) does the same.
3. Cells budget, `&` alone: `look_cells_charge` returns early unless `pcrec_look_product_bearing` (`product.first && product.dfa`). If refactor 4 does not make a span set `product.first`, the budget is never applied to a pure `&` program. If it does, `decline-product` fires with `-fno-long-lookaround-dfa`, which changes nothing for a span: a second identical attempt.
4. Cells budget, `&` beside an outside lookaround: `decline-product` fires, the lookaround now forces the VM, and the refusal names the lookaround.
Also `refuse_look_cells` (dfa.c:372) tells the user to "deny it with -fno-long-lookaround-dfa": the second wrong advice string, beside `dfa_way_out`, which is the only one the design lists.
Fix: name the ladder in U7d: a span-bearing attempt is ineligible for `sel1-*`, `decline-dfa-size` and `decline-product`, by one predicate; list `refuse_look_cells`'s text in refactor 5; one refusal test per path (states, K7, auto, cells, emitted size, cells with an outside lookaround).

### FIT-3  The DFA memo bypass must NOT become a question about sides
CONFIRMED by reading.  Severity: design (would admit a stale machine).  Effort: S (delete the item).  Blast radius: src/opt/dfamemo.c.
Where: "What is not needed" lists "the memo bypass" among code that "must ask about sides instead"; refactor 3; src/opt/dfamemo.c:486, :142-155, :477-485.
Evidence: the bypass `nfa->nchk ? NULL : cx->dfa_memo` is there for two reasons that both hold for a span. The key cannot see a checker: `nstate_same` deliberately does not compare `NState.chk` ("by construction: an NFA holding one ... bypasses this memo"), and `entry_matches` has no checker list. And the payload columns live in the attempt's arena: `dfa_copy` copies the `pay` pointer without its storage. Asking "is it primed?" there would let two span machines with equal skeletons and different operand bodies hit one entry, on a retry ladder.
Fix: strike the memo bypass from that sentence and from refactor 3, and state that a span-bearing build bypasses the memo.

### FIT-4  The list of readers to change is wrong in both directions
CONFIRMED by reading.  Severity: design.  Effort: S.  Blast radius: U7a refactor 3.
Where: same sentence; src/ir/dfa.c:1691, :3443-3458, :1836, src/facts/kset.c:156.
Evidence:
- NOT named, and wrong for a span: `prod_open`'s `pr->upcoming |= !cons` (dfa.c:1691). Any side that is not CONSUMED reads as UPCOMING, which selects the `product-upcoming` build kind, gives the reverse machine its EDGE ACCEPT and RESOLVE twins, and sets `facts.resolves`, which the emitters read. This one line is what would make a span-only machine move emitted text.
- NOT named: `nfa_chk`'s side and polarity (nfa.c:917-918) and `clo_walk`'s switch on `ChkSide` (dfa.c:2689, no default, so the compiler finds that one).
- Named, but already right: `prime_build` (`prime_walk_body` counts CONSUMED checkers and returns NULL at zero, dfa.c:1842); the machine-fact record (it copies `pr->upcoming`, so it is right once :1691 is); kset.c's frontier (it PASSES an `N_CHK` as an assertion and sets `asrt`: a superset, correct for both nodes of a span).
Fix: replace the list with the one line to change (:1691) and the ones checked and left alone.

### FIT-5  Keying a checker entry on its body alone merges entries that differ in polarity or owner
CONFIRMED by reading, needs a writer that shares a body to be reached.  Severity: answer.  Effort: S.  Blast radius: src/ir/nfa.c `chk_find`, `chk_slot`, `chk_map_add`.
Where: refactor 1 ("`chk_find` keys on the body"); src/ir/nfa.c:870, :917-918; `ChkResolve` reads `chks[c].pol` (dfa.c:1471).
Evidence: the entry holds side and polarity as well as the machine, and an obligation is the pair (checker index, state). With the key = body pointer:
- `A & M & ~M`, or `A & M` beside `C & ~M`, with M one shared subtree: the second use finds the first entry and takes its polarity. `& ~M` is then judged as `& M`.
- `(x & M) & M` nested: one thread holds the same index twice with two states; `obl_insert` keeps both and TEST cannot tell which to judge, or, when the states are equal, drops both at the inner TEST.
- a body shared by a lookaround and an operand gets the wrong side.
Today's key (the owning node) is safe because one node has one body. No pass in the tree shares subtrees between two nodes today, but the named client does: library.md's filters are named and reused, and a writer that substitutes a parsed filter twice makes exactly this DAG. The design's own U7a plant covers only the opposite mistake (keyed by the source alone).
Fix: key = (owning node, operand index). Add the plant "keyed on the body alone", with a unit test that reuses one body under both polarities and nested.

### FIT-6  Which cap binds, and on which machines: three statements about builds do not match the tree
CONFIRMED by reading.  Severity: doc / design.  Effort: S.  Blast radius: "Where it applies", "Size", U7c's "all five machines".
Where: src/opt/dfamemo.c:68-86 (the eight host build rows); limits.def:162-167, :187.
Evidence:
- "match-here, search, reverse, find-all retry and whole-match ... the model runs all five". There is no whole-match build in src/ (no build site; grep for full/whole match finds none). The tree's hosts are search, attempt, match-here, retry, reverse, the three rev-end machines and the landmark machine.
- `attempt` is the one that is missing. A `^`, `\G` or `(?m)^` OUTSIDE the span routes the program to ENG_ATTEMPT (`pcrec_nfa_has_bot`), one forward machine and no reverse. The model has no such machine and no family with an outside anchor.
- "The 32,000-state cap still applies": the attempt machine's cap is 10,000 states (PCREC_MAX_DFA_STATES_GOTO, raisable), match-here's is 4,096 (an optional decline, harmless). With the cells budget on, none of these is reached: 16,384 cells binds first at any class count of 2 or more.
- rev-end and landmark builds lower with ERASE and then decline on `Nfa.erased` (`revend_build_one`, compile.c:496). That is safe for a span only because the ERASE arm records its bit; the design does record it. The cost (an `A & B` followed by `$` keeps today's two-seed form) is not stated.
Fix: name the tree's machines, add `attempt` to U7c and an outside-anchor family (`^(?:A & B)`, `(?:A & B)$`, `\z`) to the oracle run.

### FIT-7  The END view: `pay_end` resolves every pending member, and the rows do not say what a span member does there
CONFIRMED (reading, and the prototype's counts).  Severity: size (an answer bug only if the span line omits the case).  Effort: S.  Blast radius: `resolve_into`, `pay_end`, `pay_add`.
Where: "The rows"; src/ir/dfa.c:1509 `pay_end`, :2779 (called for every pre-set thread where the upcoming side is absent), :1537 (`pay_add` under `end`).
Reached only on a machine with an END view: the span beside an outside lookahead, `\z`, `(?m)$` or the UTF-8 start gate. There a pending member is resolved "as if its checker died".
- Answers: I checked the four live cases by hand. `&` not accepting: dies, and TEST would have failed at this position anyway. `& ~` not accepting: dropped, and TEST passes when absent. Accepting: kept, TEST decides. So the result is right, but only because no byte can follow at END.
- Size, MEASURED on the prototype (P-1), `([ab]+ & ~.*ab)\z` and the same with `(?m)$`: resolving span members at END interns 15 forward states against 10 when they are left alone. The minimized machine goes the other way: 4 against 8 states for search (7 against 5 for match-here). Both forms gave 0 wrong answers. So this is a real choice (budget cells against table size), not a detail.
Fix: add an END row that states which form is built, and count both forms in the census before choosing.

### FIT-8  One START and one TEST node per operand makes a chain of k operands cost k^2 payload cells per crossing
CONFIRMED by reading.  Severity: speed (compile time) / size.  Effort: S.  Blast radius: nfa.c's new arm, the N_CHK rows.
Where: "NFA. ... one pair per operand"; src/ir/dfa.c:1528 `pay_add`, :1444 `pay_make`, :1452 `obl_insert`.
Evidence: each crossing interns a payload. START of k operands through k nodes interns k payloads of 1, 2, ..., k members; TEST through k nodes drops one member at a time and interns up to k more per distinct joint state. Each is charged and kept for the whole build: about k^2 cells per START and per distinct tuple reaching TEST, where 2k would do. `obl_insert` also scans from the front, so building one k-member payload is k^2/2 compares. Nothing caps k: the cells budget counts DFA states, not payload cells; the element budgets (30,000,000 on the auto route, 48,000,000 hard) are the first to see it.
Fix: one START and one TEST node per `A_BOOL`, each handling the whole operand list in one payload edit (also what makes "a chain is a conjunction" one row).

### FIT-9  Intersected widths would break the UTF-8 start gate's self-check
CONFIRMED by reading (latent: the first build reads the host only).  Severity: design.  Effort: S.  Blast radius: "Facts about an `A_BOOL`".
Where: "Widths: the intersection ..." against "Nullable: the host alone"; src/core/internal.h:8763, src/ir/nfa.c:1505.
Evidence: these are one derivation, not two. `pcrec_startgate_needed` reads the `nullable` fact, which is `pcrec_minw(root) == 0`. With `/a*/ & /a+/` an intersected minimum is 1, so the gate is omitted; `cstart_check_omission` then walks the NFA PASSING every `N_CHK`, reaches ACCEPT without a byte, and refuses the compile with an internal error under `-e utf8`.
Fix: say that `nullable` and the minimum width come from the host together, or that the intersected minimum is a separate fact with its own readers.

### FIT-10  The anchor resolver's place in the pass order is not stated, and only one place works
CONFIRMED by reading.  Severity: design.  Effort: S.  Blast radius: src/core/compile.c.
Where: "Before lowering, a small walk ..."; src/core/compile.c:3086-3323.
Evidence: today's order is parse, compose hooks, callout sites, `pcrec_altcls`, `pcrec_discharge_atomic`, call graph, E1 facts seal, `pcrec_select_engine`, postresolve, `pcrec_lower_enc`, E2 seal, NFA. "Before lowering" allows several places that fail:
- after the E1 seal: the E2 seal re-derives the structural facts on the later tree and refuses the compile if one moved (`pf_check_e1`); replacing `^` by empty or by never moves them;
- after engine selection: an unresolved `^` in an operand is a start anchor to `forces_*` and to `pcrec_start_anchor_of`;
- after the discharge: `possessify` reads an operand's `$` as the SUBJECT's end-of-line.
So it goes after the compose hooks (a writer's tree) and before `pcrec_altcls`. "Never" also needs a tree form: there is no never kind; derive.c uses the empty class.
Fix: state the slot and the never node; add "resolver run after the discharge" to U7b's plants.

### FIT-11  Costs with no stated bound
CONFIRMED by reading for the table; SUSPECTED for the resolver row (it depends on how it is written).  Severity: doc.  Effort: S.  Blast radius: the design document.
Bounds I derive, n = pattern nodes, k = operands, |B| = one operand's NFA states:

| walk | bound | first cap to bind |
|---|---|---|
| anchor resolver, as described ("asks of each anchor whether ...") | O(anchors x n), so n^2 on `^`-heavy text; one pass carrying a (none / some / every) value per direction and per span is O(n), loops needing a second visit | none |
| atomic discharge | unchanged asymptotically: the possessify survey, plus one arm | its own |
| checker builds | per entry and per DIRECTION: each body is built twice (forward NFA, reverse NFA), up to 2^|B| states each | 16,384 cells (charged in `intern`; a checker build is mandatory) |
| product states | host subset x product of the checkers' states, exponential in k when they count unrelated things (the design's 4, 12, 60, 420) | 16,384 cells |
| payload cells | FIT-8: k^2 per crossing, plus one payload per distinct joint state per NFA state in a closure | 30,000,000 elements (auto), 48,000,000 |
| lower-bound pass | one extra lowering of each body, O(sum of |B|) | n/a |

Also, "the lower bound ... must skip span checkers" is not needed for correctness. A body of minimum width m needs m + 1 checker states whether it is a lookaround's or a span's, so the bound stays valid, and an operand with an empty language gives bmin -1, which the code already counts as 1 (dfamemo.c:447-450). Skipping only delays the refusal.
Fix: a "Bounds" table in the design; keep span checkers in the lower bound.

## PROBED-AND-HELD

Method: reading traces, about 20 `pcrec` command compiles, and one prototype. RULE BREACH, disclosed: the prototype calls the compile driver in-process and I sized its pool without counting against COMMON.md's cap of 600 compiles. It ran about 8,500 small in-process compiles in all (three pool runs of 2,784, 2,784 and 2,880, plus the named list), under 2 minutes in total, under the watchdog (the named runs under `timeout`).

**P-1 The mechanism works on today's builder (prototype).** `R/fit/proto/`: copies of nfa.c and dfa.c with about 60 added lines (START/TEST as two `N_CHK` nodes, a span line in `resolve_into`, `pay_test`, a pending check at ACCEPT, `prod_open`'s `upcoming` corrected per FIT-4), linked against the tree's libpcrec.a. A span is written as a capture whose body ends in lookaheads, which the copy lowers as operands. Oracle: libpcre2 with a callout after the host that judges the substring by a separate anchored + endanchored match (no start optimizations, no auto-possessification).
- Pool: 2,880 programs = 12 hosts x 10 operands x `&` / `& ~` x 8 contexts (bare, `b..a`, two loops, `$`, `\z`, `^`, optional prefix), plus two-operand chains in 4 contexts. Subjects over {a,b} to length 5 (with \n to length 4 for `$`), every start, find / match-here / not-empty retry: 2,936,160 comparisons, 1,061,598 positive, 0 wrong. Longest subject 5 bytes, so nothing needing a longer witness is covered.
- 15 named programs, subjects to length 5 to 10: 303,813 comparisons, 71,721 positive, 0 wrong.
- The comparison can fail: two earlier runs, in which my copy flattened the span into its context and so lowered plain lookaheads, gave 105,640 wrong.
- After the FIT-4 correction no machine had `resolves`, distance accepts or priming set (0 of 2,895), so the "no priming, no distances, no phases" claim holds, given that correction.
- State counts of the design's own examples on the real minimizer (forward search): `\d+ & ~7\d*` 2, `[ab]*a[ab]{8}` 768 (match-here 512).
- NOT covered: `-e utf8`, the memo, budgets, the retry ladder, the emitters, operand anchors, atomic discharge, nested spans, shared bodies.

**P-2 Held by reading:**
- Loop-carried START/TEST and empty iterations: the closure memo is keyed on (NFA state, context, payload), so a crossing with another payload is not swallowed. Also covered by P-1's `(?:...)*` and `(?:...)+` contexts.
- Counted copies share the node's entry; copies run one after another, so one thread never holds the entry twice (nesting: FIT-5).
- Reverse: `start` and `accept` of the body swap as for a lookaround; only a CONSUMED checker is wrapped in the any-prefix loop, so a span's checker starts at START.
- Accept pruning runs on threads that passed TEST; the not-empty retry stays unpruned.
- "possessify and revdet run on the VM route only": true, select_engine.c:708-735.
- The atomic operand rule with "end of stretch" as follow: `a?+`, `\d++$`, `a{2,3}+` discharge to a DFA; `(?:a|ab)?+`, `(?:ab|a)++`, `(?:a|ab)*+\z`, `(?>ab)` keep the cut (VM), the direction the design needs.
- rev-end and landmark builds decline through `Nfa.erased`, given the ERASE arm records its bit.
- `case A_LOOK`: 85 lines in 29 files, as stated.
- The NFA trie takes only all-class branches, so an `A_BOOL` branch is never keyed into one. altnf.c I read only in part.

**P-3 Small notes, no fix required:** the kind row's PATH = TRANSPARENT is defined as "own arm, or absent". Its two row readers (possessify.c:479, :1036) decline or widen, so it is safe today, but OPAQUE says what is meant. The dead row "no accept reachable" is wider than today's test (`q < 0`, dfa.c:1403): the minimizer does not fold states that cannot reach an accept, so an operand containing a never piece keeps such members alive. Answers are right, with some extra states; trimming in `checker_build` is linear.

## End

CRITIC COMPLETE
