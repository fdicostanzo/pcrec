# fliparch report: [FLIP-LOSSES] architecture note for the pre-verify (b) and the seed-state skip (E)

Lane fliparch (opus), 2026-12-15, the pcrec-architect skill (sections 3-7). Read-only on product code; one
build of build/pcrec at T for single-pattern compiles and a stamp census.

## Note

- Path: docs/design/dfa_engine/flipcand_arch.md (STATUS DRAFT; FORM full, at least 9 decision sites).
- Tree: T = 45aa532be (lane/fliparch cut from main). Requirements: [FLIP-LOSSES] @T, fliploss1_report.md
  @cddbeb5b2, flipspike_report.md @28844d344, jitloss_report.md @d4e824f22 (context).
- General form: a restart of the hosted DFA at a candidate is two facts. (E) it may fire from every FRESH-START
  state (the seed image, proved fresh), today's `s0` rule being one member; its proof is restart theory's Lemma S0
  and EN / `s0-fresh` generalised to every seed-image state. (b) a candidate's LEFT CONTEXT is a necessary
  condition stated as positions-as-sets at negative offsets on the kit's existing landmark site (PRE), derived from
  the machine's tables; the kit chooses how to check it (D146/D157), so [LOOK-LOCATE] later joins the same
  statement instead of building a second path.
- Remodels that land first (byte-identical, size S each, listed for the build-go briefing per D191 add. 2):
  RM-1 one "seed image" primitive in dfa.c (the hand row x atom loops become callers); RM-2 the `s0-fresh` walk
  takes a target state set (called with `{s0}`); RM-3 the NEXT block's entry state set as a `cand_rows[]` field
  read by `pf_open`, `pf_close`'s premise and the block-fires population (`pf_reseed_can_fire` /
  `dfa_s0_reentered`). Conditional RM-4 (register rows 21 + 30) only if the design emits a pcrec-side check
  between the landmark hit and the move.
- Register: rows 10, 21, 22, 30, 52, 6c, 12, 47 looked up and disposed; no new rows proposed.
- Findings worth the manager's attention:
  1. E's soundness rests on a machine fact that exists today for `s0` only (`s0_fresh`, the RESEED decline and
     its witnesses); the spike's "a seed state holds only look-behind context" is the claim restart theory must
     prove (H3).
  2. (b) must keep restart theory's row guarantee (land at or before the first start of BOTH the true and the
     empty-past match); a filter on true left bytes can break it where the window reaches behind the scan
     position (H2). This is a second source of the spike's k = 1 failure class.
  3. E widens precondition (8)'s population read by the scan-edge pass through an existing gen-to-opt edge (S8).
  4. At T the jitloss lkb-pos cell `(?<=item )done` is in (b)'s population (handoff, K 0, primed); the spike did
     not measure (b) on it.
- Population at T (C11, deterministic stamps): 202 handoff patterns (K 0: 177, K > 0: 9, K < 0: 16), 191 primed
  re-seeding patterns for E, 68 non-reseeding primed patterns outside E. Script and table:
  docs/dev/lanes/fliparch_evidence/pop_at_T.py, pop_at_T.tsv.
- Owner question: one CONFIRM, `flip-recovery-bar` (D186's per-regime bar governs both mechanisms; a residual
  dense loss of E comes as a named exception). Leaning: confirm.

## Self-check

- Every site-map row has a command (C1-C16), a class and a goal/rule; the counting commands were re-run at T at
  the end (14 NEXT rows, 7 re-seeding, 10 `pf_open`/`pf_close` lines, 10 decline sites, 1 facts reset, 10 start
  cell spellings, 8 FLIP-LOSSES commits): all as written.
- Counts built from name lists are marked as floors ("at least 4 hand loops", "at least 9 sites").
- Zero-hit vocabulary terms are listed (seed image, fresh start set, pre-verify: new shapes).
- Every CHAIN->TABLE/SHARED/ACCESSOR/WIDEN row appears under a remodel or a register disposition: S1/S2/S3/S8
  (RM-3), S4/S5 (RM-1), S6 (RM-2), S9 (conditional RM-4, row 21), S10/S11 (the feature's own seam fact, H1/H7).
- No algorithm, field layout, schedule or test design outside "What the design step must decide".
- Plan rows cited by tag, no spec line cites, no `plan.md:N` cites (grep of the note: 0 hits).
- Not done: no critic round (never the writer's); no timing (the note measures nothing but the stamp census).

## STATE AT HANDOFF

- Branch lane/fliparch: the note, this report, the evidence directory, the dfa_engine/CLAUDE.md line, the history
  index line. Tip sha in the handback message.
- Rulings file fliparch_rulings.md: read at start and before the report and the commit; empty, no entry applied.
- Next: the manager's pcrec-critic ARCHITECTURE round on the note; relay `flip-recovery-bar` to the owner.
- Scratch: $PCREC_TMPDIR/scratch/fliparch/ (safe to delete).
- OWED: none.
