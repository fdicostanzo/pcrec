# Lane predfold1131 — the kinds of macro argument folded into the predicate documents

Plan row [COND-FAMILY], DESIGN ONLY. Branch lane/predfold1131, cut from lane/pred-rev28 at 10cc6fde1. The only source
of rulings is docs/design/plan_row_bodies/COND-FAMILY.md, from "2026-11-28 OWNER, DISCUSSION and a PROPOSAL on
reference-call-mark" to the end (seven entries: three rulings, three discussions, one proposal). The record is not
edited by the lane.

## STATE AT HANDOFF

OWED: none

- Rulings file: empty at every re-read (before each commit, before the long runs, before this report); no R-n
  applied. The last record entry applied is "2026-11-28 OWNER RULING — symbol-two-names".
- Done in order: premise test, census (committed 3df98b2e7 before any document edit), fold, report.
- Premise: at 10cc6fde1 `pred_doc_lint` failed 0 (10994 checks); predfold1130's model re-ran in full to
  `predfold1130_model: 9 checks, 0 failed` (PREDFOLD1130_SUCCDIR an empty scratch dir).
- At the tip: `pred_doc_lint` failed 0; `make -s test-plan-lint` and `make -s test-doc-lint` green; the model's verdict
  in EVIDENCE AND COMMANDS.
- `scripts/pred_doc_lint.py` does not know the `a:` spelling (grep: no label-mark or `((=` rule); no line for main.

## RULINGS FOLDED

- argument-kinds ("agree all 8"), lines 1, 2, 4, 5, 6, 7, 8 as asked, each quoted in its piece:
  - Lines 1 and 2 (direction; the symbol `a=` / `x=` replacing `a:`; label-needs-mark carries over):
    core/operators/bindings/label-variables, now `ruled 2026-11-28`, renamed "A symbol: the caller gets a label set in
    the callee"; label-needs-mark gains a bullet quoting line 2's last sentence, its statement and messages respelled.
    Every `a:` in a current statement or printed program respelled (WHAT MOVED); the rx-text `(?<:${l}>...)` kept.
  - Line 3 ("A body does not read the symbol it sets"): recorded in label-variables' details as RULED then WITHDRAWN
    the same day by symbol-two-names, with a `rejected:` item; stated nowhere as a rule.
  - Line 4 (declining): core/operators/bindings/label-omitted, renamed "Declining a symbol: the underscore", spelled
    `_=` and marked as the manager's spelling of his `B(_)`; his DISCUSSION words ("It could be useful for a macro
    that can set a label but if the user doesn't want it then they can skip.") quoted.
  - Lines 5, 6, 8 (the label reference `=date`, the list `=(=year)`, `$`/`@` as uses): core/operators/bindings/reference,
    renamed "A label reference, declared"; core/values/reads and lib/counting/some a bullet each; param-reference's
    `((=year))` respelled in every printed head (`before2100`, `jan`, `day_named`, `weekday_of`'s placeholder head,
    the renamed list `=(y1 = year)`; the his-words quote keeps `((=year))`).
  - Line 7 (sent plain): core/operators/bindings/reference-call, statement and a bullet, his reason from the proposal
    ("the distinction is in the type"), three new error lines for `=date`.
  - Line 8's parked array argument: a new parked piece parked/ideas/array-argument with the trigger as told ("a user
    macro that needs to receive an array it cannot get through a reference").
- symbol-two-names ("yes I like that solution. Drop chain until we find a use case"): label-variables (one label, two
  names; two symbols sent one name stay separate inside, the caller reads the last), label-omitted (the body reads
  its symbol declined or not). It closes the bullet "Not defined: whether a body may read its label parameter with
  `$`" (removed; read by the body's own name; `$a`/`@a` a reading under line 8, untested).
