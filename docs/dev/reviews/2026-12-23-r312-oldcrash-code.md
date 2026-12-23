# r312 oldcrash (code): K99, K184, K180

**Subject.** lane/oldcrash 83d9983d9 against its parent c2da7b47c. Freeze: main and rulings at 082c13627, origin/main fefec5b2a; no drift at hand-back.

**Verdict proposed.** The three fixes hold. No wrong match answer and no new crash was found; the emitted C is byte-identical over the corpus. Land after F1, F2 and F3 (all small); F4, F5, F7, F8, F9 and F10 are cheap in the same pass.

## Lenses as run

| lens | model | question | why |
|---|---|---|---|
| mech: general form (bug fix), contract folded in | opus | does each fix close its class, and does it do what the spec says? | three bug fixes, two spec paragraphs |
| checks: check adequacy | sonnet | what makes each new check fail, and does a witness reach every site? | new allocation sweep, entry-answer check, five new sabotage rows and one re-aimed |
| coordinator, inline | - | byte identity, trial merge, row and population audits, verification | round sized to two critics |

## Findings

**F1 (MECH-5, CHECKS-2): a listing can still fail with an empty message. Proposed FIX-NOW, small.** `parse_answer` was added at two of the parse's callers. `pcrec_find_list_file` (src/dump/findings_dump.c:440) and the `-I` bundle route (src/parse/ks_analysis.c:52) still return NULL with `err.msg` empty when the first allocation in `parse_src` fails. K227 is the root and is filed, but its text says the findings listings were given a message, which is not true of these. The command line hides it. Fix at the root: `parse_src` fills `err` where its `calloc` fails, and `parse_answer` goes. Tested as a one-line change: the three failing rows pass, 33 of 33. K227 can then close once `pcrec_compile` with an analysis file is driven the same way.

**F2 (MECH-2, MECH-7): the contract still describes the old abort. Proposed FIX-NOW, doc.** docs/spec/match_api.md section 8.1 paragraph 1 says the one `abort()` left in the library is on the syntax dump's detached string buffers. That is the abort this change removed; the one left is the detached arena (K226). Two live comments are stale the same way: src/parse/enabled.c:266-270, and the W5 header in tests/core/alloc_check.c ("after the loop ... NOT asserted"), which contradicts the new assertion.

**F3 (CHECKS-1): three failure carriers have no witness. Proposed FIX-NOW, small.** Deleting any one of these leaves W5 and W10 green: the `include` carry in src/parse/ks_analysis.c:265, the part-layout splice in src/dump/facts_dump.c:284, and `*oom = true` in src/gen/emit_subst.c:1193. Each would ship a short text as whole. The fixtures never fill those buffers. Rows that catch all three, plus one for `pcrec_find_list_file`, are in checks_drv.diff beside this file (against tests/core/alloc_check.c) (the facts row needs a larger trace table: 4,272 allocations).

**F4 (MECH-1): `--emit-ir` and `-o FILE` can disagree at the size cap. Proposed DOC, with the fix pass.** The new sentence in docs/spec/ir_listing.md 1¶3 promises a listing exactly when the compile with the same options ships a VM artifact. `-o FILE.c` counts the paired header's bytes against the cap; `--emit-ir` and `-o -` do not. In the measured case the window is 91 bytes of cap value. Say in 1¶3 and cli.md 2.10¶1 that the compile meant is the one without a paired header.

**F5 (MECH-3): four error messages can quote an empty value. Proposed FIX-NOW, small, low severity.** src/parse/rxt_source.c:3558 and :4029, cli/main.c:1324 and :1359 read a detached buffer without its `oom`. Out of memory they now print "(got '')" where they used to abort. Test `oom` and say the value is not shown.

**F6 (MECH-4): out of memory inside a compound part ships a different artifact as success. Proposed: new K entry, not this lane.** Pre-existing. For `^\w+|\w+$`, 1,107 of 1,195 single allocation failures return success with the plain form instead of the split form. Answers are the same. match_api.md 8.1¶1 says a compile under memory pressure never returns success with a degraded artifact, so spec and code disagree. src/core/compound.c:202 reads the part's "out of memory" as "this part does not compile". Witness W6 accepts it today. Either carry the failure outward or except compound parts in the spec.

