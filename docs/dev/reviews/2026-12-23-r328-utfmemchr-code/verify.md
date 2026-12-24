# verify.md, r328 utfmemchr (the coordinator, inline)

Counts are user instructions per call (perf stat -e instructions:u, 101 runs less 1 over 100, or 21 less 1 over 20), `gcc -O2 -w` on the emitted C plus a driver.

- **FORM-4 HOLDS; its proposed fix is REFUTED.** `(?s).*` byte, search, n = 64 / 1000 / 10000: base 8 / 8 / 8, subject 207 / 3015 / 30015. Second text (`ab c\n` repeated, find-all): 121 against 316 / 3124 / 30124. Under utf8 `(?s).*` and `[\s\S]*` are unmoved. The critic's line (no skip where the state stays on all 256 bytes) also takes the skip away from `$[^\n]*`, the witness of row S5283: 130153 back to 250138.
- **FORM-1 HOLDS.** `(?<=a)|b[^c]*c[^d]*d[^e]*e[^f]*f` byte, `bcde` then `x`: 615 / 7167 / 70167 to 1733 / 26069 / 260069 (3.71 times); the same on `qrs `.
- **A fix for both, built and run** (private tree, src/gen/emit_dfa.c only, about 8 lines): pick_skip_states takes the unowned start state only when no other eligible state is left for the slot, and not where every step of the machine has one target (the step then reads no table). `(?s).*` 8 at every size; the four-slot pattern 70167; `$[^\n]*` 130157 and `(?<=a)|b` 70060 keep their gain. Corpus against BASE: movers 91 (utf8), 23 (byte), 25 (byte -i), as the subject's; 108,559 answer runs, 0 differences against BASE and libpcre2. The reverse and match-here machines are untouched by it.
- **FORM-5 HOLDS, and reaches corpus patterns on prose.** All 114 corpus movers (23 byte, 91 utf8), find-all, a 20,000-byte English text of my own (French sentences added for utf8), match counts equal: 40 faster by over 2%, 68 within 2%, 6 slower:
  `(?m)\bx*$` byte 1.341 (change 1), utf8 1.124 (change 1 1.210, change 2 0.929); `\w*(?<=\w\w)\b` byte 1.039, utf8 1.033 (change 1); `(?m)$` utf8 1.074 (change 2); `(?:$|[^abc]){2,}` utf8 1.112 (change 2).
  Not in the corpus, re-run: `(?<=[a-z])(?=[A-Z])` utf8 on `camelCaseWor..` 1.19 at n = 64, 1000 and 10000. The fix above does not change these.
- **FORM-6 HOLDS.** utf8 find-all, n = 10000: `$|a` on `aa..` 1400220 to 1810500 (1.29); `(?:$|[^abc]){2,}` on `xa..` 1.50. Change 2 alone.
- **FORM-2 HOLDS.** `--list-axes` prints "(no skip is sound there)"; `(?s).*` byte has a skip at an accepting start state.
- **FORM-8 / ANS-1 HOLD** by reading src/facts/facts.c, pcrec_facts_seal_e1 (five asks, this fact absent) and pf_check_e1 (no line for it).
- **FORM-7 / ANS-2 HOLD.** --emit-facts utf8: `(?=a)|c` no; `(?=ab)|c`, `(?=$)|c`, `(?![^a])|x`, `(?s)(?!.)`, `(?(DEFINE)(?<g>$))(?&g)|a`, `(?:(?1)|a)(?(DEFINE)($))` yes.
- **FORM-3 / ANS-3 HOLD** by reading src/core/internal.h (the K50-NULLGATE comment: "read by the three consumers", first of them the wrap's gate node).
- **FORM-10 HOLDS** by reading src/opt/scanedge.c ("if (s == d->s0 && !a) continue;" and its comment). No cost measured.
- **FORM-9 not re-run.** Corroborated only: the corpus movers exist (91 utf8, 23 byte), and the gate's FILEPIN 529874185 is an older main. The identity gate itself was not run.
- **FORM-11 not re-run**: the plants are the critic's (FORM/t1, t2, t5).
- **ANS-4 not re-run** beyond the facts lines above.

VERIFY COMPLETE
