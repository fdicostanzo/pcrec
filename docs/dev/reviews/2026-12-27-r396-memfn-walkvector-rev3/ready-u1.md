# CRITIC ready-u1: r396 memfn-walkvector-rev3

## Per-id status

R2: PARTLY (buildability half). §3.2 H2 now has the ONE table (`formlevels.def` in levels.c), the NULL rule, named walkers and the deviation row, and every cell I checked holds at 2e22f02c9 (READY-U1 PROBED below). Four choices are still left to the builder: the `render` column cannot hold V's or vany's writers as typed (READY-U1-4); `mf_lvin` as first member forces a named member under -std=gnu11, which rewrites about 21 accesses and moves 4 anchors (READY-U1-5); vany's guarded_max 0 against simd_guarded_check's "no pin" rule (READY-U1-6); and the FLV token and row order (READY-U1-8).
R3: FIXED. §6/§9.1 add the parent-against-U1 render diff of g2_any/simd/mfind_gen at three targets plus V's witnesses, name run_g2_mfind.py/run_g2_simd.py, and move the d column to U3. The render diff reaches every member (counts in PROBED). The reach plant's own weakness (its mfind byte is in the BODY, and V is unplanted) is new: READY-U1-3.
R6: PARTLY (0-byte half). 0 bytes HOLDS on evidence for FUNC, V and vany. The render diff parent vs r6 is empty (96 files). The identity sweep (r6 vs parent) shows movers=0, asymmetric=0 at default, x86-64-v3 and armv8-a (8179+8179+40 reach each; STATUS), and 12 probe artifacts are byte-identical. But the prototype does not match H6's text on callers (vany calls no token writer). The U1 rule is not decidable as written at U1 (READY-U1-7), and H6 strands 6 sabotage anchors and makes S3004 equivalent, none of which is listed (READY-U1-1, -2).
R10: PARTLY. The extraction can be 0 bytes. kit_set_test's four callers (generic.c:148, ofsskip.c:210, window_text.c:100, formhash.c:699) keep its signature, and S3111's anchor is at a caller, so it is untouched. But the signature `kit_set_ranges(set, lo[], hi[], max)` leaves open what it returns when the count is over max, the element type, and the full-set case. And under §9's own order (U1 lands first), the live R-62 branch is "R-62's sum reads kit_set_ranges", which contradicts walk_table.md@a7144654c:23-25 ("its loop gets one more output"). The doc does not name that client-text change (READY-U1-9).
R22: PARTLY. The role list gained G2-pres, simd_guarded, targets_check, memfn.h and the cards. But §9.1's own grep returns formhash.c and window_text.c, which the list drops. The anchor list misses S2995, S3001, S3002, S724, S3526, S3535 (H6), S3004 (made equivalent), S817 (npos), S718, S753, S796, S799 (mf_lvin) and S721/S818 (conditional). Its S4500/S4502 "stay if only the tables move" contradicts H5's U1 split (READY-U1-1, -2, -10).

## Findings

### READY-U1-1: H6 strands six sabotage anchors that §9.1 does not list (CONFIRMED)
- Repro: `python3 -I $W/scripts/anchor_map.py --tree RD/proto/r6/tree` gives the rows whose count is 0. At the base tree ($W) 0 rows are stale. At the R6 tree these 6 are:
  - S2995 (`    o->simd_open(o->u, (int)r->decl->level);`, ofsskip.c:797);
  - S3001, S3002 and S724 (`    art->includes |= kit_level(r->decl->level)->includes;`, ofsskip.c:798);
  - S3526 (`...%s);\n}\n\n", blk, k, b, args);`, window_vform.c:260: H6 moves the blank line out of vs_span_fn);
  - S3535 (`        top = vs_span_fn(out, rc, st, row, stamp, b);`, window_vform.c:296: it now lives in vs_blk_text).
