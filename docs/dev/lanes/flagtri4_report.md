# flagtri4 report (triage of the two RED full-population sweeps, box job 150-main-flagtri-sweeps)

## Summary

The red is a SWEEP-TOOLING defect, not 5,643 real movers, and not the tree-side spelling.
`--axis-arm` for a KEPT-bit key (atomic-discharge bit 12, poss-ctx-follow bit 50) declares the
`.flags = NULL` artifact line (map G6 3/4) and `scripts/emit_sweep.py` applied that declared-line
rule (`axis_declared_equal`) to the three argv streams only. The `-e utf8` extra adds the ARMS
FAMILY (`sweep_arms`: base-identity plus the `-e utf8` arm, streams c-default/c-vm), and its
two-side mover test (`first_diff_hunk` on the raw texts) never consulted the rule, so every
pattern whose ref text carries bit 12 / 50 showed the declared `.flags` hunk as a mover. All three
real streams in both logs read `movers=0 asymmetric=0` (c-default and c-vm AXIS-DECLARED 7523 and
7474; emit-ir 0 movers); rc=1 came only from the arms family. The byte full sweeps print no arms
family (no `--extra`), and the every-6 demoted-key sweeps carry no `.flags` line difference, which
is why only these two cells were red. Fix: apply the same rule in `sweep_arms` (two sites).

Premise test (by hand, `-e utf8 --features all`, pattern ` \w?+\b`): base `-fno-atomic-discharge`
vs tree `--harness=no-atomic-discharge`: byte and utf8 each differ ONLY in `.flags = 4098ULL` vs
`2ULL` (bit 12) plus the output-header name; so the tree-side spelling is right and the declared
class is the whole difference. (`pcrec-harness` of the tip needs `--features all` for a possessive
pattern; irrelevant to the sweep, which takes it from the corpus rows.)

## Red table

| sweep | log | stream result | arms family | cause |
|---|---|---|---|---|
| atomic-discharge_utf8_full | job/sw_atomic-discharge_utf8_full.log | c-default/c-vm/emit-ir movers=0 | MOVERS 5649/5721/5649/5696 (all the `.flags` 4096 -> 0 hunk) | declared G6 line not applied in the arms family |
| poss-ctx-follow_utf8_full | job/sw_poss-ctx-follow_utf8_full.log | movers=0 | same shape (bit 50) | same |

First mover (` \w?+\b`) hunk in both: `-    .flags = 4096ULL,` / `+    .flags = 0ULL,`.

## Class and siblings

- Class: a declared-difference rule applied to one comparison path (argv streams) and not to its
  sibling path (the arms family): "control and check do not share the rule" (learnings §3).
- House rule: map G6, one declared-line rule for the two-binary comparison; implemented once in
  `axis_declared_equal`.
- Siblings, grep `first_diff_hunk(` in scripts/emit_sweep.py: 5 sites. Argv-stream task (:1562)
  had the rule; `sweep_arms` base-identity and arm rows (:2225, :2232) did not (now fixed); :1686
  (composition/artifact content compare) and :1962 (flag-stream compare) do not take `--axis-arm`
  results today (composition_producing=0 in both logs; no `--axis-arm` use on the flag stream); not
  changed, no evidence they are reachable with a kept-bit axis.
- Class-level fix: the rule is now consulted at every `--axis-arm` two-side compare in the arms
  family (`AXIS_ARM and axis_declared_equal(stream, ra[1], rb[1])`). No `src/` change, no emitted
  byte moves, no allowlist row added.

## Cloud runs

none: tooling-only change (scripts/emit_sweep.py), no `src/`, no emitted bytes.

## Validation OWED

Corrected form, every-6 sample, both kept keys, `-e utf8`: the box was held by queue job
210-kit-fix1215legs, so the run is waiting on `scripts/boxlock` (nohup, `scripts/boxlock run`).
Script `/var/tmp/pcrec-pcrec/scratch/flagtri4/run.sh`; logs `.../flagtri4/{atomic-discharge,poss-ctx-follow}.log`;
completion line `ALLDONE` in `.../flagtri4/rc.txt`, each `<key> rc=0` expected, and 6 lines of
`movers=0 asymmetric=0` per log, no `MOVERS` in the arms family. The full-population re-run
(`--every 1`, ~5 min each) belongs in the next night window of the sweeps job.

## STATE AT HANDOFF

Rulings applied: none (file empty). Edit in scripts/emit_sweep.py committed on lane/flagtri4.
OWED: sample re-run of the corrected form (every-6, both kept keys, -e utf8), queued behind the box lock; logs and completion line in Validation OWED above

## Manager addendum (2026-12-16 03:05)

The owed corrected-form re-run completed (`/var/tmp/pcrec-pcrec/scratch/flagtri4/rc.txt`: atomic-discharge rc=0, poss-ctx-follow rc=0, ALLDONE). Each log has 6 lines of `movers=0 asymmetric=0` (population 8088; c-default, c-vm and emit-ir, byte and `-e utf8`). The two kept keys' arms are identical to the pre-demotion base apart from the declared `.flags` line. OWED: none.
