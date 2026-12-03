# r150 predfold1202f — coordinator process log
- setup start: see setup_time. SUBJECT freeze 2f38a37e6 (lane/pred-rev28 merge of lane/predfold1202f); BASE dc2a49d03; mid 8a098b75c (1202e merge). Branch tip at setup 5acb3fe75 (2 record-only commits after the freeze: b077f6219 record WITHDRAWN entry, 5acb3fe75 journal).
- main HEAD at setup 07768da42 (design only, no build tree needed; no src/ cited by the subject's fold).
- Model re-runs (last line): freeze 2f38a37e6 -> "predfold1202f_model: 12 checks, 1 failed (SUCC1202F)"; tip 5acb3fe75 -> same; lane tip 4abf63b5a -> "12 checks, 0 failed" (= committed .out).
  Cause at freeze: predfix149_model CITES149 newly red: record entries merged in by 2f38a37e6 from the main line (f61374a64 `A :: B` correction, b1d439dc0 pcrec-first-level) are not cited at their tags; the chain's SUCC1202E line changes ("4 undeclared ... 5 failed (... CITES149 ...)") and SUCC1202F sees 1 undeclared / 1 not seen. Launcher expected green-or-declared at the freeze: it is neither. COORD finding EVIDENCE-1.
- Denylisted files git-rm'd from the scratch clone R/tree (23 paths; owner.md absent at freeze).
- Setup ~22:38-22:45Z (clones, scrub, model runs at freeze/tip/lane tip; the chain run is ~1 min each).
- Critics launched together (background, unnamed): RULING opus ~7.7 min, EXAMPLES sonnet ~3.3 min, GENFORM opus ~7.7 min. All three files complete (CRITIC COMPLETE); all three final replies undeliverable (expected).
- Findings: RULING 9 (7 CONFIRMED), EXAMPLES 4 (3 CONFIRMED), GENFORM 9 (7 CONFIRMED). Overlaps: EX-1=GF-1, EX-2=GF-3, RU-3=GF-8, RU-6 within GF-2/4/5.
- Verification INLINE (all one-call oracle repros or quote claims; .coord/v/v.py, amp.py, dom.py, default options): GF-1, GF-2 (both), GF-3 (callout emulation), GF-4 (contains, splice), GF-5 (loop), GF-6 (cut path), GF-7 HOLD; quote claims RU-1/-2/-4/-5, GF-7 sentence, filters/and symmetry, lookaround sentence, token rule HOLD. No REFUTED.
- Mid-round: 95877465f (record DISCUSSION `::` after an alternation) landed on the branch; hand-mapped in FREEZE DRIFT. main and decisions/plan unchanged.
- No review worktree built (design, record-only); clones R/tree and .coord/tip are scratch clones outside the repo (not worktrees), nothing to wtprune.

## Process observations
- The launcher's expectation "green or exactly its declared state at the freeze" failed because the freeze is a MERGE that brings main-line record entries; only a re-run at three commits (lane tip, merge, branch tip) attributed it.
- GENFORM (opus) was the most productive lens (7 confirmed, 4 answer-level); EXAMPLES (sonnet) finished fastest and found the lead answer finding independently.
- Placement of a newly admitted verb was reached by RULING and GENFORM from two sides; the lens table has no row naming "placement drill".

## Proposed changes
- predicate_rounds.md: "MERGE FREEZE: when the freeze is a merge, re-run the chain head at the lane tip AND the merge; a difference is attributed to the merge's other parent before briefing (r150 EVIDENCE-1)."
- predicate_rounds.md: "PLACEMENT DRILL: a fold that admits an operator 'wherever X stands' gets one lens running it inside every zero-width, grouping and composition construct (lookaround both signs, atomic, loop, binding splice, FIND-ALL argument, enclosing `|`), assigned to ONE lens (r150: RULING-6, GENFORM-2/4/5, EXAMPLES-1)."
- Evidence model convention (pred lanes): bound "record entries in range" at a pinned END heading, not the record tail.

## Framework notes
- A LIGHT 3-lens round with inline verification finished in ~20 min of coordinator wall time; inline verify was cheaper than a verifier agent for one-call repros (consistent with r14).
