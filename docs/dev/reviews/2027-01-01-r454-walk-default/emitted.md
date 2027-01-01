# findings: emitted

## Findings

### emitted-1 CONFIRMED; build; small (one sentence in the spec, or accept)
The default text is 295 bytes longer per walk (measured with "landmark_position" and prefix `rx`; the block counts in code bytes and total bytes alike), so an artifact within 295 bytes of a size cap changes route, and under `--size-cap=refuse` a pattern that compiled at BASE is refused.
- Input: `emitted/cap.pat` (3,526 bytes: `(?x)(?:` 319 five-letter words `)+[@#]x` + 1,600 spaces).
- Command: `build/pcrec --features all -p rx --warn-emit-bytes=1 [--size-cap=refuse] -o - --pattern "$(cat cap.pat)"` (script `emitted/cap3.py`).
- BASE: 999,819 total bytes, RX_DFA_SCAN "landmark-walk", ENGINE_SEL "selected"; with refuse, the same, rc 0.
- SUBJECT: default: walk dropped, 641,830 bytes, RX_DFA_SCAN "unanchored", ENGINE_SEL "size-cap-retry" (the `drop-landmark-walk` rung, memfn/src/pffind.c pf_walk_use feeding src/core/compile.c:2003). With refuse: rc 1, "pattern too large: 1000114 bytes of emitted C source (limit 1000000 ...)".
- SUBJECT with `--memfn=no-walk-rotated`: as BASE. Forced: 999,934, walk kept.
- Weight: the answers stay right; the band is 295 bytes wide in 1,000,000 and sits inside D252's rule "a size ... or a refusal reads the whole text, all arms". It is that rule's consequence, not a breach of it. The gap: docs/spec/tuning.md 2.66p3 says the size reads both arms but not that this can drop the walk or refuse, and 2.66p3's "answer-identical" says nothing of it. `--warn-emit-bytes` can start to fire the same way. Suggest one clause there, no code change.

### emitted-2 CONFIRMED; doc; trivial
docs/spec/registry.md:162 (6p8a) still says "each a `deny` row but `span-loop`, the one `pair` row". SUBJECT adds `walk-rotated` as a second MF_OPT_PAIR row (memfn/src/options.def:209 and :259; the new table row at registry.md:191 calls itself a `pair` row). The sentence and the table contradict each other. Fix: "but `span-loop` and `walk-rotated`, the two `pair` rows".

## PROBED-AND-HELD

About 1,300 pcrec compiles, no plants.
- Site reach: in src/, `.stream = true` is set at one place, lm_find_of (src/gen/emit_dfa.c), used by emit_landmark_walk's define and use only. The block lands in the body of `<p>__search`, never in a #define or after a backslash line (19 flag sets x 4 patterns, 17 valid flag sets: --emit-main, --trace, both engines, all --tune positions, part-layout and part-residual, -fmemfn-simd=x86-64-v3, --ucp -i, --fno-step-budget; 2 flag spellings I used do not exist, so their 8 cells are void). Where a block appears, it is the only difference from BASE; the header is identical; the deny is byte-identical to BASE; -Wall -Wextra -Werror clean under gcc and clang. --engine=vm gets no block.
- -fcomments: same one-block difference. A three-target .rxt file (one with --no-captures in its config): one block per target, no other move. One `&` pattern under bool-ops did not take the walk, so that combination is NOT reached.
- Answers: 154 patterns whose walk is the table loop (prefix x landmark x tail products; none, -i, -e utf8, --no-captures, --ucp). BASE, default, forced and denied are compiled together in one translation unit (four prefixes, so several matchers in one file is covered). Every search start from 0 to n, and a next() pass over all matches; spans and the whole capture array compared. About 115,000 calls a build; subject ends at a PROT_NONE page; lengths 0 and 1 (all 256 bytes), landmark first and last, runs of rejected landmarks. gcc -O2 and clang -O2: 308 builds, 0 differences from BASE. libpcre2 on group 0: 0 differences after I fixed my own oracle options (6 utf8 `\b` patterns first differed because my driver set UCP for utf8; pcrec does not); the 12 utf8 patterns were re-run under gcc only.
- ASan+UBSan: 51 patterns x gcc and clang, clean. gcc -O0, -O3 -march=native, -Os, -O2 -flto: 31 patterns each, clean.
- Warnings: 10 artifacts x c99/c11/gnu11/c23/gnu23 x (-O0 -O2 -O3 -Os, -flto, -save-temps) x gcc and clang with the brief's warning list, plus at -O2 gcc with -fanalyzer and ten more, and clang -Weverything: 700 cells. DEFAULT: no new warning (the 2 reported are file names in a -Wpadded line). FORCED, clang -Weverything only: two more -Wunsafe-buffer-usage, a class BASE already raises 30 times and more.
- Other compilers, emulated on 2 patterns: gcc -D__clang__ (plain arm), clang -U__clang__ (rotated arm), clang -fgnuc-version=0 (no __GNUC__): compile, answers right. gcc -D__GNUC__=2 fails inside glibc's headers, so it says nothing. gcc -U__GNUC__ compiles the artifact. By reading: a compiler that defines __GNUC__ but is neither needs only __builtin_expect, which BASE's text already uses without a guard (rx__next, rx_next_n), so nothing new is required. Real icc or tcc: NOT run.
- C++ (g++ and clang++ -x c++ -fpermissive), gcc -E -P, CRLF line ends: compile as BASE does. -fdirectives-only and -traditional-cpp fail on BASE and SUBJECT alike.

## End
CRITIC COMPLETE
