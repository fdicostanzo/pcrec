# CRITIC SPLICE4: r217 memfn-classjump2 (findings; APPEND only)

## Findings

Lens dir: `/var/tmp/pcrec-claude/scratch/crit-memfn-classjump2/splice4/` (scripts `run1.sh` `run2.sh` `run3.sh` `mut.sh`
`cntrun.sh` `cnt.sh` `cnt.c` `jsplice_cnt.py`; outputs `runs/S1.txt` `S2.txt` `S3.txt` `X.txt` `CNT.txt`, `orc11/out.txt`).
All splice cases: `WD=$L/w CJ_PCREC=$T/build/pcrec [WIDTH=4095] bash $CJ/jsplice_one.sh DOC PAT ROW ALPHA TRIALS MAXN [opts]`
with DOC = the subject doc (or a mutated copy `$L/mut_<name>.md`, block-only replace-all, as jsplice.sh's `mut`).

### SPLICE4-1 CONFIRMED (doc; effort trivial; blast radius §5.2 and §R2 F37) — §5.2's oracle mutant count does not match its record
§5.2 (line 1041): "**30 mutants: 25 killed, 5 survive**". The committed `class_jump/oracle_run.txt` (which the coordinator
re-ran byte-identically) holds **28** `MUTANT` lines: **23 killed, 5 SURVIVED**
(`grep -c '^MUTANT' oracle_run.txt` = 28; `grep -c '^MUTANT.*killed'` = 23; `grep -c SURVIVED` = 5). The doc's own
derivation gives 28 too: "its record holds 25 lines" (rev 1) + "Rev 2 adds 3 `F-v` mutants" = 28. This is r216 F37's
defect class ("mutant counts restated from the re-run") recurring in the very sentence that answers it; §R2's F37 row
claims FIX-NOW done. The killed-count quotes in the same paragraph all match the record (1,395 / 4,501 / 5,783 /
37,215 / 15,870 / 3,604 / 2,734; x86 5 of 5: 26,462 / 396 / 41,808 / 290 / 1,917), and "Of arm 4's 14, 12 killed, 2
EQUIVALENT" is right (13 cs_B4/B4h lines + b4b_known_over). Fix: "28 mutants: 23 killed, 5 survive".

### SPLICE4-2 CONFIRMED (speed / maintenance; effort small; blast radius §2.3 bytes-read bound, §5.3, r216 F9) — the `@PROVED` line (F9's fix) has NO check that can fail
The §2.3 bound "J-loop O(N(2+R))" rests entirely on `@PROVED`'s `G = C + WHI + 1`. Every plant of that line is
ANSWER-EQUIVALENT, so no answer check (splice, oracle, G2-J answers) can ever detect its loss, and §5.3 has no row for it:
- M8 (`G = C + WHI + 2` at @PROVED) is equivalent (the doc says so); I extended it to every row family: 15 cases (J-loop,
  J-front, J-rev, P/J-front, 4a/4c x F-v/F-lane; re-based WLO 2 and WLO -2, REST 8 and REST 1), **0 mismatches** each
  (`runs/X.txt`, X8 lines, ~24-31 k runs each).
- **Deleting the line** (`$L/mut_X14-no-proved.md`, rev 1's text): `[g-z][0-9a-f]{24} --win 1 24 --base 0` and
  `[0-9a-f]{24} --win 2 17 --base 4`, rows J-loop and 4a/F-v: **0 mismatches** (4 cases, 109,526 runs). But the read
  counter (`cnt.sh`, class tests per subject byte, find-all from 0, all-member subject so the REST always fails) at
  `[g-z][0-9a-f]{64} --win 1 64 --base 0`: J-loop **2.000 -> 64.98 reads/byte**; 4a/F-v W16 head 8 **2.000 -> 73.98**.
So the F9 fix moves the bound from O(N(2+R)) to O(NK) with every answer unchanged, and nothing in §5.1/§5.3/§5.6 counts
reads. G2-J's "per-site step budget" (S<TBD-4>) is the natural detector, but the doc sets it as a HANG guard only, and
no cover site has a REST today (§2.3), so even a budget would need a REST site (re-based, or the assertions module).
Fix: a §5.3 row "@PROVED's G line dropped" with a READS-COUNT detector (a step budget at the §2.3 bound, e.g. <= (2+R)·n
+ c class tests per search, on a re-based REST site), or state that F9's fix is unguarded.

### SPLICE4-3 CONFIRMED (doc / maintenance; effort small; blast radius §5.3 S<TBD-4>) — S<TBD-4>'s failure mechanism cannot occur; in the doc's text the plant bites only by a size_t WRAP at C + WLO = 0
§5.3 S<TBD-4>: "the back walk's floor `lo` taken as `C + wlo - 1` ... with lo one low the walk can re-enter a proved
byte forever, a HANG". In the text, `lo = max(C + WLO, G)`, and G >= C + WLO holds after every path except F-lane's
failure (where G < C + WLO and the one extra byte read is the known miss y, after which the window is proved
correctly). So `C + WLO - 1` changes `lo` only when C + WLO = 0, where it WRAPS to SIZE_MAX and the walk is skipped
(a false proof). Plant `X7-lo-minus1` (all three `lo` lines of the block):
- `[0-9a-f]{16}` (WLO 0, so C + WLO = 0 at pos 0), J-loop / 4a/F-v / 4c/F-lane: 7,967 mismatches each, all of the
  form `ref=1[5,21] jump=1[0,16]` (a match claimed at 0): the WRAP, not a hang or an under-read;
- re-based with C + WLO >= 1 (`[0-9a-f]{24} --win 2 17 --base 0` WLO 2; `--base 4` WLO -2; `[g-z][0-9a-f]{24} --win 1 24
  --base 0` WLO 1), the same three rows: **0 mismatches, no fault, no hang** (9 cases, 257,532 runs).
So neither named detector (READS at s + F, the step budget) is what fires: the plant survives at every shape with
C + WLO >= 1 and dies by unsigned arithmetic at the subject start. If the kit spells `lo` in signed or ptrdiff
arithmetic, the row is EQUIVALENT (a mech row that cannot fire). Fix: re-state the row's mechanism (or pick a plant
that can fail, e.g. `lo = C + WLO - 1` with G also lowered), and aim its witness at a search from 0 with wlo = 0.

### SPLICE4-4 CONFIRMED (doc / design-evidence scope; effort small; blast radius §2.4 R-4/F10/F11 claims, §5.6, S<TBD-11>) — the splice's FAILMASK/LASTLANE is a scalar stand-in, not V's block test; W 32 on this Mac is no level at all
The brief's question, answered from `jsplice.py` (lines 174-189): FAILMASK is substituted by
`static inline FMASK cj_failmask(p) { for (i = 0; i < W; i++) m |= (FMASK)!CJ_IN(p[i]) << i; }` (a SCALAR byte loop
of the site's own IN predicate, ONE bit per lane, FMASK = unsigned long long) and LASTLANE by
`(63 - __builtin_clzll(m))`. At `--w 32` on aarch64 that is a 32-iteration scalar loop: there is no 32-lane NEON level
(NEON V's block is 16, neon_v.md), and the kit's V block writer (`vs_w32_block` / `vs_tbl_b`), the NEON `shrn` nibble
mask with LAST = `(63 - clzll(m)) >> 2`, and x86's `31 - __builtin_clz(m)` are none of them in the spliced artifact.
So the splice verifies the doc's INDEX arithmetic (clamps, resumes, bounds, G) around an oracle-perfect mask; it does
NOT verify R-4 ("the last verify part is just that test") or F11 ("the block writer returns its FAIL MASK"): those are
evidenced only by the study headers (`cj.h` NEON W16 nibble masks, `cj_avx2.h` W32 under Rosetta) through the oracle,
which is not the doc's text. The doc never says so: line 265 says only that jsplice "substitutes ... FAILMASK and
LASTLANE", and §R2's F10 row lists "splice-run" as F-v's evidence.
Consequence for the plants: S<TBD-11> (NEON lane shift `>> 2` written `>> 3`) is UNREACHABLE by the splice (one bit
per lane), and the oracle record has no such mutant. It CAN fail: I planted it in `cj.h`
(`CJ_LANE_HI ... >> 3`, oracle.sh's own `mk` swap, `orc11/`): **254,539 mismatches** over the 390,195 cases (rc 1;
B4b, C4b, C4av, C4cv mismatch from K 16). So its only planned detector (G2-JV on armv8-a) is right, but the design-time
evidence for the arm64 reduction is the study header alone. Fix: one sentence in §5.6 stating the mask stand-in and
that the V mask/reduction is the oracle's (and G2-JV's) to check; optionally add the `>> 3` mutant to oracle.sh.

### SPLICE4-5 CONFIRMED (doc / coverage; effort small; blast radius §5.6 table row B, §R2 lines 27 and F1 row) — the battery's 34 "K > 64" declines are K 100 UNPARSED-HELPER declines of every row; the splice reaches arm 4's admitted region only at K 64-66, and never at the derived head 8
§5.6 row B: "224 (190 admitted, 34 decline: K > 64 for the unrolled rows)". In `jsplice_run.txt` all 34 declines are
`[0-9a-f]{100}` / `\w{100}` lines reading **`decline unparsed-helper`**, for J-loop AND all 16 arm-4 rows per class
(`grep '{100}' jsplice_run.txt | grep -c decline` = 34, admitted 0). The unrolled rows at K > 64 are not declined: the
battery never runs them (`[ "$K" -le 64 ] || [ $row = J-loop ]`). The splicer's parse limit is **K <= 66** (the vs
helper becomes a counted loop from K 67: `[0-9a-f]{K}` / `\w{K}` for K 64,65,66 admit, 67..128 decline, my probe).
Consequences:
- §R2 line 27's "432 admitted control sites" and the F1 row's "the control (admitted uniform sites, 432 cases,
  7,128,705 runs)": 34 of the 432 are not admitted; their 237,388 runs (34 x 6,982) compare the unmodified artifact
  with itself. 398 admitted.
