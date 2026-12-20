# r261 memfn-cardsfix: code review of the c6selftest pool-refusal fix (kit branch lane/memfn-cards)

- Mode: code, SIZED (3 critics). Date 2026-12-20. Coordinator: opus.
- SUBJECT: lane/memfn-cards @ c448438d8c201b1b68d8c8469bf39a45a080eed5. BASE: 6882e448a (lanes' parent).
- Freeze: main feb75f7a4, origin/main b096a5b8d; no drift in decisions.md / plan.md at hand-back; main unmoved.
- Changed: memfn/tests/span_forms/cards.py, memfn/tests/span_forms/NOTES.md, docs/dev/lanes/CLAUDE.md (index, +2).
  The claim "no emitted byte or kit/pcrec code moves" is VERIFIED: nothing under src/, memfn/src, lib/ or cli/ (GENFORM-5).
- Box: the Mac (aarch64). It cannot build x86. Every x86 claim below is SUSPECTED unless marked.

## Lenses as run
| lens | model | question | why |
|---|---|---|---|
| GENFORM (general form, bug fix) | sonnet | where else does "read a fact about built code from a fixed symbol/message" occur; is the fix the general form | mandatory for a bug fix |
| FIDELITY (harness fidelity) | opus | is the layout layout_of DESCRIBES, and the pool proof / C6_DISJOINT gate on, the layout the timer RUNS | the reader feeds the proof that gates timing |
| CHECKS (check adequacy) | sonnet | can each new or changed c6selftest row fail; per-clause mutation harness (28 mutants) | new selftest rows and planted controls |

All three delivered (lanecheck DONE), all within about 12 minutes.

## Findings, with PROPOSED dispositions

**FIDELITY-1 (answer: the proof passes pools that the rule would refuse; CONFIRMED on a64, re-run by the coordinator; x86 SUSPECTED). PROPOSED FIX-NOW.**
`layout_heads` stores each head as an offset from `rxa_search`'s address (`at`), cards.py:1180, while the loops live in the out-of-line
`rxa__search`. So the "relative layout" now carries the wrapper-to-body DISTANCE. That distance depends on the padding of everything
the linker places between the two functions: on a64 that is the driver's `_fa`/`_call` and untimed entries. It is not the loops'
own layout, which is what r41 L9 / r44 C and the comment at cards.py:228-233 describe. On real gcc-16/Apple-clang a64 builds, 13 of 36
pools PASS on the subject's descriptor and REFUSE once each head is re-based on its own function. Example: c6_hex32 off-a64 H64,
"variants 1 and 2 of one relative layout share the 32-B phases (0,)". Another: c6_hexb32/c6_dig32 on-a64-clang, "every variant shares one
relative layout"; there the only difference between variants is the wrapper at +0x4 vs +0x10. C6_DISJOINT pairs also pass a
re-time pool that repeats the first pass's hot-loop placement. Coordinator re-run: `CC=gcc-16 python3 -I FIDELITY/probe2.py`
printed "pools 36 verdict differs 13" (review/verify_probe2.out). The a64 half is PRE-EXISTING: that argv and the `- at` are unchanged.
But the subject extends it to x86 ("read from BOTH symbols on every host"), and the Linux "refused 0" now rests on it.
Fix shape: re-base each head on the entry of the function that holds it. `layout_heads` already tracks `start`. Keep the
absolute addresses for the 64-B/32-B phases (those are right: PROBED-AND-HELD). Add a control row with identical bodies and
different wrapper distances that must read ONE relative layout (FIDELITY-3). Then re-run the Linux prepare. If pools now refuse,
the fix is the variants, never the rule (the ruling quoted in COMMON). Confirm on x86: `nm` four exes of one pool and print
`rxa__search - rxa_search`.

**CHECKS-1 (design/answer: the original defect can come back silently; CONFIRMED by mutation). PROPOSED FIX-NOW.**
Nothing binds `layout_of`'s objdump ARGV, which is the actual defect site. Mutant M1 put the x86 argv back to `--disassemble=rxa_search`
only, and mutant M2 dropped `_rxa__search` on Darwin. Both SURVIVE the Mac c6selftest (187/0/2 SKIP). The LAYOUT READER row feeds
canned text to `layout_heads` and never goes through `layout_of`. Only the Linux PREPARE row would catch M1 (SUSPECTED).
Fix: factor the argv (or a `run=` seam) and assert it in a host-independent row.

**CHECKS-2 (design: the controls test the helpers, not the real exit paths; CONFIRMED by mutation). PROPOSED FIX-NOW (small).**
The POOL REFUSAL TEXT row raises SystemExit2 on a string it builds itself. It never executes c6_prepare's tail, pool_proof's
`[rule: pool_refusal]` text or the `{entry mod 64 / loop heads ...}` suffix. These mutants survive: M14 (the tail reverted to the
generic text), M5e (a wrong rule name in pool_proof), M6 (the suffix removed) and M18 (the C6_DISJOINT suffix removed). On Linux,
the pool-overlap plant row would catch M14 and M18 (SUSPECTED). No host catches M6 or M5e, because no plant triggers a
pool_refusal-clause refusal. Fix: one row that drives pool_proof with a stubbed build_cell/layout_of returning collapsed layouts, and
one that drives c6_prepare's tail. The dry, deny and c3 exits (M9, M10, M11a, M11b) are reached by no row on any host. That is the
PLAN half.

**CHECKS-3 (maintenance; CONFIRMED). PROPOSED FIX-NOW (one listing line).** M3 (layout_heads drops the `>= start` same-function test)
survives. The control has no backward branch into an EARLIER function. Now that two functions are concatenated, that clause matters.
It folds into FIDELITY-1's fix row.

**CHECKS-4 (maintenance; CONFIRMED). PROPOSED PLAN.** `skip()` is not pinned. M12c (skip made a no-op) still exits rc 0, and its
summary says "0 SKIPPED". Add `row(len(skipped) == (0 if X86_HOST else 2))`. Rosetta x86 python on the Mac would fail loudly
(SUSPECTED), not wrongly.

**CHECKS-5 (design/doc; CONFIRMED by grep). PROPOSED DOC.** No gate reads c6selftest's rc. A run with skips exits 0, which matches the
docstring. Nothing pins the row count (Mac 187 + 2 skipped; Linux 204). State the expected per-host counts in NOTES.md, or add a ratchet.

**FIDELITY-2 (doc + latent answer; SUSPECTED from the binutils manuals). PROPOSED DOC (+ PLAN for a version-independent read).**
GNU objdump accepts `--disassemble=SYM` more than once only from binutils 2.45. On 2.44 and earlier (Ubuntu 24.04 ships 2.42) the
manual's wording implies that only the last one is honoured, so only `rxa__search` is listed. While the wrapper is a bare jump the
heads are identical either way, so there is no verdict change today. But the docstring ("read from BOTH symbols on every host") is
false there. There is also one untested false-PASS path on 2.45 or later: the body inlined into the driver while rxa_search keeps a
copy. The coordinator did not fetch the binutils source. Fix: two objdump calls, or a whole `-d` filtered by symbol.

**FIDELITY-3 (test coverage). Folded into FIDELITY-1's FIX-NOW** (the control row that FIDELITY-1 needs).

**GENFORM-1 (design). PROPOSED NOTED (partly REFUTED).** "Clones (`.isra`/`.constprop`) hide the body": REFUTED. The emitted C
puts `__attribute__((noclone))` on rxa__search (kit/probe/hex32_off.c:77-80). "The hot loops live in rxa_next/rxa__match, not
rxa__search": REFUTED for the timed path. The claim came from a `.s` reading, where a branch's direction cannot be seen. The
coordinator's object disassembly shows the scan `for(;;)` inside rxa__search, and rxa__search calls no rxa__match. FIDELITY's
real exes put every search back-branch in `_rxa__search`, reached from the driver. Kept as hardening (PLAN-grade, optional): refuse
a variant with ZERO heads instead of the `or [at]` fallback (cards.py:1224). A pool whose variants ALL have zero heads already
refuses loudly. A mixed pool, some variants with heads and some without, would pass.

**CHECKS-6 (doc; SUSPECTED, clone half REFUTED).** The canned x86 listing lacks GNU's file/section header lines. layout_heads skips
non-matching lines, so this is harmless. PROPOSED NOTED. Its clone-risk half is refuted (noclone, above).

**GENFORM-2 (maintenance). PROPOSED NOTED.** Census of 14 nm/objdump readers: 1 fixed here; 1 of the same class but LOUD
(tests/codegen/run_scan_edge_dispatch.sh reads `rx_search` only, so a wrapper split would turn it red); the rest safe.

**GENFORM-3 (maintenance). PROPOSED PLAN (trivial).** `pool_refusal_exit_text` and `failure_exit_text` are two wordings of one
shape, ten lines apart, and the C6 text-check exit (cards.py:2310) is hand-rolled. Make failure_exit_text THE wording (with the cap
as a parameter).

**GENFORM-4 (design). PROPOSED PLAN, with a trigger.** `X86_HOST` is keyed on the host. The LAYER table already knows each layer's
target. `a64 = IS_DARWIN` would take the x86 text path on a Linux aarch64 box. Trigger: the first non-Darwin arm box or a clang-less
box. Behaviour is correct on today's two boxes.

**GENFORM-5. VERIFIED (no finding).** The claim that no byte moves holds.

## Can the branch land as is?
NO, as a fix of record. The pool proof it un-reds rests on a descriptor that passes 13/36 a64 pools the rule refuses
(FIDELITY-1), and the x86 "refused 0" may rest on the same distance. The defect site is also unguarded on the Mac (CHECKS-1).
PROPOSED FIX-NOW: FIDELITY-1 (+ FIDELITY-3 and CHECKS-3 as its control rows), CHECKS-1, CHECKS-2. After the fix, re-run the Linux
`time --prepare` + c6selftest. Expect pools may refuse. Per the ruling, the remedy is the variants.

## PROBED-AND-HELD (union)
- The exe the proof reads is the exe the clock launches: build_cell's one cached exe, checked against the manifest (FIDELITY, code read).
- The 64-B/32-B phases are absolute head addresses, which is correct (FIDELITY).
- Helper texts are bound by their rows: pool_refused_text arm/layer/round/rule; pool_refusal_exit_text count and lines;
  failure_exit_text cap/count/"N more". Mutants M4, M5a-c, M7, M8a-c, M15 CAUGHT; M12a (forced X86_HOST) crashes loudly (CHECKS, 28 mutants).
- No unguarded x86 build remains in c6selftest (cards.py:8261 is refused at COMPILE_OK before any compile) (GENFORM).
- check_claudemd_size.sh --all rc 0; no gate or Makefile reads cards.py (CHECKS).

## By-id completeness
FIDELITY-1..3, CHECKS-1..6, GENFORM-1..5: all dispositioned above.

## Lessons for the guide
- A layout reader that reads hot loops from a SECOND function must also re-base its offsets. Adding a symbol to the read set
  changes what "relative" means. Harness-fidelity briefs for layout readers should ask "relative to WHAT, and does that anchor move
  independently of the loops?"
- Reading `.s` text cannot tell a backward branch from a forward one: labels carry no address. Critics should disassemble an
  object or exe instead (GENFORM-1's refuted half).

## Manager's ruling (kit manager, 2026-12-20)

The branch does NOT land as is. Dispositions as proposed:
- FIDELITY-1 (answer level): FIX-NOW. A loop head is measured from ITS OWN FUNCTION's address (rxa__search for the out-of-line body), never from the wrapper rxa_search; the pool descriptor carries each function's own entry phase and its heads relative to that function. FIDELITY-3 and CHECKS-3 (the same-function `>= start` clause) land as this fix's control rows.
- CHECKS-1: FIX-NOW. A row binds layout_of's objdump argv (both symbols); reverting to rxa_search alone must go red.
- CHECKS-2: FIX-NOW. The POOL REFUSAL TEXT control drives c6_prepare's real tail and pool_proof's real refusal text, not its own SystemExit2.
- CHECKS-4, GENFORM-3, GENFORM-4: PLAN (kit-owned; noted in the next kit report). CHECKS-5, FIDELITY-2: DOC (in the fix lane's report and the cards NOTES). GENFORM-2: NOTED. GENFORM-1 and CHECKS-6's clone half: REJECTED (refuted: the emitted C has noclone, and the loop is in rxa__search).
- After the fix: re-run the Linux prepare and c6selftest via main. If pools now refuse, the remedy is the VARIANTS, never the rule (r80 ruling (c)).
- The lesson (a harness-fidelity brief for an address/layout reader asks "relative to what anchor, and can it move without the measured code?") is ACCEPTED into the pcrec-critic skill on the kit branch lane/memfn-spans.
