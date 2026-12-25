# r366 critic: lane/stalewit 853f15067 vs merge base 3bd371ad9 (tests, docs)

VERDICT: no blocker. The five repairs hold under the plants and movements tried. Nothing must change before landing.

## Findings
1. MINOR, by reading + run. S647: the only thing that keeps the label `other` reached is the 54-step literal in
   `seq-trialother`. A move turns it red only through that string; a re-pin without `size-term-trial@other` would
   pass quietly. Seen: with the code cap raised to 4e8 the rows did not move at all (only the refusal text did).
   Proposed: OPTIONAL one-line assertion that the rows hold `size-term-trial@other`.
2. NOTE, by reading + run. The class behind S776/S781 (the K244 `--tune=min-size` re-run also stamps
   `size-cap-retry`) has siblings that read the stamp: SAB_REACH of S252, S237, S636, resource `k67_case`,
   run_anchored_match.sh 6d (6d also compares bytes, so it is covered). Repro: `build/pcrec-harness` on the S252,
   S237, S636 and k67 patterns: none prints `built at --tune=` today, so none is stale now.
   Proposed: no change in this lane; note only.

## What held (run unless marked)
- Q1 S4883: planted vs clean, utf8: `[\p{L}]` x300, `(?i)` form, `[^\p{L}]` x300, 100 lookbehinds, a five-property
  class x300, x2000 (refused for size): cpset ops x1.6 to x4, CPU within noise (at most +10%), peak RSS within 2%,
  same exit codes. Alternations and 8,000 heads: counts identical. By reading: every copy into an empty set is one
  per source set (altnf heads merge in levels, `anf_grow` once per position), so a constant. No user cost found.
- Q2 S1827: 20 runs each, clean and planted, idle and sharing one core with a busy loop (times about 2x slower,
  load average up to 26): clean 80/80 pass, planted 0/80. Ratios: linear 3.82..4.07, quadratic 15.68..18.07,
  line 8. Twice as fast is by reading only: a ratio does not move with clock speed. The control goes red if the
  guard's emitted text changes.
- Q3 S776/S781: both planted: run_rev_end 34 pass 1 fail, with the min-size note. Cap moved to s_np-1 and to
  s_def+100 (clean tree): red both times. No quiet pass found.
- Q3 S647: planted: fallback table 191/2. PCREC_MAX_VM_NODES x128: `seq-trialother` unchanged (it does not rest
  on that limit). Code cap 4e8: red on the refusal text.
- Q4: no other row's detector was found to rest on the replaced 2 s bound (only S1827 names it; by reading for
  the other landwalk rows, not run); the rev_end and fallback edits only add conditions or a cell.
- Q5: no stale witness found to be hiding a fault on the clean tree.
- Not run: the S4881/S4882 rows, the resource suite, the whole landwalk suite.

## Aside, outside the subject (clean tree, not this lane's)
`--features all --encoding=utf8` on `[\p{L}]` repeated 10,000 times reached 10 GB peak RSS and was still running
at 60 s (x2,000: 1.9 GB, 23 s, then "pattern too large"). Proposed: main checks known issues; file if new.

## Rulings (main, 2026-12-25)

Finding 1: noted, not added (a re-pin of `seq-trialother` is read at review; the row name says what it must hold). Finding 2: note. The aside is filed as K260. LANDS.
