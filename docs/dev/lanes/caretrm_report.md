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

## Corrections of r380
Lane caretrmfix, 2026-12-25. No change of behaviour in `src/`: comments only.

- **Order (F1).** `lane/k263` is merged in (`88cb375c1`). Its pins stand where only it moved them; the rest were re-made by
  `scripts/regen_pins.py` (lost=0: census 389/8615 to 390/8694 files/blocks, 39 start-set rows, the D3 census) and, in
  `run_expansion_diff.sh`, by its own generator (+3 blocks, +42 cells; its DELTA 10). The lookaround population stays 119.
  The mech shard table was regenerated (S5472, S5473 were in no shard).
- **F1's cases** are in `tests/assertions/never_item.gen.py`, answers from libpcre2: `^b|(?!)(?:c^)?+`,
  `^b|(?!)(?:^c)?+$`, `(?!)(?>(?:c\G)?)$|^b$`. All three: rc 1 at `a9f7a504f` (compound part 'q' refused), rc 0 now.
- **The aimed set** (the review's, 220 patterns): the base `5e98b8300` refuses 60 (K263), `a9f7a504f` 80, the tip none; the
  20 that `a9f7a504f` adds all compile. `--engine=dfa` over the corpus file: 0 undocumented refusals, 0 mismatches (the K35
  floor lines are the one-file subset).
- **F2, F5** as text: the design's RM-3 section, `startanch.h`, `scan_choice.h`. **F3, F4**: the design, "U-A1's first commit".
- **Ruling R-4** (row S5475 was an anomaly in the cloud): its target is now `tests/assertions/absolute.rxt`. Under the plant
  other files of the directory hold an artifact that fails `-Werror`; this one has none, and 403 cases go red on the refusal
  the row names. Run through the matrix runner at `5458c4987`: DETECTED, 0 anomalies.
- **Checks.** `make strict` green; cloud population, reach-arm lint and sabotage anchors green.
- **The other engine flags.** `emit_sweep.py` with `--extra=--engine=dfa` and `=--engine=vm`, base `lane/landstack10`
  merged with `lane/k263` (commit `ae383c9ac`, on no branch), one process, jobs `150-caretrmfix-sweep-{dfa,vm}`, both
  green: **0 movers, 0 asymmetric** in every stream over 8,694 corpus pattern rows (dfa: default and registry dumps, the
  streams that run there, 5,814 compiled; vm: also the VM C, the VM listing and 40 producing composition files, 8,015
  compiled). Self-check passed in both. Not run: `facts`, whose `used` column moves by ruling R-2.
- **Cloud `test` at `a9f7a504f`, registry:** `SA_ANY` is a bit name, added beside `SA_BOT` and `SA_GSTART` on the allowlist
  of `tests/registry/limits_check.sh`, with its reason. That check by hand: 46 passed, 0 failed.
- **OWED.** `202-caretrm-final-sections` (from 02:50) tests this tip; no test section has run on it.
