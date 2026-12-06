# k177fix: an over-cap auto DFA artifact declines to the VM (K177)

## Summary

K177 is fixed on branch lane/k177fix. Before the fix, under `--engine=auto`, a DFA artifact that was still over an emitted-size cap after the DFA's own size rungs was refused. The VM could host the same pattern. The size-cap ladder `fit_rungs[]` (src/core/compile.c) now has one more row, `decline-dfa-size`. It is rung 4b in limits.md §8.4. It sits right after `drop-premul`. It sets `dfa_disabled` with the same cells as `sel1-drop`, and the retry ships the VM with no prefilter. The VM artifact is stamped `ENGINE_SEL "size-cap-retry"` and `ENGINE_WHY "dfa over the emitted-size cap: N bytes (limit CAP) at pattern offset 0"`.

Results:
- Plain witness `[ab]*a[ab]{13}c?d?e?f?`: now compiles (VM, 24,275 B).
- Same witness under `--engine=dfa`: still refuses.
- Same witness under `--size-cap=refuse`: still refuses. The row is degrading and inside the switch's reach (limits.md §8.4¶3).
- Lever witnesses `(?<=[^a]{N})a|(?<=[^b]{N})b|(?<=[^c]{N})c|d` with `--harness=product`, N=22/24/31: all compile under auto (`size-cap-retry`) and refuse under `--engine=dfa`.
- Answers match libpcre2 10.46. I checked them through its C API (ctypes): 9 subjects for the plain witness and 8 for the N=24 lever witness. All agree.

The STOP RULE did not fire. The size is known at the one refusal site (compile.c, `size_cap_refused` with `size_cap_bytes`/`size_cap_limit`). That site is inside the attempt loop's one `setjmp`, so the decline is an ordinary row.

## Fix

Everything below is in src/core/compile.c unless named otherwise.

- **The row.** `decline-dfa-size` is on `FIT_L_SIZE`, `degrading`, `fof IN`, `deny 0`, `retries 1`, `once`.
  - Its predicate `fit_decline_dfa_applies` is `fit_sel1_eligible` (auto, no `-fprefilter`, no island route) `&& !dfa_disabled && job->fit.chosen == ENGM_DFA`.
  - It writes `sets = { DD_SET, CR_TO_NONE, SDR_KEEP, 0, FIT_CARRY_SIZEWHY, latch false, restart false }` and `cells = size-cap-retry` on both prefilter outcomes.
  - Its note prints "dropped the DFA engine -- the pattern runs on the VM (backtracking) engine instead ...".
- **`FIT_CARRY_SIZEWHY`.** This is a new carry bit. It formats the refused figures into `overflow_why`, which `forces_dfa_overflow` turns into ENGINE_WHY on the retry. It is the size counterpart of `FIT_CARRY_OVW`.
- **Attempt bound.** `COMPILE_MAX_ATTEMPTS` goes up by 1. The trace build's `fit_tables_selfcheck` agrees with the table's bound: no CANDORACLE on any fallback-table witness.
- **Trace-only legal sequences.** Six new pairs: end-mark, landmark-walk, anchored or premul followed by the decline; and the decline followed by drop-handoff or drop-islands.
- **`Ctx.dfa_size_declined`** (internal.h). It is seeded from the row's fired bit, the way `anchored_dropped` is.
- **`esel_of`'s premise check** (select_engine.c) now excludes this case. The decline can follow `drop-anchored`/`drop-premul` (`size_drop_rung != SDR_NONE`). Both stamp `size-cap-retry`, so nothing is lost from the attribution. The `--list-axes` text for `size-cap-retry` now names the decline.
- **No T2 (prefilter admission) row was added.** `--emit-ir` refuses a DFA-chosen pattern before any size is measured, so a size-declined listing is unreachable. Its admission row is `overflow-drop`, which no one sees.
- **Witnesses.**
  - tests/codegen/run_fallback_table.sh:
    - `seq-decl`: `drop-premul@size > decline-dfa-size@size`, with `dd=1` on record 2
    - `seq-decldfa`: `--engine=dfa`, ends in `refuse`
    - `seq-declref`: `--size-cap=refuse`, gives `refuse@size`
    - `att-scdecl`
    - `note-decl`
    - Result: 166/0 locally.
  - tests/size/size_decline_dfa.rxt holds the answer cells (harness: 9/0).
  - tests/resource/run_resource_tests.sh: `size_moved` row 1 `(?:[a-z][0-9]){1,13000}` now declines under auto, so it gained `--engine=dfa` (the refusal there is measured at 1,037,298 B).

Residual, not fixed:
- On a decline, the notes of the DFA rungs that fired first still print. For example, "dropped the premultiplied DFA transition table" prints although the shipped artifact is the VM. limits.md §8.5¶3b says so.
- docs/design/dec_fallback.md's row list was not updated; the spec is the contract.

