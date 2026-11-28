# CRITIC GENERAL: r115 predfold1131

## Findings

### GENERAL-1 — the gate-beside-direct family is now split by operator (`SEQ` legal, `|` error), and the optional and `&` fall between the two wordings
CONFIRMED (two wordings, two answers on one constructed program; run). Severity: design. Effort: one owner question
(or one manager reading, marked) plus one sentence; blast radius: 4 sites (core.md:520 headline, :527 body-own-name
quote, :530 "Nothing skipped", :533-537 the branch bullet; grep `gate-beside-direct` in after/core.md: 4 lines).
- The statements. core.md:520 (one-path headline): "a gate is never skipped; a full path is always legal." core.md:527
  (body-own-name, ruled): "a path that skips nothing is always legal and reads the label directly under its last
  step". core.md:530: "a target directly under the step is read and those reached by a skip beside it are not
  counted ... and a gated target beside it too, his words: "gate-beside-direct: legal"". core.md:533-535: "A gate
  beside a direct target in another branch of `|` ... a gate is never skipped, also in the branch where nothing else
  of that name is visible: over `[n = (P | /a(?<d>\d)/)]`, `n.d` is a compile error naming `n.P.d`."
- They no longer AGREE. In `[n = (P | /a(?<d>\d)/)]`, `n.d` IS a full path to the literal's `d` (n over a
  parenthesised composition, text in place; nothing skipped), so :520 and :527 say "always legal"; the ruling says
  error. The ruling is RULED (gate-beside-direct-branch) and wins; but the headline and the body-own-name paragraph
  still say "always" with no pointer to the new exception. The general rule the two rulings actually instance is a
  PER-MATCH one: "a read is legal only if, in every match, the setting it reads is reached without passing a gate"
  (SEQ: the direct `d` is set whenever the gated one is, so the gated one is never the only one; `|`: in the P branch
  the gated one is the only one).
- Where the two wordings part (constructed, not printed): an OPTIONAL beside a gate,
  `[n = (P SEQ (/,(?<d>\d)/)?)] & (n.d: <5)`, P := `/(?<d>\d)/`. By :530's sequence wording ("a gated target beside it
  too ... not counted") it is LEGAL, reading the optional's `d` (unset when not taken: an unset read fails,
  core.md:2397). By :533's reason ("also in the branch where nothing else of that name is visible"; an optional is
  `(X|)`) it is the gate's ERROR naming `n.P.d`. The legal reading's answers, run (GENERAL/probes.py, python3 -I `re`,
  `(?P<p>\d)(?:,(?P<d>[0-4]))`): WHOLE `3` FAILS, `7,3` HOLDS, `3,7` FAILS / SEARCHED `3 7,7 7,3` `7,3`@6 / FIND-ALL
  `3 7,3 1,2 9` [`7,3`@2, `1,2`@6] (min witness 3 chars). Neither reading is printed; one-path's own "Optionals (a
  reading, not run)" bullet (core.md:541) does not reach it.
