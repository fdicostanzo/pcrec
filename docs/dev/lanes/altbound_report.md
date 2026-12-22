# Lane altbound: the compile cost of huge alternations (K197, K198)

STATE: done

## Summary

Both bugs are fixed in src/opt/altnf.c. No artifact of the corpus, of pcrec-bench or of 7,700 generated alternations moves. One built family gives up its merge earlier (Movers). No abi event.

## K197

A branch is a sequence of elements through the whole procedure (`AnfSeq`). What prefix factoring and suffix factoring leave of it are windows on the same arrays; a tree is built once, for the finished list. The resulting trees are the same, so the brief's STOP did not apply.

`a`*i `xy` `b`*(L-i-2), i = 0..L-2; default options; the ratio is per doubling of L (the text grows x4):

| L | bytes | before | ratio | after | ratio | factoring denied |
|---|---|---|---|---|---|---|
| 150 | 22,498 | 132 MB, 0.8 s | | 34 MB, 0.8 s | | 34 MB |
| 300 | 89,998 | 648 MB, 6.3 s | x4.9 | 141 MB, 3.7 s | x4.1 | 64 MB |
| 600 | 359,998 | 2,506 MB, 26.8 s, refused | x3.9 | 216 MB, 1.2 s, refused | x1.5 | 125 MB |

The mirror for the suffix rule, 360,597 bytes: 2,677 MB and 26.9 s before, 216 MB and 0.9 s after. K194's shape at 400 alternatives: 544 MB to 62 MB. The time came from hashing every position of every branch in every pass; a key now comes from a sum per branch in one step.

A slip of my own, fixed: a group kept behind a factored head was opened into its letters, so one more factoring fired. No corpus pattern was used to find it: 1 of 1,100 generated alternations showed it. Pinned in tests/altcls (`(?:cx(?:ab)|dyy(?:ab)|ezb)w`, FACTORED 1).

## K198

Two causes. (1) Each pass read the whole list although it can only fold branches of one width. It now reads that width's branches, and a width with one branch gets no pass. (2) Folds that enable folds ask for a sweep per two folds, with nothing charged. From a list's third sweep on, a pass is charged, as it starts, the branches it reads.

DEVIATION from the entry's fix shape, for main to rule: the first two sweeps are not charged. They read the list's text once each. Charging them from the first sweep was built and measured: the L = 300 pattern above then gives up its merge (artifact moves), and at L = 150 (22 KB) the call already stands at 943,735 of 1,000,000 units.

| pattern | before | after |
|---|---|---|
| 30,000 words + 175 widths, VM forced | 2.4 s | 0.8 s |
| + 350 widths | 19.7 s (x8.1) | 6.2 s (x8.1, other passes) |
| + 700 widths, refused | 25.6 s | 0.2 s |
| 5,000 / 10,000 / 20,000 words + 400 widths, default | 7.9 / 8.7 / 11.8 s | 2.6 / 3.0 / 3.5 s |
| 48,000 words + 680 widths (474,939 bytes) | 65.7 s, 1,726 MB | 9.9 s, 240 MB |
| cascade of 500 rectangles + 300 KB of pairs | 153 s | 15.8 s |
| cascade of 1,000 + 300 KB of pairs | over 180 s (killed) | 4.9 s, refused |

## Sibling limits

`PCREC_MAX_ALTNF_WORK` is the only `PCREC_MAX_*_WORK` row in limits.def. What it still leaves out:
- the union a fold builds: K160, open, not this lane. Re-measured: 2,000 / 4,000 / 8,000 separate code points, 0.3 / 2.1 / 16.6 s (x7 to x8), unchanged;
- branches a span walk skips, or passes on width alone: measured, does not matter (260 KB of `aaaX|a{4}`: 3.2 s in all, less than the 8.5 s with the merge denied);
- describing a list, its duplicates, its first two sweeps: linear in the text, once per round.

The compile budgets that act as work limits under another name: `PCREC_MAX_SUBSET_ELEMS` and `PCREC_MAX_AUTO_DFA_ELEMS` share one charge (`subset_charge`, src/ir/dfa.c). Counted with a counter in a scratch build.

PROPOSED K ENTRY (no number): the DFA element budgets charge the states kept, not the transitions computed. Repro, K193's shape: n alternatives `[subset of a-j, z]` + the decimal i, inside `(?:..){2}z`, `engine=dfa`:

