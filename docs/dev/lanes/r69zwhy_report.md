# r69zwhy: why some rows of R-69's second population (w = d = 0) lose heavily

Lane r69zwhy (opus), branch `lane/memfn-r69zwhy`, worktree `worktrees/r69zwhy`, cut at 965d4d82f, on the Mac. READING AND
LISTINGS ONLY: nothing was timed, and no cycle, instruction counter or branch counter was read. Every instruction and branch
count below is COUNTED BY HAND from a listing. Marks: READ (from a listing in `r69zwhy_evidence/`), HYPOTHESIS (not yet read on
the machine that lost).

## The cause, in plain words

1. **Main's guess is refuted.** O did not have a cheaper bit test or mask that N removed.
   - The test for the byte class is the SAME C expression in O and N for all nine rows (READ: `diff c/O/ID.c c/N/ID.c`). Only
     the loop around it differs. O's text has no bit test and no mask in any of the nine rows.
   - gcc makes a bit test by itself (`sub; cmp; bhi; asr; tbnz` on arm64) for z0098 and z0101, in BOTH arms. For the other seven
     rows it makes none in either arm.
2. **What differs is the loop's shape, not the test.** Under gcc only (`#if defined(__GNUC__) && !defined(__clang__)`), N's
   walk is a pointer loop: `for (; p < l; p++) { if (__builtin_expect(!STOP(*p), 1)) continue; ... break; }`. O's walk is
   `while (c < n && !STOP(s[c])) c++;`.
   - gcc places O's step (`c++; c == n?`) BEFORE the loop head. Every "not a stop" branch of the test lands on the step, and the
     step falls into the head: **one taken branch a byte**, whatever the number of branches in the test.
   - gcc places N's step AFTER the test. A test branch that leaves on "not a stop" jumps forward to the step, and then the
     step's back edge jumps again: **two taken branches a byte** on those bytes. N costs O's one taken branch only when EVERY
     branch of the test falls through on "not a stop".
3. **READ on arm64 (gcc-16 -O2) for z0098 and z0101**, the two bit-test rows. The window test `cmp w4, 37; bhi` leaves on
   "not a stop" (the byte is outside the 64-value window).
   - O: `bhi` lands on the step, then falls into the head: 1 taken branch a byte.
   - N: `bhi` jumps forward to the step, then `bne` jumps back: 2 taken branches a byte.
   - The text "none" (the two rows' 1.63 and 1.66) is, by its name, made of bytes that are not stops. So on that text nearly
     every byte takes this path.
   - Checked by changing one thing: N's own text compiled through its `#else` branch (`-D__clang__`, O's loop shape) gives O's
     loop instruction for instruction (`Nelse` in the listings). Taking the `__builtin_expect` out (`Nnoexp`) does NOT mend
     it: the pointer loop's shape is the cause, not the hint.
4. **For the other seven rows arm64 shows no loss.** Both arms compile to the same loop there, because arm64's `ccmp` folds a
   two-part test into ONE branch. x86 has no `ccmp`, so gcc 15.2 on x86 must split the test into two or three branches
   (clang x86 does: `cmpl $4; jb; cmpl $90; je`, READ).
   - HYPOTHESIS: on gcc 15.2 x86, at least one of those branches leaves on "not a stop". Then N pays two taken branches a byte
     against O's one, as z0098 and z0101 do on arm64.
   - The size of the loss fits this. A loop of about 8 instructions with one taken branch a byte runs near 1 to 1.5 cycles a
     byte on Zen 4. Two taken branches a byte cost at least 2 cycles a byte. That gives ratios of 1.3 to 2.0.
   - This is NOT read on the losing machine. gcc 15.2's x86 listing decides (the command is below). The Mac has no x86 gcc.
     clang x86 compiles O's loop for N as well (the `#else` branch), so it shows O == N for all nine rows. It cannot show the
     gcc-only shape.
5. **No lost skip and no extra load** in any of the nine rows, in either arm (READ, arm64). The one extra cost N has on arm64
   apart from the taken branch:
   - z0108 keeps the index alive beside the pointer: +2 instructions a byte (`mov x2, x6; add x6, x2, 1`).
   - Every row: +1 `sub` a stop (pointer back to index) and +2 `add` a call. This matters little, since these rows' stops are rare.

## Per row (READ on gcc-16 -O2 arm64 unless marked; instructions and taken branches a NON-STOP byte)

The forms: every row in both arms is the kit's compare walk, with a w = d = 0 test (`WT` is `(1)`; z0108's `$` check runs after
the stop). O is the WV `while` walk (pcrec c51bc6c0a). N is the kit's one loop `RX_MF1_WL` with its gcc-only pointer branch
(2e68a0b40). The test is the same C expression in both arms.

