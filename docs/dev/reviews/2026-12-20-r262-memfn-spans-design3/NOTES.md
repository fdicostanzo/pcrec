# U3 prototype built from the text (spans_design rev 2), r262 builder

## Status

DONE. Items 1-6 are built. The skips are listed under Skipped. `build/pcrec` and `build/pcrec-harness` (default: no
plant define) were built with `nice make -j2 CC=gcc-16`, with no warnings. The patch is `u3_text.patch` (16 files,
diff -ruN vs `$R/base`, excluding build*).
- KIT: memfn.h: MF_SITE_ABI 34; enum `mf_walker` {UNSTATED, DFA_STAY, DFA_EDGE, VM_SPAN, __COUNT};
  `mf_site.walker` LAST; `mf_walker_name`; MF_INC_STDLIB_H. compose.c: `walker_name[]`, `walker_check` in `site_check`,
  arm table `slot` column (`arm_slot`, adv_libc_arm in slot 1), lever `adv-bound`. window_check.c `wf_old_fields`
  refuses `walker`. finder.c: SF_REVERSE (bit 19); `use_kind_form`; D1 uses it, plus nofact SF_REVERSE;
  `find_facts`' ADVANCE branch over `kit_pos_exit`; KS2 as `fd_scope_rows[]` (K-find, K-pres, K-vmspan with opt
  `fd-scope-vmspan`) returning a slot SET. kit_pos.c `kit_pos_exit`. window_ren.c: `RB_ADV_LIBC` first, every
  `RB_ST_*` row conjoined `handoff != ADVANCE` (RB_ST_BACK gains a predicate). NEW memfn/src/advfind.c holds
  `adv_libc_arm` (form text, contract, lever probes). options.def gains the row `fd-scope-vmspan`. includes_c.def gains
  the row MF_INC_STDLIB_H. kit.h holds the externs/decls and KIT_LEVER_ADV_BOUND.
- PCREC: PcrecAdvance gains `walker`, `n`, `end_back` (memfn_sites.h). `pcrec_memfn_advance_site` copies `walker`,
  `end_back` and the hook `n`. stay_advance states DFA_STAY, edge_advance DFA_EDGE, and vm_span_advance VM_SPAN with
  `n` = bound (stride 1 only, OC-1) and `end_back` 0. Lever `--harness=adv-bound` (harness_levers.def, internal.h,
  wired in memfn_sites.c beside `mfind`). emit_dfa.c `pcrec_emit_prologue` gains a <string.h> customer (OC-13: NOT
  in the text; required).
- Plant builds: `make CC=gcc-16 BUILD_DIR=build-X CFLAGS="-O2 -g -DPROTO_PLANT_X"`. Every plant define and
  PROTO_U4_WINDOW_STOP was syntax-checked with -Wall -Wextra (clean). N_LIM_PLUS1 and D1_USE_KIND were built in full
  and checked (see Smoke). Those builds predated the OC-13 fix and were deleted.

## Open choices (OC-n)

- OC-1 (TEXT VS ITSELF) U3 PCREC says "`vm_span_advance` states `n` = its `bound`", and "The statement / THE BOUND"
  says "EDGE, VMSTRIDE, and every builder before its event, state no `n`/`floor`". `vm_span_advance` is the ONE builder
  of both VMSPAN and VMSTRIDE (emit_vm.c `vm_emit_span_scan`, `stride == 1 ? DELEG_VMSPAN : DELEG_VMSTRIDE`). Chose:
  `.n = stride == 1 ? bound : NULL`. This makes no byte difference either way (K-vmspan requires nterm 1).
- OC-2 (TEXT SILENT, spelling) "The forms" LIBC row writes `c + end_back < n`, `n - end_back - c` and `n - end_back`
  symbolically. The arm folds the stated constant: end_back 0 gives `(c) < (n)`, `(n) - (c)`, miss `(n)`; end_back 1
  gives `(c) + 1 < (n)`, `(n) - 1 - (c)`, miss `(n) - 1`. Every hook is pasted parenthesized (so it serves every
  class). The text is laid out over 4 lines at `indent`, and the local is named `q_` as the table names it. Output:
  `if ((rx_span_cursor) < (lim_)) { const void *q_ = memchr((subject) + (rx_span_cursor), 10, (lim_) -
  (rx_span_cursor)); (rx_span_cursor) = q_ ? (size_t)((const unsigned char *)q_ - (subject)) : (lim_); }`.
- OC-3 (TEXT SILENT) The arm's `count` hook. U3 KIT lists "serves ... `count_by_caller` 0", and "The statement" says a
  kit-declared counter (hook `count`, cbc 0) "is legal on every ADVANCE site". The LIBC form keeps no count, so a stated
  `count` would be silently dropped. Chose: `[FLD_count] = 0` (a stated count DECLINES the arm, R2). In that case D1
  decides and the routed arm declines, so the site is REFUSED rather than walked (the select_arm routed rule). No
  pcrec site states this today. A critic should ask whether D1's scope or K-vmspan must exclude a stated `count`.
