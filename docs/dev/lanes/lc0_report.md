# lc0 report: R-55 unit LC-0 (byte-identical accessors + the FUNC define's two halves)

Lane lc0 (opus), 2026-12-19. Branch lane/lc0, base T = b35bbf85c. Design of record:
docs/design/memfn/landctx_design.md rev 3.1 (reviews r251-r254). Site list: flipcand_arch.md's S24 addendum
(0065bc7e6). Rulings file: docs/dev/lanes/lc0_rulings.md (R1: sabotage ids S4650-S4653; code round r255).
Box: the Mac (aarch64, gcc-16). Evidence scratch: /var/tmp/pcrec-claude/scratch/lc0/ (not committed).

## Summary

LC-0 is built as specified and is byte-identical to T. No byte moved, no abi number, no deny bit, no
`MF_SITE_ABI` step. Results:
- emit_sweep T vs lane/lc0: 0 movers and 0 asymmetric on every arm (plain byte, plain utf8, `-fcomments` byte,
  `-fcomments` utf8, `-fcomments -fmemfn-simd=x86-64`).
- The five PREMISE TEST 3 witnesses are byte-equal to T, plain and `-fcomments`, `.c` and `.h`, and their
  MFTRACE streams are record-equal.
- Both LC-0 plants red as designed.
- On the Mac, G2 quick and test-codegen are red exactly as at T (host floors / Mac tooling, identical failure lists).
  Every other Mac check is green.
- The three named mech rows (S691, S692, S695) are re-anchored on the render half.
- Four more stale anchors and one G2 runner twin were re-anchored (below).
STOP rule: not triggered. Every premise held. Sites outside the S24 list's NAMES are listed under "What changed"
for the manager to rule; each comes from a function the list names.

