# memfn/tests/g2/pctx_oracle/ — the landmark-context oracle

R-55's independent reference for THE EXACT CHECK (`docs/design/memfn/landctx_design.md` rev 3.1, "G2 tests and sabotage rows", THE ORACLE): the ASSIGN answer of a landmark search with a stated left context, written from the design's text alone. G2's pctx driver (`../g2_pctx_run.c`) compares the kit's answers with it.

D27-authored: edits only by a blinded author or with the manager's ruling.

## Files

- `g2_pctx_oracle.h` — the fixed interface (`g2_pctx_in`, `g2_pctx_oracle`, `g2_pctx_oracle_count`).
- `g2_pctx_oracle.c` — the oracle's body.
- `selftest.c` — hand cases plus a brute-force cross-check against a second formulation.
- `run_selftest.sh` — builds and runs the self-test (gcc-16, ASan+UBSan); `run_g2_pres.sh` runs it first.
- `REPORT.md` — the author's report: the rule as read and the five open readings (accepted by the kit manager, 2026-12-20).
