# CRITIC idcost (opus): u2e2b (r168, design re-check) — IDENTITY + COST

Read $R/COMMON.md first (R=/var/tmp/pcrec-pcrec/scratch/crit-u2e2b). Your dir: $R/idcost. LENS=idcost. Budget: 400 runs.

THE ONE QUESTION: Does anything the revision prescribes move a DEFAULT (lever-off) byte that the named identity gate
(gate item 2: emit_sweep over the unique/look populations, r164/r165 crafted pairs, the five crafted rev-end pairs,
make test-axes) would NOT see, and is default compile/emit cost within 1% (r158)?

(a) IDENTITY BY CONSTRUCTION. For each item and remodel R2-R9 and emitter commit, state the key that keeps it off
default machines and test it: D2's "less exact" conjunct as ONE parameter of `revend_build_one` (the `accepted`
erasure; which `Nfa.erased` bits it reads; do lmwalk and the VM prefilter callers keep today's build; prototype it as
a modified copy of compile.c swapped into a libpcrec.a copy and compare default artifacts of the D2 witnesses
`(?<=ab)c\s*$`, `(?>a\n|a)$`, `(?<=ab)c\n?$`, `(?=ab)\w+\s+$`, `(?>x)\s+$` with FEATS=all, base vs prototype);
U1/R8's `same_shape` twin conjunct (is EVERY default machine's twin really uniform/zero: reverse machines built by
default, rev-end, landmark, retry; compare default artifacts base vs `u1` tree over a crafted set reaching the
scan-edge pass, since nodecline_u1 differs from nodecline by exactly that conjunct); R4/R6/R7/R9 table conversions.
Then CONSTRUCT witnesses: a default pattern whose bytes WOULD move under a plausible build of the text but which no
population in gate item 2 contains (as r167 found for D2). Say which population would need it.
(b) COST. Default compile `instructions:u` on the identity lens's heavy rows (pick 3 heavy default patterns; perf
stat, taskset if free, 5 repeats) base vs any prototype you built: within 1%? And the complexity of every new or
changed walk in the text (view-aware reachability for K174, the priming walk, the checked role map, the decline
column, scan-edge with the conjunct): its bound in a user-controlled size, measured at n, 2n, 4n where it runs today
or in a prototype; a superlinear bound with no binding cap is a finding.

Findings file: $R/idcost/findings.md (exists; APPEND). Deliver: $R/idcost/deliver.txt; lanecheck name `idcost`.
