# hunt2: what the rules for counted loops assume, and how each was attacked

Lane hunt2, 2026-12-28. Lines are of this branch's base (lane/k275). "Mix" = the random runs of `hunt2_evidence/hunt_count.c`;
"aimed N" = its shape made for one rule; "hand" = `hand1.tsv`, `hand2.tsv`, `hand3.tsv`, `bigcases.py`, each pattern in 21 or 22 switch
sets. "Plant n" = the planted mistake that breaks this sentence (`mkplants.py`); the report has the counts. Result "held" = no wrong
answer; it says nothing beyond the patterns run.

| # | the sentence | where | patterns used against it | result |
|---|---|---|---|---|
| **counter loop** | | | | |
| 1 | one trailed slot can serve the mandatory and the optional phase, because a resume rewinds the reset | `src/gen/emit_vm.c:6702` | `(?:a\|(bc)){8,12}` with calls and references after it; mix; plant 1 | held |
| 2 | the leftover is always `count mod K` copies | `emit_vm.c:6679` | counts 7, 8, 9, 15, 16, 17, 255 to 257 with unroll 1, 2, 3, 8, 16; plant 2 | held |
| 3 | a loop prefers as the nested form does, not as a chain does | `emit_vm.c:6661` | `(?:ab\|a){0,2}?b` family, lazy and greedy, mix; plant 4 | held |
| 4 | the run-time length test counts exactly the passes still owed | `emit_vm.c:6752` | texts of exactly the shortest length and one less; `(a{1,3}){65}` family; plant 3 | held |
| 5 | an open tail starts with the last mandatory pass's empty-pass guard (K128) | `emit_vm.c:7098` | aimed 0: bodies empty in some passes, groups in either branch; plant 5 | held |
| 6 | a loop that is cut must be cut on every way out (K29, K214) | `emit_vm.c:7073` | possessive counts at 0, 1, K; plant 9 | held, weakly tested |
| 7 | a lazy open loop that is cut runs to the top first (K258) | `emit_vm.c:7145` | aimed 1: `(?>x){8,}?y`; plant 8 | held |
| 8 | a call saves every counter the called region writes | `emit_vm.c:8713` | aimed 8: counted loops that call the group they stand in; hand `((?:a(?1)?b\|(c)){8,12})`; plant 27 | held |
| **capacity of the counted loops** | | | | |
| 9 | the backward rung's trail is the scan's passes times the body's writes | `emit_vm.c:2907`, `:2929` | mix; then the same runs with trail compaction switched off | **FALSE for a lazy loop: K276** |
| 10 | no price counts on the compaction | `emit_vm.c`, comment of `vm_hold_rep` | runs with `NOGC=1` | false only for K276's loops |
| **backward (reverse-deterministic) rung** | | | | |
| 11 | a body with one way forward and one way back can be walked back from the end | `src/opt/revdet.c`, `rd_shape` and the two uniqueness tests | shape "rev": branches sharing first or last letters; plants 11, 12 | held |
| 12 | only exact inner counts are admitted | `revdet.c:217` | `(?:(?:ab\|c){2}x){..}` and ranged ones beside them | held |
| 13 | a group the walk never meets keeps its value | `emit_vm.c:6575` | groups in one branch, read after the loop; plant 10 | held |
| 14 | `$` and `\b` in the body read the same both ways | `revdet.c`, reversal of the anchor kinds | `(?:a\b\|b ){..}`, gates in 30 % of mixes | held |
| **span cursor** | | | | |
| 15 | groups are published only if the loop made a pass | `emit_vm.c`, cursor rung's group guard | `(?:(a)b){0,3}` after another set of the group; plant 7 | held |
| **copies and unrolling** | | | | |
| 16 | the unroll width changes no answer | `--unroll` | 1, 2, 3, 8, 16 on every kind of loop, with and without the other rungs | held |
| 17 | the possessive copy chain needs a greedy loop or a proof | `emit_vm.c:5942`, `:6024` | lazy loops in atomic groups | held |
| 18 | an exact count needs no knowledge of what follows | `src/opt/possessify.c:2361` | `(?:..){m}+` against `{m}` with overlapping follow | held |
| 19 | the left-side test is for greedy loops only | `possessify.c`, arm A1 | aimed 7: `(x+?(?:\b\|))`; plant 26 (group 1's 13) | held |
| 20 | a caseless reference is folded before it is compared with the loop's letters | `possessify.c:990` | aimed 6: `(a)A*(?i:\1)`; plant 25 (group 1's 8) | held |
| **alternation factoring** | | | | |
| 21 | two loops are the same only with equal counts, greed and possession | `src/opt/altnf.c:952` | shape "fac": branches with `x{m,n}` at either end, one count or greed changed; plants 13, 14 | held |
| 22 | a branch may move past another only if they cannot both match, or both take the same width and write nothing | `altnf.c:618` | aimed 4: branches of one width, some with a group; plants 15, 16 | held |
| **minimum length** | | | | |
| 23 | the shortest match is the sum of minimum counts times shortest bodies | `src/opt/mrl.c` | texts of the exact length; loops with minimum 0; plant 19 | held |
| 24 | what must follow does not cross the end of an atomic group | `emit_vm.c:7526` | atomic groups in counted loops; plant 6 | held |
| **DFA** | | | | |
| 25 | the collapsed prefilter `X{min(m,1),}` accepts everything the loop does | `src/ir/nfa.c:766` | forced prefilter with forced collapse; plant 17 | held |
| 26 | the builder's copies are exactly the count | `src/ir/nfa.c`, `nfa_rep` | `--engine=dfa` with and without captures; plant 18 | held |
| 27 | a counted run's inner states differ only in how many bytes were counted | `src/opt/scanedge.c:134`, precondition 4 at `:102` | runs at the bound, one below, one above; `no-scan-edge` beside it; plants 28, 29 | held |
| 28 | lookarounds that count are carried by the DFA with the same count | the checker product, `src/ir/dfa.c` | shape "chk": counted lookarounds before, in and after counted loops, no groups | held; no plant of its own (18 and 28 also change these machines) |
| **facts read from a loop** | | | | |
| 29 | a group in an exact loop of fixed width sits where the last pass put it | `src/facts/groups.c:363` | aimed 2, `--engine=dfa` with groups; plant 21 | held |
| 30 | a loop with minimum 0 may leave its groups unset | `groups.c:373` | aimed 2; plant 20 | held |
| 31 | an anchor in a loop's body holds for the match only if a pass must be made | `src/facts/endwin.c:142`, `src/facts/startanch.c:216` | aimed 5; plants 22, 23 | held |
| **reading the count** | | | | |
| 32 | the spelling `{..}` is read as PCRE2 reads it | `src/parse/parse.c` | `accept.py`: 3,456 spellings (32 counts, 3 suffixes, 36 items) | same verdict but for size limits and `${`, which is pcrec's own syntax |
| 33 | an open count on a lookaround is `{m,m+1}` (K275, fixed here) | `parse.c:2109` | aimed 3, lazy, possessive, nested, in groups; plant 24 | held |
