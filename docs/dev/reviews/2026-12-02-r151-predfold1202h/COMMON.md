# COMMON — review r151, predfold1202h (DESIGN mode, LIGHT: 3 lenses)

Read this whole file first. You are a READ-ONLY critic of the predicate-language DESIGN documents (pcrec's
[COND-FAMILY]; design only, no code implements it).

## Scope mandate (binding)
- Touch ONLY the pcrec and pcrec-bench repositories, and write ONLY under your own lens directory
  `/var/tmp/pcrec-pcrec/scratch/crit-predfold1202h/<lens>/` (scratch scripts, outputs) plus APPENDS to your
  pre-created findings file. No edits to any repository, no commits, never `make`, no box jobs, never `cd` into
  another tree in a chained command (use absolute paths, `git -C`, or a `( cd X && ... )` subshell). Python with `-I`.
  Never `rm -rf`. Never kill a process you did not start.
- Everything under `R/` is INPUT (read-only). Do not run the evidence models (their verdicts are given below).
- Your `<lens>_deliver.txt` file is an INPUT, never written.

## Subject (frozen)
- Branch lane/pred-rev28 at `800952eec` (the fold lane predfold1202h merged at `fa8694bf9`; `800952eec` adds a
  journal line only). The fold's CUT is `c66447a16`. The record (COND-FAMILY.md) is UNCHANGED between the cut and the
  freeze. main is `ef30dacf0` (the documents are design only; no build tree).
- Frozen read-only copies (USE THESE): `/var/tmp/pcrec-pcrec/scratch/crit-predfold1202h/R/subject/`
  - `core.md library.md parked.md core_details.md library_details.md parked_details.md` (at the freeze).
  - `fold.diff` — the documents, cut `c66447a16` -> `fa8694bf9` (the whole fold).
  - `COND-FAMILY.freeze.md` — the RECORD of the owner's words at the freeze.
- A shared no-checkout git clone at the freeze: `R/clone` (HEAD detached at 800952eec; denied files removed). Use
  `git -C /var/tmp/pcrec-pcrec/scratch/crit-predfold1202h/R/clone show <commit>:<path>` for older versions. The fold's
  evidence is `R/clone/docs/dev/lanes/predfold1202h_evidence/` (READ it; do not run it).
- Owner = Frank ("he"/"his words"). The predicate manager writes the record and the readings ("the manager's reading").

## Record entries folded (read each WHOLE in COND-FAMILY.freeze.md; grep the heading)
From "### 2026-12-02 OWNER RULING — rx-skip-scope: (a) ..." through "### 2026-12-02 OWNER RULING —
namespace-construction: (a) now (a file per namespace, re-exported); (b) probably later" (the LAST entry of the record;
six entries: rx-skip-scope; bare-label-pattern; bare-label-clash; MANAGER "bare labels are effectively subroutine
calls" (three readings); own-name recursion (under construction, replacing reading (2)); namespace-construction).
Also folded: review r150 RULING-9, a DOC fix: "the label's domain" at first use in domain-context's sentence
(core/conditions/form/optional-general). Context entries just before the range (already folded EARLIER, not this
fold's): point-scope (confined), "point-scope applied to `|`", colon-lexing, the skip-fail idiom, "Log idea."

## Evidence verdict (coordinator re-run at the freeze; a model's exit code is not evidence, its LAST LINE is)
- `predfold1202h_model.py` (chain head): `predfold1202h_model: 12 checks, 0 failed` (identical to the committed
  `predfold1202h_model.out`). It re-runs predfix150_model, whose own last line is "16 checks, 3 failed (SUCC150,
  RXSKIP150, HELD150)", each FAIL declared in `predfold1202h_succ_decl.tsv` with a reason.
- `python3 -I scripts/pred_doc_lint.py` at the freeze: "checks passed 13117, failed 0".
- The model's sabotage switch is `PREDFOLD1202H_SABOTAGE=sN` (plants on document text in memory). No lens plants this
  round; you may READ its plants and ask whether each check could fail.

