# predfix118 report: review r118 applied to the graph-form findings document, and the review filed

Lane predfix118 (opus), 2026-11-30, branch `lane/predfix118` cut from `lane/pred-rev28` at 761e09626. Docs only:
nothing under `docs/design/`, `src/`, `cli/`, `lib/`, `tests/` or `scripts/` was edited. No build go; none needed.

## STATE AT HANDOFF

OWED: none

- DONE. Every r118 disposition ruled in the record ("2026-11-30 MANAGER — review r118 (predfind1, the graph-form
  findings document): the dispositions, ruled; no owner words") is applied to
  `docs/dev/pred/graph_form_findings.md` (737 -> 964 lines), and the review is filed as
  `docs/dev/reviews/2026-11-30-r118-predfind1.md` with the critic texts in `docs/dev/reviews/2026-11-30-r118-predfind1/`
  and one line in `docs/dev/reviews/INDEX.md`.
- Rulings file `docs/dev/lanes/predfix118_rulings.md`: EMPTY at every read (launch, each commit, this report). Last
  R-n applied: none (no R-n was issued).
- The document stays a FINDINGS document: section 4.5 is a mapping with commands, every new question is posed to
  MAIN or the OWNER, the three placement shapes of section 8.2 are unranked, and section 8.3 schedules nothing.
- Premise test: `git diff --stat 4b9a3cfc686ae1afbcf2585a5e3a892c9df00627 -- docs/dev/pred/graph_form_findings.md`
  was empty before the first edit (byte-identical). The four evidence scripts were not re-run (as briefed).
- STOP RULE: no disposition contradicted its source. Two places where the source supports a narrower or different
  statement than the draft's wording, applied as the source supports:
  - CLAIMSNUM-4: the critic's "47-65 %" built share does not match the committed counts; the document gives the
    exact shares (predgraph1 53 %, 56 %, 59 %; predgraph2 73 %) and notes predgraph2's AND refusals are 8 TooBig,
    not operand-context.
  - READER-5's manifesto F2 row: no roadmap trigger for the per-part oracles was found by grep; the row quotes the
    manifesto's HELD line and says so.
- One addition beyond the review's list, marked as such in section 8.3: [AUTOMATON-KIT] (plan row, "PREREQUISITE of
  the [COND-FAMILY] predicate base"), found while checking the `--compare` trigger.

## DISPOSITIONS APPLIED

Full per-finding lines (RULED, and the section applied) are in the filed review, section "Dispositions as ruled,
and where applied". In short:

