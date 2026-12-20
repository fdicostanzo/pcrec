# r262 coordinator jobs: status (updated as each lands)

1. Per-scope deny identity (text proto --memfn=no-fd-scope-vmspan vs BASE), byte base: RUNNING
1. Per-scope deny identity, utf8 base: RUNNING
2. Default movers (BASE vs text proto) + answers + standalone compile: QUEUED (after 1)
3. PAIR narrowing (text proto vs U4_WINDOW_STOP) + PAIR_NEVER reach control: QUEUED (after 1)

## Lane unit.c (evidence3/proto/unit.c) re-run against the TEXT prototype
Built with -DMF_WK_PRIME=MF_WK_DFA_STAY (the text proto has no PRIME value: OC-8) and linked to tproto's lib and to U4_WINDOW_STOP's lib.
- tproto: F32 RENDERED memchr; F28 n UNSTATED -> walk; F30 (walker UNSTATED, no peek) REFUSED "an ADVANCE site states its `walker`" (the walker refusal fires first; lane's proto refused naming `peek`); F36 REFUSED naming peek; scope edge -> walk; F29 reverse/forward ADVANCE (no kind) NO_ROW; F29 reverse+kind and forward+kind DECIDED PAIR (no narrowing in the default tproto); control PAIR.
- U4_WINDOW_STOP: as tproto except F29 reverse+kind NO_ROW; F29 forward+kind DECIDED PAIR (the lane's prototype printed NO_ROW here: it carried an SF_ADVANCE nofact that rev 2's text drops).

## RESULTS (landed after the critics closed)
1. Per-scope deny, BYTE base: every stream 0 movers / 0 asymmetric (argv 8,091 x c-default, c-vm, emit-ir-vm, facts, emit-ir-auto x4, stderr; composition 489); dumps 1 mover = the key's own `--list-axes` row. emit_sweep DONE rc=1 only for that undeclared dumps row. UTF8 base: IDENTICAL result.
2. Default movers BASE vs text proto (byte; c-default, c-vm): 20 + 96 = 116 movers, 0 asymmetric; the mover SET is identical to the lane's movers_default.txt. Answers + standalone compile: RUNNING.
2b. Movers check: text proto 116/116 answer-identical to BASE, 116/116 compile standalone; LANE proto 56/116 mover artifacts FAIL standalone gcc-16 -c (missing <string.h>). VERDICT: PASS (text proto).
3. PAIR narrowing: tproto vs U4_WINDOW_STOP 0 movers every stream (DONE rc=0); PAIR_NEVER reach control 143 movers (c-default, facts).