## Running regexes
`/var/tmp/pcrec-pcrec/scratch/crit-predfold1202h/R/kit/pcre2h.py` is a ctypes harness on the installed libpcre2-8
(10.46): `import sys; sys.path.insert(0, '/var/tmp/pcrec-pcrec/scratch/crit-predfold1202h/R/kit'); import pcre2h as P;
rx = P.Pcre(r'...')`; `rx.whole(s)` (ANCHORED|ENDANCHORED), `rx.search(s)` -> (start, end, groups) or None,
`rx.findall(s)` -> [(i, j, groups)]. It ORs in BASE_OPTS = NO_AUTO_POSSESS 0x4000 | NO_START_OPTIMIZE 0x10000 |
NO_DOTSTAR_ANCHOR; use those for backtracking-control lines (`(*SKIP)`, `::`); python3 -I `re` otherwise (it has no
`(*SKIP)` and no `(?&x)` recursion: use libpcre2 for subroutine calls/recursion). Run python from a neutral cwd (your
lens dir). Pass patterns in single quotes or via a file. Modes: WHOLE value, SEARCHED (first match), FIND-ALL; a
find-all ARGUMENT place (`contains`/`occurrences`/`records`) is a mode of its own where you test one.

## Pieces you will need (quote the subject, never paraphrase)
lib/builtin/pattern (library.md), lib/builtin/export and lib/builtin/import, core/modules/map, core/modules/default-set,
core/values/reads, core/labels/backreferences, core/labels/flow, core/patterns/literals (the "Rx text" lines),
core/patterns/no-go-back, core/diagnostics/warnings and the errors index, core/conditions/form/optional-general;
parked.md's namespace / sub-namespace and atomic ideas. Each piece's rulings, readings and history are in the
`_details.md` entry with the same tag.

## Denylist (excluded from EVERY read, diff and grep)
docs/dev/lanes/predfold1202h_report.md, docs/dev/lanes/predfold1202h_rulings.md,
docs/dev/lanes/predfold1202h_deliver.txt, docs/dev/pred/journal.md, docs/dev/pred/wake.md, docs/dev/pred/owner.md,
docs/dev/pred/to_main.md, every docs/dev/reviews/ file of 2026-12-02 (`2026-12-02-*`), /var/tmp/pcrec-pcrec/scratch/pred/,
every OTHER `/var/tmp/pcrec-pcrec/scratch/crit-*` round directory, git log bodies beyond subject lines, job logs, other
worktrees, the box queue, this round's `.coord/` directory and the other lenses' directories. These are removed from
R/clone already; for a git grep against a commit add
`-- . ':!docs/dev/lanes/predfold1202h_*.md' ':!docs/dev/lanes/predfold1202h_deliver.txt' ':!docs/dev/pred/journal.md'
':!docs/dev/pred/wake.md' ':!docs/dev/pred/owner.md' ':!docs/dev/pred/to_main.md' ':!docs/dev/reviews/2026-12-02-*'`.

## Division of labour (one lens per root concept)
- RULING alone verifies the owner's quotes word for word against the record, and owns the FOLD CENSUS of stale PROSE
  (any remaining text saying a label-only bare name in pattern position is an error / needs `pattern(x)`, that
  recursion or own-name use is an error or unstated, that `::`/`(*SKIP)` placement in rx text is open).
- EXAMPLES alone re-runs printed answer lines, and owns the RECLASSIFICATION census: every printed program in ALL six
  documents that uses a bare label name in pattern position (not only the diff's lines), re-derived under the new
  meaning, plus legality of each printed program.
- GENFORM owns reach (what else the four rulings touch), the general form and unlocks with triggers, and the two
  standing questions (sibling of a family; general form + unlocks). It may run small probes of its own claims.

## Output
Your findings file ALREADY EXISTS, pre-created with headings: APPEND to it (Edit, or `cat >>`); never overwrite it
with Write (the harness refuses a subagent's whole-file Write). Append each finding the moment you have it, one append
per finding, under `## Findings` (ABOVE `## PROBED-AND-HELD`). Each finding: id `<LENS>-n`, CONFIRMED (with a repro:
input, command, observed vs expected; or the quoted lines) or SUSPECTED (what would confirm it), severity (answer /
doc / design / maintenance), effort, blast radius, file + piece tag/section (never a line number of plan.md). A finding
against a ruled entry cites it and argues, or drops. End with `## PROBED-AND-HELD` (with case counts), state the
MINIMUM WITNESS LENGTH your pool reached, then the last line `CRITIC COMPLETE`. Then run
`/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-predfold1202h --deliver
/var/tmp/pcrec-pcrec/scratch/crit-predfold1202h/<lens>_deliver.txt <lens>` (it PASSES only on "lanecheck: DONE rc=0").
Final reply at most 150 words; a failed final reply is EXPECTED for a nested agent and needs no escalation: the
CRITIC COMPLETE line is the delivery.
