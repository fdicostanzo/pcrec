# CRITIC CLAIMSNUM: r118 predfind1 (graph_form_findings.md)

## Findings

### CLAIMSNUM-1  §6.4 "x2.1-2.4 per JSONL row" is the STATES ratio, not the table ratio it is attached to
- status: CONFIRMED. Subject §6.4 "What it shows", Table size: "The product's table grows about x2.1-2.4 per JSONL row: 646,538 entries at k = 8." Table column (a) of the subject's own JSONL table: 1,638; 4,200; 10,850; 26,724; 63,418; 133,866; 305,546; 646,538. Successive ratios: 2.56, 2.58, 2.46, 2.37, 2.11, 2.28, 2.12 (range 2.11-2.58). The 2.1-2.4 range is the minimal-STATES ratio (63,150,350,786,1714,3618,8258,17474: 2.38, 2.33, 2.25, 2.18, 2.11, 2.28, 2.12).
- severity: doc
- effort: small ; blast radius: §6.4 reader quoting a growth rate for the table
- where: graph_form_findings.md §6.4; lockstep.out first FAMILY block
- proposed disposition: FIX-NOW, say "states about x2.1-2.4, table about x2.1-2.6 per row"

### CLAIMSNUM-2  §6.3 "No smaller machine exists for these languages" is true only of a single DFA; §6.4 (b) is a smaller machine for the same language
- status: CONFIRMED. §6.3: "No smaller machine exists for these languages. Any escape must change WHAT is materialized, not how it is minimized." The same language at k = 8 is held by the lockstep set (b): 461 states in total (11,224 table entries) against the product's 17,474 states (lockstep.out, JSONL k=8). The claim holds only for "no smaller single DFA" (which is just Moore minimality; REACH adds only that the dead-collapsed reachable product needs no minimization step). The population is also two families (JSONL stand-in, CONTAINS), 16 cases.
- severity: doc
- effort: small ; blast radius: §6.3 and §8.2 "Confirm..." bullet readers (an architect could read it as a lower bound on any form)
- where: graph_form_findings.md §6.3 last paragraph; lockstep.out REACH line
- proposed disposition: FIX-NOW, "No smaller single DFA exists"

### CLAIMSNUM-3  §6.1 rank 8 "any count in a search whose end nothing checks" = CONSTANT contradicts growth.out's own a{n} and a{n,} search rows
- status: CONFIRMED. §6.1 rank 8: "constant | loops; any count in a search whose end nothing checks"; rank 7 says "any single count" is linear. growth.out search minimal (s-min): a{n} n=4..64: 5, 9, 17, 33, 65 (linear); a{n,}: 5, 9, 17, 33, 65 (linear); only a{0,n} (1) and a{1,n} (2) are constant. The "constant" reading rests on pcrec's own forward machine (growth.out PCREC: a{n} forward=2 up to n=5000), a different machine from the prototype column the table header ("numbers from growth.out") implies. The wording is copied from predblow1_report.md "THE TROUBLE FORMS" 8 without the engine named.
- severity: doc
- effort: small ; blast radius: §6.1 (steering/size policy readers); main sizing a warning estimator
- where: graph_form_findings.md §6.1 rows 7-8; growth.out FAMILY a{n}, a{n,} (search s-min), PCREC rows
- proposed disposition: FIX-NOW, name which machine (prototype minimal search DFA vs pcrec forward machine) per row

### CLAIMSNUM-4  §5.1 counts built programs only; the refused share of each population is not stated
- status: CONFIRMED. §5.1 "predgraph1 DIFFERENTIAL 2, 83 programs, 7,553 subjects", "DIFFERENTIAL 3, 87 programs", "ROUND TRIP 2, 91 programs", "predgraph2: 504 programs". Sources: predgraph1_report.md line 163 "Of the 157 generated programs, 74 were refused (68 operand-context, 6 nested lookaround)"; pgraph_tests.out DIFF3 refused=67, ROUNDTRIP2 refused=64 (so 87 of 154, 91 of 155 built); ptags_tests.out refused: RX 47, AND 8, AND-LOOK 74, AND-ANCH 57 = 186 refused beside 504 built (27%). "0 mismatches" holds for the built 47-65% only; the unbuilt part is the operand-context refusal (which §5.2 names only for lookbehind/anchors-in-lookahead). A reader of "Proved (RUN)" does not learn that nearly half of the random `&` programs with lookarounds were refused, not tested.
- severity: doc
- effort: small ; blast radius: §5.1 readers (main sizing how much of the `&`+lookaround space is exercised)
- where: graph_form_findings.md §5.1 rows 3, 4, 5, 6; pgraph_tests.out DIFF2/DIFF3/ROUNDTRIP2 lines; ptags_tests.out lines 77, 79, 86, 93
- proposed disposition: FIX-NOW, add "(of N generated; M refused operand-context)" per cell

