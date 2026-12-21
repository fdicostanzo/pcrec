# CRITIC AGGREGATION: looklocate (r268)

## Findings

### AGGREGATION-1: "the wide run contains the narrow one, so no cost choice is left" is false; removing S1's cost rule loses the consumed landmark
CONFIRMED. Severity: speed + design (it is the premise of the General form and of RM-2). Effort M. Blast radius: every withheld pattern whose best consumed run or byte is not the root's HEAD.
Note, "The general form": "With the widest sound span stated there is no cost choice left in pcrec between BACK and the consumed run: the wide one contains the narrow one and the kit may still pick a consumed byte. S1's question becomes soundness, a machine fact."
Code: BACK is `lg ++ HEAD` (src/facts/req.c `rb_top_back`, 1741-1750), clipped to the FIRST 32 positions. `best` (what S1 protects) is the most informative run ANYWHERE in the pattern, or a necessary byte at a bounded K. BACK contains it only when it is the head, unclipped. The kit then sees one run and cannot pick the dropped one.
Run: `kit/pc.sh base|wide byte ""`, all on the DFA route; instructions:u, 20 no-match searches of 1 MiB of English-like text ending in ` xqz` (about 10.4 M of each figure is the subject fill; one run each, signs):

| pattern | base run / landmark | wide run | base | wide |
|---|---|---|---:|---:|
| `(?<=the )e[0-9]{1,3}xqz` | `[30-39]78717a`, K 3 | `7468652065[30-39]`, K -4 (`xqz` gone) | 10.5 M | 102.8 M |
| `(?<=te)(?:z.|.z)` | byte `z`, K 1 | `7465`, K -2 | 10.5 M | 100.8 M |
| `(?<=a{32})z` | byte `z`, K 0 | 32 x `a`, K -32 (`z` gone) | 10.5 M | 45.7 M; on `a{40} ` text 25.8 G |

