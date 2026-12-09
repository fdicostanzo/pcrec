# Lane rstheory report (2026-12-09): when a DFA scan restart is sound

Branch lane/rstheory off main 83a7ffa70. Deliverable: `docs/design/checkers_model/restart_theory.md` (the note; it
carries every proof) and its instruments `docs/design/checkers_model/restart/`. Design and proof only; nothing under
src/, cli/, lib/, memfn/src/ touched.

## Summary

For the owner, in plain words.

What a DFA state means. After minimization a state is "everything that can still happen from here", not "where we
are inside a match". So when the scan is in its start state `s0` with nothing found, a real match that started earlier
can still be alive inside it: `s0` there means "from now on I will answer what a fresh search of the REST of the
subject would answer if the rest had NO past" (Lemma S0). That is the whole K182 mechanism.

The exact condition. A restart throws that state away and writes a fresh start at the landing, which reads the TRUE
past. It keeps the answer if and only if **the true search from the restart point and the no-past search from the
restart point end their first match at the same place** (Theorem 1). Where it lands does not matter. Everything else
is bookkeeping, and each piece is a clause: a restart that did not move must keep the state; a moved one must write
the fresh state (never leave `s0`); the accept at the landing must be read with the table the loop itself reads there
(at a handoff entry too).

When the two searches can differ. Only through a match starting within W bytes of the restart point, W being how far
back the machine's start reads (0 plain, 1 for `\b` and one-byte look-behinds, the window for a primed look-behind
machine) (Theorem 3). Every row pcrec emits lands no later than the first start of either kind of match (Lemma D). So
**a move of at least W bytes is always safe** (Theorem 4). With W = 1 every move qualifies: K182's "reseed only where
the skip moved" is exactly right for seeded machines, and it is exactly not enough for primed ones (F-4: a 1-byte move
under a 2-byte window). For those short moves the machine needs a fact; the exact one, EN ("from every start-state
configuration the true and the no-past searches end alike"), is decidable at compile time; the designed `s0-fresh` is a
stronger sufficient fact. A short move can also be WALKED instead of reseeded, which is always exact.

Which fixes it admits: K182's rule (equal to the theory on seeded machines); 3d-B where `s0-fresh` holds (s0-fresh
implies EN), including K < 0; REVISION 12.2's replayed top accept (it is the observation clause); the four reseed
readers (the "moved landing writes the fresh state" clause); 3d-D REVISION 12.2 (eliding a block is a keep; the accept
stays read). It also admits more than 3d-B: moves of at least W on fact-FAILS primed machines, any K, with no fact.
What it rejects and why: a no-move reseed (K182), a short primed move without EN (F-4), an unread accept where a
fresh state can accept (B-1), a second accept read with the end-of-subject table (B-7), a moved landing left in `s0`
(B-8), a skipped entry accept where an entry state can accept (D-2). Every one of the six known defects is one of these
clauses.

The bounded check: OWED at this handoff (queued behind the box queue; see Bounded check). An early slice (RUN, 12 artifacts, subjects to length 5-7): theorem predictions agreed with the measured outcome on every one of 3.3M restart instances; the predicate admitted 0 unsound restarts; K182's, F-4's and B-1's shapes reproduced as rejected clauses.

## Model

The note's section 1 (cites at main 83a7ffa70 / lane/k182fix 987aaf1b2): the forward machine is the priority subset
construction with pruning (src/ir/dfa.c:1-9), minimized to the coarsest stable partition with equal accept views
(src/opt/minimize.c:1-35); the forward loop (src/gen/emit_dfa.c `emit_scan_loop`, :14552) reads only the state, the
bytes ahead and n (Lemma R: a state is its residual); the initializer (`seed_init_line` :6818, `seed_emit_primed`
:7030, the start-index column src/ir/dfa.c:3863-3890) reads W bytes back; the block fires at state `s0` with nothing
recorded; landings are KEEP / FRESH (`pf_emit_ofs_reseed` :8450) / STALE / WALK; K182's `pf_emit_ofs_land` (:8487)
is KEEP-on-no-move; axis E (`dfa_accs[]` :7288) decides whether the landing's accept is read (`emit_top` before the
block, :14626/:14633). Premise P0 (the machine answers right from every start) is not proved; the bounded check checks
it on every subject and start before judging any restart.

## Theorem

Theorem 1 (PROVED, note section 2): at a block point q (state `s0`, nothing recorded), a landing L under the row's
true-start guarantee G: KEEP is sound; FRESH with the landing's accept read is sound iff e(q) = q + e_eps(s[q..n)) (the
true first match from q and the empty-past first match of the rest end alike), independent of L; STALE iff
L + e_eps(s[L..)) = q + e_eps(s[q..)); an unread accept changes the verdict only where the outcome is L itself
(Lemma O1), an extra end-table read only where the outcome is none and that bit is set (Lemma O2). Theorem 2: any
number of restarts compose (PROVED). Theorem 3: the two searches agree on starts at q + W and later (PROVED from the
window premise (i)). Theorem 4: every emitted row (Lemma D: G and the empty-past domination Dom, PROVED for the
candidate rows, the handoff at K >= 0 AND at K < 0, the NOMATCH landing) is sound on every move of at least W bytes.

