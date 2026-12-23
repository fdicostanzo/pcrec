# critic GEN: r308 slowwalks

## Findings

**GEN-1** CONFIRMED (read), class doc. src/parse/rxt_compose.c:980-981 says "the same reason `br_name_run` sorts its own run rather than trusting the walk". The subject removed that sort: `br_name_run` is now a lookup, and it does trust the declaration order of `ng_record`. False since this diff (true on BASE). Effort: one line. Blast radius: none at run time, but it tells the next reader that order is re-established when it is not.

Tools of this critic, all under R/GEN: `mut/` = the subject with every mutant below behind `GENMUT=<k>` (one binary, so none masks another; 1 build + 1 completing relink); `res.sh` = section 1f's new lines cut verbatim from the subject's script; `code.sh` = arm 13 (c)+(d) of tests/code/run_code_tests.sh, cut the same way (its `rm` replaced by a move); `grow.py SHAPE n,2n,4n [trees]` = growth in M user instructions; `fix.sh` = every .rxt/.rxtin file that has a target/lib/include line (129 files, 60 compile), mutant against no mutant; `w/` = witnesses.

**GEN-2** CONFIRMED, class answer (test gap), the most serious one. NO check found in the tree notices `rc_rebase_refs` writing the shared list in place (src/parse/rxt_compose.c:395-405), and that fault is a silent MISCOMPILE. The diff creates the hazard: on BASE each reference had its own array, now all references to a name share one, so an in-place write re-bases it once per reference.
 Input R/GEN/w/rebase.rxt: target `(z)(?&d)b`, definition d = `(?J)(q)(?<a>x)(?<a>y)?(?:\k<a>c)(?:\k<a>e)`. Compiled and run (driver R/GEN/w/drv.c): correct build zqxxcxeb = match (0,8), zqxyycyeb = no match; mutant 2: zqxxcxeb = NO match, zqxyycyeb = match (0,9), exit status 0, no diagnostic.
 Checks tried on mutant 2, all green: 11/11 lines of 1f (`possess shared` counts steps only and never reads an answer), 19/19 code lines, 0 of 129 composition files differ. A grep of the shell and python suites for a composed definition with a reference finds only single, numeric ones (`\2`, `\1`: tests/resource ORD, rxtsource:4088), whose lists are per node. S5119 plants only the slow direction.
 Fix: one composed .rxt case with two references to a duplicated name (the pattern above; answers to be taken from libpcre2 on the inlined pattern), and a sabotage row. Effort: small. Blast radius: tests only. BASE: hazard absent.

**GEN-3** CONFIRMED, class speed: MISSED sites of the same class, not in CLAIMS.md, in a file this diff edits. `unique-by` (src/parse/rxt_source.c:1916-1921) scans every key already given with strcmp for each new line. User-sized and ordinary input: one key per `under` line of a pattern block.
 | shape (grow.py) | 2,000 | 4,000 | 8,000 | ratios | BASE |
 |---|---|---|---|---|---|
 | n `under ... m "a<i>" 0 1` lines in one block | 93.3 M | 297.5 M | 1,077.1 M | x3.19, x3.62 | same figures |
 | n `vocabulary w<i> ...` lines | 84.4 M | 278.7 M | 1,032.9 M | x3.30, x3.71 | same figures |
 Profile of the vocabulary case: 84.7% strcmp. `variant` (per block), `analysis` and `serves` use the same clause (not measured). Fix: a `PcrecNames` in `RxtFrame` in place of `ukey`; the key already carries its row kind. Effort: small. Blast radius: parser of .rxt heads; the refusal names the earlier line, which the map's value must keep.
 Neighbour, read only: `vocab_lookup` (same file :1574) is a linear list walk per closed-key check.

**GEN-4** CONFIRMED, class speed: MISSED. `code_header` (src/gen/emit_code.c:441-447) scans all headers seen, by strcmp, for each `code-header` line. n distinct lines: 125.8 / 369.3 / 1,211.1 M at 2,000 / 4,000 / 8,000 (x2.94, x3.28; the 8,000 case is then refused for size, the others compile); 71% strcmp + 8.7% code_header at 8,000. Same on BASE. Low use at such n. In src/gen, so another lane's file at the time, but no entry names it. Effort: small.

**GEN-5** CONFIRMED, class speed, low. The per-site walk S5114 guards against is still there on one path: `--list-callouts` calls `pcrec_rxt_reach_chain` per site (src/dump/callouts_dump.c:67), and for a pinned file that is two `reach_search` runs. 100 sites, 100 pinned libs: 201 `reachwalk` records, against 1 in a plain build. With 100 sites fixed and 1,000 / 2,000 / 4,000 lib lines: 271.5 / 435.0 / 760.3 M, against 146.7 / 184.0 / 258.3 M for the plain build. The size limit holds sites to roughly a hundred, so the cost is sites x lines and not a blow-up. Much better than BASE (303,831 M at 4,000). CLAIMS.md's "a site reads that verdict" is true of the trust answer only; K220 should list this as left.

