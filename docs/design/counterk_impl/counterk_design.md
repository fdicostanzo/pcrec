# COUNTER-K — the bounded-repeat counter rung, emitted shape and its debts

The [ENG-BREP] COUNTER-K lane's design note, written BEFORE the code on this
project's design-first precedent (K18's scheduling, the possessify and
rung-select lanes' own notes). Design of record: `../eng_brep_design.md` §4
(the K axis), `../backtracking_vm/engine_m4.md` §2.5 (the ladder) and §4 (the step budget and
DD-2's two bounds). Rulings consumed: D45 (+ its three addenda), D46
(observability + controllability), D47 (all six ENG-BREP rulings, D47.1's
ladder order and D47.2's K-as-a-named-constant most of all), D47's ADDENDUM
(F-1) and SECOND ADDENDUM (F-2 = settlement 4, plus the pre-release ABI
rider), and R25's two manager rulings (§10.1). Open issue: K22. **Nothing is
open with Frank as a question**; what returns to him is §10.5 — the new
bound's default value, held back by the ruling itself, and the rider's
recommendation.

Claims are marked STRUCTURAL / MEASURED / BELIEVED in the house style
(`../eng_brep_design.md` §0.1). Every MEASURED claim below was taken from the
committed tree with `build/pcrec` built from it; the reproduction commands are
in `probes/` (see this directory's CLAUDE.md).

---

## PANEL OUTCOME — R25 (2026-08-16), read this before any section

Three read-only critics over the note at `4d1306f`, plus the lane's own §7.2
measurement which landed mid-panel and refuted the note's own proposal
(`../../dev/reviews/2026-08-16-r25-counterk.md`). **Four blockers and nine
majors; every one is applied in place below rather than appended, which is this
directory's house style.** What a returning reader most needs:

- **§4.2's clamp did not work as first specified (E1).** It was a predicate
  over an ancestors-only product, which cannot see a subtree, so the K22 tower
  still refused and the acceptance cell was red on first run. Respecified as a
  BOTTOM-UP algorithm and its arithmetic PROVED ahead of the code by
  `probes/clamp_arith.py`. The "no new analysis" property the first draft
  claimed is gone, and §4.2 now says so.
- **The note's own sabotage witnesses could never fire (E2).** Both sat below
  the default K, so no counter was emitted and neither sabotage was
  detectable — controls sharing a source with what they control, reached from
  a new direction. Every witness now selects the strategy and asserts the
  stamp.
- **The §9 survey missed the one site that breaks `make test` (C1).** Its
  search key was "denial falls back to replication"; the site denies nothing.
  A second search key is added and the site gets a rewrite plan.
- **Two things the note claimed and could not have (E5, E7).** The possessive
  arm's untrailed-counter "saving" was a mandatory-phase miscompile; and the
  rung shrinks SIZE but not FRAMES, so the endgame cell trades a compile-time
  refusal for a ~512-byte runtime ceiling — now stated, with a Cost arm
  (§3.5) the first draft did not specify at all.
- **BOTH F-1 AND F-2 ARE NOW RULED.** F-2 landed as **settlement 4** (D47
  SECOND ADDENDUM, 2026-08-17): the frameless forward work §7.4 meters gets
  its OWN bound beside frames and trail, with its own `rx_info` field and its
  own `RX_ERR_*` code, because the meter must see the FULL work. The step
  budget does not move — same meaning, same unit, every pin untouched — so
  §7.4's whole `PCREC_STEP_SCALE` apparatus is deleted rather than retuned,
  and finding 27 evaporates. **The one thing NOT ruled is the new bound's
  DEFAULT VALUE**, held back on purpose: §10.5 carries it to Frank, along with
  the addendum's ABI rider (pre-release, so `rx_matchfn`'s −1 give-up collapse
  is re-opened) and the proposed spellings for the new surface. What follows
  is the pre-ruling history, kept because the ruling was taken on it.
- **F-1 was RULED first, and F-2 had been WITHDRAWN.** Frank ruled strict §4.5 (D47
  ADDENDUM): K stays one per-artifact constant, and the CLAMP moves whole to
  the new plan row [ENG-CLAMP] — §4.2 is now the refutation plus a pointer,
  §8.5 cell 2 is withdrawn, and C1's site needs no rewrite after all. F-2 went
  back off Frank's desk because the engine critic's adversarial pass
  (findings 17-25) BLOCKED §7.3 too: its predicate keyed on PUSHES while its
  justification keyed on POPS, and `RX_CUT` charges nothing — so the revdet
  scan, `vm_poss_chain` and counter-K's own possessive arm were all excluded
  from a rule that advertised strategy-invariance. §7.4 is the redesign — and
  a VERIFICATION PASS then confirmed its mechanism and refuted its predicate a
  second time (finding 26): "never pushed" also captured the non-possessified
  cursor rung, which retreats one stride per pop and is already charged in
  full, so the rule double-billed the triangular quantity. The refuting number
  was in the note's own control row. §7.4 now excludes it and §7.5 is rebuilt
  on corrected numbers. A further finding (29) then showed
  `PCREC_STEP_SCALE = 1024` is a BUDGET-PRESERVING weight and not the work
  ratio the note implied — measured, a resumption is worth ~16 scan
  iterations — so §7.4 and §7.5 now show what BOTH readings buy, because that
  difference is the trade Frank rules on.
- **Verified clean and not to be re-checked**: every spelling and citation the
  docs critic examined, the differential's failure-surface premise, the
  four-of-five green-because-fast survivors, §8.1's 33-frames/65-trail
  baseline, §2.3's one-slot rewind, and the `bt[]` 24→24 measurement.

---

## 0. What this rung is for, in one paragraph

On the frames rung a bounded repeat is FULL REPLICATION: `X{m,n}` is `m`
mandatory copies of the body plus `n−m` nested optional copies, O(N·body)
emitted C, and the D45 incident. Counter-K replaces the copies with ONE body
copy (or K, the unroll factor) plus an ITERATION COUNTER, so emitted size
stops depending on the count. It is the ladder's LAST rung and its universal
fallback: unlike possessification and rung-select it declines nothing, because
it is the general shape rather than an exactness condition. Its endgame cell is
a body that BOTH earlier rungs refuse at a count the replication cap refuses —
`((a)|ab){0,4000}c` — and its debts are the three the ladder accumulated on the
way down.

---

## 1. Where it sits, and the two arms it must cover

### 1.1 The ladder as it will be

Per `A_REP`, cheapest provable machinery first (D47.1):

| | condition | emitted |
|---|---|---|
| 1 | `vm_cursor_fits` | span-loop cursor |
| 2 | `a->revbody` | one body copy, reverse-deterministic |
| 3 | `a->rmax >= 0` (bounded) | **this rung: one body copy per K iterations + a counter** |
| 4 | — | frames: the unbounded star |

with **possessification as an orthogonal modifier at every rung**, exactly as
today. Rung 3 does not displace `VM_RUNG_FRAMES_BOUNDED`; it takes the shapes
that rung takes today, and the frames-bounded rung survives as what
`-fno-counter` falls back to. That is what keeps replication available as the
§5.1 ground truth, which is this rung's entire validation story.

### 1.2 There are TWO arms, and the possessive one is not optional

MEASURED. A possessified bounded repeat does NOT stop replicating today —
`vm_poss_chain` emits one copy per optional repetition and buys frames, not
size:

| pattern | flags | emitted lines | `VM_STRATS` |
|---|---|---|---|
| `((a)\|b){0,64}c` | `-fno-revdet` | 1,939 | `0x1` possessive |
| `((a)\|b){0,64}c` | `-fno-revdet -fno-possessify` | 1,997 | `0x2` backtracking |
| `((a)\|b){0,16}c` | `-fno-revdet` | 643 | `0x1` possessive |
| `((a)\|b){0,16}c` | `-fno-revdet -fno-possessify` | 653 | `0x2` backtracking |

Possessification saves 3% of the emitted size and all of the frames.

**The mechanism, corrected** [R25 E10]. The first draft said a possessifiable
quantifier is "claimed by rung 1's modifier and then replicated anyway", which
contradicts §1.1's own model two paragraphs above: possessification is an
ORTHOGONAL MODIFIER, not a rung, so a possessified bounded repeat is still ON
the frames-bounded rung and nothing claims it away from anything. The honest
statement is narrower and is a statement about a CHOICE rather than about
ladder order: **if counter-K is built for the backtracking arm only, then
possessified bounded repeats keep replicating — not because possessify-first
put them out of reach, but because this rung declined them.** There is no trap
in D47.1's order; there would be one in the omission.

**And the population is real, MEASURED on the path that ships**
(`probes/census_default.sh`, archived `census_default.txt`; the first draft
argued this over a `-fno-revdet` table, which is a population the default path
never reaches, and exhibited no member of the cell at all):

| routing | patterns reaching the VM | frames-bounded quantifiers | of which POSSESSIFIED |
|---|---|---|---|
| DEFAULT (ships) | 166 of 881 | 94 | **6** |
| `--engine=vm` | 513 of 881 | 258 | **6** |

Six, not zero — `(x)(?:ab|b){0,4}c` and `(x)(?:((a)|b){0,2}c){0,3}d` among them
— so the arm has customers. Six of 94 is also not many, and the note should not
overclaim from an adversarial `.rxt` corpus: `../eng_brep_design.md` §2.6
measures 17% of bounded quantifiers possessifiable there against **82%** on a
realistic set, so this cell is the one most likely to be much larger in the
field than in `tests/`. The argument for covering the arm is that the
population is non-empty and the emitter cost is one more use of machinery §3.4
already specifies — not that six is a large number.

So counter-K is emitted in both preferences AND under the possessive modifier:
one counted loop with a per-iteration choice point, and one counted loop with
the `RX_CUT` discipline `vm_poss_chain` already establishes. §3.4 gives the
possessive shape.

---

## 2. The counter: where it lives, and the two cheaper ideas that do not work

### 2.1 It is a TRAILED SLOT in `stv`, one per quantifier

`../backtracking_vm/engine_m4.md` §2.4's `stv` layout table already has the row —
"bounded-repeat counters (`{m,n}`)" — with no producer today
(`nstate = 2*ncaps + nguard + nlow + nmark + 3*nrev`, no counter term). This
rung fills it in, allocated by a `vm_slot_ctr` base following `vm_slot_mark`'s
pattern exactly.

**On the ORDER, since this note cites that table as authority** [R25 E12]. The
table puts counters immediately after the capture pairs and before the
empty-iteration guards; this note APPENDS the class after `vm_slot_rev`. The
deviation is real and it is the table that is stale: as-built already carries
three slot classes the table does not mention at all (`nlow`, `nmark`,
`3*nrev`), each appended as its rung landed. Appending is therefore the
as-built convention rather than a departure from one. Nothing is load-bearing
in the order — only that `vm_cost_rep`, `vm_count_slots` and the emitter agree
on it — so the proposal is to append and to AMEND `engine_m4.md` §2.4's table
to the as-built order when counter-K lands, rather than to contort the
allocation to match a sketch that four rungs have now outgrown.

`../eng_brep_design.md` §4.2 asserted the `stv` placement and called it "not a
coincidence" without giving the reason. The reason is §2.2.

### 2.2 Why the counter is a trailed slot: two alternatives, two different failures

The tempting alternative is to keep the counter untrailed, the way `pos` and
the cursor are kept untrailed (`../backtracking_vm/engine_m4.md` §2.5's ruled discipline: "a
resume frame IS its save point"), and save it in the resume frame. It is even
FREE: the emitted frame is `{const void *k; size_t pos; unsigned mark;}`, which
gcc lays out at 24 bytes with four bytes of tail padding, and an `unsigned it`
lands in that padding at no cost at all (MEASURED: `sizeof` 24 before and 24
after; the `--trace` build's `int id` already claims those bytes, so tracing
would pay 8 and the shipped build would pay nothing).

There are TWO alternatives here and they fail for different reasons. The first
draft of this section refuted one and claimed to have refuted both [R25 E4];
the panel was right, and separating them is what makes the real argument
visible.

**A PLAIN LOCAL is a correctness failure, and the counterexample is
`(a|b){0,4}c`.** The body has its own choice points, and a frame pushed INSIDE
the body at iteration 1 is resumed, via the fail label's one indirect jump,
straight back into the middle of the body's code — at which point an untrailed
`it_` holds whatever value the later iterations left in it, not 1. Under
replication this cannot happen, because the counter IS the program counter:
iteration 1's body is distinct code falling through to iteration 2's entry.
Collapsing the copies deletes that encoding, so the value must be restored on
EVERY resume into or below the loop, not only at the loop's own label.

**A PER-FRAME FIELD is not a correctness failure — it is CORRECT at one nesting
level — and it dies on cost.** Restored on every pop, exactly as `pos` already
is, it satisfies the requirement above: the pop that lands inside the body
carries that frame's own counter value. Traced by hand at one level, it works.
What kills it is nesting. Each frame would need ONE FIELD PER OPEN COUNTER
LOOP, because a frame pushed inside two nested counter loops must restore both
— so the field becomes a VECTOR whose length is the loop-nesting depth, in a
struct whose whole design is a fixed-size array of fixed-size elements, and
every resume label additionally needs to know which of those slots is its own
loop's. The frame stops being 24 bytes of padding-reuse and starts being
depth-shaped, which is the opposite of the property that made it attractive.

So the choice is cost against cost, not correctness against cost, and the trail
wins because the mechanism already exists: a frame's `mark` records the trail
depth at push time and the fail label's rewind undoes every `RX_SET` since,
including the counter's, at any nesting depth, with no new field and no
per-label knowledge.

**What the choice costs, said here because two later sections are consequences
of it and not of the rung.** One trail entry per COUNTER WRITE — which §3.2's K
amortises to one per K iterations — and that trail traffic is precisely why
§8.1's differential cannot expect the two builds' trail stamps to agree, and
why sabotage S53 (untrail the counter) is a row that can exist at all. A design
choice whose cost shows up as two entries in the validation plan should say so
where the choice is made.

### 2.3 One slot per quantifier, serving both phases — RULED

> **RULED (manager, R25 ASK 4): one counter slot per quantifier.** The panel
> traced the one-slot rewind sound; the reasoning below stands as written.

`X{m,n}` has a mandatory phase (m iterations, no choice point) and an optional
phase (n−m iterations, one choice point each). They are disjoint in time, so
ONE slot serves both: the optional phase's entry resets it to 0, and a resume
into a mandatory-phase body frame rewinds past that reset and recovers the
mandatory count. Two slots would also work and would read more plainly in the
listing; one is taken because the slot count has to agree across
`vm_cost_rep`, `vm_count_slots` and `vm_rep`, and one number per quantifier is
the arithmetic least likely to drift (`vm_slot_rev`'s "three always, even where
a preference reads only two" is the same reasoning one rung up).

**With one carve-out: `NOPT == 0` allocates NOTHING** [R25 E14]. For `X{m,m}`
the optional phase does not exist, so its entry reset would write a slot no
code can ever read — and, worse, it would write it in a build where §3.2's
byte-identity property says the emitter must reduce to `vm_opt_chain`'s output
exactly. A slot allocated and reset but never read breaks that identity at
EVERY K, including `K > NOPT`, which is the one place the note promises it
holds unconditionally. So the rule is explicit rather than emergent: a
quantifier with `rmin == rmax` emits the mandatory phase and no counter reset
for an optional phase that has no iterations.

---

## 3. The emitted shape

### 3.1 The mandatory phase (m iterations, no choice point)

```
L_min:    RX_SET(ctr, 0)
L_mtrip:  if (stv[ctr] + K > m) goto L_mtail
          <K copies of the body>          ; no PUSH: a mandatory copy that
          RX_SET(ctr, stv[ctr] + K)       ; fails fails the whole quantifier
          goto L_mtrip
L_mtail:  <m mod K copies of the body>    ; the residue, as emitted today
          goto L_entry
```

This half exists because `copies` in `vm_count_slots` is
`a->rmax < 0 ? a->rmin + 1 : a->rmax` — it counts the MANDATORY copies too, and
`../eng_brep_design.md` §4.2's sketch counts only the OPTIONAL ones ("the
counter starts at 0 and counts the optional copies") and leaves the mandatory
prefix replicating. MEASURED: `((a)|ab){4000}` and `((a)|ab){4000,}` are
refused today by `PCREC_MAX_VM_REPEAT_COPIES` — the unbounded row reports 4,001
copies, which is `rmin + 1` — and `((a)|ab){65}` is refused one copy over the
cap while `{64}` compiles at 1,866 lines. An exact count is not automatically
somebody else's problem: `((a)|bc){4000}` compiles today in 299 lines because
its body is reverse-deterministic, so this half is owed only for the bodies
BOTH earlier rungs decline — which is the same population the rest of the rung
serves.

### 3.2 The optional phase, GREEDY

```
L_entry:  RX_SET(ctr, 0)
L_trip:   if (stv[ctr] + K > NOPT) goto L_tail      ; NOPT = n − m
   c1:    PUSH(L_skip)                              ; resume SKIPS the rest
          <body copy 1>            -> c2
   c2:    PUSH(L_skip); <body copy 2>  -> c3
          ...
   cK:    PUSH(L_skip); <body copy K>  -> L_step
L_step:   RX_SET(ctr, stv[ctr] + K)
          goto L_trip
L_tail:   <vm_opt_chain at count (NOPT mod K)>      ; today's emission, verbatim
          goto L_next
L_skip:   goto L_next
```

Four things about it.

**The residue is a COMPILE-TIME constant.** `L_tail` is reachable only from
`L_trip`'s guard, and `stv[ctr]` is only ever `0` or incremented by `K`, so the
tail is entered with `ctr = K·floor(NOPT/K)` and the residue is exactly
`NOPT mod K`. `../eng_brep_design.md` §4.2 writes the tail as "`(n − stv[ctr])`
copies", which reads as a runtime quantity; it is not, and the tail is
therefore the EXISTING `vm_opt_chain` at a smaller count rather than anything
new.

**The counter is written once per TRIP, not per iteration.** That is a second,
independent reason K > 1 pays, and it is one §4.3's two curves do not measure:
the trail cost of the counter is `1/K` per iteration. Inside a trip the K
copies are distinct code and the program counter distinguishes them, which is
replication's own encoding used at scale K.

**At K > NOPT — STRICTLY greater — the loop never runs and the emitter reduces
to today's output BYTE-IDENTICALLY, by construction rather than by careful
arithmetic.** The trip guard is `stv[ctr] + K > NOPT` evaluated at `ctr = 0`,
so it takes the tail exactly when `K > NOPT`; the tail emits all NOPT copies,
and the tail IS `vm_opt_chain`. `../eng_brep_design.md` §5.4 proposes this as a
gate that has to be checked; here it is a structural property of the shape.

**The strictness is not pedantry** [R25 E3]. At `K == NOPT` the loop RUNS: one
trip of K copies with a zero-length residue. It emits the same NUMBER of body
copies as replication and is not the same CODE, so byte-identity holds at
`K > NOPT` and nowhere else — and §8.1's `N = K−1, K, K+1` cell exists to sit
exactly on that boundary. Consequently the default K = 8 leaves every bounded
repeat with `n−m < 8` untouched (not `≤ 8`), which is still most of the corpus
and most of the predicted blast radius.

**A count threshold therefore never has to be invented.** `rungselect_design.md`
§6 left "uniform application, with no count threshold" as an open direction
because a threshold would be an unearned tuning axis (D18). Counter-K needs no
such decision: `K` IS the threshold, it is already the one measured dial, and
below it the rung emits what the rung below it emits.

### 3.3 LAZY, and why a loop is nest-equivalent and not chain-equivalent

Lazy flips the preference at each copy, mirroring `vm_opt_chain`'s own
`greedy` arm:

```
   cj:    PUSH(Bj)          ; resume TAKES another iteration
          goto L_next
   Bj:    <body copy j>  -> c(j+1)
```

**This is the one place where getting the shape wrong is a MEASURED live
defect rather than a slowdown**, and the note owes the argument. `vm_opt_chain`
emits `X{0,3}` as `(X(X(X)?)?)?` — NESTED, not chained — and its comment
records why: with chained optionals a later copy's alternation choice outranks
an earlier copy's, and `(?:ab|a){0,2}?b` on `"abab"` gives `[0,2)` where PCRE2
and python give `[0,4)`. `src/ir/nfa.c`'s `A_REP` arm carries the same
measurement.

A counter loop LOOKS like a chain. It is not: an iteration's skip frame means
"the loop ran j−1 times and then left", identical to the nested form's `other`
label, and the frames are pushed in the same order (1, 2, …) and popped LIFO in
the same order, giving the same preference sequence — n, n−1, …, 0 greedy and
0, 1, …, n lazy. What a chain would additionally admit is SKIPPING copy 1 and
TAKING copy 2, and a loop structurally cannot express that. STRUCTURAL, and
`(?:ab|a){0,2}?b` on `"abab"` is a named acceptance cell in §8 precisely
because it is the witness that already exists.

Unrolling does not disturb it: at K > 1 the pushes occur in the same order and
mean the same thing, which is `../eng_brep_design.md` §4.1's "K changes no
choice point" verified against the emitted shape rather than argued from the
count.

### 3.4 POSSESSIVE

One frame for the whole loop instead of one per iteration, via `RX_CUT` against
a mark slot recorded at loop entry — `vm_poss_chain`'s discipline, applied per
ITERATION instead of per copy:

```
L_entry:  RX_SET(mark, w->btn); RX_SET(ctr, 0)
L_trip:   if (stv[ctr] >= NOPT) goto L_next
          PUSH(L_stop)                     ; this iteration cannot run -> leave
          <body>  -> L_step
L_step:   RX_CUT(mark); RX_SET(ctr, stv[ctr] + 1); goto L_trip
L_stop:   RX_CUT(mark); goto L_next
```

The push stays. `vm_poss_chain`'s recorded lesson applies unchanged: a frame at
an iteration serves TWO purposes — resume when the CONTINUATION fails (which
possessification kills) and resume when the BODY fails (this iteration cannot
run, so leave the loop), which stays completely alive. Deleting the push is not
available; cutting at the boundary is.

**The counter here is the same TRAILED slot as everywhere else — RULED, and
the saving this note proposed for it was a MISCOMPILE.**

> **RULED (manager, R25 ASK 3): a uniform trailed counter slot in v1, all
> arms.** The optional-phase-only saving becomes a later measured row if a
> bench number ever asks for it (`vm_slot_rev`'s "three always" precedent).

The withdrawn proposal was that a possessive loop could keep its counter in a
plain local, on `vm_revdet_rep`'s `%s_rv%d_it` precedent, because every frame
inside the loop is cut at the next iteration boundary and so no resume can land
below the loop carrying a stale value. **That argument is true of the OPTIONAL
phase and false of the MANDATORY one** [R25 E5]. `vm_poss_chain` cuts at each
copy boundary (`emit_vm.c:1494`); the mandatory copies have NO cut between them
(`emit_vm.c:2013-2017`), because possessification removes the loop's giveback
and not the body's own need to find its match. So a body-internal frame pushed
during mandatory iteration 1 survives, resumes with an untrailed local reading
`m`, and the loop runs ONE iteration where it must run three —
`(?:a|bc){3}+` mis-matches. The saving was scoped to a phase the note's own
§3.1 had just introduced, and the two sections did not meet.

Recorded rather than deleted because the appealing part is real: on the
optional phase alone the cut argument holds, and it is a genuine trail saving
that a later measured row may take. What it is not is free, and "free" is what
the first draft called it.

**The possessive arm has no trip, no tail and no K** [R25 E6], which is why
§8.5 cell 4's byte-identity sweep is explicitly scoped away from it and why
§8.3's per-quantifier K row has nothing to report for a possessified
quantifier. Giving the arm the same K-unrolled trip/tail would remove both
exceptions at the cost of a second unrolled shape in the emitter; §10.3 ASK 2b.

### 3.5 The COST arm, and the ceiling the endgame cell inherits

`vm_cost_rep` gets a counter arm, and it is written out here because the panel
noted the first draft specified none [R25 E7] — at the exact call site where
the revdet rung's own silent cap already happened (`emit_vm.c:699-718`). An
under-counted frame requirement is a silent cap; an under-counted slot count
makes two live loops share one slot.

Against today's bounded frames arm (`emit_vm.c:800-820`), with
`NOPT = rmax − rmin`:

| | today (replication) | counter-K |
|---|---|---|
| `frames` | `rmin·bf + NOPT·(1 + bf)` | **unchanged** |
| `trail` | `rmax · bt` | `rmax·bt` + `(m>0 ? 1 + ⌈m/K⌉ : 0)` + `(NOPT>0 ? 1 + ⌈NOPT/K⌉ : 0)` |
| `pf` | `1 + bf + body.pf` | **unchanged** |
| `pt` | `bt + body.pt` | **unchanged** |
| `growable` / `unbounded` | | **unchanged** |

The `1 +` on each phase is the ENTRY RESET, which the first draft's arithmetic
dropped [R25 E8]; the worked cell `((a)|ab){0,16}c` at K = 8 is
`65 + 1 + ⌈16/8⌉ = 68`, not 67. That number is the differential's calibration
constant, so being off by one in it is being wrong about the instrument.

`pt` does NOT change, and the reason is worth stating: `pt` is the
per-subject-byte growth used to derive `subject_ceiling`, and the counter's
writes are bounded by the COUNT, which is a property of the pattern. They
belong in `trail`, which is exact for a bounded repeat, and not in the growth
term.

**The consequence the first draft did not draw: counter-K shrinks SIZE, not
FRAMES.** One choice point per iteration is semantics-dictated (§4.1), so the
frame requirement is identical under every K including replication — and for
the endgame cell that is a large number. `((a)|ab){0,4000}c` needs ~8,000
frames; `VM_MAX_AUTO_BT_FRAMES` is 1,024, so the capacity clamps, `fits` is
false, and `vm_ceiling` stamps a `subject_ceiling` of roughly 512 bytes.

**So the endgame cell trades an honest COMPILE-TIME refusal for an honest
RUN-TIME ceiling, and §8.5 must claim the second rather than implying the
first.** The artifact compiles, stamps `subject_ceiling ≈ 512`, matches
correctly below it and returns `RX_ERR_FRAMES` above it. That is D44.1's
designed answer for the residual class and not a defect — but "the pattern the
cap refused now compiles" is a weaker claim than it sounds, and the cell now
says which claim it is making.

**Growable frames, evaluated and declined.** Raising the cap is not available:
`rx_work` is a local under D19's 128 KB thread-stack budget, and 8,000 frames
at 24 bytes is 192 KB — over it by itself. Heap growth would end the
allocation-free property the whole VM is designed around. What DOES remove the
frames is possessification, which needs one frame for the entire loop
(§3.4) — so a possessified `{0,4000}` compiles AND runs at any length. That is
an independent argument for §1.2's possessive arm, reached from the cost model
rather than from the census.

---

## 4. The K axis

### 4.1 The constant

`PCREC_DEFAULT_UNROLL_K = 8` in `src/core/limits.h`, per D47.2 verbatim ("this
is a magic number. put it in a file of constants"), with the limits.h comment
carrying `../eng_brep_design.md` §4.3's two curves and the knee at K ≈ 16, the
reason 8 rather than 16 (the throughput estimate substitutes the frames-rung
star for K = 1 and is labelled an estimate), and the D18 line that the sweep
may move it.

`--unroll=K` is the value parameter D47.3 requires ("a value parameter for K —
deny cannot express it"). `--unroll=1` is the pure counter loop, and
`--unroll=<large>` is replication reached through the counter path, which §8.1
uses.

### 4.2 The CLAMP — RULED OUT of this lane, and re-homed

> **RULED (Frank, 2026-08-16 — decisions.md D47 ADDENDUM, on R25's D1+E1):
> strict `../eng_brep_design.md` §4.5. K stays ONE per-artifact constant in
> v1 (`PCREC_DEFAULT_UNROLL_K`), with no per-quantifier variation of any
> kind.** The clamp — algorithm, probe and residuals — moves whole to the new
> plan row **[ENG-CLAMP]**. This section is what counter-K keeps: the
> refutation that motivated the clamp, and a pointer to where the rest went.

**The refutation stands regardless of the ruling, and the record still needs
it: K = 8 alone does NOTHING for K22.** The repro is a depth-35/40 tower of
`(?:…(?:a){0,2}…){0,2}` and every count in it is 2. With K = 8 the trip guard
skips the loop at every level (§3.2), the tail emits both copies, and the copy
tree the K22 entry asks to stop existing keeps existing at 2 copies per level.
The plan row and the K22 entry both credited counter-K with that fix; **that
claim was false before this ruling and is false after it**, and correcting it
is landing bookkeeping either way (§9).

**What the lane established before the deferral, carried to [ENG-CLAMP] rather
than lost.** Both results are in `probes/clamp_arith.py` and its archived
output, which stay committed here as that row's inherited evidence:

1. **The mechanism is a BOTTOM-UP subtree product, not the ancestors-only
   running product** the note first specified [R25 E1]. `vm_count_slots`'s
   `repl` is top-down, so nothing clamps until level 18, the product parks at
   2^17 = `PCREC_MAX_VM_NODES`, and depths 35/40 still refuse. Under the
   corrected pass — `K = the constant` where the subtree product below is 1,
   `K = 1` otherwise, in one sentence *unroll only where unrolling multiplies
   nothing* — the towers collapse to product **2 at any depth** against a
   limit of 131,072.
2. **The PRODUCT rule is right and the SHAPE rule is not.** "K = 1 if the body
   contains another bounded repeat" over-clamps `(a(b|c)?){0,4000}`, because
   `{0,1}` is a nested `A_REP` that multiplies nothing. This inverts the first
   draft's own recommendation, which offered the shape rule as the cheap
   fallback.

Also carried: the `{1,2}`-tower residual (those levels emit two copies at
K = 1, so a depth-20 tower still refuses; collapsing them needs the mandatory
and optional phases MERGED into one loop with a runtime `ctr >= m` test).

**Why the deferral is clean, which is the part worth understanding rather than
just recording.** Plain counter-K already serves every motivating shape —
single-level large counts, and realistic nested shapes whose counts exceed K
engage the loop per level with no clamp at all. The clamp's sole rescued
population is degenerate SMALL-COUNT towers, which D22 scopes to fail
honestly, and K22's interim guard already does that in 0.12 s. And adding the
clamp later moves patterns only from refused to compiled — the safe direction
— so nothing shipped changes out from under anyone.

**What this costs counter-K: one acceptance cell and nothing else.** §8.5
cell 2 (the towers compile) is WITHDRAWN; the tower sabotage row is dropped;
`tests/vm/run_vm_tests.sh`'s K22 block keeps asserting refusal and needs no
rewrite. The counter, both phases, the cost arm, the observability surface and
the size win on flat bounded repeats are untouched — which §11 stated as a
contingency before the ruling and the panel verified.

### 4.3 Where K is DECIDED, and the three-call-sites hazard

`vm_cost_rep`, `vm_count_slots` and `vm_rep` must agree about K exactly as they
must agree about the rung; `emit_vm.c`'s own header comment names that
agreement as a standing hazard. So K is a VERDICT FIELD on the node —
`Ast.unroll_k`, 0 meaning "not this rung" — set by a pass and read three
times, which is `Ast.possessive` and `Ast.revbody`'s precedent exactly and the
"one field is both the verdict and the artifact" rule `rungselect_design.md`
§1.2 states.

The pass is `src/opt/counterk.c`, driven from `src/opt/select_engine.c` beside
`run_possessify` and `run_revdet`, gated on `fit->chosen == ENGM_VM` and on
`PCREC_NO_COUNTER` — so `-fno-counter` is the pass not running, `unroll_k`
stays 0, and the emitter falls through to replication with no emitter-side
check at all. Same three-point plumbing as the two flags before it.

**Under the F-1 ruling the pass is trivial**, and saying so is worth a line
because the first draft's version was not: with K a single per-artifact
constant, `Ast.unroll_k` is set to that constant for every bounded `A_REP` the
rung takes and to 0 otherwise. There is no traversal computing anything, no
subtree quantity, and no conservatism to disclose — all of that moved to
[ENG-CLAMP] with §4.2. The field still exists, and still exists for the reason
that survives the ruling: three call sites must agree, and one field they all
read is how they cannot drift.

### 4.4 The bench sweep

`../eng_brep_design.md` §4.4's axes stand, with two additions this note owes:

- **K = 1 and K = 8 must be swept against a REAL counter loop**, because §4.3's
  throughput table substitutes the frames-rung star for K = 1 and the star
  differs from a counter loop by a counter write, a compare, and the ABSENCE of
  an empty-iteration guard — §8 item 1's own disclosure. The trail entry per
  trip is the term the estimate structurally could not see.
- **The three subject regimes**, of which the estimate measured only the first:
  loop satisfied at its maximum; satisfied well below it; and FAILING after
  maximal consumption, where backtracking actually runs and where K should
  matter most.

**PER-BODY-KIND curves, not one aggregate number.** The sweep records
alternation and group-with-capture bodies as SEPARATE series. The reason is
counter-K's own: K is one dial for all bodies (F-1), the sweep is what picks
its value, and a knee that sits in a different place for a two-branch
alternation than for a capture-bearing body would be averaged into
invisibility by a single curve. A dial chosen from an aggregate over shapes
that disagree is chosen from a number describing none of them.

**One finding already, from building the harness rather than from running it:
a single-class body is NOT IN THIS RUNG'S POPULATION AT ALL.** `([a-c]){0,N}c`
stamps `VM_RUNGS 0x1` — the cursor rung — at every N, because a bounded single
class has one way to match and rung-select takes it long before counter-K is a
candidate. The harness reports that body kind as EXCLUDED, with the command to
verify it, rather than substituting some other body and silently measuring
another rung. Two series, then, not three, and the missing one is a fact about
the ladder rather than a gap in the sweep.

**The three subject regimes and a real throughput driver** [R25 C2], since stub
columns are not a sweep.

The harness runs end to end TODAY with the K column collapsed to the shipped
strategy; only the K axis waits on `--unroll`. It is a measurement, not a
gate: D18 says the dial must earn its value, and the value that ships is
whatever the sweep says.

---

## 5. Termination, and the guard that must NOT be added

E-2's ruling is load-bearing and unchanged: **bounded repeats take NO
empty-iteration guard**, and `../eng_brep_design.md` §6 is this note's input
rather than something to re-derive. What counter-K owes is the argument at the
new shape.

STRUCTURAL. `L_trip` is reached only from `L_entry` (which sets `ctr = 0`) and
from `L_step` (which sets `ctr + K`), the guard is `ctr + K > NOPT`, so the
number of trips is at most `ceil(NOPT/K)` and the number of body executions at
most `NOPT` — **whatever the body consumes, including nothing.** The bound is
on the COUNTER, not on progress through the subject, which is exactly the
difference from the unbounded star, where no counter exists and subject
progress is the only available bound.

The backtracking direction terminates from the other side: each frame belongs
to one copy at one counter value, the fail label pops monotonically, and the
counter is restored from the trail on unwind, so no frame can be re-entered at
the same (copy, counter) pair twice.

**And the behaviour is identical to replication, not merely terminating.** An
empty iteration under replication proceeds to the next copy; under counter-K it
increments the counter and returns to the trip guard. Same iteration count,
same choice points, same order. §8's oracle sweep keeps
`../eng_brep_design.md` §6's ten-pattern family as a dense cell, and the SLOTS
section of `--emit-ir` remains the check that no guard slot appeared: adding
the guard "for safety" is a semantic change, it is what E-2 measured wrong on
60 of 225,240 pairs, and the counter makes it unnecessary.

---

## 6. Nesting, and what happens to the K22 interim guard

**Counters compose.** Each counter-rung quantifier owns one slot; an inner
loop's entry resets its own counter (a trailed write), and an outer backtrack
rewinds both. Nothing is shared and nothing needs a stack, which is the whole
reason the counter is a slot rather than a local.

The consequence that matters is on `vm_count_slots`, not on the emitted code.
Today that pre-pass walks the body once per copy (`for i < copies:
vm_count_slots(a->l, total)`) — the Θ(2^d) walk that IS K22 — and under
counter-K it walks `c(m,K) + c(NOPT,K)` times, bounded by `2K−1` per phase.
For a quantifier whose count EXCEEDS K that is a large reduction, and for one
below K it is exactly today's walk, because below K the emitter is today's
emitter.

**Nesting is where that distinction bites, and the F-1 ruling decides who owns
it.** A tower of counts ABOVE K collapses per level with no clamp at all — the
loop engages at every level and the walk is linear in depth. A tower of counts
BELOW K replicates at every level exactly as today, so its product is
unchanged and it still refuses. That second population is the clamp's, and it
is now [ENG-CLAMP]'s (§4.2).

**The K22 interim product guard STAYS, unchanged, and is now the whole
answer for small-count towers.** It keeps its value and its safety argument
(the product is a lower bound on the emitted node count, so it can only move a
refusal earlier, never widen one). `docs/dev/known_issues.md` K22 is CLOSED by
the same ruling: its hang half was fixed by that guard, and its
compile-these-shapes half is re-homed as [ENG-CLAMP]'s charter rather than
standing as an open bug.

---

## 7. The step charge — TWO proposals refuted, and the redesign

**This section was written as a cost estimate for the E-5-shaped entry charge
and turned into a refutation of it.** The measurement is
`probes/step_charge.sh`; every number in §7.2 and §7.4 is MEASURED from one run
of it, and the probe counts each quantity at its REAL site in the emitted
artifact rather than at a proxy — `--emit-ir`'s RUNGS rows name the
exact label `vm_rung_mark(v, entry, ...)` was called with, which is the label
an entry charge would sit at, and `rx_fail:` is the one charge site that exists
today.

**A PROCESS LESSON, recorded at the verification critic's suggestion because
it has now cost three rounds: READ EVERY COLUMN OF A CONTROL ROW AGAINST THE
RULE, not only the column the control was written to supply.** Finding 26's
refuting number was sitting in this note's own published control row — the same
50,005,000 appearing under `steps` and under `scan` at once — and nobody,
including the author who put it there, read the two columns against each other.
The three prior instances all have the same shape: R24's lazy probe, R25 E2's
sabotage witnesses, and round 1's cursor-only shape, each an instrument that
could not see the case its rule turned on.

### 7.1 The debt as it was recorded

The plan row and `rungselect_design.md` §5 item 8 carry it: shapes that perform
real work and charge no steps, because a step is a backtrack resumption counted
at exactly one place and none of them resumes — possessified loops (measured at
the possessify landing as 0.033 / 0.581 / 2.297 s at 10 / 50 / 100 KB and
228.5 s at 1 MB), the revdet forward scan, the revdet backward walk, and now
counter-K's own possessive arm. The fix of record, in all three documents, is
"an E-5-shaped one-step-per-loop-ENTRY charge".

### 7.2 REFUTED: entries and steps are the same number

MEASURED, `([a-z]+)9` against a subject of `n` bytes of `a` under
`--engine=vm`, which is the possessify lane's own shape:

| n | seconds | steps today | entries an entry charge would add | `-fno-possessify` steps |
|---|---|---|---|---|
| 10,000 | 0.023 | 10,001 | **10,001** | 50,015,001 (0.404 s) |
| 50,000 | 0.536 | 50,001 | **50,001** | 1,250,075,001 (9.320 s) |
| 100,000 | 2.121 | 100,001 | **100,001** | 5,000,150,001 (37.875 s) |

Three things fall out, and the first two were not known when §7 was written.

**The loop does not charge NOTHING.** An unanchored failing search already
charges one step per start position, on every rung, possessified or not,
because each attempt's final failure goes through the fail label. So the defect
is not the one the plan row describes. **The defect is that the charge is
LINEAR while the work is QUADRATIC**, and an entry charge is also linear.

**So the entry charge moves the crossover by a factor of two.** Against the
`1,000,000` default budget: today the possessified build gives up at
n = 1,000,000 bytes, by which point it has done ~5 × 10¹¹ byte-operations; with
an entry charge added it gives up at n = 500,000, at ~1.25 × 10¹¹. The
`-fno-possessify` control shows where the number needs to land — its steps are
n²/2, so it gives up at n ≈ 1,414. The gap is three orders of magnitude and the
proposed fix closes half of one.

**The `q·n` cost model in the first draft was also wrong.** MEASURED: at q = 1,
2 and 4 (`([a-z]+)9`, `([a-z]+)-([0-9]+)9`,
`([a-z]+)-([0-9]+)-([a-z]+)-([0-9]+)9`) the entry count is IDENTICAL — 1,001 /
100,001 / 1,000,001 at 1 KB / 100 KB / 1 MB for all three. A quantifier the
attempt never REACHES is never entered, so entries scale with the quantifiers
actually run, not with the pattern's quantifier count.

[R25 23] The first draft went on to generalise this to "at most a doubling,
never q-fold". **That over-claims from this population**: the fill byte here
is rejected by the FIRST quantifier, so quantifier 2 is never reached in any
row, and nothing was measured about a subject that reaches several. The
careful sentence above is what the numbers support; the general one is
withdrawn.

### 7.3 REFUTED AGAIN: the replacement's predicate was vacuous

> The first replacement charged `iterations >> SHIFT` at the exit of loops
> that "push no per-iteration resume frame". **R25 finding 17 (BLOCKER)
> refuted it, and the refutation is sharper than the first one.**

The predicate keyed on PUSHES; the justification keyed on POPS THROUGH THE
FAIL LABEL. Those coincide only when every pushed frame is eventually popped
there — and `RX_CUT` truncates `w->btn` with no charge at all
(`emit_vm.c:2826-2828`). So a loop that pushes a frame per iteration and then
CUTS it is excluded by the predicate while charging nothing in fact. Three
shapes do exactly that: the revdet forward scan, `vm_poss_chain`, and
**counter-K's own §3.4 possessive arm**.

**The strategy-invariance §7.3 advertised was therefore vacuous**: under
`-fno-counter` a possessified bounded repeat is `vm_poss_chain` and under
counter-K it is the counted possessive loop, and BOTH sit in the excluded
class. The two differential sides agreed because neither was charged.

**And round 1's probe structurally could not have seen it.** Its single shape
`([a-z]+)9` is the possessified CURSOR rung — the one genuinely frameless
member of the class. The boundary the rule turns on was invisible to the
instrument that priced the rule, which is the same failure as R24's
lazy-quantifier probe and R25 E2's sabotage witnesses, three times in three
rounds.

### 7.4 The redesign: charge what the fail label does not see

The charged class is not "loops without frames". It is **per-iteration work the
fail label NEVER SEES** — and the second half of that sentence is the part the
first redesign got wrong [R25 26].

| form | charged? | site | the count, exactly |
|---|---|---|---|
| pushed, then CUT | **yes** | every cut | `w->btn − stv[mark]` — the frames being discarded |
| never pushed, no retreat frame | **yes** | scan completion | the scan's iteration count |
| scanned, then RETREATED one stride per pop | **no** | — | already charged 1:1 by the fail label |

**The third row is the correction, and its refuting number was sitting in this
probe's own CONTROL column.** The non-possessified cursor rung scans forward
and then retreats one stride per backtrack (`emit_vm.c:1400-1404`), so its
iterations pop through the fail label 1:1 and are charged in full today. The
first redesign's "never pushed" predicate captured it anyway, which would
double-bill the triangular quantity — and the `-fno-possessify` control row
showed **50,005,000 under `steps` and 50,005,000 under `scan` at the same
time**, in a table I had already published. Reading a control row only for the
column it was written for is how that survived; §7's process lesson now says
so.

The corrected exclusion is the same reasoning the MIXED row already carried: a
loop whose frames reach the fail label needs nothing added.

**MEASURED** (`probes/step_charge.sh`, archived `step_charge.txt`), with the
scan column now SPLIT so the distinction is visible rather than assumed:

| shape | path | n | steps charged | CUT-discarded | scan frameless | scan retreat | UNCHARGED |
|---|---|---|---|---|---|---|---|
| `((a)\|b){0,4}d` possessified frames | `--engine=vm -fno-revdet` | 10,000 | 10,009 | **79,988** | 0 | 0 | 79,988 |
| `((a)\|b){0,4}d` revdet | `--engine=vm` | 10,000 | 10,009 | **79,988** | 0 | 0 | 79,988 |
| `([a-z]+)9` possessified cursor | `--engine=vm` | 10,000 | 10,001 | 0 | **50,005,000** | 0 | 50,005,000 |
| `([a-z]+)9` NON-possessified cursor | `--engine=vm -fno-possessify` | 10,000 | 50,015,001 | 0 | 0 | 50,005,000 | **0** |
| `(a(b\|c)?){0,4}d` mixed | `--engine=vm -fno-revdet` | 10,000 | 129,987 | 0 | 0 | 0 | **0** |

Four things read straight off it. The push-and-cut shapes leave **eight times
more work uncharged than charged**. The possessified cursor leaves the
triangular quantity uncharged. **The non-possessified cursor leaves NOTHING
uncharged** — the row that refutes the first redesign and validates this one.
And the mixed row is the second non-vacuity control: a shape whose frames
really do reach the fail label gains nothing from this design either.

**The calibration identity survives the correction, exactly.** The control
charges 50,015,001 steps; the possessified build charges 10,001 and leaves
50,005,000 uncharged; 50,005,000 + 10,001 = 50,015,001 at all three measured
sizes. So charging frameless scans restores precisely what possessification
removed — and now does so without charging anything twice.

#### The unit — RULED: the work gets its OWN counter, so nothing is scaled and nothing is divided

**RULED — settlement 4** (`../../dev/decisions.md` D47 SECOND ADDENDUM,
2026-08-17). The charge does not land in the step budget at all. It lands in a
SEPARATE bound with its own `rx_info` field and its own `RX_ERR_*` code, and
that single fact deletes this subsection's entire scaling apparatus:

> **The new bound counts WORK UNITS: each piece of otherwise-uncharged work
> (one discarded frame at a cut, one frameless scan iteration) costs 1, and
> nothing else is counted in it. The step budget is untouched — a step is
> still one backtrack resumption, counted at `rx_fail:`, with its own default
> and its own `RX_ERR_STEPS`.**

There is no `PCREC_STEP_SCALE`. Each site is one subtraction against the new
counter; nothing is multiplied into an existing quantity and nothing is
divided out of one. The three consequences the ruling names: today's behaviour
is preserved EXACTLY for patterns that only backtrack (their step budget is
bit-for-bit what it is now), every committed step-budget pin stays true
without inspection, and the refusal names WHICH kind of work blew up.

**The analysis that got here is kept below rather than erased**, because two
of its findings survive the ruling — finding 18's objection is what forced the
no-division property the new counter still has, and finding 29's measurement
is now the input to the one question the ruling deliberately did not answer.

*Superseded, recorded:* the pre-ruling proposal read "a backtrack resumption
costs `PCREC_STEP_SCALE` units; each piece of otherwise-uncharged work costs
1; the default budget is `VM_DEFAULT_STEP_BUDGET × PCREC_STEP_SCALE`". It
answered R25 finding 18 — a per-exit `>> SHIFT` truncates, so a loop entered
10⁶ times at 900 iterations charges zero forever — by refusing to divide at
all. **The no-division property is retained; the shared counter that made a
scale factor necessary is not.**

**`PCREC_STEP_SCALE` WAS A WEIGHT, NOT A WORK RATIO, and the first draft
dressed a choice as physics** [R25 29]. The weight is gone with the shared
counter, but the MEASUREMENT behind the finding is not, and it is now the
evidence for the new bound's DEFAULT VALUE. The archive's own seconds column
prices the two quantities against each other, and the numbers were already in
rows this note quotes:

| n | scan iteration | backtrack resumption | measured ratio |
|---|---|---|---|
| 10,000 | 0.440 ns | 6.959 ns | **15.8** |
| 50,000 | 0.415 ns | 7.068 ns | **17.0** |
| 100,000 | 0.425 ns | 6.992 ns | **16.4** |

(Each row is three subtractions against the `-fno-possessify` control: the
control performs the same scan iterations plus ~n²/2 extra resumptions, so the
time difference divided by the resumption difference prices a resumption, and
the possessified row's own time divided by its scan count prices an iteration.)

**A resumption costs about 16 scan iterations of real work.** Under the shared
counter that priced a `PCREC_STEP_SCALE` of 1024 as an overweight of roughly
64× — chosen to satisfy two BUDGET goals (keep the default's 10⁶ resumptions
meaning what they mean today, and place the linear-match boundary at ~1 GB)
rather than to model relative cost. **Under the ruling the same number does a
different job**: with a separate counter there is nothing to weight, so 16:1 is
no longer a factor anyone applies — it is the exchange rate that tells you what
a candidate DEFAULT for the new bound is worth in resumption-equivalents.

**What each candidate default buys.** The quadratic charges n²/2 units, so the
give-up point moves with the default:

| | default ≈ 10⁹ units | default ≈ 1.6×10⁷ units |
|---|---|---|
| chosen to | put the linear-match boundary at ~1 GB | be commensurate with a resumption at the measured 16:1 |
| the possessify quadratic fires at | **n ≈ 45,000** (~1 s of work) | **n ≈ 5,700** (~0.02 s) |
| a legitimate 1 GB single-pass match | ~10⁹ units — **at the boundary** | ~10⁹ units — **62× OVER** |
| `-fno-possessify` control, n = 10,000 | ~0 units — **the new bound never sees it**; it fires on the STEP budget exactly as today (50,015,001 resumptions against a 10⁶ default) | identical: ~0 units, fires on the step budget |

**The control row is the one that changed shape under the ruling**, and the
pre-ruling table got it wrong in a way worth recording. Under the shared
counter it read 5.1×10¹⁰ / 8.0×10⁸ — the resumption count multiplied by the
scale — which made the control look like it was being caught by the new rule.
It is not: the non-possessified cursor rung retreats one stride per pop, so
§7.4's third row excludes it entirely and it contributes essentially nothing
to the work bound. It fires today, it fires after, and it fires on the OTHER
counter. That is finding 26's exclusion showing up in the arithmetic, and it
is the cleanest illustration of what settlement 4 buys: two populations, two
counters, neither borrowing the other's number.

Both defaults catch the pathology, and under settlement 4 both preserve
today's behaviour for patterns that only backtrack — that is now true by
construction, not by arithmetic, since the step budget is a different counter.
They differ on exactly one thing: **how much ordinary linear matching the new
bound tolerates.** ~10⁹ buys ~1 GB and catches the quadratic after about a
second of work; ~1.6×10⁷ is commensurate with a resumption's real cost and
refuses ordinary linear matching above roughly 16 MB. That is the whole
question the ruling left open, and §10.5 carries it to Frank as the one-liner
it owes him.

**THE UNIT, in one line** [R25 27 — EVAPORATED by the ruling, per the D47
SECOND ADDENDUM's own text]: the new counter's unit is one piece of
otherwise-uncharged work, and `--step-budget=N`, `rx_info.step_budget`, the
frozen int64 ABI field (D44.5) and both committed pins (`run_vm_tests.sh:154`'s
stamp assertion, `run_gen_timeout_tests.sh:250`'s completion-sized budget) are
not merely preserved but UNTOUCHED — no code path reads or writes them
differently. The two implementation caveats the scaling proposal owed die with
it (there is no multiply to clamp and no sentinel to avoid scaling). What
replaces them is a smaller obligation the new bound inherits from its sibling:
it needs **its own sentinel and its own gating**, since `w->budget` exists only
under `has_budget` (`emit_vm.c:2793`) and `tests/vm/run_vm_tests.sh:147-157`
pins `--fno-step-budget` emitting NO counter. §10.5 proposes riding that one
gate in v1, which keeps the pin true as written.

#### THE METER'S PROPERTY: its output is predictable from the emitted structure

Stated here as a PROPERTY of the mechanism rather than as three probe results,
because it is the property downstream work depends on and the three results are
only its evidence.

> **For every charged class, the number of work units a shape consumes is
> derivable from the emitted code by counting sites — not merely bounded,
> not merely monotone, but EXACT.**

The evidence, three classes measured by two instruments that share no code
(`step_charge.sh` counts by sed-instrumenting a build that charges nothing;
`work_charge.sh` bisects the budget at which the real charging build gives up):

| class | derivation | predicted | measured |
|---|---|---|---|
| frameless scan | one unit per scan iteration; an unanchored search over n bytes runs n(n+1)/2 | 500,500 / 50,005,000 | **exact, both** |
| cut | frames discarded per cut, summed | — (bisected first) | **79,988, matching the instrumented count to the unit** |
| possessive cut | 2 frames per committed iteration × iterations, less a tail shortfall | `q(2n − q + 1)` | **exact, 4 cells, 3 out of sample** |

**"Structural, not fitted" has a bar, and the third class is where it was
actually met.** A leading coefficient can be fitted to any straight line; what
cannot be fitted after the fact is a term derived from the emission and then
found to reproduce measured constants it was not tuned against. The tail
shortfall `q(q−1)` — derived as `2·Σ(q−k)` from "the last q−1 start positions
cannot run q iterations" — predicts **132, 56 and 240** at q = 12, 8 and 16, and
those are the three constants the measurement independently produced. That is
the check that separates a law from a curve.

**Why the property matters more than the numbers.** Two consumers need it.
[M4.6a] calibrates this bound's default against real corpora rather than three
probe shapes, and a meter whose output can only be discovered by running it
gives a calibration no way to reason about coverage. And a user who hits
`RX_ERR_WORK` deserves an explanation better than "it did too much work" — a
bound whose consumption is derivable from the pattern's own emitted shape can
say WHICH construct spent it. Neither is possible if the meter is merely
correct.

**The honest limit**: the property is established on three classes over the
shapes measured, and the stride residual below is exactly a place it is NOT yet
established — a wide-stride iteration's cost is charged as 1 and no measurement
here says whether that is the right unit.

#### The sites, and what they cost — stated because the cost is real

- **There are TWO emission spellings of a cut**, not one, and this probe found
  the second the hard way: `RX_CUT` is the macro, and the REVDET rung cuts by
  assigning `w->btn` from its own per-loop local. An implementation that
  charges only the macro leaves revdet entirely uncharged, and the first
  version of the probe reported a confident 0 for revdet before the second
  anchor was added.
- **The cursor rung's site is AFTER the scan loop and BEFORE the `rmin`
  test** — the scan has completed and `pos` is still the loop's entry, so
  `rx_cur − pos` is the iteration count; after the test the value is consumed.
  This is where the probe instruments it, so the measured column and the
  proposed site are the same place.
- **The BACKWARD WALK shares the second class's SITE SHAPE, not its exposure
  profile** [R25 19, CLOSED, with the critic's own reason refuted]. It needs
  its own COUNTER and that is all: the "three exits" are three entry edges into ONE convergent
  label (`wendl`, reached once per invocation), so the SITE is free. What the
  walk genuinely lacks is a step count — it counts GROUPS WITNESSED, not steps.
  It pushes NOTHING (`rungselect_design.md` §2.4 — reverse
  one-unambiguity lets it dispatch on the next byte), so there is no cut to
  hang a charge on. **DISCLOSED: this probe does not measure the walk**; its
  scan anchor is the cursor rung's span loop. That is the largest unmeasured
  quantity in this section.

  **And its counter is not free, unlike the other two sites.** The cut and the
  cursor scan both read a count that already exists (`w->btn − stv[mark]`;
  `rx_cur − pos`); the walk has no such value, so charging it means an
  increment in the walk's own inner loop — a real per-iteration cost in what
  `rungselect_design.md` calls the rung's hottest loop. **BELIEVED negligible
  against the walk's existing per-step work (a byte dispatch and a bounds
  test) and UNMEASURED**; the first draft of this bullet asserted the size in
  both directions with no number behind either, which is worse than admitting
  it. Bounding it belongs with the implementation.

  **And the walk does not belong in the same sentence as the frameless scans,
  which this bullet's own heading obscures.** The cursor scan's exposure is an
  uncharged LINEAR term. The walk's is a PRODUCT — (charged retreats) × (walk
  steps) — and its OUTER factor is ALREADY CHARGED, so the budget is not blind
  to the walk at all; it under-counts it by the inner factor. That is a
  materially smaller exposure than the scan's, and it should be argued on its
  own terms rather than inherited from a class it merely shares a site shape
  with.
- **`w->budget` exists only under `has_budget`** (`emit_vm.c:2793`), so the
  new sites must be `has_budget`-gated exactly like the fail label's, and
  `tests/vm/run_vm_tests.sh:147-157` pins `--fno-step-budget` emitting NO
  counter — it joins §9's survey with E11's step-budget sites.
- **The subtraction is on unsigned values** (`w->btn` is `unsigned`,
  `stv[]` is `ptrdiff_t`); the cast order must be pinned or a negative
  intermediate wraps.

#### Test, or only decrement — the honest trade [R25 20]

The emitter's stated one-charge-site invariant (`emit_vm.c:3028-3034`) does
not survive this either way; what is left to choose is whether the new sites
merely DECREMENT or also TEST and return.

**Proposed: they test.** An untested decrement means a loop that SUCCEEDS can
overrun the budget by orders of magnitude and still return a match, which is
the DD-2 failure mode the budget exists to prevent — a budget consulted only
where it was already consulted is not a budget. The costs, stated rather than
discovered later: a give-up can now return from a rung's exit and from inside
a loop body, so `has_budget` must be threaded to three emission sites, the
invariant comment must be rewritten rather than left lying, and the
implementer should expect `-Wmaybe-uninitialized` on the new return paths —
the revdet rung hit exactly that on four corpus patterns and the precedent is
recorded at `emit_vm.c:1743-1748`.

**Under the ruling the returned value is the NEW code, not `R_STEPS`**
(`../../dev/decisions.md` D47 SECOND ADDENDUM). Mechanically this costs one
more internal sentinel beside `RX_INTERNAL_STEPS` and one more arm in the
search wrapper's translation (`../backtracking_vm/engine_m4.md` §4.4's
`if (r == RX_INTERNAL_STEPS) return RX_ERR_STEPS;`) — and it BUYS the thing
the ruling was taken for: a caller that hits the new bound is told the forward
work blew up, not that it ran out of backtracks. §10.5 proposes the spellings.

### 7.5 Who pays, and who benefits — they are not the same population

> **RULED — SETTLEMENT 4** (`../../dev/decisions.md` D47 SECOND ADDENDUM,
> 2026-08-17). The forward work gets its OWN bound beside frames and trail:
> its own `rx_info` field, its own `RX_ERR_*` code. Frank's stated ground is
> that the meter must see the FULL work; settlements 2 and 3 are REJECTED on
> exactly that ground, and 4 was taken over 1 as recommended. **The DEFAULT
> VALUE is deliberately NOT ruled** and returns to Frank as an explicit
> one-liner at implementation (§10.5). This subsection is kept as written
> below — the settlement analysis is what the ruling was taken on, and
> erasing it would leave the ruling unexplained.

**The COST is universal and the BENEFIT is diagnostic-path-only** [R25 24],
and the note owes that plainly. MEASURED on the DEFAULT path: `([a-z]+)9`
matching inside a 100 KB subject performs **100,000 frameless scan iterations**
— today uncharged, and under §7.4 exactly 100,000 units. That is one unit per
subject byte, so a single-pass match over ~1 GB reaches a ~10⁹ bound:
**at the boundary, on the shipped path, for a completely ordinary linear
match.** Under the ruling this cost is charged against the NEW bound rather
than the step budget, so what it puts at risk is the new bound's default and
nothing that exists today.

The ~1 GB figure is CORRECTED in two senses. Under the first redesign's
predicate it would have been roughly half, because the non-possessified cursor
rung was double-billed [R25 26]; excluding it restores both the number and the
"today preserved exactly" claim for the most common quantifier shape, which the
first rule quietly broke.

**And it is a figure the DEFAULT places, not one the work implies** [R25 29].
At a default near 10⁹ a 1 GB linear match sits at the boundary; at the value
commensurate with the MEASURED work ratio of ~16 the same match is **62×
over**, and the bound would refuse ordinary linear matching above roughly
16 MB (§7.4's table). Frank is choosing between those two columns — the ruling
moved that choice from a scale factor onto a default, and did not make it. The
note must not present the more comfortable column as though the measurement
produced it.

The benefit, meanwhile, is only reachable where the prefilter is off:

| n | default path | `--engine=vm` |
|---|---|---|
| 10,000 | 0.000 s, 0 steps, 0 uncharged | 0.022 s, 50,005,000 uncharged |
| 100,000 | 0.000 s, 0 steps, 0 uncharged | 2.126 s, 5.0×10⁹ uncharged |
| 1,000,000 | 0.003 s, 0 steps, 0 uncharged | >120 s (~213 s extrapolated; the possessify lane measured 228.5 s) |

So this is a TRADE, not a free repair: the meter stops being blind to the four
shapes, and in exchange it acquires a subject-length sensitivity it does not
have today. **Four settlements were laid out; the ruling took 4.**

1. **NOT TAKEN (the lane's fallback).** Accept and re-derive the step budget's
   default from `PCREC_STEP_SCALE`, with the measurement recorded (D12's
   posture; the current default is a bring-up placeholder M4.6 calibrates
   anyway). Keeps one budget and one failure mode — and pays for that with a
   step budget whose meaning changes under every existing pin.
2. **REJECTED** (D47 SECOND ADDENDUM: the meter must see the FULL work).
   Charge only where the prefilter is off. The exposure is exactly the
   `--engine=vm` path, so this costs nothing anyone runs in production — at the
   price of a budget whose meaning depends on engine selection, which is its
   own dishonesty.
3. **REJECTED** (same ground). Do nothing, and record the four shapes as a
   permanent disclosed limit of DD-2, on the grounds that a diagnostic path
   taking 200 s where it should take 1 s costs lane authors and nobody else.
4. **RULED** (`../../dev/decisions.md` D47 SECOND ADDENDUM, 2026-08-17).
   **Give the uncharged work its OWN bound** [R25 28] — a third capacity beside
   frames and trail, its own `rx_info` field, its own `RX_ERR_*` code. This is
   DD-2's own "different failures, different diagnoses" argument applied once
   more, and it **dominates 2 and 3**: every existing step-budget pin stays
   untouched because the step budget stops changing meaning; there is no
   engine-dependent dishonesty; and §7.4's whole unit question (finding 27,
   including the frozen `rx_info.step_budget` field) evaporates, because
   nothing is being scaled into an existing counter. Its cost is a new ABI
   field and a new error code — a real surface addition, on a struct D44.5
   called final.

   **But it does NOT escape the weight question — it relocates it** [R25 29].
   A separate bound has no scale factor, so nothing is over- or
   under-weighted; what it has instead is a DEFAULT VALUE, and choosing that
   default is the same trade wearing different clothes. A default near 10⁹
   uncharged units puts the ordinary-linear-match boundary at ~1 GB and
   catches the possessify quadratic at n ≈ 45,000; a default near 1.6×10⁷ —
   the value the measured ~16:1 work ratio implies if the new bound is meant
   to be commensurate with a resumption — catches it at n ≈ 5,700 and refuses
   ordinary matching above ~16 MB. So settlement 4 removes the dishonesty of
   calling a weight a work ratio, and removes the frozen-field problem, and
   leaves Frank the identical judgement about how much linear matching a
   budget should tolerate. That judgement is the one thing none of the four
   settlements can make go away, and the note should not imply otherwise.
   **The ruling confirms this reading explicitly** — it takes the mechanism
   and holds the number back, which is exactly the split this paragraph
   predicted. §10.5 carries the number.

The lane's recommendation was **4**, with 1 as the fallback if the ABI addition
proved unwelcome — and the ABI cost turned out not to be the obstacle it was
priced as, because pcrec is pre-release (the D47 SECOND ADDENDUM's rider: a
"final" label on a pre-release surface reads as "stable absent a reason").
The recommendation was about MECHANISM only; every settlement left the same
number to pick, and picking it is still owed. Settlement 4 was not the lane's
idea — it came from the verification pass, and it is better than what the lane
proposed, which is worth recording as a fact about where the good option came
from.

## 8. Validation

### 8.1 Primary: the pcrec-vs-pcrec differential (requirement 1)

`../eng_brep_design.md` §5.1's instrument, one axis over from
`tests/rungselect/run_rungdiff.sh`, reusing `tests/possessify/possdiff_driver.c`
through the same `-DDIFF_A_LABEL`/`-DDIFF_B_LABEL` seam both earlier rungs
reused. Ground truth is `-fno-counter` (replication, what ships today);
subject side is the default build. Compared on span, EVERY capture slot, and
the failure surface.

**Two corrections this note owes to §5.1's stated expectations**, both found by
working the cost model rather than at a panel:

- **§5.1 item 4 asks for the stamps to AGREE. They must not, and requiring it
  would be wrong.** Frames are unchanged — one per iteration, both builds, so
  `frame_capacity` and RX_ERR_FRAMES align exactly. TRAIL is not: the counter
  build writes `1 + ⌈NOPT/K⌉` extra entries per phase (§3.5), so its honest
  `cost.trail` is larger and its stamped ceiling correspondingly tighter. The
  correct check is not equality but HONESTY per artifact — the ceiling-floor
  shape `tests/vm/run_vm_tests.sh` already uses (run at the stamped ceiling,
  confirm no give-up). MEASURED baseline: `((a)|ab){0,16}c` stamps 33 resume
  frames and 65 trail entries today; at K = 8 the counter build's frames stay
  33 and its trail becomes **68** — the entry reset included, per E8.
- **§5.1 item 3's "at the same iteration count" holds for FRAMES exhaustion and
  not for TRAIL exhaustion**, for the same reason.
- **And that distinction is NOT OBSERVABLE from outside as the emitter stands**
  [R25 E9], which the first draft's "compare frames exactly, treat trail as a
  quantified delta" quietly assumed away. Both overflows return the SAME
  sentinel (`emit_vm.c:2807-2808`) and `--backtrack-frames=` sets BOTH
  capacities from one number (`emit_vm.c:2633-2634`), so a differential cannot
  tell which array a give-up came from and cannot provision one without the
  other. Two ways out, and the lane proposes the first:
  1. **A distinct trail sentinel.** `rx_search`'s negative space is reserved
     for engine give-up conditions and has room (D42.3), so an `RX_ERR_TRAIL`
     beside `RX_ERR_FRAMES` costs one enum value and makes the two failure
     modes separately assertable — which the differential needs and which is
     also better diagnosis for a user who hits one.
  2. **Over-provision instead.** The differential forces a large capacity so
     the trail cannot be the binding array, and compares frame exhaustion
     only — cheap, and it gives up on ever checking the trail bound.
  Option 1 touches the emitted error surface, so it is named in §10 as an ask
  rather than assumed.

**Named cells the differential must carry**, each because something already
measured lives there:

**Every cell below obeys §8.4's selection rule** — `--unroll=1` or `NOPT > K`,
with the `COUNTER` bit asserted from the artifact — because a cell that does
not select the strategy tests the rung below it under this rung's name.

| cell | why |
|---|---|
| `(?:ab\|a){0,2}?b` on `"abab"` at `--unroll=1` | §3.3: the nested-vs-chained preference defect, already measured in `vm_opt_chain` and `nfa.c` |
| `((a)\|ab){0,N}c` | the endgame body — declines possessify AND revdet (MEASURED: `VM_RUNGS 0x2`, `VM_STRATS 0x2`) |
| `((ab)\|b){0,N}b` | reverse-ambiguous, `rungselect_design.md` §5 residual 1, also `0x2`/`0x2` |
| `X{m,n}` with `m > 0`, and `m == n` (`NOPT = 0`) | §3.1's mandatory-phase loop, and §2.3's emits-nothing carve-out |
| `N = K−1, K, K+1` and `N ≡ 0, 1, K−1 (mod K)` | §3.2's residue arithmetic and E3's strict `K > NOPT` boundary — the off-by-one's home |
| a revdet or cursor loop NESTED inside a counter loop at `NOPT > K` | E16: the one place trip-to-trip local sharing could leak, paired with sabotage S57 |
| a counter loop nested inside a counter loop | §4.2's clamp in its normal (non-tower) form |
| `(a?){0,12}`, `(a*){0,12}`, `(\|a){m,n}` with `NOPT > K` | §5's territory; the last is where the ORACLES disagree (R24: python vs libpcre2 on 106 of 15,600 cells) |
| every shape GREEDY, LAZY and POSSESSIVE | R24 S-F1: a greedy-only sweep is the experiment that missed the lazy conjunct |

The nullable-body cells are spelled at `{0,12}` rather than §5's `{0,4}` for
the same reason the sabotage witnesses moved: at `{0,4}` the counter is never
emitted and the cell would be checking replication's termination, which E-2
already settled, instead of the counter's.

Plus the non-vacuity control both earlier lanes carry: a sweep where the rung
never fired must itself fail.

**AND A SECOND NON-VACUITY CONTROL THE EARLIER LANES DO NOT CARRY, added
because this lane's own throwaway differential produced a vacuous green during
the build.** Checking the mandatory phase, a hand-rolled counter-vs-replication
harness reported **0 divergences over 50 cells** — while the compile of BOTH
sides was failing (the driver included the generated header but never compiled
the generated `.c`, so the link failed), `stderr` was suppressed, and every cell
compared an empty string to an empty string. Empty equals empty, so every cell
passed, and the run looked like the strongest possible result.

The rule that follows, and §8.1's instrument must carry it: **a differential
must assert that its two sides were BUILT and that each cell produced OUTPUT,
before it compares anything.** Two failures compare equal, which makes a broken
harness indistinguishable from a perfect result — and the more thorough the
sweep, the more convincing the vacuous green looks. This is the same shape as
R25 E2's undetectable sabotages and round 1's cursor-only probe, reached from a
third direction: not a control sharing a source with what it controls, but a
comparison whose two inputs share a FAILURE MODE. Cheap to prevent (one
non-empty check per cell, one abort on a non-zero compiler exit) and, on the
evidence of this session, not optional.

**AND THE AXES MATTER MORE THAN THE CELL COUNT, which is the durable form of
R26's lesson and the thing this section most wants a future reader to take.**
The instrument (`probes/counter_diff.sh`) carries a RESIDUE axis (counts
spanning every value mod K on BOTH phases) and a STRIDE axis (bodies whose
inner quantifier has stride > 1), because R26 E1/E2 showed a differential
blessing an unsound clamp over 855 cells that could not have seen it —
single-byte bodies, no residue axis. This lane then reproduced the same
blindness in miniature: a sweep over counts whose residues mod 8 were {4,4,1,1}
reported 576 green cells.

**The possessive arm's silent cap is the proof, and it is a sharper argument
than the R26 case because it needed BOTH axes at once.** `((a)|bc){9,20}d`
under-sized its frame capacity and returned `RX_ERR_FRAMES` where replication
matched. Reaching it requires a mandatory phase at or above K *and* an optional
phase — the residue axis alone does not produce it, and the possessive block
alone does not either. No amount of MORE CELLS along one axis finds a defect
that lives in the cell of a cross-product. Size a differential by the axes the
MECHANISM has, never by how many rows it can be made to print.

### 8.2 The oracle sweep on top (requirement 3)

D44's three-way rule — pcrec / python3 `re` / libpcre2 — dense at the edges
§8.1 names, with `../eng_brep_design.md` §3.6's no-pre-built-exclusion rule and
U9 consulted before investigating a possessive-family disagreement. The `.rxt`
corpus is generated by a committed script (`tests/counterk/counterk.rxt` from
`make_corpus.py`), importing `../possessify_impl/gen_rxt.py` for its oracle
plumbing rather than copying it — which is how it inherits that file's
instrument note for free (`pcre2_match` returns the number of ovector pairs it
FILLED, not the group count; reading only `rc` pairs makes every trailing UNSET
group vanish rather than read as unset).

**BUILT** (`tests/counterk/counterk.rxt`, generated by
`make_corpus.py`): 31 patterns, 1,634 cases, 0 failed, riding
`test-corpus`. Oracle plumbing IMPORTED from `../possessify_impl/gen_rxt.py`
rather than copied, so it inherits that file's ovector instrument note.

**AND THE HIGH-COUNT BLOCKS FOUND SOMETHING: libpcre2 CANNOT COMPILE THE
ENDGAME SHAPES AT ALL.** Bisected, the boundary for `((a)|ab){0,N}c` is exactly
**N = 2047**; at 2048 it answers error 120, *"regular expression is too large"*.
The cause is the one this rung exists to remove — **PCRE2 replicates a
capture-bearing quantified group exactly as pcrec's frames rung does**, so its
compiled-pattern limit and pcrec's `PCREC_MAX_VM_REPEAT_COPIES` are two
spellings of one constraint. The counter rung lifts pcrec's; PCRE2's stands.

So at the endgame counts **pcrec compiles a pattern PCRE2 refuses**, which is a
capability difference rather than an oracle disagreement, and D26 is the frame:
PCRE2 is the source of truth for what a pattern MATCHES, and here it has no
opinion because it declined to have one. Those blocks fall back to python alone
with the reason ASSERTED per block — the generator re-checks libpcre2 and exits
FATAL if the pattern compiles after all, or if it declines for any code other
than 120, because a semantic refusal would be a finding and not a fallback.

**It produced a VACUOUS BLOCK first, which is why this is code and not a
comment.** `gen_rxt.emit` treats UNCOMPILABLE-versus-an-answer as a
disagreement and DROPS the cell — right when the oracles contradict each other,
wrong here — so the first run emitted the endgame blocks with a `pattern` line
and **no cells at all**: blocks that read as coverage in a listing and assert
nothing. §3.6's rule is INVESTIGATE, not filter, and the investigation is what
turned a dropped cell into a recorded capability difference.

### 8.3 Forcing and stamps (requirement 2, D46/D47.3)

- **`VM_RUNG_COUNTER`**, a fifth `VmRungKind`, bit `0x10`, name `counter`,
  joining `<PREFIX>_VM_RUNGS` and `--emit-ir`'s RUNGS section through the same
  `vm_rung_mark()` call every other rung goes through.
- **`-fno-counter` / `PCREC_NO_COUNTER`** (`1u << 6`), the third member of
  D47.3's deny family, spelled and documented like the two before it: a
  TESTING AND TUNING axis, not a user feature. Denying it drops the quantifier
  to `VM_RUNG_FRAMES_BOUNDED`, which is the shipped semantics, which is what
  makes the differential possible. `rx_info.flags` masks it out with the
  others, for the reason `emit_info_def` records.
- **Do-or-die is asserted against the STAMP**: under `-fno-counter` the
  `COUNTER` bit must appear in no artifact, read from the artifact and not
  from the fact that a flag was passed.
- **`--unroll=K`** is the value parameter (§4.1).
- **NO scalar `<PREFIX>_VM_UNROLL_K` macro.** K is per quantifier once §4.2's
  clamp exists, and a scalar would misreport a mixed artifact — which is
  precisely the first draft M4.5e corrected mid-lane for the rung stamp. K is
  reported per quantifier in the RUNGS listing rows (`at L<n> counter K=8`),
  which is where per-quantifier facts already live and what a check asserts.

### 8.4 Mech sabotages

> **EVERY WITNESS BELOW EXERCISES THE COUNTER, AND THE FIRST DRAFT'S DID
> NOT** [R25 E2, blocker]. S53's catcher was `(a|b){0,4}c` and S55's was
> `(?:ab|a){0,2}?b` — both `NOPT ≤ K`, so §3.2's trip guard takes the tail,
> replication is emitted, no counter exists and neither sabotage is
> detectable. That is this project's recorded controls-share-a-source failure
> reached from a new direction: the witnesses were chosen for the SEMANTICS
> they discriminate and never checked against the STRATEGY they must select.
>
> The rule, applied to every row here and to every §8.1 cell: a case meant to
> exercise the counter carries `--unroll=1` or `NOPT > K`, **and** the suite
> asserts the `COUNTER` bit in `<PREFIX>_VM_RUNGS` for it. The stamp assertion
> is not belt-and-braces — it is the only thing that keeps this from happening
> again the next time a default moves, and §8.3's own do-or-die discipline
> already says selection is asserted from the artifact and never assumed from
> pattern construction.

Following S45–S52's shape, in a `counterkdiff` arm:

| | what it removes | witness (counter-selecting) | what must catch it |
|---|---|---|---|
| S53 | the counter's `RX_SET` becomes a plain store (untrailed) | `(a\|b){0,4}c` **at `--unroll=1`**, and `(a\|b){0,32}c` at the default | §2.2's exact defect: any body with an internal choice point |
| S54 | the residue tail emitted at `NOPT mod K` becomes `0` | `((a)\|ab){0,20}c` (20 ≡ 4 mod 8) | §8.1's `N ≢ 0 (mod K)` cells |
| S55 | the optional phase's `PUSH` moved after the body | `(?:ab\|a){0,2}?b` **at `--unroll=1`**, and `(?:ab\|a){0,12}?b` at the default | preference order (§3.3) |
| S56 | the empty-iteration guard ADDED to the bounded path | `(a?){0,12}b` (12 > K) | E-2's 60-of-225,240 family |
| S57 | a resume label reads an untrailed loop local | a revdet or cursor loop nested inside a counter loop at `NOPT > K` | E16's invariant, below |

Each row is paired with a POSITIVE CONTROL asserting `VM_RUNG_COUNTER` is
stamped for its witness on the unsabotaged build. A sabotage row whose witness
does not select the strategy is a green row that proves nothing, which is
exactly what the first draft shipped.

S56 is deliberately the sabotage that ADDS something. §5 says the one thing an
implementation lane must not do is add the guard for safety, and a sabotage row
is how that instruction acquires a check.

**S57 and the invariant it attacks** [R25 E16, verified by the panel]. Counter-K
makes slot and local SHARING ACROSS TRIPS load-bearing: one emitted body copy
is re-entered at every iteration, so any per-loop local inside it is reused
where replication gave each copy its own. That is safe today only because of an
invariant stated in exactly one comment (`emit_vm.c:1821-1823`) — **a resume
label reads only trailed slots or `pos`, never an untrailed local.** Counter-K
does not introduce the invariant; it makes it carry weight it has not carried
before, and an invariant with no check is a sentence. Hence the row, and hence
§8.1's nested cell: a revdet or cursor loop INSIDE a counter loop at
`NOPT > K`, which is the shape where an untrailed inner local would be read
across an outer trip boundary.

### 8.4a The INHERITED obligation: a pin on main that this landing must move

**`tests/codegen/run_vm_identity.sh` carries a check that is designed to go RED
when this rung lands, and re-pinning it TRAVELS WITH THE LANDING** (manager,
2026-08-17, main `d137d39`).

The history matters because it is the reason the obligation exists rather than
being a surprise. The D27 blinded corpus landed `(a{1,3}){65}` — deliberately
one copy over `PCREC_MAX_VM_REPEAT_COPIES` — and turned main red: the VM refuses
it at the replication cap while `--no-captures` routes it to the DFA, which has
no such cap, so the identity script's refusal-agreement arm saw a mismatch. That
was ruled a DESIGNED divergence rather than an identity violation (a VM-only
resource cap is exactly the kind of thing the two engines are allowed to differ
on), so the arm now excludes refusals keyed on the cap's own diagnostic text —
nothing wider — and **the divergent population is PINNED at exactly 1**.

Pinned at 1, not merely excluded, which is what makes it this lane's problem:
when the counter rung makes the emitted size of a bounded repeat independent of
its count, `(a{1,3}){65}` stops hitting the replication cap and compiles on the
default path. The divergent population becomes 0 and the pin fails with "got 0,
expected 1".

**That failure is the check working, and this landing owes the re-pin** — to 0,
or by retiring the arm if the population is provably empty, in the same change
that makes the pattern compile. Two things follow. It is a LANDING GATE, not a
nuisance: if the pin does NOT go red, the rung did not do what this note says it
does for that shape, and that is a finding about the rung rather than about the
check. And the direction is the safe one D47's ADDENDUM already named — patterns
move from refused to compiled, so nothing shipped changes under anyone.

### 8.5 Acceptance cells

1. **`((a)|ab){0,4000}c` compiles, and stamps an honest ceiling.** MEASURED
   today: refused, "a bounded repeat would replicate its body 4000 times
   (limit 64)". It is the counter rung's own endgame, distinct from
   rung-select's `((a)|b){0,4000}c` (MEASURED: revdet takes that one, 296
   lines) precisely because both earlier rungs decline it.

   **THIS CELL IS THE COUNTER RUNG'S CEILING COVERAGE.** Recorded explicitly
   because the D44.1 `bigbounded`/`smallbounded` pair in
   `tests/vm/run_vm_tests.sh` §2 now carries `-fno-counter` — that pair exists
   to test whether the ceiling boundary and the RUNG boundary are INDEPENDENT,
   and counter-K would make it straddle two rungs — so a reader greping for
   "who tests the stamped ceiling under the counter rung" must land HERE rather
   than concluding the denial removed the coverage. Two homes with different
   claims is fine; an unfindable home is not.

   **The cell asserts the ceiling, not unbounded matching** [R25 E7]. §3.5's
   cost model says the frame requirement is untouched by K — ~8,000 frames,
   clamped to `VM_MAX_AUTO_BT_FRAMES`, `subject_ceiling ≈ 512`. So the cell
   asserts four things: it compiles; the artifact stamps a nonzero
   `subject_ceiling`; a subject at half that ceiling matches correctly; and a
   subject well above it returns `RX_ERR_FRAMES` rather than a wrong answer.
   Writing the cell as "the pattern the cap refused now compiles" would be
   true and would hide the trade.
2. **WITHDRAWN — the K22 towers.** This cell asserted that the depth-35/40
   towers compile. It depended entirely on §4.2's clamp, which the F-1 ruling
   moved to [ENG-CLAMP], so the cell moves with it. `tests/vm/run_vm_tests.sh`'s
   K22 block keeps asserting REFUSAL and needs no change on this landing.
   Recorded as withdrawn rather than deleted because the note argued for it at
   length and a reader of §4.2 will look for it here.
3. **`((a)|ab){4000}`, `((a)|ab){4000,}` and `((a)|ab){8,4000}c` compile**,
   §3.1's mandatory-phase half. MEASURED: all three are refused today (the
   `{4000,}` row reports 4,001 copies, which is `rmin + 1`), and `((a)|ab){65}`
   is refused one copy over the cap while `{64}` compiles at 1,866 lines. The
   BODY matters and the obvious choice is wrong: `((a)|bc){4000}` already
   compiles today in 299 lines, because an exact count over a
   reverse-deterministic body belongs to the rung-select landing. `(a|ab)` is
   the body that declines both earlier rungs.
4. **NEW — the gcc DNF, fixed and MEASURED** (cross-lane, from [M4.6c]'s K23
   design note §11.3, 2026-08-17). `((a|b){10,20}){10,50}` is the shape that
   note reports as a downstream-compiler failure: pcrec emits it in 0.1 s, and
   the result is a function **gcc `-O2` cannot compile within 300 s** (`-O0`
   4.0 s, `-O1` 6.6 s). It is not a pcrec timeout — it is the cost of handing a
   compiler a 670 KB function, which is exactly the population this rung
   shrinks.

   MEASURED with the rung, and this cell asserts all four numbers because the
   headline is a ratio and ratios hide their denominators:

   | | before (frames) | after (counter) |
   |---|---|---|
   | emitted | 20,950 lines / 671,587 B | **8,244 lines / 278,318 B** |
   | rung stamp | `0x2` | **`0x10`** |
   | gcc `-O2` | **DNF at 300 s** | **16.7 s** |

   Worth stating plainly because it is a different claim from the rest of §8.5:
   the other cells assert that a pattern pcrec REFUSED now compiles. This one
   asserts that a pattern pcrec always accepted now produces C that a real
   toolchain can actually build. Both halves of "compiles" matter, and only
   this cell tests the second.

   **AND IT IS A CAUTION FOR EVERY DIFFERENTIAL IN THIS SECTION**, which is how
   the finding reached this lane. §8.1's ground-truth arm builds the
   REPLICATED side — the 670 KB side — so any arm that compiles it at `-O2`
   can eat a 300 s+ compile and read as a hang. Ground-truth arms are SEMANTIC
   checks, not throughput ones, so they build at `-O0`/`-O1`; `-O2` belongs
   only where the measurement is speed. The lane's own sweeps already use
   `-O1`, and D45's compile budget is the reason to keep it that way.

5. **Byte-identity at K > n−m** (§3.2 — strictly greater, R25 E3), over the
   whole corpus, in both directions: `--unroll=4096` against `-fno-counter`.
   **SCOPED to the non-possessive arms** [R25 E6]: §3.4's possessive loop has
   no trip, no tail and no K at all, so a possessified bounded repeat cannot
   satisfy this cell at any `--unroll` value, and the cell as first written was
   unachievable rather than demanding. §10.3 ASK 2b asks whether the possessive
   arm should instead GAIN the trip/tail so the scope restriction disappears;
   until that is ruled the cell states its own exclusion rather than quietly
   failing on it.

---

## 9. What goes GREEN-BECAUSE-FAST or GREEN-BECAUSE-SMALL, and the re-pin

D46's discipline, and this lane inherits an explicit warning: the D45
compile-budget positive control (`tests/lib/run_gen_timeout_tests.sh:168-189`)
already NAMES counter-K as the cause when its size floor fires —

> THE NEXT RUNG DOWN THE LADDER WILL MEET THIS AGAIN. Counter-K is the strategy
> that replaces replication for exactly this shape, so when it lands this line
> needs its denial too, or the control goes quiet a second time.

The mechanical rule for the sweep is one sentence: **every site that today
relies on "denying revdet or possessify falls to LITERAL REPLICATION" must add
`-fno-counter`.** Every `-fno-revdet` and `-fno-possessify` occurrence is
audited; the survey below is the starting list, not a substitute for the grep.

**That rule has a hole, and the panel found what fell through it** [R25 C1,
blocker]. `tests/vm/run_vm_tests.sh:507-519` asserts the K22 towers REFUSE on
the DEFAULT `--engine=vm` path with NO denial flag anywhere in it — the literal
negation of §8.5 cell 2. `-fno-counter` cannot re-pin it, because nothing is
being denied there to begin with, and the search key above ("denial falls back
to replication") structurally cannot find a site that denies nothing. It breaks
`make test` unconditionally on the day this lands. The second search key, added
here: **every site that asserts a REFUSAL of a shape counter-K is meant to
compile**, denial flags or not.

| site | what happens | action |
|---|---|---|
| `tests/vm/run_vm_tests.sh:507-519` | **UNCHANGED UNDER F-1; INVERTS WHEN [ENG-CLAMP] LANDS.** R25 C1 found this site breaking `make test` on landing, because §8.5 cell 2 asserted the towers compile while this block asserts they refuse. F-1 withdrew that cell, so the towers keep refusing and the block stays exactly as written | none now. [ENG-CLAMP] inherits the obligation: the day the clamp lands, this block's assertion inverts and needs the rewrite R25 C1 specified. Kept in this table for that reason AND because the SEARCH KEY it exposed is permanent — "every site asserting a REFUSAL of a shape a rung is meant to compile", which the survey's denial-based key structurally cannot find |
| `tests/lib/run_gen_timeout_tests.sh:184` | the positive control's artifact drops under the 1,000-line floor and the tripwire FIRES, exactly as written | add `-fno-counter`. **The firing happens ONCE, during bring-up, as evidence that the prediction was right; the SHIPPED check is green with the denial in place** [R25 C5]. A red positive control is never committed — the point of the tripwire is that it fired when it should, not that it stays firing |
| `tests/vm/run_vm_tests.sh:454` | asserts `((a)\|b){0,4000}c` under `-fno-revdet` is REFUSED naming "replicate its body 4000 times" — it now compiles | add `-fno-counter`; pair with the other side (§8.5 cell 1 compiles at default) |
| `tests/codegen/run_ir_listing.sh` `cap_no`, `cap_d45` | same, at `{0,65}` and `{0,4000}` | same |
| `tests/rungselect/run_rungdiff.sh` (whole file) | **highest severity**: its ground truth is "`-fno-revdet` ⇒ replication ⇒ the shipped semantics literally unrolled". It silently becomes counter-vs-revdet | `-fno-counter` on every denied build in the file; the file's header claim is re-stated |
| `tests/rungselect/run_rungselect_tests.sh:192-199` | the frame-capacity contrast: replication's frame requirement scales with the count | `-fno-counter`. **The "count ceiling of 64" is NOT here** [R25 C3/D4] — the first draft cited this line for it; the ceiling lives in `run_rungdiff.sh` and `tests/rungselect/CLAUDE.md`, i.e. in the row above, and the miscitation is corrected rather than kept |
| `tests/possessify/run_possessify_tests.sh:149,182` | stack `-fno-possessify -fno-revdet` to keep the block about the FRAMES rung | add `-fno-counter` for the same stated reason |
| `tests/mech/sabotages/S44_vm_repeat_cap_off.sh` | raises the copies cap so a bounded repeat replicates unbounded; its detectability runs through the rows above | inherits their re-pins |
| `tests/captures/classes_trie_bounded.rxt` header | prose tied to the cap bounding the count | prose correction only (D26 tier: no behaviour) |
| `tests/vm/run_vm_tests.sh:109` (`--step-budget=50` pin), `:428` (prefilter contrast), `tests/lib/run_gen_timeout_tests.sh:250` (budget sized to complete), `tests/cli/run_cli_tests.sh:1594` | **step-budget-pinned checks** [R25 E11]. They do not care about replication and are not re-pinned by `-fno-counter` — they care about the step COUNT, so any change to what is charged moves them | join §7's landing, not this table's. Listed here because the two lists are otherwise easy to confuse: this table is about the SIZE strategy, that one is about the BUDGET |
| `tests/vm/run_vm_tests.sh:147-157` | **the `--fno-step-budget` MEMBER-EXISTENCE pin** [R25 20]. It asserts that denying the budget emits NO counter at all. §7.4 adds two more charge sites, each of which must be `has_budget`-gated exactly like the fail label's, so this check is what catches an ungated one | joins §7's landing with the row above. It is the only check in the tree that would notice a new site emitted unconditionally, which is precisely the mistake three sites invite |
| `docs/dev/known_issues.md` K22, and the `[ENG-BREP]` plan row | both credit "counter-K" alone with a fix that §4.2's CLAMP structurally provides — counter-K without the clamp leaves the tower exactly where it is | [R25 D5] corrected at landing, in the same change, naming the clamp |

Checked and found NOT exposed, which is worth recording so the next lane does
not re-check it: `tests/vm/run_vm_tests.sh:182` (`residual`), `:307` (`ceil`)
and `:265`/`:266` (`bigbounded`/`smallbounded`). The first two are UNBOUNDED
quantifiers, which counter-K does not touch; `smallbounded` is `{0,3}`, below
K, so §3.2 makes it byte-identical; and `bigbounded`'s assertion is about the
FRAME requirement, which counter-K leaves at one per iteration and therefore
does not move. Four of the "five green-because-fast" checks from the previous
landing survive counter-K unchanged, and that is a fact about frames not being
what this rung shrinks.

**Every re-pin is paired with the other side of the fact** (D46, as the
previous landing did): each "still refuses under denial" row gains a "compiles,
and small, at default" companion, so a denial that silently stopped working
cannot read as green.

**The size cap becomes BACKSTOP-ONLY.** `PCREC_MAX_VM_REPEAT_COPIES` keeps its
value and its measurement; what changes is that no default-path bounded repeat
can reach it, since a counter quantifier emits at most `2K−1` copies per phase
whatever the count. Its diagnostic stops being the endgame and gets to point at
the strategy instead — D26 tier 3 work, not to be gold-plated. Same for
`PCREC_MAX_VM_REPLICATION_PRODUCT` (§6).

---

## 10. Open questions, and what R25 already settled

### 10.1 RULED at R25 — recorded here so the list does not re-open them

- **ASK 3 — a uniform TRAILED counter slot in v1, all arms** (manager). The
  untrailed-local saving was a mandatory-phase miscompile as scoped; §3.4
  carries the ruling and the refutation. An optional-phase-only saving is a
  later measured row if a bench number asks for it.
- **ASK 4 — one counter slot per quantifier** (manager), with §2.3's explicit
  `NOPT == 0` emits-nothing carve-out.

### 10.2 With FRANK

- **F-1: may K vary per quantifier in v1 at all?** `../eng_brep_design.md`
  §4.5 says K "must not become a per-pattern heuristic in v1", and §4.2's
  clamp varies K per quantifier — the note is not entitled to grant itself
  that exception, and its first draft did. The manager's recommendation to
  Frank is a BINARY downshift (the constant, or 1 — no intermediate values)
  computed by §4.2's bottom-up pass, as a D47 addendum annotating §4.5 in
  place with the tuning-versus-tractability distinction, conditioned on
  `probes/clamp_arith.py` proving the arithmetic first. That probe now exists
  and the proof is §4.2's table. **If F-1 goes the other way**, §8.5 cell 2 is
  withdrawn, K22 closes as fast-refusal only on the interim guard already
  landed, and the clamp becomes its own ruled row later; the rest of the rung
  is unaffected, which is worth knowing before ruling.
- **F-2: the step charge — RULED, SETTLEMENT 4**
  (`../../dev/decisions.md` D47 SECOND ADDENDUM, 2026-08-17). Three proposals
  were refuted before this one: the E-5 entry charge (§7.2, by this lane), its
  first replacement (§7.3, by the engine critic — the predicate was vacuous),
  and the corrected predicate (finding 26, by the verification pass — it still
  double-billed the non-possessified cursor rung). §7.4's mechanism was
  VERIFIED by that pass; what Frank ruled is §7.5's settlement, not the
  mechanism. **The frameless forward work gets its OWN bound** beside frames
  and trail — own `rx_info` field, own `RX_ERR_*` code — because the meter
  must see the full work; the step budget keeps its exact current meaning and
  unit, and every existing step-budget pin stays untouched. **What is still
  owed to Frank is the new bound's DEFAULT VALUE**, held back deliberately and
  returning as a one-liner at implementation: §10.5.
- **F-2 RIDER: the pre-release ABI posture** (same addendum). Until the first
  release, API/ABI changes are on the table including surfaces labelled
  final/frozen (D44.5's `rx_info`, D42.3's `rx_matchfn`), and "final" reads as
  "stable absent a reason". Specifically re-opened, and worked through in
  §10.5: whether the bare `<prefix>_match` should carry the same distinct
  negative codes as `<prefix>_match_caps` instead of collapsing give-up to −1.

### 10.3 Still open for the manager

1. **ASK 2a — CLOSED by the F-1 ruling.** It asked whether the `{1,2}`-tower
   residual earned the merged-phase loop now. That residual belongs to
   [ENG-CLAMP] with the rest of the clamp (§4.2), and the D47 ADDENDUM records
   the merge as that row's own inherited item. Left in the list rather than
   deleted so a reader of §6 does not go looking for it.
2. **ASK 2b — should the POSSESSIVE arm gain a K-unrolled trip/tail?**
   [R25 E6] Today it has none, which is why §8.5 cell 4 excludes it and
   §8.3's per-quantifier K row has nothing to report for it. Giving it the
   trip/tail removes both exceptions and adds a second unrolled shape to the
   emitter. The note leans to giving it, since two exceptions in the
   validation plan cost more to explain than one more emission arm costs to
   write — but it is a real trade and the lane should not self-authorize it.
3. **ASK 5 — a distinct `RX_ERR_TRAIL` sentinel?** [R25 E9] Trail and frame
   overflow are indistinguishable from outside today, and
   `--backtrack-frames=` sets both capacities from one number, so §8.1's
   promised "frames at the identical iteration, trail as a quantified delta"
   is not observable as the emitter stands. `rx_search`'s negative space has
   room (D42.3). It touches the emitted error surface, so it is asked rather
   than assumed; the fallback is over-provisioning and checking frames only.
   **Now sharing a space with the F-2 ruling's own new code** (§10.5.3): both
   want a value from the same negative block, so whichever lands first takes
   the lower number and this note pins neither.

---

## 10.4 RETRACTED — a forward-compatibility observation

This section recorded counter-K's one-body-copy structure as the natural
substitution site for a later SIMD run-extension tier. **Frank's scalar-first
directive retracts it** (recorded on the `[SIMD-META]` plan row): the best
non-SIMD approach ships, backend variants come later on top of it, and
in-flight lanes take no SIMD-derived design inputs. The observation is parked
on `[SIMD-META]` as a planning input.

Left as a stub rather than deleted because the note argued for it in a
committed revision, and a reader following that history should find out it was
retracted rather than that it vanished.

---

## 10.5 RULED (D49) — the new bound's default, the ABI rider, and the names

> **RULED — both questions** (`../../dev/decisions.md` D49, 2026-08-17).
> **(1) The work bound's default is the ~10⁹ end**, on the failure-direction
> asymmetry §10.5.1 argued: too high costs diagnostic-path time, too low is a
> wrong answer on the shipped path. A bring-up value in the same sense the
> step budget's 1,000,000 is; [M4.6] calibrates both. **(2) UNIFORM CODES —
> the recommendation below was adopted on its stated grounds**: the bare
> `<prefix>_match` carries the distinct negative codes, D42.3's collapse is
> superseded, the `< -1` space partitions into a give-up block and an abort
> block with a NAMED floor, and `../backtracking_vm/design_callout_abi.md` F2's trap respells
> against that floor. **(3) The §10.5.3 spellings are manager-accepted as
> proposed**, including the two things they deliberately did NOT settle
> (`RX_ERR_WORK`'s numeric value stays unpinned against ASK 5's
> `RX_ERR_TRAIL`; one existence gate in v1).
>
> The section is kept as the analysis the ruling was taken on, per house
> style. What was PROPOSED here is now BUILT — see §10.5.4 for what landed
> and the one calibration result that could not be taken before it existed.

### 10.5.1 The one-liner Frank was owed at implementation — ANSWERED ~10⁹

> **What should the new work bound's default be — ~10⁹ units, which puts the
> refusal boundary for an ordinary single-pass linear match at ~1 GB of
> subject and catches the possessify quadratic at n ≈ 45,000 (about a second
> of work); or ~1.6×10⁷, the value commensurate with a backtrack resumption
> at the MEASURED 16:1 work ratio, which moves that boundary to ~16 MB and
> catches the quadratic at n ≈ 5,700 (about 0.02 s)?**

The supporting numbers are §7.4's table and §7.5's exposure measurement (one
unit per subject byte on the frameless cursor scan). Two things worth saying
with the question rather than after it. The bound is a bring-up value in the
same sense the step budget's 1,000,000 is — [M4.6] calibrates it against
measurement, so this default is a starting point, not a permanent commitment
(D12's posture). And the two candidates are not symmetric in their failure
direction: too high leaves the pathology running longer than it should, which
costs diagnostic-path time; too low refuses ordinary large-subject matches,
which is a wrong answer on the shipped path. **The lane's own lean, stated
because a recommendation is more useful than a shrug, is the ~10⁹ end** — but
the lane has no basis for it beyond that asymmetry, and the ruling put the
number on Frank's desk for a reason.

### 10.5.2 RECOMMENDATION — the ABI rider: should `<prefix>_match` carry the distinct codes? — ADOPTED (D49)

> **Recommendation, one line: YES — adopt the uniform contract. The only real
> cost beyond the typedef's documented return contract is partitioning
> `rx_matchfn`'s `< -1` reserved space into a give-up block and an abort
> block, and respelling F2's `if (ret < -1) __builtin_trap();` against a named
> floor instead of the literal −1 — and both are strictly cheaper NOW than
> after module `callouts` has a producer, because the call-site codegen that
> must change does not exist yet.**

The question, restated. `<prefix>_search` already returns distinct negative
codes (`RX_ERR_STEPS`, `RX_ERR_FRAMES`; D42.3, `../backtracking_vm/match_api_m4.md` §1) and
`<prefix>_match_caps` is proposed to (§3.1, "NOT an `rx_matchfn` … its
negative return space below `-1` is pcrec's own"). Only the bare
`<prefix>_match` collapses give-up to −1, and D42.3's own text says why: the
`rx_matchfn` typedef reserves `< -1` WHOLE for a future abort semantic, so the
give-up codes have nowhere to live. **Settlement 4 makes that hole one code
wider** — three kinds of exhaustion now collapse into "no match" instead of
two.

What each caller class must do:

| caller of `<prefix>_match` | (a) status quo: −1 collapse | (b) uniform distinct codes |
|---|---|---|
| direct embedder, hand-written C | cannot tell "no match" from any of three give-ups; must abandon the anchored primitive for `<prefix>_search`/`_match_caps` to find out | `ret >= 0` matched, `ret == -1` no match, any other negative is a give-up code naming WHICH bound; `if (ret < 0)` code is unaffected, only exact `== -1` tests move |
| generated callout call site (composition, `../backtracking_vm/design_callout_abi.md` §1.1) | three lines: advance on `>= 0`, fail this path on `-1`, `__builtin_trap()` below — and an inner give-up silently becomes a path failure, so the OUTER can report a clean match or no-match where a bound was actually blown | one line more: propagate the code up before the trap check, and derive the trap's floor rather than writing `-1`. **This codegen does not exist** — module `callouts` has no producer |
| embedder-WRITTEN callout (same typedef, opposite direction) | has no spelling for "I gave up": anything below −1 traps the process, so its only option is −1 and the fact is lost | gains a legitimate way to report exhaustion from its own bounded work — a capability, not just a diagnostic |
| `rx_renderfn` (`../variables_and_replace/subst_template_design.md`: `rx_matchfn` plus an output buffer) | inherits whichever contract `rx_matchfn` has | inherits it too, at no cost of its own |

Three things this survey found that the question as posed did not assume.
**The typedef is bidirectional** — pcrec emits functions of that type AND
embedders write them as callouts — so a contract change is symmetric, and the
symmetry is what makes (b) work: a user callout returning `RX_ERR_STEPS`
means the same thing as a generated one returning it, and the engine's call
site handles both with the same line. **The composition hole is not only a
lost diagnostic**: converting an inner give-up into a path failure lets the
outer match report an ANSWER where an honest engine would have reported
exhaustion, which is a stronger reason to close it than D42.3's "confined to
the composition path" framing suggests. And **D42.3 named its own re-open
trigger** — "re-open when a composition customer appears (cheap pre-v1 per
D40)". That trigger has NOT fired: there is still no composition customer.
The rider is a different and independent reason to move, and the recommendation
rests on the cost asymmetry (change the unwritten call site now, or migrate a
written one later), not on a pretence that the stated trigger fired.

**VERIFIED, and it is the reason the cost is as small as claimed**: the trap
has ZERO emitted instances today. `emit_vm.c:131` marks `VE_CALLOUT`
"reserved: no producer (module 'callouts')" and `emit_vm.c:2562` emits "(none:
module 'callouts' has no producer)" into the artifact's own listing, so no
generated file anywhere contains `if (ret < -1) __builtin_trap();`. The rule
is a design obligation (`../backtracking_vm/design_callout_abi.md` F2) with nothing yet
obeying it, and changing an obligation costs a paragraph where changing a
generator costs a migration.

The one place the status quo IS written into shipped output is a comment:
`emit_vm.c:3137-3147` emits an eleven-line block into every VM artifact
explaining that give-up "reports -1 here — INDISTINGUISHABLE from no-match",
citing D38.4 and D42.3, and stating the composition residual and its
re-open trigger. Adopting (b) means rewriting that block rather than leaving
it lying, and settlement 4 requires touching it regardless, since it currently
enumerates two exhaustion kinds where there will be three.

The cost, named plainly so Frank is not choosing against a free option: the
`< -1` space stops being reserved WHOLE for abort. A future abort semantic
loses `-2` as its cheapest encoding and must live below a give-up block whose
size is fixed now, before anyone knows how many give-up codes there will
eventually be. That is a real commitment made early — and it is the sort of
commitment the rider's own "stable absent a reason" posture exists to permit,
since getting the partition wrong pre-release costs a renumber and nothing
else.

### 10.5.3 Names for the new surface — ACCEPTED AS PROPOSED (D49)

Spellings only — the mechanism is ruled, the names are not. Each follows the
convention its neighbours already set (`../backtracking_vm/match_api_m4.md` §5's `rx_info`
member list; `emit_vm.c`'s existing defaults; `../backtracking_vm/engine_m4.md` §4.4's
internal-to-external translation).

| what | PROPOSED | where, and the sibling it matches |
|---|---|---|
| `rx_info` member | `int64_t work_budget;` | beside `step_budget` in D44.5's scalar group; **`-1` = none**, exactly `step_budget`'s sentinel. "Budget" and not "capacity" because it DEPLETES — `frame_capacity` is a stack depth, this is a quantity spent |
| emitted error code | `RX_ERR_WORK` | beside `RX_ERR_STEPS` / `RX_ERR_FRAMES`. **Do NOT pin its value to −4 in this note**: ASK 5's `RX_ERR_TRAIL` (§10.3) wants a value from the same space and landing order decides which gets which |
| internal sentinel | `RX_INTERNAL_WORK` | beside `RX_INTERNAL_STEPS`; the search wrapper gains one translation arm (`../backtracking_vm/engine_m4.md` §4.4) |
| emitted default | `VM_DEFAULT_WORK_BUDGET` | `src/gen/emit_vm.c`, beside `VM_DEFAULT_STEP_BUDGET 1000000LL`. **NOT `src/core/limits.h`** — see the note below |
| public sentinels, IF it gets its own flag | `PCREC_WORK_BUDGET_DEFAULT = 0`, `PCREC_WORK_BUDGET_NONE = -1` | `lib/pcrec.h`, matching the `PCREC_STEP_BUDGET_*` pair exactly |
| CLI | `--work-budget=N`, value only | no `--fno-work-budget` in v1 — see the gating proposal below |

**On limits.h, and a correction to the ask as it reached this lane.** The
brief that carried the ruling asked for "the limits.h default constant name",
but the step budget's default does NOT live in `src/core/limits.h` — it is
`VM_DEFAULT_STEP_BUDGET` in `src/gen/emit_vm.c`, beside `VM_DEFAULT_BT_FRAMES`
and `VM_DEFAULT_TRAIL_FRAMES`. That is not an accident: limits.h states its own
inclusion rule as "changing the number changes what pcrec ACCEPTS, REJECTS or
PROMISES", and a runtime give-up budget changes none of the three at compile
time. The new default belongs with its siblings in the emitter. Flagged rather
than silently followed, since the ask said otherwise.

**Gating, PROPOSED: one gate in v1.** `w->budget` exists only under
`has_budget` (`emit_vm.c:2793`) and `tests/vm/run_vm_tests.sh:147-157` pins
`--fno-step-budget` emitting NO counter. Riding that single gate — so
`--fno-step-budget` suppresses both counters — keeps that pin true exactly as
written and costs one flag nobody has asked for. The bound still gets its own
VALUE flag, so the two are independently tunable; only their existence is
shared. If a customer later needs one without the other, splitting the gate is
additive.

### 10.5.4 BUILT — what landed, and the calibration the note could not take before it existed

The bound and D49's codes landed together as the first build slice (the rung
itself is separate work). What is emitted, all of it gated on `has_budget`:
`rx_info.work_budget` with the layout version stepped to `abi = 2` (the member
is INSERTED beside `step_budget`, so following offsets move — which is what the
version member is for, and what the pre-release posture licenses on a struct
D44.5 called final); `RX_ERR_WORK`/`RX_ERR_FLOOR` beside their two siblings;
`<PREFIX>_WORK_BUDGET`, a `work` counter in `rx_work`, and a `<PREFIX>_WORK()`
macro that TESTS as well as decrements (§7.4's stated trade — an untested
decrement lets a loop that SUCCEEDS overrun the bound and still return a
match).

**The charge routes through ONE emitter primitive** (`vm_work`), and that is
this section's own lesson applied rather than repeated: the probe that priced
this design reported a confident zero for revdet because it instrumented only
the `RX_CUT` macro and missed the rung that cuts by assigning `w->btn`
directly. All three site classes call the one primitive — the macro cut,
revdet's two direct-assignment cuts, and the possessified cursor's frameless
scan. The non-possessified cursor is NOT charged, which is finding 26's
exclusion surviving contact with the emitter.

**THE CALIBRATION IS EXACT ON BOTH CHARGED CLASSES, and it is taken by a
SECOND, INDEPENDENT INSTRUMENT** (`probes/work_charge.sh`, archived
`work_charge.txt`). §11 residual 4 recorded that the counts were measured and
the BEHAVIOUR was not, "because no build charges this way". One now does.

The independence is the part worth stating first, because agreement between two
renderings of one belief would be worth nothing. `step_charge.sh` answers "how
much uncharged work is there" by SED-INSTRUMENTING the artifact and running a
build that charges nothing. `work_charge.sh` answers "how much does the shipped
bound actually charge" by running the REAL artifact and finding the budget at
which it gives up — it instruments nothing and patches nothing; its only inputs
are `--work-budget=N` and an exit status. Different code, different runs,
different builds. That is this directory's own recorded lesson about controls
sharing a source with what they control, applied before the fact rather than
after.

| class | shape | n | predicted | measured boundary |
|---|---|---|---|---|
| frameless scan | `([a-z]+)9` | 1,000 | 500,500 | **500,500** |
| frameless scan | `([a-z]+)9` | 10,000 | 50,005,000 | **50,005,000** |
| **cut** | `((a)\|b){0,4}d` `-fno-revdet` | 10,000 | — (bisected) | **79,988** |
| **possessive cut** | `((a)\|bc){0,q}d` `-fno-revdet` | various | `q(2n−q+1)` | **exact, 4 cells** |

The scan rows are PINS, not searches: the possessified cursor scans once per
start position and never retreats, so an unanchored search over n bytes performs
n(n+1)/2 iterations — a closed form derived before the run. At the predicted
budget the artifact completes; at one unit less it returns `RX_ERR_WORK`. The
boundary is exactly there, at both sizes.

**The cut row is the stronger result, because nothing predicted it.** It was
bisected with no closed form, and it landed on **79,988** — which is, to the
unit, the CUT-discarded figure §7.4's instrumented table already reported for
that shape. Two instruments that share no code agree on both charged classes.

**THE THIRD CLASS IS THE RUNG'S OWN, and it is the strongest of the three
because a closed form predicted it.** §3.4's possessive arm cuts once per
committed iteration, which is the first work-charge site the counter rung
itself contributes to the meter. Its law was derived from three sizes and then
verified OUT OF SAMPLE at three further (q, n) pairs used in no derivation:

> **work = q · (2n − q + 1)** for `((a)|bc){0,q}d` over n bytes of `a`

and the form is structural rather than fitted. Each cut discards exactly two
frames — the loop's own stop frame plus the alternation body's single choice
point — and an unanchored search runs q iterations from each of the first
n−q+1 positions and fewer from the tail, giving 2qn less a shortfall of
2·Σ(q−k) = q(q−1). **Both halves were checked rather than asserted**: the
shortfall term reproduces the measured constants 132, 56 and 240 at q = 12, 8
and 16 exactly. Out-of-sample cells (q,n) = (10,250), (9,175) and (20,500) hit
4,910, 3,078 and 19,620 on the nose.

That is a different and stronger claim than the first two classes make. Those
say the meter counts what §7.4 said it counts. This one says the meter's output
on a shape is PREDICTABLE FROM THE EMITTED STRUCTURE — which is the property
that makes a bound explainable to a user who hits it, and the property [M4.6a]
will need when it calibrates the default against real corpora.

Two controls, because a probe that exhibits only the cases its rule fires on is
not evidence that the rule has a boundary: the MIXED shape (whose frames all
reach the fail label, §7.4's third class) completes at a budget of 1, and the
DEFAULT path completes at a budget of 1 — the prefilter answers and the VM is
never entered, which is §7.5's exposure claim as an executable check.

The default of 10⁹ leaves the measured shapes two to four orders of magnitude
of headroom, which is the ruled trade behaving as ruled.

**One defect was found by running it, and it was ours.** The emitted `main()`
reported every give-up that was not `RX_ERR_STEPS` as `"frames"`, so the new
bound's first firing was misdiagnosed as a frame overflow. That is DD-2's own
"different failures, different diagnoses" — the principle settlement 4 was
taken on — failing inside our own harness, where it had been latent since the
second bound landed and invisible because only one of the two codes was ever
produced. One arm per code now, and the fallthrough prints the code rather than
naming a bound it has not checked.

**It belongs on this project's check-design list, and it is a NEW member of a
known class.** The recorded failures so far are all controls that share a source
with what they control. This one is different in shape and the same in effect: a
DISCRIMINATOR that had never been exercised on more than one of its inputs. With
only `RX_ERR_STEPS` reachable, "everything else is frames" and "it is frames"
were indistinguishable, so the else-branch was never once wrong and never once
right for a reason. The generalisation worth carrying: a branch that maps N
causes to N diagnoses is untested while fewer than N causes exist, and it will
report the (N+1)th as whatever its last arm says. Adding the third bound is what
made the second arm's error observable — the same way a second engine is what
makes an engine-selection bug observable.

**A residual the implementation created — ACCEPTED for this landing and
RE-HOMED** (manager, 2026-08-17): the frameless scan charges per ITERATION, so a
stride-4 body reading four bytes per iteration is charged one unit, the same as
a stride-1 body reading one. Per iteration is what §7.4 specifies and what its
calibration identity is stated over, and every measured shape had stride 1 — so
iterations ships. The proportionality question (should a wide-stride iteration
cost more?) rides [M4.6a]'s calibration run and [ENG-PGO]'s profiles, which are
where per-shape cost evidence is going to exist; it is not this lane's to
settle, and no measurement here answers it.

---

## 11. The residual, collected

What counter-K does NOT do, each with its reason:

1. **Unbounded quantifiers** (`X*`, `X+`, `X{m,}`'s tail) stay on the frames
   star, which already emits one body copy. Only `{m,}`'s MANDATORY prefix is
   taken (§3.1).
2. **Nested SMALL-COUNT towers of any shape are refused, not compiled** — the
   whole clamp population, moved to [ENG-CLAMP] by the F-1 ruling (§4.2).
   D22 scopes them to fail honestly and K22's interim guard already does, in
   0.12 s.
3. **Neither bound bounds wall time**, and none of the four proposals — the
   refuted entry charge, its two refuted replacements, or §7.4's ruled
   redesign — claims to. E-5's own limitation, inherited deliberately. What
   the ruled design changes is that the METER becomes proportional to work for
   the loops where it currently is not, in a counter of its own (§7.5,
   settlement 4).
4. **§7.4's charge — PARTLY DISCHARGED (§10.5.4).** The note recorded this as
   "specified and unmeasured against a real implementation ... because no build
   charges this way". A build now does, and its calibration is EXACT on the
   measured shape: the predicted 50,005,000 units is the give-up boundary to
   the unit. What remains open is narrower than the original item and is
   restated rather than closed: the revdet BACKWARD WALK's iterations are
   still uncharged and still unmeasured (the probe's scan anchor is the cursor
   rung's span loop, so the largest unmeasured quantity in §7.4 is unmeasured
   for the same reason it always was); no measurement covers a nested counter
   loop inside a possessified outer one, which cannot be taken until the rung
   exists; and the per-ITERATION unit is uncalibrated at strides above 1.
5. **The frame requirement is UNTOUCHED, so the endgame cell gains a runtime
   ceiling where it loses a compile-time refusal** (§3.5). One choice point per
   iteration is semantics-dictated; no value of K moves it, and growable frames
   are declined against D19's stack budget. `((a)|ab){0,4000}c` compiles and
   then stamps `subject_ceiling ≈ 512`. Only possessification removes the
   frames, which is the possessive arm's second independent justification.
6. **The clamp over-estimates the subtree product** where a nested quantifier
   takes the cursor rung (§4.3), costing unrolling on those shapes.
7. **K does not adapt to anything** (F-1, ruled): one per-artifact constant,
   so a pattern mixing a `{0,3}` and a `{0,4000}` unrolls both by the same
   number, and the first is replication either way (§3.2). Adaptive K is
   [ENG-CLAMP]'s and the §4.4 bench's territory, not v1's.
8. **`../eng_brep_design.md` §8 item 4 — nested bounded repeats generally —
   shrinks but does not close.** This rung makes the emitted size of a nesting
   path linear where the clamp applies, and says nothing new about the CAPTURE
   semantics of nesting, which is §3.4's single-level derivation's territory.
9. **§8.1's differential is blind above the replication knee.** There is no
   ground truth at N = 4000, because the ground truth is what the cap refuses.
   `((a)|ab){0,4000}c` is checked by the oracle sweep and by the strategy's own
   N-independence, not by the primary instrument — the honest limit of
   "replication is the true version", stated at §5.1 and repeated here because
   it is this rung's endgame cell that sits in it.