- chain-setting: ruled then dropped. A new parked piece parked/ideas/chain-setting with his trigger ("Drop chain until
  we find a use case") and the ruled meaning (one level, two names; his `z.x` statement); stacked-chain gains only a
  `see:`; details items in stacked-chain, one-path and gates say no rule there moves. No printed program uses it.
- Closed: reference-call-mark (reference's "Not decided ... whether the CALL also carries a mark", macro-types' "and
  whether the call carries a mark", parked/ideas/label-interface's unlock line), all now "the call carries no mark".
- TAGS1131: every piece in the seven entries' `tags:` lines (32) has a rulings item citing the entry.

## MANAGER READINGS TESTED

All RUN (READINGS1131, RULE1131); marked as readings where printed:
- rx-text `(?<:${a}>...)` sets the body's `a` inside and the caller's name outside: SUPPORTED (`Q(x=) & (x: 3)`, WHOLE
  `3` HOLDS, `4` FAILS, `7` FAILS); printed "The group-name form".
- "Placed twice" lines keep their answers: SUPPORTED (SWEEP1131 moved 0).
- Across `&`, two calls sending one name stay ambiguous for the caller's read: SUPPORTED (`S(x=) & S(x=) & (x: 3)`
  refused, "both sides of `&` surface it").
- A path through the call uses the body's name (`S.a`): UNTESTABLE here (the walker does not read a symbol's call;
  the fallback refuses `S(x=) & (S.a: 3)`); printed as an untested reading, no line.
