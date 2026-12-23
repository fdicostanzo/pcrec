# Lane toolrowsfix2: the deleting scripts, simpler rules after review r288 (2026-12-22)

## Summary

The table of docs/dev/reviews/2026-12-22-r288-toolrowsfix-code.md is carried out in two commits (cbd41adba tmpdir.sh, bfa49cdb5 cloudrun), and main is merged in. The temp prune now looks once at each entry and changes nothing in it before the verdict. Both scripts are shorter: tmpdir.sh 110 lines before and 101 after, cloudrun 244 and 243. One finding, r288-2, is documented and not fixed, by the ruling's second branch: a process of ours that hides its /proc entry is still not seen. Nothing ran against the real temp root, origin or the real ledger.

## Finding by finding

| id | result |
|---|---|
| r288-1 | FIXED by removing the list file. find writes into a pipe, so a full disk or a file size limit cannot cut it. `/proc/self/cwd` is named last and its line is the proof that the list reached its end. find's bare exit status cannot count: a process that ends during the look makes it 1 (measured on this box, most looks). Its error lines are read instead: "no such file", "no such process" and "permission denied" are normal, any other error keeps the entry. |
| r288-2 | DOCUMENTED, header "NOT SEEN". The review expected `(sd-pam)` to be the only such process. `systemd --user` is a second one: its fd directory passes a read test, but its links are refused because it holds a capability. So "any unreadable process keeps everything" would keep everything on this box. The critic's drill still deletes the entry held by a non-dumpable process. |
| r288-3 | FIXED. ctime, one look. An entry with an unreadable directory is kept and said; a readable one is judged, then opened, then removed. |
| r288-4 | FIXED. An entry with a socket file is kept and said, a dead socket included. |
| r288-5 | FIXED. awk prints `free`, `used` or `blind`; no word also keeps. |
| r288-6 | FIXED. A newline in the physical root's name is refused with a line on stderr. |
| r288-7 | FIXED. No answer from cloud_infra.py gives `NONE - infra-unreadable -`, and the branch is kept. |
| r288-8 | FIXED. Only a delete git reported is recorded; a branch the remote does not have is counted as "not on REMOTE (not recorded)". |
| r288-9 | FIXED by flags: `--one-file-system`, and `--preserve-root=all` for an entry that is itself a mount. Not tried on a real mount; the test checks that the flags are passed. |
| r288-10 | NOTED, unchanged. |
| tests | One case each: `/`, `//` and `/var/..`; INFRA-RERUN kept; dry run records nothing; newest ledger row. |

Behaviour to know about:

- A tree that holds an unreadable directory, or a leftover socket, is now never pruned. The stderr line counts it at each job start until someone removes it.
- queuewatch now stays silent about a failed cloud run while the infrastructure question gets no answer, and asks again at its next look. Before, it reported RED at once.
- A cloud branch deleted by hand stays in the ledger as waiting, for good. If such branches are the only ones waiting and the remote has no cloud/ branch, `--prune` exits 1 each time. The refusal of an empty listing (r285 TOOL-3) was kept as ruled; since nothing is recorded any more, it now only guards the message and could go.
- Also not seen, before and now: a file that a process has mapped but no longer holds open.

## Checks run

- `tmpdir.sh.test` 73/0; the script at 7e7b76a87 fails 14 of them. `cloudrun.test` 75/0; the old script fails 6.
- Old cases changed, because the rulings changed the behaviour: the old read-only tree no longer has an unreadable directory in it; the two unreadable young trees are now said; the blind cases use read-only trees; the case "already gone is recorded" is removed, and the whole-name case expects a count and no record.
- No test can set ctime back, so most prune cases run with a `find` that reads mtime. The copied tree, the unpacked tree and `--prune 0` use the real one.
- The critic's drills t.sh and c.sh, old against new: every deletion of r288 is gone except the non-dumpable process. c.sh leaves its failing API on, so its wrong-remote part says nothing about the new script; the case in cloudrun.test does.
- Removals, 34 in tmpdir.sh and 16 in cloudrun: all caught but two. `-xdev` on the chmod needs a real mount. The `[deleted]` text in the report pattern is near-equivalent (r288 says so: a refused ref starts with `!`). The "proof named first" removal was first planted wrongly (a syntax error); planted again, the cut list catches it.
- 400 looks at an idle entry on the live box at load 10 to 12: 400 times `free`, about 30 ms each.
- `cloud_slow.test` 30/0, `queuewatch_ci.test` 5/0, `gestalt.test` 118/0, `queuewatch_infra.test` 10/0 and `queuewatch_cloud.test` 7/0. The last one went red on the r288-7 change: its fake `gh` did not answer the infrastructure question, so the failed run had no verdict. The fake now answers.
- Cloud population, plan, doc, spec-history and claudemd-size lints green on the merged tree. `summary_lint --drift` names checkers_lookaround.md and search_kit.md: not caused here, not touched.

## STATE AT HANDOFF

Rulings file: empty at the last read. The cancelled batch toolrowsfix-b202612220945183044309 is replaced by the jobs below.
OWED: toolrowsfix2-b202612221010243934337.build toolrowsfix2-b202612221010243934337.strict toolrowsfix2-b202612221010243934337.codegen toolrowsfix2-b202612221010243934337.sweeptest
Each waits for the one before it; read with `scripts/boxqueue state KEY`. They run in this worktree, so it must stay as it is until they end.
