# Captures on the DFA: [ENG-TDFA]
verified: 9059081d43e17ec80de30ec1809dbbce717e8af2 2026-12-31

**Works by default.**
- FIXED-PLACE groups (every group a fixed distance from the match's start or end; `(\d{4})-(\d{2})`, `(a+)b`), the
  pattern unable to match empty: `_search` and find-all take the DFA's span and fill groups by addition
  (`<PREFIX>_VM_SEARCH` "dfa"); match-here keeps the VM (D257, U4d-iv LANDED 2026-12-31). A pattern that never
  matches becomes a DFA artifact. Off: `-fno-vm-free-search` (docs/spec/tuning.md §2.63).
- TEMPORARY row `narrow-place` (D257): where the window search would run and no place of the match admits at most two
  byte values, the old forward scan stays (17 of 532 corpus patterns); goes when the window loop stops losing (R-69).
- A full DFA artifact reports fixed-place groups where no VM can run the pattern (`&`, intersection.md; a UCP
  boundary under utf8).

**Only under `--engine=dfa`.** The whole artifact on the DFA: fixed places, and MOVING groups (T2, D247: the search
finds the match, one walk `<p>__groups` writes them). Refusals: docs/spec/cli.md §1.13¶1a.
`([a-z]*)` by default keeps the VM's search.

**Not built.** Moving groups by default (T3, T4: NO go; need bounds and a timing night; gcc cost: dfa_code.md);
group 0 at a fixed place `(?<=..)` (`(?<0>B)`, docs/design/dfa_engine/fixcap_design.md §7); tag edges (§8); the VM
consumer U5 (D77); backreferences on the DFA ([BACKREF-FINITE], D208 add. 1; pred_mapping.md).

**History.** Rulings D208 adds. 2-10, D241, D242. TDFA architecture accepted (docs/design/dfa_engine/tdfa_arch.md);
stage 1 design docs/design/dfa_engine/fixcap_design.md. U1-U3 (writer, fact), U4a-U4d landed; T1, T2 landed
2026-12-29 (docs/design/dfa_engine/tag_design.md). The finisher table (dfa_code.md) holds who fills what; on main since 2026-12-31.
