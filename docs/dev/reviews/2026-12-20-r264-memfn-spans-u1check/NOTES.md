# U1 prototype from spans_design.md rev 4 — builder notes

Tree: `$R/u1proto` (kit commit 63da41214 + this unit). Patch: `u1_text.patch`
(`diff -ruN -x build -x build-plant-body -x build-plant-need -x build-trace
base u1proto`, 21 files). Extra build trees inside u1proto (not in the
patch): `build-plant-body/`, `build-plant-need/` (the two first-priority
plants), `build-trace/` (`-DMF_TRACE -DPCREC_CAND_TRACE`).

## Status
- Items 1 (KIT) and 2 (PCREC): BUILT. Default `build/pcrec` and
  `build/pcrec-harness` built with gcc-16, no warnings.
- Item 3 (test-side writers): arm_fixtures.c, d27_frame.c case 14, g2_gen.c's
  ADVANCE writers DONE (syntax-checked only, not run). reach_equal.py `--born`
  and its row_map.py / row_map.tsv / rows_check.py section-M reader +
  run_rows.sh ROW_MAP_PIN DONE (parsed; not run).
- Item 4: every plant the U1 bullet lists exists as `PROTO_PLANT_<NAME>`;
  the two first-priority plants were BUILT and run over the smoke: both RED.
- The MF_TRACE ASK record and MFSTAY were built (build-trace) and observed.
- Smoke: 0 differences (30 compiles). limits_check.sh PASS 45/0;
  `--list-limits` identical.

