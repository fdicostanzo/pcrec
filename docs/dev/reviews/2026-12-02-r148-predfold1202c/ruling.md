# r148 predfold1202c — lens ruling

## Findings

### RULING-1 — the domain bullet marks the manager's two extensions "Ruled"
CONFIRMED (read). Severity: doc (provenance overclaim). Effort: one line. Blast radius: core.md optional-entry; the
details reading line is already correct. Site: R/subject/core.md:1766-1768 (core/conditions/form/optional-entry).
The absent-domain question (record "2026-12-02 OWNER RULING — absent-domain: (a), the values the label really takes in
the pattern") put exactly two options: (a) "the values the label holds in some match of the pattern, conditions
excluded" vs (b) "the group read alone". His "set (a)" rules that clause and "not its group read alone". The bullet now
opens "Ruled (absent-domain):" over the WHOLE sentence, which also carries "a label of several groups, the values it
holds at the read; a label no match can set has none": neither was asked; both are the manager's reading from lane
predfix142 (BASE text marked the whole bullet "the manager's reading"). The core_details reading line
(core_details.md:2224) correctly limits RULED to the asked clause. Fix: keep the two clauses marked "(the manager's
reading)" after "Ruled (absent-domain): ... not its group read alone;". The "So a group narrowed ..." sentence is a
derivation over printed runs (fine).

### RULING-2 — `eval`'s home moved to "its own module", beyond the SETTLED item and against core.md
CONFIRMED (fold.diff library.md hunk @@ -12,8). Severity: doc (a contract sentence moved by no ruling). Effort: one
clause. Blast radius: library.md header; core.md:3283; the coming eval fold. Site: R/subject/library.md:16.
BASE: "a member module of `pcrec` by its own name (`assert`, `math`, `json`, `eval`)". The SETTLED item (record
"2026-12-02 MANAGER — predfold1202b merged; ...") moves math, assert, json only. The fold rewrote eval's clause to
"`eval` its own module (lib/builtin/eval)", which drops "member module of `pcrec`": it now reads eval as OUTSIDE
`pcrec`. That (i) contradicts core.md:3283 "Every provided name lives in the standard module `pcrec`" (eval is on the
closed built-in list, a provided name); (ii) moves eval AWAY from the home the very next record entry settles
("2026-12-02 MANAGER — predfold1202c merged; `eval` settled into `pcrec`": "`eval` lives in `pcrec` too"). COMMON puts
eval's FOLD out of scope (not applying `pcrec.eval` is no finding); this is the opposite: the fold CHANGED eval's
stated home with no ruling. Minimum fix: keep the BASE wording for eval alone ("`eval` a member module of `pcrec` by its
own name (lib/builtin/eval)") until the eval lane folds `pcrec.eval`.

### RULING-3 — stale rulings item in core/modules/default-set: "their pieces keep `module: math` ... until that fold"
CONFIRMED (read). Severity: doc (fold census: stale present-tense text). Effort: one clause. Blast radius: one details
line. Site: R/subject/core_details.md:4204.
The rulings item citing "2026-12-02 MANAGER — predfold1202b merged; ..." still says "folded next (not by this lane:
their pieces keep `module: math`, `assert`, `json` until that fold)". This fold IS that fold (history line 4215 says
so); the pieces now read `module: pcrec.math|pcrec.assert|pcrec.json` (library.md:766, 822, 839, 1074). The
parenthetical is a statement about the current documents, not an owner quote, so it is census text the fold should have
changed (e.g. "folded by lane predfold1202c").

### RULING-4 — GENFORM-7 in parked/ideas/absent-set: a dropped word, a dropped home, and two unmarked additions
CONFIRMED (word diff, COMMON's verbatim GENFORM-7 vs R/subject/parked.md:557-567). Severity: doc. Effort: small.
Blast radius: the parked piece only (parked, defines nothing).
Word by word:
(a) Review: "One statement in core/conditions/defaults: "an absent part stands for a set D: ... the label's domain, and
with neither D is empty."" Piece: "One general form for an absent part: an absent part stands for a set D: ... the
label's domain (now ruled: absent-domain (a)), with neither D is empty." DROPPED "and" (unmarked); CHANGED the lead
"One statement in core/conditions/defaults" to "One general form for an absent part": the review's proposed HOME
(a statement in core/conditions/defaults) is lost; the details history says only "the general form". The inserted
"(now ruled: absent-domain (a))" is marked (a parenthesis) — held.
(b) ADDED, unmarked: "An entry holds when the label is present and in S, or absent and some member of D is in S" (the
D-entry semantics, not in GENFORM-7; it is the lane's statement, modelled by GENFORM1202C) and "Trigger: the first of
the unlocks below to meet its own trigger" (the piece's trigger, the lane's composition). Neither says "the lane's
reading" / "the manager's". The parked-file convention marks such text (parked.md:30 "(the manager's reading)").
(c) The quoted core line "A default outside the test's set reads exactly as no default" is a truncation of
core.md:1974 "... reads exactly as no default at every polarity." in quote marks, unmarked (nit).
Held: the three UNLOCK/TRIGGER lines are word-identical to the review with marked parenthetical pointers added; "It
makes three facts one ... (they become derived)" is reworded "The three facts it makes one (each then derived)" with
all three facts present (rephrase, not presented as a quote: nit only); the `every` line is carried as "The review also
lists ... (not applied here)" — correct per COMMON item 4.

### RULING-5 — the predfold1202c-merged MANAGER entry is cited at neither of its tags
CONFIRMED (read). Severity: doc/maintenance (record linkage). Effort: two rulings items. Blast radius: two details
entries; the next (eval) lane. Sites: R/subject/core_details.md core/modules/default-set rulings (4200-4204: last item
cites the predfold1202b entry); R/subject/library_details.md:200-208 lib/builtin/eval (rulings: empty; history ends
2026-11-19).
Entry "2026-12-02 MANAGER — predfold1202c merged; `eval` settled into `pcrec`", tags: `core/modules/default-set
lib/builtin/eval`. No rulings item or history line in either details entry names it (grep of the title over all six
documents: 0 hits). JUDGMENT (the brief asks which applies): COMMON puts this entry's CITATION in scope and only its fold
(eval into `pcrec`, the `every` line) out of scope, so the missing citation is a finding, not excused. Mitigation: the
entry was recorded AFTER this lane merged, so the lane could not cite it; the natural carrier is the eval fold, which
must cite it at BOTH tags. Check gap worth naming: the chain model's extractor finds uncited RULING entries only
(COMMON); a MANAGER entry's citation is checked nowhere unless hand-named (MODULE1202C hard-codes the predfold1202b
entry), so this omission would pass every gate.

