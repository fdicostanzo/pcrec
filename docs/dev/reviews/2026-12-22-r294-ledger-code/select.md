# Critic select, round ledger-code (r294)

## Findings

read: COMMON.md, src.diff, spec.diff, compile.c drivers.

### SELECT-1 CONFIRMED (size/speed; code compile.c size_term_choose ~:997, claim 2 false)
A stopped default skips the materiality bar, so the shipped K, its WHY stamp and the --size-cap=refuse verdict differ from BASE's complete run where the bar declined. BASE: best rung is not material (large prefilter tables), so step 2 rescues the LARGEST K that fits; SUBJECT takes argmin nodes.
Witness (default build, one line of 400-odd bytes): R/select/w2.txt (R/select/b3.py 30), `kit/cmp.py --args='--max-emit-bytes=20000000' --file R/select/w2.txt`
  BASE rc0 K=4/cap-rescue; SUBJECT rc0 K=1/size-model: MOVED.
  with `--size-cap=refuse` added: BASE rc1 "1711817 bytes of emitted code (limit 500000)"; SUBJECT rc0 K=1/size-model: a degrading rescue is taken under the option that denies it.
Reach: only with --max-emit-bytes raised (tables must be > 3C-4c, i.e. > 2.5 MB at the default code limit, total limit 1 MB). At the unraised limits a rung that fits both caps is always under 75 % of a default past 3x (1.0 MB against 1.5 MB of code alone, arithmetic).
Against the ruling: "never a candidate" is kept; the consequence it does not name is that the bar is skipped too, so K moves for a pattern both accept and --size-cap=refuse no longer refuses it.
Fix (small, size_term_choose + its two callers), proposed and NOT run: keep a LOWER BOUND of the stopped default's total, (stop figure in code) + (total[i]-code[i]) of any complete rung, whose tables do not depend on K; take step 1 only where total[best] passes the bar against that bound, else go to step 2 (cap-rescue, denied by refuse). By the arithmetic above this equals BASE at the unraised limits; with a raised total limit it can still differ where the true size is far above the bound. A node stop has no byte bound and needs its own rule. Otherwise: weaken claim 2 and say it in the spec. Blast radius: UNROLL_K, UNROLL_K_WHY, program text of such artifacts. Same class: any reader of st_total[0]/st_nodes[0] (grep: only size_term_choose and the re-emission check, which skips !ok).

### SELECT-2 CONFIRMED (doc; compile.c st_whys "size-model" ~:1939, docs/spec/tuning.md 2.16¶1)
Both texts say the K is kept only where it saves the bar's share (25 %) of the default's bytes. After a stopped default nothing was compared: the pattern of R/select/inv3.py (args 1200 200; `(a)(?:(?:\1<1200 literal bytes>q){23}x){23}` + 200 `(?:\1){2}b`) stops on nodes at K=8 and ships K=3/size-model, also under --size-cap=refuse (BASE: refused, "VM exceeds 131072 emitted nodes"; NEW-ACCEPT, allowed by the ruling). limits.md 8.1¶6 does not say the bar is skipped. Fix: one sentence in 2.16¶1, 8.1¶6 and the --list-axes text (or none, if SELECT-1 is fixed for byte stops: the node stop still needs it). Also say in 8.4¶1c that the size term's own choice is not a rung --size-cap=refuse denies.

### SELECT-3 CONFIRMED (doc/diagnostic, low; emit order in pcrec_size_floor)
With only --max-emit-code-bytes raised, the total stop is crossed first and the refusal names the other limit. `(?:(?:(?:(?:(?:(c|d)e|f){17}g){17}h){17}i){17}j` (R/select/last.py) with `--unroll=8 --max-emit-code-bytes=2000000`: BASE "at least 6000018 bytes of emitted code (limit 2000000) ... raise --max-emit-code-bytes"; SUBJECT "at least 3000055 bytes of emitted C source (limit 1000000 ...) ... raise --max-emit-bytes". Both are true (both limits are exceeded); a caller must raise both and each refusal names one. BASE's finished check tests code first. The same can put the total's CAP in a `N > CAP` stamp where BASE stamped the code's (SUSPECTED, not run). R-1 speaks of N only. Fix: a spec sentence, or nothing.

### SELECT-4 CONFIRMED, PRE-EXISTING (acceptance; size_term_applies, compile.c ~:2355)
The ladder is gated on the counter rung being live at K=8, so a nest of counts under 8 never gets it, stopped or not. `(c|d)e|f` nested six times in {7} (R/select/last.py), --engine=vm: both trees refuse ("at least 1500011 bytes"), while --unroll=1 compiles in 7 MB in both. The K196 text "the unroll ladder answers it" and limits.md 8.4¶1c do not hold for this shape. Not a regression. size_same_nodes_can_help reads the same bit (by reading). General form: ask "does any repeat take the counter rung at K=1", not at the default K. The refusal does advise --unroll=1.

## PROBED-AND-HELD

- Low-limit pair, 14 families x 9 option cells (engine vm/auto, tune -2/+2, size-cap refuse, -fprefilter, unroll 2, each limit raised alone; R/select/pool.py) = 126 cells: 75 BOTH-REFUSE, 6 BOTH-REFUSE-MSG (exact figure became "at least"), 14 FIGURE, 31 SAME, 0 MOVED, 0 NEW-REFUSE. The 20 FIGURE/MSG cells reached a stop; SAME and BOTH-REFUSE cells were not traced, so their stops are not counted. The low code limit is close to the size of an empty hybrid, hence the many refusals.
- Default limits, 9 families x 10 option cells planned (R/select/pool2.py, adds tune -1/+1, unroll 8): the run was cut by my 118 s timeout, 77 cells finished: 58 SAME, 14 BOTH-REFUSE, 5 FIGURE, 0 MOVED. The cells not run are in the last families of the list. --engine=dfa was NOT crossed (its attempts never reach the VM stop, by reading). No compound was built on purpose.
- Two more patterns with 4.4 MB of tables and --max-emit-bytes=20000000 (w1.txt), with and without --size-cap=refuse: 4 SAME. They sit just inside the bar (0.72), w2.txt just outside.
- Argmin inversion (default has FEWER nodes than every fitting rung; BASE then rescues the largest K, SUBJECT takes argmin): possible in size_term_choose, NOT found in a real pattern. Labels per K measured (R/select/lab.py): `(a)(?:\1){2}` has 7 at K=8 and 11 at K=1, so small repeats do invert; the two nests I built around it (inv.py, inv3.py) had 23,968 labels at K=8 against 918 at K=1, or stopped on nodes. Estimate only: the node limit seems to keep it out of reach.
- By reading: capacities are published before every stop, so the floor compares real numbers; a stopped default is always past the ladder threshold on a code stop; drop-islands may run once more on a stopped attempt without islands. Traces (trace-base/trace-subject, 5 x {41}, 4 option sets): same row order with --unroll=8, with and without -fno-size-term; the other two are BASE refusals on the node limit that SUBJECT accepts.
- Largest pattern 3,223 bytes.

## End
CRITIC COMPLETE