| row | class | timed loss (main, x86) | O loop, arm64 | N loop, arm64 | arm64 explains it? | guess (bit test lost) |
|---|---|---|---|---|---|---|
| z0071 | `[Z\xd0-\xd3]` {90, 208-211} | 1.98-2.00, six texts | 8 instr, 1 taken (`add;and;cmp 90;ccmp;bhi`) | 8 instr, 1 taken (same, pointer load) | no: equal; x86 = HYPOTHESIS 2 taken | refuted: no bit test (span 122 > 64), same C test |
| z0065 | `[$\xc3]\|Q` {36, 81, 195} | 1.44-1.50 | 9 instr, 1 taken (`cmp;ccmp;bne` taken to `cmp 195;beq;add;cmp;beq`, falls to head) | 9 instr, 1 taken (`cmp;ccmp;beq;cmp;beq;add;cmp;bne`) | no: equal (layout permuted) | refuted: no bit test in either arm |
| z0074 | `["9y~](?<!y)` {34, 57, 126} | 1.44-1.50 | as z0065 | as z0065 | no: equal | refuted |
| z0069 | `[\x97-\x99\xb5]` {151-153, 181} | 1.25-1.33 | 8 instr, 1 taken | 8 instr, 1 taken | no: equal | refuted: gcc makes no bit test in either arm (span 31) |
| z0067 | `[\x113-5]` {17, 51-53} | 1.25-1.33 | 8 instr, 1 taken | 8 instr, 1 taken | no: equal | refuted |
| z0070 | `[\x06\x07-\x0c\x0e]` {6-12, 14} | 1.25-1.33 | 8 instr, 1 taken | 8 instr, 1 taken | no: equal | refuted |
| z0108 | `(?m)([\x02\x03\x12\xfe-\xff])$` | 1.25-1.33 | 10 instr, 1 taken | 11-12 instr, 1 taken (index kept live beside the pointer) | partly: +2 instr a byte | refuted |
| z0098 | `[B-Gag]` {66-71, 97, 103} | 1.63 on "none" | out-of-window byte: 7 instr, 1 taken; in-window non-stop: 9, 1 | out-of-window: 7 instr, **2 taken** (`bhi` to the step, `bne` back); in-window: 9, 1 | **yes** (READ; `Nelse` = O, `Nnoexp` still 2) | refuted: gcc's own bit test is in BOTH arms |
| z0101 | `(?U)[3-8<e]+` {51-56, 60, 101} | 1.66 on "none" | as z0098 | as z0098, **2 taken** | **yes** | refuted |

Per stop and per call (all rows): N adds 1 `sub` a stop and 2 `add` a call. Both arms keep the bound test after a stop
(`cmp x1, x2; bls`). These stops are rare (`rare`/`mid` strata), so this does not move the rows.

## The Linux command (gcc 15.2's x86 listing, from job 106's build)

Run as `pcrec` on the Linux dev box. It reads only B and writes only into a scratch folder:

```
B=/var/tmp/pcrec-pcrec/scratch/r69ztime/build-2e68a0b40; T=/var/tmp/pcrec-pcrec/scratch/r69zwhy; mkdir -p $T
for i in z0071 z0065 z0069 z0074 z0101 z0098 z0067 z0070 z0108; do
  for a in O N; do objdump -d --no-show-raw-insn $B/so/$i.$a.0.so | awk '/<rx__search>:$|<rx_search>:$/,/^$/' > $T/$i.$a.dis; done
  gcc -O2 -w -fPIC -S -D__clang__ -I $B/c/N -o $T/$i.Nelse.s $B/c/N/$i.c       # one change: N's text, O's loop shape
  gcc -O2 -w -fPIC -S '-D__builtin_expect(a,b)=(a)' -I $B/c/N -o $T/$i.Nnoexp.s $B/c/N/$i.c
done; tar -C $T -czf $T/r69zwhy_x86.tgz .
```

What to read, per row: in `ID.O.dis` and `ID.N.dis`, the byte loop of `rx_search` (or `rx__search` when gcc kept it; O inlines
it into `rx_search` for some rows, N tail-calls it). Count the instructions and the TAKEN jumps on the path of a byte that is not
a stop.
- The hypothesis holds for a row if N takes 2 jumps a byte where O takes 1.
- `Nelse.s` should then read as O's loop. That is the one-change check.
- The `.so` at placement 0 is the timed object. Its text is byte-equal to `$B/c/ARM/ID.c`, which is the same as this lane's
  `r69zwhy_evidence/c/ARM/ID.c` (reproduced here by fresh builds, see evidence).

