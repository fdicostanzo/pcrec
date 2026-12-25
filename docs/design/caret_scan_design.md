# `^` on some branches, on the ordinary scan: design
STATUS: DRAFT rev 2 (lane caretdesign2, 2026-12-25), after review r336. No build before the owner has seen it (D228): his page is `docs/dev/lanes/caretdesign2_owner.md`.
FROM: `caret_scan_arch.md` (ACCEPTED; "the note"), D228, D229 and its addendum 1. EVIDENCE: `docs/dev/lanes/caretdesign2_evidence/` (`E5`; the older `E2`, `E3`, `E4` are the note's and revision 1's).
Numbers are instruction counts of trial compilers against main at 8e2904663, not times. Every run compared the answers. Each names its probe `P-n`; the commands are at the end.

**The words used here.** The *attempt scan* tries a match at every position. The *ordinary scan* reads forward to where a match ends, then backward to where it starts. A pattern *moves* when it goes from the first to the second.

## What changed since revision 1

| r336 | what it said | here |
|---|---|---|
| F1, F2 | two searches lose the test for a needed byte | main's fix does not reach the moved patterns (63 and 60 times are still there); the `front` cell of the scan-choice table keeps today's test |
| F3 | one match over the whole text costs 4 to 8 times | up to 8.9 found; on the owner's page |
| F4 | the timing table refuses itself | rebuilt; a script runs it, and its output on today's figures is in this document |
| F5 to F8 | the owner section | replaced by the owner's page |
| F9, F21 | the cause of the 1.16; the calibrated number | stated in U-F and in standing question 3 |
| F10 to F14 | the bound's walk, the machines, the ladder, the byte test | "The bound", "Which machines", "When the machines do not fit", the table |
| F15 to F18 | RM-3, the header, the checks, the readers | in each unit |
| F19 | why the handoff never meets the relocated walks | U-F, "Where it applies" |
| F20 | a nearer floor | stands in [ENG-ABS-CARET] with its trigger; not here |

Three things are new. **The ladder rows are gone:** a compile that does not fit runs again from the start. **A split part can refuse a whole compile** since K235, so the split asks one more question first. **U-F is the unit U4d-i** of the captures design: one mechanism, landed once.

## Goals

In order; the higher one wins a conflict.

1. **No answer moves.** For every caller: 0 differences against libpcre2, search and match-here, both encodings.
2. **No pattern outside the moved set changes,** but for the one line of U-F. For users who do not know this feature: the C of every pattern on the table's other rows is byte-identical in U-A.
3. **U-F: at most a fifth of today's work** where one match ends a long text and the search had jumped to its fixed text.
4. **The moved patterns gain on ordinary text** (he was told 0.4 at the median), and every kind of loss is one the owner has been shown with its figure.
5. **`^` is one row, not a case.** For maintainers: no `if` about `^` outside the context row, the scan-choice table and the tree walks beside it.

**Not goals:** line starts (U-B, later); `\G`; start anchors on the character-stepped form; choosing the search from a sample of the user's text (D229's follow-up idea); faster find-all on dense matches.

## Unit U-F: the backward pass stops where the jump landed

### The rule, and its one owner

Today a search that jumps to a fixed text runs its forward pass from there (`handoff_position`), and its backward pass down to where the caller asked (`search_from`).
**The backward pass's floor becomes `handoff_position`:** the line `search_from = handoff_position;` in front of the backward pass.

`fixcap_design.md` section 9 has the same change as **U4d-i**: the same variable, the same value, the same place, for every artifact with a handoff and a backward pass. They are ONE mechanism.
It lands **once, first, as U-F**, before U4d-iii and before U-A; both need it and neither needs the other. The row U4d-i becomes a pointer, proposed text for its owner: "landed as U-F of `caret_scan_design.md`; U4d-iii requires it". Its cells come here: see "Checks".

### Where it applies

Two emitters write a handoff and a backward pass in one body. Both take the line:

