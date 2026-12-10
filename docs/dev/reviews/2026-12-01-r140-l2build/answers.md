# Findings: lens answers (round l2build, r140)

## Findings

No ANSWERS-n finding: 0 answer DIFF against libpcre2 10.46 on SUBJECT, on any of the four routes, in ~39.9M
(pattern, subject, start, route) cells (details under PROBED-AND-HELD). Non-findings noted for the record:
- `ab(?=c(?C1)d)` (and every `(*ACCEPT)`/`(*COMMIT)`/`(*SKIP)`/`(*PRUNE)`/`(*FAIL)` spelling, `(?|`, `(?#`) is not
  answer-testable: verbs/branch-reset/comments are refused with a clean "requires module" / "not implemented yet"; the
  callout pattern compiles but my driver supplies no `rx_callout_1`, so it link-fails (a harness limit, not a defect).
  So the sharpest semantic attack on an AHEAD run, `(*ACCEPT)` inside the lookahead (`ab(?=c(*ACCEPT)d)` matches `abc`,
  so a run `abcd` would be wrong), is UNREACHABLE today; it becomes a live hazard the day module 'verbs' lands
  (SUSPECTED, design, for whoever builds verbs: the walk must cut AHEAD's item terms at an ACCEPT inside a lookahead).
- An early pass showed DIFFs on utf8 `\w`/`\b` rows identically on c1 and SUBJECT: my oracle wrongly added `(*UCP)`;
  with `(*UTF)` alone (the kit's ORACLE_PFX) they are 0. Not a defect.

## PROBED-AND-HELD
Harness (mine, `answers/w/`): per pattern, facts on c1 vs SUBJECT (default route for all; also `--engine=vm` for every
hand-built family), then SUBJECT's emitted matcher (no --emit-main; a batch driver calling `rx_search` over every subject
and EVERY start offset, utf8: every char-boundary start) on all four routes (default, `--engine=vm`, `--engine=vm
-fprefilter`, `-fno-req-handoff`) against a batch libpcre2 10.46 oracle over the same cells; c1 re-run only on a DIFF
(none occurred). CONTROL: plant S3678 (AHEAD K-1) on `[0-9]?xyz(?=abc)` / `[a-z]?[a-z]a(?=bc)`: 12/6137 and 404/7310
cells DIFF on default and `--engine=vm -fprefilter` (the harness sees a K error).

(b) REACH, per family: patterns / moved (req_whole_run, req_landmark_maxoff, run_pin or req_byte, c1 vs SUBJECT,
default) / moved with a bounded `RX_REQ_HANDOFF` / moved with `RX_DFA_PREFILTER "handoff"` on default:
basic 40/39/35/19; alt (incl. `(?=ab|)`, `(?=a|bc)`, `ab(?=cd|)`, top-level alternation) 25/12/12/4; nest (nested,
repeated, lookahead followed by more pattern, overlapping consumed text) 21/15/15/0; neg (`(?!x)(?=xy)` and siblings,
lookbehind inside lookahead) 11/11/9/0; assert (`\b \B $ \z \Z` inside/after) 24/21/17/1; multi (`(?m)`/`(?s)`) 6/4/3/0;
cap (captures, backrefs into/out of the lookahead) 11/5/5/0; spell (`(*pla:` `(?*` `(*napla:` `(*positive_lookahead:`
`(*non_atomic_positive_lookahead:`) 12/8/8/3; unb (`\w*`, `.*`, `+` before the lookahead) 17/6/0/0 (as designed: unbounded
K, no move); empty (`(?=abc)`, `a*(?=bc)`, `(?<=foo)(?=bar)` K -3, ...) 20/16/12/3; lb 10/8/4/1; misc (atomic,
possessive, `\K`, quantified lookaheads) 15/6/5/1; ci (`-i`, inline `(?i)`) 12/11/11/8; utf (`-e utf8`, multibyte split
across the consumed/lookahead edge) 17/12/12/6; ci_utf 3/3/3/3; x2 (lookahead inside lookbehind/conditional/subroutine,
`\C`, `\Q..\E`, octal/hex escapes, counted repeats) 61/22/20/1; gen (900 random `prefix consumed (?=look) suffix` combos
with prefixes `x? [a-z]? \d? x{0,2} .? a? b? [ab]? (?:ab)? a{0,2} [^c]?`, lookaheads incl. self-overlapping `ab`/`aba|b`/`a\w`)
900/449/449/340. Movers' default stamps: 381 vm+handoff, 9 dfa+handoff, 150 offset-set, 31+8 run-pinned(-bounded), rest
other; RX_REQ_HANDOFF over movers: 0 x158, 1 x342, 2 x115, 3 x3, 4 x2, -1 x1 (`(?<=a)(?=b)`, DFA), -3 x1, unbounded x3, none x23.
`--engine=vm -fprefilter` HANDOFF over movers: 0 x167, 1 x342, 2 x115, 3-4 x5, none x14.

(a) ANSWERS: 0 DIFF.
- SHORT pass: 760 patterns answer-run (every non-gen pattern + the 449 gen movers), 4 routes each (vm-hybrid
  `-fprefilter` REFUSED on backreference patterns, expected), subjects 0..20 bytes (all strings of length <= 3 over the
  pattern's alphabet + `q`/`-` (+`\n`, digits, é/ü where relevant), then token-built strings from the pattern's literals),
  ~6,000-9,000 (subject,start) cells per route: 23,620,972 route-cells, MIN subject length 0, MAX 20.
- LONG pass: 204 movers (every hand-built mover with a bounded HANDOFF, every x2 mover, 1/17 of gen handoff movers)
  plus `(?<=foo)(?=bar)` and `(?<=a)(?=b)` (negative K), default + `--engine=vm`, 250 subjects of 21..300 bytes at
  three run-token densities (5%/30%/90%), every start: ~16.2M route-cells, MIN length 21, MAX 300.
- TOTAL ~39.9M (pattern, subject, start, route) cells, subject length 0..300. c1 comparison never needed (no DIFF).
Compiles used: ~6,460 (facts 3,020 + short 3,040 + long ~410), about 8% over the 6,000 share.

CRITIC COMPLETE
