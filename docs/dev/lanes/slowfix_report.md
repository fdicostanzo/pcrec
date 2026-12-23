# slowfix: the fixes of review r308 on lane slowwalks

## Summary

F1, F2, F4, F5, F8, F9, F10, F11 and F12 are done, F3 has its tests, and F6 is done except `--list-callouts`. What is left of the class is K223 (OPEN), with a figure for each site; F7 is in it. K216 and K220 now say FIXED without exceptions. No artifact and no diagnostic moved, and no wrong answer was found.

Whole compile, M instructions, base 8c3357f6c and this lane, at n, 2n, 4n:

| finding | family | n | before | after |
|---|---|---|---|---|
| F1 | n groups that refer to their own name | 1,000 | 196 / 578 / 1,941 | 100 / 191 / 391 |
| F2 | n targets that each take n configs | 500 | 6,251 / 12,861 / 27,225 | 6,162 / 12,511 / 25,812 |
| F2 | the same, memory in MB | 500 | 45 / 136 / 455 | 20 / 35 / 65 |
| F5 | `under` lines | 1,000 | 37 / 93 / 298 | 22 / 32 / 52 |
| F5 | `vocabulary` lines | 1,000 | 33 / 84 / 279 | 19 / 25 / 37 |
| F5 | `variant` lines | 1,000 | 44 / 106 / 321 | 29 / 46 / 81 |
| F6 | `code-header` lines | 1,000 | 49 / 122 / 363 | 34 / 61 / 114 |
| F6 | `${v:-a}` variables (refused by size, both) | 1,000 | 211 / 450 / 1,020 | 197 / 391 / 779 |
| K220 | `${v}` variables (refused by size, both) | 1,000 | 228 / 544 / 1,448 | 198 / 424 / 967 |
| F6 | a `tag` for each `vocabulary` line | 1,000 | 63 / 171 / 656 | 24 / 36 / 68 |
| F8 | references in one definition, limits raised | 4,000 | 1,283 / 3,173 / 8,790 | 1,123 / 2,534 / 6,231 |
| F9 | configs with colliding names | 2,000 | 428 / 1,604 / 6,232 | 48 / 86 / 167 |
| F9 | groups with colliding names | 1,000 | 143 / 360 / 1,038 | 104 / 203 / 409 |

F8's family is still x2.5 at the last doubling. That is `vm_slot_name` in src/gen/emit_vm.c (36%), lane vmreach's file, not touched here.

## What was built

1. F1. The possessify FIRST fold keeps what it has added up and how many groups it has read, also when a reference meets its own group in progress. Why it is right: a finished group's value is written once, before its state, so a kept part never changes; the order of the groups and the points where the fold widens are the same.
2. F2. No index per target. A row holds the number of the last config walk that took it; the numbers only go up, so a second walk over one source is safe.
3. F3. `duprefs` in tests/definitions (the composed pattern, a definition, 4 cases); tests/backrefs/shared_names.rxt, 26 patterns, 246 cases, all expectations from libpcre2 10.46; the random search that found 22 of them, shared_names_search.py, opt-in. The sabotage matrix has a new arm, `definitions`. Rows S5137 and S5138 are the two wrong versions of the review. S5143 is a third that this lane's search showed to be silent: a list read half way taken for the whole.
4. F4. The clash operands are `a a b c b c2`, and a file with one pinned and two unpinned lines must name line 2. Rows S5139, S5140, S5141.
5. F5, F6. `PcrecNames` for `unique-by`, the vocabulary, `code-header` and both variable lists. The value of a `unique-by` key is the earlier line, so the refusal says what it said.
6. F8, F10. `rc_mark_kept` skips a list already marked (S5142); the false sentence is gone.
7. F9. The high half of the hash is folded in before the mask. S5057's anchor was on that line, so S5057 is re-aimed too, beside S5112 and S5116.
8. F11. `work_steps` checks the exit status each shape must have.
9. `qf_walk`, named by the review as unread, cannot be reached by a reference: it runs for a pattern on the DFA only, and a reference puts a pattern on the VM (breakpoint run). Left as it is.
10. Two attributions corrected in K223: the `${name}` figure of the old K220 text is `st_ref`, not `st_intern` (`${!name}`), and the analysis bundles are linear.

WHAT THE CHECKS DO NOT SEE: nothing counts the steps of F5, F6 and F9's own shapes; losing one of those is slower and not red. Their figures are above.

## Checks run

F3's search, `(?J)` patterns with two or more references to one name of several groups, each on every subject over `abAB` up to 4 or 5 characters, against libpcre2:

| pool | patterns | accepted by pcrec | read a kept list whole | wrong |
|---|---|---|---|---|
| seed 5136 | 5,000 | 2,442 | 2,076 | 0 |
| seed 777 | 8,000 | 3,931 | 3,329 | 0 |
| repeats in front of the references | 6,000 | 4,470 | 4,258 | 0 |

The first pool proved little about the fold: the wrong version of S5138 gave no wrong answer in it. So the third was made, where the two wrong versions of the fold give 16 (S5138) and 6 (S5143) wrong patterns. 10 patterns of the three pools were not compared because libpcre2 refuses them.

Identity against 8c3357f6c, exit code, stdout, stderr and files:

| population | runs | moved |
|---|---|---|
| 6,449 corpus patterns, byte and utf8, by auto, vm and dfa | 38,694 | 0 |
| the three pools above (bytes) | 19,000 | 0 |
| generated .rxt sources with shared names, definitions, `unique-by`, `code-header` and vocabulary lines, right and wrong ones | 4,500 (864 build, the rest are refused with the same text) | 0 |
| the tree's 497 .rxt and .rxtin files, and the 7 registry listings | 504 | 0 |

- Sabotage, each row run once through the matrix: S5057, S5112, S5116 and S5136 to S5143, 11 of 11 DETECTED. The failing line of the eight new rows was read as well: S5136 and S5142 fail on their step counts (516,517 steps for 4,007 states; 90,300 to 360,600), S5137 on three answers of `duprefs`, S5138 and S5143 on 107 and 56 of the 246 cases, S5139 and S5140 on the pair of files named, S5141 on the line named.
- Suites, rc 0: `make strict`, test-definitions, test-code, test-core, test-possessify, test-backrefs, test-recursion, test-cpset-structure, test-registry, test-alloc, test-codegen, test-findings, test-claudemd-size, test-resource, and after the pins test-rxtsource, test-startset, test-doc-lint, test-spec-history, test-cloud-population, test-definitions, test-backrefs, and the kit sections that read the pins (test-memfn-arch, -forms, -deleg, -finder, -rank, -stamps, -rows, -d3floor). test-rxtsource was red once before the pins, on the counts of the new file and nothing else.
- Pins: one file, 26 patterns and 246 cases more; no census member lost or gained; startset +40 rows.
- The DFA axis on the new file: 100 documented refusals, 0 undocumented. The anchor check of the sabotage rows is green.

## STATE AT HANDOFF

Branch lane/slowfix on 8c3357f6c, clean, not pushed to main. Not done: F7, `--list-callouts` and the measurement reader (K223); F13 to F15 are the manager's rulings and were not in the brief. The cloud runs dispatched last are named in the message to main.
