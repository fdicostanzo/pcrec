# shownpat report (2026-12-25)

## Summary
Every pattern in `shown/out.tsv` is accounted for. No wrong answer and no internal error on any of them.
New: tests/shown/ (9 generated .rxt, byte and utf8, 1067 cases, ~26 s at PROCS=3), expectations from libpcre2 10.46;
tests/known_fail/req_lookahead_byte.rxt. No src/ change.

| out.tsv rows (124) | count |
|---|---|
| in tests/shown (or the new known_fail file) | 84 |
| already held elsewhere on main | 32 |
| held only on unmerged branches (not copied) | 7 |
| `(a)&a`: tests/bool_ops_d27 (make_cases.py 'fixed', cases.tsv) | 1 |

Branches: k261: `\w$|x\s\b$|\s$`, `(\B(?<=ab)\s+?$)`, `((?<=\W)\n?\s+?$)`, `(?s)\b_{0,2}(?>__).*\Z`.
k262: `(?=([a-z]+)+@)a(?=(@))`, `([a-z]+)+@$(?=(\n))`. backfloor: `(?i)error: (.*)`.

Refused by design (perr with offset, byte and utf8; libpcre2 also refuses): `(?<0>...)`, `\d(?<0>\d)`,
`key=(?<0>\w+)`, `\w(?<0>\w)\w`, `(?<0>)b`.

## Decisions
- Dropped: nothing. `([aeiou])[bcdfg][hjklm]...` is tested as written (dots are any-chars); `"(GET) ` looks cut off
  in out.tsv and is tested as the literal it is. I did not re-mine the chat, so a pattern main's regex lost is not found.
- One new directory: the patterns span a dozen modules. Default discovery picks it up; no shard table change needed.
- Engines and captures: left to `make test-axes`; no `engine vm` blocks duplicated.
- tests/lib/p2gen.py and p2probe.c: `off` (perr offset) and `limit` (raised match limit) added. libpcre2 gives up at its
  default limit on the 30-`a` subject; raised, it answers no match (~2 min to regenerate).
- tests/axes/run_axes.sh: `--engine=dfa` refusal list gains "bytes of emitted code (limit" (documented size limit,
  reached by `(?:^|x)[ab]*a[ab]{12}c`, which the default engine compiles).
- d3 floor: "failed compiles" rises 577->582, 577->582, 503->508, 530->536: the five perr patterns, plus in utf8 vm
  `(*UCP)\bfoo` (the declared refusal). Written with --accept-loss by the queued job below.

## Checks run
- tests/shown: 1067/0 plain, ubsan, asan+lsan. verify_rxt.py (python) on the new files: 0 failures.
- Planted wrong end offset in a copy of fields.rxt: red (3 failed cases). Not kept.
- run_axes.sh on tests/shown: --no-captures identical; --engine=vm 0 undocumented (6 declared refusals), no give-ups.
  --engine=dfa showed 16 undocumented refusals BEFORE the declaration above; not re-run after it.
- known_fail ratchet: the new file still fails (-2), as intended.
- test-rxtsource 347/0; test-registry, test-cloud-population, doc lint, plan lint, spec history, claudemd size: rc 0.
- Accounting: scratch/shownpat/account.py (`--list-source`): 0 unaccounted.
- NOT run: `make test`, `make strict` (no C under src/), startset section after its re-pin.

## State at handoff
Rulings applied: none were written.
OWED: (1) box queue job `shownpat-pins2` (d3 re-pin; writes tests/memfn/d3_census.tsv and d3_floor.tsv in this worktree,
uncommitted). Commit both; then delete the four `[RE-READ: written at ...]` marks in d3_floor.tsv (the old notes still
hold). Log: worktrees/.boxqueue/{done,failed}/*shownpat-pins2/job.log. (2) `make test`, for main to queue after that.
(3) optional: `AXES="--engine=dfa" SKIP_ORACLE=1 bash tests/axes/run_axes.sh tests/shown/long_text.rxt`.
