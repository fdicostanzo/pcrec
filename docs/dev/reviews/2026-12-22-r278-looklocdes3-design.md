# r278: looklocdes3-design: pair price, lookbehind search and UTF-8 rate table (design round 3, sized re-check)

**Subject.** `docs/design/memfn/look_locate.md` rev 3 at c1e492033 (lane/looklocdes3), units PAIR (new), SPAN and TABLE. RM was out of scope. Previous rounds: r275, r277.
**Build tree.** main fffd361d3 with lane/k192fix2 56e4670f8 (it contains lane/u4merge) and lane/earlyrefuse2 e6ad54b8e, without RM. The code merges cleanly and builds. Test data and docs conflict in 8 files (list under "For the merge").
**Date.** 2026-12-22, 01:16 to 01:41. Critic texts: `review/`. All figures are instruction or load counts, not times.

## Verdict (proposed)

| unit | verdict | what decides it |
|---|---|---|
| PAIR | **not ready**: ready once main rules F3 and F4 and the text fixes are in | The price itself is sound. It needs the owner's go, timing cells that can give a verdict, and an off switch |
| SPAN | **not ready**, by two faults with small fixes | F1 and F2: an early test is still dropped, x211. The coordinator built and tested the fix |
| TABLE | **ready with listed text fixes** | F7, F8 |
| the owner's question | **not ready to send** | F5. A corrected text is below |

No answer moved and no search newly grew in any test of this round. After the fixes, SPAN needs a check of the changed text and a recount, not another design round.

## The four questions for main

1. **Is the price the right rule?** Yes, accept it at 2. A fresh draw of 418 caseless words and phrases: today's rule 147 slower, 116 faster, mean x0.97; the price 59, 80, x0.90. No rival tried is more than about 1% better on the mean: factors 1.25 to 6, and a fixed cost plus share. The design's account that neither of its criteria chose the price is true. It leaves out that a factor of 4 has fewer losses (F5).
2. **General rule or special case?** One general rule for one byte and for two: a search costs one scan a byte. It is not true for three or more bytes, which are one table walk whatever their number (F6). TABLE and SPAN share the price. They do not yet share one function for which positions count (F2).
3. **Does a change that can be slower need a public switch?** Yes, by D195's rule: PAIR is x2.44 slower at worst on real C source. D195 does not demand a bit of the flags word. D212 addendum 3 accepted a kit option row (`--memfn=...`) for the same reason. *Recommended:* a kit row that both the kit's pick and pcrec's estimate read; the design must say how the estimate reads it. If that is awkward, a bit is affordable (26 free, 24 after the other two switches).
4. **Is the owner's question complete, true and plain?** No (F5).

**The departure from the architecture note** is main's to accept, and nothing found argues against it. The losses and the build go are the owner's (F3).

## Lenses as run

| lens | model | question | why | findings |
|---|---|---|---|---|
| PAIR | opus | is the price right, and in the right place, everywhere it applies | new unit, never reviewed | 7 |
| SPAN | opus | what did rev 3's changes break; can it be built from the text | fix-induced, soundness and readiness on the unit r277 stopped | 5 |
| READY | opus | can TABLE be built and the owner asked, from this text; timing; rulings | last re-check before a go | 9 |

The coordinator verified inline with inputs of its own, built the fix for F1 and F2, and re-ran the lane's evidence. PAIR-7 and SPAN-2 are the same finding, reached separately.

## Findings

Dispositions are PROPOSED. "Verified" means that the coordinator reproduced it.

### SPAN

**F1. The kept test covers row 9 only; row 6 (`no-landmark`) drops the same test.** SPAN-1. Verified. FIX-NOW, blocks SPAN.
`(?<=id=)[a-z ]*,` on `id=on ` repeated, no comma in it: 2.0 million instructions today, 419 with SPAN (**x211**). On the round's key=value file: 0.094 to 4.67 instructions a byte (**x50**). It is linear. It is the loss that the owner's question calls "Cured, nothing to decide".

