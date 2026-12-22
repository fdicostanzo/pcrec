# budget

## Findings

### BUDGET-0 (CONFIRMED; coverage + speed; default flags) A pattern BASE compiles is REFUSED, and a slightly smaller one leaves the DFA for the VM
Pattern: `(?:A1|A2|...)`, each `[5 bytes of 01-FF][5 bytes of 80-B1][x-z]` with x in a..e (R/budget/f.py `q(n, chain[:5], npool=50)`, seed 1; run by h.py and i.py). Default engine, no `--max-*` option:
- n = 640 (32,003 characters): BASE rc 0, DFA, 758,818 bytes, 4.84 M elements stored. SUBJECT rc 1, "pattern too large: 501445 bytes of emitted code (limit 500000)": it left the DFA on the auto budget and the VM is over the size cap. The refusal names neither the element budget nor `--max-auto-dfa-elems`.
- n = 600: BASE DFA 754,417 bytes; SUBJECT VM 794,213 bytes, `ENGINE_WHY "dfa overflowed: subset construction exceeds 30000000 elements (N1 auto budget)"`. The machine stores 4.27 M elements; the charge is 34.3 M (256 classes, so 8 per element).
- The charge buys almost nothing here: with it off (plant S4829) or at 64 units per element, SUBJECT ships BASE's DFA for 12.4 / 12.6 G instructions and 1.3-1.4 s; the refused attempt plus the VM costs 11.0 G and 1.0 s.
- Remedy that works but is not named: `--max-auto-dfa-elems=60000000` gives SUBJECT the DFA again (n = 640, 14.2 G, 1.65 s).
- Not ordinary: a constructed shape (hundreds of alternatives of non-ASCII byte classes with few distinct tails), needed to stay under the emitted-size caps with 256 classes. BUDGET-2 is the ordinary shape, but needs raised size caps.
- Effort: small. Site: src/core/limits.def PCREC_SUBSET_WORK_PER_ELEM, src/ir/dfa.c `work_charge`. Fix: see BUDGET-3 (64).

### BUDGET-2 (CONFIRMED; speed/coverage, user-visible) With the emitted-size caps raised, large word lists lose the DFA
All with `--max-emit-bytes=2000000000 --max-emit-code-bytes=2000000000` (R/budget/d1.py, d2.py, l.py):
- 1,700 random CJK words of 2-3 characters, `-e utf8`, default engine: BASE DFA (4,286,709 bytes; 13.95 M elements stored, 71 classes). SUBJECT VM (967,747 bytes, "exceeds 30000000 elements (N1 auto budget)"). At 64 units: the DFA, charge 15.9 M, 17.3 G instructions, 1.6 s (BASE 207 G, 18 s).
- `fan 1200`, `--engine=dfa`: BASE compiles (8,437,800 bytes, 7.1 M stored, 350 G, 32 s). SUBJECT refuses: "subset construction exceeds 48000000 state-set elements". At 64 units it compiles in 23.4 G, 2.3 s.
- Near miss: 2,150 mixed-case alphanumeric words, default engine: 14.5 M stored, 29.5 M charged of 30 M; still the DFA.
General form: once a machine has more than about 30 byte classes, stepping alone exceeds 32 units per stored element, so the budget shrinks by classes/32 (up to 8 times at 256 classes). Under the DEFAULT size caps the word lists tried (500-1,500 words, three alphabets) end the same way in both trees, because the size cap acts first.

### BUDGET-3 (CONFIRMED; design + doc) 32 is fitted to one compiling pattern, and its stated reason is false
limits.h: "32 is the smallest power of two that refuses nothing the element count alone let compile among the shapes measured".
- The `fan` cells (2,000/4,000/6,000) cannot test that. Without the work charge (S4829, or 128 units) fan 4000 is refused by the STATE cap (">7812 states", = 2,000,000 entries / 256 classes); BASE refuses it the same way. fan 2000 at 64 units is also refused by the state cap. Only K200's repro (24-25 classes) tests the loss side, and it is under the 32-class knee.
- `fan 1200`, between the table's sizes and Section 1f's 300, is let through by the element count alone and refused at 32 (BUDGET-2). So are BUDGET-0's patterns on the auto route.
- What each value costs (CPU to the end, `--engine=dfa`, box shared): 64 units 2.9 s (fan 4000) and 3.2 s (fan 6000); 128 units 4.9 and 5.8 s; 32 units 1.6 and 1.9 s. The paragraph above in the same comment accepts 3.9 s for the most expensive compile that fits.
- Proposed: 64. It keeps every pattern above that BASE compiles and stays under 3.9 s. State it as derived from a time ceiling, and add a compiling cell with over 64 classes (fan 1200, chain5 640) to Section 1f. 64 also has a knee (over about 62 classes), so it narrows the loss; it does not prove there is none.

### BUDGET-4 (CONFIRMED; doc) Figures that do not reproduce as written
Table re-run (relinked copies, R/budget/u16, u64; t.py):

| | 16 | 32 | 64 |
|---|---|---|---|
| fan 2000 / 4000 / 6000, CPU s | 0.78 / 0.86 / 1.11 | 1.37 / 1.61 / 1.87 | 2.26 / 2.91 / 3.17 |
| K200's repro | refused | compiles | compiles |

