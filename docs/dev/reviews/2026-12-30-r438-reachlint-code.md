# r438 reachlint-code, one critic (branch lane/reachlint f2daf8dfe)
Method: copy of reach_shape.py in scratch; 42 probes, bash vs printed() (probe.py); 39 mutants against the 10 lint-level
selftest cases + 1,110 real rows (mut.py). Runner not run (selftest's two runner calls judged by reading).
Today no real row is refused, and none has the F1-F3 shapes (0 `>&1` on echo, 0 backslash-newline): all are about future rows.

## F1 HOLDS: a backslash-newline before echo makes that echo unread (a probe that cannot fail passes). FIX-NOW
refusal('false && echo X || \\\n  echo NO-X','X') -> None; bash prints NO-X. Same for `else \<nl> echo NO-X`.
tokens() makes "\n" a word, so `start` goes False. Fix: s = s.replace("\\\n","") first (outside single quotes), + a case.

## F2 HOLDS: an apostrophe in a comment inside $(..) silently reads NOTHING from there on. FIX-NOW
refusal("n=$(true # it's\n); false && echo X || echo NO-X",'X') -> None; list(printed(..)) == [].
closing() has no comment skip, so the quote eats the rest of the script. Fix: skip `#`-after-blank in closing();
or refuse an unterminated quote/`$(` outright, so that "reader lost" is never "accepted".

## F3 HOLDS: other cannot-fail shapes that pass. NOTED, except `>&1` FIX-NOW (one token: allow "1" beside "2")
- `echo NO-X >&1`, `>/dev/stdout` -> hidden though printed.
- `printf "NO-%s\n" X`, `printf "%s%s\n" NO- X`, `echo -n NO-; echo X` (split miss line).
- `command|builtin|/bin/ echo NO-X`; here-doc/here-string miss text; `m=NO-X; ... echo $m`.
- `then echo X; else echo X; fi` (exempt by the rule's own wording).

## F4 HOLDS: honest probes refused (fail-safe; 0 real rows). DOC
- module docstring says text inside `$(..)` is not read; it IS read as literal source:
  refusal('echo "n=$(echo X | wc -l)"','X') refuses. Same for a variable NAME: refusal('echo "$OUT"','OUT').
- `( echo "a X" ) >f`, `{ ..; } >f`, `<(echo "a X")`, here-doc body `echo "a X b"` written to a file,
  `echo -ne X` (read as "-ne X"). Positive line "X yes" against expect X (the message says what to do).

## F5 HOLDS: much of the reader and the loader has no check. FIX-NOW (a few cases)
Mutants that survive selftest AND all 1,110 rows (nothing notices):
- LEADERS minus any of then/elif/do/if/while/until/!/{ (only `else` is pinned); no `VAR=v echo` prefix.
- comment skip; backticks; `$(` in double quotes; dquote and backslash escapes; closing()'s quote/escape skips.
- `>&N` not-2 hidden; redirect target not skipped; fd prefix; `2>` digit handling; echo -n/-e strip; `\n` split;
  redirect operator restarting a command.
- loader glob narrowed to S[0-9]*.sh (11 files unread); `lost` dropped from rc; empty-dir guard.
Cheapest: add refused cases `then`, `do`, `{`, `\n` inside one printf, `2>/dev/null` and `echo -e`, plus F1/F2.

## F6 HOLDS: the floor of 700 is too low to see lost rows. FIX-NOW
probed == 1110 == `grep -lE '^\s*SAB_REACH=' S*.sh | wc -l`. A row whose source fails part-way dumps an empty
reach, counts as a row, and is silently unprobed; up to 410 such rows pass. `lost` only sees an `exit` inside a row.
Fix: compare probed with that grep count (exact, self-maintaining) instead of a constant floor.
[REACHSHAPE] itself: removing the floor, rc or selftest branch is unnoticed (ordinary for a check's own code).
Runner call by reading: swapped args, dropped `exit 2` or inverted test each turn a selftest runner case red.

## F7 HOLDS: dead code. NOTED
`word = None if word != "2" else None` is always None, so the following `if word is not None` never fires there
(intent is just `word = None`).

## Shorter?
A stdlib `shlex(punctuation_chars=True)` reader (~15 lines vs ~110 for closing/quoted/tokens/printed), after joining
continuations and turning newlines into `;` (short.py): 0 of 1,110 refused, 9 of 10 selftest cases; the miss is the
`$(echo ..)` near miss (false refusal). It has no comment handling as written (commenters="" keeps an apostrophe
in a comment a parse error, which should then be a refusal). Not equivalent for free; NOTED, patch F1/F2 instead.

## Probed and held
No loop or crash on any of 42 probes (5 s alarm). Held: quoting, `$'..'`, `2>&1`, `>&2`, `>>`, `|&`, `||`/`&&`,
`case` (also inside `$(..)`), functions, `{ }`, trailing comment with apostrophe at top level. Loader of all 1,110
rows matches the grep count. A python failure reads as FATAL in the runner and as red in [REACHSHAPE].

CRITIC COMPLETE

## Dispositions (main, 2026-12-30 19:37)

The reader is REPLACED, not patched: 208 lines that parsed shell become 89 with one pattern that errs towards refusing; the thorough check is the later one that runs each probe with two fake compilers.
- F1, F2, F3 (`>&1`), F5: FIXED by that, each with a selftest case. F3's texts put together at run time: NOTED, for the later check.
- F4: DOC, now the rule's stated side: it errs towards refusing. 0 of 1,110 rows are refused.
- F6: FIXED: the rows loaded are compared with the files that name a probe; a row lost half way is red, with a case.
- F7: gone with the reader.
