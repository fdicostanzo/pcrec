# CRITIC PREMISE: r131 l2ready

## Findings

### PREMISE-1 — L2's text states the REV 3.3 re-check but never does it; the code-level re-check finds AHEAD sound, but one header premise L2 makes false (CONFIRMED; design/doc; effort small; blast radius: L2's text plus one emit_dfa.c comment)
§14.4 L2's REV 3.3 bullet says only that "L2's design must re-check any forward-scan re-entry ... before relying on it". Nothing in L2's text names a site or gives a verdict. L2 does rely on the re-entry: at the build tree `xyz(?=abc)` and `[a-z]?[a-z]a(?=bc)` already take the forward `handoff` row (`RX_DFA_PREFILTER "handoff"`, `RX_REQ_HANDOFF` "0" and "2", measured), and L2 gives them AHEAD runs at K >= 0, which `req_k_reentry_sound` (emit_dfa.c:9452-9455) admits.
I re-checked every forward-scan re-entry at ad8297a11, found by grep for `req_handoff_k`, `req_landmark_k`, `pcrec_fact_req_whole_run`, `pcrec_run_cons`, `whole_maxoff` and `fwd_reentry`:
 (R1) `pf_emit_handoff` + `emit_req_landmark_move` (emit_dfa.c:7975-8062). This is the forward DFA scan: the caller-facing DFA body (e.g. `ab(?=c)` is `RX_ENGINE "dfa"`, measured) and the VM hybrid's prefilter. It is gated by `pf_handoff_applies` (9467-9481: `req_k_reentry_sound`) and by FIRST's `handoff` row (`req_handoff_applies`, 9120-9121: K bounded).
 (R2) the hybrid prefilter's kept-hit init (14181-14192). It applies at K >= 0 only; at K < 0 it raises an internal error.
 (R3) the VM attempt loop's re-entry (rows `handoff-attempts` / `-unbounded`, 10883-10905). Each attempt there is a real fresh start, so it is sound at any K.
 (R4) the [REQ-PAST-LAST] stop (1156-1162, 9233-9255). Its premise is "every match holds the run at or after its start", which stays true on an AHEAD run.
 (R5) the forward offset/pin rows: `pf_window_of` (6974-7010), `pf_run_applies_common` (7525), `ofs_test_verifies_run` (7669-7685). These are consumed by construction, see PROBED-AND-HELD.
VERDICT: AHEAD at K >= 0 is SOUND on (R1)/(R2). The REV 3.3 failure needs a run byte BEFORE the protected fresh start `s''`. AHEAD's unconsumed bytes lie after the consumed end `e`, and the in-flight true match and the fresh match the move protects share that end. The consumed tail cannot straddle `scan_position` while the machine is in its start state: the rest of the tail, `t2` with `|t2| < tail.n <= minw`, would have to be accepted from the start state, and no match is that short. So the whole run `tail ++ rg` lies at or after `scan_position`, at offset <= K = `rn_tail_off(maxw, tail.n)` from `s''`.
EVIDENCE (emulated L2, not a build): I took the shipped matcher of `[0-9]?xyz(?=abc)` (forward `handoff`, K 1) and of `x?xyz(?=xya)` (K 1, self-overlapping) and patched only `rx_reqrun__body` to look for the AHEAD run (`xyzabc` / `xyzxya`, the same K 1 as `rn_tail_off(4,3)`). Scratch: premise/emu/patch.py, diff.py. Against libpcre2 over every start offset of token-built subjects of 1-20 bytes: 3,081 + 3,961 cells, 0 differences. CONTROL: the same patch with the wrong run `yzabc` (stated K 1, true offset 2) gives 29 differences in 981 cells (e.g. `aaxyzz1xyzabcxabc` from 2: (7,10) against (6,10)), so the probe can fail.
WHAT L2's TEXT MUST ADD:
 (i) the site list and the verdict above.
 (ii) A restatement of `pf_emit_handoff`'s header premise at emit_dfa.c:7997-7999, "whose run lies at or after s'' (K >= 0: the run is consumed)". That parenthetical becomes FALSE at L2 (an AHEAD run at K >= 0 is not wholly consumed), although the conclusion holds for the reason above. This is the same kind of restatement L3 owed.
 (iii) The handoff witness REV 3.4 asks of L2: "L2 brings its own text and check with a witness (D77)". The emulation pair is a ready witness/plant shape: run shifted by one, red.
 (iv) A sentence closing emit_dfa.c:14185-14188's pointer ("L2 brings its own init with a witness if it re-enters on a negative K"). AHEAD is never negative, and BACK's `++ rg` clause is at K < 0, which (R1) declines, so L2 brings none.

