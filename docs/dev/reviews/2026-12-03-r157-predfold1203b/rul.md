# CRITIC RUL: predfold1203b (r157)

## Findings

### RUL-1 CONFIRMED (design) — binding-names-own-group's general clause is marked RULED; the record rules only the example
- Record (BNOG entry): "Class: RULING (the example is a compile error). The manager's readings, to test: the binding's own name is in scope in its body for name clashes only (one-label-rule, one-kind-per-name, no-shadowing) …". The title's parenthesis is the manager's gloss; the owner said "binding-names-own-group: error" to the question about `year := /(?<year>\d{4})/`.
- Folded as RULED: [core/operators/bindings] "A binding's own name is in scope in its body for these clashes: `year := /(?<year>\d{4})/` is the error (ruled, binding-names-own-group; lib/builtin/pattern)". The general clause comes first and carries the only mark. core_details [core/operators/bindings] rulings item: "RULED: a binding's own name is in scope in its body for name clashes (one-label-rule, one-kind-per-name, no-shadowing)". That parenthesis is the reading's list, word for word. library_details reading 1 cites "SUPPORTED by the record (the RULING's class line)", but that class line confines the ruling to the example.
- Expected: RULED = the example (and the A6 cell) is a compile error. "Own name in scope in its body for clashes" is marked the manager's reading wherever it is stated. lib/builtin/pattern's base sentence already does this ("… (the manager's readings)"), and the errors row ("the binding's own body included, `year := …`, ruled") holds.
- Effort: 3 sentence edits. Blast radius: the extension to no-shadowing clashes ("these clashes") is reading-only, and nothing printed depends on it.

### RUL-2 CONFIRMED (doc) — a ruled item ("one label set twice") is marked as the manager's reading
- Asked (RUL entry), and so RULED: "Setting one label twice stays legal (one label, two settings, not shadowing)."
- [core/operators/bindings] bullet: "A callee's parameters and a named argument's name (`range(lo := 1)`) are not in the caller's scope; one label set twice, and a recursive macro's own name in its body (under construction), are no reuse (the manager's reading)." One mark covers a ruled item and a reading.
- The details rulings item has it right ("one label set twice is not shadowing", under RULED). Fix: split the clause so that "one label set twice is no reuse (ruled)" and "a recursive macro's own name … (the manager's reading)" each carry their own mark. Effort: one sentence. Blast radius: none in answers. NAMEGRID1203B's twenty "set twice (legal)" cells cite this sentence as their deciding sentence, so after the fix it should cite the ruled half.

