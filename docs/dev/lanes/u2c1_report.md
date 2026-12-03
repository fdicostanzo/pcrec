# u2c1 report -- [GRAPH-FORM] U2c-1: the byte-identical general forms U2c lands on (lane/u2c1, off c221eec49), still DARK

## Summary

Four general forms from docs/design/graph_form.md's carried table (r147/r153/r155), all landed, all meant byte-identical (no emitted byte, answer or diagnostic moves): INTERN-FAMILY, BUILD-KIND-ROW, CAND-NAMED-WALKER, BUILD-SITE-CAP. None stopped. Plants S3815-S3822 (8 rows, each drilled by hand on this tree, REACH_ONLY 12/12 probed rows reached). Re-anchored to moved code (same plant, same intent): S1307, S3783, S3797 (by the first u2c1 agent), S3786, S3788, S3801, S3728, S189, S3792. Cost: `instructions:u`, base c221eec49 vs tip, 14 heavy rows, worst +0.49% (`(?:\w+\s){2,3}\w+`), every row within 1% (Cost below). Local: `make -j16`, `make strict` clean; tests/core/run_core_tests.sh 13/13 (product_check 309 passed, 49 notes, pinned); spot identity (37 patterns incl. lookarounds, form W and the raise-only caps, emitted C/H + stderr + `--emit-facts`) 0 differ. Corpus identity sweeps, mech and make test are QUEUED (Gates).

Resume note: the first u2c1 agent died mid-edit (login expiry). Its WIP 7d64629c3 had INTERN-FAMILY in the SoA memo form plus an uncommitted 31-line splice turning the memo into an array of structs. The splice was COHERENT (it built and moved no bytes) but did not fix the cost it was aimed at: `(?:\p{L}?)+` sat at +4.3%. Callgrind showed the cost was in the memo's insert (+198M instructions: the payload argument, its compare and its store on the walk's payload-0 instance), not the layout. I dropped the splice (kept SoA), took the `memcmp` call out of the tuple compare, kept `memo_add` out of line and made `memo_grow` cold. Inlining `memo_add` instead made `(?:\p{L}?)+` 18% FASTER than base but `(?:\w+\s){2}\w+` +2.5% slower (register pressure in the checker-free walk on every step), so the out-of-line form is the one within 1% everywhere. The comment at `memo_add` says so.

## INTERN-FAMILY

