# shared/ — dependency-free leaf sources compiled into more than one binary

One implementation, compiled SEPARATELY into each binary that needs it, so
two binaries that must not link each other (`libpcrec`/`pcrec` and the
zero-dependency `build/pcrec-analyze`) still share one source instead of
keeping two copies. Design: `docs/design/inline_c/inline_c.md` §5.5 (the one
SHA-256 home).

## Rules

- LEAF FILES ONLY: a file here includes nothing from `src/`, `lib/`, `cli/`,
  `analyze/` or `memfn/`, and depends on nothing beyond the C library
  (`stdarg.h`, `stddef.h`, `stdint.h`, `stdio.h`, `string.h`), and allocates nothing
  (`tests/core/alloc_calls_check.py`). That is what lets `analyze/` keep
  its "reads nothing under src/" rule verbatim and `src/` never reach into
  `analyze/`.
- A file's control is an outside one (published vectors, a system tool),
  never one binary's output compared with the other's.
- Update this file when files are added or removed, and the Makefile's
  `SHAREDSRCS` and `tests/lib/lib_srcs.sh` with it.

## Files

- `sha256.h` / `sha256.c` — one-shot SHA-256 (FIPS 180-4),
  `pcrec_sha256_hex`. Readers: `analyze/main.c` (exemplar provenance
  digests) and `src/parse/rxt_source.c` (the `sha256 <hex64>` pin on an
  `include`/`lib` line, computed over the buffer the reader parses).
  Checked by `tests/code/run_code_tests.sh`'s pin arm (NIST vectors and
  `sha256sum` agreement over the corpus's pinned files).
- `message.h` / `message.c` — a message's text on its way to a terminal, with
  control bytes escaped (K254), `pcrec_message_line`. Readers: `cli/main.c`
  (`cli_err`), `src/parse/rxt_find.c` (its notes), `analyze/main.c` (`say`).
  Checked by `tests/cli/message_check.py`, whose expected bytes are written by
  hand.
- `message_fit.h` / `message_fit.c` — a message composed into a buffer of a
  fixed size: the quoted text gives way, never the sentence. Every writer of
  `pcrec_error.msg` whose message quotes a path or a caller's value uses it,
  but for the kit's CPU-list refusals (`src/gen/memfn_targets.c`)
  (`src/core/compile.c`, `src/parse/ext.c`, `src/parse/rxt_source.c`,
  `src/core/ksrc.c` and others). Checked by `tests/core/message_fit_check.c`.
- `ks_name.h` — the one name rule for an analysis (and every knowledge kind),
  `pcrec_ks_name_ok`, inline. Readers: `src/core/ksrc.h` (so the whole
  compiler) and `analyze/main.c`. A header alone, so a tool that reads names links nothing for it. Checked by the NAMES
  rows of `tests/findings/analyzer_forms.py`, whose verdicts are written by hand.
