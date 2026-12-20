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
- No pcrec byte moves; no `MF_SITE_ABI` move (still 31). Validation (Mac, all run): byte sweeps 0 movers x3; G2 list equal to the base, presence PASS; mech 6/6 DETECTED;
  plant census 245/0; strict, reach, quick self-tests green; cloud_population PASS after the reweight.

## Fixes by finding

Commits: a7fb9748b (code), 6cb84dc20 (checks, docs, mech, shards), b51719a2d (report draft, history index); the final
report commit follows.

- **F1 (a)** memfn/src/compose.c `window_route`: `kit_presence_check(site)` between `wf_parts_check` and
  `wf_parts_prepare` (under `wf_has_parts`). The whole check rather than only the run's bounds: the parts'
  preparation reads members too (Entry-point order), and the check's verdict on the unprepared site equals site_check's
  on the prepared one (the preparation rewrites a part's `nterm`/`term`/`need`/plan/ranking/window fields, none of the
  presence facts `pres_pred_clear` reads; `pspans`, `head_max`, `pres_proof` untouched), so a site that passed still
  passes and only the refusal's position (and its message prefix: no "(the window family's plan, translated)") moves.
  kit.h's kit_presence_check comment names the second call site.
- **F1 (b)** memfn/src/presence.c: `kit_pres_ctx` returns with no set filled where `w > MF_MAX_BACK` OR (the run) `w >
  len`; `kit_pres_run_span` returns an all-zero view (`len` 0, `set`/`table_ref` NULL) where `w > len`. Measured alone
  (scratch, (a) disabled, rebuilt, ASan driver drv2): `start -5` and `start -20` no longer fault; both refused by
  ANOTHER rule ("a derived run part where the run's presence link is not tested"), which is what S4664 detects.
  presence.c's comment over kit_pres_ctx rewritten (the refusal's entry points; what a bypass reads: no set, no view,
  never a wrapped length).
- **F1 rows** memfn/tests/g2/g2_pres_gen.c `ctx_refuse_derived` + two rows; each entry in its own fresh art;
  mf_pres_ports and mf_ask by -1, mf_define and mf_emit by the rule's text. `G2PCTXREF derived run part: ...` lines.
- **F2** memfn.h THE PRESENCE CLASS MEMBER paragraph and landctx_design.md's MEMBER bullet: a context term's
  `ppm_lo`/`ppm_hi` are UNREAD (no kit reader, D77); "each OTHER constant is refused where it is not true".
- **F3** memfn/src/window_check.c `wf_old_fields`: refuses a `preds[]` entry's `span_class` PRESENCE or `ctx_exact`,
  `npspan`/`pspans`, `head_max`, `pres_proof` (any field nonzero), each with its own text. Exactly the ruled list:
  then, by the kit manager's ruling R1 (rulings file), `preds[]`'s `omin` and `member_order` too, in the same clause
  and text (432b20c73), so memfn.h's PRESENCE CLASS header ("each must be 0 on `pred` and `preds[]`, refused
  otherwise") holds as written on a window site. The memfn.h
  `ctx_exact` comment and integration.md's `[R-55 LC-1a]` block now say which check refuses what on a window site
  (and the block states F1's "before any reader on every entry point"). G2-W control block: 10 cases (the three `pred`
  ones, `preds[].ctx_exact`, `preds[].span_class`, `pspans`, `head_max`, `pres_proof`, and R1's `preds[].omin`,
  `preds[].member_order`), each held to ITS rule's text; run_g2_win.sh's equality 3 -> 10. Corpus: the byte sweeps show no mover and no new refusal, so pcrec states none of
  these on a window site (STOP rule not triggered).
- **F4** g2_pres_gen.c: `g_ctx_refused` counts the pass (ctx_refuse and ctx_refuse_derived), printed as `refused=`;
  run_g2_pres.sh `CTX_TABLE="cases:33 admitted:8 refused:25"` (31 + the 2 F1 rows; 23 + 2 refusals) with its comment
  rewritten; `cv()` anchored on `'^G2PCTX '`; REACH-G2P-CTX-TABLE's threshold 31 -> 33; S4660's header corrected.
- **F5** run_g2_win.sh: `grep -q '^G2WCTX refused ctx_exact: '`, comment says it rests on S4662's own witness.
- **F9** presence.c, beside kit_pres_ctx: `_Static_assert(MF_MAX_BACK <= 8, ...)`.
- **F10** compose.c pres_member_ctx: PRECONDITION `nterm` >= 1, and why it holds.
- **F11** memfn/docs/trace_format.md: `pbits` per position, `bits` their SUM.
- Sites touched beyond the review's named ones: kit.h (kit_presence_check's comment), the history index entry,
  tests/ci/cloud_mech_shards.tsv (reweighted for the two new rows), REACH-G2P-CTX-DERIVED / REACH-G2W-CTX-PREDS.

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

