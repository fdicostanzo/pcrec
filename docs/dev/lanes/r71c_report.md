# r71c: R-71's first step, a compile-only census of the hinted walk (R-0)

Lane r71c (opus). Branch: `lane/memfn-r71c`, cut from lane/memfn-r70why 22ad231cc. Rulings: `r71c_rulings.md`.
Evidence: `r71c_evidence/`. This lane does no timing and builds no kit. It writes nothing under `src/`, `cli/`, `lib/` or `memfn/`.

## The question (R-0)
The census covers the 556 rows of `r70_evidence/time/pop.tsv`, with the exp1 form (the walk's guard written
`__builtin_expect(C, 1)`) or a better-justified form. It asks two things:
- **(a)** how many rows still STOP by a taken jump on x86 gcc 15.2 -O2, and which ones. It also gives the jumps a byte and a
  walk, exp1 against B.
- **(b)** what the form does to clang 21's call path before the walk (instructions, spills and jumps), exp1 against N against B.

## The instrument
- **`walkstop.py`** extends `r70_evidence/jumps.py` and imports its parser, probes and next-probe search. It reads how the
  walk enters, steps and stops from the `-g -S` text. Its header has every definition. The main ones:
  - The walk is read in `<p>__search` only. That is the copy a `_search` call runs, and the night's `e` and `h` units
    call it. The walk's inlined copies in `_next` and `_next_n` are listed in the `note` column and are not counted.
  - STOP = the taken jumps from a steady-loop probe's HIT edge to the first instruction of the hit path, which is the code
    of lines L+2..L+15. L+1 is always `if (landmark_position >= subject_length) return 0;`, on all 556 rows.
  - WALK(k) = the k miss edges plus the stop, from the first probe that the failed-candidate resume reaches.
  - CALL PATH = the fewest-instruction path from `<p>_search` to the first probe. Along it the tool counts instructions,
    taken jumps, pushes, stack stores (spills) and stack loads (reloads).
  - Against jumps.py it adds one thing: it drops false x86 probes. Such a probe is a movzb of the next subject byte
    whose index register is the last byte's register; clang F07f32749bb exp1 has one.
- **`variants.py`** holds the forms, each ONE substitution at the walk line:
  - B: the night's ta.c, or tcheck `plain`.
  - N: the night's tn.c.
  - **exp1**: tcheck's own VARIANTS['exp1'], imported.
  - exp2: exp1 with the loop's bound term hinted true.
  - exp3: exp1 with the whole loop condition hinted.
- **`census_cmd.sh`** is the one compile-only command for main's box. **`census_read.py`** prints (a) and (b) from its
  `census.tsv`.

## Self-test (READ; `r71c_evidence/selftest/`)
- **On main's night asm** (lane/r70why-linux 86831002c, tarball sha256 8ce5661a..f219, checked), the 33 DETAIL rows, both
  legs, B and N (`linux_night_asm.tsv`):
  - jumps a byte agrees with main's `jumps-{gcc,clang}.tsv` on **132 of 132**.
  - gcc N walks **0,4,5,6,7** for k = 0..4 (k+3) on 21 rows, k+2 on 8 and k+4 on 1. B walks 2k on 25 rows and k on 4.
    All of this is r70why's reading (cause.md section 2).
  - clang B walks k+1 and N walks k+1 with an empty walk at 0 (cause.md 2b).
  - On F284011fad7, clang N's call path is 30 instructions, 2 jumps and 2 spills, against B's 28, 1 and 1, with 1 reload at
    the resume. cause.md 2b describes the same, as the spill, the reload and the entry `jmp`.
- **On r70why's exp1 asm** (`linux_exp1_asm.tsv`; the gcc timing .s files, and main's clang tarball cf7d7722f, sha256
  9a761c38..c7471, checked):
  - gcc: M84afe98c2a and M5424f22326 FALL through (0,1,2,3,4). **M131b132db4 stops by a taken `jne .L55`**: 1,2,3,4,5,
    with its empty walk also taken. This is r70why's P7 reading, reproduced.
  - clang exp1, 6 rows: the stop falls through. A k-byte walk costs **k-1** jumps (B and N cost k+1). **An empty walk costs
    2** (B 1, N 0): the guard's hit goes out of line.
- **Mac, the whole pipeline over all 556 rows** (`mac_census.tsv`, `mac_read.txt`): gcc-16 arm64 and Apple clang 21 x86
  Mach-O, directional only.
  - All 5,560 (leg, row, arm) were read. One B row has no resume run; its walk is still read.
  - gcc-16: exp1 stops taken on 2 rows (M433fbf26f9, M48a74dbccf, `cbnz`), exp3 on the same 2, and **exp2 on all 556**.
    exp2's bound hint moves the landmark exit out of line on arm64, the opposite of its aim. So exp2 is no better form on
    this evidence; the x86 census decides.
  - Apple clang does not stand in for Linux clang 21's call path (cause.md 2b: it shrink-wraps both arms).

## Results
- **(a) and (b): OWED.** They come from main's run of `census_cmd.sh` at 7d4249be2 (sent to the manager 2026-12-31 ~20:40).
- Its output is `$PCREC_TMPDIR/scratch/r71c/census/r71c_census.tar.xz`. Its completion line is `census: COMPLETE`.
- Read it with:
  `python3 -I docs/dev/lanes/r71c_evidence/census_read.py census.tsv gcc clang`
  - (a): the `exp1` line gives `stop TAKEN n`, and the listed rows give their shapes. The `exp1 - B, jumps a k-byte walk`
    lines give the jumps a walk.
  - (b): the `exp1 - B c_ins/c_jmp/c_st/c_ld` lines and `exp1 - N c_ins` give the call path.

## Patterns for the suite
None. The census compiles and reads machine code only. No answer is computed, so none was questionable.

## STATE AT HANDOFF
STATE: stage 1 done (instrument built, self-tested and pushed). The Linux census run is main's.
OWED: (a) and (b), from main's census tarball (census_cmd.sh at 7d4249be2). A fresh agent or this lane reads it with
census_read.py as above, fills Results, and hands back.
Last ruling applied: R-0.
