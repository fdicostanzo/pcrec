# COST findings (r286, k195fix2-code)

## Read
tuning.md 2.35, limits.md 3.1, match_api diff; emit_vm.c vm_emit, vm_plan_reseed, vm_emit_pass_starts, vm_emit_search_body.

## Findings

### COST-1 CONFIRMED, speed (Growth and Price broken, up to x23 measured; spec 2.35 para 2a false, see COST-3)
A greedy scan with a large minimum, `[^q]{k,}` , charges nothing when it stops short of its minimum: the reach test fails before the frame is pushed, so up to k-1 bytes are read for 0 steps and 0 work. Not a cut, so `Vm.uncounted` does not see it, and the starts look CHEAP (3 steps each), so the allowance grows x4 on them. The "one uncounted scan per run" comment is wrong: it is one per START.
Pattern `(?>j|jk)=[^w]*w|x[^q]{k,}z`; text: 'x' filler with a 'q' every k-9 bytes, 18 `jk=` marks at each of G places (0, n/20, n/6), 'w' last. n = 64K, 128K, 256K. BASE linear everywhere, answers agree (no match).
| k | G | BASE | SUBJECT | ratio | REVIEWED ratio |
|---|---|---|---|---|---|
| 1000 | 1 | 38.1M 76.3M 152.6M | 44.5M 89.1M 178.2M | 1.17 1.17 1.17 | 1.00 |
| 1000 | 3 | 105.5M 211.1M 422.2M | 135.0M 268.9M 539.3M | 1.28 1.27 1.28 | 1.57 |
| 4000 | 1 | 38.1M 76.3M 152.6M | 80.3M 148.1M 253.6M | 2.11 1.94 1.66 | 1.00 |
| 4000 | 3 | 105.5M 211.0M 422.1M | 242.6M 474.4M 912.8M | 2.30 2.25 2.16 | 5.0 |
| 30000 | 1 | 38.1M 76.3M 152.6M | 399.2M 786.5M 1523M | 10.5 10.3 10.0 | 1.00 |
| 30000 | 3 | 104.7M 210.5M 421.5M | 1673M 2813M 3485M | 16.0 13.4 8.3 | 39 |
Repro: `python3 -I R/COST/mk2.py R/COST/s.bin 65536 1 18 29990 x; python3 -I R/kit/kit.py COST cost '(?>j|jk)=[^w]*w|x[^q]{30000,}z' --subjfile R/COST/s.bin --n 65536 --trees base,subject,reviewed`
Expected: at most x1.10. Site: src/gen/emit_vm.c `vm_cursor_rep` greedy arm (`v->ngiveback++`, then `vm_span_reach`); the lazy arm's rmin prefix (`vm_emit_span_scan(.., rmin)` then `vm_span_reach`) is the same shape. Fix, small: charge the failed reach (cursor - entry) on the pass meter, or treat a greedy/lazy scan whose rmin exceeds a small constant as uncounted. Charging the caller's work budget is ruled out.

**COST-1, Growth line broken too** (a regression against REVIEWED): BASE is linear and SUBJECT is near quadratic for as long as the text is shorter than the pattern's minimum. `kit.py COST cost '(?>j|jk)=[^w]*w|x[^q]{60000,}z' --trees base,subject,reviewed --prefix "$(printf 'jk=%.0s' $(seq 18))" --unit x --suffix qw --n 7168,14336,28672,57344`
BASE 4.19M 8.36M 16.7M 33.4M (growth 2.00 2.00 2.00); SUBJECT 13.6M 46.3M 169.0M 643.9M (3.40 3.65 3.81; ratio 3.2 5.5 10.1 19.3); REVIEWED 4.19M..33.4M, ratio 1.000. Answers agree. Controls on the same text: `[^q]{60000}` (possessive, charged) 1.026, `[^q]*z` (gives back, charged) 1.059.

### COST-2 CONFIRMED, speed: same defect at a second site, the counter rung's mandatory phase (utf8)
Same text, `-e utf8`, a plain exact count: `(?>j|jk)=[^w]*w|x[^q]{4000}z` (G=1): BASE 8.49M at 16K, 34.0M at 64K; SUBJECT 21.5M, 80.9M: x2.53, x2.38. At k=1000: 1.33, 1.20; at k=200: 1.04. The mandatory copies push no frame and charge nothing (`vm_counter_phase`, comment "WHY NO PUSH ANYWHERE IN IT"); only the final fail is one step. In byte mode the same count is a possessive scan, charged, and held (1.002). The lazy arm of COST-1 is confirmed too: `x[^q]{1000,}?z` and `x[^q]{1000,2000}z` 1.21 at 64K.
So the class is "forward progress charged nowhere when the attempt fails before anything is given back", not only greedy scans: a fix at the cursor rung alone leaves this one.
Site: src/gen/emit_vm.c:6269 `vm_counter_phase`, mandatory part. Severity speed; effort small to medium with COST-1; blast radius: bounded hybrids holding a repeat with a large minimum.

**A second prefilter shape is worse still:** `(?>j|jk)=[^w]*|x[^q]{30000,}z`, same prefix/unit/suffix, n = 7168 14336 28672: BASE 1.74M 3.46M 6.90M (1.99 1.99), SUBJECT 11.1M 41.4M 159.2M (3.71 3.85), ratio 6.4 12.0 23.1. (Row `clamped`; no `adaptive` witness of COST-1 was built.)

