# u2d report: [CHECKERS] U2d, the reverse pass and the RESOLVE twin (dark)

Lane u2d (opus), worktree worktrees/u2d, branch lane/u2d, cut from lane/u2c3 at ba41cd4b9.

This unit is dark. No row admits the product, so every new path runs only under product_check's
test-local row. Default emitted bytes are unchanged, there is no abi bump and no emitter change.

Commits:
- WIP 1 26414df9a: the mechanism.
- WIP 2 71cf2c81d: reverse count rows.
- WIP 3 4073efc01: the admission row.
- WIP 4 67bef7d2b: pins and sabotage.
- WIP 5 1adfc9818: docs.
- This report.

src/core/frame.c and the decline table rows are untouched. The RESOLVE build declines through the
existing state-cap row (`dfa_decline`), not through a custom exit.

## Premise test

`git grep -n -i resolve -- src/ir/dfa.c` at ba41cd4b9 finds only obligation resolution
(`chk_resolve`, `resolve_into`, `pay_resolve`). There is no phase, and product_check checked reverse
machines from `search_from` = 0 only. So the premise holds: nothing scanned below a nonzero
`search_from`.

## Reverse build and phase

`DState` gains two fields, read through `pcrec_dfa_phase` and `pcrec_dfa_twin` (src/core/internal.h):
- `phase`: ADMIT = 0, or RESOLVE.
- `twin`: 1 + the twin's index. 0 means no switch: STOP, a RESOLVE state, or a machine without a
  phase.

The phase is part of the state key: `dhash` mixes it and `intern` compares it.

A machine has a RESOLVE phase exactly when the build kind's existing `edge` column says so (a reverse
machine with an UPCOMING checker). No new column was added.

When the worklist reaches an ADMIT state, `twin_of` (dfa.c) builds its twin:
- each view is filtered to its `N_ACCEPT` entries, i.e. the TENTATIVE accepts;
- the EDGE ACCEPT is read on them;
- the tuple is projected;
- the result is interned with phase RESOLVE;
- if no entries are left, the twin is the dead state (STOP).

RESOLVE states are expanded under a second `Mach` whose admission is NO_NEW.

## Minimization input

This follows the 3.2 item 5 contract, with no primitive change.
- minimize.c refines the initial partition by the RESOLVE members, reusing the `members` array.
- The switch is label `ncls + 2` of the labelled partial transition that `pcrec_refine_coarsest`
  already takes. It is present only on states that have a twin.
- The rebuild copies `phase` and remaps `twin`.
- scanedge counts the twin as an in-edge and a seed target, and remaps it.

## Accept-admission field

Part 8's row FIRED. The field is `Mach.adm` over `acc_admit[]` (ADMIT / ZERO_AFTER = the row's NONE /
NO_NEW), and the `N_ACCEPT` arm (`clo_accept`) reads it.

NO_NEW has two users:
- the RESOLVE phase;
- every product build's notempty root. The consumed-only fallback row moved from ZERO_AFTER to
  NO_NEW. This is answer-identical, because no tentative accept exists there (S3873).

NONE is kept only on the checker-free notempty root, which produces the shipped bytes.

The carried rule: an `N_ACCEPT` thread whose payload has `dist > 0` is a tentative carried from
above, and it reads the ADMIT row under any admission. NO_NEW therefore refuses only NEW accepts.
This uses the payload's existing definition; there is no second rule.

## Machine facts

- `resolves`, from U2c-3, is unchanged.
- The `facts` line now also checks three invariants:
  - RESOLVE states and switches appear only on a reverse machine with an upcoming checker;
  - every twin is a RESOLVE state;
  - a RESOLVE state has no switch.
- The build trace adds `resolve=` and `minimized_resolve=` fields on machines that have RESOLVE
  states.

## Checks against libpcre2

product_check has two new lines per case:
- `reverse@from`: ADMIT down to `search_from`, the switch, then RESOLVE down to
  max(0, from - before). It covers every end and every nonzero from.
- `find-all`: search, `reverse@from` and the notempty retry, checked against pcre2demo's iteration.

It also has four new cases and three reverse COUNT rows. `product_check counts` runs the count rows
alone.

Result: **675 PASS, 51 NOTE, 0 FAIL, 0 inconclusive**, re-pinned in run_core_tests.sh. Core suite:
13/13.

All the witnesses pass:
- `(?<=ab)c+`/abcc/2
- `(?<=ab?)b*`/ab/2 -> (2,2)
- `(?<!ab)b+`/bb/1 -> (1,2)
- `(?<=ba)d|ba[cd]`/bad/1 -> (2,3)
- `(?<=ba)c|ba[cd]`/bac/1 -> (2,3)
- `(?=ab)|a` find-all on ab

Other gates:

