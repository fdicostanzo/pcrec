# CRITIC examples: r141 predfold1201

## Findings

### EXAMPLES-1 — CONFIRMED — answer — the "A loop that can match empty" correction prints PCRE's CAPTURE, not the language's LABEL
- Where: core.md:1764-1765 (bullet) and core.md:1771 (the line), `[core/conditions/form/optional-entry]`; record entry
  "2026-12-01 MANAGER — correction: a loop that can match empty keeps the label's last setting (libpcre2)" (COND-FAMILY.md
  line 14776); core_details.md:2190; evidence predrespell1201_model.py R1LOOP.
- The language's rule, quoted: core.md:994 `[core/labels/labels-vs-captures]` (ruled 2026-11-22) "A label read after a
  loop is the last pass's own value, unset where that pass did not set it; a capture is PCRE's carried value";
  core.md:1095-1096 `[core/labels/one-rule]` (ruled 2026-11-17) "A loop is a branching over its number of passes: entering
  it resets; zero passes leave its labels unset; the empty last pass enters the body's optional, which resets.";
  core.md:181-182 `[core/model/match]` "for a loop the passes it ran, PCRE's trailing empty pass included (a reading)".
  The document's own witness of the same parting, core.md:1024: "Captured in a loop ... (`/(?:(?<h>\d)?;)+/`; on `3;;`
  the label h is unset, PCRE's capture `3`)".
- Repro: examples/loop_label.py (libpcre2 10.46 via pcre2h, `timeout 60 python3 -I`): the program run twice, once with h
  read as the LAST PASS'S OWN value (a marker group `(?<_pass>)` opening every pass; h counts only if it started at or
  after the last marker: the language's label) and once as PCRE's carried capture (`ctx.get('h')`, what R1LOOP reads):
  label   `?:` WHOLE `x` HOLDS, `3x` HOLDS, `7x` HOLDS, `73x` HOLDS / SEARCHED `7x 3x` `7x`@0 / FIND-ALL `7x 3x x` [`7x`@0, `3x`@3, `x`@6]
  capture `?:` WHOLE `x` HOLDS, `3x` HOLDS, `7x` FAILS, `73x` HOLDS / SEARCHED `7x 3x` `x`@1 / FIND-ALL `7x 3x x` [`x`@1, `3x`@3, `x`@6]
  (the `:` tail is the same under both: `x` FAILS, `3x` HOLDS, `7x` FAILS, `73x` HOLDS). The printed line now equals the
  CAPTURE row; the line before the correction (baf904335 core.md:1704: `7x` HOLDS, SEARCHED `7x`@0, FIND-ALL [`7x`@0, ...])
  equals the LABEL row exactly. The evidence that first certified it, predfix86_model.py NULLPASS (line 674ff: "a callout
  after R tests the entry with h read as the LAST PASS's own value"), ran the label; its sabotage plant s18 is "the
  per-pass marker dropped: the label read as PCRE's carried capture" (predfix86_model.py:96): that plant is exactly what
  R1LOOP now runs as the certification.
- Expected vs observed: expected the language's answer `7x` HOLDS under `?:` (the empty last pass resets h; the entry with h
  absent holds); printed `7x` FAILS. The record entry says "the piece's premise is PCRE's behaviour ... no ruling moves",
  but the premise is the LABEL rule (ruled twice); the old bullet's "leaves the label unset" was true of the label, false
  only if read as PCRE's capture. The correction moves three answers (WHOLE `7x`, SEARCHED, FIND-ALL) against two ruled
  pieces with no owner ruling, and core_details.md:2183 still carries the old SUPPORTED line beside the 2190 CORRECTED one.
