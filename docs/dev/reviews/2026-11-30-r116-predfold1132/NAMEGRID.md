# CRITIC NAMEGRID: predfold1132 (r116)

## Findings

### NAMEGRID-1 (CONFIRMED, text + run; class design/doc; effort small; blast radius: the gates bullet and the four pieces that point at it for "a level and its names")
Unit (A)'s sentence lists the symbol and the reference as DEFAULT NAMES OF A CROSSING, which they are not, and it
then decides two ruled cells the wrong way when read as written.
- Quote, core.md:488: "Each side names the level by its own means: the label it writes directly on the crossing,
  else the default name (the binding's or macro's name, inside a body the parameter's name, for a symbol the name
  the caller sends, for a reference the caller's label)".
- Cell SYMUP, `Rs(x=, A) & (x.h: <5)`, Rs(l=, v) := `/${[l = [p = v]]}xx/`: read as written, `x` is a caller-side
  name of the crossing at `v`, so `x.h` names the place's one level and is LEGAL (run: WHOLE `3xx` HOLDS, `7xx`
  FAILS / SEARCHED `7xx 3xx` `3xx`@4 / FIND-ALL `3xx 7xx 4xx` [`3xx`@0, `4xx`@8]). The piece that rules the cell,
  core/labels/rule/sent-over-body-label (core.md:861), says `x.h` is a compile error (x is the upper label, `p`
  the gate), and core.md:862 names the sentence's reading as the REJECTED one: "The other reading, the sent label
  the caller's name of the place's one level (`x.h` legal), is in the details entry".
- Cell TWONAMES, `W(x=, [a = A]) & (x.h: <5)`: by "the label it writes directly on the crossing, ELSE the default
  name", the caller's `a` is written, so the defaults (A, and x, listed among them) do not name it: `x.h` an error.
  two-caller-names rules it legal (run: WHOLE `<3>` HOLDS, `<7>` FAILS / SEARCHED `<7> <3>` `<3>`@4 / FIND-ALL
  `<3> <7> <4>` [`<3>`@0, `<4>`@8]); only the quoted clause "a symbol adds a caller-side name" rescues it.
- A symbol is the caller-side name of whatever level the BODY's label `l` names: on the crossing (W), above a gate
  (Rs), or over rx text (`D(l=) := /(?<:${l}>\d),(?<:${l}>\d)/`, Q, A: no crossing at all). A reference is the
  body-side name of whatever level the CALLER's label names, most often a label over text in place
  (`[d = /\d/] & small(d)`: no crossing). The sentence's frame ("every crossing ... is ONE level") and its last
  line ("Only a label over text in place adds a level") give such a level no second name.
- Fix shape (design, not an owner question: the rulings agree; only the assembly misfiles them): name the two
  second-name mechanisms beside the crossing's own names, not inside its default list: "a symbol gives the level
  its body's label names a caller-side name; a reference gives the level the caller's name reaches a body-side
  name; neither adds a level".

### NAMEGRID-2 (CONFIRMED undecided cell, unmarked; class OWNER QUESTION; blast radius: every body that lists its place and reads it, the provided bodies included)
Slug suggestion: `listed-place-own-name`. Does a body still read its own parameter by name where it LISTS the place?
- Program: `N5(A)`, A := `/(?<h>\d)/`, N5(rx) := `/${[(=) = rx]}xx/ & (rx.h: <5)`.
- Reading 1 (a list is no label, so the place keeps the parameter's own name; argument-is-gate 3, core.md:712:
  "Unlabelled, its name is the parameter's (`rx.g`), which exists only inside the body"): legal, run WHOLE `3xx`
  HOLDS, `7xx` FAILS / SEARCHED `7xx 3xx` `3xx`@4 / FIND-ALL `3xx 7xx 4xx` [`3xx`@0, `4xx`@8].
