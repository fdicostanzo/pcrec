# CRITIC EXAMPLES: r115 predfold1131

## Findings

### EXAMPLES-1: `hits.g` and `occurrences.n` still print LEGAL, skipping `hit`, which group-over-hole now makes a gate
CONFIRMED (hand derivation from ruled words; legality only, the answers are unaffected). Severity: answer (two printed
legalities wrong). Effort: small (two lines move to compile errors naming `hits.hit.g` / `occurrences.hit.n`, plus the
two details readings 587/636 marked revised). Blast radius: 2 printed lines (library.md:446, :475) + 2 details
readings (library_details.md:587, :636); grep `hit` and the list skipped` = 2 in library.md; no other body writes a
group exactly around a hole (grep `(?<:?NAME>${...})` over library.md/core.md: only hits:453, occurrences:429, and the
core.md group-over-hole lines).
- Derivation. group-over-hole (RULING): a named group "exactly around a hole" is "the label on that gate, the same as
  `[g = A]`"; "exactly around" = "the hole alone, parentheses aside". The bodies are `(?<:hit>${[(=) = r]})`
  (library.md:453) and `(?<:hit>${[(=) = x]})` (:429): the hole alone, so `hit` is the label on that use, i.e.
  `[hit = [(=) = r]]`. The fold says so itself at library.md:39 ("`hit`, a group exactly around the hole, is the
  label on that use (group-over-hole)"). list-over-label (ruled, core.md:759): "A list under the body's label,
  `[p = [(=) = rx]]`, reads as `[p = rx]` alone ... `B2.h` skips the gate `p`", and the same bullet says "The provided
  `hits` and `occurrences` write it so under `hit`". The rule line core.md:519: "a gate is never skipped". So
  `hits.g` = `B2.h` in shape: a compile error, write `hits.hit.g` (and `occurrences.n`: write `occurrences.hit.n`).
- The document prints both LEGAL as readings: library.md:475 "Through the door, `hit` skipped: WHOLE `aax` HOLDS ...
  (`hits(/a(?<g>x)?/) & (hits.g: "x")`: a reading, the door and one-path: `hit` and the list skipped, one `g` in
  view ...)"; library.md:446 "The argument's group, through the door: ... (`occurrences(/(?<n>\d+)/) &
  (occurrences.n: "3")`): a reading (the door and one-path: `hit` and the list skipped ...)". Both date from predfix113
  (2026-11-27, library_details.md:610, :656), when `hit` was a group over rx text (skippable); the readings rest on the
  printed group reading that group-over-hole REJECTED. Neither line is on the `+` side; the fold rewrote the bullet
  at :39 that makes them wrong and left them. The evidence never judged them (COMMON: "`hits`' `hit` is checked by
  verdict only"); in my SWEEP1131 dump neither appears as DIFF/REFUSED, so the model's walker reads them legal.
- Fix shape: move both to "modes: a compile error (... `hits.g`: a `g` sits behind a gate, which is never skipped:
  write `hits.hit.g` (a compile error, label-names-gate))"; mark details 587/636 REVISED by group-over-hole. The
  sibling sentence "the caller reads `hits.hit.g`" (library.md:39, :463) already agrees with the moved verdict.

## PROBED-AND-HELD

Method. Mode rules as core.md:156 states them: "A program is matched WHOLE (some surviving path spans the whole
text), SEARCHED (the first surviving path at the leftmost start) or FIND-ALL (PCRE2's global loop over it)". Each
program was translated to python `re` with its condition folded into the regex (so backtracking honours it:
`<5` on a digit as `[0-4]`, `year < 2100` as `(?:[01]\d{3}|20\d\d)`, `x: 5` over `\d+` as `5`, the last placement
as the constrained second copy, a group question as an alternation), and run with `timeout 900 python3 -I`
(scratch work/run.py; 36 translations). The `+` lines with verdicts were listed from predicates.diff (hunk-mapped
after-line numbers, work/added.json); the evidence's never-run lines were listed by a patched LIGHT run of
predfold1131_model.py (work/dump.py; verdict line unchanged, `8 checks, 0 failed`): of SWEEP1131's REFUSED 52, 4
are `+` lines (library.md:969-972, the `row` sketch, respelled only, answers byte-identical to BEFORE, not re-run:
JSON sketch); of ERRSWEEP1131's 157 error lines, 44 are `+` lines (14 FALLBACK, 30 engine), each hand-derived.

Held (legality derived from the ruled words first, then compared; answers run):
- gate-beside-direct-branch: core.md:555 error naming `n.P.d` (as ruled); :556 the list spelling legal, run: WHOLE
  `3` H `7` F `a3` H `a7` F / SEARCHED `a3`@2 / FIND-ALL [`3`@0, `a4`@5] = printed = the record's told answers. The
  one-path bullet (:533) and summary agree.
- group-over-hole: :692 `g.h` legal (run, = printed); :693 `g.A.h`, :694 `A.h` errors naming `g.h`; :695 `(?<g>a${A})`
  `g.A.h` legal (run), :696 `g.h` error. Bullets :676-681 and the kinds row :879 agree.
- argument-level-names: :517, :589-593, :716-735, :787-797, :918, :1226-1227, :1450-1453/:1468-1473 (14 errors, 12
  legal lines; every legal one run, all equal printed); table :905-908 and :877 agree; library.md:39's new sentence
  agrees with core.md:1227. The morning's sent-over-body-label lines :857/:858 re-derived (`l` over `[p = v]`, so `x`
  the upper label): `x.h` error, `x.p.h` legal, run.
- reference-placed-twice: :2899 legal, last placement, run = printed; line-3 bullets :2873-2880 agree.
- caller-reads-placed-part: :1541, :1542 errors (statements 2 and 1); :1543 `Y.y` legal, run = printed.
- symbol lines: :2733-2739 (His example, `S(x=) & (x: 3)`, `Q(x=)`, `B(x=, x=)`, Placed twice plain/group/index),
  :2786-2793 (`A(_=)`, `W(_=, A)`, His body x2, `C(_=)`, `S(_=)` legal, `S(_=) & (x: 3)` error), :2804-2805, :2827, all
  run = printed; errors :2740-2742, :2759-2762, :2808, :2825-2826, :2284, :1228, :604 derived and held.
- label references: :2853-2866 and :2896-2902 (`R(=date)` explicit and automatic, `small(=n)`, `anysmall(=n)` group
  question, `L(=(=year))`, two uses labelled, `checked`), all legal lines run = printed and = the record's runs
  (refmark, ANY); every error line derived from argument-kinds 5-7 and param-reference 1-4 as amended.
- parked: no printed program uses the chain `[a = b = A]` (grep 0 outside parked.md).
Counts: lines derived 112 (68 `+` lines with a verdict in core.md/library.md + 44 error lines from the evidence's
never-run set, overlapping; plus the 2 un-moved library lines of EXAMPLES-1); lines run 36 translations covering 61
printed legal lines; minimum witness length 1 (single-digit subjects `3`/`7`), longest 47 (FIND-ALL date subjects).
CRITIC COMPLETE