| emitter | site | since |
|---|---|---|
| the byte scan | `unanch_scan`, before `emit_reverse_block` | always |
| the character walk | `emit_island`, before its backward loop | D232, which gave it the handoff. It adds 9 utf8 corpus patterns, 131 when the whole corpus is read under `(*UCP)` |

The condition is one function both ask, `rev_floor_at_handoff(cx)`: RECOVER runs the backward pass, the body is the caller-facing one, and `req_use` is the handoff. A VM hybrid's internal pre-filter is out: its caller already starts it at the jump.
`unanch_scan` is also entered by the relocations of the rev-end and landmark walks, which have moved `search_from` themselves. No handoff reaches them, because only a body whose front asks FIRST can take one (`cand_front_first`). `emit_presence_only` asserts that; the unit adds the same internal error at the three relocated calls.

### Is it always right?

Yes, for the jump made at the ENTRY.

- The entry's claim (tuning.md §2.41¶1) is that no match begins in `[search_from, handoff_position)`. So a search from `handoff_position` gives the answer of one from `search_from`.
- The backward pass, given an end and a floor, returns the leftmost start at or after that floor, for every floor a caller may pass. `handoff_position` is such a value: at or before the subject's end, and on a character start under utf8 (§2.41¶8).
- What lies below the floor is still read where it must be: a look-behind's bytes, in the RESOLVE phase, as for every `startpos` above 0 today.

**The tempting next step is wrong.** The forward scan jumps AGAIN each time it is back in its start state (§2.41¶8a). Moving the floor to the last such landing gives wrong starts:
`(?<=YZQW)(?:bYZQW)*[^b]`, a corpus pattern, on `b1bYZQWbYZQWYZQW`: libpcre2 (7,13), that trial (12,13). A match begun earlier can still be in flight.

### What it does

| | byte | utf8 | probe |
|---|---|---|---|
| corpus artifacts without `^` that change, each by exactly the one line | 166 of 6,543 | 224 of 6,543 | P-1 |
| answers against libpcre2 | 1,014,470 questions, 0 new differences | 1,366,418, 0 new | P-2 |
| control: the floor one byte late | 157 of 166 patterns red | - | P-2 |
| ordinary text, median (largest) | 1.00 (1.07) | 1.00 (1.03) | P-3 |
| largest over all texts; patterns over 1.05 | 1.16; 5 | 1.11; 10 | P-3 |
| object bytes, median (largest) | 1.00 (1.02) | 1.00 (1.05) | P-3 |

- One pattern in each encoding differs from libpcre2 before and after: `a?(?:b){0,4}+a`, a recorded PCRE2 bug (upstream_issues.md). The same one differs under `(*UCP)` (317 patterns, 1,837,704 questions).
- The hostile family with the fixed text in a look-behind and again in a repeat: 288 patterns, 768,700 questions, 0 different. In revision 1 it went red on the last-landing floor in 72 of its 288.
- **The gain,** 256 KiB with one match at the end (P-4), byte: `\bkey=[a-z]+[^#]*d\b` 4,481,554 to 25,133; `\s?foo[^#]*;` 1,860,081 to 25,060; `\d{4}-\d\d[^#]*z` 1,884,768 to 49,769. One of ten cells, `[a-z]?error: [^#]*;` in utf8, only halves; not looked into.
- **The cost of up to 1.16 is one register** (r336 F9, read off the machine code of `frank|fred`): `handoff_position` stays alive across the forward scan, a table's address loses its register, and one instruction is added to each forward step. The 1.16 pattern itself, `\bat (?:[A-Za-z_$]...`, was not read.

### The unit

