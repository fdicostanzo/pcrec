# Lane engcomp report: the [ENG-COMPOSE] architecture note

Lane engcomp (opus), 2026-12-10, branch `lane/engcomp`, T = 537d1af225d0b47a469b893ac2d296ba5c020960 (U3 3d-B's tip).

## Summary

Wrote `docs/design/eng_compose_arch.md` (DRAFT, full form), the architecture note for engine composition (islands, hand-offs, fallbacks, one attempt budget), with the predicate building blocks as requirements. It designs no algorithm and proposes no schedule (pcrec-architect skill sections 3-6).

- GENERAL FORM: an artifact is a host machine with guest regions, each run by another engine or machine, entered and left through a typed hand-off. Each guest is an optional move. One row admits it, one budget at a declared grain charges it, and when it declines it falls back through one fit row, with one stamp value and one lever. A required guest is the same row with no fallback, so its decline is a refusal.
- MEMBERS at T, a floor of ten: the hybrid prefilter, the count-collapsed prefilter, the run hand-off, the scan edge, the alternation island, the char-step machine, the checker product, the compound, the optional machines, and K177's whole-DFA size decline. Planned: [SIZE-ISLANDS], [CLS-TREE] (ii-b) / [UCP] U4, [PRIME-SPAN] and vm-checker. Three columns already have declared homes: FALLBACK in `fit_rungs[]` (13 retrying rows), UNIT/THRESHOLD in `decline_kinds[]` + limits.def, and LEVER. Four columns have no shared home: ADMISSION (seven homes), PRESENCE (two of them emitter-written), BUDGET SCOPE (per attempt) and the HAND-OFF type.
- Site map: 21 sites, at least 18 not AS-IS. Sites that move with U3 step 4 are marked STEP-4 (S3, S5, S19).
- REMODELS FIRST, if the owner adopts the shape (4 units, each byte-identical and separable): RM-1 the decline-to-fit-row key (checkers.md u8) together with H-LADDER's owner step; RM-2 a home for the work budget (the N1 count out of the per-attempt `Ctx` into a driver-owned record, still reset per attempt); RM-3 member presence written by the planner (`vm_islands`, `req_handoff_vm`), which corrects register row 6c facts 1-2; RM-4 `fit_walk` moved onto the one first-row walker (register row 19).
- Proposed register rows: PR-A (the scan edge's region kinds as a table; trigger: the first design of [PRIME-SPAN] or the §3.4 island) and PR-B (a budget `grain` column).
- Owner questions: `adopt-shape` (CONFIRM), `one-attempt-budget`, `vm-guest-under-restriction` (CONFIRM).
- Register drift found: row 19 cites `pflw_walk` compile.c:1622 and row 3 cites `prefilter_decision` select_engine.c:940. Neither line holds at T. The manager should refresh them.

## Requirements read

All read at T. The commit given is each file's last commit at or before T.

- Plan rows (docs/dev/plan.md @19ec317d6): [ENG-COMPOSE], [ENG-ISL], [SIZE-ISLANDS], [ISL-PRICE], [PRIME-SPAN] (+ its body), [FIT-RUNG-ORDER], [ALT-ISL-HOPELESS], [UCP-LOOKBUDGET], [UCP] (+ UCP.md @8a95fc052).
- Main's update of the row's `next` line at cf8cf3980, read on main. That commit is not in T.
- docs/design/cls_tree_design.md §3.3-§3.4 and §9 (@089ab502a).
- docs/design/checkers.md (@492cb9b6e): Part 8, the units, and the U3 GENERAL FORM with u1-u9.
- docs/design/checkers_arch.md (@6d724190f).
- docs/dev/pred/building_blocks.md (@9e26d95dc): §3.1, §4, §5, §7, §8.
- docs/dev/pred/to_main.md (@c72babf5b): P-30, P-50, P-54, P-59, P-60, P-66, P-67, P-75, P-76, P-79.
- docs/dev/guide/architecture.md (@5ffdd98e5): tier 1, Judgement, the register.
- docs/design/stream/roadmap.md (@a65debe9d).
- APPROACH.md (@ee0dc8a89).
- docs/dev/decisions.md (@5eec0ed43): D50, D77, D130, D134, D135, D137, D146, D153, D156, D157, D186, D206.
- docs/dev/lanes/archbackflow_facts.md.
- The owner's 2026-12-10 words come only from the lane brief. No committed record of them exists at T, and the note says so.

## Note

- Path: `docs/design/eng_compose_arch.md`. `docs/design/CLAUDE.md` gained one line for it (12,280 bytes, under the 12,288 limit).
- Every site command is in the note's appendix (C-1..C-27). All 27 commands were re-run at T before commit, and their output matched the output the note was written from (diff empty).
- No `make` was run and no binary was built. Every "today" in the note is read from source.

## STATE AT HANDOFF

- STATE: done. The note and this report are committed on `lane/engcomp`.
- Validation: the doc checks only (the CLAUDE.md size check and the PL14 / spec-history greps for line cites: none found), plus the full command re-run. Nothing is owed. No jobs were queued.
- Next, the manager's: a `pcrec-critic` ARCHITECTURE round on the note. Then relay `adopt-shape`, `one-attempt-budget` and `vm-guest-under-restriction` to the owner. After that comes tagged-dfa-registers (compose-first (a)).
