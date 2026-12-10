# CRITIC RULING: r115 predfold1131

## Findings

### RULING-1 CONFIRMED, design: lib/json/members still says `row` refuses the decline, which symbol-two-names withdrew
- Where: after/library.md:964-966 (lib/json/members; context line, unchanged by both folds): "The sketch's `row` reads
  its label (`& (l: f)`), so it refuses `_` (a body that reads its label parameter,
  core/operators/bindings/label-omitted): the caller names one; an open point of the library's design."
- Against: record "2026-11-28 OWNER RULING — symbol-two-names", the model he said yes to: "Inside the body the label is
  always `a`. The body reads it freely, declined or not." The fold applied it in core: label-omitted's statement ("which
  still reads it by its own name"), the printed line "Declined, the body's read" (legal), and core_details label-omitted
  `rejected:` "(c) a body that reads its label parameter, called with `_`, is a compile error at the call — by owner
  ruling — symbol-two-names". The library sentence still states (c) as the rule, cites label-omitted for it (which now
  says the opposite), spells the decline `_` not `_=`, and keeps "an open point of the library's design" that the
  ruling closed. The same sketch two lines up was respelled (`row(l=, ...)`, "`_=` its labels"), so the bullet was in
  the fold's sight.
- Expected: `row` takes `_=` like any symbol; its body reads `l` by its own name; drop the open point (or say what is
  still open).
- Effort: one sentence. Blast radius: 1 site (grep `refuses \`_\`` over after/: 1 hit).

### RULING-2 CONFIRMED, design: leaving a symbol out is called "not defined", but his 2026-11-23 ruling defines it (never omitted)
- Where: after/core.md:2729 (label-variables: "Not defined: leaving a symbol argument out where the head declares no
  default (it waits for the rule on omitted arguments ...)"), after/core.md:2785 (label-omitted: "Leaving the argument
  out where the head declares no default is not defined"), after/core_details.md:3340 (readings: "omission of a symbol
  argument with no declared default — UNTESTED: not defined").
- Against: the SAME piece's statement, after/core.md:2765, "a parameter with no default is never omitted, labels or
  not", which is his 2026-11-23 ruling (label-parameter-omitted: "a macro defined for 3 args needs three args ... not
  omitted under current macro call rules regardless of labels"; core_details label-omitted `rejected:` "omitting a label
  argument ... — by owner ruling"). The 2026-11-28 record does not reopen it: symbol-two-names says "Told with the
  feedback, not ruled: omission of a symbol argument (a default of underscore) waits for the rule on omitted
  arguments" — i.e. an implicit `_=` default is the open idea; today's answer (a compile error, the call lacks an
  argument) stands. The documents now state the ruled case both as ruled and as "not defined".
- Expected: "Today a symbol with no default may not be left out (2026-11-23, never omitted); whether leaving it out
  should mean `_=` waits for the rule on omitted arguments (told, not ruled)."
- Effort: three sentences. Blast radius: 3 sites (grep `not defined` near "symbol argument"/"Leaving the argument": 3).

### RULING-3 CONFIRMED, doc: label-omitted's `readings:` still list reading (c) and its consequence as SUPPORTED/STANDS
- Where: after/core_details.md:3385, 3387, 3388 (core/operators/bindings/label-omitted, `readings:`):
  "(c) a body that reads its label parameter, called with `_`, is a compile error at the call — SUPPORTED as run";
  "the consequence "a body that reads its label parameter cannot be called with the blank label" ... STANDS — SUPPORTED
  as run (the line "A body placing then reading its label, passed `_`", unchanged in SWEEP)"; "his two-label body is the
  way round it — SUPPORTED".
- Against: symbol-two-names ("The body reads it freely, declined or not."). The same entry's `rejected:` (3381) and
  history (3400) say (c) fell and that line was renamed "Declined, the body's read" and now HOLDS, so 3387's "unchanged
  in SWEEP" is false at the freeze and "STANDS" contradicts the ruling. The file's own convention marks a fallen reading
  in place (3386: "[WITHDRAWN 2026-11-23, ...] (a) ..."); these three carry no mark. (3391 adds "no longer needed",
  which contradicts 3388 unmarked.)
- Expected: `[WITHDRAWN 2026-11-28 by symbol-two-names (record ...)]` on 3385 and 3387; 3388 marked superseded by 3391.
- Effort: three prefixes. Blast radius: 3 lines, 1 entry.

### RULING-4 CONFIRMED, doc: "a mark at one end without the other" is attributed to the manager; the record has no such reading
- Where: after/core.md:2727-2728 ("is a compile error at the call (a manager's reading; the last two lines)"), the two
  printed lines "The mark in the head only" / "The mark at the call only" (each "a manager's reading"),
  after/core_details.md:3339 ("the manager's reading, RUN both ways"), and the errors index after/core.md:3242, which
  lists "a mark at one end without the other" among compile errors with no marking.
