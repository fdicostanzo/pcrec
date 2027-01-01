# r71gate: the gcc pre-check's reader mended (kit lane, opus)

Lane r71gate, 2026-12-31, on `lane/memfn-r71` (worktree `worktrees/r71`, tip 26331b5f7 at start). Charter:
`r71_rulings.md` R-3; R-0..R-2 bind. No kit code, no bar, no population and no verdict logic of the reader
(`r71t_read.py`) was changed; nothing was timed.

## The stop (main's gcc leg, 22:56)
`pre71.sh` over 684 rows on x86 gcc 15.2: answers-fail 0, jumps-off 3, all `?` from R-70's `jumps.py`, all among R-70's
556, all on arm `new` (E, exp1): M9fdf3a8319 (probes 5, `branch jne before a test of the probed value at 721`),
M3757682ad4 and M577e354251 (probes 6, same at 923).

## Why jumps.py prints `?` there, and what walkstop.py reads
- jumps.py's x86 PROBE rule takes any `cmpb`/`testb`/`movzb` on the walk line whose address holds a register a `movzb`
  on the line loaded within six instructions. That also admits a FALSE probe: a `movzb` of the NEXT subject byte indexed
  by the byte just loaded (shape `movzbl (%rdi,%r8),%eax .. movzbl 1(%rdi,%rax),%r8d`, walkstop.py's own docstring). For a
  `movzb` probe, jumps.py then requires a `test`/`cmp` of the loaded register before the first conditional branch; after
  a false probe the next branch is the walk's own bounds or hit branch (`jne`), so it returns `?`, and ONE unreadable
  probe anywhere in the file makes the whole row `?` (it reads every inlined copy: `_search`, `_next`, `_next_n`).
- r71c's walkstop.py imports jumps.py's parser, probe rule and search, and DROPS those false probes (a table read shares
  no address register with the load that fed it, other than the loaded one); its `perbyte` is the steady loop of the
  `_search` copy, the one entry loopstep's timed driver calls (`P##_search`, `loopstep_evidence/run.py`). Its branch rule
  (`edges`) is jumps.py's `miss_edge` unchanged and runs on every copy's probes, so the only way it reads a row jumps.py
  cannot is that the failing probe is not in its set: a false probe.
- r71c's Linux census (same gcc 15.2, same `-O2 -g -w -S`, lane/r71c-linux 0f4cacefb) reads the 3 rows' exp1 with
  walkstop.py: probes 1, **perbyte 1.00**, stop `fall`, walk_r `0,1,2,3,4`; the other copies' stop `taken`
  (`others:tn__next=taken,tn_next_n=taken` on M9fdf3a8319, `tn_next_n=taken` on the two). The failing index (721, 923)
  is past the `_search` copy's ~390 instructions in the census disassembly: most likely in a `_next`/`_next_n` copy, where
  the hinted stop is TAKEN. INFERRED, not read: **the 3 rows' exp1 `.s` are NOT in the tarball** (it keeps the `.s` only
  where the `_search` stop is TAKEN; these 3 fall), and there is no x86 gcc on the Mac. The census's exp1 text is the
  lever's output byte for byte but for the `#include` name (checked on F0184f57d49: `build/pcrec -p tn --memfn=walk-rotated`
  against the census `.c`), so the gate's `.s` is the census's modulo the symbol prefix.

## The mend, and why (a) over (b)
(a) chosen: the gcc gate reads E with walkstop.py. `jumps71.sh` runs R-70's jumps.py as before (RECORDED, columns
`probes jumps loops`) and walkstop.py on the same `.s` (`| cut -f5`, a non-figure is `?`) into a new column `walk`;
`pre71.sh` gates on `walk` (`$7 != "1.00"` where it read `$5`): same rule, E must read 1.00 on every row, a `?` a STOP.
walkstop.py is added to this branch byte for byte from lane/memfn-r71c (blob ec8e763d5, the same path, so the merge adds
one identical file). Both jobs' `found()` list it.
Why not (b): teaching jumps.py the shape edits R-70's frozen reader in place, which R-70's evidence and walkstop.py itself
import; the false-probe filter already exists, is census-validated (132/132 against jumps.py, all 556 rows x 5 arms on
gcc 15.2), and is scoped to the timed entry. (a) is ~10 changed lines of shell and keeps the gate's purpose.

