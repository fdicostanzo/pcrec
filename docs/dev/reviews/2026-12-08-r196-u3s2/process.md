# r196 crit-u3s2 process (coordinator)
setup start 2026-12-08T10:46:00-05:00
SUBJECT=785062c8655c4ce65a4db3c0734fde4e903450fb (lane/u3s2)
BASE=fedd0274582b39fe0d1b0ba23f7bf975e57a86cc (lane parent = merge-base)
main HEAD at freeze=5420f4494 (journal only since BASE + b7e5b1a17 plan FLAG-DEMOTE)
rulings freeze: decisions.md/plan.md at 5420f4494
sweeps re-run started 2026-12-08T10:48:03-05:00 (coordinator job, ref-bin = BASE build, jobs 4 nice 19)
builds: SUBJECT review tree + BASE archive built unlocked nice -j2 (~5 min); plants S4423 S4424 S3898 S126 V1 V2 V3 (~10 min)
evidence re-run: reachsim.sh re-run = SAME-AS-COMMITTED (13 rows ok/MISS -> ok/ok; S901 MISS/MISS declared). sweeps A/B/B2/C + fidelity arms AV1, B2V2, B2ir, B2irV2 queued; emit_sweep takes boxlock itself, WAITING behind queue:200-main-u3s2-test
registry pin measured: BASE 249 PASS, SUBJECT 251 PASS (diff: -1 harness-only arm, +3 product/bit58 checks) -> pin HOLDS
coordinator notes (blind to critics): (1) committed B and B2 end rc=1 (REACH FLOOR + B2 arms-family <base> movers); B2 ran streams 1-2 only, design names stream 7 -fprefilter arm too -> B2ir queued. (2) §2.57 "long" vs -fno-ctx-node fallthrough (one-char body takes row 2 when row 1 denied). (3) S4423 plant also kills row 1 deny; V1 = faithful narrow plant. (4) R-1(c) classification of the 68 lever readers not visibly done in diff (run_axes INTERNAL_ARMS, run_lookaround_diff LOOK_FLAGS, run_product_emit LEVERS untouched).
critics launched 2026-12-08T10:51:35-05:00: identity, contract, checks (all opus)
critics: identity (opus) 417 s, 35 tools, ~545 compiles; contract (opus) 281 s, 34 tools, ~130 compiles; checks (opus) 421 s, 64 tools, ~330 compiles.
All three RETURNED IN THE LAUNCH TURN (background), files complete with CRITIC COMPLETE; final replies undeliverable (expected, SubagentHandback note). No resend/nudge needed.
verification: inline by coordinator (every CONFIRMED is a one-call repro or a quote): CHECKS-1 HOLDS (selftest FileNotFoundError rc=1 SUBJECT, green rc=0 BASE); CHECKS-2 HOLDS (cloud_population.sh FAIL mech DROPPED S4423/S4424 EXTRA S3953 rc=1, BASE rc=0); CHECKS-3 HOLDS (no .lever reader in src/cli at SUBJECT; BASE axes_dump.c:897/899); CONTRACT-1 HOLDS ((?=a?)b lever dfa -> +deny vm; (?<=a)b lever -fno-ctx-node dfa -> +deny vm); CONTRACT-2 HOLDS (testing.md "which tests/registry enforces"; tuning row 2 cites §6). No verifier agent launched.
freeze drift: none (main 5420f4494 unchanged at hand-back; decisions/plan/checkers.md unchanged).
draft written 2026-12-08T11:00:24-05:00

## Process observations
- All critics finished in 5-7 min with no setup time: the kit + 7 prebuilt plants (incl. 3 coordinator V-plants of the DATA cells and the narrow deny) carried the check lens; it classified every plant and found the two make-test reds by running two LIGHT tree-wide audits read-only (check_sab_reach_arms --selftest, cloud_population.sh).
- The two answer-free REDS (CHECKS-1/2) come from readers of a DELETED/ADDED sabotage row BY FILE PATH and BY POPULATION TABLE, not by the cell the charter enumerated. The charter's reader list was by cell/spelling (r193 F11 shape); the skill's "On a NEW test section, run every tree-wide test-enumerating audit" did not cover "adds/deletes a sabotage row".
- The emit_sweep evidence: a ONE-SIDED wrapper plus --extra builds an arms family whose <base> pair runs WITHOUT the extra, i.e. lever vs default: 495 'movers' that are outside the claim. The lane read them correctly but committed rc=1 evidence with no declaration.
- The coordinator's own sweep re-run is stuck behind the subject's make test on the box lock (emit_sweep takes the lock itself): with every critic returned in ~7 min, the coordinator's re-run is now the round's long pole.
## Proposed changes
1. SKILL §4 check-adequacy row, append: "A subject that ADDS or DELETES a sabotage row (or any file a population table lists) runs, read-only, `tests/ci/cloud_population.sh` and `python3 -I scripts/check_sab_reach_arms.py --selftest` and greps for the deleted row's FILE NAME (selftests open rows by path) (r196 CHECKS-1/2: two make-test reds the charter's by-cell reader list missed)."
2. SKILL §3 item 3 (code mode evidence re-run): "When the subject's identity evidence is an emit_sweep run with a ONE-SIDED wrapper binary, re-run it with `--extra-base` (both sides, no arms family) rather than `--extra` (whose arms family's <base> pair drops the flag); the committed run's every red line is either declared in its script or a finding (r196 IDENTITY-4)."
3. SKILL §3 item 2: "Start the coordinator's own box-locked re-runs FIRST, before plants and briefs; if the subject's own validation holds the lock, hand back with HANDBACK-PENDING rather than wait (r196: critics done in 7 min, re-run queued behind make test)."
## Framework notes
- A 3-critic code round on a small staged subject (one flag + one column + re-aims) delivered in ~45 min wall from launch to draft, ~25 min of it setup (builds, plants, kit). Prebuilt V-plants (data cell vs test) let one lens settle every 'which witness sees it' question without a verifier.

INCIDENT (coordinator): an unquoted heredoc executed two backticked commands while writing this file: `tests/ci/cloud_population.sh` (refused: not executable) and `check_sab_reach_arms.py --selftest` in the MAIN tree cwd (read-only lint; its scratch went to the default TMPDIR and was removed by the script; main tree git status clean afterwards). Lesson: quote heredocs that carry backticks (<<'EOF').draft done 2026-12-08T11:02:06-05:00
