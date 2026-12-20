# Review r264 — memfn-spans-u1check (DESIGN RE-CHECK, U1 ONLY)

Date: 2026-12-20. Coordinator: opus (crit-memfn-spans-u1check). DRAFT, PROPOSED dispositions; the kit manager / main rules.

## Subject (frozen)
- docs/design/memfn/spans_design.md REV 4 at kit commit 3e6db2895 (lane spansdes5 tip 47738f2ea; merged into lane/memfn-spans at 0bf5e02aa). Last reviewed revision: rev 3 f0abfc513 (r263).
- BUILD commit: kit tip 63da41214 (= 0bf5e02aa + wake-only commits). Code in src/ cli/ lib/ memfn/ tests/ scripts/ is identical to e541f8452 (the commit rev 4 cites) and to dc70d4dd1 (r263's base).
- Rulings frozen: origin/main 8dacf2778 decisions.md (D211 DIS-3, D212 add. 4, D186 add. 3), kit 63da41214 (memfn/CLAUDE.md:8, d3e03226d). Freeze drift at hand-back: NONE (lane/memfn-spans, main feb75f7a4 and origin/main 8dacf2778 unchanged; code diff empty).
- FREEZE NOTE: the lane's evidence lives under the denylist (docs/dev/lanes/spansdes5_evidence/). It was copied read-only into R/lane/ only AFTER the coordinator's builder patch was frozen (sha 53741d34, .coord/frozen/), together with r263's u1_text.patch (identical to the committed docs/dev/reviews/...r263.../u1_text.patch).

## Lenses as run
| lens | model | question | why |
|---|---|---|---|
| BUILD (prototype builder) | opus | build U1 from rev 4's TEXT alone (every mechanism, table and contract edits included), with every U1 plant as a define | r263 lessons: the TEXT prototype decides identity, not the lane's |
| READYU1 | opus | (a) F40-F46, F76, F84-F87 at rev 4's text and the tree; (b) F84: each served field's PHASE vs fields.def; (e) MF_SITE_ABI step, refusals, writer list, cap, gate/plant nets | the round's one text question |
| SWEEP/DIVERGENCE | coordinator | (c) identity at both bases, (d) the plant vs its last count, then lane-vs-builder divergence | coordinator's own jobs, launched before reading lane numbers |

## The answers
(a) F40-F46 + F76 HOLD in rev 4's text and at the tree (READYU1 per-id table: F41, F42 (`--born`), F43 no trace, F44, F45, F46, F76 with DIS-3 character-identical; limits_check.sh 45/0 and `--list-limits` identical on the build). F85, F86, F87 (a), (d) HOLD. F87 (b) and (c) NOT FIXED as text (READYU1-1, READYU1-2 below: doc only).
(b) F84 FIXED. All 46 MF_PH_DEFINE fields in fields.def are served by `FD_CT(..., use_none, KD_ALL, NEED_ALL, MF_ANY, LY_ALL)` (FD_SERVES_COMMON + FD_SERVES_REST + the four columns); every unserved field is USE or RUN phase (READYU1, builder's contract check, coordinator .coord/fields_phase.txt: three independent derivations agree). Every phase in rev 4's per-field table matches fields.def. The ask walks at MF_PH_DEFINE (compose.c:1221, finder.c:577) and gate.c:826 skips other phases.
(c) The builder's U1 (from rev 4's text; .coord/frozen/u1_text.patch, 21 files) vs BASE, whole corpus (8,091 argv rows, 489 composition files), EVERY stream (c-default, c-vm, emit-ir-vm, facts, emit-ir-auto x4, stderr, composition, dumps): **0 movers, 0 asymmetric at the BYTE base and 0 / 0 at the UTF8 base**; emit_sweep DONE rc=0 both (.coord/sw/u1_byte.log, u1_utf8.log).
(d) U1's plant (the STAY rows' `body` column 0), built from the same source with one define: **c-default 1,728 movers, c-vm 0 = the last known count (1,728 / 0) exactly**; RED (rc 1). The second plant shape (`need` CM(N_OPTIONAL) only): 1,728 / 0, RED. The plant is also the reach control: it differs from the identity build in one contract column, so the identity 0 is read on a path the corpus reaches 1,728 times. The builder's MF_TRACE build shows `fd_admit` deciding S192 and S-step (`REACH table=fd row=S192 ... asked=2` on `.*=.*`).
(e) Consistent with four text gaps, all doc-level, none byte-moving (READYU1-1..4). The builder hit three of them independently (OC-2, OC-9, OC-4).