| gate | result |
|---|---|
| `make strict` | clean |
| m6read_check_sab_anchors | all runner plants apply |
| compile cost (`instructions:u`, median of 5) | 19 heavy and nested-loop rows plus 3 lookbehind rows vs ba41cd4b9: worst +0.178%, `(a\|b)*a(a\|b){11}` |
| byte identity, spot check | 24 compiles (12 patterns incl. lookarounds, byte + utf8, `--features all`): .c, .h, stderr and `--emit-facts` identical to base |
| full emit sweep | OWED: queue job u2d-sweep. The box was held by u2c3-test. |

## Bounds and CPU witnesses

Counts for `(?<=ab{n})b*`, read from the build trace:

| n | interned (ADMIT + RESOLVE) | RESOLVE | charged |
|---|---|---|---|
| 16 | 172 | 154 | 4,529 |
| 32 | 596 | 562 | 16,737 |
| 64 | 2,212 | 2,146 | 103,105 |
| 128 | 8,516 | 8,386 | 757,121 |

- Minimized counts equal the interned counts.
- These are the model's counts (67 + 2,147, 2,214) less one dead state per phase.
- States grow quadratically (x3.5 to x3.85 per doubling). The charge grows with the entries' n^3 term.
- CPU time: 0.0 / 0.01 / 0.05 s at n = 32 / 64 / 128.
- `twin_of` is linear in each ADMIT state's entries.

The reverse cap binds between n = 250 and n = 251:
- n = 250 builds 31,879 states in 0.29 s CPU and 35 MB.
- n = 251 refuses.
- n = 260 declines in 0.27 s CPU and 30 MB, at `site=reverse`.

Pins:
- n = 64 is pinned exactly and two-sided: interned 2,212, RESOLVE 2,146, minimized 2,212, plus a
  charge window.
- n = 250 is pinned exactly. It replaces the 240 twin because it is the binding point.
- n = 260's refusal is pinned.

The growth-family compile at n = 260 ran under `scripts/watchdog -s 120 -m 4g -S u2d` with rc 0.

## Sabotage

S3864-S3873: ten rows, witnessed by product_check. Each was drilled by hand on this tree and goes red;
all are `VALIDATE_ONLY` OK.

| row | plant | red on |
|---|---|---|
| S3864 | the switch dropped from the partition | `(?<=ba)d\|ba[cd]` reverse@from |
| S3865 | the same, with the highest-member representative | `(?<=ba)c\|ba[cd]` reverse@from |
| S3866 | the twin keeps every entry (rev 1) | the n = 64 and n = 250 count pins |
| S3867 | the twin keeps every entry, and RESOLVE admits | `(?<=ab?)b*`, `(?<!ab)b+`, counts |
| S3868 | a carried tentative refused under NO_NEW | `(?<=ab)c+`, `(?<!foo)bar` |
| S3869 | no twin anywhere (all STOP) | `(?<=ab)c+`, `(?<!foo)bar` |
| S3870 | the phase dropped from the key (hash and compare) | the counts and the `facts` line |
| S3871 | the phase dropped from the initial partition | the minimized count pins |
| S3872 | the switch not remapped by minimization | 4 lines across two cases |
| S3873 | the consumed-only notempty root admits | 19 lines (retry@from, find-all) |

Findings. None of them contradicts the brief.
1. **The twin-drop plant shows on one witness at a time.** The brief asked for one plant red on both
   (2,3) witnesses. Which witness shows the dropped switch depends on the merged block's
   representative: the contract's lowest-member rule reds `ba[cd]`'s d, and the highest-member rule
   reds its c. So there are two rows, S3864 and S3865.
2. **"RESOLVE admits new accepts" is unobservable on its own.** A twin's entries are `N_ACCEPT`
   threads, which walk nowhere, so no new accept can arise. This is 3.9's exactness argument, so
   S3867 pairs the plant with the keep-all twin.
3. **The phase is answer-redundant here.** Dropping it from the key or from the partition merges one
   state (2,212 -> 2,211) and changes no answer. It is kept because the emitted switch column reads
   it. Both findings are recorded in checkers.md.
4. **scanedge's twin root and remap are unplanted.** No product machine reaches scanedge while the
   mechanism is dark.

## STATE AT HANDOFF

- Done:
  - the phase and twin build;
  - joint minimization;
  - the admission row fired;
  - the trace fields;
  - the product_check lines, cases and count rows, with pins re-set;
  - S3864-S3873;
  - docs: checkers.md 3.9 U2d As-built, the 3.11 RESOLVE row measured, Part 8 FIRED, EDGE-EMIT moved
    to U2e (ADMISSION-COPY stays with U2e); src/ir/CLAUDE.md, tests/core/CLAUDE.md and the
    product_check header.
- Owed, queued niced:
  - u2d-test (make test);
  - u2d-mech (S3864-S3873);
  - u2d-sweep (full emit sweep against the base binary at scratch/u2d/base). Both u2d-mech and
    u2d-sweep run after u2d-test.
- Rulings: none received. The rulings file was empty at every checkpoint. Last R-n applied: none.
- Not done, by the brief: the lever row, emitter reads and EDGE-EMIT (U2e).
