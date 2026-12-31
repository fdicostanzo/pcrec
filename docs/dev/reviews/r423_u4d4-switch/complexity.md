# findings, lens complexity, round u4d4-switch

## Findings

### COMPLEXITY-1 A split that is then dropped can cost 80 to 300 times the denied compile, with no work limit of its own
CONFIRMED. Severity: speed (compile time) and memory; effort small; blast radius: patterns with a counted repeat inside a lookaround.
Input `(a)x(?!(?:a?b?){N}c)[a-z]*(;)`, `subject/build/pcrec -p rx --features all [-fno-vm-free-search] -o OUT.c --pattern ..`, `perf stat -e instructions:u`:

| N | default, M instructions / MB | denied | ratio |
|---|---|---|---|
| 320 | 168 / 17 | 31.9 / 17 | 5.3 |
| 640 | 319 / 17 | 31.9 / 17 | 10 |
| 1280 | 1,122 / 21 | 31.9 / 17 | 35 |
| 2560 | 4,110 / 63 | 31.9 / 17 | 129 |
| 5120 | 9,587 / 146 (0.75 s user) | 31.9 / 17 (0.00 s) | 301 |
| 20000 | 9,803 / 164 | 31.9 / 17 | 307 |

`(?<=[^b]{N})(a)[a-z]*(;)`: N 2000/4000/8000 costs 232/753/2,613 M instructions (137 MB) against a constant 32.8 M. Growth is quadratic in N where the denied compile is flat; a
subset budget stops it. In all of them the split is dropped and the artifact shipped is the denied build's, text for text, so the user gets nothing for it. Expected: a wasted attempt that costs about what
the second compile does. The unit accepts "one wasted attempt where a split is refused" but its record (fixcap_design.md 4.2) counts attempts, not their cost. The `--no-captures` form of both costs the same (752.9 M and
2,697.6 M at N = 4000 and 16000 of the second), so the machine's cost is old; it is NEW for the captured pattern, which never built the product before.
Where: src/ir/dfa.c `subset_charge` (the only budgets: 30 M / 48 M elements), src/core/compile.c:4460. Fix: a work limit for a split attempt under `--engine=auto`, as K271's `PCREC_MAX_ONE_PASS_WORK` (dfa.c:3776) is for the one-pass search; crossing it is `decline-split`.

### COMPLEXITY-2 A split with a counted lookbehind ships an artifact up to 12 times the denied build's; "usually smaller" has no stated exception
CONFIRMED. Severity: size; effort small (doc) or medium (a rule); blast radius: fixed-group patterns with a counted lookbehind, up to the cells budget (16,384).
gcc -O2 -c, `size` text+data:

| pattern | source, default / denied | object, default / denied |
|---|---|---|
| `(?<![a-c]{160}x)(a)[a-z]*(b)` | 290,181 / 29,457 (x9.9) | 80,807 / 6,882 (x11.7) |
| `(?<!x{600})(c+)` | 234,786 / 25,519 (x9.2) | 75,583 / 6,101 (x12.4) |
| `(?<=a[a-c]{8})(a)[a-z]*(b)` | 209,768 / 31,413 (x6.7) | 61,106 / 7,294 (x8.4) |

The first two grow linearly in the count and the third doubles per count step, where the denied source is flat. The `--no-captures` twin is as large (81,033 B for the first), so it is the scan of D206; what is new is that the
captured pattern now takes it. limits.md 3.3.4a paragraph 4 says such machines "reach up to 5.5 times" the bytes of what they replace: these replace a hybrid and reach 9.9 times in source. Fix: name the exception and the figure in tuning.md 2.63 paragraph 2 and limits.md 3.3.4a paragraph 4, or give a split a size bar against the denied form.

