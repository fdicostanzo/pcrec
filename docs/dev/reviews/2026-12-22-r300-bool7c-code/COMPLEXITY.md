# COMPLEXITY, critic round bool7c (r300)

## Findings

Measured with `perf stat -e instructions:u` around one whole compile (`--features all,bool-ops --no-captures`), M = 10^6 instructions. Patterns come from COMPLEXITY/fam.py; logs are COMPLEXITY/b1..b8.log. "open" is R/trees/open.

### COMPLEXITY-1 CONFIRMED: `pay_add` got slower, so lookaround programs compile up to 1.7 times slower than on BASE, today, with the package off
- Severity: speed. Effort: small. Blast radius: every DFA-hosted lookahead whose thread holds obligations of later checkers. Site: src/ir/dfa.c:1589 (`pay_add`).
- Cause: BASE copied all pending pairs with one memcpy and inserted one. The new code copies only the pairs below `c` that way and re-inserts every later pair by its own `obl_insert` call (a compare and a memmove of 0 bytes each). A repeated body puts the later checkers' pairs there on every crossing.
- Input: `(?:` + `(?!aab)` k times + `a?){50}`, no `&`. The size of the C is equal at every row (md5 compared at k=80: equal).

| k | bytes | BASE | subject | ratio | user s, BASE / subject |
|---|---|---|---|---|---|
| 20 | 150 | 1,224 M | 1,893 M | 1.55 | 0.11 / 0.16 |
| 40 | 290 | 3,870 M | 6,309 M | 1.63 | 0.38 / 0.57 |
| 80 | 570 | 13,511 M | 22,830 M | 1.69 | 1.36 / 2.07 |
| 160 | 1,130 | 50,139 M | 86,562 M | 1.73 | 5.18 / 8.24 |

- Also `(?:` + `(?!aab)` x160 + `a){100}`: 26,233 M to 34,492 M (1.31); k=10 `a?` r=200: 8,050 M to 12,099 M (1.50).
- Fix, tried in plant COMPLEXITY-tailcopy: `obl_insert` only the pairs whose checker is below `c + k` (the only possible duplicates), then one memcpy of the rest. k=40/80/160 then cost 3,786 / 12,513 / 44,819 M, below BASE; the `a){100}` row 21,352 M; same md5 at k=80. The k=10 r=200 row stays 15% above BASE (9,251 M). I ran no answer suite on the plant.

### COMPLEXITY-2 CONFIRMED: the subset budget does not see the filter count, so compile time runs k times past what it meters
- Severity: speed / design. Effort: medium. Blast radius: `&` programs under a repeat, once U7d opens them. Sites: src/ir/dfa.c:1575 `pay_add`, :1601 `pay_test`, :1536 `pay_resolve` (edits, uncharged); :4238 (the step charge, `nlist` entries and not their members); :1288 `subset_charge`.
- Cause: an edit walks (members pending + k) cells, and `idtab_intern` hashes the result, at every START, every TEST and every thread's step. A charge falls only when the tuple is NEW. Copies of a counted body share their checker entries, so all r copies produce the same few payloads: charged once, rebuilt every time.
- Input: `(?:a?` + `&a*` k times + `){r}`. One closure crosses r STARTs and r TESTs, there are r + 1 states: work k * r^2.

| fixed | sizes | M instructions | ratio per doubling |
|---|---|---|---|
| k=200 | r = 50, 100, 200, 400 | 387; 1,428; 5,550; 21,948 | 3.7, 3.9, 4.0 |
| r=200 | k = 100, 200, 400, 800 | 2,832; 5,550; 10,986; 21,860 | 2.0, 2.0, 2.0 |

- The budget's view (`PCREC_DFA_BUILD_TRACE=1`, r=400, each of four machines): charged 359,722 at k=1 and 360,120 at k=200. Instructions: 514 M and 21,948 M.
- Worst accepted: k=800 r=800, 2,411 bytes: 344,846 M, **26.2 s**, rc=0, 25,778 bytes of C, 28 MB. Same r with k=1: 0.14 s. Plain `(?:a?){800}`: 0.02 s.
- A left operand that cannot be empty is no safer: `(?:a` + `&a*` x500 + `){2000}`, 1,511 bytes: 26.4 s, rc=0. At r=4000 the 30,000,000-element budget does stop it, after **92 s**; with k=1 the same stop comes after 0.93 s.
- k=3300 r=3200 (9,912 bytes) had not finished or been refused when my 100 s bound ended it. By k * r^2 it needs about 65 times the 26 s run, near 30 minutes (extrapolated, not run).
- Few filters are mild: k=4 r=4000 is stopped after 1.6 s.
- Not new in kind. BASE already has it for lookarounds (`(?:` + `(?!aab)` x100 + `a){800}`, 710 bytes, exceeds 100 s on BASE and subject alike), and the plain 51-byte `(?:\p{L}?\p{Lu}?\p{N}?\p{P}?\p{Greek}?\p{Han}?){40}` with `-e utf8` takes 76 s on BASE. `&` adds a new user-sized factor.
- Fix shapes. (a) Memoize the edit: payloads are interned, so START/TEST is a function of (payload, node, end view) and a step of (payload, byte class); one `IdTab` of those keys makes a repeat O(1) and removes the factor k. (b) Charge the cells an edit walks, as r162 COMPLEXITY-1 did for stepping; that bounds the time but also refuses sooner, and it would move lookaround declines. I would do (a); neither was tried.

