# process r211 engcomp2 (coordinator crit-engcomp2)
- freeze 2026-12-10T16:55:23-05:00: subject 1467fd3be (lane tip 298245761 = report only), T=537d1af22, main f080f857a; decisions/plan last at c4340a267.
- main behind T in src (u3bb unlanded); main's own non-src since merge-base: anchor_map.py, S512/S3934 re-points (not cited by note).
- export of T built in ~1 min (rc=0). anchor map over 16 files: 775 rows.
- lenses: agg (opus), sitemap (sonnet), register (sonnet), firstunit (opus; proposed rows' gates/binders, no units land), ruling (opus; + C2 seams).
- disposition assignment: A1-A4 firstunit; A5,A6,C2,D1-D7 ruling; B1-B6,B8,C1 agg; B7 + E4 SITEMAP-9 sitemap; E1-E4 (exc SITEMAP-9), NOTED register.
- 16:58 launched 5 critics (agg opus, sitemap sonnet, register sonnet, firstunit opus, ruling opus), one message, background, unnamed. All returned in the launch turn (4-9 min); every final reply undeliverable (expected); every file complete + lanecheck .done. No resends, no nudges.
- findings: agg 14, sitemap 5, register 7, firstunit 6, ruling 15 = 47 ids -> 41 consolidated items. Overlaps: AGG-10=SITEMAP2-1; AGG-6~SITEMAP2-2; FIRSTUNIT-4~SITEMAP2-5; REGISTER-5~RULING-14; AGG-7~RULING-5(d). One contradiction: REGISTER-4(d) rests on the EFFORT-BUDGET equation RULING-3 refutes.
- verification inline (quote/grep claims): AGG-1, -6, -8, -10, -11; FIRSTUNIT-1; RULING-1, -3, -8, -11; REGISTER-1, -3. All HOLD. Calls: grep/sed over $R/tree and $R/R (see transcript); no verifier agent.
- FREEZE DRIFT at hand-back: main f080f857a -> 40d959686: D208 [GROUP-DEMAND] + [BACKREF-FINITE] status. Hand-mapped in the draft (settles part of DQ8; bears on vm-guest remedy half; reopens no site).
- time to draft: ~25 min after critics returned.

## Process observations
- The skill's aggregation census regex (`^static const T name[]`) misses sized arrays (`unwind_rows[PCREC_UNWIND_N]`) and row-prefix families (DfaCand); the opus critic widened it on its own and found the round's biggest items there.
- Five critics, disjoint disposition assignments by group: zero duplicated disposition checks; the residual overlaps were on NEW text (DELEG sites, pflw/prime_walk), found from two sides (census vs re-derivation), which is the useful kind.
- A fix-up arch round with a disposition table works well when each lens owns named table rows; the "not real" verdicts (D1, D5) came from the ruling lens reading r210's Manager rulings verbatim.
## Proposed changes
- critic skill, aggregation row: widen the census regex (lesson 1 in review.md).
- architect skill: appendix carries the full declared-table census + DELEG_SITE + MF_H_* lists; each general-form column cites its census home or "none found" (lesson 2).
- ruling lens: adopted-frame differences (RATCHET/HOLD/go) checked against owner questions (lesson 3).
- architect skill: no imperative to the manager (lesson 4).
- COMMON template for fix-up rounds: assign disposition rows to lenses by group (worked: no duplicates).
## Framework notes
- Coordinator pattern on a fix-up arch round: ~35 min wall from freeze to draft, 5 critics in parallel, inline verification sufficed (all claims quote/grep). The disposition-table-per-lens split is a reusable shape for any re-check of a document that carries a by-finding table.
