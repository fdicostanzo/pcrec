# u2ffix report — r187 harness fixes for tests/checkers_d27 (sonnet, branch u2fd27)

## Summary
All assigned items done in one commit on `u2fd27`; nothing in `src/`, `cli/`, `lib/`, `memfn/`. No expected value changed, no
case added or removed. The floor pin (summary.txt) was re-pinned from a clean full run (140,299 cells, 0 not holding) because
the F16 relabels move cells between groups. Owed: the `make test` queue job (key below). `cloud-check` is red for a reason
outside this lane (see Runs).

## Fixes by id
- F1: `lib.compile_case` sets `c.broken` (rc not in {0,1}, timeout, rc 0 without artifact or RX_ENGINE, gcc failure); a broken
  compile never holds whatever the cell expects (gen.py `run_case`). Per-group cell-count floor: `gen.py` compares each group's
  count with the committed `summary.txt` and adds a failing `<cell-count floor>` finding when a group has FEWER cells. Re-pin:
  `python3 tests/checkers_d27/gen.py build -j 8 --record` (full run, writes the committed findings.tsv/summary.txt, skips the
  floor). I did NOT add the refusal-where-libpcre2-accepts red/allow-list (an expectation; left for the blinded author).
- F4: `p1_rows` uses one directory per pattern per binary (same file name, so text compares directly), deletes outputs first,
  requires rc 0 from both, compares `.c` AND `.h`, and says NOT COMPARED when anything is missing.
- F5: row in `tests/lib/san_excluded.txt` (DEFER-PLAIN, plain `gcc -O1 -w`). Premise held: the TT-9 audit printed
  `UNLISTED tests/checkers_d27/run_checkers_d27.sh` before, clean after.
- F6: `test-checkers-d27` added to the Makefile `.PHONY` block.
- F7: every unit runs under `guarded()`: an exception becomes a HARNESS row naming promise, pattern, flags and the raising
  line; exit 2 (wrapper says so); WORK removed in `finally`; pool shut down with `cancel_futures=True`; after 20 harness errors
  queued units return at once. TimeoutExpired in gcc, matcher, facts and P1 compiles become failing rows, not exceptions.
- F8: `run_subjects` treats a non-zero matcher exit status as a crash for every subject.
- F9: summary.txt gains a `# P9 size-band vm answer cells that were a give-up: N of M` line (today 0 of 1020). No floor.
- F10: `lib.oracle_version()` / `lib.ORACLE_VERSION = "10.46"`; the wrapper SKIPs loudly ("the oracle differs") otherwise; gen.py
  warns on a hand run.
