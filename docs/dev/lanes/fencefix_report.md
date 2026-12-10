# fencefix report: narrow the G7 harness-lever fence to the public surface

## Premise test
`bash tests/compound/run_lever_fence.sh` on lane/fencefix (01cfd729b) before any edit printed `FAIL (c)`: 12 mention lines, the two docs/spec lines (registry.md §6, tuning.md §2.32) plus tests/core, tests/lookaround, tests/registry, sabotage S3953. Premise true. (The worktree needed `make` first: no build/libpcrec.a.)

## Fence scope
The fence's header names its purpose as what a caller can learn of the lever (G7: hidden visibility does not fence the static archive, so the spelling must stay off what a caller reads). Check (c) now scans the PUBLIC SURFACE only: docs/guide, README*, examples/, lib/. In docs/spec a mention passes only on a line carrying `harness-only` (the marker tests/registry's axes_registry_check.sh enforces); both real spec lines carry it. tests/, scripts/, src/, cli/, memfn/ are out of scope. cli/ was dropped, not narrowed: the old fence allowed all of cli/main.c, so it never covered the help text. The documented purpose does not require tests/ or src/, so the STOP RULE did not fire.
ALLOW regex: 29 top-level arms (about 40 counting inner alternations) before, 0 after (no allowlist; no public-surface path needs one). Header, docs/testing.md test-compound entry, tests/compound/CLAUDE.md and cli/CLAUDE.md updated. No src/ edit, no new S id, no sabotage row moved (S907/S909 plant globals, not mentions).

## Controls
Fence output: 3 checks, 7 controls, PASS. Kept: planted unmarked spec mention reds. Added: marked spec line passes; unmarked docs/guide mention reds; a tests/ mention is out of scope (passes). Controls (a) x2 and (b) unchanged.

## Gates
- fence: PASS (3 checks, 7 controls)
- `make test-compound`: PASS (run on the edited script; a second run after the doc edits is in the scratch log)
- `python3 -I scripts/m6read_check_sab_anchors.py`: rc 0 ("all runner plants apply")
- owed: fencefix-test (make test), queued

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty). Branch lane/fencefix, committed. Queue job key: see the fencefix-test entry in `scripts/boxqueue status`.
