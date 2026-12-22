# Critic complexity, round altboundfix-code (r287)

## Read
COMMON.md; subject src/opt/altnf.c whole; base src/opt/altnf.c whole; limits.def row of PCREC_MAX_ALTNF_WORK; K197, K198; kit scripts.

## Findings

### COMPLEXITY-1 the read charge refuses, under DEFAULT options, cascades BASE compiles in under 1 s (R1 broken)
CONFIRMED. A rectangle cascade with 2 constant letters in front (`qq[..][..]`), 7,600 rectangles (`complexity/g2.py padcas 7600 2`, `-e utf8`, default options):
BASE rc 0, 9.2 G instructions, 0.84 s, 16 MB; SUBJECT rc 1 "pattern too large", 154 G, 10.2 s, 103 MB (n=7600->2049, work 1,004,111).
Same with 3 / 5 / 7 / 14 letters at N = 7,300 / 6,900 / 6,500 / 5,500: BASE 11 / 15 / 19 / 32 G, all compile; SUBJECT all REFUSED after 330 / 344 / 351 / 437 G (25 to 33 s) and about 180 MB. Severity: answer (a refusal BASE does not make).

(COMPLEXITY-1, continued) The same source with the read charge switched off (`bin/cx_free`, ANF_READS_PER_UNIT = 1e8): the five patterns compile to BASE's bytes in 5.8 / 6.8 / 8.0 / 8.9 / 11.1 G (0.5 to 1.1 s), FASTER than BASE. So the charge saves under 0.6 s and costs 25 to 30 s and a refusal: the price comment weighs "0.4 s a call" and not what follows a give-up.
Second family, ASCII-dominated, default options `--engine=vm` (`g4.py dead 60000 10 5000 1`: 5,000 rectangles, 60,000 times `ZZ`, 10 pairs behind `[a-w]*`): BASE rc 0, 24 G, 43 MB; SUBJECT refused, 31 G, 141 MB, having given up after only 0.094 s of merge (n=65021->4097, work 1,008,418). There the spender is `anf_others`, charged the whole list again whenever the width in hand changes.

(COMPLEXITY-1, thresholds) `qq` cascade: SUBJECT compiles 7,200, refuses 7,400 (N between not walked). Plain cascade as stated in K198: 10,364 folds whole, 10,365 leaves 76 branches. DEFAULT options: BASE compiles 9,289 and refuses 9,290 on emitted code, SUBJECT identical at both. LIFTED limits (4,000,000 / 8,000,000, `--engine=vm`): BASE compiles 12,000 (10.6 G), 20,000 (27 G, 2.6 s) and 40,000 (108 G, 14 s); SUBJECT compiles 11,000 to 11,500 at 3 to 6 times BASE's artifact (3.5 to 4.5 MB against 1.2 MB, 135 to 217 MB peak) and is REFUSED at 11,600 (55 G), 12,000 (62 G, 233 MB), 20,000 (161 G, 784 MB). With the charge off the subject compiles 20,000 in 19 G, 1.8 s, the whole compile.

### COMPLEXITY-2 a fold rebuilds the union by insertion: CUBIC time, quadratic memory, uncharged
CONFIRMED (BASE has it, unchanged). `a|c|e|...` = n non-adjacent code points (`g.py gap N`), `-e utf8 --engine=vm`, SUBJECT: 1,250 / 2,500 / 5,000 / 10,000 branches: 3.6 / 22.9 / 175 / 1,384 G instructions (x6.3, x7.6, x7.9 per doubling), 26 / 83 / 311 / 1,218 MB (x3.2, x3.7, x3.9), work charged 1,368 / 2,737 / 5,477 / 10,960 of 1,000,000. BASE the same within 1 %. 10,000 branches is a 49 KB pattern: 39 s of merge in one call, compiled rc 0 under default options with a 361 KB file. BASE at 20,000: killed at 120 s, 2.4 GB (SUBJECT not finished there).