PREMISE TEST (at T, each grep's output):
- `grep -n 'run != \|c->pres\[i\].verify' memfn/src/compose.c` -> 732 `if ((int)i != run && c->pres[i].verify) {`
  in `pres_layout_check` (724), with `member = 1; if (c->pres[i].order == 0) head = (int)i;` inside: HOLDS.
- `grep -n 'wf_at' memfn/src/window.h memfn/src/kit.h` -> window.h:474 `#define wf_at MF_NS(wf_at)`, :489 the
  prototype; nothing in kit.h: HOLDS.
- `grep -n '#include' memfn/src/ofsskip.c memfn/src/generic.c` -> stdarg/stdio/string plus `"kit.h"` only: HOLDS.
- `grep -n 'fn_define\(_at\)\?(art' memfn/src/*.c` -> ofsskip.c:781 and :787 (the two wrappers), ofsskip.c:962
  (`ofsskip_define`), precheck.c:274 (`precheck_define`), window_find.c:289 (`b_fn_define`): the three callers
  the design names, HOLDS.

## What changed

Code (memfn/src), commit e3b827bb8:
- presence.c: `kit_pres_run_span` returns the run's OWN-positions view BY VALUE (`start` 0, `len` L, core [0, L),
  `set`/`table_ref` advanced by w, with w read through `kit_pres_ctx`). New `kit_pres_member_term`
  (`term[nterm - 1]`; `nterm` 0, the run's layout, reads term 0 so a misdirected call stays in the entry),
  `kit_pres_ctx` (both spellings: a member's terms 0..w-1, the run's span indexes 0..w-1 at `start` -w; capped at
  MF_MAX_BACK; w = 0 on every entry the composer admits), `kit_pres_head` (pres_layout_check's head loop MOVED,
  last-wins as at T), `kit_pres_landmark` (run entry where `ret_pred` names the FUNC part, `kit_pres_head` where it
  names byte part 0, else -1; ASSIGN only). The 5 presence.c member reads go through `kit_pres_member_term`
  (`member_key` and four in `kit_pres_picks`); `kit_pres_picks` holds a local view.
- finder.c `fd_pres`: a local view `rv` (`rs = &rv`), and its 3 member reads through the accessor.
- compose.c: `span_byte` reads through `kit_pres_member_term` (this covers the design's two `span_byte` calls in
  `pres_layout_check`); `pres_layout_check`'s `head` is `kit_pres_head(s, c)`, and its own loop keeps only `member`.
- window_parts.c `run_part_terms`: `const mf_wspan rv = kit_pres_run_span(...), *run = &rv;`.
- precheck.c `precheck_define`: `ofs_fn_decide` -> `run_comment` -> `ofs_fn_render`; the run length is read off the
  view (`.len`).
- generic.c: new `kit_back_bound`; `pred_test`'s negative-offset branch calls it (the caller keeps `used |=
  PARAM_FL`).
- ofsskip.c:
  - New `set_index` (the `subj[` + `wf_at` + `]` temporary) and `set_at` (one-member compare, else
    `kit_set_test`). verify_chain's one-member and tableless branches are `set_at`, and its TABLE branch reads
    `set_index`. The RUN branch is unchanged.
  - `fn_define` split into `ofs_fn_decide` (walks, no sink byte) and `ofs_fn_render` (fn_head ... fn_note_form).
    `ofs_fn_define_at` = decide + render; `ofs_fn_define` unchanged.
- kit.h: the accessors' declarations, `kit_ctx`, the by-value `kit_pres_run_span` prototype, `wf_at` (moved from
  window.h beside `kit_set_test`), `kit_back_bound`, `fn_plan` (with a forward `struct fn_row`), and the halves'
  prototypes. window.h: `wf_at`'s two lines removed.

`ask` is NOT a parameter of `ofs_fn_decide` (D77: it lands with its reader at LC-1b). No `site_rec.pc`, no `pc`
table, no `kit_ctx_chain`.

SITES vs the S24 addendum (17 sites by name). Touched, but not named in the list:
- generic.c `kit_back_bound` (new; extracted from `pred_test`, which is listed);
- ofsskip.c `set_at` and `set_index` (new; extracted from `verify_chain`, which is listed). `set_index` is this
  lane's own helper: the one spelling of the index temporary that `set_at` and the table branch share (the
  design's "same index temporary");
- presence.c `member_key` (a static helper whose `term[0]` read is one of the design's 10 reads, presence.c:77);
- compose.c `span_byte` (the static helper behind the design's two listed `span_byte` calls);
- kit.h's declarations of the accessors, `kit_ctx` and `kit_back_bound` (the list names only `fn_plan`, the
  halves and `wf_at`).
Every one is named in the design's LC-0 row ("The readers raised"). None is a site outside the design. Reported
for the manager to rule; not a STOP.

Checks, commits 0b655a815, a5276d848 and the CLAUDE.md commit:
- mech S691/S692/S695 re-anchored on `ofs_fn_render`'s first write (`x->body_fn`, `x`). Same intent; S695's AFTER
  uses the render half's locals `rung`/`names`/`nr`. S728's anchor survives unchanged.
- `python3 scripts/m6read_check_sab_anchors.py` named 4 more stale rows and 1 runner plant. Re-anchored, same
  intent: S1097 and S458 (presence.c set_leads through the accessor), S1107 (pres_layout_check's head line), S3111
  (the tableless set test, now in `set_at`) and its twin in memfn/tests/run_g2_pres.sh. Re-run: 0 stale, 0 bad
  runner plants.
- New plant rows S4650, S4651 (below); `make cloud-reweight KIND=mech` regenerated tests/ci/cloud_mech_shards.tsv.
  `tests/ci/cloud_population.sh` and `check_sab_reach_arms.py` (+ `--selftest`) are green.
- memfn/src/CLAUDE.md: presence.c's accessors, ofsskip.c's two halves.

## Byte identity

T's artifacts were built first, from a detached worktree of b35bbf85c under scratch (`T/`, plain build, and
`Ttrb/`, the trace build `CFLAGS="-O2 -g -DPCREC_CAND_TRACE -DMF_TRACE"`). That worktree is removed at handoff.

EMIT_SWEEP, T (`--ref-bin`) vs lane/lc0 (build/pcrec at e3b827bb8; later commits touch no C). Script:
docs/dev/lanes/lc0_evidence/sweep.sh. Every arm: argv population 8091, composition 489 files / 40 producing / 94
artifacts; `emit_sweep: DONE rc=0`; movers=0 and asymmetric=0 on every stream:

| arm | streams | movers / asymmetric | elapsed |
|---|---|---|---|
| plain, byte base | c-default, c-vm, emit-ir, composition | 0 / 0 | 147 s |
| plain, `-e utf8` base | c-default, c-vm, emit-ir, composition | 0 / 0 | 165 s |
| `-fcomments`, byte base | c-default, c-vm, composition | 0 / 0 | 254 s |
| `-fcomments`, `-e utf8` base | c-default, c-vm, composition | 0 / 0 | 390 s |
| `-fcomments -fmemfn-simd=x86-64`, byte | c-default, c-vm | 0 / 0 | 328 s |

The `-fcomments` arms print `differ=5651/5651` per stream. That is the comment arm against its own base,
identical on both sides, not a T-vs-lane mover. `--no-differ-floor` is waived as in r254's prototype sweep.

THE WITNESSES (PREMISE TEST 3 and 4), docs/dev/lanes/lc0_evidence/witness.sh, output in `witness_lc0.out`. Each of
`a.*z`, `[a-c]z.{0,3}done`, `z\w*done`, `(?<=item )done` and `(?<=abc)z` is compiled by T and by the lane, plain and
`-fcomments` (`.c` and `.h`, cmp'ed), and its `PCREC_MF_ROUTE_TRACE=1` MFTRACE stream from each trace build is
diffed. Verdict: IDENTICAL on all 5, including stderr and exit codes. Trace records: 3946, 10631, 31689, 16699 and
1166, all equal. `(?<=item )done -fcomments` puts the NECESSARY-RUN comment at line 183, `rx_reqrun__body` at 189
and the selector at 203, as PREMISE TEST 4 found at T.

THE SPLIT OVER EVERY CALLER of `fn_define`:
- `ofsskip_define` and `b_fn_define` reach `ofs_fn_define_at`, which is decide then render with nothing between.
- `precheck_define` crosses `run_comment` only.
All three populations are inside the sweep above: OFS FIND sites, window E-find sites, and pre-check FUNC parts in
the `-fcomments` arms.

## Plants

Ids from R1 (S4650-S4653): S4650 and S4651 are used, S4652 and S4653 are spare. Each plant was built in a scratch
`git archive` copy of the tip with the row's exact SAB_BEFORE -> SAB_AFTER edit (`plant_head/`, `plant_split/`,
`make -j4 CC=gcc-16`).

S4650 `pctx-head-is-landmark` (compose.c: pres_layout_check's `head = kit_pres_landmark(s, c)`). RED.
- The witnesses (`lc0_evidence/witness_plant_S4650.out`): 4 of 5 refused at mf_define, as PREMISE TEST 3's
  `rev1sub` column predicts:
  - `a.*z`: "no run is tested and a member is verified, yet no presence link is the HEAD";
  - `[a-c]z.{0,3}done` and `(?<=item )done`: "its first part is not the HEAD member its presence links lead with";
  - `z\w*done`: "its run part (the FUNC part the kit derives) is not where the run's tested link orders it".
  The control `(?<=abc)z` compiles byte-equal to T.
- emit_sweep T vs the plant, plain byte (`NB=.../plant_head/build/pcrec TAG=head ARMS=plant_plain
  docs/dev/lanes/lc0_evidence/sweep.sh`):
  - c-default `population=8091 both_ok(reach)=6361 both_refuse=670 movers=0 asymmetric=1060`;
  - c-vm `asymmetric=4197`;
  - `emit_sweep: DONE rc=1`.
- Mech row: harness arm over tests/litscan/spanarms.rxt, SAB_EXPECT=DETECTED (measured under "G2 and mech").

S4651 `pctx-split-order` (precheck.c: `ofs_fn_render` before `run_comment`). RED at the LC-0 gate, which is its
detector.
- Command: `NB=/var/tmp/pcrec-claude/scratch/lc0/plant_split/build/pcrec TAG=split ARMS="plant_cmt plant_plain"
  docs/dev/lanes/lc0_evidence/sweep.sh`. Its `plant_cmt` arm is `emit_sweep.py --ref-bin T/build/pcrec --bin
  plant_split/build/pcrec --streams c-default,c-vm --extra=-fcomments --no-differ-floor`.
- Its output, `-fcomments` on both sides:
  - c-default `population=8091 both_ok(reach)=7421 both_refuse=670 movers=771 asymmetric=0`;
  - c-vm `movers=2136 asymmetric=0`;
  - `emit_sweep: DONE rc=1`;
  - the first mover's diff begins `-/* [OPT-REQPOS] THE NECESSARY-RUN SEARCH: ...`.
- The plain arm (`plant_plain`, no `-fcomments`): movers=0 on every stream, `DONE rc=0`, so the plant is visible in
  the `-fcomments` arm only, as r254 said.
- The witness (`lc0_evidence/witness_plant_S4651.out`): `(?<=item )done -fcomments` differs from T (`DIFF witness 4:
  4.cm.c`; `rx_reqrun__body` at 183, the selector at 197 and the comment moved to 202). `[a-c]z.{0,3}done` and
  `z\w*done` -fcomments differ too. Every plain artifact is equal.
- The mech row is declared `SAB_EXPECT=UNDETECTED` because NO standing suite pins the comment's position. Its
  standing detector is owed with LC-1b's COMMENTS-OPEN RENDER (`pctx-comment-before-decide`); the row's header
  says to flip it then. A question for the manager: whether a standing check should come sooner.

## G2 and mech

MECH on the Mac, at e3bb6e1a0 (`PCREC_BOXLOCK=0 CC=gcc-16 MECH_SCRATCH=... bash tests/mech/run_sabotage_matrix.sh S691
S692 S695 S4650 S4651`; log `lc0_evidence/mech_mac.log`). Trailer: `== mech run COMPLETE: 5 rows (unexpected: 0,
undetected: 1, unreached: 0, anomalies: 0, ...) at e3bb6e1a0... ==`, rc 0.
- S691: DETECTED. reach:ok(1/1), memfnstamps:42fail/32pass, memfnarms:16fail/382pass.
- S692: DETECTED. Same cells.
- S695: DETECTED. Same cells.
- S4650: DETECTED. pop:spanarms.rxt `(?<=item )done`=2, reach:ok(2/2), corpus:2660fail/533pass.
- S4651: UNDETECTED (EXPECTED, declared). reach:ok(2/2), corpus:0fail/3193pass. Its red is the gate's, under
  "Plants".
The re-anchored S1097, S458, S1107 and S3111 were NOT run as mech rows here. They are in the Linux leg. Their anchors
resolve (`m6read_check_sab_anchors.py`: 1760 rows, 0 stale; 89 runner plants, 0 bad).

OTHER MAC CHECKS (lane tip build; logs in /var/tmp/pcrec-claude/scratch/lc0/):
- `make strict`: rc 0 ("whole tree compiles clean with -Werror -Wshadow; the kit's target table check passes").
- `make test-registry`: rc 0 (PC-3 included; DD-11.3: 0 disagreements).
- `make test-codegen`: rc 2 ON THE MAC, and identical to T. 20/23 scripts pass. The 3 red scripts were run alone at
  T (scratch worktree) and at the lane, with the SAME `^FAIL` lines:
  - run_size_term.sh: 1 FAIL, K100 (python 3.9's `re` refuses the possessive, "multiple repeat");
  - run_case_spelling_identity.sh: 33 FAILs ("empty .text", the Mac's object reader);
  - run_residual_twins.sh: 2 FAILs.
  All three are box-environmental, not this change. `[SABANCHOR]` (inside test-codegen) PASSES: 1760 rows, 89
  runner plants.
- Kit quick self-tests: test-memfn-arms 398/0, test-memfn-link 12/0 (the R-28 stack bar), test-memfn-finder
  28965/0, test-memfn-rows 118/0, test-memfn-stamps 39/0, test-memfn-deleg 14/0 (passed/failed).
- `tests/ci/cloud_population.sh` (after `make cloud-reweight KIND=mech`): mech 90 shards hold 1760 ids exactly
  once. `scripts/check_sab_reach_arms.py` and its `--selftest`: green.

G2 (`make test-memfn-g2`, the quick tier: run_g2.sh, which runs the WINDOW family 4w and the PRESENCE family 4p):
RED ON THE MAC, IDENTICAL TO T.
- Totals: `checks passed: 70249049`, `checks failed: 10` at the lane AND at T. T was run by `make test-memfn-g2` in the
  scratch T worktree.
- The `failures:` lists diff EQUAL (`lc0_evidence/g2.failures.txt`, `g2.T.failures.txt`):
  - the five SIMD-family arms (x86 levels on an arm64 host);
  - the window family plain and traced, 2 each: `floor default loops report: 5 < 7` and `floor head 64 loops
    report: 5 < 7`. Also red in a standalone run_g2_win.sh at T: 30211 passed, 2 failed;
  - find-any (`population kernels 40 < floor 96`, `sites 160 < floor 384`);
  - one-member, and rows (b) (`fn/mfind-w16 fn/mfind-w32` never chosen).
  All are host-family floors (aarch64 Mac). None is this change.
- The PRESENCE family, the one LC-0's accessors and split feed: `PASS: presence family (checks passed: 5623799)` at
  both.
- The window family's answer checks pass: 30211 checks, the only reds being the 2 floors.
- G2 on the Linux box (x86 host, where those floors are met) rides main's `make test` leg.

## Linux legs for main

There is no box queue on the Mac, so these are main's to queue on the Linux dev box, at lane/lc0's tip (STATE AT
HANDOFF):
1. `make test` on the branch: the pcrec-test skill, `normal lane/lc0`. On the box, from a checkout of the tip:
   `make -j16 && make test` (verdict: no `*** [(Makefile:N: )?test-` line).
2. mech, the re-anchored and new rows, from a checkout of the tip, committed and clean:
   `bash tests/mech/run_sabotage_matrix.sh S691 S692 S695 S1097 S458 S1107 S3111 S4650 S4651`
   Expected: S691, S692, S695, S1097, S458, S1107, S3111 and S4650 DETECTED; S4651 UNDETECTED (declared).
   Cloud form: `scripts/cloudrun --owner main --kind mechrows --rows
   S691,S692,S695,S1097,S458,S1107,S3111,S4650,S4651 --name lc0-mech`.
3. G2's pres runner plant S3111, re-anchored in memfn/tests/run_g2_pres.sh:
   `bash memfn/tests/run_g2_pres.sh --plant S3111` (must red by its oracle detector).

## Charter vs committed

| gate item (design's LC-0 row + brief) | artifact | verdict |
|---|---|---|
| accessors `kit_pres_member_term`, by-value `kit_pres_run_span`, `kit_pres_ctx` (w 0), `kit_pres_head` (loop moved), `kit_pres_landmark` | presence.c, kit.h (e3b827bb8) | done |
| `kit_back_bound`; `set_at` through `wf_at`, declaration window.h -> kit.h; table branch on the same index | generic.c, ofsskip.c, kit.h, window.h (e3b827bb8) | done |
| every reader through them (10 member reads, 4 run-span callers, pres_layout_check's head) | presence.c, finder.c, compose.c, window_parts.c, precheck.c | done |
| `ofs_fn_decide`/`ofs_fn_render` + `fn_plan`; precheck_define decides before `run_comment`; `ofs_fn_define(_at)` = decide + render | ofsskip.c, precheck.c, kit.h | done (`ask` deferred to LC-1b, D77) |
| byte identity, emit_sweep both bases incl. `-fcomments` | Byte identity table; `lc0_evidence/sweep_lc0.*.log` | 0 movers on 5 arms |
| the 5 PREMISE TEST 3 witnesses compile to T's bytes | `lc0_evidence/witness_lc0.out` | IDENTICAL |
| plant `pctx-head-is-landmark` red | S4650; `witness_plant_S4650.out`; `sweep_head.plant_plain.log`; mech | RED (4/5 refused; asymmetric 1060/4197; mech DETECTED) |
| split's identity over every caller: `(?<=item )done -fcomments` byte-equal, MFTRACE record-equal | `witness_lc0.out` (cmp of .cm.c/.cm.h and .trace) | IDENTICAL |
| plant `pctx-split-order` red | S4651; `sweep_split.plant_cmt.log`; `witness_plant_S4651.out` | RED at the gate (movers 771/2136); mech declared UNDETECTED |
| G2 green, window passes included | G2 section | see G2 |
| mech S691, S692, S695 re-anchored, shown DETECTED | 0b655a815; `mech_mac.log` | DETECTED (Mac) |
| make, make strict, test-codegen, test-registry, kit quick self-tests (Mac) | G2 and mech section | green; test-codegen's 3 Mac reds identical at T |
| Linux make test + mech rows | Linux legs for main | main's to queue |

## STATE AT HANDOFF

- STATE: done. Branch lane/lc0. Tip: the commit carrying this report (`git -C worktrees/lc0 log -1`; named in the
  handback). Code tip e3b827bb8, unchanged since; later commits are checks, docs and evidence.
- Rulings applied: R1 (S4650-S4653; S4650/S4651 used; code round r255), the only entry in lc0_rulings.md.
- OWED: none (the Linux legs are main's: "Linux legs for main").
- Mac suite lock worktrees/.mac-suite.lock: released. Scratch T worktree (`git worktree add --detach`): removed and
  unregistered.
- Summary drift (`summary_lint.py --drift`) names docs/summary/checkers_lookaround.md and search_kit.md. Both
  drifted on anchors this lane did not move (flipcand_arch.md's S24 addendum, memfn/docs/requests.md, before T), so
  they are not this lane's to fix.
- Open for the manager:
  - S4651's standing detector (UNDETECTED by every suite until LC-1b's comments-open render);
  - the five sites named only through their parent function ("What changed").
