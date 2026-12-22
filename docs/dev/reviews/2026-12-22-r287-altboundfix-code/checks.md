# Critic checks, round altboundfix-code (r287)

## Read

- src/opt/altnf.c (all 845 lines), tests/resource Section 1g, the 16 sabotage rows, tests/lib/load_guard.sh header, the run kit. Started 09:46.

- The diffs base..subject of tests/altcls, tests/memfn/d3_*, tests/registry/limits_check.sh, tests/rxtsource, tests/startset, tests/thread/run_compile_stack.sh, tests/ci/cloud_mech_shards.tsv, src/core/limits.def, altnf_rules_gen.py.
- Nets I ran: Section 1g; tests/altcls/altnf_rules.rxt; tests/utf8/altnf_lowering.rxt; emitted C of the 73 patterns of patterns.txt (auto and VM) and of 1,500 generated alternations (VM), against the unmutated subject. I did NOT run the corpus sweep, run_altcls_tests.sh, run_altdiff.sh or run_compile_stack.sh. "Survives" below means these nets only.
- Scripts: checks/{shp.py,run1.py,mut.py,combo.py,emit.sh}; logs checks/rows.log and checks/muts.log; pattern files checks/w/. About 1 s of user time per 13 Ginstr on stair-like work (S4815 stair: 302 Ginstr, 22.6 s). Figures "s" are user+sys and include about 0.1 s of wrapper.

## Findings