## Open choices (OC-n)
- OC-1 `walker_name[]`'s home. Text ("THE WALKER KIND", design l.~301): "the
  kit's one name table (`walker_name[]`, designated, beside the enum)". The
  enum is in the PUBLIC header memfn.h; a `static const` table there is
  defined in every includer (and -Wunused-const-variable fires for C under
  -Wall). CHOSE: the designated table + `_Static_assert` + accessor
  `mf_walker_name` in compose.c (as r260's prototype), memfn.h declaring the
  accessor; a comment at the table says why.
- OC-2 `PCREC_STAY_SKIP_CAP`'s position. Text (cap paragraph, l.~609): "ONE
  `#define PCREC_STAY_SKIP_CAP 4` in src/gen/emit_dfa.c, ahead of `struct
  DfaForm` (... `DfaForm.skip[]` ... is declared in that struct, which
  precedes `pick_skip_states` in the file ...)". FALSE AT THE BASE:
  `pick_skip_states` is at emit_dfa.c:5538, the `struct DfaForm` DEFINITION
  at :6370 (only a typedef forward declaration at :4170). The new
  `pick_skip_states(const DfaForm *f, ...)` reads `f->cx`/`f->dir` and calls
  `stay_advance_in` (:~10480), so it MOVES below the struct anyway (beside
  `stay_advance`, as r260's prototype did). CHOSE: the define immediately
  before the struct DEFINITION; all three readers follow it.
- OC-3 K-stay's walker set. Text (KS2 table): "`walker` in {DFA_STAY,
  DFA_SEED}"; DFA_SEED is not a U1 value ("lands U2", THE WALKER KIND
  table). CHOSE: the U1 predicate tests DFA_STAY only (comment: "DFA_SEED
  joins at U2").
- OC-4 The admission's `need` fact. Text's per-field table: `need` "stated by
  a STAY site: yes", served NEED_ALL; what value the walk input carries is
  not said. CHOSE: the site's `pred.need` (OPTIONAL -> CL_N_OPTIONAL, else
  REQUIRED; pcrec states MF_REQUIRED on every ADVANCE site), as fd_find does
  for its span (r260's prototype hard-coded REQUIRED: same value here).
- OC-5 A walk where both STAY rows DECLINE (only under the contract plants).
  Text (U1 plants): "every STAY site then DECLINES both rows, `fd_admit`
  answers no row and every eligible state is admitted through `generic`".
  CHOSE: `fd_admit` returns FA_NONE; the ask branch short-circuits on FA_STEP
  only, so FA_NONE falls through to `select_arm` (generic, `exists 1`); the
  STEP-define refusal fires on FA_STEP only. The walk's `optional` is 0.
- OC-6 MFSTAY's spelling. Text: per state `machine direction state stay_count
  verdict|decline=<...> chosen=<0|1> order=<n>`; per machine `cap=4
  accepted=<n>`. CHOSE: `MFSTAY <machine> <fwd|rev> <state> <count>
  <skip|step> chosen=<0|1> order=<k>`; a decline `MFSTAY <machine> <dir>
  <state> - decline=<prefilter-s0|accept-varies|scan-edge|empty> chosen=0
  order=-` (no count: the declines precede it, today's test order); per
  machine `MFSTAY <machine> <dir> cap=4 accepted=<n>`, n = every state the
  kit ACCEPTED (not the chosen), so the N2 witness's `accepted 6` can exceed
  the cap (observed: `a[^\n]*b[^\n]*c...f` forward asks 6, chooses 4).
  Written for every machine reaching pick_skip_states (also with 0 eligible).
- OC-7 The ASK mode's name. Text: `fd_admit(..., FD_ADMIT_ASK, ...)`. CHOSE
  `FD_ADMIT_ASK` / `FD_ADMIT_QUIET` (kit.h). The record: `MFTRACE FD art=..
  site=.. slot=STAY walker=.. dir=.. members=N row=ID admit=SKIP|STEP
  basis=.. phase=ask`, written when mf_ask's rc is 0 (after the existing ASK
  line), `tc.ask` set so REACH counts `asked` (observed: `REACH table=fd
  row=S192 chosen=0 asked=2` on `.*=.*`, `row=S-step ... asked=3` on
  `a(b|c)+d`).
- OC-8 d27_frame.c case 14's walker value. Text: "the one-line `walker`
  edit, ruled MECHANICAL"; the value is not stated. CHOSE `MF_WK_DFA_EDGE`
  (in no scope, so the case's refusal stays the one it tests).
- OC-9 Born rows in tests/memfn/row_map.tsv. Text: "the `--born` rows are
  declared there beside the `--gone` ones" — row_map.tsv carries NO `--gone`
  lines at the base (gone rows are only a reach_equal.py argument). CHOSE: a
  born line `-	-	fd	S192	U1` (from `-` `-`); row_map.py keys it by its
  target (pin token `+fd:S192`) with `key()`/`born()`/`moves()` helpers;
  run_rows.sh's ROW_MAP_PIN gains `+fd:S192 +fd:S-step`; rows_check.py
  section M skips the moved-away test for a born line (its target is still
  required in the kit set AND rows.tsv); reach_equal.py `--born` must equal
  the map's born lines where `--map` is given, and born keys are left out of
  the per-pattern comparison.
- OC-10 The rc -1 plant's two halves. Text: "pcrec reading rc -1 as step (a
  kit plant returning -1: tables vanish)". CHOSE two defines:
  `PROTO_PLANT_KIT_ASK_NEG` (compose.c: `ask_sel` returns -1 for every site in
  slot STAY's scope) and `PROTO_PLANT_RC_NEG_AS_STEP` (emit_dfa.c: rc != 0
  read as not accepted). KIT_ASK_NEG alone must FAIL the compile (the
  unplanted pcrec reads -1 as an internal error); both: the tables vanish.
- OC-11 The scanedge.c cite re-pointing. Text: "`pick_skip_states`'s
  scanedge.c comment cites (if any exist at the tip: r260 found none named
  'chooses') re-pointed". grep at the base: three cites (:72, :182, :227),
  none says "chooses". CHOSE: none edited (r260's prototype rewrote all three).

## Contract check
fields.def at the base (u1proto/memfn/src/fields.def), each row of the
text's per-field table:

| field | text says | fields.def | agrees |
|---|---|---|---|
| table_ref | DEFINE (OBLIG) | :254 `MF_PH_DEFINE, OBLIG` | yes |
| body | DEFINE (HOOK) | :276 `MF_PH_DEFINE, HOOK` | yes |
| layer | DEFINE (VALUE) | :296 `MF_PH_DEFINE, VALUE` | yes |
| need | DEFINE (VALUE) | :300 `MF_PH_DEFINE, VALUE` | yes |
| site_kind | DEFINE (HOOK) | :285 `MF_PH_DEFINE, HOOK` | yes |
| core | DEFINE (VALUE) | :434 `MF_PH_DEFINE, VALUE` | yes |
| member | DEFINE \| USE | :354 `MF_PH_DEFINE \| MF_PH_USE, HOOK` | yes |
| more, peek, step, cursor, count, count_start, indent | USE only | :334, :337, :331, :401, :340, :345 (OBLIG), :369 — all `MF_PH_USE` | yes |
| walker | no fields.def row | none | yes |

Coverage: every `MF_PH_DEFINE` field in fields.def is served by
`FD_SERVES_COMMON`, by `FD_SERVES_REST` (table_ref, core) or by one of the
four FD_CT columns. None is left out, so the house line serves every DEFINE
field that a STAY site states. The walk input states `site_kind` UNSTATED
(kind_cl -> -1: unclassified), `layer` OFF and `need` the span's (OC-4);
`body` is ONESHOT (pcrec_memfn_advance_site, R-23). The text's table is
correct: no OC on it.
Built exactly as the sentence says: `FD_CT(ct_s192, "S192", use_none,
KD_ALL, NEED_ALL, MF_ANY, LY_ALL)` and the same for `ct_sstep`; no
`FD_SERVES_STAY` macro (the plant hooks `FD_STAY_NEED`/`FD_STAY_BODY` equal
NEED_ALL / MF_ANY unplanted).

## Reference divergences
(r260_u1_rev1.patch was applied first as the mechanical base, then reworked
to rev 4.)
- STAY rows' contract: ref `FD_SERVES_STAY` (FD_SERVES_REST + every column +
  the USE hooks) -> rev 4's house `FD_CT(..., use_none, KD_ALL, NEED_ALL,
  MF_ANY, LY_ALL)`.
- KS2: ref a first-match column struct returning ONE slot, no id/opt -> rev 4
  `fd_scope_rows[]` (id, slot, predicate, opt), returning the SET of every row
  that holds and is not denied (`kit_opt_denied` on `s->opts`; all three
  opts NULL at U1); rows K-find, K-pres, K-stay.
- Refusals: ref lacked "an ADVANCE site stating `site_kind`" (added in
  site_check) and the window-site refusal in `wf_old_fields` (added).
  Position kept after the vocabulary/handoff/`empty` checks (as ref).
- Cap's home: ref `#define PCREC_STAY_SKIP_CAP 4` in src/core/internal.h ->
  rev 4: emit_dfa.c ahead of `struct DfaForm`, UNMEASURED comment (D211
  DIS-3), + a LIMIT_ALLOWLIST line in tests/registry/limits_check.sh argued
  in its comment block (ref had neither).
- Ride-along: ref `pcrec_dfa_edge_stays(const DState *st, ...)` -> rev 4's
  name `pcrec_dstate_stays(const DState *d, int self, int cls)`; :604 now
  carries the "LEFT as written" comment (ref none); ref's rewrites of the
  three scanedge.c `pick_skip_states` cites reverted (OC-11).
- `mf_rows`: ref one per ask -> ONE per machine.
- rc -1: ref `pcrec_ctx_fail` then kept looping -> fails and returns.
- MFSTAY (PCREC_CAND_TRACE asks every eligible state): ref had none.
- MF_TRACE ASK record: ref called fd_admit in ASK mode but printed no FD
  record -> prints `slot=STAY ... row= admit= ... phase=ask`.
- Mode names FD_STAY_* -> FD_ADMIT_* (OC-7).
- `fd_admit`'s need from the site (OC-4); ref used a REQUIRED literal.
- Live readers of MF_SITE_ABI (D94 grep): memfn.h's define + history comment
  (rev 4 cite) AND memfn/NOTES.md's "`MF_SITE_ABI` 31" file line -> 32 (ref
  edited memfn.h only).
