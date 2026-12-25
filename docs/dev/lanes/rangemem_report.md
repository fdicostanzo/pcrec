# rangemem: memory of a wide Unicode class written many times (K260)

## Summary
Cause: the encoding lowering built a byte tree for every WRITTEN class, and the necessary-run walk folded each tree again. Fixed at class level: one tree per SET, one value per tree. `[\p{L}]` at 500 / 1,000 / 10,000 copies: 502 / 999 MB / 10 GB to 54 / 81 / 574 MB; the 500-copy compile 2.0 s to 0.08 s. No emitted byte, answer or refusal text moves. 140 lines of `src/` added, 16 removed. K260 stays OPEN, narrowed to different sets and lookarounds.

Where the peak is, 500 copies, base main 8e2904663 (massif 514 MB; `rangemem_evidence/peak_sites.txt`; RSS 502 MB):

| pass | MB | a copy | live |
|---|---|---|---|
| `pcrec_lower_enc`: split 229, spine 65, merge and heads 65, branch list 33 | 392 | 785 KB | 234 KB tree; 70% dead scratch |
| necessary-run walk under `pcrec_emit_vm` (req.c, desc.c) | 91-95 | 185 KB | one value a copy |
| parse, `cpset_grow` | 18 | 35 KB | 10 KB |
| groups.c `go_cat` | 10 | 20 KB | live |

Which refusal answers: 2,000 copies end at "pattern too large: 661173 bytes of emitted code (limit 500000)", in the VM attempt. The count that is certain before lowering is `pcrec_size_floor`, which refuses past three times a limit, so from about 4,400 copies.

| shape | saves | risk | verdict |
|---|---|---|---|
| refuse from a count | nothing at 1,000 copies (1 GB, and it compiles) | a tighter count refuses patterns that compile today (D158) | no |
| release scratch | about 3x | arena marks across nested builders | no; the one lever left for DIFFERENT sets |
| share by set, fold once | 10-20x | a write to a shared node; a wrong share | BUILT |
| smaller records | a constant | touches every pass | no |

Siblings (`families.tsv`, 18 families, MB at 1,000 copies, main / now): `(*UCP)\w` 1,345 / 67; `\P{L}` 994 / 80; `\p{L}+,` 1,515 / 140; `(\p{L})` 985 / 65; alternation 1,078 / 70; compound 982 / 64; `(?i)` 231 / 40. NOT covered, in K260: different sets 1,098 / 1,100; `(?<=\p{L})a` 1,463 / 233 and `(?=\p{L}).` 1,158 / 243 (what is left is not traced); `\p{Han}` x 500 takes 11 s for another cause.

## Decisions
Condition (a), after the lowering (grep):

| pass | touches a node | why sharing is safe |
|---|---|---|
| emit_vm.c `u.call.save/nsave` | WRITES | `A_CALL` only; a byte tree holds none |
| lower_enc.c `u.rep.revbody` cleared | WRITES | inside the lowering, `A_REP` only |
| groups.c GoMemo; landctx.c LcMemo | keyed by address | value is a function of the subtree |
| landctx.c LbItem; nfa.c `chk_find` | keyed by address | lookaround and `A_BOOL` nodes only |
| req.c RnPosTab; `RbWalk.wide` (new) | keyed by address | position sets; the tree plus its one input |
| endwin.c `EndMark.tail`; nfa.c `NfaLower.tails` | keyed by address, a fact of the PLACE | keys are `A_EOL` nodes only; a byte tree holds none |
| mrl.c group table `root` | keyed by address, a fact of the PLACE | keys are `A_CAP` nodes only; a byte tree holds none |
| `pcrec_spine_build` in emit_vm.c, lmwalk.c | new nodes over old | children read only |
| node counters, parent walks | none found | every walk still visits each copy, so counts stand |

`pcrec_lower_shared_check` sums each shared tree at its first share and again at the end of a successful attempt, in every build; a planted write in req.c gave "internal error: a pass wrote to the byte tree..." and rc 1. (c): the hash is confirmed by comparing every interval; the lowering makes no reversed tree; byte encoding makes no wide class. Each written class keeps its own `A_WCLASS` node.
S-U8, S303 and S465 were re-anchored (their context lines moved).

## Checks run
- emit_sweep against 8e2904663, byte and utf8: 0 movers, refusals and stderr included (8,369 patterns), both run before the first commit on the same `src/`.
- Lowered limits: `emit_sweep.py --variant all` (plain, lowsize, lowdfa, lowboth, lowthr; both encodings; 8,391 patterns): 0 movers, 0 asymmetric in every stream, up to 1,133 refusals alike. It ends rc=1 for a pin that is stale on MAIN too: the lowdfa/lowboth manifest expects `[^c]{0,4}$` to carry `no-nullable-collapsed`, and neither side does. Not touched.
- `share_diff.py`, 300 random repeated-class patterns: 6 option sets, 0 differ; 300 more on two lowered-limit builds (127 refused): 0 differ.
- strict, test-resource (190/0, [K260] 56 KB and 40 KB a copy, ceiling 120 KB; base driver 1,027 and 1,374 KB), test-core, test-alloc, test-rxtsource: green.
- test-codegen: 22 of 23 scripts. RED: `run_landmark_walk.sh`, 3 [reach] timing ratios, with this lane's other runs on the box; alone at once after: 87/0.
- `wide_share.rxt` 78/0; deny axis: 0 undocumented refusals. Population pins and the mech shard table re-derived.
- Mech: S5450 (2 FAIL), S5451 (15 FAIL), S5452 (2 FAIL), S303: DETECTED. S-U8 and S465: not finished here (over two minutes), sent to a cloud `mechrows` run.
- Doc lints green.

## State at handoff
Last ruling applied: R-1. Branch lane/rangemem, off 8e2904663, not merged. OWED: `make test` (box queue, job rangemem-test) and the cloud `mechrows` run of S-U8 and S465; both report to main. A critic round stands before landing (R-1). For main: the stale emit_sweep manifest pin above. Next lever for K260: trace the 234 KB a lookaround, then release scratch for different sets.
