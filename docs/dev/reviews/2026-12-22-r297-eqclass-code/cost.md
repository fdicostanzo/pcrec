# cost

## Findings

### COST-1 (CONFIRMED, first note; figures extended below) speed + doc: two branches a FOLD made equal are compared whole at every position, so the "2 log2 m" bound is false
src/opt/altnf.c header EQUAL CLASSES; anf_merge_pass (confirm then `break` on a refused reach); anf_drop_dups runs only before the sweeps.
Pattern of 4 branches, q = `q` repeated w: `qx|qy|q*|q[xy]`. x and y fold to `[xy]`; the last branch now EQUALS the first, `q*` refuses the move, and
nothing drops it. Equal branches have a partner at all w positions, not at log2 m.
`kit/pc.sh stat-subject dupW.rxt out.c -e utf8 --engine=vm --max-emit-*`: w 5,000/10,000/20,000: positions 50.0 M/200 M/800 M (x4 per doubling),
compares 10,003/20,003/40,003, work 10,116/20,223/40,438, cpu 0.037/0.119/0.471 s. BASE: same counts, 0.178/0.723/2.767 s.
Control `q[xz]` for `q[xy]` (never equal), w=20,000: 60,003 positions.

COST-1 continued. The limit does not bound it in useful time. A cascade of 400 (`gen.py plain 400`) in front keeps the sweeps coming, and the equal
pair keeps its width in every one (`met` stays true). stat-subject, first merge call:
| pattern | bytes | work | compares | positions | SUBJECT cpu | BASE cpu |
|---|---|---|---|---|---|---|
| w 2,000, cascade 100 | 7,606 | 103,178 | 102,151 | 204 M | 0.157 | 0.743 |
| w 4,000, cascade 200 | 15,206 | 408,324 | 404,301 | 1.62 G | 1.13 | 5.73 |
| w 8,000, cascade 400 | 30,406 | 1,000,313 (spent) | 990,134 | 7.92 G | 4.2 | 27.5 |
| w 20,000, cascade 400 | 66,406 | 1,000,609 (spent) | 990,202 | 19.8 G | 13.3 | 68.8 |
| w 100,000, cascade 400 | about 306 KB | 1,000,769 (spent) | 990,117 | 99.0 G | 68.9 | not run |
Doubling both sizes is x8 in positions until the limit, then linear in w. The w 20,000 row also runs with only `-e utf8` (DEFAULT engine and limits): 15.3 s in the call,
22.9 s in all, rc 0. Control with `[xz]` (w 8,000, cascade 400): 1.6 M positions, work 16,751, 0.025 s. So BASE is the same in counts and about 5 times worse in
seconds; not a regression, but K203's "so the limit bounds it" fails: about 20,000 (w) positions per unit here, where the sentence allows 512 x 2 log2 m.
Each comparison is followed by the refused reach, which costs ONE unit whatever w is. K198's "one call that spends the limit takes 2.5 to 7.5 s" fails too.
It also spends the whole limit on two branches, so the cascade beside them is left unmerged (404 -> 304 branches; 404 -> 3 with the fix).
Where the sentence breaks: "of m different branches". The drop of duplicates runs once per merge, before the sweeps; folds make new ones after it.
Fix, tried: in anf_merge_pass after `m->met = true`, `if (b[h].cl[p] == b[j].cl[p]) { into = h; break; }`: the header's own DUPLICATES rule (dead whatever
lies between), now one pointer test. w 20,000: 13.3 s -> 0.001 s, work 832, positions 40,800. It removes branches BASE keeps, so emitted C can move for such lists:
NOT checked on the corpus or for abi. Effort: small. Severity: speed (built patterns only) + doc. Class: a duplicate made after the only place that drops them.

### COST-2 (CONFIRMED) doc: "one pass makes at most two per branch" is false; it is one per head the branch passes
altnf.c EQUAL CLASSES; the `for (h = *slot; ...)` walk in anf_merge_pass. k heads `ci` + 50 `q` (i = 0..k-1), after each a blocker `[ci ci+1]p*` that refuses the next head
but not the later branches; then 100 branches `dj` + 50 `q` disjoint from all blockers. compares for k = 10/20/40: 1,018 / 2,038 / 4,078, i.e. k for each of the 100.
(BASE: same counts.) Harmless in cost: such a branch folds and dies, and its reach walks charge more than the comparisons (work 31,167 / 122,331 / 484,658, x4 per doubling;
0.002 s at k = 40). A branch that SURVIVES a pass makes at most one confirmed comparison that is refused at once. Fix: say that instead. Effort: trivial.

