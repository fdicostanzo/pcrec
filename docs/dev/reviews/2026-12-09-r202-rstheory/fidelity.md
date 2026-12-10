# CRITIC fidelity: rstheory (r202)

## Findings

### FIDELITY-1: the model runs scalar-viewed loops as if they were scalar-plain, though the note says that form is a gap (CONFIRMED; doc, plus where the evidence is filed)
- Where: rscheck.py `Machine.__init__` (the gap test keys on the token `forward_view_state`) and `traj` ("plain order checks the accept first"); note section 2 gap (2) and 5.2 ("the viewed form ... counted gap").
- What the emitter does: `dfa_accs[]` (emit_dfa.c:7288). `scalar-viewed` = `acc_emit_probe` as `emit_after_view`, so the accept is read AFTER the block (`acc_viewed_applies` = `u->views`, the D11 flag). It does NOT have to declare a `forward_view_state` local.
- Repro: `kit/emit.sh dflt '\bab(?:cab)*d'` (the K182 witness itself). The loop reads `if (forward_state == 0 && ...) {row}` and only then `if (rx_forward_accepts(...))`. rscheck reads this as `byclass=False`, i.e. scalar-plain, and keeps it (status ok).
- Sample (1 pattern in 40 of the rsgen pool, 381 patterns): 70 of 148 modelled dflt artifacts are scalar loops with the block first (58 seeded, 12 constant); 84 of 290 lever artifacts. EVERY modelled seeded scalar artifact is in this form (0 seeded artifacts read the accept first). So rssum's "scalar-plain" rows mostly hold scalar-viewed machines, and no seeded scalar-plain loop exists to test the "accept at L unread" clause.
- Effect on answers: none observed. (a) `traj` omits a block point wherever s0 accepts at q; s0 accepts in 0 of the 438 modelled sample artifacts. (b) The C's own order (accept read) is one of the two observations the model checks. (c) The "unread" instances on these artifacts are restarts this loop never performs; they inflate reject-UNSOUND.
- Fix: classify by statement order (block before or after the accept probe), not by the `forward_view_state` token. Correct the two gap sentences.
- Effort: small. Blast radius: the per-shape counts in 5.8 and the text of 1.3, 2 and 5.2.

### FIDELITY-2: "tables unread" are DFA by-class machines with a folded end table, not erased or VM forms (CONFIRMED; doc and coverage)
- Where: note 5.8 ("machines with no accept table, the pinned-start form, and the lookahead/reverse-pass forms: outside the model, section 6 `erased-scope`").
- Sample: all 33 "tables unread" artifacts (9 dflt, 24 lever) have:
  - `RX_ENGINE "dfa"` and `RX_DFA_START "reverse-pass"`;
  - `RX_DFA_UNIFORM_FOLDS` 2 or 3, no `rx_forward_is_accepting[]` array, but a `rx_forward_is_accepting_by_class[]` table;
  - every one is a trailing-lookahead pattern (`...(?=a)`).
