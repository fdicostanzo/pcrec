# r71: R-71, the hinted rotated walk behind a lever, and the timing rule (kit lane, opus)

Lane r71, 2026-12-31, branch `lane/memfn-r71` cut at R-70's frozen tip be94f8968. Charter: main's GO on R-71, quoted in
`r71_rulings.md` R-0 ("GO with exp1, off by default until it passes"). Rulings applied: R-0. No figure was read:
nothing was timed (the self-test times stub figures only).

## What changed (the form commit a90c5c60c, pins in the same commit)
- **The form** (memfn/src/pffind.c `pf_walk_use`): the rotated walk is written only where the row `walk-rotated` is
  FORCED (`kit_opt_state(opts, "walk-rotated") > 0`), the site states the hit stream (LMHIT only) and end_back is 0. It is
  exp1, `if (__builtin_expect(C, 1)) do lo++; while (C);`, the text of r70why's tcheck.py VARIANTS['exp1'] that r71c read.
  Unset, denied, or both given (the deny wins): `while (C) lo++;`, the text before R-70.
- **The lever, and why this spelling** (memfn/src/options.def): `walk-rotated` is now an `MF_OPT_PAIR` row. D147 add. 9
  gives two kinds. A DENY row is reached only as `no-NAME`. A PAIR row also takes a bare `NAME` that FORCES a form. An
  off-by-default form can only be reached by a force, so PAIR is the house spelling: `--memfn=walk-rotated`.
  - There is a precedent: `span-loop`'s force reaches a form (L) its default does not take.
  - No new option kind was needed.
- **The old deny is kept, not retired.** A PAIR row accepts `no-NAME` by construction, so the deny cannot be removed
  without going back to DENY, and a DENY row has no force. It keeps its meaning: the text before the row.
  - It moves no byte today: ASSERT_ZERO in every cell, and the identity arm `memfn-walk-rotated` stays in IDENT_MEMFN.
  - If the default flips later, it becomes a moving deny again with no renaming. Every earlier reader (R-70's jobs, pins,
    axes cells) still means the same text by it.
- **MF_SITE_ABI stays 32.** `hit_stream`'s layout and meaning are R-70's, and only the row that reads it changed its
  default. The comments in memfn.h and memfn/NOTES.md say so.
  - grep for the readers of `MF_SITE_ABI 32`: memfn.h, kit.h, options.def, memfn_sites.h, g2_gen.c, S6035, NOTES.md and
    tuning.md. Only comments moved.
  - No pcrec `abi` event (D207: matcher program only; nothing at all at the default).
- **Spec** (D80): the registry.md row `walk-rotated` (a `pair` row, OFF by default; the deny moves no byte). tuning.md
  §2.66: its heading and ¶1-¶3 (the force, exp1's text, the deny is the default, why the hint, the census's 347 taken
  stops, the rule that decides a flip). The memfn section floor stays 23 (the same 23 rows).
- **Pins** (Q36, found by grep for `walk-rotated` and for fc3a19f58):
  - emit_sweep `DIFFER_PINS`: the deny is 0 in all four cells, with ASSERT_ZERO on c-default and c-vm. The force
    `--memfn=walk-rotated` is 5 byte / 4 utf8 on c-default (witness `(?:^|,)[a-c]+\d`) and ASSERT_ZERO on c-vm.
  - tests/axes/memfn_arm.py `MEMFN_CLASS`: `walk-rotated` is ASSERT_ZERO at both layers, and `walk-rotated=force` DIFFER
    is 5/0/4/0.
  - tests/ci/cloud_axes_shards.tsv: reweighted (`cloud_reweight.sh axes`); the one new unit is `--memfn=walk-rotated`.
  - tests/codegen/run_recursion_identity.sh: FILEPIN and ABASEPIN are **RETURNED to 029d24b38**, the pin R-70 replaced.
    Verified: the default artifacts equal those of 190e82816, and 190e82816 itself sat at FILEPIN 029d24b38.
  - tests/memfn/pins/arms.tsv holds no walk text: nothing to re-pin there.
- **Checks**:
  - tests/codegen/run_landmark_walk.sh §5 is rewritten. On every witness the deny equals the default and the deny wins
    over the force. On the walk witnesses the default holds the plain loop once and the lever holds the exp1 line once
    and nothing plain; written back plain, the lever's text equals the default. On the PF, VM-hat and memchr witnesses
    the lever rotates nothing and moves nothing. Run standalone on the Mac (the section itself, extracted, with its own
    ok/bad): 35 of 35 (`r71_evidence/census/landwalk_sec5.mac.txt`). The whole script is the cloud's (no
    tests/codegen script runs on the Mac).
  - The `residlmwalk` fixture (tests/codegen/run_codegen_tests.sh) states `--memfn=walk-rotated`, and its guard greps
    the exp1 line.
  - **G2 covers the lever arm** (memfn/tests/g2/g2_gen.c fill_site): a PF cell-3 site (pf_walk's table walk, end_back 0,
    FIND/STMT/ASSIGN) states the hit stream on odd ids, and every other one of those forces `walk-rotated`. It takes no
    new random draw, so the other families' sites do not change. Its answers are the run's own checks (gcc, clang,
    sanitizers).
  - render_site counts WALKROT (forced sites must render exp1, unset sites the plain walk). run_g2.sh requires bad
    EXACTLY 0 and both counts at least 1.
  - The generator alone, on the Mac: WALKROT forced 51, unset 55, bad 0. SUMMARY render_fail 0 and refusal_fail 0, no
    FAIL line (`census/g2_gen_walkrot.mac.txt`). The answer run is the cloud's.
