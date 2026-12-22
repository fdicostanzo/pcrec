# Lane u7rev2: revision 2 of the exact-span row design (`A & B`, `A & ~B`, [CHECKERS] U7)

2026-12-21, opus. Input: `docs/dev/reviews/2026-12-21-r270-u7span2.md`, D213, D214, rulings R-1 to R-4. Design and model only; nothing under src, cli, lib, memfn or tests changed.

## Summary

- All 17 findings are carried out. The three wrong answers are closed: a subroutine call in or into an operand is refused by name; the resolver runs between the composer and the
  match-split derivation; a flag around `&` is refused by the parser.
- The optional package of `&` and `~` is the only writer (D214), built with U7b, off by default, enabled by name. The test-only notation is gone.
- The model gained two families (calls; an outer `^` beside operands) and two plants, and PCRE2's `$` before one final newline: 8 families, 0 wrong in either comparison, 12 of 13 plants red (the 13th is the expected 0).
- The census's reach half is counted and committed: 21 of 35 programs work, 40% are refused, 10 of the 14 refusals by the flag row. Its size half is still an open question and was not run.
- The design is 523 lines against rev 1's 432: the package section, the hook table and the census reasons are new text; nothing was appended as notes.

## Findings by id

"Re-run" = I ran it at this tree; "read" = I read the code or record; "critic" = carried on the critic's evidence.

| id | what was done | check |
|---|---|---|
| G1 | row 4 refuses a call inside an operand, or one whose target holds an `&` or lies in an operand; "call" in the VM row is now "recursive call" | re-run: `(^a)(?1)` and the DEFINE shape are DFA; `(a)(?1)` gives 0 2 on `aa`, `(^a)(?1)` no match; plant `callthrough` 10,902 wrong |
| G2 | tree check and resolver between composer and derivation; both hooks tabled with what they read | read (the list in `compile_driver`, `q_rewrite`); re-run `^x\|ab$` is "split"; plant `derivefirst` 14,306 wrong. The model has no outer `$`, so it runs the witness without it: (1,3) in all three arms |
| G3 | row 2, decided by the parser (R-2) | re-run: `(?i)[abAB]{2}` and `[abAB]{2}` compile to the same C but for the pattern text, so nothing downstream can see the flag |
| G4 | rows for code bytes and the context caps; one limit test behind a `^` | re-run: refused at 690,888 code bytes; 32 sets and 16 atoms both reached |
| G5 | table row "leave", and where the end-of-subject row runs | read (dfa.c, the N_CHK case); 6/5 against 5/4: critic |
| G6 | row 12 for `-fprefilter` and `--emit-ir`; `refuse_k7` listed; message prints the number that bound; every `&` refusal searched for `--engine=vm` | re-run: all three texts; a 64-class pattern prints ">31250 states" |
| G7 | row 13 with its own words; one record, `Ctx.span` | re-run: today's text on `(?=ab)\w+\b` |
| G8 | one newline counts as empty for `$` and `\Z`; the old row 7 is gone; the construct is named before the captures | re-run: nl family 1,080 of 1,280 admitted, 130,680 cases, 0 wrong (the critic's numbers); `(a)\1` stays on the VM without captures |
| G9 | plants paired or moved as disposed; refusal-text gate in U7a; `span_check` pins, serial comparison, dead worker | read |
| G10 | the condition is real; group `many` (13), STOP at 7; a reason per number | R-3; list written without running it |
| G11 | `census_programs.tsv`; three compile errors dropped; file option and chains read explicitly | re-run: 18 printed answers, 0 wrong in three arms; flattening 0 differences on 68,448 cases |
| G12 | row 14 "not built yet"; the engine row is in U7b | read. I keep row 14 until U7d, not U7c: before U7d the limit messages would be wrong |
| G13 | dropped by R-4 | - |
| G14 | bounds, quotations, checkers.md (3 places), S27, pages, `--count-groups` | re-read; 8,193 re-run |
| G15 | over = more than 135,000 mandatory cells | re-run: 82,635 mandatory cells build at 918,463 bytes; 164,430 are refused at 1,004,127 |
| G16 | `$` is "at most one final newline"; the 17,504 programs cover `^` and `\z` | read |
| G17 | `calib` has a default directory | re-run without the variable: 0 of 8 differ |

### Refusal rows: premise and advice, run once each

`&` cannot be compiled yet, so a premise is run on the piece, and an advice on the advised piece; the answer of a whole program is the model's.

| row | premise on today's compiler | advice |
|---|---|---|
| 1 no left operand | `~a` is plain text today; the model needs a left side | none given |
| 2 flag around | `(?i)` leaves no trace in the C (G3 above) | `(?i:[ab]{2})` builds, matches; works |
| 3 `&` in a filter | no compiler form; the model answers it (nest family) | none given |
| 4 call | `(^a)(?1)`: DFA, not VM | written out: `^a^a` builds and never matches, as the truth is; `a+b` for `(?&x)b` builds, 0 3 on `aab`; works |
| 5 `\G` | `\Ga`: DFA | none given |
| 6 `(?m)^` | `(?m)^a$`: DFA | none given |
| 7 lookaround, `\b` | `\ba`, `(?=a)a`, `(?<=x)a`: DFA | none given |
| 8 anchor on some paths | the resolver's own; anch family 1,176, nl 200 | none given (rev 1's `\z` advice never worked and is gone: `a\z\n` matches nothing) |
| 9 cut | `(?>a\|ab)c`, `(?:a\|ab)++c`: VM; `(?>a+)b`, `(?>\d+)`: DFA today, kept by the new discharge rule | none given |
| 10 needs the VM | `\1`, `${v}`, `(?C1)`, `\K`, `(a(?1)?b)`, `(?=a+b)a`: all VM | none given |
| 11 capture | `(a)b`: VM | `--no-captures`: DFA; works |
| 12 options | `--engine=vm` builds a VM; the other two refuse and advise `--engine=vm` | drop the option: works |
| 13 Unicode `\b` | refused today with lookaround words | `(?=a)\w+(?aW:\b)` builds, 1 4 on `xaab`. The review's bare `(?aW)` in front would meet row 2, so the message scopes it |
| 14 not built yet | the design's own | none given |
| 15 states | `.*a.{15}`: past 32,000 | simplify |
| 15 attempt states | `^.*a.{12}b`: past 10,000 | the option alone leads to the code limit (2,243,460 bytes); with the code and source options raised too it builds |
| 15 code bytes | `^(?:a\|b)*a(?:a\|b){11}c`: refused | the option alone leads to the source limit (1,100,773); both raised: builds |
| 15 source bytes | the 35-class `{7}` pattern: refused | `--max-emit-bytes=2000000`: builds |
| 15 subset elements | `a{10000}b`: refused; `a{8000}b` on the automatic route: falls to the VM with a note | `--max-subset-elems=60000000`, `--engine=dfa`, `--max-auto-dfa-elems=48000000`: all build a DFA |
| 15 NFA states | `(?:a{65535}){3}`: refused | the option alone leads to the subset limit; I found no small witness where it is enough |

