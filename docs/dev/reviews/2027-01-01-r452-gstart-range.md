# r452, gstart-range: a start past the end under `\G` (code round)

**Subject** lane/k290 345d07208, BASE b7e963b89 (merge-base with main 608bfd26b; the trial merge is clean, main's later commit is documents only).
**Dispositions ruled by main (below); fixed by lane k290fix on lane/k290.**

**In short.** The new line does its job: every `\G`-bounded artifact tried now answers 0 past the end. But the same defect is still open beside it, in the two
default DFA search bodies. Where a pattern has a necessary text, the pre-check runs before the range test, and for a start close to SIZE_MAX (such as `(size_t)-1`)
its own bound wraps. The call then reads before the buffer, or reports a match. `foo\d+` at default flags is enough. It is old, on main today, and the
subject's comment says the opposite. Putting the same line at the front of the two bodies fixes both cases; tried, it cleared every failure.

## Rulings (main, 2027-01-01)

- F1, F2, F3, F4, F7: **FIX-NOW**. F5: **DOC**, in the same change. All on lane/k290, lane k290fix.
- F6: **PLAN**, row [ENTRY-STEP]. F8, F9: **NOTED**.
- As built: the front test is written where the body is a caller-facing entry (`dfa_writes_entries`), so a VM's static prefilter keeps its text, a captures split's included (the critic's trial would have moved that one). A test that stands after the pre-check still answers 0, so the order shows in no answer on either body: it is a `test-codegen` check ([K290]) with sabotages S6122 (attempt) and S6123 (scan).
- Seen while counting movers, not part of the round: the landmark-walk and rev-end bodies already write the range test twice (their own, then the seed writer's). No answer or memory effect.

Critic texts: the sibling directory (`general.md`, `emitted.md`, the coordinator's `COMMON.md`, `process.md`). Their `R/` and scratch paths name the round's scratch folder.

## Lenses

| lens | model | question | why | caught |
|---|---|---|---|---|
| general | opus | where else does the defect occur, and where should the test live? (also: sibling of a family, general form and unlocks) | bug fix, mandatory | GENERAL-1 to GENERAL-4 |
| emitted | opus | does the line keep the contract on every attempt artifact, and would the tests go red? (contract + check adequacy) | emitted C, two sabotage rows, moved pins | EMITTED-1 to EMITTED-6 |

Both lenses found F1 independently. The coordinator verified inline (calls under "Verification").

## Findings

**F1. A start near SIZE_MAX still returns a match or reads outside the buffer, where a pre-check runs first.** (GENERAL-1, EMITTED-2; verified on base and subject; answer
and memory; OLD) `(?m)^foobar` on "foobar", start SIZE_MAX-4, -1 or SIZE_MAX: `rx_search` returns 1 with span [0,6]; match_api.md 3.1 paragraph 6 says 0.
`foo\d+`, `\w+foo\w*`, `[a-z]+foo`, `^foo|bar`: ASan heap-buffer-overflow, a read before the buffer. Cause, read in the artifact: the pre-check's `while (pos + 5 < n)` wraps, its
memchr starts at the front of the buffer, and the attempt loop begins at the hit (`handoff_position`), never testing `search_from`. The scan body's own
range line comes after the pre-check too. Starts n+1 to n+8 are right; only values that wrap (within the text's length of SIZE_MAX) fail. VM artifacts, `bot`, and the cover,
rev-end and landmark-walk bodies held. Rate on the subject: 11 of 914 run artifacts from 500 random corpus patterns without `\G` (default and utf8), and 12 of
240 from the patterns with `\G`.
Fix shape: `if (search_from > subject_length) return 0;` in `attempt_entry` and `emit_unanchored`, inside the caller-facing branch, before the clamp, the width check and
the pre-check. It replaces the subject's test on the `gstart` row. Tried (`kit/front.diff`): all 23 failing artifacts clean, and every other artifact that ran
(228 + 903) gave the same answers at starts 0 to n. On the scan body the trial leaves the line twice (314 of 920 sample artifacts gain one line); the fix lane should MOVE it: the seed
writers keep it only where the front did not write it (the hybrid's prefilter, whose caller has tested).
**Proposed: FIX-NOW, on this branch.** The abi bump is already being paid here, and a second landing would cost another. Cost: about a third of artifacts move by a
line, so the identity pin, the census of movers and `make test-codegen` are taken again. If main prefers to land the subject first, it is safe alone: then F2
is the minimum, and F1 becomes its own bug.

**F2. The new comment is false for the `all` row.** (EMITTED-2, GENERAL-1; verified; doc; NEW) "The loop's own test sees to that where the bound is the subject's end": the loop tests the kept
first start, not the caller's. emit_dfa.c 1079 ("leaves it to the entry's own range guard") has the same gap. **Proposed: FIX-NOW** (goes with F1, or is narrowed if F1 is deferred).

**F3. Nothing asks a start that wraps.** (GENERAL-2, EMITTED-5; maintenance) The highest start in the new blocks is n+7. `ns` takes any decimal that fits. Wanted: `(?m)^foobar` with
`ns 18446744073709551615 "foobar"` (red today without a sanitizer), the same for `foo\d+`, `\w+foo\w*`, `\Gfoo|bar` and `ab|a\Gb`, and one utf8 block; plus a sabotage row
that puts the test back after the pre-check. S6120 and S6121 need new anchors if F1 moves the line. **Proposed: FIX-NOW with F1.**

**F4. Two of the 8 blocks do not show what the file says.** (EMITTED-3, EMITTED-4; verified; test; NEW) `\G(a)*` compiles to the VM with no prefilter, so it never had the defect and is green under both plants.
`(?<=b)\G` at start 3 depends on the byte after a 2-byte heap block: on S6120 it returns 1 only when that byte is `b`. Adding `(?<!b)\G` fails for every other
byte. The other five defect blocks go red under S6120, and six under S6121. **Proposed: FIX-NOW** (one block added, one comment corrected; the census pins move with it).

**F5. The changelog says "as every other search body does".** (EMITTED-1; verified by F1; doc; NEW) Not true of the `all` bodies. **Proposed: DOC**, in the same commit as F1, whose fix makes it true.

**F6. One range line, nine separate spellings.** (GENERAL-3; maintenance; OLD) Nine literals in emit_dfa.c, emit_compound.c and emit_vm.c, plus variants. One shared entry step (head, offset-0
rule, range test) would make the kit's "position is inside the subject" true at every entry. **Proposed: PLAN**; trigger: the next new search body that takes a caller's position.

**F7. `_next_pos` at SIZE_MAX returns 0 (byte), against "always strictly greater than `pos`" (3.1.1 paragraph 5).** (GENERAL-4; by reading; doc; OLD) **Proposed: DOC**, one clause in the spec.

**F8. The public entries `_search_in`, `_match`, `_match_caps`, `_next` have no row past the end.** (EMITTED-5; test) They were asked by this round's kit and held on the trial fix.
**Proposed: NOTED**; the harness's default route asks `_search` only.

**F9. The line is redundant in a compound's part.** (EMITTED-6; speed, one compare per call) Its controller has tested the position. **Proposed: NOTED**.

## Probed and held

- `gstart` artifacts on the subject: 245 of 245 over the corpus patterns with `\G` and six flag sets (byte, utf8, no captures, utf check, align; the VM set takes the other
  route), all entries, starts n+1 to n+3, SIZE_MAX-1, SIZE_MAX, under ASan and UBSan; 150 of 150 hand-picked.
- On that row no pre-check, kept start or width test is ever written before the line, and the clamp appears only in a compound's part, as a verdict.
- On BASE the same row also LOOPED FOREVER at SIZE_MAX (`start <= SIZE_MAX`), for example `\Gfoobar`; the subject ends that.
- Base against subject over 67 patterns and 4 flag sets: 193 artifacts differ in the abi digits plus one line per `gstart` loop, else nothing.
- The 33 expected answers are right. Census pins move by exactly 8 blocks and 33 lines. No live reader of abi 122 remains by grep. The d3 moves are explained.
- Compound patterns, `-futf-check` and `-fstartpos-guard=align` on the trial fix: 18 of 18.
- Not reached: a captures split behind a compound controller (by reading only); an island body was not identified. Mech and the suites were not run.

## Verification (coordinator, inline)

- F1: `python3 -I kit/beyond.py <tree>/build/pcrec <fresh dir> probe/v.txt` on base (7 non-`gstart` failures) and subject (the same 7); a plain -O2 build of `(?m)^foobar` printed
  `start -5 -> 1 [0,6]`, `-2 -> 1`, `-1 -> 1` and `-7, -6 -> 0` on both. Trial fix: 10 of 10 clean, then the corpus runs quoted in F1.
- F4: `\G(a)*`: `RX_ENGINE "vm"`, `RX_VM_PREFILTER "none"`, no attempt loop. `(?<=b)\G` on the S6120 tree with the slack byte set to 0, `b`, `z`: 0, 1, 0; `(?<!b)\G`: 1, 0, 1.
- Six artifacts of the sample did not link or compile in the kit (callout and variable patterns need caller code); they are kit gaps, not findings.

## By-id completeness

GENERAL-1: F1, F2. GENERAL-2: F3. GENERAL-3: F1, F6. GENERAL-4: F7. EMITTED-1: F5. EMITTED-2: F1, F2. EMITTED-3, EMITTED-4: F4. EMITTED-5: F3, F8. EMITTED-6: F9.

## Lessons for the guide

- A range test is checked against the FIRST reader of the position, not against the loop it guards; grep what the entry front writes before it.
- A start past the end has two classes: just past (n+1..) and wrapping (SIZE_MAX less the longest look-ahead). Ask both.

## Freeze

main 608bfd26b, origin/main b7e963b89, lane/k290 345d07208 at the freeze and at hand-back: no drift.
