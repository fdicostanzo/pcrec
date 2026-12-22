# Captures on the DFA: [ENG-TDFA]
verified: bbe2319ef418ac902ed6d89a026142a3a367a5d4 2026-12-22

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
for U1-U3 only ("fixcap3: go"); U4 waits on a timing rule frozen before data.

**Units** (docs/design/dfa_engine/fixcap_design.md §9):
- U1 = RF-2 + K188: override and island refusal read row 1's recorded verdict. LANDED 7f3f7f591; r231 READY WITH
  LISTED FIXES (F1: the verdict is recorded at the row's exits, loud CAPV_UNWRITTEN).
- U2 = RF-3: ONE parameterised DFA success writer for all six success/fill sites; `dfa_select` deleted; one
  group-0 helper `emit_group0`. LANDED 0fc9a6b73 (2026-12-15), byte-identical C; r233 READY WITH LISTED FIXES
  (F1 retry-fill hole closed by sabotage row S4538). U4 carries r233 F2 (census gate: every DFA success writes
  group 0 only through the writer) and F10 (emit_compound.c's part-group UNSET fill).
- U3 the fact, dark: LANDED 9d3f6fb0b (r240 READY WITH LISTED FIXES; fixes by tdfau3fix, u3tri's wide-class arm).
  `facts.def` row `group_offsets`, the kind bit derived from it; no emitted byte moved. Rulings that moved work to U4
  (fixcap_design.md §12): the `no-group-offsets` lever row (a lever needs its first reader) and a NEW composition
  listing surface (`--emit-facts` cannot list a `.rxt` composition: CLI path + facts_listing.md hunk), so U4 needs
  RE-SIZING; the reason order as built; U4 pins the gate floor (236 compile / 210 refuse) and the WHY movers 105/26/783.
- U4 the DFA consumer: row 1 reads the fact; answer identity; movers = the manifest's arms; the timing check
  (docs/design/dfa_engine/fixcap_design.md §6) gates the merge; carries r233 F2/F10 and U3's sabotage (10) first
  clause. Possibly an abi event if per-group lines read as scaffolding (D207). NOT started: [CHECKERS] U7
  (build go D222) has priority (D212 add. 1). Timing gate: bench O-129 answered I-187 (recommends set-grain geometric-mean cells
  with an A/A-measured floor, not x1.044 per cell; sizing 11-25 h = two windows); the rule is still to be frozen
  before data (D186, D206 add. 4).
- U5 the VM consumer: DEFERRED (D77).

**Later stages** (not designed): the operation-free and tagged finish passes, timed against stage 1; register
row 52. Related rows it narrows at U4: [CAP-SPAN], [CAPS-KNOWN], [CAPTURES-DFA-MB].
**Backreferences are separate** (D208 add. 1): reporting a capture is tags; matching a backreference on the DFA
needs its own proof ([BACKREF-FINITE], [BREF-SPAN]); see pred_mapping.md.
