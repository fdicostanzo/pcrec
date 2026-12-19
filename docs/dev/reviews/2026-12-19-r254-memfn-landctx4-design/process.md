# process r254
- setup start ~17:05; subject 81d4bbb50 (doc) / branch head d0272ce84; build tree 6c2473822; review tree built gcc-16 rc0
- kit reused from r253, repointed; sanity R1 2226 runs 0 diffs; PREMISE TEST 4 reproduces
- prototype split + plant pctx-split-order built (kit/proto), smoke 7 pats x 2 flags: split SAME all, plant DIFF on FUNC-part patterns
- suite lock taken 17:2x; emit_sweep jobs launched (.coord/sweep.sh)
- critic fixind (opus): launched 17:18, file complete + lanecheck ~17:27 (9.2 min, 67 tool uses); final reply not delivered (expected; file is the delivery). No resend, no nudge. No brief confusion seen; it used the prototype and built its own trace generator (1 build).
- findings: 5 (4 CONFIRMED, 1 SUSPECTED); all re-checked inline by coordinator (grep/quote); no verifier agent.
- coordinator inline status checks: PFX-2..8, CHECKS-1,4,5,6,7,8, F11 line (greps recorded in review status table).
- blinding: no leaks noticed; prototype trees made by git archive with denied pathspecs excluded (0 landctx files).
- hook friction: a `cd X && ...` chain and an `rm` over a variable glob were blocked; reworked with subshells / archive pathspec excludes.

## Process observations
- One critic sufficed: setup's prototype + dual identity sweep took the identity proof off the critic. The fix-induced lens
  found the check-plumbing defects (join blocks, lever passes, art choice) by RUNNING the G2 trace generator, not by reading.
- The brief's "find callers by grep, not the design's list" and "emission order of every writer per sink" (r253 lesson 1) both produced held results quickly.
- Gap the lens table does not name: mech sabotage anchors moved by a remodel split (FIXIND-4). The first-unit identity lens (arch mode) has anchor_map; design-mode re-checks have no row for it.

## Proposed changes
- critics.md / §4 fix-induced row: "When a revision SPLITS or REORDERS a function, run scripts/anchor_map.py (or grep SAB_BEFORE) over the function at the build tree; every row anchored on a line the split rewrites is named in the unit's gate (r254 FIXIND-4)."
- §4 check adequacy: "A design adding extra defines to a G2 generator joined by marker blocks states the art and the block of every extra define's trace records (r254 FIXIND-1/3)."

## Framework notes
- A coordinator that BUILDS the design's byte-identical remodel as a prototype turns a one-critic round into a proof plus a review; ~6 min of setup (archive, patch script, 2 builds) and ~4 min per sweep arm.
- sweeps: all split arms 0 movers (plain, cmt byte, cmt utf8, cmt+simd); plant RED 2136+771; lock released; review worktree pruned; handback ~17:45
