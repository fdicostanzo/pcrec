# `^` on some branches, on the ordinary scan: design
STATUS: BUILT, on by default since 2026-12-27 (D237, D243; units U-F, U-A1 to U-A4, each "as built" below). The text is rev 3 (lane caretdesign3, 2026-12-25), after review r368, with the edits of review r378; where it says "today" it means the compiler before the feature.
FROM: `caret_scan_arch.md` (ACCEPTED; "the note"), D228, D229 and its addendum 1. EVIDENCE: `docs/dev/lanes/caretdesign3_evidence/` (`E6`); revision 2's is `E5` (`caretdesign2_evidence/`), older ones `E2` to `E4`.
Numbers are instruction counts, not times, of a trial against lane/landstack10 at 6cc00e993 (main with U-F, K261's fix and captures step 4's preparation). A figure measured on an older base says so. Every run compared the answers. Each names its probe `P-n`; the commands are at the end.

**The words used here.** The *attempt scan* tries a match at every position. The *ordinary scan* reads forward to where a match ends, then backward to where it starts. A pattern *moves* when it goes from the first to the second.

## What changed since revision 2

| r368 | what it said | here |
|---|---|---|
| F1 to F3 | the floor of the backward pass | built as corrected; "Unit U-F" |
| F4 | a moved pattern on the landmark walk loses the test for its needed run: 783 times | the `run` cell of the table: such a pattern does not take the walk. "The two cells" |
| F5 | legal patterns end in an internal error | fixed on the base (K261); its pattern is in the gate |
| F6 | match-here grows with the text where its machine is lost | the one-pass artifact ships without that machine only where today's match-here is a search too. "When the machines do not fit" |
| F7, F8 | the second run did not reach a split's parts; a limit crossed before the fork | both in "When the machines do not fit" |
| F9 | messages of parts that are thrown away | a plan line under [COMPOUND]; not this design |
| F10 to F12 | the owner's page | rewritten; a limit for each named text in "The timing" |
| F13 | checks that cannot fail, a unit too large | four units, each with its own lever. "The units of the feature" |

## Goals

In order; the higher one wins a conflict.

1. **No answer moves.** For every caller: 0 differences against libpcre2, search and match-here, both encodings.
2. **No pattern outside the moved set changes.** For users who do not know this feature: the C of every pattern on the table's other rows is byte-identical.
3. **Match-here never goes from constant to growing with the text.** For a caller who asks position by position, a lost machine would turn a line into a square.
4. **The moved patterns gain on ordinary text** (he was told 0.4 at the median), and every kind of loss is one the owner has been shown with its figure.
5. **`^` is one row, not a case.** For maintainers: no `if` about `^` outside the context row, the scan-choice table and the tree walks beside it.

**Not goals:** line starts (U-B, later); `\G`; start anchors on the character-stepped form; choosing the search from a sample of the user's text (D229's follow-up idea); faster find-all on dense matches.

## Unit U-F: the backward pass stops where the jump landed (BUILT)

Built by lane backfloor with r368's two corrections (code review r371), on lane/landstack10. The contract is the section it adds to tuning.md, "The reverse pass stops where the forward scan started"; the record is `docs/dev/lanes/backfloor_report.md`.

- **What it is.** `rev_floor_of` (src/gen/emit_dfa.c) gives the backward pass its floor by value: where the forward scan started. Both bodies that hold the two passes ask it. The character walk moves its two loop breaks and keeps the caller's own start. U4d-i of `fixcap_design.md` points here.
- **What it did.** 166 byte and 224 utf8 corpus patterns moved. One match at the end of 256 KiB, `\bkey=[a-z]+[^#]*d\b`: 4,481,554 to 25,133. 13 of 236 patterns lose over 5 %, 16 % at most in the corpus and 19 % the worst found, by gcc's choice of registers.
- **Its lever** is `--harness=no-rev-floor`; its rows are S5453 to S5457.
- **What this design needs of it.** Without the floor K199's pattern costs 288 times where one match ends the text (revision 2). With it, no exception to D229 is needed ("The jump rule").
- **What it leaves.** The floor is the FIRST jump. After a hit that led nowhere, a later jump's text is still read back (r371 F1): no loss against today, and a plan item.

## Unit RM-1: two questions and a table (BUILT, lane caretrm)

As in the note. Settled here:

- **Home:** `src/opt/scan_choice.c` with its own header: the table and its walk (the shared first-row walker); the tree-level bound joins it in U-A1. The start-anchor walks, today's and RM-3's, stay in `src/facts/startanch.c` and are declared in a header beside it, as `nfa_width.h` is; no caller writes an `extern`. The driver, the emitter, `compound.c` and selection ask downward.
- **The record:** the winning row, written once to `EngineFit` by the fork, read through `pcrec_scan_choice_of(cx)`.
- **Names:** the askers of `pcrec_nfa_has_bot` split into `pcrec_nfa_has_start_anchor` ("is there one?") and `pcrec_scan_choice_of` ("which scan?"). Two of them are test programs, `tests/core/product_check.c` and `tests/bool_ops/span_check.c`: both ask "which scan?".
- Rows at this unit: `no-anchor`, `any-anchor`. **Gate:** byte identity, corpus and realistic list, both encodings. The trial with the feature denied moves 0 of 6,543 patterns in either encoding (P-1, arm `off`).
- **Checks:** the binding ones the note lists (S1157, S3032, S306, S440), re-aimed where a line moves. New sabotage row: the first row answers for every pattern.
- **Size:** S-M. **Deleted:** `pcrec_nfa_has_bot`.

## Unit RM-3: the split's admission asks the property (BUILT, lane caretrm)

As built: `split_conj[]` rows A1 (the DFA was chosen), A1p (partly anchored; it also declines a request for one attempt, as the old test did) and A1m (not proven empty). "Some way" is asked of the NFA, "every way" of the tree. The tree walk reads a spliced call's body. It does not ask whether a branch can match, so a pattern with a dead branch (`^(?:ab)?\s+\Z|(?!)a?^\b$|\G\z`) may become a split where it was one attempt: 0 of 6,688 real patterns, 8 of 12,000 generated ones, equal answers, accepted (caretrm_report.md, ruling R-3). The walk also stops at the first item that can consume, so an anchor behind an optional item that is itself anchored is not read: `(?:^a)?^b` and `(?:^ab)?^c$` become splits with no dead branch (r380 F2), accepted like the others: a generated shape, equal answers.

As in the note: the DFA was chosen; SOME but not EVERY way to match passes a start anchor; the plain compile is not proven empty. Three conjuncts of `split_conj[]`, declared, not one function.

- **"Some way":** `(?m)^` counts, since it is a start anchor to today's admission. **"Every way":** a new walk, `pcrec_start_anchor_all`, beside `pcrec_start_anchor`: the same recursion with one bit for `^`, `\A` and `\G` together. The old walk keeps the two kinds apart and says "none" for `(?:^|\G)a+`.
- **Gate:** byte identity over the corpus, plus hand patterns: `(?:^|\G)a+`, `^a+|\Gb$`, `a\Gb`, `ab\A`, and for `(?m)^` on the "some" side `(?m)^a|b$` and `x(?m:^)a|b$`. `tests/compound/check_declines.py` joins the gate, its list of declines taken again.
- **Sabotage rows:** the new bit reads `pcrec_start_anchor` (red on `(?:^|\G)a+`); "some" asks `^` without its multiline form (red on `(?m)^a|b$`); the proven-empty conjunct dropped (red on `ab\A`).
- **Size:** S. **Deleted:** the split's test of the compiled body's route and of the plain compile's row name.

