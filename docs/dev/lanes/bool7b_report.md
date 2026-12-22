# bool7b: unit U7b of the exact-span row (`A & B`, `A & ~B`): the package, the node, every non-size refusal

Lane bool7b (opus), 2026-12-22, branch lane/bool7b, cut from lane/bool7a at bb4b4b479. Build go D222; design `docs/design/checkers/span_row.md`.

## Summary

The optional package `bool-ops` exists and is off by default. With it on, `&` and `~` parse, make an `A_BOOL` node, and every program that
holds one is refused: by one of the design's rows 1 to 13, or by row 14, `'&' is not built yet`. With it off no byte moved over the corpus.
Nothing of U7c or U7d is built. The review fixes of the groundwork (ruling R-3) are merged in. The cloud test and the sabotage rows' run in the real mech runner are owed.

## What was built

| part | what |
|---|---|
| 1 registry | module `bool-ops` with two rows (`a&b`, `a&~b`), the row flag `by-name` (left out of `all` and the named sets), the "off means a plain character" value, registry_check's arms. A set name may stand in a list: `all,bool-ops`, on the command line, in the library member, in a `.rxt` features line |
| 2 parser | `src/parse/mod_boolops.c` and `p_and` in parse.c; rows 1 and 2, and two refusals of the grammar (empty operand, misplaced `~`) |
| 3 node | `A_BOOL`, `u.span` (count, polarity and body of each filter), the visitor arm, the arms and tests listed below. Text facts read the left operand, construct facts every operand. Architecture register row 5 taken: `pcrec_ph_node` switches on the kind row's TEXT. Rows 4 and 23 not taken |
| 4 checks | `src/opt/span.c`: tree check (rows 3 to 7), `Ctx.span`, the resolver (row 8). select_engine.c: the `span` engine row and `span_refusals[]` (rows 9 to 13), then row 14. Behind them an internal error, so no such program reaches an emitter |
| 5 spec | pattern_language.md §7.13 (provisional: structure, meaning, every message), §2.3, §2.4, §3.1, §9, §10; cli.md §1.17, §2.13; registry.md §2, §3, §9; rxt_format.md §1.3, §1.5; lib/pcrec.h; the generated index of pcre2_compliance.md |
| 6 open note | `--count-groups` stops after engine selection for such a program, so rows 9, 10 and 14 are asked. Exception, in cli.md §2.13: captures are off for that query, so row 11 is not. The `built` column says `unbuilt` off the same constant as row 14 |

Also: ruling `entry-order` is in the design; ruling `sort-locale` is done (`LC_ALL=C` in run_core_tests.sh).
New suite `tests/bool_ops/` (section `test-bool-ops`): 91 whole-text refusals, 33 resolver cases, the package-off comparison, the `.rxt` cases.
Sabotage rows S4927 to S4929 and S4941 to S4954; S4955 and S4956 unused.

### Design corrections (none changes what a user sees)

1. The list is `u.span`, not `u.bool`.
2. Row 1's text is the longer one, D218's.
3. Rows 9 to 14 are one first-match table in select_engine.c. Row 13 is there and not in the island's exclusion list; the `span` engine row is in `analyses[]`, not in the lookaround table.
4. The resolver counts a loop's other iterations on both sides of its body, and keeps one byte per node; computed per level it would be quadratic.
5. Row 4's advice is also withheld for a call to a group that reaches a recursive one.
6. A callout marked `once` behind an `&` is refused earlier, by the callout pass in its own words.
7. The grammar's two refusals had no text in the design. **These texts are mine**; they are in the design and in the spec now.

### Tests of a kind by `==` or `!=`

176 lines in 29 files (the design said 165 in 28), outside the two new files. One word per site:
`spine` walks an A_CAT or A_ALT chain and stops at an `&`; `through` looks through a wrapper kind; `leaf` asks for a kind with no `&` case (call, reference,
callout, anchor); `false` asks for a class, a repeat, a lookaround, a capture or the empty node, and "no" is right for an `&`; `unreached` is in the VM
emitter; `new` is this unit's; `comment` is prose.

