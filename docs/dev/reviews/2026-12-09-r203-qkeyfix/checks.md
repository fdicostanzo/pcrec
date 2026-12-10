## Findings

- CHK-1 CONFIRMED, severity maintenance, effort S (add one case), blast radius test only. Section 33 uses only REST="kk"/"kdep" (no dash, no dot) in every key, so a normaliser whose REST class drops '-' (tightened regex `[A-Za-z0-9_.]+`) or that refuses any key with >=3 dashes survives 10/10 (mutants M10, M11). Real keys have dashed REST (e.g. main-k182-land), which the tightened norm_key would leave unstripped: full-key calls would then return none/error. Repro: copy scripts/ to a scratch dir, replace REST class in boxqueue:271 with `[A-Za-z0-9_.]+`, run section 33 -> 10 pass 0 fail. Same test with keys textually changed to `150-main-k-k` passes on BASE and (control) shows the mutant would fail only if such a key is used (see PROBED). Fix: use a dashed REST (and a dotted one) in at least one key.
- CHK-2 SUSPECTED, severity design/test-gap, effort S. The loosened regex (no `--` exclusion, M9) survives 10/10; behaviourally near-equivalent (a `--` name cannot exist, valid_name rejects it; only after's message text for an invalid key differs), so low value; a case `after 150-main-a--b` expecting the literal key echoed would kill it. Also untested: the documented ambiguity "OWNER never numeric" (short key 42-foo-bar is stripped to foo-bar).

## PROBED-AND-HELD

Runner: trimmed preamble (lines 1-60) + section 33, in checks/w/scripts/tests/qk.test; PCREC_TMPDIR=checks dir.
BASE (subject script): 10 pass 0 fail. Pre-fix base_boxqueue: 2 pass 8 fail (the section does detect the original bug).
M2 identity: 2/8. M3 always-strip: 2/8. M4 state w/o norm: 7/3. M5 after w/o norm (cmd_state still normalises): 9/1 (caught only by the message text 'waiting on main-kk'). M6 retry w/o norm: 8/2. M7 cancel w/o norm: 9/1. M8 `set -- "$k"` dropped: 9/1. All killed.
M9 loosened (no -- exclusion): 10/0 SURVIVES (CHK-2). M10 REST without dash: 10/0 SURVIVES (CHK-1). M11 dashed REST not stripped: 10/0 SURVIVES.
Sub-part: expected values are literals or sibling-observed states (st via state, filesystem -f pending/), none derived from after's own text (the head -1 is compared to a literal). No vacuous chain: the `>/dev/null; [ $? = 77 ] && ...; [ $? = 77 ]` form fails correctly when the first test is false (second [ sees 1); the --no-start jobs kk/kdep are run via run1 and asserted green. One weakness: 'unknown key -> 1' uses OWNER-REST form only (150-main-nosuch passes through norm_key to main-nosuch, fine).

## End
CRITIC COMPLETE