- F11: default OUT and scratch come from `PCREC_TMPDIR` (tmpdir.sh's rule; no hard-coded user path, no /tmp);
  committed record rewritten only by `--record`; `sys.dont_write_bytecode` plus `-I -B` and `PYTHONDONTWRITEBYTECODE` in the wrapper.
- F12 (extract row only): `docs/design/checkers_d27_extract.md` §3.3 `(?<=é)x`, no `-e`, `éx`: was nomatch; RUN today with
  libpcre2 10.46 (via lib.P2) and `build/pcrec-harness --harness=product --emit-main` (engine dfa): both `[2,3)`. Row corrected
  and marked RUN. The pinned-example cell family is for the blinded author.
- F16: `(?<=^)a` special case removed from `add()`; its host row is now `add("P4", ..., lev="vm", dfl="?")` and its P6 row carries
  `lev="vm"` explicitly (same expectations; 180 cells move P2/P3 to P4, verified by cell diff: only the promise label changed).
  The `-i` UU `(?<=ab)c\b` refusal moved P11-ok to P11 (2 cells). The other mislabels are documented in CLAUDE.md (a label
  list, not a re-filing; re-filing P4/P12 etc. needs the extract owner).
- F17: docs/testing.md carries the measured figures and exit codes; shard weight 30 to 90 in tests/ci/cloud_test_shards.tsv.
- Not done by design (listed for the blinded author): F2, F3, F12 pinned cells, F14; PLAN: F13, F15.

## Plants
Method: fake build dir (real binaries behind wrapper scripts) or a lib monkeypatch, run on a copy of HEAD~ (before: `old`) and
the branch (after: `new`), `--only` the named group. Scratch: `$PCREC_TMPDIR/scratch/u2ffix/{plants,po}`.
- F1 crashdef (harness without `--harness=product` raises SIGSEGV), `--only P6`: before `cells 754, not holding 0` rc 0 (688
  cells silently gone); after rc 1, 35 rows `broken compile: exit -11` plus the floor row.
- F1 gccfail (`#error` appended to every `--ucp` artifact), `--only P7-ucp`: before `cells 28, not holding 0` rc 0; after rc 1,
  25 not holding, `broken compile: emitted C fails gcc`.
- F1 refuseprop (harness exit 1 "(pattern offset 0)" on `\p{`/`..255}`), `--only R`: before `cells 178, not holding 0` rc 0;
  after rc 1, `R-edge <cell-count floor> >= 642 cells, 132 cells`.
- F7 noart (default compile exits 0 and deletes its artifact), `--only P7-byte`: before `TypeError: ... NoneType + str` rc 1
  (bare traceback); after rc 1, 17 not holding, `broken compile: exit 0 but no artifact`.
- F7 genexc (`make_subjects` raises for `a(?=bc)`), `--only P12`: before bare `ValueError` traceback rc 1; after rc 2,
  `P12 a(?=bc) <harness error> ValueError: planted generator failure (run_py.py:13) HARNESS`.
- F4 p1stale (both binaries refuse `x(?<=a|bc)y -i`), `--only P1`: before `not holding 0` rc 0; after rc 1, row `NOT COMPARED:
  exit harness 1, pcrec 1`.
- F8 exitcrash (driver `fflush(stdout); abort();` after the loop), `--only P6`: before `not holding 0` rc 0; after rc 1,
  `1376 not holding`, observed `crash(rc=-6)`.
- F6: `make -f OLD/NEW -pn | grep ^.PHONY`: before 0 occurrences of test-checkers-d27, after 1.
- F10: scratch copy with `ORACLE_VERSION = "10.42"`: new wrapper prints `SKIP: checkers-d27: libpcre2 is '10.46 2025-08-27', the
  cells were verified against 10.42; the oracle differs.` rc 0; HEAD wrapper starts the run (wall-bounded at 15 s).
- F11: hand run `--only P12` with no `--out`: old rewrote the tree's summary.txt (md5 changed) and left `__pycache__`; new left
  findings.tsv/summary.txt byte-identical (md5 check OK), no `__pycache__`, output under `$PCREC_TMPDIR/checkers_d27-out`.
- F5: TT-9 audit run read-only: `UNLISTED tests/checkers_d27/run_checkers_d27.sh` before, only `COUNT 175` after.

## Runs
- `make -s test-checkers-d27`: `cells 140299, not holding 0`, `checkers-d27: OK`, rc 0.
- `make -s test-ci-shards`: rc 0 (8 passed, 0 failed).
- `make -s cloud-check`: rc 2, 13 passed / 4 failed: `kind axes` DROPPED `--harness=product (internal arm...)`, `kind ubsan`/`asan`
  DROPPED `tests/lookaround/run_product_emit.sh`, `kind mech` DROPPED `S3781`. These are the populations lane shardfix
  regenerated (commit 5c3fad200, merged to main as 01d5cdaa1); this branch does not contain it (`merge-base --is-ancestor`
  says no) and none of the four names is touched by this lane. Not re-run on the pre-change tip; it will go green when main is merged in.
- `make test` (full): OWED, queued, see below.

## STATE AT HANDOFF
- Rulings file `u2ffix_rulings.md`: empty at every read; last R-n applied: none.
- Commits on `u2fd27` (one lane commit plus this report commit).
- OWED: boxqueue job `700-u2ffix-maketest` (job file `docs/dev/lanes/u2ffix_test_job`); read it with `scripts/monread`.
  Watch for `test-checkers-d27`, `test-codegen` (TT-9), `test-ci-shards`.
- Open for the blinded follow-up: F2, F3, F12 pinned cells, F14; floors for F9 only if the extract states one.