- d27_frame.c case 14 walker edit (ref none); G2 case
  "walker: ADVANCE-site_kind-stated" (ref none).
- reach_equal.py `--born` + row_map.py/.tsv + rows_check.py section M +
  run_rows.sh ROW_MAP_PIN (ref none).
- Comments cite "spans_design rev 4" (ref "rev 1").

## Plants
All OFF by default; each is clean under gcc-16 `-fsyntax-only -Wall -Wextra`
on the file it touches.

| define | file | changes | the text's plant |
|---|---|---|---|
| PROTO_PLANT_STAY_BODY_NONE | finder.c | STAY rows' `body` column 0 | "the STAY rows' `body` column 0 (no class) in place of MF_ANY (every STAY site then DECLINES both rows ...: emit_sweep, loud)": BUILT, RED (smoke) |
| PROTO_PLANT_STAY_NEED_OPTIONAL | finder.c | STAY rows' `need` CM(N_OPTIONAL) | "`need` served `CM(N_OPTIONAL)` only is the same class": BUILT, RED (smoke) |
| PROTO_PLANT_S192_AT_193 | finder.c | FD_STAY_UNIFORM_MIN 193 | "`S192` at 193 (the 5 tables at 192 move)" |
| PROTO_PLANT_S192_AT_191 | finder.c | FD_STAY_UNIFORM_MIN 191 | "`S192` at 191 (`a[\x41-\xff]*\n`, N7 ...)" |
| PROTO_PLANT_KSTAY_NO_WALKER | finder.c | K-stay's walker term dropped | "the walker term dropped from `K-stay` (EDGE/VMSPAN fixtures enter slot STAY, decide S-step and REFUSE)" |
| PROTO_PLANT_EXISTS_INVERTED | emit_dfa.c | accepted = !exists | "pcrec reading `exists` inverted" |
| PROTO_PLANT_RC_NEG_AS_STEP | emit_dfa.c | rc != 0 read as not accepted | "pcrec reading rc -1 as step" (with KIT_ASK_NEG, OC-10) |
| PROTO_PLANT_KIT_ASK_NEG | compose.c | ask_sel returns -1 for a STAY-scope site | "(a kit plant returning -1: tables vanish)" |
| PROTO_PLANT_SORT_TIE_FLIPPED | emit_dfa.c | tie order index DESC | "the sort key's tie flipped" |
| PROTO_PLANT_STOP_ONE_EARLY | emit_dfa.c | stop at CAP - 1 | "the stop one early (CAP - 1)" |
| PROTO_PLANT_NO_PREFILTER_DECLINE | emit_dfa.c | `i == exclude` decline removed | "the `prefilter_owns_start` decline removed (... `.*=.*` at the DEFAULT engine)" |
| PROTO_PLANT_STAYS_NE | internal.h | `pcrec_dstate_stays` returns `!=` | "the ride-along inline returning `!=`" |
| PROTO_PLANT_ADV_SITE_KIND_NOT_REFUSED | compose.c | the stated-`site_kind`-on-ADVANCE refusal dropped | "the refusal of a stated `site_kind` on ADVANCE dropped (G2's refusal case)" |