- 14 of the 33 also enter through a handoff (`RX_REQ_HANDOFF "0"`, init `handoff_position ? ...`). Example: `kit/emit.sh lever '(?<=ab)(?=c)'`.
- Why this matters:
  - These are not erased machines (P0 holds there: the C answers are 0 wrong in my run), so section 6 `erased-scope` is the wrong home for them.
  - The gap is a reader limit: the end table is folded into `rx_forward_accepts`'s body, which `Machine.body` could evaluate as it already does for `step`.
  - It removes exactly the by-class loops that have a folded end view and a handoff entry, which is the B-7/D-2 territory (end table vs class view; the entry's accept).
- Effort: small (read the folded body). Blast radius: the coverage claims for the observation rows and the entry rows.

### FIDELITY-3: on handoff artifacts the model's "plain scan" is not the loop the C runs (CONFIRMED; doc and coverage)
- Where: rscheck.py init regex `forward_state = (?:\w+ \? .*? : )?(\d+);`, `fresh`, `traj`; note 1.3 "THE ENTRY".
- What the C does: it starts at the handoff hit h with `init(h)` (`rx_forward_state forward_state = handoff_position ? ... : 0`), so it has no block points in [f, h).
- What the model does: its regex accepts `handoff_position ?` as the initializer's guard, and it scans from f with init(f) as though there were no handoff.
- Sample: 17 of 148 modelled dflt artifacts and 95 of 290 lever artifacts have a handoff initializer (14 more are in "tables unread", FIDELITY-2).
- Consequences:
  - The emitted entry (the landmark search, the FRESH write at h, the accept read at h) is never executed by the model.
  - The `entry-*` instances are abstract on every artifact.
  - On handoff artifacts the in-scan block points are those of a scan the code does not perform.
- No answer risk found: the C end-to-end is 0 wrong on all of them (PROBED-AND-HELD).
- Fix: state that the entry is modelled abstractly, or parse `handoff_position` and model the entry.
- Effort: small (doc) or medium (model).

### FIDELITY-4: ADMIT has no row for the parked skip, which is every row on the primed machines checked (CONFIRMED; design)
- Where: note 1.3 (KEEP, FRESH, STALE, WALK) and 3.3 ("move, STALE | W = 0").
- What the emitter does: emit_dfa.c:5801-5811 (`reseeds`): "The `memchr` and `byte-class` forms jump over bytes the machine provably stays PARKED on ... they write nothing."
- How the note classifies it: by 1.3's own definitions this is STALE (L > q, state left s0), so ADMIT rejects it on every W > 0 machine. In fact it is a WALK (the plain state at L is s0).
- Sample: on the primed product, 155 of 155 primed artifacts' rows are such parked skips (byte-class 41, byte-class-bounded 16, memchr 67, memchr-bounded 31); no primed artifact has a writing row. Example: `kit/emit.sh lever '(?<!ab)a'` (the memchr row moves `scan_position`, no state write). Their C answers are 0 wrong.
- Consequences:
  - Read literally, ADMIT declines today's sound parked rows on primed machines.
  - The theory never names the property they rely on (s0 fixed by every skipped byte).
  - In the bounded check these landings are tallied as STALE reject-sound.
  - Every primed FRESH-restart instance in 5.8 is abstract: no emitted primed row performs one at HEAD (3d-B is unbuilt).
- Fix: add a "parked (stay) skip = WALK" row to 3.3 and 1.3, with the emitter's parked premise as its condition.
- Effort: small. Blast radius: 3d-B's re-plan (which rows to gate).

### FIDELITY-5: "16,172 machines" counts each dflt machine twice (CONFIRMED; doc)
- Where: note 5.8 and Summary ("on the 16,172 machines ... the two agreed").
- Evidence:
  - The committed `out/sweep7_rev1.sum` machine-level examples come in byte-identical pairs (`(?<!a)a*b [dflt]; (?<!a)a*b [lever]`).
  - In my sample, all 148 dflt-ok patterns are also lever-ok.
  - 60 of 60 compared had byte-identical forward tables and loop (the `kit/emit.sh dflt` vs `lever` forward-table and loop text, md5).
- Corrected counts:
  - Distinct machines are about 16,172 - 5,086 (dflt ok) = about 11,086: about 2,684 constant, 2,716 seeded, 5,686 primed.
  - The "132 seeded" EN-false are about 66 machines counted twice.
  - The four counts weight constant and seeded instances twice.
- Effect: the population totals are reproducible from the committed summary (FIDELITY-PH), but they count artifacts, not machines.
- Effort: trivial (say "artifacts", or dedupe by table hash).

### FIDELITY-6: what the bounded check's flags remove from the shipped default, and how the note reports it (CONFIRMED; doc and coverage)
- Method: the 1-in-40 sample (381 patterns), compiled with `kit/emit.sh B P` vs `kit/emit.sh B P --default`.
- `--engine=dfa` (dflt): 162 of 381 patterns (42.5 %) refuse to compile ("requires the VM engine").
  - Their shipped default is `RX_ENGINE "vm"` WITH a forward DFA scan carrying NEXT rows: offset-set(-bounded) 63, memchr(-bounded) 42, byte-class(-bounded) 23, run-pinned(-bounded) 17, handoff 7; 10 of them seeded.
  - Note 5.8 calls these 7,763 "no forward DFA". They are the erased hybrid scan (section 2 gap (1), section 6 `erased-scope`), which is 51 % of the dflt artifacts. The label and the share should be stated.
- `-fno-scan-edge` changes 62 of 157 default dflt DFA scanning artifacts (39 %) to `RX_DFA_SCAN_EDGE "range"`; 27 of them have goto edge loops. For lever: 119 of 290.
  - Section 2 gap (2) says these are "not executed by the bounded check's model (section 5.2 counts them as gaps)". They are never compiled, so never counted: the committed summary has 0 "edge/goto form" and 0 "scalar-viewed form" gaps.
  - ADMIT is evaluated on the un-rewritten table (B-2's stage), while the shipped loop runs on the rewritten one. No RUN evidence covers that pairing; the note does say no RUN evidence is claimed.
- `-fno-rev-end` and `-fno-landmark-walk`: no change in the sample to machine kind, loop shape (by-class, statement order), prefilter row or handoff.
- Machine kind and loop shape are identical between the check's flags and the default on every DFA artifact sampled.
- Never in the checked population yet emitted by default:
  - goto/edge forms: 27 dflt + 51 lever sampled;
  - VM-hybrid scans: 162;
  - by-class machines with a folded end table: 9 dflt + 24 lever (FIDELITY-2);
  - the D164 kind: 1 in the note.
  The note states the edge and VM gaps (with the labels above), misattributes the folded-end-table gap, and calls scalar-viewed a gap when it is modelled (FIDELITY-1).
- Effort: small (doc).

### FIDELITY-7: what applying abstract restarts leaves unchecked about the real rows (CONFIRMED as a statement; design; no answer defect found)
The model applies every L in [q, t(q)] with FRESH/STALE; it never runs the emitted NEXT rows. That leaves these real-row properties unchecked:
- (i) That the row's landing lies in [q, t(q)]:
  - the candidate-test arithmetic (`rx_ofsskip`'s `cand = q - 1`, `cand + 1 >= n`);
  - the n-1 fall-back;
  - the per-block NOMATCH exits (`if (subject_length - scan_position < K) return 0;`);
  - main HEAD's new `ofs_test_of` premise (offset >= 0).
- (ii) Which write each row performs (KEEP on no move, FRESH via `seed[cls(s[L-1])]`, parked), and that the reseed expression matches `fresh()`.
- (iii) The real statement order (FIDELITY-1).
- (iv) The handoff entry (FIDELITY-3).
- (v) That the rows are the same under the default flags (FIDELITY-6).

My executable check closes these end to end on the sample:
- Method: compile each emitted C with a driver calling `rx_search(s, n, f, spans)` for every subject over {a,b,c} of length 0..7 and every f; compare (start, end) with rsoracle's U.
- Results (C answer vs libpcre2):

| configuration | artifacts | wrong (subject, f) |
|---|---|---|
| dflt-chk | 219 | 0 |
| lever-chk | 380 | 0 |
| dflt-def | 381 | 0 |
| lever-def | 380 | 0 |

- G2 run: 0 wrong on all 4 configurations.
- Recommend adding this C-execution verdict to the note's check (about 4 s per pattern, all builds). It is the only evidence for (i), (ii), (iv) and (v).

## PROBED-AND-HELD

FIDELITY-PH. Scope of the runs: one sample (every 40th line of rsgen.py's pool, 381 patterns: 211 G0, 170 G1) plus the G2 list and the two named witnesses (21 patterns). Builds: dflt and lever, each with the check's flags and with `--default`. Budget used: about 2,510 pcrec compiles (cap 3,000) and 0 rscheck/rsrun pattern runs. Every subject over {a,b,c} of length 0..7 was tried at every start f: 24,604 (subject, f) pairs per artifact.

Model vs emitted C, line by line. Each item below matched the C, then held when executed:
- Init and `search_from ?`: init(0) = s0 on every form.
- Seeded cell `seed[cls(s[L-1])]`.
- Primed:
  - W comes from `forward_prime_position = search_from > W ?`, the same `before` the C walks over s[max(0, L-W)..L).
  - The cell is `pseed[row * PS + cls]`.
  - No sampled artifact has before < 0.
- By-class loops read the class entry when p < n and the end table when p = n (`emit_bound_accept`).
- Dead state 65535; the step expression is evaluated from the emitted body.
- The model's block point needs "s0 and nothing recorded"; s0 never accepts in any sampled artifact, so the order difference in FIDELITY-1 never arose.

Executed comparison (model vs C): for 438 modelled artifacts (148 dflt, 290 lever), `Machine.traj`'s plain end equals the compiled C's end on every (subject, f), nonzero f included: 0 differences in 10.8 M comparisons. The C itself runs WITH its rows, so this also shows the rows never changed an end on these artifacts.

C vs libpcre2 (FIDELITY-7): 0 wrong in all 4 configurations, about 1,360 artifacts.
- Includes the default VM-hybrid scans (162), goto/edge forms (78), handoff entries and parked primed rows (155).
- The G2 witnesses (K182 `\bab(?:cab)*d` at length 6, F-4 shrunk forms, B-1, B-7, B-8, D-2 shrunk forms): 0 wrong under all 4 configurations.

Population reproducibility (section 5.1 and 5.8 against rsgen.py and out/sweep7_rev1.sum):
- Holds:
  - G0 = 8,420 and G1 = 6,790.
  - G2 lists 19, of which 10 are new after deduplication; total 15,220.
  - Every 5.8 total adds up from the committed summary: 16,172 = 5,070 + 5,416 + 5,686; 7,763 = 7,743 + 20; 3,921 = 1,551 + 2,370; 2,583 = 840 + 1,743; 1 D164; sum 30,440 = 2 x 15,220.
  - The summary's own record of model gaps is only "tables unread" and D164: the faithfulness gate excluded 0 artifacts for a P0 mismatch.
- Caveats: FIDELITY-5 (the counts are of artifacts, not machines) and FIDELITY-2 and -6 (the labels).
- Not re-run: the full sweep. The coordinator's `.coord/full` was not present when I finished.

MINIMUM WITNESS LENGTH reached: subjects of length <= 7 over {a,b,c}, with every start f. A hole whose witness needs a longer subject, a byte outside {a,b,c}, or a pattern outside the 381+21 sampled is not excluded by these zero counts.

## End

CRITIC COMPLETE fidelity
