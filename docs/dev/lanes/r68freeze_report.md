# r68freeze report: r68time_rule.md rev 3.1, the fixes of r428's second re-check (R-10)

STATE: delivered. Lane r68freeze (sonnet), 2026-12-30. Branch lane/memfn-r68. Rulings file read at every checkpoint; last entry applied: R-10.
STATUS of the rule stays `DRAFT rev 3.1, FROZEN-READY`; the kit manager writes FROZEN.

## Summary

Every R-10 item is applied as text in `docs/dev/lanes/r68time_rule.md`, plus one generator fix. The population did not move:
the committed file's sha256 is still a4c30fca19c9be406ead27bdff659b9b62d57f7319825d0b007d3d6b82c33cb2 and `gen_pop3.py`,
re-run at the freeze, prints rows sha256 7b4178bb69accbc48e09ffd7aba5780e4734bdfd5787b1b7b054f4dddc7e6738. No mark's
number moved except the veto's `none` limit (FREEZE-5, ruled). `docs/design/memfn/hop_limits.md` needed no hunk (grep for
the changed clauses: none).

## Fixes by id

- FREEZE-1: the Population paragraph and the N paragraph. Judged rows are the first 12 by rank IN EACH STRATUM; a drop is refilled from that stratum's own spares only. `r68a_census.py` does not exist yet (it is built in unit U1a); the rule text is what it must carry out, and this is named in OWED.
- FREEZE-2: "the drops" is both kinds (census and dry run), and both refill per stratum (same paragraph); mark E's and the INCOMPLETE floors read "after the drops and the refill".
- FREEZE-3: the INCOMPLETE list names "a stratum of M under 8 judged rows"; the leg is INCOMPLETE and that compiler's line VOID. Mark E's text says the same.
- FREEZE-4: Settled item 6 rewritten with the review's arithmetic (3 rows at 1.15, not 2; both marks 48 cells, E the noisier; sigma 2.55 %, n = 12, 0.74 % / 0.90 %, 4.1 / 3.3 / 13 sigma). 1.03 kept.
- FREEZE-5: the veto fires at mean `none` over 1.03.
- FREEZE-6: the verdict grammar gains `VOID RED`, `VOID census <row>`, `VETO <leg> <cause>`, `UNREAD <leg>` and the closing `VERDICT a FACT LAND | STOP <why>`; "the same programs and marks" is now "judged by the veto's own tests".
- FREEZE-7: one order in VOID: a mark failing in a cell whose null holds is a DROP whatever else is VOID; otherwise a band-leg with a VOID text is VOID.
- FREEZE-8 (ii): mark A stays; text: `DROP A` means a gain under 5 %, no loss measured, goes to main as that, and is not a "new rule on new rows" event.
- FREEZE-9: mark D reads dense, near, freq, short only; `none` and `late` are mark B's alone.
- FREEZE-10: one printed line beside each verdict: "hop wins (W/H > 1 + null on any text): n of 48 M rows, n of 13 corpus sites".
- FREEZE-11: the null's 95th percentile is nearest rank (ceil(0.95 n)-th), and "as a ratio" is exp(q) - 1; the same for the second null and `short`.
- COORD-1: `earlier.py` and `earlier3.py` take every committed copy of the generator's output as the generator's own (`is_self`, a name match on `r68*_evidence/r68a_pop*.tsv` and `gen_pop3_out*.txt`, in any lane's evidence directory), so a later lane's copy cannot make the rows seen. See Reproduction.
- COORD-2: the Mac's figure is ns a byte (a call), loopmend's; the multiplexing test is x86's only.
- COORD-3: the corpus report lists three assertion-bounded patterns (adds `\w\B\w`) and says the 13 sites are timed as 7 patterns built `--no-captures`.
- Not asked, done in passing: COORD-5 (the two refs by name): `earlier3.py` reads them from `R68_MAIN_REF` / `R68_R67_REF` with the old names as defaults; the refs are recorded in `r68freeze_evidence/commands.txt`. Not done (not in the ruling): COORD-4, the review's FREEZE NOTE on committing the rulings file.

## Reproduction

`r68freeze_evidence/commands.txt` and `gen_pop3_out.txt`. Run at tip 1b54421be, Mac, under the Mac suite lock (held by r67loop1 until 16:14, taken 16:14 to 16:22), with the r68rebase build of fefe435e8 read-only. Result: rows without the header, sha256 7b4178bb69accbc48e09ffd7aba5780e4734bdfd5787b1b7b054f4dddc7e6738, equal to the pin; 96 rows (M 64, N 32), "dropped as seen 245", as in r68rebase's own output. The committed population file hashes to a4c30fca19c9be406ead27bdff659b9b62d57f7319825d0b007d3d6b82c33cb2 and was not touched. A fresh run's whole file differs from it only in the header's census counts (the docs grew since).

## Dry-run estimate

The job (`r68a_job.sh`) is not built, so there is no `--dry-run`; this is computed from the rule and from committed evidence.
- Per-run time: loopmend's job (`loopmend_evidence/290-loopmend-timing.job`): 170 patterns x 3 programs x 7 rounds x 2 compilers = 7,140 programs "of about 0.1 s", 12 to 13 minutes with the builds; a program is one process that runs all of a pattern's texts. loopmend_report.md: dry run 13 minutes, one full round with gcc 69 s. Use 0.1 s.
- Runs a leg: (48 judged M + 24 judged N + 2 fixed-point rows) = 74 rows x 3 arms x 4 placements x 35 rounds = 31,080 runs x 0.1 s = 3,108 s = about 52 minutes.
- Corpus report a leg: 7 patterns x 2 arms x 4 x 35 = 1,960 runs = about 3 minutes.
- x86: 4 legs (gcc, clang at -O2, -O3) x 55 minutes = about 3.7 hours. A leg that goes VOID runs once more whole: at most about 7 hours.
- The Mac (2 compilers): about 1.8 hours at the same per-run time; its own speed is not measured.
- Not in it: the builds of the 72 rows' objects beyond what 0.1 s covers, the census compile pass, 35 rounds against loopmend's 7 (a per-run time measured at 7 rounds; rounds do not change a run's length). The first real number is the job's own `--dry-run`.

## Checks run

- `make -s test-plan-lint`: checks passed 2, failed 0 (run before the final commit; rerun below in STATE).
- `make -s test-spec-history`: checks passed 11, failed 0.
- gen_pop3 reproduction above. `r68a_census.py` and `r68a_ana.py` do not exist yet, so no script carries out the rule; no selftest ran.

## OWED

None for this lane's deliver block. For U1a: `r68a_census.py` and `r68a_ana.py` must implement per-stratum refill, the verdict tokens, nearest-rank nulls and the 1.03 veto as written here.

## STATE AT HANDOFF

Rulings file last entry applied: R-10. Rule rev 3.1 FROZEN-READY. Population pins unchanged. Mac lock released 16:22.

OWED: none
