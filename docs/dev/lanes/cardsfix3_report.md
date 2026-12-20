# cardsfix3 report: r261 FIX-NOW on cards.py's layout reader

## Summary
Lane cardsfix3 (sonnet), branch lane/cardsfix3 cut from lane/memfn-cards @ 272616d42. Only memfn/tests/span_forms/cards.py,
its NOTES.md and the lanes docs changed. Premise reproduced first: the critic's probe on the unfixed code printed "pools 36
verdict differs 13". With each loop head measured from its OWN function, the subject and the own-function verdicts agree on all
36 ("verdict differs 0"). **But 13 of the 36 real a64 pools now REFUSE** (23 pass). Per r80 ruling (c) the remedy is the VARIANTS,
and this lane did not touch them or the rules: see "Refused a64 pools" below, a decision for the manager.

## Finding map
| id | disposition | where |
|---|---|---|
| FIDELITY-1 | fixed: heads measured from their own function | `layout_heads`, `layout_of`, `layout_desc`, `pool_proof` |
| FIDELITY-3 | control row (identical bodies, different wrapper distances read ONE descriptor) | row LAYOUT OF |
| CHECKS-3 | control row (backward branch into an earlier function is no head) | row LAYOUT READER |
| CHECKS-1 | argv bound: `layout_argv` factored, `layout_of(exe, a64, run)` seam; a fake objdump lists only the symbols the argv names | row LAYOUT OF |
| CHECKS-2 | pool_proof and c6_prepare driven for real on stubbed builds | row POOL REFUSAL TEXT |
| CHECKS-5, FIDELITY-2 | DOC | NOTES.md (span_forms), this report |
| CHECKS-4, GENFORM-3/4 | PLAN, not this lane | |

## Fix
- `layout_heads(dis, a64)` returns {name: (entry, heads)}: each backward branch target inside its own function, as an offset from
  THAT function's entry (the `>= start` clause kept). Mach-O's leading underscore is dropped from the name.
- `layout_of(exe, a64=None, run=subprocess.run)` returns (rxa_search's address, ((entry, heads), ...) in LAYOUT_SYMS order
  (wrapper, body), never address order). `layout_argv` is the one objdump command (both symbols; binutils note below).
