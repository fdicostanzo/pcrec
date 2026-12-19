# r251 memfn-landctx-design (DESIGN mode) — DRAFT with PROPOSED dispositions

Coordinator: crit-memfn-landctx-design (opus). Launcher: the memfn KIT manager (rules this draft). Date 2026-12-19.

## Subject

- docs/design/memfn/landctx_design.md, PROPOSED rev 0, commit 03a7f61ef (branch lane/memfn-landctx; its only commit
  past main). The kit's design answer to R-55: a reject-only LEFT CONTEXT check on PRE presence entries
  ([FLIP-LOSSES] unit 3).
- BUILD tree: main 6c2473822 (= origin/main = the kit branch lane/memfn-r51, no code difference). Review worktree built
  with gcc-16; a trace compiler (-DPCREC_CAND_TRACE -DMF_TRACE) in the round's kit.
- Rulings frozen at 6c2473822 (decisions.md, plan.md, requests.md, responses.md, dev_journal.md). FREEZE DRIFT: none
  (main, the subject branch and every ruling file unchanged at hand-back).
- FREEZE NOTES:
  - The owner's "kit-start: go" has NO decision record. Its only record is main's priority note
    (requests.md, "Priority note (main, 2026-12-19)"). The subject reads it correctly: a session start, not a build go.
  - The lane's premise probe (docs/dev/lanes/landctx_evidence/premise.c) was denied to the critics. The coordinator
    wrote its own probe (kit/premise_probe.c): the premise HOLDS. Members with omin -3, terms -3..0 or one term at -1
    are refused, the run with start -5 is refused, and both controls are accepted, with the refusal texts the subject
    quotes. Three lenses re-ran it.
  - Records located: `context-producer-home` in docs/design/plan_row_bodies/REQ-LOOKAROUND.md (2026-11-18 OWNER
    RULING); D212 + add. 1 at decisions.md ~10475-10483; C-b1 PROCEED at dev_journal.md ~29222 ("flipcen DONE");
    D211 + add. 1 at decisions.md ~10462-10473. flipcand_design.md's own STATUS line reads "PROPOSED, rev 2.4" at the
    freeze.

## Verdict (proposed)

**NOT READY for a build go as written. A one-revision text fix makes it ready. No answer-level defect was found.**
The soundness lens applied the ASSIGN rule and the illustrative render AS WRITTEN. It spliced them into the real
emitted artifact at every landmark site: both member sites (entry and re-entry) and the run function. Coverage: 18
patterns, about 39,000 find-all runs, each run against a guard page below 0 AND above n. Result vs libpcre2: 0 diffs,
0 faults. Sabotage splices (bound dropped, off-by-one, floor = lo, entry-only, re-entry-only) all went red, so the
drill reaches every site. The run-context ORIGIN is right: the returned `cand` is always run position 0.

The gap is the MECHANISM text for the MEMBER landmark (cluster A). The design says the context terms come from
`wf_parts_prepare` and render through `verify_chain` for both landmarks. In today's code neither is on the member
landmark's path. Built literally, the member landmark either fails the define or is declined to the generic row,
while PCTX reports PC1. Further defects:
- A SIMD-layer decline (vrun).
- A comment-scaffolding move the design rules out.
- A missing `start` refusal.
- The spec and enumerating-check sets are incomplete.
- Several check rows cannot fail on the defect they target.

## Lenses as run

| lens | model | one question | why chosen |
|---|---|---|---|
| premise | opus | is every "today the tree does X" sentence true at the build tree, and does each KEPT function have the property the new text needs? | design: new mechanism/seam (premise row) |
| slots | opus | does every reader of a widened entry go through one home per question; does any new piece duplicate an existing home? Census first. Standing questions (sibling of a family; general form + unlocks) assigned here | table/slot/mechanism (slot tracing) + the two standing questions |
| sound | opus | applied as written in the REAL emitted artifact, does the rule move an answer or read outside [0, n)? (member and run landmarks) | a filter rule claiming answer identity; splice into the real artifact (r216 lesson) |
| ruling | opus | does the design agree with every ruling and with R-55, and what follows? Plus the caller-facing contract (deny row, abi, spec, enumerating checks). The only lens that verifies owner quotes | rulings relied on + caller-facing contract + "adds a row to a table checks enumerate" (r209) |
| evidence | sonnet | can each proposed check/evidence item fail on its target defect; does the plan read the rulings' bar? Plants assigned here | measured quantity + checks (measurement + check adequacy) |