- `core/cpset.c`: 244 false, 265 false, 460 false
- `core/internal.h`: 2843 through, 3250 leaf, 3251 false
- `facts/desc.c`: 315 spine, 430 leaf, 431 false, 470 spine
- `facts/endwin.c`: 193 leaf, 301 spine, 302 spine, 339 leaf
- `facts/groups.c`: 426 spine
- `facts/landctx.c`: 94 false, 95 leaf, 270 leaf, 437 spine, 442 spine
- `facts/req.c`: 996 false, 1378 false, 1385 false, 1386 leaf, 1488 false, 1503 false, 1543 false
- `facts/widths.c`: 108 spine, 143 spine, 291 leaf
- `gen/emit_vm.c`: 1451 through, 1498 unreached, 1669 through, 1982 spine, 2268 spine, 2271 spine, 2425 spine, 2429 spine, 2443 spine, 2447 spine, 3547 spine, 4278 spine, 4282 spine, 4303 spine, 4307 spine, 4373 spine, 4378 spine, 4382 unreached, 4391 unreached, 5782 spine, 5786 spine, 5805 spine, 5809 spine
- `gen/lmwalk.c`: 70 spine, 161 spine, 391 false
- `ir/nfa.c`: 111 false, 120 false, 601 spine, 607 spine, 612 false, 681 spine, 685 spine, 704 spine, 708 spine, 1360 leaf, 1377 leaf, 1378 leaf
- `opt/altnf.c`: 179 false, 237 false, 243 false, 529 false, 548 false, 549 through, 556 false, 557 false, 589 false
- `opt/atomic.c`: 106 spine, 112 spine, 183 spine, 189 spine, 263 spine, 269 spine, 345 spine, 351 spine, 545 false, 656 spine, 662 spine, 780 spine, 786 spine, 1049 spine, 1055 spine, 1092 spine, 1098 spine
- `opt/callgraph.c`: 169 leaf, 195 false, 225 leaf, 257 leaf, 761 leaf, 880 leaf, 996 leaf
- `opt/callout.c`: 84 false, 229 false, 230 false, 314 false, 330 false, 456 false, 463 leaf, 471 through, 473 spine, 482 false, 652 false, 655 through, 899 leaf, 903 leaf
- `opt/derive.c`: 165 false, 193 spine, 197 spine, 219 spine, 223 spine
- `opt/mrl.c`: 474 spine, 481 spine
- `opt/possessify.c`: 806 leaf, 1496 spine, 1503 spine, 1511 spine, 1515 spine, 1679 spine, 1689 spine, 1692 spine, 1785 leaf, 1994 false, 2072 spine, 2249 spine
- `opt/revdet.c`: 221 spine, 228 spine, 261 comment, 284 false, 451 spine, 523 spine, 529 spine, 667 spine, 679 spine, 686 spine, 809 spine, 813 spine
- `opt/select_engine.c`: 253 leaf, 254 false, 262 false, 318 false, 681 new
- `parse/ctxnode.c`: 57 spine, 236 false, 246 false
- `parse/definitions.c`: 469 false
- `parse/mod_assertions.c`: 180 leaf
- `parse/mod_backrefs.c`: 655 spine, 659 spine, 664 spine, 668 spine
- `parse/mod_callouts.c`: 226 leaf
- `parse/mod_lookaround.c`: 382 spine, 480 false, 976 false, 995 false, 1316 false
- `parse/mod_vars.c`: 220 leaf, 286 leaf
- `parse/parse.c`: 55 leaf, 57 new, 86 spine, 2200 false
- `parse/rxt_compose.c`: 302 spine, 306 spine, 311 spine, 315 spine

### Switches over a kind

`all` visits every operand; `left` reads the left operand; `inexact` reads it and says the description is not exact; `declines` gives the safe answer;
`none` has nothing to do; `loud` is an internal error; `erases` lowers as the kind row says; `skips` and `left-alone` do not enter; `may-fail` treats the node
as one that can fail after its text; `widens` gives the widest set; `culprit` names the node in a callout's advice; `core` accepts it; `no` answers no.

- `core/internal.h`: pcrec_ast_visit all
- `facts/desc.c`: pcrec_pd_node inexact, pcrec_ph_node left
- `facts/endwin.c`: ew_walk_marked left, em_tails declines
- `facts/groups.c`: go_width_node left, go_width left, go_note none, go_body none
- `facts/landctx.c`: lc_desc_of inexact, lc_bearing left, lb_walk left, lc_pwalk left, lc_line_run left
- `facts/req.c`: rb_walk_at left
- `facts/startanch.c`: sa_walk left
- `facts/startset.c`: ss_walk left
- `facts/widths.c`: em_set left, rw_node left
- `gen/emit_vm.c`: vm_det_seq declines, vm_cap_offsets declines, vm_rev_caps declines, vm_cost loud, vm_count_slots loud, vm_isl_words declines, vm_rev_emit declines, vm_walk_caps all, vm_walk_calls all, vm_emit_node loud
- `gen/lmwalk.c`: lm_maxw declines
- `ir/nfa.c`: compile_ast erases
- `opt/altcls.c`: altcls_walk left-alone
- `opt/altnf.c`: anf_head left, anf_node_same declines
- `opt/atomic.c`: pcrec_has_atomic all, pcrec_has_lookaround all, pcrec_has_collapsible_rep all, pcrec_ast_stamped_by all, dis_walk all, pcrec_has_bref all, pcrec_bref_mark all, pcrec_live_arm all, pcrec_has_linked_call all, pcrec_has_call all
- `opt/callgraph.c`: cg_wedges all
- `opt/callout.c`: co_choice culprit, co_choice culprit, co_look_retry_inert declines, co_line declines, co_reaches all, co_walk all
- `opt/derive.c`: qf_walk all, q_rewrite left, qp_walk all
- `opt/lower_enc.c`: subtree_is_identity all, lower_walk all, cap_sig all
- `opt/mrl.c`: pcrec_minw left, pcrec_nullable left, cwmax_walk left, cwmin_walk left
- `opt/possessify.c`: cap_index all, fst_leaf none, first_eval left, gk_build declines, ps_node left, item_first left, pss_walk may-fail
- `opt/revdet.c`: rd_shape declines, rd_reverse loud, pcrec_revdet_first widens, rd_alt_disjoint declines, rd_walk declines
- `opt/select_engine.c`: bot_outside_looks skips
- `parse/ctxnode.c`: lang_charset declines, pcrec_look_product_body_ok declines
- `parse/definitions.c`: pcrec_ast_is_core core, eol_tail_plain declines
- `parse/mod_backrefs.c`: br_strip_caps all
- `parse/mod_lookaround.c`: la_has_kreset all, lj_push_kids all, lj_dupname all, lj_walk all
- `parse/mod_vars.c`: vars_assign all
- `parse/parse.c`: pcrec_is_bare_anchor no
- `parse/rxt_compose.c`: rc_remap_caps all, rc_find_root_call all, rc_view all

