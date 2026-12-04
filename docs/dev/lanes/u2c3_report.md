# u2c3 report: [CHECKERS] U2c-3, the engine half (dark)

Lane u2c3 (opus), worktree worktrees/u2c3, branch lane/u2c3, cut from lane/u2c2 at 0acf42a46.
Scope as RULED by R-1 (u2c3_rulings.md): the engine half, dark and checked below the emitter.
Default builds are byte-identical by construction: no row admits the product, so every new path runs
only under product_check's test-local row. No abi bump. Commits: WIP 1 c25e89f1b, WIP 2 89887b9aa,
WIP 3 1363d6385, WIP 4 968faa32e, WIP 5 9036c88e8, plus this report.

## Premise test

The brief assumed the `product` lever row and its `run_lookaround_diff.sh` gate could land in this
unit. They cannot: that gate is red by construction until three things exist. The first is the RESOLVE
twin (U2d). The second is the 3.10/3.2 readers (U2e): the emitter's seed sites and the dead-start,
`rev-end` and `cc_unmarked` readers. The third is the UTF-8 checker gate: a checker build refuses a
start-gated encoding. I proposed split (A): the engine half here, the lever with U2d+U2e. R-1 ruled (A).

The brief's premise wording needs two corrections:
- `exact_lo` already calls `pcrec_nfa_lower_product`. It is not ERASE.
- No look row hosts `LOOK_DFA_CHECKER` today. Only product_check's test-local row does.

## Priming and emission

**The priming table** (checkers.md 3.6) is `pcrec_prime_walk` in src/ir/dfa.c, stored as `PcrecPrime` on
`Nfa.prime`.
- It is one DFA over the UNPROJECTED tuples of the consumed-side checkers' states, built once per `Nfa`
  and per direction.
- It is interned in a charged `IdTab`. Row 0 is the start tuple.
- `tr` is rows x the joined checker byte classes. `before` is the largest checker reach, or -1 if any
  reach is unbounded.

**Its own build-site row.** The rows are `priming-forward` and `priming-reverse` (src/opt/dfamemo.c,
`prime_build`).
- `cap` is PCREC_MAX_DFA_STATES_TABLE. `cells` is PCREC_MAX_TABLE_ENTRIES, counted as rows x classes.
- Both are read through `pcrec_limit_value` and combined as `pcrec_build_dfa` combines them.
- An overflow is a mandatory decline through `dfa_decline`. The trace writes
  `site=priming-*<TAB>refused`.
- This closes LATER-ROWS-FIT (iii).

**The start-index column** (3.10) is `Dfa.seedcol[row x natoms + atom]`, with `nprime` rows.
- Row 0 equals `s1u`. Every other row is the start closure of that row's tuple.
- Its one reader is `pcrec_dfa_seed_of(cx, d, row, atom)`. An out-of-range row is an internal error.
- Minimization remaps the column (src/opt/minimize.c).
- scanedge remaps it too and counts rows >= 1 as roots (src/opt/scanedge.c). No path reaches the
  scanedge remap yet: scanedge runs only at emission, and no product machine is emitted. A plant there
  was UNDETECTED by product_check, so no sabotage row was filed for it. Its witness arrives with the
  emitter unit.

**Emission: none** (R-1). The `primed` axis row, emitter `adist` recording and the `--list-axes` delta
moved with the lever.

**Checked against libpcre2** (tests/core/product_check.c):
- Reverse lines now start through the reverse machine's column at the priming row of the bytes after
  the end. The old "not reached (reverse priming)" NOTEs are gone: 49 -> 41.
- New `@from` machines run search, match-here and retry from EVERY nonzero start position, started at
  `pcrec_dfa_seed_of(primed row, previous byte's atom)`, against libpcre2 with that startoffset.
- Result: 528 PASS / 41 NOTE / 0 FAIL / 0 inconclusive. Re-pinned in tests/core/run_core_tests.sh
  (was 311/49).

## Machine facts

`Dfa.facts` holds three facts, each read through its own accessor:

| fact | true when | accessor |
|---|---|---|
| `primed` | a consumed-side checker exists | `pcrec_dfa_primed` |
| `resolves` | an upcoming checker exists | `pcrec_dfa_resolves` |
| `dist_accepts` | some state has a nonzero `adist` | `pcrec_dfa_dist_accepts` |

- The build sets them and resets them at entry. Minimization keeps them, since it merges only equal
  accept outputs.