- Expected: §9.1 "Sabotage anchors U1 moves" lists them. Observed: it lists S4506, S3525, S4501, S4503, S815, S816 and S819 only.
- Fix (doc, XS): add the 6 rows. Their nets (the bracket, the include fact, the vspan final block, the non-admitted name) must now re-anchor in levels.c's `kit_level_block` and in `vs_blk_text`, and each needs a REACH check: the bracket and include rows become ONE site shared by FUNC, V and vany. Severity: maintenance (mech goes red with 6 stale rows at delivery). Blast radius: U1's delivery commit.

### READY-U1-2: H6 makes S3004 an EQUIVALENT plant; §9.1 says "S3003/S3004 stay" (CONFIRMED by reading)
- In the R6 prototype vany keeps its own include loop (vany.c:256-258, S3004's anchor), and `kit_level_block` ORs the same bit for every served level. The loop at :262-266 has the same condition, so every served level renders a block.
- So S3004's plant (`if (0 && ...)`) still leaves `*includes` equal to the admitted levels' bits. Its only net (memfntargets, targets_check.c's "includes equal to the admitted levels' bits") cannot fail, and SAB_EXPECT=DETECTED goes SURVIVED.
- If the builder instead deletes vany's loop ("one include report"), S3004's anchor goes stale.
- Either way S3004 moves.
- Fix (doc, XS): state which. Recommended: delete vany's loop, keep `*includes = 0`, and re-aim S3004 at kit_level_block's OR line. That line is then ALSO the FUNC/V include rows' anchor (READY-U1-1), so one plant is caught by memfntargets plus FUNC's C18/S3001 nets. Severity: maintenance (a check that cannot fail).

### READY-U1-3: the r3 reach plant does not plant mfind's LEVEL text or V at all (CONFIRMED)
- Repro: `grep -E '^[<>]' RD/render/parent_vs_r3.diff | sort | uniq -c`. mfind's 69 moved lines are all `    if (pos + 12 >= n) return n;`. That is mfind_text's `else` branch, vrun.c:609, where fall == NULL, i.e. the SWAR BODY (mfind_body). The proof: mfind-generic-1, where no level renders, moved too.
- The `if (fall)` branch (vrun.c:604-607), which is the level helper whose mask columns U1 changes (mfind_simd[] -> rows), is not planted. V's v/ arm has no plant at all: v/ did not move under r3.
- So the plant shows the render diff can fail on vany's level text (120 lines), vrun's level text (843 lines) and mfind's BODY. It does not show this for mfind's level helpers or for V. Those two are reached only by grep counts (145+145 helpers; 4+4 stamps).
- Expected (§6 "one byte in each of vany's, vrun's and mfind's text", and H6's 0-byte claim for V): one plant inside each changed writer's text.
- Fix (doc + evidence, XS): re-aim the mfind byte to the `if (fall)` kit_out line (vrun.c:604) and add a V byte (e.g. vs_span_fn's for-loop line, window_vform.c:259). Severity: maintenance (the check's own sabotage misses 2 of the 4 members H6 changes).

### READY-U1-4: the typed `render` column cannot hold V's or vany's writers; the builder must invent the adapter (CONFIRMED by reading)
- H2 types the column as `render(art, h, const void *x, d, fall, o)` (kit.h:1060-1063 plus `void *`). Its contract is "writes the helper's BODY (after the seam's head) ... falling through to `fall`".
- V's cell is "V's block writer (vs_nib_b, vs_tbl_b)". That writer has the signature `(o, art, lv, b, blk, bm[32], &setup, &args)` (window_vform.c:90-91). It writes its OWN head (vs_head :116, :165), has no `fall`, and returns two out-strings that vs_span_fn consumes.
- vany's cell is "vany_level's body". vany has no art and no hooks (mf_kernel_find_any reports through err/errn).
- One C pointer type cannot hold all three without an adapter struct (b, bm, setup and args out; blk name) and a decision on who writes the head. The walkers that read these cells are V's own and vany's own (the noted deviation), so nothing forces the shape.
- Fix (doc, S): either give V's and vany's rows a NULL render, with their writers named in their own walker (the data is then level, opt, name and mask columns only), or state the adapter's struct and the head rule. Severity: design / maintenance. Blast radius: H2, H5 (the split's membership writer is the unit that would sit in this column at U3).

### READY-U1-5: `mf_lvin` "as FIRST member" of fn_in is a named member under -std=gnu11, so it moves 4 anchors and about 21 accesses, unlisted (CONFIRMED)
- KITFLAGS is `-std=gnu11` (Makefile:142). Embedding a TAGGED struct anonymously needs -fms-extensions, so `fn_in` gets `mf_lvin lv;` (or similar).
- Every `x->site`, `x->p`, `x->body_row` and `x->brackets` is rewritten: 10 in ofsskip.c and 11 in vrun.c (`grep -c -E 'x->(site|p)\b'`). So is the positional compound literal at ofsskip.c:849.
- The anchors that read those fields move: S718 (`vrun_t(x->p)`, vrun.c:366), S753, S796 and S799 (`kit_opt_denied(x->site->opts, ...)`, vrun.c:253/302/317).
- The doc says only "move into it (byte-neutral)".
- Fix (doc, XS): name the member, the literal at :849 and the 4 rows. Or keep fn_in's fields and give `mf_lvin` by a pointer or accessor, so prefix_holds reads it and no anchor moves. Severity: maintenance.

### READY-U1-6: vany's rows (guarded_max 0, no simd_bounds.tsv row) against §6's "a member with no pin is not left uncounted" (CONFIRMED by reading)
- §6/§9.1 re-aim simd_guarded_check.py (today's regex at :280 reads vrun.c's `const mf_formdecl` initializers, floor 4) at formlevels.def, so that "every row's guarded_max (V's included) is pinned against simd_bounds.tsv, and a member with no pin is not left uncounted (K35)".
- vany's two rows carry guarded_max 0 ("no bound declared") and names `vany-w16`/`-w32`, which have no tsv row (the tsv has rq3-witness, vrun-*, mfind-*, span-vector-*, target-text).
- As written, the check either goes red on vany or needs an exemption that the doc does not state. The exemption would itself be an uncounted population.
- Fix (doc, XS): state the rule. Suggested: a row whose form has no MEMFN_FORMS token (vany) is listed by name as UNROUTED with a counted floor of 2, and every other row must match the tsv. Severity: maintenance.

### READY-U1-7: the U1 rule ("takes the writers if the render diff and the identity sweep show 0 bytes") is not decidable at U1 as written; it is decided by this round's prototype (CONFIRMED by reading)
- At U1, §9.1's render diff and the sweep cover the WHOLE unit: the table, H5's split and tables, kit_set_ranges, the levels_c.def moves. A byte from any of those fails the condition. The rule then drops the writers, which does not remove that byte. So the condition does not isolate H6.
- The only isolating measurement is H6 alone against the parent, which is what RD/proto/r6 is. Results:
  - render diff empty (96 files);
  - sweep movers 0 at default, x86-64-v3 and armv8-a, 3 streams each;
  - x86-64: see PROBED.
- H6's "It was not built here" is also now stale.
- Fix (doc, XS): record the decision on the r6 evidence: U1 takes kit_level_block/kit_note_form, as H6's first commit against the parent, with its own render diff plus sweep. Delete the per-form fallback branch. Severity: doc/design. Also fix H6 "FUNC, V and vany call them": vany calls kit_level_block only (it writes no token, H2's "no token: unrouted"; the patch agrees).
- Note for the builder: kit_level_block returns without simd_close when `text` fails. V's current code (window_vform.c:294-298) closes before returning -1. That holds on OOM / K < 16 failure paths only, where the art has already failed (SUSPECTED unreachable).

### READY-U1-8: FLV enum tokens and row order are a builder's guess (CONFIRMED by reading; minor)
- "FLV_<NAME> generated from the same lines": a C enum token cannot come from the name strings (`vrun-w16`), so MF_FORMLV needs an identifier argument that the column table does not list.
- Row order is byte-relevant for vany's walker, which renders ascending w16 then w32, each falling to the previous (vany.c:262-266). The render diff catches a wrong order, but the text should state it (V's is disjoint by arch; fn_rows keeps its own order through &mf_formlv[...]).
- Also not stated: vany reads its spellings by `kit_level_c(art, ...)`, which needs an art (levels.c:102). vany has none, so it is NULL (kit_fail tolerates NULL, kit_kb.c:66), with vany keeping its own "no form at level" refusal. Fix (doc, XS). Severity: maintenance.

