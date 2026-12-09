# When is a DFA scan restart sound? (restart theory)

STATUS: PROPOSED rev 1 (lane rstheory, 2026-12-09; rev 1 = the bounded check's results, the entry-skip clause read in
EVERY view after the sweep caught the instrument reading one (section 5.8), and R-1's minimization question, section
1.5). Design and proof only, no build go. Asked by the owner
(2026-12-09: "Is there a way to prove or understand the difficult fixes? ... a careful analysis can detail the exact
problem. Perhaps an approach is to more carefully characterize their applicability"; ruled "restart-theory: yes").
Subject code: main 83a7ffa70 and lane/k182fix 987aaf1b2 (K182's `pf_emit_ofs_land`; the binary the bounded check
reads is that branch's build, src identical at cc3fadc97). Design under test: checkers.md U3 step 3d REVISION 12.2
(lane/u3fixd3 f55edacd9), 3d-B and 3d-D. Instruments: `restart/` beside this note.

Every statement is marked **PROVED** (the proof is here, each step checkable), **RUN** (a command and its count,
section 5) or **HAND** (worked by hand, not proved in general, not run).

## Goals

1. G1 (the owner, reviewers of 3d-B/3d-D): ONE condition, stated on the machine, that says whether a restart keeps the
   answer; every fix in the restart family is an instance of it or is rejected by it. Measure: every known defect
   (section 4) is a violation of one named clause, and the bounded check finds 0 restarts the predicate admits that
   change an answer.
2. G2 (the 3d-B/3d-D build): a predicate computable at compile time on the built machine, with its cost bound and its
   inputs named. Measure: stated as an algorithm with a bound; run on every artifact of the bounded check.
3. G3 (the owner's caution, "not throwing things at the wall"): the predicate's conservatism is MEASURED, not assumed.
   Measure: the bounded check's rejects-but-sound count, and the machines it declines that are sound in bounds.
Priority G1 > G2 > G3. Non-goals: no schedule, no build, no cost model of any restart (only its soundness).

## Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: NOT RELEVANT; nothing here is timed. The bounded check counts answers.
2. Independent control: RELEVANT. The bounded check's verdict on every restart is checked against libpcre2 10.46
   (`restart/rsoracle.c`), never against pcrec; the machine is pcrec's own build read from its emitted tables, and the
   faithfulness gate (section 5.2) compares the MODEL's plain scan with libpcre2 on every subject and start before any
   restart is judged. The theorem's predictions are computed from libpcre2 quantities only (section 5.3), so the
   prediction and the measured outcome do not share a source. Population: counted by the instrument (section 5.4).
3. What moves when data is regenerated: NOT RELEVANT; no table, stamp or pin is produced.

## Summary (plain words)

A DFA state is not a place inside a match. After minimization it is "everything that can still happen from here":
two different pasts that have the same possible futures are the same state. So when the scan sits in the start state
`s0` with nothing recorded, it does NOT mean "nothing is in flight". It means: from here on, this scan will answer
exactly what a brand-new search of the rest of the subject would answer IF THE REST WERE THE WHOLE SUBJECT, with an
empty past (Lemma S0). A real match that began earlier can be hiding inside `s0`, impersonated by a match of the rest
read with an empty past (K182's mechanism).

A restart throws the scan's state away and writes a fresh start at the landing, which reads the TRUE past. The
theorem (section 2): with the accept at the landing read, a moved restart keeps the answer **if and only if the true
search from the restart point and the empty-past search from the restart point end their first match at the same
place**. The landing position does not matter (any landing the row may take gives the same answer). Everything else is
bookkeeping: a restart that did not move must keep the state (K182); a landing's accept must be read with the table
the loop itself reads there (B-1, B-7; D-2 at the entry); a moved landing must write the fresh state, never leave `s0`
(B-8).

When can "true search" and "empty-past search" differ? Only through matches that start within the context width W of
the restart point (W = how many bytes before a position the initializer reads: 0 for a plain machine, 1 for a seeded
`\b`/one-byte look-behind machine, the window `before` for a primed machine). Every row pcrec emits already guarantees
it lands at or before the first start of BOTH kinds of match (true and empty-past; section 1.6). So a move of at least
W bytes is always sound (Theorem 4). For W = 1 every move is at least W: that is why K182's "reseed only where it
moved" is exactly right on seeded machines, and why it is not enough on primed ones (F-4: a move of 1 byte under a
2-byte window). Shorter moves on a primed machine are sound exactly where the machine-level fact EN holds (the two
searches agree from every reachable `s0` configuration), which is decidable at compile time by a product walk; the
designed fact `s0-fresh` implies EN (on the 16,172 machines of the bounded check the two agreed on every one). Where neither holds, a short move can be WALKED (step the
machine over the skipped bytes) instead of reseeded, which is always exact.

## 1. Model

### 1.1 The machine (PROVED from the code's stated construction; cites)

The forward machine is a priority subset construction with pruning (src/ir/dfa.c:1-9: "epsilon closure walks split
edges in preference order and stops the instant ACCEPT is reached -- lower-priority threads are pruned"), so the
unanchored search loop (the lowest-priority thread) is dropped once a match is accepted; then minimized
(src/opt/minimize.c:1-35: "Two states merge iff they have the same accept values and equivalent transitions",
the EOL/END views as labels, dead edges partial). Accept is read per VIEW: the byte class of the next byte, or the end
of the subject (`rx_forward_is_accepting_by_class` / `rx_forward_is_accepting`; context axes: dfa.c:23-41).

D1. A machine is M = (Q, cls, delta, s0, acc), delta partial (undefined = dead), acc(Y, v) for v a byte class or END.

D2. The scan. For a subject s of length n and a state Y at position p, Out(Y, p) is what the forward loop leaves in
`last_accept_position`: read acc(Y, view at p), record p if set; stop at p = n; step on s[p]; stop if dead; repeat.
Out is the LAST recorded accept (the pruning above makes it the end of the leftmost-first match).

**Lemma R (residual).** Out(Y, p) is a function of Y and the suffix s[p..n) only. PROVED: the loop reads the state,
the bytes at positions >= p and n; nothing else (emit_dfa.c `emit_scan_loop`, :14552-14725 on lane/k182fix).
Hence a state DETERMINES its residual (the map from suffixes to outcomes) on any machine, and on a minimized one IS
it (section 1.5: which machines are minimized as built, and why only `s0-fresh` and the block point read the
converse). Minimization only merges states whose residuals
are equal over all suffixes (the coarsest stable partition of minimize.c), so in the emitted machine, two reachable
pasts reach the same state iff no continuation tells them apart. "A position inside a match" is not a property the
state has.

D3. The initializer init(p) (`seed_init_line`, emit_dfa.c:6818; `seed_emit_primed`, :7030; the start-index column,
dfa.c:3863-3890): s0 at p = 0; `constant` seed: s0 everywhere; `seeded`: seed[cls(s[p-1])]; `primed`:
column[row, cls(s[p-1])] with row the priming walk over s[p-W..p). The CONTEXT WIDTH W is 0, 1, or the window
`before`. Premise (i) of checkers.md 3d-B (SYNC: the W-window row equals the whole-history row, r199 soundB RUN on 36
artifacts) is assumed: whether a match starts at p depends on s[..p) only through s[p-W..p). init(0) = s0 on every
form (`search_from ? ... : <s0>`).

D4. The answer. The plain search from f runs Out(init(f), f); the start is then found from that end and f (the reverse
pass, or `end-minus-width`). **Premise P0** (the machine's correctness; not proved here, it is what pcrec's suites
test, and the bounded check CHECKS it on every subject and start, section 5.2): Out(init(f), f) = e(f), the end of
libpcre2's first match from f (none if none), and the start-finder returns libpcre2's start given that end and f.
Consequence: a modified scan from f gives the same answer iff it leaves the same end (the start-finder reads only the
end and f, which no restart changes).

### 1.2 What `s0` means at a scan position

**Lemma S0.** If the scan holds s0 at position q (however it got there), its outcome from there is
Out(s0, q) = q + e_eps(s[q..n)), where e_eps(v) is the end of the first match of a search of v from 0, i.e. of the
rest of the subject read as a whole subject with an EMPTY past. PROVED: Lemma R; the search of v from 0 starts in
init(0) = s0 (D3) and reads exactly v.

**Lemma P (the plain scan through a block point).** If the plain scan from f records nothing before q and holds s0
at q, then e(f) = q + e_eps(s[q..n)). PROVED: the final end is Out(s0, q) (nothing earlier recorded); Lemma S0; P0.

So the scan at a block point is NOT "nothing in flight": a true match begun before q is carried in s0 whenever its
completion coincides with an empty-past match of the rest (K182: `\bab(?:cab)*d` after `abc`, the thread wanting
`ab(?:cab)*d` equals what `\b`-true-at-start wants; RUN reproductions in section 4).

### 1.3 The restart event (the rows as emitted)

A NEXT row fires at a BLOCK POINT q: the state is s0 and nothing is recorded (`if (forward_state == <s0> &&
last_accept_position == (size_t)-1)`, emitted by `pf_open`). It moves the scan to a LANDING L >= q (or returns
NOMATCH) and writes a state R:
- KEEP: L = q and the state is left as it is (K182's `pf_emit_ofs_land`, emit_dfa.c:8487 on lane/k182fix: no write
  unless `cand != scan_position`).
- FRESH: R = init(L) (`pf_emit_ofs_reseed`, :8450; the primed text of 3d-B; the hat's `moved` hook, :7802).
- STALE: L > q and the state left s0 (the bare `scan_position = cand;` of a machine judged unseeded: r201 B-8).
- WALK: R = the plain scan's own state at L (stepping over [q, L)); equal to the plain scan, always exact.

THE OBSERVATION of the accept at L depends on the loop shape, AXIS E (`dfa_accs[]`, emit_dfa.c:7288): the
`scalar-plain` form reads the accept at the loop TOP (`emit_top`, :14626) BEFORE the block (:14633), so the landing's
accept is UNREAD unless the top statement is replayed after the landing; `by-class` and `scalar-viewed` read it after
the block, with the table the loop uses at that position. A third observation is an EXTRA read with another table
(REVISION 12.1's re-test of the end-of-subject table on a by-class loop, r201 B-7).

THE ENTRY is a restart from nothing: the handoff moves the start from f to the handoff position h with R = init(h)
before any byte is scanned (`handoff_position`, the emitted entry). 3d-D's elision is about the block and the accept
at that first position.

### 1.4 The rows' guarantees

D6 (G, true-start guarantee). No match of the subject (true past) starts in [q, L); a NOMATCH landing only where none
starts at or after q. Every row's own proof (offset-set and run-pinned: an exact candidate set; the hat: a start set;
the handoff: the landmark at s + K for every match start s).

D7 (Dom, empty-past domination). No match of the EMPTY-PAST world at q starts in [q, L): for every p in [q, L), the
word s[p..n) read as position p - q of the subject v = s[q..n) begins no match of v. **Lemma D.** Every row pcrec emits
has Dom. PROVED, one argument for all: each row's test is a PATTERN fact, valid for every subject, and reads only
bytes at positions >= q of s; the empty-past world is just another subject, v = s[q..n), whose bytes at those
positions are s's. (a) candidate-set rows (offset-set, run-pinned, the hat; K >= 0): the test is a necessary
condition on the bytes at and after a match start, so it passes at q'' in s whenever v has a match at q'' - q, and the
skip stops at or before q''. (b) the handoff at K >= 0: the run lies at or after the start (inside the match or a
lookahead past it), so v's match at q'' - q has the run at q'' + K in s and the landmark search from q + min(K, 0)
finds a hit h <= q'' + K, L = h - K <= q''. (c) the handoff at K < 0: v's match at q'' - q has its run at
(q'' - q) + K in v, which must be a position of v (>= 0: in the empty-past world there is no byte before v), so
q'' + K >= q, the floor `max(0, pos - B)` = q + K reaches it, and again L <= q''. (d) a NOMATCH landing: the row's
search for a candidate/hit fails on [q, n), hence on v too.

**Lemma G.** Under D6, e(L) = e(q) (the true first match from L is the true first match from q). PROVED: leftmost-
first takes the least start that has a match, then the first match by priority there; no start in [q, L) leaves the
same least start and the same priority choice. Likewise under D7, q + e_eps(s[q..)) is the end of the first
empty-past match starting at or after L.

### 1.5 Which machines are minimized as built (R-1)

R-1 asked whether every machine a restart row acts on is minimized at the restart's site, since the text above says "a
state IS its residual". Answer, per machine (k182fix build, src 987aaf1b2):

| machine | minimized as built? | evidence |
|---|---|---|
| forward machine, `constant` / `seeded` | yes | `pcrec_minimize_dfa` (dfamemo.c:535); RUN: `restart/rsmin.py`, Moore refinement over the reachable emitted states with every accept view as output, 300 sampled artifacts of the sweep: 0 not minimal (89 constant, 102 seeded) |
| forward machine of the primed product | yes | the same run: 109 primed artifacts, 0 not minimal |
| island machines ([UCP] U3) | NO (dfamemo.c:529-535: minimize.c's labels are byte classes only) | not in the bounded check (alphabet {a,b,c}) |
| priming machine (`rx_prime_fwd_next`) | NO (u3ba's finding, confirmed) | the same run, rows refined with their start-index cells as output: 8 of 109 tables not minimal, 341 rows -> 327 classes |

Does the theory need minimality? PROVED, no, with one sentence restated:

- Lemma R never used it: Out(Y, p) depends on Y and s[p..n) on ANY machine. What minimality adds is the converse
  (equal residuals imply equal states). RESTATED: "a state DETERMINES its residual"; on a minimized machine the two
  are one-to-one. Nothing below reads the converse except where named here.
- Theorems 1-4 are stated in outcomes (e(q), e_eps, the end Out leaves), never in state identity, so they hold on
  every machine. Lemma S0 is a statement about s0's residual; it holds whatever other state shares that residual.
- EN is a product walk on outcomes: exact on any machine.
- `s0-fresh` is a STATE equality (init(kappa) = s0). On a non-minimized forward machine it could be false where the
  residuals are equal: it stays SUFFICIENT (declines more, never admits wrongly). Every forward machine it reads is
  minimized as built, so today it reads as written.
- The block point "state = s0" is likewise a state identity; a state equivalent to s0 but distinct would not be a
  block point. That changes where rows fire, not whether a firing is sound.
- The priming machine: the theorem and both predicates read only its CELLS (start-index column entries, which are
  forward states) and premise (i) SYNC, which is cell equality. A non-minimized priming table only splits a context
  into rows with identical cells: the configuration walks visit more (row, class) labels, with the same set of (s0,
  cell) pairs and the same verdict. Its minimization does not matter to soundness; it matters to COST: the bound in
  section 3.2 counts emitted priming rows (|ctx| = emitted rows x classes), not the minimal count.
- The bounded check minimizes nothing itself: `rscheck.py` reads every table as emitted, the priming table
  unminimized included, so its counts are of the tree as built.

## 2. The theorem

**Theorem 1 (one restart; exact, per subject).** Let a row fire at a block point q of the plain scan from f and land at
L under D6. Then:
- (a) KEEP is sound.
- (b) FRESH with the accept at L read is sound **iff e(q) = q + e_eps(s[q..n))**: the true search from q and the
  empty-past search from q end their first match at the same position (both none counts as equal). The condition does
  not depend on L. For L = q (a no-move reseed) the same condition.
- (c) STALE at L > q is sound iff L + e_eps(s[L..n)) = q + e_eps(s[q..n)).
- (d) An UNREAD accept at L changes (b)/(c) only where their outcome is L itself, which becomes none (Lemma O1). An
  EXTRA read of the end-of-subject table at L < n changes their outcome only where it is none and that table's bit is
  set for R, which becomes L (Lemma O2).
- (e) A NOMATCH landing is sound iff e(q) = q + e_eps(s[q..n)) as well (both are none under D6 and D7).

PROVED. Soundness means the restarted scan's end equals e(f) (D4). By Lemma P, e(f) = q + e_eps(s[q..)). (a): the
state and position are the plain scan's. (b): by Lemma R and P0 applied to a search from L, the restarted outcome is
Out(init(L), L) = e(L), and by Lemma G e(L) = e(q). (c): Lemma S0 at L. (e): D6 gives e(q) = none; the restarted
outcome is none. **Lemma O1**: the scan records the LAST accept; the only accept event an unread landing drops is the
one at L, and any later accept supersedes it, so the outcome changes only where L was the last. **Lemma O2**: an extra
recorded accept at L is superseded by any later one; it is the outcome only where the read form records none.

**Theorem 2 (composition).** A scan in which a row fires at every block point, each restart satisfying Theorem 1's
condition for its own (q, L), answers e(f). PROVED by induction on the restarts: after a sound restart the scan's
outcome is unchanged (Theorem 1), and the next block point q2 again holds s0 with nothing recorded, so Lemma S0 gives
its outcome q2 + e_eps(s[q2..)); Theorem 1's condition at q2 is a property of the subject at q2 only, not of how the
scan reached q2. The bounded check runs the composed scans (section 5.5).

**Theorem 3 (when the two searches can disagree).** e(q) differs from q + e_eps(s[q..)) only through a match starting
in [q, q + W): matches starting at p >= q + W are the same set, with the same priority, in both worlds. PROVED: by
premise (i) whether a match (and which, by priority) starts at p is a function of s[p-W..n); for p >= q + W those bytes
lie in the suffix. So for W = 0 the two always agree.

**Theorem 4 (the move-length rule).** For a row with Dom and G (Lemma D: every emitted row), a FRESH restart that moved
at least W bytes (L - q >= W), accept read, is sound. In particular on W <= 1 machines (constant, seeded) EVERY moved
restart of every row is sound. PROVED: in [q, L) neither world has a start (D6, D7); [q, q + W) lies inside it; by
Theorem 3 the two worlds agree from q + W on; so their first matches from q coincide and Theorem 1 (b) holds.
COROLLARIES: K182's rule (no move: KEEP; move: FRESH) is exactly Theorems 1(a) + 4 at W = 1 (its helper comment's
argument, emit_dfa.c:8466-8484, is the W = 1 case of Theorem 3); r201's "general form 1" (a move of at least `before`
bytes needs no fact at K >= 0) is Theorem 4, and holds at K < 0 TOO (Lemma D (c)); r201's "general form 2" (a seeded
machine at K < 0 needs no fact) is Theorem 4 at W = 1. Short moves on a primed machine (0 < L - q < W) are exactly
the uncovered case: F-4.

**What the theorem does not cover (gaps, stated).** (1) Machines for which P0 is false by design: the VM hybrid's
ERASED prefilter (W-L17, `req_k_reentry_sound`'s comment, emit_dfa.c:10025-10033): its accept events are a superset,
so Lemma P's "e(f)" is not the answer; that machine's restarts need a separate (filter) argument. (2) The
`scalar-viewed` form, the D164 accept value kinds and scan-edge rewritten tables are not executed by the bounded
check's model (section 5.2 counts them as gaps); the theorem itself reads only Lemma R, which they satisfy, but no RUN
evidence is claimed for them. (3) The theorem is about first-match and find-all answers; captures are out of scope.

## 3. The applicability predicate

### 3.1 Inputs

At compile time: the machine (Q, delta, acc and the table each loop shape reads, init's form, W); the row family's
Dom/G (Lemma D: all emitted rows have both); the loop shape (axis E). At run time: whether and how far the skip moved
(`cand != scan_position`, `cand - scan_position >= W`).

### 3.2 The machine fact EN (decidable; its cost)

EN(M): for every configuration kappa = (s0, ctx) reachable by the scan with nothing recorded, where ctx is what init
reads at that position (nothing at 0; the last byte's class when seeded; (priming row, last class) when primed), and
for every continuation v: Out(init(kappa), .) on v = Out(s0, .) on v. By Theorem 1 (b), EN makes every FRESH restart
(moved or not, any K, any landing under D6) sound.

ALGORITHM (`restart/rscheck.py` `Machine.predicates`): (1) the configuration walk: from every entry the search can take
(s0 at 0; init's cells after any past), step by the joint byte classes, cutting an edge where the loop records an
accept; collect the s0 configurations and their cells b0 = init(kappa). (2) for each distinct b0 != s0, a product walk
over (a, b, eq) in Q x Q x {T, F}, a from s0 and b from b0, by forward class: eq tracks "the last accepts so far are
at the same position" (both accept: T; exactly one: F; neither: unchanged), dead runs read no accept; EN fails iff a
reachable (a, b, eq) reads F after the end-of-subject update, or both runs die with F. COST: the configuration walk is
O(|Q| x |ctx| x ncls_joint) (the `s0-fresh` walk's own), the product O(|cells| x 2|Q|^2 x ncls); charged like the
`s0-fresh` walk (PCREC_MAX_TABLE_ENTRIES), an exceeded charge answers FALSE (declines; never wrong).

**s0-fresh implies EN.** PROVED: s0-fresh says init(kappa) = s0 at every s0 configuration; equal states have equal
residuals (Lemma R), so equal outcomes. The converse is NOT proved and NOT refuted: on all 16,172 machines of the bounded
check EN and s0-fresh gave the same answer (RUN, section 5.8). A minimized machine's distinct states differ on SOME
continuation's accept bits, but EN reads only the last accept, so a separating machine may exist; none was found.

### 3.3 The rule (ADMIT)

| restart | admitted iff | proof |
|---|---|---|
| no move | KEEP (write nothing) | Thm 1 (a) |
| no move, FRESH written | EN | Thm 1 (b) |
| move, FRESH, accept read | EN, or L - q >= W | Thm 1 (b), Thm 4 |
| move < W, FRESH, not EN | never; WALK instead (or decline the row) | Thm 1 (b) fails (F-4); WALK is the plain scan |
| move, STALE | W = 0 | Thm 1 (c) with init = s0 (constant form) |
| accept at L unread (scalar-plain without replay) | no cell init can write accepts in `emit_top`'s table (the only view a scalar-plain loop reads) | Lemma O1 |
| extra read of another table at L | never, unless that table equals the loop's for every writable cell | Lemma O2 |
| NOMATCH landing | always (D6 + D7) | Thm 1 (e) |
| the entry (handoff), FRESH, accept read | always | Thm 1 (b) with nothing in flight: e(f) = e(h) by Lemma G |
| the entry, its accept skipped | no entry cell accepts in ANY view the loop reads there (by-class: every class; the end table) | Lemma O1 |
| eliding a NEXT block (3d-D) | always, if the accept at that position is still read | the elided block's effect is a restart; skipping it is KEEP |

"Accept read" means: by the table the loop itself reads at L (replay `emit_top` on scalar-plain, nothing on the other
two forms): REVISION 12.2's B-7 rule, which this table derives (Lemmas O1, O2).

### 3.4 Comparison with `s0-fresh` (REVISION 12.2) and with K182's rule

- K182 (seeded, W = 1, rows with Dom): EQUAL. K182 admits exactly ADMIT's W = 1 rows: KEEP on no move, FRESH on a move.
  PROVED: Theorem 4 at W = 1 and Theorem 1 (a); a no-move FRESH is what it removed (Theorem 1 (b) fails there, K182).
- 3d-B's admission `s0-fresh` (RESEED declines on primed AND NOT s0-fresh) vs ADMIT on primed machines: s0-fresh is
  SUFFICIENT; at least as strong as EN (PROVED), and equal to it on every machine of the bounded check (RUN). On
  s0-fresh machines ADMIT admits the same restarts (s0-fresh => EN).
  On s0-fresh-FALSE machines ADMIT still admits every move of at least W (Thm 4), at any K: that is where ADMIT is
  STRICTLY WEAKER than 3d-B's admission (RUN: 40 fact-FAILS primed machines, section 5.8). 3d-B as designed declines those rows outright; that is answer-safe and costs only speed.
- 3d-B's other clauses: K182's landing on primed machines (no move: KEEP) = ADMIT's first row (PROVED). The replayed top
  accept (B-7 rule) = ADMIT's observation clause (PROVED: O1/O2). FOUR readers of the reseed guard (B-8) = ADMIT's
  STALE row: a moved landing on a W > 0 machine must write init(L) (PROVED: Thm 1 (c) fails, section 4). K < 0 admitted
  where s0-fresh holds: ADMITTED by ADMIT too (EN), and additionally ADMIT admits K < 0 moves >= W with no fact (Lemma
  D (c) + Thm 4).
- 3d-D: the elision of the entry's NEXT block is KEEP (always sound); its accept must be read (D-2). The restriction to
  CT_CAND rows is a COST statement (eliding a block that would move only forgoes a skip), not a soundness one.
- WHICH OF 3d-B'S AND 3d-D'S CASES ARE ADMITTED: all of 3d-B's admitted cases are admitted by ADMIT (s0-fresh => EN);
  3d-B's declined cases (fact FAILS) are admitted by ADMIT where the move is >= W or EN holds; 3d-D (REVISION 12.2,
  block only, accept replayed): admitted. REVISION 12.1's 3d-D (accept skipped) and 3d-B (plain re-test on every form)
  are rejected, by the observation rows.

## 4. The known defects, each a violation of one clause

Each row: the clause, the mechanism, and the bounded check's reproduction (RUN, section 5.7; G2 witnesses shrunk to
{a,b,c}).

| defect | clause violated | the instance |
|---|---|---|
| K182 (r199 ANS-1) | no move must be KEEP; a no-move FRESH needs EN | `\bab(?:cab)*d` on `abcabd`: at q = 3 the state is s0 carrying the match begun at 0; e(3) = none (`\b` false after `c`), 3 + e_eps("abd") = 6; Thm 1 (b) fails at L = q |
| F-4 (u3fixd2, primed) | a move shorter than W needs EN | `(?<!bc)XYZ(?:bcXYZ)*d` on `XYZbcXYZd`, W = 2: q = 4, L = 5 (one byte); the empty-past match at 5 reads only `c` as its past; e(4) = none, 4 + e_eps = 9 |
| r199 B-1 (K < 0 empty match) | accept at L unread on a scalar-plain loop whose writable cell accepts | `(?<=abc)(?<!xabc)y*` on `xabccabc`: the outcome is L itself (Lemma O1) |
| r201 B-7 (end bit on view loops) | an extra read with another table | `(?<=abc)\b` on `abcbabca`: the read form records none, the end table's bit is set, outcome becomes L (Lemma O2) |
| r201 B-8 (missed fourth reader) | STALE on W > 0 | `(?<=bc)XYZ(?:bcXYZ)*d` on `XbcXYZaxbcXYZd`: Thm 1 (c): s0 at L reads an empty past where the true one holds `bc` |
| r201 D-2 (3d-D accept skip) | the entry's accept skipped where an entry cell accepts | `(?<=xyz)a*` on `xyz`: the entry cell after `xyz` accepts at the entry |

The theory explains all six (section 5.7 gives the counts on their shrunk forms). It also explains why the HAT rows
and the handoff at K >= 0 on seeded machines never failed (they are W = 1 moves: Theorem 4), and why the bounded fall-
back at n - 1 is sound on seeded machines (always a move; W = 1).

## 5. The bounded check (RUN)

RESULTS: section 5.8 (summaries in `restart/out/`).

### 5.1 Population
`restart/rsgen.py`: alphabet {a, b, c}; G0 = EVERY sequence of 1 to 3 items from a 20-item grammar (literals, `[ab]`,
`\b`, `\B`, `(?<=a)`, `(?<!a)`, `(?<=ab)`, `(?<!ab)`, `(?<!bc)`, `(?=a)`, `a*`, `b+`, `c?`, `(?:ab)*`, `(?:ba)+`,
`(?:a|bc)`, `a{2}`, `(?:b|)`): 8,420 patterns; G1 = the hazard family `CTX L(?:S L)Q T` (CTX in "", `\b`, `\B`, every
one- and two-letter `(?<=..)`/`(?<!..)`; L in a, ab, [ab]; S in b, c, bc, ""; Q in *, +, ?; T in "", a, b, c, `\b`,
`(?=a)`, `c*`): 6,790; G2 = the known witnesses shrunk: 10 more. Subjects: EVERY string over {a,b,c} of length 0..7
(3,280), every search start f = 0..n.

### 5.2 Machines and the faithfulness gate
Each pattern is compiled twice with the k182fix build: `pcrec -p rx --features all --engine=dfa -fno-scan-edge
-fno-rev-end -fno-landmark-walk` (the default seeded/constant machines) and `pcrec-harness --harness=product` with the
same flags (the primed product). The model (`rscheck.py` `Machine`) READS the emitted forward tables (classes,
transitions, the accept table each loop form reads, the seed column or the priming table and start-index column, s0's
cell) and runs the forward loop of D2 with init of D3. `-fno-scan-edge` keeps the table un-rewritten (the fact's stage,
r199 B-2). An artifact is kept only if the model's plain end equals libpcre2's on EVERY (subject, f) (P0 checked);
otherwise it is a counted gap (no DFA scan, the D164 value kinds, the viewed form, VM-only patterns).

### 5.3 Restarts applied and the three verdicts
At every block point q of every plain scan (state s0, nothing recorded, in the loop's own order), every landing
L in [q, t(q)] (t(q) the first TRUE start >= q: D6; plus NOMATCH where none is left), crossed with R in {FRESH, STALE}
and the observations the loop shape allows (scalar-plain: unread, read; by-class: read, extra-end-read); a no-move
FRESH as well (the pre-K182 text). The entry: every L in (f, t(f)] with init(L), accept read or skipped. Each landing
is classed `ct` (no position in [q, L) begins a match in ANY past: what an ideal candidate test allows), `d` (Dom:
no true and no empty-past start in [q, L)), or `g` (only D6: wider than any emitted row, Lemma D). Verdicts per
instance: ACTUAL (the model's restarted end == the plain end == libpcre2's); THEOREM (Theorem 1's prediction computed
from libpcre2 quantities: e(q) from the oracle's search from q, e_eps from the oracle's search of the suffix as a
subject, then O1/O2); ADMIT (section 3.3, with the landing class standing for Dom: `ct`/`d` have it).

### 5.4 The four counts and the agreement (results in 5.8)

### 5.5 Composed runs: a row firing at every block point (landing on the ideal ct test, on Dom's bound, on G's bound),
ungated and gated by ADMIT; answer vs libpcre2.

### 5.6 Machine level: EN vs s0-fresh vs "an unsound FRESH restart exists in bounds".

### 5.7 The known witnesses inside the bounds.

### 5.8 Results (RUN)

Run: 15,220 patterns x 2 builds, subjects of length <= 7, 16 jobs, 1,625 s (`restart/out/`; build k182fix src
987aaf1b2, HEAD cc3fadc97). CONTROL: the first 120 patterns run serially and with 16 jobs give identical summaries
(`out/ctl_serial.sum` = `out/ctl_par.sum`, byte for byte; their per-artifact records are identical too).

Artifacts: 16,172 passed the faithfulness gate (P0 held on every subject and start): 5,070 constant, 5,416 seeded,
5,686 primed. Not modelled: 7,763 no forward DFA (mostly lookbehinds the default build sends to the VM), 3,921 no
forward scan (literal-only), 2,583 "tables unread" (machines with no accept table, the pinned-start form, and the
lookahead/reverse-pass forms: outside the model, section 6 `erased-scope`), 1 D164 value kind.

**The four counts** (restart instances, rev 1 of the instrument):

| | sound | UNSOUND |
|---|---|---|
| ADMIT admits | 8,212,977,579 | **0** |
| ADMIT rejects | 2,029,318,153 | 70,468,707 |

**rev 0 found 336,453 admit-UNSOUND, all one row, and that is a finding about the rule's wording.** The entry-skip
row ("the entry, its accept skipped") was coded as "no entry cell accepts IN THE END TABLE". All 336,453 were on
62 by-class artifacts (35 patterns, e.g. `(?=a)\B(?:ab)*`), where an entry cell accepts in a CLASS view but not at
the end. Lemma O1 is about the view the loop reads at L, which on a by-class loop is the class entry: the instrument
read the wrong table, B-7's own error in a new place. Rev 1 reads every view the loop can read
(`Machine.accepts_any`); the 62 artifacts were re-run with it: 0 admit-UNSOUND, and their counts outside that one
admit flag are unchanged (checked record by record). Section 3.3's row now says "in ANY view". The theorem itself
predicted all 336,453 correctly (they were unsound per Theorem 1 + O1), so this is a defect in the rule's transcription,
not in the theorem. `out/sweep7_rev0.sum` keeps the rev 0 summary.

Theorem agreement: 10,312,764,439 of 10,312,764,439 instances (100 %): Theorem 1 with O1/O2, computed from libpcre2
quantities only, predicted every actual outcome.

Composed runs (every block point, one landing rule each, 397,895,888 (subject, start) runs per row):

| row | ungated wrong | gated by ADMIT wrong |
|---|---|---|
| `ct` (ideal candidate test) | 1,295 | 0 |
| `d` (Dom) | 1,295 | 0 |
| `g` (only D6) | 61,583 | 0 |

Machine level: EN and `s0-fresh` gave the SAME answer on all 16,172 machines: 16,000 both
true, 172 both false (40 primed, 132 seeded). Of the 172, 169 have an unsound FRESH restart inside the bounds and 3
do not (`(?<!a)a*(?<!ab)`, `(?<!ab)(?:ab)*(?<!a)`, `(?<!a)a*(?<!bc)`: EN is false through a continuation longer than
7). 8 primed machines are unsound even on a Dom move shorter than W (the F-4 shape, e.g. `(?<!bc)a(?:bca)*c`). Where
ADMIT and 3d-B differ: on the 40 primed `s0-fresh`-false machines, ADMIT still admits every move of at least W
(Theorem 4) and 3d-B declines the machine.

G2 (the known witnesses): every one that compiles to a modelled machine is in the table; their unsound restarts are
all REJECTED (`out/sweep7_rev1.sum`, "known-defect rows"). Shrunk F-4 `(?<!ab)c(?:abc)*b` is EN-false: the one G2
machine where FRESH itself is unsound, as F-4 found.

## 6. Open questions (to the manager)

- `walk-short-move`: on a primed machine where EN fails, a move shorter than W is the only unsound landing kind
  (Theorem 4). Three answer-identical treatments exist: decline the row (3d-B as designed), WALK the short move (step
  the machine over at most W - 1 bytes, always exact), or reseed only moves of at least W and walk the rest. Which one
  3d-B's revision takes is a design/cost choice, not a soundness one.
- `en-or-fresh`: EN is the machine-level condition for FRESH restarts at every landing; `s0-fresh` implies it and agreed
  with it on every machine of the bounded check, so keeping `s0-fresh` (cheaper, already designed) costs nothing
  measured; EN stays the named general form with its trigger (a machine where they differ).
- `seeded-k-neg`: Theorem 4 PROVES r201's "general form 2" (a seeded machine admits the handoff re-entry at K < 0 with
  no fact; accept read). `req_k_reentry_sound`'s refusal is then a cost/default-mover question only, on unerased
  machines. Recorded for whoever owns that row's trigger.
- `exact-dom`: the exact predicate for rows with Dom restricts EN to continuations on which a short move is possible
  (no true and no empty-past start at the restart point); it needs the anchored machines in the product walk
  (O(|cells| x |Q|^2 x |Qa|^2 x ncls)). Not built; the bounded check measures how much EN over-declines without it.
- `erased-scope`: the VM hybrid's erased prefilter is outside this theory (P0 is false there by design); its restart
  argument (a filter that never drops a true match) is a separate, smaller statement, not written here.
