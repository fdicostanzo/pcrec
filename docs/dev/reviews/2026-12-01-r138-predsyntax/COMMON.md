# COMMON brief: critic round r138 "predsyntax" (design mode), the predicate language's SYNTAX review

Read this whole file first. Then your own lens prompt (given at launch).

## Scope mandate (binding)
- Touch only the pcrec and pcrec-bench repositories, and write ONLY under your own lens directory
  `/var/tmp/pcrec-pcrec/scratch/crit-predsyntax/<lens>/` (scratch scripts there too). No edits to either repo,
  no commits, no `make`, no other directories anywhere. You are READ-ONLY on everything else.
- Never `cd` into a worktree in a chained command; use absolute paths. Kill only with `scripts/safekill PID`;
  never `pgrep -f` / `pkill -f`. A PCRE2 source fact only via a pcre2-reader agent (you should not need one).
- Run any regex match claim with `python3 -I` and the `re` module (or mark it "hand-worked"). Python run from
  your lens dir with `-I`.

## The subject (frozen)
- Branch lane/pred-rev28 at commit 5070662899cf1ef1a68a795ecdef3ae3719015c8 (2026-12-01 14:36). Main's
  decisions.md is frozen at 29d1d81f9 for D193.
- READ THE READ-ONLY COPIES, not the repo: `/var/tmp/pcrec-pcrec/scratch/crit-predsyntax/R/subject/`
  - `core.md` (3462 lines, ~420 KB: read in parts, by section; `grep -n '^## \|^### '` lists the pieces),
    `library.md` (993 lines), `parked.md` (505 lines): the CURRENT definition (base files).
  - `core_details.md`, `library_details.md`, `parked_details.md`: per-piece history, the owner's quotes
    (`rulings:` items), rejected candidates, readings. Use them to find a spelling's ORIGIN, not as the definition.
  - `doc_format.md`: the documents' format (piece heading `### name [tag] status date`, statement line, fields).
    Statuses: `ruled` (owner ruled), `principle`, `reading` (the manager's/draft's, not ruled), `open <slug>`,
    `under-construction`, `parked`.
  - `COND-FAMILY.md`: THE RECORD, the owner's words, one chronological log; each entry has a `Class:` line
    (RULING / LEAN / PROPOSAL / DISCUSSION / REQUEST / manager's reading ...). The only source of rulings.
  - `record_after_fold.md`: the record's entries written AFTER the documents were last folded (core.md last
    changed at 956d4c055, 2026-11-30 14:19): record lines 13639-14177. Spellings these entries introduce or
    change are in scope but NOT yet in the documents.
  - A runnable read-only tree for the lint: `R/tree/` (`python3 -I /home/pcrec/projects/pcrec/scripts/pred_doc_lint.py --root /var/tmp/pcrec-pcrec/scratch/crit-predsyntax/R/tree`, read-only use).
- Piece tags (`core/holes/class`) are the citation unit: cite every spelling as `file.md:LINE [tag]`.

## The owner's request (verbatim, record entry "2026-12-01 OWNER, a REQUEST: a SYNTAX review for consistency and simplicity")
"We've been building the language incrementally and, as the semantics review you did before, I want to review the
syntax for consistency and simplicity. I'd want to know if there are exceptions or inconsistent anomalies that snuck
in. Some might be ok but we should know about them. Avoid "it spells like this most of the time except in this
circumstance" which should be reviewed"

This is a SYNTAX review. Meaning is in scope ONLY where one spelling carries two meanings, or two spellings carry one.
Do not re-litigate semantics.

## What counts as an anomaly (the owner's list, as the launcher gave it)
- a rule "spelled X, except in circumstance C";
- two spellings for one meaning;
- one spelling with two meanings (by position or context);
- a delimiter, operator, sigil or keyword that behaves differently in one place;
- inconsistent naming (call-form names, warning names, option names, case and separator conventions);
- precedence surprises;
- a construct legal in one position and not in a similar one with no stated reason.

## Two facts every lens must hold
1. core.md [core/spellings/placeholders] (ruled 2026-11-22), its statement verbatim: "Every spelling in these
   documents is a placeholder, settled together in one spellings review; the table names each thing to spell and
   where its meaning is." This round IS that spellings review's first inventory. Placeholders are reviewed too,
   LABELLED placeholder. Read that piece's table (core.md, section `## Spellings`, near the end) early.
2. main's decisions.md D193 addendum 4 (Frank, 2026-11-10), verbatim: "syntax is not settled. The spellings in this
   entry and its addenda (`=~`, `&`, labels, `let`, `? :`) are placeholders from the owner's examples; D193 rules
   MEANINGS only (e.g. addendum 3: a predicate's regex test is an unanchored search with `^`/`$` bound to the label,
   whatever it ends up spelled). PCRE2's own constructs (`(*scan_substring:...)`, `(*sr:...)`) keep PCRE2's syntax.
   Our predicate/label syntax is a later design step of its own."
   So: text INSIDE an rx literal `/.../` is PCRE and must stay exactly PCRE: a principled boundary. An anomaly
   that exists because PCRE text is kept verbatim is PRINCIPLED (say so); an anomaly in the language's OWN
   spellings is the review's real target.
