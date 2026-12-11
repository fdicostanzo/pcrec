
## [FINDALL-NEXT] lane iterland: additions carried from lane/itertri (verbatim)

- **findall/** — [FINDALL-NEXT] I1 (lane i1build, 2026-10-21): `make
  test-findall`, the find-all iterator `<prefix>_next` against libpcre2's
  global iteration (three engine arms, the iterator's state-machine arms,
  the `ITER_RETRY` stamp, ASan cells), and `global.rxt`, the `mg` corpus
  riding `test-corpus`. See its own CLAUDE.md.

- `families/` — [FEAT-FAMILIES] pre-move libpcre2 differentials for `quoting` and `named-groups` (opt-in, box-queue jobs); see its CLAUDE.md.

## Harness env vars (moved from CLAUDE.md, [DESIGN-DIRS] dirmove4)

Full text of the opt-in variables: LINTGEN=1 (SAN-1: rides the GENCFLAGS compile pass with `gcc -fanalyzer` on every generated matcher — `make test LINTGEN=1`; opt-in, see docs/testing.md "Sanitizer + lint battery"), CLANGGEN=1 ([CC-CLANG]: the same shape one compiler over — defaults CC to clang for the generated-matcher compile pass, unless CC is already set explicitly; opt-in, `make test CLANGGEN=1`, writes nothing to build/, see docs/testing.md "Sanitizer + lint battery"), CCACHE=1 ([TT-3]: routes generated-code and tree-build compiles through ccache — opt-in, MEASURED a clear NO for `make test`'s own workload, see docs/testing.md "Compile caching").
