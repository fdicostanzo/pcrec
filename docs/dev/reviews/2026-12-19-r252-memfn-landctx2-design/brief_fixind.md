# CRITIC fix-induced (opus): memfn-landctx2-design (r252, re-check)
Read /var/tmp/pcrec-claude/scratch/crit-memfn-landctx2-design/COMMON.md first. Your dir: <round>/fixind/.

ONE QUESTION: for each thing rev 1 ADDS to fix r251 (a read, a hand-off, a row, a field, a record, a check), trace it
in today's code: does it close a read cycle, need an input that does not yet exist at the point it is asked, leave a
SIBLING field unstated whose readers then misbehave, or need storage nobody sizes or keeps alive?
The additions (start from R/subject/rev0_to_rev1.diff): `kit_pres_landmark` and its rule (lines 318-328),
`pres_layout_check` reading it, `kit_pres_ctx`, by-value `kit_pres_run_span`, `kit_pres_member_term`,
`kit_back_bound`, `set_at`, `kit_ctx_chain` with its two callers, the evaluation order and the three places `pc` is
asked (`precheck_define`, `fn_define`, `kit_pc_close`; lines 348-396), the `pc_in` inputs, `site_rec.pc` (the
define-time copy read at use), `fn_in.ctx` and the define-time assertion, `pres_run_check`'s relaxed `start` and the
new refusals, `ctx_exact` and the `pres_pred_clear`/`pres_span0_clear` change, the PCTX record and its join keys.
For each: name the code it lands in (file:line at the build tree), every existing reader/writer of what it touches (by
grep, not by call-site list), and check each against the rule the subject states. When a fix names a PREDICATE's
readers (e.g. `byte_landmark`), grep the predicate's NAME over memfn/src and classify every hit.

Sub-part (the two standing questions, yours alone): SIBLING OF A FAMILY (is any new helper the third member of an
existing family; is the family named) and GENERAL FORM + UNLOCKS (is each unlock's trigger something a record or run
actually produces), including Q-7's `wf_lower` argument on its merits as STRUCTURE (the ruling lens owns Q-7 as a
ruling).

Status lines owed: A (the new shape's mechanics: is the shape buildable on today's code), F, G, I.
Plants are NOT yours. Compile cap: 80.
Output: <round>/fixind/findings.md (pre-created; APPEND only). Deliver: <round>/fixind/deliver.txt.