**F2. The text names a function that does not do what the text says.** SPAN-2, PAIR-7. Verified. FIX-NOW, blocks SPAN.
- Row 8 looks for the cheapest position "that a byte search can find". The text says it asks `pcrec_run_scan_index`, which looks at every position. The prototype uses a private third function that the text never names.
- The kept test does use the unfiltered function. So `(?<=key=)[;#]on[a-z ]*,` loses its comma test: x211 again (own input, `ref=#up `).
- `memfn/src/kit.h` calls "findable" the kit's private rule that no host reads (D157). A copy in pcrec is an estimate, and needs a check that it agrees with the kit; main accepts that or asks the kit for it.

*The fix for both, built and tested.* The kept test applies whenever row 6 or row 9 takes the wide run. One function, "cheapest findable position of a run", serves row 8 and both sides of the kept test. No consumed run, or no findable position in it, counts as dearer than any byte.

| pattern | text | today | SPAN | with the fix |
|---|---|---:|---:|---:|
| `(?<=id=)[a-z ]*,` | `id=on ` (million instructions) | 2.0 | 419.4 | 2.0 |
| | key=value; English; JSON (per byte) | 0.094; 3.18; 1.04 | 4.67; 0.132; 0.094 | 0.094; 0.134; 0.094 |
| `(?<=ref=)[;#]up[a-z ]*,` | `ref=#up `; key=value | 2.0; 0.094 | 419.4; 3.33 | 2.0; 0.094 |
| `(?<=key=)[a-z ]*,` | `key=on `; key=value | 314.6; 0.41 | 419.4; 3.24 | 2.0; 0.094 |

The corpus does not move: the fix gives SPAN's own C on all patterns in both encodings (44 and 41 movers). On 39 generated cells where it changes SPAN: 175,591 answer cells, 0 differences from libpcre2; on 120 growth cells, 0 new. Its cost on a wider sample is owed: re-run `keepcost.py` with row 6 included.

**F9. Smaller SPAN texts.** SPAN-3, 4, 5. FIX-NOW (text).
- The byte that the choice records has no field, accessor or "none" value in the text. The prototype reads a private field from src/gen.
- `src/gen/memfn_sites.c` prints the first span's `need` for the whole site, and its comment and the header of `tests/memfn/c10_presence.tsv` say all are alike. With the kept test they are not. Record the number of required members.
- D191 addendum 3, the record SPAN replaces, is not cited. File an addendum: what is replaced, what stays, which trigger stays open.

### PAIR

**F3. PAIR's losses and its build go are the owner's, not main's.** READY-5. Verified against the record. FIX-NOW (header, order of the build, question).
D186 makes a trade that cannot be loss-free "an explicit EXCEPTION the owner approves". His yes of 12-21 (D186 addendum 4) was asked for SPAN and TABLE; PAIR did not exist. Its 6 byte-mode losses are of the kind he accepted, but he has not seen them for this change. D212 addendum 1's hold covers the pcrec half; the ground for an exception is that PAIR repairs the table he chose.

**F4. PAIR cannot get a timing verdict where it stands.** READY-2. The empty population follows from the design's own "no-rate, 0"; the counts are the critic's. FIX-NOW, blocks PAIR's landing.
Its population is 660 `-e utf8` searches. PAIR lands before the table, and without rates it moves nothing. It has no named cell either, so the table answers "no verdict" three times. *Fix:* name the cells now; time the population with table (b) given by `--analysis` on both sides, plus the byte-mode movers. One such cell has the same searched set and counts x1.07, which the table would read as STOP: settle it first.