- A reference parameter's path reads follow argument-level-names: SUPPORTED (`date.year`, `date.month` over `[d = ...]`).
- `@n` reads every setting visible where the call is written: SUPPORTED (the record's anysmall run reproduced).
- A reference to a label set twice reads the last: SUPPORTED (`[d = isodate] SEQ " " SEQ [d = isodate] & R(d)`).
- Omission of a symbol argument: NOT printed as legal (`S()` refused); a DECLARED head default (`A2(l = _=)`, ruled
  label-default) stays legal: the two are told apart by the head.
- A mark at one end without the other: RUN both ways (refused), printed as a marked reading.
- `_=` for his `B(_)`: marked as the manager's spelling.
- sent-over-body-label re-derived under symbol-two-names: `x` is the outside name of the body's `l`, the level over
  the gate `p`, so `x.p.h` legal (WHOLE `3xx` HOLDS) and `x.h` an error, both as printed. The other reading
  (`B([x = A]) & (x.h: <5)`, WHOLE `3xx` HOLDS) RUN beside it. Printed as derived; the piece stays open on its own
  question (OWNER QUESTIONS LEFT).

## ANSWERS CHANGED

- Printed lines respelled: 46 (core.md 42, library.md 4; details 0 outside history), of which 42 carry a respelled
  program or head and 4 only a respelled message (`l:` to `l=`, `A((=year))` to `A(=(=year))`). No answer of a
  respelled line moved (SWEEP1131: moved 0, gone 0).
- Census: 55 printed programs respelled (50 base, 5 details history fields, left verbatim).
- Legality moved: 1. core.md label-omitted, "A body placing then reading its label, passed `_`": old `C(_:)`, C(l:) :=
  `/(?<:${l}>\d)/ & (l: <5)`, a compile error; new "Declined, the body's read", `C(_=)`: WHOLE `3` HOLDS, `7` FAILS /
  SEARCHED `7 3` `3`@2 / FIND-ALL `3 7 4` [`3`@0, `4`@4] (symbol-two-names).
- New three-mode lines (10), RUN: "Read by its body and by the caller", "The group-name form", "Two symbols sent one
  name" (`3,5` HOLDS, `7,5` FAILS), "Declined, the body's read" (two), the `=date` lines over an explicit label and
  over `isodate` (the record's run: SEARCHED `1999-01-02`@11, FIND-ALL @0 and @22), "Read as itself", "The group
  question" (the record's run), "A list, the record's". New compile-error lines (8): the mark at one end (two), the
  caller's read after `_=`, the body placing its reference, and `=date`'s three call errors.

## WHAT MOVED

Census at 10cc6fde1 (predfold1131_census.out): 586 printed programs (492 in base files); 55 respelled (50 base); the
evidence reader could not parse 162 of them (136 in base files); 259 three-mode or compile-error lines with no program
read. Legality moves (predfold1130 on the old text against this model on the respelled): 1, base, error to legal
(`C(_=)`), declared (CENSUS1131).
How quotes were told from current text: a bullet giving his words keeps every double-quoted span verbatim (his
`l = ts:)`, `A(l:,A)`, `((=year))` inside line 6, `before2100((=year))` in param-reference's lines), and a backticked
span introduced by "his" is his text; in details files `rulings:`, `rejected:` and `history:` items are quotes or
records and keep the old spelling, as do `readings:` items that cite an older lane's run by its program. Everything
else (statements, bullets in the manager's words, printed programs and their messages, the precedence and
placeholders rows) is respelled. SPELL1131 checks it: no current printed program keeps `x:)`, `x:,` or `((=` (0 now;
68 by the same search at the start commit, its control).
Successor: predfold1130 at the tip has three reds, each declared (SWEEP1130, ERRSWEEP1130, SUCCESSOR1130): its engine
reads only the old spelling. Its SUCCESSOR1130 red lists the 25 older models' keys moved by the same respelling; three
are new reds there, each a consequence of the rulings: predfix88 NOLABEL (the sentence "In the body an unspecified
label is the part with NO label" left label-omitted: symbol-two-names gives the declined label the body's name
inside), predfix88 EXPAND (`W(_:, A)` respelled), predfix113 QUOTES113 (reference-call's statement no longer says
"each listed label", since `=date` lists none).

## DRAFT READINGS ADDED

- His two-label body (`[l = [_x = P]] & (_x: 5)`) stays legal and is no longer needed to read a declined label.
- `$a` and `@a` on a symbol are uses like any read (line 8 with symbol-two-names; untested, no printed line).
- `=date`'s paths follow argument-level-names (the name the body's for the caller's level).
- A declared head default is label-default's ruled case; omission with no default is what waits.
- The precedence row: the symbol mark `x=` postfix on one name (`l = x=` is `l = (x=)`), the reference mark prefix.
- The spellings note: a head's `=date` and a call's shorthand `f(=x)` (core/modules/call-shorthand, `f(x = x)`) are
  different positions; for the spellings review.

## OWNER QUESTIONS LEFT

- sent-over-body-label (still open, narrowed): with symbol-two-names the caller's `x` is the body's `l`; the question
  left is only whether `l` over `[p = v]` is an upper label over the gate `p` (`x.p.h` legal, `x.h` an error, printed)
  or the place's one level (`x.h` legal). Both RUN (READINGS1131).
- Omitting a symbol argument with no declared default: waits for the rule on omitted arguments (told, not ruled).
- `$a` on a symbol in its own body (read as a label by line 8 with symbol-two-names?): a reading, not asked.
No conflict between a ruling's asked statement and a printed ruled example was found that the brief does not
resolve (label-default's `A2()` is a declared default, not an omission).

## EVIDENCE AND COMMANDS

- Model: docs/dev/lanes/predfold1131_evidence/predfold1131_model.py (CLAUDE.md beside it); outputs
  predfold1131_model.out, predfold1131_sabotage.out, predfold1131_census.out, predfold1131_succ_decl.tsv.
- `timeout 14000 env PREDFOLD1131_SUCCDIR=DIR python3 -I -B docs/dev/lanes/predfold1131_evidence/predfold1131_model.py`
  (a fresh empty DIR, at the delivered tip): `predfold1131_model: 9 checks, 0 failed` (at 710089859; the later commits touch only lane files)
- `PREDFOLD1131_SABOTAGE=all PREDFOLD1131_SUCCDIR=DIR PREDFOLD1131_LIGHT=1 python3 -I -B ...`: 14 plants, caught 14; `predfold1131_model: 9 checks, 0 failed`
- `PREDFOLD1131_CENSUS=1 python3 -I -B ...`: the census, committed before the fold.
- `python3 -I scripts/pred_doc_lint.py`: `pred_doc_lint: checks passed 11141, failed 0`
- `make -s test-plan-lint`: 2 passed, 0 failed; `make -s test-doc-lint`: 18 passed, 0 failed.