- No reader yet: the 3.10 readers are U2e's.
- product_check's per-case `facts` line checks:
  - each fact against the checker list and an accessor scan of the accept column;
  - `Nfa.prime` and `seedcol` present exactly when a consumed checker exists;
  - `seed_of(row 0) == s1u`.

## Lever row

**Moved to the U2d/U2e unit (R-1).** The reason: its gate is red by construction until the RESOLVE twin
(U2d), the 3.10/3.2 readers (U2e) and the UTF-8 checker gate exist. A lever landed before them could
only be measured against a gate it must fail.

These moved with it, and that unit's gate stands unchanged:
- the `product` row and ADMISSION-COPY;
- the `primed` AXIS row;
- emitter `adist` recording;
- the `--list-axes` delta;
- `run_lookaround_diff.sh`.

The re-split is recorded in docs/design/checkers.md, in the paragraph above the carried-rows table.

## Projection

This closes GCHK-DENSE (checkers.md 3.2 item 4).

**Storage.** A `gchk` is now SPARSE: the sorted (slot, state) pairs of its non-start components, with
id 0 = the start tuple. Each checker records its body's byte reach `w_c` (`PcrecChkMachine.reach`, the
width walk's max; -1 = unbounded).

**The walk table.** `prod_reach` builds it once per product build.
- For each bounded consumed checker, a 0/1-weighted backward walk runs from its `N_CHK` to depth `w_c`.
- It is stored as CSR per NFA state, and its cells are charged.

**The projection.** `gchk_project` resets a component to its start when no entry of the state, in any
view, lies within that checker's reach. A step builds the UNPROJECTED tuple into a PENDING buffer
(`GCHK_PENDING`). The target's closure reads it, and only the projected tuple is interned.

**Correctness.** product_check is unchanged at 0 FAIL. Minimized counts are equal on every row.
Unminimized counts drop on 10 rows.

**MEASURED: the projection helps the shape it was designed for and costs on others.**
Whole-compile charge, this lane vs the dense base 0acf42a46:

| shape | base | this lane | note |
|---|---|---|---|
| `x{8}(?<=[^a]{8})a\|y{8}(?<=[^b]{8})b\|z{8}(?<=[^c]{8})c` | 45,621 | 2,510 | 18x less; interned 3,756 -> 26 |
| `(?:ab(?<=ab)){512}` | 533,507 | 796,675 | +49% |
| `(?:[ab](?<=a[ab]{3})){30}` | 10,083 | 18,178 | |
| `(?:x(?<=ax{1,4})\|y(?<=by{1,4})){10}` | 689 | 1,091 | interned 11 -> 31 |

Smaller rises: `(?:a(?<=ab\|ba)b){20}`, `(?<=(?s).{200})x` and `(?<=ab)a(?<=bc)b`.

There are two causes, both properties of the design rather than code defects:
1. Identical checker copies step in lockstep, so the dense form shared 3 tuples. Resetting each copy by
   its own position makes every tuple distinct.
2. A reset component resumes from the start, so its value depends on when it was reset. The projection
   is exact but not monotone.

This is filed as carried row PROJECTION-NONMONOTONE (checkers.md), with candidate general forms and a
trigger. It is a finding for the design round, NOT a K bug: the answers are exact.

**Bounds** (`PCREC_DFA_BUILD_TRACE`, scratch driver):
- **`(?:ab(?<=ab)){K}`** at K = 64/128/256/512 charges 13,571 / 51,715 / 201,731 / 796,675. That is x3.9
  per doubling: the K^2 state-list term, which the checker-free `(?:ab){K}` also pays (264,192 at 512).
  The walk table is 512 cells and the priming table 3 rows, so both are linear.
- **Priming walk, k = 3 family `(?<=[^a]{n})a|(?<=[^b]{n})b|(?<=[^c]{n})c|d`:**
  - 95 / 621 / 4,505 rows at n = 4/8/16. This is (n+1)^3, the table's own size.
  - 0.012 s at n = 16, and 31,280 rows in 0.08 s / 24 MB at n = 31.
  - n = 32 refuses AT the priming row's `cap`.
- **A 73-class table** (two `[^x]{n}` lookbehinds and a 36-pair alternation) binds at `cells` first,
  2,000,000 / 73 = 27,397 rows. n = 26 builds 25,740 rows; n = 27 refuses at the priming row.