## Whether the same loss exists on another route today

- clang: no. N's text compiles to O's loop under clang (READ: clang x86 `rx_search` equal O and N, all nine rows).
- gcc, in the first population (rows with a TEST): r69why's cause was a missing bound branch on the stop path (misses). That is a
  different mechanism from this one.
- This one (the step after the test) is in N's gcc-only pointer loop for EVERY row whose test has a branch that leaves on "not a
  stop". So it also reaches w > 0 rows whose class is a two-branch test. Those were not read here.

## Proposal only (nothing built)

- P1. Lay N's gcc loop out as O's is laid out. One way: emit the gcc branch as a `while` walk on the pointer, then the stop block:
  `while (p < l && !STOP(*p)) p++; if (p < l) { c = p - s; ... }`. gcc then places the step before the head, as it does for O.
  The stop-path bound is still inside the loop's own limit, which is what r69why's H3 credits. This must be checked by listing on
  both arms, then timed.
- P2. For w = d = 0 only (`WT` is `(1)`): emit the `#else` walk under gcc too. `Nelse` shows it equals O's loop. There is no
  TEST, so the pointer loop's stop-path gain (r69why) has nothing to save here.
- Either one is a kit byte move (D207: its pins in the same commit) and needs the owner's build go. This lane built nothing.

## Evidence (`docs/dev/lanes/r69zwhy_evidence/`)

- `c/O/`, `c/N/`: the nine rows' texts (`.c`, `.h`), copied from lane r69zero's Mac bundle
  (`$PCREC_TMPDIR/scratch/r69zero/jf/build/c`). All 18 were REPRODUCED byte for byte by this lane's own builds of c51bc6c0a and
  2e68a0b40 (`make CC=gcc-16 -j4` in detached worktrees `worktrees/r69zwhy-o`, `worktrees/r69zwhy-n`; `pcrec -p rx --features
  all ARGS --pattern PAT`, with ARGS and PAT taken from `fresh69z.tsv`).
- `listings.sh`: the command that made `listings/ID.txt`. Per row it lists the search function for O, N, Nelse, Nnoexp,
  O.lons0 and N.lons0 (gcc-16 -O2 arm64), then clang x86 O with an O == N md5 line.
  - `lons0` is `--param logical-op-non-short-circuit=0`: branchy ORs, the nearest arm64 gets to a target without `ccmp`.
  - Under `lons0`, gcc-16 lays N's branches as fall-throughs for z0071, z0065 and z0074 (1 taken a byte in both arms). So
    whether x86 gcc 15.2 picks the bad sense for those rows is open until the Linux listing.
- `listings/*.txt` are regenerable: `listings.sh EVID OUT` on the Mac.

## Standing questions (docs/design/CLAUDE.md)

- **Measurement regime:** relevant as a limit. The loss was timed on gcc 15.2 x86, Zen 4. This lane read gcc-16 arm64 and clang
  x86 listings, which are DIRECTIONAL. The x86 gcc reading is owed to main (the command above).
- **Independent control:** relevant. The one-change variants are the control: `Nelse` (N's text, O's shape), `Nnoexp`, `lons0`.
  So are the O texts, reproduced by an independent build.
- **What moves when data is regenerated:** not relevant. Nothing here reads data. The texts move only with pcrec's or the kit's
  emitted bytes.

## Patterns for the suite

None. No answer was argued, and the arms differ in speed only, not in matches.

## STATE AT HANDOFF

- STATE: delivered (reading done on the Mac; the x86 gcc 15.2 reading is main's, command above). Rulings file
  `docs/dev/lanes/r69zwhy_rulings.md`: empty at every checkpoint. No ruling applied.
- Branch `lane/memfn-r69zwhy`, pushed. No file under `src/`, `memfn/src/` or `r69zero_evidence/` changed.
- Left on the box:
  - detached worktrees `worktrees/r69zwhy-o` (c51bc6c0a) and `worktrees/r69zwhy-n` (2e68a0b40), with their `build/`, for
    `scripts/wtprune`.
  - A worktree `.claude/worktrees/agent-aa306e2edc13be55b` (detached at fdeaf4132, unchanged). It was made by a helper agent
    asked for an x86 gcc reading in the cloud, and it ran locally instead. It changed nothing, and the Agent tool says it is
    auto-cleaned when unchanged; main should check it is gone.
  - The Mac suite lock was taken 13:04 and released 13:08.
- OWED: gcc 15.2 x86 listings of the nine rows (main, Linux, command above); then the one-change check `Nelse` on x86.
