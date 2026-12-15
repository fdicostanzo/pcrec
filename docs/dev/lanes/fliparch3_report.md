# fliparch3 report: [FLIP-LOSSES] architecture note rev 3 (review r237 + three owner rulings applied)

Lane fliparch3 (opus, 2026-12-15), a FRESH architect (wrote neither rev 1 nor rev 2). Note:
docs/design/dfa_engine/flipcand_arch.md, STATUS DRAFT rev 3. TREE T = 886d6b6cf (lane/fliparch2 ff77fa114 merged
with main 2d552809d); `git diff --stat 1f5c74b23 886d6b6cf -- src lib cli memfn` touches memfn/docs/requests.md only,
so the code is rev 2's; every site was re-derived at T. Review read: docs/dev/reviews/2026-12-15-r237-flipcand2.md,
its critic texts (agg, sitemap, register, firstunit, ruling, verify) and its Manager rulings. Binary: lane fliparch2's
build/pcrec (built at 1f5c74b23, code-identical to T); 13 single compiles, no sweep, nothing queued. Scratch:
$PCREC_TMPDIR/scratch/fliparch3/ (stay.py, anch.py re-run at T, allanch.txt; not committed).

## Fixes by id

Each is marked in the note: `[r237 N-n]`, `[owner flip-recovery-bar]`, `[owner negspan-design]`.

- OWNER `negspan-design` (the brief's ruling 2): (E) RESTATED as [CLASS-RUN-SKIP]'s first consumer (R-54). pcrec
  states per-state STAY/EXIT, walker kind, bound and run bound on the existing STAY seam (`DELEG_SITE(STAY)`, already
  kit-rendered at T; the CHOICE `pick_skip_states` is pcrec's); the M2.1 delegation (R-54 (3)) is named as the
  umbrella's unit that lands first; the kit's site and choice row are NOT designed. Evidence at T (C28, measured): the
  four negative-lookbehind walk-stuck cells are stuck in a SEED state that self-loops on 52-128 bytes and get no stay
  skip because of the 192 rule, so E is a choice change there. Consequences: rev 2's RM-3 (NEXT entry selector
  column, five readers), U-b, the peek inside E and P-1 WITHDRAWN; RM-1 reduced; RM-2 and the fresh-start record
  CONDITIONAL on an "image form" (stay in the seed image, re-prime at exit) whose need is H8's census; new RM-5
  (register row 52, one pure-stay primitive, rides first); general form, seams (new STAY row), deleted list, H4/H5/H11
  re-scoped, new H12 (pcrec's consumer of R-54's reply). The 11-20 lean is addressed: the per-state form is no graph
  work and is a general mechanism; the image form goes to the owner before a build go (H3).
- OWNER `flip-recovery-bar` (ruling 1): recorded with its words; removed from open questions; H6 rewritten ("a losing
  regime comes to the owner for DISCUSSION before any narrowing"), with r237 RULING-6 (i)/(iv) as that discussion's
  agenda; row 22 disposition rewritten (NOT CARRIED: E's skip-or-step is R-54's kit row; no narrowing designed ahead of
  data); `flip-flag-budget`'s lean rewritten (no presumed clean narrowing).
- N-1 (producer/home): D168 add. 4's CURRENT shape quoted (exact terms only; no form, no absent cell "until a reader
  needs them"); (b) named as that reader (S15 WIDEN, a feature shape change handed to the design with its event and
  generic writers); the desc.c move + stored fact on a second reader made a unit (RM-7, conditional on branch B or any
  pcrec-side placement; [CTX-SIDES-PRODUCER] the same reader; [LOOK-STARTSET] restates the trigger); [REQ-LOOKAROUND]
  ("Which is also true of the span check") and its `context-producer-home` ruling quoted, with which branch it is
  (both branches one span; the ruling's coordinates are B's; A differs by the omin shift); D161 add. 16 cited with its
  home and census gate; the 2026-11-20 OBSERVATION/LEAN cited and E's position stated; [CTX-FACTS-NEG]'s machine
  producer for negatives (pv[] a candidate producer there). `flip-verify-home` restated as the real choice ((b) under
  [MATCH-KNOWN] after add. 16's census, or a FLIP-LOSSES filter unit ahead of it), every record shown.
- N-2 (seam text): row 10's misattributed trigger corrected (MF_MAX_BACK states none; the quoted trigger is MF_WREACH's);
  cut licence = D161 add. 4, visibility = memfn_sites.c's rule + [MEMFN-UNBOUNDED-SPANS]' "never a silent drop";
  branch A's real bound PCREC_MAX_REQ_RUN_SCAN (32) with [L3-BACK-CLIP]/[L3-RUN-CAP]'s consumed-first clip; row 10
  disposition CONDITIONAL; RE-SEED seam row split into DOWN (`MF_ENTRY_RESEED`, pcrec) and UP (`wr.reseed`, kit), UP
  has no text form, site_manifest has no reseed column (S20, C24); S23 corrected (MFPRES parsed by
  run_deleg_sites.sh:207, S1102; append, re-pin c10); branch B's kit-side sites named (S24: compose.c:676,
  presence.c:103-105, ...) and the MF_SITE_ABI reader list deferred to that change by grep.
