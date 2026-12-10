# CRITIC SIMULATE: predfold1132 (r116)

## Findings

### SIMULATE-1 CONFIRMED (class: maintenance / evidence; effort: S; blast radius: the evidence engine RESOLVE1132, no printed line today)
RESOLVE1132's widening is unsound for an `&` side that holds a lookaround: `Place1132.__init__` builds
`self.prefilter = [(?i:SIDE) for every positive side]` and `member()` rejects a text failing it BEFORE trying the
re-casings. That assumes widen(A & B) is inside (?i:A), false for a negative lookahead. The subject's rule
(core.md:2287, core/holes/resolve: "a text holds iff some re-casing of it is a member of the resolved result")
gives `xab` HOLDS for `/(?i)${/x(?!ab)../ & /x.*/}/` (the re-casing `xAb` is a member of both sides as written);
the model says FAILS.
Repro: SIMULATE/work/drills.py (execs the model's RESOLVE1132 block verbatim, s1132 off) against an independent
brute force (SIMULATE/work/lib.py AMP): pool alphabet `xaAbB`, lengths 0..4 (781 texts): WHOLE differs on 4
(`xab`, `xaB`, `xAb`, `xAB`); every other drill (complement with the flag outside and inside, nothing, a nullable
result `/(?i)a${/x?/ & /X?/}b/`, the empty set by complement, `[a-z]+ & ~[A-Z]+`) differs on 0.
No printed line has a lookaround inside a widened `&`, so no printed answer is wrong; but RESOLVESWEEP1132 and
any later line with such a side would print the PCRE-rule answer where the ruled widening answer is due. Fix
shape: drop the prefilter for sides with a lookaround (or entirely; it is an optimisation), and add a plant.

### SIMULATE-2 CONFIRMED (class: OWNER QUESTION; effort: n/a; blast radius: core/holes/resolve, lib/modifiers/any-case, core/principles/meaning-not-spelling)
Under an explicit `i`, one set gives different answers depending on whether it is spelled as one regex text or
as an `&`. Line 2 of resolve-then-insert rules this split (record_tonight.md: "PCRE's rule where it is regex
text, and widening by case where it is the result of `&` or `~`"), and he was told one negative-lookahead case
(`(?i)` over `/x(?!ab)../` refuses `xab`). He was not told that the split also hits a POSITIVE lookahead, or
his own row three spelled as one regex. core.md:29-30 (meaning-not-spelling: "the semantic rules should not not
depend on the spelling of the regex but on the resulting (graph, behavior, semantics, string set)", "if it is
possible") is not cited by core/holes/resolve.
Runs (libpcre2 harness, pcre2h.P2; python re agrees):
- `any_case(/(?=[a-z])[A-Z]x/)`, its body `(?i:(?=[a-z])[A-Z]x)`: WHOLE `ax` HOLDS, `AX` HOLDS, `Ax` HOLDS /
  SEARCHED `-Ax` `Ax`@1 / FIND-ALL `ax 7x AX` [`ax`@0, `AX`@6].
- `any_case(/[a-z]x/ & /[A-Z]x/)` (library.md:293, as printed): WHOLE `ax` FAILS, `AX` FAILS / SEARCHED `-Ax`
  FAILS / FIND-ALL `ax 7x AX` [].
- Without a flag both arguments match nothing (`/(?=[a-z])[A-Z]x/` as a program: FAILS everywhere).
- Likewise `/(?i)${/x(?!ab)../}/` refuses `xab` (core.md:2294) while `/(?i)${/x(?!ab)../ & anything}/` holds on
  it (the widening; `anything` is `[\s\S]*`, lib/sets/anything), so `& anything` is not neutral under `i`.
The question in plain words: his reason for row three was "Wouldn't the two literals be intersected first then
the result (nothing) be sent to any case?". A writer who spells the same "nothing" as one regex with a
lookahead gets `ax` and `AX` back. Is that acceptable (regex text is PCRE's, full stop), or should it be printed
as a known split beside meaning-not-spelling's "if it is possible"?

### SIMULATE-3 CONFIRMED (class: doc / answer; effort: S; blast radius: lib/modifiers/any-case statement, library.md:269)
The statement of any_case says something its own body does not do. library.md:269: "rx resolves to one pattern
and the body's explicit `i` applies to it, so a text holds iff it is a member of rx up to letter case, unless rx
writes its own flag." For regex text the body applies PCRE's rule (library.md:276, "regex text by PCRE's rule";
core.md:2286), and with a lookaround that is not "a member up to letter case":
- `any_case(/x(?!ab)../)`, its body `(?i:x(?!ab)..)` (pcre2h): WHOLE `xab` FAILS, `xAb` FAILS, `xcd` HOLDS /
  SEARCHED `xab xAb` FAILS / FIND-ALL `xab xAb xcd` [`xcd`@8]. By the statement, `xab` and `xAb` HOLD, because
  `xAb` is a member of `/x(?!ab)../` as written.
- `any_case(/(?=[a-z])[A-Z]x/)`: rx has no member, so by the statement nothing holds. The body holds WHOLE on
  `ax`, `AX`, `Ax` / SEARCHED `-Ax` `Ax`@1 / FIND-ALL `ax 7x AX` [`ax`@0, `AX`@6] (SIMULATE-2).
The details entry's rejected line has the same over-claim. Its "rows two and three keep the native column's
answers, now derived from the body" is true of the two rows, but the native sentence it quotes ("a string equal,
up to letter case, to a member of rx") is what the statement now asserts in general. Fix shape: limit the "iff"
to the result of `&`/`~` (and to regex text with no lookaround), or say "PCRE's caseless match where rx is regex
text". Rows one to three and the four printed lines are right as printed (PROBED-AND-HELD).

### SIMULATE-4 CONFIRMED (class: doc; effort: S; blast radius: core/holes/resolve's last printed line, core.md:2295, and the "regular" reading's evidence)
The witness for the line-4 compile error is a regular language. The line reads `/(?i)${/([a-z])\1/ & /[a-z]{2}/}/`:
"an `&` under an explicit `i` whose sides are not regular (a backreference) cannot be formed into one pattern".
The reading it rests on is core.md:2288, "the manager's readings: "regular"", from record_tonight.md: "every
side of the `&`/`~` has an automaton (no backreference, ...)". But `([a-z])\1` is the finite set `aa|bb|..|zz`,
which has an automaton: python re finds 0 differences between the two over 781 texts on `aAbz1`, lengths 0..4.
The pair has a pattern and a widened answer: by the subject's own widening, WHOLE `aa`, `aA`, `AA` HOLD and `ab`
FAILS. PCRE's `(?i)([a-z])\1` gives the same. So the printed error is a limitation by spelling (a backreference
is refused on sight), not "cannot be formed". The doc's parenthesis equates "has a backreference" with "not
regular", and the evidence's "SUPPORTED for the backreference" (core_details, the resolve entry's readings) tests
only that syntactic rule (BACKREF1132 is a regex over the text).
Fix shape: pick a witness that really has no automaton, `([a-z]+)\1` (squares), or reword to "a backreference,
refused as a limitation whether or not its language is regular" (the conservative-first stance). Which of the two
the reading means is the manager's call, not the owner's.

### SIMULATE-5 CONFIRMED (class: OWNER QUESTION; effort: n/a; blast radius: core/holes/resolve line 2, core/holes/flags/in-filter, lib/modifiers/any-case row one)
The `A & A` conundrum he dropped resolve-then-wrap over on 2026-11-19 is back, and the subject does not decide it.
COND-FAMILY.md (the entry before "2026-11-19 OWNER RULING — flags-in-filter confirmed", about lines 6119-6123),
told to him then: "A closure of the resolved result cannot see a `(?-i)` that was spent in resolving: A :=
`/(?-i)ab/`, `/(?i)${A}/` refuses `AB` (ruled), while `/(?i)${A & A}/`, resolved then wrapped, would accept it:
one set, two spellings, two answers (against meaning-not-spelling)". His answer: "That's a good one! ... i cannot
think of a different solution" (the flags-in-filter confirmation). core_details.md (in-filter entry, rejected)
still gives that collision as the reason. Resolve-then-insert re-adopts resolve-then-wrap (line 3 replaces
"each side takes the flag first"). Nothing in record_tonight.md shows the `A & A` case was put to him again.
Under the subject's stated rule the cell resolves as follows. core.md:2287: "a text holds iff some re-casing of
it is a member of the resolved result"; core.md:2283 resolves each literal "a flag it writes winning". So
`A & A` resolves to {`ab`}, then widens:
- `/(?i)${A & A}/` (independent brute force, SIMULATE/work/aa.py): WHOLE `ab` HOLDS, `AB` HOLDS, `aB` HOLDS /
  SEARCHED `x AB ab` `AB`@2 / FIND-ALL `ab AB Ab` [`ab`@0, `AB`@3, `Ab`@6].
- `/(?i)${A}/` (regex text, PCRE2): `AB` FAILS / SEARCHED `x AB ab` `ab`@5 / FIND-ALL [`ab`@0].
- So `any_case(A & A)` holds on `AB` while row one, `any_case(/(?-i)ho/)`, gives "`ho` only".
Line 2's own clause, "A flag the pattern writes for itself still wins", can be read to refuse `AB` (a side's
`(?-i)` still wins inside the widened result) or to admit it (the `&` result writes no flag; the side's flag was
spent in resolving, as "The exclusion is resolved case-sensitively and the widening brings it back"). The two
readings give opposite answers. The evidence model silently takes the first (SIMULATE-6).
The question in plain words: with A := `/(?-i)ab/`, should `/(?i)${A & A}/` match `AB`? You called this "a
fantastic conundrum" on 19 November and kept the old rule because of it.

### SIMULATE-6 CONFIRMED (class: maintenance / evidence; effort: S; blast radius: RESOLVE1132 and every check built on it, RULE1132, RESOLVESWEEP1132, PLANTS1132; same root as SIMULATE-1)
RESOLVE1132 applies a rule nobody stated. Its header (model lines 18-26) and the readings (core_details, the
resolve entry, "SUPPORTED, RUN ... brute force over every re-casing") state one rule: "a text holds iff SOME
RE-CASING of it is a member of the resolved result". The code adds a second test, `Place1132.prefilter`
(model.py:277, 282): a widened text must also fullmatch `(?i:SIDE)` for every positive side not from a
case-insensitive file. That test decides an open cell. With A := `/(?-i)ab/`:
- the model gives `/(?i)${A & A}/`: WHOLE `AB` FAILS, `aB` FAILS / SEARCHED `x AB ab` (5, 7) / FIND-ALL [`ab`@0];
- with `m.prefilter = []`, the stated rule alone: `AB` HOLDS, `aB` HOLDS / SEARCHED (2, 4) / FIND-ALL [`ab`@0,
  `AB`@3, `Ab`@6], the same as the independent engine; `any_case(A & A)` likewise.
So the evidence answers SIMULATE-5's owner question one way without saying so. The same prefilter also gives
the lookahead mis-answer of SIMULATE-1. It changes no printed line today: every printed widened `&` has positive
sides with no `(?-i)` and no lookaround, so `(?i:side)` is a superset there. Re-run of the printed set with the
prefilter off: 2292, 2293, 2514, 2515, lib 292, 293 are unchanged (my independent engine has no prefilter and
matches all six, PROBED-AND-HELD). Fix shape: delete the prefilter, or state it as a reading, with a plant for
each of its two effects.

## PROBED-AND-HELD

All scripts are in SIMULATE/work/ (extract.py, audit.py, lib.py, run_a..run_e.py, drills.py, aa.py). Python is run with -I. libpcre2 is reached through TREE/docs/dev/lanes/rxmodel_evidence/pcre2h.py.

- MOVE AUDIT (b), HELD. Every printed answer line in all six documents, BASE against SUBJECT, keyed by program:
  744 programs in BASE, 760 in SUBJECT (core 587->602, core_details 98->98, library 108->109, library_details
  15->15, parked/parked_details 0->0 parsed). There is also a raw diff of every line containing WHOLE.
  - Exactly two printed answers moved HOLDS->FAILS: `/(?i)${C}/`, C := `/[a-z]x/ & /[A-Z]x/` (core.md:2509->2515),
    and any_case row three (library.md:285, "The candidate body" HOLDS, -> library.md:293 FAILS; the native line
    "the same call", which already printed FAILS, is removed).
  - No other printed answer moved. The rest are ADDED lines only: core 1353-1355, 2292-2295, 2779-2780,
    2964-2969; library 290-292. Two lines were relabelled with the same answers ("candidate body"->"body";
    pair(A) "Counted in the text"->"Counted where set").
  - Details lines changed only by SUPERSEDED tails (library_details 329, 332).
  - No surviving line prints a sides-first answer. Searched for `(?i`/`@options(i`/`any_case` beside `&`/`~` in
    all six files, SUPERSEDED history excluded.
  - Lines that should have moved under counted-where-set: none printed in BASE (no BASE line put a group question
    or an index through a body placing its argument twice).
- (a) Printed lines under `i`, run independently (pcre2 harness and python re both): 14 regex-text programs, 28
  runs, all OK. They are core 302, 303, 304, 2294, 2405, 2490, 2491, 2492, 3078 and library 154, 213, 214, 290,
  291. Witness lengths 2..23.
- (a) `&`/`~` under an explicit or weak `i`, by an independent brute-force widening (no prefilter): 8 lines, all
  OK. They are core 2292, 2293, 2514, 2515, 2516, 2517 and library 292, 293. Lengths 2..23.
- (a) Label lines through the pcre2 callout harness, numbered groups per setting: 79 printed lines across
  run_b/run_d/run_e, all OK after shape fixes. They cover binding-prefix, warning-count, call-prefix,
  argument-default, one-use-read, gates, argument-place, caller-label, forwarded-place, two-caller-names,
  label-variables, reference, reference-call and argument-labels: every `twice(`/`pair(`/`D(x=)`, every `=n`
  reference argument, every `some(@` and every index `[k]` through a prefix in the touched pieces. Lengths 1..32.
- (a) Complement and and-in-hole lines (core 1909-1912, 1928, 1705, 1948, 2012, 2686): 9 OK. Lengths 1..26.
- (a) ADDED compile-error lines (core 2295, 2965, 2968) agree with their rule sentences: reference-forms lines 1
  and 3, and resolve line 4 as the manager reads it. SIMULATE-4 is about 2295's witness, not its error.
- Drills against the model's RESOLVE1132, executed verbatim, on pools of 0..3 or 0..4 letters (64 to 1,555
  texts):
  - complement with the flag outside: 0 differences; with the flag inside: 0;
  - nothing (`[a-z]x & [A-Z]x`): 0; empty by complement (`/a/ & ~/a/`): 0;
  - nullable result `/(?i)a${/x?/ & /X?/}b/`: 0 (`ab` only; the sides-first control differs on 8, so the control
    can fail);
  - `[a-z]+ & ~[A-Z]+`: 0;
  - negative-lookahead side: 4 differences (SIMULATE-1).
  SEARCHED/FIND-ALL agree on all five subjects (differences were only the model's span-tuple format).
- The record's "negative lookahead 4 of 781" is reproduced: alphabets `xaAbB` and `xabAB`, lengths 0..4, the
  same four texts. A positive lookahead also differs, `(?=a)A` on 2 of 781 (SIMULATE-2).
- The model, run LIGHT in SIMULATE/modelrun: `predfold1132_model: 9 checks, 0 failed`, as the coordinator found.
- SUSPECTED, another lens's root (FIXIND): core_details, in-filter entry, rejected, "resolve the expression on its
  own, then insert the result wrapped ... dropped by him" is now the ruled shape and is not marked as reversed.
CRITIC COMPLETE SIMULATE