- **Contract:** where a search body holds a handoff and a backward pass, the pass reads no byte below the entry's jump but a look-behind's; the answer is that of today.
- **Lever:** one internal axis `rev-floor` (`PCREC_XAXIS`, the next key; `--harness=no-rev-floor`). A test lever and no public option: its risk is a wrong answer. A caller has `-fno-req-handoff`, which removes the jump and the floor with it, and is slower.
- **Gate, both ways:** every corpus artifact whose C changes holds a handoff and a backward pass, and changes by that line; and every artifact that holds both changes. The counts, 166 and 224 here, are taken again at the landing and pinned. No `abi` step: program text (D207).
- **Spec:** tuning.md §2.41¶8 says "the DFA's reverse pass keeps `startpos` as its lower bound". That sentence changes. So do the comments that say the same in `emit_unanchored` and `emit_island`.
- **Checks:**
  (a) An `.rxt` file, expectations from libpcre2 (`tests/lib/p2gen.py`): `(?<=YZQW)(?:bYZQW)*[^b]`; one row for each shape of the hostile family; a match that begins exactly at the jump; one that begins K before the fixed text; utf8 with a multi-byte character in front; `(*UCP)\bfoo\b` on the character walk; a `startpos` above 0 on both sides of the jump.
  From U4d-i: `(?i)error: (.*)` and `"code":(.+)`, one match after 4,000 bytes with no newline; a `\b` at the floor; a re-entered handoff; `_search_in`.
  The first row and the hostile family are marked in the file as the ONLY rows that catch a floor at the last landing: 180 patterns of another generator did not (r336).
  (b) A level check, a new kind of cell in `tests/litscan/gate_growth.py`: loads per byte of `\bkey=[a-z]+[^#]*d\b` with one match at the end. At most 1.1 with the floor, at least 2 under the lever, or the check is not looking (r336 measured 1.00 and 2.20). Growth would not show it: both arms are linear.
- **Sabotage rows:** the floor at the last landing; the floor one byte late; the line dropped (red on (b) only, answers stay right); the line dropped from the character walk alone.
- **Readers of the new axis,** same change: its `--list-axes` row, tuning.md's internal-key heading, `tests/axes/xaxis_manifest.tsv`, the registry's `AXES_PIN`, `cloud_axes_shards.tsv`.
- **Size:** S. **Deleted:** nothing; U4d-i is not built a second time.

If the owner or the timing refuses U-F, U-A does not land either, and both go back to him: without the floor K199's pattern costs 288 times (P-5).

## Unit RM-1: two questions and a table

As in the note. Settled here:

- **Home:** `src/opt/scan_choice.c` with its own header: the table, its walk (the shared first-row walker) and the tree-level bound. The start-anchor walks, today's and RM-3's, stay in `src/facts/startanch.c` and are declared in a header beside it, as `nfa_width.h` is; no caller writes an `extern`. The driver, the emitter, `compound.c` and selection ask downward.
- **The record:** the winning row, written once to `EngineFit` by the fork, read through `pcrec_scan_choice_of(cx)`.
- **Names:** the askers of `pcrec_nfa_has_bot` split into `pcrec_nfa_has_start_anchor` ("is there one?") and `pcrec_scan_choice_of` ("which scan?"). Two of them are test programs, `tests/core/product_check.c` and `tests/bool_ops/span_check.c`: both ask "which scan?".
- Rows at this unit: `no-anchor`, `any-anchor`. **Gate:** byte identity, corpus and realistic list, both encodings. The trial with RM-1 and RM-3 alone moves 0 of 6,543 patterns in either encoding (P-1).
- **Checks:** the binding ones the note lists (S1157, S3032, S306, S440), re-aimed where a line moves. New sabotage row: the first row answers for every pattern.
- **Size:** S-M. **Deleted:** `pcrec_nfa_has_bot`.

## Unit RM-3: the split's admission asks the property

As in the note: the DFA was chosen; SOME but not EVERY way to match passes a start anchor; the plain compile is not proven empty. Three conjuncts of `split_conj[]`, declared, not one function.

