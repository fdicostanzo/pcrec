# r329 caretarch (arch): `^` on the ordinary scan, architecture note

STATUS: RULED (main, 2026-12-23); rulings at the end.

## Subject
- `docs/design/caret_scan_arch.md` at 526ea2700 (branch lane/caretarch), tree T = 2445eaca0. Requirements: D228, [ENG-ABS-CARET], [LINE-START-LOCATE], [MATCH-SPLIT], K199, K202, K238, K242, search_reread.md section 5.2, read at main 2b6cfdbd6.
- Freeze: main 2b6cfdbd6 at start and at hand-back, origin/main equal at the end. Between T and main lane oom2 landed (compile.c, compound.c, internal.h). The fork, the split's conjunct A1 and the context table are unchanged: no cited site moved in meaning. `bash E/sites.sh` on T prints the committed output exactly.
- The architect's rulings file was denied to the round; nothing below depends on it.

## Verdict
**Not ready to accept; one revision by a fresh architect.** The central claim holds: on byte machines `^` is one more row of the context table, it cures the quadratic texts, and no answer moved in any probe. Four things keep the note from being accepted: (1) the row is wrong on the character-stepped form, and the note's own unlock makes that reachable; (2) the scan-choice table's rows, read as written, take and lose patterns they should not; (3) "the others stay as they are" is false for nearly all start-pinned patterns; (4) the question to the owner understates the loss and leaves out the off switch.

A separate wrong answer was found in TODAY's compiler (F1). It is not caused by the note.

## Lenses as run
| lens | model | question | why |
|---|---|---|---|
| aggregation | opus | does it add a branch, a second mechanism or a private copy; drill of the scan-choice table; the two standing questions | always; the note adds a table |
| site map | sonnet | which site does a fresh grep find that the note lacks | always |
| register | sonnet | is every ride-along row cited and disposed | always |
| first unit | opus | are RM-1 to RM-3 answer-identical and separable (prototypes built) | three units land first |
| ruling | opus | does it agree with the rulings, rows and K entries; is the owner question fair; tier-1 goals | rests on D228 and an owner question |
| coordinator | - | evidence re-runs, growth of the moved patterns, drift, verification | |

All five completed with a passing lanecheck. What caught what: the wrong answer F1, site map alone (a side effect of fuzzing); F2, aggregation and first unit separately, with different witnesses; F3, aggregation and ruling separately; F4, aggregation, first unit and site map; F6, first unit alone (it built the units); F8, ruling, widened by the coordinator.

## Findings
"V" = re-run or re-read by the coordinator. "critic" = the critic's run, not repeated.

### Found in today's compiler, not in the note
- **F1. WRONG ANSWER: `<prefix>_match` on some split artifacts reports a match that starts elsewhere.** (SITEMAP-1) V, on T and on main's compiler. `(?:^|b)a$`, default options, subject `xxxxxba\n`: `rx_match` at positions 0 to 4 returns 2; libpcre2 10.46 anchored there says no match, and only position 5 matches. `rx_search` is right. match_api.md section 3.2 paragraph 1: "a match starting anywhere else is not reported".
  Cause: `pcrec_emit_compound_match` (src/gen/emit_compound.c) calls part A at `ctx->pos` and returns its length without testing the start; where every arm ends at the end of the text and has a bounded length, part A first moves `search_from` up to the end window.
  Reach: 6 of 14 hand-made splits (also `(?:^|b)a\z`, `(?:^a|b)$`, `(?:^)?a$`, `(?:^|a)$`, `^\d$|\s$`), 150 random texts each; 0 of the 36 corpus splits, which is why no test sees it. The checker finds the known witness, so the 0 is meaningful for those texts.
  **Proposed: PLAN as a K entry now, fixed on its own (D203), not with this feature.** Class: an entry pinned to a position that runs a start-moving prologue.

