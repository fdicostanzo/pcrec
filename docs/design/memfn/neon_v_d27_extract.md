# neon_v_d27_extract.md — the G2-N blinded author's extract (NEON V, R-48)

Cut from `docs/design/memfn/neon_v.md` rev 2.2 (ACCEPTED; §0, §7's contract sentences and IFF, §8.2's
list) by lane neonn3, 2026-12-12, at `bc98f6507`, unit N3 (neon_v.md §11). Never edit this file on its
own: re-cut it from the note (docs/design/CLAUDE.md).

The blinded author (D27) gets THIS FILE. It states the PROMISE: what an artifact compiled for the arm64
target with SIMD on must answer, what it may read, and which compiles must refuse it. It says nothing about
how the kit builds the vector code, which bytes or lengths it handles specially, or which patterns reach it,
and you must not need that. Your generated pattern space is your own; your oracles are python `re` and a
plain scalar byte loop you write. You are denied `memfn/src/`, `tests/` and the design note's §3-§4.

The marks: everything here holds on the build you are handed (N2, the unit that put the vector code in, is
merged at `bc98f6507`); there is no PROMISED-only cell.

## 1. The contract sentence

**At an arm64 target with `-fmemfn-simd`, every pattern answers as python `re`; the span function reads no
byte outside the span.**