### RULING-6 — optional-entry (and optional-general) status date not moved for the 2026-12-02 ruling
SUSPECTED (house precedent, not a written rule). Severity: doc. Effort: two heading dates + a history clause. Sites:
R/subject/core.md:1754 `[core/conditions/form/optional-entry]   ruled 2026-12-01`, core.md:1835
`[core/conditions/form/optional-general]   ruled 2026-12-01`.
absent-domain (2026-12-02, an OWNER RULING) tags both pieces and changes optional-entry's rule text (a reading became
"Ruled"; optional-general gained a "ruled (absent-domain)" bullet). Precedent in the same documents moves the status
date when a ruling changes a piece: optional-entry itself went 2026-11-23 -> 2026-12-01 when optional-general folded
(commit 704559d9a..64f3028aa range, `git log` on core.md); library_details.md:1156 "status date 2026-11-27" on one-path;
library_details.md:1116 "No rule changed, so the status date stays". The direct-fold history line (core_details.md
2236) says "no printed line moves" but is silent on the date. Confirm: the manager's rule on whether a ruling that
re-marks a reading as ruled moves the date; if yes, both dates to 2026-12-02.

### RULING-7 — optional-entry's STATEMENT still says "some value its group could match" (the (b) wording on a scan)
CONFIRMED (read). Severity: doc (nit). Site: R/subject/core.md:1755.
SCANNING the base reads heading + statement only (doc_format.md:75). The statement keeps optional-general's words
"some value its group could match", which absent-domain ruled to mean the label's DOMAIN in the pattern, "not its group
read alone". A scanner gets exactly the rejected (b) reading; the correction lives only in a body bullet. Either the
statement says "some value of its domain (the values it holds in the pattern)" or this is accepted as his words kept
(then say so). The optional-general statement (core.md:1836) quotes his ruling's phrase and its new bullet glosses it:
held there.

## PROBED-AND-HELD

- Owner quotes the fold ADDS, word for word vs the record (script over every `+` line of fold.diff, record body
  newline-joined): 4 quote items (absent-domain x3: core_details optional-entry, optional-general, parked_details
  absent-set; optional-general x1: parked_details absent-set): 4/4 verbatim, 0 dropped/added/changed words.
- "record:" title strings on added lines: 9/9 resolve exactly to a `### ` entry title (0 bad).
- Tag citations, absent-domain RULING (tags optional-general, optional-entry): cited 2/2 with his words verbatim.
  predfold1202b-merged MANAGER (tags optional-entry, optional-edges, lib/builtin/export, core/modules/default-set):
  cited 4/4 (rulings items; plus history at the four moved lib pieces and default-set). predfold1202c-merged: 0/2
  (RULING-5).
- GENFORM-7 word diff: 3/3 UNLOCK lines and 3/3 TRIGGER clauses word-identical (pointers added in marked parentheses);
  the `every` line carried and marked not applied; the piece marked parked ("parked, not a rule of the core", status
  `parked`, `modes: n/a (parked: ...)`); core.md's only mention is a pointer. Deviations: RULING-4.
- Math/assert/json move vs SETTLED: `module:` lines 4/4 moved (pcrec.math 1, pcrec.assert 2, pcrec.json 1); 0
  `module: math|assert|json` left; 0 `import("math"|"assert"|"json")` in the base files (library_details 1106/1109 are
  rejected/readings quoting the 2026-11-14 record: history, held); "member module of `pcrec` by its own name": 0 left
  (but see RULING-2 for what replaced it); no status date moved on the four lib pieces (a manager SETTLED item, no rule
  change: consistent with precedent). Nothing else moved: no `eval` module line, no import line, no answer line (the
  model's R2 + my read of the diff: 0 WHOLE/SEARCHED/FIND-ALL lines in fold.diff).
- Domain census: "the manager's reading, put to him as absent-domain" 0 left; "asked as absent-domain" only in a
  2026-12-02 predfix142 history line (history, held); no other domain sentence in core/library/parked marked a reading.
- Earlier rulings tagged with the same pieces: counting-family-home (tags lib/assert/assert; reading (b) "assert lives
  in pcrec") agrees with pcrec.assert; default-imports and "pcrec.rx ?" agree with the move; optional-general agrees
  with the folded domain. 0 disagreements (beyond RULING-2's eval vs core.md:3283).
- FREEZE DRIFT: the r149 entries (zero-count, sequence join/mark, source-terms-diagnostics) touch none of the folded
  sentences (titles + tags read): none found.
- Evidence check reach: DOMAIN1202C tests only the asked clause's presence, so it cannot fail on RULING-1's overclaim
  (a check that shares its source with the fold's sentence; noted, not a separate finding).
CRITIC COMPLETE
