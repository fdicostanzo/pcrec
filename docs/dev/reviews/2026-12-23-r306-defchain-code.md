# r306 critic round: lane/defchain (code)

## Subject

- SUBJECT 81c35541b1287c7fa945edf62dee1a737aba1980 (lane/defchain)
- BASE 9975e90a7220f0e45819808eeb21ec245bf59b50 (merge-base with main)

## Findings

(identity, first run: 4,000 generated multi-file sources, BASE against SUBJECT, 0 differences in exit code, diagnostics, `--list-source` or emitted bytes; 1 source BASE could not finish in 120 s, SUBJECT did. Details under PROBED-AND-HELD.)

### DCH-1 CONFIRMED, pre-existing (BASE has it), severity: answer (diagnostic text), effort XS

`src/parse/rxt_source.c` `parse_target`: on a `target = NAME` line (prefix omitted) `prefix` is never written before the two refusals "needs a definition name" and "definition name is too long" print it. It is an uninitialised stack read, and it can show another line's text. Input: `target longprefixAAAAAAAAAAAAAAAAAAAAAA = a` then `target =`; `pcrec -o DIR n.rxt`. Observed: `2: 'target longprefixAAAAAAAAAAAAAAAAAAAAAA =' needs a definition name`, naming line 1's prefix. Expected: `'target ='`. valgrind on BASE with a lone `target =`: "Conditional jump depends on uninitialised value(s)" in strlen under vsnprintf. Two generated sources gave different text from an optimised and a sanitizer build for this reason only. The later refusal in the same function already guards it (`derived ? "=" : prefix`). CLASS: value used before the branch that sets it. PROPOSED: FIX-NOW as its own small commit (two sites, not caused by this lane).

### DCH-2 CONFIRMED, pre-existing, sibling cost shape, severity: speed and memory, effort S/M

Include diamonds are read once per CHAIN, not once per file: each level doubles the work. Two fragments a level, each including both of the next level's: levels 10 / 12 / 14 / 16 (20 to 32 files) take 68 / 237 / 915 / 3,635 M instructions and 29 / 105 / 405 / 1,607 MB. BASE is the same (66 M, 28 MB at 10). The `lib` side has a visited set; the `include` side (`fragment_check`'s nested parse, then `reach_includes` over the kept fragment tree) has only the cycle test on the current chain. This is the shape the lane fixed for `config ... from`, left in place one mechanism away. rxt_format.md section 4 has the harness refuse a file included twice in a closure, but pcrec builds from it with exit 0. PROPOSED: PLAN (a K entry of its own; a real-path map of fragments already read, with the chain test kept for cycles).

### DCH-3 CONFIRMED (check gap), severity: maintenance, guarding an answer-level refusal; effort S

No check notices a wrong depth in the `config ... from` memo. Plant 1: in `config_walk` (`src/parse/rxt_source.c`) `if (clean[at_row] > depth) return 0;` becomes `if (clean[at_row]) return 0;`, which is the obvious wrong simplification of the new memo. A file with `config c0` .. `config c69`, each `from` the one before, declared base first: BASE and SUBJECT refuse "nests more than 64 deep" (exit 1), the plant builds it (exit 0). tests/resource section 1f, run_definitions_tests.sh and run_rxtsource_tests.sh stay green on the plant, and no file under tests/ contains the refusal's text. The code itself is right: 94 generated sources hit this refusal and all agree with BASE. PROPOSED: FIX-NOW, one `compose_answer` case (70 configs, base first) beside `cfgfrom`, and a sabotage row for it.

### DCH-4 CONFIRMED (check gap), severity: maintenance, guarding a trust check; effort S

No check notices the loss of the `lib` digest map. Plant 5: drop `closure_read(cl, rreal, kid->sha256)` in `closure_walk`. Then a second `lib` line naming a file already read has no digest, and `pcrec_rxt_reach_verify` skips an edge without one. Input: `m.rxt` with `lib "x.rxt" sha256 <right>` and `lib "y.rxt"`; `y.rxt` with `lib "x.rxt" sha256 000...0`. BASE and SUBJECT refuse with "sha256 pin mismatch" (exit 1); the plant builds (exit 0). Green on the plant: resource section 1f, definitions, rxtsource, and the whole of `test-code`'s script. The lane rewrote this lookup, so the witness belongs here. PROPOSED: FIX-NOW, that three-file case in the pin tests, and a sabotage row.

