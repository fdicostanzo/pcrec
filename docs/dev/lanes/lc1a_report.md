# lc1a report: R-55 unit LC-1a (the widened presence entry, `MF_SITE_ABI` 31)

Lane lc1a (opus), 2026-12-19. Branch lane/lc1a, cut from the kit branch lane/memfn-lc0 at base B = 9a57d395d (LC-0
and its r255 fixes). Design of record: docs/design/memfn/landctx_design.md rev 3.1, "The statement" and the LC-1a
row of "Units". Site list: flipcand_arch.md's S24 addendum (LC-1a row, 10 sites). Rulings file:
docs/dev/lanes/lc1a_rulings.md (R1 applied). Box: the Mac (aarch64, gcc-16). Evidence scratch:
/var/tmp/pcrec-claude/scratch/lc1a/ (not committed).

## Summary

LC-1a is built as "The statement" specifies, in one seam commit (630f6dabb) carrying the `MF_SITE_ABI` 30 -> 31
bump and every re-pin, plus a mech-rows commit (033a3f4d7). It is a kit SEAM event, not a pcrec `abi` event (D207):
no pcrec byte or stamp moved and nothing in pcrec states a context. Results:
- emit_sweep B vs lane/lc1a: 0 movers, 0 asymmetric on plain byte, plain utf8 and `-fcomments` byte (the
  `-fcomments` arm re-run on a quiet box after two ref-side compile timeouts under G2 load; see "Byte identity").
  `MF_SITE_ABI`'s number is printed nowhere in emitted text.
- G2 (`make test-memfn-g2`): red on the Mac exactly as at B. The `failures:` lists are EQUAL (host floors), the
  totals are equal (`checks passed: 70249049`), and the PRESENCE family PASSES (5623827 checks vs 5623799 at B: the 28
  new LC-1a checks are 7 per pass over 4 passes).
- The G2 refusal table: 23 refusals, each refused by ITS rule, including L = 0 and L = 1 at w = 1 and w = 2 and
  w = MF_MAX_BACK + 1 for both kinds (r255 F10). Plus 8 admissions and 3 wf_old_fields witnesses in G2-W.
- THE TWIN: about 290 sites per pass are defined with their statement WIDENED (member and run contexts of w 1..8)
  in a fresh art, and each is byte-equal to its plain site (text, uses, helpers, links, run reply, form).
- `make strict`, test-registry, test-memfn-reach and the kit quick self-tests are green. test-codegen has the same 3
  Mac reds as at B (identical `FAIL` lines).
- The plant compile census: 243 rows, 0 failing. Mech rows S4660-S4663 (new): see "Plants and mech".
- Register row 47's trigger is ANSWERED with main's ruling Q-2, verbatim: "[ARV-10-ONE-DENY]'s trigger fires at
  LC-1a: considered, NOT bundled, trigger kept" (docs/dev/guide/architecture.md row 47's status cell).
