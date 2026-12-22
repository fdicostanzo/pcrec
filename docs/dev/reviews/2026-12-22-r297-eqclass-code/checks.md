# checks

## Findings

### CHECKS-1 CONFIRMED, maintenance, effort small: the second collision block never tests a prefix
tests/altcls/altnf_rules.rxt, block "K203: nor one prefix (S4935)" (`[A]x|[B]y`, both one 64-bit hash). S4935's header says "or a prefix is factored out that the branches do not share".
Command: S4935 against subject, stamps of the block (`-e utf8 --features all`). Observed on S4935: `ALTCLS_MERGES 1, FACTORED 0`; on subject 0 and 0. The branches differ in one position (x/y), so rule M folds them and rule P is never asked. The block is red for M's reason, a second time.
Expected: a witness on which P compares the records. `[A]xq|[B]yr` is one: S4935 stamps `MERGES 0, FACTORED 1`, and against libpcre2 10.46 it misses `\xe6\x80\x80yr` (0,5) and invents `\xe5\xbf\x94yr`; subject agrees with libpcre2 on all four subjects tried.
Fix: end the branches `xq` and `yr` (or add that block). BASE: no such block.

### CHECKS-2 CONFIRMED, speed, effort small: `cube` passes K203 itself when the steps and the denominator rise together
tests/resource/run_resource_tests.sh:1605 (`steps -gt 3 * ivs`). `ivs` is counted by the code under test and has a floor but no ceiling.
Plant A (checks/pl/A.c): `anf_key_diff` compares `anf_cls_of(r, a->pos[i]) == anf_cls_of(r, b->pos[i])` instead of the stored records, a plausible edit ("ask for the record where it is needed").
Observed: cube 30 `n=32031737 steps=64063127`, cube 60 `n=63965177 steps=127930007`: ratio 2.0, the cell prints ok. Subject: n=43299 / steps=86251 and n=85539 / 170731. A reads 740 times what subject reads, four times what S4934 reads (16,080,470).
Harm, on K203's REPRO (32 branches of 120 `\p{L}` beside a cascade of 3,000, `-e utf8 --engine=vm`): 133.8 s of CPU against 63.9 for subject, single runs on a busy box.
Other checks on A: stair, mstair and widths inside CPU and memory, cascade 8000 and front60 4288 fold to 1. No answer or stamp can move. None of the checks run sees it.
Expected: red. Fix: compare `steps` with a constant from the pattern (3 * the intervals the text holds, about 44,000 at N=30), or bound `ivs` above too. BASE: no cell.

### CHECKS-3 CONFIRMED, maintenance, effort small: `cube`'s floor is met before the merge starts, so it cannot see "the witness stopped reaching the merge"
run_resource_tests.sh:1603. `ivs` is filled by `anf_seq_of` when the list enters (altnf.c:955), before `anf_list`. The floor 32*36*N is therefore met with no merge at all.
Command: cube 30 with `-fno-altcls-merge`. Observed: subject `n=43000 steps=85655`, floor 34,560: ok. S4934 with the same flag: the same `n=43000 steps=85655`: ok, so the defect the cell exists for is invisible once no pair is compared. cube 60 without the merge: `n=85240`, ok.
What could do this without a flag: a merge that gives up at once, a cascade that stops folding, blockers that make the pairs unmergeable. S4936, S4937 and plant F (the hash sum not renewed) all pass the cell too (43001/43002, 43000/85654, 43299/86400); other checks see those three.
The cell also ignores the compile's exit status: cube 60 is refused (rc 1, over 500,000 bytes) on subject, which is harmless since the record is printed first, but nothing says so.
Fix: trace the pairs compared (or positions stepped over) and put the floor on that. The kit's ANFSTAT shows 12,379 comparisons on cube 30. BASE: no cell.

### CHECKS-4 CONFIRMED, speed, effort small: a class table that never grows passes section 1g, and refuses a pattern that compiles today
altnf.c:283. Plant C: `if (!r->clscap) anf_cls_grow(r);`, so the table keeps 16 buckets.
Observed on C, all as the cells expect: stair 600, mstair 600, widths 60000 (0.6 s); cascade 8000 -> 1, wcascade 450 -> 30, clskey 2048 -> 1, front60 4288 -> 1, nokey 8000 -> 2; cube 30/60 the same numbers as subject.
Witness: cascade 28000 (size limits lifted): subject compiles in 4.3 s of CPU to one branch; C takes 12.8 s and is refused, "pattern too large".
Also as expected on C: rounds 200, front 7600 -> 1, dead 100000 -> 5, samekey 256 -> 1, lowkey 4096 -> 1, drag 16000 -> 2,048 left. Only stair 200 (FACTORED 65) was not run.
Fix: a line with many distinct classes (a longer cascade), or a count of records walked past in the trace with a ceiling; no sabotage row covers `anf_cls_grow`. BASE: no table.

