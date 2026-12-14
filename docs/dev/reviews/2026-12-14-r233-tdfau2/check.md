# CRITIC CHECK -- tdfau2 (r233)

## Findings

### CHECK-1  The retry writers' fill (GUARD_FILL shape) is bound by NO row and NO suite: plant V1 is answer-wrong and uncaught
CONFIRMED. Plant V1 (`case PCREC_SUCC_GUARD_FILL:` loses `emit_dead_group_fill`) moves bytes on every dead-group artifact with a retry
(`(x){0}(?:|a)`, `(x){0}a*`, `(?(DEFINE)(?<x>a))b*`, `(a){0}b*`, and the utf8 `(*UCP)(x){0}\b(?:|\w+)`: 5/5 cmp.sh DIFFER, the 5-line
fill dropped from `rx__retry`) and the ANSWER moves: own driver (scratch check/v1drv/drv.c: `rx_next_n(k=4)` and `rx_next` into a
0x11-sentinel buffer), `(x){0}(?:|a)` on "aa": subject `[0,0 -1,-1] [0,1 -1,-1] [1,1 -1,-1] [1,2 -1,-1]`, plant:V1
`[0,0 -1,-1] [0,1 1229782938247303441,...] [1,1 -1,-1] [1,2 1229782938247303441,...]` -- every retry success returns caps[1]
UNWRITTEN (match_api.md 3.3 "all NCAPS pairs written on success" broken; same on the utf8 UCP witness over "ab cd").
Nothing sees it: run_nomatch_caps.sh drives only `_search`/`_search_in`/`_match_caps`/`_match_caps_in`, never `_next`, so its 13
dead-group witnesses never enter `__retry`; tests/findall/cells.tsv (1398 cells, the only `_next` differential with groups compared)
holds NO `{0}`/DEFINE pattern, so no DFA NCAPS>=2 retry cell exists; `mg` (rxt 1.7.1) is a count; no sabotage row's
SAB_FILE/anchor plants either retry writer's fill (anchor maps: S3031 plants only `return -1`). Not a regression: at BASE the two
hand-written `emit_dead_group_fill(cx, c, "    ")` calls in `emit_island_retry`/`pcrec_emit_dfa_retry` were equally unbound
(S788 at BASE planted `emit_search_success` only). But RF-3 consolidated those two sites into ONE switch arm, so one row now
binds both, and the design's binding list (fixcap 9 U2) claims the success writers are bound.
Fix shape: a dead-group retry cell in tests/findall/cells.tsv (byte `(x){0}(?:|a)` over "aa"; utf8 `(*UCP)(x){0}\b(?:|\w+)`), whose
N2+/fresh-slot arms compare group 1 against libpcre2 (I reuses one buffer, so the previous search's -1 masks the omission there:
only `_next_n` k>=2 or a re-sentineled `_next` sees it), plus a row `GUARD_FILL fill omitted` (V1's text) with that reach.
Severity: answer (latent: a future edit to the GUARD_FILL arm ships caps garbage on find-all retries). Effort: S (two cells + a row).
Blast radius: every DFA dead-group artifact with an empty-capable root, find-all only. Site: src/gen/emit_dfa.c:1978-1980
(GUARD_FILL arm), callers :16301, :16815.

### CHECK-2  "No site can write group 0 without the fill" is unenforced: no lint/census/grep gate fails on a hand-written bypass (S1135's shape), and only a RUN at a site some witness reaches would see one
CONFIRMED (by search). The design (fixcap 9 U2 binding list: "S1135's AFTER is the no-fill write RF-3 makes impossible") and the
subject's own comment (src/gen/emit_dfa.c:1964-1965 "no site can write group 0 without the fill") claim a structural guarantee;
S1135's plant (a hand `pcrec_sb_printf` of `capture_spans[0][0] = ...; return 1;` replacing emit_cover's
`emit_search_success` call) still applies at SUBJECT and is caught ONLY by kitproof's run on the cover witness. Searched
tests/ and scripts/ (excluding the denylist) for any reader of `pcrec_emit_dfa_success`/`emit_search_success`/
`emit_dead_group_fill` or of a `[0][0] = (ptrdiff_t)` spelling in src/: the only hits are comments (run_nomatch_caps.sh:105,
run_anchored_match.sh:36/270, run_dfa_stamps.sh:259) and EMITTED-text greps (run_dfa_stamps.sh:261/314/318,
run_premul_table.sh:309) that a bypass emitting the same group-0 bytes satisfies. So a bypass at a NEW success site (a new RECOVER
action, a new walk) is caught only if run_nomatch_caps.sh's hand-listed 13 witnesses happen to reach it (its form list is fixed at 8;
a new form gets no witness by construction) -- the K35 "population nobody counts" shape.
RF-3 is what makes the gate cheap: hand group-0 spellings went from 5 at BASE (emit_dfa.c 4, emit_comb.c 1) to 0 outside the
writer at SUBJECT (grep `\[0\]\[[01]\] = ` over src/gen/emit_dfa.c, emit_comb.c, emit_compound.c: only emit_dfa.c:1955-1956 and
1973-1974, both inside the writer). A one-line census -- that spelling occurs in src/gen/ DFA emitters only inside
`emit_group0_lines`/`pcrec_emit_dfa_success` -- is green today and red on S1135's AFTER (it spells
`capture_spans[0][0] = (ptrdiff_t)scan_position;`); S1135 would then be DETECTED by a static arm as well as kitproof. Not a
regression (BASE had no gate either), but the subject states the guarantee as a fact. Severity: design/maintenance (the
claim's comment, or the gate). Effort: S. Blast radius: any future DFA success site. Site: src/gen/emit_dfa.c:1959-1966.

### CHECK-3  (pre-existing) S221's SAB_REACH reads text the retry writer also emits, so it stays green on an artifact with no pinned site
CONFIRMED. S221's reach greps `capture_spans\[0\]\[0\] = (ptrdiff_t)search_from;` in `a*` (--no-captures). `a*` emits BOTH the
pinned search's success (GUARD_EACH: `if (capture_spans) { capture_spans[0][0] = (ptrdiff_t)search_from; ...`) and `rx__retry`'s
(GUARD_FILL: `    capture_spans[0][0] = (ptrdiff_t)search_from;`). Witness: `pc.sh subject -- --features all -p rx --no-captures
-fno-start-pinned -o np.c --pattern 'a*'` gives `RX_DFA_START "reverse-pass"` (no pinned site) yet the reach grep matches line
352 (the retry) and prints REACH-PINNED-WRITES-SEARCH-FROM. Identical at BASE (same line 352), so not a regression -- but RF-3
now names the two spellings as the writer's guard shapes, which makes the discriminating grep obvious: require the GUARD_EACH
spelling `if (capture_spans) { capture_spans[0][0] = (ptrdiff_t)search_from;`, or add `grep -q '^#define RX_DFA_START "pinned"'`
as S788's reach does. (run_dfa_stamps.sh:314 already excludes the retry with `!in_retry` for this reason.) Severity: maintenance
(a reach control sharing a source with a sibling site; learnings 3). Effort: XS. Site:
tests/mech/sabotages/S221_pinned_start_written_as_zero.sh SAB_REACH.

### CHECK-4  (nit) S510's re-anchored plant now also lands in the anchored `_match_caps` delegate, where `subject` is out of scope: every such artifact stops compiling
CONFIRMED. The plant inserts `(void)memchr(subject, 0, 0);` into emit_dead_group_fill's format, which at SUBJECT also serves the
ALWAYS-gated anchored delegate. `TREES="subject plant:S510" cmp.sh .. 'ab'` (NCAPS 1) DIFFERs at the delegate's loop, and the
planted rx.c fails `gcc -c`: "rx__match_caps: 'subject' undeclared". At BASE the plant reached only search-body fills (where
`subject` is a parameter) and compiled. The row's verdict is unaffected (memfnmanifest is static, reads src/ only, and still
sees an unlisted `memchr(` in emit_dead_group_fill), and its REACH (manifest lacks the function name) still holds; but the plant no
longer models only its SAB_DESC's class ("a search site spelled outside the manifest", which "moves no answer and no artifact
byte") -- it is now also a compile break on nearly every DFA artifact. Fix: plant under `guarded` only (as S190 now does), or note
it in the row comment. Severity: maintenance/nit. Effort: XS. Site: tests/mech/sabotages/S510_c17_unlisted_form.sh SAB_AFTER.