STOP rule: not triggered. Every premise held. No site outside S24's LC-1a list changed beyond what main ruled
(F10's kit_pres_ctx and kit.h comment); see "What changed". One reading is flagged for the manager: the PCTX record
is format-only at LC-1a (below).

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

Seam commit 630f6dabb (the bump and every re-pin in ONE commit, as the brief requires):
- memfn/include/memfn.h: `MF_SITE_ABI` 31 with its history entry. `mf_pred`: THE PRESENCE CLASS gains the widened
  MEMBER (w + 1 terms; context terms OPTIONAL, one position, offsets -w..-1, non-empty, no table) and `ctx_exact` in
  its "0 elsewhere" list; `omin`'s note names position 0 = span index w on a widened run; THE RUN paragraph re-worded
  (`start` -w, `len` w + L, L = `len` + `start` the run's OWN length, 2 or more, the MF_WSPAN_POS cap on `len`, the
  core over every index); `uint8_t ctx_exact` appended LAST after `wfloor`. `mf_run_reply`: its indexes are the run's
  OWN positions and `n` is L. `mf_site.pspans`' member description notes the context terms.
- memfn/src/compose.c: `pres_pred_clear` and `pres_span0_clear` refuse `ctx_exact`. `pres_run_check`: `start` in
  -MF_MAX_BACK..0 (two refusals: `start > 0`, and `start < -MF_MAX_BACK`, r255 F10), L = `len` + `start` >= 2 (the
  floor re-based), `len <= MF_WSPAN_POS` kept on the span, `ctx_exact >> w` refused. The kept core/set/table checks
  read every span index, so their domain covers the context unchanged. New `pres_member_ctx` (the member's context
  rules, F10's depth bound first), called by `kit_presence_check` before `pred_kinds`, which replaces the old
  `nterm != 1` refusal; the member's own term is read at `term[nterm - 1]`.
- memfn/src/window_check.c `wf_old_fields`: refuses `omin`, `member_order` and `ctx_exact` on a window site's host
  `pred` (the third clear site; the omin/member_order gap closed in the same hunk).
- memfn/src/presence.c `kit_pres_ctx` (r255 F10, ruled for LC-1a): NO CLAMP. `w` is the stated length (the run's
  `-start`, a member's `nterm - 1`), `exact` = `ctx_exact`. Were the composer's refusal bypassed (w > MF_MAX_BACK),
  the view keeps the stated `w` and fills no set (all NULL): `kit_pres_run_span` still steps over exactly w (the run's
  own positions stay right) and a context reader faults on NULL rather than reading a clamp. This is a library, so no
  `abort()` (coding.md §1.1). `kit_pres_member_term`'s nterm-0 fallback: KEPT, by choice. It fails CLOSED: the composer
  routes every `nterm` 0 entry to the run's rules, so no admitted member reaches it, and a misdirected call on the run
  reads its zeroed `term[0]`, an EMPTY set (`kit_pos_first` -1, count 0), which no member reader can take for a byte.
  Its comment now says so.
- memfn/src/kit.h: `kit_ctx`'s comment (no LC-0 "0 until LC-1a" wording; the composer admits w 0..MF_MAX_BACK; no
  clamp; no row reads a context before LC-1b).
- memfn/docs/trace_format.md: "The landmark context (PCTX)": the record's format with its PC2-only first form.
  READING FLAGGED: no code writes it at LC-1a. Its writer is the define's close (`kit_pc_close`, compose.c
  `define_sel`), an LC-1b site in S24's addendum; writing it here would edit a site outside the LC-1a list beyond a
  one-line reader (the STOP rule), and before the `pc` table there is no decision to record. The section says so.
- docs/design/memfn/integration.md §14.0: an `[R-55 LC-1a]` block with the widened entry (§14 has no other presence
  paragraph to extend; §14.0 is where the seam's shapes and earlier `MF_SITE_ABI` steps are recorded).
- memfn/NOTES.md: the current-value line re-pinned to 31 with its entry.
- docs/dev/guide/architecture.md register row 47: status cell records the trigger FIRED and ANSWERED (Q-2 verbatim).
- docs/design/memfn/landctx_design.md: ruling R1, 42/38 -> 45/41 at Q-10 (two places), citing main 1852c5f75.
- G2: memfn/tests/g2/g2_pres_gen.c (the ctx table and the twin, on their own RNG stream so no existing draw,
  site, rate or floor moves; the twin is skipped on the trace pass so the G2SITE join is untouched, r254 FIXIND-1),
  memfn/tests/run_g2_pres.sh (CTX_TABLE equality and FLOOR_CTX floors), memfn/tests/g2/g2_win_gen.c and
  memfn/tests/run_g2_win.sh (wf_old_fields' three witnesses, held 3 of 3).
Mech commit 033a3f4d7: rows S4660-S4663, reach tokens `REACH-G2P-CTX-TABLE`, `REACH-G2P-CTX-TWIN`,
`REACH-G2W-CTX-OLDFIELDS`, tests/ci/cloud_mech_shards.tsv reweighted (`make cloud-reweight KIND=mech`; the tool
reshuffles the whole table).

SITES vs S24's LC-1a list (memfn.h `mf_pred`, `mf_run_reply`, `MF_SITE_ABI`; compose.c `kit_presence_check`,
`pres_run_check`, `pres_pred_clear`, `pres_span0_clear`; window_check.c `wf_old_fields`; trace_format.md;
integration.md §14). Touched OUTSIDE the list, as r255 F5 did: presence.c `kit_pres_ctx` and `kit_pres_member_term`'s
comment, kit.h `kit_ctx`'s comment (all r255 F10, ruled to LC-1a by main); compose.c's NEW static `pres_member_ctx`
(extracted from `kit_presence_check`'s member branch, which the list names); memfn.h `mf_site.pspans`' comment (one
clause); memfn/NOTES.md (a reader of the number, D94); architecture.md row 47 (the brief); landctx_design.md (R1);
the G2 and mech files (checks, which no site map lists).

## Byte identity

emit_sweep, the LC-0 shape (script: /var/tmp/pcrec-claude/scratch/lc1a/sweep.sh), ref = B's build
(`git archive 9a57d395d`, built with `make -j8 CC=gcc-16` in scratch), bin = the lane tip's build:
- plain byte (`--streams c-default,c-vm,emit-ir,composition`): rc 0, every stream `movers=0 asymmetric=0`
  (population 8091 argv, 489 composition files), self-check passed.
- plain utf8 (`--extra-base='-e utf8'`): rc 0, every stream `movers=0 asymmetric=0`.
- `-fcomments` byte (`--streams c-default,c-vm,composition --extra=-fcomments --no-differ-floor`): first run rc 1
  with `movers=0` but 2 FAILED CELLS, both `side=ref cause=timeout` on one deeply nested `(?:(?:...` pattern (the
  REFERENCE binary timing out while G2 ran beside it, not a compare); re-run alone (TAG lc1a_r2): rc 0, every stream
  `movers=0 asymmetric=0`, self-check passed. Logs: scratch sweep/lc1a.*.log, sweep/lc1a_r2.cmt_byte.log.
- The stamp lines (`<PREFIX>_MEMFN_*`) are artifact text, so 0 movers is their identity too. `MF_SITE_ABI` is printed
  by no writer: `git grep -n 'MF_SITE_ABI' -- src cli lib` has one code use, memfn_sites.c `s->abi = MF_SITE_ABI;`,
  and the kit uses it only in comparisons and refusal texts.
The kit's own identity check of the seam is THE TWIN (G2, below): widened statements render byte-equal to plain ones.

## Refusals and G2

THE REFUSAL TABLE (memfn/tests/g2/g2_pres_gen.c `ctx_table`, G2's presence family; G2's general refusal table in
g2_gen.c has no presence baseline, so the presence family hosts it). Each case states a fixed ALL_PRESENT site
(member 'x', run "abc"), perturbed; `mf_pres_ports` must refuse AND `mf_define`'s error must contain the rule's own
text, so another refusal is no pass. Held by equality in run_g2_pres.sh (`CTX_TABLE="cases:31 admitted:8"`), every
pass. Witness -> the refusal text it must name:
- member context EMPTY set -> "context term states the EMPTY set";
- member context term REQUIRED -> "context term is OPTIONAL";
- member context RUN term -> "context term is ONE position";
- member offsets -3,-1 (w 2) and -1,-2 (descending) -> "offsets -w..-1";
- member context table_ref 1 -> "context term offers no table";
- member w = MF_MAX_BACK + 1 (r255 F10) -> "deeper than MF_MAX_BACK";
- run w = MF_MAX_BACK + 1 (r255 F10) -> "deeper than MF_MAX_BACK";
- run L = 0 at w = 1 (start -1 len 1), L = 1 at w = 1 (start -1 len 2), L = 0 at w = 2 (start -2 len 2), L = 1 at
  w = 2 (start -2 len 3) -> "OWN length";
- run start +1 -> "occurrence-relative";
- member and run `ctx_exact` bit w (w 2), and `ctx_exact` 1 at w 0 (both kinds) -> "outside its context EXACT";
- the THREE clear sites: the site's own `pred.ctx_exact` (pres_span0_clear) and a `preds[]` part's (pres_pred_clear)
  -> "`ctx_exact`): only an `pspans`"; a hand-built WINDOW site stating `pred.ctx_exact` 1 (g2_win_gen.c's control
  site, G2-W) -> "a window site states a presence fact", and likewise `omin` 1 and `member_order` 1 (the closed
  gap; at B those two RENDER). run_g2_win.sh holds the three by equality (G2WCTX 3 of 3);
- KEPT run checks, domain widened: `len` = w + L over MF_WSPAN_POS (w 1) -> "at most MF_WSPAN_POS"; core leaving
  the context out -> "core is STATED over every position"; a context index's EMPTY set -> "EMPTY set"; a context
  index's table -> "offers no table".
ADMISSIONS (the controls, so no refusal passes on a broken base): the base; member w 1; member w MF_MAX_BACK with
every position EXACT; member w 2 with a full (256) position; run w 1 L 2; run w 2 L 2 EXACT; run w MF_MAX_BACK L 3;
member w 3 and run w 4 together.
THE TWIN (`ctx_twin`): every even site of every pass (not the trace pass), its members and/or run widened by w in
1..MF_MAX_BACK with drawn sets (a quarter full) and `ctx_exact` bits, defined in a FRESH art with the same prefix and
hooks; its links (`cls.pres`), run reply (`n` = L), form id, definition, entry and re-entry uses and helpers must equal
the plain site's byte for byte. Standalone x86-64 default pass: `G2PCTX x86-64.default cases=31 admitted=8 twins=291
wmem=105 wrun=239 wmax=58 full=500`, `g2_pres_gen failures: 0`. Floors (FLOOR_CTX, about 10 % under):
twins 260, wmem 94, wrun 215, wmax 52, full 450.
G2 (`make test-memfn-g2`, quick tier), the lane tip and B each run from their own tree (B from the scratch archive),
logs scratch logs/g2_lane.log, logs/g2_base.log: rc 2 at both, `checks passed: 70249049` at both, and the `failures:`
lists diff EQUAL (only the kept-dir name differs): the five SIMD-family arms; window plain and traced, 2 each
(`floor default loops report: 5 < 7`, `floor head 64 loops report: 5 < 7`); find-any 1; one-member 1; rows (b)
`fn/mfind-w16 fn/mfind-w32`. All host-family floors (aarch64), as LC-0 reported. `PASS: presence family (checks passed:
5623827)` at the lane, 5623799 at B.
OTHER MAC CHECKS (lane tip): `make strict` rc 0; test-registry rc 0; test-memfn-reach 20/0; test-memfn-arms 398/0;
test-memfn-link 12/0; test-memfn-finder 28965/0; test-memfn-rows 118/0; test-memfn-stamps 39/0; test-memfn-deleg
14/0. test-codegen rc 2 at the lane and at B; the lane's 36 `FAIL` lines are all in B's list (K100's python-3.9
rescue, the case-spelling `empty .text` cells, the residual twins' plant and population). B has one more, SABANCHOR's
runner-plant pass printing 0 (B is a `git archive` copy with no .git; environmental); at the lane SABANCHOR passes
(1764 rows, 89 runner plants) and REACHARM passes.

## MF_SITE_ABI readers

Grep, at the tip: `git grep -n 'MF_SITE_ABI'` (878 hits outside reviews/lanes/history), then the current-value
readers by `git grep -n -E 'MF_SITE_ABI[^A-Za-z_]{0,4}30\b'` and read one by one. Classified:
- RE-PINNED (state the CURRENT number): memfn/include/memfn.h:39 `#define MF_SITE_ABI 31` (+ its history entry);
  memfn/NOTES.md:97 ("It carries ... `MF_SITE_ABI` 31 (31: R-55 unit LC-1a ...; 30: ...").
- NOT readers of the current value (provenance, "since/at/retired at MF_SITE_ABI 30", left as written):
  memfn.h:323, :671, :688, :693, :703, :1282, :1624, :1668, :1856, :1891; compose.c:1129; formhash.c:447;
  window_decide.c:107; g2_pres_gen.c:502, :517; g2_win_gen.c:126, :1021; run_g2_win.sh:276; src/gen/known.c:358;
  src/gen/memfn_sites.h:54, :212; tests/memfn/arm_fixtures.c:181, :196, :2478, :3159; d27_frame.c:280, :305, :557,
  :851; mass_check.c:260; proof_check.c:201, :270; run_decide_check.c:128, :218; mech S1138, S1148, S3086, S3097,
  S526 (RE-ANCHORED notes); design notes kit_proof.md:785, plan_frame.md:220/:317, window_contract.md:1353,
  window_site.md:134, run_pos_set_stage3_readiness.md:61, stream/approach.md:300, span_pick/probe/probe.c:102.
- DATED RECORDS, not re-pinned: flipcand_arch.md:285/:652 (main's site map at its date; S24 says "readers by grep in
  that change"); landctx_design.md:162/:436 (this design's own "30 -> 31" and its premise at T);
  window_split.md:991 (that lane's gate base); memfn/docs/arch_review_2026-11.md:111/:543, responses.md:3584/:4023,
  wake.md:26 (kit-manager records and plan text).
- CODE: the number is compared only symbolically (`s->abi != MF_SITE_ABI` in compose.c, `MF_SITE_ABI + 1` in G2's
  abi-mismatch case) and never printed into an artifact; no test, pin, TSV or spec sentence names its value
  (`git grep -n -i 'site_abi' -- tests scripts Makefile docs/spec memfn/tests` shows only symbolic uses).
- docs/spec/ names no `MF_SITE_ABI` value (`git grep -n MF_SITE_ABI -- docs/spec` is empty), consistent with D207:
  this is not a pcrec `abi` event and moves no pcrec number.

## Plants and mech

NEW ROWS (ids S4660-S4663 of the ruled S4660-S4669; S4664-S4669 unused). Each plants one LC-1a rule at its own line
and is read by the G2 family whose new check witnesses that rule:
- S4660 pctx-run-floor-on-len (compose.c `pres_run_check`: the floor back on `len`), suite g2pres, reach
  `REACH-G2P-CTX-TABLE`.
- S4661 pctx-run-view-keeps-context (presence.c `kit_pres_run_span` keeps `len` w + L), suite g2pres, reach
  `REACH-G2P-CTX-TWIN` (the twin's count; threshold 150 because the reach pass runs one target at the default NWIDE,
  measured n=178).
- S4662 pctx-window-ctx-exact-unchecked (window_check.c `wf_old_fields` drops `ctx_exact`), suite g2win, reach
  `REACH-G2W-CTX-OLDFIELDS`.
- S4663 pctx-run-context-unbounded (compose.c: r255 F10's `start < -MF_MAX_BACK` refusal removed), suite g2pres,
  reach `REACH-G2P-CTX-TABLE`.
MECH ON THE MAC, at 359623d16 (`PCREC_BOXLOCK=0 CC=gcc-16 MECH_SCRATCH=<scratch>/mech bash
tests/mech/run_sabotage_matrix.sh S4660 S4661 S4662 S4663`; log scratch logs/mech.log). Trailer: `== mech run
COMPLETE: 4 rows (unexpected: 0, undetected: 0, unreached: 0, anomalies: 0, ...) at 359623d16... ==`, rc 0.
- S4660: DETECTED. reach:ok(1/1), g2pres:6fail/2815061pass.
- S4661: DETECTED. reach:ok(1/1), g2pres:10fail/2815057pass.
- S4662: DETECTED. reach:ok(1/1), g2win:13fail/21937pass.
- S4663: DETECTED. reach:ok(1/1), g2pres:6fail/2815061pass.
The member-side refusals (pres_member_ctx) and the two pres_*_clear additions carry G2 witnesses but no mech row of
their own: each is one line beside a row-witnessed sibling of the same shape; the manager may ask for more from the
remaining ids.
ROW CHECKS: `python3 scripts/m6read_check_sab_anchors.py` green (1764 rows, 89 runner plants, every one applies);
`bash tests/ci/cloud_population.sh` named S4663 DROPPED before the reweight, then PASS (`make cloud-reweight KIND=mech`,
90 shards, 1764 ids once); `python3 scripts/check_sab_reach_arms.py --selftest` and the plain run green (122 arms,
305 REACH_POP rows). The ids grepped across the tree (`git grep -l -e S4660 -e S4661 -e S4662 -e S4663`): the
rows, tests/ci/cloud_mech_shards.tsv, the two runners' reach comments and this report; no other reader. Within test-codegen, `[SABANCHOR]` and `[REACHARM]` PASS.
PLANT COMPILE CENSUS (r255 lesson): `python3 -I /var/tmp/pcrec-claude/scratch/lc1a/synall.py <tree> <tsv>` at the
tip: `rows checked 243; failing 0`.
WIDENED-ADMISSION REACH: the runners' own `--reach` were run (`run_g2_pres.sh --reach` prints every REACH-G2P line,
including CTX-TABLE n=31 and CTX-TWIN n=178; `run_g2_win.sh --reach` prints REACH-G2W-CTX-OLDFIELDS). The
whole-matrix `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` was NOT run on the Mac (it needs every suite's
reach arm, including Linux-only ones); it is in the Linux legs. No pcrec-side admission widened: pcrec states no
context, so no pcrec-population row can move.

## Linux legs for main

No box queue on the Mac; these are main's to queue on the Linux dev box at lane/lc1a's tip (STATE AT HANDOFF):
1. `make test` on the branch (the pcrec-test skill, `normal lane/lc1a`; from a checkout of the tip: `make -j16 &&
   make test`; verdict: no `*** [(Makefile:N: )?test-` line). G2's SIMD/window/find-any/one-member floors, red on the
   Mac host, are met there.
2. G2 on x86: `make test-memfn-g2` (inside make test via its section; standalone for a direct read). The presence
   family's CTX_TABLE equality and FLOOR_CTX floors run on every pass target there as here.
3. mech, the new rows, from a clean checkout of the tip: `bash tests/mech/run_sabotage_matrix.sh S4660 S4661 S4662
   S4663`; expected all four DETECTED.
4. Widened-admission reach: `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh` at the tip (expect no UNREACHED). Cloud form: `scripts/cloudrun --owner main --kind mechrows --rows
   S4660,S4661,S4662,S4663` (the shard table is reweighted in 033a3f4d7).

## Charter vs committed

| charter item | where | verdict |
|---|---|---|
| widened MEMBER and RUN rules, L = len + start re-basing `2 <= L`, `len <= MF_WSPAN_POS` | compose.c `pres_run_check`, `pres_member_ctx` | done |
| `ctx_exact` appended LAST, three clear sites; wf_old_fields closes omin/member_order | memfn.h, compose.c, window_check.c | done, each with a witness |
| NEW refusals and KEPT checks with widened domain, each with a G2 witness; L = 0, 1 at w = 1, 2 | g2_pres_gen.c `ctx_table` | done (23 refusals, 8 admissions) |
| memfn.h re-wordings (PRESENCE CLASS, THE RUN, mf_run_reply) | memfn.h | done |
| PCTX trace record (PC2 only) | trace_format.md | format only; the writer is LC-1b's close (flagged reading) |
| integration.md §14 presence paragraphs | §14.0 `[R-55 LC-1a]` block | done |
| MF_SITE_ABI 30 -> 31, readers by grep, one commit | 630f6dabb | done; no pcrec byte or stamp moved |
| accessors serve widened entries | presence.c | done (the twin exercises them) |
| r255 F10: refusal at w = MF_MAX_BACK + 1, no silent clamp, member_term fallback reviewed | compose.c, presence.c | done; fallback KEPT (fails closed) |
| register row 47's trigger answered (Q-2) | architecture.md row 47 | done, verbatim |
| byte identity (emit_sweep vs B: plain byte, plain utf8, -fcomments byte) | Byte identity | 0 movers |
| G2 green or Mac-host floors equal at B; presence family passes | Refusals and G2 | equal lists; presence PASS |
| strict, test-codegen, test-registry, test-memfn-reach, quick self-tests | Refusals and G2 | green; codegen's Mac reds as at B |
| plant compile census | Plants and mech | 243 rows, 0 failing |
| mech for added rows, DETECTED on the Mac | Plants and mech | see there |
| nothing of LC-1b | (no `pc`, no render, no deny row, no ask) | held |

## STATE AT HANDOFF

- STATE: done. Branch lane/lc1a. Tip: the commit carrying this report (`git -C worktrees/lc1a log -1`; named in
  the handback). The seam commit is 630f6dabb and the mech rows are in 033a3f4d7. Later commits are the report.
- Rulings applied: R1 (42/38 -> 45/41 in landctx_design.md, citing main 1852c5f75). It is the last and only entry in
  lc1a_rulings.md, re-read before each commit and before this report.
- OWED: none (the Linux legs are main's: "Linux legs for main").
- Mac suite lock worktrees/.mac-suite.lock: released.
- Summary drift (`summary_lint.py --drift`) names docs/summary/checkers_lookaround.md and search_kit.md. Their anchors
  ([FLIP-LOSSES], flipcand_arch.md, memfn/docs/requests.md) were not moved by this lane; both are the same pair LC-0
  reported, so they are not this lane's to fix.
- Open for the manager:
  - the PCTX record is format-only (no writer until LC-1b);
  - S4664-S4669 are unused;
  - the whole-matrix REACH_ONLY run is in the Linux legs.