- The times are 1.2-1.4 times the stated ranges on this shared box: not a finding. The REFUSED/compiles row holds.
- limits.h table caption "CPU to the refusal at the 48 M cap": false for fan 2000 at 64 (state cap).
- limits.h "the memory figures above grow by up to 16%: `a{0,9700}` 218 MB before, 252 MB with it". `a{0,9700}` as written stores 9,700 elements and peaks at 24 -> 25 MB; the figure fits `a{0,9700}b` (212 -> 246 MB, 16%). And 16% is not the most: `a{1,2}` x 4,000 goes 372 -> 453 MB (22%).
- known_issues K200 "ran 77 s inside the cap and is refused after 1.1 s" credits the charge with K193's gain: with the memo and NO work charge fan 4000 ends in 5.0 s (47.5 G instructions; BASE 987 G). The charge's own effect is 5.0 -> 1.6 s.

### BUDGET-5 (CONFIRMED; diagnostic + doc) The refusal and fallback texts say the machine holds elements it does not hold
"subset construction exceeds 48000000 state-set elements" (`refuse_k7`, `why_k7`) and "exceeds 30000000 elements" / "%lld state-set elements" (`why_auto`, `refuse_auto`), src/ir/dfa.c:315-347. fan 1200 stores 7.1 M; BUDGET-0's n = 600 stores 4.3 M. Spec 3.3.1 paragraph 3 says "with the same diagnostic", so it is declared, but the sentence a caller reads is untrue when work crossed. The advice (raise the option) works: checked on both. The stderr fallback note ("exceeded the work budget") stays true. Fix: wording true of both causes, e.g. "exceeds the budget of N elements"; the ENGINE_WHY text moves with it.

### BUDGET-1 (CONFIRMED by reading; doc; small) Sentences that still say the budget counts stored elements only
- src/core/limits.def:165 "total NFA-state-list elements the priority subset construction may intern, summed over both machines" (printed by `--list-limits`), and :166 "in K7's already-counted subset-element unit".
- src/core/limits.h:103 "how many NFA-state-list ELEMENTS the priority subset construction may intern".
- src/core/internal.h, `Ctx.subset_elems`: "Running total of NFA-state-list ELEMENTS interned ... Charged in src/ir/dfa.c's intern()".
- lib/pcrec.h, `max_auto_dfa_elems`: "in K7's already-counted subset-element unit".
- src/opt/dfamemo.c:23 "the two element budgets (`intern`'s refusals)": the refusals are `subset_charge`'s, now also from `work_charge`.
- docs/spec/limits.md 3.3.1 table: "the element total of the priority subset construction"; paragraph 3 just below corrects it, so minor.
- docs/design/checkers/checkers.md STEP-CHARGE-ALL: marked FIRED and BUILT, but the same row still says "a checker-free build steps uncharged", in the present tense, and that charging it "moves default declines and bytes (a default-behaviour event with its own measurement)". No text of the change records such a move; BUDGET-0 is one.

## PROBED-AND-HELD
- Corpus and bench claim, by sample: 34 pattern files of pcrec-bench (12 largest of altwide, 8 of capability, 14 of utf8), each under the default engine and `--engine=dfa`: none crossed, and in the 14 heaviest runs the stored elements set the charge (the lighter ones were not checked for that). Heaviest: altwide `s-4096`, 24.9 M stored, work/32 = 22.5 M, of 30 M. Corpus `((a)|bc){0,4000}d`: 24.05 M stored, work/32 = 6.8 M, same outcome. The 8.8 M figure itself was not reproduced (not swept).
- 7 ordinary `\p{..}` / `\w` patterns under `-e utf8`: same bytes and outcome; charges up to 3 times BASE's, the largest 5.5 M.
- K193 figures: cls 4000 223.3 -> 36.0 G as stated; 2.05 states walked per element (stated 2.2); `a{1,2}` x 4,000 14.16 -> 10.05 G (1.4 times). `a?+` x 4,000: 1.81 G in BOTH trees, refused by the code cap in both; the stated "2 to 4 times fewer" was not reproduced on this spelling, and other sizes were not tried.
- Charge depends on what came before: the memo's keep test reads the running count, so `walked` does move with the prior charge (cls 1000 with 10 M added to that test: 4.67 -> 4.27 M walked). The CHARGE was equal on all 3 shapes tried, since stepping, which does not depend on the memo, dominates. The whole-machine memo keys the prior count, and every hit seen replayed the first build's charge. No outcome moved; only a machine within a fraction of a percent of a budget could.
- Raise-only: no option lowers a budget. Raising either one restores the DFA (2 checks).
- Optional machines: no case found where only the match-here form changed. Not searched beyond the shapes above.
- Rulings: D207 held (no interface or stamp-name change; a new `--list-limits` row, no abi step). D212 addendum 1 (hold on new optimizations) does not cover a bug fix (D203). D219 held: `A & B` adds no limit here, and a checker product keeps its own larger step charge. D203: K200's own CLASS text says the limit's value "must be measured again"; the budgets were kept and the weight chosen on one compiling cell (BUDGET-3).

## End
CRITIC COMPLETE
