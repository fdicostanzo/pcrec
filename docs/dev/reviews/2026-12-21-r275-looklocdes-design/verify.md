# VERIFY: looklocdes-design (r275)


Own scripts: `R/verify/v*.py` (own driver, find-all over a text file, `perf stat -e instructions:u`, fill subtracted). A tree name M / S2 / TB is the binary used.

## V1 (SOUND-1): HOLDS
Three VM patterns, 2 / 4 / 8 KiB, millions of instructions (`verify/v1.py`, `v2.py`):
- `(?<=user=)(.*)host=\1`, `host=` + `user=`...: M 0.016 / 0.031 / 0.063; S2 39.7 / 159.2 / 637.0 (x4 per doubling). Row `no-scan`.
- mine, `(?<=serial:)([^#]*)zone\1`, `zone ` + `serial: `...: M 0.000 / 0.001 / 0.001; S2 25.0 / 99.7 / 398.7.
- mine, `(?<=token=)(.*)path\1`, `path ` + `token= `...: M 0.000 / 0.001 / 0.001; S2 28.4 / 113.9 / 455.4.
A lookbehind that is not longer in information than the consumed run does not move (`(?<=id:)([^#]*)zone\1` is `one-run`).

Is the fix enough? I found no new growth left behind by it.
- Byte landmark, VM: `(?<=user=)(.*)h\1` takes row 6 today (would take row 7 after the fix). It is quadratic on M ALREADY (39.4 / 157.9 / 631.0) and the same on S2: M asks the lone byte once, at entry only. Same for `(?<=user=)(.*)h(\w)\2`. So row 7 brings no new growth there.
- DFA `(?<=user=).*h`: row 7, linear on both (0.012 / 0.025 / 0.049 against 0.014 / 0.029 / 0.057).
- Hybrid `(?<=(user=)).*h` and forced prefilter `(?<=user=)(.*)h`: row 7, S2 better, linear. With `host=`: `no-restart`, unmoved.
- `holds` cannot bring it back: when the landmark's value sits in the lookbehind, each lookbehind hit is a landmark hit too, so M's re-ask did not end the search early either (argument, not a count).
Fix: right and enough by reading. The effect on the 15 VM movers was not counted (needs a build).

## V2 (SOUND-2): HOLDS
Own driver, and own second pattern `(?<=token=)(?:[a-z= ]|[a-z= ][a-z= ])*path(\w)\1` on `path#` + `token= ` x 40 (285 bytes): M rc 0, S2 rc -2 after 28,469 M instructions. SOUND's pattern: the same, M 0, S2 -2. libpcre2 (match limit raised to 4e9) returns -1, no match, on both, so M is right. V1's fix cures it.

## V3 (SOUND-3): HOLDS as a wrong row; the cost is small and mixed
Own pairs, one letter of the lookbehind changed: `(?<=jk)b\w.*k` is `holds` (run `6a6b62[..]`, the necessary `k` came from the lookbehind), `(?<=jz)b\w.*k` is `landmark-out`, unmoved. `(?<=pqmno)[cd].{2}pq` is `holds`, `(?<=pvmno)[cd].{2}pq` is `landmark-out`. SOUND's `(?<=qx)a.{3}x` pair: confirmed. So a value that is only in the lookbehind decides the row.
Cost, 3 searches of 1 MiB, M -> S2, M instructions (`verify/v3.py`): `(?<=jk)b\w.*k` on `jkbx\n` 85.6 -> 128.4 (x1.50), on `jkb ` 86.5 -> 35.4; `(?<=pqmno)[cd].{2}pq` on `pqmnoc ` 59.8 -> 62.9, on `pqmno ` 104.4 -> 22.6; `(?<=qx)a.{3}x` on `qxa ` 47.2 -> 59.8 (x1.27), on `qx ` 86.0 -> 42.0. Not a growth problem: every hit of the wide run also holds the landmark's value.
Fix (search only from `cons_lo` on, plus a negative pair as a test): right and enough. It un-moves these patterns, so their gains go too.