### PREMISE-2 — `RbTopRow` has a mandatory `displaces` member, and D-4/L2 give the AHEAD row none (CONFIRMED by code; design; effort small; blast radius: TOP)
src/facts/req.c:1666-1675 declares `RbTopRow { when, cand, displaces, arm }`. `rb_top` (1741-1757) calls `rb_top_rows[i].displaces(...)` for EVERY row, with no NULL test. D-4's table (columns when / candidate / extent / arm / built by), §5.2's TOP row and L2's Feature bullet all predate REV 3.4 and have no `displaces` cell, so the build lane would have to invent AHEAD's.
Does REV 3.4's pick rule extend to AHEAD? Its stated reason does NOT transfer. The rule exists because the forward re-entry is declined at K < 0, and AHEAD's K is >= 0 (PROBED-AND-HELD), so AHEAD never meets that decline.
A NEIGHBOURING loss shape does apply to AHEAD. FIRST's `handoff` row needs a BOUNDED K (emit_dfa.c:9120-9121). So an AHEAD candidate at UNBOUNDED K (a tail after an unbounded part) that displaces a consumed `best` at BOUNDED K drops the forward handoff. This is the symptom REV 3.4 measured (x10), with a different cause.
 Witness, measured today: `foo\d+xy(?=zwvu)` has `RX_REQ_RUN "666f6f[30-39]@0"`, `RX_REQ_HANDOFF "0"`, `run-pinned`.
 Hand-derived at L2 from `rn_more_info` (req.c:467-471): AHEAD `xyzwvu` (info 48) beats `foo[0-9]` (28). K becomes unbounded, so the handoff is lost, and `req_byte` and the pin move to the 2-byte consumed `xy`.
 The consumed analog `foo\d+xyzwvu` makes the same trade TODAY: run `[0-9]xyzwvu`, handoff none, `memchr`, measured. So this is the run choice's general policy, not an AHEAD defect. Even so it is a BASE->L2 stamp move, and D191 addendum 1(b) wants the census to expect it.
Ruling needed in L2's text: AHEAD's `displaces` is either "always", with the census counting the unbounded-displaces-bounded shape (my leaning), or BACK's clause (2) shared. Either way D-4's table gains the column it already has in code.

### PREMISE-3 — the `(?<=foo)bar(?=baz)` predictions are false on the default route at the build tree (CONFIRMED by code + measurement; answer-witness/test-expectation; effort small; blast radius: L2's census expected movers, its Tests row, §14.2's L2 cell)
L2's census expects `foobarbaz` at -3 (consumed `[3,6)`) from the BACK row's `++ rg` clause. Its Tests bullet lists "listing `foobarbaz` at -3". That text predates REV 3.4/3.5.
At ad8297a11, `rb_top_back_displaces` (req.c:1727-1732) refuses BACK on every `fwd_reentry` compile whose consumed `best` is non-empty at a bounded offset. Here `best` is `bar` at K 0 (facts.c:259-261 sets `fwd_reentry` true on the default engine).
MEASURED:
 - default route today: `RX_REQ_RUN "626172@0"`, `RX_REQ_HANDOFF "none"`, `run-pinned`. L3's `foobar` was refused.
 - `--engine=vm`: `"666f6f626172@3"`, `RX_REQ_HANDOFF "-3"`.
So at L2 the `++ rg` candidate is refused on the default route as well. The hand-derived default-route result is AHEAD's `barbaz` at K 0. `foobarbaz` at -3 holds only under `--engine=vm` or `-fno-req-handoff`.
L2's census rows, the W row for this pattern, and §14.2 (whose "today" cell `626172; 0` is the default route's) must be read PER ROUTE, as §14.2's REV 3.4 preamble (span_arms.md:1427-1428) already requires of L3's cells.

### PREMISE-4 — three filed plan rows fire on "L2's design", and L2's text neither discharges nor defers any of them (CONFIRMED; design/process; effort small; blast radius: plan rows)
R/subject/plan.md:
 - :415-418 [L3-CONS-REENTRY]: "trigger: L2's design (L2 must re-check every forward-scan re-entry anyway ...)"
 - :421-424 [L3-BOUNDED-RUN-REFINE]: "trigger: L2's design, or a measured loss from a bounded run that hands off nothing"
 - :433-436 [L3-BYTE-LANDMARK-WIN]: "trigger: L2's design, or a bench pattern that reaches the shape"
