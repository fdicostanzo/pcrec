# CRITIC SPLICEJ: r217 memfn-classjump2 (findings; APPEND only)

## Findings

### SPLICEJ-1 (CONFIRMED; doc + coverage; severity doc/answer-risk; effort S): no site with K > 65 was ever spliced, and §5.6 misstates why
- §5.6's table, row B: "224 (190 admitted, 34 decline: K > 64 for the unrolled rows)". The record says otherwise:
  `awk '/^## B_wide/,/^## C_/' class_jump/jsplice_run.txt | grep decline` -> all 34 are `[0-9a-f]{100}` / `\w{100}`,
  reason `decline unparsed-helper`, and they are J-loop (1 each) and EVERY arm-4 row (16 each). The unrolled rows
  are not even run at K 100 (jsplice.sh `[ "$K" -le 64 ] || [ $row = J-loop ]`). So at K 100 NOTHING was spliced
  (the "runs 6982 mismatches 0" lines compare the unchanged artifact with itself), and B_wide's admitted range is
  K 33..64 only. P (POS-HEAD) wide stops at K 64 too.
- Reproduce the cause (no build): `WIDTH=4095` render of `[0-9a-f]{100}`, `{255}`, `{256}`, `{300}` and
  `[0-9a-f]{100}|[0-9a-f]{120}` -> jsplice.py prints `decline unparsed-helper` (the vs helper becomes a counted
  `for` loop past ~K 65; K 65 still admits).
- Consequence: three claims of §2.3 have no splice evidence: "no upper bound on K ... JUMP_K_MAX none" (K > 255, where
  D-hors's SH cap is 255 and B jumps K), the head rule (J-front / J-rev / POS-HEAD past WF_SPAN_HEAD 64, which the
  splice block does not even state as text: jsplice.py unrolls every offset; see SPLICEJ-2), and J-loop at K > 65.
  §5.6 names the counted-loop limit only for the hole site `[0-9a-f]{50}[\s\S][0-9a-f]{49}`, not for the control.
- Fix shape: correct the §5.6 row; teach jsplice.py the counted-loop helper (one `for (j = A; j < B; j++) if
  (!(PRED(S[C + j])))` form: an offset RANGE with one predicate) so B/P reach K 65..1000. My own run of that
  extension is SPLICEJ-3 / PROBED-AND-HELD.

