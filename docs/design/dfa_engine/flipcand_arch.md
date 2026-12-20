# [FLIP-LOSSES] candidate pre-verify and the seed-state skip: architecture note
STATUS: ACCEPTED (rev 3, r235/r237 + manager diff-check). ALIGNMENT ADDENDUM (manager, 2026-12-15, session 159; no re-check, r244
ruling): the design of record docs/design/dfa_engine/flipcand_design.md rev 2.1 departs from this note in four places,
and where they differ the DESIGN governs: (1) "What is deleted" no longer retires `pick_skip_states`: under D211 DIS-3
it keeps eligibility + order + the named 4-state cap, and only its 192 threshold leaves for the kit's per-state verdict
(S16's "the CHOICE moves to the kit's row" reads "the per-state skip-or-step verdict moves"); (2) arch RM-1 touches
`dfa_form_derive` beyond its skip-selection call: its `s1g` read moves into the seed-image iterator (r242 F11); (3) the
image-MEMBERSHIP accessor lands at E's wiring, its first reader, not in arch RM-1's unit (r242 F3, r244 F12); (4) arch
H1's superset-form question is DECIDED NO by the design (the item stays exact per width group; LC's union is
reader-local; S15 WIDEN and general form 2 read accordingly; r244 F10). "RM-1" in D211 means the KIT's RM-1 (the M2.1
delegation); this note's RM-1 is the seed-image iterator (r242 F3).
ADDENDUM 2 (2026-12-18, lane fliprev2, manager ruling R-c after review r248): RM-7's site map under D168 add. 5, at the
end of this note ("Addendum 2026-12-18: RM-7 under D168 add. 5"). Where it differs from the body, the ADDENDUM governs.
Was: DRAFT rev 3 (lane fliparch3, 2026-12-15; a FRESH architect applying review r237,
docs/dev/reviews/2026-12-15-r237-flipcand2.md, as ruled in its "Manager rulings (2026-12-15)", plus three owner rulings
made after rev 2). Rev 2 (lane fliparch2, 89400d721) was NOT READY (r237); rev 1 (lane fliparch, 1f5c74b23) was NOT
ACCEPTED (r235). Marks: `[r237 N-n]` for review fixes, `[owner flip-recovery-bar]` and `[owner negspan-design]` for the
owner rulings; rev 2's `[r235 C-n]` marks stay on text that survives. The manager diff-checks rev 3 (r237's ruling).
FORM: full   (trigger: at least 12 existing decision sites touched: S9, S10, S11, S15, S16, S24, S25, S26, S29 and,
under E's conditional image form, S6, S7, S8, S19, S27, S28; mechanisms added: (b) ONE pattern fact stated across the
kit seam (D168's item at the landmark's coordinates, S10/S15) [r237 N-11]; (E) NO mechanism of its own: it is
RESTATED as the first consumer of [CLASS-RUN-SKIP] (kit request R-54): stay/exit facts per state on the existing
STAY seam, the M2.1 choice delegated [owner negspan-design]; its CONDITIONAL image form adds one machine fact (S6))
TREE: T = 886d6b6cf (lane/fliparch3 HEAD = lane/fliparch2 ff77fa114 merged with main 2d552809d). `git diff --stat
1f5c74b23 886d6b6cf -- src lib cli memfn` touches memfn/docs/requests.md only (R-54): the CODE is rev 2's and rev 1's
(45aa532be) code; every site below is nevertheless re-derived at T. "Built at T" = build/pcrec from lane fliparch2's
worktree, built at 1f5c74b23 (code-identical to T, gcc 15.2); this lane ran 13 single compiles with it (C11c, C28).
REQUIREMENTS: plan row [FLIP-LOSSES] @T; docs/dev/lanes/fliploss1_report.md, flipspike_report.md, jitloss_report.md @T;
reviews r235 + r237 and their Manager rulings @T; owner rulings (dev_journal @T, 2026-12-15): "flip-losses: agree",
"flip-recovery-shape: proceed but do a precheck ... where you test the ideas out. Some of those sound similar to ideas
that didn't work out before and I want to validate before major work.", "jitloss-into-flip" ("make sure it's filed as
an optimization issue and leave it."), `flip-recovery-bar` ("confirm but discuss the narrowing when or if it occurs
first") and `negspan-design` ("let's start kit on spans. Write it up and I'll start kit to take it on. It will do the
same scalar work to start with anyway"); plan row [CLASS-RUN-SKIP] @T and kit request R-54 (memfn/docs/requests.md
@T); decisions.md @T (list below).
REGISTER READ: docs/dev/guide/architecture.md ride-along register @T; docs/design/stream/roadmap.md @T;
docs/design/checkers/checkers.md "3d-B / 3d-D: open questions" @T.

Every command runs from any checkout with `T=886d6b6cf`. `GG` = `git grep -n -E PATTERN $T -- PATHS`;
`GS` = `git show $T:PATH`.

