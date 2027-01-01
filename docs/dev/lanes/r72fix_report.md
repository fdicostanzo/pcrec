# r72fix report: review r454's rulings applied to R-72 (the rotated walk's default as ONE file-scope macro)

Lane r72fix (opus), branch `lane/memfn-r72`, worktree `worktrees/r72`, from the stopped r72 lane's tip 1583ba3c0.
Charter: `r72_rulings.md` R-1 (main's rulings on review r454, `docs/dev/reviews/2027-01-01-r454-walk-default.md`
at origin/lane/r454-review 54579c0df); R-0 still binds. Evidence: `r72fix_evidence/`.

## What changed (F-id -> commit -> proof)

| id | ruling | commit | proof |
|---|---|---|---|
| F1 | ONE file-scope macro in the `<UP>_MF<h>_` family, two arms, used once; no routing_shape exception; forced/denied macro-free | 4f6da31d7 | routing_shape clean; stamps/simdfloor below; §5; G2; objcheck |
| abi | 122 -> 124 (main's number), every reader by grep | 4f6da31d7 (+ changelog 135fbaa48, pins below) | 8 readers, listed below |
| F2 | one clause, tuning.md §2.66¶3 | 135fbaa48 | the cap input `cap.pat`: default drops the walk, deny keeps it (measured, 209 bytes a walk) |
| F3 | registry.md §6¶8a: two `pair` rows | 135fbaa48 | text |
| F4 | the note says a new timing is owed first and the LIMIT (the check reads our text) | 4f6da31d7 (pffind.c, §5 header), 135fbaa48 (tuning §2.66¶2, S6074) | text |
| F5 | the hint's reason is gcc's LAYOUT (R-70's loop after the `ret`), clang gets D258's figures | 4f6da31d7 (pffind.c), 135fbaa48 (tuning §2.66¶2, S6074 header, options.def, S6033) | `git grep 'clang loses\|call path'` over memfn, src, tests, docs/spec: 0 |
| F6 | stale "OFF by default" and arm claims | 135fbaa48 | S6032, S6034, S6073, S6076, S68, NOTES.md MF_SITE_ABI 32, memfn.h |
| F7 | G2 reads the plain line too | 4f6da31d7 | G2 WALKROT reads both arms whole and in order |
| F8 | `gcc -E -P` check, both arms, over §5's patterns | 4f6da31d7 | §5: 4 walk witnesses, both equalities hold |
| F9 | the two cited reports land | 135fbaa48 | `r70why_report.md` (origin/lane/memfn-r70why 22ad231cc), `r71c_report.md` (origin/lane/memfn-r71c ce20a6edb), the files as on those branches |

**The form (F1).** `memfn/src/pffind.c`: `pf_walk_define` (the pf_walk rows' define, file scope) writes, where the site
takes both loops (hit stream, end_back 0, `walk-rotated` unset):

    #if defined(__GNUC__) && !defined(__clang__)
    #define RX_MF<h>_PFWALK(S, N, LO, T) if (__builtin_expect(LO < N && !T[S[LO]], 1)) do LO++; while (LO < N && !T[S[LO]]);
    #else
    #define RX_MF<h>_PFWALK(S, N, LO, T) while (LO < N && !T[S[LO]]) LO++;
    #endif

ahead of the search function, and `pf_walk_use` writes its one use in place of the loop:
`        RX_MF<h>_PFWALK(subject, subject_length, landmark_position, rx_landmark_bytes)` (no `;`: the body is the loop whole,
as the window walk's `<UP>_MF<h>_WV`). The name is `art->up` + `_MF<h>_PFWALK`: the kit's macro family (walk_vector.md
§0.1), the row's name; it avoids `_MF<h>_W<letter>`, which routing_shape's WALKDEF and the facts check read as the window
walk's. Both loops are written by ONE writer, `pf_walk_loop`: the forced and denied lines over the site's texts, the
macro's arms over its parameters, so the three texts cannot drift apart and the sabotage anchors S68, S6073, S6074 and
S6033 kept their bytes (m6read_check_sab_anchors.py: 2745 rows, all anchors resolve). A define with no file-scope sink
is refused (kit_sink_ok); pcrec's one hit-stream site (LMHIT) is defined through `find_define` with the file sink.
Forced: the rotated line alone in the body, no macro. Denied: the plain line alone, no macro.

**The texts, preprocessed.** `gcc-16 -E -P` of the default equals that of the forced text byte for byte, and with
`-D__clang__` equals that of the deny (the use expands token for token). So gcc's object code is the forced arm's.

**abi 124: the readers, found by grep of 122 (8).** `src/gen/emit_dfa.c` PCREC_ARTIFACT_ABI; `tests/codegen/
run_codegen_tests.sh` ABI_EXPECT; `docs/spec/match_api.md` §1's guard block (three lines: `!= 124`, `(abi 124)`,
`PCREC_RX_ABI_H 124`), §6's `rx_info` table row and §6¶17's sentence; `tests/mech/sabotages/S693_abi_not_bumped.sh`
(BEFORE 124, AFTER 122); plus the new `docs/dev/history/abi_changelog.md` entry (which states 6¶17's every-macro rule).
The gate's pins: `tests/codegen/run_recursion_identity.sh` (B) FILEPIN and (A) ABASEPIN self-pinned to 135fbaa48, the
lane's last src commit (options.def's doc string and memfn.h's comment moved there; the emitter's bytes at 4f6da31d7);
the landing re-pins both to its merge. 123 is K290's and lands first: at that landing the readers above move 123 -> 124
only in the changelog's order (the number here is already 124). `docs/summary/testing.md` re-verified (it cites §3).
Other pins by grep: `scripts/emit_sweep.py` DIFFER_PINS and `tests/axes/memfn_arm.py` MEMFN_CLASS are one-binary arm
counts (deny/force 6/5), unmoved: the macro moves the same 6 patterns.

## Proof (Mac, gcc-16 16.2.0 arm64; Apple clang 21 arm64 and x86_64)

- `make CC=gcc-16 strict`: clean at 4f6da31d7.
- **make test-memfn-stamps** (`run_libc_census.sh`, full): checks passed 43, failed 41, the 41 all LIBC lines naming a
  `memset` the Mac's gcc-16 `-O0 -fno-builtin` compile calls. The SAME run with a b7e963b89 build (the emit_sweep kept
  ref) gives IDENTICAL PASS/FAIL lines (diff empty): host noise, not this change. 0 routing failures (the critic's two
  routing FAILs at c3218463c are gone); `floor funcs: 411 >= 281`. Logs: scratch `stamps.log`, `stamps_base.log`.
  No bare `mktemp -d` in either target's scripts (both template it under TMPDIR, python via pcrec_tmproot).
- **make test-memfn-simdfloor** (`run_simd_floor.sh`, every 1): **checks passed 45165, failed 0, rc 0** (C18 and the
  wrap shape check: walk-vector movers byte 418 / utf8 128, floors held). Log: scratch `simdfloor.keep.log`.
- **Shape check** (`run_landmark_walk.sh` §5, extracted into scratch, no codegen script run on the Mac): 36 pass, 0 fail
  (4 walk witnesses x 6 checks incl. the two -E -P equalities; pf, vmhat, memchr x 4).
- **routing_shape.check** on the 6 walk movers' defaults, force and deny: 0 violations.
- **G2 quick** (`make test-memfn-g2`, `r72fix_evidence/g2_quick.txt`): WALKROT forced 44 rotated, unset 28 macro,
  denied 34 plain, wrong 0. Its 5 other FAILs (7 lines) are this host's, the same lines as r72's `g2_quick.txt` (window
  `loops report 5 < 7` x4, find-any populations 40 < 96 and 160 < 384, `fn/mfind-w16/w32 never chosen`).
- **Plants** (`r72fix_evidence/plants72fix.sh`, in place, restored; `plants.mac.txt`): clean §5 36/0. S6033: REACH clean
  printed, plant silent; §5 24/12. S6074: REACH clean printed (re-aimed at the macro's rotated #define), plant silent;
  §5 24/12. S68: plant builds, its plain-arm `next_pos` reaches the default macro's `#else` define, the deny and the
  non-stream pf loop (7 -> 9, 7 -> 9, 7 -> 8 `_next_pos(` lines), §5 22/14 (a second detector now); its own detector
  (test-codegen) is not run on the Mac. S6073: REACH clean printed, plant silent, §5 24/12; its own detector
  (test-codegen's residlmwalk) not run on the Mac. REACH clean yes, plant no, for every row with a REACH.
- **emit_sweep vs b7e963b89** (`PCREC_BOXLOCK=0 --jobs 3 --no-self-check --twin-normalize`, ref-bin the kept
  b7e963b89 build; `r72fix_evidence/esA_default_vs_base.log`, `esA_movers.tsv`, `esB_deny_vs_base.log`):
  - DEFAULT: c-default 13 movers, the 6 patterns r72 named; every other artifact a TWIN (the abi digits only: 9031
    c-default, 8965 c-vm, 94 composition); c-vm, emit-ir, facts, composition, emit-ir-auto x4, stderr 0 movers; dumps 1
    (`--list-axes`, the row's line). `movers_shape.py` (committed): 30 texts of the 6 patterns x 5 flag sets, 27 differ
    from BASE by EXACTLY the five macro lines inserted and the loop line replaced by the use, 3 equal, 0 other.
  - DENY (a `--memfn=no-walk-rotated` wrapper): **0 movers** on c-default, c-vm, emit-ir, facts, composition; every C
    artifact a TWIN (abi digits only). `emit_sweep: DONE rc=0`.
  - Against the pre-fix tip 1583ba3c0 (`--ref 1583ba3c0 --keep`, c-default): the same 13 movers, the rest abi-only.
- **objcheck** (the same `objcheck_cmd.sh`, its reader taught the macro: `arm_of` resolves the macro's arm at its use,
  an old-form block still resolves; self-tested on a walk witness): NEW this tip, BASE the b7e963b89 build, R71 stand-in
  the PRE-FIX TIP 1583ba3c0 (emit_sweep's kept build; its forced text is R-71's, Linux F==R at 3de88ff48), so gcc's
  default object is compared with the pre-fix tip's forced arm (`r72fix_evidence/mac/objcheck_run.txt`):
  `objcheck gcc16 compared 684 equal 684 differ 0` (default .o == the forced arm), `objcheck clangarm compared 684
  equal 684 differ 0` and `objcheck clangx86 compared 684 equal 684 differ 0` (default .o == b7e963b89's default);
  texts 684 rows, 684 walk, text-fail 0 (forced == the pre-fix forced text, deny == BASE, the macro's two arms
  resolved == those two), 8 abi lines normalised per row; `objcheck: COMPLETE ... differ 0 text-fail 0 red 0`, rc 0.
  gcc's object code is unchanged against the pre-fix tip.

## Process notes

- A §5 block extracted by hand into scratch the first time ran with TMPDIR unset: its `mktemp -d` and gcc's temps used
  `/tmp` for about a minute (the trap removed its directory; nothing left, checked). Every later command exported
  `TMPDIR`/`PCREC_TMPDIR` to `/var/tmp/pcrec-claude/scratch/r72fix/tmp`.
- The Mac suite lock was held by r72fix for the runs above and released at handoff.

## Patterns for the suite

None new: the 6 movers are corpus patterns; the macro is answer-identical by token identity.

## STATE AT HANDOFF

Last ruling applied: R-1 (R-0 binds). Code and pins committed (4f6da31d7, 135fbaa48; pins and evidence after).
Mac objcheck PASS (684 x 3 legs differ 0, text-fail 0). Mac suite lock released.
OWED: none from the lane (last ruling R-1). MAIN'S: the 684-row Linux objcheck on the final tip (gcc 15.2 D==R-71's forced
arm, clang 21.1.8 D==today's); `make test-memfn-stamps` and `make test-memfn-simdfloor` on Linux (the Mac's stamps red
is the host's memset, identical at b7e963b89); cloud make test (test-codegen runs §5, S693's ABI_EXPECT, the
residlmwalk fixture) and recidentity at the tip; the rows on the cloud (`mechrows`: S6033, S6074, S68, S6073, S693);
the landing re-pins FILEPIN/ABASEPIN to its merge and orders abi 123 (K290) before 124.