- `layout_desc(at, fns)` builds the descriptor: 64-B/32-B phases from absolute head addresses (entry + offset; the entries when
  no loop), relative layout = tuple of per-function head offsets (`()` for the wrapper). Each function's entry phase is in the
  refusal's suffix `{each function's entry mod 64 / loop heads read per variant: ...}`; it is not in the 3-tuple descriptor
  (entry mod 64 plus the offsets already fix the absolute phases, and the 3-tuple shape is shared with the manifest and
  C6_DISJOINT). The manifest's `layouts` entry is now [p64, p32, per-function offsets]; `layout_from_json` reads it back.
- FIDELITY-2 (doc): GNU objdump honours `--disassemble=` given twice only from binutils 2.45; Ubuntu 24.04's 2.42 lists only the
  last (`rxa__search`). Same heads today (the wrapper is a bare jump); a version-independent read is PLAN.
- CHECKS-5 (doc): c6selftest's row count is pinned nowhere. Mac now 188 rows + 2 SKIPPED (was 187); Linux expected the Mac count
  plus the rows the 2 SKIPs hold.

## Control rows
c6selftest 187 -> 188 rows (POOL REFUSAL TEXT and LAYOUT READER rewritten, LAYOUT OF added). Mutation proof, each mutant applied
to the fixed file and run with c6selftest (restored after; each exit 1, exactly the named row FAIL):
| mutant | red row |
|---|---|
| M4 heads measured from the wrapper entry again (the critic's defect, FIDELITY-1) | LAYOUT OF |
| M1 x86 argv back to `--disassemble=rxa_search` only (CHECKS-1) | LAYOUT OF |
| M2 Darwin argv drops `_rxa__search` (CHECKS-1) | LAYOUT OF |
| M3 `layout_heads` drops the `>= start` clause (CHECKS-3) | LAYOUT READER |
| M14 c6_prepare's tail reverted to the generic text (CHECKS-2) | POOL REFUSAL TEXT |
| M5e wrong rule name in pool_proof (CHECKS-2) | POOL REFUSAL TEXT |
| M6 pool_proof's entry/loop-head suffix removed (CHECKS-2) | POOL REFUSAL TEXT |
| M18 C6_DISJOINT rule text changed (CHECKS-2) | POOL REFUSAL TEXT |

## Refused a64 pools (r261's re-run; the probe is probe2.py adapted to this worktree, output in scratch/cardsfix3/probe2_after.out)
Before the fix: "pools 36 verdict differs 13". After: "pools 36 verdict differs 0": 23 pass, 13 REFUSE. Per-function descriptors
(wrapper entry mod 64, body entry mod 64, head offsets from the BODY entry) of the refused pools, per variant v0..v3:
- c6_hex32 off-a64 and on-a64 (gcc-16), same pools at both layers: heads are ONE loop at body+32 in v1..v3 and body+28 in one
  variant, so the pools differ only by entry phase: V-N (body mod 64: 0,16,16,32 with heads 32,32,28,32), H64 (16,32,32,48; 28,32,32,32),
  H64.b (48,0,0,16; 28,32,32,32), V-body (32,48,48,0; 32,32,28,32). Refusals: "variants 0 and 3 / 1 and 2 of one relative layout
  share the 32-B phases (0,)" (V-N off-a64, V-body; H64 and H64.b add "3 distinct built layouts of 4"). on-a64 V-N passes.
- c6_hexb32 and c6_dig32 on-a64-clang (Apple clang): H64, H64.b, V-body each have IDENTICAL bodies in all four variants (heads
  (48,136) for hexb32, (8,16,24) for dig32 H64/H64.b and (8,16,28) for V-body) and the bodies sit at 4 different phases: "every
  variant shares one relative layout". The variants move only the entry phase (wrapper at 0/8/16/24..., body +4 or +16 from it).
Full table: scratch/cardsfix3/desc.out. The variants themselves would need changing (a pad that changes the body's own
instruction stream, or hex/dig bodies with no alignment-insensitive layout), so per the STOP rule this lane stops there. The a64
half was pre-existing (the argv and `- at` were unchanged by cardsfix2); it now becomes visible. x86 is the open question: main
should print rxa__search - rxa_search and run the prepare.

## Checks run
Mac (arm64), gcc-16, .mac-suite.lock owner cardsfix3, TMPDIR in scratch: `make CC=gcc-16` rc 0; `make strict CC=gcc-16` rc 0;
c6selftest 188 rows, 0 failed, 2 SKIPPED, rc 0; `cards.py selftest`: 222 checks, 0 failed (about 20 min); premise probe before/after above.

## Linux command list for main
From a worktree at this branch after `make -j16`, TMPDIR under the temp root:
1. `timeout 1800 python3 -I memfn/tests/span_forms/cards.py time $PCREC_TMPDIR/scratch/cardsfix3/prep --prepare --cards C6 --patterns c6_hex32; echo rc=$?`
   expect "6 pools built and proved (24 exes), 5 layout-disjoint pairs checked, refused 0"; if refused, lines name the pool, rule
   and `{each function's entry mod 64 / loop heads read per variant: ...}`; the remedy is the variants, not the rule.
2. `timeout 3000 python3 -I memfn/tests/span_forms/cards.py c6selftest $PCREC_TMPDIR/scratch/cardsfix3/c6lin > c6lin.log 2>&1; echo rc=$?`
   expect 188+ rows (the Mac's 188 plus the x86 groups), 0 failed, no SKIPPED.
3. x86 half of the body/wrapper distance: `for e in $PCREC_TMPDIR/scratch/cardsfix3/prep/bin/x_*_v[0-3]_*; do case $e in *.o|*.c) ;; *) echo $e $(( 0x$(nm $e | awk '$3=="rxa__search"{print $1}') - 0x$(nm $e | awk '$3=="rxa_search"{print $1}') )); esac; done | head -8`
   (the four exes of one pool differ if the wrapper-to-body distance moves; the fix makes the verdict independent of it).

## Charter-vs-committed checklist
- Premise reproduced (13/36) and re-run after (0 differ): done. FIDELITY-1, FIDELITY-3, CHECKS-3, CHECKS-1, CHECKS-2: done with
  mutants. CHECKS-5 and FIDELITY-2: NOTES.md + this report. variants/rules/C6_DISJOINT/pool_refusal untouched. Nothing under
  src/, memfn/src, cli/, lib/. Writes only in the worktree and scratch/cardsfix3.
- lanecheck: DONE rc=0 (below).

## STATE AT HANDOFF
Last rulings entry applied: none (cardsfix3_rulings.md empty at every re-read).
Committed on lane/cardsfix3 (cards.py, NOTES.md, lanes CLAUDE.md, this report). Not merged. Lock released. Open: 13/36 a64 pools refuse (variants decision), x86 prepare owed on Linux.
OWED: none
