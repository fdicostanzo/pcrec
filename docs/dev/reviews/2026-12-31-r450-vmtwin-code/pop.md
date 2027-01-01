# Findings: pop

## Findings

### POP-1 CONFIRMED — answer/check (promise 1) — effort small
10 blocks ran the VM HYBRID before (vm / VM_SEARCH vm / VM_PREFILTER hybrid) and are now a plain `dfa` artifact with groups. vm_rerun
(tests/harness/run.sh:1457-1470) runs them with `--engine=vm` only: the third, `-fprefilter`, run is gated on the CURRENT artifact's
VM_PREFILTER "hybrid" (run.sh:1466), which a DFA artifact never has. So the artifact `before` gave by default is never compiled or run.
Blocks: tests/endmark/b3_rows.rxt:602,715; tests/lookaround/d27/matrix.rxt:198,247,296,510,1510,2191,2247,2303.
Repro: `pcrec --features lookaround --pattern '((?=abc)z)'` -> subject ENGINE "dfa"; before (38d7ee8ee): vm/vm/hybrid; subject
`--engine=vm -fprefilter`: vm/vm/hybrid, identical to before's C apart from comments/ENGINE_SEL/WHY.
Kit: `corp <subject> 1 tests/endmark/b3_rows.rxt` -> `vm re-run: blocks=10 ... hybrid=8` (the 2 short are :602 and :715).
Fix: in the `("dfa")` arm with groups, also do `vm_answer "vm hybrid vm" --engine=vm -fprefilter`. All 86 DFA-with-groups blocks accept
it and come out hybrid (76 never ran a hybrid before: ~86 extra runs against 1288 today, by proportion a few seconds at PROCS=6; not timed).
docs/testing.md "The VM re-run" also needs the sentence.

### POP-2 CONFIRMED by reading + census — check (promise 3) — effort small
Nothing holds the hybrid count. tests/size/run_size_log.sh:79-93 floors `blocks + on-vm` and reads neither `hybrid=`. A later default that
turns hybrids into DFA artifacts with groups (exactly what a338a8632 did to the POP-1 ten) leaves blocks+on-vm unchanged and the run green
while the hybrid run silently disappears. Also the floor has 40 blocks of slack (3850 against 687+3203=3890 today): up to 40 of the 1012
groupless VM blocks (561 vm/none + 451 hybrid) could move to groupless DFA with no red, and they are not re-run by rule.
Fix: POP-1's fix removes the dependence for grouped blocks; add a floor on `hybrid=` in run_size_log.sh too.

### POP-3 SUSPECTED — check (standing question: siblings) — effort unknown
The K289 family is "a suite that compiles at the default engine and reads answers". Grep (upper bound, not all of them read capture
answers): 76 scripts under tests/*/ (harness, mech, lib left out) call gen_cc/gen_run/--emit-main; 29 never mention `--engine`
(e.g. anchored/run_anchored_diff.sh, encseam, subst, thread, endmark/run_b3_checks.sh, registry/run_definitions_oracle.sh, fuzz/fuzz.py).
The re-run does not reach them; I did not census their patterns, so whether any lost VM coverage is unmeasured. run.sh callers without
RXTVM are mostly on corpus files test-corpus also runs (no loss). Confirm by: compile each suite's patterns on `before` and `subject` and
count vm->dfa moves. General form: one shared "also on the VM" helper beside tests/lib/gen_timeout.sh, driven by the artifact's words;
trigger: such a census finding a moved pattern in a suite whose job is a VM plant, or a matrix row going UNDETECTED in a non-harness arm.

## PROBED-AND-HELD

- Census with my own reader (pcrec --list-source + pcrec --pattern with the block's flags/features/encoding/engine/budgets/callout/
  code-header/grant): 379 files, 9626 blocks, 647 perr, 8979 compiled on both before and subject, 0 unreadable after fixing 6 spellings
  in my reader (all 6 vm->vm). Lost the VM search: 611 blocks (601 vm/vm -> vm/dfa hybrid, 10 vm hybrid -> dfa with groups), all 611 with
  groups; the rule takes all 611 (0 missed). Rule totals: 687 re-run, 3203 already VM, 5089 groupless DFA. No groupless block moved.
- `--engine=vm` alone does NOT reproduce `before`'s default for any of the 611 (all were hybrids: VM_PREFILTER none, and DFA scan /
  reseed / start-scan stamps move). `--engine=vm -fprefilter` reproduces it for 611/611, C identical apart from comments, include name,
  ENGINE_SEL/WHY. So the only VM code lost is POP-1's.
- Early returns of flush_block / stage_block_for_batch before vm_rerun: features typo, perr, pcrec refusal, missing gen.c, gcc failure,
  no NCAPS: every one but perr is already red, and perr has no cases. Head targets: no corpus block declares one (cross-check only).
- Kinds in the 687 re-run blocks: m, n, ms, ns, g, gp, mc (9 blocks), mg (102), one frames-buffer route block; no gu/budget/var/callout
  block is among them (gu/budget/var blocks are all on the VM already), so gu under the re-run is untested by the corpus.
- 5 files (compound/split, findall/global, recursion/framebuffer, assertions/gpos, backrefs/d27/octal): RXTVM 0 and 1 both 15636/0;
  HARNESS_BATCH=8 prints the same vm line (blocks=11 hybrid=11, 1412). A compiler wrong only under --engine=vm: tagged failures for
  mc/mg counts (54), group slots (74), nomatch (80), the routed case (4).
- `--engine=dfa --engine=vm` (a block's own `engine` directive plus the re-run's): last wins, gives vm/vm.

## End
CRITIC COMPLETE
