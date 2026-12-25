# pairland: PAIR's two repairs

## Summary

1. **Both repairs of D221 addendum 3 are built** on main c797a6932, each behind its own switch. After a hit the text is tested before the byte in front (`--memfn=no-text-first`); what to search for is chosen by its cost in processor cycles (`--memfn=no-pair-price`). With both denied, the C is main's.
2. **The landing waits for the owner's answer to `text-first`.** The test order PAIR changed was one pattern's. The rule that restores it moves 28 byte patterns, and for 27 of them the new order is not main's either (table 1). R-2: built for every caller, behind the switch; main recommends that.
3. **The price does what pairwhy's model said** (table 2). With the text's own shares it keeps no slower choice and loses no faster one. With the built-in table it helps little.
4. **For main to rule: corpus patterns above x1.65 that no addendum names** (table 3). They are of the accepted kind: the byte now searched is commoner in that text than the table says, 4 times or more in each worst cell. Two of them, `a[*/]b` and `(?i)x/1234`, are new with the cycle price, and only under a trial table that does not ship.
5. **The timing is prepared and not run.** By the counts its rule says "8 GO".

## Table 1: the test order, 1 of 28

`(?:(?<=b)|(?<=x))cd` is the one byte pattern whose order PAIR itself had changed; it has main's C again under `-e byte`. The rule stands in one place (`wf_test_to`, memfn/src/window_test.c): the window search tested its positions in the pattern's order, which was already main's order for every window search. PAIR only sent this pattern there. Putting the old order back "for every caller" therefore gives 27 others a new one: `order_byte.txt`.

| the rule against the pattern's order, seven texts, 51 patterns | instructions | cycles |
|---|---:|---:|
| mean | x0.91 | x0.95 |
| worst | x1.03 | about x1.16 |

The cycle losses that stayed on three re-reads with a null (`order_reread.txt`): `(?<!x)ab(?<!xb)` on key-value lines x1.12 to 1.15, `[ab]foo|[cd]foo` on a log x1.12 to 1.16, `.{3}cat` x1.09 to 1.16 and `(?<=a)(?<=a)bc` x1.08 to 1.12 on a web log. `[ab]/user` on a web log read x1.04, x1.18 and x1.09. In each the processor guesses wrong more often. On crafted text that is only the refused text: at most x1.04.

## Table 2: the price, by the real compiler

pairwhy's 261 timed cells (97 slower, 131 faster under PAIR; mean x0.938). "Third" is a position neither side had chosen. `realprice.txt`.

| price, shares from | of the 97 slower: old / PAIR's / third | of the 131 faster: old / PAIR's / third | mean | model said |
|---|---|---|---:|---:|
| cycles, the text | 34 / 0 / 63 | 0 / 29 / 102 | x0.436 | x0.765 |
| a pair counts double, the text | 22 / 11 / 64 | 1 / 42 / 88 | x0.449 | x0.800 |
| cycles, the built-in tables | 56 / 41 / 0 | 57 / 74 / 0 | x0.935 | x0.935 |

- **Why the first rows beat the model:** the model could choose between the timing's two positions only. The compiler ranks every position, and with the text's own shares it finds a third in 165 of the 228 cells. Every third choice was counted; the worst is x0.94 of the old one.
- **95 of 97 expected, 97 found:** the two the model kept (`tr-phrase-4` and `(?:(?<=b)|(?<=x))cd`) now have the old or a third position. **2 of 131 expected lost, 0 found:** the model took the old byte for `(?:ab\b|ad\b)` and `ab|abc|ad` on C source; the compiler keeps PAIR's. The built-in table turns 56, not 55: the model misread that table in a few cells, as pairwhy said.
- **"Searches" is not always 1.** It is the passes over the text: 0.041 cycles a byte for one byte, 0.082 for a pair, 1.1 for the table walk of three or more. A very rare pair can thus lose to a rare single byte. What starting a search costs is not in the price, nor is a search that ends at its first hit.

## Table 3: above x1.65 against main, on seven texts

46 patterns move, x0.84 in cycles on average (`movers_counted.tsv`, counters, not a timing). The worst cell of each pattern above x1.65:

| pattern | worst | rates | named in D221? |
|---|---|---|---|
| `(?:x(?<=ax)\|y)cd` | x6.82 log (shipped table: x5.53, backtracking engine x6.37) | both | no |
| `a[*/]b` | x5.32 key-value lines | trial table only | no; new with this price |
| `(?i)ab(?-i:c)` | x4.37 log | trial table | the pattern yes, this text no |
| `(a(?i)b)c` | x4.29 log | trial table | no; the same three bytes |
| `(?i)x/1234` | x4.19 log | trial table only | no; new with this price |
| `(?:(?<=xw)a\|(?<=yw)b)cd` | x3.50 key-value lines | both, backtracking engine | no |
| `a[\18]b` | x3.01 English, x2.79 C source | both | yes, on C source |

Nothing was tuned around them. The trial table is `u8flat`, pairprice's. Against PAIR's own branch, 43 patterns move, x1.11: mostly PAIR's pairs given back to main's choice, worst `a[*/]b` x5.92.

## Decisions
- **One formula, one home:** `mf_search_cost` in memfn/src/kit_pos.c holds the numbers and where they were measured. Five kit choices ask it through `kit_find_cost` (kit_pos.c 1, window_cands.c 1, presence.c 3) and pcrec's estimate through `pcrec_find_pos_cost`; pcrec holds no number. The abi stays 118 (R-1).
- **G2's window reference** states the price from the document, not from the kit. Its seven site hashes are those pinned on 2026-12-22, compared line by line with 77a87a7dd.
- **The timing:** `scripts/boxqueue add docs/dev/lanes/pairland_evidence/again_job.sh`, in a window cleared with the owner. The rule, with the accepted cells of addenda 2 and 3, is in `again.py`'s head, committed before any run. Its line 5 sends an order cell above x1.05 to the owner; strike it if he accepts `text-first`.

## Checks run
The box lost power at 12:23. The compiler was rebuilt from nothing afterwards; it is byte for byte the one the tables used (sha256 e91cf9f9352a9923).
- **Green after the rebuild:** test-codegen, test-core, test-corpus, test-memfn-rows, -d3floor, -d27region, -d27frame, G2's presence family with its pre-check contexts (9,093,960 checks) and its window family (30,218), test-doc-lint, -spec-history, -plan-lint, -claudemd-size.
- **Green before it, logs whole, C unchanged since:** `make strict`, test-memfn-finder, -reach, -manifest, -arch, -forms, -targets, -link, -stamps, -guarded, -rank, -arms, -deleg, test-registry, -startset, -rxtsource, -prechecks, -cand-oracle, -prefilter-collapse, -encoding-checks, -findings, -cloud-population, -ci-shards, -spec, -cli. test-memfn-g2n is a skip here: it needs arm64.
- **emit_sweep against main c797a6932:** 46 rows move by default and 6 on the backtracking engine, 0 listings, 0 messages, 6 fact lists; `--list-axes` changes one sentence. In the 37 programs behind them no stamp name comes or goes and no comment changes; the values that move are `REQ_RUN`, `REQ_BYTE` and `MEMFN_LIBC`, so R-1's condition holds. It ends rc=1 because C moves, as meant. With both switches denied: 0 patterns differ from main (byte, backtracking engine, utf8).
- **Plants S5389 to S5392: each DETECTED,** and the ten re-aimed older rows too.
- **RED, not this branch's: test-memfn-simdfloor.** All its floors pass; its self-test of a crashing compiler fails five lines, on main's tree alike. It was green here at 11:32, before the reboot. My reading: the system's crash reporter (apport) holds each crashed process for 1.1 s now, and the self-test allows 2 s with several crashing at once.

## State at handoff
- Branch `lane/pairfix`, main c797a6932 merged; main has moved since. Last ruling applied: R-2. The landing waits for `text-first`, main's answer to table 3, a code round and the cloud suite.
- **OWED, `make test-memfn-g2`:** the whole of it did not run. My memory limit of 8 GB stopped it: it starts one sanitized build per processor. Its parts before that point and the two families above are green. Command: `G2_JOBS=4 make -C worktrees/pairfix test-memfn-g2`, about 20 minutes or more.
- **OWED, `make -C worktrees/pairfix test-recursion-identity`** (over 17 minutes). The run before the power cut was RED twice: 31 patterns by default and 5 on the backtracking engine differ from its pinned older compiler. All 36 are movers of the sweep above, so I moved the pin (`FILEPIN`) to this lane's last source commit, abcb183b9. The gate has not run with the new pin. Main re-pins to the merge. **OWED: the timing,** by main, in a cleared window.
- `docs/summary/search_kit.md` is brought up to date; the drift of `checkers_lookaround.md` is main's.
