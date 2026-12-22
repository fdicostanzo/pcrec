# r287: altboundfix-code: the rework of the large-alternation repair (K197, K198)

**Subject.** 854ecd399 on lane/altboundfix (main 080fdb9b5 merged; that commit is BASE). It reworks 3367a25bc, which r283 sent back. The code change is one file, `src/opt/altnf.c`.
**Date.** 2026-12-22. One round, 09:41 to about 10:40.
**Texts.** `review/` holds the four critics' texts, COMMON.md and `proto_price.diff`, the coordinator's tested repair.

## Verdict

**Not ready to land; one more small fix.** No wrong answer was found, and the merged trees equal BASE's in 963,604 calls. The memory repair (K197) and the bound of K198 hold. What fails is the first requirement:

1. The price of a read still refuses patterns that BASE compiles, some in under a second (F1). The plain cascade is cured. The same cascade with two fixed letters in front is not.
2. The witness for K198 does not catch K198's own defect, and its sabotage row plants something else (F3).

A repair for F1 and F2 is built and tested (`review/proto_price.diff`, two changed lines and one small function). It needs the manager's choice of one number; see "The number to choose".

## Lenses as run

| lens | model | question | why chosen | raised |
|---|---|---|---|---|
| identity | opus | is there a wrong answer, or another tree although the merge finished | in-place writes and shared arrays replaced copies | 0 |
| complexity | opus | does it cost more than promised, or refuse what BASE handled | the change is about cost | 5 |
| checks | opus | which defect would every check let through | 16 sabotage rows added or changed | 8 |
| records | sonnet | what is special-cased or stated wrongly | D203, and many figures in the records | 13 |

The coordinator verified inline. All figures marked "verified" are its own runs. G = 10^9 instructions of the whole compile.

## Findings

### F1. Patterns that BASE compiles are still refused. FIX-NOW. (COMPLEXITY-1, CHECKS-2) Verified

Runs with `-e utf8`. "Prototype" is `proto_price.diff`; its output has BASE's size in every row (byte comparison done on the 7,312 row, same).

| pattern | options | base | subject | prototype |
|---|---|---|---|---|
| plain cascade, 8,000 | default | 5.6 G | 4.1 G, same size | 4.0 G |
| `qq` before each of 7,600 rectangles | default | 9.9 G, 1.4 s | **refused**, 161 G, 18 s | 5.9 G |
| 14 letters before each of 5,500 | default | 33.6 G | **refused**, 450 G, 48 s | 11.5 G |
| largest BASE compiles: 2 letters, 8,928 | default | 25.9 G | **refused**, 264 G | 15.5 G |
| 14 letters, 7,312 | default | 118 G | **refused**, 297 G | 38.2 G |
| 60 letters, 4,288 | default | 200 G | **refused**, 809 G | 25.3 G |
| 300 letters, 1,312 | default | 378 G | **refused**, 12.4 G | 12.8 G |
| 5,000 rectangles and 60,000 duplicates behind a blocker | `--engine=vm` | 25.8 G | **refused**, 32 G | 5.9 G |
| cascades of 450 at 30 widths | `--engine=vm`, size limits lifted | 56 G | **refused**, 5.1 G | 5.7 G |

- **Cause 1:** 64 reads a unit buys about 0.3 to 0.4 s of merging. What follows a give-up costs far more, 10 to 60 s, and usually ends in a refusal. The price weighs only the first.
- **Cause 2:** `anf_others` recounts the whole list each time the width in hand changes, and is charged as if each branch were a hashed read. It is a plain sequential count.
- **Class (D203):** a limit whose price was set on one witness family. Same class as r283 F1; the rework cured that table's rows, not the shape.
- **Fix:** price a pass's read lower, and charge the recount an eighth of it. Add the `qq` cascade and the 30-width cascade to Section 1g. `drag 7500` then folds whole and needs a larger N: at 512 it spends 176,969 units, and `drag 60000` still gives up.
- The K198 figures 10,365 and 9,290 are exact, but only for the plain cascade.

**The number to choose.** Both cure every row above except one, which only 512 cures.

| reads a unit | merge time of the worst list tried, one call | 60 letters, 4,288 | reading of "2 s" |
|---|---|---|---|
| 256 | 1.6 s | refused, 507 G | every call stays under 2 s |
| 512 | 3.5 s | BASE's size, 2.2 s of merge | the give-up starts only above 2 s |

Leaning: 512. It is the one that meets the sentence "every cascade size BASE compiles". Its cost is on `drag 60000`, a built pattern refused after 194 G (355 G in the subject, 15 G at 256).

### F2. 256 words built to share one 64-bit key are refused. FIX-NOW, with F1. (COMPLEXITY-4) Verified

An eight-list search finds equal 64-bit sums in about 0.3 s of CPU per block. With 256 such words BASE compiles in 0.9 G; the subject refuses after 55.5 G. The merge gives up in under 1 ms, because a false match is charged the whole width although the comparison stops at the first difference. Requirement R3 is met in form (64-bit key and charge are both there), and no natural list reaches this. Fix: charge the positions the comparison read, at a read's price. Prototype: BASE's size, 1.0 G.