**GEN-6** CONFIRMED, class diagnostic (weak witness). The clash witness (tests/resource/run_resource_tests.sh:1701-1711) says it checks "the earliest target that has one ... wherever a later name clashes first", but a loop that keeps the LAST clash seen passes it (mutant 9: `i < ci` dropped in cli/main.c). With operands a a b c the last clash seen is also the earliest target's. Operands `a.rxt a.rxt c.rxt b.rxt` separate them: correct says 'x' in a and c, mutant 9 says 'y' in a and b. Second half of the promise, "with the earliest target of another file": mutant 12 (a later clash of the same target replaces the first) also passes; a third file c2.rxt declaring x separates it (a+c against a+c2). Fix: swap two operands and add c2.rxt. Effort: minutes. No other suite asserts the text "is declared in both".

**GEN-7** CONFIRMED, class diagnostic (test gap). `reach_add` linking a file's later lines in the wrong order (mutant 4: a new line goes right behind the first) is unseen: 11/11, 19/19 and 0 of 129 files. Every trust witness checked has at most two lines in the file that matters. R/GEN/w/three.rxt (line 1 pinned, lines 2 and 3 unpinned, all reaching the code): correct and BASE name line 2, the mutant names line 3. The verdict (refused) does not move, only the line named. Fix: one three-line case beside `dual_ab`. Effort: minutes.

**GEN-8** CONFIRMED, class speed (test gap), low. The skip in atomic.c `bref_mark` (:721) has no count and no row; dropping it (mutant 1) turns nothing red. Its value: 260.9 against 301.0 M at n = 2,000 of K216's own shape, 134.6 against 144.7 at 1,000. The answer cannot move (the marks are idempotent). Either add a record as `refread` has, or state in K216 that this one is unguarded.

**GEN-9** CONFIRMED, class maintenance (limit of the counting method). A record that counts nothing passes: with `reachwalk` steps fixed at n (mutant 11) both lines stay green, because the lower bound is steps >= n and the healthy value IS n. The same holds by construction for `refread` and `lbedges`. The rows S5111, S5112, S5113 and S5115 raise the counter inside their own planted loop, so they prove that a COUNTED scan is seen, not that a scan is. Partly covered: with the resolver's lookup uncounted behind the old list scan (mutant 16), `names` does go red ("under 1 per state"), and `cfgset` goes red when nothing is counted (mutant 3).
 Also `work_steps` drops the exit status (`|| :`), where `walkwork_steps` checks it. `sites` with a syntax error in the calling pattern still prints one record of n=60 steps=60 on the subject AND on plant S5114, so in that state the line passes with no site ever judged. Today `sites` compiles at N=60 (rc 0) and the plant is seen, so this is a latent hole: if the pattern starts being refused before its sites, the line goes vacuous silently. Fix: an expected rc per shape (1 for `lookbehind`, 0 for the others). Effort: small.