Not staffed: complexity (the check is O(w) per hit with w <= 8, and a rejected hit resumes at c + 1, so the scan stays
linear; noted by the sound lens, not drilled), adversary (no trust boundary), cost-and-overlap (no build proposal yet).

## Which lens caught what

- Cluster A (member landmark render path): sound, premise and slots, by three routes. Sound spliced the rule and asked
  where the terms come from. Premise traced the kept readers. Slots traced the gate contracts.
- Comment scaffolding: premise AND sound, independently.
- SIMD decline and the `start` refusal: premise only.
- Spec hunks, enumerating checks, the abi wording sites, the KR namespace: ruling only.
- Check and evidence adequacy: evidence only.

## Findings, consolidated, with PROPOSED dispositions

### A. The MEMBER landmark's context has no source or writer on the path the design names (SOUND-1, PREMISE-1, PREMISE-2, SLOTS-1, SLOTS-2, SLOTS-3) — design — **FIX-NOW**
Verified by the coordinator by quoting the cited lines at 6c2473822:
- (i) `verify_chain` is called only from ofsskip.c (:372, :402, :422) and, via `ofs_verify_chain`, from vrun.c
  (:617, :647). The member landmark is precheck.c `landmark()` (:302). It prints its own memchr expression from the
  hooks and never reaches `verify_chain`, whose text hard-codes `subject[cand + %d]`. So "both landmark renders call
  it" (subject (4), and "The render at the scalar layer") is false.
- (ii) The member part is pcrec's `preds[0]`, one term written from the gate byte (emit_dfa.c:1759-1764). It is not
  the pspans entry the design widens. `wf_parts_prepare` runs only under `wf_has_parts` (compose.c:1057-1059,
  window_parts.c:26-46), which a member-only site (`(?<=abc)z`) never meets: no `run_part_terms` trace record.
- (iii) If context terms are written into `preds[0]`, three kept checks break:
  - `pres_layout_check`'s `part_is_byte` requires `nterm == 1` (compose.c:711), so mf_define FAILS (not a decline).
  - `single_byte`/`only_byte`/`byte_landmark` read `term[0]` (precheck.c:55-63, :124, :381), so the memchr byte
    becomes the outermost context byte.
  - The gate contracts serve only NONNEG (precheck.c:440 `[FLD_preds]`, :458 `[FLD_floor]`, ofsskip.c:1002
    `[FLD_pred]`). Since cl_preds (gate.c:395-407) classes any negative term as CL_BACK, every PC1 site is DECLINED
    to `generic` before its predicate runs.
- (iv) The order is circular. PC1 holds only if "the render row admits it", but the terms that row's admission reads
  are written "under PC1". Today parts are prepared before the row is picked (compose.c:1193 then :1209).
  Under `no-precheck-assign-byte`, `generic` WOULD render negative terms, which contradicts "PC1 does not hold".
- (v) No accessor answers (site, class) -> landmark entry. Today that mapping exists only inside
  `pres_layout_check`, finder.c and pcrec's `req_pres_head`.

Fix shape for the revision:
- Name the member path's term source. For example, the kit maps `ret_pred` 0 to the entry its P3 `set_pick` chose and
  reads that entry's context via `kit_pres_ctx`.
- Name one landmark-entry accessor.
- List `pres_layout_check`, `precheck_parts`/`single_byte`/`only_byte`/`byte_landmark`, gate.c's CL_BACK and the
  three contract cells as KR-0/KR-1b readers.
