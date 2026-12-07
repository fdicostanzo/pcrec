# landproof — [CHECKERS] U3 prerequisite LANDING-DELETE-OR-PROVE

Lane landproof (opus), 2026-12-07, branch `lane/landproof` cut from main e975ad7fb.
Brief: argue start_landing.md §2.4's theorem on a PRIMED forward machine and delete the
`landing` decline (A), or refute it with a run counterexample and keep the decline, making
`start_landing_assert_unseeded` read the start-index column (B).

## Summary

Outcome **(B)**. The manager's lean (A) does not hold. start_landing.md §2.4's theorem FAILS on a
primed forward machine. On a primed machine the checker's context rides in every state, so the
states that hold only fresh threads form a family, and the NEXT guard tests `s0` alone. The NEXT
block also lands on the checker's context bytes. Counterexample, RUN against libpcre2 10.46:
`[ab](?:c(?<=xac)|)` on `xa` from 0, with the decline deleted, gives 0,2 where libpcre2 gives 1,2.
That is 13,242 wrong cells out of 131,836. r175's five witnesses showed 0 diff only because of
their single-first-byte required-byte handoff.

The `landing` decline therefore STAYS. `start_landing_assert_unseeded` now also reads the
start-index column (`pcrec_dfa_seed_rows(fd) > 1`), so a deleted decline is a loud compile
failure rather than a wrong answer. `landing` moved from a structural REACH row to two answer cells
(the DECLINE_REACH list is deleted). S4302 is re-described; S4412 (new) is the plant that deletes
both the decline and the assert's new read. checkers.md row LANDING-DELETE-OR-PROVE is CLOSED, and
start_landing.md §2.4 and §2.6 L3 are corrected. The default path is unchanged: the assert emits
no text and is reached only past the decline.


## Argument

Written before any build change, step by step against start_landing.md §2.4's own
statement. The subject is a PRIMED forward machine F: `pcrec_dfa_primed(F)` holds (some
row of the start-index column past 0 starts some atom in a different state than row 0),
which on today's tree means a lookbehind consumed on the forward side by a checker in
the product (checkers.md §3.6/§3.10).

**What the (A) claim needs.** The carried row phrases it: "the landing reads a POSITION;
priming changes only which seed state the walk starts in at `handoff_position`". If that
were so, every step of §2.4 would go through unchanged, because the theorem never reads
the seed's state id except in Lemma 1's base case. So the argument reduces to: does
priming touch F's states anywhere OTHER than the seed at `handoff_position`?

