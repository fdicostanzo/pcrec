# verify (by the coordinator, own runs; every line through R/kit/run.sh unless named)

- BUDGET-0 HOLDS. `q(640)`: BASE rc 0, 758,818 bytes; SUBJECT rc 1 "pattern too large: 501445 bytes of emitted code". A second random text (seed 2) the same: rc 0 / rc 1. n = 600: BASE DFA 754,417 bytes, SUBJECT VM 794,213. At 64 units per element both give BASE's bytes (n = 500, 560, 600, 640). n = 760, 850: BASE leaves the DFA too (2,000,000 table cells).
- BUDGET-2 HOLDS for `fan 1200 --engine=dfa`, size caps raised: BASE rc 0 (349.5 G), SUBJECT refused at 48 M, 64 units rc 0 (23.4 G), same bytes as BASE. The CJK word list was not re-run.
- KEY-1 HOLDS. k1.pat default: BASE VM 70,376 bytes sha 7315d601af7e; SUBJECT DFA 40,304 bytes sha b78426768688; plant S4828 = BASE.
- COMPLEXITY-1 HOLDS. nest200.200 --engine=dfa: 134.8 G, 44 s, rc 0. With `lctx_find` asking the top only: 43.4 G, 12.5 s, same bytes.
- COMPLEXITY-2 HOLDS. a{0,8250}b 155 -> 188 MB; lookm2.4300 88 -> 120 MB.
- HOUSE-1 HOLDS. cls 3000, size caps raised: SUBJECT DFA 983,233 bytes; memo switched off by the share, VM 3,423,465 bytes.
- CHECKS-1 HOLDS: S4830 reds at lines 21, 40, 46 (blocks 16 and 36, not the newline block 57); S4831's one red is line 135 (a lookahead block).
- CHECKS-4 HOLDS: rep 5500 --engine=dfa peak 399 (BASE) / 463 (SUBJECT) / 944 MB (cap at 1/1).
- CHECKS-5 HOLDS: `charged0 = 0` passes Section 1f 5/0; `fan 300` reverse 13,342 -> 1,659 charged.
- HOUSE-2, HOUSE-3 HOLD (dfa.c:4081-4083 and checkers.md:584 quoted text present).
- Not re-run: CHECKS-2 (product_check on plants), CHECKS-3's share table, CHECKS-6, CHECKS-7, BUDGET-4's timing table, COMPLEXITY-3.

Fix prototypes, whole corpus (6,272 patterns, default and -e utf8, --features all, stdout + stderr + rc): weight 64 and the top-only `lctx_find` each identical to SUBJECT on every one.

VERIFY COMPLETE
