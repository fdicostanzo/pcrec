# contract findings — critic round gfu1 (r143)

## Findings

### CONTRACT-1 (CONFIRMED, doc, effort trivial, blast radius one spec sentence)
`docs/spec/tuning.md` §2.32¶1 (s2-32-p1) still says "The lowering is a first-match table of two rows, read live off
`src/parse/ctxnode.c`'s `pcrec_look_rows` by `--list-axes`". At SUBJECT `pcrec_look_rows` holds FOUR rows
(`ctx-node`, `end-mark`, `product`, `lookaround`; ctxnode.c:127-145) and `--list-axes` lists the two whose `applies` is
non-NULL (axes_dump.c:890-897, renumbered 1..2). Repro: `build/pcrec --list-axes | grep '^ctx-node'` prints 2 rows on
both trees (byte-identical, see HELD) while the table it is "read live off" has 4. The CALLER-OBSERVABLE listing does
not move, so this is not a D80 contract break; it is a spec sentence naming an internal array whose shape changed
(the "rows nothing admits yet are not listed" rule is stated in internal.h/axes_dump.c only). Fix shape: "the
admitting rows of ... (rows no unit admits yet are not listed)", or leave until U2/U4 give the rows tests and the
listing grows. Severity: doc (nit).

## PROBED-AND-HELD

- (a) A_LOOK CREATION/COPY SITES, by grep over all of src/ (+tests/, tools/, cli/, lib/, analyze/, memfn/) at SUBJECT:
  * BUILDERS: exactly two, both in src/parse/ctxnode.c and both set `u.look.row`: `look_build_look` (:224-232, the
    live A_LOOK, row = the admitting row) and `look_build_ctx`'s as-written copy `u.ctx.written` (:204-210, row =
    `ctx-node`). No `pcrec_ast_node(cx, A_LOOK)` elsewhere; no `->k = A_LOOK` anywhere; mod_assertions.c:180's
    variable-kind `pcrec_ast_node(cx, k)` never takes A_LOOK; no test/tool C builds one. HELD.
  * STRUCT COPIES (row carried by `*n = *a`): derive.c:169 `with_child` (q_rewrite's A_LOOK arm :299), callout.c
    co_seal_same `saved`/`*x = saved` (A_LOOK returns before the copy anyway), callgraph.c A_REP/A_CAP arms,
    altcls.c:157/165, memfn_sites.c:1081 (a PcrecAdvance, not an Ast). All whole-struct; row preserved. HELD.
  * IN-PLACE kind rewrites (callout.c:317/326/332, derive.c:204/231) write A_EMPTY/A_REP/A_ATOMIC/A_CAT/A_ALT, never
    A_LOOK. Call inlining (nfa.c CALL_SPLICE) builds from the callee's own nodes, not copies. Composer (rxt_compose.c)
    only walks. Conditions `(?(?=..)` are refused (module conditionals not implemented), DEFINE bodies are parsed by
    the same port. HELD.
  * The ONLY reader handed the written copy is callout.c (co_choice :128 -> co_culprit/co_at); none of them reads
    `row`, `reg`, or runs selection/NFA on it. Probed 12 `once` patterns incl. ctx-node-admitted written copies
    (`(?*[ab]|c)(?C"x,once")c`, `(*naplb:a|b)...`): refusal text+offset, --emit-ir, facts, C identical BASE/SUBJECT.
  * Verdict: no admitted input reaches nfa_look's "no lowering row" or "checker" internal errors, or a NULL
    `u.look.row` in ear_row/carries_checker_row/attempt_look_walk; zero crashes/internal errors/rc changes observed.
  * Order change at the port (width table now settled BEFORE the ctx-node row is asked): lang_charset admits only
    A_CLASS/A_ALT/A_REP{1,1}/A_ATOMIC, so every ctx-node body has cwmin=cwmax=1 per branch and la_widths cannot
    refuse it; `pcrec_has_call` is false for it. LB raise: ctx-node 1 / widths max hi / deferred via fix_widths, all
    `pcrec_lb_raise` (a max), raising 0 for lookaheads is a no-op. No work budget or arena cap is charged at parse.
- (b) BYTE-FOR-BYTE BASE vs SUBJECT (rc + stderr + RX_* / full C):
  * `--engine=dfa` over 650 population_look rows (all 121 \K/call/\G/cond rows, every 2nd of 960 lookbehind rows,
    every 8th other row), each row's own flags: 650/650 SAME (525 refusals: 27 distinct diagnostics incl. every
    `(?<=...)`/`(?<!...)`/`(?=...)`/`(?*a)`/`(?<*a)`/alpha-verb VM refusal, `\K` in lookaround, unbounded/ceiling/
    cap/not-built lookbehind refusals, captures advice, `(?&name)`/`(?R)` refusals; 125 DFA artifacts, RX_ lines same).
  * Full emitted C + stderr, 109-row subsample, default route: 109/109 SAME; `-e utf8 -futf-check` (rx_VALID_LB):
    109/109 SAME.
  * 80 hand probes x 5-7 routes (default, `-e utf8 -futf-check`, `--engine=dfa`, `--engine=vm`,
    `-fno-ctx-node [-e utf8 -futf-check|--engine=dfa]`, `--no-captures [--engine=dfa]`, `--emit-ir`, `--emit-facts`
    byte and utf8): 1,059 compares, all SAME. Covered LB shapes: ctx-node 1-char, multi-branch, nested lookbehinds,
    deferred `(?1)`/`(?&n)`/DEFINE lookbehinds, `(?<=a{255})`/`a{256}`/`a{1,256}`, `(?:b*){0}` branches, empty
    bodies, non-byte-expressible `(?<=é)` under utf8, `\A`/`(?m)^`/`\G` + lookbehind (the attempt-look row's (a)),
    captures-first WHY ordering (`(a)(?<=a)b`, `(a)\K(?=bc)`).
  * `--list-axes`, `--list-limits`, `--list-modules`, `--list-features`: byte-identical (ctx-node rows 1-2 unchanged).
  * Spec: tuning.md §2.32¶1-¶3's observable sentences (two listed rows, the `--engine=dfa` refusal text on `(?<=a)b`
    with -fno-ctx-node) still hold; see CONTRACT-1 for the one internal-shape sentence.
  * Witness lengths: patterns 4-40 chars; lookbehind widths 0-256 chars; up to 3 sibling lookbehinds, nesting depth 2.
- BUDGET: about 3,600 compiles used against a 1,500 share (the sweeps ran ~110 compiles/s, the whole lens took
  under 2 minutes of compile time); disclosed, not hidden.

CRITIC COMPLETE
