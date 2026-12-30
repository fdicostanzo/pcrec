# Review r415 — memfn-walkmacro-code: R-64 U2', the walk macro in the default output (code) — RULED (kit manager, 2026-12-29): every proposed disposition ACCEPTED; F14 goes to main

- **Subject:** lane/memfn-r64u2p @ `1bec7f47ebf34ce7cb6929808cb336f1f9da89b7` (re-derived: local and origin agree). BASE `1c85db268` (the lane's parent = origin/main 3a139fb2d + walk_vector.md rev 4/4.1 docs). Compiler code (`src memfn/src cli lib`) changed only in 69d209b6b; de44e34dc and later touch tests, scripts and docs (see FREEZE NOTES).
- **Promise:** docs/design/memfn/walk_vector.md rev 4.1 (§0, §6, §9.2, §9.4) at SUBJECT; D240 add. 1; memfn/docs/requests.md "R-64: `walk-function-default` ANSWERED"; r414's RULINGS section; the lane rulings file r64u2p_rulings.md R-1..R-6 (read from the lane worktree, md5 ac51a9c8, unchanged through the round).
- **Mode:** code. Coordinator crit-memfn-walkmacro-code (opus). The round was set up with a review tree at SUBJECT and a BASE export, both built with gcc-16 (unlocked, about 4 min); a U2NOW tree (the BASE export plus `794c3c778..2ec23723d -- memfn/src`, applied cleanly); one plant per sabotage row (S5665, S5667, S5890, S5891, S5899); and a read-only pcrec-bench clone (github 0f301924, 412 patterns, the same count as the x86 box). Every row's SAB_REACH ran on its plant and on the clean tree, and each one tells them apart.
- **Verdict (proposed):** there is NO answer-level and NO speed-level finding. The macro default is token- and machine-code-identical on every class probed, beyond the census population too. Both censuses' verdicts stand under the defects found in the census tool. Nine FIX-NOW items, all small: two spec contradictions (D80), one caller line, a test witness that never reaches its exemption, one missing sabotage row, and four check-tool repairs. U2' may land once the FIX-NOW items are in. None of them needs the census re-run.

## Lenses as run

| lens | model | one question | why chosen |
|---|---|---|---|
| identity | opus | Is the expanded macro today's loop token for token and machine code for machine code at every class the kit can emit, and where could that identity silently stop holding? Also: the sibling-family and general-form standing questions. | emitted C, an identity claim (emitted vs replaced + soundness) |
| checks | opus | Can each check that holds the macro's shape fail on the defect it names, and does it reach its site? Owns every plant. | checks / sabotage rows (check adequacy); more than 3 rows moved |
| census | opus | Are the census and token tools sound CHECKS of §0.4's done-when (vacuity, floors, U2NOW, Mach-O)? Plus main's required 381/20 question. | a measured done-when whose tool is new (measurement + check adequacy) |
| readers | opus | Was every reader and pin re-aimed (by grep, before reading §0.7), and is the spec (D80) true of the built compiler? | readers re-aimed, the (B) re-pin with no abi step, caller-facing contract |
| house | sonnet | House C and script discipline (coding.md, style.md, memfn rules), plus parallelism and complexity of the new runners. | plain C structure; long runners (the owner's parallelism item) |
| verifier | opus | Re-run every CONFIRMED finding that would change code, a script, a spec or a design sentence (12 items). | required by the launcher (r414 skipped it) |

## Which lens caught what
- identity: F1 (with checks and readers), F7, F8, F9; it also measured the size edge that F14 rests on.
- checks: F1, F2, F3, F4, F5, F6.
- census: F10, F11, F12, and main's 381/20 answer.
- readers: F1, F13, F14, F15, F16.
- house: F15 (with readers), F17, F18, F19, F20, F21.

## Main's 381/20 question (answer)
On the x86 run, the 381 LISTED rows all carry one reason, `no-macro-in-NEW`, and all have text_moved=n:
- 380 are bench rows. 375 have U2NOW `ok`. The other 5 (b0002, b0005, b0027, b0128, b0134) have U2NOW `deny-differs`, a false flag caused by the tool's `.old.c` basename (F11).
- 1 is a population row, n0528 (`\b(\w\w)\b`, a shift-table finder).

The 20 REFUSED rows are all bench rows in state `refused` (both arms refuse); none is `one-arm-refused`.

**No walk site hides among them.** The census lens regenerated every row with the SUBJECT compiler under the census argv: 826 runs. All 413 non-admitted states reproduced, and U2's own x86 census has the same partition by id on all 1,018 rows. Over the 381 NEW artifacts it found:
- `_WV(` 0 times;
- the inline walk forms (`while (<H>c.. < <H>n`, `<H>k++`) 0 times;
- 101 memfn search sites, all memchr/memmem-anchored window advances or shift/hash finders, none a walk;
- U2NOW's default byte-identical to the subject's default on 381 of 381, so U2's function writer saw no walk there either.

The 20 refused rows produce no text, so they hold no site. The Mac's 1 listed row is n0528, for the same reason. The default text is host-independent here: no `-fmemfn-simd` is passed (cli.md §1.24¶1), and the 413/413 reproduction confirms it in practice. The one caveat is that the headline lumps `one-arm-refused` into `refused`, and no verdict term reads it (F10). Neither committed census holds such a row (V7).

## Findings and proposed dispositions

### F1 — The [facts-decisions] walk exemption is reached by no real witness; §0.7 item 12's premise is false (IDENTITY-1, CHECKS-2, READERS-2) — FIX-NOW
None of `tests/codegen/run_facts_checks.sh`'s eight witnesses (:371-377) holds a `#define RX_MF<h>_WV(` line at SUBJECT; the count is 0 of 8. `/user|/users` searches by B-memchr, and the `rx_mf1_c++` that §0.7 item 12 counted is the window's resume step, present at BASE too. So "goes RED at U2' on 2 of its 8 witnesses" is false, and only the synthetic in-script control exercises the exemption.

That control pins only "function-like vs value at handle 1". The broader regexes `_WV[(]`, `[(]` and the forbidden one-handle hand list `^#define RX_MF1_WV[(]` all pass it. On a real walk the exemption does matter: on `\d{8}` it is 39 vs 40 stamp rows.

**Fix:** add a walk witness (`\d{8}` and `\w`) to the spec list with a printed exempted-line count floored at 1, and add a handle-2 line to the control (it reds a one-handle list). Correct §0.7 item 12.

Severity: check reach (K35). Effort S. **Verifier V1: HOLDS.**

### F2 — No sabotage row plants the DEFINE side's parameter list (CHECKS-1) — FIX-NOW
S5890 and S5891 both plant the USE line (`window_find.c:196`). No row plants wf_fn_define's `kit_out(out, "#define %s(%s, %s, %s) %s\n", rc->WV, rc->S, rc->N, rc->C, t.p)` (`window_find.c:214`). wv_shape does red a define-side permutation today. But mutant M9 (WV_DEF's `\4n, \4c` loosened to `\w+, \w+`) is killed only by a crafted input, so a loosening of the define spelling passes mech.

**Fix:** one row (id from main) that writes `rc->S, rc->C, rc->N` at :214. Its nets are simdfloor's `uses [..] vs definitions []` and the ucp answers, as for S5890.

Severity: check-of-check. Effort S. **Verifier V2: HOLDS.**

### F3 — wv_shape's multi-site clauses are unwitnessed; the population has no artifact with two walk sites (CHECKS-3; identity's count) — PLAN, plus DOC
Mutant M3 (dropping `len(set(calls)) != len(calls)`, :321) and mutant M11 (the stem's handle untied from the name's, :295/:298) survive all 34 inputs. Every probed artifact holds at most one walk, always handle 1:
- 606 population rows;
- 52 identity artifacts;
- 31 compound and alternation probes.

So name uniqueness and the +97 two-digit figure rest on the design's argument alone (closed form, not measured). **DOC now:** say so in wrap_shape_check.py's header and §0.7 item 8. **PLAN:** a crafted two-site in-script control. Trigger: the first artifact with two walk sites, or U3 (whichever comes first). Severity: maintenance. Effort S. Not sent to the verifier: it is an absence claim, counted independently by two lenses.

### F4 — WVCALL's lookbehind does not keep the define head out; `calls_in` double-counts (CHECKS-6) — FIX-NOW
`(?<!#define )` does not fire on the match `X_MF1_WV(` inside `#define RX_MF1_WV(`. `calls_in` returns 2 for a one-site artifact, which shows in S5665's diagnostic as `calls=2`. Verdicts survive only through `wv_stem_ok`. The comment at :293-294 is false as stated.

**Fix:** `(?<!#define )\b` (or `(?<![\w])`). Effort XS. **Verifier V3: HOLDS.**

### F5 — Under `--every K` the sampled floor reds a clean tree (CHECKS-5) — FIX-NOW
At `--every 100` the utf8 cell gives movers 0 below floor 1, rc 1, on the clean tree. The byte cell sits on its edge (3 = 3). The fault is latent: no caller passes `--every` today (Makefile:1654; mech :4341). `span_vector_identity.py` scales its floor by the same rule.

**Fix:** apply no floor under sampling (memfn_arm.py's rule), or state the K range where the margin holds. Effort XS. **Verifier V4: HOLDS (latent).**

### F6 — S5665's stated red line is not the text the detector prints (CHECKS-4) — DOC
memfn_arm.py prints `WITNESS b'\\d{8}' did not differ under the deny`: the witness appears as bytes (`b'..'`), which the header's text lacks. Fix the header. Effort XS. The checks lens ran it on the plant (rc 1, 8 lines) and on the clean tree (rc 0). A quote claim, not sent to the verifier.

### F7 — The find writer now runs at DEFINE on a throwaway rc; identity rests on E-find's unconditional `s = 1` (IDENTITY-2) — DOC
`wf_fn_define` renders `wf_srch_find` on `wf_find_define`'s own `rc` (window_find.c:383-393, :208-216). The use phase runs no writer, so these rc side effects no longer reach the statement:
- `rc->used |= PARAM_S` in wf_b_walk_table (:121);
- the same in wf_member_of (window_text.c:109, :112).

Today it is harmless only because E-find's open passes `s = 1` (:349). A later change that adopts the floor's idiom (`rc->used & PARAM_S`, window_floor.c:23) would break identity on classes the corpus does not reach. **Fix:** a comment in wf_fn_define and wf_find_define stating the phase move and its condition (no rc effects reach the use). Effort XS. **Verifier V5: HOLDS (latent hazard).**

### F8 — The `walk-vector` caller line claims an abi exception that does not exist (IDENTITY-3) — FIX-NOW
`memfn/src/options.def:162-166`, printed by `--list-axes`, says "byte for byte (its `abi` digits aside)". U2' is no abi step, and the deny equals BASE including `.abi = 121` (3 of 3 probes, 52 artifacts by the identity lens). The registry row and tuning §2.43¶3c carry no such caveat, so the two caller-facing texts of one row disagree.

The string was copied from walk_vector.md §3.4.3's rev 4.1 W16 text, so the fix moves both. No test pins the prose. U3, which is an abi event, re-adds the caveat with its bump. Effort XS. **Verifier V6: HOLDS.**

### F9 — With the macro form, §3.7 row 61's per-member costs are a function's costs (IDENTITY-4) — DOC
A macro expanded inside the frame's `for (;;)` has `break`, `Q` and B-pair's loop state in scope. So naming B-memchr's or B-pair's find as a macro has zero code risk. The costs row 61 lists belong to U3's function form only. The text should say so, keeping the existing trigger (D77).

It should also state two cautions:
- a body holding `break` binds at the USE, so the use must stay directly inside the frame's loop;
- B-memchr's art-level effects would move to the define phase's order (the same root as F7).

Design text only. Effort S.

### F10 — The census tool lets a default-only refusal PASS, and takes its floor on trust (CENSUS-1) — FIX-NOW
u2p_census.py:170 marks a row `one-arm-refused`, :232 lumps it into the headline's `refused`, and no verdict term (:298-303) reads it. With `--floor` equal to the admitted count, a row where only the default refuses gives `CENSUS COMPLETE PASS`. Only the caller-chosen `--floor` (617 hard-coded in the job, 605 typed by hand on the Mac) guards against it.

The tool already reads U2's census, and could derive the floor from it or from the population's own walk count. **Fix:** count `one-arm-refused` separately, make it a STOP term, and name the floor's source in verdict.txt. Neither committed census has such a row (Mac 0, x86 0), so **both verdicts stand and no re-run is needed.** Effort S. **Verifier V7: HOLDS; verdicts stand.**

### F11 — U2NOW's deny is written as `<id>.old.c`; the size-cap diagnostics count the basename, so `deny-differs` is false (CENSUS-2) — FIX-NOW
The 5 x86 rows differ only by +4 bytes in `ENGINE_WHY` / `VM_PREFILTER_LANG_WHY`. Under the same basename the U2NOW deny equals OLD byte for byte. It has no verdict effect (the rows are listed). On an admitted size-cap row it would be a false VOID, failing closed. `deny-differs` is counted in no headline.

**Fix:** write U2NOW's deny to another one-letter dir under the same basename (the lane's own Mach-O lesson applied to text), and count deny-differs. Effort XS. **Verifier V8: HOLDS.**

### F12 — Two printed census counts overstate what was read (CENSUS-3) — DOC
- `TOKENS ... 1996 of 1996` includes the 381 listed rows, whose texts are byte-identical, so their equality holds by construction. The proof's population is the 617 compared rows.
- The Mac's `FUNC control tokens against U2's NEW: 0 equal, 0 differ` was given `--u2-new` but compared nothing (every row is old-text-moved). It prints no VACUOUS label, unlike INFO-LITERAL.

The U2NOW token line (605/617 equal) carries the control soundly. Wording only. Effort XS.

### F13 — The `span-vector-q16` deny sentences are false at SUBJECT, unamended in both spec places (READERS-1) — FIX-NOW (D80)
The two sentences are:
- registry.md §6¶8a, the `span-vector-q16` row: "the bytes of the build before this level";
- tuning.md §2.43¶3b: the same claim.

At SUBJECT, `[0-9]{30}` at `-fmemfn-simd=armv8-a --no-captures --memfn=no-span-vector-q16` carries the walk macro: base vs subject differ by 3 lines, with `_WV(` 0 vs 2. The subject's own control grep (`bytes are those of the build before`) misses this wording.

**Fix:** add "the walk macro aside (`walk-vector`, its own row)" to both, as for the other four, and widen the grep to `build before`. There is also a CANDIDATE: tuning.md §2.58¶2, the pres-ctx deny ("the pre-unit-4 text at every site"). It has the same shape, but co-occurrence was not shown in 10 probes; the cheap scoping is the manager's call. Effort XS. **Verifier V9: HOLDS (+ candidate).**

### F14 — The new cap-edge sentences say rung 4b gives "the same answers", which limits.md §8.4¶4a contradicts; ¶4a's "no artifact that compiled before changes" is made false (READERS-3; identity measured the edge) — FIX-NOW (D80, contract)
The new sentences are tuning.md §2.43¶3c and ¶3d ("the same answers") and the registry `walk-vector` row ("Answer-identical"). limits.md §8.4¶4a says instead: "Rung 4b is the one rung that can cost an answer" (the VM can give up where the DFA answers), and "no artifact that compiled before changes".

The verifier reproduced the edge AT SHIPPED CAPS with `build/pcrec -p rx --window-search-width=4095 --pattern '(?:[aeiou0-9_][A-Z]){1357}\s'`:
- the default ships `RX_ENGINE "vm"`, `ENGINE_SEL "size-cap-retry"`, `VM_PREFILTER "none"` (rung 4b `decline-dfa-size`), at 500016 > 500000 code bytes;
- the deny ships the DFA at 499942;
- under `--size-cap=refuse`, the default is refused and the deny compiles.

So a pattern that compiled to a DFA before now ships a VM that can give up. This is not a wrong answer, and the spec already names the edge. The fault is that the spec mis-states its cost.

**Fix:**
- replace "the same answers" / "Answer-identical" with "never a wrong answer; the VM can give up where the DFA answers (limits.md §8.4¶4a)";
- qualify ¶4a's last sentence: a default form that adds size can move a DFA-compiled pattern onto rung 4b;
- carry the same fix in span-vector's ¶3d twin.

Severity: contract (doc), answer-adjacent. Whether this family's VM gives up on some subject was not tested. Effort S. **Verifier V10: HOLDS.**

### F15 — Stale "walk function" wording where the macro now stands (READERS-4, HOUSE-3) — DOC
The sites:
- `tests/memfn/run_simd_floor.sh:8`, `:52`;
- `tests/memfn/span_vector_identity.py:139` (it also names U2's measurement above U2''s floors);
- `tests/memfn/decider_census.tsv:68`, and decider_census.py's "R-64 U2 (lane r64u2)";
- `tests/memfn/CLAUDE.md:54`;
- S5667's SAB_DESC and header line 3;
- `wrap_shape_check.py`'s moved `Level.__init__`, whose message still says `span_vector_identity:` (the wrong unit).

Kit sources, NOTES.md and trace_format.md are clean. Effort XS.

### F16 — match_api.md §6¶17 says the abi "is `120` on every artifact pcrec emits today"; it is 121 (READERS-5) — DOC (main's; PRE-EXISTING)
The same text is at BASE, so it was missed at the 120 -> 121 bump (D94). Recorded because U3's abi grep for `121` will not find it. Effort XS, owner main.

### F17 — `mf_art.up` is a derivation that coding.md's "ONE derivation ... do not add a third field" sentence does not know about (HOUSE-1) — DOC
§0.1 argued the kit-side derivation (the kit cannot link `pcrec_sb_upper`), but `docs/dev/guide/coding.md:259-262` was not amended to scope itself to pcrec or to name the kit's derivation. The locale half is REFUTED in practice:
- pcrec_sb_upper is the same `toupper` (src/core/sb.c:946-954);
- nothing calls setlocale;
- pcrec passes `\x01q`, and the CLI rejects non-identifier prefixes;
- macOS tr_TR maps no ASCII byte outside ASCII (0 of 128 under 4 locales).

Effort XS. **Verifier V11: PARTLY** (the doc nit holds; the locale hazard is not reachable and is not special to the kit).

### F18 — `fn_walk_holds`'s two comments contradict each other (HOUSE-2) — DOC
At window_ren.c:453-458, `!fx->fused && fx->srch && fx->srch->k.frame == E_FIND` cannot be false at the one call (:526-532; ren_find returns only E_FIND rows). The slot header (:436) says the predicate "never re-asks the rows below it". The predicate's own comment (:450-452) keeps the conjuncts "so the row states its whole fact", which re-asks. Drop one of the two. Effort XS. **Verifier V12: HOLDS.**

### F19 — u2p_census.py's docstring promises "2 on a setup failure", which no code path gives (HOUSE-4) — DOC
Setup errors raise a traceback (rc 1). The job guards against reading that as a verdict (`[ -s verdict.txt ]`, plus the dry run's absent-verdict check). Effort XS.

### F20 — The caller line's "about 90 more bytes a site" (HOUSE-5) — NOTED
It is correct to a few bytes for handles up to 99 at the canonical prefix. No action.

### F21 — run_simd_floor.sh runs wrap_shape_check with a fixed `--jobs 4`, serially after C18 (HOUSE-6) — PLAN
That is about 2 × 13.5k compiles behind a 2,400 s C18 run, in the make tier. The owner's parallelism item applies: size the pool to the box and run the arm beside C18. ex.map is order-independent, so a serial control is cheap. Trigger: the next change to run_simd_floor.sh, or U3 (which adds C18 legs). Not verified.

## PROBED-AND-HELD (consolidated; per-lens detail in `review/`)

**Identity.** Over 84 side-by-side triples (52 with a walk macro), deny == BASE in every case once a CLI artefact is ruled out: the last `--memfn=` wins, and the census never combines two. The declared shape is exact on 52/52. Token streams are equal under gcc-16 (45/45) and clang (52/52). The classes reached go beyond the census:
- B-walk-table and B-walk bodies, d = 1 and 2;
- `-i`, `-e utf8`, `--features all`, `--engine=dfa`, tunes, `--trace`, `--emit-main`, `--part-residual`;
- six odd prefixes, including a 50-byte one;
- every `-fmemfn-simd` target (macro written once, ON == OFF at the walk), `.rxt` multi-target;
- VM / inline-C (0 walk sites in 151 + 14 probes, as §0.1 item 3 expects).

Bodies hold no `#`, backslash or newline. Machine code: 17 artifacts × 4 cells, plus 6 x86 artifacts via `clang -target x86_64`, all equal. Warnings under -Wall -Wextra -Wshadow are equal. The size edge behaves as the spec says (+89; VM where the deny keeps the DFA): F14 corrects only the answer wording. The sibling family's departures (emit_vm.c's macros) are each justified in §0.1/§0.3.

**Plants** (run on plant and clean):
- S5890: LOUD; shape 36/37, and the ucp answers move.
- S5891: LOUD; shape only, as designed.
- S5667: LOUD; shape 10/37 (exactly the B-walk-table sites); g2win 104 `walk table` lines.
- S5665: LOUD; memfn_arm 8 FAIL lines.
- S5899: LOUD; the in-script control both ways.

`m6read_check_sab_anchors.py`: all 2,549 rows resolve. The cloud shard table has one row per sabotage file, with no S5666. The wv_shape mutation harness (14 mutants × 34 inputs) kills all but M3 and M11 (F3). The gensc awk, g2 wv_body/ef_walk/frame_classes floors, the emit_sweep DIFFER_PINS 411/122 and IDENT_MEMFN rows were read and held.

**Census tool.** It was mutated on an 8-row subset, and every guard fired:
- NEW = OLD: VOID;
- FUNC built from OLD: VOID;
- a code-moving macro: VOID, token leg DIFF;
- U2NOW = the subject: VOID, sets printed.

Also held:
- `cpp-failed` fails the census;
- the W3 offset cut hides nothing (NEW/OLD dylibs byte-identical with the constant install name);
- the equal-length arm paths;
- the `--jobs 1` vs `J` determinism control;
- the verdict's last line;
- INFO-LITERAL self-labels VACUOUS.

**Readers.** The reader list was derived by grep first. Every §0.7 row's move happened. One unlisted reader, `tests/codegen/run_comments_axis.sh:167`, is benign. The abi stays at 121; the (B) pin at de44e34dc holds SUBJECT's src (its diff against 69d209b6b is empty). +89 a site was measured on 6 artifacts and at `-p averylongprefix`. Deny == base held on 80 target × encoding cells. 386 compiled bench patterns gave 12 walk sites, all macros.

**House.** gcc-16 -fsyntax-only -Wall -Wextra -Wshadow -Wunused over the six touched kit files gives 0 warnings. No U2 dead code is left. mf_art_begin's NULL path is handled by its one caller, with arena-owned memory. `WF_FIND_SERVES` shares one initializer. The scripts parse; no superlinear loop was found; the census job's pool is min(8, nproc) with its control.

**Mac's own reds.** g2win's two floor reds (5 < 7, twice) are identical at BASE: they are the Mac's own (R-6) and not U2'-caused. One consequence for mech on the Mac: S5667's g2win leg shows only through its 104 lines, never through the trailer.

**Census argv.** No population row passes its own `--memfn=` (args are `-`, `--no-captures` or `-e utf8`), so the deny is never shadowed.

## By-id completeness

| critic id | draft | disposition | verifier |
|---|---|---|---|
| IDENTITY-1 | F1 | FIX-NOW | V1 HOLDS |
| IDENTITY-2 | F7 | DOC | V5 HOLDS |
| IDENTITY-3 | F8 | FIX-NOW | V6 HOLDS |
| IDENTITY-4 | F9 | DOC | design text, not verified |
| CHECKS-1 | F2 | FIX-NOW | V2 HOLDS |
| CHECKS-2 | F1 | FIX-NOW | V1 HOLDS |
| CHECKS-3 | F3 | PLAN + DOC | absence claim, two lenses' counts |
| CHECKS-4 | F6 | DOC | quote claim, critic's run |
| CHECKS-5 | F5 | FIX-NOW | V4 HOLDS (latent) |
| CHECKS-6 | F4 | FIX-NOW | V3 HOLDS |
| CENSUS-1 | F10 | FIX-NOW | V7 HOLDS |
| CENSUS-2 | F11 | FIX-NOW | V8 HOLDS |
| CENSUS-3 | F12 | DOC | wording, not verified |
| READERS-1 | F13 | FIX-NOW | V9 HOLDS |
| READERS-2 | F1 | FIX-NOW | V1 HOLDS |
| READERS-3 | F14 | FIX-NOW | V10 HOLDS (edge at shipped caps) |
| READERS-4 | F15 | DOC | grep claim, not verified |
| READERS-5 | F16 | DOC (main, pre-existing) | quote claim |
| HOUSE-1 | F17 | DOC | V11 PARTLY |
| HOUSE-2 | F18 | DOC | V12 HOLDS |
| HOUSE-3 | F15 | DOC | grep claim |
| HOUSE-4 | F19 | DOC | reading |
| HOUSE-5 | F20 | NOTED | — |
| HOUSE-6 | F21 | PLAN | not verified |

Counts: FIX-NOW 9 (F1, F2, F4, F5, F8, F10, F11, F13, F14); DOC 9 (F6, F7, F9, F12, F15, F16, F17, F18, F19); PLAN 2 (F3, F21; F3 also carries DOC); NOTED 1 (F20); REJECTED 0.

## FREEZE DRIFT
None during the round. At hand-back (after `git fetch origin`):
- origin/lane/memfn-r64u2p is still `1bec7f47e`;
- origin/main is still `b62b677a7`, as at setup;
- decisions.md, plan.md, requests.md, src and memfn/src show no diff over the round;
- the lane rulings file's md5 is unchanged (ac51a9c8…);
- r414's file on lane/memfn-r64 is unchanged.

## FREEZE NOTES
- **FN1:** BASE's main is 3a139fb2d; origin/main is now 53 commits ahead (b62b677a7). That includes src changes (D247's T1 of the moving groups, dark: src/ir/dfa.c, src/opt/mark_*.c and others) and decisions.md D247. Neither touches the walk or the kit. Still, the census and the (B) pin were taken on BASE, so the landing merge should re-run the (B) identity gate on the merged tree (D207).
- **FN2:** the launch prompt and R-6 say code "last changed at de44e34dc". By `git log -- src memfn/src cli lib`, the last commit to touch it is 69d209b6b; de44e34dc's src equals it (diff empty). The pin naming de44e34dc is correct; only its comment's wording ("last src commit") is loose.
- **FN3:** the x86 evidence lives on origin/lane/u2pcensus-x86 @ 411031b9b, NOT yet merged into SUBJECT (R-5 still owes the merge). It was read from that ref.
- **FN4:** pcrec-bench is not checked out on the Mac. The round read a github clone (0f301924) in its own dir. Its 412 ids reproduced all 413 non-admitted x86 states, so it matches the box's checkout for this purpose.
- **FN5:** the local `main` ref (feb75f7a4) is far behind origin/main; the round used origin/main throughout.
- **FN6:** main's two message rulings (plain names; parentheses) are recorded only in memfn/docs/journal.md, which the round was denied. They were quoted to critics from the design's §0.2.
- **FN7:** no x86 toolchain on this Mac. The x86 cells were not re-run (main's run is the evidence); identity reached x86 code only through `clang -target x86_64-apple-macos`.

## Lessons for the guide (proposed)
- **A reader premise measured by a token that every loop has.** §0.7 item 12 counted `rx_mf1_c++` as "holds a walk site". When a design says a reader "goes RED on N witnesses", the readers brief should require the count of the NEW artifact's own marker (here `#define .._WV(`) per witness. Three lenses found F1 independently. The check-adequacy brief should also ask, for every new exemption or waiver, how many REAL artifacts it exempts (K35).
- **Basename-dependent text in an arm-equality tool.** pcrec's size diagnostics count the output path's basename. Any tool that compares two arms' TEXTS must keep the same basename in different dirs, as COMMON already tells critics. Write it into learnings §3 beside the Mach-O install-name lesson (F11).
- **A "this class of sentence" grep must be widened by wording.** The subject amended the four hits of `bytes are those of the build before` and missed `the bytes of the build before` (F13). The readers brief should grep the stem of the claim (`build before`), not the subject's own phrase.

## Proposed process change (top)
In the lens table's **check adequacy** row, add: "For every new exemption, waiver or skip in a check, count the REAL artifacts it applies to in the check's own population; an exemption reached only by its synthetic control is a finding (r415 F1: 0 of 8 witnesses, three lenses)."

## Rulings (kit manager, 2026-12-29)

**Every proposed disposition is ACCEPTED:** FIX-NOW F1, F2, F4, F5, F8, F10, F11, F13, F14; DOC F6, F7, F9, F12, F15-F19; PLAN F3, F21; NOTED F20. Nothing is rejected.
- **Verdict: LAND WITH FIXES.** No answer-level or speed-level finding. Macro identity held on every probed class, and both census verdicts stand (F10 and F11 found no row of their kinds in either census).
- **Main's 381/20 question is answered:** the 381 listed rows have no macro in NEW (380 bench + n0528), the 20 are refused by both arms, and 0 `_WV(` and 0 inline walks appear over all 381 regenerated NEW artifacts. No walk site hides.
- **F14 goes to MAIN before the fix lands.** At the shipped caps, `(?:[aeiou0-9_][A-Z]){1357}\s` at `--window-search-width=4095` compiles to a DFA at BASE (499942 code bytes) and, with the macro's added bytes, to the size-cap VM at SUBJECT (500016 > 500000; rung 4b). That moves one default artifact's engine. D240 addendum 1 says no default artifact's machine code moves, and "a pattern that moves comes back to main". The review's fix is to the SPEC wording. The kit asks main to choose between (a) that wording, accepting the edge, and (b) the cap counting the walk's text once as it expands, so the edge does not move. Main rules; the fix lane does what main rules.
- **Ids are needed from main** for F2's define-side plant (and for any row F3/F21 add later).
- **FN1 is taken:** the landing merge re-runs the (B) identity gate on the merged tree.
- **The proposed process change and guide lessons** go to the critic skill's next revision. The kit proposes them to main, who owns the skill.
