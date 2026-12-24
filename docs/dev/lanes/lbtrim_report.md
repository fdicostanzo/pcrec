# lane lbtrim: K168's code taken back out of lane/lbcount (2026-12-23)

## Summary

- K168 is closed as a stated divergence (ruled by main): pcrec counts every lookbehind as written; libpcre2 skips one in
  a DEFINE body inside another lookbehind (U26). No compiler behaviour change against main.
- K143's proof, `perr <offset>` and S5267 stay. [VLB-PERR-PIN] is closed (moved to plan_completed.md).
- Count check, turned: 47,180 patterns, 43,063 agree, 4,117 differ, all of the U26 class by a rule on the pattern, pcrec
  larger on each (by 1, 2 or 3), 0 other. The rule also holds on 11,563 patterns that agree, so it is a class, not a
  restatement of the difference.
- One deviation from the brief: `git diff main -- src/core` is NOT empty. One line stays in src/core/internal.h, the enum
  member `RXT_VAL_OPT_INT`, which `perr <offset>` needs (the build fails without it). src/parse/ctxnode.c and
  src/parse/mod_lookaround.c are main's text.
- 11 `perr` cells are not promoted (below). 77 of the 95 vlb2_refuse.rxt blocks now pin an offset, each equal to
  libpcre2 10.46's; 18 are bare (these 11 and the 7 latent ones).

## What was changed

- Main merged; the shard table regenerated (`make cloud-reweight KIND=mech`).
- Back to main's text: the three source files (except the line above), S413, S1985-S1987, S3687,
  tests/utfcheck (cases and generator), tests/lookaround/vlb_accept.py and run_lookaround_diff.sh (their 12 K168 cells
  go with the rule), docs/design/utf_valid_design.md. S5264-S5266 are deleted.
- tests/reject: the K168 cell is gone, the K143 offset twin stays (gated 157 -> 158).
- tests/lookaround/lb_count_check.py: direction turned (`u26_class`), its call-under-`{0}` exception removed.
- Records: match_api.md §9.4¶2 (one sentence), K168, U26, the plan row, the lanes history index, lookaround CLAUDE.md.
- vlb2_gen.py and vlb2_refuse.rxt: a cell is pinned only where libpcre2 refuses at the same offset. The .rxt was edited
  by hand to match the generator's rule; the generator was not re-run.

The 11 cells not promoted (no offset moved against lbcount's pins; main's walk changed none):

| pattern | pcrec | libpcre2 10.46 |
|---|---|---|
| `(${v})(?<=\1)x` | @6 | accepts |
| `(a)(?<=\1${v})x` | @3 | accepts |
| `(${v})(?<=(?1))x` | @6 | accepts |
| `(?(DEFINE)(?<g>${v}))(?<=(?&g))x` | @21 | accepts |
| `(?<=${v})x` | @0 | accepts |
| `(?<=a(?C"c,consume"))x` | @0 | accepts |
| `(?<=a(?(DEFINE)(?<=b+)))x` | @15 | accepts (U26) |
| `(?<=a(?(DEFINE)(?<g>(?<=b+))))x(?&g)` | @20 | accepts (U26) |
| `(a)(?<=\2)x` | @7 | @8 |
| `(a)(?<=\g{3})x` | @7 | @11 |
| `(?<=\k<nope>)x` | @4 | @7 |

## Checks run

On commit 0ce1311a3, logs in `/var/tmp/pcrec-pcrec/scratch/lbtrim/` (run under the box lock, PROCS=3, nice).

| check | result |
|---|---|
| strict, test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, test-cloud-population | rc 0 |
| test-utfcheck, test-rxtsource, test-reject, test-registry, test-lookaround, test-codegen | rc 0 |
| m6read_check_sab_anchors.py, check_sab_reach_arms.py --selftest | green |
| lb_count_check.py | total=47180 agree=43063 refused=0 u26=4117 bad=0 |
| every `perr N` cell against libpcre2's offset (scratch perrchk.py) | 77 of 77 equal |

## STATE AT HANDOFF

STATE: done; pending review and merge. Rulings file: none applied (no entry).
OWED: cloud `test` and `mechrows` (S5267, S413, S1985, S1986, S1987, S3687), dispatched at the lane's last commit, main
reads them. `make test` was not run on the box. lbcount_report.md describes the code as first delivered.