**F6. What the price means for wider sets, and three wrong or missing texts.** PAIR-1, 3, 4, 5. Counts and witnesses verified. FIX-NOW (text).
- *Movers.* "15 byte-mode patterns" was counted with SPAN on. Alone PAIR moves **13**, and under utf8 with (b) **12**, not 14. On the 13: 39 cells, 26 faster, 6 slower, mean x0.68. The two others are SPAN's and are counted twice. Correct the PAIR section, the order of the build and the question.
- *Three or more bytes.* `x[\x01-\x08]y` stays on the class at 8.0 instructions a byte before and after, where a search for `x` is under 0.7. No regression. Say that the count of searches holds for one and two bytes and is a rough guide above.
- *The plant for pcrec's estimate cannot fail.* On `(ab|cd)e` and `(?i)panną` `REQ_BYTE` is the same with and without the price. `e(?i:t)(\d+)y` shows it (121 against 101). The three other kit sites need a plant each.
- *Missing edits.* Sabotage rows S458, S461 and S1097 sit on lines PAIR rewrites. findings.md §4 states the summed rate as the cost, and tuning.md §2.27 and §2.28 say "least-mass". The ranking text in `memfn/include/memfn.h` says the order is by rate. Main says whether that last one is a kit interface step.

**F10. PAIR can drop an early test too.** PAIR-2. Verified. DOC in the question, and PLAN as a kit row; not a blocker, main's call.
`(?i:t)e +y`, text without `y`: 0.094 to 3.43 instructions a byte on the key=value file (x36), about x180 on `te ` repeated. The run now searches for `e`, which is the start scan's own byte, so the kit calls the whole pre-check redundant and the test for `y` goes with it.
- *Growth: none.* The critic could not check the attempt scan. The coordinator did: 980 generated patterns, 88 movers on that scan, none loses the test; 12 read at 2, 4, 8 KiB, none grows.
- *Rare.* The 8 patterns of the 980 that lose it are all `(?i:t)e +X` or `(?i:s)e +X`. No corpus mover and none of 418 words pays for it.
- *Why not cure it here.* The kit's rule already does this today to other patterns (`(?<=key=)[a-z ]*,`, above). The general cure is in that rule: do not call the pre-check redundant while it tests a rarer byte. r277's ruling was "cure first", so main says whether naming it is enough. *Recommended:* yes, with the kit row filed.

### The owner's question

**F5. The question has a wrong example, wrong causes and no consequence of a no.** READY-1, 6; PAIR-6. Verified. FIX-NOW before it is sent; blocks no build.
- *Example.* `(?i)hallábamo` searches the **first** byte of `á`, not the second, and then `b` and `B`, not `h` and `H`. The 1.45% belongs to `b`.
- *Causes.* In the 5 "equally common" losses no letter is traded: the byte and its place in the pattern are the same before and after (all 5 checked). The comparison made after each hit differs (read in two of them), and in four the table alone gives the same C. They belong with the second kind, "the same byte, a different comparison", which then has cases on real text, up to x1.72.
- *Numbers.* "Removed most of these" is 92 to 43. "Losses are under x1.8" holds for the 43 only; the other 37 reach x8.5. He is told that a factor of 4 gains 2%, not that it leaves 22 of the 43. The design's better reason for 2 is unsaid: 3 and 4 fail its own test on English phrases (x1.06 where x1.02 was allowed).
- *A no* is explained nowhere in it. Two requests share one yes, and PAIR's byte-mode losses are a remark, not a request.
- "Cured, nothing to decide" is false until F1 and F2 are in.

**Proposed text** (after F1 and F2 are fixed):

