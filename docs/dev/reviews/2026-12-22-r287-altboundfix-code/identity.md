# Critic identity, round altboundfix-code (r287)

## Read
src/opt/altnf.c of `reviewed` (diff against SUBJECT), src/parse/ast.c-side spine builders (`pcrec_spine_flatten` always allocates a fresh array), the callers altcls.c and lower_enc.c, internal.h's `struct Ast`.
Instrument: `R/identity/drv.c` (+ build.sh), linked against SUBJECT's objects, runs BASE's and SUBJECT's owner on EVERY call of `pcrec_altnf` in one process: full payload tree comparison (class `branches` included), the stats, pointer identity of untouched branches, a deep hash of the input trees before and after; then SUBJECT again under random small bounds, each result printed as a PCRE2 pattern beside the input list and matched by libpcre2 (span and every capture, four continuations).

## Findings
No defect found: no wrong answer, no tree other than BASE's where the merge finished, no write to an input node. R4 is answered below (the removal is right by reading).

## PROBED-AND-HELD
### By reading
- Shared windows. Every `el`/`ph` pair starts in `anf_seq_of` (a fresh array per branch, `pcrec_spine_flatten` always allocates) or in `anf_seq_join` (a copy). P gives rests `[k, n)` and later reads only `[0, k)` of the same branch; S gives heads `[0, n - s)` and later reads only `[n - s, n)`. The lone sub-list that comes back as a window (`anf_sublist`, m == 1) goes straight into a join, which copies. The parent's `AnfSeq` slot is overwritten at `out <= i` and never read again. Two live sequences never hold one array cell.
- R4. `anf_own` (reviewed) copied the ARRAYS, never a node. `pcrec_spine_build` copies element pointers into new nodes, so no published node reads an array; a fold replaces a pointer with `a` or a new class (`anf_cls_union` writes only the node it just made, as does `pcrec_cls_set_branches`). So it could protect only a second holder of the array, and by the point above there is none. `was` kept the structs because `b[i].seq` was read during the compaction that overwrites `br`; the subject's compaction reads `br[i]` with `i >= out` and no `b[i].seq`. Neither could protect a published node. What replaces them is `seq->node = NULL` at the fold: that line is load-bearing (control `stalenode`).
- `other`. A fold of width v asks for v's counts first, so `counted == w` implies no other width folded since the fill; w's own deaths are not counted in `other` for w. Current by construction.
- Early exit (`met`). Keys of width w change only by folds of w; another width's fold can change only a REACH result, and a refused reach has set `met`. So a width leaves only if no two of its branches share a key at any position, which no other width can alter.
- Sweep order, head order in a bucket chain (list order, foreign keys skipped), duplicates once per merge, `A_CAT` in front opened / kept nested elsewhere, lone EMPTY, n < 2, {M} caller with NULL stats: same as BASE.
- Give-up. A fold is applied only after a completed reach test, a run is cut short only to a shorter valid run or prefix/suffix, and duplicates are left in. Each stopping point leaves an equivalent list.

### By running (one process, driver `R/identity/drv.c`)
- Code-point level, final run: 180,000 patterns, 963,604 owner calls compared tree by tree with BASE (2 to 300 branches, 43,602 calls of 17 to 40, 3,532 above 128), 330,061 with folds, 554,158 with factorings: 0 differences in tree, class `branches`, stats, untouched-pointer identity; 0 inputs written. No call of this pool reached the real 1,000,000 bound, on either side. Log: `R/identity/run_main.txt`.
- Byte-level caller ({M}, wide UTF-8 classes, full compiles): 8,320 patterns, 117,349 lowering calls: 0 differences.
- Give-up: random bounds 1 to 100,000 and read prices 1/64, 1/7 and 1: 1,781,904 give-ups at code-point level and 71,919 in the byte run; 560,104 and 25,706 left a list that is neither the input nor the full result. Smallest partial list 2 branches, smallest pattern 5 bytes. In the main run 98.8 M list-against-list libpcre2 comparisons (59.9 M matching; that total includes the full-merge results), spans and all captures: 0 differences. 500 printed patterns were too large for libpcre2 (error 120) and were not compared.
- End to end: relinked compilers with PCREC_MAX_ALTNF_WORK 3, 12, 45, 130 (`bin/identity_w*`), 60 patterns, 255 compiles, 102,000 cells against libpcre2 (30,305 matching, captures included): 0 wrong. Script `R/identity/e2e.py`.
- AddressSanitizer + UBSan on both the owner and the driver, 2,500 patterns, 23,852 give-ups: silent.
- Controls, all caught by the driver within 4,000 patterns: reach accepted once spent (answers), a width leaving when it did not FOLD instead of when no key met (4 trees in 2,240 patterns, so the pool does reach the late-fold case asked about), stale `ph`, stale `node`, a front `A_CAT` left closed, `other` never refilled, a shifted `ph` window.
### Limits
- An earlier 31,118-pattern run printed 32 BAD lines. The ones I read were driver artefacts (one printed form over libpcre2's size limit, error 120, the other not); I made the driver skip error 120 and the final run, same seed and longer, has 0. All seeds together used about 244,000 patterns, over the 200,000 cap.
- Backreferences to a group outside the list, and constructs the printer does not know, were printed as empty on both sides for the answer check; the tree comparison still covers them.
- Not tested here: patterns where BASE finishes and SUBJECT gives up (R1, complexity's topic).

## End
CRITIC COMPLETE
