# gfu2 report: [GRAPH-FORM] U2, stage A (the checker-product mechanism's no-mover groundwork)

## STATE AT HANDOFF

STATE: stopped. The stop is the honest one under the brief's STOP RULE: the full U2 cannot ship as one lane. A
dark `product` row reachable through `--harness=` would answer WRONG under the lever until the emitter half lands
(adist in accept recording, the priming table and its start-index column, the reverse RESOLVE phase, and the §3.10
decline readers). The manager accepted the split in R-1 (last ruling applied: **R-1**). This lane delivers stage A
only, per R-1.

Branch `lane/gfu2`, cut from f979cbfbd. Commits:
- 2cb51419f: stage A, the main body
- 4139958f9: the unreachable N_CHK arms made loud at entry (R-1), the S3728 plant, and the CLAUDE.md rows
- the report commit on top of those two

OWED: none. The deliver file declares none. The gate jobs below are queued and are the manager's to read; no lane
waits on them.

Box queue jobs (owner gfu2). Each one exits nonzero on red: the tool's rc is exec'd, and emit_sweep exits 1 on any
mover.
- `202-gfu2-b202612021044323650379.strict`: make strict. Already GREEN, 22 s.
- `200-gfu2-b202612021043583579265.sweep1`: emit_sweep, `--ref f979cbfbd`, corpus plus 77 witness lines.
- `201-gfu2-b202612021043583579265.sweep2`: the same with `--no-captures`.
- `203-gfu2-b202612021044323650379.mech`: S746, S890, S189, S889, S3728.
- `204-gfu2-b202612021044323650379.test`: make test through perfrun.
- `300-gfu2-axes`: make test-axes. One job with a 36000 s cap, declared in its header. Not sharded, because the gate
  is the whole target's verdict.

### Proposed split of the rest of U2 (for fresh lanes; each one has a gate, binding checks and needs)

**U2b: the forward checker mechanism in dfa.c, plus the checker builder.**
- Scope:
  - the payload member table (`obl` plus `dist`) and its dedup sites in `intern`/`make_state`
  - `gchk` plus projection
  - `checker_build` over a lookaround body
  - the direction-columned closure and step tables
  - tentative accepts and the per-view `adist` column
  - the NO_NEW_ACCEPT notempty root
  - the `refine_by` fourth call kind (the minimizer splits on payload)
  - the nfa.c arm that lowers a checker-hosted A_LOOK to `N_CHK` under `NFA_LOOK_PRODUCT`
- Still dark: no selection row admits PRODUCT.
- Gate:
  - emit_sweep identity against its base (dark, so zero movers)
  - a unit check that builds the machine for §3.11's families and compares its accept set with an erase-plus-VM
    reference over a generated subject set (tests/core, the `partition_check.c` shape)
- Binding checks:
  - the three loud N_CHK sites become real arms: dfa.c build entry, kset `wstart`, mark_distances
  - each one gets a REACH plant
- Needs: graph_form.md §3.2-3.5, the dfamemo key (`look` is already keyed; the payload must be too), PR-4 accessors.

**U2c: emission plus the lever row.**
- Scope:
  - accept recording reads `adist`
  - the priming table per direction, with its start-index column (seed 1 `primed`)
  - the machine-fact record (`primed`/`resolves`/`dist_accepts`)
  - the `product` row in `--list-axes`, reachable only through a `--harness=` arm in run_axes.sh INTERNAL_ARMS
- Gate: the brief's two declared dump deltas (the `--list-axes` row, and `seed 1 primed` with renumbering), plus
  answers under the lever through `tests/lookaround/run_lookaround_diff.sh` with `LOOK_FLAGS` and
  `PCREC=build/pcrec-harness`, including the utf8 witness `(?<=éé)x` on `ééx` from 4.
- Binding checks: a plant on the priming start index and one on adist accept recording, each REACH-proved.
- Needs: U2b. Note that S3728 already guards the form-W by-name seed lookup that `primed`'s new row would otherwise
  re-aim.