### RUL-3 CONFIRMED (design) — by the letter of no-shadowing, a symbol's body setting its own label is the error; the exemption names only the two older rules
- No-shadowing (asked): "a binding, a parameter (symbols included) or a label may not reuse a name already in scope where it is written". Inside `S(->a) := [a = /\d/] & (a: < 5)` (printed: "Read by its body and by the caller", and five more symbol lines), the parameter `a` is in scope, and the body writes a label `a`.
- The only exemption sentence ([core/operators/bindings/label-variables], "Declining" bullet): "A symbol is the label its body sets, not a binding there: one-label-rule and one-kind-per-name do not reach the body's own setting of it (the manager's reading)." It does not mention no-shadowing. The new bullet "A symbol is a parameter: `->a` may not reuse a name …" exempts only the caller-side case of two symbols sent one name.
- Earlier rulings this would break: symbol-two-names ("Inside the body the label is always `a`"), argument-kinds line 2 ("The body sets it"), and label-needs-mark's corollary "a parameter marked `->l` is unchanged".
- NAMEGRID1203B decides the cell "a label `[n = …]` | an enclosing parameter n" with "a symbol's `->n` excepted", and cites label-needs-mark, a sentence that says nothing about no-shadowing. The grid's exemption is its own; no document sentence states it.
- Fix (the manager's reading, to state): a symbol IS the label its body sets, so its body's setting is that one label, not a reuse. This is the asked "one label, two settings, not shadowing" applied, and it belongs in the exemption sentence. Effort: one clause. Blast radius: every printed symbol body (6+ lines); no answer moves.

### RUL-4 CONFIRMED (design) — a recursive macro or self-referencing binding is given three statuses; "under construction" contradicts the class's definition
- [core/operators/bindings] (new): "a recursive macro's own name in its body (under construction)". library_details reading 1 (BNOG), the R-1 reading and NAMEGRID1203B: "what a self-reference MEANS stays binding-own-name (under construction)" / "binding-own-name, UNDER CONSTRUCTION".
- [lib/builtin/pattern] (unchanged): "a binding naming itself (`A := "a" .. A? .. "b"`) is not stated (binding-own-name, to ask when recursion's meaning is built)". The record has no entry ruling binding-own-name: the only hit for the slug in COND-FAMILY.md is the BNOG entry.
- [core/diagnostics/errors] (row at core.md:3745, a reading) makes a parameterised recursion LEGAL when it has one integer literal parameter decreasing to a base case, and a compile error otherwise. core_details no-shadowing reading 2 itself cites that row as "already read as legal".
- [core/diagnostics/under-construction] / core.md:3746: "UNDER CONSTRUCTION is a class of its own: the meaning is defined, the build is not there"; its named member is the LABEL's own name `[x = …x…]`. binding-own-name's meaning is not defined, so "under construction" misclasses it.
- Source: the record's own no-shadowing reading ("own-name recursion stays UNDER CONSTRUCTION") applies the label rule's status to macros. The fold copied it.
- Hand mapping: "a recursive macro's own name in its body is not shadowing" does fit "a binding's own name is in scope in its body for name clashes", because a USE writes no binding, parameter or label. That half HOLDS. Only the status parenthesis is wrong. Fix: "(its meaning: binding-own-name, not stated; the errors table's recursion row)". Effort: 3 parentheses. Blast radius: none in answers.

### RUL-5 CONFIRMED (doc) — the asked "an imported function's own name" is narrowed to "a `{*}` name" in every base list
- Asked: "an imported function's own name (`range` under `{*}`) is [in the caller's scope]". `range` is the example; the class is any imported name.
- Base lists: [core/operators/bindings] "(a program binding, a macro's name, a `{*}` name, an enclosing parameter)"; [core/diagnostics/errors] "over a program binding, a macro's name, a name `{*}` brings or an enclosing definition's parameter"; [core/modules/default-set] "named like a name the line brings". NAMEGRID1203B's outer-name axis likewise has a `{*}` name but no named import.
- Dropped case: `{sys, rx, range} := pcrec` (clash-spread-names' own "finished code") followed by `range := /x/`, or `m := sys.import("a")` followed by `m(p) := …`. The rule makes it the error, but no base sentence decides it, and no other sentence covers a name bound twice in one scope (grep of core.md for bound/defined/binding twice: 0 hits).
- Fix: "an imported name (a `{*}` name or a named import)". Effort: 3 edits + one grid row. Blast radius: none printed.

### RUL-6 CONFIRMED (doc) — the manager's asked examples are attributed to the owner ("his example")
- core_details [core/modules/default-set] rulings item: "(his example `count := /\d+/` under `{*}`)". core_details [core/operators/bindings] history: "Two printed lines added (his example: the parameter `n` over the binding `n`, …)".
- Record: both examples were the manager's ("Example (DISCUSSION entry): `n := /\d+/`, `pair(n) := …`; `count := /\d+/` under `{*} := pcrec` likewise"). His words contain no example. In these documents "His example" marks owner-written programs, as in "His example:" lines.
- Fix: "the asked example". Effort: 2 words ×2. Blast radius: attribution only.

### RUL-7 CONFIRMED (doc) — "a symbol" in binding-names-own-group reading 2 is dropped in the base and unsupported in the details
- Record reading: "a part label `[year = …]` in the body and a symbol or label-only group `(?<:year>…)` are the same error". R-1 (COMMON) and the library.md base: "a part label `[year = …]` or a label-only group `(?<:year>…)` in the body alike". "symbol" is silently dropped.
- library_details reading 2 keeps "a symbol or label-only group" and marks it "SUPPORTED: … the grid's five spellings" (`[x=]`, `(?<x>)`, `(?<:x>)`, `(?P<x>)`, `(?'x')`). None of these is a symbol. No document uses "symbol group" (grep: only the record and this item).
- Read as a sent symbol (`year := S(->year)`, the caller's `->x` setting a label in the caller), it is the error by one-label-rule (the manager's reading at label-variables), but it is not in the grid's A2 rows. Fix: either drop "symbol" (if it was a synonym) or add the `->year` row and mark it UNTESTED/run. Effort: small.

### RUL-8 SUSPECTED (design, reading vs reading) — "for name clashes ONLY" vs the statements reading "in scope over the whole program, before its own line as after"
- [core/operators/statements] (the manager's reading): "A program's bindings are its namespace: each is in scope over the whole program, before its own line as after". For a top-level binding this already puts its own name in scope in its body, for every purpose. It makes binding-names-own-group's error follow from one-label-rule with no extension, and it resolves `A := "a" .. A? .. "b"`'s inner `A` to the binding itself by scope.
- The R-1 reading's "for name clashes ONLY" (library_details reading 1: "only"), together with binding-own-name "not stated", denies that resolution.
- For a hole's own binding ("in scope inside its hole only") the BNOG extension is the operative rule. For a top-level binding it is redundant, so the "only" restricts the statements reading without saying so.
- What would confirm it: the owner, or a manager's sentence that separates SCOPE (the name is visible) from MEANING (what a self-use denotes, binding-own-name). Proposed wording: "in scope in its body (the statements reading); what a use of it means is binding-own-name". Effort: one sentence.

### RUL-9 CONFIRMED (nit) — 19 history items carry an unbalanced parenthesis
- `(lane predfold1203b; record "2026-12-03 OWNER RULING — no-shadowing: yes (… relaxable)")):` appears in 16 items in core_details and 3 in parked_details (grep -c 'relaxable)"))'). The title ends in ")", then `"`, then the lane's ")", and then one ")" too many. Effort: sed. Blast radius: none, unless a tool parses history items.

### RULING TABLE (for the next revision; by entry)
| entry / item | status |
|---|---|
| no-shadowing: binding / parameter (symbols included) / label may not reuse a name in scope where written | RULED, stands |
| no-shadowing: names inside another definition (a callee's parameters, a named argument's name) out of the caller's scope | RULED, stands |
| no-shadowing: an imported function's own name in scope | RULED, stands; base narrowed to `{*}` (RUL-5) |
| no-shadowing: one label set twice is not shadowing | RULED, stands; mis-marked as a reading (RUL-2) |
| no-shadowing: relaxable | OBSERVATION, stands |
| naming-pass (2026-12-01) item (5) "users may shadow any name, the inner one winning" | REVERSED by no-shadowing; its "examples use `x`" stands |
| naming-pass items (1)-(4), (6), (7) | stand (untouched) |
| no-shadowing DISCUSSION (imported argument names out; label symbols in) | DISCUSSION, confirmed by the RULING's text |
| reading: the message names the outer name and asks for a rename | reading, UNTESTED (D26 tier) |
| reading: a recursive macro's own name in its body is not shadowing | reading, holds (a use writes nothing); status parenthesis wrong (RUL-4) |
| reading: printed programs that shadow are renamed, no answer moves | reading, evidence (ex lens) |
| reading 4: another file's macro checked against its own names | reading; library.md bodies clean (1 hit, `any_case(rx)`, inside his quoted words) |
| reading 5: `->a` over a name in scope at its head is the error | ruled for symbols ("symbols included"); the symbol body's own setting is not exempted from no-shadowing (RUL-3) |
| binding-names-own-group: `year := /(?<year>\d{4})/` is a compile error | RULED, stands |
| BNOG reading: own name in scope in its body for clashes only | reading; marked RULED in two places (RUL-1); "only" in tension with the statements reading (RUL-8) |
| BNOG reading: `[year = …]` / `(?<:year>…)` in the body, the same error | reading, follows from one-label-rule; "symbol" unresolved (RUL-7) |
| BNOG reading: the message names the binding, asks to rename | reading, UNTESTED |
| binding-own-name (self-reference meaning) | OPEN (not stated; never ruled); not "under construction" (RUL-4) |
| one-label-rule, one-kind-per-name, label-rhs-binding, clash-spread-names, bare-name-in-hole | RULED, stand; agree with the fold (see PROBED) |
| bare-label-clash | ruling kept as record, rule RETIRED (no case), unchanged by this fold |
| label-needs-mark, argument-kinds line 2, symbol-two-names | RULED, stand; collide with no-shadowing's letter only through RUL-3's missing exemption |

## PROBED-AND-HELD

- Owner quotes, word for word against record_tail: "no-shadowing: yes. It's a ruling that can be relaxed." (4 citations), the DISCUSSION "no-shadowing: this does not include argument names provided by imported functions correct? It would include label symbols" (3 citations), "binding-names-own-group: error" (4 + 1 verbatim line), his "It would include label symbols" (2), his "It's a ruling that can be relaxed" (1, the record line): all exact. Record titles RUL / DISC / BNOG / naming-pass ("2026-12-01 OWNER RULING — naming-pass: adopt the set"), with his words "Adopt the set": exact. naming-pass item (5) quoted at core_details [core/operators/bindings]: exact against COND-FAMILY.md:14769-14770.
- Asked lists against the restatements, list by list (bindings bullet, bindings rulings item, label-variables bullet and rulings item, default-set bullet and rulings items, errors row and rulings item): binding / parameter (symbols included) / label is present in all three base forms; `<-r`/"a reference" added under "a parameter", which covers it, so HELD; callee's parameters and named argument are present (bindings bullet, rulings item, default-set DISCUSSION item); "names inside another definition" is generalized to "a callee's parameters", which fits the class, so HELD; imported function's own name is narrowed (RUL-5); one label set twice is present but mis-marked (RUL-2).
- symbol-two-names "Two symbols sent the same name … stay separate inside the body … the caller sees x set twice and reads the last" agrees with the new "Two symbols sent one name set one label twice: not shadowing" (HELD). label-parameter-twice (11-23) is a LEAN, not a ruling; it agrees.
- one-label-rule, one-kind-per-name, label-rhs-binding, clash-spread-names (spread names are bindings) are each consistent with no-shadowing's `{*}` coverage; the default-set bullet's "not the two-spreads error" agrees with clash-spread-names. bare-name-in-hole is untouched.
- named-group-binding-name REVERSED by one-label-rule: the fold leaves its marks as they were (HELD).
- Reading 4, consequence probe: library.md / parked.md definitions whose parameter is named like a first-level or family name: 1 hit, `any_case(rx)` (library.md:407), inside his quoted words. No provided body is the error in pcrec's own file.
- core/operators/statements "Every printed program in these documents assumes `{*} := pcrec` first" grounds the `date` rename's premise (HELD).
- seen, for gen: the one-kind-per-name rulings items at argument-default, errors, lib/builtin/pattern and bindings still say "NOT applied … 'A name may be shadowed' … which stays as written: asked as no-shadowing"; only the bindings readings item is marked SUPERSEDED.
- seen, for ex/grid: the NAMEGRID1203B cell exemption "a symbol's `->n` excepted" (see RUL-3 for its missing sentence).
CRITIC COMPLETE