- **Sabotage** (anchors: `m6read_check_sab_anchors.py` "all anchors resolve"; reach commands run by hand, all 7 print
  their REACH token; `check_sab_reach_arms.py --selftest` green; `cloud_population.sh` all kinds PASS):
  - S6033 is RE-AIMED: the plant reads the row as R-70's deny (`!kit_opt_denied`), so the rotated walk is the default
    again. §5's default checks detect it. The file was renamed `S6033_walk_rotated_default_on.sh`; the shard tables
    name ids only.
  - S6073 and S6076 were re-anchored to the exp1 text, with the lever on their reach. S6030, S6031, S6032 and S6034 got
    note-only updates: they are detected under the lever.
  - S68 (the plain arm) is unchanged.

## Identity (required; Mac, `r71_evidence/census/`)
- **Default against R-70's parent** (`emit_sweep --ref 190e82816 --bin build/pcrec`, gcc-16, every stream, 9,633 argv
  rows, self-check passed at full reach): **0 movers on every artifact stream**. That is c-default, c-vm, emit-ir-vm,
  facts, the four emit-ir-auto streams, stderr and composition. One dump moves, `--list-axes`: the row itself (kind
  `pair`, both spellings, its doc), which does not exist at 190e82816. `ident_default_vs_190e82816.log`.