### CHECKS-5 CONFIRMED, maintenance, effort small: nothing goes red when the class hash changes and the two collision blocks stop colliding
tests/altcls/altnf_rules.rxt last two blocks. Today they do collide: both classes hash to 0xe0a738de68d36437 (recomputed from altnf.c:223-231 in Python).
Plant H adds one line to the loop, `h ^= h >> 29;`. The classes then hash to 0xc7679db746fc1888 and 0xe39f85b689bc1c8f, and the blocks still pass, now as two ordinary alternations. All six greps of `altnf_hash_copy` still find their text in H, so that guard stays green too.
When that guard does go red (a changed constant), its message names lowkey, clskey and samekey only, in another suite; the .rxt blocks carry no pointer to it. The only thing that would notice is S4935 turning UNDETECTED in a mech run.
Fix: name the two blocks in the guard's message and the guard in the blocks' comment; better, have the guard check the behaviour (a traced count of hash matches with unequal lists must be above 0 on this pattern) and not the text. BASE: the text guard has the same hole for its three words.

### CHECKS-6 CONFIRMED gap, low harm, effort medium: no check sees the lookup charge
altnf.c:295. Plant B drops `anf_tick_reads(r, past)`. No row, cell or stamp names it (grep `ANF_LOOKUP_FREE` in tests finds only the constant's allowlist in limits_check.sh), and cube is unchanged on B.
The charge is real: 1,500 one-interval classes built to share a bucket (checks/slot.py) make subject charge 2,211 units, against 1500^2/2/512 = 2,197 for the walk.
Harm is small under default limits: about 41,000 such classes fit in 500,000 bytes, 8.4e8 steps, against 5.1e8 that the limit buys. A 36,000-class pattern cost B and subject the same CPU (45.6 and 46.4 s, nearly all outside the merge).
Fix: a sabotage row plus a stamped witness, or state in the header that the charge is untested. BASE: no lookup.

### CHECKS-7 CONFIRMED, doc, effort trivial: S4900 and its witness still say "hashes"
S4900's plant now deep-copies the records on a join. It is somebody's possible slip (a "defensive copy") and it keeps the class, a fold lost. But the id, the file name (`join-drops-hashes`) and the comment and pass text at run_altcls_tests.sh ("a joined branch keeps its elements' hashes") describe the old one. The slip nearer to the line, `b->cl` without `+ from` (plant D), is seen by the same witness. Fix: reword. BASE: the row was exact there.

## PROBED-AND-HELD

Rows, each witness run on the plant and on subject (subject passes all):
- S4934: cube 30 / 60 give 16,080,470 / 32,110,550 steps over 43,299 / 85,539 intervals: red on "over 3 each", as its header says.
- S4935: both collision blocks red. Block 1: `m "\xe6\x80\x80x"` fails. Block 2: `m "\xe6\x80\x80y"` fails and `n "\xe5\xbf\x94y"` matches. Class holds, but see CHECKS-1.
- S4936: `frank|fred|brad|bobby|janet` FACTORED 1 for 2; `(?:ab\b|ad\b)` 0/1 for 1/2; joinhash MERGES 0 for 1. Its header says "the stamps": right.
- S4937: altnf_rules.rxt moves on three patterns, and one has a wrong answer: `ab|a|ad|c`, `m "c" 0 1` fails (subjects were run for those three patterns only). No altcls stamp moves. Header right.
- S1880: `(?i)` beta: `\xce\x90` matches and `\xcf\x90` does not, exactly its header.
- S1889: `abc` (0,2) for (0,3), its header.
- S4813, S4814: stair / mstair 2,415 / 2,420 MB against a 320 MB ceiling, in under 3 s of CPU: red by memory, as stated.
- S4815: stair and mstair 19 s of CPU against 4: red by CPU, as stated.
- S4849: `abb` (0,3) for (0,2) and `abbcab` (0,3) for (0,6), its header.
- S4854: lowkey 4096 is refused, so "?" where 1 is expected: its header ("left unmerged").
- S4900: only joinhash moves (MERGES 0 for 1), of the ten altcls stamps tried.
Own plants that are seen:
- D (join copies records from the wrong position): the compiler dies on the joinhash pattern, so its stamp is missing: red.
- E (window's records not moved by `from`): dies on joinhash, and `frank|...` stamps FACTORED 6 for 2: red.
- F (a fold does not renew the hash sum): cascade 8000 is refused: red.
- G (early return leaves the scope open): `a|b` ends in "internal error: arena registry: a scope left open": red everywhere.
`cube` reads the right record: the first `classeq` line of 963 (N=30) and 1,923 (N=60) is the whole alternation; the rest are the lowering's, n=244 and like. A later record taken by mistake falls under the floor.
Counted: about 210 compiles, no suite run.

## End

CRITIC COMPLETE
