> SUPERSEDED (lane u2e2b2abi3, 2026-12-04, manager ruling): the 113 -> 114 bump described below is WITHDRAWN. Lane u2e2b2abi2 made the
> line conditional on `dfa_seeded_entry_can_be_dead`, so default artifacts are byte-identical to the pre-K176 base and abi stays 113.

# u2e2b2abi: the abi ritual for K176's default dead-start test (abi 113 -> 114)

Lane u2e2b2abi (sonnet), branch lane/u2e2b2abi, cut from lane/u2e2b2fix 682f975ff. Closure r171b ruling 2: accept the
default move as an abi event. No code under `src/` changed beyond the abi number.

Premise test (recorded): the tree's `build/pcrec -p rx --features all --pattern 'a*(?=b)'` emits
`if (rx_reverse_is_dead(reverse_state)) return 0;` in RECOVER (artifact line 155); the same compile at 5fba6db1c has no
such line (the diff between the two artifacts is exactly: the abi digit in the PROVENANCE line and `.abi`, and that line).

## abi readers

Found by grep for the old number 113 (and for 112 in the S693 re-aim text), each moved 113 -> 114 in commit 117c32147:
- `src/gen/emit_dfa.c` `#define PCREC_ARTIFACT_ABI` (the one constant; both emission sites read it).
- `docs/spec/match_api.md`: the `PCREC_RX_ABI_H` guard block (the `#if`, the `#error` text, the `#define`), the `rx_info` table
  row `abi`, and the §6 sentence "It is `114` on every artifact pcrec emits today".
- `tests/codegen/run_codegen_tests.sh` `ABI_EXPECT`.
- `tests/mech/sabotages/S693_abi_not_bumped.sh` `SAB_BEFORE`/`SAB_AFTER` (AFTER 113), plus a RE-AIMED comment.
- `docs/dev/history/abi_changelog.md`: the 113 -> 114 entry added at the top; the K175 entry turned from "is" to "was".
No other reader of the number exists: the identity gate (`tests/codegen/run_recursion_identity.sh` FILEPIN/ABASEPIN) holds
commit pins, not the number (K175's own bump touched neither); `make test-codegen` ran, see Gates. No reader was un-mechanical.

## K176 text

`docs/dev/known_issues.md` K176: "Default reachability: NONE found ... the fix moves no default byte" now reads UNPROVEN
either way (default DFA lookahead artifacts such as `a*(?=b)` and `\w+(?=\W)` are dead-capable by the emitter's analysis and
now carry the test; no default subject is known to take the dead entry: 0 in the exhaustive length-6 ASan run). The FIXED
line's "no abi event, default byte-identical" now names the RECOVER line and the abi 113 -> 114 event.
`docs/dev/lanes/u2e2b2fix_report.md`: "DEFAULT-REACHABLE: NO" and "No abi event" carry CORRECTED notes. The other
"byte-identical" sentences in that report speak of the 26 lever artifacts and the 46 right-context compiles (still true, and
those hosts held no lookahead).

## Cost spot

`perf stat -e instructions:u`, least of 3, niced, each artifact built by `--emit-main` + `gcc -O2`, subject on argv; base
5fba6db1c's build vs this tree. Short subject `aab 12`; long subject 65,500 `x` then `aab 12` (65,506 bytes). Process
startup (about 119,000 instructions) dominates the short subject. 13 byte-encoding witnesses (the `-i` pair as `(?i)`; the
14th row of the lookaround set is the utf8 spelling of the last one).

| pattern | short old -> new | long old -> new |
|---|---|---|
| `x*(?!a)` | 119121 -> 119121 | 1237279 -> 1237275 |
| `a{0,}?(?!a)\b` | 119138 -> 119140 | 123710 -> 123713 |
| `[a-c]{2,}(?!\w)\b` | 119180 -> 119182 | 582437 -> 582439 |
| `\d*(?!\w)` | 119134 -> 119133 | 909870 -> 909870 |
| `\d{0,}?(?<=a)\b` | 118269 -> 118269 | 908905 -> 908904 |
| `a*(?=b)` | 119113 -> 119112 | 909868 -> 909869 |
| `\w+(?=\W)` | 119184 -> 119175 | 1433887 -> 1433879 |
| `\w+(?!\w)` | 119185 -> 119187 | 1433886 -> 1433888 |
| `(?i)a+(?=A)` | 119158 -> 119145 | 582409 -> 582399 |
| `(?i)a+(?!A)` | 119165 -> 119167 | 582418 -> 582420 |
| `(?<![a-z])[a-z]+(?![a-z])` | 119191 -> 119195 | 2219894 -> 2219897 |
| `(?<=a)a*(?=b)` | 119141 -> 119138 | 909885 -> 909882 |
| `\b(?<![aeiou])\w+(?=[aeiou])` | 119172 -> 119171 | 2350874 -> 2416373 |

Twelve rows move by under 0.01 percent (+-13 instructions, either sign: layout and constant noise). One row is real:
`\b(?<![aeiou])\w+(?=[aeiou])` on the long subject is +65,499 instructions (+2.8 percent), one instruction per subject byte:
its RECOVER runs per scanned position, so the added compare is paid per position. The base artifact's compiler's own
build is `$PCREC_TMPDIR/scratch/u2e2b2abi/base`; the cost data is `.../cost/res.tsv`.

## Gates

- `make test-codegen` on this tree (async, niced): 21 of 22 scripts passed. The one red script is
  `tests/codegen/run_codegen_tests.sh`, with exactly two FAIL lines, neither about the abi: `[K37]` (tests/lookaround/
  run_product_emit.sh:130 invokes the compiler with no bound) and `[TT-9]` (tests/lookaround/run_product_emit.sh is in
  neither tests/lib/san_scripts.txt nor tests/lib/san_excluded.txt). That file was added by lane u2e2b2fix; the two lines
  are in the base 682f975ff, not moved by this lane (it touches no line of that script or those manifests). NOT FIXED here
  (brief: abi ritual only); the manager should rule the fix (a `pcrec_run`/allowlist row, a manifest row).
  The abi expectation (`ABI_EXPECT`), the PCREC_RX_ABI_H spec fence and S693's detector pass.
- The registry and rxtsource suites run inside job 331 (`make test`).
- `make` builds clean; S693's pairing is covered by the codegen suite's expectation above (the mech row itself rides the full
  matrix, not run here).

## STATE AT HANDOFF

Branch lane/u2e2b2abi committed. Last rulings entry applied: none (the rulings file was empty at every checkpoint).
OWED (queued, both dry-run validated): `330-u2e2b2abi-sweep` (emit_sweep, baseline = 5fba6db1c built with ONLY the abi
digit at 114, so the abi header line is declared and not a mover; the 13 witnesses of the 14 rows are added with
`--patterns-file`; a post-check `check_movers.sh` fails the job on any mover not one of the declared patterns: that is the
STOP-RULE read, movers file `$PCREC_TMPDIR/scratch/u2e2b2abi/sweep_movers.txt`) and `331-u2e2b2abi-test` (`make test`).
Read both with `scripts/verdict`; the sweep job's log prints `declared-mover check rc=`. Open: the K37/TT-9 reds above.
