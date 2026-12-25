# Lane joinplan: the join on data, in phases (2026-12-25, opus)

## Summary

Plan: `docs/design/choice_join_plan.md`. Owner's page: `joinplan_owner.md`. Nothing under `src/` changed; no build go.

- Six phases, each lands alone. First: what does the scan prove, after K262 is merged. Second: who fills the groups.
- Whole paths per pattern: median 6, 95 % 18, worst 34 (6,232 patterns).
- Slot by slot loses over 10 % to the best whole path on 2 of 489 patterns; today's fixed order on 33.
- No order of the slots reproduces today's choice: at best 203 patterns differ, because 18 rows say yes only when another row is struck.
- The retry list fired on 51 patterns. It is already "a late no strikes one option"; about 60 lines of its tests could go.
- Bugs K164 to K262: 34 judged, 3 prevented, 6 shown, 25 neither; the other 65 are not about a search, a choice or a refusal.

## Decisions

- **Against main's leaning on one point:** the compiler does not compare whole paths. The note says when to reopen that. Prices between engines were not taken.
- Nine data (1 to 7, 11, 12) are not worth a phase; 10 waits for a second engine that gives up. Phases 3 and 4 come from the measurements, not from the list of 15.
- Leads for main, not filed: (a) `((?<=(?2)))(a(?=(?1)))` gives up without the VM's start table, and no condition says the table is needed. (b) The 33 cheaper paths (`steps.out`), instructions on generated texts only.

## Checks run

- Path census, whole population; each path's row set and text hash. The probe with nothing struck equals main: 1,690 of 1,690.
- 3,634 paths built and run: answers equal between paths, except the give-up in (a). Not compared with libpcre2.
- Wrong questions planted on lane/k262 (47f5f30aa): K262's bug put back moves 0 artifacts; the two swaps move 42 and 508.
- Empty cell: three plants, none compiles.
- Clashes of phase 4 through pairs of 14 public flags, 60 patterns, 6,300 compiles: none reached.
- NOT run: any `make test-*` section (forbidden by the brief), timing, realistic texts.

## State at handoff

- Last ruling applied: none; the rulings file is empty.
- By reading only: line counts of the phases, bug verdicts, which retry tests can go.
- Outside the allowed area: the first probe aborted, and the system's crash handler wrote two files, `/var/crash/_var_tmp_pcrec-pcrec_scratch_joinplan_borrow.*_build_pcrec.1001.crash`. Not removed. The probe then exits without aborting.
- Both borrowed copies are returned. Next: the critic round, then the owner.
