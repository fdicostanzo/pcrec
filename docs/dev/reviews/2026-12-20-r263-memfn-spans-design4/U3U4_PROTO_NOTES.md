# U3/U4 prototype from spans_design.md rev 3 (r263 builder)

`$R` = /var/tmp/pcrec-claude/scratch/crit-memfn-spans-design4.

## Status

PHASE 1 (U3) BUILT: `$R/tproto/build/pcrec`, `$R/tproto/build/pcrec-harness` (no defines; `nice make -j2 CC=gcc-16`,
no warnings). Patch: `$R/tproto_notes/u3u4_text.patch` (diff -ruN vs `$R/base`, build* excluded; regenerated at the
end, so it also carries the PROTO_U4 hunks, all OFF by default).

Mechanics: the r262 reference patch (`$R/R/ref/r262_u3_text.patch`, rev 2's U3 built blind) applied cleanly to this
tree and is the starting point; rev 3's U3 changes were then built on top from the text (see Reference divergences).

READ FIRST (OC-16): built AS WRITTEN, rev 3's fields.def phase change (`count`, `result_decl`, `on_miss` read at
define) DECLINES EVERY FINDER ROW on any site that states one of them at define, because the finder rows'
`FD_SERVES_COMMON` (finder.c) has no entry for them (0 = serve nothing). Effect seen in smoke: the VM ATTEMPT seek
(a FIND site stating `on_miss`) moves from D1w's table walk to `pf_memchr` (the arm walk, no finder row) on
`a(b|c)+d`, `foo[^\n]*bar`, `x[a-z]{2,40}y`, `"[^"\n]*"`, `a[^\n]*b`, `ab{0,5}c` at `--engine=vm`, AND under
`--memfn=no-fd-scope-vmspan` (so the per-scope deny is NOT equal to BASE). The default engine did not move in smoke.
Repair candidate: `-DPROTO_OC_FD_SERVES_HOOKS` (MF_ANY for the three in FD_SERVES_COMMON), built at
`$R/tproto_notes/var/ocserves/`: every deny cell equals BASE again (smoke/ocserves.txt).

PHASE 2 (U4) DONE under `-DPROTO_U4` (OFF in build/), built by `tproto_notes/mkvar.sh u4 "-DPROTO_U4"` into
`$R/tproto_notes/var/u4/{pcrec,pcrec-harness}` (full separate BUILD_DIR `var/u4/bld`; build/ untouched). Controls,
each on top of PROTO_U4: `var/u4_U4_HAZARD`, `var/u4_PLANT_PAIR_NEVER`, `var/u4_PLANT_PAIRR_NEVER`,
`var/u4_PLANT_NAMED_IGNORED`, `var/u4_PLANT_REGIME_DROPPED`; and on top of OC-16's repair: `var/u4_oc`
(`-DPROTO_U4 -DPROTO_OC_FD_SERVES_HOOKS`), `var/u4_oc_hazard` (+ `-DPROTO_U4_HAZARD`). Phase-1 plant variants built:
`var/plant_{N_LIM_PLUS1,ART_FACTS_DROPPED,PCREC_INCLUDE_DROPPED,F62_HOOKS_IGNORED}`, `var/ocserves`.
Any other variant: `mkvar.sh NAME "DEFINES"`.

## Open choices (OC-n)

- OC-1 (from r262, CLOSED by rev 3) `n` at stride 1 only: "`n = stride == 1 ? bound : NULL`; r262 F70 OC-1" (The
  statement, THE BOUND). Built so.
