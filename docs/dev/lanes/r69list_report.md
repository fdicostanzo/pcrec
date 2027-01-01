# r69list: unit L of walk_bound.md rev 3 (texts, reader, script FROZEN; the draw is main's; the rule commits after it)

Lane r69list (sonnet), branch `lane/memfn-r69list`, Mac. Nothing of R-69 built; no time, instruction or jump count of R-69's text read.
Rulings: `r69d_rulings.md` R-0 to R-3. Manager's word (message): no ssh, nothing runs on Linux from this lane; deliver all but
`fresh69.tsv`, OWED to MAIN; freeze rule, texts69, verdict69 and fresh69.py now.

## STATE AT HANDOFF
- FROZEN by this commit (sha256 below): `fresh69.py`, `texts69.py`, `texts69.sha256`, `verdict69.py`, `rule69_gen.py`. Rulings: R-4 (read last; in `r69d_rulings.md`).
- THE RULE IS NOT COMMITTED (R-4 item 2): `docs/dev/lanes/r69time_rule.md` commits AFTER main's draw, because D4 carries the draw's counts. It is generated, not written:
  `python3 -I r69list_evidence/rule69_gen.py docs/dev/lanes/r67time_rule.md docs/dev/lanes/r69time_rule.md c51bc6c0a27c [COUNTS.txt]`
  (COUNTS.txt: the short-stratum sentences and counts of draw.out, written in front of D4's "Classes were read..."; with no fourth argument D4 says N is the row count
  of fresh69.tsv). `r67rule_vs_r69rule_preview.diff` is the rule's diff against R-67's (D1 to D12 only, D7 now with the log length). The earlier commit dc565485e held
  a rule without D7's log sentence; this commit removes it.
- OWED: none by this lane. HANDED TO MAIN (not this lane's): `fresh69.tsv` (the draw) and its `check` PASS, and the rule's commit after them (a lane or main runs rule69_gen.py).
- texts69 (R-4 (a)): log = apache_logs.txt bytes 862144 to 1000000, 137,856 bytes; D7 of the rule says why and how many more passes (about 1.9 times) and that only
  cycles a byte are compared. `short` is now 7,680 bytes (built the same way, the log is shorter). `texts69_check.py`: 0 shared windows on ALL texts against R-67's, u2time's
  and loopwhy's (`BLOCKS PASS`, 15 lines of 0; `texts69_check_out.txt`). Earlier FAIL 51 is resolved.

## SUPERSEDED (unused): the values of dc565485e
dc565485e froze before R-4 was applied (log at 262144, rule committed): fresh69.py fefa0eab... (unchanged, still valid), texts69.py 697420c4..., texts69.sha256 55087283...,
verdict69.py 11f443d7... (unchanged, still valid), r69time_rule.md d83623fa... (SUPERSEDED, file removed). The texts69.py, texts69.sha256 and rule values of that commit are not to be used.
Commit 0d5f5b04c applied R-4; the list below is current. (Selftests re-run at the re-freeze: verdict 9 of 9, D8 7 of 7.)

## sha256 (frozen, current)
- fresh69.py fefa0eab3fd27b9ac476cfc03b1c532ef380981e1f5e9641283d1c5b71964a36
- texts69.py 530bc3ec8dfcb4cd49d3e5ff185d1ef0e3194fb6dea6f0f8f30a39ee78cf6be4
- texts69.sha256 bba05172de3f185e91b2f822117940b09a6c3d7b285921e94c01175280dc2e0c
- verdict69.py 11f443d7e6ade25367575c747693b3f1ce24bed2f97a07674d72ba2bf7d00986
- rule69_gen.py fb760cf76f506d0bb2bb7fef7e8e8c70b34707fb745c948247871c25a81de963

## THE DRAW: what main runs (read fresh69.py first; its output goes to counts only)
Sha: the commit of this delivery (named in the handback message). Path: /home/pcrec/projects/pcrec.
0. Checkout and build (the code of that sha equals c51bc6c0a except memfn/docs):
   `cd /home/pcrec/projects/pcrec && git fetch origin lane/memfn-r69list && git checkout -q --detach SHA && git diff --stat c51bc6c0a SHA -- . ':!docs' ':!memfn/docs' | wc -l && make -j16`
   (the diff-stat line count must print 0; the git repository must hold the pinned refs named in REFS, fresh69.py lines 27-34.)
1. `export PYTHONDONTWRITEBYTECODE=1 TMP=/var/tmp/pcrec-pcrec/scratch/r69list; mkdir -p $TMP`
   `python3 -I docs/dev/lanes/r69list_evidence/fresh69.py list > $TMP/draw.out 2>&1`
2. `python3 -I docs/dev/lanes/r69list_evidence/fresh69.py check > $TMP/check.out 2>&1`
Scratch paths read (each counted and printed first; a missing or empty one stops with rc 3):
 /var/tmp/pcrec-pcrec/scratch/loopwhy/tm/u2time_pop.tsv; /var/tmp/pcrec-pcrec/scratch/u2time/run-e280d2219/bundle/rows.tsv; /var/tmp/pcrec-pcrec/scratch/loopwhy/*.tsv;
 /var/tmp/pcrec-pcrec/scratch/loopwhy/fresh*/o/*.c; /var/tmp/pcrec-pcrec/scratch/u2time/run-e280d2219/bundle/o/*.c. Also read: pcrec-bench at
 /home/pcrec/projects/pcrec-bench/bench (`bench` list, through `u2time_lib.bench_rows`), git objects of the repository, build/pcrec of the checkout.
Files written: `docs/dev/lanes/r69list_evidence/fresh69.tsv` (step 1 only); `$TMP/draw.out`, `$TMP/check.out` (your redirects); `$TMP/e<pid>.c` (one per worker process, overwritten);
 nothing else (no .pyc with -I and PYTHONDONTWRITEBYTECODE). Then main copies draw.out and check.out beside fresh69.tsv and commits the three to lane/memfn-r69list with the fresh69.tsv
 sha256 in the message. PASS = `CHECK PASS` (every list has entries, 0 overlaps, plants N >= 10 all caught, the three fresh3-row plants CAUGHT, r69why's nine ids excluded).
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
- `diff r67time_rule.md r69time_rule.md`: `r67rule_vs_r69rule_preview.diff`, D1 to D12 only (generator `rule69_gen.py`); the rule itself waits for the draw.
- `verdict69.py --selftest`: 9 of 9, and 7 of 7 for the D8 classes (one per class; the bit-test cell is also w>d, d=0: classes overlap). `verdict69_selftest.txt`.
- texts69: hashes in `texts69.sha256`; the 4 KB block check `texts69_check.py`, output `texts69_check_out.txt` (BLOCKS PASS).
- `make -s test-plan-lint`: 2 passed, 0 failed; `make -s test-spec-history`: 11 passed, 0 failed (before this commit).

## Patterns for the suite
None.

## FREEZE (rule)
`docs/dev/lanes/r69time_rule.md` sha256 5ccb72b272c0521636a7c3188c1f783c5029cc0262d70de354b49be3c42ca4e4, generated by `rule69_gen.py` (fb760cf7...) from R-5's counts (190 picked; c1 to c4 30 each, five 10, table 60; no short stratum). Its diff against R-67's rule (c51bc6c0a) is 14 hunks, D1 to D12 only, identical to the preview diff except D4's counts sentence. Lane r69rule.