The brief's candidate statement ("sound iff R's residual equals the unskipped scan's state at q'"): residual equality
is SUFFICIENT (it is KEEP/WALK, Lemma R) but not the exact condition: the exact one is the end equality of two searches
from q, which reads one subject, not every continuation, and does not depend on L.

## Applicability predicate

ADMIT (note section 3.3), with inputs: W and the loop shape (compile time), the machine fact EN (compile time, product
walk, cost O(|Q| x |ctx| x ncls) + O(|cells| x 2|Q|^2 x ncls), charged like the `s0-fresh` walk, a failed charge
declines), the move and its length (run time). No move: KEEP. Move, FRESH, accept read: EN or (L - q >= W). Short move
without EN: WALK or decline. STALE: only W = 0. Unread accept: only where no writable cell accepts in `emit_top`'s
table. Extra read with another table: never. NOMATCH landing, entry FRESH with its accept read, eliding a block: always.

## Known bugs explained

Note section 4. K182 = a no-move FRESH (Theorem 1 (b) fails at L = q; reproduced: `\bab(?:cab)*d`/`abcabd`, q = 3:
e(3) none, 3 + e_eps("abd") = 6, RUN with rsoracle). F-4 = a primed move shorter than W without EN
(`(?<!bc)XYZ(?:bcXYZ)*d`/`XYZbcXYZd`, q = 4, L = 5: e(4) none, 4 + e_eps("cXYZd") = 9, RUN). B-1 = an unread accept on a
scalar-plain loop whose fresh state accepts (Lemma O1). B-7 = an extra end-table read on a by-class loop (Lemma O2).
B-8 = STALE on a W > 0 machine (`(?<=bc)XYZ(?:bcXYZ)*d`/`XbcXYZaxbcXYZd`: e(7) = 14 = 7 + e_eps("xbcXYZd") so FRESH
is sound, but STALE at L = 10 gives 10 + e_eps("XYZd") = none, RUN). D-2 = a skipped entry accept where an entry state
accepts (Lemma O1 at the entry). The theory explains all six; their shrunk forms are G2 in the bounded check.

## Bounded check

OWED (STATE: stopped). Method, population and bounds: the note's section 5 (15,220 patterns: G0 every 1-3 item
sequence of a 20-item grammar, G1 the `CTX L(?:S L)Q T` family, G2 the shrunk known witnesses; both builds; every
subject over {a,b,c} of length 0..7, every start). The run: `scripts/boxlock run --label rstheory-sweep --
scripts/watchdog -l rstheory-sweep -s 9000 -m 24g -- $PCREC_TMPDIR/scratch/rstheory/sweep.sh` (background, queued at
14:03 behind `queue:200-main-k182tri-test` and the queue's ready jobs); the script runs the SERIAL CONTROL (first 120
patterns of the shuffled pool, 1 process) then the same slice on 16 processes, then the whole pool on 16 processes,
writing `ctl_serial.out`, `ctl_par.out`, `sweep7.out` in `$PCREC_TMPDIR/scratch/rstheory/`; each ends with a
`{"DONE": ...}` trailer. Completion: `python3 -I docs/design/checkers_model/restart/rssum.py <out>` on each; the control
passes when the two control summaries are identical; the note's section 5.8 and this section take sweep7's summary
(copy it to `docs/design/checkers_model/restart/out/`). Early slice (RUN, `rsrun.py` on 16 + 4 patterns, N = 6/7):
3,329,294 instances, theorem agreement 100 %, admit-sound 2,365,226, reject-UNSOUND 31,421, admit-UNSOUND 0,
reject-sound 932,647; composed rows gated: 0 wrong.

## Comparison with s0-fresh

PROVED: `s0-fresh` implies EN (equal states, equal residuals, equal ends), so on fact-HOLDS machines ADMIT and 3d-B
admit the same restarts. ADMIT is WEAKER (admits more) than 3d-B's `s0-fresh` admission: on fact-FAILS primed
machines it still admits moves of at least W (Theorem 4, any K) and every restart where EN holds without s0-fresh
(strictness: RUN, pending). K182's rule = ADMIT on W = 1 (PROVED, Theorem 4). 3d-B's B-7 replay = ADMIT's observation
clause; its four readers = ADMIT's STALE clause; 3d-D (12.2) = KEEP plus the entry's read accept; 3d-D's restriction to
CT_CAND rows is a cost statement, not a soundness one. Cases admitted: all of 3d-B's admitted cases, all of 3d-D's
12.2 cases; rejected: 12.1's plain re-test on every form and 12.1's accept skip.

## Open questions

`walk-short-move`, `en-or-fresh`, `seeded-k-neg`, `exact-dom`, `erased-scope`: stated in the note's section 6.

## STATE AT HANDOFF

STATE: stopped. Theory, proofs, predicate, defect mapping and instruments committed on lane/rstheory. OWED: the bounded
sweep (above), queued under the box lock; its summary fills the note's section 5.8 and this report's Bounded check.
Rulings file: empty at every read (no R-n applied). Scratch: `$PCREC_TMPDIR/scratch/rstheory/` (binaries copied from
worktrees/k182fix/build at cc3fadc97, src = 987aaf1b2).
