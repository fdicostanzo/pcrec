# U1 prototype from the text (spans_design rev 3), r263

## Status

Started 14:29; BUILT. `$R/u1proto/build/pcrec` and `build/pcrec-harness` (gcc-16, no plant define, no warnings).
Method: the r260 reference patch (rev 1) applied cleanly to the dc70d4dd1 copy, then revised to rev 3
wherever rev 3 differs (see "Reference divergences"). The diff is `u1_text.patch` (15 files, 1,340 lines).
- KIT: memfn.h (MF_SITE_ABI 32; `mf_walker` {UNSTATED, DFA_STAY, DFA_EDGE, VM_SPAN} + `MF_WK__COUNT`;
  `mf_site.walker` LAST; `mf_walker_name`); compose.c (`walker_name[]` + accessor; `walker_check` in
  `site_check` right after the vocabulary / handoff-form / ADVANCE-`empty` checks, now with the
  stated-`site_kind`-on-ADVANCE refusal; the STAY ask in `ask_sel` after the PRESENCE ASK and before
  `select_arm`; the MF_TRACE ASK call in `mf_ask`; the STEP-define refusal in `define_sel`);
  window_check.c (`wf_old_fields` refuses a window site that states `walker`); kit.h (`fd_admission`,
  `fd_admit`); finder.c (FD_STAY slot, `fd_slot_name[]`, the `admit` column, `FD_SERVES_STAY`, rows `S192`
  and `S-step` APPENDED after P9, `fd_scope_rows[]` {K-find, K-pres, K-stay} with id and opt columns,
  `fd_scope` returns the SET of every holding row, `fd_admit`, an MF_TRACE `slot=STAY ... phase=ask` FD
  record, and the listing labels the slot through `fd_slot_name[]`).
- PCREC: `PcrecAdvance.walker` (all three builders state it); `more` derived inside `stay_advance`;
  `pick_skip_states(const DfaForm *, ...)` sorts (count desc, index asc), asks on ONE site and ONE `mf_rows`
  per machine, stops at the cap; rc -1 calls `pcrec_ctx_fail`; `bestcnt = 191` and the three bare 4s are gone;
  `#define PCREC_STAY_SKIP_CAP 4` in emit_dfa.c with the text's UNMEASURED comment; the LIMIT_ALLOWLIST
  line and its argued comment in tests/registry/limits_check.sh; MFSTAY under PCREC_CAND_TRACE; the
  ride-along `pcrec_dstate_stays(const DState *, int, int)` in internal.h, with scanedge.c :459/:505/:586
  routed through it (`nx` deleted) and :604 left as written with a comment.
- TESTS: arm_fixtures.c and g2_gen.c as in the reference (rev 1 shape; both compile and neither was run);
  d27_frame.c case 14 now states `walker` (OC-9).

## Open choices (OC-n)

- OC-1 (TEXT-VS-CODE, U1-relevant, THE MAIN FINDING). "Slot STAY", THE STAY ROWS' GATE CONTRACT: "a
  contract `FD_SERVES_STAY`: `FD_SERVES_COMMON` plus MF_ANY for the ADVANCE hooks `more`, `peek`, `step`,
  `cursor`, `count`, `count_start`, `indent`, `member`, and for `walker`". When I built that list exactly
  (`-DPROTO_TEXT_SERVES_STAY_LITERAL`), the gate DECLINED both STAY rows on every STAY site. `fd_admit` then
  returned FA_NONE, every eligible state went through `generic` (exists 1) and was admitted, and BYTES
  MOVED: smoke showed 11 of 30 compiles differing, with `a[\x41-\xff]*\n` (191) going from 0 to 14 stay
  references. These are the plant "`FD_SERVES_STAY` replaced by `FD_SERVES_COMMON`"'s own symptoms. The
  missing fields are the DEFINE fields that are stated but not in COMMON. I dropped each one alone from a
  widened list and ran the smoke: `body`, `layer`, `need` and `table_ref` are each needed (11 differ without
  any one of them); `site_kind` and `core` are not needed (0 differ). Chose: the DEFAULT build adds those
  four (`PROTO_STAY_SERVES_EXTRA`, finder.c), which gives 0 smoke differences. The text's list is one define
  away. Also: `member` is ALREADY in FD_SERVES_COMMON, so listing it again is an -Woverride-init warning and
  it is not repeated. `walker` has no fields.def row, so there is no FLD_walker to serve (the gate does not
  classify it).
- OC-2 (TEXT-VS-CODE). "The ask, pcrec's side": "ONE `#define PCREC_STAY_SKIP_CAP 4` in
  src/gen/emit_dfa.c, ahead of `pick_skip_states`". `DfaForm.skip[]` (one of the three readers) is in
  `struct DfaForm`'s body at emit_dfa.c ~:6290, about 4,000 lines BEFORE `pick_skip_states` (~:10550). A
  define placed directly ahead of `pick_skip_states` cannot size it. Chose: directly ahead of `struct DfaForm`,
  which is still "ahead of `pick_skip_states`", with the text's comment.