Scope. The two mechanisms the spike VALIDATED, stated generally: (b) a NECESSARY CONDITION on the bytes left of a
landmark, stated as a PATTERN FACT (D168's per-offset sets at signed offsets) on the site that finds the landmark, so
that a candidate whose left context cannot hold is never re-entered; (E) the walk leaving a hosted-DFA SEED state
without stepping byte by byte. Rev 1/2 built (E) as the NEXT block's restart widened from `s0` to every fresh-start
state; rev 3 restates it, under the owner's `negspan-design` ruling, as the FIRST CONSUMER of the class-run skip
([CLASS-RUN-SKIP], R-54): pcrec states, for the hosted DFA's states, the STAY/EXIT byte sets and the walker kind to
the kit's skip site, and the M2.1 stay skip's CHOICE (`pick_skip_states`, its 192-of-256 rule and 4-state cap) is
delegated there (R-54 (3)). This note names that seam and those facts; the kit's site and its skip-or-step choice
row are R-54's to design and are NOT designed here [owner negspan-design]. (b) is defined by the pattern, never by
pcrec's restart (its K, its seed, its priming): that is a method, and D157 sends facts only [r235 C-1]. Out of scope
by the brief: (c) memchr2/3 and the byte pick ([OPT-A]'s), (a) and (d) (REFUTED). The jitloss cells are [OPT-A]'s
("jitloss-into-flip"); `lkb-pos` is in (b)'s population only because it compiles to the handoff row (C13).

WHY THE RESTATEMENT HOLDS AT T (C28, measured by this lane, utf8 builds): on the four negative-lookbehind members of
the spike's walk-stuck class (`(?<!.)x`, `(?<![^a])x`, `(?<!(?i)[a-z])x`, `(?<![\x{0}-\x{10FFFF}])x`) the state the
walk is stuck in is a SEED state (a value of `rx_forward_primed_seed_state`) that self-loops on 127, 127, 52 and 128
of 256 bytes, and the artifact emits NO stay skip: `pick_skip_states` declines every state below 192 stay bytes.
For `(?<!.)x` that state (13) stays on `x` too and exits only on `\n` and non-ASCII bytes. So for these cells (E) is
a CHOICE change on the existing STAY site (which states get a skip), not a new restart mechanism. The other walk-stuck
members (`\w*(?<=\w\w)\b`, the `(?<=ab)z|\bw` alternations) are stuck in seed states staying on 62-63 bytes, or
alternate between seed states; whether they need the conditional IMAGE form (stay inside the seed image, re-prime at
the exit) is H8's census, not this note's [owner negspan-design].

## Goals served

- Goal 1 (one home per question). Four questions: "which bytes keep the walk in state q" (`stay_set`, register row
  52: one home, today also spelled inline by `pick_skip_states` and others, S29); "which states take a stay skip"
  (today pcrec's `pick_skip_states`, a CHOICE on a delegated search site; it moves to the kit's row, R-54 (3), D146);
  "is q in the seed image" (S5: at least 7 row x atom loops; ONE accessor from the second caller, RM-1); "which bytes
  must lie left of a landmark" (S15: ONE ruled producer, D168 add. 4, the lookaround ITEM in req.c) [r237 N-11]. The
  note homes (b) in that producer and adds no second one, and homes (E) in the existing STAY seam instead of a second
  "leave state q" mechanism on the NEXT block (rev 2's RM-3, withdrawn) [owner negspan-design].
- Goal 2 (data with its code). The stay/exit facts are read off the machine by dfa.c-side accessors (`stay_set`'s
  home, RM-5) and stated to the kit; the image form's fresh-start fact is a MACHINE fact (`PcrecDfaFacts`, dfa.c),
  never re-derived by the emitter from its emitted tables (the spike did, as a spike).
- Goal 3 (seams). (b) crosses the pcrec -> kit MODULE seam as facts (D146, D157) on the PRE site, whose vocabulary
  does NOT carry it today on a member span (S10, S24): a kit SEAM event or the L3 run route [r235 C-2]. (E) sends new
  facts across the existing STAY seam and moves a choice to the kit (R-54); its image form widens one existing
  gen -> driver -> opt back-flow (S8), which is NOT small by the guide's test, so it cannot be a noted deviation: the
  design lands its correcting move first or keeps the image form out (register 6c, H5) [r237 N-10].
- Goal 4 (remodels ride along). Register rows 1, 10, 21, 22, 24, 30, 40, 47, 48, 52, 6a, 6c, the roadmap areas
  A-SEAM, A-SKIP, A-KIND, A-DFATOP, A-POSDOM, A-HYB, A-PLAN, H-SITES, H-ABI, H-COUNTS, H-FLAGS, and checkers.md open
  rows 1-3 and 6-11 are disposed below [r237 N-10].
- Traded: none proposed. The GATE (no answer moves; the speed half in the owner's words) binds both mechanisms; the
  bar is RULED: D186's per-regime bar, and a losing regime comes to the owner for discussion BEFORE any narrowing
  [owner flip-recovery-bar].

## Requirements read

- [FLIP-LOSSES] (`scripts/entry FLIP-LOSSES -l 2` @T): loss (1) "single-byte skip lost" (bench class 3) and loss
  (2) "early reject lost" (bench `reach-dense`); the census (fliploss1, "Verdict") STOPPED loss (2).
- fliploss1: 555 DFA-hosted patterns, 62 movers, K1 (rare subject, 25), K3 (dense subject, 37).
- flipspike: (b) VALIDATED with a soundness condition (a one-byte rule taken relative to the RESTART is WRONG when the
  handoff seeds k > 0 bytes before the landmark: `(?<=ab)c?d`, 1,613 vs 1,950 matches); (E) VALIDATED for K1's
  walk-stuck class (rare x7.6-x14.4 to x0.8-x0.9 of the deny) IN ITS SPIKE FORM (jump to the next landmark from a
  seed state and re-prime); dense cost open; "must not become a run-time adaptive switch". K1 split: walk-stuck 8,
  byte pick 4, two-byte begin set 3, real per-candidate re-entry about 4.
- jitloss (context; ruled [OPT-A]'s): `(?<=item )done` (`lkb-pos`) compiles to the handoff row with K 0 (C13); one of
  D206 add. 5's five unpredicted flip losses "named under the public deny's spec section"; if (b) recovers it, that
  spec section moves (D80 spec hunk).
- OWNER RULINGS AFTER REV 2, recorded with their words:
  - `flip-recovery-bar` RULED (2026-12-15): "confirm but discuss the narrowing when or if it occurs first" (journal
    "2026-12-15 — flip-recovery-bar RULED": "D186 per-regime bar governs [FLIP-LOSSES] (b) and (E); before any
    narrowing of a mechanism's condition for a losing regime, the case comes to the owner for discussion"). It is no
    longer an open question; H6 and the row-22 disposition are rewritten under it [owner flip-recovery-bar].
  - `negspan-design` RULED (2026-12-15): "let's start kit on spans. Write it up and I'll start kit to take it on. It
    will do the same scalar work to start with anyway". Filed as kit request R-54 ("the CLASS-RUN SKIP site: a
    stay-set skip for every walker, with its skip-or-step choice row") and plan umbrella [CLASS-RUN-SKIP]
    (STATE:started; next "pcrec half = stay/exit facts per walker, delegate the M2.1 stay skip (`pick_skip_states`,
    192 rule retires), wire consumers; fail-fast census of run lengths per consumer (D191 add. 1)"; refs "[FLIP-LOSSES]
    (E) first consumer"). R-54 binds its row with the same `flip-recovery-bar` ruling. CONSEQUENCE here: (E) is that
    umbrella's first consumer; RM-1..RM-3 (rev 2's, E's) are re-derived below [owner negspan-design].
- Built or superseded at T: nothing of the feature. `git log --oneline --grep=FLIP-LOSSES $T` shows the filing, the
  census, the spike, rev 1, rev 2 and the R-54 filing; no `src/` commit names the tag. SUPERSEDED: rev 2's E text
  (NEXT block entry widened to a fresh-start selector, RM-3) by `negspan-design`.
- RULINGS THIS NOTE CROSSES (decisions.md @T, grepped by the vocabulary, by the tag families the general form joins,
  by each producer's file name, and by EVERY addendum of each cited D-row [r237 lesson]):
  - D168 + add. 4: ONE producer of per-offset sets at signed offsets, the lookaround ITEM "assembled by the run walk
    (`src/facts/req.c`, its own statics)". Its CURRENT record shape (add. 4 AMENDS D168): "Each term is an EXACT byte
    set, a set of members (D187 addendum 1), never a hull ... The item has no form and no absent cell: a SUPERSET form
    and an absent cell are not built until a reader needs them (D77; L3's bounded variable-width lookbehind is the
    first)"; "the assembly moves into `desc.c` when a second reader of the item exists (D77)"; "Not stored as a fact
    until a second reader exists (D77)". RELIED ON: (b)'s home (S15). CONSEQUENCE: (b) IS the reader that needs the
    SUPERSET form (the `(?<=ab)c?d` union across the `c?` gap) and, if it takes negative members, the absent cell: a
    producer-side shape change the feature owns (S15 WIDEN, H1); and under seam branch B, or any pcrec-side placement,
    (b) is the item's SECOND READER (today gen sees only the RUN, `req_pres_spans` reads
    `pcrec_fact_req_whole_run_stated`), so the desc.c move and the stored fact fire (RM-7) [r237 N-1]. D168's "Revisit
    when" ("a consumer needs a context fact that is not a per-offset set") is NOT met: a landmark-relative union is
    still per-offset.
  - D161 add. 16 (Frank 2026-10-18): "if pcrec knows the sent span can precede the pattern span, then any fixed
    lookbehind can be added. Then a rewrite of \b automatically gets added to the sent span and an actual start is
    added to the candidate sent by the kit code". Reading on file: "Context becomes spans BEFORE the origin ... a fixed
    lookbehind ... joins the sent sub-problem at negative offsets; the kit's candidate stays the match START (the
    origin) ... positive fixed-BYTE-width lookbehinds and negative width-1 ones (the complement set) ... A span before
    the origin needs a stated 'absent byte satisfies it' bit ... **Home:** [MATCH-KNOWN] (its trigger, [KIT-VERIFY]'s
    build, is this); nothing is built until the census (r2 P3) measures consumable proven positions, whole-cover
    sites and context-span sites." This is seam branch B's exact shape with a RULED home and census gate: CROSSED;
    it is the record `flip-verify-home` now shows the owner. Add. 16 also "replaces add. 10's per-span `byte_form`"
    with per-PREFIX exactness, so add. 10 is read only through add. 16 [r237 N-1].
  - D161 add. 7 (the kit's finder STREAMS exact candidate starts): "Context checks (e.g. `(?m)^`'s preceding `\n`) are
    not spans: pcrec tries the edge itself" (rev 2 inverted it); add. 16 revises it "where expressible" [r237 N-11].
  - D161 add. 3 (verify is a span option), add. 4 (site parameters TRUE and REQUIRED; pcrec chooses WHICH sub-problem
    it sends: the licence for stating fewer positions, register row 10), add. 9 (given the origin, pcrec sends ALL
    bounded spans and never pre-selects among them), add. 14 (single-byte sites are the kit's): RELIED ON.
    add. 17 (the move-back may be UNBOUNDED; start recovery by a reverse walk is the family; "The memfn would be the
    one to implement perhaps both directions"; scan edges as "a state that loops on a class runs as the kit's scan"):
    RELIED ON for (E)'s restatement (a state looping on a class is the kit's scan) and for H2 (K < 0) [r237 N-1].
  - D172 (one window site; per-span verify-exactly flag, signed start, set per position, core) and D187 + add. 1
    (positions as sets): RELIED ON, S10's statement shape.
  - D190 (search, stream, check are separate composed pieces): RELIED ON; (b) is a CHECK fact.
  - D151 + add. 1 (every start mechanism is one candidate row): RELIED ON for (b) (no new row).
  - D146/D147 (search sites are the kit's; "Every acceptance reading for a change that touches searching reports BOTH
    layers"), D157 (facts, not methods): RELIED ON; D146 is why the M2.1 CHOICE on the delegated STAY site moves to
    the kit (R-54 (3)) [owner negspan-design].
  - D11 (rule 1 "Bound every skip at n-1, not n"; rule 2's "every position a skip passes has the same state"): RELIED
    ON for the per-state form (a self-loop keeps the state; the view bound is the site's `more` today); CROSSED by the
    image form (the state changes inside the image: H4).
  - D13 (M2.10: skip eligibility as a fraction of LIVE bytes, "REVERTED, same day, by its own measurement": ~27% SLOWER
    on the reverse machine): the record behind the 192 rule R-54's choice row replaces. CROSSED by R-54, not by this
    note; named in H6 and the Seams so the kit's row reads it [owner negspan-design].
  - D169 + add. ("use the walk when the subject is not known"; "a per-stretch adaptive producer does not pay"): RELIED
    ON; the skip-or-step row is a COMPILE-TIME condition on stated facts with D186 add. 2's no-analysis default, the
    kit's to argue against D169's walk default; never a run-time switch ([MEMFN-SKIPSWITCH], BOONIES).
  - D186 (TRIAL) + add. 2; D206 add. 4 (frozen noise floor x1.044); D208 add. 4 (`tag-loss-bar` "A"): the
    precedent `flip-recovery-bar` confirmed; RELIED ON, H6.
  - D191 add. 3 (`rb_top_back_displaces`: BACK's run does not displace the landmark a forward re-entry keeps):
    CROSSED; branch A of the seam is [L3-CONS-REENTRY]. Its narrowing reads OPTIONS only (`ReqWalkParams.fwd_reentry`,
    facts.c:266-268, C9); whether U3's flip (lookbehind bytes inside the hosted DFA, 188 primed) makes its premise
    stale on primed machines is H2's sub-question (r237 SUSPECTED, ruled PLAN) [r237 N-11].
  - D206 (the lookaround flip, public deny `-fno-long-lookaround-dfa`; "Also, there are plenty of option bits now."):
    CROSSED, `flip-flag-budget`. D195 + D144 item 4: RELIED ON, H9.
  - D148 add. 3: the DFA hat's start-SET intersection; as built the `T == S` assertion REFUSED valid patterns, and
    "admitted silently it would have lost `(1,3)`" on `(?<=\w) *a` / "x a"; no shipped build deleted a match (rev 2
    overstated it) [r237 N-11]. RELIED ON for H3's must-stay-red list (image form only).
  - D63 (`cand_from_escapes`, one shared candidate-set derivation): NO CONSEQUENCE now that E does not widen the NEXT
    rows (U-b withdrawn with RM-3).
  - D77, D119, D153, D191 add. 1-2, D207, D210, D26: RELIED ON as rev 1 read them (r235 PROBED-AND-HELD).
- OWNER RECORDS ON THE SAME RE-ENTRY (plan row bodies, not decisions.md) [r237 N-1]:
  - [REQ-LOOKAROUND] (STATE:started; "runs and span checks see through POSITIVE lookarounds into their fixed part"):
    its body records Frank 2026-11-05 "Which is also true of the span check": "the span facts handed to the kit (D172
    ...) include the lookaround's fixed positions, so a found candidate is verified against them too, not only
    searched by the run". (b) for POSITIVE lookbehinds IS that unbuilt span-check half of a started row, not a new
    mechanism. The same body: "Negative lookarounds give exclusions only and stay walls" and (2026-11-06) "Negative
    lookarounds only veto at FINISH" (H1's negative-member question). Its `next:` is "CLOSE once three notes are
    filed"; this note does not close it (the span-check half is (b)'s design).
  - `context-producer-home` (Frank 2026-11-18, REQ-LOOKAROUND.md, his words in full): "The search span the pcrec
    delivers to kit should have "foobar" with starting index -3. in this case, the match is proved and search is
    over. Otherwise, the kit reports back the 0 span subject offset and pcrec does the match". WHICH BRANCH: both seam
    branches are ONE span from ONE producer (the ruling's point). The ruling's coordinates (start -3, the reply at
    offset 0, the landmark side) are branch B's literally, and D161 add. 16's ("the kit's candidate stays the match
    START"). Branch A states the same bytes as the L3 run whose position 0 is the lookbehind's first byte (negative
    `omin`), so its reply is the ruling's offset-0 position minus the lookbehind's width, which pcrec re-adds (rev 2's
    "K becomes `whole_maxoff`"). Whether the kit's vocabulary carries the ruling's coordinates on the ASSIGN site is
    H7's fact question; the record leans to B's coordinates [r237 N-1].
  - The 2026-11-20 OBSERVATION and LEAN (REQ-LOOKAROUND.md; [L3-CONS-REENTRY] cites it): "Follow the proved bytes
    through the whole graph then use that point as the new start" and "Perhaps we save both this and match start for
    then when it can be proper manipulation rather than one offs" (a discussion, not a ruling; the manager's reading:
    graph-based re-entry and [MATCH-KNOWN] wait for a general rx/graph manipulation layer). Position of this note:
    (E)'s per-state form is no graph work (it reads one state's transition row, the STAY set) and is the first
    consumer of an owner-started GENERAL mechanism ([CLASS-RUN-SKIP]), so it is not a "one off". (E)'s image form
    needs the image-wide fresh-start fact, which is the manager's recorded direction (1) ("a sound gate, read from the
    subset construction: re-enter only in states whose NFA set holds no started match"): a machine fact like
    `s0-fresh`, not graph manipulation; if the design needs that form, the manager puts the lean to the owner before
    the build go (H3). Seam branch A is [L3-CONS-REENTRY] itself, whose row carries the lean: under A the same
    question goes to the owner (H2). (b) is a stated fact, not a re-entry method [r237 N-1].
- PLAN ROWS IN THE FAMILY (indent-tolerant: `grep -o -E '^\s*- \[(CTX|KIT|MATCH|L3|LOOK|PRES|REQ|CAND|CLASS|OPT-NEG|
  OPT-3|PRIME-SPAN|SPAN|MEMFN-SKIPSWITCH|MEMFN-UNBOUNDED)[A-Z0-9-]*\]' docs/dev/plan.md` @T, 43 tags) [r237 N-11]:
  with a consequence: [REQ-LOOKAROUND] (above); [L3-CONS-REENTRY] (branch A); [L3-BYTE-LANDMARK-WIN] (D191 add. 3's
  un-do trigger); [L3-BACK-CLIP] ("a BACK join that overflows the stored bound clips lookbehind bytes first, not
  consumed ones": today consumed bytes clip first) and [L3-RUN-CAP] ("a 33+-byte lookbehind keeps no consumed
  position in the 32-position run"): branch A's real bound (register row 10); [L3-BOUNDED-RUN-REFINE] (refines L3's
  pick rule toward "keeps re-entry", the knob branch A turns); [PRES-OMIN-TRUE] ("the kit's true positive presence
  omin": branch A's `omin` is a stated under-estimate); [MEMFN-UNBOUNDED-SPANS] (the kit half past -8; its RULED
  charter: "any omission, e.g. a statement-size limit, is a stated visible reason, never a silent drop");
  [LOOK-STARTSET] ("A second reader of the item is also the trigger for moving its assembly from req.c into desc.c",
  RM-7); [CTX-SIDES-PRODUCER] (not started, SCHEDULED by the owner, "proved-ending-scope": the cover reads D168's
  producer, the machine reading its control; the SAME second reader as (b) under branch B: whichever lands first owns
  RM-7); [CTX-FACTS-NEG] (not started; "to be produced from the anchored DFA the cover route reads": for K1's width-1
  negatives the spike's machine-derived pv[] is a candidate PRODUCER of that row, not only a control); [CTX-PREFILTER]
  (a lookaround lowered to a one-character context: a reader of the same item, untouched); [KIT-VERIFY], [MATCH-KNOWN]
  (PARKED 2026-11-11, "wanted eventually; bigger than intended now"); [LOOK-LOCATE]; [CAND-SPAN] (register section);
  [CLASS-RUN-SKIP] (E's umbrella) and its other instances [OPT-NEG], [OPT-3-RUNEND], [PRIME-SPAN]; [SPAN-ISEL]
  (UNSCHEDULED except R-54's unit, per `negspan-design`); [MEMFN-SKIPSWITCH] (BOONIES); [START-DENSE],
  [K88-HANDOFF-DENSE] (the peek, now outside E: register row 21); [FLAG-DEMOTE]; [IFACE-PUSH]. Checked, no
  consequence: [KIT-ARCH-STEP], [KIT-CLASSJUMP], [KIT-NEONV], [KIT-PAYLOAD-VERSION], [KIT-POLICY-TABLE],
  [MATCH-EVENTS], [MATCH-SPLIT], [L3-CLASS-ONE], [L3-MEET-WIDE], [L3-NESTED-HEAD], [LOOK-MERGE],
  [LOOKBEHIND-RUN-COST], [REQ-CAND-STRUCT], [REQ-EMPTYCAT], [REQ-PAST-LAST], [CLASS-SETOPS], [CLASS-UTF8-FLOOR],
  [SPAN-HEADER], [SPAN-HELPERS], [SPAN-PICK-*].
- Theory read: docs/design/checkers/checkers_model/restart_theory.md REVISION 2 (Lemma S0, §3.2 EN, §3.4): the
  soundness model of every NEXT-row restart, proved for restarts FROM `s0`; needed by E's IMAGE form only (H3).
- VOCABULARY and its identifiers (each grepped at T): STAY site `DELEG_SITE(STAY, MF_OP_SKIP, ...)`
  (memfn_sites.def), `PcrecAdvance`, `pcrec_memfn_advance_site`, `stay_advance`, `dir_fwd_skip`, `dir_rev_skip`,
  `stay_set`, `emit_stay_table`, `pick_skip_states`, `nskip`/`skip[4]` (DfaForm), `prefilter_owns_start`,
  `state_acc_varies`, `scan_span`; NEXT block `pf_open`/`pf_close`; NEXT rows `cand_rows[]` `.slot = CAND_SLOT_NEXT`,
  `.u.pf.reseeds`, `.u.pf.scan`, `.entry_first`; FIRST-slot `handoff-attempts*`; start cell `dfa_s0_cell`,
  `seed_cell_expr`, `seed_cell_at`, `pf_moved_reseed_of`; start-index column `pcrec_dfa_seed_of`,
  `pcrec_dfa_seed_rows`, `seedcol`, `s1u[]`, `s1g[]`, `seed_cells_live`; machine facts `PcrecDfaFacts`, `s0_fresh`,
  `pcrec_dfa_s0_fresh(_over_budget)`, `pcrec_dfa_primed`, `pcrec_dfa_reseed_writes`, `pcrec_dfa_needs_seed`; declines
  `decline_rows[]`, `dfact_rows[]`, `PCREC_DSITE_RESEED`, `PCREC_DSITE_SCAN_HEAD`, `PCREC_DSITE_COVER_ENTRY`;
  block-fires `pf_reseed_can_fire`, `dfa_s0_reentered`, `pcrec_dfa_scan_state_written`, `seed_cell_not_edge_head`;
  head readers `dfa_start_is_scan_head`, `dfa_seed_can_be_scan_head`, `emit_scan_loop`'s `s0head`/`seedhead`,
  `DfaForm.entry_set/entry_head/entry_dead` (FORM W); scanedge.c `in_degrees`/`seedtgt`/`collect`; K `req_handoff_k`,
  `req_landmark_k`, `req_k_reentry_sound`, `req_k_clause`, `req_landmark_admits`, `pcrec_bound_negative`, `head_max`
  (`req_site_define`); landmark move `emit_req_handoff_rest`, `emit_req_landmark_move`, `emit_req_move_open`,
  `pf_emit_handoff`, `emit_req_reentry_use`, `pcrec_emit_req_attempt_reentry`; the kit's PRE site
  `DELEG_SITE(PRE, ...)`, `req_pres_spans`, `mf_wspan.start`, `omin`, `MF_MAX_BACK`, `MF_WREACH`,
  `PCREC_MAX_REQ_RUN_SCAN`, `MF_ENTRY_RESEED`, `wr.reseed`, `MFWSTMT`, `MFPRES`; kit-side `memfn/src/compose.c`,
  `presence.c`; the producer `rb_look_item`, `rb_zero_item_fin`, `pcrec_run_omin`, `rb_top_back_displaces`,
  `fwd_reentry`; the machine reading `cc_entry`/`MkEnd.ctx_before`/`absent_before` (known.c); `lm_next_declines[]`.
  Zero-hit terms: "seed image", "fresh start set", "pre-verify", "class-run", "exit set" (no identifier; NEW facts).
  The word "entry set" is NOT used for any new shape: it is `DfaForm.entry_set` (FORM W) [r237 N-5].
- REQ-OPEN: `flip-flag-budget` (whether a public deny is available) and `flip-verify-home` ((b)'s home under
  [MATCH-KNOWN] or ahead of it) are open owner questions; H9 and H7 depend on them, the site map does not.
  [CLASS-RUN-SKIP]'s kit design (R-54) is OPEN on the kit side: every E site that depends on the kit's reply shape is
  marked `REQ-OPEN R-54`.

## Site map

| # | site (file, function or table) | command (at T) | today | class | goal/rule |
|---|---|---|---|---|---|
| S1 | emit_dfa.c `pf_open` (the NEXT block's entry, `state == <s0 cell> && last == -1`) | C1 | the block opens at `s0` only | AS-IS: under the restatement E does not open the NEXT block anywhere new (rev 2's WIDEN withdrawn with RM-3) [owner negspan-design] | - |
| S2 | emit_dfa.c `cand_rows[]`, the NEXT slot | C2 | 14 NEXT rows; 7 `.reseeds = true` | AS-IS: no NEXT row gains a column or a member (rev 2's E selector withdrawn) [owner negspan-design] | - |
| S3 | emit_dfa.c `pf_close` | C1 | "this block runs only at the forward machine's START state" | AS-IS (premise unchanged) | - |
| S4 | start-cell spellings `dfa_s0_cell`, `seed_cell_expr`, `seed_cell_at`, `pf_moved_reseed_of` | C15 | the start cell spelled here | AS-IS: E reads seed-image membership through RM-1's accessor, not the start cell | - |
| S5 | the seed-image enumerations: `pcrec_dfa_seed_of` row x atom loops and direct `seed_cell`/`seedcol` readers | C3 | at least 7 row x atom loops asking 5 different sets | SHARED (RM-1): E's walker-kind fact asks "is q in the seed image", the 4th caller of the PLAIN image; the plain iterator lands first and joins the three plain loops; filters enter only with the caller that asks them [r237 N-6] | One question, one primitive, from the second caller |
| S6 | dfa.c `pcrec_dfa_s0_fresh` (+ `_over_budget`); writers dfamemo.c `pcrec_build_min_dfa` (563/565); reset dfa.c `build_dfa_body` (3700); trace dfamemo.c `s0_fresh=` | C4 | proves, on a PRIMED machine, every reachable configuration in `s0` has `s0` as its fresh start; a budget exit answers FALSE | CONDITIONAL on E's IMAGE form: WIDEN (a fresh-start fact over the image: RM-2 + E's record); the per-state form reads none of it | A shape states the inputs it covers |
| S7 | dfa.c `decline_rows[]` + `dfact_rows[]` (`bool (*)(const Dfa *)`, per machine) | C5 | 10 decline rows; RESEED declines on `DFACT_S0_STALE` | CONDITIONAL on the image form: ROW, stated as the PER-MACHINE read of the one fresh-start accessor (the budget exit), never a second fact [r237 N-4] | Decisions are declared tables |
| S8 | `pf_reseed_can_fire` / `dfa_s0_reentered` / `pcrec_dfa_scan_state_written` (read by compile.c 5 times for scanedge.c precondition (8)) | C6 | "can the NEXT block write the state mid-scan"; `pf_reseed_can_fire(d, pf)` also reads the row's `.u.pf.reseeds`/`.entry_first` | CONDITIONAL on the image form: WIDEN (a second mid-scan state writer: the re-prime at the image's exit); the back-flow is not SMALL (register 6c, H5) [r237 N-10] | Layering |
| S9 | the landmark move: `emit_req_handoff_rest`, `pf_emit_handoff`, `emit_req_landmark_move` (shared with `pcrec_emit_req_attempt_reentry`), `emit_req_move_open` | C7 | the kept landmark hit moved back by K and re-seeded | (b): AS-IS under seam branch B; CHAIN->TABLE (register rows 21 + 30 ride first, RM-4) under branch A or a pcrec-emitted check between hit and move. The peek is no longer E's (its K88 form stays [K88-HANDOFF-DENSE]'s) [owner negspan-design] | Act through the row; Notice siblings |
| S10 | the kit's landmark site `DELEG_SITE(PRE, MF_OP_ALL_PRESENT, ASSIGN, ...)`, written by `req_pres_spans`, used at entry and re-entry | C8, C8b | members at offset 0, the run at `start` 0 with a signed `omin` on the RUN span only; "On a member span a negative value is refused" | (b): WIDEN, kit SEAM event (branch B: a negative-start term on the ASSIGN site, the landmark kept) OR the run route un-narrowed (branch A) | Across the kit boundary, send facts |
| S11 | the K-sign family by accessor: `req_handoff_k`, `req_landmark_k`, `req_k_reentry_sound`, `req_k_clause` | C16 | K's sign decides re-entry soundness and the move text | (b): WIDEN under branch A (K's meaning at a re-entry re-argued); AS-IS under branch B. E: AS-IS (E touches no K) [r237 N-9, REGISTER-2] | A shape states the inputs it covers |
| S12 | the VM attempt loop's re-entry and the VM hybrid's inlined prefilter | C7 | consumers of the same PRE site and move | AS-IS; bytes move only if S10's statement does (U-a) | Build under measurement |
| S13 | the DFA hat rows, `dfa_reseed_exact`, `PCREC_DSITE_HAT_RESEED` | C14 | one-byte reseed premise | AS-IS (E no longer widens a NEXT row) | - |
| S14 | the stamps `RX_DFA_PREFILTER` and friends | C12 | one value per NEXT row token | AS-IS (no stamp names the stay skip: D81 lists it as a "NEXT stamp candidate ([DD-13]): the M2.1 self-loop skip (`pick_skip_states`), a per-state activity count ... naming decision owed"); a new value is an interface change (H10) | - |
| S15 | the left-context PRODUCER: req.c `rb_look_item` (the ITEM, D168 add. 4; writes `lg`/`rg` runs), its one reader today `rb_zero_item_fin` (`rr_cat` into the run); `pcrec_run_omin` (facts.h); BACK's `rb_top_back_displaces` | C9 | ONE producer of positive one-sided lookaround sets, EXACT terms only, no form, no absent cell; gen sees only the RUN | (b): WIDEN (the SUPERSET form for a union, e.g. `(?<=ab)c?d`; the absent cell if negatives are taken: D168 add. 4's "not built until a reader needs them", and (b) is that reader); plus RM-7 under branch B (second reader). Negative width-1 members: [CTX-FACTS-NEG]'s, CONDITIONAL [r237 N-1] | One question, one primitive; D168 add. 4 |
| S16 | emit_dfa.c `dfa_form_derive`: `f->nskip = pick_skip_states(d, dir->prefilter_owns_start ? d->s0 : -1, f->skip)`; `pick_skip_states` (at most 4 states, `bestcnt = 191`, declines `state_acc_varies` and `scan_span != 0`) | C20, C29 | pcrec CHOOSES which states of every DFA form take a stay skip; the kit renders each chosen skip (S29) | E: the CHOICE moves to the kit's row (R-54 (3), D146): NEW facts down on the existing STAY seam; pcrec keeps the SOUNDNESS exclusions (accept varies, scan-edge carrier, prefilter-owned `s0`) as stated facts, never as a pick. `REQ-OPEN R-54` for the reply shape [owner negspan-design, r237 N-10 REGISTER-4] | Across the kit boundary, send facts; D146 |
| S17 | emit_dfa.c `dfa_start_is_scan_head` read by `emit_scan_loop` (`s0head`) | C21 | "The candidate-start prefilter fires at `s0` and NOWHERE ELSE" | AS-IS (the NEXT block is unchanged) | - |
| S18 | known.c `cc_entry` -> `MkEnd.ctx_before`/`absent_before` | C18 | a MACHINE reading of the byte before a cover span | (b): AS-IS; the CONTROL of the item for positive members ([CTX-SIDES-PRODUCER]); for negative width-1 members a machine reading is [CTX-FACTS-NEG]'s chartered PRODUCER (S15) [r237 N-1] | One question, one primitive |
| S19 | scanedge.c `in_degrees` (`seedtgt[]` from `s1u`/`s1g`/`seedcol`, each `!= d->s0`, its comment "`d->s0` is deliberately NOT marked"), reads at 566 / 596; `collect` (START0); GEN mirror `seed_cell_not_edge_head` (`t == d->s0` exempt) | C19 | opt's own seed-image set; the `s0` exemption assumes the only mid-scan writer writes `s0` where the state already holds `s0` | CONDITIONAL on the image form: WIDEN on BOTH sides as ONE pair (the exemption follows the mid-scan writers, or the pass and the re-derivation disagree: an internal error one way, a missed refusal the other) [r237 N-5] | One question, one primitive |
| S20 | the RE-SEED statement and reply: DOWN `MF_ENTRY_RESEED` (a `mf_walt.entry` value pcrec states, emit_dfa.c 7789; kit-validated window_check.c); UP `mf_wreply.reseed` read as `wr.reseed` (emit_dfa.c 8257, 14552); `table-reseed-decline` | C24 | the down fact "the candidate ... re-seeded at each"; the reply bit, printed by NO record (memfn_sites.c's stderr records: MFMEAS, KSRCTRACE, RANK, MFROUTED, MFPRES, MFWSTMT); site_manifest.tsv has no reseed column | AS-IS under the restatement (E sends nothing on the PF/window site); rev 2's merged row corrected [r237 N-2] | A row checks its own contract |
| S21 | lmwalk.c `lm_next_declines[]` matched by `strcmp(lw->cf_tok, ...)`; the token copied at emit_dfa.c:13380 (`lw->cf_tok = r->tok` in `pcrec_cand_lmwalk_next_cf`, which reads `r->u.pf.scan` two lines later), stored in `PcrecLmwalk.cf_tok` (internal.h) | C22 | a by-name copy of the NEXT rows with `.u.pf.scan` in {OFS, LANDMARK} | CHAIN->TABLE (pre-existing; E no longer adds a NEXT row): PROPOSED register row P-2 [r237 N-10] | Act through the row |
| S22 | FIRST-slot rows `handoff-attempts`, `-entry`, `-unbounded` | C23 | the entry handoff (b) also covers | (b): AS-IS (same S10 site, same statement) | - |
| S23 | the trace records `MFWSTMT` / `MFPRES` (memfn_sites.c, stderr under the trace build) | C25 | MFWSTMT: start/len/verify/core/sets, no `omin`; MFPRES: no `omin`. READ BACK: run_deleg_sites.sh:207 parses MFPRES (check 5 vs c10_presence.tsv; sabotage S1102 anchors it); MFWSTMT feeds the cover-cap sweep's mover prediction (memfn_sites.c comment) | (b): WIDEN: a new field is APPENDED, never inserted, and c10 re-pinned [r237 N-2] | Manifesto principle 9 |
| S24 | the kit-side refusal and floor (named, not edited: the kit's sites, D146): memfn/src/compose.c:676 (`p->omin < 0` refused on a member presence span; also more than one term, a term offset != 0, a window), presence.c:103-105 (floor `max(0, lo + omin)` from the RUN span only), window_parts.c, precheck.c, generic.c, kit.h; `MF_SITE_ABI` 30 (31 at R-55 LC-1a) | C8c | branch B's term is refused here; window spans DO accept `start >= -MF_MAX_BACK` (window_check.c) | (b): NEW-SEAM fact under branch B: a kit SEAM event, `MF_SITE_ABI`'s readers found by grep in that change (D94) [r237 N-2, SITEMAP-3] | Across the kit boundary |
| S25 | emit_dfa.c `req_site_define`: `s->head_max = 0` / `MF_HEAD_MAX_UNBOUNDED` / `(int64_t)k.v` from `req_handoff_k` (1751-1762) | C16b | K as `head_max`: the K statement that crosses the seam | (b): WIDEN under branch A (K's statement moves with the run); AS-IS under B [r237 N-9] | A shape states the inputs it covers |
| S26 | emit_dfa.c `req_landmark_admits` (10317; callers 10379, 12753) and direct `pcrec_bound_negative` readers 8909 (`pf_emit_handoff`'s "K<0 needs a primed machine" internal error), 15523 (`emit_unanchored`'s assertion) | C16b | K's sign and margin outside C16's accessors | (b): WIDEN under branch A (members of the K-sign family, rows 21/30); AS-IS under B [r237 N-9] | Notice siblings |
| S27 | dfa.c `pcrec_dfa_reseed_writes` (4205: `needs_seed || (primed && !declines(RESEED))`; SEED-FACT-ACCESSORS family, 4186); readers emit_dfa.c 8720, 8790 (`pf_emit_ofs_reseed`/`_land`), 10492 (`pf_reseed_can_fire`), 10499 (`pcrec_dfa_scan_state_written`) | C30 | today's ONE home of "does the restart write the state on this machine" | CONDITIONAL on the image form: WIDEN; the ONE fresh-start accessor joins this family [r237 N-4] | One question, one primitive |
| S28 | emit_dfa.c `dfa_seed_can_be_scan_head` (14914; `PCREC_DSITE_SCAN_HEAD` over-answers TRUE on primed machines, 14919; `emit_scan_loop`'s `seedhead`, 14988, `f->entry_set ? f->entry_head : ...`) | C21b | "can the state variable hold a head at loop entry": `dfa_start_is_scan_head`'s "seed partner" (STEP 1.1 split them) | CONDITIONAL on the image form: AS-IS by its over-answer (the image form's mid-scan writes are seed cells, already covered on primed machines); the design REUSES it and adds no third head predicate [r237 N-5] | One question, one primitive |
| S29 | the STAY site: `DELEG_SITE(STAY, MF_OP_SKIP, ADVANCE, MF_TK_SET, DELEG_LOOP, ...)`; `stay_advance` builds a `PcrecAdvance` (set from `stay_set`, member = pcrec's stay-table read, peek/step/cursor/`more`); `dir_fwd_skip`/`dir_rev_skip` emit the entry guard, the accept store and the brace; `emit_stay_table`; site_manifest.tsv row STAY "delegated" | C29 | the kit renders the `while`; pcrec states one SET term and owns the tables, the guard, the view bound, the accept store | E: the seam E rides (new facts down: R-54's per-state STAY/EXIT, walker kind, bound, run bound); `REQ-OPEN R-54` for the kit's form and reply. SHARED: `stay_set` is the one pure-stay answer (register row 52, RM-5) [owner negspan-design] | Across the kit boundary; One question, one primitive |

FORM W (`DfaForm.entry_set/entry_head/entry_dead`, emit_dfa.c 6433-6440, set only by the reverse forms): the tree's
existing "loop entered at a non-`s0` state" member, a SIBLING of E's image form, not extended [r237 N-5].

The seven row x atom enumerations of S5 ask FIVE sets (C3, read at T) [r235 C-3]:
1. dfa.c `dist_accept_walk` (3583): filtered by `seed_cells_live`, plus `s1g` (S4400 plants the UNFILTERED image).
2. dfa.c `pcrec_dfa_s0_fresh` (4395/4402): priming rows reachable from row 0 x 256 bytes, as CONFIGURATIONS.
3. emit_dfa.c `dfa_seeded_entry_can_be_dead` (4675): rows x the classes an accept can see, asking for DEAD cells.
4. emit_dfa.c `unanch_start` (5106), `reseed_cell_accepts` (8743): every row x atom.
5. emit_dfa.c `dfa_form_derive`'s precondition (8) loop (14632-14637): every row x atom plus `s1g`, ATOM-major, stopping
   at the first `seed_cell_not_edge_head` refusal naming (u, row).
Plus `emit_seed_table` (7069, an emission loop), dfa.c `pcrec_dfa_interior_dead` (4292),
`pcrec_dfa_seedcol_has_dead` (4548, the one-fact home of "dead"), `pcrec_dfa_primed` (4562), emit_dfa.c
`dfa_reseed_exact` (9042), `dfa_seed_has_dead` (4607-4613, "one fact, both readers" over `pcrec_dfa_seedcol_has_dead`),
`dfa_seed_can_be_scan_head` (14914-14927, every atom's `s1u`/`s1g`), `cand_from_live_seeds` (4865), `dfa_gstart_dead`
(4727), dfa.c `pcrec_dfa_needs_seed` (4197), and S19's `seedtgt[]` [r237 N-5]. "At least 7" is a FLOOR; C3c counts the
functions reading `s1u`/`s1g`/`seedcol` by SHAPE.

THE START-READER CENSUS, every role E's two forms touch [r237 N-5, r237 lesson]: tests/core/start_readers.tsv @T has
51 rows: BUILD 6, EMIT 6, EMPTY 6, ACCESSOR 6, START0 3, LEGEND 1, REMAP 3, SEED 11, CHECKER 1, ROUTE 1, FACT 7 (C15).
The PER-STATE form reads none of them beyond the image-membership accessor (RM-1, an ACCESSOR row added in its unit)
and adds no start read. The IMAGE form adds one mid-scan WRITER of seed cells (the re-prime at the exit); its readers
are FACT `dfa_s0_reentered`, `seed_cell_not_edge_head`, `pcrec_dfa_s0_fresh(_over_budget)`; REMAP `in_degrees`,
`pcrec_scanedge_dfa`; START0 `collect`; SEED `dfa_seed_can_be_scan_head`, `pcrec_dfa_needs_seed` (through S27). The
other SEED rows (`cand_from_live_seeds`, `dfa_reseed_exact`, `revend_nl_last`, `revend_seed_state`,
`start_pinned_applies`, `cc_entry`, `pcrec_dfa_boundary_start`, `pcrec_dfa_gseed_varies`, `pcrec_dfa_needs_gseed`) and
the six EMPTY rows (`dfa_entry_can_be_dead`, `dfa_gstart_dead`, `dfa_seed_has_dead`, `dfa_seeded_entry_can_be_dead`,
`unanch_start`, `pcrec_dfa_pair_matches_nothing`) ask which cells are seeds or dead at ENTRY, which neither form
changes: NOT TOUCHED, each by that reason. The BUILD 6, EMIT 6, ACCESSOR 6, LEGEND, CHECKER, ROUTE rows and REMAP
`pcrec_minimize_dfa` build, number, print or route the start states, which neither form changes: NOT TOUCHED (RM-1
adds one ACCESSOR row; EMIT `dfa_form_derive` is touched at its skip-selection call only, S16, not as a start read).

Commands (hit counts at T):

- C1 `GG 'pf_open\(|pf_close\(' src/gen/emit_dfa.c`: 10 lines (2 definitions, 4 open + 4 close calls).
- C2 `GS src/gen/emit_dfa.c | sed -n '11642,12120p' | grep -c '\.slot = CAND_SLOT_NEXT'`: 14; `'\.reseeds = true'`: 7.
- C3 `GG 'pcrec_dfa_seed_of\(' src` less internal.h: 9 lines (definition dfa.c:4320 + 8 calls). C3c
  `git grep -n -E '\b(s1u|s1g|seedcol)\b' $T -- 'src/*.c'`: 117 lines in 48 enclosing functions (code AND comment
  mentions: a CEILING; r237 counted 28 code readers). The CODE population of record is C15's census, which
  `start_readers_check.py` keeps complete (it fails on a missing reader); every row of it is disposed below.
- C4 `GG 's0_fresh|facts = \(PcrecDfaFacts' src/opt/dfamemo.c src/ir/dfa.c`: writers dfamemo.c 563/565, reader dfa.c
  `dfact_s0_stale`, reset dfa.c:3700, trace dfamemo.c 262 behind `getenv("PCREC_DFA_BUILD_TRACE")` (218).
- C5 `GG '^\s+\[PCREC_DSITE_[A-Z_]+\]\s*=' src/ir/dfa.c | wc -l`: 10.
- C6 `GG 'pf_reseed_can_fire\(|dfa_s0_reentered\(|pcrec_dfa_scan_state_written\(' src`: compile.c 5 calls.
- C7 `GG 'emit_req_landmark_move\(|emit_req_reentry_use\(|emit_req_handoff_rest\(|pcrec_emit_req_byte_check\(' src`.
- C8 `GG 'req_pres_spans\(' src`: definition + 1 caller; `GG '^DELEG_SITE\(' src/gen/memfn_sites.def`: 12.
  C8b `GS memfn/include/memfn.h | sed -n '786,802p'` (`omin`: negative on the RUN span only, "the kit states no bound
  (int32_t) ... On a member span a negative value is refused"); `GG 'MF_SITE_ABI ' memfn/include/memfn.h`: 30.
  C8c `GG 'omin < 0' memfn/src/compose.c` (676); `GG 'omin' memfn/src/presence.c` (103-105).
- C9 `GG 'rb_look_item|rb_top_back_displaces|rb_zero_item_fin' src/facts/req.c`; `GG 'pcrec_run_omin' src`;
  `GG 'fwd_reentry' src/facts/facts.c` (266-268: `!NO_REQ_HANDOFF && (engine != VM || FORCE_PREFILTER)`, options
  only); `GS memfn/include/memfn.h | sed -n '288,310p;676,688p'`: `MF_RANK_MAX` 32 = "PCREC_MAX_REQ_RUN_SCAN (32
  positions ...)"; `MF_MAX_BACK 8` (no trigger: "CHOSEN: the design names the bound but no value"); `MF_WREACH 4096`
  ("TRIGGER: a pcrec statement past it, refused naming `start`").
- C10 `GG 'MF_H_ON_CAND' src`: 0.
- C11 POPULATION at T (rev 1's, docs/dev/lanes/fliparch_evidence/pop_at_T.tsv, 555 compiles): handoff 202 (primed
  188, unprimed 14), memchr[-bounded] 55, byte-class[-bounded] 42, offset-set[-bounded] 8, run-pinned[-bounded] 6,
  none 242; handoff K 0: 177, K > 0: 9, K < 0: 16 (r237 re-derived every count). Rev 2's "E population 191" counted
  re-seeding NEXT rows on primed machines: it is the population of rev 2's E form, NOT of the restated E (H8).
  C11b (rev 2): entry tests at `s0 == 0` in 296, a NONZERO constant in 17, none in 242.
- C12 built at T: `build/pcrec -p rx --features all -e utf8 -o - --pattern '(?<!.)x'`: `RX_DFA_PREFILTER "handoff"`,
  entry `if (forward_state == 0 && last_accept_position == (size_t)-1)`; NO `_stay` table. In the byte encoding the
  same pattern stamps `RX_DFA_SCAN "cover"`, `RX_DFA_PREFILTER "none"` (C11c).
- C13 built at T: `build/pcrec --features all --emit-facts --pattern '(?<=item )done'`: `RX_REQ_RUN "646f6e65@0"`,
  `RX_REQ_HANDOFF "0"`, `RX_DFA_PREFILTER "handoff"`.
- C14 `GG '"(handoff-reentry|first-memchr-bounded|first-class-bounded)"' src/gen/emit_dfa.c`; `GG 'dfa_reseed_exact\('
  src/gen/emit_dfa.c`: definition (9042) + 1 reader (`pf_dfa_start_set`).
- C15 `GS tests/core/start_readers.tsv`: 51 data rows by role (counts above).
- C16 `GG 'req_k_reentry_sound\(|req_landmark_k\(|req_k_clause\(|req_handoff_k\(' src | wc -l`: 20. C16b
  `GG 'pcrec_bound_negative\(|req_landmark_admits\(|head_max' src/gen/emit_dfa.c`: `pcrec_bound_negative` 8865, 8909,
  8948, 10353, 15523; `req_landmark_admits` 10317/10379/12753; `head_max` 1751-1762 (`req_site_define`), 10183, 12776
  [r237 N-9].
- C17 the declared-table census (appendix).
- C18 `GG 'cc_entry|ctx_before|absent_before|PCREC_DSITE_COVER_ENTRY' src/gen/known.c`.
- C19 `GG 'in_degrees|seedtgt|deliberately NOT marked' src/opt/scanedge.c`: fills 422/424/431 with `!= d->s0`,
  comment 415-418; `GG 'seed_cell_not_edge_head' src/gen/emit_dfa.c`: 14454 (`t == d->s0` exempt), callers 14636/14637.
- C20 `GG 'prefilter_owns_start|pick_skip_states\(' src`: field 6245, the call 14568, definition 5505.
- C21 `GG 'dfa_start_is_scan_head|NOWHERE ELSE' src/gen/emit_dfa.c`. C21b `GG 'dfa_seed_can_be_scan_head|seedhead'
  src/gen/emit_dfa.c`: 14894, 14914, 14988, 15045, 15145, 15289; `GG 'entry_set|entry_head|entry_dead'
  src/gen/emit_dfa.c` (6440, 14988, 15005).
- C22 `GG 'lm_next_declines|cf_tok' src/gen/lmwalk.c src/gen/emit_dfa.c src/core/internal.h`.
- C23 `GG '"handoff-(attempts|entry|unbounded)' src/gen/emit_dfa.c`: CAND_SLOT_FIRST rows.
- C24 `GG 'MF_ENTRY_RESEED|wr\.reseed|table-reseed-decline' src`: emit_dfa.c 7789 (DOWN), 8257/14552 (UP), 12924;
  `GG -i reseed tests/memfn/site_manifest.tsv`: 0 [r237 N-2].
- C25 `GG 'MFWSTMT|MFPRES' src/gen/memfn_sites.c`; `GG 'MFPRES' tests/memfn/run_deleg_sites.sh` (207) [r237 N-2].
- C26 CHECKS THAT BIND, by ANCHOR LOCATION: scratch `anch.py` ($PCREC_TMPDIR/scratch/fliparch3/, rev 2's script
  re-run at T over all 1,707 rows; first `SAB_BEFORE` line, enclosing function in `SAB_FILE` at T; 53 NOHIT/NO-BEFORE
  rows are file-level). Single-site anchors by function: `pick_skip_states` S01, S78; `dir_fwd_skip` S614;
  `dir_rev_skip` S72; `dfa_seed_can_be_scan_head` S4256; `req_site_define` S460, S1420; `req_landmark_admits` S811;
  `pf_handoff_applies` S3405, S1707, S1712; `emit_req_move_open` S3407, S3410, S3411, S470, S809;
  `emit_req_handoff_rest` S1711, S1955, S3406, S471; `emit_req_reentry_use` S808, S3074, S3076;
  `pcrec_emit_req_attempt_reentry` S1702; `vm_emit_retry` S1308; the RETRY rows S598 (cand_rows region 12052); TWO-SITE
  first lines (SAB_COUNT decides): S463 and S3075 (1186 `emit_req_handoff_rest` / 8946 `emit_req_landmark_move`;
  S463's two-line anchor occurs once, at 1186), S1701, S813, S814 (1233 / 8961) [r237 N-9]. `req_pres_spans` S1101,
  S1102, S3048, S3412; `cc_entry` S1130, S1133, S1140, S4301; `in_degrees` S3906, S4132, S4488;
  `pcrec_scanedge_dfa` S3905; `pcrec_dfa_scan_state_written` S4487; `pcrec_build_min_dfa` S4480 (the CALL);
  `dist_accept_walk` S4400; `dfa_seeded_entry_can_be_dead` S4080; `pcrec_dfa_interior_dead` S3950;
  `pcrec_dfa_seedcol_has_dead` S3892; `seed_cell_at` S4483; `pf_emit_ofs_reseed` S4484, S4485; `emit_scan_loop` S227;
  `pf_dfa_start_set` S480 (the CALL of `dfa_reseed_exact`, which carries no anchor), S486-S490 [r237 N-11]. NO anchor
  in `stay_set`, `stay_advance`, `emit_stay_table`, `seed_cell_not_edge_head`, `pcrec_dfa_reseed_writes`,
  `dfa_s0_reentered`, `pcrec_dfa_s0_fresh(_over_budget)`, the three RM-1 joiners' loops. Other checks:
  tests/memfn/site_manifest.tsv (STAY row), tests/memfn/run_deleg_sites.sh (C10, check 5),
  tests/lookaround/run_product_emit.sh + decline_witnesses.py, tests/core/product_check.c, start_readers.tsv +
  `start_readers_check.py`, tests/codegen/cand_rows_check.py, run_dfa_stamps.sh, scripts/emit_sweep.py.
- C27 `GS lib/pcrec.h | grep -o 'PCREC_BIT([0-9]*)' | sort -u | wc -l`: 58; `GS lib/pcrec.h | grep -n 'Bit 55'`:
  "Bit 55 is the kit's (`-fno-kit-size-drop`, R17-b)" (1207). Free indices: 55, 59-63 (six); 55 reserved, so FIVE
  free [r237 N-3].
- C28 (this lane, built at T, 12 compiles, utf8 and byte): `build/pcrec -p rx --features all -e ENC -o F --pattern P`
  for P in `(?<!.)x`, `(?<![^a])x`, `(?<!(?i)[a-z])x`, `(?<![\x{0}-\x{10FFFF}])x`, `\w*(?<=\w\w)\b`, `(?<=ab)z|\bw`,
  parsed by scratch `stay.py` (per state of `rx_forward_next_state`: stay bytes; seed = a value of
  `rx_forward_primed_seed_state`). utf8: non-`s0` seed states stay on 127 / 127 / 52 / 128 / 63 / 62 bytes; byte:
  the first four route to `cover` with no forward table, the last two stay 63 / 62. `grep -c '_stay[0-9]*\[256\]'`:
  0 in all twelve artifacts.
- C29 `GG 'DELEG_STAY|stay_set\(|stay_advance|emit_stay_table' src/gen/emit_dfa.c` (5574, 5588, 10522, 10558, 10587);
  `GS src/gen/memfn_sites.def | grep -n 'DELEG_SITE(STAY'` (67); `GS tests/memfn/site_manifest.tsv | grep '^STAY'`.
- C30 `GG 'pcrec_dfa_reseed_writes\(' src`: dfa.c 4205 + four emit_dfa.c readers.

## Register rows looked up

Search: the register (@T) grepped for every file and function in the site map and for `FLIP`, `seed`, `reseed`, `stay`,
`skip`, `landmark`, `handoff`, `prefilter`, `window`, `decline`, `s0`, `K-SIGN`, `whole_maxoff`, `KIT-VERIFY`,
`MATCH-KNOWN`, `CTX-`, `CAND-SPAN`; WHERE re-verified at T for each match; roadmap areas read by their Ride-along
triggers lines.

| register row | why it matches | disposition |
|---|---|---|
| 1 start-table rows carry their recover/finish action | `cand_rows[]` | NOT CARRIED: neither mechanism adds a recover or finish act. WHERE drift: `cand_rows[]` at emit_dfa.c:11642 at T (row says :10517) |
| 10 signed start offsets (`struct CandRow`; kit spans >= `-MF_MAX_BACK`) | S10/S15 state positions at negative offsets | CONDITIONAL: FIRES if the design states a (b) position below -8 under branch B (the row's own clause "a lookbehind locate wider than 8 bytes also needs the KIT's shape widened"; its kit half is [MEMFN-UNBOUNDED-SPANS]); NOT CARRIED otherwise. No unit adds a `CandRow` column any more (RM-3 withdrawn). TRUNCATION, with premises: each stated position is its own conjunct, so stating fewer weakens the filter and rejects no match; the CORE rule holds per position. `MF_MAX_BACK` (8) bounds window terms and states NO trigger (rev 2 quoted `MF_WREACH`'s trigger for it) [r237 N-2]. A cut is licensed by D161 add. 4 (pcrec chooses WHICH sub-problem it sends) and must be VISIBLE (memfn_sites.c's "a statement past one is pcrec's defect, never truncated" binds statements actually sent; [MEMFN-UNBOUNDED-SPANS]' charter: "any omission ... is a stated visible reason, never a silent drop"). Under branch A the bound is the run's own, PCREC_MAX_REQ_RUN_SCAN (32 positions), and today's join clips CONSUMED positions first ([L3-BACK-CLIP], [L3-RUN-CAP]): still sound, but the landmark can leave the run [r237 N-2]. WHERE drift: `struct CandRow` at :6142 (row says :5831) |
| 21 one home for "where the search resumes after a failure" | S9, S12, S26 | CONDITIONAL, RIDES FIRST (RM-4) on seam branch A (a second re-entry form) or a pcrec-emitted check between hit and move. The peek is no longer part of E (it is a kit FORM question under R-54, or K88's own fix): NOT a condition here [owner negspan-design]. A-SEAM's step precedes it (dense_hit_arch.md). NOT CARRIED under branch B |
| 22 one declared rule for the asking CADENCE | rev 2 placed E's narrowing here | NOT CARRIED [r237 N-10, REGISTER-3; owner negspan-design, flip-recovery-bar]: E's skip-or-step choice is the KIT's row (R-54 (2), D157), not pcrec's cadence ("at this hit, ask the site, or run the next attempts unasked?"); (b) changes what is stated, not when the site is asked. No narrowing of either mechanism is designed ahead of data: a losing regime goes to the owner first, and only then could a narrowing become a row (of R-54's table for E; of row 22 if a (b) admission were ever proposed) |
| 24 one "stated, bounded, value" for the offset-bound family | branch A makes K `whole_maxoff`-based (S9, S11); (b)'s positions are item offsets | CONDITIONAL [r237 N-10]: "the rest of the family at its own next touch": RIDES with RM-4 under branch A (its `ReqRun.whole_maxoff` tests are touched); NOT CARRIED under branch B (K is `PfBound` already, done 1c26d77ea; the item's offsets are not `RbSet.off[]`) |
| 30 NOTED: the landmark-move emitters re-test K through one predicate (the K-SIGN family, nine sites at L3) | S9, S11, S25, S26 | CONDITIONAL with RM-4 (branch A or a pcrec-side check). E: NOT CARRIED (the restated E touches no K site; rev 2's "WIDEN under E" withdrawn) [r237 N-9, REGISTER-2] |
| 40 presence.c `kit_pres_picks` replaced by the table it second-guesses | H7 widens the presence statement those picks read | NOT CARRIED: a kit row; H7's request names it |
| 47 one deny mechanism at the seam | branch B is an MF_SITE_ABI event; a kit-side deny for R-54's row would be a kit bit (bit 55's precedent) | CONDITIONAL: fires on branch B (the layout event) or a second `MF_D_*`/kit deny bit (H9); serialised with [FLAG-DEMOTE] as the row says |
| 48 the renderer interface leaves the public structs | presence fields | NOT CARRIED: branch B adds a term kind, not a renderer field |
| 52 one "is this edge a pure stay" question (WHERE `stay_set`, `pick_skip_states`, `cand_from_escapes`, `dfa_reseed_exact`, `dfa_s0_reentered`; scanedge.c; known.c) | E states STAY per state (`stay_set`) and retires `pick_skip_states` (S16, S29); the image form touches scanedge.c | RIDES FIRST (RM-5): "any other change to those readers" fires [r237 N-10, REGISTER-4]. Rev 2's PROPOSED WHERE CORRECTION stands: `dfa_s0_reentered` tests an edge INTO `s0` (`tr[c] == s0`), not a member |
| 6a name each `Job`/`Ctx` field's writer and readers (trigger "the next feature that adds an emitter-to-driver flag", H-FLAGS) | S8's `pcrec_dfa_scan_state_written` is an emitter-written answer the driver reads | NOT CARRIED: no new flag is added; under the image form S8's existing answer widens, which is row 6c's shape (below) and H-FLAGS' "declared extension shape" [r237 N-10] |
| 6c NOTED: emitter facts read back by the driver | S8 | CONDITIONAL on the image form [r237 N-10, REGISTER-8]: rev 2's noted-deviation proposal P-1 is WITHDRAWN: by the guide's test (tier 1 (e): "SMALL means it touches one site, adds no new reader of another unit's structure, and changes no seam") the widened edge spans emit_dfa.c (three functions), compile.c (five calls) and scanedge.c, so it is not small and cannot be a noted deviation. And `pf_reseed_can_fire` reads the row's `.u.pf.reseeds`/`.entry_first`, so a dfa.c machine fact alone cannot replace it. Under the image form the design must land the correcting move FIRST (the population stated by the planner from machine facts AND the row's declared fields as data: row 6c's TARGET, "a ONE-WAY hand-off from planner to emitter") or keep the image form out (H5) |

Roadmap areas, each by its Ride-along triggers line (`GS docs/design/stream/roadmap.md`):
- A-SEAM ("[CAND-SPAN] (the fixed-span card field); [GIVEUP-DIFF]; [START-DENSE]; [REQ-PAST-LAST]; [KIT-VERIFY];
  [MATCH-KNOWN]; ..."): no unit adds a `CandRow` column now. FIRES on [KIT-VERIFY]/[MATCH-KNOWN] if `flip-verify-home`
  homes (b) there; then A-SEAM's step RIDES FIRST. [CAND-SPAN] [r237 N-10, REGISTER-1]: [CAND-SPAN]'s fact is "per-
  offset byte set at a fixed offset from the found byte"; its WITNESS names kit request R-53 ("Main's side of kit
  request R-53 ... is this row, built when the kit's design names the fact"). (b) is the SAME fact shape at NEGATIVE
  offsets from the found byte (D172 signed start, D187 sets): one statement shape, two uses. Disposition: (b) does not
  build [CAND-SPAN]'s card field (trigger not met), but JOINS its fact: the design states (b) in [CAND-SPAN]'s shape
  with a signed offset, and H7 names R-53 so the kit answers whether (b)'s statement is R-53's per-position byte-set
  statement read as a CHECK (no second per-offset-span path, goal 1). R-54 composes R-53 at k = 1 too, so both
  mechanisms of this note land on R-53's vocabulary.
- A-SKIP ("[CAND-SPAN]; [OPT-3-RUNEND]; [OPT-5-PERIODK]; [OPT-NEG]; [FIND-BOUNDARY-SIDE]; [VM-CLSMASK]; [EDGE-STAMP];
  [MEMFN-SKIPSWITCH] (Boonies); new [OPT-SIMD] skip forms"): E's seam (the STAY row) is A-SKIP's WHERE, and two of its
  triggers ([OPT-NEG], [OPT-3-RUNEND]) are [CLASS-RUN-SKIP]'s other instances. NOT CARRIED as a ride-first: A-SKIP's
  next step (P-d's SKIP part) has prerequisites P-b and [VMREC] step (b) ([VMREC] STATE:deferred at T). Its next step's
  rule binds R-54's design: field names "co-designed with [CAND-SPAN]'s span fact". [MEMFN-SKIPSWITCH] does not fire
  (no run-time switch) [owner negspan-design].
- A-KIND ("any [MEMFN] request that touches site kinds ([MEMFN-REGIME], [MEMFN-POSCOST]); ..."): R-54 states a
  WALKER KIND (forward DFA state, hosted-DFA seed state, VM class loop, priming walk). CONDITIONAL: if the kit keys its
  row on `MF_SK_*` consumer kinds the trigger fires on R-54 (the kit's design, D146); H7 (b) states no kind: NOT CARRIED
  for (b) [r237 N-10].
- A-DFATOP (triggers "[OPT-REVEND]; [REVBLOCK-VIEW]; [OPT-ENDTERM]; [OPT-3-RUNEND]; [ENG-ABS-CARET]; [OPT-ENDWIN-ENC];
  [EDGE-STAMP]"): WHERE includes `emit_scan_loop` and `dfa_form_derive`'s forms. NOT CARRIED: no trigger is this
  feature; [CLASS-RUN-SKIP]'s [OPT-3-RUNEND] instance meets it when THAT instance is wired [r237 N-10].
- A-POSDOM (triggers "[DEC-POSDOM] (the row itself); [K50-DD12AI-MANIFEST]; [UTF-EXTENT]; [START-D1]; [START-D2B];
  [OPT-ENDWIN-ENC]"): WHERE includes emit_dfa.c:14554 (K50 site 2's `start++` loop inside `dfa_form_derive`, beside
  S16's call at 14568) and `pcrec_emit_start_zero`. NOT CARRIED: no trigger met; the delegation edits the skip
  selection's call, not the loop. Row 30's corrector [r237 N-10].
- H-SITES ("[LANDWALK] (`LMHIT`); [CAND-SPAN] (if its span is a new site term); [KIT-VERIFY]; [MEMFN-ENTRYSINK];
  [MEMFN-PAIRSTOP]; new [OPT-SIMD] sites"): branch B adds a site TERM (a cross-part event with the kit); R-54 may add a
  site row or widen STAY (the kit's). CONDITIONAL on either; RIDES with that event.
- H-ABI ("Every byte-moving change; ..."): FIRES at each landing that moves bytes (D207: program-only bytes re-pin (B)
  at the same abi; an abi step only if a stamp value or interface byte moves, H10).
- A-PLAN ("...; any R-n that changes how a site is chosen"): R-54 changes how the STAY site's states are chosen: FIRES
  for R-54 (the kit's planning face takes the skip-or-step row); for (b) only if the kit's H7 answer changes the PRE
  pick.
- H-COUNTS ("...; the next change that re-pins any of them"): FIRES at each landing; H8's census is that re-pin's input.
- A-HYB: fires only if U-a moves hybrid bytes (H8); NOT CARRIED otherwise.
- H-FLAGS: see row 6a.

checkers.md open rows ("3d-B / 3d-D: open questions" REVISION 12.4, 11 rows; 4 `refactors-first` and 5
`unmeasured-movers` are U3's own, settled by U3's landing) [r237 N-10]:
- 1 `walk-short-move` (on `s0-fresh`): NOT CARRIED (E restated moves no restart; its image form widens `s0-fresh`
  but adds no ADMIT move rule).
- 2 `pinned-reach` (`pf_emit_ofs_land`): NOT CARRIED (untouched).
- 3 `seeded-k-neg`: NOT CARRIED (E touches no K); under branch A, H2 reads it.
- 6 `en-or-fresh-row`: CONDITIONAL on the image form (H3 states whether image-wide `s0-fresh` and EN can differ).
- 7 `scope-assert-site` (`dfa_form_derive`'s C-B1): NOT CARRIED (the delegation edits the skip call, not the
  assertion).
- 8 `s0-fresh-charge` (TRIGGER "a bench cell or a C-1 mover that reads `s0_fresh=budget`"): CONDITIONAL on the image
  form (a wider walk re-reads the budget, H3); it moves the fact's value on budget machines, so it never rides a
  byte-identical unit [r235 C-5].
- 9 `hat-reseed-premise`, 10 `reseed-kind`: NOT CARRIED (no hat row, no NEXT row touched) [owner negspan-design].
- 11 `seeded-edge-fire`: CONDITIONAL on the image form reaching seeded (unprimed) machines (H5).

Rows the note PROPOSES (register columns: remodel; shape (rule); where; event; size and gate; deletes):
- P-1 WITHDRAWN (see row 6c) [r237 N-10].
- P-2 [r237 N-10, REGISTER-9, AGG-6]: REMODEL `lm_next_declines[]` reads the NEXT row's scan class instead of a name
  list (carry the row's `.u.pf.scan`, or the row, in `PcrecLmwalk` instead of `cf_tok`; `st->detail` and the dump keep
  the token); SHAPE "Act through the row" (K84's rule); WHERE lmwalk.c 215-225, emit_dfa.c:13380
  (`pcrec_cand_lmwalk_next_cf`), internal.h `PcrecLmwalk.cf_tok`; EVENT a NEXT row with `.u.pf.scan` in {OFS,
  LANDMARK} added, or a row's scan class changed (E no longer adds one); SIZE S, no-mover with byte identity; DELETES
  the name list and its strcmp.
- P-3 not proposed (one statement point for left context): D168 add. 4 already names ONE producer; (b) joins it.
- P-4 [r237 N-10, REGISTER-9] withdrawn as a row: RM-1 is a unit of this feature under both of E's forms (it has a
  fourth caller), so no conditional register row is needed.

"Revisit when" triggers of D-rows naming a site (grep decisions.md for `pf_open`, `s0_fresh`, `decline_rows`,
`emit_req_landmark_move`, `req_pres_spans`, `rb_look_item`, `pick_skip_states`, `stay`, `known.c`, `req.c`): D168's
(not met); D191 add. 3's un-do triggers ([L3-CONS-REENTRY] met by branch A); D169's ([MEMFN-SKIPSWITCH], not met);
D195's (not touched); D13 has no revisit line (its reverted relative rule is the hazard R-54's row reads).

## Remodels that land first

Every unit is gated by THE GATE (the owner's speed half, architecture.md tier 1: "no existing regex should get slower";
byte-identical emitted code is the proof): instrument scripts/emit_sweep.py ([BSWEEP]; its argv streams under
`--features all`, the facts stream, the `--list-*` dumps) run at BOTH bases (`--extra='-e utf8'` or the start arms at
both bases: the argv streams carry no `-e`, and C12/C28's witnesses are utf8 compiles) [r237 N-8, FIRSTUNIT-3], with
the deny arm `-fno-long-lookaround-dfa`, plus the non-byte checks named per unit. Small refactors ride the build go
(D191 add. 2). Rev 2's RM-3 (the NEXT block's entry as a row column, five readers) is WITHDRAWN: the restated E opens
no NEXT block outside `s0` [owner negspan-design; r237 N-4, N-5, N-8 resolved by withdrawal, see the report].

- RM-5 (S29, S16; register row 52) [owner negspan-design, r237 N-10]. ONE "is this edge a pure stay" primitive:
  `stay_set` (or its successor in dfa.c beside the machine) answers it; the inline self-loop tests route through it
  (`pick_skip_states`'s per-class `tr[cl] == i` count; `cand_from_escapes`, `dfa_reseed_exact`, scanedge.c and known.c
  as row 52 lists them, each where its question IS a pure stay). Lands for BOTH forms of E: the per-state STAY fact
  R-54 asks for is this primitive's answer. Gate: no-mover, byte identity ("today `tr[s][c] == s`"). Size M (the
  row's). Checks that bind: S01, S78 (`pick_skip_states`), S614 (`dir_fwd_skip`), S72 (`dir_rev_skip`), S480/S486-S490
  (`pf_dfa_start_set`, if `dfa_reseed_exact` joins), S3906/S4132/S4488 (`in_degrees`, if scanedge.c's test joins),
  and known.c's anchors in whichever function holds its pure-stay test (C26's script re-run on that function at the
  join; row 52 names known.c by file only); `stay_set` and `emit_stay_table` carry NO anchor: the design
  names one (e.g. the primitive answering "stay" for a dead edge, against a stay-skip witness). Separable: yes (no
  answer or byte moves). Deletes: the inline self-loop tests.
- THE M2.1 DELEGATION (S16; R-54 (3)) is [CLASS-RUN-SKIP]'s unit, NOT this note's: "the delegation of the existing
  M2.1 site first (byte-identical or a declared mover list), so `pick_skip_states` and its 192 rule retire into the
  row". It lands BEFORE E's wiring (E is the row admitting states the 192 rule declines). Gate: a kit ROW event (D146)
  if the vocabulary carries the per-state facts, a kit SEAM event (`MF_SITE_ABI`) otherwise; byte-identical or a
  DECLARED mover list (R-54's words). This note names only its pcrec side: the facts down (Seams) and the checks that
  bind pcrec's code (S01, S78, S614, S72; site_manifest.tsv STAY; run_deleg_sites.sh C10; `dfa_form_derive`'s
  internal error (b) "state %d carries both a stay skip and a scan edge", which reads `f->skip[]` and must read the
  kit's reply instead). `REQ-OPEN R-54` [owner negspan-design].
- RM-1 (S5) [r237 N-6]. THE PLAIN SEED-IMAGE ITERATOR over (row, atom, cell) beside `pcrec_dfa_seed_of`, with ONE
  opt-in (the `\G` family, `s1g`), and the image-MEMBERSHIP accessor "q is in the seed image" (named so; it answers
  membership only, never freshness [r237 N-4]) in the SEED-FACT-ACCESSORS family (dfa.c:4186). Its fourth caller is
  E's walker-kind fact (both forms). JOIN AT BYTE IDENTITY: `unanch_start`, `reseed_cell_accepts`, `dfa_form_derive`'s
  precondition (8) loop. NO filter (live, reachable, class mask, dead) enters ahead of the caller that asks it: each
  enters in the change that joins that caller and deletes its hand loop ("dead" and "live" already have one-fact
  homes, `pcrec_dfa_seedcol_has_dead`/`dfa_seed_has_dead` and `seed_cells_live`). DO NOT JOIN in this unit:
  `dist_accept_walk`, `pcrec_dfa_s0_fresh`, `dfa_seeded_entry_can_be_dead`, `pcrec_dfa_interior_dead`,
  `pcrec_dfa_seedcol_has_dead`, `dfa_seed_has_dead`, `dfa_seed_can_be_scan_head`, `cand_from_live_seeds`,
  `dfa_gstart_dead`, `dfa_reseed_exact`, `emit_seed_table`, scanedge.c `seedtgt[]` (each asks a different set or rides
  a pass of its own). ORDER: the joiners iterate row-major (the two emit-side proofs) and atom-major with `s1g`
  interleaved (precondition (8)); bytes do not depend on order, but precondition (8)'s internal-error text names the
  FIRST failing (u, row): the iterator states its order and the design keeps (8)'s, or declares the text change.
  Size S. Checks: the joiners carry NO anchor (S4130 at 14512 and S4252 at 14648 lie outside the loop at
  14632-14637), and precondition (8) is an internal-error re-derivation that never fires on a valid compile, so the
  gate is blind to a wrong join there: the design names a PLANT PER JOINER (e.g. the iterator dropping `s1g` against a
  primed `\G` witness for (8); a live-filtered `reseed_cell_accepts` against S4484's witness) [r237 N-6]; the
  non-joiners' anchors S4400, S4080, S3950, S3892, S4256 stay put; start_readers.tsv + `start_readers_check.py` (an
  ACCESSOR row for the accessor). Separable: yes. Deletes: the three joiners' hand loops.
- RM-2 (S6) [r237 N-7]. CONDITIONAL on E's IMAGE form. THE FRESH-START WALK'S TARGETS ARE THE CALL'S: `{s0}` at the
  existing call (byte-identical), the target reads at dfa.c 4402 (the per-target test) and 4353/4362 (`d->s0 < 0`)
  routed through the call's set. Whether the image form needs ONE set-wide answer or a PER-TARGET answer (a walk per
  image state, or one walk returning per-target bits) is a budget and shape decision H3 owns; RM-2's wording does not
  pre-empt it. `s0-fresh-charge` does NOT ride (checkers row 8). Size S. Checks: S4480 (the CALL), product_check.c (the
  value: the route of record; the trace's `s0_fresh=` field is printed only under the environment variable
  `PCREC_DFA_BUILD_TRACE`, which emit_sweep does not set, and exporting it would move every DFA compile's stderr tally
  pins, so it is NOT named as a gate) [r237 N-7], the RESEED decline witnesses. NO plant inside
  `pcrec_dfa_s0_fresh`/`_over_budget`: the design names one. Separable: yes. Deletes: the `s0`-only target spelling.
  THE PER-STATE FRESH-START FACT the image form reads is E's own record change (a unit of the feature), with ONE
  accessor in the SEED-FACT-ACCESSORS family that every reader of "is q a fresh start" goes through: S27's
  `pcrec_dfa_reseed_writes` composes from it, S7's decline is its per-machine read (the budget exit) [r237 N-4]. Its
  three generic writers go to the design [r235 C-5]: the reset in `build_dfa_body` (dfa.c:3700), dfamemo.c
  `dfa_copy`'s `*dst = *src`, and `pcrec_scanedge_dfa`'s state remap (scanedge.c:891-895, after `s0_fresh` is
  computed; S3905 anchors there).
- RM-4 (S9, S11, S25, S26; register rows 21 + 30, row 24 under A; A-SEAM's step first). CONDITIONAL on seam branch A or
  a pcrec-emitted check between hit and move (the peek removed: E's) [owner negspan-design]. The resume question's one
  slot before a second form; row 30 corrected with it. Size M. Checks that bind, EVERY anchor in rows 21/30's WHERE
  functions by location (C26) [r237 N-9]: `emit_req_handoff_rest` S1711, S1955, S3406, S471, S463 (1186), S3075,
  S1701, S813, S814 (the last four two-site, SAB_COUNT decides); `emit_req_landmark_move` the same two-site rows;
  `emit_req_move_open` S3407, S3410, S3411, S470, S809; `pf_handoff_applies` S3405, S1707, S1712;
  `emit_req_reentry_use` S808, S3074, S3076; `pcrec_emit_req_attempt_reentry` S1702; `req_landmark_admits` S811;
  `req_site_define` S460, S1420 (S25); `vm_emit_retry` S1308 (row 21's VM retry); the RETRY rows S598. Separable:
  yes (no-mover, row 21's own gate).
- RM-7 (S15) [r237 N-1]. CONDITIONAL on seam branch B, or ANY pcrec-side placement of the item (gen reading the item
  rather than the run). D168 add. 4's second-reader event: the item's assembly moves req.c -> desc.c and the item
  becomes a stored fact ("Not stored as a fact until a second reader exists"; [LOOK-STARTSET] restates the trigger).
  [CTX-SIDES-PRODUCER] (scheduled) is the same second reader: whichever lands first owns this unit and the other joins
  it. Gate: no-mover (the run walk's output and every emitted byte identical; `--emit-facts` may gain the stored row,
  a listing change named by the unit). Size S-M. Checks: the req.c item tests (tests/lookaround: the L1-L3 corpora and
  the D27 cell's declared tables); the sabotage rows anchored in `req_pres_spans` (C26), which would read the stored
  fact. Separable: yes.
  Deletes: req.c's private statics for the item.
- THE ITEM'S SHAPE CHANGE (S15 WIDEN) is the FEATURE's, not a remodel [r237 N-1]: a SUPERSET form (a per-offset union
  marked not exact, e.g. `(?<=ab)c?d` across the `c?` gap) and, if the design takes negative members, an absent cell.
  Event: "(b)'s design adopts a union or a negative member" (D168 add. 4's "until a reader needs them"). Its generic
  writers and readers, for the design: `rb_look_item` (writes `lg`/`rg` exact runs), `rb_zero_item_fin` (`rr_cat`
  into the run), every reader that assumes an exact term (the run walk's meet, `cover`'s exact-only read).

Speed gate for the FEATURE: (b) moves bytes on at least the 202 handoff patterns (C11); E's population is H8's census
(rev 2's 191 was its old form's). Each carries the timing check under the RULED bar (H6).

## The general form and its siblings

THE GENERAL FORM. A walk of the hosted DFA is sped up by two separable facts, each stated by the compiler and never a
lookaround special case:
1. WHERE THE WALK MAY SKIP (E) [owner negspan-design]: a walker in a state (or a set of states) that stays on byte set
   STAY may skip to the first byte in EXIT, the complement. That is the CLASS-RUN SKIP ([CLASS-RUN-SKIP]), one
   mechanism in five places (the M2.1 DFA stay skip, (E), [OPT-3-RUNEND] (a), [OPT-NEG], [PRIME-SPAN]); R-54 is
   R-53's k = 1 find with S_0 = EXIT, composed, not a second finder. pcrec states facts (STAY/EXIT, walker kind,
   bound, run bound) and keeps the boundary transition; the kit owns the site and the skip-or-step row (D146, D157).
   (E)'s members: (i) PER-STATE: a seed state's own self-loop (today's STAY skip, at states the 192 rule declines:
   C28); its soundness is the stay table itself plus the exclusions pcrec already applies (accept varies by class,
   scan-edge carrier, the prefilter-owned `s0`, the D11 view bound). (ii) IMAGE (CONDITIONAL): the walker stays
   inside the seed image (non-accepting states holding only lookbehind context) on bytes that keep every image state
   inside it, and at the exit re-primes (the spike's jump-and-re-prime); its soundness is Lemma S0 generalised to the
   image (H3). Rev 2's E ("the NEXT block opens at every fresh start") was form (ii) built as a second "leave state q"
   mechanism on the NEXT block, beside STAY: the aggregation this step exists to stop.
2. WHICH CANDIDATES CAN BEGIN A MATCH ((b)), stated as a PATTERN fact: "every match whose landmark (pattern position
   P) lies at c has s[c+d] in S_d", for d at signed offsets from the landmark. Each S_d is D168 add. 4's term: EXACT
   today; a SUPERSET (union) and an absent cell only when (b)'s design needs them (S15) [r237 N-1]. Independent of K,
   of priming and of how pcrec re-enters. It is D168's ITEM placed at the landmark's coordinates; the machine reading
   (known.c's `cc_entry`; the spike's pv[]) is its CONTROL for positive members and, for negative width-1 members,
   [CTX-FACTS-NEG]'s chartered machine PRODUCER. pcrec's re-entry staying sound given the fact (restart theory §1.4)
   is pcrec's OBLIGATION (H2), not a property of the fact.

The decision family it joins, at T: the in-loop skips (`DELEG_SITE(STAY/EDGE/VMSPAN/VMSTRIDE)`, one `PcrecAdvance`,
A-SKIP's kit half) with `pick_skip_states` as pcrec's choice and scanedge.c as the other shape analysis; FORM W
(`DfaForm.entry_set`: a loop entered at any state) as the image form's sibling [r237 N-5]; the NEXT rows' restart and
the FIRST-slot handoff rows (untouched by E now); the decline table (S7); the kit's landmark statement (S10) and the
left-context item (S15); the control readings (S18); [CAND-SPAN]/R-53's per-position byte set (both mechanisms state
facts in its shape).

Planned rows that extend the same shape:
- [CLASS-RUN-SKIP] (STATE:started): E is its first consumer; [OPT-NEG], [OPT-3-RUNEND] (a), [PRIME-SPAN] are the next.
  Each states the same facts (STAY/EXIT, walker kind, bound); the shape fits all five by R-54's own list.
- [CTX-SIDES-PRODUCER] (scheduled): the cover's machine reading read from D168's producer; the same second reader as
  (b) under branch B (RM-7).
- [CTX-FACTS-NEG]: K1's negative width-1 lookbehinds are its scope. Under the restatement K1's walk-stuck cells are
  E's (C28), so (b) need not take negatives; if it does, (b) IS the row's client and its trigger fires (and the
  owner's "Negative lookarounds only veto at FINISH", 2026-11-06, is crossed: H1).
- [KIT-VERIFY] / [MATCH-KNOWN] / D161 add. 16: branch B's shape is add. 16's context span, homed [MATCH-KNOWN] behind a
  census: owner question `flip-verify-home` [r237 N-1].
- [REQ-LOOKAROUND]: (b) on positive lookbehinds is its unbuilt "span check" half.
- [LOOK-LOCATE]: the same item used to SEARCH; one producer, one statement path.
- [L3-CONS-REENTRY] / [L3-BYTE-LANDMARK-WIN] / [L3-BOUNDED-RUN-REFINE]: seam branch A.
- [CAND-SPAN]: the positive-offset use of the same per-position fact (register section).
- [OPT-A]: the byte pick and memchr2/3; untouched.

Unlocks, each with its trigger:
- U-a: the VM attempt loop and the VM hybrid read the same S10 statement, so their bytes may move with (b). TRIGGER:
  H8's census naming a VM mover.
- U-b WITHDRAWN (it widened the NEXT rows; the restated E does not) [owner negspan-design].
- U-c: [LOOK-LOCATE] as a kit choice over the same item. TRIGGER: its own (a bench cell whose rarest bytes sit in a
  lookbehind).
- U-d: the other [CLASS-RUN-SKIP] consumers read the same per-state facts from RM-5 and the same seam. TRIGGER: each
  instance's own row ([OPT-NEG], [OPT-3-RUNEND], [PRIME-SPAN]) under R-54's row.

## Seams

| seam | writer | readers | facts down | facts up | new calls and their layer direction | text round trip |
|---|---|---|---|---|---|---|
| pcrec -> kit, the PRE site (MODULE seam, D146). Contract: memfn.h `mf_site` / `mf_wspan` / `pspans`; binding tests tests/memfn/site_manifest.tsv, run_wreply.sh, run_deleg_sites.sh (check 5 parses MFPRES) | `req_pres_spans` (one writer) | the kit's presence renderers; both uses (entry, re-entry); `kit_pres_picks` (row 40) | today: members at offset 0, the run at start 0 with `omin` (negative on the RUN only). (b) ADDS one of two shapes, both ONE span from ONE producer (`context-producer-home`): BRANCH A, the run uncut into the lookbehind (bound PCREC_MAX_REQ_RUN_SCAN, 32 positions, consumed-first clip today; the reply is the run's position 0, so K becomes `whole_maxoff`-based: S9, rows 21/30/24); BRANCH B, terms at negative offsets with the landmark kept as offset 0 (the ruling's and D161 add. 16's coordinates): refused today on a member span (compose.c:676), a kit SEAM event (`MF_SITE_ABI` 30, 31 at R-55 LC-1a; readers by grep in that change). Each position carries its set (exact, or a union marked not exact) and the core rule; any position not sent is a stated, visible omission (D161 add. 4 licence) | the ASSIGNed position (B: the least hit at or after `lo` whose stated positions hold; A: the run's position 0, `max(0, lo + omin) <= c`); a miss = NOMATCH | none new | THE ADDED FACT: yes (pure data). THE SITE'S FRAME: no (C hooks, host pointers, callbacks). TODAY'S TEXT: MFWSTMT/MFPRES omit `omin`; the design APPENDS the new statement and `omin` (MFPRES is parsed by run_deleg_sites.sh:207, S1102: append, never insert; re-pin c10) [r237 N-2] |
| pcrec -> kit, the STAY site (MODULE seam, D146; site_manifest.tsv STAY "delegated") [owner negspan-design] | `dir_fwd_skip`/`dir_rev_skip` via `pcrec_memfn_advance_site` (`PcrecAdvance` from `stay_advance`) | the kit's generic ADVANCE (memfn/src/generic.c); under R-54 the kit's class-run site and its skip-or-step row | today: ONE SET term (the stay set) for each state pcrec CHOSE, plus peek/step/cursor/`more` hooks, stride 1, `MF_SPAN_UNBOUNDED`. E ADDS (R-54's list): STAY/EXIT per ELIGIBLE state (every state pcrec's soundness exclusions admit, not the at-most-4 it chooses today), as a 256-entry table and a short byte list where |EXIT| <= 3; the walker kind (forward DFA state, hosted-DFA SEED state, and under the image form "seed image"); the bound (D11 rule 1, the view's n-1, carried in `more` today); unbounded or {n,m}. The facts the kit's row may read for regimes (D13's reverted live-fraction rule is the known hazard; the census's run-length histograms, R-54 (2)) are the kit's to ask for | REQ-OPEN R-54: which states the row chose (pcrec emits each chosen state's stay table, entry guard and accept store, and its form-time check (b) reads the chosen list) | none new (gen states facts; the kit renders) | THE FACTS: yes (256-bit sets, a kind enum, bounds). THE FRAME: no (hooks). TODAY'S TEXT: none for the STAY statement (no trace record names it): R-54's design says whether the reply needs one (principle 9) |
| facts -> gen, the left-context item (LAYER, one way) | req.c `rb_look_item` (ONE producer, D168 add. 4); [CTX-FACTS-NEG]'s machine producer for negative members if taken | TODAY gen reads only the RUN (`req_pres_spans` reads `pcrec_fact_req_whole_run_stated`); under branch B or any pcrec-side placement gen reads the ITEM, the second reader (RM-7) [r237 N-1] | per-offset sets at signed offsets | none | gen reads facts (down) | `--emit-facts` row for the stored item (after RM-7); the spike's pv[] is not an artifact |
| ir -> gen, the machine facts (LAYER, one way) | dfa.c (`PcrecDfaFacts`; the seed-image accessor RM-1; the pure-stay primitive RM-5; the image form's fresh-start record) | emit_dfa.c through accessors | the seed image; per-state stay sets; (image form) the fresh-start fact | none | gen calls ir accessors (down) | the trace line (`s0_fresh=`'s generalisation, image form only) |
| gen -> driver -> opt, the "state written mid-scan" population (existing back-flow, row 6c) | emit_dfa.c `pcrec_dfa_scan_state_written` | compile.c (5 calls) -> scanedge.c precondition (8) | "the reseed can write the state mid-scan" | - | UNCHANGED by the per-state form (a stay skip writes no state). The image form adds a second writer: NOT small (row 6c), so its correcting move lands first or the form stays out (H5) | n/a; the form-time check `seed_cell_not_edge_head` |
| the RE-SEED statement (DOWN, `MF_ENTRY_RESEED` on `mf_walt.entry`) and reply (UP, `mf_wreply.reseed` read as `wr.reseed`) [r237 N-2] | DOWN: emit_dfa.c 7789 (pcrec); UP: the kit | DOWN: window_check.c; UP: `dfa_form_derive`'s hard error, `next_keys[]` | "the candidate ... re-seeded at each" | "the matcher re-seeds at each candidate" | none (AS-IS: E sends nothing on the PF/window site under the restatement) | DOWN: printed by MFWSTMT's entry-name table; UP: NO text form today (no record prints it; site_manifest.tsv has no reseed column) |

Alternative the design may weigh for (b), not the leaning: the kit's `MF_H_ON_CAND` (0 uses in src, C10) would run a
pcrec body per hit: a METHOD across the seam, against D157.

## What is deleted

- RM-5: the inline self-loop tests (row 52's "deletes"). THE M2.1 DELEGATION ([CLASS-RUN-SKIP]'s unit): `pick_skip_states`,
  its 192 rule (`bestcnt = 191`) and its 4-state cap leave pcrec; the `skip[4]` choice becomes the kit's reply.
- RM-1: the three joiners' hand row x atom loops. RM-2 (image form): the `s0`-only target spelling. RM-4 (if it fires):
  row 21's three resume spellings, row 30's deviation. RM-7 (if it fires): req.c's private item statics.
- NOT BUILT, by the restatement: rev 2's RM-3 (an entry-selector column on 14 NEXT rows and five rewired readers),
  U-b, the peek inside E, the P-1 deviation. That is the simplification the owner's ruling buys: one skip mechanism
  for "stay in q", not a second one on the NEXT block [owner negspan-design].
- P-2 (at its event): `lm_next_declines[]` and its strcmp.
- The feature: nothing else in pcrec; it PREVENTS a second left-context producer ((b) reads D168's item) and a second
  per-position fact path ([CAND-SPAN]/R-53's shape).

## What the design step must decide

- H1 (S10, S15): (b)'s definition as a pattern fact: the window's extent for K > 0 (9 at T) and K < 0 (16); how the
  item is placed at the landmark's coordinates (the spike's restart-relative rule was WRONG at k = 1, `(?<=ab)c?d`);
  the item's SUPERSET form and its absent cell (D168 add. 4's "until a reader needs them"); whether negative width-1
  lookbehinds are taken (then [CTX-FACTS-NEG] fires, its machine producer is the source, and the owner's "Negative
  lookarounds only veto at FINISH" is crossed: a ruling question, not a design default). The machine reading as the
  CONTROL: its form and where it runs.
- H2 (S9, theory): pcrec's re-entry obligation given the fact (restart theory §1.4), for both seam branches; the
  SUB-QUESTION ruled PLAN from r237: D191 add. 3's narrowing premise ("a forward scan declines its re-entry at
  K < 0") on PRIMED machines, where U3's flip put the lookbehind bytes inside the hosted DFA (188 primed); its gate
  reads options only (facts.c:266-268). D161 add. 17 (an unbounded move-back) and checkers `seeded-k-neg` are its
  records. Under branch A the 2026-11-20 lean goes to the owner before a build go [r237 N-11].
- H3 (S6, S7, S27, theory): ONLY IF the image form is needed (H8): Lemma S0 generalised to the seed image; EN /
  `s0-fresh` over the image and WHICH image; set-wide vs per-target answer and the budget (RM-2; checkers row 8's
  trigger); whether it reaches seeded (unprimed) machines (`seeded-edge-fire`). The manager puts the 2026-11-20 lean to
  the owner if this form is chosen. Witnesses that must stay red: the RESEED decline witnesses (C5), K182's
  `(?<!b)XYZ(?:bXYZ)*c`, `(?<=foobar)\d*x` (K < 0), `(?<=ab)c?d` (k = 1), D148 add. 3's `(?<=\w) *a` with the
  COMPILE-ONLY fuzz arm in test-startset.
- H4 (S29, image form): D11 rule 2 ("every position a skip passes has the same state") under the image form, where the
  state changes inside the run; the accept store and the view bound at the exit. (The per-state form keeps rule 2 by
  its self-loop.)
- H5 (S8, S19, image form): precondition (8) with a second mid-scan writer: the `seedtgt` fill's `!= s0` exemption and
  its gen mirror `seed_cell_not_edge_head` follow the writers as ONE pair; `collect` (START0); the correcting move for
  row 6c (the population from machine facts plus the row's declared `.u.pf.reseeds`/`.entry_first` as data) lands
  first, or the image form stays out.
- H6 (all): the D186 kind of each mechanism and its per-regime evidence (rare, dense, the spike's lit subject,
  512-byte chunks, AND a random-like regime, D186 add. 2), BOTH layers (D147), the verdict rule frozen before the data
  (D206 add. 4's x1.044), under the RULED bar: D186 per regime, and a losing regime comes to the owner for
  DISCUSSION before any narrowing [owner flip-recovery-bar]. THE AGENDA OF THAT DISCUSSION, from the record [r237 N-3]:
  (i) the combined cost: the spike's BEP shrank 21 of 85 dense wins (2 flipped to about x1.00 of the deny) and 18 of
  100 RARE wins (4 reached x1.01-1.02), the only configuration that cost rare-subject wins ("the B check runs at every
  seed-state skip"); (iv) in the spike's form no stated-fact condition separates `(?<!.)x`'s rare win (x9.71 -> x0.81)
  from its dense loss (x0.27 -> x0.69): one pattern, two subjects, and D169 add. forbids choosing by subject at compile
  time. Both were measured for the SPIKE's E (jump to the next landmark and re-prime); the restated per-state form
  stops only on EXIT bytes (C28: `(?<!.)x`'s state 13 stays on `x`, so a dense `x` does not stop it), so whether the
  dense loss and BEP's combined cost recur is re-measured, not assumed (hand-worked, unmeasured). For E the
  skip-or-step condition is the KIT's row (R-54 (2), with D13 and D169 as its records); never a run-time switch. Note
  for D210: glibc memchr counts as the scalar layer (R-54 (1)).
- H7 (S10, S24): the kit request for (b) (main files it; requests.md is single-writer), as a FACT question: "pcrec can
  state, for the PRE site's landmark, per-offset byte sets at offsets -h..-1 relative to the landmark's position 0,
  each exact or a union marked not exact, every match satisfying each (the shape of [CAND-SPAN]/R-53's per-position
  byte set at a signed offset). Does the site's vocabulary carry them with the landmark kept as the ASSIGNed candidate
  (branch B, `context-producer-home`'s and D161 add. 16's coordinates), or only as the run's negative `omin` extent
  (branch A)? Is it R-53's statement read as a check? Does either change which span `kit_pres_picks` takes?" Kit-side
  sites for branch B: compose.c:676, presence.c:103-105, window_parts.c, precheck.c, generic.c, kit.h; the
  `MF_SITE_ABI` reader list found by grep at that change [r237 N-2, N-10]. A kit ROW event if the vocabulary carries
  it, a kit SEAM event otherwise (D146; an abi event only when interface bytes move, D207).
- H8 (population): the census at T of (b) (202 handoff patterns, 25 at K != 0, plus the FIRST-slot rows' compiles),
  and of the restated E: primed forward machines with a non-`s0` seed state that stays on some bytes, which of them
  today's 192 rule declines (C28's four are the floor), which walk-stuck members need the image form, and the
  run-length histograms per consumer that [CLASS-RUN-SKIP]'s fail-fast census supplies to R-54's row (D191 add. 1);
  the VM consumers (U-a); `lkb-pos` (D206 add. 5's spec section if it moves).
- H9 (flags): a public deny per mechanism (D195: only if it can be slower on real input; D144 item 4) or a test-only
  lever; for E the deny may be the kit's (a kit bit, bit 55's precedent, row 47); the BIT is an owner wait
  (`flip-flag-budget`).
- H10 (S14): any new stamp value is an interface change (D207); the STAY skip has no stamp today.
- H11 [r235 AGG-5 iv, PLAN]: `pf_window_of`'s `parked` set under a non-`s0` entry: MOOT under the restatement (no
  non-`s0` NEXT entry); re-opened only if the image form's exit re-enters through the window site.
- H12 (S16, S29) [owner negspan-design]: pcrec's consumer of R-54's reply: the stay tables, the entry guards and the
  accept stores per chosen state, the form-time check (b) ("a stay skip and a scan edge"), and the 4-state cap's
  readers (`skip[4]`, `nskip`) once the choice is the kit's. `REQ-OPEN R-54`.

## Open questions for the owner

Each ruled-record grep first (decisions.md; the answered lists of accepted dfa_engine notes; plan row bodies). The
third question of rev 2 is now ANSWERED: `flip-recovery-bar` RULED 2026-12-15, "confirm but discuss the narrowing
when or if it occurs first" (above); it is not asked again [owner flip-recovery-bar].

- `flip-verify-home` (RESTATED) [r237 N-1]. THE QUESTION, in plain words: the candidate pre-check for lookbehinds
  ((b)) sends the kit "these bytes must sit just before the landmark". Your 2026-10-18 ruling (D161 addendum 16) says
  exactly this kind of "context before the match start" goes to the kit as part of the sent span, and puts it under
  [MATCH-KNOWN], which you PARKED on 2026-11-11 ("wanted eventually; bigger than intended now"), to be built only
  after its census. Should (b) be built now as a [FLIP-LOSSES] unit ahead of [MATCH-KNOWN], or wait for
  [MATCH-KNOWN]? TODAY: no context span is sent; the kit refuses a negative offset on a member span (compose.c:676);
  the L3 run carries a lookbehind's bytes only where no re-entry exists (D191 addendum 3). RECORDS: D161 addendum 16
  (home [MATCH-KNOWN], census first); [REQ-LOOKAROUND]'s "Which is also true of the span check" (2026-11-05: a found
  candidate verified against the lookaround's fixed positions too); `context-producer-home` (2026-11-18): "The search
  span the pcrec delivers to kit should have "foobar" with starting index -3. in this case, the match is proved and
  search is over. Otherwise, the kit reports back the 0 span subject offset and pcrec does the match" (branch B's
  coordinates); [MATCH-KNOWN]'s trigger ("[VM-LEN-HOIST]'s build or [KIT-VERIFY]'s, whichever first; a design note
  then, after discussion"); D168 addendum 4 (one producer). EXAMPLE (hand-worked): `(?<=abc)z` states {c} at -1, {b}
  at -2, {a} at -3 relative to `z`, exact; the kit hands back only a `z` preceded by `abc`, and pcrec runs the DFA from
  those; the spike measured this kind of filter recovering 48-57% of the dense-subject loss on 5 of 6 representatives
  (flipspike "Verdict per idea" (b)). LEANING: build it now as a FILTER only (no proof, no "search is over", no verify
  request): the fliploss1 census and the spike measured exactly the context-span sites addendum 16's census asks
  about, for this use; the PROOF half (proven sets, `consumable_len`, "the match is proved and search is over") stays
  [MATCH-KNOWN]'s and stays parked. If you would rather keep every context span under [MATCH-KNOWN], (b) waits, and
  only the L3-run form (branch A, [L3-CONS-REENTRY]) remains, which carries your 2026-11-20 lean on re-entry.
  CONSEQUENCE: a ruling that moves (b) under [MATCH-KNOWN] sends this section to a short ruling re-check (r237's
  Manager rulings).
- `flip-flag-budget` (RESTATED) [r237 N-3]. THE QUESTION, in plain words: if, after the speed discussion you asked for,
  either mechanism still ships SLOWER than today on some real input, D195 says it gets a public turn-off flag, and a
  public flag costs one option bit. Few bits are left. Do we spend one, and if so, does the flag cleanup
  ([FLAG-DEMOTE]) land first? TODAY: lib/pcrec.h uses 58 distinct `PCREC_BIT(n)`; of the six indices left (55, 59-63),
  bit 55 is RESERVED for the kit ("Bit 55 is the kit's (`-fno-kit-size-drop`, R17-b)"), so FIVE are free (C27; the
  same 5 [FLAG-DEMOTE]'s record counts); [IFACE-PUSH]'s hard trigger is "<= 4 free bits", so ONE more public flag
  fires it; [FLAG-DEMOTE] (D195's 20 demotions, about 21 bits) is NOT built ("stays on plan, NOT now", owner
  2026-12-08); D206's "Also, there are plenty of option bits now." does not hold at T. For (E), the skip-or-step
  choice is now the KIT's row (R-54), and a kit-side turn-off is also a pcrec.h bit (bit 55 is the precedent), so the
  question is the same either side. RECORDS: D195; D144 item 4 ("Every optimization carries its own deny flag
  (`-fno-X`)"); D206; [FLAG-DEMOTE]; [IFACE-PUSH]; `flip-recovery-bar`. THE COST THE OWNER SHOULD SEE (flipspike
  "Population check", INSTRUCTIONS:u, 113 patterns x 3 subjects; the representatives table is CYCLES, so its numbers
  differ by metric as well as sample): (b) alone shrank 11 of 85 dense wins and 2 of 100 rare wins slightly, none
  flipped; the spike's E alone shrank 8 of 87 dense wins (worst `(?<!.)x` x0.13 -> x0.29 of the deny; in cycles x0.27
  -> x0.69, about 2.6 times today's time), none flipped; BOTH together with the peek (BEP) shrank 21 of 85 dense wins
  (2 flipped to about x1.00 of the deny) and 18 of 100 RARE wins (4 reached x1.01-1.02), the only combination that cost
  rare-subject wins. Those E numbers are the spike's jump-and-re-prime form; the restated E is re-measured (H6).
  EXAMPLE (hand-worked): (b) and E ship, and a dense regime stays x1.01 slower after the discussion: under D195 that
  needs `-fno-<mechanism>` = bit 59, 4 free, [IFACE-PUSH] fires. LEANING: spend NO bit at design time. A flag is owed
  only if, after your discussion of a losing regime, a mechanism ships slower in a real regime; then [FLAG-DEMOTE]
  lands first (frees about 21 bits) rather than [IFACE-PUSH] firing on the last few. Every other lever is test-only
  (D195).

## Standing questions (docs/design/CLAUDE.md)

1. Measurement regime: RELEVANT to the design (H6: rare, dense, lit, 512-byte chunks, random-like; both layers; the
   spike's population sweep is instructions:u and its representatives are cycles, never mixed in one comparison);
   this note measured only compile stamps and table shapes (C11c, C12, C13, C28).
2. Independent control: RELEVANT. For (b) the item's control is the MACHINE reading (a different source from the AST
   item). For E's per-state form the control is the stay table itself (a stay skip that the table does not license is
   a wrong answer the answer differential sees) and today's artifact (byte identity through the delegation). For
   speed, `-fno-long-lookaround-dfa` is not a control for (b)/E; each mechanism's own lever is (H9). Population: C11
   and H8's census, counted by a script, not by name.
3. What moves when data is regenerated: the census moves with the corpus; R-54's row constants are the kit's
   (regenerated by the kit's measurements, its abi rule, D207); nothing in this note is a pin.

## Appendix: declared-table census of the touched files (at T)

Command C17 (rev 1's regex, extended): for each of src/gen/emit_dfa.c, src/ir/dfa.c, src/opt/scanedge.c,
src/opt/dfamemo.c, src/gen/memfn_sites.c, src/gen/lmwalk.c, src/gen/known.c, src/facts/req.c:
`GS FILE | grep -n -E '^\s*(static\s+(const\s+)?|const\s+)[A-Za-z_][A-Za-z0-9_ \*]*\b[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\](\[[^]]*\])*\s*=|^\s*\}\s*[A-Za-z_][A-Za-z0-9_]*\s*\[[^]]*\]\s*='`
plus function-pointer arrays, `GS src/gen/emit_dfa.c | grep -n 'static const DfaDir dfa_dir_'`, and
src/gen/memfn_sites.def's `DELEG_SITE` rows. Classed against the general form (HOME = the feature adds a row, column,
member or fact; READER = it reads what the feature changes; SIBLING = same decision family, untouched; - = unrelated):

| table | file | class |
|---|---|---|
| `cand_rows[]` | emit_dfa.c | SIBLING (no column added: RM-3 withdrawn) [owner negspan-design] |
| `DfaDir` family `dfa_dir_*` (`prefilter_owns_start`, `emit_skip`) | emit_dfa.c | READER (S16: the prefilter-owned `s0` exclusion becomes a stated fact; `emit_skip` emits each chosen state) |
| `next_keys[NK_N]` | emit_dfa.c | SIBLING (keys on `wr.reseed`, S20, AS-IS) |
| `dfa_seeds[]` | emit_dfa.c | READER (the cells RM-1 enumerates) |
| `dfa_accs[]` | emit_dfa.c | READER (the accept store at a skipped state) |
| `dfa_edges[]` | emit_dfa.c | READER (scan-edge forms; the stay/edge disjointness check) |
| `site_kinds[]` | emit_dfa.c | SIBLING (A-KIND; R-54's walker kind may key it, the kit's call) |
| `cand_nodes[]`, `cand_absent[]`, `pick_kind_name[]`, `find_table_tag[]`, `acc_value_kinds[]`, `dfa_reprs[]`, `dfa_views[]`, `revend_forms[]`, locals | emit_dfa.c | - |
| `decline_rows[PCREC_DSITE_N]`, `dfact_rows[]` | dfa.c | HOME, CONDITIONAL on the image form (S7) |
| `prime_walk_rows[]`, `prime_machine[2]` | dfa.c | SIBLING (the priming walk; [PRIME-SPAN] is a [CLASS-RUN-SKIP] instance) |
| `ctx_rows[]`, `decline_kinds[DK_N]`, `chk_resolve[2][3]`, `acc_admit[3]`, `build_kinds[]`, locals | dfa.c | - |
| `pcrec_deleg_sites[DELEG_NSITES]` / memfn_sites.def | memfn_sites.c | HOME: PRE for (b)'s statement; STAY for E's facts (no new row from pcrec; R-54 may add one) |
| `akind_state_map[]`, `akind_*_name[]`, `routed_kind_name[]`, `stmt_entry_name[]` | memfn_sites.c | - (the entry-name table prints MF_ENTRY_RESEED: S20's DOWN text) |
| `lm_next_declines[]` | lmwalk.c | CHAIN->TABLE (S21, P-2) |
| `lm_next_read[]`, `lmwalk_conj[]` | lmwalk.c | SIBLING |
| `cover_conj[]` (row C6 `cc_entry`) | known.c | SIBLING (the machine reading, S18) |
| `MkEnd` (record, known.h) | known.c | SIBLING ([MATCH-KNOWN]'s first member) |
| `rb_top` arm rows (`rb_top_back_displaces`) | req.c | READER (D191 add. 3's column; branch A) |
| facts.def `PF_FACT` (20 rows) | facts | HOME after RM-7 (the stored item: D168 add. 4's second-reader event) [r237 N-1] |
| scanedge.c, dfamemo.c | - | declare no tables (`seedtgt[]` is a computed per-state set: S19) |

DELEG_SITE rows (12, C8): PRE = HOME of (b)'s facts; STAY = HOME of E's facts (the seam R-54 widens or replaces);
EDGE, VMSPAN, VMSTRIDE = SIBLINGS (one `PcrecAdvance`, A-SKIP's kit half; [OPT-NEG] is VMSPAN's instance); COVER =
SIBLING (the machine reading at -1); MLINE = SIBLING (a `{\n}` context at -1); LMHIT = SIBLING; OFS, PF, VMRUN, N7 = -.
MF_H_* values (7, memfn.h): ASSIGN and ON_MISS = PRE's (HOME, unchanged); ADVANCE = STAY's (HOME, unchanged);
ON_CAND = the alternative seam (0 uses); RETURN, BOOL, ON_DIFF = -. `mf_entry` values: PARKED (H11, moot), RESEED
(S20, AS-IS).

## Addendum 2026-12-18: RM-7 under D168 add. 5 (R-c; lane fliprev2, after review r248)

Dated addendum; the body above is not rewritten. Written by the design's fix lane as the manager's ruling R-c asks
(review r248, docs/dev/reviews/2026-12-18-r248-fliprev-design.md, "Manager's ruling"), and NOT re-checked as an
architecture note by itself (r248: "Not a finding by itself"). The design of record is flipcand_design.md rev 2.3.
What changed: the owner's `item-home` ruling (D168 add. 5, 2026-12-18): the lookaround ITEM is an OUTPUT of the run walk
(it reads the walk's run state, depends on the walk's parameters, and is absent when the walk is denied), so add. 4's
"the assembly moves into `desc.c` when a second reader of the item exists" fires only for a reader that needs the
item AS THE WALK BUILDS IT. (b)'s LC needs only DESCRIPTION facts (the per-width-group byte sets of each positive
lookbehind body, and where every match asserts it), so it reads those, and the item stays the walk's private data.
The manager's readings R-a (the per-kind RULE lives in desc.c; the DERIVATION in a named src/facts owner FILE; desc.c
stays the carve-out of tests/codegen/run_facts_checks.sh) and R-b (the new fact lands in the design's unit 4 with LC,
its first reader; the design's unit 2d is the byte-identical rule refactor only) bind below.

RM-7'S SITE MAP, AS IT NOW STANDS (each row the body's site-map columns in short; sites S30-S32 are NEW ids, added here
because the body's map has none for them):

| site | what | today | change | unit (design) |
|---|---|---|---|---|
| S15 | req.c `rb_look_item`, `rb_ctx_item`, `rb_zero_look_pos`, `rb_guard_of_head` (the ITEM, the walk's guard) | the walk's private product | AS-IS. Nothing of it moves; its five anchored rows (S3372, S3373, S3376, S3377, S3378) stay put, one anchor each. No superset form, no absent cell, no stored item (the design's decision under H1: NO, every stated set exact per width group) | none |
| S30 (new) | desc.c: the piece description's PER-KIND RULE (the mirror of the head's `pcrec_ph_node`) and the byte ALPHABET (req.c's `rb_pd_join`, `rb_pd_same`, `rb_pd_bytes` move beside it, public) | the per-kind choice is spelled inline in the walk's rows (`grep -c 'desc = ' src/facts/req.c`: 15); the alphabet req.c-static | NEW: the rule (one spelling: a class leaf the caller's position; `A_EMPTY` unit; every other zero-width kind zero; `A_CAP`/`A_ATOMIC` their body; `A_REP` unit where the body is described and every group has width 0, pow at `rmin == rmax`, else none; `A_BREF`/`A_VAR`/`A_CALL`/a consuming callout walls). desc.c still never walks and stays the node-grain carve-out (no fact read, no `facts_derive.h`; R-a) | 2d |
| S31 (new) | req.c: the run walk's DESCRIPTION writes (`rb_class_into`, `rb_zero_into`'s two `rb_zero_unit_into` arguments, `rb_zero_item_fin`, `rb_gap_into`, T2's `rb_rep_unit_val`/`rb_rep_exact_val`/`rb_rep_split_val`) and T2 row 1's predicate `rb_rep_width0` | inline choices; row 1 tests `b->runs.maxw == 0` | READ S30's rule at the default arms, byte-identical, the `A_REP` decision asked ONCE per repeat (r248 F7, ruled (B)); the RESTORED arms (the test lever) keep their own old writes, with two overrides (restored `empty`: rows 2-3 write today's `pow`/`none`; restored `zero`: row 1 keeps `runs.maxw == 0`). Anchors re-checked: S1905, S1906, S1925, S1926 (plus the design's list) | 2d |
| S32 (new) | a NEW src/facts owner FILE (name at the build) and its facts.def `PF_FACT` row: the LOOKBEHIND DESCRIPTIONS fact (epoch 2, PF_CORE, deny 0, xdeny 0, depends "") | none | NEW E2 fact: per positive lookbehind (pre-order, keyed by node), its PLACEMENT (`unplaced` under a negative lookaround or a zero-admitting repeat, else placed with its branch path) and, where placed, its body's width groups by S30's rule (exact per group); its one listing row (docs/spec/facts_listing.md §4.1.2) and a reader added to two limits.def descriptions (`--list-limits` text moves) | 4 |
| (LC) | the design's LC derivation (PF_DERIVED, its own facts.def row naming a src/facts FILE as owner) | none | reads S32's fact, the entry facts (`req_whole_run`, `req_set`, `req_set_maxoff`, walk OUTPUTS) and the consumed pieces through S30's rule; nothing of the walk's private state | 4 |

This replaces the body's RM-7 bullet ("Remodels that land first"): its "the item's assembly moves req.c -> desc.c and
the item becomes a stored fact" and "Deletes: req.c's private statics for the item" are WITHDRAWN; what 2d deletes is
req.c's private byte ALPHABET and the walk's inline per-kind choices. Its "[CTX-SIDES-PRODUCER] ... is the same second
reader: whichever lands first owns this unit" now reads: [CTX-SIDES-PRODUCER] moves the item only if it needs the
item as the walk builds it; for description facts it reads S32 (its LOOKBEHIND side only: S32 states no lookahead, a
named gap, with a PLAN unlock "the fact per positive LOOKAROUND, both sides", triggered by [CTX-SIDES-PRODUCER]'s start
or D172's restatement; r248 F20). The appendix row "facts.def `PF_FACT` (20 rows) | facts | HOME after RM-7 (the
stored item ...)" now reads: HOME of S32's fact and LC's, at unit 4 (21 rows today; 23 after unit 4); the stored item
is not built.

D168 ADD. 4'S PRODUCER SENTENCE, NARROWED (r248 F23). Add. 4 says "the ITEM is the one producer of POSITIVE one-sided
lookaround sets", and S15's row above (in the body) repeats "ONE producer of positive one-sided lookaround sets". Add.
5 does not repeal the sentence; under it, this note reads it NARROWED: the item is the walk's private product, valid
for the walk; the per-offset sets of a positive LOOKBEHIND body have ONE RULE (S30, desc.c) and ONE STATED FACT (S32,
the owner file), and the item and LC are two readers of that rule's output, each placing it in its own coordinates
and neither writing back (add. 4's reader rule, which add. 5 keeps). For positive LOOKAHEAD sets the item remains
the only producer until the unlock above fires. The manager may add this line to D168 add. 5.

THE SEAM ROW "facts -> gen, the left-context item", NARROWED (r248 F23). Its WRITER column is now: the item
(req.c `rb_look_item`) for the walk only; for gen, LC (the design's derived fact, unit 4), built from S32's fact by
S30's rule. Its READERS column: gen reads LC (through a NON-PASS `_stated` accessor, so `used` stays `no`), NEVER the
item; the item has no reader outside the run walk, so the body's "under branch B or any pcrec-side placement gen reads
the ITEM, the second reader (RM-7)" is withdrawn. Its text round trip: `--emit-facts` gains S32's row and LC's row at
unit 4 (not a "stored item" row). Facts down/up and new calls are unchanged (per-offset sets at signed offsets; none;
gen reads facts, down).

THE WALKERS (r248 F19, for the next design's general form). By the design's unit 4 three walks apply S30's rule over
one tree: the run walk, S32's walk, and LC's consumed-position walk. The general form that makes them two is a
per-node DESCRIPTION fact (the rule applied once and stored, LC reading both slices); the design books it as a PLAN
row with its trigger, not built now (D77).

## Addendum 2026-12-19: S24 edited by R-55's units LC-0..LC-1b (landctx_design.md rev 3.1, Q-10, main ruling 2026-12-19)

Dated addendum; the body above is not rewritten. It changes site S24 (the kit-side refusal and floor) from "named, not
edited: the kit's sites, D146" to "EDITED by R-55's units LC-0, LC-1a and LC-1b" (docs/design/memfn/landctx_design.md rev 3.1,
reviews r251-r254), at FUNCTION granularity (a site-map row authorizes an edit to the sites it names; a file-level hit
authorizes no kit edit). The sites below are those R-55 edits; each unit's byte-identity statement and gate are in
landctx_design.md's unit table. Counted by `awk '/^## Site map/,/^## Register rows/' FILE | grep -c NAME` in this note
and in spans_arch.md: one of the 50 site edits (44 distinct sites; `precheck_define`, `verify_chain`, `kit_pres_ctx`, `kit_pres_member_term`, kit.h and
`fn_define`'s decide half recur) is mapped by name today, `MF_SITE_ABI` (S24's column (b)); every other hit is of another
site (`fn_define` in spans_arch.md is pcrec's `pcrec_memfn_define`; `options.def` there is R-53's own row; `landmark`
here is pcrec's emit_dfa.c sites S9-S11, S26). This addendum lands BEFORE LC-0 starts.

| unit | sites (kit, memfn/) | count |
|---|---|---|
| LC-0 (byte-identical refactor) | presence.c `kit_pres_run_span` (raised), `kit_pres_picks`, and the new `kit_pres_member_term`, `kit_pres_ctx`, `kit_pres_head`, `kit_pres_landmark`; finder.c `fd_pres`; compose.c `pres_layout_check`; precheck.c `precheck_define`; window_parts.c `run_part_terms`; generic.c `pred_test`; ofsskip.c `verify_chain`, `fn_define` (split into `ofs_fn_decide`/`ofs_fn_render`), `ofs_fn_define`, `ofs_fn_define_at`; compose.c `span_byte`; presence.c `member_key`; ofsskip.c `set_index`; kit.h (`fn_plan`, the halves' and `wf_at`'s declarations); window.h (`wf_at`'s declaration removed) | 20 |
| LC-1a (the fact's interface) | memfn.h `mf_pred` (`ctx_exact`, PRESENCE CLASS and THE RUN paragraphs), `mf_run_reply`'s invariants, `MF_SITE_ABI`; compose.c `kit_presence_check`, `pres_run_check`, `pres_pred_clear`, `pres_span0_clear`; window_check.c `wf_old_fields`; presence.c `kit_pres_ctx`, `kit_pres_member_term`; kit.h `kit_ctx`; compose.c `pres_member_ctx` (new); memfn.h `mf_site.pspans`; trace_format.md (PCTX, PC2); integration.md section 14 | 15 |
| LC-1b (the `pc` table and its readers) | presence.c the `pc` table, its rows and `pc_row_contract`; kit.h `site_rec.pc`; compose.c `define_sel` (`kit_pc_close`); precheck.c `precheck_define` (the ask), `landmark()`, `run_comment`, the `[FLD_floor]` comment; ofsskip.c `kit_ctx_chain`, `verify_chain`'s tail, `ofs_fn_decide`'s ask, three comments; options.def's row; gate.c `reach_print` | 15 |

Amended 2026-12-19 by review r255 F5 (kit LC-0 code round): three design-implied sites (the member reads and the shared index temporary), ruled covered by the kit. Amended 2026-12-20 by review r256 F7 (kit LC-1a code round): five more LC-1a sites (`kit_pres_ctx`, `kit_pres_member_term`, `kit_ctx`, `pres_member_ctx`, `mf_site.pspans`), 10 -> 15; r256 F12: S24's `MF_SITE_ABI` text gains "31 at R-55 LC-1a".

Beside the sites, the CHECKS an R-55 unit moves (rows.tsv, emit_sweep.py `IDENT_MEMFN`, memfn_arm.py, the cloud shards,
d27_frame's floors, the G2 files; LC-0 also re-anchors mech rows S691, S692, S695, r254 FIXIND-4) are listed by no site
map for any kit change. Q-7's `wf_lower` move is NOT an R-55 site: it is register row 56 (docs/dev/guide/architecture.md).
