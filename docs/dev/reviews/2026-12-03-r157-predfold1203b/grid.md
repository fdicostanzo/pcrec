# CRITIC GRID: predfold1203b (r157)

## Findings

### GRID-1 — The symbol's own setting in its body: no-shadowing's ruled letter makes it the error, and the only written exemption doesn't cover no-shadowing (about 20 printed legal lines depend on it)
CONFIRMED (sentences). Severity: design (an answer is at risk: every printed symbol line whose body writes `[a = …]` under its own `->a`). Effort: one sentence plus a NAMEGRID row. Blast radius: core/operators/bindings, label-variables, label-needs-mark, and about 20 printed lines in core.md.
- [core/operators/bindings] (RULED, no-shadowing): "in any scope a binding, a parameter (`->a`, `<-r` too) or a label may not reuse a name in scope where it is written (a program binding, a macro's name, a `{*}` name, an enclosing parameter)".
- [core/operators/bindings/label-variables] (new bullet): "A symbol is a parameter: `->a` may not reuse a name in scope where its definition is written".
- So in `S(->a) := [a = /\d/] & (a: < 5)` the label `[a = …]` is a label written where the enclosing parameter `a` is in scope. By the letter it is the no-shadowing error.
- The only exemption is at [core/operators/bindings/label-needs-mark] (a reading): "a symbol `->l` is the label the body sets, not a binding there, so neither rule reaches it". "Neither rule" means label-needs-mark and one-label-rule. [label-variables] has the same scope: "one-label-rule and one-kind-per-name do not reach the body's own setting of it". No sentence exempts it from no-shadowing, whose outer-name list names "an enclosing parameter" and not "a binding".
- Printed legal lines that depend on the exemption (grep `->(\w+)… := `…[\1 =|(?<:?\1>` over core.md, answer lines): 20, including core.md:762, 1019, 1396, 3093, 3094, 3096, 3126, 3142-3145, 3173-3177, 3192, 3195, 3197, 3287, 3306. I ran two with python3 -I re and both equal the printed answers:
  - "Read by its body and by the caller": `(?P<a>\d)` with a<5 and a=3 gives WHOLE `3` HOLDS, `4` FAILS, `7` FAILS / SEARCHED `3`@4 / FIND-ALL [`3`@0, `3`@6].
  - "Two symbols sent one name": [`3,5`@0, `4,5`@8].
- The model decides this cell without a sentence. NAMEGRID1203B (B), row "a label" x column "an enclosing parameter", says "compile error: label-needs-mark (one-label-rule's row), a symbol's `->n` excepted" and cites NEEDMARK (label-needs-mark). That sentence exempts the symbol from itself only.
- Fix shape: one clause in the no-shadowing bullet: "a symbol's own setting in its body is the parameter, not a reuse" (a reading to tell), plus a grid row that cites it.

### GRID-2 — A label written under one last name at two paths in one definition: no sentence decides it, and the model counts it as "one label set twice"
CONFIRMED (no deciding sentence). Severity: design (printed legal answers depend on it). Effort: one sentence. Blast radius: core/labels (one-rule, flow, paths) and the six printed lines below.
- Cell: a label written (`[m = /(?<v>\d)/]`) x a label with the same last name already set in the same definition at another path (`[y = /(?<v>\d)/]`).
- [core/operators/bindings] (RULED): "a label may not reuse a name in scope where it is written". The exemption: "one label set twice … are no reuse". The record's asked text: "Setting one label twice stays legal (one label, two settings, not shadowing)".
- `ymd.y.v` and `ymd.m.v` are not one label. The documents call them "two full paths, a compile error naming both" on a bare read (core/labels/rule, same-path-last). So "one label set twice" does not reach the cell.
- Whether a label set elsewhere in the definition is "a name in scope" for no-shadowing is stated nowhere. The parenthetical outer-name list (program binding, macro's name, `{*}` name, enclosing parameter) omits labels. Yet the exemption's own existence implies labels are in scope, and one-kind-per-name treats a set label as being in scope.
- Printed legal lines in this cell (grep, core.md answer lines with `[p = /(?<n>…)/] … [q = /(?<n>…)/]`): 1291 "Across `|`", 1293 "Across a sequence, the full path", 1294 "Through a part label inside the binding", 485, 686, 3034. I ran two with python3 -I re and both equal the printed answers:
  - 1293: `(?P<yv>\d)-(?P<mv>\d)`, mv<5 gives WHOLE `7-3` HOLDS, `3-7` FAILS / SEARCHED `7-3`@4 / FIND-ALL [`7-3`@0, `1-2`@8].
  - 1291: [`3`@0, `a4`@5].
- The same open question applies to a label beside a same-named label set inside a placed binding (`isodate .. [year = …]`).
- The model calls the cell decided. NAMEGRID1203B (B), "a label" x "a label n set in scope", says "legal: one label set twice (part A)" and cites DEC_TWICE. Part A only runs one name at ONE path (`[x = …] .. [x = …]`).
- Fix shape: "labels are names in scope only by full path: two labels with one last name under different parents are two labels, neither a reuse (their bare read is same-path-last's error)" (a reading to tell).

### GRID-3 — Whether a binding's own name is in scope in its own body: three sentences, three answers (the self-reference cell)
CONFIRMED (sentences collide). Severity: design/doc (no printed answer; the cell is parked behind binding-own-name). Effort: restate one reading. Blast radius: core/operators/statements, lib/builtin/pattern (base and details), core/operators/bindings.
- (1) [core/operators/statements] (the manager's reading, a base sentence since r152 A4 (b)): "A program's bindings are its namespace: each is in scope over the whole program, before its own line as after". Its own body is in the whole program, so the name is in scope there for every purpose, resolution included. `A := "a" .. A? .. "b"` then resolves `A` to itself.
- (2) [lib/builtin/pattern] details, binding-names-own-group reading 1 (marked SUPPORTED): "the binding's own name is in scope in its body for name clashes ONLY; what a self-reference MEANS stays binding-own-name (under construction)". "Only" takes resolution away. A bare `A` in its own body would then be an undeclared name, which is "a compile error with a suggestion" ([core/operators/statements]).
- (3) [lib/builtin/pattern] base: "a binding naming itself (`A := "a" .. A? .. "b"`) is not stated (binding-own-name, to ask when recursion's meaning is built)". "Not stated" means UNDECIDED, which is not the same as reading (2)'s "under construction" (a decided diagnostic, core/diagnostics/under-construction).
- The model sides with (2). NAMEGRID1203B (B), "a binding" x "n used in its own body", says "a self-reference (a use): binding-own-name, UNDER CONSTRUCTION". Row (2)'s scope split is applied to no other kind (a hole binding or a macro name).
- The ruled title is only "a binding's own name is in scope in its body for name clashes" (no "only"). Reading (1) alone would already have decided the r152 A6 cell, yet r152 marked that cell UNDECIDED. So the round treated "throughout" as not reaching the own body.
- Fix shape: either drop "only", keeping binding-own-name as the open MEANING of a resolved self-reference, or qualify statements' "throughout" with "its own body for clashes only". Say "not stated" in every place. Note that the r157 brief, the record entry and the details all say "under construction".

### GRID-4 — The name grid from the text, compared with NAMEGRID1203B (B)/(A2): 5 cells undecided, 4 that the model decides without a sentence, 5 decided cells the model lacks
CONFIRMED (the grid, by sentences). Severity: doc/design (the cell lists feed GRID-1..3). Effort: about 6 grid rows. Blast radius: predfold1203b_model.py NAMEGRID1203B and its successor.

**Sentence keys:**

| key | where | what it says | status |
|---|---|---|---|
| NOSH | [core/operators/bindings] | the no-shadowing bullet | RULED |
| THRU | [core/operators/statements] | "each is in scope over the whole program, before its own line as after, a `{*} := sys.import(…)` name included" | reading |
| HOLE | [core/operators/statements] | "a hole's own binding is in scope inside its hole only" | reading |
| SPR | [core/modules/default-set] | a program's binding or parameter named like a name `{*}` brings is a compile error | RULED; `pcrec` alike is a reading |
| TWOSP | [core/modules/all-symbols] | two spreads | — |
| OUT | [core/operators/bindings] | "A callee's parameters and a named argument's name … are not in the caller's scope" | — |
| TWICE | [core/operators/bindings] | "one label set twice … no reuse" | — |
| OWN | [core/operators/bindings] + [lib/builtin/pattern] | a binding's own name in its body, for clashes | RULED |
| OLR | [core/operators/statements], [lib/builtin/pattern] | one-label-rule | RULED; `(?<:x>…)` is a reading |
| OKN | — | one-kind-per-name | RULED |
| LNM | [core/operators/bindings/label-needs-mark] | label under a parameter's name needs the mark | RULED |
| SYM | [core/operators/bindings/label-variables] | `->a` may not reuse | RULED |
| REFSET | [core/operators/bindings/reference] | "A body that places or sets the reference is a compile error" | — |
| REC | [lib/builtin/pattern] | own-name recursion UNDER CONSTRUCTION; "a recursive macro's own name … no reuse" | reading |
| BON | [lib/builtin/pattern] | binding-own-name "not stated" | — |

**Columns (the outer name):**
- a: a program binding on a line before
- b: a program binding on a line after
- c: a macro's name
- d: a `{*}` name
- e: a named-import name `{n} := pcrec`
- f: `pcrec`
- g: an enclosing parameter
- h: the same label (one path) set again
- i: a label with the same last name at another path, same definition
- j: a callee's parameter or named argument
- k: its own name in its body
- l: a binding in a sibling hole

**Cells (E = error, L = legal, U = UNDECIDED, n/a = the construct cannot occur):**
- **Program binding `n :=`**
  - a, c: E (NOSH). b: E (NOSH + THRU).
  - d: E (SPR). e: E (NOSH; a binding list is a binding by the `:=` bullet, plus THRU). f: E (SPR, a reading).
  - g: n/a. h, i: E (OKN). j: L (OUT). l: n/a.
  - k, a label or group of its name: E (OWN).
  - k, a use (self-reference): **U** (GRID-3).
- **Macro name `n(p) :=`**
  - a-f: as for a program binding.
  - k, a label: E (OWN, via the name-kind table "binding | a macro's name").
  - k, a recursive use: REC (reading, no reuse; under construction).
- **Unmarked parameter `f(n)`** (the parameter with a default `f(n := …)` is the same in every cell)
  - a: E (NOSH, the printed line "A parameter reusing a binding"). b: E (NOSH + THRU).
  - c: E. Its own macro `f(f)` is decided by THRU only: OWN says "in its body", and a head is not the body.
  - d: E (SPR). e: E. f: E (reading).
  - g: **U, the construct is undefined**: no nested definition is printed or stated (grep `\$\{\s*\w+\(…\)\s*:=` over the three base files: 0).
  - h, i: n/a at a head (no program-level labels).
  - j: L (OUT). k, the body sets label n: E (LNM).
- **Symbol `->n` in a head**
  - a-f: E (SYM). j: L.
  - k, the body's own `[n = …]`: **U** (GRID-1).
- **Reference `<-n`**
  - a-f: E (NOSH). j: L. k, the body sets n: E (REFSET).
- **A hole's own binding**
  - a, b, c, e: E (HOLE + THRU + NOSH). d: E (SPR). f: E (reading).
  - g: E (NOSH). h, i: E (OKN). j: L. k: E (OWN, "a binding", generic).
  - l: L (HOLE, "inside its hole only"). There is no printed line. A constructed run of `/${ x := /a/ ; x }-${ x := /b/ ; x }/` as `(?:a)-(?:b)` gives WHOLE `a-b` HOLDS, `a-a` FAILS / SEARCHED `x a-b` `a-b`@2 / FIND-ALL `a-b b-b a-b` [`a-b`@0, `a-b`@8].
  - A hole binding inside an enclosing hole that binds the same name: E. It is NOSH's "a name in scope"; the parenthetical list does not name it.
- **Binding-list or named-import name**: as for a program binding (`{year} := isodate` is itself a compile error for now).
- **Spread name (`{*} := X` brings n)**
  - a, b, c, e: E (SPR). d: E (TWOSP). f: reading.
  - h, i: E (OLR, clash-spread-names). j: L.
- **Part label `[n = …]`, named group `(?<n>…)`, label-only group `(?<:n>…)`** (the label-only group is OLR by a reading in every cell)
  - a, c, e: E (OLR). b: E (OLR + THRU). d: E (clash-spread-names).
  - f: **U by the letter**. OLR needs "a binding in scope", and `pcrec` is a binding only by inference from the name-kind table's "binding | a provided name".
  - g, unmarked: E (LNM). g, symbol: **U** (GRID-1). g, reference: E (REFSET).
  - h: L (TWICE, and the model's (A) runs). i: **U** (GRID-2). j: L (OUT, the printed "The caller's own label").
  - k: REC (under construction). Its hole form `[x = "a" .. /${x}/? .. "b"]` is printed UNDECIDED (known).
  - l: E (OKN, the ruled example).
- **The caller's `->x` at a call**: a-e: E (OLR, a reading). h: L ("Two symbols sent one name", run).

**Model vs text:**
- The model decides 4 cells that the text does not:
  - label x enclosing symbol: GRID-1.
  - label x label at another path: GRID-2.
  - binding x its own use: "UNDER CONSTRUCTION" against the base's "not stated" (GRID-3).
  - parameter x enclosing parameter: "compile error: no-shadowing (a nested definition's parameter over its enclosing one)" for a construct the documents do not have.
- The text decides 5 cells that the model lacks:
  - before vs after, by THRU. No cell cites THRU, and mutant N2, which reverses THRU, survives NAMEGRID.
  - a binding in a sibling hole: L.
  - a nested hole binding: E.
  - a named-import name: E.
  - the macro-name row, and the caller's `->x` over a binding.

### GRID-5 — NAMEGRID1203B (B) and (A2) cannot fail on any verdict: 10 of 15 mutants survived
CONFIRMED (run). Severity: maintenance (the evidence). Effort: pin the cell table as data and tie each verdict to a predicate over its sentence; pin the cell count. Blast radius: NAMEGRID1203B, and the two readings marked SUPPORTED "by the grid" (GRID-7).

**Setup:**
- A copy at /var/tmp/pcrec-pcrec/scratch/crit-predfold1203b/grid/mut/base.py, with HERE pointing at R/tree's evidence dir and two harness switches added:
  - ONLY=check names: run just those checks.
  - MUT_DOC: in-memory document plants.
- Driver: grid/mut/drive.py. Outputs: grid/mut/drive.out and m_<id>.out.
- The unmutated copy: 7 checks, 0 failed.

**How the arms are built:**
- Every (B) and (A2) cell's verdict is a string literal chosen by an if/elif chain in the model.
- The only thing the check compares against the documents is whether each cited deciding sentence's text is present in its piece, through S().
- The rest is the (A) runs and two printed lines.

**Survived (the check stays PASS):**
- N1, document: the outer-name list loses "an enclosing parameter".
- N2, document: statements' "in scope over the whole program, before its own line as after" becomes "from its own line on". No cell cites it.
- N5, document: core/operators/bindings' own-body sentence is negated to "is not in scope … is legal". NAMEGRID cites only lib/builtin/pattern's copy; BASE1203B catches it.
- N7, document: the sentence "A nested definition's parameter may reuse an enclosing parameter's name." is appended.
- N8, code: the (B) cell parameter x enclosing parameter is flipped to legal.
- N9, code: all 25 (A2) own-body cells are flipped to legal.
- N10, code: the (B) cell program binding x program binding is flipped to legal.
- N11, code: the deciding-sentence lookup always succeeds, together with plant N4 ("may not reuse" becomes "may reuse").
- N14, code: a WRITTEN row is dropped (the reference). The cell count drops 159 to 150, and nothing is pinned.
- N15, code: an OUTER column is dropped. Same result.

**Caught:**
- N3: the hole-scope sentence is changed. Caught as a missing substring.
- N4: "may reuse". Caught as a missing substring.
- N6: lib/builtin/pattern's own-group sentence says legal. Caught as a missing substring.
- N12: lookup always succeeds, with lane plant s6. Caught by (A) arm B.
- N13: arm A "twice" `$x` reads the first setting.

**What follows:** the (A) runs can fail; (B) and (A2), 105 of the 159 cells, fail only when a quoted fragment vanishes. A document change of MEANING that keeps the fragment (N1, N2, N7), or any verdict flip, moves nothing.

### GRID-6 — SWEEP1203B: four shapes the sweep cannot see, and the lane's one plant pins one arm of five
CONFIRMED (run; each plant is a printed answer line before core.md's first `###`, in s8's shape). Severity: maintenance (today no printed line is in these shapes, so no answer is missed now). Effort: four scanner cases plus four plants. Blast radius: SWEEP1203B and its successor.

**Plants the unmutated sweep catches:**
- W1: `pair(n)` parameter over binding `n`.
- W2: `x := [x = /\d/]`.
- W5: a defaulted parameter `f(n := /a/)` over `n`.
- W6: a reference `R(<-n)` over `n`.
- W7: a hole's binding over a program binding.
- W9: a symbol `->count` over a `{*}` name.
- W11: `yr := /(?<:yr>\d)/`.
- W12: `x := [ x= …]`.

**Plants it misses (all decided errors by the GRID-4 grid):**
- W3, a macro naming its own group: `year(p) := /(?<year>${p})/`. The own-group arm scans `binds` only, the `name :=` form, never DEF's `name(…) :=`.
- W4, one name bound twice in one program: `n := …`, `n := …`. `binds.setdefault` keeps the first, so a rebinding is never counted.
- W8, a hole's binding inside an enclosing hole that binds the same name: `/${ m := /a/ ; /${ m := /b/ ; m }/ }/`. Hole bindings are compared only against prog, FIRST and params, never against each other.
- W10, a named-import list name over a binding: `{n} := sys.import("lib")`, `n := …`. A `{…} :=` is never scanned.

**The arms against the lane's own plant:**
- W14-W18 are code mutants that each disable one arm: the `<-` parameter mark, the `(?<:x>)` own-group form, the own-group arm, the parameter arm, the hole arm.
- Each stays "caught" under s8 only because s8 plants a binding over `count`, a different arm. On the real documents each passes.
- So s8 pins the binding-over-`{*}` arm alone. W13 shows the mutant really hides a hit: the `<-` mark arm mutated, with my plant W6, stays PASS.

### GRID-7 — RETIRE1203B passes the very item it was built for when that item is unmarked, and misses synonyms; READINGS1203B's two "SUPPORTED by the grid" verdicts are circular
CONFIRMED (run). Severity: maintenance. Effort: small. Blast radius: RETIRE1203B and READINGS1203B, plus the two readings items' verdict words.

**RETIRE1203B:**
- R2 survives. With default-set's `[REVERSED 2026-12-03 by no-shadowing: …]` bracket removed, the item still carries its OLDER bracket "[its `pcrec.label.hidden` clause has NO CASE …; the shadow rule itself stands, no-shadowing pending]". That older bracket matches MARKS, so the unmarked reversal passes.
- READINGS1203B does catch R2, through its VERDICTS row. RETIRE's own arm cannot fail on the item that motivated it.
- Fix: require the mark to name no-shadowing, e.g. `(REVERSED|SUPERSEDED)[^\]]*no-shadowing`.
- Synonyms survive:
  - R1: default-set's bullet back to "hides it (the inner name winning)".
  - R4: a new readings item "a binding may shadow a provided name … the inner one hiding it — SUPPORTED".
  - R5: the base sentence "Inside a hole an inner binding overrides the outer one."
  - Neither "shadow" nor "may shadow", "overrides" nor "hiding it" is in OLDWORDS.
- Caught:
  - R3: the SUPERSEDED bracket dropped.
  - R6: MARKS without REVERSED, on the real documents. parked_details' namespace-node item is caught.
  - R7: OLDWORDS without "may be shadowed", under s3. s3 also plants "hides the outer".

**READINGS1203B:**
- It checks that each verdict string is present, not the ground behind it:
  - Q1: reading 2's ground "SUPPORTED by the documents" becomes "SUPPORTED by nothing". It survives.
  - Q3: one VERDICTS row is dropped together with its UNTESTED word in the document. It survives (11 rows, no pinned count; the detail still says "binding-names-own-group readings 1-3").
  - Q4 is caught.
- The two verdicts are circular:
  - [core/operators/bindings] details no-shadowing reading 2 is "SUPPORTED … (predfold1203b_model.py NAMEGRID1203B, the own-name rows)".
  - [lib/builtin/pattern] binding-names-own-group reading 1 is "SUPPORTED by … the grid (… 5 spellings x 5 read kinds, each the error …)".
  - Both rows are the model's hand-written verdict strings (GRID-5). Q2 flips all 25 (A2) cells to legal: NAMEGRID and READINGS both stay PASS.
  - The grid restates the reading; it cannot support it. The honest word is "SUPPORTED by the documents' words (no run)" for reading 2, and "by the record" for reading 1.

### GRID-8 — RENAME1203B: its population is rename.py's own list, and its run arm cannot fail on its own
CONFIRMED (run). Severity: maintenance (minor; the 47 renames themselves hold). Effort: small. Blast radius: RENAME1203B.
- N20 survives. Dropping a line from rename.py's LINES (the population is read from the script that made the edit) moves nothing, with no cross-count. Missing check: "every line differing cut to now that carries `ymd` is in LINES".
- N22 survives. A renamed prose line extended with a wrong claim ("`ymd.month` is a label.") passes through the `startswith(o)` fallback ("a line the fold later extended"). The fallback accepts any appended text on any of the 47 lines, not only the one line the fold extended (placed-part's line-3 bullet).
- N21 is caught: an answer altered on "ymd.year, from outside" (@24 to @25).
- N23 is caught: with the interpreter runs disabled, s7 is still caught. The catch comes from text equality: any answer change to a renamed line breaks "the cut's line with `ymd` for `date`" first.
- So the interpreter arm re-verifies the cut's answers and cannot fail on any document change the text-equality arm misses. That is fine, but it is not an independent check of the fold.

## PROBED-AND-HELD
- Mutation tally, all five arms (grid/mut/drive.out): 48 mutants tried. 24 survived, 24 caught.
  - NAMEGRID: 15 tried, 5 caught.
  - SWEEP: 18 tried, 13 caught. 5 of those 13 are lane-plant artefacts (W14-W18 under s8).
  - RETIRE: 7 tried, 3 caught.
  - READINGS: 4 tried, 1 caught.
  - RENAME: 4 tried, 2 caught.
  - SWEEP plants caught (8, all valid): W1, W2, W5, W6, W7, W9, W11, W12.
- Unmutated copy (HERE pointed at R/tree): CITES, RETIRE, BASE, READINGS, NAMEGRID, RENAME, SWEEP all PASS (159 grid cells, 47 renamed lines, 654 `:=` units).
- Printed lines run with python3 -I re, each equal to the printed answers (6 runs): "Read by its body and by the caller", "Two symbols sent one name", "Across a sequence, the full path", "Across `|`", plus the constructed sibling-hole run (legal by HOLE). Minimum witness length 1 (`3`).
- Held, decided by a sentence:
  - a parameter over a program binding (the printed error line).
  - a callee's parameter or named argument (OUT; NAMEGRID's run of "The caller's own label").
  - a hole binding over a label (one-kind-per-name, ruled).
  - a label over a `{*}` name (clash-spread-names).
  - a reference's body setting it (REFSET).
  - the binding's own body set as a label, all 5 spellings (ruled, binding-names-own-group, with one-label-rule).
  - one label set twice at one path (TWICE; the (A) runs, arms A and B).
- Seen, for ex: none. Seen, for gen: the outer-name parentheticals at [core/operators/bindings] and at the errors row list four kinds and omit a named-import name, `pcrec`, an enclosing hole binding and a label.

CRITIC COMPLETE

