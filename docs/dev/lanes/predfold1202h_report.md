# predfold1202h — the late 2026-12-02 rulings folded: rx-skip-scope, bare labels, own-name recursion, namespaces

## STATE AT HANDOFF

STATE: done. Branch lane/predfold1202h, cut from lane/pred-rev28 at c66447a16; no merges. Rulings file: empty at
launch and at every re-read (before each commit and before this report); last R-n applied: none.
Premise verified at the cut: pred_doc_lint "checks passed 13032, failed 0"; predfix150_model "16 checks, 0 failed"
(15.7 s). Record range PINNED: from "2026-12-02 OWNER RULING — rx-skip-scope: (a) …" through END = "2026-12-02 OWNER
RULING — namespace-construction: (a) now …" (six entries), never the record's tail.
OWED: none.

## RULINGS FOLDED

- rx-skip-scope (a) (record "2026-12-02 OWNER RULING — rx-skip-scope: (a) (a `(*SKIP)` in rx text is PCRE's inside
  its literal, confined at the literal's edge, with a warning)"), his words verbatim: "rx-skip-scope: (a) Does this
  mean that :: is not backed by pattern but is something new?". Asked: (a) PCRE's inside the literal, confined at its
  edge, plus a warning when such a literal is placed inside a larger program ("the skip in this literal stops at its
  edge"). Folded:
  - core/patterns/no-go-back: the rx-text bullet is now "Ruled (rx-skip-scope)"; the open mark and the manager's
    reading label are gone; its example moved to the literals piece.
  - core/patterns/literals: the `(*SKIP)` sentence states the ruled scope and the warning; the entry's three-row L
    table printed as the lines "Rx text, the literal alone" and "Rx text, an operand" (the unconfined row, option
    (b), as that line's control). Edge: the record ran L with `(*FAIL)`; the literals piece refuses backtracking
    verbs other than a bare `(*SKIP)` inside a larger program, and the record says "(c)'s narrower `(*FAIL)` note
    stays as the documents have it", so the printed L spells the fail `(?!)` (PCRE's `(*FAIL)`), and the piece says
    so; both spellings re-run, equal answers.
  - core/diagnostics/warnings: a NEW row `pcrec.skip.literal` (placeholder name, the manager's call at build):
    "the skip in this literal stops at its edge", ground rx-skip-scope.
  - parked/ideas/skip-fail: "rx-skip-scope open" -> "ruled, rx-skip-scope".
- bare-label-pattern (record "2026-12-02 OWNER RULING — bare-label-pattern: adopt (bare `x` is x's pattern; `$x` the
  exact text)"), his words: "bare-label-pattern: $x would match the exact value"; and bare-label-clash (record
  "2026-12-02 OWNER RULING — bare-label-clash: agree (compile error)"), his words: "bare-label-clash: agree with
  compiler error. This means bare labels are effectively subroutine calls". Asked statements: a bare label in pattern
  position means `pattern(label)`; a bare name that is both a label of the definition and a binding in scope is a
  compile error naming `pattern(x)` or a rename. Folded:
  - lib/builtin/pattern: statement ("a bare label in pattern position means it"); the two ruled bullets; the lines
    "A bare label" (`[x = /\d+/] .. "," .. x` is `(?<x>\d+),(?:\d+)`: WHOLE `12,345` HOLDS, `12,12` HOLDS / SEARCHED
    `a 12,345 7,7` `12,345`@2 / FIND-ALL `1,2 3,3 45,6` [`1,2`@0, `3,3`@4, `45,6`@8]) and "The same text" (`.. $x`:
    WHOLE `12,345` FAILS, `12,12` HOLDS / SEARCHED `7,7`@9 / FIND-ALL [`3,3`@4]), both re-run with python3 -I re.
  - Where the bare-name rules meet it: core/labels/paths/label-reference (a bullet), core/conditions/form (the
    bare-name bullet), core/values/reads (a bullet), core/labels/backreferences (a bullet).
  - Every place that made a label-only bare name in pattern position something else: core/spellings/syntax-summary
    exception 2 ("a BINDING elsewhere", which made such a name a free name) now has the pattern-position exception;
    core/operators/statements' name-resolution bullet (a binding hiding a label drew only a warning) now says that in
    pattern position a bare label with no binding is `pattern(x)` and with one the compile error. No other base
    sentence made it an error (searched: "pattern position", "bare name", "free name", "undeclared name").
  - The clash: lib/builtin/pattern, core/modules/default-set (a binding the `{*}` line brings included), and the
    errors index (appended to the `pattern($x)` row; the index piece is at the 40-line cap, so no new row).
- Own-name recursion (record "2026-12-02 OWNER RULING — a label's own name inside its definition is recursive (under
  construction)"), his words verbatim: "Labels: [x = ...x...]:  is the x label set first so it's visible inside the
  setting making the inner x recursive or no meaning it refers outside and the x label is set after? I say recursive,
  which can remain "under construction"." Folded: lib/builtin/pattern (a bullet "Ruled, UNDER CONSTRUCTION": the
  inner bare `x` is x itself, recursively; the diagnostic "recursion: under construction", never "illegal"; the clash
  rule unchanged), the line "Own name, the meaning to come (under construction)" (`[x = "a" .. x? .. "b"]` is
  `(?<x>a(?&x)?b)`: WHOLE `aabb` HOLDS, `aab` FAILS / SEARCHED `xaaabbb` `aaabbb`@1 / FIND-ALL `ab aabb aab` [`ab`@0,
  `aabb`@3, `ab`@9], libpcre2), core/labels/flow (a bullet), the errors index's UNDER CONSTRUCTION bullet.
- namespace-construction (record "2026-12-02 OWNER RULING — namespace-construction: (a) now (a file per namespace,
  re-exported); (b) probably later"), his words: "namespace-construction: agree with lean but probably (b) later".
  Folded: lib/builtin/export (a ruled bullet: a sub-namespace is a file of its own, imported and re-exported,
  `rx := sys.import("rx"); sys.export("rx")`; an exported binding whose value is a module stays a module and paths
  read through it, `lib.rx.digit`, the manager's reading now the ruled mechanism), lib/builtin/import and
  core/modules/map (a bullet each); a NEW parked piece parked/ideas/namespace-in-file (+ its details entry): (b) the
  inline namespace literal, (c) export into a namespace, the trigger "the first library that wants a sub-namespace in
  one file", his lean "probably (b) later", sourced at the record entry. No match answer moves (as asked).
- Review r150 RULING-9 (docs/dev/reviews/2026-12-02-r150-predfold1202f.md, DOC): core/conditions/form/optional-general's
  domain-context sentence now opens "the label's domain is taken over a match …".
- Every touched piece's details entry carries the rulings item (his words verbatim, the record title), a history line
  with the text it had before, and the evidence pointer; slugs rx-skip-scope (no-go-back), bare-label-pattern and
  bare-label-clash (pattern), namespace-construction (export). Status dates moved to 2026-12-02 where a ruling changed
  a piece (pattern, export, import, map, reads, backreferences, flow, warnings).

## MANAGER READINGS TESTED

From "2026-12-02 MANAGER — "bare labels are effectively subroutine calls": yes, with three edges (readings)", marked
in the documents as the manager's reading:
- (1) a group that refers outside itself is the "not self-contained" error for `pattern(x)`: ALREADY STATED in
  lib/builtin/pattern (checked present, READINGS1202H).
- (3) labels inside a placed copy: as PCRE, the placed copy sets no labels; label the placement to read anything.
  SUPPORTED as run: libpcre2 `(?<x>(?<d>\d)+),(?&x)` WHOLE `12,345` rc 3, d = `2` (the group's, not the call's `5`),
  under no-auto-possess+no-start-optimize and default options. Stated in lib/builtin/pattern with the line "Labels
  inside a placed copy" (`/(?<x>(?<d>\d)+),/ .. x`: WHOLE `12,345` HOLDS (d = `2`) / SEARCHED `x12,345` `12,345`@1
  (d = `2`) / FIND-ALL `12,345 7,8` [`12,345`@0, `7,8`@7]) (CAPCOPY1202H).
- (2) recursion a compile error for now: SUPERSEDED by the own-name ruling; NOT folded (READINGS1202H checks no base
  text makes it a compile error).
- The rest of the entry (a bare label places the pattern, not the text; carries the flags where the group is written;
  a `::` inside stays inside) is stated as the manager's reading in the subroutine-call bullet.

## ANSWERS CHANGED

None of an existing line. New answer lines (all re-run): core/patterns/literals "Rx text, the literal alone", "Rx
text, an operand" (with the unconfined control); lib/builtin/pattern "A bare label", "The same text", "Labels inside
a placed copy", "Own name, the meaning to come (under construction)". Meaning newly defined: a label-only bare name in
pattern position, which exception 2 made a binding (so a free name), is now `pattern(x)`.

## WHAT MOVED

- Base: core.md (literals, no-go-back, flow, label-reference, backreferences, conditions/form, optional-general,
  values/reads, statements, modules/map, default-set, errors, warnings, syntax-summary), library.md (import, export,
  pattern), parked.md (skip-fail, the new namespace-in-file). Details: the matching entries + the new parked entry.
- Predecessor chain: predfix150_model now "16 checks, 3 failed (SUCC150, RXSKIP150, HELD150)", each declared by its
  text in predfold1202h_succ_decl.tsv: RXSKIP150 parsed the open reading (now ruled); HELD150 held the two slugs now
  ruled; SUCC150 reports the deeper chain (predfold1202g's R1_1202G new answer lines, HELD1202G the slugs;
  predfold1202e's RULED1202E reads the domain-context clause RULING-9 reworded). Declared, not repaired.
- No piece over the 40-line cap; lint soft-cap warnings for the three base files as before.

## DRAFT READINGS ADDED

- The printed L spells the fail `(?!)`, since a larger program refuses `(*FAIL)` (this lane's reading of "(c)'s
  narrower `(*FAIL)` note stays as the documents have it"; both run, equal).
- Errors index, statements and syntax-summary: "binding in scope" covers a binding the `{*}` line brings (default-set
  bullet; the record tagged default-set, the wording is the lane's).
- NAME-GRID (printed by NAMEGRID1202H): binding only x left of `:` read as the compile error of label-reference ("a
  bare name is a label the definition itself writes"), this lane's application; both x left of `:` the label with
  `pcrec.label.hidden`; both x value side the binding with `pcrec.label.hidden` (the run shows the label reading
  would differ: `39x` FAILS).

## OWNER QUESTIONS LEFT

Not ruled, not applied (unchanged in the base files, HELD1202H): tuple-parts; zero-bound-alone;
restriction-limit-spelling; the explicit-default spelling inside a computed value; `(*COMMIT)`/`(*PRUNE)`/`(*THEN)`
(parked). New, from the NAME-GRID (printed UNDECIDED, no sentence decides them):
- a label-only bare name on the value side of a condition (`/(?<h>\d)(?<s>\d)/ & (h: s)`, s no binding): the
  free-name error, or `pattern(s)` as in pattern position?
- the own name inside its label, left of `:` (`[x = /\d/ & (x: <5)]`) and on the value side (`[x = /\d/ & (h: x)]`).

## EVIDENCE AND COMMANDS

Run from the worktree root /home/pcrec/projects/pcrec/worktrees/predfold1202h:
- `timeout 900 python3 -I -B docs/dev/lanes/predfold1202h_evidence/predfold1202h_model.py` -> last line
  `predfold1202h_model: 12 checks, 0 failed` (exit 0); committed as predfold1202h_model.out.
- Sabotage: `PREDFOLD1202H_SABOTAGE=sN` for s1..s12, each fails exactly its own check, rc 1
  (predfold1202h_sabotage.out).
- `timeout 300 python3 -I scripts/pred_doc_lint.py` -> "checks passed 13117, failed 0".
- `make -s test-plan-lint`, `make -s test-doc-lint`: green (see the handback); `scripts/lanecheck`: DONE rc=0.
- Edits: docs/dev/lanes/predfold1202h_evidence/fold.py then details_fold.py (each run once at the cut).
- Witness runs: libpcre2 10.46 via ctypes (docs/dev/lanes/rxmodel_evidence/pcre2h.py), PCRE2_NO_AUTO_POSSESS and
  PCRE2_NO_START_OPTIMIZE plus default options; python3 -I re for the bare-label lines.
