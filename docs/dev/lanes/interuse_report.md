# interuse: using `A&B` and `A&~B` in our own tests and analysis

Lane interuse (opus), 2026-12-31, branch lane/interuse on 1438b4f50. Nothing under `src/`, `tests/` or `scripts/` changed.
Paper: `docs/dev/devmethods/intersection_in_tests.md`. Evidence: `docs/dev/lanes/interuse_evidence/`.

## Summary

- A pattern `A&~B` that can match nothing proves "every match of A is a match of B" for all texts, in about 2 ms.
- Proved: 11,587 facts stated over 2,462 corpus patterns; none wrong. No bug found in today's compiler.
- Two new bugs planted in the facts passed the three suites that check facts; the proof sweep caught both (80 s). The corpus
  answers catch them too, the first by 1 case of 4,080 in the 11 files run.
- Useful: facts, equal spellings, test texts made to order, splitting texts, groups at a fixed place, place sets of the search, predicate definitions.
- Not useful: moving groups, the finisher table, one writer for DFA code, the size of the group step.
- It speaks of sets of texts, not of the reported match. Where a start has only one possible end (2,153 of 2,958) the two are the same, and that can be asked.
- It cannot check our rewrites by itself: both sides pass through the same compiler.
- The paper has 23 `&` patterns for test and timing sets, each agreeing with libpcre2.

## What exists already

- The operator's own tests, `tests/bool_ops/` and `tests/bool_ops_d27/`, check it by enumeration against libpcre2 and python. None uses it to test something else.
- D196 addendum 2 already names the never-match fact as an equivalence tool; checkers.md §7.4 designs `--compare`; checkers_arch.md (compare-means) and
  plan row [EQUIV-REPORTED] say equal sets are not equal matches. No report or test that uses `&~` as a proof was found.
- Facts are checked by hand rows (`run_facts_checks.sh`), the start bytes over the corpus against the DFA's tables (`tests/startset/`), the group places by a manifest.
- Rewrites are checked by two compiles over generated texts (`run_altdiff.sh`, `run_possdiff.sh`).

## What was tried

| what | result |
|---|---|
| six kinds of facts over 8,698 patterns with options | proved 11,587; wrong 0; too large 4; not sayable 3,183, and 9 more empty for want of any text |
| patterns not asked | 4,700 refused inside `&` (2,931 for a lookaround or `\b`), 606 refused anyway, 46 never match |
| four planted bugs of the matrix, one pattern in four | caught: 172, 84, 19, 103 wrong claims |
| two new planted bugs, whole corpus | caught: 4 and 13 patterns; python confirms a text for each |
| definitions against their escapes | 27 equal, 8 refused |
| counts written out | 144 equal, 1 refused; one copy left out: 139 differ, 5 truly equal; python agrees with every answer |
| 23 patterns mixing `&` with other features | all agree with libpcre2, groups included |

Time: the sweep 77 s and the pairs 4 s with two processes, on a box that was also running other jobs. The compiler is a copy of main's build of 10:59.

## What did not work

- My first claims were too weak or too large, not wrong: a filter takes `-i` from the command line; `.{0,K}b` blows up where `[^b]{0,K}b` does not; without `^` in front the machine
  starts again at every position. `\A` in front needs module `assertions`, and a sweep built on it silently lost half its patterns; the count of refusals showed it.
- A mark around a group fails under a repeat and around an anchor.
- `~(B&C)` is refused, so an equality with several filters is one question a part in one direction.
- Two UTF-8 patterns of the mixed set were refused as first written (a `$` inside a lookahead; `\p{L}{2,6}` caseless is too large) and were rewritten.
- Not tried: the 282 predicate mutants of [PRED-MUT-CHECK]; a planted bug in the DFA builder itself; the full corpus under the two new plants.

## Special needs

The table is in the paper. In order of worth: the fact sweep as a suite (small; at the next change to `src/facts/`); an exit status for "matches nothing" (small; the owner asked for it on
2026-11-09); the rewritten pattern as text (the one gap that blocks a whole use); `--compare`; a shortest text; a corpus line; the sets in the `cover` listing.

## For the brief template

One line for BRIEF_TEMPLATE.md, if main wants it: "PROOFS BY INTERSECTION: <none | the section of docs/dev/devmethods/intersection_in_tests.md that applies: 1 facts, 2 equal spellings, 3 test
texts, 4 splitting texts, 5 fixed groups and predicate definitions, 6 `&` patterns in the population>".
For [FEATURE-MIX]: section 6 and `mix.py` are its first rows. None takes the window or landmark search; those need the `route` family of `span_answers.py`.

## For the owner

You can now ask pcrec "is every match of this also a match of that?" and get a proof for all texts instead of a test on some. We asked it about everything pcrec states about the patterns
in our tests, and found nothing wrong. It is worth keeping as a regular check, because it caught two planted mistakes that our fact checks missed. It says which texts match, not
which match is reported first, so libpcre2 stays the judge of that. No decision is needed now.

## STATE AT HANDOFF

Rulings file: last entry applied R-1. Done: the paper, the evidence, the CLAUDE.md entry. Checks green: test-doc-lint, test-claudemd-size, test-spec-history, test-plan-lint. No job queued, no cloud run.
OWED: none

Scratch: `scratch/interuse/` holds seven copies of the compiler (10 MB each), the sweep outputs and small test programs; nothing there is needed again.
