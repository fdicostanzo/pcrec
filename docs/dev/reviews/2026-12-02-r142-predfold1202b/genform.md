# CRITIC GENFORM: r142 predfold1202b

## Findings

### GENFORM-1 — "some value its group could match" is undefined between the group IN ISOLATION and the label's values IN THE PROGRAM; the literal (isolation) reading breaks meaning-not-spelling and the no-match-can-set warning — CONFIRMED
Severity: answer + design. Effort: one sentence plus an owner question (it reopens what match-context / domain-scope
answered for the dropped mark). Blast radius: every `?:` whose group is narrowed by context (lookaround outside the
group, a dead branch, a backreference, a condition), the `!` identities, the warnings.
Where: core.md:1754 (statement), core.md:1791-1794 (optional-edges "intersection of its group and the set"),
core.md:1812 (optional-general), core.md:1947-1948 (defaults); against core.md:29-32 (meaning-not-spelling, ruled:
"two patterns that match the same subjects and set their labels the same way answer every condition alike") and
core.md:1112-1113 ("A test on a label no match can set ... can never pass (`pcrec.test.never`)").
Witnesses (python3 -I + libpcre2 10.46 via R/tree's pcre2h.py, condition by an end callout; script
genform/work/gf1.py). Pool: every string over `0357xz`, length 0..5 (9331 strings), WHOLE + FIND-ALL label values compared.
- W1, a lookbehind-restricted group: P1 `/(?:(?<h>\d)(?<=[5-9]))?x/` and P2 `/(?:(?<h>[5-9]))?x/`: 0 differences
  in match or label over the pool (same subjects, same labels). `& (h ?: <5)`:
  isolation reading (P1's group `\d` meets `<5`): P1 WHOLE `x` HOLDS, `3x` FAILS, `7x` FAILS / SEARCHED `7x x` `x`@1 /
  FIND-ALL `7x 3x x` [`x`@1, `x`@4, `x`@6]; P2 WHOLE `x` FAILS / SEARCHED FAILS / FIND-ALL []. The context reading
  (values h takes in some match: `5`..`9` for both) gives P2's answers for both.
- W2, a dead branch: `/(?:(?<h>[0-4]|z)(?<=\d))?x/` vs `/(?:(?<h>[0-4]))?x/` (0 differences over the pool), `& (h ?: "z")`:
  isolation WHOLE `x` HOLDS vs FAILS (SEARCHED `zx x` `x`@1 vs FAILS; FIND-ALL `zx 3x x` [`x`@1, `x`@4, `x`@6] vs []).
- W7, a label no match can set: `/(?:(?<h>\d)(?<!\d))?x/` never sets h (pool `37x` len 0..5, 364 strings). The
  isolation reading makes `(h ?: <5)` HOLD on every match (WHOLE `x` HOLDS / SEARCHED `3x x` `x`@1 / FIND-ALL `3x x`
  [`x`@1, `x`@3]): a test that can never FAIL, while core.md:1112-1113 and the warnings table (core.md:3554, "a test
  on a label no match can set included") call it one that can never PASS.
Not a problem: `\d` vs `[0-9]` and `(?:0|1|2|3|4)` vs `[0-4]` agree under either reading as long as "could match" is
the exact LANGUAGE, not a syntactic over-approximation (first characters, class union): say so.
Argument: the documents must say which domain. The isolation reading is the one the fold's examples silently use
(every printed group is `\d`, context-free; the evidence's `DOM = {'a': D, 'b': D}` is hand-given, so no run can
tell the readings apart). It splits programs meaning-not-spelling says answer alike. The context reading ("the
values the label takes in some match of the PATTERN", conditions excluded) keeps the principle and the warning,
stays a compile-time constant and avoids mark-narrows' circularity (no condition consults a domain). Note the
record: the owner ruled match-context "anywhere" and domain-scope "the program" for the dropped mark (COND-FAMILY
2026-11-16 16:13 / 16:31); both retired with drop-mark, so this is a fresh question, but his earlier answers point
at the context reading. Fix: a sentence in optional-entry naming the domain, and a line with W1's pair.

### GENFORM-2 — "its group" is singular, but a label may have several groups (two names, two depths); the union reading also splits spelling-equal programs — CONFIRMED
Severity: doc + answer. Effort: one sentence (falls out of GENFORM-1's domain choice). Blast radius: any `?:` on a
label set in two places: separated lists, alternations of one name, a label looped at two depths.
Where: core.md:1754 ("some value its group could match"), core.md:1791-1792; against core.md:1101 ("Every group of
one name sets the same label; two groups of one name are not an error") and core.md:1105-1110 (a loop resets on
entry; "A name set before a loop and inside it does not survive the loop").
Witnesses (genform/work/gf2.py; label through a per-pass marker `(?<m>)`, the inner capture counts only if it starts
at or after the marker; distinct capture names stand for the two groups of label h):
- W3, the separated list `/(?<h>[a-z])(?:,(?<h>\d))*x/` (the doc's own shape, core.md:1109): on `ax` h is unset by the
  doc (PCRE's capture keeps `a`). `& (h ?: "a")`: UNION of h's groups (`[a-z]` or `\d`) WHOLE `ax` HOLDS / SEARCHED
  `a,3x ax` `ax`@5 / FIND-ALL `ax b,3x` [`ax`@0]; the last placement's group (`\d`) WHOLE `ax` FAILS / SEARCHED FAILS
  / FIND-ALL []. `/[a-z](?:,(?<h>\d))*x/` sets its labels exactly as the first (the outer setting never survives the
  loop) and gives the second answers: the union reading splits two programs meaning-not-spelling joins.
- W4, two depths, the absent pass SECOND at min 2: `/(?:(?<h>[a-z])?(?:(?<h>\d)?,){2,};)+/` on `a3,,;` (inner passes
  `3`, then none; PCRE's capture says `3`, the marker says unset). `& (h ?: "a")`: union WHOLE `a3,,;` HOLDS, `3,,;`
  HOLDS, `a,3,;` FAILS / SEARCHED `a3,,; a,3,;` `a3,,;`@0 / FIND-ALL `a3,,; a,3,; ,,;` [`a3,,;`@0, `,,;`@12]; the
  last placement / context reading FAILS everywhere (SEARCHED FAILS, FIND-ALL []).
Fix: the domain sentence of GENFORM-1 should name it for a label of several groups: under the context reading,
"the values the label holds at the read in some match", which answers both witnesses without a special rule.

### GENFORM-3 — a set that reads another label (`(h ?: <$a)`) makes the absent case a per-match fact, not "a constant of the program, decided once at compile time" — CONFIRMED
Severity: answer + design. Effort: a sentence and either a refusal (conservative-first) or a rule. Blast radius: every
`?:` whose set has a `$` read (legal: core.md:1703 "on the value side ... a label is read `$x`"; used at
core.md:1935 `(n: >= $h)`).
Where: core.md:1754 ("decided once at compile time"), core.md:1791 ("The absent case is a constant of the program,
decided once at compile time"); the ruled entry's title says the same (record: optional-general (a), refined).
Witness (genform/work/gf3.py): `/(?<a>\d)(?<h>\d)?x/ & (h ?: <$a)`, absent h holding when some digit is < a:
WHOLE `0x` FAILS, `5x` HOLDS, `53x` HOLDS, `57x` FAILS / SEARCHED `0x 5x` `5x`@3 / FIND-ALL `0x 5x 57x 53x`
[`5x`@3, `7x`@7, `53x`@10]. The absent answer differs between `0x` and `5x`: no single compile-time constant gives
both. Precedent in the record: zero-pass-empty (2026-11-16 16:20) ruled exactly this shape for the dropped mark,
`(h?: <$a, k: 3)` on `0-3` FAILS "if nothing could pass then some absent value ... couldn't either" (a per-match
answer), and drop-mark's named cost (1) was "a condition against a value not known when written (`< $k`)".
Fix: say what a `$` read in a `?:` set does: (a) the absent case is a compile-time FUNCTION of the set's reads (a
table over a's values, finite here; for an unbounded read the GENFORM-6 rule), or (b) a compile error for now
(conservative-first; relaxable without changing an answer). Either is a manager reading to put to the owner.

### GENFORM-4 — the refined `?:` IS the existential the owner dropped on 2026-11-16 ("some value the label could hold"); the documents still call it "a different, one-row test", and the retired one-witness question returns unstated — CONFIRMED (text) / design
Severity: design (owner-visible). Effort: a sentence per site plus a told note to the owner. Blast radius: the
history/rationale of defaults and optional-entry, and every program with two `?:` entries on one label.
Where: core_details.md:2220 ("dropped a different mark, per part, `((h, m?): R)`, meaning "some value the label
could hold"; this operator is a one-row test"), core_details.md:2443 (same), parked.md:27 and :42 (`?:` as "the
author's controls on an absent label" beside the parked "default that is a set"); record COND-FAMILY 2026-11-16
21:16/21:49 (drop-mark: the manager's judgment "The mark is an existential ("some value would do") and so the one
construct that is not a test of one row"; "Drop-mark: yes"); record line 8999-9000 ("Yesterday's `(h?: S)` (absent or
in S) is a one-row test").
After optional-general (a) the absent case is exactly "some value would do", over a domain. The owner ruled it
knowingly (the record entry asks it in those words), so this is not a ruling conflict; but the documents' stated
contrast is now false, and of the questions drop-mark retired, three return with the existential:
- one-witness (each entry its own witness): unstated. Witness (gf1.py W6), group `\d`:
  `/(?<h>\d)?x/ & (h ?: <5) & (h ?: >7)` WHOLE `x` HOLDS, `3x` FAILS, `8x` FAILS / SEARCHED `3x x` `x`@1 / FIND-ALL
  `3x x 8x` [`x`@1, `x`@3, `x`@6]; `(h ?: <5 & >7)` FAILS everywhere (`pcrec.test.never`). So
  `(h ?: A) & (h ?: B)` != `(h ?: A & B)` while `(h: A) & (h: B)` = `(h: A & B)`. It follows from the ruled "Two
  tests may give one label different defaults" (core.md:1941) and per-entry decision, but should be written, with
  this line, because "absent parts may be any value" reads naturally as ONE value per absent label.
- match-context / domain-scope: GENFORM-1.
- zero-pass-empty (`$` in the set): GENFORM-3.
(mark-narrows does not return under a domain that excludes conditions; mark-in-none does not, `?:` being illegal in
a group question.) Fix: replace "a different, one-row test" with "the dropped mark's existential, per entry, over
the group's values"; state one-witness; tell the owner which retired questions the refinement re-opened.

### GENFORM-5 — stale sentences: identities and "never rejects" claims the fold qualified in one place but left unqualified in others — CONFIRMED
Severity: doc. Effort: small (five sites). Blast radius: readers and future model checks citing these as SUPPORTED.
- core_details.md:2498 (readings, SUPPORTED): "a record stays a product of sets: `!(a: S, b: T)` = `(a ?: ~S) |
  (b ?: ~T)`". Broken where a group lies inside its set. Witness (genform/work/gf4.py) `/(?<a>\d)?,(?<b>\d)?/`,
  S = T = `/\d/`: `!(a: /\d/, b: /\d/)` WHOLE `,` HOLDS, `5,` HOLDS, `,3` HOLDS, `5,3` FAILS / SEARCHED `5,3 ,` `5,`@0 /
  FIND-ALL `5,3 , 5,` [`5,`@0, `,`@4, `5,`@6]; `(a ?: ~/\d/) | (b ?: ~/\d/)` FAILS everywhere / SEARCHED FAILS /
  FIND-ALL []. The fold qualified the single-label identity (core.md:1767-1769) but not this record form, which is
  not printed in core.md at all.
- core_details.md:2497 ("`!(h: S)` = `(h ?: ~S)` — SUPPORTED", unqualified) and core_details.md:2587 ("`(h ?: ~S)`
  absent or outside"): now "outside, or absent with a group value outside S" (core.md:1986-1987 has it right).
- core.md:1998, the line title "Absent or outside" over `(h ?: ~<5)`: true for `\d` only; retitle ("Outside, or absent").
- core_details.md:2217 ("on a loop whose body can match empty, `?:` never rejects"): now only where the group meets S.
- library.md:968 ("with `?:` it never rejects", the capture request): true only where the label's group can match
  some text; a group of no values (`/(?:(?<h>\d(?<=x)))?x/`) makes `(h ?: capture("h"))` never hold. An edge, but
  the sentence is absolute.
- core.md:1112-1113 and the warnings table core.md:3554 ("a test on a label no match can set ... can never pass"):
  under `?:` such a test can never FAIL where the domain meets S (GENFORM-1 W7); it should read "fixed outcome:
  `never` or `always`", as core.md:2711 already says for the unset read.

### GENFORM-6 — the compile-error boundary is drawn by SHAPE ("an unbounded group under arithmetic" on the left) where his words draw it by ABILITY ("it will fail if it can't figure it out statically"): it refuses decidable cases, admits impractical ones, and misses undecidable ones inside the group — SUSPECTED (the undecidability half) / CONFIRMED (the text)
Severity: design (the manager's reading). Effort: restate the rule; no run moves. Blast radius: optional-edges, the
error table row (core.md:3516), every computed `?:`.
Where: core.md:1791-1794, core.md:1806 (the line "Over an unbounded group"), core.md:3516; record 2026-12-02
MANAGER: "`?:` over an unbounded group with no arithmetic is the intersection case (decidable)".
- Refuses the decidable: `/(?<a>\d+)?x/ & (math.add($a, 5) ?: <8)` is printed as a compile error, yet a + 5 over
  a >= 0 is the interval [5, inf), which meets `<8` (a = 0, 1, 2): interval reasoning on monotone `math.add`
  decides it.
- Admits the impractical: `\d{1,20}` is finite, so by the text "every value enumerated" (1.1e20 values) where `\d+`
  is refused; two groups of the same practical meaning land on opposite sides.
- Misses the undecidable: "for a label against a set, the intersection of its group and the set" with no arithmetic
  on the LEFT is called decidable, but a label's group may itself hold a condition with arithmetic over unbounded
  labels (`[h = [x = /\d+/] ... "," ... [y = /\d+/] & (math.sub(math.mul($x, $x), math.mul(2, math.mul($y, $y))): "1")]?`),
  or backreferences on both sides; emptiness of such an intersection is not decidable in general (polynomial
  equations; extended regex with backreferences). Not run: theory, hence SUSPECTED.
Fix: key the error on the decision itself: "where the compiler cannot decide the absent case within the budget,
a compile error asking for an explicit default". That is count's existing shape (library.md:700, "refused only over
the budget, naming `exactly`"), one rule for both; the printed `\d+` line then becomes an answer (holds) or stays an
error by a named budget, not by shape.

### GENFORM-7 — the general form: an absent part stands for a SET of texts; defaults, `?:` and the parked default-set are its three members, and the warnings read the same fact (the general form + unlocks)
Severity: maintenance/design. Effort: one statement in core/conditions/defaults replacing three; no answer moves.
The one statement: "In an entry, an absent part stands for a set D of texts, and the entry holds when some
assignment from the D's passes. A default `h = v` is D = {v}; `?:` is D = the label's domain (GENFORM-1); with
neither, D is empty." Then:
- `(h = v: S)` with v outside S "reads exactly as no default" (core.md:1944) and `(h ?: S)` with domain outside S
  "can never hold" are ONE fact (D meets S nowhere), today two sentences in two pieces.
- The `!` identities become exact instead of qualified: `!(h ?: S)` = `(h: ~S)` exactly where D meets S, which is
  the fold's qualification derived, not stated; the record De Morgan (GENFORM-5) likewise.
- parked/ideas/default-set (parked.md:25-30, "a missing field means any of these") is D written out. Its mechanism
  is now BUILT (the existential per entry); only a spelling remains. UNLOCK: an explicit D (`(h = some("0", "1"): S)`
  or the like); TRIGGER: the parked row's own (a missing field meaning "any of these" that the group's values do not
  give), now cheap. The parked row should say `?:` is its member, not merely "the author's control".
- The QUEUED spelling question (record 2026-12-02: how an explicit default is written inside a computed value)
  is D on a part of a value: UNLOCK `math.add($a = "0", 5)`-style per-part D; TRIGGER: the first GENFORM-6 refusal
  a real program meets.
- Warnings on one fact, VALUES(left part) over the domain: `pcrec.test.never` / `always` (VALUES meets S nowhere /
  lies inside it), `pcrec.match.never` for a `label:` set alternative that meets no value (core.md:3563),
  `pcrec.default.unused` generalised from "`?:` on `$0`" to "`?:` or a default on a left part that can never be
  absent" (a label outside every optional, a value with no label: core.md:1743, `("Frank" ?: S)` is unstated).
  Today these name different domains (the warning "no match can set" is the context; `?:` is "its group"):
  GENFORM-1's choice makes them one. UNLOCK: one compile-time "values of an expression" analysis serving all
  four; TRIGGER: the build of the first of them (the analysis is needed by `?:` anyway).
- `every` and the item form: `every(@d, S)` (library.md:736, "a pass that sets nothing is not judged") equals the
  item form with `?:`, `/(?:(?<d>\d)?${(d ?: S)},)+/`, exactly where d's domain meets S; where it does not, the
  item form fails every absent pass and `every` holds (`,` with S = `"x"`). Worth a line in every's piece: it is
  the item form's `?:` spelling, now with a condition (hand-derived; not run).

### GENFORM-8 — a computed value naming one absent label twice: one value or one per occurrence? — SUSPECTED (unstated)
Severity: doc. Effort: one sentence. Where: core.md:1791-1794 (optional-edges), core.md:1707 ("A
label named twice in one condition is a compile error, `$h` and `h` alike" — its example is across entries; whether
`math.add($a, $a)` inside one value is "named twice" is not said). `/(?<a>\d)?x/ & (math.add($a, $a) ?: "3")` on
`x`: one value per label FAILS (a + a is even), one per occurrence HOLDS (1 + 2). Confirm by the text: either the
"named twice" error covers it, or "parts" means labels (one value each). Hand-derived.

## PROBED-AND-HELD

- `!` identities as the fold qualified them (core.md:1767-1769): `!(h ?: S)` vs `(h: ~S)` and `!(h: S)` vs
  `(h ?: ~S)`, group `\d`, states h in {absent, 0..9} x S in {`<5`, `"x"`, `/\d/`, `"3" | "x"`, `~<5`}: 55 cells;
  each pair differs exactly on the absent state where the group misses S (resp. lies inside S), never elsewhere:
  the qualification is right and complete for one label (hand evaluation of the stated rules, not a libpcre2 run).
- The told consequence `/(?<h>\d)?x/ & (h ?: "x")` (WHOLE `x` FAILS / SEARCHED `3x x` FAILS / FIND-ALL []): agrees
  with the rule under every domain reading (`\d` meets `"x"` in none); the change from the old answer is stated.
- ABSENT vs EMPTY: `[a = rx.digit?]` (regex `(?<a>\d?)`) always sets a (the empty text) and `[a = rx.digit]?` leaves it
  unset: PCRE agrees (W-pool above; `(?<a>\d?)` never leaves the group unset on a match). The documents state it
  (core.md:1798-1799) and `?:` correctly does not reach the empty text.
- Spellings with equal LANGUAGE (`\d` vs `[0-9]`, `(?:0|1|2|3|4)` vs `[0-4]`): equal domains under either reading,
  provided "could match" means the exact language (noted in GENFORM-1).
- Joint / product: `((a, b) ?: ("5", "3"))` = `(a ?: "5", b ?: "3")` holds for any product set under per-entry
  domains (product of the parts' domains meets a product set iff each part meets its own); breaks only for a
  label-shared witness (GENFORM-4) which a record cannot write (a label named twice is an error, core.md:1707).
- Group questions: `?:` is illegal inside them (core.md:1785), so `some`/`every`/counts over a looped label with
  absent passes are untouched by the refinement (their absent passes are simply not settings); the one link is the
  item-form identity in GENFORM-7.
- Capture requests: `(h ?: capture("h"))` keeps "h unset" on an absent pass (library.md:986, :992); the default
  shorthand gives no captured value (defaults read `$h` as the real label, core.md:1938). Held except the
  empty-domain edge (GENFORM-5).
- NULLABLE loop `/(?:(?<h>\d)?)*x/ & (h ?: <5)` (core.md:1781): unchanged by the refinement (`\d` meets `<5`).
- Operand order: no `?:` rule here is order-dependent (per-entry decision; `&` of two `?:` entries is symmetric,
  W6), so the evidence needs no swap switch for this topic.
- Evidence pools: equivalence pools length 0..5 (9331 / 364 strings); witnesses length 1..6; no 0-difference
  claim below the witness length.
CRITIC COMPLETE