## The feature: units U-A1 to U-A4

### The table

First match. Every row but the first concerns a pattern whose NFA holds a start anchor.

| row | asks | scan | `front` | `run` | deny |
|---|---|---|---|---|---|
| `no-anchor` | the NFA holds none | ordinary | by its own rows | by its own rows | - |
| `gstart` | the NFA holds a `\G` | attempt | - | - | - |
| `pinned` | every match begins at the start, or the caller asked for one attempt | one attempt | - | - | - |
| `one-byte-before` | every start after the first follows ONE byte value | attempt, with its jump to that byte | - | - | - |
| `does-not-fit` | this is the second run of a compile whose one-pass machines passed a limit | attempt | - | - | - |
| `ordinary` | the rest | ordinary | the pre-check is asked | a needed run keeps its test | the switch |
| `denied` | always | attempt | - | - | cannot be denied |

A look-behind longer than one character does not take a pattern out of `pinned` (r383 F1): `^\w+(?<=ab)c` searches once, and the ordinary scan would search the whole text. Beside one attempt asked for, the split's new conjunct keeps such a part out, and the emitter declines a one-attempt bound on another scan.

**The two cells.** A moved pattern comes from the attempt scan, which searches the text once a call for the byte or the run every match needs. What that test LOOKS FOR has to survive the move, not only that there is a test. Two places on the ordinary scan would weaken it.

- **`front`: the test is asked.** K249 lets the ordinary scan's own jump stand for the test where the call's first state has that jump. A pattern with `^` on some branches has at least two first states, one at position 0 and one elsewhere, and only one has the jump. K249 left such patterns as they were (its ruling R-2), because for them the test would be a NEW cost. For a moved pattern it is today's cost.
  *How.* `req_proving_scan` reads the cell through `pcrec_scan_choice_of`: where it is set and the machine's first state varies (`pcrec_dfa_needs_seed`), no scan stands for the test. The landmark walk places its own test in front of its loop by the same answer.
- **`run`: a needed run longer than a byte keeps its test, so the pattern does not take the landmark walk.** This is r368 F4 and an INTERIM RULE. The walk states single bytes only (`req_walk_set`), so it looks for one `z` where the attempt scan looks for `zz`, and `dominated` may then drop even that.
  *How.* One conjunct of `lmwalk_conj[]`, `run-test`, before `machine`: the cell is set and the stated run (`pcrec_fact_req_whole_run_stated`) is two bytes or more. The pattern falls to the ordinary scan, whose pre-check is the attempt scan's own, run and all.
  *When it goes.* When K249's third open item lands and the walk tests the whole run, the conjunct and the cell are deleted. That repair is not designed here.
  *What it costs.* On 118 of 492 generated patterns the rule replaces the walk by the ordinary scan. The median pattern's worst text costs the same or less; the largest loss among them goes from 734 to 4.95. Matches back to back are 1.99 against 1.68, and words between matches 1.29 against 1.04 (P-7, byte). No pattern of our lists is touched.

| pattern | text | neither cell | `front` alone (rev 2) | both |
|---|---|---|---|---|
| `(?:^\|,)[^,;]*;` | `ab;`, then 256 KiB with no `;` | 63.4 | 1.00 | 1.00 |
| `(?:^\|x)q[^;]*;` | 16 KiB of `q` | 60 | 1.00 | 1.00 |
| `(?:^\|,)a.*zz` | 64 KiB of `a`, then `,az` | - | 783 | 1.00 |
| `(?:^\|x)[^#]*##(?=;)`, utf8 | `x#a#` repeated, 32 KiB | - | 531 | 1.00 |

(P-6; the first column is revision 2's, on its base.) Nothing asks about `^`; patterns on `no-anchor` keep K249's rulings to the byte.

**`one-byte-before`: any byte value,** not the newline only. Today's attempt scan jumps from one such byte to the next, and a text without the byte costs one `memchr`. With the newline-only test `(?:\A|(?<=/))\.\.` costs 297 times today at 8 KiB and three others 53 to 238 (revision 1's Q-6).
The value is any of 256 under the byte encoding, and one below 0x80 under utf8, where a single byte above it is no character. The walk is given the encoding. Witness: `(?:^|(?<=\xe9))[a-c]+\d` in byte must read `"attempt"`; the trial, which stopped at 0x80 for both, moved it.
The price: `(?:^|(?<=a))[a-c]+\d` stays quadratic, as it is today. It belongs to U-B with `(?m)^a[^q]*q$`.

### The bound: what selection may assume

Selection asks before an NFA exists. `pcrec_scan_choice_bound(cx, root)` asks the table's questions over the tree, in the table's order.

- **It follows a call into its target.** The walk stops at a lookaround, whose body is not the scan's, but the NFA carries a CALLED group's body wherever the group stands. `(?=(\Ga|b)c)(?1)x`, `(?!(\Ga|b)c)(?1)x|z` and `(?<=(\Ga|b))(?1)x` hold a `\G` only there, and the fork finds it.
  Each callee is entered once a walk, so recursion ends. These three, and `(?=(^a|b)c)(?1)x` under the switch, are the check's own test.
- **Which way it may be wrong.** An anchor in the tree and not in the NFA, such as `(?:\G){0}`, makes it say `attempt` where the table says `ordinary`. That is today's answer. The other way is an internal error, asserted on every compile: the bound said `ordinary` and the table `attempt`.
- **Its readers move together.** `forces_attempt_look` and the two walks that write why the VM was chosen all ask `bot_outside_looks` today. All three ask the bound; `bot_outside_looks` is deleted. The trial that moved one of them named the wrong reason.

### The split asks one more question

Since K235 a part that is REFUSED fails the whole compile; only a DECLINED one falls back. A split's start part is a single attempt, which cannot host a look-behind longer than one character, and it says so by refusing: K199's pattern then ends in an internal error.
So `split_conj[]` gains a conjunct, asked before any part is compiled: **no look-behind that only the ordinary scan can host** (`pcrec_look_product_first_lb`). Such a pattern is not split and moves whole. Witness: `(?<=key=)[a-z]+[^#]*d(?:$|^)`; sabotage: the conjunct dropped.

### Which machines take the row

- `ctx_rows[]` gains `present`: every byte. On the character-stepped form U-A keeps today's refusal of a start anchor.
- **The bit is a member of the lowering record,** `NfaLower.present`, set by the fork when the table answers `ordinary`, and handed to EVERY later NFA build of that compile. The builds, found by grep (`pcrec_build_nfa`), and what each does:

  | build | site | takes the bit from |
  |---|---|---|
  | forward, exact and collapsed | the driver, three calls | the fork's own record; the forward NFA is built first, so the fork sets it before the backward build |
  | backward | the driver | the same record |
  | the rev-end walk, both directions | `compile.c`, the marked lowering's literal | copied from the forward NFA's record |
  | the landmark walk's backward machine | `compile.c` | the same |
  | the landmark walk's prefix facts | `lmwalk.c`, which passes a constant record today | a copy of the constant with the bit |
  | a checker's body, two | `dfamemo.c` | the host's record, as the other members are |

