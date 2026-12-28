# hunt1: looking for wrong answers in the rules that let a loop skip backtracking

Lane hunt1 (opus), 2026-12-27/28, base e21a74666. Nothing under `src/`, `cli/`, `lib/` or `memfn/` changed.

## Result

- **No wrong answer was found in possessify or in anything that reads, copies or removes its marks.**
- **One wrong answer was found beside it (K275, working name; sent to main when found):** a lookaround under a quantifier with no
  upper limit gets one pass too few. Switching possessify off does not cure it.
- The premise test holds: `b+(k*+)\1` on `bbk` gives 0..1 on this base, as libpcre2 does.

## K275: a lookaround under `+` or `{3,}`

`^(?=(b\1*))+\1$` on `bbbb`: libpcre2 10.46 answers 0..4 with group 1 = 0..4 (interpreter with and without auto-possessification, and
the JIT); pcrec says no match, also with `--harness=no-possessify`.

**Cause.** PCRE2's manual (pcre2pattern, "Assertions"): "an unlimited maximum repetition is changed to be one more than the minimum.
For example, {3,} is treated as {3,4}". So `+` is `{1,2}`: a second pass is made, and it can set a group the first could not, because
the group now has a value to refer to. pcrec treats the loop as any other: a pass that took nothing ends it, so it makes `m` passes.
Written with its limit, `^(?=(b\1*)){1,2}\1$`, pcrec answers as libpcre2 does.

**Class.** A construct whose repeat count PCRE2 rewrites, compiled with the count as written. The general rule "an empty pass ends the
loop" is right for groups and is applied to a lookaround, where every pass is empty. Not located in `src/`: the cause above comes from
the bounded spelling being right, not from reading the loop's code. The fixing lane should confirm it there. A likely shape is to
rewrite the count where the quantifier is attached to a lookaround (`src/parse/parse.c` near 2104, one place); I built nothing.
`docs/spec/pattern_language.md` §7.4 paragraph 6 says "required once otherwise", and changes with the fix.

**One case the rewrite may not cover.** `(?=(b\1*)){2,}` WITHOUT an anchor on `bbbb`: libpcre2 gives group 1 = 0..1, pcrec 0..4, while
with `^` in front both give 0..4. By its own manual libpcre2 should give 0..4, so this looks like a libpcre2 oddity. Not chased; please
have it judged before a test pins it.

**It does not need a group that reads itself.** `^(?*(a)|(aa))+\1\2$` on `aaa` (a lookahead that can be tried again): libpcre2 0..3,
pcrec no match.

### Patterns for the suite

`hunt1_evidence/k275.gen.py` is ready for `tests/lib/p2gen.py`, which writes the `.rxt` with libpcre2's answers.

| pattern | text | libpcre2 10.46 | pcrec |
|---|---|---|---|
| `^(?=(b\1*))+\1$` | `bbbb` | 0..4, g1 0..4 | no match |
| `^(?=(b\1*))+?\1$` | `bbbb` | 0..4, g1 0..4 | no match |
| `^(?=(b\1*)){3,}\1$` | `bbbb` | 0..4, g1 0..4 | no match |
| `(?=(b\1*))+` | `bb` | 0..0, g1 0..2 | 0..0, g1 0..1 |
| `^(?=(?:(\2a)\|(a)))+\1` | `aa` | 0..2, g1 0..2, g2 0..1 | no match |
| `^(?*(a)\|(aa))+\1\2$` | `aaa` | 0..3, g1 0..1, g2 0..2 | no match |
| `^(?=(b\1*)){2,}\1$` | `bbbb` | 0..4, g1 0..4 | same |
| `^(?=(b\1*)){1,2}\1$` | `bbbb` | 0..4, g1 0..4 | same |
| `^(?=(b\1*))*\1$` | `bbbb` | no match | same |
| `^(?*(a)\|(aa)){1,2}\1\2$` | `aaa` | 0..3, g1 0..1, g2 0..2 | same |

The hand patterns (`hunt1_evidence/hand.tsv`) are right today. They are worth adding as a differential list rather than one by one.

## How it was searched

1. **One rule at a time.** `hunt1_assumptions.md`: 34 assumptions, each with its place in the code, what was tried and the result.
2. **The marks themselves (`hunt_rule.c`).** The library is linked in; after possessify the marked tree is written back as a PCRE2
   pattern, once without marks and once with each marked loop made atomic. libpcre2 then answers the original, the unmarked and the
   marked pattern on every text of up to 6 characters over a 3-character alphabet (fewer characters for costly patterns), some start
   positions above 0, and longer texts in the last versions. Whole match and every group are compared. Marked against unmarked differing
   means a wrong mark ("MARK"); unmarked against the original differing means an earlier pass, or libpcre2 itself ("PRE").
