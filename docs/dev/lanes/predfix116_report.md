# predfix116 — review r116's FIX-NOW set applied, review filed

Lane predfix116 (opus), branch lane/predfix116 cut from lane/pred-rev28 at 232c65f01. Design documents and
evidence only: nothing under src/ cli/ lib/ memfn/ tests/ scripts/. No build go.

## STATE AT HANDOFF

- Rulings file docs/dev/lanes/predfix116_rulings.md: empty at every read (before each commit, before the long run,
  before this report). Last R-n applied: none.
- All FIX-NOW items applied; the review filed; evidence green (see EVIDENCE AND COMMANDS).
- `make -s test-plan-lint`, `make -s test-doc-lint`: both passed (plan lint `checks passed: 2, checks failed: 0`; doc lint `checks passed: 18, checks failed: 0`).
- Nothing owed.

## DISPOSITIONS APPLIED

Record: "2026-11-30 MANAGER — review r116 (predfold1132): the dispositions, ruled; no owner words".

- F-1: core_details in-filter's `rejected:` item marked `[SETTLED 2026-11-28 by resolve-then-insert ...]`, now
  the ruled shape, its old reason cited as the open question flag-inside-and-side; core/holes/resolve gains the
  OPEN (flag-inside-and-side) bullet with both answers run (`/(?i)${A & A}/` widened holds on `AB`; the side's
  flag winning refuses it).
- F-2: lib/modifiers/any-case statement: PCRE's caseless match on regex text; the re-casing "iff" only on a result
  of `&` or `~`; the any-case rejected line extended.
- F-3: core/labels/flow THE LAST PLACEMENT rewritten: the last setting on the path the match took; in a sequence
  the setting written last; across `|` the branch taken; an optional or branch not taken, the setting before it,
  else unset; across `&` the ambiguous reference; never set, the never-pass warning.
- F-4: the line-4 witness is now `/(?i)${/([a-z]+)\1/ & /[a-z]+/}/`; "regular" stated as "has an automaton".
- F-5: predfix116_model.py RESOLVE116 removes predfold1132's prefilter; plants s2 (a side writing `(?-i)`) and
  s3 (a lookahead side) each put it back on one effect and RULE116 catches each.
- F-6 doc parts: core/holes/resolve's line-4 bullet and core/holes/flags' first bullet say an explicit `-i` over a
  result of `&`/`~` is not ruled (minus-i-over-result); operand-context points at core/holes/resolve line 4
  without restating its condition; the no-flag case is OPEN (no-flag-nonregular-and).
- F-7: house marks on 16 details sites (REVERSED x3, WITHDRAWN x2, AMENDED x5, SETTLED x6 incl. F-1), each
  `[KIND <date> by <slug> (record "<title>")]`; MARKS116 checks each against an existing record title.
- F-8: core/patterns/flags' order bullet and core/holes/flags' statement restated (literals resolve under their
  own text and file; the explicit flag at the hole applies to the resolved pattern); the details reading of the
  same order AMENDED.
- F-9: core/filters/complement: "A complement under an `&` in a hole or an argument ...".
- F-10: the line is now "The body's own symbol name": `S(_=) & big(a)`, error "no caller label `a`"; `S(x=) &
  big(a)` the same error (both run).
- F-11: core/labels/rule/gates A LEVEL AND ITS NAMES: the symbol and the reference as SECOND names beside a
  crossing's own; his "It is the thing placed at the parameter, so there is only one crossing, and it has a name
  on each side." quoted.
- F-14: pointers to core/labels/flow in one-path, alone-as-middle, one-rule, caller-ambiguous, binding-prefix,
  call-prefix, argument-default, one-use-read, label-forward, export/arguments, label-in-argument, library
  argument-labels and capture.
- F-15: all 18 "(argument-level-names)" citations and the restating phrases now point at "core/labels/rule/gates,
  a level and its names".
- F-18 (a): core/holes/resolve's `xAb` example is `xab`. (b): gates' readings and slug. (c) NOTED, not applied.
- F-19: GRID-3 (d)'s two entries merged; the derivation marked as the manager's, THE SENTENCE's literal reading
  printed with its answers.
- F-21: binding-prefix prints `rev(A, A) & (A.d: <5)` as the manager's reading (body order), its three modes run.
- F-22: core/labels/paths/warning-count: the warning's reach into `list_of(A) & (A.h: <5)` filed beside its open
  spelling, not asked.
- F-23: "a binding resolved where it is WRITTEN" marked the manager's reading, OPEN (bound-and-environment).
- Open cells marked (base `OPEN (slug)` + details slug): flag-inside-and-side, case-split-by-spelling,
  listed-place-own-name, index-as-reference, widened-labels, no-flag-nonregular-and, bound-and-environment.
- F-13: PLAN (r117), not applied. Review filed: docs/dev/reviews/2026-11-30-r116-predfold1132.md + its directory
  (the five critic texts and verify.md); one INDEX.md line.

## MANAGER READINGS TESTED

1. "regular" = has an automaton, witness `/([a-z]+)\1/`: SUPPORTED. REGULAR116: `([a-z])\1` over `[a-z]` to
   length 4 has 26 members, all of length 2 (finite, so it has an automaton), and its widened `&` with
   `[a-z]{2}` differs from `(?i:aa|..|zz)` on 0 of 156 texts; `([a-z]+)\1` over `ab` to length 8 has 2, 4, 8, 16
   members at lengths 2, 4, 6, 8 and none odd (the copy language; non-regular hand-worked by pumping
   a^n b a^n b). RESOLVE116 refuses the new witness under `(?i)` and admits the old; the control refuses both.
