# SOUND: review r277, looklocdes2-design

## Findings

### SOUND-1 Row 6 (`no-landmark`) makes a linear search quadratic on a default compile, when the pattern runs on the attempt scan
CONFIRMED. Severity: speed (growth; goal 2). Unit SPAN. Design: SPAN's table row 6, "Growth, by row", stop number "1 newly growing cell". Left from rev 1 (S2 does the same). **BLOCKS SPAN.**

`(?<=key=).*d(?:$|^)`, byte mode, no flags, text `key=ab ` repeated, no `d` in it. Loads of one search at 2, 4, 8 KiB (`kit.grow`):
N 2,044 / 4,095 / 8,190. S4 2,081,825 / 8,370,191 / 33,509,396 (x16; x4,091 at 8 KiB).
- N's entry is `memchr(subject + search_from, 100, ...)`: there is no `d`, so the search ends. S4's entry looks only for `=` and `key=`; the test for `d` is gone from the C, though `REQ_BYTE` still says 100.
- Cause: a pre-check in front of a DFA scan states set members as OPTIONAL (src/gen/emit_dfa.c, `req_pres_spans`, `need`). Once a run is tested the kit keeps a member only if it is rated rarer than the run's rarest position (memfn/src/finder.c, P3/P4). `=` is rated rarer than `d`, so `d` is dropped. That is harmless on the linear unanchored machine. The attempt scan (`DFA_SCAN "attempt"`, chosen when a `^`, `\A` or `\G` is reachable inside the pattern) starts again at every position, and there the dropped test was the only thing that ended the search.
- Same result on `(?<=key=)([^;]*)d(?:$|^)`, `(?<=key=).*d(?m:$|^)`, `(?<=key=).*d(?m:^|;)`, `(?m)(?<=key=)[^;]*d\s^`, `(?<=user=).*h(?:;|^)`, `(?<=key=).*d(?:$|\A)`, and `(?<=clé=).*d(?:$|^)` under `ub`.
- Not when the necessary byte is rarer than the lookbehind's (`;`, `q`, `x`): it then stays as the head. rowgrow's cells for this row are on the unanchored scan, or on a pure VM, where members are REQUIRED. None has a reachable `^`, so none reached this.
- Fair limit: the same pattern is quadratic today on a text that does hold a `d`. What is new is the text without one.
Smallest fix: row 6 does not apply on the attempt scan (`Job.engine == PCREC_ENG_ATTEMPT`): take the consumed candidate there. Add this pattern as a growth cell and as the plant's witness.

Note to SOUND-1: the general defect is older than SPAN. Row 3's C today, `(?<=key=)[a-z]+[^#]*d(?:$|^)` on the same text, already reads N 1,488,187 / 5,981,049 / 23,939,964. A wider fix is to state members REQUIRED on a pre-check in front of the attempt scan; that would cure both, but it moves C outside this unit.