## V4 (TABLE-1 + PERF-3): HOLDS
`verify/v4.py`: 15 words of mine, 3 per script, on a paragraph I wrote per script, repeated to 1 MiB, find-all, 5 searches, M:utf8 against TB:utf8. Same matches on all 15.
**8 of 15 lose more than 5%, 4 gain more than 5%, 3 are even. Median x1.80. Worst x14.4.**

| script | word: after over before (byte before -> after) |
|---|---|
| Thai | `ตลาด` x14.36 (94 -> B8, 0.8% -> 28.2% of the text), `โรงเรียน` x1.97, `น้ำ` x7.82 |
| Hebrew | `ספר` x0.07, `ילדים` x2.68, `תודה` x1.80 |
| Russian | `книга` x1.00, `человек` x1.95, `рынок` x3.59 (BA -> BE, 1.0% -> 6.9%) |
| Japanese | `学校` x0.22, `テレビ` x0.15, `ありがとう` x4.49 (small: 0.5 -> 2.2 M) |
| emoji | `🎉` x1.00, `😂` x1.00, `🚀` x0.20 (80 -> 9A) |

Emoji depend on which one: TABLE's `😡` loses, none of my three does.
"u8rules counts any continuation byte as good": TRUE. `docs/dev/lanes/u8rules_report.md`, "Per-block check", "Class": "GOOD = every scanned byte is ASCII or a non-lead (continuation) byte; BAD = a scanned byte is the UTF-8 lead byte of C". The same report says the check "says nothing about how often the scanned byte occurs in actual subjects" and has "no timing".
Fix (TABLE's flat continuation rates, its bundle `u8flat`): on my 15 words x1.00 against M on every one, so no loss and no gain. `(?<=é)x`, `(?<=é)e` and `x86_64` search the same bytes as with the table. So it removes the harm and keeps the lookbehind repair, but gives up the literal gains (4 of my 15). Right as an option; it changes a ruled table, so it is the owner's. PERF-3's report-the-cost fix is needed either way.

## V5 (TABLE-2, TABLE-3, TABLE-4)
Own bundles in `R/verify/an/`, pattern `(?<=é)x`, `-e utf8`.
- **TABLE-2 HOLDS.** A column-1 comment between `analysis` and `freq`: refused, `[structure-attachment] ... nothing above it is open`. Indented comment, in the bundle or among the rows: refused, "a comment must start in column 1". A column-1 comment AFTER the last row parses (same digest `dfd200e9f5675d8f`), so an END marker is possible and only the opening one is not. The proposed fix (from the second `freq` line to the end) is right and enough.
- **TABLE-3 HOLDS.** `bo2` serves `byte` only. M: note printed, `byte-rate=none`. TB: no note, `default:dfd2...`. TB with the switch: `byte-rate=none` and still no note. Cause as stated (`chain_serves_enc`, src/parse/rxt_find.c:293, does not know the switch). The fix is right in shape; its reworded text must differ for the two cases, since "every rate reader takes its no-information answer" is false when the default answers.
- **TABLE-4 HOLDS** on the prototype. My own `-I d2 --analysis default` (own digest `62a94ed7...`) becomes `none` with the switch. The rule proposed (the store's `default`, by identity) matches `rxt_find.c`'s own "THE TERMINAL, BY IDENTITY". `--analysis default` reaching the shipped one also gives `none`, which that rule keeps.

## V7 (PERF-2, PERF-1 / RULE-1)
- **PERF-2 HOLDS.** `evidence/reg.py` builds five texts (`ENGLISH, NEW-dense, OLD-dense, LB-only, CONS-only`); the design prints three. My own re-count of the lookbehind-only class (lookbehind bytes + a space, 256 KiB, `verify/v7.py`): byte moves, 30 patterns: 6 better, 23 WORSE, median x131, max x238. Byte stays, 21 measured: 2 worse (`(?<=a)a(\w)\1` x2.18, `(?<=Content-Length: )\d` x1.14). I did not re-count CONS-only.
  No sentence discloses it. The nearest are "Texts are a two-byte unit repeated, except English-like (a 70-byte sentence repeated)" and "The dense texts flip the sign, as the tables show". Neither says a class was measured and left out. In size it is like the disclosed dense-in-new class (median 196), so it does not change the verdict; it changes what "newly picked" text looks like: just the key without the value.
- **PERF-1 / RULE-1 PARTLY.** The defect holds: the design's `(?<=ab)(?i:cdef)` is "x3.8" in one section and predicted "at risk: 0.8 to 1.5" in the cell table, on English, and x3.8 fed to the STOP row gives STOP. But it IS partly disclosed: "Of the 8 worse there, 7 are +6 to 8%; one, `(?<=ab)(?i:cdef)`, is x3.8", and "SPAN's two cells at risk can turn it to STOP; the first remedy is then the margin in row 9". Counts are also "signs, not verdicts" by its header. So "gives STOP already" is too strong; "the prediction contradicts its own count" is exact. Fix: print x3.8 as the prediction and predict STOP on this sentence, or pin a real text.

## V6 (TABLE-6, TABLE-7's confirmed part)
- **TABLE-6 HOLDS.** `mkanalyses.py`: `cnt[i] = asc[i] / ta * (1 - share)` for ASCII, and `for b in chr(c).encode("utf-8"): cnt[b] += share / len(assigned)`. So the 30% is a weight per CHARACTER, and each byte of a character gets the whole weight. Then `if g2: ... cnt[lead] = max(...)`, then `int(round(x * BIG))`, `BIG = 10**12`. From the shipped rows: non-ASCII bytes hold **72.2%** of the mass (0xF0 76,187 ppm, space 34,638). The design says only "at a 30% non-ASCII share" and "The other 70% is the byte block's own ASCII half, rescaled". C1 controls: the header says "non-control"; the code drops only `("Cs", "Co")`, so they are in. The 120- and 111-row differences were not re-counted. (TABLE-5's 76,255 ppm for 0xF0 should read 76,187.)
  Fix right and enough.
- **TABLE-7 (confirmed part) HOLDS.** Own bundle with `source ucd-16.0.0`: refused, "a provenance record must carry 'bytes' when parent == data and source != authored". `find_block_prior` (src/core/findings.c:548) is true only for source `authored` or fidelity `synthesized`. Note: that second clause is a way the critic missed: a named source WITH `bytes` and `fidelity synthesized` stays a prior, by reading (not run). `run_findings_tests.sh:539` skips `authored`, as said. The uprops sandbox (line 487 makes only `src/parse`, `src/core`, `src/enc`; `cp "$ROOT_DIR/$f" "$sab/$f"` over `--list-products`) would fail on `src/findings/default.rxt`, by reading.
  Fix: works; `fidelity synthesized` is an alternative that also keeps §12 checking the block.

## V8 (PERF-4(a), everyday lookbehinds): HOLDS
Six of mine, byte mode, find-all x3 on 1 MiB, M -> S2, same matches in all (`verify/v8.py`). English = the repo's guide, README, APPROACH; key=value and header text generated.

| pattern | row | English | key=value | headers |
|---|---|---|---|---|
| `(?<=level=)error` | holds, `r` -> `=` | x0.07 | **x2.23** (9,171 matches) | x0.61 |
| `(?<=host=)\w+` | no-landmark, `h` -> `=` | x0.06 | **x1.18** (36,000 matches) | x0.34 |
| `(?<=price: )\d+` | no-landmark, `p` -> `:` | x0.15 | x0.57 | **x1.97** (0 matches) |
| `(?<=Mr\. )[A-Z]\w+` | no-landmark | x0.79 | x1.00 | x1.00 |
| `(?<=Content-Type: )text`, `(?<=\$)\d+` | unmoved | x1.00 | x1.00 | x1.00 |

18 cells: 7 faster, 3 slower, 8 even. English never loses. On text made of keys the losses are real, and they include a pattern run on its own kind of text. PERF's 81-cell count was not repeated; mine points the same way. Fix (show such a case in the owner question): right and enough.

## V9 (PERF-5, PERF-6)
- **PERF-5 PARTLY.** Refuted for the listed cells: the cell table fixes a regime per cell before the data ("| cell | unit | regime | predicted |"). Holds for the rest: no number defines "common" or "dense"; no text file is named ("English log", "French text"); no row covers the same byte getting slower; the owner row has no size limit ("loses more than 5%, and `dense-in-new-byte` is not yet answered", then "GO | otherwise").
- **PERF-6 HOLDS.** The only words on method are "First match", "A 5% band." and "Before and after differ in one thing only". `grep -i 'noise|repeat|interleav|median'` finds nothing about timing runs; "one run" is said of the counts. `(?<=ab)c` is predicted "1.00 to 1.08" against a 5% stop. "STOP (RM) | any cell moves more than 5% either way" stands though RM's C is byte-identical.
Fixes right and enough; dropping RM's timing is the simplest.

## V10 (READY-1, READY-2, READY-3): all HOLD, by reading span.diff plus the stamps
- **READY-1.** Wide run, read from M under `--engine=vm`: `(?<=x)qzjv[a-z]*\d` = `78717a6a76@2` (pick `z`, consumed); `(?<=(foo))bar` = `666f6f626172@3` (pick `b`, consumed). Without row 8 both stop at row 9 with the consumed run. Replacements, `row` on S2: `(?<=z)ee*` prints `no-restart`, wide `7a65@0`, pick 122; `(?<=(zq))bar` prints `no-restart`, wide `7a71626172@0`, pick 122. Both picks are in the lookbehind and the landmark is in the wide run, so without row 8 they reach `holds` and take the wide run: a red.
- **READY-2.** Both patterns have run none and byte none on M, so `rs_holds` ends in `return b < 0` = true: the same wide run without row 7. Replacement `(?<=abc)\d --engine=vm -fprefilter`: S2 `no-landmark`, run `616263[30-39]@1`, hybrid; M none. Without row 7, row 8 gives the consumed run: a red. Right.
- **READY-3.** S3484's plant is `(true ||` in the engine clause; its witness `(?<=foo)bar --engine=vm` then falls to row 6, which takes the wide run too. Silent. BUT this depends on V1: with row 6 deleted, the witness goes to row 9 (pick `b`, consumed) and the plant shows again. If SOUND-1's fix is taken, READY-3 needs no fix.
  Also after SOUND-1's fix the design's `no-scan` test `((?<=qz)e)\1` becomes a second `holds` test.

## V11 (READY-4, READY-5, READY-6): all HOLD
- **READY-4.** Own match of `l3d27_listing.tsv` against the mover list, with S2's run read for each: config `def`, byte: **15 rows on 13 patterns** change. Confirmed by compile: `(?<=ab)cd` `6364` -> `61626364`; `(?<=foobar)\d*x` none -> `666f6f626172`, K -6 (`run_facts_checks.sh:1180` expects `none`); under `-fprefilter`, `(?<=abc)\d` and `(?<=xy)\w+` none -> a run. The SPAN section names no suite run and no red.
- **READY-5.** `rate:none(utf8)` lines: 1 + 20 + 32 = 53. TB's listing of `(?<=a)(b)\1x -e utf8` reads `rate:builtin-prior`. `run_rxtsource_tests.sh:5338` expects "one 'freq'". The design lists both suites under "Not reached".
- **READY-6.** S3485's reach line needs `req_whole_run` `none` under utf8; TB lists `6162`. Neither filter prints S3485, S3450, S458 or S1094-S1097. Reach lines with `-e utf8`: 86, as said.
Fixes right. For READY-4 the cheapest step is to run the suites on the S2 prototype.

## V12 (READY-7, READY-9, READY-10, READY-12): all HOLD
- **READY-7.** The design has no hit for `axes.def`, `FLAGS_KNOWN`, `list-axes` or `AXES_PIN`; `CHANGELOG` appears only about freed bits. In the tree: `defo.flags = pcrec_flags_masked(defo.flags, PCREC_FLAGS_KNOWN)` (compile.c:2245); `AXES_PIN=317` (run_registry_tests.sh:761); run_axes.sh:362 "no candidate row carries its bit".
- **READY-9.** Design: "a unit check that calls the fact on a fresh attempt". facts.c: "internal error: pattern fact '%s' asked before its epoch (E%d) was sealed", reached before any guard in the choice. So it errors with the guard removed too. Fix right: ask after `pcrec_facts_seal_e2` (compile.c:3322), and require the guard's own words.
- **READY-10.** Design names `tests/lookaround/d27_l1/check_listing`. No hit for `harness` or `restore` in that script or in any `d27_l*` table. Restored arms are asked for only by `--harness=restore=` in run_facts_checks.sh. Fix right.
- **READY-12.** Design: "S1707, S1712, S3405 at the moved predicate". Anchors: S1707 `if (!s->forward) return false;`; S1712 `if (cx->req_handoff_dropped && cand_finish_of(cx) == CAND_ROUTE_VM) return false;`; only S3405 has `if (!req_k_reentry_sound(s->d, k)) return false;`. S494 anchors on `return cx->job->fit.chosen == ENGM_DFA || cx->job->fit.prefilter;` and S474 on `RB_ROW_SCAN(i, w, rn_choice_rows,`, both in lines RM changes; the design names neither.

## V13 (RULE-2, RULE-3, RULE-6)
- **RULE-2 PARTLY.** The fact holds: `foo\d+bar -e byte`, TB equals M; TB with the switch gives run `666f6f[30-39]@2`, byte 111 against M's `[30-39]626172`, byte 98 (`status=\w+ x` moves too). Goal 5 as worded ("the C is byte-identical to the C before the unit") is false for `-e byte`. But the behaviour is disclosed: "the switch silences the built-in default for either encoding" and "Under `-e byte` it also gives tests a way to NONE that they do not have today". So a wording defect in goal 5 plus an owner-briefing line, not a hidden effect. The second of the critic's two fixes is enough.
- **RULE-3 HOLDS.** Note, "Order": "The table's numbers wait on `six-table-run` or a ruling to go without"; and "REQ-OPEN `six-table-run`. ... has no result on record". Plan [UTF8-RATE] `next:`: "read its result (none recorded here), then design the table (ship, re-pin, timing)". Design: "Numbers can be swapped", "No result is recorded in the bench's outbox as of 2026-12-21"; its Order says "then TABLE and SPAN in either order", with no gate, and the owner gets one question, not this one. The outbox's last entry is O-130 (12-15) and has no hit for the tables. V4 makes this gate matter: request I-192 asks for exactly the per-script slow cells found there. Fix right.
- **RULE-6 HOLDS.** Plan row: "the byte-encoded-over-UTF-8-text gap has no prior"; trigger "must serve byte-encoded compiles on UTF-8 text, or a priced row on NONE". Design: "**Closes:** [SPAN-PICK-UTF8]". The new block serves `when utf8` only. Fix (re-scope) right.

## V14 (PERF-8): HOLDS
`-e utf8`, find-all x3, M -> TB, same matches, English = the V8 text:
- `x86_64` (`4` -> `x`): **x3.12** on English (0.4 -> 1.1 M, small in absolute terms), x0.09 on key=value.
- `jquery` (`y` -> `q`): x0.25 and x1.00. `\d+ms`, `utf8`: unmoved, x1.00.
- `(?<=é)e` on a French paragraph of mine, 18,288 matches: 10.1 -> 18.3 M, **x1.82 worse**; the design predicts "under 0.5".
So an ordinary ASCII pattern can lose far over 5% on English, and the French cell is not safe. Fix right.

## Notes for the coordinator
- PERF cites `reg2_byte.log` and `regS2_*.pkl` in the lane's scratch, which COMMON.md puts out of bounds. I did not open them; PERF-2 rests on my own re-count above.
- Interactions: SOUND-1's fix cures SOUND-2 and READY-3 and retires the `no-scan` test. TABLE-1's flat table would also change TABLE-6, TABLE-10 and the digest pins, so rule on it first.
- One run per count, instructions only. No timing. No plant was built.

VERIFY COMPLETE
