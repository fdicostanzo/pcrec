# CRITIC premise-fixind (opus): memfn-landctx3-design (r253, sized re-check)
Read /var/tmp/pcrec-claude/scratch/crit-memfn-landctx3-design/COMMON.md first. Your dir: <round>/pfx/.

ONE QUESTION (two sub-parts): is every "today" sentence rev 2 adds TRUE at the build tree, and does each thing rev 2
ADDS (a field, an accessor, a reader, a record, a writer, a refusal, a sentence another sentence leans on) hold when
traced in today's code?
 (a) PREMISE: re-run every "today" command rev 2 adds (rev1_to_rev2.diff) in the REVIEW tree; a number with no command
     is a finding. For each function rev 2 KEEPS in a new role, ask whether the new text needs a property it lacks.
 (b) FIX-INDUCED: per addition, trace read cycles (does a decision get read before it is written?), sibling fields left
     unstated and every reader of them, storage that sizes the new field (`site_rec`), refusals that now fire, and
     every PAIR of fixes touching one check or function (recompute that check's population at the build tree).

Aim points (from r252's ruled lessons, not findings):
- F1 is an ACCESSOR substituted into an existing reader under a byte-identity claim. Write, in ONE line each, the
  question `pres_layout_check` asks of its `head` (compose.c) and the question `kit_pres_head` and `kit_pres_landmark`
  each answer (rev 2 lines ~425-479, step 3 of "The landmark, the order and the decision" ~480-562). Then run the
  reader's WHOLE population, not only PREMISE TEST 3's five witnesses: every handoff (on-miss, assign, assign-byte,
  ofsskip, ...) x every layout (member head, lead-optional + tested run, run-only, byte) the PRE sites of the corpus
  and the G2 presence generator reach. The trace compiler's `FD ... slot=PRES ... link=vVpPmMoO` and CANDTRACE lines
  name both. Check also emit_dfa.c `req_pres_head` ("Notes to main" says it mirrors the HEAD): does it, on the same
  population?
  The coordinator's built plant of rev 1's substitution: kit/rev1sub/build/pcrec (rev 1's landmark rule in
  pres_layout_check); the review tree's build/pcrec is T. You never run make. If you need a plant of a rev 2 sentence
  that T does not already embody, SendMessage the coordinator the exact edit (file, before, after) and it builds it
  into kit/ for you.
- F2: the run's own length L over the widened span: re-derive every refusal pres_run_check makes today and classify
  each under rev 2's split (kept-with-new-domain / new); probe rev 2's witnesses (L = 0, 1 at w = 1, 2) with
  kit/premise_probe-style hand entries.
- F3: `site_rec.pc` by value "on every site, `fn_pick`'s sibling": trace every path that defines a site (precheck_define,
  fn_define, the generic and other routes) and every reader of `site_rec`; is pc written before each read, on every
  route, and zero-initialised where no decision is made? Does the close still print anything it cannot know?
- F4/F5: THE FLOOR's cells (precheck.c ~444-457) and TEXT FACTS (`run_comment`, precheck.c): does every sentence rev 2
  writes about them match the code, including the comment branches the run prints today?
- F9: the named producers (the answers' (4), Units U-b and LC-2, "Notes to main"): does each producer exist and can it
  produce what is named (e.g. MFPRES after mf_define; `<PREFIX>_REQ_WHY`; the LC fact row)?
- F14: `set_at` through `wf_at`: same signature family, same reads, same bounds as window_text.c `wf_at` / generic.c `at`?
- Also every OTHER addition rev 2 makes in your reach: F15 (Q-7's register-row text, `wf_pos_test`), F16(a)-(d) (one
  signature per helper; `wf_old_fields` the third clear site; local views), and Q-10's site list ("sites neither
  accepted architecture note maps"): re-derive by grep and diff against rev 2's list.
- The two standing questions are YOURS: SIBLING OF A FAMILY (is any new writer/accessor the Nth member of a family the
  tree already has?) and GENERAL FORM + UNLOCKS (with triggers), against rev 2's "General form and unlocks".

Status lines owed (r252 ids): F1, F2, F3, F4, F5, F9, F14, F15, F16(a)-(d).
Do NOT spend effort on: G2 checks, sabotage rows, the EXACT CHECK, enumerating checks (the checks lens owns all
plants and checks); owner quotes; the spec-hunk owner question (coordinator).
Compile cap: 400 (state matrix products first). Long family sweeps under scripts/watchdog.
Output: <round>/pfx/findings.md (pre-created; APPEND only). Deliver: <round>/pfx/deliver.txt.
Append each finding the moment you have it, one append per finding.