- Against: grep of the whole record (COND-FAMILY_at_freeze.md) for "one end", "without the other", "head only", "at the
  call only": 0 hits on this topic. The only source is the lane's model (predfold1131_evidence/CLAUDE.md:15, SYM1131 "a
  mark at one end only refused"). The rule may be right (argument-kinds line 7 sends a reference plain, line 2 marks a
  symbol at both ends) but it is the lane's derivation, labelled with a source the record does not have (the same
  class r86 named for label-omitted: "printed ... on "the lane's reading", a source the record does not have").
- Expected: "the fold's reading (from argument-kinds lines 2 and 7), run", or the reading put to the manager; the
  errors index entry marked a reading like its neighbours in the piece.
- Effort: relabel 5 sites. Blast radius: 5 (core.md 2727, 2 printed lines, 3242; core_details 3339).

### RULING-5 CONFIRMED, doc (spelling b): two current statements keep `x:` / "under construction" for the now-ruled symbol
- Where: after/core.md:3214 (the names table, a CURRENT statement): "| binding | a macro's parameter: plain (built), a
  label parameter (its rules ruled, the kind under construction), ... | `rx` in `B(rx)`; `x:`; ...". after/parked.md:204
  (parked/ideas/label-parameter): "The THING is under construction as core/operators/bindings/label-variables (its ruled
  parts the pieces after it)".
- Against: argument-kinds line 2 ("Written `a=` in the head and `x=` at the call, replacing `a:`") and the fold's own
  status change of label-variables to "ruled 2026-11-28" (core_details 3350 history: "status under-construction
  2026-11-27 to ruled 2026-11-28"). Neither line is a quote or history. The fold's SPELL1131 reported old spellings 0;
  its pattern evidently misses a bare `` `x:` `` in a table cell (my grep `` `[a-z_]+:` `` over after/core.md: this row
  is the only non-quote, non-`label:` hit).
- Expected: "a symbol (ruled), a label reference (ruled), a typed parameter (under construction) | ...; `x=`; `=date`;
  ..."; parked: "ruled as core/operators/bindings/label-variables".
- Effort: two cells. Blast radius: 2 sites.

### RULING-6 CONFIRMED, doc (open questions b): the reference piece's open cells keep old spellings, a closed trigger, and an array refusal line 8 overtook
- Where: after/core_details.md (core/operators/bindings/reference, `readings:`):
  3461 "open cell, a reference beside a label parameter, `f(l:, (=year))`, may the list name `(=l)` ... (trigger: the
  first such library macro, or the call-mark question)";
  3462 "open cell, a reference to a label set many times (a loop ...): the last pass; the array only by an explicit `@`
  entry, refused for now";
  3464 "open cell, the wildcard list forms in a head, `before2100((=))`, `((=, _ = month))`".
