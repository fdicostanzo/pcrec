# general

## Findings

### GEN-1 (design) CONFIRMED: section 4 is the "minimal-automaton splice" the owner DROPPED in D129 item 4, and the document does not say so
docs/design/cls_tree_design.md §3.2 (piece ii-a, stage S5) is the same proposal: "given a code-point set and a direction, return the minimal byte automaton of its encodings", 299 states forward and 453 in reverse, spliced where the NFA builder meets `A_WCLASS`. docs/dev/decisions.md:8821 rules: "S5 (minimal-automaton splice) is DROPPED. [...] buys compile time only. The ISLAND [...] removes K67's class share (the class is never expanded into byte structure)". `grep -nE 'D129|CLS-TREE|S5|cls_tree|island' build_work.md` finds only the word "island" in "the byte-stepped twin of the island build's N_WCHAR".
Why it matters: the owner is asked one question (auto-budget, section 11) and not the one that reopens a ruling. The case for reopening looks good and should be made: (1) D129's premise was that compile time alone does not pay, and K200 now gives 16.4 G and 142.8 G for 42 and 86 characters; (2) the island shipped only for the patterns selection's `island` row routes, so ordinary `\p{L}` patterns still expand into bytes; (3) S5 was to be judged after [OPT-CLOSURE-CTX], which has landed.
The document should: cite D129 item 4 and cls_tree_design.md §3.2, say what changed, put "reopen S5" to the owner as its first question, and compare with S5's own form (ordinary class states, see GEN-2).

### GEN-2 (design) CONFIRMED: the obvious rival, the same automaton in ORDINARY states, is not argued against; the new node wins, and the document should carry the numbers
Rival: the same automaton (299 / 453 states) spliced as ordinary `N_SPLIT`/`N_CLASS` states, which is S5's own form. It needs no new kind and NO reader changes (kset.c, dfamemo.c, lmwalk.c, eqclasses, eps_edge, the step all untouched), and it covers the two cases section 4 leaves on the old lowering, because every reader already knows the states. I built it (R/general/x, env PLAIN=1; same automaton builder as the prototype).

