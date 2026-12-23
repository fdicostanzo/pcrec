# r303 — classfold (code), one critic

Subject: lane/classfold 8df7cd730; BASE 56836f8f3. Merged tree: a scratch merge
with main 9975e90a7, main's side taken in the five conflicting pin/doc files
(cloud_mech_shards.tsv, d3_census.tsv, d3_floor.tsv, tests/resource/CLAUDE.md,
run_rxtsource_tests.sh). src/ merges without conflict. Four builds compared:
base, subject, main, merged. Trees and probes: this directory (`probe/`,
plants `p_*`, sabotage rows `s_*`).

Verdict: no wrong answer, no crash, and no family found that got slower or
larger. One place where emitted bytes do move (FOLD-1). The new tests do not
see three wrong versions of the new code, two of which give wrong answers
(FOLD-2, FOLD-3).

## Findings

### FOLD-1 (identity; low) — emitted bytes CAN move, at the work bound. FIX-NOW (wording) or PLAN (charge)
`anf_same_at` charges the intervals it compares when the head's class was
widened in this pass; the old code compared two records and charged nothing. So
one list has a higher work total and can cross `PCREC_MAX_ALTNF_WORK` where it
did not. Repro: `probe/b3.py` (about 230,000 characters: 200 one-position
classes of 1,000+ intervals, then blockers up to the bound, then `xya|xyb`).
Totals of the family alone: 3,942 (base), 4,330 (subject). At nb=994 base stops
at 1,002,278 and subject at 1,002,861, and the artifacts differ: 8,004,694 and
8,036,510 bytes. main against merged differs the same way. Answers were not
run for this pair; past the bound a list is only left as written.
The charge itself looks right (it is a real read). What is wrong is the claim
"No emitted byte moves" in K211, and two lists of what is charged that do not
name this read: altnf.c's header (CHARGED AS READS) and the
`PCREC_MAX_ALTNF_WORK` row of limits.def.
Proposed: FIX-NOW, words only: "but for a list within a fraction of a percent
of the work bound", and the read added to both lists.

### FOLD-2 (check; a wrong-answer plant is unseen) — nothing tests a class that grows again in a LATER merge. FIX-NOW
Plant `nonull`: drop `g->node = NULL;` in `anf_publish`. A list that merges
again after rule P or S then takes the published growth for its own, grows the
published list in place and never gives the node the result. Wrong answer:
`yzs|y[aes]s|y(?:[azes][az])|y[azes]e` on `yaa`: base and python `re` match
0..3, the plant does not match.
Not seen by: altnf_rules.rxt and altcls.rxt (0 failures), run_altdiff.sh
(clean), and an emitted-byte sweep of all 1,621 distinct corpus `pattern` lines
that hold a `|`, byte and utf8, VM (0 differ). My targeted pool sees it in 257
of 2,500 lists. The resource section was not run on this plant.
Proposed: that pattern in altnf_rules.rxt with `yaa`, and a sabotage row.

### FOLD-3 (check; a wrong-answer plant is unseen) — the last joins of `anf_alt_head` are untested. FIX-NOW
Plant `headtail`: drop the final `while (top) ...` loop, so an alternation whose
branch count is not a power of two loses the head of its later branches, and a
fold passes a branch it must not. Wrong answer: `aa|bb|(?:b|a|b)?b|ab|ba` on
`ba`: base and `re` 0..1, plant 0..2.
Not seen by the same rxt files, altdiff and corpus sweep. S5028's witness
does not see it either: headjoin 18,240 against 21,968, inside its bounds
2,000 to 44,000. (Plant `headswap`, no join at all, moves no corpus byte but
falls under that floor: 20.)
Proposed: that pattern in altnf_rules.rxt with `ba`, and a sabotage row.

### FOLD-4 (check; bytes only) — two more unseen versions. PLAN
- `initbranches`: `anf_grow` does not carry the branch count of the class it
  starts from. Emitted bytes move (27 of 2,500 targeted lists). Shortest
  witness: `2yd|4yd|[13]xa|[246]ya|[246]y[ce]|[13]x[ce]|1xb|[24]yg|3xb`, VM.
- `sameptr`: `anf_same_at` compares records only, so a duplicate of a class
  widened in this pass is folded, not dropped. 2 of 2,500 random lists move; no
  answer moved in the one I ran.
