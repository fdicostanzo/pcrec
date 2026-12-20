# spansdes5 evidence: spans_design.md rev 4's premise test and text prototype (R4P)

Mac (aarch64), gcc-16, 2026-12-20. Every tree is a `git archive` of the kit tip e541f8452 (src/, memfn/, tests/,
scripts/ identical to r263's build dc70d4dd1). Scratch root: `/var/tmp/pcrec-claude/scratch/spansdes5` (`$S`; not
committed). The prototypes are throwaway and are NOT a build of the kit.

## Builds

| name | tree | how | what |
|---|---|---|---|
| BASE | `$S/base` | archive, `nice make -j2 CC=gcc-16` | today |
| u1lit (premise F84) | `$S/u1` | archive + r263's `u1_text.patch`, `-DPROTO_TEXT_SERVES_STAY_LITERAL` | rev 3's STAY contract as written |
| u3lit (premise F89) | `$S/u3` before rev 4's delta | archive + r263's `u3u4_text.patch` | rev 3's fields.def phase change as written |
| R4P-U1 (`u1r4`) | `$S/u1` | archive + `u1_text.patch` + `u1/rev4_delta_u1.patch` | rev 4's U1: the STAY rows on the house `FD_CT` line |
| U1 plant (`u1r4_body`) | same | `-DPROTO_PLANT_STAY_BODY_NARROW` | the STAY rows' `body` served by no class |
| R4P-U3 (`u3s3`) | `$S/u3` | archive + `u3u4_text.patch` + `u3/rev4_delta_u3.patch` | shape (iii) (no fields.def phase change), the one include writer |
| R4P-U4 (`u4s3`) | same | `-DPROTO_U4` | U4 with rev 4's answering-link `named` |
| controls | same | `-DPROTO_U4 -DPROTO_U4_HAZARD`, `-DPROTO_U4 -DPROTO_PLANT_PAIR_NEVER`, `-DPROTO_U4 -DPROTO_PLANT_NAMED_FROM_CHAIN` | hazard, reach, F96 plant |
| U3 plants | same | `-DPROTO_PLANT_F62_HOOKS_IGNORED`, `-DPROTO_PLANT_MARK_RECORD_DROPPED`, `-DPROTO_PLANT_ART_FACTS_DROPPED` | (14), (13b) re-stated, (13) |

Variants build with `scripts/mkvar.sh TREE NAME "DEFINES"` into `$S/var/NAME/` (a separate BUILD_DIR). The deny arm
is a wrapper adding `--memfn=no-fd-scope-vmspan`.

## Rebuilding R4P-U1 for r264 (the U1-only re-check)

    R=docs/dev/reviews/2026-12-20-r263-memfn-spans-design4      # in a kit checkout at e541f8452 or later
    S=$PCREC_TMPDIR/scratch/<lane>; mkdir -p "$S/base" "$S/u1"
    git archive e541f8452 | tar -x -C "$S/base"; git archive e541f8452 | tar -x -C "$S/u1"
    (cd "$S/u1" && patch -p1 < "$OLDPWD/$R/u1_text.patch" && patch -p1 < "$OLDPWD/docs/dev/lanes/spansdes5_evidence/u1/rev4_delta_u1.patch")
    (cd "$S/base" && nice make -j2 CC=gcc-16)
    scripts/mkvar.sh u1 u1r4 ""                                   # edit S= at its top first
    scripts/mkvar.sh u1 u1r4_body -DPROTO_PLANT_STAY_BODY_NARROW
    scripts/sweep.sh s3_u1_byte  $S/base/build/pcrec $S/var/u1r4/pcrec byte ""       # every stream
    scripts/sweep.sh s3_u1_utf8  $S/base/build/pcrec $S/var/u1r4/pcrec utf8 ""
    scripts/sweep.sh s3_u1plant_body $S/base/build/pcrec $S/var/u1r4_body/pcrec byte c-default,c-vm

The delta (`u1/rev4_delta_u1.patch`, 59 lines, finder.c only) replaces the u1 patch's `FD_SERVES_STAY` block with
`FD_CT(ct_s192, "S192", use_none, KD_ALL, NEED_ALL, MF_ANY, LY_ALL)` (and `ct_sstep`), keeps rev 3's literal list
under `-DPROTO_TEXT_SERVES_STAY_LITERAL`, and adds the two plant shapes. The sweep script runs
`scripts/emit_sweep.py --no-self-check --jobs 4` from `$S/base` with `TMPDIR` in scratch and `PCREC_BOXLOCK=0`.

## Files

- `premise/p_u1lit.summary`, `premise/p_u3lit.summary`: the premise sweeps (F84: 1,728 / 0; F89: 2,026 / 3,015).
  Their mover SETS equal r263's `u1lit_byte` and `u3_default` (sorted, `cmp`).
- `u1/rev4_delta_u1.patch`, `u1/smoke.out` (15 patterns x 2 engines: R4P-U1 0 differ; both plant shapes and rev 3's
  literal list 11 differ), `u1/*.summary` (the identity sweeps and the plant sweep).
- `u3/rev4_delta_u3.patch` (fields.def hunk reverted; the prologue line moved under `PROTO_R3_PROLOGUE_WRITER`; the
  mark's record; the re-stated assertion; `named` by answering block), `u3/s3_u3_default.movers` (116; the set equals
  r263's `u3oc_default`), `u3/movers_check.out` (116/116 answer-identical, standalone 116/116 both compilers),
  `u3/standalone_werror.out` (with `-Werror=implicit-function-declaration`: 116/116 both), `u3/f62_matrix.out` (r263
  FIXIND's unit driver, `scripts/f62_drv.c`, linked to R4P-U3 and its plant (14)), `u3/probe.out` (span text, deny =
  BASE, (13), (13b), the short cell), `u3/*.summary` (the deny sweeps).
- `u4/*.summary` (narrowing, reach, hazard), `u4/f96_probe.out` (the named fact and its plant on qs, `[ab]` vm).
- `scripts/`: mkvar.sh, sweep.sh, smoke.sh, the two queue files q1.sh / q2.sh, movers_check.py (r263's coordinator
  script, re-pathed, lane column removed), f62_drv.c.