- **"Some way":** `(?m)^` counts, since it is a start anchor to today's admission. **"Every way":** a new walk, `pcrec_start_anchor_all`, beside `pcrec_start_anchor`: the same recursion with one bit for `^`, `\A` and `\G` together. The old walk keeps the two kinds apart and says "none" for `(?:^|\G)a+`.
- **Gate:** byte identity over the corpus, plus hand patterns: `(?:^|\G)a+`, `^a+|\Gb$`, `a\Gb`, `ab\A`, and for `(?m)^` on the "some" side `(?m)^a|b$` and `x(?m:^)a|b$`. `tests/compound/check_declines.py` joins the gate, its list of declines taken again.
- **Sabotage rows:** the new bit reads `pcrec_start_anchor` (red on `(?:^|\G)a+`); "some" asks `^` without its multiline form (red on `(?m)^a|b$`); the proven-empty conjunct dropped (red on `ab\A`).
- **Size:** S. **Deleted:** the split's test of the compiled body's route and of the plain compile's row name.

## Unit U-A: the feature

### The table

First match. Every row but the first concerns a pattern whose NFA holds a start anchor.

| row | asks | scan | `front` | deny |
|---|---|---|---|---|
| `no-anchor` | the NFA holds none | ordinary | by its own rows | - |
| `gstart` | the NFA holds a `\G` | attempt | - | - |
| `pinned` | every match begins at the start, or the caller asked for one attempt | one attempt | - | - |
| `one-byte-before` | every start after the first follows ONE byte value | attempt, with its jump to that byte | - | - |
| `does-not-fit` | this is the second run of a compile whose one-pass machines passed a limit | attempt | - | - |
| `ordinary` | the rest | ordinary | the needed byte is tested | the switch |
| `denied` | always | attempt | - | cannot be denied |

One pattern is taken out ahead of `pinned`: a look-behind longer than one character can be hosted by the ordinary scan only, so such a pattern goes to `ordinary` although the caller asked for one attempt. That is a conjunct of `pinned`, not a row.

**The `front` cell** is new. A moved pattern tests its needed byte once a call, ahead of the scan, exactly as its attempt scan does today.

- *Why it is needed.* K249 lets the ordinary scan's own jump stand for the test where the call's first state has that jump. A pattern with `^` on some branches has at least two first states, one at position 0 and one elsewhere, and only one has the jump. K249 left such patterns as they were (its ruling R-2), because for them the test would be a NEW cost.
  For a moved pattern it is today's cost, and dropping it is a new loss:

  | pattern | text | without the cell | with it |
  |---|---|---|---|
  | `(?:^\|,)[^,;]*;` | `ab;`, then 256 KiB with no `;` | 63.4 | 1.00 |
  | `(?:^\|x)q[^;]*;` | 16 KiB of `q` | 60 | 1.00 |
  | 162 generated patterns, byte: over 10 times | texts written against each | 52 | 0 |
  | the same, largest | | 79.8 | 8.87 |

  (P-6, P-7.) It costs up to a tenth where matches are dense (1.76 to 1.91 on the first pattern).
- *How.* `req_proving_scan` reads the cell through `pcrec_scan_choice_of`: where it is set and the machine's first state varies (`pcrec_dfa_needs_seed`), no scan stands for the test. The landmark walk places its own test in front of its loop by the same answer. Nothing asks about `^`; patterns on `no-anchor` keep K249's rulings to the byte.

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

- **Which rows:** a new column of `fit_rungs[]`, `ends_one_pass`.

  | value | rows | why |
  |---|---|---|
  | no | `nomem` | no verdict on the pattern |
  | no | `drop-compound`, `drop-end-mark`, `drop-landmark-walk`, `drop-anchored`, `drop-premul` | they shrink the artifact and keep a one-pass search |
  | yes | every other row: `size-term-trial`'s start, `decline-product`, `sel1-collapse`, `sel1-drop`, `unroll-rescue`, `prefilter-collapse`, `decline-dfa-size`, `drop-handoff`, `drop-prefilter`, `drop-islands`, `refuse` | they change the engine, the pre-filter or the VM's program, or give up |

  The ladder's self-check gains: every row states the column.
