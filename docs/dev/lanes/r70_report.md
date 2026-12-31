# r70: R-70, the rotated landmark walk (kit lane, opus)

Lane r70, 2026-12-31, branch `lane/memfn-r70` cut from origin/main 190e82816 (BASE). Charter: main's R-70 in
`memfn/docs/requests.md` (owner's build go D257). Rulings R-0 to R-8 (`r70_rulings.md`). No figure was read (R-0, R-5).

## What changed
- **The form** (memfn/src/pffind.c `pf_walk_use`): at a site with the hit stream, the landmark walk's byte loop is
  `if (C) do lo++; while (C);` instead of `while (C) lo++;`. Same text for every compiler (D252); answers unchanged.
- **The fact** `mf_site.hit_stream` (memfn/include/memfn.h, appended LAST; MF_SITE_ABI 31 -> 32, a kit seam event, no
  pcrec abi event, D207). A CALLER fact: pcrec states that on a hit it does not take, its text runs the same site again
  from one past that hit. Why gcc needs it: gcc 15.2/16 -O2 tail-merges the walk's `lo++` with pcrec's
  `landmark_position++; continue;` into one block, two taken jumps a byte; the rotated loop keeps one. Refused
  (`kit_stream_check`, compose.c and window_check.c) unless 0 or 1, and nonzero only on a FIND/STMT/ASSIGN site. Read
  by no gate. Set by ONE pcrec site, `lm_find_of` (src/gen/emit_dfa.c, `PcrecFind.stream`).
- **The deny** `--memfn=no-walk-rotated` (memfn/src/options.def, layer scalar, budget any): BASE's text exactly.
  Spec: tuning.md §2.66; registry.md (the row; memfn floor 22 -> 23). Pins: `MEMFN_CLASS` DIFFER 5/4 at both layers
  (tests/axes/memfn_arm.py, MEASURED `--measure`), emit_sweep `DIFFER_PINS` 5/4 + c-vm `ASSERT_ZERO` + `IDENT_MEMFN`
  (both arms re-run with the floors: rc 0), the cloud shard tables (make cloud-reweight).
- **Checks**: tests/codegen/run_landmark_walk.sh §5 (walk witnesses: the rotated line exactly once, the deny's plain line,
  default with the line written back == deny; PF, VM-hat and memchr witnesses unrotated, deny == default; 108/0); G2
  refusal cases `hit-stream-not-0-or-1` (on a FIND/STMT/ASSIGN site, with a render control) and `hit-stream-off-stmt`.
- **R-2 greps.** Other re-askers: the VM hat seek (`vm_hat_find_of`) re-asks after `attempt_position++`, through a second
  site copy with the reqrun hop between: left UNSET (R-3), CANDIDATE below. The PF DFA scan does not re-ask at +1 (the
  DFA consumes the byte); MLINE is a memchr. Zero-init: production sites come from `pcrec_memfn_site` (arena, zeroed) or
  struct copies; the kit's own from memset (wf_part_site, legacy), calloc (formhash) or copies; tests from memset/calloc
  helpers (g2 fill_site, s0, vsite). MF_SITE_ABI readers: memfn.h (define + history), memfn/NOTES.md; trace_format.md
  and integration.md cite history only, left.

## Census (Mac, emit_sweep, PCREC_BOXLOCK=0; `r70_evidence/census/`)
- **BASE vs NEW**, every stream: c-default 11 argv / 5 distinct patterns, all the LMHIT walk line; c-vm, emit-ir (four
  arms), facts, stderr, composition 0; dumps 1 (`--list-axes`, the new row). Self-check passed at full reach.
- **BASE vs NEW + deny** (BASE run without the flag, `basestrip.sh`): 0 movers in every stream but dumps `--list-axes`
  (the row). The deny restores BASE exactly.
- **Per arm, only the LMHIT line moves** (one-binary: ref `unrotate.sh` = the default with each rotated line written
  back plain; bin = the deny; `census/arms_*.tsv`):

| arm | c-default movers | c-vm movers | default with the line written back vs deny |
|---|---:|---:|---|
| byte | 5 | 0 | 0 differ (both streams) |
| utf8 | 4 | 0 | 0 |
| groups-off byte | 8 | 0 | 0 |
| groups-off utf8 | 5 | 0 | 0 |
| -i byte | 101 | 0 | 0 |
| -i utf8 | 60 | 0 | 0 |

  So PF, MLINE and VM-hat walks move at no arm. Every mover by arm: `movers.tsv` (183 rows, `movers.py`).
- **The 14** (loopstep's J units, `units14.tsv`): every one moves at its own arm, the rotated line once each.

## Machine code (static; `jumps.py` over `-g` asm: the walk line's taken jumps a byte)
| compiler | BASE (deny) | NEW |
|---|---|---|
| gcc-16 -O2 arm64 | 2 on 13 of 14 (1 on `[0-9]*aa[bc]`); fresh 2 on 46 of 64; fresh -i 2 on 64 of 64 | **1 on every row** |
| clang -O2 arm64 | 1 on all | 1 on all |
| clang -O2 x86-64 | 1 on all | 1 on all |

Files `jumps14.mac.tsv`, `jumps_fresh.mac.tsv`, `jumps_fresh_i.mac.tsv`. **x86 gcc on Linux, compile only, for main**,
at the lane tip: `make && for u in units14 units_fresh units_fresh_i; do bash docs/dev/lanes/r70_evidence/jumpsall.sh
build/pcrec docs/dev/lanes/r70_evidence/$u.tsv $PCREC_TMPDIR/scratch/r70/j_$u gcc clang; done`; read each `jumps.tsv`:
gcc `new` must read 1.00 on every row.

## Answers
`answers.sh` / `ans.c`: 142 units (the 14, fresh 64, fresh -i 64), arms BASE (deny) and NEW, compilers gcc-16, clang
arm64, clang x86 (Rosetta); each subject ends at a guard page; every subject of 0 to 3 tokens (a 31-token alphabet with
2-byte UTF-8 letters) and 300 seeded long ones, find-all; one digest a (unit, arm, compiler): **0 units differ**
(`answers.mac.tsv`, `answers_fresh_i.mac.tsv`). The job's build also checks every arm against libpcre2 on every text
(314 rows x 2 Mac legs: 0 BAD).

## Sabotage
| row | plant | detector | cloud mech (verdict line) |
|---|---|---|---|
| S6030 | hit stream at the PF FIND | landwalk §5 | reach:ok(1/1), landwalk:7fail/101pass DETECTED (768e46f8b) |
| S6031 | hit stream at the VM hat seek | landwalk §5 | reach:ok(1/1), landwalk:3fail/105pass DETECTED (768e46f8b) |
| S6032 | LMHIT states no stream | landwalk | reach:ok(1/1), landwalk:4fail/104pass DETECTED |
| S6033 | the deny ignored | landwalk | reach:ok(1/1), landwalk:8fail/100pass DETECTED |
| S6034 | the fact not passed to the kit | landwalk | reach:ok(1/1), landwalk:4fail/104pass DETECTED |
| S6035 | range check off | g2gate | g2gate:1fail/8pass DETECTED |
| S6036 | frame check off | g2gate | g2gate:1fail/8pass DETECTED |
| S68 (re-anchored) | the plain walk advances by `_next_pos` | codegen, harness | codegen:17fail/368pass, corpus:0fail/56pass DETECTED (768e46f8b) |

S6030-S6036 at 10a689c0d, S68/S6030/S6031 again at 768e46f8b (cloud `mechrows`). S68 was broken by this lane (its anchor
was the plain walk line, now the `else` arm; found by make test's SABANCHOR/SABCOMPILE) and re-anchored, 9f14f7fdc. Grep of
every row's anchor and REACH for the moved line: S68 (anchor), S6030/S6031 (they assert the plain line); no other.
**S6035 and S6036 have no SAB_REACH probe**: their detector is G2's own refusal case, which builds the site and calls
`mf_emit` itself; no pcrec compile is involved, so a fake compiler changes nothing (the four earlier g2gate rows have none
either). Each carries a SAB_REACH_POP instead: the case and its render control at HEAD (1/1 each). reach_shape --all 1115
probes, 0 refused; reach_fake_all S6030-S6036: 5 probes, honest 5; reach-arm lint green (and --selftest); m6read anchors
green; cloud_population green. S6035 was first UNSEEN by a hand plant (its G2 case sat on an EXPR site the frame check
refused anyway); moved to a FIND/STMT/ASSIGN site with a render control, e030cc5df.

## The timing job and rule (R-4, R-5, R-6)
DRAFT `docs/dev/lanes/r70time_rule.md`; the job `r70_evidence/time/` (`r70t.py` writer, `r70t_read.py` reader,
`r70time-{gcc,clang}.job`). Population `pop.tsv` 314 rows: the 14, 64 fresh, 64 fresh -i (R-4), 172 corpus movers (every
per-arm mover). Reader selftest with the REAL writer into two per-leg dirs: 7 of 7. Mac wall run (R-5, figures deleted
unread): gcc-16 leg 645 s, clang leg 641 s; Linux ESTIMATE about 10 minutes a leg. Not-before: the freeze time (R-6).
For the kit's freeze: write FROZEN on the rule's first line and pin `RULE_SHA`, `POP_SHA`, `NOT_BEFORE` in the job.

## CANDIDATE (R-3)
The hit stream at the VM hat seek (`vm_hat_find_of`): untimed, unset. Trigger: a static count showing two taken jumps a
byte on its loop under gcc -O2, then its own timed unit (memfn/docs/ideas.md, 2026-12-31).

## The (B) re-pin (R-7) and why (A) saw nothing
The byte move fc3a19f58 did not move the recursion identity gate's (B) pin. That breaks D207's same-commit rule, and the
cloud run 53020441911 at 638a96ad0 caught it: (B) whole-file against FILEPIN 029d24b38 shows default 5, noprefilter 5
and nocaptures 8, exactly movers.tsv's byte/def and nocap rows. The re-pin landed in a FOLLOW-UP commit, 0b4788647. It
moves FILEPIN and ABASEPIN to fc3a19f58 with a SELF-PIN comment (abi 121 unchanged, D207). It is a follow-up and not an
amend because the branch was already pushed (R-7: no history rewrite). No other reader of the old pin exists outside
this lane's files (grep for 029d24b38).

FINDING (gate, not fixed here): (A) cannot see kit search text at DFA sites. (A)'s `prog_region()` reads only
`goto <p>_L0;` .. `<p>_accept:`, the VM program body. Every R-70 mover is a DFA "landmark-walk" artifact, which has no
such span, so (A) compares empty with empty. For example, `[0-9]*aa[bc]` at the default and at the deny has 0
`goto rx_L0;`, 0 `rx_accept:` and RX_DFA_SCAN "landmark-walk", so (A) sees 0 differing. Its (B) whole-file diff is the one
line 230, `while (C) landmark_position++;` becoming `if (C) do landmark_position++; while (C);`. The gate's own header
already states this ("a non-hybrid DFA artifact has no goto <p>_L0; at all"), so it is a known property. The result is
that (B) is the ONLY identity check over kit search bytes, which is why a missed (B) re-pin is the one way such a move
shows up there.

## Suites
make strict green (gcc-16). Mac `make test` CC=gcc-16 at 10a689c0d: killed at 13:52 in test-clskit (slow beside this
lane's builds; main's cloud make test and recidentity at 638a96ad0 cover the 42 sections it never reached). Its five red
targets, run again on a BASE 190e82816 tree (its own gcc-16 build) and at the tip, FAIL lines compared after normalising
scratch paths:

| target | BASE FAIL | tip FAIL | only at BASE | only at tip |
|---|---|---|---|---|
| test-cli | 1 | 1 | 0 | 0 |
| test-possessify | 1 | 1 | 0 | 0 |
| test-island | 4 | 4 | 0 | 0 |
| test-lookaround | 51 | 51 | 0 | 0 |
| test-codegen | 40 | 37 | 3 | 0 |

The FAIL sets for cli, possessify, island and lookaround are the SAME line for line. No target has a tip-only FAIL. The
3 BASE-only codegen lines all come from the `[REACHSHAPE] reach_shape_selftest.sh` block (the "runner did not accept
Sg1 / refuse Sb1" lines). The tip is green there, so it adds no red; these are reds of the Mac BASE tree, not caused by
this lane. All five targets are red at BASE on this Mac (gcc-16), so they are environment reds that predate R-70
(compare script: scratch cmpred.py).

## After the timing (R-8)
If the timing PASSES, a separate commit after it adds three things: a source comment at pf_walk_use's rotated writer
(2 taken jumps a byte against 1 on gcc, the verdict's figures, a new timing owed before any change, where the evidence
is); a check that goes red when the rotated form leaves an LMHIT site's emitted text; and its planted row, honest under
the fake compilers. The identity sweep must prove it moves no byte. None of this is in the frozen tree.

## STATE AT HANDOFF
- Tip: see `r70_deliver.txt`; last ruling applied: R-8 (conditional: nothing to do before the timing).
- Recursion identity: the cloud recidentity at 0b4788647 is GREEN (covers R-7). The Mac run there (CC=gcc-16) was STOPPED
  at 58 min by the manager's order through scripts/safekill, with no verdict; only its default positive control had passed.
  The cloud make test at 638a96ad0 is GREEN.
- OWED: none. (These are the kit's and main's reads, not owed by the lane: the x86 gcc compile-only count, and the freeze pins RULE_SHA/POP_SHA/NOT_BEFORE.)