3. **The emitted C (`hunt_emit.c`).** The same generator; the C is compiled and run against libpcre2, each pattern under one of 12
   switch sets (engine chosen or VM; no-possessify, no-revdet, no-counter, unroll 1, 2 or 3, no-atomic-discharge, no-poss-ctx-follow).

### What held

| instrument | patterns with a mark | answers compared | wrong marks / wrong C | differences not from the marks |
|---|---|---|---|---|
| the marks | about 2.4 million | about 3.6 thousand million | 0 | 15 in the two long runs |
| the emitted C, random | 89,134 of 148,448 compiled | 407 million | 0 | 1 |
| the emitted C, hand patterns in 12 switch sets | 726 of 2040 | 6.9 million | 0 | 0 |

The 16 differences not from the marks: I read each one, and by shape they are K275 or the known libpcre2 bug U1 (a `{0}` group holding
an anchored choice). I shrank and re-ran only some of them.

**Does switching the rule off change the C?** Of 500 random marked patterns, 458 get different C with `--engine=vm` and 342 with the
engine left to pcrec (`differ.sh`). So 42 and 158 of 500 test nothing in the emitted-C comparison; the marks comparison does not
depend on this. The three-way comparison the brief asks for (default, rule off, libpcre2) was not made pattern by pattern: each
pattern ran under one switch set, against libpcre2.

### Can the search see a mistake?

Each planted mistake (`plants.diff`, scratch build only), 40 s of the marks instrument, one seed (`plants_rule.txt`). Counts are
patterns with a wrong answer; with no plant it is 0.

| plant | found | plant | found |
|---|---|---|---|
| 1 overlapping choices ignored | 128 | 12 left-side test without "at least one pass" | 11 |
| 2 "a pass begins a longer pass" dropped | 76 | 13 left-side test for lazy loops | **0** |
| 3 two empty ways dropped | 3 | 14 a mixed last character read as in the class | 2 |
| 4 lazy condition dropped | 883 | 15 atomic body sees what follows outside | 2 |
| 5 "the group varies" dropped (K265) | 3 | 16 atomic group deleted without its follow | 224 |
| 6 enclosing loop forgotten | 119 | 17 conflict inside the body ignored | 71 |
| 7 character above 255 cut to a byte | 192 | 18 a gate at the end of text forgotten | 8 |
| 8 caseless reference not folded | **0** | 19 a gate at the start of text forgotten | 20 |
| 9 follow of a call forgotten | 5 | 24 a call read as empty | 109 |
| 10 `\G` read as empty | 9 | 25 `{0,n}` not seen as skippable | 186 |
| 11 lookaround read as empty | 65 | | |

- **Plants 8 and 13 were missed in this run.** Earlier 30-second runs with other seeds found 1 and 3. At a rate that low, "held" is weak
  for these two rules; the caseless-reference rule leans on its hand patterns (A10).
- Emitted-C instrument, shorter runs with other seeds: plant 2 found 1, plant 4 found 28, plant 6 found 4. Four plants of its own: the
  backward walk without its uniqueness tests, 9 (plant 20); without the forward test only, 2 (plant 23); two in the emitter's cut
  (21, 22), which the emitter's own internal-error checks stopped before any C was written.
- **No plant exists for the counter loop, unrolling or alternation factoring**, so for those the result says less.

## Not covered

- Callouts: not compared at all, though pcrec supports them.
- Conditionals, branch reset, `\R`, `\X`, backtracking verbs and newline modes: pcrec refuses them, so there is nothing to test.
- `${var}` and `&` programs: libpcre2 has no counterpart.
- Of about 319,000 patterns generated for the emitted-C runs, 26 % were skipped (by size, or for carrying no mark) and 27 % refused by
  pcrec under their switch set. Large emitted programs are therefore under-sampled; large counts have only a dozen patterns run by hand.
- Emitted C was compiled with `gcc -O0` only.

## Groups 2 and 3

My judgement, not a measurement: more promising than this group. These rules were reviewed three times in two days, and each one is a
short statement that can be attacked directly. The one find came from the loop around a lookaround, where a general rule meets a
construct PCRE2 treats specially, and nobody had looked there. I would start the next groups at such meetings: a quantifier on
something that is always empty, and counts PCRE2 rewrites. `hunt_emit.c` can be used as it is; `hunt_rule.c` only fits rules that
leave a mark on the tree.
