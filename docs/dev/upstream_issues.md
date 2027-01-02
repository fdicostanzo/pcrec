# Upstream issues — suspected bugs & divergences in other engines

Findings about OTHER regex engines (PCRE2, python `re`, ...) discovered by
pcrec's differential tooling. Tracked here so they aren't mistaken for pcrec
bugs, so oracle exclusions have a citable rationale, and so genuine bugs can
be reported upstream. One entry per finding.

**Filing state of every PCRE2 bug here (2026-12-27; owner: "Let's track that they've been filed so we don't reconsider later").**
Read this table before proposing a report; keep it current when an entry is added or an issue moves. `scripts/upstream_watch` follows the open ones.

| entry | upstream | state |
|---|---|---|
| U18 | #1034 (ours) | fixed in 10.50 (run) |
| U23 | #1078 (others) | fixed in 10.50 |
| U25 | GHSA-9qww-pwc4-77qq | fixed in 10.48 |
| U26 | #1072 (ours) | open |
| U27 | #1074 (ours) | open |
| U29 | #960 (others) | open |
| U9, U30, U32 | #1100 (others), fix proposed in PR #1123 | open |
| U31 | #1099 (others), fix proposed in PR #1125; the same mechanism by reading | open |
| U24 | #1130 (others) | open |
| U1 | #1218 (ours) | open, filed 2026-12-27; fails in 10.50 (run) |
| U22 | #1219 (ours) | open, filed 2026-12-27; fails in 10.50 (run) |

`reported-by-others` = do not file again. Status values: `suspected-bug` (worth reporting upstream) |
`divergence-by-design` (documented/intentional difference; constrains our
oracles) | `not-a-bug` (looked suspicious, resolved as correct behavior).

---

## U1 — PCRE2 10.46: `{0}`-quantified anchor group wrongly anchors the pattern

- **Status**: suspected-bug, FILED 2026-12-27 as PCRE2 #1218 (ours), open. Smallest form: `(|^){0}b` on `ab`,
  no match by interpreter and JIT, `PCRE2_NO_START_OPTIMIZE` included; right is (1,2), as Perl 5.40 and Python say. Still in 10.50 (run 2026-12-27; `/I` shows "Overall options: anchored")
- **Upstream, 2026-12-27**: a maintainer calls it "a regresion": PCRE 3.9 (2002) answers `(|^){0}b` on `ab` rightly. They suggest a
  bisection, to learn when and why it broke, before a fix. No fix yet.
- **Found**: 2026-08-09, M2.5 differential fuzzer (seed 2), minimized by the
  fuzzer agent; independently verified against `libpcre2-8.so.0` 10.46.
- **Repro**: pattern `(()|^){0}[b]` vs subject `"0b"` → PCRE2: nomatch
  (rc −1, genuine); pcrec and python `re`: match [1,2). Since `X{0}` is
  zero-width dead code, the pattern is semantically `[b]`.
- **Isolation**: `(^){0}[b]` agrees (matches); wrapping the anchor in an
  alternation `(()|^){0}` triggers it; a non-anchor branch `(()|a){0}[b]`
  does not; `{0,0}` behaves like `{0}`. Reading: PCRE2's static
  start-anchor optimization treats the never-executable `^` branch as
  anchoring the whole pattern, then never tries later offsets.
- **Impact on pcrec**: none on correctness; fuzz.py classifies this shape
  into a `pcre2_quirk` bucket (intentional divergence, does not fail runs).
  Regression coverage: tests/base/fuzz_regressions.rxt (python-verified).
- **Sibling (2026-12-25, review r364 F7)**: `(?:(|.*?k){0})b` vs `"abab"` → libpcre2 10.46: nomatch; with
  `PCRE2_NO_DOTSTAR_ANCHOR` it finds [1,2), which pcrec answers: a leading `.*` in a dead `{0}` branch anchors
  the pattern to line starts, as `^` does above. The option is the fix on the oracle's side.

## U2 — python `re`: bare `{,}` treated as `{0,}` (PCRE2/Perl treat as literal)

- **Status**: divergence-by-design (python documents that an omitted bound
  defaults; PCRE2 10.46 verified to treat `a{,}` as the four literal chars —
  `{,n}` WITH a digit is a quantifier in both since PCRE2 10.43).
- **Repro**: python `re.search('a{,}', 'aaa')` → (0,3); PCRE2 oracle
  `a{,}` vs "aaa" → nomatch. pcrec follows PCRE2 (literal).
- **Impact**: python cannot oracle `{,}` cases → `# pcre2-only` marker in
  the corpus (tests/base/fuzz_regressions.rxt).

## U3 — python `re`: `pos` past end-of-string clamps for nullable patterns

- **Status**: divergence-by-design / doc gap (python docs don't specify
  `pos > len` behavior; PCRE2 rejects a start offset past the subject end).
- **Repro**: python `re.compile('a*').search('bb', 3)` → matches (2,2);
  PCRE2 and pcrec (documented contract in lib/pcrec.h): no match when
  startpos > n.
- **Found**: 2026-08-09, M2.4 coverage agent building startpos corpus.
- **Impact**: those startpos cases carry `# pcre2-only`; verified against
  the real binary through the harness instead.

## U4 — PCRE2: match-limit (rc −47) on catastrophic-backtracking shapes

- **Status**: not-a-bug (documented PCRE2 resource safeguard), recorded
  because it silently poisoned our oracle once.
- **Repro**: `(((b{0,})){2,}){0,}$` vs a 'b'-run subject → pcre2_match
  returns −47 (MATCHLIMIT), which is not a nomatch verdict. pcrec's DFA
  answers instantly (no backtracking).
- **Impact**: tests/fuzz/pcre2_oracle.c distinguishes rc −1 (nomatch) from
  other negative codes (`mlimit`, treated as inconclusive, never compared).
  Any oracle comparing against a backtracker must do the same.

## U5 — python `re`: repeat counts above 65535 are accepted (PCRE2 error 105)

- **Status**: divergence-by-design (the two engines simply have different
  ceilings). PCRE2's is 65535; python 3.14's is **4294967294** (2^32 − 2), and
  above that it raises `OverflowError` rather than `re.error`.
  The round number 4294967296 stood here first, inferred from python's own
  "repetition number is too large" message rather than measured, and an R7
  critic caught it: `a{4294967294}` compiles, `a{4294967295}` does not. Two
  off, in four files, from exactly the habit this document exists to break.
- **Repro**: `re.compile('a{65536}')`, `a{100000}`, `a{0,65536}`, `a{,65536}`
  and `a{99999999999999999999}` all compile in python 3.14; libpcre2 10.46
  answers error 105 "number too big in {} quantifier" to every one. pcrec
  follows PCRE2 (K5, fixed 2026-08-10).
- **Found**: 2026-08-10, FIX-1, while looking for a corpus home for K5.
- **Impact**: python cannot oracle these, so the seven K5 blocks in
  `tests/base/syntax_errors.rxt` carry `# pcre2-only` and are verified against
  libpcre2 by hand plus `tests/reject/` for the diagnostic. `a{65536,1}` is
  the one exception and needs no marker — python rejects it too, though for a
  different reason (its clamp makes the pair look out-of-order).
- **A second-order hazard worth naming**: the 20-digit form raises
  `OverflowError`, which is NOT an `re.error`, so an unmarked block would
  crash `verify_rxt.py` rather than fail it. The marker also avoids that.

## U6 — python `re`: no whitespace allowed inside `{m,n}` (PCRE2 allows space/tab)

- **Status**: divergence-by-design (a flavour difference). PCRE2 10.46 follows
  Perl 5.34 and skips SPACE and TAB in each of the four gaps inside a repeat
  quantifier; python `re` reads any whitespace there as ending the quantifier,
  so the whole brace becomes literal text.
- **Repro**: `re.compile('a{ 1}').search('a')` → `None`, and it matches the
  five literal characters instead; the PCRE2 oracle answers `match 0 1` for
  the same pattern and subject. Same for `a{1 }`, `a{1, 2}`, `a{1 ,2}`,
  `a{<TAB>1}` and every combination of the four gaps. pcrec follows PCRE2
  (K8, fixed 2026-08-10).
- **Found**: 2026-08-10, R7's spec critic, generating the brace space
  combinatorially rather than listing it.
- **Impact**: python cannot oracle the tolerated forms, so the K8 block in
  `tests/base/bounded_repeats.rxt` carries `# pcre2-only`. The COMPLEMENTARY
  cases — the bytes PCRE2 does not skip, and whitespace inside or in place of
  a number — are where python and PCRE2 agree, so those stay python-verified
  and are the more valuable half: they are the over-reach guard.
- **This is the third instance of one shape**, after `\v` and the POSIX
  collating elements: python agrees with a pcrec bug, so a python-verified
  corpus certifies the divergence instead of catching it. Each time, the thing
  that found it was an instrument that does not use python.

---

Maintenance: add an entry whenever differential tooling implicates another
engine; update status when reported/resolved upstream. Cross-reference from
docs/testing.md (oracle exclusions) and tests/fuzz/README.md.

## python `re` vs PCRE2: `\v` is a different construct in each (2026-08-09)

Not a bug in either engine — a flavour difference, recorded because it defeated
our base-tier oracle.

- **PCRE2**: `\v` is a character TYPE, "vertical white space". Measured against
  libpcre2 10.46 via `tests/fuzz/pcre2_oracle.c`, it matches 0x0a, 0x0b, 0x0c,
  0x0d and 0x85.
- **python `re`**: `\v` is a character ESCAPE for vertical tab, 0x0b alone
  (verified: `re.search(rb'\v', b'\x0a')` is None).

pcrec followed python and decoded `\v` as 0x0B. Because `verify_rxt.py` uses
python `re`, the corpus expectation `pattern \v / m "\v" 0 1` was oracle-VERIFIED
and wrong against the engine pcrec claims compatibility with. Fixed by routing
`\v` to module 'classes' alongside `\V`, which was already routed there.

**Consequence for the oracle strategy, which is the reason this entry exists:**
where python `re` and PCRE2 disagree on what a construct MEANS, a
python-verified corpus certifies the divergence instead of catching it. The
base tier is still the right first oracle — it is fast, dependency-free and
catches the overwhelming majority — but it cannot be the last word on PCRE
semantics. This is a concrete casualty in support of the M7 libpcre2
differential work, and a reason to run `tests/fuzz/fuzz.py` (which uses the
PCRE2 oracle) against any newly supported construct rather than only against
generated patterns.

Other escapes were checked at the same time against libpcre2 and all agree
exactly: `\a` 0x07, `\e` 0x1b, `\f` 0x0c, `\n` 0x0a, `\r` 0x0d, `\t` 0x09.
`\v` was the only divergence in the escape table.

## U7 — python `re`: `[\8] [\9] [\g] [\k]` are "bad escape" (PCRE2: literal fallback)

- **Status**: divergence-by-design (python 3.7+ deliberately made unknown
  escapes of ASCII letters/digits in a class an error; PCRE2's `check_escape`
  falls back to the literal character — `[\8]` matches `8`, `[\k<n>]` is a
  class of `k` `<` `n` `>`).
- **Repro**: `python3 -c "import re; re.compile(r'[\8]')"` → `bad escape \8`;
  libpcre2 10.46 compiles it and matches exactly `8` (measured over all 62
  `[\c]` single-letter/digit probes plus tails and range endpoints,
  tests/probes/probe_fix3.c, 41 cells, zero disagreements). pcrec follows
  PCRE2 since FIX-3 (K13).
- **Impact**: python cannot oracle the literal-fallback class cells →
  `# pcre2-only` blocks in tests/base/class_escape_fallbacks.rxt (their
  oracle is the probe run against libpcre2 directly). The octal cells
  (`[\1]`, `[\12]`, `[\377]`, `[\400]` error) python agrees on and verifies.

## U8 — python `re`: `(?xx)` has no class-interior byte deletion (PCRE2: `xx` deletes SPACE/TAB before range-parsing)