### CLAIMSNUM-5  §5.1 "Every check above has plants" is not true of predblow1's PREMISE
- status: CONFIRMED. §5.1: "Every check above has plants". predblow1_report.md WHAT WAS TESTED row PREMISE: its plant column reads "- (a re-run)"; growth.out's SABOTAGE MATRIX has 7 plants, none for PREMISE. lockstep's REACH is also an observation with no plant (it is labelled "observation, not a check" in lockstep.out), yet §8.2 builds a design hint on it ("A build that minimizes the OPERANDS first and keeps dead-collapse is therefore already minimal").
- severity: doc
- effort: small ; blast radius: §5.1 readers trusting plant coverage
- where: graph_form_findings.md §5.1 sentence before the plant list; §6.3; §8.2 "The cap before minimization"
- proposed disposition: DOC, "every check except PREMISE (a re-run) and REACH (an observation)"

### CLAIMSNUM-6  §6.4 "A realistic line set does not keep the lazy cache small" generalizes from 400 generator-made lines
- status: CONFIRMED (wording). The population stated is "400 seeded lines each" (JSONL 58,109 bytes from a generator whose rows 1-6 are a stand-in, §9.3 item 6; CONTAINS 9,007 bytes of random letters up to 40 long). lockstep.out has a 'easylines' plant showing the population was shaped to exercise every row. The 66% (11,540 of 17,474) and "every state but one" are properties of that generator; no real log was measured. The sentence's "realistic" and "every subset of rows can occur" are not measured conditions. The same applies to "JSONL lines rarely die before their end, because every row admits any member until the closing brace": the cause is the lane's reading (steps/byte print only to 2 decimals).
- severity: doc
- effort: small ; blast radius: §6.4, §8.2 lazy-cache question
- where: graph_form_findings.md §6.4 "Lazy product" and "Per-byte work" bullets; lockstep.out
- proposed disposition: FIX-NOW, "on these seeded lines"

### CLAIMSNUM-7  §6.5 comparison sentence and the "cap hit at n=14-15" juxtaposition are loosely stated
- status: CONFIRMED (nit). (a) §6.5 "at k = 7 it is 8,258 states; at k = 8 it is 17,474 ... Both are under 32,000 but over the computed-goto 10,000 at k = 8": 8,258 is under 10,000, so only k = 8 is over; "Both ... over" reads wrong. (b) §6.1 rank 1 puts "2^(n+1)" beside "pcrec's cap is hit at n=14-15": the prototype's minimal search count at n=14 is 32,768 (growth.out), already over 32,000, yet growth.out PCREC reports `a.{n} n=14 engine=dfa`; VM only from n=15. So the prototype count and pcrec's cap point differ by one n and the subject does not say pcrec's machine is differently built (the same open question as §6.5 `a.{n,}`). (c) The caps list omits PCREC_MAX_TABLE_ENTRIES 2,000,000 (limits.def:164), the cap a states x classes table like the 646,538 one is compared with. The caps listed (32,000 table not raisable; 10,000 goto raisable; 48,000,000; 30,000,000; 16 atoms) all match limits.def lines 163, 162, 165, 166, 415.
- severity: doc
- effort: small ; blast radius: §6.1, §6.5 readers
- where: graph_form_findings.md §6.1 rank 1, §6.5 "For comparison"; src/core/limits.def:162-166,415; growth.out PCREC a.{n}
- proposed disposition: DOC

### CLAIMSNUM-8  Journal-only sources (CONTEXT: journal denied to this critic)
- status: CONFIRMED as to sourcing. §6.3 cites the journal for "the six JSONL numbers 63..3,618": reproduced by lockstep.out CHECK PREMISE ([63,150,350,786,1714,3618]), so held. The Myhill-Nerode argument ("Every subset of satisfied rows is a distinct Myhill-Nerode class") has ONLY the journal as source; nothing in lockstep.out checks it (states grow x2.1-2.4 per row, not exactly x2; no per-subset class count is measured). The §9.1 quote "minimal a+ is 3, .*a.{12} 8,193; conclusions unchanged" matches growth.out PREMISE (a+ minimal 3; .*a.{12} built 8194, minimal 8193) and predblow1_report.md STATE AT HANDOFF, but the quoted string itself is the journal's.
- severity: doc
- effort: small ; blast radius: §6.3, §9.1 (a findings document handed to main citing a manager journal)
- where: graph_form_findings.md §6.3, §9.1
- proposed disposition: DOC, mark the Myhill-Nerode sentence "the manager's argument, not measured here"