## PROBED-AND-HELD
- S788 (re-anchored): plant is a SUPERSET of BASE's (BASE stripped only `emit_search_success`'s fill: search body + cover; SUBJECT's
  GUARD_EACH arm also strips the attempt loop's, whose BASE hand fill no row planted). 4 cmp pairs subject vs plant:S788, all
  SILENT-free DIFFER (fill dropped): landing `(a){0}\w+` (the row's REACH witness), attempt `^(?(DEFINE)(?<x>a))b(?&x)` and
  `\G(a){0}b`, cover `(a){0}(b){0}c|d`. The REACH witness reaches only the search-body leg, but the plant is one line, and
  nomatchcaps' own reach-asserted W population covers the attempt/cover/landing/pinned/reverse/rev-end forms on the auto route ->
  LOUD there (successes leave caps[1] at the sentinel).
- S190 (re-anchored): plants ONLY the BLOCK (anchored delegate) branch: `(a){0}\w+` and `ab` DIFFER at the `_match_caps` loop only
  (bound 1); `^(?(DEFINE)(?<x>a))b(?&x)`, `(a)` IDENTICAL (no delegate / VM). BLOCK has exactly one caller (emit_comb.c:533), so
  `guarded` == "not the anchored delegate" today. Emitted shape == BASE's emit_comb.c plant (loop bound at 1 under the
  `if (capture_spans_out) {` block) except the comment text (`SABOTAGE S190 RX`). Suites unchanged (anchdiff, anchoredmatch, harness).
