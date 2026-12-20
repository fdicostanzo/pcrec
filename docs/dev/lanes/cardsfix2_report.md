# cardsfix2 report: the x86 pool layout collapse in cards.py

## Summary
Base 30abe99f2 (lane/memfn-cards, cardsfix part 1). Fixed in memfn/tests/span_forms/cards.py only: (1) `layout_of` now reads the
hot loops from `rxa_search` AND the static `rxa__search` on every host (it read `rxa_search` alone on x86); (2) `pool_proof`'s
refusal now names its inputs (entry mod 64 and loop heads read, per variant); (3) the three remaining silent-FAIL sites use one
`failure_exit_text`. Three selftest rows added (c6selftest 185 -> 187 rows, 0 failed on the Mac). NOT PROVEN: that (1) cures the
Linux refusal. The built x86 gcc layout cannot be observed on the Mac; one fact of main's refusal (the wrapper's own entry reads
the same 64-B phase, 16, in all four variants) is not explained by (1) alone (see Cause, "Open"). The Linux list below settles it.

## Cause
Premise: the variants are made to differ by the in-TU prelude `.skip 16*j` at cards.py `build_cell` (`__asm__(".text\n\t.skip %d\n")`
ahead of the artifact) plus the alignment variant (`ALIGN_VARIANTS`, cards.py:276); `pool_variants` (cards.py:369-381) draws four
(prelude, alignment) pairs; `layout_of` + `pool_proof` read the built exe back.
Finding (host-independent, from the emitted text): the C the kit emits for c6_hex32 (layers on and off, arms V and H64; probed in
scratch) defines `rxa_search` as `return rxa__search(...)`, a one-line wrapper of the static `noclone` function `rxa__search`,
which holds the whole search loop. The x86 branch of `layout_of` disassembled `rxa_search` only
(`objdump --disassemble=rxa_search`), so on any compiler that leaves the matcher out of line it finds no backward branch: the
relative layout is `()` for every variant and the "hot loop" phase is the wrapper's entry. The arm64 branch already read both symbols
(its comment: "the matcher may be OUT OF LINE behind a one-branch rxa_search"); x86 never got that. clang x86 (`clang -target
x86_64-linux-gnu -S`, with stub headers) keeps `rxa__search` out of line (rxa_search is a `jmp`, one `.p2align 4` function each).
So main's clause "1 distinct built layouts of 4 variants" and "every variant shares one relative layout" follow directly from a
reader that sees only the wrapper.
Open (stated, not hidden): the same refusal says the wrapper's entry sits at ONE 64-B phase (16) in all four variants. With the
prelude working, four preludes 16 B apart would give four entry phases, so either gcc 15.2 on Linux keeps the wrapper's address
independent of the prelude (not reproducible here; no x86 gcc on the Mac), or the entry read is not what varied. Fix (2) records
per variant the entry mod 64 and the number of loop heads, so the next Linux refusal answers it in one line.
When it started: not bisected (needs Linux). The wrapper shape belongs to the emitted text; the U6 timing (job 760, 2026-11-24)
passed prepare, so either the text then had the loop inside `rxa_search` or gcc then inlined `rxa__search`. `git log` over the
emitted text between 760 and 02dd28813 was not run to a verdict (the box is arm64, the build there is not x86 gcc); owed to main.

## Fix
- `layout_heads(dis, at, a64)` (new, pure): the loop-head parser, split out of `layout_of`.
- `layout_of`: x86 now passes `--disassemble=rxa_search --disassemble=rxa__search` (two flags; GNU objdump accepts several), the
  a64 branch unchanged; the doc comment states the out-of-line class.
- `pool_proof`: a refusal ends `{entry mod 64 / loop heads read per variant: v0 16/0, ...}`.
- What a card times is untouched: the built exes, the preludes and the flags are as before; only the reader changed.
- Selftest rows (host-independent): LAYOUT READER (canned GNU x86 + a64 listings: the wrapper alone reads no head, wrapper plus
  `rxa__search` reads +0x48, a forward branch is not a head); FAILURE EXIT TEXT.
- Mutant: reverting `layout_of` to the wrapper-only read is not caught by the canned row (it tests `layout_heads`); the Linux run is
  the control for the call site.

## Sibling FAIL sites
`grep -n 'print("FAIL"' cards.py`: 5 sites. 2286, 2321 fixed in part 1. This lane: the `dry` return (cards.py, after the pool
printout: stderr `failure_exit_text("dry", bad)`), the `time` STEP1 deny check and the `c3` deny check: `SystemExit(failure_exit_text(...))`,
each naming the check, the count and the first 5 FAIL lines (`... N more`). Row: FAILURE EXIT TEXT.

## Checks run
Mac (arm64), gcc-16, under worktrees/.mac-suite.lock, TMPDIR in scratch: `c6selftest`: 187 rows, 0 failed, 2 SKIPPED (the x86
groups), rc 0 (part 1's 185 + 2 rows; the base run itself was not repeated, part 1 recorded 185/0/2 at this base);
`make CC=gcc-16` rc 0; `make strict CC=gcc-16` rc 0; `cards.py selftest`: 222 checks, 0 failed (about 25 min).

## Linux command list for main
From a worktree at this branch, after `make -j16`, `TMPDIR` under the temp root:
1. `timeout 1800 python3 -I memfn/tests/span_forms/cards.py time $PCREC_TMPDIR/scratch/cardsfix2/prep --prepare --cards C6 --patterns c6_hex32; echo rc=$?`
   expect "6 pools built and proved (24 exes), 5 layout-disjoint pairs checked, refused 0", rc 0. If still refused, the lines now end
   `{entry mod 64 / loop heads read per variant: ...}`: "v0 16/0 ..." (zero loops) means the reader still sees no loop (check
   `objdump -d --no-show-raw-insn --disassemble=rxa__search EXE` on one built exe: a `.constprop`/`.isra`/`.part` clone would need
   its symbol added to `layout_of`); equal entries with loops read means the prelude does not move the entry (check
   `objdump -h EXE.o` and `nm -n EXE | head`).
2. `timeout 3000 python3 -I memfn/tests/span_forms/cards.py c6selftest $PCREC_TMPDIR/scratch/cardsfix2/c6lin > c6lin.log 2>&1; echo rc=$?`
   expect `c6selftest: 187 rows, 0 failed` (no SKIPPED on x86), rc 0.
3. Cause evidence either way: `grep -E "POOL REFUSED|entry mod 64" c6lin.log`.

## Class and siblings
Class: a measurement reader that describes a build from a part of it (the wrapper) and so reports a collapsed population as a
clean "refusal", a population nobody counts (learnings 3: the reader's input is not counted). House rule it breaks: the a64 branch's
own note (out-of-line matcher), applied to one host only. Sibling sites of "reads `rxa_search` alone": `grep -n "_search" cards.py`
shows `search_addr` (nm, the entry: intended) and `layout_of` (fixed); no other objdump read. Class-level fix shape: the reader
reads every symbol the emitted search is made of; the refusal names what it read (done).

## Charter-vs-committed checklist
Cause found: PARTIAL (the reader class established from the text; the phase-16 constancy open, evidence hook added). Fix keeps what a
card times: yes (reader only). Selftest control: yes (host-independent, `layout_heads`; call site by Linux only). Sibling FAIL sites:
done (3). Edits outside memfn/tests/span_forms and docs/dev/lanes: none.

## STATE AT HANDOFF
Rulings file last entry applied: none (empty at every re-read). Branch lane/cardsfix2. Owed: the Linux command list (main). Mac suite
lock released after the selftest.

The Linux proof is main's command list above, not a run owed by this lane.
OWED: none