### CLAIMSNUM-9  §5.1 premise re-run timings are uncommitted; quick-mode time equals the committed full-mode time
- status: SUSPECTED. §5.1: "predblow1's `growth.py quick` ends `RESULT: PASS` (186 s)"; "Logs are in scratch predfind1/premise/, not committed." The committed growth.out is the FULL run (header `quick=False`) and ends "elapsed 188 s". A quick mode taking 186 s against 188 s for the full run is odd (quick should be shorter); what would confirm: the coordinator's growth.py quick last line and elapsed.
- severity: doc
- effort: small ; blast radius: §5.1 premise claim
- where: graph_form_findings.md §5.1 "Premise re-runs"; growth.out line 1 and last lines
- proposed disposition: NOTED

### CLAIMSNUM-10  Small number qualifiers: capspike "registers max 6" is anchored only; predgraph2 F4 "about 2x"
- status: CONFIRMED (nit). §5.1 capspike F4 row: "anchored copy-free 730 of 730; unanchored 695 of 730; registers max 6": population_summary.txt gives "registers after fixed max 6" for ANCHORED; unanchored max 19 (COSTS, UNANCHORED). §6.2: "tags on the LEFT (F4 family): linear, about 2x untagged": ptags_tests.out F4 tagged/untagged = 7/5, 11/7, 15/9, 19/11, 23/13 = 1.40, 1.57, 1.67, 1.73, 1.77 (slope 4 against 2 per n; the ratio only tends to 2). Copied from predgraph2_report.md line 208 ("about twice").
- severity: doc
- effort: small ; blast radius: §5.1, §6.2
- where: graph_form_findings.md §5.1, §6.2; population_summary.txt; ptags_tests.out GROWTH F4
- proposed disposition: DOC


## PROBED-AND-HELD


- JSONL table (a)(b)(c) steps columns: 8 rows x 6 cells, all match lockstep.out; CONTAINS table 3 rows x 8 cells match; "fail ONLY on operand k" 73,69,38,29,17,21,14 match; seeds, bytes, longest-line match; 58x (646,538/11,224 = 57.6), 66% (11,540/17,474 = 66.04%), 2,570 vs 72, 256/257, 2^k+1 all match.
- §6.3 table 63..3,618 matches lockstep.out PREMISE; "16 of 16" REACH matches.
- §5.1: 32/32 RULED, 316 patterns / 30,652 / 30,070 / 28,906, 83/7,553/2,548, 87/7,743, 91/8,281, 14 plants/16 families, 504 programs / 20,664 subjects (4,223+7,052+4,346+5,043), 15 plants / 54 families (55 '<-' lines less header), 7 of 7, 5 of 5, capspike 730/815, 751,945, 454/730, 695/730, 53-309, 265 DFAs, 26 patterns, 37 families, 6,400 runs, 14 pairs: all match.
- §6.1 ranks 1-7 numbers (2^(n+1), 9/33/513/32769, 4/16/256, 2^(n+1)+1, 3x2^n, 18 vs 262,145, numeric hole built 12..10,002 minimal 4..7, n^2+2 ~ n^2, a{1,3} vs a+ = 2, a{1,100} 102 vs 3) match growth.out (rank 6 independent counts is n(n+1)+1 measured).
- §6.2 capspike F5 (median 1.00, p90 2.00, 454/730, p90 2.25, 513 vs 11), predblow1 CAPTURES (12/48/768, 28/112/1792, 68/437/11684, x2.3, 0-copy rows), predgraph2 F2/F6 rows match.
- §6.5 caps vs limits.def (5 of 5), a.{n} DFA to 14 / VM 15, (a|b)*a(a|b){n} VM at 14, a.{n,} n=16 refusal, 10-state forward at n=8 match growth.out.
- §9.1 IndexError reproduced: `(?s:.)*` -> 2 states, acc [True, True], d.minimize() raises IndexError "list assignment index out of range". Built-vs-minimal numbers match growth.out PREMISE. Plants of lockstep not re-run (coordinator re-ran main modes).
- §8.2 "already minimal on these families" follows from REACH on 16 cases, population stated (see CLAIMSNUM-5 for its no-plant status).

CRITIC COMPLETE
