# process — round u2dcode (r162), coordinator
- freeze: SUBJECT lane/u2d 70f3908fe; BASE lane/u2c3 ba41cd4b9 (lane parent); main a82269ef7; rulings decisions.md/plan.md last commit db7610d54 on main (no U2d entry).
- setup 23:10-23:35: review worktree built; BASE clean archive build; main tree copied (clean build of a82269ef7) from r161's round dir; kit adapted from r161.
- plants S3864-S3873 built (each edit applied exact count); all ten RED on the whole list (see plants_verdicts.txt). S3864/S3865 1 FAIL each (their named witness). S3866/S3871 count rows only.
- SAB_REACH_POP greps product_check.c source: prints on plant and unplanted alike (GATE-1 shape) for all ten rows.
- sweeps launched in setup_chain.sh after plants.
- 23:20 first launch of 4 opus critics: all hit the weekly API limit; complexity completed anyway (lanecheck done), checks wrote CHECKS-1..3 (below ## End), simulate wrote only a held-pool note, soundness a started line.
- 2026-12-04 resume (launcher): soundness relaunched fresh; simulate and checks relaunched as CONTINUATIONS (brief2.md: do not redo the pool). All three delivered files + lanecheck .done; final replies undeliverable (expected).
- sweeps: 0 DIFFER over 8,204 rows (base/subject) + 1,650 (main/subject).
- verify: inline (verify/verify.md): COMPLEXITY-1, CHECKS-2, SIMULATE-2 re-run, HOLD; SOUNDNESS-1 quote.
- findings: 10 raised (CHECKS-5 = SIMULATE-1, two lenses), 0 refuted; answer-level 0; speed 1 (COMPLEXITY-1, dark).
## Process observations
- An API-limit death mid-launch left partial files; continuation briefs that name the done pool worked (no redo).
- A cut-off critic appended findings BELOW `## End`; lanecheck's nonempty check did not catch the placement.
- The two-edit sabotage row (S3870) hid a no-net edit; the lens table's check row could say "plant each edit alone".
## Proposed changes
- SKILL §4 check adequacy: "for a multi-edit sabotage row, also plant each edit ALONE; an edit with no net alone is a finding (r162 CHECKS-2)".
- SKILL §4 complexity: "vary the multiplicity of the new structure (k checkers) and the class count, not only the reach (r162 COMPLEXITY-1)".
- SKILL §6: "after an API-limit or crash stop, relaunch partial critics as continuations naming their done pool and findings ids".
## Framework notes
- The coordinator pattern survived a session-wide stop: the round dir's files were the state; a resumed coordinator needed ~5 min to re-plan.
