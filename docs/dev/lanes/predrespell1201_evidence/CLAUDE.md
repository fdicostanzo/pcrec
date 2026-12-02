# docs/dev/lanes/predrespell1201_evidence/ — lane predrespell1201's evidence

Evidence for docs/dev/lanes/predrespell1201_report.md: the 2026-12-01 syntax rulings respelled into the predicate
base documents (core.md, library.md, parked.md) and review r138's FOLD items with the syntax summary. Design evidence
only; nothing here rules and no check under `make` reads it.

## Files

- `respell.py`: the scripted respell (rules R1-R16, one per ruled spelling, on inline code spans and prose macro
  heads; rx literals and strings masked, holes respelled inside). Base files only; the details files are the
  reasoning record and are not respelled. Run ONCE from the branch point: from a tree holding the branch point's
  docs/design/predicates/, `python3 -I -B <this dir>/respell.py --apply`; its output is the WIP commit 0c2132320's
  base files except 18 core.md prose heads (a later head fix, `=x` -> `<-x`), made by hand identically.
- `respell_overrides.py`: whole-span overrides the rules cannot decide, each with its reason.
- `add_rulings.py`: adds `- 2026-12-01 "<his words>" (record: "<title>")` to the details entry of every piece a
  2026-12-01 ruling entry tags (idempotent; `--apply` writes).
- `census.py`: the before/after token census of every OLD spelling per file (its own regexes, not respell.py's);
  `census_reasons.tsv` lists the old spellings kept on purpose (keyed by file:line:span). `census.out`: its run.
- `predrespell1201_model.py`: checks P2RUN1201R, R1LOOP, ANSWERS1201, NAMEGRID1201, CENSUS1201, SUCCESSOR1201R
  (the docstring says each); plants s1..s6, one per check. Verdict: its last line; exit non-zero iff a check fails.
  Run from the worktree root: `PREDRESPELL1201_SUCCDIR=DIR timeout 15000 python3 -I -B <this dir>/predrespell1201_model.py`
  (DIR an existing EMPTY scratch directory); `PREDRESPELL1201_LIGHT=1` skips the successor; `..._READDUMP=1` reads
  DIR/predfold1201.out; `PREDRESPELL1201_SABOTAGE=sN` plants one fault.
- `answers_decl.tsv`: every mode-line answer new or gone since the branch point, declared (RUN, RESPELL, RENAMED,
  REMOVED, MOVED); R1LOOP reads a REFUTED row there if the printed line ever differs from libpcre2 (none now).
- `predrespell1201_succ_decl.tsv`: the successor's one red, declared verbatim with its reason.
- `predrespell1201_model.out` (the committed run, successor read from the dump of the full run),
  `predrespell1201_sabotage.out` (each plant fires exactly its check), `succ_dump/` (predfold1201.out, predfix116.out
  of the full run).

## Known limits

- The respell is the base files' printed programs; the details files keep the old spellings (the record of runs).
- The successor chain (predfold1201 -> predfix116 -> ... 30 models) stops at a load-time READ of a respelled
  program (a traceback); declared, not repaired: its readers belong to other lanes' files.
- P2RUN's rows are hand translations to python `re`; R1LOOP is libpcre2 10.46 through ../rxmodel_evidence/pcre2h.py.

Lane files are historical after merge; never edited then.
