# CRITIC checks: scratchprune r320

## Read
saferemove.py, scratchprune, tmpdir.sh, wtprune (diff + --dir part), scratchprune_cases.py, wipe.py, tmpdir.sh.test, wtprune.test diff,
scripts/Makefile, both workflows (grep), scratchprune.md, INDEX/CLAUDE rows. No denied text seen.

## Findings

### checks-1 CONFIRMED (MAINTENANCE): the case `age` is a coin toss under load
`kit/box checks python3 -I tree/scripts/tests/scratchprune_cases.py`, first run: 22 cases, 1 failed: `age` line 917, `zqmixed` gone.
scratchprune_cases.py:902-916: `shift` is frozen once, but the tool's clock runs on; the "new" file is only 0.5 s on the young side, so
once the runs after it take more than 0.5 s the new file IS 3 days old by the tool's clock. The tool is right, the test is wrong. The five faults named `age` can then be "caught" by the same slip. Fix: give the new file minutes, not half a second, of margin
(a fixed fake clock per run instead of now()+shift).
How often: red in the one full run I made (line 917) and three times in the long mutation run (line 923, the same margin); 27 single runs at load 7 to 17 were green.

### checks-2 CONFIRMED by reading (`make` is barred here) (MAINTENANCE, the most likely way this rots): nothing runs these tests, and `make testscripts` skips them after a change to the remover
Only `make testscripts` runs them (scripts/Makefile), by hand: no workflow, no battery stage, no push hook names it (grep of
.github/workflows, scripts/battery.sh, scripts/hooks/pre-push-light: none). Worse, the report of a test depends on its `.test` file and on the
script of the same name only. scripts/Makefile has NO line for the new files, so once a report exists:
- a change to scripts/saferemove.py, scratchprune_cases.py or wipe.py does not re-run scratchprune.test (its `.test` file is a 4-line stub);
- a change to scratchprune or saferemove.py does not re-run tmpdir.sh.test or wtprune.test, which both execute them.
The remover can be edited, `make testscripts` says all is up to date, and it lands. Fix, 3 lines in scripts/Makefile, as hooks/boxqueue have:
`tests/scratchprune.testreport: saferemove.py tests/scratchprune_cases.py tests/wipe.py`, `tests/tmpdir.sh.testreport: scratchprune saferemove.py tests/wipe.py`,
`tests/wtprune.testreport: saferemove.py`. Second step, cheap: the cases without the faults take some 10 s; run them in the landing step or pre-push-light when one of the five files differs from main.

