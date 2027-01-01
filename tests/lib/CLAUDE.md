# tests/lib — infrastructure shared by every suite

Not a test suite itself: helpers other suites' scripts and the Makefile's
section targets depend on.

## Files

- **assoc.sh** — [MACPORT] a bash-3.2-safe `declare -A` shim, for the handful of maps in this tree whose keys are genuinely STRINGS (filenames, feature-set text, C macro ...
- **loadavg.sh** — [MACPORT] `load1`/`load3`: a real load-average reading on darwin (`sysctl -n vm.loadavg`, no `/proc` at all) instead of the `2>/dev/null || echo 0` ...
- **shard_split.sh** — `shard_split N IN OUTPREFIX` then `NSHARD="$SHARD_COUNT"`: portable awk line-chunk split, exactly min(N, lines) balanced contiguous shards (BSD ...
- **ncpu.sh** — [MACPORT] `$NCPU`, resolved once: `nproc` (present via Homebrew on this box) else `sysctl -n hw.ncpu` else `getconf _NPROCESSORS_ONLN` else the project's ...
- **procs_default.sh** — [CORPUS-PCAP] `$PROCS_DEFAULT`, the shared answer to "how many concurrent WORKERS should a parallel test section default to" — a DIFFERENT ...
- **cc_resolve.sh** — [MACPORT] resolves a real GNU gcc when the bare `gcc` on PATH is Apple clang wearing gcc's name (verified: `/usr/bin/gcc --version` prints "Apple ...
- **c_artifact_cmp.sh** — `cmp_c_artifacts FILE1 FILE2` (adm71 item 5, 2026-09-19): compares two pcrec-emitted `.c` files for identity while ignoring the `#include` ...
- **unit_cc.sh** — [REVW.U L5-R0] `unit_build <outbin> <src.c> [extra args...]`, the ONE build for the unit tier's internal-property checks ...
- **timeout_bin.sh** — [TT-6] resolves `TIMEOUT_BIN` ONCE per process: the coreutils `timeout` binary every suite should invoke instead of a bare `timeout`.
- **gen_timeout.sh** — D45's ONE implementation of the generated-code compile budget — CPU-PRIMARY since the D45 third addendum (2026-08-16): `gen_cpu_secs` (10s plain / ...
- **lever_bin.sh / pcrec_lever** — [FLAG-DEMOTE] (D195) the LEVER RULE once: `pcrec_lever_bin BIN ARGS...` names the binary a compile runs on (a `--harness=` spelling passed to `pcrec` runs its sibling pcrec-harness); sourced by gen_timeout.sh's `pcrec_run`; `pcrec_lever BIN ARGS...` is its exec form for a call after `scripts/watchdog --`.
- **size_count.sh** — [ART-SIZE.1b]'s ONE implementation of "the census's own definition" of an emitted artifact's SIZE: total source bytes minus `/* */`/`//` comment-line ...
- **lib_srcs.sh** — [MEMFN] R4a: `pcrec_lib_srcs ROOT`, THE ONE LIST of libpcrec's C sources for a test script that builds a compiler (or a TSan library) from source ...
- **table.sh** — [SR-11]'s ONE implementation of docs/spec/table_contract.md (the RULED contract for tabular `pcrec` command output — `#` comments, header-names-columns, ...
- **load_guard.sh** — [TT-10] (2026-08-25) a THIRD outcome — INCONCLUSIVE, never PASS, never FAIL — for a check whose budget is a CPU-time cap sized against a quiet box.
- **run_gen_timeout_tests.sh** — its own section in `make test` (`test-gentimeout`) — a positive control that the wrapper FIRES, plus a coverage assertion that every suite ...
- **run_group.sh** ([TT-2], 2026-08-15) — runs N independent shell commands (suite scripts) CONCURRENTLY as one Makefile section recipe, used by `test-codegen` ...
- **mlscan.py** — [M6.2] wave C: WHERE IS `(?m)` IN FORCE, decided from the pattern TEXT. Three committed checks need that same answer, so it lives here once — ...
- **san_scripts.txt** — [TT-9]'s ONE manifest for `make ubsan`/`make asan`/ `make san`'s suite list (a plain path-per-line text file, not a Makefile variable, so ...
- **san_excluded.txt** — [TT-9]'s reasoned exclusions: every `tests/**/run_*.sh` not in `san_scripts.txt` is listed here as PATH<TAB>REASON (prefix legend in its header; `TODO-WIRE`/`DEFER-PLAIN` are the open san-coverage gap). `run_codegen_tests.sh` audits both files and runs a planted-defect control.
- **test_trailer.sh** — `make test`'s COMPLETION TRAILER (2026-08-26, manager finding: `make -j12 test` printed "Waiting for unfinished jobs" on an early section's failure ...

## Conventions

A script grouped by `run_group.sh` must isolate itself the same way every
other parallel path in this tree does: its own `mktemp -d` workdir, and
read-only against `build/pcrec`/`build/libpcrec.a` — never shared mutable
state with a sibling script in its group.

Maintenance: update this file when files are added/removed or their roles
change.

  [CI-SHARD]: optional env `TRAILER_TITLE`/`TRAILER_LIST_NAME` let `make
  test-shard` word its heading and last line for the shard's list; unset, the
  text is unchanged.
- **spec_extract.sh** — [decfbB0b] sourced, never run: the registry check's
  hand-written-set extractors (`extract_md_table_values`,
  `extract_c_return_values`) over `docs/spec/match_api.md` §6.3's value-set
  tables — each directly under a `<!-- value-set: RX_NAME -->` marker, the
  anchor every caller uses (lane specclean, 2026-10-09, which also retired
  `extract_line_values`/`extract_prose_values`) — and a C function's
  `return "..."` literals, moved here verbatim from `tests/registry/axes_registry_check.sh`
  so it and `tests/codegen/run_fallback_table.sh` read the spec's sets
  through ONE implementation. Defines functions only.
- **compound_art.sh / compound_art.py** — [COMPOUND] B4 (lane cpb4,
  2026-10-12), sourced/imported, never run: ONE answer to "is this artifact a
  compound" (`compound_row`, `is_compound`), read off `<PREFIX>_COMPOUND`.
  A corpus sweep that holds a MACHINE stamp to the emitted text skips a
  compound and COUNTS the skip: a compound's machine stamps read
  `"compound"` (match_api.md §6.3.12) and are held in one place,
  `tests/codegen/run_dfa_stamps.sh`'s compound bucket.

- **p2gen.py / p2probe.c** — (lane langfix3, 2026-10-22; written by lane
  langfix2) `python3 tests/lib/p2gen.py SPEC.gen.py > FILE.rxt`: writes `.rxt`
  blocks whose expectations come from libpcre2 (p2probe.c, built on demand
  into build/p2gen/), never from pcrec. Each generated corpus's SPEC sits
  beside it as `<name>.gen.py` (K122-K127's five files). An author's tool,
  never run by make; the reference is libpcre2 10.46 on the Linux dev box.
  Since lane u2e2b2 a block may carry `mg=[subjects]`, the global
  `_next` count by repeated probe searches from each match's end.

- Also (one-line entries for these are in the history file): `run_san_group.sh`.

- **nodump.h** — ([CRASH-MARKERS], lane crashmark) a constructor that marks the process non-dumpable, so a program that dies on purpose (trap, guard-page fault) does not make the system crash handler write a /var/crash report per fresh binary path; in a plain build the signal and wait status are unchanged; under a sanitizer build it is a NO-OP (non-dumpable turns UBSan's abort_on_error SIGABRT into exit 1), keyed on `PCREC_SANITIZED` (one define, carried by the Makefile's UBSAN_/ASAN_/SAN_CFLAGS) or GCC's `__SANITIZE_ADDRESS__`/`__SANITIZE_THREAD__`. A new sanitizer flag set that feeds nodump.h-including sites must carry `-DPCREC_SANITIZED`. Rule: a test driver or test-built binary that crashes on purpose includes it (or is compiled with `-include`). Linux only; empty elsewhere. memfn/tests/g2/g2_mfind_driver.c and g2_any_driver.c carry the same guard inline (kit tree).

- **heapcap.h** — (lane gfu2bfix3, r155 FIXES-1) THE ONE memory-cap mechanism of the test tier, moved out of tests/growth/growth_driver.c: `set_cap(bytes)` = RLIMIT_DATA, or under `-DGROWTH_HEAPCAP` (+ `-Wl,--wrap=malloc,calloc,realloc,free`, the sanitizer builds) a live-heap budget. Include in ONE translation unit per binary; read by growth_driver.c and tests/core/product_check.c's decline row. Linux only (a Mac does not enforce RLIMIT_DATA).
History (long narrative moved verbatim, not auto-injected): `docs/dev/history/claude_md/tests__lib.md`.
- **plants.py** — (lane plantfix, 2026-11-24; FUW-12; review r94, lane plantfix2) THE ONE APPLIER of the FOUR SHELL RUNNERS' source plants (run_g2_win, run_g2_pres, run_proof, run_wreply; not the g2 python PLANTS, which self-check at run time): one decoder, one apply loop, three entries: `apply` (`--plant`/`--plants`), `check` (the same loop over an in-memory copy of exactly the files the --plant copy holds, `--files`; ORPHAN/BAD LABEL from `declare -f plant_spec`, `--labels`) and `dump` (decoded FILE/FROM/TO per edit, the twin field), both run by each runner's `--plant-check [check|dump]` for scripts/m6read_check_sab_anchors.py's plant pass, whose `--selftest` pins the dialect rules. Three dialects kept bit for bit (`win`, `pres`, `wreply`): its docstring. Here, not memfn/tests/, because pcrec-side runners and scripts/ call it and the kit's runners already source tests/lib.
- **scan_bare_exec.py / bare_exec_allowlist.tsv** — (lane genboundfix, r176 GB-1) the EXECUTION CENSUS: a static scan of every shell file under tests/ and scripts/ for a compiled generated binary run at command position with no `gen_run`/`gen_cell`/`$TIMEOUT_BIN` in front; `run_gen_timeout_tests.sh` §7 runs it plus a planted-site drill and a per-command-position drill (r176b GBC-1); the scanner header lists its blind spots (GBC-2). The allowlist (reasoned rows, goal empty) holds only checker/probe binaries, never a matcher. `gen_timeout.sh`'s `gen_cell` is the per-cell capture helper (a hang prints TIMED OUT, never an empty answer).
- **scan_bare_tmp.py / bare_tmp_allowlist.tsv** — (lane tmporphan, hardened by tmpfix) the TEMP-ROOT CENSUS: every command-position `mktemp` (and unrooted python `tempfile` call) under tests/ scripts/ memfn/ tools/ examples/ needs the file to source `scripts/tmpdir.sh` first (or name its own root), and a call with no template (or a relative one), or a C `tmpfile`/`tmpnam`/`tempnam` call, is refused (K287); `run_gen_timeout_tests.sh` §8 runs it plus a per-form plant drill. Allowlist: reasoned rows, goal empty. Blind spots in the scanner header.
- **keep_tmpdir.sh** — (K287) the shell twin of pcrec_tmproot.py, sourced by a script a wrapper hands a scratch `TMPDIR`: kept when under the root, else the root and one stderr line.
- **pcrec_tmproot.py** — (lane tmpfix, r178 GF-9) THE ONE python rooting preamble: `import pcrec_tmproot` (one line, `sys.path.insert` of this dir first; see its docstring) takes the root from `sh scripts/tmpdir.sh --print` and sets `tempfile.tempdir` AND `os.environ["TMPDIR"]`/`PCREC_TMPDIR`, KEEPING a caller TMPDIR already under the root (the root is a floor, not a destination: a wrapper's own trap-cleaned scratch dir stays; r178b SCAN-1), so children (gcc's cc1/as) land under the root too. Every python test or script that uses `tempfile` imports it; `scan_bare_tmp.py` recognises the import. Rooting a shell file: `. "$(dirname "$0")/..."` is keyed to the CALLER's `$0` (right only while every caller shares the file's depth); a file that others source or call uses `$ROOT_DIR/scripts/tmpdir.sh` after a `BASH_SOURCE`-derived `ROOT_DIR` (r178 GF-8; tests/families/module_diff.sh). The scanner resolves the `$(dirname "$0"|"${BASH_SOURCE[0]}")/..../tmpdir.sh` form and flags a missing target.
- **sedi.sh** — (K270) `sedi SCRIPT FILE` / `inplace FILE CMD..`: in-place editing GNU and BSD both do; `run_gen_timeout_tests.sh` §9 refuses a suffix-less `sed -i`.
- `skip_without_git.sh` ([gitfree2] R-1) — `skip_without_git ROOT "what"`: the one SKIP shape for a gate that git-archives pinned commits (recursion/atomic/backref identity); no `.git` (a mech plant tree) -> `SKIP:` banner, 0/0, exit 0; the mech driver scores the arm `SKIPPED-no-git-history`.
- **list_files.{sh,py} / populations.tsv** — the one file lister (floor) and the EXACT population pins (D209 item 4): every pinned walk reads its count BY NAME from the hand-maintained populations.tsv (never derived from a walk); adding a source file = one row edit.