- **Status**: divergence-by-design (python's flag-letter parser treats a
  repeated `x` as ordinary verbose mode, duplicated and harmless — python
  has no concept of a SECOND, stricter extended mode at all; PCRE2 10.43+
  gives `xx` a distinct, documented meaning: inside a character class it
  additionally deletes SPACE and TAB bytes from the class body BEFORE
  range-parsing, which plain `x`/python verbose mode never does).
- **Found**: 2026-08-12, authoring tests/modifiers/xxmode.rxt for module
  `modifiers` (MOD-0.5c corpus half), while deciding which blocks needed
  `# pcre2-only` — checked directly against python3 `re` rather than
  assumed.
- **Repro**: `python3 -c "import re; re.compile('(?xx)[a- ]')"` →
  `re.error: bad character range a-  at position 6` (python parses the
  class body `a- ` unchanged and rejects the descending range a→SPACE);
  libpcre2 10.46 (measured via tests/probes/probe_mod05.c and a throwaway
  scratchpad extension of it, `pcre2_abi.h`-based) COMPILES the identical
  pattern, because `xx` deletes the SPACE from the class body first,
  leaving `[a-]` — members `{a, -}`, dash literal at the end, no range at
  all. This is the D30 §7 hazard docs/dev/plan_completed.md's [MOD-0.5] step names
  directly (R10/C2-11: `[a- ]` is PCRE2 error 108 at options=0, `(?xx)[a-
  ]` compiles at the exact class-range-endpoint spot `3fca0d8` (SPEC-FA)
  had fixed as a silent-wrong-matcher one commit before the panel that
  found it).
- **Isolation**: the divergence is specifically the CLASS-INTERIOR
  deletion, not `xx` generally — OUTSIDE a class the two engines agree:
  `(?xx)a b` matches `"ab"` [0,2) in both python and libpcre2, because
  python's verbose mode and PCRE2's `x`/`xx` share the same
  outside-class whitespace-skip behaviour (python simply never
  distinguishes `x` from `xx` there). The mirrored hazard cells also
  disagree the same way: `(?xx)[a-\ ]` (escaped space, still significant)
  and `(?xx)[\ -a]` (range SP..a) and tab deletion in `(?xx)[a\tb]` all
  compile differently or identically depending on whether the engine
  implements the class-interior deletion at all.
