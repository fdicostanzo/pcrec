# Lane fixcap3 report: review r230 applied to the fixcap stage-1 design (rev 3)

Lane fixcap3, 2026-12-12, opus. Branch lane/fixcap3 cut from lane/fixcap2 at ee01dd3a5. Design and measure only: no
edit under `src/`, `cli/`, `lib/`, `memfn/src/`; nothing timed. Deliverable: `docs/design/dfa_engine/fixcap_design.md`
rev 3. Instruments changed: `docs/design/dfa_engine/dfa_captures/fixcap_regimes.py` (rev 3: relative calls `(?+N)`
no longer read as `+`, lazy count, per-cell populations) and `fixcap_summary.txt` (its regime block re-run). Review:
`docs/dev/reviews/2026-12-12-r230-fixcap2.md` with its "Manager rulings" section (session 156).

Runs (all short, read by me): `build/pcrec` built in the worktree, unlocked, `nice make -j2` (rc 0); box-queue job
`100-main-fixcap3-census` (GREEN, ~1 min: the census re-run, byte-identical to fixcap2's `census.tsv` by `cmp`,
then the 310 `EMPTY_MANIFEST` entries compiled at `--features all`); a handful of single compiles inline (the
`{0}`-call fixture, `\K` and WHY witnesses). Scratch: `$PCREC_TMPDIR/scratch/fixcap3/`.

## Disposition table

One row per r230 finding and per PARTIAL binding row. Section numbers are rev 3's.

