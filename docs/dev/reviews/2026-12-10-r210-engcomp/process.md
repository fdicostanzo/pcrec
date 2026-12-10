# process.md — r210 engcomp (arch)
- 16:28 coordinator start. Freeze: see freeze.txt. Round dir was absent (fresh).
- 16:30 export of T + build/pcrec (rc=0, ~1 min, unlocked nice -j2). Requirements + rulings copied read-only to R/subject.
- Cited-site check T vs main (coordinator): all cited C-commands resolve at both; line drift only; CAND_ROUTE_VM 92 vs 91. FREEZE NOTE, not a finding.
- FREEZE NOTE: owner's 2026-12-10 verbatim direction has no record in any file (owner.md line 18 is the manager's paraphrase); quoted in COMMON from the launch prompt. owner.md line 12 carries a manager summary of the lane's result -> owner.md denied; snapshot of lines 18/168 only.
- Anchor map tool (kit/anchor_map.py) written; skill's "anchors.py" lives only in an old lane evidence dir (docs/dev/lanes/l3build_evidence/anchors.py), name-count only, no enclosing function -> wrote a per-function one.
- Lenses: agg (opus), sitemap (sonnet), register (sonnet), firstunit (opus), ruling (opus; + goals sub-part folded, incl. goal 3 seams).
- 16:33 five critics launched in one message (synchronous tool; ran concurrently). All final replies failed ("ended without delivering a report") as expected; all five files complete with CRITIC COMPLETE and .done records by 16:41.
  durations: agg 6.9 min (57 tools), sitemap 4.3 min, register 4.2 min, firstunit 8.1 min (80 tools), ruling 7.5 min.
  findings: agg 11, sitemap 10, register 9 (+1 NOTED), firstunit 11, ruling 13 (12 + 1 NOTE). No resends, no nudges, no stalls.
- 16:42 inline verification (quote/source claims only; no oracle needed): 11 spot checks, recorded in review.md "Verification". All HOLD except REGISTER-2's drift sub-claim (PARTLY: the note's "not there" means not at the cited line).
- 16:42 FREEZE DRIFT: main moved cf8cf3980 -> c4340a267 (two commits, D204 addendum 1 only). Hand mapping in review.md.
- Overlaps: kit ADVANCE (AGG-1, SITEMAP-8); restriction homes (AGG-8, SITEMAP-3); look_cells sibling (FIRSTUNIT-5, SITEMAP-2); N1 scope (AGG-5, FIRSTUNIT-4, FIRSTUNIT-10); RM scheduling (RULING-3, FIRSTUNIT-2); decides-design (RULING-12, FIRSTUNIT-11); levers (AGG-9, SITEMAP-10); walkers/iter_retry_rows (AGG-10, REGISTER-2); H-LADDER chains (AGG-4, REGISTER-6, SITEMAP-1).
- 16:47 draft written (review.md); critic texts + COMMON copied to review/. Time to draft from launch: ~14 min.

## Process observations
- Arch-mode round with five critics finished in 4-8 min each; zero resends. Pre-created files + lanecheck worked; every final reply was lost (expected).
- The skill's "anchors.py" is not a standing script (only an old lane evidence copy, name counts only). The per-function anchor map written for this round (kit/anchor_map.py, handles SAB_FILEn pairs, prints the enclosing definition) was used heavily by firstunit and produced FIRSTUNIT-3/8/9.
- Overlap was moderate (12 of 54 ids paired) and mostly between agg and sitemap (both asked "what is missing"); acceptable for an arch round, since they reached the same site from different questions.
- Goals folded into the ruling lens cost nothing; RULING-10 (seams) was a substantive goal-3 result.
- Owner-record hygiene: owner.md carried a manager summary of the lane's result (line 12), so it could not be given to critics whole; the owner's verbatim words had no file record.

## Proposed changes
1. Skill §3 (or a standing script): promote kit/anchor_map.py to scripts/ (e.g. scripts/sab_anchor_map.py) and name it in the first-unit identity row instead of "anchors.py"; motivation: the named tool does not exist as a script, and the location map is what found the mislocated checks.
2. Lens table, aggregation row (A): add "census every declared table in src and memfn_sites.def for an existing home of each general-form column before reading the note's member table" (AGG-1/2/3/7).
3. Lens table, first-unit identity row: add "name each unit's carrying EVENT (goal 4); adoption of a frame is not an event" (FIRSTUNIT-2 + RULING-3).
4. Manager launch (§2): when owner.md is the only record of a quoted ruling, quote it AND say whether owner.md may be opened; here line 12 would have leaked the lane's own summary.

## Framework notes
- The coordinator pattern fit an arch round well: setup ~5 min (export + build + kit), fan-out ~8 min, inline verification ~3 min because all claims were source/quote claims. A verifier agent would have cost more than the 11 greps.
