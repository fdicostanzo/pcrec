# slowwalks: the four slow compiles K215, K216, K219 and K220

## Summary

K215, K216 and K220 are fixed. K219 is half done: what is left of it is in src/gen/emit_vm.c, outside this lane, and its fix shape was prototyped in a patch, not applied (lane vmreach built it and removed the patch). No artifact and no diagnostic moved.

Whole compile, instructions, before (7e3ecda9b) and after:

| bug | family | before | after |
|---|---|---|---|
| K220 | a target listing 32,000 configs | 2,843 M | 292 M |
| K220 | 4,000 named groups, each referenced once | 1,694 M | 433 M |
| K220 | 1,000 pinned `lib` files with code | 116,079 M | 645 M |
| K215 | 4,000 atomic groups | 404 M | 365 M |
| K216 | 2,000 references to a name of 2,000 groups | 33,438 M | 261 M |
| K219 | a chain of 4,000 groups in one pattern | 3,803 M | 2,246 M (508 M with the prototype) |
| K219 | a chain of 16,000 definitions | 32.3 G | not moved (3.07 G with the prototype) |

The full families, with n, 2n and 4n, are in the four entries of docs/dev/known_issues.md. Every fixed family is near x2 per doubling except two named there: two shared names in turn (x2.4 at 8,000), and the refused lookbehind shape (x3.8 at 4,000, 1.5 G).

## What was built

1. K220. `PcrecNames` (K213's index) answers for a target's config set, the declared group names and the prefix clash. The reach graph links each file's lines, and one walk judges every file. Found on the way: the trust search ran once per SITE of embedded code, the worst figure of the four.
2. K215. The possessify pass's key table moved to src/core/keymap.c as `PcrecKeyMap`; the discharge set is one.
3. K216. A name's groups are kept once and every reference holds that one list. The readers know a list they have read by its address: the possessify FIRST fold, the group facts, the internal-reference marks, the composer's re-basing, the lookbehind width table (found by a sibling shape: 33.7 G at 2,000, now 0.4 G).
4. K219. Profile and fix shape only. Its `first_eval` half was already gone at this base (K206, K210).
5. Growth checks: tests/resource Section 1f, 10 counts under `PCREC_WALK_TRACE`, no clock. New records: `names`, `refread`, `lbedges`, `discharge`, `cfgset`, `reachwalk`, `clash`. Beside them, which clash is reported first ([K220]).

SIBLINGS COUNTED: 19 sites that search a list per item or read one list per reference. Thirteen are fixed (`bref_mark` in part). Left: `vars_intern` and `st_intern` (0.94 G and 0.37 G at 4,000), `wm_bref` (the lookbehind shape above), and by reading only `rc_mark_kept` and the analysis bundles' two lists.

WHAT THE CHECKS DO NOT SEE: `vm_reach` and the other src/gen walks of K219; `bref_mark` on two names in turn; the hash of `PcrecNames` itself.

## Checks run

- Identity against the compiler before the fix: exit code, stdout, stderr and every file written. The runs used the build one commit before the last trace counter (`lbedges`) went in.

| population | runs | files written | moved |
|---|---|---|---|
| corpus patterns, byte and utf8, by auto, vm and dfa | 37,926 | 60,302 | 0 |
| 6,000 generated patterns (groups, shared names, references, calls, atomics), 5 option sets | 30,000 | 35,860 | 0 |
| 1,000 generated .rxt sources (libs, pins, config sets, exports, code, clashes), 3 runs each | 3,000 | 3,588 | 0 |
| the 498 .rxt and .rxtin files of tests/ and examples/, byte and utf8 | 996 | 248 | 0 |

- Memory: the corpus's ten largest x0.990 to x1.003. The entries' repro shapes x0.4 to x1.04. One extra family is over the x1.05 line: 4,000 named groups each called once, x1.04 to x1.06 (0.6 MB on 9.8 MB), the name index itself.
- The new growth counts against the compiler before the fix, run to the end: 10 of 10 fail there. Two fail on their figures (`possess`, for one pattern 258,516 steps at 500 and 1,017,016 at 1,000), eight because that compiler prints no such record; the sabotage rows are what shows those eight grow. The [K220] clash-order check passes on both, as it must.
- Sabotage, each run once through the matrix: S5111 to S5121 DETECTED, by the count each row names; S161 (its anchor moved), S1761 and S1763 (the reach walk they plant in was rewritten) DETECTED.
- Suites, rc=0: test-core, test-alloc, test-resource, test-registry, test-rxtsource, test-possessify, test-recursion, test-backrefs, test-cpset-structure, test-doc-lint, test-spec-history, test-cloud-population, test-definitions, test-code, test-codegen, test-findings, test-claudemd-size, seven test-memfn sections that read the file-count pins (arch, forms, deleg, finder, rank, stamps, rows), and `make strict`. Two were red once and are green after a correction: test-core (the new file src/core/keymap.c moves eight rows of tests/lib/populations.tsv by one) and test-codegen (the clash check called the compiler without a bound).

## STATE AT HANDOFF

All work is committed on lane/slowwalks. Nothing merged, main not touched. The rulings file was empty at every step. For main to decide: who applies K219's rest in src/gen/emit_vm.c.
