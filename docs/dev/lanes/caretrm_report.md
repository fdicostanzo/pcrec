# Lane caretrm: RM-1 and RM-3, the two clean-ups in front of the one-pass `^` search

## Summary
Both units are built. RM-1 (`ca84e0ac7`): which scan a pattern takes is one declared table; no emitted byte moves. RM-3
(`0d15a94af` to `9d26f251b`): the split's admission asks the pattern's property, not a row's name. No corpus or realistic pattern
moves by default; the forced-engine arms are queued. 8 of 12,000 GENERATED patterns move, accepted by ruling R-3.
**Cause.** Before the call arm 13 moved (7 and 6 in the two sets). In 5 of them the branch that looked unanchored CALLS an anchored
group; the walk now reads the call and they are gone (my first report blamed dead branches for all). The 8 left each have a
branch that can never match, which the walk counts as an unanchored way to match. One attempt before, a split now:

| mover | dead branch | C bytes old, new | text bytes old, new (`-O2`) |
|---|---|---|---|
| `(?!)[a-c]*\A[ab]$\|^(?:(?m:^))?\z\|\A(?<!b)(?:(?<=a)(?m:$)\|a{0,3}$)+$` | `(?!)` first | 21087, 23557 | 4239, 4247 |
| `\Ga?(?<=a)$\|(?!)a^(?:^[ab](?:ab)?)+` | `(?!)` first | 16445, 18600 | 3623, 3623 |
| `\A(?:ab)?(?:(?:ab)?\b^(?!))?$\|(?!)\b(?:\Ba?^(?!)\Z\|\G(?<!b)b*$){1,2}` | `(?!)` first | 16787, 18977 | 3711, 3775 |
| `(?(DEFINE)((?m:^)\z))(?:(?!b)^\B\Z\|(?1)[^\s\S])` | a byte after `\z`, by a call | 15302, 17409 | 2159, 2431 |
| `(?!)[^\s\S](?:\G[^\s\S]\|\z){1,2}\Z\|^b*(?:^$\|^\|b(?=a)\z)+` | `(?!)` first | 16192, 18310 | 3351, 3487 |
| `^(?:ab)?\s+\Z\|(?!)a?^\b$\|\G\z` | `(?!)` first | 17300, 19554 | 3885, 3893 |
| `(?(DEFINE)((?!)a{0,3}\z))(?:^$\|(?1)[^\s\S])` | `(?!)` first, by a call | 14776, 16865 | 2159, 2431 |
| `(?!)a(?m:^)(?<!b)(?:(?<!b)\A\B\Z\|^b*$\|^(?<!b)\Z){1,2}(?m:$)\|(?m:^)(?:^[ab]\|\G[a-c]*b)\Z` | `(?!)` first | 13231, 15539 | 2775, 2759 |

Engine `dfa` old and new on all 8. Answers (byte artifacts, every subject up to 5 characters over `a b x \n`, every start): 7,737
searches a pattern, 0 differ. Not timed. Data: `caretrm_evidence/movers.tsv`.

## Decisions
- Rulings R-2 and R-3 as given (`caretrm_rulings.md`). The call arm is six lines and reads only spliced calls, which no cycle holds;
  any other call is "not every way". `pcrec_start_anchor`, whose answer is stamped, does not change.
- A1 is three conjuncts: A1 (DFA chosen), A1p (partly anchored, more than one attempt asked), A1m (not proven to match nothing).
- R-2: in `--emit-facts`, `used` of `never_matches` goes `no` to `yes` on 145 of 6,688 real patterns, nothing else (before the call arm).
- `declines.tsv`: 4 candidates A1 to A1p, admits the same. S306, S1188 re-aimed; S5475 to S5481 new. A stray `/tmp/x` was deleted.

## Checks run
- `bytecmp.py` against `5e98b8300`: RM-1, 6,688 real patterns, six arms, 0 moved. Final source, same patterns, default engine, byte
  and utf8, 0 moved; generated, seed 1 5 moved, seed 2 3 moved, the same in utf8.
- S5475 to S5481 planted by hand on `9d26f251b`, each red for its reason. Green on it: `make strict`, check_declines (19 controls),
  run_facts_checks, the table and reader checks, sabotage anchors, cloud population, reach-arm lint.

## State at handoff
Branch `lane/caretrm`, not merged; the final sha is in the message. OWED, queued on it:
- `200-caretrm-final-bytes`: six arms over the 6,688 real and 33 hand patterns, one process; must end GREEN with 0 moved.
- `202-caretrm-final-sections`: 22 sections from 02:50 on 2026-12-26. No test section has run on either unit yet.
- Main sends: cloud `test`, `mechrows` S219,S306,S440,S1157,S1176,S1188,S3032,S5475 to S5481, and the critic. Not run: the other
  engine flags of `emit_sweep.py`.
