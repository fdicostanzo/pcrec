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

The bounded check (RUN, the note's section 5.8): 16,172 machines, 10.3 billion restart instances. Theorem 1
predicted every actual outcome. Admit-UNSOUND is 0 at rev 1 of the instrument. Rev 0 found 336,453, all in one row: the
entry-skip clause had been coded against the end table only, on by-class loops. That is B-7's error again, and the row
now reads every view. Gated composed runs: 0 wrong. EN and `s0-fresh` agreed on every machine.

R-1 (machines not minimized): the theory does not need minimality. Every forward machine is minimized as built. The
priming table is not, and only its cells are read. Note section 1.5.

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

RUN. Method, population and bounds are in the note's section 5. The population is 15,220 patterns: G0 is every 1-3 item
sequence of a 20-item grammar, G1 is the `CTX L(?:S L)Q T` family, and G2 is the shrunk known witnesses. Both builds were
run (k182fix, src 987aaf1b2) on every subject over {a,b,c} of length 0..7, at every start. The run used `scripts/boxlock
run` + `scripts/watchdog` with 16 processes and took 1,625 s. Summaries are in `docs/design/checkers_model/restart/out/`.

CONTROL: PASSED. The first 120 patterns were run serially (1 process) and in parallel (16 processes). The two summaries
are byte-identical, and so are their per-artifact records. The first comparison differed in 3 lines: the "e.g."
example lists followed the pool's completion order. `rssum.py` now sorts its records, and with that fix the outputs
are identical.

Artifacts: 16,172 passed the faithfulness gate (5,070 constant, 5,416 seeded, 5,686 primed). Not modelled:

- 7,763 have no forward DFA.
- 3,921 have no forward scan.
- 2,583 have tables the model does not read (the pinned-start and reverse-pass forms).
- 1 has a D164 value kind.

THE FOUR COUNTS (restart instances):

| | sound | UNSOUND |
|---|---|---|
| admitted | 8,212,977,579 | **0** |
| rejected | 2,029,318,153 | 70,468,707 |

FINDING (rev 0 to rev 1): the first summary had **admit-UNSOUND = 336,453**, which by the brief is a STOP. All of them
were `entry-skipacc` instances (the entry's accept skipped) on 62 by-class artifacts from 35 patterns, e.g.
`(?=a)\B(?:ab)*`.

- Cause: the instrument's ADMIT row read "no entry cell accepts" in the END table only, while a by-class loop reads the
  class entry. Lemma O1 is about the view read at L, so the rule as coded did not follow the theory. It is the same
  error class as B-7: reading a table other than the loop's.
- Theorem: it predicted all 336,453 as unsound. The fault is in how the rule was written down, not in the theorem.
- Fix: rev 1 checks every view (`Machine.accepts_any`), and the note's section 3.3 row now says "in ANY view the
  loop reads".
- Re-run: the 62 artifacts were run again with rev 1 and give 0 admit-UNSOUND. Record by record, nothing else in
  their counts changed. The merged result is above; `out/sweep7_rev0.sum` keeps the rev 0 summary.
- For the builders: any 3d-D entry-accept skip must test the accept in every view the loop reads, not one table.

Theorem agreement: 10,312,764,439 / 10,312,764,439.

Composed runs (397,895,888 runs per row):

| row | ungated wrong | gated wrong |
|---|---|---|
| ct | 1,295 | 0 |
| d | 1,295 | 0 |
| g | 61,583 | 0 |

Machine level: EN and `s0-fresh` agree on all 16,172 machines. 16,000 are true on both. 172 are false on both: 40
primed and 132 seeded. Of those 172:

- 169 have an unsound FRESH restart within the bounds.
- 3 do not (e.g. `(?<!a)a*(?<!ab)`).
- 8 primed ones are unsound on a Dom move shorter than W (the F-4 shape).

G2 witnesses: every unsound restart is rejected.

## Comparison with s0-fresh

PROVED: `s0-fresh` implies EN (equal states give equal residuals and equal ends). On fact-HOLDS machines, ADMIT and
3d-B admit the same restarts. ADMIT is WEAKER (admits more) than 3d-B's `s0-fresh` admission only through Theorem 4:
on fact-FAILS primed machines (40 in the check) it still admits moves of at least W, at any K.

EN without `s0-fresh` was not found. The two agreed on all 16,172 machines (RUN), so the converse is open and
`en-or-fresh` now leans to keeping `s0-fresh`.

The other comparisons:

- K182's rule = ADMIT on W = 1 (PROVED, Theorem 4).
- 3d-B's B-7 replay = ADMIT's observation clause.
- 3d-B's four readers = ADMIT's STALE clause.
- 3d-D (12.2) = KEEP plus the entry's read accept, which must be read in every view (bounded check finding). 3d-D's
  restriction to CT_CAND rows is a cost statement, not a soundness one.

Admitted: all of 3d-B's admitted cases and all of 3d-D's 12.2 cases. Rejected: 12.1's plain re-test on every form and
12.1's accept skip.

## R-1: machines not minimized

The rulings file asked whether each machine a restart acts on is minimized at the restart site, and whether the theory
still holds where one is not. Full answer: note section 1.5.

Which machines are minimized (RUN, `restart/rsmin.py`, 300 sampled artifacts, Moore refinement over the emitted tables):

- Every forward machine is minimized as built: 300/300 (constant, seeded and primed product).
- The priming table `rx_prime_fwd_next` is NOT minimized: 8 of 109 tables, 341 rows that reduce to 327. This confirms
  u3ba's finding.
- Island machines ([UCP] U3) are not minimized (dfamemo.c:529-535). They are outside this check's alphabet.

Does the theory still hold? PROVED: yes.

- Lemma R needs no minimality. A state determines its residual on any machine; minimization adds only the converse,
  and the text has been restated to say so.
- Theorems 1-4 and EN are stated in outcomes, so they hold on any machine.
- Two things do read the converse: `s0-fresh` (a state equality) and the block point "state = s0". On a non-minimized
  forward machine either one is conservative (it declines more, or fires less), never unsound. Every forward machine
  they read is minimized today.
- The priming table is read only through its cells and SYNC. Mergeable rows carry identical cells, so the verdict is the
  same; the only effect is cost. Section 3.2's bound counts emitted rows.
- The bounded check minimizes nothing. It reads the tables as emitted, so its counts describe the tree as built.

## Open questions

`walk-short-move`, `en-or-fresh`, `seeded-k-neg`, `exact-dom`, `erased-scope`: stated in the note's section 6.

## STATE AT HANDOFF

STATE: complete.
OWED: none.

Theory, proofs, predicate, defect mapping, instruments, the bounded check and its summaries are committed on lane/rstheory.

- Last ruling applied: R-1 (note section 1.5; this report's R-1 section).
- Finding for the manager: rev 0's entry-skip admit-UNSOUND, described under Bounded check. The builders of 3d-D's
  entry-accept skip need to know that the accept must be tested in every view the loop reads.
- Scratch: `$PCREC_TMPDIR/scratch/rstheory/` (binaries copied from worktrees/k182fix/build at cc3fadc97, src =
  987aaf1b2). It can be removed once this branch is read.