- The same fold prints the LABEL reading for the same shape one piece earlier: core.md:1682 (respelled in this fold
  per the record's numeral-as-label entry, COND-FAMILY.md "2026-12-01 OWNER RULING — numeral-as-label") "WHOLE `3;;`
  FAILS, `3;` HOLDS ... (`/(?:(\d)?;)*/ & ($1: <5)`, the label reading)": on `3;;` the last pass's optional matched
  nothing, the label is unset and `:` fails, while PCRE's capture is `3` (it would HOLD). Run in examples/runlines.py
  (row core.md:1682, the last pass's own digit: as printed). So the document now answers the two shapes by two
  different readings.
- Drill (the brief's): at a second position (`/y(?:(?<h>\d)?)*x/`) and at loop minima 2 and 3 (`{2,}`, `{3,}`, `{2}`, `+`)
  the CAPTURE answers equal the printed line's pattern (examples/loopdrill.py, 14 runs); so the line is a faithful
  PCRE-capture line at every position and minimum, and wrong as a LABEL line at every one.
- Severity: answer. Effort: small (restore the line and bullet to the label answers, R1LOOP re-pointed at the per-pass
  label, core_details.md:2190 and the record entry corrected, told to the owner). Blast radius: this piece, its bullet, the
  "if present" capture-request reading (lib/structural/capture), and every later reader of the line.
- PROPOSED: FIX-NOW (restore; the bullet to say the CAPTURE keeps `7` while the LABEL is unset, as "Captured in a loop").
  General form: a libpcre2 certification of a LABEL answer reads the label (per-pass marker), never the capture; a check
  that reads `ctx.get` certifies PCRE's capture only.

### EXAMPLES-2 — CONFIRMED — doc — old spellings and a dropped form left in base-file programs the census cannot see
- Where (each an inline program in a BASE file, not inside his quote):
  - core.md:3073 "A missing label: modes: a compile error (`yr & before2100(yr)`, ..., before2100(<-date) := ...: `yr`
    exports no `year`, which the head's list `{year}` needs)": the error's reason cites a head list; the head is
    `<-date` and the summary's table says "no reference lists" (core.md:3576 "the LABEL REFERENCE (`<-date` in a head,
    ruled; sent plain; no reference lists)"). The answer (a compile error) stands; its stated reason is the dropped form.
  - core.md:3064, the manager's sentence after his quote: "The errors hold for `=date` as for a list." (old reference
    spelling and the dropped list).
  - core.md:3415 (the names table): "`p` in `B(p)`; `->x`; `=date`; ..." : the label reference printed `=date`.
  - core.md:3418 (the names table): "a parameter name at a call | `sep = ","`" : the named argument is `:=` now
    (library.md:816 prints `list_of(/(?<h>\d)/, sep := ",")`; the summary core.md:3585 "`:=` names a value").
  - library.md:990 "An ordinal is passed by name (`ordinal = "i"`, starting at `start =`, default 1)": named
    arguments in the old `=` spelling.
- Repro: `grep -n '`=[a-z]' core.md library.md parked.md` and `grep -n '`[a-z_]\+ = "' ...` over R/subject (lines above;
  the `S(x=)` at core.md:3065 and `=date` at 3032 are inside his quotes and correctly kept). Why the census passed:
  census.py's OLD table has no pattern for a bare `=name` reference outside parentheses (only `(=name` and `name=`), and
  its two rows "named argument NAME = in a call" and "array [a, b]" have regex None, so `classify()` skips them
  (`if rx is None ... continue`): the census's exit 0 ("every remaining base occurrence classed") never classes those two
  kinds, and `count_named` counts `=` only inside a call's parentheses, so a span `sep = ","` is not even counted.
- Severity: doc (no answer moves). Effort: trivial (five spans). Blast radius: the names table is the reader's index of
  spellings.
- PROPOSED: FIX-NOW (respell the five; restate 3073's reason as "the body reads `date.year`"). General form: a census row
  with no classifier is not a census row: every OLD kind it counts must be classed, or the verdict names it UNCLASSED.

### EXAMPLES-3 — CONFIRMED — doc — the syntax summary omits two ruled forms every printed program leans on: `[ ]` as a grouping bracket and the bare label `x = E`
- Where: `[core/spellings/syntax-summary]` core.md:3585-3592 vs `[core/operators/precedence]` core.md:2817 and 2823-2828.
- The summary, quoted: core.md:3586-3587 "Labels: `[x = A]` labels, `=` the loosest labelling operator"; core.md:3592
  "`(x: S)` the condition; parentheses only group." Its eight exceptions (core.md:3593-3608) name no second grouping
  bracket.
- The precedence piece, quoted: core.md:2817 (table row 7) "the labelling operator `x = E` | binary, loosest of the
  expression operators, in any bracket or none | ruled (one-equals, one-labelled-alternation)"; core.md:2823-2824
  "where an operand begins, `(` and `[` both only group, identically (`[ ]` customary around a label)"; core.md:2827
  "`d := x = A` labels the whole right side"; core.md:2828 "`f(x = A)` passes `A` labelled `x`"; and core.md:3253
  "`[ ]` and `( )` only group".
- So by the precedence piece `[x = A]`, `(x = A)` and a bare `x = A` are one meaning in three spellings, and `[ ]`/`( )`
  are two spellings of grouping; the summary states neither and lists no exception for them, while it claims to hold
  "the few principled exceptions to 'one spelling, one meaning', each with its reason" (core.md:3582). Census of the
  population (examples/progs.tsv, 857 program spans of the 350 added mode lines): every label is written `[x = ...]`
  (0 bare `x = A`, 0 `(x = A)`), and `( )` groups inside labels (`[n = ([a = P] ... [b = Q])]`, core.md:591, 601, 603,
  619-623, 720-732): the printed programs obey a custom the summary does not state and the precedence piece calls
  optional.
- Severity: doc (the definition is the precedence piece; the summary under-states it). Effort: small (one summary
  clause, or one exception "`[ ]` and `( )` both group; `[ ]` customary around a label", with its reason, or a ruling
  question if the owner wants brackets required). Blast radius: every reader who takes the summary as the syntax.
- PROPOSED: DOC (add the clause; if `[ ]`-only labels is wanted, a question for the owner, not a fold). General form:
  the summary is generated from, or checked against, the precedence table's rows: every row's spelling appears in it.

### EXAMPLES-4 — CONFIRMED — maintenance — two evidence rows and two plants guard nothing that carries meaning
- predfold1201_model.py row 'some-as-not-none' (library.md, `some7(True)`): with `neg_none` the acceptor tests
  `(not none)` where `none = not any(d == '7' ...)`, i.e. `any(d == '7')`, the same expression as the 'some' row; the
  row cannot differ from 'some' for any input (read: predfold1201_model.py `some7`). It also certifies a spelling the
  fold removed (`!occurs.none`, respelled `!some` by R12; answers_decl.tsv / census `occurs.` 0 after). No plant
  reaches it. The `occurs.exactly(2)` vs `count == 2` loop compares `ds.count('7') == 2` with
  `len([d for d in ds if d == '7']) == 2`, identical; the evidence CLAUDE.md declares it definitional, so only the
  some-as-not-none row is undeclared.
- predrespell1201_model.py plant s1 rewrites the COMPUTED answer string (`got.replace('HOLDS', 'FAILS', 1)`), not a
  translation: it proves the comparison is not vacuous, but no plant reverses any of the ten P2RUN translations (a wrong
  translation that still prints the document's answers is never caught: three of the ten rows run the document's own
  stated expansion, 'The unspecified maximum' `\d{3,}`, 'An exact count' `(?:\d){0,}`, 'The width unspecified'
  `\d|0*\d`, a control sharing its source with what it controls).
- predrespell1201_model.py plant s2 (R1LOOP) swaps unset/set on `ctx.get('h')`, PCRE's carried capture; it guards the
  capture reading against its own inversion but not the meaning question that decides the line, label versus capture
  (EXAMPLES-1): the plant that would carry meaning is predfix86's s18 (the per-pass marker dropped), and it is the
  check itself here.
- The P1RUN plants s1-s4 do reverse meaning (s1 the library side's flags, s2/s3 the case marks, s4 the `(?i:...)` at
  the group; each fires only its row, predfold1201_sabotage.out): held.
- Severity: maintenance. Effort: small. Blast radius: the two models' verdicts.
- PROPOSED: PLAN (drop or re-point 'some-as-not-none'; a P2RUN plant that perturbs a translation; R1LOOP's plant = the
  per-pass marker). General form: a plant reverses a modelling decision, never the comparator's input.

### EXAMPLES-5 — CONFIRMED — nit — a comparison is printed both `<5` and `< 5` with no sentence admitting the blank
- Where: the population's programs (examples/scan.py "space after <": 39 spans, e.g. core.md:603 `(n.d: < 5)` beside
  core.md:601 `(n.d: <5)`; core.md:3050 `(n: < 5)`; library.md:532 `>= 5`); whole base files: core.md 483 unspaced vs 93
  spaced, library.md 27 vs 4, parked.md 0 vs 2.
- The summary and `[core/operators/precedence]` row 3 ("prefix `!`, `~`, `^`, `!^`, `@`, `$`, `< <= > >=` | prefix, on
  ONE atom") never say a blank between a prefix and its atom is layout; core.md:2821-2822 says the opposite for
  postfix marks ("a blank before a postfix mark (`x+ ?`, `x {2}`) is a compile error").
- Severity: nit. PROPOSED: DOC (one sentence: blanks after a prefix mark are layout; or normalise the 99 spans).

### EXAMPLES-6 — CONFIRMED — doc — a mode line binds its array with the dropped `[ , ]` constructor, written half in prose
- Where: core.md:2455 (`[core/holes/class/lift-order]` area, a population line): "(`/${math.add(/[${c}]/, 1)}/`, c :=
  [`9`, `0`]: the alternation `[9] | [0]`, `(?:10|1)`)". The binding's value is printed `[`9`, `0`]`: square brackets
  outside the code span around two text spans. Every sibling binding writes the ruled constructor, e.g. core.md:2441
  "c := {"x", "y"}" and core.md:2276 "`math.add({2, 4}, {1, 10})`"; the summary core.md:3587 "`{}` the one
  constructor"; core.md:3253 "`[A, B]` is a compile error naming `{A, B}`".
- Why no check saw it: the brackets are prose, not inside a code span, so census.py (code spans only for the array
  kind, and that kind unclassified: EXAMPLES-2) and respell.py R8 (code spans) never read it.
- Answers: run (examples/runlines.py rows core.md:2455 and 2456, libpcre2: `(?:10|1)` and `(?:1|10)`, every answer as
  printed): the answers hold; only the spelling is old.
- Related, not programs: library.md:71, 75, 92 display an array VALUE as [`0`, `1`, .., `9`] (a result shown, like a
  FIND-ALL list); legal as display, but the same bracket the language now refuses as a constructor.
- Severity: doc. Effort: trivial. PROPOSED: FIX-NOW (`c := {"9", "0"}` in one span). General form: a binding printed in
  a mode line's tail is a program; it must be inside one code span so the census and the respell can read it.

## PROBED-AND-HELD

- POPULATION: examples/pop.py lists every line R/subject/fold.diff's base-file hunks add (git diff -U0 baf904335
  c491d5601 in R/tree) carrying WHOLE/SEARCHED/FIND-ALL: 350 mode lines (core.md 287, library.md 58, parked.md 5;
  examples/pop.tsv); examples/spans.py splits them into 857 program spans (subject spans dropped by respell.py's own
  is_subject rule; examples/progs.tsv). Coverage: (a) all 857 spans token-scanned; (b) 121 lines run (below).
