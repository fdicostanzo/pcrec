# CRITIC SOUND: looklocdes-design (r275)

## Findings

### SOUND-1 Row 6 `no-scan` makes a linear VM search quadratic
CONFIRMED. Severity: speed (goal 2, and the census stop "1 newly growing pattern"). Unit SPAN; design section SPAN, row 6; R/evidence/span.diff `rs_no_scan`.
Input: `(?<=user=)(.*)host=\1`, `-e byte`, engine auto (VM, no prefilter), text `host=` then `user=` repeated (find-all from 0). Counted loads at 1, 2 and 4 KiB:
- M: 1,846 / 3,691 / 7,381 (x4.0). S2: 621,794 / 2,504,309 / 10,051,589 (x16.2).

Same with `(?<=Subject: ).*(Re): \1` on `Re: ` + `Subject: ` repeated: 1,026/2,052/4,104 to 179,587/710,200/2,824,102; and `(?<=therein).*quux(\w)\1` on `quux ` + `therein ` repeated: 1,037/2,061/4,109 to 199,269/791,781/3,156,453.
Command: `python3 -I R/SOUND/g4.py`, `python3 -I R/SOUND/g3.py`.
Why: row 6 takes the wide run on every VM without asking what the consumed run was doing. M keeps the run `host=` at an unbounded distance and asks for it again after each failed attempt, so the search ends once the last `host=` is behind (FIRST's row `handoff-attempts-unbounded`, src/gen/emit_dfa.c:10380). S2 takes `user=`, and that end is lost: every `user=` starts an attempt whose `.*` reads to the end. The same switch turns `handoff-attempts` into `handoff-attempts-entry` where a necessary byte is no longer in the run (`req_parts_in_whole`, emit_dfa.c:10281).
`landmark-out` (row 11) is the row that protects this, and row 6 stands before it. The DFA twin `(?<=therein).*quux` lands on `landmark-out` and is unmoved.
"0 growing" in item 10 is true of the 55 corpus movers only; the corpus has no such shape.
`--engine=vm` has the same growth on M today (199,269/791,781/3,156,453), so row 2 has an old bug of the same kind; SPAN brings it to default compiles.
Smallest fix: delete row 6. Give row 8 the condition "has a forward scan AND cannot restart", so a VM goes on to rows 9, 10, 11. `((?<=qz)e)\1` should still move, by `holds`. Re-run the 15 VM movers. Add the `user=` pattern as a growth cell.

### SOUND-2 Row 6 turns an answered search into a give-up
CONFIRMED. Severity: answer (goal 1). Unit SPAN; same cause as SOUND-1.
Input: `(?<=therein)(?:[a-z ]|[a-z ][a-z ])*quux(\w)\1`, default options, text `quux#` + `therein ` x 40 (325 bytes). M: `rx_search` returns 0 (no match). S2: returns -2 (`PCREC_ERR_STEPS`).
Command: `python3 -I R/SOUND/giveup.py`.
The source comment above `handoff-attempts-unbounded` states the direction allowed: "a give-up may become the unbounded answer, never the reverse". SPAN does the reverse, on a default compile. The answer checks compare matching with libpcre2 on short subjects, so none reaches a budget.
Fix: SOUND-1's. If any VM mover that drops the consumed run stays, the design must say that a search may newly give up, and tuning.md must too.

### SOUND-3 Row 10 `holds` accepts a landmark found only in the lookbehind
CONFIRMED (the row is wrong); the cost is a choice against the design's own rule. Severity: speed / design. Unit SPAN; design section SPAN, row 10; R/evidence/span.diff `rs_holds`.
The row says the wide run "contains the consumed landmark". It searches all of the wide run, so a byte or stretch of the same value inside the lookbehind counts, though the match's own landmark, further on, was dropped.
- `(?<=qx)a.{3}x`: row `holds`, run `717861`, moved. The kept `x` is the lookbehind's; the match's `x` at distance 4 is gone. `(?<=qz)a.{3}x`: row `landmark-out`, unmoved.
- `(?<=qxyzw)[ab].{2}xy`: `holds`; run `xy` at 3 replaced by `7178797a77[6162]`. `(?<=qvyzw)[ab].{2}xy`: `landmark-out`. On `z ` repeated, 4 KiB: 8,192 loads to 24,560.
- `(?<=kz)a\w.*k`, `(?<=qk)a\w.*k`: `holds`; the required `k` is no longer asked at all. `(?<=qz)a\w.*k`: `landmark-out`.

Command: `python3 -I R/SOUND/rows.py 'byte (?<=qx)a.{3}x' 'byte (?<=qz)a.{3}x'`.
Smallest fix: look for the landmark only in the wide run's consumed extent `[cons_lo, cons_hi)` plus what follows it (from `cons_lo` on). Add one of the pairs above as the row's negative test: none of the planned tests or sabotage rows can see this.

### SOUND-4 "Naming an analysis never reaches row 5" is false
CONFIRMED. Severity: doc. Unit SPAN; design section SPAN, "Which compiles reach it".
Input: a bundle that serves `byte-rate when byte` only (R/SOUND/an/byteonlyb.rxt), `-e utf8 -I R/SOUND/an --analysis byteonlyb`, pattern `(?<=foobar)\d*x`. S2 prints row `no-rate`, C equal to M. Command: `python3 -I R/SOUND/rates.py`.
The chain does end in `default`, but `default` serves no utf8 rate until TABLE lands. After TABLE the same bundle with `-fno-default-rate` gives no rate again (read, `find_derive_byte_rate_status`, src/core/findings.c; not run). The behaviour is right; row 5 covers it, because it tests the served rate. Only the sentence is wrong.
Fix: say "a named analysis reaches it when no bundle on its chain serves the encoding and the default does not either, or is switched off". The bundle above is also a test of row 5 that needs no switch.

### SOUND-5 The second half of row 7 can never hold
SUSPECTED (an argument from the code, no counter-example found; a build could count it with a trap). Severity: maintenance. Unit SPAN; row 7, "or its run has none and the wide run keeps a consumed position"; `rs_no_landmark`, first branch.
Row 7 is reached only when `req_keeps` is true. BACK's judgement (`rb_top_landmark_free`, src/facts/req.c) already says "landmark-free" whenever the root's own run has no bound and BACK keeps a consumed position. Case by case:
- the consumed candidate is the root's run with no bound: then BACK has an empty consumed extent, or row 3 took it;
- it is AHEAD's run with no bound: AHEAD was let in only because the root had no landmark, or a run with no bound; the first makes row 3 fire, the second is the case above;
- the wide candidate is AHEAD's: then the first pass took it too, and the two are equal (row 1).

All row 7 movers in cen_S2_byte.tsv have an unstated consumed run ("none@"), the first half.
Fix: drop the half, or give the pattern that needs it. No planned test covers it, and the sabotage "row 7 disabled" would pass without touching it.

### SOUND-6 A lookbehind of 32 bytes or more never gets its rare byte searched
CONFIRMED. Severity: doc / speed (goal 3). Unit SPAN; rows 10 and 11, item 6.
The run keeps 32 positions and the lookbehind fills them first. At 32 or more no consumed position is left, so `holds` can hardly be true and row 11 keeps today's run.
`(?<=[a-z]{33}q)ab` (byte): row `landmark-out`, still searches `b`, not the rarer `q`. `(?<=日{12})ab` (u30, 36 bytes): the same. In UTF-8 that is 11 three-byte characters.
Command: `python3 -I R/SOUND/shapes.py`. Safe, and today's code. But item 6 says only that the far end is clipped, as if nothing else followed.
Fix: say it in item 6 and in the switch's tuning.md section, as a limit, with one of these as a named test. Do not build a wider run for it.

## PROBED-AND-HELD

Witness lengths: patterns from 7 characters up (`(?<=qz)e`); subjects of 0 to 13 pieces, from length 0.

- **No wrong match found.** 17 moved patterns (11 byte, 6 u30), M against S2 with ASan and UBSan, 4,000 subjects each: `rx_search` at every start offset (utf8: also offsets inside a character, and invalid bytes), `rx_match` and `rx_match_caps` at every position, and a find-all loop with captures. 1.5 million cells, all equal. The same 17 against libpcre2 (`ans`): 0 differences. Shapes: lookahead behind (`(?<=qz)ab(?=cd)`), several lookbehinds, alternation of lookbehinds, caseless, `(?s)` gap in the lookbehind, `$`, `\b`, newline in the lookbehind, a hybrid (`(?<=(foo))\d*x`), backreference VMs, u30 literals, classes and caseless. `\K`, `\G`, `^` shapes land on `no-restart` and do not move. Give-ups are SOUND-2.
- **Rows 1 to 4 are RM, by construction.** RM's rule is "admit BACK if no re-entry is predicted or it is landmark-free, else not"; rows 2, 3 and 4 say the same, and row 1 only fires on equal records. So the switch gives M's C for any pattern.
- **The switch, tested off the census's settings.** S2 with PROTO_DENY=1 against M: 21 compiles with one unusual flag each (`--engine=dfa`, `-fno-scan-edge`, `-fno-rev-end`, `-fno-landmark-walk`, `-fno-hyb-reseed`, `-fno-start-set`, `--tune=2`, `--no-captures`, ...) over 10 patterns: 21 equal; one more was refused by both.
- **The new guard.** 0 internal errors in every compile above, plus `(?!)`-dead patterns, `^`/`\A` attempt machines, a spliced call, a 60-fold counted repeat, and `--emit-facts` on a VM. Facts asked early (scan edge) come after the forward machine is built (src/core/compile.c, the `pcrec_scanedge_dfa` call).
- **AHEAD in each candidate.** `keeps` is judged on BACK against the root's own run in both passes, because BACK is the first row; so it describes the right candidate. `(?<=foo)\w*ab(?=xyz)`: the wide run is `foo`, loses `abxyz`, and row 11 keeps `abxyz`.
- **Row order.** Neighbours with the same outcome (2/3, 4/5, 6/7, 8/9) cannot be told apart by any pattern. The orders that matter: 3 before 5 (17 corpus patterns, the design's own count, not re-counted), 5 before 7 (`(?<=Content-Length: )\d` without rates), 7 before 8 (`(?<=(foo))\d*x`), 7 before 9, 9 before 10 (`(?<=ab)ab`). 6 before 9 to 11 is the wrong order: SOUND-1.
- **Growth on the DFA and the hybrid.** Loads at 2, 4, 8 KiB over 11 moved patterns, 1 to 4 texts and 1 to 3 prefixes each: no new growth on a DFA or hybrid. All new growth is row 6's.
- **No-rate routes.** `find_derive_byte_rate_status` is the one source; row 5 reads its result, so `-e utf8` alone, a chain with no block for the encoding, and the switch all land there. A block that counts nothing is refused at the ask, never NONE. `-fno-req-byte` and `-fno-req-run` empty the run before the choice is asked.
- **Flat and odd rates.** All 256 equal: ties go to the last position, `(?<=qz)e` and `(?<=é)e` stay (`nothing-rarer`); `(?<=foobar)\d*x` moves by row 7. One byte counted, the rest at the floor: `(?<=é)日` stays; `(?<=zq)q`, `(?<=qz)e`, `(?<=qe)rr` move with 0 differences from libpcre2.

## Not checked

- TABLE and SPAN in one binary (none exists; u30 stood in), and `-fno-default-rate` with a named analysis that has no utf8 block (read only).
- Variables, callouts, `--subst`, `.rxt` compounds and `--part-*` compiles.
- Whether a `tagged` forward machine swapped in after the run is chosen can lose `primed`. NEXT asks the predicate again, so it could cost a re-entry, not an answer.
- The 15 VM movers re-read under SOUND-1's proposed row order (needs a build).
- RM's guard called on a fresh attempt from a unit test.

## End
CRITIC COMPLETE
