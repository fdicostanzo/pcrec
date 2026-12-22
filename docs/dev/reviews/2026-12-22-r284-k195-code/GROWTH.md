# GROWTH: critic round k195-code

All numbers are `kit.py cost` instructions:u (process minus empty run), `--features all`, gcc -O2, single runs. K = `python3 R/kit/kit.py`.

## Findings

### GROWTH-1 CONFIRMED, speed (major). NEW in SUBJECT: linear in BASE, QUADRATIC in SUBJECT. A frame-backed span scan is not charged
`K cost --pat '(?>a|ab)e[^q]*c|x(?=[^q]*c)y' "b'abe'*40+b'x'*N+b'c'"` (all answers 0; libpcre2 agrees, asked at N=4000)

| N | BASE | SUBJECT | SUBJECT `-fno-prefilter` |
|---|---|---|---|
| 4000 | 4.30 M | 46.6 M | |
| 8000 | 8.54 M | 184.1 M | 417.8 M |
| 16000 | 17.0 M | 732.1 M | 1,667.7 M |

BASE x2.0, SUBJECT x4.0 per doubling; x43 dearer at 16 KB. Same shape with `x(?>[^q]*c)y` (8.76 M vs 728 M) and `x(?!x[^q]*c)y` (17.0 M vs 558 M).
Reached: 40 `abe` re-asks pass 16 lengths; with 10 the two trees agree (4.47 M). The possessive variant `x(?=[^q]*+)y` is charged and is linear and cheaper than BASE (17.0 M vs 8.5 M): the control that isolates the premise.
Mechanism: the attempt at each `x`, a start the prefilter skips, scans `[^q]*` to the end, gives back one byte, matches `c`, and the lookahead or atomic cut discards the ONE frame. Charge about 3 units, cost N bytes. So `owed` (N) pays for about N/3 attempts of N bytes each. The rule stated at emit_vm.c:3752-3765 ("scanned, then RETREATED: NOT CHARGED, its iterations pop 1:1") holds only when the retreat is complete; a cut after a partial retreat leaves the scan uncounted. That hole is in BASE's work budget too, but there it only made a give-up late; `vm_emit_search_bounded` (emit_vm.c:13254ff, `spent`) now uses the counters as a cost METER.
False texts: tuning.md 2.35 para 2a ("each unit of backtracking or work paying for one byte", "bounded number of subject lengths beyond what its attempts cost" is about reads only and hides this), and the emitter comment "one for each backtrack or work unit".
Fix direction: the paid attempts must be metered by bytes examined, not by the budget counters. Charging the scan where it is cut would also move the caller's work budget (a give-up move, D49), so a separate meter, or ending the bounded mode when paying is dearer than asking, is safer. Effort M.

### GROWTH-2 CONFIRMED, speed (major). NEW: line-anchored patterns, linear in BASE, cost x5 to x190 in SUBJECT. The ATTEMPT-route prefilter reports `subject_length` as what it read
`K cost --pat '(?m)^(?>foo|foobar)baz' "(b'foobarbaz'+b' lorem ipsum dolor'*8+b'\n')*400"`: BASE 132,136, SUBJECT 2,731,711 (x20.7).
`(?m)^(?>a|ab)c` on 200 lines `abc`+`x`*2000: 88,090 vs 16,787,557 (x190); `x`*200: 54,410 vs 1,715,003 (x31); `x`*20, 400 lines: 87,412 vs 445,726 (x5).
Find-all, 20 matches among 620 lines: 219,378 vs 675,966 (x3.1).
Mechanism: `vm_plan_reseed` (emit_vm.c:11534) sets `prefilter_read = "subject_length"`; only `emit_unanchored` (emit_dfa.c:15809) narrows it. `emit_attempt` does not, so each call is booked as reading to the end though it read a few bytes past its answer. After about 17 failed candidate lines the search enters `rx_search_bounded` with `owed` near n and makes a VM attempt at every byte the prefilter's `memchr('\n')` used to jump. No re-read existed here: K195 does not apply to this input.
With GROWTH-1 it is also quadratic: `(?m)^(?>a|ab)c|^x(?=[^q]*z)y` on `(b'abc\n'+b'x\n'*20)*k+b'z'`: k=200 0.35 M vs 173.9 M; k=400 0.70 M vs 768.9 M.
Fix, tried by hand on the emitted C: report `scan_position`, which is in scope at `emit_attempt`'s success (emit_dfa.c:17793). Whole process 2,864,135 -> 263,355 on the first cell. Effort S. The `rev-end` bodies also keep `subject_length`; they do read from n down to the answer, so there it is right or a safe over-count (not separately measured on a linear BASE cell). The comment at internal.h `prefilter_read` ("true of every walk") is true as an upper bound only, and an over-count is not free. No (?m) cell is in gate_growth.py's `reread` rows I read (CHECKS).

