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

## R-1: the bit test R-69 took out

- **(a) What was given for taking it out: a measurement, plus the cost of a second row.**
  - Source: `docs/design/memfn/walk_bound.md` rev 3 §3.1 (commit b100ce22b, lane r69d3) and `memfn/docs/ideas.md`, entry
    "2027-01-01 — the window search's one loop: the stop set as one bit test at four compares".
  - The figures are MEASURED on R-67's night (gcc 15.2 -O2, Zen 4; `docs/dev/lanes/r67time_result/README.md` and `cells.tsv`):
    - at three compares the bit test read 1.041 of O on natural texts, with 24 of 52 cells over 1.10. Compares read 0.897,
      with 0 of 68;
    - at four compares the bit test read 0.870 (1 of 52 over 1.10), against 0.915 for compares (0 of 68).
    - ideas.md gives the loss at three as the bit test's own instructions (12 a byte against 9, g0075 read).
    - ideas.md marks these as a lead, not a result: the reading came after the verdict, on different patterns in each column.
  - Main's reasons (r69d_rulings.md R-2 item 1): it loses at three. At four, a lead of about 5 % does not pay for a second row,
    a calibration draw, a two-population job and a landing that differs by outcome (D77).
- **(b) How many of the 365 walk sites held it in O: 0.**
  - The kit's bit test (`wl_bits`) was only ever on R-67's branch (09465a29e, `memfn/src/window_find.c`). Main at c51bc6c0a has
    no `wl_bits` (READ: `git grep wl_bits c51bc6c0a -- memfn/src src` finds nothing).
  - So O's TEXT never held a bit test. O and N write the same compare chain at every site.
  - 91 of the 365 census rows were CANDIDATES (43 at three compares, 48 at four; walk_bound.md §3.1).
  - Separately, gcc itself makes a bit test out of the chain at some sites, in BOTH arms alike. Examples on arm64: z0098,
    z0101, z0045's window test, g0004 and g0024's `\b`.
- **(c) Rows of each population in the former bit-test class** (the `bits` column, written at draw time):
  - `fresh69.tsv`: 32 of 190 (19 at three compares, 13 at four).
  - `fresh69z.tsv`: 24 of 133 (13 at three, 11 at four).
  - Of this lane's rows, z0067, z0069, z0070, z0098 and z0101 are in the class. z0071, z0065, z0074, z0108, g0004, g0024 and
    g0060 are not.
  - So the class cannot explain the two worst rows: z0071 (2.00) and g0004 (1.82 to 2.00) are outside it.

## R-2 (1): why the `wt one` rows lose together and the rows with a real window test win (READ, arm64, all 133 rows)

- `backedge.py` (evidence) compiles every row of fresh69z.tsv in both arms (gcc-16 -O2 arm64). It classifies the back edge of
  the search function's byte loop:
  - `cond`: the loop closes on a conditional jump, so a non-stop byte can take ONE jump;
  - `uncond`: the byte path ends in a block that ends in an unconditional `b` back to the head (two taken jumps on that path).
- Result (`backedge.tsv`):

  | rows | O back edge | N back edge |
  |---|---|---|
  | 65 `wt one` | 65 cond, 0 uncond | 65 cond |
  | 68 `wt test` | 39 with an uncond back edge, 29 cond only | 1 uncond (z0084), 67 cond |

- **Plain words.**
  - With a real window test, gcc threads O's walk into the test. The walk's `c++` becomes a separate `mov; b head` block, so
    O's common byte takes two jumps. Example z0020 `[r-\xff](?!x)`: O is `ldrb; add; cmp; bhi` (not taken), `cmp; bhi` to
    `mov; b head` (2 taken). N is `ldrb; add; cmp; bls step` (taken), `add; mov; cmp; beq` (1 taken). Same count, 8
    instructions. z0045 is the same.
  - N's one loop removes the second jump. That is where the 0.804 comes from.
  - With `wt one` (the test is `(1)`), O is already a one-jump loop: there is no test to thread. N can only equal it, or pay
    the step-after-the-test second jump where a test branch leaves on "not a stop" (z0098, z0101), plus its small costs
    (+1 `sub` a stop, +2 `add` a call, and z0108's index kept live).
  - So N has nothing to win on these rows and something to lose. That is the 1.035.
- DIRECTIONAL: arm64 shows the class split. It does not show the x86 size of the loss; gcc 15.2's x86 listing does (below).

## R-2 (2): undecided rows and placement

- **Naming the undecided rows is OWED.** Main's two void `verdict.txt` files are not on this branch yet (fetched at 13:15,
  nothing under `r69zwhy_evidence/linux/`).
