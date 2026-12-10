# process.md, round u3bd (r207, design)
Freeze: subject 97c61a6ee (lane/u3bdplan, checkers.md rev 12.3); BUILD tree main 5c286f04c; client restart_theory rev 2 @48942e44c on main; rulings (decisions/plan) last commit 5eec0ed43 at freeze.
src/cli/lib/memfn/src identical 48a6e374d (evidence tree) vs 5c286f04c; tests differ only in product_check.c + 3 sabotage rows (S3904/S3909/S3911).
Setup 13:27-13:33: worktree crit-u3bd built (nice -j2, ~1 min, rc 0); plant rebuilt from mkplant.sh (5 edits applied, rc 0); oracle kit built (libpcre2 10.46 system).
Re-runs inline: summarize.py over lane raw copies == out/summary.txt (byte-identical); rssites.py at build tree == sites_today.md (byte-identical, GREEN); kit check: gW f6 and gD row 1 reproduce lane lines exactly.
Queued (box HELD by 200-main-mechrot-test since 13:01): 200-critu3bd-census, -drillB, -drillD (lane's own runs took 24s/10s/5s wall).
Observation at setup (coordinator, not briefed): cells.tsv shows grow-nlb-x300 and grow-lb-a300 plain also move to handoff under the plant (not among the subject's "six cells").
13:33 launched 4 critics in one message (census sonnet, soundness opus, evidence opus, cost sonnet), synchronous tool here; all files complete by 13:43 (cost ~3 min, census ~8, evidence ~10, soundness ~11). All four final replies lost (expected); files + lanecheck .done were the delivery. No nudges, no resends.
13:44 verify inline (verify.md): CENSUS-1, CENSUS-2, CENSUS-3, SOUNDNESS-1 mechanism, EVIDENCE-1, EVIDENCE-2, SOUNDNESS-3(b), EVIDENCE-4 all HOLD; no REFUTED.
13:50 queue jobs ran after the mech test (green); 13:51 summarize over rerun/ == committed summary.txt, byte-identical.
Per lens: census 5 findings (1 design-scope top finding), soundness 3, evidence 6, cost 8 (1 held). Overlaps: COST-1/EVIDENCE-1(b); SOUNDNESS-3/EVIDENCE (drill reach); CENSUS-1/EVIDENCE-3.
Blinding: no leaks noticed.
Process observations: the round's top finding (U3BD-1) came from the census lens's sub-part (b), a code-level scope question; the evidence lens's control-reach findings were all of one shape (subject == control text on a loop shape). The lane's queue jobs ran 5-24 s; queuing them behind a 50-min make test delayed confirmation only.
Proposed changes: the three lessons in review.md; plus COMMON text: "jobs under about a minute of wall may run inline niced when the box is held by a long job" (saves the wait; the skill's boxqueue rule targets heavy runs).
Framework notes: coordinator pattern worked at small size: 4 critics, 25 min setup-to-draft; inline verification sufficed (all claims one-call or quote).
Hand-back 13:52.