### GROWTH-3 CONFIRMED, speed / doc. K195 is still quadratic, and x3.4 DEARER than BASE, where paid attempts stop on the ALLOWANCE; the spec names only frame storage
`K cost --pat '(?>a|ab)e[^q]*c|x(?:[abex]|[abex][abex]){16}y' "b'abex'*N+b'c'"`: N=1000 72.9 M vs 243.8 M; 2000 290.8 M vs 986.2 M; 4000 1,161.6 M vs 3,966.5 M (x4.0 per doubling in both).
Each `x` attempt burns all of `owed`, then the prefilter is asked and reads to the end again. One wasted allowance plus one full read per four bytes, none of it charged to the call's budgets, so no give-up ever stops it. The spec sentence is literally saved by "beyond what its attempts cost", but it reads as a bound on the search; limits.md 3.1 para 3 "an allowance of their own, at most a small multiple of the subject's length" is false as a total per search (it is per attempt). Same double payment on a pattern whose VM is quadratic by itself: `[a-z]*(?>x|xy)z$` on `b'xyz'*8000` 31.9 G vs 50.7 G (x1.6). Effort: S for the text; M for a rule (for example, after k allowance stops, go back to asking).

### GROWTH-4 CONFIRMED, speed / doc. The frame-storage exception is as narrow as 63 frames on a two-tier artifact
`(?>a|ab)e[^q]*c|x(?:xw?|v)*y` (RX_FAST_FRAMES 63) on `(b'abe'+b'x'*70)*k+b'c'`, k=200/400/800: SUBJECT default entry 39.3 / 155.4 / 617.9 M (x4, BASE 39.0 / 154.8 / 616.9 M: no gain from the fix). The same calls with caller buffers (`--mode in:20000:20000`): 49.3 / 119.7 / 267.1 M (x2.2).
`rx_search_bounded` is handed the FAST tier's arrays when `!pl->small`, and a paid attempt's frames-out is swallowed instead of escalating, so any skipped start nesting past about 63 frames restores K195 on `rx_search`. The text attributes it to "frame storage" with an example whose depth grows with n (`(?>ab+|(?:a|[ab][a-z])*a)$`, re-measured x4, 833.6 vs 864.2 M). Already so in BASE; the fix misses it. Option: on the first paid frames-out in the fast tier, return FRAMES so the existing escalation runs the search once on the deep tier (cost: one repeat; the deep call must answer as before). Effort S-M.

