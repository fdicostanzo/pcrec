# hunt1: every assumption the "no way back" rules make, and what was done to break it

Line numbers are `src/opt/possessify.c` at e21a74666 unless a file is named. "Hand" patterns are the rows with that id in
`hunt1_evidence/hand.tsv`; every one ran through both instruments with 0 differences. The third column says which planted mistake
removes exactly this assumption, and so whether the random runs would notice (table in hunt1_report.md). "No plant" means the row
rests on reading, on the hand patterns and on the random mix, with nothing measured about how sensitive that mix is to it.

## The follow test

| id | the assumption | where | plant | result |
|---|---|---|---|---|
| A1 | the first characters of a class are its members up to 255; a class reaching higher can begin with anything | 657-669, 1320 | 7 | held |
| A2 | `$` and `\Z` can be read as absent: where they hold at a place the loop could go back to, they hold at its end too | 785-794 | none | held; also under calls, references and an outer loop |
| A3 | the same for `\z` | 836 | none | held |
| A4 | `^`, `\A`, `\G`, `(?m)^`, `(?m)$` can hold further left, so they block the mark | 796-820, 837-846 | 10 (`\G`) | held |
| A5 | `\K` never fails, and the loop's last pass is the one whose `\K` counts | 760-782 | none | held, in the body and after it |
| A6 | sequence, choice and loop combine first characters; a loop with minimum 0 may be passed; a `{0}` part still counts as able to begin | 1073-1100 | none | held (the `{0}` part only costs marks) |
| A7 | an atomic group begins like its body | 935 | none | held |
| A8 | a lookaround may begin with anything and may be empty, so it blocks the mark | 700-725 | 11 | held |
| A9 | the same for a call | 726-759 | none | held |
| A10 | a reference begins as its group's text can, folded when the reference is caseless; an unset group makes it fail | 1002-1041 | 8 (the fold) | held, U+212A, U+017F and Latin-1 pairs included |
| A11 | at every place the loop could go back to there is a next character | file header, arm A | none | held |
| A12 | a lazy loop may be marked only when something that needs a character must follow | 2424 | 4 | held |
| A13 | an enclosing loop's own first characters also follow | 2402, 2461 | 6 | held |
| A14 | what follows the loop, if it can be empty where the loop could stop earlier, can be empty at its end | 340-408 | 5 | held (K265's and r403's shapes regenerated, not copied) |
| A15 | a called group is followed by whatever follows any of its calls; a call inside a lookaround counts as "anything" | 2560-2570, 2754, 2955-2972 | 9 | held |
| A16 | an atomic body ends at its own end | 2576-2640 | 15 | held |
| A17 | a fixed count leaves nothing to give back when each pass can go one way only | 2423 | 2 and 17, by the same test | held |
| A18 | arm A1: after at least one pass, the character on the left is one a pass can end with; greedy loops only | 2101-2107, 2434-2446 | 12, 13, 14 | held |
| A19 | arm A0: a gate that ignores its left side lets through only its own next characters | 838-860 | none | held |
| A20 | the evidence arms (`poss_arms_fired`) only count; they mark nothing | 2920-2945 | none | by reading: the shadow walk returns before the write at 2514 |

## One way through the body

| id | the assumption | where | plant | result |
|---|---|---|---|---|
| B1 | no two characters that can come next at one place overlap | 1553, 1557 | 1, 17 | held |
| B2 | no complete pass is the beginning of a longer one | 1565 | 2 | held |
| B3 | two empty ways that leave a READ group differently block the mark; with no reader the first way is the one kept | 1486, 1500, 1560 | 3 | held, values of unread groups included |
| B4 | assertions in the body may be ignored: they only remove ways | 1425-1433 | none | held |
| B5 | a cut in the body may be ignored: it only removes ways | 1436-1450 | none | held |
| B6 | an inner loop that failed the test makes every loop around it fail (`hard`) | 2408, 2482-2486 | none | by reading: it can only take marks away |

## Who reads, adds, copies or removes a mark

| id | the assumption | where | plant | result |
|---|---|---|---|---|
| C1 | a mark put on one loop does not spoil the proof of another | 2514 | none | held; reasoning in the report |
| C2 | an atomic group around a loop may be deleted when the loop would be marked with the GROUP's follow, greedy only | 2626-2631, atomic.c `dis_walk` | 16 | held, also with several deletions in one pattern |
| C3 | the backward walk finds the same passes and gives back the same groups | revdet.c `rd_rep`, `rd_alt_disjoint` | 20, 23 | held |
| C4 | alternation factoring before the marks changes no answer, and after them joins only loops with equal marks | altnf.c `anf_node_same` | none | held |
| C5 | the emitter's cut may take a written possessive only when greedy and not empty | emit_vm.c `vm_lifts` | 21, 22 | held; both plants are caught by the emitter's own checks |
| C6 | the counter rung and unrolling keep a mark's meaning | emit_vm.c `vm_counter_copies`, `vm_counter_poss_opt` | none | held at unroll 1, 2, 3 and default |
| C7 | with possessify off, nothing reads a mark | select_engine.c `run_possessify` | none | held under three switch sets with `no-possessify` |
| C8 | a reversed or lowered copy never carries a stale mark | revdet.c `rd_node` | none | by reading, and the utf8 rows of the emitted runs |
