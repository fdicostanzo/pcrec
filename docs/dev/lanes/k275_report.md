# Lane k275: an unlimited count on a lookaround is minimum + 1 (K275)

2026-12-27, sonnet, branch lane/k275 from f5a22038b.

## The fix
PCRE2 turns an unlimited maximum on an assertion into minimum + 1. pcrec now does the same, once, in `p_rep`
(`src/parse/parse.c`). A node knows it is a lookaround as written by a new flag `Ast.look_item`: set by
`pcrec_look_lower` on whatever it returns (a lowered one-character lookbehind is an A_CTX, so the node kind cannot say),
cleared by `pcrec_wrap_bare_anchor` at every group's `)`. No engine rule changes; no abi bump.
Spec: `pattern_language.md` 7.4 paragraph 6 rewritten. Premise test held before the change.

## Where the regression came from (ruling R-1)
Bisected to `bf33d2dab` (2026-10-22, merge of lane/corefix, **K128**): `X{m,}` no longer iterates again after an empty
last mandatory iteration. That is PCRE2's rule for a repeated GROUP and stays. Before it, pcrec's `+` ran a second pass
and matched by accident. PCRE2 never has an unlimited repeat on an assertion, so the empty-iteration rule never applies
there; the fix supplies that rewrite and leaves K128 alone. Not a wider rule: plain-group witnesses agree with
libpcre2 both before and after (`^(?:(?=(b\1*)))+\1$` is no match in both). The bisect took 12 builds, not the 6 the
ruling suggested (`borrowtree --build`, 2 jobs each).

## What libpcre2 10.46 does (passes counted with callouts; `k275_evidence/table.py`, `co.py`)
Spellings tried: `(?=` `(?!` `(?<=` `(?*` `(?<*` and every alpha name (`(*pla:`, `(*nla:`, `(*plb:`, `(*nlb:`,
`(*napla:`, `(*naplb:` and the long forms). All give the same row. (The negative lookbehinds run no body on this
subject, so their count is not observable.)

| count on the lookaround | passes | meaning |
|---|---|---|
| `+`, `++` | 2 | `{1,2}` |
| `*`, `*+` | 1 | `{0,1}` |
| `+?`, `{1,}?` | 1 | lazy takes the minimum |
| `{3,}` | 4 | `{3,4}` |
| `{2,}` | 3 | `{2,3}` |
| `{2,4}`, `{5}` | 4, 5 | unchanged |
| `(?:LA)+`, `(LA)+`, `(?>LA)+` | 1 | a group is not an assertion |
| `(?:LA){3,}` | 3 | same |

Answers on `bbbb` for `^LA(b\1*))Q\1$` with `+ {1,} {1,2} +? ++ {1,}?`: 0..4; with `* *+`: no match.
libpcre2 refuses `(?=a){65534,}` (too large); pcrec accepted it before and still does (not changed here).

## Tests
- `tests/lookaround/lookaround_count.gen.py` / `.rxt` (libpcre2 via p2gen): 66 blocks, both encodings; lookarounds
  whose later pass reads a capture, groups that must not change, negative ones and one-character lookbehinds.
  `(?#..)` is not built in pcrec, so the "something between" shapes use `\Q\E` and `(?x)`.
- Differential (`k275_evidence/diff.py`): 3,000 random patterns, spans and all groups, byte and utf8: 0 wrong, 0 refused.
  The unfixed compiler on 1,500 of the same: 62 wrong.
- Sabotage S5846 (the rule left out): DETECTED (264 fail / 476 pass).

## Emitted C (`scripts/emit_sweep.py`, ref f5a22038b)
Program-only; 0 refusal changes (9,196 compiles, 679 refuse on both sides). Movers, `k275_evidence/movers*.tsv`:
default engine 73 keys, 31 distinct patterns outside the new file; `--engine=vm` 136 keys, 82 distinct outside it.
All carry a count on a lookaround (`tests/lookaround/{captures,quantified}.rxt`, `tests/lookaround/d27/`). Typical move:
a `*` artifact loses its resume and trail frame arrays, because the count is now bounded.

## Validation (on the box, niced, two CPUs)
- `make strict` 0; `test-rxtsource` 348/0; `test-spec-history`, `test-plan-lint`, `test-doc-lint`, `test-claudemd-size` 0.
- `tests/lookaround` + `tests/backrefs` corpora: 22,805 passed, 0 failed.
- `check_admitted.py`: 0 failures. `AXES=--engine=dfa` on the new file: 0 mismatches, 0 undocumented refusals (the two
  floor lines are the expected noise of a one-file subset).
- `m6read_check_sab_anchors.py`, `check_sab_reach_arms.py --selftest` green. `cloud_population.sh` named S5846 missing
  from the mech shard table; `make cloud-reweight KIND=mech` rewrote the table.
- Pins (`regen_pins.py --note k275`): rxtsource, start-set forced manifest (+12 rows), D3 census/floor (compiles +33,
  records +1 to +3); nothing lost. The D3 rows' hand notes were already marked `[RE-READ]` on main; left as they are.
- Not run: `make test` whole (owner's box), REACH_ONLY mech.

## For main
- K275 in `docs/dev/known_issues.md` is not marked FIXED here (the entry is main's).
- Summary drift reported by `summary_lint.py --drift` (5 summaries) is none of this lane's anchors.
- The 7.4 paragraph 6 change and the history-index line are the only doc edits.

## STATE AT HANDOFF
Committed on lane/k275. Last ruling applied: R-1.
OWED: cloud `test` run and cloud `mechrows` S5846, dispatched as the last act (names in the handback message).
