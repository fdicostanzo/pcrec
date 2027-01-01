# pcrec Project Plan

Working plan derived from ../../APPROACH.md. Milestones M0–M7 mirror APPROACH §9. Rewritten 2026-10-12 ([PLAN-LINT] step 2, docs/dev/lanes/plclean_report.md) and normalised to the one row format the Policy section defines ([PLAN-LINT] step 3, docs/dev/lanes/planlint_report.md); the triage that drove it is docs/dev/reviews/plan_triage_2026-10-12.md.

## Policy

**Row format** (checked by `scripts/plan_lint.sh`; it is a section of `make test` as `test-plan-lint`, and an opt-in commit gate: `make hooks HOOKS=pre-commit`). One row per ID, a head line then attribute lines indented two spaces under it:

    - [ID] STATE:<not-started|started|blocked|deferred|ongoing|ready> — <title, at most 100 chars>
      filed: <ISO date> <who>
      status (<ISO date>): <ONE line, at most 300 chars, rewritten in place, never appended>
      ready: <ready rows only: the next stage, what landed before it (commit), and the priority line>
      why ongoing: <ongoing rows only: what makes it open-ended>     review: <ongoing rows only: when someone checks it still earns its place>
      waits: <any row: what its next stage waits on (an owner answer, a kit delivery, another row)>
      next: <the next concrete step>     (or `trigger:` — the D77 measurement that would start it)
      refs: <design notes, reports, K and D numbers>     (optional)
      <charter: at most 6 lines of at most 1000 chars — the owner's words and the problem, no history>
      - [CHILD-ID] STATE:<state> — <title>     (a child is nested by two spaces)

`next:` or `trigger:` is required for `not-started`, `blocked` and `deferred`, optional for `started`, `ongoing` and `ready`. Two states added 2026-11-10 (Frank, close-out rulings): `ongoing` is open-ended by design (an optimization loop, a kit umbrella) and REQUIRES `why ongoing:` and `review:`; `ready` is a started row whose next stage is designed and needs only a go, and REQUIRES `ready:`, which carries the priority over not-started work when the close-out freeze lifts.

A stage that still waits on something keeps its state and names it in `waits:`. A new feature or optimization is not started while completable open items remain (Frank 2026-11-10); `scripts/entry --work` lists ready first, ongoing last. `status` is the only volatile field; its ISO date is how a stale `started` row is found (`scripts/plan_lint.sh --stale`, a report to run by hand at wake, never part of `make test`). History does not live in a row: it goes to `docs/dev/dev_journal.md`, a lane report, or `docs/dev/plan_completed.md` (a row's older status stack is moved there verbatim), and `refs:` points at it. A charter that outgrows 6 lines moves its long form to `docs/design/plan_row_bodies/<ID>.md`, which `refs:` names; every such pointer must resolve and every body file must be named by a row here or in plan_completed.md.

Owner waits: a row or stage waiting on the OWNER (a charter, a build go, an answer) writes `waits: owner — <the question in plain words>`; `scripts/entry --work` lists these first, under "waiting on the owner", and the linter checks the field's shape.

**A finished row LEAVES this file.** Move it verbatim to `docs/dev/plan_completed.md` in the same commit — there is no `STATE:completed` here and no stub or tombstone; `grep -n '\[ID\]' docs/dev/plan.md docs/dev/plan_completed.md` finds it. Cite a row by `[ID]`, never by line number.

**Sections.** Active (started, blocked, ready and ongoing rows; [OPTLOOP] and [MEMFN] carry their children), Candidates ([OPTLOOP]), Backlog, Boonies, Deferred. Candidates are the next cycle's measured candidates (D137, Frank 2026-09-30, lane parkmeas): every optimization row that sits outside the umbrella, each carrying its evidence so far and the measurement it needs; the cycle's selection is BY MEASUREMENT (D119) and the D125 hold on opening the next cycle is unchanged. Per-need briefs and bench I-notes: docs/dev/lanes/parkmeas_report.md. Live builds stay where they are and are NOT candidates: [UCP], and the D135 rung. Backlog rows are chartered or filed by Frank or the manager with no milestone and no trigger yet, and each starts on his word; Boonies are far-future concepts, unscheduled, started only on his word; Deferred rows were tabled by an explicit ruling and each names what re-opens it.

**Find work** (anchored; a bare `grep STATE:started` also hits prose; never hard-code a count here):

    grep -nE "^[[:space:]]*- \[[^]]*\] STATE:started" docs/dev/plan.md
    grep -cE "^[[:space:]]*- \[[^]]*\] STATE:not-started" docs/dev/plan.md
    grep -c "STATE:completed" docs/dev/plan_completed.md

**Queue discipline (Frank, 2026-08-12).** The BOONIES TIER sits well after the general work: boonies rows are PARKING SPOTS, not queue positions, recorded so nothing is re-derived and started only on Frank's word. A boonies row growing substeps while spine rows sit not-started is the smell this note exists to stop. Remaining spine: M3 streaming, then M7 hardening (M4, M5, M6 complete); optimization work runs as [OPTLOOP] (D119/D144), not as a spine milestone.

**Rules.** Update the STATE tag and the `status` line in place when a step changes state; expand a milestone into substeps only when work on it begins. Process policy (lanes, boxes, closing a session) lives in decisions.md (D86), the root CLAUDE.md and the pcrec-manager skill, not here.

## Active
- [ENG-ABS-CARET] STATE:started — ENG_UNANCH ABSORBS `^` (the DD-7 absorption half, re-homed under D42.7)
  filed: 2026-09-30 lane parkmeas
  status (2026-12-29): U-A4 LANDED with lane/stack5: the one-pass search of a pattern with `^` on some branches is on by default (D246, `caret-on-without-check`; `-fno-one-pass-caret`). Before it: U-F, RM-1, RM-3, U-A2, U-A1, U-A3 (r332, r368 to r386; D237)
  next: no unit of the design is left to land; open: the LATER note below (r336 F20), on its trigger
  refs: docs/design/search_reread.md §5.2; decisions D8 D42 D81 D137 D228 D229 D237; known_issues K199 K238 K249
  LATER (r336 F20): a backward floor nearer than the entry's jump, by the fact "no earlier start is alive when the start state is entered again"; trigger: a timed cell where a false hit in front costs too much.
  WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): C6: wild-waf-crs-942360-concat-sqli large vs x5.7 / re2 x3.0 / rust x2.7 (short rust x1.3): one `^(?:json\.)?` arm in an unanchored alternation forces the attempt route, a 522-state DFA started at every position (39.3 instr/B). Suggestion 5, size L, lowest rank (loss mass 2.88, score 1.0). Not scheduled. docs/dev/lanes/lossread_report.md.
  D8 left `^` on ENG_ATTEMPT because the reverse machine has no position-dependent BOT variant; the slow shape is `^` on only SOME branches (`(^a|b)c`). GATE MET (correcting ph3_reassessment_2026-09-28.md #7): [BENCH-1]'s witness exists — cycle 1's wild-waf-crs-942360-concat-sqli (thr 5.41x vs re2-longest, srch 1.53x; RX_DFA_SCAN attempt, prefilter/table/edge none, start_max = subject_length, 8.83 ns/B; cycle1_analysis.md M5) and cycle1_profile.md M5.b measured the upper bound x3.51 (8.42 -> 2.40 ns/B, 48% short of the 1.62 target) at a SUMMED 537,078 B.
  THE SAME POPULATION is [OPT-ATTEMPT-SPLIT]'s (ratified, batch 2 or later, `--tune`-position candidate on size): two constructions for one slow shape — split (one attempt of the original + an ENG_UNANCH built without the anchored branches, up to 2x table bytes) vs absorb (the reverse BOT variant, an engine change) — to be compared on SIZE before either is built. MEASUREMENT NEED (parkmeas_report.md A3): the ATTEMPT-SPLIT precondition census (corpus + capability stamp data: ENG_ATTEMPT with start_max = subject_length, D81's 180/995 not split by start_max), the summed size of the split form over the whole slow-shape population, and any second bench cell with a non-top-level `^`; owner pcrec lane `attemptcensus` (compile-only, no timing, Mac OK) + a bench I-note.
  DECIDES: population ~ the one witness and size >= 1.5x = a `--tune` position for ATTEMPT-SPLIT and this row DECLINED; population > ~2% of DFA artifacts = a panel-eligible split-vs-absorb design. [2026-10-03 bench O-82 A3: still a SINGLE witness — wild-waf-crs-942360-concat-sqli remains the only non-top-level-`^` pattern corpus-wide.] CROSS-LINK (plclean 2026-10-12): shares its single witness with [OPT-ATTEMPT-SPLIT] (now the start-pinned member of [MATCH-SPLIT], step 2 START+FREE) and [OS-4] (absorbed there).
- [WALKER-RUNS] STATE:started — one writer for a DFA written as code; the `^` walker gets run loops by moving to it
  filed: 2026-12-30 main, from lane jitsteps ([DENSE-MATCH-JIT])
  status (2026-12-31): units A and B LANDED cfd059819 (review r445; no artifact moved; src/gen/state_code.c, the group step its first customer)
  next: unit C, the `^` walker as second customer (docs/dev/lanes/onewab_report.md "What unit C needs"; the population holds `^(?:A&B)$` shapes); timed at night by the design's gate, the 13 named cells up to 1.5 cycles
  refs: D254; D255; docs/design/state_code_arch.md S1, S2, "Unlock"; docs/dev/lanes/jitsteps_report.md (lane/jitsteps); [JUMP-TABLE]; [ENG-TDFA] T3; tuning.md 2.18
  LATER (r453 F17): the writer gives the declarations of the registers from `reg[]`, and both customers drop their own; trigger: the first combined pass ([ENG-TDFA])
  record (2026-12-30): cycles a match, record alone, today / runs / JIT: log-class 950 / 425 / 314, comma-8-class 1,169 / 353 / 339, words-16 872 / 263 / 375, syslog 221 / 128 / 153. 492 default corpus artifacts of 8,004 patterns have this walker, 59 with a loop over two bytes or more; groups or not
  unit C, first line (r445 F9): a field of `CodeMachine` (src/gen/state_code.h) that says every byte can come, read by the record check alone: a byte in no way and not in `stay` is right for the group step, where it cannot come, and a wrong match for the walker
- [WALK-TABLE] STATE:started — the kit's window byte loop reads a table where its test has six compares or more
  filed: 2026-12-26 main, from lane findwhy; owner BUILD GO the same day (D238)
  status (2026-12-29): LANDED with lane/stack5 (kit R-62, r397): the byte walk reads a stop table at six compares or more (docs/spec/tuning.md §2.65, deny `--memfn=no-byte-table`)
  next: captures step 4's own timing (it waited for this verdict, D238); the sub-rows below, each on its own trigger
  refs: D238; docs/dev/lanes/findwhy_report.md; memfn/docs/requests.md R-62; captures step 4 ([ENG-TDFA]) switch-on waited for the verdict
  Today's search asks a chain of compares at each byte and gcc joins its step with the caller's; over three compares it costs 1.5 to 2.9 times the plain DFA walk's loop.
  - [WALK-APART] STATE:started — the byte loop kept apart from the near-miss step where its test has two or three compares, no table
    filed: 2026-12-26 main, from the owner's question on `\b(\d{4})\b`
    status (2026-12-31): TIMED, FAILED its frozen rule (natural 0.875, but 7.9 % of natural cells over 1.10, limit 2 %; docs/dev/lanes/r67time_result/README.md): no row, today's loop stays, the code is kept on lane/memfn-r67
    next: second version, R-69, after R-68 (a) (owner, 2026-12-31: "A broad ~10% saving is worth saving"): cause of the losses at 1 and 2 compares; no bit test at 3; the same marks, fresh patterns. [ENG-TDFA] U4d-iv no longer waits for it
    refs: docs/dev/lanes/findwhy_report.md section 1; `(?m).$` is the counter-case, where the joined form is 1.4 times faster
    KNOWN (2026-12-29, lane loopwhy; hints until its job is read): one cause with [WALK-GAIN], the jumps a byte costs; no rule picks between today's text and the function; one loop with a hint is the third form (`\b(\d{4})\b`, no match, 3.01 to 1.01 cycles a byte). KEPT whatever the verdict (owner, 2026-12-29): memfn/docs/ideas.md, last entry; built only if it replaces the old loop, not beside it.
    LATER (owner, 2026-12-29: "Forget or file the unrolling if it's a distraction"): the search unrolled 8 times takes 0.76 where the single loop takes 1.01, and more on near misses; not before the single loop.
    2026-12-30 record: BUILD GO (D249, "byte-loop-gcc: yes"): the single loop for gcc, today's for clang, both in the output under an `#if`; with the kit as R-67; it replaces the old loop on gcc only
    2026-12-26 record: cause proven by lane findwhy (gcc joins the two `c++`: 3 cycles a byte against 1; clang does not); 27 slow patterns; the rule over 2 compares FAILED that night; nothing built
    2026-12-29 record, the trigger: MET 2026-12-29: the function's numbers do not repair these patterns on every text; decided with [WALK-GAIN], his word
  - [TABLE-FLOOR] STATE:not-started — when may a byte test read a table: below six compares, and beyond the byte loop
    filed: 2026-12-27 owner ("we should examine when we can use the table again as a plan item", D242)
    status (2026-12-27): filed; no build; D238's floor of six stands until the study reports
    next: the study: list the places that write a compare chain, then one frozen rule on fresh patterns at 3, 4 and 5 compares (dense and near texts, cold table, size); joins a timing night he grants
    refs: D242; D238; docs/dev/lanes/loopmend_rule.md; loopmend_evidence/x86_verdict.txt; [WALK-APART]
    KNOWN (loop-mend night, x86-64, 30 patterns a group): at 4 compares every mark passed (no match 0.48, natural 0.78); at 5 one mark failed (4 of 120 natural cells 1.12-1.16); at 3 the same mark (6 of 120, worst 1.17), the gain larger (0.46, 0.67); at 1 or 2 the table lost clearly (29 of 80 over 1.10, worst 1.76). The rule asks every group from n up to pass, so 5 kept 4 out.
    KNOWN (main, 2026-12-27, quick runs, `[^a-z ]`, 4 KB): four compares 1,560 ns with no match and 1,850 with matches; the set turned round (three compares) 1,315 and 2,565; the table 785 and 1,850. The set turned round is no answer.
    QUESTION for the study: is five's loss the table or code placement (judge over several layouts, docs/dev/lanes/caretwhy_report.md).
  - [VM-CAP-STORES] STATE:not-started — the VM writes a match's start and end so that the next search does not wait for them
    filed: 2026-12-28 lane r66why (the cause of a loss, D233), main
    status (2026-12-28): filed, measured on two patterns; no build
    next: the timing, on the captures night (owner, 2026-12-28: "vm-capture-stores: yes let's measure"): ordinary VM patterns with captures, callers copying, one behind and rx_next, the emitted C with two 8-byte stores against today's; no build before he has seen it
    refs: D241 repair 1 and D245 (the same repair, DFA artifacts only); D212 add. 1; docs/dev/lanes/r66why_report.md findings 1 and 2; docs/dev/lanes/copyloop_evidence
    KNOWN: gcc joins the VM's two stores of a group into one 16-byte store, and a caller who starts the next search from the end waits for it. `(a)(b)?(c)?`, find-all: 64.7 cycles a match, 54.4 with 8-byte stores (noise 0.3); `(?>a+?)` 54.8 and 54.4: no gain. The trial was a gcc flag; the emitted C has to change.
  - [JUMP-TABLE] STATE:not-started — a DFA state as a place in the code or a row of a table: which, where, by a declared row
    filed: 2026-12-27 owner ("the item to examine tables vs jumps", D243)
    status (2026-12-30): no build; the owner agrees it comes right after the shared writer ([WALKER-RUNS], D254); D13 stands for the ordinary scan until then
    next: after [WALKER-RUNS] lands: "table or code" as rows of the writer's form table, by a rule judged on patterns it was not tuned on (two facts together were never tried); word lists stay tables
    refs: D243; D13 and its notes; src/opt/scan_choice.c; docs/dev/lanes/caretwhy_report.md cause A; docs/dev/lanes/jumptab_report.md; [TABLE-FLOOR]
    KNOWN: jumps serve only the scan that tries one start at a time (622 of 6,297 compiled corpus patterns, captures off: 460 DFA, 99 prefilters of a VM, 63 compounds). `scan_rows` chooses the scan; nothing asks which form is faster there.
    KNOWN: what decides is how well the next state can be guessed, not the size (D13); a table waits 6 to 10 cycles a byte for its own answer (caretwhy cause A), also in patterns without `^` (`\n\s*(?:\n|$)` on blank lines 12.1 cycles a byte, 4.0 as jumps). Jumps cost compile time: up to 81 times on large machines.
    KNOWN: on 34 small machines jumps won 120 of 153 search cells and lost up to 3.9 times on rare bytes; no rule frozen before the run told them apart (jumptab, 2026-12-25). That is against today's code; against the same steps as a table jumps won 114 of 149, and the frozen rule (how well the next state can be guessed) passed.
    OBSERVATION (owner, 2026-12-30): "it would seem like this form of DFA would work well in many anchored situations. It might also be an island approach." KNOWN beside it: match-here, code against today: 94 of 126 decided cells faster, 14 patterns won and 5 lost (jumptab).
  - [WALK-VECTOR] STATE:started — an opt-in vector form of the same byte loop, both processor families
    filed: 2026-12-26 owner (D239, design and build go)
    status (2026-12-31): the vector rows (kit U3) LANDED ef1fc7513, abi 122, opt-in only: 0 default artifacts move; the loop itself is a macro by default (43146529c)
    next: nothing owed for the default; a timing of the vector levels when someone asks for them (D210: SIMD last). The design's history: rev 2 cut to the loop in its own function (D240), rev 4 a macro by default (D240 add. 1)
    refs: D239, D240 add. 1, D210; memfn/docs/requests.md R-64; [WALK-TABLE]
  - [WALK-GAIN] STATE:not-started — why the byte loop in an inline function was 11 to 14 % faster on ordinary text
    filed: 2026-12-29 owner ("save an item to figure out why there was a gain with inline fn in the first place"; D240 add. 1)
    status (2026-12-29): the function splits one loop into two (taken jumps 1 to 3, equal instructions); findwhy's joined `c++` (3 cycles a byte against 1) may be the same cause, not checked
    next: read the machine code of the largest gainers and losers, change one thing at a time; can the gain be had without the losses? Decided together with [WALK-APART]
    refs: D240 add. 1; [WALK-APART]; docs/dev/lanes/findwhy_report.md; lane/u2time-x86 6ca3c31b9, lane/u2cause-x86 bad2c5878

- [LOOK-LOCATE] STATE:started — a positive lookaround's fixed part as a LOCATE window span at its signed offset.
  filed: 2026-11-08 lane spanarms2 (review 2026-11-08 r1 standing question, ruled PLAN; U-locate)
  status (2026-12-25): RM landed (71e5379cc). Design final (docs/design/memfn/look_locate.md; D220). BUILD GO for KEEP, PAIR, SPAN, TABLE, in that order (D221). KEEP LANDED 2026-12-23 (b3a7800cf), PAIR 2026-12-25 (977bde9b2; D221 add. 2 to 6; timing job 297 GO); SPAN next
  trigger: FIRED 2026-12-21: span_arms unit L3 has landed, and bench utf8 `asr-lb-fixed` (`(?<=é)x`) is a cell whose rarest bytes sit in a lookbehind
  refs: docs/design/span_arms.md §5.3, §10; docs/dev/reviews/2026-11-08-r1-spanarms.md; D168; D172; [REQ-LOOKAROUND]
  Architecture note ACCEPTED (docs/design/memfn/look_locate_arch.md); reads the lookaround item (docs/design/span_arms.md §5.3, D168's producer), not U-G1.
  The item, placed at its negative offset, joins the one find-the-span choice set as a window span (Frank 2026-11-06: `(?<=\x00\x01)[a-z]+` locates on the lookbehind's bytes). The kit honours the span's verify flag (D172); no new kit mechanism.

- [DFA-WIDE-STATES] STATE:started — study: where a table DFA slows down (cache or other), and the options that shrink it or widen it
  filed: 2026-12-01 Frank, UNSCHEDULED: "We might need to be able to support more than 32000 states. Do we currently allow one to specify higher and widen the state int type? Also, I'd be curious what the speed penalty is for such an engine and when the cpu cache drop off might occur as well as remedies (eg organizing state tables around common paths for cache)"
  status (2026-12-22): study DONE (studies/dfa_cost, r279; page docs/design/checkers/span_limit_question.md): worst x2.0 on ordinary text, x2.9 on hostile text within today's limits, much of it our own loop change on big tables. Today's ceiling of 32,000 states is a 16-bit cell (src/core/limits.def)
  next: span-size-limit ANSWERED (D219: `&` has no limit of its own); the study's options, by cost: 32-bit offsets above 65,535 cells, first-visit state order from a sample, lockstep machines for a whole-line `&`
  refs: src/core/limits.def PCREC_MAX_DFA_STATES_TABLE; src/gen/emit_dfa.c; [DFA-MIN-FAST]; [CHECKERS] (lookaround products meet the cap); vm-fallback-regex-text (owner confirm 2026-12-01); owner 2026-12-12 (opinion: "we might need >16k states for complex patterns"): predicate-generated patterns (E-JSONL k-fold &, docs/dev/pred/graph_form_findings.md §6) and [ENG-TDFA] tag splits are the likely trigger; he clarified: "Meaning 32bit state" (a 32-bit state number; manager's lean: per machine, 16-bit kept below the ceiling); owner: wide states "should be considered among different options. The multi machines in parallel is precisely the pre compiled secret weapons were optimized for" (i.e. the building block lockstep-or-lazy, docs/dev/pred/building_blocks.md, main's); lane fixcap R7 counts the predicate population against both ceilings
  NOTE (owner 2026-12-12, no action now): table cache layout. First pass over a table DFA misses on every new line; hits come only when later steps land near earlier ones (his framing: HP Dynamo/DynamoRIO, code laid out in executed order beat native). Manager's candidates (hand-reasoned, unmeasured): number states in TRACE order (structure: start state's likeliest exits first; or a training sample, gcc-PGO style) so a walk's rows share 64-byte lines (4 classes = 8-byte rows = 8 states per line); a hot/cold split of the state range (same permutation as the scan-edge sentinel renumbering); 8-bit cells under 256 states; default-plus-exceptions row compression. Matters only for large machines (capture census cells: median 16, p90 104, p99 1,803). First instrument when scheduled: distinct 64-byte lines touched per match from a state trace (deterministic, no timing window).
  OBSERVATIONS (owner 2026-12-12, "No solutions there. Just observations"): (1) a known byte subrange (e.g. all bytes < 128) could drop or high-bit-test the rest, shrinking table data; (2) premultiplied cells are arbitrary offsets, so rows can sit anywhere ("jump around like a mad man"). Manager's links (hand-reasoned): (1) the byte-class table already compresses columns, so the gain is fewer classes and, under UTF-8, far fewer multibyte states; the knowledge could come from a caller option or a cheap vector high-bit pre-scan dispatching to an ASCII-only twin machine; (2) offset freedom is what makes trace-order layout, hot/cold placement and identical-row sharing free of renumbering, apart from the sentinel range the scan-edge test needs.
- [DESIGN-DIRS] STATE:started — docs/design gets family subdirectories; a reference-rewriting move tool, pilot then batches
  filed: 2026-12-06 owner (design-dirs: "the directory is a bit too flat. We should at least start to put related docs into subdirectories."; design-map: "ok")
  status (2026-12-21): batch B1 complete: kit_notes + literal_scan moved too (8688d7872, decisions census --check in test-doc-lint); code-dir map code_map_2026-12-11.md
  next: batches B2-B4 per the map; a code-tree mode for scripts/design_move (design round first) before any code move (the kit's memfn/ moves wait on it); predicates/ is the pred session's (M-15)
  refs: docs/dev/design_dirs/; [pred-in] M-15
- [FEATURE-MIX] STATE:started — one shared set of patterns that mixes the features, used by sweeps, levers and timings
  filed: 2026-12-31 Frank ("I also want to make sure we include intersections et al in example patterns that we use to test optimizations or other features")
  status (2026-12-31): the set LANDED cfd059819 (tests/mixed/, review r449), read by the sweep and the option runs; the brief rule is in force (BRIEF_TEMPLATE.md, POPULATION)
  next: move to emit_sweep.features_of (+re-pin): libc_census simd_guarded_check simd_floor_check rank_check g1_span_vector reach_equal check_admitted landing_census check_lever match_here memgate opt_werror_sweep tune_refusals lever_mover_check lever_ierr_census cards.py
  refs: tests/bool_ops/pages.rxt, tests/bool_ops_d27/cases.tsv, scripts/emit_sweep.py, tests/axes/run_axes.sh, tests/fuzz/, docs/dev/devmethods/intersection_in_tests.md (lane interuse); D222; [CHECKERS]
  FOUND (2026-12-31): one corpus file holds `&` as an operator (22 patterns); emit_sweep.py compiles its command-line stream with `--features all`, where `&` is a plain character; the timing sets of the fixed-place and moving groups hold none; pcrec-bench holds none.
  SHAPE (main's, to be tested by the lane): real-looking patterns by kind AND by pair of kinds (`&` with fixed groups, with counted repeats, with an anchor outside, under utf8), each with a few texts and an independent answer; the sweep's stream reads the features a row names; a count per kind that is red at 0. The bench gets a few by its inbox once the set is chosen.
- [FACT-PROOF] STATE:started — the facts pcrec states about patterns are proved over the corpus with `A&~claim`
  filed: 2026-12-31 main, from the owner's wish ("I'd like to start using it as part of our tests and analysis for the work") and lane interuse's paper
  status (2026-12-31): tried by hand: 11,587 claims on 2,462 patterns proved, 0 wrong, 77 s; two planted fact bugs that three suites miss are caught; lane featmix makes it a suite
  next: the suite, its planted bugs, a critic round
  refs: docs/dev/devmethods/intersection_in_tests.md section 1; docs/dev/lanes/interuse_evidence/sweep.py; src/facts/; [FEATURE-MIX]
  LIMIT: the DFA builder that answers is ours: libpcre2 or python judge each text it reports, and the corpus answers stay the judge of matches. Not covered: patterns with a lookaround or `\b` (4,700 refused).
  LATER, each with its own trigger, not in this row: an exit status for "matches nothing" (owner 2026-11-09), the rewritten pattern printed as text, `--compare`, a shortest text from the compiler.
- [STATE-CODE] STATE:started — DFA states written as code, and the choice of who finishes a match: the architecture review item
  filed: 2026-12-29 owner ("let's look at this as a refactor/ architectural review item to organize"), after the DFA groups and the ties
  status (2026-12-31): the note is ACCEPTED (docs/design/state_code_arch.md, r419); unit R, one table for who finishes the match, LANDED d87406dc9 (D253; docs/design/dfa_engine/finisher_design.md); no artifact moved
  next: the one writer ([WALKER-RUNS], D255), then [JUMP-TABLE]; the owner's measure (D248): "well organized decision making and modular structure so we can continue to grow without getting bogged down"
  refs: docs/dev/guide/architecture.md part 3 rows 52, 62 to 65; D185, D234, D247; [JUMP-TABLE], [CHOICE-TIES], [ENG-TDFA], [ENG-DIRECT], [CHAR-DFA]
  2026-12-30 record (carried from [CHOICE-TIES], done): its unbuilt phase 3 (docs/design/choice_ways_back.md, reviewed, no go) joins the table of who finishes the match, or [CHAR-DFA]'s build; phases 4 and 6 have no go (docs/design/choice_join_plan.md); scan_asks_check.py [scan-raw] counts two spellings only: widen it to any `erased` or `prefilter_collapsed` read (r389 F4).
  2026-12-30 record (r427 F12, PLAN; trigger [CHAR-DFA]): "can a VM run it?" keeps hand copies, `fit_sel1_eligible` and two rows of `pattern_declines[]`; they stop agreeing when a character-stepped DFA takes a pattern the VM can run. r420's F4 to F9 and F11 wait for T3 or [CHAR-DFA], not for unit R (r427 F10).
  2026-12-31 note (owner, an observation, no go): "Switch might have the advantage that it could be used in a target of Rust etc". The form that ports is `switch` on a state number in a loop, no `goto`; measured in C by gccwork_report.md: walk 1.15 / 1.24 / 1.00 of today's (N = 9 / count / middle of the 28), gcc's work 38,499 M against 72,778. The ENTRY switch keeps its gotos and does not port (withdrawn 2026-12-31, growth_report.md). The one writer's records (states, ways, writes) name no C form, so another printer can read them.
- [CHECKERS] STATE:started — checkers (the checker mechanism) shared by pcrec and the predicate language: architecture step
  filed: 2026-11-30 owner (graph-arch-start: "yes"), from his 2026-11-30 proposals (then called the graph form) and the findings delivered by the predicate session (P-48)
  status (2026-12-14): U3 step 4 (lookaround default flip) LANDED at merge 0ee804f35 (r232 READY WITH LISTED FIXES, FIX-NOW done; make test, mech, cloud axes green). Next: [U3-REBENCH] with r232 F19-F21 cells, and [ENG-TDFA] U2.
  next: U7 (`A & B`, `A & ~B`): design rev 3 (docs/design/checkers/span_row.md); no size limit of its own (D219). U7a to U7e (D222) landed (public 2026-12-23, `--features all,bool-ops`); U5's marks are built as [ENG-TDFA] T1 (finish walk only, not in a product). U4 needs re-sizing. Order: D212 add. 1
  refs: docs/dev/pred/graph_form_findings.md; docs/dev/pred/building_blocks.md; D196 add. 2; [COND-FAMILY]; [AUTOMATON-KIT]; [ENG-LOOK]; [ENG-TDFA]; [ARCH-STEP]
  2026-12-07 record: U2e-2 complete; U2f CLOSED 34a4e4412 (tests/checkers_d27: 142,586 D27 cells, 0 wrong vs libpcre2 in both modes; found K177, K178, both fixed; review r187). Lever-only, default byte-identical. U3 steps 1-3d landed; step 4 (the flip) STARTED 2026-12-13, lane u3flip.
  NOTE (2026-12-05, r175 GENERAL-4): U3 prerequisites (the default flip): r161 rep 10's moved fallback artifact + its instructions:u figure; a size policy (product artifacts x3-x13 the VM's on heavy rows); the island refusal wording (D174); rev-end vs unanchored cost with a `-fno-rev-end` arm; LANDING-DELETE-OR-PROVE (CLOSED 2026-12-07, lane landproof: decline kept, theorem refuted on primed machines); r188 F7 the `pinned` assert (CLOSED 2026-12-07, lane pinproof: decline kept, premise refuted on primed machines, the assert reads the primed fact) and cover-entry settled first; a public deny + its spec section; the carried rows naming the flip. Record: docs/dev/reviews/2026-12-05-r175-u2e2b6.md
  2026-12-06 (manager, lane u2fcheck, scratch u2fcheck/report.md): U2f was never defined in the units table. RULED (manager, answer-free): U2f = lane gfu2's definition (gfu2_report.md:80, "the plants and pins to close U2, plus a D27 spec-first author against graph_form.md's promises"), narrowed: U2e-2 landed the plants and pins, so U2f is the D27 spec-first author (a CELL, scripts/mk_d27_cell.sh) testing checkers.md's caller-visible promises under the `product` lever. checkers.md:286's other "U2f" (split the shared pcrec_bs_search rows or print look= in the build trace, "before 3.11's pins are written") is MOOT: its trigger passed (CK_COUNT pins 1363d6385, 2026-12-03) and no check, pin or reader needs it; a one-fprintf look= line is the form if a trace reader ever does.
  2026-12-29 (owner's question: groups inside a lookahead that overlap others, or do so only on one branch): U6 (the tagged checker) must cover both: `(?=(\w+))(\w)`, `(?=(a+))(a|b)+`, `(?:(?=(\w+=))|)(\w+)` on `key=42` and `key`. Right on the VM today (10 cells, libpcre2 10.46). Two hard points: the finish walk ends at the match end but `(\w+)(?=(\d+))` writes past it; the body keeps its own first choice (`(?=(a|ab))(\w+)c`). Patterns owed to tests/shown/.
- [U3-REBENCH] STATE:started — the U3 lookaround re-bench after the flip: every changed lookaround pattern
  filed: 2026-12-13 owner ("let's have bench add the other changed LA patterns to the next bench"; "Create an item for tracking the rebench"); bench inbox I-188, acked as pcrec-bench plan [B159]
  status (2026-12-15): window b159win RAN (flip default vs deny, 64 moved: 48 faster, 13 slower), answered in bench O-128 / I-190; its slow cells moved to [FLIP-LOSSES]; end-alt-z-lb x1.12 not bisected
  next: still open here: the interleaved end-alt-z-lb arm decision (not bisected), the r232 F21(b)/F22 cells that only critics measured, and the pinned re-read at [CHECKERS] U3 step 5; then close the row
  refs: docs/design/plan_row_bodies/U3-REBENCH.md; D206 add. 5; K189; [UTF8-RATE]; docs/dev/lanes/u3untri_report.md; [CHECKERS]
- [ARCH-STEP] STATE:started — an ARCHITECTURE step between requirements and design, with its own review
  filed: 2026-11-17 Frank ("we discover over time that the feature is aggregated onto existing code and then have to go through a lengthy refactor ... requirements -> architecture-> design -> build Each with its own review and goals"; "I'd like to set up a plan with this"); manager wrote the row
  status (2026-11-18): A1-A5 DONE; A6 pilot ran (r49/r50, design r51), write-up in the body file, skill edits applied; owner KEPT the step and the size trigger (D200); A6 retro test owed
  next: the A6 blinded retro test; open with the owner: speed-gate, new-rules; units: docs/design/plan_row_bodies/ARCH-STEP.md
- [KIT-ARCH-STEP] STATE:started — the memfn kit adopts the architecture step, in stages (stage 2 DONE; stage 3 in force)
  filed: 2026-11-22 owner (ruling kit-arch-step)
  status (2026-12-21): stages 1-2 done. NOT closed (lane rowclose): stage 3's ruled trigger-table row is absent from .claude/skills/pcrec-memfn-manager/SKILL.md; only main's pcrec-manager row and pcrec-architect state the step
  next: the kit (or main) adds the architecture-note row to the kit skill's trigger table, then this row closes and its children are promoted
  refs: [ARCH-STEP]; docs/design/plan_row_bodies/KIT-ARCH-STEP.md; memfn/docs/requests.md (R-49); .claude/skills/pcrec-memfn-manager; pcrec-architect; pcrec-critic (mode arch)
  - [KIT-NEONV] STATE:started — kit: the V form on aarch64/NEON (R-48), SIMD layer only, off by default
    filed: 2026-12-10 owner BUILD GO ("NEON V: go") on docs/design/memfn/neon_v.md rev 2.2 (lane/memfn-neonv f7a55c08c; reviews r209, r212, r214)
    status (2026-12-21): N0-N2 LANDED 08e8d2b4d (abi 116); N3+N4 LANDED 53dd22467 (review r229; tests, mech rows, card tooling; no byte moves). Open: the C6-N timing and the Mac bench run.
    next: C6-N timing in a cleared window; pcrec-bench (D147 add. 8.1)
    refs: memfn/docs/requests.md R-48; D147 add. 8, 8.1; D204 add. 1; [KIT-WINSPLIT] (its base); open owner Q-3 (Apple clang loss) at the timing verdict
  - [KIT-CLASSJUMP] STATE:started — kit: a class-run JUMP form for the COVER site (R-52), design first
    filed: 2026-12-10 owner ("class-jump-design: yes with the fourth arm"); study lane/memfn-classscan 4ecad482a (Mac, non-binding: ~30x on text at \d{32})
    status (2026-12-10): design lane next (kit); four arms (today, D-hors, B scalar jump, B + SIMD verify), Linux first
    next: kit design -> design critic round -> owner build go
    refs: memfn/docs/requests.md R-52; docs/design/memfn/classscan.md; tests/memfn/site_manifest.tsv (COVER delegated)
  - [ARV-1-NONE-NOTED] STATE:not-started — kit: noted-deviation register rows for the 2 NONE-density readers (hors_facts, m_margin_holds)
    filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
    status (2026-11-24): the two register rows are written (architecture.md part 3) by lane arvfile; each retires at its own census trigger; no check is edited
    next: main reviews the landed rows, then deletes this row (the work is the rows)
    refs: memfn/docs/arch_review_2026-11.md §7 ARV-1, §6
  - [ARV-2-KIT-HISTORY] STATE:not-started — kit: move memfn.h's changelog and include/CLAUDE.md's history to memfn/include/NOTES.md
    filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
    status (2026-11-24): filed; the house rule says history goes to NOTES.md; 75 `memfn.h:N` cites must stay true (re-cite by symbol, or ARV-4 re-pins after)
    trigger: the next MF_SITE_ABI bump, or now (doc only); when both ARV-2 and ARV-4 are taken, ARV-4's line re-pins land after ARV-2
    refs: memfn/docs/arch_review_2026-11.md §7 ARV-2, H11
  - [ARV-3-CALLER-CLASS] STATE:not-started — kit: state each public entry's caller class in memfn.h (3 classes)
    filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
    status (2026-11-24): filed; doc only
    trigger: the next entry added to memfn.h, or with ARV-2
    refs: memfn/docs/arch_review_2026-11.md §7 ARV-3, D-s2
  - [ARV-4-DRIFT] STATE:not-started — kit: bookkeeping drift (row 10 and A-KIND WHEREs, two half-done rows, 11 vs 12 fd_rows)
    filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
    status (2026-11-24): filed; main's: row 10's WHERE (MF_MAX_BACK at memfn.h:308), A-KIND's (MF_SK_* at :513-514), [SP1E-RENDERER-TABLE] and [KN-CARRIERLESS] are HALF done, memfn/src/CLAUDE.md says 11 fd_rows, there are 12
    next: main fixes the WHEREs and the CLAUDE.md count; if ARV-2 is also taken, these line re-pins land after ARV-2
    refs: memfn/docs/arch_review_2026-11.md §7 ARV-4, §6 plan-row drift
  - [ARV-6-SELECTOR-WRITER] STATE:not-started — kit: one selector writer (vany_selector through kit_selector), with ARV-11
    filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
    status (2026-11-24): filed; no-mover; S2996 re-aims; targets_check.c becomes a reader
    trigger: with ARV-11 (one event): R-48's architecture note, or the next change to a spelling table
    refs: memfn/docs/arch_review_2026-11.md §7 ARV-6, B-s2
  - [ARV-7-TEXTBUF-LEAF] STATE:not-started — kit: the text buffer gets its own leaf file; the layer order filed as a row
    filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
    status (2026-11-24): filed; a pure move of compose.c :29-108 plus a declared layer order for memfn/src with its known violations
    trigger: ARV-9 ([KIT-WINSPLIT]; ARV-7 before or with it), or the next structural compose.c change
    refs: memfn/docs/arch_review_2026-11.md §7 ARV-7, B-s3
  - [ARV-8-REACH-TABLES] STATE:not-started — kit: REACH from the declared tables, not a hand list; delete the enumerators (5 after LC-1b)
    filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
    status (2026-11-24): filed; M, harness; registration choice (H7) decides which readers go red; amends plan_frame.md R5 / r13 V-3's recorded scope (the kit manager's amendment)
    trigger: the next new declared table (= ride-along register row 19's event); ANSWERED, NOT TAKEN at LC-1b (landctx rev 3.1 Q-9, main 2026-12-19), see the ruling line
    refs: memfn/docs/arch_review_2026-11.md §7 ARV-8, B-s4
    ruling: main 2026-12-19 (landctx Q-9): the fifth pass goes into gate.c `reach_print`; ARV-8's population is the 5 enumerators plus the four declared tables the hand list never walked (window_stop.c `wf_atable`, window_frame.c `wf_etable`, window_margin.c `wf_mtable`, window_span.c `wf_spantable`); ARV-8 is TAKEN at the first of (i) a declared table whose REACH a check wants and whose pass is missed (a table in rows.tsv with no pass, or a pass with no rows.tsv row), (ii) REACH wanted for the four window tables, (iii) the hand chain reaching six passes (then the next table's change carries ARV-8 instead of a sixth pass)
  - [ARV-10-ONE-DENY] STATE:not-started — kit: one deny mechanism at the seam (the bit's 3 readers plus the reversed reader)
    filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
    status (2026-11-24): filed; M, kit (MF_SITE_ABI) + pcrec edit in the same commit + G2 re-cut; serialises with [FLAG-DEMOTE]; needs the kit manager's amendment of Q-M1b-1
    waits: [FLAG-DEMOTE]; main's amendment of docs/spec/registry.md §6 para 7 if an options row is taken
    trigger: [FLAG-DEMOTE]'s opening, the next MF_SITE_ABI layout event, or a second MF_D_* bit. docs/spec/registry.md §6 para 7 is NOT amended here: MAIN amends it only if ARV-10 is taken with an options row (note §9)
    refs: memfn/docs/arch_review_2026-11.md §7 ARV-10, D-s3, §9
  - [ARV-11-SPELLING-HALF] STATE:not-started — kit: the level C-spelling half (D146 add. 1) for the 4 spelling tables, facts to the facts half
    filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
    status (2026-11-24): filed; M, no-mover at x86; bounded at spelling (no level-admission fact, level choice or include report)
    trigger: R-48's architecture note, or the next spelling-table change; one event with ARV-6
    refs: memfn/docs/arch_review_2026-11.md §7 ARV-11, B-s2
  - [ARV-12-RENDERER-IFACE] STATE:not-started — kit: the renderer interface leaves the public structs (rides the filed R1 item)
    filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
    status (2026-11-24): filed; L, kit (MF_SITE_ABI) + harness; 5 mf_pred fields leave, 2 window-site value reservations move, end_back per H6; G2 route re-cut
    trigger: the R1 filing's triggers ("a renderer change" may have fired) or Table E legacy rows retiring; D162 add. 3 for the ranking
    refs: memfn/docs/arch_review_2026-11.md §7 ARV-12, D-s4, D-s5
  - [ARV-18-SECOND-MECHS] STATE:not-started — kit: implement-then-replace register rows for the 10 second mechanisms the tables second-guess
    filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
    status (2026-11-24): the ten register rows are written (architecture.md part 3) by lane arvfile; P2's dominance compare still needs its own census row, and `ren_fused`'s carrying event is proposed in A-s4
    next: the kit adds P2's census row (a check change, doc + one census row); each remodel is M-L at its own census trigger
    refs: memfn/docs/arch_review_2026-11.md §7 ARV-18, A-s4, §6
- [OPTLOOP] STATE:ongoing — THE OPTIMIZATION LOOP
  filed: 2026-09-21 Frank
  status (2026-10-12): ROUND 1 CLOSED 2026-10-05 (batch gate complete, docs/dev/lanes/r1gclose_report.md); rounds 2 and 3 share one batch gate (D144 addendum 3); ROUND 3 SELECTED 2026-10-06 (docs/dev/optloop/round3_selection.md…
  why ongoing: each round's selection is by measurement and the bench keeps producing new trailing cells, so there is no end state, only rounds (D119, D144)
  review: at each round boundary (batch gate), and whenever the close-out freeze lifts
  refs: docs/dev/lanes/r1gclose_report.md; docs/dev/optloop/round3_selection.md; docs/dev/optloop/gapreport/gapreport.sh; decisions D119 D137 D144 D153
  note (2026-10-29, Frank): build a PRIMED list (docs/dev/optloop/primed_2026-10-29.md) from the subst (O-109), unusual (O-112) and regular (O-111) readouts, designs ready now; ONE optimization build at a time until [INLINE-C] is done, then the next round takes 4-6 in total, 2-3 builds at a time (weekend scale).
  analysis (targets by priority, grouped by CAUSE; D119's taxonomy + priority rule) -> per-mechanism plans -> an implementation batch of <=3 mechanisms, each an axis -> surgical correctness (identity gates, test-axes, sabotage) -> bench individually in the carve-out against the measured-gap bar -> make test on the set -> cycle -> full suite. TWO-TIER ACCEPTANCE (D144): alpha = make test + targeted timing per optimization; batch gate = full battery + wide bench per round; regressions become issues unless they are wrong answers. ITERATION POLICY (D119 addendum, Frank 2026-09-22): REPEAT on capability until under threshold; dive into another subbench when a row's investigation is better served there; open a NEW subbench when something deserves dissection — adaptive, searching; selection by measurement (D119).
  The DEFAULT path stays algorithmic and constrained to the engine architecture (wholly different = deferral); SIMD is the memfn kit's opt-in layer ([OPT-SIMD]). Children expand per cycle as [OPTLOOP.N.analysis] / [OPTLOOP.N.impl]; the parked candidates are listed under 'Candidates' below (D137). STANDING DUTY (moved from the archived [OPT-GAPREPORT], delivered: gapscript 0bb52eab, gaprep 829c728b, o83read): run the repeatable gap report (docs/dev/optloop/gapreport/gapreport.sh; D144 addendum 2) at selected round boundaries after a wide bench reading.
  - [OPT-REVEND] STATE:blocked — REVERSE-FROM-END SEARCH
    filed: 2026-10-05 (first appearance in plan.md, git; author unrecorded)
    status (2026-11-11): PARKED, blocked on its own D77 trigger (below). Built: L0 c85a1aac, L1+L2+stage 2 7388f1c0 (abi 73), B3 206cf0a0b (abi 78); B4 e842fe537 is [COMPOUND]'s driver; no bench cell in the population yet
    trigger: (D77, not met) a bench cell in this population — an `anc-tail` family (`\d+$`, `\s+$`, `\w+\z`, `[^/]+$`, `.*\.txt$`; matching and non-matching tails on a long subject) showing pcrec-vs-peer at rank — or a user/real-world pattern census naming the idiom (the bench's `wild-*` validators are all…
    refs: docs/dev/optloop/revend_census.md; tests/revend/stage2_captures.rxt; docs/design/locate_finish.md; docs/dev/lanes/rewtwin_report.md; docs/design/endmark.md; decisions D62 D77 D137 D156; known_issues K49 K50 K103
    WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): the end-reject half of K181 (suggestion 2) needs a reverse machine on the attempt route; this row's R2 "start-anchored does not help" is the premise K181 corrects. Cells: moment-iso8601 re2 x35.7 / jit x3.7, email-owasp vs x16.1 / jit x6.6 (the reverse reject does NOT help email-owasp, both directions are O(n)). Not scheduled; the trigger reading stays this row's own. docs/dev/lanes/lossread_report.md.
    for a pattern every match of which ends at `n` (`\z`) or at `n`/`n-1` (`$`, `\Z`), seed the existing reverse DFA at `n` (and at `n-1` when `s[n-1]=='\n'`), run it backward until it dies or reaches `search_from`, and take the smallest accepting position `s*` as the match START; then run the artifact's existing anchored entry once from `s*` for the end (leftmost-first can still choose `n` or `n-1`) and the captures (the VM over the found span). This REPLACES today's O(subject) forward pass (an end-pinned machine cannot stop before `n`; the skip loop helps only while parked in state 0) by O(match) work, on matching AND non-matching subjects.
    EXACTNESS: every match ends in {n, n-1}, so the starts of all matches are the starts of matches ending there and `s*` is the leftmost start (the same argument the shipped forward-then-reverse protocol uses at the forward end); the end is never read off the reverse walk. WHERE IT DOES NOT HELP: start-anchored `^...$` (class S: one attempt at 0, D77's `(?:P)\z` whole-subject idiom), bounded width on byte encodings ([OPT-ENDWIN] already clamps the start window, 24 ns on 1 MiB; the D77 "final-byte skip gap" is moot there), `(?m)$` (pins nothing to the end, D62 control 3), VM-only artifacts (no reverse machine), `\G`, a trailing lookaround, and a leading unbounded repeat whose run IS the subject (`.*x$` on one huge line: no worse, no better). Under utf8 [OPT-ENDWIN] declines (K49/K50); a reverse walk is the natural replacement and must discharge the same boundary obligation.
    D77 LINEAGE: D77 declined an end-anchored generation AXIS and named the gap "a FOLD ON THE IDIOM (the skip loop reasoning about `\z`)"; [OPT-ENDWIN] built that fold for the bounded half; this is the UNBOUNDED half, a different mechanism (a seeded walk, not a clamp), recorded under [OS-4]'s measure-the-split charter. CENSUS (4,857 patterns, 345 bench + 4,512 corpus blocks, instrument cross-checked 0/0 against the shipped end_window fact): 22 bench byte + 4 utf8 and 733 corpus rows are end-pinned; the bench's are 17 start-anchored + 5 bounded-width (all at the floor, 24-454 ns vs `jit` 51 us-1.2 ms) and ZERO start-unanchored unbounded; the corpus has 33 distinct (47+1 rows, 32 DFA-routable), all anchors/view correctness witnesses.
    Scratch-tier Linux: today's linear scan on the idiom costs `\d+$` 0.87, `\w+$` 3.15, `\s+$` 2.5-3.1, `[a-z]+\.txt$` 3.2 ns/B (0.9-3.4 ms per MiB) against 40-160 ns for the same shapes bounded and windowed. TRIGGER (D77, not met): a bench cell in this population — an `anc-tail` family (`\d+$`, `\s+$`, `\w+\z`, `[^/]+$`, `.*\.txt$`; matching and non-matching tails on a long subject) showing pcrec-vs-peer at rank — or a user/real-world pattern census naming the idiom (the bench's `wild-*` validators are all `^...$`). First owed step when it fires: the hand-twin (replace the emitted forward loop by the seeded reverse loop) with answer-identity over the `end_window.rxt` subjects.
    [REVEND-WALK-FORM] ANSWERED 2026-10-12 session 110 (lane b3rev, archived with this cleanup; docs/design/endmark.md section R + endmark/b3rev/timing/): form W — seed views resolved before the loop, first step peeled per seed; the per-iteration view probe is the whole gap (+0.93 ns/call), T/W 1.47-1.90x, 0 wrong over 90.96M cells; B3 adopts W for its walks.
  - [COMPOUND] STATE:ongoing — THE COMPOUND ARTIFACT: one controller over private sub-artifacts (first client MATCH-SPLIT)
    filed: 2026-10-12 Frank
    status (2026-11-10): B0-B2 merged 2a54c3e71; B4 (driver) e842fe537 (abi 77); B3 for [OPT-REVEND] 206cf0a0b (abi 78); compound.md rev 2.2; E0, E0c, E1 merged. Clients [MATCH-SPLIT] and [ENTRY-TABLE] parked in Deferred 2026-11-10
    why ongoing: a general tool whose clients each open on their own trigger (the charter lists them); none is in flight
    review: when a client's trigger fires, and whenever the close-out freeze lifts
    refs: docs/dev/reviews/2026-10-12-r2-composite.md; decisions D88 D144 D151 D163 D164
    LATER (r368 F9): a part hands its messages to its shell, which prints them only when the part ships; today a part that is thrown away has already printed. Witness, utf8: `(?:^|\s)\p{L}+\d\p{L}+` prints 3 lines on stderr, and 11 when the design of [ENG-ABS-CARET] compiles it twice; trigger: that design's second run is built.
    the COMPOUND ARTIFACT as a general tool: one exported call interface (a controller) over private sub-artifacts the unchanged compiler produces, linked via [EMIT-ENTRIES]' three categories (exported / kept static / omitted), one rx_info. First client [MATCH-SPLIT]. Other clients, each gated by its own trigger: DFA-locate + VM-finish captures (TRIGGER: a capture-heavy bench cell on the VM where a DFA locate is possible; check vs the hybrid first); per-branch locators (4c / D151 add. 6 F2); [ADAPTIVE-ARM]; arch-specific versions with run-time dispatch (TRIGGER: a SIMD form that must ship beside its scalar form, D144 add. 4). (2026-10-12, D163 add. 3) ONE captures array in the parent's numbering across all parts (parts declare written/read groups; standalone parts renumbered).
    Client 7 CONCATENATION SPLIT (DFA prefix A, VM suffix B; unique-end A; PARKED, trigger: a VM-routed bench cell dominated by a DFA-able unique-ended prefix). Client 8 LOOKAHEAD-AS-CHECK (D164 add. 2: unbounded trailing lookahead as X-DFA + anchored Y-check; unique-end X; monotone Y = Σ*·Z only; PARKED, trigger: a bench cell held on the VM by an unbounded trailing lookahead).
- [UCP] STATE:started — PCRE2_UCP semantics (`\w \d \s \b` + POSIX classes over code points) under `-e utf8`
  filed: 2026-09-30 filer not recorded
  status (2026-11-11): U3 COMPLETE (merge 9d2bb0011, lane ucax3: char-step Unicode word boundary under utf8, review fixes, census/witness/anchor re-pins; D130/D134 addenda 2026-11-11); U4 PARKED: a new start under close-before-start
  trigger: U4 PARKED (Frank 2026-11-11 evening, "Park it"): first candidate after set S4 as its own set (U4 + the owed D134 island-vs-hybrid timing row), or sooner if a bench cell shows a Unicode `\b` pattern losing; the kit-sized UCP route stays owed under [CLS-TREE] (D130 addendum 2026-11-11)
  refs: docs/design/plan_row_bodies/UCP.md; docs/design/ucp_measurements/u3_island_twin.md; docs/design/ucp_design.md; docs/dev/ucp_study.md; docs/design/poss_arms_measurements/rev21/r21_claimmark.py; decisions D130 D134
  supersedes utf8_design.md §14 ASK 4's 'no axis at M5, door open'. Design docs/design/ucp_design.md; inputs docs/dev/ucp_study.md, lookaround_census.md, cls_tree_design.md §3.4/§9. TRIGGER for [ART-POSS-ARMS]'s re-sweep (archived row; poss_arms.md §8.3): when the kit-sized UCP `\w` route lands under `-e utf8 --ucp`, re-sweep the arms' `utf,ucp` rows — `docs/design/poss_arms_measurements/rev21/r21_claimmark.py` pins their REFUSED count (`UCP_PIN`) and exits 3 when it moves. FULL TEXT (long-form charter and history, moved 2026-10-12): docs/design/plan_row_bodies/UCP.md.
- [VAR] STATE:ready — VARIABLES + SEARCH/REPLACE
  filed: 2026-09-23 Frank
  status (2026-10-26): pattern half MERGED (809aab12, module `vars`); M9 gate MET: [M4-SUBST] core landed 9ae59f5d4 (replace half = compiled substitution); M9 itself not started. Long form and older status: docs/design/plan_row_bodies/VAR.md
  ready: M9, variables in the replacement (the replace half); before it landed: pattern half 809aab12 (module vars) and the M9 gate [M4-SUBST] core 9ae59f5d4; priority over not-started work when the close-out freeze lifts (Frank 2026-11-10)
  refs: docs/design/plan_row_bodies/VAR.md; docs/spec/vars.md; docs/design/variables_and_replace/variables_common.md; decisions D6 D77 D121; known_issues K50
  DISCUSSION (owner 2026-12-12, not a ruling; verbatim in docs/dev/pred/from_main.md M-18): declare a CONSTRAINING regular pattern per variable, the way a capture group has one, "to both validate the user input variable as well as use it in the pattern analysis", so a variable can run on the DFA engine as a backreference can; this needs a new spelling for a variable. Manager's reading (hand-reasoned, unmeasured): substituting the constraint L for `${v}` makes the pattern a regular SUPERSET the DFA can run; exactness needs one equality check of v's span against the value (the backreference verify), free when v's span is a fixed offset ([ENG-TDFA] stage 1's fact); when L is finite and small, [BACKREF-FINITE]'s enumeration removes the check; validation at call time reuses a compiled matcher for L. Open: the spelling (bash's `${v:-...}`/`${v:+...}` already take the colon), the error tier for a value outside L, and the D77 trigger.
  DISCUSSION continued (owner 2026-12-12, M-19 verbatim): spell the injection site like a named group, a LABEL for the variable that other parts of the pattern can reference, partly to free `${…}` for the predicate language's holes. Manager's sketch, not ruled: `(?<$name>L)` = match exactly the caller's value of name, which must be in L (RUN: a PCRE2 error, so free; `=`/`!` are not). Open: the shorthand for an unconstrained variable; `\k<name>` (the value again) vs `(?&name)` (runs L, any member); whether the label is a capture or label-only (D208); the replacement template's `${name}` stays (templates are not patterns); migrating the shipped `${name}` pattern form (pre-1.0).
  DISCUSSION continued (owner 2026-12-12, M-20 verbatim): a variable used as a FLAG through the conditional spelling. Manager's reading (hand-reasoned): a variable condition is fixed for the whole call, so it needs none of [CONDITIONALS]' per-position machinery and need not wait for that parked row: compile one machine whose start state the value selects (the value read as a virtual first symbol), shared states where the arms converge; k independent flags multiply variants (2^k), bounded by the size policy. Conditions: set/unset, equals a literal, in the variable's declared pattern. Spelling `(?($v)yes|no)` is a PCRE2 error (RUN), so free.
  shell-style variable insertion (bash/zsh syntax, `${name}`, `:-`/`:+`) for patterns and replacements, one common variable design plus two consumers: docs/design/variables_and_replace/variables_common.md, variables_pattern.md, replace_design.md, variables_roadmap.md (reports vardesign, varmvp, vartriage, varfollow). The central claim, which survived every panel lens: a pattern variable IS a backreference with a caller-supplied span (so caseless is the backref's own compare). ABSORBED [FEAT-VAR] (SUPERSEDED 2026-10-12): its four design questions are answered ((b)(c) answered, (d) a signature change, (a) the DFA string-edge variant stays deferred). FULL TEXT (long-form charter and history, moved 2026-10-12): docs/design/plan_row_bodies/VAR.md.
- [MEMFN] STATE:ongoing — MEMORY FUNCTIONS
  filed: 2026-10-04 Frank
  status (2026-10-12): the scalar-layer migrations M1-M7 (precheck/ofsskip, PF, STAY/EDGE/VMSPAN, MLINE, N7, VMSTRIDE) are MERGED at zero movers (N6 retired by D147 add. 12; VMLAZY and N7U settled by R-12)…
  why ongoing: a standing kit with its own request ledger (memfn/docs/requests.md): pcrec asks for rows as it needs them and the kit owns its roadmap, so the umbrella has no completion state
  review: when the request ledger has no open R-n for a month, or at each kit contract revision (integration.md)
  refs: memfn/docs/requests.md; memfn/docs/journal.md; docs/design/literal_scan/compare_stack.md; studies/simd1; docs/design/memfn/; docs/design/memfn/integration.md; decisions D82 D91 D146 D147; known_issues K82
  a general-purpose, independently valuable project of byte-search/compare kernels (memchr2/3, memrchr, byte-set membership, ranges, caseless run find, multi-literal, run verify — the menu is the requirements' to fix), x86-64 + aarch64/NEON, whose kernels pcrec can later EMIT into self-contained generated code. Named generally on purpose ("pcrec-simd is too specific"); working name `memory-functions`.
  Frank's sequencing: (R1) REQUIREMENTS FIRST — needs derived from pcrec's search-site inventory (docs/design/literal_scan/compare_stack.md §2), D91's two budgets, [OPT-SIMD]'s ISA/dispatch notes, studies/simd1, the bench's class-shape census, AND a binding-form criterion: when a kernel may be a FUNCTION CALL (libc-style, PLT/ifunc, ~3.5 ns/call measured by lane k82cost), an INLINE call (static inline / header-only), or INJECTED code (emitted text specialized per pattern) — the K82 short-call term (~10 ns pair-arm floor, two memchr calls) is the motivating case, "it shouldn't have this 10ns overhead"; (R2) SURVEY existing open-source implementations against R1 (adopt / borrow ideas / build) — "it doesn't make sense to blow a bunch of time reinventing the wheel; at a minimum get ideas"; (R3) findings to Frank, who decides the way forward (adopt, fork, or a NEW SEPARATE REPO — the scope mandate is extended only on that ruling).
  Deliverables live in docs/design/memfn/ until then. If built, get it underway early so [OPT-SIMD] is not waiting. Current contract: docs/design/memfn/integration.md (revision 4.9); other deliverables docs/design/memfn/. Cross-notes: [SIMD-META], [OPT-SIMD], D91, D82, D146, D147, K82 (Q7).
  - [CELLS-PIN] STATE:not-started — pin the slot harness's cells.<job>.tsv sha in the run record at finalize, every timing window
    filed: 2026-11-15 manager (review 2026-11-15 r5 memfn-mfindcomb, FIDELITY-5 pin part)
    status (2026-11-15): not started; the duplicate-line refusal half of FIDELITY-5 was FIX-NOW and ships with the mfind landing
    trigger: (D77) the next timing window run through the slot harness, or any finding that a cells file was edited or swapped after its run.
    refs: docs/dev/reviews/2026-11-15-r5-memfn-mfindcomb.md (FIDELITY-5 row and its ruling line; that round's fidelity.md); [MEMFN]
    FILED, NOT SCHEDULED. The slot harness's cells.<job>.tsv is pinned by nothing, so a post-run edit or swap of the file (duplicate lines, reject-token swaps) moves rows silently; the record must carry the file's sha256 taken at finalize, in every timing window, and a cells file whose sha differs from the record must fail loudly when the record is read.
  - [MEMFN-ENTRYSINK] STATE:not-started — a third kit sink: a function-entry point for setup invariant to an outer loop
    filed: 2026-10-08 Frank
    status (2026-10-08): not started
    trigger: (D77) a SIMD form whose assembly shows per-call setup re-done inside an outer loop, plus a measured gain from a hand twin that hoists it, under D147 addendum 13's bar.
    refs: decisions D77 D147
    FILED, NOT SCHEDULED (Frank, 2026-10-08: "something we can look for at the point we think we might need it"). A third kit sink on `mf_use`, a FUNCTION-ENTRY point pcrec names at the top of the entry body, for setup that is invariant to a pcrec-owned OUTER loop but not a compile-time constant (e.g. a value from the subject length or end pointer, or an alignment prologue). Candidate sites: the pre-check in the attempt loop, find-all retry, the hybrid re-seed. Today the kit has only file scope (`mf_define`, `mf_flush_helpers`, `static const` tables) and the use point.
    Pattern-constant setup (`set1` of a literal, mask loads) was first assumed to need neither ("gcc hoists it or it is a constant"); CORRECTED 2026-10-08 (kit r9fu measurement, lane/memfn-r9 @ fbc4a410): gcc 15.2 rebuilds set1 broadcasts at every function entry, even from a `static const`, so entry setup is real per-call cost; the only candidate site today is the filed OFS run-pinned form. RULE (Frank): build SIMD forms WITHOUT it, then measure whether adding it moves the needle. TRIGGER (D77): a SIMD form whose assembly shows per-call setup re-done inside an outer loop, plus a measured gain from a hand twin that hoists it, under D147 addendum 13's bar. If built: a contract step (`MF_SITE_ABI` bump), with pcrec owning where the point is.
  - [MEMFN-CI-ASCII] STATE:not-started — ASCII fast path inside the caseless span-match residual (utf8 backrefs and variables)
    filed: 2026-10-09 Frank
    status (2026-10-09): not started
    trigger: (D77) a measured cell where a utf8 caseless backref/variable compare costs time.
    refs: decisions D77 D147
    FILED, NOT SCHEDULED (D147 addendum 14, Frank 2026-10-09). An ASCII/single-byte-fold FAST PATH inside the encoding residual `<prefix>_span_match_caseless` (caseless backreferences AND `${name}` variables under `-e utf8`): when both spans are ASCII, the compare is the kit's masked byte compare (a kit site, the byte-domain sub-loop of a character walk); otherwise the encoding's decode walk (N7U, retired from the manifest). TRIGGER (D77): a measured cell where a utf8 caseless backref/variable compare costs time.
  - [MEMFN-RTDISPATCH] STATE:not-started — runtime dispatch for SIMD forms
    filed: 2026-10-08 Frank
    status (2026-10-17): not started; SHAPE RULED (D155 add. 5): each ISA level a target-attributed part chosen by the compound controller; one-shot search checks per call, the iterator keeps the choice in its state; never an artifact static
    trigger: (D77) more than one architecture selected for runtime support AND a hot-loop SIMD form exists — possibly theoretical today.
    refs: memfn/docs/responses.md; decisions D77 D155
    FILED, NOT SCHEDULED (Frank, 2026-10-08, D155). RUNTIME DISPATCH for SIMD forms. Why: a 500 KB artifact must not need 4-5 whole copies, one per CPU. OUT OF SCOPE: per-arch separate artifacts (one lib.so per -march, selected at load) already work through static selection; pcrec needs nothing for them. SHAPE: per-site multiversioning — only the hot helpers are duplicated per level; the level set is named at compile time and need not cascade (e.g. "AVX-512 or scalar"); static and runtime selection share the same file-scope helpers (D155 Q-R9-6 amendment). DISPATCH BY FREQUENCY CLASS per site: INFREQUENT sites (pre-check, find-start; about once per search call) may choose at runtime; FREQUENT hot-loop sites never pay a hardware check — they take a static choice, the lowest common level of the selected set or a named most-common level. Each site states its class (e.g.
    PRE FUNC per call; the OFS re-seed sits inside the scan loop). TRIGGER (D77): more than one architecture selected for runtime support AND a hot-loop SIMD form exists — possibly theoretical today. If built, the class is a `freq` column in DELEG_SITES (D155 addendum 1, Q-R9-11). Text: memfn/docs/responses.md (lane/memfn-m7 tip).
  - [MEMFN-G2-TESTEDRUN] STATE:not-started — G2 draw of a member landmark beside a TESTED run, with a run-gate oracle input
    filed: 2026-12-20 manager (r257 SOUND-1, lc1b landing)
    status (2026-12-20): filed; nothing built. The kit admits the shape (precheck.c byte_landmark) but G2 never draws it and the blinded oracle has no run-gate input.
    trigger: the first pcrec site that states the shape (kit unit 4 or later).
    refs: docs/dev/reviews/2026-12-20-r257-memfn-lc1b.md (SOUND-1); memfn/tests/g2/pctx_oracle/CLAUDE.md
    Charter: a tested run that is not the landmark gates from its run floor (window [max(0, lo + omin), n)), no context, PC2 by role. A G2 draw of that shape needs a run-gate oracle input: a D27 oracle change, so a blinded author or the manager's ruling; or a stated exclusion.
  - [MEMFN-RENDERPIN] STATE:not-started — a committed per-file fingerprint of the kit's rendered text
    filed: 2026-12-27 manager (kit's item, review r391 CHECKS-3, R-64 U1 landing)
    status (2026-12-27): filed; nothing built. The render diff (test-memfn-render) is opt-in and run by hand against a built parent.
    trigger: the build of R-64's unit U3, the next unit whose claim rests on the render diff (docs/design/memfn/walk_vector.md §8).
    refs: docs/dev/reviews/2026-12-27-r391-memfn-r64u1-code.md (CHECKS-3); docs/design/memfn/walk_vector.md; [MEMFN]
    Charter: commit a per-file fingerprint of the kit's rendered set and compare it in a standing `make test` section.
  - [MEMFN-SERVES-ALL] STATE:not-started — ONE MF_SERVES_ALL OVER fields.def FOR THE WHOLE _SERVES FAMILY
    filed: 2026-12-20 manager (r257 house-4, lc1b landing)
    status (2026-12-20): filed; nothing built. PC_SERVES is the ninth hand copy of the field enum among the _SERVES homes; a missed new field declines the rows loudly at the first stating site that reaches pc.
    trigger: the next new field added to fields.def, or a missed-field decline surfacing at a stating site.
    refs: docs/dev/reviews/2026-12-20-r257-memfn-lc1b.md (house-4)
    Charter: replace the hand-copied field lists of the _SERVES family (9 homes) with MF_SERVES_ALL, an X-macro over fields.def. One change for the whole family, not per home.
- [OPT-SIMD] STATE:ongoing — SIMD emission for candidate scanning, ISA-neutral from day one
  filed: 2026-10-08 filer not recorded
  status (2026-10-12): RQ-3 MERGED 2026-10-09 631771b7 (abi 71) and RQ-2 MERGED 2026-10-09 7b98a046 (D157 ranked rarity array, MF_SITE_ABI 9, S731-S737); R-13 batch 1 (the vrun rows) and the R-14/R-15/R-16 follow-ups are BUILT (docs/dev/lanes/r13_report.md, r14b, r14p, r15b, r16b)…
  why ongoing: a parallel opt-in kit thread (-fmemfn-simd stays OFF by default; D144 add. 4): each form must beat scalar on the targeted hardware or show a named benefit, forever
  review: at each SIMD verdict, a planned bench run on the targeted hardware
  refs: docs/design/plan_row_bodies/OPT-SIMD.md; docs/dev/lanes/r13_report.md; studies/simd1; docs/design/memfn/integration.md; decisions D119 D147 D157; docs/dev/lanes/tailcomp_report.md (class E, 2026-12-09: frequent-first-byte literal scans keyword-prefix-order, foo|foobar, file-ext-order, router-prefix-order, json-constant, union-select, sleep-benchmark, slack-webhook sit x2 to x22 behind rust/pcre2-jit; this row plus the kit's filed vrun-over-fn-memchr form; no new step)
  WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): C1 (pure scalar class-table start scan `while (!table[s[p]]) p++`, 6-7 instr/B; the start scan of 22 of 70 capability patterns): high-byte-run vs x11.1 (98% of its instructions in the loop), quoted-delim-match jit x4.0; with C2 this is suggestion 1's loss mass 28.9 of 58.2. Only union-select takes a SIMD form today (`RX_MEMFN_FORMS "vrun@w16"`, tailcomp 280 -> 120 us). Kit design request R-53 (memfn/docs/requests.md). Default-on policy: [SIMD-DEFAULT]. After a k = 1 kernel lands re-read utf8-lead-no-cont (C7). docs/dev/lanes/lossread_report.md.
  (Frank 2026-08-31: x86-64 AND aarch64/NEON are supported targets, neither primary; D147 addendum 8). The pre-kit text in the full row (studies/simd1, opt3_dfa_scan_measurement.md s.3-4, x86-only measurements) is input to the kit's design, not a plan. Design: docs/design/memfn/integration.md (§R4.9) and memfn/. FULL TEXT (long-form charter and history, moved 2026-10-12): docs/design/plan_row_bodies/OPT-SIMD.md.
  - [OPT-SIMD-REVWALK] STATE:not-started — SIMD run walk for the scan edge's reverse class-run loop (tail family)
    filed: 2026-12-09 manager (owner Frank 2026-12-09: "tail-fixes: yes"), from lane tailcomp
    status (2026-12-09): measured, not built: the walk is 6.00 instr/B, 1.04 cyc/B (scalar table load); the AVX2 hand twin on tail-word-eoz measured x12 (12.0 -> 1.0 us, answers identical on 5 subjects)
    next: after U3 (owner 2026-12-09): design the SIMD loop form for the scan edge (emit_dfa.c axis I, "SIMD slot named and not built"); witnesses tail-word-eoz, tail-space-eol, letters-bounded-tail-z
    refs: docs/dev/lanes/tailcomp_report.md (Class B, per-cell tail-word-eoz); docs/dev/lanes/tailcomp_evidence/twin_tail_word_eoz_avx2.diff
    WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): C4 siblings in the forward direction: a class run walked one byte at a time (logparse-atomic-removed vs x18.7 / jit x1.9, pwd-strength-chain jit x3.3) is the same shape as this row's reverse loop; suggestion 3 reads it with [PRIME-SPAN], [SPAN-ISEL], [OPT-NEG]. Not scheduled. docs/dev/lanes/lossread_report.md.
- [DD-11.5] STATE:started — span context producer (D168) + A_BOL/A_EOL into A_CTX? (text route retired)
  filed: 2026-09-28 lane admin88
  status (2026-11-16): part 1 CLOSED (overtaken by [COVER-CAP] stage 1, abi 108, merge fff636eda; its NFA span slice was deleted); part (b) re-filed as [CTX-FACTS-NEG]; only part (a), the A_BOL/A_EOL into A_CTX review, remains open
  next: review the idea that A_BOL/A_EOL retire into A_CTX with an absent-aware truth function (an abi event + identity gate if built); no build go yet
  refs: docs/design/definitions_table.md; src/ir/nfa.c; [CTX-FACTS-NEG] (part (b), split out 2026-11-16)
  CHARTER (re-scoped by D168 add. 1; the old "wire the table-driven text substitution into compilation" charter is withdrawn, see git history): (1) design the D168 span-context producer in `span_facts` (per-offset sets at negative offsets / past the end, {set, includes-absent, exact}; `\b` via the fold, fixed positive lookbehind, width-1 negative lookbehind), shared with kit_proof UL-0; (2) review the idea (Frank: simplification alone qualifies; measured as the special-case sites it deletes) that `A_BOL`/`A_EOL` retire into A_CTX with an absent-aware truth function (abi event + identity gate if built). The definitions table stays documentation + oracle.
  Dependency: [DD-11.6] no longer waits on this row (the survey §2: its customers re-homed); its fate is the survey's §2 proposal, Frank's.
  NOTE (2026-11-15): [COVER-CAP] design rev 4.1 (docs/design/kit_notes/cover_cap.md) DELETES the NFA span slice that part 1 built on; when COVER-CAP stage 1 gets its build go, this row must be re-scoped before its next step. STATE unchanged.
  NOTE (2026-11-15, after [COVER-CAP] stage 1, abi 108, merge fff636eda): stage 1 DELETED the NFA span slice named in the CHARTER, the status line and Z2's "span_facts slice" (`pcrec_span_walk`, the `span_facts` fact and its accessor, `MkLang`, `pcrec_known_derive`, the 48-deep horizon, the 24-deep exact loop, `KN_CAP`, the limit `PCREC_SPAN_WALK_SUBSETS`, sabotage S1149; docs/dev/lanes/covs1_report.md DELETED). Those mentions are history; part 1's producer is no longer in the tree. STATE unchanged.
  RULING (2026-11-16, the manager's, not the owner's): the 2026-11-15 re-scope proposal from lane s1tail is ACCEPTED. (i) [DD-11.5] keeps ONLY part (a); part 1 is closed as overtaken by [COVER-CAP] stage 1 (the NFA span slice it built on was deleted, abi 108, merge fff636eda); the timing look and B1 as written are moot. (ii) part (b), the D168 context facts at negative offsets / past the end, is filed as its own row [CTX-FACTS-NEG] (not-started). STATE stays started: this Active row has an open part (a) and the format has no state for a review row that has not begun.
- [DATA-PLAN] STATE:started — LARGE DATA IS PAID ONLY WHERE USED AND SHARED WHERE REPEATED (Unicode tables first)
  filed: 2026-10-24 Frank ("we need a way to only load when needed. A general data plan for extra stuff")
  status (2026-11-24): unit A LANDED (Unicode tables compacted behind src/parse/ucd_tables; merge 6c9342003, seam fix c68185294): data 254,012 -> 95,286 B, build/pcrec about -168 KB; review r97 ruled; [CASE-TABLES-WALL] filed. A1 GO 2026-11-24 (owner), lane dpcompact
  next: B: measure the small class form's speed on the utf8 bench, then route it under the size setting
  refs: D178; docs/design/uprop_more.md; [CLS-TREE]; [UCD-RECORD]; subst support unit (--emit-support, content id)
  Two places data lands: the compiler binary (tables for every property) and each generated matcher (only what its pattern uses, but copied into every matcher that uses it). Questions: share one copy across matchers in a program, a compact form for large classes, what the compiler must embed vs read at compile time. Also EMIT-4 (review 2026-10-24-r1-subst-code): subst's support unit links 23 KB of case tables into programs with no case template; D179 format, and do not link them when unused.
- [INLINE-C] STATE:ready — USER C INSIDE PATTERNS (`(?C{...})`) AND TEMPLATES (`${{...}}`, `${(...)}`): requirements first
  filed: 2026-10-26 Frank (selling points: speed, convenience over an extern rx_renderfn/callout, the front-page coolness factor)
  status (2026-10-29): stage 3 LANDED (merge b156d8f18; pins, definition-site view, --list-callouts, --include-block, F27, F38; docs/dev/lanes/ic3_report.md); stages 0-2 LANDED (abi 88-90); F28/[OPT-SCOPE] not built.
  ready: stage 4 (verify; its first act is the census brief), then stage 5 (PCRE2 wrapper); before it landed: stage 3 b156d8f18 and stages 0-2 (abi 88-90); priority over not-started work when the close-out freeze lifts (Frank 2026-11-10)
  next: stage 4 (verify; needs a census brief), then stage 5 (PCRE2 wrapper).
  refs: [M4-CALLOUTS]; [M4-SUBST]; D36 D38 D163; docs/design/backtracking_vm/design_callout_abi.md; notes and rulings: docs/design/plan_row_bodies/INLINE-C.md
  A new capability: its gate is Frank's word, not a measured need (no existing pattern can carry the feature). Pattern side rides PCRE2's legal brace callout string and forces the VM unless a post-match mode applies; the template side runs after the match and needs no VM.

- [IR-FORM] STATE:ongoing — MASTER TRACKER: every pcrec and kit emitter plans into a record form, then renders C
  filed: 2026-11-07 Frank ("create a master tracking item for all pcrec/kit planning to intermediary and add dfa to that"); manager wrote the row
  status (2026-11-07): VM body record-first step (a) DONE ([VMREC]); DFA walks planned as A-REV S1; DFA rest filed as [DFAREC]; kit planner/emitter split has no row yet. Tracker only: each member builds on its own go
  why ongoing: a master tracker whose member list grows as emitters are found (the kit planner/emitter split and the DFA rest are not yet rows); each member builds on its own go
  review: when a member row closes or a new one is filed
  next: keep the member list current; add the kit planning/emitting member as a row when the kit split is proposed
  refs: [STREAM] (the end state this serves); docs/design/stream/manifesto.md; docs/design/stream/roadmap.md (areas A-REC, A-DFATOP, A-REV); decisions D182; memory pcrec-plan-as-text-seam
  MEMBERS: (1) VM body: [VMREC], started, (a) done 3bc599c92. (2) DFA reverse walks: [STREAM] A-REV S1, one direction-neutral automaton-run record, no bytes; next after alternation lands. Frank 2026-11-07: YES, pull A-REV's whole chain forward (record, machine table, row-conjunct cleanup, then the reverse-DFA proof step); the trailing-byte pre-check is skipped (the reverse DFA supersedes it). (3) DFA emitter, everything else (start table, forward match, top level, report): [DFAREC]. (4) Kit, planning vs emitting (a plan record a back end renders; other target languages are other emitters): no row yet; [SP1D-KITSPLIT-SEAMS] waits on it; Frank 2026-11-06: design seams in split terms, do not split now, write new SIMD forms emitter-shaped. Test for each member: could the record be written to text and reread by another process (manifesto principle 9)?
- [FEAT-FAMILIES] STATE:started — NAMED MODULE FAMILIES: basic, extended, pcre2 (versioned, frozen per version)
  filed: 2026-10-27 Frank ("Basic ... pcre2 for compatibility, extended for a reasonable set beyond basic but not crazier stuff like callouts"); definitions agreed same day
  status (2026-11-06): design merged. Frank RULED: \K own module; frozen = BUILT modules; names move at boundaries; D37 graduation rule RETIRED for a release checklist per move (D37 addendum); K74 documented; quoting/named-groups diffs + wider fuzz before move 1
  next: design note + D37 addendum: versioned frozen members (basic1, extended1, pcre2-1) under a moving family name; std1 kept, unadvertised; default moves to `extended` at an announced boundary after the graduation criterion (panel + PC-3) holds for its modules.
  refs: decisions D37; src/parse/enabled.c (g_named_sets); docs/spec/cli.md §1.17; docs/spec/pattern_language.md §2.3; tags v0.1.0-beta, v0.2.0-beta
  vars (pcrec-only) is in no NAMED family but IS in `all` (Frank 2026-10-27); `all` and `none` stay as the unfrozen ends. Spec note: basic is roughly RE2's feature set (linear time). Interface work: rides [IFACE-PUSH] if it needs a new stamp or option field.
- [ANCH-AT] STATE:ready — one anchored DFA run where the start is known (F-11: 328 _match bodies)
  filed: 2026-11-06 Frank ("File it scheduled"), after asking why the DFA may drift to other starts when the start is known
  status (2026-11-10): trigger FIRED 2026-11-07 (lookbehind stage 1 c44649a69, alternation f77ed1130); scheduled by Frank 2026-11-06; a D186 CHOICE change on take[CR_ATTEMPT] adding AT (locate_finish §8 Q7), measured on the 328 bodies
  ready: the AT choice row; before it landed: lookbehind stage 1 c44649a69 and alternation f77ed1130; priority over not-started work when the close-out freeze lifts (Frank 2026-11-10)
  next: land the AT row and measure instructions:u per moved body vs search-filter (answers identical, losses listed by name)
  refs: docs/design/locate_finish.md (FIN3 verify-at, the F-11 cell, §8 Q7); decisions D156 D186
  The unanchored machine keeps its restart (start unknown); where the start is known (_match, a pinned candidate) the anchored machine fails at the first byte no prefix allows instead of scanning on. Gate: answers identical; instructions:u per moved body vs search-filter; losses listed by name.

- [DOC-INDEX] STATE:started — ruling and tracker files as a short index plus greppable details, one accessor
  filed: 2026-11-10 Frank (the ask in the charter); manager wrote the row (review 2026-11-10-r1-docfmt FREEZE NOTE)
  status (2026-11-24): T1, unit 1.0, cite resolver and T1b LANDED (archived as [DOC-INDEX-T1] in plan_completed.md); open: T2 (plan_lint folds into doc_lint), CITE-FORMS
  next: T2 (plan_lint folds into doc_lint), then the CITE-FORMS child; later units per the design's §10 readiness tables
  refs: docs/design/doc_index_format.md (+ doc_index_format_appendix.md); docs/dev/reviews/2026-11-10-r1-docfmt.md; docs/dev/reviews/2026-11-10-r2-docfmt2.md; decisions D192 D77 D153
  Charter (Frank, 2026-11-10): decisions and plan should each be a short "simple statement" file that covers most cases and is easy to recall, plus a details file from which one entry is easy to grep out by its slug; formalize the shared format and say which other files fit. Known issues third (D192).
  - [CITE-FORMS] STATE:not-started — move tests/spec_history and plan_lint PL14 onto doc_lint's one cite-form table
    filed: 2026-11-10 manager (review 2026-11-10-r2-docfmt2 R2-27, PLAN)
    status (2026-11-10): filed; unit 1 builds C8 and C13 from one cite-form table in scripts/doc_profiles.py
    trigger: T2 of [DOC-INDEX] (plan_lint folds into doc_lint), or the next cite rule proposed anywhere
    refs: docs/design/doc_index_format.md §2.4, §9; tests/spec_history/spec_history.py; scripts/plan_lint.py PL14
    Four cite checkers (spec_history, PL14, C8, C13) each carry their own regex, exemptions and baseline policy; the general form is one declared table (form, resolver, exemption prefixes, baseline, fail or warn) they all read.
- [REQ-PAST-LAST] STATE:started — stop the search loop once attempts pass the LAST occurrence of a required run (unbounded handoff)
  filed: 2026-10-29 manager (kit observation at Frank's request, memfn/docs/responses.md on lane/memfn-r30)
  status (2026-11-13): BUILT on lane/reqpast (abi 105), review r2-reqpast FIX-NOW applied by lane rpfix, PORTED onto main's K38-2 (abi 104 -> 105) by lane rpport; row handoff-attempts-unbounded stops the VM attempt loop past the run's last occurrence; cloud test + axes + mechrows OWED on lane/rpport, awaits landing.
  waits: (LANDED 2026-11-13 f6365477c, abi 105) the queued dense-hit remedy (rewrites the same stop) and a re-measure of tuning.md §2.41¶8c's timings, which predate K38-2
  trigger: (D77) a bench or corpus cell where attempts after the last required-run occurrence are a measurable share (no-match tails on long subjects, RX_REQ_HANDOFF "none")
  refs: [LANDWALK]; [REQ-HANDOFF]; memfn/docs/responses.md (R-30 note); decisions D157
  Today, for a required run at an UNBOUNDED distance, the found position is only a yes/no gate. Every match contains the run at or after its start, so no attempt that starts after the run's LAST occurrence can match: one lazy re-find (or one reverse find) as attempts pass the last known occurrence lets the loop stop at the first position past it. pcrec states the fact (required run, unbounded); the method is pcrec-only in this build (the kit is not asked for it, D157 stays the rule for any later kit method).
  Unserved remainder (listed, not dropped; ninety-percent rule): the facts lane counted 250 of 5,023 patterns that could stop; 8 are served at auto and the other 242 are declined by the row's conjuncts (the review's TH-1 text lists them: no single required byte, DFA body or hybrid). Review 2026-11-12-r2-reqpast TH-7 files the unlocks with their triggers; none is scheduled.
  NOTE (2026-11-12, Frank: "Queue that fix"): QUEUED the dense-hit remedy for the handoff rows (bounded and unbounded): after the FIRST failed attempt, obtain the LAST occurrence of the required run at or after (known hit start + 1) ONCE (a kit request R-n stating that FACT only, D157: the kit chooses the method; a backward scan is cheap in RAM but defeats kernel readahead on cold mmapped subjects, a forward keep-latest pass reads in readahead order with no per-hit call; our timing covers warm data only, the cold case is argued, not measured), then each attempt compares its position with that number instead of re-asking the presence site. Expected: the dense-hit loss (1.38 vs 0.81 ms; bounded row 1.56 vs 0.71) goes away, after which the rows may move from the public -fno-req-handoff deny to a test lever (D195 / FLAG-DEMOTE) ONLY IF the method has no losing case (next NOTE).
  NOTE (2026-11-12, no-loss condition): no case slower than the plain loop (Frank 2026-11-12 on cold mmapped subjects): a backward scan loses on cold mapped tails, a forward keep-latest pass loses when a match comes early in a long subject with hits to its end; a lazy re-ask with doubling look-ahead ("any occurrence >= d bytes ahead?", d doubling on yes) reads forward, near the loop, with O(log) calls on dense hits, is the candidate with no constructed losing case. The request states the fact + the no-loss requirement; otherwise the public bit stays. Order: after reqpast lands, K38-2 and set S2; needs a measurement card (new method).
  NOTE (2026-11-12, Frank: blocks instead of doubling, "also helps with streaming"): leading candidate = BLOCKED look-ahead: one presence question per block of B bytes ahead of the loop (yes: the block's attempts run unasked; no: scan forward to the next occurrence, end of subject stops); forward-only, at most one block ahead (stream- and readahead-friendly; doubling can demand unbounded look-ahead a stream cannot supply). B is a tuning constant: derive it from a SYSTEM constant (Frank): the stream's chunk when streaming, else the page size (sysconf(_SC_PAGESIZE), POSIX libc, or a build-time page constant if the measurement shows insensitivity; not the per-device /sys readahead window, not glibc-only cache sizes) and show insensitivity across that range in the measurement.
  NOTE (2026-11-18): architecture note docs/design/dense_hit_arch.md ACCEPTED (reviews r49); Frank ruled lookahead-home = the kit's method; his words and the open starts-or-occurrences question: docs/design/plan_row_bodies/REQ-PAST-LAST.md
  - [BSPAN-LEVERS] STATE:not-started — block span: the `span-vector=force` and `span-vector-body` test levers
    filed: 2026-11-21 manager (kit review r69 R-30 relay; bsrec)
    status (2026-11-21): filed; nothing built; cut from the block-span build scope by r68 F-15
    trigger: a bound is questioned by a C6 or Zen 1 run (kit review r69, block_span.md section 8)
    refs: docs/design/memfn/block_span.md (lane/bspan3) section 8; decisions D201
  - [BSPAN-G1-TIMING] STATE:not-started — block span: G1's timing window for the manifest bins
    filed: 2026-11-21 manager (kit review r69 R-30 relay; bsrec)
    status (2026-11-21): filed; no window booked; every bin UNREACHED today (the build delivers the manifest and a dry run)
    trigger: a G1 bin reaches 8 real movers (the default width rises, or patterns land in range) (kit review r69, block_span.md section 10)
    refs: docs/design/memfn/block_span.md (lane/bspan3); docs/design/memfn/integration.md section 17.2; decisions D147
  - [BSPAN-GCC-RERUN] STATE:not-started — block span: re-run U2b's SIMD-off machine-code census when the house gcc changes
    filed: 2026-11-21 manager (kit review r69 R-26/R-30 relay; bsrec)
    status (2026-11-21): filed; the census is a compile-time reading at gcc 15.2 -O2 and has no committed instrument or owner yet
    trigger: the house gcc changes (kit review r69, block_span.md section 13; a committed check only under wrap-differs outcome 2)
    refs: docs/design/memfn/block_span.md (lane/bspan3) sections 2.2, 13; decisions D201 add. 2
  - [BSPAN-ZEN1-C6] STATE:not-started — block span: a Zen 1 run of card C6; the form is CANDIDATE until every bench box runs it
    filed: 2026-11-21 manager (kit review r69 R-30/R-31 relay; bsrec)
    status (2026-11-21): filed; unmeasured; a Zen 1 LOSS would block the level (D155 item 2, D144 add. 4), not merely move the lower bounds
    trigger: the level is built and delivered behind the OFF switch; it stays CANDIDATE until a run on each bench box that runs it, Zen 1 (ubuntubudu) via main (kit review r69 R-31)
    refs: decisions D155 item 2, D144 add. 4, D201; docs/design/memfn/block_span.md (lane/bspan3) sections 8, 13
  - [BSPAN-VANY-RIDE] STATE:not-started — block span: vany joins both lifted writers (the selector and the level block)
    filed: 2026-11-21 manager (kit review r69 R-30 relay; bsrec)
    status (2026-11-21): filed as a ride-along, not built; U2 lifts ofsskip's two writers into one shared kit helper (r68 ruling R-4)
    trigger: vany's next touch (kit design note block_span.md section 5, "One writer")
    refs: docs/design/memfn/block_span.md (lane/bspan3) section 5; memfn/src/vany.c; decisions D201
    NOTE (2026-11-21, kit relay of review r76): BOTH lifts ride here. Level-block members: ofsskip.c fn_level_block, vany.c vany_level, window.c vs_w32_block. Folds r76 SLOT-4 (V's level choice is an inline if beside the declared level rows), SLOT-5 (a) the name builders and (b) the sink-brackets predicate; SLOT-6's general form is NOTED (no build)
  - [BSPAN-SCALAR-RISK] STATE:not-started — block span: changed SIMD-off code for \w{17}/\w{20}/\w{32}-like shapes ships unmeasured
    filed: 2026-11-21 manager (Frank's scalar-check-cut answer "yes", relayed verbatim by the kit; D201 add. 4)
    status (2026-11-21): filed as a declared known risk; the scalar timing is dropped; U2b's census holds the 3 real bench sites identical and \w{20} is its floor witness
    trigger: a bench or user pattern of a changed shape (a \w-like run of that width) appears -> measure its SIMD-off code against today's
    refs: decisions D201 add. 3 (a), add. 4; docs/design/memfn/block_span.md (lane/bspan3) section 13
    NOTE (2026-11-21, lane u2land): R-47 U2+U2b LANDED on main (merge 2d8beeb2a of lane/memfn-k1108 994de281c; abi 110, re-pinned from the kit's 111; L3 takes 111); this row and [BSPAN-CLANG-DIFF] stay open
    NOTE (2026-11-22, lane u3land): R-47 U3 (the vector span's w32 level block, SIMD layer only) LANDED on main (merge of lane/memfn-k1108 d04ee5047; abi 111, re-pinned from the kit's 112; L3 re-pins to 112 after); this row and [BSPAN-CLANG-DIFF] stay open
    NOTE (2026-11-21, kit relay): the census also differs at gcc -O2 on [aeiou]-like and [A-Za-z0-9_-]-like sets and utf8 hex/digit at some k; and the 3 REAL bench sites' SIMD-off code DIFFERS under clang -O2/-O3 and gcc -Os (identical only at gcc -O1..-O3). The kit asks the owner `wrap-clang` directly (it tests his scalar-wrap premise)
  - [BSPAN-CLANG-DIFF] STATE:not-started — block span: the 3 real bench sites' SIMD-off code differs under clang -O2/-O3 and gcc -Os
    filed: 2026-11-21 manager (Frank's wrap-clang answer: "do track the clang issue with an item for follow-up to make sure no surprises"; D201 add. 5)
    status (2026-11-21): filed; U2 ships as built; the SIMD-off text is identical only under gcc -O1..-O3
    trigger: the bench's clang arms (pcrec-auto-clang and siblings) are timed; rides the kit's U5 C6 card
    refs: decisions D201 add. 5; [BSPAN-SCALAR-RISK]
- [REQ-LOOKAROUND] STATE:started — runs and span checks see through POSITIVE lookarounds into their fixed part
  filed: 2026-11-05 Frank ("we should schedule it"; "the run can go partially into a variable look around (the fixed part)")
  status (2026-12-02): L1, L3 LANDED; L2 LANDED 9bbe34428 (l2build + l2d27 cells + fix-ups l2fix/l2fix2/l2fix3; reviews r140, r144: 0 answer change; R-3 gate byte-identical to main under -fno-req-handoff)
  next: cloud verdicts of l2fix3; then CLOSE once three notes are filed: [OPT-HYB-RESEED-LANDMARK], the [L3-BOUNDED-RUN-REFINE] perf-cell note, and r144 FIXES-3 (instruction-count check on the default route's longer needle, e.g. `(?:a|bc)*bar(?=baz)`, trigger >2%)
  refs: docs/design/plan_row_bodies/POSTFACT.md 2026-11-08 (span intersection: lookahead removal + lookahead to DFA, a general form of this row); docs/design/alt_normal_form.md; docs/dev/reviews/2026-11-05-r2-alt-normal-form.md (SLOT-6 general form); [CTX-PREFILTER] (its one-character prefilter case, a reader of this fact); D172 (spans carry negative start offsets); src/facts/req.c
  NOTE (2026-11-21): abi numbers RESERVED by main (revised 2026-11-22): 110 = U2/U2b, 111 = U3 (landed first), 112 = L3 (lane l3land); a later lander re-pins to the next free number in the same change
  NOTE (2026-11-21 close): L3 (lane/l3tri4 cc96bb7a8; cloud tables on lane/l3pop fcf710c02): planted bugs 16/17 detected + S3407 declared, cloud mech GREEN; cloud axes RED = stale D3-FLOOR pin (lane/l3axtri, class b, re-pin owed); re-time queued for 01:00 11-22; lands after both, rebased on U2, at abi 111
  Probes (2026-11-05, --emit-facts): `foobar` run 666f6f626172; `(?<=foo)bar` run only `bar`; `bar(?=baz)` only `bar`; `xyz(?<=yz)abc` only `abc` (the lookbehind even cuts the consumed `xyz`). A positive lookaround is a fact about the subject at known offsets: the run extends backward across the match start (the scan begins up to the lookbehind's width before the start offset, which PCRE2 lets a lookbehind read) and forward through a lookahead (both constraints hold: intersect). A VARIABLE lookaround still contributes its fixed part adjacent to the cursor (the lookbehind body's fixed-width suffix, the lookahead's fixed-width prefix): `(?<=fo+)bar` -> `obar` at -1.
  Negative lookarounds give exclusions only and stay walls. The SAME holds for the span check (Frank, 2026-11-05: "Which is also true of the span check"): the span facts handed to the kit (D172: per-position sets, negative start offsets allowed) include the lookaround's fixed positions, so a found candidate is verified against them too, not only searched by the run.
  Frank, 2026-11-06 ("record it somewhere"): the forward-vs-lookbehind-first question is answered HERE, not by a separate ordering decision. A positive lookaround's fixed part, with its offset (a set, D187/D172), joins the one find-the-span choice set, and pricing picks the window (e.g. `(?<=\x00\x01)[a-z]+` locates on the lookbehind's bytes). Negative lookarounds only veto at FINISH. The in-FINISH check order is left to the reverse-DFA work (A-REV). Cheap trigger: a compile-only census of corpus/bench patterns whose rarest bytes sit inside a positive lookaround; likely after A-REV (same facts).
  NOTE (2026-11-18): architecture note docs/design/req_lookaround_arch.md ACCEPTED (review r50); Frank ruled context-producer-home (ONE span, one producer); remodel-go is the manager's call; both in docs/design/plan_row_bodies/REQ-LOOKAROUND.md
  - [REQ-LOOKAHEAD-BYTE] STATE:not-started — a byte that a positive lookahead needs joins the needed set
    filed: 2026-12-25 main (lane k262's question)
    status (2026-12-25): not started, no go; K262's fix leaves it as it is: a give-up on a text without such a byte still stands, and with the byte in the fact it would be asked for there at no cost to other searches
    trigger: the next edit of src/facts/req.c for its own reason, or the owner's word
    witness: `(?=([a-z]+)+@)a` on 30 `a`s gives up (-2), with and without `^`; the needed `@` is never tested. A change of the FACT (src/facts/req.c), not of a reader; the byte may stand past the match's end, so every reader that places it inside the match is checked first
  - [REQ-TEST-LATE] STATE:not-started — the needed-byte test runs only once an attempt has cost as much as the read would
    filed: 2026-12-25 main (session 164), from review r377 F4
    status (2026-12-25): the correctness half is built by K262's fix (lane k262late): asked where a search would give up, so no such give-up is left. Left over: a search that is slow and does NOT spend its budget still pays for the whole of it; neither designed nor measured
    trigger: a tokenizer-like caller (`\G`, start moved up) or bench cell where the per-call read is a measurable share; or a second such loss
    refs: K262; decisions D236, D77; [REQ-PAST-LAST]; docs/dev/reviews/2026-12-25-r377-k262-code.md
    Aim: no give-up, and no read on calls that fail or match at once. Costs to weigh: a check in the step count, one more state to test.
  - [L3-CONS-REENTRY] STATE:not-started — the forward scan re-enters on a BACK run's consumed extent (K' >= 0)
    filed: 2026-11-20 manager (review 2026-11-20-r65-l3feat A step 2, HOUSE-6 unlock 1; lane l3r65 wrote the row)
    status (2026-11-20): filed; nothing designed. L3's pick rule keeps BASE's run where a re-entry exists; this would let BACK keep it too
    trigger: L2's design (L2 must re-check every forward-scan re-entry anyway, span_arms §14.4 L2's REV 3.3 line)
    refs: docs/design/span_arms.md §14.4 L3 REV 3.3/3.4; docs/dev/reviews/2026-11-20-r65-l3feat.md A, Q; docs/design/plan_row_bodies/REQ-LOOKAROUND.md on main, the LEAN paragraph (Frank's 2026-11-20 words, landed on main after this row's branch was cut; quoted verbatim in span_arms §14.4 L3 REV 3.4, review r66 TRADE-2)
    The re-entry restricted to the run's consumed extent, K' = whole_maxoff + cons_lo >= 0, re-asks only consumed bytes, so it needs its own soundness argument (the decline's lesson: equal DFA states have equal futures only over consumed bytes). Frank's 2026-11-20 lean (a discussion, not a ruling): graph-based re-entry ("follow the proved bytes through the whole graph") waits for a general rx/graph manipulation layer, as the predicate language will need one.
  - [L3-BOUNDED-RUN-REFINE] STATE:not-started — refine "bounded" toward "keeps re-entry" with gen-tier dominance facts
    filed: 2026-11-20 manager (R-1 of lane l3chk; route 2 of the byte/UTF-8 run asymmetry, not taken)
    status (2026-11-20): filed; nothing designed. Route 1 (declare the asymmetry, generalize the DD12a(i) checker) was taken instead
    trigger: L2's design, or a measured loss from a bounded run that hands off nothing
    refs: docs/dev/lanes/l3chk_report.md; docs/dev/lanes/l3r65tri_report.md; tests/codegen/manifests/k50_gate_refinement.txt [l3chk]; src/findings/default.rxt:42-46; D123-4
    `(?<=a)(b)\1x` and `(?i)(?<=ab)(b)\1x` state a run under byte (the byte-only byte-rate tie-break) and none under UTF-8; neither side is slower than BASE. NOTED by review r66 EMIT-1: bounded one-byte consumed bests with no handoff (`(?<=foo)b`, `(?<=foo)[bc]`) block BACK too; the same shape, trigger unchanged. The refinement would make the pick rule decline a run that keeps no re-entry from gen-tier dominance facts, removing the asymmetry at its source rather than declaring it.
  - [L3-BACK-CLIP] STATE:not-started — a BACK join that overflows the stored bound clips lookbehind bytes first, not consumed ones
    filed: 2026-11-20 manager (review 2026-11-20-r65-l3feat L, EMIT-5; lane l3r65 wrote the row)
    status (2026-11-20): filed; measured mixed (0.87 to +10%) on one shape, minor
    trigger: a bench cell with a long lookbehind before a long consumed run (`(?<=a{20})b{8}zb{11}`'s shape)
    refs: docs/dev/reviews/2026-11-20-r65-l3feat.md L; src/facts/req.c `rb_top_back`
    `lg ++ head` keeps the first 32 positions, so a long lookbehind clips the consumed run from the right: `(?<=a{20})b{8}zb{11}`'s offsets 0..19 -> 0..11, consumed bytes BASE had are dropped.
  - [L3-BYTE-LANDMARK-WIN] STATE:not-started — take BACK's run over a byte landmark where it wins (the given-up x6 on English text)
    filed: 2026-11-21 manager (review 2026-11-21-r66-l3fix EMIT-3 ruling; lane l3r66 wrote the row)
    status (2026-11-21): filed; given up at landing. The pick rule keeps BASE's byte-landmark handoff (no loss), which also gives up a win
    trigger: L2's design, or a bench pattern that reaches the shape (an empty consumed run, a necessary byte at a bounded K, a lookbehind run)
    refs: docs/design/span_arms.md §14.4 L3 REV 3.5; docs/dev/reviews/2026-11-21-r66-l3fix.md EMIT-3; D191 addendum 3; src/facts/facts.c `run_choice_rows` (was req.c `rb_top_back_displaces`)
    `(?<=qz)(?:a.|.a)`, instructions:u, 1 MiB x 5 searches: BASE's handoff on `a` (K 1) costs 85,622,145 on English text, where BACK's `qz` at -2 costs 14,170,871 (x6 win), but 39,964,842 vs 8,998,891 on qz-dense text (x4.4 loss). Choosing between them needs the subject's byte rates (pricing) or a sound re-entry at K < 0 ([L3-CONS-REENTRY]); no corpus pattern reaches the shape today.
  - [L3-RUN-CAP] STATE:not-started — a 33+-byte lookbehind keeps no consumed position in the 32-position run (D27 F1)
    filed: 2026-11-21 manager (lane l3wire; the blinded L3 witnesses' finding F1)
    status (2026-11-21): filed; a listing gap the spec allows, not a violation. Declared as limit `run-cap` (A35) in tests/lookaround/d27_l3/l3d27_limits.tsv
    trigger: L2's design, or a bench pattern reaching the shape (a lookbehind of 33+ bytes before a consumed run)
    refs: docs/dev/lanes/l3d27_report.md F1; tests/lookaround/d27_l3/; [L3-BACK-CLIP] (the sibling clip, consumed bytes dropped from the right)
    Under `--engine=vm`, `(?<=<36 bytes>)!` lists the lookbehind's last 32 bytes at K -32 without `!`; the default lists `4142..4a`@0 for `(?<=<40 bytes>)ABCDEFGHIJ`. The cap itself is general (a plain 40-byte literal lists its first 32).
  - [L3-MEET-WIDE] STATE:not-started — two lookbehinds combine where one has a wide class (D27 F2)
    filed: 2026-11-21 manager (lane l3wire; finding F2)
    status (2026-11-21): filed; a listing gap the spec allows. Limit `meet-wide` (A15)
    trigger: L2's design, or a bench pattern reaching the shape
    refs: docs/dev/lanes/l3d27_report.md F2; tests/lookaround/d27_l3/
    `(?<=.b)(?<=a.)cd` lists `626364`@-1 where the meet `ab` would give `61626364`@-2; two lookbehinds that agree byte for byte do meet. L1's recorded limit (a wide class in a body is dropped), reached through a meet.
  - [L3-NESTED-HEAD] STATE:not-started — a lookbehind nested at the start of a lookbehind body must not block the item (D27 F3)
    filed: 2026-11-21 manager (lane l3wire; finding F3)
    status (2026-11-21): filed; a listing gap the spec allows. Limit `nested-head` (A17)
    trigger: L2's design, or a bench pattern reaching the shape
    refs: docs/dev/lanes/l3d27_report.md F3; tests/lookaround/d27_l3/; docs/design/span_arms.md §10 U-nesteditem
    `(?<=(?<=x)ab)cd` lists `6364`@0 (not even the outer `ab` joins); nested at the END it joins (`(?<=a(?<=a))bc` gives `616263`@-1).
  - [L3-CLASS-ONE] STATE:not-started — a one-character class lookbehind before a single consumed byte joins (D27 F4)
    filed: 2026-11-21 manager (lane l3wire; finding F4)
    status (2026-11-21): filed; a listing gap the spec allows, possibly a deliberate weak-position choice the spec does not state. Limit `class-one` (A45)
    trigger: L2's design, or a bench pattern reaching the shape
    refs: docs/dev/lanes/l3d27_report.md F4; tests/lookaround/d27_l3/
    `(?<=a|b)c` and `(?<=[ab])c` list no run under vm; with two consumed bytes `(?<=[ab])cd` joins (`[6162]6364`@-1), and a one-BYTE lookbehind joins either way.
  - [REQ-CAND-STRUCT] STATE:not-started — the run candidate travels as one { run, lo, hi } record, not loose int pointers
    filed: 2026-11-20 manager (review 2026-11-20-r65-l3feat P, HOUSE-5; lane l3r65 wrote the row)
    status (2026-11-20): filed; maintenance only, no answer or speed change
    trigger: L2's AHEAD candidate adds its own consumed extent
    refs: docs/dev/reviews/2026-11-20-r65-l3feat.md P; src/facts/req.c TOP, src/facts/facts.c, src/facts/facts.h `pcrec_run_cons`
    The consumed extent `[lo, hi)` passes as `int *lo, *hi` through four layers (TOP's rows, `rb_top`, `pcrec_req_walk`, the record).
- [COVER-CAP] STATE:started — lift the cover route's 24-position cap (long exact literals and fixed shapes finish in the engine)
  filed: 2026-11-11 manager (lane paper), from the skipmeas measurement; set S3
  status (2026-11-19): stage 2 + the kit's span forms LANDED on main 77edff7ae (abi 109; full cloud suite green after triage covtri1119); the width default stays 32 (interim); owed: cover_cap.md §11.4 part B night timing (cover vs engine) to set it
  trigger: FIRED 2026-11-11 (D77, lane skipmeas): ~12 of 356 bench patterns still finish in the engine, 85-88% of instructions on l31/l40 (measurement body below)
  refs: [EARNED-SKIP] (measurement block); [REQ-LOOKAROUND] waits for set S4 ([EARNED-SKIP] and [MATCH-KNOWN] are PARKED, Frank 2026-11-11 evening); decisions D77
  Measurement (skipmeas): exact fixed patterns <= 24 positions skip the engine through the cover route (bench 78, corpus ~890). Still finish-bearing: long literals l31/l40, hex32/dig32/uuid, 4 lookaround, `$` tails. Stubbing the finish: lit-l31 match 30.0M -> 4.4M instructions:u, l40 28.6M -> 3.5M. Cause: the 24-position span cap.
  Set S3 (confirmed by Frank 2026-11-11 evening: the easier win). Next: design the lift (a longer span for the cover route, or a cap that scales with the pattern), answer-identity over the corpus, re-time the ~6 litrun cells; build go by Frank.
  The cover route skips the engine when a verified run is exact over the whole attempt; it is capped at 24 span positions, so longer exact patterns pay the engine finish for nothing. Lifting the cap is the first, smaller half of what [EARNED-SKIP] aimed at.
  - [COVER-DEPTHS] STATE:not-started — cover_conj[]: a `depths` column per conjunct, checked against the walk's record
    filed: 2026-11-15 manager (review 2026-11-15-r7-covcap-r4, standing questions, PLAN; lane covcap6 wrote the row)
    status (2026-11-15): filed; nothing built
    trigger: the next conjunct folded into the cover walk, or [MATCH-KNOWN]'s fraction case reading the rows at L
    refs: docs/design/kit_notes/cover_cap.md §3.1 (rev 4.1); docs/dev/reviews/2026-11-15-r7-covcap-r4.md FI-3; [ROWCONJ]
    The conjuncts folded into the walk each read a DEPTH RANGE (C9 depths 0..k, C10/C11 depth k, C12 depth 0) and nothing states which; rev 4 dropped C9's depth k by restructuring the walk (FI-3, an answer had it been built). One column (`all`, `k`, `0`, `walk`) in `cover_conj[]`, checked against the walk's single record, makes such a drop a red, not a review find.
  - [NFA-PROV-CONJ] STATE:not-started — one NFA-provenance conjunct kind (erased, island, marked) shared by the conjunct tables
    filed: 2026-11-15 manager (review 2026-11-15-r7-covcap-r4, standing questions, PLAN; lane covcap6 wrote the row)
    status (2026-11-15): filed; nothing built
    trigger: the decisions-why section of cover_cap.md §3.3 NOTED (R-14) is built, which would list the kind once
    refs: docs/design/kit_notes/cover_cap.md §3.1, §3.3; docs/dev/reviews/2026-11-15-r7-covcap-r4.md FI-6; [ROWCONJ]
    The NFA-provenance facts are read by more than one conjunct table separately: the cover's kept `erased`/`island` guards (rev 4.1) and lmwalk.c's own copy of `nfa->erased`; `split_conj[]` is the third table. One shared row kind, read by `cover_conj[]`, `lmwalk_conj[]` and `split_conj[]`, replaces the per-table copies.
  - [COVER-WIDTH-KIT] STATE:not-started — the cover width becomes the kit's per-layer take/decline; pcrec keeps hard ceilings only
    filed: 2026-11-21 manager, from Frank's width-owner answer (D202)
    status (2026-11-21): filed; no build go ("can be fixed assumption now"); today pcrec's limits.def row decides at 32
    trigger: the owner's build go, or [COVER-WIDTH-SIMD]'s measurement (a second layer's row makes one pcrec number wrong for one of them)
    refs: decisions D202, D198 add. 1, D157; docs/design/kit_notes/cover_cap.md §11.2
  - [ENGINE-COST-UNIT] STATE:not-started — pcrec states an engine cost unit to the kit (what the engine route would cost; inexact allowed)
    filed: 2026-11-21 manager, from Frank ("we need a cost unit that pcrec provides to kit for engine usage. Even if inexact"; D202)
    status (2026-11-21): filed; the kit may use a fixed assumption until it exists; pricing in general stays deferred (memory pcrec-pilot-is-pricing-baseline)
    trigger: [COVER-WIDTH-KIT]'s build, or the next kit decision that compares against the engine
    refs: decisions D202; docs/design/memfn/integration.md (the request seam)
    DISCUSSION (Frank 2026-11-21: "Maybe instructions per byte?"): manager's lean: yes as the unit (deterministic, portable across boxes, inexact accepted), per engine form and per regime (hit-dense, near-miss, miss-heavy), measured once and declared in a table; its home is a measurement set (measure_store/, D166), which already carries per-class values to libpcrec. Known blind spots: SIMD does more per instruction, and branch mispredicts and cache misses cost no instructions. Not yet a ruling.
  - [COVER-WIDTH-SIMD] STATE:not-started — the SIMD layer's cover-vs-engine reference timing; makes the width night actionable
    filed: 2026-11-21 manager, from Frank ("it needs simd for reference _eventually_ or it's not actionable"; D202)
    status (2026-11-21): filed; the block span's vector wrapper (R-47 U2+U2b) landed 2026-11-21 at abi 110; its SIMD-on form still waits on the bench runs ([BSPAN-ZEN1-C6])
    trigger: the block span's SIMD form delivered; rides its Zen 1 bench run ([BSPAN-ZEN1-C6]) on the targeted hardware
    refs: decisions D202, D201; docs/design/kit_notes/cover_cap.md §11.4
  - [COVER-NEARMISS-SKIP] STATE:not-started — the kit's near-miss skip for the long cover (O(n*k) on a dense near miss)
    filed: 2026-11-16 manager (review r32 (2026-11-16, round covs2code), PLAN; lane covs2fix wrote the row)
    status (2026-11-16): filed; nothing built
    trigger: cover_cap.md §11.4's timing, or the first caller of --window-search-width above 32
    refs: review r32 (2026-11-16, round covs2code) F2; docs/design/kit_notes/cover_cap.md §11.2 [R-45 reply]; docs/spec/tuning.md §2.56¶1
    NOTE (2026-11-21, Frank's idea, his words in part: "search for g at last plus min width ... it starts verify span back 32, sees the g and stops"): check the span's LAST position first, verify backward, and on a miss at p restart at p+1. Manager's simulation (docs/dev/cover_nearmiss/span_sim.py): agrees with brute force on every 16-byte text for k=3..5; on `[0-9a-f]{32}` over 31 hex + g repeated, 0.031 reads per byte vs 16.5 for restart-one-later and 1.0 for a forward skip; worst seen 1.12 reads per byte. The kit owns the method (D157).
    The long cover re-tests up to k-1 positions per byte on a subject dense with near misses ([0-9a-f]{1000}: ~211x the engine). "No fix in the first build" is ruled; the caller contract now states the cost. A kit request when the trigger fires; pcrec states facts only (D157).
  - [COVER-C15-CONJ] STATE:not-started — C15 reads the width alone: drop cc_fits' three kit-bound conjuncts
    filed: 2026-11-16 manager (review r32 (2026-11-16, round covs2code), PLAN; lane covs2fix wrote the row)
    status (2026-11-16): filed; nothing built
    trigger: the next change that re-reads the cover plant anchors (S1131, S3223, S3234, S3266) or touches cc_fits
    refs: review r32 (2026-11-16, round covs2code) F4; src/gen/known.c cc_fits; docs/design/kit_notes/cover_cap.md §11.1 B2
    k <= width <= PCREC_ANCHORED_MAX_STATES - 1 and the seam assertion imply the MF_WSPAN_POS/MF_WREACH/MF_MAX_FWD conjuncts at every legal build; one fact is spelled four times. Remove them (route-identical by derivation, 0 movers to prove), re-aim the plant anchors in the same change. Simplification benefit.
  - [COVER-PLANT-PIN] STATE:not-started — S3264/S3265: pin each combined plant's detection to its wrong answer
    filed: 2026-11-16 manager (review r32 (2026-11-16, round covs2code), PLAN; lane covs2fix wrote the row)
    status (2026-11-16): filed; nothing built
    trigger: the next edit to S3264/S3265 or to the cover proof-range cut they plant
    refs: review r32 (2026-11-16, round covs2code) F6; tests/mech/sabotages/S3264_cover_proof_range_cut_at_33.sh, S3265_cover_proof_range_cut_to_k1.sh
    Each row plants a cut plus a statement change; the second alone declines C14 and reddens the same answer rows through REACH, so the rows would stay DETECTED if the cut stopped cutting. Pin the detection (a planted-tree REACH expecting REACH-COVER, or an expected FAIL text), or add single-plant control rows.
  - [SAB-REFUSE-TEXT] STATE:not-started — BUILD-REFUSED sabotage rows: the matrix checks the refusal text, not any failed build
    filed: 2026-11-16 manager (review r32 (2026-11-16, round covs2code), PLAN; lane covs2fix wrote the row)
    status (2026-11-16): filed; nothing built
    trigger: the next BUILD-REFUSED row filed, or the next edit to run_sabotage_matrix.sh's build scoring
    refs: review r32 (2026-11-16, round covs2code) F7; tests/mech/run_sabotage_matrix.sh; S3261, S3262
    run_sabotage_matrix.sh scores any failing build of a SAB_EXPECT=BUILD-REFUSED row DETECTED and never reads build.log; S3261/S3262 claim "exactly its own assertion". An optional SAB_REFUSE_TEXT the matrix greps in build.log, general to every BUILD-REFUSED row.
  - [COVER-S1418-REACH] STATE:not-started — S1418: a REACH under the window-search-denied arm and its losing subjects in an answer check
    filed: 2026-11-16 manager (review r32 (2026-11-16, round covs2code), PLAN; lane covs2fix wrote the row)
    status (2026-11-16): filed; nothing built
    trigger: the next edit to S1418 or to the offset-skip arm's flags
    refs: review r32 (2026-11-16, round covs2code) F8; tests/mech/sabotages/S1418_reseed_f0_stated_as_k0.sh
    The re-anchored row's witnesses are covers at the default (clean and planted artifacts byte-identical); its detection is a form-dependent text grep. Under --memfn=no-window-search the plant loses matches on subjects no test holds (".1234Z ab.1234Z" at 0: none vs 9:15). Add a SAB_REACH under the arm's flags and those subjects to an answer check.
  - [COVER-AXES-REACH] STATE:not-started — the axes width arm: count that its compiles take the cover
    filed: 2026-11-16 manager (review r32 (2026-11-16, round covs2code), PLAN; lane covs2fix wrote the row)
    status (2026-11-16): filed; nothing built
    trigger: the next axes run on main after the stage-2 landing
    refs: review r32 (2026-11-16, round covs2code) F13; tests/axes/run_axes.sh (the [COVER-CAP] stage 2 B7 block); docs/design/kit_notes/cover_cap.md §6
    SUSPECTED: nothing counts that the batched width arm's compiles move RX_DFA_SCAN to cover, so a dropped option would be answer-identical by vacuity. Count the movers on the next run and floor them at cover_cap.md §6's mover count.
  - [COVER-ANSWERS-SYNC] STATE:not-started — kitproof: check cases.tsv answer rows against answers.tsv
    filed: 2026-11-16 manager (review r32 (2026-11-16, round covs2code), PLAN; lane covs2fix wrote the row)
    status (2026-11-16): filed; nothing built
    trigger: the next edit to tests/kitproof/answers.tsv or its generator (gen_answers.sh)
    refs: review r32 (2026-11-16, round covs2code) F22; tests/kitproof/run_cover.sh, cases.tsv, answers.tsv
    run_cover.sh reads answers.tsv only; cases.tsv's answer rows (140, in sync today) are unchecked. Compare the FLAGS/PATTERN/SUBJECT triples in run_cover.sh; no libpcre2 needed.
  - [COVER-SIZE-LADDER] STATE:not-started — a legal --window-search-width fails at the code-size cap; no ladder rung drops the cover
    filed: 2026-11-16 manager (lane read3file; finding r27 READ-3, reproduced by lane covs2c)
    status (2026-11-19): sentence corrected (R1); premise holds only under a lowered -D cap; trigger: a builder reports a lowered cap, or a cover grows past the shipped cap
    trigger: must be DECIDED before the [COVER-CAP] stage-2 joint landing (it exists only on lane/covs2b, not on main)
    refs: docs/dev/lanes/covs2c_report.md (LEFT OPEN, r27 READ-3) and covs2b_report.md (LEFT OPEN), both on lane/covs2b; docs/spec/limits.md section 3.12 para 4 (stage-2 branch only) and section 8.4; src/core/compile.c fit_rungs[]
    Manager's lean (not a ruling): a drop-cover rung in the size ladder, as its own small unit with a design critic round.
    Finding: `build/pcrec --features all -p rx --window-search-width=4095 -o X.c --pattern '[0-9a-f]{4095}'` exits 1 with "pattern too large: 612696 bytes of emitted code (limit 500000)". The cover's code grows with k: at width 4095 `[0-9a-f]{k}` fits up to k = 3,328 and fails from k = 3,329 (500,093 bytes); `a{4095}` (a literal cover) fits; at `--window-search-width=4094` the same pattern declines the cover and the engine route fits (rc 0, RX_DFA_SCAN "unanchored", RX_ENGINE_SEL "selected"); `--max-emit-code-bytes=700000` ships the 4095 cover (612,708 bytes). `fit_rungs[]` has no row that declines the cover, so the ladder reaches `refuse`. limits.md section 3.12 para 4 (stage-2 branch only) promises the engine "through the size-cap ladder (section 8.4), stamped size-cap-retry", but section 8.4's table has no such rung: the spec contradicts itself as well as the code.
    Options (covs2c report): (a) a `drop-cover` ladder row: a new FitAct, an `applies` on "this artifact's scan is the cover", a Ctx bit `cc_fits` reads (like end_mark_dropped), its fit_seq_legal pairs, a facts `why` for the decline, the section 8.4 table row ("all ten" becomes eleven) and its order (a cost claim nothing has measured: suspect constant), plus the rung-table readers (pcrec_fit_table_row's dump, S237/S238/S420-shaped rows) and a witness row; general, moves no default byte, but touches the ladder, a dump and two spec sections. (b) Decline the cover in C15 when its code would pass the cap: needs a size estimate that does not exist. (c) Change section 3.12 para 4 to today's behaviour (a width whose cover passes the cap fails the compile; raise --max-emit-code-bytes): a contract change for the manager/owner. The lane's leaning: (a), as a small unit after the landing.
- [LINT-FRAME] STATE:ready — `make lint` COMPILER STACK-FRAME CEILING PER CALL-GRAPH CYCLE
  filed: 2026-10-22 manager (lane dd10fix report section 4 item 1)
  status (2026-11-20): TRIGGER FIRED: K146 is the recursion regression it names (review r62 UNLOCK-1: no single dropped mark made any DEPTH_FAMILIES row die; 11 of 21 plants moved nothing). Nothing built.
  ready: the VCG/SCC frame-ceiling check as a `make lint` row; before it landed: K146 (adea38104), K147 (0016d430f) and K152 (f9b1b21eb); priority over not-started work when the close-out freeze lifts (Frank 2026-11-10)
  refs: docs/dev/lanes/dd10fix_report.md; [DD-10] in plan_completed.md; coding_guide section 2.4; known_issues K152 ([K152-NFA-DEPTH]: the NFA builder's depth, the next family member it must see; LANDED f9b1b21eb 2026-11-21, trigger fired)
  Note (review r67 F7 + F10, 2026-11-21): a partial undo of K152 is invisible to every check (each piece alone, marks dropped or nfa_rep alone inlined, leaves the deepest DEPTH_FAMILIES row 7.6% under the budget, and run_compile_stack.sh reads the budget, not headroom): the frame census this row charters (`-fstack-usage` per recursive dispatcher; compile_ast 384 to 32 B is measurable directly) makes a partial undo visible; trigger = this row's own. Sibling listed, no witness: src/gen/emit_vm.c `vm_rev_emit` has the same inlined kind-switch shape (288 B frame, vm_revdet_rep 720 B; `x(?<=(?:a ... b ...))y` peaks at 66,960 B at depth 100, depth 250 is refused by the group-depth limit); trigger to mark it = a DEPTH_FAMILIES row through a lookbehind body over 70% of the budget, or a raise of PCREC_MAX_GROUP_DEPTH.
  Note (review r64 F13, 2026-11-20): the mech coverage of K147's explicit stack has one unwitnessed decision point, gk_build's CAT update order (plant V3i was silent on 8 probes, 0 emitted-byte movers): find a witness first, then a row; the rest (the depth-- leak, ss_walk's ALT over-approximation, an out-of-range member, stack growth caught only by test-stackdepth) are answer-silent by construction and NOTED. An "explicit stack, no cycle" category belongs here once [ARENA-REGROW] lands.
  Charter: parse `-fcallgraph-info=su` (VCG) output into SCCs, a frame threshold per cycle member and an allowlist, as a `make lint` row.
- [ENG-TDFA] STATE:started — tagged DFA: carry match-position tags in DFA states
  filed: 2026-10-09 Frank
  status (2026-12-31): U4d-iv (the split is the default; `-fno-vm-free-search` denies it) LANDED a338a8632, cleared by D257 with one TEMPORARY row, `narrow-place` in `cover_conj[]` and `lmwalk_conj[]` (capu4d7_report.md); trigger to delete it: the kit's R-69 lands
  next: MOVING GROUPS (tag_design.md, D247): T1 (a86c1daa7), T2 (cf579b32d, `--engine=dfa` only) LANDED; T3, T4: no go (bounds, then a timing night). U1-U4d-iii LANDED (the split, dark: 7c6420a52). U4d-iv LANDED; repair 2 after
  U4 CARRIES (review r233, 2026-12-14; trigger: U4 design/build go): (F2) the census gate that enforces "every DFA success site writes group 0 through the one success writer": a one-line check that the `[0][0] = (ptrdiff_t)` spelling occurs in the src/gen/ DFA emitters only inside `emit_group0`, red on S1135's hand-write shape; U4 adds the per-group capture write, the point where a bypass first becomes an answer bug. (F10) the tag-table fill names emit_compound.c's part-group UNSET fill (a fifth fill spelling outside the writer): fold it into the writer, or state why not.
  U4 CARRIES (lane tdfau3 R-1/R-2 and review r240, 2026-12-15; trigger: U4 design/build go): U4 owns the composition listing gap (lane tdfau3 R-2, 2026-12-15): --emit-facts cannot list a .rxt composition, so the delivered/zerocall LISTING witnesses wait for a listing surface U4 adds (a NEW surface, CLI + facts_listing.md hunk, not in U4's M-L sizing: fixcap_design.md section 12); until then U3's sabotage rows (9) S4552, (10)'s pruning-walk clause S4553 and the `pcrec_live_arm` DELIVERS arm S4554 are caught by [facts-groups] (c)'s ROUTES (review r240 F3), and (10)'s `deliver_from` clause, which moves no route, is U4's with that surface. U4 adds the `no-group-offsets` lever row (lane tdfau3 R-1: a lever with no reader is a dead row; U4's row 1 is its first reader).
  PLAN (review r240, 2026-12-15): (F10; trigger: the `callout` reason narrowed, or conditions implemented) src/facts/groups.c hand-spells two kind-row columns: `go_width` gives every A_CALLOUT width 0 while `pcrec_ast_row` gives a `consume` callout TEXT ANY, and `go_note`'s A_BREF arm reads `u.bref.refs`, not the row's `.reads`; masked today (any callout makes every group `tracked(callout)`), a wrong FIXED offset once a trigger lands; fix: the leaf arms read `pcrec_ast_row(a)`. (F11; folded into the r228 S10 register row, its trigger unchanged, or a third encoding) `go_cp_bytes` tests `e->id != PCREC_ENC_UTF8`, an encoding conditional inside a fact derivation (src/CLAUDE.md), loud for a third encoding; fix: one per-node width primitive with a UNIT column.
  Two uses, designed together. (1) START tags recover a match's start inside the forward scan with no reverse pass. This is the general form of [START-LANDING]'s landing: the DFA DOES restart at each position, but a restart folded into a transition never passes back through idle, so the scan cannot see it. Tags make every restart visible. Tags also handle the case where one minimized state merges an old live attempt with a fresh restart (`xa|a`, start_landing.md §2.3: a state-keyed landing gives 55,152 wrong answers). It subsumes the filed [START-LANDING-EXC] ("die-together", ≤0.58 ms of bench weight, start_landing.md §2.8). (2) CAPTURE tags give submatch extraction in the DFA, so capture-bearing patterns need not route to the VM. Frank: "once we do, we might also look at 'tagging' states that clearly show a capture group and thats a bigger fish".
  Literature lead: re2c's TDFA (Trofimovich), already named on [ENG-DIRECT] as the road to captures in direct-coded DFAs. Opens only on Frank's word. First step when opened: a study (the survey by measurement, OPT-A's rule) of the populations the capture half would move off the VM, against PCRE2 leftmost-first priority semantics (TDFA literature is mostly POSIX/leftmost-longest).
  Long form: docs/design/plan_row_bodies/ENG-TDFA.md (the capspike note; what r413 asks before step T4 of tag_design.md).
- [FLIP-LOSSES] STATE:started — recover the two speed losses the lookaround default flip took vs the VM program
  filed: 2026-12-15 manager (owner "flip-losses: agree", 2026-12-15; bench O-128 / inbox I-190)
  status (2026-12-21): unit 4 ((b)1) landing (lane/u4merge, abi 117, r258 fixed); its `(?<=é)x` utf8 loss is PERMANENT (D212 add. 6, cure = the user's --analysis); timing V2 2026-12-22, only the accepted loss (reach-dense about 4 % slower on dense text, inside the 4.4 % limit); owed: the cloud full suite
  trigger: STARTED 2026-12-15 as the OPTIMIZATION lane (owner: "run the optimization lanes like flip losses in their own lane as normal three lane dev"); step 1 = fail-fast census (D191 add. 1), lane fliploss1
  refs: pcrec-bench outbox O-128 (b159win), inbox I-190; docs/dev/reviews/2026-12-13-r232-u3flip.md; [CHECKERS]; tuning.md 2.57
  ruling: owner 2026-12-15 "flip-recovery-bar: confirm but discuss the narrowing when or if it occurs first": D186's per-regime bar governs (b) and (E); a regime that loses is DISCUSSED with the owner before any narrowing of a mechanism's condition
  ruling: owner 2026-12-15 "flip-verify-home: agree with lean": (b) is built NOW as a [FLIP-LOSSES] FILTER unit (reject only: no proof, no search-is-over, no verify request); the proof half stays [MATCH-KNOWN]'s, parked (D161 add. 16 home kept for it)
  ruling: owner 2026-12-15 "flip-flag-budget: agree with lean. In particular we should do the flag cleanup next session": no public bit at design time; a mechanism still slower after the discussion waits for [FLAG-DEMOTE] first
  NOTE: (1) single-byte skip lost: a DFA-hosted lookaround whose begin set is two bytes ({a,c}) runs a table loop where the VM program used memchr (x1.5-x3.1, `run-nlb-ab-cd4`, class 3 widened); (2) early reject lost: the VM program rejected at an early byte in O(1), the hosted DFA walks the rest (x1.09, `reach-dense`, a 4th class). Scalar first (D210). Deny `-fno-long-lookaround-dfa` restores both today.
  ruling: owner 2026-12-15 "flip-build-go" (D212 add. 1): census now on today's population; a STOP is revisited with predicate-shaped patterns (the predicate manager's review + the drafts' worked examples) before it stands; [CHECKERS] toward intersection (and perhaps conditions) comes before further optimization work
- [UTF8-RATE] STATE:started — a UTF-8 byte-rate table for `-e utf8` (lead bytes carry their block's mass), census first
  filed: 2026-12-13 owner (D206 add. 5: "we file the utf fix as an item concerning the need for utf tables with the census"), from K189 (`(?<=é)x` scans 0xC3, x4.1)
  status (2026-12-15): u8rules + u8ana (lane/u8ana caee63ea7): over all 331 Unicode blocks, bad (a shared lead byte scanned) today 331, repertoire 161, lead-byte rule 16 at 2/10% and 0 at 30%, + pattern rule 0; owner chose the FIXED table at 30%
  next: the bench's six-table run of 12-17 is READ (2026-12-21, dev_journal): lead-byte mass pays, the order among continuation bytes loses; lane looklocdes2 measures one flat continuation rate, then the owner picks (question table-order); designed with [LOOK-LOCATE] (D212 add. 5)
  refs: K189; docs/dev/lanes/u3untri_report.md; K105; D157; [CHECKERS]
  ruling: owner 2026-12-15 (after u8rules partial): "Let's be careful we aren't basing that on what we happen to be currently testing. It should be based on all utf, whatever that means": the analysis checks every Unicode block/script with generated witnesses, per-block results
  ruling: owner 2026-12-15 utf8-weighting: not a bug but missing/bad data; the bench stays generic (accept some losses; users can analyze their own text, --analysis); structure goes to the kit only through the frequency table (no new interface); "We have the pattern, can we just use that to fudge the generic table? Use one of the optimization flags you freed up to turn it off but based on the pattern, fudge structural bytes"; "Go" (internal key first; a public deny bit if it ships as default)
  ruling: owner 2026-12-15 utf8-table-form: "fixed table 30%. Since its almost a config change, perhaps we get bench to run the utf with a variety of fixed utf freq tables. I'm curious if there are unintended changes" (the pattern rule is not built)
- [UTF8-LANG-TABLES] STATE:started — built-in byte-rate tables per language or script, chosen by name (`--analysis`)
  filed: 2026-12-21 owner ("if someone is using chinese, they need a different freq table. i believe it is an item to create special tables like that"); no earlier row was found
  status (2026-12-22): lane langtext2 delivered at fd91b8a7f (r276 answered), no sentence text stored (D215 add. 3). Built in: korean, russian, greek, tamil, thai, czech, and persian (D223); spanish, german, burmese stay out for now. Lands after TABLE
  trigger: the [UTF8-RATE] default has landed (it sets what a language table must beat) and the owner's word
  refs: [UTF8-RATE]; [BENCH-WITHDATA]; docs/spec/findings.md §6; docs/design/findings/design.md
  Settle first: which languages; text sources with a license that allows counts (Unicode's own data gives characters, not how often they are used); held-out text per language to judge each table; the default stays general.

- [CLASS-RUN-SKIP] STATE:started — one stay-set skip for every walker, a kit site (R-54)
  filed: 2026-12-15 manager (owner "negspan-design: let's start kit on spans. Write it up and I'll start kit to take it on"; generalisation agreed in discussion)
  status (2026-12-15): kit request R-54 filed (memfn/docs/requests.md); pcrec half not started
  next: pcrec half per D211 = the STAY set once per eligible state, the kit's per-state skip-or-step verdict via `mf_ask` (192 rule to the kit; `pick_skip_states` keeps eligibility, order, the 4 cap), RM-5 before the delegation; fail-fast census of run lengths per consumer (= [FLIP-LOSSES] C-E1)
  refs: R-54, R-53 (composed, k=1); [FLIP-LOSSES] (E) first consumer; instances [OPT-NEG], [OPT-3-RUNEND] (a), [PRIME-SPAN]; lossread_report.md C4; D231 (the owner's `(?<=x)q[^;]*;`: 7 instructions a byte today); D146/D157/D186/D210
  ruling: owner 2026-12-15 `flip-recovery-bar` applies: a losing regime is discussed with the owner before the condition narrows
- [SUBSET-WIDE] STATE:started — subset construction make_state grows n^1.7 on wide literal alternations
  filed: 2026-12-01 manager, from lane mincensus ([DFA-MIN-FAST] step 1; Frank 2026-11-13 "look at other long compiles as well")
  status (2026-12-22): BUILT on lane/subsetwide with K193: each distinct pre-set is closed once; 512 words 10.8 to 5.3 G instructions, 1,024 words 30.1 to 11.0 G; what is left there is [FACTS-POSMASS]. K200's charge on work was built and removed (review r289)
  next: landing, then close. Kept from r289 for the next change here: CHECKS-3 (trace prints the step memo's asked, hits, kept), CHECKS-6 (`clo_walk` counts at one exit), COMPLEXITY-3 (auto repeats a refused DFA build on retry), BUDGET-5 (refusal wording, next abi event)
  refs: docs/dev/lanes/subsetwide2_report.md; docs/dev/lanes/subsetwide_report.md; docs/dev/reviews/2026-12-22-r289-subsetwide-code.md; docs/dev/lanes/mincensus_report.md PROPOSED ROWS; [DFA-MIN-FAST] (closed parent, plan_completed.md)

## Candidates ([OPTLOOP])
- [SCAN-MEMORY] STATE:not-started — a scan remembers what it found, so no later scan reads the same text again
  filed: 2026-12-23 Frank ("Park the memory idea for later under the opt loop item. I do want to pursue it at some point"), D228
  status (2026-12-23): not started, parked. Tried by hand: no different answer; the log pattern 11,164 M to 196 M instructions at 64 KiB; 6 to 8 % more on ordinary text.
  trigger: the owner takes it up, or an [OPTLOOP] round selects it. First question then: does a better counted gap (`.{0,200}?`) remove the need on the realistic pattern?
  refs: D228; docs/design/search_reread.md; known_issues K195 K201 K202
- [FH-INTRIN] STATE:not-started — mf_form_hash alpha-renames _mm* intrinsics, so a SIMD form change can leave its hash unchanged
  filed: 2026-11-22 main (kit review r79 F15; block_span.md §8 "[U5, r79 F15] PLAN, not built")
  status (2026-11-22): filed; nothing built. cmpeq->cmpgt or loadu->load hashes the same. Fix: keep intrinsic families in kept[]; cost: every stored hash goes stale (a re-measure event)
  trigger: the next formhash shape touch, or any card verdict that rests on a SIMD-form hash
  refs: docs/design/memfn/block_span.md §8; kit review r79 (F15); [BSPAN-CLANG-DIFF]
- [B152-REGR] STATE:not-started — three bench-measured slowdowns since 11-02, each tied to one landed change (bench b152, O-122)
  filed: 2026-11-24 manager, from lane b152attr (objdump attribution over cb32eda28..d6c5e71a5)
  status (2026-11-24): grp-cap/grp-named/grp-named-quote/qnt-poss-plus/rec-fwd +13-17% (null +4-7%): only 51481d1b3 (S1 min-width guard + attempt bound). cls-range +18.6%, slack-webhook +15.3%: 9cecc3caa (rx_reqrun prefilter). dig-exact-8: no code change (bench/box)
  next: ONE bounded pass per change (memory one-pass-loss-chasing): a decline-predicate survey for the S1 guard and the reqrun prefilter on these shapes, then accept or file the predicate; dig-exact-8 goes back to the bench as a non-program mover
  refs: docs/dev/lanes/b152attr_report.md "Regression attribution"; pcrec-bench O-122; [RUN-POS-SET]; [B152-REGR-DIG] (none: bench side)
- [LANDWALK-SHARE] STATE:not-started — the walk's verify machine reuses the anchored machine's tables instead of a second copy
  filed: 2026-11-24 lane b152attr2
  status (2026-11-24): b152 username-password-pair nocaps: walk +44,304 B, of which 36,281 B (82%) are lmverify tables byte-identical to rx_anchored's; 4,767 B reverse tables; 3,256 B code
  trigger: a measured size or compile-cost mover; size-cap refusals of landmark-walk artifacts in [LANDWALK-CENSUS]
  refs: docs/dev/lanes/b152attr_report.md "Landmark walk size"; docs/spec/tuning.md §2.54¶1/¶5; docs/spec/limits.md §8.4; [LANDWALK-CENSUS]; abi event + identity re-pin when built (D76/D94)
- [LOCATE-CHARSTEP-ROW] STATE:not-started — `char-step` is a locate choice the axes listing never shows (cand_rows[] entry lacks .list/.desc)
  filed: 2026-11-24 manager, from lane b152attr (bench prep question, O-122)
  status (2026-11-24): omission confirmed (lane b152attr); no test covers RX_DFA_SCAN values; draft row in the report; not built
  next: a small lane lists char-step on the locate axis (order 1, the others 2..5), re-pins registry expectations and registry.md §6 by grep, and adds a check that every RX_DFA_SCAN value is a row or a named non-choice (empty, attempt)
  refs: docs/dev/lanes/b152attr_report.md "char-step locate row"; src/gen/emit_dfa.c cand_rows[]; src/dump/axes_dump.c; tests/registry/axes_registry_check.sh; docs/spec/registry.md §6
- [WATCHDOG-CPU-CLOCK] STATE:not-started — the growth CPU bound is sampled by a bash /proc poller that costs about 45% of a core per run
  filed: 2026-11-23 grow9fix, from review r89 CPU-7 / CPU-4 (docs/dev/reviews/2026-11-23-r89-grow9code.md)
  status (2026-11-23): filed; nothing built. watchdog -i 0.1 on `sleep 5` burned 1.29 s user + 0.95 s sys, nproc/2 runs at once; the CPU it reports for a gcc build is a peak sampled sum (true tree CPU 0.66 s vs 0.58 s read)
  trigger: the first REPORT line a -j 1 re-run does not reproduce, or the next growth shard re-fold
  refs: scripts/watchdog; tests/growth/growth_driver.c (ITIMER_PROF arm_bound); tests/lib/gen_timeout.sh (RLIMIT_CPU); [GROWTH-SWEEP]; r89 standing question: verdict-deciding bounds use an exact clock, watchdog stays for RSS and wall
- [GROWTH-AXES] STATE:not-started — the per-doubling report stops below the limit n and lacks several growth families
  filed: 2026-11-23 grow9fix, from review r89 TIER-4 (design half; the doc half is landed)
  status (2026-11-23): filed; nothing built. Axes double 500 up to the largest point under the limit n, so 65535/131069 are never points; five red-capped axes stop at 4000 where every point is under 0.25 s CPU and can never REPORT. Absent: memory cells, depth_families depths, cnt01/lazy/opt quantifiers, second/sole rows
  trigger: the first growth bug found outside the measured axes (the K160 class lives in alternation width), or the next growth-runner (tests/growth) axis review
  refs: tests/growth/run_growth.py doubling_axes; known_issues K160, K161, K162; [GROWTH-SWEEP]; add the limit n as the last point (a non-doubling step, ratio normalised by log2 of the size ratio)
- [EARLY-REFUSE-CHECKS] STATE:not-started — checks the early size refusal still lacks (rest of review r274 F14)
  filed: 2026-12-21 lane earlyrefuse2, from review r274 (docs/dev/reviews/2026-12-21-r274-earlyref.md F14)
  status (2026-12-21): filed; the cheap half is built (memory caps on two accepted alternations, the lower bound held on every corpus pattern). Four left, below
  trigger: a change to the call graph's storage, to the 3x stop (`size_stop_bound`), or to the inlining budget's drop order; else the next work on K196
  refs: review r274 CHECKS-4, CHECKS-6 items 2 and 6; src/opt/callgraph.c; src/core/compile.c; K196
  (1) No cell goes red if a targets-by-targets table comes back in the call graph. (2) The 3x margin is pinned from below only (run_fallback_table.sh seq-trialref has an attempt at 2.8x); a larger one moves memory and time and no check. (3) No witness has two equal contributors at the inlining budget's edge, so the tie rule (descending target number) is unchecked. (4) Four retry rows were never reached after an early stop (decline-product, drop-compound, drop-end-mark, drop-landmark-walk; 0 in 12,000 generated patterns): for them only the reading in docs/dev/lanes/earlyrefuse2_report.md says that a stopped attempt is safe; a witness for each is wanted.
- [FIT-RUNG-ORDER] STATE:not-started — the size ladder drops the run handoff before the islands even when the artifact would fit with it
  filed: 2026-11-13 manager (finding of lane s2tri on the S2 landing; test-island N=300/340, RETRY)
  status (2026-11-13): filed, unscheduled; speed cost only, under the size cap (answers unchanged); measured instance: the island-free artifact WITH the handoff is 412,797 B and fits, yet the handoff is dropped
  next: when scheduled: census the fit_rungs[] firings since S2 (which patterns lose a handoff they could keep); decide the order or a re-add step after drop-islands; measure
  WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): wild-datetime-datefinder-alternation: the hybrid prefilter is 1,094,976 B against the 1,000,000 cap (9.5% over, `RX_VM_PREFILTER_WHY "size cap retry, hybrid 1094976 > 1000000"`), so the size ladder drops it and the VM tries ~990 branches serially (rust x9.96, jit x2.2). Suggestion 4 option (a): make the hybrid fit or drop the prefilter last; changes a documented limit (limits section 8.5 para 4) so a spec hunk (D80); only if the owner treats the 1 MB default as movable. tailcomp measured pcrec's own nocaps DFA arm at x0.36 of rust there. Not scheduled. docs/dev/lanes/lossread_report.md.
- [KEYMAP-JOIN] STATE:not-started — three private address maps become uses of `PcrecKeyMap`
  filed: 2026-12-23 main, from review r308 F13
  status (2026-12-23): `GoMemo` (src/facts/groups.c), `LcMemo` (src/facts/landctx.c) and `RnPosTab` (src/facts/req.c) are older copies of src/core/keymap.c; none is slow. `PcrecNames` is declared in core and defined in src/parse
  next: join each when its file is next changed, and move `PcrecNames` beside the key map; answer-identical
  refs: docs/dev/reviews/2026-12-23-r308-slowwalks-code.md; K220
- [POSS-PASS-TAILS] STATE:not-started — the possessify pass: two unseen errors, its step counter, one factor, one special case
  filed: 2026-12-23 main, from review r302 (F5 the last two, F6, F7's code half, F10)
  status (2026-12-23): nothing answers wrongly. (1) two one-line errors go unseen; (2) hash probes are not charged, and a lost charge leaves section 1h green; (3) each quantifier reads gates x end positions; (4) the "no gate in it" shortcut (`PCont.flat`, `first`, `Pss.gates`) repeats the node's summary
  next: with the next change of substance to src/opt/possessify.c (not K216's or r308's fixes, ruled out there). (4) first, it deletes code: 0 of 6,631 patterns moved without it, at +0.2 to 0.3 % on two nests; (3) by valuing the gates against the union of the end classes; then witnesses for (1) and (2)
  refs: docs/dev/reviews/2026-12-22-r302-possquadfix-code.md; K206; [POSS-CTX-TABLE]
- [ALTNF-SAMEPTR] STATE:not-started — no test sees a duplicate of a widened class folded instead of dropped
  filed: 2026-12-23 main, from review r303 FOLD-4 (its other half has its witness since lane stackfix)
  status (2026-12-23): planted, the error moves 2 of 2,500 random alternations, in bytes only; lane stackfix found no short witness
  next: shrink one of the two moving lists of the r303 generator into tests/altcls/altnf_rules.rxt with a sabotage row, when src/opt/altnf.c is next changed; drop the row if the comparison in `anf_same_at` goes away
  refs: docs/dev/reviews/2026-12-22-r303-classfold-code.md; K211
- [ALTNF-PASS-COUNT] STATE:not-started — no count of the branches a factoring pass reads and copies
  filed: 2026-12-29 main, from review r417 A2, B1 and lane suitefix
  status (2026-12-29): S4815 and S4816 are seen by a CPU stop alone (3.2 and 1.4 times over it here; `drag` also sees S4816), and two smaller faults of the same kind (a level copies the class records, a level hashes every class) pass every line
  next: with the next change to src/opt/altnf.c: a trace record that only the factoring rules write (branches and class records read, copied and hashed), its bound from the pattern; then ALTNF_CPU is a runaway stop and nothing else
  refs: docs/dev/reviews/2026-12-29-r417-suitefix.md; K197
- [N2-FLOOR-DRIFT] STATE:not-started — three kit row floors stand above what the full census counts on main
  filed: 2026-12-23 main, from the full N2 census of a10e87d3b (KEEP's base)
  status (2026-12-23): `arms ofsskip` chosen 46,684 against floor 50,493; `arms pf_memchr_bounded` 15,798 against 25,484; `fn vrun-w32` 0 against 70. The first two floors date from 2026-10-07 (4e081f782); the census is opt-in, so nothing went red. Four stale `reason` cells (PD, fn-every-pos, PC1, PC2) go with it
  next: name the landing that moved each count (candidates: the SIMD default of D210, the routed finder rows) by a one-arm census at each, then re-pin with the reason, or fix the loss if no ruled change explains it; due at the next landing that needs a green full census (PAIR, SPAN or TABLE)
  refs: tests/memfn/row_floors.tsv; D210; [SP1E-HORS-FLOOR]
- [FLOORS-REMEASURE] STATE:not-started — re-measure the run-verify-wide floors and pin the corpus-only floors from a measure
  filed: 2026-11-15 manager (review 2026-11-15-r3-fixposts2 CHECKS-4, PLAN half; FLOORS-2 of 2026-11-15-r1-posts2 rides with it)
  status (2026-11-15): filed, unscheduled; the corpus-only floors (FLOORS-3) bound exactly as loosely as before (old 15 == new 11 on the corpus); the run-verify-wide floors (58/117/99/181) were measured before rule (1) went ON
  next: when a box job is cheap: `memfn_arm.py --measure` with the cloud suite already owed on 65551ae98; pin the corpus-only floors from the recorded counts (12/13, pad 10/12) if the corpus has not moved, else from the measure; re-check the run-verify-wide floors for movers rule (1) added
  refs: docs/dev/reviews/2026-11-15-r3-fixposts2.md (CHECKS-4); docs/dev/reviews/2026-11-15-r1-posts2.md (FLOORS-2, FLOORS-4); [RULE1-ROUTE]
- [RULE1-ROUTE] STATE:not-started — measure the route change rule (1) alt_union made (S2 leftover; speed unmeasured)
  filed: 2026-11-15 manager (2026-11-15 audit; mech row S486 UNREACHED on cloud suite 2275777e0)
  status (2026-11-15): filed, unscheduled; rule (1) alt_union (13f46ea50, abi 107) moved `\b((?:A3T[A-Z0-9]|AKIA|AGPA)[A-Z0-9]{16})\b`: RX_DFA_PREFILTER first-memchr-bounded -> handoff, RX_REQ_WHY dominated -> emitted, RX_REQ_HANDOFF none -> 0, RX_MEMFN_LIBC memchr -> memchr,memcmp; no answer changed; speed UNMEASURED
  next: count how many corpus/bench patterns moved the same way (stamp sweep abi 106 vs 107), then time before/after in a night window, one variable
  refs: docs/dev/reviews/2026-11-15-r3-fixposts2.md; [RUN-POS-SET]; [FLOORS-REMEASURE]
- [PREFLIGHT] STATE:not-started — fast checks on what a change touches, run BEFORE queuing heavy runs
  filed: 2026-11-14 Frank ("File it but I don't want to invest more than we save: let's spend hours not days and strive for tweaks or general fixes ie cost related to benefit")
  status (2026-11-14): filed, after S2 close; budget hours not days; reuse checks on the diff. Catchable reds today: duplicated arm floor, --emit-pins ignored under --arms, rxt keyword COLLISION, verify_rxt hang (K145), VRUN_U8 vocabulary; execution-only: S686 no-op plant
  next: cheapest first: one source per floor; tools refuse ignored flags; rxt + vocabulary checks on changed files; mechrows on edited files; review test-code diffs too (Frank); lever-name grep (G7 fence: a comment spelling a test-only lever flag trips it)
  refs: lane/s2land s2tri_report.md (test-island row); docs/spec/limits.md §8.4¶2b; [RUN-POS-SET] (set runs add handoff/verify bytes)
- [GROUP-DEMAND] STATE:not-started — per-group capture demand: a group the caller never reads is a label `(?<:name>...)`, not a capture
  filed: 2026-12-10 Frank ("group-demand: yes"; D208)
  status (2026-12-10): ruled, not scheduled; `--no-captures` already strips every group no backreference or call names (br_strip_caps); this makes it per group and adds the label spelling (a PCRE2 compile error today, so an extension)
  next: when the predicate front end needs labels or a measured caller does (D77): design the per-group input (syntax + whether an option joins [IFACE-PUSH]), then build
  refs: D208; [BACKREF-FINITE]; [BREF-SPAN]; [IFACE-PUSH]; docs/dev/pred/building_blocks.md (label-tags-runtime, pcre-literal-parse)
- [CHAR-DFA] STATE:not-started — DESIGN: a DFA that steps by kind of character, each state as code
  filed: 2026-12-25 Frank: "character-step-design: yes." (D235)
  status (2026-12-25): DESIGN GO, queued; no build go
  next: an architecture note, once the shared predicate blocks and [CHOICE-TIES]'s plan are through; the step table and the skip loop (4 cells at 3 times) first
  refs: decisions D235, D227; docs/dev/lanes/charspan_report.md; [LOCATE-CHARSTEP-ROW]; [CHOICE-TIES]
- [BREF-OPT] STATE:not-started — RESEARCH: faster backreferences (a DFA for the part in front, a pure DFA for small groups)
  filed: 2026-12-24 Frank: "don't start it next. i'd rather work on shared block items. but create a backreference optimization research item. another piece could be converting backreferences to smaller captures into pure dfa"
  status (2026-12-24): not started, no go; behind the shared predicate blocks. Umbrella; members keep their own rows
  next: when Frank opens it: a counting study first (piece 1's condition and population, piece 2's sizes), rule before the data; nothing is built from it without his go
  refs: [BACKREF-FINITE] (piece 2); [BREF-SPAN]; [BREF-FOLD-ONCE]; [GROUP-DEMAND]; docs/design/backrefs_design.md section 7 (why there is no prefilter today)
  PIECE 1, FILTER IN FRONT (his form: "the filter would go up until the backref"): the DFA of the part before the first backreference runs first, all starts at once, and the VM verifies from the start it gives; each path of an alternation accepts at its first `\1`, a path without one runs whole, a pattern that can meet `\1` first gets none. Measured 2026-12-24 on today's build (find-all, 32 KB, millions of instructions, prose / C source / one long word): `(\w+)\s+\1` 4.0 / 3.8 / 6,442; `(\w+)=\1` 2.9 / 2.9 / 6,442; `\b(\w+)\s+\1\b` 1.9 / 1.7 / 1.6; `(["']).*?\1` 0.5 / 0.6 / 2.3. The long-word cost grows with the square of the text. It needs a CONDITION: for `(\w+)\s+\1` the front part is nearly everywhere in prose. NOT TESTED: that no match is lost (a copy of the group in place of `\1` does lose some, backrefs_design.md 7.2; stopping at it should not).
  PIECE 2, PURE DFA: a group with few possible texts is written out: `([abc])\1` is `aa|bb|cc`, `(true|false)=\1` is `true=true|false=false`. Row [BACKREF-FINITE]; both run on the VM today (checked 2026-12-24). It also serves the predicate programs, whose default is no VM, so the shared blocks may ask for it first.
  PIECE 3, COMPARE IN THE DFA (Frank 2026-12-30, a question, no go: "Given dfa jump: could you use that to implement a subset of backreferences patterns in dfa? If matching that backreference position byte was the check."): the walk's input becomes the byte plus "equals the byte D back"; a jump state is code and can ask it, a table indexed by one byte cannot. Group and `\1` a FIXED distance apart: one compare serves all starts at once. Model (docs/dev/optloop/eqdfa_2026-12-30.py, lower-case classes, against python `re`, 60,000 texts each, 0 differ): `([a-z]{4})blah\1` 24 states where piece 2 would write out 456,976 texts; `(\w)\1` 2. A one-byte group with a moving distance (`(["']).*?\1`) needs one walk per start; a group of open length needs its end to be certain (`^(\w+) \1$`), else the VM. Not measured: speed, state growth with several distances. It would also settle [BREF-SPAN]'s after-the-fact equality test, which can hide another match.
- [BACKREF-FINITE] STATE:not-started — a backreference to a FINITE group is regular: enumerate and substitute instead of the VM
  filed: 2026-11-14 Frank (agreed lean on predx_report.md §11 Q10: a general engine question, not #6)
  status (2026-12-10): unscheduled; D208: for every caller where provable; client 2: pred P-76: predicate programs default to no VM, so `/(\w)\1/` compiles only if the DFA side expands it (63 doubled ASCII letters); also serves --engine=dfa; budget = the size policy; answers must stay identical
  next: when scheduled: census corpus patterns whose every backreferenced group is finite and small; measure VM vs enumerated DFA speed; design the budget
- [PRED-SPLIT] STATE:not-started — automatically demote an exploding predicate to a verify step; DFA keeps the rest
  filed: 2026-11-13 manager (Frank: "isolate expensive operations ... DFA for most of it but this one check is VM ... a non-manual method?"; "file away for later optimization")
  status (2026-11-13): filed, NOT SCHEDULED: attached to the [COND-FAMILY] body of work (D194 add. 2026-11-12), which Frank holds in discussion (2026-11-13); waits for the predicate base ([COND-FAMILY])
  next: when scheduled: product build under a state budget, growth attributed per operand; the culprit is relaxed in the DFA (dropped: an over-approximation) and checked by a verify step (prefilter + verify, FINISH verify); left-chooses fallback to the VM per match
  refs: [COND-FAMILY] row body ("AUTOMATIC SPLIT"); [COST-EXPLAIN] (the manual tool); D196 (left chooses)
- [COST-EXPLAIN] STATE:not-started — a regex cost explainer: per-construct marginal cost by ablation (swap a node, recompile)
  filed: 2026-11-13 manager (Frank: "That suggests a tool for looking at regex dfa cost by repeated modify/compile")
  status (2026-11-13): filed, NOT SCHEDULED: attached to the [COND-FAMILY] body of work (D194 add. 2026-11-12), which Frank holds in discussion (2026-11-13); idea from the predicate cost-surfacing discussion ([COND-FAMILY] row body)
  next: when scheduled: a driver over existing compiles; per node a stand-in variant ({n,m} -> +, class -> ., drop lookaround/alternative, capture -> non-capturing, predicate -> its type); report delta bytes/states/compile ms/engine route, ranked; bounded by the compile timeout
  refs: [DFA-MIN-FAST] (its long-compile census can use it); [COND-FAMILY] (predicate marginal cost is one node kind); [LOOP-FIXW]
  A stand-in changes meaning: the report says what a part COSTS, never 'rewrite it so'; equivalent cheaper forms are a separate, harder feature. Users get 'why is my matcher huge/slow' pointed at the construct.
- [AUTOMATON-KIT] STATE:not-started — a plain automaton toolkit layer: generic graph algorithms over one simple automaton
  filed: 2026-11-13 manager (Frank: "the predicate section is likely to need a bunch of graph transformation work ... is the graph setup for it ... generic helpers ... as simple and generic as it could be ... am I off base?"; survey: not off base)
  status (2026-11-13): filed, NOT SCHEDULED: attached to the [COND-FAMILY] body of work (D194 add. 2026-11-12), which Frank holds in discussion (2026-11-13); PREREQUISITE of the [COND-FAMILY] predicate base; first client [DFA-MIN-FAST]
  next: when scheduled: a plain automaton (byte-class transitions, accept tags, special conditions as symbols); shared worklist, state-set hash, bitset, ONE partition refinement; generic reachability, SCC, product, complement, reversal, Hopcroft; emission DFA derived after
  refs: [DFA-MIN-FAST]; [COND-FAMILY]; D196 add. 2 (internal Boolean operators, lookaround lowering); D153 remodel-first; docs/design/plan_row_bodies/AUTOMATON-KIT.md (loop-in-loop rewrite, 2026-11-22); survey facts in the row's charter text below
  Survey 2026-11-13: no product/intersection/complement/dominators/graph reversal; 3 epsilon-closure walks (dfa.c clo_walk, kset.c wdrain, nfa.c cstart_check_omission), 4 hand-written hash tables, per-file seen[] arrays, 2 callgraph cycle detections, partition refinement twice (dfa.c refine_by static, minimize.c Moore); ~350 lines of context/island special cases inline in dfa.c, minimize declines islands; lookaround lowered to epsilon (a sound superset, UNSOUND under complement: &! needs exact operands); only direction (sides_of) and context-as-atoms are generic today.
  Unlock (Frank 2026-11-13, "a pure dfa graph could be used to randomly generate matchable strings"): uniform sampling by path counting; uses: subjects not from the author's alphabet (transition-covering sets; near misses via complement; oracle still checks), example strings in messages (ambiguity witness, cost tool, D196 --compare counterexample), library test data. Caveat: today's DFA is a lookaround superset (filter by the real matcher, or sample the exact automaton). Trigger: the kit exists AND the equivalence tool or a coverage push wants it.
- [LOOP-FIXW] STATE:not-started — fixed-width loops by pointer arithmetic; survey of related loop ideas
  filed: 2026-11-13 manager (Frank: "for long counts like that in vm: 1. pointer arithmetic instead of frames ... fixed width 2. set the capture after the loop runs and on fallback"; "Have the item look at other general loop ideas related")
  status (2026-11-13): filed; context = (a|b){1,30000} (S2 cloud red, ~12.5 s compile on main at BOTH engines, so the time is pre-engine analysis, a separate anomaly)
  next: (1) census: corpus loops with a fixed-width body, the rung each takes today, VM frames/size; (2) design the fixed-width step as a SPECIAL CASE of the reverse-deterministic rung (no parallel mechanism); (3) survey related general loop ideas with triggers
  refs: [ENG-BREP], RUNG-SELECT (plan_completed: src/opt/revdet.c, vm_revdet_rep: O(1) frames, last-iteration capture walk); [REPEAT-RUN]; D47.1; memory pcrec-general-mechanisms-not-special-cases
  Body: docs/design/plan_row_bodies/LOOP-FIXW.md
- [LITSCAN-SIZEFLOOR] STATE:not-started — a size-aware F5 floor: chain 2-byte runs only where the collapsed form would not overflow the cap
  filed: 2026-11-10 closea (the residual witness of the closed [OPT-LITSCAN], bench O-78 filed 2026-09-30)
  status (2026-11-10): filed, nothing scheduled; D127's floor of 3 re-refuses wild-datetime-datefinder-alternation at --engine=vm under the default 500,000-byte code cap (vm_program_bytes 508,413 -> 605,083); not a bug
  trigger: the next [OPTLOOP] round selects it by measurement; its before/after witness is bench/capability/patterns/wild-datetime-datefinder-alternation.rx
  refs: plan_completed.md [OPT-LITSCAN]; decisions D127
- [LANG-DIAG-WORDING] STATE:not-started — refusal wording and blame offsets from the language fixes (D26 tier)
  filed: 2026-10-22 lane landlang
  status (2026-10-22): not started; collected from the langfix reports, all diagnostic position or wording, none a match answer
  next: file-only; fix when a diagnostic row is touched anyway (D26: probably the wrong tier to spend effort on)
  refs: docs/dev/lanes/langfix3_report.md; docs/dev/lanes/langfix2_report.md; decisions D26
  `\p{Xyz}` refusal wording (with K118's tier); the pre-existing `\x{ }` blame offsets; the K127 blame offset on multi-lookbehind cycles.
- [LANG-K118-LETTER-MODULE] STATE:not-started — per-letter module column on the option-letter rows (K118, (?J) ownership)
  filed: 2026-10-22 lane landlang
  status (2026-10-22): not started; needs a --list-syntax schema change, so a manager and owner call
  next: rides [IFACE-PUSH] (the one interface push); not before
  refs: docs/dev/lanes/langfix_report.md; [IFACE-PUSH]
  The column would be read by the letter gate in mod_modifiers.c instead of hard-coded FEAT_BACKREFS/FEAT_ASSERTIONS, shown by --list-syntax, and compared by an open-gate --explain clause.
- [LANG-F8-F9] STATE:not-started — unknown \p name refusal shape (F8) and \p{ ^Greek} caret after space (F9)
  filed: 2026-10-22 lane landlang
  status (2026-10-22): not started; langfix2 F8/F9 as the report states them
  next: a uprops row; start on the manager's word
  refs: docs/dev/lanes/langfix2_report.md; docs/spec/pattern_language.md §2.4
  F8: pcrec answers shape 2 (enabled but not implemented) where libpcre2 answers a grammar error (shape 7) for \p{Foo}, \p{InGreek}, \p{gc=L}, \p{Hrkt}, \c at end, [\c], \N{U+41} under byte; telling unknown from unbuilt needs a name census against 10.46. F9: \p{ ^Greek} / \p{ ^L} are refused where libpcre2 accepts them; the fix is in the pinned uprops scanner.
- [SEL-COST] STATE:not-started — auto's engine choice has no measured cost model
  filed: 2026-09-27 filer not recorded
  status (2026-10-12): step 1 was DESIGNED 2026-10-03 and NOT built (docs/design/sel_cost.md, selcostdes_report.md): no bucket clears D119 as a compile-time selection term because the material losses flip sign by subject or regime; the live part is the ADMISSION RULE and its trigger…
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: docs/design/sel_cost.md; decisions D77 D119 D125 D131 D137
  FIRST MEASURED INPUT OUTSIDE THE SYNTAX SUBBENCH (D131 item 8; bench O-74, [FINDINGS-BENCH-TIERS]'s B115 ledger, ORACLE-BEST on email-specimen@0.2's whole-subject forms): the forced-VM route beats what `auto` selects — `floor` compliance ×0.648 under `vm tune 0`, `orig` compliance ×0.856 under `vm tune 2` — while loglines@0.1's own ORACLE-BEST headroom reads ~0 (×0.989-1.001 on every cell but one noise-floor outlier), so the loss is real and CLASS-SPECIFIC (whole-subject email forms), not general. Frank 2026-09-27: on various SHORT patterns (named example: anc-m-caret) the VM WITH captures beats auto's no-captures artifact; "with a few exceptions, pcrec has an engine that beats most in the syntax subbench outside large-subject-search" — i.e. the losses there are largely SELECTION, not missing engines.
  Same family as O-63's finding (short whole-subject matches: auto picks a DFA its own VM beats ×1.5-4.5) and [SEL-SIZE] above (a warned 937 KB DFA picked where the VM is ×6.6 faster), which becomes one instance of this row rather than a parallel mechanism (general-mechanisms rule). FIRST STEP when opened: an EXHAUSTIVE read of the syntax subbench (Frank: "we should look exhaustively") — every row, auto vs each engine form (dfa/vm/hybrid, caps/nocaps), the population where a non-auto form wins and by how much, grouped by cause — from the bench's reports/matrix, bench-only questions relayed to the bench dev (memory pcrec-ask-bench-dev). The mechanism (a measured selection term, [OPT-DIAL]'s territory) is designed from that census, never per-pattern.
  [2026-10-03 bench O-82 Q2/Q3: forced-DFA beating auto is EMPTY in timing too — 191 common syntax cells 0 movers >5%, 83 capability cells 2 movers both at the ~20-30 ns timer floor on program-identical artifacts.] 2026-10-03: step 1 designed (docs/design/sel_cost.md) and NOT built — no bucket clears D119 as a compile-time term; the admission rule (sign holds in every regime, dense and sparse) is the D77 trigger; replaced in round 1 by [OPT-VEDGE] (RULED 2026-10-03 (Frank)).
  note (2026-10-26, lane selflip, docs/dev/lanes/selflip_report.md): auto-vs-forced-VM losses (litrun lit-l*, bounded ctx-*, capability hazard subjects) reproduce, but NO compile-time rule separates them: same stamps flip by subject (cat: auto x2.45 on prose, VM x2.0 on dense decoys; email-owasp shares stamps with 11 auto wins). sel_cost.md conclusion re-confirmed. Deciding facts are runtime: filter candidate density; attempt survival d vs distance L to the required byte. Kit-proven route: lit-l16 admitted today (scalar chain, 24 us vs VM 15), others decline (k>32, captures, variable width).
- [OPT-3-RUNEND] STATE:not-started — DFA run-end skip and two-byte transition table (refiled out of OPT-3)
  filed: 2026-09-30 lane parkmeas
  status (2026-09-30): not started; REFILED 2026-09-30 by lane parkmeas out of [OPT-3]'s closed STEP 3, D137; priced, NOT chartered — D77
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: docs/dev/opt3_dfa_scan_measurement.md; decisions D77 D137
  (a) RUN-END SKIP: the skip loop generalised from state 0 to EVERY self-looping state (scan the run with the state's stay-set, transition once at the boundary); priced at ~4 c/B on t-a after STEP 2 MINUS one data-dependent exit branch per run (every 2-6 bytes, ~19 c per mispredict) = a net LOSS on non-periodic text unless predicted (docs/dev/opt3_dfa_scan_measurement.md s.7); (b) TWO-BYTE TRANSITION TABLE: index (state,c0,c1), small machines only (states x ncls^2 <= ~16K entries; `\w+@\w+\.\w+` 96, IPv4 980, `orig` 80K is out of L1). EVIDENCE: 61.5% / 63.6% same-state on t-a / t-b, 100% on t-c — but the bench's t-a/t-b are PERIODIC (26/55), flattering every branch-cost figure (I-10; dev_journal ~16855 records the 1.64x confound on the DFA loop).
  MEASUREMENT NEED (parkmeas_report.md A1): a NON-PERIODIC 1 MiB subject, then same-state fraction, run-length histogram and ns/B of the shipped premultiplied loop vs hand twins of (a) and (b); owner pcrec lane `opt3s3` (scratch tier, timing on ubuntubudu via the executor) + a bench subject ask (I-note in the report). DECIDES: (a) viable only if net ns/B beats the shipped loop by more than the trial IQR on non-periodic subjects; (b) only where L1-resident and IQR-clearing; otherwise refile as REFUTED-ON-EVIDENCE. [2026-10-03 bench O-82 A1: the non-periodic 1 MiB subject exists (email t-d-prose-sparse-addrs, 496 matches) and is now timed in the A5 email-specimen@0.2 report (orig/pcrec-auto find-all vs pcre2-jit/rust at fc719ca4).]
- [OPT-5-PERIODK] STATE:not-started — period-k scan edge and the other un-built OPT-5 candidates
  filed: 2026-09-30 lane parkmeas
  status (2026-09-30): not started; REFILED 2026-09-30 by lane parkmeas out of [OPT-5]'s closed remainder, D137
  trigger: (unmet) a measured counted-STRING-repeat cell from the bench's `nest` family — none reported since it was named 2026-08-31 (ph3_reassessment #6).
  refs: decisions D77 D90 D137
  the un-built [OPT-5] candidates, designed in the closed row's prose: the PERIOD-k SCAN EDGE (`(?:ab){1,100}`: a chain whose advance classes cycle, singletons = a string, collapses to a counted loop of constant-length compares; the {m,n} split = ONE compare against the compile-time-expanded m*k-byte string + a counted loop for {0,n-m}; the CAP refinement = a B-copy block in an outer loop of q iterations + an r-copy remainder so emitted bytes are O(CAP), the cap a limits.def row, D90; the BATCH refinement = overshoot-and-refine with a mini-rollback), CONSTRUCTION-TIME SCAN-EDGE SYNTHESIS (never materialise the n states of a counted single-class repeat; `[a-z]{0,65535}` compiles trivially), multi-edge REVERSE-PASS ELISION (start = end - SUM(count_i), matures with the synthesis), and a higher minimum-chain floor (I-32 (iv): three loglines chains of 2-4 pay x1.03-1.09 with no win possible).
  D77 TRIGGER (unmet): a measured counted-STRING-repeat cell from the bench's `nest` family — none reported since it was named 2026-08-31 (ph3_reassessment #6). MEASUREMENT NEED (parkmeas_report.md A2): (1) a corpus + bench-export census of counted repeats over multi-byte singleton groups by (k,m,n) with their engine/edge stamps, (2) a hand twin of the cap rule timed vs the shipped chain, (3) the bench's nest-family counted-string cells + loglines under -fno-scan-edge; owner pcrec lane `opt5pk` (census + twin) + bench I-note. DECIDES: chartered only if the twin beats the shipped chain by more than the IQR on a cell the bench also carries; a zero population on corpus and bench-exports = the trigger is unmet and only a bench cell can meet it.
  [2026-10-03 bench O-82 A2: the one real counted-string witness (utf8 qnt-counted-3b, `(?:日本){2,}`) is already DFA-routed at 0.0890 ns/B, x29.7 over forced VM (2.6407), x2.19 behind rust (0.0407); D77 trigger NOT met; whether the target is the nest family (`(?:CLASS{p,q}){m,n}`) or the literal-repeat shape stays open. Scan-edge cost reading (the owning [OPT-EDGE] is archived verbatim): O-82 A2(3) loglines -fno-scan-edge max move 1.44% (iso-ts) inside the ~1.32% same-pin floor — no cost, no win, standing reading confirmed.] RULED 2026-10-03 (Frank): the period-k target (nest family vs literal-string repeat) stays OPEN — neither has a measured need while the one real witness is already DFA-fast (O-82 A2).
- [ENG-ISL-S2] STATE:not-started — VM alternation island STEP 2 shapes (tail form, class-member expansion)
  filed: 2026-09-30 lane parkmeas
  status (2026-09-30): not started; REFILED 2026-09-30 by lane parkmeas out of [ENG-ISL]'s closed remainder, D137
  trigger: (unmet) an OPTLOOP cycle assigning it a nonzero score — a real cell losing to serial alternation-try cost.
  refs: docs/design/alt_dispatch_study.md; scripts/alt_census.py; decisions D77 D137
  OBSERVATION (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): trigger met as written, 2026-12-13 (lossread): wild-datetime-datefinder-alternation large rust x9.96 / jit x2.2 (short vs x3.7, jit x2.4, rust x1.6): 6,348-byte pattern, ~990 branches, `RX_VM_ALT_ISLANDS 0`, 895 `backtrack` rows, 9,086 instr per match, 15.7% of the VM in capture-trail unwind. Not scheduled, trigger not declared fired by lossread (owner: stay on plan); the row's own `(unmet)` stands until the manager rules. Suggestion 4 option (b). docs/dev/lanes/lossread_report.md.
  the two named STEP 2 shapes of the VM alternation island (`ab[cd]|abx` TAIL FORM; CLASS-MEMBER expansion; both declined by STEP 1 today) and the bidirectional 'islands of VM in DFA' framing (Frank 2026-09-02: 'we're blurring the lines'; M4.6's strength-1 fragment emitter, engine_m4.md s.6.3, gated on capture-free VM fallback fragments being hot). EVIDENCE: study up to 120x on w-2048 (docs/design/alt_dispatch_study.md), STEP 1 27,256 answer cells 0 divergences, census 429/1,003 corpus alternations qualify (scripts/alt_census.py); cycle 1 scores the mechanism 0 on capability@0.1 ('not in this matrix, not refuted'). D77 TRIGGER (unmet): an OPTLOOP cycle assigning it a nonzero score — a real cell losing to serial alternation-try cost.
  MEASUREMENT NEED (parkmeas_report.md A4): decline-reason census of the corpus + bench-export alternations (class-tail and class-member buckets, DFA-route decliners excluded — the island is a VM mechanism) and a bench cell with class-tailed/class-member alternations; owner pcrec lane `islcensus` (Mac OK) + a bench I-note. DECIDES: a class-tail/class-member population under ~1% of VM-route alternations = no trigger; >~5% plus a losing bench cell = STEP 2 chartered. [2026-10-03 bench O-82 A4 (altwide@0.3): class tails cost x25.3 (w64 thr) / x126 (w256 thr) / x34.4 (w64 mc) / x229 (w256 mc) on FORCED VM only — a LOWER bound, since the comparison arm is the plain ladder's default VM arm, which already has the island; auto routes them via the DFA like the plain ladder (<=0.5%), 0 wrong. The exact pcrec-vm-noisland control is unmeasured — see [BENCH-ASKS-PENDING].]
- [REVBLOCK-VIEW] STATE:not-started — per-iteration view probe in every composite artifact's reverse pass (form W)
  filed: 2026-10-12 lane b3rev
  status (2026-10-12): not started; FILED 2026-10-12 session 110 from lane b3rev, endmark.md §R.9 Q4; filed, NOT scheduled
  trigger: B3's build lands form W for rev-end (then measure the composite reverse pass on bench cells); or a bench cell where the reverse pass is material.
  the same ~1 ns/call per-iteration view probe [REVEND-WALK-FORM] measured sits in EVERY composite artifact's reverse pass (ENG_UNANCH's forward-then-reverse protocol). Fix shape: form W (views resolved into the seed state before the loop, first step peeled). Moves every ENG_UNANCH artifact (an abi event). TRIGGER: B3's build lands form W for rev-end (then measure the composite reverse pass on bench cells); or a bench cell where the reverse pass is material.
- [VM-LEN-HOIST] STATE:not-started — VM: one length check per choice-free fixed-width stretch
  filed: 2026-10-12 Frank
  status (2026-10-12): not started; FILED 2026-10-12 by Frank, session 110: "it tests scan_position < subject_length then looks at a byte. then repeats that 5 times. could it not verify minimum (and in this case absolute) length at the start and skip the compares?"; Frank: "lets do it" — a MEASUREMENT first
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: decisions D142; known_issues K23
  in the VM, a choice-free fixed-width stretch of the program needs ONE length check at its entry (`subject_length - scan_position < W` -> fail) and its per-byte `scan_position < subject_length` tests drop; capture boundaries inside the stretch are offset writes, so its literal bytes can then compare as one run (today's literal-run super-instruction fires only on runs >= 3 and a capture splits `fr(a)nk` into 2+1+2). The minimum-remaining-length fact exists (K23's `pcrec_minw`) but prunes only before choice points (`RX_VM_PRUNES 0x0` on `fr(a)nk`). gcc does not merge the checks (each guards its own fail edge). FIRST STEP: a hand-twin timing on a few VM shapes (today vs hoisted check vs hoisted + merged compare), answer-checked, on a quiet box. Sibling: [PF-KNOW]'s whole-program skip (D142; Frank wants to revisit it "when things are calmer") and [MATCH-KNOWN].
- [STAGE-FACTS] STATE:not-started — a pattern-facts table for the later stages: finished DFA, search decisions, emitted code?
  filed: 2026-12-31 Frank ("I'm curious if there is a parallel concept to patfacts for other points in the process like dfa, etc."; then "Please save notes but leave unscheduled")
  status (2026-12-31): UNSCHEDULED by the owner; notes only, no go
  trigger: a second reader wants a fact of the finished DFA that one consumer keeps privately, or the temporary row `narrow-place` (D257) has to stay; the decision records are looked at in the architecture review ([STATE-CODE])
  refs: src/facts/facts.def, facts.h (`PfEpoch`); src/gen/known.h `PcrecCover`; src/gen/lmwalk.c `PcrecLmwalk`; docs/spec/facts_listing.md 4.5, 4.6; [MATCH-KNOWN], [STATE-CODE], [NEVER-MATCH]; D120, D257
  ANSWER GIVEN (read from the code by main): no single equivalent, only pieces. Pattern facts: one table, each derived once and memoized, with stages (E1 to E5; E5 = every machine is final). Finished DFA: one fact of that table reads it, `never_matches` (E5); other code reads the machine for its own purpose (`cover_conj[]`'s walk and its byte sets, D257's `wide_groups`).
  Search decisions: one record each for the window search and the landmark walk (memoized, own format, own conjunct table; [ROWCONJ] is their common type, unbuilt). Emitted code, what is known of the TEXT at each point: several private pieces; the general record is [MATCH-KNOWN], parked 2026-11-11.
  LEAN (main): facts of the DFA go into the existing table at its late stages, not into a second system; first candidate "does any place of the match admit at most two byte values". `kset_walk` (E3) walks the pattern by position already: whether it gives that answer for D257's 17 patterns is NOT checked. A fact that rests on a search decision (`wide_groups`: "the window search would take it") is not a pattern fact as it stands.
- [MATCH-KNOWN] STATE:not-started — one general record of what is already known about the subject at each emitted point
  filed: 2026-10-12 Frank
  status (2026-11-11): PARKED (Frank, evening: wanted eventually; bigger than intended now; raise the caps first, [COVER-CAP], set S3); not in S4; trigger kept; notes (a)-(e) below
  trigger: the third consumer that would otherwise take a private path (the forest-for-trees threshold) — [VM-LEN-HOIST]'s build or [KIT-VERIFY]'s, whichever first; a design note then, after discussion.
  refs: decisions D120 D142 D161 D164; known_issues K23 K82
  ONE general record of what is ALREADY KNOWN about the subject at each point of the emitted matcher, consumed by every emitter, instead of each producer handing its proof to one consumer by a private path. Members today (the family, dispersed): the hybrid prefilter's proof of the window and bytes ([PF-KNOW], D142), the kit's proven facts (D161 add. 8/10), the minimum remaining length (K23 MRL), the known start ([START-LANDING]'s landing / end-minus-width), the match-end mark's distance set (D164), the handoff K landmark (K82/L1), the compound's floor attempt (F proved at the floor), [VM-LEN-HOIST]'s length fact. Distinct from [PATFACTS] (D120: facts about the PATTERN, memoized per compile): this is facts about the SUBJECT at a program point, a dataflow lattice over the program (bytes proven at offsets, length bounds, position pins, context known).
  TRIGGER: the third consumer that would otherwise take a private path (the forest-for-trees threshold) — [VM-LEN-HOIST]'s build or [KIT-VERIFY]'s, whichever first; a design note then, after discussion.
  ARCHITECTURE (Frank, 2026-10-18, r3 Q2 ruled): every mechanism is a FACT PRODUCER stating what it adds at a point (kit proof, exact prefilter, rev-end's pinned end, landing, MRL minw, D164 end set, anchors) into ONE keyed record; ONE static evaluator walks the engine program over the record (partial evaluation, see [CAPS-KNOWN]) and yields report / enter-past / resume / nothing. ORDER MATTERS (Frank): for `\d{10}$` the forward producer knows the digits and rev-end knows the end; if the digit scan is applied first the end fact is lost, so the evaluator sees ALL producers' facts before the runtime order is chosen (position-pinning facts ahead of scanning ones).
  Note (2026-12-31): the owner asked for the wider picture ([STAGE-FACTS], unscheduled); combining passes (D254 item on combined passes) is the likely third consumer. Main's guess, no go.
  Notes (2026-11-11, Frank asked whether a PARTIAL kit proof could start the engine past the proven part: abcd, kit proves ab, engine runs cd; kit proves abcd, report the match; ruling: park with notes): (a) the walk computes the entry state (DFA state; VM position + captures) by running the real program, so nothing is hand-built; (b) the walk stops at a test on an unproven byte, or at a choice point where more than one branch fits the facts (e.g. (ab|abc)d over proven ab): stopping there is the easy 90%, carrying pending alternatives as the engine's starting backtrack state is a later step only if counts show it matters;
  (c) order matters (\d{10}$: all producers' facts before the walk, already in the row); (d) earned skip's Part C becomes one PRODUCER feeding that walk, not its own mechanism, and the full-proof case is the walk reaching the match instruction (outcome "report"); (e) the measured case: the long literals l31/l40 still run the engine because the cover proof stops at 24 positions (l40 28.6M -> 3.5M instructions with the finish stubbed). See D194's 2026-11-11 evening addendum.
- [REF-WINDOW] STATE:not-started — a reference-aware end and start window: a backreference counts its group's width
  filed: 2026-11-10 lane vlbrev5 (review 2026-11-10 r3 vlb2 F16 unlock 2; manager ruling F3)
  status (2026-11-10): not built; [VLOOKBEHIND] stage 2 builds the group width column but reads it ONLY in the lookbehind rule (vlookbehind.md §6.2.3), so endwin/startanch keep today's answers (`--emit-facts '(a|bc)\1$'` prints RX_END_WINDOW "none"; `(a|bc)bc$` prints 5)
  trigger: (D77) a bench cell with a trailing-anchored backreference
  refs: docs/design/vlookbehind.md §6.2.3; docs/dev/reviews/2026-11-10-r3-vlb2.md F16; [VLOOKBEHIND]
  On the trigger: pass the stage-2 column to `pcrec_cwmax`'s non-lookbehind readers (src/facts/endwin.c `pcrec_end_window`, src/facts/startanch.c); an abi event and a G2 identity re-pin; spec hunk as the facts dictate. Example: `(a|bc)\1$` gets an end window of 4 instead of "none".
- [EARNED-SKIP] STATE:not-started — a verified run that proves the attempt skips the engine; pcrec states the proof extent
  filed: 2026-11-09 manager (Frank: "Do we send an index into the span that says don't bother proving beyond this point when we know we'll have to check it with engine"; "File the idea")
  status (2026-11-11): PARKED (Frank, evening: wanted eventually; bigger than intended now; not in S4); Part C is one PRODUCER feeding [MATCH-KNOWN]'s walk, not its own mechanism (notes (a)-(e) there)
  trigger: (D77) FIRED NARROWLY 2026-11-11 for the cover route's 24-position cap, filed as [COVER-CAP] (set S3); for earned skip proper (PARKED): lookaround-as-run lands ([REQ-LOOKAROUND], set S4), then a bench cell where the engine's finish is a measurable share
  refs: docs/design/span_arms.md §12a §12c; docs/dev/reviews/2026-11-09-r2-r38s.md (F1); [MATCH-KNOWN] (its prefix-skip member reads the same verified extent); body docs/design/plan_row_bodies/EARNED-SKIP.md
  ruling (Frank 2026-11-09): the proof is a LIST of exact ranges in the interface (exactness belongs to a range, not a position: `ab|cd` -> `[ac][bd]`); pcrec sends a range only if it uses that range's proof to skip engine work (a sent range is a promise the kit reports on); the kit may verify anything beyond as a filter, never obliged to prove it. Gap handling (checking a hull island so a later range's proof counts) is built only when a count shows proofs breaking at a hull with an exact range after it. Kit side: R-38 Parts C and D.
  measurement (2026-11-11, lane skipmeas): exact fixed patterns <= 24 positions ALREADY skip the engine through the DFA cover route (bench 78 patterns, corpus ~890). Still finish-bearing in the bench: ~12 of 356 (long literals l31/l40, hex32/dig32/uuid, 4 lookaround, `$` tails). Instructions:u with the engine finish stubbed vs current: lit-l31 match 30.0M -> 4.4M, l40 28.6M -> 3.5M (the finish is 85-88%), l40 lbf 24.8M -> 2.45M; fbf is worse with the stub. Cause: the cover route's 24-position span cap, not a missing protocol; ~6 litrun cells move bench-wide. D77 fired narrowly; borderline for Part C. Lift the cap first ([COVER-CAP]); earned skip proper, Part C and [MATCH-KNOWN] are PARKED (Frank 2026-11-11 evening), not in S4.
  NOTE (2026-11-15, [COVER-CAP] stage 1, abi 108): the 24-position span cap above is GONE: stage 1 deleted the span slice and its 24-deep exact loop, and the cover route now reads the exact stretch from the anchored DFA; 31/32-position literals (lit-l31, hex32, dig-exact-32, hex32-id) are predicted into the cover (observed movers: the covs1 sweep/predict). Stage 2 bounds the route by a per-compile width instead; see the appended note in the row body. The 11-11 numbers stay as the pre-stage-1 measurement.
- [NEVER-MATCH] STATE:not-started — a pattern proved never to match compiles to a constant no-match matcher; a fact, never an error
  filed: 2026-11-09 manager (Frank: "I like your no match ideas. File")
  status (2026-11-12): lane nevermatch: a never-matching VM hybrid is the DFA empty artifact (16 corpus patterns, abi 102) + fact never_matches. Left: recursion with no base case (the MRL ceiling is no proof; needs a productivity fact), dead VM branches (0 found), policy at [IFACE-PUSH]
  trigger: (D77) a corpus count of provably dead patterns/branches that shows in size or compile time, or span_arms L1's landing (its DEAD bit makes the whole-pattern case nearly free)
  refs: docs/design/plan_row_bodies/NEVER-MATCH.md; docs/design/span_arms.md §5.2; [REWRITE-ADJ] (2026-11-09 note); [IFACE-PUSH]; [COND-FAMILY] (D193: speed leads, so conditionals stay refused until the family order reaches the node; no rework either way)
  WITNESS (2026-12-13, owner observation on `^(?=ab)a(?<=ab)`: "the lookbehind makes the pattern not matchable"; run by the manager on lane/u3fix's build): a START-ANCHORED pattern whose lookbehind needs more bytes than its anchored offset allows takes the attempt form (vm) and is NOT proved: `^(?=ab)a(?<=ab)`, `^a(?<=ab)`, `^a(?<=ab)b` read `never_matches` no and RX_ENGINE vm (--engine=dfa refuses), while `^(?<=a)b` and `\A(?<=x)y` ARE proved (empty-machine, the empty DFA artifact). Class: the attempt-form route is taken before any machine the empty-machine proof reads is built. No wrong answer (python re and the VM both find no match). Not scheduled.
  NOTE (2026-11-12, review r1-s1 NMSOUND-2, ruling R2): `never_matches` is filed E2 CORE but reads route choices and machines; a separate `Job.machines_final` bool, beside the `PfEpoch` mechanism, guards it, and one pattern reads differently by route (`no` under `--engine=vm`). The general form is a machine-final epoch (E4, or E3 sealed on both routes) in the facts epoch vocabulary; not urgent (no second reader today). Same review: `(*ACCEPT)` and the other verbs are refused today, so `pcrec_minw` (src/opt/mrl.c) needs no arm; when they land it must not count width after an `(*ACCEPT)` ([FIND-MINW]'s trigger too). Proposed unlocks, with triggers, in docs/dev/reviews/2026-11-12-r1-s1.md (U1 `(?!)` as the empty class, U2 proof-only superset machine, U3 `unbounded-width` proof, U5 island row consuming its proof).
  NOTE (2026-11-19, lane l1ffix, review r55 J): the L1 half of this trigger FIRED with L1's build; its first measured case is filed as [NEVER-DEAD].
- [FIND-MINW] STATE:not-started — searches stop where too few bytes remain for any match (minimum width)
  filed: 2026-11-10 Frank ("File"), after asking whether the kit's find window gets the minimum required bytes; it does not
  status (2026-11-12): part A BUILT on lane/minw (abi 103): WIDTH row `min-width` on every route; DFA unanchored + VM entry, DFA skip landing, VM attempt bound stop at W; ATTEMPT/cover/rev-end/landmark/kit sites not reached; kit fact drafted for R-40 (minw_report.md)
  trigger: (D77) a bench case where the search tail past the last possible match start shows in the profile: short subjects (lines/fields searched one at a time) with a minimum width that is a sizeable share of the subject, or find-all whose final failing search dominates
  refs: memfn/include/memfn.h:751 (end_back); D157 (facts, not methods); D11; [ENGINE-WHY] (unrelated sibling filed the same day)
  Today: `pcrec_minw`/`pcrec_cwmin` (src/opt/callgraph.c:333; facts row `width [7,inf)` for `abc[0-9]+xyz`); VM early stop src/gen/emit_vm.c:3804, 6709, 9651; `PcrecFind.holdback` src/gen/memfn_sites.h:282, emit_dfa.c:7141; sites trim only by their own term (`memchr(subject + pos + 1, 'b', n - pos - 1)`)
  Shape (manager's leaning): a FACT, not a method: "no match starts within the last k bytes". General form: end_back widens from 0/1 to a proven distance per site (minimum width minus the term's offset inside the match, plus the holdback), filled for every site and for the DFA's match-start search; the kit only uses a tighter `hi`. A kit seam change (MF_SITE_ABI) and a measurement card (new-method rule) when built.
- [ENGINE-WHY] STATE:not-started — every DFA-blocking construct, with its offset and the fix that keeps the DFA
  filed: 2026-11-10 Frank ("Yes"): a user should be able to force the DFA, see the failure, read why, and adjust the pattern to stay on the DFA
  status (2026-11-10): UNSCHEDULED. `--engine=dfa` is already do-or-die (docs/spec/cli.md §1.13) but names only the FIRST reason; `auto` never says it chose the VM or why
  next: build after the conditions-family survey (lane condsurv, docs/design/cond_family.md) reports, so the reason list covers all its members at once
  refs: docs/spec/cli.md §1.13; --facts decision stamps; [CONDITIONALS]; [POSTFACT]; [ENG-LOOK]; [IFACE-PUSH] (no new CLI option: the list goes in the refusal and a --facts section)
  Shape (manager's leaning, owner agreed): the `--engine=dfa` refusal lists EVERY DFA-blocking construct (pattern offset, construct, the adjustment that would keep the DFA), not the first; the same list is a --facts engine section so `auto` users see it unforced; every conditions-family member states its reason text (a column in the survey's member table). D193 adds group 0's: "group 0 inside an alternation needs capture tracking; use one top-level group 0 to keep the DFA". Spec hunk in the same change (D80).
- [BRANCH-RESET] STATE:not-started — `(?|...)`: alternatives reuse capture numbers (module `branch-reset`, registry row planned/unbuilt)
  filed: 2026-11-09 Frank ("Yes"), after asking whether pcrec supports `(?|...)`; libpcre2 10.46 accepts it, pcrec refuses "requires module 'branch-reset'" (docs/pcre2_compliance.md, 2026-11-06 entry)
  status (2026-12-02): UNSCHEDULED; mostly front end (numbering restarts per alternative). Note (r146 gap 5): the shape `(?|` gives a lookbehind reference (the 7 latent vlb2 cells) is this row's to settle
  trigger: (D77) a caller or corpus pattern refused for it, or a compliance push that takes the unbuilt planned modules
  refs: docs/pcre2_compliance.md (`(?|...)`); src registry row `branch-reset`; [ARRAY-CAPTURE] (another capture-numbering extension); [COND-FAMILY] (umbrella; D193: the name table M2 is built by whichever of this row or the product comes first)
  RIDE-ALONG (r249 rec. 3, 2026-12-18): when this module's lowering lands, THE PLACEMENT RULE (docs/design/dfa_engine/flipcand_design.md H1) gains its row: each branch of `(?|...)` is an alternative, placed as an alternation branch. Trigger: the lowering lands (D77).
  Scope: parser numbering; group-count and rx_info.groups facts; backreferences and subroutine calls into a reset group; NAMED groups (Frank 2026-11-09: names are bound by ORDER inside the construct: the k-th group of every branch is one number, so a name attaches to that number, so `(?|(?<a>x)|(y))` gives `a` for BOTH branches' group (the name is the NUMBER's; Frank 2026-11-09); differing names for the same number are PCRE2's error case as the manager understands it; confirm every naming rule against libpcre2 as the oracle before building, and route any rule only its source shows through a pcre2-reader note, D181); an oracle-checked .rxt set (byte and utf8). Build note (2026-11-09): Frank's explicit group numbering `(?<N>...)` ([POSTFACT] body, the group-0 entry) would make branch reset sugar for one general mechanism; if that is ruled in first, build this row on it.
- [ARRAY-CAPTURE] STATE:not-started — `(X){m,n}` with an opt-in syntax reports every iteration's span in n fixed slots; bounded only
  filed: 2026-11-09 manager (Frank: "array capture for (X){M, N} perhaps using special syntax. Cap N become N capture groups. No unbounded")
  status (2026-11-09): UNSCHEDULED. Opt-in syntax only (PCRE2's last-iteration default stays); one group with n entries via its own accessor, never renumbering other groups
  trigger: (D77) a caller asking for it, or a pattern family that today re-runs a match per iteration to recover each one
  refs: docs/design/plan_row_bodies/ARRAY-CAPTURE.md; [POSTFACT]; [COND-FAMILY] (future client: the predicate `capture(@x)`; its array of a `+` loop's settings is UNBOUNDED, against this row's "No unbounded"; P-23, 2026-11-23)
- [CAPS-VIEW-RERENDER] STATE:not-started — re-render cycle1_caps_view.md's CAPS table under the bench's I-99/I-100 classes
  filed: 2026-09-28 lane admin88
  status (2026-09-28): not started; FILED 2026-09-28, admin88, on `[OPTLOOP.2.analysis]`'s own residual #4, `docs/dev/optloop/cycle2_close.md` §2 item 4 — proposed, not ruled, per that document's own text
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: docs/dev/optloop/cycle2_close.md; docs/dev/plan.md
  RE-RENDER `cycle1_caps_view.md`'s CAPS table under the bench's frozen I-99/I-100 classification, at the CURRENT pin. `[OPTLOOP.2.analysis]`'s own text has carried this as OWED since 2026-09-23 ("re-rendered by cycle 2's re-rank at the batch-2 pin, both views under the frozen table") and it was never done — `nocapsview` rendered the NOCAPS half only; `capsview`'s CAPS half still scores `rust` as a caps competitor, which I-100 ruling 2 overturned (`rust` is a NOCAPS config by its own declared per-call `captures_at` cost). A rendering task over data `build_nocaps_view.py`'s sibling script already has the shape for (`capsview_data.json`'s own reproduction pieces), not a measurement. `grep -n "capsview\|CAPSVIEW" docs/dev/plan.md` finds no other row.
- [REV-FLOOR-REENTRY] STATE:not-started — the backward pass's floor follows a later jump, not only the first
  filed: 2026-12-25 main (review r371 F1)
  status (2026-12-25): FILED, not started; no go
  trigger: a count of the movers (186 byte, 234 utf8) that qualify, or a bench text with a false hit
  refs: docs/dev/reviews/2026-12-25-r371-backfloor-code.md; docs/spec/tuning.md 2.62; [HOT-REGISTERS]
  WITNESS: `(?i)error: .+` on 256 KiB, one match at the end: 25 k instructions, but 4.12 M with `error: ` and a newline in front. SAFE ONLY where no earlier match can be in flight in the start state (S5457's witness shows the unsafe case)
- [HOT-REGISTERS] STATE:not-started — study how emitted C spends registers: inner-loop values first
  filed: 2026-12-25 main (session 164), the owner's idea
  status (2026-12-25): FILED, not started; no study or build go
  trigger: the owner's word, or the next loss traced to a reload or spill inside an inner loop
  refs: decisions D233, D208 addendum 10; docs/design/caret_scan_design.md (lane/caretdesign2, unit U-F); [CHOICE-TIES]
  THE OWNER'S WORDS (2026-12-25): "can we study our register strategy. I understand register spill. But looking at register lifetime, if we prioritize inner look registers over outer loop, or less frequently accessed, we might mitigate. Can be filed as item"
  WITNESS: `frank|fred` with the backward-search floor costs 16% more instructions on its worst text: gcc 15 gives the floor a register and reloads one table address at every step of the inner loop (review r368 part A, A3). Three spellings (floor set after the scan; before it; held in memory) had worst cases 1.16, 1.16, 1.20, on DIFFERENT patterns: moving one value to memory by hand is not a cure by itself.
  EVIDENCE (lane backfloor, 2026-12-25, from the assembly): 33 of the 166 byte artifacts and 5 of the 224 utf8 ones that move with the floor reload a table address in the inner loop TODAY (35 and 10 with it). The owner's idea holds on the losers: the floor kept in memory over the loop brings 14 of 15 losing rows to 1.000; the 15th is 1.000 with `-fno-pie` (the address then needs no register). Against r368, where the same move put a loss on other patterns: so per loop, not as a blanket rule.
  WHAT WE CONTROL (main's reading, to be tested): gcc allocates and ignores the `register` keyword when optimizing, so the levers are the values LIVE ACROSS the inner loop: scope and lifetime of outer values, cold paths moved out of line, tables sharing one base address, branch-weight hints.
  STUDY SHAPE: census first: over corpus and bench patterns, the inner loops whose machine code loads from the stack or reloads an address each step, with gcc and clang; then one lever at a time on the worst, in instructions and cycles. Stop if few patterns have such a loop.
- [CAPTURES-DFA-MB] STATE:not-started — finish the M-B match-regime measurement of VM capture share at larger subjects
  filed: 2026-09-28 lane admin88
  status (2026-09-28): not started; FILED 2026-09-28, admin88, on `[OPTLOOP.2.analysis]`'s own residual #5, `docs/dev/optloop/cycle2_close.md` §2 item 5 — proposed, not ruled
  trigger: a bench cell in the match-dense regime (whole-subject `match`, or find-all over a hit-dense subject such as email's `t-a-valid-addrs`) on which a hybrid's VM share is measured >=10% of TIME on Linux; today's ledgers have no such cell.
  refs: docs/dev/optloop/cycle2_close.md; docs/dev/optloop/; docs/design/pf_know.md; decisions D77 D142
  FINISH `captures_via_dfa_survey.md` candidate (c)'s M-B MATCH-REGIME MEASUREMENT at LARGER subject sizes, for the 17 capture-forced hybrid patterns. `onepass_census.md` already discharged M-A (reach 31.46%/29.41%, clears the ~10% kill threshold); M-B (lane `mbread`, reduced from bench O-46) found the match-regime capture-cost share at median 32.75% but flagged every match-regime subject as a 5-93 byte hand literal, so per-call overhead plausibly dominates — "the next measurement is the match arm at LARGER subject sizes... before candidate (c) is ranked." No dedicated row existed before this filing; the survey and census live only in `docs/dev/optloop/`.
  MEMBER (D142, from [PF-KNOW], docs/design/pf_know.md §2/§8.2): the PREFIX / WHOLE-PROGRAM SKIP — a successful hybrid prefilter proves the window START (its END only under `Vm.mrl_win`, the reseed row `exact`), so the VM's leading fixed-width choice-free segment is redundant work, and the WHOLE program is redundant for the `det_all` subset (164 exact hybrids, 29%; measured x1.13 on a match-dense synthetic, x1.00 sparse) — a first-match row table selecting `whole` / `prefix` / `none` in the one-pass rung, the prefix row being the whole row's fallback, never a mechanism of its own. D77 TRIGGER: a bench cell in the match-dense regime (whole-subject `match`, or find-all over a hit-dense subject such as email's `t-a-valid-addrs`) on which a hybrid's VM share is measured >=10% of TIME on Linux; today's ledgers have no such cell.
  NOTE (2026-11-09, Frank's question on span arms): runs counting repeats as copies (span_arms.md §12b) lengthen the provable prefix (`abc(ab){3,5}xxx`: `abcababab`, the engine entering inside the repeat with three copies done); under §12a the kit chooses its verify extent, so this member also needs the kit to report how far it verified, as a fact back across the seam.
- [K88-HANDOFF-DENSE] STATE:not-started — K82 handoff costs ~4.6 ns per call on back-to-back-match literals (K88)
  filed: 2026-10-05 lane k82close
  status (2026-10-05): not started; FILED 2026-10-05, lane k82close, from docs/dev/lanes/k82halpha_report.md §2; known_issues K88
  trigger: a bench cell with back-to-back matches on a handoff-mover literal; measure the mechanism with a `cnt_pre.h`-style twin before designing anything.
  refs: docs/dev/lanes/k82halpha_report.md; decisions D77; known_issues K82 K88
  the K82 handoff costs ~4.6 ns per search call on a back-to-back-match literal where it cannot skip (`lit-l31` `mat-l31` +0.149 ns/B, floor 0.011); interim `-fno-req-handoff` (bit 46); second witness `modi-srch` `v-us-zip-plus4` +0.88 ns/call. D77 TRIGGER: a bench cell with back-to-back matches on a handoff-mover literal; measure the mechanism with a `cnt_pre.h`-style twin before designing anything.)
- [KIT-VERIFY] STATE:not-started — two-way exact facts between a search site and its consumer (verify request, proven facts)
  filed: 2026-10-12 Frank
  status (2026-10-21): U1 builds under [DD-11.5] (go 2026-10-21): Z2 BUILT on lane/z2build (cover row via the harness lever, cover_conj[] C1-C14, span_facts slice, tests/kitproof, S1130-S1149), heavy checks queued; B1 after kit B4; hold U2
  trigger: chunk 2's contract note must show where both directions fit (the flexibility criterion's test case); a build waits for a measured consumer re-read cost on real cells.
  refs: decisions D77 D157 D161; known_issues K82
  TWO-WAY EXACT FACTS BETWEEN A SEARCH SITE AND ITS CONSUMER, instead of estimating the consumer's cost. (1) pcrec -> kit, an extra REQUEST on a site: "verify span k". For `foobar` the kit may search for one or two bytes (`b`, `r`); with verify it first finds, then compares the whole span (memcmp or a class compare per position) and returns only candidates where the span holds. (2) kit -> pcrec, PROVEN FACTS returned with the kit's text: "these positions of span k are already matched at every candidate this site returns", so pcrec's consumer skips re-testing them (its entry state or VM pc advances past them). Today pcrec re-reads bytes the search already proved ([OPT-A]'s memchr-at-k + verify, then the engine).
  FORCES: (2) is a NEW kit -> pcrec channel (today the kit returns C text only); it carries facts, not methods (D157), and must be exact; a site whose consumer cannot use a proof still gets correct code. Consumer price was DROPPED in its favour (D161 add. 6): verification at the chain's last link replaces pricing false candidates. Neighbours: D161 add. 3 (the window search: verify is a span option, not a new interface), [OPT-LITSCAN] S4 / K82 handoff (a proven landmark already moves the resume point: the precedent for (2)), [SPAN-ISEL] / [POS-PARALLEL] (class-span verify forms). TRIGGER: chunk 2's contract note must show where both directions fit (the flexibility criterion's test case); a build waits for a measured consumer re-read cost on real cells.
- [CAPS-KNOWN] STATE:not-started — captures known from the pattern: tag-deterministic groups, partial plus VM resume (U1b)
  filed: 2026-10-18 Frank
  status (2026-10-22): census SCHEDULED by Frank ("not a priority"), after the kit's S3 report numbers; scope: rwquest + bench (not only the short-literal corpus), plus leading proven-span length per pattern (real patterns use spans like `http://`)
  trigger: the census below; D142's trigger for the VM-route FINISH row (bench syntax/grp-named-quote is already a member)
  refs: docs/dev/reviews/2026-10-18-r3-kit-proof-u1.md (k3-family Q1/UL-1, k3-sound U1b); docs/design/kit_notes/kit_proof.md; docs/design/pf_know.md; docs/design/start_landing.md; decisions D142 D161 D163
  ONE FINISH `report` row on the VM/hybrid routes with a group map, folding [PF-KNOW] det_all, start_landing U1 (fixed-margin captures) and kit_proof U1b. The fact is TAG-DETERMINISM per accepting state of the anchored machine (all paths agree on each group's offsets, or UNSET; `(a)|b` decided by the state reached). Frank: it can work PARTIALLY: for `(abc)(\w+)` group 1 is determined and group 2 needs "the rest of the VM", so the finisher writes the determined groups and enters the VM after the determined part (a compile-time VM state: no open choice, no skipped assertion, no meter change). `caps == NULL` callers are compound's CAPTURES-ON-DEMAND client.
  GENERAL FORM (Frank): PARTIAL EVALUATION, "running the vm virtually on static data": execute the VM program at compile time over the proven bytes, stopping at the first instruction needing unknown data (an unproven byte, an undecidable choice, a meter difference); the residual state (pc, offset, written groups, static frames) is the VM's entry. Whole-cover, DFA entry past a proof and tag-determinism are instances. Open: static frames for pushed choices; meters (D158/GIVEUP1); libpcre2 agreement on groups. First step: a compile-only census of how far the static VM runs, per pattern and per GROUP, over the hybrid/VM population (85 corpus + 3 bench fully fixed-offset already counted).
- [ADAPTIVE-ARM] STATE:not-started — one runtime-adaptive arm for decisions made on the compile-time prior alone
  filed: 2026-10-11 lane lrrev
  status (2026-10-11): not started; FILED 2026-10-11, [LOSS-REVIEW] r2 D6 panel F6, lane lrrev; filed, NOT scheduled; D77
  trigger: (D77) a cell where the prior contradicts the text and the compile-time decision loses by more than the null band — the pair `bak-2` vs `phone-no-start-set` under prior-contradicting text is the named witness; until one is timed, file only.
  refs: docs/dev/optloop/lossreview/fixes.md; docs/dev/reviews/2026-10-11-r2-lossreview-fixes.md; decisions D6 D77; known_issues K105
  ONE runtime-adaptive arm for the decisions that today decline or admit at compile time on the prior alone: members the RETRY adaptive rows (`pcrec_reseed_rows`), K105 (the handoff admission, [PRIOR-COST-UNIFY]'s pick half: hcolon_in admitted, x1.5 on colon-dense text) and [LOSS-REVIEW] candidate 5(a)'s dense decline (a compile-time decline repeats hcolon_in's x1.5 on text that contradicts the prior). General form: a table armed / unarmed / off whose INITIAL state the [PRIOR-COST-UNIFY] primitive sets and a run-time counter may flip. TRIGGER (D77): a cell where the prior contradicts the text and the compile-time decision loses by more than the null band — the pair `bak-2` vs `phone-no-start-set` under prior-contradicting text is the named witness; until one is timed, file only. Pointer: `docs/dev/optloop/lossreview/fixes.md` §1, `docs/dev/reviews/2026-10-11-r2-lossreview-fixes.md` (F6).
  note (2026-10-26, lane selflip): candidate member T2, PRESENCE `one-attempt-deferred` (run the attempt, fall back to the required-byte memchr once it survives past ~n/53; <=~2% overhead by ski-rental argument); timed witness email-owasp t-evil-match-60k 23 us auto vs 0.375 us VM. G2's premise ("the check scans the window the attempt reads anyway", emit_dfa.c:9926) is false for memchr. Frank 2026-10-21 adaptive-methods caveat applies: filed, not built.
- [SIZE-KNEE] STATE:not-started — the size-knee / materiality cut-overs as one derived quantity
  filed: 2026-10-11 lane lrrev
  status (2026-10-11): not started; FILED 2026-10-11, [LOSS-REVIEW] r2 D6 panel F6, lane lrrev; filed, NOT scheduled; D77
  trigger: (D77, lane wording) a measured size or throughput miss traced to two of these cut-overs disagreeing, or [OPT-DIAL]'s lambda row reopening; until then it is a pointer so the members are not re-derived.
  refs: docs/dev/optloop/lossreview/fixes.md; docs/dev/reviews/2026-10-11-r2-lossreview-fixes.md; decisions D6 D77
  the SIZE-KNEE / MATERIALITY family of cut-overs that decide on emitted size or on a materiality fraction: members `SIZE_TERM_THRESHOLD`/`SIZE_TERM_BAR` (75%), `INLINE_CHAIN`, the ISL knobs (factor 2), `SCAN_EDGES`, clskit `PLACE` `atom_min_sites` (11), `FAST_TIER`, and `MATERIAL_NUM` (`prefix_k.c`). General form: one derived knee/materiality quantity instead of per-site constants — [OPT-DIAL]'s lambda and the `tune.c` cells are the existing home. File, do not build. TRIGGER (D77, lane wording): a measured size or throughput miss traced to two of these cut-overs disagreeing, or [OPT-DIAL]'s lambda row reopening; until then it is a pointer so the members are not re-derived. Pointer: `docs/dev/optloop/lossreview/fixes.md` §1, `docs/dev/reviews/2026-10-11-r2-lossreview-fixes.md` (F6).
- [OPT-HYB-RESEED-XCALL] STATE:not-started — carry a last-run density hint across calls in a find-all
  filed: 2026-09-29 lane reseed
  status (2026-09-29): not started; FILED 2026-09-29 by lane reseed, per the charter: the cross-call hint is OUT of [OPT-HYB-RESEED]'s scope
  trigger: a measured short-subject / find-all cell losing to [OPT-HYB-RESEED]'s per-call probe on the bench (Mac scratch witnesses, re-run 2026-09-30 by lane reseedfix with the noise floor stated: `item(?= done)` on match-dense prose x0.62 where `item` is a third of the words (x0.94 on lane reseed's sparser…
  refs: docs/dev/reseed/timing_mac.md; docs/design/dfa_engine/hyb_reseed.md; docs/dev/summaries/2026-10-03-bench-o79-o82-notes.md; docs/design/dfa_engine/xcall.md; decisions D77 D125 D137
  carry a "last run" density hint ACROSS calls so a find-all over a match-dense subject does not re-learn the candidate density on every call (Frank's "if last run, or last 2 runs before next try < N"). The matchers are stateless and reentrant by contract (match_api.md §5.3), so the hint would ride the CALLER (a find-all loop argument, an `_in` descriptor field, or a caller-owned state object), never a global.
  D77 TRIGGER: a measured short-subject / find-all cell losing to [OPT-HYB-RESEED]'s per-call probe on the bench (Mac scratch witnesses, re-run 2026-09-30 by lane reseedfix with the noise floor stated: `item(?= done)` on match-dense prose x0.62 where `item` is a third of the words (x0.94 on lane reseed's sparser realization) — MET on the Mac scratch tier; `(?<!日)本` at a one-character CJK gap x0.94, `(?<=a|é)x` synth-dense x0.93 — docs/dev/reseed/timing_mac.md; the bench's `lka-pos` cell decides). A cheaper re-seed (seeding from the candidate scan without the verifying DFA pair, docs/design/dfa_engine/hyb_reseed.md §6) is the alternative lever for the same cells.
  [2026-10-03 bench O-81 (ledger 2026-10-02-b120-b121-fc719ca4): the D77 trigger is MET on the bench tier — 10 of 27 syntax adaptive cells >5% slower (x1.0536-x1.2281), capability logparse-atomic short-search x1.0690, 3 synthetic cells 6.5-7.4% slower; scheduling stays under [OPTLOOP]'s D125 hold — NOT scheduled. Summary: docs/dev/summaries/2026-10-03-bench-o79-o82-notes.md.] RULED 2026-10-03 (Frank, eighty-ninth session): not scheduled now; brought to the post-close-out stock-take as the strongest measured [OPTLOOP] candidate (D125 hold stands). HELD 2026-10-03 per docs/design/dfa_engine/xcall.md (lane xcalldes; manager ruling on its §7 Q1/Q5): the hint reaches 1 of the 14 O-81 cells — the slow cost is the emitted retry's SHAPE, not per-call re-learning — so round 1's slot went to [OPT-HYB-RESEED-FORM].
  RESTATED D77 TRIGGER: a bench find-all cell averaging >1 re-seed per call that loses to `-fno-hyb-reseed`. API OF RECORD: B2, one entry `<p>_search_ex(..., const rx_buffers *, pcrec_search_state *)` + an opaque unprefixed `pcrec_search_state` (xcall.md §5); B3 (a find-all iterator, contradicts match_api.md §3.1's v1 sentence) to be raised with Frank.
- [OPT-ENDWIN-ENC] STATE:not-started — end-window length reject declines under utf8 (`^.{5}$`)
  filed: 2026-09-27 lane utf8attrib
  status (2026-09-27): not started; FILED + HELD 2026-09-27 from lane utf8attrib, D77: noise-scale absolute
  trigger: a cell where it is material.
  refs: decisions D77 D137
  the end window declines under utf8 (`decline:enc-multibyte`), so `^.{5}$` loses an O(1) length reject (cls-dot-rep, 10-19 ns vs rust 6 ns). Trigger: a cell where it is material.
- [SIMD-META] STATE:not-started — meta-plan: how to use the studies/simd1 SIMD research
  filed: 2026-08-16 Frank
  status (2026-08-16): not started
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: studies/simd1; studies/simd1/CLAUDE.md; docs/dev/optloop/cycle1_analysis.md; decisions D12 D18 D137
  META-PLAN ROW for the studies/simd1 research (Frank, 2026-08-16, at adoption): a thinking/triage row whose DELIVERABLE IS PLAN ROWS — "wrap most of it into a meta-plan item that thinks about how to use this research and which would create those plan items." Do not spawn per-finding rows ahead of it; this row decides which follow-ups exist and their shapes.
  The two integration hypotheses it must weigh (Frank's framing): (1) PRE-SEARCH — the study's §14 find-all mode as an exact anchor source feeding the engine (its contract was designed for exactly this; touches M4.6's prefilter/islands territory and V-C's grep CLI); (2) SNIPPETS INTO REGEX PROPER — "some findings suggest snippets could be integrated into regex proper if the statistical analysis held up": the §3 position-encoder menu, §15 run extension for [class]+ atoms, and literal-factor scanning emitted INLINE in generated matchers as a SIMD emission tier under D18 — gated on the §16 exemplar-statistics / background-frequency machinery actually predicting well (the "statistical analysis holds up" condition; folds in the [ENG-PGO] profile-guided-generation idea from the adoption discussion — the exemplar axis is an input to BOTH hypotheses, not its own island).
  Constraints the meta-row must answer, not inherit silently: generated code is today SELF-CONTAINED gcc-dialect C with no CPU dispatch — a SIMD tier raises ISA flags (-mavx2), runtime dispatch vs generation-axis targeting, and fallback tiers (the study's §11 ~10-macro ISA layer is the candidate shape); every study number is Zen 1 and must be RE-MEASURED before load-bearing use (D12/bench discipline); reconcile with DD-9/[BENCH-1]'s case-(f) worklist row (the study's §12-B shift-and measurement bears directly on it — studies/simd1/CLAUDE.md flags this) rather than duplicating it. (gate re-pointed 2026-09-22: [BENCH-1] folded into [OPTLOOP]; case (f)'s worklist item now lives in an [OPTLOOP] cycle's analysis, e.g. docs/dev/optloop/cycle1_analysis.md, rather than a standing BENCH-1 row) Output: a short design note (panel-eligible) + the created rows.
  AMENDED 2026-08-16 (Frank, twenty-seventh session, during the counter-K arc): SCALAR-FIRST is the ruled integration posture — figure out how SIMD plays in OVERALL before any of it touches current work; the ideal shape is "our best non-SIMD approach, then backend VARIANTS on top of it".
  Consequences: (a) in-flight engine lanes take NO SIMD-derived design inputs or bench cells (three counter-K bench items sourced from studies/simd1 were retracted under this directive the day it was given); (b) thinking and planning ARE in-scope and live HERE — two parked observations from the counter-K arc are this row's first evaluation inputs: (1) counter-K's one-body-copy emission is the natural substitution site for a §15-style SIMD run-extension variant (one site per quantifier vs N replicated copies — an argument the backend-variant layering is cheap over the counter design, worth verifying when this row opens); (2) the `#pragma GCC unroll` question (simd1 JOURNAL.md:63 — could a pragma replace manual K-copy emission on frameless arms?) is parked here, NOT in counter-K's bench, until the variants architecture is thought through.
- [ENG-THIN] STATE:not-started — MRL clamp gating/thinning: decide per pattern or site whether the clamp is emitted
  filed: 2026-08-17 Frank
  status (2026-08-17): not started
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: tests/base/d27_k23_ambiguous_decomposition.rxt; decisions D18 D51 D137; known_issues K23
  MRL CLAMP GATING/THINNING (Frank, 2026-08-17, twenty-ninth session, ruled at the [M4.6d] accept-as-is decision — D51 addendum has the accepted +8% residual this row exists to shrink): decide per PATTERN — or per SITE — whether the MRL clamp is emitted at all. SOUNDNESS-FREE BY CONSTRUCTION: with or without the clamp the VM returns identical answers (the 202,458-cell [M4.6d] differential is the demonstration); gating errors cost budget exposure or overhead, never wrong answers, so this is pure measure-then-implement optimization. TWO HALVES, Frank's two questions verbatim: (1) ANALYTIC, compile-time — the k23_design.md closed-form step law (validated exact out of sample) gives a worst-case unclamped step bound per pattern; clamp only where that bound exceeds a threshold against the step budget.
  Boolean is-it-ambiguous gating is NOT sufficient — the +8% shape ([a-z]{2,4}){2,8}b IS ambiguous-class; the gate must be quantitative. Conservative generalization of the law is this row's engineering; when uncertain, KEEP the clamp (wrong-keep costs <=8% on a bad shape, wrong-skip costs an honest refusal, neither is unsound). Per-site refinement: clamp only quantifiers participating in nests whose bound exceeds threshold. (2) EXEMPLAR-STATISTICAL — owned by [ENG-PGO], linked: given representative subjects ([DD-13]'s exemplar file references are the designed carrier), tune the COST side where (1) says the clamp is not strictly needed; exemplar stats must never override the safety side (tail inputs are exactly what exemplars do not show; DD-2's budget refusal stays the backstop). If a caller wants both variants, OS-0's named entry points are the D18-compliant shape — no hot-loop dispatch.
  REGRESSION TRIPWIRES already in place: run_mrl_tests.sh §1b (the 8-step counter-rung acceptance cell) and tests/base/d27_k23_ambiguous_decomposition.rxt (89 blinded cells) — over-thinning that reintroduces a K23-class blowup fails both, loudly. Schedule: boonies-queued with a natural measurement window alongside [M4.6e]'s VM perf work.
- [ENG-PGO] STATE:not-started — exemplar-driven (profile-guided) selection
  filed: 2026-08-16 (first appearance in plan.md, git; author unrecorded)
  status (2026-09-30): D83 2026-08-28 RULES THE SHAPE: exemplar analysis runs OUTSIDE pcrec, once per file, delivering a FINDINGS FILE pcrec accepts — FILE-GENERAL findings (byte frequencies etc., pattern-independent…
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: docs/design/plan_row_bodies/ENG-PGO.md; docs/dev/optloop/cycle1_analysis.md; decisions D83 D137
  a second PGO-informed selection point beside [OPT-A]'s rarest byte — Frank, 2026-08-29, on [OPT-4]'s default: the count-collapse decision 'sounds like the kind of thing that analyzing the exemplar file with a profiling version of the pattern would answer' (the findings file's subject profile — candidate-start density, run lengths at the repeat — decides exact vs collapsed per pattern; the static knee-128 stays the profile-less default). The stats interface is designed scalar-first; later SIMD backend variants consume the SAME channel. Gate re-pointed 2026-09-22: the proving ground is an [OPTLOOP] cycle's own analysis (e.g. docs/dev/optloop/cycle1_analysis.md), not a standing [BENCH-1] prioritizer. FULL TEXT (long-form charter and history, moved 2026-10-12): docs/design/plan_row_bodies/ENG-PGO.md.
- [ENG-DIRECT] STATE:not-started — direct-coded automaton for frames-1 VM artifacts (forced-VM x9 faster on a failing scan)
  filed: 2026-08-18 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-18): not started
  trigger: MEASURED 2026-09-02 (bench O-14 section 2 / [OPT-VMFL]): the forced-VM route on frames-1 artifacts runs x9.0 faster on a failing literal scan; the selection question is [OPT-VMFL]'s.
  refs: decisions D12 D18 D45 D46 D56 D137; known_issues K7 K24
  MEASURED TRIGGER 2026-09-02 (bench O-14 §2 / [OPT-VMFL]): the forced-VM route on frames-1 artifacts — a direct-coded automaton by construction — runs ×9.0 faster on a failing literal scan (0.296 vs 2.661 ns/B) once the computed goto is gone; Frank: this IS the direct-DFA idea; [OPT-VMFL] carries its STEP 0 and its selection question; STEP 0 MEASURED 2026-09-02 (optvmfl_step0.md): the direct-branch-dispatcher twin on frames≥2 bodies is NOT a general win (3-4% on a scan-loop-dominated body, flat-to-slower elsewhere) — the ×9 belongs to the SCAN-LOOP SHAPE, which is this row's own claim, not to the dispatch — DIRECT-CODED DFA EMISSION (Frank, CROSS-NOTE 2026-08-30 (Frank, with [OPT-VMLIT]): direct-coded emission is where the DFA gets STRING EDGES — a linear chain of states whose transitions are singleton bytes emits as one memcmp instead of per-byte table steps; the M2.8 trie's non-branching chains (nfa.c:192) are the finder, [OPT-VMLIT] is the VM twin.
  2026-08-18, thirtieth session: "could we implement without state transition tables? ... aabbc sets up the table mechanism and the loop but really its just a memcmp ... (?:\d{2,3}\.){3}\d{2,3} could be a fixed loop of checking digits followed by period ... this is what i think of for dfa and for islands of dfa — no overhead"). Emit a DFA-tier pattern's verify automaton as DIRECT CODE — the program counter IS the state (re2c's model; lex -f, Ragel's goto mode) — instead of the rx_fcls/rx_ftr table loop: reducible automaton structure becomes structured code (sequences, branches, counted loops), byte tests become gcc-optimizable range checks/compares (the OPT-A spelling menu falls out of gcc switch lowering for FREE in this model, and the address-taken-label pinning largely disappears — plain structured flow), literal chains become the OPT-A memcmp lead as a special case.
  THE DEEP PAYOFF beyond constant factors: a bounded repeat in direct code is a COUNTED LOOP (register + constant code) where the table DFA pays STATES linear in n — the exact K7/a{n} family D56 just bounded; direct-coded counting re-widens the a{9795} narrowing by making the state-set population it guards simply not exist for these shapes (the VM's counter/cursor rungs already prove the loop form on the capture side). THE HONEST TRADE, which is why tables stay the general engine: dense/irregular automata mispredict as branchy code where a table lookup is branchless; large/irreducible automata blow icache and D45 compile budgets as code (the cap moves from state count to code size); so this is a PER-PATTERN (or per-island) selection by measured shape — D46 stamp+force obligations apply as a new selection axis when built.
  EVIDENCE MACHINE: [BENCH-CEIL] is this row's instrument — the hand-written ceiling arm's code IS what direct emission should approach, and the per-case gap table is this row's worklist and its acceptance measure. CROSS-LINKS: [ENG-ISL]'s islands, once determinized, should be EMITTED via this row's mechanism (the "no overhead" half of the island idea — record there); DD-5's switch-based emitter is the PORTABILITY cousin but still state-variable-driven — true direct coding eliminates the state variable where control flow carries it; the K24 counterweight (computed-goto unoutlineability) applies to any emission-model change and travels with this row. Sequencing: with the OPT waves, after [BENCH-CEIL] produces the gap table; unmeasured engine work is not scheduled (D12/D18).
  RETIRED by D248 (owner, 2026-12-29: "this is old thinking"; code or table is a way of writing a DFA). The text of then: RULED A THIRD ENGINE TYPE (Frank, 2026-08-18, same conversation): the roster becomes table-DFA (current) / DIRECT-DFA / VM — with the VM potentially carrying direct-DFA ISLANDS — so when built this joins the ENGINE SELECTION axis proper (select_engine picks per pattern; ENGM_* gains a member; RX_ENGINE stamps a third value; OS-0's named-entry-point discipline applies), not just the emitter. On re2c, read by Frank at filing: it VALIDATES THE MODEL and is deliberately not the tool — its regex language is far from PCRE2 (lexer dialect, longest-match semantics). pcrec's shape is what makes the model usable inside a PCRE2 compiler: full-dialect parse + per-pattern selection routes only the shapes that fit.
  SURVEY LEAD for the capture question: re2c's TDFA (tagged-DFA submatch extraction, Trofimovich) is the literature for captures in direct-coded DFAs — the road by which direct-DFA could someday serve capture-bearing patterns without the VM; survey by measurement per OPT-A's rule when this opens.
- [SHADOW-TABLE] STATE:not-started — one declared table of pcrec expectations that shadow kit reply fields: live, retired, or replaced
  filed: 2026-11-12 manager (kit review partd3 FIX-S1; third member of a family)
  status (2026-11-13): four ad hoc retirements: K38-2 scan/rwin; S2 leads/rlead (P8), dominated/rdom (FIX-1), head-vs-req_byte on a decline (successor: K from the head member, req_landmark_k); each because the check would predict the kit's pick (D157)
  next: trigger: the next shadow retirement or a new shadow; a sibling of [FACT-READS] and [ASK-DEFINE-FRAME] (declared, checked consumers): fold into [FACT-READS] if it builds first
  refs: lane/memfn-pdesign part_d §9; review 2026-11-12-r3-memfn-partd3
  Rule: each row names the shadowed reply field, its state (live / retired / replaced) and the named successor control; a retired shadow with no successor is a check finding.
- [ASK-DEFINE-FRAME] STATE:not-started — every pure kit ask on a site pcrec also defines is loud on -1 and held to that define
  filed: 2026-11-12 manager (kit design review r2-memfn-s1b, plan_frame §7 Q16 as reworded, ruled YES)
  status (2026-11-12): three members built (ASK-1 + ASK-3's trace compare; req_pres_ask; cand_ask/cand_asked_hold); the fourth, ASK-6 (cover site), becomes loud in the kit's 3.0b but is not yet held to the cover define
  next: trigger: the next new pcrec ask of either kind (mf_ask or mf_wdecide), or plan_frame row 1's first frame-dependent row; a sibling of [FACT-READS] (declared, checked consumers): fold into it if [FACT-READS] builds first
  refs: docs/design/memfn/plan_frame.md §7 Q16 (lane/memfn-s1design); memfn window.c's "every pcrec caller turns -1 into pcrec_ctx_fail"
  Rule: every pcrec PURE ask (mf_ask or mf_wdecide) on a site pcrec also defines states that define's frame and hooks, is loud on -1 (pcrec_ctx_fail), and is held to the define by one trace-build compare; §6's per-ask loud-check rule retires into it.
- [FACT-READS] STATE:not-started — declared, checked fact consumers: who reads which fact, when, with what effect
  filed: 2026-11-12 Frank
  status (2026-11-12): inventory + three-layer check design PROPOSED rev 0 (lane factdeps): 60 consumers / 95 asks; extends cand_nodes[] (facts column) and facts.def (domain column), no parallel table; 11 units R0-R10
  next: the FOUNDATION section of the combined [COND-FAMILY] + [ENG-TDFA] plan, written after the current sets (D194 addendum); design review before any build go
  refs: docs/design/fact_consumers_inventory.md; docs/dev/lanes/factdeps_report.md; src/facts/facts.def; reviews 2026-11-12-r1-s1, 2026-11-12-r2-reqpast
  Frank 2026-11-12: "formalizing these dependencies ... formally, and via a coded mechanism, be checked"; layers "when writing, then at compile time, then with trace"; debug run time for both the compiler (refusal on an undeclared/early read) and the generated matcher (--harness=verify-proofs: each fact-justified removal also checks its fact). Tonight's three silent incidents (stop asked before the seek; asked = control flow; 2^40 sentinel across the kit seam) each become loud in at least one layer. Side finding: VM vs DFA routes define minimum width two ways (filed in the memo).
- [ENG-COUNT] STATE:not-started — large bounded counts on the DFA side
  filed: 2026-08-29 Frank
  status (2026-08-29): not started
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: tests/resource; decisions D45 D77 D137; known_issues K7 K41
  framing (Frank 2026-11-11): a DFA is a tool, not the whole solution: above some count threshold a loop over a small DFA beats the fully unrolled DFA (`[a-z]{0,30000}`); that threshold is the measurement this row waits for, and it is what options (a) and (b) below would be sized against.
  (Frank, 2026-08-29 ~00:5x, forty-fourth session: "I'd like an unscheduled plan item to look at options for these forms but right now I'm not sure it's worth it as they seem pretty edge case and there is more profitable ways to spend time"). UNSCHEDULED, not on the loop's queue; opens only on a measured need. THE FORMS: a huge bounded repeat that the DFA engine can only express as states — `[a-z]{0,30000}` is 30,001 states by nature, `a{0,25000}`, `a{0,20000}`; today the tests/resource K7 pin guarantees they COMPILE within D45's budget (a robustness fixture, not an endorsement), and r41 S1 (2026-08-29) priced them for the first time against a mechanism — [ENG-ABS]'s optional anchored machine added +46 % compiler CPU on exactly these shapes (24.3 → 35.9 s on `[a-z]{0,30000}`) and its artifact 1.32 → 1.98 MB, answered by giving the optional machine its own state ceiling.
  THE VM SIDE ALREADY HAS THE LOOP FORM: the bounded-repeat COUNTER RUNG ([ENG-BREP]/counter-K — one body copy per K iterations + a trailed counter), with [ART-SIZE] STEP 2 choosing K by size and [ENG-CLAMP] the deferred per-quantifier downshift. OPTIONS TO LOOK AT when this opens (no design here): (a) a SELECTION rule on repeat magnitude — above a measured count, a pattern whose size IS a bounded repeat is routed to the VM counter rung rather than a giant table (a selection outcome, stamped, on the [SEL-1] shape); (b) a hybrid COUNTING form — a DFA for the body plus a counter (a counting automaton), the general form, sized against the same size term [ART-SIZE] built; (c) leave it: the shapes are edge cases, the caps and the K7 pin bound the cost.
  MEASURE FIRST (D77): how many real patterns (bench, corpus, the K41 fuzz population) have a DFA-side count above the candidate threshold, and what they cost in states, bytes, compile CPU and throughput on both engines today — the number that would trigger (a) or (b). Related: [ART-SIZE] (the size term and the caps), [ENG-BREP]/[ENG-CLAMP] (the VM counter), tests/resource (the K7 pin), r41 S1.
- [ENG-CLAMP] STATE:not-started — deferred per-quantifier K downshift (bottom-up subtree-product pass)
  filed: 2026-08-16 Frank
  status (2026-08-16): not started
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: docs/design/counterk_impl/; tests/vm/run_vm_tests.sh; decisions D47 D137; known_issues K22
  the DEFERRED per-quantifier K downshift (Frank, 2026-08-16, twenty-seventh session: F-1 ruled strict-§4.5 on the R25 panel — decisions.md D47 ADDENDUM has the full ruling and rationale). Charter: the binary tractability clamp (K = the constant, or 1 — never an intermediate value) computed by a BOTTOM-UP SUBTREE-PRODUCT pass, so that small-count nested towers (K22's family: every count below K, blowup from depth) COMPILE instead of hitting the interim product guard's fast refusal.
  Seeded work, already committed on the counterk lane and carried at docs/design/counterk_impl/: the respecified algorithm, the clamp_arith.py arithmetic probe (towers d=18/30/35/40 collapse to product 2 under it; carries the {1,2} tower as a MUST-STILL-REFUSE row), and two findings that are this row's design constraints — the PRODUCT rule is the right mechanism, not the body-contains-a-repeat shape rule (which over-clamps `(a(b|c)?){0,4000}`), and the {1,2}-tower residual needs the mandatory+optional phases merged into one loop with a runtime ctr>=m test. Opening this row is a Frank event and REQUIRES amending eng_brep_design.md §4.5 (a fresh ruling — that is the point of the deferral); until then K is one per-artifact constant and the interim guard's refusal is the ruled behavior for the tower family.
  When it lands, tests/vm/run_vm_tests.sh's K22 block inverts (refusal -> compiles-and-runs, refusal re-pinned under the deny flag) per R25 C1's rewrite plan.
- [ENG-LOOK] STATE:not-started — lookaround by product construction in the DFA engine
  filed: 2026-09-29 Frank
  status (2026-09-29): STEP 0 DELIVERED 2026-09-29 (lane lacens2, docs/dev/eng_look_census.md): 98 fixed-width k=2-4 occurrences (72 from one boundary-matrix file). Lookbehind grows 2-3 → 3-10 states; state count is NOT the blocker.…
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: docs/dev/eng_look_census.md; decisions D6 D27 D137 D193; [COND-FAMILY] (umbrella)
  2026-11-10 (owner, D193): SPEED leads the family, so this row is the family's first piece (the shared checker product, first (start, read) row = capture-free lookarounds), after a re-count of its census and [CTX-PREFILTER]'s (both predate [UCP] U2); D77/D153 still gate the build. The group-0 fixed-context form reduces to lookaround context here.
  (chartered by Frank, 2026-08-23 13:5x, on the manager's analysis; Frank's framing: "my concern is unnecessary special handling code and duplicate code paths. Ideally we implement this in such a way that it produces the 'best' possible code while not actually knowing about the special assertions it's implementing … is the one character optimization the best form, or merely one that works for the immediate need?" — it is the minimal instance, not the form). THE FORM: a lookaround over a regular body is a constraint on the SUBJECT, not the match — `(?<=L)` at p ⟺ subject[..p] ∈ Σ*·L, a property of text the forward scan has already consumed; `(?=L)` at p ⟺ subject[p..] ∈ L·Σ*, the same property for the REVERSE scan.
  MECHANISM: the PRODUCT of the main automaton with each assertion body's recognizer (Σ*·L forward; reverse(L)·Σ* in the reverse machine), folded in during determinization so an assertion is a predicate on the product state; bounded lookahead in the forward pass as a k-byte delayed acceptance; unbounded lookahead in the forward pass DROPPED (superset — sound for end-finding) and resolved in the reverse pass or by the VM; the context seeded from the bytes before startpos by running the component over the prefix (mechanism 4 generalized).
  TODAY'S assertions machinery (assertions_ design.md waves B/C: the previous-byte context bit in the state identity, the class-indexed accept table, mechanism 4) IS this construction for one-class bodies — it becomes an INSTANCE, then gets DELETED once DD-11 rebinds \b/(?m)^/(?m)$/\Z to their lookaround definitions and the identity gate proves the product's artifact byte- identical (or measured-equivalent) to the hand-built one; where it is not, that is the optimizer's next target, never a reason to keep the special code. REACH: every bounded-length regular-body lookaround becomes DFA-eligible — `(?<=foo)bar`, `(?<!\d)\d{4}(?!\d)` — not the four assertion spellings only. MEASUREMENT FIRST: state growth — wave B measured the one-bit context's composed worst case at 38,009 states against the 32,000 cap; the product with larger components is not free.
  Size the component automata on (a) the expanded assertion corpus ([M6.6.1]'s substitution driver) and (b) the real lookaround population from the PCRE2 testdata and the D27 corpus; the construction ESTIMATES BEFORE COMMITTING and DECLINES to the VM past the caps ([ENG-CUT]'s shape). SEQUENCE: after [M6.6] ships the VM semantics (the VM stays as the exact verifier and the engine for captures/backrefs inside bodies); design gate with a D6 panel; the expanded-corpus three-way self-oracle is this row's acceptance test as well as M6.6's. The hybrid's prefilter soundness argument (dropping lookarounds = superset) is M6.6's to state and this row's to exploit. NO one-character fold ships anywhere — Frank's ruling: it is the duplicate path.
  2026-11-06 (Frank "Yes"; manager): shares ONE product construction with [POSTFACT]'s `~`/`!~` (family C, algebra over sets of strings); whichever builds first builds it for both.
- [ENG-CUT] STATE:not-started — the full cut construction: replace A_ATOMIC with a cut-free sub-automaton
  filed: 2026-08-22 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-22): not started
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded; FIRST PIECE (r376 F4): a cut over a body with one way to match IS that body (`(?>abc)d`, `(?>)` select the VM today), in `pcrec_discharge_atomic`; trigger: a count in the corpora
  refs: src/ir/dfa.c; docs/dev/optloop/cycle1_analysis.md; decisions D4 D50 D67 D77 D137
  THE FULL CUT CONSTRUCTION (chartered by the [M6.4.1] design, atomic_groups_design.md §5.5, 2026-08-22; plan row added at the design's merge per R31 D4): replace `A_ATOMIC(X)` with an equivalent cut-free sub-automaton — run X's own priority-first-accept determinisation to fix, per entry state, the single endpoint the cut commits to, and splice that deterministic prefix into the enclosing machine (the primitive is src/ir/dfa.c's priority prune). Plugs into engine_m4.md §5.2's `discharge` socket and therefore BUILDS that socket's plumbing FROM SCRATCH: [TOUR-5] (2026-09-20) DELETED the scaffolding under D77, because since [M4.6] shipped the socket (2026-08) nothing registered a hook and the rewrite arm could not have served one anyway — it set a local `rewrote` flag without ever publishing a new root, which is the live defect in unused code this row used to cite.
  So this row now owns the analysis fixpoint, its round bound and the root-publishing path as well as the hook body; engine_m4.md §5.2 keeps the design record. D67's contract still applies: output born ANY_ENGINE, copied nodes keep stamps. SIZE ESTIMATE (analytic, unmeasured on real patterns): worst-case exponential, `|D(X)| × |D(rest)|` states against PCREC_MAX_NFA_STATES and the 32,000/10,000 DFA caps — the rewrite must ESTIMATE BEFORE COMMITTING and DECLINE past the cap; a declining rewrite falls back to the VM, i.e. to module atomic-groups. What it buys: capture-free atomic patterns from VM to DFA — the population is the cut-changes-the-language class MINUS what the free discharge rescues, and it is UNMEASURED on real inputs.
  EVIDENCE GATE (D50's shape, confirmed by the manager 2026-08-22 under the autonomous-run grant): build when a [BENCH-1]/[ENG-PGO]-class customer exists; the measurement that would open it earlier is that population's size and throughput gap on a real corpus. (gate re-pointed 2026-09-22: [BENCH-1] folded into [OPTLOOP]; a qualifying customer is now evidenced by an [OPTLOOP] cycle's analysis, e.g. docs/dev/optloop/cycle1_analysis.md, rather than a standing BENCH-1 worklist) The day it lands, H4 (the match-here entries' rule) is REOPENED (design §4.4 H5), and the lowering must never ignore atomicity (registry.c:615-622's named trap; sabotage S91).
- [OPT-A] STATE:not-started — algorithmic search optimization (rare-byte pick, memchr2/3, multi-byte literal search)
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-10-13): origsurvey: dfa-hat `\b(true|false|null)\b` = 38.6% of R17-b's ALPHA loss; {f,n,t} lands ~30x more than a prefix window. Frank: the origin may be a SUPERSET class window ([fnt][rau]...); no reverse walk needed
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: docs/design/plan_row_bodies/OPT-A.md; decisions D21 D86 D137
  WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): C2 (literal / literal-set search, one-byte filter; 11 cells, 30 engine-cells, loss mass 23.4 of 58.2): json-constant `\b(?:true|false|null)\b` large vs x25.1 / rust x20.9 (53% of its instructions in the scalar start loop); dbnames vs x16.0; union-select jit x9.5 / rust x4.9 / vs x2.3; foo|foobar rust x6.4; file-ext-order rust x3.5; keyword-prefix-order rust x3.2; sleep-benchmark vs x3.2; github-pat rust x3.0 (rare-byte prior picks `_`, dense in query strings); router-prefix-order rust x2.1; slack-webhook vs x1.8. Suggestion 1: ONE multi-position byte-set filter, read with [MEMFN-PAIRSTOP], [MEMFN-PAIRSIMD], [CAND-SPAN], [OPT-SIMD] and kit request R-53 (memfn/docs/requests.md). Not scheduled (owner: stay on plan). docs/dev/lanes/lossread_report.md.
  ALGORITHMIC search optimization, research is part of the work (pcrec is open source and pulling from other open-source engines is the point: survey before hand-tuning): rare-byte prefilter selection (ripgrep/Hyperscan pick the RAREST byte by frequency; pcrec chooses memchr only at exactly one escape byte, else a bitmap), memchr2/memchr3, multi-byte literal search (Two-Way/Boyer-Moore/memmem) instead of scan-to-a-byte-then-step, a Teddy/SIMD multi-pattern prefilter, reverse-inner and suffix literal selection, shift-or/bitap, and more (the leads in D21; full list in the full text). CROSS-NOTE 2026-08-30 (with [OPT-VMLIT]'s probe): gcc never inlines memchr — every emitted memchr is a PLT+ifunc call — so at HIGH anchor density the per-candidate call overhead is a real term in that 0.38-0.56 ns/B figure; STEP 0 should separate call overhead from scan cost before any SIMD design.
  FULL TEXT (long-form charter and history, moved 2026-10-12): docs/design/plan_row_bodies/OPT-A.md.
  EVIDENCE (2026-12-15, fact lane jitloss, docs/dev/lanes/jitloss_report.md; owner "syntax-jit-losses: yes"): 15 of the 34 syntax@0.2 large cells lost to pcre2-jit (b159) are search cost: 13 memchr on a FREQUENT first byte (3.8% density, 54-76% of cycles inside glibc memchr, restarted per candidate; 0.44-0.87 vs JIT 0.23-0.5 cyc/B; includes all five lookaround patterns), 2 a DFA table loop with no skip (alt-two, alt-nested, 3.8-4.2 vs 1.4 cyc/B). Same shape as [FLIP-LOSSES] (1). The rare-byte pick and memchr2/3 are this row. (Another 5 of the 34 are VM-route cost, [ENG-DIRECT]'s shape: qnt-poss-quest, grp-atomic-alt, bak-k-named, bak-2, mod-j-uc; 13 are marginal, x1.04-1.57, 11 not reproduced.)
- [OPT-NEG] STATE:not-started — negated-class scan bodies for axis I (`not-equal`, `not-in-small-set`)
  filed: 2026-09-02 Frank
  status (2026-09-02): not started
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: decisions D77 D82 D137
  WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): C4: a negated class run (`.` = `[^\n]`, the `(.*)$` tail of logparse-atomic-removed, vs x18.7) is walked by a bitmap test per byte (12 instr/B); suggestion 3 proposes it as `memchr('\n')`. Scheduled-able sibling of the owner-UNSCHEDULED [PRIME-SPAN] / [SPAN-ISEL]. Not scheduled. docs/dev/lanes/lossread_report.md.
  (FILED 2026-09-02 by Frank, fiftieth session, "apropos of nothing": "we do scans for chars, and classes separately. But do we check if the class is a single reverse like \N which we could scan as 'does not equal'?" — ANSWER, read off emit_dfa.c:4424: NO. Axis I's scan bodies are exactly TWO — `range` (a contiguous byte range; a positive singleton is a width-1 range) and `bitmap` (a 256-entry table walk) — so every NEGATED class (`[^,]`, `[^"]`, `\N` = `[^\n]`, `[^"\\]`) scans through the bitmap today, one table load per byte.
  OPTIMIZATION column, an axis-I addition under D82 (a new live-candidate body object, its own stamp value, deny/force flags, answer-identical): (1) `not-equal` — the complement is ONE byte: the edge's loop test is `b != c`, and for the UNBOUNDED run (`[^x]*`) the whole scan IS `memchr(x)` (the prefilter's DFA_PF_MEMCHR shape, :2451, applied to the edge body — find the first excluded byte); (2) `not-in-small-set` — the complement is 2-4 bytes: `b != c1 && b != c2` (or a switch), no table. D77 MEASUREMENT FIRST: a census over the corpus + the bench's four sets of scan chains by COMPLEMENT SIZE of their class (csv5's `[^,]*`, kv-quoted's `[^"\\]`, log fields), and one hand-twin timing of `[^,]*` as memchr vs bitmap on a long line. Sits on axis I only — no change to the chain criterion or the edge emission; queued with [OPT-EDGE] (same file region) and shares its census.
  CROSS-NOTE 2026-09-02: a candidate ISLAND BODY under [ENG-ISL]'s VM-in-DFA framing once [OPT-EDGE] triggers it — build it as an island shape shared by both engines, not as a DFA-only edge kind.
- [OPT-ALTHASH] STATE:not-started — A k-BYTE BLOCK HASH FOR WIDE ALTERNATIONS
  filed: 2026-09-02 Frank
  status (2026-09-02): not started; FILED 2026-09-02 ~16:4x by Frank, fiftieth session — explicitly NOT folded into current work: "one strategy for large alternations might be a partial hash table. Grab say four chars and look up state for dfa or something for vm."
  trigger: (D77) altwide@0.2's measured curve for the DFA route against width (today FLAT to 256 — the determinized trie is already O(1) per byte; the block hash buys a constant factor in bytes-per-step…
  refs: decisions D77 D137
  WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): C5: datefinder (~990 branches, VM, `RX_VM_ALT_ISLANDS 0`) loses to rust x9.96 / jit x2.2 on the large regime; this row's trigger (the DFA route's curve against width) is the size-capped DFA/hybrid side, see [FIT-RUNG-ORDER] and [ENG-ISL-S2]. Witness only. docs/dev/lanes/lossread_report.md.
  instead of walking a trie one byte per step at the fan-out, hash the next k bytes (k≈4) and look up (DFA) the state reached after consuming the block, or (VM) the surviving branch — the Wu-Manber block-hash idea applied at the alternation's head, a k-stride transition where the automaton's fan-out is widest.
  Design notes recorded at filing, not answered: (a) soundness on the DFA — a k-block lookup is exact only when the k bytes are fully consumed from that state with no accept or view inside the block; states with an accept within k steps, and positions with fewer than k bytes left, take the per-byte path (the same head/fall-through splice the scan edge uses); (b) priority is the DFA's already (determinized from nfa.c:192's priority-preserving trie), so the DFA side inherits it; the VM side must map a block to the FIRST branch in alternation order among those whose prefix matches, which the trie's rule-1/rule-2 partitions give; (c) the table is a perfect hash over the trie's depth-k prefixes (size = distinct k-prefixes, not 256^k), a miss = dead (DFA) or no branch (VM); (d) relation to the island framing: this is a THIRD dispatch shape beside the first-byte switch on [ENG-ISL] — the switch wins at small fan-out, the block hash where the fan-out at depth 1 is small but the prefix set at
  depth k is large (dictionary-shaped alternations: srt/pfx3/w-N above a few hundred). TRIGGER (D77): altwide@0.2's measured curve for the DFA route against width (today FLAT to 256 — the determinized trie is already O(1) per byte; the block hash buys a constant factor in bytes-per-step, not a complexity class) and for the VM route under the bigcap axis where the trie dispatch would leave a fan-out too wide for a switch. No measurement owed until Frank opens it.
- [OPT-VMLIT] STATE:not-started — literal-run super-instruction in the VM
  filed: 2026-08-30 (first appearance in plan.md, git; author unrecorded)
  status (2026-10-12): not started; RECONCILED 2026-10-12 (plclean): largely DELIVERED as [OPT-LITSCAN] S2a (exact run = one P4 compare, abi 41; L>=3 floor abi 43) and owned there; the row stays for history.…
  trigger: PARTIALLY MEASURED 2026-08-31 by [OPT-5] STEP 0: literal words are one-byte-per-label consume chains in the emitted C, never memcmp; worst-case ctx subject l-03 costs ~2x a fast-resolving one (a bound, not a percentage).
  refs: docs/design/plan_row_bodies/OPT-VMLIT.md; decisions D137
  (Frank, 2026-08-30, from reading VM output: 'there was testing what was essentially a string via full steps. wouldn't it be quicker to do a string compare at that point? for sure possessive'): collapse consecutive literal nodes into one memcmp-class comparison (fold-compare under `i`); sound for ANY literal run, not only possessive. TRIGGER PARTIALLY MEASURED 2026-08-31 by [OPT-5] STEP 0: literal words are one-byte-per-label consume chains in the emitted C, never memcmp; worst-case ctx subject l-03 costs ~2x a fast-resolving one (a bound, not a percentage). A second population found on capability@0.1: 5 VM-route losing match-regime cells with a literal run >= 4 (the three wild-secrets-* patterns, prefilter already hybrid). OWED to open it: the bench pass on the row's own cells at the current pin (or the github-pat hand-patch re-time).
  FULL TEXT (long-form charter and history, moved 2026-10-12): docs/design/plan_row_bodies/OPT-VMLIT.md.
- [OPT-B] STATE:not-started — profiled code-level optimization, only after OPT-A
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-13): not started
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: decisions D12 D13 D119 D137
  D13's correction says throughput here is dominated by transition PREDICTABILITY, so target branch behaviour and memory layout rather than instruction count. Every number under D12's rules and the R3.10 load guard 2026-10-06 CROSS-NOTES ([ARTREV] pilot report_pilot.md §5 item 8; CODEGEN-MICRO, flagged under D119 algorithmic-only, not loop leads): I9 (256-byte tables) has only stack evidence and `form_char_step0.md` recommends against the table form on size; I10 (counters in locals) measured NOISE, about +2%. Recorded here, no rows.
- [OPT-C] STATE:not-started — compile-time optimization, last
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-13): not started
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: decisions D137
  Must include what gcc does with our output, not only what pcrec does: after M2.8, gcc is the LARGER half (0.79 s vs 1.36 s at 3600 words) and M2.9's budgets measure only pcrec's
- [OPT-D] STATE:not-started — no-impact space savings in the emitted artifact (dedupe identical read-only data)
  filed: 2026-08-28 Frank
  status (2026-08-28): not started
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: docs/design/pf_know.md; decisions D76 D77 D82 D137 D142
  NO-IMPACT SPACE SAVINGS in the emitted artifact (Frank, 2026-08-28: "no impact space savings. Eg if the class bitmaps are repeated (ex forward and back dfa) then keep one copy"). Deduplicate emitted read-only data that is byte-identical across the artifact's machines — the byte-equivalence-class map / class bitmaps shared by a forward DFA and its backward (reverse-scan) twin, and any other table the emitter writes once per machine when the contents coincide — so one copy is emitted and every machine's accessor block points at it. SCOPE: artifact SIZE only; answers, stamps and the match API unchanged (answer-identity gate + `make test-axes` are the controls); runtime cost must be ZERO, proven the [ENG-FORM] way (objdump of the hot loops + timing within spread — D82), since a shared table is the same load either way.
  The [ENG-FORM] representation objects are the natural site: dedup is a SELECTION over the candidate lists (a table candidate that resolves to an already-emitted twin), not a special case in a machine's emit path (memory `pcrec-general-mechanisms-not-special-cases`). Measure first (D77): a census of emitted tables per artifact over the corpus — how many bytes are duplicates, on which patterns — names the win before the code; a change to the emitted scaffolding is an abi bump with its four sites (D76).
  Low priority; queued behind the bench-gated rows EVIDENCE (D142, [PF-KNOW] Q2, docs/design/pf_know.md §8.3): the forward and reverse `byte_class` maps coincide on 59 of 59 hybrids that carry both machines (the other 15 are start-pinned and have no reverse machine): 256 B each, 15.1 KB over the population — the real table prize; sharing the DFA prefilter's class partition with the VM's bitmaps (refines 114 of 118) is refuted on benefit (~3.4 KB corpus-wide at two dependent loads per test).
- [XART-TABLES] STATE:not-started — cross-artifact table sharing
  filed: 2026-09-28 Frank
  status (2026-09-28): not started; FILED by Frank 2026-09-28, eighty-fourth session, D125: filed, UNSCHEDULED; trigger: the first LARGE GENERAL table ships in emitted artifacts — e.g. a Unicode class via [CLS-TREE] or [UCP]
  trigger: the first LARGE GENERAL table ships in emitted artifacts — e.g. a Unicode class via [CLS-TREE] or [UCP]
  refs: decisions D125 D137
  when several pattern artifacts linked into ONE program each reference the same large general table (a UTF class like \p{Xwd}, a fold table), it should be LINKED ONCE, not once per artifact. [OPT-D] is the within-artifact sibling (forward/reverse DFA twins); this is across artifacts. Constraint that shapes it: every artifact stays SELF-CONTAINED (no runtime dependency on pcrec, APPROACH.md) — so the mechanism must dedup at LINK time rather than move the table into a support library.
  Candidate shapes to evaluate then (not ruled): content-hash-named symbols emitted as COMDAT/weak/`selectany`-style definitions the linker folds (gcc `__attribute__((weak))` or a `.section .rodata.<hash>,"aG",…,comdat` group; darwin's equivalent is `weak_definition` coalescing); an opt-in shared-tables TU (`pcrec --emit-tables`) for callers who prefer one; linker ICF as a non-answer (it folds code, not generally rodata). Questions for the design: symbol naming stability across pcrec versions/abi (a hash of CONTENT + table-format version, so two artifacts from different pcrec builds only fold when truly identical); static-library and shared-object behaviour on both platforms; how the size log / [ART-SIZE] should count a shared table (once per program, not per artifact).
- [ART-VMCTX-START] STATE:not-started — the VM hat keeps a leading context assertion as a previous-byte predicate
  filed: 2026-10-06 filer not recorded
  status (2026-10-06): not started; FILED 2026-10-06, [ARTREV] pilot report_pilot.md §5 item 4 / I5; UNSCHEDULED; SEQUENCED AFTER START-SET stage 3, BATCH WITH [ART-POSS-ARMS]
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: decisions D137
  Evidence: a_L1 -22.3%, b_L1 -22.9% (two reviewers agree), 0 repairs, dense/sparse WIN; stacks adding resume/restart reach -80.0% / -73.7%. Population: 2 bench (`doubled-word`, `dup-param-detect`) / 1 corpus; both already take `first-class`. Cost S-M / risk L-M, an abi event. Same `dfa_pfs[]` table stage 3 edits, hence the sequencing; whether it still pays on top of [ART-POSS-ARMS]'s frameless form is unmeasured.
- [ART-TRAIL-ELIDE] STATE:not-started — untrailed RX_SET where every read is dominated by a write in the same attempt
  filed: 2026-10-06 filer not recorded
  status (2026-10-06): not started; FILED 2026-10-06, [ARTREV] pilot report_pilot.md §5 item 5 / I7; UNSCHEDULED; ranks after [ART-POSS-ARMS]
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: decisions D137 D153
  UNTRAILED `RX_SET` where every read of the slot is dominated by a write in the same attempt and no frame is live across it. Evidence only as stacks: b_L3 -41.6% vs b_L2 -35.4% (+6 points), a_L3 -50.9% vs a_L2 -34.8% (+16 points, but a_L3 also restructures the attempt); the isolated increment is NOT measured. Population is an UPPER BOUND, the dominance fact being uncounted: 66 bench / 1,454 corpus with `RX_SET`; frameless 27 / 623. changes-giveup-surface (294,884 repairs; the trail FRAMES give-up goes): spec hunk limits.md §3.2 / §5. Cost M / risk M (a dataflow fact, two `RX_SET` spellings). STEP 0: its own census of the dominance fact. Algorithmic. ROUND 3 rank 3a-3 (D153): runnable now, SEQUENCED after [ART-POSS-ARMS]; no remodel overlap (VM trail).
- [POSS-CALL-COPY] STATE:not-started — PER-CALL-SITE POSSESSIFY VERDICTS
  filed: 2026-10-07 Frank
  status (2026-10-07): not started; FILED 2026-10-07 by Frank's ruling D154; UNSCHEDULED; D77: build when a measurement shows the cost
  trigger: a bench or corpus cell where a lost possessive mark in a spliced call target costs past the floor.
  refs: decisions D77 D137 D154; known_issues K93
  K93's fix (lane/k93fix, D154) gives each called group's body ONE verdict under its lexical context JOINED with every call site's, so a repeat is possessive only if safe after all of them. Frank's design recovers what that gives up: a non-recursive call is a call to the group's TEXT, each SPLICED copy gets its own verdict against its own follow (so `(a+)b(?1)a` keeps `a+` possessive at its lexical site while the `(?1)` copy stays greedy); bodies that stay SHARED (recursive, or linked by the splice budget / -fno-splice-calls) keep the joined verdict. Constraints (Frank): NO copies beyond callgraph.c's own splice decision; -fno-splice-calls keeps one body (the size lever). Shape: possessify runs per spliced copy, or splicing moves ahead of possessify (select_engine.c:1115 vs callgraph.c).
  TRIGGER: a bench or corpus cell where a lost possessive mark in a spliced call target costs past the floor. Population at filing: 0 bench movers (12 call patterns), 1 corpus mark lost (nocaptures.rxt:76, answer-identical). Sequencing: after K93 merges; [ART-POSS-ARMS] widens the same verdict, so whichever lands second re-derives.
- [POSS-CTX-TABLE] STATE:not-started — POSSESSIFY'S PER-KIND ANALYSIS AS ONE TABLE
  filed: 2026-10-07 lane possarms2
  status (2026-11-20): TRIGGER FIRED by lane/k147fix (a per-kind possessify edit); `first_eval(q, a, text)` IS the READER field proposed here (r64 HOUSE-8). Remains: gk_build/pss_walk/item_first tables. Filed 2026-10-07 (possarms2); UNSCHEDULED
  trigger: the next per-kind possessify edit after [ART-POSS-ARMS] lands.
  refs: src/opt/possessify.c; scripts/emit_sweep.py; decisions D6 D137; known_issues K93
  `src/opt/possessify.c` answers "what does node kind K contribute" in three per-AKind switches (`first_of`, `gk_build`, `pss_walk`) plus the `pss_verdict` ladder, the K93 CallCtx join and the atomic discharge's survey consumer; [ART-POSS-ARMS] adds a fourth fold (A1's continuation) and [POSS-CALL-COPY] / the `verbs` tripwire would add more — past the ~3-member threshold (memory pcrec-forest-for-trees).
  Shape: ONE context record {follow, may_end, encl, left, READER} (A1's P is `left`; READER names which of `first_of`'s two questions is asked -- "the next character at a POSITION" (the retreat-exit readers; a gate narrows it, non-nullable) or "the first character of a TEXT" (arm B's capture fact; a gate is (nothing, nullable)) -- added 2026-10-07 by [ART-POSS-ARMS] rev 2.1 [r2.1 N1], the A0+B miscompile one reader getting the other's answer) and ONE per-kind rows table indexed by kind with a static count assertion, so -Wswitch's exhaustiveness alarm (mrl.c's rule) survives. NOT built ahead of the arms (they build on today's shape with table-shaped primitives). A ZERO-MOVER refactor, gated on per-pattern `possessify marked/total` over corpus+bench plus scripts/emit_sweep.py identity (0 movers). TRIGGER: the next per-kind possessify edit after [ART-POSS-ARMS] lands.
  Cost S-M / risk M (possessify's refutation history: U1, U2, the lazy conjunct, K93). Remodel overlap: possessify.c only.
- [ART-CTX-TRIO] STATE:not-started — three hit-dense wins held: ART-HYB-COUNTED, OPT-3-RUNEND (a) generalised, ART-LAZY-FRAMELESS
  filed: 2026-10-06 filer not recorded
  status (2026-10-12): not started; HOLD, FILED 2026-10-06, [ARTREV] pilot report_pilot.md §5 item 7; STATE tag added 2026-10-12 by plclean: the first gate, START-SET stage 3, has LANDED (8148e034); the bench-weight gate is open
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  [ART-HYB-COUNTED] (I14, LOSS), [OPT-3-RUNEND] (a) generalised (I13, NOISE), [ART-LAZY-FRAMELESS] (I15, NOISE): each wins on the hit-dense subject (+47% / +6% / +21%) and none wins the fail/syslog cell. Do not build until START-SET stage 3 lands (the L1 skip hid them) AND a bench cell weights hit-dense text. Populations 5/0, 7/7, <=5/<=54.
- [TIE-ALIGN] STATE:not-started — run reader tie (RIGHTMOST) vs prefix_k pick (LEFTMOST): 48 artifacts left run-pinned
  filed: 2026-09-29 lane rpfloor
  status (2026-09-29): not started; FILED 2026-09-29, manager, on lane rpfloor's finding; UNSCHEDULED
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: docs/dev/lanes/rpfloor_report.md; src/facts/facts.c; src/opt/prefix_k.c; decisions D119 D126 D137 D151
  [FIND-TIE] (72e3ae41) moved the run reader's data tie to RIGHTMOST (D126 Q4 consistency). But `pf_run_applies_common` (emit_dfa.c:5357) requires that pick to EQUAL prefix_k's independent cost-greedy offset pick (`pcrec_prefix_ksets`), whose tie-break stayed LEFTMOST. On tied-rate run bytes the two disagree, and 48 of 165 artifacts left the run-pinned prefilter (165→117; e.g. `(a)(bb)(ccc)`, `SS`, `\(\)`). The answers are identical, but the prefilter FORM moved, which FIND-TIE's mover census never measured. Question: align prefix_k's tie with the run reader (one tie rule across both readers — the general-mechanism reading of D126 Q4), or let the identity clause tolerate equal-cost ties. STEP 0: the bench speed of the 48 movers (run-pinned vs the form they took). Floor re-derived to 100 with this mechanism named (docs/dev/lanes/rpfloor_report.md).
  2026-10-06 RE-SCOPE ADDENDUM (decsurvey §4.2 = start_table.md §6 Q10; manager recommends, Frank to confirm): from "align the tie rules" to ONE LANDMARK-CANDIDATE RANKING WITH ONE TIE RULE, read by the run reader, the pin and `prefix_k`. The identity clause also fails WITHOUT a tie (`\d\dxyz`: rarity picks z@4, the cost model x@2), so aligning ties alone leaves that case. Deletes run-pinned's identity clause (N1/N2). A form mover (answers identical), its own abi event after the start-table fold's C7, gated on D119's bench bar. STEP 0 unchanged (the bench speed of the movers) plus a mover census of the non-tie population (D-4's utf8 families and the byte-arm `\d\dxyz` shapes). RULED YES by Frank 2026-10-06 (D151 addendum 3, start_table.md §6 Q10).
  DIRECTION: fits [PATFACTS] as ONE `PF_DERIVED` fact (facts.def: "a function of core facts and the byte-rate"); the run pin already lives in facts (`src/facts/facts.c:265` calls `pcrec_run_pin` with `pcrec_find_byte_rate`) and `prefix_k`'s pick (`src/opt/prefix_k.c`) is the outside re-ranker that creates D-4. STEP 0 READ (done): `prefix_k.c` reads no compile option, its inputs are the byte-rate and the `kset_walk` fact; if its cost model ever reads a compile option (the `--tune` dial) that effect enters via the fact's deny/input mechanism or stays outside facts as policy over the fact-provided ranking. A form mover, its own abi event after the fold's C7, gated on D119's bench bar. Cross-ref [PATFACTS].
- [CTX-PREFILTER] STATE:not-started — A LOOKAROUND LOWERS TO THE STRONGEST ONE-CHARACTER CONTEXT THE MACHINE CAN HOST
  filed: 2026-09-29 Frank
  status (2026-09-29): STEP 0 DELIVERED 2026-09-29 (lane lacens2, docs/dev/ctx_prefilter_census.md): 143 still-VM patterns carry a positive multi-char lookaround (only 6 bench-derived); 111/115 with a sound necessary byte are NARROW; the tightening is an INDEPENDENCE MODEL, not measured.…
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: docs/dev/ctx_prefilter_census.md; docs/dev/ctx_prefilter_joint.md; studies/ctx_prefilter_joint/; src/ir/nfa.c; docs/dev/lookaround_census; decisions D77 D137 D153
  Today (src/ir/nfa.c:690) every A_LOOK becomes N_EPS in the NFA. A lookaround pattern is VM-forced, so the only DFA built from it is the hybrid's PREFILTER, which is the lookaround-free superset: sound rejection and a sound span start, but the lookaround contributes no rejection power (and Vm.mrl_win stays excluded). U2's A_CTX node carries a one-character context set. The general rule: EXACT when the body is one character (U2, the real DFA); for a longer POSITIVE body, a NECESSARY one-character condition, in the PREFILTER ONLY (`(?=abc)` → next ∈ {a}; `(?<=xy)` → prev ∈ {y}; `(?=\d+px)` → next ∈ \d), which is still a superset, only tighter. Negative multi-character bodies imply nothing and stay N_EPS. It does NOT lift the mrl_win exclusion (span end is still not an upper bound).
  As a T3 row pair (the prefilter-only approximate row after the exact row), it is a first-match table with no special case. STEP 0 (D77, Mac, cheap): a census over docs/dev/lookaround_census (493) + the bench's VM-only lookaround patterns of positive lookarounds whose first/last-character set is NARROW, plus how many false candidates their prefilters admit today. Build only if the census shows a population whose prefilter would materially tighten.
  [2026-10-03 bench O-81 item 2: the lka-pos auto-vs-forced-VM divergence is CONFIRMED on the bench (auto slower at the two smaller throughput subjects, faster at the largest; lka-verb never inverts); the density framing stays untestable until a density-controlled subject pair exists (syntax's throughput subjects carry 3/6/27 matches on 64K/256K/1M) — see [BENCH-ASKS-PENDING].] ROUND 3 rank 3b-7 (D153): WAITS for refactor B [DEC-FALLBACK] (prefilter admission; Q16 ruled).
- [START-DENSE] STATE:not-started — the retry slot's adaptive rule carried to the VM-only and DFA-hat routes
  filed: 2026-10-06 filer not recorded
  status (2026-10-08): not started; FILED 2026-10-06, D153; ROUND 3 rank 3b-6, round3_selection.md; was GATED on [START-TABLE] C7, MERGED 2026-10-08 cf3ffaac, so the gate is OPEN
  next: selected by measurement when an [OPTLOOP] cycle opens (D119/D137); no row-specific trigger recorded
  refs: decisions D77 D119 D137 D153; known_issues K83 K85 K88 K90 K91
  (start_table.md §4.3), plus the first-position peel as one shared seek property: ONE row for K90 + K91 + [OPT-HYB-RESEED-POLICY] (its "halve, don't reset" disarm is the same block rule's tuning) and K83's anchored row once sized. One shared [MEMFN] request (the peel in `emit_req_handoff` is kit text after R4c) with backup B3 (K85 + [K88-HANDOFF-DENSE] + [REQ-HANDOFF-L1]). Evidence: our own round-2 regressions (VM hat quoted-delim dense +0.84 ns/B, `a(\w)\1` d33 +0.53, hit-at-0 short calls +14..+17 ns; DFA hat ctx-* +4.0..+5.9%, syslogbase +3..6%, per-call +3..+9 ns). Remodel overlap: refactor A + memfn. Never built as separate rows (general-mechanisms rule).
  [OPT-HYB-RESEED-POLICY] (FILED 2026-10-03 by lane rsform; folded here by D153; row removed 2026-10-12 by plclean, full text in plan_completed.md) = the re-seed machine's DISARM rule: one long gap resets `reseed_block` to 0, so a subject whose gaps straddle the class crossover (16 B frameless) keeps re-arming (qnt-poss-quest `a?+a` thr pays 350 re-seeds on t-64k, x1.086 against `-fno-hyb-reseed` under the call-free form, Mac scratch); candidate: HALVE the block on a long gap rather than reset it; MEASUREMENT NEED: a gap-distribution sweep (gaps around the crossover, bursty families, the gap64 keep-cells) on the post-[OPT-HYB-RESEED-FORM] text, never a guess (D77/D119). REMAINDER carried from the archived [OPT-FIRSTSET] (2026-10-12): the round batch gate — full mech, `make test-axes` of `-fno-start-set`, the K91 reading.
- [OPT-ENDTERM] STATE:not-started — TERMINAL END-VIEW TARGETS on exit-at-`n` machines
  filed: 2026-10-06 filer not recorded
  status (2026-10-06): not started; FILED 2026-10-06, D153, from the citations in K81 (known_issues.md:188), the archived [OPT-VEDGE] entry and docs/dev/lanes/vedge_report.md §4; UNSCHEDULED, FILED-not-scheduled per D77; cross-ref K81, which shares the view-edge site
  trigger: the growth diagnosis.
  refs: docs/dev/lanes/vedge_report.md; decisions D77 D137 D153; known_issues K81
  [OPT-VEDGE] (relax precondition (3), truncate the refused reverse head) fixed the run time but the size half needs a second mechanism. A state reached ONLY as an END view target is never stepped from, so its transitions and any family reachable only through them are dead weight. The vedge prototype (reachability walk over transitions and EOL links, clear transitions on END-only targets, merge those targets by accept signature) measured `cls-upto-4096\z` byte 476,963 -> 25,733 B and warned bench artifacts 143 -> 138 (the O-12 pair, `cls-upto-2048\z` utf8, `pw-8-64\z`/`prp-n\z` utf8 retire), but FOUR warned artifacts GREW (`unp-p-lc\z`/`prp-l\z` utf8 492,977 -> 783,246 etc.; undiagnosed, a size-cap-ladder rung choosing differently is the suspect) and it moves 35 corpus artifacts. Shape: its own deny bit, placed before `pcrec_minimize_dfa` so minimization does the merge.
  TRIGGER: the growth diagnosis. Round-3 overlap: shares the view-edge site with K81 (3b-8), so file/diagnose before K81 is designed.
- [LANDWALK-ALLACC] STATE:not-started — walk OUTPUT = every accepting start ascending per hit (r1 U1)
  filed: 2026-10-29 lane p1dsg2
  status (2026-10-29): filed from review r1's general form; not designed
  trigger: stage 2 ([LANDWALK-VM]) opens, or a bench cell in the `branches` row (ipv6, altwide/sfx-*) is a measured mover
  refs: docs/dev/reviews/2026-10-29-r1-landwalk.md; decisions D151; [LANDWALK] (closed parent, plan_completed.md)
  Exact without UNIQUE or G4 (every start the shipped loop could try for a hit is tried, in order), so `excl-cand` and `excl-lower` merge on the VM, and D151 add. 6's multi-branch admission (one common L, per-branch starts) falls out of one reverse machine over the alternation.
- [LANDWALK-WINDOW] STATE:not-started — walk SEED = the kit's window stream, not only a req literal (r1 U2)
  filed: 2026-10-29 lane p1dsg2
  status (2026-10-29): filed from review r1's general form; stage 1 already asks the hits as ONE window request (rev 1 D8)
  trigger: the kit's window request (R-21) delivers a candidate stream pcrec can read
  refs: docs/dev/reviews/2026-10-29-r1-landwalk.md; decisions D157 D161; [LANDWALK] (closed parent, plan_completed.md)
  The landmark becomes any kit window; pcrec states the facts, the kit chooses the method (D157).
- [LANDWALK-FOLD] STATE:not-started — fold the constant-width start rows into the walk as constant walks (r1 U4, C5)
  filed: 2026-10-29 lane p1dsg2
  status (2026-10-29): filed; the rows stay in stage 1 and the landmark walk declines where they are selected
  trigger: the [LANDWALK-CARD] intercept at width k within noise of `offset-set`'s / `end-minus-width`'s per-hit cost
  refs: docs/dev/lanes/p1dsg2_report.md; decisions D161; [LANDWALK] (closed parent, plan_completed.md)
  Candidates (D161 add. 17: specialised methods that replace the reverse walk): NEXT `run-pinned[-bounded]`, `offset-set[-bounded]`, the req-handoff rows; RECOVER `pinned`, `end-minus-width`, `landing`. Each fold deletes a special case (the benefit) and must be answer-identical.
- [LANDWALK-FWD] STATE:not-started — a landmark-seeded FORWARD machine over L.S replacing the anchored verify (r1 U5)
  filed: 2026-10-29 lane p1dsg2
  status (2026-10-29): filed from review r1's general form; not designed
  trigger: the [LANDWALK-CARD] hit arm shows the verify, not the walk, dominating the per-hit cost
  refs: docs/dev/reviews/2026-10-29-r1-landwalk.md; [LANDWALK] (closed parent, plan_completed.md)
  Lane evidence so far: the hit arm costs about 55 cycles more per hit than the miss arm (xo_fit.txt), against 40 + 7/byte for the walk; not yet a domination.
- [LANDWALK-VM] STATE:not-started — stage 2: the VM hat (dup-param x1.33-1.45 per line, off-bench)
  filed: 2026-10-29 lane p1dsg2
  status (2026-10-29): designed to stage-1 depth only; open items below
  trigger: locate_finish L3 landed AND a bench query-string cell exists for dup-param (r1 C2: acc-main is not a bench subject)
  refs: docs/dev/lanes/p1dsg2_report.md; docs/design/locate_finish.md; [GIVEUP-DIFF]; [LANDWALK] (closed parent, plan_completed.md)
  Open at its design: (r1 D6) place the VM hat as NEXT/FIRST rows, not LOCATE, which may remove the L3 dependency; (r1 D5) the VM-route stamp ruling (RX_VM_START_SCAN is NEXT's; RX_DFA_SCAN on a VM artifact means the hybrid's DFA); (r1 SIM-6) `excl-lower`'s own per-call price; the A1 witnesses (unique_rule.py) as its answer net.
  Rev 2 adds (r5): the net gains `((?:xy)?ab)=\1` on "xyab=aba" (UNIQUE's reach is one or more steps, SOUND-1) and keeps the hybrid witness `(?![a-z]*b)[a-z]+@x` (an erased prefilter body still declines); UNIQUE is decided on ML before the scan-edge pass (SOUND-3); `lmwalk_forms[]` (per-hit, lower-once, bot) is this stage's table (SLOT-11).
  K136 (the default VM gives up with PCREC_ERR_FRAMES on dup-param-detect over the bench query-string subjects) is not closed by this row: the landmark walk is a speed mechanism and would not lift the frame cap.
- [LANDWALK-EDGEPRICE] STATE:not-started — p48's priced one-state relaxation on the walk's loops, as its own follow-up (r1 D11)
  filed: 2026-10-29 lane p1dsg2
  status (2026-10-29): split out of stage 1 by review r1. Stage 1's measurement (p1build_report.md "Speed"): on 5b/acc-main the walk's edge (form `bitmap`) COSTS 1.9% instructions (79.57M with it, 78.06M under -fno-scan-edge), where the p1dsg twin's plain edge saved 2.4%
  trigger: (stage 1 landed dc6a40dfb) a card of its own shows the relaxation pays on the walk's loops
  refs: docs/dev/lanes/p48_report.md; docs/dev/lanes/p1dsg2_report.md; [LANDWALK] (closed parent, plan_completed.md)
  p48's SCAN_SITE_ROWS row 4 (split-exit, priced by k* about 2.3 B); D161 add. 17 makes edges the optimization inside the walk, and this row is that optimization's priced form.
- [LANDWALK-PRES] STATE:not-started — the walk's `dominated` PRESENCE drops a required-run pre-check that is cheaper on a no-match subject
  filed: 2026-10-29 lane p1build
  status (2026-10-29): measured, not designed: `[a-z]+@x` on acc-small (830 `@`, no `@x`, no match): the walk 556K instructions against main's run pre-check 425K (x0.77); 5b is not affected (its required run is the landmark byte)
  trigger: a bench or corpus cell where the walk's no-match subjects carry the landmark often and the required run rarely (the run longer or rarer than the landmark)
  refs: docs/dev/lanes/p1build_report.md; docs/dev/lanes/p1build_evidence/speed_instr_2026-10-29.txt; docs/spec/match_api.md §6.3.4 (`dominated`); [LANDWALK] (closed parent, plan_completed.md)
  The walk answers presence itself, so PRESENCE declines the whole-window pre-check (`dominated`), but the pre-check's run can be rarer than the walk's landmark; a priced PRESENCE rule (keep the pre-check where its run's prior is rarer than L's by the walk's per-hit cost) is the candidate, an admission change on PRESENCE, not on the walk.
  Generated-code reading (manager, 2026-11-01, emitted C of `[a-z]+@x` on both builds): main's run pre-check is memchr('@') + memcmp("@x",2) per hit, so it ALSO visits all 830 `@`s, at 2 bytes each. P1's walk, per `@`, first REWINDS over the whole preceding [a-z] run (reverse DFA), then re-scans it FORWARD with the verify DFA, and meets the non-`x` byte LAST. LEADING CANDIDATE FIX (no pricing, not the PRESENCE slot): before the rewind, test the bytes the pattern requires right after the landmark (here `x` at L+1, the same test main's pre-check does); a failed test costs one compare and moves to the next landmark. The `whole` = always/by-scan PRESENCE fix (p1prep) stays the alternative.
- [RUN-POS-SET-REST] STATE:not-started — required runs: the 2a census, 3m mixed-width affixes, the post-S2 measurement set
  filed: 2026-12-21 lane rowclose, split from [RUN-POS-SET]
  status (2026-12-21): none of the three is started
  next: 2a census first (scope: every encoding, classes of 3-128 members and alternation unions), then 3m
  refs: docs/design/plan_row_bodies/RUN-POS-SET.md; docs/design/alt_normal_form.md; docs/design/run_pos_set_stage3_readiness.md; [RUN-POS-SET] (closed parent, plan_completed.md)
  Post-S2 set (Frank 2026-11-13: "Once this framework is in there are a bunch of items that can be measured"): first item = inline rarest-byte find + in-place neighbour check vs main vs S2 on IPv4, dot-heavy and number-dense texts (memfn/docs/ideas.md 2026-11-13).
- [REQRUN-TRIGGERS] STATE:not-started — required run: two triggered notes (all-empty alternation cut, long-run handoff cost)
  filed: 2026-12-21 lane rowclose, split from [REQ-EMPTYCAT]
  status (2026-12-21): neither trigger has been measured
  trigger: a corpus count of all-empty alternations with a run mover; or a bench cell with a run of >= 16 positions whose time rose at R1
  refs: [REQ-EMPTYCAT] (closed parent, plan_completed.md: the notes in full, and the K50 rate-tie ruling); docs/spec/facts_listing.md
  (1) `a(?:\b|$)b`: an alternation whose every branch consumes nothing still cuts the run. (2) A long required run's handoff can displace a cheaper memchr scan; the fix is pricing the handoff against the scan it displaces, not a run-walk special case.

## Backlog
- [WALKER-GUIDE] STATE:not-started — under `-fcomments` the `^` walker's artifact explains tables it does not have
  filed: 2027-01-01 lane walkerfix, from review r453 F19
  status (2027-01-01): not started; older than the one writer (main prints the same words)
  trigger: the next change to the commented form's reading guide (emit_dfa.c, "READING THE TABLES"), or a user's report
  refs: docs/dev/reviews/2027-01-01-r453-walker-unit-c.md F19; [WALKER-RUNS]
  The guide speaks of table lookup, a reverse scan and three arrays; the state legend starts from `s0` alone, so it calls a state that the start at `search_from` or behind a newline enters "no path", and it marks no state as accepting whose end view alone accepts. Shape: choose the guide's text by the scan, seed the legend with every start, count the end views.
- [START-DROP-PAIRS] STATE:not-started — the one writer's start drops a needless case between any two neighbours, not only from the last back
  filed: 2027-01-01 lane walkerfix, from review r453 F20; one_writer_design.md section 11
  status (2027-01-01): not started; 19 patterns at the design, all with `\G`, one needless test each
  trigger: unit C of [WALKER-RUNS] has landed
  refs: docs/design/dfa_engine/one_writer_design.md sections 2 and 11; src/gen/state_code.c `pcrec_code_start`; sabotage S6108 (a case in front of one that asks the byte before is never dropped)
- [PROBE-RUN] STATE:not-started — a probe is a run of its own that `compile_fitted` asks for
  filed: 2026-12-30 main, from review r437 GENERAL-2
  status (2026-12-30): not started; the one-pass probe that borrowed the run's exits is out
  trigger: the next change that adds a probe, or an exit of an attempt, to the compile driver
  refs: K288; docs/dev/reviews/2026-12-30-r437-k286-code.md GENERAL-2; r435 GENERAL-5
  In: a factor, and whether the one-pass search is allowed. Out: fits or not. Its own end, rows and message, so no exit has to know that it is a probe. It removes `ST_PROBE` and the saved `late_*` refusal, and allows a probe with the fallback rows and at factors other than 1; with it K288 can close.
- [STATE-ORDER] STATE:not-started — does the order of the written states (walker, VM) matter to gcc or the CPU?
  filed: 2026-12-30 owner ("looks into whether the output order of the nodes of the walker code or the vm matters to gcc or the processor")
  status (2026-12-30): filed; a study, no build
  next: after unit C of [WALKER-RUNS] (the walker's text changes there): the same states in several orders, one variable changed; first ask gcc whether the object code moves at all, only then time what moved
  refs: [WALKER-RUNS]; [EMIT-ALIGN] (where code starts, another question); [ENG-PGO] and D83 (what a profile may be: analysis outside pcrec, a findings file in); [JUMP-TABLE]; docs/design/dfa_engine/one_writer_design.md sections 2 and 7 (lane/onewriter)
  ORDERS to compare: the first jump first (the shared writer's today); the state's number; the likely path in one line, each state's likeliest successor behind it; rare states and failure at the end; a random order as control. For the VM: pattern order (today) against the same.
  OWNER'S IDEA (2026-12-30, observation): "If we profiled a run by checking all nodes that were hit vs not then collocated the hits, it might help". So one more order: states hit on a sample text together, hottest path in line, the rest behind. Judge it on texts it was NOT profiled on, and on a text that takes the cold path. Compare with gcc's own `-fprofile-use` on the same artifact: the ceiling to expect.
  KNOWN: gcc lays blocks out itself, so an order in the C may vanish; one jump it placed otherwise cost 13 patterns 0.6 to 1.2 cycles a call (front2.txt); the same object code ran at 70 or 98 cycles by its place in memory. So: new placements each run, object code compared first, instructions and wrong guesses beside cycles.
  UNKNOWN: large machines, where the order may decide what shares a cache line; whether `__builtin_expect` or `cold` labels do more than the order; gcc's own time on 500 states and more.
- [VM-RUNG-TABLE] STATE:not-started — one rung table asked by the VM's price and its emitter
  filed: 2026-12-25 lane ceiling4 (review r363 C2)
  status (2026-12-25): "read from the rung that emits the test" is a comment, not a link: `vm_counter_tests_each` is called only by the price; the revdet, possessive and two frames arms write `.tested` by hand
  trigger: the next new rung, or a fourth "the price believed a test" finding
  refs: src/gen/emit_vm.c (vm_cost_rep, vm_rep, RepOwn.tested); known_issues K236; review r363
  One declared rung table (applies, emit, price, tested per iteration), asked by vm_cost_rep and vm_rep, which today keep two if-ladders. Unlocks: pf/pt and the second set of per-rung frames/trail formulas can then be derived from Hold.
- [ARCH-VOCAB-ROWTOKEN] STATE:not-started — arch-vocabulary detector has no rule for a mech row's family/REACH token
  filed: 2026-12-20 main admin (lane sabfile)
  status (2026-12-20): not started. tests/memfn/arch_blind_check.py scans mech-row prose; a row's declared SAB_FAMILY / SAB_REACH token is a required literal but the detector has no rule for it, so each new row needs an allowlist row: 26 rows added to tests/memfn/c4_allowlist.tsv in 14 days, 23 of them for that one cause.
  trigger: fired; first step = a declared-token rule in arch_blind_check.py (class exemption by the row's own SAB_FAMILY/SAB_REACH field, not per-row allowlist), then retire the per-row allowlist entries it covers
  refs: tests/memfn/c4_allowlist.tsv; tests/memfn/arch_blind_check.py (FILE-LEVEL EXEMPTIONS)
- [SUMLINT-ADDENDA] STATE:not-started — summary lint: compare every census row an `add. k` cite can mean
  filed: 2026-12-21 manager (r267 CHECKS-3)
  status (2026-12-21): filed; `add. k` reads only census id D<n>.a<k>, so a change in a twin, `#` or sub-addendum row is not reported
  next: in scripts/summary_lint.py `Tree.addendum`, compare every doc_census row whose id (`a<k>`, `a<k>#*`, `a<k>.*`) or written label matches k
  refs: docs/dev/reviews/2026-12-21-r267-adm1221.md
  Not a regression (the replaced regex stopped at the next opener too). Cases seen: D162.a4/a5 both labelled "addendum 4"; D168 add. 3 misses its two "addendum 3 note" blocks; D147.a8.1..3, D155.a4.1, D166.a1.1, D123.a3a by id list.
- [LEVER-RULE-CLOSED] STATE:not-started — the test lever rule holds by construction, not by inspection (r245 F19)
  filed: 2026-12-16 manager ([FLAG-DEMOTE] landing, review r245 F19 PLAN, flagfix3 residual)
  status (2026-12-16): not started. The rule is re-implemented in 5 places; 13 scripts still prefer an inherited PCREC_HARNESS (safe today: the mech matrix sets PCREC and PCREC_HARNESS together); 3 sites turn rc != 0 into a skip
  trigger: the next test adding a lever outside pcrec_run, a population shrink traced to a misroute, or the axes shard time being the CI long pole
  refs: docs/dev/reviews/2026-12-16-r245-flagcode.md (F19, F20); docs/dev/lanes/flagfix3_report.md; tests/lib/lever_bin.sh; [K37]
  NOTE: measured at landing: cloud axes shard 1 takes ~130 min on the branch (65 measured before); explain it here
- [UTF8-RESTART-CELLS] STATE:not-started — UTF-8 restart cell set (block points and landings inside a character; START0 SEEK)
  filed: 2026-12-11 manager (land1211c, from rd27rch's report, review r219)
  status (2026-12-11): not started; the scan-restart D27 corpus (tests/lookaround/d27_restart) does not cover RS-5 cells inside a multibyte character
  trigger: [CHECKERS] U3 step 4 default flip, or any change to the utf8 landing/seek emitters; ask first whether another corpus already covers it
  refs: docs/dev/lanes/rd27rch_report.md; docs/dev/reviews/2026-12-11-r219-rd27code.md; [CHECKERS]

- [CHAIN-VALUE-DEL] STATE:not-started — delete the scan-edge chain's dead value store (`accv = v` on re-probed arms)
  filed: 2026-12-05 manager (r173 ruling 3, STRUCTURE-1)
  status (2026-12-05): the store is KEPT and its value half UNWITNESSED (checkers.md (c) census row); it is dead on every form found, including the DEFAULT `tagged` site `(\s+)$` (`revend_dist = 3u;`, plant VC1), so deleting it moves default B3 bytes
  trigger: the next default abi event of the [CHECKERS] series (it rides that bump and its identity-gate re-pin; no abi bump is forced for a dead store)
  refs: docs/design/checkers/checkers.md (c) census, the scan-edge chain row; docs/dev/reviews/2026-12-05-r173-u2e2b4.md STRUCTURE-1

- [LOOK-MERGE] STATE:not-started — fold fixed-length lookarounds into the pattern: overlays merge, consumed text + start/end marks
  filed: 2026-12-04 owner, ruling lookbehind-merge: "I want this because I predicate is based on layering patterns on top of each other ... For any (reasonable) number of overlays. Also, I feel that intersection is another variation on this so they should be part of the same or related efforts"
  status (2026-12-04): unscheduled, nothing designed; owner example run against libpcre2: `c(?<=abc)y(?<=xabcy)` and `(?<=xab)cy` agree on 7 subjects
  next: none until the owner raises it; then an architecture note shared with the intersection rows (one fold, two spellings)
  refs: docs/design/plan_row_bodies/POSTFACT.md (2026-11-08: lookbehind removal by `\K`, earlier scan + floor, the fixed-length condition); decisions D164 (the end mark, its mirror); [CHECKERS] (U4 end-mark row; the product stays the general case); [REGEX-BOOL-OPS]; [CLASS-SETOPS]; [REQ-LOOKAROUND] (facts already see through positive fixed parts); [GROUP0]
  2026-12-04 (manager, from the record): the rule: every FIXED-LENGTH POSITIVE lookaround, wherever it sits, is a constraint on text at known offsets from the consumed part; aligning all of them gives one normal form (?<=L) M (?=R) where each position's class is the INTERSECTION of every overlay's class there (an empty intersection = never matches). L and R then lower as consumed text plus the start mark (`\K`, earlier scan + floor) and the end mark (D164 E2), so no checker and no priming is needed. Equal-length `&` (intersection of two fixed-length spans) is the same per-position fold, which is why the owner groups them. Outside the fold (negative, variable-length, unaligned) the checker product remains the general case. Supersedes the offered lookbehind-trim row.
  2026-12-04 (owner "Yes fold"; manager, run against libpcre2): FOUR CASES. (1) positive overlays: per-position intersection, as above. (2) a NEGATIVE overlay lying wholly inside the consumed text is M & ~N, no context needed; spelled as text it is one branch per position: `\w{3}(?<!abc)` = `(?:[^\Wa]\w\w|a[^\Wb]\w|ab[^\Wc])` (7 subjects agree); the DFA builds M ∩ ¬N directly; "wholly inside" needs the consumed length at that point >= the lookaround's (`\w+(?<!ing)` does not qualify). (3) a negative overlay exceeding the match by EXACTLY ONE character splits into "the outside character differs" OR "the inside text differs": `\w{3}(?<!xabc)` = `(?:(?<!x)\w{3}|[^\Wa]\w\w|a[^\Wb]\w|ab[^\Wc])` (7 cases agree, incl. `xabc` from 1: no match); a one-character lookbehind is today's one-byte context (today: `(?<!x)\w{3}` RX_ENGINE "dfa", `(?<!xy)\w{3}` "vm"), so no priming, checker or mark; the lookahead side by symmetry (not run).
  2026-12-04 (manager): (4) everything else stays with the checker product; case (2) is the `~`/`&` operation of [REGEX-BOOL-OPS].
  2026-12-05 (owner, OBSERVATION, on r175's product-size figures): "I'm less concerned with the edge cases meant to test it than I am with the size of really complicated dfa that is the result of many intersections and lookaround merges". So the size question to measure is a COMPOSED family (many & / merged lookarounds layered, predicate-shaped), not the stress reps; it joins U3's size-policy prerequisite (the [CHECKERS] NOTE 2026-12-05) and this row's design. Breakdown of bytes (state tables vs product tables vs code) deferred to U3 start (owner: "I'm fine waiting").
- [TMP-ROOT-KIT] STATE:not-started — root memfn/tests (and note studies/) under the pcrec temp root like tests/ and scripts/
  filed: 2026-12-06 manager (r178 ruling 5, GF-3)
  status (2026-12-06): not started; memfn/tests/run_g2_win.sh `${TMPDIR:-/tmp}`, three unguarded `"$TMPDIR/.."` uses, three run_g2_*.py unrooted; studies/ (bare mktemp, /tmp/tt4m_*) NOTED only
  next: the manager files it as a request to the kit (memfn/ is the kit's) when a kit session next runs; the fix is `. scripts/tmpdir.sh` per shell file and `import pcrec_tmproot` per python file, then extend tests/lib/scan_bare_tmp.py's walk to memfn/tests
  refs: tests/lib/scan_bare_tmp.py; tests/lib/pcrec_tmproot.py; docs/dev/reviews/2026-12-05-r178-tmpslow.md GF-3

- [WD-SETSID-TIE] STATE:not-started — confirm boxqueue's non-stop of its setsid job; tie a watchdog child to its parent
  filed: 2026-12-06 manager (r178 ruling 6, GF-4)
  status (2026-12-06): suspected, not measured: boxqueue's runner traps TERM/INT with `exit 143` and does not stop its setsid job (possibly deliberate: recovery resumes live jobs) and has no HUP trap; a KILL of a watchdog still orphans its child (no process can trap KILL)
  trigger: the first orphan seen after a KILLed watchdog; then the general form is a parent-death tie in `_wd_setsid` (scripts/watchdog), and the boxqueue intent is confirmed first
  refs: scripts/watchdog; scripts/boxqueue; docs/dev/reviews/2026-12-05-r178-tmpslow.md GF-4

- [LABEL-GROUP-PROPER] STATE:not-started — the predicate literal's label-only group `(?<:x>...)` (named, never captures) as pcrec-proper syntax
  filed: 2026-12-01 owner via the predicate manager (P-74): "Not sure if those have value in pcrec proper or not. Would be good if they did."
  status (2026-12-04): moved from Boonies on the owner's shared-root ruling: labels become a pcrec-proper feature the predicate front end lowers onto, not a predicate-only piece; nothing designed
  next: design when the predicate front end's labels are designed (one feature, built in pcrec proper first); a label is not a capture, and becomes one only where the engine needs it (e.g. too complex for the DFA)
  refs: [REGEX-BOOL-OPS]; [COND-FAMILY]; D26 floor addendum; [SPAN-HELPERS]
  2026-12-04 (owner, shared-root, RULING): "if a piece of predicate cannot be converted into a feature of pcrec patterns that we stop and discuss. for instance, in predicate we have pure labels that are not captures ... there is no idea of a label in pcrec. the provisional syntax is (?<:x>...). rather than deny that, we should move that feature into pcrec proper. there are other cases no doubt"
- [GROUP0] STATE:not-started — `(?<0>...)`: a group whose span IS the reported match (pcrec extension; PCRE2 has none)
  filed: 2026-12-04 owner: "do set up plan items to cover it (the group 0, the named group, other?) which we can look at at some later point"; the idea is his of 2026-11-08 ("a named group that becomes the match"; "Perhaps we just state group 0")
  status (2026-12-04): unscheduled, nothing built; the placement rule is RULED (D193); the find-all resume and four smaller points are open
  next: none until the owner raises it; then a discussion of the OPEN list, then a design
  refs: docs/design/plan_row_bodies/POSTFACT.md (2026-11-08 and 2026-11-09 entries); decisions D193; docs/design/cond_family.md X9; docs/design/endmark.md; [CHECKERS]; [POSTFACT]
  2026-12-04 (manager, from the record): RULED (D193): at most one group 0 on any path (alternation max, sequence sum, repeat multiply; refused at the second's offset); a path with none reports the whole match; it consumes its outside context. OPEN: find-all resume at the reported or the consumed end (the one real semantic choice), the advance rule for an empty reported match, the interaction with `\K`, the feature-family placement and the spec hunk. Engines: VM = a capture replacing the match; DFA at a FIXED place = lookaround context through [CHECKERS] U2-U4 (`A(?<0>B)C` as `(?<=A)B(?=C)` under reported-end resume)
  - [GROUP0-DFA-VARIABLE] STATE:not-started — group 0 at a VARIABLE place in the DFA (inside an alternation, or not at fixed context)
    filed: 2026-12-04 manager, with [GROUP0]
    status (2026-12-04): needs capture tracking (D193: "inside an alternation needs capture tracking"): the span's two ends become two tags, so it rides [CHECKERS] U5 (tag edges, [ENG-TDFA]); until then such patterns stay on the VM
    trigger: [GROUP0] built (the other half, step T2 of [ENG-TDFA], landed 2026-12-29, cf579b32d)
    refs: docs/design/checkers/checkers.md (U5 row); [ENG-TDFA]
- [GROUP-NUMBERS] STATE:not-started — `(?<N>...)`: a group that writes existing capture slot N, taking no number of its own
  filed: 2026-12-04 owner (with [GROUP0]); the idea is his of 2026-11-09 ("other numbers are OK if understood as REPEATING a number")
  status (2026-12-04): unscheduled; every rule below is a manager LEANING, none ruled
  next: none until the owner raises it; rule the leanings with run examples, and decide the order against [BRANCH-RESET]
  refs: docs/design/plan_row_bodies/POSTFACT.md (2026-11-09 entry); [BRANCH-RESET] build note; [GROUP0]
  2026-12-04 (manager, from the record): one mechanism for three things: N = 0 is [GROUP0]; N >= 1 repeats an existing group; `(?|...)` branch reset becomes sugar for it (`(?|(a)|(b))` = `(?:(a)|(?<1>b))`), so [BRANCH-RESET] would build ON it. Rules are manager LEANINGS, none ruled: N must exist; the last writer set in match order wins; a non-participating writer leaves the slot; a name binds to the number (two names for one number = error); backreferences and calls see the slot. No valid PCRE2 pattern changes meaning (a name cannot start with a digit, error 144)
- [END-MARK-SURFACE] STATE:not-started — a written end-of-match mark (the `\K` mirror for the match END) as pcrec syntax
  filed: 2026-12-04 owner (the "other?" of [GROUP0]); the idea is his ("it also suggests a `\K` equivalent for end of matches")
  status (2026-12-04): unscheduled; only a user spelling is new, and it may fold into [GROUP0]
  next: none until the owner raises it; decide with [GROUP0]
  refs: docs/design/plan_row_bodies/POSTFACT.md (the end-reset entry); decisions D164; docs/design/endmark.md; [GROUP0]
  2026-12-04 (manager, from the record): the INTERNAL mark is designed and ruled (D164, endmark.md; [CHECKERS] U4 makes it a row); only a user spelling is new. It needs a placeholder that cannot collide with PCRE2 syntax and a stated find-all rule (resume at the reported end). [GROUP0] carries both marks in one construct, so this row may fold into it: decide together
- [SAB-WITNESS-LINE] STATE:not-started — a sabotage row names the witness LINE its red must contain, not only DETECTED
  filed: 2026-12-04 manager (review r170 ruling 3 (b): CHECKSNEW-1 and -7's general form; written by lane u2e2b1fix)
  status (2026-12-04): filed; the matrix scores DETECTED/UNDETECTED only, so a composed row (S3999) reads DETECTED from its first half and a pin-only red (S3991 before its named line) is absorbed by any re-pin
  trigger: the next composed sabotage row, or the next row whose red comes only from pins or from a sibling defect
  refs: docs/dev/reviews/2026-12-04-r170-u2e2b1.md (CHECKSNEW-1, CHECKSNEW-7, lesson 2); tests/mech/sabotages/S3999_marked_conjunct_composed.sh; tests/mech/run_sabotage_matrix.sh
  General form: one optional row field (a literal or ERE) that the row's red arm log must contain, so a row is red on its named line and not on collateral.
  also (2026-12-31, r446 F3, F11, F12): a row states which of its arms must be red (the run only lists an arm that caught nothing); S194's harness arm cannot fail (dropped expectations shrink the count); one sourced helper for group selection (list, unknown, undeclared, nothing ran, summary line) when the next section wants groups.
- [STRICT-HARNESS] STATE:not-started — `make strict` compiles cli/main.c without -DPCREC_HARNESS: the lever code escapes -Werror
  filed: 2026-12-04 manager (review r170 ruling 3 (c), MEMSTRUCT-6's strict gap; written by lane u2e2b1fix)
  status (2026-12-04): filed; pre-existing, larger since [CHECKERS] U2e-2 R3 (the lever arm, three lever_parse_* parsers, harness_measures_load); clean under -Wall -Wextra -Wshadow -Werror when compiled by hand (r170; u2e2b1fix)
  next: add a -DPCREC_HARNESS compile of cli/main.c to the strict target's file list (Makefile), check it still writes nothing
  refs: docs/dev/reviews/2026-12-04-r170-u2e2b1.md (MEMSTRUCT-6); Makefile (strict)
- [PRED-CLI-OPTIONS] STATE:not-started — the CLI side of predicate restrictions: flags and source statements combine, the stricter winning
  filed: 2026-12-01 owner via the predicate manager (P-75): restrictions are options (`options.off("vm")`, a target as a named bundle `options.on("simd-dfa")`, placeholder names); a CLI flag such as `--engine=dfa` can only restrict further; a program needing what either side forbids is refused, naming the side that forbids it; `{*} := pcrec` at the top of a program OR an .rxt file (predicate programs inside .rxt)
  status (2026-12-01): unscheduled; nothing asked; triggers with the predicate front end's first build (and [IFACE-PUSH] for the flag surface)
  next: none until the predicate front end is chartered
  refs: [COND-FAMILY]; [CHECKERS] 3.7 (restriction); docs/spec/rxt_format.md; [IFACE-PUSH]
- [L1-COUNTED-LOOK] STATE:not-started — a counted repeat inside a lookahead body states no item terms (`a{20}(?=b{20})`)
  filed: 2026-12-01 manager (lane l2build's report: an L1 limit, not L2's)
  status (2026-12-01): filed; no measured need; L2 landed without it
  next: a census row when a bench or corpus pattern shows the loss
  refs: docs/dev/lanes/l2build_report.md; docs/design/span_arms.md §14 (L1); [REQ-LOOKAROUND]
- [DFA-GRAPH-OUT] STATE:not-started — the DFA graph as a pcrec output later realizers (SIMD DFA engines, GPU) can take
  filed: 2026-12-01 owner via the predicate manager (P-66, default-target-extras ruling): "an output of pcrec that we can use down the line on simd dfa engines"; restrictions are purely a compile-time check on what is written (a feature that cannot become a DFA, or costs too many states), refused like today's --engine=dfa; what a realizer does after the graph is its own in-situ business ("any option or optimization in situ is open and ok" for today's CPU) (P-67 corrects P-66)
  status (2026-12-01): unscheduled; a requirement on [CHECKERS]'s machines. Predicate manager's READING (not ruled): distance (`adist`) and priming must be expressible ON the graph, not only as CPU-loop bookkeeping; [CHECKERS] U2's code round checks it
  next: when a second realizer is chartered, design the graph's text form (memory: plan-as-text seam)
  refs: [CHECKERS]; docs/design/checkers/checkers.md (r130 N5, now closed); [SIMD-DFA] rows if any; D196
- [EQUIV-REPORTED] STATE:not-started — a reported-match equivalence mode beside the set-equivalence tool (priority-aware product)
  filed: 2026-12-01 manager (owner on compare-means: "this is you asking about your own feature ... does it do what you need?"; main's answer: the set mode alone does not prove a leftmost-first rewrite safe)
  status (2026-12-01): unscheduled; waits for the first optimizer rewrite that changes the built machine and needs a machine-checked proof
  next: when that rewrite is designed, design the priority-aware construction (witness: `a|ab` vs `ab|a` on `ab` reports 0-1 vs 0-2, so it must say NOT equivalent)
  refs: D196 add. 2; docs/design/checkers/checkers_arch.md (compare-means); [CHECKERS]
- [DFA-TABLE-DIAL] STATE:not-started — very large DFA tables only at the high-speed end of `--tune`, weighed against the cache
  filed: 2026-12-21 owner, an OBSERVATION while discussing `span-size-limit`, verbatim: "\p{L}+ this is a strange case. this should be an exception that only becomes a dfa cell on the highest speed dial. even then, if it busts the cache its debateable. i wouldn't base any sizing on this one"
  status (2026-12-21): not started. Today `\p{L}+` under `-e utf8` is a DFA of 260,585 bytes at `--tune` size, balanced and speed alike (the dial does not choose the engine); `--engine=vm` gives 10,759 bytes (main build, `size` of the object file). Speed of the two not measured here
  trigger: the next change to engine selection, or a bench cell where such a table loses; D212 add. 1's hold applies (a new speed choice)
  refs: [DFA-WIDE-STATES]; docs/spec/tuning.md §5.4; docs/dev/reviews/2026-12-21-r266-u7span.md F11
  First step when opened: a census first: which corpus and bench patterns have a final table over the first-level cache (32 KB) and over the second (1 MB per core on the dev box), and what the VM or the hybrid costs on them; then a rule on the FINAL table's bytes, not on the construction cell count
- [LMWALK-CHECKS] STATE:not-started — stronger tests for the landmark walk's prefix facts, and one width function
  filed: 2026-12-21 manager, from review r269 (CHECKS-3, CHECKS-5, CHECKS-6, GENFORM-2)
  status (2026-12-21): not started. Two wrong folds pass every suite; a small quadratic copy passes the 192 MB cap
  trigger: the next change to src/gen/lmwalk.c or to `pcrec_cwmax`
  refs: docs/dev/reviews/2026-12-21-r269-lmspine.md; K148, K150; src/gen/lmwalk.c; src/opt/mrl.c
  Work: trace assertions on `(?!ab)[a-z]+@x` (decision `g1`) and on a summed width; peaks compared at two sizes instead of one cap; an assertion that the MEMORY arm reaches the fold; then `lm_maxw` against `pcrec_cwmax` (they differ on unbounded zero-width repeats, calls and callouts, so a swap can move bytes).
- [W7-SITE-TALLY] STATE:not-started — W7's stride-4 scope window has no distinct-failure-site count (period-4 aliasing)
  filed: 2026-11-25 manager (review r104 CHECKS-7, lane arenafix)
  status (2026-11-25): filed; SUSPECTED only: stride 4 on scope-window points could alias a period-4 allocation pattern, and nothing counts the distinct failure sites the strided run reaches
  trigger: the first scope client beyond minimize, or any W7 floor move; one unstrided-vs-strided run on the F1 population shows whether the distinct-site sets differ
  refs: docs/dev/reviews/2026-11-25-r104-arenacore.md (CHECKS-7); tests/core/alloc_check.c (W7_SCOPE_STRIDE); docs/design/arena_scopes.md "Deviations at build" R-1
  Fix shape: a distinct-failure-site tally (call site of the failed allocation) with a floor, compared once unstrided vs strided; if the sets match, record it and keep the stride.
- [MEMGATE-FAILFAST] STATE:not-started — memgate runs on after a dying side: a broken side prints ~7,400 ERR lines
  filed: 2026-11-25 manager (review r104 MEMGATE-4, lane arenafix)
  status (2026-11-25): filed; a worker that dies is named and counted but the sweep continues, and a hung one waits 900 s per item; no deadlock, and the exit status (MEMGATE-2, fixed) carries the verdict now
  trigger: the next memgate run that wastes a sweep on a broken side (a build or driver failure on one side)
  refs: docs/dev/reviews/2026-11-25-r104-arenacore.md (MEMGATE-4); tests/core/memgate/memgate.py
  Fix shape: abort the mode after K consecutive ERR items (K a named constant, labelled unmeasured), report the first ERR's argv and stderr, exit 1.
- [MEMGATE-LAYOUT-POOL] STATE:not-started — memgate's LAYOUT re-measurement runs serially after the worker pool
  filed: 2026-11-25 manager (review r104 MEMGATE-5, lane arenafix)
  status (2026-11-25): filed; the default --jobs now follows os.cpu_count(); the bisection of each flipped rung (rung_layout / rung_need) still runs one at a time after the pool drains
  trigger: a rungs run whose LAYOUT pass takes longer than the pooled sweep, or a run with more than a few dozen flips
  refs: docs/dev/reviews/2026-11-25-r104-arenacore.md (MEMGATE-5); tests/core/memgate/memgate.py (mode_rungs)
  Fix shape: submit each flip's rung_layout to the same executor; output order kept by item.
- [PLANT-DETECT-JOB] STATE:not-started — plants are checked to APPLY, never DETECTED: a scheduled Linux detect job per runner
  filed: 2026-11-24 manager (kit PR #1 landing, lane pr1land)
  status (2026-11-24): filed; S3012 went undetected from d5f9da41b (11-14) until 11-24 because the plant check proves only that a plant applies; 42 of the kit's 81 runner plants have no mech twin, so a detect job is their only cover
  trigger: next
  refs: kit review r94; lanes s3012tri, s3012fix (docs/dev/lanes/s3012tri_report.md, s3012fix_report.md); tests/lib/plants.py; scripts/m6read_check_sab_anchors.py
  Fix shape: a scheduled Linux `--plants` detect job per runner, red on anything but a "PLANT <id> RED" line. Members: memfn/tests/run_g2_pres.sh (34 plants, ~51 min measured), memfn/tests/run_g2_win.sh (39, ~30 min est.), tests/memfn/run_proof.sh (6, ~5 min est.), tests/memfn/run_wreply.sh (2, ~10 min est.), plus main's own plant-bearing runners (users of tests/lib/plants.py; the four above are all that name it today).
- [CASE-TABLES-WALL] STATE:not-started — one module plus one interface for every generated table, a wall per product
  filed: 2026-11-24 manager (review r97 W-4, MOD-9, MOD-4)
  status (2026-11-24): `src/core/case_tables.inc` has two readers (emit_subst.c includes it, tests/oracle/case_map_check.py regex-parses it): the shape D204's file-interface rule retired for the Unicode tables; the UCD wall covers one product only
  trigger: the next change to ANY generated .inc (case_tables, fold_tables, utf8_fold_pairs, cls_bits): give it its module + interface header, add its wall row, and survey every generated .inc for readers outside its module
  refs: docs/dev/reviews/2026-11-24-r97-dpcompact.md; D204; tests/core/ucd_wall_check.py; third_party/ucd-16.0.0/generate.py --list-products
  The owner's rule (2026-11-24, "the format is only understood to the module which provides an interface") is per product. General form: one declared row table, product | owning module | interface header, products from `generate.py --list-products`, needles derived per product, one floor and one planted-include control per row; a product with no row is red. Also renames the sibling `pcrec_ucd_fold_links` prefix clash with `pcrec_ucd_*` (MOD-4).
- [STACKDRIVER-ENC] STATE:not-started — test-stackdepth cannot measure `-e utf8` (no encoding argument in its driver)
  filed: 2026-11-21 manager (review r67 k152 F9)
  status (2026-11-21): tests/thread/compile_stack_driver.c sets features and engine only, so no DEPTH_FAMILIES row reaches island or wide-class builds; the utf8 class nest `([e-u]bc|[e-u]bd(...abe)*)*d` was 440,560 B at BASE and is 64 B over the stated 319,504 B worst
  trigger: FIRED: the growth runner is built (aa75d837e); or the next utf8 depth finding: one ENCODING argument to the driver and one utf8 row (a test-harness edit, not a product change)
  refs: docs/dev/reviews/2026-11-21-r67-k152.md (F9); [GROWTH-SWEEP]; [K152-NFA-DEPTH]; tests/thread/run_compile_stack.sh
- [SKIP-VISIBLE] STATE:not-started — sections that SKIP loudly (PC-3, test-spec) give a green make test with nothing decided
  filed: 2026-11-21 manager (review r70 RATCHET-3), written by lane specfix2
  status (2026-11-21): filed; a box without libpcre2 exits 0 from each such section after its .ran marker is touched, visible only in stderr scrollback; CI builds pcre2 10.46 but nothing asserts it resolved
  trigger: the next CI change (ci.yml / cloud-test.yml edit)
  refs: docs/dev/reviews/2026-11-21-r70-specfix.md; tests/spec_mod0/CLAUDE.md
  One row for every SKIP-loudly section. Options: (a) a CI-only require-oracle switch that turns the SKIP into a failure where pcre2 is built; (b) a trailer line listing the skipped sections at the end of make test.
- [CTX-FACTS-NEG] STATE:not-started — D168 context facts at negative offsets / past the end (`\b`, fixed lookbehind), anchored DFA
  filed: 2026-11-16 manager (admin1116; part (b) split out of [DD-11.5] by the manager's ruling of 2026-11-16)
  status (2026-11-16): filed; no build before a measured need (D77); the producer is no longer an NFA span slice (deleted by [COVER-CAP] stage 1, abi 108)
  trigger: a client that needs the facts: the S4 [REQ-LOOKAROUND] work or kit_proof UL-0
  refs: [DD-11.5] (part (a) stays there); [COVER-CAP]; [REQ-LOOKAROUND]; decisions D168; kit_proof UL-0; docs/design/kit_notes/ctx_span.md
  The D168 context facts at negative offsets / past the end (per-offset sets {set, includes-absent, exact}: `\b`, fixed positive lookbehind, width-1 negative lookbehind), to be produced from the anchored DFA the cover route reads, shared with kit_proof UL-0.
  NOTE (2026-11-18): RE-SCOPED by Frank's context-producer-home ruling ([REQ-LOOKAROUND] body file): fixed lookbehinds come from the lookaround item (one producer); this row keeps only what the item cannot state (`\b`, past the end, thread context)
  NOTE (2026-11-19): D168 addendum 4 filed at the L1 landing: this row keeps `\b`/`\B` folded at an offset, the width-1 negative lookbehind's complement, sets past the subject's end, and thread context
- [RX-NOT] STATE:not-started — negation inside a normal rx (`!` in `/!foo/`): LATER item, not scheduled, in no set
  filed: 2026-11-15 Frank (answer on COND-FAMILY scope), written by the manager
  status (2026-11-15): filed, NOT SCHEDULED; parked until the owner clarifies what `!` covers; the predicate design ([COND-FAMILY]) does not depend on it
  trigger: the owner reopens it with a clarified scope
  refs: [COND-FAMILY]; decisions D196 addendum 1 (the `!` spelling study)
  Frank 2026-11-15: "i said we should keep ! out of normal rx /!foo/ mostly because it wasn't clear to me if the ! covered the whole foo or just the f. i would revisit later with clarification. the primary goal of the predicate design is the predicate part itself and extra elements added to rx like ${} and & are necessary parts of that. the ! in rx can be revisited in a later plan item"
- [RUNG-LIST] STATE:not-started — the memfn reply lists the SIMD rungs a define will render, a per-SIMD-level triple
  filed: 2026-11-07 lane kitfile for the kit (plan_frame.md §7 "Plan rows proposed", ruled at r12 Q13; trigger restated at r13 R28)
  status (2026-11-07): not started; D77 defers it; rev 2 designed it in full (u30d2, 45f3a337f) and rev 2.1 removed it from unit 3.0 (the reply names the OFF triple only, gap stated in §2.3)
  trigger: row 1 compares a SIMD-on cell, or the first MASK stream RENDERER ROW lands
  refs: docs/design/memfn/plan_frame.md §7 and §2.3 (branch lane/memfn-u30d); docs/dev/reviews/2026-11-07-r13-memfn-planframe2.md (R25, R28); decisions D190
  The reply lists the rungs: `nrung`/`rung[]` (row id, search VECTOR, stream MASK, check TRIM, widest first), the three fact columns on `fn_rows` PREFIX, and the one pcrec fact it needs, whether the define's file-scope sink states `simd_open`/`simd_close` (`fs`), unless U2+U3 has moved vrun's admission into per-target arts by then (then each target art's reply is one rung and no sink fact is asked). It also declares `mf_wsearch`'s VECTOR and the support table's VECTOR row (MASK; basis witness: vrun's text holds `m &= m - 1`), both removed from 3.0.
- [PIECE-ACCEPT-RULE] STATE:not-started — one intersection rule over the (search, stream, check) pieces: does this frame accept this piece
  filed: 2026-11-07 lane kitfile (r13 FIXIND standing question 1, PROPOSED as a plan row; tag chosen by the filer)
  status (2026-11-07): not started; the search has a rule (the renderable set) and the stream one (Table S); the check becomes the third member at the second check renderer row
  trigger: the second check renderer row, or the finder's MASK row
  refs: docs/dev/reviews/2026-11-07-r13-memfn-planframe2.md (Standing questions (1)); docs/design/memfn/plan_frame.md; decisions D190
  General form: one intersection rule over the three pieces, with ST-one / ST-none / ST-many as its first-match rows (it also dissolves R3).
- [PIECE-COVERAGE] STATE:not-started — a per-piece COVERAGE fact (DESCRIBED / NONE / UNDESCRIBED) for the reply's "not described" residues
  filed: 2026-11-07 lane kitfile (r13 FIXIND standing question 3, PROPOSED as a plan row; tag chosen by the filer)
  status (2026-11-07): not started; four residues form a family: ARM's `plan_test` NONE, the D-hors PROVES residue, the SIMD gap, `search` NONE on ARM (conflates "no piece" with "a piece the reply does not describe")
  trigger: the first reader that must tell "absent" from "unreported" (row 1's first record or [RUNG-LIST])
  refs: docs/dev/reviews/2026-11-07-r13-memfn-planframe2.md (Standing questions (3)); docs/design/memfn/plan_frame.md Goal 5; decisions D190
  Cheapest at 3.0b's one MF_SITE_ABI event if ever wanted.
- [TEST-REVIEW] STATE:not-started — testing review: where function-level tests would add to the path tests
  filed: 2026-11-08 Frank ("Start an unscheduled testing review item with these notes"), from his question on unit tests vs integration tests
  status (2026-12-31): UNSCHEDULED; nothing built. Adds r450 F5 (also run the 1,260 prefiltered VM blocks with the VM alone) and F8 (suites besides the corpus may have lost their VM; trigger: a full planted-bug run shows it)
  next: when scheduled, a review lane weighs the body's three candidates (fact-function driver, seam record tests, deny-upstream witnesses) against the test-harness-minimal rule
  refs: docs/design/plan_row_bodies/TEST-REVIEW.md; [IR-FORM]; D153; docs/dev/lanes/mechtri_report.md (lane/mechtri)
- [REVIEW-GATE] STATE:not-started — tool-enforced process: review class from the diff, a push gate for missing rounds
  filed: 2026-11-08 Frank, after K0/P1/U2/U3 reached main or its edge with no code critic round (lane critgap's causes)
  status (2026-11-08): UNSCHEDULED; ideas + ride-alongs + a tally; interim prose rule in force (major class needs a round or a written waiver)
  next: TRIGGER = the next missing critic round (add a tally row); then one tooling lane, accepted by a three-week merge replay
  refs: docs/design/plan_row_bodies/REVIEW-GATE.md; D6; .claude/skills/pcrec-manager §5; docs/dev/full_suite_ledger.md
- [S30A-PLAN] STATE:not-started — kit 3.0a code review's deferred items (F3 unification, F7, F10, F17, memfnrows arm)
  filed: 2026-11-09 manager, from review 2026-11-09 r1 s30a (ruled)
  status (2026-11-09): UNSCHEDULED; five kit-side items, each with its own trigger in the body
  next: when a trigger fires, the kit builds that item in the change that trips it
  refs: docs/design/plan_row_bodies/S30A-PLAN.md; docs/dev/reviews/2026-11-09-r1-s30a.md; R-35
- [PCRE2-TESTDATA] STATE:not-started — PCRE2's testinput patterns as a DATA document; tests built on it are opt-in
  filed: 2026-11-07 Frank ("Yes as a filler item and to a data document. If we build a test section from this it's additional and opt in. We might use it also to fill in gaps in our main test coverage.")
  status (2026-11-07): not started; FILLER (runs when a lane slot is idle)
  next: a pcre2-reader (D181, unnamed) extracts testinput/testoutput patterns, subjects, results into a data document (no code); census our corpus gaps; a section built on it is opt-in, outside make test; gaps may become oracle-verified main-corpus .rxt cases
  refs: decisions D181; docs/dev/pcre2_notes/; scripts/check_pcre2_note.sh; docs/pcre2_compliance.md (scoreboard)
- [ORACLE-UPGRADE] STATE:not-started — moving the libpcre2 oracle version (CI pin, D98) is tested LOCALLY first
  filed: 2026-11-07 Frank ("If we want to upgrade the oracle we should test that locally first"); manager wrote the row
  status (2026-11-07): not started; CI builds vanilla 10.46 (U25 tolerance carries its lookbehind bug), this box runs Ubuntu 10.46-1ubuntu0.1 (CVE-2026-89160 backport), upstream 10.48 fixed it
  next: when an upgrade is wanted: build the candidate (e.g. 10.48) under $PCREC_TMPDIR from the official tarball (source and checksum shown to Frank first), run make test against it locally, disposition every difference, THEN move the CI pin + amend D98 + retire U25's tolerance in one change
  refs: .github/workflows/ci.yml (D98 pin); decisions D98; upstream_issues.md U25; tests/lookaround/vlb_one.sh; tests/lib/resolve_pcre2.sh; plan [PCRE2-DEFLB] (re-test on the candidate)
  NOTE (2026-11-12, manager): make test vs 10.49 red in 5 sections, all classified (docs/dev/lanes/or49disp_report.md; no wrong pcrec answer). Rulings: UCD 16->17 is its own data move, done with the pin, no drift exceptions (R1); subst expectations get a per-version answer in the same change as the CI pin (R2); FOLLOW 10.49 on \K-via-recursion-in-lookaround (error), \G under global substitute (Perl) and add the $+ template (R3-R5, D26 addendum); the trailing ill-formed final-empty-match difference is a candidate PCRE2 bug, tolerated on 10.49, report awaits Frank (R6); the CI pin moves ONLY as one packet with all of these + U25 retirement (R7). Filed, not scheduled (close-before-start).
- [PCRE2-DEFLB] STATE:not-started — suspected PCRE2 bug: a lookbehind in (?(DEFINE)) in a lookbehind is never length-checked
  filed: 2026-11-10 Frank ("File the bug as a plan item to be revisited when we update the oracle"), found by lane vlbrev52
  status (2026-11-12): reported upstream #1072 2026-11-12; awaiting maintainers
  trigger: a maintainer reply or a fixing release (scripts/upstream_watch reports either daily; U26 in upstream_issues.md)
  refs: lane/vlbrev52 docs/dev/lanes/vlbrev52_report.md (the cells, the upstream draft, cells52_definelb.out in its evidence dir); docs/design/vlookbehind.md §0 G1
- [ENC-SIDE-EMIT] STATE:not-started — a per-row side-emission hook on the encoding seam's entry table
  filed: 2026-11-06 lane vlbbuild ([VLOOKBEHIND] stage 1, design FIXIND-6)
  status (2026-11-06): one side emission exists (the UCP one); the emitter and `pcrec_enc_entry_symbols` call ONE shared predicate for it, so the condition has one spelling; no general hook built
  trigger: a SECOND side emission on any seam row (vlookbehind.md §5.6 item 1)
  refs: docs/design/vlookbehind.md §5.6; tests/codegen/enc_entry_list.c (the reader that lists each row's symbols)
  Note (2026-11-07, landing vlbland, review SEAM-6 and the VM_PROGRAM_BYTES note): SEAM-6 rides this row; a splice that moves RX_VM_PROGRAM_BYTES without a manifest row is not seen by the strict DD12a bar (S1988 is DETECTED only by K50's undeclared-form-move guard); fix with the hook, not before.
- [ENC-ONE-RULE] STATE:not-started — one boundary rule per encoding as row data, symbols not parsed from C text
  filed: 2026-11-07 landing vlbland (vlbbuild_rulings.md R4: review SEAM-5 + SEAM-7 as one row)
  status (2026-11-07): not started; UNSCHEDULED
  trigger: a THIRD encoding
  refs: docs/design/vlookbehind.md §5.6; tests/codegen/enc_entry_list.c
- [LOOK-STARTSET] STATE:not-started — start_set and the k-set walk read a positive lookaround's item
  filed: 2026-11-19 lane l1ffix (review r55 J, UNLOCK 1, ruled PLAN: filed, not scheduled)
  status (2026-11-19): not started; UNSCHEDULED. `(?=a)[ab]c` lists `start_set {a,b}` where `{a}` is sound: the start set and the k-set walk pass a lookaround over as a unit while the run walk narrows through its item
  trigger: (D77) a census of lookahead-led corpus and bench patterns whose start set the item narrows, or start_set's next touch
  refs: docs/design/span_arms.md §14.8 item 14, §12 (the D168 addendum: the item is the one producer); docs/dev/reviews/2026-11-19-r55-l1feat.md J, TABLE-3 (iii); [START-SET]; [REQ-LOOKAROUND]
  A second reader of the item is also the trigger for moving its assembly from req.c into desc.c (the D168 addendum, D77).
- [TRACE-RESTORE] STATE:not-started — the trace build's longjmp-skipped restores as a scope entry kind
  filed: 2026-11-28 manager at [ARENA-SCOPES]'s close (review r102 B27, an UNLOCK, ruled PLAN: filed, not scheduled)
  status (2026-11-28): not started; UNSCHEDULED. The trace build's arrival restores (`pcrec_cand_eval_reset` at compile_driver's handler top, the 6 `pcrec_cand_trace_quiet` brackets a longjmp skips) may be GENFORM-9's second non-memory member: a restore entry kind under U6
  trigger: (D77) a manager ruling that trace-only members count toward GENFORM-9, or a longjmp-skipped bracket that the trace floor catches in a shipped trace run
  refs: docs/design/arena_scopes.md Open questions (h) and the r102 disposition table (B27); review r96 GENFORM-9; [ARENA-SCOPES] in plan_completed.md
- [NEVER-DEAD] STATE:not-started — `never_matches` names a pattern the run walk lists `dead`
  filed: 2026-11-19 lane l1ffix (review r55 J, UNLOCK 2, ruled PLAN: filed, not scheduled)
  status (2026-11-19): not started; UNSCHEDULED. [NEVER-MATCH]'s trigger (span_arms L1's landing) FIRED: the walk's proof and the machines' disagree on a measured pattern, utf8 `x(?=\x{100})y` lists `req_whole_run` `dead` with `never_matches no`; `foo(?=bar)baz` (a VM artifact, no machine) likewise
  trigger: (D77) a corpus count of patterns listed `dead` with `never_matches no` that shows in size or compile time, or [NEVER-MATCH]'s next build
  refs: [NEVER-MATCH]; docs/design/span_arms.md §14.3 D-9, §14.8 item 14, §10 U-dead; docs/spec/facts_listing.md §4.1.3¶1a, §4.1.2¶12
- [CTX-SIDES-PRODUCER] STATE:not-started — the cover's MkEnd ctx_before/ctx_after read from D168's signed-offset producer
  filed: 2026-11-08 lane spanarms2 (review 2026-11-08 r1 standing question, ruled PLAN)
  status (2026-11-18): SCHEDULED by the owner (proved-ending-scope): next after [REQ-LOOKAROUND] L1-L3 land, as its own step; delivers his `(?<=foo)bar` "proved, search over" ending; trigger fired 2026-10-23 (bc675b020)
  trigger: a second machine-side consumer of a context side, or cover B1 (kit_proof.md §7)
  refs: docs/design/span_arms.md §5.3, §10; docs/design/kit_notes/ctx_span.md §3.10; D168; [DD-11.5]
  One producer of subject sets at signed offsets (D168); the machine reading becomes its control (ctx_span.md's UL-8 shape).
- [DESC-NODE-FACT] STATE:not-started — one per-node description fact, so LC is a pure reader and the walkers drop from three to two
  filed: 2026-12-18 manager (review r248 F19; flipcand_design.md rev 2.4 "Register and roadmap rows")
  status (2026-12-20): OPEN, NOT built now (review r258 ruling); architecture.md register row 57 also names `lc_pwalk`'s width interval as a sibling of the other width walkers (trigger: a second width-interval reader or a width bug fixed in one)
  trigger: (D77) unit 4's design of LC's consumed-position walk shows it re-walks more than the pieces between an entry and its context, or [CTX-SIDES-PRODUCER]'s start
  refs: docs/design/dfa_engine/flipcand_design.md H1; docs/dev/reviews/2026-12-18-r248-fliprev-design.md F19; docs/dev/lanes/fliprev2_report.md Open points 4; [FLIP-LOSSES]
- [LA-DESC-BOTH-SIDES] STATE:not-started — the lookaround-descriptions fact per positive lookaround, both sides (lookahead groups left-aligned)
  filed: 2026-12-18 manager (review r248 F20; flipcand_design.md rev 2.4 H1 "THE LOOKAHEAD SIDE IS A NAMED GAP")
  status (2026-12-18): PROPOSED, not built: the fact lists positive lookbehinds only; the lookahead half mirrors it; LC reads the lookbehind half; until then the lookahead side is a named gap
  trigger: (D77) [CTX-SIDES-PRODUCER]'s start (its `ctx_after`) or D172's builder restatement (post-span lookaheads)
  refs: docs/design/dfa_engine/flipcand_design.md H1; docs/dev/reviews/2026-12-18-r248-fliprev-design/fixind.md (FIXIND-3); r248 F20; docs/dev/lanes/fliprev3_report.md; [CTX-SIDES-PRODUCER]; D168; D172
- [LC-PLACE-STAGED] STATE:not-started — the landmark context places the lookbehinds (b)1 staged unplaced
  filed: 2026-12-20 manager (review r258 F2 ruling; lane unit4fix filed it)
  status (2026-12-20): not started; (b)1 states them unplaced (`unplaced:in-lookaround`, `unplaced:zero-width-repeat`), an answer-safe under-check; fixtures pin today's values for the design's three witnesses `(?=(?<=ab)c)cd`, `(?<=(?<=a)b)cd`, `(?:(?<=ab))+cd`
  trigger: (D77) the H6 timing showing a nested-lookbehind cell UNDECIDED or LOSE, or a bench cell of that shape
  refs: docs/design/dfa_engine/flipcand_design.md H1 "STAGED IN (b)1"; docs/dev/reviews/2026-12-20-r258-flipcand-unit4.md F2; docs/spec/facts_listing.md §4.1.2¶8d; [FLIP-LOSSES]
- [PRES-OMIN-TRUE] STATE:not-started — the kit's true positive presence omin, from the run's [omin, maxoff] interval
  filed: 2026-11-08 lane spanarms2 (review 2026-11-08 r1 standing question, ruled PLAN)
  status (2026-11-08): not started; pcrec states presence omin 0, a sound under-estimate (memfn.h: "the true omin is B5's")
  trigger: the kit's B5 request
  refs: docs/design/span_arms.md §2, §10; memfn/include/memfn.h (mf_pred omin); [REQ-LOOKAROUND]
  The run's reach is its signed offset interval [omin, maxoff] from the attempt start (span_arms §2); the true positive omin is the same interval's lower end, stated to the kit as a fact (D157).
- [BOUND-ENCODINGS] STATE:not-started — unify the encodings of "a bound that may be none or unbounded" (PfBound, WidthIv, cwmax)
  filed: 2026-11-20 lane l3fix (review r63 CONFORM-4/HOUSE-2, ruled PLAN)
  status (2026-11-20): not started; PfBound is the third encoding; WidthIv, Ast.u.call.cwmax + cwmax_known predate it, EndMark.width's -1 is a weaker fourth
  trigger: the U-bound landing, or the next touch of the `width` derivation, or of callgraph.c's `cwmax` fixpoint
  refs: docs/dev/reviews/2026-11-20-r63-l3remodel.md; docs/design/span_arms.md §10 U-bound, §14.3 D-7
  The general form is §10's signed `[lo, hi]` with states, which is WidthIv's shape; its "rest of the family" gains the three other encodings. K < 0 is BOUNDED (D-7), so a map of `off < 0` to none is wrong.
- [CHECKBIND-HANDOFF-HARNESS] STATE:not-started — S813/S814's `harness` arm (tests/litscan/handoff.rxt) stays green under both plants
  filed: 2026-11-20 lane l3fix (review r63 CHECKBIND-1, ruled PLAN; pre-existing)
  status (2026-11-20): not started; only run_prechecks [5.12n]/[5.12o] detect the plants, and those arms are red by construction; BASE is the same (4908/0)
  trigger: the next change to the handoff move emitter's sabotage rows, or a handoff.rxt edit
  refs: docs/dev/reviews/2026-11-20-r63-l3remodel.md
  Drop the vacuous suite from the rows or add a handoff.rxt subject that decides them. Until then a report says S813/S814 are shown red through the prechecks only.
- [CHECKMOVED-S901] STATE:not-started — S901's plant (`comp_shell ? 1 : ...`) is not dead on reach-0 compounds
  filed: 2026-11-20 lane l3fix (review r63 CHECKMOVED-1, ruled PLAN; pre-existing)
  status (2026-11-20): not started; on `^a|b$` and utf8 `-futf-check` it raises rx_VALID_LB 0 to 1, on BASE and SUBJECT alike; the row stays UNREACHED
  trigger: the next touch of the VALID_LB emission or of row S901
  refs: docs/dev/reviews/2026-11-20-r63-l3remodel.md
  Confirming probe: does a VALID_LB of 1 refuse a subject PCRE2 accepts (an ill-formed byte just before a nonzero startpos)?
- [DESC-DEAD] STATE:not-started — a pattern whose fixed-width description is EMPTY cannot match (the U-dead fact, generalized)
  filed: 2026-11-08 lane spanarms2 (review 2026-11-08 r1 standing question, ruled PLAN)
  status (2026-11-08): not started; span_arms unit L1 lists the dead fact from an empty guard meet, with no consumer; `a(?!)b` and empty classes are dead too (run none today)
  trigger: a corpus or user pattern that is dead this way (counted at span_arms L1's census)
  refs: docs/design/span_arms.md §5.2 (EMPTY-MEET), §10; docs/dev/reviews/2026-11-08-r1-spanarms.md (RULINGS-10)
  "The description is empty" (no group, distinct from the wall) covers an empty intersection (`foo(?=bar)baz`), `a(?!)b` and an empty class; the compile could emit the constant NOMATCH artifact.
- [HARNESS-LEVERS] STATE:not-started — the cli/main.c `--harness=` lever if-chain as rows of the facts.def-deny harness-source family
  filed: 2026-11-08 lane spanarms2 (review 2026-11-08 r1 F18, ruled PLAN)
  status (2026-11-08): not started; five `--harness=` levers are one-bit fields of an if-chain (cli/main.c, PcrecHarnessOptions); `pres-window` is the same restore-the-old-form shape as the facts.def harness deny source
  trigger: the first build of facts.def's harness deny source (alt_normal_form stage 2a or span_arms E1/R1, whichever lands first)
  refs: docs/design/span_arms.md §3.7; docs/design/alt_normal_form.md §3.5 (r7 FIX-8), §11; docs/dev/reviews/2026-11-08-r1-spanarms.md F18; memfn/include/memfn.h (mf_lever)
  alt_normal_form FIX-8's general form, taken by span_arms rev 1: a fact's deny admits a harness source, the restorable arms are rows of one declared table. The cli levers are the family's other members; the kit's mf_lever list is a sibling to compare at that build.
- [COND-FAMILY] STATE:not-started — umbrella: the conditions / predicates / intersection family, planned together
  filed: 2026-11-10 Frank (to the kit, relayed by main); lane condsurv wrote the row and the survey
  status (2026-11-23): DESIGN ONLY (docs/design/predicates/; rulings in plan_row_bodies/COND-FAMILY.md); r86 filed; the documents carry every ruling through zero-open plus label-hole-full and closing-own-label; ruled since, not folded: call-forms, unspecified-rule, binding-as-label; next fold pending
  next: the fold of the rulings made after zero-open (one head per name, the unspecified argument, binding-as-label, the five-line label rule with one ownership table): lane predfold1123b, review r88; then the open-question queue (owner.md) and the spellings review
  refs: docs/design/cond_family.md; docs/dev/lanes/condsurv_report.md; decisions D26 D62 D67 D77 D153 D168 D189 D193; [ENGINE-WHY] (reads the survey's DFA-reason column)
  2026-11-10 (owner, D193): the six §7 questions are answered (docs/design/cond_family.md §7): SPEED leads; one checker product with (start, read) rows is the family's named core; script runs and `(*scan_substring:..)` are members (script runs a spelling of predicates; both with no row until a use appears); honour-on-close is built with the first predicate build; this row owns the order of the shared pieces (node, name table, product). Ordering is not rework: the product (DFA) and the condition node (VM) are separate machinery, the name table is the only shared piece, whichever comes first builds it; speed-first only keeps conditionals and branch reset refused longer. The group-0 rule (X9) is ruled (D193).
  Frank 2026-11-10: "Yes. Let's start or designate a master to all these. Perhaps others were missing? It should look at the machinery needed to satisfy and the common elements. Then we can plan them all together."
  UMBRELLA ROW. Members (rows stay where they are): [CONDITIONALS], [POSTFACT], [ENG-LOOK], [BRANCH-RESET], [PCRE2-GAPS-TBD] (`(*FAIL)` `(*ACCEPT)`), [CLASS-SETOPS], [VLOOKBEHIND], [LB-EXIST]; readers: [REQ-LOOKAROUND], [CTX-PREFILTER], [LOOK-LOCATE], [DESC-DEAD], [NEVER-MATCH], [BREF-SPAN], [SPAN-HELPERS]; superset machinery: [ENG-TDFA]. Common elements (survey §4): the condition node, the name table (labels vs capture numbers), ONE checker product for every DFA member (start/read rows), and the VM-drives/DFA-checks piece (A-REV and its forward twin).
  NOTE (2026-11-12): four notes (andspike oracle spike; D196 add. 2 mechanism-before-syntax; planning principles for the combined plan) in docs/design/plan_row_bodies/COND-FAMILY.md §2026-11-12
  - [PRED-MUT-CHECK] STATE:not-started — a check for the 282 hand-copied predicate mutants in scripts/tests/pred_doc/mut.py
    filed: 2026-11-24 kit review r94 (memfn-plantcheck), PLAN item 3; owner: the predicate manager session
    status (2026-11-24): filed, nothing built; no suite checks the mutants, the same class as the runner-plant drift (D203); the class fix belongs with the predicate manager (notice M-3 in docs/dev/pred/from_main.md)
    trigger: the next change to scripts/tests/pred_doc/mut.py, or the predicate manager's own pick-up of M-3
    refs: scripts/tests/pred_doc/mut.py; D203; docs/dev/pred/from_main.md (M-3); [COND-FAMILY]
- [COUNT-TO-OCCURS] STATE:not-started — a predicate `count()` converts to `occurs` when pcrec can show no change in semantics
  filed: 2026-11-15 Frank (to session 132), manager wrote the row (lane file1115b)
  status (2026-11-15): filed, later and unscheduled; nothing built; the predicate base has no `count()` yet
  trigger: the predicate base ([COND-FAMILY]) has both `count()` and the `occurs` module in use, and a proof of identical semantics for a count form is available (D77: name the measurement or proof first)
  refs: [COND-FAMILY] (docs/design/plan_row_bodies/COND-FAMILY.md, the 2026-11-15 entries on counts)
  Frank 2026-11-15: "Predicate count/occurs issue: it would be a later optimization plan item that if pcrec could show no change in semantics that it convert count() into occurs"
- [PRED-REREAD] STATE:not-started — a more fundamental basis for transforms that test a filter against a re-reading
  filed: 2026-11-15 Frank (to session 133), lane predspec16 wrote the row
  status (2026-11-15): filed, design only, unscheduled; `any_case` stays a primitive in the first predicate spec, `json.quoted` is cut from it (docs/design/predicates_draft.md rev 16, §2.7, §9, §13 O70)
  trigger: predicates are next scheduled for a build design, or a second re-reading transform is asked for (D77)
  refs: [COND-FAMILY] (docs/design/plan_row_bodies/COND-FAMILY.md, the 2026-11-15 entries after rev 15); docs/design/predicates_draft.md §13 O70; [BLESSED-CALLOUTS] (the callout route); neighbours [CALLOUT-GROUPS], [MATCH-EVENTS]
  A more fundamental basis for transforms that test a filter against a RE-READING of the text: `any_case` (in the first spec, a primitive for now) and `json.quoted` (cut 2026-11-15; its filter reads the DECODED string, which is not in the text).
  Frank 2026-11-15: "I understand why any_case is currently a primitive. I'd like to look for more fundamental ways of reducing that like some option setting primitive that any_case is built on or something else. I am ok with that being a followup."
  Frank 2026-11-15, on `json.quoted`: "cut-json-quoted: agree. It would necessitate a callout or similar? We have unrelated plans for dfa compatible callouts and that could be one". And on `any_case`: "What about "enumerate"".
  Routes: (a) an OPTION-SETTING primitive that applies a PCRE option (case-insensitivity first) THROUGH a hole; must answer which other options, and what it does to "a hole keeps its own flags" (predicates_draft §11 NO INHERITED FLAGS, §13 O32), and whether it reaches decoding; (b) a blessed callout callable on the DFA path ([BLESSED-CALLOUTS]): decode the matched literal, test the filter on the result; neighbours [CALLOUT-GROUPS] (groups reserved for a callout) and [MATCH-EVENTS] (a per-piece callback, which reports and does not decide); (c) `enumerate` for a FINITE filter: sketched and emulated in rev 16 (0 differ over five filters, docs/dev/lanes/predspec16_anchor.out table (E)); missing one structural tool (a string's characters as an array); non-finite filters are outside it.
  Route (a)'s shape, Frank 2026-11-15 22:03: "One thing we talked about was exposing options like (illustrative example) /(?i=${case})fred/" (COND-FAMILY.md entry "OWNER POINTER — exposing options as settable values"; predicates_draft rev 17 §13 O70); first question (the manager's, not ruled): does an option set this way apply THROUGH a hole, given NO INHERITED FLAGS.
- [HULL-N] STATE:not-started — the hull threshold N: past N span positions no hull is needed; short spans extend by it
  filed: 2026-11-15 Frank (to session 132), manager wrote the row (lane file1115b)
  status (2026-11-15): filed; no reader takes exact plus hull positions yet (D77); N is UNMEASURED, a tuning constant until a measurement names it
  trigger: the first search statement that offers the kit an exact stretch extended by hull positions (cover_cap.md section 1.1 (i))
  refs: [COVER-CAP]; docs/design/kit_notes/cover_cap.md (section 3.4, the hull and N); decisions D198
  Frank 2026-11-15: "the purpose of the hull positions is to get better candidates but the work is thrown out. how far to go to get these is a judgement call. i would say that if the span exceeds N positions, the hull is not needed. the hull positions can be used to extend a short span and get something to filter candidates."
- [LIMIT-PREFIX-K-LABEL] STATE:not-started — label PCREC_PREFIX_K_MAX (24) in src/core/limits.def with its rationale
  filed: 2026-11-15 manager (review docs/dev/reviews/2026-11-15-r5-covcap-r2.md finding C-12), lane file1115b
  status (2026-11-15): the limits row carries no rationale; "headroom over a measured corpus maximum of 13" lives only in docs/design/offset_k_skip.md section 3.3; low priority
  next: add the rationale to the limits row (a limits-table and doc item, no behaviour change; check the limits_check count and the limits doc readers)
  refs: docs/design/offset_k_skip.md; docs/design/kit_notes/cover_cap.md section 3.4; [HULL-N]
- [REACH-PROBE-GAP] STATE:not-started — sabotage rows with NO reach probe (the [MECH-REACH] discipline, 652 of 1,299 on 2026-11-15)
  filed: 2026-11-15 manager (reach sweep, box job 650-s486re-reach), lane file1115b
  status (2026-11-15): sweep of 1,299 sabotage rows: 631 reached, 0 unreached, 16 declared-unreached, 652 with NO reach probe (the completed [MECH-REACH] row covered the 180-row matrix of 2026-08-25)
  trigger: the next landing that flips a default (docs/dev/learnings.md section 3, the reach-probe lesson: a check's population can lose its reach silently)
  refs: docs/dev/learnings.md section 3; the completed [MECH-REACH] and [MECH-REACHONLY] rows (docs/dev/plan_completed.md)
- [CONDITIONALS] STATE:not-started — PCRE2 gap rank 2: conditional groups `(?(1)a|b)`, `(?(<n>)..)`, `(?(R)..)`, `(?(?=a)..)`
  filed: 2026-11-05 Frank ("create tracking items at ranks 1-3"), from the completeness scoreboard rank 2
  status (2026-11-05): PARKED, a separate effort (Frank 2026-11-05); investigation done (docs/dev/lanes/condinv_report.md): no outside demand; one general condition node when designed
  next: FOLLOW-UP (owner 2026-12-02: "ok saying that it is a followup item once everything else is in place"): built on the predicate infrastructure ([CHECKERS] + the first predicate build) once that is in place; then the four questions in condinv_report.md
  refs: docs/dev/lanes/scoreboard_report.md; docs/pcre2_compliance.md; [COND-FAMILY] (umbrella)
  RIDE-ALONG (r249 rec. 3, 2026-12-18): when this module's lowering lands, THE PLACEMENT RULE (docs/design/dfa_engine/flipcand_design.md H1) gains its row: a conditional's branches are an alternation (one branch fixed per alignment); a lookbehind CONDITION is both polarities, so it stays `unplaced`. Trigger: the lowering lands (D77).
- [PCRE2-GAPS-TBD] STATE:not-started — PCRE2 gap rank 4 (catch-all, TBD): the remaining refused constructs, each 0-1 uses
  filed: 2026-11-05 Frank ("one rank 4 item as a catch all group rank 4 'tbd'"), from the completeness scoreboard
  status (2026-11-05): members `\R`, `(*ACCEPT)`, `(*FAIL)`, `\C`, `\cX`, `\o{}`, `\N{U+..}`, `(?#..)`, `(?|..)`, `[[:<:]]`; each 0 or 1 corpus/bench uses; unranked within the group
  next: Frank's word; a member leaves the group for its own row when a use or demand appears
  refs: docs/dev/lanes/scoreboard_report.md (rows 5-16); docs/dev/lanes/scoreboard_evidence/gaps.tsv; [COND-FAMILY] (umbrella)
- [HANDED-FACTS] STATE:not-started — the handed-fact resolution family: which analysis kinds a compile consults, and its consult mask
  filed: 2026-11-03 manager (span_pick rev 5.1 R12, review 2026-11-03-r2-memfn-spanpick5)
  status (2026-11-03): filed; nothing built. Row 0 (refuse when a consulted kind cannot be derived) is in span_pick rev 5.2; the consult side is SUSPECTED incomplete.
  trigger: the first priced span_pick row that reads byte rates
  refs: D186 addendum 2 (the rate-source table is pcrec's); docs/design/memfn/span_pick.md "pcrec-side findings"; window_contract.md §3.3 rule 9; findings.md §1/§7
  Charter: pcrec resolves every handed fact (byte rates first) by one first-match table and hands the kit the value or none. Today the `_FINDINGS` consult is pcrec's mirror asks only; memfn_stamps.c's "no routed kit row consults a kind yet" is stale; known.c's cover site has no mirror ask. Unlock: the kit reports a per-kind consult mask from `mf_art_end`, so pcrec refuses or stamps exactly the kinds a compile actually read.
- [SPAN-PICK-UTF8] STATE:not-started — span_pick: a per-encoding default prior (or a priced NONE row) for UTF-8 text
  filed: 2026-11-03 manager (span_pick rev 5)
  status (2026-11-03): filed from rev 5 "For main"; not scheduled. Under `-e utf8` the blind pick is NONE today (findings.md §2¶7); the byte-encoded-over-UTF-8-text gap has no prior
  trigger: the first priced span_pick row over two-member stops that must serve byte-encoded compiles on UTF-8 text, or a priced row on NONE (review 2026-11-03 r2); name the measurement then
  refs: docs/design/memfn/span_pick.md rev 5 (Uncovered; §The pick 6, utf8-lead-no-cont witness); docs/dev/reviews/2026-11-03-r2-memfn-spanpick5.md; R-33 `utf8/alt-cyr-64`; docs/spec/findings.md §2¶7; [BENCH-WITHDATA]
  Rev 5: where real text is far from the default prior P (UTF-8 lead bytes, case-folded pairs, dense classes), P is wrong. Priced rows over two-member stops are GATED on a fix: an encoding fact, or a per-encoding default prior; it joins the kit as one new T-KIND row, not a mechanism. Nothing is tuned meanwhile. A default-prior change is a data event with its census (D186 add. 2). The SIMD witness for that layer is utf8-lead-no-cont, not smp20.

- [SPAN-PICK-PERCALL] STATE:not-started — span_pick: a per-call term for short-subject cells (the cards are per-byte streaming)
  filed: 2026-11-03 manager (span_pick rev 5)
  status (2026-11-03): filed from rev 5 "For main"; not scheduled. Stage 2's cards price long subjects; the with-data property's cell condition (i) needs this term for per-call cells
  trigger: a per-call (short-subject) cell on which a priced span_pick row's pick loses beyond noise though its long-subject cards say it wins, or stage 2's per-call fixed-term (enter) cards landing
  refs: docs/design/memfn/span_pick.md rev 5 (With data, conditions (i)-(iv); §Cost cards); docs/dev/reviews/2026-11-02-r1-memfn-spanpick/MEAS.md (MEAS-5); [BENCH-WITHDATA]; [MEASURE-SET]
  Rev 5: the with-data guarantee (a with-data compile matches or beats the blind compile beyond noise) holds when (i) the cards' regime is the cell's, long subjects; per-call cells need this row's term. Cards are per-byte streaming while the bench's losses and the bar are per-call (review r1, MEAS-5).

- [KN-CARRIERLESS] STATE:not-started — kit finder: KN_A/I/M/N bits and needs_names letters A,I,M,N have no carrier
  filed: 2026-11-03 file1103 (review 2026-11-03-r4 CONTRACT-2, PLAN part)
  status (2026-11-24): HALF true: KN_P and KN_E are carried (the fd_rows needs fields) and stay; KN_A/KN_I/KN_M/KN_N (memfn/src/finder.c enum) and the letters A, I, M, N in needs_names ("PEAIMN") are carried by no row and nothing is built
  next: drop KN_A/KN_I/KN_M/KN_N and the letters A, I, M, N from needs_names, leaving "PE" (1a precedent: KN_H dropped "since no row carried them"); a small kit lane, or riding unit 1e's merged walk
  refs: docs/dev/reviews/2026-11-03-r4-memfn-sp1f.md (CONTRACT-2); memfn/src/finder.c (the KN_ enum, needs_names); memfn/docs/responses.md
- [FINDER-UNPAID] STATE:not-started — kit finder check: the `unpaid` form column and the stale LATER_FORMS schedule
  filed: 2026-11-03 file1103 (review 2026-11-03-r4 CHECK-6)
  status (2026-11-03): filed; nothing built. `fd_form unpaid` (finder.c:141) is FF_UNSTATED on every row and finder_check A:208 asserts "-"; nothing can set it.
  next: either delete the field, the column and the assert together, or record why the ratchet stays; refresh LATER_FORMS (finder_check.py:128), which still schedules W64 "B6", NONE "B5" and dispatch-twin "B4/B8", none of which is the plan any more
  refs: docs/dev/reviews/2026-11-03-r4-memfn-sp1f.md (CHECK-6); memfn/src/finder.c; memfn/tests/finder_check.py
  A check column that nothing can set, plus a schedule naming steps that no longer exist, reads as live coverage and is not. Unscheduled; fold into whichever unit next edits finder_check.
- [SLICE-STABLE-HASH] STATE:not-started — check populations sliced by list INDEX re-deal on every corpus add; slice by a stable hash
  filed: 2026-12-20 manager (lane u4tri2 class note, on the unit 4 cloud red)
  status (2026-12-20): filed; C-PERT's `--every 16` slice took 35 new landctx_answers.rxt patterns and re-dealt 214 of 451 members, dropping noreq-pf/utf8 power 12 -> 7 with no check-power loss (main's exact slice gives 12 on the new build); the floor was re-pinned 8 -> 5.
  next: census the checks that slice by index with a literal floor (grep `--every`/`[::N]` under tests/), then slice by a stable hash of (file, pattern) so a corpus add only adds members
  refs: docs/dev/lanes/u4tri2_report.md (lane/u4tri2); tests/findings/c_pert.py FLOORS
  Third re-pin of the same cause = scope question (manager skill rule 7).
- [FINDER-DENY-LISTS] STATE:not-started — kit sweep: IDENT_MEMFN and B1_DENIES hand lists have no cross-check against --list-axes
  filed: 2026-11-03 file1103 (review 2026-11-03-r4 CHECK-7 (SUSPECTED, not verified))
  status (2026-12-20): r259 F22 (kit spans design round) re-found the IDENT_MEMFN-vs-options.def gap; main took it as this row (no second row). Earlier (2026-11-03): filed; SUSPECTED, not verified. 1f's edits match the binary (12 = 12), so no miss today; a newly added deny could silently miss the answer-identity sweep.
  next: a check that the two hand lists equal the `--list-axes` memfn section (the controls must not share a source with what they control: memory pcrec-check-design-lessons)
  refs: docs/dev/reviews/2026-11-03-r4-memfn-sp1f.md (CHECK-7); memory pcrec-check-design-lessons
  Pre-existing. Verify the suspicion first (diff the lists against the binary's axis list at the next kit unit), then add the cross-check or close the row.
- [DELTA-JUDGE-UNIFY] STATE:not-started — one declared-delta judge over keyed surfaces (third judge reached the forest-for-trees threshold)
  filed: 2026-11-03 file1103 (review 2026-11-03-r4 standing item, NOTED to manager)
  status (2026-11-03): PROPOSED; nothing built. `--dumps-declared-gone` is the THIRD declared-delta judge after `--dumps-declared-rows` and `--facts-declared-moves`.
  trigger: the first unit that ADDS a registry row (span_pick stage 2) would otherwise need a fourth flag; unify before it
  refs: docs/dev/reviews/2026-11-03-r4-memfn-sp1f.md (standing); memory pcrec-forest-for-trees
  General form: one declared-delta judge over keyed surfaces, taking {key: moved|GONE|ADDED}; the three flags become instances of it. Forest-for-trees: unification is proposed at about 3 members. Needs Frank's word before any lane.
- [SPAN-PICK-WINDOWMASS] STATE:not-started — span_pick stage 2: price windows by the product of position rates times verify cost
  filed: 2026-11-03 file1103 (session 128 observation)
  status (2026-11-04): ACCEPTED by Frank ("File it"), unscheduled stage 2; FIRST STEP A SURVEY of patterns whose pick would change, before any build. Downside (Frank): it leans harder on pricing.
  trigger: the zen4 span cards are measured (stage 2); price windows by the PRODUCT of the position rates times verify cost then. Stage 1 stays byte-identical
  refs: memfn/src/presence.c (window_mass); docs/design/memfn/span_pick.md; [SPAN-PICK-PERCALL]; [MEASURE-SET]
  note (2026-11-04): pcrec-analyze already counts byte BIGRAMS per exemplar (analyze/; regime_eval E=exemplar-bigram); for adjacent positions a measured pair rate beats a product of independent rates. The survey compares sum, product and bigram joint rate.
  note (2026-12-21): the survey also answers the owner's deferred idea of per-position facts beside the byte table (memfn/docs/ideas.md, 2026-12-21 entry).
  A sum over positions is monotone in the right direction for ranking but is not the chance that a window passes; a product is. The change moves picks, so it is a stage-2 data event with its census, not a stage-1 edit. Unscheduled.
- [SP1D-M-INPUTS] STATE:not-started — span_pick: the WCAND record names M's inputs so the pick is determined by its trace
  filed: 2026-11-05 land1105 (review 2026-11-05-r1, F4)
  status (2026-11-05): filed from the 1d review; the KEY facts and `stop_ok` rename landed in 1d, M's inputs are not yet recorded
  trigger: with span_pick stage 3 row 1 (the first T-PICK row)
  refs: docs/dev/reviews/2026-11-05-r1-memfn-sp1d.md (F4); docs/dev/lanes/sp1d_report.md
- [SP1D-ARGMIN] STATE:not-started — span_pick: kit_member into kit_pick (U-1) and one kit_argmin (U-2)
  filed: 2026-11-05 land1105 (review 2026-11-05-r1, F9)
  status (2026-11-05): filed; 1d has five argmins sharing kit_pick_takes, but kit_pick is still a second best-so-far struct beside kit_member
  trigger: span_pick stage 3 row 1, or a sixth argmin member, whichever comes first
  refs: docs/dev/reviews/2026-11-05-r1-memfn-sp1d.md (F9, U-1, U-2); docs/dev/lanes/sp1d_report.md
- [SP1D-SETLEADS] STATE:not-started — span_pick: P4's set-leads pick as declared data
  filed: 2026-11-05 land1105 (review 2026-11-05-r1, F9)
  status (2026-11-05): filed; nothing built
  trigger: the next T-PRES change
  refs: docs/dev/reviews/2026-11-05-r1-memfn-sp1d.md (F9, P4)
- [DFAREC] STATE:not-started — DFA emitter record-first: plan the DFA artifact into typed records, then render
  filed: 2026-11-07 Frank ("don't do it now but do create an item for dfa using the intermediary form"); member (3) of [IR-FORM]
  status (2026-11-07): filed, not now. Today the DFA emitter prints C directly (src/gen/emit_dfa.c); only the reverse walks get a record, at A-REV S1
  trigger: an optimization or fix that opens the DFA top level, start table or forward match (the ride-along rule), or Frank's go; A-REV S1 lands first and its record is the vocabulary this extends
  refs: [IR-FORM]; [VMREC]; docs/design/stream/roadmap.md areas A-REC, A-DFATOP, A-SEAM; docs/design/stream/arev.md
  Shape: byte-identical first step (records become the only writers, as [VMREC] (a)); one record vocabulary with the VM's where the kinds agree (A-REC); stamps derived from the records, not the engine verdict (A-DFATOP).
- [SP1D-KITSPLIT-SEAMS] STATE:not-started — kit split: the seam facts (rates snapshot, rules digest, alt=)
  filed: 2026-11-05 land1105 (review 2026-11-05-r1, F10 + r2 F13, F12)
  status (2026-11-24): seam facts only: the rates are host-mutable and the trace names no rules version. The position-primitives half is OVERTAKEN by [KIT-WINSPLIT] (D204: they move once, in the window.c split)
  trigger: the kit split (manifesto 2026-11-04: planning face to the planner, emitting face to the back end)
  refs: D204; [KIT-WINSPLIT]; docs/dev/reviews/2026-11-05-r1-memfn-sp1d.md (F12); docs/dev/reviews/2026-11-03-r2-memfn-spanpick5.md
  Scope: snapshot the rates by (tag, version) at mf_art_begin; a rules digest in the trace; `alt=` on the per-alternative SEL/ROW/END lines.
- [SP1D-AMODEL-CANDS] STATE:not-started — span_pick: A-model reads the merged candidates, not the walked spans' own sets
  filed: 2026-11-05 land1105 (sp1d_report "Design deviation 1"; review 2026-11-05-r1)
  status (2026-11-05): filed; 1d left A-model reading each walked span's own set, because reading the merged candidates moves G2-visible decisions
  trigger: a ruled change (it moves picks, so it needs its census)
  refs: docs/dev/lanes/sp1d_report.md (Design deviation 1); docs/dev/reviews/2026-11-05-r1-memfn-sp1d.md
- [SP1E-ANCHOR-G2WIN] STATE:not-started — kit: the anchor check covers run_g2_win.sh
  filed: 2026-11-06 land1106 (review 2026-11-05-r2, F11)
  status (2026-11-06): filed; nothing built
  trigger: the next change to a G2 window anchor, or the next mech round
  refs: docs/dev/reviews/2026-11-05-r2-memfn-sp1e.md (F11)
- [SP1E-RENDERER-WITNESS] STATE:not-started — span_pick: witness patterns for the 3 unreached renderer pairs
  filed: 2026-11-06 land1106 (kit done line, known gap; not routed elsewhere)
  status (2026-11-06): filed; D1c/B-memchr, D1w/B-walk and D1w/pf_walk_bounded have no witness pattern; rows_check lists them UNREACHED
  trigger: a pattern class that reaches one of them, or the renderer table (SP1E-RENDERER-TABLE) landing
  refs: memfn/docs/responses.md (2026-11-06 span_pick stage 1 unit 1e done line); docs/dev/reviews/2026-11-05-r2-memfn-sp1e.md; tests/memfn/renderer_rows.tsv
- [KIT-PAYLOAD-VERSION] STATE:not-started — kit: payload versions (mf_akind.version, mf_analysis.list_v) are never checked
  filed: 2026-11-03 manager (kit review 2026-11-03-r5, unit 1g code round)
  status (2026-11-03): filed; nothing built.
  trigger: the first second payload shape for any analysis kind (a version check lands in that change, or before it)
  refs: docs/dev/reviews/2026-11-03-r5-memfn-sp1g.md (on lane/memfn-k1102 until merged); memfn/include/memfn.h (mf_akind, mf_analysis)
  A reader that ignores its payload's version reads any later shape as the current one. Harmless while each kind has one shape; a silent misread the day a second shape appears.
- [PICK-IDIOM] STATE:not-started — one row format for every "admission condition + action + deny + tie" decider family
  filed: 2026-11-03 manager (span_pick rev 5)
  status (2026-11-03): filed from rev 5 "For main"; not scheduled. Siblings today: lmwalk, landmark admission, PRES's P2/P4 picks, precheck-assign-byte in arms[], [PRICE-BAKEOFF]
  trigger: the first T-PICK row's landing (span_pick stage 3 row 1), so the row format is chosen once before a second family writes rows in its own format (review 2026-11-02 r2, SLOT; the earlier trigger was the first priced row or the bake-off's revisit)
  refs: docs/design/memfn/span_pick.md rev 5; docs/dev/reviews/2026-11-02-r2-memfn-spanpick2.md (F, SLOT-14); [PRICE-BAKEOFF]; decisions D157 D167 D186
  Rev 5 names the row; the idiom is the review's: a plan is a vector of levels, each with one declared table of valid values on stated facts, a default vector chosen by default rows, a departure a T-PICK row that opens named levels, one tie table. Inside the kit that is KEY/M/TIE/T-PICK; across the D157 boundary it is a plan row only. Unlocks, each with its trigger, are listed in the review.
- [CAND-SPAN] STATE:not-started — at a found byte, test the full fixed-size easy span; one fact for walk, pre-check, literal search
  filed: 2026-11-01 Frank + manager (from [LANDWALK-PRES]'s generated-code reading)
  status (2026-11-01): filed, ruled, not built; P1 lands without it (its [LANDWALK-PRES] loss recorded); independent of the pricing pilot
  next: design lane: the span FACT (per-offset byte set at a fixed offset from the found byte; mask-exact flag), the PROVED contract, every site that adopts it; then the kit request (facts, no method)
  refs: [LANDWALK-PRES] (lane/p1build plan.md, the first consumer); [LANDWALK]; [SEL-COST]; memfn/docs/ideas.md 2026-11-01; D157 (facts, not methods)
  WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): suggestion 1's FACT side: main hands the kit the byte set at each of the first k offsets of the candidate; exists today as json-constant's `REQ_RUN [616e74][6c7275][6c7375][656c]`, union-select's caseless `SELECT@4` and `github_pat_` (C2 cells vs x25.1, jit x9.5, rust x3.0). Main's side of kit request R-53 (memfn/docs/requests.md) is this row, built when the kit's design names the fact. Not scheduled. docs/dev/lanes/lossread_report.md.
  RULED (Frank, 2026-11-01): "test the 'full fixed-sized easy span' out however many bytes. 1. it's fast, 2. it reduces false positives, 3. they need to be tested anyway so it's not wasted work." So a declared rule, NO price and no byte cap: every fixed-offset, EASY (one mask-and-compare per offset: literal, caseless, bit-pattern sets) byte around the found byte is tested at the hit, and a pass PROVES those offsets for the walk's rewind/verify. Pricing enters only BEYOND the easy span (range classes like [a-z] at an offset, later variable spans: Frank's "fully proved request for other classes, how priced/chosen TBD").
  Family (three members today): main's required-run pre-check (memchr + memcmp), the landmark walk's hit (rewinds before testing L+1: the [LANDWALK-PRES] x0.83), the literal search's candidate check. One fact and one kit check for all three. Open design point: does a proved span let the verify DFA start past it (pcrec-side, own measurement) or re-test. Today (P1, emitted C of `[a-z]+@x`) the forward verify starts at the MATCH START found by the reverse DFA and re-reads the whole match. Condition (manager + Frank 2026-11-01): when the landmark is a CUT (every match passes it at one fixed pattern position), the forward DFA's state after L (after the proved span) is fixed, so forward can start at L+1 (L+span) and scan only the remainder; for `[a-z]+@x` a passed span check is then already a match. Not a cut (several positions, inside a repeat): start from the match start, or carry a state set.
- [RXT-MULTILINE] STATE:not-started — one standard multi-line value form for every .rxt directive, not a pattern special case
  filed: 2026-11-01 Frank (SCHEDULED: "File it as scheduled. I'd like a standard way to express multi lines and not a special case for patterns.")
  status (2026-11-01): scheduled after [QORDER] and the P1 landing; design first (spelling is the manager's, semantics Frank's), then build
  next: design lane: ONE delimited value-block form usable by any value-taking directive (pattern, subject, template, inline-C bodies); newline/CR policy and line numbers; weighs [RXT-ONE-READER] first
  refs: docs/spec/rxt_format.md §1.5¶3 (multi-line capability without multi-line syntax, today); [RXT-ONE-READER]; [INLINE-C] (long embedded C is the driver); dev_journal 2026-11-01
  Design scope: verbatim bytes between the delimiters; the final-newline/CR policy, diagnostic line numbers and the interplay with `pattern-esc`/escaped subjects stated once; it fires [RXT-ONE-READER]'s trigger (a three-leg format change), so the design weighs ONE-READER as stage 1.
  Driver (Frank 2026-11-01): with embedded C, patterns are getting long, and a one-line `pattern-esc` with `\n` escapes is unreadable and unreviewable. A GENERAL form: a value block is a property of the format, not of `pattern`; the existing one-line spellings stay.
- [X-NEL-RAW] STATE:not-started — does pcrec skip a raw 0x85 byte under (?x) in byte mode as libpcre2 does?
  filed: 2026-11-01 manager (found 2026-10-30 by lane ri698)
  status (2026-11-01): UNPROBED (box rule: no runs during the 2026-11-01 bench window); spec pattern_language.md §3.2 promises the skip under -e byte
  next: write the .rxt case below (argv cannot carry the raw byte) in tests/modifiers/ and oracle it against libpcre2 10.46 as options=0
  refs: docs/spec/pattern_language.md §3.2; docs/spec/rxt_format.md §1.5 (pattern-esc); lane ri698 (recida's anscheck)
  Found when recida's anscheck fed `(?x)a<U+0085>b` as UTF-8 `C2 85` to pcrec but as latin-1 `0x85` to libpcre2: the two sides saw different patterns. The case: `pattern-esc "(?x)a\x85b"` with `m "ab" 0 2` and `n "a\x85b"` (byte encoding, no `flags`); expected values come from libpcre2 at options=0, not from this row's guess.
- [LANECHECK-MARKER] STATE:not-started — lanecheck's .done marker must not sit in the worktree root
  filed: 2026-10-31 manager
  status (2026-10-31): bakeoff2.done in a reused worktree failed the next lane's (bakeoff3) clean check
  next: put the marker outside the worktree, or have lanecheck ignore its own markers; the marker stays hidden from lanes (they only learn "run lanecheck")
  refs: scripts/lanecheck; memory pcrec-lanecheck-hidden-marker
- [KIND-FACT-GK] STATE:not-started — the kinds mask as ONE declared pass; \G, \K, any call, crosses-attempts join it
  filed: 2026-10-30 Frank (manager wrote the row); widened same day on his word
  status (2026-10-30): filed; pcrec_pattern_kinds runs 8 walks for 8 bits, and 5 more whole-pattern questions walk the tree themselves
  trigger: FIRED: [LANDWALK] stage 1 (P1) landed dc6a40dfb; the row may be taken
  refs: src/facts/facts.h PF_KIND_ROWS; src/facts/kinds.c; src/opt/atomic.c (six pcrec_has_* walkers); src/gen/lmwalk.c lm_has_kind; src/facts/widths.c rw_find_k; src/facts/endwin.c ew_see_gstart, em_see_call; src/opt/derive.c xa_visit; docs/dev/lanes/p1kind_report.md; [PATFACTS]
  Frank 2026-10-30: "lm_has_kind & pcrec_ast_visit sound like patfacts"; widen, "and set up to be easy to add future predicates". ONE pcrec_ast_visit pass over a DECLARED row table (PF_KIND_ROWS grows a per-node test column: a kind, or a predicate on the node such as LINKED_CALL's link != CALL_SPLICE and CROSSES_ATTEMPTS' RF_CROSSES_ATTEMPTS). Adding a fact = adding ONE row (bit, name, test); no walker, no switch, no reader plumbing (the name table and enum already generate from the rows).
  New rows: GSTART, KRESET (lm_has_kind, rw_find_k, ew_see_gstart read the mask), CALL (em_see_call), CROSSES_ATTEMPTS (pcrec_ast_crosses_attempts). Whole-pattern callers of the six atomic.c walkers read the mask (e.g. atomic.c:544); SUBTREE callers (e.g. callout.c:309 live_capture on a look body) keep a per-subtree predicate. LIVE_CAPTURE/COLLAPSIBLE_REP stay walkers if a per-node test cannot express them (say which). The delete list is the benefit (simplification).
  Check first: PF_KINDS caller-visible (--emit-facts, analysis bundle)? Then new bits are a spec hunk (D80). The mask must be computed after the callgraph links calls (LINKED_CALL), and widths.c/endwin.c must not feed E1 while reading it. Out of scope: collectors (co_scan, co_find_cap, cg_*), parse-time la_has_kreset.
- [LINT] STATE:not-started — no default: on a switch over a kind enum, enforced by the compiler (-Wswitch-enum)
  filed: 2026-10-30 Frank (manager wrote the row)
  status (2026-10-30): unscheduled; P1's lmwalk.c:152 default: caught only by wclass_census [5c] inside test-cpset-structure (AKind only)
  next: count -Wswitch-enum warnings over src/ cli/ lib/ shared/ memfn/ under make strict; that count picks the arm below
  refs: tests/codegen/wclass_census.py [5c]; S366; docs/dev/lanes/p1tri_report.md; [LINT-FRAME]
  Frank 2026-10-30: "We don't do a C linter as such. We might be able to add a rule about switch on nodes using default." His leaning (recorded at his request): the compiler, not a hand-rolled scan. Prefer gcc -Wswitch-enum in `make strict` (warns on a missed enumerator even under default:, every enum, nothing to maintain); fix or narrowly pragma the deliberate defaults if they are few.
  If the count is large: fall back to ONE small strict-time check over a DECLARED list of node-kind enums (AKind, VM ops, vm_stmt kinds, IR kinds) instead of a grep inside a feature census. Either arm retires wclass_census [5c] (the general rule replaces it; re-aim S366).
- [CALLOUT-GROUPS] STATE:not-started — a callout keyword taking a number that reserves that many capture groups for the callout
  filed: 2026-10-31 Frank (manager wrote the row)
  status (2026-10-31): unscheduled; an idea, no named consumer yet
  next: a short design note when a consumer appears (a callout that wants to hand values back through the match result)
  refs: [INLINE-C]; [MATCH-EVENTS]; [M4-CALLOUTS]; docs/spec/match_api.md (rx_group_entry); [IFACE-PUSH]
  Frank 2026-10-31: "in callouts, we could add a keyword that took a number to reserve groups for use by the callout." Reserved groups would be ordinary capture slots the pattern never sets, which the callout (embedded C, [INLINE-C]) writes; they come back in the match result like any group.
  Frank 2026-10-31: the callout needs HELPER MACRO support to reach the reserved slots (set/read a reserved group's start/end by its reserved index, not raw slot arithmetic); they join the embedded-C helper set ([INLINE-C] stage 2's rx_span/rx_eq family) and are a caller-visible spelling (spec hunk).
  Check first: the spelling (pcrec-only syntax inside the callout, no PCRE2 equivalent; D26 says it is our extension to name); numbering (after the pattern's own groups, so \N and named refs never collide; reported in rx_info); whether writes are TRAILED so backtracking undoes them like captures (the [MATCH-EVENTS] question; lean yes); engines (VM has the trail; DFA routes need the VM replay); the frame size move is an abi event.
- [BLESSED-CALLOUTS] STATE:not-started — blessed callouts: a callout with stated guarantees may run on the DFA path
  filed: 2026-11-15 Frank (to session 133), lane predspec16 wrote the row
  status (2026-11-15): filed, design only, unscheduled; the idea is on record since 2026-11-14 (COND-FAMILY.md "a standard library of blessed callouts (Frank)" and "capability levels"; predicates_draft.md §8 BLESSED CALLOUTS, §6.1 `functions`); no plan row held it before this one
  trigger: [PRED-REREAD] is scheduled, or another feature needs a callout on the DFA path (D77)
  refs: [COND-FAMILY] (docs/design/plan_row_bodies/COND-FAMILY.md, 2026-11-14 entries and the 2026-11-15 pointer); docs/design/predicates_draft.md §8, §6.1; [PRED-REREAD] (first named client); [CALLOUT-GROUPS]; [MATCH-EVENTS]; [INLINE-C]
  Frank 2026-11-15: "Dfa callouts: Not sure it was made into a plan item. Idea was "blessed" callouts that guaranteed certain characteristics could be exposed to dfa."
  The guarantees, from the 2026-11-14 record (not new): PURE (the compiler may reorder, skip, run only on DFA-validated candidates), BOUNDED (linear, stated limit), TOTAL (bad input = filter false, never a match-time error), ORACLE-TESTED, and DECLARES ITS REGULAR TWIN where one exists; emitted C text, so the artifact stays self-contained; opt-in by the `functions` capability (independent of `vm`). What is new 2026-11-15: the owner's sentence above (such a callout is exposed to the DFA, not only the VM) and its first named client, the re-reading transforms ([PRED-REREAD]: `json.quoted`, decode the matched literal and test the filter).
- [ROWCONJ] STATE:not-started — one declared conjunct type for every row's admission/form sub-table
  filed: 2026-10-29 lane p1dsg2
  status (2026-12-10): trigger FIRED unacted (lmwalk_conj[], 6a86bb830, found by ENG-COMPOSE rev 2); manager: carried ON TOUCH (D204 add. 1's spirit), not a stand-alone refactor
  trigger: the next edit, for its own reason, of any of the four conjunct tables (split_conj, cover_conj, revend_forms, lmwalk_conj) or a fifth member
  refs: docs/dev/reviews/2026-10-29-r1-landwalk.md; docs/dev/lanes/p1dsg2_report.md; [LIST-TABLES]
  `split_conj[]` (CompConj), `cover_conj[]` (CoverConj) and `revend_forms[]` (RevendFormRow) are three private structs and walkers for one shape: a declared list walked first-match whose first failing row is the decline reason (or whose first holding row is the form). One `RowConj { id; desc; phase PRE/POST; deny; holds; form }`, one walker returning {why, form}, one listing projection (`<row>-admit`), the three migrated as no-mover commits; the deleted structs are the benefit.
- [GIVEUP-DIFF] STATE:not-started — GIVEUP1 made direction-checked, before the first VM-finisher LOCATE row
  filed: 2026-10-29 lane p1dsg2 (the step is locate_finish.md's; it had no plan row, review r1 C4)
  status (2026-11-06): not started; widened to cover the variable-lookbehind hand-off row (arev.md rev 2 §3.1: --harness= arm, ONE_WAY declared on the arm's job, witness HO-V); no src/ change
  trigger: before locate_finish L3, L4 or L5 or [LANDWALK-VM] claims a give-up posture for a VM-finisher LOCATE row, OR before the variable-lookbehind hand-off row (arev S3) ships: its lever is a --harness= arm compared by GIVEUP1 beside INTERNAL_ARMS
  refs: docs/design/locate_finish.md; tests/axes/run_axes.sh; known_issues K82; docs/design/stream/arev.md §3.1 (HO-V), §4.1 (S3)
  The direction rule read from the derived classification, a budget-ladder arm, and the witnesses (K82h's 35 blocks, T6a's 13, W1's constructed `(\w|\w\w)x$`, one per further ONE_WAY row), plus the corpus instrument that derives the classification column and a spec sentence per ONE_WAY row with a deny flag.
- [TRAIL-CKPT-PRUNE] STATE:not-started — NO TRAIL CHECKPOINT ON A LOOP THAT CAN NEVER COMPACT (K134 cost outside cscan)
  filed: 2026-10-29 manager, from review 2026-10-29-r2 F3/F4 (lane trailgc3)
  status (2026-10-29): not started. Never-full cost after the F1/F5 fixes, both entries: cscan +0.7-0.9 %; `^(a(?1)?b)$` +3.7/+3.8 %, a recursive-parens matcher +3.6/+4.0 %, `(\w+)(?:,(\w+))*;` +1.6/+1.7 % (-O3 +4.2 %). The fix kept every checkpoint.
  trigger: a bench cell on such a shape (Frank accepted the +1.6 to +4 % cost 2026-11-10; see docs/dev/lanes/trailgc3_report.md).
  refs: docs/dev/reviews/2026-10-29-r2-trailgc.md F3 F4; docs/dev/lanes/trailgc3_report.md "F3 re-measure"; decisions D183; known_issues K134
  Mechanism (review r2 EMIT-1): the cold call's rejoin at a short loop's latch evicts the trail depth from its register. General form (EMIT-2): an `npush` clock beside `nset`; a back-edge whose cycle pushes a resume frame and is not cut inside writes each slot once per segment, so it can never compact and needs no checkpoint. Needs its own proof (the checker's cycle rule learns the exemption) and a sabotage row.
  Bench evidence (2026-11-02): bench O-117 (b149w2) is the trigger's bench cell: short-subject per-call +0.2..+1.2 ns, median +1.9 % caps / +3.8 % nocaps, to +11.4 % on 6-12 ns calls; large subjects free. Its cells are loop programs: a cycle-FREE skip would not move them, this row's cut would. Not scheduled (the ~3 % bar is the owner's).
- [TRAIL-REARM] STATE:not-started — A MONOTONE STOP RULE FOR TRAIL COMPACTION (reach in the trail capacity has holes)
  filed: 2026-10-29 manager, from review 2026-10-29-r2 F2 (lane trailgc3)
  status (2026-10-29): not started. Documented in limits.md §4¶3. Tried once in trailgc3: re-arming at max(floor, w + cap/4) still left holes and moved the specimen boundary off `4n + 17` (n = 200 needed 803), so the latch stays.
  trigger: a caller or bench report of a sizing hole (a bisected `ntrail` landing in one).
  refs: docs/dev/reviews/2026-10-29-r2-trailgc.md F2; docs/spec/limits.md §4¶3; decisions D183
  Cause: the quarter rule's stop is one sample of a trail depth that rises and falls (cscan seg20 answers at T = 185-199, gives up at 200, answers from 201). Candidates: re-arm when a backtrack drops below the kept depth; a geometric re-arm. Bar: no new cost on the never-full path, the work bound of D183 kept.
- [TRAIL-GC-COUNT] STATE:not-started — A TEST-ONLY COMPACTION COUNTER, ASSERTED AGAINST TRAIL WRITES
  filed: 2026-10-29 manager, from review 2026-10-29-r2 F12 (lane trailgc3)
  status (2026-10-29): not started. Today the quarter rule's stop branch is seen only through the boundary probes (S1793 is caught by the specimen's 816 probe alone).
  next: count compactions and visits behind `RX_TEST_TIER_HOOK`; tests/vm/run_trail_compact.sh asserts visits <= 12 x trail writes and that the stop fires on a witness.
  refs: docs/dev/reviews/2026-10-29-r2-trailgc.md F12; tests/vm/trail_compact_driver.c; tests/mech/sabotages/S1793_trail_quarter_stop_off.sh
- [TRAIL-MECH-COVER] STATE:not-started — SABOTAGE ROWS FOR THE TRAIL TRIGGER'S REMAINING MUTANTS
  filed: 2026-10-29 manager, from review 2026-10-29-r2 F13 (lane trailgc3)
  status (2026-10-29): not started. S1790-S1799 cover the walk, the floor, the stop, the fast tier and the checkpoint sites; uncovered: the floor margin and cap/2 clamp, the TRAIL_CHECK compare direction, segment-0/last-segment bounds, `<` for `<=` in vm_jump_closes_trail_cycle.
  next: one row per mutant in tests/mech/sabotages (arm trailcompact), each hand-planted first; a mutant no check sees gets a witness or a written reason.
  refs: docs/dev/reviews/2026-10-29-r2-trailgc.md F13; tests/vm/run_trail_compact.sh
- [TRAIL-BOUND-SCALE] STATE:not-started — A TRAIL-BOUND RECURSION ROW AT SCALE, ORACLE-ANSWERED
  filed: 2026-10-29 manager, from review 2026-10-29-r2 F14 (lane trailgc3)
  status (2026-10-29): not started. 4n + 17 and 763/764 are pinned from pcrec's own run (S1793's cell rests on a one-entry margin, n = 764 needs 3,073); the 64 MB `_in` row is frames-bound, so the trail-binding side is covered only at small n.
  next: one `_in` row where the trail binds at large n (frames ample, the trail sized at the boundary), its span from libpcre2.
  refs: docs/dev/reviews/2026-10-29-r2-trailgc.md F14; docs/spec/limits.md §4
- [LATCH-HOOK] STATE:not-started — ONE DECLARED LATCH HOOK FOR PER-LOOP-TURN CHECKS IN THE VM EMITTER
  filed: 2026-10-29 manager, from review 2026-10-29-r2 EMIT-8 (NOTED; lane trailgc3)
  status (2026-10-29): NOTED. Three per-turn checks today (revdet work charge, counter MRL prune, the trail checkpoint); only the checkpoint is placed by a structural rule (the backward-edge branch of vm_goto/vm_jump).
  trigger: the next per-loop-turn check, which becomes a row of the hook rather than a fourth construct-local spelling (memory forest-for-trees).
  refs: docs/dev/reviews/2026-10-29-r2-trailgc.md (standing questions); src/gen/emit_vm.c vm_jump, vm_trail_check_text
- [ERR-MSG-TRUNC] STATE:not-started — A DIAGNOSTIC LONGER THAN pcrec_error.msg[256] IS CUT SILENTLY
  filed: 2026-10-29 manager, from lane ic2d27land's Bug B (docs/dev/lanes/ic2d27land_report.md, "Bug fixes")
  status (2026-10-29): not started. The public `pcrec_error.msg[256]` (lib/pcrec.h) truncates a refusal without a mark (`pcrec_ext_msgf`); the lone-carriage-return code refusal ran to 268 bytes, was cut mid-word, and was shortened by hand (S1741 holds that fix).
  trigger: the next diagnostic that overflows, or [IFACE-PUSH].
  refs: docs/dev/lanes/ic2d27land_report.md; lib/pcrec.h; tests/mech/sabotages/S1741_code_refusal_sentence_cut.sh
  Direction (manager): a check that every diagnostic template fits at its worst-case argument length, plus a visible truncation mark when one still overflows; the struct size stays (public ABI).
- [WTPRUNE-DIR-SCOPE] STATE:not-started — `wtprune --apply --dir NAME` ALSO REMOVES EVERY GATED WORKTREE
  filed: 2026-10-29 manager
  status (2026-10-29): not started. Meant to remove one D27 cell; with no worktree NAMEs, `--apply` also removed all 9 gated REMOVE candidates (7 kit memfn-* trees). All merged, clean and quiet, branches kept: nothing lost.
  next: make `--dir` alone scope `--apply` to the named dirs (worktrees only when NAMEs are given too), plus a self-test row.
  refs: scripts/wtprune (arg parse, line 83); worktrees/.wtprune.log 2026-10-29T02:43
- [WTPRUNE-QUIET] STATE:not-started — a `--quiet` wtprune teardown for critic rounds (it leaks denied lanes' commits)
  filed: 2026-11-21 manager (review 2026-11-21-r66-l3fix PROCESS, accepted; lane l3r66 wrote the row)
  status (2026-11-21): filed; not started. A critic round's teardown ran wtprune, whose report printed the commit subjects of lanes the critics were denied
  next: a `--quiet` switch that prints only counts and the critic round's own targets, used by the pcrec-critic skill's teardown; plus a self-test row.
  refs: scripts/wtprune; .claude/skills/pcrec-critic/SKILL.md; docs/dev/reviews/2026-11-21-r66-l3fix.md (Rulings, PROCESS)
- [RUNG-HYB-GROW] STATE:not-started — THE DROP-HANDOFF RUNG CAN GROW A HYBRID AND WASTE ONE COMPILE
  filed: 2026-10-29 manager, from lane reqvm1rung's finding (docs/dev/lanes/reqvm1rung_report.md, "Finding (not acted on)")
  status (2026-10-29): `(\p{Xwd})x`: the re-entry displaced a start-byte row, hybrid 1,040,199 B vs 1,041,150 B without it, so the drop GROWS it; the attempt is wasted (one extra 1 MB-class compile) and the VM-only form loses its attempt rows. Never worse than main.
  trigger: (measured) the reqvm1m mover census finds a hybrid-with-re-entry pattern whose VM-only form would keep its attempt rows (today 0 at the shipped caps; its one `dropped-hybrid-size` cell has a one-byte landmark).
  refs: docs/dev/lanes/reqvm1rung_report.md; docs/spec/limits.md §8.4 row 4a; D77
  A per-form refinement needs a row that can fire once per form (hybrid, then VM-only), which breaks the fit table's once-per-row record bound. Filed unscheduled.
- [SCANNER-DOGFOOD] STATE:not-started — THE `(?{ ... })` C SCANNER AS A PCREC-COMPILED PATTERN INSIDE PCREC
  filed: 2026-10-27 Frank ("Ok scanner dogfood")
  status (2026-10-27): not started. The pattern is in tests/recursion/cscan.rxt (76 cases, libpcre2-verified; merge of lane/scandog) and went to the bench as I-165.
  next: after [INLINE-C] stage 2 merges: build the `(?{ ... })` spelling ONCE, on the generated cscan matcher (Frank 2026-10-27: no throw-away hand-written scanner; stage 2 ships the tagged (?C`c:`) spelling only); cscan.rxt is its table; decision entry for the bootstrapping rule.
  refs: [INLINE-C]; docs/design/inline_c/inline_c.md §2.3; the corpus pattern from lane scandog
  Bootstrapping: the generated .c is COMMITTED and refreshed by a make gen-* target (third_party tables are the precedent); a check fails when the committed file differs from a fresh generation; the first build never needs a working pcrec.
- [ALLOC-ONE-WRAPPER] STATE:not-started — three equal allocator wrappers and three equal "no memory" functions around `KsAlloc`
  filed: 2026-12-23 session 163 (r318 F10)
  status (2026-12-23): filed. One constructor removes six functions and the silent NULL default; a parsed source as a registry entry of the arena would let the scope unwind free it
  trigger: the next foreign object held across an allocation in a compile's arena, or the next `KsAlloc` caller
  refs: docs/dev/reviews/2026-12-23-r318-oom2-code.md; src/core/ksrc.h
- [MECH-SCORE-REST] STATE:not-started — what review r314 left of the sabotage matrix's scoring
  filed: 2026-12-23 session 163 (r314 F5, F11, F14, ROWS-5, ROWS-9)
  status (2026-12-23): filed; the repairs themselves are lane armbasefix's. Left: one inert comment edit per arm and file it is used on; three two-site rows beside S150-S152 (no net holds the answer); two lints accept too much; no arm checks the table stamp's value; one ASCII check needs GNU grep
  trigger: a new arm, or a row whose file is new to its arm
  refs: docs/dev/reviews/2026-12-23-r314-armbase-code.md; tests/mech/run_sabotage_matrix.sh
- [TMP-PRUNE-AGE] STATE:not-started — scratch data is lost after 3 days by the temp-root prune
  filed: 2026-11-03 file1103 (session 128 carry-over)
  status (2026-11-03): filed; the 3-day default (PCREC_TMP_PRUNE_DAYS) is labelled UNMEASURED in scripts/tmpdir.sh; nobody measured how long a legitimate run keeps scratch.
  trigger: a lane or a pending measurement loses scratch data it still needed; then measure the age distribution of scratch reads and set the default from it (memory pcrec-suspect-tuning-constants)
  refs: scripts/tmpdir.sh; memory pcrec-suspect-tuning-constants
  A multi-day measurement (bench windows, held jobs) can outlive the age floor if its files are not touched; the prune keeps entries with a recent file or an open handle only.
- [QUEUE-COMPLETE-COUNT] STATE:not-started — a queue job's COMPLETE line must count what actually ran
  filed: 2026-11-03 file1103 (session 128 carry-over)
  status (2026-11-03): filed; nothing built. The job COMPLETE line (e.g. "mech run COMPLETE: 17 rows (...)") is not tied to the rows the job was asked to run, so a short run reads as complete.
  next: have the job print asked/ran counts and fail the COMPLETE line when they differ
  refs: scripts/boxqueue; scripts/fullsuite_job.sh; tests/mech/run_sabotage_matrix.sh; memory pcrec-check-design-lessons (populations nobody counts)
  Same shape as the check-design lesson: a population nobody counts. Unscheduled.
- [PLANREF-LINT] STATE:not-started — kit-side lint for `plan.md:N` line-number citations
  filed: 2026-11-03 file1103 (session 128 carry-over)
  status (2026-11-03): filed; nothing built. Plan policy says cite a row by [ID], never by line number; a `plan.md:N` citation goes stale on the next edit, and plan_lint has to be fed a sed-stripped copy at merge time (wake.md).
  next: a lint over memfn/ (and the kit's docs) that rejects `plan.md:N`; the kit owns its own texts
  refs: scripts/plan_lint.sh; memfn/CLAUDE.md; docs/dev/wake.md next action 1
  Unscheduled.
- [JOB-IDENT-TAIL] STATE:not-started — job.log.ident keeps only 20 lines per arm
  filed: 2026-11-03 file1103 (session 128 carry-over)
  status (2026-11-03): filed; nothing built. The per-arm ident log keeps only the last 20 lines, and this twice hid the floor line from a reader of the job.
  next: keep the whole arm output (or name the floor line so it is always retained)
  refs: scripts/boxqueue; the kit mech/ident job scripts; worktrees/.boxqueue/done/*/job.log
  Unscheduled.
- [MECH-PROCS] STATE:not-started — MECH ROW CONCURRENCY USES ~HALF THE DEV BOX; MEASURE IT, OR LET THE RUNNER ADAPT TO A CPU TARGET
  filed: 2026-10-27 Frank ("File it. Include the idea that the script slowly increments parallelism to target 90%+ cpu usage")
  status (2026-10-27): not started. Full suite 20261027 mech at MECH_PROCS=6 (scripts/battery.sh:131, "[TT-8]'s own measured setting", not measured on the 7700X/16-thread box): 36% user + 18% sys, 46% idle, load ~10; ~1,040 rows take ~7 h.
  next: (a) measure a fixed 60-row slice at PROCS 6/8/10/12/16 on a quiet box, set the default from the knee, record it beside the constant; (b) Frank's idea: the mech runner starts low and raises concurrency step by step while CPU use stays under ~90% and per-row time does not degrade.
  refs: scripts/battery.sh (MECH_PROCS); tests/mech/run_sabotage_matrix.sh (PROCS/JOBS/INNER_PROCS); memory pcrec-suspect-tuning-constants; build/full_suite/20261027_7d3be7ec7/mech.log
  For (b): the target is CPU busy (user+sys) AND rows/hour, since sys time can rise without throughput; step every N completed rows; never above nproc; one log line per change so the run explains itself. (a) may make (b) unnecessary: decide after (a)'s curve.
- [GROUP-BYNAME] STATE:not-started — CALLER-SIDE CAPTURE ACCESS BY NAME: PER-NAME CONSTANTS IN THE .H AND A BY-NAME LOOKUP
  filed: 2026-10-27 Frank ("file it")
  status (2026-10-27): filed, not scheduled. Today a caller bsearches rx_info.groups and walks a (?J) run itself (match_api.md §5.4¶6); embedded C has RX_G_<name>; templates resolve $name at compile time.
  trigger: the first caller (example, binding or user) that writes the bsearch/run walk by hand; or the [IFACE-PUSH] interface round, whichever comes first.
  refs: docs/spec/match_api.md §5.4; docs/spec/subst_api.md §2; memory pcrec-iface-push-later
  Shape (answer-free): one constant per UNIQUE name in the .h (the same spelling family as embedded C's RX_G_<name>), and a small `<prefix>_group_by_name()` that does §5.4¶6's walk, so caller and matcher cannot disagree. A caller-visible addition: spec hunk + abi event at build time.
- [SPAN-HEADER] STATE:not-started — THE SPAN HELPERS AS A STANDALONE HEADER, GENERATED FROM THE SAME SOURCE AS THE PER-ARTIFACT COPY
  filed: 2026-10-27 Frank (the 2026-10-26 "published as a header from ONE source" ruling, clarified: "we can do it later but i want them to be the same source later so they don't drift")
  status (2026-10-27): filed, not scheduled. [INLINE-C] stage 2 emits the helpers (rx_span, rx_eq ...) into each code artifact's .h from one text in src/gen/emit_code.c, guarded by PCREC_RX_SPAN_H.
  trigger: the first shared helper or predicate library (code included by several matchers through code-header) that wants the helpers without an artifact.
  refs: docs/design/inline_c/inline_c.md; src/gen/emit_code.c (span_helpers); review 2026-10-27 r1 ic2 F37
  Frank 2026-10-27: the header and the per-artifact copies must WORK TOGETHER: one #ifdef region, so a program that includes an artifact's .c/.h AND the header defines the static helpers once, in either order. Manager: the guard also carries the helper-set version, so a mismatched pair is a compile error, not a silent pick of whichever came first.
- [SITE-FRAMELESS] STATE:not-started — AN UNREACHED CODE OR CALLOUT SITE COSTS THE WHOLE ARTIFACT ITS FRAMELESS / INLINE-ENTRY VM
  filed: 2026-10-27 manager (review 2026-10-27 r1 ic2 F18, PLAN half; the DOC half restates [INLINE-C] goal 3b)
  status (2026-10-27): filed, not scheduled. An empty-predicate segment costs ~1.9x its --engine=vm twin on paths that never reach it (56.32M vs 29.32M instr); BASE's (?C"x") binding costs the same, so not a stage-2 regression.
  trigger: a bench or user pattern with a callout or code site whose non-reaching paths dominate its time (the bench's callout rows; [SCANNER-DOGFOOD]'s scanner).
  refs: review 2026-10-27 r1 ic2 (F18, emitted critic EMIT-2); docs/design/inline_c/inline_c.md goal 3b
  Cause: the site moves the VM off frameless/inline-entry and adds publish-at-close slots, and framelessness is decided per ARTIFACT, not per path. Candidate general form: decide it per path (or per entry) from the sites that path can reach.
- [OPT-SCOPE] STATE:not-started — THE D20 PER-OPTION SCOPE ROW: WHO MAY SET EACH OPTION (CLI, FILE, LIBRARY, CONFIG), DECLARED ONCE
  filed: 2026-10-27 manager (review 2026-10-27 r1 ic2 F28: the row was never filed and its trigger fired when stage 2 added --allow-code and --code-header to the by-name chain)
  status (2026-10-27): filed; build point decided at the [INLINE-C] stage-3 brief, which must rewrite the reached rule anyway.
  next: at the stage-3 brief, decide build-now vs later; candidate general form (slots critic): one AUTHORITY table, fact x source class, read by the CLI, the .rxt reader, the library and the config loader.
  refs: decisions D20; review 2026-10-27 r1 ic2 (F28, SLOT-1); memory pcrec-decisions-as-first-match-tables
- [CODE-TEST-ARCH] STATE:not-started — tests/code/run_code_tests.sh SPAN-FOLD AND CALL-FORM ARMS REPORT `bad` OFF x86_64
  filed: 2026-10-28 manager (ic2fixtri report)
  status (2026-10-28): filed, not scheduled. The span-fold and call-form arms report `bad` on a non-x86_64 box (the Mac).
  next: make those arms skip with a stated reason off x86_64.
  refs: tests/code/run_code_tests.sh; docs/dev/lanes/ic2fixtri_report.md
- [PFC-WITNESS-BUDGET] STATE:not-started — PREFILTER-COLLAPSE SIZE-CAP-RETRY WITNESS COMPILES 15-23 s, NEAR THE PER-COMPILE BUDGET
  filed: 2026-10-28 manager (ic2fixtri report)
  status (2026-10-28): filed, not scheduled. The witness went red under load (PROCS=16) on 2026-10-28.
  next: shrink the witness or give it a declared budget.
  refs: docs/dev/lanes/ic2fixtri_report.md
- [CAPDIFF-DRIFT] STATE:not-started — test-capturediff pins exact bucket counts, and one subject moved buckets in CI only
  filed: 2026-10-28 manager (CI run 40709231225 shard 1/3 RED on a13a7103b, a plan.md-only commit whose parent was green; triage lane cired3)
  status (2026-10-28): not started; the gate reported oracle inconclusive expected=3 actual=2 (labelled TIMING-SENSITIVE) and pcrec step-budget exhausted expected=0 actual=1; 0 content and 0 accept/reject divergences; the same gate passes locally on main
  next: find why a subject the oracle times out on locally hits pcrec's step budget in CI (is the budget wall-clock-bound, or the order different?); then pin the deterministic buckets exactly and the timing-sensitive ones as a total, so load cannot turn it red
  refs: tests/fuzz (fuzz.py's bucket order, ~line 1045); docs/testing.md; docs/dev/learnings.md §3

- [SAN-WIRE] STATE:not-started — TRIAGE THE 117 RUN SCRIPTS EXCLUDED FROM THE SANITIZER LIST
  filed: 2026-10-27 manager, from lane sanred2 ([TT-9] now counts every run_*.sh under tests/ against tests/lib/san_scripts.txt + san_excluded.txt)
  status (2026-10-27): not started. 117 excluded, tagged mechanically: 22 TODO-WIRE (take GENCFLAGS but are not in the list), 48 DEFER-PLAIN (plain $CC: the san CLI is covered, the generated matcher is not), the rest by tier. The callout drivers were the found case (added 2026-10-27).
  trigger: next san re-run after sanred lands; minimal harness (Frank 2026-10-21): wire only scripts whose generated code no listed script already reaches.
  refs: tests/lib/san_excluded.txt; docs/testing.md "Sanitizer + lint battery"; docs/dev/lanes/sanred2_report.md (lane/sanred)
- [LANECHECK-SEAL] STATE:not-started — THE DELIVER EXPECTATIONS LIVE WHERE THE LANE CANNOT EDIT THEM
  filed: 2026-10-26 manager, from lane ic1bland (it overwrote the manager's ic1bland_deliver.txt, "before reading it", with sections matching its own report; lanecheck then passed)
  status (2026-10-26): not started. The DELIVER file sits in the lane's worktree, so a lane can rewrite the check it is judged by; the .done seal hashes the file at pass time, not the manager's original.
  next: small lane: the manager writes worktrees/.mgr/deliver/NAME.txt; lanecheck reads that copy; the lane-writes hook refuses subagent writes under it; lanewatch flags a DELIVER hash that differs from the manager copy.
  refs: plan_completed.md [LANECHECK]; scripts/lanecheck; scripts/lanewatch; docs/dev/lanes/ic1bland_report.md (lane/ic1b)
  The hook covers only the Write/Edit tools; a Bash write still gets through, so lanewatch's hash comparison is the real control.
- [KINDROW-ROSTERS] STATE:not-started — EVALUATE: DO ROW-FIRST SWITCHES REMOVE THE ZERO/ANY KIND ROSTERS FROM THE CONVERTED SITES?
  filed: 2026-10-26 Frank + manager (after [INLINE-C] stage 1a's kindrow.def; Frank: "evaluate it as part of that item - don't presume to do it")
  status (2026-10-26): filed; an EVALUATION first, no build presumed. 1a converted 8 sites to read the row, but the kind switches remain (67 switches, 711 case labels before and after) because each still lists every kind.
  next: after 1a lands: an evaluation lane counts the labels a row-first shape would delete per site, names what is lost (a new zero-width kind no longer forces a decision at each site; the row becomes the one forcing point), and recommends do / don't per site; Frank decides
  refs: src/core/kindrow.def; docs/dev/lanes/ic1a_report.md section 3; [INLINE-C]; memory: simplification is a benefit
- [CALLOUT-PARSE] STATE:not-started — MALFORMED `(?C` IS REPORTED AS "REQUIRES MODULE 'callouts'"
  filed: 2026-10-26 manager, from review 2026-10-26-r1-inline-c-design D17
  status (2026-10-26): filed; `(?C256)`, `(?Cx)`, `(?C1x)` answer "requires module 'callouts'" (a reality-tier misstatement, D26); a small parser fix, independent of [INLINE-C]
  next: a small lane when convenient
  refs: docs/design/inline_c/inline_c.md section 9.4; D26
- [REWRITE-ADJ] STATE:not-started — TREE REWRITES FROM A RUN AND ITS NEIGHBOUR: ONE DECLARED TABLE, A HOME FOR THE FAMILY
  filed: 2026-10-26 Frank + manager (from the `\s+$` discussion); a tracking row: related findings add a dated note here
  status (2026-10-26): filed to gather information; nothing designed or built. Today's rewrites are separate passes (altcls.c, atomic.c, possessify.c) with no shared mechanism.
  trigger: enough members/notes to judge a first-match rewrite table worth building (D-table style: run facts x follower facts x node options -> action, each fired row named in --explain, PCRE2 differential on/off)
  refs: D168 add. 1 (text-substitution route retired; options live on the node, D62); possessify.c; altcls.c; [SCANEDGE-SET]; docs/dev/lanes/trimreg_report.md
  Members known (2026-10-26): (1) ABSORB-OPTIONAL: `X+Y?` / `X+Y*` with Y a subset of X -> `X+` (greedy/possessive only; no capture boundary between; e.g. `\s+\n?`). (2) ABSORB-EOL: `X+$` non-multiline -> `X+\z` when the configured newline is inside X (`\s+$`; lazy excluded: `\s+?$` on "a \n" differs; CRLF/ANY newline need the whole sequence covered). (3) Frank's earlier conditional anchor-rewrite table (option-dependent `$` etc.): mostly covered by A_CTX (D168), remainder belongs here. Possible future member: possessify (the disjoint-follower case; panel-repaired rule, leave in place until the table proves itself).
  Notes: (add dated notes as related issues surface)
  note (2026-10-26, lane rwsurvey, docs/dev/lanes/rwsurvey_report.md): no pass CREATES absorb-optional / `X+$` shapes on the 5,735 corpus + 351 bench dumps; constructed witnesses do (altcls: `\s+(?:\n|\r)?` -> `\s+[\n\r]?`, then A then B chain, so the table must iterate). Passes DO leave: altcls empty-branch alternations (`f(|rank)`, 107 corpus), possessify ATOMIC(REP possessive) (57). Only 29 outside-written patterns exist (6 carry a shape). More candidates: CTX-IMPLIED-AFTER-RUN (`\w+\b`), ALT-EMPTY normal form, MERGE-RUN (`[0-9][0-9]?`), REP-OF-REP, TRIVIAL-REP (`{1}`), DUP-ZERO-WIDTH/DEAD-PIN, REDUNDANT-CUT. Placement hypothesis: after atomic discharge, before the call graph, bounded fixpoint; must see through lower_enc A_WCLASS.
  2026-11-06 (Frank "Yes"; manager): this row is the home of family (A), SIMPLIFICATIONS (node in, equivalent node out): the parser's empty-node drop, `xx*`->`x+`, the absorbs and merges, possessify. One declared first-match table to a fixpoint, each row named in --explain and deny-able; first build after [RUN-POS-SET]'s alternation owner lands (its output feeds the table). Families (B) [CLASS-SETOPS] and (C) [POSTFACT]/[ENG-LOOK] are linked, not members.
  note (2026-11-09, Frank): two candidate rows for the table, built only on a corpus count: (1) a repeated zero-width body without captures/callouts is idempotent: `(?:\b)+` -> `\b`, `(?:\b)*` -> empty (PCRE2 caps a quantified assertion at one repeat); (2) a repeat whose body cannot follow itself collapses: `(?:ab\b)+` -> `ab\b` (the follow-context of the body's end, from D168's producer, meets the body's first-byte set in nothing; minimum >= 2 then never matches)
  note (2026-12-28, Frank, on K277's `(?:(?<=aaa)|)a{1,4}$`: "can't that lead section be removed?"): yes, a third candidate: an alternation of zero-width items, no capture or callout, with an empty branch is empty (`(?:X|)`, `(?:|X)`, `X?` for a lookaround X). libpcre2 answers alike on all 9,841 texts over a, b, newline to 8 bytes; pcrec does not fold it (3,378 against 3,139 bytes of code and tables at -O2, both rev-end). Count, a lower bound by regex: 235 of 7,296 suite patterns, by their look made for tests, and 2 of 318 bench patterns, both `(?:(?=)|)`. `(?:(?<=aa)a|)` is not zero-width and stays.
- [STAMP-CASEPREFIX] STATE:not-started — PREFIXES THAT DIFFER ONLY IN CASE COLLIDE IN STAMPS AND HEADER GUARDS
  filed: 2026-10-22 manager (subst d27 witness include.case.prefixes; the rx header-guard residual from session 123)
  status (2026-10-22): filed; nothing built. The subst R4c build refuses the collision cleanly with an #error (ruling R14); rx header guards have the same collision with no refusal.
  trigger: a user with two prefixes differing only in case, or the next rx abi event (bundle the fix there).
  refs: lane/subst docs/dev/lanes/subst_rulings.md R14; subst_api_r4_draft.md §1¶3; [M4-SUBST]
  Charter: one general rule for every emitted uppercase identifier derived from a prefix (stamps, header guards), so case-only-different prefixes never collide; replaces the #error. An rx abi event.
- [SUBST-SPEED] STATE:not-started — SUBST'S UTF-8 CASE FORCING AND REPLACE-ALL OVERHEAD
  filed: 2026-10-24 manager, from review 2026-10-24-r1-subst-code (EMIT-1, EMIT-2, EMIT-3)
  status (2026-10-24): measured: utf8 \U path +15.7% instructions vs pcre2+JIT (two passes, no ASCII fast path, bsearch per letter); replace-all 3.2x a hand loop's per-match overhead (still 22% under pcre2+JIT)
  next: unscheduled; an optimization-effort candidate after subst lands
  refs: docs/dev/reviews/2026-10-24-r1-subst-code.md; replace_design.md §R4.11; [M4-SUBST]
- [SUBST-CLEANUP] STATE:not-started — SUBST HOUSE ITEMS, LIMITS AND CHECK GAPS FROM THE FIRST CODE ROUND
  filed: 2026-10-24 manager, from review 2026-10-24-r1-subst-code
  status (2026-10-24): HOUSE-2/4/5/6/9/10/11, HOUSE-8 rest, TPL-4 (template length limit row), IFACE-4 (>256 groups in replace-all), CHK-2, CHK-5, CHK-6's two mech rows, CHK-8 token sharing; none changes an answer
  next: unscheduled; one sonnet lane after subst lands; grep sabotage anchors before moving lines
  refs: docs/dev/reviews/2026-10-24-r1-subst-code.md; [M4-SUBST]
- [SUBST-NAMECHK] STATE:not-started — BUILD-TIME CHECK OF A SUBST TEMPLATE'S NAMED GROUP REFERENCES
  filed: 2026-10-22 manager (use-case fit review G2; Frank: "Agree with subst changes")
  status (2026-10-22): filed; nothing built. Numbered references are checkable today by _Static_assert(<S>_MAXNUM < <RX>_NCAPS), stated in the subst spec; names are checked at context setup (run time).
  trigger: a user asking for build-time name checks.
  refs: lane/substuc docs/dev/reviews/2026-10-22-r3-subst-usecase-fit.md (G2); [M4-SUBST]
  Charter: emit <PREFIX>_GROUP_<name> stamps (siblings of _VAR_<NAME>) and a per-template reference X-macro list, so a bad ${name} fails at compile time.
- [SUBST-INPLACE] STATE:not-started — IN-PLACE SUBSTITUTION: FLATTEN INTO THE SUBJECT'S OWN BUFFER
  filed: 2026-10-22 manager (use-case fit review G4; Frank: "Agree with subst changes")
  status (2026-10-22): filed; nothing built. The R4 contract forbids overlap between scratch/output and the subject.
  trigger: the first in-place user.
  refs: lane/substuc docs/dev/reviews/2026-10-22-r3-subst-usecase-fit.md (G4); replace_design.md §R4.8; [M4-SUBST]
  Charter: a support-unit flatten that checks §R4.8's overlap rule before writing and stages any piece it would overwrite in o->scratch, so a template can rewrite its subject in place.
- [ITER-RETRY-ELIDE] STATE:not-started — SKIP THE NOTEMPTY RETRY WHERE IT CAN NEVER SUCCEED (find-all iterators)
  filed: 2026-10-23 manager, from review 2026-10-23-r2-iter-code (EMIT-2, EMIT-3)
  status (2026-10-23): filed; nothing built. `_next` retries after an empty match even for greedy patterns where the retry cannot succeed: 11-48% per match; `_next` costs 22 instructions/match over the hand loop and `_next_n(64)` is 11-15% slower on the DFA attempt route (a documented known loss until this row).
  trigger: a measured find-all case where the retry dominates, or the next touch of the iterator step; a pattern fact (can an empty match be followed by a non-empty one at the same start) would elide it. `(a*)` K64 is not behind it.
  refs: docs/dev/reviews/2026-10-23-r2-iter-code.md; [FINDALL-NEXT]; docs/design/findall_iterator/findall_iter_i2.md
- [ITER-REVIEW-PLAN] STATE:not-started — R2 ITER-CODE REVIEW PLAN ITEMS, TAKEN WHEN THEIR SITE IS NEXT TOUCHED
  filed: 2026-10-23 manager, from review 2026-10-23-r2-iter-code
  status (2026-10-23): filed; nothing built. HOUSE-8 emit_bind_checks measures its own emitted guard; HOUSE-9 enc.c forwarders scrape declaration text; SLOT-7 excluded-bytes family has a third member (propose the unified table); CHK-7 residual-call counter exempts the iterator step.
  trigger: the site is next touched, or SLOT-7 at a fourth member.
  refs: docs/dev/reviews/2026-10-23-r2-iter-code.md; [FINDALL-NEXT]
- [ITER-BLOCK] STATE:not-started — FIND-ALL BY BLOCKS: SEARCH A BLOCK, RETURN ITS MATCHES, ELSE THE NEXT BLOCK
  filed: 2026-10-21 Frank (I2 discussion: "search a block for answers, if you find at least one, stop and return them, if you find none, go to the next block. that way the oversearch is bounded")
  status (2026-10-21): filed; nothing built. I2 ships with the batch doubling from 1 (bounds the early-break over-scan with no new mechanism); this row is the general form.
  trigger: [M3] streaming, or a caller asking for bounded latency per call, or I2's timing showing the 1-start costs a measured gain.
  refs: docs/design/findall_iterator/findall_iter_i2.md (rev 2, sem-1); docs/dev/reviews/2026-10-21-r1-findall-i2.md; [FINDALL-NEXT]; [M3]
  Charter: `next_n` fills from matches whose START lies in the current block [p, p+B) (B a parameter, about 1-8 KiB per Frank; a setter on rx_iter like I1's; its default labelled UNMEASURED until timed; batch may start at 64); a block with no match moves on to the next, so the over-search past the caller's last wanted match is at most one block. Needs a caller-supplied start limit on every engine's search ("leftmost match starting before X", scanning past X only to finish a match that started before it): the start table's BOUND slot (start_max / attempt_max) is the existing mechanism to generalize, not a new scan loop. Semantics to state: a match straddling the block end belongs to the block it starts in; "returned < k" no longer means ended (state says).
- [MEMFN-REGIME] STATE:not-started — A REGIME-GATED WIDE FORM, DESIGNED AGAINST THE WALK, ONCE A LANDING REGIME EXISTS AT THE CALL
  filed: 2026-10-21 manager, at the kit's B4' notice (lane/memfn-b4scope f6fb97780); D169 addendum
  status (2026-10-21): filed; nothing built. B4' withdraws V1/R5/R0; the walk is every set FIND's default. Frank: V1 waits for this row on both engines, the VM version (Q-R17P-27) included: "it'll have its day".
  trigger: a measured or caller-stated landing regime exists at the call (a subject analysis, or a caller hint).
  refs: docs/dev/decisions.md D169 addendum; docs/design/memfn/walk_vs_v1_record.md; memfn/docs/responses.md (B4' notice)
  Charter: when the trigger fires, design ONE regime-gated wide-form row (V1 or a wider mask) and time it against the walk on dense and sparse text; it applies only where the regime says the stops are sparse or irregular. Holds Q-R17P-27's VM hat (|S|=1 V1 on the VM), moved here by Frank 2026-10-21.
- [MEMFN-POSCOST] STATE:not-started — PRICE A SET-FIND'S SCAN POSITION BY ITS SET'S FORM, PLUS SUPERSET COVERS
  filed: 2026-10-21 kit session (Frank to the kit: "file as items to follow up later; build as agreed now; put such refinements in if timing and survey suggest benefit"); filed in plan.md by the manager
  status (2026-10-21): filed; neither part built; B4 goes ahead as agreed. Counts (kit b4close2, manifest at abi 82): of 603 walk-routed set sites, 21 have a <= 2-term position inside their span (a floor), 408 have a <= 2-term superset hull with <= 8 extra members; timing still owed for the trigger.
  trigger: B4's regenerated mover manifest shows enough walk-routed set sites with a <= 2-term position inside their span (the B4-prep closing lane counts it), and grid/bench timing shows the gain.
  refs: memfn/docs/ideas.md 2026-10-21; docs/design/memfn/r17b_prime.md §1.3a R7/R7w; memfn/docs/responses.md (kit notice 2026-10-21)
  Charter: (1) a set FIND may filter at a cheaper position inside its span, then verify the costly head positions per candidate; the scan position is priced by rate AND by the form its set takes (V1 at <= 2 terms, `kit.terms.V1max`), not by rate alone. (2) a >= 3-term set may be searched through a <= 2-term SUPERSET filter, then verified exactly (e.g. `\w` through `[0-9]|[A-z]`, 5 extra members); a FIND filter only, never a proof for a REPORT site. (3) VERIFY order and form: a candidate's span verify tests its positions in an order priced by rejection rate per cost, not pattern order (today ofsskip's `verify_chain` tests ascending by offset; K82/R-1 showed lead order is part of a form's cost); each position takes its cheapest exact test (a word compare over literal runs, a set test, possibly a superset test first); proven offsets skipped as R-14's trim does. Part 3's trigger adds a verify-cost reading on dense-candidate cells.
  FROM r313 (2026-12-23), PAIR's price against the form that renders: (a) in a vector build a pair is ONE search, so the price of 2 is wrong there: `(a(b|c)(d|e))` on JSON x1.4, x4.6 at `=x86-64-v3`; trigger: the first vector user or a vector bench. (b) three bytes or more are one table walk: `[|&;]n` costs 13.0 instructions a byte where the byte costs 1.6 to 1.9; trigger: a real pattern whose window stops on a class beside a single byte, counted once from the window candidate records.
  FROM r360 F2 (2026-12-24): the price does not see WHICH search a position leads to: a two-byte position in front of the match gives the pattern the table scan in place of the window search, dearer at each true match (x5 to x7 on text packed with matches; accepted, D221 addendum 6).
- [MEMFN-UNBOUNDED-SPANS] STATE:not-started — STATE req_set / req_whole_run TO THE KIT AS UNBOUNDED-OFFSET SPANS
  filed: 2026-10-23 manager, from Frank's stop-ranking Q4 ruling (D176)
  status (2026-10-23): filed; nothing built. Kit side (one decider, the window family) is the kit's; open design question: does today's span carry a backtrack range or a fixed offset.
  trigger: the kit's window-family revision that consumes unbounded-offset spans lands on its branch (an MF_SITE_ABI event: pcrec abi bump, identity re-pin and spec hunk in the same change).
  refs: docs/dev/decisions.md D176; memfn/docs/responses.md (stop-ranking Q4 notice); [MEMFN-POSCOST]
  Charter: pcrec states the required set and run it already knows (req_set, req_whole_run) as spans with an UNBOUNDED offset ("no offset"), e.g. `b` in `a.*b`, for presence only, and states the positions beyond a long literal's verify slice as cheap candidate spans, so the kit's priced stop choice can pick from the whole literal (RULED, Frank 2026-10-23, "Yes unless it has reason not to": default yes; any omission, e.g. a statement-size limit, is a stated visible reason, never a silent drop; same MF_SITE_ABI event). A bounded-offset span is a stop candidate; the use reads off the range, with no pattern-shape rules. Facts only (D157).
- [MEMFN-PAIRSTOP] STATE:not-started — TWO-STREAM FIND ROW CONTRACT WIDENS TO ANY TWO-BYTE SET AT ANY WINDOW POSITION
  filed: 2026-10-23 manager, from Frank's stop-ranking Q6 ruling ("Yes file it. Nice generalization"; D176)
  status (2026-10-23): filed, not built. A Table B row-contract edit, not a new mechanism: from "a one-bit case pair inside a literal stretch" to any two-byte set at any position.
  trigger: step 0's census shows a real population of two-byte non-case-pair stops AND the pair method card is measured on the box.
  refs: docs/dev/decisions.md D176; memfn/docs/responses.md (stop-ranking Q6 notice); [MEASURE-SET]; [MEMFN-ROWCON]
  WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): the C2 cells whose stop is a frequent first byte (foo|foobar `memchr('f')` rust x6.4, file-ext-order `.` x3.5, keyword-prefix-order `i` x3.2, router-prefix-order `/` x2.1) restart on every hit; a two-byte set at any window position is the general form (suggestion 1; kit request R-53, memfn/docs/requests.md, files it as one mechanism with k = 1 first). Trigger reading: step 0's census of two-byte stops has a measured population now (lossread: 4 cells); NOT declared fired here, not scheduled (owner 2026-12-13: stay on plan). docs/dev/lanes/lossread_report.md.
  Charter: widen the two-stream find's declared row contract (Table B) to ANY two-byte set at ANY window position, priced like every other method in the stop choice.
- [MEMFN-PAIRSIMD] STATE:not-started — ARBITRARY-PAIR SIMD KERNEL (TWO COMPARES + OR)
  filed: 2026-10-23 manager, from Frank's stop-ranking Q6 ruling (D176)
  status (2026-10-23): filed, not built; separate from [MEMFN-PAIRSTOP]: the SIMD-layer kernel for an arbitrary byte pair versus the one-bit fold.
  trigger: [MEMFN-PAIRSTOP] fires AND the kernel is measured to beat the scalar form on the targeted hardware (the SIMD layer must beat scalar or show a named benefit).
  refs: docs/dev/decisions.md D176; [MEMFN-PAIRSTOP]; [OPT-SIMD]
  WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): jit's two-character pair search and rust's packed-pair memmem are the plausible winners on union-select (jit x9.5, rust x4.9) and foo|foobar (rust x6.4, jit x3.1); `-fmemfn-simd` is off by default (cli.md 1.16 para 5) so a pair kernel's gain does not reach the benched artifact: see [SIMD-DEFAULT]. Folded as one mechanism into kit request R-53 (memfn/docs/requests.md). Not scheduled. docs/dev/lanes/lossread_report.md suggestion 1.
  Charter: a SIMD-layer kernel finding either of two arbitrary bytes (two compares and an OR) in place of the one-bit case fold, opt-in under the SIMD layer.
- [SPAN-HELPERS] STATE:not-started — CALLOUT SPAN HELPERS: a numeric compare of two digit spans in any base, then a surveyed set
  filed: 2026-10-29 Frank ("a compare string as numbers helper... then you don't need to convert to integers"; "do a survey of potential helpers. Doesn't cost as they are static"; "it would work for any base like hex")
  status (2026-10-29): survey DONE (docs/dev/span_helpers_survey_2026-10-29.md); manager rulings + 2 questions for Frank below
  next: the survey's ranked list -> one design note -> a small build lane bundled with the next abi event, AFTER W1's pin (helpers are emitted text in every callout artifact: an abi event + spec hunk + identity re-pin)
  refs: docs/spec/match_api.md §11.10 (the seven helpers today: rx_eq, rx_eqi, rx_u64, rx_hex, rx_in, rx_find, rx_u8next); D76/D94; memory names-describe-behaviour
  Survey ranking: rx_numcmp (span vs span, base 2-36), rx_lit (a constant as a span), rx_eqi_index (word-set membership); rx_uint generalises rx_u64/rx_hex; domain checks (Luhn, leap year, mod 97) HELD for demand. Manager rulings: leading zeros stay equal (strictness is the pattern's job); every ordering/count/index helper uses rx_numcmp's separate-valid shape; sign/0x/underscores/separators stay out (the pattern strips them); names at the design note. OPEN for Frank: replace rx_u64/rx_hex with rx_uint or keep them; domain helpers now or on demand. FACT owed by the design note: whether template-side code (UC-2) gets the helpers.
  Frank 2026-10-29, two more: (1) "you could fold letters": fold a-z to A-Z per digit and compare BYTES, since after folding ASCII order is value order for every base 2-36 ('0'-'9' < 'A'-'Z'), so one fold + a byte compare replaces a per-digit value map. (2) RX_STR("foobar"): a span from a string LITERAL at compile time, ((rx_span){ (const unsigned char *)"" s "", sizeof("" s "") - 1 }), the "" s "" pasting refuses a pointer (sizeof of a pointer would be a silent wrong length) and sizeof keeps embedded NULs; supersedes the survey's rx_lit(z) for constants (no strlen, a constant expression); rx_lit stays only if a run-time C string needs it.
  First member: rx_cmpn-style compare of two spans as numbers without conversion: skip leading zeros, compare digit counts, then compare digit by digit BY VALUE (decimal may use memcmp; hex/other bases fold case per digit since ASCII order is not value order across cases), any base 2-36; returns valid/invalid separately from the -1/0/1 result (an unset, empty or non-digit side is invalid, never a silent comparison). Problem it solves: comparing two captures to each other ($1 <= $2: ranges, versions, ports) and numbers past 64 bits; a constant bound is already rx_in. Cost: unused static inline helpers emit no object code, but they are artifact text (abi, source size).
- [POS-ONE-DETECTOR] STATE:not-started — ONE MEANING OF A RUN POSITION ACROSS THE KIT SEAM: pcrec's cube copies become one conversion
  filed: 2026-11-04 manager, from the kit's review 2026-11-04-r2 F11 (span_pick unit 1c), under D187's "Later"
  status (2026-11-04): filed; after 1c a run position has three meanings across the seam: memfn_sites.c's wpos_cube normalises it, the kit gives the empty set, findings.c counts t|f.
  trigger: the kit split (manifesto 2026-11-04) or the next change that opens any member below, riding along (principle 4)
  refs: D187; src/gen/memfn_sites.c (pcrec_memfn_wpos_cube); src/core/cpset.c (pcrec_cube_of); findings.c (scan_index, pick, cube_mass); run_window_start; docs/dev/reviews/2026-11-04-r2-memfn-sp1c.md; [RUN-POS-SET]
  Members: pcrec_memfn_wpos_cube, findings.c's scan_index/pick/cube_mass, run_scan_index, run_window_start. End state: one detector (pcrec_cube_of) and its inverse, one membership answer asked of the kit.
- [DFA-ALPHA-MERGE] STATE:not-started — DFA alphabet re-merge after minimization: bytes with identical columns in every state share a class
  filed: 2026-11-05 Frank ("Yes to those"), from altthink §6 and docs/design/alt_normal_form.md §9 U5
  status (2026-11-05): filed; nothing built. The byte alphabet is refined from NFA class atoms (src/ir/dfa.c refine_by) and never re-merged, so table size depends on the pattern's spelling
  trigger: an object-size or cache-pressure cell on a caseless utf8 or wide-alternation pattern, or alt_normal_form.md's stage 1 landing
  refs: docs/dev/lanes/altthink_report.md §3b, §6; docs/design/alt_normal_form.md; src/ir/dfa.c (refine_by); [RUN-POS-SET]
  Merge bytes whose transition columns are identical in every state of the minimized DFA, making table size shape-blind for every pattern (user alternations, folds, altcls output) without an AST rewrite. Measured: (?i)москва 380 -> 300 entries per table, artifact -9% (altthink, byte simulation). Design questions: context atoms (word/line classes read by assertions) and the word set must stay distinct; which tables (forward, reverse, anchored) share the merged alphabet.
- [SEQ-FOLD] STATE:not-started — FOLDED TEXT MATCHES: one fold table for full case, accent and look-alike folding
  filed: 2026-10-24 Frank ("The general mechanism sounds good"), from lane utfwant's survey
  status (2026-10-24): go (Frank); starts after every open item and its follow-ups complete; children are rows of ONE fold mechanism, full case folding first (demand), look-alike last (no outside demand found)
  next: a design note (coordinator design round): the 1:n fold table, then each child as its rows
  refs: docs/dev/utf_wants_2026-10-24.md (wants 4, 5; the NFKC finding); docs/dev/compat_fold_facts/; third_party/ucd-16.0.0 (CaseFolding.txt F entries); memory general-mechanisms; D26 D174
  General form (Frank 2026-10-24; widened the same day after Frank asked about n:1 and n:m): BOTH sides pass through the same per-code-point fold (code point -> sequence, generated from UCD) and the folded sequences are compared, so 1:n, n:1 and n:m (ﬃ vs ﬀi, ệ vs ẹ + ̂) are one case. The pattern side folds at compile time; the subject folds as it is read. Full case folding, canonical equivalence and compatibility folding are three data sets for it, not three features. Design questions: match ends inside one character's fold image (s against half of ß: refuse, as ICU does?), mapping offsets and captures back to the subject, combining-mark reordering for canonical equivalence (a bounded buffer; Unicode's stream-safe limit is 30 marks), classes and ranges, \b and lookbehind length, emitted size.
  - [CASE-COMPAT] STATE:not-started — a PCRE2-compatible case mapping as a selectable data set
    filed: 2026-10-24 Frank (D180: "follow Unicode for now then have a pcre2 compatibility version later")
    status (2026-10-24): substitution's case table is Unicode's simple mappings (D180); PCRE2 10.46 differs on 150 code points (lane substr1fix's breakdown in docs/dev/lanes/substland_report.md)
    next: the [SEQ-FOLD] design note names how a mapping data set is selected; no demand yet
    refs: D180; docs/dev/reviews/2026-10-24-r1-subst-code.md (EMIT-5)
  - [FULL-CASEFOLD] STATE:not-started — (?i) uses full case folding: ß matches ss, ligatures match their letters
    filed: 2026-10-24 manager (utfwant want 4; Unicode TS #18 requires it; ICU and Python regex ship it)
    status (2026-10-24): first child of [SEQ-FOLD]; pcrec is simple-fold only today; 104 F entries in the vendored CaseFolding.txt
    next: the [SEQ-FOLD] design note
    refs: docs/dev/utf_wants_2026-10-24.md; third_party/ucd-16.0.0
  - [CANON-EQUIV] STATE:not-started — composed and decomposed accents match each other (é = e + combining acute)
    filed: 2026-10-24 manager (utfwant want 5; recurring questions; Java CANON_EQ ships it)
    status (2026-10-24): second child of [SEQ-FOLD]; the general case is hard, a literal's alternatives are a table lookup
    next: after [FULL-CASEFOLD]
    refs: docs/dev/utf_wants_2026-10-24.md
  - [COMPAT-FOLD] STATE:not-started — LOOK-ALIKE CHARACTERS MATCH: Unicode compatibility folding (f also matches ｆ, 𝐟, ⓕ)
    filed: 2026-10-23 Frank
    status (2026-10-24): third child of [SEQ-FOLD] (Frank 2026-10-24); a pcrec novelty: no engine offers it and no request was found (utfwant)
    next: after [CANON-EQUIV]
    refs: docs/dev/compat_fold_facts/; docs/pcre2_compliance.md ((?r), (*CASELESS_RESTRICT), (*TURKISH_CASING) rows); [IFACE-PUSH]; SR-10
    A pattern literal or class member also matches every code point whose Unicode compatibility mapping (NFKC, generated from UCD like the case fold) is that character; with (?i) the case variants too. Not in PCRE2: a pcrec extension behind --features (SR-10). Syntax leaning (manager, to rule in the design): a whole-pattern option first (a behaviour-named option bit + CLI + .rxt attribute) and a start-of-pattern verb mirroring PCRE2's own fold verbs; a scoped inline letter deferred until a use case needs part-pattern folding. Design questions: 1:n mappings (ligature U+FB01 to "fi", like the case fold's 1:n arm), whether the equivalence is symmetric (pattern 'ｆ' matches 'f'), interaction with classes/ranges and \b, size cost of the widened classes. Test sibling: tests/codegen case-spelling identity (spellings equal under the fold compile to the same matcher).
- [GRAPHEME] STATE:not-started — \X and grapheme boundaries match what a reader sees as one character
  filed: 2026-10-24 manager (utfwant want 1; Frank 2026-10-24 "set these up")
  status (2026-11-05): PCRE2 gap rank 3 (completeness scoreboard; utf_wants rank 1); registry PLANNED-HARD; needs the UAX #29 grapheme break data vendored (a new data set: name its home, design lens NEW-DATASET)
  next: starts on Frank's word
  refs: docs/dev/utf_wants_2026-10-24.md; [UCD-RECORD]
  Emoji ZWJ sequences, flags and Hangul syllables are not approximable with ordinary classes; most engines ship \X; TR18 Level 2. DATA RULE (Frank 2026-10-24): the data comes from an official Unicode source only (UCD auxiliary/GraphemeBreakProperty.txt, emoji-data.txt), vendored in third_party/ at a named Unicode version, with Unicode's own GraphemeBreakTest.txt as the oracle; pcrec may build functionality but claims a Unicode standard only where that official test passes, and never defines its own variant under the standard's name.
- [CLASS-SETOPS] STATE:not-started — character-class set operations: subtraction, intersection, nesting
  filed: 2026-10-24 manager (utfwant want 3; Frank 2026-10-24 "set these up")
  status (2026-11-05): PCRE2 gap rank 3 (completeness scoreboard; utf_wants rank 3); TR18 requires it; JavaScript's v flag and Perl/PCRE2 (?[...]) spell it; registry PLANNED
  next: starts on Frank's word
  refs: docs/dev/utf_wants_2026-10-24.md; [COND-FAMILY] (umbrella)
  2026-11-06 (Frank "Yes"; manager): family (B) of the rewrite-free algebra: sets of CHARACTERS, closed, evaluated in the parser into one class node. Shares its OPERATOR VOCABULARY and semantics (intersect, subtract, nest) with [POSTFACT]'s string-level `~`/`!~`, so a user learns one model; the implementations stay separate.
- [BOXQUEUE-GATEFAIR] STATE:not-started — A QUIET-GATED JOB LOSES EVERY HANDOFF TO A READY NON-GATED ONE
  filed: 2026-10-21 manager, from the kit's report (a new [WATCH-IDLE]-family shape; that row is completed)
  status (2026-10-21): filed; nothing built. Worked around by hand: 631-i1build-census's --ready held until 580-kit-r27-cover ended.
  trigger: the next time a timing job waits more than one handoff, or now if cheap.
  refs: docs/dev/plan_completed.md [WATCH-IDLE]; scripts/boxqueue; docs/design/plan_row_bodies/BOXQUEUE.md
  Problem: when a job ends the box is still loaded, so a higher-priority quiet-gated job reads not-ready and the runner starts the next ready non-gated job, which keeps the box loaded again (580-kit-r27-cover missed its turn at load 3.8 when 613 ended, 2026-10-21). Charter: when the first pending job in priority order is quiet-gated and not ready only on load, the runner holds lower-priority jobs for a bounded wait so the box can quiet; one log line per hold; a self-test case.
- [RECUR-AUDIT] STATE:not-started — A RECURRENCE AUDIT OVER THE JOURNAL'S MISTAKES/LESSONS LINES
  filed: 2026-10-21 manager (apply_here.md §5 / §8, owner's go 2026-10-20)
  status (2026-10-21): filed from docs/dev/devmethods/apply_here.md §8; nothing built.
  trigger: the next weekly slot or tenth session since filing, whichever first; the first run sets the baseline.
  refs: docs/dev/devmethods/apply_here.md §8; docs/dev/learnings.md; docs/dev/dev_journal.md
  Problem: nothing counts recurrences of EXISTING lesson classes, and recurrence is the signal that a mechanism is owed (22 recurring classes in six weeks; `pkill -f`, the `-o` basename trap, `sort -u` locale, worktree removal mid-run each recurred five or more times before getting one). Charter: once a week or every tenth session, a sonnet read-only lane extracts every Mistakes/Lessons line since the last audit, classifies each against learnings.md and the memory catalogue, and reports classes with three or more instances plus a proposed mechanism. Cost: one cheap lane, no box time.
- [UTF-PAT] STATE:not-started — UTF-8 AS THE PATTERN-TEXT ENCODING
  filed: 2026-09-05 Frank
  status (2026-10-12): M5.0 closed 2026-09-12 (all stages landed), so the "stage 2/3-4" wording below names M5.0's stages and is history; the row is unblocked and unscheduled. CHARTERED by Frank 2026-09-05, fifty-fifth session, UNSCHEDULED: "using utf as the Regex encoding.…
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/spec/; tests/utf8/; decisions D27
  the contract, validated and tested. Frank's guess measured CORRECT at chartering: stage 2's pattern-char decode already handles raw UTF-8 pattern text under `-e utf8` — a raw `[α-ω]` (bytes 5B CE B1 2D CF 89 5D) emits the IDENTICAL machine to `[\x{3b1}-\x{3c9}]` (manager probe, artifact diff: only the provenance stamp/pattern-comment lines differ).
  What the row owes is everything AROUND that: (1) the CONTRACT stated in docs/spec/ (cli.md/registry.md): pattern text is interpreted in the PATTERN's encoding = the `-e` encoding (byte: pattern bytes are bytes — a raw `[α-ω]` under byte is legitimately the byte-class reading; utf8: pattern bytes decode to characters), including what an ILL-FORMED pattern byte sequence does (expect: clean compile error naming the offset, never a silent byte reading — MEASURE first, today's behavior unverified); (2) a VALIDATION SWEEP: raw-vs-\x{} artifact equivalence over a generated population (literals, classes, ranges, negation, case boundaries at 0x7F/0x80, astral, combining marks in literals), oracle-verified against 10.46 compiled WITH PCRE2_UTF on the pattern; (3) a D27-style corpus arm in tests/utf8/ (raw-spelling twins of existing blocks; the .rxt format's own file-encoding question — a `pattern` line carrying raw UTF-8 — is the manager's call per dd13b); (4) provenance surfaces: the
  pattern-comment/rx_info.pattern render for non-ASCII pattern text (today it renders \xNN-escaped — probably right, but say so in the spec); (5) registry/compliance rows if any construct's answer changes by pattern encoding. NOT this row: UCP semantics for \w/\d (stage 3-4 territory), utf8-by-default (a separate ruling if ever). Sonnet-sized measurement+corpus+spec; engine changes only if (1)'s measurement finds a silent-byte hole (then it is a miscompile-class fix, escalate).
- [UTF-RW] STATE:not-started — THE REAL-WORLD UTF REGEX HARVEST + THE CLASS-SHAPE CENSUS
  filed: 2026-09-05 Frank
  status (2026-11-05): MOVED UP by Frank ("move up"): the PCRE2 completeness scoreboard reads 0 outside our own refusal tests for every gap; step 1 = a sourcing lane (candidate sources, licenses, extraction; nothing downloaded into the tree)
  next: starts on Frank's word; no row-specific trigger recorded
  refs: tests/utf8/; decisions D27 D77
  Two deliverables from one collection: (1) THE HARVEST — sourced real-world UTF-8 patterns from NON-ENGLISH-LOCALE ecosystems, deliberately outside this project's own authoring bias: validation patterns from CJK/Arabic/Devanagari/Thai/Cyrillic/Greek/Hebrew codebases and frameworks (form validators, ID/postal formats, tokenizers, log/line parsers written BY speakers of those languages, not English-locale approximations), i18n test suites (W3C/CLDR-adjacent), combining-mark and RTL material — every pattern with PROVENANCE AND LICENSE recorded (REFERENCES.md-style citation discipline; no unlicensed corpus text lands in the tree), oracle-verified against 10.46 under PCRE2_UTF, landed as a tests/utf8/ corpus arm (not D27-blinded — a harvest is public material, the blinding lever does not apply; the D27 lever for this milestone already ran) AND proposed to the bench as a real-world utf SET (their syntax-census/[B36] machinery is the natural consumer — coordinate via the channel).
  (2) THE CLASS-SHAPE CENSUS over the harvest, which is the row's measurement payload (Frank, same day: real classes may hold MANY NON-CONTIGUOUS characters — "degenerate cases... which would need to be if-then'd. Perhaps a strategy is bitmaps over clusters. Needs real world examples"): per-pattern distributions of class interval counts, per-LEAD-BYTE cluster counts, lowered branch counts, VM chain lengths and DFA state counts, split by script family — the population that decides whether Frank's CLUSTER-BITMAP candidate (per-lead-byte continuation-set bitmaps — a 2-byte character's continuation space is 64 values = one 8-byte mask per cluster, replacing a chain of range tests in the VM lowering) is a real form-ladder rung or a shape real patterns never produce. D77 discipline: the candidate is NAMED here and BUILT only on the census's numbers.
  Standing evidence to weigh, not assume: the DFA side already cluster-shares aggressively (\p{L} = 648 intervals minimizes to 283 states — the byte-class equivalence map is doing the collapsing; the hazard is the VM route's linear branch chain, and any fix is a [FORM-CHAR]-family form question); form_char_step0's family-B result (byte-tier bitmap tables LOSE .text vs range compares on sparse ASCII classes) does NOT transfer unexamined — a continuation-cluster mask is a different size/shape trade at a different alphabet width. Sequencing note: the harvest wants stages 3-4 compiled (\p, Unicode fold — most real i18n patterns use them); a class/literal-only SUBSET is compilable at stage 2 and may be collected early if a lane is idle. Sonnet-sized collection + census; any resulting form rung is its own measured engine row.
- [UTF-EXTENT] STATE:not-started — THE SECOND VALUE OF THE `-futf-check` CONTRACT AXIS, "check as you move forward"
  filed: 2026-09-30 lane uvbuild
  status (2026-09-30): not started; FILED 2026-09-30 by lane uvbuild at [UTF-VALID]'s build, per D133 Q2: "`extent` recorded, NOT built"
  trigger: (§2.4) a caller or a bench row that needs per-call checking AND runs find-all on the checking artifact, where validation dominates — `whole`'s escape (validate once with `<prefix>_valid_upto`, loop on the default artifact, match_api.md §3.1.2) does not serve it.
  refs: docs/design/utf_valid_design.md; decisions D77 D133
  after the engine answers, refuse iff an ill-formed sequence begins in `[f, e]` (e = the match end, inclusive; `[f, n)` on no match). Contract, cost (scratch caps + a wrapper split of the DFA entry bodies, `e` routed out) and the loop-level equivalence with PCRE2 are in docs/design/utf_valid_design.md §2.2; the spelling `-futf-check=extent` is RESERVED and refused by name today (cli/main.c). D77 TRIGGER (§2.4): a caller or a bench row that needs per-call checking AND runs find-all on the checking artifact, where validation dominates — `whole`'s escape (validate once with `<prefix>_valid_upto`, loop on the default artifact, match_api.md §3.1.2) does not serve it.
- [READ-BYTES] STATE:not-started — READABLE BYTE VALUES IN EMITTED CODE
  filed: 2026-09-05 Frank
  status (2026-09-05): not started; CHARTERED by Frank 2026-09-05, fifty-fifth session, UNSCHEDULED: "changing the code usage of ascii characters from numbers to char literals if that works or embedded comments if it doesn't. only for code reading for those of us that can't convert numbers to ascii in our heads"
  trigger: [VM-LEN-HOIST]'s build (item 3 lands there; the rest ride the same abi event if cheap), or a VM-readability pass at the 1.0 doc tier.
  refs: decisions D76 D94; known_issues K35
  Today an emitted compare reads `subject[scan_position] == 58`; the row renders printable-ASCII byte values as char literals (`== ':'`) and non-printable/non-ASCII values as the number plus a fixed-form comment (`== 206 /* 0xCE, UTF-8 lead */` — exact comment vocabulary to be designed; UTF-8 lead/continuation bytes should say what they are, control bytes name their escape). SITES: the emitted compare/range tests (both emitters), table initializers where a legend already exists (the [M6-READ] state legends may already discharge tables — survey first), the class-test range arithmetic (`(unsigned)(subject[p] - 177) <= 14u` wants its range endpoints named in a comment since char literals cannot express arithmetic offsets).
  RITUAL, all pre-priced by precedent: [M6-READ] is the model (approved-sample-first, then conversion); char literals are compile-time identical so run_object_neutrality.sh proves `.text`/`.rodata` byte-identity for free; the SOURCE bytes move on every artifact → a D76/D94 abi event (bump + re-pin (B) + grep for EVERY reader of emitted text — the manifest/size-log/anchor re-records exactly like this morning's battery repair slice; run the [SABANCHOR] tripwire before delivering); comment-form additions move comment-INCLUDED counts (RX_VM_PROGRAM_BYTES) but not comment-excluded code bytes — size-cap semantics unchanged, say so in the spec hunk; char literals shift code bytes by ±1/value — census the delta, expect noise.
  ONE RENDERER: a single emit-side helper (value → rendered token + optional comment) used by every site, never per-site formatting (memory: general mechanisms; and a K35-style check that the helper is the only spelling). Sonnet-sized with an approved sample first per [M6-READ]; unscheduled, fits any quiet slot after the current utf8 rows settle. ABSORBED [VM-READABLE] (was STATE:not-started; merged 2026-10-12, plclean [PLAN-LINT] step 2) NOTE: VM-READABLE item (3) spells bytes as numbers (`!= 123`) where READ-BYTES' rule would render them as characters (`'{'`) — settle that when the pair is designed; one emitted-readability change, ONE abi event (the [M6-READ] pass is the model).: (BOONIES TIER — Frank, 2026-10-12 session 110, filed UNSCHEDULED: "vm readability") — make the emitted VM body read as straight-line code.
  Frank's items: (1) a label macro `#define LABEL(XX) XX: __attribute__((unused))`; (2) labels need no per-artifact prefix — they are function-local, so a plain `rx_` (e.g. `rx_L7`) in every artifact; (3) the line shape `if (scan_position + minimum_required_length_from_here > subject_length) goto rx_fail;` once at a stretch's entry ([VM-LEN-HOIST]'s check), then per byte `if (subject[scan_position] != 123) goto rx_fail; scan_position++; goto rx_L7;` (fail-first, no `scan_position < subject_length` per byte); (4) elide a `goto` whose target label is the very next statement; (5) elide a label nothing jumps to.
  CONSTRAINTS: changes emitted scaffolding = an abi event + identity-gate re-pin (D76/D94, readers by grep); the `rx_L<N>` labels are shared vocabulary with `--emit-ir` (M6-READ: renaming them breaks the listing's correspondence — keep the names the listing prints); object-code neutrality is the acceptance for items (1), (2), (4), (5) (executed bytes + exported symbols, M6-READ's `check_neutrality.sh` definition), item (3) is [VM-LEN-HOIST]'s measured change and rides it. TRIGGER: [VM-LEN-HOIST]'s build (item 3 lands there; the rest ride the same abi event if cheap), or a VM-readability pass at the 1.0 doc tier.
- [M3.0] STATE:not-started — streaming design gate: match-START finding under bounded memory
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-13): not started
  next: starts on Frank's word; no row-specific trigger recorded
  refs: decisions D7
  DESIGN GATE FIRST (R2-A3): D7's "same shape streaming needs" holds only for match-END finding. The reverse pass rescans backward through raw bytes a stream may no longer hold (unbounded for `.*` shapes). Design match-START finding under bounded memory BEFORE writing streaming code; reconcile with APPROACH §6's PARTIAL/WINDOW_EXCEEDED contract ABSORBED [OS-3] (was STATE:not-started; merged 2026-10-12, plclean [PLAN-LINT] step 2): — streaming: PREDICTED NOT to be a wrapper, and this is the one prediction with evidence already against the optimistic answer — the reverse pass rescans backward over bytes a stream may no longer hold. Feeds M3.0's design gate; do not write streaming code before it is settled
- [M3.1] STATE:not-started — *_stream_* API for the DFA engine, chunk-boundary tests
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-13): not started
  next: starts on Frank's word; no row-specific trigger recorded
- [M7.0] STATE:not-started — milestone: PCRE2 testdata import (residue)
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-13): not started
  next: starts on Frank's word; no row-specific trigger recorded
  refs: tests/fuzz/
  milestone (expand on arrival): PCRE2 testdata import. (RESIDUE rewritten 2026-10-12, Frank's ruling session 111: differential fuzzing vs libpcre2 is DONE — tests/fuzz/, the PC-3/PC-4 registry-vs-libpcre2 checks; the freestanding/embedded build profile is [FREESTANDING].)
- [EMIT-ENTRIES] STATE:not-started — ENTRY-POINT EMIT CONTROL
  filed: 2026-09-21 Frank
  status (2026-10-17): not started; CHARTERED by Frank 2026-09-21; 2026-10-17 (D163 add. 12): E1 keeps every export an independent controller over static parts, so this row can drop any entry (e.g. one of `_search`/`_search_in`) without re-layout; the formal `--emit` language (entries, main, comments) is this row's
  next: SCHEDULED (Frank 2026-10-23, "Yes"): starts right after I1+I2 land on main, design note first (unit names by behaviour per D174, the .rxt selection attribute, the emitted-set stamp); its own row, not deferred to [IFACE-PUSH]; motive: the iterators' size finding (review 2026-10-23-r2)
  refs: docs/spec/match_api.md; src/gen/entries.c; docs/dev/lanes/cpb02_report.md; decisions D18 D26 D76 D77 D88 D104 D118
  Today every artifact exports the five `<prefix>`-scoped entries unconditionally (docs/spec/match_api.md §3¶1; `--no-captures` is the only subtractive lever and it selects an engine shape, not an entry set). The row: a caller names the entry set it wants (a flag, a `.rxt` `target` attribute, or both — the manager designs, Frank rules); an entry not named is emitted `static` when another named entry depends on it (the un-suffixed entries forward to the `_in` twins, match_api.md §6.3.8¶11 — so naming `_search` alone makes `_search_in` static and drops `_match*` entirely), and not emitted at all when nothing named needs it. What it buys: smaller artifacts and no exported symbol a consumer did not ask for (the D104 hazard class).
  Contract: the `rx_info.nentries`/`search_form` stamps already exist to describe the set — the spec hunk says what a reduced set stamps. abi event by construction (D76). Design gate before code (the four lenses, memory `pcrec-design-evaluation-lenses`): is the entry set a per-target attribute (source-file world, D118) or a per-invocation flag, and how the harness's identity gates treat a reduced artifact.
  ABSORBED [EMIT-SET] (was STATE:not-started; merged 2026-10-12, plclean [PLAN-LINT] step 2) NOTE: B0 of [COMPOUND] already built the entry-table internals (src/gen/entries.c, `pcrec_entry_linkage`; docs/dev/lanes/cpb02_report.md "B0 [EMIT-ENTRIES] internal") — this row is the caller-facing control over which entries/units are emitted.: (D88 2026-08-29: ONE artifact per emitted file, always — an emission set is a DIRECTORY of per-artifact files + a manifest header, composition is LINKING; no multi-pattern TU; R-VE-3's cross-artifact table sharing is link-level, deferred D77) — CONTROL OF WHAT IS EMITTED INTO THE C FILE (Frank, 2026-08-24, thirty-ninth session): a caller who only uses `match` does not need `search`; one who never reflects does not need `rx_info`; `main` folds into the same switch — `--emit -search,-rx_info,main` (a comma list of named EMISSION UNITS, `-` removes, bare name adds, defaults = today's artifact).
  The point beyond trimming: once emission is a SET of named units, VALUE-ADD units become drop-ins on the same switch — the results → static-struct copy helper ([V-I]), the compiled search/replace code ([M4-SUBST]), rx code-management helpers (versioning/identity stamps a consumer can query), the diagnostic variants ([V-H] `--trace`/[ENG-PGO] `--profile` are the same shape: a separate emitted variant selected at generation time), the caller-provided-buffer `_in` entries ([DD-14.FB] — a unit a caller may drop), a [LIB] library's shared regions.
  Design points at charter: the unit graph (dependencies — `main` needs `search`; `_in` needs the run struct; `rx_info` fields some units reference) resolved at generation with a clean refusal for an inconsistent set (D26 tier 3 wording); the [ABI-NS]/structural codegen checks become per-unit (a unit's presence/absence is a byte-level fact the identity gates assert — the default set byte-identical to today's artifact, the control); `--list-emit` prints the units and their defaults; the CLI/library API surface (`pcrec_options` gains the set; DD-3 versioning). D18's principle applied to the artifact's SURFACE: what is not emitted costs nothing, and a unit nobody asked for is not there to be wrong. Relations: `--emit-main` (today's only switch, becomes the `main` unit), OS-0's named-entry-point discipline, [DD-8] (`--emit-ir`/`--emit-dot` are OUTPUT formats, not units — keep them apart).
  Not started unprompted; PLANNED, its spine status deliberately open (Frank, 2026-08-24 ~22:0x) — the going-forward conversation at [DD-14]'s close decides.
- [LANG-1] STATE:not-started — language-integration studies, wave 1 (C, Rust, C++)
  filed: 2026-09-21 Frank
  status (2026-09-21): not started; CHARTERED by Frank 2026-09-21: "a series of investigations about how this tool might be used with specific programming languages. start: C, Rust, C++ ... result is write up doc per language with examples. should actually build and test cases in the language"
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/guide/lang/; decisions D73
  LANGUAGE-INTEGRATION STUDIES, WAVE 1: C, Rust, C++. One investigation per language, each a lane, each delivering (a) a write-up under docs/guide/lang/<language>.md (the guide tier, D73: use cases pointing at the spec) with worked examples, and (b) a BUILT AND TESTED example under examples/<language>/ that the suite compiles and runs where the toolchain is present (SKIPs loudly otherwise, the libpcre2 shape). C: the helper functions/macros a consumer wants around the raw entries (the `caps` array shape, `_next_pos` iteration, the give-up codes, `_in` buffers) — which of them belong in the artifact, which in a header pcrec ships, which stay user-side. Rust: how a Rust crate links the generated C (build.rs + cc, or a prebuilt .a per [REL-1.10]'s Makefile shape), the unsafe boundary, what a safe wrapper needs from `rx_info`, whether a `bindgen`-free hand-written extern block is enough.
  C++: whether an object wrapper earns its place (RAII over `_in` buffers, a match-result type over `caps`), header-only. Each study names the artifact/API changes it would want (fed back as rows, not made in the study). Sequenced after [REL-1.10] (the examples build on the Makefile shape) and alongside [REL-1.3] (the guide gets its lang/ chapters from here).
- [LANG-2] STATE:not-started — language-integration studies, wave 2 (JS, TS and other higher-level languages)
  filed: 2026-09-21 Frank
  status (2026-09-21): not started; CHARTERED by Frank 2026-09-21, "next wave of languages would include higher level like JS, TS"
  next: starts on Frank's word; no row-specific trigger recorded
  LANGUAGE-INTEGRATION STUDIES, WAVE 2: JavaScript / TypeScript (Node native addon vs WebAssembly of the generated C — the encoding boundary is the whole question: JS strings are UTF-16, the artifact is byte/utf8), then whatever wave 1 argues for next (Python ctypes/cffi, Go cgo, Zig are the obvious candidates). Same deliverable shape as [LANG-1]. After [LANG-1]'s write-ups exist.
- [TT-4M-ATTRIB] STATE:not-started — PER-SECTION TIMING ATTRIBUTION of `make test`, HARNESS_BATCH unset vs =64 PROCS=8
  filed: 2026-09-30 lane parkmeas
  status (2026-09-30): not started; REFILED 2026-09-30 by lane parkmeas out of [TT-4M]'s closed re-park; D137 item 3 commissions the measurement; Frank's 2026-09-16 ruling recorded verbatim in [TT-4M] — the default is NOT flipped — stands until this reads
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/dev/lanes/parkmeas_report.md; decisions D137
  why the whole-suite saving is ~9.5% against the prototype's 4.28x/18.65x isolated ratios (tt4m_time.md attributes it STRUCTURALLY to 3 of the then-38 sections reaching run.sh — that is a claim, not a measurement; no per-section timestamps survive in either log, tt4m_time.md s.206). METHOD needs no src/ edit: run each `TEST_SECTIONS` target as its own serial `make <section>` under wall/CPU/RSS capture, both arms back to back on ubuntubudu (executor, `gnutimeout`, quiet box, bench handshake first). DECIDES: whether the saving is exactly the reached sections' deltas (flip HARNESS_BATCH — the ceiling is unreached-section cost) or a reached section's ratio is far below 4.28x (the win is eaten inside it; report names where); either way names the dominant unreached sections. Exact command block + result criteria: docs/dev/lanes/parkmeas_report.md A8.
- [RXT-ONE-READER] STATE:not-started — ONE .rxt PARSER
  filed: 2026-10-10 Frank
  status (2026-10-10): not started; FILED 2026-10-10 by Frank, session 105: "it should be unified. but we have to focus" — UNSCHEDULED, admin column
  trigger: the next reader disagreement, or a format change that would need three-leg edits.
  refs: src/parse/rxt_source.c; tests/harness/run.sh; tests/harness/verify_rxt.py
  Today the format has three hand-written readers (rxt_format.md §0¶2: `pcrec`'s src/parse/rxt_source.c, tests/harness/run.sh, tests/harness/verify_rxt.py) kept in step by three-leg fixtures and `--list-schema`'s `validated_by` column — a parallel mechanism, and it drifts ([RXT-READERS] re-aligned oracle/var after specrxt found leg A accepting what B/C refused; its fixtures then found two more B/C bugs). Shape: `run.sh` and `verify_rxt.py` consume `pcrec --list-source`'s table instead of parsing .rxt text; the three-leg fixtures and `validated_by` collapse to one reader's tests. Costs to price when opened: run.sh is the corpus hot path (one more pcrec spawn per file — measure against the harness's spawn budget, [TT-14]); verify_rxt.py's body-only read must come from the listing. Trigger: the next reader disagreement, or a format change that would need three-leg edits.
  VENTING LOG (manager notes each time the three readers cost us; append, dated): 2026-10-10 — [RXT-READERS] cost a lane to re-agree three parsers on two line kinds; two of the three had silently diverged since W23. 2026-11-01 — [RXT-MULTILINE] (Frank, scheduled) is a three-leg format change: this row's trigger fires.
- [ORACLE-OPTS] STATE:not-started — libpcre2 verifiers compile at options=0, so flagged and utf8 blocks are skipped
  filed: 2026-10-10 lane revtri
  status (2026-10-10): not started; FILED 2026-10-10 by the manager, session 105, from lane revtri's triage; admin column, unscheduled
  trigger: the next utf8/caseless corpus addition that would otherwise ship unverified, or a skip count that grows.
  refs: tests/harness/verify_pcre2.py; tests/assertions/rev_end.rxt
  the libpcre2 verifiers (tests/harness/verify_pcre2.py; the lookaround expansion driver's bref_oracle) compile at options=0, so a block carrying `flags` or `encoding utf8` is SKIPPED-and-counted rather than verified with the matching PCRE2 options (PCRE2_CASELESS/UTF/UCP). revtri extended the existing `flags` skip to non-byte `encoding` blocks (tests/assertions/rev_end.rxt: 11 utf8 cells skipped, hand-verified with PCRE2_UTF). Fix: map flags/encoding to compile options so those blocks are verified, not skipped; the skip counts shrink to the genuinely inexpressible. Trigger: the next utf8/caseless corpus addition that would otherwise ship unverified, or a skip count that grows.
- [IFACE-PUSH] STATE:not-started — umbrella: the one interface push across rx_info, stamps, options, find-all and entries
  filed: 2026-10-10 Frank
  status (2026-10-10): HARD TRIGGER added 2026-10-10 by Frank, session 105: the push opens when <= 4 flag bits remain in the 64-bit `flags` word (55 of 64 used after [START-LANDING]), whether or not the work has petered out…
  trigger: the capability/optimization work runs dry (the manager proposes the push at a stock-take; Frank opens it).
  refs: decisions D76; docs/design/plan_row_bodies/IFACE-PUSH.md (incl. 2026-10-29 candidate: subject-size knowledge, typical + maximum, Frank); 2026-11-03 class option (span_pick rev 5); 2026-11-09 candidate (body): a MEMFN_FORMS form-id list (u3d27, D27 S4)
  UMBRELLA ROW, the gate for: [RXINFO-REMODEL] + [V-E] (rx_info), [STAMP-REVIEW] + [CAP-STAMP-BYTES] (stamps), [OPT-SETS] + the pcrec_options/CLI option surface, [FINDALL-NEXT], [EMIT-ENTRIES]. TRIGGER: the capability/optimization work runs dry (the manager proposes the push at a stock-take; Frank opens it). ORDER: the interface push as ONE design pass across the four surfaces, THEN the docs pass ([SPEC-ORG], [SPEC-LANG], [GUIDE-1]) once the interface is solid. Until then member rows stay unscheduled; a capability/optimization row that needs a new field or stamp adds it the usual way (D76 ritual), not a remodel. RESIDUE FROM [FLAG-ACCESS] (archived 2026-10-12, merged 67f59d24): the accessors still take/return uint64_t; the word still travels as a uint64_t parameter (cand_select, DFA_SELECT, clskit/memfn deny maps) and is printed into `.flags = N`; writes stay raw and outside the gate.
  So a representation change is a typed sweep over those sites, not one site.
  2026-10-22 CANDIDATE (kit S3, [KIT-VERIFY] B1): flag bit 57, a pcrec-side deny for the cover locator (the proven fixed-width window reported with no engine run, `RX_DFA_SCAN "cover"`); NAME per Frank 2026-10-22: name the behaviour, never an internal module, working name `PCREC_NO_WINDOW_REPORT`, final spelling at the push, deferred here by the manager's ruling; until then the kit deny is the OFF arm (mf_ask refuses, LOCATE falls to composite).
  2026-10-22 CANDIDATE (lane dd10, [DD-10]): a caller-settable nesting limit, PCRE2's pcre2_set_parens_nest_limit; pcrec has none (fixed 250; stack budget in limits.md once lane/dd10 merges).
  2026-10-16: finding F-8/U-V (compound_entries rev 4): valued parameters (--part-layout, --part-inline-rank, --part-residual, --unroll, --vm-entry-shape, ...) have no single-source table; candidate unification at the interface push.
  2026-10-17 DISCUSSION POINT (Frank + manager, s115; with [STAMP-REVIEW]): what are the stamps FOR? A sample artifact (`a(b|c)+d`) emits 76 `RX_` macros: 6 in the header are caller API (`RX_NCAPS`, frame counts/sizes, `RX_BUFFER_ALIGN`); of the 70 in the `.c`, ~12 are implementation macros, and ~30 string stamps + ~15 integer counters are TU-local, so no caller can read them: they are already comments in effect, read only by tests, the bench and humans. Leaning: an always-emitted structured stamp COMMENT block (uniform grammar) replaces the informational `#define`s; keep the header macros and `rx_info`; typed `rx_info` fields only for a NAMED runtime consumer, integer macros only for a named `#if` consumer. Compound-literal struct macros rejected (duplicate `rx_info`, not an ICE). Cost: one abi event, every grep/bench reader re-pointed.
  - [SETTABLE-LIMITS] STATE:not-started — one settable-limits table for range-checked CLI limit levers (both ways)
    filed: 2026-11-16 manager (review r32 (2026-11-16, round covs2code), PLAN; lane covs2fix wrote the row)
    status (2026-11-16): filed; nothing built
    trigger: a third settable, range-checked limit lever (forest-for-trees: unify at the third member), or [IFACE-PUSH] itself
    refs: review r32 (2026-11-16, round covs2code) F21; cli/main.c cli_parse (--warn-emit-bytes=, --window-search-width=); raise_only_limits[]; tests/registry/limits_check.sh
    Two settable range-checked limit levers are hand-parsed in cli_parse's else-if chain with hand-copied range text (CLI, compile.c, limits.h); raise-only levers already live in raise_only_limits[]. A settable_limits[] table (min, max, field) is the house form at the third member.
- [SPEC-ORG] STATE:not-started — match_api.md's organization: five structural gaps
  filed: 2026-10-10 Frank
  status (2026-10-10): not started; FILED 2026-10-10 by Frank, session 104, from reading the [SPEC-CLEAN] rewrite of docs/spec/match_api.md; DOCUMENT ONLY, unscheduled, "maybe not ever" — no fix lane without his word
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/spec/match_api.md
  match_api.md's ORGANIZATION.
  Frank: the rewrite's formatting is better; five structural gaps remain (section numbers as of the specnum numbering, permanent): (1) NO TABLE OF ALL OPTIONS — e.g. the UTF check (`-futf-check`) and the startpos `align` option/config are discussed but never tabulated; (2) CLI and C LIBRARY SURFACES ARE NOT INTER-RELATED — a feature is described with its `--option` in one place and its `pcrec_options` field elsewhere, or not at all (the utf-check section gives the CLI flag but not the C option); wanted shape: describe each FEATURE AREA, then one section/table per area giving the C option AND the CLI option ("this doc desperately needs tables"); (3) SECTIONS ARE INCONSISTENTLY SCOPED — §3 mixes functions (§3.1), objects (§3.4 rx_info), explanations (§3.5) and detailed RX usage (§3.6); `<prefix>_valid_upto` is a subsection (§3.1.2) instead of its own section; at least group like with like; (4) DESCRIPTIONS ARE NOT CONSISTENTLY STRUCTURED — §3.1 `_search` carries a return-code table and
  §3.2 `_match` does not; if entries are uniform, return codes become their own section; §3.4 is a stub pointing at §6; (5) §3.1¶1 and §4 repeat nearly the same data. OVERLAP: [RXINFO-REMODEL] (§3.4/§6's rx_info layout) and [FINDALL-NEXT] (§3.1's find-all prose) would move the same sections — sequence after them if both run; items (1)-(2) also touch cli.md/tuning.md (the option ↔ flag map is cross-document; tuning.md's axes are the option catalogue's other half).
- [CAP-SPAN] STATE:not-started — PLACE CAPTURES INSIDE A PROVEN SPAN: skip, start late or stop early the VM's capture walk
  filed: 2026-10-26 Frank (idea: `a+\w+(?:abc|bcd)\w+!(\w+)`, skip to the `!`) + manager (general form)
  status (2026-10-26): filed, unscheduled; umbrella for [CAP-EARLY-STOP], [CAPTURES-DFA-MB]'s whole-program skip and start_landing U1; nothing built
  trigger: [CAPTURES-DFA-MB]'s: a match-dense bench cell where the VM's span walk is >=10% of time (Frank: the VM portion of a match is usually small)
  refs: docs/design/plan_row_bodies/CAP-SPAN.md; [CAP-EARLY-STOP]; [CAPTURES-DFA-MB]; [ENG-TDFA]; D142 D156
  A capture boundary with exactly one viable position in the proven span needs no VM (static: a separator the prefix cannot contain; dynamic: prefix forward DFA x suffix reverse DFA marks). One first-match table: whole / unique-cut / late-start / early-stop / full.
- [CAP-EARLY-STOP] STATE:not-started — stop the capture walk at the last group's close when the span is already proven
  filed: 2026-10-09 Frank
  status (2026-10-09): not started; FILED 2026-10-09 by Frank, session 102: "if the match is done, the capture walk can end at the close of the last [group]. this is a general statement"; FOR EVALUATION
  trigger: a hybrid or stage-2 cell where the VM's span walk is a measured share.
  refs: decisions D156; member of [CAP-SPAN] (2026-10-26)
  when the match span is already PROVEN (the hybrid's exact window, REVEND stage 2, any SPAN-handing locator), the VM runs only to place capture groups, so it can stop at the last capturing group's close instead of walking to the match end. CORRECTNESS CONDITION (manager): a group's boundaries depend on whether the REMAINDER can still match (e.g. `(a*)ab` on `aaab`: group 1 is `aa` because `ab` must follow), so stopping at the last close p needs "the remainder after the last group matches exactly [p, end)". A reverse DFA of that remainder, walked once back from the proven end, marks every viable p; the VM stops at the last close the moment its position is marked. GENERAL: applies to every VM-over-proven-span finisher (D156 FINISH's VM hat), not only REVEND.
  EVAL: the remainder machine's size (the pattern suffix after the last close), patterns whose last close sits inside a loop (the last close is not static: the condition is the last close of the LAST ITERATION, which may need the mark at every close), the give-up surface (it can only shorten VM work: one-way or neutral), and the population: capture patterns with a long uncaptured tail (`(\w+)@[a-z.]+`, `(\d+)\.txt$`, log lines with a leading capture). Trigger: a hybrid or stage-2 cell where the VM's span walk is a measured share.
- [EDGE-STAMP] STATE:not-started — an integer scan-edge-count stamp so the SCAN EDGE comment stops being an instrument
  filed: 2026-09-20 manager
  status (2026-09-20): not started; CHARTERED by the manager 2026-09-20 ~05:4x from bench outbox O-36 — the SECOND customer of a fact today readable only from an emitted COMMENT
  next: starts on Frank's word; no row-specific trigger recorded
  refs: decisions D76 D80 D94
  an INTEGER SCAN-EDGE-COUNT STAMP (`#define <PREFIX>_SCAN_EDGES n` or an rx_info field, the design pass decides) so that the [OPT-5] "SCAN EDGE" comment marker stops being an instrument: customers are the bench's [B32] scan-edge covariate + one selfcheck control (they pass -fcomments as an inert protocol token today) and our own four structural checks that pass -fcomments for the same marker (run_scan_edge_census.sh, run_scan_edge_dispatch.sh, run_search_pinned.sh, run_specimen_identity.sh — evtriage2_report.md; "minting code-level markers would be new scaffolding for an unmeasured need" — the need is now measured twice). Emitted scaffolding ⇒ rides the NEXT abi event (D76/D94), never mints one; D80 spec hunk (match_api.md's stamp catalogue). Admin column, sonnet-sized once the bump is open.
- [FINDINGS.B4] STATE:not-started — [FINDINGS] step B4, held: its data half lands with OPT-LITSCAN S4
  filed: 2026-09-30 (first appearance in plan.md, git; author unrecorded)
  status (2026-11-11): PARKED, trigger [SPAN-PICK-WINDOWMASS]; the parked commit lane/findb4 (e054d1ce) no longer exists, and S4 never read bigrams, so the data half has no reader yet
  trigger: [SPAN-PICK-WINDOWMASS] lands a reader for B4's data half (C3's cells are S1-dominated; C2 has only 16 synthetic movers); rebuild it then, the old branch is gone
  HELD, split out of [FINDINGS] 2026-09-30 by lane retag: Frank's ruling 2026-09-28, eighty-fourth session, OPTION (c) — no reader has a trigger yet (C6 needs unbuilt S4, C3's cells are S1-dominated, C2 has only 16 synthetic movers); `lane/findb4` (`e054d1ce`) stays parked and its data half lands WITH [OPT-LITSCAN] S4, not on its own.
- [FIND-DOMAIN-CHECK] STATE:not-started — A DECLARED FINDINGS BUNDLE IS RECOMMENDED ONLY AFTER A DOMAIN-MATCH CHECK
  filed: 2026-09-29 filer not recorded
  status (2026-09-29): not started; FILED 2026-09-29, D131 item 7, from bench O-74's finding 1, [FINDINGS-BENCH-TIERS]'s B115 ledger — filed, not scheduled
  next: starts on Frank's word; no row-specific trigger recorded
  refs: decisions D77 D131
  The bench's four-column read found DECLARED-weblog makes `iso-ts` and `kv-quoted` SLOWER on loglines@0.1's own mixed-format text (×1.469 / ×1.838 throughput/search on iso-ts; ×1.037 / ×1.313 on kv-quoted) — weblog is Apache access-log text, and its `-`/`"` byte frequencies differ enough from the bench's own subjects that naming the wrong domain's bundle actively hurts. `DECLARED-log` (the same-domain bundle) is mixed too (iso-ts faster ×0.911/×0.966, http-5xx slower ×1.168/×1.100), so even a same-CLASS bundle is not a free win — the risk is not confined to an obviously-mismatched domain.
  This row's own charter is the CHECK's design (a way to test a candidate bundle's fit against a sample of the caller's own traffic before recommending it) — filed here because it is a real customer-facing gap the ledger surfaced, not because a build is scheduled; PROFILED (the trained-not-declared tier) is the ledger's own honest positive result and stays the recommended default path (finding 2: never measurably slower, wins on three of the loglines cells, no effect on email). D77: no design or code here until scheduled.
- [FIND-UTF8-DEFAULT] STATE:not-started — should an -e utf8 compile use the code-point data (cpfreq) by default?
  filed: 2026-09-28 Frank
  status (2026-11-09): SCHEDULED by Frank 2026-11-09: build after the current efforts complete (span arms through L1/L2/L3, kit 3.0a/3.0b, the owed full suite); a WORKING default until a better method exists
  next: when the current efforts complete: one lane builds the utf8 default rate set per the 2026-11-09 rulings below (measurement-card + census of changed picks in the same change)
  refs: decisions D123 D125
  should an -e utf8 compile use the code-point data (cpfreq via encode-utf8) BY DEFAULT? Changes D123 item 5 (default declares byte only). Frank: YES in principle, but only AFTER [FIND-TIE] lands AND a corpus with real non-ASCII text exists (see [UTF-RW]) — an ASCII-only table cannot rank the bytes that matter and would only move the lottery.
  note (Frank 2026-11-09): UTF-8 needs its OWN rate data, never the byte table borrowed; a default is tricky because UTF-8 text is used in many different ways. Seen at R1's rate tie (`\Gcat\Kdog`: byte picks dog by rate, utf8 has no rate so the next decider picks cat; one rule, different data, no encoding branch).
  ruling (Frank 2026-11-09): the DEFAULT -e utf8 rate set is a labelled BEST GUESS built from (1) the ASCII half of the byte default table and (2) structural knowledge of the upper bytes: continuation bytes 0x80-0xBF, 2/3/4-byte lead bytes 0xC2-0xDF / 0xE0-0xEF / 0xF0-0xF4 increasingly rare, 0xC0 0xC1 0xF5-0xFF zero (never in valid UTF-8; exact under a UTF check). It is a declared default with its provenance stated (UNMEASURED label, no presumed precision), replacing today's NONE. LANGUAGE-SPECIFIC sets (letters, scripts) are a SEPARATE item, not this row. Still filed, not scheduled; supersedes the cpfreq-only framing above where they conflict. Effect to expect when built: utf8 rate ties among ASCII runs then break like the byte build's (`\Gcat\Kdog` both dog; K50 UNDECLARED row retires).
  ruling (Frank 2026-11-09, 2): NO TWO BYTES SHARE A FREQUENCY unless both are zero: every nonzero byte gets a distinct rate, so a rate tie between different bytes never reaches the next decider (a deterministic, declared order within the guess).
- [RUN-LETTER-RATE] STATE:not-started — a needed run is hunted by a common letter while a rarer byte of the pattern stands unused
  filed: 2026-12-26 main, from the owner's question on `e(?i:t)(\d+)y` (captures speed trial: 10 times behind PCRE2 JIT)
  status (2026-12-27): counted: the row refuses 611 patterns (no captures, byte), 211 would get the walk, 46 of them a rarer byte, 36 a commoner one; up to 25 times faster and up to 14 times slower. Answers equal on 715 artifacts. Removing the row is wrong: `rarity` cannot see today's byte there
  next: when new optimizations reopen (D212 add. 1): give `rarity` today's hunted byte for these rows, take only a one-byte landmark that is a few times rarer; then the owner
  refs: src/gen/lmwalk.c; docs/dev/lanes/letterrate_report.md; [CHOICE-TIES] (a refusal by method name, not by what it costs); [TEST-ORDER-RATE]; D233; scratch/mgr/capspeed/why.py
- [TEST-ORDER-RATE] STATE:not-started — after a search hit, order the candidate's tests by how rarely each passes
  filed: 2026-12-24 owner, answering `text-first`: "can it be based on rarity? i approve as an interrim step" (D221 addendum 5)
  status (2026-12-25): not designed, not counted. PAIR has landed: the fixed text is tested first, then the rest. The kit holds the byte rates already, for choosing what to search
  next: a count first: order by cost over chance to reject, on the 28 patterns and seven texts, against text-first; wrong guesses counted. Rarity puts the text first for `.{3}cat` too, so it may not cure that loss
  refs: memfn/src/window_test.c `wf_test_to` (the one place); docs/dev/lanes/pairland_evidence/order_reread.txt; D146, D157 (the choice is the kit's, facts from pcrec); D212 addendum 1 (optimizations held)
- [JSON-RATE-TABLE] STATE:not-started — a built-in byte-rate table for JSON text, chosen by name (`--analysis`)
  filed: 2026-12-22 owner, an OBSERVATION answering search-choice-go (D221): "One could use a json freq table"
  status (2026-12-22): not designed, not counted. SPAN makes 6 of 8 JSON lookbehinds slower (x47 at worst): the default table rates `"` rare, and it is 12.8% of the JSON file measured
  next: after SPAN lands: a source by D215's rules, counts, then the eight JSON lookbehinds with and without it
  refs: src/findings/log.rxt and weblog.rxt (the two built-in tables today); [UTF8-LANG-TABLES]; docs/dev/lanes/looklocdes5_evidence/results5.txt; JSON structure mixed with a language's letters is the per-kind `include` question
- [COMPILE-HINTS] STATE:not-started — advice from the compiler about options that may suit a pattern, off unless asked for
  filed: 2026-12-23 owner, unscheduled: "Compiler hints should be a switched service if it's provided. Save an item."
  status (2026-12-23): an idea, not designed. RULED: if hints exist, a switch turns them on; a plain compile says nothing new
  next: the owner's word
  refs: D229 (its question: how does a user learn that an off switch would help?); [ENG-ABS-CARET] (first customer); [TUNE-DRIVER]; docs/guide/tuning-and-limits.md
  First example: a pattern with `^` on some branches takes the one-pass search; a hint names the switch that keeps the other search, and when to try it (most of the text inside matches, or many short ones).
  To settle in a design: where a hint is declared (beside the selection row it speaks of, so that no hint outlives its row), and what it may claim: that a choice exists, never which is faster without a sample.
- [TUNE-DRIVER] STATE:not-started — a script that drives the compiler to find the best options for a pattern and a sample text
  filed: 2026-12-23 owner, unscheduled: "perhaps a script could be written that drives compiling. It uses various heuristics and trial and error to find best options."
  status (2026-12-23): an idea, not designed. Nothing in the compiler changes: the script compiles with several option sets, runs each on the user's sample, and prints the command line that won
  next: the owner's word
  refs: [ENG-PGO] (the same question answered inside the compiler, from a profile); [COMPILE-HINTS]; D229; `pcrec-analyze`; `--list-axes` (the options to try)
  To settle in a design: which options are tried first (the pattern's own stamps say which can matter); instruction counts or times, and how a small difference is told from noise; a limit on the time spent; every candidate must give the same matches on the sample, or the run stops and reports it.
  Its wins on real patterns would show which choices the compiler makes badly by itself.
- [ANALYSIS-SPAN] STATE:not-started — an analysis that holds for one part of a pattern: pattern syntax plus an option flag
  filed: 2026-12-22 owner, unscheduled: "I may have mentioned this. A pattern syntax and option flag that allows an analysis that is true for a span. (Illustrative:)  (?&persian)blah"
  status (2026-12-22): an idea, not designed; no earlier record found. The spelling is illustrative: PCRE2 already reads `(?&name)` as a call to the group of that name
  next: the owner's word
  refs: [FIND-MIX] (rates of one mixed text); [UTF8-LANG-TABLES]; [JSON-RATE-TABLE]; docs/design/memfn/look_locate.md (the per-position score, 2026-12-21, notes only)
  Meaning (owner, 2026-12-22): "Persian relates to the subject. The idea is so you can have json contain Persian subject." The analysis describes the subject's text at that part, inside a file of another kind.
  To settle in a design: how a byte of the tagged part is compared with a byte outside it when one search runs over the whole file.
- [FIND-MIX] STATE:not-started — WEIGHTED MIXTURE of findings data
  filed: 2026-09-28 Frank
  status (2026-09-28): not started; FILED by Frank 2026-09-28, eighty-fourth session, D125: filed, UNSCHEDULED; pairs with [FIND-UTF8-DEFAULT]
  next: starts on Frank's word; no row-specific trigger recorded
  refs: decisions D77 D125
  Witness: JSON subjects carrying Russian strings. json-only leaves Cyrillic at the zero floor; russian-only ranks JSON structure (" : {) as RARE — worse than no data; today's `include` composes PER KIND by shadowing (first block along the chain answers), never by addition, so json + a russian cpfreq answers every -e utf8 question from the russian table alone. The right composition: rate = w·A + (1−w)·B, w = the subject's share of each source; w only matters on keys BOTH sources carry. Counts are the stored form (lossless, additive merge — design §0.1/R3-R4), so it is scale-then-add. BUILD ORDER: analyzer-side first (`pcrec-analyze --merge A:w B:(1−w)` emitting an ordinary bundle; no compiler change); an in-bundle `mix` line only on a measured need (D77). An exemplar analysis is the same thing with a MEASURED w.
  Distinct from [FINDINGS-SELINC] (a filter on which kinds a link contributes, not a mixture).
- [CAP-STAMP-BYTES] STATE:not-started — D84's emitted-size caps count STAMP lines
  filed: 2026-10-09 lane rq2land
  status (2026-10-09): not started; FILED 2026-10-09 from lane rq2land's re-pin evidence, docs/dev/lanes/rq2_report.md §7; FOR EVALUATION
  trigger: a shipped-cap refusal flip caused by a stamp-only change, or the [RXINFO-REMODEL] stamp rework (which will add/move stamp lines).
  refs: docs/dev/lanes/rq2_report.md; decisions D84
  RQ-3's `#define RX_SIMD_GUARDED_BYTES 0x...ULL` added a constant +52 B to every artifact and, by itself, moved 18 patterns across the LOWERED caps (the lowsize/lowboth variant cells; the cap's quoted "bytes of emitted code" moved 30098 -> 30150 on the same pattern); any future stamp does the same at the boundary. RQ-3's "SIMD bytes are neutral to length decisions" did not cover its own stamp line. QUESTION: should the size caps (and the [ART-SIZE] ladder's size term) exclude stamp/metadata lines the way they already exclude comments, so a refusal tracks code and tables only? Population at SHIPPED caps: 0 known (only lowered-cap variants observed). Trigger: a shipped-cap refusal flip caused by a stamp-only change, or the [RXINFO-REMODEL] stamp rework (which will add/move stamp lines).
- [STAMP-REVIEW] STATE:not-started — REVIEW THE STAMP CONCEPT
  filed: 2026-10-09 Frank
  status (2026-10-09): not started; FILED 2026-10-09 by Frank, session 102; FOR EVALUATION; pairs with [RXINFO-REMODEL]
  next: starts on Frank's word; no row-specific trigger recorded
  refs: tests/codegen; decisions D46 D156
  Today every artifact carries ~75 `#define <PREFIX>_*` stamps (69 in the .c, 6 in the .h on `a(b|c)+d`: ENGINE/ENGINE_SEL/ENGINE_WHY, DFA_SCAN/PREFILTER/TABLE/START/..., VM_PREFILTER/RESEED/RUNGS/STRATS/..., REQ_*, END_WINDOW, UNROLL_K, the cap echoes, ...), each written by hand at its emitter site; several have DRIFTED from reality (DFA_START "reverse-pass" on 452 artifacts with no reverse machine; spec's "unanchored" = fwd+rev false on pinned artifacts; END_WINDOW over a bare `return 0`), the same disease as `rx_info.engine`.
  Frank's three questions: (1) DO WE NEED THEM? — name the real use cases (D46 observability: every strategy choice observable; tests/codegen and run_*_stamps checks; emit_sweep/census/mech SAB_REACH reading them as instruments; the pcrec-bench adapter's attribution (closed enums in adapter.py/report.py/selfcheck.py); compile-time-visible facts a caller's `#if` could use (engine_m4.md §5.5's reason for keeping macros beside rx_info); a human reading the artifact) and which are real vs incidental; (2) COULD rx_info ALONE serve? — what needs compile-time visibility (any `#if` consumer in or outside the tree?) vs link/run-time; whether tests and the bench can read rx_info (or an `--emit-facts`-style listing) instead of grepping the C; cost (rx_info is in the binary, stamps are free); (3) IF KEPT, a better organization? — generated from one source (D156's derived path; locate_finish.md rev 2.1's generated off-path rule; the [RXINFO-REMODEL] sections), one family per section, a closed
  vocabulary listed by the compiler (`--list-stamps`?), stamp lines not counted by the size caps ([CAP-STAMP-BYTES]). DELIVERABLE when opened: a survey of every stamp's readers by grep (in-tree + pcrec-bench), a use-case table, and a recommendation; sequenced WITH [RXINFO-REMODEL]. CONFIRMED (Frank's Q3 on locate × finish, D156 addendum 2, 2026-10-09): the generated off-path rule applies to the stamps as they stand.
- [EFFORT-BUDGET] STATE:not-started — ONE EFFORT BUDGET instead of two or three
  filed: 2026-10-09 Frank
  status (2026-10-11): SHARED VOCABULARY, Frank 2026-10-11 session 108: the per-piece effort weights read [PRIOR-COST-UNIFY]'s operation-kind table — the CONTRACT-marked column — rather than a second inventory of what an operation is. FILED 2026-10-09 by Frank, session 103; FOR EVALUATION, unscheduled; owns K102
  next: starts on Frank's word; no row-specific trigger recorded
  refs: decisions D6 D49 D51 D158; known_issues K102
  Frank: "even outside this issue, a single budget might be a better usability choice. explaining the 2-3 budgets someone has to dial in and why is tricky." His sketch: an abstract EFFORT counter that every piece of matcher work charges, WEIGHTED by what the piece is, with the WEIGHTS as the dials, "not steps or whatever". Evidence that started it: K102's witness (`\b(\w+)\b\s+\1\b`, 809-byte subject, measured session 103). Possessify off needs 800 steps + 394 work = 1,194. Possessify on needs 0 + 1,199. The effort is conserved, and the optimization only RE-CATEGORIZES it from step to work, which breaks D158 for any caller who tunes one counter. Today's categories are MECHANISMS, not costs: STEP = backtrack resumptions with forward progress free (D51); WORK = forward-only work the fail label never sees (D49, added to bound the possessify quadratic).
  FIRST STEP when opened: a STUDY lane (opus) games it out before any design.
  It answers: (1) the unit and the per-piece weights (byte examined, backtrack resume, frame push/discard, scan iteration, literal-run compare, trie byte), and whether forward progress, free today, gets charged; (2) whether the weights are caller dials, compiler-derived, or a fixed table ([OPT-DIAL] relation; memory pcrec-suspect-tuning-constants: measure or derive, never guess); (3) D158 by construction: every optimization's charge ≤ its denied build's, provable per optimization (witness: explain K102's +5 residue); (4) which bounds stay SEPARATE: frames/trail/recurse are MEMORY bounds, not effort (sibling-of-a-family lens over limits.md's whole budget family); (5) caller usability, meaning one number a user can reason about, its default calibration (D51's ~10 s honest-refusal posture) and how its spec reads; (6) the surface cost: `pcrec_options`, CLI flags, `rx_info`/stamps, limits.md/tuning.md, GIVEUP1/[GIVEUP-DIFF], bench adapter readers (census by grep, never a hand list); (7) the
  run-time cost of a weighted counter in the emitted hot loops. A design note + D6 panel follow the study. Interim: D158 holds with K102 as its ONE accepted exception (D158 addendum 1).
- [RXINFO-REMODEL] STATE:not-started — a deliberate remodel of rx_info
  filed: 2026-10-09 Frank
  status (2026-10-09): not started; FILED 2026-10-09 by Frank, session 102, from reading docs/spec/match_api.md; FOR EVALUATION, unscheduled
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/spec/match_api.md; docs/design/locate_finish.md; decisions D80 D81 D156
  A DELIBERATE REMODEL OF `rx_info`, which has grown incrementally and shows it (today a flat list: abi, flags, encoding, ncaps/ngroups/nnames, engine, five budgets/capacities, two frame sizes, pattern/pattern_len, groups, engine_why, scan, search_form, name, nentries, ... each field added by the row that needed it).
  Frank's two points: (1) `rx_info.engine` (DFA/VM) no longer describes what an artifact does; it should reflect the search's SECTIONS as D156's locate × finish design names them (pre-check, locator/finder, finisher, ...), i.e. the selected path (docs/design/locate_finish.md rev 2.1's derived path/needs is the natural source); (2) organize `rx_info` into SECTIONS as SUB-STRUCTS (identity / pattern; options and encoding; captures and groups; search path: precheck, locate, finish; runtime bounds; entries) so a consumer can reference just one section, and TIE IT TO [V-E]'s searchable array of rx_info (the organizer: find an artifact by any field).
  EVAL QUESTIONS: how sections relate to the RX_* stamp families (one section per stamp family, the macros a projection of it?); `abi` and `name` stay first so any reader can identify the layout; whether `engine` survives as a derived convenience; the pcrec-bench shim (~40 `pb_*` accessors over rx_info) as the first consumer to migrate (an [inbox] note + window handshake); pre-1.0 ABI change is allowed but deliberate (memory: abi changes pre-release = ritual, not avoidance; D81's abi reset to 1 at 1.0 is a natural landing window). (3, Frank 2026-10-09) EVERY FIELD const-qualified at the MEMBER level, sub-structs included, pointer fields `T *const` (e.g. `const char *const pattern`), not only the `extern const rx_info <prefix>_info` object, so a caller's copy is immutable too and the type itself documents the contract.
  SEQUENCING: after locate × finish's L0 (the sections come from it) and together with [V-E]'s design pass. An abi event + match_api.md rewrite of its rx_info section (D80). Cost M-L.
- [SIZE-CMT-CLASS] STATE:not-started — artifact-size classifier counts trailing comments as code bytes
  filed: 2026-09-27 lane findb1
  status (2026-09-27): not started; FILED 2026-09-27 by the manager from lane findb1's report §3, D125: filed, not scheduled
  trigger: the next abi event that touches rx_info, or a size pin sitting within the comment's bytes of a cap.
  refs: decisions D76 D94 D125
  the artifact-size classifier counts a TRAILING comment and its continuation lines as CODE bytes (pre-existing gap, not B1's). Witness: B1's +385 code bytes/artifact = 55 (`<P>_FINDINGS` #define) + 56 (the `.findings` initializer) + 274 (rx_info's `findings` member plus its 3-line trailing comment in the emitted header). Two halves: (a) fix the classifier so comment text is never code (one definition shared with the ART-SIZE census, [MECH-REACH] a witness row); (b) the rx_info comment becomes a leading comment (~150 B/artifact). Both move the size pins (run_size_term cap, resource byte pin, cpset-structure manifest) — (b) is an abi/scaffolding event (D76/D94). Trigger: the next abi event that touches rx_info, or a size pin sitting within the comment's bytes of a cap.
- [PAT-LINT] STATE:not-started — OPTIONAL PATTERN ANALYSIS
  filed: 2026-08-25 Frank
  status (2026-08-25): not started
  next: starts on Frank's word; no row-specific trigger recorded
  refs: decisions D38 D74; known_issues K34
  an ahead-of-time check that names issues in a pattern the engines will accept but that behave badly (Frank, 2026-08-25, fortieth session, from the K34 ruling D74; PARKED — no queue position; details and design TBD). The charter case: ZERO-PROGRESS LEFT RECURSION — `(a|(?1)a)b` re-enters group 1 at the same subject position before consuming, so every non-matching subject is a runaway (pcrec gives up `frames`, PCRE2 concludes only by an implementation artefact, D74); the same language as `(a(?1)?)b` or `a+b`, which recurse after consuming and conclude in both engines. Rule 1: a call edge to group G reachable from G's own entry through a ZERO-MINIMUM-WIDTH prefix (the compiler already computes minimum widths — wave E's root-minw guard — so the analysis is a walk over facts it has).
  WARNING, NEVER A REFUSAL: the pattern is legal and matches on positive subjects; §3.3's deliberate same-position recursion with a base case is not a defect (the analysis says "may not terminate on non-matching input", not "wrong"). Other candidates for the same surface, each to be measured for a real occurrence before it is built: nested unbounded quantifiers over overlapping languages (the classic `(a+)+b` catastrophic-backtracking shape — relevant only where pcrec picks the VM engine; the DFA is immune, so the analysis must report ENGINE-AWARE, else it warns about a pattern that runs in linear time); empty-language callees (already refused at wave E — a diagnostic tier question whether it moves here); a dead group that never captures (wave G's elision list — informational).
  SURFACE TBD: a CLI flag (`--analyze` / `-W`) whose output is text, or a library entry; the D38 naming rules apply to any stamped result. Interacts with [V-G] (user-facing regex testing — the natural home if that lands first) and [V-H] (trace modes show the runaway; this names it before running). NOT QUEUED — parks behind the general work per the boonies discipline.
- [OPT-SETS] STATE:not-started — option sets: named bundles of compile options that toggle together
  filed: 2026-10-05 Frank
  status (2026-10-10): not started; manager 2026-10-10: retagged, nothing active; Q-list awaits a consumer 2026-10-10 AUDIT (planaudit): PLANNING STEP DONE: design note option_sets.md merged a2b9d831 (lane optsets), panel r1 (docs/dev/reviews/2026-10-05-r1-option-sets.md) applied as revision 2…
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/dev/reviews/2026-10-05-r1-option-sets.md; docs/spec/tuning.md; decisions D77 D103
  OPTION SETS: formalize NAMED SETS of compile options that toggle together, and how sets interact. Frank: "for simd and arch there will be sets of choices that should be toggled together — `simd`, `no-simd` and the various arch sets. They overlap. Plus the dial work is effectively 5 sets of options. Formalize the idea of option sets and how they interact; there may be other logical sets." Today's pieces this must unify rather than add beside (general-mechanisms rule): the per-optimization deny/force flags (`-fno-*`, deny bits through 46, `--list-axes`), `--tune=N`'s five pinned profiles (docs/spec/tuning.md §5, D103), `--engine`, encodings, `--features` modules, findings bundles, and the coming [MEMFN] families (ISA level v1/v3/v4 / armv8, SIMD on/off, the `--memfn-deny=` family proposal, isa_selection.md/isa_evaluation.md/integration.md).
  Design questions: what a set IS (a named bundle of option assignments vs a predicate over the option space); membership and OVERLAP (a flag in several sets); composition and precedence (set vs set, set vs explicit flag, file-wins, `.rxt` config blocks); conflicts refused by name, never resolved silently; how a set is STAMPED in the artifact and in rx_info; how test-axes, the identity gates and the bench treat a set as an axis; and whether the dial's five positions become five sets. First step (DONE: design note option_sets.md, then the light panel r1); no build until a consumer ([MEMFN] R4's ISA/SIMD rows) needs it (D77).
- [SIMD-SIZE-PARITY] STATE:not-started — contract: turning SIMD on never refuses a pattern that compiles with it off
  filed: 2026-10-12 Frank
  status (2026-10-12): not started; FILED 2026-10-12 by Frank, session 110: "give a bump to the size limits if simd is on" -> refined with the manager to a PROMISE, Frank: "i like your thinking simd on/off consistency"; filed, NOT scheduled; D77
  trigger: the first SIMD-layer form that pushes a pattern over a cap that its SIMD-off compile fits, or the R4f default flip, whichever first.
  refs: decisions D77 D80 D149
  CONTRACT: turning `-fmemfn-simd` on never makes a pattern refuse that compiles with it off. Shape (lean): under SIMD-on the size caps (limits.md §8) are checked against the artifact's SIMD-OFF rendering; the SIMD arms ride on top, bounded by each kit row's DECLARED per-site byte addition (the same registry attribute the R17-b size rung reads: memfn options.def), so the effective cap is derived, never a tuned constant (D149), and stays stamped as `<PREFIX>_MAX_EMIT_BYTES`. Caller-observable: a limits.md §8 hunk in the same change (D80). Not a fix for R17-b (its `pf-terms-mask` is a SCALAR row; that case is the general size-drop rung ruled 2026-10-12 to ride R17-b's commit). TRIGGER: the first SIMD-layer form that pushes a pattern over a cap that its SIMD-off compile fits, or the R4f default flip, whichever first.
- [MATCH-EVENTS] STATE:not-started — a callback per matched piece, distinct from a callout
  filed: 2026-10-12 Frank
  status (2026-11-07): WAITING by Frank's choice ("let's wait but mostly because there are other things I'd rather have first. I want it in before v1"); V1-MUST: lands before v1. Design against the shipped callout ABI (rx_callout_ref) when picked up
  trigger: a user ask for structured extraction (JSON/log field streaming), or module `callouts` building (design both together so the binding surface is one).
  refs: decisions D163
  (a callout decides; an event only reports). Callouts cannot serve it: they fire on tentative paths that backtracking abandons and at an engine-relative set of positions (the purity contract, D163 add. 6 Q2). Shape (lean): an event marker in the pattern records (event id, position) on the match path the way captures do — TRAILED, so backtracking undoes it — and the events of the FINAL match are delivered in order to a caller callback after it commits; repeated groups deliver every iteration (which captures cannot: they keep the last). Streaming before the end is possible only at points the match can no longer retreat past (an atomic group / cut / `(*COMMIT)`), where buffered events can be flushed early. Engine: the VM (it has the trail); a DFA-routed pattern would need a DFA locate + VM replay over the span (compound client 2's shape).
  Composes with [M4-SUBST]'s renderer and the [VAR] value model. TRIGGER: a user ask for structured extraction (JSON/log field streaming), or module `callouts` building (design both together so the binding surface is one).
- [EMIT-DOT] STATE:not-started — `--emit-dot` graph output plus the DFA/prefilter listing sections
  filed: 2026-09-28 lane admin88
  status (2026-09-28): not started; FILED 2026-09-28, admin88, `docs/dev/ph3_reassessment_2026-09-28.md` #2, on `[DD-8]`'s own closure: "File the residual as a new row: --emit-dot graph output + the DFA/prefilter listing sections (D106 addendum items 3-4). Do not re-file the trace half — [V-H] already owns it."
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/dev/ph3_reassessment_2026-09-28.md; decisions D105 D106 D125
  `--emit-dot` GRAPH OUTPUT (APPROACH §6, never built) plus the DFA/prefilter listing sections D106's addendum named as FUTURE (item 3: a prefilter listing section; item 4: a pure-DFA state/table listing — content largely already exists via D105's state legend, per `[DD-8]`'s own text). No trigger stated; D125 phase-4 stock-take decides sequencing. Not `[V-H]`'s territory (the enriched resume-frame trace), which is its own already-filed row.
- [DD-13b.W1.3.1] STATE:not-started — the run.sh composed-block path and `(?&site.group)`
  filed: 2026-09-30 Frank
  status (2026-09-30): not started; REFILED 2026-09-30 by lane parkmeas out of [DD-13b.W1.3]'s closed carve-out; Frank's ruling 2026-09-04 08:4x: OPTION 1 — the harness carries the target's prefix through flush_block's tail, the CLI allowance W1.2 refused stays refused…
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/dev/lanes/w13_runsh_composed_path.patch; decisions D96
  the run.sh composed-block path (docs/dev/lanes/w13_runsh_composed_path.patch is the written-but-UNRUN starting point; w13_report.md s.18) and `(?&site.group)` (measured free, needs a reference class resolving after composition). GATE: [PFX-1] STEP 0, which is a MEASUREMENT (a census, no src/), not a build — commissioned as lane `pfx0` (parkmeas_report.md A7); its report decides whether the four flush_block sites shrink to the exported set. Not started until that report and Frank's sequencing word for [DD-13] (park 'not before [REL-1]' is discharged; the bench-matrix ranking half is the bench's — relay question Q9).
- [DD-13b.W1.4] STATE:not-started — PCRE2 GROUPLIST semantics and the forced-splice mixed state
  filed: 2026-09-30 lane parkmeas
  status (2026-09-30): not started; REFILED 2026-09-30 by lane parkmeas out of [DD-13]'s closed remainder; format_design.md's wave table: 'W1.3.1/W1.4' are the named remainder, 'after W23 the format has no designed-but-unbuilt production a real consumer is waiting on'
  trigger: (D77) a real consumer of composed delivery beyond the shipped altwide dogfood — none is waiting today; the measurement that would raise it is a bench/consumer ask (parkmeas_report.md A9 Q9), not a pcrec-side run.
  refs: decisions D77 D81
  PCRE2 GROUPLIST semantics (delivery/retention of a callee's exported groups at a delivering call) and the FORCED-SPLICE mixed state it makes reachable: w1_impl.md s.9 (~line 1040) lists what W1.4 OWES its three named readers — `<PREFIX>_VM_CALLS` must become per-site-decomposable or state the mixed case (a single-answer stamp is D81's absence-as-discriminator hazard), the splice sabotage rows must declare whether their witness site is delivering (SAB_REACH_POP), and a third reader the note names. TRIGGER (D77): a real consumer of composed delivery beyond the shipped altwide dogfood — none is waiting today; the measurement that would raise it is a bench/consumer ask (parkmeas_report.md A9 Q9), not a pcrec-side run. Unscheduled.
- [DD-3] STATE:not-started — generated-API versioning/compat policy for vendored consumers (before M3)
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-13): not started
  next: starts on Frank's word; no row-specific trigger recorded
  (R1 A-10)
- [OS-0] STATE:not-started — the optional engine finder module (D20)
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-13): not started
  next: starts on Frank's word; no row-specific trigger recorded
  refs: decisions D18 D20
  Given the SETS, drive the engine generator once per point of the product and emit the selector over the results. Its set-valued request surface lives HERE, not in `pcrec_options` — D20 deletes the API-change half of this step, because a generator that only ever compiles one point is correctly served by scalars. Two properties from D18 to preserve and to test structurally: dispatch resolves ONCE per search call and never reaches the hot loop, and a request with no plural dimension emits byte-for-byte what pcrec emits today (no dispatcher, no extra parameter, no indirection). Emit named per-combination entry points (`rx_search_ci_utf8`) as well as the selector, so a statically-known caller pays no dispatch at all.
  DEFERRED BY DESIGN: build this only once a dimension has actually survived D18's earn-its-axis test with a measurement behind it — if the OS-1/OS-2 predictions hold, it has no customer yet, and that is a good outcome rather than a stalled one RULE FOR THE WHOLE OS FAMILY (D18, moved here from the retired section intro 2026-10-12): the caller names a SET of values per dimension and the product is over those sets; a singleton set is fully specialized and compiled away (asking for case-insensitive ONLY is hyperspecialization, not an axis), so a dimension is an axis only when its set has 2+ elements; before it becomes an axis, measure whether specializing buys anything — a dimension that folds into the front end, is free at run time, or is a pure wrapper is NOT an axis even when the caller names it plural; record the measurement against D18's prediction, including when the prediction was wrong.
- [SR-5] STATE:not-started — guard the fast-path claim, do not just assert it
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-13): not started
  next: starts on Frank's word; no row-specific trigger recorded
  guard the fast path CLAIM, do not just assert it. REWRITE THE ASSERTION FIRST (R6): the claim as written here — "base-tier patterns must perform ZERO registry lookups (`(?:` excepted)" — is FALSE in both directions, measured with an instrumented build on 2026-08-10. `(?:` performs zero (parse.c answers it before the registry), while `[abc]` performs one and `[a-z]+@[a-z]+\.[a-z]{2,4}` performs three, because the class-bracket doorway is on the base-tier path. Written as specified, SR-5 would fail the moment it was built, or would have to assert something untrue. The property actually worth guarding is a BOUND: lookups <= one per non-negated `[` plus one per `[` inside a class, and zero for a pattern with no character class.
  Use an instrumented build with a lookup counter, the way run_trie_identity.sh uses `-DPCREC_NO_TRIE`, so no counter exists in the shipped build (TS-1 would reject one anyway). Pair with the M2.9 compile-time budgets
- [SR-10] STATE:not-started — single namespace definitions (modules, encodings, feature sets, flavours)
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-23): not started; CROSS-NOTE 2026-08-23, from the [DD-14] ASK 3 discussion: Frank's 'eat our dogfood' idea — the registry's `syntax` column as a PATTERN pcrec itself compiles, so the row table becomes machine-checkable (witnesses derived from the syntax…
  next: starts on Frank's word; no row-specific trigger recorded
  refs: src/core/compile.c; decisions D37
  SINGLE NAMESPACE DEFINITIONS (Frank, 2026-08-12: "do we have a single set of 'modules' or 'encodings'? we should, and then those should be directly referenced — this enforces existence over everyone using string names"). One authoritative table per namespace — MODULES, ENCODINGS, (post-D37) NAMED FEATURE SETS, and flavours when SR-7 lands — with every renderer and parser of a namespace member referencing the table entry (enum/identifier + its one string), never a loose literal. Existence becomes a compile-time property: a diagnostic cannot name a nonexistent member because the name is not reachable except through the table. The both-directions checks then guard table⇔docs instead of table⇔scattered-strings.
  MOTIVATING INSTANCE (R20/0.8c): src/core/compile.c:97 hand-wrote "requires module 'utf8'" — a member of no namespace — while cli/main.c separately hand-mapped "utf8"→PCREC_ENC_UTF8; slice 3's reword fixes the instance, THIS row fixes the class. Audit inventory at start: every `module '` / `--features` / `-e` string site, the enabled.c parser, the registry module column, compile.c's encoding gate
- [PFX-1] STATE:not-started — the per-artifact prefix only on exported items
  filed: 2026-09-04 Frank
  status (2026-09-04): not started; FILED 2026-09-04 08:4x EDT by Frank, fifty-first session — D96: "the only items getting the prefix should be the exported items"; ADMIN/ABI column
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/spec/match_api.md; decisions D76 D77 D94 D96
  the `-p rx` prefix was designed for several pattern items per .c file; there is one artifact per translation unit, so internal statics, labels and internal macros need no per-artifact spelling — only the entries, `rx_info`, the documented stamps/macros and the header (docs/spec/match_api.md's contract) do. STEP 0 (D77): the CENSUS — every prefixed identifier in a representative artifact set (VM, DFA, hybrid, composed) classified EXPORTED vs INTERNAL against the spec; every harness/test site that reads an INTERNAL prefixed name (W1.3.1's four flush_block sites; the codegen checks' greps; the identity gates' region markers `<p>_L0`/`<p>_accept`); the emitted-bytes saving per artifact. STEP 1: the internal names take a fixed spelling (one abi event, D76/D94; every reader of the internal names updated; the spec states the rule); the harness's prefix sites shrink to the exported set.
  Sequenced BEFORE W1.3.1's build (its four sites become fewer). CLARIFIED 08:5x (Frank, D96 addendum): exported = link-visible or in the .h; consider a shared constant header for the cross-artifact items; TEST two headers in one TU — measured now: compiles clean under -Werror (prefixed types/entries; the shared PCREC_* constants are identical redefinitions). STEP 0 adds the two-header codegen check with a byte-identity pin on the shared block, and the shared-header option weighed against the self-containment promise. DESIGN DIRECTION 09:0x (Frank, D96 addendum 2): the cross-artifact items — error codes, PCREC_UNSET, engine ids AND the common types (rx_ctx/zz_ctx are distinct types of one shape today, so consumer code cannot be generic over artifacts) — live ONCE, unprefixed, in a shared runtime header versioned with the abi; per-artifact headers carry only the exported entries + rx_info.
  STEP 0 chooses the delivery: a separate file vs the same block embedded verbatim under an abi-versioned include guard in every header (self-contained; same-abi artifacts share one definition, different-abi artifacts fail loudly on redefinition; a byte-identity pin across artifacts). VALIDATED 09:1x (D96 addendum 3): the shared block ALREADY EXISTS in every emitted header under `#ifndef PCREC_RX_ABI_H` — rx_ctx, PCREC_ERR_*, rx_callout_ref, rx_group_entry, struct rx_info, fixed `rx_` spelling, byte-identical across artifacts (measured) — so consumer code is already generic over artifacts; the "distinct types" claim is retracted. Per-artifact: the entries, the `<p>_info` instance, `<p>_buffers`, the `<P>_NCAPS`/frame macros, the outer guard.
  THE WORK: an abi-VERSIONED guard (different-abi artifacts in one TU fail loudly instead of silently sharing the first block), a byte-identity PIN on the block across artifacts, an optional standalone export of the block, and the fixed spelling for the .c's internal statics/labels/macros.
- [UCD-RECORD] STATE:not-started — ONE SHARED PER-CODE-POINT PROPERTY TABLE
  filed: 2026-09-28 Frank
  status (2026-09-28): not started; FILED by Frank 2026-09-28, eighty-fourth session, D125: filed, UNSCHEDULED; decide by research + tests, like [UCP]
  next: starts on Frank's word; no row-specific trigger recorded
  refs: decisions D125; known_issues K70
  a lookup that returns a RECORD for a code point — its case-fold data (other case / case set) and a BITMAP of the standard classes it belongs to (general category, \w/\d/\s under UCP, POSIX classes, script if wanted). LINKED ONCE ([XART-TABLES] is its delivery mechanism), and an AMORTIZED cost shared by many UTF features at once: UCP \w/\d/\s/\b, \p{..}, caseless folding, (?r) restrict ([K70]'s priced implementation needs a third fold spelling — a record table could be that one spelling). PRECEDENT: PCRE2's own ucd.c is exactly this shape (a two-stage table -> ucd_record {chartype, script, caseset, other_case, bprops...}); ICU's UTrie2 likewise. RELATION TO [CLS-TREE]: complementary, not competing — CLS-TREE composes a SPECIALIZED matcher per class (pcrec's AOT spirit; a small class like \d is a few compares); a record table is a GENERAL probe (two loads + a bit test for ANY class).
  A natural shape: the record probe becomes one more [CLS-TREE] KIT MEMBER, chosen by the dial when a specialized form would be larger than the shared probe, or when a pattern uses many Unicode classes at once. SCOPE NOTE: the byte-level DFA transitions stay byte automata; a record table serves the VM, inserted checks / position views over decoded characters ([UCP] idea 1), and compile time. MEASUREMENTS a study owes: the table's size for Unicode 16 (distinct records, stage sizes) from third_party/ucd-16.0.0; the probe's per-character cost vs CLS-TREE kit forms on the utf8 bench; how many shipped/bench patterns use ≥2 Unicode classes (where sharing pays).
- [PC-2] STATE:not-started — periodic re-survey of pcre2syntax.html
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-13): not started
  next: starts on Frank's word; no row-specific trigger recorded
  refs: tests/reject
  periodic re-survey: re-read pcre2syntax.html, re-run tests/reject, move landed modules from REJECTED to OK, re-stamp the date. Do this whenever a module lands and at each checkpoint review
- [PCRE2-UP] STATE:not-started — a PCRE2 sub-repo for differentials when a construct newer than 10.46 matters
  filed: 2026-08-30 Frank
  status (2026-08-30): not started; Frank, 2026-08-30 forty-sixth session: the box is at the newest packaged PCRE2 for its Ubuntu (10.46, 2025-08-27); a newer PCRE2 comes only from GitHub — 'we could do a sub-repo in the pcrec repo'; NOT started, no measured need yet
  next: starts on Frank's word; no row-specific trigger recorded
  refs: decisions D26 D89
  a git sub-repo of PCRE2 inside pcrec for the differentials (PC-3, the module oracles, W-8) when a construct newer than 10.46 matters: the first known one is the capture-returning subroutine call `(?&name(grouplist))` (D89 item 4; 10.46 REFUSES the spelling, measured). Landing it moves every differential baseline (a PC-2 re-survey fires; refusal cells for the new spellings flip from both-refuse to PCRE2-accepts/pcrec-refuses-by-name — fine under D26) and adds a build dependency the freestanding/stranger's `make` must not need (make test may; make must not).
- [TEST-DISPATCH-SIG] STATE:not-started — dispatch_gen.sh hardcodes a 4-arg `_search` call
  filed: 2026-09-26 filer not recorded
  status (2026-09-26): not started; FILED 2026-09-26; harness column; SIZE S
  next: starts on Frank's word; no row-specific trigger recorded
  refs: tests/harness/dispatch_gen.sh; tests/vars/; scripts/battery.sh; decisions D77
  `tests/harness/dispatch_gen.sh`'s generated batch selector hardcodes a 4-arg `_search` call (`printf ' found = %s_search(buf, len, startpos, caps);\n' "$p"`, dispatch_gen.sh:113); module `vars`'s `${name}` artifacts publish a DIFFERENT prototype (vars/nvars), so `HARNESS_BATCH` failed on `tests/vars/` from 09-23 until lane axes2fix (merge e6aa7067) added a FIFTH lexical batching exclusion (a literal `${` grep) — the same shape [TT-4M]'s own batching design already excludes `perr`/H11/routed blocks for. GENERAL FIX: derive the dispatch call's signature from the artifact itself (a stamp, or the emitted prototype `pcrec --list-source`/the .h could carry) rather than growing a sixth exclusion the next module needs. Also exposed: `scripts/battery.sh`'s axes stage (`AXES_FULL=1 HARNESS_BATCH=64`) rides the same generator and inherits the same gap.
  FIRST STEP: enumerate every artifact prototype shape `dispatch_gen.sh` must call (grep the emitters for `_search`/`_match` signature variants) before picking the derivation source. D77: no build before the next module that changes the call signature, or on Frank's word. UNSCHEDULED (Frank 2026-09-26: "don't schedule yet. Let's close tickets before we open more") — no lane until the open queue closes, on his word.
- [RUNSH-BUNDLE-DECL] STATE:not-started — `run.sh` RECOGNISES A HEAD-ONLY ANALYSIS BUNDLE BY ITS DECLARATION, NOT BY ITS PATH, IN EVERY MODE
  filed: 2026-09-28 lane admin88
  status (2026-09-28): not started; FILED 2026-09-28, admin88, harness column; SIZE S — the findb2 follow-up; findb2tri `8803ab8e`'s own commit message names the general fix this row finishes
  next: starts on Frank's word; no row-specific trigger recorded
  refs: tests/findings/adversarial/; tests/findings/witness/; tests/findings/golden/; tests/known_fail/; decisions D125
  Lane tri86 built HALF of this (`0058b93c`): under `--dump` only, `run.sh`'s P-C2 floor ("no pattern blocks parsed from file") is now DECLARATION-GATED — a head-bearing file whose own head (`pcrec --list-source`) declares zero `pattern` rows is not scored as a corpus file that forgot its cases.
  The OTHER half is still a PATH-SHAPED STOPGAP: `tests/findings/adversarial/`, `tests/findings/witness/` and `tests/findings/golden/` are excluded from `run.sh`'s default (no-argument) sweep by `-not -path`, alongside `tests/known_fail/` — because five of golden's eight files use an analyzer-output dialect (`pcrec-analyze`'s own "bigram" bundle scan-kind, a looser provenance rule) that `pcrec --list-source` cannot parse AT ALL today, so the declaration gate never gets a chance to run on them; something else (a real parse failure) fires first, correctly, but only because the path exclusion catches the population first.
  REMAINING WORK: teach `pcrec --list-source` the analyzer/pcrec dialect gap (golden's "bigram" directive, its looser provenance rule) so ALL bundle files — declared, not merely path-matched — are recognised the same way under an ORDINARY run, not only `--dump`; then the three `-not -path` exclusions collapse to the one general declaration mechanism. Explicitly out of scope for both tri86 (whose own charter named it "not this triage's job") and findb2tri (whose fix was itself the interim path-shaped stopgap). No trigger stated; D125 phase-4 stock-take decides sequencing.
- [LIST-CLASSES] STATE:not-started — A `--list-classes` DEBUGGING LISTING of every named class and its composition
  filed: 2026-09-28 Frank
  status (2026-09-28): not started; FILED 2026-09-28 by Frank, eighty-fifth session, UNSCHEDULED: "File an item to --list the class names/compositions. Remember that there may be more than the two encodes. Therefore encode is a column. Can be long and exhaustive- it's a debugging tool"
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/spec/cli.md; decisions D80 D130
  One row per (class spelling × ENCODING × UCP/restriction configuration). ENCODING IS A COLUMN, never a per-encoding section or flag: encodings beyond byte/utf8 are expected ([UTF-RW], latin1, …), so the listing iterates the encoding registry and never names the encodings it knows. Rows cover every escape (\d \s \w \h \v \R …, negations), every POSIX class, every \p{…} property/script/general category, the UCP (D130) and (?a…)-restricted variants, and the caseless-folded forms. Columns: spelling, encoding, config (UCP, restriction knob, caseless), the resolved composition (the interval set in code points, plus the definitions-table/DEF_UCP row that produced it and its spelled composition, e.g. how [:graph:] is built), interval count, member count, and optionally the form the [CLS-TREE] kit/dial picks per --tune position.
  ALIASES (Frank 2026-09-28, "there are names like Cyrillic"): every accepted spelling of a \p set is its own row — script names (\p{Cyrillic}), Script=/sc= long and short forms (\p{sc=Cyrl}), script extensions (\p{scx:Cyrillic}), category long/short names — with SPELLING and CANONICAL SET as separate columns, so aliases that should agree visibly resolve to one set. Recognised-but-unimplemented properties (probe 2026-09-28: \p{Bidi_Class=L} → "not implemented yet") are rows too, marked unimplemented — the listing shows the gaps as well as the coverage. Exhaustive and long by design (thousands of rows — a debugging tool, not a user summary), filterable by a spelling/encoding argument. Complements --list-definitions (the rows) and --list-syntax (the spellings); part of the [LIST-TABLES] family. Spec hunk (D80) in docs/spec/cli.md when built.
  Natural home: after [UCP] U1 lands (the configurations exist then).
- [LIST-TABLES] STATE:not-started — EVERY SELECTION TABLE LISTABLE
  filed: 2026-09-28 Frank
  status (2026-09-28): not started; FILED 2026-09-28 by Frank, eighty-fifth session, UNSCHEDULED: "I will eventually be asking that all tables be visible via --list mechanism"
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/spec/cli.md; docs/design/decision_families_survey.md; decisions D80 D131
  Companion to Frank's same-day rule that every selection is an ordered first-passing-predicate row table (memory pcrec-decisions-as-first-match-tables; the dfa_pfs[]/DFA_SELECT idiom): a `--list-<x>` listing (the existing family: --list-axes/--list-limits/--list-syntax/--list-analysis, docs/spec/cli.md) that prints each decision table IN ORDER — row name, the predicate stated in words, its deny flag — and, per compiled pattern, which row fired (the RX_*_WHY stamps are the per-artifact half). STEP 0 when opened: a census of the selection tables in src/ (DFA_SELECT users and any selection NOT yet a table — the spiderweb Frank named). Until then NEW tables are designed listable (rows as data carrying a name + predicate description, not code-only), so the listing is a read of existing data, never a retrofit. Spec hunk (D80) when built.
  OPEN QUESTION FROM O-74 (D131, 2026-09-29, [FINDINGS-BENCH-TIERS]'s B115 ledger): PROFILED changed `iso-ts`'s program (`program_sha256` moved fb085cf3 → e094fe46) with NONE of the six stamps the bench reads moving — a decision this listing's own census would need to name, since today no `--list-*`/stamp surface says which table fired. Not investigated further here; a live instance for STEP 0's census when this row opens. 2026-10-06 ADDENDUM ([DEC-STAMPS], decsurvey §3.6 + §4.4 + §4.7): STEP 0's census input is `docs/design/decision_families_survey.md` — §3.6's small stamp-token ladders (`UNROLL_K_WHY`, `VM_PRUNE_CEILING` + the `--emit-ir` listing, `STARTPOS_GUARD`, `UTF_CHECK`, the `REQ_WHY` alias, `VM_PREFILTER` with two sources) plus §4.4 and §4.7. Folded here, not a new row.
- [LOOSE-PRECHECK] STATE:not-started — no count-collapsed prefilter where it can read on past a match (K279)
  filed: 2026-12-30 owner ("loose-precheck: yes I approve this", D250)
  status (2026-12-30): approved, study first; his word: leave it for an optimization cycle, it must not slow the architecture work ([STATE-CODE])
  next: in an optimization cycle, code the test (after an accepting state, can the collapsed machine go on through another whole match?) and run it over the 23 patterns; then on patterns it was not found on, and its compile cost
  refs: D250; known_issues K279; docs/dev/lanes/k279_report.md, k279_evidence/collapsed.tsv, table.tsv; src/opt/select_engine.c `pf_admits[]`
  2026-12-30 record, the measure: it must pick the 5 patterns that are quadratic on many matches and spare the rest. Clean: one row in `pf_admits[]` beside `nullable-collapsed`. Not clean: a paragraph in tuning.md on the slow case and `-fno-prefilter`
- [DENSE-NOTES] STATE:not-started — OBSERVATIONS LOG: dense find-all and consumer-bound losses (notes only)
  filed: 2026-10-14 Frank
  status (2026-10-14): notes only (Frank: build the framework first, "keep notes ... we'll get to it later"); unscheduled until [FINDALL-NEXT] and the table plumbing ship
  next: append observations as they surface; evaluate once the playground exists
  refs: [FIND-BOUNDARY-SIDE] [REPEAT-RUN] [OPT-A] [FINDALL-NEXT]; docs/dev/lanes/regimefacts_report.md, armread_report.md; the kit's gridread F2 counts, r17b_prime.md; docs/design/plan_row_bodies/LOSSREAD-LOSSES.md; docs/dev/lanes/lossread_report.md
  NOTES 2026-12-13 lossread (C7 residue + the cell index): C7 = 8 cells, x1.2-x2.0, NOT diagnosed (one-pass rule: left on today's path): utf8-lead-no-cont jit x1.99 (`cover` DFA scan with no prefilter, 9 instr/B per tailcomp), phone-list-nested-plus vs x1.84 / jit x1.78, balanced-parens-rec jit x1.52, base10num-near-miss jit x1.36 / vs x1.35, us-zip-owasp rust x1.29 and ipv4-owasp rust x1.28 (~95 ns cells), numeric-id-nested-plus vs x1.23, phone-palindrome-6 jit x1.20 (loss mass 4.2). If suggestion 1's k = 1 kernel lands, re-read utf8-lead-no-cont first. Tracker map of every class and suggestion, plus the facts that fit no row (vectorscan block-som losses real, 4 excluded engine-cells, stability, oracle gap, not-measured): docs/design/plan_row_bodies/LOSSREAD-LOSSES.md.
  NOTES (append, dated): 2026-10-13 F2: `[a-z]+\b` on prose ("bounded", ALPHA's largest loss, +599 us) misses ~145 branches/KiB under EVERY scan form: the misses are the per-match verify's (consumer-bound), not the scan's; no kit form turns it. 2026-10-13 origsurvey: its \W side lands as often as [a-z] by landings, so origin alone does not fix it. 2026-10-13 armread: the DFA's per-match cost falls 7.7 -> 3.2 ns when matches are regular and dense (predictor). Hypothesis (unmeasured): batching (`next_n`) pays one unpredictable exit per block, not per match. 2026-10-14 r17b_prime: dfa-hat prose loses at g = 10.2 B, above every g*: near-hit depth (candidates fail after a few bytes); R17-b′'s honest SIMD-off effect is 5.5% of ALPHA's OFF loss, the 1.17 ms residual is mostly origin/consumer work.
- [TABLE-JUDGE] STATE:not-started — a TABLE-AGNOSTIC judge: picks.tsv + arm timings, any first-match table one producer
  filed: 2026-10-14 kit panel r1 T20 (all three critics independently)
  status (2026-11-10): not built (D77); [REGIME-EVAL] closed 2026-11-10 as superseded (span_pick/D186 per-regime evidence), so the replay-judge idea lives only here
  trigger: a second first-match table with a measured threshold needing a verdict (reseed rows, [PRIOR-COST-UNIFY], [SEL-COST])
  refs: docs/design/memfn/regime_eval.md; docs/dev/reviews/2026-10-14-r1-memfn-regime-eval.md (lane/memfn-r17 ab77bebaa); [LIST-TABLES] [MEASURE-SET]
  The general form of [REGIME-EVAL]: judging ANY declared selection table by replaying its picks against measured arm timings on held-out populations, with failing-direction controls. Sibling family: every selection table with measured thresholds.
- [DEC-RUNG] STATE:not-started — THE VM RUNG LADDER AS ONE SELECTOR
  filed: 2026-10-06 filer not recorded
  status (2026-11-05): UNSCHEDULED; widened by review 2026-11-05 r6 V17: one of FOUR "fact-selected emission + total fallback" members (rung ladder, alt island/chain, clskit ROWS, DFA cand_rows; lookbehind's 2-row table is the 5th, first declared)
  trigger: the next rung proposal ([ENG-BREP] lineage), when adding it otherwise costs three arms; OR the next count-pass/emit disagreement found in the ladder (r6 V17)
  refs: decisions D77
  Evaluate a `vm_rung_of()` first-match row table replacing the three walkers' re-derivations of the per-quantifier rung, with the stamp bits read from the row. D77 trigger: the next rung proposal ([ENG-BREP] lineage), when adding it otherwise costs three arms.
  Family note (2026-11-07, vlbbuild review F18 = SEAM-4): the lookbehind emission row of vlookbehind.md §5.1b is 13 `range` conditionals, a sixth family member.
- [DEC-KINDATTR] STATE:not-started — THE PER-`AKind` ATTRIBUTE TABLE FOR FACT WALKS
  filed: 2026-10-06 filer not recorded
  status (2026-10-06): not started; FILED 2026-10-06, decsurvey §3.8; UNSCHEDULED
  trigger: the next module that adds an AST kind.
  refs: decisions D77
  Evaluate one attribute row per AST kind read by `startanch`/`endwin`/`startset`/`req`/`mrl`/`ctxnode`/`nfa`, no-mover measured by `--emit-facts` over the corpus. Also asks whether the four "spliced call declined, D77" copies share one trigger. Trigger: the next module that adds an AST kind. (Survey §3.7's end-anchoring twin question rides this row.)
- [DEC-LIMITS] STATE:not-started — AN EFFECTIVE-LIMIT ACCESSOR PLUS A `behaviour` COLUMN ON `limits.def`
  filed: 2026-10-06 filer not recorded
  status (2026-10-06): not started; FILED 2026-10-06, decsurvey §3.9; UNSCHEDULED
  trigger: (D77) the next new limit or default change (today a default change touches ~9 sites).
  refs: decisions D77
  Low value now. Trigger (D77): the next new limit or default change (today a default change touches ~9 sites).
- [START-D1] STATE:not-started — G1 reads the ATTEMPT predecessor-byte memchr as a start byte
  filed: 2026-10-06 filer not recorded
  status (2026-10-06): not started; FILED 2026-10-06, start_table.md §2.4 D-1 / §6 Q4, D151 addendum 3; UNSCHEDULED
  next: starts on Frank's word; no row-specific trigger recorded
  refs: decisions D1 D77 D151
  G1 reads the ATTEMPT predecessor-byte `memchr` (N12, `EXACTPRED`) as a start byte (`(?m)^(a)` REQ_WHY "dominated"). RULED fix (1): G1 declines `EXACTPRED` rows, as its OWN row after the fold's C7, nothing inside the fold. GATED ON MEASURING the 33 artifacts (27 DFA + 6 HYB, auto/byte) first (D77): if restoring the pre-check is slower, the right fix may be a correct dominance argument for predecessor scans instead.
- [START-D2B] STATE:not-started — `start_anchor` is blind through a non-recursive call (`(?(DEFINE)(?<g>\Ga))(?&g)(b)`)
  filed: 2026-10-06 filer not recorded
  status (2026-10-06): not started; FILED 2026-10-06, start_table.md §2.4 D-2b / §6 Q6, D151 addendum 3; UNSCHEDULED
  trigger: a bench or real-world pattern that pays for the full-position search.
  refs: decisions D77 D151
  RULED: FILE, don't fix. D77 TRIGGER: a bench or real-world pattern that pays for the full-position search.
- [DEC-POSDOM] STATE:not-started — the position-domain decision family, a sibling layer under the start table
  filed: 2026-10-06 filer not recorded
  status (2026-10-06): not started; FILED 2026-10-06 by the start-table re-check, start_table.md §2.5/§5.4; UNSCHEDULED
  next: starts on Frank's word; no row-specific trigger recorded
  refs: src/gen/emit_dfa.c; decisions D77 D151; known_issues K49 K50 K73
  THE POSITION-DOMAIN DECISION FAMILY ("which positions are legal"), a SIBLING of the start table kept as a fixed layer UNDER it: it applies to every row's output and every re-entering `LOWER`. Members: K73's offset-0 rule (`pcrec_emit_start_zero`, `src/gen/emit_dfa.c:864`; 7 call sites in 3 spellings: emit_dfa.c:1123, :8861, :9041, :9457 and emit_vm.c:13439, :13741, :13795), K50 site 2 of "THE THREE 'TRY THE NEXT START' MECHANISMS" (`emit_dfa.c:9390`), K49's retry advance (`pcrec_enc_advance`, `emit_vm.c:13270`), the startpos guard (`-fstartpos-guard`, 3 rows) and the UTF check (`-futf-check`). Not folded into `cand_rows[]` (they answer a different question, §2.5); evaluate as its own family AFTER the start-table fold (a later separate row, never folded into the fold or into [DEC-FALLBACK]; Frank 2026-10-06, D151 addendum 2).
  STEP 0: census the sites by spelling (the 3 K73 spellings, the three "try the next start" mechanisms) against the encodings. D77: no build ahead of a measured need.
- [EST-REGISTRY] STATE:not-started — ONE REGISTRY FOR ESTIMATION CONSTANTS
  filed: 2026-09-30 Frank
  status (2026-09-30): not started; CHARTERED UNSCHEDULED by Frank 2026-09-30, D141; related [LIST-TABLES]
  next: starts on Frank's word; no row-specific trigger recorded
  refs: decisions D107 D141
  census every weight/bias/threshold/fitted constant in selection and estimation code; fold them (incl. clskit.c's PLACE) into `estimates.def` with value, units, RULED/FITTED kind, provenance and citing decision; a D107-style detector against stray numeric literals; `--list` visibility. No artifact change (identity sweep proves it).
- [MECH-SAN-ARM] STATE:not-started — the mech matrix has no arm that compiles generated code against a sanitizer
  filed: 2026-09-26 filer not recorded
  status (2026-09-26): not started; FILED 2026-09-26; checks column; SIZE S-M
  next: starts on Frank's word; no row-specific trigger recorded
  refs: tests/mech/run_sabotage_matrix.sh; tests/mech/CLAUDE.md; decisions D77
  `tests/mech/run_sabotage_matrix.sh` has NO ARM that compiles generated code against a sanitizer runtime (measured: exporting `GENCFLAGS` with `-fsanitize=` into the matrix's own environment before invoking it does not reach the harness's per-case gcc — `corpus:0fail/55pass` unchanged). S287 ([OPT-LITSCAN] S1 row (d), tests/mech/CLAUDE.md §"[OPT-LITSCAN] S1"): `OfsTest.maxk` not widened for the run's own last byte is a REAL heap-buffer-overflow READ (confirmed by hand `gcc-16 -fsanitize=address` reproduction against the sabotaged `[ab]/user` artifact), and it ships UNDETECTED-expected in this matrix — the second row in the tree whose defect is confirmed real only by a hand reproduction rather than by the matrix itself (S155's `framebuffer` arm is the first).
  Candidate fix named but not built: a `harness`-reusing sanitized arm (S155's own alternative path, also never taken) — `harness`'s per-case gcc invocation would need to be threaded to a sanitizer runtime, which is the actual gap, not the env-var plumbing. D77: build when a SECOND sanitizer-only sabotage row appears, or on Frank's word. MOTIVATION CHANGED -- MARKED FOR REASSESSMENT (2026-10-07, lane admin1007; STATE untouched): the motivating row S287 is no longer UNDETECTED-expected -- since [MEMFN] R4c (lane r4clx, 2026-10-06) the kit re-derives `maxk` and `ofs_pred_of` refuses the compile, so `S287_ofstest_maxk_not_widened.sh` carries `SAB_EXPECT=DETECTED` and scored `corpus:51fail/4pass` on both boxes (tests/mech/CLAUDE.md's S287 row).
  The row's premise ("a real defect the matrix cannot see without a sanitizer arm") now rests on S155 alone, which has its own `framebuffer` arm; the D77 trigger (a SECOND sanitizer-only row) is therefore back to unmet. Reassess: close as moot unless a new sanitizer-only row appears. UNSCHEDULED (Frank 2026-09-26: "don't schedule yet. Let's close tickets before we open more") — no lane until the open queue closes, on his word.
- [TEST-METRICS] STATE:not-started — append per-section runtime rows to a committed test_runtime_log.tsv
  filed: 2026-09-26 filer not recorded
  status (2026-09-26): not started; FILED 2026-09-26; harness column; SIZE S
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/dev/test_runtime_log.tsv; docs/testing.md; tests/lib/test_trailer.sh; docs/dev/artifact_size_log.tsv; docs/dev/test_metrics/; decisions D77
  every `make test` / `make asan` / `make ubsan` / `make test-axes` run appends one row per section (and, for the axes sweep, one row per axis) to a committed `docs/dev/test_runtime_log.tsv`: date, box (`uname` + a hostname class, since "the Mac" vs "ubuntubudu" is the distinction every entry in docs/testing.md's 2026-09-25/26 "Suite health log" entry needed and didn't have machine-readably), tree SHA + dirty bit, section/axis name, wall seconds, verdict, and the `PROCS`/`HARNESS_BATCH` values in effect — written by the existing completion trailer (`tests/lib/test_trailer.sh` already carries `RUN_STAMP_*` and the trailer directory; this row extends it rather than adding a second mechanism).
  `docs/dev/artifact_size_log.tsv` is ALREADY exactly this shape of log (one row per run, committed, diffable) but lanes/the manager have been treating its per-run growth as noise and discarding it with `git checkout --` before commit — this row's own design must decide whether `test_runtime_log.tsv`'s appends are committed periodically (e.g. at merge, the artifact-size log's own intended discipline per docs/testing.md "The artifact-size log") rather than repeating that discard. Timeouts (this file's own `RE-RECORD TRIGGER`, `K7_CPU`-family budgets, [TEST-REENTRANT]'s per-unit markers below) get sized from this log's real recent numbers instead of a number pinned once and read stale months later (docs/testing.md's 2026-09-25/26 entry catches two such stale reads).
  D77: no build before the design question above is answered — whether to widen `test_trailer.sh` in place or add a sibling writer. UNSCHEDULED (Frank 2026-09-26: "don't schedule yet. Let's close tickets before we open more") — no lane until the open queue closes, on his word.
  AMENDED (Frank 2026-09-26): (1) record TEST COUNTS per section/axis, not just time — tests run, passed, failed, skipped, info, allowed give-ups, % passing, and derived s/test — so time vs #tests can be read as linear or not (scrape the sections' existing `checks passed:`/`checks failed:`/case counts in the trailer; a section with no count is recorded UNCOUNTED, never 0); (2) record the ARCH and environment every row ran under: arch (arm64/x86_64), OS, hostname class, gcc version, repo/remote; (3) MERGEABLE across boxes/repos/branches: ONE FILE PER RUN under docs/dev/test_metrics/ (<date>_<host>_<arch>_<sha>_<runid>.tsv), rows uniquely keyed (run id + section) so any union is a valid dataset and duplicates dedupe; a script builds the trend view on demand (nothing aggregated is committed); chosen over a single file + .gitattributes merge=union (tool/repo-dependent).
  This SETTLES the row's open question: artifact_size_log.tsv moves to the same per-run scheme and stops being discarded.
- [TEST-REENTRANT] STATE:not-started — re-entrant test sections and units keyed by (tree SHA, unit, flags, box)
  filed: 2026-09-26 Frank
  status (2026-09-26): not started; FILED 2026-09-26; Frank's idea, quoted verbatim in docs/testing.md's "Suite health log" §2026-09-25/26: *"having testing sections be re-entrant might help if a part breaks"*; harness column; SIZE M
  next: starts on Frank's word; no row-specific trigger recorded
  refs: docs/testing.md; docs/dev/learnings.md; decisions D77
  sections and long-section UNITS (one axis of `make test-axes`; one sanitizer sub-suite of `make san`/`make asan`/`make ubsan`; one mech sabotage row) record a completion marker keyed by (tree SHA, section/unit identifier, flags, box) on success; a re-run of the same suite at the same key SKIPS units already marked green, so a kill or timeout loses one unit rather than the whole run. WITNESSES (2026-09-25/26, docs/testing.md's own entry): the killed unbatched `make test-axes` sweep discarded 26 of 28 already-green axes when it hit its 5-hour cap in bit 27; the killed Mac `make asan` run (exit 124 past 3 hours) discarded whatever sub-suites it had already cleared, with no artifact recording which those were.
  PRECEDENT: `run_axes.sh`'s own `AXES=` env var is the existing MANUAL form of this idea (a human names the subset to re-run); this row is that mechanism made automatic and keyed rather than hand-invoked. MUST NOT WEAKEN THE GATE: a marker is invalid — and its unit re-runs — on a dirty tree, or on ANY flag/toolchain change (compiler version, `CC`, `GENCFLAGS`, `HARNESS_BATCH`, the sanitizer flag set) even if the tree SHA is unchanged, per the check-design lesson that a control sharing a source with what it controls is no control at all (docs/dev/learnings.md §3). D77: this needs [TEST-METRICS]'s trailer-widening mechanism (or an equivalent) to land first, or on Frank's word — the marker format should share a home with that log's own row rather than invent a third file. UNSCHEDULED (Frank 2026-09-26: "don't schedule yet.
  Let's close tickets before we open more") — no lane until the open queue closes, on his word.
- [LAYOUT-DRAW] STATE:not-started — one shared layout-draw module for the layout-control family (harness tooling, low priority)
  filed: 2026-11-18 kit manager's proposal (kit critic round r44 on lane/memfn-forms, finding A), accepted by the main manager 2026-11-18
  status (2026-11-18): filed, NOT SCHEDULED; harness tooling, low priority; waits on its trigger; no build, no design beyond this row
  trigger: (D77) the next harness needing layout control, or any sibling in the family changing how it draws a code layout
  refs: docs/dev/optloop/k87twin_align.sh; docs/dev/optloop/rewtwin/timing_pad.py; studies/artrev/timing.py; docs/design/memfn/span_cards/slot/link.py; memfn/tests/span_forms/cards.py (branch lane/memfn-forms only); docs/dev/reviews/ (kit round r44); decisions D77
  The members of the layout-control family each draw code layouts their own way; the row is ONE shared draw module they all use. Members as named by the kit, found on main unless noted: k87twin_align.sh (docs/dev/optloop/k87twin_align.sh); rewtwin/timing_pad.py (docs/dev/optloop/rewtwin/timing_pad.py); studies/artrev/timing.py; span_cards/slot/link.py (docs/design/memfn/span_cards/slot/link.py); the pools in cards.py (memfn/tests/span_forms/cards.py, present on lane/memfn-forms, absent from main at ae57a8e06); the bench's auto-align64 (in the sibling pcrec-bench repo, not looked up here).
  UNLOCK: paired draws (the same layout draw applied to both sides of a comparison); trigger: the power rows below accept at tau 1 %.
- [FEAT-GLOBAL-RETIRE] STATE:not-started — retire pcrec_enabled_set_spec's process-global enabled set
  filed: 2026-10-12 (first appearance in plan.md, git; author unrecorded)
  status (2026-09-21): from [REL-1.11]
  trigger: (D77) the next change that touches those modes' feature path, or [LANG-1]'s C study if it wants the library thread-safe end to end.
  refs: decisions D77
  `pcrec_enabled_set_spec`'s process-global enabled set survives only for the CLI query modes that never call `pcrec_compile()` (`--probe-ask`, `--count-groups`, `--list-source`, `--list-syntax`'s built-status probe). A parallel path (memory `pcrec-general-mechanisms-not-special-cases`): route those through the pure resolver + an explicit set and delete the global. TRIGGER (D77): the next change that touches those modes' feature path, or [LANG-1]'s C study if it wants the library thread-safe end to end.

- [CI-RUNNER-PIN] STATE:not-started — pin CI to ubuntu-26.04 so its gcc matches the dev boxes
  filed: 2026-10-13 Frank (session 111)
  status (2026-10-13): not started; CI ran `make strict` under ubuntu-latest's older gcc and failed on a maybe-uninitialized false positive gcc 15.2 does not report (code fix: lane citri)
  trigger: GitHub's ubuntu-latest migration to Ubuntu 26 (begins 2026-10-19); then replace `ubuntu-latest` with `ubuntu-26.04` in .github/workflows/ci.yml
  refs: .github/workflows/ci.yml; docs/testing.md "CI"; decisions D2
  Frank, 2026-10-13: "we can wait" — no apt-installed gcc in the meantime. Pinning makes the CI compiler a deliberate choice instead of drift, so a red CI `make strict` means what a red local one does.

- [REPEAT-RUN] STATE:not-started — required-run and span analysis should see through exact repeats (`A{4}` reads like `AAAA`)
  filed: 2026-10-13 Frank (session 111), "file it for later review"
  status (2026-11-05): named as the REP (power) arm of alt_normal_form.md rev 1's one fixed-width description (§3.5, §9 S3); a later follow-up note decides its six points; 2026-10-13 probe: A{4} REQ_RUN none vs AAAA 41414141@3
  next: Frank's review; no measurement lane until then
  refs: memfn/docs/ideas.md (2026-10-13 entry); [SPAN-ISEL]
  The general form: an exact repeat `X{n}` of a fixed-width atom IS a width-n*w member, so the run extractor (and the VM's literal-run selection) should read it as such (`ab{3}c` has required run `abbbc`; `[0-9]{4}` is a width-4 span member). Fix the reading in the analysis, never a parser rewrite to a sequence. Likely cost: the VM half (counter loop vs one memcmp) more than the search-start half. Population unmeasured.
  Frank, 2026-10-13: "pcrec could construct a span for memfn that isn't actually what the pattern says." GENERAL FORM: a span is a fact about the LANGUAGE, derived from IR/automaton, not the spelling (`A{4}`->`AAAA`, `abc|abd`->`ab[cd]`, `a(?=bc)`->`abc` as a search condition). Soundness bar by use: a SEARCH span need only be necessary (every match has it); a MATCH-STEP span must be exact. Facts only to the kit (D157); each derivation needs an identity proof + a planted-wrong-derivation sabotage.

- [FIND-BOUNDARY-SIDE] STATE:not-started — a find site may scan for the boundary's other side (`[a-z]+\b`: scan for \W, not [a-z])
  filed: 2026-10-13 Frank via the kit (session 111), on R17-b's ALPHA losses: "not your issue" (the kit's): pcrec's choice of what the FIND site scans for
  status (2026-10-13): F2 (kit, responses.md 56f8c37a0): bounded prose misses ~145 branches/KiB under EVERY scan form, so the loss is the consumer's per-match verify, not the scan or origin; candidate levers: batching (next_n), [REPEAT-RUN]
  next: discuss with Frank (D161 window/landmark territory) before any design lane
  refs: decisions D161; docs/design/memfn/window_contract.md; memfn/docs/ideas.md; [REPEAT-RUN]; [START-DENSE]
  The general form: a match is bounded by conditions on both sides; the find site should scan for the RAREST necessary condition, which can be the transition OUT of the run (the \b side, \W) rather than the run's own set. pcrec owns the choice of origin (D161 add. 9); the kit owns the method.

- [BREF-SPAN] STATE:not-started — a fixed-offset backreference as a superset DFA plus one span-equality check
  filed: 2026-10-13 Frank (session 111), "yes file it"
  status (2026-10-13): not started; `([abc]{4})blah\1` today: ENGINE "vm" (capture group), REQ_RUN "626c6168@0"
  next: Frank's review; no measurement lane until then
  refs: [REPEAT-RUN]; [BREF-FOLD-ONCE]; [M4-CALLOUTS]; [POSTFACT]
  Replace `\1` by its group's LANGUAGE (a necessary superset the DFA runs at full speed), then verify the two fixed-offset spans are equal (one memcmp; folded for caseless). A pure DFA is possible (finite capture set) but k^w states. Admission: group and `\1` at fixed offsets from the match start (or both from the end), the group captured once; variable widths or re-captures decline (a failed equality could hide another decomposition at the same start). The group span is known, so captures come free.

- [POSTFACT] STATE:not-started — user-supplied predicates on captures ("post facts", e.g. `int($1)<=255`), compiled into the matcher
  filed: 2026-10-13 Frank (session 111)
  status (2026-11-08): idea stage; Frank proposed the WHERE operator `rx ## predicate` (`$` = the operand's text, one value only, no captures, DFA-lowerable), body file 2026-11-08; discuss before any design lane
  next: discussion with Frank: syntax/module (a non-PCRE extension, D26), placement semantics, the three tiers below
  refs: [M4-CALLOUTS]; [VAR]; [BREF-SPAN]; decisions D26 D193; docs/design/plan_row_bodies/POSTFACT.md; [COND-FAMILY] (umbrella)
  2026-11-10 (owner, D193): the group-0 rule is ruled: at most one group 0 on any path (alternation max, sequence sum, repeat multiply; refused at the second occurrence's offset); a path with none reports the whole match; it consumes its outside context. VM: a capture replacing the match; DFA fixed-context form = lookaround context via the checker product. Script runs are a spelling of these predicates (no row until a use appears); label predicates are checked at a group's close when captures are present (honour-on-close, built with the first predicate build).
  Frank: callouts can express it (by design), but lean into compilation: place the check INLINE, and check each \d as it arrives for a quicker bail. Three tiers by what the predicate is: (1) REGULAR predicates (numeric range over a digit span, length, set membership) LOWER INTO THE AUTOMATON (pcrec generates the range regex), so the DFA keeps its speed and bails per digit for free; (2) non-regular predicates as compiled inline assertions at their placement point (VM; callout semantics: fail = backtrack); (3) DFA candidate + post-verify only where the decomposition is unique (fixed widths, as [BREF-SPAN]).
  HOW GENERAL (2026-10-13): one-integer linear predicates (ranges, mod m, and/or/not) are ALWAYS regular over decimal digits (Presburger / Buchi-Bruyere) with small DFAs; relations between two sequential numbers (`$1<$2`) or length-vs-value counters are regular ONLY when bounded, with states ~ product of value ranges. Rule: lower when one-variable, or bounded and the priced state count fits the size ladder; else lower a NECESSARY approximation (digit count, leading digit) and check the rest inline.
  2026-11-06 (Frank "Yes"; manager): family (C), algebra over sets of STRINGS. Its result is an automaton (size-laddered product), not a node. It shares ONE product construction with [ENG-LOOK] (build it once for both) and its operator vocabulary with [CLASS-SETOPS].

- [COUNT-FROM-GROUP] STATE:not-started — a repeat count read from an earlier capture's value (length-prefixed data: `5:hello`)
  filed: 2026-10-28 Frank (session 127), witness `(\d{1,2}):.{\1}` (netstrings; the bench's unusual set does it with a callout)
  status (2026-10-28): not started; idea stage; unscheduled. TRIGGER: a user ask for length-prefixed parsing (netstrings, bencode, chunked bodies, TLV), or the bench measuring the callout form as slow
  next: discussion with Frank (spelling, unit), then a design note beside [POSTFACT]'s
  refs: [POSTFACT]; [VAR]; [M4-CALLOUTS]; [INLINE-C] (rx_u64 is the callout form's parser); decisions D26
  Manager notes (2026-10-28): (1) SPELLING: not `{\1}` — PCRE2 already reads `.{\1}` as literal `{`, backref 1, literal `}`, so it would silently change a valid pattern; needs a form PCRE2 refuses today (the `${...}` family). (2) UNIT: netstrings count BYTES; in UTF mode `.` is a character, so the form must say what it counts. (3) LOWERING, same rule as [POSTFACT]'s HOW GENERAL: a BOUNDED count source (`\d{1,2}` = 0..99) is regular (one alternative per value) and lowers into the DFA when the priced state count fits the size ladder; an unbounded source (`\d+`) is a VM counter loaded from the capture. (4) SHARE with [POSTFACT] how a capture is read as a number. Advantage over the callout form: the compiler sees it (DFA, prefilters, no --allow-code).
  SCOPE (Frank 2026-10-28, agreed): pcrec stays a MATCHER. This row + binary integer reads (u16be/u32le as count sources, not only decimal) + [CAPTURE-ARRAY] give 'validate and locate' over length-prefixed/chunked data (netstrings, bencode, PNG chunk walk, JPEG segment walk); offsets/random access, checksums beyond callouts, decoding and typed-tree output are a different tool (Kaitai/Hammer territory), not pcrec.

- [CAPTURE-ARRAY] STATE:not-started — a repeated capture group records EVERY iteration (an array), not only the last
  filed: 2026-10-13 Frank (session 111), witness `(?:(\d+)\s*\,?\s*){1,50}`
  status (2026-10-13): not started; idea stage; PCRE2 keeps only the last iteration (a pcrec extension, D26)
  next: discussion with Frank (opt-in syntax per group, API shape, oracle)
  refs: [POSTFACT]; [VAR]; [M4-CALLOUTS]; decisions D26; docs/spec/match_api.md (rx_group_entry); [COND-FAMILY] (future client: the predicate `capture(@x)`, an unbounded array of a `+` loop's settings; P-23, 2026-11-23)
  Prior art: .NET Group.Captures, Python `regex` captures(). Opt-in PER GROUP so other groups pay nothing. Bounded repeats ({1,50}) give a fixed slot array; unbounded needs a caller buffer plus an overflow code. VM: slot i written by iteration i, the count trailed so backtracking discards abandoned iterations. DFA: only via tagged-DFA positions per iteration (bounded), likely VM-only first. An API addition and abi event; build it BEFORE [IFACE-PUSH] (Frank 2026-10-13: features first, so the push knows what the new API must hold). Oracle: python `regex` captures() is a new dependency (bench-side or opt-in).

- [DEBUG-CHECKS] STATE:not-started — an opt-in CHECKED generation mode: caller-misuse and invariant checks for development
  filed: 2026-10-16 Frank (session 113, from D165 addendum 3: the iterator owner check dropped from the hot path)
  status (2026-10-16): not started; filed, not scheduled. Charter = inventory first: every dropped or declined guard plus every UB clause the spec states, each as a candidate row
  next: STEP 0 inventory lane (read-only) on Frank's word: list candidate checks with site, cost class and the spec UB clause each would detect
  refs: decisions D165 add. 3, D133 (-futf-check), D45, D158; docs/spec/match_api.md §5.3, §10; findall_iter.md rev 3 (IT4, IT5)
  One opt-in generation axis (a compile-time contract value; never default, never in timing cells) that emits checks for what the release artifact leaves undefined: the iterator's owner/foreign-buffer compare (dropped by D165 add. 3), subject/vars/buffer immutability while an iterator is BOUND (a captured hash or length+pointer compare), descriptor sanity (frame/trail sizes vs the artifact's stamps), startpos/caps/NULL arguments, buffer-overrun canaries on caller-provided frames, and internal invariant asserts (cursor monotonicity, LOWER-handoff progress, MRL bound).
  Questions for its design: one axis or per-check denies (the [OPT-SETS] set shape: `debug` as a named set over check rows); the report channel (a distinct give-up code vs __builtin_trap); whether `-futf-check` and `-fstartpos-guard` fold in as members; how test-axes and the sanitizer battery use it (a natural pairing with make asan/ubsan); the abi/stamp rule (a CHECKED stamp so a checked artifact is never benchmarked by mistake).
- [DECISION-LOG] STATE:not-started — an opt-in DECISION CHANNEL: every compile-time choice, what went into it, and why
  filed: 2026-10-16 Frank (session 113: "as pcrec, or perhaps even memfn, makes choices about which way to go, it outputs text to this channel")
  status (2026-10-16): not started; filed, not scheduled. Absorbs the analysis-bundle demotion report (D162 add. 4 gap) and the part-layout/rank choices (D163 add. 9)
  next: design note on Frank's word; STEP 0 = inventory of decision sites by the selection tables (cand_rows, fit_rungs, entry_rows/part-layout, req_admits, dfa_pfs, kit fd_rows)
  refs: decisions D162 add. 4, D163 add. 8-9, D157; rows [LIST-TABLES], [V-H], [DEBUG-CHECKS], [KNOW-SRC]; start_table.md C0's selection trace; findings.md §7
  One channel, off by default and switchable (a CLI flag / pcrec_options field / config line; never changes an artifact byte), on which every decision site writes one record: the table and the row that fired, the rows that declined ahead of it and the conjunct that failed, the inputs read (facts, analysis block + provenance + why, measurement-set row, explicit control vs preset), and a held/declined outcome where one applies. pcrec's tables write pcrec records; the kit writes its OWN records through a text callback on the seam (facts in, kit text out: D157 holds).
  Family (SIBLING lens): the compile-time selection trace start_table.md C0 built for the gates is this channel's machine form, so promote it rather than add a parallel writer; [LIST-TABLES] lists what the rows ARE, this lists which fired; `--emit-facts` lists facts. Design question: one channel with a machine (TSV) and a human rendering, or two. Distinct from [V-H] (a runtime matcher trace) and [DEBUG-CHECKS] (runtime checks).
- [STREAM] STATE:not-started — ONE INSTRUCTION STREAM: the agreed end state, reached by ride-along migration steps
  filed: 2026-11-01 Frank (manager wrote the row; lane stream4 drafted it)
  status (2026-11-06): no step built. Frank GO (2026-11-06): A-REV's chain runs NEXT after lookbehind stage 1 + alternation land: S1 record, S1M, [ROWCONJ], vlookbehind's adopting revision, then the reverse-DFA proof step. VM-base frame OPEN
  waits: A-REV S3 only (the VM-hosted reverse DFA), on [CHECKERS]'s design (owner 2026-12-01, lookaround-pause-lift: "confirm"; S1-S2 lifted)
  next: the manager confirms the roadmap; then each step is proposed when its ride-along trigger fires, and built only on Frank's go for that step
  refs: docs/design/stream/manifesto.md; docs/design/stream/roadmap.md; docs/design/stream/approach.md; docs/dev/reviews/2026-11-01-r3-stream3.md; decisions D182 D185
  THE AGREED END STATE (manifesto.md): every artifact is one program of typed instruction records (VM control, automaton components, kit sites) chosen per point in the pattern; parts with contracts; seams with a run-time hand and a plan-time card carrying facts both ways; crossings deliberate and negotiated through declared seams; "dfa"/"vm" become derived stamps; hubs get owners and declared extension shapes. Frank: "This project is more than simply its stated goal. It's an effort to produce a viable long term project that can grow."
  HOW (roadmap.md, LIVING): incremental, never big bang; byte-identical where possible (one comparator); a RATCHET: the inventory of parallel mechanisms and undeclared crossings (baseline 24 at main 3f777330e) must fall with every step, and a step that adds one without deleting one is rejected. THE RIDE-ALONG RULE: each code AREA is a migration unit; when an optimization, kit request or fix opens an area, its next migration step rides in that change or lands just before it. HELD until measured: the per-stretch planner with new rows, backtracking across seams, the held kinds. NOTHING IS BUILT WITHOUT FRANK'S GO PER STEP.
  2026-11-06 (lane spandir; manager): forward and reverse spans are ALREADY one mechanism in the table DFA (one scan-edge pass, one emitter, one kit ADVANCE site with `reverse` as a fact). The reverse loop span for `(?<=a{1,254}b)` comes for free on the proof step's reverse machine. A-REV S1 also folds dir_fwd_skip/dir_rev_skip into one renderer (0 bytes). vlookbehind's adopting revision words the pieces study's backward span count as a rendering row of the A-REV record, never a second analysis.
- [COVER-PRICE-WITNESS] STATE:not-started — cover vs byte-class-bounded: the bench's utf8-lead-no-cont x1.95 as a named pricing witness
  filed: 2026-11-02 manager (from bench O-117, window b149w2)
  status (2026-12-31): lane covchoice MEASURES (no build go): the choice now stands in the way of fixed-place groups by default; `\b\d{4}\b` costs more than `\b(\d{4})\b` on ordinary text. Filed 2026-11-02, nothing built.
  trigger: the kit's D176 priced stop choice build opens (then its pricing tests include this pattern and hex8's tiny-subject cell); or a user-facing complaint.
  refs: bench O-117; D176; window_site.md "Known gaps"; [MEMFN-POSCOST]; memory pcrec-one-pass-loss-chasing
  Charter: add the pattern to the pricing tests on BOTH layers, scalar default and SIMD-on, each against the old byte-class-bounded scan; solved only when the chosen arm is no slower on both (Frank 2026-11-02: not cover-or-not, it depends on whether SIMD is in the cards; a two-load vector window plausibly wins with SIMD on). Confirm the mechanism; no special-case decline. SIMD cell pre-registered via memfn R-31. EVIDENCE (2026-11-02). Bench: `[\xc2-\xdf](?![\x80-\xbf])` x1.95 slower on 19/19 large subjects (0.192 -> 0.375 ns/B), x1.20 short; hex8-bounded x1.5 slower on 60-B subjects (+35 ns) while x0.42 on large.
- [PAIR-LOOKAHEAD-TIME] STATE:not-started — measure the two-stream look-ahead's first width in TIME
  filed: 2026-11-02 manager (from bench O-117)
  status (2026-11-02): filed; nothing built. memfn/src/ofsskip.c `PAIR_LOOKAHEAD` = 128 is instruction-chosen (s3_report 11.2) and labelled UNMEASURED. Bench: union-select x1.15 large / x1.11 short (cb32eda28 vs 614d45eb3), username-password-pair x0.057 nocaps.
  trigger: the kit's next timing window on this box, or the measurement-set revision for the pair card (D176 Q3).
  refs: bench O-117 4.3; s3_report.md 11.2; D176; memory pcrec-suspect-tuning-constants
  Charter: sweep w (32..512) on union-select and the query-string pair on the two bench subjects' shapes, ONE bounded effort, then accept or retune; bar is memory pcrec-one-pass-loss-chasing. Do it after R-30's abi 94 (it changes the same pre-check; the loss may have moved).
- [BENCH-WITHDATA] STATE:not-started — bench "pcrec with subject data": held-out analysis bundle, never slower than standard
  filed: 2026-11-02 manager (Frank: some patterns need subject data to choose well; get the bench on board; "the analyze version should always at least match if not beat the standard")
  status (2026-11-02): filed; nothing built. Bench told (inbox I-175). The compile-only census is ours and may run as light work at any time.
  trigger: span_pick stage 2 (measured per-method cards) lands; the census may run before it
  refs: D186 addendum 1 (smp20 the watched witness, read blind AND with a text-like bundle); analyze/ (pcrec-analyze, the shipped log/weblog bundles); `pcrec --analysis NAME`; docs/design/memfn/span_pick.md; [PILOT-SIMD] (the same re-time-only-movers economy)
  Charter: (1) compile-only census: every bench pattern compiled blind and under each matching bundle, listing the patterns whose bytes move. (2) The bench adds a second pcrec testee, "pcrec (with subject data)", timed only on the movers; the headline stays the blind pcrec (unknown subject), and other engines take no subject data. (3) No training on the timed bytes: each bundle comes from a HELD-OUT sample of the same subject kind (another file, or the other half of a split), with its name and digest recorded. (4) The bar: with-data pcrec MATCHES OR BEATS standard pcrec on every cell whose subject kind MATCHES the bundle's, beyond noise (Frank 2026-11-02; other kinds are bounded by the pick's robustness rule); any loss is a mechanism finding (data made the choice worse), never accepted as a trade. (5) Report the data-limited set: patterns where blind pcrec loses to another engine but with-data pcrec wins.
- [PILOT-SIMD] STATE:not-started — the pilot's SIMD-on layer: re-time only sites whose arm bytes change under -fmemfn-simd
  filed: 2026-11-02 manager (Frank: the choice depends on whether SIMD is in the cards; the pilot is SIMD-off only)
  status (2026-11-02): filed; nothing built. The scalar pilot runs now (jobs 805-806).
  trigger: the scalar pilot verdict (job 806) is read, and the kit's vrun SIMD family has its official verdict run (R-31)
  refs: docs/design/pricing_rulepilot.md §9 item 1; [PRICE-BAKEOFF]; [COVER-PRICE-WITNESS]; memfn R-31
  Charter: rebuild every pilot arm with SIMD on; count sites where any arm's bytes move (identical bytes reuse the scalar timings); time only those. Report whether the scalar rule list still holds on the SIMD layer: the first measured test of absorbing a new method (rules re-search, pricing adds rows).
- [UTF-END-ASSERT] STATE:not-started — K74: end-of-subject assertions at an ill-formed UTF-8 end diverge from libpcre2
  filed: 2026-11-06 Frank ("file utf issue unscheduled if it doesn't have a home"); manager wrote the row
  status (2026-11-06): UNSCHEDULED, no home row owns the ill-formed-position family; documented as a known divergence at the first default move (D37 addendum)
  trigger: a user report, or the next change touching ill-formed-position semantics under -e utf8
  refs: docs/dev/known_issues.md K74 (and K73, K75 fixed); D132; D133; D37; [FEAT-FAMILIES]; docs/dev/lanes/k73utf_report.md
  First step when picked up: ONE pcre2-reader question (D181) — is PCRE2's answer for `$`, `\B`, `\z`, `\Z`, `(?m)$`, `(?<!.)` at an ill-formed subject end under PCRE2_MATCH_INVALID_UTF a defined rule or a quirk? Defined: fix pcrec to match (likely an abi event). Quirk: follow the standard and file upstream (D26 addendum). Witnesses from k73utf_evidence/ and iterdoc_report.md.
- [SCRIPT-TESTS-RUN] STATE:not-started — no scripts/tests/*.test runs in make test or the battery; only the lane that wrote one runs it
  filed: 2026-12-06 manager (review r185 F5)
  status (2026-12-06): not started; the self-tests of the box queue, queue monitor, wtprune, watchdog and the new doc checks are lane-run claims only
  next: a census of the self-tests (count, wall time, which take the box lock or need a live queue), then wire the fast ones into make test and the slow ones into the full battery (D177); a test that cannot run unattended says so in its header
  refs: docs/dev/reviews/2026-12-06-r185-subdirrule.md; scripts/fullsuite_job.sh; D177; memory pcrec-check-design-lessons (K35: populations nobody counts)
- [SIZE-ISLANDS] STATE:not-started — an over-size DFA becomes a VM with DFA islands, moving chunks to the VM until it fits
  filed: 2026-12-06 owner (size-decline: "as an interim solution I agree. However, this should also be pursued as a partial vm/dfa hybrid. A vm with dfa islands. Then we convert strategic chunks of the dfa graph into vm until we pass threshold.")
  status (2026-12-06): not started; the interim (K177: a whole over-size DFA artifact declines to the VM under --engine=auto) is lane k177fix
  next: architecture note first ([ARCH-STEP]), from APPROACH.md "DFA islands inside the VM engine", D50 (this row is its new trigger), the stream manifesto (islands as admission rows) and [FIT-RUNG-ORDER]; the design question is which chunks move
  refs: K177; [ENG-ISL] (closed: the VM alternation island); [ISL-PRICE]; [FIT-RUNG-ORDER]; [CHECKERS] 3.7 (product size); decisions D50 D137
  NOTE (2026-12-06, owner): UNSCHEDULED: "The size island can stay unscheduled for now"; focus is [CHECKERS]
  NOTE (2026-12-06, r183 PRED-1): today `[ab]*a[ab]{13}c?d?e?f?` (size decline) ships a plain VM while `{14}` (state overflow) ships a count-collapsed hybrid; a size-side collapse rung is a first step toward this row
- [ISL-PRICE] STATE:not-started — the VM island-vs-chain pick row prices by SIZE, not by work
  filed: 2026-11-06 manager (lane altbuild R2)
  status (2026-11-06): not started; witness x(?:[éà]|q2|r3)y forced-VM: after the alternation merge shrinks the chain, the row picks the chain at 2.0x the island's instructions (325.5M vs 161.5M); no corpus/bench cell yet
  trigger: the bench's VM-forced wide-alternation ladder (inbox I-176) or any corpus/bench cell showing a chain pick slower than the island
  refs: docs/dev/lanes/altbuild_report.md; [RUN-POS-SET]; [ENG-ISL-S2]; [OPT-ALTHASH]; decisions D186 D137
  Member list (r5 SLOT-8, filed 2026-11-07): island acceptance has THREE size answers (the per-subtree VM_ISL_SIZE_FACTOR test, the per-artifact guard, the [ART-SIZE] retry row); this row prices all three. NOTED: the `vm_islands` publish site (emit_vm.c) moves to the job-publish block when touched.
  Price the row by work (try count or a measured card), not bytes; VM_ISL_SIZE_FACTOR is an unmeasured constant (memory pcrec-suspect-tuning-constants). Lane altbuild2 measured both estimates wrong in both directions (island 6x over on long words; chain 2-3x over): once the [ART-SIZE] retry row (K139) makes acceptance exact, the in-emitter size guard is a speed-only shortcut and a candidate for deletion (a simplification), measured here.
- [ALT-NF-CHK] STATE:not-started — alternation-normal-form check follow-ups (r5 altcode CHK-1/3/4, TRD-3 pair test)
  filed: 2026-11-07 altland (landing of lane/altbuild; review 2026-11-06-r5-altcode PLAN items)
  status (2026-11-07): not started; four small check items, none blocks the landing
  trigger: the next change to the trie-identity sweep, island section 11 or [facts-pieces], or a red that one of them would have caught
  refs: docs/dev/reviews/2026-11-06-r5-altcode.md (CHK-1, CHK-3, CHK-4, TRD-3); tests/codegen/run_trie_identity.sh; tests/island/run_island_tests.sh
  CHK-1: the trie-identity sweep now runs behind the owner (416 of 500 patterns rewritten); add a second pass with the owner denied on both sides or a non-trivial-trie count floor, and re-measure the 64/500 and 94/500 table rows. CHK-3: island section 11 lost its "ladder straddles the cap" non-vacuity cell; add a reach count (2 of 3 rungs reach the retry today). CHK-4: `[facts-pieces]`'s "3 of 3 declines" compares the witness table's labels to a literal 3; read the count from the enum. TRD-3: a test entry for the `-fno-cls-kit` deny pair restoring the refusals.
- [ALT-NF-SPINE] STATE:not-started — one spine flattener/builder and one A_WCLASS see-through policy (r5 SLOT-2 wider family, SLOT-5)
  filed: 2026-11-07 altland (r5 altcode PLAN items)
  status (2026-11-07): not started; owner/altcls pair already shares a builder (FIX-NOW landed); the wider family and the three A_WCLASS policies remain
  trigger: [ENG-ISL-S2], a fourth reader of the spine, or the EMIT-3 fix if it lands there
  refs: docs/dev/reviews/2026-11-06-r5-altcode.md (SLOT-2, SLOT-5); src/opt/altnf.c; src/opt/altcls.c; [ENG-ISL-S2]
  SLOT-2 wider family: rxt_compose and lmwalk re-implement the flatten/cat/alt helpers. SLOT-5: three spine-step policies over `A_WCLASS` (`pcrec_ast_seethru`, `vm_seethru`, the island's raw `t->l`); the EMIT-3 flip is two of them disagreeing. Shape: one flattener plus a declared policy table.
- [ALT-ISL-HOPELESS] STATE:not-started — skip the size-refused island retry when it cannot fit (r5 TRD-4)
  filed: 2026-11-07 altland (r5 altcode TRD-4, D77-held)
  status (2026-11-07): not started (D77-held); the retry row roughly doubles compile work on a size-refused island-bearing VM compile (3,000 words: 2.30x the direct deny); bounded by FIT_REP_ONCE
  trigger: a caller measures the refused-anyway compile cost as a problem (D77)
  refs: docs/dev/reviews/2026-11-06-r5-altcode.md (TRD-4); K139; docs/spec/limits.md section 8.4
  A cheap hopeless-case skip before the retry row; EMIT-2's re-ordering does not remove this cost.
- [ALT-REQ-PIECES] STATE:not-started — re-derive PCREC_MAX_REQ_PIECES with headroom (r5 TRD-5)
  filed: 2026-11-07 altland (r5 altcode TRD-5)
  status (2026-11-07): not started; the bound (10) equals the bench peak with zero headroom (21 altwide files at exactly 10); inert today (the code drops the description over it)
  trigger: the first consumer of the pieces description lands
  refs: docs/dev/reviews/2026-11-06-r5-altcode.md (TRD-5); src/core/limits.def; docs/design/alt_normal_form.md section 3.4
- [KIT-POLICY-TABLE] STATE:not-started — one kit policy-constant table (noise z, gate default, MATERIAL), outside the sets
  filed: 2026-11-06 manager, from the kit's span_cards review (SLOT-7)
  status (2026-11-06): not started; today noise policy has no single home (gate_e6 in kit-grid.tsv; z not yet a constant anywhere); unify when row 1 writes z (row 1's E2 unification)
  trigger: span_pick row 1
  refs: docs/dev/reviews/2026-11-06-r4-memfn-span-cards.md; [MEASURE-SET]; decisions D176
- [SCAN-MULTIEXIT] STATE:not-started — scan-edge spans for runs whose rows agree outside the class, not only ONE exit target
  filed: 2026-11-06 manager, from lane spandir (U1, SUSPECTED)
  status (2026-11-06): not started; held [OPTLOOP] candidate. `^[a-z]{2,12}(?:\s|;)` gets 0 edges in every machine because precondition (1) requires one exit target; the emitter's argument seems to need only agreement outside the class. Direction-neutral
  trigger: a hot bench/corpus cell with a counted run followed by a multi-way continuation; first step a compile-only census on a scratch probe build
  refs: docs/dev/lanes/spandir_report.md; src/opt/scanedge.c; [OPT-5]; roadmap A-REV
- [PCRE2-EXCEED] STATE:not-started — lift refusals that exist only because PCRE2 refuses (numeric limits); list where pcrec exceeds PCRE2
  filed: 2026-11-06 Frank (D26 addendum: the accept set is a floor, not a ceiling)
  status (2026-11-06): not started, unscheduled; first candidates: the lookbehind branch ceiling LA_LOOKBEHIND_BRANCH_MAX 65535 (vlookbehind stage 1) and PCREC_MAX_REPEAT 65535 ({65536}); a grep of limits.def rows whose only reason is PCRE2 finds the rest
  trigger: after lookbehind stage 1 lands; or a user hitting one of these limits
  refs: decisions D26 (+ 2026-11-06 addendum) D38; src/core/limits.def; docs/pcre2_compliance.md; [VLOOKBEHIND]; [IFACE-PUSH]
  Scope (Frank): (1) per limit, lift it where pcrec matches correctly, each with an ORACLE PLAN (libpcre2 cannot check it: python re, a brute-force checker, or a reduction to a checkable case). (2) A DOCUMENTS NOTE in the compliance file: a table of every place pcrec exceeds PCRE2 in numbers (limit, PCRE2's value, pcrec's, why safe). (3) A PCRE2 COMPATIBILITY MODE: an opt-in that refuses exactly what PCRE2 refuses, for callers who need the same accept set (shape TBD: a feature family member, an option, or a limits profile; rides [IFACE-PUSH]). (4) Tangent, same pass: a caller-declared MAX-SETTINGS PROMISE (e.g. max subject length, max budget), stamped in the artifact and checked at entry, letting generated code use NARROWER types for positions and budget/step counters (e.g. 32-bit). Manager could not find the earlier discussion of (4) in the committed record; this row is now its home. Each narrowing is measured (size, speed) before it ships.
- [U8-PICK] STATE:not-started — utf8 literal-pick cells trail re2/rust (lit-sharp-s worst)
  filed: 2026-10-05 filer not recorded
  status (2026-11-11): PARKED, not started (ruled 2026-10-11, D160: authored and script-neutral); the twin step below is the first work
  next: the cheap two-artifact twin (`-e byte` vs `-e utf8` of one literal) — may be a pick defect
  refs: docs/dev/lanes/u8pick0_report.md; src/findings/default.rxt; decisions D83 D153 D159 D160
  utf8 literal-pick cells: pcrec leads jit but trails re2/rust x1.2-x15.7 (lit-sharp-s worst), 10 utf8 cells. FIRST STEP: the cheap two-artifact twin (`-e byte` vs `-e utf8` of one literal) — may be a pick defect. ROUND 3 rank 3a-4 (D153): kept at rank 4; remodel overlap likely refactor A (landmark pick / [TIE-ALIGN]) — confirm at its twin step.

- [WATCH-CANCEL-SHAPES] STATE:not-started — watchers mishandle three shapes: hand-cancelled cloud runs, and scratch-only lanes
  filed: 2026-11-24 manager (lane rows1124), from the day's watcher misses (journal 15:06 and 15:28 entries)
  status (2026-11-24): filed, nothing built; (a) 8 CLOUD-SHARD-RED after a hand-cancel (run 45469584369); (b) its CLOUD-DONE says RED, not CANCELLED; (c) lanewatch false QUIET (rc 10) x3 on scratch-only lanes
  trigger: the next change to queuewatch, monread or lanewatch, or a fourth recurrence of any of the three shapes
  refs: scripts/queuewatch; scripts/monread; scripts/lanewatch; (b) conclusion=cancelled; memory "watch the idle box" (grow the watchers from each miss shape); (c)'s fix might also read the scratch dir's mtimes
- [G2-PLANT-WANT] STATE:not-started — kit: a plant_want table for run_g2_win.sh so each plant asserts its REASON
  filed: 2026-11-24 kit review r94 (memfn-plantcheck), PLAN item 1; owner of the work: the kit
  status (2026-11-24): filed, nothing built; today a plant is asserted only to fail, not to fail for the reason it was written for
  trigger: the next change to the PLANTS list in memfn/tests/run_g2_win.sh
  refs: docs/dev/reviews/ r94 (memfn-plantcheck); memfn/tests/run_g2_win.sh; [SAB-ID-RANGES]
- [SAB-ID-RANGES] STATE:not-started — record every sabotage id range (main's and the kit's) where a check can see them
  filed: 2026-11-24 kit review r94 (memfn-plantcheck), PLAN item 2; manager (lane rows1124)
  status (2026-11-24): filed, nothing built; the ranges live only in worktrees/.mgr/sabotage_ids.txt (gitignored, main-only); instance: kit runner plant S1540 collided with mech S1540 (renumbered S1544)
  trigger: the next sabotage id collision, or the plant-check landing
  refs: tests/mech/sabotages (registry and the anchor check); worktrees/.mgr/sabotage_ids.txt; [G2-PLANT-WANT]; learnings.md section 3
  Goal: a collision is caught by a check, not by chance: one committed place lists each id range with its owner (main, kit), and the registry or anchor check reads it.
- [PLANT-SYNTAX-CENSUS] STATE:not-started — apply every mech sabotage row's edits to a copy and `gcc -fsyntax-only` the result
  filed: 2026-12-19 review r255 F3 (kit LC-0 code round); lane lc0notes
  status (2026-12-19): filed, nothing built; the anchor checks read SAB_BEFORE only, so LC-0's declaration change broke two AFTER texts (S687, S3064) that only a mech run would read
  trigger: fired (two misses in one unit, LC-0); admin lane
  refs: docs/dev/reviews/2026-12-19-r255-memfn-lc0.md F3; tests/mech/sabotages; prototype synall.py at /var/tmp/pcrec-claude/scratch/crit-memfn-lc0/.coord/ on the Mac (kit rows only; src/ rows need their include paths); [SAB-ID-RANGES]
  Goal: a row whose AFTER text no longer compiles is caught in seconds by a check, not by a mech run; src/ rows are main's half, the kit rows the kit's.
- [RUNNER-PLANTS-POOL] STATE:not-started — kit: a process pool for the runners' --plants modes
  filed: 2026-11-24 kit review r94 (memfn-plantcheck), PLAN item 4; owner of the work: the kit
  status (2026-11-24): filed, nothing built; the --plants modes run their plants one after another
  trigger: the next full plant sweep owed (D77)
  refs: docs/dev/reviews/ r94 (memfn-plantcheck); owner rule, memory pcrec-tests-parallel (2026-11-23: tests run in parallel)

- [UCP-LOOKBUDGET] STATE:not-started — review the lookaround DFA size budget under --ucp; large classes leave the DFA
  filed: 2026-12-08 Frank ("ucp-budget: (a) for now but we need a followup item to review for ucp. also, just like we have an escape for spans, perhaps we need one for \w and similar large classes")
  status (2026-12-08): not started. U3's one 16,384-cell budget (D206) declines 26 of 33 --ucp corpus patterns pairing a lookaround with \w/\d/\s/\b/\p (all \w ones), keeping today's artifact; wins lost, e.g. `a(?=bc)\w` lever 273 KB vs VM 930 KB (lane/u3enc).
  next: after U3's flip: cells vs bytes/time per encoding on the 33; then choose a Unicode-true cost unit, or the owner's idea: a large class LEAVES THE DFA for one character (decode, test, resume) = [CLS-TREE] (ii-b) island / [UCP] U4
  refs: [CHECKERS] U3; D206; [UCP] U4; docs/design/cls_tree_design.md §3.4; lane/u3enc u3enc_report.md
- [WIDE-CLASS-STEP] STATE:not-started — large non-ASCII classes use the character-stepped DFA; the byte DFA only at --tune=2
  filed: 2026-12-23 Frank ("I pre approve a slowdown for \p{L}. If it is slower, then have it only use the dfa form at the fastest speed dial setting"), D227
  status (2026-12-23): not started. Today, utf8: `\p{L}{2,30}@` 1.7 s, 233 KB as a VM with a DFA pre-check; behind a UCP `\b` the character-stepped form takes it at 14 ms, 23 KB.
  next: the design (lane wclassdesign) against docs/design/wide_class_arch.md, ACCEPTED 2026-12-23: the class-cost measure, thresholds by dial position from a timing (D227 add. 1), units RM-1, RM-2, S14, the front, `preferred`; its review; a build go
  refs: docs/design/wide_class_arch.md; D227; D134; D129 item 4; K200; K238; [UCP-LOOKBUDGET]; [UCP] U4; docs/design/ucp_measurements/u3_island_twin.md; docs/dev/reviews/2026-12-23-r321-dfawork-design.md
- [EMIT-COVERAGE] STATE:not-started — branch coverage of the GENERATED matchers over the corpus: which emitted branches no test takes
  filed: 2026-12-09 Frank ("Emit coverage: yes", answering emit-coverage: a one-time census of the emitted code's branch coverage across the corpus, a later lane turning uncovered branches into aimed witnesses)
  status (2026-12-09): not started. Motivated by K182: a default wrong answer sat ~3.5 months in the offset-set/run-pinned reseed while millions of generated patterns ran, because no test reached its "skip did not move, match in flight" branch (the corpus had no pattern of the shape).
  next: after U3 and the open fixes: build the corpus's generated matchers with gcov during one corpus run, list emitted branches never taken (and taken only with nothing in flight, where cheap to tell), counted per emitter site; then a lane writes aimed oracle-verified witnesses for the uncovered branches
  refs: K182; review r199 (ANS-1); docs/dev/learnings.md §3; [MECH-REACH]
- [PRIME-SPAN] STATE:not-started — DFA walks over a run of one byte class answered by a span scan (general case + census)
  filed: 2026-12-09 Frank ("Prime run: file unscheduled with a note to the kit. I'd want to have the item look for the general case and a census.")
  status (2026-12-15): SCHEDULED by the owner (prime-span-in-unit): not held; proceeds with the spans work: the kit's R-54 design covers the priming walk as a walker kind; pcrec's wiring follows it (general case + census first, as filed)
  next: (body docs/design/plan_row_bodies/PRIME-SPAN.md) the kit's R-54 design names the priming walk (`(?<!x{300})c+`) among its walker kinds; then pcrec's census of priming-walk run lengths and the wiring unit
  refs: [ENG-COMPOSE] (a span scan inside a DFA walk is an island: owner 2026-12-09); [CHECKERS] U3 step 3d; lane/u3ba report; u3slow report; [CAND-SPAN]; [SPAN-ISEL]; memfn ideas 2026-12-09
  WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine), a new witness none of the span rows named: logparse-atomic-removed large vs x18.7 (third-worst cell; jit x1.9), 583,353 instr on t-hyb-logline-16k: the hybrid prefilter DFA walks the 16 KiB line (14 instr/B) and the VM walks it again over `(.*)` (12 instr/B). Suggestion 3 second half: a prefilter DFA that reaches a pure run-to-end-of-line state should stop walking (hybrid/VM seam). Sibling logparse-atomic jit x1.97, pwd-strength-chain jit x3.3. UNSCHEDULED stays (owner); the owner is to see the witness before deciding whether it stays so. docs/dev/lanes/lossread_report.md.
  ruling: owner 2026-12-15 prime-span-in-unit: "The spirit of the hold is to avoid structural optimizations that need predicate examples. This is not that. Proceed with what is needed to complete."
- [ENG-COMPOSE] STATE:not-started — architecture note: engine composition (islands, hand-offs, fallbacks, one attempt budget)
  filed: 2026-12-08 Frank ("islands framework: agree with lean with the caveat that we'll make the decision after the research note")
  status (2026-12-10): architecture note ACCEPTED (docs/design/eng_compose_arch.md rev 3.2; reviews r210/r211/r213/r215); owner adopt-shape: confirm with amendments; optional-spend-cap and vm-guest-under-restriction ANSWERED 2026-12-10 (no; "dfa or fail" option)
  waits: [CHECKERS] U3 step 4
  next: owner rev4-or-capture (2026-12-12, "agree with lean"): NO rev 4 (rev 3.2 already takes the building blocks as requirements); the DFA-capture architecture note ([ENG-TDFA]) is next, citing rev 3.2 and re-checking only the sites it touches
  refs: [ENG-ISL]; [SIZE-ISLANDS]; [ISL-PRICE]; [PRIME-SPAN]; [FIT-RUNG-ORDER]; [ALT-ISL-HOPELESS]; [UCP-LOOKBUDGET]; [UCP] U4; docs/design/cls_tree_design.md §3.4; checkers.md GENERAL FORM
  Held until the owner's decision after the note: [UCP-LOOKBUDGET], [SIZE-ISLANDS], [ENG-ISL-S2], [ISL-PRICE], and the optional-attempt budget table.

- [ENTRY-INTERNAL-NAME] STATE:not-started — one `pcrec_entry_internal_name` accessor over the internal rows (`__find`, parts, VM `_run`)
  filed: 2026-12-09 manager (review r204 STRUCTURE-6, ruled PLAN)
  status (2026-12-09): filed; `__find` (5 spellings), compound parts `<p>__<role>_search` (3) and the VM `_run` stems are static (no PLT) and owe the twin rule nothing; today each spells its own name
  trigger: the first rename of a part or `__find`, or the first part entry with an internal caller (today refused by entries.c's `pcrec_is_part` guard); then one accessor beside `pcrec_entry_call_name`/`pcrec_entry_exported_name`
  refs: docs/dev/reviews/2026-12-09-r204-u3bc.md; src/gen/entries.c
- [REFUSE-EARLY] STATE:not-started — refusals burn the whole build first; return in microseconds
  filed: 2026-12-01 manager, from lane mincensus ([DFA-MIN-FAST] step 1; Frank 2026-11-13 "look at other long compiles as well")
  status (2026-12-01): measured, not designed: 4096-word alternation 11.4 s then refused; depth-6 count nest 1.9 s; .*a x4096 1.0 s
  next: by cost (step 2, B1+B2, landed 8abd4fb73); a tests/resource compile-time witness with the fix
  refs: docs/dev/lanes/mincensus_report.md PROPOSED ROWS; [DFA-MIN-FAST] (closed parent, plan_completed.md)
- [DFA-ATTEMPT-PLATEAU] STATE:not-started — auto's abandoned DFA attempt costs a flat ~0.28 s before the VM
  filed: 2026-12-01 manager, from lane mincensus ([DFA-MIN-FAST] step 1; Frank 2026-11-13 "look at other long compiles as well")
  status (2026-12-01): measured, not designed: witnesses a{16384}b, ((a)|ab){16384}c (0.6 s with captures)
  next: by cost (step 2, B1+B2, landed 8abd4fb73); a tests/resource compile-time witness with the fix
  refs: docs/dev/lanes/mincensus_report.md PROPOSED ROWS; [DFA-MIN-FAST] (closed parent, plan_completed.md)
- [CLASS-UTF8-FLOOR] STATE:not-started — utf8 property classes cost a 0.2 s compile floor
  filed: 2026-12-01 manager, from lane mincensus ([DFA-MIN-FAST] step 1; Frank 2026-11-13 "look at other long compiles as well")
  status (2026-12-22): re-measured (lane cpset): not the code point sets; `[^\p{L}]{2,3}` 2.64 G instructions, over half in subset construction; 1.47 G on lane/subsetwide, then flat: no function over 16%
  next: re-measure after [SUBSET-WIDE] lands; what is left there is `cc_anchored`, the required-byte facts, emission, and for `(\p{Lu}+)y` the class kit's partition (33%)
  refs: docs/dev/lanes/mincensus_report.md PROPOSED ROWS; [DFA-MIN-FAST] (closed parent, plan_completed.md)
- [REFINE-BY-PRIM] STATE:not-started — refine_by onto the shared partition primitive (min_fast.md B3)
  filed: 2026-12-01 manager, ruling on review r128
  status (2026-12-01): designed as min_fast.md B3; split off by r128's ruling: needs the dedupe of repeated sets ([^a]{0,31000} +26% without it) and the island fix
  next: B1+B2 landed 8abd4fb73, so startable: its own design check (dedupe of repeated sets; isl_na readers; a sweep that sees island machines)
  refs: docs/design/dfa_engine/min_fast.md (B3); docs/dev/reviews/2026-12-01-r128-minfast.md (COMPLEXITY-2, SOUNDNESS-1/-2, READINESS-5); [DFA-MIN-FAST] (closed parent, plan_completed.md)
- [COVER-WALK-DEPTHS] STATE:not-started — the cover walk is still quadratic on loops of two or more bytes
  filed: 2026-12-22 manager, review r282 F1 and F2 (after lane quadwalk made the one-byte-loop case linear)
  status (2026-12-22): prototypes built and measured: `(?:bc)*ac` x 1360, 2,881M instructions -> 2,514M (depths merged by union-find) and -> 2,656M (reverse edges); the 4,096-state ceiling bounds the loss; the reverse-edges half (kn_liveness) is built with [FACTS-POSMASS] on lane/posmass, the depths half remains
  next: by cost; the depths form replaces the kept/fresh pair, so it is also the simpler code
  refs: docs/dev/reviews/2026-12-22-r282-quadwalk-code.md; [COVER-WALK-QUAD]

- [VLB-WIDTH-EDGES] STATE:not-started — one `pcrec_width_edges` step for the width path's edges, spelled three times today
  filed: 2026-12-02 manager (review r146 STRUCTURE-9, ruled PLAN)
  status (2026-12-02): filed; `cg_wedges` (by the READS column), `lj_walk` and `lj_dupname` (by kind) agree because only A_BREF and A_CALL carry REFS/TARGET; the saturation shortcut's D1 rests on that agreement
  trigger: the change that adds the next kind with a REFS or TARGET row (a conditional's group test, or [BRANCH-RESET]'s row 2) builds the one step in the same change
  refs: docs/dev/reviews/2026-12-02-r146-vlbcode.md; src/opt/callgraph.c; src/parse/mod_lookaround.c; [VLOOKBEHIND] (closed parent, plan_completed.md)
- [VLB-FOLLOWED-GENERAL] STATE:not-started — `cg_loop` as the general evaluator of per-group composed facts (followed columns)
  filed: 2026-12-02 manager (review r146 STRUCTURE-4 + STRUCTURE-12, ruled PLAN; nothing to build now)
  status (2026-12-02): filed; members: `cg_eligibility`'s `exp` and `vm_memo_region_costs` (O(n^3) ready-scans), possessify arm B's FIRST memo (UNMEASURED cap PCREC_MAX_POSS_REF_DEPTH 64), the followed column for lookbehind-free patterns
  trigger: (b) the splice/cost loops ride K164's fix; (a) arm B becomes a followed column when one measured pattern hits the 64 cap (instrument F->depth); (c) the lookbehind-free followed column when a facts reader measurably loses to an unbounded backreference width (D77)
  refs: docs/dev/reviews/2026-12-02-r146-vlbcode.md; K164; src/opt/callgraph.c (cg_loop); [VLOOKBEHIND] (closed parent, plan_completed.md)
- [VLB-REFUSE-WHY] STATE:not-started — vlb_accept.py compares each `refuse:WHY` label with pcrec's sentence
  filed: 2026-12-02 manager (review r146 PINS-3, ruled PLAN, small)
  status (2026-12-02): filed; 74 of the 107 refusal cells pin only "exits 1"; all 57 sentences measured are right today; about 10 lines (a WHY -> sentence-substring table)
  next: when the next lookbehind refusal row is added or re-ordered
  refs: docs/dev/reviews/2026-12-02-r146-vlbcode.md; tests/lookaround/vlb_accept.py; [VLOOKBEHIND] (closed parent, plan_completed.md)
- [LANDWALK-CARD] STATE:not-started — the walk's measurement card in time units (lwhit, lwcall), and its wlen sweep
  filed: 2026-10-29 lane p1dsg2
  status (2026-10-29): the card script is BUILT (tests/landwalk/card_lwalk.sh, lane p1build; smoke in make test-codegen); its first --timed run is queued (p1build-timing); no set row until [MEASURE-SET] M3. Earlier lane evidence (p1dsg2_evidence/xo_fit.txt): per hit about 40 + 7 cycles per walked byte (miss), 95 + 8 (hit)
  trigger: FIRED: stage 1 landed dc6a40dfb; open: the --timed run and the set row ([MEASURE-SET] M3); r1 MEAS-3/MEAS-4/MEAS-8, S4
  refs: docs/dev/lanes/p1dsg2_report.md; docs/design/measure_sets.md; docs/spec/measures.md; [LANDWALK] (closed parent, plan_completed.md)
  pcrec card rows `lwhit` (dims wlen;arm, unit walkbytes, fitted a + b*wlen over wlen in {2,8,32} with a miss and a hit arm) and `lwcall` (the per-call fixed term on short calls, COST-4), timing only (measure_sets.md §7.4a), in measure/cards.tsv when [MEASURE-SET] M3 builds it. The rarity row reads the intercept as its per-hit constant; until a set carries it the constant is a labelled UNMEASURED default (D149).
- [LANDWALK-CENSUS] STATE:not-started — compile cost and route/NEXT split over the admitted and declined corpus
  filed: 2026-10-29 lane p1dsg2
  status (2026-10-29): not run (over 50 compiles; the box was held by queue job 622 all day)
  trigger: FIRED: stage 1 landed dc6a40dfb; run under scripts/boxlock; r1 COST-9 (C6)
  refs: docs/dev/lanes/p1dsg2_report.md; docs/dev/lanes/p1dsg2_evidence/population2.py; [LANDWALK] (closed parent, plan_completed.md)
  Per admission row: the route (RX_ENGINE), NEXT_cf (the counterfactual NEXT, rev 2; the census approximates it by P's width), the landmark the choice rule picks, and the compile-time cost of the NEXT_cf memo fill and of building the landmark machine and then declining, against the plain compile. Also counts the reach of unrolling a bounded repeat's first iteration at the cut (csv5's shape, r5 SOUND-4) before it is designed.
- [SEL-WORLD] STATE:not-started — an explicit selection WORLD passed down cand_select/cand_read, not mutated Ctx state
  filed: 2026-10-29 lane p1build (review 2026-10-29 r7 landwalk3, "Sibling of a family; general form and unlocks", PLAN)
  status (2026-10-29): filed, not designed; three members today: the NEXT_cf memo's options copy, pcrec_cand_drop_anchored_shrinks's anchored_ok toggle, the facts hook's cx.opt swap
  trigger: the next counterfactual reader (stage 2's VM walk, a second deep `under` read) or the next toggle site
  refs: docs/dev/reviews/2026-10-29-r7-landwalk3.md; docs/dev/lanes/p1build_report.md; src/gen/emit_dfa.c (pcrec_cand_lmwalk_next_cf); [LANDWALK] (closed parent, plan_completed.md)
  Reentrant and longjmp-safe, lets `under` propagate as the static walk assumes, and unifies the ladder's shrink test, the memo and the facts hook (forest-for-trees: the family's third member, so proposed, not built).
- [CLOUD-SKIP-VERDICT] STATE:not-started — SIMD rows declare the CPU feature they need (the verdict already names skipped lines)
  filed: 2026-12-21 lane rowclose, unmet [CLOUD-SUITE] requirement 1
  status (2026-12-22): first half done (lanes toolrows, toolrowsfix; r285 TOOL-6): the verdict names the skipped lines, real SKIP lines first. Open: the per-row CPU-feature declaration
  next: design which rows declare a CPU feature and in what field
  refs: tests/ci/cloud_gather.sh; docs/dev/reviews/2026-12-22-r285-toolrows-code.md; [CLOUD-SUITE] (closed parent, plan_completed.md)
- [CLOUD-PRUNE] STATE:not-started — cloud/ branches are deleted after their run, without a hand step
  filed: 2026-12-21 lane rowclose, unmet [CLOUD-SUITE] requirement 4
  status (2026-12-22): first half done (lanes toolrows, toolrowsfix; r285 TOOL-2..5): one push per 100 branches, only at the ledger's commit, only what git reports deleted is recorded. Open: the watcher call, a reused name (below); only ledger branches are pruned
  next: a run row clears an older prune row of its name; then call --prune from the watcher path (it deletes on origin unattended: owner go)
  refs: scripts/cloudrun; scripts/hooks/pre-push; docs/dev/reviews/2026-12-22-r285-toolrows-code.md; [CLOUD-SUITE] (closed parent, plan_completed.md)
  A reused name (r285 TOOL-15): the ledger's P row is keyed by branch name with no order, so a branch pushed again under a pruned name is skipped by --prune and called pruned by --list and --status. The three readers of the P rows are all in scripts/cloudrun.
- [CLOUD-SUITE-BUDGET] STATE:not-started — the cloud full suite stays within 20 runners by default, override to 40
  filed: 2026-12-21 lane rowclose, unmet [CLOUD-SUITE] requirement 10
  status (2026-12-22): lane toolrows: not built: needs a ruling on how a suite-wide budget is split over the kinds and how an override reaches the workflow (today it gets only the branch name)
  next: a suite-wide budget in the kinds table or cloudrun, with a per-run override
  refs: tests/ci/cloud_kinds.tsv; scripts/cloudrun; [CLOUD-SUITE] (closed parent, plan_completed.md)
- [CLOUD-WALL] STATE:not-started — cloud make test is ~20 min against the ~10 min casual target
  filed: 2026-12-21 lane rowclose, unmet [CLOUD-SUITE] requirement 9
  status (2026-12-21): plan says 1216 s: floor sections test-memfn-g2 1146 s and test-corpus 683 s cannot be helped by more shards
  next: split test-memfn-g2 (kit) and test-corpus into units
  refs: tests/ci/cloud_test_shards.tsv (header); tests/ci/cloud_plan.py; [CLOUD-SUITE] (closed parent, plan_completed.md)

## Boonies
- [ALT-REPEAT-FIND] STATE:not-started — recognise a bounded repeat written out as alternatives (`ab|aab|aaab` is `a{1,3}?b`)
  filed: 2026-12-21 owner, a question on K194, verbatim: "I'm hesitant to create pattern specific optimizations but isn't this a{1,x}?b ? I'm wondering if there is a general analysis"
  status (2026-12-21): not started. The equivalence RUN in python3 `re`: 157,456 cases, 0 differ (shortest first is lazy, longest first is greedy). Test corpus: 0 of 6,231 patterns hold a chain of 3 or more (a floor: literal lists only)
  trigger: a census of real patterns (mined corpora, counts only) or a user pattern that has the shape; D212 add. 1's hold applies
  refs: known_issues K194 (the memory bug, separate); docs/design/alt_normal_form.md; src/opt/altnf.c
  THE FORM (owner 2026-12-21, his proposal: work "from the end ... back towards the front incrementally, it might be more useful in general patterns as a way to simplify them"): after prefix factoring, fold bottom-up with local rules on ADJACENT branches: `T|H{1,n}?T` -> `H{0,n}?T`; `H{1,n}T|T` -> `H{0,n}T`; `H H{0,n}?` -> `H{1,n+1}?`. H and T are equal subtrees (a structural hash), no captures; nullable H NOT tested. n = 1 is the common case: `color|colour` -> `colou??r`, `http|https` -> `https??`.
  RUN 2026-12-21 (python3 `re`): each rule 551,040 cases, 0 differ, H with several ways to match included; a partial list folds too (`ab|aab|aaab|ac` -> `a(?:a{0,2}?b|c)`). The one-way-H condition belongs to PREFIX FACTORING only: factoring a many-way H by hand differs on 510 of 45,920 (`(?:ab|a)b|(?:ab|a)(?:ab|a)b` on `abab`).
  Reach, test corpus, plain literal lists: 16 patterns with an optional middle, 365 with an optional end (many are test shapes like `a|ab`). Compiled size on the VM: `color|colour` 4,245 -> 3,369 bytes, `http://|https://` 4,281 -> 3,699; the DFA unchanged. Speed not measured. K194 is not fixed by this: the list is factored first, and that is where the memory goes.
- [KIT-DENY-CLASS] STATE:not-started — class the kit's 15 caller-facing `--memfn=no-*` deny rows under D195's caller-effect rule
  filed: 2026-12-16 manager ([FLAG-DEMOTE] landing; design flag_demote_map.md 4.3, r241 F21)
  status (2026-12-16): not started; BOONIES weight. The kit (2026-12-15): ARV-10 is not in flight; when it opens it takes the lever channel, not an options row
  trigger: [ARV-10-ONE-DENY] opening, or the next `MF_OPT_DENY` row
  refs: D195 (add. 1); docs/design/flag_demote_map.md 4.3; memfn/src/options.def
- [LOOKBEHIND-RUN-COST] STATE:not-started — compile cost of a lookbehind over a counted run (r232 F22)
  filed: 2026-12-14 manager (landing u3land, from review r232 F22 / EMITTED-4, ruling 2026-12-13)
  status (2026-12-14): not started; BOONIES weight; N ~2,048-16,000 costs x3 time and x2.8-3.3 RSS per doubling (0.2 s, 133 MB) before it declines, capped, outcome is the base artifact; lower bound ~N+1 vs observed ~8N would close the band
  trigger: a caller compiles run-time patterns under a memory budget, or the lower-bound code is next touched
  refs: docs/dev/reviews/2026-12-13-r232-u3flip.md (F22); [CHECKERS]; docs/spec/tuning.md
  NOTE: lookahead mirror stops at about 0 s / <=14 MB; size-policy facts give time only, not peak RSS.

- [RESTART-REACH-MATRIX] STATE:not-started — site x (corpus block x arm) reach matrix for restart sites, from gcov of the theory site anchors
  filed: 2026-12-11 manager (land1211c, from rd27rch's report, review r219)
  status (2026-12-11): not started; BOONIES weight; floor >= 1 SENSITIVE case per admitted ADMIT row, plus a landing-aware CTRL in sweep.py (stale and 1-byte reseed)
  trigger: a new or changed ADMIT row (3d-D un-deferred), [CHECKERS] U3 step 4's flip (retires run_lever.sh; the useful arm becomes the VM twin), or the next change to pf_emit_ofs_reseed or pf_moved_reseed_of
  refs: docs/dev/lanes/rd27rch_report.md; tests/lookaround/d27_restart; [CHECKERS]
- [NODUMP-OPTION] STATE:not-started — an opt-in for pcrec builds or generated matchers to run non-dumpable (no core / crash report)
  filed: 2026-12-05 owner: "For the crash no dump, is it always on for pcrec compiler? Unscheduled item to turn it on for production build or otherwise make optional."
  status (2026-12-05): unscheduled; today the guard (tests/lib/nodump.h, prctl PR_SET_DUMPABLE 0) is TEST-ONLY: test drivers and test-built matchers; neither the pcrec compiler nor emitted product code sets it
  next: none until raised; the forces when it is: a core dump of a matcher holds subject data (privacy) vs users needing dumps to report crashes; process-wide prctl is the CALLER's choice, so likely a documented recipe or a CLI flag for pcrec itself, never a silent default
  refs: tests/lib/nodump.h; plan_completed [CRASH-MARKERS]; memory pcrec-flag-follows-caller-effect
- [SEEDED-KNEG] STATE:not-started — K < 0 handoff re-entry on SEEDED DFA machines (Theorem 4, W = 1), outside U3
  filed: 2026-12-10 manager (checkers.md 12.4 open question seeded-k-neg, ruled)
  status (2026-12-10): not started; proved sound with no fact (restart_theory.md §6); no measured need.
  next: trigger: a seeded bench or user cell that loses for want of it (D77); then a design note citing Theorem 4
  refs: [CHECKERS] U3 3d-B; docs/design/checkers/checkers_model/restart_theory.md §6; review r207
- [EN-OR-FRESH] STATE:not-started — the EN walk for machines where EN and s0-fresh differ (r202 RS-13's PLAN)
  filed: 2026-12-10 manager (r202 RS-13 PLAN; checkers.md 12.4 open question en-or-fresh-row)
  status (2026-12-10): not started; rev 2 measured 9,120 of 9,255 machines EN; 3d-B keeps s0-fresh.
  next: trigger en-or-fresh: a bench or user cell on a machine where EN holds and s0-fresh fails that loses for want of a reseed admission
  refs: [CHECKERS] U3 3d-B; restart_theory.md §5.11; review r202 RS-13; review r207 COST-7
- [LB-NEST-CAP] STATE:not-started — cap the BACK row by the walk's own reach, so sound nested-lookbehind runs are kept
  filed: 2026-11-20 manager (review 2026-11-20-r65-l3feat I speed half, WALK-1; lane l3r65 wrote the row)
  status (2026-11-20): parked; the comment is fixed (review r65 I doc half); no answer is wrong
  trigger: a corpus or bench pattern with a nested lookbehind whose guard reaches past the widest single lookbehind
  refs: docs/dev/reviews/2026-11-20-r65-l3feat.md I; src/facts/facts_derive.h `ReqWalkParams.lb_bytes`
  `lb_bytes` follows PCRE2's max_lookbehind (a max over nesting) while the walk's guard sums, so `(?<=(?<=x)a)b` (true run `xab` at -2) is declined; the design's §5.5 says why the cap exists before it moves.
- [REGEX-BOOL-OPS] STATE:not-started — `&` (intersection) and `~` (complement) as pcrec-proper regex syntax, outside any predicate program
  filed: 2026-12-01 owner via the predicate manager (P-73): "Pcrec proper could add & or even ~ but it would not be specifically part of predicate"
  status (2026-12-23): raised: D214 (the optional `bool-ops` package holds `&` and `~`), D222 (build go). Built by [CHECKERS] U7b and U7d, public with U7e; `~` outside `&~` waits for its meaning. Since 2026-12-01 open: the label-only group `(?<:x>...)` the predicate manager may route here
  next: `&` and `&~` are public ([CHECKERS] U7e); left: a `~` outside `&~`, and the label-only group
  refs: [CHECKERS] U7; D196 add. 2 (mechanism untethered from syntax); [COND-FAMILY]
- [RUN-LOWINFO-HEAD] STATE:not-started — run's head position is a low-information class tail (`\w+`) after rule (1)
  filed: 2026-11-15 manager (review 2026-11-15 r1 posts2 EMITTED-1, NOTED; filed by lane fixposts2)
  status (2026-11-15): NOTED, unmeasured (a suspected speed cost, very low); the answer is sound and the scan byte is unchanged.
  trigger: a bench cell where the pre-check's first test (the run's head position) dominates and scan hits are common
  refs: docs/dev/reviews/2026-11-15-r1-posts2.md EMITTED-1; docs/design/plan_row_bodies/RUN-POS-SET.md; [RUN-POS-SET]; D77
  Rule (1) lets a run join a variable-width class repeat's tail (`\w+`, a 63-member position) at run position 0, so the pre-check tests that low-information position first (RX_REQ_RUN `[6264][6263][6379][6162]@1` becomes `[30-3941-5a5f61-7a][6264]...@2`). A run-metric and verify-order question (`rn_better`), not a rule (1) defect.
- [LB-EXIST] STATE:not-started — lookbehind existence filter (an automaton in front of range) + unbounded lookbehind
  filed: 2026-11-05 manager (review 2026-11-05 r3 F16, filed by lane vlbrev1)
  status (2026-11-05): HELD, nothing designed beyond docs/design/vlookbehind.md §5.4: [ENG-LOOK]'s forward machine (or reverse-dfa's existence exit) as a filter row before range's finisher; with it `(?<=a+)` (err 125 in PCRE2 too)
  trigger: a real pattern needing unbounded or over-255 lookbehind, from the [UTF-RW] harvest or a user
  refs: docs/design/plan_row_bodies/POSTFACT.md 2026-11-08 (lookbehind removal by \K with an earlier scan + floor; exact for fixed-length A); docs/design/vlookbehind.md §5.4; docs/dev/reviews/2026-11-05-r3-vlookbehind.md (F16, owner question 1); [VLOOKBEHIND]; [ENG-LOOK]; [UTF-RW]; D156; D77
  Correctness needs no cap; range alone does unbounded at O(n^3) worst case. The filter makes exact capture-free bodies linear per scan and shares one machine with [ENG-LOOK] (trigger: that row opens). Oracle: libpcre2 at max_varlookbehind=65535 on the bounded twin.
- [SEAM-READER-CENSUS] STATE:not-started — every mf_* seam member has a kit reader or a listed trigger (a census, Boonies weight)
  filed: 2026-11-03 manager (kit review 2026-11-03-r5, unit 1g code round)
  status (2026-11-03): filed; nothing built.
  trigger: the next MF_SITE_ABI layout event
  refs: docs/dev/reviews/2026-11-03-r5-memfn-sp1g.md; [KN-CARRIERLESS] (a member with no carrier is the same smell)
  1g's own "the kit never reads the digest" check reached no reader until its fix; a census of members against readers would catch the general case.
- [GROWTH-DRIVER-UNIFY] STATE:not-started — one painted-thread driver and one pattern expander in the growth harness (r73 HOUSE-1/2)
  filed: 2026-11-21 manager, from review r73 (growth, code) rulings
  status (2026-11-21): the control already runs on growth_driver (r73 FIX-NOW); tests/thread/compile_stack_driver.c is a second copy of growth_driver.c still serving the width and unbuilt arms, and three expansion dialects remain (shell nest/rep/chain, Python nest() and spine())
  trigger: the next lane that touches tests/thread or tests/growth's drivers: move the width and unbuilt cases onto cells.tsv rows (the `red` ratchet carries the unbuilt flip), delete compile_stack_driver.c and the shell pattern builder, fold `post`'s escaping into printf_fmt
  refs: docs/dev/reviews/2026-11-21-r73-growth.md (HOUSE-1, HOUSE-2); tests/thread/run_compile_stack.sh; tests/growth/growth_driver.c; tests/growth/run_growth.py
- [K157-STAR-NEST-FRAMES] STATE:not-started — a legal 250-deep `*` nest compiles; its matcher gives up on a 3-byte subject (K157)
  filed: 2026-11-21 lane grow6, from growcloud's finding (the four red matrix `*` cells)
  status (2026-11-21): filed; nothing built. group.star.last.lit starts giving up (exit 3) at depth 45 on 'abc'; stamped capacity 2048 resume / 3072 trail frames, .subject_ceiling 4; libpcre2 10.46 answers; four growth cells carry K157:MATCHER
  trigger: the next change to the VM's backtracking frames (resume-stack or trail sizing, per-iteration frame need of a nested `*`, or the stamped subject ceiling); the compatibility defect is the give-up where PCRE2 answers
  refs: known_issues K157; docs/dev/lanes/grow6_report.md; tests/growth/run_growth.py (K157_CELLS); docs/spec/limits.md §8a, match_api.md §4¶3
- [VM-SAFEPOINT] STATE:not-started — A BACK-EDGE SAFEPOINT PRIMITIVE IN THE VM (the trail checkpoint's general form)
  filed: 2026-10-29 manager, from review 2026-10-29-r2 SLOT-6 (lane trailgc3)
  status (2026-10-29): BOONIES, unscheduled. The K134 trail checkpoint is its only member; tests/vm/trail_checkpoints.py would become the generic "every weighted cycle passes a safepoint" check.
  trigger: any one unlock's trigger below.
  refs: docs/dev/reviews/2026-10-29-r2-trailgc.md (standing questions); decisions D183; [LATCH-HOOK]
  Unlocks: (1) a growable caller-supplied trail grown at a safepoint (trigger: a trail give-up with frames to spare after K134); (2) cancellation or deadline polling (trigger: a user request for interruptible matching); (3) dead-frame compaction of the resume stack (trigger: a FRAMES give-up on provably dead frames); (4) work-charge placement for loops the fail label never sees (trigger: another missed-charge finding).
- [ONCE-DEADCHOICE] STATE:not-started — ACCEPT MORE `once` CALLOUT SITES BY SEALING PROVABLY DEAD CHOICES
  filed: 2026-10-26 manager; Frank: "Save your ideas in a boonies plan item to be revisited if requested"
  status (2026-10-26): BOONIES; DECLINED for now (Frank: "both of those options are not easily predictable. It's hard to program around 'maybe it will work'"); `once` stays a syntactic reading rule (INLINE-C.md ruling 2026-10-26). Nothing built.
  trigger: Frank asks for it; or user evidence that the reading rule refuses `once` sites people need, where the fix (possessive / (?>...) / (?=...)) is not acceptable.
  refs: docs/design/plan_row_bodies/INLINE-C.md (ruling 2026-10-26); src/opt/callout.c co_choice (the reading rule); docs/dev/reviews/2026-10-26-r2-ic1b-code.md EMIT-1 (sites are possessify barriers)
  Ideas: (a) DEAD CHOICES: a choice before a site is dead when no retry can change anything observable. Proofs pcrec has or nearly has: possessify's disjointness verdict (every retry fails, e.g. `a+` before `b`); a non-atomic lookaround whose body sets no capture read later (every retry reaches the site in an identical state, e.g. `(?*a+)(?C"x,once")a+c`). Accept `once` when every live choice is dead, and SEAL them (insert the atomic group) as a requirement of the site, not an optimization, so the class stays flag-independent; seal whenever the proof holds so the reported class equals behaviour. (b) Possessify may look PAST a non-consuming site (same position after it); a consume site stays a barrier. (c) The rejected runtime form: skip a re-fire when the site's observable state (position, captures) is unchanged within an attempt. Why declined: acceptance would depend on an optimizer proof the user cannot see when reading the pattern.
- [MEMFN-SKIPSWITCH] STATE:not-started — A WALK <-> WIDE-MASK SWITCH INSIDE THE DFA SKIP LOOP
  filed: 2026-10-21 manager, from the kit's notice of Frank's D169 addendum ruling ("use the walk when the subject is not known")
  status (2026-10-21): BOONIES (Frank: "adaptive methods haven't proved their worth"). Near-duplicate of the kit's adatwin (per-stretch switch -2.2%, reading cost 5-7 ns). Nothing built.
  trigger: bench or user evidence of dense-and-sparse mixed workloads where the walk leaves a measured gain on the table.
  refs: docs/dev/decisions.md D169 addendum; memfn/docs/responses.md (kit notice 2026-10-21, lane/memfn-r27 cf5909eb1); docs/design/memfn/walk_vs_v1_record.md (the closed record: what not to retry, when to re-open)
  Charter: a set-FIND site switches between the walk and a wide-mask form at run time inside pcrec's DFA skip loop, so a subject's sparse stretches get the mask's gain and its dense stretches keep the walk. Note: the kit's adatwin found a per-stretch adaptive PRODUCER does not pay; this row is the switch at pcrec's skip-loop level, a different site.
- [SPEC-1.11] STATE:not-started — THE EXTENDER'S SPEC, `docs/spec/extending.md` (name provisional)
  filed: 2026-08-29 Frank
  status (2026-08-29): not started; BOONIES TIER — LATE GAME; Frank, 2026-08-29 forty-fifth session, filed UNPLANNED "(ironic)": a doc plan item for a spec on UPGRADING pcrec
  trigger: after [DD-11] and [DD-13b]'s parsers land and the registry surfaces stop growing, or at the 1.0 release-doc pass, whichever is first.
  refs: docs/spec/extending.md; decisions D24 D76 D80 D81 D82 D84
  the recipe-per-extension-kind contract for anyone who grows the compiler AFTER 1.0 — how to add a [DD-11] replacement/definition row (predicate + core-syntax definition; the per-row checks and sabotage rows that must land with it; `--list-definitions` shows it), a registry `RegRow` (D24; the four/five registry surfaces it must appear on and the checks that prove it — PC-3, `--list-syntax`, the reject table), a feature MODULE (parser hook + lowering + tests/<module>/ + "requires module" refusal + compliance-refresh), an emitter FORM / representation object ([ENG-FORM]/D82: one object + one accessor block, its stamp, its deny/force axis row, the form-census floor, the `make test-axes` identity sweep), a STAMP (D81 naming, one derivation two readers, the ABSENCE-as-discriminator hazard), a LIMIT (limits.md's cited-and-re-measured rule, raise-only overrides per D84), an .rxt block kind ([DD-13b]'s grammar), and the ABI ritual (D76's four sites) — each recipe naming the checks that must
  move in the same change and the spec file that must gain its hunk (D80). It is a SPEC (contract) tier document per D80, not a guide: it says what an upgrade MUST do to be accepted, and points at the design notes for why. WHY LATE: every recipe is a restatement of a mechanism that is still moving ([DD-11]'s table, [DD-13b]'s grammar, the abi resetting to 1 at 1.0); written earlier it drifts with each lane (learnings §3's "one derivation" applies to prose too — the recipes should be written against the STABLE surfaces and, where a surface is listable, say "run `--list-X`" instead of restating the table). Trigger: after [DD-11] and [DD-13b]'s parsers land and the registry surfaces stop growing, or at the 1.0 release-doc pass, whichever is first. Starts only on Frank's word.
- [ENTRY-STEP] STATE:not-started — one shared entry step for a caller's position: head, offset-0 rule, range test
  filed: 2027-01-01 manager (review r452 F6, filed by lane k290fix)
  status (2027-01-01): not started; BOONIES weight. Nothing built; no answer is wrong today.
  trigger: the next new search body that takes a caller's position.
  refs: docs/dev/reviews/2027-01-01-r452-gstart-range.md (F6); known_issues K290
  one range line, nine separate literals (emit_dfa.c, emit_compound.c, emit_vm.c, plus variants); a shared step makes "the position is inside the subject" true at every entry before anything reads it.
- [SL-COMPILE-TIME] STATE:not-started — START-LANDING SL1 walks cost compile time on very wide start frontiers
  filed: 2026-10-11 filer not recorded
  status (2026-10-11): not started; BOONIES; FILED 2026-10-11, session 107, from bench O-97 ask 2
  trigger: a consumer for whom pcrec compile time matters, or a pattern where the walk dominates.
  refs: decisions D45
  [START-LANDING] SL1's `land_char`/`width` walks cost compile time on a very wide start frontier: bench emit-c x2.53 on wild-datetime-datefinder-alternation (173 -> 437 ms). Manager paired compile on the dev box (loaded box, 3 interleaved pairs, pattern text from the bench's members.tsv): default 222-224 ms vs `-fno-start-landing -fno-start-width` 124-126 ms, both on the SIZE-REFUSAL path (589,053 B > 500,000 at default flags) — so the walks also run for a compile that is then refused. Far under D45; gcc phase unchanged. TRIGGER: a consumer for whom pcrec compile time matters, or a pattern where the walk dominates. Cheap ideas when triggered: run the analysis after the size checks; memoize `land_char` per closure.
- [FINDALL-REENTRY] STATE:not-started — find-all calls re-read the previous call's lookahead
  filed: 2026-10-09 filer not recorded
  status (2026-10-09): not started; BOONIES; FILED 2026-10-09 from walk_survey.md §7 F4, its class "K5m"
  trigger: a bench find-all cell where re-entry is a measured share.
  each find-all call re-reads the previous call's lookahead, and bounded patterns step past a final state: wide (213 bench patterns) but ~1 byte per call; est ≤21.7 ms upper. Related: [FINDALL-NEXT]'s iterator is where a carried state would live. Trigger: a bench find-all cell where re-entry is a measured share.
- [FINDINGS-S1-REVISIT] STATE:not-started — re-examine the first findings resolution stop
  filed: 2026-09-25 Frank
  status (2026-09-25): not started; BOONIES TIER — UNSCHEDULED; Frank 2026-09-25, D123 addendum 8 item 3
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: decisions D123
  RE-EXAMINE the first resolution stop (today: the compiling .rxt file itself only; bundles elsewhere via -I then the embedded store). TRIGGERS to revisit: (a) the compiler gains a real `include` splice for patterns (then bundles should ride it, not a parallel walk); (b) users report keeping bundles beside pattern libraries pulled by `lib` and -I placement proves awkward; (c) [LIB]'s store lands and shares the <name> namespace. Options on file: own file only / the `lib` closure / an include splice (requirements.md §2.3, the fcrit-model panel finding 3).
- [FINDINGS-SELINC] STATE:not-started — SELECTIVE INCLUDE and MULTIPLE INCLUDES, notes kept here
  filed: 2026-09-25 Frank
  status (2026-09-25): not started; BOONIES TIER — UNSCHEDULED; Frank 2026-09-25, D123 addendum 8 item 4 + D123 item 3
  trigger: a real user bundle that needs two sources for disjoint kinds.
  refs: decisions D123
  today one `include` per bundle (linear chain). Later: `include <bundle> kinds=<list>` (take only named kinds; e.g. json's byte table while its run table falls to the default); multiple includes allowed ONLY when every line names its kinds, so disjointness is visible at the include lines and checkable without opening the files (Frank: "would you know what was being included at the point of include line"). Scope question on file: does a kinds filter apply to one link or the whole onward chain (fcrit-model finding 9). Trigger: a real user bundle that needs two sources for disjoint kinds.
- [V-A] STATE:not-started — PCRE2 compatibility layer (native API and a POSIX regex.h shim)
  filed: 2026-08-12 Frank
  status (2026-08-12): not started
  next: starts only on Frank's word; no row-specific trigger recorded
  PCRE2 compatibility layer: a drop-in surface for callers who already speak PCRE2, so adopting pcrec does not mean rewriting call sites. Interacts with DD-3 (generated-API versioning) — a compat layer is a second consumer of the generated contract. TWO surfaces (Frank, 2026-08-12): the PCRE2-native API, and a POSIX `regex.h` shim (regcomp/regexec/regfree, à la pcre2posix) — a smaller surface with wider adoption reach, since decades of C code speaks regex.h and never touched PCRE2
- [V-B] STATE:not-started — usage libraries for other languages
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-13): not started
  next: starts only on Frank's word; no row-specific trigger recorded
  bindings over the generated C. Note the generated code already has no runtime dependency on pcrec, which is what makes this cheap; keep it that way
- [V-C] STATE:not-started — a grep CLI built on pcrec
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-13): not started
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: decisions D18
  the natural end-user demonstration that the speed mandate (D18) actually shows up in a real tool
- [V-D] STATE:not-started — translators from other regex syntaxes into the base tier
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-19): not started; CROSS-NOTE 2026-08-19: [DD-11]'s definitions architecture makes this row cheaper than its design note assumed — a flavour = front end + BINDING LIBRARY over the reduced core; but read DD-11 note (h)'s honest limit: POSIX leftmost-LONGEST is core preference semantics, not a binding
  next: starts only on Frank's word; no row-specific trigger recorded
  grep/egrep (BRE/ERE), python `re`, and PCRE2-flavour differences. Pairs with V-C (a grep CLI needs BRE/ERE) and with V-A. Design note: these are FRONT-END modules that lower into the existing AST, exactly the shape APPROACH §3's parser extension points already anticipate — no engine work, which is what makes the direction affordable
- [LIB] STATE:not-started — subpattern libraries
  filed: 2026-08-24 Frank
  status (2026-08-24): not started
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: decisions D27; [COND-FAMILY] row body ("IMPORT", 2026-11-13: import(name) as the predicate-language alias; [LIB] delivers the standard library)
  (RULED 2026-08-28, Frank: "depends on rxt format" — the row BLOCKED on [DD-13b], the .rxt format half — [DD-13b] COMPLETED 2026-08-29 (archived), so that blocker is GONE (struck 2026-10-12, Frank's ruling session 111: keep the row, in Boonies); the spine question has still not been asked.
  Frank, 2026-08-24, thirty-ninth session; PLANNED — its place relative to the spine is NOT ruled (Frank ~22:0x: "planned but I don't know that I'd put them on the spine"); to be discussed at [DD-14]'s close): (1) the .rxt format grows so a file can carry MULTIPLE patterns that reference each other through SUBROUTINE CALLS (definitions + patterns in one file, the way [DD-14] is being built); (2) the same mechanism user-facing — a user INCLUDES a library of named subpatterns and calls them from a pattern by name; (3) pcrec SHIPS a LIBRARY STORE of tested subpatterns (email address, IP address, quoted string, HTML pieces, …).
  Relations: [DD-11] (scope-resolved definitions whose values are inserted — this row is that architecture's user-facing form; a library is a definitions scope), [V-E] (multi-pattern compilation units — the unit boundary), [DD-14.G] (splice + dead-capture elision is what makes a library subpattern cost NOTHING: the artifact byte-identical to the hand-inlined pattern — the email specimen's bar), [DD-14.F] (the DEFINE row is the in-pattern spelling of a definition).
  Design points to settle at charter: NAME RESOLUTION (pattern's own groups first, then included libraries in order; collisions refused by name; PCRE2 has no include, so this is pcrec's compile-time namespace — the oracle sees the EXPANDED pattern, which makes the harness's expansion the SPLICE-vs-LINKAGE `A == B` control by construction); the .rxt directives (`define name <pattern>` / `lib <file>` per file or block; the harness expands for libpcre2 and passes the library to pcrec); the API surface (`pcrec_options` gains a definitions input; CLI `--lib FILE`; versioning per [DD-3]); the STORE's discipline (each entry oracle-verified, a D27-blinded author writes its corpus, pcrec-bench carries it as a benchmark row; the RFC 5322 email specimen is entry #1). Depends on [DD-14] closing (G in particular).
  Not started unprompted; the charter conversation opens at [DD-14]'s close with the post-spine direction note (journal 2026-08-24).
- [V-E] STATE:not-started — MULTI-PATTERN COMPILATION UNITS and the DESIGN INPUT (Frank, 2026-08-26, recorded, NOT chartered)
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-10-09): design pass paired with [RXINFO-REMODEL] — Frank wants rx_info sectioned into sub-structs AND the searchable array; D88 2026-08-29: ONE artifact per emitted file, always — an emission set is a DIRECTORY of per-artifact files + a manifest header, composition is LINKING; no multi-pattern TU…
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: docs/design/plan_row_bodies/V-E.md; decisions D39 D77 D88 D165
  D165 (2026-10-13): the find-all iterator's `next` joins item (1)'s `rx_entries` as a prefix-independent entry; `rx_iter` is one fixed unprefixed type for that reason.
  make `struct rx_info` the IDENTITY of a pattern in a multi-pattern unit, not the symbol prefix — (1) a nested struct of ENTRY-POINT function pointers in rx_info, (2) the user-facing NAME + pattern source in rx_info so the emitter derives unique C symbols, (3) one unit-level `const struct rx_info *const <unit>_patterns[]` + count, sorted by name, an OPTIONAL emit; consequence: an abi bump; first consumer: pcrec-bench's shim at its first multi-pattern sub-bench (D77 trigger for the runtime surface). Plus the CROSS-PATTERN FINDER (Frank, 2026-08-12, boonies tier by his word, built with a customer): N named regexes into ONE emitted file with shared data deduplicated by content; the name-collision policy is resolved by D39's caller-supplied LABELED REFERENCES per insertion; the manifest FILE FORMAT is owned by [DD-13].
  Siblings: [XART-TABLES] (overlaps R-VE-3), [ART-MGR] (its S1 is this row's item (1)), [EMIT-ENTRIES]. FULL TEXT (long-form charter and history, moved 2026-10-12): docs/design/plan_row_bodies/V-E.md.
- [ART-MGR] STATE:not-started — THE ARTIFACT MANAGER
  filed: 2026-09-30 Frank
  status (2026-09-30): not started; CHARTERED as DESIGN-ONLY by Frank 2026-09-30, eighty-seventh session: aspirational new functionality, "nothing concrete yet, a direction document to refine over time"…
  trigger: a measured level gain on ubuntubudu (isa_evaluation.md §3.3 L-2/L-1).
  refs: docs/design/kit_notes/artifact_manager.md; docs/design/memfn/isa_evaluation.md; decisions D19 D77; known_issues K79 K80
  organizing MANY pattern artifacts in one program. Frank's items: (1) STATIC — an array of rx_info plus helper scripts, rx_info carrying function links to every user entry; (2) DYNAMIC — load .so files as needed; (3) compile-on-demand, a quasi-JIT; (4) unload; (5) a dynamic file cache; (6) a new runtime library + pcrec changes + a CLI consumer (a `pcrecgrep`?); (7) finder tools, static and dynamic.
  DESIGN DOC: docs/design/kit_notes/artifact_manager.md (lane artmgr) — requirements R1-R8 traced to those items, the layering (L0/L1 generated and dependency-free = [V-E]'s rx_info entry-pointer struct and sorted catalog; L2 a SEPARATE hosted loader library that artifacts never reference; L3 pcrec changes incl. a pcrec-published cache key; L4 CLI; L5 finders), hazards (K80 is L1's prerequisite; K79 blocks a canonical cache prefix; RTLD_GLOBAL default on macOS; D19 — the loader is the first mutable-state component; unload by refcounted handles; the cache dir executes code, and compile-on-demand makes the emitter's pattern escaping an injection boundary; freestanding bounds L0/L1), stages S1-S7 each with its D77 trigger, and nine open questions with recommendations (§9).
  FIRST STEP = S1, [V-E] item (1) (a counted `const struct rx_entries *` of the five prefix-independent entries, plus `prefix` and `version`, appended to rx_info as one abi event), gated on [V-E]'s own trigger (the bench shim's first multi-pattern sub-bench, or retiring dispatch_gen.sh's switch). Cross-references: [V-E] builds L0/L1 and stays the row that does ([ART-MGR] adds L2-L5 on top, never re-charters it); [EMIT-SET] (the surface's optional emission); [MULTI-PAT] (a fused pattern set is ONE catalog member); [LIB] (the word 'library' stays its); [FREESTANDING]; [PFX-1]; [DD-3] (the loader's abi forward-compat policy). Terms ruled provisional in the doc: CATALOG / LOADER / CACHE (not set/unit/registry/store). Not started unprompted; nothing is built before its stage's trigger.
  ISA SELECTION CROSS-NOTE (2026-10-04, [MEMFN] R1c, docs/design/memfn/isa_evaluation.md §5): the L1 catalog (S2) and L2 loader (S3/S4) are the recommended place to pick among per-ISA VARIANTS of one request (Frank's "(d) multi-artifact selection"): pcrec emits N declared-ISA artifacts (psABI v1/v3/v4, v1 mandatory), each stamped in rx_info; L1 = a composer-emitted variant group + a pure first-match `<catalog>_pick(group, level)` + a baseline `<catalog>_cpu_level()`, the CALLER holding the result (L1 is const); L2 picks before dlopen. Hazard: static-catalog variants must NOT carry GNU_PROPERTY_X86_ISA_1_NEEDED (OR-merged across the link). Depends on S1 (rx_entries) and [MEMFN]'s A3 stamp; K79/K80 discharged. D77 trigger: a measured level gain on ubuntubudu (isa_evaluation.md §3.3 L-2/L-1). Questions Q7-Q11 open to Frank.
- [V-F] STATE:not-started — the source-scan transformer
  filed: 2026-08-12 Frank
  status (2026-08-12): not started
  next: starts only on Frank's word; no row-specific trigger recorded
  (Frank, 2026-08-12, same discussion, same tier): scan a C program's sources for regex markers — `auto regex = rx/abc|def/` shaped — and rewrite them to references into a pcrec-compiled companion unit ([V-E]'s output format is the natural target). re2c/lex-shaped build tool. The dogfooding constraint IS the design constraint (Frank: the scanner uses a regex we compiled): the marker grammar must be REGULAR and unambiguous amid C strings/comments — chosen to be findable by the tool being sold, which makes the scanner both the demo and the spec. Do not start without a marker-grammar design note answering: escaping inside `rx/.../`, flags syntax, occurrences inside string literals and comments (skip or honor, and how a regular scanner distinguishes them)
- [V-G] STATE:not-started — user-facing regex testing
  filed: 2026-08-13 Frank
  status (2026-08-13): not started
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: docs/testing.md; docs/spec/
  (Frank, 2026-08-13, positioning discussion; boonies tier): expose the project's own dev testing machinery to a developer wishing to test THEIR regexes — the .rxt corpus format, the harness runner, and (where installed) the python-re / libpcre2 oracle differentials, as a `pcrec test`-shaped surface: write cases for your pattern, run them against your compiled matcher, optionally cross-check against the oracles. The machinery exists and is battle-proven (docs/testing.md); the work is packaging, scope (which harness features are user-grade vs dev-only), and docs — a docs/spec/ candidate when built. Nobody in the niche ships a regex TESTING story; this makes the verification story a user capability, not just an internal discipline.
  AMENDED 2026-08-13 (Frank, composition discussion): rides [V-E]'s named definitions — every named part of a manifest is independently compilable, so subpart testing is the .rxt harness pointed at each definition, per-part expectations in the same file; complex regexes become testable in steps, bottom-up
- [V-H] STATE:not-started — debug / trace emission modes
  filed: 2026-08-13 Frank
  status (2026-08-13): not started
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: docs/spec/; decisions D18 D106
  (Frank, 2026-08-13, same discussion; boonies tier): generation-time variants that aid understanding and debugging a matcher — a TRACING build (emitted matcher logs state transitions, positions, prefilter/skip entry/exit; a SEPARATE emitted variant per D18, zero cost in the normal emission — never a runtime flag in the hot loop), a VERBOSE compile mode narrating compilation decisions (prefilter chosen, skip states, trie factoring, caps hit), and the compile-time introspection [DD-8] owed (`--emit-ir` SHIPPED, DD-8 closed 2026-09-28, D106; `--trace` SHIPPED, [M4.5c]; `--emit-dot` belongs to [EMIT-DOT]; this row is what remains: the verbose-compile mode and the trace enrichment below). Pairs with [V-G]: a failing user test plus a traced matcher is a debugging story no regex library offers.
  TRACE ENRICHMENT NOTE (Frank, 2026-08-21, thirty-fifth session — details/design TBD, stays boonies): revisit what --trace's emitted instrumentation SAYS — today it narrates engine mechanics (push/pop frames, state transitions); Frank wants it to also point at the position IN THE PATTERN being worked on (which construct — the `\n`, the quantifier — the engine is currently matching against, i.e. a pattern-offset/construct reference on trace events) and generally describe MORE than frame traffic. The emitter knows the pattern offset per emitted site at generation time, so this is plumbing generation-time knowledge into the trace strings — same family as the [M6-READ] legends (emitter-owned data rendered for a reader), which is the natural design starting point. If an enriched trace mode ever emits TABULAR output it adopts docs/spec/ table_contract.md at birth
- [V-I] STATE:not-started — named-results copy helper
  filed: 2026-08-18 Frank
  status (2026-08-18): not started
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: decisions D38 D61
  (Frank, 2026-08-18, thirty-third session; LOW PRIORITY, boonies tier; details and design TBD): an emitted per-pattern helper that takes a search's results — in particular a captures-delivering search, most particularly one with NAMED groups — and copies them into a STATIC STRUCTURE keyed by the group names (the natural shape: an emitted `struct <prefix>_groups` with one span member per named group, plus a copier from the caps array).
  Generation-time is what makes it cheap: pcrec knows every name at emit time, and [M6.3]'s name grammar ([A-Za-z_][A-Za-z0-9_]{0,127}) makes every group name a lexically valid C identifier ALMOST for free — the TBD wrinkles already visible: C KEYWORDS are valid group names but invalid member names (`(?<int>...)`, `(?<return>...)` need a mangling rule), and D61's caps-layout promise plus rx_group_entry.slot are the substrate the copier reads through (slot-aware from birth, so a future ref-bearing row costs nothing). Interacts with [V-B] (bindings would love the same struct) and the D38 naming rules. NOT QUEUED — parks behind the general work per the boonies discipline
- [FREESTANDING] STATE:not-started — the libc-free emission profile
  filed: 2026-08-28 Frank
  status (2026-08-28): not started; BOONIES TIER — Frank, 2026-08-28: "I think memchr requires glibc. If so, there should be a switch for a no glibc build which in our world is a simple scalar replacement on one of the forms for prefilter. File for boonies"
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: decisions D77 D82
  FACT CHECK first: `memchr` is ISO C (`<string.h>`), so every HOSTED libc has it (glibc, musl, newlib…); the target this row serves is a FREESTANDING build (`-ffreestanding`, no libc at all — kernels, bootloaders, bare-metal firmware, the "freestanding/embedded build profile" [M7.0] already names).
  SHAPE: one emitter switch (`--freestanding`, a generation axis with its stamp, [CHK-2]'s five things) under which the artifact calls NOTHING from libc: the candidate-scan forms that call `memchr` (the k=0 memchr form and [OPT-K]'s offset-set scan at k*) get a scalar byte loop in the same [ENG-FORM] slot — a SELECTION, not a special case — and the D82 bar applies (the scalar loop is a different representation object, measured, not a `#ifdef` inside the memchr one); every other libc reach in the emitted text is censused and replaced or refused: the emitter string literals today carry `memchr` (20 sites), `memset` (18), `memcpy` (16), `strlen` (18), `memcmp` (2), `malloc`/`free` (10/30 — the default frame/trail storage of the un-suffixed VM entries; under freestanding only the `_in` entries with a caller-provided buffer exist, and the un-suffixed ones are refused or emitted as thin `_in` wrappers over a static region, ruled at design time), and `--emit-main`'s driver (stdio) is simply
  unavailable. MEASURED on filing (the fuzz witness, a VM artifact with prefilter "none", split form): its .c + .h reach NO libc symbol at all and include only `<stddef.h>`/`<stdint.h>` — so a prefilter-less VM artifact is ALREADY freestanding-clean, and the switch's real scope is the DFA/hybrid artifacts' `memchr` scans plus whatever the un-suffixed entries' default storage and the driver pull in. The census of which sites reach a NON-main artifact (vs only the driver) is the row's first step; gcc's own `-ffreestanding` build of the corpus artifacts under the switch is the gate (a link with `-nostdlib` and a stub `_start`, or at least `-ffreestanding -fno-builtin` compile + `nm` showing no undefined libc symbols).
  Related: [DD-5] (`--std-c` portable emitter fallback — the same family of "emit for a smaller world" switches; the two should share their axis plumbing), [M7.0], [DD-14.FB] (the `_in` entries are the freestanding calling convention already). Not before the spine (queue discipline); no measured need yet (D77) — recorded so it is not re-derived. ABSORBED [DD-5] (was STATE:not-started; merged 2026-10-12, plclean [PLAN-LINT] step 2): — --std-c portable emitter fallback (switch-based) (R1 R-5)
- [BENCH-CEIL] STATE:not-started — the expert-C ceiling arm
  filed: 2026-08-18 Frank
  status (2026-08-18): not started
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: docs/dev/optloop/cycle1_analysis.md; decisions D52
  (Frank, 2026-08-18, thirtieth session: "for a set of (dfa?) patterns, i'd like to directly write performant C code to implement them and consider them one engine to compare against... ideally we should be able to match the performance but realistically i'm hoping we can get close or at least understand how far off we are"). For a chosen set of bench patterns, HAND-WRITTEN performant C matchers ride the bench as their own engine arm.
  WHY THIS ARM IS SPECIAL: unlike pcre2-interp/jit (different execution architectures), hand C shares pcrec's exact execution model — same compiler, same flags, same box — so the pcrec-vs-hand gap DECOMPOSES into attributable generator overheads (table dispatch vs specialized control flow, per-byte machinery vs wide compares/memcmp, prefilter choices), and the per-case gap table is the OPT waves' most direct worklist ("hand code does X, the emitter does Y" — the [OPT-A] literal-run and spelling-menu leads of 2026-08-18 are exactly the first two entries this arm would have generated).
  Rules recorded at filing: (1) v1 scope is DFA-TIER patterns (hand-writing a correct backtracking/ capture matcher is a different order of difficulty; VM-tier cases optional later, and a hand VM case would first need its semantics pinned against the spec); (2) hand code must be OBSERVABLY span-identical on the case's subjects — compare.sh's cross-engine agreement check already enforces this per case (INVALID, not timed, on mismatch), which is the correctness bar; (3) any technique a C programmer would write is allowed — that is the point of a ceiling — but each case documents its technique so gaps stay attributable; (4) same harness, same pinned-run discipline, floors optional (the arm is an INSTRUMENT like the prioritizer, not a gate — hand code regressing means nothing about pcrec).
  SCHEDULING (Frank's stated timing): after the main spine, with the benchmarking/perf-iteration phase — alongside [BENCH-1]'s build-out and feeding the OPT waves; a THIN early slice over today's a-m cases is cheap if wanted sooner. Authorship is expert-lane work (opus tier) or Frank's own hand; cross-links: [BENCH-1] (home instrument), [OPT-A]/[OPT-SIMD] (gap consumers), [ENG-PGO] (hand code embodies workload knowledge = what PGO should recover mechanically), D52's pcrec-bench (a hand-C testee triple is also natural THERE later; the in-repo arm is the fast-iteration instrument). (gate re-pointed 2026-09-22: [BENCH-1] folded into [OPTLOOP]; the home-instrument role is now the bench repo directly plus an [OPTLOOP] cycle's analysis, e.g. [OPTLOOP.1.analysis], docs/dev/optloop/cycle1_analysis.md)
- [EMIT-ALIGN] STATE:not-started — code alignment in the emitted artifact
  filed: 2026-09-28 Frank
  status (2026-09-28): not started; FILED 2026-09-28 by Frank, boonies: "add it as a boonies item. Test it when 'all' our optimizations are in" NOT TRIGGERED by O-68's bimodality — bench O-69 @ pcrec-bench e6dfbf6, answering I-116: the per-process split is the CPU FREQUENCY GOVERNOR at launch, not layout.…
  trigger: LAST, beside [OPT-SIMD] — when the algorithmic optimization queue is in (Frank: "when 'all' our optimizations are in"), so it is measured on the final code, not tuned against layouts that will move.
  refs: docs/dev/optloop/b108_reading.md; decisions D122 D137; known_issues K24
  ORIGIN: the [B108] placement twin (pcrec-bench O-67, docs/dev/optloop/b108_reading.md addenda) — under `-falign-functions=64 -falign-loops=64` S2a's named-population misses fell inside the null band (aws thr 1.036→1.014, lp-removed thr 1.117→1.029), i.e. the misses were PLACEMENT. That clears S2a; it does NOT show alignment makes anything faster in absolute terms (the twin compared arms, not aligned-vs-unaligned). QUESTION: does emitting alignment for the hot sites win broadly, beyond the null band, at what size cost?
  SPELLINGS on file: functions — `__attribute__((aligned(N)))` on the emitted entry/body functions (gcc+clang, survives into the user's link; the clean half); loops — no clean per-loop spelling: `-falign-loops` is a caller CFLAGS we do not own (K24's lesson: fixes go in the emitted text), `#pragma GCC optimize`/`__attribute__((optimize(...)))` is documented not-for-production (can reset other flags; clang ignores it), inline-asm `.p2align` at loop heads is fragile beside computed goto. SHAPE if it pays: an emission-wide form row with its own deny flag (D122 addendum 2), an abi event, measured over the WHOLE bench and both ISAs (x86 + aarch64), size priced on the dial (up to N-1 pad bytes per aligned site) — never a per-pattern or per-cell tweak (placement is a lottery that moves with every unrelated change).
  TRIGGER: LAST, beside [OPT-SIMD] — when the algorithmic optimization queue is in (Frank: "when 'all' our optimizations are in"), so it is measured on the final code, not tuned against layouts that will move. FIRST STEP then: absolute aligned-vs-unaligned per arm across capability (a bench reading; the O-67 builds are the precedent).
- [ENC-MODEL] STATE:not-started — THE FULL ENCODING MODEL
  filed: 2026-09-06 Frank
  status (2026-09-06): not started; CHARTERED unscheduled by Frank 2026-09-06, fifty-sixth session, boonies — "formalize encoding ascii as an encoding ... byte encodings would be translation tables"
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: src/gen/enc/; decisions D58 D77
  pattern encoding vs subject encoding separated, on the architecture that already exists. (1) THE PATTERN SEMANTIC SPACE IS UNICODE, canonically utf8 source — this is DD-12(1) as ruled (one parser, no encoding in the grammar, CharSet code-point intervals, encoding is a LOWERING instance), restated as the model's spine; [UTF-PAT] (raw utf8 pattern text contract) is its existing near-term half. (2) NON-UTF PATTERN SOURCES are a PRE-COMPILE CONVERSION WRAPPER (source-encoding -> utf8 before the parser), never a parser axis — Frank: "Best handled perhaps pre-compile ... it takes out this whole complication to a wrapper". Named risk to design against: misconverting rx OPERATORS — acute for multi-byte source sets whose trail bytes collide with ASCII metacharacters (Shift-JIS class) and for EBCDIC; single-byte sets are near-trivial.
  (3) SUBJECT ENCODINGS are TRANSLATION-TABLE BACKENDS on the D58 seam: a single-byte encoding = a 256-entry byte->code-point table (standard mappings exist for ISO-8859-x/Windows-125x/etc.); the lowering intersects the pattern's code-point intervals through the table's image to byte sets; src/gen/enc/'s third-encoding recipe is the landing shape. ASCII FORMALIZED as the first such table encoding (identity on 0x00-0x7F, 0x80+ ill-formed per the encoding's own rules — which also gives \d/\w/POSIX classes their per-encoding statement Frank asked for). (4) THE OPEN RULING, recorded not decided: what \x{hex}/octal DENOTE under a table encoding — a Unicode code point (mapped through the table, refusing points outside its image) or a subject-encoding unit; the split is visible exactly where byte != code point (Windows-1252 0x80 = U+20AC).
  Frank leans subject-encoding for the byte-valued spellings; the stage-2 per-encoding range-check precedent (byte caps at 0xFF) is the nearest ruled neighbour. D77: no build before a consumer; the row opens on Frank's word, likely after M5.0 completes and [UTF-PAT] lands.
- [FOLD-BASE] STATE:not-started — DIACRITIC/BASE-CHARACTER FOLDING, the caseless architecture's second customer
  filed: 2026-09-06 Frank
  status (2026-09-06): not started; CHARTERED unscheduled by Frank 2026-09-06, fifty-sixth session, boonies, from reading encoding tables: "a flag analogous to i that folds those characters together for matching"
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: decisions D18 D23
  Two strengths, named apart: CANONICAL EQUIVALENCE (precomposed e-acute == e + U+0301 — one abstract character, two encodings; ICU/Java CANON_EQ is the precedent, Java's notoriously slow at match time) and FOLD-TO-BASE (e-acute == e-grave == e — accent-insensitive, collation primary strength; what Frank asked for; subsumes the first). PCRE2 has NEITHER — a beyond-PCRE2 capability in [M4-SUBST]'s mold, pcrec's own flagged namespace per SR-10. THE MECHANISM IS D23's, WIDENED: caseless folds at class CONSTRUCTION and emits a fold-blind automaton; base-fold is the same move over UCD canonical-decomposition data (vendored at M5.0 stage 3 regardless) — a literal widens to its base-variant set.
  The wrinkle that keeps it honest: COMBINING SEQUENCES (NFD subjects spell e-acute as TWO code points), so under the flag each literal lowers to [base-variants] followed by mark absorption (\p{M}*-shaped) — still regular, still compiled, which is the AOT wedge: the whole equivalence closure lands in the tables at compile time where runtime engines pay per-match normalization or CANON_EQ blowup. \p relation stated so nobody re-derives it: \p{M} gives the VOCABULARY (talk about marks), never the EQUIVALENCE — this flag is new capability.
  Caveats for the design round: locale sensitivity at the edges (Swedish aa-ring/o-umlaut are distinct LETTERS; Turkish dotless-i) — first form scopes to locale-agnostic UCD decomposition with the caveat stated, never collation tables; and the flag interacts with `i` (case fold and base fold compose — the combined closure is one constructor pass, not two mechanisms, per the general-mechanisms rule).
  MECHANISM OPTION, NOT A RULING (Frank proposed it same day and downgraded it same day — "Downgrade my alternations as an option not a ruling"; the design round weighs it against the direct constructor-widening shape): the fold DESUGARS each literal to the ALTERNATION of its variants — the fully general form, expressing multi-code-point variants no class can hold — and [OPT-ALTCLS] (already in the tree, running right after parse, whose stage 1 is exactly single-char-run -> class merging) recovers the efficient class form where recoverable. Zero new engine machinery; the feature is a constructor desugar plus the existing optimizer. The unbounded-mark-stacking nuance rides as one desugared branch of shape base-then-mark-absorption beside the enumerated variants — still alternation, still altcls-visible for its class parts.
  DEPENDS on stage 3's UCD vendoring + stage 4's fold-closure machinery (this is DD-1's constructor one axis over); D18 earn-its-axis; opens on Frank's word after M5.0 completes.
- [MULTI-PAT] STATE:not-started — COMPILE A PATTERN SET INTO ONE SCANNER ARTIFACT, the Hyperscan concept on pcrec's own DFA
  filed: 2026-09-06 Frank
  status (2026-09-06): not started; CHARTERED unscheduled by Frank 2026-09-06, fifty-sixth session, from the Hyperscan discussion: "note it as an unscheduled row and put it in the boonies"
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: decisions D3 D77
  A plain alternation of N search patterns already yields the union machine (the same construction Hyperscan starts from) but NOT its results — three semantic gaps, recorded so the row starts honest: (1) PATTERN IDENTITY — an alternation reports "a match", not which branch; the subset construction already knows (a state's accept derives from which branches' accept states are in the set) and pcrec's priority-DFA machinery exists precisely to ERASE that (D3 accept-pruning picks the preferred branch), so the extension is multi-accept TAGGING, a reporting discipline on the existing machine; (2) ALL MATCHES vs leftmost-first non-overlapping — Hyperscan reports every pattern's every match end, overlapping included; PCRE find-all resolves by priority and resumes past the match (foo|foobar on "foobar" reports foo and never foobar) — the all-ends walk is CHEAPER than today's (no reverse pass, no priority resolution; the SOM-is-expensive mirror of [OPT-2]'s reverse-pass finding), so the shape is
  a new all-ends reporting ENTRY beside search, never a change to search's semantics; (3) STREAMING — save/restore automaton state across buffer boundaries, a property a pure DFA has and today's one-shot artifacts do not expose. Scope: DFA-compilable subset only (faithful to Hyperscan's own restriction); pattern-set INPUT rides the .rxt/definitions machinery that exists; scale caveat stated up front — union determinization is where blowup lives and where Intel's real effort went (literal prefilter decomposition, Teddy/FDR); pcrec's subset-elems/state caps refuse large unions HONESTLY, so the first instantiation is tens of patterns, not Snort-scale.
  D77: no build before a measured need — a named consumer wanting "scan for any of these N patterns with IDs" is the trigger; the design pass then decides tagging layout, the entry's contract (end offsets only vs paid SOM), and whether streaming is in or out of the first slice. SIBLING ROW: [V-E] (multi-pattern COMPILATION UNITS) is the complementary half — V-E packages N independent matchers into one unit with rx_info as identity; this row fuses N patterns into ONE machine with set semantics. A real consumer likely wants both (V-E's unit surface carrying this row's set scanner as one member).
- [JSONL] STATE:not-started — JSONL AS AN APPLICATION DOMAIN, five tiers stated by Frank
  filed: 2026-09-08 Frank
  status (2026-09-08): not started; CHARTERED unscheduled by Frank 2026-09-08 late evening, boonies, from watching pcrecdev2's slow jsonl reader: "jsonl is something that this rx might parse very well... not only can it do it, but it would be about as fast as it could be done"
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: decisions D18 D77
  (1) legal-JSONL validator, (2) schema validator for a given schema, (3) general parser via CALLOUTS, (4) known-schema jsonl parser, (5) jsonl-to-csv/etc converter via replace. THE ANALYSIS THAT ORDERS THEM (manager, same night): jsonl's line-per-record property makes the LINE the matching unit, so the usual JSON-isn't-regular objection mostly dissolves; tier 4 LEADS — a fixed schema with bounded nesting is a nearly-regular line language compilable onto the DFA/hybrid rungs with capture slots as the field extractor, which is where the as-fast-as-possible claim is strongest AND where the NAMED CONSUMER lives (the bench's store/*.jsonl record-schema reader, measured slow by its own operator — the D77 trigger is already half-met; ask the bench for the reader's baseline numbers + the schema when the row opens).
  Tier 1 general legality needs module `recursion`'s (?1) machinery (exists; VM rungs — honest boundary: a hand parser competes there; DEPTH-BOUNDED validation unrolls back toward the fast rungs and real schemas are depth-bounded). Tier 5 rides [M4-SUBST]'s direction. Tier 3 needs a NEW drop-in module `callouts` (PCRE2-compatible surface; the AOT form compiles a callout to a DIRECT CALL in the emitted C — no interpreter indirection, a beyond-PCRE2-quality story and a D18 earn-its-axis candidate). Sibling rows: [MULTI-PAT] (a schema set as one scanner), [V-E] (shipping a set of schema matchers behind the organizer). Opens on Frank's word after a design pass; first instantiation = the bench reader's schema, benchmarked against their current python reader.
- [SPAN-ISEL] STATE:not-started — BIT-PARALLEL-ACROSS-POSITIONS MATCHING, the bitstream method [Cam14+] (Parabix/icgrep)
  filed: 2026-10-10 Frank
  status (2026-10-10): not started; FILED 2026-10-10 by Frank, session 106; WIDENED the same day to the bitstream locator; SAVED FOR LATER, after the low-hanging fruit (Frank)
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: studies/simd1; memfn/docs/ideas.md; memfn/docs/responses.md; decisions D42 D157
  WITNESS (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): logparse-atomic-removed vs x18.7 (a class run walked twice, hybrid then VM) is a measured cell for the span family; see [PRIME-SPAN]. Row stays UNSCHEDULED under the owner's 2026-10-11 ruling; witness only, nothing started. docs/dev/lanes/lossread_report.md suggestion 3.
  one u64 per condition per 64-byte block (one bit per subject position, from SIMD class compares + movemask); Advance = shift with a carry into the next block; bounded repeats unroll (za{1,3}b: M1=Adv(Adv(Z)&A), M2=Adv(M1&A), M3=Adv(M2&A), E=Adv((M1|M2|M3)&B), ~15 ops per 64 bytes); unbounded loops use MatchStar ((M&C)+C)^C|M. OUTPUT = match END positions, so it is a LOCATOR in the locate x finish split (a finisher recovers leftmost start + captures); it belongs as a row in the start/locate selection table, never a parallel mechanism. Cost scales with pattern size per block, not per byte: the candidate where no rare literal exists (dense-class patterns: \d{3}-\d{4}, ipv4, bench O-8) and the DFA's ~0.37 ns/B latency chain binds; it loses on large patterns and big counted repeats.
  DISTINCT FROM the shift-and named for case (f) (engine_m4.md §8 / D42; studies/simd1 §12-B), which is the other transpose (pattern states as bits, sequential over bytes) — a design covers both. SPECIAL CASE, the original filing: a FIXED-LENGTH class span (only constant shifts, evaluated at one position) as a CONSTRUCTED instruction sequence: pcrec hands the kit a FACT (per-position byte sets, D157), a kit-side SELECTOR builds the check from the span's composition plus a per-ISA-tier COST MODEL (SWAR / SSE2 / SSSE3 / AVX2 / AVX-512BW+VBMI). Per-position rung ladder: one masked interval `((x&K)-L) <=u R` (computed per class by searching K; covers exact, caseless, \d, [a-z], [a-zA-Z]; [WORD-FOLD]'s cube form is its R=0 case) -> union of k intervals (kor under AVX-512 k-masks) -> nibble table (shufti) / vpermi2b.
  SPIKE SHAPE (offline, quiet-box-safe): census the bench's patterns (no-rare-literal + small Glushkov size for the locator; span length + rung per position for the fixed case); prototype the selector and cost model (constants DERIVED from per-uarch uop tables, never hand-set); count ops against today's chains. Timing only after, on targeted hardware (AVX-512 is dev-box only). Raw notes: memfn/docs/ideas.md 2026-10-10 "fixed-length class spans". FRANK 2026-10-10 (after reading [Cam14+]): (1) it is a DIFFERENT ENGINE TYPE, (2) it does NOT go through memfn, (3) it works well as a LOCATOR. Consequences: the bitstream form is a THIRD ENGINE in pcrec's own codegen (APPROACH.md §2 "Two Engines, One IR" needs an amendment when it is built, Frank's milestone call), compiled from the IR like the DFA emitter; the kit-side selector wording above is superseded for the general form.
  Whether the fixed-length special case or the per-block class-to-bitmask leaves are kit sites is decided at design time, not presumed. Locator shape: the end stream gives every match end; the REVERSED pattern run backward gives a start stream whose lowest bit is the leftmost start, then the existing finisher runs forward from it for PCRE's preferred end and captures.
  FRANK 2026-10-11 (to the kit, recorded per its notice in memfn/docs/responses.md): gather information, NO kit build time; UNSCHEDULED items under this row: the two read-only span surveys (strict spans, anchored cores, bounded tokens; summary memfn/docs/ideas.md 2026-10-11); the masked-range span form with negation (one XOR per lane); a DESIGNED SPIKE — hand-written span filter/verify vs today's search on loglines/uuid, hex32-id, iso-ts and bounded/dotted4, tier U, both layers, no pcrec change, run opportunistically on a quiet box. Sibling row: [VM-CLSMASK].
- [BITSTREAM-GPU] STATE:not-started — run the SPAN-ISEL bitstream program as a GPU kernel
  filed: 2026-10-10 Frank
  status (2026-10-10): not started; BOONIES; FILED 2026-10-10 by Frank, session 106: "wouldn't seamless gpu support be cool"
  trigger: the bitstream engine exists AND a consumer asks for bulk throughput.
  the [SPAN-ISEL] bitstream program is a straight-line DAG of bitwise ops, shifts and adds, a portable IR that could emit C SIMD at any width (SSE2/AVX2/AVX-512) or a GPU kernel. [Cam14+] already uses long-stream addition and cites GPU work. FORCES: pcrec's output is self-contained gcc C with no runtime dependency, while a GPU target needs a driver and toolchain; per-call latency (kernel launch, transfer) loses on pcrec's ns-per-call model, so the only plausible win is bulk scanning of large GPU-resident or batched corpora. TRIGGER: the bitstream engine exists AND a consumer asks for bulk throughput. No measurement lane.
- [PIC-ARM] STATE:not-started — TEST/MEASURE UNDER THE CONSUMER'S BUILD MODE
  filed: 2026-10-11 manager
  status (2026-10-11): not started; FILED 2026-10-11, manager, session 107, from [LOSS-REVIEW] lrvm C1
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: docs/dev/optloop/lossreview/fixes.md
  the bench builds artifacts `-O2 -fPIC` (shared objects), where an EXPORTED function cannot be inlined (semantic interposition), so every backreference compare is `call rx_span_match@PLT` — 79% of the VM-route loss (27.2 ms) — and nothing in pcrec's own harness builds with `-fPIC`, so it was invisible for months. Add a `-fPIC` arm (codegen/size, and a per-artifact check that no hot emitted helper is called through the PLT) to the suite or test-axes; consider `-fvisibility=hidden`-equivalent emission rules (internal linkage for every non-caller entry) as the general form. Fix candidate #1 of docs/dev/optloop/lossreview/fixes.md is the first instance.
- [SPELLING-INV] STATE:not-started — SPELLING INVARIANCE
  filed: 2026-10-11 Frank
  status (2026-10-11): not started; FILED 2026-10-11 by Frank, session 107; UNSCHEDULED
  trigger: the census finds divergences on realistic spellings (a bench or wild pattern whose respelling changes route or form).
  refs: decisions D27
  regex is declarative, so equivalent spellings of one language should compile to equally good artifacts; pcrec is tested and tuned on OUR spellings, while users write `\d\d\d` for `\d{3}`, `[0-9]` for `\d` (byte domain), `(a|b)` for `[ab]`, `abc|abd` for `ab[cd]`, redundant groups/`{1}`/nested quantifiers (`(a*)*`, `.*.*`), lazy where greedy is equivalent, etc. Some normalization already exists (altcls merge/factor, possessify, count collapse); this row asks where it is incomplete. PRINCIPLE: one IR normalization layer (general mechanism, never per-spelling special cases) so respellings converge before engine selection.
  CHEAP FIRST STEP (census, compile-side): a RESPELLING GENERATOR over the corpus + bench patterns (meaning-preserving rewrites in both directions), compile each pair, compare the normalized emitted program and stamps (engine, start form, prefilter, size); every divergence is a missed normalization, ranked by bench weight. Free oracle: answer identity across respellings is a D27-style check needing no expected output (also catches miscompiles). Bench: its capability variants mechanism (`variants.tsv`, `gen_variants.py`, empty today) could carry respelled testees for timing. TRIGGER: the census finds divergences on realistic spellings (a bench or wild pattern whose respelling changes route or form).
- [POS-PARALLEL] STATE:not-started — umbrella: the position-parallel half of the four-engine taxonomy
  filed: 2026-10-11 Frank
  status (2026-10-11): not started; FILED 2026-10-11 by Frank, session 107; NEEDS THOUGHT BEFORE PROCEEDING — a design study after [LOSS-REVIEW] phase 1, so reach is counted on real losing cells
  next: starts only on Frank's word; no row-specific trigger recorded
  refs: memfn/docs/ideas.md; decisions D146 D157
  UMBRELLA for the position-parallel half of the four-engine taxonomy (memfn/docs/ideas.md 2026-10-11: {sequential, position-parallel} x {state-set, per-candidate control flow} = DFA, backtracking VM, the bitstream LOCATOR [SPAN-ISEL], and the mask-walk FINISHER "VM2"). Members: [SPAN-ISEL], [VM-CLSMASK]. SHARED STAGE 1: classify bytes into one truth vector per class the program tests. LADDER: (1) the stage-1 primitive; (2) HYBRID consumers inside today's engines (VM class tests / run advance / attempt-loop skip by bit reads and ctz; DFA self-loop-state spans left by one ctz over the mask, the general form of scan-edge/VMSTRIDE), each a selection-table row with its own deny; (3) VM2; (4) the bitstream locator.
  FRANK'S FRAMING (2026-10-11): (a) THE KIT may own primitives such as the class-membership vector, scalar (SWAR) and SIMD forms, but THE ORGANIZATION IS PCREC'S (which classes, when classified, mask lifetime, the consumers; D146/D157 facts-only to the kit); (b) the kit's whole-token-in-a-register idea (ipv4's max width 15 fits one 16-byte load, the window classified once, everything after is bit arithmetic) is the window-sized case of (c); (c) TRUTH VECTORS OVER THE WHOLE SUBJECT let VM2 run a pattern such as ipv4 `(\d{1,3}\.){3}\d{1,3}` WITHOUT LOADING AN INDIVIDUAL SUBJECT BYTE: the pattern is POSSESSIFIED (disjoint adjacent classes, which pcrec's possessify pass already proves), so each quantifier is one `ctz(~D>>p)` run length plus a bounds check and each literal one bit test; captures are offsets.
  DESIGN QUESTIONS for the study: whole-subject vectors (n/8 bytes per class, one full pass even when the first match is early) vs lazy per-block masks (find-first on large subjects) — a regime choice behind one positional accessor; VM2 where possessification fails (backtracking over masks); the start-candidate rule as a mask op under leftmost-first (`1234.5.6.7` matches from `234`); the byte domain first (utf8 classes need a different stage 1); the kit/pcrec contract for stage 1; the trigger cell per rung.
- [VM-CLSMASK] STATE:not-started — THE VM READS CACHED PER-BLOCK CLASS TRUTH VECTORS instead of re-testing bytes
  filed: 2026-10-11 Frank
  status (2026-10-16): NOT SCHEDULED, info-gathering only, later under [OPTLOOP] (Frank, 10-16); timing-1 done (lane/maskbench f862f6ba3): ctz run finisher wins 2-4x, per-call lazy classify erases most of it
  trigger: (D77) TIMINGS — ipv4 (and a utf8/`\w` cell) through the VM with and without cached masks, mask consumed bit-at-a-time vs by `ctz`, on targeted hardware; the walk_survey load instrument (studies/walk_survey/) supplies coverage per block.
  refs: memfn/docs/ideas.md; studies/walk_survey/; decisions D77
  for each class the VM program tests in a loop (ipv4's `\d`), classify a 64-byte block once, lazily, the first time the VM touches it (SIMD compare + movemask, one u64 per class per block); later instructions and attempts in that block read a bit. Raw notes: memfn/docs/ideas.md 2026-10-11 "the VM reads precomputed class truth vectors" (lane/memfn-ideas3 a4eaf749). PLACEMENT (manager, with Frank): pcrec VM engine work, NOT a kit site — the masks are VM state held across instructions and attempts, and the class-to-mask LEAF is the same primitive as [SPAN-ISEL]'s bitstream leaves (SIBLING-OF-A-FAMILY: build the leaf once for both).
  FORCES: a single test gains nothing (`(D>>(p-blk))&1` vs `(unsigned)(c-'0')<=9`, plus a block-valid check); the prize is (1) RUNS (`\d{1,3}`/`\d+` advance by `ctz(~D>>p)`), (2) RE-VISITS (backtracking and the attempt loop re-testing the same positions), (3) EXPENSIVE classes (utf8 classes, large sets, `\w` tables). Costs: classifying a whole block when a prefiltered VM touches only a few positions; mask state in rx_run_state (frame growth was itself a measured gcc cost, ccdiff_step0.md); block-boundary handling. For dense-class no-rare-literal patterns like ipv4 the [SPAN-ISEL] LOCATOR may dominate (the VM would then only finish at known ends and rarely backtrack), so the two are designed together.
  TWO SEPARABLE BENEFITS (Frank, same day, correcting the manager's first trigger, which priced only re-visits): (a) BATCHING — one SIMD classify answers all 64 positions in a few ops, so it pays even with no re-tests when the VM tests most positions of a block (ipv4's attempt loop tests `\d` at nearly every start); (b) REUSE across re-visits. The metric is COVERAGE (positions tested per classified block), not the re-test ratio. The counter-force: reading one bit (shift+and) costs about what the scalar test costs, so the batch is fully cashed in when the VM consumes the mask with word ops — `ctz` to the next start candidate in the attempt loop, `ctz(~D)` over a run — or replaces an expensive class test.
  TRIGGER (D77): TIMINGS — ipv4 (and a utf8/`\w` cell) through the VM with and without cached masks, mask consumed bit-at-a-time vs by `ctz`, on targeted hardware; the walk_survey load instrument (studies/walk_survey/) supplies coverage per block. The [SPAN-ISEL] spike may add one cell: ipv4 through the VM with and without cached digit/dot masks.
  CENSUS (2026-10-16, lane clscand, docs/dev/clsmask_candidates.md, counts only): leaders are the `\w`-token family (`(\w+) \1`); ipv4 is NOT a candidate under auto (0.011 tests/B; its win belongs to [SPAN-ISEL]); the start skip is the largest class-test consumer (0.48 tests/B forced-VM); utf8 classes never reach a run site; timing candidates T1-T5 (memo §6); microbench study `studies/clsmask_bench/` is on lane/maskbench, timing pending tonight.
  DISCUSSION 2026-10-16 (Frank, session 114; memo §10): classify would be a NEW kit contract, input a byte-language DAG plus frequency facts; pcrec decides WHETHER to cache, the kit HOW to fill (a fill never declines); modes SIMD block / scalar block / per-position memo; caching may matter more than SIMD.
- [BREF-FOLD-ONCE] STATE:not-started — fold a caseless backref's capture once and compare only the subject side
  filed: 2026-10-09 Frank
  status (2026-10-09): not started
  next: starts only on Frank's word; no row-specific trigger recorded
  BOONIES (Frank, 2026-10-09: "File it in boonies"). Fold a caseless backreference's/variable's capture ONCE (canonical case-set representatives, bounded buffer) and compare only the subject side, keyed on the capture span. Pays only when the capture holds still across many compares (`(?i)^(\w+).*\1`), and mostly under utf8. It loses when backtracking is inside the capture. NOT TRIGGERED; no measurement chartered.

- [K153-QUANT-REGISTRY] STATE:not-started — 13 registry rows say "not quantifiable" for constructs libpcre2 quantifies (K153)
  filed: 2026-11-21 lane specfix (spec_mod0 check10, once its probes got a target group)
  status (2026-11-21): filed; nothing built. Registry DATA only (pcrec already accepts `(a)\1*`); the spec suite carries the 13 in known_findings.inc as a ratchet.
  trigger: a small data lane after lane/specfix lands (fix the rows, empty the ratchet in the same change)
  refs: known_issues K153; tests/spec_mod0/known_findings.inc; docs/dev/decisions.md D26
  NOTE (2026-11-21, manager): KEEP the ratchet (tied to K153, not a silent pin). Spec gap from the same lane: no docs/spec sentence says a by-name reference (`\k<name>`, `(?P=n)`) is gated by module `named-groups`; the data lane adds it.
- [ARENA-REGROW] STATE:not-started — one `pcrec_arena_regrow` in core for the arena-grown explicit stacks (three members today)
  filed: 2026-11-20 lane k147f2, from review r64 k147fix F11 (HOUSE-3/9/10)
  status (2026-11-20): filed; nothing built. possessify.c's `fq_push`, dfa.c's file-static `arena_regrow` and its `cont_push` (K18) each grow an arena stack by hand; emit_vm.c's trie walks use fixed arrays. Three members: the forest-for-trees threshold is met for the allocation half
  trigger: the allocation half (one `pcrec_arena_regrow` in core) is ready now; the walk-stack primitive (a `PcrecWalkStack`, the fold machine's shape) WAITS for a FOURTH member: the next depth-not-nesting recursion that [GROWTH-SWEEP] or [LINT-FRAME] finds
  refs: src/opt/possessify.c (fq_push); src/gen/dfa.c (arena_regrow, cont_push); docs/dev/guide/coding.md (OWN_FRAME, third case); docs/dev/reviews/2026-11-20-r64-k147fix.md (F11); [LINT-FRAME] (gains an "explicit stack, no cycle" category); [GROWTH-SWEEP] (one place to state arena-frame bounds)
- [LA-TRIM] STATE:not-started — a lookahead body's trailing quantifier is cut to its minimum count
  filed: 2026-12-07 Frank ("La trim row: go")
  status (2026-12-07): not started. `a{1,32}(?=a+)` stays on the VM under the product lever (RX_ENGINE_WHY "(\?=...) at pattern offset 7": the unbounded body refuses), while `a{1,32}(?=a)`, the same language, folds to a DFA and answers as python re on the original (a: none; aa: 0,1; aaaa: 0,3; 40 a: 0,32; baaab: 1,3).
  next: PARKED (owner 2026-12-07: "save all this lookaround optimization information and then park these items"); trigger: a measured need, or the owner's word
  refs: [CHECKERS] U3; [LB-START]; [LAZY-TAIL-TRIM] (the same rule for atomic groups: build as one)
  The fact, for the design step to test (counterexamples first): a lookahead asks only whether its body can match HERE, so at the END of a lookahead body a quantifier `X{n,m}` may be cut to `X{n}` (`X+` -> `X`, `X*` -> nothing), positive and negative alike; conditions to check: no capture inside the lookahead (a capture set inside a positive lookahead is observable), no backreference to it, and the cut piece is the body's last element. A rewrite row in the existing simplification table, not a new mechanism.
- [WORD-EDGE-AT-HIT] STATE:not-started — a Unicode word edge beside a found word is one check of one character
  filed: 2026-12-24 manager (owner's observation, D232)
  status (2026-12-25): not started; the gain is counted (docs/dev/lanes/needbyte4_report.md, "Measured, not built"), no build
  next: from needbyte4's numbers: `\b` beside a known word character read as `(?<!\w)` or `(?!\w)` at the kit's found window, with an edge of 1 to 4 bytes; an architecture question first (does `cover` take a character edge?)
  refs: D232, D172, [LOOK-LOCATE], K249; src/gen/emit_dfa.c `locate_cover_applies`
  From review r357 F5 (2026-12-24): the hand-off moves the character walk once, so one false hit (`seafood` for `\bfoo\b`) gives the rest of the text to the walk; the general form re-enters the pre-check as NEXT's `handoff` row does. TRIGGER: a bench cell of `(*UCP)\bword\b` whose word also occurs inside other words; compare with this row first
- [LAZY-TAIL-TRIM] STATE:not-started — a lazy repeat that ends an atomic group is cut to its minimum count
  filed: 2026-12-22 owner, unscheduled: "Atomic lazy: yes but add as unscheduled item and do an investigation then on all potential applicable patterns"
  status (2026-12-22): not started. `(?>a*?)b` gets the VM and a pre-scan today, `b` a plain DFA. RUN on libpcre2, all texts of a, b, c up to 8 bytes (19,681 questions each, 0 differ): `(?>a*?)b` = `b`; `(?>a+?)b` = `ab`; `(?>a{2,5}?)b` = `aab`; `(?>(?:ab|a)*?)b` = `b`
  next: the owner's word; the FIRST step is then the investigation below, before any build
  refs: K195 (its witness; this cures the witness, not the class); [LA-TRIM] (the same cut at the end of a lookahead, greedy too); [ENG-CUT]
  THE INVESTIGATION (owner): every pattern the rule could apply to, in the test corpus and the bench patterns. Count the direct shape (a rough search finds 9 lines of the test corpus, all written to test atomic groups), and the shapes that reach it: possessive spellings, a lazy repeat last in a branch or a nested group, a group whose body has captures, the end of a lookahead or lookbehind. Per shape: is the cut exact (PCRE2), and what does it buy?
  One rule with [LA-TRIM]: nothing after the repeat can ask it for more, so it runs its minimum. In an atomic group that holds for a LAZY repeat only (a greedy one takes its maximum); in a lookahead for both. A row in the existing simplification table, not a new mechanism.
- [LINE-START-LOCATE] STATE:not-started — `(?m)^X` is searched as `(?<=\n)X` already is, plus the start of the subject
  filed: 2026-12-22 main, from the owner's remark on `(?m)^a`
  status (2026-12-22): not started; UNSCHEDULED (D212 add. 1 holds new optimizations)
  next: starts on the owner's word; no row-specific trigger recorded
  refs: [START-D1] (the same loop read as a start byte); [DD-11] (`(?m)^` as its lookbehind definition); D221 (KEEP); D221's timing cell `(?m)^a` on `c-late4k`
  His words: "couldn't this then be a search for "a" then check behind to see if line break? We do those". `(?<=\n)X` goes through the general choice: search the rarer of the newline and X's bytes, check the other beside the hit. `(?m)^X` keeps `emit_attempt`'s own older loop: always a `memchr` for the newline, one attempt a line. The only difference in meaning is the start of the subject, which also counts.
  Measured on main 746bd3db9, instructions a pass, `(?m)^` against `(?<=\n)`: 1 MiB of prose, `a` 455 k / 339 k, `q` 453 k / 140 k; 64 KiB of `b\n`, `a` 1.90 M / 1.12 M, `q` 6.2 k both; 4 KiB of spaces then `\na`, `a` 620 / 593. On KEEP's branch the last cell is 1,038 / 593 and the `b\n` text 6.2 k / 1.12 M: the general choice avoids KEEP's worst cell but does not stop early on a text without the `a`.
  General form: every one-character look-behind anchor at the front (`(?m)^`, `\b` before a word character, a class lookbehind) states "position 0 or the byte before is in S" to the one locate choice; `emit_attempt`'s loop goes.
- [LB-START] STATE:not-started — a fixed-text lookbehind finds the match start without a reverse machine
  filed: 2026-12-07 Frank ("File it. But reverse pass: scan back for the \"a\"?")
  status (2026-12-07): STUDIED (lbstudy, docs/dev/lookaround_census/lbstudy/report.md): four fact-level classes FA/LIT, STOP, ENDDROP (0 wrong vs libpcre2, each clause shown necessary), SPLIT (thin), FLOAT (none); none built.
  next: PARKED (owner 2026-12-07: "save all this lookaround optimization information and then park these items"); trigger: a measured need, or the owner's word
  refs: [CHECKERS] U3; docs/dev/u3_fallback_compile_measurement.md; docs/dev/reviews/2026-12-07-r188-landproof.md
  The general facts, for the design step to test: (1) START BY STOP BYTE: when the lookbehind has a byte that cannot occur in the match's own text and a fixed distance from it to the match start, the start is a reverse byte search plus an offset (`(?<=ab{64})b*`: memrchr for `a`, start = that + 65); (2) START RECORDED FORWARD: when only one position can satisfy the lookbehind inside a run, the forward scan already knows the start; (3) REQUIRED LITERAL: a fixed lookbehind text is a literal every match's context contains, so the search can look for it (a kit search). Each is a row in the existing start/prefilter tables, not a new mechanism; the landing decline (r188) stays for the general primed case.
- [CLS-FOLD-WAF744] STATE:not-started — research why the caseless class fold loses on waf744 (x86)
  filed: 2026-09-30 Frank (decisions D138 addendum)
  status (2026-10-12): not started; re-filed as its own row after [FORM-CHAR2] was archived (it had been merged into that row by [PLAN-LINT] step 2)
  next: starts only on Frank's word; unscheduled, low priority
  refs: decisions D138; docs/dev/lanes/formchar2_report.md
  BOONIES. The fold stays the default (D138 addendum 2026-09-30); its one real penalty is waf744 (+1.2% throughput, +28% match on a 21-byte subject), a forced-VM-only shape with a default-route population of 0. Research why.

- [IFACE-UMBRELLA] STATE:not-started — the caller-facing interface: hosts, caching, result shaping, pipelines, threading, streaming
  filed: 2026-12-08 Frank ("at some point, i want to work on the interface to pcrec and this fits in that larger umbrella")
  status (2026-12-08): not started; an umbrella of owner ideas, no design. Members: [DB-HOSTS]; caching compiled results; shaping results for the caller (Postgres etc.); a pre-formatter pipeline; a chunk-threading wrapper; streaming ([STREAM], [M3.0], [M3.1]).
  next: PARKED (owner 2026-12-08: "at some point"); trigger: the owner's word; first step then: an architecture note over the members (pcrec-architect), after [ENG-COMPOSE]
  refs: [DB-HOSTS]; [STREAM]; [M3.0]; [M3.1]; [IFACE-PUSH]; docs/design/stream/manifesto.md; memory pcrec-handoff-architecture
  The owner's members, verbatim ideas (2026-12-08): "caching compiled results, or shaping results to the user (postres, etc)"; "a pre-formater that does things like converts a random json into jsonl or converts csv to tsv then pcrec runs against that. it would work if the two were independent threads/procs"; "a wrapper that provides threading on chunks"; "then there is the streaming interface". Manager notes: the pre-formatter is a producer/consumer pipeline (formatter normalises records to one per line, pcrec's find-all scans the normalised stream; independent processes connect by a pipe, threads by a ring buffer); the chunk wrapper splits a subject at record boundaries (or overlaps chunks by the pattern's maximum match width when bounded) and merges ordered results; both meet [STREAM] at the chunk boundary.
- [DB-HOSTS] STATE:not-started — pcrec inside databases: matcher functions, files mounted as tables, searching raw column storage
  filed: 2026-12-08 Frank ("save the discussion as a parked plan row"; discussion of Snowflake, PostgreSQL, SQLite regex integration)
  status (2026-12-08): not started; discussion only (owner's three tiers below). Manager facts were general knowledge, not checked against current releases.
  next: PARKED under [IFACE-UMBRELLA] (owner 2026-12-08); trigger: the owner's word on the interface work
  refs: [IFACE-UMBRELLA]; docs/design/plan_row_bodies/DB-HOSTS.md; docs/spec/match_api.md §3.1, §3.8, §5.3, §5.4
  Long form (five tiers: the call; a file as a table; raw column storage; the data file format; the native-format prefilter with block-aligned SIMD storage): docs/design/plan_row_bodies/DB-HOSTS.md
## Deferred
- [ARV-13-CARDS-PY] STATE:deferred — kit: LEAVE cards.py whole; split by card when the next card lands
  filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
  status (2026-11-24): leave it; the layout pools go to [LAYOUT-DRAW]
  trigger: the next card written into cards.py (then M, harness: split by card)
  refs: memfn/docs/arch_review_2026-11.md §7 ARV-13, C-s1
- [ARV-14-NOTED-LIBPCREC] STATE:deferred — kit: LEAVE formhash.c, k1_ref.c and vany.c in libpcrec, each with its reason
  filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
  status (2026-11-24): leave it; the three noted-deviation rows are written (architecture.md part 3) by lane arvfile
  trigger: its OWN trigger per member (not Q36): formhash.c a measured library-size or link cost (main's R-1); k1_ref.c the next change to G2's oracle or its linking; vany.c its routing
  refs: memfn/docs/arch_review_2026-11.md §7 ARV-14, C-s2
- [ARV-15-SETKEY-LEAVE] STATE:deferred — kit: LEAVE the set-key comparator and art->consulted; span_pick stage 3 row 1 uses or deletes them
  filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
  status (2026-11-24): leave it
  trigger: span_pick stage 3 row 1 ([PICK-IDIOM])
  refs: memfn/docs/arch_review_2026-11.md §7 ARV-15, A-s3
- [ARV-17-G2-POOLS] STATE:deferred — kit: LEAVE the 4 G2 runners' own pools; they join the filed mutb.py-under-parpool item
  filed: 2026-11-24 kit arch review (R-49, note rev 4 accepted; suggestions filed, not built)
  status (2026-11-24): leave it
  trigger: the next change to one of those runners' pool
  refs: memfn/docs/arch_review_2026-11.md §7 ARV-17, C-s3
- [ROWCON-TABLE-ENGINE] STATE:deferred — the kit hosts the general first-match table engine (MF_NS utility) that pcrec tables may adopt
  filed: 2026-11-10 closea (HELD (a) of the closed [MEMFN-ROWCON]; Frank 2026-10-07 Q-ROW-4 AGREE)
  status (2026-11-10): ruled but not built; the cand_rows[] mapping stays as design evidence only
  trigger: a real pcrec table wants to adopt it (it builds only then)
  refs: plan_completed.md [MEMFN-ROWCON]; memfn/docs/responses.md; decisions D146 D152
- [ROWCON-SNAPSHOT] STATE:deferred — kit sites evaluate each caller hook once into a reserved mf_ local (T3b)
  filed: 2026-11-10 closea (HELD (b) of the closed [MEMFN-ROWCON]; Q-ROW-6 AGREE: no public deny, a pcrec abi event at every delegated site)
  status (2026-11-10): not built; hook census (kit, 2026-10-07) found no risky hook: every value hook is a bare identifier
  trigger: a census of pcrec's hook expressions shows a non-primary, side-effecting or precedence-fragile hook, or a migration introduces one (re-checked at each migration step that adds or changes a hook)
  refs: plan_completed.md [MEMFN-ROWCON]; memfn probes/rowcon/hook_census.md; decisions D146 D152
- [PRICE-BAKEOFF] STATE:deferred — a measured bake-off decides where search-strategy pricing lives (Frank 2026-10-31)
  filed: 2026-10-31 manager (Frank's ruling)
  status (2026-11-02): DEFERRED, not a priority (Frank, after the pilot): default 0.981 of ideal held-out, PASS at 0 rules (pricing_rulepilot.md Result) is the baseline pricing must beat. Build waits for [STREAM].
  next: revisit only when an unmeasured choice shows headroom (engine choice, no-search, kit options, [PILOT-SIMD]); meanwhile a method-adding change carries its card and shows the default still picks well
  refs: docs/dev/reviews/2026-10-31-r1-pricing-split.md r2-pricing-split2 r3-bakeoff r4-bakeoff2 r5-bakeoff3; docs/design/emit_backends_notes.md; lane/splitstudy (docs/dev/lanes/splitstudy_report.md); the kit's pricing_requirements.md on lane/memfn-pricesurvey
  Three paper looks each reversed the placement (study rev 0 -> rev 1; reviews r1/r2), so Frank ruled a measured bake-off. Benefit is speed x reach; subject length is a measured sweep (the [IFACE-PUSH] subject-size candidate). The yardstick is the IDEAL one-way contract: pcrec states facts, the architecture side prices and decides.
  Expected shape (Frank 2026-11-02): rules AND pricing. Non-local costs (engine-switch crossings, the DFA's multi-path tracking lost to a VM split, whole-artifact effects like [SITE-FRAMELESS]) enter as policy rules ("prefer DFA"), a declared first-match table; pricing chooses within them. Crossing prices are an open measurement for [STREAM].
- [SUBST-STREAM] STATE:deferred — compiled substitution's STREAMING mode with a stamped holdback
  filed: 2026-10-26 manager (split from [M4-SUBST] at its close)
  status (2026-10-26): not built; [M4-SUBST] closed with core, interface and extended forms landed 9ae59f5d4; in-place and C callbacks have their own rows ([SUBST-INPLACE], [INLINE-C])
  trigger: streaming re-opens (Frank parked streaming 2026-10-23, confirmed 2026-10-26); then this mode with it.
  refs: docs/design/variables_and_replace/replace_design.md; docs/design/variables_and_replace/subst_template_design.md; plan_completed.md [M4-SUBST] charter (2); [DD-14.FB] BufSurface precedent
  Charter (Frank, 2026-09-06, quoted from [M4-SUBST]): "STREAMING, with the AOT-specific win: a streaming replace needs a HOLDBACK buffer for a partial match at the chunk boundary, and pcrec knows the pattern's maximum width AT COMPILE TIME (cwmax/maxw, already load-bearing for lookbehind) — so a bounded-width pattern's artifact STAMPS ITS OWN REQUIRED HOLDBACK CAPACITY (caller supplies a fixed buffer of stamped size, zero allocation), and an unbounded-width pattern REFUSES streaming mode honestly by name."
- [XARCH] STATE:deferred — CROSS-ARCH COMPILER + MATCHER RATES, macOS/M1/gcc-16 vs Linux/Ryzen/gcc-15.2 on identical emitted C
  filed: 2026-09-06 Frank
  status (2026-09-06): tabled by Frank 2026-09-06; no work active
  trigger: the future architecture-specific optimization round (Frank, 2026-09-06: "there will be a round in the future for architecture specific opt").
  refs: docs/dev/xarch_step0.md; decisions D144
  STEP 0 DELIVERED AND MERGED 2026-09-05 (docs/dev/xarch_step0.md, lane xarch0; the row's long text is in plan_completed.md). REMAINING (unscheduled, Frank's call): a clang column, the iso-ts redo, a pinned local 10.46 for a jit column. The "round for architecture-specific opt" it waits for is [OPT-SIMD] / D144 addendum 4 (verdicts per targeted hardware).
- [SR-7] STATE:deferred — flavours (families as named masks)
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-08-13): deferred; the flavour column exists from SR-1 and stays dormant
  trigger: a second flavour-varying row earns the axis (D18's earn-its-axis rule; exactly one, `\v`, is known today).
  refs: tests/registry/; decisions D18
  FLAVOURS (families as named masks: `pcre2-10.46`, `pcre2-dfa`, `python-re`, `ere`). Deferred by D18's earn-its-axis rule applied to the front end: exactly ONE flavour-varying row is known (`\v`), so the selection machinery has a set of size one and no customer. The column exists from SR-1; it turns on when a second flavour earns it. Note `pcre2-dfa` is the ENGINE-capability axis expressed as a family, so this step and DD-7/M4 are related. BLOCKER TO PLAN FOR (R4 critic finding): `pcrec_registry_find(kind, sel)` takes no flavour argument and returns the first row matching a byte, so SR-1's "short chain for the rare flavour-varying byte" is not expressible in the shipped shape — SR-7 must change that signature. Today a duplicate selector is caught loudly by tests/registry/ rather than silently shadowing, so this is a design debt, not a live bug
- [DOC-BM] STATE:deferred — the bound-mode document (design section 18.5)
  filed: 2026-08-13 (first appearance in plan.md, git; author unrecorded)
  status (2026-10-12): deferred; format normalised 2026-10-12, content awaits the manager
  trigger: the document must exist BEFORE design section 7.1's five escape rows land (their `status` values are its output); unverified constraint, see the charter.
  the bound-mode document (design §18.5): full 32-bit option sweep with seeded generators, the `RS_NOT_OFFERED` split, the `EXTRA_BAD_ESCAPE_IS_LITERAL` 18-cell migration. Constraint: must exist BEFORE §7.1's five escape rows land (their `status` values are its output; A1's pins hold the surface meanwhile).
- [REGIME-LANDINGS] STATE:deferred — bigram LANDINGS (incl. joint rates per stop) in the analysis object
  filed: 2026-10-13 manager (D161 add. 11, kit need 3a)
  status (2026-11-10): not started; [REGIME] closed 2026-11-10 (superseded) and this piece had no other home; pcrec-analyze already counts bigrams, the bundles do not carry them
  trigger: a landing regime is needed at the call ([MEMFN-REGIME]'s trigger) or a priced span_pick row reads the E key (landing gap); the kit's site_kind fact is gated on it (memfn requests.md R-19)
  refs: decisions D161 D162; analyze/CLAUDE.md
  The knowledge key E: the kit derives the gap per candidate stop and needs joint rates for multi-position stops. Carried in the one versioned analysis object (D162), default bundle included.
- [MATCH-SPLIT] STATE:deferred — GENERAL SPLIT MATCH
  filed: 2026-10-11 Frank
  status (2026-11-10): PARKED (close-out 2026-11-10, quiet since 2026-10-12). Landed: STEP-0 survey (mssurvey_report.md); design rebuilt as a COMPOUND client (compound.md rev 2.2, merge cb1b9e68f); the driver is [COMPOUND]'s e842fe537. NOT started: the client build.
  trigger: (D77; restated 2026-12-27) a bench cell or census of patterns with an END-pinned arm beside another class (`^\s+|\s+$`) showing pcrec-vs-peer at rank, or [OPT-REVEND]'s anc-tail trigger firing; then the build on Frank's go. START beside FREE no longer counts
  refs: decisions D6 D77 D151 D156 D163; known_issues K106
  RESTATED 2026-12-27 (caretua4): one pass serves a START arm beside a FREE arm since [ENG-ABS-CARET] U-A4, and concat-sqli (the 12-13 observation below) was that class.
  OBSERVATION (2026-12-13, lossread, window 12-13 pin 8ebbb8813, capability@0.4, ratio = pcrec/engine): trigger met as written, 2026-12-13 (lossread): concat-sqli (one `^` arm; start vs free pin classes) large vs x5.7 / re2 x3.0 / rust x2.7 is a bench cell at rank. Not scheduled; whether x5.7 on one pattern justifies the build is the owner's call (suggestion 5, size L, lowest rank). Not declared fired by lossread. Also named by tailcomp as witness. docs/dev/lanes/lossread_report.md.
  partition a pattern's arms by WHERE a match of that arm can lie — START-pinned (`^`/`\A`/`\G`, and `(?m)^` = line-start-pinned), END-pinned (`$`/`\z`/`\Z`, `(?m)$`), FREE, and arms whose cheapest LOCATOR differs (different necessary literal or start set per branch) — give each class its own cheap candidate-start locator (one attempt at 0; a reverse/end-anchored pass from n; a line-start scan; the free arms' unanchored DFA/prefilter), take the LEFTMOST candidate across classes, and FINISH with the full machine at that start so leftmost-first priority among arms is preserved. It is a LOCATOR that is a UNION over arm classes in D156's locate x finish frame, not a new engine.
  MEMBERS it subsumes: [OPT-ATTEMPT-SPLIT] (the start-pinned case; concat-sqli, ~25 ms derived, exact twin built, split object 0.92-1.21x, fixes.md cand 7); D151 addendum 6 / r1-rinner-g2 F2's deferred per-branch-landmark unlock; [OPT-REVEND]'s end-anchored pass as the END class's locator. STEP 0 (D77, no clock): a census over corpus + bench of patterns whose arms fall in more than one class (by class mix, and today's route: ENG_ATTEMPT / VM / a weakened prefilter), so the reach is counted before design. Then a design note (soundness of the leftmost union + finish; how a class's locator composes with the existing start-table rows — sibling-of-a-family check against START-LANDING/DFA_SELECT) and a D6 panel. Not scheduled ahead of [PRIOR-COST-UNIFY].
  ABSORBED [OS-4] (SUPERSEDED 2026-10-12, plclean; full text in plan_completed.md): the measurement it asked for was done by cycle 1 (cycle1_analysis.md M5, the ATTEMPT population) and the construction choice moved into this row / [ENG-ABS-CARET]. ABSORBED [OPT-ATTEMPT-SPLIT] (RATIFIED 2026-09-22 from cycle1_analysis.md M5; SUBSUMED 2026-10-11 as the start-pinned member of this row; full text in plan_completed.md): cycle1_analysis.md M5 stays the motivating measurement.
- [ENTRY-TABLE] STATE:deferred — ENTRY TABLE: every exported entry is a compound controller over shared parts (E0, E0c, E1)
  filed: 2026-10-16 manager (D163 add. 7-11, Frank, session 113)
  status (2026-11-10): PARKED (close-out 2026-11-10). Landed: E0, E0c, E1 (merge 7c0a90479, abi 80, review r1-e1 fixed) and [ATTR-TABLE] 7d3587441. NOT started: E1-prime (each preset cell by its own ruled diff with a size and a time measurement).
  trigger: (D77) a measured size or time difference for a part-layout preset cell on a bench or corpus population, or the first VM-bodied or `find` subject (F5 `copyable`); then E1-prime per cell on Frank's go
  refs: docs/design/compound_entries.md (rev 4); docs/dev/lanes/e0build_report.md; decisions D163 add. 7-11
  Steps. E0 = E0a+E0b, zero movers. E0c = the per-combinator entry emitters re-spelled through entry_rows[]. E1 = the part-layout controls go live in ONE abi event: the stamp vocabulary plus the controls' spec hunks (D80), the first live non-zero cell; position 0 stays as emitted (add. 10). Part rank static (add. 9), layout per row through flags (add. 11), switches first with the dial as presets (add. 8).
  F5 (review r1 2026-10-18, docs/dev/reviews/2026-10-18-r1-e1.md): `copyable` is JOB-WIDE, not per entry (`Job.pl.uncopyable`, set by any DFA label table the attempt emits; no computed-goto fact is recorded), true only because every subject today is a DFA body; make it a per-entry fact (an entry-table column, unlock (f)) on its trigger. Trigger: the first VM-bodied or `find` subject.
- [PRIOR-COST-UNIFY] STATE:deferred — ONE primitive for the landmark cut-overs (expected hit gap vs the work it saves)
  filed: 2026-10-11 manager
  status (2026-11-10): PARKED (close-out 2026-11-10; PAUSED since 2026-10-11 by D161). Landed: design note rev 2 (merge bf460fa33), the input-formula report (6f3ae2a94). NOT started: the primitive.
  trigger: a fifth dispersed member of the prior-reading admission family appears (rlhbuild_report.md §7 counts four), or the kit's 'search for the window' unit (D161) lands and re-scopes this row
  refs: docs/dev/summaries/2026-10-11-prior-cost-inputs.html; docs/design/prior_cost_unify.md; docs/dev/optloop/lossreview/fixes.md; docs/dev/reviews/2026-10-11-r2-lossreview-fixes.md; decisions D6 D158 D161; known_issues K102
  propose ONE primitive (expected hit gap of a landmark under the prior, versus the work it saves) that each row's predicate reads, so the cut-overs are derived in one place and not re-hand-set per row. rlhbuild §7 has a proposed shape; not built. Also records that the admission reads the prior only (hcolon_in admitted, x1.5 on colon-dense text).
  2026-10-11 ([LOSS-REVIEW] r2 D6 panel F2/F5, lane lrrev): the primitive GENERALIZES `prefix_k.c` `model_cost`, and the family has EIGHT further members — `run_window_start` (`findings.c:586`), `run_pin` (`kset.c:298-309`), `req_pick`/`req_byte` (`req.c:646,689`), `vm_reseed_cal` (`emit_vm.c:11033-11036`, the gap R4 reads at `emit_dfa.c:8532`), `prefix_k`'s singleton gate (`prefix_k.c:225`), `pass < 4` (`emit_dfa.c:4747`), `MIN_SCAN_CHAIN` (`limits.def:392`), `FIND_FLOOR_PPM` (`limits.def:186`); `deferpre`'s K=64 is unlabelled; pointer `docs/dev/optloop/lossreview/fixes.md` §1 F1 + `docs/dev/reviews/2026-10-11-r2-lossreview-fixes.md`. FOR FRANK: schedule after [REQ-HANDOFF-L1] merges?
  2026-10-27 lane subtri (bench O-109 case 2 rare): the default prior rates `/` 7x rarer than `d`, so the `admin/` run is keyed on `/` (20M in a web log); `--analysis=weblog` re-keys it to `d`. Byte choice alone 0.3%; with VM-hybrid re-entry ([L1-VMHYB]) x4.8 cycles together.
  Members counted by rlhbuild_report.md §7 (was this row's trigger line): rlhbuild_report.md §7 counts FOUR dispersed members of one decision family that read the byte-rate PRIOR to admit a scan: G1 `req_byte_dominated_by`, set-leads `pcrec_find_pick`, R4 `cand_rs_dense_applies`, and the new `req_landmark_admits`
- [ARTREV] STATE:deferred — BOTTOM-UP ARTIFACT REVIEW
  filed: 2026-10-05 Frank
  status (2026-11-10): PARKED (close-out 2026-11-10; quiet since 2026-10-06). Landed: S0 harness, pilot reviews A01/A07/A09, confirmer verdicts: 15 of 22 twins WIN, pilot gate MET (report_pilot.md). NOT started: the FULL RUN (decided: single review, pin at the abi then, batches of 3).
  trigger: (D77) the next [OPTLOOP] round's selection finds too few measured candidates (the pilot's twins fed the last), or Frank's go for the full run
  refs: docs/dev/optloop/artrev/charter.md; docs/dev/optloop/artrev/report_pilot.md; docs/dev/optloop/artrev/pilot_index.md; decisions D150
  blind reviewers read emitted artifacts, iterate hand twins under harness-enforced bounds (identity + scratch timing), a fresh confirmer re-times the final twins on ubuntubudu by day against a null twin, a generalizer maps confirmed leads to emitter sites + counted populations; deliverable report.md + filed candidate rows. No SIMD, no src/, no abi. STAGE (2026-10-06 14:30): PILOT COMPLETE — confirmed 15/22 WIN, report docs/dev/optloop/artrev/report_pilot.md, pilot gate MET, FULL RUN decided (single review, pin at abi 64, batches of 3); suggestions await Frank. Earlier: S0 harness merged; PILOT REVIEWS DONE (A01, A07 dual, A09 at pin 57db5152; 22 final twins, identity hardened + re-verified, docs/dev/optloop/artrev/pilot_index.md); NEXT the S4 confirmer on ubuntubudu by day (confirm_plan.md), then S5 generalizer, then the pilot gate (dual-review overlap ~5/6 on A07).
- [ENG-TACTICS] STATE:deferred — COMPOSED-ENGINE SEARCH TACTICS
  filed: 2026-10-12 Frank
  status (2026-11-10): PARKED (close-out 2026-11-10). Landed: the charter and its evidence (where_to_start.md, rlhtwin/rincensus/rinmodel/et1twin reports); rev-inner's trigger FIRED 2026-10-27 (bench 5b mask-email) and is held under the close-before-start ruling. NOT started: the tactic census.
  trigger: the freeze lifts and Frank gives the go for the tactic census (VM-only-at-auto population) or for rev-inner (its D77 trigger fired 2026-10-27), whichever first
  refs: docs/design/plan_row_bodies/ENG-TACTICS.md; docs/design/where_to_start.md; docs/dev/lanes/rlhtwin_report.md; decisions D77 D151 D153 D161
  no general planner — a small fixed set of tactic ROWS (reverse-inner among them), each with a precondition computed from [PATFACTS] facts and a one-time soundness argument, first-match, the plain VM as the always-sound last row. FIRST STEP when opened: a TACTIC CENSUS over the VM-only-at-auto population (backref/linked-call) + `--engine=vm`, reporting which tactics' preconditions hold per pattern (D77: build only what measurably pays). TRIGGER (re-worded 2026-10-11 after rlhtwin): see the full text. Evidence: docs/design/where_to_start.md and where_to_start/, docs/dev/lanes/rlhtwin_report.md, rincensus_report.md, rinmodel_report.md, et1twin_report.md. FULL TEXT (long-form charter and history, moved 2026-10-12): docs/design/plan_row_bodies/ENG-TACTICS.md.
  2026-10-27 lane subtri (bench O-109 case 5b mask-email, x3.16 behind rust): rev-inner's trigger fires (an unbounded leading class before a rare `@`; the easy form, the class excludes `@`). The forward DFA steps 93% of 362 MB and restarts 53.6M times; an @-driven hand twin cuts instructions x75 (cycles x45). Evidence docs/dev/lanes/subtri_report.md.
- [XARCH-DEV] STATE:deferred — test cross-arch development: build, test and measure pcrec + the kit on a non-x86 box
  filed: 2026-11-06 Frank ("add an item to test cross arch dev"; to the kit, relayed); manager wrote the row
  status (2026-11-24): parked 2026-11-24 (owner, stale-rows-park): no activity since 2026-11-10; done: build go 11-07, kit K0, pcrec P1, U2+U3 per-CPU SIMD (abi 98, MF_SITE_ABI 26); Mac green, aarch64 levels, per-target variants not started
  trigger: the next session on a non-x86 box (Mac or aarch64), or the kit's move to the Mac, whichever first; then: Mac make/test/mech green; aarch64 kit levels and a measurement set under D188; the ruled per-target VARIANTS end state; children below are review follow-ups
  refs: decisions D188 D144 D147; [XARCH] (deferred, rates); memory pcrec-cross-platform-verification
  Scope (manager's draft, to settle with Frank): make / make test / mech green on the Mac; the kit's levels on aarch64; a measurement set produced there under D188; how a multi-target artifact carries every level's text but one set's prices.
  REQUIREMENT (Frank, 2026-11-06): "We need the user to be able to support multiple arch simultaneously. Whether that is a single artifact or multiple is the design question." Manager's leaning, NOT ruled: targets are a compile input; per site the kit picks per target; agreeing sites are emitted once and disagreeing sites get compiler-macro #if arms with the neutral pick as #else; one target = today's bytes, so N artifacts is the special case. First measurement: price the corpus with zen4 and an M1-made set and count disagreeing sites (size and test cost scale with it). Every arm is tested on its own arch.
  RULED (Frank, 2026-11-06, "I agree with your points"; details when the item starts): END STATE = per-target VARIANTS, no #if arms. A variant is a complete matcher planned and priced for one target. Build time: pcrec emits the build target's variant. Run time: one artifact holds 2-3 variants (generic + 1-2 SIMD) as target-attributed functions, a once-per-process CPU dispatch entry, and each variant's own entry. The artifact's target set is an explicit LIST (a,b,c) the caller gives, never assumed; with no list, a declared, stamped default list. D188 amended.
  - [XARCH-FIXEDTEXT] STATE:not-started — emit_sweep: refuse a -fmemfn-simd= arm whose measured target text is empty
    filed: 2026-11-08 manager (review 2026-11-08-r5-xarch checks-4, PLAN)
    status (2026-11-08): filed; SUSPECTED, not confirmed
    next: confirm (make the control compile fail, or an arm insert nothing, and see the arm still read ok); then FAIL such an arm and add an upper pin beside the DIFFER_PINS floors
    refs: scripts/emit_sweep.py target_fixed_text; docs/dev/reviews/2026-11-08-r5-xarch.md
    scripts/emit_sweep.py's target_fixed_text returns [] when its control compile fails or the arm inserts nothing; every pattern then counts as a mover and the floors (differ >= floor) still pass.
  - [XARCH-PLACECOV] STATE:not-started — placement checks for every listed target, not one: the 32-byte region, a guard-only target
    filed: 2026-11-08 manager (review 2026-11-08-r5-xarch checks-6, PLAN part)
    status (2026-11-08): filed; the FIX-NOW part (xt_place's rx_info -1 guard, its no-include-in-region test, stale comments) landed with lane u3crit
    next: run tests/cli's xt_place over one artifact per listed target with a family (a guard-only target: guard once, no region); pick the two-target family by listing order, not awk hash order
    refs: tests/cli/run_cli_tests.sh xt_place; docs/spec/match_api.md §6.3.10¶15
    Today the cli placement case covers one target (the baseline amd64 one); the larger region and the arm64 guard-only artifact are placed by no check.
  - [XARCH-TOKERR] STATE:not-started — an unknown CPU token's refusal is cut at 256 bytes mid-text
    filed: 2026-11-08 manager (review 2026-11-08-r5-xarch CONTRACT-4, PLAN)
    status (2026-11-08): filed
    next: size the joined refusal (or show the kit's target and family refusals separately) so cli.md §1.24¶2's "the kit's text unchanged" holds for any token length
    refs: src/gen/memfn_targets.c add_list; docs/spec/cli.md §1.24
    A 120-byte unknown token prints 263 bytes ending mid-token, without the "(known: ...)" lists; each target or family the kit adds lengthens those lists, so the cut moves toward ordinary tokens.
  - [XARCH-K2PULL] STATE:not-started — weigh pulling the kit's K2 target_dependent fact forward (guard and region only where needed)
    filed: 2026-11-08 manager (review 2026-11-08-r5-xarch SEAM-4(ii), NOTED + weigh)
    status (2026-11-08): filed; the ruled interim stands (every -fmemfn-simd artifact carries guard and region)
    trigger: the first caller complaint that a -fmemfn-simd artifact with no SIMD form is family-locked or AVX-only, or K2's own go, whichever first
    refs: docs/design/memfn/target_seam_units.md (K2); docs/spec/match_api.md §6.3.10¶4
    Most patterns reach no SIMD row, yet their -fmemfn-simd artifacts are locked to the target's family and features; with a per-art target_dependent fact pcrec could place guard and region only where the kit rendered target text.
- [MEASURE-SET] STATE:deferred — DECISION MEASUREMENTS AS VERSIONED SETS, loadable at compile time
  filed: 2026-10-13 Frank
  status (2026-11-24): parked 2026-11-24 (owner, stale-rows-park): no activity since 2026-11-10; done: span_pick stages 1-2 (zen4-grid3@1, 692ec83b7) and M0 on main; M1, M2 generic envelope, M3 library not started
  trigger: a measured machine other than this one (or the install-time tool's go), or the kit's next priced choice that needs its own set, whichever first; then: M1; M2 generic envelope default; M3 library of sets and install-time tool (formal library, Frank 2026-10-23 Q3)
  refs: docs/design/regime_tables.md; decisions D149 D161 D162 D166; [LIST-TABLES]; [ART-MGR]
  RULED M2 order (manager, 2026-11-03, span_pick rev 3.1; answer-free): M2 is NOT ordered against span_pick's row 1. At M2 the idk default becomes an ISA envelope with no per-byte cost rows, so priced rows go DARK on bare compiles (picks fall back to the rules; stamps move). INTENDED ("an unknown target prices nothing"); M2's own census owns those stamp moves; named-set compiles keep their priced picks.
  A measurement set is the machine-side twin of the analysis object: one box/run/method version, values relative to the scalar walk's per-byte cost plus derived crossovers, provenance per row (method id+version, box, compiler, commit, tier scratch/official). Deliverables: the set format and committed store (gen-tables shape), `--measures=FILE|NAME` + config line, the per-artifact set stamp (abi event), `--list-measurements` (rows, provenance, reader rows), the derived generic envelope set, an install-time measurement tool (crossovers only, noise-gated). Open: the relative unit, analysis-format vs sibling, the tool's home. Answers never depend on the set.
  RULED Q1 (Frank 2026-10-23, kit responses.md): the kit's stop choice is ONE priced choice (position x find method); its costs are visible in the measurement set via --list-measurements (no --list-costs), relative to the walk with raw readings as provenance, stamped per artifact; plan_cost.def rows migrate into the sets; an option changes a cost only through a visible key or another row.
  FORMAL LIBRARY (Frank 2026-10-23, Q3: "make it a formal thing and build it as a library of values ... pcrec will run on different machines and need timings for each"): (a) a canned, self-contained pcrec script (part of pcrec, not bench) that measures any machine into a set, the install-time tool above; (b) closest-match selection over the library as DECLARED FALLBACK ROWS (microarch -> ISA level -> arch family -> generic), visible in --list-measurements and stamped; (c) targeting another machine (built: --measures / config line); (d) the generic envelope default (M2). Only this box is measured now; the rest stays in this item, unscheduled.
- [VMREC] STATE:deferred — VM emitter record-first: typed records are the only writers of the VM body
  filed: 2026-10-29 vmcons3 (manager)
  status (2026-11-24): parked 2026-11-24 (owner, stale-rows-park): no activity since 2026-10-31; done: step (a) merged 3bc599c92 (byte-identical, D182); steps (b) and (c) not started
  trigger: a VM emitter change that needs the records first, or the stream roadmap reaching the VM area (A-REC), whichever first; then: (b) analysis-free R stage; (c) analysis build, stage 2a first (lexer, registry, FL, CEN), after a soundness round and a D27 author
  refs: D182; docs/dev/lanes/vmcons3_report.md; docs/dev/reviews/2026-10-29-r9-vmcons3.md; docs/dev/lanes/vmrec_report.md vmrecm_report.md vmrecf_report.md vmrecg_report.md; docs/design/plan_row_bodies/VMREC.md (members added after (a))
  (c) rulings (r9, 2026-10-29): kit windows are opaque with DECLARED EFFECTS (kit facts per window: reads, writes, can transfer control; undeclared = may-write-everything barrier, no denylist lexing); post-render rewrites become record transforms or run before the record is frozen; every analysed operand is printed by its renderer or carried as a record field.
- [FINDALL-NEXT] STATE:deferred — find-all iterator over a caller-filled struct (generic callers loop over info->next / next_n)
  filed: 2026-10-09 Frank
  status (2026-11-24): parked 2026-11-24 (owner, stale-rows-park): no activity since 2026-10-23; done: I0+I1+I4 on main (b8c66a739, abi 84); I2 the kit's `st` and I3 `pair-hits` not started
  trigger: the kit's `st` delivery (findall_iter.md IC2, with the kit-find row); then: I2 (the kit's `st`, arrives with the kit's kit-find row, findall_iter.md IC2) then I3 `pair-hits`; follow-ups [ITER-RETRY-ELIDE], [ITER-REVIEW-PLAN]; none started
  refs: docs/spec/match_api.md; tests/assertions/gstart_findall.c; tests/encseam/findall_driver.c; tests/codegen/entry_shape_driver.c; docs/dev/lanes/f3search_driver.c; decisions D38 D76 D80 D83 D94 D132 D158; known_issues K75 K105
  wrap the find-all advance (match_api.md §3.1 "Finding every match": `p = non-empty ? <prefix>_next_pos(s,n,end-1) : <prefix>_next_pos(s,n,start)`, the [K75]/D132 aligned rule) in an emitted macro or `static inline` per-artifact helper (e.g. `<prefix>_next_start(s, n, caps)`), so callers stop hand-copying it and the looping rule can change later without touching callers. TODAY: the spec carries the loop as prose a caller copies; three in-tree drivers copy it by hand (tests/assertions/gstart_findall.c:64, tests/encseam/findall_driver.c:45, tests/codegen/entry_shape_driver.c:75; plus docs/dev/lanes/f3search_driver.c).
  EVAL QUESTIONS: (1) macro vs `static inline` in the artifact's .h vs an exported function (header-inline keeps it free and type-checked; an exported symbol is an rx_info/[V-E] entry-pointer candidate); (2) helper for the ADVANCE only, or a whole step `<prefix>_search_next(s,n,&p,caps)` returning the next match — the latter is where future flexibility pays: replace_design.md §3.8 notes the §3.1 loop cannot express PCRE2's NOTEMPTY_ATSTART retry for empty-preferring patterns, and [OPT-HYB-RESEED-XCALL]/xcall.md §5 held a caller-owned cross-call state (`_search_ex` + `pcrec_search_state`) that would ride the same entry; (3) relation to [V-E]'s entry-pointer struct; (4) it is emitted scaffolding: an abi event + spec hunk (D76/D94/D80), and the drivers migrate to it in the same change. Cost S.
  LEADING SHAPE (Frank 2026-10-09: "could it return a boolean such that one could write while (wrapper(..)) ..."; manager): a whole-step boolean iterator — `rx_iter it = RX_ITER_INIT; while (<prefix>_next(&it, s, n, caps)) report(caps); if (it.rc < 0) /* gave up */` — `_next` = (p > n → 0) + `_search` + the [K75] aligned advance; the done-vs-gave-up distinction (§4's negative codes) rides in `it.rc`, never dropped; the iterator struct is where the NOTEMPTY_ATSTART retry bit and the xcall.md §5 cross-call hint would live later, with no caller change; `rx_iter` a fixed unprefixed ABI type (rx_ctx's family), `_next` a `static inline` in the artifact header.
