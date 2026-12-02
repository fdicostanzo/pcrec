# r127 vlb6 process log
- 10:38 coordinator start. Freeze: subject 133cfc681 (== e07c93eea == HEAD 5cca70e49 for the doc); rulings frozen 5cca70e49 (HEAD moved e07c93eea->5cca70e49 before setup: plan.md only, "r127 running").
- 10:39-10:42 setup: R/ copies, review tree worktrees/crit-vlb6 built (nice -j2, quick), denied report deleted from tree. Evidence re-run: all 3 GREEN (.coord/evidence.md). Note: I mistakenly ran `git rm -r --cached docs/dev/lanes` in the review worktree, then `git reset -q` restored the index; worktree-local only.
- Kit reused from crit-vlb5 (repointed), sanity-run OK.
- 10:43 launched 2 critics (opus, background, unnamed): soundness, cost. Both pre-created files + deliver files; lanecheck .done present for both.
- cost: ended ~10:58 (916 s), file complete, 6 findings. soundness: ended ~11:07 (1,425 s), file complete, 3 findings. Both final replies undeliverable (expected); delivery = CRITIC COMPLETE line.
- Verification inline (11:07-11:10): 6 oracle calls, 4 code quotes, 2 hand executions; all CONFIRMED findings HOLD. Not re-run: C-1's quadratic model, S-2's 23,444-pattern node-keyed diff.
- 11:08 review worktree pruned (wtprune --force; saved diff of the deleted denied report under worktrees/.wtprune.force/).
- Freeze drift 5cca70e49 -> b97229a77: decisions D164 add. 6, plan rows unrelated; hand-mapped, none touches the subject.
- Coordinator suspicions (.coord/suspicions.md): both found independently (S-2, C-1).
- Per lens: soundness 3 raised / 3 verified (1 latent answer, 2 doc); cost 6 raised / 5 verified + 1 SUSPECTED (speed/design C-1+C-2, doc C-4/C-5, design C-3 suspected, C-6 noted). Overlaps: none.

## Process observations
- BOX SAFETY: the cost critic ran HEAD pcrec on a generated call family WITHOUT a memory bound first: 4.1 GB, 16.5 GB, then 27.6 GB (killed by signal 9) before it switched to `scripts/watchdog -m 6g` and safekilled its own n=4000 run. COMMON said `timeout 120` (wall only); the situation index says runaway-allocate needs watchdog -m. Nothing else was harmed, but on a shared box this could have hit Frank's processes or a bench run.
- Two opus critics, one question each, 15-24 min: right size for a fix-induced round. Modelling the walk from TEXT (both revisions + a mutant) gave a strong 0-diff population and a blindness control (the mutant diffs) at no pcrec compile cost.
- The design's own "finding such a shape is a reading for the next critic" sentence (SV14) was productively answered because the brief quoted it as an explicit sub-question.
- My setup slip: `git rm -r --cached` on the review worktree's lanes dir (meant to drop one file) — restored with `git reset -q`; use `find ... -delete` on the absolute file only, as the skill says.

## Proposed changes
1. COMMON template (skill §5): "Any pcrec compile of a GENERATED or growth family runs under `scripts/watchdog -s 120 -m 4g -S <lens>`, never bare `timeout`: a call family reached 27.6 GB before signal 9 (r127 vlb6)." Motivation: observation 1.
2. Complexity lens (skill §4 table): "When the design states a worst case and asks for a witness ('not known'), the brief quotes that sentence as a sub-question; and for a fixpoint over a graph the user writes, ask whether a nontrivial component can ever reach a NON-refused verdict: if not, the iteration is dead work (r127 C-2)."
3. Soundness lens: "For a memo/visited mark, list every way two walked NODES share the mark's KEY (duplicate numbers, names, calls vs inline) and drill each; and for a 'why not the mutant' witness, run the MUTANT through the design's own later checks (item checks after a skip): a mutant caught downstream does not discriminate (r127 S-1, S-2)."

## Framework notes
- A coordinator-held private suspicion list, written before briefing and compared at the end, is a cheap blindness check on the briefs: both suspicions were found without being named (r127). Useful wherever the coordinator has domain hunches.