- Reading 2 (the list is what is written on the crossing and it has no name, kinds row "a list's alias ... no, it
  has no name"; list-opens-one-step line 3, core.md:816, "an unnamed list is a pass-through with nothing made
  visible in the body"): `rx.h` a compile error.
- Unit (A)'s sentence (core.md:488) decides by "the label it writes directly on the crossing, else the default
  name" and does not say whether a list is such a label; its separate line core.md:490 "A list is the door: the step
  it makes has no name and is passed" also contradicts core.md:806 "A list is no step of a path". No line in
  core/library prints a body reading a listed parameter by name (searched: `[(=) = p]` followed by `p.`, 0 hits).
- The same question for the blank, `[_ = rx]` then `rx.h` in the body (kinds: the blank "has no name", a reading).

### NAMEGRID-3 (CONFIRMED undecided cell, unmarked; class OWNER QUESTION; blast radius: settings-counted-where-set's count ORDER: plain read, index, warning, two symbols sent one name)
Slug suggestion: `setting-order-caller-or-body`. When a body places its arguments in another order than the caller
writes them, which setting is "the last"?
- Program: `rev(A, A) & (A.d: <5)`, A := `/(?<d>\d)/`, rev(p, q) := `q SEQ "," SEQ p`.
- Reading 1, the last SET (the body's order; his "Labels are to placements", record line 13135): p's placement,
  the second digit. Run: WHOLE `7,3` HOLDS, `3,7` FAILS / SEARCHED `3,7 7,3` `7,3`@4 / FIND-ALL `7,3 3,7 1,2`
  [`7,3`@0, `1,2`@8].
- Reading 2, the last WRITTEN in the caller's text (his last-placement line 2, record line 12842: "a plain read
  reaches the last placement written before the read"): q's argument is written last, the first digit. Run: WHOLE
  `7,3` FAILS, `3,7` HOLDS / SEARCHED `3,7 7,3` `3,7`@0 / FIND-ALL `7,3 3,7 1,2` [`3,7`@4, `1,2`@8].
- The index flips the same way: `A.d[1]` is the first digit by the body's order, the second by the caller's (run,
  the same two answer rows swapped).
- The subject's sentences do not choose: core.md:1049 (unit B) "reads the setting written last before the read,
  settings counted where set"; core.md:1341 "the index ... in the order of the settings across sequenced uses, a
  body's placements included"; core.md:2766 for two symbols sent one name "reads the last, as with any label set
  twice" (its printed body sets them in the call's order, so it does not reach the cell). No printed line has a body
  that reorders.

### NAMEGRID-4 (CONFIRMED undecided cell, unmarked; class OWNER QUESTION; blast radius: reference-forms' THE SENTENCE, `@n`/`$n` in a reference body)
Slug suggestion: `index-as-reference`. Can a caller send ONE setting, an index, as a reference, and what does the
body's group question then see?
- Program: `twice(A) & anysmall(A.d[2])`, A := `/(?<d>\d)/`, twice(rx) := `rx SEQ "," SEQ rx`, anysmall(=n) :=
  `some(@n, <5)`.
- THE SENTENCE (core.md:2927, "a reference argument is anything a plain read could name at that point"): `(A.d[2]:
  ..)` is a legal read (core.md:1341, 1355), so the argument looks legal.
- Reading 1, `n` is that one setting: run WHOLE `7,3` HOLDS, `3,7` FAILS, `7,7` FAILS / SEARCHED `3,7 7,7 5,3`
  `5,3`@8 / FIND-ALL `3,7 7,3 7,7` [`7,3`@4].
- Reading 2, `n` is the label `A.d` (the index dropped): WHOLE `7,3` HOLDS, `3,7` HOLDS, `7,7` FAILS / SEARCHED
  `3,7 7,7 5,3` `3,7`@0 / FIND-ALL `3,7 7,3 7,7` [`3,7`@0, `7,3`@4].
- Reading 3: an index reads a setting, not a NAME; a reference names a label (reference line 5, "It names a label
  already set where the call is written"): a compile error at the call.
- Not mentioned anywhere in core.md/core_details.md (searched "index" near "reference", `n[`, `d[2])`: 0 hits).

### NAMEGRID-5 (CONFIRMED, text; class OWNER QUESTION for the cell, doc for the derivation; effort small; blast radius: the GRID-3 (d) open cell as it will be put to the owner)
The open cell GRID-3 (d) is marked open (good), but the derivation printed beside it says THE SENTENCE gives the
opposite of what it gives.
- Quotes: core.md:2955 "Still open ...: a name both sides of `&` set, sent as a reference (by the sentence a
  plain-read body gets the ambiguous-reference error and a group-question body is legal ...)"; core_details.md:3673
  "by THE SENTENCE a plain-read body gets the ambiguous-reference error and a group-question body is legal".
- THE SENTENCE is "a reference argument is anything a plain read could name at that point". A plain read of a name
  both sides of `&` set is the ambiguous-reference compile error (core.md:1055, 1056), so such a name is NOT
  something a plain read could name: read literally, the CALL is a compile error whatever the body does, the
  group-question body included.
- Program: `/(?<h>\d)\d/ & /\d(?<h>\d)/ & anyone(h)`, anyone(=n) := `some(@n, "1")`. Manager's derivation:
  legal, run WHOLE `12` HOLDS, `21` HOLDS, `33` FAILS / SEARCHED `33 21` `21`@3 / FIND-ALL `12 33 31` [`12`@0,
  `31`@6] (the same answers as flow's printed "Across `&`, a group question over both sides"). Literal sentence: a
  compile error at the call. The question for the owner, when the trigger fires: may a name that no plain read can
  name be sent to a body that only asks a group question of it? Both answers belong in the question.
- Also: the same open cell is entered twice in core_details.md (3670 "by the caller's own path rules the first
  legal" and 3673), on different grounds.

### NAMEGRID-6 (CONFIRMED undecided cell; marked only as "the manager's reading", which does not decide it; class OWNER QUESTION; blast radius: every label read through `any_case` or a hole under an explicit `i` over `&`/`~`)
Slug suggestion: `widened-labels`. In a widened result, more than one re-casing of the stretch can be a member,
each setting the labels differently: which one's labels does a read see?
- Quote, core.md:2291: "Labels inside a widened result keep the stretch's own text (the manager's reading)"; the
  ruled widening (record, resolve-then-insert; core.md:2288) is "a text holds iff some re-casing of it is a member
  of the resolved result". The evidence model's CLAUDE.md says "labels in a widened result: UNTESTED".
- Program: `/(?i)${/(?<c>a*)(?<e>A*)/ & /.{3}/}/ & (c: "aa")`. Brute force over re-casings (NAMEGRID/grid.py,
  WIDEN): on `aaa` the members are `aaa` (c = `aaa`), `aaA` (c = `aa`), `aAA` (c = `a`), `AAA` (c empty); the same
  four on `AAA` and `aAa`. "Keep the stretch's own text" fixes the TEXT of a span once a span is chosen, not the
  span: `(c: "aa")` HOLDS on `aaa` under member `aaA` and FAILS under the other three. WHOLE `aaa`: undecided;
  SEARCHED/FIND-ALL inherit it.
- Not asked, not marked open; the explicit `-i` beside it IS marked "not ruled" (core.md:2291).

## PROBED-AND-HELD

Runs: NAMEGRID/grid.py (libpcre2 callout harness, three modes; output NAMEGRID/grid.out): 11 grid cells, 19 reading
runs, plus 3 brute-force texts for WIDEN. Witness length over every pool: min 1, max 11. Evidence model LIGHT re-run:
`predfold1132_model: 9 checks, 0 failed` (NAMEGRID/run1.out).

Cells that HELD (each decided by the quoted sentence; runs agree with the decided reading):
- A bare label set twice in sequence, in an optional not taken, in a branch; plain read, `$`, group question, index:
  decided by unit (B), core.md:1049-1055 (THE LAST PLACEMENT: "unset where that setting's branch or optional was not
  taken"). OPTREF run through a reference: `3` FAILS (unset), `1,3` HOLDS, `3,1` FAILS in all modes; the rejected
  "last setting made" reading differs on `3` (run), so the cell is live and decided. 2 readings, 3 modes.
- Binding prefix over `twice(A)` (plain, `@`, index, warning): core.md:1338 + 1341 (printed lines: SIMULATE's).
- A symbol a body places twice, `D(x=)`: core.md:2768; SYM2 runs `$x` last, `x[1]` first, `some(@x)` both, each
  in three modes, consistent with the printed plain/`@` lines. 3 runs.
- A caller label on an argument a body places twice, `twice([x = A])`: core.md:1338 + argument-default
  core.md:1464 ("each a setting counted where set"); CLBL2 plain read last, group question both. 2 runs.
- A placed PATTERN parameter sent as a reference, `B(rx) := rx SEQ "," SEQ rx & big(rx)`: THE SENTENCE
  (core.md:2927) + last-placement line 1 (the local implicit label); PARAMREF: last placement, `1,3` HOLDS, `3,1`
  FAILS. 1 run. (No printed line; decided.)
- A body placing its argument on both sides of its own `&`, `both(A) & (A.d: <5)`: decided by core.md:1055 with
  counted-where-set: the ambiguous reference, a compile error at the caller's read; the "last side" alternative
  gives different answers (BODYAND run), so the sentence carries weight. No printed line (a gap, not a finding).
- Reference forms (a path, a passed-on `n`, a symbol's name, a declined symbol): printed in reference-call
  (SIMULATE runs them); the passed-on case is named by unit (A) only through reference-forms line 2's "stands for
  the caller's label" (adequate by substitution).
- Marked open and marked so: GRID-3 (d) (core.md:2955; see NAMEGRID-5 for its derivation), explicit `-i` over a
  resolved result (core.md:2291, "not ruled").
- Unit (A)'s list of ways a level gets a name, checked one by one: the reference's caller label (named, misfiled:
  NAMEGRID-1), a symbol (named, misfiled: NAMEGRID-1), a passed-on reference (by substitution), a group exactly
  around a hole (named, core.md:488, and the kinds row), a list (NOT in the sentence: NAMEGRID-2), an underscore
  label (not in the sentence; decided by the kinds table rows "underscore part label" / "blank label").
- Unit (B)'s list of plain-read spellings covers every spelling kind of the grid except the index sent as a
  reference (NAMEGRID-4) and labels in a widened result (NAMEGRID-6); settings ORDER is NAMEGRID-3.

CRITIC COMPLETE NAMEGRID