| finding | ruled | where in the findings document |
|---|---|---|
| READER-1 D196 + add. 2 | FIX-NOW | section 3 (quoted, two first clients); section 8.2 (clients named); section 8.3 (XOR row) |
| READER-2 today's code | FIX-NOW (mapping) | new section 4.5 (15 rows, each with a command); section 8.2 placement restated against AST + composer |
| READER-3 D23 | FIX-NOW | section 3; section 8.2 MAIN question on the mark vs D23's fold |
| READER-4 reverse direction | FIX-NOW | sections 4.2, 4.3 ("the spike's mechanism"); section 8.2 "Which direction" ([ENG-LOOK] MECHANISM, C3/C4, D196 add. 2, [VLOOKBEHIND], D153/A-REV overlap); "Tags as a seam" reworded; section 9.3 item 7 |
| READER-5 siblings + unlocks | FIX-NOW | new section 8.3 (9 rows, each with its own row's trigger or next step, unranked) |
| READER-6 owner cells | FIX-NOW / OWNER-QUESTION | section 8.1: flag-over-text-and, flag-over-not-ahead (moved from 9.2), case-flag-mixed, ahead-placement; "what level" recorded as main's |
| CLAIMSNUM-2 + READER-8 part | FIX-NOW | section 6.3 "no smaller SINGLE DFA" |
| READER-8 rest | FIX-NOW | section 8.2 (planner lean labelled; byte-class/UTF-8/island route beside minterms) |
| CLAIMSNUM-4 | FIX-NOW | section 5.1 built-of-generated + refusals per row |
| CLAIMSNUM-3 | FIX-NOW | section 6.1 header, rows 1, 7, 8 |
| CLAIMSNUM-1 | FIX-NOW | section 6.4 table ratio |
| CLAIMSNUM-6 | FIX-NOW | section 6.4 "on these seeded lines" |
| CLAIMSREC-1 + READER-9 | FIX-NOW | section 8.1 back-to-text as a CONFIRM candidate |
| CLAIMSREC-4 + CLAIMSNUM-8 | DOC | section 9.1; section 6.3 Myhill-Nerode marked not measured |
| CLAIMSREC-2 | DOC | section 3 one-scope-rule row |
| CLAIMSREC-3 | DOC | section 7 .NET claim INFERRED |
| READER-7 | DOC | section 3 principles table + D77; section 8.1 two CONFIRM marks |
| CLAIMSNUM-5 | DOC | section 5.1 two no-plant exceptions |
| CLAIMSNUM-7 | DOC | sections 6.1 row 1, 6.5 (k = 8 only; `PCREC_MAX_TABLE_ENTRIES`) |
| CLAIMSNUM-10 | DOC | sections 5.1, 6.2 |
| CLAIMSNUM-9 | REJECTED | not applied |

Header and section 1 name the revision and add the reading labels "predfix118's reading" and "the critic's reading".

## CODE SITES READ

All at main 85610ad5d (`git diff HEAD lane/predfix118 -- src` empty), read-only:

- `src/core/internal.h`: the `AKind` enum (`A_CLASS` ... `A_WCLASS`), the `A_CTX`, `A_LOOK`, `A_BREF`, `A_VAR`
  comments.
- `src/ir/CLAUDE.md`: line 3 (the pipeline), the byte-class, ISLAND (`N_WCHAR`), `A_CAP`-invisible and closure-walk
  rules.
- `src/ir/nfa.c` (`pcrec_build_nfa`), `src/ir/dfa.c` (`pcrec_build_dfa`, `pcrec_dfa_pair_matches_nothing`).
- `src/parse/parse.c` (`cls_casefold`), `src/core/fold.c` header.
- `src/parse/rxt_compose.c` header (sub-parse, DELIVERED/HIDDEN/ERASED, `--emit-composed` as W1.4).
- `src/core/limits.def` (`PCREC_MAX_TABLE_ENTRIES` 2,000,000; table and goto state caps).
- APPROACH.md section 1 diagram.

## OPEN

- Owner cells added to section 8.1, NOT RULED: flag-over-text-and, flag-over-not-ahead, case-flag-mixed (witnesses
  are r117's, quoted from its scratch draft, which is filed with the next fold lane), ahead-placement (no witness
  run: if the manager wants one for the owner, it needs a run).
- Section 6.1 row 1: why pcrec stays DFA for `a.{14}` while the prototype's minimal search DFA has 32,768 states is
  not read in code (same open question as section 6.5's `a.{n,}`). A MAIN item.
- No re-check critic was run (the review sizes a re-check at one reader critic plus a claims spot-check on changed
  sentences; that is the manager's to launch).

## EVIDENCE AND COMMANDS

- Premise: `git -C worktrees/predfix118 diff --stat 4b9a3cfc686ae1afbcf2585a5e3a892c9df00627 --
  docs/dev/pred/graph_form_findings.md` printed nothing.
- New numbers, each from a committed output:
  - built/refused: `pgraph_tests.out` lines DIFF2 (`progs=83 refused=74`), DIFF3 (`progs=87 refused=67`),
    ROUNDTRIP2 (`progs=91 refused=64`); `ptags_tests.out` RX (`patterns=103 refused=47`), AND (`programs=172
    refused=8 (TooBig 8)`), AND-LOOK (`programs=106 refused=74`), AND-ANCH (`programs=123 refused=57`); `ptags.py`
    counts `progs`/`pats` only after a successful compile (read in its DIFF loops), so built and refused are disjoint.
  - ratios: python over section 6.4's columns: table 2.56, 2.58, 2.46, 2.37, 2.11, 2.28, 2.12; states 2.38, 2.33,
    2.25, 2.18, 2.11, 2.28, 2.12.
  - `growth.out`: FAMILY `a{n}`, `a{n,}`, `a{0,n}`, `a{1,n}` s-min columns; OVERLAP `a.{n}` (32,768 at n = 14);
    PCREC `a.{n} n=14 engine=dfa`, `a{n} (pcrec) n=5000 forward=2`; PREMISE `a+` and `.*a.{12}` rows.
  - `studies/dfacap_spike/results/population_summary.txt`: "registers after fixed" max 6 (ANCHORED), max 19
    (UNANCHORED).
  - `ptags_tests.out` GROWTH F4: 7/5, 11/7, 15/9, 19/11, 23/13.
- Lints, run in the worktree before delivery: `make -s test-plan-lint` (PASS, 2 checks, 0 failed);
  `make -s test-doc-lint` (pred_doc_lint checks passed 11506, failed 0; one pre-existing WARN L7 on parked.md).
- Line-cite guard: `grep -rnE 'plan\.md:[0-9]'` over the findings document, the review file and its directory:
  no hits.
- Commits: 6d561faa4, 35d20da63 (findings document), c7a85a7ac (review filed), then this report.
