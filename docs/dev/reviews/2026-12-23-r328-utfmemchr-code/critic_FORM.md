# critic FORM, r328 utfmemchr

## Findings

### FORM-4 CONFIRMED, speed (a constant-time search becomes linear): `(?s).*`, `[\s\S]*` under -e byte
The start state stays on all 256 bytes and accepts. BASE writes no table for it (the uniform fold), so gcc removes the loop; the new stay skip reads `rx_forward_stay0[]` (256 ones) for every byte.
`rx_search`, text of n `x`, user instructions per search (perf stat -e instructions:u, 101 runs less 1, over 100; `gcc -O2 -w -DGEN=... drv.c`, FORM/meas.py, FORM/m1.txt, m2.txt):

| -O2 | n=64 | n=1000 | n=10000 |
|---|---|---|---|
| base (and subject without change 1) | 8 | 8 | 8 |
| subject | 207 | 3015 | 30015 |

-O3: 3 against 30012 at n=10000. -O1 (no loop removal): 30040 against 60036. Find-all at -O2: 121 against 30124. Object +192 bytes at -O2.
Cause: src/gen/emit_dfa.c:14992 admits an s0 whose stay set is all 256 bytes, where a skip has nothing to look for. Fix shape: a state that stays on every byte takes no stay table (or its skip is `pos = bound`). Effort small; tried in FORM/t4 (`pick_skip_states` skips an s0 with stay == 256): `rx_search` is back to 9 instructions at n=10000. BASE has the same waste in `rx_match` (30015 at n=10000, 11 with that line), where the anchored machine's s0 was always eligible; the search is new. No standing check sees it (codegen on the subject: rc 0, STATUS).

