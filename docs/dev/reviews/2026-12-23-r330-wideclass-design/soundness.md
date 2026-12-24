# Findings: soundness

## Findings

### SOUNDNESS-2 CONFIRMED, severity ANSWER (under `-fno-startpos-guard`, not the default). Effort small. Section 1 goal 1, section 7; emit_dfa.c island reverse walk
The stepped reverse walk can step back over `search_from` and report a match that starts BEFORE the caller's start position.
- Input: `\p{L}?Ж`, text `éЖ` (4 bytes), `rx_search` from 1, `-e utf8 --features all -fno-startpos-guard`.
- Command: `WC_LINES=1,1,1,1,1 PROTO -p rx -e utf8 --features all -fno-startpos-guard -o rx.c --pattern '\p{L}?Ж'`, driver soundness/one.c.
- today (`unanchored`): (2,4). Prototype (`char-step`, default yields): **(0,4)**. Also `\p{L}*$` on `é` from 1 (yields off): today (2,2), prototype (0,2). A pool of 60 patterns, every byte offset as a start, ill-formed text: 8 of 30 stepped/empty artifacts differ from today; the four I read in full are all this shape.
- Cause, by reading the emitted `rx__find`: the reverse loop tests `if (pos <= search_from) break;` and then does `pos -= l`, a whole character, so from 2 it goes to 0 past a start of 1; the next round accepts at 0 before it tests the bound.
- Contract: match_api.md 9.2 p7 (the flag answers at the position the caller named) and 9.5 p1.
- **Already live today for forced patterns**: today's binary, `\b\w*\b --ucp -fno-startpos-guard`, text `éa`, from 1: (0,3). The feature spreads it from forced patterns to every stepped one. The design does not mention the flag, and neither answers.py nor the section 9 rows cover it.
- Not reachable with the default guard: such a start returns -7 (seen for `\p{L}+`).

### SOUNDNESS-3 CONFIRMED, severity doc/maintenance. Effort small. Section 7, section 9 (Stamps, spec list for U4)
The front runs and the stamps deny it. `\p{L}{2,30}@` (WC_NOYIELD=1) emits `handoff_position -= 120` and the restart landmark move, with `#define RX_REQ_HANDOFF "none"`, which match_api.md 6.3.7 p10 defines as "the scan begins at startpos". 6.3.1 p5a says a start-table stamp names a selection the artifact runs. The design's stamp paragraph speaks only of declined attempts, and its U4 spec list names only the `"char-step"` row and 9.5 p2a. The build must say what `_REQ_HANDOFF` (and `_DFA_PREFILTER`, also `"none"` beside a live skip) reads.

### SOUNDNESS-4 CONFIRMED by reading, severity design (missing check). Effort small. Section 9 sabotage table
No row breaks the landmark handoff: neither "the distance is too small" (entry or restart) nor "the restart returns 0 / moves on a pending match". The table's front rows are re-seed, fresh and start byte. The handoff is one of the two moves that can lose a match. In the design's own pool it is reached (compile-only re-run of answers.py's `pat()`, seed 2, 45 patterns, lines 20,20,60,250,0: 36 stepped, 7 with an entry handoff, 7 with the restart move), but only **2 of 36** have several seeds, so the re-seed after a handoff rests on few patterns there.

### SOUNDNESS-1 CONFIRMED, maintenance/evidence, severity: design (evidence gap), effort small. answers.py's pool cannot reach large parts of sections 5-7
By reading E/answers.py (lines D2, BIG, LIT, ZW, AL, pat): the generator has no `rx_next`/retry entry (its find-all is a hand loop over `rx_search`, advancing one character after an empty match), no `rx_next_n`, `rx_match_caps`, no `^`, `(?m:^)`, `\G`, `\Z`, `\K`, no positive lookbehind other than `(?<=x)`, no lookahead, no `(?i)`, no possessive repeat or atomic group, no wide lookbehind (`(?<=\p{L})`), no NUL, no ill-formed UTF-8, no `rx_search` from a start that is not a previous match's end.

## PROBED-AND-HELD
Generator: soundness/gen.py. Per pattern about 90 texts, 0 to 90 generator symbols (NUL, final newline, last character of 2 to 4 bytes, U+212A and U+017F). Per text: `rx_next` to exhaustion (so the retry entry), `rx_search` from every character boundary, `rx_match` at every boundary. WC_LINES=1,1,1,1,1.
| pool | against | stepped, equal | proved empty, equal | differ | front present / several seeds / a re-seed really ran / a skip really moved |
|---|---|---|---|---|---|
| ok, seed 11 (330 patterns, yields on) | libpcre2 | 139 | 29 | 0 | 128 / 70 / 59 / 92; 11 with the retry entry |
| hand, seed 21 (230, WC_NOYIELD=1 WC_REALL=1) | libpcre2 | 122 | 11 | 0 | 122 / 66 / 64 / 114; entry handoff moved in 108, restart landmark move in 92 |
| ill, seed 31 (110, ill-formed text, same levers) | today's binary | 44 | 9 | 0 | 42 / 23 / 22 / 36; restart landmark move in 15; 2 with the retry entry |
Two small shake-down runs: 31 stepped, 4 empty, 0 differ. The rest took today's form (mostly the lookaround product or a start anchor) or were refused. Shortest pattern in the output lists 10 characters, longest 74.
- Constructs that reached the stepped form and held: `\b \B (?<=..) (?<!..)` with ASCII, `\n` and non-ASCII bodies, `$ \z \Z (?m:$)` at the end and in the middle, `(?i)`, lazy and possessive repeats, a needed byte that is also in the class (`[\p{L}@]`), `\x00`.
- Probes where `(?m:^)\p{L}+` and `\p{L}+|\Gx` (scan `attempt`) and `a\K\p{L}+`, `(?>\p{L}+)a` (VM) do not take the form: those attacks do not apply.
- "A skipped byte begins no match in any context": holds by reading src/facts/startset.c. The set is that of the language with every zero-width node erased, so a superset in every context; not-looked-into nodes give all 256 bytes, nullable; `isl_start_set` refuses a nullable set.
- The handoff rounds forward to a character start at the entry and at the restart (read in the emitted text), so it never leaves the walk inside a character of well-formed text.
- Section 9 levers: with no lever the five witnesses are equal; `matchhere`, `reseed`, `fresh`, `startset`, `emptywalk` each fail on the stated witness PATTERN (5 of 5), on a text of my generator, not always the text the table names.
- NOT probed: `--ucp`, `-fstartpos-guard=align`, `-futf-check`, the index arm, `rx_next_n`, `rx_match_caps`. Front statements not reached by a dynamic count: `if (st < 0) break;` after the re-seed was not counted, so I do not claim it ran.
- Cost: about 1,500 compiler and gcc runs together (tally by hand).

## End
CRITIC COMPLETE