These lose on ordinary text, not only on "text dense in the newly picked byte" (the note's trade in "Goals served"). A residual chooser also stays: `rb_top` still compares the two by `rn_cmp` (information, then rarity), so (a) in question 1 keeps deciding which span the kit ever sees.
Reach: in a 165-pattern random sample of the T tree's 875 distinct `(?<=` patterns (byte; 142 compiled, 42 withheld) only `(?<=a{32})b` has this shape, so it is a hole in the general form more than in the corpus count.
Consequence for the siblings table: [L3-BYTE-LANDMARK-WIN] is NOT "absorbed ... the kit picks by rate" (its shape is row 2: the kit's set lead only fronts the entry check, the loop re-enters on the run); [L3-RUN-CAP] and [L3-BACK-CLIP] do not leave the "fit unchanged" (row 3).
Fix: state the general form as "the widest span that CONTAINS the consumed landmark", and keep one declared cost row for a BACK run that does not contain it; or state both spans and let the kit pick (a seam change: say so). Correct the two siblings.

### AGGREGATION-2: RM-2's soundness question already has a declared home, `decline_rows[]`; S4 "AS-IS" would leave a second answer
CONFIRMED (code read) for the two existing homes; SUSPECTED for the duplicate (confirmed by RM-2's design text). Severity: design / maintenance. Effort S. Blast radius: RM-2, S4, the Appendix.
"May this machine restart at K < 0" is answered today in two parts: `req_k_reentry_sound` (src/gen/emit_dfa.c:10428, primed) called from `pf_handoff_applies` (:10455), and the machine-decline table `decline_rows[PCREC_DSITE_RESEED]` = `DFACT_S0_STALE` (src/ir/dfa.c:4508-4517), which NEXT's `handoff-reentry` row carries as `CAND_DECLINE_RESEED` (emit_dfa.c:12005). RM-2 asks the same question EARLIER, to choose the run. The note names `pcrec_dfa_primed` as RM-2's only new reader (Seams, row 2), never names `decline_rows[]`, and classes S4 AS-IS. Built so, either RM-2 omits the fresh-start half (it states a wide run that NEXT then declines: narrow landmark lost, loop back on (g)), or it restates both halves beside S4.
Fix: S4 becomes SHARED: one predicate "a restart at K is sound on machine d" (primed AND no RESEED decline), read by RM-2 and by NEXT; add `decline_rows[]` to the Appendix and to the ir -> gen seam row.

### AGGREGATION-3: question 1 misfiles the landmark walk: it chooses WHAT to search for, by rate
CONFIRMED. Severity: doc / design. Effort S.
Note: "Three more read rates to decide WHETHER to search, not for what: ..., the landmark walk's margin". `pcrec_lmwalk` (src/gen/lmwalk.c, "THE CHOICE RULE") tries every top-level class position and keeps "the passing one with the largest margin, then the leftmost": the margin picks the landmark's position, and the LMHIT site (src/gen/memfn_sites.def) searches for that set. It is a ninth chooser, in pcrec, by a rule that is neither (a)'s nor (d)'s, which matters to "which one should they share".
Also absent, and declared rows both: NEXT's `pred-memchr` (N12, emit_dfa.c `cand_rows[]`, the attempt engine's predecessor byte, kit site MLINE; same class as (g)), and LOCATE's `cover` (kit site COVER: the kit's window pick at a second site, same class as (f)).
Fix: add the three rows. Say why the walk stays apart: its build is declined on a primed anchored machine (`PCREC_DSITE_LANDMARK`), so the feature's primed population does not reach it. Name [LANDWALK-WINDOW] as the row that would merge it.

### AGGREGATION-4: F-1 is already filed, as [L3-BOUNDED-RUN-REFINE], and the siblings table omits that row
CONFIRMED (`grep -c BOUNDED-RUN-REFINE` on the note: 0). Severity: doc / design. Effort S.
plan.md [L3-BOUNDED-RUN-REFINE]: "bounded one-byte consumed bests with no handoff (`(?<=foo)b`, `(?<=foo)[bc]`) block BACK too; the same shape, trigger unchanged" (review r66 EMIT-1). F-1 presents `(?<=foo)[ab]` as new, and its fix (RM-2 sees only STATED runs) is a second, different fix from that row's (gen-tier dominance facts). The row's trigger is "L2's design, or a measured loss".
The row also lists the byte/utf8 asymmetry of `(?<=a)(b)\1x`; whether RM-2 closes that too was not tested.
Fix: cite the row in F-1 and in the siblings table; say whether RM-2 closes it.

### AGGREGATION-5: [LOOK-STARTSET] is a missing sibling, and it is the direct follow-up for (g) and (h)
CONFIRMED missing (`grep -c LOOK-STARTSET` on the note: 0). Severity: doc / NOTE. Effort S.
[LOOK-STARTSET] (subject/plan.md, the row after [LOOK-LOCATE]) makes the start set and the k-set walk read the same lookaround item. Those are choosers (h) and the input of (f): where the wide run is refused (unprimed, hybrid, both "keep today's run") they are what the loop scans with. Its body adds that a second reader of the item triggers moving the item's assembly from req.c to desc.c; the note should say whether RM-1 counts as that reader.
Fix: one siblings row plus an unlock with that row's own trigger.

### AGGREGATION-6: as a start-table slot, RM-2 would be read under a counterfactual deny mask
SUSPECTED (confirm: write the slot's `reads`/`under` cells and run the self-check's `table-read-cycle` walk). Severity: design. Effort S.
Design decision 1 offers "a new slot of the start table, or a choice in front of PRESENCE" as equals. `cand_nodes[]` (src/gen/emit_dfa.c, PRESENCE, NEXT) reads NEXT `.under = PCREC_NO_REQ_HANDOFF`; those NEXT rows read `run_pin`, which reads the run. Today's rule depends on that same deny (`fwd_reentry` in facts.c:286) through `cx->opt`, the compile's own word. A slot answering under the ASKED mask gives the counterfactual read a different run from the artifact's; and a row that also asks "does NEXT re-enter" closes run -> PRESENCE -> FIRST -> NEXT -> run.
Fix: add this as a constraint on decision 1: the choice reads machine facts and the compile's own options, never a slot's answer or a mask. The home itself stays the design step's.

## PROBED-AND-HELD

- Declared-table census before the note: sized and unsized `static const` arrays in src/ and memfn/src, `cand_nodes`/`cand_rows`, `rb_top_rows`, `rn_choice_rows`, `decline_rows`, `lmwalk_conj`, `fd_rows`, `fn_rows`, all 12 DELEG_SITE rows. Homes found: pick = `fd_rows[]` PRES rows; restart = NEXT `handoff-reentry`; soundness = `decline_rows[]` (finding 2).
- No second kit mechanism: `req_pres_spans` (emit_dfa.c:1585) states the run at a signed `omin` through the one constructor; no new DELEG_SITE, act or field is needed. S6, S8, S9 hold as described.
- "Reuses `handoff-reentry`": in the sample, of 30 withheld DFA patterns 23 take `handoff` under `wide` and 7 stay `none`; no DFA artifact took an exact-start row above it.
- "Hybrid keeps today's run" is right: `(?<=(foo))bar` goes from `dominated` + `run-pinned` (one search) to `emitted` + `run-pinned` (two) under `wide`; 5 VM `memchr` artifacts likewise gain a pre-check.
- S13: the pin needs the consumed run; `pf_window_of` reads run and pin together (emit_dfa.c:7840), consistent with the RM-2 hazard line.
- `(?<=foo)[a-c]` states no run on base and `666f6f[61-63]` on wide: F-1's behaviour is real.
- Compiles used: about 335 pcrec, 12 gcc. Nothing denied leaked into view.

## End

CRITIC COMPLETE
