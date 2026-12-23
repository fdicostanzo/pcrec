# emitted critic, r313 pairprice (code)

## Findings

### EMITTED-1 CONFIRMED (speed): under `-fmemfn-simd` the price throws the SIMD kernel away; a new byte RARER than the pair still loses
- Input: `(a(b|c)(d|e))`, `-e byte -fmemfn-simd`, files/json. `a` is 3.87% of that text, `b`+`c` 5.74%: the new byte is the rarer one.
- Command: `LENS=emitted pk cost -e byte -fmemfn-simd -- '(a(b|c)(d|e))' json`.
- Observed: base 1.200, subject 1.708 instructions/byte (x1.42). Without the SIMD flag the same pattern and file IMPROVE, 4.163 -> 1.708 (x0.41). Cycles agree in direction (emitted/cyc.py, best of 7, shared box): SIMD 0.327 -> 0.800, scalar 1.811 -> 0.799.
- Why: the masked compare `(s & 0xFE) == 'b'` finds both members at once, so there a pair is ONE search. The kernel (`rx_reqrun__w16`, memfn/src/vrun.c) rendered only for the pair scans here; the exact scan position gets plain `memchr`. `pk diff base subject -fmemfn-simd` shows `rx_reqrun__w16` deleted whole and `RX_MEMFN_FORMS` going `"vrun@w16"` -> `"none"`.
- Reach: of ten corpus movers read, 7 lose the form: `(?:x(?<=ax)|y)cd`, `(?i)ab(?-i:c)`, `(a(?i)b)c`, `(a(b|c)(d|e))`, `(ab|ac){2,4}`, `a{2,4}(?:bb|c)`, `(?:cat|bat)(?<=[cb]at|a{1,3}t)s`. The other three never had it. Instructions/byte, base -> subject (the last two rows' new byte `c` is also the commoner one):

| pattern | english | csource | apache | json | synthlog |
|---|---|---|---|---|---|
| `(a(b\|c)(d\|e))` | x2.17 | x1.76 | x1.40 | x1.42 | x0.70 |
| `(?i)ab(?-i:c)` | x2.03 | x1.83 | x1.28 | x2.13 | x2.70 |
| `(?:x(?<=ax)\|y)cd` | x1.95 | x1.87 | x1.25 | x2.27 | x2.85 |

- The wider level is worse: `-e byte -fmemfn-simd=x86-64-v3`, `(a(b|c)(d|e))`: english x5.72 (0.412 -> 2.355), csource x4.17, apache x3.30, json x4.59, keyvalue x2.17, randprint x1.79, synthlog x2.17: slower on 7 of 7 files, among them synthlog, where `a` is 1.36% and `b`+`c` 4.43%.
- Expected: where a vrun level will render, a pair is priced as one search. `kit_find_price` (memfn/src/kit_pos.c) reads only the deny, never the site's level; pcrec's estimate has the same blind spot.
- Against the rulings: D210 makes SIMD opt-in and scalar the measure, so nothing is blocked by default. But the cost accepted in D220/D221 is "the new byte is commoner in the text", and here it is not. tuning.md 2.60 does not name SIMD: 2.60¶1 ("a pair ... is two") is false for these artifacts, and 2.60¶4 gives x2.44 as the worst.
- Fix, either: price 1 where a vrun level will render (the form must be known before the pick), or one sentence in 2.60¶4 telling a `-fmemfn-simd` caller about `--memfn=no-pair-price`. Effort: medium / small. Blast radius: opt-in SIMD artifacts only.

### EMITTED-2 CONFIRMED (speed, growth): the price can choose ANOTHER RUN; the search then loses its handoff, and a text the old run answered at once becomes quadratic on the VM
The estimate also ranks whole runs of equal information (`rn_rarer`, src/facts/req.c). A flip there changes WHICH CONDITION the pre-check tests, not only which byte it looks for. The loss then has nothing to do with the new byte's share: in the texts below the new byte `c` occurs ONCE.
- a) Handoff lost. Input `(?i:g)e +(?i:e)c`, `-e byte`, DFA route. `pk stamps`: base `REQ_RUN=476520@0/dfffff` `REQ_HANDOFF=0`; subject `REQ_RUN=204563@2/ffdfff` `REQ_HANDOFF=none`. The new run stands after ` +`, at no fixed offset, so the scan restarts at `search_from` and the check has moved the search nowhere.
  Text emitted/noG_65536 (one ` ec`, then text with no `g`): base 0.209, subject 4.231 instructions/byte, x20; `--engine=vm` 0.209 -> 6.002, x29. Constant per byte at n, 2n, 4n. On the round's files (default route): english x0.42, apache x0.56, csource x0.97, json x6.51, synthlog x2.15 (these two are the byte's share, c 4.1% and 4.3%).
- b) Quadratic. Input ` *(?i:g)e +(?i:e)c(?:(\w+)\1)?`, `-e byte`, DEFAULT route (the backreference sends it to the VM; `DFA_SCAN` absent). Text emitted/sp_N: N-3 spaces then `ecx`. Instructions per BYTE:

| N | base | subject | deny |
|---|---|---|---|
| 4096 | 0.391 | 12334 | 0.389 |
| 8192 | 0.306 | 24622 | 0.307 |
| 16384 | 0.256 | 49198 | 0.255 |

  Doubling per byte is x4 in total work a step; goal 2's bar is x2.2 at 2n and x4.4 at 4n on every moved pattern. The same without the backreference under `--engine=vm`: ` *(?i:g)e +(?i:e)c`, 12302 / 24590 / 49166.
- What it is NOT, stated so the severity is read right: the pattern was already quadratic. On the mirror text emitted/sm_N (spaces then `ge c`) BASE is the quadratic one, 12336 / 24624 / 49200, and the subject answers at 0.125. The unit moves which text is slow; it does not create a new growth class for the pattern. The DFA route of (b) stays linear (6.1/byte).
- Reach: 1 of the 16 byte-mode corpus movers changes its run, `(dog|cat|bird|fish)`, and there the run is untestable, so only the stamp moves. Both patterns here are crafted; no real pattern is known.
- Against the rulings: D220/D221 accept "the new byte is commoner in the text". This cause is outside that sentence, and look_locate.md PAIR names the run choice only as a reader of the estimate, with no loss of this kind.
- Fix: at equal information, prefer the run that can hand off, before the price (a design change to the run choice, base has the same gap; not needed to land). At least: name the cause in look_locate.md PAIR and tuning.md 2.60¶4. Effort small for the text. src/facts/req.c `rn_rarer`, `rn_scan_mass`.

### EMITTED-3 CONFIRMED (speed, very small): the price also reorders the AVX2 kernel's SECOND filter byte, where a pair costs the same as a byte
- Input `((?i:j)(?i:w)c)\1`, `-e byte -fmemfn-simd=x86-64-v3`. The scanned position stays `[jJ]`; the second filter (`vrun_kb`, memfn/src/vrun.c, the first ranked position that is not the scanned one) goes from `[wW]` to `c`, the commoner one by pcrec's own rates (1.72% against 1.84%).
- Observed: x0.99 to x1.02 on 7 files (english 0.377 -> 0.381, apache 0.375 -> 0.382). There the second compare is one AND, so the summed rate is the right order and the price is the wrong one.
- Severity: noise-level; recorded because it is the ranking's one reader and answers the brief's question. Fix with EMITTED-1 or not at all.

## PROBED-AND-HELD
- Answers: 26 pattern/flag sets through `pk ans` against libpcre2 at every start offset, about 3,600 to 3,900 cells a tree each: 16 byte movers on the default route, 4 under `--engine=vm`, 6 under `-e utf8 --analysis weblog`; plus the crafted ones of EMITTED-2 (3 sets). 0 differences. Weak spots: `x[\x{e0}-\x{ff}]y` and utf8/weblog `(dog|cat|bird|fish)` had 0 matching subjects, and 9 others 1 to 3. Longest random subject 23 bytes, so long-subject answers rest on the match count and hash of `pk cost`, equal in every cell measured (files up to 1 MB). Answers were not run under `-fmemfn-simd` (only those hashes).
- Growth at 64, 128, 256 KiB: 19 pattern/text cells, dense in the new byte, over DFA, cover, forced VM and hybrid `-fprefilter`: per-byte cost constant in all. Worst dense text about 41 instructions/byte where base takes 0.2 (`a{2,4}(?:bb|c)` on `aaaa`): the accepted cost, linear. The `^` attempt scan was NOT tested: I found no mover on it and crafted none.
- Every loss on the 7 files in byte mode, scalar, for 14 corpus movers follows the new byte's share where I counted it (a, b+c, c, [bB], [xy], e). Worst: `(?:x(?<=ax)|y)cd` synthlog x4.39 and `(?i)ab(?-i:c)` synthlog x2.95 (c 4.27% against 0.25% and 0.46%). Both exceed the x2.44 that 2.60¶4 calls "the worst", which it states for three texts; synthlog is another log.
- `-e utf8 --analysis weblog`: `(?i)x/1234` x7.07 on synthlog and x5.34 on keyvalue, x0.17 to x0.79 on the other five; cause read as share, not counted.
- Two `memchr` of one byte in one search (`(a(?i)b)c`, `(ab|cd)e`, `(ab|ac){2,4}`: pre-check and offset skip both look for the same byte): no loss seen beyond share, and constant per byte on dense text.
- unanchored -> cover, `(?:(?<=b)|(?<=x))cd`: x1.00 on 7 files; the new form drops three functions and the tables.
- A class of three or more beside one byte: `[A-Z]e`, `[0-9]e`, `[A-Z] `: x0.08 to x0.68, one x1.04 (`[A-Z] ` on csource). `-fmemfn-simd` renders the same cost for `[A-Z]e` and `[0-9]e`. Class beside class: 5 patterns, no move.
- `--analysis=uniform`: 6 patterns, base, subject and deny identical.
- `e(?i:t)(\d+)y`: `REQ_BYTE` moves from `y` to `e` and the lone test for `y` stays (0.09/byte on texts without `y`, all trees).
- Cycles were taken on a shared box with no cleared window: direction only.

## End
CRITIC COMPLETE