Neither is seen by the rxt files, altdiff or the corpus sweep; `sameptr` also
passes the section 1g assertions I recomputed (letters, heads). Cheap to add
with FOLD-2's block.

### FOLD-5 (doc) — section 1g's comment says 3 N for `letters`; it measures 2 N. DOC
`classeq` for 4,000 letters is 8,000, which is exactly the floor the check asks
for (`2 * 4000`). The comment's "hashed and confirmed ... 3 N" is not what
happens: a new record is not confirmed. A floor that equals the measured value
fails on any saving. Proposed: correct the comment, lower the floor to N.

### FOLD-6 (memory, note) — `anf_alt_head` takes a 32-entry array (1,280 bytes) for every alternation it reads. NOTED
From the scope's arena, two branches or 2,000. No effect at the peak in the
families run: 2,000 blockers each holding three small alternations, 222 MB in
base and subject, 118 MB in main and merged. Sizing it to the branch count
would remove the question.

## Probed and held

Identity (exit status, stdout, message compared):
| pool | pairs | cases | differ | plants the pool sees |
|---|---|---|---|---|
| random mix: blockers, captures, caseless, negated, empty and repeated branches, 1- to 4-byte letters, groups, lookarounds, repeats | base:subject and main:merged | 9,000 (8,709 compile) | 0 | nosum, sameptr, samecount, nobranches, headswap, headtail; NOT S5024, S5025, nonull, initbranches, nocharge |
| rectangles split over two or three middle letters (aliasing) | base:subject 7,500; main:merged 5,000 | 12,500 | 0 | S5025, nonull (shortest witness 36 characters), initbranches |
| perturbed K211 witnesses | base:subject 5,000; main:merged 5,000 | 10,000 | 0 | S5024 (644 of 5,000), S5025 (796), initbranches (40) |
| page-shaped wide classes, 1 to 130 intervals, tune -2 to 2 | base:subject 3,000; main:merged 3,000 | 6,000 | 0 | weak: nojoin 1 of 500, fulltwice 0 of 500 |
| corpus lines with a `\|`, VM, byte and utf8 | base:subject | 1,621 | 0 | nosum, nobranches |

ALIASING, by reading: who holds a growing list. (a) Its own record, retired
before the list changes (S5024). (b) A record of another position with the same
set: `c->grow` names the last comer, so an earlier one copies, and `c->iv` is a
list whose growth has ended (S5025). (c) The node, given its list at publish
only; `anf_passes`, the one reader of a mergeable branch's intervals during a
merge, now reads the record. (d) Later merges: cut by `g->node = NULL`
(FOLD-2). No fifth holder found. main's new builder normalises after every add,
so reading `g->set.iv` between folds is safe on the merged tree.

Allocation failure: the k-th malloc/realloc made to fail, every k, four
patterns (600 letters; the S5024 witness; a 150-branch head; four large
classes), subject and merged: every one exits 1 with the out-of-memory
diagnostic. No crash.

Cost, `instructions:u` in millions / peak MB (`probe/fam.py`; the figures
include about 35 M of the `env`/`time` wrapper):
| family | n | base | subject | main | merged |
|---|---|---|---|---|---|
| one fold, ascending | 4,000 | 86,819 / 183 | 693 / 11 | 866 / 104 | 627 / 11 |
| | 8,000 | 687,003 / 715 | 1,496 / 17 | 1,891 / 374 | 1,239 / 17 |
| | 16,000 | over 110 s | 3,489 / 28 | 4,456 / 1,408 | 2,463 / 28 |
| one fold, descending | 16,000 | over 110 s | 2,514 / 28 | 4,507 / 1,408 | 2,515 / 28 |
| many small folds | 4,000 | 202 / 14 | 201 / 13 | 200 / 14 | 199 / 13 |
| fold, blocker, fold | 2,000 | 3,955 / 119 | 3,170 / 111 | 1,364 / 89 | 1,327 / 85 |
| small alternations as blockers | 2,000 | 3,365 / 86 | 3,362 / 83 | 1,309 / 63 | 1,307 / 60 |
| one large blocker head | 2,000 | 16,095 / 227 | 5,308 / 185 | 1,751 / 178 | 1,510 / 136 |
| distinct `[\p{L}c]` | 120 | 57,670 / 140 | 29,187 / 134 | 34,772 / 138 | 6,302 / 133 |
| distinct 200-interval classes | 200 | 41,470 / 80 | 21,603 / 80 | 24,222 / 81 | 4,355 / 80 |
| `\pL*x` repeated | 2,000 | 434,386 / 2,984 | 433,801 / 2,895 | 61,931 / 3,020 | 61,553 / 2,936 |
| random grid of folds | 80 | 264 / 18 | 263 / 18 | 151 / 12 | 150 / 12 |
Merged, one fold, millions of cycles at 16,000 / 32,000 / 64,000 (a `memmove`
hides from the instruction count): ascending 569 / 1,107 / 2,164, descending
573 / 1,259 / 2,877. The tail move starts to show at 64,000 and is small.
Each family was run at n, 2n, 4n (less the runs that hit the limit); subject and merged grow about x2 per
doubling. Artifacts are the same bytes in each pair wherever both compile.