- OC-4 (TEXT-VS-CODE) The `adv-bound` lever puts "`<stdlib.h>` in the arm's `includes`", but the kit has NO include bit
  for stdlib (memfn.h's MF_INC_* has string.h plus the three level headers). Added `MF_INC_STDLIB_H (1u << 4)` and its
  includes_c.def row (targets.check still passes in the build). This is a kit seam addition the text does not book.
  It is set on the art only under the lever.
- OC-5 (TEXT SILENT) The EXIT probe ("`more` is false iff the form stopped at the bound, else the byte at the stop is
  in X") is spelled `if (!(more) != !(c + end_back < n) || ((more) && s[c] != e)) abort();`. The ENTRY probe casts
  `peek` to unsigned char before comparing it with `((const unsigned char *)(s))[c]`. Both are written only by
  adv_libc (the only ADVANCE form at U3).
- OC-6 (TEXT SILENT) `arm.tests` for adv_libc: ARM_TESTS_UNSTATED (kit.h: "a row that renders no FIND states
  UNSTATED"; the op is SKIP).
- OC-7 (PLACEMENT) `walker_check` sits in site_check right after "ADVANCE has no miss to give an empty range" (the last
  vocabulary/handoff/`empty` check). It therefore runs BEFORE the guard_by_caller, presence, window and proof checks.
  The stated-`site_kind`-on-ADVANCE refusal is inside walker_check.
- OC-8 MF_SITE_ABI is set straight to 34 (32 = layout `walker`, 34 = U3's meaning). U2's 33 (DFA_SEED) is not built,
  so the enum has no DFA_SEED/PRIME (each "lands with its first reader").
- OC-9 (TEXT SILENT) KS2's "predicate over stated facts" is a function-pointer column (scope_k_find/pres/vmspan).
  K-vmspan also requires `op == SKIP && handoff == ADVANCE` (the table's "SKIP/ADVANCE"). The deny is read per row
  with `kit_opt_denied(s->opts, opt)`. K-stay and slot STAY are not built, so fd_scope's set has FIND/PRES bits only.
- OC-10 (TEXT SILENT) "SF_REVERSE (`s->reverse`), set for both askers": it is set in fd_find before the st/!st split.
  For the E-find asker that is the WINDOW site's `reverse`, never the stop's direction. No D1 decision moved in smoke.
- OC-11 (TEXT SILENT) find_facts' ADVANCE branch reads `term[0].set` without checking `kind == MF_T_SET`. Every ADVANCE
  builder states SET terms. K-vmspan does not check the term kind either. adv_libc_applies does.
- OC-12 (TEXT SILENT) The arm USES `s`/`n` at DEFINE|USE and cursor/more/peek/step at USE, as listed. `lo`, `floor`,
  `miss`, `result`, `member`, `table_ref`, `step` and `count_start` are served MF_ANY (not read). `result_decl`,
  `on_miss`, `note` and `moved` are served 0 (pf_memchr's convention: dropped if stated).
- OC-13 (TEXT GAP, a crash) The text's U3 PCREC list does not cover the prologue's `<string.h>` decision. The VM
  writes its body BEFORE `pcrec_emit_prologue`, which decides `need_string_h` from its own customers (DFA prefilter,
  pre-check, vars, litrun memcmp). Built as written, any VM artifact whose only memchr is the new span form FAILED THE
  COMPILE: "internal error: the memfn kit's text calls <string.h> functions the prologue did not include"
  (`pcrec_memfn_art_end`). This happened for `[^\n]*`, `(a|b)[^\n]*`, `[^,]*`, `[^\n]+$` and `^[^:]*:` at
  `--engine=vm`. Fixed in pcrec with one line in `pcrec_emit_prologue`:
  `if (pcrec_memfn_art_includes(cx) & MF_INC_STRING_H) need_string_h = true;`. This adds an `#include <string.h>` line
  to such artifacts and moves no deny-arm byte. The DFA path writes its prologue before the body (not reached at U3:
  no DFA site is in scope). U5's STAY form will meet the same ordering on the DFA path, where this fix cannot see a
  later art. The design should name the include as a pcrec hunk.
- OC-14 (RECORD) `fd-d1` on an ADVANCE site: D1 denied leaves D1w/PAIR/R7w, which decline by R1 on `site_kind`, so the
  result is FD_NO_ROW and the walk, as the text says ("the walk on ADVANCE sites"). This was not exercised beyond
  reading the code.
- OC-15 (RECORD, U4) Under PROTO_U4_WINDOW_STOP, SF_WINDOW_STOP is bit 20 and is set in fd_find when `st` is non-NULL.
  PAIR's facts gain it and nofact SF_REVERSE. No U4 renderer, row, regime fact or kit_pos_cube was added. Only a
  syntax check was run; the coordinator builds it.

## Plants

Build each with `CFLAGS="-O2 -g -DPROTO_PLANT_<NAME>"` in its own BUILD_DIR.

| define | text plant | what it changes |
|---|---|---|
| PROTO_PLANT_D1_USE_KIND | D1 put back on `use_kind` | ct_d1's uses = use_kind (finder.c). CHECKED: `[^\n]*x --engine=vm` byte-identical to BASE (mover vanishes) |
| PROTO_PLANT_SCOPE_OFF | K-vmspan dropped | fd_scope_rows[] loses K-vmspan |
| PROTO_PLANT_VMSPAN_NO_WALKER | K-vmspan's walker term dropped | scope_k_vmspan stops reading `walker` (G2-only net, per text) |
| PROTO_PLANT_EXIT_IS_STAY | kit_pos_exit returning STAY | kit_pos.c, so it binds both find_facts and adv_libc's exit_byte |
| PROTO_PLANT_ARM_WALKED | routed-only slot dropped AND arm uses dropped | arm_slot_col 0 for adv_libc (walked after generic) + its uses become empty |
| PROTO_PLANT_ARM_NOUSES | arm `peek` use dropped | adv_libc USE entry without `peek` |
| PROTO_PLANT_SCOPE_KEY_IGNORED | per-scope key not consulted | fd_scope ignores the rows' opt |
| PROTO_PLANT_NO_ENTRY_GUARD | entry guard dropped | `{ ... }` instead of `if (guard) { ... }` |
| PROTO_PLANT_MISS_N | miss written `n` | miss `(n)` instead of `(n) - end_back` (identical at end_back 0) |
| PROTO_PLANT_END_BACK_IGNORED | end_back ignored | the arm reads end_back as 0 |
| PROTO_PLANT_LEN_BEFORE_GUARD | `n - end_back - c` before the guard | `{ size_t l_ = N - (c); if (guard) { memchr(..., l_) ... } }` |
| PROTO_PLANT_N_LIM_PLUS1 | `n` = `lim_ + 1` (pcrec) | emit_vm.c vm_n_of states `bound + 1`. CHECKED: with `--harness=adv-bound` on `[^\n]*x --engine=vm`, subjects "x" and "q\nx" abort (rc 134); the default build with the lever aborts on none |
| PROTO_U4_WINDOW_STOP | (item 6, not a plant) | SF_WINDOW_STOP + PAIR narrowing, OFF by default |

Not planted: "`SF_REVERSE` dropped from D1" (the text marks it UNBOUND until U6c; not in the brief's list).

## Smoke

Proto vs `$R/base/build/pcrec`, comparing .c and .h output written under identical names. Artifacts are under
tproto_notes/smoke/.
- `-p rx --engine=vm --pattern '[^\n]*x'`: the span loop renders `if ((rx_span_cursor) < (lim_)) { const void *q_ =
  memchr((subject) + (rx_span_cursor), 10, (lim_) - (rx_span_cursor)); ... }` (smoke/x.c lines 203-206).
- The same with `--memfn=no-fd-scope-vmspan` is BYTE-IDENTICAL to BASE (.c and .h).
- Default engine unchanged: `a(b|c)+d`, `.*=.*`, `\W+x`, `foo[^\n]*bar`, `[a-z]{3,10}`, `x[a-z]{2,40}y` are all
  identical to BASE.
- Wider smoke over 17 patterns x {default, vm, features all, features all + vm} = 68 cells: 24 movers (every VM-engine
  span with a one-byte exit, plus `(?>[^\n]*)x --features all` at the default engine), 0 rc differences, and 0
  deny-arm differences (the `--memfn=no-fd-scope-vmspan` output equals BASE in every cell).
- Answer identity: 12 mover patterns x {vm, features all} compiled `--emit-main` by pcrec-harness with
  `--harness=adv-bound`, vs BASE, over 14 subjects: 322 runs, 0 mismatches, 0 aborts.
- Before the OC-13 fix, 5 of 5 VM patterns with no other memchr customer failed the compile (internal error).

## Skipped

- U1's K-stay, slot STAY, the S192/S-step rows, `fd_admit`, the ask branch, the STEP-define refusal, FD_SERVES_STAY,
  MFSTAY, `pick_skip_states` ordering, PCREC_STAY_SKIP_CAP and the scanedge ride-along. All are U1-only per the brief.
- The test sources: tests/memfn/arm_fixtures.c, memfn/tests/g2/g2_gen.c and tests/memfn/d27_frame/d27_frame.c were NOT
  edited. Their ADVANCE sites state no `walker`, so `make test`'s fixtures/G2 will see them REFUSED. G2's ADVANCE LIBC
  family against forms_oracle and its plant witnesses (the G2-only plants: VMSPAN_NO_WALKER, ARM_* restated cases,
  NO_ENTRY_GUARD, MISS_N, END_BACK_IGNORED, LEN_BEFORE_GUARD) are therefore not built; those plants have no in-tree net
  here.
- Docs/spec: fields.def `floor`/`n` docs, cli.md/tuning.md `fd-d1` text, finder_history.md, CLAUDE.md file lines,
  registry floors, rows.tsv, reach_equal `--born`, finder_check.py and MF_TRACE record changes.
- `mf_finder_rows`' listing has no scope-table output (KS2 rows are not listed).
- No full corpus sweep or `make test` was run (not allowed). Plant builds other than the two checked were compiled for
  syntax only.
