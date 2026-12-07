# recidk177 (2026-12-06, sonnet) — ABASEPIN re-pin + [linkage] stops reading the declined-size figure

## Summary
Cloud run 47730329669 on d5bf65ea0 (triage recidtri): (A) differs on 3 call-free patterns, all explained; [linkage] differed on 2 K177
patterns only in the byte figure of `dfa over the emitted-size cap: N bytes (limit CAP)`. Both fixed check-side; src untouched
(spec limits.md 8.5 para 3b defines the figure as the declined attempt's own size, which includes its `.flags` line).

## Changes
- 5ce07b4b4: ABASEPIN 354daf172 -> d5bf65ea0, history comment names the evidence (cloud run 47730329669; 1 K178 never-match + 2 K177 size-cap declines, 0 unexplained; manager ruling 2026-12-06).
- [linkage] in tests/codegen/run_recursion_identity.sh: after the `.flags` strip, a `sed -E` rewrites only the digits N in `dfa over the emitted-size cap: N bytes (limit` on both sides. It hits both places the figure is printed (`#define RX_ENGINE_WHY` and `.engine_why`). Wording, CAP, offset and every other byte stay compared.
- Other gates comparing two flag spellings of one pattern (listed, not changed): tests/atomic_groups/run_atomic_diff.sh already normalises RX_ENGINE_WHY/.engine_why wholesale (no blind spot). tests/codegen/run_vm_identity.sh (--no-captures vs default, flags minus 4) has the same SHAPE of blind spot if its population ever holds a size-cap-declined DFA pattern; it compares whole files otherwise, so the 3-line normalisation would apply but its population was not checked here: flagged for the manager. run_prechecks/possessify/prefilter only compare the flags VALUE, not artifacts.

## Plants
Premise: `[ab]*a[ab]{13}c?d?e?f?` default vs -fno-splice-calls differ in exactly the `.flags` line (0ULL vs 8192ULL) and the figure (1071145 vs 1071148) at two lines (24, 627).
Used the sed expression extracted from the script, on the real emitted files (main's build/pcrec; src identical to this branch):
- without normalisation (flags strip only): DIFFERS (the 2-pattern red reproduced).
- with: SAME.
- (i) why wording changed ("cap:" -> "limit:"): DIFFERS. CAP changed (1000000 -> 1000001): DIFFERS. Tail changed ("offset 0" -> "offset 1"): DIFFERS.

## Runs
- Local full recursion-identity run NOT done (box-heavy); my worktree build waited for boxlock behind queue jobs (900 s timeout hit), so the plants used main's build, read-only.
- Cloud recidentity run dispatched as last act on the final sha: see the DONE line in the lane's closing message. OWED: its verdict.

## STATE AT HANDOFF
Rulings file was empty (no R-n). Branch lane/recidk177: re-pin commit + [linkage] commit + this report. Nothing else pending.
