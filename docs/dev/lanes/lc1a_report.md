# lc1a report: R-55 unit LC-1a (the widened presence entry, `MF_SITE_ABI` 31)

Lane lc1a (opus), 2026-12-19. Branch lane/lc1a, cut from the kit branch lane/memfn-lc0 at base B = 9a57d395d (LC-0
and its r255 fixes). Design of record: docs/design/memfn/landctx_design.md rev 3.1, "The statement" and the LC-1a
row of "Units". Site list: flipcand_arch.md's S24 addendum (LC-1a row, 10 sites). Rulings file:
docs/dev/lanes/lc1a_rulings.md (R1 applied). Box: the Mac (aarch64, gcc-16). Evidence scratch:
/var/tmp/pcrec-claude/scratch/lc1a/ (not committed).

## Summary

@@SUMMARY@@

PREMISE TEST (at B = 9a57d395d; every premise HOLDS):
- `git show 9a57d395d:memfn/include/memfn.h | grep -n '#define MF_SITE_ABI'` -> 39 `#define MF_SITE_ABI 30`.
- `git show 9a57d395d:memfn/src/compose.c | grep -n 'w->start != 0\|w->len < 2 || w->len > MF_WSPAN_POS'` ->
  604 `if (w->start != 0)`, 606 `if (w->len < 2 || w->len > MF_WSPAN_POS)` (both in `pres_run_check`).
- `git show 9a57d395d:memfn/src/window_check.c | sed -n 22,34p | grep -c 'omin\|member_order'` -> 0:
  `wf_old_fields` checks neither.
- `git show 9a57d395d:memfn/src/presence.c | grep -n 'MF_MAX_BACK ? w : 0'` -> 128, 132 (`kit_pres_ctx`, both
  arms).
- pcrec zero-initializes `mf_pred`: `src/gen/memfn_sites.c` 498 `mf_site *s = pcrec_arena_alloc(&cx->arena,
  sizeof *s);` and 514 `return pcrec_arena_alloc(&cx->arena, (size_t)n * sizeof(mf_pred));`, with
  `src/core/internal.h` 491 `void *pcrec_arena_alloc(Arena *a, size_t sz);   /* zeroed, 16-aligned */`; `grep -rnE
  '\bmf_(site|pred)\s+[a-z_]+(\[[^]]*\])?\s*(;|=)' src cli lib` -> no stack-declared site or predicate. The kit's
  own builders (formhash.c `fh_work` by `calloc`, window_parts.c `wf_part_site` by `memset`) zero too.

## What changed

@@CHANGED@@

## Byte identity

@@BYTES@@

## Refusals and G2

@@G2@@

## MF_SITE_ABI readers

@@ABI@@

## Plants and mech

@@MECH@@

## Linux legs for main

@@LINUX@@

## Charter vs committed

@@CHARTER@@

## STATE AT HANDOFF

@@STATE@@