### F3. K198's witness does not see K198's defect. FIX-NOW, small. (CHECKS-1, CHECKS-5) Verified

`widths 30000` gives each long width ONE branch, and a width with one branch gets no pass. The critic put the old whole-list pass back: the `widths` line stays green, and only `drag` goes red, with a message about charging. S4816 hides this: it plants an extra loop in the setup, not a pass that reads the whole list. Its red is also thin (6.6 s let run, against a 4 s budget).

Fix: two branches per width and 60,000 words: 2.6 G for the subject, 117 G for the old pass (verified). S4816 then plants the old pass itself (`checks/m/wholelist.c` in the round directory). The text is 667 KB, so the line must lift `--max-emit-code-bytes`; without that it is refused on its own size before the merge matters.

### F4. Sentences that are not true of the code. DOC, same lane, after F1's number is final. (COMPLEXITY-3, RECORDS 1 to 9)

| id | where | what is wrong |
|---|---|---|
| F4a | altnf.c "THE PRICE OF A READ", K198 | "2 s in one compile": the counter starts again for every alternation of every attempt. Three alternations: 12 calls, all spent, 3.6 s (critic). Two critics found this separately |
| F4b | altnf.c COST | "linear in the list's text": not with the recount per width |
| F4c | altnf.c `widths` comment | "317 MB" for what K197, Section 1g and S4856 call 724 MB |
| F4d | K194 entry | sends the reader to section 1f; it is 1g. Its "192 MiB cap" is now 64 MB (verified for the section) |
| F4e | S4793 header | 677 MB; the critics read 780 and 800 MB |
| F4f | K198 | the 20,000/400 and 48,000/680 figures follow "with the VM forced" but match default options |
| F4g | tuning.md section 2.6 | points at limits.md, which has no such row; does not say that factoring stops too (D80) |
| F4h | limits.def row, COST | omit what P, S and each pass charge |
| F4i | K197, K198 | no sibling count (D203). The records critic has it: one `*_WORK` limit in limits.def, seven callers of `pcrec_spine_build`, K150 the unnamed sibling |

### F5. The comparison that confirms a fold is free per interval. New K entry, not a blocker. (COMPLEXITY-5) Verified

32 branches of 120 `\p{L}` with a blocker between every two, beside a cascade of 3,000 (67 KB): 14.8 s in one merge call, about half the limit charged. BASE takes 25.6 s, so this is old. The header lists the comparison as not charged and calls it "at most two per branch read"; that bounds how many, not how long. K198's class is therefore not closed, and its entry should say so. Fix shape: one node per equal class in a call, so that equality is a pointer test. It refuses nothing, and relies on nodes never being written in place, which the identity critic confirmed.

### F6. A growing union is still cubic. PLAN, under K160. (COMPLEXITY-2) Verified at one size

`a|c|e|...` over 5,000 code points: 177 G in both trees; the critic reads x7.9 per doubling to 10,000 (1,384 G, 1.2 GB, 49 KB of pattern). Known as K160 and unchanged. One DOC item for this lane: K160's first suspected cause names code this branch removes, and the growth is the same without it. The union is the whole cause.

### F7. Smaller gaps in the checks

| id | finding | from | proposed |
|---|---|---|---|
| F7a | `lowkey` and `clskey` carry a copy of altnf.c's hash. One changed digit in the source turns S4854's plant green in Section 1g (verified) | CHECKS-4 | FIX-NOW, trivial: the section greps altnf.c for the five constants |
| F7b | nothing guards that a width leaves the sweeps: without it one pattern goes from 488 KB to 1,209 KB (verified) | CHECKS-6 | FIX-NOW, one line in Section 1g; re-read its number after F1 |
| F7c | the charges on false matches and chain steps are planted by no row; S4853 and S4855 are red only because those charges work | CHECKS-3 | DOC: say so in both headers |
| F7d | two slips (a front group left closed; hashes not copied in a join) change emitted code and pass both corpus files | CHECKS-7 | FIX-NOW, small: one stamp each in run_altcls_tests.sh |
| F7e | `altnf_cost` prints "refused by the node limit" on rc 0 as well, and passes a merge that gives up at once | CHECKS-8 | DOC, one sentence |

### F8. House rules and general form

| id | finding | from | proposed |
|---|---|---|---|
| F8a | review ids, dates, figures and a report path in code comments | RECORDS-12 | DOC, with F4 |
| F8b | chain insert and table-size loop each spelled twice; `anf_merge` does two jobs | RECORDS-12 | NOTED |
| F8c | only the width tables are kept across rounds; nine other tables are taken again. No growth found (126 MB at most) | RECORDS-10 | NOTED |
| F8d | keep the adjacency head on the sequence, so it is computed once | RECORDS-11 | PLAN, with K160 |
| F8e | giving up earlier trades matcher speed on built lists; say it as a trade | RECORDS-13 | DOC; mostly gone with F1 |
| F8f | a pass at a position where no two branches share a key could be skipped, as a width is today. It would cure `drag` without any price | COMPLEXITY-1 (b) | PLAN; not built |

