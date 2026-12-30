# verify.md: the coordinator's own runs, r423

SUBJECT e7b8caac0, BASE ce0251161. `X` = subject's `build/pcrec -p rx --features all`.

| finding | run | verdict |
|---|---|---|
| CONTRACT-1 | `X -o - --pattern 'a(b\|c)+d'`: `RX_DFA_SCAN "landmark-walk"`; tuning.md 3.1 (line 1370) shows `"unanchored"` | HOLDS |
| CONTRACT-2 | `((?=abc)z)`: default `RX_ENGINE "dfa"`, `"empty"`, no `RX_VM_SEARCH`; denied `"vm"`, `"vm"` | HOLDS |
| CONTRACT-3 | `([a-z]*)`: `RX_VM_SEARCH "vm"`, `declined-nullable-default`; with `-fprefilter` `"dfa"` | HOLDS |
| CONTRACT-4 | `(foo)(?:a\|ab)*c`, `gcc -fstack-usage`. -O2: default has no `rx_search_deep` or `rx__search`, `rx_search` 8; denied 98,432 / 3,184. -O0: the default HAS both (98,512 / 3,232) | PARTLY: the two tiers are in the split's text (EMITTED-1) and gcc's optimiser removes them. The spec sentences are misleading for optimised builds, not false of the text. tuning.md 2.19 para 5 ("never as the answer") is false outright |
| CONTRACT-5 | `--emit-ir '(foo)(?=bar)'`: default `match`, `yes`, `prefilter-window`; denied `wider`, `no`, `subject-end` | HOLDS |
| CONTRACT-6 | `(a+?c)`: `"unanchored"`, `--no-captures` `"landmark-walk"` | HOLDS |
| CONTRACT-7 | `--trace --emit-main 'a(b\|c)+d'` on `xabcd`: `match 1 5` alone; denied prints `[rx]` lines; `--help` text unchanged | HOLDS |
| COMPLEXITY-1 | `perf stat -e instructions:u`, `(a)x(?!(?:a?b?){N}c)[a-z]*(;)`: N 640 / 1280 / 2560 / 5120 = 319 / 1,122 / 4,110 / 9,587 M (peak 149.5 MB, 0.94 s) against 32.0 M flat. All dropped. `(?<=[^b]{N})(a)[a-z]*(;)` 1000 / 2000 / 4000 = 130 / 232 / 753 M against 32.9 M | HOLDS |
| COMPLEXITY-2 | gcc -O2, text+data: 80,807 / 6,882; 75,583 / 6,101; 61,106 / 7,294. The `--no-captures` forms: 81,033; 77,761; 64,676 | HOLDS |
| COMPLEXITY-3 | `(\p{L}{8})x` utf8 6,465 / denied 3,494 M (BASE default 3,494); `{32}` 97,065 / 49,131 M | HOLDS |
| COMPLEXITY-3(b), the candidate fix | `fix_memo_key.diff` built on a private tree: `{8}` 6,465 -> 4,909 M, `{32}` 97,065 -> 59,003 M; `(foo)bar` and `(a).*b[a-z]{13}(c)` unchanged. 7,996 corpus rows (default options): 0 differ. The fix is MOVED evidence only for the two patterns named; the corpus says it moves no text | the fix WORKS for part (b), not for part (a) |
| CHECKS-1 | evaluator on X3, utf8 plain rung: MISMATCH twice, subject OK; the suite's verdict is in STATUS below | see STATUS |
| CHECKS-2 | plant built, `run_compound_unit.sh` rc=0, 0 FAIL | HOLDS (unseen) |
| CHECKS-3 | plant built (no prefilter for three-group patterns), `run_split.sh` rc=0, 0 FAIL | HOLDS (unseen) |
| CHECKS-4 | 21 rows' SAB_REACH on the subject and on S5952: 16 print on both, 5 are UNREACHED on S5952. The matrix runs REACH on the clean tree, so `"dfa"` is safe to ask, S5952 included | HOLDS |
| CHECKS-5 | S5955 plant, export-search artifact, gcc -O0 -Wall -Wextra: `(a)b` 0 warnings, `(foo)[a-z]*(bar)` 1 | HOLDS |
| TRADE-1 | the fix tried (`denied_answers.py`): 566 split patterns under the deny against libpcre2, 0 wrong, 0 unbuilt, 37 s at 3 jobs | HOLDS, and the fix is green |
| TRADE-2 | `(ab){2,6}c`, `(a+)b`, `a(b\|c)+d`: `RX_VM_SEARCH "dfa"` with ceiling `prefilter-window`; run_mrldiff.sh line 346 compiles the default | HOLDS on the 3 I ran of 13 |
| TRADE-4 | `(a*)b`: `RX_VM_SEARCH "dfa"`; `cliff_run cliffhy` passes no option | HOLDS |
| TRADE-3, TRADE-5, EMITTED-1, EMITTED-2 | read, not re-run (EMITTED-1's text seen in the -O0 stack table above) | not verified further |

Coordinator jobs: `dual_identity.txt` (7,996 rows x 7 option sets: SUBJECT default = BASE under its lever, SUBJECT denied = BASE default, 0 exceptions, 0 newly refused).
Population: `split_check.py --only text`: 566 split rows (opts, pattern), 513 distinct patterns, 10 empty.

VERIFY COMPLETE

After the critics: suite verdicts (STATUS.md). X1 and X2: `compound` rc=1, 125 FAIL each (caught). S5956: `partlayout` 1 FAIL (caught). X3: `partlayout` rc=0, 0 FAIL: CHECKS-1 HOLDS (unseen).
Trial merge with main 8597fa792 (docs/dev left out), built: `run_tiered_entry.sh` 17 of 17, `run_specimen_identity.sh` (SKIP_THROUGHPUT=1) 12 of 12.
