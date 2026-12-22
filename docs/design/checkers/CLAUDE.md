# docs/design/checkers/ — checkers design notes

Design notes of this family, moved out of docs/design/ ([DESIGN-DIRS]); the living-note rules, the three
standing questions and the glob rules are in the parent docs/design/CLAUDE.md. A dead old path in a
dated record resolves through docs/design/MOVES.tsv.

## Files

- `checkers_arch.md`, `checkers.md` — [CHECKERS] arch note; design (+ `checkers_model/`); `../eng_compose_arch.md` — [ENG-COMPOSE] arch.
- `span_row.md` — [CHECKERS] unit U7, the exact-span row (`A & B`, `A & ~B`): design rev 3 (after r266, r270, r272; census run, STOP: U7a waits for [DFA-WIDE-STATES]), units U7a-U7e (model: `checkers_model/span/`).
- `checkers_d27_extract.md` — checkers_d27_extract.md — the [CHECKERS] blinded author's extract
- `span_limit_question.md` — the owner's question `span-size-limit` (D213) on one page: what limit `A & B` should have, from the study `studies/dfa_cost/`.