- (a) LEGALITY, mechanical (examples/scan.py, rx text and strings masked, holes scanned): 0 spans with a hole outside
  rx text, `==`, an `@effect`, binary `+ - * %`, `SEQ`, `peek`, a camelCase call, `..` as an operator (the 4 hits are
  rx-text elisions `(?:0|1|..|17|18)` in prose), an old name (`strlen sorted distinct between occurs prefix_in suffix_in
  slice_in startsWith endsWith upperStart lengthSorted`), a bare `rx` parameter, `(N:` a bare group number, a `name=`
  symbol, a bare `x = A` or `(x = A)` label, or an `[a, b]` array inside a code span. Call names (41 distinct): every
  provided name has its library heading (`enumerate`, `math.add`/`math.sub` homed at lib/builtin/enumerate and
  core/values/arithmetic); the rest are macros the line itself defines. Every summary sentence is obeyed by at least one
  printed program (`;` statements core.md:3209; `#` 7; `return(` 4; `assert.same` 3; `{*} := pcrec` 7; `{l := left,
  right} := X` 4; `$1`/`@1`; `{3,_}` `{_,5}` `{_}`; `/.../i`; `@h[k]` 27; `<-x` 17; `->x` 113; `?:`). Held except the
  findings EXAMPLES-2/3/5/6 (which sit outside the masked code spans or in the summary itself).