### COST-3 CONFIRMED, doc: sentences COST-1/2 falsify
- tuning.md [2.35¶2a] "the cost of the attempts is a small share of what the search has read already, whatever the subject: a search that was linear stays linear".
- tuning.md [2.35¶2b](2) names cuts as the only reason a scan goes uncounted.
- limits.md [3.1¶3] stays true as written ("in units"), but its units leave out the reads of COST-1/2, so it reads as a cost bound it is not.
- emit_vm.c, comment on `vm_emit_pass_starts`: "whatever the text, a search costs at most that share more" and "one uncounted scan can still overrun an allowance once per run" (it is once per start).
Effort: one line each, after the fix decides the rule.

### COST-4 CONFIRMED, speed/doc, minor: the gain falls off a cliff at 8 units a start, and REVIEWED did not have it
`(?>a|ab)*[ab]{0,m}c`, unit `ab`, suffix `c`, n = 8K 16K 32K 64K, SUBJECT/BASE: m=4 0.051 0.026 0.013 0.006 (growth 2.0); m=8 0.832 0.716 0.561 0.396 (growth 3.42 3.12 2.82); m=16 0.831 0.713 0.556 0.392; m=60 0.953 0.905 0.820 0.695. At m=8, 16K: BASE 884M, SUBJECT 633M, REVIEWED 13.4M, `-fno-prefilter` 6.0M. Constant-cost starts of about a dozen steps are still near quadratic. No criterion line is broken (it is not a listed repro and nothing gets dearer), and [2.35¶2b](3) covers it in words ("dear"), but no text says that dear begins at 8 steps a start. Fix: state the number, or judge "pays" against what a re-ask reads rather than a constant (`VM_PASS_FAIR`).

### Sub-part (a), the meter
| forward work | charged? | exempt by `uncounted`? | verdict |
|---|---|---|---|
| greedy span scan that meets rmin (:5315) | as it gives back | yes, if a cut follows in the same repeat/atomic/look | held |
| greedy span scan short of rmin (:5315, :5326) | NO | no | COST-1 |
| lazy rmin prefix (:5345, :5346) | NO | no | COST-1 (measured) |
| counter rung mandatory copies (:6269) | NO | no | COST-2 |
| possessive span scan (:5184) | work, before the rmin test | n/a | held, 1.026 |
| revdet scan and extension (:6046, :6194) | work, at least the iteration's own frame | n/a | charged (read, and artifact read) |
| frame-pushing star (utf8 classes) | on pop or at the cut, and frames are capped by the pass arrays | n/a | held, 1.000 |
| backreference compare (:9173, :9227) | work = bytes compared | n/a | charged; the backreference pattern tried had no prefilter |
| lookbehind back-steps (:7317 to :7478) | work | n/a | read only |
| literal run | one compare, constant length | n/a | constant |
| linked calls | exempt with a give-back scan and a cut | yes | read only |
| callouts | one step a fire | n/a | read only |

## PROBED-AND-HELD

Pool: about 95 cost cells, n 4,096 to 262,144, all but the ones marked past 16 lengths read; both encodings; answers agreed on every cell, and with libpcre2 on the one COST-1 cell asked. 306 compiles.
- One fully counted scan overrun per run (`(?>j|jk)=[^w]*w|x[^q]*z`, 18 far-reading starts, then x's): 1.059 at 7K, 14K, 28K. Two scans in one attempt (`x[^q]*[^c]*z`): 1.024. Not above 1.10.
- Allowance grown on cheap starts, then dear ones (three mark groups, cheap filler to 0.7n, 56 to 60 marks, dear tail; n+1 bytes so the allowance can reach 4 lengths): 0.78 to 0.82 clamped, 0.86 to 0.88 with the line-start walk `(?m)^`.
- 20, 40, 80 far-reading starts spread evenly in a filler the prefilter skips by memchr: 1.000, 1.007, 0.949. The prefilter's own read of an accepted match costs about 14 instructions a byte (walk plus reverse pass), so the share stays small.
- Many-branch starts (5 or 6 branches, 8 classes each): 0.998 to 1.009; `(?m)^` with cheap lines: 0.64 to 0.90.
- Still-quadratic with dear starts (`(?>a|ab)*[ab]*d|(?>a|ab)*c`): 1.002 at 8K, 16K, 32K. Storage-stopped starts: 1.020 to 1.040 (`(?>x(?:ab|[^qa])*z|x)c`, a give-up in both).
- Repaired: `(?>a|ab)*c` with 2, 9 and 15 branches, and `-e utf8`: 0.026 or better of BASE at 16K, growth 2.0.
- Exempt shapes keep BASE's cost: `(?>x[^q]*z|x)c`, `x(?>[^q]{1,}z)k`: 1.000.
- Loop bounds read from the code: `pass_starts` runs at most allowance/2 starts, allowance under 4 lengths, and a run comes after at least 16 lengths of reads, so runs are at most reads/16n; the bound fails only through what a start reads uncharged.
- NOT probed: the subject-end walk's cost, `adaptive-dense`, subjects under 4 KB, callouts and linked calls by measurement. `\X` is refused by the compiler.


## End
CRITIC COMPLETE