§14.4 L2 (frozen at REV 3.5) mentions none of them. L2's text should state, for each row, whether it fires at L2's build and why. My reading:
 - [L3-CONS-REENTRY]: PREMISE-1's argument (every keyed byte at or after the protected fresh start) IS the argument that row needs. Re-asking `run[cons_lo..)` at `K' = K + cons_lo` keeps only consumed and later bytes, so the row's soundness question is answered in principle. Its build still needs a second search site, so it stays on its own go.
 - [L3-BOUNDED-RUN-REFINE]: fires if PREMISE-2's shape shows a measured loss in L2's census.
 - [L3-BYTE-LANDMARK-WIN]: AHEAD does not reach its shape, which is an empty consumed best with BACK. Not fired, with that reason.

### PREMISE-5 — the build go's "record at main" is an untracked file, and no decisions entry records l2-go (CONFIRMED; doc; effort trivial; blast radius: the go's provenance)
The brief cites "docs/dev/owner.md line 24 at main". Line 24 of the live file reads, word for word, "l2-go: go (12-01; readiness critic when a slot frees)", so the TEXT matches. But `git -C .. show ad8297a11:docs/dev/owner.md` answers "exists on disk, but not in 'ad8297a11'", and `.gitignore:37` lists `/docs/dev/owner.md`.
The go therefore has no committed record at main beyond plan row [REQ-LOOKAROUND] next: ("next: L2 GO (owner 2026-12-01, l2-go)"). decisions.md D191 (10175-10184) has no l2-go addendum. The line is also the manager's summary in the owner view, not the owner's verbatim words.
Proposed: a D191 addendum 4 recording l2-go (date, the owner's words if any were given, the readiness critic condition). Its effect would be that §14.0's binding-rulings list can cite it as it cites D191.1.

### PREMISE-6 — STANDING (general form + unlocks): AHEAD is the 4th candidate form in a 2-row table; one context-join form and one re-entry predicate over the extent (SUSPECTED design gain; design; effort medium; blast radius: TOP, `req_k_reentry_sound`, `displaces`)
FAMILY, by grep:
 - TOP's candidate forms: `lg ++ head` (BACK), `lg ++ head ++ rg` (BACK's L2 clause), `tail ++ rg` (AHEAD) and `head ++ rg` (AHEAD, all). That is 4 forms spelled in 2 rows, each with its own offset and extent arithmetic (req.c:1677-1737; D-4).
 - The re-entry guards: `req_k_reentry_sound` (sign of K) and `displaces` (bounded/empty best), two predicates about one fact, "does the re-entry key on a byte before the fresh start".
 - D164 E2's ruled-unbuilt `X(?=Y) -> X END_MARK Y` (graph_form_arch.md:279): AHEAD's `rg.n` IS that mark's distance.
 - The end-window/`$` mark (D164 B3, built).
GENERAL FORM: a run is a stretch at signed offsets with a consumed sub-extent `[cons_lo, cons_hi)`, and every TOP candidate is ONE join `side(lg) ++ consumed ++ side(rg)`: K = `-|lg|` or `rn_tail_off(...)`, extent `[|lg|, |lg| + consumed)`. Forward-re-entry soundness is ONE predicate over the extent ("the re-asked stretch excludes `run[0, cons_lo)`"). Today's K-sign test is the special case `cons_lo > 0 <=> K < 0`, true of the current rows.
UNLOCKS, each with its trigger:
 (U1) TOP's rows collapse to one join row with a sides column. Trigger: L2's build itself (the 3rd-4th member, the forest-for-trees threshold), or the next side candidate (a variable lookaround's fixed part).
 (U2) the re-entry keyed on the extent, not on K's sign. This is [L3-CONS-REENTRY], whose trigger already fires at L2 (PREMISE-4).
 (U3) `displaces` keyed on "keeps a re-entry" rather than on boundedness. This is [L3-BOUNDED-RUN-REFINE]. Trigger: PREMISE-2's shape measured as a loss in L2's census.
 (U4) if E2's end mark lands, AHEAD's bytes become consumed text of the lowered machine and the extent rule must be re-read. Trigger: the e2-placement row being built (owner 12-01: "agree with lean, a row").

## PROBED-AND-HELD

- BUILT STATE (§14.0, §8's ordering "L1, L3, L2"): HOLDS.
  - d68a1294c (L1), d92d672be and b4c2d4431 (L3, abi 112) are ancestors of ad8297a11 (`git merge-base --is-ancestor`).
  - `git diff --stat 65671e1d6 ad8297a11 -- src/facts/req.c` is empty.
  - The pieces L2 reads exist: RM-4 `pcrec_run_scan_index` (req.c:1805, facts.h:158), `rn_cmp` (req.c:548-556), `RB_ROW_EACH` (req.c:450), `ReqRun.cons_lo/cons_hi` + `pcrec_run_cons` (facts.h:117-130), `rn_scan_mass`'s D191.2 comment (req.c:473-478).
  - L2's "Remodel commits: none of its own" holds.
- D-7 "AHEAD has omin 0", and "an AHEAD candidate's K can be negative only under W-L9's plant": HOLDS.
  - `pcrec_run_omin` = `whole_maxoff < 0 ? whole_maxoff : 0` (facts.h:139-142).
  - `rn_tail_off(maxw, n)` = `maxw - n`, or UNBOUNDED (req.c:753-756). The stored tail is a guaranteed suffix (<= min width <= maxw), so K >= 0.
  - The extended length `maxw - (tail.n + rg.n)` gives -1 on `[a-z]?[a-z]a(?=bc)` (maxw 3, 2+2). BACK's `++ rg` clause is negative by design, but it is BACK's candidate, not AHEAD's, which the sentence scopes to.
- "the pin reads the consumed extent (already, from L3)" and "`req_byte` stays in `bar`": HOLD.
  - The pin is clipped to `pcrec_run_cons` (kset.c:304, 372). `pcrec_req_pick` uses the consumed extent (req.c:1841-1842).
  - `bar(?=baz)` today: `req_byte` 98 (facts, measured).
  - `pf_window_of`'s widening is bounded by `walk_proves` (`d < nwalk`), and the k-set walk stops at the first depth that can accept (kset.c:245, 260-262; assertions passed). So no widening states a byte past the consumed end.
  - `ofs_test_verifies_run` (emit_dfa.c:7669-7685) declines when the kit's scan/verify positions fall past the walk. That is a lost opportunity, not unsound.
  - `req_landmark_k`'s declined-run fallback reads `req_set_maxoff` of the HEAD member (emit_dfa.c:9306-9317). The head is a set member (consumed byte, `req_pres_spans` 1518-1550), never an AHEAD byte.
- D-14: "the kit scans any run position (D191.2)". HOLDS: `req_pres_spans` states the whole run, uncut, `omin` = `pcrec_run_omin` (emit_dfa.c:1538-1549). The consumed extent stays pcrec-internal (only `req_byte` and the pin read it).
- `fwd_reentry` (REV 3.5) = `!NO_REQ_HANDOFF && (engine != VM || FORCE_PREFILTER)` (facts.c:259-261): HOLDS. It has exactly one reader, BACK's `displaces` (req.c:1729). `req_k_reentry_sound` has exactly one caller (emit_dfa.c:9479).
- §14.2 "today" cells used by L2, measured at the build tree on the default route (1 compile each):
  - `bar(?=baz)`: `626172`, K 0, dominated, handoff none. HOLDS.
  - `[a-z]?[a-z]a(?=bc)`: none, K 2, emitted, handoff 2. HOLDS.
  - `(?<=foo)bar(?=baz)`: `626172`, K 0. Holds on the default route only, see PREMISE-3.
- Owner quotes, word for word against R/subject/decisions.md:10177-10178:
  - D191.1 ("**BUILD GO** (Frank 2026-11-09, "Go on build") ... L2 after the kit's delivery of R-38 plus one readiness critic on its changed text"; "a unit whose census finds NO mover anywhere stops and reports") is EXACT.
  - D191.2 ("the run crosses as ONE uncut span with byte sets at signed offsets from the attempt start; nothing about consumption crosses the seam") is EXACT.
  - Note: D191.2 is the record's ruling text (no quotation marks in the record), not the owner's verbatim speech. §14.0 says "quoted" of the record, which is accurate.
  - owner.md:24's l2-go text is exact as well (PREMISE-5 covers its record status).
- (b) PLACEMENT/FORM: HOLDS.
  - L2 adds one row to the existing TOP table (`rb_top_rows[]`, req.c:1735-1737) and its candidate is built by `rn_app` over at most `PCREC_MAX_REQ_RUN_SCAN` = 32 stored positions (limits.def:409).
  - It adds no lookaround mechanism, no second walk and no table beside TOP. It has no loop over a user-controlled size: the rows are fixed at 2, the join is bounded by 32, and it reads the walk's existing `rg`.
  - That is a facts READER, as graph_form_arch.md:268/275/285/409 places it ("[REQ-LOOKAROUND] L2 | nothing from the form").
- Emulated-L2 re-entry (PREMISE-1): 7,042 cells (3,081 + 3,961), 0 differences against libpcre2; control 29/981 red.
- MINIMUM WITNESS LENGTH reached by the probe pool: subjects of 1 to 20 bytes, every start offset. The smallest control witness found is 17 bytes.
- Compile budget used: about 45 pcrec compiles (budget 500).

CRITIC COMPLETE