- OC-2 (CLOSED by rev 3) the folded `end_back` spelling and parenthesized hooks (U3 KIT: "The arm FOLDS the stated
  `end_back` constant into its text ..."). Built so (r262's code kept).
- OC-3 / OC-12 (CLOSED by rev 3) "`count`, `result_decl`, `on_miss`, `note`, `moved` served 0, a belt the admission
  makes unreachable" (U3 KIT). The arm serves them 0 (r262's code kept); the admission now keeps such a site out of
  slot FIND (K-vmspan).
- OC-4 (CLOSED by rev 3) `MF_INC_STDLIB_H` and its includes_c.def row are booked (THE CROSS-HOOK RELATIONS). Built.
- OC-13 (CLOSED by rev 3) the prologue include line is named (U3 PCREC). Built; its comment re-worded to the text's.
- OC-14 (TEXT SILENT, KS2 "THE ADMISSION OF A SITE THAT STATES A COUNTER": "`fd_scope` takes the site and the DEFINE
  statement (`fd_scope(s, def)`, called from `fd_find`, which already holds `def`)") `fd_scope`'s other caller
  `fd_pres` holds no `def`. Chose: `fd_pres` passes NULL; a NULL statement makes K-vmspan NOT hold (nothing the
  admission could read). No effect: fd_pres reads FD_PRES only. A critic may prefer "NULL = nothing stated".
- OC-15 (TEXT SILENT, same section: "the scope predicate reads whether the site states `count`, ...") "states" read as
  the DEFINE hook non-NULL (`def->count` etc.), not a classify verdict. `count_by_caller` 0 is still required
  separately (the table's column).
- OC-16 (TEXT-VS-CODE; U3 KIT "fields.def's `count`, `result_decl`, `on_miss` read at define where stated"; KS2: "on
  an ADVANCE site they become read at define WHERE STATED (fields.def gains MF_PH_DEFINE for them, `fold`'s and
  `moved`'s existing ... shape)") fields.def's phase is PER FIELD, not per handoff: the change cannot be scoped to
  ADVANCE sites. Built literally (`MF_PH_DEFINE | MF_PH_USE` on the three). WHAT IT TOUCHED: the gate now reads the
  three at define on EVERY site, in every table walked at define. (a) The finder table: `FD_SERVES_COMMON` names none
  of the three, so a stated one DECLINES every fd row (its own comment: "A field missing here would DECLINE every
  finder row wherever it is stated"): the VM attempt seek (`on_miss` stated) loses D1w and walks to `pf_memchr`
  (Status; deny arm != BASE at `--engine=vm`). (b) Arms: the arm contracts already serve them for the USE re-check
  (some list only some: ofsskip 2 of 5 contracts name `on_miss`/`count`, precheck 1 of 3 `on_miss`), so an arm
  declining at use now declines at define; not separately observed. (c) The window contracts (window_*.c) name none
  of the three; not observed. Default kept LITERAL; repair candidate `PROTO_OC_FD_SERVES_HOOKS` (var `ocserves`).
  The text's claim "`--memfn=no-fd-scope-vmspan` byte-identical to BASE over the whole corpus" does not hold for the
  literal build at `--engine=vm`; it holds in smoke for the repair.
- OC-17 (TEXT SILENT) The S-caller stream row's ADVANCE basis (F68) is appended to `ren_stream[RS_CALLER]`'s basis
  string (window_ren.c). Whether a listing prints it (a dumps mover) was not checked.
- OC-U4-1 (TEXT SILENT, "THE REGIME FACT": "`KIT_COST_SPARSE_MAX` (a `plan_cost.def` row, PROVISIONAL until U4's
  Linux verdict)", no value) Chose 20,000 ppm (plan_cost.def `SPARSE_MAX`, PROVISIONAL): above the default prior's
  {'"', '\n'} mass (3,323 + 9,969 = 13,292 ppm, tests/findings/default_ppm.tsv), so the "`named` ignored" plant has a
  witness on qs, and below the default prior's {'@', ' '} (125,226). The uniform (NONE) mass of two bytes is 7,812, so
  "a threshold read from the uniform mass" would fire at this value (that plant was not built).
- OC-U4-2 (TEXT-VS-CODE, "THE NAMED-REGIME FACT": "set iff the answering chain holds a caller-named bundle, i.e.
  findings.c did NOT take its empty-chain `default` link") The two halves disagree in the code: a compile_driver compile
  ALWAYS resolves a chain ending in the built-in terminal (`PCREC_FIND_STOP_DEFAULT`, findings.h), so `chain->n == 0`
  (the empty-chain link) is reached only by a Ctx built outside compile_driver. Built first as "`n != 0`": the BLIND
  compile of qs then decided PAIR-r (smoke (a) FAILED: named was 1 with no `--analysis`). Rebuilt as the first half:
  `named` = some link's stop is not `PCREC_FIND_STOP_DEFAULT` (findings.c `find_derive_byte_rate_status`, field
  `PcrecFindRec.byte_rate_named`); pcrec copies it into `mf_akind.named` for the byte-rate kind only
  (memfn_sites.c `pcrec_memfn_analysis_build`, where pcrec builds the object). An explicit `--analysis default` would
  resolve via the store (STOP_STORE) and count as named; not tried.
- OC-U4-3 (TEXT SILENT) the composer branch's X "the term's set on a FIND site": a RUN term states no set, so no
  regime fact is computed for it (no RUN-to-set conversion).
- OC-U4-4 (BUILD CHOICE, "a layout step of the analysis object (`MF_ANALYSIS_LIST_V` or the kind's `version`, the
  build names which by grep)") `mf_akind.named` appended LAST, `MF_ANALYSIS_LIST_V` 1 -> 2. Grep: LIST_V's readers are
  memfn_sites.c (writes it) and formhash.c (writes it); no kit code checks it. The byte-rate kind's `version` is
  read by pcrec (`q->version == 1`, payload shape), so it was not used.
- OC-U4-5 (BRIEF ALLOWS) `find_pair_arm` is a STAND-IN that declines every site (a routed PAIR_SHOT decision on an
  E-stmt FIND site is refused, never rendered silently). `adv_pair_arm` reuses ofsskip.c's `ofs_pair_decl` +
  `ofs_pair_text` (frontiers declared 0 and raised to `at` = c by the leapfrog's own first lines: fresh at c; widths
  PAIR_LOOKAHEAD; `n` = N folded as adv_libc folds end_back; miss `cand_ = N`), contract = adv_libc's with EXIT two
  bytes; its art facts recorded (F61); adv-bound probes as adv_libc's (EXIT probe: the stop byte is one of the two).
- OC-U4-6 (TEXT-VS-CODE, interaction with OC-16) In the LITERAL build every finder row declines on a site stating
  `on_miss`/`count`/`result_decl` at define (OC-16), which includes the VM attempt seeks: the U4 HAZARD control
  (pair rows keyed FF_PAIR) moved only the 6 PAIR-r ADVANCE cells in my 208-cell set (no composer FIND site decided
  PAIR). On top of the repair (`var/u4_oc_hazard` vs `var/u4_oc`) the hazard MOVES 20 cells, 14 without `--analysis`
  (`[ab]c`, `(?:q|z)k`, `["']x` at vm; `.*[xy]`, `\w+[,;]`, `\d+[:.]` at the default engine), and 2 cells go rc 0 -> 1
  (`[ab]` at vm: "the memfn kit's text calls <string.h> functions the prologue did not include"). So the narrowing
  sweep's hazard control is partly BLIND on the literal build.
- OC-U4-7 (RECORD) the `MF_CLASS_V` step (PRES row indices shift: PAIR-r sits before R7w) is NOT taken; pcrec's one
  pres_row reader is the PCREC_CAND_TRACE `MFROUTED` record, which maps the index through `mf_finder_rows` (consistent
  by construction). `MF_FINDER_MAX` held (the build passed).

## Reference divergences

- K-vmspan: rev 3 adds the DEFINE-statement test (no `count`/`result_decl`/`on_miss`/`note`/`moved`); r262 read the
  site only. `fd_scope(s, def)` replaces `fd_scope(s)`; the row predicates take `def`.
- fields.def: `count`, `result_decl`, `on_miss` gain MF_PH_DEFINE (r262: untouched).
- Plants (13) `ART_FACTS_DROPPED`, (13b) `PCREC_INCLUDE_DROPPED`, (14) `F62_HOOKS_IGNORED` added; r262's
  `LEN_BEFORE_GUARD` (rev 3's dropped (11)) REMOVED.
- r262's `PROTO_U4_WINDOW_STOP` (SF_WINDOW_STOP on PAIR) REMOVED: rev 3 withdraws `SF_WINDOW_STOP` (F64); U4 is
  rebuilt under `PROTO_U4` (phase 2).
- The prologue line's comment names it U3's include writer (r262 called it an OC fix).
- `RS_CALLER`'s basis gains the ADVANCE reading (F68); r262 had no such hunk.
- memfn.h's MF_SITE_ABI comment names the 34 meaning step's second half (the three hooks read at define).
- The `adv_libc` art-facts code is r262's (it already recorded `MF_INC_STRING_H` + `mf_art_note_libc`); rev 3's F61
  states it, now behind plant (13).

## Plants

All OFF by default; build one with `$R/tproto_notes/mkvar.sh NAME "-DPROTO_PLANT_X"` (full separate BUILD_DIR
`var/NAME/bld`; binaries `var/NAME/pcrec`, `var/NAME/pcrec-harness`). All syntax-checked with -Wall -Wextra (clean).

| define | text plant (U3 bullet "PLANTS") | what it changes |
|---|---|---|
| PROTO_PLANT_D1_USE_KIND | (1) D1 put back on `use_kind` | finder.c ct_d1 uses `use_kind` |
| PROTO_PLANT_SCOPE_OFF | (2) `K-vmspan` dropped | fd_scope_rows[] loses K-vmspan |
| PROTO_PLANT_EXIT_IS_STAY | (3) `kit_pos_exit` returning STAY | kit_pos.c (binds find_facts and adv_libc) |
| PROTO_PLANT_VMSPAN_NO_WALKER | (4) `K-vmspan`'s walker term dropped | scope_k_vmspan stops reading `walker` |
| PROTO_PLANT_ARM_WALKED | (5) the routed-only slot dropped AND the arm's uses dropped | compose.c slot 0 for adv_libc + advfind.c uses emptied |
| PROTO_PLANT_ARM_NOUSES | (6) the arm's `peek` use dropped | advfind.c USE entry without `peek` |
| PROTO_PLANT_SCOPE_KEY_IGNORED | (7) the per-scope key not consulted | fd_scope ignores the rows' `opt` |
| PROTO_PLANT_NO_ENTRY_GUARD | (8) the entry guard dropped | `{` instead of `if (guard) {` |
| PROTO_PLANT_MISS_N | (9) the miss written `n` instead of `n - end_back` | advfind.c |
| PROTO_PLANT_END_BACK_IGNORED | (10) `end_back` ignored | advfind.c reads end_back as 0 |
| (none) | (11) DROPPED by the text (equivalent mutant) | r262's LEN_BEFORE_GUARD removed |
| PROTO_PLANT_N_LIM_PLUS1 | (12) `n` = `lim_ + 1` (pcrec) | emit_vm.c vm_n_of |
| PROTO_PLANT_ART_FACTS_DROPPED | (13) the art facts dropped from `adv_libc_arm` (F61) | advfind.c: no `includes |= STRING_H`, no `mf_art_note_libc` |
| PROTO_PLANT_PCREC_INCLUDE_DROPPED | (13b) pcrec's include line dropped, the facts kept | emit_dfa.c pcrec_emit_prologue |
| PROTO_PLANT_F62_HOOKS_IGNORED | (14) `K-vmspan`'s hook test dropped (F62) | finder.c states_no_counter_or_kept_hook returns 1 |
| PROTO_OC_FD_SERVES_HOOKS | (not a plant) OC-16's repair candidate | FD_SERVES_COMMON serves the three MF_ANY |

U4 (phase 2; each ON TOP OF `-DPROTO_U4`):

| define | brief item / text | what it changes |
|---|---|---|
| PROTO_U4 | U4 (OFF by default) | FF_PAIR_SHOT (+ ff_name, wf_wsearch -> PAIR, wf_support row PAIR_SHOT); RB_ADV_PAIR / RB_ST_PAIR keyed `REN_PICK(FF_PAIR_SHOT)`; SF_STOP_SPARSE (bit 20) in `mass_facts` on BOTH fd_find branches; PAIR-r before R7w (uses `use_kind_form`, nofact SF_REVERSE, deny `fd-pair-r`); `adv_pair_arm`, `find_pair_arm` (stand-in) in arm slot 1; plan_cost.def SPARSE_MAX; `mf_akind.named` + MF_ANALYSIS_LIST_V 2; pcrec's named bit (findings.c, memfn_sites.c). PAIR row unchanged |
| PROTO_U4_HAZARD | the pair rows keyed FF_PAIR | window_ren.c U4_PAIR_KEY |
| PROTO_PLANT_PAIR_NEVER | reach control: PAIR never holds | PAIR's facts gain SF_ONE_MEMBER (never with TWO_MEMBER) |
| PROTO_PLANT_PAIRR_NEVER | PAIR-r never holds | the same on PAIR-r |
| PROTO_PLANT_NAMED_IGNORED | "`named` ignored" | finder.c rate_named returns 1 |
| PROTO_PLANT_REGIME_DROPPED | the regime condition dropped | mass_facts sets SF_STOP_SPARSE always |

Not planted: "`SF_REVERSE` dropped from D1" (the text: UNBOUND until U6c).

## Smoke

Scripts: `$R/tproto_notes/smoke.sh PCREC OUTDIR` (17 patterns x {default, vm, features all, fa+vm}; proto vs BASE,
deny vs BASE, standalone compile of each mover). Artifacts under `$R/tproto_notes/smoke/`.
- `[^\n]*x --engine=vm` (smoke/p/x.c:204): `if ((rx_span_cursor) < (lim_)) { const void *q_ =
  memchr((subject) + (rx_span_cursor), 10, (lim_) - (rx_span_cursor)); ... }`; compiles STANDALONE
  (`gcc-16 -O1 -c`). With `--memfn=no-fd-scope-vmspan` (smoke/pd/): .c and .h byte-identical to
  `$R/base/build/pcrec`'s (smoke/b/; same basename x.c/x.h).
- Default engine: all 17 patterns identical to BASE at the default engine (4 cells rc 1 at BASE too), including
  `a(b|c)+d`, `.*=.*`, `\W+x`, `[a-z]{3,10}`; `(?>[^\n]*)x --features all` (the text's c-default witness) MOVES.
- smoke/default.txt (the default build): 25 mover cells, all compile standalone; 12 DENY-DIFF cells (OC-16).
  smoke/ocserves.txt (repair variant): 17 mover cells (every VM span with a one-byte EXIT, plus
  `(?>[^\n]*)x --features all`), 0 deny-diff.
- Answer identity (smoke/ans/): 11 mover patterns x {vm, vm + features all}, `pcrec-harness --harness=adv-bound
  --emit-main` (default build) vs BASE `--emit-main`, 15 subjects: 330 runs, 0 mismatches, 0 aborts.
- F62 (a VM span stating a kit-declared counter walks): NOT SHOWN: no pcrec site states `count` with
  `count_by_caller` 0, and no unit driver/G2 case was built.
- Phase-1 plants checked (smoke/plants/): (12) `n = lim_ + 1` under `--harness=adv-bound` on `[^\n]*x --engine=vm`:
  subjects "x" and "q\nx" abort (rc 134). (13) art facts dropped: `^[^:]*: --engine=vm` stamps `RX_MEMFN_LIBC "none"`
  and FAILS the standalone compile (3 other patterns had another memchr customer and pass). (13b) include line
  dropped: `[^\n]*` and `^[^:]*:` at vm fail pcrec's art-end assertion (rc 1). (14) built, no net here (G2 not built).

PHASE 2 (scripts: `smoke_u4.sh U4PCREC OUTDIR`, `ctl_u4.sh VARIANT OUTDIR` with `REF=` the reference compiler,
default var/u4; 26 patterns x 4 modes x {no analysis, analysis} = 208 cells):
- (a) qs = `"[^"\n]*"` at `--engine=vm`, no `--analysis`: var/u4's .c/.h byte-identical to phase-1 build/
  (smoke/u4/). (Before OC-U4-2's fix it was NOT: PAIR-r decided on the blind compile.)
- (b) with `-I $R/tproto/tests/findings/adversarial --analysis=onehot-e` (tests/findings/adversarial/onehot-e.rxt:
  "all mass on 'e', every other byte at the floor", so X = {'"', '\n'} has mass ~0-2 ppm << 20,000): PAIR-r
  DECIDES. Shown by the emitted text: the span loop becomes the PAIR_SHOT leapfrog (`ha_ <= hb_`, memchr on 10 and 34;
  smoke/u4/b/qs.c), text only `adv_pair_arm` writes and only RB_ADV_PAIR routes to, i.e. a decision keyed
  FF_PAIR_SHOT; compiles standalone. NOT shown: an MF_TRACE row count (no MF_TRACE build made).
- (c) var/u4_PLANT_NAMED_IGNORED, no `--analysis`: PAIR-r decides on qs (smoke/u4_named_ignored/); over the 208
  cells it moves exactly qs's 2 no-analysis cells (vm, vm+features all).
- Phase-1 vs U4 over the 208 cells (smoke/ctl_phase1_vs_u4.txt): 6 movers, ALL with `--analysis` (qs, `[^@ ]+@x`,
  `[^ab]*a` at vm/fav: two-byte EXITs); 0 without. REGIME_DROPPED: 6 movers, the same spans WITHOUT `--analysis`.
  PAIRR_NEVER: qs with `--analysis` = phase-1 bytes. PAIR_NEVER: 0 movers in my set (no window site PAIR decides found;
  rows.tsv's witness `x[Q%]y` does not reach PAIR on a plain compile here): its reach NOT shown by me.
- PAIR_SHOT answers (smoke/u4ans/): 4 patterns x {vm, vm+features all} compiled by var/u4's pcrec-harness with
  `--analysis=onehot-e --harness=adv-bound --emit-main` vs BASE, 13 subjects incl. 300-1,400-byte ones (the
  look-ahead doubling): 104 runs, 0 mismatches, 0 aborts.

## Skipped

- U1's K-stay, slot STAY, S192/S-step, `fd_admit`, the ask branch, FD_SERVES_STAY, MFSTAY, PCREC_STAY_SKIP_CAP (U1
  only; brief allows).
- Test sources: G2 (the ADVANCE LIBC family vs forms_oracle, the two new peek-refusal cases, the two-sided walker pin,
  the five counted-VM-span F62 cases), arm_fixtures.c, d27_frame.c, memfn_arm.py's MEMFN_CLASS row, rows.tsv,
  reach_equal `--born`: NOT built. So plants (4), (5), (6), (8)-(10), (14), whose nets are G2, have no in-tree net
  here. Existing fixture/G2 ADVANCE sites state no `walker`: `make test` would see them REFUSED.
- Docs/spec: cli.md/tuning.md `fd-d1` text, finder_history.md, CLAUDE.md file lines, registry, finder_check.py.
- U4 skipped (brief allows): V1-r, `kit_pos_cube`, RB_ADV_V1/`adv_v1_arm`, the V1 support row, `fd-v1-r`, the SWAR
  word-mask writer, `find_pair_arm`'s real text (stand-in), stream_support.tsv pins, the MF_CLASS_V step, F66's
  check, the "uniform mass" plant, the sign/ctz/frontier plants (G2-only), MF_TRACE counts.