### GROWTH-5 CONFIRMED, speed. The find-all form of the class is untouched (already so in BASE)
Each `rx_next` asks the prefilter afresh with no memory of what the last call read.
- No failed attempt at all: `K cost --mode all --pat 'a(?:(?>b|bc)d[^q]*)?' "b'abcd'*N"`, N=1000/2000/4000: 12.4 / 48.8 / 193.5 M in both trees (x4); `-fno-prefilter` at 2000/4000: 0.59 / 1.16 M. x167 at 16 KB.
- With re-asks: `(?>a|ab)e[^q]*c|z` on `b'abeabeabeabez'*k+b'c'`, k=100/200/400: BASE 6.0 / 23.7 / 93.9 M, SUBJECT 6.0 / 23.6 / 93.6 M; `-fno-prefilter` at 200/400: 0.18 / 0.35 M.
- The 16 x subject_length threshold is per call and ignores the start: `(?>a|ab)+c|z` on m blocks `(ab)^h cz` (h=256/512/1024, m=16/32/64, n=8 K/33 K/131 K): SUBJECT 31.0 / 241.3 / 1,904.7 M = BASE (x7.8 for n x4, that is n^1.5). Bounded by about 16 n per match, so m matches may read 16 m n.
The spec does say "per search call: a find-all's calls each have their own". K195 should therefore not be closed as a class: this half needs its own K entry. Effort: S to record, L to fix (state in the iterator).

### GROWTH-6 design. Sibling sites of "a filter asked again with no memory of what it has read" (D203)
Grep: 4 emitted prefilter calls in emit_vm.c (13326 bounded re-ask, 13927 fixed retry, 13981 adaptive retry, 14059 first call); 16 emitted loop heads by a rough grep of memfn/src.
| site | still occurs? | evidence |
|---|---|---|
| fixed and adaptive retry | bounded, except GROWTH-1, 3, 4 | above |
| iterator (`rx_next`, new first call per match) | YES | GROWTH-5 |
| `--fno-step-budget` artifact | YES, stated in the spec | `(?>a\|ab)*c`, `ab`*2000/4000: 53.2 / 211.1 M in both trees |
| DFA attempt route's own restart per line | YES, no VM involved | `(?m)^(?:[^q]*z\|w)y`, `x\n`*2000/4000+`zqy`: 32.2 / 128.3 M in both trees |
| DFA find-all | YES | `ab(?:c[^q]*d)?`, `abc`*2000/4000: 36.5 / 145.0 M in both trees |
| unanchored DFA re-entry, landmark walk | bounded by a kept reach (K192, `lmwalk_reach`) | read, not measured |
| compound artifacts, checker products, memfn kit loops | NOT EXAMINED beyond the grep | open |
Mechanism: the step block (`reseed_steps`) already answers "attempt here or ask the prefilter?". `rx_search_bounded` is a second answer to the same question with another currency (`owed`). A single retry policy fed by "bytes the last call read" would hold both; and it would never have to pay by blind attempts, which is what GROWTH-1 to 3 have in common.

## PROBED-AND-HELD
- K195's repros are linear in SUBJECT: `(?>a|ab)*c` 16 KB 841.4 M -> 7.9 M, x2.0 per doubling, also `-e utf8` to 32 KB (3,359 M -> 16.1 M); `(?>a*?)b` 32/64 KB 6.5 / 13.1 M (BASE 43.8 / 167.9 M). Bounded path reached (the cost differs from BASE).
- Many failing blocks in one search, `(?>a|ab)+c|z` on 131 KB: 1,904 M -> 100.3 M.
- `(?:[xw]|v)*` skipped starts (FAST_FRAMES 4, frameless span): 366.3 M -> 44.2 M at 34 KB, x2.1.
- Exponential skipped starts that run out of frames, `x(?:x|xx)*y`: linear, half of BASE.
- Charged work: possessive scans charge their count; a backreference compare charges its length (read in the emitted C).
- `scan_position` as the read of the unanchored body: lookahead `(?=[^q]*foo)`, its bounded, atomic and tempered forms: linear in both trees to 18 KB (2.4 M vs 2.5 M). The stretch before the answer is progress, bounded by one subject length per search.
- Start near the end of a 64 KB subject: 54,664 vs 55,068.
- About 40 patterns; longest subject 131 KB on the bounded path (1 MB in a cell that never reached it, no evidence).
- Not proved: a pattern where a required-run gate reads far past `scan_position`.

## End
CRITIC COMPLETE
