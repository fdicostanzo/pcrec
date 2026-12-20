# CRITIC GENFORM: memfn-cardsfix (r261)

## Findings

### GENFORM-1 (design/maintenance; SUSPECTED for answer) layout_of still names two exact symbols; clones and other out-of-line helpers are invisible
cards.py:1155-1203 (search_addr exact `rxa_search` via nm; objdump `--disassemble=rxa_search`/`rxa__search` exact; Darwin `--disassemble-symbols=` exact). This is the same defect class one step on: the fix swapped one fixed name for two. GNU `--disassemble=SYM` matches the exact symbol, so a gcc clone (`rxa__search.isra.0`, `.constprop.N`, `.part.N`, `.cold`) or a second helper is not read and the layout is again "described by the wrapper". Directional evidence (gcc-16 -S on kit/probe/hex32_off.c, aarch64/Mach-O, my copies in GENFORM/o/): functions holding backward branches: -O2 `_rxa__one_local`(2) `_rxa_next_n`(4) `_rxa__match`(4) `_rxa_next`(2); -O3 adds `_rxa_match_in`(4) `_rxa_match_caps(_in)`(1) and `_rxa__match` disappears (inlined); -Os adds a new static `_rxa__next`. `_rxa__search` itself shows NO backward branch at -O2/-O3 (one cbz in the whole body); `_rxa_anchored_scan1.0` shows gcc's `.N` suffixing on Darwin already occurs. So on this evidence the hot loops live in `rxa_next`/`rxa__match`/`rxa__one_local`, not in the two symbols read; whether the timed call is search-only (then heads are empty and every variant is described by entry address alone, the very original defect) must be checked in the timed driver. Confirm by: nm of a built Mac exe for `rxa_next*`, and which entry the timer calls.
General form: read the layout from the set of functions that the timed entry REACHES (or every `rxa_*`/`rxa__*` defined text symbol incl. suffixes, via one whole-object objdump cut per symbol with a prefix match), and add a control that the head count is nonzero for a pattern known to loop (a refuse-on-zero-heads control is the K35 form: today a zero-head layout is accepted silently, `pts = [at+o for o in rel] or [at]`, line ~1219).
Effort: small. Blast radius: the pool proof, dry's pool lines, c6_prepare.

### GENFORM-2 (maintenance) sibling readers of a fixed symbol: census (count by grep)
Grep of memfn/tests, tests/memfn, tests/codegen, scripts for nm/objdump symbol reads: ~14 readers.
- cards.py layout_of / search_addr: fixed here for the wrapper case only (GENFORM-1 remains).
- tests/codegen/run_scan_edge_dispatch.sh:146,170,183: reads ONLY function `rx_search` (exact) from `objdump -dr`; same class. Fails LOUD (`ERR no rx_search`, `ERR anchor ... not reached`), not silent, so it is the safe side of the class; but a wrapper split (rx_search a one-jump to rx__search) would turn it red for the wrong reason. Same defect class, no silent wrong answer: leave, note.
- tests/memfn/simd_floor_check.py: whole-object objdump cut per symbol (rule 8), no fixed `_search` name: safe.
- memfn/tests/run_g2_any.py:420, run_g2_simd.py:1160, run_g2_mfind.py:545: whole-exe/whole-object objdump grep for forbidden mnemonics: safe (no symbol selection).
- run_g2.sh:447, libc_census, ksrc_deps_check, spec_mod0, run_facts_checks: `nm -u`/`-g` set reads, no symbol-specific hot-loop reading: safe.
- tests/memfn/run_targets.sh:181 `dis()` takes one named function `<$1>:` from a fixture .o: fixed-name but the names are the fixture's own (hand-written), safe.
Count: 1 fixed, 1 same-class (loud), the rest safe. No other SILENT sibling found.

