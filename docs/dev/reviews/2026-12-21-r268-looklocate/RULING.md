# CRITIC RULING: looklocate (r268)

## Findings

### RULING-1: D160 already rules the table's home, form and acceptance floor, and the note never cites it
CONFIRMED (`grep -n D160 look_locate_arch.md`: 0 hits; decisions.md:9443-9451). Severity: design. Effort S (note), M (table). Blast radius: S10, question 4, "must decide" 7, REQ-OPEN.
- D160 (Frank, 2026-10-11): the default utf8 prior is "AUTHORED", script-neutral, and IS "the `cpfreq ... when utf8 via encode-utf8` block in `src/findings/default.rxt`". The note proposes a `freq` block, says only "a `cpfreq` block cannot express the chosen rule", and does not say this changes a ruled form. The file (default.rxt) agrees with D160.
- D160 add. 1: "The build's acceptance floor is misc.md §3.1's stops table", with the shape rate(2-byte lead) > rate(continuation) > rate(4-byte lead). `u8g2s30` has the opposite 4-byte order: row f0 = 191,828,831,445 against row 80 = 10,012,585,923 and 9f = 13,941,330,235.
- Observed (kit/pc.sh base utf8 "T30"): `😀` still searches 0x80 (128), and `😀{2,4}` still searches 128. Floor (misc.md §3.1, column fo20): both must move to F0, 14,582 -> 2,638 and 12,027 -> 2,638 stops. `Straße`, `@é`, `user@例え.jp` and `(?i)abc` do move as the floor wants.
- So the owner's later choice (fixed 30%, 2026-12-15) and D160 add. 1's floor disagree on 2 of the 6 cells the prior was meant to fix. REQ-OPEN's "can change the NUMBERS, not where the table lives" hides this.
FIX: add D160 + add. 1 and row [U8-PICK] (parked under D160) to Requirements; state that `freq` amends D160's form and why; hand the design the 2 failing floor cells. Whether the 2026-12-15 choice supersedes the floor needs a recorded ruling.

### RULING-2: RM-1 stores a second run fact; D191.3 forbids that, and the note omits D191.3
CONFIRMED (decisions.md D191 item 3; the note cites only D191.2). Severity: design. Effort M. Blast radius: S3, S13, RM-1, RM-2, Seams row 1, "a run fact with two statements".
- D191.3: "a run outside the match is ONE run value, every reader raised together, never a second wider fact". RM-1: "the walk stores BOTH the best consumed run and the wide (BACK) run", and `run_pin` then reads one while the landmark reads the other.
- The record shows this rule being missed once already: plan_row_bodies/REQ-LOOKAROUND.md (2026-11-18) logs as "THE MANAGER'S ERROR" that nobody "read D191.3 against it".
- The stated need for the second run is weaker than claimed. The note says `run_pin` needs the CONSUMED run (`((?<=foo)bar)`). With the wide run (kit/pcrec-wide, `--emit-facts`) the one run is `666f6f626172` and `run_pin` is `0:3+3`: a sub-stretch of ONE run already carries it.
FIX: cite D191.3. Prefer one run value plus its consumed extent, with machine-dependent readers slicing it; if two candidates must survive the walk, say why this is not a "second wider fact", or put it to the owner as an amendment.

### RULING-3: "the wide run contains the narrow one, so no cost choice is left" is false when the best consumed run is not at the head
CONFIRMED. Severity: speed / design. Effort S. Blast radius: "The general form", RM-2's rows. (Structure of the choice belongs to AGGREGATION; reported because it is the note's ground for retiring D191 add. 3.)
`(?<=abcdefgh)c.{0,3}fo`, T: default states `666f@0`; `--engine=vm` states `616263646566676863@1` (the lookbehind plus `c`), which does not contain `fo`. BACK is lookbehind + HEAD, so against a later run it is still a choice between two runs.
FIX: limit the sentence to runs that start at the match start; keep a declared cost row for the rest.

### RULING-4: S1's rule is D191 addendum 3, a recorded COST ruling with un-do triggers; the note calls it expired on soundness grounds
CONFIRMED (decisions.md D191 item 7; req.c comment above `rb_top_back_displaces`). Severity: design. Effort S. Blast radius: finding 2, RM-2, the family table.
- The note: the rule "protects against a forward re-entry at K < 0, which is unsound". The code says "a cost choice, never an answer": the scan already declines that re-entry (S4); the rule stops BACK displacing a landmark whose re-entry works.
- Addendum 3 names what undoes it: [L3-CONS-REENTRY] or [L3-BYTE-LANDMARK-WIN], "each re-measured against the base it then has". The code comment adds "a primed fact-HOLDS bench cell whose BACK run was refused and that loses for want of it". The note names no such cell. `(?<=é)x` is not one: with the 30% table the wide run costs 3.95 G against 3.74 G.
- [L3-BYTE-LANDMARK-WIN] is called "absorbed", but its row records a x4.4 LOSS on `qz`-dense text beside the x6 win. That is a D186 regime, not an absorbed item.
FIX: cite addendum 3, restate finding 2 as "the cost reason is gone where a primed machine re-enters", and carry the re-measure condition and the x4.4 cell into "must decide" 9.

