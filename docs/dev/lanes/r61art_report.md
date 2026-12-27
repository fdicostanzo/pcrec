# r61art report: `pcrec_mf_art_begin` grows with its rows (R-61, K223)

## Fix

CLASS: a list searched from its start once per item (K216/K220/K223), here the key-twice test of `measures_check` (memfn/src/compose.c), which compared each row's key with every earlier row (`for j < i: strcmp`). House mechanism for the kit: a sorted index with libc `qsort` over the art's own arena (`mf_arena`), as pcrec's measurement reader sorts `NameAt` (src/core/ks_measures.c `card_index`). `key_twice_marks` sorts (key, row) for the leading rows whose key is the kit's, marks each row that has an earlier twin, and `measures_check` reads the mark at the old position, so the FIRST refusal is the one the per-row scan gave (a non-`kit.` or NULL key stops the prefix; later rows never reached the twin test). An arena that returns NULL makes `mf_art_begin` return NULL, as it already does for the art itself. No emitted text is read or written.

Siblings (D203): grep `for (... j = 0; j < i;` and `strcmp(`/`strstr(` over memfn/src/*.c. Searched-from-start-per-item sites: 1 fixed (the one above). Others, none in R-61's scope, for the manager: (1) compose.c rank_pos "ranked twice" (`j < i`, bounded by a RUN term's run_len, at most 256); (2) compose.c `mf_art_note_libc` sorted insertion (bounded by the libc names the kit can emit, dozens); (3) memfn/src/formhash.c:121 `strstr(p + 2, "*/")` per block comment, linear on a plain libc, but quadratic under a checking libc (ASan reads the haystack's length per call) over n comments, the K158 class; (4) memfn/src/mismatch.c:104 `names()`, `strstr` again from each hit. Count: 4 sites, 0 plain-libc quadratics, 2 ASan-class (3, 4); none measured.

## Growth

