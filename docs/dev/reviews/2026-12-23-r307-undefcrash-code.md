# Review r307 undefcrash-code (code, one critic): the fix of K221

Subject: lane/undefcrash 95c1c07d4 against 22cedefba, one commit: the macro names `code_undef_live` undefines are copied before the text they are read from grows. One lens, sized to a one-line fix: general form (opus): is this the right general fix, and does the defect exist elsewhere? Blind to what main and lane defchainfix had found.

Result: the fix is right, no second site, no emitted byte moved; the test beside it was weaker than its comment said.

## Findings

### GENFORM-1 — CONFIRMED — maintenance (weak test) + doc — effort: small — blast radius: test only
tests/code/run_code_tests.sh:519-524. The comment "these sizes all died before the fix" is FALSE for the command the test runs. The six sizes were taken from `-o -` output; the test writes `-o FILE`, whose text is shorter (it has a separate .h), so the growth lands at other sizes.
- Input: the test's own loop, copied verbatim, run with BASE build/pcrec. Observed: `bad: 250:rc`, i.e. n = 95, 230, 235, 240, 245 all PASS on the unfixed compiler. Expected by the comment: all six fail.
- BASE sweep, `-o FILE`, n = 60..270: crashes at 113-124 and 248-270 (repeated 3 times at 9 sizes, and with 3 output path lengths: identical). BASE sweep, `-o -`, n = 80..270: 95 and 229-251, which are exactly K221's numbers.
- The same loop with an AddressSanitizer build of BASE also fails only at 250.
So the check rests on ONE size, 2 patterns' worth (about 2 KB of 268 KB) above the lower edge of its window: a text that shrinks by about 1% makes the check, and S5085, pass on the bug. FIX: use `-o -` (6 of 6 then die) or sizes inside the FILE windows (e.g. 113, 118, 124, 250, 260, 270), and see GENFORM-2.

### GENFORM-2 — CONFIRMED (prototype run) — maintenance — effort: small — blast radius: ASan trees only, no emitted byte
Nothing catches this class deterministically. src/core/sb.c:38 `sb_grow` moves text only at powers of two, so even `make asan` (tests/code is in its list) sees the bug only where a growth falls inside the `#undef` tail (BASE under ASan: 31 of n = 1..259).
General form: a sibling of the arena's POISON variant (src/core/arena.c, `PCREC_ARENA_POISON`): under it `sb_grow` allocates exactly `len + need + 1`, copies, and frees the old block on EVERY append. Prototype: BASE's emit_code.c under it is a use-after-free in `code_keep_name` at n = 0, 1 and 5, i.e. for `(\w)\1` plus ONE code callout, so every callout case of the existing corpus becomes a witness for every StrBuf holder. Cost of the prototype: 0.13 s at n = 60. This would make S5085 catchable by an ordinary callout pattern, with no fixed sizes.

### GENFORM-3 — CONFIRMED — maintenance (test) — effort: trivial — blast radius: test only
tests/code/run_code_tests.sh:528, the `#undef` awk check, never fired in any run of the bug as the test runs it. BASE, `-o FILE`, n = 1..259: 24 sizes die by SIGSEGV and the other 235 are byte-identical to the fixed compiler, including the 7 sizes (11, 12, 46-50) where ASan shows the stale read: the freed heap block still holds the names. So a stale name does not "print as something the file never defines" unless something overwrites the block.
It becomes useful with `MALLOC_PERTURB_=165` (glibc) on the compile: BASE then fails the awk check at n = 49 and 50 (garbage names, rc 0), and the fixed compiler passes all 63 sizes tried. FIX: set that variable and add n = 49, 50; or drop the arm in favour of GENFORM-2.

### GENFORM-4 — CONFIRMED — doc — effort: trivial — blast radius: docs/dev/known_issues.md
K221's REPRO omits the output form, and its numbers depend on it. "n = 95 and 229 to 251" is exact for `-o -` only; with `-o FILE` it is 113-124 and 248 up to at least 270. The ASan count "30 of the lengths 1 to 259" did not reproduce: 35 with `-o -`, 31 with `-o FILE` (gcc -O1 -fsanitize=address). State the `-o` form and the count for it.

### GENFORM-5 — CONFIRMED (cost), SUGGESTION (shape) — maintenance — effort: trivial — blast radius: src/gen/emit_code.c only
The fix copies EVERY macro name (n = 112: 416 `#define` lines, 364 undefined) for +0.9% compile instructions (46.35 M to 46.75 M), small arena memory. It is correct. A shape that removes the hazard rather than each pointer: write the `#undef` lines into a `pcrec_sb_scratch(&cx->arena)` builder and append it to `c` once, after the last read of the names; the scan then keeps plain pointers and no name is copied. Same bytes. Not a blocker; take it only if the site is reopened for GENFORM-2.

