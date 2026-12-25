# r355 borrowtree2-code (code, re-check of r353): one critic, all lenses

SUBJECT lane/borrowtree 0db64883c, reviewed base c6d9a2219. Worktree clean and unmoved at the end. Rulings read: D230, D226 + add. 1, D216.
Probes in this folder: a1.py, a2.py (r353's witnesses and new ones), a3.py (swaps in the removal), plants.py (18 own faults), a4.py + `fix/` (F1's fix, tried), `logs/`.
**Verdict: no path to a delete became wider. 12 of r353's 13 are repaired; F3 is repaired for the run and still open for `--return`. Not today as it stands; it can land after F1 below (about 8 lines, tried, green).**

## Findings
**F1 MEDIUM, CONFIRMED, FIX-NOW: a half-removed copy is still on record as plain `kept` (r353's F3, the other door).** `--return` has no signal protection, and finish() writes `kept` back even when files went.
 - 3,004 files, `--return lane w`, SIGINT or SIGTERM during the removal: rc -2 / -15, no word and no DONE line; 2,390 / 2,887 files left; `--list` says `kept`, `--left` says `1 kept` (a1.log "F3 new"). Expected: the removal ends, or `left over`.
 - A file that appears during the return: "4 of 6 entries are gone, the rest stays", then `--list` says `kept` (a2.log "partial return").
 Nothing foreign is lost and a second `--return` takes the rest. The harm is F3's: a later agent uses half a tree as BASE.
 Fix, tried in `fix/scripts/borrowtree`: state `going` is written just before R.remove when the state is `kept`; now() calls it `left over: its return was stopped`; give() holds the three signals back as lend() does. Then: INT/TERM end the removal, rc 0; SIGKILL and the partial case say `left over`; the word still returns the rest; the lane's 40 cases and 88 faults stay green. Needs a case and plants for both halves.
**F2 LOW, CONFIRMED, FIX-NOW (with F1): a record whose `copy` is not text ends in a Traceback.** keep-b.json with `"copy": 5` or null: `--list` and `--return` end in TypeError, rc 1 (a1.log F6); `--left` runs the same line. Only a damaged or edited file does it, and nothing is removed. Record.read checks that the keys exist, not their type: treat it as `cannot be read`.
**F3 LOW, CONFIRMED, NOTED: two kinds of kept copy never free their word.** (a) No mark (a file system without attributes, or a record from before this change; I found none of those in the borrowtree and borrowtree2 folders): `--return` refuses for ever. (b) A link or another directory stands at its name: `--list` says `kept`, `--return` "nothing done". Both keep too much, which is allowed; the refusal could add that scratchprune takes it with the folder.
**F4 LOW, CONFIRMED, FIX-NOW (test only, small): safeguards without a plant.** Of my 18 faults 9 were not caught. Two change what a user sees: a signal ignored at the start is caught again during the removal (exit code 129 instead of COMMAND's), and the written reason of a copy that stayed is dropped (`left over: None`). A third, gone() for a running record, is harmless. The other six change nothing I could name (zombies counted, `/proc` unreadable, `killed` not remembered, unmarked copy's mark kept in the record, PWD not set, one more silent name).
**F5 LOW, CONFIRMED, NOTED: borrowtree.test is red when LC_ALL names a locale that is not installed.** `LC_ALL=de_DE.UTF-8`: cases `prepares` and `nobody_reads` fail, I think on bash's setlocale warning. `LC_CTYPE=UTF-8`, as a Mac's ssh sends it, is green. Set LC_ALL=C in the test's child if F4 is touched.
**F6 NOTED:** (a) SIGINT within the first few ms still gives a Python Traceback, from the interpreter's own start; nothing is made. (b) With SIGCHLD ignored at the start the tool refuses, rc 125, nothing made. (c) `--keep` with a COMMAND stopped by a signal keeps the copy with whatever COMMAND had done; that follows the ruling. (d) TERM after COMMAND's first process ended by itself: its deaf child is not killed, and the copy stays with a true reason.

## r353's findings, each with its old witness and a new one
 - F1 repaired. Old: GIT_DIR, BUILD_DIR, a make recipe with BUILD_DIR: repository untouched, nothing outside. New: GIT_CONFIG_* with core.worktree, TAR_OPTIONS: not passed, named in the line.
 - F2 repaired: 11 runs green (below). F3: the run repaired, `--return` not (F1 above).
 - F4 repaired: 7 with `| true`; new: 7 with stderr on /dev/full. F5 repaired: deaf child and a TERM every 4 s: child gone, copy gone, 10.1 s; new: a stopped child, 0.1 s.
 - F6 repaired: the edited record is refused, both copies stand; new: mark null, mark a list, a copy re-made by `cp -a`: refused. F7 repaired: 900 paths come back; new: sizes round the limit: 174,700 two-byte letters kept and returned, 175,000 refused with nothing made.
 - F8 repaired: `.`, `..` from src; new: by the copy's own name, a loop, a trailing slash: gone; a name that only starts like the copy's: stays. F9 repaired: `gone`, word free; new: a renamed copy is not touched.
 - F10: all 13 have a plant. F11 repaired: `''` for --list, --left, --return, --lane. F12: the page and --help say it. F13b: F6a above.

## What the repairs added
 - Environment: PATH, HOME, locale, TERM and a one-word CC pass; TMPDIR becomes the checked root, as scripts/tmpdir.sh does anyway. What the suites read from outside (PROCS, SKIP_*, PCREC_PCRE2_PATH, PKG_CONFIG_PATH, a CC with options) is dropped but NAMED. Silent: only UNSAID's names; a TMPDIR of one's own is the one that could surprise. The boxlock names pass, so a nested lock is known. A real borrow with --build made and ran a matcher and found pcre2 10.46, 18 s.
 - Kill of the group: the leader is not reaped until the group is empty or had its KILL, so the number cannot be another's. An unreadable /proc waits for the KILL, no longer.
 - Refusals: a record too long is refused before the record and the copy exist; the lane's folder may already be made.

## Deletion
 - Read line by line against the base: take_back() removes by the same list and checks; the link test lets only links to the copy's own top through, and a link is unlinked, never followed. `--return` is narrower (mark). New: a half-made `--keep` copy goes, this run's own; a record whose copy is gone goes, record files only.
 - 5 swaps (folder by a link to `precious`, by a new folder; copy or lane folder by a link; a new file) at each of the first 8 unlink/rmdir calls, for a run's end and for `--return`: 80 runs (fewer reached the later calls), `precious` never changed, others' files stayed.

## The test
 - 45 new faults (43 to 87): I read each first message; all are caught for the reason they name.
 - Serial, nice, load 11 to 16: 5 of 5 in the foreground, 5 of 5 with `&`, 1 of 1 under nohup + setsid, 29 to 42 s each; also green with a bare environment and with MAKEFLAGS/BUILD_DIR/CC set. scratchprune.test green, 169 faults. No sptest folder was left by these runs.
 - NOT probed: a real mount, a real full disk, macOS, a queued job through boxqueue itself.

## Rulings (main, 2026-12-24)

- F1, F2, F4 FIXED by main in the commit that files this: state `going`, the three signals held in `--return`, a record's types checked; cases `return_stopped`, `odd_record`; 6 new plants (42 cases, 94 faults, all caught).
- F3, F5, F6 NOTED: each keeps too much or refuses, nothing goes.