- **What in O's text can make its cost depend on placement.** This is a HYPOTHESIS for x86. The listing tool below decides it
  per row, with no time.
  - The job's four placements move the whole function by 16 bytes at a time inside a 64-byte line (`.p2align 6` then
    `.skip 0/16/32/48`).
  - A byte loop of 17 to 48 bytes therefore sits inside one 64-byte line in some placements and crosses into a second line in
    others. Zen 4's op cache and fetch work on 64-byte lines and 32-byte blocks, so a crossing loop can cost more a byte in
    those placements only.
  - O's `wt test` loops are the exposed ones. Their `mov; b head` block lies outside the loop's straight line, so the loop
    touches more lines. The loops are also longer (about 40 to 60 bytes with the threaded test).
  - Directional example (clang x86, O, z0071; `loopplace.py` on the four placements): the byte loop is 32 bytes. Its head sits
    at offsets 16, 32, 48 and 0 of its line, and at offset 48 it crosses into a second 64-byte line.
- **The tool:** `loopplace.py OBJDUMP FILE..` lists, for every byte loop of each placement's object, the head's offset in its
  line, the loop's bytes, and the 64-byte lines and 32-byte blocks it touches.
  - A row whose line or block count changes across its four placements is a placement-dependence candidate.
  - A rule whose null must hold could exclude those rows before any time, or add placements at a finer step.

## R-3: g0004, g0024 and g0060 (the first population; O c51bc6c0a, N 2e68a0b40; texts emitted by this lane's builds)

- **g0004 `\b([\xbc-\xff]{3})\b` and g0024 `\b([\x00-!]{3})\b`.** The stop is ONE compare (`>= 188`, `<= 33`). gcc's only bit
  test is in the `\b` test, in both arms.
  - arm64, a non-stop byte: O is `add; add; add; cmp; bcs; ldrb; cmp; bls` (8 instructions, 1 taken). N is
    `cmp; beq; add; ldrb; cmp; bls` (6 instructions, 1 taken).
  - So arm64 shows N AHEAD here, and the loss is x86-only.
  - Main's figures, 4,097 against 8,193 cycles for 4 KB, are 1.00 and 2.00 cycles a byte. Zen 4 takes at most one taken jump
    a cycle, so a loop held to exactly 1 and exactly 2 cycles a byte is, most simply, a loop with 1 and 2 taken jumps a byte.
  - HYPOTHESIS: gcc 15.2 x86 lays N's loop with its step after the test, with the non-stop exit jumping to it: the same shape
    as z0098 on arm64. Here the single compare's sense decides it: for `b >= 188`, "not a stop" is the jump.
  - The x86 listing decides this. If it shows 1 taken jump a byte in N, then this is the SECOND cause main names.
- **g0060 `([\x11-\x1a\x18;])\s(\w)`.** arm64: O is `add; mov; cmp; bcs; ldrb; sub; cmp; and; ccmp; add; bhi` (11
  instructions, 1 taken). N is the same, less the index bookkeeping. On arm64 N is not behind; x86 decides.
- One cause covers every loss read so far: z0071, z0065, z0074, z0067, z0069, z0070, z0108, g0004, g0024 and g0060. N's
  gcc-only pointer loop places the step after the test, and gcc sends a "not a stop" exit to it by a jump. On arm64 that is
  READ only where a test branch's non-stop sense is the jump (z0098, z0101). Everywhere else it is x86-only, until the
  listing reads it.

## The Linux command (gcc 15.2's x86 listing, from the two builds; run after the timings, R-1)

Run as `pcrec` on the Linux dev box. It reads only the two build dirs and this branch, and writes only `$T`:

