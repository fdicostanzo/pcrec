# process — round u2ecode (r164)
- setup: SUBJECT abcba337d, BASE 70f3908fe, main 038a7ccc5; decisions/plan last commit db7610d54 at freeze.
- review tree + base/main archives built unlocked niced; 16 plants built (all BUILT); product_check per plant in .coord/plant_pc.txt.
- coordinator sweeps launched (bs_look, lever_look, ms_look, bs_unique).
- FREEZE NOTE: R-1 (2026-12-04) recorded only in checkers.md at SUBJECT outside the denylist.
- critics launched ~06:45: slots, contract, identity, checks (all opus).
- critics (opus x4) launched 06:45 in ONE message; the Agent tool here ran them synchronously (no run_in_background available to a teammate); all four returned in 6.0-9.5 min with files complete (CRITIC COMPLETE); every final reply was undeliverable ("ended without SubagentHandback"), as COMMON predicted: files were the delivery. No resend, no nudge.
- sweeps finished during the critics' run (~10 min for ~20k compiles, faster than the 1 h estimate); identity and contract both read them in time.
- verification inline (one-call repros / quotes): R-1, R-3, R-8, R-10, R-12, R-16, R-4 HOLD. No verifier agent.
- overlaps: CONTRACT-1 = IDENTITY-1 (the --list-axes cli_flag column) — two lenses on one dump delta; the identity brief's "every dump delta is declared" and contract's "does the dump text match the spec" overlap by construction.
- budget: contract ran ~850 vs 700 share (said so); total ~1,750 of 3,000.
- draft at 06:56 (~18 min after setup end).

**Process observations:** the slots lens's census-first instruction produced the round's only answer finding (R-1) and the reader gaps of U2e-2 (R-2, R-5); the checks lens's "why is it red" question on S3893 found the accidental red. The coordinator's plant run (16 plants x product_check) gave an early independent view that S3893 was rc 0, confirming CHECKS-1 without a verifier.
**Proposed changes:** (1) COMMON template, check-adequacy lens: "for each LOUD plant, state the MECHANISM of the red (which line, which assertion); a red from an ordering/epoch artifact is not the named defect's witness" (r164 R-13). (2) Lens table, slot tracing: "a dead-start/empty proof over a PAIR of machines: census both halves" (R-1). (3) When two lenses are asked about dump deltas (identity: declared?; contract: matches spec?), give the dump to ONE lens (R-8 found twice).
**Framework notes:** a 4-critic code round on a ~1,000-line subject ran setup ~8 min (3 builds + 16 plants in parallel, niced), critics ~10 min, draft ~2 min; synchronous critic launch is fine when all four go in one message.