## Proofs
- **Census, x86 gcc 15.2, the gate's own command** (`walkstop.py S C tn | cut -f5`) on every exp1 `.s` the tarball holds:
  **1.00 on 347 of 347**. census.tsv (walkstop.py on Linux, all `.s`): gcc exp1 **1.00 on 556 of 556**, the 3 rows
  included. jumps.py on all 1300 kept gcc `.s` (exp1/2/3): 1.00 on 1300 (the 3 rows' exp1 are not among them).
  The census's B arm (natural 2-jump walk, the old text): 2.00 on 531 of 556, 1.00 on 25 (no B `.s` kept).
- **The 128 fresh rows' x86 gcc `.s` are NOT on the Mac** (the census predates the draw). Main's earlier Linux pre-read
  of them was clean: jumps-off 0.
- **Self-test** `r71_evidence/time/gate71_selftest.sh SCRATCH`: three x86 gcc 15.2 `.s` from one census file
  (F0184f57d49 exp1, kept in `r71gate_evidence/`): `real` jumps.py 1.00 walk 1.00 pass; `fprobe` (the 3-row shape,
  RECONSTRUCTED by hand: a false probe then a `jne` before a test of it) jumps.py `?` (`branch jne before a test of the
  probed value`) walk 1.00 pass; `twojump` (MUTANT: an unconditional `jmp` on the probe's miss side, 2 taken jumps a
  byte) walk 2.00 **STOP**. `gate71 selftest: 3 of 3` (`r71gate_evidence/selftest.mac.txt`).
- **Mac, pre71 over all 684 rows**, gcc-16 arm64 (gated) + clang x86-64 (recorded), the mended scripts:
  `pre gcc-16+clang -target x86_64-apple-macos COMPLETE rows 684 answers-fail 0 jumps-off 0 gated yes verdict ok`
  (`r71gate_evidence/pre_all.mac.txt`, the whole `jumps.tsv` beside it). walk: gcc-16 E 1.00 on 684/684, clang x86 E
  1.00 on 684/684. The readers differ ONLY on clang x86 E, 201 rows: jumps.py `?` (`branch je before a test of the
  probed value`, the same class; it was recorded, never gated, the rule's "53 of 128") where walkstop.py reads 1.00.
- **NATURAL MUTANT, same run**: arm `base` (B, the old text) on gcc-16 reads walk **2.00 on 651 of 684** (1.00 on 33);
  pre71's gate expression (`$7 != "1.00"`) applied to those rows counts 651 off, i.e. a STOP. (Applied to B's rows
  by hand; the job gates E only, as before.)
- The reader's own self-test (`r71t_read.py --selftest`, which drives the real pre71.sh over 3 rows, gcc-16 and clang): `selftest: 35 of 35` (`r71gate_evidence/reader_selftest.mac.txt`).

## Files
- `docs/dev/lanes/r71_evidence/time/jumps71.sh`, `pre71.sh` (the gated column), `gate71_selftest.sh` (new),
  `110-main-r71time-gcc.job`, `111-main-r71time-clang.job` (`found()` only).
- `docs/dev/lanes/r71c_evidence/walkstop.py` (from lane/memfn-r71c).
- `docs/dev/lanes/r71time_rule.md`: §Before the timing names the gated reader; "What differs" item 11. Line 1 unchanged:
  the rule's sha moved, the kit re-freezes and re-pins RULE_SHA (R-4).
- `docs/dev/lanes/r71gate_evidence/`: the fixture (`F0184f57d49.exp1.{s,c}`), `selftest.mac.txt`, `pre_all.mac.txt` +
  `pre_all.jumps.mac.tsv`, `reader_selftest.mac.txt`, `census_exp1_walk.tsv` (347 rows), `census_all_jumpspy.tsv` (1300).

## STATE AT HANDOFF
STATE: delivered. Last ruling applied: R-3. RULE_SHA in both jobs is now stale by design (the rule moved): the kit
re-freezes (R-4).
OWED: none for R-3 on the Mac; the gcc gate's reading of the 128 fresh rows and of the 3 rows' own `.s` on x86 gcc is
main's job run (it re-runs `pre71.sh` in the leg).
