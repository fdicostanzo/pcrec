# Critic contract, round ledger-code (r294)

## Findings

read: COMMON, spec.diff, src.diff (compile.c), kit.

### CONTRACT-1 CONFIRMED, doc (medium): `--size-cap=refuse` does not refuse a pattern the node limit or a byte stop refused
Spec the branch's new paragraph 8.4-1c (new sentence): "a VM attempt that passes [the node limit] is answered by the same rows, and `--size-cap=refuse` denies them for it too"; §8.4¶3 "an artifact over either limit is refused rather than shipped slower, and the diagnostic quotes the caller's own unrescued artifact"; cli `--help` "refuse: REFUSE it rather than ship a slower one".
Observed: six nested `{41}` (`((((((a|b){41}){41}){41}){41}){41}){41}`) `--size-cap=refuse`: BASE rc 1 "VM exceeds 131072 emitted nodes"; SUBJECT rc 0, K=1, `UNROLL_K_WHY "size-model"`. Twelve nested and a 700-word list in three `{9}` likewise ship. The unrescued artifact (`--unroll=8`) is "at least 1500228 bytes (limit 500000)".
Cause: compile.c `size_term_choose` takes the argmin in step 1 with no bar where `!ok[0]`, so step 2 (`unroll-rescue`, the only row the switch denies) is never asked. SIBLING in BASE: a completed over-cap default whose argmin K saves 25% already ships under the switch (`(?:(?:(?:(?:[^x]y|y){20}|y){1,20}|y){20}){0,9}needle`, BASE rc 0). New here: a stopped default has no bar at all, so what takes K is a rescue by definition, and the node-limit population is newly accepted under the switch.
Fix, small: word the branch's new paragraph 8.4-1c/¶3 and cli.md §1.15¶5 (the size term's own choice is not denied), or make a move off a stopped default count as the rescue (then the stamp reads `cap-rescue`). Needs a ruling.

### CONTRACT-2 CONFIRMED, doc (medium): the "at least N" of a final refusal is not a lower bound of the smallest artifact (limits.md §8.4¶4)
Changed sentence: "refused with the figures of the smallest artifact pcrec could make without changing an answer (a lower bound of them, said as "at least", where that attempt was stopped)". When nothing fits, `size_term_choose` re-emits the DEFAULT K (`*out_k = k[0]`), so the figure is K=8's.
Witness (low-subject, code limit 30,000): `(?:(?:(?:(?:(?:a|b){0,9}c|d){9}e|f){0,9}g|h){9}y|z){9}` -> "at least 90022 bytes of emitted code (limit 30000)"; `--unroll=1` -> "34740 bytes". Default total limit, `--max-emit-code-bytes=4000000000`, a list of about 1,600 words in three `{9}` (R/contract/m4.py): "at least 3000022 bytes of emitted C source (limit 1000000)"; `--unroll=1` 1,161,388, and `--max-emit-bytes=1200000` compiles it. So N overstates the limit needed 2.6x, while the message advises raising it. The old sentence was already untrue (K=8 re-emitted in BASE too); the new parenthesis adds a false bound. Also false for CONTRACT-3's patterns, which ship at K=1.
Fix, small: "refused with the figures of the caller's own unroll factor". Better general form: when the ladder ran, quote the smallest measured rung (it is known: `st_total[]`/`st_code[]` of a completed rung).

### CONTRACT-3 CONFIRMED, design + doc (medium): the class is not closed: two refusals that depend on K never meet the ladder
(a) The replication-product limit (`emit_vm.c` `vm_count_slots`, near :3355, a "literal alias of PCREC_MAX_VM_NODES" in limits.def) still ends in a plain `pcrec_ctx_fail`, not `size_refusal`. `(?:` x7 `(a|b)` `c|d){7}` x7: SUBJECT rc 1 "nested bounded repeats would replicate a body 823543 times in total (limit 131072)"; `--unroll=1` rc 0. Same for 18 nested `{2}`. The message does not name `--unroll=1`.
(b) A stopped default whose counts are all <= 8 has no live counter rung, so `size_term_applies` is false and no K is tried. `(?:` x6 `(a)` `){7}` x6: rc 1 "at least 1500025 bytes ... try --unroll=1"; `--unroll=1` rc 0. Wrapping the SAME pattern as `(?:...x){9}` compiles by default at K=1.
Both the same in BASE (no regression), but new the branch's new paragraph 8.4-1c says the node limit "is a size limit to this ladder" and that after it rungs run "on a program with a counted repeat"; these programs have one and get no ladder. K196's own argument (the count follows K) covers (a), and since `vm_count_copies` walks a body once, the comment's only reason for the product check ("the walk is the cost") is gone.
Fix: (a) route the product refusal through `size_refusal` (small; accepts more, needs a sabotage row); (b) ask "would a smaller K change the program" instead of "is the counter rung live at K=8" (medium). Least: ¶1c says "a repeat counted past the default unroll factor". Blast radius: newly accepted patterns only.

