# CRITIC premise (opus): memfn-landctx2-design (r252, re-check)
Read /var/tmp/pcrec-claude/scratch/crit-memfn-landctx2-design/COMMON.md first. Your dir: <round>/premise/.

ONE QUESTION: is every "today the tree does X" sentence of rev 1 true at the build tree (6c2473822), and does every
function rev 1 KEEPS (byte for byte) still have the property its new role needs?
- (a) Re-run every command the subject prints (sections "Answers" (3)-(4), "Today", "The readers raised", "The
  landmark, the order and the decision", "TEXT FACTS", "Owed") in the REVIEW tree; a number or file:line that does not
  reproduce is a finding. A sentence of the form "X already does Y" with no command: find X by file:line.
- (b) The KEPT-reader list (subject lines 133-150, and "TEXT FACTS" 500-508): for each kept reader, check the reason
  it stays true under PC1 and PC2. Trace EACH landmark path (member: precheck.c `landmark()`; run: the derived run
  part's FUNC through ofsskip.c / vrun.c) separately: its actual WRITER, its TERM SOURCE, and the gate FIELD CONTRACTS
  (row `serves`/`uses` cells) on its path, at the build tree. Do not assume one path's answer for the other.
  Sub-part: rev 1's PC1 contract cell `[FLD_floor] = 0` / "a stated floor is declined" (lines 382-385, 411-413,
  427-431): does today's gate machinery have the inputs to decline it at the point the subject asks `pc`?

Status lines owed (COMMON "RE-CHECK STATUS LINES"): A (text claims (i)-(v) only), B, C, D, E, X (PREMISE-6 only).
Plants are NOT yours (the checks lens owns them). Compile cap: 80.
Output: <round>/premise/findings.md (pre-created; APPEND only). Deliver: <round>/premise/deliver.txt.
