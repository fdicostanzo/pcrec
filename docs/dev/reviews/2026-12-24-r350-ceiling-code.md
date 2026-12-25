# r350 ceiling-code (code): K236, the stamped `subject_ceiling`

SUBJECT 65932c546, BASE 692a9f076. One critic (opus), all lenses. Denylist kept (the diffstat showed the names of `docs/dev/lanes/ceiling*`; none opened).
VERDICT: not landable as it is. The promise is still broken for lazy loops (F1); the fix is two lines and was run. F2 is a separate WRONG ANSWER, older than this change.
Commands: `P` = `build/pcrec --features all -p rx -o g1.c --pattern`, then `rx_search` from 0. Generator `t/fuzz.py`, driver `t/drv.c`, witnesses `t/wit.py`, all in this directory.

## Findings

**F1 HIGH, CONFIRMED, FIX-NOW: a lazy open loop leaves a frame no byte pays for, and the price says 0.** Default build, no flag:
`P '(?:(?:(a)|bc)*?){2100}x'` stamps 682; on `aax` (3 bytes) it returns -3 (PCREC_ERR_FRAMES); libpcre2 matches (0,3). Same with `(?:(?:a|bc)*?){2100}+x`. BASE does the same, so this is K236 left open.
- Cause: `vm_hold_rep`'s comment says the iteration under way is paid because a byte is still left. True for a greedy loop. A lazy one pushes its "another iteration" frame and EXITS with nothing consumed (`vm_star`, the lazy arm), so 2100 loops in a row leave 2100 frames on one spare byte.
- Rate: 1 of 9,000 general patterns, 15 in an unfinished run of a generator aimed at counted lazy loops (`DIR=1`, 280 s limit). All 16 hold a lazy open loop.
- Fix run on the third tree: in the last arm of `vm_hold_rep`, the constant part `: 0` becomes `: lazy`, with `lazy = !a->u.rep.greedy && opt > 0`. With F3's line: the aimed generator finished 2,500 patterns with 0 give-ups (969 run), 2,200 general patterns 0 (855 run), the lane's check passes, no stamped corpus pattern goes down.
- Also: the witness above into `FIXED`, and a mech row for the lazy frame.

**F2 HIGH, CONFIRMED, NOT THIS CHANGE, own K entry: wrong answer in the default build.** `P '(?>aa){8,}?c'` on 30 `a` then `c`: pcrec (14,31), libpcre2 (0,31). `^(?>aa){8,}?c`: pcrec no match, libpcre2 (0,31). Same in BASE; main still has the call.
- Cause: the loop is marked possessive and takes the counter rung (`{m,}` with m >= K). `vm_rep`'s counter arm hands the tail to `vm_star` (emit_vm.c:7038), which reads `greedy` alone, so the lazy star leaves at once and the cut at `cutl` throws away its resume frame. The sibling `vm_poss_chain` is given `greedy || possessive`. `--harness=no-counter` and `--harness=no-possessify` each answer right.
- Class: a possessified lazy loop must run greedy on every rung. `{7,}?` and `{8,30}?` are right. I found no entry for it in known_issues.md by grep.

**F3 MEDIUM, CONFIRMED, FIX-NOW: loops whose body can never consume are priced per byte, and nested ones fall to 1.** `(?=(a)|b(?=(a)|b...)*)*` has a constant need, but the enclosing lookaround multiplies a per-byte price by the subject length at each depth.
- One line, run: count iterations whole when `pcrec_cwmax(a->l) == 0`. With F1's fix: 33 of the 165 movers go up, 0 down. 204->7 returns to 204 (two patterns), 122->2 to 122, 15->1 to 15, 65->1 to 65, 87->1 to 87, 68->1 to 68; most of the rest are 1 to 3 bytes.
- The 18 patterns now at 1: 4 are these. 13 are recursions that need no byte; all 13 give up at 0 to 3 bytes (run). The last, 67 nested stars, gives up at 2. Those 14 deserve 1.

**F4 MEDIUM, CONFIRMED, FIX-NOW: the check does not see four of the price's terms.** I dropped 15 terms of the new price one at a time and ran `run_subject_ceiling.sh`: 3 went red (capture writes, the alternation's frame, the cursor's trail), 12 stayed green. For four of the 12 I have an artifact that breaks the promise (`--engine=vm --backtrack-frames=40`):
| term dropped | pattern | stamp | gives up at |
|---|---|---|---|
| atomic mark (`ht.empty += 1`) | `(?:(?>)\|a){30}(?:(?>b\|a))*` | 13 | 6 |
| `vm_lb_nvaries` | `(?<=a{1,3}\|b{1,2}\|c{1,2})` 8 times, then `(?:(?>a\|b))*` | 15 | 1 |
| counter trips | `(?:(?>)\|a){30}(?:(?>b\|a))*` | 8 | 6 |
| `\K` | `(?:\K\|a){30}(?:(?>a\|b))*` | 13 | 6 |
The other eight (lookbehind branches, call delivery, call frame, island, revdet base, the `mrl` peak, both halves of the cycle price) have no witness from me: unguarded, not shown wrong. S87 and S95 drop the old and the new copy together, so they do not cover the new one. Fix: these patterns into `FIXED`, one mech row each.

