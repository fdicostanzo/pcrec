# Captures on the DFA: [ENG-TDFA]
verified: 7721c7972c601b63c4ecf6b3aa4260eaa1d70240 2026-12-31

**Goal.** Tags in DFA states: START tags recover a match start in the forward scan (no reverse pass; subsumes
start landing), CAPTURE tags give submatch extraction so capture-bearing patterns need not route to the VM.
Owner rulings D208 adds. 2-6: a pattern whose only VM reason is captures gets a DFA artifact reporting them
(`RX_ENGINE` "dfa", `RX_NCAPS` > 1); DEFAULT ON for admitted patterns (add. 3); the timing check GATES the
landing under D186 + D206 add. 4's frozen noise floor (add. 4); and add. 5: a tag cap's dial is agreed in principle
(raise-only, the design choosing the unit, none if the cap is structural), to be confirmed at the design round.

**Architecture.** docs/design/dfa_engine/tdfa_arch.md rev 3, ACCEPTED 2026-12-12 (reviews r226 NOT READY,
r227 READY WITH TEXT FIXES). Spike: studies/dfacap_spike/ (priority-ordered TDFA matched PCRE2 capture
offsets, 0 mismatches over 730 census patterns). Older split: tdfa_eval.md.

**Stage 1 = fixed-offset captures only** (D208 add. 6: no extra pass of any kind). Design of record
docs/design/dfa_engine/fixcap_design.md, revised after four reviews (lanes capdesign2 to capdesign5): of 877
captures-only patterns 503 have every group at a fixed place, and 471 of them get the SPLIT (§4): search and find-all end at
the DFA's span and fill the groups by addition, match-here keeps today's VM code. Search and size about halve in instruction
counts; class patterns of fixed width can search slower without a match, as their group-free twins do. The whole-artifact move to the DFA stays only for `--engine=dfa`, `&` and the UCP boundary. Owner BUILD GO for U1-U3
("fixcap3: go") and U4a-U4d (D208 add. 7). A split over a cap is dropped; its search never calls match-here (§4.2).

**Units** (docs/design/dfa_engine/fixcap_design.md §9):
- U1, U2, U3 LANDED (7f3f7f591, 0fc9a6b73, 9d3f6fb0b; r231, r233, r240): one DFA success writer for every fill site, and the
  `facts.def` row `group_offsets`; no emitted byte moved.
- U4 the consumer, four landings: U4a groundwork LANDED (2026-12-25; register row 54 closed, `cand_finish_of` takes
  its asker, r233 F2's one-writer census; r359 fixed; no byte moved), U4b one `.rxt` target's listing (§12, `--target`) LANDED
  (2026-12-25, r361). U4c LANDED (2026-12-25; r364 fixed): a full DFA artifact reports fixed-place groups under
  `--engine=dfa`, and by default where no VM can run the pattern (`&`, a UCP boundary in utf8); no earlier artifact
  moved, no abi event. U4d, the split of the 471, is FOUR units (§9):
i the reverse floor (D208 add. 10; BUILT, lane backfloor, tuning §2.62), ii groundwork, no mover, BUILT (lane/capu4d2),
iii the split built switched off, BUILT (lane/capu4d3; abi 121, `RX_VM_SEARCH`, `-fno-vm-free-search`, tuning §2.63), iv the switch, BUILT (lane/capu4d4): the split is the
default, 566 corpus rows (a pattern with its options; 513 distinct patterns) split and 10 that never match become DFA artifacts,
timed (§6) and cleared by D257 with one TEMPORARY row, `narrow-place`: no window search where no place of the match
admits at most two byte values (17 texts, tuning §2.63¶2a).
D208 add. 9, 10: fix search choice before iv. New split conditions: no `--engine=vm`, no live counter loop (§4.1).
- Next after U4: group 0 at a fixed place, `(?<0>B)` (§7), then tag edges (§8).
- U5 the VM consumer: DEFERRED (D77).

**Moving groups** (D247; design docs/design/dfa_engine/tag_design.md): the search finds the match, then one walk over it
(`<p>__groups`) writes the groups. T1 (dark) LANDED a86c1daa7 (r416). T2, only under `--engine=dfa`,
LANDED cf579b32d (r418). T3, T4 (the default): NO go; they need the bounds and a timing night.

**Later stages** (not designed): register row 52. U4 narrows [CAP-SPAN], [CAPS-KNOWN], [CAPTURES-DFA-MB].
**Backreferences are separate** (D208 add. 1): reporting a capture is tags; matching a backreference on the DFA
needs its own proof ([BACKREF-FINITE], [BREF-SPAN]); see pred_mapping.md.
