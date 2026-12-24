# Verification (coordinator, inline, 2026-12-23 19:44 to 20:01)
Script `.coord/v/v.py`; every line below is a run on both trees through the round's kit.
- stamps-1 HOLDS. `(?:(a)?){4000}x`: ceiling 768, `x` and `ax` return -3, BASE and SUBJECT alike. `(?:(a)?){2100}x` on `x`: -3, libpcre2 matches (0,1). `(?:(a)|\b|b){0,4000}c` on `c`: ceiling 682, -3. `((?=a|b)(?1)?(a)|b)` on `aa`: ceiling 307, -3.
- stamps-2 HOLDS. P: BASE rc 0, K 1 "size-model", 64,288 bytes, ceiling 250; SUBJECT rc 1, "627871 bytes of emitted code (limit 500000) ... try --unroll=4". SUBJECT `--unroll=4` compiles (253,346 bytes, ceiling 3), `--unroll=2` and `--unroll=1` compile (ceiling 1). BASE default and SUBJECT `--unroll=1` give equal answers on 8,001, 40,001 and 40,000 bytes. Second pattern: 51,701 -> 169,281 bytes, "capacity-declined", equal answers.
  The critic's alternative (compare the unrounded cost) would not change the outcome: the K=1 figure is below 1 and the default's is 6 (second pattern) or, by the critic's reading, 3 (P, whose default attempt does not compile here).
- stamps-3 HOLDS. `((a?b)*)*` with `--backtrack-frames=1 --unroll=1`: ceiling 1 (BASE 0), -3 on the empty subject.
- stamps-5 HOLDS. `\w+(?<=ab)` `--no-captures`: "premultiplied" beside `rx_prime_fwd_next[row * 3 + ...]`.
- MOVED-1 HOLDS, now by a built plant (test emitted only where the region has restores): on the suite's witness the awk reads `3 0` and the guard count 4, both green; on `a(?R)?b` the awk reads `0 0`. Counting `call_frame = run->call_top` as a read and adding `a(?R)?b`: subject `4 0` and `1 0`, the plant `1 1`, S5256 `4 4` and `1 1`.
- MOVED-2 HOLDS (`--list-axes`, row table/none).
- Rows, whole detecting suites: S5256 codegen red on [K36] and [DD-14.FB]; S5257 vm red on the onearm cell alone; S5258 vm red on the fixed cell alone; S5259 and S5260 dfastamps red on [table] alone, as their headers say. Clean subject: vm 62/0, dfastamps 44/0; codegen red on [SABANCHOR] only, because the export was no git tree. After `git init` the anchor audit passes (2,128 rows).
- Trial merge with main 776de204f (no change under src, lib, cli on main): text conflicts in docs/dev/known_issues.md and tests/ci/cloud_mech_shards.tsv; main's newer run_dfa_stamps.sh passes on the merged tree, 45/0.

VERIFY COMPLETE