## Findings (PROPOSED dispositions)
- **F106 THE CAP's PLACE RESTS ON AN INVERTED LINE ORDER** [READYU1-1; builder OC-2]. Text :609-612 says `struct DfaForm` "precedes `pick_skip_states`"; at the tree `pick_skip_states` is emit_dfa.c:5538 and `struct DfaForm {` :6370. A define placed ahead of the struct does not reach today's `out[4]`; it works only because rev 4's own signature `pick_skip_states(const DfaForm *f, ...)` needs the complete type and so MOVES the function below the struct, which the text never says. r263 F87 (c)'s premise was read backwards. No byte. S01/S78/S614 anchors move with it. DOC (text fix before build): "the define ahead of `struct DfaForm`; `pick_skip_states` MOVES below the struct (it reads the complete type)".
- **F107 r263 F87 (b) NOT FIXED: BORN ROWS IN row_map.tsv HAVE NO FORMAT** [READYU1-2; builder OC-9; lane did not build it]. row_map.tsv carries no `--gone` lines (`--gone` is reach_equal.py's CLI only, :144) and row_map.py:26-37 refuses `- - fd S192 U1` + `- - fd S-step U1` ("-/- is mapped twice"). The builder had to invent a born-line format, a parser key and a ROW_MAP_PIN token; the lane's prototype has no `--born` at all. DOC (text fix): born rows live on reach_equal's command line only (as `--gone`), section M unchanged; or name the row_map format change.
- **F108 THE ADMISSION WALK's OWN FACTS ARE UNSTATED; A ZEROED fd_facts IS U1's PLANT** [READYU1-3; builder OC-4; lane hard-codes REQUIRED]. `site_kind`/`layer`/`need` are the ASKER's `fd_facts` (gate.c:557-559, kit.h:136-140), not site fields; CL_OTHER is class 0, so an `fd_admit` that memsets and sets nothing is R2 on both rows: the 1,728-mover class (loud, emit_sweep catches it). DOC (text fix): "`fd_admit` states its walk facts as `fd_find` does (finder.c:695-714): kind `kind_cl(site_kind)`, layer `CL_L_OFF`, need from `pred.need`".
- **F109 G2's WALKER VALUE PER WRITER IS OPEN** [READYU1-4]. `fill_site` also builds the STRIDE family (a DFA_STAY stride site is refused by rev 4's own nterm/span_hi rules) and the NCASEs `ADVANCE-without-more/peek/step` meet the STEP-define refusal if DFA_STAY below 192. No artifact byte; G2 re-pin is red on a wrong choice. DOC (text fix): carry r260's rule (STRIDE or nterm != 1 -> VM_SPAN; >= 192 -> DFA_STAY; else DFA_EDGE; NCASEs DFA_EDGE).
- **F110 MFSTAY's `accepted` IS UNDEFINED; THE LANE's TRACE KEEPS `row=`** [coordinator divergence]. Text :593-595 gives `cap=4 accepted=<n>` and the N2 witness "`accepted` 6 / 5 / 5", which exceeds the cap, so `accepted` must count every KIT-accepted state; the lane prototype prints the chosen count (<= 4, cannot show 6) and still prints `row=?`, which rev 4 withdrew (F87 (a)). Trace-only; no artifact byte; no rev 4 identity number rests on it. DOC: one clause defining `accepted` (every state the kit accepted in the trace build, chosen or not).
- NOTED: builder OC-3 (K-stay at U1 tests DFA_STAY only: DFA_SEED does not exist until U2; text-silent, harmless); OC-8 (d27_frame case 14 = DFA_EDGE: lane and builder agree); OC-11 (no scanedge.c cite says "chooses": nothing re-pointed, as the text's "if any" allows). READYU1 noted :470 cites docs/summary/search_kit.md outside its own grep pathspec (harmless).

No FIX-NOW: nothing moves a byte or an answer; F106-F110 are text fixes that the build lane can carry as "listed text fixes".

## Divergence: the builder's patch vs the lane's (r263 u1_text.patch + rev4_delta_u1.patch)
Reconstructed lane tree: .coord/lanetree; per-file counts .coord/div_counts.txt. The mechanisms that decide bytes agree: the STAY rows' contract (both `FD_CT(..., use_none, KD_ALL, NEED_ALL, MF_ANY, LY_ALL)`), K-stay's predicate, the ask branch and STEP-define refusal, the refusals' two homes and order, pick_skip_states' order/stop/rc handling, the cap's home, the ride-along. emit_vm.c, memfn_sites.c, memfn_sites.h, arm_fixtures.c are identical.
- TEXT-SILENT (both legal, the text does not choose): KS2's encoding (lane: data columns + one matcher; builder: one predicate function per row); `fd_admit`'s `need` (lane CL_N_REQUIRED literal; builder from `pred.need`; same value on every pcrec site: F108); MFSTAY's spelling and `accepted` (F110); born-row format (F107: builder invented one, lane built none); plant placement for the prefilter decline (call site vs the test).
- LANE-DEVIATED: MFSTAY keeps `row=?` (rev 4 F87 (a) removed it) and `accepted` = chosen (cannot reproduce N2's 6); no `reach_equal.py --born`, rows_check section M or ROW_MAP_PIN edit (rev 4 :568-571 names them). All trace/check-side.
- BUILDER-DEVIATED: the FD ASK trace record prints a literal `slot=STAY` instead of reading `fd_slot_name[]` (text :1098 "one home ... the admission printed for STAY rows"); trace-only.
- WHICH THE NUMBERS REST ON: rev 4's U1 numbers (0 movers both bases, plant 1,728 / 0) rest only on mechanisms where the two builds agree; this round reproduces all three on the builder's own patch. No number rests on a divergence.
- PROVENANCE CAVEAT: both builds took r260's rev-1 U1 prototype as their mechanical base (identical internal-error text, identical untouched files), so they are independent only where rev 4 departs from rev 1 (the contract, cap home, refusals, scope table): there the shapes differ and the mechanisms agree.

## Verdict
**U1: READY WITH LISTED TEXT FIXES (F106-F110, doc only).** Main's condition is met on a blind text build: 0 movers at both bases (every stream) and U1's plant red at its last known count (1,728 c-default / 0 c-vm).

## PROBED-AND-HELD
46/46 DEFINE fields served; per-field phase table 9/9 rows match fields.def; refusal homes (compose.c site_check after :964-966; window_check.c wf_old_fields); MF_SITE_ABI grep 57 lines, 2 live readers (memfn.h:39, memfn/NOTES.md:97), both edited by the builder; DIS-3 character-identical; limits_check 45/0, `--list-limits` identical; MF_FINDER_MAX 32 vs 14; every net named in U1's GATE and PLANTS exists at the tree (sabotage rows S01, S78, S4130, S4252, S4063, S227, S614, S72, S615 present); smoke 30/30 identical; both plant shapes 10/30 smoke and 1,728 corpus movers.

## By-id completeness
F40 HOLDS (via F84 fix); F41 HOLDS; F42 HOLDS (`--born`), its row_map half F107; F43 no trace; F44 HOLDS (+F109); F45 HOLDS; F46 HOLDS; F76 HOLDS; F84 FIXED; F85 HOLDS; F86 HOLDS; F87 (a) HOLDS in text (lane prototype deviates: F110), (b) F107, (c) F106, (d) HOLDS. No critic interrupted; none unverified.

## Lessons (proposed)
1. A builder given an earlier round's prototype as a "mechanics reference" shares ancestry with the lane (which built on the same reference): state in the draft where the two are independent. Proposed skill text: "When the builder may use an earlier prototype as reference, the divergence section names which mechanisms derive from it in BOTH builds; independence is claimed only where the reviewed revision departs from the reference."
2. A text that cites a line ORDER ("X precedes Y") is checked by `grep -n` at setup (F106: r263 read :6370 vs :5538 backwards and the fix carried it).

## Manager's ruling (kit manager, 2026-12-20)

U1 is READY WITH LISTED TEXT FIXES (F106-F110, doc only), ADOPTED. Main's condition for re-attaching the owner's U1 go ("0 movers at both bases and U1's plant red") is MET: on a blind text build, 0 movers and 0 asymmetric results on all 11 streams at both the byte and the utf8 base, and the plant is red at its last known count (1,728 c-default / 0 c-vm). No FIX-NOW.
- F106-F110 are DOC: U1's build lane fixes them in spans_design.md as its FIRST commit, before any code. Of the five, F108 (fd_admit's walk facts) and F109 (G2's walker value per writer) bind the build. The lane states each choice in the text and builds that, and the code round checks them.
- The shared-ancestry caveat is ACCEPTED: both builds started from r260's rev-1 patch, so their agreement is independent only where rev 4 departs from rev 1. The protection where they share ancestry is the identity sweep on U1's REAL build (any mover is a STOP) plus its sized code round.
- Lessons are ACCEPTED into the pcrec-critic skill.