- (b) ANSWERS, run (examples/runlines.py + rows.py/rows2.py/rows3.py, libpcre2 10.46 via pcre2h, conditions as string
  callouts, arrays re-read from the stretch where the path is deterministic, the language's label as the last pass's own
  value; translation stated per row; `timeout 300 python3 -I`): `runlines: 121 lines run, 0 differ` (one translation of
  mine, library.md:160, first wrong: `pattern(x)` brings its group's own `(?i)`, a `fixed` edge the hole's `(?-i)` cannot
  reach; corrected, as printed). Of these: all 33 tip mode lines that differ from re-running respell.py's rules in memory
  on the branch point 9fb6eec59 (examples/rerespell.py -> rerespell.tsv: the hand folds; 32 hold, 1 is EXAMPLES-1); the
  6 phase-1 meaning lines (core.md:39, 2383, 2623, 2624, 2625; library.md:159) plus 2621/2622; and sampled respell
  lines in EVERY section of core.md and library.md that has population lines (Principles 2, Model 2, Patterns 4, Labels
  9 incl. loops/arrays/index 1053 1063 1064 598 622 683 1416 1420 1682, Conditions 10 incl. joint and `?:`, Filters 3,
  Values 6, Arrays 11, Holes 17 incl. flags across a hole and `&`, Operators 15, Modules 1; library Conventions 2,
  Built-in 6, Modifiers 2, Control 3, Search 4, Sets 4, Counting 4, Strings 4, Records 3, rx parts 3, Structural 2,
  JSON 4). Minimum witness length reached: 1 character (`5`, `x`); find-all subjects up to 71 characters (core.md:3070).
