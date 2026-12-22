# COST findings, round keep-code

## Findings

### COST-1 CONFIRMED. The compiler asks the same presence question 18 more times; everyday patterns compile x1.04 to x1.35 slower, and the switch does not give that back
Severity: speed (of the compiler; no emitted byte). Effort: small. Blast radius: every pattern whose PRESENCE slot gets past `dominated`, moved or not.
Where: src/gen/emit_dfa.c:10059 `req_lone_test_applies`. It allocates an `mf_class` and calls `req_pres_ask(cx, NULL, cls)`. `req_untestable_applies` (:10075) and `req_set_leads_applies` (:10093) then ask exactly the same question (same site, NULL proof) and each throws the reply away. The slot is evaluated many times.
Input: `user=[a-z]+;host=[a-z]+` with `-e utf8` (its req-admit answer does not come from the new row).
Command: callgrind on both compilers (COST/b/cg.base, COST/b/cg.subject), callers of `req_pres_ask`.
Observed: BASE 18 calls from dominated, 18 from untestable, 18 from set-leads, 30.0 M instructions in all. SUBJECT the same plus 18 from lone-test, +10.75 M; `req_pres_ask` 42.3 M, 41% of the compile (33% before).
instructions:u and peak RSS of one compile, BASE / SUBJECT / SUBJECT with the switch (COST/b/comp2.py):
| pattern | enc | instructions | memory | with --memfn=no-lone-byte |
|---|---|---:|---:|---:|
| `<[^>]+>` | byte | 45.1 M -> 60.9 M, x1.35 | x1.18 | x1.00 |
| `foo\d*,` | byte | 65.8 -> 84.1, x1.28 | x1.17 | x1.00 |
| `<[^>]+>` | utf8 | 70.1 -> 83.1, x1.19 | x1.19 | x1.19 |
| `(?:GET\|POST) /[^ ]* HTTP` | byte | 129.0 -> 152.6, x1.18 | x1.15 | x1.17 |
| `(\d+)-(\d+)` | byte, utf8 | x1.17 | x1.13 | x1.17 |
| `user=[a-z]+;host=[a-z]+` | byte, utf8 | x1.13 | x1.08 | x1.12 |
| 50 needed bytes with `[ ]*` between | utf8 | 218.0 -> 288.8, x1.33 | 12.4 -> 18.9 MB, x1.53 | |
| 200 needed bytes, the same | byte | 2350 -> 2746, x1.17 | 29.8 -> 49.9 MB, x1.67 | x1.15 |
In the two byte rows whose switch reads x1.00 `dominated` used to end the walk; there the extra is the now-emitted route.
Expected: one ask, its reply read by the three shape rows (and by the later readers with a NULL proof). That would make the compile cheaper than BASE's. The design and the spec state no compile price.
Not a growth: see PROBED-AND-HELD.