(COMPLEXITY-2, ruling proposed) This is K160, OPEN, both doors already listed there (fold and head), and the subject's header says "the unions a fold builds ... (K160)". Not new and not a blocker. K198's "FIXED" text names only passes; the round's promise "no longer takes quadratic time or memory" is NOT true for this family. One record is stale: K160's first suspected cause, "the per-fold hash re-read at altnf.c:401-403", points at BASE code the subject removed; the measured x7.9 is unchanged without it, so the union is the whole cause (`pcrec_cpset_add` scans from interval 0 for each interval added: O(k^2) per union, n unions). Fix shape for K160: a linear two-list merge in `pcrec_cpset_add_set` (removes one factor and covers the head door too); memory needs in-place growth of a class the fold owns.

### COMPLEXITY-1 consequences: giving up costs more than finishing, on K198's own witness too
CONFIRMED. Merge CPU of the first call and whole compile, `-e utf8`; "free" = same source, charge off; p256 = 256 reads a unit:
| pattern | SUBJECT | p256 | free | BASE |
|---|---|---|---|---|
| `qq` cascade 7,600 | refused, 154 G | rc 0, 6.0 G | rc 0, 5.9 G (merge 0.36 s) | rc 0, 9.2 G |
| 14-letter cascade 5,500 | refused, 437 G, 33 s | rc 0, 11.5 G | rc 0, 11.2 G (0.78 s) | rc 0, 31.6 G |
| `dead 60000 10 5000 1` vm | refused, 31 G | refused, 9.8 G | rc 0, 6.3 G (0.41 s) | rc 0, 24 G (2.1 s) |
| `drag 6000` | refused, 28.8 G | rc 0, 21.0 G | rc 0, 20.9 G (0.26 s) | not run (K198: over 120 s) |
| `drag 60000` | refused, 345 G | refused, 365 G | rc 0, 223 G (2.6 s) | not run |
No family built here under default limits is made cheaper by the charge; the one-step pass (part 1 of the fix) is what cures K198. A bound is still right (free reads grow without limit: cascade 40,000 with lifted limits is 74 G, 8.2 s whole compile; drag 60000 is 2.6 s a call), but 64 is too low.
Severity: answer. Effort: small. Blast radius: the constant, its comment, limits.def, K198 text, Section 1g `drag 7500` and the sabotage rows that expect it to give up. Site: src/opt/altnf.c `ANF_READS_PER_UNIT` (its #define), `anf_others`, `anf_merge`.
FIX proposed: (a) at least 512 reads a unit (3 s a call at 6 ns; the 5,500 cascade needs about 200, `drag 60000` about 500, `dead` about 700 because `anf_others` is priced as a hashed read although it is a sequential scan: price it at a quarter, or keep the counts per width); (b) make a pass at `p` skippable: record per (width, position) whether two branches shared a key, as `met` does per width. A width in which nothing folded keeps its keys, so `drag` drops from 6,000 passes a sweep to 1 and the big bound is no longer needed for it. (b) does not help the padded cascade, whose keys do change. Re-aim `drag` at a size that still gives up. Not built beyond the price variants above.
`reviewed` not run on these; its price was one unit per read (K198), so stricter.

### COMPLEXITY-3 the "2 s in one compile" arithmetic counts one alternation; the budget is per alternation
CONFIRMED. `altcls_walk_alt` calls `pcrec_altnf` once per alternation (src/opt/altcls.c:82) and each call starts with `work = 0`. `g3.py 3 60000 1000 8` (three alternations, 335 KB, default options): 4 runs of the pass x 3 calls, all 12 spent the bound, 3.6 s of merge (0.3 s a call), compile 207 G, 12.8 s, refused. Twelve such alternations, lifted limits, `--engine=vm`: 4.1 s in ONE run. Total is linear in the number of alternations, about 0.3 s per 110 KB of text per run. BASE on the three: 10.9 s of merge, 258 G, so no regression. One alternation alone is as the comment says: 0.39 to 0.41 s a call measured (51,500 branches), up to five calls a compile seen (cascade 9,290).
Severity: doc. Effort: tiny. Site: src/opt/altnf.c THE PRICE OF A READ comment; K198 "2 s in a compile that runs the pass five times". Fix: say "per alternation", or keep the counter on the job if a compile-wide bound is wanted (that would refuse more: not advised).

### COMPLEXITY-4 equal 64-bit keys are easy to build (0.3 s each), and the subject then refuses what BASE compiles
CONFIRMED. `complexity/wag.py K` (8-list birthday search in numpy) finds, for K blocks of four code points, two spellings with the same 64-bit sum: 9 blocks in 2.3 s of CPU. Every one of the 2^K product words then has ONE key.
`-e utf8 --engine=vm`: K=7 (128 words): BASE rc 0, 0.67 G, 150 KB; SUBJECT gives up in under 1 ms (128->128, work 1,000,266), 8.4 G, 267 KB. K=8 (256 words): BASE rc 0, 0.81 G; SUBJECT REFUSED, 52 G. K=9 (512 words, 74 KB pattern): BASE rc 0, 1.09 G, 0.13 s; SUBJECT REFUSED, 114 G, 6 s, 191 MB.
So: 64 bits do not prevent equal keys, they raise the price from none to a third of a second, and the charge (which R3 wanted beside the key) does bound the time, but `anf_key_confirm` charges the whole width `1 + b->w` for a comparison that stops at the first difference: 1,000,000 units took under 1 ms. Built on purpose only; no natural list meets it. Severity: answer on a hostile pattern, else doc (comments at `typedef uint64_t AnfKey`, "Whoever finds a 64-bit pair pays for it"). Effort: small. Fix: let the comparison return the positions it read and charge those at a read's price (64 a unit); the loop stays bounded because each comparison still charges at least one read. BASE has the same weakness with other patterns (32-bit key, uncharged): it is slow there, never refusing.
SUSPECTED, not built: `anf_key_confirm` ignores interval counts, so equal CLASS hashes over 650-interval classes would cost about 650 steps for 2 or 3 units, at most about 0.4 s in total.

### COMPLEXITY-5 the confirming comparison is uncharged per INTERVAL: 34 s of merge inside the budget from an 86 KB pattern
CONFIRMED. `g4.py cube 5 W 3000 1`: 32 branches of W positions, all `\p{L}` (5 characters, hundreds of intervals) but the last five (`a` or `c`), `[a-z]*` between every two so no pair can fold, beside a cascade of 3,000 that keeps the sweeps coming. `-e utf8 --engine=vm`, CPU of the first `pcrec_altnf` call, SUBJECT, W = 30 / 60 / 120 / 240 (52 / 56 / 67 / 86 KB): 1.0 / 2.8 / 16.7 / 34.1 s, work 380 K / 411 K / 471 K / 591 K, never spent. BASE at 30 / 60 / 120: 3.0 / 6.7 / 27.6 s, so not a regression (240 not run on BASE; it was timed out before a perf figure, so these are CPU seconds, not instructions, the 60 to 120 step is above x2 and I put that down to cache misses, not checked). At W = 30 the whole compile succeeds on both (212 G and 202 G, 911 KB).
Every sweep repeats 80 refused pairs, each compared over W classes of all their intervals; the charge is one unit for the reach and a 64th per read. The header does list this comparison as NOT CHARGED, but justifies it as "at most two per branch read", which bounds the COUNT and not the cost (width times intervals). For one-interval classes the bound does hold: `cube 5 1000 500 0`, subject 0.12 s of merge, BASE 8.3 s.
Severity: speed. Pre-existing in kind; the K198 class ("a work limit that charges only part of its work") is therefore not closed by K198's FIXED. Site: `anf_key_confirm` / `anf_key_eq`, src/opt/altnf.c:411-427. Effort: small. Fix, either: give equal classes of one call ONE node when the sequences are made (`anf_seq_of`, keyed by `ph`, verified once), so `anf_cls_eq` answers on `a == b`; or charge the intervals compared at the price of a read. The first refuses nothing. It relies on nodes never being written in place, which the `AnfSeq` comment states and the identity lens checks.

## PROBED-AND-HELD

Speed of this box for these compiles: about 12 G instructions per CPU second (cascade 8,000: 3.96 G, 0.32 s). G = 1e9 instructions, whole compile.

- R1 plain cascade, default limits: 8,000, 9,289 same bytes as BASE; 9,290 refused by both on 508,161 bytes of code. HELD. The K198 figures 10,365 and 9,290 are both exact (10,364 folds to 1 with work 999,953). They hold only for the plain cascade and only 9,290 under default limits: see COMPLEXITY-1.
- BASE's merge at the sizes where the subject gives up and BASE does not (lifted limits): 11,000 0.56 s, 20,000 2.03 s, 40,000 11.5 s, in one run of the pass. So the "2 s of CPU" escape in R1 starts near 20,000, not 10,365.
- R2: 20,000 four-letter words and 400 widths of `z`: SUBJECT 0.017 s of merge, 68.7 G, 80 MB, same bytes as BASE (217 G, 558 MB, 12.5 s of merge) by default, with `--engine=vm`, and with lifted limits. HELD.
- R3 kit families: `clskey 512` compiles, same bytes, 0.003 s of merge. For new equal keys see COMPLEXITY-4.
- Many words and a driver cascade: 85,420 branches 0.28 M units over BASE's 0.37 M, same outcome. 51,500 branches: 0.41 s a call, the comment's 0.4 s holds for one alternation.
- Stair and mirrored stair 150 / 300, `--engine=vm`: same bytes as BASE; merge 0.013 / 0.051 s (BASE 0.21 / 1.84), peak 127 / 141 MB (BASE 225 / 647).
- Rounds 60 / 120 / 240: merge 0.077 / 0.139 / 0.424 s, peak 79 / 85 / 104 MB.
- Random words 5,000 / 20,000, non-mergeable `word+` 5,000 / 20,000, 500 / 1,000 branches that are alternations: peak memory within 3 MB of BASE, merge times equal or lower.
- One pair refused at every position of a star of 150 / 300 / 450 wide branches: 0.001 / 0.003 / 0.007 s.
- Span walk over dead branches: 60,000 dead between pairs, 10 pairs, 5,000 rectangles: 0.41 s with the charge off. Longer walks need live branches, which are charged.

BOUNDS from the code (n branches, w width, k classes' intervals, S sweeps, R rounds, D <= 64 split depth), src/opt/altnf.c:
- `anf_describe` 382, tables in `anf_merge` 606: list text per round and level. NOT charged. O(text x R x D).
- `anf_drop_dups` 508: n plus chain steps; steps at 1/64, false matches 1 + w.
- `anf_merge` sweeps 637, position loop 646: per sweep, sum of (3 + live) over positions; charged at 1/64. S is bounded by folds + 1.
- `anf_merge_pass` 567, chain 573: chain steps at 1/64; true match comparison w x k NOT charged (COMPLEXITY-5); fold's union O(k^2) NOT charged (COMPLEXITY-2).
- `anf_others` 544: n, at 1/64, again on every change of width.
- `anf_reach` 458: span length; 1 unit, plus 1 + intervals per position compared; dead and head-less row 2 steps NOT charged.
- `anf_prefix` 748, `anf_suffix` 783: each comparison charged 1 + intervals, n per round charged; windows are free, one join per factored run.
- `anf_list` 818: rounds end because the position count falls; at most the text in positions, seen linear in practice.
NOT DONE: deep split of a list over 20,000 branches; head over an alternation (K160's second door, taken from the record); n, 2n, 4n for COMPLEXITY-5 in instructions.

## End

CRITIC COMPLETE

