# r69list: unit L of walk_bound.md rev 3 (the draw, the rule, the texts, the reader)

STATE: stopped (PARTIAL, blocked: the draw needs the Linux scratch and cannot run on the Mac; the freeze has NOT happened)

Lane r69list (sonnet), branch `lane/memfn-r69list` cut at b100ce22b (rev 3), Mac. Nothing of R-69 built, no time/instruction/jump
count of R-69's text read. Rulings: `r69d_rulings.md` R-0 to R-3 (R-3 is the last).

## STATE AT HANDOFF
- DONE and checked on the Mac: `r69list_evidence/fresh69.py` (code; NOT yet run to a draw), `verdict69.py` (selftest 9 of 9 plus 7 of 7,
  `verdict69_selftest.txt`), `texts69.py` + `texts69.sha256` (hashes below, but see blocker 2), `texts69_check.py`, the rule's generator
  `rule69_gen.py` (the rule itself is NOT committed: it needs the draw's counts, D4), the three diffs.
- BLOCKED, sent to main: (1) no draw; (2) the log text overlaps u2time's.
- NOT DONE: `fresh69.tsv`, `docs/dev/lanes/r69time_rule.md`, the freeze sha256 of those two, the fresh69 `check` PASS.
- OWED: the draw and check (Linux box, or main's word), then rule + freeze. Last ruling read: R-3.

## Blockers (findings to main)
1. THE DRAW CANNOT RUN HERE. s3.2's scratch check: all 5 paths (`/var/tmp/pcrec-pcrec/scratch/{loopwhy,u2time}/...`) have 0 entries on the
   Mac (`check_mac_stop.txt`), pcrec-bench is absent, so the draw STOPS as s3.2 says. It needs a Linux run of `fresh69.py list` then `check`
   with REPO = a tree at c51bc6c0a27c plus this lane's files, PCREC = default-flags pcrec built there.
2. NO FREE 262144-BYTE STRETCH OF THE LOG. D7 moves `log` to 262144, but u2time's log is apache_logs[300000:562144], so 51 windows of
   4096 bytes of ours equal u2time's (texts69_check.py output below). apache_logs.txt is 1000000 bytes: R-67 0-262144, u2time
   300000-562144, loopwhy 600000-862144; the free gaps total 213568 bytes. Options for main: a shorter log text; a log made of
   the gaps; or the other log file at the pin (`synth-log-lines-v1`, 999960 bytes, synthetic). prose, source, records pass (0).
3. Pins: `main` for REFS is **c51bc6c0a27c** (origin/main; the local `main` ref here is a stale feb75f7a4). The worktree's code equals it
   (only memfn/docs/ideas.md differs), so the Mac build of this worktree is main's pcrec for the d/w/bits tests. c03b369ac lacks
   `fixind_rev2.md` (it is at 828b6fc71): REFS gains `r447add`, and the r447 list reads both. fresh3's key `r67design` (8790619974e5)
   is kept as `r67design_d1`, so the new `r67design`=09465a29e700 does not drop it from the exclusion refs. The rule names the main commit
   in D4 (D1's title is exact, so not in line 1).

## fresh69.py (s3.2): what the diff shows (`fresh3_vs_fresh69.diff`, 129 changed lines)
Exactly s3.2's hunks: pins; seeds 69/69 (`classes`, `random.Random(69)`); the order key sha256('R-69 draw B 2027' TAB P TAB A) with ties by P
(`pick`); three exclusion lists `r67`, `r447`, `r69design` (design-like lists use `design`'s filter); columns `d w bits` (`window_w`, `bit_class`,
`classify`, the tsv writer; d from `L.walk`, w from the bound after the walk: `c < n` 0, `c + K < n` K); scratch counts that STOP the draw; the check
(plants over every list with a loop text, N >= 10, three fresh3-row plants, the nine r69why ids, the d/w '-' count). Two small
supporting changes the spec implies: the corpus is read from git at REFS['main'] sorted by path (s3.2), and catch_all skips the lane's own
`r69list` paths. Tested: d=0 w=2 on `\b[P-R]{2}[a-z]\b` (c2), the scratch STOP, py_compile.

## Rule: generator `rule69_gen.py`, diff `r67rule_vs_r69rule_DRAFT.diff` (D1 to D12 only; the count line has `@@COUNT@@` until the draw)

## Checks run
- `verdict69.py --selftest`: `verdict selftest 9 of 9`, `D8 selftest 7 of 7` (one case per D8 class; the bit-test cell is also w>d, d=0: classes overlap).
- texts69 hashes: the five hashes are in texts69.sha256; texts69.py sha256 697420c4d11d21a3b974c02fc402c30e6edc1490bd7050e747e6054d227d5885.
- texts69_check.py (4 KB block check, sliding): R-67 0 everywhere; loopwhy 0 everywhere; u2time prose/source/records/short 0, **log 51** (BLOCKS FAIL 51).

## sha256 (draft files; NOT the freeze)
fresh69.py fefa0eab3fd27b9ac476cfc03b1c532ef380981e1f5e9641283d1c5b71964a36; verdict69.py 11f443d7e6ade25367575c747693b3f1ce24bed2f97a07674d72ba2bf7d00986; texts69.py 697420c4d11d21a3b974c02fc402c30e6edc1490bd7050e747e6054d227d5885; texts69.sha256 5508728355b75764fb612a7a99d77934093fc83f33b596dfbcb2dc58873098bf

## Patterns for the suite
None.

## Validation
See the commit; plan-lint and spec-history results are in the handback.
