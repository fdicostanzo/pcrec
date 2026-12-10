# CRITIC CLAIMSREC: r118 predfind1 (graph_form_findings.md)

## Findings

### CLAIMSREC-1  "predgraph1 leans 'a view only'" has no source
- status: CONFIRMED. Subject section 8.1, "Also carried" list: "The last one bears on property 5. predgraph1 leans "a view only"." predgraph1_report.md LIMITS table (line 197, row "evaluated text size") lists "(a) a view only: may be large, printed on request; (b) print the unevaluated spelling plus "evaluated"; (c) minimize, then use better elimination heuristics" as OPTIONS; that table has no lean column, and the report's only "leans" (line 223) is the and-edge-mark rule (b). grep -n -i 'lean' predgraph1_report.md gives only line 223. So the quoted "a view only" is an option's wording presented as the spike's lean.
- severity: doc
- effort: small ; blast radius: section 8.1, the owner's queue (property 5 contract-or-view question appears pre-leaned)
- where: subject section 8.1 (last bullets); predgraph1_report.md:197
- proposed disposition: FIX-NOW, say "lists (a) a view only first, no lean stated" or drop the lean

### CLAIMSREC-2  section 3 one-scope-rule row quotes the first form, not the form he said yes to
- status: CONFIRMED. Subject section 3 row "one-scope-rule: yes", said to: "everything written in a definition (...) ... explicit case flag." Record entry "2026-11-30 OWNER RULING — one-scope-rule" (COND-FAMILY.md ~13675-13690) gives that text as "as put to him", then states "restated in his terms after his first check" ("a literal takes the options of the file it is written in, as they stand where it is written. A binding, an argument, or a hole only moves the finished pattern. The one thing that reaches in from the use is an explicit case flag") and after his second check the flag is "applied to the finished pattern and never to the literals inside it"; and "Reading of the bare "yes" taken: yes to the rule as restated after both checks." The quoted words are real and exact; the subject omits that the yes was taken on the restated form. The column "a use only places it" fits both, but "his words" cell implies the yes attaches to the quoted sentence.
- severity: doc
- effort: small ; blast radius: section 3 only
- where: subject section 3 row 3; COND-FAMILY.md entry one-scope-rule ("Reading of the bare yes taken")
- proposed disposition: DOC, add one clause: "taken as yes to the restated rule (record)"

### CLAIMSREC-3  section 7 ".NET has no &/~ in its PCRE mode" has no source in literature.md or REFERENCES.md
- status: CONFIRMED (absence). Subject section 7, .NET row "departs": ".NET has no `&`/`~` in its PCRE mode". grep of literature.md and REFERENCES.md for lines with .NET and `&`/intersection/Boolean finds only the Saa19+ line (the predecessor SRM: "experimental intersection encoded via conditionals that clashed with conditional semantics and was never evaluated") and line 109 (Zhu25+ on finiteness). The [Mos23+] entries say nothing on &/~. The claim is inferred from "RE# is the only shipped engine with &, ~ and lookarounds" (literature.md:52,299), which is about the combination with lookarounds, not about NonBacktracking having no & or ~.
- severity: doc
- effort: small ; blast radius: section 7 row 2 (a reader main may repeat it to the owner)
- where: subject section 7 table row [Mos23+]; literature.md:58-62, 196
- proposed disposition: DOC, mark "(inferred from [Var25a+]'s 'only shipped engine' claim)" or cite

### CLAIMSREC-4  section 9.1 verbatim quote "minimal a+ is 3, .*a.{12} 8,193; conclusions unchanged" appears in no non-denied source
- status: CONFIRMED that the string is in no file under R/tree except the subject (grep -rn 'conclusions unchanged' R/tree: only graph_form_findings.md:649). Subject attributes it to "journal, 2026-11-30; predblow1 PREMISE". predblow1_report.md:23-28 supports "minimal is 3" and "Every conclusion ... survives" but says nothing of ".*a.{12} 8,193" as a corrected minimal count (8,193 appears at predblow1_report.md:195 only as `a.{12}` visited 4,524 of 8,193 states). So the quoted phrase's only source is the journal (denied to this lens), and the other cited source supports half of it. (Section 9 is outside this lens's listed sections, reported because COMMON asked.)
- severity: doc
- effort: small ; blast radius: section 9.1
- where: subject section 9.1 "built-vs-minimal slip"; predblow1_report.md:23-28
- proposed disposition: DOC, drop the quote marks or quote predblow1 PREMISE instead; note the journal is the quote's only source

## PROBED-AND-HELD

- Owner quotes against COND-FAMILY.md, word for word, under the named entry title with the stated class: section 1 (graph-form-order; the "any build of it goes through main (architecture note first)" sentence under the graph-form PROPOSAL; "Fully a spike..." under case-flag-by-spelling): 3 of 3. Section 2: 2.1 (six properties, PROPOSAL), 2.2 (shared form, PROPOSAL + QUESTION), 2.3 (GOAL, "Amended: ..."), 2.4 (OBSERVATION + QUESTION), 2.5 (graph-form-order, under the RULING entry), 2.6 (LEAN; also present verbatim in REQ-LOOKAROUND.md:76): 6 of 6 exact. Section 3 table: resolve-then-insert "yes" and lines 1, 2, 4 of the five (exact), the principle entry's two sentences (exact), one-scope-rule (exact, see CLAIMSREC-2 for scope), case-flag-by-spelling his words plus the "He said yes to" text (all five sentences, item by item: none dropped, added or reworded), graph-form-order, left-decides quote (core.md:99): 7 of 7 quotes exact.
- Titles cited as record entry titles: 12 distinct, all exist (grep of `^### 2026-11`); abbreviations are prefixes.
- D193 answers 1 and 2 quotes, D185 phrase, APPROACH.md section 2 (node list, "single program form"), manifesto section 2 exit list and front-end phrase, principles 6, 8, 9 names and text, cond_family.md section 3 M4/M10 and section 4 C3/C4, dfa_captures_research.md section 0 (heading "The answer in one page") recommendation quote, core.md principle names (all-dfa "STATED, NOT RULED", left-decides, core/filters/and "symmetric" sentence, lib/builtin/import mechanism in the 2026-11-25 entry), plan rows [ENG-TDFA] "unscheduled, a BIG FISH" and [ENG-LOOK] "selected by measurement" (the latter is a boilerplate next-line shared by 24 rows; true for ENG-LOOK): all match.
- Section 7: all 19 keys have a `### [key]` entry in REFERENCES.md (Var25a+, Var23+, Zhu24+, Zhu25+, Mos23+, MC24, SS14, BT22, Lau00, Tro19, GN12, GH14, RShir, DV17, Owe09+, Sta21+, RAdfa, Cox10, BP24); quoted phrases in literature.md: RE# section 7 "It is unclear how to support ...", SS14 "Operation ¬ effectively cancels ...", "high-nullability", RShir "may look very different (and potentially not practically readable by a human)", Mos23 section 3.7 linearity: all present; table content for RE#, MC24, SS14, BT22, GN12, GH14, Cox10, RAdfa matches; 254/817 characters match predgraph1_report.md:197.
- Section 8.1 attributions: and-edge-mark witness and option sets, predgraph2 "costs nothing extra in the product shape" (predgraph2_report.md:244), look-label lean (a) (:233), right-labels "an implementation choice, not language" (:235) and the "B's first whole path" proposal (:256), predblow1 STEERING items 1-6 text, OPEN list: match.
- Not checkable here: the journal (denied); the nested-quote classification wording in section 2.5 (a ruling entry carrying a question) is accurate to the entry title.

CRITIC COMPLETE
