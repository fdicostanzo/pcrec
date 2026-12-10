# CRITIC readiness-tests: vlb5 (r124)

## Findings

### READINESS-TESTS-1 — §6.2.5 `{0}`-hides-unbounded row: HEAD compiles FOUR of five cells, not three plus the last (CONFIRMED)
- Design §6.2.5 row "`{0}` hides an unbounded construct (stage-1 HEAD divergence)": "(pcrec COMPILES the first three and the last today)". That leaves the fourth cell, `(a+)(?<=\1{0}x)y`, as refused at HEAD.
- Repro: `kit/pc.sh '(a+)(?<=\1{0}x)y'` at 2930c53ba -> `COMPILE OK`. libpcre2 10.46 -> `ERR 125 @4` (as the table says). So at HEAD all five cells compile, and all five are pcrec-only accepts.
- Not drift. mod_lookaround.c and mrl.c are unchanged since a1488f59d. Rule 0 at HEAD reads the width: `\1{0}` gives cwmax 0, not unknown. That is the same "rule 0 reads `hi`" fact the design's own G3 row uses. So the statement was already incomplete at rev 5.2.
- Effect: the lexical-bound class that stage 2 newly refuses has one more member than the row implies. That matters for gate 2's "newly-refused set ... must be exactly the build's own count", for gate 7's lexical-bound row population, and for the K-row/known-issues text that lists HEAD's pcrec-only accepts. The answer stage 2 gives (order 4) is unchanged and right.
- Severity: doc. Effort: one word ("all five"). Blast radius: §6.2.5 row; any HEAD-divergence list copied from it (§0 G1 / known_issues draft). Design §6.2.5, line ~2793 of the subject.

### READINESS-TESTS-2 — §6.2.5 G17 row: "(pre-existing)" holds for one cell of three. At HEAD the other two print the CEILING sentence, and stage 2 moves both (CONFIRMED)
- Row "`[vlb3 G17]` `[vlb4 RDY-5]` reason follows the table's order (pre-existing)". Stage 2 says "order 4 (the unbounded sentence) for all three".
- HEAD at 2930c53ba (kit/pc.sh):
  - `(?<=(?:b{60000}){2}|c+)x` -> unbounded @0. It already diverges from libpcre2's 187, so it is pre-existing.
  - `(?<=(?:a{40000}){2}(?:a+){0})y` -> "must match at most 65535 characters (this one has 80000)" @0. That AGREES with libpcre2's 187 @0.
  - `(?<=(?:a+){0}(?:a{40000}){2})y` -> the same ceiling sentence @0. libpcre2 gives 125 @0.