### COST-2 CONFIRMED. Ordinary sparse text goes above x1.65, and the design's real-file table does not show it
Severity: doc (the stated x2 limit holds). Effort: one table row. Blast radius: the D221 bar (a NAMED timing cell above x1.65 goes to the owner).
Where: R/design.md "What moves, and what it costs" (worst real cell x1.62) and docs/spec/tuning.md 2.59 p3 ("x1.62 at worst" for 27 patterns over 7 files).
Input: 4 KiB of text without the pattern's first byte, then one match. Single search, byte mode, SIMD off. Command: `python3 COST/b/ratio.py byte`, column `4k+m`.
Observed, BASE -> SUBJECT: `(?m)^a` x1.83, `(?m)^a$` and `(?m)^a+$` x1.82, `(?m)^ab*c` x1.82, `(?<=ab|b)a` x1.75, `(?<=\x00\xff)z` x1.74, `\B(?<=bc)d` x1.73, `(?<=qz)(?:a.|.a)` x1.71 (630 -> 1077 instructions), `[ab]*(?<=b)a` x1.69, `[a-]{1,2}(?<!a)b` x1.67, `(?<=@)\w+\.` x1.65, `</?\w+>` x1.62, `foo\d*,` x1.58. The same in -fmemfn-simd. In utf8 few of these 29 move and the worst is x1.61, but the random attack found x1.85 there (`foo[^#]*q[a-z]*;` on 4 KiB of `te` and one `;`).
At 64 KiB with only the needed byte at the end nearly all movers read x1.98 to x2.00. The bullet under the table names one such text (`foo\d*,`, x2.00), so the limit is stated; that many patterns come near it on sparse text of a few KiB is not. Exceptions at 4 KiB: `<[^>]+>`, `\([^)]*\)`, `\[[^\]]*\]`, `key=[^;]*;`, `q=[^&]*&` read x1.02 there. A bench cell of this shape will trip x1.65.
Also: "about x1.1 on text dense with matches" is a mean. `(?m)^a` on lines `a` reads x1.28 a search, x1.19 find-all; on short random texts up to x1.32 (design's worst dense cell x1.26, worst per-line cell x1.24).

## PROBED-AND-HELD

- **The x2 limit.** 29 patterns (26 of them move in byte mode), 4 settings (byte, utf8, byte+SIMD, utf8+SIMD), 471 texts each: empty, one match, match then 4 KiB, 4 KiB then match, 64 and 256 KiB with the byte last, dense, one per ~60 bytes, 460 random texts of up to 40 bytes or so; single search and find-all. Worst x2.00 (24,713 -> 49,346). None above x2. No answer moved.
- **Random growth attack.** 210 generated patterns (lookbehind, lookahead, negative lookahead, \K, `$`, alternation, VM hybrids), of which 55 move; 1,540 cells at 1, 2, 4 KiB, single and find-all, three settings: 0 newly growing, 2 growing in both trees, worst ratio x1.85.
- **"Each test stops inside the next match"** holds for what I tried. A byte that only a lookahead needs did not become the lone pick in these: `foo\d*(?=[^;]*;)`, `foo\d*(?=[a-z ]*,)`, `foo\d*(?=,x)` are `dominated` in both trees. `foo\d*,(?=[^;]*;)` find-all is quadratic (x3.9 a doubling) in BASE and SUBJECT alike, x1.001 at 4 KiB: the lookahead itself reads that far. \K (`foo\d*,\K`, `foo\K\d*,` by rx_next) linear, x1.08. The last search of a find-all reads to the end once.
- **Restarts.** In the VM hybrid `foo\d*,(?!.*z)` the memchr stands before the retry loop, so it runs once a search; same growth as BASE (x3.94), ratio x1.000.
- **Searches BASE answers without reading the text:** `\Gfoo\d*,`, `\Gfoo[a-z ]*;`, `(?:\Gfoo|\Gbar)\d*,` stay `one-attempt`; `foo\d{0,3},$` and its alternation stay `rev-end`. Constant instructions in both trees. So a caller that searches from many offsets pays nothing new there; elsewhere a no-match search reads the whole text in BASE too.
- **Handoffs lost: none.** In the coordinator's byte and utf8 movers REQ_HANDOFF is equal in every row (29 and 51). By reading: `pres_lone` needs P2 to hold, and then BASE was `dominated` and handed nothing over.
- **rx_next_n and substitution** were not run separately; by reading they call the same rx__search once a match.
- **Loop bounds (finder.c).** `fd_index`: FD_NROWS, twice a call. `fd_run_bytes`: run length x 32, once a call, over the extent or the run. PL's extra P2 ask: once a call (one pick). The rest of fd_pres stays linear in spans (at most 257).
- **Compile growth, BASE against SUBJECT, both encodings** (COST/b/comp.py): run of 1000/2000/4000: +81/+82/+84 M instructions (constant), x1.04 -> x1.01; `foo[a-z]{0,k}\d*,` at 500/1000/2000: +15.9 M each; 100/200/400 alternatives: +6.8 M each (utf8 +14.3 M, x1.21); utf8 with 20/40/60 needed bytes: +41/+62/+80 M and +3.2/+5.1/+7.4 MB. No new growth; the constant is COST-1.
- **Printed figures re-run.** K199 loads 2,044 / 4,095 / 8,190 against 1.49 / 5.98 / 23.9 M: exact. "Not cured": 47.95 / 766.7 / 12,271 M at 4/16/64 KiB: exact, with `d ` as the ending. With `d` as the very LAST byte the pattern matches and the search is linear (82,719 / 329,571 / 1,317,260), so "one `d` at the end of the text" holds only where something follows it. `(?<=key=)[a-z]+[^#]*d[^#]*;(?:$|^)` on `key=ab ;`: x4.00 a doubling, both trees. The "really compared" witness: 7.37 / 29.7 M -> 4,082 / 8,190: exact. CHANGELOG "about 160 times": x155 at 64 KiB. `foo\d*,` on 256 KiB of `a`: x1.99. NOT re-run: x0.70 and x1.62 over the 7 real files (the files are not in the kit).

## End

CRITIC COMPLETE