**U2d: the reverse pass and the RESOLVE twin.**
- Scope: the reverse build, the `SW` phase switch as a minimization input, and `resolves`.
- Gate: as U2c, under the lever, with lookbehind-heavy witnesses (§3.11's lookbehind families).
- Needs: U2b and U2c.

**U2e: the §3.10 decline readers and seed-site columns.** These are every fact reader that must decline on a
checker-bearing machine:
- kset
- spans
- land_char
- scan edges
- revend

Today, the ERASE lowering keeps all of them on the superset. The gate is `make test-axes` plus an
answer-identity census under the lever. Needs U2b.

**U2f: the plants and pins to close U2, plus a D27 spec-first author against graph_form.md's promises.**

## WHAT LANDED

No emitted byte moves. Everything below is no-mover groundwork for §3.1, §3.6 and §3.9.

**The lowering record `NfaLower`** (src/core/internal.h, src/ir/nfa.c).
- It replaces `EolLower`: the end-mark tails, plus `look` (`NFA_LOOK_ERASE`/`NFA_LOOK_PRODUCT`).
- Every NFA build site takes one, per §3.1's table:
  - compile.c's exact pair names `exact_lo` (PRODUCT when the DFA engine is chosen, which is still inert because no
    arm lowers to N_CHK)
  - islands, the collapsed rebuild, revend's marked build, lmwalk, and the landmark walk all name ERASE
- `pcrec_nfa_lower_erase`/`_product` are the two shared records.
- The record is stored on the machine as `Nfa.look`, beside `Nfa.nchk`, the checker-node count (0 today).
- `pcrec_look_erased` takes the record. The ERASE answer is unchanged.

**N_CHK.**
- It is appended after N_ACCEPT, so no ordinal moves. It comes with the `ChkSide`/`ChkPol` enums and the
  `NState.side/pol/chk` fields.
