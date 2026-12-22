# CHECKS findings: quadwalk-code (r282)

## Findings

**CHECKS-1 CONFIRMED, speed / design (new claim; the cost was there in BASE).** tests/resource Section 1f says "TWO WALKS EXPAND EACH STATE ONCE", but the cover walk is still quadratic on a PERIODIC loop, and no witness covers it. `kept` needs every row of F(j) in F(j+1); a loop of period 2 never gives that.
Repro: `kit/work.sh CHECKS subject F`, F = `(?:[ab][ab])*a` x N. WALKWORK cover: N=128 n=257 steps=8,256; N=256 n=513 steps=32,896; N=512 n=1025 steps=131,328 (x4 per doubling, 128 expansions per state). Whole compile at N=512: 1,774.7 M insn BASE, 1,330.4 M SUBJECT.
Fed to 1f's own `walkwork_case` (copy: CHECKS/res2.sh), it goes red: "8256 steps for 257 states ... (over 3 per state)". plan.md says [COVER-WALK-QUAD] closes with this landing. Fix: extend the walk, or state the bound in known.c, cover_cap.md, the section title and the plan row. COMPLEX owns the bound. Effort: small for text, medium for the walk.

**CHECKS-2 CONFIRMED, maintenance (new).** Section 1f's reach half tests the machine's size, not that the walk ran along it: only `n >= N` is asserted, with no floor on `steps`. A witness whose walk stops at once PASSES.
Repro (res2.sh): `(?:a|bc)` + `.*a` x 512/1024 gives "PASS ... 3 -> 3 steps over 515 -> 1027 states", and it also PASSES under S4821, the plant 1f exists for. So a drifted witness reads green and S4821 goes undetected (its SAB_REACH_POP only counts lines of the script). Fix: also require `steps >= n` (all five real witnesses have it: 513/513, 12002/6003, 10002/5003). tests/resource/run_resource_tests.sh, `walkwork_case`. Trivial.

**CHECKS-3 CONFIRMED, answer-class fact, maintenance (new exposure of old code).** `pcrec_scc` has no sabotage row and no direct check, and the new caller makes it decide `bmax`. Plant CHECKS-nolowup (drop `low[u] = low[v]`, scc.c) survives facts-sl1, facts-width-cpu, facts-width-bounded and all of 1f. Yet `(?:a\B\B)+` then lists width [1,2] (right: [1,inf)), `[^a](?:a\B(?!b))+` [2,3] (right: [2,inf)): the unsound direction by S4822's own header. Every unbounded witness in those checks closes its loop within one step of a consuming state, so none needs the propagation; two assertions between the consuming state and the loop do.
It also moves the emitted C of 4 of 4 compiling mutual-recursion patterns, e.g. `(a(?2)?)(b(?3)?)(c(?1)?)`. I did not run the recursion or codegen suites, so whether they catch it is open. No wrong match was seen (3 patterns run on one subject).
Fix: add `(?:a\B\B)+` [1,inf) to the [facts-sl1] table and a row planting this line. Small.

**CHECKS-4 CONFIRMED, hang + maintenance (new).** No kitproof row or 1f case reaches a view-gated newline or an eol view on a row found AFTER the walk is `kept`; the header comment argues both.
- Plant CHECKS-vnlkept (`kn_vnl` read only when `!w->kept`): kitproof 258/258 and 1f green; the compiler then never ends the walk on `[ab\n]*a$\n`, `(?s).*a$\n`, `(?s).*a.*b$\n` (killed at 20 s or by signal, 5 of 5 patterns).
- Plant CHECKS-eolkept (`kn_eol_rows` skipped once kept): same suites green; `.*a$|.*b.*c` and `[ab\n]*a$\n` change `no-eol-view` to `end-at-k`.
Only two corpus patterns have a `$` then newline after a loop (kit/corpus.jsonl grep); I did not run them under the plant. Fix: facts rows `[ab\n]*a$\n` = `no-eol-view|2|-|` and `.*a$|.*b.*c` = `no-eol-view|1|-|`, plus one sabotage row. Small.

**CHECKS-5 CONFIRMED, maintenance (new).** S4823 plants only "always yes" (193 kitproof failures). The near miss, a wrong acceptance test, is unseen: plant CHECKS-keptcount (`kept = nnext > nrow`) passes kitproof 258/258 and 1f, but lists `ac[de]x|bc[de]y` with exact stretch 2 (right: 3) and `ac[de]x|bc[de]y|zc[de]w` likewise. Fix: facts row `ac[de]x|bc[de]y` = `exact/machine-inexact|-|3|[2],99,[2]`. Trivial.