## The four requirements

- **R1** (a cheap pattern must not be refused): FAILS, F1. Met for the plain cascade: same output as BASE through 9,289; both refuse 9,290.
- **R2** (20,000 branches, 400 widths): HOLDS. 68.7 G against BASE's 217 G, 80 MB against 558, same bytes (critic).
- **R3** (64-bit key and charge together): HOLDS in form; F2 for the size of the charge.
- **R4** (`anf_own`, `was`): the removal is right BY READING. Published nodes copy element pointers and never read the shared arrays, so neither could protect one. `seq->node = NULL` at a fold is what matters now; dropping it gives wrong answers, and 11 corpus cases catch it.

## r283's findings, checked by id after the critics finished

F1: its six rows now give BASE's size (all six run by the coordinator); the class is open, F1 above. F2: cured, S4849 to S4851 go red on 2, 1 and 1 cases. F3: cured for its words; F2 above is the remainder. F4: cured, 96 MB. F6, F7, F9: cured. F12: done, R4. F5, F8, F11, F13: reworded; see F4 above for what is still wrong.

## The tested repair

`review/proto_price.diff`: 512 reads a unit, the recount at an eighth, a false match charged for what it read. It is a prototype: comments, limits.def and records are not updated.

- Outcomes: the tables of F1 and F2.
- Trees against BASE: 40,000 generated patterns, 214,005 owner calls, 0 differences; 393,728 forced give-ups compared with libpcre2, 0 wrong.
- altnf_rules.rxt 93 of 93, altnf_lowering.rxt 33 of 33, Section 1g 8 of 9 (`drag 7500` folds whole, as expected).
- Not run on it: the corpus, the suites, pcrec-bench.

## PROBED-AND-HELD

- Identity: 180,000 patterns, 963,604 calls compared tree by tree, 0 differences; 117,349 byte-level calls, 0; 1.78 million forced give-ups, 98.8 million comparisons with libpcre2, 0 wrong; sanitizers silent; seven planted slips all caught. None of those calls reached the real limit.
- An earlier run of that driver printed 32 bad lines. The critic read some, put them down to libpcre2's own size limit, changed the driver to skip that error, and re-ran the same seed clean.
- Complexity: stair, mirrored stair, rounds, random words, non-mergeable lists: no worse than BASE in time or memory.
- Checks: 15 of 16 rows plant what they say; no two prove the same thing; no moved pin outside Section 1g loosens a check (by reading).

## By-id completeness

COMPLEXITY 1 F1, F8f; 2 F6; 3 F4a; 4 F2; 5 F5. CHECKS 1, 5 F3; 2 F1; 3 F7c; 4 F7a; 6 F7b; 7 F7d; 8 F7e. RECORDS 1 to 9 F4 (7 is F4g, 8 F4h, 9 F4i); 10 F8c; 11 F8d; 12 F8a, F8b; 13 F8e. IDENTITY raised none.
Not re-run by the coordinator: COMPLEXITY-3, CHECKS-3, -7, -8, and the RECORDS figures except where marked.

## Freeze drift

Main moved from 8179f33e4 to 263ee2b6f during the round: D224, K202, and the closing note on K195. None touches this subject. `src/opt/altnf.c` and limits.def are unchanged on main.

## Lessons for the guide

- A price fitted to one witness family passes that family. Vary each constant of the witness (here the fixed letters in front, and the number of widths) before accepting a price.
- A limit's price weighs what a give-up costs, not only what the work costs.
- A witness for "reads only its own X" needs at least two members per X, or the skip for a single member hides the pass.

## Rulings (main, 2026-12-22)

854ecd399 does NOT land. One small fix lane, altboundfix2, on the same branch, from `proto_price.diff`.

- **The number: 512.** Requirement R1 is "a pattern BASE compiles cheaply is not refused", and 512 is the only tested value that meets it on every row of F1. The sentence about 2 s changes to what is measured.
- **F4a decides whether the limit is per call or shared.** The counter restarts for every alternation of every attempt, so 512 multiplies its worst total too. The lane measures the three-alternation witness at 512. At 10 s of merging or less: the per-call limit stands and the text says "one call". Over 10 s: the calls of one attempt share it, provided no row of F1 is refused.
- **F1, F2, F3, F7a, F7b, F7d: FIX-NOW** as proposed. F1's class is held by varying each constant of the witness: the fixed letters in front, the number of widths, the number of alternations.
- **F4, F7c, F7e, F8a, F8e, the DOC item of F6: DOC**, same lane, once the numbers are final.
- **F5: K203.** **F6, F8d: under K160.** **F8f:** noted in K198 as the structural cure if the price ever has to move again; this is the last change of the price. F8b, F8c: NOTED.
- After the fix main reads the diff and re-runs F1's table and the identity drivers; no further critic round.

Lessons accepted into the critic's code lenses: vary each constant of a price's witness; two members per X for "reads only its own X".