**GEN-10** CONFIRMED (read), class maintenance. The tree still has three private address-keyed open-addressing maps beside `PcrecKeyMap`: `GoMemo` (src/facts/groups.c:119-125), `LcMemo` (src/facts/landctx.c:60-81), `RnPosTab` (src/facts/req.c:363-395). groups.c now uses its own map and the shared one in the same `GoWalk`. (nfa.c's `chkmap` keys on a pair and clskit/dfa key on contents: other questions.) All three predate the diff, and none is slow. Placement: `PcrecKeyMap` is in src/core, `PcrecNames` is declared in core/internal.h and held by `Ctx` and cli/main.c but defined in src/parse/rxt_source.c; keymap.c is its natural home. Not a defect; a plan row or a sentence in K220 is enough.

**GEN-11** CONFIRMED (read), class doc. K216 names the readers of a member list; src/opt/derive.c:75-79 (`qf_walk`, reads all members per reference) is a further one that neither the fix nor LEFT names. No quadratic growth was measured for it: 211.5 / 266.7 / 392.4 M at 250 / 500 / 1,000, on a shape for which I did not confirm that the walk ran.

### Census (src/ and cli/, by grep: strcmp or memcmp in a loop, `== ` scans, `->next` list walks, insertion sorts, the 11 .c files that mention `bref.refs`; then read)
| site | bound | user-sized | state |
|---|---|---|---|
| mod_named_groups.c duplicate, mod_backrefs.c by-name lookups (2) | names | yes | fixed |
| rxt_source.c `seen_add`, `reach_search`, `pcrec_rxt_reach_unpinned` | configs, lines, sites | yes | fixed |
| cli/main.c prefix clash | targets | yes | fixed |
| atomic.c `ds_has`; possessify.c, groups.c, callgraph.c, rxt_compose.c `rc_rebase_refs` | groups, members | yes | fixed |
| atomic.c `bref_mark` (two names in turn); rxt_compose.c `rc_mark_kept`; mrl.c `wm_bref` | members x refs | yes | left, listed |
| mod_vars.c `vars_intern`; subst_template.c `st_intern`; ks_analysis.c, rxt_find.c | names, bundles | yes | left, listed |
| rxt_source.c:1916 `unique-by` | lines of a block or file | yes | MISSED, GEN-3 |
| emit_code.c:444 `code_header` | code-header lines | yes | MISSED, GEN-4 |
| callouts_dump.c:67 chain per site | sites x lines | about 100 sites | MISSED, GEN-5 |
| derive.c:75 members per reference | members x refs | yes | not listed, GEN-11 |
| mod_vars.c:135 `vars_intern_exp` | distinct expansions | yes | beside the listed one, not named: 211.2 / 450.3 / 1,019.5 M at 1,000 / 2,000 / 4,000 (x2.13, x2.26) |
| rxt_source.c:1574 `vocab_lookup`; ks_measures.c:470-525 `card_of`, `is_cell_id`, `check_cells` pairs | rows of a file | yes | not listed; read only, NOT measured |
| emit_code.c:485-502 segments x callouts (2 loops) | sites, held by the size limit | about 100 | not listed; read only |
| rxt_source.c:4577 `pcrec_rxt_frag_by_real` | edges, one call per invocation | no repeat | fine |
| rxt_compose.c, `named_groups` inside another loop | none left: each is one pass or feeds a map | | fine |
| nfa.c:436 (257 groups), emit_vm.c `vm_isl_cands` (its comment: 4), registry, schema and option tables | constant | no | fine |

## PROBED-AND-HELD

- Rows S5111 to S5121: section 1f's new lines run alone (GEN/res.sh, cut from the subject's script) on each prebuilt plant: every row goes red on the line its header names. Extra reds: S5114 also reddens `reachwalk chain`, S5116 also `possess shared`, S5117 also all the other three member-list lines (S5117's credited `refread` line does go red).
- Mutants and what catches them (res = 1f's 11 lines, code = 19 lines of arm 13, corpus = one .rxt through tests/harness/run.sh). Control GENMUT=0: 11/11, 19/19, corpus rc 0.
 | mutant | caught by |
 |---|---|
 | 1 no skip in `bref_mark` | UNSEEN (GEN-8) |
 | 2 `rc_rebase_refs` in place | UNSEEN, wrong answers (GEN-2) |
 | 3 `seen_add` never records | res `cfgset` ("the witness shrank") |
 | 4 `reach_add` wrong order | UNSEEN (GEN-7) |
 | 5 never judged, answers "pinned" | code: 5 lines; res: both `reachwalk` lines |
 | 14 never judged, fail-closed branch kept | code: 6 lines; res: both `reachwalk` lines |
 | 6 judged by the first arrival, a pinned one too (= S1763) | code: `dual` in the ab order, that line only |
 | 7 `group_names` not reset in `rc_bind` | fixture deliver_clash_caller.rxtin gives another output (the only one of 129); the mutant refuses with "two named subpatterns have the same name", where run_rxtsource_tests.sh:4180 asks for its own text (line read, not run) |
 | 8 not restored on leave | no difference anywhere: 129 files, corpus, w/scope.rxt. I found no reader of the names after a sub-parse, so it looks equivalent today |
 | 9 clash: last seen | UNSEEN (GEN-6) |
 | 12 clash: last partner | UNSEEN (GEN-6) |
 | 10 clash: owner test ignored | res [K220] clash line |
 | 11 steps fixed at n | UNSEEN (GEN-9) |
 | 13 run order reversed | corpus: tests/backrefs/dupnames.rxt:127, :130, :164 |
- S161 re-aimed: red on tests/recursion/dupnames.rxt:46 and :49, the cells its header names. S1763 re-aimed: red on the `ab order` line of arm 13 (d). S1761: red on the three-file chain and both `dual` lines.
- Map contract, by reading all callers of `pcrec_keymap_at` (7 call sites in 5 files): each stores a non-NULL value before the next call on the same map, and no returned cell is held across another call on it. `gate`'s key is a hash and `pg_intern` settles collisions itself.
- Removed names: no live comment or guide names `ng_is_duplicate`, `km_at` or `KeyMap`; the hits left are frozen call-graph dumps under docs/design. The only false sentence found is GEN-1's.
- Growth linear on the subject: `config`-less targets, definitions, target+definition pairs, `include` fragments, at 1,000 / 2,000 / 4,000 (x1.4 to x2.0).
- 100 code sites and 1,000 / 2,000 / 4,000 pinned lib lines, plain build: subject 146.7 / 184.0 / 258.3 M, BASE 6,279 / 25,783 / 106,482 M.

NOT DONE: `make test` or any whole suite; `variant`, `analysis`, `serves`, the measures tables and `vocab_lookup` were not measured. "UNSEEN" means unseen by the checks named here plus a grep of the suites for the text or shape, not by a full run.
For the coordinator: the [K218] chain line red in plants/SUITES is on the subject too. Its output stops inside the path, which fits the 256-byte limit of `pcrec_error.msg` under this round's long TMPDIR; I did not rerun it with a short one.

## End
CRITIC COMPLETE
