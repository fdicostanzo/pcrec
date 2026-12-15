# Captures on the DFA: [ENG-TDFA]
verified: 5d7a912857961ea72a4c8a9b509f17088a438d18 2026-12-15

**Goal.** Tags in DFA states: START tags recover a match start in the forward scan (no reverse pass; subsumes
start landing), CAPTURE tags give submatch extraction so capture-bearing patterns need not route to the VM.
Owner rulings D208 adds. 2-6: a pattern whose only VM reason is captures gets a DFA artifact reporting them
(`RX_ENGINE` "dfa", `RX_NCAPS` > 1); DEFAULT ON for admitted patterns (add. 3); the timing check GATES the
landing under D186 + D206 add. 4's frozen noise floor (add. 4); and add. 5: the owner said "tag-cap-dial: agree (a) with lean", the lean being "yes in principle,
raise-only, the design choosing the cap's unit, no dial if the cap is structural"; main recorded it as agreement
with the lean, to be confirmed at the design round, so the dial is conditional, not a settled raise-only dial.

**Architecture.** docs/design/dfa_engine/tdfa_arch.md rev 3, ACCEPTED 2026-12-12 (reviews r226 NOT READY,
r227 READY WITH TEXT FIXES). Spike evidence: studies/dfacap_spike/ (priority-ordered TDFA matched PCRE2 capture
offsets, 0 mismatches over 730 census patterns). Population split of the older 739-pattern evaluation (docs/design/dfa_engine/tdfa_eval.md): 409
fixed-offset, 217 operation-free finish, 113 tagged finish.

**Stage 1 = fixed-offset captures only** (D208 add. 6: "the capture optimization that doesn't require an extra
pass of any kind ... puts the rest on even footing"). Design of record
docs/design/dfa_engine/fixcap_design.md rev 3 (reviews r228, r230): 456 of 820 admitted (a different population from the 739 above), 0 mismatches. Owner BUILD GO
for U1-U3 only ("fixcap3: go"); U4 waits on pcrec-bench I-187 and a timing rule frozen before data.

**Units** (docs/design/dfa_engine/fixcap_design.md §9):
- U1 = RF-2 + K188: override and island refusal read row 1's recorded verdict. LANDED 7f3f7f591; r231 READY WITH
  LISTED FIXES (F1: the verdict is recorded at the row's exits, loud CAPV_UNWRITTEN).
- U2 = RF-3: ONE parameterised DFA success writer for all six success/fill sites; `dfa_select` deleted; one
  group-0 helper `emit_group0`. LANDED 0fc9a6b73 (2026-12-15), byte-identical C; r233 READY WITH LISTED FIXES
  (F1 retry-fill hole closed by sabotage row S4538). U4 carries r233 F2 (census gate: every DFA success writes
  group 0 only through the writer) and F10 (emit_compound.c's part-group UNSET fill).
- U3 the fact, dark (DELIVERED 2026-12-15, lane/tdfau3 0895b55ed; code review + landing next): `facts.def` row `group_offsets`, the kind bit derived from it, listing row; artifacts
  byte-identical. IN FLIGHT (feature lane tdfau3).
- U4 the DFA consumer: row 1 reads the fact; answer identity; movers = the manifest's arms; the timing check
  (docs/design/dfa_engine/fixcap_design.md §6) gates the merge. Possibly an abi event if per-group lines read as scaffolding (D207).
- U5 the VM consumer: DEFERRED (D77).

**Later stages** (not designed): the operation-free and tagged finish passes, timed against stage 1; register
row 52. Related rows it narrows at U4: [CAP-SPAN], [CAPS-KNOWN], [CAPTURES-DFA-MB].
**Backreferences are separate** (D208 add. 1): reporting a capture is tags; matching a backreference on the DFA
needs its own proof ([BACKREF-FINITE], [BREF-SPAN]); see pred_mapping.md.