### SOUND-2 When the wide run is taken in front of a DFA scan, a second byte's test can vanish, and the design does not say so
CONFIRMED. Severity: speed (linear, no growth) and doc. Unit SPAN. Design: row 9, "Cost by regime". New to say in rev 2, behaviour as in rev 1. Does not block (a text fix).
`(?<=key=)on[a-z ]*,` on `key=on ` repeated for 1 MiB, no comma. N looks for `,` first (`memchr` for 44) and stops: 2.0 M instructions. S4 has no test for `,` left: 419 M (x211). The same for `(?<=qz)host[a-z ]*;` on `qzhost `. `(?<=item )done[a-z ]*;` keeps its `;`.
Row 9 asks only whether the consumed RUN is inside the wide run. Here the byte searched first today is the set's pick, which the kit drops once the wide run's rarest position is rated no commoner than it (same mechanism as SOUND-1). `holds` therefore does not mean "nothing tested today is lost".
Row 8's words have the same gap: "the position searched today" is the consumed run's rarest position in the code, not the set's pick when that one leads.
Smallest fix: say this under row 9 and in the regime text, and add `(?<=key=)on[a-z ]*,` as a named cell. (The cost lies inside the "about 200 times" the owner's question already gives.)

### SOUND-3 Row 9's "with no landmark at all: yes" can never be reached
CONFIRMED by reading. Severity: doc. Unit SPAN. New in rev 2. Does not block.
It needs no consumed run and an empty necessary set (`b < 0` in `rs_holds`). Row 6 has already taken that case: with no run and an empty set its loop finds no byte with a bound and answers yes. This is the shape of r275's SOUND-5 again. Fix: drop the sentence and the `b < 0` answer, or make it an internal error.

### SOUND-4 "Moves by `holds` cost up to x3 the loads there" is too low
CONFIRMED. Severity: doc. Unit SPAN, "Growth, by row". Does not block.
`(?<==)abcdefgh(\w)\1` on `=` repeated: N 8,191 loads, S4 73,647 (x9.0). The run check compares from its first position, so a text of the lookbehind's bytes pays a compare per hit. It stays linear (x4.0 from n to 4n). Fix: say "in these cells", or give x9.

## Prior findings

- F1: fixed for its shape: row `no-scan` is gone and VM patterns go on to rows 8 to 10. The class "a row takes the wide run and the test that ended today's search is lost" is not closed: see SOUND-1 (row 6 on the attempt scan).
- F2: fixed. 40 moved patterns with an exponential middle, 1,200 texts of 150 and 330 bytes, both budgets lowered to 3 and 6 million in the C on both sides: N gives up or runs out on 200, S4 differs on 0.
- F10: fixed. The code looks from the wide run's first consumed position; `(?<=qx)a.{3}x` is refused by `landmark-out` in the lane's cell.
- F11: fixed in part. The rows, the 32-byte limit, the departures and the estimate are stated. SOUND-3 is a new branch that cannot hold.
- F19: fixed. The recount gate is step 1 of the build order, and the counts are on the build tree's code. rowgrow.py must gain SOUND-1's cell, or the gate cannot see it.

## PROBED-AND-HELD

- **Growth and find-all results, N against S4.** 720 generated lookbehind patterns (seeds 1 and 2; byte, `ub`, fpf, ubfpf, nohand; lookbehinds of 1 to 20 characters, class-led, nested, with captures, optional characters), 118 of them moved. 15 texts each (pieces of 1 byte and up, repeated to 1, 2 and 4 KiB), whole find-all loops: 0 differences in spans, match counts or last return code. New growth only on 3 patterns, all SOUND-1.
- **Row 9 on pure VM patterns** adds no growth, by argument and by count: expensive attempts happen only where the wide run stands, and members stay REQUIRED there. The kit verified the whole wide run (up to 31 positions), so the restart row is kept. Lookbehinds of 2 to 28 bytes, with a second landmark and without: x4.0 at 4n throughout.
- **A lookbehind that is not first in the pattern** (`[a-z]*(?<=qz)hos...`): row `one-run`, same C.
- **Answers against libpcre2 at every start offset**: 150 moved patterns and 7 unmoved ones, 1.80 million cells, 449,102 hits, invalid UTF-8 pieces among them; 34 patterns had no hit, so they test only "no match". 4 patterns reported a difference, and N reports one on the same 4. Two (`(?<=(?<=x)=)san..`, `(?<=\Bé)e`) reproduce with libpcre2 alone: under UTF it gives a different answer from a later start offset than from 0. A third has the first one's nested form. The fourth is probably libpcre2's own match limit; not confirmed.
- **RM is answer-identical**: 73 patterns of mine (conditionals, recursion, DEFINE, nullable, `\K`, verbs, contradictions, 300-count repeats), switch set, C under byte and fpf and `--emit-facts` under utf8: 219 cells, 0 differ; 28 are refused by N and S4 alike.
- **The guard**: no internal error in any S4 compile. 10 contradicting patterns under byte, fpf and ub, asked by the C and by `--emit-facts`, switch off: 0 verdict moves. By reading, after `machines_final` with no states row 7 reads "not primed" and takes the consumed run, and `never_matches` turning a hybrid into a DFA after that point does not change what the guard or row 7 reads. The run is an E2 fact, so an earlier ask is stopped by the epoch check.

## Not checked

- Whether any corpus or everyday pattern other than the crafted ones meets SOUND-1 (needs a `^`, `\A` or `\G` reachable inside the pattern, one necessary byte rated commoner than the lookbehind's rarest, and no bounded landmark).
- The compile ladder's retries were read, not forced one by one. `kit.facts` was used only through `--emit-facts`.
- Growth above 8 KiB; captures' spans (only the whole match is compared); the 34 patterns without a hit.
- SPAN's rows under table (a).

## Verdict on soundness
- **RM: ready.** Answer-identical and guarded, on everything tried.
- **SPAN: not ready.** No answer moved and no search newly gave up, but row 6 turns a linear search quadratic on a default compile (SOUND-1). With row 6 closed on the attempt scan and that cell added to rowgrow.py, nothing I found blocks it.

## End

CRITIC COMPLETE