**Step 1 (§2.1, the record's site).** The landing record is written inside the NEXT
block, whose guard is `<state> == <s0 cell> && last == (size_t)-1`. The block runs at a
position iff F holds the ONE state `s0` there. This is unchanged on a primed machine.

**Step 2 (Λ, §2.4 Λ.1-Λ.3).** Λ is a fact about the pattern's NFA (`Job.nfa`): the
start closure, assertion-free, accepting or dead after one character. A primed machine's
lookbehind sits PAST the first character (Λ.1 excludes an assertion in the start
closure), so Λ can hold on a primed machine, and it does on all five r175 shapes
(`a(?:c(?<=xac)|b*)` and kin: after `a` the empty / `b*` branch accepts on an
assertion-free path). Nothing in Λ reads the checker.

**Step 3 (Lemma 1, base case).** "Λ.1 implies F is unseeded ... so the initializer writes
`s0`." On a primed machine this is FALSE as stated: the initializer is
`primed_seed_state[row * ncls + class(byte before)]`, which is not `s0` when the bytes
before `handoff_position` drive the checker (`x` before `a` in the witness). The
conclusion the base case needs survives, though: at the first landing (the record's
initializer, `fwd.from`) every NFA thread alive started there, whatever the checker
component holds. So the base case is repairable: the answer reads the position, and the
seed only selects the checker component. Up to here the (A) phrasing holds.

**Step 4 (Lemma 1, inductive step) — FAILS.** The step's last sentence: "So at the
character boundary F holds only fresh threads, which is the start closure, WHICH IS
STATE 0, and the guard runs at `L'`." On a primed machine the state F holds after the
landing thread dies is the pair (the start closure, the checker's context), and the
checker's context is a function of the bytes F just stepped. "Fresh threads only" is
therefore a FAMILY of states (one per checker context that some byte sequence reaches),
of which `s0` is one. Priming is not confined to the seed at `handoff_position`: the
checker component rides in every state F visits, so a byte that kills every NFA thread
can still move F to a fresh-family state other than `s0`. Then the guard does NOT run at
`L'`, the record keeps the stale `L`, and Lemma 2's "the first accept is the landing
thread's" is read against the wrong landing.

There is a second, compounding fact on the same step: the NEXT row's candidate set
(`can_begin_match`) is "bytes that move F off `s0`". On a primed machine that set
contains the checker's context bytes (`x` for `(?<=xac)`), which start NO match. So the
NEXT block itself LANDS on such a byte: the record is written at a position where the
only thing that begins is a checker context, never a thread that can accept. §2.4's
"Skipped bytes start no match (the NEXT row's own soundness)" is still true, but the
converse that Lemma 2 uses (the landed byte starts the thread that accepts) is not.

**Step 5 (the predicted counterexample).** Needed: (i) Λ holds; (ii) a checker context
byte that is not a first byte of the pattern; (iii) nothing skips the scan past that
byte before the NEXT block runs. `[ab](?:c(?<=xac)|)`: Λ holds (after `a` or `b` the
empty branch accepts), `x` primes the checker, and with two first bytes there is no
required-byte handoff. On `xa` from 0: the NEXT block runs at 0 (F at `s0`), lands on
`x` (a can-begin byte), records 0; F steps `x` to the fresh-family state "after x" (not
`s0`), so the block does not run at 1; F steps `a` and accepts at 2. The landing row
reports (0,2). The leftmost match is `a` at 1: (1,2).

**Step 6 (why the r175 sweeps found 0 diff).** All five r175 witnesses begin with the
single byte `a`, so they carry a required-byte handoff (`RX_REQ_BYTE "97"`):
`handoff_position` is the first `a` at or after `search_from`, and under Λ every `a` is a
match start that accepts one character later. The landing therefore always equals the
initializer, and the record's inductive step is never exercised. The 0 diff is a
property of the witnesses' first-byte set, not of the landing on primed machines.

**Conclusion: (A) is REFUTED.** The theorem holds on a primed machine only where the
induction never steps (a single-byte first set with the handoff). Its general form would
need the guard (and the record) to fire on every fresh-family state, i.e. the
NFA-component of F's state, which is exactly the "excursion condition" product walk §2.3
declines to build. The decline stays (outcome (B)).

The counterexample was RUN (Runs, below), on a probe build with the decline's role
emptied (the r175 VLAND edit), against libpcre2 10.46.

## Changes

- `src/gen/emit_dfa.c` `start_landing_assert_unseeded`: `seeded` also holds when
  `pcrec_dfa_seed_rows(fd) > 1` (the one spelling of "start more than one byte's"). The header
  says why, and the internal-error text names a SEEDED or PRIMED machine. Nothing is emitted.
- `tests/lookaround/run_product_emit.sh`: `landing` has two DECLINE cells,
  `[ab](?:c(?<=xac)|)` on `xa` from 0 giving 1,2 and `[ab](?:c(?<!xac)|)` on `zxacb` from 0 giving
  2,3 (both answers are libpcre2 10.46's). The DECLINE_REACH list and its loop are deleted: `landing`
  was its only site. The tie to `decline_rows[]` now reads two kinds, cell and cost, still pinned
  at 9 sites.
- `tests/mech/sabotages/S4302_landing_decline_deleted.sh`: header, detector, DESC and REACH witness
  re-aimed (the REACH pattern is now `[ab](?:c(?<=xac)|)`). Same anchor.
- `tests/mech/sabotages/S4412_landing_decline_and_assert_deleted.sh` (new): the two-site plant.
- `tests/mech/sabotages/S4301_cover_entry_decline_deleted.sh`: a header note that the
  DECLINE_REACH row it once moved is deleted.
- `tests/ci/cloud_mech_shards.tsv`: re-derived with `make cloud-reweight KIND=mech`, so S4412 is in
  a shard. `make test-cloud-population` is green.
- `docs/design/checkers.md`: the LANDING-DELETE-OR-PROVE row is CLOSED with outcome (B); the (i)
  site-table row `landing` is now WITNESSED; the AS BUILT (i) paragraph is annotated.
- `docs/design/start_landing.md`: §2.4 gains "On a primed machine the theorem FAILS"; §2.6 gains
  "L3 on a PRIMED machine" (a conjunct read through the decline, plus the assert).
- `docs/dev/plan.md`: the U3 prerequisite note marks LANDING-DELETE-OR-PROVE closed.
- The lanes history index line.


## Plants

| id | edit | detector | measured (mech matrix at 0e94dd6ed) |
|---|---|---|---|
| S4302 (re-described) | `landing` decline role `CDR_NONE` | prodemit DECLINE `landing` cells: compile failure, "the RECOVER row `landing` reached a SEEDED or PRIMED machine" | DETECTED, reach ok(1/1), prodemit 2 fail / 21 pass |
| S4412 (new) | the same, plus the assert's `pcrec_dfa_seed_rows(fd) > 1` term removed (two sites, one file; one site alone cannot be falsified at the answer) | prodemit DECLINE `landing` cells: wrong answer (`xa` from 0 gives 0,2) | DETECTED, reach ok(1/1), prodemit 2 fail / 21 pass |

The S4302/S4412 pair separates the two guards: S4302 shows that the assert fires (a compile
failure, verified on a probe build); S4412 shows that the cells net the hazard at the answer when
the assert is gone. `python3 scripts/m6read_check_sab_anchors.py` passes: every anchor applies.


## Runs

- PREMISE TEST (clean worktree build at e975ad7fb): `bash tests/lookaround/run_product_emit.sh`
  green, 23 passed / 0 failed. Its DECLINE_REACH rows named `landing` (five rows).
- PROBE (decline role emptied, the r175 VLAND edit; not committed). Sweep over the alphabet
  `abcxz`, every subject up to length 6, every startpos (131,836 cells per pattern), with the
  pcrec `_search` batch driver checked against libpcre2 10.46 (pcre2_ctypes):
  - `[ab](?:c(?<=xac)|)`, `(?:a|b)(?:c(?<=xac)|b*)`, `[ab](?:c(?<!xac)|)`, `b|a(?:c(?<=xac)|)`:
    take `landing`, 13,242 cells wrong each (first `xa` from 0: 0,2 vs 1,2).
  - r175's five (`a(?:c(?<=xac)|b*)`, `a(?:c(?<=xac)|)d*`, `a(?:cc?(?<=xac)|)`,
    `a(?:c(?<=xac)|b|)`, `a(?:c(?<!xac)|)d*`) and `a(?:c(?<=zac)|)`: take `landing`, 0 wrong.
    This confirms the req-byte handoff explanation.
- With the change (decline kept): `[ab](?:c(?<=xac)|)` and `a(?:c(?<=xac)|b*)` take
  `reverse-pass`, 0 wrong of 131,836 each.
- PROBE with the change plus the decline deleted: both patterns fail to compile with the new
  internal error (the assert fires).
- `bash tests/lookaround/run_product_emit.sh` on the change: 22 passed / 0 failed (23 before, minus
  the deleted reach line; the "decline:" line counts 10 cells).
- `bash tests/mech/run_sabotage_matrix.sh S4302 S4412`: `== mech run COMPLETE: 2 rows
  (unexpected: 0, undetected: 0, unreached: 0, anomalies: 0 ...)`.
- `make test-plan-lint`, `make test-spec-history`, `make test-cloud-population`: green.
- `make strict test-codegen` (the identity gate): see STATE AT HANDOFF.
- Scratch tools (not committed): `$PCREC_TMPDIR/scratch/landproof/{sweep.sh,bdrv.c,borc.py,orc.py,cells.tsv}`.


## STATE AT HANDOFF

- STATE: delivered. Branch `lane/landproof`; the last code commit is 0e94dd6ed, followed by doc
  commits. Rulings file: empty at every read, so no R-n was applied.
- Validation COMPLETE (worktree build at 0e94dd6ed, re-run at a97840f50):
  `make strict test-codegen` passed with no `*** [..test-` line (944 PASS, 0 FAIL, run_group
  22/22, identity gates included; the log is `$PCREC_TMPDIR/scratch/landproof/codegen.log`).
  run_product_emit.sh: 22/0. Mech S4302 and S4412 both DETECTED.
- OWED: the branch `make test`, queued as box-queue job `200-landproof-b20261207122410439256.test`
  (perfrun; owner landproof). Its verdict has not been read. Expect no
  `*** [Makefile:N: test-X]` line; read it with `scripts/verdict`.
- For the critic round: the general form of a landing on primed machines (the guard and record
  firing on every fresh-family state) is §2.3's excursion product. It is not built and no row is
  filed: no measured need (D77).