### DCH-5 CONFIRMED (check claims more than it tests), severity: maintenance, effort XS/S

Section 1f says its rules cover "binding order and delivered slots". Binding order is not covered. Plant 4: remove the `qsort` in `rc_bind_wanted` (`src/parse/rxt_compose.c`), so definitions bind in reverse source order. Section 1f, definitions, rxtsource and test-code all stay green, yet on the lane's own ORD source the emitted C differs from SUBJECT in 150 diff lines (hidden group numbers), and 48 of 400 generated sources differ. The two expected rows (`s.y` slot 8, `u.x` slot 9) follow site order, not binding order. The composer's own comments call this order caller-visible. PROPOSED: FIX-NOW, assert one line of the ORD artifact that moves under the plant (a hidden group's number), plus a sabotage row, or correct the comment.

### DCH-6 CONFIRMED (check gap), severity: speed, effort S

`steps` counts only pass 1. Two quadratic walks the lane removed can return unseen: plant 2 (pass 2 walks the list by index again) and plant 3 (`rc_recorded` scans linearly). Both leave section 1f green. Cost with one inner definition making n calls, n = 8,000: SUBJECT 714 M instructions, plant 2 874 M, plant 3 1,032 M, so the loss is real but modest. The include, `lib` and duplicate-name lookups are likewise uncounted at their call sites (S5057 covers only the shared index). PROPOSED: PLAN, or add those two loops to `co.steps` if the section is touched for DCH-3 to DCH-5; not blocking.

### DCH-7 CONFIRMED, pre-existing recursion, severity: answer (crash instead of a refusal), effort S

A long chain of files overflows the C stack: `closure_walk` recurses once per `lib` file, and the include reader once per nested fragment. SUBJECT with an 8 MB stack: a lib chain of 12,000 files builds, 14,000 is SIGSEGV; an include chain of 4,000 builds, 16,000 is SIGSEGV (BASE too). With `ulimit -s 1024` BASE and SUBJECT behave alike on the lib chain: 1,500 build, 2,000 crash, so the lane did not change the depth it can take. It did make it quick to reach: BASE needs 61 s at 4,000 files, SUBJECT 0.16 s. The `config from` walk has a declared limit (64) and a refusal; file nesting has neither. PROPOSED: PLAN (a declared nesting limit for `lib` and `include` in limits.def with a refusal, or a worklist).

### DCH-8 Remaining superlinear costs near this path, all pre-existing, severity: speed

- CONFIRMED, one pattern, no .rxt chain: the same chain written as named groups in one `(?(DEFINE)...)`, 1,000 / 2,000 / 4,000 groups: 5.3 / 20.8 / 83.0 G instructions (x4 per doubling), mostly `first_eval` and `fst_leaf`. That is far heavier than the .rxt chain and worth its own K entry. PROPOSED: PLAN.
- CONFIRMED: the .rxt chain is still quadratic after composing: 8,000 / 16,000 / 32,000 definitions take 8.7 / 32.6 / 126.4 G instructions (0.7 / 2.7 / 10.2 s), `vm_reach` 41% and `vm_plan` 21% at 8,000. Composing is not in the profile's top entries. K213's FIXED text should say the remaining growth is in the VM planner. PROPOSED: DOC now, PLAN for the walk.
- CONFIRMED by profile: `seen_add` (config set, linear scan) is 58% of a compile whose target lists 32,000 configs. SUSPECTED from the code: `ng_is_duplicate` and `br_name_run` scan every named group per declaration and per reference; cli/main.c compares every pair of targets for a prefix clash; `reach_dfs` scans every edge at every node. PROPOSED: PLAN, one row; `PcrecNames` serves the first three.

## PROBED-AND-HELD

- Identity, generated: 4,000 sources (0 to 4 lib files, 0 to 3 fragments, up to 70 configs, 1 to 3 targets). 1,517 exit 0, 1,378 of them with artifacts (5,456 files compared by hash, both sides); 2,482 exit 1; exit code, stdout, stderr and `--list-source` all compared: 0 differences. The one remaining source is a config diamond BASE could not finish in 120 s. Refusals reached include: duplicate across lib files 1,174, duplicate block 180, duplicate config 120, delivered-name clash 114, nesting 94, unknown names, cycles of 2 to 5 configs, two definitions deriving one identifier (44), recursive delivery 70, export of a missing group 42.
- Identity, tree: 369 .rxt files under tests/ and examples/, 0 differences. Only 13 of them build an artifact as a file operand (28 files); the rest declare no target and exercise the reader and `--list-source` only.
- Sanitizers: address and undefined with the arena poison: 1,500 further generated sources through the CLI, no report; the only 2 text differences are DCH-1. The library API in one process: 1,500 sources, each target compiled twice (1,063 compiled, 360 refused), 0 mismatches between the two compiles.
- Allocation failure during a compile: 7,400 injected failures over 185 targets, all refused, none crashed or leaked, and the clean compile afterwards gave the same answer each time. Not covered: a failed allocation while READING a source aborts by design (an arena with no compile context), in BASE as well.
- Key analysis: definition names are keyed by derived identifier and chained in closure order, so the first two colliding names are reported as before; the row indexes are per parsed source, so a name in a fragment or lib file never leaks into another file's index; a second `name` line in one block is refused before it could leave a stale key; the config memo is sound for cycles (a clean subtree holds none) and for depth (skipped only when reached no deeper).
- Growth, instructions at n, 2n, 4n (n = 1,000 unless given). Linear: cycle 147 / 294 / 586 M; unused definitions 20 / 28 / 44; config chain 31 / 49 / 87; config fan-out of 8: 92 / 175 / 344; lib chain 19 / 26 / 39 (n = 250); lib fan-out 20 / 27 / 41 (250); include fan-out 19 / 26 / 40 (250); targets 3,046 / 6,096 / 12,208 (250). Above linear, with the cost outside this change: wide 177 / 379 / 1,027 and repeated uses 142 / 309 / 886 (automaton build), diamond 271 / 778 / 2,536 and chain 261 / 745 / 2,426 (VM planner). Peak memory at 4,000 definitions: 20 MB chain, 95 MB wide. BASE chain of 500: 8,188 M and 341 MB.
- Names differing only in letter case (weak low hash bits): 4,000 such names cost 1,081 M against 1,027 M for ordinary ones; no clustering problem.
- Plants noticed: plant 6 (a delivered name not added to the clash map) fails two cases of run_rxtsource_tests.sh. The lane's section 1f cases pass on SUBJECT (8 of 8).
- Sabotage anchors: every row naming rxt_compose.c or rxt_source.c still matches its text the expected number of times.
- General form: the tree had no string-keyed index before; the ones in dfa.c are keyed on state data. `PcrecNames` reuses the existing FNV-1a. Not a duplicate.

## End

Limits: S5056 to S5058 were read, not run through the matrix. Section 1f was run as a cut of the resource script; the other resource sections were not run. DCH-3 to DCH-6 claim only the suites they name.

## Rulings (main, 2026-12-23)

One opus critic, no verifier: every finding has its input or its plant. Main re-ran the lane's identity generator before the round (15,000 runs, 0 moved).

| id | ruling | what is ordered |
|---|---|---|
| DCH-1 | FIX-NOW | both sites, and a look for the class: a value printed by a refusal before the branch that sets it, over src/parse |
| DCH-2 | FIX-NOW, K217 | the fragments already read are kept by real path; the chain test stays for cycles; the program built stays the same |
| DCH-3 | FIX-NOW | the 70-config case and a row |
| DCH-4 | FIX-NOW | the three-file pin case and a row: it guards a trust check |
| DCH-5 | FIX-NOW | one line of the artifact that the order moves, and a row |
| DCH-6 | FIX-NOW | the two loops counted, since the section is open for the three above |
| DCH-7 | FIX-NOW, K218 | a crash on input is a bug wherever it was born: a declared nesting limit with a refusal, or a worklist, for `lib` and `include` |
| DCH-8 | K219 and K220, DOC | K213's text says where the growth that remains is |

All but DCH-8 go to lane defchainfix on this branch; it lands with landstack3.