### GENFORM-3 (maintenance/design) failure_exit_text / pool_refusal_exit_text: two new wordings beside ~110 causeless-or-ad-hoc exits; not yet THE wording
cards.py has 123 `SystemExit`/`return 1` lines; ~90 `SystemExit2("cards: ...")` already name their cause inline (parse/refusal sites: fine, they are specific texts, not a family). The family the fix targets is "N checks failed; detail went to stdout": remaining sites of that shape: cards.py:2310 (C6 text check; names count + first only, hand-rolled), 2348 `return 1` (PLANT not refused; prints its own line first, ok), 3659 (dry returns 1; now uses failure_exit_text on stderr), 5935/7515/7744/8027/8058/8106/8220/8263 are `except SystemExit as e` readers, not emitters. So the residual hand-rolled counted-failure exit is only :2310, and `pool_refusal_exit_text` (2277) is the same shape as `failure_exit_text` (2284) with a different layout ("%d pool refusal(s); no timing:" all lines vs "%d failure(s)...; tail: first 5"). Recommend: pool_refusal_exit_text = failure_exit_text("time", bad, ...) with the cap lifted (or the cap a parameter), and 2310 routed through it: one declared wording. As landed it is a second mechanism beside the first in the same 10 lines. Effort: trivial. Also the cap of 5 hides which pool refused when >5 (the new tail says "... N more"): fine.

### GENFORM-4 (design) X86_HOST is a host key; the layer table already says which layers can build here
cards.py:156-157, 8113, 8269. LAYER (line 167) has flags/compiler/level/alignment columns and `layer_target(layer)` already yields the SIMD arch (`x86-64-v3` vs `armv8-a`); `A64_LAYERS` exists. A host-keyed skip (a) is coarser than the truth: SIMD-off layers (`off`, `off-clang`, `off-os`) build and run on the Mac, and clang/gcc availability is a layer property; (b) cannot grow: a Linux aarch64 box has `X86_HOST` False yet `IS_DARWIN` False, so layout_of takes the x86 text path (`a64 = IS_DARWIN`, line 1198) and BRANCH_RE, a mis-selection waiting for the first non-Darwin arm box. General form: `layer_buildable(layer)` (target arch from `layer_target` vs `os.uname().machine`, compiler present via `shutil.which(cc_of(layer)[0])`) and the a64 text choice from the binary's own arch (`objdump -f`/file header or `layer in A64_LAYERS`) instead of IS_DARWIN; the two skip sites then become `skip` per layer-dependent row. Trigger: first aarch64 Linux box, or any box without clang. Today's behaviour is right on the two real boxes. Effort: small.
Other unguarded x86 builds in c6selftest: only cards.py:8261 `build_cell(d3, "c6_hex32","V","on",0,8)` -- it runs with COMPILE_OK False and is refused at the gate before any compile (SystemExit2 at line 798), so it needs no x86 on the Mac: safe. `selftest` (6835-6885) builds no layers. No other unguarded x86 build found.

### GENFORM-5 (doc) diffstat claim holds; one non-memfn file touched
`git diff --stat 6882e448a c448438d8` (denylist excluded): docs/dev/lanes/CLAUDE.md (+2), memfn/tests/span_forms/NOTES.md, memfn/tests/span_forms/cards.py only. Nothing under src/, memfn/src, lib/, cli/. The CLAUDE.md hunk is the lanes index, allowed by the brief. Claim "no emitted byte or kit/pcrec code moves" VERIFIED.

### Standing questions
Sibling of a family: yes (GENFORM-2: run_scan_edge_dispatch.sh `rx_search`, loud). General form + unlocks: a `read the code the entry reaches, refuse on zero heads` layout reader (GENFORM-1) unlocks pool proofs that are right at -O3/-Os and under future gcc inlining changes, trigger: the next compiler bump or a new LAYER row with another level; the layer-derived buildability (GENFORM-4) unlocks arm Linux and clang-less boxes.

## PROBED-AND-HELD
- Diffstat outside span_forms/CLAUDE.md index: 0 files (1 diff, 3 files).
- layout_heads start-of-function filter: the wrapper's `jmp` to a lower address (backward) is excluded by `>= start` (reasoned, both layouts).
- build_cell at 8261 under COMPILE_OK False: no compile happens (1 site).
- ~14 nm/objdump readers classified (GENFORM-2); 0 silent siblings.

## End
CRITIC COMPLETE