- The memo's key compares `NfaLower.look`; it compares `present` beside it. Since a run never holds both kinds of machine this is a defence, tagged like `look`, and has no sabotage row.
- Witnesses for the builds the list of revision 1 missed: `(?:a|^)+b`, `(?(DEFINE)(^d|e))(?1)f`, `(*UCP)(?:^|a)\Bb`.
- `sides_of`: where the machine has the row, its atom answers "no character before"; otherwise the walk's own flag, as today. Backward, "absent on the upcoming side" stays false.
- **The three readers of atom 0** stay as they are. `pcrec_dfa_needs_seed` says "varies", and the entry reads the start table, right everywhere. `pcrec_dfa_boundary_start` says "no", and the entry uses `s0` at position 0. `pcrec_dfa_interior_dead` errs to "not dead", the safe side.
- **The unneeded `#include <string.h>` stays** on proven-empty bodies and splits: leaving it out needs a test about `^`. The movers are named in the gate.

### When the machines do not fit: the compile runs again

Revision 1 put three rows into the ladder, each restoring the ladder's state. That state has grown to over a dozen variables since (the late unroll, the compound state, the size term), and each row had to reset them all.
`compile_fitted` already has the right shape: since K244 a compile refused for its bytes runs again, whole, at another `--tune` position. "No state of an earlier run reaches it."

**The rule.** The first run of a pattern that moved ends as soon as the ladder reaches a row that costs more than the one-pass search is worth. `compile_fitted` then runs the whole compile again with the table's `does-not-fit` bit set. That run is today's compile, byte for byte, its refusals included.

- **"Moved" is asked where the run ends, and has two answers** (r368 F8). The fork recorded the row `ordinary`; or no row is recorded yet, the first NFA was being built, and the bound had said `ordinary`. The second is a limit crossed before the fork: `(?:^|x)a{0,65535}b` and `(?:^|(?<=key=))a{0,65535}b` pass the NFA-state limit there. The driver notes the bound's answer in front of that build and clears it at the fork, so nothing after the fork reads it.
- **Which rows:** a new column of `fit_rungs[]`, `ends_one_pass`.

  | value | rows | why |
  |---|---|---|
  | no | `nomem` | no verdict on the pattern |
  | no | `size-term-trial` | a trial of a smaller unroll factor that fails says nothing about the artifact already found |
  | no | `drop-compound`, `drop-end-mark`, `drop-landmark-walk`, `drop-premul` | they shrink the artifact and keep a one-pass search |
  | held | `drop-anchored` | the search stays one-pass, match-here may not; next point |
  | yes | every other row: `decline-product`, `sel1-collapse`, `sel1-drop`, `unroll-rescue`, `prefilter-collapse`, `decline-dfa-size`, `drop-handoff`, `drop-prefilter`, `drop-islands`, `refuse` | they change the engine, the pre-filter or the VM's program, or give up |

  The ladder's self-check gains: every row states the column.
- **Without its match-here machine the artifact is held, not shipped** (r368 F6, the ruling: a cost that grows with the text is not taken for a constant gain). The machine is lost in two ways: `drop-anchored`, and its own state limit, which passes no row (`build_anchored_dfa`). Either way the run finishes and says so in its `CompileRun`; `compile_fitted` keeps the artifact and runs today's compile.
  **If today's own match-here is a search too** (`RX_DFA_MATCH "search-filter"`, read from the finished compile's record), nothing is lost there and the held artifact ships. **Otherwise today's ships.** No limit is guessed: the second compile is the answer.

  | pattern | today's match-here | ships | one match-here at 1, 16, 256 KiB |
  |---|---|---|---|
  | `(?:^\|x)[ab]*a[ab]{12}c` | one attempt, VM | today's | 145, 145, 145 (rev 2: 24,746 at 256 KiB) |
  | `^a\z\|(?m)(?:^\|x)[ab]*a[ab]{11}\z` | one attempt, VM | today's | 180, 180, 180 (rev 2: 3,670,133) |
  | `(?:^\|\s)\p{L}+\d`, utf8 | a search | the one-pass one | a quarter of today's |
  | the web-firewall rule 942360, utf8 | a search | the one-pass one | a third of today's |

  The last is the pattern that opened [ENG-ABS-CARET]; in utf8 ordinary text costs it 0.35 of today, its worst text 2.45, and its object is 0.83 of today's. Ending every such run, the plain reading of the ruling, would have kept today's search for it in utf8 and gained nothing. It is the only corpus pattern either form touches (P-1).
  A compound's part is not held: it ends, and its compound falls back.
- **The bit reaches a split's parts** (r368 F7). A part is a compile of its own with its own `CompileRun`. The bit travels in the emission request (`PcrecEmitIn`), as `xdeny` does. Witness: `^[ab]{14}a[ab]*c\z|(?m)(?:^|x)[bc]\z`, which without it ships a split that today's compile rejects.
- **The unroll factor.** A moved hybrid stopped by a size limit must not enter the ladder that chooses a smaller factor. That start is no row's `applies` but the driver's own test (`to_ladder`); it asks "moved" itself.
- **The records:** `RunEnd` gains `RUN_ONE_PASS_OVER`; `CompileRun` gains the inputs `one_pass_denied`, which stays set for the `--tune` runs that may follow, and `may_hold`, and the output `lost_match_here`. `CompileRun.again` means two things today, "do not say the notes twice" and "stamp the position asked for". The second run needs the first only, so the field is split.
- **The bit is internal,** a member of `CompileRun`, never the public switch: `rx_info.flags` and the options echo must be today's.
- **The bound on attempts does not move,** since each run has its own.
- **The stamp:** `<PREFIX>_ENGINE_SEL` is what today's compile says, except on a held artifact that ships: its own size retries stand there, so `(?:^|\s)\p{L}+\d` in utf8 reads `size-cap-retry` where today reads `selected` (r385). The trace names the row that ended the first run, or "held" and what shipped. `--list-axes` shows the column from U-A3 on, with the first row that says yes (ruling R-1 of lane caretua2): U-A2 changes no listing.
- **Messages.** "Today's compile" speaks of the artifact. A compile that runs twice can print a thrown-away part's `large artifact` warning beside its own: `(?:^|\s)\p{L}+\d\p{L}+` in utf8 prints 11 lines where today prints 3. Today has the fault in small. The cure is a part's, not this design's: the plan line under [COMPOUND].
- **What was tried** (P-8): 24 patterns by 9 option sets, those of r336, of revision 2 and of r368. 91 compiles fell back and are today's bytes; 53 were not touched; the rest moved. None is refused that compiles today. Under `--engine=dfa` or `--size-cap=refuse` a held artifact may be the only one that fits; today's refusal stands there, since the rule asks for a finished compile to compare with.
- **In time** (r378 finding 5, best of 5): rule 942360, byte 26 to 47 ms, utf8 37 to 191 ms (held, 5.9 times); the `../` rule 5 to 7 ms; the pattern that reads 9 times in instructions 2 to 20 ms; the longest seen, `(?:^|\s)\p{L}+\d` utf8, 63 to 324 ms.
- **The price is compile time:** the first run is wasted, or both are paid for. A pattern that moves and fits: 1.38 of today's compile at the median in byte and 1.26 in utf8, 5.4 at most. One that does not fit: 1.5 to 8.6; in utf8 the two that are held and ship, `(?:^|\s)\p{L}+\d` and the firewall rule, 6.0 and 5.9.
- **A size witness.** `--max-emit-bytes` only raises the limit, so the tests use a reference compiler built with `-DPCREC_MAX_EMIT_BYTES=N`, as `tests/resource` does, beside the utf8 patterns `(?:^|\s)(\p{L}{2,5})\d\p{L}+` and `(?:^|\s)(\p{L}{2,9})\d\w+`, which reach `prefilter-collapse` at the default limits.

