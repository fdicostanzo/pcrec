# CRITIC EX: predfold1203b (r157)

## Findings

### EX-1 (CONFIRMED, doc, effort small, blast: 9 live sentences in 2 files) printed programs with the banned binding/label `date` survive outside the answer lines
The rename was done on answer and `modes:` lines (46 exact token renames + 1 edited, matching the evidence's 47). The same
programs, spelled in running prose of the details files, still use `date`, a name in scope under `{*} := pcrec` (core.md
[core/modules/default-set]: `date` is a sub-namespace name, bare under the line), as binding, path root or label:
- parked_details.md:784-786 (numbered item 25, a LIVE restated rule, not history): "outside `date := [y = year] SEQ "-" SEQ [m = month]`,
  `date.v` is a compile error ... write `date.m.v`; outside `date := year SEQ "-" SEQ month`". Same program core.md prints as `ymd`
  (core.md:1292-1293).
- core_details.md:600 (the run record of the known-risk sentence): "`date.month` for `date..month`" while its twin core.md:398-399 now
  says `ymd.month` / `ymd..month`.
- core_details.md:908: label `[date = isodate]` in `M([x = [date = isodate]])`, "SUPPORTED as run": a LABEL named `date`, banned by
  one-label-rule + no-shadowing under the convention (a label set to a name in scope).
- core_details.md:1590, 1723 (`date.isodate.month`), 2238, 2240 (`[y = date.year]`), 2241 (`$date.year`): the same pre-rename spelling beside
  core.md's renamed `ymd.year` / `$ymd.year` (core.md:99).
(Lines 943/952/961/1637/4193/4198 are dated-history quotes of the old spelling; held.)
Repro: grep -nE '`[^`]*\bdate(\.[a-z]| :=)' on core_details.md and parked_details.md, drop lines starting "- 20" and the `date.weekday_of`
family calls. Observed: 9 live hits; expected `ymd` (or a "history, verbatim" mark). The model's SWEEP1203B claim "no printed program left
reusing a name in scope" holds only for printed answer/`modes:` lines.
Fix shape: rename `date` to `ymd` in those 9 spots (same class as the 47; sibling count 9 by grep), or widen the sweep.

### EX-2 (CONFIRMED, doc/design, effort small-medium, blast: the ban's examples) the new bans are printed as an error only for `pair(n)`; the owner's own examples are sentences only
Of the folded rulings' programs, only core.md:3074 (`pair(n)`, parameter reusing binding `n`) is a `modes: a compile error` line.
Not printed as an error anywhere in the six files:
- binding-names-own-group's `year := /(?<year>\d{4})/` (ruled "error"): only in the sentence core.md:3058 and in details prose
  (core_details.md:2108, library_details.md:277); its run (`year.year`) lives in the record, not in a document line. Same for the
  body-label forms the reading adds (`[year = ...]`, `(?<:year>...)`).
- no-shadowing's own example `count := /\d+/` under `{*}`: sentences only (core.md:3592, core_details.md:4548).
- a parameter reusing a `{*}` name (parameter `text`): sentence only.
Sibling bans that ARE printed: core.md:1587 (`hits`), 1635 (`B([A = A])`), 3074. Check: grep -n 'modes: a compile error' core.md | grep 'in scope'.
Effect: the two newest rulings have one printed example, and the owner's two programs have none. The NAME-GRID evidence carries them; the document does not.
Fix shape: print two `modes:` lines (binding body sets its own name; binding named like a `{*}` name) with the deciding sentence.

## PROBED-AND-HELD

- (a) RUN: fold.diff `+` lines carrying WHOLE/SEARCHED/FIND-ALL: 13 answer lines (12 in core.md + the record entry's `year.year` line); all 13 run
  from my own PCRE spellings (script ex/run_answers.py: fullmatch/scan-search/non-overlapping scan; conditions as filters): 54 checks
  (WHOLE holds/fails, SEARCHED text+offset, FIND-ALL list), 54 match, 0 mismatch. Minimum witness: every printed text and offset reproduced exactly.
- `date` vs `ymd`: of 66 `+` lines carrying `ymd`, 46 equal a `-` line with only `date`->`ymd` replaced (so answers cannot move); the 20 others are
  new/edited prose (the line-3 sentence, 9 changelog items, details items). Names do not enter the PCRE spelling, so both spellings give identical answers.
- Record examples: `pair(n)` error at core.md:3074 and renamed `pair(p)` run at 3075 (answers match); `year := /(?<year>\d{4})/` with `year.year` in the record
  entry: answers match; the example is NOT printed in a document (see EX-2).
- New `modes: a compile error` lines: 1 new (`pair(n)`): the deciding sentence (core.md bindings bullet: "a binding, a parameter ... may not reuse a name in
  scope where it is written (a program binding ...)") covers it: `n := /\d+/` is a program binding, `pair(n)` a parameter at the head. The other 14
  compile-error lines in the diff are renames (46 exact token swaps) of earlier errors whose deciding sentences are unchanged.
- (b) scan of 1034 answer/modes lines in all six files (ex/scan_b.py, scan_c.py): binding or parameter named like a first-level/sub-namespace name: only
  history quotes (`rx` params in "- 20..." verbatim items), pcrec's own library definitions (`atomic(X)` library.md:285/library_details.md:354), `days := ` at
  core.md:2400 (`days` is a `date` family member, not bare under the line: held); parameter named like a binding on the same line: only the printed error
  (core.md:3074); binding whose body sets its own name: 0 hits in all six files (also a whole-file backtick scan, 0); label named like a binding or `{*}` name on a
  non-error line: only symbols (`->l`/`->a`, legal by core.md:1632 "a symbol is the label its body sets") and library.md:506 (callee's own parameters, other scope).
- `ymd` is free: not in the first-level/sub-namespace table, no `ymd :=` clashes with a `ymd` parameter or label on any line (scan: 0), `Y(ymd)` / `<-ymd` are
  parameters only where no binding `ymd` exists; sub-part (b) spot-check holds.
- Seen, for gen: history items 943/952/961/1637/4193/4198 keep `date` as verbatim past text, as marked.
CRITIC COMPLETE