| item | ruled | applied where |
|---|---|---|
| F1 | FIX-NOW | 2.1: the delivered row keys on the `deliver_to[]` slots (`A_CALL.u.call.deliver_to`, the composer's fresh caller slots, `rxt_compose.c`'s allocation `slot = cx->ncap + 1`) of each REACHED delivering call; the callee's `deliver_from` groups are `dead` (UNSET to the caller); a number with no `A_CAP` occurrence is `dead` only when no reached `deliver_to` names it. Worked example: selfcall g1..g3 `dead`, g4, g5 (rows `piece.kept` 4, `piece.other` 5, read off the emitted named-group table at this tree) `tracked (read: delivered)`. 2.1a: a delivered destination is never resolved. Section 5: the VM consumer writes ONLY `fixed` groups at success, never over the retention copy. 4.5: the U3 listing witness states exactly which g are tracked; sabotage row (10) |
| F2 | FIX-NOW | 2.1/2.3: D (the delivered destinations) is collected IN THE SAME PRUNING WALK as `pcrec_has_live_capture`, so the derived bit equals today's predicate BY CONSTRUCTION (argued in 2.3); the `deliver_n == 0` shape is composer-refused (both fixtures exit 1) and kept as an internal-error GUARD; rev 2's "only shape" sentence struck in both halves; THE `{0}`-CALL CLASS named; 4.5: U3 adds `tests/rxtsource/fixtures/deliver_zerocall.rxtin` (targets `zerocall` = `x(?:(?&s=piece)){0}y`, `zerocallplain`), asserting `"dfa"`, NCAPS 6, rows `s.kept` 4 / `s.other` 5, g1..g5 `dead`, bit clear; measured at this tree: `"dfa"`, NCAPS 6, those rows (zerocallplain `"dfa"` NCAPS 2); `regen_pins.py`; the U3 confirmation census also covers every `deliver_*.rxtin` target |
| F3 | FIX-NOW, choice asked of the bench (I-187) | Section 6 GRAIN AND SIZING: the misreading stated (the bench's cell is ONE pattern, read from `reduce_set_cell`); BOTH candidates in a table, (a) per-pattern cells at x1.044 with the bench's stratum/multiplicity treatment, (b) multi-pattern cells with an A/A-census floor at that grain plus per-pattern guards for the named risk classes; choice OPEN, "awaiting pcrec-bench I-187"; the frozen rule is written grain-independent with F = the chosen floor; section 10 item 1 rewritten |
| F4 | FIX-NOW | Section 6 NAMED RISK CLASSES: (i) group-free lookaround (R1, 20 corpus-byte at fixcap2's census), (ii) short fixed-width (R4: lo == hi <= 16 bytes from the E3 `width` fact at the frozen tree; text approximation 85 / 3 / 18 at this tree), (iii) the 32 prefilter-`none`; each its own judged cell or stratum under either grain; row 1 reads the bench's definition (named risk classes); row 4's pooled cell DELETED, uniform sub-floor losses ACCEPTED under D186 and reported |
| F5 | FIX-NOW | 4.5 arm table: the today arm's 9 `EMPTY_MANIFEST` rows are read by a NEW gate line in `run_dfa_stamps.sh` (`--features all`, UNSET loop and no `per-group` line, count pinned at 9 from the `RX_NCAPS` stamp), not by check (3), which only reads the 4 `DEADGROUP_PATTERNS`; sabotage row (12) for the never-match clause; 13 vs 9: 9 by compile (job `100-main-fixcap3-census`: 310 compile, all `"dfa"`/`"empty"`, 9 with NCAPS > 1, listed in 4.5); section 1 corrected |
| F6 | FIX-NOW | 4.5: sabotage row (11), start-reset reason dropped, reach `a\K(b)` / `(a)b\K` at `--features all` (measured at this tree: `"vm"`, WHY "capture group at pattern offset 3" / "0"; `--no-captures`: "\K at pattern offset 1" / "4"), asserting the WHY stamp and the listing; rev 2's "would reach nothing" sentence struck (true only at std1) |
| F7 | FIX-NOW | 4.5: every gate-arm row is exactly one of {ASSERTED, REFUSED, UNREAD}, summing to the arm's count; ASSERTED floored (236 at r230's measurement, re-measured at U3); REFUSED ceiling-pinned exactly (210); UNREAD pinned by name (13); rev 2's wrong-direction floors named |
| F8 | FIX-NOW | 4.1: the capture-plus-other-reason WHY class named with its three move shapes and witnesses (`x(a)(?!.*z)`, `(a)b(?R)?`, both measured at this tree via the `--no-captures` WHY); population 914 at this tree (command in 4.1 and section 11), next-WHY distribution quoted; the exact mover count is U3's C-fact census (the model reads 26; `FIXCAP_SELECT=capvm` stops on the first `call` node); section 7: the 40 is the captures-only share; U3 and U4 rows of section 9 carry the count and the by-name re-pin |
| F9 | FIX-NOW, sizing asked of the bench (I-187 Q2) | Section 6 WINDOW COUNT: OPEN; the `--budget` misread stated (per trial, up to 100 s per arm per cell, about 4.4 h for 40 cells); sized from one dry `quick` of one cell, frozen with the rule |
| F10 | FIX-NOW | Section 6 row 3 = the harness's `inconclusive-spread` record status or disagreeing passes; after the re-run, DIRECTION-AWARE: SLOWER only if NEW's median > F x OLD's lower quartile in both passes (a bimodal OLD arm cannot fail a faster NEW) |
| F11 | FIX-NOW | Section 6 CONTROLS AND TIER: pinned-tier records (or a stated cross-tier borrowing with per-(regime, source, encoding) A/A in the judged slot order); opposite pass order; utf8 A/A cells per regime; a near-floor positive control (x1.06-1.10) beside the gross one; `inconclusive-load` voids its cell; THE CELL LIST counts every timed cell (judged, advisory, risk class, A/A, controls, decomposition arm) |
| F12 | DOC | 4.5 gate arm: 12 declined / 13 unread (the committed file's numbers) |
| F13 | DOC | Section 6: the window PRECEDENCE (void re-run, row 3 re-runs, narrowed re-time); the four empty-by-population cells named (R3 bench x2, R6 bench, R6 utf8); `fixcap_regimes.py` rev 3 excludes `(?+N)` and prints per-cell populations: R3 = 105 (101 / 0 / 4), still an upper bound, 16 lazy (rev 2: 112); LANDING reads row 1 |
| A1 (PARTIAL) | -> HOLDS | via F1, F2 |
| E7 (PARTIAL) | -> HOLDS | via F6 (start-reset sabotage row (11)) |
| S2 (PARTIAL) | -> HOLDS | via F5 (the today arm has a reader that compiles it) |
| S3 (PARTIAL) | -> HOLDS | via F7, F12, and the std1 count (210 of 446) printed by U4's gate as ruled |
| S11 (PARTIAL) | -> HOLDS | via F2 (equality by construction) |
| M1 (PARTIAL) | -> HOLDS as ruled | the grain is restated correctly from the producer; the CHOICE is open by the manager's ruling, awaiting I-187 |
| M2 (PARTIAL) | -> HOLDS | via F4, F10, F11 (row 1 bench definition, row 3 status + direction-aware, row 4 deleted with D186 acceptance) |
| M4 (PARTIAL) | -> HOLDS | via F11 (utf8 A/A cells exist; row 5 judged against them) |
| M5 (PARTIAL) | -> HOLDS as ruled | the budget misread corrected; the window count open by the ruling, sized from Q2's dry run |

## Design summary

Rev 3 changes no admission and no number of the fact. (1) The delivered row is a set D of caller slots, collected
by the one pruning walk that already decides liveness; this makes the derived `PF_KIND_LIVE_CAPTURE` identical to
today's predicate by construction and fixes which group numbers a delivering composition marks (the `deliver_to`
slots the caller reads, not the callee's `deliver_from` copies), which section 5's future VM consumer depends on.
(2) The checks: the today arm gets a gate that can compile it, the gate arm accounts every row in one of three
states bounded in the K35 direction, start-reset and the never-match clause get sabotage rows that reach, and the
capture-plus-other-reason WHY movers are a named class counted at U3. (3) Section 6 now reads the bench's grain
from its producer, carries both candidate grains with the choice and the window count OPEN for I-187, names the
risk classes as judged cells, and fixes rows 1, 3, 4 and the controls independently of the grain.

The instruments carry no delivered row (the corpus and census compose nothing; the model's AST has no delivering
call), so F1/F2 are text plus U3 witnesses; no instrument change was needed for them.

## Population

Unchanged: 456 of 820 captures-only patterns admitted (`fixcap_census_out.tsv`, not regenerated; the census input
re-ran byte-identical: `cmp $PCREC_TMPDIR/scratch/fixcap3/census.tsv $PCREC_TMPDIR/scratch/fixcap2/census.tsv`).
F2's change moves only composed patterns with a delivering call under `{0}`, of which the corpus and census have
none; the admitted population moves by 0 (the stop rule's 5 % is not approached). New counts at this tree:

- capture-plus-other-reason WHY class: 914 (`awk -F'\t' 'NR>1 && $6=="vm" && $7 ~ /^capture group/ && $9=="vm"'
  census.tsv | wc -l`; 1,734 rows carry the capture WHY, 820 of them captures-only);
- `EMPTY_MANIFEST` capture-bearing rows: 9 of 310 (job `100-main-fixcap3-census`, `emptyncaps.tsv`);
- regimes per (corpus byte / bench byte / utf8): R1 389/10/26, R2 420/10/26, R3 101/0/4 (upper bound, 16 lazy), R4
  420/10/26, R5 389/10/26, R6 31/0/0 (`SPIKE_DIR=studies/dfacap_spike python3 -I fixcap_regimes.py
  fixcap_census_out.tsv census.tsv`).

## Build units

Unchanged in shape (section 9). U3 gains sabotage rows (10), (11), the `deliver_zerocall.rxtin` fixture with
`regen_pins.py`, and the C-fact count of the capture-plus-other-reason WHY movers. U4 gains sabotage row (12), the
today-arm gate line in `run_dfa_stamps.sh`, the gate arm's three-state accounting, and the by-name re-pin of the
F8 movers. Per the manager's split, U1-U3 are ready for the manager's diff-check and the owner's build go; U4's
merge waits on section 6's freeze after I-187.

## Timing check

Not frozen, by ruling. Grain-independent parts written: named risk classes, empty-by-population cells, the cell
list's completeness rule, tier/pass-order/A/A/positive controls, record statuses, rows 0-6 with F as the chosen
floor, window precedence, LANDING with row 1. Awaiting pcrec-bench I-187: Q1 the grain (a or b, and so F), Q2 the
sizing and so the window count. As of this report the bench outbox has no I-187 answer
(`grep -n I-187 /home/pcrec/projects/pcrec-bench/docs/dev/outbox_to_pcrec.md`: no hit) and the rulings file is
empty.

## Questions for the manager

1. `13` vs `9`: no extraction I found reproduces r228's / rev 2's 13 capture-bearing `EMPTY_MANIFEST` rows; rev 3
   pins 9 by compile. If the 13 came from a different population (an earlier tree's manifest), say so and I am
   wrong about which list U4 should pin. Reply either way.
2. The near-floor positive control's mechanism ("OLD plus a fixed per-call extra work") is a proposal; the bench
   dev may prefer a different known-small-loss program. It could ride I-187 as a Q3 if you want the bench's
   choice before the freeze. Reply either way.

## STATE AT HANDOFF

COMPLETE. Rev 3 and the instrument changes committed on lane/fixcap3; this report committed with its history-index
line. Rulings file `docs/dev/lanes/fixcap3_rulings.md`: EMPTY at every read (last R-n applied: none). Owed: none
(the one box-queue job, `100-main-fixcap3-census`, is GREEN and read). Section 6's grain, floor and window count
stay OPEN awaiting pcrec-bench I-187, by the manager's ruling.
OWED: none
