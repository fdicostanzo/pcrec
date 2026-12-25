# `^` on some branches, on the ordinary scan: design
STATUS: DRAFT rev 3 (lane caretdesign3, 2026-12-25), after review r368. Unit U-F is BUILT (lane/backfloor; D208 addendum 10). The feature has no build go: the owner sees his page first (D228), `docs/dev/lanes/caretdesign3_owner.md`.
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

## Unit RM-1: two questions and a table

As in the note. Settled here:

- **Home:** `src/opt/scan_choice.c` with its own header: the table and its walk (the shared first-row walker); the tree-level bound joins it in U-A1. The start-anchor walks, today's and RM-3's, stay in `src/facts/startanch.c` and are declared in a header beside it, as `nfa_width.h` is; no caller writes an `extern`. The driver, the emitter, `compound.c` and selection ask downward.
- **The record:** the winning row, written once to `EngineFit` by the fork, read through `pcrec_scan_choice_of(cx)`.
- **Names:** the askers of `pcrec_nfa_has_bot` split into `pcrec_nfa_has_start_anchor` ("is there one?") and `pcrec_scan_choice_of` ("which scan?"). Two of them are test programs, `tests/core/product_check.c` and `tests/bool_ops/span_check.c`: both ask "which scan?".
- Rows at this unit: `no-anchor`, `any-anchor`. **Gate:** byte identity, corpus and realistic list, both encodings. The trial with the feature denied moves 0 of 6,543 patterns in either encoding (P-1, arm `off`).
- **Checks:** the binding ones the note lists (S1157, S3032, S306, S440), re-aimed where a line moves. New sabotage row: the first row answers for every pattern.
- **Size:** S-M. **Deleted:** `pcrec_nfa_has_bot`.

## Unit RM-3: the split's admission asks the property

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

One pattern is taken out ahead of `pinned`: a look-behind longer than one character can be hosted by the ordinary scan only, so such a pattern goes to `ordinary` although the caller asked for one attempt. That is a conjunct of `pinned`, not a row.

**The two cells.** A moved pattern comes from the attempt scan, which searches the text once a call for the byte or the run every match needs. What that test LOOKS FOR has to survive the move, not only that there is a test. Two places on the ordinary scan would weaken it.

- **`front`: the test is asked.** K249 lets the ordinary scan's own jump stand for the test where the call's first state has that jump. A pattern with `^` on some branches has at least two first states, one at position 0 and one elsewhere, and only one has the jump. K249 left such patterns as they were (its ruling R-2), because for them the test would be a NEW cost. For a moved pattern it is today's cost.
  *How.* `req_proving_scan` reads the cell through `pcrec_scan_choice_of`: where it is set and the machine's first state varies (`pcrec_dfa_needs_seed`), no scan stands for the test. The landmark walk places its own test in front of its loop by the same answer.
- **`run`: a needed run longer than a byte keeps its test, so the pattern does not take the landmark walk.** This is r368 F4 and an INTERIM RULE. The walk states single bytes only (`req_walk_set`), so it looks for one `z` where the attempt scan looks for `zz`, and `dominated` may then drop even that.
  *How.* One conjunct of `lmwalk_conj[]`, `run-test`, before `machine`: the cell is set and the stated run (`pcrec_fact_req_whole_run_stated`) is two bytes or more. The pattern falls to the ordinary scan, whose pre-check is the attempt scan's own, run and all.
  *When it goes.* When K249's third open item lands and the walk tests the whole run, the conjunct and the cell are deleted. That repair is not designed here.
  *What it costs.* @@RUNCOST@@

| pattern | text | neither cell | `front` alone (rev 2) | both |
|---|---|---|---|---|
| `(?:^\|,)[^,;]*;` | `ab;`, then 256 KiB with no `;` | 63.4 | 1.00 | 1.00 |
| `(?:^\|x)q[^;]*;` | 16 KiB of `q` | 60 | 1.00 | 1.00 |
| `(?:^\|,)a.*zz` | 64 KiB of `a`, then `,az` | - | @@W1@@ |
| `(?:^\|x)[^#]*##(?=;)`, utf8 | `x#a#` repeated, 32 KiB | - | @@W2@@ |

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
  | the web-firewall rule 942360, utf8 | a search | the one-pass one | @@WAF@@ |

  The last is the pattern that opened [ENG-ABS-CARET]. Ending every such run, the plain reading of the ruling, would have kept today's search for it in utf8 and gained nothing. It is the only corpus pattern either form touches (P-1).
  A compound's part is not held: it ends, and its compound falls back.