"Answers as python `re`" means: for a pattern P and a subject S (bytes), the artifact's search entries give
the same matches `re` gives for `re.compile(P_bytes)` over S (first match; and find-all by restarting at each
match's end, `re.finditer`'s spans), within the base tier pcrec accepts (patterns python `re` and PCRE2 agree
on). "Reads no byte outside the span": a call handed the subject `[s, s+n)` reads no byte below `s` and none at
or past `s+n`, whatever the pattern and wherever the subject lies in memory (§4's method holds it).

## 2. §0 of the note: the goals (ranked; a conflict goes to the higher one)

Cut for the blinded author: the checkable-form column's names of the maintainers' own scripts, source lines
and intrinsic spellings (G-2, G-4), and the block-width clause of the non-goals; each cut is marked `[cut]`.

| # | goal | who benefits | checkable form |
|---|---|---|---|
| G-1 | **Answer identity.** Every artifact answers exactly as today, at every layer and target; at `armv8-a` the NEON code answers exactly as the scalar code it replaces. | every caller | the maintainers' G2-V run at the arm64 target AND YOUR G2-N: 0 differences against python `re` on guard-page subjects |
| G-2 | **Nothing else moves.** x86 artifacts, the portable target, and every `-fno-memfn-simd` artifact are identical to the build before the change (stamps aside); at `armv8-a` the NEON deny restores the earlier bytes (stamps aside). | default-build users, x86 users, the benchmark project | the maintainers' identity gate `[cut: its script and mask names]` |
| G-3 | **No repeated LOSS on the Mac where it ships, and a WIN somewhere.** NEON V beats the current best scalar code on the target hardware. | `-fmemfn-simd` users on arm64 | timing cards and the benchmark project's verdict (not yours) |
| G-4 | **One mechanism per question.** Which level a vector span renders at is one declared table. | maintainers | structural greps over the kit's source `[cut]` |
| G-5 | **The floor rule stays exact at arm64.** SIMD-on at `armv8-a` = SIMD-off plus guarded blocks only. | the floor contract | the maintainers' simd-floor check (not yours) |

Non-goals: SVE/SVE2; run-time CPU dispatch; `[cut: block-size variants]`; widening which spans are served;
x86 development; turning `-fmemfn-simd` on by default; vector forms of the other search forms on arm64;
big-endian aarch64 as a tested target.

## 3. The CLI flags you need

All are documented caller flags (`docs/spec/cli.md`; `build/pcrec --help`). Compile with the prebuilt
`build/pcrec`; you never run make.

| flag | meaning (cli.md) |
|---|---|
| `-o OUT.c --pattern 'P'` | compile one literal pattern; writes `OUT.c` and `OUT.h` (the stamps, `<PREFIX>_MEMFN_FORMS` among them, are `#define` lines in `OUT.c`, match_api.md §6.3.10¶1, not in `OUT.h`) |
| `-p PREFIX` | the symbol prefix (default `rx`); distinct prefixes let many artifacts link into one driver |
| `-fmemfn-simd=armv8-a` | SIMD on, CPU target `armv8-a` (§1.24). On an arm64 host plain `-fmemfn-simd` is the host family's default list; name the target explicitly |
| `-fno-memfn-simd` | SIMD off, the portable target: your SIMD-off control arm of the same pattern |
| `--window-search-width=N` | a caller tuning knob of the search (cli.md, `tuning.md`); its values are yours to choose |
| `--emit-main` | appends a `main()` reading the subject from `argv[1]` (convenient for spot checks; your driver should call the entries) |
| `--list-cpu-targets` | the CPU tokens `-fmemfn-simd=` accepts (cli.md §2.16) |

The entries, their signatures and return spaces: `docs/spec/match_api.md` (§6 the stamps, §10 the entries).
The compiler on the Mac is `gcc-16` (GNU gcc); plain `gcc` there is Apple clang, which you also use for the
compile surface (§5). Temporary files go under `$PCREC_TMPDIR` (default `/var/tmp/pcrec-$(id -un)`), never
`/tmp`.

## 4. The guard-page method (its interface)

The read bound of §1 is checked by placement, never by instrumentation:
- **Input:** a subject (bytes, any length including 0) and an artifact's search entry.
- **Placement LOW:** the subject's first byte is the first byte of a readable page, and the page below it is
  `PROT_NONE` (mapped, then `mprotect`ed). **Placement HIGH:** the subject's last byte is the last byte of a
  readable page, and the page above it is `PROT_NONE`. Every subject runs at BOTH placements.
- **Failure:** a fault (SIGSEGV/SIGBUS) during the call is a read outside the span; the driver catches it,
  names the (pattern, subject, placement) and fails. A call that does not return in a bounded time (an
  alarm) fails.
- **Self-witness:** at start-up the driver reads one byte below a LOW-placed buffer and one past a HIGH-placed
  one, each under `sigsetjmp`, and prints a line only when each read faults in its own guard page. Without
  both lines the run is a failure (a guard that does not fault proves nothing).
- **Counting by address:** the driver counts calls whose subject pointer is flush against each guard, and
  each count must equal the runs it described (what was DRIVEN, not only what was generated).
- **Answer:** the entry's result per placement, compared against python `re` over the same pattern string and
  against your scalar byte loop where the pattern is a single class run.

## 5. The compile surface (§7's contract sentences and IFF)

The artifact is compiled with the CALLER'S flags, not only the default ones. The sentences that bind
(`match_api.md` §6.3.10¶15, §10.7¶4, §6.3.10¶4, as merged):

- "A target has a region exactly where its region text is not empty: a target whose features every compiler
  for its family assumes enables nothing and has NO region (`armv8-a`) ..."
- **THE IFF.** "An `armv8-a` artifact whose `MEMFN_FORMS` names an arm64 level holds vector code for that
  baseline, with `<arm_neon.h>` included at file scope where a region would open, and does NOT compile under
  `-march=armv8-a+nosimd` or `-mgeneral-regs-only` (gcc and clang); every other `armv8-a` artifact compiles
  under them. (The header is written exactly where a level's form renders, so this holds under clang too,
  whose `-mgeneral-regs-only` refuses `<arm_neon.h>` itself.)"
- "A target with no region (`armv8-a`, whose baseline every compiler for its family assumes) needs that
  baseline enabled in the consumer's compile, and an artifact of it naming an arm64 level does not compile
  under `-march=armv8-a+nosimd` or `-mgeneral-regs-only`." A consumer that may not touch vector registers
  compiles at the default `-fno-memfn-simd`, whose artifact carries no CPU-specific code.
- The levels in `MEMFN_FORMS` are the RENDERED ones: "exactly the levels the compile's CPU target admits THAT
  THE FORM SERVES (a form with no row for an admitted level renders its body there: `vrun` at `armv8-a` reads
  `none`; the vector span there reads `span-vector@q16`)". Ids and level names are opaque to callers; YOU
  read them only for the reach count of §6.

So, per artifact you compile at `-fmemfn-simd=armv8-a`: it MUST compile and answer under the default flags
(`-O2`, gcc-16 and clang); under `-march=armv8-a+nosimd` and under `-mgeneral-regs-only` it MUST REFUSE iff its
`MEMFN_FORMS` names an arm64 level, and MUST compile otherwise. A compile that succeeds where the IFF says
refuse, or refuses where it says compile, is a failure. Every `-fno-memfn-simd` artifact compiles under all of
them.

## 6. The REACH observable

**An artifact holds a NEON block iff its `<PREFIX>_MEMFN_FORMS` names `span-vector@<s>`** (the stamp is a `#define` line in the generated `.c`, written after the engine body, match_api.md §6.3.10¶1; read it there, not in the `.h`) (a token beginning
`span-vector@`; today `<s>` is `q16`). It is a caller-observable stamp (`match_api.md` §6.3.10¶4), not a hint
about the space. G2-N counts the artifacts it compiled that carry the token, prints the count, and FLOORS it
with a literal (measured less ~10 %, K35): a generated space that never builds a NEON block fails, never
passes vacuously. Count, likewise, the answered runs of those artifacts (both placements) and floor them.

## 7. Where it lands (§8.2)

G2-N is its own make section, `test-memfn-g2n`, joining Makefile `TEST_SECTIONS`, `tests/ci/cloud_test_shards.tsv`
(exactly one row) and the trailer; on a host of another family it SKIPS loudly and is counted, never passes.
A disagreement between G2-N and the maintainers' G2-V is a failure. Placement in the tree and the section's
wiring are the delivering manager's; your deliverable is the generator, driver, floors and its report.
