# CRITIC checks (opus): memfn-landctx3-design (r253, sized re-check)
Read /var/tmp/pcrec-claude/scratch/crit-memfn-landctx3-design/COMMON.md first. Your dir: <round>/checks/.

ONE QUESTION (two sub-parts): can each check rev 2 proposes FAIL on the defect it targets, with a witness that REACHES
the site, over a counted population, and is its control independent of what it controls?
 (a) THE G2 CHECKS: THE EXACT CHECK (`pctx_exact`, rev 2 ~815-835), THE EXPECTED CHOICE (~826-846) and its inputs,
     THE PC2 IDENTITY GATE (~847-855) and its causes, THE GENERATED SPACE (~856-889: the member-landmark layout and the
     BODY-row axis, each with a reach counter and a floor), and the SABOTAGE ROWS (~890-942) incl. LC-0's
     `pctx-head-is-landmark`.
 (b) THE ENUMERATING CHECKS (a)-(e) (~769-799) as gates, run over the NEW row: does each named check exist at the build
     tree, does it go red as claimed or is it silent as claimed, and is the list complete (grep for every other check
     that enumerates `--list-axes` rows, kit rows, REACH tables or identity arms)? Q-9 (register row 46) on its merits.
     Plus the G2 goal cells (rev 2 "Goals", ~251-290) against flipcen_report.md: all 12 C-b1-stated patterns covered,
     measured or excluded with a reason (F12).

Aim points (from r252's ruled lessons, not findings):
- A FILTER (reject-only) design: every UNDER-checking plant returns a superset the end-to-end oracle cannot see (the
  DFA re-verifies), so the checker must be an EXACT kit-level comparison. FIRST name today's family check's direction
  (memfn/tests/g2/g2_pres_run.c `pres_check`: one-sided or exact?), then whether THE EXACT CHECK as rev 2 WRITES it is
  exact on both landmark kinds (member and run; the run's reply extent).
- PLANTS ARE YOURS ALONE. For every sabotage row expressible as an edit of the EMITTED C, build it as a splice mode
  (copy kit/checks_r252/ or kit/splice/ into your dir and add modes) on a witness the row names; run it under a
  kit-level EXACT harness (kexact.c is the r252 shape) AND the drill, and classify each: RED (the stated detector sees
  it on the stated witness and layout), GREEN-ON-WITNESS (the stated witness misses it), NOT EXPRESSIBLE in emitted C
  (say why; argue from the code whether the stated detector reaches it). A row whose detector is the G2 driver: read
  today's G2 presence harness (memfn/tests/g2/g2_pres_gen.c, g2_pres_run.c, memfn/tests/run_g2_pres.sh) and check the
  generator, extended as rev 2 says, can produce the witness, and that each new reach counter can fall below its floor.
  You MAY gcc-compile copies of G2 sources in your dir against the review tree's build/libpcrec.a (no make).
- THE EXPECTED CHOICE must be derived from stated facts independent of the kit's own decision: list its inputs against
  every cell that can send a precheck site elsewhere (`on_miss_leaves`, render/BODY rows, the floor cell) at the
  build tree, and drill one site per cause.

Status lines owed (r252 ids): F6, F7, F8, F10 (a)(b)(c), F12, and F16(e) (the card's driver loop).
Do NOT spend effort on: the accessors and premise sentences (premise-fixind lens), owner quotes, the spec-hunk owner
question (coordinator).
Compile cap: 300 (state matrix products first).
Output: <round>/checks/findings.md (pre-created; APPEND only). Deliver: <round>/checks/deliver.txt.
Append each finding the moment you have it, one append per finding.
