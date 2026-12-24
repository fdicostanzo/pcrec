# r351 slowuni-code: one-critic round on 1ea417c3b (lane/slowuni), BASE b952570c8

Lenses run by the coordinator alone: general form, complexity, emitted vs replaced, check adequacy.
Trees: git archive exports of SUBJECT and BASE, one plant tree. Tools and inputs: `probe/` beside this file.
Freeze: main was fa9f41a88 at the start, e9732fa00 at the end; none of the touched sources or tests/resource moved; `git merge-tree` is clean.

## Findings

**F1 (MEDIUM, CONFIRMED, speed; proposed FIX-NOW): the width loop's queue order makes a family quadratic that BASE compiled linearly.**
`cg_iterate` (src/opt/callgraph.c) takes waiting groups first-in first-out. BASE swept a component in its own order, callees first where it can. When one low value arrives after the first round at the foot of a ladder (group i calls i-1 cheaply and i-2 dearly), the queue reaches each group first by the short dear path, then again by every longer cheaper one: about n*n/4 evaluations.
- Input: `python3 -I probe/fam.py lad2r N`, e.g. N=4: `(?(DEFINE)(?<e>z|(?&g4))(?<g4>a(?&g3)|a{5}(?&g2))(?<g3>a(?&g2)|a{5}(?&g1))(?<g2>a(?&g1))(?<g1>b{60000}|(?&t))(?<t>(?&e)))(?&e)`. Command: `probe/m.sh TREE lad2r N 0 0 0`.
- M instructions, whole compile, N = 1,000 / 2,000 / 4,000: BASE 291 / 579 / 1,156; SUBJECT 472 / 1,303 / 4,053. Evaluations, SUBJECT: 252,003 / 1,004,003 / 4,008,003. CPU at 4,000: 0.12 s against 0.36 s.
- With a 60-letter optional string in each body (`lad2rp`): BASE 4,061 / 8,122 / 16,246, SUBJECT 5,598 / 14,288 / 40,942. Under ASan, `lad2r` at 8,000: 11.1 G against 39.1 G.
- Expected: never more evaluations than BASE. The K164 text and the header comment name only "a group whose value falls many times" as what is left; neither says that this change makes some values fall more often than before.
- Bound on harm: answers do not move, and n evaluations per group was BASE's worst case too. All of these sizes are refused as too large at the shipped limits, after the widths are computed (true of the change's own `width_ring` witness as well).
- Fix tried (`heap_fix.py heap`): keep the "only who reads a changed value" rule, but take waiting groups in component order, with one heap for this round and one for the next. `lad2r` 292 / 581 / 1,159; `lad2rp` 4,056 / 8,112 / 16,227; `width_ring` unchanged (983 against 980 at 4,000); 5,000 random call patterns byte-identical to BASE; the new checks stay green. It does not cure `lad2` (the same groups declared in the other order), where BASE was already quadratic: 5,682 BASE, 4,053 SUBJECT, 5,388 with the fix. That remains K164's. Add `lad2r` as a second `cgwidth` witness: SUBJECT is far over its cap of 3 a group, the fix makes 2.

**F2 (MEDIUM, CONFIRMED, check gap; proposed FIX-NOW): the new count does not see the same defect written with `strlen`.**
`strstr_work.c` counts only `strstr`. After this change the natural way to bring K158 back is to recompute the end inside the loop: `pcrec_text_find(q, end = q + strlen(q), needle, nl)`. It is quadratic in a PLAIN build too.
- Planted in `vm_cls_reads`, then in `pcrec_vm_stmt_respell` (one at a time): all four new checks stay ok. Cost, `atom16` at 4,000 / 8,000 / 16,000 (VM): SUBJECT 637 / 1,273 / 2,575 M; plants 764 / 1,780 / 4,618 and 890 / 2,286 / 6,660.
- Fix: count `strlen` in the same driver, with its own bound. `probe/cnt.c` does this: `strlen` reads 4.7 and 9.0 MB for 211 and 381 KB of C text at 500 and 1,000 classes (about 23 a byte); the plants read 32.5 / 120 MB and 60 / 231 MB. A bound of 60 a byte separates them.

