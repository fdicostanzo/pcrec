# k182fix — report (K182: a scan restart drops an in-flight match on seeded DFA machines)

## Summary

STATE: delivered; validation queued (make test and the two new mech rows are
OWED: see Validation).

Review r199's ANS-1 is confirmed, and the mechanism matches the review's. It
is a DEFAULT wrong answer on main b5b86c4de: the premise test printed nomatch
for all five witnesses with this worktree's own build at its tip. It is filed as
K182 in docs/dev/known_issues.md. The fix is a CONDITIONAL RESEED: one helper,
`pf_emit_ofs_land` in src/gen/emit_dfa.c, writes the candidate landing of
all four offset-set/run-pinned rows. On a seeded machine it reseeds only
`if (cand != scan_position)`. This is the rule the DFA hat's `moved` hook and
the handoff's `> K` move already followed.

- Answers: 62 of 280 generated/review patterns had wrong answers before the
  fix (3,867 wrong in total). After the fix: 0. All five witnesses are right.
  Find-all over 1 MB subjects matches python `re.finditer`.
- Sibling sites: 1 site fixed (the helper, shared by the 4 rows; 2 of the rows
  are reachable on seeded machines today). 1 site was argued not to be a hole
  (the `-bounded` fall-back reseed). The others are guarded or not applicable.
  No kit site has the defect.
- abi: program-only under D207. abi stays 114 and (B) is self-pinned to
  4a3d0c632. No spec sentence describes the ofs reseed, so there is no spec
  hunk.
- Ids: K182; sabotage S4443 and S4444.
- Last ruling applied: none (the rulings file was empty at every checkpoint).

## Class and siblings

The defect CLASS: a restart that writes a fresh start assumes that "state `s0`
with no accept = nothing in flight". After a minimization merge that is false.
Mechanism, checked on the emitted artifact of `(?<!b)XYZ(?:bXYZ)*c`:
1. After `XYZb` the loop's thread wants exactly what a match from the subject
   start wants, so minimization merges that state into `s0`.
2. The scan reaches state 0 by a transition, with no accept.
3. `rx_ofsskip` returns the scan position itself.
4. The landing wrote `seed[cls('b')]`, where `(?<!b)` is false, so the thread
   is dropped.

With `-fno-offset-skip` the same subjects answer right.

When it entered: f5a3a3a53 ([OPT-K], 2026-08-28, abi 8 -> 9; found with
`git log -S pf_emit_ofs_reseed`). Minimization had been in the tree since
b2de62f5f (2026-08-09). The run-pinned pair inherited the defect at 6d92764d5
(2026-09-25).

Siblings, found by grep: 7 `CAND_DECLINE_RESEED` rows, and every emitted
`seed_state[` text (`pf_emit_ofs_reseed`'s 3 calls, `pf_moved_reseed_of`,
`seed_init_line` x2, `emit_attempt`, `revend_seed_state`). Each one was
classified with a witness probe (6,000 token-fuzz subjects vs libpcre2 10.46):