- So stage 2 (`hs` first, RDY-5) gives the second cell a NEW reason divergence and removes one from the third. Neither is pre-existing. HEAD reaches the ceiling there only because it does not see the `{0}` unbounded construct (READINESS-TESTS-1's class).
- Fix: re-label the row "(the first cell pre-existing; the second and third MOVE: HEAD prints the ceiling sentence)". Gate 7, which pins sentences, should pin cell 2's unbounded sentence with the K-row comment, so the reason move is on purpose. D26 tier 2 (reason only); no answer changes.
- Severity: doc. Effort: one line. Blast radius: §6.2.5 row, the K-row text, gate 7's precedence rows.

### READINESS-TESTS-3 — a new reader of rule 0's sentence, `tests/fuzz/fuzz.py`, landed after the freeze and is missing from V5/V6's reader lists (CONFIRMED)
- Commit 11e7a377c (2026-11-11, "fuzz: count the [VLOOKBEHIND] stage-2 refusal as a named known class (+ --self-test)") added a known-divergence class to `tests/fuzz/fuzz.py`. It came the day after rev 5.2's freeze. The class is keyed on the literal HEAD sentence, `_VLB_STAGE2_MSG = "a lookbehind containing a backreference, a variable or a consuming callout is not implemented"` (fuzz.py:877). Readers: `is_known_vlookbehind_stage2_refusal` (:879), the self-test asserts (:886-891), `stats["vlb_stage2"]` (:938, :1213), and the printed line (:1309).
- Its comment (fuzz.py:874-876): "THIS CLASS RETIRES when [VLOOKBEHIND] stage 2 lands: delete _VLB_STAGE2_MSG, is_known_vlookbehind_stage2_refusal, its stats key, its printed line and its self-test rows (the stage-2 brief is told to)". No such instruction exists in the design. §6.2.9 V3/V5/V6 never name fuzz.py, so the brief the build lane gets from the design does not carry it.
- Failure scenario: stage 2 re-words rule 0's sentence (§6.2.8, G6: "a lookbehind whose length depends on ..."). The substring then never matches again. The class silently counts 0 forever, and its self-test still passes, because it asserts on the constant itself (a control sharing its source with what it controls, learnings §3). Any surviving rule-0 pcrec-only refusal the fuzzer meets falls into the general "pcrec REJECTS, pcre2 ACCEPTS" bucket instead. That bucket is the RIGHT place for it after stage 2, so no answer is wrong. The cost is a stale class plus a comment promising a brief that does not exist.
- Fix: add `tests/fuzz/fuzz.py` (the five sites above) to V6's reader column as a RETIRE in the landing, per its own comment. The build re-grep (K35) would likely find it by the sentence, but the design's list is what the brief copies.
- Severity: maintenance. Effort: one reader-list entry. Blast radius: fuzz stats only.

### READINESS-TESTS-4 — V7: the D27 extract leaves DC-5's cell out, and two of its own rules predict a different offset for it (CONFIRMED by reading; the libpcre2 cell verified)
- Design §6.2.5 row "`[vlb4 RDY-1]` stage 1, settled at parse": `[vlb4 DC-5]` `(?<=a(?(DEFINE)(?<=b+))c+)x` -> the OUTER @0. libpcre2 10.46 gives `ERR 125 @0` (kit/ora.py), and HEAD gives unbounded @15. Gate 7 pins it at @0 (§6.2.6 item 7, "An unmet lookbehind at parse").
- `docs/design/vlb_d27_extract.md` at 2930c53ba was last cut in a1488f59d, and it is otherwise current with rev 5.2. It never states this cell, and its rules collide on it:
  - §2's last paragraph says "A lookbehind met on the way is read at that point: one nested in it ...", reported "at the offset of the innermost lookbehind being read".
  - §5 item 5 says a lookbehind inside a DEFINE inside a lookbehind is refused "at the inner lookbehind's offset".
  - Read together, a blinded author predicts @15, the inner's offset. The promise is @0: the DEFINE-nested lookbehind is NOT met on the way, and the outer's `c+` is the first fault.
  - Nothing in §1.6 ("A DEFINE body ... contributes nothing") says the nested lookbehind is unmet for ORDER purposes.
- Failure scenario: the D27 author writes the cell at @15. Against the build, which follows the design's @0, the cell goes red, or it goes green against a wrong build. Either way the cell certifies the wrong promise.
- Fix: add one sentence plus the cell to the extract's §2 ordering paragraph: "a lookbehind inside a `(?(DEFINE)...)` body is not met on the way: `(?<=a(?(DEFINE)(?<=b+))c+)x` is refused @0 (the outer)". Re-cut it (docs/design/CLAUDE.md: never edit it on its own).
- Second, smaller fidelity gap in the same file (§4). §6.2.5's G20 row has THREE UTF cells, including Kelvin FIRST (`Kkx` with U+212A first -> [1-3); libpcre2 bytes (3,5) = characters [1-3), verified). The extract lists `kKx` twice instead: plain, then "where K is U+212A". So the different-byte-length-first cell is gone.
- Severity: doc (D27 promise). Effort: two sentences, then a re-cut. Blast radius: V7 / stage 0 only.

## Unit verdicts

- V4 (spec hunks): READY. Every "from" text in §6.2.8 occurs verbatim at 2930c53ba. That covers pattern_language.md §2.4 shapes 5 and 7, §7.3¶6, §7.4¶5 (the three-member sentence and the zero-width sentence), §7.4¶5a ("has no length", "a call inside a nested lookbehind is"), §9¶2 and §9¶2a; vars.md §6's row; match_api.md §9.4¶2 (byte-identical to a1488f59d); and cli.md §2.13¶1 (both sentences). No new spec reader of the reference-lookbehind refusal has appeared since the freeze.
- V5 (corpus and pins): READY WITH LISTED TEXT FIXES (READINESS-TESTS-1, -2: two §6.2.5 HEAD statements; -3: add the fuzz.py reader).
- V6 (checks, gates, sabotage rows): READY WITH LISTED TEXT FIXES (READINESS-TESTS-3: the fuzz.py known class retires in the landing).
- V7 (D27 extract): READY TO BRIEF WITH LISTED TEXT FIXES (READINESS-TESTS-4: re-cut to add the DEFINE-nested ordering sentence, DC-5's cell and the Kelvin-first cell).

## PROBED-AND-HELD

- (b) The §6.2.5 acceptance table: all 79 rows, 247 cells. That is every backtick pattern in the table, plus the spellings expanded on `(?<n>a|bc)` / `(a|bc)` (8), the 35535 twin, the 25-step reference chain, and a reconstructed 25-step call chain. Each cell went through libpcre2 10.46 (ctypes, with `PCRE2_INFO_MAXLOOKBEHIND` = info 15) and through pcrec at 2930c53ba.
  - Every libpcre2 verdict, error code, offset and lb holds as stated (247/247). That includes @192 and @292 for the two 25-step chains; my reconstructed call chain reproduces the design's @292.
  - Every stated subject span holds (16 subjects), including the three UTF caseless byte-span cells.
  - Every stated HEAD verdict holds except READINESS-TESTS-1 (one cell). Checked: compiles-at-HEAD claims in rows 14, 34, 51 (4 of 5 stated), 52, 54 and 58; HEAD offsets @2/@2/@8/@9/@25/@11, @6/@6/@7/@9/@10/@15 (controls @5/@4/@7), @23, @19/@25, @0 (row 46), @16 and @2 ×3; "HEAD agrees" (row 44, 4/4); the row-49 HEAD split; the call twin, whose run gives nomatch on `a` and `frames` on `aa`, as stated.
  - G17's HEAD reasons are covered in READINESS-TESTS-2.
- HEAD refusal sentences: five distinct lookbehind sentences across the 247 cells:
  - rule 0 (135), the same as the LBN text in run_reject_tests.sh:1993;
  - unbounded (63);
  - the ceiling with its figure (2, "this one has 80000");
  - the 255 cap (1);
  - module branch-reset (9) and verbs (1).
  None has changed from the sentences the design quotes.
- Witness lengths: patterns 4 to 303 characters; subjects 2 to 5 characters (UTF up to 5 bytes).
- pcrec compiles used: 249 of this lens's 400 (247 table cells, 1 call-twin run, 1 `--emit-facts`).
- V5 corpus: refused.rxt:165 `(a)(?<=\1)x` and :176 `(a|bc)(?<=\1)x` (perr); gated.rxt:127 (perr, the capability-tier holder); d27/refusals.rxt:186 and :191; gen_corpus.py:730, 738 and 849 (3 cells); d27/gen_refusals.py:79-80. That is 5 rows and 2 distinct patterns, as §8 says. The only drift since a1488f59d is a `match-start-reset` feature-list addition on other rows. A regex sweep of every tests/**/*.rxt found no other backreference-inside-lookbehind row.
- Gate scripts:
  - run_lookaround_diff.sh:444 `VLB_ACC_EXPECT=... pcre2only=2 bad=0` is byte-identical to the freeze (the only change since is the FEATS list gaining match-start-reset).
  - vlb_accept.py is unchanged; its "stage-2 backreference rows" comment is at :24/:71 and EXTRA at :72.
  - run_lookbehind_call_sweep.py:33's population claim is present and unchanged.
  - run_reject_tests.sh:1993-1996 holds LBN plus the three shape-5 rows, with `(a)(?<=\1)x` @3. Its coverage line is at :2648.
  - tests/codegen/run_recursion_identity.sh exists (§6.2.6 names it by basename).
  - docs/testing.md:404/406 has the `test-recursion-lbsweep` paragraph and no gate-3 text, as stated.
  - The ctypes binding has no pattern_info yet (the design adds it).
  - Gate 8 control: `--emit-facts '(a|bc)\1$'` still prints `RX_END_WINDOW "none"`. The facts listing format changed around it, but the line is intact.
- Sabotage rows: `scripts/m6read_check_sab_anchors.py` at the review tree gives rc=0, 1441 rows / 1503 anchor sites resolve, and 81 runner plants apply.
  - The 8 moving rows (S172, S1981, S171, S-U10, S1454, S1455, S1490, S170) are unchanged since a1488f59d (empty diff).
  - Their anchors read as the design describes: S172's `p->n++` sort in postresolve.c; S1981's `pcrec_cwmax_static(br[i])` at mod_lookaround.c:324, whose SAB_DOC_FIGURE still names the `(a)(?<=\1)x` row; S1454's call at postresolve.c:155; S171/S-U10's publish visits at callgraph.c:879/858; S1455/S1490's `case A_LOOK:` in cg_length_calls (callgraph.c:929).
  - Of the 33 mech rows anchored in mod_lookaround.c, postresolve.c, callgraph.c, mrl.c and mod_recursion.c, none was added or changed since the freeze. So no unlisted moving row has appeared. SV1-SV19 are new rows and have no anchors to check yet.
- V7: the extract was last cut in a1488f59d (the DC-1..DC-9 commit) and is untouched since.
  - Its §0 matches §6.2.8: shapes, §7.3¶6, ¶5, ¶5c, ¶5a, §9¶2a classes 1/2/5, cli.md.
  - Its §2/§3 cells are a subset of §6.2.5 with the same offsets.
  - Its extract-only cells hold under libpcre2: `(?<=(?<=c+)a{1,300})x` @4, `(?<=b+\1)(c(?<=d+))x` @0, `(a|bc)(?<!\1)x` nomatch on `bcax`.

CRITIC COMPLETE