**F5 MEDIUM, CONFIRMED, PLAN or FIX-NOW (main's call): compile time on patterns that are refused anyway.** Pricing runs before the size stops, up to about 2 x log2(ceiling) times, and each pass walks every cyclic target's body, so nested targets cost depth x size. 240 nested groups all called from the core, then `(?=(?:x|(y))*)z` 800 times (14 KB): 0.13 s to 4.0 s with `--backtrack-frames=1000000`, 0.15 s to 0.35 s by default; both refuse. At 1600 copies 3.8 G to 87 G instructions. Linear in length; quadratic in depth, which the 250 nesting limit caps.
- Every family that compiled costs at most 21 percent more (`(?:(?=..)z)*` with 100 lookaheads, large capacity), most under 3. Cheapest fix: price after the size stops.

**F6 LOW, design, PLAN: two prices of one thing in one function.** `Cost` now holds `frames/trail/pf/pt` and `hf/ht`; every arm of `vm_cost_rep` writes both by hand, and each emitter push is a third statement. Nothing turns red when an emitter gains a push except a generated pattern that happens to reach it (F4 is the measure).
- General form: each arm returns only its `Hold` and `RepOwn`; the old four are derived from them (`frames` = the counted-whole total, `pf` = `per`). That removes the second copy and most of the added lines. A check with an independent source: run each node kind once with `--trace` and compare its pushes and slot writes with its price. Trigger: the next new push, or the next bug in this price.

**F7 LOW, DOC:** `vm_hold_rep`'s "THE ITERATION UNDER WAY" paragraph is false for lazy loops (F1); `vm_plan_ceiling`'s header has a broken line ("whose body / grows"); known_issues K236 says FIXED, and is not until F1 lands.

## Probed and held
- Give-ups: 14,000 general patterns at 16 to 100 frames (9,000 byte, 5,000 utf8), 5,385 run at lengths up to the stamp (sampled above 40): `_search`, `_match`, `_match_caps` from 0, n/2 and n-1, and `_next` with its state carried. Nested counted, open, lazy and possessive repeats, atomic, calls, lookarounds, backreferences, `\K`, `\G`, conditionals, `-i`, `--ucp`, `--unroll` 1/2/3/16, `--tune`. One give-up (F1). Control: BASE shows 11 in 600.
- Answers against libpcre2: byte 0 differences in the general run (F2 came from the aimed one). utf8: 153 differences, all with `\w`, `\b` or `\B`, were MY oracle's flag (UCP on); 900 fresh patterns with it right: 0.
- Not run: stamps over 140 bytes in the generator, a subject of 2 GB, 32-bit, clang.
- Other artifact bytes: 6,806 corpus patterns, SUBJECT against BASE, by default and at `--tune=-2`: 6,277 compile, 429 stamped, 165 move, 0 differ in any other line or in stderr. The ladder's new floor moves no corpus pattern.
- Rows S5366 to S5371 planted by hand: each red for its stated reason (83, 1, 25, 3, 2, 1 give-ups). S5367 and S5371 each hang on one `FIXED` pattern. The check takes 61 to 91 s at 2 to 3 processes, uses `PROCS`, and holds its populations to floors (327 over 1, floor 300).
- Spec tables run: limits.md 8a gives 512/341, 1/1, 43/34 as written; tuning.md 2.10's 512/341 holds. BASE also gives 34, so the old 23 was stale.

## Lesson for the guide
A price that says "a byte pays for this" is drilled with the LAZY form of each loop, repeated under a count: lazy is the one that leaves without consuming.

## Rulings (main, 2026-12-24)

- F1, F3, F4, F7 FIX-NOW, lane ceiling2. F4: a witness and a plant for each of the four terms shown wrong; the other eight get a witness, or one line that says why none can exist.
- F2 is K258, FIXED on lane/lazystar by main.
- F5 FIX-NOW: the price is taken after the size stops.
- F6 PLAN, with the next new push or the next bug in this price. The lesson goes into critics.md at the landing.
