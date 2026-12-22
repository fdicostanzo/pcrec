# Findings: answers

## Findings

### ANSWERS-1  CONFIRMED (text + parser code), severity: answer. "What the first build refuses", row 2 and its bullet
Row 2's rule compares the flag state only AT each `&`. A left operand that itself resets the flag makes that state the default again, so the
program is admitted although it stands inside `(?i)`, and the flag's widening is dropped in silence.
- Input: `(?i)(?:(?-i)a.&ab)` on `aB`. This is core.md 2814, `/(?i)${/(?-i)a./ & /ab/}/`, which census_programs.tsv line 22 lists as refused, row 2.
- By the text: `pcrec_modport_optrun` (src/parse/mod_modifiers.c, the `)` arm) writes `*cx->mods = ns`, so at the `&` caseless = false = the start state: admitted.
  Filter `ab` is read case-sensitively. libpcre2, whole match on `aB`: left operand under its flags yes, `ab` no. Answer: no match.
- Expected: core.md "Its class free": WHOLE `aB` HOLDS (or a refusal, as the census says). core.md 2570 (`/(?i)${A & A}/`, A = `(?-i)ab`) is admitted by the same hole; its answer happens to agree.
- The bullet's "An operand is therefore always read under the pattern's default flags" is also false for a left operand that STARTS under a flag:
  `(?i)x|[ab](?-i)&~a` and `(?i)(?:a(?-i)&b)` are admitted with `[ab]`, `a` read caselessly.
- Fix: compare at the START of the first operand as well as at each `&`. Add `(?i)(?:(?-i)a.&ab)` to U7b's row 2 tests and plants (the planned plant
  `(?i)(?:[abAB]{2}&~ab)` cannot see this).

### ANSWERS-2  CONFIRMED (two readings of the text differ in the answer), severity: answer. "The first writer", "What it means"; row 2
A flag set in the LAST operand leaks past the operand. `a&(?i)b|c` on `C`:
- the text's own equivalence ("`ab&cd|e` is `((ab)&(cd))|e`") gives `((a)&((?i)b))|c`: the flag ends with the operand, no match (libpcre2 `(?:(?i)b)|c` on `C`: none);
- the parser's scoping (a bare run mutates the enclosing scope until its `)`) gives `c` caseless, (0,1) (libpcre2 `(?i)b|c` on `C`: (0,1)).
Both are admitted by row 2 and nothing says which holds. The same leak makes `a&(?i)b&c` row 2, though by the equivalence it is legal; there the advice works.
- Fix: one sentence: a bare flag in an operand stays in force to the end of the enclosing group, as in PCRE, so the equivalence is about grouping, not flags. One U7b test.

### ANSWERS-3  CONFIRMED (text against select_engine.c), severity: answer. "Facts about an `A_BOOL`"
"The first build answers every fact from the left operand alone." The kind mask and the group offsets ARE facts (`KINDS`, `GROUP_OFFSETS` in src/facts/facts.def),
and `forces_captures` (src/opt/select_engine.c) reads row 11's answer from the mask's live-capture bit. Followed literally, `\d+&(\d)\d*` has no live
capture, the verdict is `CAPV_DEAD`, the DFA is chosen and group 1 is reported unset for ever: row 11 is never reached for a capture in a FILTER.
Rows 9 and 10 are safer: the verdict (`earliest_dfa_excluding`) is a `pcrec_ast_visit` walk over stamps, which sees filters once the visitor has its arm.
- Fix: "every fact about TEXT (widths, sets, runs, nullable) from the left operand; every fact about which constructs are PRESENT (kinds, live
  captures) from all operands". Make one test of rows 9, 10 and 11 stand in a filter.

### ANSWERS-4  CONFIRMED, severity: answer (a user who follows the message gets another program). Row 2's message
"write it inside each operand, as (?i:...)" is not enough when the flag also covers text beside the `&`, and is wrong for `m`:
- `(?i)id-(?:[a-z]+&b.*)`: followed, `id-(?:(?i:[a-z]+)&(?i:b.*))` no longer matches `ID-blah` (libpcre2 on the left parts: (0,7) before, none after);
- `(?m)^(?:\d+&~7\d*)$`, an ordinary line pattern: followed, `^(?:(?m:\d+)&~(?m:7\d*))$` compiles and loses every line but the edges
  (libpcre2 `(?m)^\d+$` on `x\n12`: (2,4); `^(?m:\d+)$`: none). The working form is `(?m:^)(?:\d+&~7\d*)(?m:$)`;
- `(?m)^a&b`: followed, `(?m:^a)&b` then meets row 6.
- Fix: "... ; close it before the '&' group and write it on each part that needs it, as (?i:...)". Test the three.

