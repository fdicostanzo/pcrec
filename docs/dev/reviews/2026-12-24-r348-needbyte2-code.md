# r348 needbyte2-code: one-critic code round (fix-up of r344)
SUBJECT 7a3649342 (= lane/needbyte), BASE 25049b066 (merge-base with main; main's src, tests and memfn have not moved since). Exports built under the round dir. 2026-12-24.
**Verdict: no answer moved, F1 to F9 are answered, the price rule works. One hole: the test ahead of the reach guard breaks the promised bound (1.99 times main, F1 below), and the spec sentence and the owner's price table say it cannot. Land after F1's text, its test row and the corrected table; whether to change the code is a price call.**

## Status of r344
| id | status |
|---|---|
| F1 pre-check ahead of the second landmark | CURED for one landmark (`[a-z]+@xyz` on `@` + `z`: 1.00) and for the count rule (worst 1.36). NOT for two landmarks that meet the reach guard: F1 below |
| F2 "once a call" untested | CURED: level row with the needed byte last, S5361; my Q3 (asked again at each doubling) goes red |
| F3 `lmwalk_proves` for a set | CURED: TEXT row, S5362 |
| F4 handoff conditions | CURED: match_api 6.3.7p11, tuning 2.41p4, the row's `.desc`; stamps read `none` as they say |
| F5 (a) (b) (c) | CURED, all three texts |
| F6 open cases | CURED as ruled: both listed in K249, and a third (run absent, byte there) |
| F7 character walk's price | unchanged code, but the published worst (2.31) is too low: F2 below |
| F8 compile time | NOTED, not measured again |
| F9 old story in comments | CURED (grep of src, tests, spec) |

## Findings
**F1 MEDIUM, speed and contract. The test ahead of the reach guard is paid for by nothing where the forward scan behind it is a `memchr`.** Two landmarks close together, the second inside what the first verify read, then a long text: main goes to the forward scan, which looks for the first byte at 0.1 instruction a byte; the subject first looks for the needed byte at the same price.
- Repro, one find-all, main / subject: `e[a-z]*@[a-z@]*;` byte, text `ea@ea@` + `-` repeated + `;`: 818 / 1,279 at 4 KiB (1.56), 6,573 / 12,790 at 64 KiB (1.95), 25,005 / 49,654 at 256 KiB (1.99). At most one extra pass a call: a factor of 2, linear, never quadratic.
- Reach: patterns whose `<PREFIX>_DFA_PREFILTER` is `memchr` and whose landmark can come again after itself. Aimed set: 35 of 119 pattern/encoding pairs. Undirected: 2 of 402 generated walk patterns (`x*e+-[ab]{2,}hello` 1.94, `a[;z]\w{2,}[^;]{1,3}xyz` 1.89). Corpus: NONE of the lane's 101 walk movers on my guard texts (worst 1.14).
- False as written: tuning.md 2.54p1 ("a call never pays for the test before it has spent about as much on the walk, and a subject with no occurrence of L that fails, or few, is searched as if there were no test"); the comment over `emit_landmark_walk` ("each of which the reading around it pays for"); the lane's table ("none above 1.5, worst 1.31").
- Tried: leaving that test out where the forward filter is a `memchr` gives 1.00 on the repro, but loses the gain on `e@e@ ` repeated (main 1,416,314, subject 6,497, tried 1,403,222). So it is a trade: at worst 2 times a cheap search against 200 times on a dear one. PROPOSED: FIX-NOW for the two texts, a level row and the owner's table; keep the code (my leaning), main or the owner to confirm the factor 2.

**F2 MEDIUM, record. The character walk's worst is 3.25, not 2.31.** `(*UCP)\bfoo\b` utf8, `o` repeated 64 KiB then ` foo`: 1,048,782 / 3,410,569. The published text had no `foo` in it, so main and subject were measured without the case where the run IS found at the end: then the pre-check's whole pass (36 a byte) stands ahead of the whole walk (16). Same cause, `(*UCP)\bab` on `b` repeated + ` ab`: 3.25; `(*UCP)foo\b$`: 2.90. Linear. Without the match at the end I get the published 2.31 too (`(*UCP)\bab`, `b` repeated). PROPOSED: DOC, and the owner's question must carry 3.25.

**F3 LOW, speed. The guard asks again what the count has just answered.** Once the count's test has found the byte, the guard's test looks for the same byte from the same place. Skipping it when `lmwalk_pays` is already spent (one `if`, tried): `bb..b@ ` for a 32nd of the text, then `e@e@`, 1.36 to 1.18. PROPOSED: FIX-NOW, or PLAN with F1's price call.

**F4 LOW, check. No standing test holds the 1.5 bound as such, and two plants stay green.** needed_level.py holds caps on blocks and on bytes scanned, for 8 texts; ONE landmark is among them, failing (two rows; every row must end in no match, so ONE MATCHING landmark is not, nor is it in the lane's price texts; I priced it, see below); two landmarks that meet the guard with the needed byte far away are not. Adding `e[a-z]*@[a-z@]*;`, `e@e@`, `-`, `;` with the caps of the one-landmark rows is green on main and red on the subject (16,394 bytes scanned at 8 KiB). Q6: a budget taken from the whole text and not from `search_from` on is green everywhere, since every row starts at 0. PROPOSED: FIX-NOW: the guard row, with the cap that F1's ruling gives (2.1 if the code stays), and one row with a start other than 0.

**F5 LOW, speed. Short texts reach 1.5.** Below 32 bytes the budget is 0, so every failed landmark asks. Worst search 154 / 102 = 1.51, worst find-all 166 / 106 = 1.57 (`(?<!a)[ts]{2,}ze?%`, 22 bytes): 50 to 60 instructions, one `memchr` call. The lane's worst was 1.31. PROPOSED: NOTED, in the table.

## Price, my own run (instructions, gcc -O2; written before the lane's evidence was opened)
- 1,500 generated patterns, 402 moved on the walk; 52 texts each from 16 bytes to 256 KiB (dense, ONE landmark, two touching, the count just spent), starts 0, 1, 3. Search and find-all above 1.5: 14 cells below 100 bytes (F5), 0 from 100 bytes to 9 KB, 4 above (the two patterns of F1). Match-here: 1.03 at most.
- Count rule alone, aimed: 1.12 to 1.36 from 1 to 64 KiB, flat, so it does not grow. K249's gain holds (4,524,549 to 465,120).
- ONE matching landmark, at the front or the end of the text, 4 pattern/encoding pairs: 1.19 at most at 16 bytes, 1.07 at 4 KiB, 1.00 at 256 KiB.
- Quadratic: not found. Find-all of dense matches 1.04 to 1.05 at 1, 4, 16 and 64 KiB alike. A test stops at the needed byte, which lies before the end of the match the call returns; a call without a match is the last. The lookahead patterns that could break that (`e[a-z]*@x(?=[^;]*;)`) do not take the walk and are identical.
- Against the lane's evidence: same rule, same gains; the differences are F1, F2 and F5. Its texts always begin a landmark with `a` and its 101 patterns hold none that reaches F1.

## Plants (10, own tree; six suites: level, landmark_walk, landwalk corpus, dfa_stamps, handoff_reach, prechecks; control green)
Q1 a 2nd for a 32nd, Q2 a 4096th, Q3 asked at each doubling, Q5 the count not summed, Q7 the guard behind the count: RED in level (and handoff_reach, which runs it), nothing else. Q4 the landmark's byte left in the set: RED in level and landmark_walk. Q8 the test starts at the landmark, Q10 it misses the last byte: refused by the compiler's own internal errors, RED. Q6 (F4) and Q9 (the guard also at `==`, no wrong answer, main's own condition): GREEN.

## Probed and held
- **Answers**: subject against main and libpcre2, every start, the needed byte put at every offset, lengths 1 to 128 round 32, 64, 96, both encodings, multi-byte text, 6 flag sets. 760 walk patterns, 744 finished (16 hit my 100 s limit; on 130-byte texts main and subject agree there and cost alike), 28.3 M calls, 9.2 M matches, 0 differences. 160 of them under ASan and UBSan: clean. A further 120 sanitized (4.5 M calls) agree with main; libpcre2 was asked with the wrong option there, so that comparison is void. The price run compared answers too: 0 differences.
- **Stamps**: `REQ_WHY`, `REQ_BYTE`, `REQ_HANDOFF` read as match_api 6.3.7 says on 8 patterns by hand; the walk's tested byte may differ from `REQ_BYTE`, as the contract states.
- Not run: `make test`, mech, timing, compile time, another libc's `memchr` (a slower one narrows the margin of the 32nd).

## Rulings (main, 2026-12-24)
- F1 FIX-NOW for the texts (tuning.md 2.54 para 1, the comment over `emit_landmark_walk`), a level row with a cap of 2.1, and the price table; the code stays unless the owner's answer to `early-test-price` says otherwise: it is his to accept a factor of 2.
- F2 FIX-NOW, record: the character walk's worst is 3.25; every text that says 2.31 says so. Its three texts join charwalk.py.
- F3 FIX-NOW: one `if`, and the prices measured again.
- F4 FIX-NOW: the guard row (F1's), and one row whose start is not 0, red on plant Q6.
- F5 NOTED: in the table (1.51 a search, 1.57 a find-all, below 100 bytes).
- Q9 (the guard also at `==`): NOTED, main's own condition.
- The cloud's three reds (brief needbyte3) go with these.
