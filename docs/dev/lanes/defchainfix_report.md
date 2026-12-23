# defchainfix: the fixes of review r306, with K217 and K218

## Summary

Every r306 item ruled for this lane is fixed on lane/defchain. K217 (a fragment read once per chain) and K218 (a C stack frame per file) are fixed by the same change of shape: the walks over the files are loops with a visited mark.

| levels of the include diamond | before (81c35541b) | after |
|---|---|---|
| 10 | 57 M instructions, 28 MB | 13 M, 4.6 MB |
| 12 | 193 M, 100 MB | 13 M, 4.6 MB |
| 14 | 738 M, 387 MB | 13 M, 4.6 MB |
| 16 | 2,925 M, 1,537 MB | 13 M, 4.7 MB |
| 200 | not run (doubles per level) | 24 M, 9.5 MB |

DECLARED DIFFERENCE, the only one: a wrong `sha256` on an `include` line that closes a cycle is refused. Before, such a line was passed over when every way to it went through the file it names. `rxt_format.md` §1.1.1¶2 already promised the check and a `lib` line already had it. With several wrong pins in a file that has a cycle, the line named first can also differ.

## What was built

1. DCH-3 to DCH-6. tests/resource Section 1f: configs nested 65 deep, base first, are refused and 64 build (S5077); one line of the artifact that the binding order moves (S5079); pass 2 and the search among a definition's recorded calls now count in `steps`, with a new shape `inner` (S5080, S5081). tests/code: a wrong pin on the second `lib` line naming a file (S5078). `rc_recorded` searches by hand instead of `bsearch`, so that its comparisons can be counted.
2. DCH-1. Both refusals of `parse_target` print `'target ='`. THE CLASS over src/parse: every uninitialised local char buffer listed by grep and read (28; each other one is filled on the line before its use, or its use is guarded); scalars by gcc -Wmaybe-uninitialized and `clang --analyze` (4 reports read, all false: a callee that raises or fills). Neither tool nor MemorySanitizer sees DCH-1 itself, so valgrind ran over the reject suite and `--list-source` of the 500 .rxt files: no report. No further site found. Test in tests/rxtsource.
3. K217. A file's own lines are parsed first, then its `include` lines are followed, each file once per real path (`read_fragments`). The test for cycles on the chain is GONE as a separate test, not kept: a file on the chain is already in the set. The entry file keeps its test. The `lib` files of a closure share the set, unless a fragment includes the entry file. A fragment named through a symlink in another directory is read once per directory, since its own `include` lines resolve there. Checks: files read and edges counted (S5082, S5083).
4. K218. A WORKLIST, not a limit: the stack is two fields in each file's record, so it is smaller than a limit with its refusal, spec sentence and boundary tests, and there is no number to defend. `limits.md` §3.5¶4 says so. Test: 4,000 files at 1 MB (S5084).

Depth survived, at 8 MB and 1 MB alike:

| walk | before, 8 MB / 1 MB | now |
|---|---|---|
| `lib` closure | 12,000 builds, 14,000 crashes (r306) / 2,000 crashes | 20,000 (0.7 s, 263 MB), the longest tried |
| `include` reader and reach graph | 4,000 builds, 16,000 crashes (r306) / 1,000 crashes | 20,000, the longest tried |
| trust search for an unpinned line, found here | one frame per file too; the reader crashed first | 20,000 (1.9 s, quadratic: K220) |
| composing a chain of definitions | no recursion per definition | 32,000, refused as too large to emit |
| `config ... from` | limit 64 | limit 64 |

## Checks run

- Identity against 81c35541b, comparing exit code, diagnostics, `--list-source`, `--list-callouts`, `--include-block` and emitted C: the 500 .rxt files under tests/ and examples/ (2,000 runs, 338 artifacts): 0 differences; 3,000 generated multi-file sources (15,838 runs, 1,794 artifacts; libs, includes, diamonds, config chains, symlinks, pins, broken fragments, a quarter with cycles whose closing line has no pin): 0 differences. A second set of 600 with wrong pins on closing lines: 73 of 3,123 runs differ, all "sha256 pin mismatch", all in sources with a cycle: the declared difference.
- Address and undefined sanitizers: the same 3,000 sources (15,838 runs) through one build: 1 report, not from this lane (below). The 1 MB and 8 MB chains: clean.
- Suites: rc=0 for test-resource, test-code, test-rxtsource, test-definitions, test-registry, test-alloc, test-cpset-structure, test-gentimeout, test-doc-lint, test-spec-history, test-cloud-population, test-claudemd-size, and `make strict`. test-core, not on the list, was red once: the fragment set's arena was not on the allowlist of `tests/core/scratch_builder_check.py`. The row is added; rc=0 since.
- Sabotage, each run once through the matrix: S5077 to S5084 DETECTED; S291 and S1761, re-anchored, DETECTED; S1763, whose anchor calls the rewritten search, DETECTED. S5084 was UNREACHED on its first run (a `$` in its population pattern) and was run again after the correction.

### Found by the sanitizer run, NOT fixed: a use after free that crashes the compiler

`code_undef_live` (src/gen/emit_code.c) keeps pointers into the output buffer (`mac[k].p`) and then appends `#undef` lines to that same buffer. When an append makes it grow, `realloc` moves it and the remaining names are read from freed memory. It is on main and in 81c35541b; this lane changes nothing in src/gen.

- WHO IS HIT: a pattern with a tagged code callout whose artifact crosses a doubling of the buffer inside that loop. Seen in one family, `(\w)\1` then n alternatives `aaaNNN(b)`, then ``(?C`c: return RX_PASS;`)``, with `-p rx --allow-code=c --features all`: 30 of the lengths 1 to 259 under AddressSanitizer (n = 10 is the smallest). The release binary dies with SIGSEGV at n = 121, 250 and 255 of the 23 lengths tried on it. At the other 20 no `#undef` line was malformed; whether one was missing was not checked.
- CLASS: a pointer into a growing `StrBuf` held across an append. Siblings were not counted.
- FIX SHAPE: hold offsets into the buffer, not pointers, or write the lines to a scratch builder and append once. It needs a K number and an order from main.

## STATE AT HANDOFF

All four items are committed on lane/defchain. The cloud runs (test, recidentity, mechrows) are dispatched after this commit; their verdicts are not known here. The rulings file was empty at every step. Nothing merged, main not touched. K219 and K220 are main's and stay open.
