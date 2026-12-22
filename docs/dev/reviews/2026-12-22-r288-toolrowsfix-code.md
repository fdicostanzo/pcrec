# r288 toolrowsfix (code, one critic): the two deleting scripts, third look

Subject: lane/toolrows 7e7b76a87 against main 0bf653439; critic opus, blind to r285 and the lane's reports, 2026-12-22. Question: can `pcrec_tmp_prune` (scripts/tmpdir.sh) or `cloudrun --prune` still delete something they should keep? Every finding marked CONFIRMED was drilled in the critic's own fresh root or local bare repository.

## Findings and rulings (manager)

**NOT landed. Fix lane toolrowsfix2 on the same branch.** This is the third round on these guards, so the rulings below remove causes instead of adding guards.

| id | finding | severity | ruling |
|---|---|---|---|
| r288-1 | the list of open files proves its sight by its FIRST line, so a list cut short (full disk, file limit, killed `find`) reads as complete; a held entry was deleted | medium | FIX-NOW: the proof stands last and `find`'s and the shell's write status count |
| r288-2 | our own process with an unreadable /proc entry is not seen | low | FIX-NOW: any process of this user that cannot be read, other than the session's `(sd-pam)`, keeps everything; or, if that keeps everything on this box, state it in the header as not seen |
| r288-3 | "recent" reads mtime only; a tree just made by `cp -a` or `tar -x` was deleted | medium | FIX-NOW: ctime. The chmod of directories moves ctime, so it goes AFTER the verdict: an entry whose directories cannot be read is kept, one that is readable is judged once, then opened and removed |
| r288-4 | a live listening unix socket is not seen | low-medium | FIX-NOW: an entry holding a socket file is kept |
| r288-5 | awk's exit 1 means "none has it", and is also a failure status | low | FIX-NOW: a printed word, not a status |
| r288-6 | a root name ending in a newline prunes its sibling (new in this change) | low | FIX-NOW: a root whose name holds a newline is refused |
| r288-7 | when the "was it infrastructure?" question fails, the run stays RED and its branch is deleted; no test sees it | medium | FIX-NOW: no answer is no verdict, and a branch with no verdict is kept |
| r288-8 | "already gone" is recorded from a wrong remote that has one cloud/ branch (new in this change) | medium | FIX-NOW: only a delete that git reported is recorded. A branch that is already gone is counted in the message and not recorded |
| r288-9 | `rm -rf` crosses mounts | low, suspected | FIX-NOW if one flag does it (`--one-file-system`, GNU rm); the Mac prunes nothing |
| r288-10 | time gap between the last look and the delete | low, suspected | NOTED: inherent, and the entry is days old |
| tests | removals no test catches: the `/` case (`//`, `/var/..`), INFRA-RERUN kept, dry-run records nothing, newest ledger row | | FIX-NOW, one case each |

r288-1 to -5 and -7 are in base too; -6 and -8 are new in the branch.

Held: 16 entry shapes in the temp prune (odd names, links in and out, wrong day counts), INFRA-RERUN kept while the API answers, a reused branch name kept. Both test files are green unmutated.

Findings file: `$PCREC_TMPDIR/scratch/crit-toolrowsfix/findings.md`, drills beside it.

## Rulings

As in the table. After the fix the manager reads the diff and re-runs the drills; no fourth round unless a new deleting path appears.
