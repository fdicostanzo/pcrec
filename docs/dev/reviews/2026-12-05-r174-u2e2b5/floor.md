# floor: critic round r174, u2e2b5

## Findings

No finding. The floor-0 premise (checkers.md (d) AS BUILT, "The floor decision") HELD on every reverse RESOLVE form probed
beyond the lane's population: no twin walks deeper than B+1 below `search_from`, no answer moved off libpcre2, no ASan/UBSan
report, and the deletion is a measured instruction SAVING (0.937-0.997 of BASE), flat in subject size (detail below).

## PROBED-AND-HELD

- **(a1) DEPTH, exact (own instrument).** `floor/bin/instr.pl` wraps every emitted `subject[...]` read whose index names
  `rewind_position` with a lowest-index tracker; `floor/bin/ddrv.c` runs `rx_search` from EVERY start of every subject and
  reports max(search_from - lowest index read) with its worst cell. SUBJECT harness + both levers, `--features all`.
  B = the form's widest lookbehind BYTE reach below the match start (computed by hand; e.g. `c+(?<=abc)` B=2, `[ab]+(?<=ab)$`
  B=1, UTF `(?<![^a]{2})c+` B=8). Result: on EVERY twin-bearing form maxdepth <= B+1 (= B+1 exactly where a byte past the
  checker is needed to see it die; < B where a positive lookbehind resolves early, e.g. `(?<=[ab]{1,5})c+` B=5 max 2):
  - `--engine=dfa` (28 twin forms; max/B): `(?<=a|bcd)c+` 4/B3, `(?<!a|bcd)c+` 4/3, `(?<=a)(?<!bc)c+` 2/2, `(?<=a{3})a+` 4/3,
    `(?<![ab]{4})b+` 5/4, `(?<![a-z]{2})\b\w+` 2/2, `(?<!ab)c*$` 3/2, `(?<=ab)c*\z` 3/2, `(?<!ab)c*\Z` 3/2,
    `(?<!ab)c+\d{4}` 3/2, `(?<=ab)c+\d{4}` 3/2, `(?i)(?<=ab)c+` 3/2, `(?i)(?<!ab)c+` 3/2, `(?:c(?<!ab))+` 0/2,
    `c+(?<=abc)` 3/2, `(?<=a)c+|(?<=bb)d+` 3/2, `(?<=[ab]{1,5})c+` 2/5, `(?<=a|ab|abc)c+` 4/3, `(?<=ab|a)(?<!xa)c+` 3/2,
    `(?<=[ac]{2})[ac]+` 3/2, `(?<!c{5})c*` 6/5, `(?<!x{300})c+` 5/300 (short) and 300/300 on the long file,
    `(?<=x{300})c+` 301/300 (long file: x^299..x^600 + c/cc/a-prefixed, lengths to 602), `(?<![\s\S]{2})c+` 1/2,
    `(?<!ab)[abc]+` 3/2, `(?<=ab)[ab]*b` 3/2, `(?<!a)(?<!bb)(?<!ccc)[abc]+` 4/3, `[ab]+(?<=ab)$` 2/1, `[ab]+(?<!ab)$` 2/1.
  - `-e utf8` (valid-subject file, 1,365 subjects over {a, c, U+00E9, U+1D11E}, 0..20 bytes): `(?<=é)c+` 3/2, `(?<!éé)c+`
    4/4, `(?<![^a]{2})c+` 6/8, `(?<=a|𝄞)c+` 5/4, `(?<!.c)c+` 4/5.
  - `-fno-premul-table` (indexed layout) and AUTO engine, 7 forms each (`(?<=a|bcd)c+`, `(?<!ab)c+`, `(?<![a-z]{2})\b\w+`,
    `(?<=a{3})a+`, `(?<![ab]{4})b+`, `[ab]+(?<=ab)$`, `[ab]+(?<!ab)$`): histograms identical to `--engine=dfa`.
  - No twin state loops: no "resolved but not STOP" state survives a second byte on any alphabet probed.
  - Not reachable by the floor: lookbehinds containing `\b`, `\B`, `^`, `(?m)^`, `\A`, a lookahead, or a nested lookbehind
    (`(?<=\ba)c+`, `(?<=a\b)c+`, `(?<!\Ba)c+`, `(?<=^a)c+`, `(?m)(?<=^a)c+`, `(?<=\Aa)c+`, `(?<=a(?=c))c+`,
    `(?<=(?<=x)a)c+`, `(?<!(?<=x)a)c+`, `(?<!a(?!b)b)c+`) REFUSE `--engine=dfa` ("requires the VM engine"): no twin, no
    floor. Hosts `(?<=a)\bc+`, `(?<!a)\B\w+`, `(?:(?<=a)c)+`, `(?<=c)c*` compile with NO twin table (no RESOLVE walk).
  - ~5.23M depth cells.
- **(a2) BOUNDS under ASan, `kit/pp.sh` at B** (bytes below search_from - B - 1 poisoned), `--engine=dfa`: CLEAN on 23 forms
  (all plain-ASCII-alphabet twin forms above incl. `(?<!c{5})c*` B=5, `(?<![\s\S]{2})c+`, the chain, `-i`, the
  multi-lookbehind and alternation forms; EOL/END forms covered by (a1)/(a3) instead, pp.sh takes no `\n`), maxlen 7.
  Controls red at B-1: `(?<![ab]{4})b+` B=3, `(?<=a{3})a+` B=2 (use-after-poison), so the driver sees the bound.
- **(a3) ANSWERS + exact-size heap, `kit/mx.sh` (ASan+UBSan) SUBJECT vs `kit/mdrv.sh` BASE**, both levers `--engine=dfa`,
  LIMIT unbounded, s/m/a modes: 26 twin forms, diff=0 and 0 sanitizer reports on every one (subject lengths 0..11); BASE
  wrong on 13 of them (e.g. `(?<!a|bcd)c+` 15,699, `(?i)(?<!ab)c+` 30,034, `(?<!c{5})c*` 12,026) all fixed; `comm -13` BASE vs
  SUBJECT DIFF lines: 0 new-wrong on all 26. Plus mx.sh 0-diff 0-report on the 7 indexed-layout + 7 AUTO reruns, the two
  x{300} forms on the long file (9,076 cells each, lengths to 602), and the 5 UTF-8 forms (the only mismatches are libpcre2
  `error-36`, a start inside a multibyte char: 12,744 per form, driver artefact). ~9.4M answer cells.
- **(b) COST, `taskset -c 7 perf stat -e instructions:u -r 5`, `-O2` driver (`floor/bin/pf.c`, random subject over
  `abc1 x`, fixed seed), `rx_search` from EVERY start** (BASE find-all is not comparable: BASE's edge bug ends its find-all
  at 0 matches), SUBJECT/BASE at n=10^5 and 4x10^5: `(?<!ab)c+` 0.9740/0.9739; `(?<=ab)c+` 0.9366/0.9366;
  `(?<![a-z]{2})\b\w+` 0.9687/0.9688; `(?<![ab]{4})b+` 0.9749/0.9749; `(?<!x{300})c+` 0.9971/0.9971; x-heavy subject
  (39 x : 1 c) `(?<!x{300})c+` n=10^5 0.9783. Ratios flat in n and below 1. SUBJECT find-all instructions/byte at 1, 2, 4 x10^5:
  `(?<!ab)c+` 47.96/47.38/47.05, `(?<!x{300})c+` 338.05/338.03/337.37: linear, no quadratic shape. 28 perf calls.
- Budget: ~217 compiles. Subject lengths: min 0, max 602 (enumerated/file) and 4x10^5 (perf).

## End

CRITIC COMPLETE
