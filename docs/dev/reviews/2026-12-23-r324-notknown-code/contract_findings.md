# contract findings (r324 notknown)

## Findings

### CONTRACT-1 CONFIRMED: a readable file operand, named by a relative path, is now refused when a parent of the working directory may not be searched
- Severity: answer (healthy set-ups that build on R/base refuse; breaks promise (d) and cli.md 1.1.2p1a's own rule). Effort: small. Blast radius: every file-operand build and `--list-callouts`.
- Repro (`R/contract/w/t1.py`): working directory `w/top/in`, `chmod 000 w/top`, files in `in` all readable, then
  `pcrec -o - g.rxt` | base rc=0, same bytes as with `top` at 755 | subject rc=1 `pcrec: [value-shape] g.rxt: cannot be read: Permission denied`.
  Same for `-o - lib.rxt` (a `lib "l.rxt"` line) and `--list-callouts g.rxt`. `--list-source g.rxt` still answers rc=0 on both.
- Real cause: a shell or build started in a directory below another user's 0700 home (su/sudo -u, a container bind mount). stat and fopen of a relative path need no search right on the parents; realpath(3) makes it absolute and does.
- Where: src/parse/rxt_source.c:2797 `rxt_realpath` refuses for every not-known errno, and `reach_real` (4613) calls it only to KEY the file: its comment still says "`path` itself when it does not resolve (a node keyed on its spelling still equals itself)". The file has already been read by then, so nothing about it is unknown.
- The message is also false: g.rxt was read; the failed step was resolving its absolute path.
- General form: the ENOENT/ENOTDIR/ENAMETOOLONG list answers "is the file there"; a realpath of a file already opened asks another question. Callers whose NULL has a correct fallback (reach_real) should take it for every errno but ENOMEM; the other callers (include lines: 2878, 2919, 3570) should say "cannot be resolved".

### CONTRACT-2 CONFIRMED: a compile whose file call fails with ENOMEM drops the path it has in hand; two spec sentences disagree about it
- Severity: doc/diagnostic. Effort: small. Blast radius: every compile that looks up an analysis or a measurement set.
- Repro (`R/contract/w/shim.so`, LD_PRELOAD, fails the first call with ENOMEM): `pcrec -o - --pattern 'a+b[xyz]' -I empty -I ok --analysis foo` | subject rc=1 `out of memory compiling this pattern (the compiler could not allocate; shrink the pattern or raise the limit)`: no path, and advice that cannot help. The listing entries say `empty: cannot be read: out of memory` for the same failure. The text is the same at every opendir/stat/fopen/read of an analysis or `--measures` file.
- cli.md 1.1.2p1a promises without exception "a message that names the path and the system's reason", and lists "no free ... memory" among the causes. match_api.md 8.1p1 excepts it ("a compile that runs out of memory while it looks a file up may say only that").
- Where: src/core/arena.c `pcrec_arena_lose`: `why != ENOMEM` guards `pcrec_ctx_unread`, so a non-NULL `said` is discarded. Fix: say `said` when there is one, keeping `failed_nomem` for the label; or carry the exception into cli.md.

### CONTRACT-3 CONFIRMED (low): the emitted-prefix pass rewrites a path that holds the placeholder bytes
- Severity: answer text only. Effort: small. Blast radius: paths with byte 0x01 followed by `q` or `Q`.
- Repro (`R/contract/w/lib.c`): `pcrec_compile("a+b")`, prefix `myfn`, analysis `foo`, first `analysis_dirs` entry the mode-000 directory `no\x01q` | subject message `nomyfn: cannot be read: Permission denied`; `no\x01Q` gives `noMYFN: ...`. That path does not exist. Base compiles (it skipped the directory).
- Where: src/core/compile.c:45 (`pcrec_render_prefix_msg` in `pcrec_ctx_fail`), reached by `pcrec_ctx_unread`. The pass is older than the change, and base's other path-bearing refusals go through it too; the new promise that the message names the path is what it breaks.

### CONTRACT-4 (doc, low): cli.md 1.1.2p1a's "only when" list leaves out a case the code has
- "A search goes on past a directory only when that directory does not hold the file: the path names nothing ..., a component is not a directory, or a name is too long". CONFIRMED: with `isdir/l.rxt` a DIRECTORY, `pcrec -o - lib.rxt -I isdir -I ok` passes over it and builds from `ok/l.rxt` (rc=0, both trees). An analysis name that is a directory is refused (`isdir/foo.rxt: cannot be read: Is a directory`). The sentence should add "or names something that is not a regular file" for a library.

### CONTRACT-5 (diagnostic, low) CONFIRMED: the refusal loses where the file was named
- `include "no/l.rxt"` in `incnodir.rxt`, `no` mode 000: base `[value-shape] incnodir.rxt:1: 'include "no/l.rxt"' names no readable file (looked for no/l.rxt)`; subject `[value-shape] no/l.rxt: cannot be read: Permission denied`. Path and reason are right, but the including file and line are gone, and in a nested set nothing says which file asks. `--list-analysis g.rxt --analysis foo -I no` likewise loses base's `g.rxt:1: target 'greet':`, which the build of the same file keeps.
- Same place: an operand refused by `path_stat` has no `[value-shape]` tag (`no/l.rxt: cannot be read`), the same file through `--list-source`, or one refused at fopen, has it; cli.md 3.2p2 shows only the tagged form.

## PROBED-AND-HELD

Entries traced: `pcrec_compile` (analysis, analysis_dirs, analysis_source, measures; `err` NULL too), file-operand build, `--list-source`, `--list-callouts`, `--include-block`, `--list-analysis` (name, view, file), `--list-measurements=X`, `-o FILE`. `--emit-ir` and `--emit-facts` refuse `-I`, and were run only to see that. The TSV entries (limits, CPU targets) read no file. Not run: `--subst-file`, `--harness=measures=`, ksgen (read only, perror or `pcrec_ks_why`).
File calls traced: ksrc.c stat, opendir, readdir, fopen/getc; ks_analysis.c stat; ks_measures.c stat, fopen, fread; rxt_source.c stat, fopen, fread, realpath (5 callers), lstat; main.c stat, realpath, and the perror group.
- Injected single failures, subject (`w/sweep.py`): 922 runs, 14 command lines (one of them, `--list-callouts` with `-I`, is refused before any call; it was re-run without `-I`, 16 calls x 2 errnos, held), each call of the clean run (only the first readdir of a directory) x EACCES, ELOOP, EIO, ENOMEM, ENOENT, and each fopen'd stream failing at byte 0 and 20 with EIO, ENOMEM. Every not-known failure gave rc 1 and no output; apart from CONTRACT-2 each named the right path and reason. ENOENT runs were checked only for no crash. 38 rows were flagged: 33 are CONTRACT-2, 5 are the `-o` row, where the clean run had created the files so the call order moved, or the text is perror's "Cannot allocate memory".
- readdir failure names the directory: 2 runs. Descriptors exhausted from call k on (EMFILE), every k of the 14 lines: 208 runs, 0 bad.
- Retries: a pattern that resolves its analysis 8 times; the 2nd and the 8th lookup failed with EACCES, EMFILE, ENOMEM: 6 runs, all refused, no earlier attempt's artifact shipped.
- Real causes on both trees (mode 000 directory and file, 0111 directory, link loops, dangling links, directory in the file's place, missing, ENOTDIR, 300-byte name, empty `-I`, /proc/self/mem): `w/a.py`, `w/b.py`, about 120 command lines per tree. Healthy ones have equal stdout hashes and rc, but for CONTRACT-1. A 0111 directory still serves a library, and does not disturb a compile that names no analysis.
- Paths over 128 bytes keep the whole reason after `...` and the end; `%s%n`, a non-ASCII byte pair, 0x02, newline and `[` in a path come through unaltered.
- errno between call and reading: read at each site, nothing runs between them (closedir and fclose come after).

## End
CRITIC COMPLETE