`python3 -I /var/tmp/pcrec-claude/scratch/lc1afix/synall.py <worktree> synall.tsv` at the tip (every mech row whose
edits all lie in memfn/src/*.c, applied to a copy and `gcc-16 -fsyntax-only`): **rows checked 245; failing 0** (243 at
the review's subject + S4664 + S4665). `tests/ci/cloud_population.sh`: first red (S4664, S4665 DROPPED: in no shard),
then `make cloud-reweight KIND=mech` (predicted wall 2586 s -> 2586 s, 90 shards) and PASS (1766 ids once; axes, ubsan,
asan PASS). `scripts/check_sab_reach_arms.py --selftest`: green (122 arms). `scripts/m6read_check_sab_anchors.py`:
"all runner plants apply".

## Detection

`PCREC_BOXLOCK=0 bash tests/mech/run_sabotage_matrix.sh S4660 S4661 S4662 S4663 S4664 S4665` at b51719a2d (log
/var/tmp/pcrec-claude/scratch/lc1afix/mech.log): `mech run COMPLETE: 6 rows (unexpected: 0, undetected: 0, unreached:
0, anomalies: 0 ...)`, rc 0.

| row | file | reach | suite verdict |
|---|---|---|---|
| S4660 | compose.c | ok (REACH-G2P-CTX-TABLE) | g2pres 10 fail / 2815061 pass: DETECTED |
| S4661 | presence.c | ok (REACH-G2P-CTX-TWIN) | g2pres 10 fail / 2815061 pass: DETECTED |
| S4662 | window_check.c | ok (REACH-G2W-CTX-OLDFIELDS, now anchored) | g2win 13 fail / 21937 pass: DETECTED |
| S4663 | compose.c | ok (REACH-G2P-CTX-TABLE) | g2pres 10 fail / 2815061 pass: DETECTED |
| S4664 (NEW, F1) | compose.c | ok (REACH-G2P-CTX-DERIVED) | g2pres 10 fail / 2815061 pass: DETECTED |
| S4665 (NEW, F3) | window_check.c | ok (REACH-G2W-CTX-PREDS) | g2win 13 fail / 21937 pass: DETECTED |

R1 RE-RUN at 432b20c73 (the clause widened, S4665 re-planted): `run_sabotage_matrix.sh S4662 S4665` (log scratch
mech_r1.log): `COMPLETE: 2 rows (unexpected: 0, undetected: 0, unreached: 0, anomalies: 0 ...)`, both DETECTED
(g2win 13 fail / 21937 pass each). G2-W standalone (`bash memfn/tests/run_g2_win.sh`, log scratch g2win_r1.log): rc 1,
`checks passed: 30212`, `checks failed: 2`, the only FAIL lines the two Mac floors (`loops report: 5 < 7`), so the
G2WCTX 10-of-10 equality held. Plant census `synall.py`: 245 rows, 0 failing. `make strict` rc 0. drv3 at 432b20c73:
`preds[0].ctx_exact` / `span_class PRESENCE` refused by the widened `preds[]` rule, controls admitted.
m6read_check_sab_anchors and check_sab_reach_arms --selftest green.

S4664's failing direction measured at kit level too (Fixes, F1 (b)): with the window_route call disabled, the derived
rows' define is refused by "a derived run part where the run's presence link is not tested", not by its own rule.
Reach probes on the clean tip (`run_g2_pres.sh --reach`, `run_g2_win.sh --reach`): REACH-G2P-CTX-TABLE n=33,
REACH-G2P-CTX-DERIVED n=2, REACH-G2P-CTX-TWIN n=178, REACH-G2W-CTX-OLDFIELDS, REACH-G2W-CTX-PREDS.

G2 (`make test-memfn-g2`, quick tier) at b51719a2d (before R1), log /var/tmp/pcrec-claude/scratch/lc1afix/g2_tip.log: rc 2, `checks
passed: 70249049`; its `failures:` list diffs EQUAL to the base's Mac-host list (the lc1a lane's G2 log of the same kit
code, /var/tmp/pcrec-claude/scratch/lc1a/logs/g2_lane.log): five SIMD-family arms; window plain and traced 2 each (`floor
default loops report: 5 < 7`, `floor head 64 loops report: 5 < 7`, the only FAIL lines in the window sections, so the
G2WCTX equality, then 8 of 8, held; R1's 10 of 10 below); find-any 1; one-member 1; rows (b) `fn/mfind-w16 fn/mfind-w32`. `PASS: presence family
(checks passed: 5623831)` (5623827 at the base per the lc1a report): the CTX_TABLE equality `cases:33 admitted:8 refused:25` held on
every pass (a miss is a `note`, which fails the family).

Other Mac checks at the tip: `make strict` rc 0; test-memfn-reach 20/0; test-memfn-arms 398/0; test-memfn-link 12/0;
test-memfn-finder 28965/0 (last line; every sub-check 0 failed); test-memfn-rows 118/0; test-memfn-stamps 39/0;
test-memfn-deleg 14/0. Repros at the tip (ASan+UBSan, scratch `repro/`): drv2 every case refuses cleanly, no sanitizer
report (start -5: "OWN length", start -20: "deeper than MF_MAX_BACK", ports -1, ask -1); drv3 `preds[0].ctx_exact` and
`preds[0].span_class PRESENCE` refused by the new `preds[]` rule, controls admitted. mf_emit on the F1 sites is driven
by G2's derived rows (drv2 calls no mf_emit).

## Byte identity

scripts/emit_sweep.py, the LC-1a lane's shape (scratch `sweep.sh`): ref = `git archive 9ace1f22d` built in scratch
(`make -j8 CC=gcc-16`), bin = the tip's build/pcrec, `--jobs 8`, `PCREC_BOXLOCK=0`:
- plain byte (`--streams c-default,c-vm,emit-ir,composition`): rc 0; every stream `movers=0 asymmetric=0`
  (8091 argv; composition 489 files), self-check passed.
- plain utf8 (`--extra-base='-e utf8'`): rc 0; every stream `movers=0 asymmetric=0`.
- `-fcomments` byte (`--streams c-default,c-vm,composition --extra=-fcomments --no-differ-floor`): rc 0; every stream
  `movers=0 asymmetric=0`.
Logs: /var/tmp/pcrec-claude/scratch/lc1afix/sweep/lc1afix.{plain_byte,plain_utf8,cmt_byte}.log.
R1 re-run at 432b20c73, plain byte: rc 0, every stream `movers=0 asymmetric=0` (8091 argv, 489 composition files),
self-check passed (sweep/lc1afix_r1.plain_byte.log): the corpus states no `preds[]` omin/member_order on a window site
(R1's STOP condition not met). The utf8 and `-fcomments` arms ran at b51719a2d, before R1 (a kit refusal-only change). No stamp moved (stamps
are artifact text). `MF_SITE_ABI` unchanged (31).

## Linux legs for main

Run on the Linux dev box at the lane tip (from the worktree root, after `make -j16`):

    make strict
    make test-memfn-g2            # presence family PASS; G2PCTX ... cases=33 admitted=8 refused=25; G2WCTX 10 of 10
    bash tests/mech/run_sabotage_matrix.sh S4660 S4661 S4662 S4663 S4664 S4665   # all DETECTED
    make test-memfn-reach
    bash tests/ci/cloud_population.sh

plus main's usual merge gate (make test, full mech at the batch gate).

## Charter vs committed

| ruled item | committed |
|---|---|
| F1 (a) bounds before any reader, every entry, window_route before wf_parts_prepare, mf_emit included | done: the whole kit_presence_check (a superset of the bounds), a7fb9748b |
| F1 (b) kit_pres_ctx / kit_pres_run_span refuse-safe | done, a7fb9748b |
| F1 presence.c comment | done |
| F1 G2-P derived rows via mf_define, mf_ask, mf_emit, mf_pres_ports | done: 2 rows, 6cb84dc20 |
| F1 mech S4664 | done, DETECTED |
| F1 entry-point x reader order table | "Entry-point order" |
| F2 re-word (memfn.h, design MEMBER bullet) | done |
| F3 wf_old_fields refusals + one G2-W row each + two sentences | done; plus mech S4665 (the brief's optional id) |
| R1 (rulings file): window `preds[]` `omin`, `member_order` refused, one G2-W row each | done, 432b20c73; S4665 re-planted over the whole clause (two edits) |
| F4 refused count, CTX_TABLE, S4660 header, cv() anchor | done: `cases:33 admitted:8 refused:25` |
| F5 anchored grep + comment | done |
| F9 static assert, F10 comment, F11 gloss | done |
| STOP rules | none fired: 0 byte movers, `MF_SITE_ABI` 31, the corpus states none of F3's fields, premises held |

The question this report first left open (a window site's `preds[]` `omin`/`member_order`) was ruled R1: add the two
clauses; done. Rulings file: R1 is its only entry, applied.
`scripts/summary_lint.py --drift`: 2 drifted summaries (checkers_lookaround.md on [FLIP-LOSSES]/flipcand_arch.md;
search_kit.md on memfn/docs/requests.md/[FLIP-LOSSES]), neither anchor touched by this lane: not mine to fix.

## STATE AT HANDOFF

STATE: done. Branch lane/lc1afix, tip = the commit carrying this report (sha in the handback message); code at
a7fb9748b + R1's 432b20c73, checks at 6cb84dc20 + 432b20c73. Rulings file: last entry applied R1. Suite lock released.
OWED: none
