# utfmemchr: K237, utf8 `$|a` loses its memchr

## Summary

K237 is fixed on `lane/utfmemchr` (cut from `d908d9708`). Two changes, in this
order (ruling R-1):

1. `7ec8493a9`: a start state that no prefilter owns may carry a stay skip
   (`pick_skip_states` excluded it whether or not the chosen prefilter form
   emits anything). Sabotage S5283; a `startskip` cell in
   `tests/codegen/run_codegen_tests.sh`.
2. `94c4a66d3`, `0bffd6151`: the machine's start-gate node is built only where
   an empty match can lie inside a character (new E1 fact
   `nullable_before_high`, `pcrec_startgate_node_needed`). The offset-0 rule
   and ENG_ATTEMPT's skip still ask nullability, so no attempted position and
   no give-up changes. `GATE_LOSES_MEMCHR` and its exemption are deleted.
   Sabotage S5282; S236 re-aimed at the node predicate, S234 re-anchored.
   Spec: `facts_listing.md` §4.1.2¶5c, one wording fix in `match_api.md` §6.3.

K237 is fixed; `known_issues.md` is not edited here (the entry is on main).

One named loss is accepted (R-2), see Census.

## Census

**The admission test.** The gate node (`N_CSTART`) was built when
`pcrec_startgate_needed` answered yes, which asks "can the pattern match
empty?" under an encoding with non-boundary positions. The node splits the
search machine's start state from its resting state on the next byte, so no
start state keeps a small escape set and the prefilter is lost. The question
it needed: "can an empty match be accepted where the next byte is not ASCII?"

**Count.** A first prototype over the whole corpus (6424 distinct patterns,
`-e utf8`) moved 66 patterns, not the two known, so the lane built. The final
stack against the pre-change binary (`--features all`, emitted C compared):
91 movers under utf8, 23 under byte (change 1 only).

**Encoding tests in `src/`.** `encoding == PCREC_ENC_UTF8`: 3 sites, all in the
substitution code (`subst_template.c`, `emit_subst.c`), each about case
mapping or units, none about start positions. Start-position code reads the
backend's `start_cls` (no encoding name); no sibling site asks "is it utf8?"
for this question.

**Answers.** Every mover, old artifact against new, `rx_search` and `rx_match`
from every start position, 363 subjects each with ill-formed ones: identical
for all 91 utf8 and 23 byte movers. The K237 change alone was also run under
`-fno-startpos-guard` (identical; that arm was not repeated on the final
stack). Against libpcre2 on well-formed subjects: all agree. On ill-formed
subjects libpcre2 and pcrec differ on many `$`/`\z` patterns, identically
before and after (the K74 family). Nine `${v}` patterns have another entry
signature and were not run by the first, wider driver pass.

**Instructions** (`perf stat`, 100 searches and matches over 64 KB, ASCII and
mixed text): every mover is within 0.5% or faster, down to 0.10x (`$|a`),
except **`(?:$|[^abc]){2,}` on mixed text, 1.082x** (1.004x on ASCII). It now
takes the byte-class prefilter its byte twin takes, on a subject where nearly
every position is a candidate. R-2 accepts it, with no special case. The
same prefilter helps where candidates are sparse: on 64 KB of repeated `abc`
ending `zz` (100 searches) the new artifact runs 46.6M instructions against
98.8M before, 0.47x. `$[^\n]*`, 2.3x slower with change 2 alone, is
restored by change 1.

## Checks run

On `61cfe9229`: `make strict`, `run_encoding_checks.sh`,
`run_facts_checks.sh`, `run_dfa_stamps.sh`, `test-startset`, `test-doc-lint`,
`test-claudemd-size`, `test-spec-history`, `test-plan-lint`,
`test-cloud-population`: all rc 0. Mech rows S5282, S5283: DETECTED. S236,
S234: DETECTED (at `4a98e36ab`, before the reorder). `test-registry` rc 0 at
the pre-reorder tree. Sabotage anchors and reach arms: green.

No `.rxt` rows were added: the fault was speed only, no pattern answered
wrongly.

## State at handoff

Rulings applied: R-1, R-2. `main` is merged in. Owed: the cloud `test`,
`asan`, `ubsan`, `mechrows` runs (which carry `test-codegen`, the corpus and
the registry on the final tree).

Logs and census scripts: `/var/tmp/pcrec-pcrec/scratch/utfmemchr/`.