- State the evaluation order of `pc` against the render-row walk, and how a generic render is recorded in PCTX.
- Say which spelling the one chain writer takes (parameterised subject/candidate, or a landmark that declares them).
- Restrict the widened admission to part 0, not the set rest.

Answer risk: low. The soundness drill held, and `generic` bounds negative reads (generic.c:155-166). The risk is a
build that does not do what PCTX says, which is the design's own `pctx-trace-lies` class.

### B. Prepending context to the derived run part declines `vrun-w16/w32`; "RX_MEMFN_FORMS does not move" is false at `-fmemfn-simd` (PREMISE-3) — speed (SIMD layer) + doc — **FIX-NOW**
Verified:
- vrun.c:233 `if (p->nterm != 1 || p->plan_hint != 0) return 0;`.
- Repro: `kit/trb/pcrec --features all -p rx -fmemfn-simd=x86-64 --pattern '(?<=foo)(?i)bar'` prints
  `run_part_terms ... terms=0:RUN:3`, `chosen=vrun-w16`, `#define RX_MEMFN_FORMS "vrun@w16"`.
- With w SET terms prepended, `nterm` becomes w+1 and the site falls to fn-pair.
- Also, the lever-only mfind-w16/w32 rows render through `ofs_verify_chain`. So "PC2 by construction at the SIMD
  layer" is not by construction.

Fix: keep the context out of the part vrun admits (vrun reads the own-positions part), or state the move and report it
in the layer row.

### C. `run_comment` changes branch and text under PC1: "no new comment line" and "no abi step" are false at `-fcomments` (PREMISE-4, SOUND-2) — doc / abi accounting (D76/D94/D207) — **FIX-NOW**
- precheck.c `run_comment` (:164-235) branches on `p->nterm > 1` (:186) and lists every SET term offset
  (`set_positions`, :157-162). A widened `(?<=item )done` part would print "a set test at each of positions -5..-1",
  as an extra line, and the run sentence would no longer describe the return.
- Fix: list `run_comment` among the readers and exclude context terms from it (keeping the text), or word the comment
  and own the step.

### D. "w > MF_MAX_BACK already refused as `start` below -MF_MAX_BACK" is false for the RUN entry (PREMISE-5) — design — **FIX-NOW**
- Verified: the `start < -MF_MAX_BACK` refusal is window_check.c:61 in `wf_check`, over `site->alts`. A pspans run is
  checked only by `pres_run_check`, whose one `start` rule (`!= 0`, compose.c:604) is the one KR-1a relaxes.
- Fix: KR-1a states `start >= -MF_MAX_BACK` (and `ctx_exact` bits >= w refused) as NEW refusals with witnesses.

### E. Two kept-function contracts change but are called unchanged (PREMISE-7) — maintenance — **FIX-NOW** (text)
- (a) `kit_pres_run_span(s, run)` takes no art. The design's "copy in the art's arena" is a signature change at 4
  callers plus one allocation per call (per define and per `mf_ask`). A by-value `mf_wspan` view needs neither.
- (b) `run_part_terms` counts its terms against MF_MAX_TERM as a define ERROR (window_parts.c:161-167). The w
  context terms must be in that count, with an over-limit site falling to PC2 rather than failing.

