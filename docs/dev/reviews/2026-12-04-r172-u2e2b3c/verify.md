# verify.md: r172 u2e2b3c (coordinator, inline: every CONFIRMED item is a one-call oracle repro, a quote/grep claim or a coordinator plant)

## ANSWERS-1 — HOLDS
`SAN=1 kit/drv.sh {basepe,subjectpe} OUT '(?<!ab)c+' FILE(cc) 0 search --features all --engine=dfa`: base `match 0 2`, subject `match 1 2`, `kit/oracle2 - '(?<!ab)c+' FILE 0` `match 0 2`. `'(?<!b\n)c*$'` on `c` from 0: base `0 1`, subject `1 1`, libpcre2 `0 1`. ASan+UBSan clean. The design assigns both patterns to (d) (gate item 3a "after (d)"); the BASE-right/SUBJECT-wrong move itself is recorded nowhere (grep of checkers.md, K176, product_value.rxt header).

## ANSWERS-2 — HOLDS
`'(?<=b{3})b+'` on `bbbbbbb` from 3: base `3 7`, subject `6 7`, libpcre2 `3 7`. `'(?<=[a-z]{2})[a-z]+'` on `aaaaa` from 2: base `2 5`, subject `4 5`, libpcre2 `2 5`. Neither pattern is in any gate list; (b)'s floor sentence covers the class.

## CENSUS-1 — HOLDS
`kit/cc.sh subjectpe OUT 'x(?=y{300})' --features all --engine=dfa`: line 335 `if (scan_run_length == 300UL) {`, line 338 `forward_accept_value = 301u;`, inside `rx_match`. run_product_emit.sh's MATCHES table: 15 rows, all `tests/lookaround/product_prime.rxt` (0 product_value rows).

## CENSUS-2 — HOLDS
The design's census grep over `git show 7b3383abe:src/gen/emit_dfa.c` does not print line 14177 (`"%sif (%s != (size_t)-1) %s -= %s - 1;\n"`, the ONE decode) nor the MIN text lines 7058-7059 / 7072-7073 (they print through `f->dir->recv`). "Seven of ten read a view": the ten `att_record` calls' view arguments counted by reading (endview, eolvar x unl, endvar, eolvar x unl, eolvar merged, eolvar PLAIN, eolvar unl split = 7; `i` x 3).

## DEADSTART-1 — HOLDS
checkers.md at 7b3383abe "(a) PRIME" carries "(c)'s commit moves them to DEADCOST (gate item 7's unreachability check is that move)"; `git diff --stat 40dc6f977 7b3383abe -- docs/design/checkers.md` is empty.

## DEADSTART-2 — HOLDS (characterisation)
run_product_emit.sh DEADSTART has 9 rows, one subject each (read).

## CHECKS-1 — HOLDS, with the net qualified
Coordinator plant V2 (`att_record`: `if (!avk->dist || cell == 1)` -> `if (1)`), built from the SUBJECT archive (planted x1, compiler rc 0): `kit/prodemit.sh plant:V2` -> checks passed 10, failed 3 (`product_value.rxt: passed 57 failed 2 ... under the levers`; `'^a(?=bc)' carries no accept_value - 1...`). So the SUITE catches a dropped distance in `att_record`; what is missing is the ROW (no sabotage pins it; gate item 7 lists it). Coordinator plant V3 (atom-blind: `avk->cell(d, view_state, UPC_PLAIN)`): `prodemit` 12 passed 0 failed; answer-identical to SUBJECT on 11 ENG_ATTEMPT hosts with view/EOL shapes (`^a(?=b)$`, `^(?:x(?=y\n)|xy$)`, `^(?:ab(?=c\n)|abc$)`, ...) x 2,801 subjects (alphabet `abcdxy\n`, length <= 4) x {search, match}: 0 wrong both; emitted C identical on the last. The atom key is UNWITNESSED.

## CHECKS-2 — HOLDS
`HARN=1 SAN=1 kit/drv.sh plant:S4063|plant:S4080 ... 'x*(?!ab)' xab 0 search` + levers: `match 0 0` both, artifacts carry 0 dead-entry lines; oracle `match 0 0`. S4063 header line 7 / S4080 line 6 still say the cells SEGV / step from the dead sentinel.

## CHECKS-3 — HOLDS
tests/harness/run.sh:56 default GENCFLAGS carries -Werror; Makefile:2052/2107/2170 set GENCFLAGS without it. REACH printed on both trees at setup (coordinator's SAB_REACH run).

## IDENTITY-1 — not re-measured (the critic's perf figures are within GE1; the disposition does not hinge on the exact share). Call count and bound read at emit_dfa.c 4143-4190: holds by reading.

## IDENTITY-2 — HOLDS
`plants/V1/tree/build-asan/pcrec -p rx --features all --pattern '(\s+)$'` and `'([^/]+)$'`: rc 0, artifact carries `__builtin_ctz(revend_dist)` (a tagged reverse walk), no internal error. `acc_kind_checked` is called at 13909 (forward forms only) and 16142 (emit_attempt); 8 other `acc_kind_of(` readers.

## IDENTITY-3, IDENTITY-4 — reading findings; line cites checked (6929-6939 `prime_machine_walked`; 4136-4140 the table; the `->dist`/`->accv` sites). HOLD as characterisations.

VERIFY COMPLETE