### The switch

- **Name:** `-fno-one-pass-caret`, `PCREC_NO_ONE_PASS_CARET`. It names what the caller loses.
- **A public bit** (D195: it can be slower). The first never-used position at the landing (59 today); a freed position would need an `abi` step.
- **No force twin.** The other rows are there because the ordinary scan is wrong for them, too big or slower.
- **What it brings back:** for a pattern that moved, today's C, to the byte. It does not undo U-F's line in a pattern without `^`.
- **Class (tuning.md §1):** ENGINE-SELECTING, answers identical, masked out of `rx_info.flags` like the others of its kind (§2.32, §2.57). Denied, `(?<=key=)[a-z]+[^#]*d(?:$|^)` runs on the VM and can give up on a long text where the default answers.
- **Beside `--engine=dfa`:** a pattern with `^` on some branches and a longer look-behind is now ACCEPTED (today it is refused). With the switch it is refused as today. One CLI row pins the pair.
- **Dial:** no cell (§5.4).

### What the artifact says, and how a user learns of the switch

- **Nothing new is stamped.** `<PREFIX>_DFA_SCAN` and `rx_info.scan` name the search: `"attempt"` tries positions, any other value is a one-pass form (`"unanchored"`, `"cover"`, `"landmark-walk"`, `"compound"` all occur on moved patterns).
- **The guide,** `docs/guide/tuning-and-limits.md`, after "The `-f`/`-fno-` flag family". Proposed text:

> ## A `^` on only some branches
>
> pcrec searches a pattern such as `(?:^|,)[^,\n]*` in one pass over the text: forward to the end of a match, then back to its start. That is much faster where matches are few. Where most of your text lies inside matches, each match is read twice, and trying one position after another can be faster.
>
> Rule of thumb: try `-fno-one-pass-caret` when
> - more than about a quarter of the text lies inside matches: every field of a CSV file, runs of blank lines, or a `.*` that takes in whole lines; or
> - the pattern contains a fixed word or character that is frequent in your text, whether it matches there or not.
>
> The generated file says which search it has: `<PREFIX>_DFA_SCAN "attempt"` tries positions, any other value is a one-pass form; `rx_info.scan` says the same at run time. If the option does not change that line, it does not apply to your pattern. Measure both on your own text. The answers are the same.

**Where the rule of thumb comes from** (P-9: new against today, by the share of the text inside matches):

| pattern, length of a match | 0 % | 1 % | 10 % | 25 % | 50 % | 75 % | 100 % |
|---|---|---|---|---|---|---|---|
| `(?:^\|,)[^,\n.]*;`, 4 bytes | 1.00 | 0.35 | 0.62 | 0.90 | 1.26 | 1.59 | 1.89 |
| the same, 80 bytes | 1.00 | 0.31 | 0.41 | 0.58 | 0.94 | 1.41 | 2.27 |
| `(?:^\|\\\|)\d+`, 3 bytes | 0.30 | 0.33 | 0.59 | 0.96 | 1.46 | 1.86 | 2.19 |
| the same, 81 bytes | 0.30 | 0.31 | 0.40 | 0.57 | 0.94 | 1.45 | 2.22 |
| `(?:^\|\s)foo(?:\s\|$)`, 5 bytes | 1.00 | 2.04 | 2.42 | 2.52 | 2.52 | 2.52 | 2.52 |
| `(?:^\|\s)#\w+`, 5 bytes | 1.00 | 1.65 | 1.87 | 1.92 | 1.94 | 1.94 | 1.94 |

The even point is about 25 % for short matches and 50 % for long ones. For the last two there is none: today jumps from one fixed text to the next. The loss does not need matches: ` foox` repeated costs 1.26, ` #` repeated 1.55. With one hit in several KB it is gone (1.01, r336).
The timing below replaces these figures before the text is published.

### What it does to the moved patterns

54 corpus patterns change their search in each encoding (P-1, P-3, P-10):

| | byte: median (largest) | utf8: median (largest) |
|---|---|---|
| ordinary text, find-all | 0.38 (1.21) | 0.38 (1.16) |
| the worst text found for each, 16 and 256 KiB | 1.27 (3.00) | 1.23 (3.00) |
| match-here, 16 KiB, on ONE text (`x` repeated): the gain side only, see the next point | 0.06 (1.00) | 0.07 (1.00) |
| object bytes | 1.12 (1.62) | 1.22 (2.05) |
| object bytes, 138 short generated patterns | 1.52 (2.33) | 1.64 (2.57) |
| compile, instructions | 1.38 (5.40) | 1.26 (4.57) |
| answers against libpcre2 | 444,454 questions, 0 different | 433,512, 0 different |

- **"Does it match exactly here?" can cost far more than today** (r378 finding 1). Today that call first looks for the byte every match needs and stops where it is absent; the moved artifact starts reading at once and reads to where the body ends. One call at position 1 on a text without that byte, 1, 16 and 256 KiB (`E6/mh.py` over `E6/mh_missing.cells`):

  | pattern, text | today | new | times |
  |---|---|---|---|
  | `(?:^\|x)[a-z]*;` on `x` repeated, byte | 257, 1,697, 24,737 | 13,395, 213,075, 3,407,955 | 52, 126, 138 |
  | `(?:^\|\s)[^;]*;` on blanks, byte | 257, 1,697, 24,738 | 7,287, 114,807, 1,835,127 | 28, 68, 74 |
  | `(?:^\|\W).*[\x{e9}\x{e8}]\d(?:$\|\s)` on `=` repeated, utf8 | 271, 1,711, 24,751 | 17,515, 278,635, 4,456,557 | 65, 163, 180 |

  Both costs grow with the text, so goal 3 holds to the letter; the ratio rises up to about 128 KiB and then stays. A pattern without `^` pays the same today. None of the 54 moved patterns of our lists loses this way in byte (r378); utf8 was not tried. No cure: the test in front is itself the cost where the needed thing is a set (5.2 million instructions on 256 KiB), which is the same test's gain.
