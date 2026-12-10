# CRITIC identity: u2c1 (r158)

## Findings

### IDENTITY-1 — CONFIRMED: the newly charged open-loop contexts move the auto route's engine choice (DFA -> VM) at DEFAULT flags
- Severity: design/doc (engine choice + a new stderr note; answers unchanged, the VM is correct). Effort: small (re-word the claim, or name the move as a deliberate budget re-pricing). Blast radius: any compile whose cumulative mandatory-machine charge lands within 3*(contexts+1) per build of PCREC_MAX_AUTO_DFA_ELEMS (30,000,000), or of PCREC_MAX_SUBSET_ELEMS (48,000,000) for `--engine=dfa`/optional machines; the corpus populations sit far below (coordinator sweep 0 DIFF).
- Where: src/ir/dfa.c `lctx_intern` -> `idtab_open`/`idtab_intern` -> `subset_charge(len + hdr)` (3 cells per context, plus 3 for the reserved empty context, per build that opens a loop); base charged contexts nothing. graph_form.md:329 heads the paragraph "U2c-1 (lane u2c1, still dark, byte-identical)" and says of the contexts "now charged too, 3 cells per context: no byte or decline moved on the lane's spot checks".
- Repro (single compiles, `-p rx --features all`, default flags, PCREC_DFA_BUILD_TRACE=1): pattern `(?:(?:a*b*)*c?){1825}d`.
  - BASE: search charged=19,996,527 + reverse 9,999,176 = 29,995,703 <= 30M; emits `#define RX_ENGINE "dfa"`, md5 0e2d02a8...
  - SUBJECT: search charged=20,023,905, then `site=reverse refused`, then `pcrec: note: auto route's DFA attempt exceeded the work budget (--max-auto-dfa-elems); falling back to the VM ...`; emits `#define RX_ENGINE "vm"`, `RX_ENGINE_SEL "collapsed-prefilter"`, md5 8c748fb3...
  - Growth: the delta is 15 cells per `(?:(?:a*b*)*c?)` copy per build (N=100: 60,702 -> 62,205; N=400: 962,802 -> 968,805; N=1820: 19,887,142 -> 19,914,445), and quadratic in plain nesting depth (`(?:`*n `a*` `)*`*n `b`: base 3 vs subject 51/141/279/465 at n=4/8/12/16).
- Expected under the claim: identical engine and bytes. The move is the price of INTERN-FAMILY's "every new tuple charged at its birth site" and is arguably correct; what is wrong is the "byte-identical" headline and "no decline moved" (true only of spot checks): the paragraph should name it as a deliberate budget re-pricing (the budget now counts context cells), with this boundary witness, rather than claim identity.