Build a plant: `(cd u1proto && make CC=gcc-16 BUILD_DIR=build-plant-X
CFLAGS="-O2 -g -DPROTO_PLANT_X" build-plant-X/pcrec)`.

## Checks
- limits_check.sh (`PCREC_TMPDIR=/var/tmp/pcrec-claude bash
  tests/registry/limits_check.sh` in u1proto): rc 0, "checks passed: 45 /
  checks failed: 0"; `[code]` "all 74 numeric #define/enum-member constants
  ... dispositioned"; `[code-reach]` "every one of the 74 allowlist names was
  actually reached by the scan". So PCREC_STAY_SKIP_CAP is scanned and its
  entry is used (3a, 3c). Full output: limits_check.out.
- `build/pcrec --list-limits` vs `$R/base/build/pcrec --list-limits`:
  IDENTICAL.
- gcc-16 -fsyntax-only -Wall -Wextra: every plant define on its file,
  `-DPCREC_CAND_TRACE` emit_dfa.c, `-DMF_TRACE` finder.c+compose.c,
  arm_fixtures.c, d27_frame.c, g2_gen.c: no errors and no new warnings (the
  missing-initializer warning at g2_gen.c:204 is in the base).
- build-trace (MF_TRACE + PCREC_CAND_TRACE) built clean; observed on
  `.*=.*`: forward `decline=prefilter-s0` (s0) and `scan-edge`, `cap=4
  accepted=0`; reverse and anchored state 0 `254 skip chosen=1`, the FD
  record `slot=STAY walker=DFA_STAY ... members=254 row=S192 admit=SKIP
  basis=UNMEASURED-DEFAULT phase=ask`, `REACH table=fd row=S192 chosen=0
  asked=2`; `a(b|c)+d`: `row=S-step admit=STEP basis=DERIVED phase=ask`
  (members 2, 1), `REACH ... S-step ... asked=3`; `\W+x`: members=193 S192
  on forward, lmverify, anchored.