- Arm 4's admitted region on the Mac is K >= JUMP_V_K_MIN = 64 (§2.5) with NO upper bound; the splice reaches it at
  K 64 only (battery) — 64-66 with my cases. K = 1000-class behaviour (many back/forward blocks) of the DOC'S TEXT is
  not spliced at all; only the study code reaches it (oracle K 100/256/1000).
- §2.5 derives **JUMP_HEAD 8** at `[0-9a-f]` and `\w` (the classes D-jump admits); the battery splices heads 0 and 4
  only, and the oracle heads 0,1,2,4,7. I ran head 8 (and head >= K: 64 at K 64, 100 at K 66) at K 64/65/66, both
  classes, W 16/32, all four arm-4 rows, plus re-based K 64 shapes (WLO -8, -9; REST below / both sides):
  **68 cases, 0 mismatches, 627,268 runs** (`runs/S3.txt`). So the text holds there; the record should say where its
  coverage stops. Fix: correct the decline reason and the 432; state the K <= 66 parse limit as the battery's
  coverage limit for arm 4 (as §5.6 already does for the `{50}[\s\S]{49}` hole site); add head 8 to part B.

### SPLICE4-6 CONFIRMED (maintenance / plant method; effort small; blast radius §5.6 parts D/P method; cross-lens: SPLICE-J fidelity) — the unroll RANGES of `@J-front`, `@J-rev`, `@POSHEAD-i` are not read from the doc, so no doc-text plant can reach them
`jsplice.py` treats `/* @J-front one line per i = WLO .. WHI - 1 */` (and J-rev, POSHEAD-i) as a bare marker and
hard-codes the ranges (`unroll('J-front', range(WLO, WHI))`, `range(WHI - 1, WLO - 1, -1)`, `range(WLO + 1, WHI + 1)`).
Plant X16 (`.. WHI` -> `.. WHI - 1` in the POSHEAD-i comment, which would leave the probe-adjacent offset untested in
the doc's stated text): the spliced artifact for `[0-9a-f]{16}` P/J-front is **byte-identical** (`cmp` equal). So the
doc's range text is unverified by the battery and the D/P mutant method has a blind spot exactly where an off-by-one
would live (the chain's last offset). Fix: have jsplice.py parse the range from the marker comment (and fail on an
unparsable one), or state that the ranges are jsplice.py's.

### SPLICE4-7 CONFIRMED (doc; effort trivial; blast radius §5.3 S<TBD-3>) — S<TBD-3>'s plant text names two sites, one of them equivalent
S<TBD-3> "the remembered bound one too far (`G = C + WHI + 2`)": the text `G = C + WHI + 1` occurs at the J-loop walk
exit AND at `@PROVED`. At `@PROVED` the plant is EQUIVALENT (M8; my 15 cases over every row family, 0 mismatches:
SPLICE4-2). A mech planter that anchors on the first match in the kit's file may hit either. Fix: name the walk-exit
site (the M4 site) in the row.

### SPLICE4-8 CONFIRMED (doc; effort trivial; blast radius §2.4 admission, F42) — the `_Static_assert(JUMP_V_K_MIN >= WF_VBLK_MIN)` floor guarantees the proof's K >= W only through V's per-K block choice
WF_VBLK_MIN is 16 (`memfn/src/window.h:298`), and V picks the block per K (`window_vform.c:99`: 32 iff k >= 32, else 16).
The text's proof needs K >= W of the block USED (back clamp `C + WLO`, forward clamp `r + WHI + 1 - W >= r + WLO`).
With a level's W 32 at K < 32 the text over-reads: `[0-9a-f]{20}` 4a/F-v and 4c/F-lane at `--w 32 --head 0`: **CRASH
rc=138** (guard page) both. Harmless at the Mac's JUMP_V_K_MIN 64, but G2-JV's force lever (`jump-vector-kmin=W`) and
any per-target re-derivation sit at the floor. Fix: say "W = V's block for this K" where §2.3 substitutes W, or
assert K >= W at the row. (jsplice.py also admits K < W silently; only jsplice.sh's `[ "$K" -ge $w ]` keeps it out.)

## PROBED-AND-HELD

Minimum witness lengths reached: subjects n < MAXN = 80 (K <= 32), 4K (K 33-66), 100-264 (failing-REST / re-based);
K 16..66 (the splice parse limit, SPLICE4-5); W 16 and 32; heads 0, 2, 4, 8, and >= K; WLO from -25 (declined) /
-12 to +10; REST below, above and on both sides; subjects ending at a guard page and starting after one (jdrv.c).
Read counts at n = 65,536, 131,072, 262,144.

**Arm 4's text on real artifacts (the ONE QUESTION): HELD.** 436 admitted+declined shape cases, 0 mismatches, 0 faults:
- `runs/S1.txt` (112 cases, 1,798,688 runs): head 2 (never in the battery) at W 16, K 16/17/20/31 (`[0-9a-f]`, `\w`);
  K 32/33/47/63/64/65 at W 16 and 32 (K = W, W + 1, non-multiples); `\w` K 32/33/63/65 at W 32; W 32 K 63/65 heads 0/4.
  All four rows (4a/4c x F-v/F-lane).
- `runs/S2.txt` (256 cases, 228 admitted, 28 = the K 80 site `decline unparsed-helper`; 2,264,712 runs): re-based shapes
  at W 16 AND 32 (the battery's part C ran arm 4 at W 16 only), heads 0/2/4, plus J-loop/J-front/J-rev/P/J-front:
  `\w{48}` windows 4..39 base 10 (K 36, WLO -6, REST both sides), 0..31 base 5 (K 32 = W, WLO -5), 8..47 base 20
  (K 40, WLO -12), 10..42 base 0 (K 33, WLO +10); and FAILING-REST shapes (a REST of another set, `[g-z]`, subjects over
  hex + g/z: 116 cases, 1,022,576 runs): `[g-z][0-9a-f]{24}` WLO 1 / -2, `[0-9a-f]{40}[g-z]` REST above, WLO 0 / -7,
  `[g-z][0-9a-f]{64}` WLO -8.
- `runs/S3.txt` (68 cases, 627,268 runs): head 8 and head >= K at K 64-66 (SPLICE4-5).
- Hand-check of the text against §2.4's proof: every block read lies in [C + WLO, C + WHI + 1) (back) or
  [r + WLO, r + WHI + 1) (forward) given K >= W; G >= C + WLO on every path but F-lane's failure, where [C + WLO, G) is
  empty; `r + CHI < N` precedes every forward read and the TEST of a forward pass (X11 below shows CHI, not WHI, is
  needed); C strictly grows on every `continue` (r >= C + 1).

**Plants (sub-part a): HELD** except SPLICE4-1/3/4/6/7.
- Doc-text mutants M1-M10, MP1-MP3: record re-read line by line (`jsplice_run.txt` 884-893, 932-934): 7 mismatch +
  M5/M6 fault, M8 0; MP1/MP2 mismatch, MP3 faults; the runs total 257,460 and 81,305 as §5.6 says; each witness reaches
  its site (M6 at K 20 W 16 is a clamped back block; M2 at WLO -2; M5 a K 32 site whose forward end passes N). M8's
  EQUIVALENT claim holds (argument: the next probe reads exactly the over-claimed byte) and generalises (15 cases).
- My own plants (`runs/X.txt`, 81 cases incl. 4 mis-aimed not-D-hors, 1,426,219 runs): `F-v` resume r + 2 (the splice
  twin of `fv_resume_r+2`) 0 mismatches at 5 cases incl. W 32 re-based — EQUIVALENT confirmed; r + 3 BITES at head 0
  (4 mismatches, K 32: m = e + 1 = r + 1 is the tight case), 0 at head 2 — so r + 2 is exactly the equivalence edge.
  F-lane lowest lane (twin of `fwd_lane_lowest`) 0 at 9 cases — EQUIVALENT confirmed. Back lowest lane (4a) and 4c
  lowest lane: 780-1,063 mismatches each (8 cases). Back lane read as 0 (S<TBD-10>'s spelling): bites (2 cases, K 64
  head 8). 4c tail clamped at `lo`: FAULTS (4). Head guard dropped (`h < JUMP_HEAD`): 4,971 mismatches (4). Forward bound
  on `r + WHI` instead of `r + CHI` at REST-above shapes: FAULTS (8) — the CHI is load-bearing.
- Oracle EQUIVALENT claims, by argument on `cj.h` / `cj_comp.h`: `fwd_lane_lowest` (lanes below f in the clamped block
  are known members, so the lowest failing lane is a miss in [f, end) and excludes [r, m]) TRUE; `b4_resume_m` (s[m]
  misses; p = m still strictly grows) TRUE; `fv_resume_r+2` (m in [e + 1, r + K) lies in candidate r + 1's window) TRUE;
  `c4b_cap_K1` TRUE at EVERY head (r <= q <= e, so r + K <= e + K = fend); `c4b_cap_K2` TRUE only at head >= 2
  (needs r <= e - 1, i.e. q <= e - 2; killed at head 0, as recorded). §5.2's grouping "c4b_cap_K1 and c4b_cap_K2
  (EQUIVALENT at head 2 ...)" understates K1 (equivalent everywhere); wording only. No counter-case exists for any of
  the five.
- §5.6 arithmetic re-added from the record: A 84 + 252 = 336 cases, 2,446,533 + 6,636,624 = 9,083,157 runs; wide
  32,990 + 60,268 = 93,258; 489,264 + 3,032 = 492,296; 246 + 6 = 252 of 260 plants; B 5,520,640 + 1,608,065 =
  7,128,705; C 2,071,289; 2,479,523 hole runs — all match (except the "432 admitted", SPLICE4-5).
- §5.3 rows: S<TBD-1>/2 (M3/M1) bite; S<TBD-5>/14 (part A) bite; S<TBD-7> (M5, and my X11) faults; S<TBD-8> (M6)
  faults; S<TBD-10> bites (X15); S<TBD-11> can fail (oracle, SPLICE4-4); S<TBD-12> (M7, `lastup_keep_first` NEON 2,293
  / x86 290) bites; S<TBD-13> correctly a census (4a/4c are answer-identical: every 4a/4c pair above agrees);
  S<TBD-6>/15 (R0) are not reachable by any splice (no R0 text, no REST at a D-jump site today) — not probed.

**Complexity (sub-part b): HELD, every spelling linear in N; ratios per doubling of n 0.99-1.004.** Counter: my copy
`jsplice_cnt.py` (two-line diff from jsplice.py: CJ_IN and each REST term increment `cj_rd`; FAILMASK counts W per
block), driver `cnt.c`, find-all from 0, subjects: all members, random 16/17, and runs of L = 1..128 members followed by
1 or 2 misses (34 shapes); WORST reads/byte at n / 2n / 4n (`runs/CNT.txt`, 70 builds):
| site | J-loop | J-front / J-rev / P/J-front | arm 4 (worst of 4a/4c x F-v/F-lane, heads 0/8, W 16/32) |
|---|---|---|---|
| `[0-9a-f]{64}` no REST | 1.000 / 1.000 / 1.000 | 1.332-1.333 / 1.968-1.969 / 1.332-1.333 | 2.210 / 2.211 / 2.212 (4a F-v W32 h8) |
| `[g-z][0-9a-f]{64}` win 1..64, failing REST (R 1) | 1.999 / 2.000 / 2.000 | **64.937 / 64.968 / 64.984** (all three) | 2.210 / 2.211 / 2.212 |
| `[g-z][0-9a-f]{32}` win 1..32 (K halved) | 1.999 / 2.000 / 2.000 | **32.984 / 32.992 / 32.996** | 4.292 / 4.293 / 4.294 (4a F-v W32 h8, K = W) |
| `[0-9a-f]{40}[g-z]` win 0..39 base 7 (WLO -7, REST above) | 1.999 / 2.000 / 2.000 | 40.975 / 40.987 / 40.994 | 2.381 / 2.381 / 2.382 |
J-loop = 1 + R per byte (O(N(2+R)) as §2.3 states); J-front/J-rev/POS-HEAD = K + 1 per byte at a failing REST (O(NK),
doubling K doubles it: 32.99 -> 64.98), constant in n; POS-HEAD adds nothing (once per search). Arm 4 stays <= 4.3
reads/byte in every shape (the K = W block clamp re-reads the window per hit); §2.3's arm-4 sentence ("once per
probe hit") gives no per-byte figure — these are it. r216's 1.40 / 1.97 (J-front / J-rev, no REST) reproduce as
1.33 / 1.97 here. Without `@PROVED`: 64.98 / 73.98 (SPLICE4-2).

Budget: 525 splice cases (112 + 256 + 68 + 81 + 4 + 2 + 2) + 72 counting builds = 597 of 700; 1 oracle mutant run; no
timing; no make; the repo untouched.

CRITIC COMPLETE splice4 2026-12-11 02:19
