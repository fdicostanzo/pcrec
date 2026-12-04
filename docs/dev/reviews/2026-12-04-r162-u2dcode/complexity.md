# complexity findings — round u2dcode (r162)

## Findings

- started 2026-12-03 (complexity lens).

### COMPLEXITY-1 — CONFIRMED (dark): with k alternated lookbehinds the ELEMENT budget binds before the RESOLVE state cap, and the time to decline there is 4-14 s CPU / 220 MB, not 0.27 s / 30 MB
- Severity: speed + doc (dark today: only product_check builds a reverse product; it becomes compile time the day U2e emits the reverse product). Effort: doc S (restate §3.11's RESOLVE row with a k term and the CPU at the element budget); a cheaper form is the row's existing PLAN (counter range) or a charge that covers the per-class step (below). Blast: any pattern with several lookbehinds sharing a reach (alternated, as below) once U2e lights the reverse product.
- Where: src/ir/dfa.c worklist (~3446-3490: every RESOLVE state stepped on every class via `wm`=&rm) and `twin_of` (~2955); docs/design/checkers.md §3.11 RESOLVE row (line 526): "the state cap binds first, at n ~ 250 ... the element budgets only at n ~ 562 (auto) / ~ 657 (dfa)"; "n = 260 declines in 0.27 s CPU, 30 MB".
- Family: P_k(n) = `(?<=ab{n})b*|(?<=cb{n})b*|...` (k alternatives, lookbehind letters a,c,d,...). RESOLVE STATES do not depend on k (2,146 / 8,386 / 20,302 at n = 64/128/200, = the k = 1 counts), but each RESOLVE state carries k tentatives per dist, so the reverse build's CHARGE is ~k x the chain's: k = 16 charged 1,680,310 / 12,144,566 / 44,775,734 at n = 64/128/200 (x7.2 per doubling 64->128: the n^3 term), against 103,105 / 757,121 for k = 1. So the ELEMENT term binds first: k = 16, n = 250 refuses at site=reverse with "subset construction exceeds 48000000 state-set elements" (product_check runs VM-engine options, so K7's 48M; under `--engine=auto`'s 30M it binds near n ~ 175 for k = 16 by the measured cubic, computed not run). k = 8, n = 250 still builds (31,879 states) with 43,265,646 charged: k = 8 is the crossover.
- Measured (kit/pc.sh subject PAT abc, PCREC_DFA_BUILD_TRACE=1, /usr/bin/time; product_check wall incl. its other builds): k=16 n=200 builds in 4.89 s user / 204 MB; k=16 n=250 DECLINES in 4.20 s user / 214 MB; k=24 n=250 declines 5.08 s / 223 MB; k=8 n=250 builds 2.84 s / 195 MB. BASE (pre-U2d, ADMIT only) on k=16: n=200 0.66 s / 20 MB (202 states, 817,302 charged), n=250 0.70 s / 25 MB, builds.
- The CPU per charged element grows with the class count: the element budget caps time only up to a factor ncls. Adding an alternation of ~94 distinct single bytes (`|!|"|#|...|~`, file p16w200.txt in this dir) to k=16: n=200 builds in 15.43 s user / 218 MB (BASE same pattern 1.17 s / 26 MB, 203 states), n=250 DECLINES in 14.40 s user / 222 MB. ~36 classes: k=16 n=200 10.29 s; k=1 n=250 1.04 s (vs 0.32 s with 3 classes). So ~110 ns / charged element at 3 classes, ~230 at ~36, ~340 at ~95: each RESOLVE state's k*O(n) entries are stepped once PER CLASS, but charged once per state (intern), so the work is O(ncls x charged) and the budget leaves a factor of up to 256 uncapped.
- Expected: §3.11's row names the cap that binds first and the CPU at it for every RESOLVE family it claims to bound; it states one family (k = 1, 3 classes) and its "0.27 s" is ~50x below the k = 16 / wide-class decline. Under `--engine=auto` such a decline would cost seconds before falling back to the VM that today compiles the pattern in about a second (BASE product_check total 0.70-1.17 s), contradicting the row's "so never slower than today" in spirit (G1 is about the run, but compile time moves by ~10x).

## PROBED-AND-HELD

Bounds read from the code at SUBJECT (all in a user size; S = built states, E = total entries, ncls <= 256):
- `twin_of` (dfa.c ~2970-3000): one call per ADMIT state (worklist ~3451, guarded `m.edge && phase == ADMIT`; RESOLVE states get none, so no recursion), O(entries of that state) filter + view_edge + gchk_project + one intern; scratch growth charged (`subset_charge`) before regrow; the twin itself charged by intern. Total O(ADMIT entries): linear in work the build already charged. HELD.
- RESOLVE states: expanded by the same worklist under `rm` (NO_NEW); O(S_resolve x ncls x entries/state), the state count and entries charged by intern but the per-class factor NOT charged (COMPLEXITY-1).
- `dhash`/`intern`: one extra mix / compare per state: O(1). HELD.
- minimize.c: accept_partition's phase scan O(n) + one refine_by O(k); the SW label adds <= n transitions (mcap += nsw), nlabel + 1 (partition.c:179 allocates O(nlabel)); refine stays O(n·ncls + m log m). Rebuild remap O(1)/state. HELD.
- scanedge.c in_degrees / remap: O(1) per state. HELD.
- dfamemo.c `resolve_count` + build_trace's min count: O(n) each, only when the trace is on (`trace_on()` gates both; build_trace returns first). HELD.

Measured growth (kit/pc.sh subject PAT ALPHA, trace + /usr/bin/time; ~60 product_check runs, ~25 perf runs of 5 repeats):
- `(?<=ab{n})b*` n = 16/32/64/128/250: interned 172/596/2,212/8,516/31,879 (ratio per doubling 3.5/3.7/3.9 -> 4, quadratic), RESOLVE 154/562/2,146/8,386/31,627, charged 4,529/16,737/103,105/757,121/5,406,419 (3.7/6.2/7.3 -> 8, cubic), minimized = interned. CAP BOUNDARY checked: n = 250 builds 31,879 in 0.32 s user / 37 MB; n = 251 refuses at site=reverse, 0.28 s / 31 MB; n = 260 refuses 0.27 s / 31 MB. Matches §3.11 exactly. HELD.
- `(?<=a[^a]{n})[^a]*` (wide class BODY, 2 classes): identical counts to the chain at every n (class width does not enter); n = 250 0.27 s. HELD.
- `(?<!ab{n})b*` (negative): 205/661/2,341/8,773 at 16/32/64/128 (ratio ~3.5-3.75), refuses at n = 250 (0.36 s / 31 MB) and 251: binds a little BELOW the positive chain's 251 (not stated in §3.11, which names the positive family only; state cap binds first, cheap). HELD (note).
- `(?<=ab{n}|cb{n/2})b*` (alternation of reaches): 174/598/2,214/8,518/31,881 at 16..250, same curve, n = 250 0.37 s. HELD.
- `(?<=ab{n})b*|(?<=cb{n})b*` (two lookbehinds): states = the chain's, charged x2 (208,252 at 64; 1,516,284 at 128). The k-scaling of this is COMPLEXITY-1.
- `(?<=(?s).{n})b*`: 4,289/16,769 at 64/128 (RESOLVE = half), refuses at 250 at the state cap in 0.29 s / 25 MB. HELD.
- Exponential families: `(?<=[ab]{n})(?:a|bb)*` 47/408/2,929/20,255 at n = 4/8/12/16 (x7.2 per +4), RESOLVE ~46% of it, refuses at 20 in 0.08 s (state cap first, cheap); `(?<=a[ab]{n})(?:a|bb)*` RESOLVE = ADMIT (2,190 + 2,190 at 12; BASE's reverse was 2,190), the forward checker refuses first at 16. The exponential term is ADMIT's (pre-existing); U2d at most doubles it. HELD.
- `(?<=ab{n})b*\b`, `(?i)(?<=ab{n})b*`: same counts as the chain (+2 states), n = 250 0.48 s. HELD.
- UTF-8: product_check cannot reach a UTF-8 checker build (`(*UTF)` -> "requires --encoding=utf8"; product_check passes no encoding), so the utf8 RESOLVE growth is UNMEASURED by this lens (not a finding: the CLI does not build product machines at SUBJECT).

Cost added to EVERY build (perf stat -e instructions:u, taskset -c 7, -r 5, under nice + watchdog; CLI `-p rx --features all`; outputs identical but for the #include name): `(?:(?:a|b)*c)*d` 38,658,745 -> 38,660,738 (+0.005%); `\b(?:a|bc)+\b` 28,887,977 -> 28,891,287 (+0.011%); `(?<=ab)c` 36,910,234 -> 36,911,222 (+0.003%); `(?:a|b)*a(?:a|b){11}` (6,144-state search DFA + 4,096 match-here) 685,031,909 -> 685,958,320 (+0.135%); `(?:a|b|c)*a(?:a|b|c){8}` 154,474,095 -> 154,577,280 (+0.067%); `(?<=foo)bar(?=baz)|(?<!x)y+` 31,532,868 -> 31,543,510 (+0.034%). All within 1% (largest +0.14%, on the biggest machine: the per-state twin test + DState growth + minimize's O(n) phase scan). HELD.

Witness lengths: this lens checks build counts and CPU, not answers; product_check's own subject checks ran (many "no positive subject" NOTEs at large n, so no answer claim is made here at n >= 64).

## End
CRITIC COMPLETE
