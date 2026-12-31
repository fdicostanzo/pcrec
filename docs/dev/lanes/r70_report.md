# r70: R-70, the rotated landmark walk (kit lane, opus)

Lane r70, 2026-12-31, branch `lane/memfn-r70` cut from origin/main 190e82816 (BASE). Charter: main's R-70 in
`memfn/docs/requests.md` (owner's build go D257). Rulings R-0 to R-3 (`r70_rulings.md`). No time was read (R-0).

## What changed
- **The form** (memfn/src/pffind.c `pf_walk_use`): at a site with the hit stream, the landmark walk's byte loop is
  `if (C) do lo++; while (C);` instead of `while (C) lo++;`. Same text for every compiler (D252); answers unchanged.
- **The fact** `mf_site.hit_stream` (memfn/include/memfn.h, appended LAST; MF_SITE_ABI 31 -> 32, a kit seam event,
  no pcrec abi event, D207). A CALLER fact: pcrec states that on a hit it does not take, its text runs the same site
  again from one past that hit. Why gcc needs it: gcc 15.2/16 -O2 tail-merges the walk's `lo++` with pcrec's
  `landmark_position++; continue;` into one block, two taken jumps a byte; the rotated loop keeps one. Refused
  (`kit_stream_check`, compose.c and window_check.c) unless 0 or 1, and nonzero only on a FIND/STMT/ASSIGN site.
  Read by no gate. Set by ONE pcrec site, `lm_find_of` (src/gen/emit_dfa.c, `PcrecFind.stream`).
- **The deny** `--memfn=no-walk-rotated` (memfn/src/options.def, layer scalar, budget any): BASE's text exactly.
  Spec: tuning.md §2.66; registry.md (row, memfn floor 22 -> 23). Pins: `MEMFN_CLASS` (tests/axes/memfn_arm.py),
  emit_sweep `DIFFER_PINS` + c-vm `ASSERT_ZERO` + `IDENT_MEMFN`, the cloud shard tables (make cloud-reweight).
- **Checks**: tests/codegen/run_landmark_walk.sh §5 (the rotated line exactly once at walk witnesses, the deny's plain
  line, default with the line written back == deny; PF, VM-hat and memchr witnesses unrotated and deny == default);
  G2 refusal cases `hit-stream-not-0-or-1` (on a FIND/STMT/ASSIGN site, with a render control) and `hit-stream-off-stmt`.
- **R-2 greps.** Other re-askers: the VM hat seek (`vm_hat_find_of`) re-asks after `attempt_position++` but through a
  second site copy with the reqrun hop between: left UNSET (R-3), CANDIDATE below. The PF DFA scan does not re-ask at
  +1 (the DFA consumes the byte); MLINE is a memchr. Zero-init: production sites come from `pcrec_memfn_site`
  (arena, zeroed) or struct copies; the kit's own from memset (wf_part_site, legacy), calloc (formhash) or copies;
  tests from memset/calloc helpers (g2 fill_site, s0, vsite). MF_SITE_ABI readers: memfn.h (define + history),
  memfn/NOTES.md; trace_format.md and integration.md cite history only, left.

## Census (Mac, emit_sweep, PCREC_BOXLOCK=0; `r70_evidence/census/`)
- **BASE vs NEW**, every stream: c-default 11 argv / 5 distinct patterns, all the LMHIT walk line; c-vm, emit-ir (all
  four), facts, stderr, composition 0; dumps 1 (`--list-axes`, the new row). Self-check passed at full reach.
- **BASE vs NEW + deny** (BASE run without the flag, `basestrip.sh`): 0 movers in every stream except dumps
  `--list-axes` (the row). The deny restores BASE exactly.
- **Per arm, only the LMHIT line moves** (one-binary: ref `unrotate.sh` = the default with each rotated line written
  back plain; bin = the deny). differ_a = 0 proves that line is all that moves; differ_b is the deny's movers:

| arm | c-default movers | c-vm movers | default with line written back vs deny |
|---|---:|---:|---|
| byte | 5 | 0 | 0 differ (both streams) |
| utf8 | 4 | 0 | 0 |
| nocap byte | 8 | 0 | 0 |
| nocap utf8 | 5 | 0 | 0 |
| -i byte | 101 | 0 | 0 |
| -i utf8 | 60 | 0 | 0 |

  PF, MLINE and VM-hat walks: no mover at any arm outside the LMHIT line (the table), and §5's witnesses check them.
- **The 14** (loopstep's J units, `units14.tsv`): every one moves at its own arm (set/enc/-i), the rotated line once each.

## Machine code (static; `jumps.py` over `-g` asm, the walk line's taken jumps a byte)
| compiler | BASE (deny) | NEW |
|---|---|---|
| gcc-16 -O2 arm64 | 2 on 13 of 14 (1 on `[0-9]*aa[bc]`); fresh 2 on 46 of 64 | **1 on all 14; all 64** |
| clang -O2 arm64 | 1 on all | 1 on all |
| clang -O2 x86-64 | 1 on all | 1 on all |

Files `jumps14.mac.tsv`, `jumps_fresh.mac.tsv`. **x86 gcc (Linux, compile only), for main**, at the lane tip:
`make && bash docs/dev/lanes/r70_evidence/jumpsall.sh build/pcrec docs/dev/lanes/r70_evidence/units14.tsv $PCREC_TMPDIR/scratch/r70/j14 gcc clang`
(and again with `units_fresh.tsv`); read `jumps.tsv`: NEW must be 1.00 on every row for gcc.

## Answers
`answers.sh` / `ans.c`: 78 units (the 14 + 64 fresh), arms BASE (deny) and NEW, compilers gcc-16, clang arm64, clang
x86 (Rosetta); each subject ends at a guard page; every subject of 0 to 3 tokens (31-token alphabet with 2-byte UTF-8
letters) plus 300 seeded long ones, find-all. 468 lines, one digest per unit: **0 units differ** (`answers.mac.tsv`).

## Sabotage S6030-S6036
S6030 hit stream at PF, S6031 at the VM hat (both caught by §5), S6032 LMHIT fact off, S6033 deny ignored, S6034 fact
not passed to the kit (landwalk); S6035 range check off, S6036 frame check off (g2gate). reach_shape --all 1115 / 0
refused; reach_fake_all S6030-S6034 honest 5; check_sab_reach_arms --selftest green; m6read anchors green;
cloud_population green. Hand plants (detector only): S6030 7 FAIL, S6031 3, S6032 4, S6033 8, S6034 4; S6035 1, S6036 1
(S6035 was first UNSEEN: its G2 case sat on an EXPR site the frame check refused anyway; moved to a FIND/STMT/ASSIGN
site with a render control, e030cc5df). The matrix run: cloud `mechrows` at 10a689c0d, branch
`cloud/r70/mechrows/r70rows.rows.S6030_..._S6036` (verdict to owner r70 via CLOUD-DONE).

## Timing rule
DRAFT `docs/dev/lanes/r70time_rule.md` (not frozen; the kit freezes it). Population: the 14 + 64 fresh
(`fresh.tsv`, `gen_pop.py`, sha256 cbb8f693...); arms B (deny) / N / B2; loopstep's texts; R-70's DONE WHEN as the
mark; noise from the B/B2 twin; VOID/STOP lines; one queue job per leg with a fixed not-before (19:00, else 01:00);
a reader whose selftests run the real writer into per-leg dirs (r429 JOB-1); every arm called directly.

## CANDIDATE (R-3)
The hit stream at the VM hat seek (`vm_hat_find_of`): untimed, unset. Trigger: a static count showing two taken jumps a
byte on its loop under gcc -O2, then its own timed unit (memfn/docs/ideas.md, 2026-12-31).

## Suites
make strict green (gcc-16). landwalk 108/0. Mac `make test` CC=gcc-16 at 10a689c0d: see STATE.

## STATE AT HANDOFF
- Tip: see the deliver file; last ruling applied: R-3.
- OWED: none. (The cloud mechrows verdict and main's x86 gcc compile-only count are other owners' reads, named above.)