### CHECKS-1 No witness holds K198's own shape: a pass that reads the whole list again leaves `widths` green, and S4816 hides it
CONFIRMED. Severity: maintenance (speed defect let through by the line written for it). Effort: small. Blast: Section 1g and one row.
`widths 30000` adds 700 branches of 700 DIFFERENT widths (`"yz"[j%2]*(5+j)`, tests/resource/run_resource_tests.sh). A width with one live branch gets no pass (altnf.c `if (cnt[w] > 1)`), so only width 4 is ever swept: 4 passes.
Mutant `wholelist` is the old code honestly restored: the pass loops over `j < m->n` and skips other widths. Result: `widths` GREEN (1.65 Ginstr, same as the subject's 1.66). Section 1g goes red only on `drag` (killed at the 10 s cap; 39.6 s when let run), whose message blames an uncharged read.
S4816 does not plant that. It adds a `w * n` loop in the setup, before the `cnt[w] > 1` filter, once per width that has a branch: a cost neither the old nor the new pass has. So S4816 is not honest: its description ("a merge pass reads the whole list") is not its plant, and its red says nothing about the pass.
FIX, tested: two branches per width, `b += [c * (5 + j) for j in range(600) for c in "yz"]`, with 60,000 four-letter words. Subject 0.8 s, 219 MB; `wholelist` 11.5 s (116 Ginstr against 2.5). Then S4816's plant becomes the honest one (checks/m/wholelist.c). With 30,000 words and 700 widths: 0.95 s against 8.3 s. BASE on that one: 39.8 s.

### CHECKS-2 A cascade over several widths is given up, and refused, where BASE compiles it; the only cascade witness has one width
CONFIRMED (cost and R1 belong to the complexity lens; the missing check is mine). Severity: size, and a refusal of what BASE accepts. Effort: small to medium.
Input: checks/shp.py `wcasc C` = 30 widths, each `"q"*w` before every rectangle of `cascade(C)`; compiled with `-e utf8 --engine=vm --max-emit-code-bytes=4000000 --max-emit-bytes=8000000`.
| C (branches) | BASE | SUBJECT | subject without the `anf_others` charge |
|---|---|---|---|
| 300 (9,000) | 24.2 Ginstr, C 1,231,484 bytes | same C, work 853,947 | not run |
| 350 (10,500) | 32.9 Ginstr, C 1,430,984 | GIVES UP, 1,800 branches left, C 2,892,851 | BASE's size, 3.5 Ginstr, 0.4 s |
| 450 (13,500) | 53 Ginstr, 4.7 s, C 1,829,981 | REFUSED, pattern too large (7,264 left) | BASE's size, 5.3 Ginstr, 0.6 s |
| 600 (18,000) | 94.6 Ginstr, 9.2 s, C 2,428,484 | REFUSED | BASE's size, 8.0 Ginstr, 0.8 s |
R1 allows a give-up only where the late reads alone pass 2 s; here the WHOLE compile is under 1 s with no give-up. BASE is not cheap on these (3 to 9 s), so the first sentence of R1 does not bite, but the "every cascade size BASE compiles" sentence does.
CAUSE: `anf_others` is refilled at every change of width, and altnf.c `anf_others` charges `m->n` reads for it at the price of a hashed pass read. It is a sequential count, far cheaper. Removing that one charge (mutant `othersfree`), or setting 1,024 reads per unit, restores BASE's size.
FIX: give the prefix count its own lower price, derived by measurement; or count only the slots between the width's first and last live branch, which here is c slots and not 30c. Do not drop the charge: at C = 1,300 (39,000 branches) it stops work that costs 5.4 s in all. Add `wcasc 450` to Section 1g as an `altnf_folds` line (it needs the lifted size limits that `altnf_left` already passes, and a `.rxt` file, since the text is over the 128 KB argument limit; I did not read what the listing counts for a full fold, so take the expected number from a run).

### CHECKS-3 R3's second half, the charge on false matches and on chain steps, is planted by no row; Section 1g is 9 of 9 without it
CONFIRMED. Severity: maintenance. Effort: small (two rows, no new witness). `reviewed`: not checked.
Mutant `confirmfree` (no `anf_tick` in `anf_key_confirm`) and mutant `chainfree` (no `anf_tick_reads(r, steps)` in the pass and in `anf_drop_dups`): both survive every net I ran.
They matter only once a key or bucket is weak, so a row must plant both. The two halves guard each other today only by accident, through the mech matrix:
- S4855 plus `chainfree`: Section 1g 9 of 9 GREEN. So S4855's red IS the chain charge, not a time: without it lowkey takes 0.03 s of sampled CPU.
- S4853 plus `confirmfree`: 9 of 9 GREEN (clskey then compiles, after 3.3 s sampled CPU against 0.03).
- S4854 plus `confirmfree`: still red, by the chain charge.
If either charge is lost, S4853 or S4855 turns UNDETECTED in the next matrix run; `make test` says nothing.
FIX: say so in the headers of S4853 and S4855 ("this row is red BECAUSE the charge works"), so an UNDETECTED there is read as a lost charge and the row is not re-aimed.

### CHECKS-4 `lowkey` and `clskey` go green silently when altnf.c's hash moves
CONFIRMED for `lowkey`. Severity: maintenance. Effort: small.
The generator in run_resource_tests.sh carries its own copy of `anf_cls_hash` and `anf_mix`; `clskey` carries two code points found for the present hash. Nothing checks the copy. I changed one digit of `anf_mix`'s first multiplier in S4854's plant (key still cut to 32 bits; checks/m/S4854_mixmoved.c): Section 1g 9 of 9 GREEN, and the defect is still there. The witness stopped reaching its site. The matrix would show S4854 UNDETECTED later; `make test` would not.
FIX: have Section 1g grep altnf.c for the five constants the copy uses, and go red naming the generator when one is missing; or give S4853 and S4854 a SAB_REACH that does it.

### CHECKS-5 S4816 has the thinnest red of the matrix: 1.6 times the budget, on one line that the load guard can switch off
CONFIRMED by measurement; the load case is read from the code. Severity: maintenance.
Let run, S4816's `widths` needs 6.6 s against the 4 s cap. A box 1.7 times faster gives a green. At a load ratio over 2.0 the kill becomes INC; the script then exits 0 (`[ "$fail" -eq 0 ]`), so the matrix scores the row UNDETECTED, a false finding. S4815 has the same guard on stair and mstair but also reds `drag` through `altnf_left`, which has no guard. All other resource rows are red by memory or by a count, so neither a fast nor a loaded box changes them.
FIX: CHECKS-1's witness (11.5 s, 2.9 times the cap).

### CHECKS-6 Dropping widths from later sweeps (`m.met`) is unguarded in one direction
CONFIRMED. Severity: size.
Mutant `met_always` (a width never leaves) survives every net. It is not only cost: on checks/w/twolong.rxt (`cascade(4000)` with `"Q"*7500` and `"R"*7500`) the subject leaves 3 branches (work 154,295) and emits 488,440 bytes; the mutant gives up and emits 1,208,549.
The other direction is held: `met_never` reds cascade, `met_on_fold` reds drag (it folds whole, '4' left).
FIX: `altnf_left twolong 4000` equal to 3 in Section 1g, 1.4 s.

### CHECKS-7 Two sequence slips change the emitted code and pass both corpus files
CONFIRMED that they change the output; both are size only by construction, because `anf_key_eq` decides every fold and an unopened group is the same tree. Severity: size.
- `noopen` (`anf_seq_part` never opens a front group): changes 1 of 73 in patterns.txt (`a(?:bb)cab|ab`) and 41 of 3,000 generated files. Both .rxt files stay green, and no repository check compares patterns.txt's emitted C (run_altdiff.sh compares answers). run_altcls_tests.sh stamps the opposite slip only (`catgroup`).
- `joinph` (`anf_seq_join` does not copy the second part's hashes): 0 of 73 in patterns.txt, 1 generated file (p806, `c(?:cc)c|ccb|ccac|acaba|cb`). Every rule stays sound, merges are lost.
FIX: one FACTORED or MERGES stamp each in run_altcls_tests.sh, from checks/gen.rxt's p1449 `ab|a(?:cbcc)c|ac` and p806, after checking the stamp differs (I compared the C, not the stamp).

### CHECKS-8 The cost lines accept two outcomes they do not name
CONFIRMED by reading and by S4852. Severity: maintenance, low.
`altnf_cost` passes on rc 0 and then prints "is refused by the VM's node limit"; and it passes when the merge gives up at once. Under S4852 stair takes 0.05 s sampled and all four cost lines are green. The section is safe only because cascade, lowkey and stair 200 go red together with it. A sentence at `altnf_cost` should say that the four lines bound cost only, and that the fold lines must stay beside them.

### Table (a): the 16 rows
Margins: "let run" is my measurement without the budget; the rest is from Section 1g's own watchdog log.
| Row | Red line(s) | Margin | Faster box / loaded box | Verdict |
|---|---|---|---|---|
| S1880 | altnf_lowering.rxt | 6 of 33 cases fail | same / same | honest |
| S1889 | altnf_rules.rxt | 1 of 93 | same / same | honest, one case |
| S4849 | altnf_rules.rxt | 2 of 93 | same / same | honest |
| S4850 | altnf_rules.rxt | 1 of 93 | same / same | honest, one case |
| S4851 | altnf_rules.rxt | 1 of 93 | same / same | honest, one case |
| S4793 | stair, mstair, cascade, drag | memory: stair 780 MB let run, cap 320, subject 216 | red / red | honest; the header's 677 against 222 is near |
| S4813 | stair | 2,462 MB let run, cap 320 | red / red | honest; its compilestack net not run (181 MB peak against 83 on that shape) |
| S4814 | mstair | 2,466 MB let run, cap 320 | red / red | honest; the mirror of S4813, not a duplicate |
| S4815 | stair, mstair (CPU), drag ('?') | 22.6 and 21.7 s let run, cap 4 s | red up to 5 times faster / stair and mstair INC, drag still red | honest |
| S4816 | widths (CPU) | 6.6 s let run, cap 4 s | GREEN at 1.7 times faster / INC, row reads UNDETECTED | NOT the defect it describes (CHECKS-1, CHECKS-5) |
| S4817 | drag | 4 branches left, subject 1,582 | same / same | honest |
| S4852 | cascade ('?'), lowkey (2 left), stair 200 (23, not 65) | counts | same / same | honest |
| S4853 | clskey | refused, fast; red through the false-match charge | same / same | honest (CHECKS-3) |
| S4854 | lowkey | 2,048 left of 2,048 | same / same | honest; depends on the generator's hash copy (CHECKS-4) |
| S4855 | lowkey | 2 left | same / same | honest; red through the chain charge, not time (CHECKS-3) |
| S4856 | rounds | 707 MB let run, cap 320, subject 96 | red / red | honest |
No two rows prove the same thing. S4854 and S4855 share a witness but plant different sites.

### Table (b): 25 mutants
Nets as listed under Read. "gen" = generated files (of 3,000) whose C differs.
| Mutant | Result | Effect |
|---|---|---|
| met_always | SURVIVES all | size and cost (CHECKS-6) |
| met_never | red: cascade | size, gen 3 |
| met_on_fold | red: drag | size, gen 3 |
| nocompact (`cnt`/`mem` not compacted) | red: cascade, 705 left | cost, then size |
| nodekeep (`seq->node = NULL` dropped) | red: 7 + 4 corpus cases | ANSWER |
| nosum (`sum` not updated) | red: cascade | size, gen 4 |
| noph (`ph` not updated) | red: cascade | size, gen 1 |
| confirmfree | SURVIVES all | cost, only with equal keys (CHECKS-3) |
| chainfree | SURVIVES all | cost, only with full buckets (CHECKS-3) |
| othersfree | SURVIVES all | cost; and it IMPROVES wcasc (CHECKS-2) |
| passreads0 | red: drag | cost |
| price8, price1024 | red: cascade; red: drag | size; cost |
| chainspentoff | SURVIVES all | by reading, at most the rest of one chain: a spent run makes no fold and starts no chain |
| outerspentoff | SURVIVES all | by reading, one more step per branch of the pass in hand, then the next charge stops it |
| nodouble (`widthcap` without the factor 2) | SURVIVES all | by reading, memory only, and only if the widest mergeable width grows from merge to merge |
| nomemset, nomemsetcnt | red everywhere (crash) | crash |
| joinph | both .rxt, 1g and patterns.txt green; gen 1 | size (CHECKS-7) |
| noopen | both .rxt and 1g green; patterns.txt 1, gen 41 | size (CHECKS-7) |
| othersdead (dead branches counted) | SURVIVES all | cost only: the walk skips dead branches |
| clearwhole (`anf_heads_clear(t, m->n)`) | SURVIVES all | cost, uncharged: drag 5.1 s against 2.2, the CHECKS-1 witness 1.8 against 0.8 |
| wholelist | red: drag only | cost (CHECKS-1) |
| remlost (the reads' remainder dropped) | red: drag | cost |
| singlewidth (passes for a width of one branch) | red: rounds (CPU) | cost |
Survive all: met_always, confirmfree, chainfree, othersfree, chainspentoff, outerspentoff, nodouble, othersdead, clearwhole. None of the nine changes an answer, by reading. Not run as a mutant: aliasing in `anf_seq_join` (the identity lens).

## PROBED-AND-HELD

Budget note: the per-mutant nets (Section 1g, two corpus files, 73 + 73 + 1,500 targets in three processes) went past the 400-compile budget when counted per pattern; one process at a time throughout.

- The unmutated subject: Section 1g 9 of 9, altnf_rules.rxt 93 of 93, altnf_lowering.rxt 33 of 33. BASE and SUBJECT emit identical C for patterns.txt (73 patterns, auto and VM) and for 1,500 generated alternations of 3 to 14 branches (VM).
- The price is pinned from both sides: cascade 8000 spends 602,997 of 1,000,000, so by arithmetic it gives up below about 39 reads per unit; at 1,024 drag folds whole and goes red.
- The memory rows are not a sampling accident on this box: S4856 runs about 1 s and S4793 about 1.8 s against a 0.2 s poll.
- `altnf_left` prints 0 when the listing's wording is not found, which would turn cascade and lowkey green; drag would then read 0 and go red, so the section holds.
- Edited pins, all by reading the diffs, no move loosens a check:
  - tests/thread/run_compile_stack.sh: TIGHTER, the 200-alternative cap goes from the shared MEM_CAP to 64 MB; the 70,657-literal cap is unchanged.
  - tests/rxtsource: +3 blocks, +9 lines, PASS +9, VERIFIABLE +9, own-oracle skips unchanged; this is the three new blocks.
  - tests/memfn/d3_floor.tsv: compiles +3 per cell, failed and census floors unchanged, VM records +1 in two cells; d3_census.tsv changes its provenance line only.
  - tests/startset manifest: +3 rows, 0 gone; the line numbers 218, 224, 230 are the three patterns.
  - tests/ci/cloud_mech_shards.tsv: its row set equals the 1,864 ids of tests/mech/sabotages. The 13 new rows carry an estimated weight.
  - tests/registry/limits_check.sh: exempts ANF_READS_PER_UNIT and ANF_PASS_READS by name, as prices. Neither can then drift unseen by much: see the price line above and `passreads0`.

## End

CRITIC COMPLETE