**Not exercised yet.** The `loud` arms, `erases` in nfa.c and the facts' `left` arms that only run after engine selection cannot be reached while row 14
stands. They were read, not run. U7c and U7d must test them.

## Checks run

Base: a build of bb4b4b479. New: the binary of the delivered code, after the merge of lane/bool7afix (the cost figures are from just before it). Exit code, stdout and stderr compared, from direct runs.

| encoding | engine | patterns | compiled | moved |
|---|---|---:|---:|---:|
| byte | auto, dfa, vm | 6,272 each | 5,693, 3,481, 5,693 | 0, 0, 0 |
| utf8 | auto, dfa, vm | 6,272 each | 5,765, 3,529, 5,740 | 0, 0, 0 |

No timeouts. `a&b`, `a~b`, `~a`, `&`, `[a&&b]` and five escaped, quoted, classed or `(?x)` forms: 180 comparisons against the base (2 encodings, 3 engines,
`none`, `std1`, `all`), 0 moved. Between the feature sets the five artifacts differ only in the two lines that stamp the set's name and modules
(`PCREC_FEATURE_SET`, `PCREC_FEATURE_MODULES`), as every artifact does.

Compile cost with the package off, `instructions:u`, new over base, over the corpus: default x1.00016, dfa x1.00025, vm x1.00036, utf8 x1.00013.
Ten everyday patterns, median of 9 runs: x1.00004 to x1.00053. The cost is a constant of about 5,000 instructions per run. On patterns refused in
the parser the whole run is about 450,000 instructions and it shows as about x1.01 (`\A+` x1.0066, `(a|b\1)(?<=\1)x` x1.0090; single
runs in the corpus sweep up to x1.020). That is above x1.005, on refused patterns only as far as I looked.

Fuzz, package on: 18,000 generated patterns with operators, none compiled. It found one internal error (a callout behind an `&`), fixed; two of the three
seeds were run again after the fix and were clean.

| check | result |
|---|---|
| `make strict` | rc 0 after a `make`. It refuses while `build/` is older than its sources (seen after the merge); an earlier run that failed with no compiler message was probably the same |
| core, registry, cli, reject, bool_ops suites | rc 0 each |
| cloud population, cloud-check, test-ci-shards, sabotage anchors, reach-arm lint, spec history | green |
| the 17 sabotage rows, planted in scratch copies | each red in the bool_ops suite. Not run in the mech runner |

**A tool fault, not fixed.** `tests/ci/cloud_plan.py` takes its sections from the table it rewrites, so it cannot add a new section, and it writes the two
`cloudgate-*` extras twice. I restored the `test` table and added the `test-bool-ops` row by hand.

## STATE AT HANDOFF

Branch lane/bool7b, main not merged. Nothing is queued on the box.

**Ruling R-3**: lane/bool7afix 55732f402 is merged. One conflict, the text count in run_core_tests.sh (11 against 13); its side taken. This unit adds no
refusal through `decline_kinds[]`, so the 13 texts stand. `pcrec_checker_bearing` does not name the span yet: no program with an `&` gets that far. U7c adds it, there only.

OWED, both dispatched on the merge commit, owner main:

- cloud `test`, branch cloud/main/test/bool7b-r3. codegen, rxtsource, callouts, lookaround and the corpus were not run here. The earlier
  cloud/main/test/bool7b is the commit before the merge; it is superseded.
- cloud `mechrows`, name bool7b: S4927 to S4929, S4941 to S4954; the re-anchored S1154, S1676, S210, S3357, S3704, S465, S94; and S3789, S4414, S4926, which R-3's merge edits.

**For U7c and U7d.** Row 14 and the `built` column hang on `PCREC_BOOL_BUILT`. S4951 (row 14 gone) must be re-aimed when it goes.

## Landing note (main, 2026-12-22)

S3709 called `lj_kids`, which this unit replaced by `lj_push_kids` (cloud test, shard 5, [SABAFTER]). Re-aimed; planted by hand: offsets 2 and 0 become 8 and 6, test-reject red.
