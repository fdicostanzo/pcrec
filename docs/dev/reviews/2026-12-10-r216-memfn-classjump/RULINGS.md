# Rulings in force for round r216 (memfn-classjump, design) — frozen 2026-12-11 00:00

Subject: docs/design/memfn/class_jump.md rev 1 at 72ac356ead4a50ae793ba9bb41a4779ba516201c (branch lane/classjump =
origin lane/memfn-classjump). Main at the freeze: origin/main cc07c9479798a48176fb5a2915c279cf813ef819.

## A. R-52 and its amendments: the lane's rulings file, VERBATIM (its only record you can read)

R-52 and amendments 1-3 are filed by main in memfn/docs/requests.md, but main's copy is local-only (not in any commit;
`git show cc07c9479:memfn/docs/requests.md` has no R-52). The lane's rulings file (gitignored) is quoted verbatim:

<<<
R-1 (owner, verbatim, via main): "class-jump-design: yes with the fourth arm". It answered his own question: "On the successful hit of the scalar jump, is there simd value in either scanning back or the subsequent verification of the span?"
R-2 (main, R-52 as summarized by main 2026-12-10; the requests.md text is main-local): four arms, measured on Linux first (AVX2 movemask), then the Mac:
   (1) today's emitted COVER;
   (2) D-hors;
   (3) B (the scalar jump with a reverse resume past the rightmost failure);
   (4) B + SIMD verify in BOTH directions (the back walk and the forward confirm), the SIMD layer, off by default, D147 acceptance.
   In scope: D-hors's hit-dense loss (1.05-1.24x), to be explained or fixed, never silently; and the \w{40} hit-dense loss to the DFA run counter (the class-table fix). Every arm's measurement card ships in the same change as its form.
R-3 (kit manager): NOT R-48 (NEON V); its own request. Classscan's numbers are directional (the Mac). A byte move needs Linux readings (D144 add. 1).
R-4 (R-52 amendment 1, via main; the owner's observation, verbatim: "You were already working on the simd class span test. The last verify part is just that test"): arm 4's FORWARD verify IS the existing V form (x86 V, block_span.md; NEON V, neon_v.md rev 2.2). The design COMPOSES B's jump with V's block test, not a second SIMD class-span test. The ONLY new SIMD piece is the BACKWARD step's reduction (the LAST failing lane, to resume past it). Say whether V's interface already yields it or needs ONE added output, and where it lives (D204: the V level table and its writers own it).
R-5 (R-52 amendment 2, via main). The owner's observation, verbatim: "Thinking about that, there is probably a length for which the reverse is worth simd. For a length L, it will jump forward and probably hit no more on average than half way through the L. Therefore, if half L isn't at least some N, it isn't worth it." RULING (main): the backward step's SIMD-vs-scalar choice is a DERIVED cut-over (D149), from the per-byte scalar cost, the block cost and the expected backward distance; never a hand-picked N. Main's reading, FOR THE DESIGN TO TEST (not the owner's words): about L/2 holds when hits come from real runs; a lone class byte gives a short walk (roughly geometric in the class density p, mean about p/(1-p), capped at L), so the cut-over depends on L AND the density regime.
R-6 (OWNER, directly to the kit, verbatim): "There are different approaches to the B plus simd. One could also scan forward (simd?) looking for the end then jump back the fixed width and block test. If the block was variable min/max then scanning backwards to the front might be better. Or, you could jump back full width and scan forwards for the start which also allows constant forward scans but involves more bookkeeping as you might jump a gap." Filed by main as R-52 amendment 3: arm 4 has THREE compositions (4a back-first; 4b forward-first; 4c jump back to p and scan forward), all measured on the same cells.
R-7 (main): am. 3 is FILED as R-6 states. The run-END question is NOTED with a trigger: if a measured matcher re-scan cost shows on a REAL cell, report it; it is a follow-up request, not designed here.
R-8 (OWNER, directly to the kit, verbatim): "For the table lookups vs range: make sure you note that's Mac measurements because that kind of detail might not hold on i86". Every class-membership-spelling finding (table vs range) is labelled MAC DIRECTIONAL and stays an OPEN, possibly per-ISA choice until Linux measures it.
>>>

## B. Main's rulings on the design's own questions (2026-12-10, by message; no committed record)

- Q-3: NO. A comment block emitted with one search form is program text, not scaffolding, under D207.
- Q-4: YES. cover_cap.md §11.4's width timing includes CJ's K 64/1000 cells.
- Q-10: YES. The membership spelling is an open per-target column, settled per ISA by measurement.
- Q-2: for the owner, asked with the Linux (L0) numbers. (Not ruled.)

## C. Decisions in force (read them in `decisions_at_main_cc07c9479.md` beside this file = `git show cc07c9479:docs/dev/decisions.md`)

D147 (+ addenda, incl. 8, 8.1, 8.2), D149, D155, D204 (+ addendum 1), D207, D77, D144 addendum 1, D174, D176.
NOTE: D147 add. 8.1/8.2 and D204 add. 1 exist on main cc07c9479 but NOT in the subject commit's own decisions.md
(the subject predates them). They are in force for this round.

## D. A denied-ledger entry the subject cites, quoted (memfn/docs/journal.md is DENIED to you; do not open it)

The subject cites "Linux job 711's LOSS (memfn/docs/journal.md 2026-11-20 20:35)". That entry, verbatim (the whole
entry; the next entry is unrelated):

> ### 2026-11-20 20:35 — 711 checkorder GREEN: every arm LOSS (frozen rule 28b518b84de080aa)
> Run /var/tmp/pcrec-pcrec/scratch/memfn/checkorder/run-20261120T194521/decision.md; wall 2,978 s (the estimate was 6,405).
> - Header: QUIET SAMPLE BUSY (sample max 17 %, cap 20 %); 12 void repeats; 2 cell-arms INCONCLUSIVE-NOISE.
> - Verdict per arm vs FRONT: FJUMP, REV, REVMEM, ALT and RANK all read LOSS (repeated LOSSes). FRONT stays.
> - Shape (POST-DATA reading, selection-biased):
>   - Every non-FRONT arm loses on hit-dense (10-14 cells): the extra per-check cost is paid when the checks pass.
>   - REV wins where failures land late (near-miss-in 20/20, nm-d75 23/25, miss-heavy 18/20) and loses where they land early (head-miss 17 of 25).
>   - FJUMP (the jump alone) wins head-miss 19/25.
>   - ALT wins at both ends (head-miss 22, nm-d75 23, near-miss-in 16) but loses nm-d50 15.
>   - RANK (rarest first, mixed sites only) is flat: 12/17/11.
>   - Near-miss WIN majorities were reached by FJUMP 72/126, REV 80/127, REVMEM 69/102 and ALT 88/127. Each arm's repeated LOSSes decide it.
> - Reading: a check order wins only where it matches where failures land, which is a subject property unknown at compile time; and every reorder costs on hits. No compile-time order replaces FRONT. Logged in ideas.md. No build.
