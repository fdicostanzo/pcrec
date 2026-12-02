# predfold1202f — no-go-back (`::`, PCRE's `(*SKIP)`) and sequence-mark (`..`) folded

## STATE AT HANDOFF

STATE: done. Branch lane/predfold1202f, cut from lane/pred-rev28 at 7b0d86152. Rulings file: R-1 applied (no
document equates `::` with atomic or `(?>A)B`; the 2026-11-17 equation in parked/ideas/atomic's details history is
marked "the manager's equation, corrected 2026-12-02"; the record entry R-1 names is not in this worktree's record,
so no check of mine sees a citation red from it). Premise verified at the cut: pred_doc_lint "failed 0";
predfold1202e_model "9 checks, 1 failed (SUCC1202E)" with the FAIL line exactly as the brief gives it.
OWED: none

## RULINGS FOLDED

- no-go-back (record "2026-12-02 OWNER RULING — no-go-back: yes (PCRE's (*SKIP) at the written point); spelling
  lean `::`, with `..` for the sequence"), his words verbatim: "no go back: yes. that would help. i like :: as the
  blocker because it allows something stronger if we need it, it also lends the idea of .. being the simply sequence
  operator even if its error prone. alternative is ::: and ...". The asked statement, as ruled: one operator meaning
  "once the pattern has matched up to here, if what follows rejects, do not retry inside this text; resume the
  search after it" = PCRE's `(*SKIP)` at the point written, allowed wherever a sequence can put a point (between a
  pattern and its conditions, or between sequence parts); `(*SKIP)` in rx text admitted with the same meaning;
  `(*COMMIT)`, `(*PRUNE)` stay parked; answer-changing, so only where written. New piece core/patterns/no-go-back
  (after core/patterns/atomic), status ruled 2026-12-02, with three printed lines, all run (NOGOBACK1202F):
  - his example: WHOLE `x` HOLDS / SEARCHED `a7x x` `x`@4 / FIND-ALL `a3x a7x x` [`3x`@1, `x`@8]
    (`/(?:(?<=a)(?<h>\d))?x/ :: (h ?: <5)`), equal to the record;
  - without it: WHOLE `x` HOLDS / SEARCHED `a7x x` `x`@2 / FIND-ALL `a3x a7x x` [`3x`@1, `x`@6, `x`@8]
    (`/(?:(?<=a)(?<h>\d))?x/ & (h ?: <5)`);
  - before alternatives (R4's witness): WHOLE `abc` FAILS, `ac` HOLDS / SEARCHED `xabc ac` `ac`@5 / FIND-ALL
    `abc ac abc` [`ac`@4] (`/a|ab/ :: "c"`).
  core/patterns/literals: the strict-subset bullet now refuses the backtracking verbs OTHER than a bare `(*SKIP)`,
  which is `::` in rx text. core/patterns/atomic: `::` is not atomic; the other verbs and a stronger verb parked.
  parked/ideas/atomic: the trigger line now says the no-go-back point is in the language, atomic stays parked.
  The piece marks "does not push a program onto the VM" as the manager's reading, untested.
- sequence-mark (record "2026-12-02 OWNER RULING — sequence-mark: `..` the sequence, `::` no-go-back, no spacing
  rule"), his words verbatim: "sequence-mark: lets use :: and .. and no spaces restriction. to me, the date..month is
  clear. also, we don't use whitespace in the grammar and i don't want to start now. we can adjust later if it proves
  problematic". core/patterns/sequence: the mark `..`, no spacing rule, three or more dots a compile error naming
  `..`, the dropped-dot slip (`date.month` for `date..month`) stated as a known risk with his "adjust later", a
  pointer to `::`. Syntax summary (Patterns bullet; exception 9: `.`/`..`, `:`/`::`, longest first, no spacing
  rule), precedence (level 4 `..` and `::`; a longest-first token bullet), placeholders (SEQUENCE and ATOMIC/
  NO-GO-BACK rows), errors index (`...`, three or more colons). library.md lib/sets/range: "no `..` range: `..` is
  the sequence operator".
- RESPELL: respell.py (committed) rewrote every operator `...` in code spans of the six files to `..` (commit
  44d442f31 is its output alone: core.md 245 spans, library.md 11, core_details.md 1, library_details.md 1), and four
  code elisions to `…` (library `sha256 = …`, parked `:= …` x3). Kept by override: his quoted program in
  core_details (`[a = digit? ] ... (…)`), the as-asked quote `[l = ...]` (core) and his example
  `occurences(...)` (library). By hand afterwards: the pieces naming the mark (listed above), library's
  occurrences bullet "joined by `..` or by `&`", parked's `import(…)` elision (was `import(..)`).
  Census (`...` at the cut -> now): core 398 -> 19, library 22 -> 4, parked 5 -> 2, core_details 244 -> 262,
  library_details 84 -> 84, parked_details 35 -> 36 (details grew by the history lines quoting the old bullet).
  Every remaining one is classified in census.out: in code, an elision, the mark named or rx text (`\Q...\E`), or one
  of 3 KEEP rows (his quoted program; the old sequence bullet quoted in its history, 2 spans); outside code, his
  words or a prose ellipsis. Zero unlisted operator uses. The details files' history and run records keep their
  elisions as written (the reasoning record, as predrespell1201 did).

## MANAGER READINGS TESTED

- R1 `...` a compile error naming `..` — SUPPORTED as a rule consistent with every printed program: no operator
  `...` left in a base file; stated in the sequence piece, errors index and summary (R1_1202F).
- R2 a run of three or more colons reserved, a compile error — SUPPORTED as consistent: no 3+ colon run in any
  base program text; stated in the piece and the errors index (R2_1202F). Not runnable beyond that.
- R3 `::` binds like `..` — SUPPORTED: exactly 3 printed programs hold `::` (the piece's), each read at level 4
  gives the PCRE run; 16 spans name the mark; no other program changes reading (R3_1202F).
- R4 no-go-back never changes a WHOLE answer — NOT SUPPORTED. Over a pool (9 P x 7 Q x 121 subjects, 7623 WHOLE
  answers through libpcre2 10.46) 81 differ; first witness `(?:a|ab)(*SKIP)c` on `abc` (holds without, fails with):
  the point gives up the alternatives before it within one start too. His example's WHOLE is unchanged. The piece
  says so ("It changes a WHOLE answer too", the "Before alternatives" line); the details reading is marked NOT
  SUPPORTED (R4_1202F).
- R5 the respell moves no answer — SUPPORTED: the respell commit changed 226 lines, each by the mark only; every
  base answer line now was an answer line at the cut (`...` -> `..`), except the three new ones (R5_1202F).
- "does not push a program onto the VM" — UNTESTED (no automaton build here). Note: R4's witness shows `(*SKIP)` cuts
  paths by their priority order within one start, as an atomic group does; worth a check before it is relied on.

## ANSWERS CHANGED

None. No earlier answer moved (R5_1202F); three answer lines added in core/patterns/no-go-back, all run.

## WHAT MOVED

- core.md: new piece core/patterns/no-go-back; core/patterns/sequence (mark bullet rewritten, risk and `::`
  bullets; ruled 2026-12-02), core/patterns/literals (verb bullet; date), core/patterns/atomic (bullet; date),
  core/operators/precedence (statement, level 4 row, token bullet; reading 2026-12-02), core/spellings/placeholders
  (statement lost its date, two rows), core/spellings/syntax-summary (Patterns bullet, exception 9, see:),
  core/diagnostics/errors (one row; reading 2026-12-02); 245 spans respelled.
- library.md: lib/sets/range bullet; occurrences bullet; 11 spans respelled, one elision. parked.md:
  parked/ideas/atomic trigger line; `import(…)`; three elisions.
- Details: core_details (new entry core/patterns/no-go-back; rulings/readings/history at sequence, atomic,
  literals, precedence, syntax-summary; history at placeholders, errors; slug sequence-mark on sequence, no-go-back
  on the new piece); parked_details (parked/ideas/atomic rulings + history; the R-1 correction mark);
  library_details (occurrences history; one span respelled).
- The record was NOT edited: the new tag core/patterns/no-go-back is not on the two RULING entries' `tags:` lines
  (the manager's file); CITES1202F checks the record's tags plus the new tag.
- Evidence directory; the history index line (docs/dev/history/claude_md/docs__dev__lanes.md).

## DRAFT READINGS ADDED

- Mine, marked in the documents: a run of three or more DOTS (not only `...`) is the error; tokens read longest
  first (`..` never two `.`, `::` never two `:`); `A :: B & C` is `(A :: B) & C`; `(*SKIP:NAME)` stays refused
  with the other verbs (only a bare `(*SKIP)` is `::`).

## OWNER QUESTIONS LEFT

- Not ruled, untouched (HELD1202F): bare-label-pattern, pcrec-first-level (ruled after my cut; not mine),
  namespace-construction, tuple-parts, zero-bound-alone, restriction-limit-spelling, the explicit-default spelling
  inside a computed value; `(*COMMIT)`/`(*PRUNE)` (parked).
- For the manager: R4 is NOT SUPPORTED — `::` changes WHOLE answers when an earlier path would have let the rest
  match. Whether he expected that ("do not retry inside this text" reads as yes) may be worth showing him with
  `/a|ab/ :: "c"` on `abc`.

## EVIDENCE AND COMMANDS

- docs/dev/lanes/predfold1202f_evidence/ (CLAUDE.md lists the files): respell.py, predfold1202f_model.py,
  predfold1202f_succ_decl.tsv, census.out, predfold1202f_model.out, predfold1202f_sabotage.out.
- `timeout 900 python3 -I -B docs/dev/lanes/predfold1202f_evidence/predfold1202f_model.py` (worktree root):
  last line `predfold1202f_model: 12 checks, 0 failed`, rc 0. Its predecessor re-run: `predfold1202e_model: 9
  checks, 3 failed (SUCC1202E, ANSWERS1202E, HELD1202E)`, all three declared by text with reasons.
- Sabotage: `PREDFOLD1202F_SABOTAGE=s1..s12`, each fires exactly its own check (predfold1202f_sabotage.out).
- `python3 -I scripts/pred_doc_lint.py`: failed 0. `make -s test-plan-lint`, `make -s test-doc-lint`: green.