**CHECKS-6 CONFIRMED, house rule (new).** `PCREC_WALK_TRACE` against the existing variables:
- Read in the RELEASE library. The precedent is `PCREC_DFA_BUILD_TRACE` (ruled r135, dfamemo.c; also `PCREC_DFA_HASH_COLLIDE`). The other traces I checked (LMWALK, KIT_PROOF, MF_MEAS, MF_ROUTE) sit under `#ifdef PCREC_CAND_TRACE`. `strings build/pcrec`: BASE 2 such names, SUBJECT 3. No written rule says who may read the environment, so this needs a ruling, not a repair.
- It breaks that precedent's `=0` rule ("`=0` disables, like unset"): `PCREC_WALK_TRACE=0` prints records.
- The writer and its format are spelled twice (kset.c `walk_trace`, known.c `kn_walk`) for one reader.
- It is listed in no document (neither is its precedent, outside src/opt/NOTES.md); tests/resource/CLAUDE.md's Env section does not name it.
- No spec sentence is broken: match_api.md 8.2p3 speaks of `encoding` only. getenv races only with a caller's setenv, as the precedent does.
Fix: one shared writer with the `=0` rule. Small.

**CHECKS-7 CONFIRMED, doc (new): prose that still describes the removed mechanism.**
- tests/codegen/run_facts_checks.sh:641 ("The repeated-frontier stop (src/facts/kset.c) brings...") and :662, the FAIL text "lost its repeated-frontier stop": a red run would name code that no longer exists. Section 9c's comment also argues from "an over-eager stop".
- docs/dev/known_issues.md K159 "Fixed" and "Still quadratic ... `q(?:a|bc){N}`" (now false), with no amending line.
- docs/dev/plan.md [WIDTH-PATH-BOUND] (about line 598) is still `not-started` and asks for the path form this change builds.
- docs/design/kit_notes/cover_cap.md, TERMINATION AND COST: "`kn_walk` steps 256 BYTES per row" and "No constructed witness ... was found" stand uncorrected; the new paragraph above says it amends them.
- S3541's id and file name still say `subset_stop`; S3505's say `no_repeat_stop`.
No live `cg_tarjan` or Brent text remains in src/ or the CLAUDE.md files. Trivial.

**CHECKS-8 by reading, speed (new).** 1f counts rows expanded, by a hand-placed `steps++`. It cannot see the other half of the change, stepping by byte class instead of 256 bytes, nor the `kn_rows_kept` scan, nor any rescan that does not increment. A quadratic term also passes while it is at most 1/3 of the linear part at N (cover: about n*n/1540 extra rows). Say so in the section comment. Trivial.

## PROBED-AND-HELD

Sabotage rows, each run through the detector's own logic on the prebuilt plant. Clean SUBJECT: kitproof 258/258, facts-sl1/width-cpu/width-bounded and 1f all green.
| row | restores the named defect | goes red, for that reason |
|---|---|---|
| S1136 | yes | kitproof, 2 failures: `ab|a$\n`, `ab|a\Z\n` read cover |
| S3505 | yes | facts-width-cpu (over 5 CPU s) and 1f width 2 of 2 (2,261,500 steps for 6,003 states) |
| S3541 | yes, re-aimed | facts-width-bounded 1 of 3 (`(?:a|bb)c` [2,2]) and facts-sl1 (3 rows) |
| S4821 | yes | 1f cover 3 of 3 (524,800 for 1,025, the header's figure); kitproof stays green, as stated |
| S4822 | yes | facts-width-cpu [1,1] and facts-sl1, 8 unbounded rows |
| S4823 | yes | kitproof 193 failures (see CHECKS-5) |
| S4824 | yes | kitproof, exactly its own row, `end-at-k|3` as the header says |
REACH: S1136 and S4824's reach probes were not run through mech; S4824's expected row and why were seen on the clean tree through run_cover.sh. S4821/S3505 REACH_POP counts match the script (3 and 2), but see CHECKS-2. `m6read_check_sab_anchors.py`: 1,849 rows, all anchors resolve (its runner-plant half cannot run here: no .git).
Kitproof rows, by hand: `.*a.*a` shortest `aa`, k=2; `x.*a.*b.*c` shortest `xabc`, k=4, every row after x allows [^\n]; `[ab]*a[ab]*a[ab]*c` at depth 2 the state after `aa` allows [abc], the others [ab], so a branch. All three right. They state no stretch, so libpcre2 does not check them.
1f's records: it reads the FIRST of its walk. The words pattern printed two identical width records; patterns with lookarounds print the checker bodies first. No 1f witness has a lookaround. rc != 0 and a missing record are both red, though a killed compile is reported as "stopped reaching the walk".
Own plants caught: alias (kitproof 3, 1f), mark not fixed (1f, rc 139), scc `on[w]` dropped (facts-sl1, width-bounded), `width_max` combine off by one (facts-sl1, one row only: utf8 `.{3,8}`).
Own plants that look EQUIVALENT: `kn_rows_kept` testing only the LAST row, 0 facts differences on 109 patterns (100 generated, 9 by hand). Argument, not proved by machine: one row q in F(j) and F(j+1) already forces every later pair of depths to share a row, so the agreed set is constant and the first accept depth is the same. Possible unlock: "some row stays" would enter the kept mode earlier. "Unbounded only where the cycle's component has an accepting exit": 0 differences on 3 patterns; an empty class keeps its exit edge in this walk.
Not tested: `wvisit` had no plant of mine. Its marks-kept property is covered by 1f through S3505 only in the sense that a rescan is counted.

## End
CRITIC COMPLETE