> **`pair-and-longer-compare`: may some searches get a little slower for reasons you have not accepted yet?** You can answer 1 and 2 separately.
>
> You accepted that a search may lose on text full of the byte it newly looks for. Two other causes are left.
>
> **1. A letter in both cases instead of one byte.** Take `(?i)hallábamo` in Spanish text. Today we look for the first byte of `á`, which most accented letters share (1.73% of the text). With the UTF-8 table we look for `b` and `B` (1.45%). That is rarer, but looking for two bytes costs about twice as much, so it runs 1.6 times slower.
> So we now count such a pair double when we choose. Over 660 caseless words and phrases with accented or non-Latin letters:
> - the table alone: 207 slower, 200 faster, average x0.95
> - pairs counted double: 80 slower, 146 faster, average x0.87
>
> Of the 80, 37 are the kind you accepted (x8.5 at worst). 36 are this pair case (x1.7 at worst). 5 belong to point 2. For 2 we have no cause (x1.6 at worst). Counting a pair four times would leave fewer losses, 49, for 2% on the average, but it is a tuned number, and it makes some English phrases slower.
> Counting pairs double also changes 13 patterns of our test corpus without the table: 26 runs faster, 6 slower, x2.4 at worst. One rare shape, `(?i:t)e +y`, also loses an early exit: x36 on a file with no `y`.
>
> **2. The same byte, then a different comparison.** `(?<=Content-Length: )\d` looks for the same byte as today, then compares the whole header name. On text made only of near misses it is x1.14, or x1.27 with `-e utf8`. Five of the 660 searches above lose this way on real text, x1.7 at worst.
>
> **If you say no to 1,** the table ships without the double count, with the 207 slower searches, or waits for another rule. **If no to 2,** we must find a condition that keeps today's search in those cases, and both changes wait for it.
> A caller can switch each change off or supply their own rates.
> **My leaning: yes to both.**

### TABLE

**F7. One red is missing, and the note's words are wrong with the switch.** READY-3, 4. Verified by reading. FIX-NOW (text).
- `tests/codegen/run_size_term.sh` compiles with `-e utf8 --analysis default` and wants the note exactly once. The design rules that this compile prints none. The test came with lane/earlyrefuse2. Give its witness an analysis that serves byte only.
- With the switch, "analysis 'default' declares no query under -e byte" is false: it does, and the switch silenced it. Use other words there.
- A bundle that serves utf8 only, compiled with `-e byte`, gets a note it does not get today. Name it in the spec hunks and the briefing, and test it.

**F8. TABLE's lists.** READY-7, 8, 9. The log ruling is verified. FIX-NOW (text).
- D186 addendum 2 asks that a changed default prior be logged, with the log filed at the first such change. This is the first. Name the file and its first row.
- TABLE's switch needs its floors in `scripts/emit_sweep.py`, for byte mode too.
- `analyze/count.c`: the structure has one slot per kind, so keeping every block also touches `--check`, `--merge` and the renderer. Say what they do with two.
- The `description` line of `default.rxt` becomes false. The owner was shown x12 on JSON when he answered, not x46: say both.

### For the merge

**F11.** NOTED. Merging main, lane/k192fix2 and lane/earlyrefuse2 conflicts in `docs/dev/known_issues.md`, `docs/summary/checkers_lookaround.md`, `docs/dev/history/claude_md/docs__dev__lanes.md`, `tests/ci/cloud_mech_shards.tsv`, `tests/memfn/d3_census.tsv`, `tests/memfn/d3_floor.tsv`, `tests/rxtsource/run_rxtsource_tests.sh` and `tests/startset/manifests/manifest_s2_vm_forced.tsv`. The pins among them must be regenerated, not picked.
lane/lookrm at 005247024 uses `ENGM_DFA` in `src/core/internal.h` above its definition, and the merged tree with it did not compile. That lane is still building, so this is a note to it, not a finding.

## What each go briefing must list

- **PAIR:** the departure and the kit request; 13 byte-mode movers, 6 of 39 runs slower; `(?i:t)e +y`; the switch; the timing cells; that no written criterion chose the price.
- **SPAN:** the move of `req_k_reentry_sound` (answer-identical); about x400 on text of only the new byte, x46 on JSON; four blinded contract rows change first; the kept test and its cost; byte mode only until TABLE; the switch.
- **TABLE:** about 890 utf8 movers; the switch also changes `-e byte`; the note's new words and the new note; `pcrec-analyze` changes; D160 superseded; the prior's log; Polish loses; (b) was never timed; the switch.
- **All:** no full suite has run on any prototype. It is each build's first step.

## Prior findings of r277

| fixed | in part | open |
|---|---|---|
| F1, F4 | F2 (what he was told about JSON), F3 (not for PAIR: F4 here), F5 (F1, F2, F10 here), F8 (F7 here), F9 (F7 here), F10 (F1, F2, F9 here) | none |