- N-3 (owner questions): `flip-flag-budget` restated in plain words with the combined (b)+E cost (BEP: 21/85 dense,
  18/100 rare, the only rare-subject cost), the metric note (population = instructions:u, representatives = cycles),
  the bit-55 kit reservation (six free indices, 55 reserved, five free, C27), and a lean that presumes no narrowing.
  A/B lettering is gone with `flip-recovery-bar` ruled.
- N-4 (one fresh-start home): RM-1's accessor renamed "in the seed image" (membership only); ONE fresh-start accessor in
  the SEED-FACT-ACCESSORS family from E's record (image form); S7's decline its per-machine read;
  `pcrec_dfa_reseed_writes` a site (S27, WIDEN, image form only). RM-3's "resolves through RM-1" hazard removed with
  RM-3.
- N-5 (missed readers, name collision): `dfa_seed_can_be_scan_head` (S28, reuse its primed over-answer, no third head
  predicate), `dfa_seed_has_dead`, `cand_from_live_seeds`, `pcrec_dfa_needs_seed`, `dfa_gstart_dead` listed; the
  `in_degrees` `!= s0` fill and `seed_cell_not_edge_head`'s exemption as ONE pair (S19/H5); the start_readers.tsv
  census disposed by EVERY role (51 rows); "entry set" no longer used for a new shape; FORM W named as a sibling.
- N-6 (RM-1 filters): plain iterator + `\G` opt-in; filters enter only with their caller; order sentence; a plant per
  joiner named for the design.
- N-7 (RM-2): target set is the call's; set-wide vs per-target is H3's; the 4353/4362 `d->s0 < 0` reads named; the
  `s0_fresh=` trace dropped as a gate (env-only, would move stderr pins), product_check.c the route of record.
- N-8 (RM-3): moot by withdrawal (no `cand_rows[]` column; S283/S610/S594/S595 and the non-DFA rows' n/a no longer
  arise); its utf8-gate point applied to EVERY unit's gate (emit_sweep at both bases).
- N-9 (K-sign family, RM-4 checks): S25 (`head_max` in `req_site_define`) and S26 (`req_landmark_admits`,
  `pcrec_bound_negative` 8909/15523) added; RM-4's checks = every anchor in rows 21/30's WHERE functions by location
  (C26 re-run at T over 1,707 rows), S463 placed at 1186 (`emit_req_handoff_rest`); S11's "or E" removed (E touches no
  K), so row 30 / RM-4 need no E condition.
