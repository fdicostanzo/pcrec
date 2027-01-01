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

## Results (READ; main's census: lane/r71c-linux 0f4cacefb, `r71c_census.tar.xz`, sha256 4e7983a2..0badb6, checked)
- **Run and reading.**
  - Compilers: gcc 15.2.0 and clang 21.1.8, x86_64.
  - 5,560 (leg, row, arm) read; 0 not read.
  - Reading: `r71c_evidence/linux/census_read.txt`, from `census_read.py census.tsv gcc clang`. The rows are in
    `linux/census.tsv`.
  - Walk figures are taken jumps for a walk of k = 0, 1, 2, 3, 4 bytes (walk_r).

### (a) gcc 15.2: exp1 still STOPS by a taken jump on **347 of 556 rows**
The list of rows is `linux/gcc_exp1_taken_ids.txt`.
- **By the night's B shape:**
  - Of B's 25 tight-loop rows (1 jump a byte), **0** stop taken under exp1. All 25 fall through: 16 walk 0,1,2,3,4 and
    9 walk 0,1,2,3,4 with B's own 0,1,2,3,4.
  - Of B's 531 fused rows (2 jumps a byte), **347** stop taken and 184 fall through.
- **The shape: ONE taken `jne`** to the hit path (stop_j = 1 on all 347).
  - 335 rows walk 1,2,3,4,5 (k + 1) and 12 walk 1,3,4,5,6.
  - READ on M131b132db4, M11625008f3 and Md120851a77 (`s/gcc/*.exp1.s`). gcc merges the guard into the loop and puts the
    loop right after the prologue: `.L16: movzbl; cmpb $0,(tbl,%rax); jne .L39; addq $1; cmpq; jb .L16`. The loop's fall-out
    is the `return 0` epilogue (`xorl; pop x6; ret`), and the hit path `.L39` sits AFTER the `ret`.
  - So gcc lays the end-of-subject exit inline and the landmark exit out of line. This is r70why's M131 shape, and it
    holds on 347 rows, not 1.
- **Jumps a byte:** exp1 is 1.00 on all 556, against B's 2.00 on 531 and 1.00 on 25.
- **Jumps a walk, exp1 - B:**

  | walk | -3 | -2 | -1 | 0 | +1 |
  |---|---:|---:|---:|---:|---:|
  | 0 bytes | | | 16 | 193 | **347** |
  | 1 byte | | | 200 | 344 | 12 |
  | 3 bytes | 184 | 335 | 28 | 9 | |

  - The taken rows pay +1 on an EMPTY walk, break even at 1 byte, and gain from 2 bytes on.
- **Jumps a walk, exp1 - N:** +1 on 347 rows at 0 bytes, 0 on 209. At k >= 1: -2 on 348 rows, -3 on 173, -1 on 34, -4 on 1.
  exp1 never costs more than N on a walk of at least one byte.
- **The night's 21 gcc loser rows:**
  - 9 fall through under exp1: F4084ab1910, F75de44b8e0, Fa190e9e742, Fbd6dcf72ca, M4510456333, M5424f22326, M84afe98c2a,
    M9d928b2e52, Md05ed32ade.
  - 12 stop taken: Ff7b6ad8634, M11625008f3, M131b132db4, M17bc6e42cf, M22fe143c0f, M341144fab5, M4b37bd020a, M83343ce7be,
    Mb2d34219de, Md120851a77, Md979c74bec, Me47070469d.
  - M131b132db4 is one of the 12. It is the one the hand timing measured: it kept +0.37 cycles a byte on dense with this
    shape (r70why cause.md section 4), so this shape can still lose on entry-heavy texts.
- **The other forms (gcc):**
  - exp3 stops taken on 397 rows: the same 345 as exp1, plus 52 where exp1 falls through; 2 of exp1's taken rows fall
    through under exp3.
  - exp2 stops taken on all 556. It is no better.

### (b) clang 21, the call path before the walk: exp1 against N against B
- Medians over 556 rows, instructions / taken jumps / stack stores (spills) / stack loads:
  - **B: 22 / 0 / 1 / 0**
  - **N: 24 / 1 / 2 / 0**
  - **exp1: 21 / 0 / 1 / 0**
- Sums of taken jumps: B 361, N 826, exp1 369. Sums of spills: B 614, N 992, exp1 684. Pushes are 6 in every arm.
- **exp1 - B, per row:**
  - instructions: fewer on 524, same on 23, more on 9 (median -2);
  - taken jumps: same on 518, fewer on 15, more on 23;
  - spills: same on 455, more on 84, fewer on 17;
  - reloads: same on 554.
- **exp1 - N, per row:**
  - instructions: fewer on 542 (median -3), more on 0;
  - taken jumps: -1 on 457 rows, 0 on 99;
  - spills: fewer on 253, same on 275, more on 28.
  - exp1 removes N's entry `jmp` and most of its added spill.
- **The resume path (a failed candidate back to the walk):** taken jumps are 1 in exp1 and B, and 0 in N. The reloads sum
  to B 135, exp1 272 and N 323.
- **The walk (clang):**
  - The stop falls through on all 556 rows.
  - A walk of k >= 1 bytes costs k - 1 jumps, against k + 1 for B (exp1 - B = -2 on all 556 rows).
  - **An empty walk costs 2** on 547 rows, against B's 1 and N's 0, because the guard's hit goes out of line.
- **The r70why short-subject rows**, B / N / exp1, instructions and spills:
  - F284011fad7: 28,1 / 30,2 / 26,2
  - F4934f52338: 26,1 / 29,1 / 24,1
  - F0184f57d49: 22,1 / 22,1 / 20,1
  - F07f32749bb: 35,2 / 42,6 / 35,3
  - F0e6e54eb6c: 37,3 / 37,4 / 32,2
  - F33fee6bacb: 22,1 / 22,1 / 21,2

### The form this lane would take: exp1 (as written, tcheck's VARIANTS['exp1'])
- Among the forms censused, exp1 is the best by the asm on both compilers:
  - On gcc it is never worse than N on a walk of at least one byte.
  - It falls through on every row whose B already walks at 1 jump a byte: the 25 rows where N had nothing to save and
    lost most.
  - On clang it gives back B's call path (shorter than B on 524 rows) and N's one-jump-a-byte walk.
  - exp3 and exp2 are worse on gcc (397 and 556 rows stop taken) and no better on clang.
- **The census does NOT show that the stop falls through everywhere.** 347 of 531 fused rows keep one taken `jne`, and
  there the form pays +1 jump on an empty walk (gcc, against B and N). On clang an empty walk costs +1 against B on 547 rows.
- So by the jump count, exp1 - B is +1 at k = 0, 0 at k = 1 and negative after, on 347 gcc rows. The hand timing showed on
  M131b132db4 (this shape) that the jump count does not settle it: +0.37 cycles a byte remained on dense.
- Whether exp1 goes is a TIMING question on those 347 rows' entry-heavy texts (dense, shdense) and on clang's short
  subjects. The 12 night losers in the taken group are its sharpest cases. Nothing in the walk line alone makes gcc put the
  landmark exit inline on those rows: the two extra hints tried made it worse.

## Patterns for the suite
None. The census compiles and reads machine code only. No answer is computed, so none was questionable.

## STATE AT HANDOFF
STATE: done. The census was read from main's tarball (lane/r71c-linux 0f4cacefb, sha256 checked); (a) and (b) are in Results.
OWED: none (R-0 complete: compile only, nothing timed, nothing built).
Last ruling applied: R-0.
