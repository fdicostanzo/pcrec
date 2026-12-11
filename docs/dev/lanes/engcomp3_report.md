# Lane engcomp3: report

## Summary

Revision 2 of the [ENG-COMPOSE] architecture note (docs/design/eng_compose_arch.md), commit 48500771b on lane/engcomp, written against T = 537d1af22 with decisions and plan read at main. It follows the binding rulings in reviews r211 and r210. No code was written, no algorithm was designed and no schedule was proposed. Checks run: `make -s test-plan-lint` PASS. `make test-spec-history` PASS after one fix: the shorthand "(S27)" was being read as a citation of spec section 27, so it is now written "(site S27)". The staged commit hook passed 52 of 52.

## Census

Built first, before the general form was edited. The census is the note's appendix A, and its commands are C-50..C-56.
- Population: 517 declared items at T.
  - 461 arrays: 378 file-scope, 26 anonymous-struct, 18 inline-struct, 2 two-dimensional, 37 function-local static.
  - 13 `PcrecBuildSite` objects and 5 `DfaDir` objects.
  - 19 `.def` tables, 12 `DELEG_SITE` rows and 7 `MF_H_*` values.
- IN the form: 53 census rows covering 78 arrays (the 26 `PartRef` lists count as one row).
  - 4 of those rows are WITHIN: `dfa_views`, `dfa_seeds`, `dfa_accs` and `build_kinds`. They share the row prefix but choose a representation inside one machine, so they are not re-homed.
- Homes covered: 52 declared homes. These are the 49 IN array homes, plus `PcrecBuildSite`, axes.def and harness_levers.def. The 12 `DELEG_SITE` rows count as kit-site members and the 7 `MF_H_*` values as hand-off vocabulary.
- OUT: 383 arrays, grouped with a reason for each group (text, kit-internal, data, syntax, presentation, encoding, fact derivation, layout, other), plus the OUT `.def` tables.
- Main finding: ADMISSION, LEVER, OBSERVABLE and FALLBACK IN PLACE already share one row prefix, the `DfaCand` {name, deny, applies} plus a total last row. Nine `PCREC_FIRST_ROW` tables and six `DfaCand` lists use it. The form adds RESTRICTION, BUDGET (in checkers.md's own columns plus D158's run-time clause), HAND-OFF (a run-time hand plus a plan-time card), PRESENCE, and FALLBACK BY RETRY. Each of these names its homes or says that it has none.

## Fixes by finding

Every r211 item has a row in the note's by-finding table (41 items, 47 critic ids). A script confirmed that no finding id from the review is missing. The main ones:
- Group B (general form; census). Revision 2 starts from the census.
  - New site rows S30-S36: `PcrecEntryShape`/`entry_rows`, `callsite_rows`, the row prefix, `unwind_rows`, island emission, `acc_value_kinds`, `site_kinds`.
  - Widened site rows: S6 (`FitSets`, `SDR_*`), S12 (the counts of return statements are restated), S20 (three lever tables), S25 (four copies including `revend_forms`), S26 (`CompComb`/`comb_types`), S29 (the switch and the memo key).
- Group C (binders and unplanted sites). PR-C, PR-D, PR-G, PR-H, PR-I and row 19 now name their binders by anchor location and list their unplanted sites.
  - PR-D is now one policy row per count. A record-wide scope or replay is excluded because it would move answers.
  - PR-H's pre-pass-only form is a declared mover and is excluded.
- Group D (register events).
  - Row 1 rides tagged-dfa-registers' own landing.
  - PR-B now names real events. Revision 1's "HELD as revision 0" is corrected.
  - PR-F: [ROWCONJ]'s trigger fired at 6a86bb830, so the row is overdue; its next carriers are named.
  - PR-I's events are row 6a's event or [RUNG-HYB-GROW]. PR-J's is A-ENTRY's "further [COMPOUND] clients".
  - Row 12's areas each have a sub-table row with the trigger line quoted, including A-REV, H-ABI and H-HEADER.
  - Rows 6b, 7a, 9, 21, 22 and 47 are each disposed with their own event.
- Group E (owner questions, D185, seams).
  - optional-spend-cap now defines MOVE vs ATTEMPT. It says plainly that any binding cap meets R-3's second declined shape and amends D206 (1), and that it cannot avoid both.
  - vm-guest-under-restriction is restored to its unruled half only and hand-mapped to D208 and addendum 1.
  - There is a D185 differences table (whole-compile retry, ratchet, owner's go, HOLD).
  - Seams quotes principle 9 whole. The kit is split into its planner face (module) and emitting face (layer).
  - PR-D is removed from Seams because it is shared state, not a seam.
  - Each module seam names its API, contract document and binding test.
  - The building blocks are listed in phase order.
  - D158, D163 and D109 are disposed in the text where each applies.

## STATE AT HANDOFF

- Branch lane/engcomp at the report commit, on top of 48500771b (the note).
- Nothing was merged. Nothing was written outside the worktree or the temp root.
- Not settled:
  - The levers of the kit-site rows PRE, VMRUN, MLINE and N7 were not looked up. They are design question 9.
  - The census is a set of shape greps. A table declared in a form none of the regexes match (C-50..C-54) would be missed, so its count is a floor.
  - PR-F is overdue with no carrier in this note. That is the manager's call.
