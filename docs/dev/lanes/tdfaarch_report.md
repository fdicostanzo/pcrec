# Lane tdfaarch report: [ENG-TDFA] architecture note (tagged DFA registers)

Lane tdfaarch (opus), 2026-12-12, branch lane/tdfaarch cut from main bc98f6507. NO BUILD GO: design/architecture
only. The note is `docs/design/dfa_engine/tdfa_arch.md`. The brief's path, docs/design/tdfa_arch.md, was refused by
the D205 placement check, which names the family directory; ruling R1 confirmed the new path.

## Requirements read

All read at T = bc98f65072a31d2ec4bcd9e09cb3574f0ba28e5b.

- The plan row [ENG-TDFA].
- The research memo (dfa_engine/dfa_captures_research.md), stages 0-4 and its §5.2 file table.
- The spike: the capspike report and studies/dfacap_spike (results F3-F5).
- checkers.md Part 4 (unit U5) and §7.5.
- checkers_arch.md S9, S15 and PR-4.
- eng_compose_arch.md rev 3.2: its tagged-dfa-registers block row, PR-B..PR-L, and design questions 3, 8 and 11.
- building_blocks.md: the blocks `tag-edges` and `tagged-dfa-registers`, and §10.1.
- D208 and its addendum 1.
- The owner rulings rev4-or-capture (a), capture-before-compose (b) and compose-first (a).
- D26.

Rulings crossed: D9's Revisit-when trigger is met, and D42 item 2 is crossed (owner question `dfa-reports-captures`). The note lists every other D-row it relies on.

Premise tests:

- eng_compose_arch.md's own STATUS line still reads "DRAFT, REVISION 3.2". The plan row [ENG-COMPOSE] and commit 8a0b012a3 record it as accepted on 2026-12-10. I treated it as accepted, read it as the stale header it appears to be, and did not take it for a contradiction of the brief. The manager may want to fix that header.
- lib/pcrec.h and match_api §5 still say "NCAPS > 1 implies the VM engine". Wave G's dead-group elision already makes that false. The feature's spec hunk would fix it either way.
- The checker payload at T is a positional tuple (`PAY_DIST`, `PAY_OBL` as an enum), not a declared row table as checkers.md plans. The note classes it WIDEN, with CHAIN->TABLE as a conditional secondary class.

Today, from build/pcrec built at T:

- `(a|b)c` compiles to the VM, with the reason "capture group at pattern offset 0" and the hybrid prefilter.
- With `--engine=dfa` the same pattern is refused.
- I re-ran the research census (C-38) under boxlock. Of 6,508 patterns, 820 go to the VM only because of their captures; 714 of those run the hybrid prefilter.

## Site map summary

FORM full. The map has 24 sites; at least 14 of them are existing decision sites.

| Class | Count | Sites |
|---|---|---|
| ROW | 7 | the engine verdict's `captures` row; `build_kinds[]`; the emitted forms; RECOVER `landing`; FINISH (or an `acc_value_kinds[]` row); the build-site/Job machine; `decline_kinds[]`/`fit_rungs[]` |
| SHARED | 2 | the captures question's 3 spellings; the 4 success-write spellings |
| SHARED, conditional | 1 | "a self-loop is a stay": at least 8 functions |
| WIDEN | 10 | `ast_bare`; trie key (conditional); `NfaLower` plus its memo key; the NFA node kind; the payload tuple; the `DState` operation column (+ACCESSOR); minimizer labels; the notempty retry; the artifact contract; `nfa_splice` |
| AS-IS | 4 | the state key (conditional on tags staying in the payload); `\K`; `br_strip_caps`; the `Dfa.tagged` name collision |

Register verdicts:

- Row 1 rides first. Its WHERE has drifted: `cand_rows[]` is now at :11587, `unanch_scan` at :15219, `emit_rev_end` at :16269 and `emit_landmark_walk` at :16439, and there are 27 `cand_finish_of` tests, not 26.
- checkers_arch PR-4 rides first, because its named event is this feature's operation column.
- H-ABI joins.
- Row 19 joins.
- Rows 6a and 7a and eng_compose PR-C and PR-D are conditional on design choices.
- Rows 2, 3, 15 and 18, A-VERDICT, A-REV, A-ISL, PR-J and PR-L are not carried, each with its reason in the note.

The note proposes two register rows: one stay-edge question, and a trie key that states what it covers.

## Remodels that land first

There are 4 units. Each is a no-mover gated by byte identity and lands separately, without the feature.

| Unit | What changes shape | Size | Binding sabotage rows |
|---|---|---|---|
| RF-1, register row 1 | start-table rows carry their recover/finish act | M | S223, S787, S741, S777 |
| RF-2 | one recorded captures verdict, read by the `--engine=dfa` override and by `island_refuse` | S | none anchor the moved lines; `run_axes.sh`'s refusal pattern is the check |
| RF-3 | one DFA success writer in place of four group-0 writers | S-M | S788, S439, S510 (its reach line pins the function name) |
| RF-4, checkers_arch PR-4 | `Dfa` read and written through its owner's accessors | M | per that row's anchor rule |

## Open questions for the owner

Each question has its slug, a run TODAY line, a hand-worked EXAMPLE and a LEANING in the note.

- **`captures-in-dfa-target`** (CONFIRM). Is the target that a pattern sent to the VM only for its captures gets a DFA artifact that reports them? TODAY: `(a|b)c` compiles to the VM because of its capture group (run). EXAMPLE (hand-worked): `(a|b)c` on "xbc" gives a DFA artifact with match 1..3 and group 1 = 1..2. LEANING: confirm. building_blocks §10.1, D194 addendum, D208 addendum 1 and the 12-11/12-12 rulings already point this way.
- **`dfa-reports-captures`**. May a DFA artifact report `RX_NCAPS` > 1 while `RX_ENGINE` stays "dfa", and may `--engine=dfa` compile such a pattern where it is admitted? This crosses D42 item 2. TODAY: the pattern is refused (run). EXAMPLE (hand-worked): `RX_ENGINE "dfa"`, `RX_NCAPS 2`. LEANING: yes, and the spec hunk replaces D42.2's sentence.
- **`tagged-admission-gate`**. Where a pattern is admitted, does it always take the tagged DFA, with the landing gated by a timing check over the captures-only population, or only where it is priced faster? Is the off switch a public deny flag or a test lever? TODAY: VM with the hybrid prefilter for 714 of the 820 (run). EXAMPLE (hand-worked): `x(a|b)+y`. LEANING: always take it where admitted, behind a timing check; a public deny flag only if that check finds a class it slows (D195: 6 free public bits).

## STATE AT HANDOFF

- T: bc98f65072a31d2ec4bcd9e09cb3574f0ba28e5b.
- Note: docs/design/dfa_engine/tdfa_arch.md, STATUS DRAFT, for the pcrec-critic ARCHITECTURE mode.
- Last ruling applied: R1 (the note's path, and the CLAUDE.md file to update).
- Other files: docs/design/dfa_engine/CLAUDE.md gains one line, and the lane history index gains this report's entry.
- Scratch, not committed: $PCREC_TMPDIR/scratch/tdfaarch/ (census.tsv, cmds.sh, tables_byfile.txt).
- The note cites existing ids only and mints none.
- OWED: none
