# landproof — [CHECKERS] U3 prerequisite LANDING-DELETE-OR-PROVE

Lane landproof (opus), 2026-12-07, branch `lane/landproof` cut from main e975ad7fb.
Brief: argue start_landing.md §2.4's theorem on a PRIMED forward machine and delete the
`landing` decline (A), or refute it with a run counterexample and keep the decline, making
`start_landing_assert_unseeded` read the start-index column (B).

## Summary

(Filled at handoff.)

## Argument

Written before any build change, step by step against start_landing.md §2.4's own
statement. The subject is a PRIMED forward machine F: `pcrec_dfa_primed(F)` holds (some
row of the start-index column past 0 starts some atom in a different state than row 0),
which on today's tree means a lookbehind consumed on the forward side by a checker in
the product (checkers.md §3.6/§3.10).

**What the (A) claim needs.** The carried row phrases it: "the landing reads a POSITION;
priming changes only which seed state the walk starts in at `handoff_position`". If that
were so, every step of §2.4 would go through unchanged, because the theorem never reads
the seed's state id except in Lemma 1's base case. So the argument reduces to: does
priming touch F's states anywhere OTHER than the seed at `handoff_position`?

**Step 1 (§2.1, the record's site).** The landing record is written inside the NEXT
block, whose guard is `<state> == <s0 cell> && last == (size_t)-1`. The block runs at a
position iff F holds the ONE state `s0` there. This is unchanged on a primed machine.

**Step 2 (Λ, §2.4 Λ.1-Λ.3).** Λ is a fact about the pattern's NFA (`Job.nfa`): the
start closure, assertion-free, accepting or dead after one character. A primed machine's
lookbehind sits PAST the first character (Λ.1 excludes an assertion in the start
closure), so Λ can hold on a primed machine, and it does on all five r175 shapes
(`a(?:c(?<=xac)|b*)` and kin: after `a` the empty / `b*` branch accepts on an
assertion-free path). Nothing in Λ reads the checker.

**Step 3 (Lemma 1, base case).** "Λ.1 implies F is unseeded ... so the initializer writes
`s0`." On a primed machine this is FALSE as stated: the initializer is
`primed_seed_state[row * ncls + class(byte before)]`, which is not `s0` when the bytes
before `handoff_position` drive the checker (`x` before `a` in the witness). The
conclusion the base case needs survives, though: at the first landing (the record's
initializer, `fwd.from`) every NFA thread alive started there, whatever the checker
component holds. So the base case is repairable: the answer reads the position, and the
seed only selects the checker component. Up to here the (A) phrasing holds.

**Step 4 (Lemma 1, inductive step) — FAILS.** The step's last sentence: "So at the
character boundary F holds only fresh threads, which is the start closure, WHICH IS
STATE 0, and the guard runs at `L'`." On a primed machine the state F holds after the
landing thread dies is the pair (the start closure, the checker's context), and the
checker's context is a function of the bytes F just stepped. "Fresh threads only" is
therefore a FAMILY of states (one per checker context that some byte sequence reaches),
of which `s0` is one. Priming is not confined to the seed at `handoff_position`: the
checker component rides in every state F visits, so a byte that kills every NFA thread
can still move F to a fresh-family state other than `s0`. Then the guard does NOT run at
`L'`, the record keeps the stale `L`, and Lemma 2's "the first accept is the landing
thread's" is read against the wrong landing.

There is a second, compounding fact on the same step: the NEXT row's candidate set
(`can_begin_match`) is "bytes that move F off `s0`". On a primed machine that set
contains the checker's context bytes (`x` for `(?<=xac)`), which start NO match. So the
NEXT block itself LANDS on such a byte: the record is written at a position where the
only thing that begins is a checker context, never a thread that can accept. §2.4's
"Skipped bytes start no match (the NEXT row's own soundness)" is still true, but the
converse that Lemma 2 uses (the landed byte starts the thread that accepts) is not.

**Step 5 (the predicted counterexample).** Needed: (i) Λ holds; (ii) a checker context
byte that is not a first byte of the pattern; (iii) nothing skips the scan past that
byte before the NEXT block runs. `[ab](?:c(?<=xac)|)`: Λ holds (after `a` or `b` the
empty branch accepts), `x` primes the checker, and with two first bytes there is no
required-byte handoff. On `xa` from 0: the NEXT block runs at 0 (F at `s0`), lands on
`x` (a can-begin byte), records 0; F steps `x` to the fresh-family state "after x" (not
`s0`), so the block does not run at 1; F steps `a` and accepts at 2. The landing row
reports (0,2). The leftmost match is `a` at 1: (1,2).

**Step 6 (why the r175 sweeps found 0 diff).** All five r175 witnesses begin with the
single byte `a`, so they carry a required-byte handoff (`RX_REQ_BYTE "97"`):
`handoff_position` is the first `a` at or after `search_from`, and under Λ every `a` is a
match start that accepts one character later. The landing therefore always equals the
initializer, and the record's inductive step is never exercised. The 0 diff is a
property of the witnesses' first-byte set, not of the landing on primed machines.

**Conclusion: (A) is REFUTED.** The theorem holds on a primed machine only where the
induction never steps (a single-byte first set with the handoff). Its general form would
need the guard (and the record) to fire on every fresh-family state, i.e. the
NFA-component of F's state, which is exactly the "excursion condition" product walk §2.3
declines to build. The decline stays (outcome (B)).

The counterexample was RUN (Runs, below), on a probe build with the decline's role
emptied (the r175 VLAND edit), against libpcre2 10.46.

## Changes

(Filled at handoff.)

## Plants

(Filled at handoff.)

## Runs

(Filled at handoff.)

## STATE AT HANDOFF

(Filled at handoff.)