### READY-U1-9: kit_set_ranges's signature is under-stated, and the "R-62 first" branch is the one §9's order makes dead (CONFIRMED by reading)
- `kit_set_ranges(set, lo[], hi[], max)` "the maximal ranges in order, and their count" leaves three things open:
  - the return value when ranges exceed max (WV-w16's covers() needs the TRUE count against WV_W16_RANGES, so it must not truncate the count);
  - the lo/hi element type;
  - the full-set case, which kit_set_test special-cases as "1" returning 0 (generic.c:120). A set holds at most 128 ranges, so kit_set_test's own call needs max >= 128.
- §9 puts U1 FIRST, before R-62's landing. So the live branch is "U1's enumerator exists; R-62's sum is computed over it". But walk_table.md@a7144654c:23-25, R-62's client text in force, says kit_set_test's "loop gets one more output, that sum, and may be asked without a text". That is a kit_set_test signature change. H5's "If R-62 lands first ... U1 extracts the enumerator under that sum" covers the other order only.
- Fix (doc, XS): state the signature (returns the total count and fills at most max), and state that under U1-first R-62's sum is `kit_set_ranges`'s reader. That needs a walk_table.md line (R-62's owner) or a requests.md item. Severity: design (two designs disagree on one function's signature).

### READY-U1-10: §9.1's file list and role list drop readers its own grep and roles find (CONFIRMED)
- Repro: `git -C $W grep -l -E 'mf_formdecl|prefix_holds|vany_levels|vrun_levels|vs_tbl_b|vs_nib_b|kit_set_test|ops_of' -- memfn/src` returns 9 files. The list drops formhash.c (kit_set_test callers :386, :699; its form hashes stale measure rows if kit_set_test's text moves, so it is a NET worth naming) and window_text.c (:100). Neither changes if the signature stays; say so.
- Roles not listed:
  - memfn/tests/NOTES.md:88 (describes G2-pres's SERVED set as vrun's own declaration);
  - run_g2_pres.sh:47, :175-177, :594, :948 (comments and a message naming vrun_levels, beside :622-633);
  - simd_bounds.tsv:3 and :78 (names `mf_formdecl.guarded_max once the kit declares it` and `vs_tbl_b + vs_span_fn`, both of which change).
- Anchors, conditional on choices the doc leaves open:
  - S817 (`if (v->npos < 2) return -1;`, vrun.c:252) moves when npos moves into the row, which H2 says it does;
  - S818 (`v->mmask`, vrun.c:279) moves if vrun_ops goes with ops_of;
  - S721 (`static const char *const vrun_over[] = { "fn-pair", NULL };`) moves if the over/rungs arrays move into formlevels.def, as the column table's literal cells suggest.
- §9.1's "S4500 and S4502 stay if only the tables move" is decided against by H5 itself. U1 splits the reduction (S4502's line `return ... == 255;\n}\n\n` IS the reduction) and the membership writer (S4500's line), so the "if" is false.
- rows_check.py:418 does not name vrun_levels/vany_levels (it says "a future vrun/mfind/vany row"), so that cite is wrong; simd_floor_check.py:156 is a pin table, and the name is at :202 only.
- Fix (doc, XS). Severity: maintenance.

## PROBED-AND-HELD

- Cites: `git diff --stat 0137a36a1 2e22f02c9` over memfn/src, memfn/tests, tests/memfn, src, cli, lib, scripts and the Makefile is EMPTY, so the doc's "at 0137a36a1" lines are the build tree's. These held to the line (±1):
  - kit.h:1011-1018, :1046-1064, :1075-1094, :1274;
  - vrun.c:185-192, :203, :424-426, :442-443, :551-566, :717-718, :780;
  - vany.c:16-18, :24-35, :111, :130, :150-161, :174, :182, :189, :196-222, :230, :262-266;
  - window_vform.c:103-133, :149-181, :184-189, :197, :202, :212-218, :235-238, :278-306, :294, :304;
  - ofsskip.c:525-535, :546-555 (PREFIX rows at 546-553), :598-660, :760-772, :797, :829-831, :891-907;
  - generic.c:113-137; levels_c.def:10-12, :53-72.
  - One wrong cite: vany.c:41. "every function reads only [pos, n)" is at :45.
- Member x column cells, all true today:
  - opt: options.def has vrun-w16/w32 and span-vector-q16; mfind-*, vany-* and span-vector-w32 have no row;
  - over and rungs arrays; VRUN_INSN and MFIND_INSN; the reach fn names;
  - guarded_max 2400/2800/1400/1500, and the tsv's 1700/1300 for V;
  - mfind_simd's {16,0,unsigned,__builtin_ctz,~0u} / {32,...};
  - vany's hard-coded `unsigned`/`__builtin_ctz`;
  - npos 1/2; the contracts vrun_w16/w32_ct and mfind_w16/w32_ct.
- levels_c.def holds every op vrun and vany spell (TYPE, SET1, LOAD, AND, OR, CMPEQ, MOVEMASK at W16/W32), byte-equal to their ops_of strings: 2 levels x 7 ops, checked by eye against vrun.c:185-192 and vany.c:100-105.
- R6 prototype against H6's text: the signatures `kit_level_block(o, includes, lv, text, ctx)` and `kit_note_form(forms, form, lv[], n)` match, and the writers live in levels.c. Callers: FUNC (fn_level_block, fn_note_form) and V (both); vany calls kit_level_block only. The blank-line move gives the same bytes in the same order (read).
- Reach of each changed writer, one artifact per member (RD/render/parent, identical in r6):
  - FUNC block, vrun: simd-x86-64-v3/g2v_sites.c, 281 `__w32` + 281 `__w16` helpers;
  - FUNC block, mfind: mfind-x86-64-v3-1/g2m_sites.c, 145 + 145;
  - FUNC token: simd-x86-64-v3/g2v_meta.tsv forms column (264 `vrun@w32+w16`, 17 `vrun@w32`, 17 `vrun@w16`);
  - vany block: any-x86-64-v3/g2a_kernels.c, 40 + 40, with its `#include <emmintrin.h>/<immintrin.h>` header lines;
  - V block and token: v/w{1..4}-x86-64-v3.c (`span-vector@w32`; w2 `[0-9a-f]{17}` is the B = 16 xmm block inside w32; w4 the width-4095 32-byte block) and v/w{1..4}-armv8-a.c (`span-vector@q16`).
  - NOT reached anywhere: kit_note_form's comma-join (a second token in one art). `git grep` finds no `form@..,form@` witness in tests, and my 11 probe patterns produced none. It is identical code moved (read).
- Probe, base vs r6, same output names, 6 patterns x {x86-64-v3, armv8-a} x 2 bins = 24 compiles: 12 of 12 pairs byte-identical (span-vector@w32/q16, vrun@w32+w16, none). An earlier 20-compile batch differed only by the output file's name in `#include` (a probe artefact). Compiles used: 44 of 300.
- Identity sweep (RD/sweep_r6/STATUS, read, not run by me): default, x86-64-v3 and armv8-a are rc=0, movers 0, asymmetric 0, reach 8179/8179/40, self-check passed. The x86-64 arm was still running when this file was closed. The sweep reports no per-form reach. Per-form reach comes from the render diff above and from C18's pins (simd_floor_check.py:150-152: v3 113 SIMD FUNCs, armv8-a 32 q16).
- r3 plant: vany (120 lines: 40 v3 w32 + 40 v3 w16 + 40 x86-64 w16) and vrun level text (843 lines) are DETECTED. mfind is detected only in its body (READY-U1-3).
- The default sweep arm reaches none of H6's writers (no level at default). It proves only that no other byte moves.
- Minimum witness size reached: a 2-member vany kernel (k = 2) and a K = 17 V stretch (B = 16).

## End

CRITIC COMPLETE