## Census table

One line per program is in `docs/design/checkers/checkers_model/span/census_programs.tsv` (check: `cells.py programs`).

| half | outcome | reached by | known already? |
|---|---|---|---|
| reach | STOP, fewer than 10 work | 9 of 35 | decided: 21 work |
| reach | STOP, more than half refused | 18 of 35 | decided: 14 |
| reach | GO, if M-23 is answered or the owner accepts the flag row | 14 refused, 10 by that row | **this one** |
| size | none: repair | `calib` differs | 0 of 8 today |
| size | STOP, 5 or more of 20 `three` | five counting stacks past 32,000 | open; unlikely |
| size | STOP, 7 or more of 13 `many` | seven large stacks | open; JSONL 4 fits (96,254 cells) |
| size | GO with a condition, 2-4 or 4-6 | four `many` over | open |
| size | GO | at most 1 and 3 over | open |

Refusals by row: flag 10, cut 2, no left operand 1, backreference 1. The limit for `three` moved from 7 to 5, as r270's READY-10 proposed; R-3 did not rule on it, so please confirm.

## Checks run

- `run_all.sh out/rev2 3`: rc 0, "families clean 8 of 8; plants red 12 of 13; named wrong 0", 2 min 11 s, before 20:00. Rev 1's six families give the same counts except nl (above).
- `cells.py calib`: 0 of 8 differ. `cells.py stacks`: rev 1's counts, plus the mandatory column. `cells.py programs`: 0 of 18 wrong. `cells.py check`: 20 + 13 + 6 parse.
- `make -s test-plan-lint`, `make -s test-spec-history`, `make -s test-doc-lint`, `make -s test-claudemd-size`: green.
- `summary_lint --drift`: `checkers_lookaround.md`, drifted by this lane, updated. `pred_mapping.md` drifts on from_main.md, not this lane's.
- NOT run: the census's size half; anything timed; any compile of an `&` (none can be).

## Open points

For the owner:
- `bare-complement`: should `~B` with nothing to its left stay refused? If it meant "any text that is not B, longest first", `~foo` on `foo` would find `fo`. Leaning: stay refused.
- `package-members`: only `&` and `~` in the first build; `&!` out, or-not waits for the question above, exclusive or stays a tool. And `~` covers its whole operand (`a&~bc` rejects `bc`).
- The census condition: accept the flag row as refused, or wait for M-23.

For the manager:
- Row 2 goes beyond R-2: it refuses every inline flag in force at the `&`, not `(?i)` only, because dropping a surrounding `(?s)` in silence would change the answer. It also refuses `(?i)ab&cd`.
- A `.rxt` definition is inserted as a call, so a named pattern that holds an `&` cannot be used by another pattern in the first build. This is the largest practical cost of G1's fix.
- `--features all,NAME` is refused today, so U7b must let `all` stand in a list, or a user of everything must spell every module. `--allow-code`'s own flag cannot be reused: it refuses the name in every features text.
- "Off" means a plain character for this module, where every other module refuses by name; the registry needs a value for that.
- PROPOSED plan row change: [REGEX-BOOL-OPS] is what U7b builds now; it should point at U7b instead of BOONIES.

Wrong or imprecise in the review: G15's 124,075-cell pattern has 82,635 MANDATORY cells, so it does not by itself show that a program near 135,000 builds (the refused size, 164,430, shows it is about right). G2's witness was not run whole, and still is not. G12 would lift "not built yet" in U7c; see above. The advice for G7 works only when scoped.

## STATE AT HANDOFF

OWED: none

Complete. Branch lane/u7rev2, committed, not pushed. Rulings file: last entry applied R-4. Next: the one-critic check of G1 to G3 and the census table, then the size half on a go.
