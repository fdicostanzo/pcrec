# r129 graphform2 coordinator process log
- 11:10 setup start. Freeze: subject docs/design/graph_form.md at e846ed6ae (merged 29ea9b08a); build commit main HEAD dca7fb066 (plan.md only since 29ea9b08a). Rulings freeze dca7fb066 (decisions.md unchanged since B' c6b5f7a1b; plan.md + min_fast.md changed since B': min_fast rev 0 PROPOSED merged 98710d1f0 during the subject lane — client doc of U2/U3's minimizer).
- src/cli/lib/memfn/src/tests/scripts: no diff d56d3b9aa..dca7fb066 (and c6b5f7a1b..HEAD) -> every code cite should hold at T.
- Evidence re-run (watchdog -m 6g, parallel): all1/wide/all2/rand1/unb rev1 0 wrong each (154708/90739/226405/120300/19138 = 611,290); all1 literal 1590 wrong; all2 accfirst plant 101 wrong; M-3/M-4 one.py rows all as tabled (.coord/evidence/). Last lines read, not rc.
- Kit reused from r126 (tri.sh repointed), anchor map regenerated at T (437 rows, 0 count=0).
- Denied lane reports git rm'd from review tree T.
- 11:16 launched 7 opus critics (fixind, revsim, seedsim, readyu1, readyu2, readyu3, complexity) in one message; 7 > the 2-5 guideline because readiness is staffed one per unit (U1-U3) and the manager asked for reverse-pass AND seed-site simulation plus complexity.
- ~11:28-11:30 all 7 returned (final replies undeliverable as expected; every file complete with CRITIC COMPLETE, .done records present). Durations 8.5-13.8 min. Counts: fixind 13, revsim 3, seedsim 8, readyu1 8, readyu2 5, readyu3 7, complexity 6 = 50.
- Overlaps seen at read: REVSIM-2 = COMPLEXITY-1 (twin "at most twice" false; complexity measured quadratic); FIXIND-13 = COMPLEXITY-3 (2) (priming table not closed under projection); REVSIM-1 ~ READYU3-4 (2) (twin not a minimization input); REVSIM-3 sibling to SEEDSIM's reach>1 for ctx-node under utf8.
- 11:31 verifier (sonnet) launched over 36 structural/text claims; returned ~11:38, VERIFY COMPLETE 36: all HOLDS except PARTLY FIXIND-6, FIXIND-9, READYU3-2, READYU3-6; none REFUTED.
- Coordinator inline re-runs (.coord/v): REVSIM-1 minim.py (228 wrong / TWINKEY 0; oracle 2 3 on both witnesses); COMPLEXITY-1 cx.py rev n=8/16/32 (RESOLVE 45/153/561); SEEDSIM-1/2/3 three compiles (attempt / anchored / retry seeds as cited); SEEDSIM-5 line 15031 + --list-axes; COMPLEXITY-3 k=3 family 96/622/4506; COMPLEXITY-6 pl.py 210/1122/7106; FIXIND-13/COMPLEXITY-3(2) kk.py dist 2/4/8 (5/8/12 priming vs 3 interned); COMPLEXITY-5 RSS 231/860 MB at K=500/1000 HOLDS but the compile is REFUSED by the emit-size limit, not routed to vm (PARTLY).
- FREEZE DRIFT at hand-back: min_fast rev 1 merged (5c9038e9e) — hand-mapped onto READYU3-4/-5 in the draft; r130 filed (not read); no src/tests/decisions/subject/ARCH change.
- 11:45 draft written. Time from launch to draft ~30 min.

## Process observations
- All 7 critics delivered complete files in 8.5-14 min; every final reply undeliverable (expected). Pre-created files + appends: no write refusals.
- Seven critics was not over-staffed: overlap was low (3 pairs) and each lens produced distinct answer-level or design findings. The three-lens overlap on the twin (REVSIM-1/-2, COMPLEXITY-1, READYU3-4) came from three roots (minimization, state set, bound), each needed.
- The subject's "Not modelled" list predicted where the answer-level findings were; the committed evidence was green and could not see them.
- The verifier missed nothing structurally but cannot re-run models; coordinator inline re-runs of the critics' own scripts took ~6 min total and caught one PARTLY (COMPLEXITY-5's engine claim).

## Proposed changes
- critic SKILL §4 simulate row: "When the design's evidence declares what it does NOT model, assign each declared gap to one lens as its drill; a 0-wrong run says nothing about a declared gap." (r129: A1, A2, D1 all in §3.9's list.)
- simulate/complexity rows: "pair an exhaustive short pool with a growth sweep (reach 2..64) of the same rules before a size sentence is accepted" (r129 D1: pools reach <= 3 hid C(n+2,2)).
- design-mode "declared list" sections (seed sites, reader lists) get the arch-mode blind re-derivation rule: commit your own list first, then diff (r129 SEEDSIM: 3 missing sites in 12 min).

## Framework notes
- The coordinator pattern scaled to 7 opus critics + 1 sonnet verifier with ~30 min wall time and no stalls; reusing the previous round's kit (tri.sh, anchor_map) saved setup. A re-check round benefits from the PREVIOUS round's model being re-run first: it fixed what is known-green and pointed every lens at the gaps.