- **product_check pins all five as CK_COUNT rows.** The two refusal rows read the REFUSING SITE from the
  build trace. Without that, the search build's own cap gives the same message, and S3843 went
  undetected until I added it.

## Carried rows

**DONE:**
- **LATER-ROWS-FIT (iii):** the priming row.
- **GCHK-DENSE:** sparse storage plus the projection.

**MOVED (R-1):**
- **ADMISSION-COPY.**

**NEW:**
- **PROJECTION-NONMONOTONE:** measured above, PLAN, with a trigger.

**Not fired:**
- **PAYLOADS-COLUMN:** no build-kind column was added.
- **NESTED-LOOP-GROWTH:** unchanged. Its content-keyed checker list is also cause (1)'s cure.
- **The rest:** the other carried rows are untouched.

src/core/frame.c and the decline table rows are untouched. The priming walk declines through the
existing `DK_STATES` row.

## Gates

| gate | result |
|---|---|
| `make strict` | clean |
| product_check | rc 0, 528 PASS / 41 NOTE / 0 FAIL / 0 inconclusive; pins re-set |
| `python3 scripts/m6read_check_sab_anchors.py` | all runner plants apply |
| sabotage row fields (`VALIDATE_ONLY=1`) | all 6 valid |
| compile cost, `instructions:u` (perf stat -r 5) vs base | worst +0.027%: `(a\|b)*a(a\|b){12}` 492.00M -> 492.14M |
| emitted-output spot check, 8 patterns including lookaround ones, `--features all` | byte-identical to base |
| `make test` | OWED: queue job u2c3-test |
| full emit sweep identity vs base (`--ref-bin` = the base build) | OWED: queue job u2c3-sweep |
| mech rows | OWED: queue job u2c3-mech |

The compile-cost patterns other than the worst row:
- `(?:a|b|c){1,50}x`
- `((a+)+)+b`
- `(?:(?:a{2,5}){2,5}){2,5}c`
- `[a-z]{3,20}@...`
- the context rows

The sweep's reference binary is the base tree built at /var/tmp/pcrec-pcrec/scratch/u2c3/base.

## Sabotage

Six rows, S3839-S3844, all witnessed by product_check. Each was planted by hand and goes red; FAIL is
the count of red product_check lines.

| row | plant | FAIL |
|---|---|---|
| S3839 priming_row_zero | every column row built from the start tuple | 75 (reverse, `@from`) |
| S3840 dist_accepts_unrecorded | `dist_accepts` never set | 41 (the `facts` lines) |
| S3841 projection_resets_all | the projection ignores the walk table | 69 |
| S3842 reach_walk_short | the walk stops at depth w - 1 | 56 |
| S3843 priming_cells_ignored | the priming walk drops its `cells` bound | 1 (the n = 27 refusal row) |
| S3844 minimize_seedcol_unmapped | minimization leaves the column unmapped | 13 (`@from`, reverse) |

- Each row's REACH_POP greps were checked to hit product_check.c.
- The scanedge seedcol remap went UNDETECTED (unreachable; see Priming and emission), so it has no row.
- Ids S3845-S3853 are unused.
- No K bug was found, so none was filed.

## STATE AT HANDOFF

Branch lane/u2c3 is committed through this report. Rulings read through R-1 (the last entry), before
each commit and before this report. Never merged; worktrees/u2c2 untouched.

OWED queue jobs, keys as `scripts/boxqueue state` reads them:
- **u2c3-test:** `make test` via perfrun.
- **u2c3-mech:** S3839 S3840 S3841 S3842 S3843 S3844; ready after u2c3-test.
- **u2c3-sweep:** emit_sweep.py vs the base binary, expecting 0 movers; ready after u2c3-test.

Every stage runs under `nice -n 19`. Earlier batch keys `20x-u2c3-b202612032241261189561.*` were
cancelled by me (wrong names).

Scratch, none of it committed:
- the base build, used as the sweep's `--ref-bin`, at /var/tmp/pcrec-pcrec/scratch/u2c3/base
- the family drivers and the job scripts, also under /var/tmp/pcrec-pcrec/scratch/u2c3

Not done:
- The full sweep and `make test` verdicts: queued, not yet read.
- No growth-family run used `scripts/watchdog`. Each probe was a single sub-second compile under
  `timeout 120`.
- `(?<=[^a]{n})...` at n = 32 refuses in under 0.01 s.