- R-1 required each arm that nothing can reach yet to be an assert or a loud failure. Each arm, and which it is:
  - `eps_edge`: an epsilon edge (its answer once the mechanism lands). It is never reached today, because the build
    entry below fails first.
  - dfa.c `pcrec_build_dfa` scan: LOUD (`DFA_INVARIANT`, at the build's entry, before `eps_cyclic`).
  - dfa.c `clo_walk`: LOUD (`DFA_INVARIANT`).
  - kset `wdrain`: passed as an assertion (the sound direction), behind the LOUD `pcrec_ctx_fail` at `wstart` while
    `nfa->nchk` is set.
  - `pcrec_nfa_mark_distances`: copies the fields, and is LOUD on an N_CHK in its pair construction (§3.1's declared
    non-combination: a marked build lowers ERASE).

**`N_CLASS.mark`.**
- It is a `CaseMark` (`UNRECORDED` everywhere until U8).
- The memo compares it in `nstate_same`. A comment there says why chk/side/pol are not compared: the memo is
  bypassed whenever `nfa->nchk`.
- The memo entry keys `look`.

**The build-site table** (src/opt/dfamemo.c).
- `PcrecBuildSite` rows carry a name, a cap (`TABLE`/`ANCHORED`/`GOTO`), prune, direction, mandatory/optional, and
  the next row.
- There are nine rows: search, attempt, reverse, match-here, retry, revend-forward/-reverse/-match-here, and
  landmark.
- They replace the hand-passed argument lists of every `pcrec_build_min_dfa` call.
- `pcrec_build_site_cap` resolves the cap. The attempt site's old inline goto-cap clamp is now its row.

**`PCREC_DFA_BUILD_TRACE`.**
- It is env-gated, on the KIT_PROOF_TRACE precedent: one `DFABUILD site= interned= charged= minimized=
  memo=hit|overflowed|built` line on stderr per build.
- Checked by hand: `a(b|c)+d` prints three lines (search, reverse, attempt).

**The by-name AXIS D lookup.**
- `DFA_CAND_NAMED` / `dfa_cand_named` (src/gen/emit_dfa.c) look a candidate up by name and fail loudly if it is
  absent.
- It replaces form W's positional `&dfa_seeds[1]`, which a prepended `primed` row (U2c) would have silently re-aimed.

**CLAUDE.md:** src/ir gains a stage A row, and src/opt's dfamemo entry names the site table and the trace.

## GATES

| gate | result |
|---|---|
| `make -j16` | GREEN, no warnings |
| `make strict` | GREEN locally, and as box job 202 (22 s) |
| `scripts/m6read_check_sab_anchors.py` | GREEN: 1464 sabotages, 1526 anchors resolve; 81 runner plants apply |
| `check_claudemd_size.sh --all` | GREEN, 473 files within limits |
| staged checks (commit hook) | 52 passed, 0 failed, on each commit |
| emit_sweep vs f979cbfbd, default + `--no-captures` | QUEUED, jobs 200/201 (pending at handoff); the manager reads the verdict |
| make test / mech rows / make test-axes | QUEUED, jobs 204/203/300 (pending at handoff); cloud runs below |
| form-W spot check | `\B$` on `a\n` gives `match 2 2` (the S883 witness answer) with the by-name lookup |

The brief's lever gate is owed to U2c, because there is no `product` row at stage A. That gate is
run_lookaround_diff.sh with LOOK_FLAGS and `PCREC=build/pcrec-harness`, plus the utf8 witness `(?<=éé)x`.

## DUMP DELTAS

None at stage A. Both declared deltas belong to later pieces: the `--list-axes` product row and `seed 1 primed`
with its renumbering are U2c's. The sweep's dumps stream is expected identical, and jobs 200/201 test it.

## CPU AND COUNT WITNESSES

None at stage A. Nothing builds a checker machine, so there is no state count or CPU to report. The instrument is
built for U2b onward: `PCREC_DFA_BUILD_TRACE=1` gives interned/charged/minimized per build site, and the memo
outcome. U2b's witnesses are the §3.11 families' product state counts against their caps, read from that line.

## CHECKS AND PLANTS

**New:** S3728 (`formw-seed-by-name-wrong`, src/gen/emit_dfa.c).
- It aims the by-name lookup at `seeded`. It is detected by the endmark suite.
- REACH is `\B$` taking `form=one-seed` (S883's reach).
- It is queued in job 203. A `REACH_ONLY=1` run was not made separately: the matrix job runs reach first.

**Re-anchored**, each with its intent re-verified and a re-anchor comment:
- S746: the `pcrec_look_erased(row, b->lower)` call
- S890: the forward build's `&pcrec_nfa_lower_erase`
- S189: now the match-here ROW's prune column in dfamemo.c, where the argument used to be
- S889: forces the revend site's row mandatory through a copy

No plant guards the loud N_CHK arms: no input reaches them at stage A, so a REACH proof is impossible. U2b turns
each one into a real arm and owes its plant.

**Not built by make, and still calling the old signatures** (they will fail to compile if rebuilt; unchanged here):
- studies/lim2_census, studies/n1budget, studies/lim2_m1, studies/lim2_m2
- docs/design/endmark/b3cost_probe.c

`tests/codegen/run_cpset_structure.sh`'s grep for `pcrec_build_nfa(&cx, root,` still matches.

**Proposed for the manager (no numbers taken):**
- a K entry: the studies/*.c callers rot silently on internal signature changes, because nothing builds them
- a plan note: S3728's pattern (a plant on a by-name lookup) generalizes to every AXIS table read by position;
  `grep -n 'dfa_seeds\[' src` finds none left

## CLOUD RUNS

All three were dispatched on 4139958f9 (the full code commit; the report commit adds docs only) with
`--ref 4139958f9a263f105c0050abc1a0033fa924e91a`, owner gfu2.
- `cloud/gfu2/test/gfu2-a-test`
- `cloud/gfu2/mech/gfu2-a-mech`
- `cloud/gfu2/axes/gfu2-a-axes`

Proof: `git ls-remote origin 'refs/heads/cloud/*/*/gfu2*'` lists all three at 4139958f9a26. The brief's
ls-remote pattern named `cloud/main/...`. These runs are owner gfu2, so the verdicts reach gfu2 as CLOUD-DONE
through queuewatch. Re-dispatch with `--owner main` if main wants them. RUNS.md says axes goes after a green test;
the brief named all three, and that instruction was followed.