### COST-3 (CONFIRMED) low, speed: classes built for one bucket now spend the merge's limit before any branch is read
altnf.c anf_cls_of. N distinct ranges `[a-b]` whose `anf_slot` is one bucket at the final table size (found by enumeration in about a second, bucket3.c in w.Yb1u/),
all in ONE branch, beside a second branch. The walk is N*N/2 and is charged: work 15,629 / 62,500 / 249,992 for N = 4,000 / 8,000 / 16,000, 999,979 at 32,000 (BASE: 11).
Whole-compile cpu at 32,000: 10.0 to 11.3 s against BASE 9.4 to 9.9 s, so the time is bounded as said. The effect is the budget: at 33,000 the merge gives up.
K203's "the merge's charges did not move ... in every call compared" holds for calls without built classes. NOTE for readers of the kit: ANFSTAT's cpu and lookup_past start
AFTER the classes enter, so they show 0 here; only `work` shows it. Fix: none needed, or name it under GIVES UP EARLIER in K198.
At N = 33,000 (363 KB, size limits lifted, `...|xa|xb|xc|xd`): SUBJECT work 1,000,041 and 5 -> 5 branches; BASE work 11 and 5 -> 2. Both are then refused by the size limit.

## PROBED-AND-HELD
Bounds read from the code (T = positions in the list, I = its intervals, m branches of width w):
- anf_cls_of: hash n, confirm n, both once per class entry or fold; walk <= records in the bucket, charged past 8 (1/512). `past` is charged AFTER the walk, so one lookup can
  overrun by at most the call's own records and intervals: linear in the pattern, no long step. Past the limit: no walk, one record per element (32 bytes).
- anf_cls_grow: doubling, total <= 2 x records. anf_key_diff: <= w. anf_key_confirm: a mismatch is charged 1 + d; a match is not (COST-1).
- chain walks in anf_merge_pass / anf_drop_dups: <= branches read so far, charged after each chain. anf_drop_dups: a match kills its branch, so <= T a merge.
- "log2 m of its positions on average" holds for DIFFERENT branches: at position p a branch with a partner sits in a group of at least 2, so the entropy of p given the
  rest is at least the fraction with a partner; those entropies sum to at most log2 m. Argued, not measured. The premise "different" is what fails (COST-1).
- "read twice": two reads per class entry or fold in anf_cls_of; a nested concatenation opened by anf_seq_part is read once per nesting level it leaves. By reading only.
- "of m different branches" with no fold-made duplicate: 60,003 positions at w 20,000, 1.6 M with a cascade of 400.

Constants (instructions:u of the whole compile, peak RSS KB; BASE / SUBJECT; one run each, `-e utf8`; VM = `--engine=vm`, size limits lifted except on the first row):
| pattern | engine | instructions | ratio | peak KB |
|---|---|---|---|---|
| 12 words (day and month names) | default | 125.33 M / 125.31 M | 1.000 | 7,984 / 7,948 |
| same | VM | 30.77 M / 30.78 M | 1.0003 | 7,964 / 8,028 |
| `[\p{L}_][\p{L}\p{N}_]*\s*=\s*[^\p{P}\p{S}]+` | default | 7.899 G / 7.902 G | 1.0003 | 24,388 / 24,044 |
| same | VM | 1.3413 G / 1.3422 G | 1.0007 | 8,884 / 8,744 |
| `\p{L}+\p{Nd}` x 20 | default | 69.684 G / 69.696 G | 1.0002 | 95,476 / 94,652 |
| same | VM | 4.987 G / 4.993 G | 1.0013 | 27,004 / 26,496 |
| 4,000 random words, sorted (refused by both) | default | 23.038 G / 23.047 G | 1.0004 | 149,448 / 149,124 |
| same, shuffled (refused by both) | default | 103.400 G / 103.407 G | 1.0001 | 148,916 / 148,980 |
| same, shuffled | VM | 7.671 G / 7.674 G | 1.0003 | 145,208 / 144,712 |
| 10,000 branches of 3, 30,000 distinct classes (refused by both) | VM | 122.934 G / 122.953 G | 1.0002 | 290,068 / 289,612 |
Also `GET|POST` 1.00003 and `ab+c` 1.0000. No everyday pattern found where the table, scope or arena shows. K203's "x1.0000 to x1.0003" is for the corpus; the dearest here is x1.0013.

## End
CRITIC COMPLETE