| site | verdict | witness |
|---|---|---|
| `offset-set-bounded` candidate landing | SAME DEFECT, fixed | 55 wrong patterns -> 0 |
| `run-pinned-bounded` candidate landing | SAME DEFECT, fixed | 7 wrong patterns -> 0 |
| `offset-set` / `run-pinned` (unbounded) | same text, fixed by the same helper; not reached on a seeded machine (a seed comes from a class context, which sets `views`, so the bounded twin is taken) | 0 of 280 census artifacts; 8 `(?m)^` probes take `memchr` |
| `-bounded` fall-back landing at n-1 | NOT A HOLE (see below) | 346,889 moved reseeds from a stale `s0` in the fixed census, 0 wrong |
| `handoff-reentry` | GUARDED (reseeds only inside its `> K` move) | `\b(?:foo|bar)(?:_(?:foo|bar))*;` (717 stale reseeds) and `(?i)(?<!b)xyz(?:bxyz)*c` (2,604): 0 wrong |
| DFA hat `first-memchr-bounded` / `first-class-bounded` (the kit's `moved` hook) | GUARDED (the kit pastes it as an `if` on a move) | `\bab(?:cab)*d` and `(?<!b)[XQ]YZ(?:b[XQ]YZ)*c` under `-fno-offset-skip -fno-req-handoff`: 0 wrong |
| the kit's window RESEED alternative | NOT A KIT SITE: it only selects the offset-set rows, and the reseed text is pcrec's (fixed here) | — |
| `rev-end`, reverse walks | NOT APPLICABLE (one fresh entry, no in-scan restart) | `\bab(?:cab)*d\z`, `(?<!b)XYZ(?:bXYZ)*c$`: 0 wrong |
| entry initializers, `emit_attempt`, find-all's next start | NOT APPLICABLE (a new search or attempt) | find-all counts equal `re.finditer`: 3,453 / 4,287 / 95,401 (base: 2,879 / 3,585, which is the in-search defect) |
| VM hybrid prefilters | NOT APPLICABLE (no seed table: 0 reseed sites in 21 vm-engine census artifacts; `\b`/lookbehind + backref probes emit none) | — |
| primed machines | declined from every RESEED row (DFACT_PRIMED); [CHECKERS] U3 3d-B must keep this rule | — |

Why the `-bounded` fall-back reseed is not a hole:
- It runs only where `scan_position + 1 < n`, so it always moves.
- A miss means there is no candidate in [scan_position, n-1).
- An accept of the dropped state is an accept of `s0`'s language. That is a
  match word starting at some q >= scan_position, because on a one-byte seeded
  machine the context byte is not part of the DFA word.
- The candidate test is necessary on match words, so q >= n-1 > scan_position.
- Such a start carries its true context, which the fresh start at n-1 also
  reads.

The same argument covers every moved landing.

Population:
- Generated `CTX L(?:S L)<rep> T` family: 200 shapes (scratch `gen.py`,
  seed 182) plus r199's 60 and its 20 hand rows, 6,000 subjects each. 62 of 280
  patterns were wrong before the fix (3,867 answers), 0 after.
- Corpus: 10 of 6,144 distinct `.rxt` patterns change emitted text on the
  default axis. All are seeded `offset-set-bounded`/`run-pinned-bounded`; one
  of them is call-bearing, `(?:\b(?1)|x)(a+)`. None of the 10 had the
  `CTX L(?:S L)* T` shape.

## Fix

The choice was conditional reseed vs declining the rows where `s0-fresh` is
false. I chose the conditional reseed, for these reasons:
- Answers are equal: the conditional is 0 wrong everywhere; the fact-decline
  answers right by construction where it declines.
- The conditional is cheaper on the affected rows. Measured with
  `perf stat -e instructions:u -r 5`, taskset core 15, nice 19, 1 MB token
  subjects, all-matches loop. "decline" means the rows denied
  (`-fno-offset-skip -fno-run-prefilter`, which lands on `handoff`); this is a
  proxy for the fact-decline on fact-false rows.

| pattern (fact) | base (WRONG answers) | fix | decline |
|---|---|---|---|
| `(?<!b)XYZ(?:bXYZ)*c` (false) | 26.65M, 4,720 matches | 28.42M, 5,504 | 29.79M (+4.8%) |
| `\bab(?:cab)*d` (false) | 36.66M, 2,315 | 37.27M, 2,744 | 37.76M (+1.3%) |
| `\bAB(?:_AB)*c` (false) | 40.30M, 2,879 | 41.11M, 3,453 | 41.88M (+1.9%) |
| `(?<![a-z])abc(?:dabc)*e` (false) | 61.79M, 3,585 | 62.69M, 4,287 | 63.43M (+1.2%) |
| `(\bfoo\b)` (same answers) | 44.09M | 44.24M (+0.34%) | 42.09M |
| `(?<!x)ab(?<!xb)` (same answers) | 121.20M | 121.77M (+0.47%) | 120.77M |

  The fix costs +0.34% and +0.47% on the two same-answer seeded rows: one
  compare per restart. The fact-decline would not touch those rows, but it
  needs a fact reader that is not on main (a new mechanism; the brief's stop
  rule). The base's lower counts on the first four rows are partly the work it
  skipped by dropping matches.
- An observation outside this lane: `handoff` beats `offset-set-bounded` on
  `(\bfoo\b)` (42.09M vs 44.24M). That is a row-ranking question, not K182.

The change (commit 4a3d0c632):
- `pf_emit_ofs` and `pf_emit_ofs_bounded` call `pf_emit_ofs_land`.
- The comments on `pf_emit_ofs_reseed`, the two emitters and the new helper
  state the rule and the move argument.
- On a machine with no seed the emitted text is unchanged.
- Emitted consequence: seeded ofs artifacts gain
  `if (cand != scan_position) { ... }`. This is program text, not interface,
  so it is program-only under D207. abi stays 114. Comparison (B) is
  self-pinned in tests/codegen/run_recursion_identity.sh to 4a3d0c632, the
  last src commit; the manager re-pins to the landing merge. ABASEPIN is
  unchanged, pending the recid verdict: the one call-bearing mover may appear
  in (A) on purpose.
- Spec: no docs/spec/ sentence describes the ofs rows' reseed. The searched
  terms were reseed/re-seed/landing in match_api.md and tuning.md; the
  `handoff` row's "re-seeded where the machine seeds" is unchanged and still
  true. The caller-visible effect is that answers now equal PCRE2's, which the
  spec already promises. So there is no spec hunk.

## Witnesses

Corpus rows, oracle-verified by `verify_rxt.py` (python3 `re`; ALL CHECKS
PASSED) and by libpcre2 10.46 (the r199 kit oracle):
- `tests/offsetskip/offset_skip.rxt` §9 (offset-set-bounded): all six
  patterns, `(?<!b)XYZ(?:bXYZ)*c`, `\bXYZ(?:bXYZ)*c`, `\bab(?:cab)*d`,
  `\bAB(?:_AB)*c`, `\bitem(?:xitem)* done` and `(?<!x)hello(?:xhello)*world`,
  with `m` cells and the context's `n` cells.
- `tests/offsetskip/run_pinned.rxt` K182 block (run-pinned-bounded):
  `(?<![a-z])abc(?:dabc)*e`.
- With the pre-fix compiler: offset_skip.rxt has 15 failed cases and
  run_pinned.rxt has 3. With the fix: 184 passed, 0 failed (harness,
  `tests/harness/run.sh` on both files).
- `tests/codegen/run_offset_skip.sh` §2b gains three K182 rows. Each one
  requires the witness to stamp its row (the [MECH-REACH] pairing) and every
  `scan_position = cand;` to sit directly under the move guard. Result: 27
  passed / 0 failed. Control with the pre-fix compiler: 3 failed.

Sabotage rows (`tests/mech/sabotages/`) plant the unconditional landing back
into `pf_emit_ofs_land`:
- S4443 (`S4443_offset_set_reseed_unconditional.sh`) and S4444
  (`S4444_run_pinned_reseed_unconditional.sh`).
- Suites: `harness` (target: their .rxt file) and `offsetskip`.
- `REACH_ONLY=1`: rows=2 reached=2.
- `VALIDATE_ONLY`: 2 valid.
- `cloud_population.sh`: PASS. `check_sab_reach_arms.py --selftest`: green.

The unbounded rows have no sabotage row of their own: they share the one
planted site, and no seeded witness reaches them (see the siblings table).

## Validation

Run in the lane:
- `make strict`: clean.
- `tests/harness/run.sh tests/offsetskip/offset_skip.rxt tests/offsetskip/run_pinned.rxt`:
  184/0.
- `AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh` (same two
  files): 0 mismatches, 0 `UNDOCUMENTED refusal`. The only AXIS FAIL lines are
  the K35 refused-documented floor on a 2-file subset, which is expected noise.
- `tests/codegen/run_offset_skip.sh`: 27/0.
- `scripts/regen_pins.py`: lost=0, problems=0. It moved d3_census, d3_floor,
  the rxtsource counts and manifest_s2_vm_forced (+7 rows); committed
  f9301265c.
- `python3 scripts/m6read_check_sab_anchors.py`: all plants apply.
- `tests/core/start_readers_check.py`: PASS. This lane adds no start reader;
  the helper calls the existing `pf_emit_ofs_reseed`.
- `REACH_ONLY` mech: 2/2 reached.

OWED (queued with scripts/boxqueue; the manager watches them):
- `200-main-k182fix-test`: build plus full `make test` via perfrun on this
  worktree. The verdict is the job's make log `job.log.make` (grep
  `'\*\*\* \[(Makefile:[0-9]+: )?test-'`).