| pattern, `-e utf8` | today | new node | ordinary states |
|---|---:|---:|---:|
| 42 characters | 16.40 G | 1.28 G | 1.89 G |
| 86 characters | 142.8 G | 2.78 G | 9.36 G |
| the 42 one followed by `$` | 29.40 G | 0.77 G | 1.36 G |
| `(?<!aab)` before the 42 one, `--max-lookaround-dfa-cells=100000000` | 19.92 G | 4.73 G | 2.55 G |
| 70 generated UTF-8 patterns with `\p{L}` (the subject's generator, its seed, the first 70) | not run | 240 G | 682 G |

The C is the same bytes on all witnesses, and on 60 of the 70 between the two new forms. The dearest of the 70 is 26 G with the node and 172 G without it, so ordinary states miss goal 1 (20 G) and the node is worth its readers. A position is up to 65 threads in reverse there (one per target of the entry state), not one; ordinary states cannot reach one thread.
The document should say this in section 4, with a table like the one above. "One thread per position" is the reason; today it is stated only against the present lowering.

### GEN-3 (answer) CONFIRMED: the readers table of section 4 misses one, and the build it describes gives DEFAULT WRONG ANSWERS
Input: `[éα]x|[èβ]`, `-e utf8`, default options, subject `éè`. Observed on `wide`: match (0,4). Expected (libpcre2 and main): (2,4). Command: `python3 -I R/kit/ans.py R/general/a R/general/land.jsonl tree,wide`: 9 patterns x 2 engines, 2,448 subject runs, 57 wrong, all on 5 patterns on the DFA route.
Cause: src/facts/kset.c:631 (`land_char_from`) steps every state to `.t1`. On the new node `t1` is the class's EXIT, so the first byte of a character already counts as the whole character. The `land_char` fact then holds falsely, the RECOVER row `landing` (emit_dfa.c:12475) is taken (`RX_DFA_START "landing"` where main has `"reverse-pass"`), and the start is reported wrong. With that one line taught (R/general/x) the same run has 0 wrong and 0 artifacts moved.
Section 4 names kset.c only for "successors and width edges" and says "every one was needed by the prototype"; a builder following the table builds this bug. The 9,600 answers in section 4 did not reach it.
General cause: `t1` stays readable on a state for which it is not the successor. Section 4 should say: (1) consuming successors are read through ONE function, `next state on byte b`, and listed through one enumerator, and `t1` of the new kind is poisoned (a value that asserts), with the exit in its own field; (2) the readers come from `grep -rnE '(->|\.)t1\b' src`, not from what the prototype tripped over. That grep gives, beyond the table: kset.c:631, dfa.c:3727 (`prod_pre`), dfa.c:2363 and 2375 (`near_table`), and the end-mark copy at nfa.c:1455-1480 (`PAIR(o->t1, d1)`). `-Wswitch` cannot catch these: they are `if`s or plain reads. (3) `land.jsonl`'s five wrong patterns become `.rxt` rows (D203 addendum 1).

### GEN-4 (design) CONFIRMED: "stays on today's lowering" is not needed for checker products, and the exception is wider than the text says
Section 4 leaves "builds with lookaround checkers in the product" on the old lowering. The test the prototype uses (`pcrec_checker_bearing`, internal.h:6785) also covers every `&` pattern (`cx->span`), which the text does not say, and an `&` pattern has no VM to fall back on.
Teaching the product takes 5 changed lines: `prod_pre`'s target and three reads in `near_table` (R/general/x, env PRODDET=1). Measured, `-e utf8`, W42 = the 42-character witness:

| pattern (`--features all,bool-ops`) | wide as proposed | product taught |
|---|---|---|
| W42`&~.*xx.*` | REFUSED by the automatic budget, 3.17 G | compiles to a DFA, 7.22 G |
| `\p{L}+&~.*xx.*` | 3.34 G | 1.61 G |
| `(?:\p{L}{1,3}[ab]?)*&~.*xx.*` | refused by the automatic budget, 6.93 G | refused by emitted size, 3.96 G |
| `(?<!aab)`W42, `--max-lookaround-dfa-cells=100000000` | 4.73 G | 1.87 G |

Answers: 12 lookaround patterns x 18 subjects against libpcre2 and 2 `&` patterns x 4 to 8 subjects against main, 0 different. This is a light check: `[à-ÿ]` alone is one byte sequence and never becomes the node, so only 6 of the 12 reach it, and the 2 `&` ones.
Section 4 should include the product in the build. D203 forbids sizing a bug down to its easy part, and two lowerings side by side is a parallel mechanism (guide/architecture.md, "Build the general form").

### GEN-5 (design) SUSPECTED: what keeps the old lowering alive for marked tails is one representation choice
The node stores "its own number and the copy's first state", so a target is `base + number` and a copy must be contiguous. The end-mark pass (nfa.c:1455-1480) copies states one at a time in visiting order and re-aims `t1`/`t2`, which breaks that. If each state held its own successor list (indexes into the shared byte map), the pass could re-aim it like any edge and the `A_ALT` path through `trie_build` for an `A_WCLASS` could be deleted. To confirm: build it and run the end-mark corpus.
Section 4 should name this as the step that removes the second lowering, or give a trigger for it. "Until someone needs them" is not a trigger.

### GEN-6 (design) CONFIRMED: the general form is a byte switch, and the document should name it so, without building the rest now
The node says "byte b goes to one target". The prefix trie already computes such groups for any alternation of byte strings (nfa.c trie_build, rule 2: groups pairwise disjoint after `disjoint_run_len`), then spells them as a chain of splits. I built that use of the same node (R/general/x, env SW=1). Same C bytes on both patterns that compile.

| pattern, byte mode | today | trie groups as one switch |
|---|---:|---:|
| 300 words inside nested loops (R/general/w300n) | 3.57 G | 1.59 G |
| 512 words, flat | 2.15 G | 2.29 G |
| 4,096 words, flat, refused by size both ways | 11.99 G, 3 attempts | 25.25 G, 4 attempts |

So it helps lists inside loops and does nothing good for flat lists: not worth building now (D77). What the document should do: name and define the kind as a byte switch over a shared map rather than as "a class", keep the class automaton as its first producer, and record the trigger: a real pattern with a word list inside a loop over 1 G.

### GEN-7 (speed, design) CONFIRMED: removing the automatic budget was measured without `&` patterns, where it costs most
`\p{L}{1,8}&~.*xx.*`, `-e utf8 --features all,bool-ops`: refused after 7.26 G today; with `--max-auto-dfa-elems=48000000` refused after 20.91 G (2.9 times; section 7 says "at worst 1.7 times"), at 82 M units, far under the new limit. `(?:\p{L}{1,3}[ab]?)*&~.*xx.*`: 7.03 to 13.04 G, refused both times. None of the subject's populations enables `bool-ops`.
With the product taught (GEN-4) the first is 6.37 G even with no refusal from the budget, so the removal is right after GEN-4 and not before it. Section 7 should add an `&` population (tests/bool_ops has the patterns) and order the removal after it.

### GEN-8 (doc) CONFIRMED: section 7 understates what goes with the automatic budget
No D-row rules this budget: it is [LIM-2] N1 (plan_completed.md:3960, d7c64fbb), so removal contradicts no ruling; the document should cite the row, whose revisit trigger ("a refusal whose cost N1's budget does not bound") has now fired. But the text lists only "the limit and the option". Also affected:
- lib/pcrec.h:1157, the public field `pcrec_options.max_auto_dfa_elems`. Removing it and adding the new limit's field changes a public struct. Section 10 says only "no abi event is expected".
- Spec: limits.md 3.3.1 par. 3 (its "7 such filters under auto and 12 under dfa" becomes 12 and 12), 3.3.2 par. 1, 3.3.4 par. 1, 3.3.4a par. 2; cli.md 1.15 par. 3; match_api.md:3375. `&` patterns lose a refusal (3.3.3 par. 3).
- limits.md 3.3.4 par. 1's promise that `--engine=dfa` pays more than `auto`: the new limit is the same for both. Say so.
- Code: `DK_AUTO` in the decline table, dfamemo.c:133/166/615 (the memo key; the new limit must join it), raise_only.def, limits_dump.c.
- Tests that use the budget as their lever: run_n1_budget.sh, run_fallback_table.sh (its `lowdfa` compiler is the only witness of the `overflowed-prefilter` form), decline_refusal_check.c, bool_ops/limits.tsv rows 22 and 24, limits_movers.tsv, sabotages S3821, S3822, S4431.
Section 7 should carry this list (`grep -rlE 'auto.dfa.elems|AUTO_DFA_ELEMS|DK_AUTO|auto-budget'`: 13 files in src, cli and lib, 18 in tests).

### GEN-9 (doc) CONFIRMED: requirements left without being said to be left
- [REFUSE-EARLY]'s three witnesses are the 4,096-word list, the depth-6 count nest and `.*a` x 4,096. Section 6 answers none of them by name. The word list still takes 11.99 G and is then refused by emitted size, at 158 M units, so neither the cure, the limit nor the shortest-match test touches it. The row's goal is "return in microseconds". The leaning "add it to [REFUSE-EARLY]" must say the row stays open for its own witnesses.
- [CLASS-UTF8-FLOOR] (plan row) is about lone property classes and is not listed as touched. The cure moves cost there from the DFA stage to the NFA stage: `\p{L}+` goes from 0.65 to 0.62 G, with NFA building from under 0.01 to 0.13 G.
- K204 is openly left, with a reason. Its entry stays open; the document should say so.

### GEN-10 (doc) CONFIRMED: the goals are not in order, and correctness is not one
Section 2 numbers four goals, then says "In conflict: 3, then 4, then 2, then 1", the reverse of a ranked list. "Every answer unchanged" is not among them, although the owner's order puts correctness first and GEN-3 shows it at risk. Put it first with a measure (answers against libpcre2 on patterns where two wide classes share a lead byte), and number the rest in priority order.

### The other rivals, judged from the code (no change asked beyond one sentence each in section 4)
- **Extend the island's `N_WCHAR` to byte-stepped builds.** Does not carry it: its state is one per class because the machine's symbol is a whole character (`island_atoms`, dfa.c; `isl_consumes`). In a byte-stepped machine the thread must also remember how far into the character it is, and that memory IS the new node's automaton number. Nothing would be deleted: every `lower.island` branch stays.
- **Make `N_CLASS` the one-state case, one consuming kind.** Right for the READERS (GEN-3's one successor function), wrong for the storage: `N_CLASS` needs 32 bytes and one edge, the switch a 256-entry map.
- **Expand in the DFA step, one NFA state per class.** A thread becomes a pair (state, number). Every per-state array (`seen0`, `emitted`, the memo key, the interned lists, the prime table) is indexed by one int, so the pair must be numbered into one range anyway, which is the proposal. Gain: a smaller NFA only. The NFA cap does not call for it: `\p{L}{95}` with `--engine=dfa` is refused by the NFA cap on main, and `\p{L}{280}` does not reach that cap with the node.
- **The same automaton in ordinary states:** GEN-2.
Verdict: the choice of a new kind holds.

## PROBED-AND-HELD
- Same C bytes, main's lowering / new node / ordinary states: 9 hand patterns, all equal. New node against ordinary states: 60 of 70 generated patterns equal; the 10 others were not diffed.
- Section 4's figures for the 42- and 86-character witnesses reproduce to the last digit given (1.28 G, 2.78 G; artifacts identical).
- The node inside the checker product, after teaching it: 14 patterns, 8 of them holding the node, 0 different answers.
- `\p{Lu}x|\p{Ll}`, `[^a]x|[aé]`, `[éα]\b|[èβ]` and `a[éα]x|a[èβ]` give right answers on `wide` in spite of GEN-3.
- Not measured: marked tails with the new node (GEN-5); today's cost of the 70 generated patterns; compiler memory beyond one pattern (23 to 44 MB on `\p{L}{1,8}&~.*xx.*` with the budget raised).

## End
CRITIC COMPLETE