### COMPLEXITY-3 A lookaround-free pattern whose exact machine is over a limit pays for the refused build twice
CONFIRMED. Severity: speed (compile time); effort small to medium; blast radius: every fixed-group pattern whose exact scan is refused.
`(\p{L}{32})x` `-e utf8`: 97,063 M instructions, 7.34 s user, against 49,131 M, 3.80 s denied; at {8} 6,465 / 3,494 M, at {16} 14,355 / 7,460 M, at {64} 268,545 / 134,909 M. Byte mode has the same ratio at small sizes: `(a)[a-z]{100}(b)` 245 / 144 M,
`(a).*b[a-z]{13}(c)` 388 / 219 M. Same artifact, text for text. The ratio is a constant (at most about 2 without a lookaround), but on a compile of seconds it is seconds. With no lookaround the split's exact scan and the denied
attempt's are built from one language, so the second attempt repeats the first. Two parts, read from the code (which part costs what was not separated):
(a) the shipped artifact of `(\p{L}{32})x` and `(a).*b[a-z]{13}(c)` says "dfa overflow retry": the exact machine crosses a limit, is not memoized (dfamemo.c header: only a clean build is stored), and is built again to cross it again;
(b) where the machines were built and the refusal came later (`(\p{L}{8})x`: "size cap retry"; the counter-loop drop at compile.c:4770, `cnt` family, x2.0 to x2.1), the machine memo could serve the second attempt but does not: its key holds
`Nfa.lower.look` (dfamemo.c:180), PRODUCT for the split and ERASE for the denied attempt, though the file's header says that field is not read by a checker-free build and is a defensive tag, "two attempts with different records over one checker-free NFA miss".
Fix: (b) key `look` as one value for an NFA with no checker; (a) on a DFA overflow of a lookaround-free split, start the second compile at the overflow's own rung. Confirm (b) by that one-line change and the instruction counts above.

## PROBED-AND-HELD

Tools and logs: `complexity/cg.py` (compile growth), `complexity/mg.py` + `drv.c` (match growth), `f1..f7.tsv/.log`, `p1..p4.tsv`, `m1..m6.log`.
- COMPILE, about 400 points (pattern, size) in 85 families, default against `-fno-vm-free-search`: length, counted repeats, groups to 1,000, one alternation to 1,600 branches and 16,000 small ones in a row, classes in utf8, `--ucp`, all lookaround kinds, `--tune` -2/-1/2, both sides of the NFA, DFA, cells, element, code-size and source-size limits.
  No pattern is refused by the default and accepted by the denied build; where both refuse, the message starts the same.
- The second compile's RESULT: in 242 pairs where the default is not a split (dropped, or never one), the text is the denied build's byte for byte but for the include file's name, chains of several rungs included (`size-cap-retry` then collapsed or no prefilter, the unroll ladder ending at K=1, tune fallback to min-size).
- Many groups: the split writes each group once more in the search, about 400 source bytes a group, so its source passes the denied one's between 10 and 50 groups and is x1.37 at 720; the object stays within x1.09. Linear on both sides; past about 700 groups the 500,000-byte code limit drops the split (x2.1 compile), no refusal.
- Memory: a dropped split without lookarounds raises the peak by at most x1.5 (`(a)x*foo(?:..{2,30}..{2,30}){1,64}`, 400 against 271 MB).
- MATCH, search and find-all: 324 split patterns (81 + 25 + 91 + 44 + 72 + 11), scan forms attempt, cover, rev-end, unanchored and landmark-walk (26 patterns), 25 to 50 hostile texts each (false starts, runs, match at the end, none, dense, heads then tails, landmark-dense), at 8,000 and 32,000 bytes; 11 patterns over all five forms at 250,000, 1,000,000 and 4,000,000 bytes.
  32,382 cells. The split is nowhere of a higher order than the denied build. It is quadratic only where the denied build is too: find-all of `(a)(?:[^;]*;)?` and `(a)(?:[^;]*;|q)` with no `;` left (at 32,000 bytes 3,077 against 3,082 M and 1,540 against 4,615 M instructions).
  Longest sampled match: 201 bytes. gcc: `gcc -O1 -w -DART="X.c" -o X drv.c`; count: `perf_event_open`, user instructions, around `rx_search` and the `rx_next` loop.
- Not reached: `--engine=dfa`, entry-restricted artifacts, `--ucp` at match time, dead-group patterns that split, utf8 match growth beyond 4 patterns.

## End

CRITIC COMPLETE
