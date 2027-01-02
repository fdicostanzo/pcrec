# Findings of critic contract

## Findings

### contract-1 CONFIRMED, doc, cli/main.c:450-458
The new usage entry was inserted ABOVE the last line (`Raise-only`) of --max-lookaround-dfa-cells' entry: the older option lost its `Raise-only` sentence, the new one took it over. Command: `pcrec --help`. Fix: one line.

### contract-2 CONFIRMED, contract, src/gen/emit_dfa.c:18205 (the check), docs/spec/limits.md 8.1 par. 1a, 3.3.2
A caller that raised the two emitted-size limits on main and got a DFA is refused now (or moved to the VM under auto).
`pcrec -p rx --engine=dfa --max-emit-code-bytes=2000000 --max-emit-bytes=4000000 -o o.c --pattern '^(?:a|b)*a(?:a|b){11}c'`: main rc 0, DFA, 1,100,869 bytes; subject rc 1, `114716 cells ... (limit 107000)`.
This is beside contract-4 and -5, which need no option. No spec sentence or CHANGELOG line says that the two older options no longer suffice. Fix: a sentence in CHANGELOG/limits.md 8.6, or let a raised max_emit_* raise the cells limit by the same factor (the limit stands for those bytes).

### contract-3 CONFIRMED, contract (message), src/core/compile.c:211-215
The refusal's advice does not build the pattern. `--engine=dfa '^(?:a|b)*a(?:a|b){11}c'`: "raise --max-attempt-dfa-cells"; with =200000: refused, 714,242 bytes of code (limit 500000). main's message for the same pattern names both of the options it needs. Fix: small, text.

