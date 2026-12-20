# lc1afix — review r256's FIX-NOW items on R-55 LC-1a

Lane lc1afix (opus), branch `lane/lc1afix`, cut from `lane/lc1a` at 9ace1f22d. Mac (aarch64), gcc-16.
Charter: the r256 manager's ruling (docs/dev/reviews/2026-12-19-r256-memfn-lc1a.md, read from worktrees/memfn-r51),
findings F1-F5 and F9-F11. NOT this lane's: F6 (LC-1b), F7/F12 (main), F8, F13.

## Summary

- PREMISE TEST at 9ace1f22d (repro sources copied to scratch `repro/`, built with ASan+UBSan against the base build):
  drv2 `start -5` (start -5 len 2) and `start -20` (start -20 len 4), each with a derived run part: `AddressSanitizer:
  BUS ... kit_pos.c:28 in pcrec_mf_kit_pos_shape`, i.e. mf_define/mf_ask FAULT; the review records mf_pres_ports
  refusing the same sites (presence.c checks first). drv3 at the base: `W preds[0].ctx_exact 1 ... emit=OK` (a window
  site's `preds[0].ctx_exact = 1` ADMITTED), `preds[0].span_class PRESENCE ... emit=OK`. Both premises HOLD.
- F1 (a): `window_route` (compose.c) runs `kit_presence_check` after `wf_parts_check` and BEFORE `wf_parts_prepare`,
  on mf_define, mf_ask and mf_emit alike: the whole presence check, not only the run's bounds, because the parts'
  preparation also reads every member's own term (`kit_pres_picks` -> `kit_pres_member_term`, term[nterm - 1]) and a
  member's `nterm` is bounded only by the same check (see "Entry-point order").
  F1 (b): `kit_pres_ctx` fills no set where w > the run span's `len`; `kit_pres_run_span` returns NO VIEW (all zero:
  `len` 0, `set` NULL) where w > `len`, never a wrapped length. presence.c's comment rewritten to say both.
- F1 rows: G2-P's ctx table gains two DERIVED rows (start -5 len 2: L < 0; start -20 len 4: deeper than MF_MAX_BACK
  with -start > len), each driven through mf_pres_ports, mf_ask, mf_define and mf_emit in fresh arts. Mech S4664
  plants the order (the window_route call disabled; site_check's later call stays). New reach token
  REACH-G2P-CTX-DERIVED.
- F3: `wf_old_fields` refuses on a window site a `preds[]` entry's `ctx_exact` or `span_class` PRESENCE, and the
  site-level `npspan`/`pspans`, `head_max`, `pres_proof`; G2-W's control block gains one row each (8 cases, equality
  8). Mech S4665 plants the `preds[]` clause dropped (reach token REACH-G2W-CTX-PREDS).
- F2, F11: re-wordings. F4: `refused` counted on the pass; `CTX_TABLE="cases:33 admitted:8 refused:25"`. F5: anchored
  token. F9: `_Static_assert(MF_MAX_BACK <= 8, ...)`. F10: the precondition comment.
- No pcrec byte moves; no `MF_SITE_ABI` move (still 31). Validation: see the sections below (all Mac legs run).

## Fixes by finding

OWED-FILL

## Entry-point order

Every public entry in memfn/include/memfn.h taking an `mf_site` (grep `const mf_site *` in the header: mf_define,
mf_rows_need, mf_ask, mf_emit, mf_wdecide, mf_pres_ports), the first reader of the PRESENCE statement on each path,
and where the refusal sits at the tip. "Recognizer" = `kit_pres_run`, which reads only the last entry's `nalt` and
`nterm` (no position, no term, no set).

| entry | path | first presence reader | presence refusal at the tip | before? |
|---|---|---|---|---|
| mf_define | define_sel -> window_route | `wf_parts_check` -> recognizer; then `wf_parts_prepare` -> run_part_terms -> fd_pres_run -> fd_pres -> kit_pres_picks (members' own terms via kit_pres_member_term; the run's own view via kit_pres_run_span) | window_route: `kit_presence_check` after wf_parts_check, before wf_parts_prepare (NEW, r256 F1); again in site_check before select_arm/kit_class/fd_pres/pres_layout_check | yes (base: NO, site_check only, after the reader) |
| mf_emit | define_sel(DEFINE\|USE) -> as mf_define | as mf_define | as mf_define | yes (base: NO) |
| mf_ask | ask_sel -> window_route | as mf_define; the presence ask (npspan, no preds) reads fd_pres after site_check; MF_TRACE's ASK record calls fd_pres only on rc 0 | as mf_define | yes (base: NO) |
| mf_pres_ports | presence.c | fd_pres_run -> kit_pres_picks | `kit_presence_check` first (with the abi and op tests), unchanged | yes (base: yes) |
| mf_wdecide | window_ask.c (window sites only: `nalt`) | none: the window decision reads no `pspans`, `preds[]` presence fact, `head_max` or `pres_proof` | `wf_check` -> `wf_old_fields` (NONE: wf_check(site, 0); framed: framed_refused -> wf_check(site, 1)) refuses each stated (NEW, r256 F3) | n/a (no reader); base: silently dropped |
| mf_rows_need | compose.c | none: kit_last_stated and wf_stated_offsets read `alts` and `pred.term` only | none needed (pure sizing, refuses nothing) | n/a |

Internal callers: formhash.c reaches the kit only through mf_emit (rows above). Beyond the run's bounds the full check
also closes a MEMBER reader the review did not name: on the base, a derived-part site with a member of `nterm` 200
reached kit_pres_picks' `term[nterm - 1]` (term[199] of a 32-entry array) before site_check's refusal; drv2 "D member
nterm 200, derived" read clean memory by luck (no ASan report) and refused by the right rule afterwards, so no G2 row
can tell the orders apart there; at the tip the refusal precedes it on every entry.

## Plant census

OWED-FILL

## Detection

OWED-FILL

## Byte identity

OWED-FILL

## Linux legs for main

OWED-FILL

## Charter vs committed

OWED-FILL

## STATE AT HANDOFF

OWED-FILL