### COMPLEXITY-3 CONFIRMED: two sentences of span_row.md state a bound that is not the machine's
- Severity: doc. Effort: small. Sites: span_row.md "Cost of the payload edits" and the "payload cells" row of "Bounds".
- "One node with k filters is linear in k" is true of one copy. It omits the repeat: the bound is k * r^2 (COMPLEXITY-2), and no measurement there varies r.
- "payload cells ... what stops it: subset elements" is true of the cells stored, not of the work.
- For loops nested d deep with k filters each, the cost is also linear in k at the largest d: 1,674 M at d=240 k=1, 11,136 M at k=8 (1.24 s, 6,961 bytes).

### COMPLEXITY-4 CONFIRMED: checker builds can hold over 1 GB for a program whose own machine is trivial
- Severity: size. Effort: medium. Blast radius: many-filter programs. Site: src/opt/dfamemo.c:320 `checker_build` (its scratch build uses the attempt's arena, which is kept until the attempt ends).
- Input: `a(?:b` + `&~.*a.{12}` k times + `)`. Peak RSS at k = 40, 80, 160, 320: 82, 158, 310, 616 MB (linear, 1.9 MB a filter), all rc=0; k=320 is 3,206 bytes and gives 18 KB of C.
- The budget stops it at k=640 on the automatic route, at 876 MB. With `--engine=dfa` k=640 is accepted: **1,228 MB**, 4.3 s, 24 KB of C.
- BASE's plain `(?:a?){6400}` reaches the same two budgets at 235 MB and 405 MB, so an element costs about three times the memory here.
- Lead, not tried: build each checker in an arena scope closed after its tables are copied; only `tr`, `acc` and `clsmap` are read later.

## PROBED-AND-HELD

About 250 whole compiles through the trees, plus 300 repeats of one refusal. Longest pattern 9,912 bytes (unfinished), 7,009 bytes finished. No span_check program was run.

- **One node, k filters, no repeat**: linear. `(?:a+` + `&a*` xk + `)b`, k = 60..960: 87, 92, 102, 123, 163 M.
- **Nesting**: cubic in d holds. d = 30, 60, 120, 240: 17, 50, 252, 1,674 M (last ratio 6.6). With k=8: 59, 246, 1,523, 11,136 M (7.3). d=240 k=1 takes 0.24 s for the whole compile, so 250 levels is a real stop. I did not re-time the "0.8 s" of five builds.
- **Nested loops under a counted repeat**, d=60, r = 2, 4, 8, 16: 62, 85, 131, 225 M: linear in r there. d=200 k=10 r=4 (7,009 bytes): 1.6 s.
- **Filter automaton size m**: `a(?:b&~.*a.{m})`, m = 10, 12, 13: 25, 68, 131 M: 2^m, metered by states and elements. m=14 is refused (its text is U7d's).
- **Checker builds, time**: linear in k (2,226, 4,439, 8,865, 17,717 M for k = 40..320). 60 more byte classes: also linear (2,840 to 22,694 M for k = 5..40).
- **`&~` filters that die** cost less than `&`: 3,677 M against 21,948 M at k=200 r=400.
- **`obl_insert` from the end**: faster on many pending states of one checker. `(?:a(?=a{1,m}b))*` at m = 40, 80, 160: BASE 27, 145, 1,440 M; subject 24, 91, 552 M. `(?:a(?=(?:a{2}){0,40}b|(?:a{3}){0,40}c))*`: 492 to 208 M. One family that permutes the pending states is 4 to 10% slower (`(?:(?=[ab]{0,6}a[ab]{6}c)[ab])*c`: 47 to 49 M; at 9, refused on both: 69 to 76 M). Reversed checker order (32 lookaheads): 386 against 383 M.

By reading only, not measured apart:
- `nfa_span_end` / `chk_entry` / `chk_find` do k lookups per copy and end, r * k in all. The table is under half full and consecutive operands take distinct home slots, so a lookup is short. Uncharged, but one factor r below COMPLEXITY-2.
- The entry scan is one pass over the NFA. `pay_spans` is linear in the pending members at an accept, and normally sees none.
- Minimization is the shared partition refinement, unchanged; these machines give it nothing new.
- Lookaround obligations pending BESIDE a span: not measured.

One oddity, not reproduced: a single BASE run of a refused lookahead pattern was logged with rc=0 beside its refusal text. 300 repeats all returned non-zero, so I take it for my harness.

## End
CRITIC COMPLETE
