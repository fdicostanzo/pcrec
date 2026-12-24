# Captures on the DFA: [ENG-TDFA]
verified: bd7858ee119098b525e07656762d453611a75cd0 2026-12-24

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
docs/design/dfa_engine/fixcap_design.md, revised 2026-12-24 after review r354 (lane capdesign2; PROPOSED): of 877
captures-only patterns 503 have every group at a fixed place, and 471 of them get the SPLIT (§4): search and find-all end at
the DFA's span and fill the groups by addition, match-here keeps today's VM code. Instruction counts: search and size about
halve, match-here unchanged; six class strings search up to x2.3 slower on text without a match, as their group-free twins
do. The whole-artifact move to the DFA stays only for `--engine=dfa`, `&` and the UCP boundary. Owner BUILD GO for U1-U3
only ("fixcap3: go"); U4 waits on his answer to the note's page.

**Units** (docs/design/dfa_engine/fixcap_design.md §9):
- U1 = RF-2 + K188: override and island refusal read row 1's recorded verdict. LANDED 7f3f7f591; r231 READY WITH
  LISTED FIXES (F1: the verdict is recorded at the row's exits, loud CAPV_UNWRITTEN).
- U2 = RF-3: ONE parameterised DFA success writer for all six success/fill sites; `dfa_select` deleted; one
  group-0 helper `emit_group0`. LANDED 0fc9a6b73 (2026-12-15), byte-identical C; r233 READY WITH LISTED FIXES
  (F1 retry-fill hole closed by sabotage row S4538). U4 carries r233 F2 (census gate: every DFA success writes
  group 0 only through the writer) and F10 (emit_compound.c's part-group UNSET fill).
- U3 the fact, dark: LANDED 9d3f6fb0b (r240 READY WITH LISTED FIXES; fixes by tdfau3fix, u3tri's wide-class arm).
  `facts.def` row `group_offsets`, the kind bit derived from it; no emitted byte moved.
- U4 the consumer, NOT started, proposed as four landings: U4a groundwork (register row 54, `cand_finish_of` takes its asker,
  r233 F2), U4b the listing of a `.rxt` composition (§12), U4c the full move where there is no VM or `--engine=dfa` asks,
  U4d the split of the 471, with a public deny flag and the new stamp `RX_VM_SEARCH` (one abi step); only U4d waits for the
  timing rule (§6: 69 patterns, one night window, five classes judged each by itself, a floor measured in the window).
- Next after U4: group 0 at a fixed place, `(?<0>B)` (§7), then tag edges (§8).
- U5 the VM consumer: DEFERRED (D77).

**Later stages** (not designed): the operation-free and tagged finish passes, timed against stage 1; register
row 52. Related rows it narrows at U4: [CAP-SPAN], [CAPS-KNOWN], [CAPTURES-DFA-MB].
**Backreferences are separate** (D208 add. 1): reporting a capture is tags; matching a backreference on the DFA
needs its own proof ([BACKREF-FINITE], [BREF-SPAN]); see pred_mapping.md.