- N-10 (register): [CAND-SPAN] disposed (JOINS its fact shape; H7 names R-53); row 22 NOT CARRIED with reason (no
  "rides first" without a unit remains); row 52 disposed for every WHERE member (RIDES FIRST, RM-5); row 24
  CONDITIONAL with RM-4; A-KIND, H-FLAGS/row 6a, A-DFATOP, A-POSDOM (trigger line quoted), A-SKIP (now E's seam area)
  and checkers rows 1, 2, 7 disposed; P-1 WITHDRAWN (fails the SMALL test; `pf_reseed_can_fire` reads row fields:
  under the image form the correcting move lands first, H5); P-2's event restated on `.u.pf.scan` and its WHERE gains
  emit_dfa.c:13380 + internal.h; P-4 withdrawn (RM-1 is a unit under both forms).
- N-11 (DOC): stale S19 cites gone (S15 is the producer); C26's S480 is the CALL in `pf_dfa_start_set` (S486-S490 there,
  `dfa_reseed_exact` unanchored); D161 add. 7 read correctly; D148 add. 3 restated (refused / would have lost; no
  shipped match deleted); the family grep is indent-tolerant (43 tags listed and disposed). D191 add. 3's premise on
  primed machines is H2's sub-question (PLAN, as ruled).

Rulings I could not apply: none. One judgement the manager should check: the restatement's scope (E's per-state form
needs no restart theory; the image form is CONDITIONAL on H8's census) goes beyond rewording rev 2's E; it follows
from C28 and R-54's text, and it is why RM-3 and P-1 are withdrawn rather than fixed.

## Self-check

- Every site-map row has a command, a class and a goal/rule; the commands were re-run at T last (C1 10, C2 14/7, C3 9,
  C5 10, C6 5 compile.c calls, C8 12 and MF_SITE_ABI 30, C10 0, C16 20, C24/C22/C23 hits, C15 51 rows: all as written).
- Every revision record a finding cites was re-read at T before use: D168 add. 4, D161 add. 7/16/17, D13, D81 (S14's
  stamp candidate), [REQ-LOOKAROUND] body (both rulings, the lean), plan rows ([L3-*], [PRES-OMIN-TRUE],
  [MEMFN-UNBOUNDED-SPANS] charter quote, [LOOK-STARTSET], [CAND-SPAN] witness, [CTX-FACTS-NEG] producer sentence,
  [CTX-SIDES-PRODUCER] status), memfn.h 288-310/676-688/786-802, compose.c:676, presence.c:103-105, facts.c:266-268,
  memfn_sites.c window_bounds_check, run_deleg_sites.sh:207, site_manifest.tsv (0 reseed; STAY row), lib/pcrec.h bit
  55, dfamemo.c trace, `pcrec_dfa_reseed_writes`, scanedge.c 405-432, `seed_cell_not_edge_head`, `pick_skip_states`,
  `stay_set`/`stay_advance`/`dir_*_skip`, the anchor map (anch.py re-run at T, 1,707 rows).
- Counts: "at least 7" enumerations and "at least 12" decision sites are FLOORS, said so; C3c's 48 functions is a
  CEILING (comments included), said so; the start-reader census (51 rows) is the code population of record.
- No algorithm, field layout, schedule or test design outside "What the design step must decide"; the kit's site and
  choice row are explicitly left to R-54.
- Plan rows by TAG, spec sections not cited by line; `make -s test-plan-lint` and `make -s test-spec-history` PASS in
  this worktree (a first commit attempt was refused by the pre-commit's spec-cite rule on a phrase that read as a spec section cite,
  reworded).
- `python3 -I scripts/summary_lint.py --drift`: 2 summaries drift (docs/summary/checkers_lookaround.md on [FLIP-LOSSES],
  docs/summary/search_kit.md on memfn/docs/requests.md and [FLIP-LOSSES]). NOT caused by this lane (I edited neither
  anchor: the requests.md change is main's R-54 commit 2d552809d; the plan row is unchanged); named here for the
  manager.

## STATE AT HANDOFF

STATE: delivered. The note (rev 3) and this report are committed on lane/fliparch3; the history-index line is in the
same commit. Rulings file docs/dev/lanes/fliparch3_rulings.md: EMPTY at every checkpoint (last entry applied: none).
Owed: none (no run queued; the next round is the manager's diff-check per r237's Manager rulings, or a short ruling
re-check if the owner's `flip-verify-home` answer moves (b) under [MATCH-KNOWN]). Open owner questions: `flip-verify-home`
(restated), `flip-flag-budget` (restated). For a fresh agent: the restatement of (E) hangs on R-54's kit design; H8's
census decides whether the conditional image form (RM-2, S6-S8, S19, S27, S28) is ever needed.
