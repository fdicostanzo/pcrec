# [FLIP-LOSSES] design: the landmark-context FILTER (b) and pcrec's side of the seed-state skip (E)

AMENDED 2026-12-20 (lane unit4fix, review r258's manager rulings; marked `[r258 Fn]` inline, the rev number
unchanged): (b)1's STAGED omissions recorded (H1 "STAGED IN (b)1"), the built exactness of a nested pair and the
zero-vs-unit split (EXACTNESS), the fact-listing and listing-reason sabotage rows named as what they are, and the abi
step's owner (Units 4.2).

STATUS: PROPOSED, rev 2.4 (lane fliprev3, 2026-12-18): applies review r249's ruled findings
(docs/dev/reviews/2026-12-18-r249-fliprev2-sound.md), each at sentence level, marked `[r249 Fn]` inline. F1: THE
PLACEMENT RULE's branch choice, and THE ALIGNMENTS' width group, are per INSTANCE (per repeat COPY), never per IR node,
and THE BOUNDS counts them per instance. F2: a description position that merges same-width positions of different
branches places per MERGED BRANCH. F3: unit 2d's restored `rep` arm keeps row 1's predicate `runs.maxw == 0`, as
`zero` does, with its witness `xy(?:a{0})*zw` in the restore gate. F4: alternation keys are numbered over the whole
tree. It also RECORDS the two rulings r249's ruling section records (F7 (B)'s second override under `restore=zero`;
the placement listing spelling), and applies r247's CHECKS-1 design sentence to unit 2c (`seedit-unanch-rows` is
DETECTED by a byte witness; the `\G` opt-in is the named constructor `pcrec_dfa_seed_iter_g`). No new mechanism: the
fact's columns are unchanged; LC's own IR walk resolves each path pair per instance. Spliced against libpcre2
("Answer witnesses", REV 2.4 table). Per finding: docs/dev/lanes/fliprev3_report.md.
Rev 2.3 (lane fliprev2, 2026-12-18): applies every FIX-NOW and DOC disposition of review r248
(docs/dev/reviews/2026-12-18-r248-fliprev-design.md) as the manager ruled them, and the manager's R-a and R-b. The
answer-level changes (marked `[r248 Fn]` inline): the EMPTY clause covers an empty consumed extent (F1); ONE PLACEMENT
rule, carried by the lookbehind-descriptions fact, says which lookbehinds an alignment places (F2: its own branch path,
never under a zero-admitting repeat, never under an enclosing negative lookaround, counted in THE BOUNDS); "placed at an
offset" is the offset INTERVAL (F3); positions are BYTE positions (F4); the fact's `A_CTX` selection is the PREV row
exactly (F12); the bound counts per WIDTH GROUP (F17). Each is spliced against libpcre2 ("Answer witnesses", REV 2.3
table: 17 rule rows, 0 diffs each; every wrong reading red). R-b: the lookbehind-descriptions fact LANDS IN UNIT 4 with
LC; unit 2d is the byte-identical rule refactor only (F6), with the rule's `A_REP` decision asked once and the restored
`empty` arm overriding it as its own write (F7 (B)). R-a: the per-kind RULE is desc.c's, the DERIVATION a named
src/facts owner FILE, desc.c stays the carve-out (F18, F23). The arch note gains a dated addendum for RM-7's site map
(R-c). Per finding: docs/dev/lanes/fliprev2_report.md. The next step (r248 ruling): a SIZED soundness re-check, one
opus critic, on the P(e) and placement text before unit 4 is ready; 2d may build first.
Rev 2.2 (lane fliprev, 2026-12-18): unit 2d (arch RM-7) and everything resting on it follow the
owner's ruling `item-home` (D168 add. 5, option (b)): the lookaround ITEM stays the run walk's private data in
src/facts/req.c (nothing of it moves; S3372, S3373, S3376, S3377, S3378 stay put), and LC reads the lookbehind bodies'
width groups from one stated fact built by desc.c's rule instead ("THE LOOKBEHIND DESCRIPTIONS AND RM-7", H1). Rev 2.2
also folds in what the build lanes found (F1-F4: the nine `term[0]` readers, S459, the `\G` witness of 2c, scanedge.c's
three spellings) and the unit states: 2a and 2b LANDED (main d8f9ea6b9); 2c BUILT (lane/flipref2, under review r247);
2d re-specified here, not built. The rest of rev 2.1 is unchanged. Build go: D212 add. 1 (census flipcen: C-b1 and
C-E1 PROCEED).
Rev 2.1 (lane flipdes21, 2026-12-15), from r244. Review r244
(docs/dev/reviews/2026-12-15-r244-flipcand-design2.md) found rev 2 READY WITH LISTED TEXT FIXES; this revision applies
its FIX-NOW and DOC items as the manager ruled them (the review's closing "Manager's rulings"). The answer-level
changes are two sentences, each proved by a splice drill against libpcre2 ("Answer witnesses", rev 2.1 table): an
UNBOUNDED piece or a WALL between a position and a context byte ENDS the map there (r244 F1), and a NEGATIVE lookbehind
constrains nothing in its alignment while the alignment still counts (F2). The rest: one verdict per outcome (F8, F9),
RM-7's shape stated as this design's decision under arch H1 (F10), unit bookkeeping (F4-F7, F14), the bound's own
count (F3), the EXACT rule (F11), records (F12, F13), and two sections for the build go ("Census and size of the
build", "Small refactors"). Status stays PROPOSED until the owner's go. No further critic round (r244 ruling).
Earlier: rev 0 (lane flipdesign) left DIS-1..DIS-6 open; rev 1 applied D211; rev 2 (lane flipdes2) disposed r242.
ARCHITECTURE: docs/design/dfa_engine/flipcand_arch.md rev 3 (ACCEPTED after r235 + r237). This note works through that
note's "What the design step must decide" section (H1-H12) inside its site map (S1-S29), using its ids. Until rev 2.2
nothing here added a site the arch note did not map; under D168 add. 5 three are added (item (5) below): two at unit
2d, one at unit 4 (rev 2.3, R-b; rev 2.2 said "2d adds two" and listed three, r248 F6). Where it
takes one branch of a conditional row, it says which and why. Rev 1's
R-b0 (a remodel the arch note did not list) is WITHDRAWN (r242 F19). FIVE arch-note places this design departs from
are reported for the arch note's owner (the manager aligns them; the note is not re-checked, r244 ruling), not designed
around: (1) "What is deleted" still retires `pick_skip_states` (D211 DIS-3 keeps it); (2) arch RM-1's
"`dfa_form_derive` is touched at its skip-selection call only" (its `s1g` read moves into the iterator, r242 F11);
(3) the image-MEMBERSHIP accessor, which the arch note puts in arch RM-1's unit, lands at E's wiring, its first reader
(r242 F3 ruling; r244 F12); (4) S15 WIDEN, general form 2 and arch RM-7's shape: this design DECIDES arch H1's
superset-form question as NO (every stated set stays exact per width group; LC's union is reader-local), "THE LOOKBEHIND
DESCRIPTIONS AND RM-7" below (r244 F10; rev 2.2 keeps the decision); (5) RM-7's SITE MAP under D168 add. 5 (rev 2.2;
split by unit in rev 2.3, R-b): S15 (req.c's item) is AS-IS, not moved; unit 2d touches desc.c (the piece
description's per-kind rule and the byte alphabet, beside `pcrec_ph_node`) and req.c's description writes (they read
that rule; the item's lines are not among them); unit 4 adds one NEW derivation owner FILE under src/facts/ with its
facts.def row (the lookbehind-descriptions fact, R-a). None of the three is in the arch note's body; its dated
addendum (R-c, rev 2.3) maps them as S30 (desc.c), S31 (req.c's writes) and S32 (the owner file).
NAMES: "arch RM-1" is flipcand_arch's RM-1, the plain SEED-IMAGE ITERATOR (pcrec, S5). "kit RM-1" is spans_arch.md
rev 3's RM-1, THE M2.1 DELEGATION (R-54 (3), [CLASS-RUN-SKIP]'s first unit). D211's two uses of "RM-1" (DIS-5's
"rides RM-1", row 52's "else fires at RM-1") mean kit RM-1. An unqualified "RM-1" does not occur below (r242 F3).
TREE: T = 921f1eac6 for rev 1's compile-time numbers (code-identical to main 5db3bfe8b and to this lane's base
9b62e8f8f: `git diff --stat 921f1eac6 9b62e8f8f -- src lib cli memfn/src memfn/include` is empty). "Built at T" means
the main tree's build/pcrec, built 2026-12-15 05:25, after bc8134b68, the last code commit (`git log -1 -- src lib cli
memfn/src memfn/include`). Rev 2's drills used that same binary.
RULINGS APPLIED (owner, 2026-12-15, verbatim; D212 records the last three as addenda to D186 and D161 add. 16):
"flip-losses: agree"; "flip-recovery-shape: proceed but do a precheck"; "negspan-design: let's start kit on spans ...
It will do the same scalar work to start with anyway"; "flip-recovery-bar: confirm but discuss the narrowing when or
if it occurs first"; "flip-verify-home: agree with lean": (b) is built NOW as a [FLIP-LOSSES] FILTER unit (reject
only: no proof, no "search is over", no verify request; the proof half stays [MATCH-KNOWN]'s, parked); "flip-flag-
budget: agree with lean. In particular we should do the flag cleanup next session": no public bit at design time; a
mechanism still slower after the owner discussion waits for [FLAG-DEMOTE], scheduled next session. Main's D211 (DIS-1..
DIS-6) applies. The owner's CONFIRM `exit-set-form` (DIS-1) is still open: DIS-1 below is written as ruled by D211,
"pending the owner's confirm".

## Goals

Priority order for conflicts: G1 = G3 (the GATE, both halves: docs/dev/guide/architecture.md tier 1) > G2 > G4.

- G1 (every caller): no answer moves. Measure: answer identity against libpcre2 10.46 on the .rxt corpus, on
  `make test-axes`, and on the 555-pattern flip population over rare, dense, lit, random-like and 512-byte-chunk
  subjects. Margin: zero differences. This includes the two named answer risks: the soundness window (T-WIN) and the
  restart rule (T-RESTART).
- G3 (owner, `flip-recovery-bar`; D212): no regime slower than today beyond noise, for either mechanism, judged per
  regime (D186) by the verdict rule below, frozen before any data. A regime that loses is NOT narrowed by this design:
  it goes to the owner first, and nothing in this note pre-designs that narrowing.
- G2 (bench users of DFA-hosted lookbehinds; the O-128 cells): recover the K3 per-candidate loss with (b), and the K1
  walk-stuck loss with (E). Measure, as a GOAL READING (not a one-axis comparison, see "Arms"): the gap to the deny
  artifact `-fno-long-lookaround-dfa` closed on the spike's representatives and the population. Target: the spike's
  reading, at least 48% of the K3 dense cycle gap closed on 5 of 6 representatives ((b)); the four walk-stuck cells
  within x1.044 of the deny on the rare subject ((E)).
- G4 (maintainers, handoff architecture): one home per question. (b) reads the lookbehind bodies' width groups from
  ONE stated fact built by ONE rule (the rule desc.c's, the fact a src/facts owner file's: R-a, r248 F23; D168 add. 5;
  the walk's ITEM stays its private data, arch RM-7 as revised)
  and states one context per presence entry on the existing PRE site. (E) states facts on
  the existing STAY seam, and the 192 rule moves to the kit's row (R-54). Measure: the "What is deleted" list lands;
  no second left-context producer, no second per-offset path, no new NEXT row.

Non-goals: the PROOF half of the context span ([MATCH-KNOWN], D161 add. 16, parked); negative lookbehind members of
(b) ([CTX-FACTS-NEG]); E's IMAGE form (H3-H5, conditional, owner lean first); the byte pick and memchr2/3 ([OPT-A]);
any SIMD form (D210); any public flag (`flip-flag-budget`).

## Design summary

1. (b) is a pattern fact, the LANDMARK CONTEXT, LC, stated on EVERY presence entry of the PRE site (the RUN entry
   and each member entry), each relative to its own entry's position 0. The entry the kit's reply makes the landmark
   then carries its own context, whichever it is (r242 F1, READY-7). An entry can stand for SEVERAL pattern
   positions (an alternation's branches, a repeated byte), and the width of material between it and a lookbehind can
   vary on either side. LC is therefore the per-offset UNION over every ALIGNMENT of the entry, a position kept only
   if every alignment constrains it (H1). It is relative to the ENTRY, never to pcrec's restart: that is why it is
   independent of K, priming and re-entry, and why it cannot repeat the spike's k = 1 error.
2. One source of the lookbehind sets: the lookbehind BODY'S DESCRIPTION (desc.c's width groups, one rule). Rev 2.1
   made LC the second reader of D168 add. 4's ITEM and moved the item's assembly req.c -> desc.c (arch RM-7); the 2d
   build lane found the item is an OUTPUT of the run walk (it reads the body's walk value, the walk's domain and arms,
   and is absent when the walk is denied), and the owner ruled `item-home` (D168 add. 5): option (b). The item stays
   the walk's private data, untouched. Arch RM-7 becomes: desc.c gains the piece description's PER-KIND RULE (the
   mirror of the head's `pcrec_ph_node`; the run walk reads it, byte-identical: unit 2d), and a new E2 fact, the
   LOOKBEHIND DESCRIPTIONS, states per positive lookbehind its body's width groups, each an EXACT per-offset byte set,
   built by that rule in a src/facts owner file, WITH ITS PLACEMENT (rev 2.3, r248 F2: whether and on which branch
   path every match asserts it) ("THE LOOKBEHIND DESCRIPTIONS AND RM-7", H1). The fact lands in unit 4 with LC, its
   one reader (R-b). LC reads that fact. This design
   still DECIDES arch H1's superset-form question as NO (r244 F10): every stated set stays exact per width group, and
   the union over alignments is LC's own reader-local derivation, never written back; LC's union positions are HULL
   positions and cross marked NOT exact (D168, D198 (a), D212; r242 F7).
3. Stated in the ONE-SPAN form the owner's record gives (`context-producer-home`: "foobar" with starting index -3):
   the entry's own presence span widens left to start -w, the context positions at -w..-1 and the entry's own
   positions from 0, the ASSIGNed hit still at offset 0 (r242 F6). Context positions are CORE (a read outside the
   subject FAILS the candidate) and VERIFY NO (a filter). The kit refuses this shape today (compose.c:676): a kit SEAM
   event (KR-1). Up to 8 context positions cross (`MF_MAX_BACK`); a cut is a stated, counted omission.
4. (b)'s D186 kind: pcrec's statement is a FACT and carries no kind. Whether the kit checks a stated context at a hit
   is a CHOICE row in the kit's table (KR-1), first form "check whenever stated", with per-regime evidence under the
   ruled bar.
5. (E): pcrec's side, as ruled by D211. For every state that passes its SOUNDNESS exclusions, pcrec states the STAY SET
   once (DIS-1, reading B; EXIT, its count and any short list are the kit's derivations) and the WALKER KIND, whose
   `forward-seed` VALUE is E's seed fact (one fact, not two: r242 F3, RULING-5). The kit answers PER STATE through the
   existing PURE `mf_ask` (DIS-2, reading C; the 192-of-256 rule leaves pcrec). `pick_skip_states` survives as
   eligibility + order + cap over the states the kit answered "skip" (DIS-3). The walker kind's scoping values ride
   kit RM-1 (DIS-5); the `forward-seed` value and arch RM-1's membership accessor that computes it are booked to E's
   wiring unit, their first reader (D77). The frame waits on A-PLAN (DIS-4). No `reads_table` reply (DIS-6).
6. Order: the fail-fast census (C-b1, C-E1, C-E2) first. Then the answer-identical refactors: RM-5 (main's one
   pure-stay primitive, register row 52) BEFORE kit RM-1 (D211); the entry-byte accessor (r244 F5) (2a and 2b
   LANDED, d8f9ea6b9); arch RM-1's iterator (pcrec, byte-identical; BUILT, under review r247); arch RM-7 as revised
   (2d: the description's per-kind rule only, D168 add. 5; the lookbehind-descriptions fact is unit 4's, R-b). Sizes:
   "Census and size of the build". Then the kit's seam events (KR-1; kit RM-1's walker-kind field). Then (b)1 (with
   the lookbehind-descriptions fact), (b)2 and E's wiring. RM-2, RM-4 and P-2 do NOT fire (reasons in "Remodels").

## H1: (b)'s definition as a pattern fact

THE ENTRIES. `req_pres_spans` (emit_dfa.c 1556-1593) builds the PRE site's presence entries before the kit's ask: the
RUN entry (the stated run, its position 0 at the run's first byte) and one entry per member byte b of the necessary
set. After the reply, the landmark is the RUN where the kit tests it and otherwise the HEAD MEMBER the reply picks
(`req_landmark_k`, emit_dfa.c 10190-10206: "the fact is derived before the kit replies, so it cannot know the
decline"); K is that entry's own (`req_handoff_k` for the run, `req_set_maxoff[b]` for a member, the max over b's
positions). So LC is stated per ENTRY, each relative to its own position 0, and is attached in the shared per-entry
loop that already writes every entry's common fields (emit_dfa.c 1583-1591). No new constructor (rev 1's R-b0 is
withdrawn: the attach point exists, READY-9).

THE POSITIONS AN ENTRY STANDS FOR. P(e) is the set of pattern positions whose occurrence the entry's hit can be: for
the RUN, the run's position 0 in every branch the walk united into it (`rr_alt_union`: `(?<=foo)bar|baz` states RUN
`626172@0/fffff7`, standing for both branches); for a member byte b, every pattern position that requires b (every
branch, and every copy of a repeated position: `(?<=ab)dyd|xd` has b = `d` at three positions, req_pieces
`2:[120][100]|3:[100][121][100]`, K 2).
HOW LC FINDS P(e) WITHOUT THE WALK (rev 2.2, D168 add. 5). Which branches the walk united into a run
(`rr_alt_union`) is the walk's private state, and under option (b) LC reads none of it. LC finds a SUPERSET of P(e)
from facts and the IR alone: every consuming pattern position p whose byte set MEETS the entry's position-0 set (the
RUN's `pos[0]`; a member's {b}) and whose offset INTERVAL from the attempt start MEETS the entry's STATED window (the
RUN: `[pcrec_run_omin(run), whole_maxoff]`, invariant F of `ReqRun`; a member b: `[0, req_set_maxoff[b]]`).
- A position p is a BYTE position of the consumed pieces' DESCRIPTION, per width group (desc.c's grain: a UTF-8
  class's continuation byte is its own position), never an AST character (rev 2.3, r248 F4). Under `-e utf8`,
  `(?<=q)[aé]bc` (RUN `[61a9]6263`, K 1) has P(e) = {`a` at 0 in the class's width-1 group, the A9 byte at 1 in its
  width-2 group}, so LC = (-1 {q, C3}); the character-grain reading (only `a` meets) gives (-1 {q}) and loses "qébc"
  (REV 2.3 witnesses F4).
- A description position that MERGES positions of different branches (same-width branches hull-merge, the D-arms'
  `alt`) stands for one position PER MERGED BRANCH wherever the merged alternation is LOOKBEHIND-BEARING (a branch of
  it lies on some listed lookbehind's branch path): each carries its own branch's path, and the alternation is a
  branch CHOICE counted in THE BOUNDS (rev 2.4, r249 F2). LC's own IR walk enumerates them (the description merged
  them; the IR did not), and each takes the merged position's set, a superset of its branch's (sound). So
  `(?:(?<=xw)a|(?<=yw)b)cd` (RUN `[6162]6364`, K 0) has two alignments at the merged position 0, branch 1's (-1 {w},
  -2 {x}) and branch 2's (-1 {w}, -2 {y}), LC (-1 {w}, -2 {x,y}) HULL; taking the first branch's path loses "ywbcd",
  placing both branches' lookbehinds meets {x} with {y} and loses every match (REV 2.4 witnesses MP1). A merged
  position under a lookbehind-free alternation stays ONE position (no placement depends on its branch).
- p's offset INTERVAL is [the least offset any path gives it, the greatest, saturating at UNBOUNDED behind an
  unbounded piece] (rev 2.3, r248 F3). A position behind an unbounded piece therefore always meets a window and is
  always a candidate: `(?<=ab)dq|x*dq` (RUN `6471`, K unbounded) has P(e) = both `d`s, branch 2's map ends at `x*`, and
  LC is EMPTY; reading "an unbounded piece places nothing" keeps only branch 1's `d` and loses "dq" (REV 2.3 F3).
Sound: the occurrence every match has lies at such a position (its byte is in both sets, its offset in the stated
window), and a superset of P(e) only adds alignments, so the union only widens or LC ends earlier. A "meets" test, never
"is contained in": a guard may NARROW the walk's run below the consumed position's own set (`(?=b)[ab]cd` states run
position 0 as {b}), and LC models no lookahead narrowing. THE EMPTY CLAUSE (rev 2.3, r248 F1): LC is EMPTY (never
"never") where the superset finds no position, or where the RUN's position 0 is NOT a consumed position, i.e. lies
outside `[cons_lo, cons_hi)` (`pcrec_run_cons`): `cons_lo > 0` (a BACK run, which also has K < 0, so "LC IS NOT
STATED" (i) already covers it), OR the extent is EMPTY, `cons_lo == cons_hi` (an AHEAD run whose consumed tail is
empty, `rb_top_ahead`, facts.c 324-325: position 0 is a lookahead byte past the match's end). `z[ac]?(?=cde)` (RUN
`636465`, K 2, extent [0, 0)) is the witness: rev 2.2's clause did not fire, its superset found `[ac]` at 1, LC
(-1 {z}) lost "zacde" (REV 2.3 F1). Every worked example below has the same P(e) under this rule
(`(?<=ab)(?:dc)+`: the window [0, 0] keeps the first copy's `d` only).

THE ALIGNMENTS. One alignment a of entry e fixes: one position p in P(e); one width group of every bounded
variable-width piece INSTANCE whose width moves a context byte relative to p, on EITHER side of p (a gap between the
left material and p; a gap between p and the cursor of a lookbehind on p's right, as `x?` in `dx?(?<=ad|zdx)`); and one
width group of every lookbehind item body INSTANCE it places (unequal alternatives, mixed-width UTF-8 classes). An
INSTANCE is a node in one COPY of every enclosing repeat whose copies the alignment places (an exact repeat, a count
the alignment fixes): a node under such a repeat is one instance per copy, each copy choosing its own width group,
never one choice per IR node (rev 2.4, r249 F1). `(?:(?<=ab)a?b){2}d` (RUN `6264`, K 3) takes the two copies' `a?`
independently: the alignments copy 1 = 1, copy 2 = 0 among them give LC (-1 {a,b}, -2 {a,b}, -3 {a,b}); one width for
both copies gives (-1 {a}, -2 {b}, -3 {a}) and loses "ababbd" (REV 2.4 witnesses CP2; a (b)2 shape, a gap entry). The width
groups are the D-arms' own (desc.c: `cat` is the product of groups, `alt` the union of group lists, same-width groups
hull-merge), so W is the SET of achievable widths, never a range (`(?:xy){0,4}` has the five groups 0, 2, 4, 6, 8).
Each alignment gives a fixed map m_a from offsets d = -1, -2, ... to byte sets: the consumed positions left of p, and
each item body right-aligned at its cursor, joined at equal subject offsets by intersection, the rule the walk's meet
applies (`rr_cat`: "a guard only NARROWS a consumed position"), computed in LC's own derivation (rev 2.2: LC calls
nothing of the walk). "Item" in this section means a lookbehind body's stated description, placed by LC (H1 "THE
LOOKBEHIND DESCRIPTIONS AND RM-7"), never the walk's item. WHICH lookbehinds an alignment places is the PLACEMENT
rule below (rev 2.3); a lookbehind NESTED in a POSITIVE lookaround's body (the shapes of S3372 and S3378 in the walk)
that the rule places goes at its own cursor inside the outer body's group; one LC cannot place at a known offset is
not placed (it constrains nothing: sound). [r258 F2] (b)1 places NO nested lookbehind: STAGED IN (b)1, below. An alignment whose meet is EMPTY at some offset is IMPOSSIBLE (no match goes
through it) and is dropped; if every alignment of e is dropped, e is never, as today.

THE PLACEMENT RULE (rev 2.3, r248 F2; the manager's ruling (i): the placement facts are IN THE FACT, LC reads them
and re-derives none). An alignment places a positive lookbehind ONLY WHERE EVERY MATCH THROUGH THAT ALIGNMENT ASSERTS
IT. Three conditions, each a property rev 2.1's source (the walk's item) carried implicitly and rev 2.2 dropped
(`rr_alt_affix` drops guards across an affix alternation, a zero-admitting repeat is a gap, a negative body yields no
guard):
- ITS OWN BRANCH PATH. The fact states, per listed lookbehind, its BRANCH PATH: for each alternation enclosing it, that
  alternation's key and the branch it lies in. An alignment fixes ONE branch of every alternation INSTANCE (THE
  ALIGNMENTS: one per copy of every enclosing repeat whose copies it places) that encloses p or a placed lookbehind
  instance (p's own path fixes the alternations enclosing p, per merged branch where p is a merged position, "THE
  POSITIONS AN ENTRY STANDS FOR"; an alternation instance with a lookbehind-bearing branch that does not enclose p is
  a per-branch alignment CHOICE, even where its branches have equal width, so its branches are never hull-merged for
  placement). A lookbehind instance is placed only in an alignment whose fixed branches include every pair on its
  path, each pair resolved against the alternation's instance in the lookbehind's OWN copy (rev 2.4, r249 F1: the path
  names NODES, the fact's grain; LC's own IR walk, which already finds p's copy, finds each instance's copy). So
  `(?:(?<=xa)b|(?<=b)[bc]){2}d` (RUN `626264`, K 0, P(e) = copy 1's merged position) has a choice per copy: (1, 2)
  gives (-1 {a}, -2 {x}), (2, 2) gives (-1 {b}), and the two with copy 2 in branch 1 meet {a} with p's {b} and are
  dropped, so LC is (-1 {a,b}) HULL; one choice per node (rev 2.3's text) keeps only (2, 2), LC (-1 {b}), and loses
  "xabbd" (2 5), where copy 1 takes branch 1 and copy 2 branch 2 (REV 2.4 witnesses CP1). So `(?:x(?<=ax)|y)cd`'s `y` alignment does not place branch 1's `(?<=ax)` (rev 2.2's text met {x}
  with {y} and dropped `y`'s alignment as impossible, losing "ycd"), and `(?:(?<=b)|(?<=x))cd` has two alignments,
  (-1 {b}) and (-1 {x}), LC (-1 {b,x}) HULL (rev 2.2 intersected them to an EMPTY meet, "never", losing every match).
  `(?:(?<=ab)|)cd`'s empty branch places nothing: LC EMPTY.
- NEVER UNDER A ZERO-ADMITTING REPEAT. A lookbehind with an enclosing repeat whose `rmin` is 0 (`?`, `*`, `{0,n}`,
  `{0}`) is NOT PLACED: a match may take zero iterations and assert nothing. Under repeats with `rmin >= 1` it is
  placed: at each copy's cursor where the alignment fixes the copy count (an exact repeat; a width-0 body, whose
  copies share one cursor, as `(?:(?<=ab))+cd`, held in r248), and nowhere where it does not (sound: constrains
  nothing). [r258 F2] (b)1 places the exact-repeat copies only; the width-0 body under a count the alignment does not
  fix is STAGED IN (b)1, below. Each placed copy is its own instance (THE ALIGNMENTS), with its own branch choices and width groups (rev
  2.4, r249 F1); where the copies share one cursor (a width-0 body under a count the alignment does not fix), only
  the `rmin` mandatory copies are placed, each with its own choice. `(?:(?<=ab))?cd` and `(?:(?<=ab)){0}cd` have LC EMPTY.
- NEVER UNDER AN ENCLOSING NEGATIVE LOOKAROUND. A positive lookbehind inside a negative lookahead's or a negative
  lookbehind's body (at any depth) is NOT PLACED: the outer negation inverts what it asserts. `(?!(?<=ab))cd`,
  `(?!(?<=ab)c)cd` and `(?<!b(?<=ab))cd` have LC EMPTY; placing them states the exact inverse (every true match lost).
  Positive-in-positive nesting places normally (`(?<=(?<=a)b)cd`: LC (-1 {b}, -2 {a}), held in r248). [r258 F2]
  STAGED IN (b)1: (b)1 states (-1 {b}) only, below.
How the fact carries it: a lookbehind failing the second or third condition is listed with `unplaced:<reason>`
(`under-optional`, `under-negative`; [r258 F2] and a STAGED one `in-lookaround`, `zero-width-repeat`) and NO
description, so the fact states a description only where every match
asserts it (the ruling's words); its branch path is listed with it ("THE LOOKBEHIND DESCRIPTIONS AND RM-7" (2),
OUTPUT). The branch choices are alignment dimensions and are counted in THE BOUNDS, per instance. Each condition has
its spliced witness (REV 2.3 table, F2 rows: 8 witnesses, 0 diffs under this rule, every rev 2.2 reading red; REV 2.4
table: the per-copy and per-merged-branch witnesses, 0 diffs, every rev 2.3 reading red).

STAGED IN (b)1 (review r258 F2, the manager's ruling 2026-12-20). Unit 4 ((b)1) builds THE PLACEMENT RULE's first
three conditions and stages three placements this section promises; each is an UNDER-statement (a lookbehind not
placed constrains nothing), so no answer moves, and the filter is weaker than promised on exactly these shapes:
- A lookbehind NESTED in a lookaround's body (positive in positive) is not placed: LC reads a lookaround as width 0
  and never walks its body. `(?=(?<=ab)c)cd` states `100=1:[99]!` (the promise: -2 {b}, -3 {a} as well);
  `(?<=(?<=a)b)cd` states `100=2:[98][99]!` (the promise: -3 {a} as well).
- A lookbehind in a WIDTH-0 BODY under a copy count the alignment does not fix (`rmin >= 1`, `rmin != rmax`) is not
  placed: LC reads such copies as one described piece, and a width-0 body's description places nothing.
  `(?:(?<=ab))+cd` states `100=1:[99]!` (the promise: the `rmin` mandatory copies placed, -2 {b}, -3 {a}).
- Material RIGHT of the entry is read only for the lookbehinds it places; its consumed bytes never narrow an
  alignment (a left-side meet only).
The fact lists the first two `unplaced:in-lookaround` and `unplaced:zero-width-repeat` (THE LISTING VALUE), never
placed; the third is not a placement and has no listing. Their values are PINNED as today's in the fixtures (a
`landmark_ctx` row per witness above), so placing them is a visible move. Placing them is the plan row
[LC-PLACE-STAGED] (trigger: H6's timing showing a nested-lookbehind cell UNDECIDED or LOSE, or a bench cell of that
shape). A stated context may therefore be SHORTER than the true one, never wrong (`facts_listing.md` §4.1.2¶8e).

WHERE A MAP ENDS (r244 F1). The rule enumerates widths only for BOUNDED pieces. Every other piece kind the description
builder knows (src/facts/desc.c: the description's arms unit, zero, pos, cat, alt, pow, none, and the head's per-kind
rule over the AST kinds) falls in exactly one of three classes, and the map treats each so:
- A WALL or an UNBOUNDED piece ENDS the map. A backreference, a subroutine call, a variable and a consuming callout
  are walls in desc.c (no description, unknown width, unknown writes), and so is a saturated width; an unbounded
  repeat (`x*`, `x+`, `[xy]*`, possessive `x*+`, any `{n,}`) has no width set to enumerate. Such a piece between p and
  a context byte ends every alignment's map at the first offset the piece can occupy: the positions between p and the
  piece still count, nothing beyond it does, and an item whose cursor lies across such a piece from p is not placed
  (it constrains nothing). So `(?<=ab)x*dq`, `(?<=ab)x+dqq`, `(ab)(?i:\1)dq`, `(a|bc)\1yd`, `(?<=ab)(x?)(?1)dq` and
  `dx*(?<=ad|zdx)` all have LC EMPTY at their landing entry. Reading the piece at its minimum width (or a
  backreference as its group's bytes, a call as its body at width 0) loses answers: "abxdq", "abaBdq", "bcbcyd",
  "abxxdq", "zdx" (the witnesses, red). A tighter reading (an unbounded repeat's mandatory copies, a backreference's
  case-closed group bytes) is an UNLOCK, not this rule; its trigger is C-b1 counting entries where it would add bits.
- A ZERO-WIDTH node is read THROUGH at width 0: an assertion (`\b`, `$` under `(?m)`, `\G`), `\K`, a lookahead of
  either sign, a check callout `(?C1)`, the empty group. (A lookahead's own body places nothing in LC: it lies right
  of its cursor. A lookbehind inside it is placed by THE PLACEMENT RULE: inside a POSITIVE lookahead like any other,
  inside a NEGATIVE one never; rev 2.3, r248 F2.) The `A_CTX` node the fact lists is the PREV row EXACTLY; every
  other `A_CTX` row (`(?m)^`'s MLINE_BOL, `\b`/`\B`, NEXT, the pins) is this class, read through at width 0 (r248 F12).
- A TRANSPARENT node contributes its body's width groups: a capture group, an atomic group, a possessive bounded
  repeat (`x?+`), an exact repeat (`x{2}`, the pow arm), a mixed-width UTF-8 class (its widths are its groups:
  `(?<=ab)[aé€]d` under `-e utf8` has the three widths 1, 2, 3).
Each class has a spliced witness ("Answer witnesses", rev 2.1 table: A1-A9 walls and unbounded, B1-B14 zero-width and
transparent).

THE FACT. LC(e) = (S_-1, ..., S_-w) with S_d = the union over the remaining alignments a of m_a[d], for d = -1, -2, ...
while EVERY remaining alignment constrains d; the first offset some alignment leaves free ENDS LC (it is contiguous
from -1: no interior free position exists, so none crosses). An offset is CONSTRAINED in m_a when the alignment
places a consumed position or a positive item term there, whatever its set: an all-256 set (`[\s\S]`, non-UTF `.` at
255) is constrained, carries no information, and does not end LC (`(?<=a[\s\S]c)d`: LC (-1 {c}, -2 all, -3 {a}),
spliced 0 diffs; r244 F2 sub-item). An offset is FREE in m_a when nothing is placed there: past the alignment's
leftmost placed byte, past a wall or an unbounded piece (above), or held only by a negative lookbehind (below).
CLAIM: for every subject s and every match m whose
occurrence of some p in P(e) lies at c, and each 1 <= -d <= w, the index c+d is >= 0 and s[c+d] is in S_d. Sound
because every match goes through some alignment, and each S_d contains every alignment's set.

A NEGATIVE LOOKBEHIND (r244 F2) constrains NOTHING in the alignment that places it, and that alignment STILL COUNTS:
it is never skipped or dropped as if absent. Its offsets are free in that alignment unless a consumed position or a
positive item holds them. On a MIXED entry this decides LC: `(?<=ab)d|(?<!x)d` (byte `d`, two positions) has
branch 2's alignment free at -1, so LC is EMPTY; `(?<=ab)d|(?<!x)yd` gives (-1 {b}, -2 {a}) and (-1 {y}), so LC =
(-1 {b,y}), HULL; `(?<!x)(?<=ab)d` keeps (-1 {b}, -2 {a}) from the positive item. Skipping the negative alternative
(LC from branch 1 alone) loses "d" and "yd" (the witnesses, red). The negative lookbehind's own complement as a
filter is [CTX-FACTS-NEG]'s ("NEGATIVE WIDTH-1 MEMBERS", below).

EXACTNESS (D168, D161 add. 16, D198 (a), D212; r244 F11). A position is EXACT when EVERY remaining alignment gives the
SAME set there and that set is exact by the description's own exact bit (`PdGroup.exact`, of the lookbehind body's
stated group and of the consumed pieces' description; rev 2.2: no item bit is read); every other position is HULL
(a union: usable by a search filter, never by a proof). Both cross the seam with their mark. (One remaining alignment
is the common case; `b?(?<=ab)c` has two that give the same exact sets, so it is EXACT.)
THE ZERO-VS-UNIT SPLIT [r258 F3] (the manager's ruling: the BUILT value stands; unifying waits for the first reader of
`exact`, [MATCH-KNOWN], parked). The exact bit is desc.c's: a zero-width node other than the empty string (an
assertion, a lookaround, `\G`, `\K`) is the `zero` arm, NOT exact (its strings are a subset of the empty string's), and
every group built through it is not exact; but the repeat decision reads ANY width-0 body as the `unit` (exact). So
`(?<=\ba)c` lists `L1@=1:[97]` and the outer lookbehind of `(?<=(?<=a)b)c` lists `L1@=1:[98]` (the inner lookbehind is
the outer body's `zero`; this text's earlier `1:[98]!` was the unbuilt reading), while `(?<=(?:\b){0,2}a)c`,
`(?<=(?:\b){1,2}a)c` and `(?<=(?:\b){2}a)c` list `1:[97]!`. Under `{0,n}` the unit is right (zero copies assert
nothing); under `rmin >= 1` it over-states exactness. Nothing reads `exact` today (the kit never renders it: review
r258's soundpc lens read ofsskip.c and compose.c; S4703 moves 0 of 26 answer blocks), so the split moves no byte and
no answer; the reader that first trusts `exact` unifies it first.
THE SUPERSET P(e) CAN DEMOTE (rev 2.3, r248 F5). Because LC finds a SUPERSET of the walk's P(e) ("HOW LC FINDS P(e)"),
an entry can carry extra alignments the walk's P(e) did not have, and those can turn an EXACT position HULL or end LC
earlier: `(?<=ab)[dx]d` (member `d`, K 1) is EXACT to -3 under the walk's P(e) (-1 {d,x}, -2 {b}, -3 {a}) and is
(-1 {b,d,x}, -2 {a,b}), HULL, under the superset (both spliced in r248, 0 diffs). This is a STRENGTH move, never an
answer move; the reverse (HULL to EXACT) cannot happen (the superset's alignments include the walk's). C-b1 counts the
entries whose LC differs between the two P(e) rules (the walk is still present at census time), with a bench cell
only on a mover; SUSPECTED speed, measured, not presumed. The per-width-group count of THE BOUNDS demotes the same
way (`b(?<=ab|cd)z`: per alternative (-1 {a}) EXACT, per group (-1 {a,c}) HULL, both spliced 0 diffs; r248 F17,
accepted by the manager).

THE BOUNDS (SOUND-4; r244 F3). THE COUNT: the number of alignments ENUMERATED, before any empty-meet drop and before
any union: |P(e)| (a merged position counted once per merged branch where its alternation is lookbehind-bearing,
rev 2.4, r249 F2) x the product, over every bounded variable-width piece INSTANCE and every lookbehind item INSTANCE
an alignment places, of that piece's WIDTH GROUPS as the fact states them (same-width alternatives hull-merged, as
desc.c merges them), x the product, over every BRANCH CHOICE INSTANCE of THE PLACEMENT RULE (an alternation instance
with a lookbehind-bearing branch not enclosing p), of its branch count (rev 2.3, r248 F17 and F2; rev 2.2 counted a
lookbehind's ALTERNATIVES, which the fact does not carry; rev 2.4, r249 F1: an instance is per copy, so a node under
an exact repeat counts once per copy). `(?:(?<=xa)b|(?<=b)[bc]){2}d` counts 2 (copy 1's merged position, per branch)
x 2 (copy 2's choice) = 4; `(?:(?<=xw)a|(?<=yw)b)cd` counts 2. `(?<=a)[bc]?dx?(?<=bd|cdx|ad)` counts 1 x 2 x 2 x 2 = 8 (`bd` and `ad` are one width-2
group `[97,98][100]`, `cdx` the width-3 group; rev 2.2's 12 counted three alternatives), and its LC is unchanged
(-1 {a,b,c}): the width-2 group places {a,b} at -1, met with the consumed `a` or `[bc]` as before.
`(?:(?<=b)|(?<=x))cd` counts 1 x 2 (one branch choice of two). THE CAP is LC's OWN constant, not
`PCREC_MAX_REQ_PIECES` (that limit is MEASURED for a different population, a subtree description's width groups): ONE
named constant (its name chosen at the build), value 16, labelled UNMEASURED (D149), with a cited allowlist entry in
tests/registry/limits_check.sh as DIS-3's 4 has (not a `limits.def` row; no `--list-limits` byte moves). 16 admits
every worked example in this note (the largest, 8, above; rev 2.2's 12 was the per-alternative count). Over the cap LC is not stated for that entry (sound: no
filter), a counted omission. C-b1 counts the distribution of the count and the entries over 16; TRIGGER to revisit
(a limits.def row with a measured value): a C-b1 mover entry over the cap. Cutting at the cap is sound and costs
little where measured: `(?<=ab)x{0,12}d` (13 groups) has union LC (-1 {b,x}, -2 {a,b,x}) at 0 diffs (r244 SOUND-2),
so stating fewer entries gives up only filter strength. Each m_a is read at offsets -1 .. -8 only (`MF_MAX_BACK`), so
the compile-time work is at most 16 x 8 set unions per entry, and the cut is applied before the union, never after
(equal either way, r244 PROBED-AND-HELD; "before" is a cost statement).

LC IS NOT STATED (each a counted omission in C-b1, by bucket): (i) on an entry any of whose positions lies BEFORE the
match start (a BACK-displaced run, K < 0: `(?<=xyz)a+xyz` RUN `78797a61@2` K -3, where the run already begins at the
lookbehind's first byte and LC would be empty anyway) (RULING-10) ([r258 F5] belt-and-braces: on the witness `(?<=foo)bar`
`--engine=vm` THE EMPTY CLAUSE refuses the same run when (i) is removed, so (i) decides only the listed reason,
`not:k-neg` before `empty`; S4709 is a listing-reason row); (ii) on an entry over the alignment cap; (iii) at
UNIT (b)1 ONLY, on an entry with a GAP alignment (a bounded variable-width piece whose width moves a context byte
relative to p, on either side: `(?<=ab)c?d`, `dx?(?<=ad|zdx)`); (b)2 states them (r244 F6). (`b?(?<=ab)c` has no gap
in this sense, its `b?` moves no context byte, so (b)1 states it.) An EMPTY LC (a wall or an unbounded piece adjacent,
a branch with no context) is not an omission: it is stated as empty and counted in its own bucket, "empty".

THE LOOKBEHIND DESCRIPTIONS AND RM-7 (rev 2.2; D168 add. 5, the owner's `item-home`). Rev 2.1 made LC the second
reader of D168 add. 4's ITEM and moved the item's assembly req.c -> desc.c (arch RM-7). The 2d build lane (flipref2,
its finding D1) stopped on that premise, and the owner ruled option (b). WHAT THE ITEM IS, read off the tree at main
458649680:
- It is an OUTPUT of the run walk. `rb_look_item` reads the body's WALK value, `b->desc b->head b->runs br->all br->lg
  br->maxw br->never br->rg` (`sed -n '/^static PCREC_OWN_FRAME void rb_look_item/,/^}/p' src/facts/req.c | grep -o
  'br->[a-z]*\|b->[a-z]*' | sort -u`); two of the five anchored lines are such reads (S3372 `u->lg = br->lg`, S3378
  `g = rn_pre(br->lg, g)`).
- It depends on the walk's parameters (`rn_admits`, the walk's domain, ends a term in `rb_guard_of_head`;
  `rb_ctx_item` reads `onebyte_max`; a restored arm moves the body values it reads), and it is absent when the walk is
  denied (the walk runs only for an asked, undenied `req_set` or `req_whole_run`, `pf_derive_req_walk`).
- desc.c names no run type (`grep -n 'RbWalk\|RbRuns\|rn_' src/facts/desc.c` prints nothing), so a move would make the
  description layer depend on the walk.
So the item stays the walk's private data (S15 AS-IS). Its five anchored rows stay where they are, one anchor each
(`python3 -I scripts/anchor_map.py src/facts/req.c:rb_look_item src/facts/req.c:rb_ctx_item
src/facts/req.c:rb_zero_look_pos`: S3372, S3373, S3378 in `rb_look_item`; S3376 in `rb_ctx_item`; S3377 in
`rb_zero_look_pos`).
WHAT LC NEEDS, AND ITS ONE SOURCE. LC places each positive lookbehind's body, one width group per alignment, right-
aligned at its cursor, where THE PLACEMENT RULE places it. The sets are a fact of the body's DESCRIPTION alone: the
item's lookbehind half is itself a reader of exactly that description (`pcrec_pd_tail_head(b->desc)`, the groups
united). The placement is a fact of the tree around the lookbehind (its branch path, its enclosing repeats and
lookarounds), read off the same IR. RM-7 (b) therefore has two parts in two units (R-b, rev 2.3): (1) the RULE at unit
2d, a byte-identical refactor; (2) the FACT at unit 4, with LC, its one reader.
(1) THE RULE, in desc.c (UNIT 2d). The description is built through desc.c's combinators, but WHICH combinator a node
  takes (a class `pos`, an exact repeat `pow`, `X{m,n}` none, the empty string `unit`, another zero-width node `zero`,
  a wall none) is spelled inline in the run walk's rows today (`grep -c 'desc = ' src/facts/req.c` prints 15). A
  second walker of the description would re-spell it, the defect no check catches (src/facts/CLAUDE.md, "HAND
  RE-SPELLING"). So desc.c gains the piece description's PER-KIND RULE (name at the build), the mirror of the head's
  `pcrec_ph_node` (D-10, register row 27), whose precedent is the same shape one unit earlier: the head's rule moved
  into desc.c when its second walker arrived, and both walkers read it (`grep -n 'pcrec_ph_node' src/facts/req.c
  src/opt/altnf.c | wc -l` prints 8); here the rule moves at 2d and its second walker, the fact's walk, arrives at
  unit 4 (R-b; rev 2.2's "this case exactly" was written with the fact in 2d, r248 F6). The rule reads only the node
  and its body's description: a class leaf is the caller's position (`A_WCLASS` the caller's choice, as the head's);
  `A_EMPTY` is `unit`; every other zero-width kind (an assertion, `\G`, `\K`, a check callout, a lookaround of either
  sign and side, a one-character `A_CTX`) is `zero`; `A_CAP` and `A_ATOMIC` are their body; `A_REP` is `unit` where
  the body is DESCRIBED and every group has width 0 (rev 2.3, r248 F8: a wall body, `none`, has no groups, so "only
  width-0 groups" was vacuously true of it and would have made `xy(?:b*){2}(?:zw|u)` and `(b)xy(?:\1){2}(?:zw|u)` an
  unsound `unit`; `pcrec_pd_pow` already returns `unit` for one width-0 group, desc.c 180, so the arm decides only the
  non-exact repeats), `pow` at `rmin == rmax`, else none; `A_BREF`, `A_VAR`, `A_CALL` and a consuming callout are
  walls (none); a CAT or ALT spine is the caller's fold (an internal error inside the rule, as `pcrec_ph_node`'s). The
  byte ALPHABET moves beside it as a public alphabet (req.c's static `rb_pd_bytes` today, `grep -n 'rb_pd_bytes'
  src/facts/req.c`: lines 1113 and 1875). desc.c still never walks (FIX-4) and stays the node-grain CARVE-OUT (no
  fact read, no `facts_derive.h`; R-a). None of the walk's changed lines is an item line: the guard (`rb_look_item`,
  `rb_ctx_item`) is untouched and reads nothing new.
  HOW THE RUN WALK READS IT (rev 2.3, r248 F7, ruled (B): ONE spelling of the rule's decision). At the DEFAULT arms
  the walk asks the rule's `A_REP` decision ONCE per repeat, and that one answer is both T2 row 1's predicate
  (`rb_rep_width0`, today `b->runs.maxw == 0`, S1905/S1906's anchor line: under the default arms "described and every
  group width 0" holds exactly where `runs.maxw == 0` does, r248 ready2d's argument: no default zero-width write
  yields `none`, width-0 groups hull-merge into one, a width-1+ leaf has `maxw >= 1`) and the description every row
  writes (`rb_rep_unit_val`'s `unit`, `rb_rep_exact_val`'s `pow`, `rb_rep_split_val`'s `none`). Its other default
  writes read the rule likewise (`rb_class_into`, `rb_zero_into`'s two `rb_zero_unit_into` arguments, `rb_zero_item_fin`'s
  `zero`, `rb_gap_into`). A RESTORED arm (`--harness=restore=<arm>`, the test lever; walk_arms.def) runs the OLD form,
  which keeps its own writes and is not a second rule: the three of rev 2.2 (`rb_assert_into`, `rb_rep_best_val`,
  `rb_rep_gap_val`, each `none`) and three OVERRIDES of the rule's decision, each its own write under its arm (rev
  2.4: the third, `rep`, r249 F3):
  - restored `empty` (the ruled one): T2 row 1 is passed over, so a width-0 body reaches rows 2-3, which write today's
    `pow`/`none`, never the rule's `unit`. WITNESS, named in the restore gate: `[ab](?<=(?:a{0})*b)x` under
    `restore=empty`, today `req_set 120`, `req_whole_run none` (the rule's `unit` would list `98,120` and `6278`).
  - restored `zero` (rev 2.3, found applying (B); not in r248; RULED: the manager's ruling of 2026-12-18 after rev
    2.3, recorded in review r249's "Manager's ruling" (i)): its cut writes a width-0 node's description as `none`
    (`rb_assert_into`), so the rule would answer "not unit" where `runs.maxw == 0` still holds, and row 1 would stop
    firing (a RUN mover). WITNESS, named in the restore gate: `xy(?:\b)*zw` under `restore=zero`, today
    `req_whole_run 78797a77` (row 1 joins across the unit; the rule's predicate would split it).
  - restored `rep` (rev 2.4, r249 F3, ruled with (i)): an `X{0}` body falls to the GAP row, whose restored write
    (`rb_rep_gap_val`) is `none` of width 0, so the rule would again answer "not unit" where `runs.maxw == 0` holds.
    WITNESS, named in the restore gate: `xy(?:a{0})*zw` under `restore=rep`, today `req_whole_run 78797a77` (re-run by
    lane fliprev3 at main's build; the rule's predicate would split it to `7a77`, hand-derived by r249's critic).
  So UNDER EVERY RESTORED ARM T2 row 1's predicate is today's `runs.maxw == 0` (rev 2.4, r249 F3; under restored
  `empty` row 1 is passed over, so its predicate is never asked there). The other arms were hand-applied by r249 and
  disagree nowhere (`tie`, `alt`, `look`); lane fliprev3's re-run of the `rep` witness under every arm at main's build
  gives `78797a77` under `tie`, `alt`, `look`, `zero` and `rep` and `7a77` under `empty` (row 1 passed over). The
  build confirms each witness with the gate.
  So the decision is spelled ONCE for the default compile; the old predicate and writes live only inside the restored
  arms, as the old forms always have.
(2) THE FACT, the LOOKBEHIND DESCRIPTIONS (name at the build; a new E2 fact; UNIT 4, R-b, two commits: the fact with
  its fixture check first, then LC, so a wrong description reds at its own check before any LC answer, r248 F14).
- INPUTS: the lowered, E2-sealed IR (the walk's INPUT, never its output); desc.c's rule and combinators over the
  byte alphabet; for a one-character `A_CTX` whose function is the PREV row EXACTLY (`fn == CTXFN_PREV`, the walk's
  own selection at req.c 1383; never "reads the previous character": `(?m)^`'s MLINE_BOL and `\b`/`\B` read it too
  and are NOT lookbehinds, r248 F12), the encoding DESCRIPTOR's one-byte repertoire (src/facts/CLAUDE.md carve-out
  (d), a declared input, as `group_offsets` reads it); the bounds `PCREC_MAX_REQ_PIECES` groups (that limit's measured
  population IS subtree descriptions) and `PCREC_MAX_REQ_RUN_SCAN` stored positions per group (the walk's own
  `PdCfg`, req.c line 1875; a group keeps its LAST positions, the ones nearest the cursor), so no new limit, but
  each limit gains a READER: src/core/limits.def's descriptions of both rows enumerate their readers, and
  `--list-limits` prints them, so unit 4 BOOKS the limits.def description hunk for both rows (this fact as a further
  reader, in another unit) and says the `--list-limits` bytes move (D80: docs/spec/limits.md's listing paragraphs if
  they quote the text; grep at the build) (r248 F16, ruled: the reader list is kept). It reads NO other fact, no option
  and no walk parameter (`ReqWalkParams`: the domain, the restored arms, the rate).
- OUTPUT: for each POSITIVE lookbehind, in PRE-ORDER (an outer lookbehind before the lookbehinds in its body; r248
  F13) and keyed by its node, nested ones included (inside a lookahead's or another lookbehind's body): its PLACEMENT
  and, where placed, its body's description.
  * PLACEMENT (rev 2.3, r248 F2, the manager's ruling (i)): `unplaced:under-negative` (a negative lookahead or
    lookbehind encloses it, at any depth), else `unplaced:under-optional` (an enclosing repeat has `rmin == 0`), else
    PLACED with its BRANCH PATH: the (alternation key, branch index) pairs of every alternation enclosing it, outermost
    first (empty at top level). An unplaced item carries NO description: the fact states a lookbehind's sets only where
    every match through an alignment that places it asserts it (the ruling's words; LC's alignment completes the path
    condition, THE PLACEMENT RULE). The alternation key is the alternation's pre-order index among the tree's
    alternations, NUMBERED OVER THE WHOLE TREE (rev 2.4, r249 F4: a numbering local to the pieces around p could alias
    a lookbehind-bearing alternation to p's own and place across branches, the F2e loss) (spelling below), the same
    index LC's own IR walk computes for p's path; LC's walk therefore numbers the whole tree's alternations even where
    it describes only the pieces between an entry and its context ("THE WALKERS, COUNTED"). The key names a NODE: a
    node under an exact repeat has one key for all its copies, and LC resolves each pair per copy (THE PLACEMENT RULE,
    rev 2.4, r249 F1), so the fact carries no copy column.
  * DESCRIPTION: width groups ascending, each group its per-offset byte sets and its `exact` bit; or NONE with its
    reason (a wall or a non-fixed piece in the body: `none:not-fixed-width`; over the group bound: `none:over-bound`; a
    one-character `A_CTX` PREV whose set leaves the one-byte repertoire, the walk's own rule there:
    `none:not-one-byte`). A NONE description constrains nothing (sound).
  A one-byte `A_CTX` PREV is one width-1 group, its set, so both lowerings of a one-character lookbehind whose set is
  WITHIN the one-byte repertoire state one value (`--harness=no-ctx-node` lists the same row). Outside it they differ,
  both sound: under `-e utf8`, `(?<=é)c` lists `none:not-one-byte` with the context node and `2:[195][169]` without it
  (r248 F15, SUSPECTED; the build confirms with `build/pcrec-harness --features all -e utf8 [--harness=no-ctx-node]
  --emit-facts --pattern '(?<=é)c'`). A negative lookbehind is not listed (it places nothing in LC, "A NEGATIVE
  LOOKBEHIND" above); nor is a lookahead (it places nothing left of its cursor; the lookahead side is a named gap, below).
  No domain cut: an all-256 position is stated (constrained, no information, as above).
- THE LISTING VALUE (r248 F13; D80: docs/spec/facts_listing.md §4.1.2 gains this row's `value` paragraph in unit 4's
  change, written from this text). The spelling below (`L<k>@A<i>.<b>=...`, `unplaced:`, `!` = exact), as lane
  fliprev2 wrote it, is RULED: the manager's ruling of 2026-12-18 after rev 2.3, recorded in review r249's "Manager's
  ruling" (ii). The value is the items `;`-joined in pre-order, or `none` with `why`
  `decline:no-lookbehind` where the pattern has no positive lookbehind (`(?<!ab)c`, `(?=[ab])c`). An item is
  `L<k>` (k its pre-order index among the positive lookbehinds, from 1), then `@` and its branch path, the pairs
  `A<i>.<b>` `/`-joined (i the alternation's pre-order index from 1, b the branch from 1; `@` alone at top level), then
  `=` and either `unplaced:<reason>` or the description: the GROUP spelling of `req_pieces` (§4.1.2¶8c: `W:` or `W@o:`
  and one bracketed ascending byte list per position, groups `|`-joined ascending; NOT ¶8c's value rule, which writes
  `none` for one group: here one group is spelled), each group followed by `!` where its `exact` bit is set (the mark
  LC's EXACTNESS reads), or `none:<reason>`. The row's `why` is the derivation's (`core`). Examples, the fixture
  values below.
- ONE WALK: one pass over the tree, each node described once; spines iterative and the recursive frame holding
  pointers only (the walk's [DD-10] reason, docs/spec/limits.md §3.10's compile-thread budget). A lookbehind inside
  an outer body is that body's `zero`; its own body's description is recorded at its node; the walk carries the
  placement state down (a negation depth, an optional depth, the branch path) as pointers to the enclosing frames.
- ITS PF_FACT ROW (facts.def's columns today are `PF_FACT(ID, name, epoch, kind, deny, owner, depends, xdeny)`, `sed -n
  7p src/facts/facts.def`): epoch 2 (the lowered tree, as the req facts); kind PF_CORE (a walk of the sealed IR that
  reads no prior and no fact's choice, facts.def's definition); deny 0 and xdeny 0, because nothing denies its
  inputs: `-fno-req-byte` and `-fno-req-run` deny the WALK's facts, `-fno-req-run-fold` narrows the walk's domain, the
  restore lever moves the walk's arms, and it reads none of those (its value is identical under each, a check below),
  so no docs/spec/tuning.md "Facts emptied" line moves and run_facts_checks.sh check 4 holds unchanged; owner a NEW
  derivation FILE under src/facts/ (its file name chosen at the build and written in the row: the column names a FILE,
  `run_facts_checks.sh` tests `[ -f "$TREE/$f" ]`, r248 F18), NOT desc.c: the owner column IS the list of files allowed
  to include `facts_derive.h`, and desc.c is the carve-out that must not (`grep -n '^CARVE=' tests/codegen/
  run_facts_checks.sh` prints `CARVE="src/facts/desc.c"`); depends "" (it asks no fact). D168 add. 5's "a `desc.c`
  producer" is read as R-a rules it: the RULE is desc.c's, the derivation that walks and stores is that owner file's.
- ITS READERS. LC's derivation (unit 4, the same unit) asks it along its DEPENDS edge, a NON-PASS read (`pf_ask(cx,
  PF_<id>, false)` in `pf_derive`, as `req_landmark_maxoff` reads its inputs), so its listing reads `used no`. No
  `_stated` accessor is added for it (D77: no reader outside the record). The `_stated` accessor of unit 4 is LC's
  own, read by `req_pres_spans` as a NON-PASS read (facts.h's B3a pattern, facts.h 732-744: "a check, not a pass";
  rev 2.2 called it "a pass", r248 F22). The fact lands WITH its reader (R-b): it has no reader-less period. The run
  walk is NOT a reader: it keeps its own body description (`b->desc`, built by the same rule) for its guard.
WHY THIS IS NOT A SECOND PRODUCER (G4; rev 2.3, R-a and r248 F19, F23). ONE RULE (desc.c's per-kind rule), ONE STATED
FACT (the owner file's lookbehind descriptions). Not of RUNS: the fact states no run, guard, domain admission, meet,
never bit, TOP row or choice; those stay the walk's (`RbRuns`, `rr_*`, `rn_*`), and desc.c names no run type before
or after. Not of the left context's SETS: the per-offset sets of a lookbehind body are built by desc.c's one rule;
the stated copy is the fact's, and the walk's item and LC are two READERS of the rule's output, each placing it in
its own coordinates (the item: groups united, cut at the walk's domain, as pending guards; LC: one group per
alignment, united across alignments), neither writing back (D168 add. 4's reader rule, which add. 5 keeps). D168 add.
4's sentence "the ITEM is the one producer of POSITIVE one-sided lookaround sets" is NARROWED by add. 5 as this design
reads it: the item is the walk's private product, and the lookbehind bodies' sets have one rule and one stated fact;
the arch note's addendum states the narrowing (R-c), and the manager may add the line to D168 add. 5 (r248 F23).
THE WALKERS, COUNTED (r248 F19). By unit 4 THREE walks apply desc.c's rule over one tree: the run walk (its rows,
for its runs, `req_pieces` and its guard), the fact's walk (each positive lookbehind's body, with its placement), and
LC's derivation (the consumed pieces around p, and P(e)'s byte positions). The head's arrangement has two
(`pcrec_ph_node` in req.c and altnf.c). Why a third is acceptable NOW: each reads the RULE (no walker re-spells a
per-kind choice, the defect src/facts/CLAUDE.md names), each walks for a different product, and LC's walk is the
smallest (the pieces between an entry's positions and its context, bounded by `MF_MAX_BACK` and the alignment cap;
its alternation numbering alone covers the whole tree, a pre-order count of `alt` nodes, rev 2.4, r249 F4).
The general form that collapses them to two is a PER-NODE DESCRIPTION FACT (the description layer stated once per
node; LC reads both slices, the lookbehind bodies and the consumed pieces); it is booked as a PLAN row ("Register and
roadmap rows", PROPOSED), with its trigger, not built now (D77). D168 add. 5 is the ruling that the walk's copy need
not be shared ("if the walk produces data that is valid only for that walk then it doesn't need to be shared").
THE LOOKAHEAD SIDE IS A NAMED GAP (r248 F20). The fact lists positive LOOKBEHINDS only. [CTX-SIDES-PRODUCER] (the
cover's `ctx_before` AND `ctx_after`) and D172's window site (lookbehinds AND post-span lookaheads) need both sides;
for the lookahead side neither the walk's item (add. 5: it moves only for a reader needing it as the walk builds it)
nor this fact serves them today. The UNLOCK is the fact per positive LOOKAROUND, both sides (a lookahead body's width
groups left-aligned at its cursor, the mirror of the lookbehind's right alignment), LC reading the lookbehind half;
booked as a PLAN row with its trigger ([CTX-SIDES-PRODUCER]'s start, or D172's builder restatement), not built now
(D77).
THIS DESIGN'S DECISION UNDER ARCH H1 (r244 F10; kept, restated for (b)). The accepted arch note's S15 WIDEN gives the
item "a SUPERSET form (a per-offset union marked not exact)" when (b)'s design adopts a union, and its general form 2
says each S_d is the item's term, "a SUPERSET (union) ... only when (b)'s design needs them". H1 hands the
superset-form question to this design, and the answer is still NO: nothing gains a superset form, and every stated set
stays EXACT per width group. The union is LC's own, applied in the entry's coordinates by LC's derivation, and never
written back (D168 add. 4: a reader "that narrows the sets ... does so locally and never writes back"; LC widens by
union, under the same locality). Under (b) the "exposure" of the width groups is the new fact, not a change to the
item: S15's "superset form" is not built and S15 itself is not touched. Reported to the arch note's owner (STATUS,
items (4) and (5); its R-c addendum). Why the safer form: an exact set stays usable by a proof ([MATCH-KNOWN]) and by
every other reader; a superset would downgrade every reader to HULL to serve one. (The run walk's own guard read,
`rb_look_item`'s groups united by `pcrec_pd_tail_head`, is unchanged.)
WHAT LC IS (G4; rev 2.3, r248 F19). By rev 2.2's own definition ("a producer derives left-context byte sets from the
pattern") LC's consumed-position derivation IS a producer of the consumed positions' sets left of p: it walks the IR
and applies desc.c's rule. What holds: (a) it re-spells nothing (every set it derives comes from desc.c's one rule,
over the consumed pieces, and from the stated fact, for the lookbehind bodies); (b) it reads nothing of the walk's
PRIVATE state (`rr_alt_union`, `RbRuns`, the item); its depends `req_whole_run req_set req_set_maxoff` ARE walk
outputs, stated facts that move under the walk's parameters (`-fno-req-run-fold`, the denies), read as any reader
reads a fact (rev 2.2's "LC reads NOTHING of the run walk" was too strong); (c) its output is a DERIVED fact
(PF_DERIVED, inputs named in its PF_FACT row) whose every byte set traces to a description, and a change to a
lookbehind's description changes LC through its input and nowhere else. The per-node description fact above is the
form in which (a) becomes "LC is a pure reader".

WORKED (hand-worked; each K and entry read from the built compiler's `--emit-facts` at T; every one spliced, see
"Answer witnesses"):
- `(?<=abc)z`, K 0, byte entry `z`, one alignment: LC = (-1 {c}, -2 {b}, -3 {a}), all EXACT.
- `(?<=ab)c?d`, K 1, byte entry `d`: alignment c?=0 gives (-1 {b}, -2 {a}); c?=1 gives (-1 {c}, -2 {b}, -3 {a}).
  LC = (-1 {b,c}, -2 {a,b}), both HULL; -3 ends LC (c?=0 leaves it free).
- `(?<=ab)d|xd`, K 1, byte entry `d` at two positions: branch 1 gives (-1 {b}, -2 {a}), branch 2 (-1 {x}). LC =
  (-1 {b,x}), HULL. Rev 1's one-position reading (-1 {b}, -2 {a}) loses "xd" (premise test).
- `(?<=foo)bar|baz`, RUN entry standing for both branches: branch 2 constrains nothing at -1, so LC is EMPTY.
- `(?<=ab)dyd|xd`, K 2, byte entry `d` at three positions: (-1 {b}, -2 {a}), (-1 {y}, -2 {d}, -3 {b}, -4 {a}),
  (-1 {x}). LC = (-1 {b,x,y}), HULL.
- `dx?(?<=ad|zdx)` (a gap RIGHT of p), K 0, byte entry `d`: x?=0 with `ad` gives (-1 {a}); x?=0 with `zdx` meets x
  against the consumed d: dropped; x?=1 with `ad` meets d against x: dropped; x?=1 with `zdx` gives (-1 {z}). LC =
  (-1 {a,z}), HULL. Taking the cursor at the minimum width gives (-1 {a}) and loses "zdx".
- `(?<=a)[bc]?dx?(?<=bd|cdx|ad)` (a gap on EACH side), K 1: the four width pairs and the lookbehind's two width groups (rev 2.3, per group) leave three
  alignments, (-1 {a}), (-1 {b}, -2 {a}), (-1 {c}, -2 {a}). LC = (-1 {a,b,c}), HULL. Each one-width reading loses an
  answer ("abd", "acdx", "ad").
- `b?(?<=ab)c`, K 1: the lookbehind's cursor is AT p in both alignments of `b?`, which lies left of the lookbehind's extent:
  LC = (-1 {b}, -2 {a}), EXACT.
- `(?<=item )done` (`lkb-pos`), K 0, RUN `done@0`: LC = (-1 {space}, -2 {m}, -3 {e}, -4 {t}, -5 {i}), EXACT.

NEGATIVE WIDTH-1 MEMBERS: NOT TAKEN. (i) The owner's "Negative lookarounds only veto at FINISH" (2026-11-06) stands.
(ii) A negative member needs the absent cell ("absent satisfies it"), and the absent cell breaks the restart argument
(H2's second bullet). (iii) C28 places K1's four negative walk-stuck cells in E, not (b). Given up: the spike's B
shrank `(?<![^a])x` from x0.32 to x0.36 (a win that shrank). Revisit trigger: census C-b1 naming a negative-
lookbehind cell that loses against the deny and that (E) does not recover; it then goes to the owner as
[CTX-FACTS-NEG]'s client.

THE CONTROL (standing question 2), PER CONSUMER (MEAS-4). (1) DFA handoff entries: the MACHINE reading, a pv[]-style
set read off the emitted prime, seed and next tables (and, for a D206 DFA-hosted lookbehind, the checker's own tables
that hold it) over [-w, -1] along the accepting paths through the entry's step. It must be a SUBSET of LC at every
stated offset; a walk set missing a byte the machine admits is a soundness defect. It shares the parse with the walk
and nothing after it. Where the instrument cannot identify the tables holding the lookbehind, that statement falls
to control (2) and is counted so. (2) VM attempt re-entry, hybrid prefilter and FIRST-slot compiles (no table to read):
a libpcre2 DIFFERENTIAL of the LC-spliced artifact (r242's splice method: every start offset, exhaustive short
subjects plus lit subjects), named as such. Built once, as census C-b1's instrument, kept as an opt-in check
(`tests/lookaround/`, its own script); never inside make test (D77).

## H2: pcrec's re-entry obligation, given the fact

Branch B keeps K, the landmark move and every re-entry exactly as today (S9, S11, S25, S26 AS-IS). The only change is
WHICH hits the site returns. The restart theory's obligation (restart_theory.md §1.4): every row lands "at or before the
first start of both the true and the empty-past match".

ARGUMENT (checked by T-RESTART, not assumed), for the landmark entry e with K >= 0 (LC is not stated at K < 0).
K UNBOUNDED (a handoff "unbounded" or "none", e.g. `(?<=ab)x*dq`, r244 F1): no row lands at c'-K by a static K. The
true-world bullet below still holds with [st, c') in place of [st, c'-K): by the CLAIM a rejected hit is one where
no match has its occurrence, so the filter removes only hits no match uses, whatever the consumer at T does with a
hit. This is an argument for the consumers the drill reaches (the DFA memchr site and `rx_reqrun`, rev 2.1 witnesses
A1-A3 and A6-A8, every start offset, 0 diffs), and T-RESTART's pool carries the unbounded shapes; a consumer that
lands by a K it computes at run time would need its own bullet: C-b1 counts K-unbounded statements per consumer and
names any consumer the drill did not reach (then LC is not stated there until that bullet exists). The
scan in the NEXT block is at q in `s0` with no accept and asks the site for a hit at or after q. Today the site returns
the first hit c1. With LC it returns the first hit c' that passes LC(e), and every hit c in [c1, c') fails it.
- (True world.) A true match starting at st in [q, c'-K) passes through some alignment, so it has an occurrence of
  some p in P(e) at c in [st, st+K], inside [q, c'). That c is a hit (the entry's bytes are there), and by the claim it
  passes LC(e), because LC(e) is the union over EVERY position and alignment of e. But every hit in [c1, c') failed.
  So no true match starts in [q, c'-K). (Rev 1 stated the claim for ONE position; a match through another branch then
  had its occurrence fail, which is exactly r242 F1's loss.)
- (Empty-past world, s[q..n) read as a whole subject.) Take a match there with its occurrence of some p at c''. Every
  stated d has c''+d >= q (the claim, read in that subject, requires the byte inside it). That byte is the same byte in
  the true subject, so c'' passes LC(e). No empty-past match starts in [q, c'-K) either.
- So the landing c'-K (as today: moved back by K, clamped to q, UTF-8 adjusted) lies at or before the first start of
  both kinds. The step that fails for a NEGATIVE member is the second bullet: "absent satisfies" lets an empty-past
  match need a byte before q that the true subject excludes (reason (ii) above).

A REPEATED byte (an observation, not the rule). Where one position of P(e) lies on EVERY path (a mandatory position:
both `d`s of branch 1 of `(?<=ab)dyd|xd`), the true-world bullet already goes through with that position's context
alone, so a per-branch mandatory-position LC is also sound (drilled: 0 diffs, "Answer witnesses"). The union over all
positions is what this design states: one rule for alternation and repetition. The tighter per-branch form is an
UNLOCK with its trigger: C-b1 counting entries where it adds information bits over the union.

D191 add. 3's premise ("a forward scan declines its re-entry at K < 0") on PRIMED machines: NOT on this design's path
(branch B moves no K, LC is not stated at K < 0). The question stays [L3-CONS-REENTRY]'s (r237 N-11, ruled PLAN).
Branch A is not designed; its obligation would be the K-sign family's re-argument (S11) plus the 2026-11-20 lean to
the owner (arch H2).

THE VM CONSUMERS (S12, U-a). The VM attempt loop's re-entry and the hybrid's prefilter read the same PRE site where
they land on a hit, so LC filters their hits too. The true-world bullet is engine-free; the VM has no `s0`
impersonation, so the empty-past bullet is not needed there. At T a VM BYTE landmark (e.g. `(?<=ab)d|xd --engine=vm`)
uses memchr as a presence pre-check only, not as a landing site (its rx.c has no landing `memchr` hit), so LC has no
reader there; the VM's landing consumer is the RUN site (`rx_reqrun`). Census C-b1 counts statements per consumer.

## H7: the seam for (b), and KR-1

BRANCH B, chosen. Reasons: (1) It uses the ruling's coordinates (`context-producer-home`: "starting index -3"
relative to the found entry), and, at K = 0 only, D161 add. 16's ("the kit's candidate stays the match START"); at
K != 0 the governing record is `context-producer-home` (RULING-10). (2) It leaves every K site AS-IS (S9, S11, S25,
S26), so RM-4 (rows 21, 30, 24) does not fire. (3) The check sits inside the delegated search site (D146): a pcrec-
emitted check between hit and move would be a search method on pcrec's side (D157). (4) Branch A is
[L3-CONS-REENTRY], which carries the owner's open 2026-11-20 lean.

WHAT CROSSES: THE ONE-SPAN FORM (r242 F6). On each presence entry, the entry's own span WIDENS: start -w, the context
positions -w..-1 followed by the entry's own positions as today (the RUN's per-position sets; a member's one byte).
The ASSIGNed hit stays at offset 0. For `(?<=item )done` that is the owner's span literally: "item done" at -5.
- Context positions: one byte set each, an EXACT/HULL mark each (EXACTNESS above), every one in the CORE (a read
  outside [0, n) fails the candidate), VERIFY NO (every match satisfies them; the kit may check or skip them). Reads
  below the attempt's `lo` but at or above 0 are legal: lookbehind context precedes the search start.
- The entry's own positions: exactly as today, including the RUN's `omin` floor (it applies to offset 0 and up, as
  today; never to the negative offsets).
- Why one span, not two: it is the owner's record (`context-producer-home`), the ACCEPTED arch note's ("ONE span from
  ONE producer"), and D191 item 3's ("a run outside the match is ONE run value, every reader raised together, never a
  second wider fact"): the widened entry IS that one value. The two facts rev 1 kept apart stay apart INSIDE the span:
  the context positions carry their own marks and no floor; the run's positions keep theirs. No reason for two spans
  survived this revision (the kit's run recognizer reads the entry's layout today, `req_pres_run`, emit_dfa.c
  1599-1604: whether it takes the widened layout is KR-1 question (3), a kit fact, not a reason against the form).

WHAT COMES BACK. The ASSIGNed hit: the least hit at or after `lo` whose context holds (or holds unchecked if the kit's
row skips the check). A miss is NOMATCH, as today. pcrec reads the hit exactly as today, at entry and at re-entry.
`kit_pres_picks` (register row 40): every entry carries its own context, so a pick moves nothing; the kit checks the
context of the entry it picks.

THE BOUND. `MF_MAX_BACK` = 8 bounds a window term's offset (no stated trigger). pcrec states the 8 positions nearest the
entry and cuts the rest, a stated omission (D161 add. 4, D198 (a): the first positions up to the limit are still
stated). Register row 10's kit half ([MEMFN-UNBOUNDED-SPANS]) fires only if census C-b1 counts a mover that needs more
than 8.

THE TRACE AND ITS CHECK (r242 F15). The MFPRES record APPENDS, after its last field, `ctx_w` (positions stated),
`ctx_cut` (positions dropped), `ctx_exact` (exact positions) and the missing `omin` (r237 N-2). Its one reader is
tests/memfn/run_deleg_sites.sh check 7 (reads MFPRES by position, `$3..$7` today): (b)1 EXTENDS check 7 to `$3..$11`,
extends c10_presence.tsv's fixtures to the new columns, and gives the planted-fixture control a ctx swap. Fixtures
written from this design, EACH TAGGED WITH ITS UNIT (r244 F6):
- (b)1: `(?<=abc)z` ctx_w 3, cut 0, exact 3; `(?<=abcdefghij)z` ctx_w 8, cut 2, exact 8; `(?<=ab)d|xd` ctx_w 1, cut 0,
  exact 0 (the gap-free HULL fixture); `b?(?<=ab)c` ctx_w 2, cut 0, exact 2 (two alignments, one exact set);
  `(?<=ab)c?d` ctx_w 0 (the gap bucket: not stated at (b)1).
- (b)2: `(?<=ab)c?d` moves to ctx_w 2, cut 0, exact 0 (the gap union); `dx?(?<=ad|zdx)` ctx_w 1, cut 0, exact 0.
The fixture file's header states the MFPRES columns for a WIDENED entry (r244 F5): `runlen` stays the RUN's own length
(its positions from 0, the context excluded); `members` stays the count of member entries; `ctx_w` is the context
length; a reader reconstructs the widened span as start -ctx_w, length ctx_w + runlen. MFWSTMT is NOT extended (no
in-tree reader of new columns: K35; D77), but its CONTENT moves (below).

PCREC'S OWN READERS OF THE ENTRY'S SHAPE (r244 F5). Today a MEMBER entry is one term at offset 0 and the RUN is the
last entry with `nalt == 1 && nterm == 0`; the one-span form changes both, whatever KR-1 (1)'s vocabulary answer is.
Every pcrec reader of that shape, by ROLE, and what each reads after (b)1. Cites RE-TAKEN at main 2f218a41d (rev 2.3,
r248 F21: rev 2.2 kept rev 2.1's pre-2b cites at 8d086dcd2, and 2b, d8f9ea6b9, moved emit_dfa.c and memfn_sites.c;
`grep -n 'req_pres_byte\|pcrec_memfn_pres_kind' src/gen/emit_dfa.c src/gen/memfn_sites.c`):
- THE ENTRY'S OWN BYTE (`mf_term_byte(&pspans[i].term[0])` or `term[0].set`): NINE reads (rev 2.2, F1, review r246
  GENFORM-4), by role, now 11 CALLS of the one accessor `req_pres_byte` (emit_dfa.c 1614, its `term[0]` read at
  1617): `req_set_rest_members` 1 role (1388 and 1389, two calls), `req_site_define` 1 (1717, the gate byte),
  `req_parts_in_whole` 1 (10105), `req_landmark_k` 1 (10259), `req_landmark_hit_ppm` 1 (10298), `req_pick_shadow` 4
  roles (12788 and 12790, 12857 and 12859). After (b)1 the accessor reads the byte at the entry's OFFSET 0, never
  index 0 of a widened term list (2b, LANDED d8f9ea6b9; "Small refactors"), so (b)1 changes one function, not nine
  sites.
- THE RUN-VS-MEMBER CLASSIFIER: one kind read since 2b (LANDED), `pcrec_memfn_pres_kind` (memfn_sites.c 690), read by
  `pres_record` (memfn_sites.c 831: `runlen = alts[0].spans[0].len` for the RUN) and pcrec's own `req_pres_run`
  (emit_dfa.c 1626). After (b)1 the kind read classifies by the entry's KIND (run or member), not by layout, and
  `runlen` excludes the context (the fixture header above).
- THE SPAN PRINTER: `stmt_record` (memfn_sites.c 877) prints every entry's `alts` (MFWSTMT `start`, `len`, `sets`):
  a widened RUN prints start -w, length w + L. Its one consumer is the cover-cap sweep's mover prediction (memfn_sites.c
  850's comment); (b)1 names that content move in its commit and re-runs the sweep's check.
- Kit-side, for KR-1's own grep (D94): S1106 (`pres-omin-below-start`, on compose.c's member `omin < 0` refusal). If
  the kit expresses the widening as a member `omin < 0`, that row's contract flips in the kit's change.

## (E): what pcrec sends and what it needs back (R-54's first consumer)

THE KIT DESIGNS the class-run site and its skip-or-step row (R-54 (1)-(3); spans_arch.md rev 3, kit reviews r238,
r239). This section designs only pcrec's side of the existing STAY seam (S29) and pcrec's consumer of the reply (H12).

WHAT pcrec STATES (D211; every item a FACT, D146/D157):
- THE STAY SET of each stated state, ONCE (DIS-1, reading B, pending `exit-set-form`), from the ONE pure-stay
  primitive (RM-5; owner MAIN; today `stay_set`, emit_dfa.c 5574), through today's `pcrec_memfn_term_set`. EXIT, its
  count and any short byte list are the kit's derivations (its complement in one kit place, kit_pos.c). R-54's and
  R-53's "table AND/OR short list" wording is amended by main (KR-2). No second spelling for pcrec to keep consistent
  (D187).
- THE WALKER KIND, one fact with its values (spans_arch.md's list: forward DFA state, hosted-DFA seed state, VM class
  loop, priming walk). Its SCOPING values (STAY vs EDGE vs VMSPAN/VMSTRIDE) are what kit RM-1's skip-or-step row needs
  (DIS-5 (i)), so they ride kit RM-1. The `forward-seed` value is E's seed fact (rev 1 stated it twice: RULING-5); its
  first reader is the kit's admission row at E's wiring, so it is booked THERE, with arch RM-1's membership accessor
  that computes it (D77). Its CONTENT is membership only: "q is a non-`s0` value of the primed or seeded start-index
  column", i.e. q CAN be the entry state at a re-entry. It does NOT mean "reached only by a seed" (rev 1's gloss,
  withdrawn, r242 F4): of 1,424 forward non-`s0` seed states in the flip population, 1,403 are NEXT targets of other
  states and 1,396 are reachable from `s0` ("Today numbers", C-T6). So the value does not separate C28's states from
  [OPT-3-RUNEND]'s general self-loops; C-E1's run-length census, counted per ENTRY kind, carries that separation.
- CARRIER (DIS-5 (ii)): the walker kind's own field on the ADVANCE site, stated by EVERY ADVANCE builder (STAY, EDGE,
  VMSPAN/VMSTRIDE): one carrier for one fact across builders, a kit SEAM event (`MF_SITE_ABI`) at kit RM-1. It is NOT
  an `mf_site_kind` (`MF_SK_*`) value, so roadmap A-KIND is not carried. Adding the `forward-seed` VALUE at E's wiring
  is a second event on that field, an `MF_SITE_ABI` step by the kit's own GATE rule (spans_arch: "adding values
  changes the layout and meaning of the kit's site struct, a kit SEAM event"); KR-2 asks the kit to confirm its class.
- THE BOUND (ESTATE-4): the bound pcrec states IS the existing `more` hook, per direction, never a separate "D11 rule 1"
  fact. Forward (`dir_fwd_skip`): a ceiling, D11's n-1 rule folded into `more` under a view. Reverse and landmark
  (`dir_rev_skip`): a FLOOR in `more` (`dir->bound`, or a RESOLVE machine's moving `<name>_floor`), with the view's
  n-1 rule on pcrec's ENTRY guard, outside the kit's text. Unbounded is always true for a DFA self-loop
  (`stay_advance` hardcodes `MF_SPAN_UNBOUNDED`). A kit form that derived its stop from a stated bound instead of
  `more` would read past the reverse floor: KR-2 says so. So D211 DIS-5's "bound" (which "rides with its first
  reader") IS the existing `more` hook: no field, no unit, nothing to book (r244 F12, RULING-5).
- THE SOUNDNESS EXCLUSIONS stay pcrec's, exactly today's three: the accept varies with the next byte
  (`state_acc_varies`, D11 rule 1's hazard); the state carries a scan edge (`scan_span != 0`, [OPT-5]); the prefilter
  owns `s0` (`DfaDir.prefilter_owns_start`). ELIGIBLE-ONLY (DIS-2): pcrec applies them BEFORE stating; a declined
  state is never offered, and the trace names it with its exclusion (K35). States with an EMPTY stay set are not
  offered. Rule 2 ("every position a skip passes has the same state") holds by the self-loop. NO order key goes down.

WHAT COMES BACK (DIS-2, reading C): a PER-STATE skip-or-step verdict through the existing PURE `mf_ask` ("writes no
text, defines no handle"; 5 pcrec callers at T). No new call. The kit owns the per-state method choice: the 192-of-256
rule leaves pcrec and lands kit-side measured, derived or labelled (D149). Why not define-then-read: per-state defines
break `mf_art_end` on every decline for no gain. Why not a per-machine plan call: a new call and a list reply ahead of a
measured need (D77); it is the shape if the cap is ever shown to bind (DIS-3's trigger).

WHAT pcrec KEEPS, AND THE CAP (DIS-3): each chosen state is a compare arm in pcrec's emitted loop (`emit_scan_loop`,
`dir_fwd_skip`), so the cap prices pcrec's frame. `pick_skip_states` SURVIVES as eligibility + order + cap: today's
greedy by stay count, lowest index on a tie, kept byte-identical, over the states the kit answered "skip". Only its 192
threshold (`bestcnt = 191`, emit_dfa.c 5511) leaves. The 4 (three bare literals: `out[4]`, `pass < 4`, `skip[4]`)
becomes ONE named constant, labelled UNMEASURED, with a CITED ALLOWLIST entry in tests/registry/limits_check.sh (not a
`limits.def` row; no `--list-limits` byte moves). TRIGGER to revisit (the per-machine plan call, or a measured per-arm
cost), with its POPULATION named (ESTATE-3): a machine in the 555-pattern flip population or in pcrec-bench's pinned
pattern set with MORE THAN 4 KIT-ACCEPTED STATES. The .rxt corpus is not the trigger's population: it holds synthetic
cap witnesses by design (`a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f` has 6 eligible states at 254 today). Since the kit's
verdict does not exist at census time, C-E1 reports the proxy: machines with more than 4 eligible states of stay >=
the break-even (C-E1).

WHAT pcrec EMITS once the choice is known, per chosen state, as today: the stay table (`emit_stay_table`), the entry
guard, the accept store and the brace (`dir_fwd_skip`/`dir_rev_skip`). The form-time check (b) ("state %d carries both a
stay skip and a scan edge") reads the chosen list, `pick_skip_states`' output over the kit's verdicts.

THE FRAME (DIS-4): the round-trip COLUMN is AGREED (facts yes, frame no) and closed. The frame change is reading (c): it
waits on A-PLAN's own step. This unit states facts only. The STAY site is listed among A-PLAN's one-call-door callers
whose principle-9 check still fails (no new deviation).

NO `reads_table` REPLY (DIS-6, reading A for now). TRIGGER: the first kit form that does not read `stay<K>` (an
EXIT-byte search, [OPT-NEG]) brings the reply, as reading C unless that form's design shows a reason for B.

THE KIT'S TWO NOTES ON REV 0, applied in rev 1 and kept: "none new" is the arch note's NEW-CALLS column (no NEW call),
consistent with readings B and C, not the one-call door; DIS-5 is two questions (UNIT, CARRIER), answered separately.

ORDER. RM-5 (the one pure-stay primitive) lands BEFORE kit RM-1 (the M2.1 delegation), by the literal reading of
register row 52's "else" clause (D211). Kit RM-1 is BYTE-IDENTICAL in emitted C; a mover is a STOP and a re-design (or
a D186 choice row with per-regime evidence), never a declared mover list without a timing check (RULING-11 (b)). Its
identity is argued, not assumed: the 192 rule is a pure filter (`bestcnt` resets each pass), so "kit answers skip iff
stay >= 192, pcrec greedy + cap 4" reproduces today by construction, and r242's simulation reproduced today's emitted
`_stay<K>` lists on 870 of 870 machines (ESTATE-3). The flip population exercises no order, tie or cap, so kit RM-1's
gate adds the cap/tie witness `a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f` (today stay1..stay4 in forward, reverse and
anchored) with a K35 count that the gate's population holds one, and, if R-54's row conditions on the layer or the
kit's opts (an `mf_ask` verdict reads "the art's state (denies, opts, measures, layer)", memfn.h 1608-1636), the SIMD
and opts arms (KR-2 asks). E's wiring is then only (i) the `forward-seed` value and its accessor and (ii) the kit's row
admitting seed states below 192 stay bytes, a CHOICE (D186) with the per-regime plan below. Today the 192 rule declines
all four C28 cells (C-T1).

THE IMAGE FORM (arch general form 1(ii)) is NOT designed. Census C-E2 counts the walk-stuck members the per-state form
leaves stuck. If C-E2 finds one, the 2026-11-20 lean goes to the owner BEFORE any design. H3, H4, H5 and H11 stay moot
until then, and RM-2, S6-S8, S19, S27 and S28 stay AS-IS.

## D186 kinds, arms and the per-regime evidence plan (H6)

| change | kind | bar | who owns the row |
|---|---|---|---|
| arch RM-7 as revised (2d: desc.c's per-kind rule, read by the walk; rev 2.3, R-b: the fact is unit 4's), arch RM-1 iterator, RM-5 | refactor, no-mover (2d moves no emitted byte and no listing row) | byte identity (emit_sweep both bases) and the facts stream identical with no filter | pcrec |
| kit RM-1, the M2.1 delegation (R-54 (3)) | refactor: BYTE-IDENTICAL; a mover is a STOP | byte identity + the cap/tie witness | kit + pcrec |
| LC stated on the PRE entries ((b)1 with the lookbehind-descriptions fact, (b)2) | a FACT; no kind (the lookbehind-descriptions fact likewise: a listing row, no emitted byte). Bytes move only where the kit's row renders a check | answer identity; the verdict rule once the kit renders it | pcrec (fact); kit (render) |
| the kit checks a stated context at each hit | CHOICE: a row in the kit's table ("context stated -> check"), condition on stated facts | D186 per regime; a losing regime goes to the OWNER before any narrowing (D212) | kit (KR-1) |
| E: admit `forward-seed` states below 192 stay bytes | CHOICE: the kit's per-state verdict (R-54 (2), via `mf_ask`) | D186 per regime; owner before narrowing | kit (R-54) |

THE ARMS, each comparison changing ONE axis (r242 F14; memory "speed compares apples to apples"). RULE (r244 F9): a
verdict's arm A is ALWAYS the tree the unit lands on (main as it stands when the unit is measured, every earlier unit
landed); TODAY is the go's main, before unit 2.

| comparison | arm A | arm B | the one axis that differs |
|---|---|---|---|
| (b)1 verdict | main at unit 4 (= TODAY's bytes: units 2-3 are byte-identical) | B1: LC stated, kit renders the check | the rendered check. The statement alone moves no byte (VERIFY NO; the `--harness=` lever withholding it gives arm A's bytes, checked by emit identity), so fact and render do not move together |
| (b)2 verdict | main at unit 5 (B1 if (b)1 landed) | B2: + the gap-union alignments | which entries carry a context (a wider LC) |
| kit RM-1 | TODAY | DELEG | none: byte identity, no timing |
| E verdict | main at unit 6: B (with (b)1 and (b)2 as landed; DELEG if neither landed) | B + E: the kit's row admits seed states | which states get a stay table (the cap and order are byte-identical constants). This IS the 2x2's B+E vs B pair, so the interaction with (b) is inside E's verdict, not beside it |
| end-of-go (G3, a verdict) | TODAY | main after unit 6 | every landed unit together: the "no regime slower than today" check over the whole go |
| interaction report (never a verdict) | E vs DELEG, built for the report only | | (B+E vs B) against (E vs DELEG): how much of E's effect depends on (b); reported beside E's verdict |
| layer report (never a verdict) | scalar arm | `-fmemfn-simd` arm | the kit's layer; RX_MEMFN_FORMS may move with it, reported as one flag's effect |
| G2 goal reading (never a verdict) | DENY `-fno-long-lookaround-dfa` | TODAY, new | NOT one axis: the deny swaps the engine (the VM lookaround program). "Gap closed" = (today - new) / (today - deny), with the whole engine difference in its denominator; reported as a goal reading only |

THE REGIMES, all five for every verdict (D186 add. 2; the arch note's H6 list): rare (the census's 200 KB rare
subject), dense (the census's; it flatters (b): its generator strips the lookbehind's letters), LIT (uniform over the
pattern's literal letters plus space: the regime that exposed the k = 1 defect, and the fair K3 reading), RANDOM-LIKE
(uniform bytes 0-255), and 512-BYTE CHUNKS (the same subjects cut into 512-byte calls). Both layers (D147): the scalar
default is the bar (D210); the SIMD layer is reported beside it and never decides a verdict. Bench cells: O-128's
`run-nlb-ab-cd4` and `reach-dense`, and the jitloss `lkb-pos` (if it moves, docs/spec/tuning.md §2.57's table moves in
the same change, D80).

THE METRIC PER CELL KIND (never mixed, r237 N-3; r244 F8): a cell has exactly ONE judging metric, fixed by its kind.
- POPULATION cells (555 patterns x 5 regimes, built artifacts): instructions:u only (deterministic; 6 parallel threads
  allowed, the pattern the unit).
- REPRESENTATIVE cells (the spike's representatives and the bench cells, built artifacts): cycles:u only (`taskset -c
  7`, serial, under `scripts/boxlock run`, in a timing window the owner clears); their instructions:u is reported,
  never judged.
- CENSUS cells (C-b1's HAND-EDITED artifacts, before any build): instructions:u only, a THIRD kind. The census has no
  timing slot (D191 add. 1: "a quicker census"), and a hand-edit is not the built render, so a census cell and a later
  representative cell on the same pattern are two cells on two artifacts, each with its one metric, never one cell
  with two verdicts.

THE VERDICT RULE, ONE TABLE, frozen here before any data (D206 add. 4; r242 F8; r244 F8, F9, F13). It decides the
census (unit 1) and every feature unit (4, 5, 6) and the end-of-go check; no other rule in this note decides any of
them (the census's STOP clauses are this table's lines, below). Rev 1's x1.010 instruction floor had no record and no
derivation; it is DROPPED for D206 add. 4's frozen floor, x1.044.

THE STATISTIC, per cell and arm: five separate runs (`perf stat` once each), sorted x[0] <= ... <= x[4]; MED = x[2];
IQR = x[3] - x[1] (the linear-interpolation quantiles of five values fall exactly on x[1] and x[3]; named so no
method choice can move a borderline cell). An instructions:u cell is deterministic: one run, IQR 0.

CELL OUTCOME, first match:
1. UNDECIDED: the cell's A/A spread, max(MED_1, MED_2) / min(MED_1, MED_2) over arm A run twice (five runs each),
   is above x1.044 (a ratio of 0.95 is as noisy as 1.05). The cell is then RE-RUN ONCE, the A/A pair AND arm B
   together; rules 2-4 read ONLY the re-run (MED(ref), IQR(ref) from its first arm-A set, MED(new), IQR(new) from its
   arm-B set); the first round is reported, never pooled. Still above the floor on the re-run: UNDECIDED (reported
   with its spread, never counted as a loss or a recovery).
2. LOSE: MED(new) > MED(ref) + IQR(ref) AND MED(new)/MED(ref) > x1.044.
3. RECOVERED: MED(ref) > MED(new) + IQR(new) AND MED(ref)/MED(new) > x1.044.
4. NEUTRAL: otherwise.

REGIME VERDICT, first match: LOSE (any cell LOSE) > UNDECIDED (any cell UNDECIDED) > PASS (at least one RECOVERED) >
NEUTRAL (no loss, no recovery). A SIMD-layer loss is reported; it does not make a regime LOSE (D210: scalar is the
measure). Every instructions:u ratio above 1.000 is listed in the report (information, no verdict).

COMPARISON VERDICT (one per row of THE ARMS that carries a verdict; the census reads it over its hand-edit cells),
first match:
| # | when | verdict | what happens |
|---|---|---|---|
| V1 | arm B's emit diff against arm A moves bytes OUTSIDE the arm's named axis (e.g. B1 also moves the kit's landmark pick) | INVALID | no verdict; the arm is re-split into one-axis arms and re-measured |
| V2 | any regime LOSE or UNDECIDED | OWNER | written up (cells, ratios, mechanism counters) and taken to the owner for DISCUSSION (D212 `flip-recovery-bar`), with the arch note's agenda ((i) the combined cost, (iv) one pattern on two subjects). Nothing lands, and no narrowing is designed, proposed in a row or built, before that discussion. At the census: the build waits on that discussion |
| V3 | at least one regime PASS (and no regime LOSE or UNDECIDED) | PASS | the unit lands (feature units); the build proceeds (census, for the mechanism it measured) |
| V4 | every regime NEUTRAL | STOP | the unit does NOT land, and is reported (G3 holds, G2 is not served; D191 add. 1 (b): reassess, do not push on). At the census: STOP that mechanism's units. For (b)1 only: (b)1 and (b)2 are then measured TOGETHER (arm A main at unit 4, arm B B2) before either lands, since (b)2's gap union may carry the recovery; all NEUTRAL there too: STOP (b) |
The END-OF-GO row is judged by the same table: V2 there (a regime slower than TODAY after every unit landed, e.g.
small per-unit losses that add up) goes to the owner before the go is reported done; V3 or V4 there closes the go.

DRILLED BEFORE DATA (constructed outcomes, r244 lesson 3: every constructed outcome through every rule, one verdict
each): (A) regime LIT holds one RECOVERED and one LOSE cell, the rest NEUTRAL: regime LIT = LOSE, so V2 OWNER, at the
census and at the build alike (rev 2's census STOP would have proceeded). (B) a K3 representative RECOVERED on
cycles, LOSE on instructions: at the build it is a REPRESENTATIVE cell (cycles only): RECOVERED; the census's hand-edit
of it is a CENSUS cell (instructions only), judged on its own; no cell carries both. (C) B vs TODAY PASS, E vs DELEG
PASS, B+E vs B LOSE in DENSE: E's verdict IS B+E vs B, so V2 OWNER; E does not land. (D) (b)1 all NEUTRAL: V4, the
joint (b)1+(b)2 measurement. (E) the end-of-go comparison LOSE in one regime while every unit PASSED: V2 OWNER. (F)
B1's emit diff also moves the landmark entry: V1 INVALID. (G) an A/A at 1.05, re-run at 1.03, arm B at 0.94 of the
re-run's arm A with IQRs below the gap: rule 3 on the re-run's numbers, RECOVERED.

COMBINED COST (agenda item (i)). The spike's BEP cost came from "the B check runs at every seed-state skip": the spike's
E jumped to the next landmark THROUGH the B check. The restated E does not call the PRE site (a stay skip stops on EXIT
bytes and steps on), so the two do not compose at a hit; E's verdict (B+E vs B) measures the interaction rather than
assume it absent.

## Census and size of the build (D191 add. 1)

THE FAIL-FAST CENSUS, unit 1: before any code commit, on the go's main, no build. COST: a lane-day, not D191 add. 1's
hour (MEAS-6): a new table reader over 555 artifacts plus about 35 hand-spliced artifacts. The parallel unit is the
PATTERN (555 independent compile + count jobs, instructions:u in parallel); the census runs NO cycles (its hand-edit
cells are CENSUS cells, instructions:u). Each item names what it must SHOW for its mechanism to proceed; its verdict
is THE VERDICT RULE's comparison table (V1-V4), never a rule of its own (r244 F8).

- C-b1 ((b) population and movers). MUST SHOW: at least one hand-edited CENSUS cell RECOVERED in some regime, and no
  regime LOSE or UNDECIDED (V3); else V2 (owner first) or V4 (STOP (b)). Instrument: the CONTROL (H1), run over every
  presence ENTRY (not statement) of every PRE-site statement in the 555-pattern population and in the corpus's handoff
  and FIRST-slot compiles. Counts, per entry and per consumer (DFA handoff entry and re-entry, VM attempt re-entry,
  hybrid): entries gaining at least one position; their information bits (`pcrec_req_info`'s 8 - ceil(log2 |S|)) split
  EXACT and HULL; positions cut at 8; LC's EMPTY entries, split by cause (a wall or unbounded piece adjacent, r244 F1; a
  branch with no context, a negative-only branch, r244 F2); the omission buckets of "LC IS NOT STATED" ((i) K < 0, (ii)
  over the alignment cap, (iii) gap alignments, counted separately so (b)1's and (b)2's populations are both known);
  the distribution of the alignment COUNT (r244 F3; the cap's trigger); entries where a tighter reading would add bits
  (the per-branch mandatory-position form, H2; an unbounded repeat's mandatory copies, H1 "WHERE A MAP ENDS"); entries
  whose LC differs between the walk's P(e) and LC's superset P(e), and entries a per-alternative count would make
  EXACT where the per-group count is HULL (rev 2.3, r248 F5, F17: EXACTNESS "THE SUPERSET P(e) CAN DEMOTE"; a bench
  cell only on a mover); EMPTY entries by the EMPTY CLAUSE's cause and lookbehinds `unplaced` by reason (r248 F1,
  F2). The performance mover: the spike's hand-edit method in the window form, on the K3 representatives and the K > 0 handoffs
  (`(?<=ab)c?d`, `b?(?<=ab)c`, `(?<=qz)x?a:`, `(?<=ab)\d{4,8}c`, `(?<=ab)d|xd`), all five regimes, CENSUS cells.
- C-E1 (E run lengths). MUST SHOW: in at least one regime, 5% or more of subject bytes inside seed-entered runs
  longer than B (else STOP E's wiring only, never kit RM-1). ONE HOME (MEAS-7): this is [CLASS-RUN-SKIP]'s own
  run-length census per consumer; whichever lane runs first is the cited home, and this design adds two requirements
  to it: (1) count runs per ENTRY kind (a run entered at a seed vs one entered by a NEXT edge), and the NEXT-target
  seed states (r242 F4); (2) read `s0` and the scan-head range from each artifact, never assume `s0` = 0 (ESTATE-2).
  Population: the primed machines with a non-`s0` seed state staying on 32-191 bytes (18 at T, C-T5) plus the O-128
  bench subjects, five regimes. Output: a run-length histogram per consumer (`forward-seed` and `forward`), handed to
  the kit for R-54 (2); and the DIS-3 proxy (machines with more than 4 eligible states of stay >= the break-even). The
  break-even B is [OPT-3-RUNEND]'s: runs of 2-6 bytes pay a ~19 c mispredicted exit, so B = 6. The 5% is this
  census's own cut, labelled (D149): a manager-adjustable choice, frozen before data. (C-E1 is a COUNT, not a timing
  comparison: E's per-regime timing verdict is the build's, unit 6.)
- C-E2 (the image-form trigger). MUST SHOW: zero still-stuck members (then the image form stays out). Over the
  walk-stuck members (the spike's 8, plus any C-E1 machine whose seed states alternate): with the per-state skip
  hand-edited in, a member is STILL STUCK when its table steps are at least 50% of the subject length (labelled,
  D149). Non-zero: the 2026-11-20 lean goes to the owner first; E's per-state units are not stopped by it.

THE UNITS, IN ORDER, WITH ROUGH SIZE (estimates from the sites named in this note, not measured; S = under ~100 changed
lines, M = ~100-300, L = more; each carries its tests, sabotage rows and docs in the same change):

| # | unit | owner | size | gate |
|---|---|---|---|---|
| 1 | census C-b1, C-E1, C-E2 | pcrec lane | a lane-day, report only | the verdict table at the census |
| 2a | RM-5, the one pure-stay primitive | pcrec | S (one function, two joiners, one anchor, one sabotage row) | byte identity. LANDED d8f9ea6b9 (`dfa_edge_stays`, S4610) |
| 2b | the entry-byte accessor ("Small refactors") | pcrec | S (one function, nine call sites) | byte identity. LANDED d8f9ea6b9 (`req_pres_byte`, `pcrec_memfn_pres_kind`) |
| 2c | arch RM-1, the seed-image iterator | pcrec | S-M (one iterator, three joiners, start_readers rows, three plants) | byte identity. BUILT (lane/flipref2, ae894f6e8), under review r247 |
| 2d | arch RM-7 as revised (D168 add. 5): desc.c's per-kind description rule (the run walk reads it, the `A_REP` decision asked once, F7 (B)); rev 2.3, R-b: the rule only | pcrec | S-M (the rule and the byte alphabet in desc.c and desc.h; the walk's default description writes and T2 row 1's predicate routed to it; the three restored-arm overrides (rev 2.4: `rep`, r249 F3); S1905/S1906, S1925/S1926 re-anchored; one sabotage row; NO re-anchored item row; no facts.def, facts.c or listing change) | byte identity on every emitted stream; the FACTS stream identical with NO filter; `--emit-facts` identical under every restore arm, with the three override witnesses named |
| 3 | KR-1's seam event; kit RM-1 (the M2.1 delegation) | kit (pcrec's half: the per-state `mf_ask` read, the named cap constant) | kit-sized; pcrec's half S | byte identity + cap/tie witness |
| 4 | (b)1: the lookbehind-descriptions fact (R-b) and LC without gap alignments | pcrec + the kit's render | L, as TWO commits (r248 F14): (1) the fact: one new owner file with its iterative walk (placement, `A_CTX` PREV, nesting, bounds), its PF_FACT row with record field, empty value, renderer and derive arm, its facts_listing paragraph, the limits.def reader hunk (F16), its fixture check, the `lbdesc-*` rows and `pdrule-split-as-copies`' fact witness; (2) LC: the derivation with the placement and the alignment cap, its PF_FACT row, MFPRES append, check 7, fixtures, the `--harness=` lever, .rxt rows, the (b)1 sabotage rows | answer identity; the verdict table; and the checks 2d's rev 2.2 gate carried: the facts stream identical once BOTH new rows are filtered (named in the gate command; the detector that LC's `_stated` read moved no `used` cell of `req_whole_run`/`req_set`/`req_set_maxoff`), `--emit-facts` under every restore arm identical but the two rows, the fact's value identical under `-fno-req-byte`, `-fno-req-run` and `-fno-req-run-fold`, and the [DD-10] nested-lookbehind depth row |
| 5 | (b)2: the gap alignments | pcrec | S-M (the width-group enumeration both sides, the cap; T-WIN by the D27 author) | answer identity; the verdict table |
| 6 | E wiring: the membership accessor, the `forward-seed` value, the kit's seed-state row | pcrec S + kit | S (pcrec) | answer identity; the verdict table (B+E vs B) |
| end | the end-of-go comparison | pcrec lane | timing window | the verdict table, TODAY vs main |

A mechanism stopped at its census lands none of its own units (D191 add. 2): C-b1's STOP drops 2b, 2d, 4 (with the
lookbehind-descriptions fact) and 5;
C-E1's STOP drops 2c and 6. 2a (RM-5) and 3 land either way: they are [CLASS-RUN-SKIP]'s prerequisites (D211, register
row 52), and C-E1 never stops kit RM-1.

## Small refactors (D191 add. 2)

The answer-identical refactors this build carries, LISTED for the owner's pre-go briefing (D191 add. 2: "small
refactors are expected and part of the process ... they do not require individual go's"). None needs its own go. Each
lands before its feature unit (the order in "Census and size of the build": 2a-2d), byte-identical, with the arch
note's gate (scripts/emit_sweep.py at both bases, `--extra='-e utf8'` and the start arms, the deny arm
`-fno-long-lookaround-dfa`). Four fire: RM-5, the entry-byte accessor, arch RM-1, arch RM-7 (as revised under D168
add. 5; rev 2.3, R-b: the byte-identical rule refactor ONLY, the lookbehind-descriptions fact being unit 4's). STATE
(rev 2.3): 2a and 2b LANDED (main d8f9ea6b9); 2c BUILT (lane/flipref2, ae894f6e8), under review r247; 2d re-specified
below, not built; it may build ahead of unit 4's soundness re-check (r248 ruling).

- 2a. RM-5 (S29, S16; register row 52; OWNER MAIN; r238's RM-A is this unit; LANDS BEFORE kit RM-1, D211): ONE "is this
  edge a pure stay" primitive. HOME: emit_dfa.c, beside its readers (`stay_set` is its home today), so
  tests/memfn/site_manifest.tsv's STAY companions `stay_set,emit_stay_table` stay defined under src/gen and C17 stays
  green (READY-5 (b)). JOINERS, by shape at T (`tr[..] ==/!= state` over src/gen, src/opt, src/ir): TWO,
  `pick_skip_states`' per-class count (emit_dfa.c 5562) and `cand_from_escapes` (4843, the complement, an EXIT set).
  NOT joiners (not pure stays): `dfa_reseed_exact` 9049 (edge to a seed), `dfa_s0_reentered` 10469, known.c:117 (edge
  INTO t), scanedge.c 311 and 789, dfa.c 1787. Checks that bind: S01, S78 (`pick_skip_states`), S614 (`dir_fwd_skip`),
  S72 (`dir_rev_skip`), and the NEW anchor this unit adds (the primitive answering, against a stay-skip witness; the
  sabotage row `stay-primitive-neighbour`). Deletes the two inline tests. LANDED (d8f9ea6b9): the primitive is
  `dfa_edge_stays`, its row S4610. F4 (review r246 GENFORM-1, rev 2.2): src/opt/scanedge.c asks the same pure-stay
  question three more times THROUGH LOCALS (:586 `nx == s`, the unbounded self-loop head; :459 and :505, `t == p`,
  `t == s` exclusion guards over `tr[cls]`), which the shape grep above cannot see; src/opt cannot call a `static` in
  emit_dfa.c. Ruled a PLAN ride-along on register row 52: its event is the next unit that touches scanedge's
  self-loop test or kit RM-1's delegation (move the primitive inline beside `pcrec_scan_has` and route the three).
- 2b. THE ENTRY-BYTE ACCESSOR (r244 F5; new in rev 2.1; inside the arch note's S1 site, no new site): ONE function
  "the byte of presence entry i at its offset 0" beside `req_pres_spans`, joining the nine `term[0]` reads by role
  (`req_set_rest_members` 1, `req_site_define` 1, `req_parts_in_whole` 1, `req_landmark_k` 1, `req_landmark_hit_ppm`
  1, `req_pick_shadow` 4; rev 2.2 F1: rev 2.1's "`req_site_define` x2" counted its second read, the entry's `need`;
  H7 "PCREC'S OWN READERS") at byte identity, and the run-vs-member test (`req_pres_run`,
  `pres_record`) joined to one "entry kind" read. Why first: (b)1 then changes one function where the entry's layout
  widens, and a missed reader cannot read a context byte as the gate or the landmark (the latent answer risk r244
  READY-3 names). Checks: S1101, S1102, S3048, S3412 (anchored in `req_pres_spans`, C26) re-checked by
  `scripts/m6read_check_sab_anchors.py`; the trace build's pick shadow unchanged (check 7's fixtures). F2 (rev 2.2):
  S459 (`S459-set-rest-retests-lead`) sits in `req_set_rest_members` and needed a re-anchor this text did not name;
  the build re-anchored it. LANDED (d8f9ea6b9): `req_pres_byte` and `pcrec_memfn_pres_kind`.
- 2c. ARCH RM-1 (S5): the plain SEED-IMAGE ITERATOR over (row, atom, cell) beside `pcrec_dfa_seed_of`, with the `s1g`
  opt-in, joining `unanch_start`, `reseed_cell_accepts` and `dfa_form_derive`'s precondition (8) loop at byte identity.
  ORDER: atom-major with `s1g` interleaved after each atom's rows, precondition (8)'s own order (its internal-error text
  names the first failing (u, row), kept); the two other joiners are order-free (`||` accumulation, early return).
  The image-MEMBERSHIP accessor is NOT in this unit: its first reader is E's wiring (the `forward-seed` value), so it
  lands there (D77; RULING-5). PLANTS, one per joiner (the joiners carry no anchor; READY-2):
  `seedit-unanch-rows` (the iterator stops after row 0; DETECTED by a BYTE witness, rev 2.4 per review r247
  CHECKS-1+3: `unanch_start`'s row loop feeds only `start_acc`, a widening the code records as NOT load-bearing for
  ANSWERS, emit_dfa.c 5076-5093, "21 corpus artifacts and 0 answers", but `start_acc` gates the prefilter kind, so
  row 0 alone moves BYTES: r247 measured the plant moving `RX_DFA_PREFILTER` from `none` on 6 corpus patterns at
  default flags and 6 under `--engine=dfa`, answers held; so the row is bound by two `none` stamp rows, `(?<=c|zca)a*`
  and `(?<=a|bc)d*`, in tests/lookaround/run_product_emit.sh, lane flipref2x. Rev 2.1-2.3's sentence, from r244 F7,
  "no answer or byte detector exists", was true for answers only. The plant keeps the iterator's constructor and
  clamps it to row 0, so it models the named defect and is not caught by start_readers_check.py for the wrong
  reason), `seedit-reseed-live` (a live filter enters
  `reseed_cell_accepts`; witness: S4484's), and `seedit-pre8-s1g` (the iterator drops `s1g`; precondition (8) never
  fires on a valid compile, so no answer or byte moves; rev 2.4 per review r247 CHECKS-4: the `\G` opt-in is its own
  NAMED constructor, `pcrec_dfa_seed_iter_g`, so tests/core/start_readers.tsv's `dfa_form_derive` row counts
  `+pcrec_dfa_seed_iter_g` and the row is DETECTED by `core`, lane flipref2x; rev 2.1-2.3 called it REACH-ONLY). F3 (rev 2.2, 2c
  finding C1): rev 2.1's witness, "a primed `\G` compile", does not exist on the DFA route: over the corpus's 7,171
  distinct pattern lines no compile that enters the (8) loop has `s1g` != `s1u` (a primed `\G` host routes to the VM),
  so the witness is the primed compile that DOES enter the loop, its `s1g` cells equal to its row-0 cells (S4622's
  header). BUILT (ae894f6e8): `PcrecSeedIter`, `pcrec_dfa_seed_iter`/`_next`; review r247 ruled, its fixes on lane flipref2x
  (b4313959e: the `\G` constructor `pcrec_dfa_seed_iter_g`, the S4620 re-spell and byte witness, S4622 census-bound).
  start_readers (READY-3): tests/core/start_readers.tsv's `unanch_start EMPTY s0 +pcrec_dfa_pair_matches_nothing
  +pcrec_dfa_seed_rows` row trades `+pcrec_dfa_seed_rows` for `+<iterator>`; its `dfa_form_derive EMIT s0,s1g` row
  becomes `s0 +pcrec_dfa_seed_iter_g` (the `s1g` read moves into the iterator's named `\G` constructor, r247
  CHECKS-4); the iterator gets its own row; `start_readers_check.py` is run
  before the unit's make test. At E's wiring the accessor gets an ACCESSOR row and joins the check's SEED_FACTS tuple
  (it is a SEED-FACT-ACCESSORS family member, dfa.c:4186).
- 2d. ARCH RM-7 AS REVISED (D168 add. 5, the owner's `item-home`, option (b); r242 F5; r244 F4, F10, F14; flipref2
  finding D1; rev 2.3: R-b and r248 F6-F10). Rev 2.1's shape (the item's assembly moved req.c -> desc.c and stored,
  its five anchored rows re-anchored) is WITHDRAWN: the item is the walk's output and stays its private data (H1 "THE
  LOOKBEHIND DESCRIPTIONS AND RM-7"). Rev 2.2's part (ii), the lookbehind-descriptions fact, MOVED WHOLESALE to unit 4
  under R-b (its owner file, PF_FACT row, listing paragraph, fixture check, gate filter and `lbdesc-*` rows: "Units"
  item 4). 2d is THE RULE only, a byte-identical refactor:
  desc.c gains the piece description's per-kind rule and the public byte alphabet (req.c's `rb_pd_join`/`rb_pd_same`/
  `rb_pd_bytes` move beside it; desc.h's header lines naming the alphabet's home, desc.h 20-21, and desc.c's header
  move with it); the run walk's DEFAULT description writes read the rule (`rb_class_into`, `rb_zero_into`'s two
  `rb_zero_unit_into` arguments (`pcrec_pd_unit()`, `pcrec_pd_zero()`), `rb_zero_item_fin`'s `zero`, `rb_gap_into`,
  and, under F7 (B), the ONE `A_REP` decision asked per repeat, which is T2 row 1's predicate (`rb_rep_width0`) and the
  description `rb_rep_unit_val`, `rb_rep_exact_val` and `rb_rep_split_val` write); the walk's spine steps for
  `A_CAP`/`A_ATOMIC`/`A_WCLASS` stay its own, the rule's identity arms. The RESTORED arms keep their own writes (H1 (1)
  "HOW THE RUN WALK READS IT"): `rb_assert_into`, `rb_rep_best_val`, `rb_rep_gap_val` (each `none`), and three OVERRIDES
  of the rule's decision: restored `empty` (rows 2-3 reached with a width-0 body write today's `pow`/`none`; F7 (B),
  ruled), restored `zero` (row 1's predicate is today's `runs.maxw == 0`; found in rev 2.3, ruled 2026-12-18, r249's
  ruling (i)) and restored `rep` (the same predicate; rev 2.4, r249 F3): under EVERY restored arm row 1's predicate is
  today's `runs.maxw == 0`. `pcrec_req_walk`'s
  `PdCfg` names the moved alphabet. NOT touched: `rb_look_item`, `rb_ctx_item`, `rb_zero_look_pos`,
  `rb_guard_of_head` (the item and its guard read nothing new). Separable: 2d touches desc.c, desc.h and req.c only
  (r248 ready2d (b)); altnf.c reads only the head with its own alphabet (`anf_pd_cls`), not a reader of the moved byte
  alphabet; src/facts/CLAUDE.md and NOTES.md lines naming the alphabet's home move with it (grep at the build).
  GATE: scripts/emit_sweep.py at both bases on every arm the earlier units ran (base `--features all`, `--extra='-e
  utf8'`, `--arms start` with the harness binary, the deny arm `-fno-long-lookaround-dfa`, `--trace`): every emitted
  stream `movers=0 asymmetric=0`, the FACTS stream (stream 6) included, with NO filter (R-b: 2d adds no row), so
  `req_pieces`, `req_whole_run`, `req_set` and `req_set_maxoff`, the walk's outputs that read the rule, do not move;
  and `--emit-facts` over the corpus under each restore arm (`build/pcrec-harness --harness=restore=<arm>`, the arms of
  src/facts/walk_arms.def) identical REF vs SUBJECT, with the three override witnesses run by NAME beside the corpus
  (the corpus is SUSPECTED blind to them, r248 F7: its width-0 repeats in lookbehind bodies sit at the pattern start):
  `[ab](?<=(?:a{0})*b)x` under `restore=empty` (today `req_set 120`, `req_whole_run none`) , `xy(?:\b)*zw` under
  `restore=zero` (today `req_whole_run 78797a77`) and `xy(?:a{0})*zw` under `restore=rep` (today `req_whole_run
  78797a77`; rev 2.4, r249 F3).
  The description override (req.c `rb_rep_desc`) is keyed on ANY restored arm, so under all THREE arms (`empty`, `zero`,
  `rep`) rows 1-3 keep their own old write; it is load-bearing under `empty` (rows 2-3) AND under `zero` and `rep`
  (row 1's own unit), and run_facts_checks.sh's [facts-rep] holds a `req_pieces` witness for each of the last two,
  `xy(?:\b){2}(?:zw|u)` under `restore=zero` and `xy(?:a{0}){2,3}(?:zw|u)` under `restore=rep` (r250 F1).
  CHECKS THAT BIND: tests/codegen/run_facts_checks.sh unchanged ([facts-include]: desc.c still includes no
  `facts_derive.h`, the CARVE list unchanged; no facts.def row moves); the L1-L3 corpora and the D27 cells' declared
  tables under tests/lookaround (the walk unchanged); the [DD-10] deep-nesting rows of
  tests/registry/run_registry_tests.sh (the walk's depth unchanged). The rule's walk-side fixture: `x(?:ab){1,2}(?:y|zz)`
  lists `req_pieces` `none` with `why` `decline:not-fixed-width` (r248 F9: the one-group `x(?:ab){1,2}y` moves only
  the `why` column under the plant, `decline:one-group`, so a value-column fixture passes the plant; the two-group
  witness's VALUE moves, to `4:`/`5:` pieces). Its home: run_facts_checks.sh's [facts-arm] section or a corpus `.rxt`
  facts row (the build picks; tests/lookaround/ is the fact's, at unit 4).
  ANCHORS: the rows in every function 2d touches, by `python3 -I scripts/anchor_map.py` at main 2f218a41d (src
  identical to 458649680): S1910, S3374 (`rb_rep_unit_val`), S1907, S3382 (`pcrec_req_walk`), S1653, S1927
  (`rb_row_into`), S1887, S465 (`rb_walk_at`), S1886 (`pcrec_pd_cat`), S1920 (`pcrec_pd_pow`), S1891, S3357
  (`pcrec_ph_node`: the new rule must not repeat their anchor text); rev 2.3 adds S1925 and S1926 (`rb_zero_into`:
  S1926's SAB_BEFORE is exactly the `RB_ZERO_UNIT` line whose `pcrec_pd_zero()` argument the rule rewrites, S1925 its
  column-aligned `RB_ZERO_ITEM` sibling; r248 F10) and, under F7 (B), S1905 and S1906 (`rb_rep_width0`, SAB_BEFORE
  `return b->runs.maxw == 0;`, the line the rule's decision replaces at the default arms); S1921, S1922
  (`rb_rep_rows`' EXACT/SPLIT rows) and S1928, S1929 (`rb_zero_rows`' rows) only if the build changes those row tables
  (the design does not). Each is re-checked by `scripts/m6read_check_sab_anchors.py` before delivery; S3372, S3373,
  S3376, S3377 and S3378 are NOT moved and still anchor once each. The rows anchored in `req_pres_spans` (C26: S1101,
  S1102, S3048, S3412) bind 2b and (b)1, not 2d.
  NEW SABOTAGE ROW: `pdrule-split-as-copies` ([2d], its WALK reader; its fact reader at unit 4); it runs
  tests/ci/cloud_population.sh and `check_sab_reach_arms.py --selftest` (BOILERPLATE).
  [CTX-SIDES-PRODUCER] (scheduled): under D168 add. 5 it moves the item only if it needs the item AS THE WALK BUILDS
  IT; if it needs description facts it reads unit 4's lookbehind-descriptions fact for its LOOKBEHIND side, and its
  LOOKAHEAD side (`ctx_after`) has no description-layer fact yet (H1 "THE LOOKAHEAD SIDE IS A NAMED GAP"; r248 F20); it
  no longer "owns this unit".
  DELETES: req.c's private byte alphabet (moved), the walk's inline per-kind description choices (now the rule's) and
  row 1's inline width-0 test at the default arms; nothing of the item.
- NOT fired, each with its reason. RM-4: branch B moves no K site. RM-2 and P-2: no image form, no NEXT row. Kit RM-1 is
  [CLASS-RUN-SKIP]'s unit, listed in the go as a prerequisite, not a refactor of this go. R-b0: withdrawn (the
  per-entry attach point exists; its four anchors S1101, S1102, S3048, S3412 stay put).
- THE SIBLING (r242 F19, RULING-8). COVER already states context beside its origin as a separate one-position side span
  (known.c `cover_window`). LC's one-span form is the owner's form for the PRE entry; whether COVER's side spans move to
  it is [CTX-SIDES-PRODUCER]'s question at its start (its trigger), not built now (D77).

## Units and their landing order (for the go; ids at the go)

Sizes and gates: "Census and size of the build". This section holds each unit's content.

1. Census C-b1, C-E1, C-E2 (report; no code).
2. 2a RM-5; 2b the entry-byte accessor; 2c arch RM-1's iterator; 2d arch RM-7 as revised (desc.c's per-kind
   description rule, read by the run walk; D168 add. 5; rev 2.3, R-b: the rule only) (pcrec; byte-identical; each
   separable; "Small refactors"). 2a, 2b LANDED (d8f9ea6b9); 2c BUILT, review r247 ruled (fixes on lane flipref2x).
3. Kit: KR-1's seam event (an `MF_SITE_ABI` step; its reader list found by grep in that change, D94). Kit RM-1 (R-54
   (1) + (3)), after RM-5 (D211): the per-state verdict via `mf_ask`, the walker kind's field with its SCOPING values on
   the ADVANCE site (an `MF_SITE_ABI` step), `pick_skip_states` cut to eligibility + order + cap with the 4 as one named
   UNMEASURED constant and a cited allowlist entry. Whether the two `MF_SITE_ABI` steps are one event (same kit unit)
   and their order against [FLAG-DEMOTE] (next session) is the kit's (register row 47; KR-1, KR-2).
4. (b)1, pcrec, TWO COMMITS (rev 2.3, R-b and r248 F14; size L):
   (4.1) THE LOOKBEHIND-DESCRIPTIONS FACT (H1 "THE LOOKBEHIND DESCRIPTIONS AND RM-7" (2), moved here from rev 2.2's 2d):
   one new owner FILE under src/facts/ (name at the build; the directory's CLAUDE.md gains its line), its facts.def row
   (epoch 2, PF_CORE, deny 0, xdeny 0, that owner file, depends ""), its record field, empty value, renderer arm and
   derive arm (`pf_derive`, no `default:`), no `_stated` accessor (D77), the placement (THE PLACEMENT RULE) carried per
   item. `--emit-facts` GAINS ONE ROW per encoding (D80: docs/spec/facts_listing.md §4.1.2 gains the row's `value`
   paragraph, spelled as H1 "THE LISTING VALUE"; its `why` and `used no`). The limits.def description hunk for
   `PCREC_MAX_REQ_PIECES` and `PCREC_MAX_REQ_RUN_SCAN` (a further reader of each; the `--list-limits` bytes move; r248
   F16). Lands with its FIXTURE CHECK (home at the build, under tests/lookaround/, run by make test), its expected values
   written from THIS TEXT, never from the built output (learnings §3), each in full (r248 F13):
   * `(?<=ab|xyz)c` -> `L1@=2:[97][98]!|3:[120][121][122]!`
   * `(?<=ab(?:c|de))x` -> `L1@=3:[97][98][99]!|4:[97][98][100][101]!`
   * `(?<=ab|cd)x` -> `L1@=2:[97,99][98,100]` (one hull-merged group, NOT exact: the mark is absent)
   * `(?<!ab)c` -> `none` (`decline:no-lookbehind`)
   * `(?<!x)(?<=ab)d` -> `L1@=2:[97][98]!`
   * `(?<=[ab])c` -> `L1@=1:[97,98]!`, and the same under `--harness=no-ctx-node`
   * `(?=[ab])c` -> `none` (`decline:no-lookbehind`; an `A_CTX` NEXT is not listed)
   * `(?m)^c` and `\bc` -> `none` (`decline:no-lookbehind`; MLINE_BOL and BOUNDARY are not the PREV row; r248 F12)
   * `(?=(?<=ab)c)c` -> `L1@=unplaced:in-lookaround` (nested in a positive lookahead; [r258 F2] STAGED IN (b)1)
   * `(?<=(?<=a)b)c` -> `L1@=1:[98];L2@=unplaced:in-lookaround` (pre-order: the outer first; the inner is the outer
     body's `zero`, so the outer's group is not exact, [r258 F3] THE ZERO-VS-UNIT SPLIT; the inner is STAGED, F2)
   * `(?:(?<=ab))+cd` -> `L1@=unplaced:zero-width-repeat` ([r258 F2] STAGED IN (b)1)
   * `(?:(?<=ab))?cd` -> `L1@=unplaced:under-optional`; `(?:(?<=ab)){0}cd` the same, or `none`
     (`decline:no-lookbehind`) if the lowered tree no longer holds the `{0}` group (the build reads which; either way
     no description is listed)
   * `(?!(?<=ab))cd` and `(?<!b(?<=ab))cd` -> `L1@=unplaced:under-negative`
   * `(?:(?<=b)|(?<=x))cd` -> `L1@A1.1=1:[98]!;L2@A1.2=1:[120]!`
   * `(?:x(?<=ax)|y)cd` -> `L1@A1.1=2:[97][120]!`
   * `(?<=ab{1,2})c` -> `L1@=none:not-fixed-width` (the fact-side witness of `pdrule-split-as-copies`: under the plant
     `L1@=2:[97][98]!`; r248 F9, READY4-11)
   * `(?<=ab)c` with `-fno-req-byte`, `-fno-req-run` and `-fno-req-run-fold`: the same value as without (deny 0)
   (The exact mark on a one-byte `A_CTX` set: the group is exact by the description's own bit, a set of members, D187
   add. 1, as `(?<=[ab])`'s `1:[97,98]!`; the build confirms the bit `pcrec_pd_pos` sets and fixes the fixture to the
   TEXT's rule if they disagree only after a ruling.)
   OWED (r250 F7): fixtures for the description rule's caller-less arms land with unit 4 (A_WCLASS, A_CAP, A_ATOMIC,
   A_REP's composition, `pd_body`'s fail, A_CLASS with pos NULL: no 2d caller reaches them), one per arm through the
   fact's walk, e.g. `(?<=(a)b)c`, `(?<=(?>ab))c`, `(?<=(?:ab){2})c`, `(?<=(?:\b){0,2}a)c`.
   (4.2) LC, on every presence entry WITHOUT gap alignments (one alignment per position, per lookbehind width group
   and per branch choice: alternation and repetition, each choice per INSTANCE (per repeat copy) and a merged position
   per merged branch (rev 2.4, r249 F1, F2), the alternation keys numbered over the whole tree (r249 F4), each lookbehind's stated width groups and placement (4.1's
   fact), walls and unbounded pieces ending the map, negative lookbehinds constraining nothing, THE EMPTY CLAUSE, the
   alignment cap with its named UNMEASURED constant and allowlist entry (H1 "THE BOUNDS"); no bounded variable-width
   piece that moves a context byte: those entries are the "gap" bucket of LC IS NOT STATED). The PF_FACT row (r242 F16;
   its name chosen at the build): epoch 2 (as `req_landmark_maxoff`), kind PF_DERIVED, DENY mask 0 (as
   `req_landmark_maxoff`), owner a NAMED src/facts FILE (r248 F18: the column names a file; the build writes either
   4.1's owner file or req.c, the file holding the derivation), depends `req_whole_run req_set req_set_maxoff` and 4.1's
   lookbehind-descriptions fact (never the walk's item, which is not a fact); so no docs/spec/tuning.md "Facts emptied"
   line moves (run_facts_checks.sh check 4); a non-zero mask chosen at the build edits every listed flag's "Facts
   emptied" line (§2.27¶5, §2.28¶8 for the run and byte flags) in the same change. docs/spec/facts_listing.md gains the
   row's §4.1.2 `value` paragraph; its `used` reads `no` (stating a span to the kit never sets it, §4.1¶2), which holds
   ONLY because `req_pres_spans` reads LC through a NON-PASS accessor (`pcrec_fact_<lc>_stated`, facts.h's B3a pattern
   beside `pcrec_fact_req_set_stated`), and LC's derivation reads its inputs as NON-PASS reads too (r244 F4: inside
   `pf_derive` a derivation's ask is `pf_ask(cx, PF_<id>, false)`, which never sets `used`, so 4.1's fact needs no
   `_stated` accessor and reads `used no`). LC reads nothing of the run walk's PRIVATE state (`rr_alt_union`, `RbRuns`,
   the item; its depends are walk OUTPUTS, stated facts, r248 F19): P(e) comes from the entry facts and the IR (H1 "HOW
   LC FINDS P(e) WITHOUT THE WALK"), the consumed positions from the IR through 2d's desc.c rule, each lookbehind's
   sets and placement from 4.1's fact. Stated on the PRE entries with the MFPRES append, check 7's extension and its
   (b)1 fixtures (H7), and a `--harness=` lever that withholds the statement (D195; no public bit). The entry's readers
   (H7 "PCREC'S OWN READERS") read through 2b's accessor; the MFWSTMT content move is named in the commit. Checks that
   bind: C26's rows (S1101, S1102, S3048, S3412, anchored in `req_pres_spans`), the (b)1 sabotage rows (tagged below).
   Program bytes move where the kit renders the check: D207 (B) re-pin at the same abi; an abi step only if a stamp,
   interface or SCAFFOLDING byte moves (the kit's render states which, D207; READY-12). [r258 F11 (b)] The step is
   the KIT's render's: landctx_design.md ("What moves bytes, abi and spec") owns it, and unit 4 took it (116 -> 117:
   the run comment's PC1 form, emitted under `-fcomments`).
   UNIT 4's GATE carries what rev 2.2 put on 2d's (r248 F14): the facts stream identical once BOTH new rows (the fact's
   and LC's) are filtered, the filter named in the gate command; `--emit-facts` under every restore arm identical but
   the two rows; the fact's value identical under `-fno-req-byte`, `-fno-req-run` and `-fno-req-run-fold` (fixture
   above); tests/codegen/run_facts_checks.sh ([facts-complete] one row per facts.def row per encoding; [facts-include]
   the new owner includes `facts_derive.h`, desc.c still does not, the CARVE list unchanged; check 4 unchanged); and a
   [DD-10] nested-lookbehind depth row for the fact's walk in tests/registry/run_registry_tests.sh if none reaches it
   (test-stackdepth is in make test; it reaches the walk only where LC or `--emit-facts` asks it; grep at the build).
5. (b)2, pcrec: the gap alignments (a bounded variable-width piece on either side of the position; the
   alignment cap now counts their width groups too), separately gated because it carries T-WIN's K > 0 risk. Lands the (b)2 fixtures
   and sabotage rows (tagged below); the D27 author's T-WIN rows land here.
6. E wiring: arch RM-1's membership accessor and the walker kind's `forward-seed` value (the kit's value event, KR-2);
   the kit's per-state verdict admits seed states under R-54 (2)'s evidence.

## What is deleted (r242 F9)

- RM-5: the two inline pure-stay tests (`pick_skip_states`' count, `cand_from_escapes`).
- Arch RM-1: the three joiners' hand row x atom loops (`unanch_start`, `reseed_cell_accepts`, precondition (8)).
- Arch RM-7 as revised (rev 2.2, D168 add. 5; 2d under R-b): req.c's private byte alphabet (`rb_pd_join`, `rb_pd_same`,
  `rb_pd_bytes`, moved to desc.c), the run walk's inline per-kind description choices (now desc.c's rule) and T2 row
  1's inline width-0 test at the default arms (F7 (B); the restored arms keep theirs). NOT
  deleted: the item (`rb_look_item`, `rb_ctx_item`, `rb_zero_look_pos`, `rb_guard_of_head` stay in req.c, the walk's
  private data; rev 2.1's "move to desc.c" is withdrawn).
- The entry-byte accessor: the nine inline `term[0]` reads of an entry's byte and the two inline run-vs-member layout
  tests.
- Kit RM-1: the 192 rule (`bestcnt = 191`) leaves pcrec for the kit's row; the three bare 4 literals become one named
  constant. NOT deleted: `pick_skip_states` (D211 DIS-3 keeps eligibility, order and cap). flipcand_arch's "What is
  deleted" first bullet still says it leaves: reported for the arch note's owner, aligned by the manager at the landing of rev 2.1.
- Prevented: a second left-context producer (LC reads the lookbehind bodies' descriptions from ONE stated fact built
  by ONE rule, the rule desc.c's, the fact unit 4's owner file's; H1 "WHY THIS IS NOT A SECOND PRODUCER" and "WHAT LC
  IS"; r248 F23); a second spelling of the description's per-kind rule (2d lifts it into desc.c one unit before its
  second walker, the fact's walk at unit 4, exists; R-b; LC's consumed-position walk, the third, reads it too: r248
  F19); a second per-offset path (LC is R-53's FACT shape,
  per-offset byte sets at a candidate, placed at negative offsets: KR-1 (1) asks whether it is R-53's statement read
  as a check, so the kit has one statement path).
- Withdrawn before building: rev 1's R-b0 constructor; rev 1's MFWSTMT append; rev 1's separate SEED fact; rev 2.1's
  item move and its five re-anchors (D168 add. 5).

## Answer-risk tests

- T-WIN (the soundness window). Answer identity against libpcre2 on: the K > 0 handoffs at T (`(?<=ab)c?d`,
  `b?(?<=ab)c`, `(?<=qz)x?a:`, `(?<=ab)\d{4,8}c`, `[a-z]?[a-z]a(?=bc)`, `[0-9]?xyz(?=abc)`); the SEVERAL-POSITION
  entries (`(?<=ab)d|xd`, `(?<=ab)d|(?<=cd)d`, `(?:(?<=ab)|x)d`, `(?<=foo)bar|baz`, `(?<=ab)dyd|(?<=yz)xd`,
  `(?<=ab)dyd|xd`); the RIGHT and BOTH-SIDE gaps (`dx?(?<=ad|zdx)`, `(?<=a)[bc]?dx?(?<=bd|cdx|ad)`, beside the held
  `d(?<=ad)` and `cd(?<=bcd)`); unequal lookbehind alternatives and mixed-width UTF-8 (`(?<=ab|xyz)c?d`,
  `(?<=[éa])c?d` under `-e utf8`); a non-contiguous width set (`(?<=ab)(?:xy){0,4}c`); a generated family
  `(?<=L)G P` with L a 1-4 byte literal or class, G in {`x?`, `x{0,2}`, `(?:x|yz)?`, `[a-c]{1,3}`}, P a literal, and its
  mirror `P G (?<=L')` with the cursor right of P; subjects over the patterns' letters plus space, every start offset.
  Subject edges: the entry at index < w (`z`, `bcz` for `(?<=abc)z`); a start offset inside the context (`abcz` from
  1, 2, 3); a context read below `lo` but at or above 0. Expectations are libpcre2's via tests/lib/p2gen.py, landed as
  .rxt rows (one per distinct shape) with the pin regeneration and the `AXES="--engine=dfa"` refusal check. The D27
  spec-first author writes T-WIN at the (b) build (manager's ruling, r242); its brief adds the two shape classes r244
  found outside T-WIN's alphabet (r244 recommendation): an UNBOUNDED piece or a WALL between the landmark and its
  context (`(?<=ab)x*dq`, `(?<=ab)x+dqq`, `(ab)(?i:\1)dq`, `(a|bc)\1yd`, `(?<=ab)(x?)(?1)dq`, `dx*(?<=ad|zdx)`), and a
  MIXED positive/negative lookbehind entry (`(?<=ab)d|(?<!x)d`, `(?<=ab)d|(?<!x)yd`); and one row per piece kind of H1
  "WHERE A MAP ENDS" (the rev 2.1 witness table's B rows). Rev 2.2 adds the shapes LC now places ITSELF where the walk's
  item did (S3372, S3378's): a lookbehind NESTED in a lookahead body or in another lookbehind body (`(?=(?<=ab)c)cd`,
  `(?<=(?<=a)b)cd`, `x(?=(?<=ax)y)yd`), and a RUN entry whose position-0 set the walk narrowed below its consumed
  position's set (`(?=b)[ab]cd`, `[ab]cd(?<=bcd)`), the case H1's "meets, never contained in" rule exists for.
- T-LC23 (rev 2.3, r248 F1-F4, F12, F17; land at unit 4 as .rxt rows via tests/lib/p2gen.py, one per shape, with the
  pin regeneration and the `AXES="--engine=dfa"` refusal check; each spliced in the REV 2.3 table, 0 diffs under rev
  2.3's text, every rev 2.2 reading red): the EMPTY consumed extent `z[ac]?(?=cde)` on "zacde" (0 2); THE PLACEMENT
  RULE's eight, `(?:(?<=ab))?cd`, `(?:(?<=ab)){0}cd`, `(?:(?<=ab)|)cd` on "cd" (0 2), `(?:(?<=b)|(?<=x))cd` on "bcd"
  (1 3), `(?:x(?<=ax)|y)cd` on "ycd" (0 3), `(?!(?<=ab))cd`, `(?!(?<=ab)c)cd`, `(?<!b(?<=ab))cd` on "cd" (0 2); the
  offset INTERVAL behind an unbounded piece `(?<=ab)dq|x*dq` on "dq" (0 2); the BYTE grain `(?<=q)[aé]bc` under `-e
  utf8` on "qébc" (1 5); the `A_CTX` PREV row exactly `(?m)^cd` on "cd\ncd" (0 2, 3 5); the per-group count
  `b(?<=ab|cd)z` (held, HULL). The D27 author's brief for T-WIN gains these shape classes (a lookbehind a match may
  skip; a positive lookbehind under a negation; an AHEAD run with an empty consumed tail).
- T-LC24 (rev 2.4, r249 F1, F2; land at unit 4 as T-LC23 does; each spliced in the REV 2.4 table, 0 diffs under rev
  2.4's text, every rev 2.3 reading red): the branch choice PER COPY `(?:(?<=xa)b|(?<=b)[bc]){2}d` on "xabbd" (2 5),
  and its capture-group form `((?<=xa)b|(?<=b)[bc]){2}d` (2 5); the one-copy alignment held `(?:(?<=xa)b|(?<=b)[bc]){1,2}d`
  on "xabd" (2 4); the per-MERGED-BRANCH position `(?:(?<=xw)a|(?<=yw)b)cd` on "ywbcd" (2 5) and "xwacd" (2 5). The
  width group PER COPY `(?:(?<=ab)a?b){2}d` on "ababbd" (2 6) is a GAP entry: it lands at (b)2 with T-WIN. The D27
  author's brief gains the shape class "a node standing for several instances": an alternation or a variable-width
  piece under an exact repeat, and a same-width alternation whose branches carry different lookbehinds.
- T-RESTART (the restart rule). The restart theory's bounded check (checkers_model/restart: `rscheck.py` against
  `rsoracle.c`), extended with LC as a filter on the NEXT row's hits. It asserts, at every rejected hit, that no true
  and no empty-past match has an occurrence of any position of the entry there (H2's two bullets), and that the answer
  is unchanged. Pool: T-WIN's family plus the must-stay-green witnesses (`(?<=ab)c?d`, `(?<=foobar)\d*x`, K182's
  `(?<!b)XYZ(?:bXYZ)*c`, D148 add. 3's `(?<=\w) *a` / "x a"), and consecutive hits closer than K + w (`(?<=ab)c?d` on
  `abdabcd`).
- T-POP. The 555-pattern population: answer identity on all five regimes (match count and span checksum). The .rxt
  corpus via make test. `AXES="--engine=dfa"` over the touched files, no UNDOCUMENTED refusal.
- E's tests are R-54's (the kit's) plus pcrec's: answer identity on the population and the corpus after kit RM-1 and
  after the wiring. A stay skip the table does not license is a wrong answer the differential sees.

## Sabotage rows (by name; ids at the go)

Each names its witness, its SUBJECT and its detector; each witness must reach its site ([MECH-REACH]; `REACH_ONLY=1
bash tests/mech/run_sabotage_matrix.sh`), anchors re-checked by `scripts/m6read_check_sab_anchors.py`. Answer-red rows
land their subject as a .rxt row if the corpus lacks one. EACH IS TAGGED WITH THE UNIT THAT LANDS IT (r244 F6): a
row lands with the first unit that states its witness's LC.
- [(b)1] `lc-one-branch` (r242 F1): LC from one position of the entry. `(?<=ab)d|xd` on "xd" (libpcre2 0 2).
- [(b)1] `lc-unbounded-min-width` (r244 F1): an unbounded piece read at its minimum width instead of ending the map.
  `(?<=ab)x*dq` on "abxdq" (2 5); red 705 in the rev 2.1 drill (A1-sab, both engines).
- [(b)1] `lc-wall-read-through` (r244 F1): a backreference read as its group's bytes instead of a wall.
  `(ab)(?i:\1)dq` on "abaBdq" (0 6); red 39 (A6-sab).
- [(b)1] `lc-negative-skipped` (r244 F2): the negative-lookbehind alternative skipped as if absent.
  `(?<=ab)d|(?<!x)yd` on "yd" (0 2); red 79,788 (C2-sab).
- [(b)1] `lc-offset-shift`: a lookbehind's stated description placed one offset left. `(?<=abc)z` on "abcz" (3 4) and "xabcz" (4 5).
- [(b)1] `lc-hull-marked-exact`: a union position crosses marked exact. REACH-only for answers (a filter cannot red);
  its detector is check 7's GAP-FREE hull fixture `(?<=ab)d|xd` (`ctx_exact` 0); at (b)2 the `(?<=ab)c?d` fixture
  joins it.
- [(b)1] `lc-cut-silent`: positions past 8 dropped with `ctx_cut` 0. Detector: check 7's `(?<=abcdefghij)z` fixture
  (cut 2).
- [(b)1] `lc-trace-insert`: an MFPRES field inserted, not appended. Detector: run_deleg_sites.sh CHECK 7 (rev 1 said
  check 5).
- [(b)2] `lc-right-gap-wmin` (r242 F2): a right-side gap taken at its minimum width. `dx?(?<=ad|zdx)` on "zdx" (1 3).
- [(b)2] `lc-relative-to-restart`: LC computed relative to the restart (entry - K). `(?<=ab)c?d` on "abd" (2 3).
- [(b)2] `lc-gap-wmax-only`: the gap union takes only the widest group. `(?<=ab)c?d` on "abd" (2 3).
- [(b)2] `lc-gap-wmin-only`: only the narrowest group. `(?<=ab)c?d` on "abcd" (2 4).
- [(b)2] `lc-keep-free-position`: a position some alignment leaves free is kept. `(?<=ab)c?d` on "abd" (2 3), "xabd"
  (3 4).
- [(b)1] `lc-core-off`: pcrec states the context outside the CORE (a read outside the subject passes). A weaker filter cannot
  red an answer: REACH-only with a counting witness (`(?<=abc)z` on "bcz", the entry at index < w), planted on pcrec's
  STATEMENT. [r258 F8] UNPLANTED at unit 4: the statement site (the OPTIONAL need and the subject floor of the context
  terms) has no row; its over-check direction is bound by landctx_answers.rxt's EDGES block (`(?<=abc)z` on "z",
  "bcz", `ms 1..3 "abcz"`: a floor at the start offset would reject `ms 3`). The delivered S4710 plants a different
  defect, the whole statement dropped (seen by run_deleg_sites check 7), renamed `lc-statement-dropped`. The kit's render of the bounds test is the kit's own row; a render with none reads s[-1], which `make
  asan` detects (KR-1 asks the kit to name its row).
- Rev 1's `lc-union-into-set` is WITHDRAWN: LC's union lives in its own derivation, never in the walk's shared run
  state (`RbRuns`), so no union position can meet the run's sets and the row has no site.
- [2a] `stay-primitive-neighbour` (RM-5): the pure-stay primitive answers for the wrong state. Two directions, two
  detectors (SAB_SUITES both): (i) the real state is no longer chosen, so no table: test-codegen's `.*=.*` presence
  fixture (tests/codegen/run_codegen_tests.sh, `-fno-scan-edge`); (ii) a table for the wrong state, wrong skips: a NEW
  .rxt row `.*=.*` on "x\na=b" (r242's splice: control and libpcre2 `2 5`, the spliced reverse stay table no match).
- [6] `seed-kind-all` (E): every state stated `forward-seed`. Any eligible state's skip is sound (D11), so this row can
  never red an answer: its detector is a test-codegen STRUCTURAL fixture (a non-seed self-loop state on 32-191 bytes
  emits NO `_stay` table; the concrete pattern is fixed with R-54's seed threshold).
- [2c] Arch RM-1's three: `seedit-unanch-rows` (DETECTED by its byte witness, r247 CHECKS-1+3; r244 F7 had it
  REACH-ONLY), `seedit-reseed-live`, `seedit-pre8-s1g` (DETECTED by `core` through `pcrec_dfa_seed_iter_g`, r247
  CHECKS-4) ("Small refactors").
- [(b)1] (rev 2.3, r248 F1-F4, F12; witnesses and counts from the REV 2.3 table, each red there):
  - `lc-cons-empty-at-0` (F1): the EMPTY clause tests `cons_lo > 0` only. `z[ac]?(?=cde)` on "zacde" (0 2); red 797.
  - `lc-optional-lookbehind-placed` (F2): a lookbehind under a zero-admitting repeat placed. `(?:(?<=ab))?cd` on "cd"
    (0 2); red 93,951. [r258 F4] STRUCTURAL at unit 4: LC reads a lookbehind only through the fact's placement and
    description (an unplaced item carries none), so no plant on LC's derivation reaches this class; its binding is
    the answer witness above (landctx_answers.rxt's T-LC23 placement blocks). The delivered S4701 is the FACT's row,
    renamed `lbdesc-optional-placed` (the optional half of `lbdesc-placement-dropped`).
  - `lc-alt-lookbehind-intersected` (F2): the branches of a lookbehind-bearing alternation placed together, not as a
    choice. `(?:(?<=b)|(?<=x))cd` on "bcd" (1 3); red 40,137 (every match lost).
  - `lc-branch-path-ignored` (F2): a lookbehind placed in another branch's alignment. `(?:x(?<=ax)|y)cd` on "ycd"
    (0 3); red 13,490. [r258 F4] STRUCTURAL at unit 4: LC finds a lookbehind's branch on its own line and never reads
    the listed path; the line's branch choice is planted by S4699 (`lc-one-branch`), and the answer witness binds it.
    The delivered S4707 (`lbdesc-branch-path-ignored`) is a fact-listing row.
  - `lc-pos-in-negative` (F2): a positive lookbehind under a negative lookaround placed. `(?!(?<=ab))cd` on "cd" (0
    2), red 93,951; `(?<!b(?<=ab))cd` the lookbehind-side witness, red 93,951. [r258 F4] STRUCTURAL at unit 4: LC
    never walks a lookaround body; the answer witnesses bind it. The delivered S4700 (`lbdesc-negative-skipped`) is the
    negative half of `lbdesc-placement-dropped`, a fact-listing row; it gains an LC reader only when [LC-PLACE-STAGED]
    places nested lookbehinds.
  - `lc-unbounded-interval-dropped` (F3): a position behind an unbounded piece left out of P(e). `(?<=ab)dq|x*dq` on
    "dq" (0 2); red 93,724.
  - `lc-char-grain` (F4): P(e) at character grain. `(?<=q)[aé]bc` `-e utf8` on "qébc" (1 5); red 1,084.
- [(b)1] (rev 2.4, r249 F1, F2; witnesses and counts from the REV 2.4 table, each red there):
  - `lc-branch-per-copy` (F1): one branch choice per alternation NODE, shared by every copy of an exact repeat.
    `(?:(?<=xa)b|(?<=b)[bc]){2}d` on "xabbd" (2 5); red 1,157.
  - `lc-merged-one-path` (F2): a merged description position given one branch's path. `(?:(?<=xw)a|(?<=yw)b)cd` on
    "ywbcd" (2 5); red 130 (both paths at once: red 221, every match lost).
  Each is planted on LC's derivation (4.2); neither has a fact-side plant (the fact's columns did not change).
- [(b)2] `lc-width-per-node` (rev 2.4, r249 F1, the second dimension): one width group per variable-width NODE,
  shared by the copies. `(?:(?<=ab)a?b){2}d` on "ababbd" (2 6); red 406.
  Each is planted on LC's derivation (4.2); the placement rows' planted reading is the one rev 2.2's text gave. Where
  the plant sits in the FACT (an `unplaced` item listed as placed, a branch path dropped), the `lbdesc-*` rows below
  carry it.
- [4.1] the lookbehind-descriptions fact (rev 2.2 tagged these [2d]; R-b moves them to unit 4, r248 F6). Each
  detector is unit 4's fixture check (expected values from the design text, "Units" item 4.1); each row also reaches
  LC in 4.2, where the answer witness named beside it reds.
  - `lbdesc-first-group-only`: the fact keeps only a lookbehind body's narrowest width group. Fixture `(?<=ab|xyz)c`
    (two groups); answer witness, gap-free (r248 F11): `(?<=ab|xyz)c` on "xyzc" (3 4), red 1,475. (Rev 2.2's
    `(?<=ab|xyz)c?d` is a GAP entry, never stated at (b)1: it is this row's (b)2 witness.)
  - `lbdesc-negative-listed`: a NEGATIVE lookbehind listed as an item. Fixtures `(?<!ab)c` (no item) and
    `(?<!x)(?<=ab)d` (one item); answer witness C2's `(?<=ab)d|(?<!x)yd` on "yd" (0 2).
  - `lbdesc-ctx-next-as-prev`: a one-character lookahead (`A_CTX` NEXT) listed as a lookbehind (the fact's mirror of
    S3376). Fixture `(?=[ab])c` (no item); answer witness (r248 F11: rev 2.2's `(?=[ab])bd` has no PRE site)
    `(?=[ab])bd|q(?=[ab])bd` on "bd" (0 2), red 31,525.
  - `lbdesc-mline-as-prev` (r248 F12): `(?m)^`'s MLINE_BOL (or `\b`) listed as a PREV lookbehind. Fixtures `(?m)^c`,
    `\bc` (no item); answer witness `(?m)^cd` on "cd\ncd" (0 2), red 4,035.
  - `lbdesc-nested-skipped`: the fact's walk does not descend into a lookaround body, so a nested lookbehind is not
    listed (the shape of S3372 and S3378 in the walk). Fixtures `(?=(?<=ab)c)c` (one item) and `(?<=(?<=a)b)c` (two).
    A missing item constrains nothing, so in 4.2 this row is REACH-only for answers; its detector is the fixture.
  - `lbdesc-placement-dropped` (r248 F2): the fact lists every positive lookbehind as PLACED (no `unplaced:` reason,
    no branch path). Fixtures `(?:(?<=ab))?cd`, `(?!(?<=ab))cd` (unplaced) and `(?:(?<=b)|(?<=x))cd` (two paths);
    answer witnesses the `lc-optional-lookbehind-placed` and `lc-pos-in-negative` subjects.
- [2d] `pdrule-split-as-copies`: desc.c's rule describes `X{m,n}` as its `m` copies instead of none. ONE plant, TWO
  readers (r246 lesson 2), arriving in two units under R-b (r248 F9): at 2d the WALK's, `x(?:ab){1,2}(?:y|zz)` with
  `req_pieces` `none` (`decline:not-fixed-width`; under the plant the VALUE moves to the `4:`/`5:` pieces; the
  one-group `x(?:ab){1,2}y` would move only the `why` column and is not the witness); under F7 (B) the walk's split
  row asks the rule's decision, so the planted line is executed at 2d. At unit 4 the FACT's, `(?<=ab{1,2})c` (fixture
  `L1@=none:not-fixed-width`, under the plant `2:[97][98]!`; answer witness on "abbc" (3 4), the planted LC
  (-1 {b}, -2 {a}) red 4,980).

## Kit requests drafted (the manager files them; this lane writes none into memfn/docs/)

KR-1 (new request, or an amendment to R-53 if the kit reads it as R-53's statement read as a check):

> **R-n (main, DATE): a LANDMARK CONTEXT on every PRE presence entry (a filter; design first).**
> **Customer:** [FLIP-LOSSES] (b), owner "flip-verify-home: agree with lean" (2026-12-15, D212): build the candidate
> pre-check NOW as a FILTER (reject only: no proof, no search-is-over, no verify request). The spike measured it
> recovering 48-57% of the K3 dense cycle loss on 5 of 6 representatives (docs/dev/lanes/flipspike_report.md (b)).
> **Semantic operation (facts, D157):** on EVERY presence entry of the PRE site (the RUN entry and each member entry),
> pcrec widens the entry's span to the left, ONE span (the owner's `context-producer-home`: "foobar" with starting
> index -3): start -w (1 <= w <= MF_MAX_BACK), the w context positions, then the entry's own positions as today. Each
> context position carries one byte set and a mark, EXACT or HULL (a union: usable by a search filter, never by a
> proof; D168, D198 (a), D212); every context position is in the CORE (c+d outside [0, n) fails the candidate) and
> VERIFY NO (every match satisfies it; check it or skip it). Reads at or above 0 but below the attempt's `lo` are
> legal; the RUN's `omin` floor applies to offsets >= 0 only. The context is relative to ITS OWN entry, so whichever
> entry your reply makes the landmark carries a sound context. The ASSIGNed hit becomes the least hit at or after `lo`
> whose context holds, when you check it. A miss is NOMATCH, as today. Nothing new comes up.
> **Today:** compose.c refuses it (a member span's `omin` below 0, one term only, term offset 0, no window).
> presence.c's floor reads the RUN span only. `MF_SPAN_CONTEXT` exists as a renderer-interface class (MLINE's `{\n}`
> stop) and is refused from a host.
> **Asked:** (1) the vocabulary: is this R-53's per-position byte-set statement read as a CHECK (goal: one per-offset
> statement path)? A SEAM event with its MF_SITE_ABI step, or a ROW event if the vocabulary already carries it? The
> per-position EXACT/HULL mark is part of the fact. (2) A CHOICE row (D186): check a stated context at each hit,
> condition on stated facts (e.g. the context's information bits), with per-regime evidence (rare, dense, lit,
> random-like, 512-byte chunks; scalar the bar, D210). `flip-recovery-bar` binds (D212): a losing regime goes to the
> owner before the condition narrows. (3) Can your run recognizer (`req_pres_run`'s layout) and `kit_pres_picks` take a
> widened entry, the context positions before position 0? (4) Your render's bounds test for the CORE: which row, and
> does your trace name whether it checked? pcrec appends `ctx_w`/`ctx_cut`/`ctx_exact`/`omin` to MFPRES. (5) Is this
> MF_SITE_ABI step the same event as kit RM-1's walker-kind field, and where does it sit against [FLAG-DEMOTE] (next
> session; register row 47)?
> **Trigger (D77):** met (fliploss1's K3 class, 37 cells; flipspike's population, 20 of 23 dense losses recover at
> least 50% of instructions).
> **Priority:** after R-54's M2.1 delegation if the kit must order them; the two are independent.

KR-2 (amendment to R-54, pcrec's statement for its first consumer; the manager files it):

> **R-54 amendment (main, DATE): what pcrec states on the STAY seam for (E), and what it reads back (D211).** Per DFA
> form, for every state passing pcrec's soundness exclusions (accept varies with the next byte; carries a scan edge;
> prefilter-owned `s0`; applied BEFORE stating, so the offered set is ELIGIBLE-ONLY) with a non-empty stay set, pcrec
> states: (1) the STAY SET ONCE (DIS-1, reading B; pending the owner's confirm `exit-set-form`): EXIT, its count and any
> short list are YOUR derivations, so R-54's and R-53's "table AND/OR short list" wording is amended by main; (2) the
> WALKER KIND, one fact: its SCOPING values (STAY vs EDGE vs VMSPAN/VMSTRIDE) at your RM-1 (DIS-5 (i)), on its OWN
> field of the ADVANCE site stated by every ADVANCE builder (DIS-5 (ii); a SEAM event, `MF_SITE_ABI`; not an
> `MF_SK_*` value), and its `forward-seed` value (membership in the seed column: q CAN be a re-entry state; it does NOT
> mean "reached only by a seed": 1,403 of 1,424 such states are also NEXT targets) at E's wiring, its first reader.
> Confirm the event class of adding that value. (3) The bound IS the `more` hook per direction (forward: a ceiling with
> the view's n-1 rule folded in; reverse/landmark: a floor, a RESOLVE machine's moving, with the view rule on pcrec's
> entry guard): a form must stop by `more`, never by a bound it derives. No order key goes down. Declined states are not
> offered; pcrec's trace names each with its exclusion. pcrec READS BACK a PER-STATE skip-or-step verdict through the
> existing PURE `mf_ask` (DIS-2, reading C; no new call). The per-state method choice is YOURS: the 192-of-256 rule
> leaves pcrec and lands kit-side measured, derived or labelled (D149). R-54 (3) is AMENDED BY NAME: "`pick_skip_states`
> and its 192 rule retire into the row" becomes "the 192 rule retires into the row; `pick_skip_states` keeps
> eligibility, order (greedy by stay count, lowest index on a tie) and the cap, over the states you answered skip"
> (DIS-3: each chosen state is a compare arm in pcrec's loop), the 4 one named constant labelled UNMEASURED with a cited
> allowlist entry. Your RM-1 is BYTE-IDENTICAL; a mover is a STOP (not a declared mover list). Its gate includes a
> cap/tie witness (`a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f`) and, if your row conditions on the layer or opts, those
> arms: does it? Trigger to revisit the cap: a machine in the flip population or the bench's pinned set with more than 4
> kit-accepted states. No `reads_table` reply until a form that does not read `stay<K>` exists (DIS-6, reading A). The
> frame change waits on A-PLAN's own step (DIS-4, reading c). RM-5 (main's one pure-stay primitive, register row 52)
> lands BEFORE your RM-1. Census C-E1 (run-length histograms per entry kind at seed and other self-loop states, five
> regimes plus the O-128 bench subjects, and the DIS-3 proxy) is delivered to you, or run as [CLASS-RUN-SKIP]'s own
> census, whichever comes first (one home). Today's numbers: of 263 primed forward machines in the flip population, 18
> have a non-`s0` seed state staying on 32-191 bytes; all four C28 cells (127, 127, 52, 128 stay bytes) are declined
> by today's 192 rule.

## Register and roadmap rows (r242 RULING-9)

| row | disposition here |
|---|---|
| 10 ([MEMFN-UNBOUNDED-SPANS]) | NOT fired: 8 context positions cross; fires only if C-b1 counts a mover needing more |
| 21, 30, 24 | NOT fired: branch B moves no K site (RM-4 off) |
| 40 (`kit_pres_picks`) | NOT CARRIED here (the arch note's label: a kit row): it is CARRIED TO the kit as KR-1 (3); pcrec's side needs nothing, since every entry carries its own context and a pick moves no context (r244 F12) |
| 47 (one deny mechanism at the seam) | FIRES on branch B (the arch note's label, conditional on branch B, which this design takes): the layout events are KR-1's seam step and kit RM-1's walker-kind field, serialised against [FLAG-DEMOTE] (next session). THE DEFAULT this design builds to: TWO separate `MF_SITE_ABI` events (KR-1's at unit 3 with the kit's (b) seam, kit RM-1's with the M2.1 delegation); one event only if the kit answers KR-1 (5) so (r244 F12) |
| 52 (pure stay) | FIRED: RM-5 lands before kit RM-1 (D211); LANDED d8f9ea6b9 (`dfa_edge_stays`). Rev 2.2 (F4, r246 GENFORM-1): a PLAN ride-along on this row routes scanedge.c's three local spellings (:586, :459, :505) at the next unit touching scanedge's self-loop test or kit RM-1 |
| H-SITES | FIRES at KR-1 (branch B adds a site term, a cross-part event with the kit); rides with it |
| A-KIND | NOT carried: the walker kind is its own field, not an `MF_SK_*` value (D211 DIS-5 (ii)) |
| A-PLAN | NOT carried: the frame waits on A-PLAN's own step (DIS-4) |
| H-ABI, H-COUNTS | no pcrec abi event planned (H10); counts through MFPRES check 7 |
| PROPOSED (r248 F19), PLAN: a PER-NODE DESCRIPTION fact | the description layer stated once per node (desc.c's rule applied once, stored), LC reading both its slices (the lookbehind bodies and the consumed pieces around p), so the three walkers of H1 "THE WALKERS, COUNTED" become two and LC a pure reader. TRIGGER: unit 4's design of LC's consumed-position walk showing it re-walks more than the pieces between an entry and its context, or [CTX-SIDES-PRODUCER]'s start. Not built now (D77). The manager files the row |
| PROPOSED (r248 F20), PLAN unlock: the lookbehind-descriptions fact per positive LOOKAROUND, both sides | a lookahead body's width groups LEFT-aligned at its cursor, the mirror of the lookbehind's; LC reads the lookbehind half. TRIGGER: [CTX-SIDES-PRODUCER]'s start (its `ctx_after`) or D172's builder restatement (post-span lookaheads). Until then the lookahead side is a named gap (H1). Not built now (D77). The manager files the row |

## Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: RELEVANT. Five regimes, both layers with scalar the bar, one judging metric per cell kind
   (instructions:u for the population, cycles:u for representatives), the 7700X dev box (Zen 4), gcc 15.2, glibc
   memchr counted as the scalar layer (R-54 (1)). A different regime CAN flip a decision: that is the
   `flip-recovery-bar` case, and it goes to the owner. This note measured compile-time facts (C-T1..C-T6) and ran
   answer drills ("Answer witnesses"); no timing.
2. Independent control: RELEVANT. LC is checked against the MACHINE reading for DFA entries and a libpcre2 differential
   for VM and hybrid entries (H1). Answers are checked against libpcre2, never pcrec. T-RESTART's verdict comes from
   rsoracle (libpcre2). E's stay sets are checked by the answer differential. Populations are counted by script (C-b1
   per entry, C-E1, C-T4, C-T5), never by name. Each sabotage witness's reach is checked ([MECH-REACH]), each with a
   named subject and detector.
3. What moves when the data is regenerated: the census moves with the corpus. Program bytes move where the kit renders
   LC and where R-54's row admits seed states: D207 (B) re-pin, no abi step planned (H10). Unit 4 ((b)1, with the
   lookbehind-descriptions fact, R-b) moves the `--emit-facts` listing by two rows (spec hunks, D80) and the
   `--list-limits` text of `PCREC_MAX_REQ_PIECES` and `PCREC_MAX_REQ_RUN_SCAN` (their reader lists, r248 F16); 2d
   moves neither; check 7's fixtures move with MFPRES. If `lkb-pos` moves, tuning.md §2.57's
   loss table moves. R-54's row constants are the kit's.

## Arch H-items: disposition

H1, H2, H6, H7, H8 (as census C-b1, C-E1, C-E2), H9 (no public bit; `--harness=` lever for (b); E's lever is the kit's)
and H10 (no stamp): decided above. H12 (pcrec's consumer of the reply): decided by D211; the per-state `mf_ask` verdict
read by `pick_skip_states` (eligibility + order + cap). H3, H4, H5, H11: MOOT (image form not designed; trigger C-E2
plus the owner's lean first).

## Answer witnesses (the rule on the real emitted rx.c)

Method: r242's soundness drill. Each pattern compiled by the built compiler at T (`build/pcrec -p rx --features all`),
its PRE site's hit (the memchr statement expression or `rx_reqrun`) wrapped in an LC loop by `splice.py` (a failing
hit is skipped, the next tried; a read below 0 fails; entry and re-entry both go through it: "spliced sites: 2" on
every artifact), then find-all compared with libpcre2 10.46 (`cmpdrv`) at EVERY start offset of every subject.
Subjects: exhaustive to length 7 over the pattern's 5-letter alphabet (6 for 6 letters) plus 3,000 random to length
40 plus edge subjects. Every pattern has an unspliced control beside it. Command: `. scripts/tmpdir.sh; python3 -I
$PCREC_TMPDIR/scratch/flipdes2/drill.py` (tools copied from the r242 critic's dir, repointed at the main tree's
build/pcrec; log drill.log there).

| arm | pattern | LC spliced | control diffs | spliced diffs | expected |
|---|---|---|---|---|---|
| F1 union | `(?<=ab)d\|xd` | -1 {b,x} | 0 | 0 | 0 |
| F1 rev 1 reading | `(?<=ab)d\|xd` | -1 {b}, -2 {a} | 0 | 96,777 ("xd") | red |
| F1 union | `(?<=ab)d\|(?<=cd)d` | -1 {b,d}, -2 {a,c} | 0 | 0 | 0 |
| F1 rev 1 reading | `(?<=ab)d\|(?<=cd)d` | -1 {b}, -2 {a} | 0 | 24,999 ("cdd") | red |
| F1 union | `(?:(?<=ab)\|x)d` | -1 {b,x} | 0 | 0 | 0 |
| F1 union (population) | `(?<=foo)bar\|baz` | empty | 0 | 0 | 0 |
| F1 rev 1 reading | `(?<=foo)bar\|baz` | -1 {o}, -2 {o}, -3 {f} | 0 | 5,773 ("baz") | red |
| two positions + alternation | `(?<=ab)dyd\|(?<=yz)xd` | -1 {b,x,y}, -2 {a,d,z} | 0 | 0 | 0 |
| K's position alone | `(?<=ab)dyd\|(?<=yz)xd` | -1 {y}, -2 {d}, -3 {b}, -4 {a} | 0 | 1,156 ("yzxd") | red |
| two positions | `(?<=ab)dyd\|xd` | -1 {b,x,y} | 0 | 0 | 0 |
| run over a repeat | `(?<=ab)(?:dc)+` | -1 {b}, -2 {a} | 0 | 0 | 0 |
| F2 union (right gap) | `dx?(?<=ad\|zdx)` | -1 {a,z} | 0 | 0 | 0 |
| F2 min width | `dx?(?<=ad\|zdx)` | -1 {a} | 0 | 20,249 ("zdx") | red |
| both sides, union | `(?<=a)[bc]?dx?(?<=bd\|cdx\|ad)` | -1 {a,b,c} | 0 | 0 | 0 |
| right gap at min | same | -1 {a,b} | 0 | 3,045 ("acdx") | red |
| left gap at min | same | -1 {a} | 0 | 23,284 ("abd") | red |
| left gap at max | same | -1 {b,c}, -2 {a} | 0 | 118,645 ("ad") | red |

17 of 17 as expected, 68 compiles (drill.log: "cases 17 bad 0"). Second run (`drill2.py`, drill2.log): the per-branch
MANDATORY-position LCs of `(?<=ab)dyd|xd`, (-1 {b,x}) and (-1 {x,y}), both 0 diffs (H2's observation); the VM
(`--engine=vm`) BYTE artifacts have no landing site to splice (presence pre-check only; H2's VM paragraph). The T-WIN
claim family (`tools/twin.py`: 84 patterns `(?<=L)G(P)`, libpcre2 anchored at every start, the rule coded per width):
84 claims, 0 violations (twin.log). r242's held splices (K 0/1/2/4, RUN, VM RUN re-entry, unequal lookbehind
alternatives, UTF-8) are unchanged by rev 2: on those single-position entries the rule reduces to rev 1's.

REV 2.1 (lane flipdes21, r244 F1/F2 and lesson 1: one witness per piece kind the rule's text did not name). Same
method and the same splice tool (r244's soundness critic's `splice.py`, `lc.py`, `cmpdrv.c`, copied and repointed at
this lane's build of its worktree, src identical to 8d086dcd2; `cmpdrv.c` and the driver gained a passing callout stub,
and `~` in a subject line stands for a newline). Each LC hand-derived from H1's rev 2.1 text, relative to the landing
entry the artifact's PRE site returns (read from the emitted rx.c: a `rx_reqrun` run's position 0, or the memchr
byte). Pools: exhaustive to length 6-8 over the pattern's 4-6 letters plus 3,000 random subjects to length 40, every
start offset; libpcre2 10.46. Command: `. scripts/tmpdir.sh; python3 -I $PCREC_TMPDIR/scratch/flipdes21/tools/
drill21.py` (log drill21_final.log there): "cases 39 bad 0 compiles 156"; every control 0 diffs.
PREMISE (r244 F1, reproduced before editing): `(?<=ab)x*dq` with LC at x*'s minimum width (-1 {b}, -2 {a}): 561 diffs
on `--engine=dfa` and on `--engine=vm`, minimal "abxdq" (libpcre2 2-5, spliced no match); the critic's own pool
(`run3.py x1-w0 x2-w0`, seed 9). The rev 2.1 pool (seed 21) gives 705 on both.

| row | kind (desc.c) | pattern | engine | LC (rev 2.1 rule) | spliced diffs | sabotage reading | sabotage diffs (minimal subject) |
|---|---|---|---|---|---|---|---|
| A1, A2 | unbounded repeat | `(?<=ab)x*dq` | dfa, vm | empty (ends at -1) | 0, 0 | x* at min width: -1 {b}, -2 {a} | 705, 705 ("abxdq") |
| A3 | unbounded repeat, rmin 1 | `(?<=ab)x+dqq` (run `xdqq`) | vm | empty | 0 | min width | 3 ("abxxdqq") |
| A4 | unbounded class repeat | `(?<=ab)[xy]*zd` | dfa | empty | 0 | min width | 384 ("abxzd") |
| A5 | possessive unbounded | `(?<=ab)x*+yd` | dfa | empty | 0 | min width | 834 ("abxyd") |
| A6 | backreference (wall) | `(ab)(?i:\1)dq` | vm | empty | 0 | the group's bytes | 39 ("abaBdq") |
| A7 | backreference (wall) | `(a\|bc)\1yd` | vm | empty | 0 | the first alternative's bytes | 39 ("bcbcyd") |
| A8 | subroutine call (wall) | `(?<=ab)(x?)(?1)dq` | vm | empty | 0 | the call at width 0 | 79 ("abxxdq") |
| A9 | unbounded, RIGHT of p | `dx*(?<=ad\|zdx)` | dfa | empty (item not placed) | 0 | x* at width 0: -1 {a} | 44,416 ("zdx") |
| B1 | `\b` (zero-width) | `(?<=a )\bxd` (run `xd`) | dfa | -1 { }, -2 {a} | 0 | | |
| B2 | `$` under `(?m)` | `(?m)(?<=ab)$\nd` (run `\nd`) | dfa | -1 {b}, -2 {a} | 0 | | |
| B3 | `\K` | `(?<=ab)x?\Kdq` | vm | -1 {b,x}, -2 {a,b} | 0 | | |
| B4 | positive lookahead | `(?<=ab)(?=d)d` | dfa | -1 {b}, -2 {a} | 0 | | |
| B5 | negative lookahead | `(?<=ab)(?!x)d` | dfa | -1 {b}, -2 {a} | 0 | | |
| B6 | check callout | `(?<=ab)x?(?C1)dq` | vm | -1 {b,x}, -2 {a,b} | 0 | | |
| B7 | capture group | `(?<=ab)(x?)dq` | vm | -1 {b,x}, -2 {a,b} | 0 | | |
| B8 | atomic group | `(?<=ab)(?>x?)d` | dfa | -1 {b,x}, -2 {a,b} | 0 | | |
| B9 | exact repeat (pow) | `(?<=ab)x{2}dq` (run `xxdq`) | dfa | -1 {b}, -2 {a} | 0 | | |
| B10 | empty group | `(?<=ab)(?:)d` | dfa | -1 {b}, -2 {a} | 0 | | |
| B11 | `\G` | `(?<=ab)x?\Gdq` | vm | -1 {b,x}, -2 {a,b} | 0 | | |
| B12 | possessive bounded | `(?<=ab)x?+dq` | dfa | -1 {b,x}, -2 {a,b} | 0 | | |
| B13 | lookahead over a gap | `(?<=ab)(?=x?)x?dq` | dfa | -1 {b,x}, -2 {a,b} | 0 | | |
| B14 | mixed-width UTF-8 class | `(?<=ab)[aé€]d`, `-e utf8` | dfa | -1 {61,A9,AC}, -2 {62,C3,82}, -3 {61,62,E2} | 0 | one-byte width only: -1 {a}, -2 {b}, -3 {a} | 2,531 ("abéd") |
| C1 | negative lookbehind, mixed | `(?<=ab)d\|(?<!x)d` | dfa | empty | 0 | negative branch skipped: -1 {b}, -2 {a} | 382,957 ("d") |
| C2 | negative lookbehind, mixed | `(?<=ab)d\|(?<!x)yd` | dfa | -1 {b,y} | 0 | negative branch skipped | 79,788 ("yd") |
| C3 | negative + positive, one alignment | `(?<!x)(?<=ab)d` | dfa | -1 {b}, -2 {a} | 0 | | |
| C4 | all-256 position | `(?<=a[\s\S]c)d` | dfa | -1 {c}, -2 all, -3 {a} | 0 | | |

NOT DRILLED, with the reason: a pcrec VARIABLE and a CONSUMING callout (desc.c walls) have no libpcre2 counterpart to
oracle against; the rule treats them as the drilled walls (A6-A8). `\G` and `\K` compile on the VM only at T (B3, B11
are VM). The B rows have no sabotage: the wrong reading of a zero-width or transparent kind is "a wall", which is
sound (a weaker filter), so no reading of them can red.

REV 2.3 (lane fliprev2, r248 F1-F4, F11, F12, F17 and READY4-11). Each LC hand-derived from rev 2.3's H1 text
(THE EMPTY CLAUSE, THE PLACEMENT RULE, the offset INTERVAL, the BYTE grain, the PREV row exactly, the per-group count)
relative to the landing entry the artifact's PRE site returns (read off `--emit-facts`: `b(?<=ab|cd)z`'s entry is the
RUN `627a`, position 0 the `b`); the `-sab` row is the reading rev 2.2's text gave (or the planted fact). Method and
tools: r248's sound kit (`splice.py`, `lc.py`, `cmpdrv.c`, `lcclaim.c`), copied unchanged but for the paths and
repointed at the main tree's build/pcrec (built 2026-12-18 14:48; src identical to 2f218a41d: `git diff --stat
2f218a41d HEAD -- src lib cli memfn/src` is empty). Pools: exhaustive to length 7 over the pattern's 4-5 letters (6
over 6 tokens with 2-byte UTF-8 for F4; 6 for `(?<=ab|xyz)c`) plus 3,000 random subjects to length 40 (seed 23),
every start offset, libpcre2 10.46 (`cmpdrv -u` under UTF-8). Every control (unspliced) 0 diffs. Command: `.
scripts/tmpdir.sh; python3 -I $PCREC_TMPDIR/scratch/fliprev2/tools/run11.py` (log `run11.log` there; the F17 rows
re-run as `run11_f17.log` after the first run's F17 LC was taken relative to the wrong entry). 34 artifact pairs, about 140 gcc compiles. MINIMUM
WITNESS LENGTH: every subject of length 6 or less in every pool.

| row | pattern | engine | LC (rev 2.3) | spliced diffs | wrong reading (rev 2.2 or plant) | its diffs (minimal subject) |
|---|---|---|---|---|---|---|
| F1 | `z[ac]?(?=cde)` | default | empty (extent [0, 0)) | 0 | -1 {z} | 797 ("zacde") |
| F2a | `(?:(?<=ab))?cd` | vm | empty (unplaced: under-optional) | 0 | -1 {b}, -2 {a} | 93,951 ("cd") |
| F2b | `(?:(?<=ab)){0}cd` | vm | empty | 0 | -1 {b}, -2 {a} | 93,951 ("cd") |
| F2c | `(?:(?<=ab)\|)cd` | vm | empty (branch 2 places nothing) | 0 | -1 {b}, -2 {a} | 93,951 ("cd") |
| F2d | `(?:(?<=b)\|(?<=x))cd` | dfa | -1 {b,x} (a branch choice) | 0 | both placed: -1 empty meet ("never") | 40,137 ("bcd") |
| F2e | `(?:x(?<=ax)\|y)cd` | dfa | empty (`y`'s alignment places nothing) | 0 | -1 {a} (`y` dropped) | 13,490 ("ycd") |
| F2f | `(?!(?<=ab))cd` | vm | empty (unplaced: under-negative) | 0 | -1 {b}, -2 {a} | 93,951 ("cd"; every match lost) |
| F2g | `(?!(?<=ab)c)cd` | vm | empty | 0 | -1 {b}, -2 {a} | 93,951 ("cd") |
| F2h | `(?<!b(?<=ab))cd` | vm | empty | 0 | -1 {b}, -2 {a} | 93,951 ("cd") |
| F3 | `(?<=ab)dq\|x*dq` | vm | empty (branch 2's `d` in P(e), its map ends at `x*`) | 0 | -1 {b}, -2 {a} | 93,724 ("dq") |
| F4 | `(?<=q)[aé]bc`, `-e utf8` | dfa | -1 {q, C3} (byte grain) | 0 | -1 {q} (character grain) | 1,084 ("qébc") |
| F12 | `(?m)^cd` | default | empty (MLINE_BOL is not PREV) | 0 | -1 {\n} | 4,035 ("cd") |
| F17 | `b(?<=ab\|cd)z` | dfa | -1 {a,c} HULL (per group) | 0 | (per alternative, -1 {a} EXACT: also 0, a strength reading) | 0 |
| F11a | `(?<=ab\|xyz)c` | dfa | -1 {b,z}, -2 {a,y} HULL | 0 | first group only: -1 {b}, -2 {a} | 1,475 ("xyzc") |
| F11b | `(?=[ab])bd\|q(?=[ab])bd` | dfa | empty | 0 | NEXT read as PREV: -1 {a,b} | 31,525 ("bd") |
| R4-11 | `(?<=ab{1,2})c` | dfa | empty (description `none`) | 0 | split as copies: -1 {b}, -2 {a} | 4,980 ("abbc") |

17 rule rows (F17 twice), 0 diffs each; 15 wrong readings, each red. STOP RULE: no review witness is wrong under rev
2.3's text, so no finding stopped. The F17 row records the review's own example relative to the real entry: r248's
"(-1 b, -2 {a,c})" was taken relative to `z`, which is not the landing entry; relative to the RUN's `b` the same two
readings are (-1 {a}) EXACT per alternative and (-1 {a,c}) HULL per group, both sound, as the review said.

REV 2.4 (lane fliprev3, r249 F1, F2; and every REV 2.3 row re-run under rev 2.4's text). Each LC hand-derived from
rev 2.4's H1 text (per-instance choices and width groups, per-merged-branch positions) relative to the landing entry
the artifact's PRE site returns (`--emit-facts`: CP1 the RUN `626264` K 0, position 0 copy 1's merged position; CP2
the RUN `6264` K 3; MP1 the RUN `[6162]6364` K 0; CP3 the member `d`, `req_set_maxoff` 2); the `rev 2.3` column is
the reading rev 2.3's text gave (one choice or width per node; one branch's path at a merged position, or both). Method
and tools: r249's kit (`splice.py`, `lc.py`, `dr.py`, `cmpdrv.c`), copied unchanged but for the paths and repointed at
the main tree's build/pcrec (built 2026-12-18 14:48; src identical to r249's tree 60558887e and to this branch's base:
`git diff --stat 7f8cad18c 60558887e -- src cli lib memfn/src` is empty), one unspliced control per pattern and each
LC spliced into a copy of its rx.c. Pools: r249's (exhaustive to length 7 over the pattern's 4-5 letters, 8 over 4
for CP2, 6 over 7 for MP1, 6 over 6 tokens with 2-byte UTF-8 for f4) plus 3,000 random subjects to length 40 (seed
29), every start offset, libpcre2 10.46. Every control 0 diffs. Command: `. scripts/tmpdir.sh; python3 -I
$PCREC_TMPDIR/scratch/fliprev3/tools/dr.py $PCREC_TMPDIR/scratch/fliprev3/tools/w24.py` (log `w24.log` there); 21
patterns, 86 builds and links. MINIMUM WITNESS LENGTH: every subject of length 6 or less in every pool (7 for most).

| row | pattern | engine | LC (rev 2.4) | spliced diffs | rev 2.3 reading | its diffs (minimal subject) |
|---|---|---|---|---|---|---|
| CP1 | `(?:(?<=xa)b\|(?<=b)[bc]){2}d` | dfa | -1 {a,b} HULL (a choice per copy) | 0 | -1 {b} (one choice per node) | 1,157 ("xabbd") |
| CP1cap | `((?<=xa)b\|(?<=b)[bc]){2}d` | default | -1 {a,b} | 0 | -1 {b} | 1,157 ("xabbd") |
| CP3 | `(?:(?<=xa)b\|(?<=b)[bc]){1,2}d` | dfa | -1 {b,c}, -2 {a,b} (held: the one-copy alignment frees -3) | 0 | sabotage -1 {b,c}, -2 {b} | 3,780 ("xabd") |
| CP2 | `(?:(?<=ab)a?b){2}d` | dfa | -1 {a,b}, -2 {a,b}, -3 {a,b} (a width per copy; a (b)2 gap entry) | 0 | -1 {a}, -2 {b}, -3 {a} (one width per node) | 406 ("ababbd") |
| MP1 | `(?:(?<=xw)a\|(?<=yw)b)cd` | dfa | -1 {w}, -2 {x,y} (per merged branch) | 0 | first branch's path: -1 {w}, -2 {x} | 130 ("ywbcd") |
| MP1 | (same) | dfa | | | both branches' lookbehinds placed: -2 empty meet | 221 ("xwacd"; every match lost) |

The REV 2.3 rows re-run in the same run, LC unchanged by rev 2.4 (none of them has a node under an exact repeat or a
merged position under a lookbehind-bearing alternation): F1, F2a-F2h, F3, F4, F12, F17 (per group and per
alternative), F11a, F11b, R4-11 each 0 diffs; each wrong reading red (F1 650 "zacde", F2a/b/c/f/g/h 94,884 "cd", F2d
40,768 "bcd", F2e 13,378 "ycd", F3 94,564 "dq", F4 917 "qébc", F12 4,062
"cd", F17's sabotage -1 {c} 20,290 "abz", F11a 1,279 "xyzc", F11b 32,014 "bd", R4-11 4,851 "abbc"; the counts differ
from the REV 2.3 table's where the pool's seed differs, 29 here, 23 there). 22 rule rows (5 new, 17 re-run), 0 diffs each, 21
controls 0 diffs; every wrong reading red. STOP RULE: no witness stayed red under rev 2.4's text, and no fix needed a new mechanism.

## Today numbers (each with its command, at T)

- C-T1 (premise, C28 re-run): `build/pcrec -p rx --features all -e utf8 -o F --pattern P` for the four negative
  lookbehinds, parsed by `$PCREC_TMPDIR/scratch/flipdesign/stay.py`. Non-`s0` seed state 1 (premultiplied 13) stays on
  127, 127, 52 and 128 bytes. `_stay[256]` tables: 0 in all four. `pick_skip_states` takes a state only if `stay >
  bestcnt` with `bestcnt = 191` (emit_dfa.c 5511, 5563).
- C-T2: `build/pcrec --features all --emit-facts --pattern P`: `(?<=ab)c?d` REQ_BYTE 100, HANDOFF 1; `(?<=abc)z`
  REQ_BYTE 122, HANDOFF 0; `(?<=xyz)a+xyz` RUN `78797a61@2`, HANDOFF -3; `b?(?<=ab)c` REQ_BYTE 99, HANDOFF 1;
  `(?<=item )done` RUN `646f6e65@0`, HANDOFF 0. Rev 2 adds (`bash $PCREC_TMPDIR/scratch/flipdes2/ff.sh P`):
  `(?<=ab)d|xd` REQ_BYTE 100, HANDOFF 1, req_pieces `1:[100]|2:[120][100]`; `(?<=ab)dyd|(?<=yz)xd` and
  `(?<=ab)dyd|xd` REQ_BYTE 100, HANDOFF 2; `dx?(?<=ad|zdx)` REQ_BYTE 100, HANDOFF 0;
  `(?<=a)[bc]?dx?(?<=bd|cdx|ad)` REQ_BYTE 100, HANDOFF 1; `(?<=ab)(?:dc)+` RUN `6463@1`, HANDOFF 0.
- C-T3: the emitted handoff for `(?<=ab)c?d` moves back by one (`handoff_position -= 1` under
  `handoff_position - search_from > 1`), and `(?<=abc)z` by zero.
- C-T4: `awk -F'\t' '$4=="handoff"' docs/dev/lanes/fliparch_evidence/pop_at_T.tsv | wc -l` gives 202. With
  `$9 ~ /\(\?<=/` it gives 153 (150 with no `(?<!`). Without a positive lookbehind: 49. By K (`... {print $5} | sort |
  uniq -c`): 0: 177; 1: 6; 2, 3, 4: 1 each; -1: 1; -2: 4; -3: 9; -4: 2.
- C-T5, CORRECTED (ESTATE-2; rev 1's script assumed `s0` = state 0): `python3 -I $PCREC_TMPDIR/scratch/flipdes2/
  estate/ct5.py $PCREC_TMPDIR/scratch/fliparch2/ek` (`s0` read from each artifact's initializer) gives 263 primed
  forward machines. Best non-`s0` seed-state stay: 0 for 13, 1-31 for 228, 32-127 for 17, 128-191 for 1, 192+ for 4.
  `estate/why.py` on the four 192+: 2 PICKED today (`(?<![\s\S]{2})c+` state 2, `c|\z\w+(?<=[^a]b)` state 3) and 2
  declined by `scan_span != 0`, not by the threshold (`(?<=\w\W|\W)\w+`, `(?<=(?s).{3})x`); rev 1's fifth was `s0`
  itself (`(?<!cc)c{8}d`, `s0` = 11). Artifacts with a forward `_stay` table: 3, one of them a NON-seed pick
  (`.+(?<=a|bc)\b`, state 3). Two primed machines have `s0` != 0.
- C-T6 (the seed value's meaning, r242 F4): `python3 -I $PCREC_TMPDIR/scratch/flipdes2/estate/a_seed.py
  $PCREC_TMPDIR/scratch/fliparch2/ek`: 1,424 forward non-`s0` seed states; 1,403 are also the NEXT target of another
  state; 1,396 reachable from `s0` by NEXT alone (the forward >= 32 stay band: all 21 are NEXT targets).
- C-T7 (rev 2.2, 2d under D168 add. 5; at main 458649680, commands run from the tree's root). The five item rows
  anchor in req.c (`grep -l 'SAB_FILE="src/facts/req.c"' tests/mech/sabotages/S337[23678]_*` lists the five,
  S3372, S3373, S3376, S3377, S3378), one anchor each in `rb_look_item` (S3372, S3373, S3378), `rb_ctx_item` (S3376) and
  `rb_zero_look_pos` (S3377) (`python3 -I scripts/anchor_map.py src/facts/req.c:rb_look_item
  src/facts/req.c:rb_ctx_item src/facts/req.c:rb_zero_look_pos`). desc.c names no run type (`grep -n
  'RbWalk\|RbRuns\|rn_' src/facts/desc.c` prints nothing). desc.c is the facts check's carve-out (`grep -n '^CARVE='
  tests/codegen/run_facts_checks.sh`: `CARVE="src/facts/desc.c"`). facts.def has 21 rows of 8 columns, `xdeny` last
  (`grep -c '^PF_FACT(' src/facts/facts.def`; `sed -n 7p src/facts/facts.def`). The walk's description writes: 15
  lines (`grep -c 'desc = ' src/facts/req.c`); its byte alphabet is req.c-static (`grep -n 'rb_pd_bytes'
  src/facts/req.c`: 1113, 1875) and its `PdCfg` is `{ &rb_pd_bytes, p->max_pieces, PCREC_MAX_REQ_RUN_SCAN }` (line
  1875); `PCREC_MAX_REQ_PIECES` 10 and `PCREC_MAX_REQ_RUN_SCAN` 32 (`grep -n 'PCREC_MAX_REQ_PIECES,\|PCREC_MAX_REQ_RUN_SCAN,'
  src/core/limits.def`). The head's per-kind rule has two walkers (`grep -n 'pcrec_ph_node' src/facts/req.c
  src/opt/altnf.c | wc -l` prints 8).