- `300-main-k182fix-mech`: `bash tests/mech/run_sabotage_matrix.sh S4443 S4444`,
  chained after the test job. Completion line: `== mech run COMPLETE: 2 rows`.

## STATE AT HANDOFF

- Branch lane/k182fix. The tip is the commit carrying this report (named in
  the handback).
- Last ruling applied: none (k182fix_rulings.md empty).
- Owed: the two queued jobs above.
- Recid ((B)/(A)) is the manager's battery stage at landing; (B) is
  self-pinned.
- Follow-ups for the manager, not done here:
  - r199's u3fixd2 lane rewrites 3d-B's THE CENSUS paragraph and its
    general-form sentence from this outcome. Seeded machines now meet the
    move-only rule on every reseeding row, so `s0-fresh` is not needed for
    them.
  - The D27 spec-first author for the seeded/primed restart family (accepted
    recommendation) can start: the design is known.
- Scratch tooling (not committed): `$PCREC_TMPDIR/scratch/k182fix/bin/`
  (drill.py, gen.py, census.sh, mover1.sh), the census outputs `cen_base.txt`
  / `cen_fix.txt`, `movers.txt`, and `perf/`.
- DELIVER FILE NOTE: `k182fix_deliver.txt` says `owed: queued`, which lanecheck reads as a job KEY named `queued` ("owed job queued is not in the box queue", rc=1). The owed keys are 200-main-k182fix-test and 300-main-k182fix-mech, both pending in the box queue at handoff; the deliver file is the manager's to correct (lanes never edit it). Every other lanecheck item passes.