### SPLICEJ-2 (CONFIRMED; doc / fidelity; severity doc (maintenance at U2); effort S): the head rule is prose only; the splice block, jsplice.py and the timed splice.py spell three different texts past K 65
- §2.3: "The two unrolled rows use the span forms' head rule: at most H positions inline (WF_SPAN_HEAD 64), then
  `J-loop` over the rest". The splice-text block says `@J-front one line per i = WLO .. WHI - 1`, `@J-rev one line per
  i = WHI - 1 .. WLO`, `@POSHEAD-i one line per i = WLO + 1 .. WHI`: no cap, and "J-loop over the rest" has no text
  (which lo/q the walk takes after the H inline lines is unstated; the block's J-loop line hard-codes q = C + WHI,
  lo = max(C + WLO, G)).
- jsplice.py unrolls every offset (`unroll('J-front', range(WLO, WHI))`, no H), i.e. the block as written, never the
  head rule; jsplice.sh never runs J-front / J-rev above K 64 (SPLICEJ-1). splice.py (the TIMED bf/bu/bp arms,
  "rev 2 [r216 F6]") applies H = 64 and a walk over [p + 64, e) / [p, e - 64), and caps POS-HEAD's chain at 64 + a walk
  (`poshead()`), which the block's `@POSHEAD-i` does not say. So at K 128..1000 the timed text is not the doc's text
  and neither is the spliced one; "the block below is what the splice battery renders" holds only to K 65.
- Soundness of the two readings (my extension, `splicej/jsplice_x.py --hcap 64 --hrule r1|r2`: r1 = 64 inline lines then
  the block's J-loop verbatim, r2 = splice.py's bounds): see PROBED-AND-HELD (both hold at K 100..300). So this is a
  text/fidelity defect, not an answer loss: U2 must state the composite as block text (the walk's lo/q after H) and
  the battery must splice it.

### SPLICEJ-3 (SUSPECTED; maintenance; effort XS): `@POSHEAD-end`'s `goto PROVED` names a bare, function-scoped label
- The block's POS-HEAD jumps to a label `PROVED` placed inside the scan's statement expression. A GNU C label there
  is function-scoped unless `__label__`-declared. The timed splice.py declares `__label__ cj_jump, cj_done;`;
  jsplice.py renames the label to `cj_proved` with no `__label__`. The block states neither. A function holding two
  such sites, or a reader that renders the label verbatim, would fail to COMPILE; it would never lose an answer.
- What would confirm it: an artifact with two E-find scan statements in one function (I found none: every D-hors
  artifact I rendered, about 100, has one). Fix shape: the block says "a per-site label (`__label__` or the site
  prefix)".

## PROBED-AND-HELD
Splice-case total: 683 cases (cap 700), plus 5 smoke/control cases. Each case is 2 renders, 1 gcc-16 build and jdrv
find-all at every resume, with guard pages. Every case uses the doc's own block (R/subject class_jump.md rev 2),
spliced by `splicej/jsplice_x.py`. That file is jsplice.py plus two additions: (i) the counted-loop vs-helper term,
`{ size_t j = A; for (; j < B; j++) if (!(P)) break; j == B; }`, expanded to one term per offset; (ii) an opt-in
`--hcap 64 --hrule r1|r2` head rule. Default output is identical to jsplice.py. Runner: `splicej/jone.sh` (adds a
FLAGS env for -e/-i/--no-captures). Population: `splicej/pop*.tsv`; results: `splicej/pop*_run.txt`.
- **(a) Fidelity, WLO = 0.** I rendered about 100 D-hors sites from my own shape list (pop1-4: prefixes and suffixes
  around the run, alternations, groups, (?i), -i, -e utf8, --no-captures, K 15..300). At every site with an
  out-of-set byte, `max(sh[]) = whi + 1`, so hors_window's wlo is 0. The window is the whole core (a two-set site's
  window spans both sets: `[0-9a-f]{20}[g-z]` has whi 20, K 21). No D-hors site has a REST or a term at a negative
  offset; anchors, \b and lookarounds are refused ("requires module"). So hard-coding WLO = 0 computes the doc's
  fact today. The re-based (--win) shapes are NOT emitter-producible, as §5.6 says. The emitter-producible shapes
  are wlo 0, whi = last, K 16..4095, with no REST.
- **(a) Fidelity, admission.** jsplice.py compares predicate TEXT; the doc compares SETS. Seven equal-set,
  different-spelling sites all admit, so no under-admission was seen: `[0-9a-fA-F]{10}(?i:[0-9a-f]){10}`,
  `[\da-f]`, `[a-zA-Z0-9_]`, `[[:word:]]`, `(?:[0-9]|[a-f])`, `[^\W]`, `(?:[0-9a-f]{10}|[0-9a-f]{12})[0-9a-f]{10}`.
  21 cases, 0 mismatches. A one-offset other set (`[0-9a-f]{10}[0-9a-g][0-9a-f]{9}`) declines with
  offset-10-other-set. The subset spellings (`[0-9]` at one offset) are not D-hors.
- **(b) K boundaries.** 0 mismatches at K 16, 17, 64, 65, 100, 255, 256, 257 and 300 (hex), and at K 16, 17, 64, 65, 100
  and 300 (\w). Rows: J-loop, J-front, J-rev (fully unrolled, i.e. the block as written), P/J-front, P/J-loop and
  P/J-rev. K > 65 also ran the head rule `--hcap 64` r1/r2 for J-front and J-rev. MAXN was K+2 (minimal subjects,
  n = K, K+1) and 4K+40. I used dense alphabets (P(member) = 0.3^(1/K), capped at 0.995) so that windows pass and fail
  at random offsets: 1,117 to 31,199 matches per case at K 64..300. The first population's sparse alphabets found
  0 matches at K >= 100; I count those cases as weak and do not cite them. K > 255 (past D-hors's 255 SH cap, where
  B jumps K) held. That covers SPLICEJ-1's gap and SPLICEJ-2's two readings.
- **(b) Sets and encodings at K 20** (J-loop, J-front, J-rev, P/J-front, P/J-loop; MAXN 22 and 120; 160 cases, 0):
  `(?i)[a-f]`; -i `[a-z\xe9]` (a high byte; 188 to 7,014 matches); `.` (newline in the alphabet); `[^a]`;
  `[\x00-\x7f]` (high bytes in the subject); -e utf8 `\w` and `[[:alnum:]]`; `[0-9a-f]{20}?`;
  `[0-9a-f]{20}|[0-9a-f]{25}`; `[0-9a-f]{18}|[0-9a-f]{20}` (K 18); `(?:[0-9a-f]{10}){2}`; `(?:[0-9]|[a-f]){20}`;
  --no-captures `([0-9a-f]{10})([0-9a-f]{10})` and `([0-9a-f])[0-9a-f]{19}`; -i `[0-9a-f]`;
  `(?:[0-9a-f]{20}|[0-9a-f]{20})`.
- **(b) REST and wlo != 0, re-based from the emitter's own two-set sites** (96 cases, 0 mismatches; the REST is a
  different set, so the TEST really fails). Sites: `[0-9a-f]{20}[g-z]{3}` and `[0-9a-f]{20}[g-z]` (REST above,
  bases 0 and 3, and wlo 2); `[g-z]{3}[0-9a-f]{20}` and `[g-z][0-9a-f]{20}` (REST below; wlo 0, wlo > 0 and wlo < 0);
  `[^0-9a-f][0-9a-f]{20}[^0-9a-f]`; `[0-9a-f]{40}` as [0,19], [20,39] base 0 and [10,29] base 25 (width 4095).
  Every row includes POS-HEAD with goto PROVED, then TEST failing, then C + 1.
- **Python re as an independent oracle** (the spliced artifact against `re.finditer`, `splicej/py/`): 0 mismatches
  on four sites. `[0-9a-f]{18}|[0-9a-f]{20}` P/J-front: 3,000 subjects, 6,205 matches. `[0-9a-f]{20}|[0-9a-f]{25}`
  P/J-loop: 5,319 matches. `.{20}` J-rev: 7,440 matches. `[0-9a-f]{100}` P/J-loop: 935 matches.
- **Control of my harness.** M1 (J-loop resume one past) at K 300 gives 87 mismatches in 2,054 runs, so the extension
  and driver bite at wide K.
- **POS-HEAD hand-run at a non-zero start**, every guard kept (K 16, WLO 0, WHI = CHI = 15; resume s = 20 after a
  match [4,20); N = 44; S[20..26] hex, S[27] = 'Z', S[28..43] hex):
  - STATE: G = 20.
  - @POSHEAD: 20 + 15 < 44 and IN(S[20]), so the chain runs i = 1..6 and passes. At i = 7, S[27] misses: x = 27,
    C = 28, `break`, so G stays 20 (below 28 + 0).
  - Loop: HEAD 43 < 44; the probe S[43] is IN; J-front S[28..42] passes; PROVED sets G = 44; TEST `1` returns 28.
    `re.search('[0-9a-f]{16}', s, pos=20)` gives 28 as well.
  - Guard: at s = 30, 30 + 15 < 44 fails. `&&` short-circuits, so S[30] is never read and HEAD breaks.
  - With a REST, goto PROVED then a failing TEST gives C + 1 with G = C0 + WHI + 1; the next probe is at
    G - 1 + 1 >= G. That held in the 96 REST cases.
- **Admission scope**, from sites drawn from my own list: 41 of 223 prefix-by-suffix shapes are D-hors, and all 41
  decline (two sets, a hole at offset 0 or at the probe). Every admitted site I found is the whole site being one
  set, so I found no site that the admission reaches and the battery's family cannot express.
- **Minimum witness length reached:** n = K and n = K+1 (MAXN = K+2) at every K above; a match at offset 0 and at
  N-K occurs within these (n = K: the only candidate); K up to 300; trials up to 20,000.
CRITIC COMPLETE splicej 2026-12-11