**F7 (CHECKS-5): the kept `next_n` has no witness. Proposed FIX-NOW, one row.** K184 names it; `reqs[]` has no request that keeps it. With such a row the base refuses and the subject emits. It is also the only shape in the check's population that uses the `rx__next` name, so that branch of check_entry_answers.py is dead until the row exists.

**F8 (CHECKS-4, CHECKS-6): the entry-answer check is weaker than its header. Proposed FIX-NOW, small.** It compares the whole-match span only, so wrong capture groups from a kept iterator pass. The header promises a floor on cells with two or more matches; there is none. There is no ceiling on skipped cells (44 of 1,214 per request today).

**F9 (CHECKS-3): nothing tests the command line's half. Proposed FIX-NOW if cheap, else PLAN.** No test covers `cli_print_listing(NULL)` or the `lrows.oom` refusal in cli/main.c: exit code 1 and the message.

**F10 (coordinator): the branch conflicts with main in one file. Landing step.** `tests/ci/cloud_mech_shards.tsv` conflicts; regenerate it on the merged tree and run the cloud population check. src/gen/emit_dfa.c merges as text with the K224 change; the merged tree was not built here.

**F11 (MECH-6): the "matches nothing" refusal. Proposed REJECTED.** For `a\b\Bb` the selection had already chosen the DFA before the never-match rule was read, so "because" is loose. The statement is true, the advice works, and the text is unchanged by this change (D26).

**F12 (CHECKS-7): S5159's reach probe looks at the exported path, not the kept one. Proposed NOTED.** The compound suite drives the kept path itself.

## PROBED-AND-HELD

- Identity over 8,195 patterns: 0 movers in emitted C on both engines, facts, messages and dumps; `--emit-ir` moves exactly 2 rows, both the K180 fix. Only 40 of the 496 composition files produced output.
- K99: 43 detached buffers read; 39 are taken, carried or tested before use, the other 4 are F5. Seventeen single-site plants were caught. The carry in `pcrec_sb_adopt` has no reachable witness: both callers' buffers belong to a compile.
- K184: 63 further entry requests on 14 patterns, byte and utf8; no bracket failure; 338 artifacts compiled under gcc -Wall -Wextra with only unused-function warnings.
- K180: 56 option and pattern pairs compared with RX_ENGINE; all agree except F4. The internal error was not reached. On the base, exactly the size-cap row of the 15 K180 rows fails.
- Sabotage rows S256, S5156 to S5160: anchors match once and the named arms run the detecting scripts. S5156 to S5158 were planted and caught; S5159 and S5160 were checked by reading only.
- `make alloc` on the subject: 38 passed, 0 failed.

## By-id completeness

MECH-1 F4; MECH-2 F2; MECH-3 F5; MECH-4 F6; MECH-5 F1; MECH-6 F11; MECH-7 F2. CHECKS-1 F3; CHECKS-2 F1; CHECKS-3 F9; CHECKS-4 F8; CHECKS-5 F7; CHECKS-6 F8; CHECKS-7 F12.

## Lessons for the guide

- One rule covers K99, K226, K227, F1 and F6: out of memory is never read as an answer about the pattern, the row or the file. Unlock: with K226 fixed, W10 loses its arena exemption and one check can drive every library entry. Trigger: K226's design.
- A plant in a shared primitive proves the primitive, not its callers. Three callers had no witness while S5157 failed 233 checks.

## Rulings (main, 2026-12-23)

- F1: FIX-NOW at the root: `parse_src` fills `err`, `parse_answer` goes, and `pcrec_compile` with an analysis file is driven through failing allocations with a non-empty message required. K227 closes with it.
- F2, F3, F5, F7, F8: FIX-NOW as proposed. F8's floor and ceiling are read from a run and stated with the count.
- F4: DOC, same pass.
- F6: K228 opened, not this lane. The spec sentence stands: it is the rule, the code is wrong.
- F9: FIX-NOW: the alloc build has an injector; one row that runs the command line under it for `cli_print_listing(NULL)` and one for `lrows.oom`. If the injector cannot reach the command line in under 50 lines, say so and stop.
- F10: at the landing. F11: REJECTED. F12: NOTED.
- Lane oldcrashfix (branch off 83d9983d9). No second round: main reads the diff.
- Process: 1 ACCEPTED as CHECK rule; 2 ACCEPTED into SC-10.
