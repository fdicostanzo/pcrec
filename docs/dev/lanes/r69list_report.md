# r69list: unit L of walk_bound.md rev 3 (the rule, the texts, the reader FROZEN; the draw OWED to main)

Lane r69list (sonnet), branch `lane/memfn-r69list`, Mac. Nothing of R-69 built; no time, instruction or jump count of R-69's text read.
Rulings: `r69d_rulings.md` R-0 to R-3. Manager's word (message): no ssh, nothing runs on Linux from this lane; deliver all but
`fresh69.tsv`, OWED to MAIN; freeze rule, texts69, verdict69 and fresh69.py now.

## STATE AT HANDOFF
- FROZEN by this commit (sha256 below): `fresh69.py`, `texts69.py`, `texts69.sha256`, `verdict69.py`, `docs/dev/lanes/r69time_rule.md`.
OWED: none by this lane. HANDED TO MAIN (not this lane's): `fresh69.tsv` (the draw) and its `check` PASS. Until it is committed nothing is timed. Last ruling read: R-3.
- OPEN, texts69: the D7 block check prints FAIL 51 for the LOG only (`texts69_check_out.txt`): the log at 262144 overlaps u2time's
  `apache_logs[300000:562144]` in 51 windows of 4 KB (1 MB file; free gaps total 213568 bytes). Frozen as D7 writes it, at the manager's word;
  main rules whether the log is replaced (a shorter or gap-built log, or `synth-log-lines-v1`) BEFORE any time is read. Other texts: 0 overlaps
  with R-67's, u2time's and loopwhy's (sliding 4 KB windows of ours against their aligned blocks).

## sha256 (frozen)
- fresh69.py fefa0eab3fd27b9ac476cfc03b1c532ef380981e1f5e9641283d1c5b71964a36
- texts69.py 697420c4d11d21a3b974c02fc402c30e6edc1490bd7050e747e6054d227d5885
- texts69.sha256 5508728355b75764fb612a7a99d77934093fc83f33b596dfbcb2dc58873098bf
- verdict69.py 11f443d7e6ade25367575c747693b3f1ce24bed2f97a07674d72ba2bf7d00986
- r69time_rule.md d83623fa764267fb4e619b9a90b7a589055622bade201935d63fef44440ad1d9
(r67time_rule.md unchanged: f6b062c1d6dfe6f5e006dfb887ee365fa240c50d7ea9ddd3ba28054a4eb431ab.)

## THE DRAW: what main runs (Linux box; nothing else writes in the lane tree)
1. Check out `lane/memfn-r69list` at this lane's delivered commit as a worktree (call it LANE). fresh69.py writes `fresh69.tsv` next to itself
   (LANE/docs/dev/lanes/r69list_evidence/).
2. A tree at `c51bc6c0a27c` (origin/main, the rule's main commit), built with default flags: `git worktree add REPO c51bc6c0a27c && make -j16 -C REPO`
   gives REPO/build/pcrec. (The same repository: the script reads every ref below by `git -C REPO`, so the refs 09465a29e700 b100ce22b87e a0458d58682e
   c03b369acab8 828b6fc71 and the older pins must be fetched there.)
3. Run, with scratch under the temp root:
   `export PYTHONDONTWRITEBYTECODE=1 REPO=<REPO> PCREC=<REPO>/build/pcrec TMP=/var/tmp/pcrec-pcrec/scratch/r69list; mkdir -p $TMP`
   `python3 -I LANE/docs/dev/lanes/r69list_evidence/fresh69.py list  > LANE/docs/dev/lanes/r69list_evidence/draw.out  2>&1`
   `python3 -I LANE/docs/dev/lanes/r69list_evidence/fresh69.py check > LANE/docs/dev/lanes/r69list_evidence/check.out 2>&1`
   It first prints each scratch path's entry count and STOPS (rc 3) on a missing or empty one. It reads (Linux): 
   `/var/tmp/pcrec-pcrec/scratch/loopwhy/tm/u2time_pop.tsv`, `.../u2time/run-e280d2219/bundle/rows.tsv`, `.../loopwhy/*.tsv`, `.../loopwhy/fresh*/o/*.c`,
   `.../u2time/run-e280d2219/bundle/o/*.c`, and pcrec-bench at `/home/pcrec/projects/pcrec-bench/bench` (the `bench` list). Uses 8 processes; the list takes minutes, `check` longer
   (fresh3's check rebuilt 63611 patterns).
4. PASS means: `CHECK PASS` in check.out (every list has entries, 0 overlaps, `plants: N lists have a loop text, N planted patterns caught` with N >= 10, the three
   fresh3-row plant lines CAUGHT, the r69why nine ids excluded). `draw.out` prints the strata counts, the short strata, and `d or w unread (-)`.
5. Main commits BACK to `lane/memfn-r69list`, in ONE commit, before any time: `r69list_evidence/fresh69.tsv`, `draw.out`, `check.out`, and the sha256 of fresh69.tsv in the
   message. Nothing else is edited; the rule already says N is the row count of fresh69.tsv and a short stratum is judged with its rows. A check FAIL or a scratch STOP goes to
   the manager as a finding; the list is never drawn against a shrunk exclusion set.
Then `verdict69.py TIMES.out fresh69.tsv` reads it (columns `id src cmps pattern_esc args stratum bucket share d w bits`).

## Differences from rev 3's §3.2 text (accepted by the manager)
- REFS main = **c51bc6c0a27c** (origin/main); the text said the main commit the rule is written at, the local `main` ref here is stale.
- REFS gains `r447add='828b6fc71'`: c03b369ac does not hold `fixind_rev2.md`; the r447 list reads both refs.
- fresh3's `r67design` (8790619974e5) is kept as `r67design_d1`; the new `r67design`=09465a29e700 does not replace it in the exclusion refs.
- The rule's D4: the count is "N = the row count of fresh69.tsv" and the strata table keeps the quotas with the short-stratum sentence as a general clause, because the draw has not run
  (rev 3's D4 writes the printed counts). The main commit is named in D4's sentence; D1's title is exact.
- Supporting, implied by §3.2: the corpus is read from git at REFS['main'] sorted by path; catch_all skips this lane's own `r69list` paths.

## Checks run (Mac)
- `diff fresh3.py fresh69.py`: `fresh3_vs_fresh69.diff` (129 changed lines; pins, seeds 69, order key, three lists, d/w/bits with `window_w`/`bit_class`, scratch STOP, the extended check).
  Tested: `\b[P-R]{2}[a-z]\b` reads c2, d 0, w 2; the scratch STOP fires (`check_mac_stop.txt`: 5 paths, 0 entries).
- `diff r67time_rule.md r69time_rule.md`: `r67rule_vs_r69rule.diff`, 14 hunks, D1 to D12 only (generator `rule69_gen.py`).
- `verdict69.py --selftest`: 9 of 9, and 7 of 7 for the D8 classes (one per class; the bit-test cell is also w>d, d=0: classes overlap). `verdict69_selftest.txt`.
- texts69: hashes in `texts69.sha256`; the 4 KB block check `texts69_check.py`, output `texts69_check_out.txt` (log FAIL 51, see OPEN).
- `make -s test-plan-lint`: 2 passed, 0 failed; `make -s test-spec-history`: 11 passed, 0 failed (before this commit).

## Patterns for the suite
None.
