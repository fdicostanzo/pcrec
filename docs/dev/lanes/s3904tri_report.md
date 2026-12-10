# s3904tri report

## Summary
NOT FIXED YET: the re-aim and the margin table both need numbers that can
only come from box builds, and the owner's 20:00-01:00 hold forbids those.
One box job is queued (not-before 2026-12-10T01:00) that produces all of them;
a follow-up lane reads it, re-aims S3904 (and any row under 2x margin), bumps
PRODUCT_CHECK_PASS, and runs the cloud mechrows run. No src/ change is needed.

## Diagnosis
S3904's witness is the READ-ratio row in tests/core/product_check.c
(`reads[]`: `(?:ab(?<=ab)){1024}` vs `{2048}`, max x6.0; clean x4.00, planted
x8.00 per the row's own comment). The plant (src/ir/dfa.c, the checker read
at the BEFORE anchor) scans the slots BELOW the read slot. Since U3 step 1 R1
(node-keyed `nfa_chk`) the 1024/2048 copies of the one lookbehind node share
ONE slot, so the planted scan has no lower slots to examine: the ratio stays
~x4 and the plant is invisible (same cause as S3909, s3909tri_report.md).
This is not a count window: it is a ratio max, but the same CLASS (D203): a
witness whose measured value stopped depending on the planted defect after an
effect-shrinking landing, with REACH only proving the case text exists.
Correction to s3909tri_report.md: it said S3842/S3904 "still detect"; the
cloud run (48415078121, shard 86/90) shows S3904 UNDETECTED. S3842's REACH
pattern is the K=3 cases row `(?:ab(?<=ab)){3}`, which is an answer case, not
a count window; its status is for the job's output to settle.
Row population (grep of SAB_REACH_POP into product_check.c): S3842 (answer
case), S3866 and S3870 (reverse rows with EXACT interned counts, no window),
S3904 (read ratio), S3905/S3911 (`(?<=[^a]{2})a` / `{31}` case and count
window), S3908 (refusal row), S3909 (8-node window, s3909tri).

## Fix
Planned (not committed, needs data): add to `reads[]` a pair of K DISTINCT
lookbehind-node patterns `(?:aaz(?<=aaz)|abz(?<=abz)|...)*q` (K=32 vs 64, or
16 vs 32), each node its own slot so the planted linear scan costs K per read
and the ratio goes toward x8; aim the S3904 SAB_REACH_POP at that row; keep
the old row (it still pins the clean K^2 shape). The queued job already
measures both candidate pairs clean vs planted (lines `reads:` in OUT[clean]
and OUT[S3904]). SAVE_MAX is 64 lookarounds: K=64 is the ceiling.

## Margins
Produced by the queued job `250-s3904tri-margins` (not-before 2026-12-10T01:00,
cap 5400, est 40 min): builds a clean tree and one planted tree per row of
S3842 S3866 S3870 S3904 S3905 S3908 S3909 S3911 from this branch's HEAD, runs
product_check in each, and prints `OUT[label] ... count:/reads:` lines plus
`ERR[label] FAIL` lines. Margin = distance of the planted charge from the
window edge, divided by window width. Output: the run dir's job.log under
/home/pcrec/projects/pcrec/worktrees/.boxqueue/ ; full outputs in
/var/tmp/pcrec-pcrec/scratch/s3904tri/run/{clean,S....}.{out,err}.
Rows with exact pins (S3866, S3870) or refusal rows (S3908) have no window;
a plant there shows as an ERR FAIL line (detection), not a margin.

## STATE AT HANDOFF
Rulings file: not present / none read (checked path in the brief).
Done: diagnosis, margin/candidate job written and queued (dry-run green).
OWED: the job's output; S3904 re-aim edit + PRODUCT_CHECK_PASS bump (core
suite, `run_sabotage_matrix.sh S3904` DETECTED); any S3842 re-aim; cloud
`scripts/cloudrun --owner main --kind mechrows --rows S3904,... --ref <tip>`;
`bash tests/ci/cloud_population.sh` is only needed if a row is added/deleted
(none planned). No box work was run this session.