### F. The read bound below the candidate already has writers and two readings of §14.7 (SLOTS-4) — maintenance — **FIX-NOW** (one paragraph)
- `generic.c` `pred_test` (:155-166) already writes `cand >= d` per negative term.
- pffind.c:224-226 holds a context-stop FIND to `floor == lo`.
- The design adds a third writer (`verify_chain`'s `cand >= w`) and bounds by 0, not `lo`.
- Fix: name the shared bound helper, or argue why the contiguous one-compare form differs. Say why the presence check
  reads below `lo` while a context-stop FIND may not.

### G. Incumbent homes not argued: fd PRES slot vs the new `pc` table, and FD slot=PRES record vs PCTX (SLOTS-6, SLOTS-7) — design/doc — **FIX-NOW** (one sentence each)
- finder.c's `fd_pres` (slot FD_PRES, rows P0/P2/P3/P4/P9) is the incumbent per-presence-span first-match table, with
  its own per-span MFTRACE record.
- Fix: the design says why a filter choice must not be a slot there (the PRES links are PROVEN facts on the OFF
  layer, and the firewall keeps context out of them), and why PCTX is a separate record kind rather than fields
  appended to FD slot=PRES.

### H. General form vs Q-1; the wspan already carries the CORE-outside cell [CTX-FACTS-NEG] would need (SLOTS-5) — design — **FIX-NOW** (argument + unlock row)
- The member spelling in TERMS cannot carry an "absent satisfies" cell. `mf_wspan`'s core_lo/core_len can.
- Fix: the design states the general form (a signed-start span, core, a per-position exact mark), argues Q-1 against
  it, and lists [CTX-FACTS-NEG]'s absent cell as an UNLOCK with a trigger.
- The ruling lens notes that no stated position needs "absent" today: flipcand "NEGATIVE WIDTH-1 MEMBERS: NOT TAKEN".
  So this is a general-form/unlock item, not a defect.

### I. Unlock triggers U-b and KR-2 name quantities no planned record or run produces (SLOTS-9) — design — **FIX-NOW**
- Each trigger names the record, column or run that produces its number. For example: PCTX or the card reports cost
  per rejected hit; a declined entry's context-weighted mass is printed somewhere.
- U-a names who runs its census.

### J. pcrec's trace readers of the run span change meaning on a widened run (SLOTS-8) — doc/maintenance — **FIX-NOW** (a note to main in the design; the change is unit 4's)
- MFPRES `runlen` reads `alts[0].spans[0].len` (memfn_sites.c:831), so it becomes w + L. C10 presence fixtures pin it.
- MFWSTMT (memfn_sites.c:880-889) prints every pspans part's `start`/`len`, and the cover-cap sweep's mover prediction
  reads it.
- Fix: the design's note to main names both. `runlen` = L with `ctx_w` beside it; MFWSTMT prints own positions or
  flags the context.

### K. Spec hunks incomplete: match_api §6.3.7¶11's "LEAST CANDIDATE" promise becomes false under PC1; registry §6¶8a and tuning §2.43¶3c describe one memchr; cli.md §1.16 has no row list (RULING-1, part of RULING-2) — doc (contract, D80) — **FIX-NOW**
- Verified: match_api §6.3.7¶11 reads "the pre-check's search block returns the LEAST CANDIDATE ...". Under PC1, a
  landmark occurrence whose context fails lies in [lo, c).
- Fix: the design names these hunks and their owner (pcrec's unit 4, where the fact is first stated, per D80), and
  drops the non-existent cli.md list hunk.

### L. Four enumerating checks the new deny row meets are named in no gate (RULING-2) — maintenance — **FIX-NOW**
- (a) tests/axes/memfn_arm.py population: `pres-ctx` default/simd rows go in as ASSERT_ZERO at KR-1b, and are
  re-classed DIFFER at unit 4. Verified (:15-22). Otherwise test-axes goes red.
- (b) tests/ci/cloud_axes_shards.tsv via test-cloud-population (`make cloud-reweight KIND=axes`).
- (c) registry.md §6¶8b floor 16 -> 17, plus the table and prose class list. axes_registry_check only tests
  rows >= floor, so a missed raise is silent.
- (d) tests/memfn/rows.tsv + row_floors.tsv for PC1/PC2: the reach walk lists the walked tables, so `pc` must join it.

### M. Q-5's abi-wording site list is incomplete, and the question is already ruled (RULING-3) — maintenance — **FIX-NOW** (text: an owed change, not a question)
- .claude/skills/pcrec-memfn-manager/SKILL.md:83-90 ("THE ONE EXCEPTION ... with pcrec's abi bump") and
  memfn/NOTES.md:154 also carry the pre-D207 wording.
- D207's Consequences already hand the memfn files to the kit to reword.
- The skill is the brief a KR-1b build lane runs under, and it would direct an abi bump the design rules out. Land
  the rewording before or with KR-1b, with sites found by grep.

### N. Unit ids KR-0..KR-2 collide with main's KR-1/KR-2 (D211 Consequences; flipcand rev 2.4 uses KR-2 for the R-54 amendment) (RULING-4) — doc — **FIX-NOW**
- Rename (e.g. LC-0/LC-1a/LC-1b/LC-2), with one line: KR-1 (D211) = R-55 = these units.

### O. The row-47 citation inverts its source (RULING-5) — doc — **FIX-NOW** (XS)
- flag_demote_map.md:788 reads "Rows 15 and 47 are carried as before". The design says [FLAG-DEMOTE] "did not
  carry row 47". The conclusion stands: row 47 is open, and R-55's step is its next event.

### P. R-55's **Gate** is not mentioned (RULING-6) — doc — **FIX-NOW** (XS)
- Add one header line: "Gate met: C-b1 PROCEED (dev_journal 2026-12-18, flipcen); ordered by the 2026-12-19 priority
  note". The kit's ledger carries no verdict notice.

### Q. G2's oracle reads the choice off PCTX: a control sharing a source (EVIDENCE-1) — design — **FIX-NOW**
- The driver derives the EXPECTED choice from stated facts alone (landmark entry, w >= 1, deny, render admitted) and
  holds the text and PCTX to it.
- Add plants `pctx-deny-ignored` and `pctx-never-pc1`. An untraced G2 pass cannot read PCTX at all.

### R. No gate can fail on "PC2 bytes are today's exactly" for a widened site (EVIDENCE-2) — design — **FIX-NOW**
- The corpus states no context, so emit_sweep cannot see it.
- Add a gate: a widened site under `no-pres-ctx` is byte-identical to the same site unwidened (member and run), with a
  plant that renders the loop under the deny. Arm A of the kit card and of (b)1 rests on this.

### S. Sabotage rows leave plausible defects uncaught (EVIDENCE-3) — design — **FIX-NOW** (rows + generator cases)
Rows or generator cases are needed for:
- (a) a SUBSET chain (chain-short / skip-outer), which needs per-position single-failure witnesses (w x w);
- (b) the wrong ORIGIN (scan hit vs `cand`, scan > 0). The sound lens showed the origin is right today; no row keeps
  it right;
- (c) a run floor `lo + omin` in place of 0;
- (d) the wrong ENTRY's context: distinct contexts per entry, landmark not at index 0, and a context leaking into the
  set rest's memchr loop;
- (e) a bound present in one render only.
Also EVIDENCE-8: the low guard page already exists in G2 (g2_pres_run.c layouts L and A). Reuse them, and state each
row's layout.

### T. The kit card cannot yield an actionable LOSE for the design's own flip case (EVIDENCE-4) — design — **FIX-NOW**
- The card has no hold-rate axis. Only ALL-HOLD is high-hold, and it is excluded from the LOSE rule and routed nowhere.
- It has two judging metrics, which flipcand's "one metric per cell kind" forbids.
- A synthetic site has no consumer cost, so PC1 reads as pure cost.
- There is no entry-kind axis and no 0-bit cell.
- Fix: define the card as information only, reported with (b)1's verdict and never narrowing anything; give it a
  hold-rate axis and one metric.

### U. Goal G2 quotes a different mechanism's numbers over a cell (b) leaves EMPTY (EVIDENCE-7) — doc/design — **FIX-NOW**
- flipspike's B was a seed fact, not a stated lookbehind context. flipcen says (b) does not serve `(?<=ab)c+` (LC
  EMPTY).
- Restate G2 over the representatives whose LC is stated, and name the exclusions.

### V. "Information bits" is defined three ways (EVIDENCE-6) — doc — **FIX-NOW** (XS)
- The design writes `8 - log2|S|`; flipcand and flipcen write `8 - ceil(log2|S|)`; "the context's" bits is a sum.
- Pick one (ceil, to match the census) and say sum vs per position.

### W. Pre-declared narrowing candidate (EVIDENCE-5) — PARTLY — **DOC**
- flipcand rev 2.4 says "nothing in this note pre-designs that narrowing", and V2 says no narrowing is "proposed in a
  row ... before that discussion".
- R-55 Asked (2) itself invites conditioning on stated facts, and D212 forbids APPLYING a narrowing first, not naming
  candidate facts.
- Proposed: keep "the stated facts a narrowing could read (w, sets, marks)" and drop the `b0` threshold form. The
  kit manager rules.

### X. Smaller doc items — **DOC**
- PREMISE-6: the "10 reads" count is right (premise and slots both reproduce it), but no command prints it, and the
  grep omits precheck.c's five part reads (cluster A).
- SLOTS-10: D198's "a reader of exact-plus-hull positions is proposed" trigger fires; cite it, and say whether N
  applies.
- EVIDENCE-8: the guard page already exists (folded into S).
- EVIDENCE-9: C-b1 is "the same predicate", not "exactly this check shape": different instruction mix, one run per
  cell. Reword.

## PROBED-AND-HELD (union, with counts)

- Soundness (sound): 18 patterns, about 39,358 find-all runs, both guard placements, START in {0, random, n}.
  - Member landmarks: exact/hull, (?i), head_max 1, w = 8 cut, overlapping occurrences.
  - Run landmarks: scan offset 2 and 6, WINDOW stretch, 30-position run, hull, overlap.
  - Result: 0 diffs, 0 faults.
  - Sabotage splices are red with min witnesses of length 1-16.
  - The run-context origin is right; `kit_run_floor` applies to the candidate only; the FIND-MINW guard is unaffected.
- Premise (premise, slots, evidence): the premise probe reproduces 6 of 6 arms. MF_SITE_ABI 30 holds on 5 of 5
  branches, MF_MAX_BACK 8, MF_CLASS_V 11. `kit_pres_run_span` has 4 callers. The 10 member `term[0]` reads hold. The
  run recognizers are LAYOUT-based on both sides. `run_part_terms` writes offset = j. ofs_fn_applies and run_part
  refuse negatives, and generic renders them with a bound. §14.5/§14.7 wording holds. No floor is stated at OFS/PRE.
  The MFPRES/MFROUTED outputs and the emitted `(?<=abc)z` text match.
- Census figures (flipcen C-b1): all 12 numeric checks match.
- Firewall vs proof rows: per-offset proof is built only for MF_OP_FIND (compose.c:402-418).
- Rulings (ruling): 7 owner/record quotes match word for word, and 6 R-55 restatements agree.
  - The pairs held: D211 DIS-5 vs a separate step 31; the priority note vs R-55's own priority line; flip-build-go's
    hold vs kit work (the scope ruling); D212's mark vs D77/Q-6; D168's absent cell (no negative members stated);
    D147 add. 9 / D144 item 4; D195; D207 "not a pcrec abi event".
  - Row 47 and [KIT-DENY-CLASS] are correctly raised. Q-4 is rightly addressed to the owner.
- Evidence: flipcand's verdict rule exists as cited (x1.044, V1-V4, five regimes). B1 vs A is one axis as flipcand
  writes it.

## By-id completeness

| id | disposition | consolidated as |
|---|---|---|
| SOUND-1, PREMISE-1, PREMISE-2, SLOTS-1, SLOTS-2, SLOTS-3 | FIX-NOW | A |
| PREMISE-3 | FIX-NOW | B |
| PREMISE-4, SOUND-2 | FIX-NOW | C |
| PREMISE-5 | FIX-NOW | D |
| PREMISE-7 | FIX-NOW | E |
| SLOTS-4 | FIX-NOW | F |
| SLOTS-6, SLOTS-7 | FIX-NOW | G |
| SLOTS-5 | FIX-NOW | H |
| SLOTS-9 | FIX-NOW | I |
| SLOTS-8 | FIX-NOW | J |
| RULING-1 | FIX-NOW | K |
| RULING-2 | FIX-NOW | L (cli.md part in K) |
| RULING-3 | FIX-NOW | M |
| RULING-4 | FIX-NOW | N |
| RULING-5 | FIX-NOW | O |
| RULING-6 | FIX-NOW | P |
| EVIDENCE-1 | FIX-NOW | Q |
| EVIDENCE-2 | FIX-NOW | R |
| EVIDENCE-3, EVIDENCE-8 | FIX-NOW | S |
| EVIDENCE-4 | FIX-NOW | T |
| EVIDENCE-7 | FIX-NOW | U |
| EVIDENCE-6 | FIX-NOW | V |
| EVIDENCE-5 | DOC (PARTLY) | W |
| PREMISE-6, SLOTS-10, EVIDENCE-9 | DOC | X |

Verification: the coordinator verified inline, by quoting the cited lines and re-running the one repro. No verifier
agent was launched, because every CONFIRMED finding is a code/record quote or a one-call repro (§6.2's allowance).
Checked: A(i)-(iii), B (repro), D, K, L(a), O, U, W. The SUSPECTED items (SLOTS-2..7, 9, 10; EVIDENCE-1..4, 9) are
design-argument findings whose fix is text. Nothing in them needs a run to settle before the ruling.

A D27 spec-first test author is RECOMMENDED for the G2 family once the revision fixes the contract (ASSIGN rule +
refusal table). The launcher decides.

## Lessons for the guide (proposed)

1. A design that names ONE shared writer/source for "both" of two render paths: the premise brief asks the critic to
   trace EACH path's actual writer and source at the build tree. Here, three lenses found the member path off both
   named functions. One brief line would have made it a single-lens item.
2. A design that widens a part's terms: COMMON lists the gate's FIELD CONTRACTS (row `serves` cells) as readers by
   class. SLOTS-1 found it, and the premise lens's kept-function sub-question did not reach the gate.

## Manager's ruling (kit manager, 2026-12-19)

- **Verdict: NOT READY as written; one text revision.** No answer-level defect: the sound lens's real-artifact splice (about 39k find-all runs, guard pages both sides) held, and its sabotage splices went red.
- **Every proposed disposition is ACCEPTED as drafted.** A-V are FIX-NOW; W and X are DOC.
  - W: keep the list of stated facts a narrowing could read (w, sets, marks), and drop the `b0` threshold form.
  - M: Q-5 is withdrawn as a question. D207's Consequences already hand the wording to the kit, so it becomes an OWED rewording, with sites found by grep. It lands before or with the build unit that adds the deny row. The pcrec-memfn-manager SKILL.md hunk is proposed to main at delivery (a shared file).
  - N: units are renamed LC-0, LC-1a, LC-1b, LC-2, with the line "KR-1 (D211) = R-55 = these units".
  - K: the spec hunks are owned by pcrec's unit 4, where the fact is first stated (D80). The design names them; the kit writes the kit-side ones.
- The fix lane is a FRESH opus lane (landctx2) on lane/memfn-landctx, briefed from this review. A re-check round follows. Main is asked for the number, with lenses on cluster A (member path), B, R/S and the fix-induced lens.
- D27 spec-first author for G2: ACCEPTED in principle, launched at the build go once the contract (ASSIGN rule + refusal table) is fixed.
- Proposed process changes:
  - The premise-row line (one writer shared by N render paths: trace each path's writer, term source and gate field contracts) is ACCEPTED into pcrec-critic SKILL.md and critics.md.
  - The COMMON splice-helper item is ACCEPTED into SKILL.md §5.
- Owner questions Q-1, Q-2, Q-3, Q-4 and Q-6 are main's to rule after this round (main 2026-12-19). This review attaches no ruling to them.