- **The lever's movers = R-70's rotated population, the same patterns.**
  - One-binary arms (`--extra=--memfn=walk-rotated`): byte 5 / utf8 4 on c-default, 0 on c-vm, rc 0 with the new pins
    (`sweep_force_{byte,utf8}.log`).
  - The full per-arm census (`movers71.py`, R-70's eight arms over 7,386 distinct corpus patterns, the default against
    the lever) gives **428 (pattern, arm) rows: byte 5, utf8 4, groups-off 8/5, -i 101/60, groups-off -i 165/80**.
  - Its output file is **byte-identical to R-70's `movers.tsv`**, ids included.
  - **Pattern by pattern** (the set of (arm, pattern) pairs, and the ids computed by R-70's rule):

    | arm | R-70 movers.tsv | lever | same | only R-70 | only lever |
    |---|---|---|---|---|---|
    | byte | 5 | 5 | 5 | 0 | 0 |
    | utf8 | 4 | 4 | 4 | 0 | 0 |
    | ncbyte (groups off) | 8 | 8 | 8 | 0 | 0 |
    | ncutf8 | 5 | 5 | 5 | 0 | 0 |
    | icbyte (-i) | 101 | 101 | 101 | 0 | 0 |
    | icutf8 | 60 | 60 | 60 | 0 | 0 |
    | ncicbyte (groups off, -i) | 165 | 165 | 165 | 0 | 0 |
    | ncicutf8 | 80 | 80 | 80 | 0 | 0 |
    | **total** | **428** | **428** | **428** | **0** | **0** |

    The script prints `same 428, only R-70 0, only lever 0; ids equal True`, and `cmp` of the two files is silent (the
    lever's file sha256 `42db7c25...09e68`). Per arm the counts are movers71's own line; "same" per arm follows from the
    whole-set equality. `census/movers71.mac.txt`; the script is `r71_evidence/movers71.py`.
  - On every mover the lever holds the exp1 line once, written back plain it equals the default, and the deny equals the
    default: 0 failures (`movers71.mac.txt`).
- **The deny moves nothing**: one-binary `--extra=--memfn=no-walk-rotated`: byte and utf8, c-default and c-vm, differ 0 in all four cells, rc 0 (`sweep_deny_{byte,utf8}.log`).

## The .s of the lever reproduces r71c's reading (3 rows)
`r71_evidence/sread/sread.sh` writes the lever's own text for M131b132db4, M11625008f3 and Md120851a77, the rows r71c
READ. It compiles them `-O2 -g -S` and reads them with r71c's walkstop.py (taken from lane/memfn-r71c).
- **Mac (gcc-16 arm64, clang x86 Mach-O): 6 of 6 rows equal r71c's Mac census rows exactly** (`sread.mac.txt`,
  `read.mac.tsv`).
- x86 gcc 15.2 is main's box. The same script with `linux` must equal `r71c_linux_exp1.tsv`: gcc stops TAKEN by one `jne`
  on all three, and clang falls through. That run is OWED to main. It is compile only and takes under a minute:
  `bash docs/dev/lanes/r71_evidence/sread/sread.sh build/pcrec $PCREC_TMPDIR/scratch/r71sread linux`.

## The rule and the job (DRAFT; the manager freezes after review r451)
- `docs/dev/lanes/r71time_rule.md`: R-70's frozen rule with its bars, marks, noise, VOID, STOP and precedence word for
  word (R-0 item 1). It adds the kit's PREDICTION, written before the freeze:
  - losses only on `dense`/`shdense` cells of r71c's 347 taken-stop rows (272 of them have words);
  - the 12 taken night losers are named, first M131b132db4, M341144fab5 and M83343ce7be dense;
  - no loss on the 9 night losers that fall through.
- Arms: B = the default, B2 = its null, E = the lever. R-70's form is not timed.
- Population: 684 rows, R-70's 556 verbatim plus the 128 fresh. Mark 3 judges the fresh rows by themselves, on their own
  `VERDICT r71 <leg> FRESH` lines and `VERDICT r71 FRESH FINAL`. The closing line reads them, so they can add a VOID or a
  STOP but never lift a FAIL.
- clang is reported and never judged; its losses are listed.
- The section "What differs from R-70's rule" lists every change for r451.
- **The fresh draw** (R-0 item 2):
  - It was made AFTER the form's commit a90c5c60c, by `r71_evidence/gen_pop71.py`, committed at the **draw commit
    270c497a5** (REPO = this worktree at that HEAD).
  - Grammar and flag sets are IMPORTED from R-70's gen_pop.py.
  - **Seeds 7120261231** (`fresh71.tsv`, 64 rows from 144 draws, sha256 `bccfd217...a81eb`) and **7120261232**
    (`fresh71_i.tsv`, 64 from 168, `fb617289...ec80e`).
  - Kept only where the lever emits the exp1 loop once, the default equals it written back, and the pattern is in no
    tracked file at the draw commit. Committed in 1d6ba6445.
- pop.tsv: 684 rows, sha256 `b981fead85c3b3a865ae2b06bffecc88251ea992e1ea3a1fad180fe34ffce1a9`; its first 557 lines are
  byte-identical to R-70's pop.tsv. Cells: 5,902 a leg, 1,150 of them fresh.
- Jobs: `110-main-r71time-gcc.job` and `111-main-r71time-clang.job`, derived from R-70's jobs.
  - They differ from each other in the header line and `LEG=` only.
  - `RULE_SHA`, `POP_SHA` and `NOT_BEFORE` read `PINNED-AT-FREEZE`.
  - T is `/home/pcrec/projects/pcrec/worktrees/r71` and O is `/var/tmp/pcrec-pcrec/scratch/r71time`; main confirms both.
  - `est 1500` (684 rows, ESTIMATE).
- Writer `r71t.py` and reader `r71t_read.py`, derived from R-70's (diff them). The VERDICT line format is kept, tagged
  r71.
- **Self-test** (Mac, gcc-16 and clang, the REAL writer over 3 rows: `[0-9]*aa[bc]`, R-70's groups-off -i row with no
  words, fresh row F7ad110aa16): **selftest: 27 of 27** (`r71_evidence/time/selftest.mac.txt`). That is R-70's 24 cases (the
  FAILS counts scale with 3 rows) plus freshloss, oldloss and nofresh.
- **Copy proof**: `copyrun.sh`: **copyrun: PASS** (`copyrun.mac.txt`; the real `boxqueue add` stage is Linux-only and
  prints SKIP here).
- **The job's build over all 684 rows** (Mac, census and answers against libpcre2, J=6): **gcc-16 COMPLETE 684 not-ok 0, clang COMPLETE 684 not-ok 0**
  (`r71_evidence/time/build.mac.txt`).

## Patterns for the suite
None. No answer differed: the lever's census checks, the fresh draw's own checks, and the job build's answer checks
against libpcre2 found nothing questionable.

## Summary drift
`summary_lint --drift` names docs/summary/testing.md (run_landmark_walk.sh) and search_kit.md (memfn/docs/requests.md).
- testing.md cites §3 only. Its drift was R-70's first, and this lane's §5 rewrite changes nothing it says.
- requests.md is not this lane's. Neither summary was edited.

## STATE AT HANDOFF
STATE: delivered for review r451. The form, pins, identity, lever census, draw, rule draft, jobs, self-test and copy proof
are committed on lane/memfn-r71.
OWED: none (no boxqueue job of this lane's is queued; the last ruling applied is R-0).
Owed by others, not queued by this lane:
- the cloud test kind and mechrows S6030,S6031,S6032,S6033,S6034,S6073,S6076 SENT by the manager at 270c497a5 (the
  later commits are rule, evidence and docs only; no code moved after it);
- the Linux `sread.sh ... linux` reproduction (compile only);
- the Linux build of T and the copy proof there, at the freeze.