**F3 (LOW, CONFIRMED; proposed FIX-NOW with F1): stale comment.** callgraph.c:301 still says an opaque column "iterates inside itself only, Gauss-Seidel ... until a round changes nothing"; the paragraph below it and `cg_iterate` now say otherwise. docs/design/vlookbehind.md §6.2.1 describes the old loop too (a design record; the manager's call).

**F4 (LOW, CONFIRMED; proposed NOTED): `vmrespell`'s n counts every read twice** (`hits` runs over both passes: 1,000 for 500 classes), so the witness floor "N=500" is met by 250 reads. S5385 is caught because its plant records no index steps ("the walk stopped early"), not because a cost grew; a search that counted its steps would meet the cap of 4 instead.

## Answers to the questions

1. **Output unchanged: held.** 9,100 random patterns through the library (6,800 call graphs with nested and crossing cycles, nullable and unbounded bodies, `{0}`, lookbehinds on calls; 1,500 many-class; 800 Unicode): 0 differences in status, message, position or C text; 4,065 compiled, the rest refused alike. 900 more through the CLI, stdout, stderr and exit code, over 12 option sets, five tune positions, both encodings: 0 differences, 72 with a warning. Control: a planted lost dependency moved 53 of 1,500.
2. **"What it reads" is complete.** Both evaluations read one thing outside their own subtree: `u.call.minw` (mrl.c:262) and `u.call.cwmax` / `cwmax_known` (mrl.c:790). A backreference, variable, callout or lookaround answers a constant there (no table is passed). The edges come from `pcrec_ast_visit`, which also enters lookarounds and `{0}` bodies, so they are a superset. Same fixpoint: a dual build re-ran the old loop from the tops after each component, 23,566 component runs (both columns) in the 5,000-pattern run, no difference and none unsettled. The round bound still holds: a group settles at most one round after the last value it needs.
   A lost dependency (each group's last caller dropped): `(?(DEFINE)(x(?2))(x(?3)|x(?1))(a|x(?4)|x(?2))(x(?5)|x(?3))(x(?4)))(?1)(?5)` on `xxaxxa` answers no match; BASE and SUBJECT answer 0..6, as mrl.rxt expects. Too high a minimum loses matches; too high a maximum is only loose.
3. **Text helper: held.** 2,000,000 random cases with zero bytes and hits ending on the last byte, in exact-size heap blocks under ASan, equal to a plain reference. An empty needle reads one byte past the end; the contract forbids it and no caller can pass one. No caller keeps a pointer over a write to the buffer it searches: the respell writes to its own block first.
   **Sibling sites:** no `sscanf` or `memmem` in src, cli, lib, shared. `strstr` in a loop over the emitted C: 2 (memfn_stamps.c:351, 377), one hit per held `#include`, which has 4 writers, so a pattern cannot grow them. Two more in the kit over one form's text (formhash.c:121, mismatch.c:104), as K158 says. Run-time census with counting `strlen` / `strstr` / `strchr` / `memchr`, 19 compiling families at three sizes: `strstr` is called 15 or 16 times per compile whatever the size, and every count is linear in the C text. None that a pattern can make large.
4. **Growth.** K158 holds: ASan at 16,000 / 32,000 / 64,000 / 131,069 copies is 23.9 / 38.3 / 66.9 / 127 G; plain VM x2.0 a doubling; many classes over one table 637 / 1,273 / 2,575 M (BASE 1,785 / 5,811 / 20,627). K166 holds: 16 / 39 / 68 MB and 12 / 30 / 59 MB reproduced, and 8 further lookaround and spine families of mine stay at or under 295 MB to N=4,000. K162 holds: 3,353 M at 7,700 copies, 4,101 M at 7,800 (budget reached), linear on the VM. K164's narrowing is incomplete: F1. Other quadratics met are named already: DFA elements (K162, K200) on `(?:a.*?b)`xN and `\ba+\b.`xN, and code-block padding (K248).
5. **Checks.** Planted one at a time: S5383 fails both text cases, S5384 the re-spelling case, S5385 `vmrespell`, S5386 `cgwidth` (188,000 evaluations for 500 groups). S171 re-aimed: its mrl.rxt witness answers no match. All fail for the stated reason except as F4 notes. Siblings: `strstr` put back in `vm_floor_add` or `mark_count` is not seen, and costs a constant number of reads, so no row is owed; the `strlen` form is F2. The first anchor of each of the 408 rows naming a touched file matches; the four new rows are each in the cloud shard table. The new checks take 1.4 s in all.

## Not covered
No suite was run. S171 was checked by its witness, not by the harness. BASE's memory before K150's fix (the "before" figures of K166) was not rebuilt. The dual check saw cycles of at most 10 groups; larger ones were compared by output only.

## Rulings (main, 2026-12-24)

- F1 FIXED here: `cg_iterate` takes a round's rows in the component's order, from two heaps; the ladder is a second `cgwidth` witness; plant S5397. `lad2`, quadratic on BASE too, stays K164's.
- F2 FIXED here: the driver counts what strlen walks, bound 60 a byte; plant S5398.
- F3 FIXED here (callgraph.c). `vlookbehind.md` §6.2.1 is a design record and stays.
- F4 NOTED.