- A second part-way case, `&`: `[n = (P & /\d(?<d>\d)/)] & (n.d: <5)`, P := `/(?<d>\d)\d/`. body-own-name: legal, the
  direct `d` (run: WHOLE `73` HOLDS, `37` FAILS / SEARCHED `37 73` `73`@3 / FIND-ALL `73 37 14` [`73`@0, `14`@6]);
  one-path :528 "across `&` the ambiguous reference" and reading (a) of core_details.md:727 ("a gate ... leaves them
  visible and counted"): an error. The gated reading would answer WHOLE `73` FAILS, `37` HOLDS (probes2.py), so a
  wrong pick changes answers, not only legality.
- Proposed single sentence, home core/labels/rule/gates (the gate rule's own piece, not one-path): "A read never
  reaches a setting by passing a gate: where, in some match, the only setting of the name in view lies behind a gate
  (another branch of `|`, an optional not taken), the read is the gate's compile error; where a direct setting is
  always beside it (a sequence), the direct one is read." one-path :520 becomes "a full path is legal unless a gate
  rule refuses it (core/labels/rule/gates)"; :530 and :533 become pointers to it. The optional and `&` cases are an
  owner question (slug suggestion: gate-beside-optional) or a marked reading; I lean to the per-match sentence (it is
  his "Skipping labels is about efficiency in total clarity" and the lean "The gate rule then has no exception").

### GENERAL-2 — "placed twice" counted two ways: in the caller's text (`pair(A)` once) and where the label is set (`pair(A)` twice); the warning and the index part on it
CONFIRMED (two quoted statements of one fact in two different words; the answers they print agree, the warning's
scope and the index do not). Severity: design (the warning's reach, ruled to exist) / doc. Effort: one sentence plus
three pointers; blast radius: core.md:1326, :1339, :1389, :1435, :1321-1325, :2721-2723 (6 sites).
- The statements. core.md:1326 (binding-prefix, a reading): ""Placed more than once" is counted in the TEXT of the
  definition the reference is written in, before macros expand: `pair(A)` writes A once, `/${A},${A}/` twice";
  core.md:1339 repeats it ("`pair(A) & (A.d: <5)` writes it once"). core.md:1389 (call-prefix) prints the same
  program `pair(A) & (A.d: <5)` under the title "Used twice alone, the last mention". core.md:1435 (argument-default):
  "Placed twice ... the caller's shorthand label is set at every spot ... the last mention in a sequence".
  core.md:2721 (symbol): "One call placing it twice ... follow the rules for a label mentioned twice: the plain read
  the last mention". His principle (caller-reads-placed-part, quoted core.md:1532): "Labels are to placements": the
  caller's name follows the argument to its placement in the body, so `pair(A)` is TWO placements of `A`'s label.
- Do they agree? On the printed answer, yes: both read the last (run, probes.py: `pair(A) & (A.d: <5)` WHOLE `7,3`
  HOLDS, `3,7` FAILS / SEARCHED `3,7 7,3` `7,3`@4 / FIND-ALL `7,3 3,7 1,2` [`7,3`@0, `1,2`@8], as core.md:1389
  prints; the first-setting reading would answer `7,3` FAILS, `3,7` HOLDS). They part on:
  (1) the last-placement warning (ruled to exist, core.md:1321: "a plain read after two or more placements of one
  name, reaching only the last"): by :1326's count `pair(A) & (A.d: <5)` has ONE placement and draws no warning,
  though the read reaches only the second of two settings, the exact surprise the warning is for; by :1435/:1532 it
  has two and warns. The same for a symbol a body places twice (`D(l=) := /(?<:${l}>\d),(?<:${l}>\d)/`,
  `D(x=) & (x: 5)`): `x=` is written once in the caller's text.
  (2) the index and the group question through the prefix (`A.d[2]`, `some(@A.d, ..)`) over `pair(A)`: "in text
  order across sequenced uses" (core.md:1328) over one text use is one setting or two by the count chosen.
- Proposed single sentence, home core/labels/paths/binding-prefix (the "last placement" family's home): "A name's
  placements are its label's SETTINGS, counted where the label is set, after an argument follows to its placement in
  a body (his "labels are to placements"); a plain read reaches the last setting written before it, a group question
  every setting, the index in order; the warning counts the same settings." :1326/:1339 become "counted where set:
  `pair(A)` places A twice"; :1389's title stands; :1435, :2721 and reference-call :2879 become pointers. If the
  manager keeps the text count, the warning's scope must say so in words (the record leaves "how it is turned on"
  and its coverage open, last-placement-warning: "NOT ruled").

### GENERAL-3 — "one level, a name on each side" is stated nine times in four wordings; one sentence and one home would replace them
CONFIRMED as a duplication (quoted); the copies AGREE on every printed program I derived (see PROBED-AND-HELD), but
one wording ("a name on each side", singular) is narrower than the symbol's ("one label with two names") and is
falsified by a constructed in-force program (below). Severity: maintenance (design for the singular wording). Effort:
one sentence in one home, eight pointers; blast radius: grep `argument-level-names` in after/core.md: 26 lines, of
which 9 restate the rule rather than cite it.
- The copies (after/core.md): :482 gates headline ("named by the label written on it, else by its own name");
  :500-503 ("sets that level's name and never adds a level ... one crossing, a name on each side; to send a level,
  use a binding"); :721-724 argument-place ("ONE level with a name on each side ... the body's name (its label, else
  the parameter's) ... the caller's (its label on the argument, else the binding's name)"); :572-574 stacked-chain
  ("names the place's one level in Y's own text only and is no step through the call"); :776-779 caller-label;
  :1436 argument-default; :1462-1463 shorthand-outside; :877 the kinds row; :2708 symbol ("one label with two names:
  `a` inside the body, the caller's `x` (or none, `_=`) outside"); :2844 reference ("the paths follow
  argument-level-names, the name the body's for the caller's level (a reading)"); :677 group-over-hole ("`/(?<g>${A})x/`
  is `[g = A]` for paths (label-names-gate 2)").
- The ONE rule they instance: "Every crossing between two texts is ONE level. Each text that touches it names it once
  by its own means (a label it writes directly on the crossing, else the default name: the binding's or macro's name,
  the parameter's name inside the body, the sender's name for a symbol, the caller's label for a reference); every
  such name opens that same level and none is a step under another. Only a label over text in place adds a level."
  It covers the placed argument (body `p` / caller `a` or `A`), the symbol (body `a` / caller `x`), the label
  reference (body `date` / caller `d` or the automatic `isodate`), `[a = A]` and the group exactly around a hole
  (one text naming A's use), and it predicts the parked chain (one text, two names: GENERAL-4).
- The singular wording breaks on an IN-FORCE program: W(l=, v) := `/<${[l = v]}>/` (printed core.md:2788), called
  `W(x=, A)`. The symbol `l` is written directly on the placed parameter, so the place's one level has, on the
  caller's side, TWO names: the symbol's `x` (symbol-two-names) and the shorthand `A` (shorthand-is-callers: "whatever
  B's body does with the spot"). :723's "the caller's (its label on the argument, else the binding's name)" names one;
  :2708 another. `x.h` and `A.h` both read A's `h` (run, probes.py `<(?P<h>[0-4])>`: WHOLE `<3>` HOLDS, `<7>` FAILS /
  SEARCHED `<7> <3>` `<3>`@4 / FIND-ALL `<3> <7> <4>` [`<3>`@0, `<4>`@8]); `x.A.h` and `A.x.h` are errors under "never
  adds a level". No sentence states `A.h` legal beside a sent `x` (condition 4, core.md:436, "counts only labels made in
  the text that writes the shorthand": `x` is named by the caller's text but set by the body's, so it reads either
  way): a reading to print, one line.
- Proposed home: core/labels/rule/gates (it already owns "named by the label written on it, else by its own name"),
  as a fourth numbered sentence beside label-names-gate 2. Each copy becomes a pointer: argument-place :721-724 "the
  place's two sides: core/labels/rule/gates"; :2708 "a symbol is that rule's case where the body sets the label";
  :2844 "a reference is its case where the caller set it"; :677 "the group is the label written on the crossing"; the
  kinds row :877 keeps its cell text but cites the rule, not the slug list.

### GENERAL-4 — the parked chain's meaning ("one level, two names, no `a.b.h`") is already in force across texts; its trigger as worded is already met
CONFIRMED (quoted; the in-force case is GENERAL-3's `W(x=, A)`). Severity: design (a parked trigger that cannot tell
"met" from "not met"). Effort: re-word one trigger line; blast radius: parked.md:490, core.md:561 `see:`.
- parked.md:490: "Trigger: his words, "Drop chain until we find a use case": a program that needs one level under two
  names." But one level under two names is what argument-level-names (`B([a = A])`: `p` and `a`), symbol-two-names
  (`a` and `x`) and the reference (`date` and `d`) already give, and `W(x=, A)` gives two names on ONE side. What the
  chain adds, and what alone stays parked, is two names written by ONE text on one level (`[a = b = A]`).
- His ruled words (chain-setting: "yes that's exactly it"; dropped by symbol-two-names "until we find a use case") do
  not contradict this: the dropped thing is the SPELLING and its same-text meaning; the rule it would use is GENERAL-3's.
- Proposed trigger: "a program whose OWN text needs two names for one level (two exports of one part under two names,
  or one name kept private beside a public one) that a binding (`X := [b = A]`, `[a = X]`, two levels) cannot
  give". Unlock with it: under GENERAL-3's sentence the chain needs no new rule, only the spelling ("every such name
  opens that same level"), so its build cost is a parser item, and his `z.x` statement ("has two paths but its
  unambiguous") follows from "none is a step under another" without a one-path amendment.

### GENERAL-5 — the group exactly around a hole is stated as "the row of a written label on a use"; the general form is "`(?<g>${X})` is `[g = X]`", which the library's `hit` already needs
CONFIRMED (two wordings; they part when the hole holds a label or a list, a shape the library prints). Severity: doc.
Effort: one sentence, one cell; blast radius: core.md:665, :677, :879; core_details.md:901.
- core.md:677: "So `/(?<g>${A})x/` is `[g = A]` for paths (label-names-gate 2)"; core.md:879 (kinds): "a named group
  exactly around a hole `(?<g>${A})` | the row of a written label on a use (group-over-hole) | as that row ...".
  core_details.md:901 (a reading, for the library's `(?<:hit>${[(=) = r]})`): "`hit` is the label on that use,
  `[hit = [(=) = r]]`, read as `[hit = r]`".
- They part on `(?<g>${[a = A]})`: by :879 g is "a written label on a use" (A's use, already named `a`: two names
  of one level, the parked chain's meaning, `g.h` legal); by :901's derivation it is `[g = [a = A]]`, two ordered
  levels (stacked-chain: `g.h` skips the gate `a`, an error; `g.a.h` legal). No printed program has the shape; the
  library's list form is the same question one step over (list-over-label rules it there).
- Proposed sentence, home core/labels/rule/group-node: "A named group whose content is one hole alone (parentheses
  aside) is the part label over the hole's content, `(?<g>${X})` as `[g = X]`; its row is the row of `[g = X]` for
  that X." :879's cell becomes "the row of `[g = X]` (a label on a use where X is a use; over a label or a list,
  core/labels/rule/stacked-chain, core/labels/rule/list-over-label)". This keeps the chain parked (GENERAL-4) and
  makes :901 a consequence instead of a separate reading.

### GENERAL-6 — "the last placement" is one rule stated at seven homes in four wordings; his principle names its one sentence
CONFIRMED as a duplication; the copies AGREE on every case I constructed (PROBED-AND-HELD), the counting question
aside (GENERAL-2). Severity: maintenance. Effort: one sentence, six pointers; blast radius: 7 pieces.
- The copies (after/core.md): :1313 binding-prefix ("a plain read through a name placed twice reads the last
  placement before it"); :1317 line 2 ("reaches the last placement written before the read, exactly as an explicit
  label mentioned twice does"); :1035 flow ("one label, the last mention, which is not always the last match");
  :528/:531 one-path, same-path-last ("one full path reached twice reads its last mention"); :1435 argument-default
  ("the last mention in a sequence, the branch taken, across `&` the ambiguous reference"); :2719-2723 symbol ("reads
  the last, as with any label set twice"); :2876-2880 reference-call ("reads the last placement written before the
  call, as a plain read does"); :2845-2846 reference ("a plain read of a label set twice reads the last
  (reference-placed-twice)"); :1512 one-use-read; :2926 label-forward ("several times in sequence, the last
  mention").
- Four wordings: "last placement written before the read", "last mention", "the last placement before the call",
  "reads the last". I tested where they could part: a read written BETWEEN two settings (binding-prefix line 2/3 and
  pass-start-read: the first; reference-call: "before the call", the first; symbol's "reads the last": silent on
  position, read by the general one) and an optional second setting (:1346 "the last placement written, unset where
  the optional is not taken", flow's "not always the last match"): no printed answer differs; "reads the last" at
  :2720 is the only copy without "written before the read", harmless only because every printed symbol read is a
  final filter.
- His principle is the sentence (reference-placed-twice, quoted core.md:2877): "one rule for a read whichever way it
  is spelled". Proposed, home core/labels/flow (the label-flow piece; binding-prefix keeps the prefix's own facts):
  "Every plain read of a name, bare, through a prefix, through a skip that reaches one full path twice, by a symbol's
  sent name or by a reference argument, reads the setting written last before the read, unset where that setting's
  branch or optional was not taken; a group question reads every setting in order; across `&` a plain read is the
  ambiguous reference." The seven copies keep their printed lines and replace their sentence with "the last setting
  (core/labels/flow)". The warning (last-placement-warning) then sits on the same sentence, and his open "same warning
  for a label mentioned twice" (manager's reading) needs no separate scope.

### GENERAL-7 — UNLOCKS of the general forms, each with its trigger (no schedule)
Severity: design (proposals). Effort: per item, below; each is a re-wording of a parked entry, not a build.
- (a) The parked array argument `B(@x)` (parked.md:499) is SUBSUMED by GENERAL-3 plus argument-kinds line 8 ("`$` and
  `@` are uses, not kinds"): a reference `=x` is the caller's level under the body's name and `@x` reads every
  setting visible at the call (core.md:2845, run at core.md:2864). What `B(@x)` adds is only an array that is NOT a
  label's settings (a computed or lifted array, core/arrays/lift). Proposed trigger, replacing "an array it cannot
  get through a reference": "a user macro that must receive a computed array (a lift's result, a tuple of values),
  not the settings of a label the caller placed". Unlock: the parked entry can say "a reference already carries a
  label's array" and drop item 3's separate kind.
- (b) The parked path-implicit-name (parked.md:472; caller-reads-placed-part line 3) is GENERAL-3's default-name
  clause with one more row: a placed path's default name is the path (part-of-argument line 5, "The placement is a
  gate like any other"). Under the one sentence it needs no new rule, only the row; "relaxing later changes no
  answer" (his lean) holds by construction. Its trigger (parked.md:474) is already a use case; keep it, and add the
  measurement that would show it: the count of printed or library bodies that write `[y = date.year]` only to give a
  placed part a name (today: the one example, core.md:1543).
- (c) Omitted symbol arguments (core.md:2729, "it waits for the rule on omitted arguments"): under GENERAL-3 an
  omitted symbol is the level with no caller-side name, the same as `_=` (core.md:2765, "the label is set for nobody
  outside the body"), so its meaning is fixed now and only the CALL FORM waits. Trigger: parked/ideas/empty-argument's
  own ("the first macro whose callers mostly leave one position unused"), or the first library macro with a symbol
  most callers decline; the rule then is "an omitted symbol is `_=`", one line, no answer moves.
- (d) The chain `[a = b = A]` (parked.md:488): GENERAL-4.

## PROBED-AND-HELD

- Family "one level, a name on each side" (GENERAL-3): hand-derived from the ruled sentence ("sets that level's name
  and never adds a level") 31 printed lines and checked each against its printed legality: core.md:513-517 (5),
  :733-735 (3), :789-797 (7 of which 5 errors), :1449-1452 (4), :1469-1474 (4), :586-593 (8): all AGREE with the rule.
  The manager's readings `M([x = [date = isodate]])` -> `rx.date.year` and `B([f = /(?<d>\d)/])` -> `B.p.d`
  (core_details.md:694-695) agree with GENERAL-3's sentence (the label on the WHOLE argument names the place).
- sent-over-body-label (core.md:849-856) under symbol-two-names and argument-level-names: `l` over `[p = v]` is a
  label over text in place, `p` the gate; `x.h` an error, `x.p.h` legal: AGREES with the general rule (no finding).
- Group-over-hole vs `[g = A]`: core.md:692-696 (5 lines) agree with label-names-gate 2; the "more than the hole"
  pair (695-696) agrees with "only a label over text in place adds a level".
- Reference as one level (core.md:2861-2865, 5 lines): `date` the body's name, `d`/`isodate` the caller's; agree.
- Symbol (core.md:2733-2742, 10 lines): the body's `a` and caller's `x` one label; "Two symbols sent one name" (2736:
  body `a` the first, caller `x` the last) agrees with GENERAL-6's sentence; across `&` the ambiguous reference agrees.
- Last-placement family (GENERAL-6): constructed a read between two settings and an optional second setting against
  all four wordings; no answer differs. Printed lines checked by hand: core.md:1340-1346 (7), :1389, :1393-1395 (3),
  :2737-2740 (4), :2899: agree. pair(A) run (probes.py) equals core.md:1389.
- Gate rule: gate-beside-direct-branch removed the `|` exception as asked; the export-list remedy line core.md:556
  agrees with list-over-label (a list is no step). The SEQ case (core.md:554) stays legal by gate-beside-direct; the
  only open seam is GENERAL-1's optional / `&`.
- Library `hit` (`(?<:hit>${[(=) = r]})`): agrees with GENERAL-5's general sentence via list-over-label.
- Probes run: probes.py (4 programs), probes2.py (2); python3 -I `re`; minimum witness length 3 characters (the
  optional and pair cases), 2 for `&`, 3 for `<3>`.

CRITIC COMPLETE
