# CRITIC simulate (opus): r216 memfn-classjump
Read RD/COMMON.md first (RD = /var/tmp/pcrec-claude/scratch/crit-memfn-classjump). Your dir: RD/sim/.

ONE question, two sub-parts:
(a) RECOMPUTE. Implement each derived quantity and rule from the subject's TEXT first (before reading any script),
    then recompute every number the design quotes from its OWN formula and the committed raw outputs
    (RD/R/subject/docs/design/memfn/class_jump/out/*.txt, count_run.txt, cjcount_run.txt; classscan/out/): c_s, c_b,
    F and their sources (§2.5), N = ceil(F / c_s), JUMP_V_K_MIN = 2N, JUMP_HEAD's minimax and its "worst cells", the
    composition rule K < W * F / c_b and its ~180 (§2.6), the J-front minimax (§2.3, Q-1: "worst cell 1.24x A, against
    2.3x for J-loop"), every ratio table cell you can reach (§2.5 heads, §2.6 timed, §3.2, §8.3, §8.4), the mutant and
    run counts (§2.6, §5.2), and every "wins every regime" / "never wins" sentence. A number borrowed from different
    arithmetic, or one with no committed output behind it, is a finding.
(b) DRILL THE SELECTION RULES on constructed outcomes, first-match as written: the D-jump admission in fd_rows (§1.4,
    §2.3: facts, K >= JUMP_K_MIN, SF_HORS_DENSE, set neither empty nor full, the walk-on to D-hors), wf_jumprows'
    default/deny, wf_memrows' first match keyed (ranges, layer, target) (§3.2), arm 4's admission (§2.4) and the
    composition rows (§2.6), JUMP_HEAD per regime. For each: the design's own predicted outcome first, then adversarial
    ones; ADD A NEVER-PICKED CANDIDATE (does a minimax or ratio-to-best flip?); RE-SWEEP every quoted boundary finer
    than the evidence grid (K 16, 32, 40, 64, 180; head 2/4/8/22) using the kit's COUNT binaries or your own counts
    (clocks are the MEAS lens's); check each rule under K-1 ("a choice must hold in every regime its site can be in").

Output: RD/sim/findings.md (pre-created; APPEND only). DELIVER: RD/sim/DELIVER. Lens id prefix: SIM-n.