| n | charged elements | closure steps | CPU |
|---|---|---|---|
| 1,000 | 2.5 M | 89 M | 0.7 s |
| 2,000 | 9.9 M | 350 M | 2.7 s |
| 4,000 | 39.2 M | 1,392 M | 12.4 s |

35 steps per charged element, so the 48 M cap allows about 1,700 M steps, 15 s. Class: a budget on what is stored, read as a budget on work. Fix shape: charge a transition's closure when it starts; that moves which patterns fall back to the VM, so the limit's value must be measured again. It explains why K193 is slow inside its budget. I read the other compile budgets' names and units only, and did not measure them: they cap a count (states, nodes, bytes, levels), not a loop. K166 (memory of lookarounds) is the known leak of the same charge.

## Movers

Corpus and bench: none. A census of 3,515 `pcrec_altnf` calls over 8,542 compiles found not one with a third sweep, the only thing newly charged; the peak work stays bench altwide s-4096, 831,549.

Gives up earlier: a list whose third and later sweeps read over 1,000,000 branches. The built family is the cascade of rectangles `[a-b][c-d]`, each foldable only after the one before (`-e utf8`): 1,415 (22,625 bytes) is identical, 1,416 (22,641 bytes) is the first that moves. 1,500 (23,985 bytes) compiles, 192 KB to 204 KB of output. 2,000 (31,985 bytes) and 4,000 (63,985 bytes) COMPILED BEFORE AND ARE REFUSED NOW by the emitted-code limit. Beside other text of paired widths it moves sooner: 1,000 rectangles in 317 KB is refused too (before: killed at 180 s).

## Checks run

Identity, base (7c51a1388) against the branch, 0 movers everywhere:

- `scripts/emit_sweep.py`: 8,140 corpus patterns at the default engine, `--engine=vm` and `--emit-ir`, 491 composition files; again at `-e utf8`, default and VM. rc 0 both. The dumps stream was not run: `--list-limits` changes one description by design.
- In one process per set: corpus and bench, 8,542 patterns at their own encoding and case flag, default and VM, and the byte ones at utf8 too; 6,200 generated alternations (shared prefixes and suffixes, groups, repeats, captures, `\K`) in six modes (default, VM, case-insensitive, utf8, merge denied, factoring denied); 1,500 utf8 ones in two; 17 lists of 1,500 to 10,000 words on both sides of the work limit, size caps lifted, VM, with and without case.

`make strict`, test-registry, test-rxtsource, test-startset, test-codegen, test-resource (with the allocation-failure population), test-altcls, test-stackdepth, test-cloud-population, test-doc-lint, test-plan-lint, test-claudemd-size, test-spec-history: all rc 0.

Sabotage rows AS ROWS: OWED, queued as `300-altbound-mech2` (S4813 to S4817, S4793, S1880, S1889, S66, S1881, S1888, S1890 to S1893; 15 rows; done when its log prints `== mech run COMPLETE: 15`). The box lock was held by another lane for the last 53 minutes of this one. What I did run: the six cost plants, each built into a library by hand and measured on its witness (the check's bounds are 512 MB and 4 s):

| row | plant measured | unplanted |
|---|---|---|
| S4813 | 2,388 MB | 216 MB |
| S4814 | 2,391 MB | 216 MB |
| S4815 | 25.2 s | 1.4 s |
| S4816 | 8.6 s | 0.2 s |
| S4817 | the cascade of 1,500 folds whole | 495 branches left |
| S4793 | 677 MB | 216 MB |

The other nine rows were not run. Of these S1880 and S1889 have new plant text; all anchors apply (`scripts/m6read_check_sab_anchors.py`).

Rows re-anchored with their intent kept: S1880, S1889, S4793. S4793 moved from the compilestack arm to the resource arm: K194's own shape has one branch per width, which gets no pass now, so its old witness no longer reaches the site. cloud_mech_shards.tsv regenerated.

## STATE AT HANDOFF

Code, tests and records complete. OWED: the verdict of queue job `300-altbound-mech2`; the tree must not change until it has run. Rulings file read last before this commit: empty of rulings. Scratch, with the generators and the identity driver: /var/tmp/pcrec-pcrec/scratch/altbound/ (gen.py, gen2.py, d.c, ident.sh).

For main:
1. Accept the free first two sweeps, or ask for the charge from the first (the deviation under K198).
2. Accept that a cascade of 2,000 rectangles, 32 KB, is refused where it compiled in 0.02 s; the other choice is a higher `PCREC_MAX_ALTNF_WORK`, which moves patterns that are over the limit today.
3. Number the proposed K entry.
