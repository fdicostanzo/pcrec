# r219 rd27code — coordinator inline verification (no verifier agent: every CONFIRMED finding was a quote, an exit-status read or a one-call repro)
- CHECK-1 HOLDS: `python3 -I -m py_compile W/tests/lookaround/d27_restart/tools/checkrxt.py` -> "SyntaxError: unterminated triple-quoted string literal (detected at line 32)".
- CHECK-2 HOLDS: `grep -n sys.exit W/tests/lookaround/d27_restart/tools/sweep.py` -> no hit; run()'s BUILDFAIL/DRIVERFAIL branches `continue` without counting (read).
- CHECK-3 / REACH-4 HOLD (two lenses, same count: 39 of 76 blocks byte-identical default vs lever). run_product_emit.sh header rows 2-3 quoted (forced dfa + per-block `RX_ENGINE "dfa"` + table reach); tests/axes/run_axes.sh:1871 `INTERNAL_ARMS+=("--harness=product")`.
- REACH-1 HOLDS (sample): `(?<!ab)c` lever artifact carries the primed reseed `rx_prime_fwd(subject, subject_length, scan_position)` once on M, zero times on W. gcov on M lever: `abcbcac` and `abcabc` each execute it once.
- REACH-2 HOLDS (sample, planted): M lever artifact for `(?<!ab)c` with line 173 replaced by `forward_state = 0;` (stale s0): corpus subject `abcbcac` -> (4,5) in both original and mutant (cannot tell); REACH's witness `abcabc` -> original no-match, mutant (5,6) (tells). Long-file subject ("ab"x100+"ccc") -> (201,202) in both.
- REACH-3 HOLDS (sample, libpcre2 vs start-blind oracle): `(?<![ab])c` "ac"@1 None vs blind (1,2); `(?<=b)a+(?<=ba)c` "bac"@1 (1,3) vs blind None; `(?<!ab)c` "abc"@2 None vs (2,3); `(?<=a)b(?=c)` "abc"@1 (1,2) vs None; `(?<!(?<!a)a)b` "ab"@1 None vs (1,2).
- ORACLE-3: counts consistent with the pins (C3_PASS +293, SKIP_NOPYTHON +12, VERIFIABLE +305), as CHECK independently measured.
VERIFY COMPLETE
