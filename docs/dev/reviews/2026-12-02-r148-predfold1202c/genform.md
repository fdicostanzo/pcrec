# r148 predfold1202c — lens genform

## Findings

### GENFORM-1 CONFIRMED (doc; effort: one clause at three sites; blast: core/conditions/form/optional-entry, optional-general, core_details' reading) — "`(h ?: <5)` is `(h = "0": <5)`" is stated unqualified and fails under absent-domain (a)
core.md:1763 (optional-entry, "It is the general form ...: `(h ?: <5)` answers as `(h = "0": <5)`") and core.md:1839
(optional-general, "for one label `(h ?: <5)` is `(h = "0": <5)`") state the identity for ONE LABEL with no pattern
qualifier; core_details.md:2274 records it SUPPORTED on the printed pattern only. Under (a) it holds only where `"0"` is
in h's domain. Counter-case, the subject's OWN printed pattern four lines below (the line "A group narrowed by its
context"), `/(?:(?<h>\d)(?<=[5-9]))?x/`:
- K.domain -> ['5'..'9'] (pool digits+x, n<=3; witness `x` length 1).
- `(h ?: <5)` (lambda: present and <5, or absent and some domain value <5 — optional-entry's sentence): WHOLE `x` FAILS,
  `3x` FAILS, `7x` FAILS / SEARCHED `7x x` FAILS / FIND-ALL [] (= the printed line).
- `(h = "0": <5)` (lambda: absent reads "0" — core/conditions/defaults' first line): WHOLE `x` HOLDS / SEARCHED `7x x`
  `x`@1 / FIND-ALL `7x 3x x` [`x`@1, `x`@4, `x`@6].
The two part on `x` in every mode. Only core.md:1977 (defaults) carries the qualifier ("any value of h's domain in the
set serving"), and even it names `"0"`. Fix shape: "for one label, `(h ?: S)` is `(h = v: S)` for any v in the domain
and in S; where there is none, `(h: S)` (the line "No value of the group in the set")" — which IS the parked D-form
specialised, so the sentence should point at parked/ideas/absent-set or be written that way at all three sites.
Sibling count (grep `= "0"` over the seven documents): 3 sentences + 1 details reading; the defaults one is the only
qualified one.

### GENFORM-2 CONFIRMED (design; effort: restate the absent case as a projection, one sentence each in optional-edges and the parked piece; blast: optional-edges' "a constant of the program", the parked piece's "three facts derived", any future `!` sentence for joints/values) — with SOME parts absent, the absent case is not a compile-time constant and the `!` qualification "where the domain meets S" is false
optional-edges (core.md ~1799: "The absent case is a constant of the program, decided once at compile time over the
absent parts' domains ... for a joint left part, the product of the parts' domains; for a computed value, the values it
takes over them") and parked/ideas/absent-set ("An entry holds when the label is present and in S, or absent and some
member of D is in S"; the `!` qualifications "only where the domain meets S, resp. its complement") are written for an
ALL-absent left part. With one part present and one absent the entry holds iff some d in D(absent) completes the
PRESENT value into S: a residual set over the present parts (a projection of S), a function of the match, not a
constant. The subject's own printed lines already show it (The joint ... against a bound: `5,` HOLDS, `4,` FAILS;
A computed value: `,2` HOLDS, `,3` FAILS) — the general form must state it.
Run (pattern `/(?<a>\d)?,(?<b>\d)?/`, domains a,b = '0'..'9' from K.domain, pool digits+',', n<=3, witness length 2;
lambda = "absent parts range over their D, the entry holds if some completion is in S"; mode WHOLE):
- `!((a, b) ?: ("5","3"))`: `4,` HOLDS, `,9` HOLDS, `4,1` HOLDS, `5,` FAILS, `,3` FAILS, `,` FAILS.
- `((a, b): ~("5","3"))` (the `!` identity's right side): `4,` FAILS, `,9` FAILS, `4,1` HOLDS, others FAILS.
  The product domain {0..9}^2 meets S, so the parked qualifier says the identity applies; it parts on `4,` and `,9`.
- `!(math.add($a, $b) ?: <3)`: `4,` HOLDS, `,3` HOLDS, `2,2` HOLDS, `,2` FAILS, `1,1` FAILS; `(math.add($a, $b): ~<3)`:
  `4,` FAILS, `,3` FAILS, `2,2` HOLDS. The image {0..18} meets <3; parts on `4,` and `,3`.
GENERAL FORM the subject misses: an absent part stands for D(part); a left part L = f(parts) holds iff some completion
of its absent parts by members of their D puts f in S. For each presence pattern this is a set S' over the PRESENT
parts (S' = {p : exists d in D, f(p, d) in S}), computable at compile time as a SET though not a constant answer;
all-absent is the corner where S' is a truth value (today's sentences). `!(L ?: S)` = `(L: ~S)` holds exactly on the
all-present slice plus the slices where S' is empty — so the `!` qualification is per presence slice, not per whole
domain. The parked piece's "three facts derived" is true for one label only (where there is one presence slice).
A `$` read in the set (the line "A read in the set", refused) is the SAME projection with the read as a present part:
that refusal and this residual are one mechanism (an UNLOCK: the read-in-set refusal lifts on the same machinery;
TRIGGER: the first program that meets the refusal).

### GENFORM-3 CONFIRMED (design; effort: one clause in the ruled bullet naming the context the domain is taken over, a manager reading; blast: core.md:1766 absent-domain bullet, optional-general's echo, `pcrec.test.never` on such entries) — "some match of the pattern" does not say in which mode or text context; a lookbehind outside the stretch makes the domain mode-dependent
Pattern `/(?:(?<=a)(?<h>\d))?x/`. K.domain (WHOLE over the pool 'a'+digits+'x', n<=3) -> [] : no WHOLE match can set
h (the lookbehind at the stretch's start sees nothing). Yet SEARCHED `a3x` -> `3x`@1 with h = `3`, FIND-ALL `a3x a7x` ->
[`3x`@1 h=3, `7x`@5 h=7] (control lambda True). So "the values the label holds in some match of the pattern" is {} if
the matches are WHOLE stretches and {0..9} if a match may sit inside a larger text. `(h ?: <5)` on WHOLE `x` then
FAILS with `pcrec.test.never` ("a label no match can set has none"; warnings table "a test on a label no match can set
included") under the first, HOLDS under the second; SEARCHED `bx` parts the same way. Neither reading is printed;
the "decided once at compile time" phrase forbids a per-mode domain unless stated. Sibling: core.md:1112 and the
warnings row "a label no match can set" have the same unstated context (a label settable only in a searched context:
warn or not?). Leaning to propose: the domain is over every context the program's mode admits (the text around the
stretch included where the mode reads it) — which is also the only reading consistent with the owner's
"applying a lookaround over a pattern" (the lookaround reads the surrounding text).

### GENFORM-4 CONFIRMED (design; effort: one clause "the pattern = the final pattern, its `&` operands and lookarounds applied" + one line; blast: the ruled bullet core.md:1766-1770, optional-general :1844, parked piece's D) — whether an `&` PATTERN operand narrows the domain is unstated; the owner's own words say it does, the text's "the pattern ... conditions excluded" reads as P alone
`&` operands are patterns, not conditions (core/filters/and: "A condition written in an `&` chain stands after every
pattern operand"), so "conditions excluded" does not settle them. Program `/(?<h>\d)?x/ & /[5-9]?x/ & (h ?: <5)`.
K.domain over P alone `(?<h>\d)?x` -> '0'..'9'; over the intersection (modelled `(?=[5-9]?x$)(?<h>\d)?x`, a lookahead
standing for the WHOLE-mode `&`) -> '5'..'9' (pool digits+x, n<=2; witness `x` length 1). WHOLE `x` (h absent; the
intersection admits `x`): domain-of-P HOLDS (0 serves); domain-of-the-final-pattern FAILS, `pcrec.test.never`. The
owner: "applying a lookaround over a pattern to get the final pattern. ultimately, thats what the intersection
operation is" — i.e. the domain is the label's values in the INTERSECTED (final) pattern, and a lookaround inside P
(the printed "A group narrowed by its context") and an `&` operand outside it are ONE case. The documents never say
"final pattern" or "intersection" in the domain sentences (grep `intersect` core.md: only :1800, the domain∩S use),
and building_blocks' "the set manipulation" rows (:356-:358) do not point at the domain. GENERAL FORM: the domain of a
label is the projection, onto that label's text, of the final pattern (every `&` operand and lookaround applied,
conditions excluded) in the program's mode (GENFORM-3) — the same product the engine builds. SIBLINGS: a label
inside a filter operand (`P & /(?<h>\d)?x/`, B's labels joined) whose domain P narrows; a label in a definition
composed into a larger program (the domain is per USE site, not per definition — unstated: a library macro's `?:`
changes answer by where it is placed).

### GENFORM-5 CONFIRMED (design/maintenance; effort: one edge set on one block row + the carried note; blast: building_blocks.md:207 defaults-optional, its block_check data) — the owner's "this is part of the functionality we need to build" moved no block edge: defaults-optional depends on condition-record ONLY
building_blocks.md:207 `| defaults-optional | the default h = v and the optional entry ?: | condition-record | pred |`;
the fold's carried note (:38-:41) says "no block, edge or category moved". Under (a) deciding `?:`'s absent case needs
the label's value set over the final pattern (lookarounds and `&` operands applied: GENFORM-4), i.e. the product
(checker-product, lookahead-obligation, tag-edges/label-tags-runtime for "the values it holds at the read") and a
finite/interval set meet (enumerate-finite or numeral-range-set; optional-edges' interval and budget), plus
arithmetic for computed values. None is an edge of defaults-optional, so the blocks checker's 8/8 green cannot see
the dependency the owner named. Either the row gains the edges (or a new "label-domain" block between the product
and defaults-optional, which is also the shared analysis of GENFORM-7 / the parked piece's third unlock), or the
note says why not.

### GENFORM-6 CONFIRMED (doc; effort: name the four, and the remedy spelling or a pointer; blast: parked.md:569-:572 only) — of the parked piece's two non-trivial triggers, one cannot be checked ("the four warnings" names none) and the other fires into a refusal whose stated remedy cannot be written
(i) parked.md:571 "one compile-time 'values of an expression' analysis serving `?:` and the four warnings. TRIGGER: the
first of them built": no document names the four (grep "four warnings" over the seven documents: this line only). The
warnings table (core.md:3591-3611) has value-fixed rows `pcrec.test.never`/`pcrec.test.always` (ONE row, two names),
`pcrec.default.unused`, `pcrec.label.unset`, `pcrec.match.never` ("an arithmetic result that is nothing"), and the
value-left "fixed at compile time" case (core.md:1744): four, five or six by how one counts, and `default.unused` is
structural, not value-derived. "The first of them built" cannot be evaluated until the set is named.
(ii) parked.md:569 "the first GENFORM-6 refusal" resolves (its gloss names optional-edges' compile error by ability,
core.md:1804-1806: held) — but that refusal "asks for an explicit default", and core_details.md:2251 records "how a
default is spelled for a part inside a computed value is NOT STATED". So the trigger can fire, but the program that
meets it has no way to obey the message: the unlock (per-part D) is the missing spelling, i.e. the refusal's remedy
today is unspellable for exactly the computed-value case the unlock names. State the remedy's spelling (or that the
refusal names `?:`-free rewriting) beside the rule; the trigger text should not cite a review id (GENFORM-6 is a
review artefact, its file denied to readers of the subject) but the rule's own tag.

### GENFORM-7 CONFIRMED (design, parked; effort: one word in the parked statement — "an absent part stands for a set D under a quantifier, `some` for `?:`" — and its two consequences; blast: parked/ideas/absent-set, parked/ideas/default-set's unlock) — the general form omits its QUANTIFIER; with it the form is closed under `!` and covers default-set's every-value half, without it neither
The parked statement fixes "some member of D is in S" (existential). (1) `!` turns it universal: `!(h ?: S)` is "present
and outside S, or absent and EVERY member of D outside S". That single De Morgan line IS the two qualified `!`
sentences of optional-entry (core.md:1774-1777) with no case split: run over three domains (pattern, D from K.domain,
pool digits+x, n<=3; lambda A = not(exists-form), lambda B = forall-form over ~<5):
`/(?<h>\d)?x/` D=0..9: WHOLE `x` F/F, `3x` F/F, `7x` T/T (= the printed "Under `!`" line); `/(?:(?<h>\d)(?<=[5-9]))?x/`
D=5..9: `x` T/T, `3x` F/F, `7x` T/T; `/(?:(?<h>\d)(?!))?x/` D={}: `x` T/T; SEARCHED and FIND-ALL equal in all three.
So the parked claim "the `!` qualifications become derived" holds only once the form names its quantifier and its
dual; as written (existential only) the derivation needs the case split it claims to remove. (2) parked/ideas/
default-set (parked.md:26) asks for "an every-value form: a missing field means ... does not matter" — the
UNIVERSAL reading. The first unlock ("default-set becomes an explicit D") delivers only its `some(…)` half; and
"with neither D is empty" is right ONLY under `some` (under `every`, D = {} is vacuously true: the plain entry would
hold on an absent label). GENERAL FORM: an absent part stands for (Q, D), Q in {some, every}; default D={v} (Q moot),
`?:` (some, domain), plain (some, {}); `!` maps (some, D, S) to (every, D, ~S). UNLOCK: default-set's every-value
form as (every, D) and `!` stated once. TRIGGER: default-set's own trigger, or the first `!` sentence over a joint or
value (GENFORM-2's slices), whichever first.

### GENFORM-8 SUSPECTED (maintenance/evidence; effort: one model limit line + one witness; blast: DOMAIN142 / the kit's domain(), no printed answer today) — for "a label of several groups, the values it holds at the read", a libpcre2-computed domain reads PCRE's capture, which the pcrec label rule overrides; the evidence cannot reach the case the ruled bullet names
core.md:1108-1111 (looped-compare): "A name set before a loop and inside it does not survive the loop:
`/(?<h>\d)(?:,(?<h>\d))*/` on `7` leaves h unset". So under (a), `/(?<h>[0-4])(?:,(?<h>[5-9]))*/` has domain {5..9} at
the end read (the first group's values never reach it) and h is ABSENT on `3`: `(h ?: <5)` FAILS on WHOLE `3`, `(h ?:
>6)` HOLDS — although libpcre2 captures h = `3` there. The kit cannot even compile it: `(?J)` duplicate names raise
"non-unique substring name" in pcre2h's name read, and without `(?J)` "two named subpatterns have the same name"
(both run). Branch reset `(?|(?<h>[0-4])a|(?<h>[5-9])b)?x` works (domain over pool '09abx' = ['0','9'], the union:
held). Confirm by: a pcrec-semantics domain (per-pass reset) for the separated-list pattern; until then the model
limit "domains read through libpcre2 captures, not pcrec's loop reset" belongs in the evidence CLAUDE.md, and a
printed line for a two-depth label would pin the bullet's "at the read".

## PROBED-AND-HELD

- CONTROL: `/(?<h>\d)?x/` with test True reproduces the bare pattern (WHOLE x/3x/7x/ax = T/T/T/F); `/(?:(?<h>\d)(?!))?x/` and `/(?:(?<=a)(?<h>\d))?x/` controls likewise (4 + 2 + 2 cases).
- Narrowed domain (printed "A group narrowed by its context"): K.domain = 5..9; `(h ?: <5)` reproduces the printed line in all three modes (WHOLE 3, SEARCHED 1, FIND-ALL 1); min witness length 1, pool n<=3. HELD.
- Empty domain (`(?:(?<h>\d)(?!))?x`): domain []; `(h ?: <5)` never, `!(h ?: <5)` always; the warnings row (core.md:3593, "a label no match can set included, `:` and `?:` alike") and looped-compare (core.md:1112-1114, `pcrec.test.always` under `!`) state the warning at both polarities. HELD (2 modes x 2 forms).
- `!` identities over a SINGLE label, as qualified (core.md:1774-1777): hold on all three domains (full, narrowed, empty) — 9 WHOLE cases + SEARCHED/FIND-ALL equality, 3 patterns. HELD.
- defaults line core.md:1977 ("any value of h's domain in the set serving"): correctly qualified. HELD (its "0" example is right for its printed pattern).
- Several groups by alternation / branch reset: domain is the union (['0','9'] over pool '09abx', n<=3). HELD.
- Lookaround narrowing from OUTSIDE the group (lookbehind after it, `(?<![0-4])` shape; `&` operand as lookahead): domain narrows to 5..9 in the kit — consistent with (a) for lookarounds inside P; for `&` operands see GENFORM-4.
- Trigger "GENFORM-6 refusal" resolves to optional-edges' by-ability compile error (core.md:1804-1806). HELD (remedy issue: GENFORM-6). Trigger "its own" resolves to parked/ideas/default-set's Trigger line (parked.md:31). HELD.
- Joint identity `((a, b) ?: S)` = `(a ?: "5", b ?: "3")` under the D-form: both lambdas agree on the printed WHOLE cases (it is the product); the record/joint identity HELD; only `!` parts (GENFORM-2).
- Counts: 8 findings (6 CONFIRMED, 1 CONFIRMED doc on triggers, 1 SUSPECTED); probes probe1-4.py in this dir; ~60 kit evaluations.

CRITIC COMPLETE
