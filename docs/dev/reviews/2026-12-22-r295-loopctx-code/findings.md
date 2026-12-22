# r295 loopctx

## Findings

### L1 - CONFIRMED (reading) - doc - lctx_top / clo_open comments, src/ir/dfa.c
The proof misses a second numbering: pcrec_nfa_mark_distances (src/ir/nfa.c) rebuilds the NFA as (state, distance) pairs numbered in worklist order from the start, so "its head is made after the enclosing head (frag_star)" is not why the index grows there. It still holds: a loop head dominates its body (found first by the worklist), and a tail byte, the only edge that changes the distance, is never inside a star (em_tails, src/facts/endwin.c, stops at a repeat with max != 1). A tail admitted inside a repeat would break it: (inner,1) could be numbered before (outer,1), and a good pattern would be refused.
Fix: add those two sentences to lctx_top's comment and one line at em_tails' A_REP arm.
### L2 - SUSPECTED - low - clo_walk, src/ir/dfa.c
Under a broken premise, BASE checked at the arrival; SUBJECT checks only at the open. A lazy loop opens when its deferred body resumes, so if the exit path reaches ACCEPT under prune first, the check never runs. Two plants over 250 patterns gave no silent wrong answer.
Fix: read the top once at the arrival; equal -> redirect, else assert top < s there, for greedy and lazy alike.
### L3 - CONFIRMED - speed (pre-existing, residue of K204) - clo_walk, src/ir/dfa.c
What is left is superlinear: D = K = 25/50/100/200 (301/601/1,201/2,401 chars) 0.088/0.438/3.93/43.7 G instructions (x5.0, x9.0, x11.1); 240/240 (2,881 chars) 84.2 G, 20.7 s CPU (BASE 223 G, 71.8 s). The walk is clo_walk's: walked (state, context) steps 0.18/1.94/23.7/323 M in the search machine (x10.8, x12.3, x13.6), while charged is only 675 to 40,400. memo_add and lctx_intern are per-step cost, not separate walks. Contexts are about D*D/2 because a thread can start at any depth.
Fix: do not close K204 as "slow compile fixed": keep the residue as a row (or K200's witness).
### L4 - CONFIRMED - speed (pre-existing, not in known_issues) - gk_link, src/opt/possessify.c
Another walk that grows with nesting depth, no limit sees it. '(z)' + '(?:a*'*n + 'b' + 'c?)*'*n + '\1', n = 60/120/240 (546/1,086/2,166 chars): 2.5/38.3/342 G instructions, 20.3 s CPU at n = 240, same on BASE. 99% in gk_link at n = 120. No DFA is built.
Fix: its own K row; not this lane.
### L5 - CONFIRMED - doc - docs/dev/known_issues.md K61 regression guard, src/ir/CLAUDE.md closure line
Both still describe lctx_find / "both DFA_INVARIANT checks"; the closure has one loop check now.

## PROBED-AND-HELD
- NState.loop is written only in frag_star; t1/t2 only by patch_to, frag_star, chain_alts, trie_build, nfa_rep, the wrap and mark_distances. Splices and counted copies recompile the body.
- 13,000 random patterns (8,000 of them with 70% end-anchored), 758 looped-group corpus patterns in two modes: no byte, status or message differs, no internal error. Loops were reached in search, reverse, retry, match-here, attempt, landmark and revend-* (the renumbered) builds.
- Termination no longer rests on the NFA's shape: the check forces strictly increasing stacks. Under plant S3815 BASE timed out (2 s) on 92 of 250 patterns; SUBJECT refused 91 and built the right bytes on 1.
- S262, S3815, S3826, S4931 refuse nested-loop patterns by hand; S4930 turns the nest count red (4,028,070 links against 519,301 walked); the old search put back verbatim, uncounted, is red too, by the 500,000 floor (305,821).

## End
CRITIC COMPLETE
Not reached: a checker-forward/-reverse/priming build that opens a loop, and I did not confirm that an island build was reached; for those the proof rests on reading (all use pcrec_build_nfa). No make or mech target was run: sabotages were planted by hand.