2. A binding of an `&` resolves where it is WRITTEN: printed as a reading, OPEN (bound-and-environment); NOT
   SUPPORTED by his words as the only reading, both answers RUN (RULE116, OPEN116): C := `/[a-z]+/ & /b.*/` in a
   library that sets nothing, `/id-${C}/` under the program's `@options(i)`: the reading FAILS `id-BLAH`;
   resolved in the program's environment ("Whatever expression is in the hole is resolved in the current
   environment") it HOLDS. Both are printed in the open cell.
3. Labels inside a widened result keep the stretch's own text: UNTESTABLE as stated (it fixes a span's text, not
   which member's spans). OPEN116 run: `/(?i)${/(?<c>a*)(?<e>A*)/ & /.{3}/}/` on `aaa` has members `aaa`, `aaA`,
   `aAA`, `AAA`; `(c: "aa")` holds under `aaA` only. Undecided cells: every read of `c` or `e` on a text with
   more than one member re-casing, in all three modes (WHOLE, SEARCHED, FIND-ALL), until widened-labels is ruled.

## ANSWERS CHANGED

No printed three-mode answer moved (SWEEP116: 599 of 600 lines kept verbatim with the control's verdict; the
one new line is the rev reading). The printed lines that moved: the old line-4 witness (`([a-z])\1`) is gone,
its program legal under the reading; the new witness prints the compile error; "A declined symbol" is now "The
body's own symbol name" (still a compile error, new reason).

His earlier words whose status the documents now state differently (all FOLLOW resolve-then-insert,
settings-counted-where-set or reference-forms, except where marked reading):
- "flags-in-filter: both sides inherit." and "flags-in-filter: i cannot think of a different solution..."
  (core_details in-filter rulings): were unmarked rulings; now REVERSED by resolve-then-insert. Follows.
- "flags-warning: yes when it works..." (in-filter and core/diagnostics/warnings): now WITHDRAWN, with a
  `rejected:` item quoting resolve-then-insert line 3. Follows.
- "hole-flags: yes to all..." (in-filter gloss, "the sides inherit an explicit `i` only"): AMENDED: hole-flags
  stands; the explicit `i` applies to the resolved pattern. Follows.
- "param-reference: yes all four." (reference-call): AMENDED by reference-forms; GRID-3 (a)(b)(c) SETTLED by
  its lines 1-3. Follows. GRID-3 (d): the derivation is the manager's reading; THE SENTENCE literally gives the
  opposite (open).
- The manager's ANS-2d "uses counted in the referencing text" (binding-prefix): REVERSED by
  settings-counted-where-set; warning-count's two items SETTLED. Follows.
- "primitive-transforms: I understand why any_case..." (library any-case): SETTLED, any_case is its body. Follows.
- "It is the thing placed at the parameter, so there is only one crossing, and it has a name on each side."
  (gates): the symbol and the reference are second names, not default names (reading, F-11; `Rs(x=, A) & (x.h:
  <5)` refused, `W(x=, [a = A]) & (x.h: <5)` legal, both run).
- "Whatever expression is in the hole is resolved in the current environment (for I that's program options)"
  (core/holes/resolve): the binding's resolution place is open (bound-and-environment), the manager's reading
  kept and marked.

## WHAT MOVED

- docs/design/predicates/core.md, core_details.md, library.md, library_details.md (parked*.md unchanged).
  History lines in the details for every changed base piece, the old lines verbatim with printed-line keywords
  lower-cased.
- New: docs/dev/reviews/2026-11-30-r116-predfold1132.md and its directory; INDEX.md line;
  docs/dev/lanes/predfix116_evidence/; this report; its line in docs/dev/history/claude_md/docs__dev__lanes.md.
- pred_doc_lint: `pred_doc_lint: checks passed 11451, failed 0`.

## OWNER QUESTIONS LEFT

None ruled here. Held for r117 (as the manager ruled): flag-inside-and-side, case-split-by-spelling,
bound-and-environment, with minus-i-over-result (asked, open). Asked later, one per turn: no-flag-nonregular-and,
listed-place-own-name, index-as-reference, widened-labels. Filed, not asked: the warning's reach (F-22). GRID-3
(d) when its trigger fires.

## PLAN ITEMS LEFT

- F-13, the general form "resolve where written, then insert by position", routed to r117.
- F-18 (c) NOTED.

## EVIDENCE AND COMMANDS

- `PREDFIX116_SUCCDIR=<empty scratch dir> timeout 15000 python3 -I -B docs/dev/lanes/predfix116_evidence/predfix116_model.py`
  from the worktree root: `predfix116_model: 11 checks, 0 failed` (committed predfix116_model.out).
- SUCCESSOR116: predfold1132 `10 checks, 2 failed (ERRSWEEP1132, SUCCESSOR1132)`, both declared in predfix116_succ_decl.tsv with their FAIL-line keys: ERRSWEEP1132's `B(A)` line (his example in gates) kept verbatim and refused at both commits, its refusal message moved with the rewritten gates piece; SUCCESSOR1132's predfix115 keys (QUOTES115, SWEEP115) moved with this lane's text. Its own SUCCESSOR1132 read predfix115 `10 checks, 3 failed (SWEEP115, QUOTES115, SUCCESSOR115)`.
- `PREDFIX116_SABOTAGE=all PREDFIX116_SUCCDIR=<the same dir> ...`: `PASS PLANTS116: 13 plants, caught 13` / `predfix116_model: 12 checks, 0 failed` (run with `PREDFIX116_READDUMP=1`) (committed predfix116_sabotage.out).
- `python3 -I scripts/pred_doc_lint.py`: `pred_doc_lint: checks passed 11451, failed 0`.
- Hand-worked, not run: the non-regularity of `([a-z]+)\1`; F-11's "a macro call passed as an argument is that one
  crossing" (UNTESTED, no printed line distinguishes it).