### contract-4 CONFIRMED, contract + speed, src/gen/state_code.c write_switch + src/core/compile.c fit_rungs[] `walker-tables`
"No pattern that is a DFA on main leaves the DFA" is FALSE at default options: a `switch` of 3 or 4 ways is MORE code than main's state (176 and about 205 bytes a state against 171), and `walker-tables` writes tables from 5 ways on only, so nothing rescues it. (compile.c's other rungs then give the DFA up.)
- `^(?:(?:a|b)*a(?:a|b){10}c|d(?:a|b)*a(?:a|b){8}c|e(?:a|b)*a(?:a|b){7}c|f(?:a|b)*a(?:a|b){5}c)`: main DFA, 489,341 bytes of code; subject VM without prefilter; `--engine=dfa` or `--size-cap=refuse`: main rc 0, subject REFUSED, `503851 bytes of emitted code (limit 500000)`. Same with \G for ^.
- `^(?:[a-c]*(?:a[a-c]{6}w|b[a-c]{6}x)|h(?:a|b)*a(?:a|b){8}c)` (up to 4 ways): main DFA with only 459,276; subject VM. So main's range from about 92 % of the code limit on is lost for such machines.
- with `&`: `(?:P&.*bb.*)|^x`, P the first or second pattern: main DFA, subject VM.
- `&` with no other engine, REFUSED at default options: `pcrec --features bool-ops`, `(?:P&~.*ab{7}ab.*)|^x` and `(?:P&~.*ababababababab.*)|^x`, P the first pattern: main rc 0, DFA; subject rc 1, `500920 bytes` / `504024 bytes of emitted code (limit 500000)`. (contract/p16.py)
- one_writer_design.md section 6's new sentence ("no family of lists ends below main") is about lists; decisions/COMMON's claim is about every pattern.
Fix: let the row write tables from 3 ways on when a limit is at stake (the lever's threshold is a product speed number, not a size one), or state the loss.

  Spec side: limits.md 8.4 par. 4a names exactly this class (a default form that adds text moves a pattern near a cap to rung 4b) and lists the two forms that do, "each with the edge stated in its own row". Neither the `switch` writer nor the cells limit is listed there, and tuning.md 2.67 states no edge; nor can a caller have main's DFA back by a deny (the lever is test-only, and does not help below 5 ways).

### contract-5 CONFIRMED, contract + speed, src/core/limits.def PCREC_MAX_ATTEMPT_DFA_CELLS; src/gen/emit_dfa.c:18190-18195
The cells limit by itself also takes DFAs away at default options. emit_dfa.c says "the largest machine that was a DFA then has 105,927 ... so that no pattern left the DFA". `^(?s:.)*LITERAL`, LITERAL random over m alphanumerics (contract/p9.py, seed m), the longest that is a DFA on main:
m=14, 2,747 letters: 107,172 cells; m=20, 2,390: 107,595; m=30, 1,962: 107,965; m=45, 1,547: 108,360; m=60, 1,277: 108,630. Main: DFA, 999,283 bytes; subject: VM without prefilter, and refused under --engine=dfa. Why: a main table entry is `&&rx_s1, ` (9 characters) where most bytes lead back to a low-numbered state, 11 or 12 elsewhere; the population had words only.
Fix: a number (the ruled 107,000 rests on a maximum that is not one: new evidence) and the comment's sentence.

### contract-6 CONFIRMED, doc, docs/spec/limits.md 8.4 par. 1h ("148 words in capitals ship without the row and over 600 with it")
Not true of this commit: the cells limit, added after, ends such lists long before the tables do. The test's own draw (run_fallback_table.sh W_LOW, seed 11, 4 to 9 letters) in capitals behind `^.*`: 449 ship, 450 refused (107,200 cells); another draw, 5 to 8 letters: 471. Only lists of shorter words pass 600 (3 to 6 letters, 11 letters in use: 934). Same kind: src/gen/state_code.c:658-661 "the longest list a DFA still takes falls from 678 words to 153".
Fix: a sentence each.

### contract-7 CONFIRMED, doc, docs/spec/limits.md 8.5 par. 4, docs/spec/match_api.md 6.3.5 par. 3 (src/gen/emit_vm.c:12533)
`<PREFIX>_VM_PREFILTER_WHY "size cap retry, hybrid N > CAP"` can count cells now and both paragraphs still say bytes, or nodes for the node limit. `^(?s:.)*LITERAL(?>z|y)*+y?q{3}` (p9.py's literal, m=30, 1,962 letters): `"size cap retry, hybrid 113912 > 107000"`, no unit in the stamp. The sibling stamp `_ENGINE_WHY` got both its words and its spec sentence. Fix: two sentences.

### contract-8 CONFIRMED, doc, tests/codegen/NOTES.md:41
"sets each of the seven raise-only `pcrec_options` members": raise_only_lib.c has eight since this commit. One word. (Every other listing found by grep for the sibling option, outside docs/dev, has the new one.)

### contract-9 CONFIRMED (form), maintenance, src/core/compile.c:114, 322, 1571, 1630, 1639, 1667, 1681, 1738, 1782, 3112
"Which refusals can this row answer" is a fact of the row, and it is written as guards inside the predicates: size_same_nodes_can_help in four rows, the new size_same_dfa_can_help in two rows and in unroll_could_fit, a test of SIZE_REF_PRODUCT in drop-islands. CELLS is the third refusal kind with such guards (nodes, replication product, cells). General form: a column of fit_rungs[] with the set of SizeRefKinds the row can answer, read in one place. Trigger: the next SizeRefKind, or now, since each new kind has to visit every predicate and limits.md 8.1 par. 1a lists the same rows by hand. The unit word is the same case in small: `kind == SIZE_REF_CELLS ? "cells" : "bytes"` stands twice (3041, 3053) and is absent at the third stamp (contract-7); one function kind -> unit would serve all three. Fix: medium, no artifact moves.

### contract-10 CONFIRMED, contract (wording), docs/spec/limits.md 8.4 par. 1 row `walker-tables` ("nothing") and par. 1h ("It gives nothing up ... prints no note and no stamp says it") against tuning.md 2.68 par. 1 ("on text that stays in one state it is slower")
The two sentences contradict each other. The row costs speed on such text and leaves no stamp, note or option by which a caller can see or refuse it; rungs 3 and 4, which also cost only speed, are marked degrading and have all three. Reading, no timing. Fix: the sentence at least ("no entry point and no answer; speed on text that stays in one state").

## PROBED-AND-HELD
About 1,000 compiles (contract/count.txt, plus a few by kit and perf). Scripts p1..p18.py.
- Option edges: 0, 106999, -1, empty, `107000x` and 2^64 refused as malformed or raise-only; 107000, 107001, 2^63, 2^64-1 accepted. Library member: declared, in raise_only.def, in raise_only_lib.c; by reading, not run.
- Chains `^LITERAL` at main's last DFA, 5 to 60 classes, up to 2,921 letters: all stay DFAs (cells about 100,700 at most). Binary windows with 3 to 10 further classes (`res`): all stay.
- Word lists, five draws (lower, capitals, digits, short, 5 to 8 letters): the subject's last DFA is longer than main's in each (449/418, 449/418, 858/783, 934/829, 471/440).
- VM hybrids: over the cells the prefilter goes, as on main over its bytes; 40, 80, 120 words in front x 200, 420, 600 behind: none loses a prefilter main has, one gains it. Capture patterns with `{11}`: same routes.
- Prefix length (1, 2, 20) moves no measured size.
- Cells refusal: no unroll ladder, no `--tune` rounds, as 8.1 par. 1a says; 122 to 366 million instructions against main's 371 to 2,351 million.
- pcrec's CPU time on lists at 200, 400, 800, 1,600 words, limits raised: main 0.019, 0.040, 0.111, 0.324 s; subject 0.034, 0.072, 0.167, 0.429 s (capitals 0.039, 0.080, 0.183, 0.467). No worse growth than main's. Just over the limit (455 words): 0.053 s against 0.086 s; with the retry row (160 capitals) 0.044 s against 0.016 s. Caching rates_tell gains nothing (0.065 to 0.064 s).
- The ladder using the test-only key is the house pattern (PREMUL_TABLE, ALT_ISLAND).
- NOT done: compounds; library calls; utf8 class shapes beyond `(*UCP)^\p{L}{2,5}$`; case-insensitive lists; figures of 400 and 500 words in 8.1 par. 1a (the draw is not named; mine has 119,500 for 500).

## End
CRITIC COMPLETE
