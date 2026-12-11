# CRITIC emit: p1code r220

## Findings

### EMIT-1 (CONFIRMED, maintenance, effort trivial, blast radius none at runtime)
`Job.region_placed` is now WRITE-ONLY. At SUBJECT_A its sole remaining occurrence besides the declaration
(src/core/internal.h:4379, comment ":4376-4378 written at all, and open now") is the store at
src/gen/memfn_targets.c:290 (`cx->job->region_open = cx->job->region_placed = true;`); the deleted early
return at BASE_A memfn_targets.c:230 was its only reader (repro: `grep -rn region_placed src cli lib tests`
in the review tree -> 2 hits, declaration + store; BASE_A tree -> 3 hits incl. :230). The requirement's own
site list (§3.8 "4 code sites + the field") names the field but not that P1 retires its last reader; the
r212 ruling says "Nothing else", so this is argued, not a defect of the ruled change: a field whose name
is the very stand-in ("has a region" for "has a level") that §3.8 calls the defect class stays available
to a future reader. Fix shape: drop `region_placed` (keep `region_open`, which the close and the attempt
end read) in the same commit, or a follow-up one-liner; no byte moves either way.

## PROBED-AND-HELD

PRODUCT of probes vs the cap: ~604 pcrec compiles of 800 (pairs count 2). 0 movers in every cell. All
outputs checked for rc=0 on both trees and for the `Pattern:` header of each cited file.
- (a) COMPOUND, region-less, admitted set: tests/compound/admitted.tsv's 36 byte + 37 utf8 patterns x
  {generic, -fno-memfn-simd} x `--features all`, SIMD-off also under `--part-layout=*:inline` (byte) and
  `*:shared` (utf8) = 146 pairs, 146 IDENT, 146 `COMPOUND "split"`, 0 with any LIBC stamp != none.
- (a) COMPOUND hunt for a part carrying MF_INC_STRING_H at armv8-a (`--features all`, auto/dfa/vm):
  57 hand shapes aimed at a kit memchr/memcmp in a part (shared required runs `^afoobarbaz|bfoobarbaz$`,
  self-loop states in F `^a[^x]*xyz|q$`, long literal Q tails, \G shapes, rev-end tails) = 57 pairs, all
  IDENT; every split artifact's `_F_`/`_Q_`/shell MEMFN_LIBC read "none" and no part held memcpy/memcmp/memchr.
  Minimum witness reached: a part with `#include <string.h>` of PCREC's own (e.g. `^abc|xyzzyfoobar$`,
  part Q line 256) next to the shell's (line 26) - a pre-existing duplicate on BOTH trees, not a kit fact.
  Why unreached (read): the split row's parts are F (P bounded to one attempt; the presence pre-check is
  declined by the `one-attempt` row, emit_dfa.c:11735 / req_route_one_attempt :9644) and Q (A5: rev-end
  seeded, compound.c:285); the kit's include bits are set only at RENDER/use time (precheck.c:371
  precheck_use, pffind.c:292 pf_memchr_use, ofsskip.c:340, window_find.c:83/110, runcmp.c:371-502), so a
  part's `PcrecPartFacts.includes` (compile.c:3973) is nonzero only with kit libc text in the part. The
  requirement's "duplicate <string.h> at the shell's mark" remains a latent mover for a FUTURE row/part
  shape (e.g. an unanchored Q after B5); not reachable at SUBJECT_A.
- (b) `--emit-main` and `--trace --engine=vm`: 6 patterns (literal, captures, compound, class-run,
  caseless, email) x 5 targets x 2 modes = 60 pairs, 60 IDENT. At x86-64-v3 the trace `<stdio.h>` is
  hoisted to the mark (held path, unchanged code); at armv8-a it stays plain at line 51 (nothing held).
- (c) multi-target .rxt (emit/rc/src/multi.rxt: 12 targets, 5 blocks, configs mixing x86-64-v3,
  x86-64, armv8-a, generic, SIMD-off in alternating order so a region target precedes a region-less one in
  the same invocation): byte, and `-e utf8 --emit-main` = 24 artifacts x 2 trees, `diff -r` IDENT.
- (d) utf8 vs byte: covered inside (a) (37 utf8 admitted at generic and SIMD-off) and (c).
Identity proof, read against SUBJECT_A code:
- "held is empty whenever region_placed is false": HOLDS. The mark and the open have one caller pair,
  adjacent and unconditional (emit_dfa.c:18164-18165); `region_placed` and `region_open` are set only in
  pcrec_emit_target_open, which opens exactly when the target has a region (memfn_targets.c:286-291), so
  for every non-part artifact region_placed <=> target_has_region. A line is held only when region_open,
  or in a part whose target has a region (:274-283); a part shares its shell's target. A part carries no
  mark, so target_headers_render returns before calling the writer (memfn_stamps.c:340-343).
- (i) level bits only at region targets: HOLDS at the base (only x86 levels exist; window_vform.c:118
  sets LV_X86_W32's include unconditionally but only inside an x86 level render).
- (ii) shell art <string.h> refusal at memfn_sites.c:1125: on every path that produces output (the
  finishing pass, compile.c:3673, is the only route and calls pcrec_memfn_art_end unconditionally at
  memfn_stamps.c:461). NOTE the ORDER: target_headers_render runs FIRST (memfn_stamps.c:414), so on a
  would-be-refused art the subject writes its line and then refuses - same refusal, no output, no mover.
  `string_h` true implies the prologue line was written into csb (emit_dfa.c:18149-18157, `c` is
  &job->csb), plain (region not yet open), at a line start, ahead of the mark: has_line drops it.
- Length decisions: the rendered text takes over the mark's guarded record (memfn_stamps.c:384-388), so
  even a future mover there cannot move a size-ladder rung.

## End
CRITIC COMPLETE