F6 and F7 are RM's and were out of scope.

## Probed and held

- **Evidence re-run by the coordinator, same figures:** the timing drill (22 outcomes), the 660 caseless searches, `keep.py`, `ansgrow.py` (999,732 cells, 0 differences), `rowshape.py` (672 pairs, 0 new growth; rev 2 grows on 26), SPAN's mover counts, the TABLE and SPAN utf8 cells. `fin.py` stops with a type error when two cells tie, after its census line; the per-file table was not reproduced in full.
- **SPAN:** 1.1 million answer cells on the critic's own movers, 0 differences; 420 growth cells, 0 new. r277's F1 is fixed. All 19 witnesses tried reach their row.
- **PAIR:** the rule written from the text alone picks the same position as the binaries on 418 of 418 words, for today's rule and for the price. In all six byte-mode losses the new byte is commoner in that text. 0 answer differences on 92 pairs. No C moves without rates.
- **TABLE:** both the counts and all 256 rows reproduce from the text. The rule for an included default can be decided in today's code. SPAN and TABLE can swap: 8 blinded utf8 rows checked, none changes.
- **Timing table:** text and script agree on 200,000 random outcomes; every named cell has the class printed beside it.
- **Rulings:** both owner quotes are word for word. D146, D157 (but for F2), D191 addenda 1 and 2, D207 and D216 hold.
- **lane/earlyrefuse2** moves nothing the text cites, apart from the test in F7.

## Freeze drift

main moved from fffd361d3 to 896bf0319 during the round (one review file). No code, spec, ruling or plan row moved. The lane branches did not move.

## Not checked

Times. Any test suite, plant or mech row. The kept test's cost with row 6 on a wide sample. READY-7 to 9, SPAN-3 and SPAN-5 were read by the coordinator at most. Why two caseless losses lose (F5). The 1,280-word table was not recounted.

## By-id completeness

PAIR 1 F6, 2 F10, 3 to 5 F6, 6 F5, 7 F2. SPAN 1 F1, 2 F2, 3 to 5 F9. READY 1 F5, 2 F4, 3 and 4 F7, 5 F3, 6 F5, 7 to 9 F8.

## Lessons for the guide

- A cure for a dropped check must be tried on **every** row that makes the same choice, not only on the row where the loss was found (F1).
- An effect "with no other unit" must be counted with the other units off: check the switches of the counting script (F6).
- A unit that lands before the unit that gives it its effect needs a timing population that exists at that point (F4).
- A cause written into an owner's question must be read from the emitted code of the example it names (F5).

## Dispositions (manager, 2026-12-22)

- PAIR's price of 2: ACCEPTED as a departure from the architecture note, as one rule for one and two bytes. The kit request is filed at the owner's go. Its switch is a `--memfn=` row (D195, D212 addendum 3).
- F1, F2, F10 and K199 are ONE CLASS: the kit calls the pre-check redundant ("dominated") when its lead byte is the start scan's byte, and a test for a rarer needed byte goes with it. GENERAL CURE FIRST: rev 4 prototypes the cure in that rule (not dominated while the pre-check tests a rarer byte, or while the scan can start again) and counts it on the corpus, the crafted texts and K199's pattern. If it holds, it becomes a unit of its own that lands before PAIR and SPAN, and SPAN's kept test is deleted. If its cost is too high, the round's tested fix (one findable pick, kept for rows 6 and 9) stands and F10 is named in the owner's question.
- The findable pick: pcrec keeps no private copy of the kit's rule if the general cure removes the need; otherwise the copy is accepted as an estimate with an agreement check.
- F3 to F9: ACCEPTED as proposed. F11: NOTED (lanes landu4 and lookrm have it).
- The owner's question is sent once, after rev 4, in the corrected form.
- Process: a coordinator that finds a blocker with a fix of a few lines builds and tests it before drafting: ACCEPTED for the critic skill.
