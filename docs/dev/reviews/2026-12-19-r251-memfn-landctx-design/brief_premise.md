# CRITIC premise (opus): memfn-landctx-design (r251)
Read /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/COMMON.md first.
ONE QUESTION: is every "today the tree does X" sentence of the subject TRUE at the build tree (6c2473822), and does every
function the design KEEPS have the property the new text needs?
(a) Re-run every number and claim in "Today (premise test and numbers)" and in answers (1), (3), (4) against the code:
the premise test (use kit/premise_probe; extend a COPY for any arm you doubt), MF_SITE_ABI/MF_MAX_BACK/MF_CLASS_V values,
the 4 callers of kit_pres_run_span, the "10 reads of term[0]" count and what each is, the claims about `verify_chain`
(renders a SET term at any offset; called by BOTH landmark renders), `wf_parts_prepare` (the ONE place the terms come
from), `run_part_terms` (`t->offset = j`), `ofs_fn_applies` / precheck.c `run_part` refusing negative offsets and
generic.c rendering one, `precheck_assign_byte`'s admission (`single_byte`, `byte_landmark`), `kit_run_floor` (reads
`omin` only), the run recognizers by LAYOUT on both sides (kit `kit_pres_run`, pcrec `req_pres_run` via
`pcrec_memfn_pres_kind`), §14.5's OPTIONAL wording and §14.7's default floor "0" (integration.md), "pcrec states no
`floor` at OFS/PRE", ofsskip.c's header sentence, the RX_MEMFN_LIBC/RX_MEMFN_FORMS claim, the MFPRES/MFROUTED outputs
quoted (kit/trb/pcrec), the emitted `(?<=abc)z` text. A number with no command, or a command that does not print it,
is a finding.
(b) For each KEPT function the design relies on (verify_chain, run_part_terms, kit_run_floor, the precheck ASSIGN byte
row, kit_walk/kit_table for `pc`), does the design's new text require a property it lacks today (e.g. verify_chain
knowing w, or a bounds compare; an admission keyed on "one term")?
Output: /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/premise/findings.md (pre-created; APPEND). Lens id PREMISE.