### checks-3 CONFIRMED (MAINTENANCE / D226): `no_rm` lets through most spellings of what the ruling forbids, and looks at 4 files
Probe `R/checks/badrm.py`, 50 spellings, 13 caught, 37 missed, through the test's own `bad_rm` (some are plain non-rm forms, counted for completeness). MISSED, among others:
`trap 'rm -rf "$R"' EXIT` (a quote before rm), `timeout 5 rm -r x`, `xargs -0 rm -rf`, `find .. | xargs rm -f`, `find .. -exec /bin/rm {} +`, `-execdir rm`, `rm -f "$d/$n"`,
`rm "$d/"`, `rm "${d%/}/"`, `rm $(cat list)`, `rm --recurs`, `\\rm -r`, `git worktree remove --force "$p"`, `git clean -fdx`, `rsync --delete`, `unlink "$f"`,
`subprocess.run(['/bin/rm', p])`, `Path(p).unlink()`; `os.unlink/remove` is caught by a separate line outside saferemove.py.
"Only a variable" is read as ONE variable: `"$d/$n"` is as variable as `"$d"`, and it is the commonest form.
Fix: any word `rm` in a code line whose next words are not all literal-tailed is red (match `\brm\b` anywhere, not after a list of openers); a target must END in a
literal name; add `worktree remove --force`, `clean -`, `--delete`, `unlink`, `xargs`.
**What it does not look at.** The same check over all of scripts/ (tests/ aside) hits 49 lines. The recursive ones that act on a computed path:
boxqueue:572,577,644 (`rm -rf "$rd"`, the live queue's run directories), monitor_rehearsal:66,113 (`rm -rf "$D"`, D is a command-line argument), mk_d27_cell.sh:151 (printed for a person to run),
design_move:804 (`shutil.rmtree(plan.root/plan.fam_dir)`: inside the REAL tree), cls_identity.py:347, emit_sweep.py:1164,4581,4900; `find -delete` in session_role:26 and statusline.sh:96.
None is a clean-up tool in the sense of tmpdir/wtprune, so D226 is not broken by the letter; but wtprune's own `--force` (line 304) IS one, and `git worktree remove --force` is a recursive remove
of a dirty tree, final, with no holding area. D226 names only `--dir`. The manager should rule: exempt by name (git's own gate, the saved log), or move it over. Today the test passes it silently because it does not know the form.
Smallest fix: a list of exempt lines in the test, so each exemption is written down.

### checks-4 CONFIRMED by reading (LOSS, unlikely): `wipe.py DIR` is a second remover, with none of the tool's rules, for any folder whose name begins with `sp`
scripts/tests/wipe.py:14: `top.startswith((root + 'scratch/sp', root + 'sptest'))`. A real lane folder `scratch/spec_x`, `scratch/span`, `scratch/split...` passes, and so does anything below it.
It chmods, unlinks sockets, then removes at once: no marker, no list on disk, no quiet time, no holding area. It is a command line in the tree (tmpdir.sh.test calls it with a variable). Final loss, by a mistyped argument.
No `sp*` folder is in the real scratch today. saferemove.py:1 says "the ONE place ... that removes anything", wipe.py:21 also has an `os.unlink`.
Fix: accept only `scratch/sptest.` + 8 characters, `scratch/sptmpdir.` + 6 and `sptest_outside.` + 8 (what mkdtemp makes), or below them.

### checks-5 CONFIRMED (DOC)
- scripts/tests/NOTES.md:25 "the planted faults, one per safety rule": not so, see checks-6.
- scratchprune.md, Use, `--apply` "also deletes what earlier runs have held for 24 h", and --help: only runs of the SAME kind (scratchprune:654, on purpose, tested in `age`). A plain `--apply` leaves age runs held, and the other way round.
- scratchprune.md and landing.md "about a minute": today's dry run took 2 min 04 s (dry_now.txt).
- scratchprune.md "Every act is a line in audit.log": wtprune's `--dir` has its own log; `--mark-root` writes none.
Else the page, testing.md, INDEX.md, CLAUDE.md and --help agree with the code.

### checks-6 CONFIRMED (the answer to (a); LOSS if one of them is ever edited away): 9 guards that matter stand with no test
114 mutants of clauses NOT in FAULTS (`checks/vartmp/mut.py`, results `checks/mut1.txt`), each run over all 22 cases until the first red: 40 caught, 74 survive
(three that first went red at `age` survive without that case, checks-1). For the ones that looked real I wrote the missing case (`checks/vartmp/extra.py`, `checks/extra1.txt`):
GREEN on the subject, RED on the mutant, so the guard works today and nobody would miss it. These cases can be copied into the suite as they are.

| guard | mutant | what then happens | when it hurts |
|---|---|---|---|
| scratchprune:606 a run is picked by its name | `r[0] == ...` -> True | `--purge RUN --now` deletes EVERY held run, minutes old | LOSS, final; undo takes back the wrong run |
| scratchprune:583 `--now` needs a RUN | clause dropped | `--purge --now` deletes every held run | LOSS, final |
| scratchprune:571 one action per call | plain group | `--undo R --purge R --now` is accepted (undo wins today) | minor |
| saferemove.py:206 size and mtime at the purge | `if False` | a loose file held by the age rule and WRITTEN TO since is deleted: for a held top entry the ctime is ignored (:209), so this line is the only one. `changed_in_hold` changes only files inside a folder. Size alone or mtime alone survives too: they cover each other | LOSS, final |
| scratchprune:490 held since the LATEST change | max -> min | the 24 h count from the run's first moment | hold shorter than promised |
| scratchprune:451 the queue is read again at the act | old answer | a job queued between look and act does not count | WRONG-REMOVE |
| scratchprune:395 a scan that raises | empty Facts | judged as an empty, old folder: REMOVE in the dry run (I did not drive it on through `--apply`) | WRONG-REMOVE |
| saferemove.py:149 a directory that cannot be listed | `pass` | the same: REMOVE | WRONG-REMOVE |
| scratchprune:239 `foo*` on a command line; :144 `.incoming/`; :253 a dead link as worktree; :195 a cited `$PCREC_TMPDIR/file` | each dropped | the folder or file is taken | WRONG-REMOVE |

Fix: 10 short cases, about 60 lines, plus a line each in FAULTS.
**wtprune / the command line of saferemove.py** (`checks/vartmp/wtmut.py`, only the `--dir` part of wtprune.test run): 10 mutants, 8 survive (all 7 of `worktrees_dir()` and wtprune's symlink line); the two caught are wtprune's worktree-inside check and its exit code:
- `if f.problem: raise` (:308) dropped: wtprune.test stays green, because its "closed" tree holds ONE file, in the closed directory. With three more files beside it (`checks/vartmp/closed.sh`) the subject keeps all 4, the mutant
  deletes 3 and keeps 1. This path has NO holding area: LOSS, final. Fix: one more file in that case, beside the closed directory.
- `return 1 if left` (:314) dropped: wtprune says REMOVED for a tree that partly stayed.
- the name check, `worktrees` and `.git` checks, the mount check, "not a directory": never reached, wtprune asks first or no test calls the command line. They guard a hand call; one case with 4 refused calls closes all.
**tmpdir.sh**, 8 mutants: 4 caught; survivors: the name test at :40, `|| :` (a red prune would stop a `set -e` caller), and the `${0##*/}` tests at :51-52 (a script called with `--prune` as ITS first argument that sources the file would start a prune). None loses a file.

Survivors by verdict:
- EQUIVALENT, another line does the same: open_root's normpath, `/` and newline clauses (descend refuses the parts, or the marker does); r_shape's `'/' in c.name` (dead: the name is what follows the last slash); age rule skipping dot names (r_shape refuses them) and `scratch` (the tool's own open descriptor puts
  it "in use"); same()'s kind and device; a worktree registered at the folder itself and a `.git` link (the other half of r_worktree; tried); GIT_* stripping (without it everything is kept; tried); facts key n/ino/units/problem (a change moves the ctime or judge says it); one of the two `pending/*` reads (the second is there for a race);
  hold's two comparisons, each alone (both off is caught); the early stop of the scan; move of a vanished entry; a list that is junk (OSError is caught above).
- keeps MORE when dropped, so no guard: `not stays` for pointers, the reports exception in r_done, a pointer to inside, the report found under memfn/docs, `.git` file with a missing target.
- A GUARD NOBODY WOULD MISS, small: "we are root"; marker owned by us, a regular file, O_EXCL; scratch/ ours and on the same device; `objects`, or a repository in scratch/ itself; mount exactly at the root, octal names; "replaced while we looked"; the unreadable directory by errno; `.git` with objects but no HEAD; O_NOFOLLOW and O_EXCL of the list;
  `(deleted)` paths; a review no longer on main; suffixes -design/-arch/-both/-pages on the crit- name; a cited path with `..`, `//` or a dot file; 500 commits and the author count in made_by_a_test; mgr as a file; holding area on another disk; the run-name pattern; a foreign file in a run at tidy; `--count` without `--apply`; `allow_abbrev`.
**Planted faults, right reason?** I read the red line of all 75 (`checks/faults.txt`): 74 are red by the named guard's own assertion or by the harness's fence ("THE TOOL WENT FOR", 22 and 31, fair).
One is red by a crash: 15 (MAXDEPTH; `'too deep' in None`, harmless). Fault 17 deletes "not ours" AND "root" together and so hides that "root" is untested. The runner counts ANY exception as caught, so a case that is red by itself (checks-1) makes all its faults pass:
`--fault` should first want the same case green without the fault, or the message to hold a given word.

### checks-7 (the tests and the REAL root): safe by construction as far as I could see, with two loose ends
Yes, all of them write to the real /var/tmp/pcrec-<user>/scratch (sptest.*, sptmpdir.*) and `roots` makes sptest_outside.* directly in the root. In scratchprune_cases.py the fence in Box.run stops any open_root outside the case's own directory, planted faults included (faults 22 and 31 show it works).
tmpdir.sh.test has NO such fence: it runs the tool as a separate process with the clock 5 days on, against roots `/`, `//`, `.`; only the tool's own refusals stand between. Its "empty root" run would mean the real root if the default ever took an empty value (fault 31's edit), though with the true clock, which is what the queue does anyway. Fix: `later.py` refuses a PCREC_TMPDIR that is not under $R, one line.
A killed run (outer timeout 600 s) leaves its directories, some with mode 0 or a socket: neither rule ever takes those, and every queue job start then says "1 entries kept". Nothing cleans them but wipe.py by hand.

### checks-8 (size, (b)): the tool is not fat; about 15 to 25 lines can go without losing a guard
Tool 987 lines, of which main 87, World 118, scan 77, remove 50. Test 1122, of which the FAULTS table 82, `roots` 77, `not_ours` 51. What can go:
- hold() scans each folder twice more (:451 `look`, :455 `look` with the list), and compares twice (:453, :456). Write the list first, take facts, processes and queue then, judge once, compare once, move. 4 lines and a third of the walking go, and the last look at processes comes nearer to the move. Each comparison alone is unneeded (above).
- `--runs` (5 lines): the dry run prints the held runs too. Keep only if two minutes of dry run is too long to wait for a run's name.
- dead clauses: r_shape `'/'`, open_root's three (1 line each at most, and fault 18 only ever tests the first).
- the partial move (what documents cite stays, the rest goes): `stay`/`above`/`units` in scan, several units per list, PART, about 25 lines and the hardest states of undo. The simpler rule "a folder with a cited file stays whole" would still obey D226. Its price today: 22 folders, about 58 of the 297 GB. I would keep the code; the manager may weigh it.
- made_by_a_test (15 lines + TESTERS): "any repository keeps" would cost 62 GB today (10 folders). Keep.
Duplicated: the /proc walk of held() and wtprune's busy(); QUIET_MIN=120 (scratchprune:28) and wtprune's `quiet_default=120`, which branchprune already reads instead of copying.
Missing that a simpler shape gives: nothing found.

## PROBED-AND-HELD

- 75 of 75 planted faults caught, reasons read one by one; 40 further mutants caught (among them: ctime ignored for all held files, the rename not taken back, judge skipped at the act, tidy on a run that still holds, a purge error not counted, `cited` patterns, queue wildcard, junk repository).
- 17 new cases of my own on the unchanged subject: all green (two runs held and one purged or undone, `--purge --now`, a held file written to, queue change at the act, `.incoming`, dead worktree link, `.git` link, GIT_DIR set, failing scandir).
- tmpdir.sh.test 26 of 26, wtprune.test 80 of 80 in the box.
- The real scratch root was read only (`find` for .git under the REMOVE folders, `ls`); every run of the tool was in the box, except `--help` of the export.

## End
CRITIC COMPLETE
