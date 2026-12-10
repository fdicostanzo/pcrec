# r202 rstheory process
- coordinator start 2026-12-09 16:31:12
- SUBJECT lane/rstheory = 3cbda3daf9c3a94cd8b90d8ba9d36be7e4d8ad96; note record commit 20096a634d6e83701f93fe764385c77b2548d3d
- BUILD tree main HEAD at freeze = 34c5a3f20950a33e92602edfb7aad5b077f9af5d (K182 merge b6f5bf43c already in)
- merge-base main/lane = 83a7ffa70
- rulings commit (decisions/plan) at freeze = 4c73a3dca
- critics briefed 16:35:34: soundness(opus) fidelity(opus) modes(opus) check(sonnet) coverage(sonnet)
- sweep job 250-crit-rstheory-sweep queued 16:37, ran behind u3ba test; done (2190 s); verdict: 0 admit-UNSOUND, theorem 10,312,764,439/same, composed identical; admit-sound/reject-sound split differs by 2,576,604 from committed rev-1 summary (entry-skipacc rows) -> COORD-1
- control slice (first 120) at main HEAD: runs green but does NOT reproduce committed ctl_par.sum population -> COORD-1
- critics launched ~16:45 in one message, all opus/sonnet as briefed; durations: coverage 9 min, fidelity 10 min, soundness 16 min, modes 20 min, check 116 min (mutation harness, 40+ mutants over a 330-pattern cache). All five final replies undeliverable (expected); all five files complete, lanewatch DONE rc=0.
- verification inline (all CONFIRMED items are quote claims or re-runnable scripts): F1 order (k182 emit lines 458/471), C1 memchr-bounded no state write (memchr.c 552-559), S1 landing recover (land.c 321/402/420), MODES-1 enwit/reach re-run HOLDS, CHECK-1/2 mutant sums 0-diff HOLDS, CHECK-2 grep no exit/assert HOLDS.
- freeze drift at hand-back: src/ unchanged since 34c5a3f20; decisions.md +1 line (D203 addendum 1, bug-rows), hand-mapped in the draft.
- blinding: no leaks noticed; critics stayed in their dirs (modes and check wrote large caches in their own dirs).

## Process observations
- All five critics delivered complete files; zero nudges. Narrow one-question briefs held (9-20 min for four lenses).
- The check lens (sonnet) ran 116 min: a per-clause mutation harness over a counting instrument is large work; it found RS-12/RS-13 that no other lens could.
- Two pairs of lenses converged on the same root from different sides (RS-1, RS-3, RS-4, RS-7, RS-13): useful corroboration, modest duplicated effort.
- The coordinator's full re-run caught RS-11, which no critic could (critics finished before the job ended); queueing it at setup was right.
- The committed control's slice was not reproducible from the text: a control needs its exact command recorded.
## Proposed changes
- skill §3 design-mode evidence: full re-run when a revision's evidence was a partial re-run (RS-11).
- lens table: a site-census sub-question for THEORY subjects over emitted-site families (RS-1).
- check-adequacy lens: "does the evidence driver turn counts into a verdict" (RS-12); plant same-token/other-order forms for form classifiers (RS-7).
- kit: prebuild a mutation runner when the subject ships a counting instrument (check lens time).
## Framework notes
- The coordinator pattern fits a PROOF subject well when lenses split by object: the text (soundness), the instrument vs the code (fidelity), the modes (modes), the instrument's ability to fail (check), the site family (coverage). Each produced findings the others could not.
- draft written 18:35:45
