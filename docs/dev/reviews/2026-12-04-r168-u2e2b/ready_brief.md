# CRITIC ready (sonnet): u2e2b (r168, design re-check) — READINESS

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b). Your dir: $R/ready. LENS=ready. Budget: 600 runs.
You are the ONLY lens that runs plants.

THE ONE QUESTION: Could a build lane implement each build unit of the U2e-2 section from the TEXT alone, with every
claimed result reproducible and every witness able to go red?

(a) PER UNIT (binding checks: K174's two halves, the census re-runs, start_readers_check, product_check on `rd`; the
remodels R2-R9 in their landing order; the emitter commits (a), (c), (b), (d), (f)): is every site, table, accessor,
decode, plant and gate NAMED with its file and its reader, and does each cite hold at main HEAD in the review tree
(grep it: functions, line numbers, `pcrec_tbl_type`, `pcrec_dfa_view_adist`, `acc_record`, `emit_scan_loop`'s
callers, `revend_build_one`, `same_shape`, `cand_rows[]`, `harness_any` — note K172's fix is NOT on main; is the
ordering dependency on it stated where a lane would hit it)? Is each remodel separable and answer-identical BY
DEFAULT on its own (which gate proves it; is that gate's population able to see a move)? Is the order of units
consistent (does any unit read something a later unit builds)? A choice the text leaves open is a finding.
(b) REPRODUCTION + PLANTS. Re-run E-7..E-10 with u2kit/sp.sh (smaller MAXLEN is fine; say which) and every gate
item 7 plant with its witness: does each go RED on its plant and GREEN on the correct splice, and does its witness's
artifact carry the REACH stamp the text requires (`RX_DFA_START "reverse-pass"` for reverse-side sites, the
`revend_dist` table for rev-end tagged, the stamp DELTA for deletion plants)? Compile each witness the section names
once for its stamps (kit/cc.sh u1p / nodeclinep): a reverse-side witness on an `end-minus-width` artifact is dead.
Check gate item 3's per-site COUNT floors: does the named population actually produce > 0 artifacts per floor? Where
splice.py diverges from the section's text (read it), say which the build would follow.

Findings file: $R/ready/findings.md (exists; APPEND). Deliver: $R/ready/deliver.txt; lanecheck name `ready`.
