# CRITIC cost (sonnet): u3s3 — read COMMON.md first

Your file: /var/tmp/pcrec-pcrec/scratch/crit-u3s3/cost.md (pre-created; APPEND only). Scratch: .../crit-u3s3/cost/.
Deliver: .../crit-u3s3/cost.deliver (lanecheck NAME = cost). Do NOT use the plant trees (another lens owns them).

THE ONE QUESTION: what does a declined compile cost over today's, and is any new loop superlinear in a size the user
controls?

(a) MEASURE. For every row of `docs/dev/lanes/u3s3_evidence/decline_list.tsv` (auto arm, its flags): user-space
instructions of SUBJECT `build/pcrec-harness --harness=product` vs BASE `build/pcrec-harness` (no lever = today's
default), `perf stat -e instructions:u -x, taskset -c 7 ...`, 3 repeats each, ratio per row; compare with the
design's "What the declines cost" (checkers.md U3) and the committed card `tests/lookaround/card_decline_cost.sh`
(read its per-pin bounds: is each bound the design's figure, and can the card fail?). The lane reports x1.08 at
K=32,000 for "R1-2's shape": identify that shape from the design text (`git show de8574c9d:docs/design/checkers.md`,
grep R1) and re-measure it. Name the worst ratio found and whether any decline costs more than the design states.
Also: with the dial raised (`--max-lookaround-dfa-cells=` 2^20, 2^24, 2^31-1) on 5 declined rows, the CPU seconds to the
outcome (the dial moves the budget only; other caps still bound the attempt: which cap ends it, at what cost?).
(b) COMPLEXITY. State, from the code by file:line, the bound of each new or changed loop: site A's lower-bound pass
over `nfa->chks[]` (src/ir/dfa.c / src/opt/dfamemo.c `look_lb_pass`), site B's `look_cells_charge` at intern and in the
priming row loop, `pcrec_decline_render`, the fit-row additions in compile.c. Then MEASURE the touched path at sizes
n, 2n, 4n on one growth family each (e.g. `(?<=a{N})x` for N = 4,000/8,000/16,000/32,000; a count of lookarounds
`(?:a(?<=ba{1,3})){N}` for N = 25/50/100/200; nested quantified bodies) and quote the ratio per doubling for SUBJECT
lever vs BASE default. A superlinear bound in a user size is a finding unless a cap binds first and its time is
measured. Every compile of a growth family under watchdog (COMMON).
Budget: <= 400 timed compiles (41 rows x 2 trees x 3 repeats = 246; dial 5 x 3 x 1 = 15; growth 4 families x 4 sizes x 2
trees = 32; the rest follow-ups). perf only on CPU 7, one perf process at a time.