## Spec

- limits.md:
  - §3.3.4¶3 (new): the decline, and where the refusal stays.
  - §8.4 table: row 4b.
  - §8.4¶2: 4b is the DFA's last rung.
  - §8.4¶3: "all ten" becomes "all eleven".
  - §8.5¶3b (new): the stamps.
  - §8.5¶5 and §8.5¶6: 4b added.
- match_api.md:
  - §6.3.3¶2: the one ENGINE_WHY exception.
  - §6.3.3¶3: the `size-cap-retry` row names the VM case.
- tuning.md §2.11¶3: auto's exception now covers an over-cap DFA artifact.
- docs/design/checkers.md 3.7: one marked bracket after "No new rung". It says the general rung now exists and the owner's go supersedes that wording for it; H-LADDER's product rung stays unfired.
- known_issues.md K177 is marked FIXED.
- No deny flag, so tuning.md gets no per-row entry. No abi bump: no artifact that compiled before changes (Identity below).

## Siblings

- **Same site, both caps.** `size_cap_refused` is set at exactly 1 site (compile.c). The row is asked on that label, so it covers both the code-bytes and the total-bytes cap. There are 7 `"pattern too large"` sites in src. 4 are VM-only (emit_vm.c: node cap, nested repeats, replication). 2 are the size site this row covers.
- **One sibling of the class, not fixed: the NFA state cap.** It is src/ir/nfa.c `"pattern too large (NFA exceeds %lld states ...)"`. Under auto, `(?:(?:(?:(?:(?:(?:a|b){41}){41}){41}){41}){41}){41}` refuses on it, while `--engine=vm` compiles it (measured here). That is the same shape of defect: an auto selection refused on a DFA-side build limit the VM does not need. limits.md §3.3.3¶1 states it as deliberate ("PCREC_MAX_NFA_STATES ... no fallback engine"), and it is not a size cap. I am flagging it for the manager, not fixing it.
- **DFA state-cap rows.** These are `too complex for the DFA engine`, 3 sites in dfa.c, and they already decline through `sel1-*`.

## Plants

- **S4390** (new; tests/mech/sabotages/S4390_decline_dfa_size_row_deleted.sh) makes the row never apply (`... == ENGM_DFA && false`). That makes the row transparent to `fit_walk`, which is the row deleted for the walk. I did not plant `.applies = NULL`, because that leaves the predicate unused under `make strict`.
  - Detector: fallbacktable. `seq-decl` refuses, `att-scdecl` and `note-decl` go red.
  - SAB_REACH: the default build's artifact carries the row's own ENGINE_WHY text. Run on this tree it prints `1` (expected `1`).
- **S238** re-aimed, SAB_COUNT 6 -> 7. The new row shares its `.cells` line, and the intent (every size-drop rung unstamped) holds.
- `scripts/m6read_check_sab_anchors.py`: rc 0 after both. It had caught S1714's anchor, which my edit had moved by one column; I restored the column.
- The plant validation is OWED, as queue job 481-k177fix-mech (S4390, S238, S1708). The REACH_ONLY matrix is OWED as 482-k177fix-reach.

## Identity

- **The ladder is reached only from a refusal.** A pattern that compiled before never arrives at this row. The other code it touches only matters when the row fires: the premise exclusion and the carry are gated on `dfa_size_declined`, and the seeding is a bool.
- **Expected movers:**
  - previously-refused auto DFA patterns, now VM artifacts;
  - the registry dumps: `--list-axes` (the size-cap-retry text) and the fallback-table listing (one new row).
- **Known corpus mover:** resource `size_moved` row 1, already re-aimed above.
- **The emit_sweep identity run against main 390c57f49 is OWED**, as queue job 483-k177fix-ident. Movers go to `/var/tmp/pcrec-pcrec/scratch/k177fix/ident/movers.tsv`, and the expected count is 0 outside those classes. If an artifact that compiled before moves, that is a STOP: report it before any abi bump. `make test-codegen` runs inside the owed make test.
- **What has already passed:** `make strict` (clean), the fallback-table suite (166/0) and the new .rxt (9/0).

## STATE AT HANDOFF

STATE: delivered, validation OWED. Rulings file: empty at every read, so no R-n has been applied.

Commits are on lane/k177fix: the code with its witnesses, then the spec hunks, then the plant. Queued jobs, in run order:
- `479-k177fix-pins`: regen_pins for the new .rxt. It commits the pin diff on the branch, or exits 1 on a LOSS and leaves it uncommitted for a human.
- `480-k177fix-test`: make test, after the pins job. Verdict: `scripts/verdict` on its perfrun log.
- `481-k177fix-mech`: S4390, S238 and S1708.
- `482-k177fix-reach`: REACH_ONLY over the whole matrix.
- `483-k177fix-ident`: the identity sweep against main.

A fresh agent reads these verdicts.
