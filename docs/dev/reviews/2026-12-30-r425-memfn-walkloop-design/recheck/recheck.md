# RECHECK critic (opus): memfn-walkloop-recheck

## Findings

### RECHECK-1 (CONFIRMED; answer; build-blocking for the bit-test writer) the bit-test candidacy admits sets the form cannot spell
§2.5 (and §3, §9 shape clause, §11 U1's "MASK/LO/SPAN and the negated case"). The candidacy rule reads the COMPARED
CONSTANTS ("3 or more written compares ... compared constants lie in one 64-value span"), but the form needs the MEMBERS
(or the NON-MEMBERS) to fit 64 values. Mixed one-sided + equality sets satisfy the first and neither of the second.
Repro (review tree build/pcrec, `-p rx --features all`, Pattern: headers checked):
- `[\xbe\xc3\xc8-\xff]` -> WV stop `== 190 || == 195 || >= 200` (3 compares, constants span 10): members span 65, non-members 199.
- `[\x00-(<F]` -> `<= 40 || == 60 || == 70` (3, span 30): members span 70, non-members 214.
- `(?i)[\x00-(<f]` -> `<= 40 || == 60 || == 70 || == 102` (4 compares, span 62): members 102, non-members 214.
All three are candidates by the text. The text then defines no form (SPAN <= 63 cannot hold either way). The prototype
`census2.py bitform` ASSERTS (crashes) at all three (`recheck/d1/bt_check.py t1.c t2.c t4.c`). A writer that follows the
words "LO the least member, SPAN the largest minus LO" with SPAN 65 computes `& 63u` wrap: byte 255 (a member) answers
NOT a stop -> a missed match (computed over 256 bytes, recheck/d1: exactly [255] differs; not compiled). The population hides it: 0 of the
98 3-5-compare candidate sites in `R/rerun/pop/*/a.c` are of this kind (all 98 OK over 256 bytes, mine and the prototype's).
Fix shape: define candidacy on the SET (members span <= 63, or non-members span <= 63), not on the constants; the shape
check's bit-test clause (§9) must use the same definition, and a witness of this kind joins S5994/S5998's rows.
Effort S; blast radius: the writer, the predicate's clause, the shape check, the "91" count (unchanged on the population).

### RECHECK-2 (CONFIRMED; maintenance, low; not urgent: U3 writes it after R-67) the prototype's exclusivity is narrower than §4 rule 2
§4 rule 2 says EXCLUSIVITY covers every inserted `#undef`/`#define` of a `_MF<digits>_W<letter>` name; `u3place.py:69`
(`place_lint`) tests `_MF\d+_W[VLT]\b` only. Repro (pure text, U3 tree f3584b24e ON/OFF for `\b(\d{4})\b --no-captures`
armv8-a, R-67 text by census2, `recheck/d3/mut.py`): appending `#undef RX_MF1_WQ` / `#define RX_MF1_WQ(x) x` after the WL
pair: place_lint CLEAN, a lint written from §4's text RED. Today no `_WQ` exists, so no answer moves; the risk is that
U3's build ports the prototype's regex and the "general form" silently stops at three letters (the next family member,
see the sibling note in drill 4/6). Fix: the lint's regex is the text's (`_W[A-Za-z]`), and one control with an unknown
letter joins the 51. Effort XS.
All other §4 non-copies I tried are RED in both (12 mutations, see PROBED-AND-HELD).

### RECHECK-3 (CONFIRMED; doc + design wording; ride with RECHECK-1's fix) the negated case is 7 of 91, not 3, and "compared constants" has two plan readings
§2.5 says the negated form (non-members) applies at "3 of 91: `c0029`, `c0034`, `c0156`". Over `R/rerun/pop/*/r.c` the
prototype writes the negated test (`!(!((0x..`) at 7 rows: c0029, c0034, c0156, c0157, c0264, c0309, c0347 (all 4-compare
`<= a || (b..c) || >= d` sets; `recheck/d4/defs.py`, a 256-byte evaluation of each WV stop). Second, §3/§10a say the plan
decides candidacy from "the set's constants"; in plan terms (kit_pos_ranges) the WRITTEN constants are the range ends
other than an edge 0/255, while a build reading the ranges' lo/hi (0 and 255 included) gets a members-only rule that
drops exactly these 7 to the chain (and RECHECK-1's sets would still pass the written-constant reading). The definition
that is unambiguous in plan terms AND closes RECHECK-1: ">= 3 compares (kit_set_cmps) and (members span <= 63 or
non-members span <= 63)". Over the population it classifies identically to rev 2's (0 of 389 compare walks differ:
91 + 7 five-compare candidates, 0 new), so no count, size or fold claim moves. Effort XS (a sentence and the count).

### RECHECK-4 (CONFIRMED; build-blocking for the D252 check's first run; design + doc) clause (a) reds more than targets.def, and its "table" is undefined
§10a clause (a), §12 Q7 (`d252-desc`), R-6 (d252-desc = YES, "re-word targets.def's descriptions"). Grep at the review
tree, comments cut by hand (`grep -n -i -E '"[^"]*(gcc|clang|__GNUC__|_MSC_VER|__INTEL_COMPILER|icc|msvc)[^"]*"' memfn/src/*.[ch]`
plus the .def grep):
- TRUE reds §10a does not list: `memfn/src/runcmp.c:119` and `:130`, the `rows[]` table's free-text docs of `overlap`
  ("where gcc's constant memcmp decomposes ...") and `memcmp` ("which gcc lowers ..."). These are CALLER-VISIBLE:
  `src/dump/axes_dump.c:756` prints `r->doc` live into the axes dump (run-overlap). So the first run reds 5 rows, not 3;
  the ruled d252-desc covers only targets.def's 3; re-wording runcmp's 2 moves the axes-dump output (pins + the
  "spec hunk if printed to a caller" half of R-6 now actually applies, `docs/spec/tuning.md` §2.38 region). Either the
  build re-words them too (a ruling: d252-desc's scope) or main declares the doc column.
- AMBIGUITY that decides false positives: (a) says "every ROW of every kit table ... in any field" with tables "such as
  `ren_fn[]`, `ren_loop[]`": there are 49 static const arrays in memfn/src (my grep), no rule picks which are tables. And
  `targets.c:110` `target_c_table[]`'s `needs` field VALUE is `MF_NEEDS(attr)` = the target region text, holding
  `#if defined(__clang__)` and `#pragma GCC`: read as values (expanded), (a) reds every SIMD target row, contradicting
  (c), which LISTS targets.c's region text as allowed. Read as source text, the row is `{ needs }` and passes. R-D252b
  permits it (the form's macro holds the #if), so (a) must be specified as the SOURCE TEXT of rows (the .def rows and
  named arrays), and the array list must be enumerated (or "every static const array of a struct with a string field").
- No false positive from substrings today (`icc`/`gcc` inside other words: 0 outside comments; comments in levels.def,
  formlevels.def, targets.def mention gcc and must be cut, as §10a says).
Effort S; blast radius: the check's first-run list, d252-desc's ruling scope, axes-dump pins.

### RECHECK-5 (CONFIRMED as a gap in the check, 0 violations today; design, low) no clause reds a compiler test in pcrec's OWN source; S5999's plant has no field to go in
§10a (a)-(d), S5999. R-D252 (1) is about the output not depending on the compiler. The most direct way to break it is
a `#if defined(__clang__)` / `#ifdef __GNUC__` in pcrec's or the kit's own C (the compiler that BUILT pcrec picks the
text). (a) reads table rows, (b) "an option name, a probe or an environment read", (c) only C STRING LITERALS. A
preprocessor test in `memfn/src/window_ren.c` (for example inside a `walk_loop_holds` predicate, which a table row
names only by a function pointer, so (a) never sees its body) is in none of these unless "probe" is read to include it.
Today: 0 such lines in src/ memfn/src/ cli/ lib/ shared/ (grep of `#if/#ifdef/#elif` naming `__GNUC__|__clang__|_MSC_VER|__INTEL_COMPILER`),
so it is a gap, not a violation. Fix: (b) names "a preprocessor conditional on a compiler macro in pcrec's own sources"
and gets one in-script control (a `#ifdef __clang__` planted in a kit .c). Separately, S5999's plant is "an
`options.def` row whose ADMISSION names `__clang__`", but `MF_OPT(name, kind, budget, layer, doc)` has no admission
field (`memfn/src/options.def:12`): the plant only fits in `doc` (which tests the free-text rule) or the name. Aim it at
a row that HAS a condition (a `ren_*` row's predicate's source, or a `levels.def` admission) so it tests R-D252b's
"no row, condition, cost or limit". Effort XS.

## r425 by id

- LOOP-1: ANSWERED (§6, §9 S5992): the answer leg is the two-sided guard-page driver; S5992's net moved to it (end mode). Not re-run by me (taken from stage2b_all.out).
- LOOP-2: ANSWERED (§7): sizes 614/655/724 reproduced by the coordinator's stage-1 re-run; handle named 41..45 times (median 42), re-counted over the 365 r.c - a.c pairs.
- LOOP-3: ANSWERED (§2.2): P = S + C, L = S + (N > w ? N - w : 0), P[d] hand-executed at N <= w, C > N - w, C = N, d = w: no pointer past S + N, today's bound; the premise C <= N holds at every population site (lo = scan_position = search_from after `if (search_from > subject_length) return`, 606 of 606) and at 9 hand patterns (lookbehind, \G, prefix, d = 1/2); d < 0 declined. 9 d > 0 rows all d <= w.
- LOOP-4: ANSWERED (§4): place clause both ways; 12 extra non-copies RED (one prototype-vs-text gap, RECHECK-2).
- LOOP-5: ANSWERED (§2.3, §8.1): U1b withdrawn; guard class 34 (14/23/3) re-derived over the 190 list rows.
- LOOP-6: ANSWERED (§8.1): one rule, main's, stratum c whole; table/five nulls.
- LOOP-7: ANSWERED (§3, R-4): table walks keep today's text; 60 table + 10 five list rows byte-identical under the predicate (re-derived).
- LOOP-8: ANSWERED (§6): planted matches + floor; first run's 6 under-floor rows fixed and re-run (taken from the evidence, not re-run).
- LOOP-9: ANSWERED (§4): leg (d) general form; my mutation of a #define in rx__search's body is RED.
- LOOP-10: ANSWERED (§8.2, R-4): done-when is part 2 on the frozen list alone.
- LOOP-11: ANSWERED (§6): forced arms are the text edit of R-67's own condition line.
- LOOP-12: PARTLY (§2.5): the bit-test form is right at all 98 population candidates (91 + 7 five), but the candidacy rule admits sets the form cannot spell (RECHECK-1) and the negated count is 7, not 3 (RECHECK-3).

## PROBED-AND-HELD

- Drill 1 (§2.5): the form over 256 byte values equals the WV chain at all 98 population 3-5 compare candidates (my writer from the text and census2's bitform, 0 differ); unsigned arithmetic `(unsigned)(int - LO)` wraps negatives above SPAN (correct); SPAN 63, LO 0, member 255, P[d] at d > 0: no defect by reading. Constructed: 3 patterns (`[\xbe\xc3\xc8-\xff]`, `[\x00-(<F]`, `(?i)[\x00-(<f]`) -> RECHECK-1. Witness sizes: sets of 3..5 compares, constants span 8..63.
- Drill 2 (§2.2): HELD (see LOOP-3 line). 9 hand patterns compiled, 606 population statements read.
- Drill 3 (§4): 13 mutations on U3 real text (`\b(\d{4})\b --no-captures`, armv8-a; trailing space, CRLF, `# undef`, B under `#undef ..._WT`, MF2 pair, `_WT` pair, pair before the WV pair, `#if 0` / `#ifdef __clang__` wraps, `#define`/`#undef` in a body, indented `#undef`): all RED in a lint written from §4's text and in place_lint, except `_WQ` (RECHECK-2). "Nothing else between" is well defined as consecutive inserted lines. Every refusal is text-only (no compiler). Two walk sites in one artifact: not constructible today (handle 1 only), so "another site's B" was tested by an MF2 rename only. Function bodies are column-0 braces in every ON artifact read (24/24).
- Drill 4 (§3): the plan carries every fact the rule reads (`wf_plan` set[stop_ix], off[stop_ix] = d, chi = w, table[] for SLOT-1, strm row); kit_set_cmps counts exactly kit_set_test's written compares, so the plan's count equals the prototype's regex count by construction; the 120 `c` rows' cmps column equals the prototype's count at 120 of 120. C-table walks (zero compares in text) are out by SLOT-1.
- Drill 5 (§8): 190 list rows built at the review tree (`--features all ARGS`, under watchdog): 120 c rows hold `_WL(`, 26 bit test (13 c3, 13 c4), 34 guard (14 left, 23 right, 3 both), 0 table/five rows moved: all four claims reproduced. §8.1 against the rule: no clause added or dropped; rev 2 makes `five` a byte-identity null where the rule asks machine-code equality (stricter, fine); §8.1 does not restate "different matches between arms fail it" (§6 carries it) and VOID; part 1 is a report, which the rule allows beside the verdict.
- Drill 6 (§10a): items 1-4 hold by reading against R-D252/R-D252b (the row reads facts only; the #if is only in WL's define); (a) true reds 5 not 3 (RECHECK-4); (c) can fail (a new literal); (d) can fail (control: gcc arm cut); a compiler test in pcrec's own source is not covered (RECHECK-5).
- Sibling of a family / general form: WV, WT, WL are the `_MF<h>_W<letter>` family and rev 2 names its general form (place clause over "every macro that names it", leg (d) for any name); the prototype stops at three letters (RECHECK-2). The bit test is a second spelling of a SET TEST (kit_set_test's sibling); today it is written only in WL's gcc arm. Unlock: a `kit_set_test` bit mode usable by any set writer; trigger: a static fold scan flagging a forward jump in another set-test loop (e.g. the five-compare band, already 0/33 measured, §2.5), D77.
- Budget used: about 230 invocations (5 + 9 + 7 pcrec drill compiles, 190 list builds, 2 U3 emits, python only otherwise).

## End

CRITIC COMPLETE