- **The unroll factor.** A moved hybrid stopped by a size limit must not enter the ladder that chooses a smaller factor. That start is no row's `applies` but the driver's own test (`to_ladder`), so it reads the same column through `size-term-trial`.
- **The parts:** `RunEnd` gains `RUN_ONE_PASS_OVER`; `CompileRun` gains the input `one_pass_denied`, which stays set for the `--tune` runs that may follow. `CompileRun.again` means two things today, "do not say the notes twice" and "stamp the position asked for". The second run needs the first only, so the field is split.
- **The bit is internal,** a member of `CompileRun`, never the public switch: `rx_info.flags` and the options echo must be today's.
- **The bound on attempts does not move,** since each run has its own.
- **The stamp:** `<PREFIX>_ENGINE_SEL` is what today's compile says. The trace names the row that ended the first run, and `--list-axes` shows the column.
- **What was tried** (P-8): 13 patterns near a limit, each with nine option sets, among them `--size-cap=refuse`, `--engine=dfa`, `-fprefilter` and two `--tune` positions. All 62 compiles that fell back are byte-identical to today's, refusals included. `(?:^|\s)\p{L}+\d` in utf8 keeps the one-pass search without its match-here machine.
- **The price is compile time:** the first run is wasted. `^[ab]{14}a[ab]*c|d` takes 137 million instructions against 16 (8.8 times), `(?:^|a)(?=[ab]{10}\d)\w+z` 2.2 times.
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
- **Gate:** byte identity on every row but `ordinary`. The movers are named: 54 searches in each encoding, plus the `#include` line on proven-empty artifacts and splits, plus the splits whose parts change inside. No `abi` step (D207); a public bit is added, which is a line in CHANGELOG and lib/pcrec.h.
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
| the `front` cell cleared | a new cell in `tests/litscan/needed_level.py`: `(?:^\|,)[^,;]*;`, one match then a tail; and `(?:^\|x)q[^;]*;` |
| `ends_one_pass` false, one row each for `sel1-collapse`, `decline-product`, `prefilter-collapse`, `decline-dfa-size`, `size-term-trial`, `refuse` | byte comparison with the switch's artifact on P-8's patterns |
| the second run without the bit | P-8's patterns, which must compile: that run ends as the first did, with no artifact and no message |

- **Existing rows and pins that move:** the note's list (S1160 re-aimed; S3794, S4193, S341, S4022, S4428, S71; `tests/core/start_readers.tsv`; the start-set manifests and the rxtsource counts); the attempt-look section of `tests/core/run_core_tests.sh`. The 18 sabotage rows aimed at `fit_rungs[]` move by a column, not by a row.
- **Spec, same change.** A new tuning.md section for the switch and its row in §2¶4. Sentences that say a `^` pattern has no one-pass search: §2.15¶2, §2.32 row 2, §2.46¶2, §3's reading of `"attempt"`. limits.md §3.3.3¶3 (the row for states behind a start anchor) and §8.4 (the second run). match_api.md where it reads `"attempt"` as "a `^`-bearing pattern". cli.md's option list.
- **Size:** L. Landable in two steps: **U-A1**, the table, the row, the bound, the `front` cell and the second run, with the table's default for `ordinary` set to denied (gate: 0 movers; the feature reachable by the harness lever only); **U-A2**, the default turned, the switch, the spec, the guide and the pins. The timing runs between them.
- **Deleted:** `bot_outside_looks`; the "attempt because it holds `^`" branch of the driver; the reverse builder's assertion that no such machine exists (replaced by "none without the row").

## The jump rule (D229 addendum 1)

**With U-F in, no exception is needed.** Where the jump's place is known, it is the floor. Measured with U-F:

| | without U-F | with U-F |
|---|---|---|
| K199's pattern, largest over its texts, byte | 288 (revision 1) | 1.85 |
| 75 patterns on texts written for this loss, byte: largest | 290 | 2.66 |
| of these, over 4 times | 24 | 0 |

(P-5.) So the first half of his ruling holds and no exception is built. If the timing refuses U-F, this design does not fall back to the second half on its own: that is a new question, and it goes to him.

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
