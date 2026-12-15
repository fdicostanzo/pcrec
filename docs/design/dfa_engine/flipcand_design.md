# [FLIP-LOSSES] design: the landmark-context FILTER (b) and pcrec's side of the seed-state skip (E)

STATUS: PROPOSED rev 0 (lane flipdesign, opus, 2026-12-15). Not yet reviewed. No build go.
ARCHITECTURE: docs/design/dfa_engine/flipcand_arch.md rev 3 (ACCEPTED after r235 + r237). This note works through that
note's "What the design step must decide" section (H1-H12) inside its site map (S1-S29), using its ids. Nothing here
adds a site the arch note did not map. Where this note narrows a conditional row of the arch note, it says which branch
it took and why.
TREE: T = 921f1eac6 (main; lane/flipdesign branched from it). No code differs from the arch note's 1f5c74b23:
`git diff --stat 1f5c74b23 921f1eac6 -- src lib cli memfn/src memfn/include` is empty. "Built at T" means the main
tree's build/pcrec, built 2026-12-15 05:25, after bc8134b68, the last code commit at or before T (`git log -1 --
src lib cli memfn/src memfn/include`).
RULINGS APPLIED (owner, 2026-12-15, verbatim): "flip-losses: agree"; "flip-recovery-shape: proceed but do a
precheck"; "flip-recovery-bar: confirm but discuss the narrowing when or if it occurs first"; "negspan-design: let's
start kit on spans ... It will do the same scalar work to start with anyway"; "flip-verify-home: agree with lean":
(b) is built NOW as a [FLIP-LOSSES] FILTER unit. It only rejects: no proof, no "search is over", no verify request.
The proof half stays [MATCH-KNOWN]'s and stays parked. OPEN and NOT needed here: `flip-flag-budget`. This note
designs no new public flag.

## Goals

Priority order for conflicts: G1 > G2 > G3 > G4.

- G1 (every caller): no answer moves. Measure: answer identity against libpcre2 10.46 on the .rxt corpus, on
  `make test-axes`, and on the 555-pattern flip population over rare, dense, lit, random-like and 512-byte-chunk
  subjects. Margin: zero differences. This includes the two named answer risks: the soundness window (T-WIN) and the
  restart rule (T-RESTART).
- G2 (bench users of DFA-hosted lookbehinds; the O-128 cells): recover the K3 per-candidate loss with (b), and the K1
  walk-stuck loss with (E). Measure: instructions:u and cycles of today's artifact against the deny artifact
  `-fno-long-lookaround-dfa` on the spike's representatives and the population. The target is the spike's reading:
  at least 48% of the K3 dense cycle loss recovered on 5 of 6 representatives ((b)), and the four walk-stuck cells
  back within x1.044 of the deny on the rare subject ((E)).
- G3 (owner, `flip-recovery-bar`): no regime slower than today beyond noise (x1.044, D206 add. 4) for either
  mechanism, judged per regime (D186). A regime that loses is NOT narrowed by this design. It goes to the owner
  first, and nothing in this note pre-designs that narrowing.
- G4 (maintainers, handoff architecture): one home per question. (b) is one new fact from the one left-context
  producer (D168 add. 4's run walk), stated on the existing PRE site. (E) is facts on the existing STAY seam, and
  the M2.1 choice moves to the kit's row (R-54). Measure: the deleted list below lands; no second producer, no second
  per-offset path, no new NEXT row.

Non-goals: the PROOF half of the context span ([MATCH-KNOWN], D161 add. 16, parked); negative lookbehind members of
(b) ([CTX-FACTS-NEG]); E's IMAGE form (H3-H5, conditional, owner lean first); the byte pick and memchr2/3 ([OPT-A]);
any SIMD form (D210); any public flag (`flip-flag-budget`).

## Design summary

1. (b) is a new pattern fact, the LANDMARK CONTEXT, LC. The landmark is the subject position the PRE site
   ASSIGNs as its hit (pattern position P: the run's position 0, or the one landmark byte the handoff's K is
   measured from). LC is a list of per-offset byte sets S_d at offsets d = -1, -2, ..., -w relative to that hit. Its
   meaning: in EVERY match whose P-occurrence lies at c, the subject byte s[c+d] exists and lies in S_d. The sets are
   relative to the LANDMARK, never to pcrec's restart. That is why the fact is independent of K, of priming and of
   re-entry. It is also why it cannot repeat the spike's k = 1 error: the spike took one byte relative to the
   RESTART.
2. One producer: the run walk (src/facts/req.c). It computes LC as the LEFT EXTENSION of the landmark
   occurrence. That extension is the left material's tail run, with its left guard (the lookbehind ITEM, D168
   add. 4), joined at equal subject offsets, then the head positions before P. One new relaxation: a BOUNDED GAP
   whose width set is W joins as the per-offset UNION over w in W, and a position stays only if EVERY w constrains
   it. That union is the SUPERSET form D168 add. 4 deferred "until a reader needs them". This is that reader. For
   `(?<=ab)c?d` it gives S_-1 = {b,c} and S_-2 = {a,b}, which covers the k+1-byte window the spike asked for.
   Positive members only: the absent cell is not built, and negatives stay [CTX-FACTS-NEG]'s.
3. Stated on the PRE site (branch B, the `context-producer-home` coordinates). The hit stays the ASSIGNed
   candidate, and LC rides beside it as a CONTEXT span: signed start, one set per position, every position in the
   CORE (a read outside the subject FAILS the candidate), VERIFY NO (a filter). The kit refuses this shape today
   (compose.c:676), so it is a kit SEAM event. Its request text is drafted below (KR-1). Up to 8 positions go over
   the seam (`MF_MAX_BACK`). Any position cut is a stated, visible omission (D161 add. 4).
4. (b)'s D186 kind: pcrec's statement is a FACT and carries no kind. Whether the kit checks a stated context at a
   hit is a CHOICE row in the kit's table (KR-1). Its first form is "check whenever stated", with per-regime
   evidence under the ruled bar.
5. (E): pcrec's side is FIXED in what it must state: the stay set of every state that passes pcrec's SOUNDNESS
   exclusions (not just the four it picks today), the fact "this is a hosted-DFA SEED state" (RM-1's membership
   accessor), the D11 view bound and the unbounded flag. What pcrec needs back is the chosen states and each one's
   form. HOW those cross is OPEN. The kit's review r238 lists five seam disagreements (DIS-1..DIS-5) between the arch
   note and the kit's spans_arch.md, and the next main session rules them (rulings file R-1). This note resolves none
   of them. For each, the (E) section states what pcrec's side needs under every reading. The skip-or-step row and
   the 192 rule's retirement are R-54's. Who owns the 4-state cap is DIS-3, OPEN. E's IMAGE form is NOT designed
   (H3-H5 stay moot until census C-E2 says otherwise, and then the owner's 2026-11-20 lean comes first).
6. Order: the fail-fast census (C-b1, C-E1, C-E2) comes first. Then the small answer-identical refactors (RM-5,
   RM-1; R-b0 for (b)). Then the kit's seam event (KR-1) and the M2.1 delegation (R-54 (3)). Then the (b) units and
   E's wiring. RM-2, RM-4, RM-7 and P-2 do NOT fire under this design (reasons in "Remodels").

## H1: (b)'s definition as a pattern fact

THE FACT. Let P be the landmark's pattern position: the position the PRE site's ASSIGNed hit stands for.
`req_pres_spans` states the hit as the run's position 0 (the RUN span) or as one member byte (a member span). The
handoff's K is measured from the same position (`req_handoff_k`). LC(P) = (S_-1, ..., S_-w), with w >= 0 and
each S_d a non-empty byte set. CLAIM: for every subject s and every match m of the pattern in s whose P-occurrence
lies at c, and for each 1 <= -d <= w, the index c+d is >= 0 and s[c+d] is in S_d. A position that some match leaves
unconstrained is not stated (its set would be all 256 bytes plus absent). The fact therefore has no absent cell.

WHAT GOES INTO IT, by reading the walk left of P:
- The lookbehind ITEM: a positive one-sided lookbehind's body, right-aligned at its cursor, offsets -h..-1 from
  that cursor (D168 add. 4, as the walk already builds it for the run's guards `lg`).
- The CONSUMED positions between the match start and P: the head positions of P's own run before position 0, and
  the tail run of the left factor where P sits in a right factor. These are necessary for the same reason the run
  is.
- Their MEET at equal subject offsets, as the walk already does for guards (`rr_cat`: "a guard only NARROWS a
  consumed position"). An empty meet is the never bit, as today.
- THE ONE NEW ROW, the gap union. A bounded optional or repeated piece G between the left material and P whose
  width set is W = {w_min..w_max}, each width with a fixed-width description (the D-arms' "one description per
  fixed-width piece"). Today it cuts the extension. Under LC it joins as LC_w for each w in W: G's own w positions
  at -w..-1, then the left material shifted by w. Then S_d = union over w of LC_w[d]. A position is kept only if
  every LC_w constrains it. An unbounded G (`*`, `+`, `{n,}`), a G without a per-width description, or more than
  `MF_MAX_BACK` (8) widths ends the extension there, stated in the trace.
- The domain rule is the walk's own: a set the run's domain does not admit (`rn_admits`) ends the extension. Positive
  lookarounds only: the walk already treats every negative lookaround as CAT's width-0 unit (D168 add. 4), so
  nothing negative enters.

WORKED (hand-worked; each K and landmark confirmed with the built compiler's `--emit-facts` at T, C-T2):
- `(?<=abc)z`, K 0, byte landmark `z`: LC = (-1 {c}, -2 {b}, -3 {a}).
- `b?(?<=ab)c`, K 1, byte landmark `c`: the lookbehind's cursor is AT P in both alignments, so LC = (-1 {b},
  -2 {a}), exact. The gap `b?` lies to the LEFT of the lookbehind's own extent, so it adds nothing.
- `(?<=ab)c?d`, K 1, byte landmark `d`. Alignment w=0 gives (-1 {b}, -2 {a}). Alignment w=1 gives (-1 {c},
  -2 {b}, -3 {a}). So LC = (-1 {b,c}, -2 {a,b}), and -3 is dropped (w=0 leaves it free). The spike's one-byte rule
  read s[restart-1] against a table derived for a seed AT the landmark. With restart = landmark - 1, that read is
  the -2 byte judged by the -1 rule. It rejected 337 of 1,950 true matches on the lit subject. LC has no restart in
  it, so this class of error has no place to occur.
- `(?<=xyz)a+xyz`, K -3: BACK has displaced, so the RUN already begins at the lookbehind's first byte. LC of that
  position 0 is the bytes left of the lookbehind: none. Census C-b1 counts the K < 0 statements. The expectation
  is that LC adds nothing on them.
- `(?<=item )done` (`lkb-pos`), K 0, run `done@0`: LC = (-1 {space}, -2 {m}, -3 {e}, -4 {t}, -5 {i}).

NEGATIVE WIDTH-1 MEMBERS: NOT TAKEN. Three reasons. (i) The owner's "Negative lookarounds only veto at FINISH"
(2026-11-06) stands uncrossed. (ii) A negative member needs the absent cell ("absent satisfies it"), and the absent
cell breaks the restart argument below (T-RESTART: an empty-past match whose excluded byte lies before the restart
point would be rejected). (iii) C28 places K1's four negative walk-stuck cells in E, not (b). The spike's own
population shows what this gives up: B shrank `(?<![^a])x` from x0.32 to x0.36, a WIN that shrank. Revisit
trigger: census C-b1 naming a negative-lookbehind cell that loses against the deny and that (E) does not recover.
It then goes to the owner as [CTX-FACTS-NEG]'s client (a ruling question, not a design default).

THE CONTROL (standing question 2). The machine reading is an independent source: a pv[]-style set read off the
emitted prime, seed and next tables over the whole window [-w, -1] (the spike's B generalised: the bytes at c+d over
the accepting paths through the landmark step). It must be a SUBSET of the walk's S_d at every stated d. A walk set
missing a byte the machine admits is a soundness defect. A machine set strictly smaller is the walk's normal
over-statement. It is built ONCE, as census C-b1's instrument, and kept as an opt-in check (`tests/lookaround/`, its
own script). It never runs inside make test (D77: no second reader until needed).

## H2: pcrec's re-entry obligation, given the fact

Branch B keeps K, the landmark move and every re-entry exactly as today (S9, S11, S25, S26 AS-IS). The only change is
WHICH hits the site returns. The restart theory's obligation (restart_theory.md §1.4, quoted in the brief): every
row lands "at or before the first start of both the true and the empty-past match".

ARGUMENT (to be checked by T-RESTART, not assumed). The scan in the NEXT block is at q in `s0` with no accept and
asks the site for a hit at or after q. Today the site returns the first hit c1. With LC it returns the first hit c'
that passes LC, and every hit c in [c1, c') fails LC.
- (True world.) A true match starting in [q, c'-K) has its P-occurrence in [start, start+K], inside [q, c'). Every
  hit there failed LC, so by the claim it holds no true match's P-occurrence. So no true match starts in
  [q, c'-K).
- (Empty-past world, s[q..n) read as a whole subject.) Take a match there with its P-occurrence at c''. Every
  stated d has c''+d >= q (the claim, read in that subject, requires the byte to exist inside it). That byte is the
  same byte in the true subject, so c'' passes LC. Therefore no empty-past match starts in [q, c'-K) either.
- So the landing c'-K (as today: moved back by K, clamped to q, UTF-8 adjusted) lies at or before the first start
  of both kinds. That is the premise Theorem 4 and the per-row guarantee read. The step that fails for a NEGATIVE
  member is the second bullet: "absent satisfies" lets an empty-past match need a byte before q that the true
  subject excludes. That is reason (ii) above.

D191 add. 3's premise ("a forward scan declines its re-entry at K < 0") on PRIMED machines: NOT on this design's path.
Branch B moves no K and does not touch BACK's `displaces` column. The question stays [L3-CONS-REENTRY]'s (r237 N-11,
ruled PLAN). Branch A is not designed. If it were ever taken, its obligation is the K-sign family's re-argument (S11)
plus the 2026-11-20 lean to the owner (arch H2).

THE VM CONSUMERS (S12, U-a). The VM attempt loop's re-entry and the hybrid's prefilter read the same PRE site, so
LC filters their hits too. The fact is a pattern fact, so the true-world bullet is engine-free. The VM has no `s0`
impersonation, so the empty-past bullet is not needed there. VM bytes move wherever LC is stated (U-a's trigger is
met by construction). Census C-b1 counts them per consumer.

## H7: the seam for (b), and KR-1

BRANCH B, chosen. Reasons: (1) It uses the ruling's coordinates (`context-producer-home`: "starting index -3") and
D161 add. 16's ("the kit's candidate stays the match START"). (2) It leaves every K site AS-IS (S9, S11, S25, S26),
so RM-4 (rows 21, 30, 24) does not fire. (3) The check sits inside the delegated search site (D146): a pcrec-emitted
check between hit and move would be a search method on pcrec's side (D157 is facts only). (4) Branch A is
[L3-CONS-REENTRY], which carries the owner's open 2026-11-20 lean.

WHAT CROSSES. On the PRE site's landmark presence entry (the RUN span, or the one member span the handoff keys
on), ONE context span in D172's span shape (D172: signed start, one set per position, the core rule, verify;
memfn.h's window-site contract states it): start = -w, len = w, sets S_-w..S_-1 (all 256 allowed for an interior
free position, never at the ends), CORE = every position (a read outside [0, n) fails the candidate), VERIFY NO
(every match satisfies it; the kit may use it or skip it). Reads below the attempt's `lo` but at or above 0 are
legal reads: lookbehind context precedes the search start. The kit never floors them at `lo`. That floor is the
RUN's `omin` rule, a different fact.

WHAT COMES BACK. The ASSIGNed hit: the least hit at or after `lo` whose context span holds (or holds unchecked if
the kit's row skips the check). A miss is NOMATCH, as today. Nothing new comes up. pcrec reads the hit exactly as
today, at entry and at re-entry.

THE BOUND. `MF_MAX_BACK` = 8 bounds a window term's offset (no stated trigger). pcrec states the 8 positions nearest
the landmark and cuts the rest, as a stated omission: the MFPRES record gains `ctx_w` (stated) and `ctx_cut`
(dropped), APPENDED after its last field (S23, r237 N-2: run_deleg_sites.sh check 5 parses MFPRES, c10 re-pinned in
the same unit). Register row 10's kit half ([MEMFN-UNBOUNDED-SPANS]) fires only if census C-b1 counts a mover that
needs more than 8.

THE TRACE. MFPRES and MFWSTMT APPEND the context span (its start, its sets as the existing `sets` field prints
them, `ctx_cut`) and, while there, the missing `omin` (r237 N-2). They append, never insert.

`kit_pres_picks` (register row 40): KR-1 asks whether a stated context moves the kit's pick of the landmark span.
pcrec states the context on the landmark span only. A pick away from it drops the context (it is relative to that
span), and the kit says so in its reply.

## (E): what pcrec sends and what it needs back (R-54's first consumer)

THE KIT DESIGNS the class-run site and its skip-or-step row (R-54 (1)-(3); its arch note spans_arch.md, kit review
r238). This section designs only pcrec's side of the existing STAY seam (S29) and pcrec's consumer of the reply
(H12).

WHAT IS FIXED on pcrec's side, whatever the DIS rulings say:
- THE STAY SET of each stated state, from the ONE pure-stay primitive (RM-5; owner MAIN, rulings R-1; today
  `stay_set`, emit_dfa.c 5574).
- THE SEED FACT: q is a non-`s0` value of the primed or seeded start-index column (RM-1's membership accessor, the
  image's plain form). This is a FACT ("this state is reached only by a seed, so it holds look-behind context
  only"), never a hint. It is what lets the kit's row tell the C28 seed states apart from [OPT-3-RUNEND]'s general
  self-loops, whose short runs are the known hazard (opt3_dfa_scan_measurement §7, D13).
- THE BOUND, D11 rule 1 ("bound every skip at n-1, not n"), carried today as the view's `more` hook. Unbounded is
  always true for a DFA self-loop.
- THE SOUNDNESS EXCLUSIONS stay pcrec's, exactly today's three: the accept varies with the next byte
  (`state_acc_varies`, D11 rule 1's hazard); the state carries a scan edge (`scan_span != 0`, [OPT-5]); the prefilter
  owns `s0` (`DfaDir.prefilter_owns_start`). A declined state is never offered, and the trace names it with its
  exclusion so the population is visible (K35). States with an EMPTY stay set are not offered either. Rule 2 ("every
  position a skip passes has the same state") holds by the self-loop. The IMAGE form, where the state changes inside
  the run, is not designed, so H4 is moot.
- WHAT pcrec EMITS once the choice is known, per chosen state, as today: the stay table (`emit_stay_table`), the
  entry guard, the accept store and the brace (`dir_fwd_skip`/`dir_rev_skip`). The form-time check (b) ("state %d
  carries both a stay skip and a scan edge") reads the chosen list from wherever the DIS-2 ruling puts it, not
  from a pcrec pick.

THE OPEN SEAM QUESTIONS (rulings R-1: review r238's DIS-1..DIS-5, ruled by the next main session; this note decides
NONE of them; each line states what (E)'s pcrec side needs under each reading):

| DIS | the question | reading | what (E)'s pcrec side needs under it |
|---|---|---|---|
| DIS-1 OPEN | the STAY fact's form (owner question `exit-set-form`, spans_arch.md; D187) | (i) R-54's wording: STAY as a 256-entry table AND EXIT as a short list when \|EXIT\| <= 3 | pcrec derives both from RM-5's primitive in one place, and the short list is a second spelling pcrec must keep consistent (a D187 tension the ruling owns) |
| | | (ii) the kit note: STAY ONCE; EXIT and the list are the kit's derivations | pcrec states the set only. Nothing else changes on pcrec's side |
| DIS-2 OPEN | how the chosen states reach pcrec before it writes tables and the dispatch chain (at T `pcrec_memfn_emit` returns no reply outside PCREC_CAND_TRACE, memfn_sites.c 978-991) | (A) the arch note's "none new" (gen states facts, the kit renders) | not buildable as stated (r238 SEAM-1): pcrec would still pre-pick. E would need one of B-D |
| | | (B) define-then-read (`pcrec_memfn_define`/`_defined`, the PF precedent; spans_arch.md) | a define per offered state and a read of which ones the row kept. r238: `mf_art_end` fails on a defined, never-used handle, so pcrec needs the kit's answer on how a declined define is released |
| | | (C) a per-state verdict through the existing PURE `mf_ask` (5 pcrec callers at T; a kit ROW event) | pcrec asks once per offered state, and keeps the ORDER and the CAP (so DIS-3 is decided with it). pcrec needs a stated order/tie key (r238 F5) |
| | | (D) a per-machine plan call (new call, a seam event; the A-PLAN shape) | pcrec offers every state of one form in one statement and reads back an ordered list. It needs `mf_result` (or a new reply) to carry the list, which it cannot today |
| DIS-3 OPEN (coupled to DIS-2) | who owns the 4-state cap | (i) the cap moves to the kit with the choice (the arch note's Scope and What-is-deleted: `pick_skip_states` deleted WHOLE) | pcrec sizes `skip[]`/`nskip` from the reply's stated bound, never a literal |
| | | (ii) the cap is pcrec's per-step DISPATCH cost, stated as a budget the kit's row reads (the kit note's S3/H1) | pcrec states the budget as a fact. If it is a new knee row, `--list-limits` and the limits_check manifest move (not byte-identical) |
| | | (iii) pcrec states the per-arm dispatch COST as a fact, and the kit decides the count (r238's third reading) | pcrec needs a measured per-arm cost (a census item: none is measured today) |
| DIS-4 OPEN | the frame round trip (callbacks `adv_member`, the opaque `.u`, C-text hooks still cross) | facts cross as data, and the frame as hooks (the arch note's "FRAME: no") vs naming what still crosses | either way pcrec's hooks for the stay table read and the accept store stay. The ruling decides only what the round-trip column says |
| DIS-5 OPEN | the walker kind and the bound: STAY facts (the arch note, this note's "fixed" list) or a separate field (the kit note's FU-1) | either | pcrec states the same two facts. Only their carrier differs |

ORDER. The M2.1 delegation (R-54 (3): byte-identical, or a declared mover list) lands BEFORE any seed state the 192
rule declines is admitted. Its shape waits on DIS-2/DIS-3. E's wiring is then only (i) the seed fact on the
statement and (ii) the kit's row admitting seed states below 192 stay bytes, a CHOICE (D186) with the per-regime
plan below. Today the 192 rule declines all four C28 cells (premise test).

THE IMAGE FORM (arch general form 1(ii)) is NOT designed. Census C-E2 counts the walk-stuck members the per-state form
leaves stuck (C28 names `\w*(?<=\w\w)\b` and the `(?<=ab)z|\bw` alternations as candidates: their seed states stay
on 62-63 bytes or alternate). If C-E2 finds a mover there, the 2026-11-20 lean goes to the owner BEFORE any design.
H3, H4, H5 and H11 stay moot until then, and RM-2, S6-S8, S19, S27 and S28 stay AS-IS.

## D186 kinds and the per-regime evidence plan (H6)

| change | kind | bar | who owns the row |
|---|---|---|---|
| LC stated on the PRE site ((b) units b1, b2) | a FACT; no kind. Bytes move only where the kit's row uses it | answer identity; no regime slower beyond noise once the kit renders it | pcrec (fact); kit (render) |
| the kit checks a stated context at each hit | CHOICE: a row in the kit's choice table ("context stated -> check"), condition on stated facts | D186 per regime; a losing regime goes to the OWNER before any narrowing | kit (KR-1) |
| M2.1 delegation (R-54 (3)) | refactor: byte-identical or a declared mover list | identity or the declared list | kit + pcrec |
| E: admit `forward-seed` states below 192 stay bytes | CHOICE: R-54 (2)'s skip-or-step row | D186 per regime; owner before narrowing | kit (R-54) |
| RM-5, RM-1, R-b0 | refactor, no-mover | byte identity (emit_sweep both bases) | pcrec |

THE REGIMES, all five for every change (D186 add. 2; the arch note's H6 list): rare (the census's 200 KB rare
subject), dense (the census's, which flatters (b): its generator strips the lookbehind's letters), LIT (uniform over
the pattern's literal letters plus space: the regime that exposed the k = 1 defect, and the fair K3 reading),
RANDOM-LIKE (uniform bytes 0-255), and 512-BYTE CHUNKS (the per-call cost: the same subjects cut into 512-byte
calls). Both layers (D147): the scalar default is the bar (D210), and the SIMD layer is reported beside it, never
counted as a recovery. Metric: instructions:u for the population (deterministic, 6 threads allowed), and cycles:u
for the representatives, `perf stat -r 5`, `taskset -c 7`, under `scripts/boxlock run`. The two are never mixed in
one comparison (r237 N-3). Bench cells: O-128's `run-nlb-ab-cd4` and `reach-dense`, and the jitloss `lkb-pos` (if
it moves, docs/spec/tuning.md §2.57's table moves in the same change, D80).

THE VERDICT RULE, frozen here before any data (D206 add. 4). A cell LOSES when its new/today ratio exceeds x1.044
(cycles) or x1.010 (instructions:u, deterministic). A regime LOSES when any of its cells loses. A losing regime is
written up (cells, ratios, mechanism counters) and goes to the owner for DISCUSSION, as the agenda the arch note
lists ((i) the combined cost, (iv) one pattern on two subjects). No narrowing is designed, proposed in a row or
built before that discussion. A regime with no loss and at least one recovered cell is a pass.

COMBINED COST (agenda item (i)). The spike's BEP cost came from "the B check runs at every seed-state skip": the
spike's E jumped to the next landmark THROUGH the B check. The restated E does not call the PRE site: a stay skip
stops on EXIT bytes and steps on. So the two mechanisms do not compose at a hit. The interaction is re-measured
(cell set "b+E") rather than assumed absent.

## The fail-fast census the build go names (D191 add. 1)

About one hour, before any code commit. Each item has its instrument and its stop rule. The rule is frozen here.

- C-b1 ((b) population and movers). Instrument: a scratch script that derives LC from the emitted tables (the
  CONTROL's machine reading, over [-8, -1]) for every PRE-site statement in the 555-pattern population and in the
  corpus's handoff and FIRST-slot compiles. Counts: statements gaining at least one position, by K sign and by
  consumer (DFA handoff entry and re-entry, VM attempt re-entry, hybrid), positions cut at 8, the information bits
  per statement (`pcrec_req_info`'s 8 - ceil(log2 |S|)), and negative-lookbehind cells left uncovered. The
  performance mover: the spike's hand-edit method, extended from its one-byte form to the [-w, -1] window form, on
  the K3 representatives and on the K > 0 handoffs (`(?<=ab)c?d`, `b?(?<=ab)c`, `(?<=qz)x?a:`,
  `(?<=ab)\d{4,8}c`), instructions:u, all five regimes. STOP if no statement gains a position with information
  > 0, or if no cell moves beyond the instruction floor in any direction.
- C-E1 (E run lengths, the R-54 row's input). Instrument: the emitted C of every primed machine with a non-`s0` seed
  state staying on 32-191 bytes (C-T5: 18 machines at T), instrumented to count run lengths per seed state, on the
  five regimes plus the bench's subjects for the O-128 cells. Output: a run-length histogram per consumer
  (`forward-seed`, and `forward` for comparison), handed to the kit for R-54 (2). STOP (for E's wiring only, not for
  the M2.1 delegation) if no seed-state run is longer than the [OPT-3-RUNEND] break-even (runs of 2-6 bytes pay a
  ~19 c mispredicted exit).
- C-E2 (the image-form trigger). Over the walk-stuck members (the spike's 8, plus any C-E1 machine whose seed states
  alternate): how many does the per-state form leave stuck (table steps still close to the subject length with the
  per-state skip hand-edited in)? Zero means the image form stays out. Non-zero goes to the owner first.

## Small answer-identical refactors the go lists (D191 add. 2)

None needs its own go. Each lands before its feature unit, byte-identical, with the gate the arch note states
(scripts/emit_sweep.py at both bases, `--extra='-e utf8'` and the start arms, the deny arm
`-fno-long-lookaround-dfa`).
- RM-5 (S29, S16; register row 52; OWNER MAIN, rulings R-1; r238's RM-A is this unit: one unit, one owner): ONE "is
  this edge a pure stay" primitive. The inline self-loop tests route
  through it. It lands for E, because the STAY fact is its answer. It carries a NEW anchor (the arch note: `stay_set`
  carries none) with a stay-skip witness. The sabotage row is named below.
- RM-1 (S5): the plain seed-image iterator and the image-MEMBERSHIP accessor (membership only, never freshness),
  joining `unanch_start`, `reseed_cell_accepts` and `dfa_form_derive`'s precondition (8) loop at byte identity.
  E's walker kind is its fourth caller. Precondition (8)'s internal-error text keeps its atom-major order. It has
  one plant per joiner (arch RM-1), and an ACCESSOR row in tests/core/start_readers.tsv with
  `start_readers_check.py` run.
- R-b0 ((b), NEW, S10): `req_pres_spans` builds the landmark's presence entry through one constructor (today the
  RUN and member entries are filled inline), so the context span attaches at one place for both shapes. Byte- and
  statement-identical. Its checks are the anchors in `req_pres_spans` (S1101, S1102, S3048, S3412).
- NOT fired, each with its reason. RM-4: branch B moves no K site. RM-7: gen reads LC, a NEW walk output stored as a
  fact, not the item. The item keeps one reader site, the run walk in req.c, so D168 add. 4's "second reader"
  event does not fire. [CTX-SIDES-PRODUCER] still owns it. If the review reads LC as the item's second reader,
  RM-7 is separable (no-mover, S-M) and rides first. RM-2 and P-2: no image form, no NEXT row. The M2.1 delegation
  is [CLASS-RUN-SKIP]'s unit, not a refactor of this go. It is listed in the go as a prerequisite.

## Units and their landing order (for the go; ids at the go)

1. Census C-b1, C-E1, C-E2 (report; no code).
2. RM-5, RM-1, R-b0 (pcrec; byte-identical).
3. Kit: KR-1's seam event (MF_SITE_ABI step; the reader list found by grep in that change, D94). R-54 (1) + (3): the
   class-run site and the M2.1 delegation.
4. (b)1, pcrec: the LC fact from the walk WITHOUT the gap union (K = 0, and K > 0 with no bounded gap right of the
   lookbehind's cursor). A new PF_FACT row and its `--emit-facts` line (docs/spec hunk for the facts listing, D80).
   It is stated on the PRE site, with the MFPRES/MFWSTMT append, the c10 re-pin and a `--harness=` lever that
   withholds the statement (D195: a test-only lever. No public bit is designed: `flip-flag-budget`). Program bytes
   move where the kit renders the check: D207 (B) re-pin at the same abi, an abi step only if a stamp or interface
   byte moves (none planned, H10).
5. (b)2, pcrec: the gap-union row (the SUPERSET form), separately gated because it carries T-WIN's k > 0 risk.
6. E wiring: the seed fact on the STAY statement (its carrier per DIS-5). The kit's row admits seed states under
   R-54 (2)'s evidence. The delegation's shape waits on DIS-2/DIS-3 (OPEN, rulings R-1).

## Answer-risk tests

- T-WIN (the soundness window). Answer identity against libpcre2 on: the K > 0 handoffs at T (`(?<=ab)c?d`,
  `b?(?<=ab)c`, `(?<=qz)x?a:`, `(?<=ab)\d{4,8}c`, `[a-z]?[a-z]a(?=bc)`, `[0-9]?xyz(?=abc)`), on lit subjects; a
  generated family `(?<=L)G P` with L a 1-4 byte literal or class, G in {`x?`, `x{0,2}`, `(?:x|yz)?`, `[a-c]{1,3}`},
  P a literal; subjects over L∪G∪P∪{space}, every start offset. Subject edges: the landmark at index < w (`z`,
  `bcz` for `(?<=abc)z`); a start offset inside the context (`abcz` from 1, 2, 3); a context read below `lo` but
  at or above 0; UTF-8 landmarks (`(?<=é)x`, multi-byte context). The expectations are libpcre2's, via
  tests/lib/p2gen.py. They land as .rxt rows (one per distinct shape) with the pin regeneration.
- T-RESTART (the restart rule). The restart theory's bounded check (checkers_model/restart: `rscheck.py` against
  `rsoracle.c`), extended with LC as a filter on the NEXT row's hits. It asserts, at every rejected hit, that no true
  and no empty-past match has its P-occurrence there (the H2 argument's two bullets, checked per subject), and
  that the answer is unchanged. Pool: T-WIN's family plus the must-stay-green witnesses (`(?<=ab)c?d`,
  `(?<=foobar)\d*x`, K182's `(?<!b)XYZ(?:bXYZ)*c`, D148 add. 3's `(?<=\w) *a` / "x a"), and consecutive hits
  closer than K + w (`(?<=ab)c?d` on `abdabcd`).
- T-POP. The 555-pattern population: answer identity on all five regimes (match count and span checksum, the spike's
  method). The .rxt corpus via make test. `AXES="--engine=dfa"` over the touched files, with no UNDOCUMENTED refusal.
- E's tests are R-54's (the kit's) plus pcrec's: answer identity on the population and the corpus after the
  delegation and after the wiring. A stay skip the table does not license is a wrong answer the differential sees.

## Sabotage rows (by name; ids at the go)

Each has a witness that must reach its site ([MECH-REACH]; `REACH_ONLY=1 bash tests/mech/run_sabotage_matrix.sh`)
and anchors re-checked by `scripts/m6read_check_sab_anchors.py`.
- `lc-relative-to-restart`: LC computed relative to the restart (landmark - K), not the landmark. Witness
  `(?<=ab)c?d` on a lit subject. This replays the spike's defect.
- `lc-gap-one-width`: the gap union takes only w_max (or only w_min). Witness `(?<=ab)c?d`.
- `lc-offset-shift`: the item placed one offset left. Witness `(?<=abc)z`.
- `lc-keep-free-position`: a position that some width leaves free is kept with the other widths' union. Witness
  `(?<=ab)c?d`'s -3.
- `lc-core-off`: a context read outside the subject passes instead of failing. This makes the filter weaker, so it
  is a REACH-only row with a counting witness (it cannot turn an answer red; it is named so the core rule's site
  has an anchor).
- `lc-union-into-set`: a union (not exact) position meets the run's SET as a consumed byte (CAT-SET). Witness
  chosen at the go, a pattern whose union is one byte where exact reads would differ.
- `lc-trace-insert`: the MFPRES field is inserted, not appended. run_deleg_sites.sh check 5 goes red.
- `stay-primitive-neighbour` (RM-5): the pure-stay primitive answers for the wrong state. Witness: a stay-skip
  pattern (`.*=.*`, the M2.1 case).
- `seed-kind-all` (E): every state is stated `forward-seed`. It is red where the kit's row admits a non-seed
  short-run state. The witness is named with R-54's row.

## Kit requests drafted (the manager files them; this lane writes none into memfn/docs/)

KR-1 (new request, or an amendment to R-53 if the kit reads it as R-53's statement read as a check):

> **R-n (main, DATE): a LANDMARK CONTEXT span on the PRE site's presence entry (a filter; design first).**
> **Customer:** [FLIP-LOSSES] (b), owner "flip-verify-home: agree with lean" (2026-12-15): build the candidate
> pre-check NOW as a FILTER (reject only: no proof, no search-is-over, no verify request). The spike measured it
> recovering 48-57% of the K3 dense cycle loss on 5 of 6 representatives (docs/dev/lanes/flipspike_report.md (b)).
> **Semantic operation (facts, D157):** pcrec states, on the landmark presence entry the site ASSIGNs (the RUN span
> or the one member span), ONE context span in D172's span shape relative to the ASSIGNed hit c: start -w (1 <= w <=
> MF_MAX_BACK), len w, one byte set per position, every position in the CORE (c+d outside [0, n) fails the
> candidate), VERIFY NO (every match satisfies it; you may check it or skip it). Reads at or above 0 but below the
> attempt's `lo` are legal (lookbehind context precedes the search start; the RUN's `omin` floor does not apply).
> The ASSIGNed hit becomes the least hit at or after `lo` whose context holds, when you check it. A miss is NOMATCH,
> as today. Nothing new comes up.
> **Today:** compose.c refuses it (a member span's `omin` below 0, one term only, term offset 0, no window).
> presence.c's floor reads the RUN span only. `MF_SPAN_CONTEXT` exists as a renderer-interface class (MLINE's
> `{\n}` stop) and is refused from a host.
> **Asked:** (1) the vocabulary: a context span on the presence entry, or R-53's per-position byte-set statement
> read as a CHECK (is this the same statement path? goal: no second per-offset path); a SEAM event with its
> MF_SITE_ABI step, or a ROW event if the vocabulary already carries it. (2) A CHOICE row (D186): check a stated
> context at each hit, condition on stated facts (e.g. the context's information bits), with per-regime evidence
> (rare, dense, lit, random-like, 512-byte chunks; scalar the bar, D210). `flip-recovery-bar` binds: a losing
> regime goes to the owner before the condition narrows. (3) Does a stated context change which span
> `kit_pres_picks` takes? (A pick off the landmark span drops the context, which is relative to it. Say so in the
> reply.) (4) The trace: pcrec appends `ctx_w`/`ctx_cut` to its MFPRES/MFWSTMT records. Say whether the kit's
> trace names whether it checked.
> **Trigger (D77):** met (fliploss1's K3 class, 37 cells; flipspike's population, 20 of 23 dense losses recover
> at least 50% of instructions).
> **Priority:** after R-54's M2.1 delegation if the kit must order them; the two are independent.

KR-2 (amendment to R-54, pcrec's statement for its first consumer; file it only AFTER main rules DIS-1..DIS-5, rulings
R-1. The bracketed parts are the ones those rulings fill):

> **R-54 amendment (main, DATE): what pcrec states on the STAY seam for (E), and what it reads back.** Per DFA form,
> for every state passing pcrec's soundness exclusions (accept varies with the next byte; carries a scan edge;
> prefilter-owned `s0`) with a non-empty stay set, pcrec states: the stay set [DIS-1: once, or with EXIT's short
> list when |EXIT| <= 3]; the SEED fact (q is a non-`s0` value of the start-index column: look-behind context only)
> and the D11 rule-1 bound (the view's `more`), unbounded [DIS-5: as STAY facts or in a separate field]. Declined
> states are not offered, and pcrec's trace names each one with its exclusion. pcrec reads back the chosen states
> and each state's form [DIS-2: through define-then-read, a per-state `mf_ask` verdict, or a per-machine plan call]
> [DIS-3: the cap is yours, pcrec's stated budget, or yours from a stated per-arm cost]. pcrec emits per chosen state
> the stay table, the entry guard, the accept store and the brace, and its form-time check reads the chosen list.
> Census C-E1 (run-length histograms at seed states and at other self-loop states, five regimes plus the O-128
> bench subjects) is delivered to you before your row's design closes. Today's numbers: of 266 primed machines in
> the 555-pattern flip population, 18 have a non-`s0` seed state staying on 32-191 bytes and 229 on at most 31. All
> four C28 cells (127, 127, 52, 128 stay bytes) are declined by today's 192 rule.

## Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: RELEVANT. Five regimes (above), both layers with scalar the bar, instructions:u for the
   population and cycles for the representatives (never mixed), the 7700X dev box (Zen 4), gcc 15.2, glibc memchr
   counted as the scalar layer (R-54 (1)). A different regime CAN flip a decision: that is exactly the
   `flip-recovery-bar` case, and it goes to the owner. This note measured only compile-time facts (C-T1..C-T5).
2. Independent control: RELEVANT. (b)'s sets are checked against the MACHINE reading (emitted tables), a different
   source from the AST walk. Answers are checked against libpcre2, never pcrec. T-RESTART's verdict comes from
   rsoracle (libpcre2). E's stay sets are checked by the answer differential: an unlicensed skip is a wrong answer.
   Populations are counted by script (C-b1, C-E1, C-T4, C-T5), never by name. Each sabotage witness's reach is
   checked ([MECH-REACH]).
3. What moves when the data is regenerated: the census moves with the corpus. Program bytes move where the kit renders
   LC and where R-54's row admits seed states: D207 (B) re-pin, no abi step planned (H10: no new stamp). The new
   PF_FACT row moves the `--emit-facts` listing (a spec hunk, D80). If `lkb-pos` moves, tuning.md §2.57's loss
   table moves. R-54's row constants are the kit's (its measurements, its abi rule).

## Arch H-items: disposition

H1, H2, H6, H7, H8 (as census C-b1, C-E1, C-E2), H9 (no public bit; `--harness=` lever for (b); E's lever is the
kit's) and H10 (no stamp): decided above. H12 (pcrec's consumer of the reply): its fixed part is decided above, and
its carrier and cap are OPEN with DIS-2/DIS-3 (rulings R-1), each reading's needs stated in the (E) table. H3, H4, H5, H11: MOOT (image form not designed; trigger C-E2 plus
the owner's lean first).

## Today numbers (each with its command, at T)

- C-T1 (premise, C28 re-run): `build/pcrec -p rx --features all -e utf8 -o F --pattern P` for the four negative
  lookbehinds, parsed by `$PCREC_TMPDIR/scratch/flipdesign/stay.py`. Non-`s0` seed state 1 (premultiplied 13)
  stays on 127, 127, 52 and 128 bytes. `_stay[256]` tables: 0 in all four. `pick_skip_states` takes a state only if
  `stay > bestcnt` with `bestcnt = 191` (emit_dfa.c 5511, 5563).
- C-T2: `build/pcrec --features all --emit-facts --pattern P`: `(?<=ab)c?d` gives REQ_BYTE 100, HANDOFF 1;
  `(?<=abc)z` gives REQ_BYTE 122, HANDOFF 0; `(?<=xyz)a+xyz` gives RUN `78797a61@2`, HANDOFF -3; `b?(?<=ab)c` gives
  REQ_BYTE 99, HANDOFF 1; `(?<=item )done` gives RUN `646f6e65@0`, HANDOFF 0.
- C-T3: the emitted handoff for `(?<=ab)c?d` moves back by one (`handoff_position -= 1` under
  `handoff_position - search_from > 1`), and `(?<=abc)z` by zero.
- C-T4: `awk -F'\t' '$4=="handoff"' docs/dev/lanes/fliparch_evidence/pop_at_T.tsv | wc -l` gives 202. With
  `$9 ~ /\(\?<=/` it gives 153 (150 with no `(?<!`). Without a positive lookbehind: 49. By K, `awk ... {print $5}
  | sort | uniq -c`: 0: 177; 1: 6; 2, 3, 4: 1 each; -1: 1; -2: 4; -3: 9; -4: 2. The population file is the arch
  note's, compiled at 1f5c74b23 (code-identical to T).
- C-T5: `python3 -I $PCREC_TMPDIR/scratch/flipdesign/seedcensus.py $PCREC_TMPDIR/scratch/fliparch2/ek` (the 555
  artifacts at 1f5c74b23) gives 266 primed machines. Best non-`s0` seed-state stay: 0 for 14, 1-31 for 229, 32-127
  for 17, 128-191 for 1, 192+ for 5. Non-`s0` seed states overall: 1,037 with stay 0, 370 with 1-31, 17 with
  32-127, 1 with 128-191, 5 with 192+. Artifacts with any `_stay[256]` table: 3.
