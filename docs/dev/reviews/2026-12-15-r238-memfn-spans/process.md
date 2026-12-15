# r238 memfn-spans process record (coordinator)
- Freeze 15:20: subject spans_arch.md @ f7b928b8f (branch tip 7da7d4c70 = +report only). T = bea851562 = origin/main at freeze.
  Local Mac `main` ref is stale (c6cb5cd08, 227 behind origin/main): FREEZE NOTE. Rulings frozen at T (decisions.md/plan.md @ bea851562).
- Export $R/tree (git archive T), denied files removed (memfn/docs/journal.md, responses.md; no spansarch* at T). build/pcrec built gcc-16 -j2, rc 0, ~6 min, unlocked (.mac-suite.lock held by s3061fix; build is not a long critic run).
- Kit: anchor_map_T.tsv (21 rows). Already notable for FIRSTUNIT: S4130, S4252 (dfa_form_derive), S4063, S227 (emit_scan_loop) bind moved code; note's RM-1 check list names S01,S78,S227,S72,S614.
- Regime spelling checks: `-p rx --pattern '.*=.*'` rc0 (4 stay0 refs); `--features all -e utf8 '(?<!.)x'` rc0, line 88 matches the note's C8 w6.
- Lenses: AGG (opus), SITEMAP (sonnet), REGISTER (sonnet), FIRSTUNIT (opus, + RM-A=RM-5 identity), SEAM (opus: seam round trip + ruling check + DIS-1/2/3).
- 15:28 launched 5 critics (unnamed, background). All final replies lost (expected). Files complete at ~15:45 (AGG 14.7 min, SITEMAP 12.9, REGISTER 12.2, FIRSTUNIT 14.3, SEAM 16.0). No resends/nudges needed.
- Findings: AGG 6, SITEMAP 5 (1 suspected), REGISTER 9 (4 suspected), FIRSTUNIT 9, SEAM 8. Overlaps: AGG-5/SITEMAP-1 (PAIR/fn-pair/vany = PAIRSTOP home); AGG-6/SEAM-7 (D190/D197 omitted); FIRSTUNIT-5/SITEMAP-4 (RM-1 binding checks); FIRSTUNIT-6/SEAM-2 (cap as limits row); REGISTER-6/SEAM-1 (A-PLAN/define pair); FIRSTUNIT-7/REGISTER-4 (RM-2 is a register row); FIRSTUNIT-4/SEAM-2 (deletion scope whole fn vs half) .
- AGG disclosed a read-order slip (read appendix before own census completed).
- 15:45 verifier (opus) launched; complete 15:54 (8.2 min). 21 items: all HOLD except PARTLY on AGG-2 (one trace-only invariant), REGISTER-2 (R02 sub-claim refuted), FIRSTUNIT-6 detail (knee has no limits.md §3 prose), SEAM-6 tail (removed table = re-pin not bump). No REFUTED resting on a crafted input, so no coordinator re-run needed.
- Freeze drift at hand-back: 0 (origin/main = T; subject tip unchanged). Draft 16:00. Total ~40 min from freeze to draft.
- Blinding: no leaks noticed. AGG disclosed reading the appendix before finishing its census (findings came from outside the appendix's 9 files).

## Process observations
- The arch-mode export + one build + COMMON with quoted denied rulings worked: 5 critics in 12-16 min, 0 resends, 0 setup questions.
- The launcher's "MANDATORY finding on each DIS, no lean" made SEAM the most productive lens (8 findings, all verified); it also found DIS items the note omitted.
- FIRSTUNIT given the "one unit, one owner" sub-question answered it crisply by side-by-side text compare.
- Overlap: 7 overlapping pairs across 37 ids (cap ownership seen by SEAM, FIRSTUNIT; PAIRSTOP home by AGG, SITEMAP; RM-1 checks by FIRSTUNIT, SITEMAP). Acceptable; each reached from a different side.
- Spec-by-line cites inside critic texts (match_api.md:NNNN, limits.md:NNN) may trip the pre-commit hook: the filer should check.

## Proposed changes
1. pcrec-architect skill (appendix census): "When the note's scope includes a KIT site, the declared-table census covers memfn/src (incl. `static const kit_table`) as well as the touched pcrec files." Evidence: AGG-1 (fd_rows/fd_scope/D190 unmapped; the note censused 9 pcrec files).
2. pcrec-critic §4 ruling lens: "When the subject lists DISAGREEMENTS with a sibling note, quote EVERY sibling sentence on each disputed fact (Scope, What-is-deleted, Seams, H-rows), and check the subject's body does not already resolve a listed item." Evidence: SEAM-2 (DIS-3 quoted H12 only; Scope/deleted say the opposite more strongly), SEAM-1 (body resolves DIS-2).
3. pcrec-critic §4 ruling lens: "Verify each quote's ATTRIBUTION (which D-row, which line: owner words vs Meaning line vs code comment vs plan text), not only owner quotes." Evidence: SEAM-7/SEAM-3 (D13, D82, D187 misattributed).

## Framework notes
- A launcher-supplied "mandatory finding per listed item, no lean" works as a blind way to get a lens to rule-ready evidence on the launcher's open questions without steering it; worth a COMMON template slot ("LAUNCHER ITEMS: each gets a finding or HELD").