### RULING-5: the order puts the remodels before the census; the owner's order is census first
CONFIRMED (D191 add. 1 and add. 2). Severity: design. Effort S. Blast radius: question 5, Remodels.
Add. 2: "Order per unit: the fail-fast census (addendum 1), then the remodel commits, then the feature; a unit stopped at its census lands none." The note's question 5 lists RM-1, RM-2, then the span unit, and puts the census only in "must decide" 3 ("if it is small, the span unit stops"). RM-1 deletes nothing alone ("it exists for RM-2"), so a stopped span unit would strand it.
FIX: make the primed + fresh-start census step 0 of question 5, ahead of RM-1; say the go briefing lists RM-1 and RM-2 (add. 2).

### RULING-6: D212 addendum 5 is read without its condition
CONFIRMED (D212 add. 5). Severity: doc. Effort S. Blast radius: TREE line, Requirements row 1, loss-stays.
The acceptance is "on that condition": "if the reach-dense cells timed on 2026-12-22 show nothing new". The note says "the owner lands it first" and "unit 4 lands with its loss". The rest of the D212 reading is right: hold (add. 1), exception, order after unit 4, `(?<=é)x` as test case, go asked on the reviewed design. That the follow-up is an exception to the hold is the MANAGER'S reading ("Read as"); the note's row "to which addendum 5 is read as an exception" should say whose.
The note's finding 3 is right that "temporary" fails. Add. 5 also says "no narrowing is built", a ruling made on that failed premise.
FIX: state the condition; mark the reading as the manager's; say that "no narrowing" rests on the same premise.

### RULING-7: "loss-stays" is a real open question, but it leaves out what unit 4 gains and three choices the record offers
CONFIRMED (RULING/d.c, `perf stat -e instructions:u`, 200 searches of 1 MiB, one run, a sign only). Severity: design. Effort S. Blast radius: the owner question and "The loss, measured".

| `(?<=é)x`, utf8 | half `x`, no `é` | half `é`, no `x` | `é` and `x`, never adjacent | many `é`, rare `x` |
|---|---:|---:|---:|---:|
| unit 4's context off (`--memfn=no-pres-ctx`) | 0.088 G | 0.052 G | 2.064 G | 2.060 G |
| T | 3.743 G | 0.052 G | 0.937 G | 0.047 G |
| T + u8t0, no wide run | 0.088 G | 2.863 G | 2.064 G | 2.071 G |
| T + u8t0 + wide run (vm) | 0.088 G | 2.078 G | 1.042 G | 1.049 G |