- answers_decl.tsv's moved rows: "An exact count" (core.md:3196, `{0,}`), "An element with no label" (3267),
  "The width unspecified" (library.md:314, the padded_to body with n = `_` gives `\d|0*\d`: checked against the body at
  library.md:299, not only the printed "as"), "One alternative labelled" (2838): all hold.
- The empty-loop drill: libpcre2 at a second position (`y(?:(?<h>\d)?)*x`) and loop minima `{2,}`, `{3,}`, `{2}`, `+`,
  `(?:(?<h>\d)?|z)*` (14 runs, examples/loopdrill.py): PCRE's capture keeps the last digit through the trailing empty
  pass in every one (python `re` 3.14 agrees on three); so the printed line is consistently the CAPTURE answer, which
  is EXAMPLES-1's point, not a position- or minimum-dependent accident.
- Case marks (examples/markdrill.py, python `re` over U+0000..U+21FF): 11 spellings of the right-hand atom of
  "Either side fixed": `.`, `[\s\S]`, `(?s:.)`, `[bB]`, `\w`, `[^\n]` all `free`, widened {ab, aB}; `b`, `[b]`, `\x62`,
  `[a-z]`, `[a-zA-Z]` (Unicode folding) all `fixed`, widened {ab}: equal sets, equal marks, equal answers, as
  core.md:2585-2588 states; the printed "Its own flag survives", "Either side fixed", "Its class free" re-run by the
  brute-force widening (examples/rows3.py chkmark): as printed.
- Plants: predfold1201 s1-s4 each reverse a meaning (flags of the library side, the two case-mark rows, the `(?i:...)`)
  and fire exactly their row (predfold1201_sabotage.out): held. Re-run here, light: `predrespell1201_model: 5 checks, 0
  failed`, `predfold1201_model: 3 checks, 0 failed` (the evidence agrees with itself; EXAMPLES-1/4 are about what it
  measures).
- The math lifts (core.md:2304-2312, library.md:83): re-derived by my own enumerator (PCRE priority order, lazy one
  fewer, canonical operands only, first occurrence kept): `math.add(/\d{1,2}?/, 1)` begins 1, 2, 11, 12, as printed;
  all eight lines' answers as printed.

CRITIC COMPLETE examples