Bounds: a fold is a search plus a move of the list's tail (uncharged, so
quadratic in bytes moved for a descending list); a pass hashes each class it
widened once; `anf_same_at` reads at most the later branch's own list for each
head it meets, and is charged; `anf_alt_head` is n log n; the page walk is 64
steps an interval, plus at most 128 slots walked past in a probe if masks are
chosen to collide (not attacked); `vm_cls_reads` is one search of the body.

Small patterns (instructions, ten patterns, `a|b` to `[\x{100}\x{9000}]`):
within 0.04% of base, and merged within 0.04% of main. `\pL`: 482 M base, 245 M
subject, 297 M main, 60 M merged.

Sabotage rows: all twelve anchors apply once on the subject and on the merged
tree, and all twelve plants build.
| row | seen, and for its stated reason |
|---|---|
| S5022 | 1,555 MB at 16,000 letters, ceiling 128 (clean: 27) |
| S5023 | classeq 8,005,999, ceiling 16,000 |
| S5024, S5025 | 2 cases and 1 case of altnf_rules/altcls fail |
| S5026, S5027 | clskit 3,128,927 and 1,530,172, ceiling 384,000 (clean: 166,109) |
| S5028 | headjoin 2,000,999, ceiling 44,000 (clean: 21,968) |
| S66, S4935, S4937 | 38, 4 and 2 cases fail |
| S4853, S4983 | build only; their resource witnesses were NOT run |
The resource rows were judged by recomputing section 1g/1h's assertions
(`probe/trace.py`), not by running the script.

clskit plants nofull, fulltwice, nozero, nojoin, maskfinal: each fails one check
of run_clskit_tests.sh; the subject passes its 5. (My plant `stale` changes
nothing, so it says nothing.)

`nocharge` (`anf_same_at` not charged) is unseen by every pool; it is a cost
guard with no witness. Its reads stay small beside the list's text in every
family I ran. NOTED.

## Not reached
- The full resource, mech and codegen suites on the subject or merged tree.
- libpcre2 as oracle: identity to base stood in for it; the two wrong-answer
  witnesses were checked with python `re`.
- Hash collisions chosen on purpose against `page_slot`.
- The base and main builds on one fold of 32,000 (stopped by hand after 5 min;
  base alone had not ended).

## By id
FOLD-1 FIX-NOW (words) | FOLD-2 FIX-NOW | FOLD-3 FIX-NOW | FOLD-4 PLAN |
FOLD-5 DOC | FOLD-6 NOTED

## Rulings (main, 2026-12-22)

As proposed. The fixes go on lane/landstack3, in one lane with r302's and r304's.

- FOLD-1: FIX-NOW, words only: the charge stays (the work is real and the budget exists to see it); K211's entry, altnf.c's header and limits.def say that a list which ends at the work limit can keep less.
- FOLD-2, FOLD-3: FIX-NOW: each witness goes into tests/altcls with its answers from python `re` and libpcre2, and gets a sabotage row.
- FOLD-4: the two versions move bytes only: a cell each if one line in an existing list does it, else PLAN.
- FOLD-5: DOC, with the fix. FOLD-6: NOTED.
- Not reached, settled elsewhere: S4853 and S4983 are DETECTED in the cloud (run 51202689405, all twelve rows GREEN).