```
M=/home/pcrec/projects/pcrec; T=/var/tmp/pcrec-pcrec/scratch/r69zwhy; mkdir -p $T/z $T/g
git -C $M fetch -q origin lane/memfn-r69zwhy
git -C $M show FETCH_HEAD:docs/dev/lanes/r69zwhy_evidence/loopplace.py > $T/loopplace.py
dis() { objdump -d --no-show-raw-insn "$1" | awk '/<rx__search>:$|<rx_search>:$/,/^$/'; }
B=/var/tmp/pcrec-pcrec/scratch/r69ztime/build-2e68a0b40; R="z0071 z0065 z0069 z0074 z0101 z0098 z0067 z0070 z0108 z0020 z0045"
for i in $R; do for a in O N; do dis $B/so/$i.$a.0.so > $T/z/$i.$a.dis; done
  gcc -O2 -w -fPIC -S -D__clang__ -I $B/c/N -o $T/z/$i.Nelse.s $B/c/N/$i.c; done
python3 -I $T/loopplace.py objdump $B/so/*.so > $T/z/loopplace.tsv
B=/var/tmp/pcrec-pcrec/scratch/r69time/build-2e68a0b40; R="g0004 g0024 g0060 g0093 g0083 g0038 g0088 g0059"
for i in $R; do for a in O N; do dis $B/so/$i.$a.0.so > $T/g/$i.$a.dis; done
  gcc -O2 -w -fPIC -S -D__clang__ -I $B/c/N -o $T/g/$i.Nelse.s $B/c/N/$i.c; done
python3 -I $T/loopplace.py objdump $B/so/*.so > $T/g/loopplace.tsv
tar -C $T -czf /var/tmp/pcrec-pcrec/scratch/r69zwhy_x86.tgz z g
```

- The first population's build dir is taken from r69zero's report (job 104). If it is not there, use the 111 job's `B=`
  line.
- What to read, per row, in `ID.O.dis` and `ID.N.dis`: the byte loop of `rx_search`, or `rx__search` where gcc kept it (O
  inlines it into `rx_search` for some rows; N tail-calls it). Count the instructions and the TAKEN jumps on a non-stop byte's
  path.
  - The cause holds for a row if N takes 2 where O takes 1.
  - `Nelse.s` (N's text through its `#else` branch, O's loop shape) should then read as O. That is the one-change check.
  - `loopplace.tsv` answers R-2 (2): per row and arm, does any loop's `lines64` or `blocks32` column change across the four
    placements?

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
- Before either one: the x86 listing must show the 2-taken shape in N's loop. P1 and P2 are aimed at that shape.
  - If g0004's N loop on x86 is a 1-taken loop, there is a second cause. P1 and P2 are then not enough.
  - The bar for P1 is `backedge.py`'s reading extended to x86: no `wt one` row may take more jumps a byte in N than in O.
  - The `wt test` rows must keep N's single back edge.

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
- `listings/*.txt` are regenerable: `listings.sh EVID OUT` on the Mac. They now also cover z0020, z0045 (R-2 (1)), and
  g0004, g0024, g0060, g0093 (R-3). The g texts were emitted by this lane's builds from `r69list_evidence/fresh69.tsv`.
- `backedge.py` and `backedge.tsv`: the back-edge class of every fresh69z row in both arms (R-2 (1)). Its input texts are
  r69zero's Mac bundle (`$PCREC_TMPDIR/scratch/r69zero/jf/build/c`). 18 of them were checked byte-equal to this lane's builds.
- `loopplace.py`: the placement listing (R-2 (2)). Tested on clang x86 objects of z0071 O at the four placements.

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

- STATE: delivered. The Mac reading is done. Two items are owed, below. Rulings file `docs/dev/lanes/r69zwhy_rulings.md`:
  re-read at each commit; the last entry applied is R-3 (R-1 and R-2 are answered above).
- Branch `lane/memfn-r69zwhy`, pushed. No file under `src/`, `memfn/src/` or `r69zero_evidence/` changed. Nothing was timed.
- Left on the box:
  - detached worktrees `worktrees/r69zwhy-o` (c51bc6c0a) and `worktrees/r69zwhy-n` (2e68a0b40), with their `build/`. They are
    for `scripts/wtprune`, or for reuse if main wants more texts.
  - A worktree `.claude/worktrees/agent-aa306e2edc13be55b` (detached at fdeaf4132, unchanged). It was made by a helper agent
    asked for an x86 gcc reading in the cloud, which ran locally on the Mac instead. It has written nothing and has not
    reported. Main should check the worktree is gone, or prune it.
  - The Mac suite lock was taken 13:04 and released 13:08.
OWED: none from this lane (deliver file: `owed: none`). Main holds two open items:
- (1) gcc 15.2 x86 listings and loopplace.tsv for both populations (main, Linux, the command above; main runs it after
  the timings, R-1). These decide the x86 half of the cause row by row.
- (2) The names of R-2 (2)'s undecided rows, once main's
  two void verdict.txt files are committed under `r69zwhy_evidence/linux/`.