- **The bit reaches a split's parts** (r368 F7). A part is a compile of its own with its own `CompileRun`. The bit travels in the emission request (`PcrecEmitIn`), as `xdeny` does. Witness: `^[ab]{14}a[ab]*c\z|(?m)(?:^|x)b\z`, which without it ships a split that today's compile rejects.
- **The unroll factor.** A moved hybrid stopped by a size limit must not enter the ladder that chooses a smaller factor. That start is no row's `applies` but the driver's own test (`to_ladder`); it asks "moved" itself.
- **The records:** `RunEnd` gains `RUN_ONE_PASS_OVER`; `CompileRun` gains the inputs `one_pass_denied`, which stays set for the `--tune` runs that may follow, and `may_hold`, and the output `lost_match_here`. `CompileRun.again` means two things today, "do not say the notes twice" and "stamp the position asked for". The second run needs the first only, so the field is split.
- **The bit is internal,** a member of `CompileRun`, never the public switch: `rx_info.flags` and the options echo must be today's.
- **The bound on attempts does not move,** since each run has its own.
- **The stamp:** `<PREFIX>_ENGINE_SEL` is what today's compile says. The trace names the row that ended the first run, or "held" and what shipped, and `--list-axes` shows the column.
- **Messages.** "Today's compile" speaks of the artifact. A compile that runs twice can print a thrown-away part's `large artifact` warning beside its own: `(?:^|\s)\p{L}+\d\p{L}+` in utf8 prints 11 lines where today prints 3. Today has the fault in small. The cure is a part's, not this design's: the plan line under [COMPOUND].
- **What was tried** (P-8): @@P8@@
- **The price is compile time:** the first run is wasted, or both are paid for. @@CT@@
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
| the worst text found for each | 1.27 (3.00) | 1.23 (3.00) |
| match-here, 16 KiB | 0.06 (1.00) | 0.07 (1.00) |
| object bytes | 1.12 (1.62) | 1.20 (2.05) |
| compile, instructions | 1.39 (5.59) | 1.27 (4.82) |
| answers against libpcre2 | 444,454 questions, 0 different | 443,682, 0 different |