(a) The note's two texts are exactly the two where the old code is already cheap, so unit 4 looks like pure loss. On the other two it is 2.2 and 44 times LESS work. The owner needs both sides. D212 add. 5 also records the bench's own utf8 subjects at x0.21 to x1.11, which the note omits.
(b) Missing choices: (i) a caller cure already ruled public, `--memfn=no-pres-ctx` (D212 add. 3), which restores 0.088 G; the note names only `--analysis`. (ii) Narrow unit 4 for this case: D186's normal answer, which D212 requires to be DISCUSSED and which add. 5 declined only because the loss was temporary; it gives back the gains above. (iii) The kit's multi-position byte-set find, R-53, "built scalar FIRST" for a search restarting on a frequent byte (D210).
(c) "Search all of `éx`" costs 5.6% MORE here (3.952 against 3.743 G; the note's own table has 3.949), so "The same text costs the same" is wrong in the follow-up's disfavour.
(d) The u8t0 table ALONE searches 0xC3 and removes this loss; the note's row credits table + wide run. All four shares of the chosen rule (2, 10, 30, 50%) rate `x` below 0xC3 (u8bench_report.md), and 2, 30 and 50 measured identical: no share choice helps. Say so.
(e) x44 (the note) against x25 (D212 add. 5) for one loss: different synthetic texts; reconcile, or he sees two numbers.
FIX: rewrite the question with one gain row, the three choices, and one ratio with its text named. The leaning survives.

### RULING-8: an owner paraphrase is printed as a quote
CONFIRMED (plan.md [UTF8-RATE], ruling `utf8-weighting`). Severity: doc. Effort S. Blast radius: loss-stays.
"accept some losses; users can analyze their own text" is the filer's parenthesis in the plan row ("the bench stays generic (accept some losses; ...)"), outside that row's quotation marks. The note quotes it as his recorded words and leans on it.
FIX: drop the quotation marks and say "the row records".

### RULING-9: the off switch the owner attached to the utf8-weighting ruling is not in the note
CONFIRMED (same ruling: "Use one of the optimization flags you freed up to turn it off"; "internal key first; a public deny bit if it ships as default"). Severity: design. Effort S. Blast radius: S10, "must decide" 7 and 8, D195.
The words were said of the pattern-raise form, later dropped for the fixed table, so whether they still bind is not settled; the note quotes half ("internal key first") and omits the deny half. It matters: once `default` serves utf8, naming another analysis cannot reach NONE, because the chain ends in `default`. Neither a caller nor a test could get today's behaviour back.
FIX: add the deny to "must decide" 7 with D195 (caller effect: it can be slower), and answer 8 (how tests reach NONE) with the same switch.

### RULING-10: finding F-1 is already on record, NOTED with a trigger
CONFIRMED (plan.md [L3-BOUNDED-RUN-REFINE]). Severity: doc. Effort S. Blast radius: S5, F-1, "must decide" 4.
That row: "NOTED by review r66 EMIT-1: bounded one-byte consumed bests with no handoff (`(?<=foo)b`, `(?<=foo)[bc]`) block BACK too; the same shape, trigger unchanged". The note presents `(?<=foo)[ab]` as new and omits the row from its family table. `(?<=foo)[bc]` states no run on T by default and `666f6f62` under vm: the defect is real.
FIX: cite the row, say RM-2 closes or narrows it, and check its byte/utf8 asymmetry cases (`(?<=a)(b)\1x`).

### RULING-11 (NOTE): smaller omissions
CONFIRMED by grep. Severity: doc. Effort S. (a) K189 / D206 add. 5: the table's recorded job is to stop a lookbehind scanning the shared LEAD byte 0xC3, and the 30% table does that; the note never says so. (b) D186 add. 3: on a blind compile the default table states no REGIME, so kit regime rows do not read it; S11/S12's "every kit pick" needs that exception. (c) plan [UTF8-RATE] says "designed together with [LOOK-LOCATE]": finding 4 must say "landed and measured apart, designed together". (d) D207: moved picks are no `abi` step, but D160 says "an abi event when built"; the design must say which holds for the `FINDINGS` stamp.

## PROBED-AND-HELD

- Quotes and paraphrases that match the record: D191.2; D157; D167 (admission stays pcrec's, Q-R17P-11); D172; D168 and add. 4-5; D186 and add. 2 (default by encoding, logged data event); D198 (a) in substance; D210; `context-producer-home`; the 2026-11-06 lookaround ruling; the "FIXED table at 30%" choice; D212 add. 1.
- Home of the lookaround facts: D168 add. 4 and add. 5 make the item the walk's private data; the note proposes no second producer of it.
- "A `cpfreq` block cannot express the chosen rule": supported by u8bench_report.md, "Format and loading" (the G2 lead raise). The conflict is with D160's ruled form, not with fact.
- Independence of the halves: holds in mechanism. `-e byte` does not read the table, and table-only and span-only builds both compile and move different picks (note's census: 20 / 38). They interact in size, so the "same table on both sides" column is needed, and the note has it.
- "Structure only through the frequency table": the note adds no seam fact. Holds.
- 30% table counts: 15 lower-case letters rarer than 0xA9 and 11 commoner, and x 277 / 0xA9 6,867 / 0xC3 7,228 ppm: re-derived from u8g2s30.rxt, exact.
- signcheck: T, T+30%, T+30%+vm and T+u8t0+vm re-run on my driver; x-dense values match the note to 0.1%. My second text differs from the note's, so its absolute values differ. The note's "main" row was not rebuilt; `--memfn=no-pres-ctx` on T stands in for it.
- REQ-OPEN: true. pcrec-bench has [B160] prep, the window grant and a queued job, and no verdict in its outbox.
- Leaks: the session's git-status header showed main commit 7417d5360's subject line ("premise correction to D212 add. 5, unit 4 landing held"), later than the frozen subject. Not used as evidence. One grep listed the PATH of a denied worktree report; it was not opened.

## End

CRITIC COMPLETE