Premise reproduced before the fix (driver tests/resource/mf_begin_work.c, strcmp calls counted by the driver's own strcmp, the library binds to it; no valgrind/perf on this Mac, so a CALL count, not instructions): rows 1,000 / 2,000 / 4,000 / 8,000: 499,505 / 1,999,005 / 7,998,005 / 31,996,005 calls (x4 a doubling, n(n-1)/2). After: 11,132 / 24,276 / 52,357 / 112,597 (x2.1 a doubling, about 14 a row).

Growth case: tests/resource/run_resource_tests.sh Section 1f, `[K223] mf_art_begin ...`, beside the strstr cases: 2,000 and 4,000 rows, at most 40 calls a row, at most x2.5 at twice the rows, at least 1 a row (it counts something), and a control (twin of the first key at the far end is refused as "a key twice"). On the unfixed compose.c it FAILED: `1999005 / 7998005 strcmp calls for 2,000 / 4,000 rows (over 40 a row)`; fixed: PASS `24276 -> 52357`. The runner is not parallel (sequential section of one script, as its siblings).

K223 table row, before: `pcrec_mf_art_begin, memfn/src/compose.c (the kit's, OPEN) | n measured rows | 1,000 to 8,000 | 46 / 98 / 294 / 1,053 | not touched`. After (calls, not M instructions): `| 1,000 to 8,000 | 46 / 98 / 294 / 1,053 M instr. (500 K / 2.0 M / 8.0 M / 32 M strcmp calls) | 11 K / 24 K / 52 K / 113 K strcmp calls |`; K223's heading's OPEN clause and the "kit's site is a request" sentence go.

## Identity

emit_sweep against the parent commit 4e52ae77d: see Validation (RESULT below).

## Validation

Mac (aarch64, gcc-16), fix at 731e1cd4c, parent 4e52ae77d; the suite lock was held and released.

- `make CC=gcc-16`: rc 0. `make CC=gcc-16 strict`: rc 0 ("whole tree compiles clean with -Werror -Wshadow").
- emit_sweep (`--ref 4e52ae77d --expect-movers 0`, PCREC_BOXLOCK=0): `emit_sweep: DONE rc=0`, every stream movers=0 asymmetric=0 (argv 8,858, composition files 521). No byte of the kit's text moved.
- `make test-resource`: the new `[K223] mf_art_begin` case PASSES; the other K223 cases pass. 2 FAILs, both Mac linker: `[K260]` and `[F6(b)]` (`ld: unknown options: --wrap=malloc ...`, Mach-O has no `--wrap`); neither touches the kit or this change.
- `make test-memfn-g2`: red on this box with floors and population counts that need x86 (`population kernels 40 < floor 96` with `target-x86-64=0`, `SKIPPED ARM level w16/w32: host is arm64`, `fn/mfind-w16/w32 rows never chosen`, `floor default loops report: 5 < 7`); every check proper reads `failed 0` (K1 411,620 passed, quick subjects 51,813,936 passed, `G2 sites failed: 0`). Not re-run on the parent here (about 25 min); no kit text moved (sweep), so these are the host's. Owed to Linux below.
- `make test-codegen`: 19/23 scripts passed; the 4 reds are host: `[SABCOMPILE]` (S3912's plant, `work set but not used` in src/ir/dfa.c under gcc-16; S3602 no recipe; S-U11 `pc4_check.c`), `[K100]` (python 3.9 `re` has no `(?>`). None names compose.c or the kit's strcmp.
- `make test-registry`: rc 0. `make test-rxtsource`: red on one check, `C3: verify_rxt.py` (python 3.9 `re` divergences on `global.rxt`); no .rxt file was added or changed here, so no population pin moved.
- Not run: `scripts/m6read_check_sab_anchors.py` was green inside test-codegen (`[SABANCHOR] ... all 2425 sabotage rows' anchors resolve`, run after the compose.c change).

## Plants

S-TBD-1 (compose.c, `measures_check`): restore the per-row scan, i.e. make `key_twice_marks` return NULL and put back `for (uint32_t j = 0; j < i; j++) if (!strcmp(ms->rows[j].key, r->key)) return "a key twice";` after the noise checks. Witness: tests/resource Section 1f `[K223] mf_art_begin` goes red at 1,999,005 / 7,998,005 calls (shown above on the real parent). Not added to tests/mech. A second plant, S-TBD-2: `key_twice_marks` marks nothing (`again` all zero): the control (twin at the far end) goes red. Both need an id from main.

## R1 table (suite, base verdict, tip verdict)

Base column for strict, registry, rxtsource, codegen and resource is r59oom's (R3): its report's R2 table, commit 5a9bcc831 on lane/r59oom, same base 4e52ae77d, same Mac, evidence docs/dev/lanes/r59oom_evidence/basecmp/ in that worktree (read only). Base `make strict` I also ran myself on the exported base tree built with CC=gcc-16: rc 0.

| suite | base 4e52ae77d | tip (this lane) | red lines that differ |
|---|---|---|---|
| make strict | rc 0 | rc 0 | none |
| test-registry | rc 0 | rc 0 | none |
| test-rxtsource | rc 2: C3 (global.rxt, python 3.9.6), K255, C1 legs | rc 2: C3 (`verify_rxt.py`, `global.rxt`) | none new (tip's reds are a subset of base's); no .rxt touched |
| test-codegen | rc 2: K100 (python 3.9 has no `(?>`), SABCOMPILE (S-U11 pc4_check, S3602 alloc_check no recipe, S3912 dfa.c:2417), twins/empty-.text cells | rc 2: K100, SABCOMPILE x3 (same three), 19/23 scripts | none new. The twins/empty-.text cells r59oom lists at base did not show in my tip run; they are base-only, not mine |
| test-resource | rc 2: K260 (ld has no --wrap), F6(b) (alloc_check.c, malloc.h), ALTNF stair | rc 2: K260, F6(b) | none new |
| test-memfn-g2 | OWED (not run at base) | rc 1: window floor 5<7 (x2), any kernels 40<96, mfind sites 160<384, rows (b) fn/mfind-w16/w32; `G2 sites failed: 0`, K1 411,620/0 | UNPROVEN until the base run |
| emit_sweep vs base | n/a | 0 movers, rc 0 | none |

test-memfn-g2 at the base is the only open R1 line. The Mac suite lock was held by r63fix from before 19:41 to past 22:10; the base tree is built at /var/tmp/pcrec-claude/scratch/r61art/basetree. When the lock frees: `env TMPDIR=/var/tmp/pcrec-claude/scratch/r61art/tmp PCREC_BOXLOCK=0 make -C /var/tmp/pcrec-claude/scratch/r61art/basetree CC=gcc-16 test-memfn-g2`, then compare these red lines.

## STATE AT HANDOFF

STATE: stopped (base test-memfn-g2 owed, waiting on the lock; see the R1 table).
Last ruling applied: R3.

Branch lane/r61art, tip = the commit holding this report (the fix is 731e1cd4c). Parallelism: the new case runs sequentially inside Section 1f like its siblings; the driver is single-threaded. CLAUDE.md of tests/resource lists the new file.
OWED: the base run of test-memfn-g2 (above); no queued job.
Linux commands for main: `make -j16 && make strict && make test-resource && make test-memfn-g2 && make test-codegen && make test-registry && make test-rxtsource`, and `python3 -I scripts/emit_sweep.py --ref 4e52ae77d --expect-movers 0`; then, if desired, `PCREC_BOXLOCK=0 bash tests/mech/run_sabotage_matrix.sh` for the two plants once ids exist.
