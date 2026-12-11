# CRITIC measurement (opus): r216 memfn-classjump
Read RD/COMMON.md first (RD = /var/tmp/pcrec-claude/scratch/crit-memfn-classjump). Your dir: RD/meas/.
You are the ONLY lens that times. The coordinator holds the Mac suite lock for this round: you may run the kit's
`t2_*`/`t_*` binaries (one at a time, never in parallel, at most 40 runs, each under `timeout 120`; quote `uptime`
before and after each batch). Do not run time.sh's whole batches.

ONE question, two sub-parts:
(a) THE MEASUREMENT PLAN. Apply docs/design/CLAUDE.md's three standing questions to §4 and §8: the regime (and K-1),
    the independent control, what moves on regeneration. For every comparison the design draws a conclusion from,
    list PER ARM every axis it changes against its reference (jump vs table vs verify order vs head vs compiler); an
    arm that moves two axes cannot be read on either alone. Can L0 (§4.2, §4.4, class_jump/linux_job.sh) decide what
    the design says it decides (Q-1, Q-2, Q-10, the re-derived c_s/c_b/F, the composition rule at W 32)? Drill each
    card of §4.3 (CJ, CJm, CJV) as an estimator on constructed outcomes: clean, one outlier launch, bimodal, A/A above
    spread, an equal-effect sweep; does each card's arm set and population (the patterns listed, at today's width)
    reach the sites its unit moves? Spot-time a FEW Mac cells to test whether quoted directional numbers reproduce
    (pick the ones decisions rest on).
(b) FIDELITY AND CHECKS. Is the thing TIMED the thing GATED, KEYED and RECORDED: trace one cell end to end through
    the evidence pipeline (render.sh -> splice -> build.sh -> artcheck -> time.sh -> tables.py) and through
    linux_job.sh; can each script's guard fail (a missing arm, a swapped arm, a match-count disagreement)? And for the
    design's own checks (§5.1 G2-J/JV/M, §5.3 sabotage rows S<TBD-1..13>, §5.4 binders): for each, does a witness
    reach the site, can it fail in the sabotaged build and pass in the correct one, and who chose the input?

Output: RD/meas/findings.md (pre-created; APPEND only). DELIVER: RD/meas/DELIVER. Lens id prefix: MEAS-n.