### CONTRACT-4 CONFIRMED, doc (low): sentences the diff left, now false or incomplete
- tuning.md §2.16¶1, limits.md §8b¶3 ("a smaller K ships only if its bytes are at most 75 % of the default K's"), and `--list-axes` size-term rows 4 and 5 ("its argmin K saved at least 25% of the default K's bytes"; compile.c `axlist`): a stopped default has no bytes and no bar is asked. Six nested `{41}` stamps `size-model` with no default size measured. The threshold is not asked either.
- tuning.md §2.17¶3: "the emitted-size caps and the DFA caps are the only quantities that decide", two paragraphs below the edited table row that adds the VM-node limit.
- match_api.md §6.3.3 `"size-cap-retry"` ("an emitted-SIZE cap"), `--list-axes` engine-route row 8, tuning.md §2.5¶7 and §2.41¶9b, cli.md §1.15¶5 and `--help` `--size-cap` ("either limit"), lib/pcrec.h at PCREC_SIZE_CAP_REFUSE: the node limit is not named. match_api.md §6.3.5¶3 was edited; its siblings were not.
Fix: small, one pass by grep.

### CONTRACT-5 SUSPECTED, doc (low): the stderr note after a node stop
`size_drop_note` (compile.c ~:1045) always says "the emitted-size cap forced a smaller artifact ... Raise --max-emit-bytes/--max-emit-code-bytes to keep the faster form". It carries no number, so no unit is wrong, but after a node stop no option raises that limit. In my witnesses (1,150 words + twelve nested `{41}`, K=8 stops on nodes, islands dropped) the K=1 attempt was over the BYTE limit, so the advice held. Would confirm: a program whose only obstacle is the node limit and that a drop row fits; I found none. Likewise I never produced a stamp whose CAP is 131072, so "both count VM nodes" (§8.5¶4, match_api §6.3.5¶3, tuning §2.17) is read from `pcrec_size_stop_nodes`, not observed.

## PROBED-AND-HELD

ORACLE NOTE: the kit's 8-bit libpcre2 REFUSES most of the newly accepted patterns (error 120, too large), so I compared with libpcre2-32 on the same bytes (no UTF), match limit 1,000,000 (R/contract/o32.py). Nobody can check these patterns against the 8-bit library.
- Answers, default limits (R/contract/f2.jsonl): 81 generated patterns, longest accepted 399 bytes; 57 newly accepted (BASE: node limit, or killed at 4 GB), every one with a stopped default attempt. 53 compared (4 refused by the 32-bit library too): 10,278 (subject, offset) cells equal in span and all captures, 3,148 of them non-empty matches, longest match 1,491 bytes, 48 patterns with at least one; 0 wrong. NOT compared: 400 cells where libpcre2 hit its match limit, 890 cells not reached when the matcher ran past my 25 s bound (exponential nests). Start offsets: all up to 24 bytes, sampled (about 7) above.
- Families newly accepted: nested, captures, backreferences, lookaround, mixed, sequence (2), alternation (9), optional nests; plus 2 call-in-repeat patterns by hand (388 cells equal). RING family: my random rings never reached the ladder; six hand rings did, but BASE accepts them too (up to 1,051 MB), so no newly accepted ring was tested.
- Give-ups at default limits: 0 of 6,955 cells on subjects up to 64 bytes; 0 on the longer ones that finished. Two of the hand rings gave up (-3) on 1 of 194 cells each.
- `--backtrack-frames` 1, 7, 64 with -fsanitize=address,undefined, 21 newly accepted patterns: 9,151 equal, 4,265 `-3`, 0 wrong, no sanitizer report except the kit driver's own unfreed capture array.
- `rx_search_in` with exact-size heap buffers of 3 and 40 frames, sanitized, 16 patterns: 3,704 equal, 1,700 `-3`, 0 wrong. `_match_in`, `_match_caps_in` and the iterator not run.
- Low-limit pair: 108 patterns, all refused by SUBJECT (K=1 is over 30,000 bytes too): no evidence on answers.
- Spec sentences run and true: exact figure up to 3x (1,119,658 bytes at limit 500,000), "at least" past it, both limits; the slot-count refusal text, and that default limits answer the same pattern with a byte refusal; §8.1¶5 raised limits move the stop; §8.5¶4 and §2.17 lower bound (BASE "exact 1837001 > 500000", SUBJECT "exact 1500088 > 500000", and "hybrid 1500088 > 500000"); `--size-cap=refuse` does deny rungs 2 and 5. The node refusal says "VM exceeds 131072 emitted nodes", with no N, so R-1's "at least N" is true of the byte messages only.
- known_issues K196 figures re-run: six nested 39-40 MB (K=1 alone 16 MB with captures, not the entry's 5.3 MB), optional nest 128 MB, twelve nested 44 MB and 0.11 s; BASE 2,975 MB. The ring's 15 MB, the 2,740-byte pattern and the 2.4 GB figure were not re-run (growth lens).

## End

CRITIC COMPLETE
