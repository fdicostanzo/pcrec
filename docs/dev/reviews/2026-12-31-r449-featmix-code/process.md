- 15:35:19 freeze: subject 3c27a45cf base 08efc6f6a main c091bab86 origin/main af99e4aae; setup runs started
- launched 15:37 both critics (opus, unnamed); both files complete by 15:58; no nudge needed (final replies failed to arrive, as BR-25 expects). Setup wait: my briefs allowed one process before SETUP DONE; sweep critic started a JOBS=2 run early, disclosed.
- no kill of a critic needed; no blinding leak seen
- 16:12 draft written; verification inline (P1, P2, all7, crash, crash3, crashprobe, oldref, spec examples) plus a trial fix in a lent copy
## Process observations
- Both critics finished in 21-23 min; one overlap (F1), found from two sides (facts call, proof call), useful.
- Neither final reply arrived; files were complete. BR-25 held.
- The sweep critic started JOBS=2 before SETUP DONE and its emit_sweep.py.test ran over the process cap: a suite's own pool (BR-14) was not named in COMMON.
## Proposed changes
1. CHECK: "every new runner that calls a compiler gets a stub that dies by signal on a few inputs; red must name the input" (F1, F5).
2. CHECK: "a false twin per independent bound of a claim" (F3).
3. BR-14: name scripts/tests/emit_sweep.py.test as a tool with its own pool (6 sweeps x 4 jobs).
## Framework notes
- A trial fix by the coordinator (about 6 min) turned six proposals into measured ones and found 133 unasked patterns answerable by one line.