### IDENTITY-2 — CONFIRMED: the compile-cost claim holds on the heavy rows but NOT on loop-context-heavy families: +9% to +20% `instructions:u`, all in the generic `IdTab` serving `lctx`
- Severity: speed (compile time). Effort: small-medium (a fixed-width fast path for 2-int tuples in `idtab_slot`/`idtab_intern`, e.g. the base's packed 64-bit key hash and pair compare, keeping the one table). Blast radius: every DFA build whose closures open many loop contexts; corpus heavy rows unaffected.
- Where: src/ir/dfa.c `idtab_slot` (FNV over the cells + length check + per-cell compare loop) and `idtab_intern`, reached from `lctx_intern` on every context push; graph_form.md:329 "Measured `instructions:u` against c221eec49 on the heavy rows: every row within 0.5%".
- Repro: `perf stat -x, -e instructions:u taskset -c 7 <compiler> -p rx --features all -o OUT.c --pattern P`, 5 repeats per tree, medians (spread <= 0.01% every row):
  - `(?:(?:a*b*)*c?){30}d`: 75,586,370 -> 82,353,164 (+8.95%)
  - `(?:(?:a*b*)*c?){100}d`: 408,513,758 -> 484,887,406 (+18.70%)
  - `(?:(?:a*b*)*c?){300}d`: 3,251,448,830 -> 3,903,465,718 (+20.05%)
  - `(?:(?:(?:a*b*)*c*)*(?:(?:d*e*)*f*)*)*x`: +0.90%; `(?:(?:a|b*)*(?:c|d*)*(?:e|f*)*(?:g|h*)*)*x`: +0.95%
  - wall, one run each at N=1820: 7.74 s -> 9.39 s.
- Profile (`perf record -e instructions:u`, N=300): BASE `lctx_slot` 17.2% + `lctx_intern` 7.1% (~0.79 G instr); SUBJECT `idtab_slot` 30.5% + `idtab_intern` 11.0% + `lctx_intern` 4.0% (~1.78 G). The extra ~1 G is the generic tuple hash/compare replacing the packed (parent, loop) key; `memo_add` 13.9% vs base `pmemo_slot`+`pmemo_add` 20.8% is not the cause.
- Expected: the paragraph's 0.5% bound is stated on the heavy rows only; none of them opens loop contexts at volume, so the measurement cannot see INTERN-FAMILY's cost on the `lctx` user it re-homed. Either fix the fast path or state the measured family cost (and add a context-heavy row to `kit/heavy.txt`'s successor).

## PROBED-AND-HELD

- Compile budget: ~310 of 1,200 used (matrix: 14 rows x 2 trees x 5 reps = 140 perf + 5 x 2 x 5 = 50 perf + 2 profiles; ~100 single A/B compiles; 26 product_check one-pattern runs).
- Heavy-row cost claim HELD: 12 `kit/heavy.txt` rows (all run with `--features all` plus each row's flags; the two `(?:\w+\s){2[,3]}\w+` rows end in the emit-size refusal on both trees after the build), 5 repeats each, spread <= 0.09%: worst +0.49% `(?:\w+\s){2,3}\w+` (13,268,516,657 -> 13,333,340,101), `(?:\w+\s){2}\w+` +0.47%, the rest +0.00..+0.09%. Matches graph_form.md:329 exactly; the miss is the population (IDENTITY-2).
- Build-site caps HELD by reading + compiles: `build_limit` (dfamemo.c) = the base's `pcrec_build_site_cap` clamp for GOTO and the plain constants for TABLE/ANCHORED; `maxcells` is PCREC_MAX_TABLE_ENTRIES at every site (no override field, `NO_RAISE`), so `maxstates > maxcells / ncell` is the base arithmetic; the mark-prio direct call (compile.c:522) passes the same constant; the memo key's new `maxcells` is constant per compile. 9 A/B compiles under `--max-dfa-states-goto` unset/40000/99999999999 on `^(a|b)*a(a|b){13,14}`, `^[ab]*a[ab]{15}c` (incl. the emit-size refusal): identical bytes and diagnostics. State-cap refusals `(a|b)*a(a|b){14,15}` `--engine=dfa --no-captures` (">32000 states") and `^(?:a|b)*a(?:a|b){14}$` (">10000 states"): identical diagnostics. A 92-class pattern (`(?:!%|"3|...)*a[ab]{12}`, 6,301 interned) identical bytes and charges (the cell cap did not bind; held by reading).
- Subset thresholds: `pcrec_limit_value` returns the uint64 field or the built-in, cast to long long exactly as the base's ternary; field types uint64_t (pcrec.h:1509-1522). Only the CHARGE moved (IDENTITY-1).
- Product charges HELD by reading: payload id 0 / new payload charge 2*nobl+3 (len 1+2nobl, hdr 2) = base `pay_intern`; `gchk` hdr 0 = base `w`; product memos 4*cap at growth = base; walk memo uncharged in both.
- Build-kind rows HELD by reading: `notempty` ACC_ZERO_AFTER/ACC_NO_NEW = base `notempty_adm[false/true]`; `zero_after` column true only on ACC_ZERO_AFTER = base `m->adm == ACC_ZERO_AFTER`; `edge` = base `reverse && pr && upcoming`; `step_plain` = the base inline loop with g = 0.
- FORM W / edge HELD by reading: `seed_applies` dereferences `s->us`, and the seed list is selected only in `dfa_form_derive` (us non-NULL); every `UnanchStart` comes from `unanch_start`'s memset or a designated initializer, so `formw` is false outside `emit_rev_end`; nothing in `dfa_form_derive` reads `f->seed` after selection, so selecting `constant` = the base's post-hoc override; `dfa_edges[].takes` true only on `scan-edge`.
- Dark product HELD: 13 patterns (`a(?=b)`, `(?<=a)b`, `(?:a(?=bc)|ab)+c`, `(?<=ab|b)c*`, `\w+(?=\d)`, `(?:(?:a*b)*(?=c))*c`, `(?:a*(?=b))*b`, `(?<=a|bb)(?:a*b*)*c`, `(?:a(?!b))*`, `(?=(?:a|b)*c)\w+`, `(?<![ab]{3})c`, `(?:(?<=a)b|c)*d`, `x(?=a[ab]{6})`) over alphabet `abcx` via `kit/pc.sh base|subject`: whole output byte-identical, 13/13 (the 3 one-FAIL rows fail identically on both trees).
- Lookaround/nested A/B compiles (default and `--engine=dfa --no-captures`): `\w*[aeiou]\w{3}[a-f]\w{2}x(?=\d)`, `(?<=a[ab]{9,14})b`, `(?:(?:a*b*)*c?){3}(?=d)`, `(?:\w+\s){5,9}\w+`, `[a-z0-9]*a[a-z0-9_]{6}[aeiou]{3}`: identical bytes/diagnostics. Nested family `(?:(?:a*b*)*c?){N}d` identical bytes at N=100, 400, 1820 (only the trace's `charged=` moves); first byte move at N=1825 (IDENTITY-1). Witness pattern lengths: 7..~380 chars.

## End

CRITIC COMPLETE
