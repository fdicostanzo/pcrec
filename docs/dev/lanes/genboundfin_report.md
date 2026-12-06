# genboundfin report (r176b closure, Manager rulings 2)

## Premise test
Against the UNMODIFIED scanner (5d4e5a43b), a scratch tree with
`gen_cc "x" ... -o "$d/t" "$d/gen.c"` followed by one plant line each:
`if "$d/t" x; then echo; fi` -> MISS (passes the census, quoted premise holds).
Also MISS: elif, while, until, `{ ...; }`, backtick, `time`, `exec`,
`env FOO=1`, `env -i FOO=1`, `FOO=1 "$d/t"`, `FOO=1 BAR=2 "$d/t"`.
Already caught: `!`, `if ! ...`, `if true && ...`, bare line start.

## Fix
- GBC-1: tests/lib/scan_bare_exec.py CMDPOS now = lead (`^ ; & | ! { backtick ( $(`
  or keywords then do else if elif while until time exec) + optional `env [-opts]`
  + `VAR=value` assignments (value may not contain `(` or backtick, else
  `got=$(gen_cell "$d/t")` false-hit 40+ real lines; found and fixed in the first
  attempt). Plants one by one: 16/16 claimed positions caught; real tree 0 hits,
  no new allowlist row. Permanent per-position drill (13 forms, heredoc-held so the
  test file does not self-match) added to run_gen_timeout_tests.sh section 7.
- GBC-2: scanner docstring lists blind spots (non-$ compile target, ./t after cd,
  indirection, eval/xargs, *.py, make-built binaries, nice/command/sudo wrappers).
  tests/lib/CLAUDE.md line updated.
- GBC-3: allowlist header now says section 7.
- GBC-6: tests/code/run_code_tests.sh sources gen_timeout.sh; every literal
  `$TIMEOUT_BIN 10` (lines 536, 555, 558 [the ruled one, added by the lane], 571,
  931; the others pre-existing siblings of the same class) is `"$(gen_run_secs)"`.
  Other literal bounds the lane added beside gen_run_secs: `$TIMEOUT_BIN 60` at
  three sites (sanprobe, example, subst example) plus kit fx x3, lmprobe, tu x2;
  60 equals the sanitizer budget, left as is (not below it).

## Drill
- Old scanner on 18 plants: 12 MISS. New: 16 hit; nice/command still MISS (documented).
- make test-gentimeout: 22 pass, 0 fail (first run red: the new drill's own forms
  self-matched the census; moved to a heredoc).
- make test-code: 0 failed. make test-codegen: 22/22 scripts passed, rc 0.

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty at launch, re-read at report time).
OWED: none
Validation: make test-gentimeout 22/0, test-code 0 failed, test-codegen 22/22.
