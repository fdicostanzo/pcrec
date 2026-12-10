# k177tri3 report

## Summary
Both K177 test expectations still red after k177tri2 are fixed; tests only, no src/ edit. Both suites rc 0.

## Fixes
1. tests/codegen/run_vm_identity.sh: the K177 size-cap decline population re-pinned 1 -> 2. The second member is the deeply nested `(?:(?:...a*)*...z|[ab]*a[ab]{13}c?d?e?f?` witness added to tests/size/size_decline_dfa.rxt by k177fix2 (r183 CON-3); it stamps "dfa over the emitted-size cap: 1142403 bytes (limit 1000000)", the size reason, not the state cap.
2. tests/codegen/run_anchored_match.sh section 6b: the 136-byte gap is entirely stamp text. Compiling a declined witness and the same pattern with --engine=vm, the only differences are RX_ENGINE_SEL (size-cap-retry vs forced, +8, once) and RX_ENGINE_WHY (the refused DFA's figures vs "--engine=vm", twice: the define and the descriptor field), plus 2 bytes from the old test's different -o name (kvm.c vs k.c, so `#include "kvm.h"`). The test now compiles the VM control to the same -o name and asserts lo == vm + delta exactly, where delta = len(sel)-len(sel') + 2*(len(why)-len(why')) is derived from the compiler's own strings (template read off a real declined artifact; figure digits from the dropped DFA artifact's size; cap in force). Measured: 23414 = 23276 + 138. No non-stamp part, so no code-side question.

## Runs
Premise: both FAIL lines present in the k177tri2 logs. Build, then test-anchored-match rc 0 (6b PASS) and test-vm rc 0 (K177 pinned at 2), each under scripts/boxlock run. Logs: /var/tmp/pcrec-pcrec/scratch/k177tri3/test-anchored-match.log, test-vm.log.

## STATE AT HANDOFF
Committed on lane/k177tri3. Rulings file k177tri3_rulings.md empty/absent; none applied. Nothing owed.
