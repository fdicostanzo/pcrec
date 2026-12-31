# findings, lens trade, round u4d4-switch

## Findings

### TRADE-1 the VM's search over the 566 newly split patterns has no answer check inside `make test`
CONFIRMED. Population over 7,996 distinct corpus (opts, pattern), 5,593 with `(` (`R/trade/pop.py`, `an.py`; R/subject default against `-fno-vm-free-search`): 566 VM->split, 10 VM->empty DFA; VM hybrid searches 1685 -> 1109.
By scan form: unanchored 1335->933, attempt 231->137, rev-end 119->39. RX_VM_RESEED exact 949->411 (others barely move); CEILING prefilter-window 488->320, none 1650->1245. No scan, reseed or ceiling value falls to zero or a handful.
The DFA_PREFILTER values on a VM search that do: run-pinned-bounded 8->1, first-memchr-bounded 5->2, first-class-bounded 20->7 (REQ_WHY untestable 14->4).
Who still runs the VM's search of these, answers checked, over the corpus: only the axes deny job (`make test-axes`, opt-in; the `-fno-vm-free-search` row of cloud_axes_shards.tsv, so the cloud full suite). In `make test`: split_check.py's `answers` asks only the default artifact `b` (`ar = [(o, p, b, ...)]`); its `d` (denied) is compared as TEXT only; run.sh compiles the default. CI, `make ubsan`/`asan` over the corpus no longer meet it either. Also every OTHER public-deny axis job now runs on top of the split for these patterns, not on the VM's search.
severity: maintenance. effort: small. blast radius: any VM-search defect reachable only by these shapes passes `make test`/CI. file: tests/captures/split_check.py (the `'answers' in only` block).
fix: have `answers` also ask the denied artifact `d` on the same subjects (+566 compiles).

### TRADE-2 mrldiff's default-route arm became DFA-against-DFA on 13 of its 69 prefilter-window patterns
CONFIRMED. `R/kit/slot python3 -I R/trade/mrl.py R/subject/tests/mrl/patterns.txt`: of 73 patterns, R/base has 69 with RX_VM_PRUNE_CEILING "prefilter-window"; R/subject 56; 14 are split, 13 of them had the window: `(ab){2,6}c` `((a)b){2,6}c` `(a(b)){2,6}c` `(abc){2,5}z` `(ab){2,6}?c` `(()){2,4}b` `((a|b)){3,8}c` `(a{2,4})b` `((?:a|bc)+)d` `(x)(?:a|bc)+d` `(a+)b` `(\d{3})-(\d{4})` `a(b|c)+d`.
The script (unchanged; run_mrldiff.sh header "THE ENGINE" and `one_pattern "$pat"`) runs that second arm to test the window clamp, "the newer and riskier of the two". On a split, pruned and `--harness=no-length-prune` sides share the DFA search, so the arm compares nothing about the window; nothing counts the window-clamped population, so it stays green. The `--engine=vm` arm (subject end) is unaffected.
severity: maintenance. effort: trivial. file: tests/mrl/run_mrldiff.sh (`one_pattern "$pat"`). fix: pass `-fno-vm-free-search` in the default arm (and floor its window-clamped count).

### TRADE-3 the m5 stage-1 stamp manifest holds no VM-hybrid search any more
CONFIRMED. `R/trade/st.py` over the manifest's 12 patterns: the only two with a VM prefilter, `a(b|c)+d` and `(a)(b)(c)`, are now RX_VM_SEARCH "dfa"; the two remaining "vm" searches (`(a(?1)?b)`, `(\w+)\s+\1`) have VM_PREFILTER "none". The re-pin (DFA_TABLE "premultiplied"->"none", DFA_PREFILTER "run-pinned"->"none", EMITTED_BYTES both rows) has a true reason, but no row now holds any stamp or byte count of a hybrid whose search the VM finishes.
severity: maintenance. effort: trivial. file: tests/codegen/manifests/m5_stage1_stamps.tsv; run_cpset_structure.sh:~1187. fix: add the two patterns' old values under `-fno-vm-free-search` rows, or one unsplit hybrid such as `((a)|b)b` (my probe: RX_VM_SEARCH "vm").

### TRADE-4 run_vm_tests' §4.7/P-3 cliff guard (and its "the hybrid DOES have one" row) now reads a split artifact
CONFIRMED. `R/subject/build/pcrec -p rx -o h.c --pattern '(a*)b'` -> RX_VM_SEARCH "dfa", VM_PREFILTER "hybrid", `_prefilter` present. tests/vm/run_vm_tests.sh (unchanged): `cliffhy` (~l.432) asserts "the prefilter answered and the VM was never entered", true by construction for a split (no VM in the search); the earlier `grep -q '_prefilter'` on `(a*)b` passes on the split's scan function. Both rows claim the hybrid's ordering (prefilter before the VM); a VM search that stopped consulting its prefilter would still pass here.
severity: maintenance. effort: trivial. fix: add `-fno-vm-free-search` to those two compiles.

### TRADE-5 (minor) dfahat: ten live movers left the manifest and their VM form is not held as movers
CONFIRMED by reading tests/startset/dfahat_checks.py (`if not b["id"].endswith("+vm"): movers.add`). manifest_s3_dfa.tsv lost 12 rows: 2 now empty DFA, 10 split (5 rev-end, 5 cover: `(\b)x`, `((?<!a)z)`, `((?<![ab])z)`, `\b(\d{4})\b` x2). The +vm re-read checks structure only when a block IS a mover; the 5 rev-end ones are held by FLOOR_PROVED 5 (its new reason is true), the 5 cover ones by no floor or manifest.
severity: maintenance. effort: small. fix: a small floor on the number of `+vm` movers.

## PROBED-AND-HELD

- Re-recorded pins recompiled: all 24 d3_census cells removed are VM->split under default and VM under the deny (floors 180->168, 231->219 follow); all 12 manifest_s3_dfa rows removed are split (10) or empty (2); the reasons are true.
- cloud_axes_shards: only `--harness=vm-free-search` gone (lever retired; `-fno-vm-free-search` job present); cloud_mech_shards: no row lost, S5952-S5956 added; every sabotage file has a row.
- run_fallback_table rows given the deny: `decline-split` itself is witnessed (seq-split at overflow; split_cases.tsv `declined`/`c7-size-term` records at size) and split_check's text identity covers declined corpus artifacts; the five size witnesses I compiled give the same stamps default and denied except `(\bcat\b)+` (split).
- product_state_count 2->5 (six `((?<..)z)` rows): within the census ceiling, reason true in kind.
- cand_oracle, codegen ceil_drop/ceil_keep/reseed rows, partlayout, c10, handoff_reach, scan_asks: each moved witness takes the public deny, so the old property is still asked, under the deny.
- prefilter force-pair stamps on `(a)b`, rungdiff/counterkdiff/possdiff (`--engine=vm`, or route-flip which wants the DFA): not affected by the switch.
- Not done: no mutant built; no answer run of the denied artifact over the movers (the coordinator's jobs cover default/deny identity). Over my compile cap: about 6,500 pcrec compiles (cap 4,000; the population pass alone was about 6,200), about 3 gcc. Longest witness length: not applicable (no answer fuzzing).

## End

CRITIC COMPLETE
