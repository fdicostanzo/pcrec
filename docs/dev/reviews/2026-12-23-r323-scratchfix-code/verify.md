# verify: r323 scratchfix (by the coordinator, inline)

All in `R/kit/box verify`, a sandbox of its own. The critic's drivers a1.py, full.py, w1.sh, w8.sh run again on SUBJECT; outputs verify/a1.out, verify/w1.out.

| finding | verdict | what I saw |
|---|---|---|
| ADVERSARY-1 | HOLDS | "HELD scratch/mgr"; mgr GONE; a day later held [] |
| ADVERSARY-2 | HOLDS | "purged ...: 5 entries deleted, 0 stay held" with the name on two keep lists and a citation on main |
| ADVERSARY-3 | HOLDS | `--apply --dir junk`: REMOVED bystander, REMOVED junk |
| ADVERSARY-4 | HOLDS | "STAYS zqa/run: in use"; 2 entries of the same folder deleted. 24 of 222 REMOVE rows are split folders |
| ADVERSARY-5 | HOLDS | Permission denied, "saved to", REMOVED; the file does not exist |
| ADVERSARY-6 | HOLDS | 8 of 8 spellings REMOVE |
| ADVERSARY-7 | HOLDS | .git gone, late.log left; the printed command resolves to the main checkout, rc 1 |
| ADVERSARY-8 | HOLDS | second undo rc 0, runs [], 1 of 3 files there |
| ADVERSARY-9 | HOLDS (injected ENOSPC) | run kept? False, and the text points into it |
| ADVERSARY-10 | HOLDS | w8.sh: dangling commit |
| ADVERSARY-11 | HOLDS | REMOVED pinned |
| ADVERSARY-12 | HOLDS | REMOVE; 4 links on the real root seen (nod_pr, nod_tr, low_pr, low_tr) |
| ADVERSARY-13 | HOLDS | IndexError |
| ADVERSARY-14 | HOLDS as DOC | the critic's own output, w1.out part 7; not looked at again |
| JUDGEMENT-1 | HOLDS | six cites by grep, seven files on disk; box case (a2.py): a `%s` name leaves nothing in place |
| JUDGEMENT-2 | HOLDS | r284 line 3 names lane/k195fix, which is not merged and whose worktree stands |
| JUDGEMENT-3 | not verified | only that the folders exist and that keepbyte3_report.md is the one file on main that names them |
| JUDGEMENT-4 | HOLDS by reading | main() raises over the cap before purge_due(); 9,176 `reread.*` in the root at 20:45 |
| COORD-1 | CONFIRMED (list edited) | device number + 1 in a list: undo rc 1, "changed since the list" |

## Prototype of the small fixes
`R/verify/vartmp/fix2/scripts/scratchprune` (first try: fix/, diff verify/proto.diff). About 45 changed lines, for ADVERSARY-1, 2 (keep list only), 4, 6, 9 and JUDGEMENT-1.
Each repro turned: mgr/zqkeep and mgr/other stay; the held folder with a new keep line stays held and says how to get it back; neither unit is purged; eight odd spellings keep everything, the first bad line named;
the full-disk undo keeps the run; the `%s` file stays in place. The tool's own test: 39 cases, 0 failed; 136 of 139 faults caught, the other three only no longer find their line to plant.
Two things learned: walking mgr's children in the age rule breaks case `age`, which wants mgr/ judged whole; leaving `scratch/mgr` out of the age rule breaks nothing (the plain run already covers the children).
For ADVERSARY-8 the critic's fix is not enough by itself: with the names noted first, the second undo keeps the run but still says "0 back, 0 still held" and exits 0. It must also count the `missing` lines already noted.
Citations in the purge (the other half of ADVERSARY-2) are not a few lines: `cited()` drops names that do not exist at the old place. The names must be compared with the held list.

VERIFY COMPLETE
