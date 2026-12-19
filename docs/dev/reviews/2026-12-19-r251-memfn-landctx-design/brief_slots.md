# CRITIC slots (opus): memfn-landctx-design (r251)
Read /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/COMMON.md first.
ONE QUESTION: after the design, does every reader of a widened presence entry go through ONE home per question, and
does any new piece (ctx_exact, the `pc` table, the PCTX record, the accessors) duplicate or narrow an existing home?
(a) SITE CENSUS FIRST, BEFORE reading the subject's answer (3) and "THE READERS RAISED": grep the review tree for every
reader of a `pspans` entry's terms (`term[`, `nterm`, `offset`) and of the run's span (`start`, `len`, `set[`,
`table_ref`, `core*`) — in memfn/src, memfn/include, src/ (emit_dfa.c, memfn_sites.c, any trace such as MFPRES), cli/,
tests/memfn (G2, the validator, mf_ref_*), and every pcrec BUILDER of a pspans entry. Append your list to your file
FIRST (a "## Census" block inside Findings is fine). THEN map each site to the design's accessors
(`kit_pres_member_term`, own-positions `kit_pres_run_span`, `kit_pres_ctx`) or its firewall list; a site the design
neither routes nor names, or a count that differs from the design's, is a finding.
(b) One table per slot, plus the two standing questions: is there already a home for an exactness/hull mark (D168,
D198, memfn.h), a choice that decides presence rendering, a trace record for presence decisions, or a span class for
left context (MF_SPAN_CONTEXT, BOUNDED/CONTEXT, R-53's k-position find) that the design should extend rather than add
beside? SIBLING OF A FAMILY (is this the Nth member of a family that wants one primitive?) and GENERAL FORM + UNLOCKS
(does the design name the general form and each unlock with a trigger that can fire: U-a, U-b, U-c, KR-2)?
Output: /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/slots/findings.md (pre-created; APPEND). Lens id SLOTS.
