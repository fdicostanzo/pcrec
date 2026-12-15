# Lane spansarch: report

## Summary

The lane wrote the architecture note for R-54 (the class-run SKIP site) and R-53 at k = 1 (the one-set find), with
R-53 k >= 2 placed in the general form: `docs/design/spans_arch.md`, STATUS DRAFT, FORM full. It touches at least 8
decision sites, found by grep at T = bea851562. The critic round is r238, run by the manager.

Findings:
- **The PREMISE TEST passed.** `git grep -n pick_skip_states bea851562 -- src` found 9 hits; the 192 rule is
  `bestcnt = 191` / `stay > bestcnt`.
- **Both operations already exist kit-side as one loop.** `MF_OP_FIND` and `MF_OP_SKIP` share generic.c `find_loop`,
  and `vocab[]` already holds SKIP/ASSIGN. So R-54 = R-53 k = 1 over EXIT composes kit-side. What blocks it is on
  pcrec's side:
  - (a) ADVANCE sites state their range as opaque hook text only (`PcrecAdvance`, its set "descriptive only"; FU-1,
    WIDEN).
  - (b) pcrec makes the STAY CHOICE before it describes any site (S1, RM-1; a facts-UP reply, A-PLAN fires).
- **R-53 k = 1's home is already shared.** One describer (`pcrec_emit_find`) has 6 builders, and the set is offered at
  every count.
- **k = 1 IS the first member of the k-family** (FIND over k SET terms, nterm = 1). k >= 2 needs the [CAND-SPAN] facts
  and one k-term describer (P-3: COVER would otherwise be the second describer).
- **No STOP condition.** R-54's "table AND short list" wording crosses D187, but that changes a field's form, not what
  is built. It is put to the owner as a CONFIRM.

## Note

`docs/design/spans_arch.md` (commit f7b928b8f on lane/spansarch).

Remodels that land first:
- RM-A = register row 52, one pure-stay primitive. It is the same unit as flipcand's RM-5, so it rides with that
  unit, not twice.
- RM-1 = the M2.1 delegation. The choice leaves `pick_skip_states` for the kit's row, and pcrec keeps its soundness
  declines as eligibility. The gate is byte identity: a kit ROW or SEAM event, `REQ-OPEN R-54`.
- RM-2 = the PF rows state the set, not the method (the pcrec comments and the match_api §6.3.4¶3 value). It joins
  the abi event of R-53 k = 1's first kit form.

Feature units: FU-1 (the ADVANCE range stated as values, plus the walker kind) and FU-2 (the chosen-states reply).

Proposed register rows: P-1 (one in-loop dispatch for skip arms and scan edges; trigger: a fifth arm) and P-3 (one
k-term FIND describer; trigger: R-53 k >= 2 or [CAND-SPAN]).

Owner questions (both CONFIRMs):
- `exit-set-form`: set only, per D187.
- `prime-span-in-unit`: [PRIME-SPAN] stays unscheduled.

Disagreements with flipcand_arch.md (for main; per R1, listed, not resolved):
- DIS-1: the STAY fact's form. flipcand has table + short list; this note has the set only (D187).
- DIS-2: flipcand says "none new" for calls. This note names a define-then-read call on the STAY seam, so the reply
  is known before the tables are written.
- DIS-3: the 4-state cap. flipcand H12 treats it as part of the moved choice. This note treats it as pcrec's dispatch
  budget, stated to the row.

## Self-check

- [x] The PREMISE TEST command is quoted with its count (C1: 9).
- [x] Every command was re-run at T in this lane. All counts matched except one: C3b printed 3, not 0. There are three
  whole-`DfaForm` copies (15190, 15879, 16750), now named in the note as generic writers of `nskip`/`skip`.
- [x] The "today" numbers carry their command. The build is named: `build/pcrec` at T, Mac, `make -j8 CC=gcc-16`.
  Nine single compiles, for shape only. Nothing was timed.
- [x] Counts built from name lists are marked as floors (the sabotage rows: 14 / 4 / 1).
- [x] Register rows were looked up with their WHERE re-verified. The note proposes rows but uses no IDs.
- [x] Rulings are quoted, not re-asked. Both owner questions are CONFIRMs.
- [x] No src/, tests, plan.md, decisions.md or guide edits. No PCRE2 source was opened.
- [x] The declared-table census is in the appendix.

## STATE AT HANDOFF

- T = bea851562; tip = the commit carrying this report on lane/spansarch.
- Note: docs/design/spans_arch.md (DRAFT), ready for critic round r238.
- Last rulings entry applied: R1 (manager, 2026-12-15, scope: cite flipcand for the consumer side; list the
  disagreements). I re-read the rulings file by name before each commit.
- Open owner questions: `exit-set-form`, `prime-span-in-unit`. For main: DIS-1..3.
OWED: none (the lane's deliverables are all committed). For the manager, outside this lane's write scope: the
  docs/design/CLAUDE.md line for spans_arch.md.
- No running processes. Scratch is under $PCREC_TMPDIR/scratch/spansarch/ and is not committed.