## PROBED-AND-HELD

- (a) NO SECOND SITE FOUND. Three instruments:
  - By reading: every `->p`/`.p` read of a StrBuf in src/, cli/, shared/, memfn/src (incl. src/core, src/dump and the kit, which K221's SIBLINGS list does not name). Near misses that hold: memfn_stamps.c splice_mark and target_headers_render (copy the tail / write a second buffer first), vm_stmt.c vm_fr_guarded_copy and pcrec_vm_stmt_respell (arena copy first), vm_floor_add (no append). The kit's `kb` grows inside the caller's arena and never frees the old block, so a stale `kb` pointer can read old text but not freed memory. Row pushes in rxt_source.c, vm_isl_node, kn_set_at, nst()/PAIR in nfa.c, realloc'd vectors in cli/main.c and analyze/count.c: no pointer held across an insert that is written or read afterwards.
  - Amplified ASan build (my copy): `sb_grow` moves and frees on every append, and 38 growable arrays grow by one row instead of doubling, so a held pointer is a use-after-free or a lost write that changes the output. `-o -` compared with the SUBJECT release build: 2,095 corpus patterns (every third `pattern` line of tests/**/*.rxt) spread over 14 option families: 1,569 same output, 521 same refusal, 5 time-outs of the instrumented build, 0 sanitizer reports, 0 differences. 252 generated large patterns (1 to 65 repeats, half with a code callout) over 11 families: 207 same, 45 same refusal, 0 reports. (Early reports in idtab_intern/pay_add were my amplifier growing `off` by 1 where the code needs 2; corrected, gone.)
  - Plain ASan build of SUBJECT over the K221 family n = 1..259: 0 reports. BASE: 31.
- Emitted C, BASE vs SUBJECT, same output path: 235 sizes where BASE survives, 0 differ.
- The code comment "the appends below may move `c`'s text" is true; the MECHANISM paragraph of K221 is true (ASan: use after free in code_keep_name, emit_code.c:179).
- S5085 as shipped is caught today, but only through n = 250 (GENFORM-1).

- Same amplified build, other routes: all 369 .rxt files of tests/ and examples/ compiled to a directory (363 same files, 5 same refusal, 1 time-out; most of them declare no target, so they exercise the .rxt reader and not the emitter), 2 variable patterns and 5 `--subst` templates (outputs compared), 0 reports. `pcrec-analyze` under plain ASan: 21 scans plus `--dump-doc` and `--check`, 0 reports.
- NOT probed: the amplifier leaves the hash tables (doubling rehash) and four loop-sized dfa.c buffers at their normal growth; `--memfn=` option strings; libpcrec called directly.

## Rulings (main, 2026-12-23)

No verifier: main ran GENFORM-1 to GENFORM-3 again while fixing them.

| id | ruling | what was done (79f30457c) |
|---|---|---|
| GENFORM-1 | FIX-NOW, done | main chose the sizes with `-o -` and wrote the test with `-o FILE`; now both forms, at 12 sizes, and the compiler before the fix fails at all 12 |
| GENFORM-2 | FIX-NOW, done | under `PCREC_ARENA_POISON` a heap builder's text moves on every append up to 16 KB and at every 1/128 of growth after; the old shape is then a use after free on four of four small callout patterns. First built as every append up to 64 KB (79f30457c): two e-mail grammars then used 592 MB, over `pcrec_run`'s 512 MB guard, and the cloud's sanitizer run was red; f2c7af6ff uses 76 MB |
| GENFORM-3 | FIX-NOW, done | `MALLOC_PERTURB_=165`, sizes 49 and 50: the `#undef` check fires on the old compiler |
| GENFORM-4 | FIX-NOW, done | K221 states the output form and both counts |
| GENFORM-5 | NOTED | the copy costs 0.9% of one compile that has a code callout; the site is not reopened for it |

LESSON: a test whose inputs were found by one command and which runs another was never shown to fail. Run the finished test, not its ingredients, on the unfixed program.

LESSON 2: a check that copies more memory is priced on the whole corpus under the guards the suites use, not on the pattern it was written for. And a check that reports "refused" says which pattern, with the exit code: the anchored diff did not, and finding the guard took a quarter of an hour (cbc35c40e).
