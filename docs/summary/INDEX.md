# Summary index

One line per summary (topic, not file). Read all of them, then FRESH.md. Format and rules: CLAUDE.md here.

- [Predicate <-> pcrec mechanism](pred_mapping.md) — which predicate blocks are pcrec mechanism; checker (start, read) rows; labels vs captures; exact span
- [Checkers and lookaround on the DFA](checkers_lookaround.md) — [CHECKERS] U1-U3 and the default flip, D206 rulings, r232 classes, [FLIP-LOSSES]
- [Intersection and difference](intersection.md) — `A&B`, `A&~B`: meaning, switch, refusals, groups, rulings, open
- [DFAs as code, who finishes](dfa_code.md) — one writer, finisher table, gcc work on the group step, [JUMP-TABLE]
- [One-pass `^` search](caret_scan.md) — on by default, off switch, slow texts; compounds
- [Captures on the DFA](captures_tdfa.md) — [ENG-TDFA]: owner rulings D208, stage 1 fixed-offset captures, units U1-U5 and their state
- [Testing: what runs where](testing.md) — the full suite is the CLOUD's, no box window; run times, what stays on the box, verdicts
- [Search sites and the memfn kit](search_kit.md) — delegation D146/D147, D210 scalar first, the closed walk-vs-V1 record, [OPT-A] evidence
