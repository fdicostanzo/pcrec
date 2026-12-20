# r251 memfn-landctx-design — lens evidence

## Findings

### EVIDENCE-1 (SUSPECTED, design, medium effort): the G2 "choice read off the PCTX record" shares its source with the subject
Subject: "G2 tests" section ("both compared with the oracle's matching reading (context checked / unchecked), the choice read
off the PCTX record"; "pctx-trace-lies"). PCTX is the kit's own trace record of its own decision (trace build only).
Defect class: a control sharing a source with what it controls (learnings §3; the design cites that rule two lines earlier).
Failure scenarios the rows do not catch: (a) the kit wrongly chooses PC2 on a site that must be PC1 (gate too narrow, e.g.
the run landmark never admitted): PCTX honestly says PC2, the oracle's "unchecked" reading matches, G2 green; only a floor on
"PC1 chosen" per (entry kind x w) cell would redden it, and the design says reach counters count the "population" but not
that the oracle's EXPECTED choice comes from the stated facts. (b) a deny that is ignored: PCTX says PC1/checked, the text
checks, the oracle (reading PCTX) says checked: green. No row plants "deny ignored". (c) the untraced foreground G2 pass
cannot read PCTX at all (trace build only), so the "matching reading" does not exist there.
Fix shape: the driver states the EXPECTED choice from stated facts alone (landmark entry, w>=1, deny flag, render admitted)
and holds PCTX/text to it; add plants `pctx-deny-ignored` and `pctx-never-pc1` (choice collapsed to PC2).
Code: memfn/tests/g2/g2_pres_run.c today reads answers/reach by its own byte rule (its W-K3 "G2's own byte rule", line ~685 of
g2_pres_gen.c) - the model to copy; design lines 322-323, 336.

### EVIDENCE-2 (SUSPECTED, design/answer, medium): PC2's "bytes are today's exactly" has no gate that can fail on it
Subject: PC2 (line 59: "The bytes are then today's exactly"), KR-1a "no emitted byte", KR-1b gates ("byte identity on the
corpus (nothing stated yet)"), kit card arm B = `no-pres-ctx`. The corpus states no context, so emit_sweep byte identity
cannot see a denied-but-widened site's text. G2 compares ANSWERS under the deny, not text. The kit card's reference arm
(`no-pres-ctx` on a widened site) and (b)1's arm A rest on "denied/withheld = today's bytes" but only (b)1's `--harness=`
withholding is checked by emit identity (flipcand_design.md line 803); the kit's deny is not. A defect: the widened
admission of `precheck_assign_byte`/`ofs_fn_applies` changing the memchr into the loop (or the `size_t rx_c` form) even under
PC2 would move arm A's bytes and make the card a two-axis comparison (V1 INVALID class), unseen.
Fix shape: a G2/emit gate "widened site under `no-pres-ctx` is byte-identical to the same site unwidened" (both the member
and run landmark), with a plant that renders the loop under the deny.

### EVIDENCE-3 (SUSPECTED, design, small-medium): sabotage rows leave plausible defects uncaught (witness/detector analysis)
Per row, the witness reaches its site and the detector can see it for `no-bound` (existing layout L guard below, and ASan layout
A poisons bytes below the subject, g2_pres_run.c lines 72-77; so the design's "guard page mirrored to the low side" already
exists, EVIDENCE-8), `off-by-one` (needs the hit's true context to hold, stated), `floor-lo`, `pick-leak`, `run-view`. Gaps:
 (a) SUBSET checked while PCTX says all (the reverse of `trace-lies`): a chain that omits one position (or `d < w`, count
     w-1) is SOUND, so pcrec's libpcre2 differential and the DFA verify can never see it; only G2's oracle can, and only on a
     subject whose hit fails at exactly that one position. The design's subjects ("all-hold and none-hold runs") do not
     force a hit that fails at position d ALONE for each d in 1..w. Needs per-position single-failure witnesses
     (w x w cells) and plants `pctx-chain-short` / `pctx-skip-outer`. The `off-by-one` row does not catch a short count.
 (b) context applied at the wrong ORIGIN: for the TESTED run the derived part's scan term sits at offset `scan` > 0 from the
     candidate (memchr_body: `cand = hit - k`, ofsskip.c ~381-403); chain offsets taken from the scan hit instead of `cand`
     give the same text when scan = 0. The `off-by-one` witness does not require has_scan with scan > 0 and a negative-omin
     run (cand below lo). No row.
 (c) context bounded by the RUN's floor (`lo + omin`) rather than 0 (item 4 of the read-bound argument): `pctx-floor-lo`
     names `lo` only and a member re-entry; a run with omin < 0 and c - d below lo+omin is not named.
 (d) check applied at the wrong ENTRY's context: R-55 has pcrec state a context on EVERY presence entry, and the landmark is
     the kit's pick, not pcrec's first entry. The generated space says "entry kind x w", not "all entries widened with
     DISTINCT contexts, landmark not at index 0". `pick-leak` only covers `term[0]`. A mis-indexed `kit_pres_ctx(s, i)`
     passes if all entries carry the same context. Also no row for a check rendered on a NON-landmark entry (PC2 by
     construction) - a leak into the set rest's memchr loop.
 (e) the `c >= w` compare present on one render but not the other: one `no-bound` plant in the shared `verify_chain`
     covers both; a defect confined to the run render's derived scope (own bound writer) or to a chain that begins with
     the scanned term is not separately planted.
Effort: add 5-6 rows + generator cases; blast radius: G2 pres family only.

### EVIDENCE-4 (SUSPECTED, design): the kit card cannot yield an actionable LOSE for the case the design itself says flips the row
Subject: evidence table row "kit card pc", "What would flip the row" paragraph. The design's flip case is "hits whose
contexts mostly hold, at a landmark dense in the subject". The grid (w x info bits x landmark density) has no hold-rate axis
(hold rate is a by-product of bits and generator); the only high-hold cell is ALL-HOLD, which is excluded from the
rule "a LOSE outside ALL-HOLD goes to main" and "bounds the check's pure cost" (it is certainly a loss by construction: the
check pays per hit and rejects none). So the card (a) never judges the 50-99% hold band, (b) never routes the ALL-HOLD
number anywhere (no owner/main trigger), (c) has no defined LOSE statistic (flipcand's rule is 5-run median/IQR with the
x1.044 floor; the card says "instructions:u, then cycles:u", while flipcand_design.md "THE METRIC PER CELL KIND" forbids a
cell with two judging metrics), and (d) is a KIT-ONLY site: the benefit of a rejected hit is the DFA restart avoided, which
lives in pcrec, not in a synthetic site; unless the card's harness states a per-returned-hit consumer cost, PC1 can only
read as cost and the sign of every cell is set by that unstated constant. Also the card gives no entry-kind axis (member
memchr loop vs run FUNC body are different text) and no bits=0 (all-256) cell though the census has 6 such entries.
Path to the owner: card LOSE goes to "main"; flip-recovery-bar (D212) binds the discussion with the OWNER; the design routes
to the owner only through (b)1's V2. State that a card LOSE is reported with the (b)1 verdict, never narrows anything.

### EVIDENCE-5 (CONFIRMED by reading, doc/design, small): the design pre-declares a narrowing candidate, flipcand forbids it
Subject lines 59-63 ("The PRE-DECLARED narrowing candidate, NOT APPLIED: check iff the context's information bits are at
least b0"; Q-6 etc.). flipcand_design.md line 89-90: "A regime that loses is NOT narrowed by this design: it goes to the
owner first, and nothing in this note pre-designs that narrowing"; V2 (line 859): "no narrowing is designed, proposed in
a row or built, before that discussion". Naming the candidate and its threshold form in a ruled design is "proposed in a
row". R-55's own Asked (2) says "condition on stated facts (e.g. information bits)", so the kit may need to say which facts
it WOULD read, but the pre-declared form with `b0` goes further. Fix: say "the stated facts a narrowing could read are w,
sets, marks" and delete the form, or get the owner's go.

### EVIDENCE-6 (CONFIRMED, doc, small): "information bits" is defined three ways
Design line 59: "8 - log2|S|" (real valued; 3 members = 6.415). flipcand_design.md line 892 and flipcen_report.md:
"`8 - ceil(log2 |S|)`" (3 members = 6). Constructed sets: all-256 -> 0 both; one member -> 8; a 2^k cube -> 8-k both;
any other size differs (3-member set 6.415 vs 6; 129..255-member sets 0.0x vs 0). A threshold b0 or a census count in the
kit ("derives, never stated") would be defined differently from pcrec's census numbers that justify it (5,876 EXACT /
812 HULL). Also bits are summed per position (the "context's information bits" is a sum), which overcounts correlated
positions (`(?<=aa)`), and is a uniform-prior measure unlike "prior pass mass under the art's byte-rate kind" that the
same sentence lists. Fix: pick one definition (ceil, to match the census) and say sum vs per-position.

### EVIDENCE-7 (CONFIRMED by reading, design, small): goal G2 asks of a cell the mechanism cannot serve
G2: "(b)1's representative cells read at least flipspike's B (48% of the K3 dense cycle gap closed on 5 of 6)". flipspike's
6 K3 representatives include `(?<=ab)c+` (B r56%, flipspike_report.md line 131) and `(?<=a[bc])x` (r2%). flipcen_report.md
"Things the manager should read" item 2: LC is EMPTY for `(?<=ab)c+` (wall of `c*` at -1) so (b) as designed does NOT
serve it, and spike's B was a seed-fact (`pv[256]` from the prime/seed/next tables), not a stated lookbehind context. A goal
quoted from a different mechanism's numbers, over a cell set containing one the mechanism leaves EMPTY, cannot be read.
Fix: restate the goal over the representatives whose LC is stated (census list) and name the exclusions.

### EVIDENCE-8 (CONFIRMED, doc, small): "mirrored to the low side" guard page already exists
g2_pres_run.c lines 72-77: layout L (subject at a page start, guard page below; W-K4a) and the ASan layout A (bytes below
the subject poisoned) exist today for every presence site. The design presents the low guard as new and names only the
guard page; the design should reuse L and A (A also makes `pctx-no-bound` detectable when the guard layout is not run) and
state which layouts each row's detector is. Also today's family has the reach counters (g_reach, g_wk_reach) but NOT a
firewall control (grep: none in memfn/tests) and no context fact; those are new.

### EVIDENCE-9 (SUSPECTED, evidence-plan, small): census C-b1 is "this check shape" in logic, not in text or cost
Design table: "hand-edit of this shape". flipcen lcxform.py: one `static inline rx_lc_ok(s,c){ return c >= W && <table
probes> }` helper, table per offset, search resumes at c+1; RUN sites gate `return cand` of rx_reqrun__body. Design render:
inline chain in term order of byte compares / `kit_set_test` / table probes, members restructured to a for(;;) loop,
bound `cand >= w &&` first. Same predicate, different instruction mix (a one-member set is a compare, not a table load;
the census's tables pay a load per position). The census report itself says "the kit's rendered check will cost more than
my rx_lc_ok table test" and "hand-edits are not the kit's render". The design's "exactly this check shape ... PASS" overstates
it as the evidence for G3; it is instructions:u over 14 patterns, B1 gap entries excluded, one run per cell. It is a
go/no-go census, not an evidence for the kit's row. Fix wording: "same predicate; the card and (b)1 are the evidence".

## Not findings / checked: see PROBED-AND-HELD

## PROBED-AND-HELD
- flipcand_design.md rev 2.4 verdict rule exists as cited: x1.044 floor (line 834, 841), 5-run MED/IQR rules 1-4, regime
  verdict LOSE > UNDECIDED > PASS > NEUTRAL, V1-V4 table (857-861), five regimes (line 811 ff.), arm A "main at unit 4" and B1
  "LC stated, kit renders the check" (line 803), drilled outcome (F) = V1 INVALID. The subject's V2/V3/V4 reading matches.
- flipcen_report.md C-b1 figures cited by the subject match: 860 entries, 388 stated, 472 unstated (= 860 - 388), length
  histogram sums to 388, EXACT 5,876 / HULL 812, 6 all-256, 10 cut with 124 offsets; 5 regimes PASS 0 LOSE (B1 and B2); control
  x1.014-1.017. (document reads: 12 numeric checks.)
- kit/premise_probe re-run: M0-M3, R0-R1 refusals reproduce as the subject's premise A-E (6 probes, 0 compiles).
- One-axis claim of arm B1 vs arm A (render only; fact withheld by `--harness=` checked by emit identity) holds as written in
  flipcand; the issue is only PC2-under-deny (EVIDENCE-2).
- Emitted `(?<=item )done` (1 pcrec compile): run landmark body is rx_reqrun__body with memchr + memcmp + `pos = cand + 1`
  resume, matching the design's "reject and resume at c + 1" and memchr_body in ofsskip.c (no context-dependent exit).
- Compile budget used: 1. Witness lengths reached: none built (reading and one emit); no plant was run.

## End
CRITIC COMPLETE