- Against: (a) spelling: current open statements, not quotes: `f(l=, =(=year))`, `before2100(=(=))`, `=(=, _ =
  month)`. (b) "the call-mark question" is CLOSED: argument-kinds "It CLOSES reference-call-mark (no mark at the call)";
  the piece itself says "The CALL carries no mark (line 7)", and this same entry's `rejected:` sibling in label-variables
  records it. A trigger naming a closed question can never fire. (c) argument-kinds line 8 ruled "In a body, `$n` and
  `@n` read a reference parameter as they read any label", and the piece prints `anysmall(=n) := some(@n, < 5)` legal
  over `d` set twice; "the array ... refused for now" in a loop is no longer an open cell for the `@n` read (only, if
  anything, the loop's plain-read part remains open).
- Expected: respell 3461/3464; drop "or the call-mark question"; restate 3462 as "the plain read the last pass (open);
  `@n` reads every pass (line 8)".
- Effort: small. Blast radius: 3 lines.

### RULING-7 CONFIRMED, doc (marking): param-reference's ruling items are marked AMENDED for reference-placed-twice but not for argument-kinds, though the record says "AMENDS" for both
- Where: after/core_details.md:3443 (core/operators/bindings/reference rulings: the 2026-11-27 param-reference item, no
  mark) and 3482 (reference-call: marked "[AMENDED 2026-11-28 by reference-placed-twice ...]" only); also 3170, 3422,
  3534 and parked_details.md:878 (the same item in other pieces, no mark).
- Against: the record, argument-kinds: "it AMENDS param-reference (2026-11-27) in spelling and adds the form of line
  5"; reference-placed-twice: "It AMENDS param-reference line 3 (2026-11-27) in that one clause". The fold marks the
  second on the earlier item and states the first only on the NEW item (3452: "it AMENDS param-reference (2026-11-27) in
  spelling"). The asked lines quoted on 3443 print `before2100((=year))` as the declared form, so a reader of the item
  alone sees an un-amended spelling ruled. Inconsistent with the record's own AMENDS lines treated alike.
- Expected: `[AMENDED 2026-11-28 by argument-kinds (record ...): spelled `=(=year)`; `=date` added]` on 3443 (and
  3482 alongside the placed-twice mark); the other pieces at the fold's discretion.
- Effort: one or two prefixes. Blast radius: 2 required, 6 items in all (grep `2026-11-27 "param-reference: yes all
  four."` at line start: 6).

### RULING-8 CONFIRMED, doc (nit): a base bullet states a superseded "told with it: `Y.c.a.h` legal" with no marker
- Where: after/core.md:775 (core/labels/rule/caller-label): "His words: "argument-is-gate: yes all five" ..., told with
  it: `Y.c.a.h` legal. A path that names the call's label ... `Y.c.a.h` and `Y.c.p.a.h` are compile errors".
- Against: the told sentence was revised twice (stacked-labels correction, then argument-level-names: "It CHANGES the
  printed paths through a call over a labelled argument"); core_details 969 marks it REVISED. In the base it reads as a
  ruled "legal" followed by "compile errors" for the same path in one bullet; doc_format "The base never carries
  history". Changed text of this fold (diff core.md hunk @@ -746).
- Expected: drop "told with it: `Y.c.a.h` legal" from the base (it is in the details entry).
- Effort: one clause. Blast radius: 1.

### RULING-9 CONFIRMED, doc (nit): label-kinds' statement lost "at its definition" in the respelling
- Where: after/core.md (core/operators/bindings/label-kinds statement): "a body reading a symbol it never sets is a
  compile error"; until then (core_details label-kinds history, verbatim) "... a body reading a label parameter it never
  places is a compile error at its definition".
- Against: no ruling of 2026-11-28 moves where this error fires; the piece's reading (a) still says "refused at the
  definition", and the parallel reference rule says "a compile error at the definition (line 5)". A respelling changed
  a stated fact (the error's site) silently.
- Expected: restore "at its definition". Effort: two words. Blast radius: 1.

## PROBED-AND-HELD

- Quotes, word for word (whitespace-normalised) against COND-FAMILY_at_freeze.md: every double-quoted span outside
  code spans in the ADDED lines of predicates.diff, 495 spans: 381 exact in the record; the 114 others are line names,
  history quotes of old document text, or nested-quote pairing artefacts — none an owner span (scratch q3.py/q3.out).
  Spans introduced as his words (prefix "His words"/"his ..."): 24, all inside a "His words, verbatim" block of the
  record except 2 found elsewhere in the record verbatim (the 2026-11-23 "i agree that _ ..." and "Wednesday June 12,
  1994 ..."): held. History "verbatim"/"until then" quotes checked against before/*.md: 22, all held.
- RULED marks traced to RULING entries: group-over-hole, gate-beside-direct-branch, reference-placed-twice,
  argument-level-names, caller-reads-placed-part, last-placement-warning, argument-kinds, symbol-two-names,
  chain-setting: each `rulings:` item cites a RULING entry and quotes the asked statement; DISCUSSION/LEAN/PROPOSAL
  items carry their class (reference-call-mark, caller-label-local, argument-level-names LEAN, B(_) feedback,
  argument-kinds DISCUSSION): held.
- argument-kinds line 3: nowhere a current rule; recorded RULED-then-WITHDRAWN (core_details label-variables rulings +
  rejected), line 4's "This is the reason for line 3" marked fallen: held. chain-setting: only in
  parked/ideas/chain-setting with trigger "Drop chain until we find a use case"; `z.x` statement only there; no core
  rule or printed program uses `[a = b = A]` (grep `a = b =`, `_t = a`: parked only): held.
- Revision marks vs the record's AMENDS/SETTLES/CHANGES/WITHDRAWN: group-node (c) and one-path (2) WITHDRAWN by
  group-over-hole; gate-beside-direct-branch RULED mark; argument-is-gate / caller-label-export REVISED by
  argument-level-names; caller-label-local lines 1-3 settled, lines 4-5 kept as readings (5 as (b), run); param-reference
  line 3 AMENDED by reference-placed-twice; label-needs-mark "carries over" with the respelling; reference-call-mark
  CLOSED (rejected item). 10 of 11 consistent; the 11th is RULING-7.
- last-placement-warning: ruled part (exists, off by default, can be turned on) and the three NOT-ruled parts
  (spelling, explicit-label scope, message text) stated as the record has them, in core and details: held.
- Parked array argument `B(@x)` with the told trigger; `_=` stated as the manager's spelling of his `B(_)` in core,
  details and the spellings table: held.
- Spelling sweep (b): grep `((=`, `[(,]name:[),]`, `` `name:` ``, `_:` over after/: 183 hits; in base files only his
  quotes, `label:` conditions and RULING-5's row; details hits are history, quotes or evidence citations of old models
  except RULING-6's three open cells. New spellings present in every respelled printed program of the changed pieces
  (label-variables, label-needs-mark, label-omitted, label-default, label-kinds, reference, reference-call,
  label-in-argument, label-forward, holes/name, json members): held.
- Not re-run: printed answers (other lenses); I ran no model.
CRITIC COMPLETE