- python3 ast parse: reach_equal.py, row_map.py, rows_check.py;
  row_map.read_map on the new row_map.tsv returns the 2 moves + 2 born lines,
  pin tokens `+fd:S-step +fd:S192 wfD:D-hors wfD:D-one` (= run_rows.sh's
  ROW_MAP_PIN).

## Smoke
15 patterns (smoke/pats.txt: the 7 required + `a[^x]*x$`, `a[\x41-\xff]*\n`,
`[^a]*a[^b]*b`, `=[^\n]*;[^;]*$`, `\d+\s+\w+`, `(a|b)*abb[^z]*z`,
`foo[^\n]*$`, `a[0-9]{3,20}x`) x {default, --engine=vm}; `-p rx -o DIR/x.c
--pattern P`; x.c, x.h, stdout, stderr, rc compared (smoke/run.sh; outputs
in smoke/{base,proto,plant_body,plant_need}).
- u1proto vs base: 0 differences (30/30 compiles rc 0). 9 of the 15
  default compiles carry `_stay` tables, so the delegated admission runs.
- PROTO_PLANT_STAY_BODY_NONE vs base: 10 of 30 DIFFER (all 10 are
  default-engine x.c; 0 vm). For example, `.*=.*` gains `rx_forward_stay1[]`
  (a 2-byte stay set). RED, as the text predicts (c-default movers, 0 c-vm).
- PROTO_PLANT_STAY_NEED_OPTIONAL vs base: 10 of 30 DIFFER, the same 10 files,
  byte-identical to the body plant's. RED.

## Skipped
- Not RUN (coordinator's): G2, run_arm_pins, run_rows.sh/rows_check.py,
  finder_check.py, reach_equal.py, emit_sweep, start_readers_check.py,
  run_codegen_tests.sh, sabotage rows, the N2 witness.
- tests/memfn/rows.tsv lines for `fd S192` / `fd S-step` with their
  witnesses (the gate's "rows_check.py with S192/S-step witnesses"): NOT
  added. The text does not give the witness/arm/deny cells, so section M's
  "target in kit and rows.tsv" (and the manifest-vs-kit check) is RED on
  the two rows until they are added. finder_check.py `STAY_ROWS` literals:
  NOT added.
- tests/mech sabotage re-anchoring (S01, S78, S4130, S4252, S4063, S227,
  S614, S72, S615): not checked. NOTE: `pick_skip_states` MOVED from
  emit_dfa.c:~5538 to after `stay_advance` (~10500), and `dfa_edge_stays`
  is gone, so anchors on them have moved.
- N7 `a[\x41-\xff]*\n` as a .rxt corpus row: NOT added (it is only in the
  smoke).
- G2's ADVANCE floors re-pinned: not done. g2_gen.c's writers come from the
  r260 reference (fill_site DFA_STAY only over sets >= 192; the refusal
  table's walker cases; the 191/192/193 admission loop against the
  reference; the named NCASEs, `mm_refuse` and `st_ref_base` stating a
  walker), plus the new site_kind case. None of it has been run.
- memfn/docs/finder_history.md row-edit log line (§1.8), the kit journal,
  site_manifest: not written.
- pcrec's trace printing the walker through `mf_walker_name`: no pcrec trace
  prints a walker in this build (MFSTAY names machine and direction; the kit's
  FD STAY record prints `walker=` through the accessor).