### ANSWERS-5  CONFIRMED (code), severity: doc (false reason, useless advice). Row 2 and a leading `(*UCP)`
`pcrec_ucpport_ucp` sets `cx->mods->ucp` in the same `ParseMods` record, after `pcrec_parse_mods_init`. "The state it started from" is therefore not the state
at the `&` in `(*UCP)\w+&~\d+`: refused as "an inline flag". It is a whole-pattern option, not inline, and cannot be written in an operand
(`x(?:(*UCP)\w)`: "(*VERB) not recognized or malformed"). `--ucp` for the same meaning is admitted.
- Fix: the start state is the one after the leading `(*..)` options (or leave `ucp` out of the comparison, since nothing scoped can change it). One test.

### ANSWERS-6  CONFIRMED, severity: doc. Row 4's advice for recursion
`(?:a&b)(?R)?`, `(a(?1)?b)&.*` and `(x(?:a&b)(?1)?)` meet row 4 before row 10 (the target holds the `&` or lies in an operand). "write the group out where it is called"
cannot be done for a recursive call; today's compiler sends such a call to the VM (`(a(?R)?b)`, `--engine=dfa`: "(?R) requires the VM engine").
- Fix: put recursion first, or drop the advice when the call is recursive. Row 10's "a recursive call beside the `&`" is then only one whose target holds no `&`.

### ANSWERS-7  SUSPECTED, severity: design (an answer if the arm is written wrong). An `&` INSIDE a lookaround has no row
`(?=a+&~aa)b`, `(?<=ab&a.)c`, `(?![ab]&~a).`. Row 3 is about filters, row 7 about lookarounds in operands, and the bullet on lookarounds is about ones BESIDE an `&`.
"a lookaround holding an `&` is erased whole or not at all" does not say if it is admitted. Two readers decide it while PARSING, before the tree check:
`lang_charset` and `pcrec_look_product_body_ok` (src/parse/ctxnode.c). If either gets a "from the left operand" arm, `(?![ab]&~a)` becomes "not a or b", and `(?=[ab]{2}&~ab)`
a checker of its left operand alone. If both decline, row 10 gives "needs the VM", which is right.
- Confirm by: the author saying which. Fix: name the case in row 10 (or its own row), and say both readers answer false for `A_BOOL`.

## PROBED-AND-HELD

- (a) Row 4's condition is complete. Every call in the program is tested, so a chain (a call to X, X calls Y, Y holds an `&`) is refused at the inner call. After row 4 no copied callee holds
  an `&` or a node the resolver rewrote. Cases read: DEFINE (an `A_REP{0,0}` in the tree, so its groups are visible), relative and named calls (resolved to a number at the end of
  parsing), `(?R)` (target 0 is the root, holds the `&`), `.rxt` definitions (inserted before the check, under their own `flags`), a call in a filter, a callee enclosing the `&`.
- (a) It is decidable at its place: `u.call.target` is set there; only `u.call.body` is not (derive.c reads the target at the same position).
- (a) An admitted call beside an `&`, callee outside every operand: 480 programs (4 shapes, some with an outer `^`, anchors in operands), 14,880 cases, 0 wrong by the model's machine, 0 against
  libpcre2 (`answers/beside.py`).
- (b) The hook list has the two members the text names (compile.c, `hooks[]`). Every retry attempt and every split part re-parses and runs the whole driver, so both get the resolver.
  `pcrec_callout_sites`, altcls, the discharge, the call graph and the facts all run after it. The split's admission reads facts of a tree already resolved.
- (b) Nothing between parse and hooks rewrites an anchor. `\Z` and `$` are `A_EOL` nodes, not lookarounds, so row 7 does not catch them.
- (b) "After the resolver no operand holds an anchor or `\G`" holds, given rows 4 to 8. The derivation's arm is safe: kind-row BODY gives "never" when the left operand is never, right for both
  polarities; an `&` in a pruned arm leaves `Ctx.span` set, which only keeps the DFA.
- (c) Right by row 2 as written: `(?i)a&b`, `a&(?i:b)`, `(?i:a)&b`, `x(?i)|a&b`, `(?i:..)` or any flag around the group, `(?x)`, `(?s)`, `(?n)`, `(?U)`, `(?J)`; `(?^)` without `-i` (no change: admitted) and with `-i`
  (refused); `-i` with a redundant `(?i)` (admitted). `(?r)` leaves no state and changes nothing in `byte`; utf8 refuses it.
- Rows 9 to 13 on today's compiler, 28 compiles: a kept cut, `\1` (with `--no-captures` too), `\K` and recursion need the VM; `(a)(?1)` builds on the DFA under `--no-captures`; `-fprefilter` alone is refused with
  the quoted advice; row 13's words match today's refusal and `(?aW:\b)` beside a lookaround builds on the DFA.
- `$` and the newline rule: the table's three rows cover `/a$\n?/`, `/a\z\n/`, `$` before two newlines and an inner `&` after `$` (the left-operand superset can only add refusals).

## End
CRITIC COMPLETE
