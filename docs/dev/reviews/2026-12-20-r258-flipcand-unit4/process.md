# r258 flipcand-unit4 — coordinator process record

## Freeze (2026-12-20 11:04 EST)
- SUBJECT lane/unit4 = 4270f6a562d6327f66c5ccfcf44215c18f3c3600; BASE = merge-base = 96f8bdae3 (= the lane's parent).
- main = origin/main = b096a5b8d (BASE + kit-docs merge). decisions.md last commit 75bb632b3, plan.md 3a6f14a21 (both <= b096a5b8d).
- Design docs unchanged by the subject (design = BASE's copy).
- FREEZE NOTE: unit4_rulings.md (the manager's rulings TO the lane) denied by the launcher; critics judge against design + D-rows.

## Setup
- 11:04 review worktree + BASE archive; both built (nice make -j2, unlocked) by 11:05.
- Plants: 18 rows (S4699-S4714, S3048, S693) built from SUBJECT archive + seeded build, every declared edit with exact
  SAB_COUNT, build/pcrec{,-harness} deleted first; all rc 0. (Glob slip: S470, S471 also built; harmless.)
- Dual identity sweep (kit/dual_sweep.py): FIRST run used an incomplete abi normalization (missed the PCREC_RX_ABI_H
  block in rx.h) -> every cell differed; noticed at once, fixed to "abi digits on lines naming abi", re-run (11:10-11:15).
  Result: deny arms (--memfn=no-pres-ctx, --harness=no-landmark-ctx) == BASE on 25,000/25,000 cells each; movers
  161/7/188/3 (byte auto/vm, utf8 auto/vm); no rc move; refusals 579/579/507/532 both sides.
- Facts sweep (--emit-facts=byte,utf8, new rows filtered): 0/6,250 differ BASE vs SUBJECT; 0 differ SUBJECT vs nolc.
- cloud_population.sh rc 0; m6read_check_sab_anchors.py rc 0.
- S3048 SAB_REACH prints on BOTH plant and unplanted SUBJECT (r144 GATE-1 shape) -> handed to the checks lens.
- Trace builds (-DPCREC_CAND_TRACE) base + subject in round dir.
- find-all two-sided guard driver + libpcre2 find-all oracle; positive control: plant:S4699 DIFF, SUBJECT AGREE.
- No new kit table/row (memfn/ untouched) -> make test-memfn-g2 not run. No declaration split -> no ledger compile census.
- Box: queue held by main-unit4-maketest (rows 340); timing job not before 01:00. All coordinator jobs nice, unlocked, <=6 workers.

## Lenses (5, all opus)
| lens | question | why |
|---|---|---|
| soundlb | lookbehind-derived contexts over-check? (find-all vs libpcre2) + placement walk vs H1 | reject-only filter: over-check = answer loss; placement is the new derivation |
| soundpc | consumed-piece contexts over-check? + cost bound (complexity, owner item) | the other half of LC's derivation; forks over user-sized alternations |
| emit | emitted vs replaced + contract (spec hunks) + abi/rulings (D207 vs design's "none planned") + standing questions | emitted C, abi step, caller-facing spec |
| checks | 18 plants, design row mapping, fixtures from text, re-pins/trade | >5 sabotage rows moved -> opus |
| harness | timing.py fidelity + verdict code vs frozen rule | measurement harness in subject |
House rules lens not staffed separately (5-critic cap); standing questions on emit.

## Agents
- 11:19 launched 5 critics (opus, unnamed, foreground-parallel in one message); briefs in <lens>/BRIEF.md.
- harness: ended ~6 min, file complete, 9 findings. soundlb: ~10 min, complete, 1 finding. emit: ~13 min, complete, 4.
  soundpc: ~15 min, complete, 2. checks: ~15 min, complete, 8. All final replies undeliverable (expected); lanecheck .done
  records present for all five. No resend, no nudge, no stall.
- Blinding: no leak noticed; critics cited no denied file. Budget: soundlb ~1,450, soundpc ~1,480, checks ~1,200, emit ~720.

## Verification (inline, 11:30-11:35; no verifier agent)
- F1: findall.sh subject checks/stk/WITNESS_pattern_n49.txt on x49 -> DIFF (oracle 2 52, both guards END 0); base / nolc /
  --engine=vm AGREE. soundpc deep9.pat on the `zz...` line -> DIFF default AND --engine=vm; base AGREE. lc_push quoted (:527-535);
  limits_check.sh:356-358 allowlist text quoted.
- F2: facts.sh subject on (?=(?<=ab)c)cd, (?<=(?<=a)b)cd, (?:(?<=ab))+cd -> values as reported; design H1 lines 218, 254 quoted;
  landctx.c:20-30 header quoted.
- F3: landctx_fixtures.tsv:29 + its DISAGREES note quoted. F4: plant:S4700 facts on (?!(?<=ab))cd: descs move, LC identical.
- F5: plant:S4709 vs subject on (?<=foo)bar --engine=vm: run=empty vs not:k-neg, members identical.
- F6: 5 witnesses absent from corpus.json (python set test). F7: my setup observation. F9: run_landctx_fixtures.sh:30 quoted.
- F10: --list-axes line 140 quoted. F12: /usr/bin/time on the 224-byte literal: 43,888 KB -> 62,816 KB.
- F13/F14/F21: timing.py grep (no V1-V4), cell()/regime_verdict() quoted (:60-82), :197-198 quoted.
- Not re-verified by the coordinator: F8, F11 (doc quote claims), F15-F20 (code-reading claims, cited by line).

## Freeze drift at hand-back (11:35)
- main = origin/main = b096a5b8d (unchanged); lane/unit4 = 4270f6a56 (unchanged). No ruling drift.

## Process observations
- The first dual sweep's normalization missed rx.h's PCREC_RX_ABI_H block (every cell differed); caught by eye in a
  2-minute partial read. A sweep that reports 100% movers is a normalizer bug until shown otherwise: sanity-check the
  normalizer on one known non-mover (done for the re-run) BEFORE launching.
- Three lenses (soundpc, emit, checks) each found F1 independently; good for confidence, but none was briefed on stack
  overflow. Proposed change 1 below assigns it.
- The by-row mapping table at setup (DELIVERED / uncertain / new / no row) gave checks a fast start; it still took the
  critic to see that three rows plant the wrong LAYER (fact vs derivation).
- The harness lens finished first (6 min) with the most findings: a code-reading lens over one script is cheap and
  productive; the instrument should be reviewed before its queue slot, which this round happened to do.
- 5-critic cap: house rules unstaffed; its only item (a header split) surfaced in emit anyway.

## Proposed changes
1. SKILL §4 (lens table, soundness/simulate rows) or §5 COMMON: "A subject that adds a walk with a BOUNDED stack, queue or
   memo: the soundness brief drills its overflow at cap-1/cap/cap+1 with a witness whose nearest and farthest pending
   material differ, end to end with the oracle (r258 F1: an overflow handler that dropped the NEXT item lost matches; three
   lenses found it unbriefed)."
2. SKILL §3 setup: "When the subject's code DECLARES omissions or limits (a header list), diff them against the design's
   staged list at setup; give each extra one to ONE lens (r258 F2, found twice)."
3. SKILL §3 setup, sabotage by-row table: "record per delivered row the LAYER its plant edits (fact / derivation / statement
   / render) beside the design row's layer; a mismatch is a setup note for the checks lens (r258 F4)."
4. SKILL §3: "Before launching a byte sweep, run its normalizer on one KNOWN non-mover BASE vs SUBJECT and require identity
   (r258: an abi-block omission made every cell a mover)."

## Framework notes
- Coordinator pattern held: ~31 minutes from freeze to draft (setup ~15 min incl. two sweeps, 18 plants, trace builds;
  critics 6-15 min in parallel; inline verification ~5 min). Inline verification was enough because every answer finding
  came with a one-call repro and the rest were quote claims; a verifier agent would have cost more.
- Fan-out with a shared answer driver (two-sided guard find-all vs libpcre2) and a corpus-wide identity result in COMMON let
  every lens spend its budget on inputs the corpus lacks; that is where F1 lived.
