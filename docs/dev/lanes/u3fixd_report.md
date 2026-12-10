# u3fixd report: U3 step 3d designed (fix the bench's SLOWER cells before the flip)

Lane u3fixd (opus), 2026-12-09, branch lane/u3fixd, base 7393fb645. DESIGN ONLY, no build go:
nothing under src/, cli/, lib/ or memfn/src/ changed. Evidence in `u3fixd_evidence/`.

## Summary

`docs/design/checkers.md` gains REVISION 12: a new build step, "Step 3d", in the section "U3: the
default flip", between step 3c and step 4. It has four units that land separately:

| unit | shape | abi (R-2 / D207) |
|---|---|---|
| 3d-C | intra-artifact calls go through `static <prefix>__<entry>_body` bodies; the exported entry becomes a forward (the VM's `_run` precedent); 7 emitter sites; every artifact of both engines | STEP: the `_in` entries' text is D76 scaffolding, and internal declarations are added |
| 3d-A | one emitted priming walk per direction, with two compile-time short-circuits: SYNC-PRIME and the LENGTH FOLD | none (lever-only) |
| 3d-B | PRIMED RESEED on the five non-hat re-seeding rows, admitted by the new machine fact `s0-fresh`; the hat rows and the kit's window reseed keep `DFACT_PRIMED` | none (lever-only) |
| 3d-D | the scan's entry jumps past a NEXT skip that the handoff has already verified, decided by a compile-time implication fact | none (program-only; (B) is re-pinned at the same abi if it moves) |

**The K < 0 verdict.** K < 0 is SOUND on a primed product machine where `s0-fresh` holds. It stays DECLINED on the erased VM-hybrid prefilter (W-L17).

The sign of K was the wrong boundary. Without the fact, K = 0 is unsound too: witness `(?<=zq)(?<!bzq)X(?:bzqX)*c`, RUN, F-3.

This corrects u3slow's premise that "K >= 0 rests on the existing argument". That argument ("nothing begun earlier is pending") fails on a primed machine whose running `s0` is not the fresh start.

**Other recorded points:**
- The residue is not given a decline predicate. It is named under the public deny if the re-bench reads it SLOWER.
- The acceptance is a pinned re-bench of all of Part A at the 3d tip, under the frozen D195 rule. It is step 4's precondition.
- The dial: the budget stays 16,384, and no `--tune` cell is added for the deny or the budget.

## Revision

**checkers.md:**
- The STATUS line now reads "rev 12".
- A `## REVISION 12` block sits above REVISION 10.
- The units table's U3 row now reads "DESIGNED, REVISION 12" and names step 3d.
- The "Step 3d" section is inserted before "Step 4. THE FLIP". It contains: the trigger and the ruling; the tree and runs F-1..F-3; the standing questions; the units table; the four fixes, each with its defect class, mechanism, sibling count, fix, measured effect, general form, emitted text and abi, answer identity, plants, and what is deleted; the residue; the acceptance; the dial.
- It LIFTS the U3 non-goal "PRIME at the decline sites" for the five rows only, because 3.10's trigger fired.
- There is no new component or seam, so the ARCHITECTURE NOTE stop does not apply.

**The runs (`u3fixd_evidence/README.md`):**

- F-1, PLT census: `scripts/census.sh BIN OUT LIST [flags]` -> `plt_census.tsv`.
- F-2, the `s0-fresh` fact: `scripts/fresh_fact.py ART.c` -> `fresh_fact.tsv`.
- F-3, B's soundness experiment: `scripts/hazard.sh build/pcrec-harness OUT` -> `hazard.txt`.

The worktree's own build at 7393fb645 was used for all three.

## Fix A

**Class.** A fixed-length dependent chain with no early exit, in `seed_emit_primed` (one emitter, 2-3 sites per artifact).

**Two short-circuits.** Both are read off `PcrecPrime` at compile time, and no tuning constant is involved:
- SYNC-PRIME: scan back for the latest byte of a synchronizing class, then walk forward from it.
- LENGTH FOLD: a one-class table becomes `after[min(k, before)]`.

**One walk.** A `static inline` walk per direction serves AXIS D's sites and 3d-B's reseeds.

**Search-site manifest.** The backward scan is a declared search site, entered as a `pending` row in `tests/memfn/site_manifest.tsv` (C17).

**Measured (u3slow, RUN):**

| cell | before | after |
|---|---|---|
| `reach-dense` large | x1.71 | x0.21 |
| `grow-nlb-x300` large | x20.07 | x0.87 |
| `grow-lb-alnum36` short | x1.03 | x1.14 (the cost caveat) |

The cost caveat leads to the open question `sync-guard`.

**Named, not built.** The RUN FOLD. Its trigger is the residue.

**Plants.** S-NEW-2..5. Their REACH comes from a `prime=` trace field.

## Fix B

**Class.** A site is declined on a fact broader than its hazard: `DFACT_PRIMED` on the RESEED row, which covers 7 `CAND_DECLINE_RESEED` rows.

**The hazard, stated exactly.** The running state is `s0` at q while the fresh primed start at q is not `s0`. A thread begun before q is then carried only by `s0`'s future, and the restart drops it. This needs a construct whose truth a longer past can turn false (a negative lookbehind, `\b`, a line start) together with a loop.

**The fact `s0-fresh`.** This is a new member of the 3.10 record. It is computed over the reachable (state, priming row, last class) configurations, charged to PCREC_MAX_TABLE_ENTRIES, and declines when that cap is exceeded.

F-2 results:
- The fact HOLDS on all nine primed bench cells and on W-L17's pattern.
- It FAILS on both hazard witnesses.

**F-3 (RUN).** The unguarded in-scan primed re-entry (named witness / random-alphabet fuzz / token fuzz, re-entry moves in brackets):

| witness | fact | named witness | random fuzz | token fuzz |
|---|---|---|---|---|
| `w1` (K=0) | FAILS | NOMATCH for `3 9` | 0 wrong [3,391 moves] | 93/30,000 wrong [20,502 moves] |
| `w5` (K=-4) | FAILS | NOMATCH for `5 11` | 0 wrong [0 moves] | 1,873/30,000 wrong |
| control `f6` (K=-4) | HOLDS | correct | — | 0 wrong [7,682 moves] |

The random-alphabet fuzz is a measured instance of the learnings §3 lesson about a control that does not reach the hazard. It explains why u3slow's 0-wrong fuzz did not find this.

**Proof (HAND).** If the fact holds, stepping on from q is a fresh primed search, whose accepts are the true matches starting at or after q. The row's guarantee G gives that none of them start in [q, L), so the accepts equal those of the reseed at L. G holds for any K on a machine that evaluates the look-behind, and fails on the erased machine.

**Row changes:**
- RESEED (5 rows) declines on `DFACT_S0_STALE`.
- A new `HAT_RESEED` row keeps `DFACT_PRIMED` for the two hat rows, whose `dfa_reseed_exact` premise is a one-byte-seed fact.
- WINDOW_RESEED keeps `DFACT_PRIMED`: its kit pricing would need a new fact across the seam, so it has a trigger instead.
- `req_k_reentry_sound` admits K < 0 on a product body that is primed and has the fact.

**Text change.** `pf_emit_ofs_reseed`: 1 emitter, 4 call sites; the hat's `pf_moved_reseed_of` is unchanged. Today it emits nothing on a primed machine; after the fix it emits the primed reseed through 3d-A's walk.

**Measured (u3slow, RUN):**

| cell | before | after |
|---|---|---|
| `grow-lb-alnum36` large | x2.65 | x0.82 |
| `asr-lb-varwidth` | x20.18 | x1.10 |
| `lkb-neg` | x1.39 | x0.90 |

**Witnesses.** The decline-table witness column gains w1 and w5. The witness is rebuilt from `fresh_fact.py`'s counter-path if REACH fails. S-NEW-6 and S-NEW-7, and control f6.

**Census (answer-free).** `s0-fresh` on default SEEDED machines.

## Fix C

**Class.** An intra-artifact call names an exported, interposable entry. In `-fPIC -shared` it goes through the PLT.

F-1 (RUN) counts the edges:

| artifact | intra-artifact PLT edges |
|---|---|
| DFA | 7 per artifact |
| VM | 4 per artifact |
| anchored filter form `^abc` | 8 |

The class is general to both engines.

**Sibling emitter sites: 7.** u3slow counted 4.
- emit_comb.c, 5 sites: `emit_match_def`, `emit_match_caps_def`, `emit_anchored_match_caps_def`, and `fwd_in` x2.
- emit_iter.c, 2 sites: the step body, and `__one_local`.

**The SPLIT shape.**
- The body is emitted as `static <prefix>__<entry>_body`.
- The exported entry becomes a forward.
- Internal callers name the body.
- The decision is made once per entry in the entry table, not in each emitter.

**Rejected alternatives:**
- an alias: not on Mach-O;
- `visibility("protected")`: ELF-only, with toolchain risk;
- `-fno-semantic-interposition`: that is the caller's flag, not pcrec's.

**Abi under R-2 / D207: a STEP.** The `_in` entries' text is D76 scaffolding, and new internal declarations are added. There is no entry, signature, stamp or `rx_info` change. The step gets the next abi number at landing, with the (B) re-pin and the grep-found readers. The (A) program region must stay at 0 DIFF; if it moves, STOP.

The emitted-text diff for an anchored-match artifact is in the step text.

**Spec.** match_api.md §3¶1 gains one sentence: interposing an exported entry changes no other entry.

**Check.** An opt-in PLT census card. It reads 7/4 today and must read 0 after the fix. Plant: S-NEW-1.

**Measured.** u3slow measured the `-fno-semantic-interposition` stand-in on `lka-pos` match: x1.11 -> x0.70. The forward jump itself is not measured; the re-bench measures it.

## Fix D

**Class.** A redundant entry check. Example: `lka-pos` (`item(?= done)`, `RX_REQ_HANDOFF "0"`, `run-pinned-bounded`). The handoff verifies `item done` at the position, and the first `rx_ofsskip` then re-tests the same position.

**Fix.** A compile-time IMPLICATION FACT: the NEXT row's test at the handoff position is implied by the verified run. Where it holds, the loop is entered past the skip block on the first iteration: one label and one jump, with no per-iteration test. u3slow's `noofs` variant tested per iteration.

**Answer hazard.** The elision must itself perform the skip block's RECOVER landing store. Plant S-NEW-8 covers this.

**Measured (u3slow, RUN).** x1.32 -> x1.13.

**Named, not built.** The verified-run fast-forward. Its trigger is that `lka-pos` is still SLOWER at the re-bench.

**Default movers.** Probably few. Five default probes all had `RX_REQ_HANDOFF "none"`. The list is declared before landing.

**Abi.** None.

## Acceptance

The inbox request's content is in the step text, under "THE ACCEPTANCE":

1. **Binary:** both binaries built at the 3d tip; the twin is the same commit's default.
2. **Cells:** the whole Part A set (21 patterns: lookflip 15, syntax 4, utf8 2; every regime; the `-fno-rev-end` arm). All of it runs PINNED, including syntax and utf8, which b154 ran at scratch tier. `grow-lb-alnum36` short is re-run once more in the same window.
3. **Rule:** the frozen four-row D195 rule.
4. **Output:** per cell, medians and IQRs, the verdict row, and the b154 ratio.

A cell this re-bench reads SLOWER is named in step 4's spec hunk. This re-bench is the record for the 3d tip.

**Residue.** `grow-nlb-x300` short (x2.14 after A+B) gets no decline predicate; u3slow's P1 would cost five cells that become FASTER or level. It is named under `-fno-long-lookaround-dfa` if it is still SLOWER.

**Dial (D206 addendum 2).** No trade: u3dial found that no budget separates the cells. The budget stays 16,384, and there is no `--tune` cell for the deny or the budget.

## Open questions

Each slug comes with its forces and my lean.

- **`sync-guard`**: should 3d-A's sync-prime be guarded on windows where a true match's own past is all non-synchronizing (the alnum36 short cost, x1.03 -> x1.14)?
  - Forces: there is no compile-time fact for "the subject's past", and a sync-mass threshold is a tuning constant with no derivation. On the other side, the cell may read SLOWER and be named.
  - Lean: no guard. Let the re-bench decide. If alnum36 short reads SLOWER, name it, and keep the RUN FOLD as the general fix.
- **`fresh-fact-seeded`**: should the build lane run the answer-free `s0-fresh` census on default SEEDED (one-byte context) machines?
  - Forces: today's seeded reseed rests on the same restart argument with `s1u[]` as the fresh start, so a FALSE there is a possible default wrong answer or a proof gap. Against: it costs a little lane time, and it is not U3's mover.
  - Lean: yes, run it in 3d-B's lane and report it; fix only on a finding.
- **`hat-primed`**: should the DFA-hat rows (`first-*-bounded`) get a primed reseed too?
  - Forces: their premise `dfa_reseed_exact` is one-byte-specific and would need its own design. No bench cell needs it.
  - Lean: no. Keep `DFACT_PRIMED` on the new HAT_RESEED row, triggered by a losing cell.
- **`split-name`**: is the body name family `<prefix>__<entry>_body` acceptable, given the compound parts' `<prefix>__<role>` family?
  - Forces: a collision is avoided by construction, but the build must prove it.
  - Lean: yes; the build lane checks it with the codegen symbol checks.

## STATE AT HANDOFF

**Commits on lane/u3fixd:**
- cdf180900: WIP evidence.
- The final commit: the checkers.md REVISION 12, this report, the history index line, and the final evidence.

**Checks:**
- `make -s test-plan-lint` and `make -s test-spec-history` read PASS.
- `scripts/lanecheck` was run to DONE.

**Rulings.** The last ruling applied is R-2 (owner "abi-interface: yes", now D207 on main). The rulings file holds R-1 and R-2 only.

**Not done (design only, no build go):**
- no build lane;
- no plants run;
- no PLT census card written;
- no re-bench requested. The manager writes the inbox request from "THE ACCEPTANCE" after the build.

**The design round.** It is owed per memory `pcrec-critics-on-all-work`: a design round before the build go. Suggested lenses:
- the `s0-fresh` proof and its start set (fresh_fact.py's start configurations);
- 3d-C's forward cost on `_next`;
- 3d-D's landing store.

**Box work.** Finished about 11:40; nothing is running.

OWED: none
