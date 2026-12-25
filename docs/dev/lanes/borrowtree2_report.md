# borrowtree2: the repairs of review r353 (D230)

## Summary
F1 to F12 and F13 (b) of r353 are repaired in `scripts/borrowtree`; the 13 faults that nothing caught have plants that are caught. No C changed.

**Architecture.** One remover, one environment. What removes is still `scripts/saferemove.py` alone, unchanged in this lane. What
starts a process is now `Runner.start()` alone (git, tar, patch, make, COMMAND), and it takes its environment from one function, `child_env()`.

| finding | now |
|---|---|
| F1 | a new environment for every child: a list says what PASSES, not what is taken out |
| F2 | the test's children start with plain signals; a case of its own has HUP and INT ignored |
| F3 | `--keep` keeps a copy only when files, patches and build are done and it is at its place; else it is taken back, or `left over` |
| F4 | our words go out unbuffered, so nothing can fail at exit; closed 0, 1, 2 are opened on /dev/null first |
| F5 | the first process is not reaped before its group is empty or had its KILL; the alarm is set once |
| F6 | a kept copy carries a random mark (extended attribute), also in its record; `--return` wants device, inode and mark |
| F7 | a record is read whole; one over 1 MB is refused before a copy is made |
| F8 | a link to the copy's own top is inside; the test case names the link it means |
| F9 | `--list` says `gone`, `--left` is silent on it, `--return` drops the record and frees the word |
| F11, F13 (b) | an empty name is a bad name; an early ^C ends without a traceback |
| F12 | scratchprune.md and `--help` say that `--return` takes an earlier run's copy, and how it is known |

## Decisions
- **What passes:** PATH, HOME, USER, LOGNAME, SHELL (programs, git's identity); LANG, LANGUAGE, LC_*, TZ, TERM (text); CC when it is one word (the
  Mac needs it; options could name an output); PCREC_BOXLOCK, _HELD, _FILE (else a COMMAND inside `boxlock run` waits for its own lock). Set by us: PCREC_TMPDIR and TMPDIR
  (the checked root), GIT_CEILING_DIRECTORIES (the lane's folder), GIT_OPTIONAL_LOCKS=0, and from the copy on BORROW_TREE, BORROW_OUT, PWD.
- **Everything else stays out,** test switches like SKIP_ORACLE too: they are said, `-- env SKIP_ORACLE=1 bash ..`. One line names what was left out
  (desktop and session names are not listed). BOILERPLATE has the sentence.
- HOME passes, so a program that writes into the home directory still does. COMMAND can still write to any absolute path it is told.
- Where a mark cannot be set, `--keep` says so and `--return` refuses.
- A process that left COMMAND's group (setsid) gets no signal from us; it keeps the copy. In `--help`.
- Copies that hold a repository stay (ruling; `empty-repo-copies` is the owner's). F13 (a) and (c) are as they were; (c) is in `--help`.

## Checks run
- `scripts/tests/borrowtree.test`: 40 cases, 88 planted faults, all caught, 37 s. Every fault's first message was read: it is the one its rule names.
- The four shapes, each rc 0 with 40 and 88: foreground; `nohup` (HUP ignored); `&` in a script (INT, QUIT ignored); `( cd .. && exec setsid job ) < /dev/null > log 2>&1 &`, copied from
  boxqueue. No job was put in the queue itself.
- Repository witness: case `environment`, 11 hostile environments through patch, build and COMMAND with `git add -A`: index bytes, status and refs of two
  repositories equal before and after. `environment_names` asks git, tar, make and COMMAND themselves what they were given.
- For real, on this repository: GIT_DIR, GIT_INDEX_FILE, BUILD_DIR, MAKEFLAGS and CFLAGS set against it, `--build`, `git add -A` and `make strict` in the copy: rc 0, build/ in the copy,
  nothing elsewhere, index and status equal.
- `make test-remover`: rc 0 (wtprune.test 85, tmpdir.sh.test 26, scratchprune.test 47 cases and 169 faults, borrowtree.test), 3 min 39 s on a busy box. `lanecheck.test`: 40 passed.
- `test-claudemd-size`, `test-plan-lint`, `test-doc-lint`, `test-spec-history`, `entry --lint-scripts`, `scan_bare_tmp.py`: rc 0. Full `make test`: not run (no C changed).
- `summary_lint.py --drift`: checkers_lookaround.md and search_kit.md drift, not by this lane.

## State at handoff
Branch lane/borrowtree, committed. OWED: none. The rulings file has no entry.
`cloud_test_shards.tsv` is not re-weighted: borrowtree.test takes about 37 s, 17 s more than before.
Not probed: a real mount, a real full disk, another owner's folder (played by hooks), macOS.
