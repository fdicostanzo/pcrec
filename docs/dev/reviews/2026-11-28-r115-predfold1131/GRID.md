# CRITIC GRID: r115 predfold1131

## Findings

### GRID-1 (CONFIRMED; design): a symbol written on a placed parameter's place gets two contradictory ruled answers on a path through the call
- The cell: kind = a symbol whose body label sits directly on a place (`W(l=, v) := /<${[l = v]}>/`, printed in 10 lines
  of core.md, e.g. 605, 1224, 2761, 2788, 2918); read kind = a path through the call (`W.l.h`), declined (`_=`) or sent (`x=`).
- Sentence A (ruled, argument-is-gate 2, core.md:704): "Named by the body's label, it is a step anyone may take: `dd.g`
  inside the body, `B.dd.g` from the caller." The body's label on the place here is `l`, so `W(_=, A) & (W.l.h: <5)` is
  LEGAL by it, and argument-level-names (core.md:721-723) gives the body's name "on a path through the call".
- Sentence B (ruled, argument-kinds line 4, core.md:2768-2769): declined, "The label is then set for nobody outside the
  body." and core.md:2778 "For the caller there is no label: nothing is exported through a name". `W.l.h` is read in
  the caller's text, outside the body: an ERROR by it. Symbol-two-names as asked (core.md:2715-2717) also partitions
  only "inside the body" / "outside" (the caller's name or none), never "a path through the call".
- The documents decide neither: core.md:2729-2731 says the path through the call to a symbol (`S.a`) is "Not defined"
  (a manager's reading, untested), so they do not notice that for a symbol ON A PLACE the path through the call is
  already decided legal by a ruled line, and contradicts line 4 when declined. The same holds for a symbol on a
  body label over text (`S(_=) & (S.a: 3)`, S(a=) := `[a = /\d/] & (a: < 5)`): path-rules rule 5 and export 3 (a call
  exports what its body exports, core.md:1378) make it legal, line 4 makes it an error.
- Run (the legal reading's answers; GRID/run/cells.py C4, C5): `W(_=, A) & (W.l.h: <5)`: WHOLE `<3>` HOLDS, `<7>` FAILS /
  SEARCHED `<7> <3>` `<3>`@4 / FIND-ALL `<3> <7> <4>` [`<3>`@0, `<4>`@8]; `S(_=) & (S.a: 3)`: WHOLE `3` HOLDS, `4` FAILS,
  `7` FAILS / SEARCHED `7 4 3` `3`@4 / FIND-ALL `3 7 4 3` [`3`@0, `3`@6]. Minimum witness length 1 (3 for `<3>`).
- Fix shape: one question to him (two ruled lines meet): does "outside the body" in line 4 / symbol-two-names include
  a path through the call (then argument-is-gate 2 has an exception for a symbol's label, `W.l.h` an error), or not
  (then a declined symbol is still readable by `W.l.h`/`S.a`, and line 4's "for nobody outside" needs the gloss).
  Print `W(_=, A) & (W.l.h: <5)` and `S(_=) & (S.a: 3)` either way. Effort: one question + 2-4 lines. Blast radius:
  label-variables, label-omitted, argument-place; 10 printed programs use the shape (none reads `W.l`).

### GRID-2 (CONFIRMED; design): one level with TWO caller names (a symbol plus the argument's own caller name) is undecided, and it is the dropped chain by the side door
- The cell: `R(x=, A)` and `R(x=, [a = A])`, R(l=, v) := `/${[l = v]}xx/` (the printed shape core.md:2761/1224).
  `l` is written directly on the place, so by argument-level-names (core.md:500-503) it is the place's one level; the
  symbol's caller name `x` names it (printed legal: `x.h`, core.md:2761). The SAME level also has the argument's caller
  name (core.md:723: "the caller's (its label on the argument, else the binding's name)"): `A`, or `a`.
- Undecided reads, each with no deciding sentence: (i) `R(x=, A) & (A.h: <5)`: legal if the symbol is not "a label
  made on it there" (shorthand-is-callers, core.md:434-436, counts "only labels made in the text that writes the
  shorthand"; the symbol is set by the body's text under the caller's name), an error if it is. The printed
  neighbour `W(_=, A) & (A.h: <5)` (core.md:2788) is legal only because declining makes no label (core.md:2778).
  (ii) `R(x=, [a = A]) & (a.h: <5)` and `(x.h: <5)`: both legal makes one level with two caller names `x` and `a`
  (`x.a.h` an error, "never adds a level") -- exactly the semantics of `[a = b = A]` ("one level, two names"),
  RULED then DROPPED "until we find a use case" (parked.md:489; record lines 345-348). The documents neither allow it
  knowingly nor refuse it.
- Run (the legal reading; cells.py C3): WHOLE `3xx` HOLDS, `7xx` FAILS / SEARCHED `7xx 3xx` `3xx`@4 / FIND-ALL `3xx 7xx
  4xx` [`3xx`@0, `4xx`@8] for each of `x.h`, `a.h`, `A.h` (they cannot differ in answer; only legality is open).
- Fix shape: state the cell in core/operators/bindings/label-variables as a marked reading or ask it (it touches the
  parked chain's trigger: a second caller name for one level is a use case of the chain or an error). Effort: small.

### GRID-3 (CONFIRMED; design): the reference argument's admissible forms are not closed: a path, a forwarded reference, a symbol's caller name, and a name both sides of `&` set
- Deciding text: line 5 (core.md:2836-2837) "It names a label already set where the call is written, an explicit
  label or the automatic label of a placement"; line 3 (core.md:2873-2875) "The argument must be a name of something
  the caller has placed: a label, or a binding as the caller used it. Each listed label is read there, by the
  caller's own path rules"; line 7's error list (core.md:2891). None decides:
  (a) a PATH as the argument: `[d = isodate] & small(d.year)`, small(=n) := `(n: < 2100)`; or `B(A) & R(B.p)`. "names
  a label" admits it, "a name of something ... placed" may not; the symbol has the explicit rule "one new name, never
  a path" (core.md:2816), the reference has none.
  (b) a reference FORWARDED by a body: `R2(=n) := big(n)`, `[d = /\d/] & R2(d)`. Inside R2, `n` is neither an explicit
  label of R2's text nor a placement's automatic label ("never places or sets it"), so line 5 read literally refuses
  it; line 8 ("read a reference parameter as they read any label") suggests it passes. Wrappers of wrappers are the
  library's normal shape (core.md:833) and a pattern parameter forwarded is printed (forwarded-place); a reference
  forwarded is not. The details' open-cell list (core_details.md:3461-3465) omits it.
  (c) a SYMBOL's caller name: `S(x=) & big(x)`. `x` is not written `[x = ..]`, so it is not literally "an explicit
  label"; the kinds row (core.md:876) treats a sent label "as a written label (a reading)". Leaning legal, unstated.
  (d) a name both sides of `&` set: `/(?<x>\d)\d/ & /\d(?<x>\d)/ & anysmall(x)` (`@n` body) vs `& small(x)` (plain
  body). By "the caller's own path rules" and core/labels/flow (core.md:1040-1045: a group question reads both sides,
  only a plain read is ambiguous) the first is legal and the second an error -- at the CALL or the definition? line 7's
  list does not name ambiguity.
- Runs of the legal readings (cells.py C6, C7, C1, C10): (a) WHOLE `1999-01-02` HOLDS, `2200-01-02` FAILS / SEARCHED
  `2200-01-02 1999-01-02` `1999-01-02`@11 / FIND-ALL [`1999-01-02`@0, `2024-05-06`@22]; (b) big(=n) := `(n: > 1)`: WHOLE
  `3` HOLDS, `1` FAILS / SEARCHED `1 3` `3`@2 / FIND-ALL `3 1 2` [`3`@0, `2`@4]; (c) with S(a=) := `[a = /\d/] & (a: < 5)`:
  WHOLE `3` HOLDS, `1` FAILS, `7` FAILS / SEARCHED `1 7 3` `3`@4 / FIND-ALL `3 1 2 7` [`3`@0, `2`@4]; (d) anysmall:
  WHOLE `73` HOLDS, `37` HOLDS, `77` FAILS / SEARCHED `77 73` `73`@3 / FIND-ALL `73 77 37` [`73`@0, `37`@6].
- Fix shape: one sentence per form in core/operators/bindings/reference-call (marked readings) plus (b) into the
  details' open cells with a trigger. Effort: small. Blast radius: the reference-call piece; no printed line moves.

### GRID-4 (CONFIRMED; doc + design): the `$` half of argument-kinds line 8 has no printed line for either kind, and `$n` in a body's value hole is undecided (a read or a placing)
- core.md:2003-2006 grounds "`$n` and `@n` read a reference parameter" on "the line "The group question"" -- that
  line (core.md:2864) is `some(@n, < 5)` only; no printed line reads `$n` of a reference. For a symbol, core.md:2718
  says "`$a` and `@a` are uses of it (core/values/reads, a reading)" and core_details.md:3341 marks it UNTESTED (the
  in-force engine refuses `$` on a symbol); no line reads `$a`.
- The undecided cell: `[d = /\d/] SEQ E(d)`, E(=n) := `/,${$n}/`. Line 5 says the body "never places or sets it"
  (core.md:2837) and a placing body is an error at the definition (core.md:2847, 2866); a value hole writes the read's
  text into the pattern (core/holes/value). Whether that is a forbidden placing or a read is decided by no sentence.
  The symbol twin `Q2(a=) := [a = /\d/] SEQ /,${$a}/` is the same shape and, as a read, legal.
- Runs of the read reading (cells.py C8, C9; both `(?P<d>\d),(?P=d)`): WHOLE `3,3` HOLDS, `3,4` FAILS / SEARCHED `3,4 5,5`
  `5,5`@4 / FIND-ALL `3,3 3,4 7,7` [`3,3`@0, `7,7`@8]. Witness length 3.
- Fix shape: print one `$` line for each kind (a condition read is enough: `small2(=n) := ($n: < 5)`-style), cite it in
  core/values/reads, and put the value-hole cell in the details' open cells or rule it a read. Effort: small.

### GRID-5 (CONFIRMED; design, the sub-part): "level", "the name of a level" and "the caller's side" are never defined once; two pieces partition the sides differently
- `level` occurs 56 times in core.md; no sentence defines it. The path terms (core.md:467) define "node", "contain",
  "within a binding"; the rule sentence (core.md:500-503) uses "level" and "crossing"; one-path uses "step"
  (core.md:529 "A step is any node between the start and the target"); gates use "gate". Nothing says a level is a
  gate, a node, or a crossing, nor whether a label over text in place (`n` in `[n = [m = P]]`, skippable) is a level
  (the ruled table counts `[p = X]` over X := `[a = A]` as "two levels", core.md:517, where the upper one is on a use).
- The SIDES: argument-level-names has THREE (core.md:721-723): inside the body, "on a path through the call" (both the
  body's name), and the caller's "own text". Symbol-two-names has TWO (core.md:2708, 2715-2717): "inside the body" and
  "outside". A reference (core.md:2843-2844) borrows the first ("the name the body's for the caller's level"). The
  cells this leaves to case-by-case sentences: GRID-1 (`W.l.h`, `S.a`), GRID-2 (two caller names), and the text-
  ownership step that makes `Y.a.h` and `k.a.h` legal past the gate `c` (core.md:785-787: "the path does not enter the
  call") while `c.a.h` is an error -- which holds only if "a gate is a crossing into ANOTHER definition's TEXT"
  (core.md:482) and the argument stays the caller's text; no sentence says the caller's label is outside the call's
  gate in the caller's tree.
- Fix shape: one defining bullet in core/labels/rule/gates (or the path terms): a level = one crossing (a gate); its
  names = the label written directly on it on each side; the sides = the body's text (and any path that enters the
  body through the call) vs the caller's text (and paths from its users); the argument's text stays the caller's,
  so a gate over a call does not cover the caller's labels in the argument. Then state that a symbol's two names are
  the same two sides (closing GRID-1 one way). Effort: medium (definition + cross-cites). Blast radius: gates,
  argument-place, caller-label, label-variables, label-omitted, reference.

### GRID-6 (CONFIRMED; doc): the ruled table's "or a second label" way to send a level is dropped from the rule bullet
- Record (argument-level-names, record_rulings_range.md:121-122), as asked: "To send a level, the caller uses a
  binding or a second label." core.md:503: "to send a level, use a binding." The second-label cell
  (`B([a = [b = A]])`: `a` the caller's name of the place, `b` a level, `B.p.b.h` / `a.b.h` legal) has no printed
  line in core.md; the only trace is the reading `M([x = [date = isodate]])` in core_details.md:694. Fix: restore "or
  a second label" with a pointer to that reading. Effort: one clause.

### GRID-7 (CONFIRMED; doc + design): an open cell of the reference piece is in the old spellings and the withdrawn model
- core_details.md:3461: "open cell, a reference beside a label parameter, `f(l:, (=year))`, may the list name `(=l)`:
  a compile error (a label parameter is a name, not a caller's label)". A current reading (not a quote), in `l:` and
  the pre-`=(..)` head; under symbol-two-names the symbol IS a label with a caller's name, so the premise needs
  re-deriving (the question is now whether a reference list in one head may name another parameter of the same head,
  `f(l=, =(=l))`). SPELL1131 reads 0 old spellings; this line escapes it. Effort: one line.

## PROBED-AND-HELD

Cells decided by a document sentence and found right (run where legal: GRID/run/cells.py, cells.out; python3 -I `re`,
WHOLE = fullmatch, SEARCHED = leftmost first, FIND-ALL = non-overlapping, core/model/modes):
- Pattern argument x once x caller's read / body read / path through call: `B(A)`: `A.h`, `B.p.h` legal, `B.h` error
  (core.md:514, 729-732; argument-is-gate 2-3). Held, 4 cells.
- Labelled argument `[a = A]` x caller / through call / both names: `a.h`, `B.p.h` legal; `B.a.h`, `B.p.a.h` errors
  (core.md:503, 724, 733-735); one binding level up `Y.a.h`, `Y.c.p.h` legal, `Y.c.a.h`, `Y.c.p.a.h`, `Y.c.h` errors;
  `k.a.h` legal, `c.a.h` error (core.md:775-797). Held on the text-ownership reading (a gate is a crossing into
  another definition's TEXT, core.md:482; the argument stays the caller's text) -- coherent, but stated nowhere once
  (GRID-5). 13 cells.
- Binding argument `X := [a = A]` x `[p = X]`: `p.a.h` two levels (core.md:517); `M(D)`, D := `[date = isodate]` the
  body's `rx.date.year` (core_details.md:694, a reading). Held, 2 cells.
- `pair([x = A])` (placed twice by the body, listed): caller `x.d` reads the LAST placement (core.md:1394; run C11:
  WHOLE `7,3` HOLDS, `3,7` FAILS, `3,3` HOLDS / SEARCHED `3,7 7,3` `7,3`@4 / FIND-ALL [`7,3`@0, `1,2`@8]); `pair.d` the
  last (same-path-last 1, run C11); `pair.x.d` an ERROR, decided by "a name on each side ... never adds a level"
  (core.md:500-503) with the list "the door: the step it makes has no name" (core.md:506), the same sentence as the
  printed `identity.a.h` error (core.md:1227). The details call it an UNTESTED reading (core_details.md:1476); it is
  decided, only unmodelled. 3 cells.
- `hits`' `(?<:hit>${[(=) = r]})`: the group is exactly around a hole (core.md:679, "the hole alone"), so `hit` is the
  label on that use, `[hit = [(=) = r]]`, read "as if just [p=rx]" (core.md:808): `hits.hit.g` legal, `hits.g` and
  `hits.hit.r.g` errors. Decided by two ruled lines; verdict-only in the model, held. 3 cells.
- Symbol once: `S(x=) & (x: 3)` and the body's `a` (core.md:2734), rx-text form `Q(x=)` (core.md:2735), declined body
  read (core.md:2791-2792), declined caller read an error (core.md:2793). Held, 5 cells.
- Symbol sent twice `B(x=, x=)`: body `a`/`b` separate, caller `x` the last (core.md:2719-2720, 2736); derived and run
  with B2(a=, b=) := `[a = /\d/] SEQ "," SEQ [b = /\d/]` (C2): plain `x: 5` WHOLE `3,5` HOLDS, `5,3` FAILS, `5,5` HOLDS
  / SEARCHED `5,3 3,5` `3,5`@4 / FIND-ALL `3,5 5,3 1,5` [`3,5`@0, `1,5`@8]; `some(@x, "5")` WHOLE `3,5` HOLDS, `5,3`
  HOLDS, `3,3` FAILS / SEARCHED `3,3 5,3` `5,3`@4 / FIND-ALL `5,3 3,3 1,5` [`5,3`@0, `1,5`@8]; `x[1]: 5` (1-based,
  core.md:1338) WHOLE `3,5` FAILS, `5,3` HOLDS / SEARCHED `3,5 5,3` `5,3`@4 / FIND-ALL `3,5 5,3 5,5` [`5,3`@4, `5,5`@8].
  Decided by core.md:2721-2722 ("the plain read the last mention, a group question both settings, the index in
  order"); unprinted for `@x`/`x[k]` after `B(x=, x=)`, held. 3 cells.
- Symbol placed twice (two calls in sequence) x plain / group / index: core.md:2737-2739 re-derived by hand, agree.
  Across `&`: plain read an error (core.md:2740); a group question over both would read both (core.md:1044-1045), not
  printed for a symbol, held by flow. 4 cells.
- Symbol over a body label above a gate: `Rs(x=, A)`: `x.h` error, `x.p.h` legal (core.md:855-858) -- under
  symbol-two-names `x` is `l`, the upper label; held. 2 cells.
- Symbol passed on by a body (`B(l=) := /<${A(l=)}>/`, core.md:2929): under symbol-two-names `l=` at the inner call
  sends the body's own name, the outer caller's `x` outside; held (label-kinds' "a call names one new label",
  core.md:2811, reads oddly for a forwarded name -- not a finding, ruled label-forward). 1 cell.
- Reference `=date` x explicit label / automatic label / read as itself / set twice / `@n`: core.md:2861-2864, 2899
  re-derived; the paths "the body's name for the caller's level" (core.md:2844): `[d = [e = isodate]] & R(d)` reads
  `date.e.year`, `date.year` an error (skips the gate `e`). Held, derived. 6 cells.
- List reference `=(=year)` x a label lacking `year`: `yr & before2100(yr)` printed error (core.md:2898); an explicit
  label lacking it (`[d = /\d/] & L(d)`) and a label whose `year` is behind a gate (`[d = [e = isodate]] & L(d)`: the
  caller's own `d.year` skips `e`) are the same error by "by the caller's own path rules" (core.md:2874). Held. 3 cells.
- Reference: pattern in place, name not placed, read before the match (core.md:2896-2902): held. 5 cells.
Totals: 57 cells decided by a sentence and held (13 of them run here, 11 run cells in cells.out incl. the legal
readings of undecided cells); UNDECIDED cells printed in findings: 11 (GRID-1: `W.l.h` and `S.a`, each declined or
sent = 4; GRID-2: 3; GRID-3: 4 forms; GRID-4: `$n` in a value hole, counted inside GRID-3/4 as 1 more -- 12 with it).
Minimum witness lengths reached: 1 (single digit), 3 (`3,5`, `<3>`, `3xx`), 10 (dates).
Not probed: `@n` "visible where the CALL is written" when the call sits in a nested `&` operand (namespace of an `&`
operand vs the outer sequence); a symbol inside a loop; the model files (other lenses).

CRITIC COMPLETE
