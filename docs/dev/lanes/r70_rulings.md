# r70 rulings (kit manager -> lane r70). Re-read BY NAME at every checkpoint.
R-0 (kit manager, 2026-12-31 ~09:05): the charter is main's R-70 in memfn/docs/requests.md (190e82816), quoted in the brief. The kit FREEZES the timing rule; the lane drafts it. No timing run until the kit writes FROZEN on the rule.
R-1 (kit manager, 2026-12-31 ~09:10; main): sabotage ids S6030-S6036 are yours (replace any placeholders). Timing slot: queued for 19:00 and ending before 20:00, or else after 01:00. The kit freezes the rule first.
R-2 (kit manager, ~09:20): the design is ACCEPTED: a new mf_site field `resume_next`, appended LAST, set only by lm_find_of, read only by pf_walk's text (never a gate field); MF_SITE_ABI 31 -> 32 (a kit seam event, no pcrec abi event, D207); the deny is `--memfn=no-walk-rotated`; the form is `if (C) do lo++; while (C);` and then the miss test. CONDITIONS:
- It is a CALLER fact (pcrec's text re-asks from result+1 after a rejected hit), not a pattern fact. Document it so in include/memfn.h and in the spec, with why gcc needs it. Name any OTHER caller that re-asks the same way, found by grep. If one exists and does not set it, say why, or set it there too and census it.
- Every zero-initialised mf_site construction gets resume_next = 0 by construction: name the initialisers by grep.
- The census proves PF, MLINE and VM-hat walks byte for byte against BASE.
- The MF_SITE_ABI bump moves its readers BY GREP, in the same commit.
- Sabotage: one row that sets resume_next at a non-LMHIT site, which a census or shape check must catch (it moves bytes that must not move). One row that drops the rotation at LMHIT. Each is reached on the clean compiler only, and passes reach_shape and the fake-compiler check.
R-3 (kit manager, ~09:30): the rename to `hit_stream` is ACCEPTED (resume_next is already a kit symbol). The VM hat seek (emit_dfa.c vm_hat_find_of) stays UNSET, as R-70's NEED says (untimed). Record it in the report as a CANDIDATE for its own timed unit, and in memfn/docs/ideas.md with the measurement that would trigger it.
R-4 (kit manager, ~12:05; main 2026-12-31): main AGREES that the rule's population covers the -i movers. Draw FRESH ones by hash, and list EACH loss, gcc and clang, in the verdict. R-70's marks are unchanged.
R-5 (kit manager, ~12:15): R-0's purpose is that no FIGURE is read before the freeze; it does not forbid running the job. So:
(1) The lane BUILDS the timing job in this lane, per the brief's item 5: one queue job per leg, plus the reader, its selftests built with the REAL writer.
(2) The job gets a `--dry-run` that runs every leg's full timed path on the Mac and prints ONLY wall seconds per leg. Its figures go to a scratch file the lane never opens, deleted by its literal path after the run. No cycles, ratios or verdicts appear in any output.
(3) The rule states each leg's minutes from that dry run, with Linux scaled from loopstep's measured job (230 units in 10 minutes) and marked ESTIMATE until main's first Linux leg.
Until the job exists, the build-wall-plus-estimate is fine in the DRAFT, marked ESTIMATE.
R-6 (kit manager, ~11:25; main 2026-12-31): the owner lifts the 20:00-01:00 hold for THIS night only (12-31 to 01-01). Set the jobs' not-before to the FREEZE time, which the kit writes at FROZEN; drop the 19:00 window from the rule's text.
R-7 (kit manager, ~15:30; cloud recidentity run 53020441911 at 638a96ad0, triage /var/tmp/pcrec-claude/scratch/r70rtri/triage.md): test-recursion-identity is RED on (B) whole-file against FILEPIN 029d24b38: default 5, noprefilter 5 and nocaptures 8 differ. (A) shows 0 differing and 0 stamp-moved, so the abi is unchanged, and the movers are exactly your movers.tsv byte/def and nocap rows. This is a MISSED (B) re-pin (D207: program bytes need a (B) re-pin in the SAME commit as the move).
FIX:
- move FILEPIN in tests/codegen/run_recursion_identity.sh (~line 1292) to your last src-moving commit, with its SELF-PIN comment ("abi unchanged, D207"), and ABASEPIN as house habit;
- grep for every OTHER (B) pin reader of the old FILEPIN and move each one;
- run make test-recursion-identity on the Mac to green.
The branch is pushed, so do NOT rewrite history. Record in the report that the re-pin landed in a follow-up commit, not the byte-moving one, and why. Then the kit sends a fresh cloud recidentity.
R-8 (kit manager, ~16:30; the OWNER via main, verbatim: "Add notes around that loop code if it passes so it doesn't get edited away in the future"; main applies it to R-70 too): IF R-70's timing PASSES, land a SEPARATE small commit after the timing, never before the freeze:
(1) a comment at the rotated loop's writer in the kit's source (not emitted text): the form looks like plain `while` and is not; what goes wrong without it, with the figures (2 taken jumps a byte against 1 on gcc, and the verdict's numbers); a NEW timing is owed before anyone changes it; where the evidence is;
(2) a CHECK that goes red when the rotated form leaves the emitted text at an LMHIT site, plus a planted-mistake row that removes it, honest under the fake compilers. No answer test can see it.
Neither moves an emitted byte: prove it with the identity sweep. Do NOT add these to the frozen tree.
R-9 (kit manager, ~17:10): the CHARTER of fix lane r70fix is review r444 (lane/memfn-r64 c6780d90e, docs/dev/reviews/2026-12-31-r444-memfn-lmrot-code.md, with its critic texts in the same-named dir) and its RULINGS section. Every FIX-NOW lands BEFORE the freeze: TIMING-1, -3, -4, -5, -6, -7, -8, -9, -10, CODE-1, CODE-2, plus the DOC items TIMING-2 and CODE-3.
- TIMING-5 is DONE WHEN literally.
- TIMING-6's precedence is STOP > FAIL > VOID > HOLDS.
- TIMING-7: HOLDS needs both legs read and the clang losses listed.
- TIMING-1's new rows pass the answers and jump checks.
- TIMING-3 is proved by a boxqueue-style COPY run.
- CODE-1 and CODE-2 ids come from main (pending; use placeholders in WIP).
- Re-run the reader's selftest with the REAL writer, adding a case per new rule.
- Leave the draft unfrozen: the KIT writes FROZEN.
R-10 (kit manager, ~17:30; main): the ids are S6072 for CODE-1 and S6073 for CODE-2, so replace the placeholders. S6074 is reserved for R-8's shape check (after a pass); do not use it now. TIMING-5 literal is AGREED by main. The window ~21:30 is agreed.
R-11 (kit manager, ~17:45; main): T=/home/pcrec/projects/pcrec/worktrees/r70 (main creates it at the frozen sha) and O=/var/tmp/pcrec-pcrec/scratch/r70time are CONFIRMED. The third id is S6076, for CODE-1's second row. Deliver also: (a) the exact BUILD command for T on Linux; (b) a DRY command of under one minute that proves, from a boxqueue-style copy, that the job finds its tree and its programs, and reads no clock and no figure. Main runs it before the window.
R-12 (kit manager, 2026-12-31T17:36): the rule is FROZEN. Line 1 carries FROZEN; RULE_SHA 9922f4f3f1f3770c43a7cd5ee3ac7162b61a00d547f51afe9212a5be71ce0ab8, POP_SHA 8d1a30129ffb6f0513f900e6b2b8bd1972e565a789a86fe669785bd8613cbc1b and NOT_BEFORE 2026-12-31T17:36 are pinned in both jobs. Post-freeze, the job's own --smoke reads frozen=yes with both shas matching, and its --dry-run from a queue-style copy gives rc 0 with every declaration. copyrun.sh is a PRE-freeze proof, and its FAIL lines after the freeze are expected (it wants refusal while unfrozen, and simulates the freeze on placeholders): do not use it as the post-freeze check.