- S439 (re-anchored): plant emits the same 5 lines at the search entry as BASE's (`if (capture_spans)` + loop) on its REACH witness
  `(?(DEFINE)(?<x>\b))b(?&x)` (1 cmp pair, DIFFER at entry). nomatchcaps -> LOUD.
- S510 (re-anchored): still a `memchr(` inside emit_dead_group_fill; memfnmanifest is static -> DETECTED (see CHECK-4 for the extra).
- S3031, S1135, S1144, S221, S235, S82: read at SUBJECT; each BEFORE still names the same statement and AFTER the same class
  (S3031's BEFORE is now the whole one-string statement; S1135/S1144/S221 the unchanged `emit_search_success` calls; S235/S82 in
  emit_attempt's untouched start-loop/prefilter lines). S1135 is caught by kitproof's run only (CHECK-2). S221's reach: CHECK-3.
- V2 (SEARCH gate ignored): LOUD. 4 cmp pairs all DIFFER (`ab` NCAPS1 DFA; `(a)b`, `(((a)))`, `(a|b)*c\d+` VM hybrids). On the hybrids
  the prefilter is called with `ptrdiff_t window[1][2]`, so the fill writes past it: `(((a)))` on "xxab" plain -O1 build
  "*** stack smashing detected ***", `(a)b` ASan stack-buffer-overflow. Any harness/corpus cell on a capture-bearing hybrid goes red.
  (No -Wall -Wextra -Werror warning at -O1/-O2, so the compile step alone would not see it.)
- V3 (anchored delegate given the SEARCH gate): LOUD via anchoredmatch section 3: its NCAPS-1 witness `foo[0-9]+bar` loses the loop
  (`capture_spans_out[rx_g][0] = PCREC_UNSET;` count 1 -> 0) and section 3 greps for it. Answer-identical otherwise (NCAPS>=2
  `(a){0}\w+`, `(a)b` IDENTICAL).
- V1: NOT caught (CHECK-1).
- Compiles used: ~70 of 600 (cmp pairs 23 + single emits/driver builds ~24).

## End
CRITIC COMPLETE