Distinguish clearly what the OWNER RULED (a record entry whose Class is RULING) from what a lane or the manager
wrote (status `reading`, a "manager's" spelling, a respelling, "his spelling lean, respelled").

## Rules for printed programs
Every program you print must be legal predicate language as the documents define it. Inside `${...}` an rx is written
`/.../`. A program you print to show an anomaly that is ILLEGAL by design is marked `(illegal: <the rule>)`.

## Denylist (do not open, grep or list)
- `/var/tmp/pcrec-pcrec/scratch/crit-predconsist/` and any earlier review draft or filed review of the predicate
  documents' consistency (`docs/dev/reviews/*predconsist*`, `docs/dev/reviews/*r117*`);
- lane reports `docs/dev/lanes/pred*_report.md`, `docs/dev/lanes/pred*_deliver.txt`;
- `git log` bodies beyond subject lines; other worktrees (including worktrees/pred: use R/subject/); the box queue;
- this round's `.coord/` directory and every OTHER lens's directory under the round dir.
You should need nothing outside R/subject/ and R/tree/.

## Ownership of overlapping topics (do not duplicate)
- Owner quotes are verified WORD FOR WORD against the record by the RUL lens only; the others cite quotes as they
  find them in the documents and do not re-check them.
- The per-MARK analysis (what `=`, `_`, `.`, `:`, `$`, `@`, `!`, `~`, `^`, `?`, `( )`, `[ ]`, `{ }`, `,` each mean
  in every place, and the one rule per mark) is the MARK lens's. The inventory lenses list constructs and their
  spellings with counts and flag multiplicity; they do not write the per-mark rule.
- Exception-shaped SENTENCES ("except", "unless", ...) are the EXC lens's.
- The record's post-fold entries (record_after_fold.md) are the RUL lens's to place; other lenses ignore them.

## Output format (binding)
- Your findings file ALREADY EXISTS (pre-created with headings): `/var/tmp/pcrec-pcrec/scratch/crit-predsyntax/<lens>/findings.md`.
  APPEND to it (Edit tool, or a shell `cat >> file <<'EOF'`); NEVER overwrite it with Write (the harness refuses a
  subagent's whole-file Write and the file stays empty).
- Append each finding THE MOMENT you have it, one append per finding, under `## Findings` (ABOVE
  `## PROBED-AND-HELD`; use Edit to insert above that heading, or keep a list and insert in batches of at most 3).
- Each finding:
  ```
  ### <LENS>-n  <one-line anomaly>
  - kind: except-rule | two-spellings-one-meaning | one-spelling-two-meanings | mark-behaves-differently |
          naming | precedence | position-legality | other
  - spellings: each quoted exactly, with `file.md:LINE [tag]` (and the piece's status)
  - origin: the record entry that put it there (title, quoted words) and its Class; or "manager's / lane's
            reading" (status reading, a respelling); or "placeholder (core/spellings/placeholders; D193 add. 4)";
            or "PCRE text (principled boundary)"; or "not found"
  - principled or accidental: with the stated reason if there is one (quote it)
  - simplest general rule that removes it, and what that rule would change (which spellings move, which pieces)
  - status: CONFIRMED (the quotes are in the files at those lines) | SUSPECTED (what would confirm it)
  - severity: design (a real anomaly) | doc (a doc-text inconsistency between pieces that the record already decides)
  - owner question? yes/no; if yes a bold plain-word slug, e.g. **underscore-roles**
  ```
- End the file with `## PROBED-AND-HELD`: constructs / marks / sentences you checked and found CONSISTENT, with
  counts (e.g. "`:=` 214 occurrences, one meaning"). State the population you covered (which files, which sections),
  and anything you did NOT cover.
- The LAST line you write is `CRITIC COMPLETE <lens>`.
- Then run: `/home/pcrec/projects/pcrec/scripts/lanecheck --dir /var/tmp/pcrec-pcrec/scratch/crit-predsyntax --deliver /var/tmp/pcrec-pcrec/scratch/crit-predsyntax/<lens>/deliver.txt <lens>`
  and end only when it prints `lanecheck: DONE rc=0` (it prints `DONE rc=1` on a failure; fix and re-run).
  The deliver file is an INPUT: never edit it.
- Your final reply: at most 150 words. A failed final reply is EXPECTED for a nested agent and needs no escalation:
  the CRITIC COMPLETE line in your file is the delivery.
- Work in passes and write as you go; a long read without writing is the main way critics fail.
