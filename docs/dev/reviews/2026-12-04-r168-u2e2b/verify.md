# verify: round u2e2b (r168) — verified INLINE by the coordinator (every item a quote claim, a one-call repro, or a two-lens independent repro)

## READY-4 (island + lookbehind after (f)) — HOLDS
`FEATS=all kit/run.sh nodeclinep .coord/v/isl '(?<=ab)\bc' 'ab c' 0 -e utf8 --ucp` -> pcrec `match 3 4`, pcre2 `nomatch`;
artifact `RX_ENGINE "dfa"`, `RX_DFA_SCAN "char-step"`. `kit/cc.sh mainp ... -e utf8 --ucp` (today) -> rc 1, the refusal
names "a lookaround hosted as a checker product (its emitter is not built) ... needs the VM engine". checkers.md 788-1068
mentions island only at :840 (pool) and :868 (identity).

## FIXIND-1 / READY-2 (product_check reverse simulator has no scan-edge arm) — HOLDS (one item; two independent repros)
fixind: u2kit/pcdump PC_RSE on `(?<=ab)\d{4,8}c` -> reverse 1/1 wrong; ready: own product_check copy + `pcrec_scanedge_dfa(rd)`
on the u1 tree -> 723/724, `(?<=ab{3})b*` reverse@from 5,969 of 31,613 wrong. Not re-run (two lenses, two builds agree).

## FIXIND-2 / READY-5 ((g)(2) unreachable after (g)(1)) — HOLDS (one item; two independent prototypes of (1), same 4 -> 0 `revend_dist`)

## FIXIND-3 (landmark decline two homes; R7's check wording) — HOLDS
`grep -rn pcrec_dfa_site_declines src` -> definition dfa.c:3823 + 8 callers: known.c:275, :296; emit_dfa.c:4977, :6987,
:10118, :10173, :11376, :13723 (as cited).

## FIXIND-4 vs READY census (CONTRADICTION, one item) — FIXIND-4 HOLDS; READY's "rd nprime 4 = the primed reverse column floor" REFUTED
`kit/pc.sh u1 '(?=(?:aa|a)b)a+b' ab` -> `facts primed 0000 resolves 1110 dist 0000 rows 1/4`; dfa.c:3755-3757
`pcrec_dfa_seed_rows(d) { return pcrec_dfa_primed(d) ? d->nprime : 1; }` and dfa.c:3852-3860 (primed = a non-constant
column): nprime 4 with a constant column gives seed_rows 1, so (a)'s applies-test (checkers.md:836) is false there.

## READY-3 (test-side readers of (f) and R7) — HOLDS
run_core_tests.sh:419 `LEVER_WHY="a lookaround hosted as a checker product"`; S3896: SAB_FILE select_engine.c, SAB_BEFORE
`    return ENGM_VM;   /* the DFA route, declined until U2e-2 */`, SAB_REACH_POP the run_core_tests `(?<=ab)c product` row;
start_readers_check.py:23 "named by EXACTLY ONE `pcrec_dfa_site_declines(` call", :184-192 literal PCREC_DSITE_* scan, floor 8.

## READY-7(3) (`pcrec_tbl_type` never answers `unsigned short`) — HOLDS
tblpool.c:32-41: `unsigned char` (0..255) / `short` / `int`.

## READY-8(2)(3) — HOLDS
run_lookaround_diff.sh:141 `[ "$NSUBJ" -eq 26 ] || die`; §4 (:37, :372-387) compares DEFAULT with `--engine=vm`, not libpcre2.

## IDCOST-2 — HOLDS
lmwalk.c:116 `st->erased = nfa->erased;`, :185 `return st->erased == 0;`.

## READY-1, READY-6, READY-9, IDCOST-1, IDCOST-3, FIXIND-5 — not re-run
Critic repros with own splicer plants (READY-1, -6) or exact E-4 re-derivation (READY-9; fixind's closure table also has
rep 10 vm / rep 1 dfa); IDCOST-1/-3 and FIXIND-5 are text claims checked by quoting (:976, :795/:1016, :16/:341).

VERIFY COMPLETE
