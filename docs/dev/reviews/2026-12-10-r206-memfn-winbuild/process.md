# process — r206 memfn-winbuild (code, LIGHT)

## Freeze
- SUBJECT c77bb7fd6 (lane/memfn-winsplit; = launcher's expectation). BASE edac5b629 (merge-base with origin/main; the merge's main parent).
- origin/main at freeze 3b92ba14d (local main stale, per launcher). Commits on main since BASE: 9 (unreachtri, ledger, r208, utf8btri); none touch memfn/, tests/memfn/ or any of the 58 moved mech rows (checked: `git diff --name-only edac5b629 origin/main | grep -F -f moved_rows.txt` empty).
- Rulings: decisions.md/plan.md last touched on origin/main at 19ec317d6, unchanged at hand-back (fetched again). D204 at c77bb7fd6:docs/dev/decisions.md `## D204`; R-50 at c77bb7fd6:memfn/docs/requests.md `## R-50`; [KIT-WINSPLIT] plan row STATE:started. No FREEZE DRIFT. No ruling relied on without a record.
- Subject branch unmoved at hand-back (c77bb7fd6).

## Setup (~15:55-16:01)
- Review tree worktrees/crit-memfn-winbuild built with gcc-16 -j2 (~1 min); BASE git archive built clean (~1 min).
- Plants: all 58 moved mech rows, BASE side (row at BASE on BASE) and SUBJECT side, via the tree's replace.py with SAB_COUNT, each side in its own workspace (serial per side, incremental). 116/116 BUILT in ~10 min. Workspace approach (one tree per side, restore + touch after each row) instead of one tree per plant: 342 MB x 116 would have been 40 GB.
- Kit: run.sh (tree selector base|subject|plant:ROW:side) and plant_compare.sh (4-binary compare: base plant vs subject plant, each vs unplanted). No libpcre2 oracle in the kit: a zero-mover subject's answer question is byte identity BASE vs SUBJECT, not semantics.
- Independent identity sweep run by the coordinator (not a critic): scripts/emit_sweep.py BASE bin vs SUBJECT bin over the subject tree, arm 1 (default) and arm 3 (`--extra=-fmemfn-simd=x86-64-v3 --no-differ-floor`), in parallel after the critics returned.

## Agents
| agent | model | launch | end | state |
|---|---|---|---|---|
| checks (check adequacy) | opus | 16:01 | 16:09 (544 s) | file complete, lanecheck DONE rc=0 |
| iface (D204 interface + house rules + standing questions + quote check) | opus | 16:01 | 16:08 (467 s) | file complete, lanecheck DONE rc=0 |
| verifier | sonnet | 16:12 | 16:16 (223 s) | verify.md complete (VERIFY COMPLETE) |
- Both critics and the verifier returned in the launch turn (final replies undeliverable, as expected); files were the delivery.
- No resends, nudges or stalls. No blinding leaks noticed (critics cite only design text; neither opened a lane report or review).

## Per lens
- checks: 1 finding (CHECK-1, maintenance), verified PARTLY (mechanism holds; sibling count 8 not 7). 1,554 compiles of 1,600: 715 row x pattern x regime cells, PB_vs_PS SAME 715/715, 21 rows reached, 0 SILENT-MOVE, 0 lost reach; 37 rows unreached by CLI probes (API/G2-driven) covered by a static equivalence read.
- iface: 7 findings (IFACE-1 design/doc, IFACE-2 doc, IFACE-3 design, IFACE-4 design SUSPECTED, IFACE-5 doc, IFACE-6 design, IFACE-7 doc); all HOLD or PARTLY on minor wording/counts. 0 compiles used.
- Overlaps: IFACE-3 and IFACE-7 share a root (row-payload objects crossing files); IFACE-1 and IFACE-6 share the "D204 has no standing census" general form. No cross-lens overlap.

## Process observations
- Building per-row BASE AND SUBJECT plants (not SUBJECT only) turned a move's check-adequacy question into a mechanical equality (PB_vs_PS), and it cost ~10 min wall on this 10-core Mac. For a pure-move subject this is the right plant shape; the skill only describes SUBJECT-derived plants.
- 37 of 58 plants were unreachable from the CLI on any probe the critic found: their suites drive the kit API (G2 generators). The CLI-only plant compare cannot see them; the critic fell back on a static BEFORE/AFTER/definition equivalence read. A harness-level plant compare (running each row's SAB_REACH on both plants) would close this, at the cost of running runner scripts critics are forbidden to run.
- LIGHT staffing fit: two opus critics finished in under 10 minutes each with crisp output.

## Proposed changes
1. Skill §3.2 (plants), add: "For a PURE-MOVE subject (a claimed zero-mover that re-keys sabotage rows), build each moved row's plant on BOTH sides (the row as it reads at BASE applied to BASE, and at SUBJECT to SUBJECT) and give check-adequacy a 4-binary compare (base plant vs subject plant, each vs unplanted): the move's plant question becomes equality (r206 memfn-winbuild: 116 plants, ~10 min, 715/715 SAME). Build per side in ONE workspace, restoring and touching the planted file after each row, not one tree per plant (342 MB x 116)."
2. Lens table, house rules row (or a D204 note in the guide): "For a split under D204, count the NAMES a file exports into any shared header (not only the public API header) and classify each as searcher / table payload / helper; a reading that exempts a private family header from 'the public names are just those functions' is stated in words (r206 IFACE-1: 61 of 76 window.h names were non-searchers, 64 of the 76 were static before)."
3. Check-adequacy brief template: "When a subject replaces a table read with an ACCESSOR CALL, ask whether every census/backstop keyed on the read's text shape still sees new callers (r206 CHECK-1: six reads left the decider census's backstop population)."

## Framework notes
- The coordinator pattern fit a LIGHT round cleanly: total wall from freeze to draft about 40 minutes, most of it the coordinator's own setup (plants) and the identity sweep; the manager saw no traffic.
- Coordinator-run evidence (the identity sweep) beside critic findings worked as an independent control of the subject's headline claim without spending a critic on it.