### Answer level, in the feature as described
- **F2. "Its set is every byte" is false on the character-stepped form.** (AGG-1, FIRSTUNIT-5) V. That machine clears every byte from 0x80 up from a context set, so a non-ASCII character before the position reads as "no character" and `^` holds after it. `(*UCP)(?:^|a)\Bb`, `-e utf8`, on `Ubéb`: prototype matches (4,5), libpcre2 finds nothing; `(*UCP)^\b\w+` on `¡a`: (2,3) against nothing. Today these patterns are refused, and the note removes `^`'s share of that refusal in U-A. The evidence could not see it: two.py leaves out everything refused today. **FIX-NOW:** S3's set is every CHARACTER (every byte, and on a stepped machine every code point); the refusal stays until that set exists, with a non-ASCII-before-`^` witness.

### Speed level, in the feature as described
- **F3. Two rows of the scan-choice table take patterns that have no start anchor.** (AGG-4, RULING-1) V. `(?<=,)x` and `(?<=\n)abc` satisfy "every start after the first follows one byte value" and are on the `cover` form today; `(?<![\s\S])abc` satisfies "every match begins at the start". First match sends them to the attempt scan. **FIX-NOW:** every row before `ordinary` applies only to a pattern that holds a start anchor.
- **F4. The start-pinned patterns that "stay" do not stay.** (AGG-2, FIRSTUNIT-7, SITEMAP-2) V: with the row in and the table in force, 325 of the 325 byte patterns with one attempt at 0 emit different C (`^abc` gains a seed table and a look at the byte before). RM-2 names two readers of "a start after the first"; there are at least six (`pcrec_dfa_needs_seed`, `pcrec_dfa_gseed_varies`, `pcrec_dfa_boundary_start`, `emit_attempt`'s constant targets and the two named). First unit's trial with all of them changed leaves 331 of 334 identical (critic). **FIX-NOW:** RM-2 covers every reader of atom 0 as an ordinary byte's; U-A's gate is byte identity of every pattern the table keeps, the three exceptions named.
- **F5. Some patterns, and some splits, fall from the DFA to the VM.** (FIRSTUNIT-6, AGG-3) V. `^[ab]{14}a[ab]*c|d` goes dfa to vm; `^[ab]{14}a[ab]*c|d$` and `^\w{16}\d\w*:|d$` lose their split as well, with RM-3 done (critic: 156 to 2.03 million instructions on 293 KB for the last). Cause: the ordinary scan needs a reverse machine. Separately, the row uses up one of 16 context atoms, not only one of 32 sets: `^z|(?<=[bdfhjlnp])1|...` overflows to the VM, and so does a pinned sibling (critic). "None goes the other way" is a corpus count. **FIX-NOW:** S2 needs a row or a fallback rung "the ordinary scan's machines do not fit: attempt scan"; the split is asked before the plain compile's machines; design item 5 names both limits.
- **F6. RM-3's property is not the split's admission, both ways.** (FIRSTUNIT-4, aggregation's held list) V for the split count and the empty matchers. "A start-pinned arm beside others" loses eight splits that have no arm (`a{0,4}\A`, `\w*^\b`) and takes 14 patterns that are proven empty today (`a\Gb`, `ab\A`). There are 36 byte splits, not 31: two.py asks only for `^` or `\A` and misses five with `\G`. **FIX-NOW:** reword as "some but not every way to match passes `^`, `\A` or `\G`, and the plain compile is not proven empty"; witnesses 36 byte, 37 utf8, 14 controls.
- **F7. The newline jump still has users after U-B.** (AGG-6, FIRSTUNIT-9, RULING-4) V for the stamps. `(?m)^a|\Gb` and `\Ga|(?m)^b` stay on the attempt scan by the `gstart` row and use the jump that U-B deletes; without it the first costs 14.4 times more (critic). D63 foresaw this. **FIX-NOW:** U-B removes the `line-start` row only; the jump and its kit site stay while a `\G` pattern reads them.
- **F8. The owner question understates the loss.** (RULING-2; coordinator) V. "2.55 at most" is the ratio on the text that is COSTLIEST for a pattern, not the largest slowdown, and it is taken from 30 texts in an order that changes from run to run (median 1.17 committed, 1.19, 1.24, 1.24 here). Over all the probe texts the largest slowdown per pattern is: median 1.28, 29 of 54 over 1.25, 10 over 2, **maximum 3.92**. The 3.92 is K199's own pattern `(?<=key=)[a-z]+[^#]*d(?:$|^)` on `key=ad` repeated; next 3.00 (`\x00|^\s*$` on blank lines), 2.73, 2.55, 2.52. None depends on a short text: the ratios are the same at 8, 16, 64 and 256 KiB, and the texts are plain lists of matches. Also absent: 5 of 54 dearer on ordinary text (up to 1.22); object size up to 1.62 (utf8 median 1.18, up to 2.05). **FIX-NOW, before the question reaches the owner.**
- **F9. The gate's own allowance is never offered.** (RULING-3, AGG-8) V: no off switch for the new row is named. The attempt scan stays in the tree, so a deny on the row is cheap; D195's rule asks for a public one where a mechanism can be slower; the table rule asks for a per-row deny and a printable winner. **FIX-NOW:** name the deny, the trace record and the listing; put the switch in `worst-text`.
- **F10. U-B deletes the losers' route while losers remain.** (RULING-5) V, recomputed from the note's evidence. With the better of the two cures per pattern, 24 of 34 line-start patterns are dearer on ordinary text (up to 2.69) and 9 are over 1.25 on their costliest text (up to 3.27). D228: losers keep today's route by a general rule. The owner question covers only the other 54. **FIX-NOW:** the row goes only for patterns the design's rule shows do not lose; these numbers go to the owner with U-B.
- **F11. K238 is not cured for the one realistic pattern in utf8.** (RULING-9) V. The ModSecurity pattern reaches the size cap with the row, loses its match-here machine and still reads the subject (606,286 to 213,113 instructions at 16 KiB). **FIX-NOW** in (d); the design counts patterns that newly reach a size rung.
- **F12. K199 stays open for `\G` on some branches.** (RULING-10) V: `(?:\G|b)[a-c]+\d` on `b` repeated, 67 million to 1,074 million instructions from 4 to 16 KiB, the same with the row. **FIX-NOW:** say so, and re-scope K199 at landing.

### Design and seams
- **F13. `pinned` outranks what the attempt scan cannot host.** (AGG-5) critic. `^\p{L}+` on the stepped form is listed as a planned row that fits; it is start-pinned, so it is still refused; `^\w+(?<=ab)c` stays on the VM. **FIX-NOW:** a row above `pinned` for these, or strike the unlock.
- **F14. The table's input decides whether RM-1 is identical, and its pin fact is not known everywhere it is asked.** (FIRSTUNIT-1, -2, -13; AGG-7) V for the two `{0}` witnesses' route today and for the epoch check. Asked of the tree instead of the NFA, six patterns such as `(?:\G){0}[a-z]+@x` move to the attempt scan. Selection runs before the pin fact is sealed, and asking early is an internal error. S13's two walks differ (one looks into lookarounds), so moving S13 inside RM-1 changes diagnostics. **FIX-NOW:** RM-1 is asked of the NFA; S13 leaves RM-1 and becomes a tree-level upper bound in U-A.
- **F15. A VM test lever would move the DFA's scan.** (FIRSTUNIT-3, SITEMAP-5, AGG-7) V by reading: `start_anchor` is emptied by the VM_ANCHOR_BOUND key (facts.def). `^abc|\b\Bx` also shows the fact and the machine disagree outside the corpus. **FIX-NOW:** `pinned` reads the property without that denial; state a one-way implication, not "agree".
- **F16. "Selection asks the table (driver layer, downward)" is a call upward.** (RULING-12, REGISTER-5) V: src/CLAUDE.md orders opt before gen before driver. **FIX-NOW:** the table lives at or below the lowest layer that asks it.
- **F17. A ruled home for "every start follows one of these bytes" is not cited.** (RULING-7, AGG-4) V for D168's text. D168's per-offset record at offset -1, with the "absent" bit left unbuilt "until a reader needs them", is this fact; the choice between searching the newline and searching the body is [LOOK-LOCATE]'s span choice, the kit's. The note gives it to pcrec (design item 6). **FIX-NOW:** cite D168, D221 and [LOOK-LOCATE]; say which of S9 and item 6 remains pcrec's.
- **F18. U-B carries [LINE-START-LOCATE], which waits for the owner's word.** (RULING-6) V for the row's text. D228's exception covers `^` on the ordinary scan; D212 addendum 4 covers the kit's steps, not S9. "REQ-OPEN: none" is wrong. **FIX-NOW:** a second owner question, `line-start-go`.
- **F19. The plan row's size comparison and its bench witness are missing.** (RULING-8) V for the numbers. The witness (concat-sqli) grows 1.35 times, the split was recorded at 0.92 to 1.21; on ordinary text it gains 3 times. [MATCH-SPLIT] loses its trigger's witness. **FIX-NOW:** say both.
- **F20. K242 does not wait for U-B.** (RULING-11) V. S11 is not AS-IS: K242's own fix comes first, and S9 is a new member of its class. **FIX-NOW.**

### Site map, units and register
- **F21. `left_abs` has a second reader** (`up_abs`), and the trial never removed the flag. (SITEMAP-3) V. **FIX-NOW** in S4.
- **F22. S3 is more than a table row:** the readers that assume two contributor kinds (`grep CTXROW_`, 11 lines). (SITEMAP-4) critic. **FIX-NOW.**
- **F23. No site-map row for the machinery `^` newly meets on the ordinary arm** (scan edge, rev-end, cover, landmark walk, the pair proof). (SITEMAP-8) critic. **FIX-NOW:** one AS-IS row, a witness each in U-A.
- **F24. No row for the test tree, and no unit names its binding checks.** (SITEMAP-6, FIRSTUNIT-11) V for S1160, S3794, S4193 and the stamp witness. S1160's expected verdict flips when `^` reaches the reverse machine. **FIX-NOW:** first unit's list per unit.
- **F25. RM-2 can move a pattern outside the corpus.** (FIRSTUNIT-8) critic, today's bound re-read. `^a|(?<!\w)(?<!\W)x` gets a tighter, right bound. **FIX-NOW,** one sentence.
- **F26. U-A moves two line-start patterns a tree test cannot see.** (FIRSTUNIT-10) critic; one goes from 295 to 456 thousand instructions. **FIX-NOW:** name them under design item 2.
- **F27. K199's witness becomes a split once RM-3 asks the property.** (FIRSTUNIT-12) critic. Right answers, cheaper. **DOC.**
- **F28. S4 and S9 are remodels with no unit and no register row.** (REGISTER-11) **FIX-NOW:** S9's accessor, answering today's state everywhere, is its own no-mover unit before U-B.
- **F29. Register dispositions.** V for rows 2, 17, 19, 52 and the roadmap line. A-DFATOP names [ENG-ABS-CARET] as a ride-along trigger and is not looked up (REGISTER-1); the hub lines H-COUNTS, H-SITES, H-ABI and A-ENTRY (REGISTER-2); row 19 fires on "the next new declared table" (REGISTER-3); row 52's remainder rides first or is refused with a reason (REGISTER-6); row 17 does not close at U-A (REGISTER-7); row 2's reason is false (REGISTER-8); rows 3, 16, 22 are missing (REGISTER-9). **FIX-NOW,** all text.
- **F30. `line-start` is kept "for now" with no noted-deviation row, and the proposed row's event is circular.** (REGISTER-4, -10) **FIX-NOW:** critic's two row texts.
- **F31. Small texts.** 10 changed site-map rows, not 13 (SITEMAP-7, V); the seam table's round-trip column does not answer its question (AGG-9); D8, D63, D163, D147 and D191 addendum 2 omitted, a quote that is the guide's paraphrase, search_reread.md 5.2 and K202 to be corrected at landing, the 1,048 denominator (RULING-13). **DOC,** same revision.
- **F32. Evidence: two.py's text choice depends on hash order and stops at 30 texts.** (coordinator) V, three seeds. Lists sorted by length only, from a set. **FIX-NOW:** a total order, and the largest ratio over all texts (the coordinator's `ratio_all.py` does it).

## Probed and held
- Evidence re-run: forms (same counts), `--class some` (54 same, 0 different), split and line classes on ROW2, sites.sh.
- Growth: the 54 moved patterns and the 34 line-start ones, up to 60 texts each, find-all at 2 and 8 KiB: every one linear, 0 different answers; `(?m)^a[^q]*q$` was times 16 and is times 4.
- The premise on byte machines: aggregation 68,874 questions, 0 different; first unit's toy with the table in force against libpcre2, 287,530 questions in byte and 289,311 in utf8, 0 different.
- "Skip atom 0" is wrong, as the note says, more widely than `\Ga`. Today's loops do refuse `\A\Gx`. Without RM-3 every `^` split vanishes silently.
- RM-1 asked of the NFA and RM-2 as worded: 0 corpus differences, both encodings. None of the "not deleted" list loses its last reader.
- No existing table answers "which scan", so the new table is a first home, a sibling of LOCATE one step earlier.
- The owner's quotes match, except the one in F31. D228's general form, no build, no scan memory: kept.

## Standing questions
- Family: the start table's LOCATE slot, asked one step earlier because it decides which machines are built.
- General form: "a scan is chosen by which forms can HOST the pattern, then by which is cheapest". Unlocks: pinned patterns on the stepped form (trigger: its anchored entry lands); a product look-behind beside a pinned `^` on the DFA (trigger: U-A); `(?<=,)x` fronts (trigger: the kit's U5).

## Completeness by id
AGG 1 F2, 2 F4, 3 F5, 4 F3 F17, 5 F13, 6 F7, 7 F14 F15, 8 F9, 9 F31. FIRSTUNIT 1 2 13 F14, 3 F15, 4 F6, 5 F2, 6 F5, 7 F4, 8 F25, 9 F7, 10 F26, 11 F24, 12 F27. RULING 1 F3, 2 F8, 3 F9, 4 F7, 5 F10, 6 F18, 7 F17, 8 F19, 9 F11, 10 F12, 11 F20, 12 F16, 13 F31. REGISTER 1 2 3 6 7 8 9 F29, 4 10 F30, 5 F16, 11 F28. SITEMAP 1 F1, 2 F4, 3 F21, 4 F22, 5 F15, 6 F24, 7 F31, 8 F23. Coordinator F8, F32.

## Not verified
RULING's 14.4 times (F7), FIRSTUNIT's 2.03 million (F5) and 331 of 334 (F4); the lost split in F5 was seen by the coordinator only on the prototype without RM-3; and the items marked "critic" were read, not re-run. No test suite ran, so F24's bindings are by reading.

## Lessons for the guide
- A worst case is the largest RATIO over all texts, not the ratio on the costliest text.
- A comparison that skips "refused today" cannot see what an unlock miscompiles.

## Rulings (main, 2026-12-23)
Verdict accepted: one revision by a fresh architect (lane caretarch2), then a short re-check.
- **F1:** filed as K243, repeated by main on main's compiler; its own lane (compmatch) now. The three published versions answer right: the form is younger than they are.
- **F2 to F26, F28 to F30, F32 FIX-NOW** as proposed. Main's readings where a finding leaves a choice:
  - F2: the refusal stays in U-A. The set of every CHARACTER is what lifts it, as its own unit; the note names it and does not decide it.
  - F3, F6, F14: the table's rows ask a property of a pattern that HOLDS a start anchor; asked of the NFA.
  - F4: "stay" means byte identity, and that is U-A's gate, its exceptions named one by one.
  - F5: a row "the ordinary scan's machines do not fit: attempt scan". No pattern goes from the DFA to the VM by this feature.
  - F8: the question carries the largest ratio over all texts, the median, how many are over 1.25 and over 2, the patterns dearer on ordinary text, and size.
  - F9: a public deny for the row (D195: it can be slower), a trace record and a listing row.
  - F10: `line-start` goes only where the rule shows no loss; otherwise it stays with a noted-deviation row (F30).
  - F18: `line-start-go` is a second question to the owner, asked when U-B is ready, not now. U-A does not wait for it.
- **F27, F31 DOC,** same revision.
- Process: proposals 1 to 4 accepted (AR-10 to AR-13 or the next free numbers).