- On ordinary text 4 byte and 2 utf8 patterns are more than 5 % slower. Objects grow more outside our lists: r336's 149 short patterns by 1.58 at the median and 2.29 at most.
- In utf8 K199's pattern differs from today in one way: today gives up on a long text of near-matches, the new search answers.
- **Outside our lists the losses are larger** (P-7: 162 generated patterns, 16 KiB texts written against each; the medians are of each pattern's worst text). Kinds as the timing table names them:

| kind of text | largest, byte | largest, utf8 | example of the largest |
|---|---|---|---|
| one match covers the text | 8.87 | 5.38 | `(?:^\|\W).*=\d(?:$\|\s)` on `=a=a...=7` |
| matches back to back | 5.49 | 4.55 | `(?:^\|x).*=\d(?:$\|\s)` |
| matches or fixed text between words | 4.83 | 4.71 | `(?:^\|x)[a-z ]*zq(?:$\|\s)` |
| the needed byte absent, or only in front | 3.58 | 3.05 | `(?:^\|\W)\w+@\w+(?:$\|\s)` |
| all: the median pattern's worst | 2.66 | 2.94 | 39 and 33 of 162 are over 4 |

  All are constant in the length of the text. Two costs add up: the match is read twice, and a false hit of a needed byte is one more library call. Among real shapes: a text of blank lines 4.77, a CSV file of quoted 80-byte fields 1.80 in byte and 3.22 in utf8, of short fields 1.84.

### Gate, checks, sabotage

- **Contract:** a pattern with `^` on some branches gives today's answers from a one-pass search, or today's artifact where that search is wrong for it, does not fit or is denied.
- **Gate:** byte identity on every row but `ordinary`. The movers are named: @@MOVERS@@, plus the `#include` line on proven-empty artifacts and splits, plus the splits whose parts change inside. `\w$|^x\s\b$|\s$` compiles (K261's pattern, which an unfixed base refuses once it moves). No `abi` step (D207); a public bit is added, which is a line in CHANGELOG and lib/pcrec.h.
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
| the bit does not reach a part | `^[ab]{14}a[ab]*c\z\|(?m)(?:^\|x)b\z` must read `"attempt"` |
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
| **U-A2, the second run** | `RUN_ONE_PASS_OVER`, the `ends_one_pass` column, the held artifact, the bit in `CompileRun` and in the emission request, the notes field split | `--harness=first-run-over`: every compile's first run counts as a one-pass run | the second run must give the default's artifact to the byte. Tried over the corpus: @@ENDALL@@ | 0 movers | M |
| **U-A3, the row** | `present` in `ctx_rows[]` and in the lowering record; the two cells; the split's new question; the `ordinary` row, denied | `--harness=one-pass-caret`: the row is taken | all of "Gate, checks, sabotage" runs under it, answers and timing included | 0 movers without it; the named movers with it | L |
| **U-A4, on** | the default turned, the public switch, spec, guide, pins | the switch itself, and `make test-axes` over it | the arm without it is now the control | the named movers | S-M |

U-A1 needs RM-1. U-A2 needs nothing and can land first or beside it. U-A3 needs both and RM-3. The timing stands between U-A3 and U-A4.
What a unit cannot show alone: under U-A2's lever the held artifact and today's are the same, so the rows "always ships", "never ships", "does not reach a part" and "before the fork" wait for U-A3's lever and land with it.

## The jump rule (D229 addendum 1)

**With U-F built, no exception is needed.** Where the jump's place is known, it is the floor. Revision 2 measured 75 patterns on texts written for this loss: the largest went from 290 to 2.66, none over 4 (P-5, E5). On the present base K199's pattern: @@K199@@.
So the first half of his ruling holds and no exception is built.

## The timing that decides the landing

**Run on the figures first** (r336 F4). `E5/verdict.py` is the table: the same script reads the instruction figures now and the timed cells later. No limit was set to let a figure pass; what is over a limit goes to the owner by name.

**Where each limit comes from**

| limit | value | source |
|---|---|---|
| a loss of any kind, before he has answered | 1.03: noise, replaced by the band the twin pair measures | D208 addendum 4: no regime loses beyond noise |
| U-F's gain | at most 0.20 | goal 3 |
| U-F, after his answer | each pattern named to him: the figure he saw, times noise | his answer to `caret-price` |
| U-A, after his answer | each KIND of loss: the figure he saw, times 1.25 | his answer; the quarter is this lane's choice, because a table walk and a computed jump differ in time per instruction. Its consequence is a message to him, not a refusal |
| U-A's gain, ordinary text | the median he was told, 0.38, times 1.25 | D229 |

**Verdict, first match**

| # | if | then |
|---|---|---|
| V1 | a control is outside its band, or a deciding cell is void | no verdict; the run is repeated |
| V2 | a U-F cell is over its limit | to the owner, by name |
| V3 | a U-F cell with one match at the end is over 0.20 | U-F does not do its job: back to this design |
| V4 | a U-A cell is over the limit of its kind | to the owner, by kind |
| V5 | the median of the ordinary cells is over its limit in one encoding | to the owner: the gain he was told of is not there |
| V6 | otherwise | lands |

**What the script says today**

Before his answer:

    V2     41 cells over  to the owner, by name
    V3      0 cells over  -
    V4   1481 cells over  to the owner, by kind
    V5   ordinary median, byte, 54 patterns: 0.38 (limit 0.47)
    V5   ordinary median, utf8, 54 patterns: 0.38 (limit 0.47)
    cells 3592; first row that fires: V2

So U-F has 41 readings over noise, each another pattern or encoding (`uf_named.tsv`; 15 of them over 1.05), and every kind of loss of U-A is over it. These are the known figures over a limit, and they go to him now, on his page, not after the timing.
With `--answered`, no row but V6 fires. That is so by construction on the figures he is shown, and it is all the run can prove: the table can pass, and each of V1 to V5 was seen to fire on a planted cell.

**Arms.** T0 main before U-F; T1 with U-F; T2 with U-F and U-A; T2n is T2 with the switch. The kit's vector forms are off (the default). A second set with them on is reported and decides nothing (D210).

**Cells.** Find-all over 256 KiB, byte and utf8, except where said.

| kind | patterns | texts |
|---|---|---|
| ordinary | all 54 movers of each encoding: V5 is their median | our specification, C source, a log file |
| listed worst | the 54 | each one's worst text of P-3 |
| covered | `(?:^\|\W).*=\d(?:$\|\s)`; `(?:^\|\s).*(?:;\|$)`; `(?:^\|\n)\s*(?:\n\|$)`; `(?:^\|,)"[^"\n]*"` | one match over the text; blank lines; quoted CSV fields of 80 bytes |
| dense | `(?:^\|x).*=\d(?:$\|\s)`; `(?:^\|,)[^,\n]*`; `(?:^\|\\\|)\d+` | matches back to back; a CSV file; 5 to 100 % for the rule of thumb |
| words | `(?:^\|x)[a-z ]*zq(?:$\|\s)`; `(?:^\|\s)#\w+`; `(?:^\|\s)foo(?:\s\|$)` | matches between words; the fixed text without a match |
| needed byte absent | `(?:^\|,)[^,;]*;`; `(?:^\|x)q[^;]*;`; `(?:^\|\W)\w+@\w+(?:$\|\s)` | one match, then a tail without the byte |
| short calls, reported only | `(?:^\|,)[^,\n]*` on `ab,cd`; `(?:^\|\s)foo(?:\s\|$)` on ` foo ` | one call each, a million times |
| U-F, T0 against T1 | every pattern in `uf_named.tsv` (it holds `(?i:cat)[a-z]*7`), and as many drawn from the rest by a fixed seed | its worst text; ordinary |
| U-F, one match at the end | `\bkey=[a-z]+[^#]*d\b`; `\s?foo[^#]*;` | 256 KiB |

**Method.** An owner-cleared window, through the box queue. One pinned core; arms interleaved; 9 rounds; the median of the rounds' ratios. The C is built once per arm by the same gcc at `-O2`.

**Controls (V1).** The twin: T0 built and linked a second time, elsewhere in the program; its band is the run's noise, and a band wider than 0.97 to 1.03 is outside. T2n has T0's search text and must lie in the band: the switch reaches the code. T0 over twice the text must read 1.9 to 2.1, asked of `(?:^|,)x` on ordinary text, which is linear.
A cell whose twin is outside is run once more, then void. Every cell of V3, and the largest of each kind, is a deciding cell.

No limit is adjusted after the data. The guide's rule of thumb takes its shares from the 5 to 100 % cells, wherever they fall.

## Order

| # | unit | size | needs | what it changes for users |
|---|---|---|---|---|
| 1 | U-F, which is also U4d-i | S | his answer | one line in some searches that jump to a fixed text; timed when it lands |
| 2 | RM-1 | S-M | - | nothing |
| 3 | RM-3 | S | RM-1 | nothing |
| 4 | U-A1 | L | 1 to 3 | nothing |
| 5 | the timing | - | 4, a cleared window | - |
| 6 | U-A2 | S-M | 5's verdict | the feature |

RM-1 and RM-3 are refactors with identical output (D191 addendum 2 asks that he hears of them; his page names them).
Later, each on its own event: the set of every character on the character-stepped form, after U-A; U-B with RM-4, on the owner's `line-start-go`. U-B also takes the non-newline members of `one-byte-before`.
The note's "Corrected elsewhere at landing" list stands. With U-F, K199's entry adds that the pattern's cost on one match at the end is cured.

## The standing questions of docs/design

1. **Regime.** Relevant. Everything here is instructions, single calls and find-all on one box. A table walk and a jump to a computed label differ in time per instruction, so ratios can shift either way; that is why the timing decides. Short calls are a regime of their own: ` foo ` with `(?:^|\s)foo(?:\s|$)` costs 555 instructions against 227.
2. **Independent control.** Relevant. Answers are held against libpcre2, which shares nothing with pcrec, and the check was seen to fail (the floor one byte late: 157 of 166 red). Costs are held against today's compiler, which is what is being compared. The loss probe's 162 patterns were written by this lane to provoke losses the corpus does not show; r336's critic wrote 149 others and found 8.3 where this one found 8.9. Neither is a proved bound.
3. **What moves on regeneration.** Relevant. The design holds one calibrated number, the guide's "about a quarter"; it comes from one box's figures and is measured again when the one-pass scan's emitted loop changes shape. `req_use` reads the byte-rate prior, so a new prior can change which patterns get U-F's line. That moves program text and strategy pins; it is no `abi` event.

## Not run

- Any timing; `make test`; `make test-axes`; a mech row.
- Built differently in the trial: `present` is on `Ctx` and not in the lowering record; `front` is a test variable; the bound does not follow a call (the `\G` witnesses were compiled and take today's scan by the table); the byte test stops at 0x80; the notes field is not split.
- RM-3's walk for `(?:^|\G)a+` and `^a+|\Gb$`: the trial turns both into splits.
- U-F's line under the kit's test levers that change the run decision.
- Why `(?:^|\W).*=\d` costs 62 instructions a byte in byte and 34 in utf8. In byte the scan's start state searches for `=` by `memchr`, and in that text it is called again every other byte. A cut-over there would be the search kit's matter and would lower the largest figure on the owner's page.

## Commands

`B` = `/var/tmp/pcrec-pcrec/scratch/caretdesign2/bin` during the lane: `old` = main at 8e2904663; `rm` = RM-1 and RM-3 alone; `uf2` = U-F in both emitters; `ufbad` = the floor one byte late; `nofloor` = the feature without U-F; `new` = the feature with U-F, no `front` cell; `newf1` = with it; `rerun` = with the second run; `rungs` = with the full `ends_one_pass` column.
The trial is main plus, in this order, `caretarch2_evidence/feature_patch.py`, `E5/r332_fixes.patch`, `E5/floor2_patch.py`, `E5/rerun_patch.py`, `E5/rungs_patch.py`. Outputs are in `E5/results/`; those of the last arms in `final/`.

| probe | command | output |
|---|---|---|
| P-1 | `E5/sweep.py ENC OUT B` (`B/new` = `rerun` for `final/`; with `rungs` the output is the same to the byte) | `sweep_*.txt`, `.tsv` |
| P-2 | `E5/orc.py old uf2 ENC --file SWEEP no-anchor`; `ufbad`; the hostile family of `E4/fam2.py`; `(*UCP)` | `orc_uf_*.txt`, `orc_ufbad_byte.txt` |
| P-3 | `E5/price.py old uf2 SWEEP no-anchor OUT`; `old rerun ... ordinary ... --skip-split`; summed by `caretarch2_evidence/psum.py` | `psum_uf.txt`, `final/psum54.txt` |
| P-4 | `E5/probe.py old uf2` | `probe.txt` |
| P-5 | `E5/jump.py OUT old nofloor new`; `E5/witness.py old new` | `jump_byte.txt`, `witness.txt` |
| P-6 | `E5/cells.py B old,new,newf1 < f123.cells`; `short.cells`, `other.cells` | `f123.txt`, `short.txt`, `other.txt` |
| P-7 | `E5/loss.py B OUT ENC old new newf1` | `loss_*.txt`, `.tsv` |
| P-8 | `E5/limits.py B old rungs`; `E5/ctime.py B SWEEP ENC old newf1` | `limits_rungs.txt`, `ctime.txt` |
| P-9 | `E5/share.py old rerun` | `final/share.txt` |
| P-10 | `E5/orc.py old rerun ENC --file SWEEP ordinary` | `final/orc_*.txt` |
| - | `E5/verdict.py`, `--answered` | `verdict.txt` |