- On ordinary text 4 byte and 2 utf8 patterns are more than 5 % slower.
- In utf8 K199's pattern differs from today in one way: today gives up on a long text of near-matches, the new search answers.
- **Outside our lists the losses are larger.** P-7: 540 generated patterns, 492 of which move, with bodies that end in a byte, a run of bytes and a set (r368's second lesson); 30 texts written against each, 16 KiB; the worst three again at 4 and 64 KiB. 180 more patterns with bodies of fixed width lose at most 2.96. The window search (`cover`), which also leaves out a test in front, needs no rule like the walk's: `(?:^|\b)foo` and `(?:^)?ab` cost 1.00 to 1.03 on runs there in part, and `(?:^|\b)foo\d` 1.14.

The kind is the text's MATCH COUNT as the probe records it, not the text's name (r378 finding 2): the earlier rows "back to back", "between words" and "end missing or in part" were each one match over the whole text.

| kind of text | largest, byte | largest, utf8 | example of the largest |
|---|---|---|---|
| one match, or a few | 8.87 | 5.62 | `(?:^\|\W).*=\d(?:$\|\s)` on `=a=a...=7` |
| many long matches (one per 40 to 200 bytes) | 7.59 | 5.10 | `(?:^\|\W).*=\d(?:$\|\s)` on lines of 78 bytes; 7.59 is r378's witness at 64 KiB, the probe\'s own at 16 KiB is 7.49 |
| many short matches | 3.16 | 2.96 | `(?:^\|,)\w+\s[0-9](?:$\|\s)` |
| no match | 3.35 | 3.19 | `(?:^\|x)q[^;]*;(?:$\|\s)` |
| all: the median pattern's worst | 2.31 | 2.63 | 68 and 63 of 492 are over 4, none over 10 |

| the body ends in | median of the worst, byte / utf8 | largest |
|---|---|---|
| a byte | 2.47 / 2.63 | 5.32 / 3.84 |
| a run | 1.87 / 1.95 (revision 2: 4.00 in byte) | 4.95 / 4.82 (revision 2: 733 in byte) |
| a set | 2.63 / 3.42 | 8.87 / 5.62 |

- **None grows with the text:** 0 of 2,952 cells in which the ratio at 64 KiB is over 1.1 times that at 4 KiB and is a loss.
- **The cause,** read in the emitted C and checked by taking out one thing at a time (D233, P-11). For the largest, 8 instructions a byte today and 71 here:
  - 22 are the start state's search for a needed byte, one library call at every false start;
  - 24 are the backward pass over the same match;
  - 25 are the forward loop, against today's 8, because it asks at every byte whether the state is the start, is near the end of the text, accepts or is dead. Today's loop jumps from one state's code to the next, and the place in the code answers those questions.

  The other kinds divide the same way: `(?:^|x)[a-z ]*zq(?:$|\s)` 40 = 7 + 15 + 18 against 8.3; blank lines 43 = 10 + 15 + 18 against 9; a CSV file 46.6 = 0 + 13.8 + 32.8 against 27.5. A pattern without `^`, `(?:\b|\W).*=\d(?:$|\s)`, costs 50 a byte on that text on main today: the moved pattern pays what the ordinary scan's patterns pay.

### Gate, checks, sabotage

- **Contract:** a pattern with `^` on some branches gives today's answers from a one-pass search, or today's artifact where that search is wrong for it, does not fit or is denied.
- **Gate:** byte identity on every row but `ordinary`. The movers are named: 54 corpus patterns in byte and 54 in utf8 change their search; 3 and 18 more change inside a split or on a proven-empty pattern; under `--engine=vm` a pattern with a longer look-behind changes its `<PREFIX>_ENGINE_WHY`, since the look-behind no longer forces the VM; 31 and 17 gain an unneeded `#include` line only. `\w$|^x\s\b$|\s$` compiles (K261's pattern, which an unfixed base refuses once it moves). No `abi` step (D207); a public bit is added, which is a line in CHANGELOG and lib/pcrec.h.
- **Answers:** `E5/orc.py` becomes an opt-in check; a sample of its patterns lands as `.rxt` rows. Its control is the build whose `pinned` row forgets the caller's one attempt, red on K199's pattern.
- **The corpus under the switch:** `make test-axes` picks the flag up from `axes.def`.

| new sabotage row | caught by |
|---|---|
| `present` answers for atom 0 as well | `.rxt`, `(?:^\|b)[a-c]+\d` at 0 |
| `sides_of` ignores the row | the same, find-all |
| one build is handed a record without the bit | the three witnesses under "Which machines", one row each |
| the bound does not follow a call | `(?=(\Ga\|b)c)(?1)x`: internal error |
| the bound without the one-attempt question | match-here of `(?<=key=)[a-z]+[^#]*d(?:$\|^)` on `key=ad` at 4 |
| the split without its new conjunct | the same pattern: internal error |
| `one-byte-before` tests for the newline only | `(?:\A\|(?<=/))\.\.` must read `"attempt"` |
| its walk stops at 0x80 in byte | `(?:^\|(?<=\xe9))[a-c]+\d` must read `"attempt"` |
| the `run` cell cleared | the same file, two new cells: `(?:^\|,)a.*zz` on `a` repeated and `,az`; `(?:^\|x)[^#]*##(?=;)` in utf8 on `x#a#` repeated |
| the `front` cell cleared | a new cell in `tests/litscan/needed_level.py`: `(?:^\|,)[^,;]*;`, one match then a tail; and `(?:^\|x)q[^;]*;` |
| `ends_one_pass` false, one row each for `sel1-collapse`, `decline-product`, `prefilter-collapse`, `decline-dfa-size`, `refuse` | byte comparison with the switch's artifact on P-8's patterns |
| the match-here machine's state limit does not hold the run | one match-here of `(?:^\|x)[ab]*a[ab]{12}c` at two lengths: the count must not grow |
| the held artifact always ships | the same |
| the held artifact never ships | `(?:^\|\s)\p{L}+\d` in utf8 must not read `"attempt"` |
| the bit does not reach a part | `^[ab]{14}a[ab]*c\z\|(?m)(?:^\|x)[bc]\z` must read `"attempt"` |
| the bound's answer is not noted before the fork | `(?:^\|x)a{0,65535}b` must read `"attempt"` |
| the second run without the bit | P-8's patterns, which must compile: that run ends as the first did, with no artifact and no message |

- **Existing rows and pins that move:** the note's list (S1160 re-aimed; S3794, S4193, S341, S4022, S4428, S71; `tests/core/start_readers.tsv`; the start-set manifests and the rxtsource counts); the attempt-look section of `tests/core/run_core_tests.sh`. The 18 sabotage rows aimed at `fit_rungs[]` move by a column, not by a row.
- **Spec, same change.** A new tuning.md section for the switch and its row in §2¶4. Sentences that say a `^` pattern has no one-pass search: §2.15¶2, §2.32 row 2, §2.46¶2, §3's reading of `"attempt"`. limits.md §3.3.3¶3 (the row for states behind a start anchor) and §8.4 (the second run). match_api.md where it reads `"attempt"` as "a `^`-bearing pattern". cli.md's option list.
- **Size and order:** four units, next section.
- **Deleted:** `bot_outside_looks`; the "attempt because it holds `^`" branch of the driver; the reverse builder's assertion that no such machine exists (replaced by "none without the row").

### The units of the feature

r368 F13: with the row denied by default, a check that runs the default runs today's code. So each unit brings a test-only lever, and its checks and sabotage rows run under it. The levers are harness levers (`--harness=NAME`), as `run-choice` is, and reach a split's parts.

| unit | what it holds | its lever | what the lever makes visible | gate | size |
|---|---|---|---|---|---|
| **U-A1, the bound** | the table's questions `gstart`, `pinned`, `one-byte-before` as rows, with `ordinary` denied; `pcrec_scan_choice_bound` and its three readers; `bot_outside_looks` deleted | `--harness=scan-choice`: a record lever. It writes to stderr the row the bound foresaw and the row the table took, both read before the denial | the comparison itself runs on every compile (an internal error when the bound said `ordinary` and the table `attempt`). The check reads named patterns' rows, the called groups with `\G` among them | 0 movers | M |
| **U-A2, the second run** | `RUN_ONE_PASS_OVER`, the `ends_one_pass` column, the held artifact, the bit in `CompileRun` and in the emission request, the notes field split. "Moved" is the lever's answer alone. `--list-axes` and every other dump stay as they are | `--harness=first-run-over`: every compile's first run counts as a one-pass run | the second run must give the default's artifact to the byte. Tried over the corpus: 6,543 patterns in each encoding, byte-identical; the first run was ended or held for 25 byte and 37 utf8 patterns that compile, by 6 rows of the column and by both ways of losing the match-here machine | 0 movers | M |
| **U-A3, the row** | `present` in `ctx_rows[]` and in the lowering record; the second run's two questions that need the row (the bound's noted answer and its clearing, `to_ladder`'s "moved"); the two cells; the split's new question; the `ordinary` row, denied; the `ends_one_pass` column in `--list-axes`. **Condition (r383 F2, ruled):** a pattern that is one attempt today stays one attempt: `pinned` asks `pcrec_start_anchor_all`, and a branch that cannot match is no way to match if the machine agrees (`(?<n>^a){0}(?&n)b`, `^abc\|(?!)x`); whatever remains is named and goes to the owner before U-A4 | `--harness=one-pass-caret`: the row is taken | all of "Gate, checks, sabotage" runs under it, answers and timing included | 0 movers without it; the named movers with it | L |
| **U-A4, on** | the default turned, the public switch, spec, guide, pins | the switch itself, and `make test-axes` over it | the arm without it is now the control | the named movers | S-M |

**U-A1's first commit** (r380 F3, F4; 0 movers):
- The table's rows get one input record (the NFA or the tree, and `Ctx`): `applies(const Nfa *)` cannot carry `pinned`, `one-byte-before`, `does-not-fit` or `ordinary`, and the bound asks the same rows of the tree. It changes `PcrecScanRow`, `pcrec_scan_choice` and both test callers. Also: `tests/core/product_check.c` asks after the NFA is wrapped, the header says before.
- A standing check of the "every way" walk, before a false yes can cost a match: `pcrec_start_anchor_all` true and `pcrec_dfa_interior_dead` false on the attempt machine is an internal error. Controls: `(?:^a)?b$` (an optional item does not count) and a witness for a linked call (not read), where selection asks before or after the links are set.

**U-A1 as built** (lane caretua1, 2026-12-25):
- `pinned` asks no look-behind conjunct (r383 F1; the unit as first built did, and read `^\w+(?<=ab)c` as `ordinary`, against the trial).
- `one-byte-before` takes EXACTLY one byte value over all ways into the pattern. None at all (`^abc` in a pattern the row above did not take) is "no". A linked call's body is not read, so such a pattern reads `ordinary`.
- The bound enters the left operand of `&`, as the NFA carries it; `bot_outside_looks` stopped there. `src/opt/span.c` leaves no anchor in one today.
- The one visible change: a `^` or `\G` that stands only in a group called from outside its lookaround is seen. `(?<=bb)c(?1)(?=(^a|b)c)` under `--no-captures` names the look-behind at 0 as what needs the VM, no longer the lookahead at 12. The engine and the code are the same. The text is not always the nearest reason: where the group is never called from live text, or is called only from a `{0}` or an unused `DEFINE`, the look-behind is named although the machine holds no `^` (r383 F4; the allowed direction, as `(?:^){0}` is).
- The comparison is made on the row wanted and on the row taken: while `ordinary` is denied only the first can see a wrong forecast among the anchored rows.

U-A1 needs RM-1. U-A2 needs nothing and can land first or beside it: it lands with "moved" answered by its lever alone. The bound's note in front of the first NFA, its clearing at the fork and the `to_ladder` question need the bound and the row, and are U-A3's. U-A3 needs both and RM-3. The timing stands between U-A3 and U-A4.
What a unit cannot show alone: under U-A2's lever the held artifact and today's are the same, so the rows "always ships", "never ships", "does not reach a part" and "before the fork" wait for U-A3's lever and land with it.

**U-A3 as built** (lane caretua3, 2026-12-26; behind `--harness=one-pass-caret`, off):
- The table has one more row, `does-not-fit`, in front of `ordinary`: the second run of a compile whose one-pass machines passed a limit. The deny of `ordinary` is a function (the lever today, the switch in U-A4).
- **One attempt stays one attempt** (r383 F2). `pinned` asks `pcrec_start_anchor_all`. Where only the machine can tell (`^abc\|(?!)x`), the forward machine is walked from every start but the one at 0; if none reaches an accept, the first run ends (`one-attempt`) and today's compile answers.
- The split's new conjunct is `A1h`: a part whose look-behind the ordinary scan cannot host is not split off.
- What a compile says is collected with its artifact and printed once, for the one that ships. A split's part hands its text to the shell, and on a moved pattern a part that is thrown away says nothing. Today's compile still prints the notes of parts it throws away ([COMPOUND]'s plan line): the output without the lever may not move here.
- **The price tables hold** (built compiler against U-A1's): every named text, match-here cell and object size to the last digit shown; the 54 patterns 0.38 (1.21) and 0.38 (1.17) on ordinary text, worst text 3.00 in both encodings. One of the 54 no longer moves: `(?(DEFINE)(?<g>\Aa))x?(?&g)`, one attempt.
- **A loss P-7 did not reach: the search from the end** (`rev-end`). It asks for no needed-byte test in front (K249 ruled that for every pattern), so a text that is the pattern's tail over and over, without the needed byte, is read back to its start: `(?:(b\|c)\|^\b)*ba{1,3}.*+$` on 64 KiB of `,a` costs 1,179,808 instructions, today 6,325 (187 times). P-7's 540 patterns hold none: a plain body with `$` is split today and reads from the end already, at the same cost (`(?:^\|,);[a-z]*$`: 13 a byte before and after). Tried: the test kept in front brings the worst such text from 148 to 1.02, and ordinary text from about 0 to 1.00 of today's. U-A3 left it so.
- **That loss is closed: `rev-end` is declined for a moved pattern that states a needed byte or run** (review r385 F1, ruled; lane caretua3fix). One conjunct in the row's own predicate (`rev_end_drops_test`): the `front` cell of the table is set, and the pattern has a needed byte or a needed run. The pattern then takes the forward search with today's test in front. Nine patterns (the review's seven, the one above, and one with a caseless run only), on their own tail repeated: 37 to 187 times today's instructions before, 1.00 now; the one with a match at the end, `(^\|\s)ERR(?:\w+\s)*=\z`, 1.22 at 4 KiB and 1.03 at 64 KiB. What it gives up: on ordinary text these patterns cost 0.01 to 1.00 of today's, where they cost 0.00 to 0.03 (`(?s)(?:^\|\n)BEGIN(.*)$` 48). A pattern with no needed byte, `(?:^\|\s)(\w+)$`, still reads from the end. In UTF-8 the decline can cost the whole gain: K249.
- **A split's part is asked for its WHOLE pattern** (review r386 F1; lane caretua3end). The test that would be lost is the whole pattern's: `^x\|\n(?m:^)a$` states no needed byte, so its part `\n(?m:^)a$`, which needs an `a`, has none to lose. As first built the part's own `a` declined `rev-end`, the split fell, and the pattern cost 0.36 where it had cost 0.00; it is 0.00 again. "Never in a part" would be too wide: `^#x\|\n(?m:^)#\w+$` needs a `#` on both branches, and its split without the test costs 136 times today's instructions on `a` repeated; with the whole pattern asked it stays one forward search, 1.00. The walk hands the answer to the part (`PcrecEmitIn.whole_needs`). S5561, S5562.
- **The `present` row turns on no class-context bound** (r385 F4). `clsctx` sets the D11 bound, for an accept that varies with the NEXT byte. No forward machine asks `present` of the next byte, and the reverse machine's one varying accept is in its by-class table. As first built the row turned the bound on, which only moved the place where an accept is noted. Without it: 0 wrong answers (3,260 generated patterns, 60 or 40 texts each, and the corpus movers, both encodings); ordinary text of the 54 at the median 0.36, was 0.38. Matches over the whole text move both ways: `(?:^\|x)[a-z]+[0-9]` 3.87, was 3.37 (gcc loads two table addresses inside each loop that it held in registers before; the C a byte runs is the same), `(?:^\|foo)\w+@\w+` 2.87, was 3.75. Of the page's figures one rises: the largest growth of a short pattern in utf8, 2.68 times (`(?:^\|x)\w+@\w+`), was 2.57: each forward loop notes the accept in two places instead of one, and that function is in the object three times.

**U-A4 as built** (lane caretua4, 2026-12-27):
- The deny of `ordinary` is a cell of the table (`deny`, a public bit), read by the table's walk and by `--list-axes`, whose new axis `scan-choice` lists the seven rows. The bit is 60: 26 of the 64 positions were free, 25 are now.
- `--harness=one-pass-caret` stays as a trace: it prints how a first run ended and moves no byte. Every check whose control was "without the lever" has the switch as its control.
- **Movers, of 6,879 corpus patterns** (6,297 compile in byte, 6,371 in utf8, captures on): 124 and 125; captures off 134 and 135; `--engine=dfa` 108; `--engine=vm` none. 97 in each encoding change their search; 27 and 28 (32 and 33) are splits that gain an unneeded `#include` line only. Denied, every compile is the compiler's before the unit, to the byte, messages and exit codes included; by default it is that compiler's under its lever.
- **No `abi` step** (D207): no interface or scaffolding byte moves, only which search a pattern gets; 122 stays the next number.
- **The guide's share is a tenth, not a quarter.** The night's find-all cells at 4 KiB, by the share of the text inside matches: under 5 % the median is 0.38 to 0.40 on the listed patterns; from 10 to 40 % 36 cells, median about 1.6 (the four of listed patterns 0.7); over half 334 cells, median 1.8.
- **The look before a repeated library call (D243) is not in this unit.** Every such call is written by the search-code kit; the request is in the lane's report.

**U-A3 also owes** (built; r382 findings 3 and 4, ruled):
- "Moved" is asked where it is used (`build_anchored_dfa`, the landing, the two rescue sites, `lost_match_here`). U-A2 asks "is this a one-pass run" once, at the head of `compile_driver` and as each `Ctx` is made: right for the lever, too early for the row, where "moved" is known only at the fork. A compile that never moved would else end or be held. `run_is_one_pass` stays the one question.
- What a compile SAYS belongs to the artifact that ships. A size warning or drop note is kept with the artifact it describes and said once, for the shipped one, never for the one thrown away. Today a held artifact and today's are equal, so no message is wrong yet.

## The jump rule (D229 addendum 1)

**With U-F built, no exception is needed.** Where the jump's place is known, it is the floor. Revision 2 measured 75 patterns on texts written for this loss: the largest went from 290 to 2.66, none over 4 (P-5, E5). On the present base K199's pattern: 2.37 on a match that covers 64 KiB, no growth, and no give-up.
So the first half of his ruling holds and no exception is built.

## The timing that decides the landing

**Run on the figures first** (r336 F4). `E6/verdict.py` is the table: the same script reads the instruction figures now and the timed cells later. No limit was set or moved to let a figure pass; what is over a limit goes to the owner by name. The backward pass's floor has left the table: it is built and judged at its own landing.

**Where each limit comes from**

| limit | value | source |
|---|---|---|
| any loss, before he has answered | 1.03: noise, replaced by the band the twin pair measures | D208 addendum 4 |
| a NAMED text, after his answer | its OWN figure times 1.25: CSV of short fields 1.84; quoted CSV 1.80 byte, 3.22 utf8; blank lines 4.77; one call on ` foo ` 2.44, on `ab,cd` 1.61 | his page (r368 F10: a CSV shown at 1.8 must not be allowed 11) |
| any other text, after his answer | the largest figure of its KIND, in ITS encoding, times 1.25. A kind is the text's match count (none; one or few; many long; many short), or ordinary, listed worst, match-here | his page, which names the quarter (r378 findings 2, 3) |
| the gain on ordinary text | the median he was told, 0.38, times 1.25 | D229 |

The quarter is this lane's choice: a table walk and a computed jump differ in time per instruction. Its consequence is a message to him, not a refusal.

**Verdict, first match**

| # | if | then |
|---|---|---|
| V1 | a control is outside its band, or a deciding cell is void | no verdict; the run is repeated |
| V2 | a named text is over its limit | to the owner, by the text's name |
| V3 | another cell is over the limit of its kind | to the owner, by kind |
| V4 | the median of the ordinary cells is over its limit in one encoding | to the owner: the gain he was told of is not there |
| V5 | otherwise | lands |

**What the script says today**

Before his answer: V2 fires with 16 cells and V3 with 2,239 of 3,683 (one cell a pattern and kind, the kinds by match count, and the three match-here witnesses); the ordinary median is 0.38 in both encodings (limit 0.47). These are the known figures over a limit, and they go to him now, on his page, not after the timing.
With `--answered`, no row but V5 fires. That is so by construction on the figures he is shown, and it is all the run can prove: the table can pass, and each of V1 to V4 was seen to fire on a planted cell.

**Arms.** T1 main with U-F; T2 with the feature under U-A3's lever; T2n is T2's compiler without the lever. The kit's vector forms are off (the default). A second set with them on is reported and decides nothing (D210).

**Cells.** Find-all over 256 KiB, byte and utf8, except where said. The kind of a timed loss cell is read off its match count, as `E6/loss.py` does (none; one, under a match per 200 bytes; long, one per 40 to 200; short, more often), not off its row below.

| kind | patterns | texts |
|---|---|---|
| ordinary | all 54 movers of each encoding: V4 is their median | our specification, C source, a log file |
| listed worst | the 54 | each one's worst text of P-3 |
| one match, or a few | `(?:^\|\W).*=\d(?:$\|\s)`; `(?:^\|\s).*(?:;\|$)`; `(?:^\|\n)\s*(?:\n\|$)`; `(?:^\|,)"[^"\n]*"` | one match over the text; blank lines; quoted CSV fields of 80 bytes |
| many short matches | `(?:^\|,)\w+\s[0-9](?:$\|\s)`; `(?:^\|,)[^,\n]*`; `(?:^\|\\\|)\d+` | matches back to back; a CSV file; 5 to 100 % for the rule of thumb |
| matches between words | `(?:^\|x)[a-z ]*zq(?:$\|\s)`; `(?:^\|\s)#\w+`; `(?:^\|\s)foo(?:\s\|$)` | matches between words, kind by their count; the fixed text without a match |
| no match | `(?:^\|,)[^,;]*;`; `(?:^\|x)q[^;]*;`; `(?:^\|\W)\w+@\w+(?:$\|\s)` | the end of the pattern missing or there in part |
| match-here | the three of `E6/mh_missing.cells` | one call at position 1 on a text without the needed byte, 1, 16 and 256 KiB |
| many long matches | `(?:^\|\W).*=\d(?:$\|\s)`; `(?:^\|x).*=\d(?:$\|\s)` | lines of 78 bytes, each a match |
| short calls, V2 | `(?:^\|,)[^,\n]*` on `ab,cd`; `(?:^\|\s)foo(?:\s\|$)` on ` foo ` | one call each, a million times |
| a needed run (F4) | `(?:^\|,)a.*zz`; `(?:^\|x)[^#]*##(?=;)` | the run there in part, over and over |

**Method.** An owner-cleared window, through the box queue. One pinned core; arms interleaved; 9 rounds; the median of the rounds' ratios. The C is built once per arm by the same gcc at `-O2`.

**Controls (V1).** The twin: T1 built and linked a second time, elsewhere in the program; its band is the run's noise, and a band wider than 0.97 to 1.03 is outside. T2n has T1's search text and must lie in the band: the switch reaches the code. T1 over twice the text must read 1.9 to 2.1, asked of `(?:^|,)x` on ordinary text, which is linear.
A cell whose twin is outside is run once more, then void. Every cell of V2, and the largest of each kind, is a deciding cell.

No limit is adjusted after the data. The guide's rule of thumb takes its shares from the 5 to 100 % cells, wherever they fall.

## Order

| # | unit | size | needs | what it changes for users |
|---|---|---|---|---|
| - | U-F, which is also U4d-i | S | BUILT, lane backfloor | one line in some searches that jump to a fixed text |
| 1 | RM-1 | S-M | his answer | nothing |
| 2 | RM-3 | S | RM-1 | nothing |
| 3 | U-A1, the bound | M | RM-1 | nothing |
| 4 | U-A2, the second run | M | - ; may go beside 1 to 3 | nothing |
| 5 | U-A3, the row, under its lever | L | 2 to 4 | nothing |
| 6 | the timing | - | 5, a cleared window | - |
| 7 | U-A4, on | S-M | 6's verdict | the feature |

**The go list** (D191 addendum 2: the clean-ups are listed). With identical output: RM-1 (one question split in two, with a table); RM-3 (the split asks the property); U-A1 (one bound for three askers, `bot_outside_looks` deleted); U-A2's split of `CompileRun.again`. With identical output until a lever: U-A2's second run, U-A3's row. Then the timing, and U-A4.
**Fail-fast census** (done, P-1 and P-3): 54 of 6,543 patterns move in each encoding. On ordinary text 36 of the 54 cost half or less, 8 gain less and 10 do not gain (4 of them lose over 5 %). Movers expected per unit: RM-1, RM-3, U-A1, U-A2: none. What stops U-A3: a mover outside the named list.
**Lane k262** touches one place of this design. It moves the needed-run test of some hybrids behind the scan, where the scan already proves the test (`scan_proves_needed`), and `req_handoff_applies` declines there. It reads which locate row won and the attempt bound, not the `front` cell, so nothing is circular. A hybrid that moves is no longer a single attempt, so its test stays in front unless the window search was chosen. Its diff applies to the trial with line offsets only; U-A3 runs its two cell checks again on whatever has landed.
Later, each on its own event: the set of every character on the character-stepped form, after U-A4; U-B with RM-4, on the owner's `line-start-go`. U-B also takes the non-newline members of `one-byte-before`.
The note's "Corrected elsewhere at landing" list stands. With the floor, K199's entry adds that the pattern's cost on one match at the end is cured; that sentence lands with U-A4, which moves the pattern.

## The standing questions of docs/design

1. **Regime.** Relevant. Everything here is instructions, single calls and find-all on one box. A table walk and a jump to a computed label differ in time per instruction, so ratios can shift either way; that is why the timing decides. Short calls are a regime of their own: ` foo ` with `(?:^|\s)foo(?:\s|$)` costs 555 instructions against 227.
2. **Independent control.** Relevant. Answers are held against libpcre2, which shares nothing with pcrec, and the check was seen to fail (revision 2, the floor one byte late: 157 of 166 red). Costs are held against today's compiler, which is what is being compared. The loss probe's 540 patterns were written by this lane to provoke losses the corpus does not show. Revision 2's missed a loss of 783 because no body ended in a run; r368's critic found it. Beside that one, r336's and r368's critics wrote 650 others and found 8.3 and 6.66 where this lane found 8.87. None is a proved bound.
3. **What moves on regeneration.** Relevant. The design holds one calibrated number, the guide's "about a quarter"; it comes from one box's figures and is measured again when the one-pass scan's emitted loop changes shape. `req_use` reads the byte-rate prior, so a new prior can change which patterns ask the pre-check; that moves program text and strategy pins, and is no `abi` event.

## Not run

- Any timing; `make test`; `make test-axes`; a mech row.
- Built differently in the trial: `present` is on `Ctx` and not in the lowering record; the cells, `may_hold` and the levers are test variables; the bound does not follow a call (the `\G` witnesses were compiled and take today's scan by the table); the byte test stops at 0x80; the notes field is not split.
- The two record levers of U-A1 and U-A2 as `--harness` rows: tried as test variables only.
- RM-3's walk for `(?:^|\G)a+` and `^a+|\Gb$`: the trial turns both into splits.
- A cure for the start state's search at every false start (22 of the largest loss's 71 instructions a byte). It would serve every pattern of the ordinary scan and belongs to the search kit, not to this design.

## Commands

`B` = `/var/tmp/pcrec-pcrec/scratch/caretdesign3/bin` during the lane: `old` = lane/landstack10 at 6cc00e993; `off` = the trial with the row denied; `rev2` = the trial with revision 2's rules; `new` = with revision 3's; `held` = `new` with the held artifact, which is this design; `endall` = the row denied and every first run treated as a one-pass run.
The trial is that base plus, in this order, `caretarch2_evidence/feature_patch.py`, `E5/r332_fixes.patch`, `E6/front_patch.py`, `E5/rerun_patch.py`, `E5/rungs_patch.py`, `E6/rev3_patch.py`, `E6/held_patch.py` (and `E6/endall_patch.py` for the last arm). Outputs are in `E6/results/`.

| probe | command | output |
|---|---|---|
| P-1 | `E6/sweep.py`, arms `off`, `rev2`, `new`; `E6/same.py B ENC new held` | `sweep_*`, `same.txt` |
| P-3 | `E5/price.py old new SWEEP ordinary OUT`; `held` for the firewall rule | `price54_*.tsv`, `price_held_utf8.tsv` |
| P-5 | revision 2's `E5/jump.py`, not run again | `E5/results/jump_byte.txt` |
| P-6 | `E5/cells.py B old,rev2,held < E6/named.cells`; `named2.cells`, `cover.cells` | `named.txt`, `named2.txt`, `cover.txt` |
| P-7 | `GROW=1 E6/loss.py B OUT ENC old held`; again with `FIXED=1` (since r378; revision 2's columns are from the run at 587da0bf4, `old rev2 new`) | `loss_*`, `loss_fixed_*` |
| P-8 | `E6/limits.py B old held`; `E6/ctime.py`; `E6/mh.py B old held < E6/mh.cells`; `E6/endall.py B ENC` | `limits.txt`, `ctime.txt`, `mh_held.txt`, `endall.txt` |
| P-9 | `E5/share.py old held`; `E6/size.py B ENC old held` | `share.txt`, `size.txt` |
| P-10 | `E5/orc.py old new ENC --file SWEEP ordinary`; `held` with `E6/held_witnesses.tsv` | `orc_*.txt` |
| P-11 | `E6/cause.py B old held` | `cause.txt` |
| P-12 | `E6/mh.py B old held < E6/mh_missing.cells` | `mh_missing.txt` |
| - | `E6/verdict.py`, `--answered` | `verdict.txt`, `verdict_planted.txt` |
