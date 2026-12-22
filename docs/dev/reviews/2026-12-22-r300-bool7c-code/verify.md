# Verification, round bool7c (r300), by the coordinator (inline)
Instructions from `perf stat -e instructions:u` of one whole compile, through the round's 3-slot kit. M = 10^6. The box was loaded; user seconds are indicative only.

## F1 (COMPLEXITY-1): HOLDS
| pattern | BASE | subject | tail copy | edit memo |
|---|---|---|---|---|
| `(?:(?!aab)x40 a?){50}` | 3,870 M | 6,309 M | 3,786 M | 853 M |
| the same x80 | 13,511 M | 22,830 M | 12,513 M | 1,674 M |
| second text: 80 different lookaheads, `[ab]?`, {50} | 39,330 M | 66,605 M | 37,535 M | 5,510 M |
C md5 equal in every column. Everyday patterns `(?<=\$)\d+(?!\w)(?=.*;)` 41 M and `^(?=.*\d)(?=.*[a-z])(?=.*[A-Z]).{8,20}$` 12 M: equal in all four.

## F2 (COMPLEXITY-2): HOLDS
| pattern | open tree | edit memo |
|---|---|---|
| `(?:a?` `&a*`x1 `){400}` | 514 M | 553 M |
| `(?:a?` `&a*`x200 `){400}` | 21,948 M | 486 M |
| the same {800} | 87,372 M (x3.98) | 1,766 M |
| `&a*`x800, {800} (critic: 26.2 s) | not re-run | 1,972 M, 0.15 s |
| `(?:a` `&a*`x500 `){2000}` (critic: 26.4 s) | not re-run | 2,923 M, 0.21 s |
| `&a*`x3300, {3200}, 9.9 KB (critic: over 100 s) | not re-run | 13,079 M, 1.04 s, then refused by a limit |
| no `&`: `(?:(?!aab)x100 a){800}` (critic: over 100 s on BASE) | not re-run | 131,943 M, 16.1 s |
What the memo costs where payloads do not repeat (BASE / subject / memo): `(?:a(?=a{1,80}b))*` 145 / 91 / 103 M; {1,160} 1,442 / 553 / 604 M, 57.6 / 57.5 / 70.2 MB; {1,320} 18,334 / 3,996 / 4,201 M, 407 / 407 / 457 MB; the two-count lookahead 493 / 208 / 248 M, 31 / 31 / 41 MB.
Both prototypes: product_check 896 PASS, 0 FAIL, 106 NOTE, as the subject; the slice green; the full look family 975 programs, wrong=0; corpus C against BASE, 8,148 argv, 0 movers.

## F3 (CHECKS-1): HOLDS
Both plants run on CHECKS/wit/wit.ans: `got 1:1,4:1,4, want 0:1,4:1,4`; their slices have no FAIL line; the subject has wrong=0 on that file. `p2.py '(?=[ab]{1,3}c)(?:[ab](?!ba))+c' abac` prints 1,4: libpcre2 agrees with the expectation.

## F4 (CHECKS-2): HOLDS
Plant CHECKS-in-dead-keep: 13 PASS lines of 13 in the slice.

## F5 (CHECKS-3, -4): HOLDS for -3, -4 PARTLY
With the library unloadable the runner prints the SKIP line and exits 0. The boolops arm has no `^SKIP:` test; eight other arms have. Not run on a Mac; run_span_check.sh does not source resolve_pcre2.sh (grep).

## F6 (CHECKS-5, -6, -9): HOLDS by reading and by the plants' slice logs
The three SAB_REACH_POP texts read as quoted. The S5006 slice prints `ctx 1 FAILED rc 1 (machines)` and no count.

## F7 (CHECKS-7, IDENTITY-1): HOLDS
A grep over src tests cli lib docs of the subject gives one line, the definition.

## F8 (CHECKS-8): HOLDS
Plant CHECKS-obl-dup (the equality line removed): also green in product_check (896 PASS, 0 FAIL), which the critic had not run.

## F9 (IDENTITY-2, -3, -4): HOLDS
internal.h's N_CHK comment, checker_build's header and the payload member table quoted from the subject.

## F11 (AHEAD-3): HOLDS
`.*&` 178,137 bytes, text 49,487, ITER_RETRY "retry"; `.+&` 134,853, 37,103, "none".

## F12 (COMPLEXITY-4): HOLDS
k=320: 615,624 KB peak, 17,717 M, rc 0, 18,058 bytes of C.

## F13 (AHEAD-4): HOLDS
`interned=525` byte, `interned=8909` utf8; with the lower-case filter in utf8: refused, over 32,000 states.

VERIFY COMPLETE