### FORM-1 CONFIRMED, speed (a slot taken from a state that needed it)
`pick_skip_states` has 4 slots and takes the lowest state index on a tie. With the start state eligible it takes a slot from a later state: `(?<=a)|b[^c]*c[^d]*d[^e]*e[^f]*f` (-e byte) loses `rx_forward_stay8` for `rx_forward_stay0`; `...[^g]*g` loses `stay6`. (FORM/ch1.py: plant S5283's tree, which is the subject without change 1, against the subject.) Cost, instructions per search, same method, text `bcde` then n `x` (time is spent in the last state):

| -O2 | n=64 | n=1000 | n=10000 |
|---|---|---|---|
| base | 615 | 7167 | 70167 |
| subject | 1733 | 26069 | 260069 |

3.7 times (-O1 3.1, -O3 3.7). On n `x` with no `b` the trade goes the other way (230062 to 80072). The tie is broken by index, not by need. src/gen/emit_dfa.c:14992, :5756. BASE: no.

### FORM-2 CONFIRMED, doc (caller-visible text made false)
`build/pcrec --list-axes`, axis `prefilter`, row 13 `none`: "always (fallback) -- also the reverse machine, and every case where the start state itself accepts (no skip is sound there)". After the change `(?s).*` -e byte carries exactly such a skip (`if (forward_state == 0) { while (... rx_forward_stay0 ...) }` at an accepting start state). match_api.md was reworded for this ("no candidate filter is sound"); its twin at src/gen/emit_dfa.c:12338 was not. One-line fix.

### FORM-3 CONFIRMED, doc/maintenance (comments that still give the gate node to the old predicate)
`pcrec_startgate_needed` no longer decides N_CSTART, but these still say so: src/core/internal.h:9177-9194 ("ONE derivation, read by the three consumers ... `pcrec_nfa_wrap_unanchored`'s gate node", "THE GATE IS NEEDED IFF THE PATTERN IS NULLABLE"), internal.h:9643-9644 (PCREC_WRAP_GATE_COMPILE "decided by the compile's own nullability (`pcrec_startgate_needed`)"), src/facts/widths.c:69 ("the [K50-NULLGATE] start gate need BARE nullability"), tests/mech/sabotages/S234 header line 27 and S236 header line 4 and SAB_DESC. Found by grep.

### FORM-5 CONFIRMED, speed (runs of 0 to 2 at the start state)
A failing skip costs a load, two compares and a branch per visit. Find-all, n=10000, -O2, change 1 alone (subject over the S5283 tree):

| pattern, text | before | after | ratio |
|---|---|---|---|
| `(?<=a)` byte, `xa..` | 370011 | 465001 | 1.26 |
| `(?<=a)` byte, `aa..` | 610011 | 730017 | 1.20 |
| `(?<=[a-z])(?=[A-Z])` utf8, `camelCaseWor..` | 215433 | 255442 | 1.19 (-O3 1.63, -O1 1.13) |
| `(?<=a)\|b` byte, `bb..` | 1370080 | 1530085 | 1.12 |
| `(?<=a)\|b` byte, `xxxb..` | 440085 | 435090 | 0.99 |
| `(?<=a)\|b` byte, `xxxxxxxxb..` | 267856 | 232317 | 0.87 |
| `(?<=a)\|b` byte, search, all `x` | 130041 | 70060 | 0.54 |

On `(?<=a)\|b` the break-even is a run of about 3. Object size +312 to +544 bytes each.

### FORM-6 CONFIRMED, speed (change 2, dense candidates; the same choice `byte` already makes)
Find-all, utf8, n=10000, -O2, base against subject: `$|a` on `aa..` 1400220 to 1810500 (1.29), `xa..` 1.11, `xxxa..` 1.03, 7 `x` then `a` 0.89, no `a` 70222 to 1217 (0.02). `(?:$|[^abc]){2,}` on `xa..` 150203 to 225217 (1.50), on all `x` 1.13, on all `a` 0.47. "Every mover is at least as fast" is false; the loss is the prefilter's known price on dense text, for a ruling, not a defect of the gate.

### FORM-7 CONFIRMED, doc + missed speed (facts_listing.md 4.1.2 p5c says `no`, the compiler says `yes`)
The text: `no` "on one whose every empty path crosses `$`/`\Z`, or a zero-width test that needs the next character to be a particular ASCII one or the end of the subject". Run with `--emit-facts -e utf8`:
- `(?s)(?!.)`, `(?![^a])|x`, `(?![^ab])|c`: each needs the end of the subject, or `a`/`b`, or that end; each lists `yes`. Under utf8 these are A_LOOK nodes (`kinds` says `lookaround`), answered true by the "every other arm" rule; under byte `(?![^a])` is an A_CTX node (`kinds none`) and the `iv[i].hi >= 0x80` line answers true.
- `(?:(?1)|a)(?(DEFINE)($))`: every empty path crosses `$`; lists `yes` (an A_CALL reads one bit). Here the K237 loss is still live: `RX_DFA_PREFILTER` is `memchr-bounded` under byte and `none` under utf8.
The first sentence ("`yes` where the pattern can match ...") is false the other way for `(?=ab)`, which lists `yes`; the third sentence covers it. Cheapest fix: say `yes` is an over-estimate and name the call.

### FORM-8 CONFIRMED, maintenance (the new fact is not forced at the E1 seal, and is not cross-checked)
facts.h says `nullable_before_high` is "E1 structural, forced at the seal" and facts.def gives it epoch 1. `pcrec_facts_seal_e1` (src/facts/facts.c, "every E1 fact is derived here") asks the five older facts and not this one. gdb, `break pcrec_nullable_before_high`, `$|a` -e utf8: its first and only derivation is from `pcrec_nfa_wrap_unanchored` through `pf_ask(pass=true)`, so it walks the LOWERED tree. `pf_check_e1` holds the other five to the lowered tree's answer and has no line for this one; run_facts_checks.sh section 7 has columns for `kinds`, `nullable`, `empty_admits` only. No pattern found where the two trees differ. Fix: one line in the seal, one comparison in `pf_check_e1`, one E1W column. Small.

### FORM-9 pins owed, abi not. CONFIRMED that the bytes move; SUSPECTED that the gate is red (it was not run)
No abi step: match_api.md 6p18 (D207) leaves `abi` alone for an optimization and asks for a re-pin of (B). The change carries none. The pin in run_recursion_identity.sh:1289 is 529874185; built from `git archive` (FORM/pin), with the gate's own flags (`--features all -p rx -fcomments`): of the 23 byte movers of the corpus, 23 equal the pin on BASE and 0 on the SUBJECT. Would confirm: `make` target of that script on the subject. Owed at landing.

### FORM-10 CONFIRMED by reading, general form (the same exclusion is still written narrower next door)
src/opt/scanedge.c:593 `if (s == d->s0 && !a) continue;` refuses a scan edge on a non-accepting s0 because "the candidate-start prefilter already owns that position". That is the premise change 1 found false: on a seeded machine (`(?<=a)|b`) s0 does not accept, a seed state does, and no prefilter is chosen. Change 1 mends the stay skip only. Whether an edge there would pay is not measured.
Also, `dir->prefilter_owns_start` is now redundant at its one reader (emit_dfa.c:14992): the reverse and anchored machines take the `none` row, whose `emit` is NULL. The field, its comment (:6507-6514) and the paragraph at :11066 can go; two spellings of one rule remain until then.

### FORM-11 CONFIRMED, test (clauses no check watches)
Plants, each a copied tree, built:
- the A_CTX high-member loop deleted from `nullable_walk`, and `ctx_holds_before_nonstart` answered false always (FORM/t2, both at once): over 2,609 corpus patterns with a lookaround, a boundary or a verb (-e utf8 --features all, 2,416 accepted) the exit code, C and stderr are the subject's on every one. UNDETECTED by any check over that corpus. Alone (FORM/t1) the first moves only the listed fact under byte (`(?=\xe9)`: `yes` to `no`), which no check reads. The loop has no artifact witness I could find: under utf8 a set with a non-ASCII member stayed A_LOOK in every probe but `--ucp` `\b`/`\B`, whose other cell answers yes already. Either name a witness or say in the comment that the arm is for the listing.
- the `N_EOL` line deleted and the A_CTX cell loop answering false (FORM/t5): `$`, `$|a`, `\B`, `\b`, `(?!a)` are refused with the K50-NULLGATE internal error. Loud: any corpus run sees it.
The exemption deleted from enc_hot_loop.py leaves the stamps of those two patterns compared, which is stricter. One thing it did is gone: `MEMCHR_LOST != MEMCHR_NAMED` also failed when `$|a` or `$|\n` left the corpus. They are now S5282's only two findings (suites/encoding-S5282.log) and nothing pins their presence.
Stale beside it: the "Measured 2026-12-23" figures in run_encoding_checks.sh give GATE_DATA 264 and GATE_FORM 69; the subject's log says 193 and 65 (floors 150 and 30).

## PROBED-AND-HELD
- Both changes, ordinary text. On an English-like text (131 rows: the corpus movers under byte and utf8 plus 10 patterns of mine, n=10000, find-all, -O2; the `(?s)` rows search) 43 rows are faster by over 2%, 9 slower, the rest equal. The slower: `(?m)\bx*$` byte 1.35, utf8 1.16; `(?<=[a-z])(?=[A-Z])` 1.15; `(?:$|[^abc]){2,}` 1.10; `(?m)$` 1.08; `(?s)(?<=:).*` utf8 1.07; `\w*(?<=\w\w)\b` 1.04 (FORM/m4.out). Match counts equal on base, S5283's tree and subject in every row of every table.
- Who else owns a start state: 50 patterns under 4 flag sets (byte, utf8, byte --engine=vm, byte --no-captures; FORM/p2.txt), subject against the S5283 tree: 14, 13, 0, 17 movers, all `RX_DFA_SCAN "unanchored"`. No cover, rev-end, handoff or VM-hybrid artifact moved, and no scan-edge head took a skip. Landmark walks, end windows and compound parts were not aimed at.
- S234 and S236 plants on `\B`, `\Bx?`, `\b`, `$|a`, `b|c`, `x*` (alphabet a, U+00E9; length 0 to 3): S234 answers (2,2) for (3,3) on `a` U+00E9, the cell run_startbnd_diff.sh:382 pins; S236 is refused with the internal error on every pattern but `$|a` and `b|c`. Both plants still model their text; both arms' witness (`\B`) reaches them. The arms themselves were not run.
- S5282 and S5283: red in the coordinator's logs for the reason their headers give (2 findings; 2 fail lines).
- Cost of the second walk and of `cstart_check_omission`, compiler instructions at n = 100, 200, 400 (nesting stops at the parser's cap, so 100 and 200), base to subject: `(?=x)|...` 20.4M to 16.7M, 29.6M to 22.8M, 48.1M to 34.8M; `$` repeated 0.98, 0.97, 0.96; `(?=a)` repeated 0.98, 0.98, 0.97; wide classes 1.01, 1.02, 1.02; calls 1.00, 1.00. Linear. Nesting adds a flat 15M: the pattern now selects the memchr row, and byte `$|a` costs the same 25.7M on base.
- The changed match_api.md row: `a*`, `.*`, `\bx*` list `RX_DFA_PREFILTER "none"` under byte and utf8.
- facts_listing 4.1.2 p5c examples: `$|a` searches with `memchr-bounded` under both encodings; `\z`, `(?m)$`, `(?=a)`, `$`, `\Z` list `no`; a non-nullable `a(?=b)` lists `no`.

## NOT VERIFIED
The mech arms, the identity gate and the facts suite were not run. Speed is instructions only, on one box, gcc -O1/-O2/-O3 as marked.

## End
CRITIC COMPLETE
