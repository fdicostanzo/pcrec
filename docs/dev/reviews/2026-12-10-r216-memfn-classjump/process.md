# process.md — r216 memfn-classjump (coordinator)
- 2026-12-11 00:00 freeze: subject 72ac356ea (doc's own last commit = branch tip); main origin/main cc07c9479 (local main e11c5f4 is a stale ancestor, ignored).
- FREEZE NOTES: R-52 + am. 1-3 have no committed record (main-local requests.md; lane rulings file gitignored) -> quoted verbatim in RULINGS.md from the launcher brief. Main's Q-3/Q-4/Q-10 rulings by message only. D147 add. 8.1/8.2 and D204 add. 1 on main, not in the subject tree. Main lacks the window split + neon_v.md (expected; kit branch build).
- Setup: review tree built gcc-16 (~1 min). Evidence re-run (oracle NEON + x86, count, cjcount) ~3 min: all GREEN; 3 HELD items in evidence.md. Run kit 241 arms artcheck 0 mismatches. Anchor map 0 STALE.
- Lock: worktrees/.mac-suite.lock held from 00:00:28 (evidence re-run, then MEAS lens timing).
- Lenses: premise(+goals,+cost/overlap), sound(+complexity), sim, meas(+harness fidelity,+checks), slot(+ruling,+standing questions). All opus.
- 00:11 launched 5 critics (opus, background, unnamed) in one message; all 5 returned IN the launch turn (00:20-00:23; 9.3-12.1 min each); every final reply undeliverable (expected); every file complete with CRITIC COMPLETE. No resend, no nudge.
- Findings raised: PREMISE 12, SOUND 7, SIM 8, MEAS 9, SLOT 18 (+ standing questions) = 54.
- Convergence (same root, independent lenses): untested offset in uniform window (SOUND-1, PREMISE-2, SIM-5); arm-4 baseline B vs J-front (SIM-1, MEAS-1); V removed at SIMD-on (PREMISE-4, SLOT-4); forward confirm != V's selector (SOUND-5, SLOT-3); width is kit's under D202 (PREMISE-8, SLOT-2); D-jump witness [0-9a-f]{8} K<16 (PREMISE-11, SIM-4, SLOT-6); CJ population [0-7]{32}/[ab]{1000} + K17 label (PREMISE-6, MEAS-5, SIM-4); reduce column/no level table pre-N1 (PREMISE-3, SLOT-5); composition rule (SIM-3, MEAS-3 iii); quantization (SIM-6, MEAS-2); mutant arithmetic (SIM-7 = coordinator HELD-1); build.sh c4 (MEAS-4 = coordinator HELD-3).
- Coordinator HELD-2 (\w{1000} uncommitted cjcount cell) found by no critic.
- 00:24 lock released after MEAS's timing.
- 00:24-00:32 verifier (opus, 17 grouped items): all HOLDS; VERIFY COMPLETE; final reply lost (expected). Quote/ruling claims checked inline by the coordinator (D202, D176 Q2, D147 add. 8, levels_c.def absent, SLOT-9's sentence at subject l.379 absent from RULINGS.md, binder lines, srand/rand, cj_comp.h clamp, WF_VBLK_MIN asserts).
- 00:40 draft review.md (44 consolidated findings F1-F44; 5 questions for main/owner). Time to draft from launch ~30 min; from freeze ~40 min.
- Blinding: no leak noticed; critics cited no denied file. RULINGS.md quoted the one denied journal entry (job 711) up front: no critic needed the journal.

## Process observations
- The round was fast because setup front-loaded everything: frozen copies, a rebuilt run kit (241 arms), count binaries, the anchor map. No critic built anything; all five finished in the launch turn (9-12 min).
- The coordinator's own kit rebuild from the COMMITTED scripts found HELD-3 (build.sh lacks c4*) before any critic ran; MEAS then found it independently from the text.
- Overlap: SIM and MEAS both owned "the reference of the arm-4 ratios" in effect (F6, F8, F29 found twice). COMMON assigned timing to MEAS and recomputation to SIM, but the REFERENCE ROW question sits in both.
- The answer-level finding (F1) came from SOUND's splice of the design's text into W's REAL artifact. The study oracle (390k cases, 0 mismatches) could not see it: its site model is a whole-site window.
- The lens table's "premise" row and "slot tracing" row both reached D202 (F19); fine (different roots: one fact, one home).
- 5 opus critics + 1 opus verifier for a 884-line design with 8 new slots: not over-staffed (each lens had 7-18 findings; 0 findings refuted).

## Proposed changes
1. (skill §5, design mode) "When the subject's evidence is a STUDY harness over standalone functions, ONE lens splices the design's TEXT into the review tree's REAL emitted artifact and compares answers at the site shapes the harness cannot express (holes in the window, wlo != 0, REST positions, find-all resume)." Observation: F1-F3 (r216).
2. (skill §5 COMMON template) "When the subject chooses a default among scalar rows AND compares a SIMD arm against 'the scalar', COMMON assigns 'the reference row of every ratio' to ONE lens." Observation: F6/F8/F29 each found by SIM and MEAS (r216).
3. (skill §3 step 3, design mode COMMITTED EVIDENCE) "Rebuild the evidence's binaries FROM the committed build scripts only; an arm a quoted table times that the scripts do not build is a finding, and a timing script that skips a missing arm silently is one too." Observation: HELD-3 (r216).

## Framework notes
- The coordinator pattern held at full width (5 lenses + verifier) with zero manager turns between launch and hand-back. Front-loading the run kit is what made "critics return in the launch turn" the norm; the cost moved to the coordinator's setup (~11 min), which is cheap compared with five critics each building a kit.