- OC-3 (TEXT SILENT). "THE TRACE BUILD ... `MFSTAY` per state `... verdict|decline=... row=<id> ...`".
  `mf_ask` returns a class, not the deciding row, so pcrec has no `row=` to print. Chose: `row=?`. Deriving it
  from `exists` would restate S192's rule in pcrec. Declined states print `stay_count=-` (the count is not
  computed for a declined state). The per-machine line prints `cap=4 accepted=<n>`. This build was NOT run.
- OC-4 (AMBIGUOUS). "MF_TRACE ASK record ... `S192` and `S-step` carry ` phase=ask` and an `asked=N` count".
  The gate's END records for the walk print `phase=shadow` (MF_PH_SHADOW, the fd_pres ASK shape) and count
  as `asked` through `tc.ask`. Chose: keep that, plus an FD line of fd_admit's own: `MFTRACE FD ... slot=STAY
  walker=... dir=... members=N row=ID admit=SKIP|STEP basis=... phase=ask`, which reads `fd_slot_name[]` and
  `mf_walker_name`. rows_check.py's parser was not checked against it.
- OC-5 (TEXT SILENT). KS2's "predicate over stated facts" column: today's FIND scope needs `form == STMT`,
  PRES needs `npspan && pspans`, and STAY needs `count_by_caller == 0`. Chose typed columns (op, form, handoff,
  walker mask, dirs, nterm, span_unbounded, no_count, pres, opt), as the reference did, plus `id` and `opt`
  (NULL on all three rows; `kit_opt_denied` is read when set).
- OC-6 (AHEAD). "`fd_scope(s, def)`": in the text this belongs to K-vmspan's hook test (U3). K-stay reads
  no hook, so U1 keeps `fd_scope(s)`.
- OC-7 (TEXT SILENT). "`walker_name[]`, designated, beside the enum": the enum is in the PUBLIC header, and a
  designated array there would be a static in every includer. Kept the reference's choice (compose.c, with the
  `mf_walker_name` accessor declared in memfn.h). Also kept `MF_WK__COUNT`, a sentinel that is not one of
  "U1's values", for the `_Static_assert` and the range refusal.
- OC-8 (TEXT VS CODE, minor). The ride-along: "`pick_skip_states`'s scanedge.c comment cites (if any exist at
  the tip: r260 found none named 'chooses') re-pointed". No cite says "chooses", so NOTHING was re-pointed:
  the base comments are kept, including :227's "spends four of". The ":604" site is at :604 in base, as the
  text says (`t == s`, `t = tr[cur][cls]`).
- OC-9 (TEXT SILENT). d27_frame.c case 14: "the one-line `walker` edit" names no value. Chose
  `s->walker = MF_WK_DFA_EDGE` (no S192 entanglement). The case is still refused earlier, by the form check.
- OC-10 (TEXT SILENT). "the STEP-define refusal ... with `kit_class_same`'s self-check agreeing": not
  examined or changed. The refusal sits in `define_sel` before `select_arm`, and window plans skip it (as in
  the reference's OC-14).
- OC-11 (TEXT SILENT). The order plant "`S192` at 191" needs a kit constant. S192's threshold is a literal
  enum `FD_STAY_UNIFORM_MIN = 192` in finder.c, applied through a fact bit `SF_STAY_UNIFORM`, because the
  finder's one comparator reads only set keys and no set carries 192 (the reference's OC-8, unchanged).
- OC-12 (TEXT SILENT). The trace build asks EVERY eligible state but chooses only within the cap, so its
  artifact equals the default build's by construction (unverified).

## Reference divergences

- Cap home: the reference put it in src/core/internal.h; rev 3 puts it in emit_dfa.c (OC-2), with the
  UNMEASURED comment and the LIMIT_ALLOWLIST entry, which the reference skipped.
- `FD_SERVES_STAY`: the reference served every DEFINE field MF_ANY (its own invention); rev 3's stated list is
  built (and found short, OC-1), plus the four needed extras by default.
- `fd_scope`: the reference was first match, one slot; rev 3 is the SET of every holding row, with an `id`
  and an `opt` column (K-find, K-pres, K-stay).
- Refusals: rev 3 adds the stated-`site_kind`-on-ADVANCE refusal (site_check) and the second home in
  `wf_old_fields`; the reference had neither (its OC-12 left windows unrefused).
- `count_by_caller`: same reading as the reference (the SITE fact is refused, and a kit-declared counter is
  legal); the comment now says so.
- Ride-along name: `pcrec_dstate_stays(const DState *d, int self, int cls)` (rev 3), not
  `pcrec_dfa_edge_stays`; the :604 comment was added; the reference's three scanedge.c comment rewordings
  were reverted (OC-8).
- `mf_rows`: ONE per machine (rev 3); the reference allocated one per ask.
- MFSTAY trace built (the reference skipped it); `fd_admit`'s ASK FD record added (OC-4).
- d27_frame.c case 14 edited (the reference skipped it).
- Comments cite "spans_design rev 3".

## Plants

Each is a compile-time define, OFF by default. Build one binary per plant: add `-D<NAME>` to CFLAGS for
the whole tree, then rebuild. The text's plant sentence (U1 bullet, PLANTS) is beside each.
- `PROTO_PLANT_S192_AT_193` (finder.c): "`S192` at 193 (the 5 tables at 192 move: emit_sweep)".
- `PROTO_PLANT_S192_AT_191` (finder.c): "`S192` at 191 (`a[\x41-\xff]*\n`, N7 ...)".
- `PROTO_PLANT_KSTAY_NO_WALKER` (finder.c): "the walker term dropped from `K-stay` (EDGE/VMSPAN fixtures enter
  slot STAY, decide S-step and REFUSE: run_arm_pins check 1)".
- `PROTO_PLANT_EXISTS_INVERTED` (emit_dfa.c): "pcrec reading `exists` inverted (every table moves)".
- `PROTO_PLANT_RC_M1_AS_STEP` (emit_dfa.c) TOGETHER WITH `PROTO_PLANT_KIT_STAY_ASK_RC_M1` (compose.c; the
  kit's STAY ask returns -1): "pcrec reading rc -1 as step (a kit plant returning -1: tables vanish)". The kit
  plant ALONE is the control: every compile with an eligible state should FAIL (internal error).
- `PROTO_PLANT_SORT_TIE_FLIPPED` (emit_dfa.c): "the sort key's tie flipped (N2's stay1..4 move)".
- `PROTO_PLANT_CAP_STOP_EARLY` (emit_dfa.c): "the stop one early (CAP - 1: N2's stay4 vanishes)".
- `PROTO_PLANT_NO_PREFILTER_DECLINE` (emit_dfa.c, the caller passes -1): "the `prefilter_owns_start` decline
  removed".
- `PROTO_PLANT_RIDEALONG_NE` (internal.h; affects emit_dfa.c and scanedge.c): "the ride-along inline returning
  `!=`".
- `PROTO_PLANT_ADV_SITE_KIND_OK` (compose.c): "the refusal of a stated `site_kind` on ADVANCE dropped (G2's
  refusal case)".
- `PROTO_PLANT_STAY_SERVES_COMMON` (finder.c): "`FD_SERVES_STAY` replaced by `FD_SERVES_COMMON` (every
  eligible state admitted through `generic`: emit_sweep, loud)".
- NOT A PLANT: `PROTO_TEXT_SERVES_STAY_LITERAL` (finder.c) builds rev 3's list exactly (OC-1); it moved 11 of
  30 smoke compiles.

## Checks

- `TMPDIR=$R/u1proto_notes/tmp bash tests/registry/limits_check.sh` (TMPDIR is set so the script's mktemp
  stays off /tmp): rc 0, "checks passed: 45, checks failed: 0". The 3a scan reached 74 constants, all
  dispositioned; 3c "every one of the 74 allowlist names was actually reached", so PCREC_STAY_SKIP_CAP is
  scanned and used. Full output: limits_check.out.
- `build/pcrec --list-limits`: IDENTICAL to base's (108 lines; ll_base.txt / ll_proto.txt).
- `gcc-16 -fsyntax-only -Wall -Wextra` with each plant define on the files it touches, plus PCREC_CAND_TRACE
  on emit_dfa.c and MF_TRACE on finder.c, compose.c and window_check.c: all OK, no warnings (plantchk.out,
  plantchk.sh). Syntax-only: no plant binary was built or run.
- arm_fixtures.c and d27_frame.c pass syntax-only; g2_gen.c has 0 errors.

## Smoke

`smoke.sh` runs 15 patterns x {default, `--engine=vm`} = 30 compiles. Each pattern is compiled by proto and
by base into `smoke/{proto,base}/pN_eng/x.c`, and the `.c`, `.h`, stderr and rc are compared. Patterns:
`.*=.*`, `\W+x`, `a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f`, `a(b|c)+d`, `[a-z]{3,10}`, `(?i)foo.*bar`, `x[^\n]*y`,
`a[\x41-\xff]*\n`, `a[\x40-\xff]*\n`, `foo[^\n]*bar`, `[^\n]*x`, `x[a-z]{2,40}y`, `(?:ab)+c`,
`[0-9]{4}-[a-z]*q`, `.*a.*b.*c`.
- DEFAULT build: TOTAL 30 compiles, 0 differ.
- Text-literal FD_SERVES_STAY build (OC-1): 11 differ (every default-engine pattern with a stay
  candidate).

## Skipped

- reach_equal.py `--born` and its rows_check.py section-M reader; finder_check.py `STAY_ROWS`; G2's new
  refusal cases are limited to the reference's rev 1 set, and G2 floors were not re-pinned or run. Not added:
  the stated-`site_kind` G2 case, the window-`walker` G2 case, the `walker` on the refusal table's ADVANCE
  CASEs and on `ADVANCE-empty-MISS` (all refused earlier anyway).
- No `walker` FIELD row in fields.def, and no doc, spec or CLAUDE.md hunks.
- arm_fixtures, G2 and d27_frame were not run. No trace build (PCREC_CAND_TRACE / MF_TRACE) was built or run,
  and no plant binary was built.
- N7 `.rxt` row not added. No sabotage anchors re-checked. `-fno-scan-edge` arm not smoked.