DONE (src/ir/dfa.c; commits 7d64629c3 + 096486d07).
- ONE interned-tuple table `IdTab` (`idtab_open`/`idtab_intern`/`idtab_at`/`idtab_len`): id 0 reserved (the empty context / empty payload / start tuple), ids in insertion order (the hash picks only a probe sequence, so no id and no byte depends on it), and every new tuple charged at its one birth site through `subset_charge` with a per-table `hdr`. Its users: `lctx` ((parent, loop), hdr 1), the payload table ((dist, c0, q0, ...), hdr 2, the old `2*nobl + 3` charge exactly) and `gchk` (`ncons` cells, hdr 0, the old `w` charge exactly).
- lctx is NOW CHARGED (3 cells per context; it was not before). The brief's STOP condition: if that moves a byte or a decline, stop. No byte or decline moved on any spot check (37 patterns, the raise-only and K7 cap witnesses included). The full-corpus test is the queued sweeps plus make test (its resource/n1 budget sections hold the decline edges). A mover there is this charge's: the report reader should read the sweep movers first.
- ONE generation memo `Memo` keyed (state, ctx, payload) replaces `PMemo` (walk, payload 0) and `TMemo` (the product's two). A `charged` flag keeps today's behaviour: the product's two charge their growth and the walk's does not. For payload 0 the hash is today's (`k ^ 0`), so the probe sequence is unchanged.
- ONE `resolve_into` holds §3.4's resolution switch (KEEP inserts, DISCHARGE drops, DIE = -1). `pay_resolve` (the byte step and the END view, which were `pay_step`'s and `pay_end`'s two loops) and `pay_add` all go through it.
- `acc_effect` became `acc_admit[]`, rows `{ effect[2][2], zero_after }`. ZERO_AFTER's meaning is the row's `zero_after` column, read by `make_state_t` (`vw.accept`/`adist`), not the reader's `m->adm == ACC_ZERO_AFTER`.
- Plants: S3815 (lctx's IdTab accessor reads the loop cell for the parent: drilled, `(?:(?:a*)*)*b` and `((a*)*|b)*x` refuse on clo_walk's stack-top invariant; harness), S3816 (`resolve_into` keeps a discharged obligation: drilled, product_check 113 failed; core), S3817 (the ZERO_AFTER row's `zero_after` cell false; findall, S1307's detector; the table-cell twin of S1307, which plants the reader).
- Re-anchors (moved code, same plant, not weakened): S1307 (the zero-after reader now reads `acc_admit[m->adm].zero_after`), S3783 (the ADMIT row gained the `zero_after` column; the planted cells are the same four), S3797 (the mid-closure `subset_charge` calls went from four to three, because the payload and `gchk` charge sites became the one IdTab hook, which now also serves lctx: SAB_COUNT 4 to 3, header and desc updated; the plant still turns every mid-closure charge into add-only), S3801 (`pr->pe[p].dist` became `pay_dist(pr, p)`; the first agent missed this one and `m6read_check_sab_anchors.py` caught it).

## BUILD-KIND-ROW

DONE (src/ir/dfa.c; commit cee9d4cc2).
- `build_kinds[]`: `{ name, applies, make, step, notempty, edge, payloads }`, rows checker-free / product-upcoming / product-consumed (the fallback). Selected ONCE at `pcrec_build_dfa`'s entry by `PCREC_FIRST_ROW` (the house first-row walker, register row 19), right after `prod_open`. It replaces the five spellings: `make_state_of[sc.pr != NULL]` (now `.make = bk->make`), `notempty_adm[...]` (now `bk->notempty`), `.edge = reverse && sc.pr && sc.pr->upcoming` (now `reverse && bk->edge`), the `sc.pr ?` pay/prepay allocations (now `bk->payloads`), and the per-transition `if (sc.pr)` (now `bk->step`: `step_plain` / `step_prod`, writing into a `PreSet`). No reader below the entry asks `sc.pr` again (grep: the remaining reads are inside product-only code). `make_state_prod` diagnoses `sc->pr == NULL` (DFA_INVARIANT, an internal-error refusal, not a segfault).
- Plants: S3818 (the checker-free row names `make_state_prod`: drilled, `a+b` refuses with the new invariant's text, proving it is reached and diagnosed; harness), S3819 (the product-upcoming row's `edge` false: drilled, product_check 9 failed; core).
- Re-anchors: S3786 (the `gchk` step moved into `step_prod`: `*gchk = gchk_step(sc->pr, st->gchk, b);`), S3788 (`notempty_adm[true]` became the product-upcoming row's `notempty` cell; same value planted).

## CAND-NAMED-WALKER

DONE (src/gen/emit_dfa.c; commit 009f32c33), in r147's ruled form. `dfa_cand_named` and `DFA_CAND_NAMED` are deleted. Its two readers:
- Form W's seed: `UnanchStart` gains `formw`; the rev-end walk sets `rus.formw = formw` before `dfa_form_derive`, and AXIS D's `seed_applies` declines on it, so `constant` is SELECTED (the same object the by-name lookup chose: identical bytes, checked on `\B$` and nine other form W / word-boundary patterns).
- `dfa_edge_taken` was the second by-name reader (`"scan-edge"`). Its general form is a row column: `DfaEdge.takes` (scan-edge true, table-walk false), so a row prepended to `dfa_edges` cannot re-aim it either. This reader was not named in r147's row (it names only the seed). Removing the helper needed it, and the column is the same "a row's property is a column" form, so I took it rather than leave a one-caller helper.
- `dfa_select` and `pcrec_dfa_axis_cands` stay. Moving `dfa_select` onto `PCREC_FIRST_ROW` is register row 19's ride-along, which r147's ruling places at the stage that prepends `primed`. `pcrec_dfa_axis_cands` is an all-rows listing walk, a different shape. So after this, the selection walker is the one walker that answers "which row" for every axis list.
- S3728 must stay detected: re-anchored to `rus.formw = formw;` (plant: `= false`), which makes form W SELECT `seeded` again, the same wrong object the by-name plant chose. Drilled: `\B$` emits one more `seed_state` reference (the unused table the harness's `-Werror` fails on, S3728's own detector). Header and desc updated.
- Plant: S3820 (the scan-edge row's `takes` false: drilled, run_scan_edge_census.sh 22 failed; scanedge).

## BUILD-SITE-CAP

DONE: the column and the accessor, with today's sites moved onto them (src/core/limits.c NEW, internal.h, src/opt/dfamemo.c, src/ir/dfa.c, src/core/compile.c, tests/core/product_check.c; commit 10dcf5088). The priming walk's own row is U2c-2's, as briefed.
- `PcrecLimitId` (internal.h): every limits.def row's ID, generated from the full row macro (`PCREC_LIMID_<name>`, spelled `PCREC_LIMIT_ID(name)`), so a new row has an ID with no edit.
- ONE accessor, `uint64_t pcrec_limit_value(Ctx *, PcrecLimitId)`, in src/core/limits.c (the base tier, so `ir`'s `subset_charge` and `opt`'s dfamemo.c both read it leftward). It returns the row's built-in value (the row's own symbol, so a build-time `-D` on a BUILD_D/FLAG_D row moves it; run_n1_budget.sh's lowered reference compiler depends on that) or the compile's raise-only `pcrec_options` field when nonzero. Its reader table is checked AT EVERY READ against limits.def's own `override` column (a generated `raisable[]`). An undeclared row, or a declared raise that limits.def does not have (or the reverse), is an internal error that names the row. That is the agreement CAP-NARROWED's "FLAG column re-derived in a switch" lacked.
- `PcrecBuildSite` carries limit COLUMNS `cap` and `cells`, each a `PcrecLimitId`. Every row has `cells` = PCREC_MAX_TABLE_ENTRIES, which today was a hand test inside `pcrec_build_dfa` for every build. `pcrec_build_min_dfa` reads both through the accessor (`build_limit`: clamp to INT_MAX as before), `pcrec_build_dfa` takes `maxcells`, and the machine memo keys on it. The mark_prio probe (driver-local, not a build site) and product_check's direct build pass the TABLE_ENTRIES row. `PcrecBuildCap`, its switch and `pcrec_build_site_cap` are retired. The three hand-asked effective caps are on the accessor: GOTO (build site), K7 and the auto budget (`subset_charge`). The values and casts are as before (`(long long)` of the raw u64 at the budget, INT_MAX clamp at the cap).
- Plants: S3821 (the accessor ignores a raise: drilled, `(?:[a-z]{0,8192})\z --max-auto-dfa-elems=100000000` falls back to the VM instead of stamping reverse-pass; searchpinned's §9 "whole form, big" witness), S3822 (the reader table declares the auto budget unraisable against limits.def's FLAG_D: drilled, `a+b` refuses naming PCREC_MAX_AUTO_DFA_ELEMS; harness).
- NOT planted: the `cells` column itself. Every row names the same limit today, so a plant swapping one row's `cells` for a smaller limit is detectable only by a pattern near that bound in the suite that pins engine choice; I did not find a cheap certain detector, so it is named here as UNPLANTED, not as an equivalent mutant (the accessor it reads through is S3821/S3822's).
- Re-anchors: S189 and S3792 (the build-site rows' spelling `BUILD_CAP_X` became `LIM_X, LIM_CELLS`; same planted field).
- src/core/CLAUDE.md names `limits.c` (one clause, inside the 12 KB limit).

## Cost

`instructions:u` (perf stat, min of 3), the 14 heavy rows of gfu2bfix2's instrument (scratch/u2c1/rows.tsv), base c221eec49 vs tip 8a1b3cb3c (the code; the docs commit moves no code):

| row | base | tip | delta |
|---|---|---|---|
| `-e utf8 --ucp (?m)^\w` | 412,243,070 | 412,534,150 | +0.07% |
| `-e utf8 --ucp \b\w{2,6}\b` | 264,215,960 | 264,217,888 | +0.00% |
| `--engine=dfa (?s).*a.{3}b` | 43,688,990 | 43,690,452 | +0.00% |
| `--engine=dfa --no-captures (a\|b)*abb(a\|b){3}` | 106,956,885 | 106,959,788 | +0.00% |
| `[ab]*a[ab]{7}` | 130,729,031 | 130,740,494 | +0.01% |
| `\d{1,3}(?:\.\d{1,3}){3}` | 101,992,188 | 101,995,205 | +0.00% |
| `(?:[^c]{0,4}?)$` | 15,909,836 | 15,914,217 | +0.03% |
| `[\s\w]*$` | 8,751,724 | 8,753,356 | +0.02% |
| `(?:foo\|foobar\|fo{2,4})+baz` | 52,687,174 | 52,691,448 | +0.01% |
| `-e utf8 --ucp (?:\w+\s){2,3}\w+` | 13,268,449,811 | 13,333,256,988 | +0.49% |
| `-e utf8 --ucp (?:\w+\s){2}\w+` | 10,290,389,108 | 10,339,229,271 | +0.47% |
| `(a\|b)*a(a\|b){11}` | 319,453,291 | 319,581,950 | +0.04% |
| `-e utf8 (?:\p{L}?)+` | 5,441,877,607 | 5,423,365,354 | -0.34% |
| `(?:(?:a?b?)*)*c(?:(?:a*b*)*c*)*d` | 42,310,962 | 42,382,347 | +0.17% |

Every row is within 1% (r154 CHECKER-FREE-COST). The first agent's WIP read +4.30% on `(?:\p{L}?)+`; Summary says how that was found (callgrind) and fixed.

## Gates

Local, done: `make -j16` and `make strict` clean (tip). tests/core/run_core_tests.sh rc 0, 13 checks, product_check 309/49 pinned (run after each item). `scripts/m6read_check_sab_anchors.py`: no stale anchor. `VALIDATE_ONLY` and `REACH_ONLY` over S3815-S3822, S3728, S3786, S3788, S3801, S189, S3792: 14 rows valid, 12 probed rows reached, 0 unreached (S189 and S3817 carry no probe, as S1307 does not). Spot identity vs c221eec49's build: 37 patterns, 0 differ.

Queued (owner main, prio 120, tree worktrees/u2c1, stages /var/tmp/pcrec-pcrec/scratch/u2c1/stages), keys in STATE AT HANDOFF:
- sweep1: emit_sweep identity vs c221eec49 over the default population; 0 movers expected (movers file scratch/u2c1/sweep1.movers.tsv).
- sweep2: the `--extra=--no-captures` streams sweep (c-default, c-vm, emit-ir, dumps, facts, emit-ir-auto, stderr), default population; 0 movers expected.
- mech1: S3815-S3822 + S3728 + S1307 + S189, all expected DETECTED.
- mech2: S3781-S3802, all expected DETECTED.
- test: make test via perfrun.

## STATE AT HANDOFF

STATE: delivered; all four items done. Local validation is done; the gate verdicts are pending (queued). Code tip 8a1b3cb3c plus the docs/report commit. Rulings file empty at every re-read (before each commit, before queueing, before this report): last R-n applied: none.
OWED: none (the queued batch below is dispatched; its verdicts go to main).
Queued keys: 120-main-b202612031515472659647.sweep1, 121-main-b202612031515472659647.sweep2, 122-main-b202612031515472659647.mech1, 123-main-b202612031515472659647.mech2, 124-main-b202612031515472659647.test (batch b202612031515472659647; each waits for the one before it to go green)
Not done, by design: U2c-2 (emission, the priming table and its build-site row, the lever row, the projection, ADMISSION-COPY, CHARGE-UNTESTED's optional half). `dfa_select` onto `PCREC_FIRST_ROW` (register row 19's ride-along at the `primed` prepend, per r147's ruling). A `cells` plant (BUILD-SITE-CAP above).
Bugs found: none in shipped code. One stale anchor from the first agent's WIP (S3801), fixed here.
