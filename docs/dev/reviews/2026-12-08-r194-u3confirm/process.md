# process r194 crit-u3confirm
- Setup 01:42-01:46: round dir fresh; R/subject (rev 11 + rev 10.1 + diff), R/req (frozen at e6fe3332e), R/evidence (branch head). Review worktree: first `git worktree add` was BLOCKED by no_cd_worktree.sh because the same command chained `cd worktrees/...`; the build ran in a nonexistent dir and failed rc=1 silently; second attempt via git -C + subshell, built rc 0 (~2 min). Cost ~5 min.
- Arm sweep (skill §3 readiness rule) run by the coordinator FIRST: 3 patterns x 7 arms; reproduced R11-1's small mover exactly; fidelity found SITE_rev11's 3 hand cells (later also BIT-3).
- Evidence re-run: score11.py, rev11_r1except.py IDENTICAL.
- Critics (opus, general-purpose, launched together 01:46, all foreground-synchronous since this harness has no background agents): deny 9.2 min 0 compiles, 7 findings; bit 9.5 min 12 compiles, 5 findings; stamp 8.7 min 17 compiles, 4 findings. All final replies LOST ("ended without delivering a report"); all three files complete with CRITIC COMPLETE and lanecheck .done. No nudges.
- Overlaps: BIT-3 = coordinator sweep fidelity (SITE column). No other overlap: the cluster split (deny / bit / stamp) kept lenses disjoint.
- Verification inline (all quote/one-call claims), .coord/v/runs.txt. REFUTED none.
- Freeze drift: none. Draft 01:58.

## Process observations
- The cluster-per-lens split from the manager's ruling gave disjoint findings and ~9-min critics; the diff-read sub-question assigned by hunk produced 4 of 16 items (F10, F11, F15 and the F27/F14-own-text items).
- The arm sweep run by the coordinator before briefing let COMMON tell critics NOT to re-run it; they spent 29 compiles in total.
- The most consequential finding (F1, facts listing) came from a critic re-deriving the stamp's readers by OUTPUT SURFACE rather than by the design's field grep: the same class as r193 F4 (iii).

## Proposed changes
- critic skill §4 readiness row: add "derive a normalizer's line set from every OUTPUT SURFACE that prints the stamp (grep the stamp's name in `--emit-facts`, `--emit-ir`, dumps), not only from the producing field's readers (r194 F1)".
- critic skill §3 (coordinator setup): "never chain `cd` with `git worktree add`/`make` in one command: the hook blocks the whole command and a later step can run in a nonexistent dir; use `git -C` and a `( cd X && make )` subshell, and check the tree exists before reading the build log (r194 setup)".

## Framework notes
- A confirmation round with one lens per RULED cluster plus a coordinator-run arm sweep finished setup-to-draft in ~16 min with three opus critics; nested final replies were lost in all three cases, so file-only delivery remains essential.