- **Impact**: python cannot oracle ANY of the class-interior `xx` cells →
  tests/modifiers/xxmode.rxt is entirely `# pcre2-only` (every block, not
  just the discriminating one — the file's own header cites this entry).
  Expectations there are measured against live libpcre2 10.46 with a
  throwaway scratchpad oracle patterned on tests/probes/probe_mod05.c and
  probe_mod05b.c (not committed; those two probes remain the canonical,
  reproducible measurement of the hazard). Outside-class `x`/`xx` lexing
  (tests/modifiers/xmode.rxt) stays python-verified as usual, since that
  half is where the two engines actually agree.

## U9 — PCRE2 10.46: no backtrack into a PRECEDING item after a possessive/atomic BOUNDED repeat of a GROUP

- **Found**: 2026-08-15/16, R24 panel (soundness critic F6), sweeping the
  [ENG-BREP] possessification family with possessive spellings against
  both oracles (docs/dev/reviews/2026-08-15-r24-eng-brep.md).
- **Divergence**: `a?(?:b){0,4}+a` on `"a"` — PCRE2 10.46 reports NO
  MATCH; python `re` (and a hand derivation) give (0,1): the possessive
  quantifier should forbid retreat into ITS OWN loop only, not freeze the
  preceding `a?`. Same result for `(a?)(b){0,4}+a` and the atomic-group
  spelling `(a?)(?>(b){0,4})a`.
- **Isolation**: BOTH conditions are necessary — all of these MATCH in
  PCRE2: `a?b{0,4}+a` (character item, not a group), `a?(?:b)*+a`
  (`*+`, not `{m,n}+`), `x?(?:b){0,4}+a` (preceding optional matched
  nothing), `a??(?:b){0,4}+a` (lazy prefix), `(?:b){0,4}+a` (no
  preceding item). The trigger is a possessive/atomic BOUNDED repeat of
  a GROUP with a preceding backtrack point that actually consumed.
- **Impact**: python-possessive and PCRE2-possessive are NOT
  interchangeable oracles for `{m,n}+`-over-group families — a three-way
  sweep over possessive SPELLINGS in that family will report
  disagreements that are not pcrec's. [ENG-BREP]'s possessification is an
  internal rewrite that never emits `+` (and pcrec refuses the spelling
  today, module `atomic-groups`), so §5.1's pcrec-vs-pcrec differential
  is the primary instrument for a measured reason, not just a ruled one.
  These 3 cells were the only "counterexamples" in the critic's 1,889×300
  capture-focused sweep — all PCRE2-side, none analysis-side.
- **Status**: reported-by-others (issue #1100, the same fault: with `PCRE2_NO_AUTO_POSSESS` all
  three patterns match, run 2026-12-27; do not file, do not reconsider, owner 2026-12-27)
  (classification set by Frank, 2026-08-22: "I think you found an error in
  PCRE2").
- **RULING (D68, Frank, 2026-08-22)**: pcrec KEEPS the derived semantics —
  `a?(?:b){0,4}+a` on "a" is MATCH (0,1), agreeing with python `re` and the
  hand derivation — and DOCUMENTS the deviation from libpcre2 10.46 rather
  than reproducing it. Module `atomic-groups` ([M6.4], shipped the same day)
  is the event that made it reachable. The two cells live in
  tests/atomic_groups/possessive.rxt section 9 beside their three controls,
  python-verified, with a LOUD per-block exclusion from the directory's
  libpcre2 verifier (marker `# pcre2-deviates U9`); they are no longer in
  tests/known_fail (that directory holds pcrec BUGS). A change toward
  libpcre2's answer goes RED in the module's own suite. The compliance page's
  `base:quantifiers-possessive` annotation carries the deviation.

## U10 — python `re`: named-group SPELLING and length-ceiling divergences (module `named-groups`, [M6.3])

- **Status**: two unrelated divergences, filed together because both were
  found authoring the same corpus (tests/named_groups/) and both are
  divergence-by-design rather than bugs on either side.
- **Divergence 1 — SYNTAX, not semantics.** python `re` implements exactly
  ONE of PCRE2's three named-group declaring spellings: `(?P<name>...)`.
  `(?<name>...)` and `(?'name'...)` are simply not python `re` grammar at
  all (`re.error: unknown extension ?` / a literal parse of `(?'` as
  something else entirely — neither is a "python disagrees about what this
  means" case, both are "python cannot parse this text"). This is NOT a
  semantic divergence: all three PCRE2 spellings are the identical
  construct, differing only in which characters delimit the name — same
  numbering, same capture behaviour, same everything but the two
  delimiter bytes — which pcrec's own parser encodes directly
  (`src/parse/mod_named_groups.c` is ONE producer function serving all
  three registry rows, dispatched only on which closing delimiter to scan
  for). So the oracle-verification strategy is a MECHANICAL TRANSLATION
  rather than an exclusion-with-no-evidence: rewrite `(?<name>` to
  `(?P<name>` and `(?'name'` to `(?P<name>` (closing the substitution at
  the matching `'`/`>`), run the TRANSLATED pattern through python `re`,
  and use its verdict as the oracle for the ORIGINAL spelling. Worked
  example: `(?<word>[a-z]+)-(?<num>[0-9]+)` on `"abc-123"` translates to
  `(?P<word>[a-z]+)-(?P<num>[0-9]+)`, which python reports as `(0, 7)`
  with `word` spanning `(0, 3)` and `num` spanning `(4, 7)` — identical to
  the `(?P<...>` spelling's own DIRECTLY-verified block in the same
  corpus file, which is the closest thing to a proof-by-construction that
  the translation changes nothing but delimiters.
- **Divergence 2 — a real ceiling mismatch.** PCRE2 10.46 refuses a named
  group name above 128 bytes (error 148, "subpattern name is too long
  (maximum 128 code units)" — measured, tests/probes/probe_named_groups.c,
  swept 1..2000 bytes of an otherwise-valid name, exact wall at 129).
  python `re` has no such ceiling at all — a 2000-byte group name compiles
  without complaint. So the REFUSING half of this boundary (129 bytes)
  cannot be python-co-verified in either direction; it is pinned in
  tests/reject/'s gated pins instead (which needs no oracle agreement,
  only pcrec's own diagnosis), and the corresponding ACCEPTING half (128
  bytes, which python happily agrees compiles, just without enforcing why
  129 would not) is not separately pinned — the module's own corpus
  exercises ordinary short names throughout, and the 128/129 boundary
  itself is the number worth pinning, not a redundant long-name accept.
- **Also found, not a divergence**: `(?n)` (PCRE2's no-auto-capture
  option) is not a python `re` construct at all (`re.error: unknown
  extension ?n`), so `(?n)`'s interaction with named-group numbering
  — a named group captures even when `(?n)` suppresses a PLAIN group's
  number, measured: `(?n)(a)(?P<x>b)` has `capturecount=1, namecount=1`,
  i.e. the plain group gets no number at all and the named group becomes
  group 1, not group 2 — has no translation available either. Its oracle
  is the probe measurement directly, not python in any form.
- **Impact**: tests/named_groups/named_groups.rxt marks the `(?<name>...)`
  and `(?'name'...)` blocks (and the `(?n)` cell) `# pcre2-only`, each with
  a comment pointing back to this entry; the `(?P<name>...)` blocks are
  NOT excluded and ARE checked live by `verify_rxt.py` on every run — the
  living proof that the translation this entry describes is sound, since
  those blocks assert the SAME spans the translated-and-excluded blocks
  claim. See its CLAUDE.md for the full oracle-split accounting.

## U11 — python `re`: `\Z` IS PCRE2's `\z` (module `assertions`, [M6.2] wave A)

**Found**: 2026-08-18 by the [M6.1] design lane
(`docs/design/assertions_measurements/probes/probe_z_oracle.py`), reproduced
2026-08-19 by the [M6.2] wave A implementation lane over its own 29-pattern
corpus before a single expectation was written.

**The divergence.** PCRE2's `\Z` is "end of subject, OR immediately before a
final newline". python's `\Z` is "end of subject", full stop — which is
PCRE2's `\z`, a construct python 3.14 ALSO spells `\z` (identically to
PCRE2's, checked). So python has TWO spellings of `\z` and NO single escape
for `\Z` at all; the only python expression with PCRE2's `\Z` semantics is
`(?=\n?\Z)`, which needs lookahead — module `lookaround`, which does not
exist.

**MEASURED, libpcre2 10.46 vs python 3.14.4:**

```
pattern   subject     pcre2      python     verdict
b\Z       'ab\n'      (1, 2)     None       *** DISAGREE ***
a*\Z      'aaa\n'     (0, 3)     (4, 4)     *** DISAGREE ***
\Z        '\n'        (0, 0)     (1, 1)     *** DISAGREE ***
b\z       'ab\n'      None       None       agree
b\z       'ab'        (1, 2)     (1, 2)     agree
b$        'ab\n'      (1, 2)     (1, 2)     agree
\A a-cells                                  agree (all, incl. `pos`)
```

Over the implementation lane's own 29 probe patterns × 22 cells, exactly 7
patterns diverge and **all 7 contain `\Z`**; nothing else in the module's
alphabet does.

**Why it matters more than an ordinary exclusion.** Both divergences run in
the SILENT direction: python reports no match where PCRE2 matches, or a
shorter span. An expectation derived from python therefore encodes `\z`, and
a compiler that lowered `\Z` as `\z` would pass it. The oracle would be
agreeing with the bug — this project's recorded check-design failure, arriving
through the oracle rather than through a control.

**Impact**: every block in `tests/assertions/` whose pattern contains `\Z` is
marked `# pcre2-only`, and `tests/assertions/verify_pcre2.py` re-verifies the
whole directory (both marked and unmarked blocks) against libpcre2 on every
`make test`, through `tests/fuzz/pcre2_oracle`. `\A` and `\z` blocks are NOT
excluded and ARE checked live by `verify_rxt.py`, which is the standing proof
that the split is about `\Z` specifically rather than about the module.

The exclusion rule is applied to `\Z` blocks WHOLESALE, not per diverging
cell: a subject added to an unmarked `\Z` block later would silently start
lying, and there is no mechanical way for the corpus to notice.

---

### U11b — python `re`: multiline `^` MATCHES AFTER A FINAL NEWLINE, PCRE2's does not (module `assertions`, [M6.2] wave C)

**Found**: 2026-08-19 by the [M6.2] wave C implementation lane, through
`tests/assertions/run_mline_diff.sh` — a generated subject sweep at
`startpos > 0`, not by reading a manual. **It was a live pcrec defect first
and an oracle divergence second**, and the order matters: pcrec had
implemented the rule the design states, which is python's rule.

**The divergence.** PCRE2's multiline `^` matches at offset 0 and immediately
after an INTERNAL newline; pcre2pattern is explicit that it "does not match
after a newline that ends the string". python's `re` under `MULTILINE` has no
such exclusion. So `(?m)^` and `(?m)$` are NOT mirror images in PCRE2, and
they are in python.

**MEASURED, libpcre2 10.46 vs python 3.14.4:**

```
pattern      subject   startpos   pcre2      python     verdict
(?m)^        'a\n'      1          None       (2, 2)     *** DISAGREE ***
(?m)^        'a\n'      2          None       (2, 2)     *** DISAGREE ***
(?m)^[^c]*   'ac\n'     1          None       (3, 3)     *** DISAGREE ***
(?m)^$       'a\n'      0          None       (2, 2)     *** DISAGREE ***
(?m)^        'a\n'      0          (0, 0)     (0, 0)     agree
(?m)$        'a\n'      any        matches at 1 AND 2 in both   agree
```

**CORROBORATED BY PCRE2's OWN OPTION SURFACE, which this tree had already
surveyed.** `docs/pcre2_options.md`'s `PCRE2_ALT_CIRCUMFLEX` row (RATIFIED
2026-08-14, D38) reads: "under `MULTILINE`, `^` ALSO matches immediately after
a final trailing newline". An option whose entire content is turning that on
is only meaningful if the DEFAULT is off. The fact was in this repository the
whole time, one document away from the design that got it wrong; nobody
composed the two. Worth naming as a process finding rather than only a
semantic one — a survey row is evidence, and this lane found it after the
sweep rather than before.

**Why the corpus could not have caught it and the sweep could.** From
`startpos 0` an earlier match masks the trailing position on almost every
subject — `(?m)^` on `"a\n"` reports `(0,0)` from both — so a corpus that
only searches from 0 is blind to it. It needs a RESUME past the earlier
match, which is what a `startpos > 0` sweep does and what the `.rxt`
corpus's first `(?m)` draft had none of. `(?m)^$` is the single shape that
shows it from `startpos 0`, because no earlier position satisfies both
halves; it is now in the corpus by name.

**Impact**: every block in `tests/assertions/` whose pattern sets `m` AND
contains a `^` is marked `# pcre2-only`, on the same WHOLESALE rule the `\Z`
blocks follow above and for the same reason — a subject or a startpos added
later must not silently start lying. `(?m)$`-only blocks are NOT excluded and
ARE checked live by `verify_rxt.py`, which is the standing proof that this
split is about multiline `^` specifically rather than about `(?m)`.


### U11c — python `re`: `\G` DOES NOT EXIST (module `assertions`, [M6.2] wave D)

**Found**: 2026-08-19 by the [M6.2] wave D implementation lane, in the first
minute of writing the corpus — unlike U11 and U11b this one needs no
measurement to discover, only to record precisely.

**The divergence is TOTAL, which makes it the easiest of the three to handle
and the most important to write down.** U11 is python answering a `\Z` cell
WRONGLY; U11b is python answering a `(?m)^` cell DIFFERENTLY. Neither is
visible without comparing. `\G` is not a python construct at all:

```
>>> import re; re.compile(r'\G')
re.error: bad escape \G at position 0
```

There is no flag, no `re` dialect and no rewriting that expresses it. python's
`re` has no notion of a match's *start offset* being assertable: `pos` exists
as a `search()` argument but nothing in the pattern language can test against
it. (`\A` is offset 0 absolutely, which is a DIFFERENT assertion and the one
`\G` is most likely to be confused with — they coincide only at
`startpos == 0`.)

**Impact**: `tests/assertions/gpos.rxt` is `# pcre2-only` in its ENTIRETY,
block by block, and is verified by `tests/assertions/verify_pcre2.py` against
libpcre2. That is the third place in module `assertions` where the base-tier
oracle cannot answer, after `\Z` and `(?m)^`; `\K` will be the fourth, and
for this same total reason rather than U11/U11b's partial ones.

**The consequence for the wave's INSTRUMENTS is the part worth reading.**
`tests/assertions/run_mline_diff.sh` runs python beside libpcre2 not to judge
pcrec — D26 makes libpcre2 the truth — but to catch the SCRIPT driving the
oracle wrongly, since python shares no code with libpcre2. That arm cannot
run on `\G` patterns at all. `run_gstart_diff.sh` therefore keeps the arm and
points it at the sweep's own `\G`-FREE CONTROL patterns (§0), over the same
subjects, the same startpos values and the same oracle invocation. It is a
strictly weaker instrument than wave C's and it is the strongest one
available: a startpos convention error or a subject that lost a byte still
shows up there, and nothing else in the tree would see it.

### U11d — python `re`: `\K` DOES NOT EXIST (module `assertions`, [M6.2] wave E)

**Found**: 2026-08-19 by the [M6.2] wave E implementation lane. U11c's shape
exactly, one construct over, and recorded separately for the reason U11c is
separate from U11: the four exclusions in this module are four different
FACTS, and a reader who sees one entry covering "some assertions" cannot tell
which constructs are safe to write a python-verified cell for.

```
>>> import re; re.compile(r'a\Kb')
re.error: bad escape \K at position 1
```

**There is no rewriting, and here the reason is deeper than U11c's.** `\G`
is unexpressible because python cannot assert against a search's start
offset; `\K` is unexpressible because python's `re` has no way for a pattern
to move the REPORTED START of its own match at all. A lookbehind gets close
in the cases where the pre-`\K` part is fixed-width (`(?<=a)b` for `a\Kb`),
and it is not the same construct: it is a different assertion with different
backtracking behaviour, it fails on the variable-width shapes that make `\K`
worth having, and it needs module `lookaround`, which does not exist. Writing
a cell that way would encode a translation and check the translation.

**Impact**: `tests/assertions/kreset.rxt` is `# pcre2-only` in its ENTIRETY,
block by block, and is verified by `tests/assertions/verify_pcre2.py` against
libpcre2. That is the FOURTH entry in module `assertions` where the base-tier
oracle cannot answer — `\Z` (U11, WRONG answer), `(?m)^` (U11b, DIFFERENT
answer), `\G` (U11c, no answer) and `\K` (this entry, no answer) — and it
COMPLETES the list. Counted by CONSTRUCT rather than by entry: three of the
module's eight are excluded WHOLLY (`\Z`, `\G`, `\K`) and a fourth PARTLY
(`(?m)`, its `^` half only), while `\A`, `\z`, `\b`, `\B` and `(?m)$` are
python-verified cell for cell at 0 divergences. That asymmetry is the point:
the exclusions are statements about particular constructs — and, for `(?m)`,
about one HALF of one — never about the module.

**The consequence for the wave's INSTRUMENT is U11c's, plus one thing U11c
did not need.** `run_kreset_diff.sh` keeps the python arm on `\K`-FREE
control patterns for U11c's reason. But wave E also needs an oracle for a
question no oracle binary in this tree exposes — "does this pattern match
ANCHORED at offset `sp`", which is what `<prefix>_match`/`_match_caps`
answer — and the answer is to ask libpcre2 about `\G(?:PAT)` at startpos
`sp`. `\G` is exactly "match here and nowhere else", so wave D's construct
becomes wave E's oracle device, from libpcre2's own engine with no arithmetic
of the script's own. That is worth recording beside the exclusion because it
is the shape of the answer whenever an entry point has no oracle flag: find
the PATTERN SPELLING that asks the oracle the same question.

---

## U12 — python `re`: FOUR divergences on backreferences (module `backrefs`, [M6.5.2])

- **Status**: four unrelated divergences, filed together because all four were
  found authoring the same corpus (`tests/backrefs/`) and because together
  they are the largest oracle loss pcrec has met — **of 25 measured spellings,
  20 are accepted by libpcre2 and only 5 also work in python `re`**. Each is
  divergence-by-design rather than a bug on either side, and each is DETECTED
  rather than assumed: `tests/backrefs/gen_corpus.py` drives every cell through
  both oracles in one pass and writes `# pcre2-only` where they disagree, with
  the first disagreement and the cell count recorded in the file.

- **Divergence 1 — SELF- AND FORWARD REFERENCES are python COMPILE ERRORS.**
  `(a\1)`, `^(\1a)$`, `\2(a)(b)` and `(\2(a)|b)+` all COMPILE in libpcre2 and
  are governed entirely by the unset-reference rule (an unset reference FAILS
  at match time; it does not match empty). python `re` refuses every one of
  them at compile time — "cannot refer to an open group", "invalid group
  reference" — so there is no python-derived expectation for any of them.
  MEASURED: 9 cells over 8 distinct patterns (`(\2(a)|b)+` appears twice, on
  `"ba"` and `"baa"`, and answers (0,1) both times).

  **This is the module's largest oracle loss and it lands exactly where the
  module is hardest.** The RE-ENTRY class — `(a|b\1)+` and relatives, a live
  reference INSIDE the group it names — is where the difference between
  publishing a capture at the group's OPEN and at its CLOSE is observable, and
  python cannot express a single cell of it. So `tests/backrefs/selfref.rxt`
  is wholly `# pcre2-only`, and the second oracle for that population is not a
  second regex engine but a SIMULATOR of the emitted model, run in both
  publication disciplines (`docs/design/backrefs_measurements/probes/simvm.py`,
  adopted from the R32 panel rather than written by the implementing lane).

- **Divergence 2 — `\g`, `\k` and `(?J)` DO NOT EXIST in python `re`.** python
  has `\1`, `(?P<n>...)` and `(?P=n)`, and nothing else this module implements:
  `\g1`, `\g{-1}`, `\g{name}`, `\k<n>`, `\k'n'`, `\k{n}` and the `(?J)` letter
  are all "bad escape" / "unknown extension" there. It also rejects the
  `(?<n>...)` declaring spelling (U10 divergence 1), so `^(?<n>a)(?P=n)$` —
  legal PCRE2, and the ONE by-name reference form python does have — is still a
  python compile error as written. `tests/backrefs/dupnames.rxt` is therefore
  wholly `# pcre2-only`, and `spellings.rxt` is all but one block.

- **Divergence 3 — `(?i)` ANYWHERE BUT THE PATTERN START is a python compile
  error**, and it takes the two cells that decide WHERE a backreference's
  caselessness is read. libpcre2 answers `^((?i)a)\1$` and `^(?i)(a)(?-i)\1$`
  cleanly (both NO MATCH on "aA": the compare's caselessness is the option in
  force AT THE REFERENCE, not at the group). python refuses both with "global
  flags not at the start of the expression". So `caseless.rxt` is MIXED — most
  of it is python-verifiable and the two load-bearing cells are not, which is
  the direction R32 C3 found the first test plan getting backwards.

- **Divergence 4 — the CLASS position, already filed as U7, reaches this
  module too.** `[\8]`, `[\9]`, `[\g]` and `[\k]` are the LITERAL characters in
  PCRE2 (and in pcrec, as BASE syntax the module gate never touches), and
  python rejects all four as bad escapes; `[\400]` is a PCRE2 error 151 with no
  python analogue. So 4 of `octal_class.rxt`'s 12 cells have no python oracle —
  and that file's whole purpose is to pin that this module does NOT change the
  class position, so losing the second oracle there is worth naming rather than
  absorbing.

- **What pcrec does about it**: nothing, in the compiler. The corpus records
  the divergences per block with the measured evidence, `gen_corpus.py`
  computes the markings rather than trusting a plan, and libpcre2 10.46 is the
  oracle of record for every cell python cannot arbitrate — which for this
  module is 62 of 112 blocks.

## U13 — libpcre2 VERSION DRIFT 10.46 → 10.48: option-run acceptance (PC-3, found by [MACPORT], 2026-09-04)

**The divergence.** Option runs libpcre2 10.46 ACCEPTS, 10.48 REJECTS with
error 111 ("unrecognised character after (?"): measured probe (ctypes,
2026-09-04) — `(?a:a)`, `(?r)`, `(?aU)a`, `(?aD:x)` all ACCEPTED by 10.46
(2025-08-27, the old box's libpcre2-8-0) and all REJECTED by 10.48
(Homebrew, the Mac dev box); `(?i:a)` accepted by both. pcrec's registry
was measured against 10.46 and agrees with it, so on a 10.48 box PC-3's
"GATED T1 [option runs]" family reads 119 failures that are NOT pcrec
regressions — reproduced deterministically, identical split across runs
([MACPORT]'s report, docs/dev/lanes/macport_report.md, has the discovery;
the classifying probe is in the journal, fifty-third session).

**Disposition.** The reference oracle stays 10.46 (the old box, where the
battery runs). PC-3 red on a 10.48 box is EXPECTED and this entry is the
citable reason; do not "fix" pcrec toward 10.48 without a ruling —
adopting a new reference version is a deliberate re-measurement event
(the pcre2_options.md standing constraint, D26's moving-target clause).
Revisit when: the reference box's libpcre2 upgrades, or Frank rules a
version adoption, or a PC-2 re-survey fires.

**OUTCOME ([ORACLE-LINK], D98, 2026-09-09).** This entry's own 119-failure
figure was measured against the WRONG library the whole time — U15(b) found
that the dlopen shim resolving this comparison was darwin's system 10.42, not
the Homebrew 10.48 this entry's own probe used to classify the drift. Direct
linking makes the two the same library by construction; re-measured on the
same darwin box, PC-3 with the retirement applied is **209 passing / 0
failing** — the 119 U13-attributed failures are gone, not because pcrec or
the reference changed, but because the oracle now genuinely IS what every
other probe on this box already believed it was. The underlying 10.46→10.48
option-run drift this entry documents is real and unchanged (see
`pcre2_check.c`'s `u15b_excluded()` for its own sibling drift, the truncated
alpha-assertion near-miss family, now handled the same way: a version-keyed
exclusion rather than a silent failure) — what closed is the MEASUREMENT
ambiguity, not the PCRE2-side behaviour change. Still revisit per the
disposition above if a version adoption is ever ruled.

## U14 — `tests/harness/verify_rxt.py`'s subject decoder is byte-oriented, not UTF-8-aware (`encoding utf8`, [M5.0] stage 2, found by lane utfprom promoting tests/utf8/)

**Not a divergence in python `re`'s own semantics** — every other entry in
this file is about the regex ENGINE; this one is about the shared
harness's own oracle TOOLING. `verify_rxt.py`'s `decode_subject` maps
every `\xHH` escape to one python `str` character one-for-one (correct for
the project's byte-tier default), while the block's PATTERN text is read
from the `.rxt` file as real UTF-8 and compiled by `re.compile` as a true
Unicode string. Under `encoding utf8` (and, measured, under `encoding
byte` too whenever a LITERAL multi-byte character sits directly in the
pattern source — the byte-decomposition axis1/2/3 mirror files exist to
exercise) a multi-byte UTF-8 sequence therefore compiles or matches as the
WRONG NUMBER of "characters" under python, independent of whether pcrec's
own answer is right.

**Repro**: pattern `α` (one real Unicode character U+03B1, `-e utf8`)
against subject `"\xce\xb1"` (alpha's own UTF-8 bytes) — `re.compile`
compiles a 1-character pattern; `decode_subject` turns `\xce\xb1` into
the 2-character python string `"Î±"`. The two can never align at
the right byte offset, so a correct pcrec answer reads as a python
"failure" that is really a decode-scale mismatch, not a semantic one.
MEASURED at promotion: 211 spurious failures across `tests/utf8/`'s 13
files under the DEFAULT sweep, on cells `tests/harness/run.sh` (the real,
live oracle) answers correctly.

**Impact**: every affected block in `tests/utf8/` carries `# pcre2-only`
(255 blocks marked at promotion) — see that directory's own CLAUDE.md.
`python3 tests/harness/verify_rxt.py tests/utf8` is 100% PASS on what's
left (376/376, 959 skipped for this and the ordinary
`no-python-expression` reason combined).

**Not fixed here**: a UTF-8-aware subject decoder in `verify_rxt.py`
(decode a block's subject as UTF-8 bytes when its `encoding` directive
says `utf8`, and re-encode the pattern to bytes and compile in BYTES mode
throughout — the fix has to touch both sides, not just the subject, since
python's `re` module does not mix `str` patterns with `bytes` subjects) is
shared harness infrastructure outside this lane's `tests/utf8/`-only
scope; filed as the natural next step for whoever builds this corpus's
own libpcre2 differential (`tests/utf8/CLAUDE.md`'s "Maintenance" section)
— that instrument needs UTF-8-aware oracle machinery anyway; teaching
`verify_rxt.py` the same trick may or may not be worth a second
implementation once it exists.

## U15 — libpcre2's OWN property definitions move between versions, and the dlopen shim resolves an OLDER library than anyone thought ([M5.0] stage 3, lane utf8s3, 2026-09-06)

Two findings, filed together because the second is why the first was noticed
at all and neither is a pcrec defect.

### (a) `\p{Xwd}` changed meaning between 10.42 and 10.46

**The divergence.** `Xwd` is a PCRE2 invention with no UCD definition, and
libpcre2 has changed what it denotes:

| libpcre2 | `\p{Xwd}` is |
|---|---|
| 10.42 | `Xan` plus underscore |
| 10.46 (**the reference**), 10.48 | `Xan` plus `Mn` plus `Pc` |

**Measured** (light ctypes probe of the reference box, transcript in the lane
report): 10.46 matches `\p{Xwd}` against U+0300 COMBINING GRAVE ACCENT (`Mn`),
U+005F LOW LINE (`Pc`) and U+203F UNDERTIE (a non-ASCII `Pc`), and does not
match U+0021 (`Po`). `man pcre2pattern` on 10.48 states the newer rule
outright — *"Xwd matches the same characters as Xan, plus those that match Mn
... or Pc"* — so the change is documented, not silent.

The SAME probe found the same shape one property over: `\p{Xps}` on 10.46
matches U+0085 NEXT LINE and U+180E MONGOLIAN VOWEL SEPARATOR, neither of
which is in the `Z` category the man page's `Xps` sentence names. That
sentence is incomplete rather than wrong — the complete rule is `Z` unioned
with PCRE2's own documented horizontal- and vertical-space lists — and pcrec's
generator states it that way with the correction recorded at the definition.

**Disposition.** pcrec follows the REFERENCE (10.46) and therefore ships the
newer `Xwd`. Against an older oracle this shows up as a real, large membership
disagreement — 1,958 code points on the `utf8` arm — which
`tests/uprops/uprops_compare.py`'s `PCRE2_SEMANTIC_DRIFT` tier excuses, and
excuses TIGHTLY: the residue must lie inside `Mn` ∪ `Pc` as pcrec's own sweep
reports them in the same run, so a table bug outside that set still fails and
names its code points. Do not "fix" pcrec toward 10.42. Revisit when: the
reference box's libpcre2 upgrades, or Frank rules a version adoption.

### (b) the dlopen shim resolves macOS's SYSTEM libpcre2, not Homebrew's

**Not a divergence in another engine at all** — like U14, this is about the
shared harness's own oracle tooling, and it changes what several existing
entries in this file are actually describing.

`tests/fuzz/pcre2_abi.h`'s candidate list puts bare SONAMEs first and the
Homebrew absolute paths after. On macOS a bare name resolves through the dyld
shared cache, so **every dlopen-based oracle in this tree — PC-3, PC-4, the
fuzzer, and every module differential built on the shim — loads
`/usr/lib/libpcre2-8.0.dylib` on the Mac dev box.** Measured 2026-09-06 by
dlopening each candidate in turn and reading `pcre2_config`:

| candidate | resolves to | libpcre2 | Unicode |
|---|---|---|---|
| `libpcre2-8.dylib` | `/usr/lib/libpcre2-8.0.dylib` | **10.42** | 14.0.0 |
| `libpcre2-8.0.dylib` | `/usr/lib/libpcre2-8.0.dylib` | 10.42 | 14.0.0 |
| `/opt/homebrew/lib/libpcre2-8.dylib` | Homebrew Cellar | 10.48 | 17.0.0 |
| `/usr/local/lib/libpcre2-8.dylib` | (not loadable) | — | — |

**This is not what the project's own notes say.** `docs/dev/lanes/
BOILERPLATE.md` states "local libpcre2 is 10.48-Homebrew"; the `[MACPORT]`
report's PC-3 escalation is filed above as **U13, "VERSION DRIFT 10.46 →
10.48"** — and the pkg-config/header toolchain IS 10.48, so a probe written
with `#include <pcre2.h>` sees 10.48 while the suite sees 10.42. U13's
classifying probe was of the first kind. **Whether U13's 119 PC-3 failures are
10.48 behaviour or 10.42 behaviour is therefore an OPEN question this entry
re-opens**, and it matters: 10.42 predates 10.43, which is where U2's `{,n}`
change landed, so a pre-10.43 oracle is a materially different reference from
a post-10.46 one. It is also the same shape the `utfprom` lane already hit
from the python side ("oracle provenance is LOCAL 10.37 — the `find_library`
hazard").

**Disposition — a RULING IS OWED, and this lane deliberately did not take
it.** Reordering the candidate list (absolute Homebrew paths first) would
change which oracle the WHOLE suite compares against, on one box, in one line
— a project-wide re-baseline, not a stage-3 edit. What stage 3 did instead:
added `pcre2_abi_unicode_version()` to the shim (`PCRE2_CONFIG_UNICODE_VERSION`
is **10**; 9 is `PCRE2_CONFIG_UNICODE`, a uint32 that reads as an empty string
in a char buffer, which is how the constant was got wrong the first time), and
made `tests/uprops/` read the resolved oracle's version and PRINT it on every
run, so a result can be attributed rather than assumed.

**RESOLVED-BY-RETIREMENT ([ORACLE-LINK], D98, 2026-09-09).** The ruling this
entry left owed turned out to be the wrong question: a candidate-ORDER fix
cannot exist that both makes the dlopen shim consistent AND survives the next
box, because the shim's whole mechanism is "guess which library the runtime
loader will hand back," and a guess has no version to be right about ahead of
time. The retirement replaces the guess with a fact — `#include <pcre2.h>` and
`-lpcre2-8` resolve through the SAME toolchain search
(`tests/lib/resolve_pcre2.sh`, pkg-config-driven) that the build already
trusts for every other header pcrec uses, so there is exactly one libpcre2 in
the picture per box, by construction, and "which one did the suite actually
compare against" stops being a question a report has to answer. Measured
directly (`docs/dev/lanes/oralink_report.md`): the linked binary on THIS box
resolves Homebrew's 10.48 — the same library `pcre2_abi_unicode_version()`'s
own print line already named as this box's `pcre2.h`, closing the
header-vs-loader gap this entry is about. PC-3 on this box moved from
194 passing / 119 failing (all U13/U15b) to **209 passing / 0 failing**,
i.e. every failure this entry and U13 describe is gone on the same box with
no change to pcrec's own behaviour. This does not answer the ruling this
entry deferred ("is the reference 10.46 or something else") — it makes the
question unable to recur FOR THIS REASON: whichever library a box's own
toolchain resolves is now, unambiguously, the one every oracle check on that
box uses, named in its own `PCRE2_VERSION` print line every run. See D98.

### (c) U15b's own sibling: a genuine 10.46→10.48 alpha-assertion drift, now visible for the first time

Retiring the shim did not make PC-3 clean by making the box's real library
younger disappear — it made a REAL 10.46→10.48 PCRE2-side change visible for
the first time, because the old shim never compared against a library new
enough to show it. `pool_from_mutations()`'s truncated-verb form (`"(*%s"`,
no closing punctuation at all) generates single-character mutations of
pcrec's own alpha-assertion names — e.g. `(*atomiq_script_run` (one letter
off `atomic_script_run`) and `(*posihtive_lookahead` (one letter off
`positive_lookahead`) — and asks libpcre2 what a truncated near-miss of a
real name means. **10.46 answers error 195** ("(*alpha_assertion) not
recognized"), which is exactly pcrec's own message for the same shape — no
divergence, ever, on the reference. **10.48 answers error 114** ("missing
closing parenthesis") for the identical candidate text: its parser reads far
enough into the near-miss to believe it might be completing a REAL
alpha-assertion name and runs off the end of the pattern looking for the
rest, rather than giving up early the way 10.46's scan does. 20 such
candidates measured on this box (`docs/dev/lanes/oralink_report.md`), 0 on
libpcre2 <= 10.46 in the reachable sample.

**Disposition.** `pcre2_check.c`'s `u15b_excluded()` scopes the exception
exactly to this cell — rc==114 AND pcrec's own message is the unchanged,
correct `"(*alpha_assertion) not recognized"` text AND the resolved library
is 10.47+ — with its own liveness guard asserting the exclusion fires on
10.47+ and does NOT fire on the 10.46 reference (K15's own "a control that
cannot fail is worse than none" shape, one library version over). Revisit
when: the reference box's libpcre2 upgrades past 10.46, at which point this
exclusion's 10.46-must-stay-clean half needs re-deriving against whatever
the new reference answers.

## U16 — libpcre2 refuses one Script value the UCD declares (`Katakana_Or_Hiragana`/`Hrkt`; [M5.0] stage 5, lane utf8s5, 2026-09-09)

**Not a bug, and filed because it is the citable reason a name pcrec could
have shipped is deliberately absent.**

`PropertyValueAliases.txt` at Unicode 16.0.0 declares 172 `sc` values.
libpcre2 accepts 171 of them. The exception is `Katakana_Or_Hiragana` (short
code `Hrkt`), and the refusal is uniform: **error 147 ("unknown property") for
all three spellings — bare, `sc=`, `scx=` — on 10.42, 10.46 (the reference)
and 10.48.** Measured by sweeping every declared value in every namespace on
each version (1,038 spellings; 6 refused, and all six are this value).

**Why PCRE2 is arguably right.** `Hrkt` is a script CODE in ISO 15924 and a
declared `sc` property value, but no code point has it as its Script and no
`Script_Extensions` list names it — it is the union alias for Hiragana and
Katakana, and a regex property with an empty member set is of no use to
anyone. `\p{Any}`'s inverse case (`\P{Any}` matching nothing) shows PCRE2 is
willing to ship a degenerate set when the name is real, so this looks like a
deliberate omission from its own tables rather than an oversight.

**pcrec follows PCRE2**, per D26 (PCRE2 is the source of truth for whether a
construct is REAL), and records the exclusion where the table is generated —
`third_party/ucd-16.0.0/generate.py`'s `SCRIPT_DECLINED`, with the
measurement, and a second time in `tests/uprops/uprops_names.py`'s own
`DECLINED` so the promise side is not reading the exclusion from the thing it
checks. It is `\p{Assigned}` (U15's neighbour, stage 3) in the other
direction: there the UCD had no name PCRE2 was expected to have; here PCRE2
lacks a name the UCD does have.

**Revisit when** the reference libpcre2 moves and its own accept list is
re-swept — D26's re-measurement rule. `tests/registry/pcre2_check.c`'s
shipped-name sweep is what would notice the day it starts accepting it: the
name would appear as a real-but-unshipped property refused by the module.

## U17 — python `re`: TWO capture-timing/parsing divergences from PCRE2, both
now CI-actionable through the C3 oracle store (module-agnostic; found by
lane pyrole, 2026-09-10/11, `docs/design/c3_three_way.md`)

**Status: divergence-by-design.** Neither is a python bug in the
`suspected-bug` sense — both are documented CPython `re` behaviour, one of
them version-SENSITIVE in a way worth recording so a future python bump on
this box does not silently repaint the same population.

**(a) A non-leading global `(?i)` compiles under python <=3.10 (with a
`DeprecationWarning`) and applies the flag to the WHOLE PATTERN, including
text that PRECEDES it and any backreference that follows the group it sits
in — where PCRE2 scopes `(?i)` to its ENCLOSING GROUP only.** Witness:
`^((?i)a)\1$` on subject `"aA"`. PCRE2 (and pcrec): the group captures `a`
case-insensitively, but `(?i)`'s scope ends at the group's close, so `\1`
compares case-SENSITIVELY against the captured `a` — `"aA"` does not match.
python `re` under 3.9/3.10 (measured on this box, and separately via a
`python3.10` install): global-flag semantics win once ANY inline flag group
appears anywhere in the pattern, so the whole match — `\1` included —
runs case-insensitively and `"aA"` DOES match. **python 3.11+ closes this
entirely** (measured via a `python3.11` install on the same box): a
non-leading global `(?i)` is now a hard `re.error` ("global flags not at
the start of the expression"), so the cell is simply python-inexpressible
there (`skipped_no_python`, never a comparison) rather than a silent wrong
answer. Corpus witness: `tests/backrefs/d27/caseless.rxt:37-41` (the
`# pcre2-only: python refuses a non-leading global (?i)` block, whose
comment already predicted the 3.11+ behaviour — it did not anticipate that
an OLDER python would compile it wrong rather than refuse it).

**(b) python's capture span for a repeated group's LAST slot inside a
LAZY-quantified alternation changed between 3.9/3.10 and 3.11+, and the
OLDER behaviour disagrees with PCRE2.** Witness:
`((a)|ab){0,12}?c` on subject `"abc"` — PCRE2 (and pcrec) report group 1 as
`(0,2)` (the group's span across its own iterations, matching the group's
own re-entry semantics `backrefs_design.md` R32 measured as
PUBLISH-AT-CLOSE); python <=3.10 (measured) reports `(1,2)` — only the LAST
alternative's own contribution, discarding the earlier iteration's start.
python 3.11+ (measured) reports `(0,2)`, matching PCRE2. The SAME shape
recurs one construct over: **a negative lookahead's captured group is
supposed to be DISCARDED when the assertion's body fails** (PCRE2's trail
rewind on assertion failure, `lookaround_design.md`'s C2). python <=3.10
RETAINS the group's value from the failed attempt (`(?!(a)x)ab` on `"ab"`:
python reports group 1 as `(0,1)` where PCRE2/pcrec report it UNSET,
`(-1,-1)`); python 3.11+ correctly discards it. Corpus witnesses:
`tests/counterk/counterk.rxt:568/626/644/702` (the residue-12/17 lazy
blocks) and `tests/lookaround/captures.rxt:59/67` (the C2 negative-lookahead
block) — all four counterk cells and both lookaround cells measured
CLEAN under python 3.10 AND 3.11 alike (this is NOT the same
version-boundary as (a); it moved one release earlier, between 3.9 and
3.10, as far as this box's three available interpreters can bisect it).

**Why this entry exists, and what it changes.** Before this lane, a
python-vs-expectation disagreement on any of these seven cells was scored a
FAILURE by `tests/harness/verify_rxt.py`'s C3 tier, unconditionally — this
box's own default `python3` (3.9.6) therefore failed C3 on all seven, every
run, with no way to tell "python is wrong here" from "the .rxt expectation
is a transcription error" apart from a human re-deriving each cell by hand.
**C3 is redesigned** (`docs/design/c3_three_way.md`): a disagreement is
checked against a COMMITTED libpcre2 answer (`oracle_store/
libpcre2-10.48/`, captured via `tests/rxtsource/build_c3_store.py`) before
being scored, and all seven of these cells are PCRE2-CONFIRMED (the
expectation is right; python alone is what is behind) — so they are now
counted in a separate, always-printed, never-failing INFO bucket. The
mechanism is python-version-AGNOSTIC by construction: it does not know or
care that these particular seven cells are a python-version artifact, only
that the store confirms the expectation — so a future corpus cell hitting
either divergence class needs no new code, only a new store capture.

**Revisit when:** this box's `python3` (or `run_rxtsource_tests.sh`'s
invoking interpreter anywhere it runs) moves to 3.11+ — the INFO count for
these seven cells would then measure 0 there (python agrees with PCRE2
directly, no store consultation reached), which is a LEGITIMATE pin move,
not a regression; see `tests/rxtsource/run_rxtsource_tests.sh`'s own
`C3_INFO`/`C3_STOREUNCOVERED` re-pin comment for the box-by-box detail.

## U18 — PCRE2 10.46: auto-possessification is not call-aware for `(?R)` (lane k93fix, 2026-10-07)

**FILED UPSTREAM 2026-10-07:** https://github.com/PCRE2Project/pcre2/issues/1034 (approved by Frank, filed through the bench's process; bench outbox O-86, c965615). It reproduces on 10.46 AND 10.49, and Perl agrees with the sound answer. Bench's cause reading: in `pcre2_auto_possess.c`, the OP_END case lacks the `had_recurse` guard that the OP_KET case got in 10.31's #2232 fix. That is why `(?1)`/`(?&n)` are right and `(?R)` is not.

- **Status**: fixed-upstream (10.50, 2026-12-15, ChangeLog item 49: our #1034, their #1036; not re-run on 10.50); pcrec's answer UNRULED (K93 related item 2).
- **Repro**: `(?:b(?R)a|a+)` on `"baa"` → 10.46 default (1,3); with
  `PCRE2_NO_AUTO_POSSESS` (0,3). Also `"bbaaa"` (2,5) vs (0,5) and `"baaa"`
  (1,4) vs (0,4). The (0,3) answer is the backtracking semantics: the
  recursive call's `a+` must give back the `a` the outer branch needs. The
  default answer auto-possessifies the top-level `a+` against the pattern's
  lexical follow (end of pattern), which the `(?R)` site does not have.
- **Isolation**: the same shape through a NUMBERED recursive group,
  `^(b(?1)a|a+)$` on `"baa"`, is (0,3) under BOTH options, as are the 21 other
  numbered/named/relative/forward/nested call patterns probed beside it
  (`tests/recursion/k93.rxt`): 10.46 checks calls into groups and misses the
  whole-pattern recursion.
- **pcrec**: after K93's fix pcrec answers (0,3) (the sound one); the 10.46
  default is recorded per cell as `under pcre2-auto-possess` in
  `tests/recursion/k93.rxt`. Which answer pcrec must give is Frank's ruling
  (D26: what a pattern matches is exact, and PCRE2's default is the usual
  source of truth).

## U19 — python `re` (and libpcre2 10.46): a nested-quantifier near-miss is not verifiable in bounded time ([NULLABLE-ANCH], lane nullanch1, 2026-10-08)

- **Status**: not-a-bug (backtracking cost, no divergence); recorded because it
  is the reason two corpus blocks carry `# pcre2-only` without a semantic
  divergence behind them.
- **Repro**: `re.search(r'^(([a-z]+)*)+$', 'a'*17 + '!')` takes 7.9 s and
  `re.search(r'^(\s+)*$', ' '*32 + 'x')` 107.8 s in python 3.14 on the Linux dev
  box; both answer `None`. libpcre2 10.46 answers `-47` (match limit, U4) on
  both, which is not a verdict.
- **Impact**: `tests/base/nullable_anch.rxt`'s two GIVE-UP CELLS are marked
  `# pcre2-only` so `verify_rxt.py` (run by `make test-rxtsource`) does not pay
  that cost on every run. Their `nomatch` is verified instead by libpcre2 on the
  LANGUAGE-EQUAL patterns `^[a-z]*$` / `^\s*$` and by python run once offline;
  both are in `docs/dev/optloop/nullanch/pcre2_transcript.txt`, produced by
  `pcre2_cells.py` beside it.

## U20 — libpcre2 10.46: under `PCRE2_MATCH_INVALID_UTF` an `ANCHORED` match may start PAST the startoffset (kit_proof X0, lanes x0oracle/x0fix, 2026-10-21)

- **Status**: divergence-by-design (documented behaviour; constrains our
  oracles). Not a report candidate as it stands; see the last point.
- **Repro** (`docs/design/kit_notes/kit_proof/x0/u20_probe.c`, transcript
  `docs/design/kit_notes/kit_proof/x0/out/u20_probe.txt`, libpcre2-8 10.46 2025-08-27,
  Linux dev box): pattern `a` compiled `PCRE2_UTF | PCRE2_MATCH_INVALID_UTF`,
  subject `"\x80a"`, startoffset 0, `PCRE2_ANCHORED` (at match time or at
  compile time) → match (1,2), a match that does not start at the startoffset.
  `abc` on `"\xFF\xFEabc"` gives (2,5) and a truncated lead byte (`"\xC3a"`)
  gives (1,2). In hard-partial mode `(?(DEFINE)(?<g>a))(?&g)` on `"\x80"`
  answers PARTIAL (1,1).
- **Controls** (same transcript): `"ba"` anchored gives no match (a valid byte
  is not skipped); startoffset 1 gives (1,2); `PCRE2_UTF` without
  `MATCH_INVALID_UTF` gives -22 (the UTF check); a byte-mode compile gives no
  match; `^a` does not match (the skipped-to position is not the subject
  start); `\Ga` does not match.
- **Explained by documented behaviour.** `pcre2unicode(3)` (10.46, "MATCHING IN
  INVALID UTF STRINGS"): "If pcre2_match() is called with an offset that points
  to an invalid UTF-sequence, that sequence is skipped, and the match starts at
  the next valid UTF character, or the end of the subject." The probe shows that
  the skip runs BEFORE the anchor applies: `PCRE2_ANCHORED` anchors at the
  skipped-to position. The documentation does not say how the skip and
  `ANCHORED` compose. It is consistent with `pcre2api(3)`'s wording ("matching
  at the first matching position"), but it is not what an "anchored at the
  startoffset" reading expects.
- **Impact on pcrec**: none on correctness. pcrec never asks PCRE2 at run time,
  and pcrec's own invalid-tolerant contract has no such skip. The cost falls on
  ORACLES: any probe that asks libpcre2 "does a match begin HERE" under
  `MATCH_INVALID_UTF` must check that the returned start equals the
  startoffset. `kit_proof/x0/x0pcre.c` does, and counts the refused answers
  (`K`). kvcensus's `kvpcre` uses hard partial matching, and its utf8 rows
  meet the same answers; that is noted for that instrument.
- **If reported upstream**: the one point worth raising is the inconsistency
  between `\G` and `ANCHORED` after the skip. `\G` still asserts the ORIGINAL
  startoffset (`\Ga` on `"\x80a"` does not match), while `ANCHORED` moves with
  the skip. The documentation words the two the same way: `pcre2pattern(3)`
  says `\G` "matches at the first matching position in the subject", and
  `pcre2api(3)` says `ANCHORED` limits matching "to matching at the first
  matching position".

## U21 — python `re`: an unbounded repeat may iterate after an EMPTY last mandatory iteration (K128, lane corefix, 2026-10-22)

- **Status**: divergence-by-design (python's own iteration model; PCRE2 is the
  reference, D26). Not a report candidate.
- **Repro** (python 3.14.4 and libpcre2-8 10.46, Linux dev box):
  `(?:()|a)+?b` over `"ab"`: libpcre2 `[0,2)`, group 1 UNSET; python `[0,2)`,
  group 1 `(0,0)`. `(?:a|()|b){2,}?c` over `"abc"`: libpcre2 group 1 UNSET,
  python `(1,1)`. Spans agree; the group values differ.
- **The difference**: PCRE2 compiles `X{m,}` (m >= 1) as m-1 plain copies and
  one repeating bracket, so its "an iteration that matched empty does not
  repeat" rule covers iteration m too. python lets iteration m be empty and
  still runs iteration m+1, and a group the empty iteration set survives it.
  pcrec had python's model until K128 (match_api.md §5.1¶3a now states
  PCRE2's).
- **Counted loops too, and Perl with python (r409 F4, 2026-12-27)**:
  `(?:(k??)\1(?:|c)){0,3}b+\1` over `"cb"`: libpcre2 `[0,2)`, group 1 `(0,0)`;
  python and Perl 5.40.1 group 1 `(1,1)`: they leave the loop after an empty
  pass. With the three passes written out by hand, `(?:X(?:X(?:X)?)?)?b+`, all
  three engines give libpcre2's `(0,0)`: PCRE2 is consistent, no report.
- **Impact on pcrec**: the corpus cells that show it
  (`tests/captures/empty_iteration.rxt`, generated from libpcre2 by
  `gen_empty_iteration.py`) carry `# pcre2-only`: 12 of its 22 patterns, on
  both routes.

## U22 — libpcre2 10.46: `\p{Bidi_Mirrored}` omits 126 code points the Unicode data marks mirrored ([UPROP-MORE], lane upropb, 2026-10-24)

- **Status**: suspected-bug, FILED 2026-12-27 as PCRE2 #1219 (ours), open; still in 10.50, Unicode 17 (run 2026-12-27: 428 members, the same 126 missing; Perl 5.40 has them) (candidate;
  the cause below is a reading, not a measurement).
- **Repro** (libpcre2-8 10.46, Unicode 16.0.0, `PCRE2_UTF`): sweep every code
  point against `\p{Bidi_Mirrored}`: 428 members. `UnicodeData.txt` field 9 =
  `Y` holds 554, and python 3.14.4 `unicodedata.mirrored` (Unicode 16.0.0)
  agrees with the file. libpcre2's set is a strict subset; the 126 it lacks
  (U+2140, U+2201..2204, U+222B..2233, U+2A0A..2A1C, U+1D6DB, ...) are math
  symbols that are `Bidi_Mirrored=Y` but have no mirror-glyph pair.
- **Probable cause**: the property built from `BidiMirroring.txt` (pairs
  only) instead of `Bidi_Mirrored` itself.
- **Impact on pcrec**: pcrec ships the UCD's own definition (D178's data
  rule). `tests/uprops/uprops_compare.py` `UPSTREAM_SUPERSET` admits exactly
  those 126 code points, pcrec-has/oracle-lacks, in the membership
  differential and nothing else; `docs/pcre2_compliance.md` records the
  divergence on the `\p{Bidi_Mirrored}` row.

## U23 — libpcre2 10.46: `pcre2_substitute` case forcing over ill-formed UTF-8 under `MATCH_INVALID_UTF` segfaults or reads past the substring (subst R4 panel r2, C1-2, 2026-10-22)

- **Status**: fixed-upstream (10.50, 2026-12-15, ChangeLog item 96: #1078, #1150, reported by others; not
  re-run on 10.50; do not file)
- **Found**: 2026-10-22 by the subst R4 panel's critic C1 (ctypes probes);
  re-run by lane substr4b on the Linux dev box against `libpcre2-8.so.0`
  10.46, each case in its own process.
- **Repro** (pattern compiled with `PCRE2_UTF | PCRE2_MATCH_INVALID_UTF`;
  `pcre2_substitute` with `SUBSTITUTE_GLOBAL | SUBSTITUTE_OVERFLOW_LENGTH |
  SUBSTITUTE_EXTENDED`, a 4096-byte output buffer):
  - pattern `b`, replacement `\U$_`, subject `"ab\xffc"` → SIGSEGV (exit 139);
  - pattern `b`, replacement `\U$'`, subject `"abc\xc3\xa0\xff"` → SIGSEGV;
  - pattern `b`, replacement `\U$_`, subject `"abc\xc3"` (a truncated
    character at the end) → rc 1, output `a` `ABC\xc3\x80` `c\xc3`: the case
    pass read one byte past the end of `$_` and emitted `\xc3\x80`.
- **Isolation**: the same subject with no case forcing (`[$_]` over
  `"ab\xffc"`) renders `a[ab\xffc]\xffc` correctly, so the fault is in the
  case-forcing pass, which decodes the inserted text as well-formed UTF-8
  although `MATCH_INVALID_UTF` admitted an ill-formed subject.
- **Impact on pcrec**: no oracle exists for these cells. pcrec's subst
  module defines its own answer (ill-formed bytes copied unchanged and
  counted one each in the scratch sizing pass; `docs/design/variables_and_replace/
  subst_api_r4_draft.md` §2¶14a and §9 row 19), and these cells are kept
  OUT of the libpcre2 differential driver, because they crash the reference
  process.

## U24 — libpcre2 10.46: `\U` in `pcre2_substitute` gives a result that is not an upper-case letter, for 60 code points (lane substcase, D180, 2026-10-24)

- **Status**: reported-by-others (https://github.com/PCRE2Project/pcre2/issues/1130, open, 2026-12-05; do
  not file, do not reconsider, owner 2026-12-27)
- **Found**: 2026-10-24 by the subst code review (r1, EMIT-5), listed over
  every scalar value by lane substr1fix; compared with Unicode 16.0.0's
  Simple_Uppercase_Mapping by `tests/oracle/case_map_check.py`.
- **Repro** (`PCRE2_UTF`; `pcre2_substitute` with `SUBSTITUTE_EXTENDED`;
  pattern `.`, replacement `\U$0`): the subject character on the left
  comes back as the code point on the right, with that code point's
  general category (the requested case is upper):
  - U+00B5 -> U+03BC (Ll)
  - U+01C5 -> U+01C6 (Ll)
  - U+01C8 -> U+01C9 (Ll)
  - U+01CB -> U+01CC (Ll)
  - U+01F2 -> U+01F3 (Ll)
  - U+0390 -> U+1FD3 (Ll) [UCD: no simple mapping]
  - U+03B0 -> U+1FE3 (Ll) [UCD: no simple mapping]
  - U+03B9 -> U+0345 (Mn)
  - U+03BC -> U+00B5 (Ll)
  - U+03C2 -> U+03C3 (Ll)
  - U+03D0 -> U+03B2 (Ll)
  - U+03D1 -> U+03B8 (Ll)
  - U+03D5 -> U+03C6 (Ll)
  - U+03D6 -> U+03C0 (Ll)
  - U+03F0 -> U+03BA (Ll)
  - U+03F1 -> U+03C1 (Ll)
  - U+03F5 -> U+03B5 (Ll)
  - U+1C80 -> U+0432 (Ll)
  - U+1C81 -> U+0434 (Ll)
  - U+1C82 -> U+043E (Ll)
  - U+1C83 -> U+0441 (Ll)
  - U+1C84 -> U+0442 (Ll)
  - U+1C85 -> U+0442 (Ll)
  - U+1C86 -> U+044A (Ll)
  - U+1C87 -> U+0463 (Ll)
  - U+1C88 -> U+A64B (Ll)
  - U+1E9B -> U+1E61 (Ll)
  - U+1F88 -> U+1F80 (Ll) [UCD: no simple mapping]
  - U+1F89 -> U+1F81 (Ll) [UCD: no simple mapping]
  - U+1F8A -> U+1F82 (Ll) [UCD: no simple mapping]
  - U+1F8B -> U+1F83 (Ll) [UCD: no simple mapping]
  - U+1F8C -> U+1F84 (Ll) [UCD: no simple mapping]
  - U+1F8D -> U+1F85 (Ll) [UCD: no simple mapping]
  - U+1F8E -> U+1F86 (Ll) [UCD: no simple mapping]
  - U+1F8F -> U+1F87 (Ll) [UCD: no simple mapping]
  - U+1F98 -> U+1F90 (Ll) [UCD: no simple mapping]
  - U+1F99 -> U+1F91 (Ll) [UCD: no simple mapping]
  - U+1F9A -> U+1F92 (Ll) [UCD: no simple mapping]
  - U+1F9B -> U+1F93 (Ll) [UCD: no simple mapping]
  - U+1F9C -> U+1F94 (Ll) [UCD: no simple mapping]
  - U+1F9D -> U+1F95 (Ll) [UCD: no simple mapping]
  - U+1F9E -> U+1F96 (Ll) [UCD: no simple mapping]
  - U+1F9F -> U+1F97 (Ll) [UCD: no simple mapping]
  - U+1FA8 -> U+1FA0 (Ll) [UCD: no simple mapping]
  - U+1FA9 -> U+1FA1 (Ll) [UCD: no simple mapping]
  - U+1FAA -> U+1FA2 (Ll) [UCD: no simple mapping]
  - U+1FAB -> U+1FA3 (Ll) [UCD: no simple mapping]
  - U+1FAC -> U+1FA4 (Ll) [UCD: no simple mapping]
  - U+1FAD -> U+1FA5 (Ll) [UCD: no simple mapping]
  - U+1FAE -> U+1FA6 (Ll) [UCD: no simple mapping]
  - U+1FAF -> U+1FA7 (Ll) [UCD: no simple mapping]
  - U+1FBC -> U+1FB3 (Ll) [UCD: no simple mapping]
  - U+1FBE -> U+03B9 (Ll)
  - U+1FCC -> U+1FC3 (Ll) [UCD: no simple mapping]
  - U+1FD3 -> U+0390 (Ll) [UCD: no simple mapping]
  - U+1FE3 -> U+03B0 (Ll) [UCD: no simple mapping]
  - U+1FFC -> U+1FF3 (Ll) [UCD: no simple mapping]
  - U+A64B -> U+1C88 (Ll)
  - U+FB05 -> U+FB06 (Ll) [UCD: no simple mapping]
  - U+FB06 -> U+FB05 (Ll) [UCD: no simple mapping]
- **Cause**: not read from the PCRE2 source. The measured rule over all
  1,112,064 scalar values is that `\U` moves a code point to its fold class's
  other member, whichever case that member is: it fits every one of the 60.
  Unicode's own mapping gives U+01C4 for U+01C5, U+039C for U+00B5 and
  U+03BC, U+0399 for U+03B9, and no simple mapping for the titlecase letters
  U+1F88-1FFC.
- **Not part of this entry**: the other 90 differences (ß -> U+1E9E, four
  ASCII/non-ASCII refusals, the 85 non-letters its category gate skips, and the
  rest) are PCRE2 design choices, recorded in `docs/spec/subst_api.md` §9
  row 21.
- **Impact on pcrec**: the case map follows Unicode for all 150 (D180); the
  cells over them are pcrec-only (`tests/subst-extended/cells.tsv`); the pinned
  list is `tests/oracle/case_map_pcre2_diff.tsv`. A PCRE2-compatible mapping is
  a later data set ([CASE-COMPAT]).

## U25 — libpcre2 10.46 (vanilla) interpreter: a variable-length lookbehind crosses an invalid-UTF barrier under `MATCH_INVALID_UTF`; FIXED upstream in 10.48 (CI run 42377116304, lanes u25 + p2iso, 2026-11-07)

- **Status**: fixed-upstream (10.48, ChangeLog item 37, GHSA-9qww-pwc4-77qq;
  CVE-2026-89160 "bound backwards scans at check_subject"). Ubuntu's
  10.46-1ubuntu0.1 carries the backport. No upstream report needed.
- **Found**: 2026-11-07, CI run 42377116304 shard 3/3: `make test-lookaround`
  §5 red on 5 of the 36 `utf8-invalid` cells of `(?<*(.{1,3}))b`. Mechanism:
  the pcre2-reader note `docs/dev/pcre2_notes/lookbehind-invalid-utf.md`.
- **Repro** (`PCRE2_UTF | PCRE2_MATCH_INVALID_UTF`, interpreter, no JIT):
  pattern `(?<*(.{1,3}))b`, subject bytes `FF 61 62`, any startpos 0..2:
  match 2..3 in every build; group 1 differs:
  - vanilla libpcre2 10.46 (CI's, built from the release tarball, JIT off):
    group 1 = **0..2** (steps back over `FF`; the dot consumes it);
  - Ubuntu 10.46-1ubuntu0.1 (this box, interpreter) and pcrec: **1..2**, the
    documented answer (`pcre2unicode`: an invalid sequence is a barrier a
    lookbehind cannot cross and never matches dot).
  - The other four tolerated cells are `A9 C3 A9 62` at startpos 1 and 3
    (pcrec `match 3 4`, group 1 = 1..3); their vanilla answer is inferred
    from the mechanism; only the `FF 61 62` cell is observed on CI.
- **Isolation** (lane p2iso, prose only): pcrec's ctypes oracle never calls
  `pcre2_jit_compile`, so it is interpreter-only on every build; CI's
  `./configure` has JIT off. The Ubuntu changelog's CVE-2026-89160 backport
  is what makes this box answer 1..2; the CVE-2026-89156 JIT-gating patch is
  not involved.
- **Open, separate (not part of the fix)**: forcing the JIT on this box's
  10.46-1ubuntu0.1 gives NO MATCH for the same case, a third behaviour the
  oracle never exercises (the reader's "JIT honours it" was an inference and
  is wrong as stated). Retest on 10.48+ (the Mac) before any report; nearest
  upstream issue #944 (closed, JIT vs interpreter lookbehind over invalid UTF).
- **Impact on pcrec**: none on correctness; pcrec follows the documented
  promise (D26 addendum). `tests/lookaround/vlb_one.sh` tolerates exactly
  those 5 cells for oracle builds older than the fix, and only when pcrec's
  answer is the pinned one and the oracle differs by an EARLIER group-1
  start with span and other groups equal; anything else on that pattern,
  and every other pattern, still compares exactly. Retire the tolerance
  when the CI and local oracles move to 10.48+.
- **Addendum (2026-11-07, lane citri2, CI run 42393813165)**: after the 5-cell
  tolerance, 2 of the 36 cells still differed on vanilla: the oracle's group-1
  START was 18446744073709551614 (-2 as unsigned 64-bit; the backwards scan
  underflows past the subject start), which bash `-lt` rejected ("integer
  expected"). Same mechanism; the tolerance now also accepts a 20-digit
  (wrapped) start as "earlier", every other condition unchanged. Not
  reproducible on this box (patched 10.46); verify on the next CI run.


## U26 — PCRE2 10.46 and 10.49: a lookbehind inside `(?(DEFINE)...)` inside a lookbehind is not length-checked; calling it matches wrongly (lane vlbrev52, [PCRE2-DEFLB], reported 2026-11-12)

- **Status**: reported-upstream — https://github.com/PCRE2Project/pcre2/issues/1072 — 2026-11-13: maintainer (NWilson) replied, labelled `bug`.
  (filed 2026-11-12, after Frank's approval to send it if it still existed on
  10.49; awaiting maintainers). Followed daily by `scripts/upstream_watch`
  (list: `docs/dev/upstream_tracked.tsv`).
- **Found**: 2026-11-10, lane vlbrev52; re-tested on the official 10.49 tarball
  build 2026-11-12: still present. Seen on 10.46 and 10.49.
- **Repro** (interpreter, no JIT), two bug cells:
  - `(?<=a(?(DEFINE)(?<=b+)))x` compiles (`Max lookbehind = 1`); PCRE2
    gives error 125 for the same inner lookbehind everywhere else (outside the
    outer lookbehind, or inside `(?=...)`).
  - `(?<=a(?(DEFINE)(?<g>(?<=b+))))x(?&g)` vs `axb` matches `x` at 1; the
    `(?&g)` call runs at offset 2 where `(?<=b+)` should fail.
- **Impact on pcrec**: none on correctness; pcrec refuses both cells. pcrec's LB
  counts the skipped lookbehinds (K168, match_api.md §9.4¶2): a fixed release
  should bring MAXLOOKBEHIND to pcrec's count.
  Body of the report: lane vlbrev52 report (docs/dev/lanes/vlbrev52_report.md).

## U27 — PCRE2 10.46 and 10.49: under `MATCH_INVALID_UTF`, `pcre2_match()` from an earlier offset cannot find an end-of-subject match when the subject ends in an ill-formed unit; since 10.47 global loops lose the final empty match (lane upbug27, drafted 2026-11-12)

- **Status**: reported-upstream — https://github.com/PCRE2Project/pcre2/issues/1074 (filed 2026-11-12 after the verdict BUG; Frank: "Make sure it's an error but then report it"). pcrec keeps the end-of-subject match; 10.49 tolerance per [ORACLE-UPGRADE] R6. — 2026-11-13: maintainer (NWilson) replied, labelled `bug` (wonders if pcre2_next_match regressed it).
- **Found**: or49disp finding 6 (d27 `utf-004..008, 064..068`); isolated by lane upbug27.
- **Repro** (interpreter, no JIT; 10.46 and 10.49 library identical): `/\z/utf,match_invalid_utf` on `aÿ` (also with `\=offset=1`) = No match, expected offset 2; `aÃ©` finds offset 3. Global `x*` on `aÿ`: 10.46 loop 3 matches, 10.49 `pcre2_next_match()` loop (pcre2test /g, `pcre2_substitute`) 2.
- **Impact on pcrec**: none; pcrec keeps the 10.46 answer (the 3 matches) and the subst/d27 cells stay a recorded oracle difference.


## U28 — python `re`: lookbehind must be fixed-width, so it cannot oracle variable-width lookbehind cells ([VLOOKBEHIND] stage 2, lane vlbbuild 2026-12-01; filed by lane vlbfix per review r146's rulings)

- **Status**: divergence-by-design (python documents that a lookbehind
  must match a fixed-width string; PCRE2 10.46 accepts bounded
  variable-width lookbehind).
- **Repro**: `re.compile(r'(?<=a{1,3})b')` and `re.compile(r'(a|bc)(?<=\1)x')`
  raise `re.error` ("look-behind requires fixed-width pattern"); libpcre2
  10.46 compiles both, and pcrec follows it.
- **Impact**: python `re` accepts only fixed-width lookbehind, so it cannot
  oracle variable-width cells; libpcre2 is their oracle. 248 `# pcre2-only`
  marks rest on this (243 in tests/lookaround/d27/vlb2_match.rxt and
  vlb2_refuse.rxt, 5 in tests/known_fail/vlb2_chain_emit_size.rxt), as
  docs/spec/rxt_format.md §3¶3 provides for a block correct for PCRE2 but
  not python-verifiable. 16 of them (vlb2_match.rxt's P10 blocks, lane
  vlbfix2, 2026-12-02, the owner's ruling "zero-count-accept: width") are
  cells libpcre2 REFUSES (err 125, its lexical bound) and pcrec accepts by
  width; python `re` lacks `(?1)`, `(?&g)` and a reference into an open
  group for half of them, so the class is marked whole, and its oracle is
  python `re` on the pattern where it compiles, else on the `{0}`-deleted
  reduction (marked HAND in vlb2_oracle.tsv). The 12 `perr` blocks of the
  class left vlb2_refuse.rxt.

## U29 — libpcre2 10.46 (PCRE2_UTF): `\b`/`\B` inside a lookbehind cannot see the character before the lookbehind's reach, so the answer depends on the start offset; byte mode and the documentation say otherwise (lane utf8btri, review r208 ANSWERS-1, 2026-12-10)

- **REPORTED UPSTREAM by others** (read 2026-12-27): https://github.com/PCRE2Project/pcre2/issues/960, open; #1104, the nested negative form
  with a start offset, was closed as its duplicate. Not to be filed again.
- **Status**: reported-by-others (ALREADY REPORTED UPSTREAM as #960 by others;
  owner 2026-12-27: do not file, do not reconsider). Interpreter only (the JIT is right, 2026-12-27); 10.49 not re-tested.
- **Repro** (plain `PCRE2_UTF`, no `MATCH_INVALID_UTF` needed; ASCII subject;
  `PCRE2_UCP` makes no difference): `(?<=\B.)c` on `abc`, start offset 2
  (the `c`): byte mode matches (2,3); UTF mode NO MATCH. Offsets 0 and 1
  match in both (the search runs on to the `c`). The same row with a
  `\b` that is true only because nothing precedes: `(?<=\b.)c` on `abc` at
  offset 2 is no-match in byte mode, MATCH (2,3) in UTF mode, i.e. the
  character before the `.` is treated as absent. Review r208's shape:
  `(?<=\Bab)c` on `xabc` at offset 3: byte (3,4), UTF none. Negative and
  alternated forms follow the same rule.
- **Seen again** (review r400, 2026-12-27, 10.46): a lookbehind nested in a
  lookbehind has the same fault, both ways. `(?<=(?<!x)aa)b` on ` xaab` at
  offset 4: byte mode, the JIT and `PCRE2_NO_UTF_CHECK` say no match, the UTF
  interpreter matches (4,5); `(?<=(?<=x)aa)b` there: they match, it does not.
  `(?<=\ba)b` on ` xab` at offset 3 likewise. pcrec agrees with the first three.
- **Seen again** (lane shown4, 2026-12-27, 10.46):
  `(?<=(?<!x)a\w)éaca` in UTF on ` xaaéaca` from offset 4; the utf8 block of
  tests/shown/lookaround.rxt takes byte mode's answers.
- **Isolation**: the answer flips when an unrelated extra lookbehind that
  only raises the pattern's maximum lookbehind is added:
  `(?<=\B.)(?<=..)c` on `abc` at offset 2 matches in UTF mode (so does
  `(?<=\B.)(?<=...)c`). The `\b`/`\B` that is the lookbehind's first item
  looks one character further back than the lookbehind's own reach; in UTF
  mode that character lies outside the window the matcher treats as
  readable, so it reads as the subject start.
- **Documented behaviour**: pcre2api, "Setting startoffset differs from
  passing over a shortened string..." (`\Biss\B` with startoffset 4: "it is
  able to look behind the starting point to discover that it is preceded by a
  letter"), and the UTF-check paragraph: the checked region starts "at the
  length of the longest lookbehind before the starting offset ... Note that
  the sequences \b and \B are one-character lookbehinds". The accounting
  counts a `\b`/`\B` nested in a lookbehind as one character, not as one
  more than the lookbehind's move (the same page warns
  `PCRE2_INFO_MAXLOOKBEHIND` is unreliable for nested lookbehinds). Nothing
  documented makes `\b`/`\B` start-offset-dependent in UTF mode only; byte
  mode shows the documented behaviour.
- **Impact on pcrec**: none on correctness; pcrec follows the documented
  semantics and agrees with libpcre2's byte mode in both `-e byte` and
  `-e utf8` at every offset (checked on the repro shapes). Any differential
  that runs a UTF search from a start offset on a pattern with `\b`/`\B` as
  the first item of a lookbehind will show a spurious DIFF at the offset
  where match position minus the lookbehind's reach equals the start offset
  (none in the committed corpora today, which pass); such cells need a
  `# pcre2-only`-style exclusion or an offset skip when they appear.

## U30 — PCRE2 10.46: auto-possessification makes `e+` possessive before an atomic group that can match the empty string, so a match is lost (lane k195fix, 2026-12-22)

- **REPORTED UPSTREAM by others** (read 2026-12-27): https://github.com/PCRE2Project/pcre2/issues/1100, open, 10.00 to 10.49 and master; a fix is
  proposed in PR #1123, open. Not to be filed again. Smallest form: `1*(?:a)?+1` on `1`; JIT and interpreter alike.
- **Status**: reported-by-others (ALREADY REPORTED UPSTREAM as #1100 by others;
  owner 2026-12-27: do not file, do not reconsider). Interpreter only (no JIT probed); 10.49 not tested.
- **Repro**: `e+(?>(?:ab)*?)e` on `eee`: NO MATCH; expected (0,3). The same
  with `(?>(?:ab)*)` and `(?>(?:ab)??)` in the middle.
- **Isolation**: under `(*NO_AUTO_POSSESS)` the first pattern matches (0,3);
  under `(*NO_START_OPT)` it still does not. The group can match the empty
  string, so the `e` after it must be able to take back a letter from `e+`.
- **Control**: python 3.14 `re` (which has atomic groups) gives (0,3) for
  the lazy and the greedy form.
- **Documented behaviour**: pcre2api, `PCRE2_NO_AUTO_POSSESS`: the
  optimization "turns a+b into a++b in order to avoid backtracks into a+
  that can never be successful". Here the backtrack is successful.
- **Impact on pcrec**: none on correctness; pcrec gives (0,3) for all three
  (`--features all`, main at 966242d7a). A
  differential against libpcre2's default options shows a spurious DIFF on
  this shape; confirm such a cell under `(*NO_AUTO_POSSESS)`. See also U18.

## U31 — PCRE2 10.46: a start optimization loses a match when a branch begins with a back reference to the group it stands in (lane ceiling2, 2026-12-24)

- **REPORTED UPSTREAM by others** (read 2026-12-27; the same mechanism by its text, `(a|\1?)x` on `x`): https://github.com/PCRE2Project/pcre2/issues/1099, open; fix
  proposed in PR #1125, open. Not to be filed again.
- **Status**: reported-by-others (ALREADY REPORTED UPSTREAM as #1099 by others;
  owner 2026-12-27: do not file, do not reconsider). Interpreter only (no JIT probed); 10.49 not tested.
- **Repro**: `((?:a|\1*)b)` on `b`: NO MATCH; expected (0,1). The same with
  `((?:a|\1*)bb)` on `bb` and `((?:a|\1?)bcb)` on `bcb`.
- **Isolation**: under `PCRE2_NO_START_OPTIMIZE` all three match; under
  `PCRE2_NO_AUTO_POSSESS` they still do not. `(\1*b)` on `b` matches by
  default, so the other branch is needed.
- **Why a match is right**: group 1 is not set at that point, so `\1` fails
  and `\1*` matches the empty string; the branch then matches `b`.
- **Impact on pcrec**: none; pcrec gives (0,1). A differential against
  libpcre2's default options shows a spurious DIFF on this shape; confirm
  such a cell under NO_START_OPTIMIZE. Instrument:
  docs/dev/lanes/ceiling2_evidence/p2.py (on lane/ceiling until it lands).

## U32 — PCRE2 10.46: auto-possessification makes `e+` possessive before a possessive optional group that can match the empty string, so an assertion after the group cannot take a letter back and a match is lost (review r385 F6, checked by lane caretua3fix, 2026-12-26)

- **REPORTED UPSTREAM by others** (read 2026-12-27): U30's issue #1100 and PR #1123. Seen again: `(\W|(?:\n^)?)\d*(a)?+\w{2}(?m:$)` on `11`
  (caretua4's sweep, 2026-12-27): default and JIT no match, `NO_AUTO_POSSESS`, Python and pcrec (0,2).
- **Status**: reported-by-others (ALREADY REPORTED UPSTREAM as #1100 by others;
  owner 2026-12-27: do not file, do not reconsider). Interpreter only (no JIT probed); 10.49 not tested. The
  fault is U30's (the item after `e+` is atomic and can match nothing); the
  shape is new: what follows the group is an assertion.
- **Repro**: `^\w+(?m:$)?+(?<=b)` on `ba` (and on `ba abaa`): NO MATCH; expected
  (0,1). ` \d+(a)?+(?!b)` on ` 12ab`: NO MATCH; expected (0,2). The same with
  `(?:$)?+` and `(?:a)?+`.
- **A reference after the group** (lane k265, 2026-12-27) loses the match the
  same way: `(?J)b+(?<n>k)?+(?<n>)\k<n>` on `bbk`: NO MATCH; expected (0,1),
  which `PCRE2_NO_AUTO_POSSESS` gives.
- **Isolation**: under `PCRE2_NO_AUTO_POSSESS` both match as expected; under
  `PCRE2_NO_START_OPTIMIZE` they still do not. Without the possessive mark,
  `^\w+(?m:$)?(?<=b)`, the default matches (0,1); with `(?:\b)?+` or `(?:x$)?+`
  in the middle it matches too.
- **Seen again** (lane shown4, 2026-12-27, 10.46):
  `(\W|(?:\n^)?)\d*(a)?+\w{2}(?m:$)` on `1a`, `11a`, `\n1a` (expected (0,2),
  (0,3), (0,3), as python and pcrec say); tests/shown/repeats.rxt takes the
  `(*NO_AUTO_POSSESS)` answers.
- **Control**: python 3.14 `re` (possessive items) gives (0,1) and (0,2).
- **Documented behaviour**: pcre2api, `PCRE2_NO_AUTO_POSSESS`, as quoted in U30:
  only backtracks "that can never be successful" are to be avoided.
- **Impact on pcrec**: none on correctness; pcrec gives (0,1) and (0,2)
  (`--features all`). A differential against libpcre2's default options shows a
  spurious DIFF on this shape; confirm such a cell under `NO_AUTO_POSSESS`.

## U33 — PCRE2 10.46: the JIT crashes, or loses a match, on a possessive counted group whose branch begins with a reference to the group itself (lane hunt2, 2026-12-28; checked by main)

- **Status**: fixed in 10.50 (run by main, 2026-12-28, 10.50 built with `--enable-jit`: JIT and interpreter agree). Nothing to file; not searched for among upstream's reports. 10.47 to 10.49 not tried.
- **Repro** (libpcre2 10.46-1ubuntu0.1, no options, no pcrec: docs/dev/lanes/hunt2_evidence/jitcrash.c, on lane/hunt2 until it lands): `(\1.*|\w){3,}+` on `aac`: segmentation fault in `pcre2_match` after `pcre2_jit_compile`; the interpreter matches.
  `((\2.|\w){3,}+)` on `aac`: the JIT says no match, the interpreter matches.
- **Control**: without the possessive mark, `(\1.*|\w){3,}`, the JIT is right.
- **For us**: an oracle that uses the JIT must not be asked these shapes on 10.46.

## U34 — PCRE2 10.46: the JIT loses a match on two adjacent loops of literals before `\w{2,3}$`, only with UTF and UCP together (lane k277, 2026-12-28; checked by main)

- **Status**: right in 10.50 (run by main, 2026-12-28: JIT and interpreter agree). Nothing to file; not searched for among upstream's reports. 10.47 to 10.49 not tried.
- **Repro** (libpcre2 10.46, no pcrec): `(?:(?!abaa[ab])a|)(?:ab){2}\w{2,3}$` on `ababaa`, options UTF|UCP: the JIT says no match, the interpreter 0..6.
- **Control**: with no option, UTF alone or UCP alone, JIT and interpreter both say 0..6; so does pcrec.
- **For us**: an oracle that uses the JIT gives a false difference on this shape on 10.46.

## U35 — GCC 14 to 16: compile time exponential in the number of labels that jump at each other, in the value-range pass (lane gcchang, 2027-01-01)

- **Status**: suspected-bug, NOT FILED (the owner decides). GCC, not a regex engine: listed here since our generated C can have the shape.
- **Repro** (no pcrec, 42 lines): docs/dev/lanes/gcchang_evidence/repro.c, `gcc -O2 -c`: 18 labels, each with a `switch` that can jump to
  all of them, and a variable that is only ever 1 or 2. Over 10 s at -O2, -O3 and -Os. 12, 13 and 14 labels: 0.42, 1.30 and 3.55 s.
- **Control**: 0.02 s with `-fno-tree-vrp`, at -O1, and with clang 21.
- **Cause, by trace and by reading**: the range of each label's PHI is calculated about 5,000 times at 9 labels; in gcc 15 a recalculation
  makes the dependent PHIs stale even when nothing changed.
- **Upstream**: no report of this symptom found (Bugzilla, 2027-01-01). Trunk's r17-2181 (PR125758) changes that rule, so gcc 17 may be
  cured; not tried. The gcc-16 branch does not have the change. The owner ran it on Compiler Explorer (2027-01-01): 16.2 at -O3 is stopped after 20 s. 13.1 finishes at once and 14.1 does not: a REGRESSION of gcc 14. Trunk finishes at once: CURED for gcc 17; the report would ask for a testcase and a backport.
- **Draft of the report**: docs/dev/lanes/gcchang_evidence/report_draft.txt; how to file it: HOW_TO_FILE.txt beside it.
- **Impact on pcrec**: the `switch` row of the DFA writer on lane/walkutf (15df3b2e1) reaches it at 5 to 6 non-Latin words before `\z` with
  a second branch; main at abi 124 writes those patterns without a `switch`. What not to write: docs/dev/lanes/gcchang_report.md.
