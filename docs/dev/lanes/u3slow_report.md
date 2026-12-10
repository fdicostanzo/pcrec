# u3slow report: why U3's slower bench cells are slower

Lane u3slow (opus), 2026-12-09. Analysis only: nothing under `src/`, `cli/` or `lib/` changed. The bench window's verdict, its frozen rule and its list of 16 SLOWER cells are taken as given (pcrec-bench ledger `docs/dev/ledgers/2026-12-09-b154-6a59f8296.md`, sections 2.2 and 2.3). This report explains the list.

Tags: **RUN** means a command was run in this lane and the number comes from it. **HAND** means the statement was worked out by reading code or tables, with no run behind it.

## Summary

The owner asked: "Why are they slower? Is it a fixable problem, or a mismatch to the change?" **Mostly fixable.** Three defects in how the DFA path is emitted explain 15 of the 16 slower cells. The remaining one is noise. On hand-patched copies of the emitted C, the fixes bring every loser except one to parity or better against the VM, with answers identical to the VM's. The exception is `grow-nlb-x300` short, and its remaining loss sits on three deliberately adversarial subjects. These counter readings are not timing of record. Some lookaround shapes are worse fits for the DFA than for the VM, but that is the minor part of the story.

- **Long look-behinds (`reach-dense`, `grow-nlb-x300`, `grow-lb-a300` short).** Before each search the DFA re-reads the W bytes the look-behind covers (64 or 300), one table lookup at a time, and each lookup has to wait for the previous one. The VM checks the same bytes only at a candidate, and usually stops after the first byte. **Fixable:** start the re-read at the last byte that resets the look-behind, or compute it directly when the look-behind is a pure count. Tested: x1.64/x1.71 became x0.89/x0.21, and x20 became x0.87.
- **The DFA loses its skip-ahead after the first hit (`grow-lb-alnum36` large, `grow-lb-ab64` large, utf8 `asr-lb-varwidth` x21.9 and `asr-lb-neg`, syntax `lkb-neg`, `end-lb-c-z` with rev-end denied).** At search start the DFA jumps to the rare byte every match must contain, then priming rebuilds the look-behind state there. After that first jump, the shortcuts that would jump again are switched off for look-behind machines, because a jump would need the same priming. What remains is a skip on the look-behind's own first byte (`a`, `i`, or `0xC3`, which are common) or no skip at all. **Fixable, and the design already planned it:** checkers.md 3.10 says to turn these "declined" sites into priming sites when a bench cell loses for want of them. This bench is that trigger. Tested: x21.9 became x1.10, and every other cell in the group reached x0.68-x1.01.
- **Whole-subject `match` cells (`lka-neg`, `lka-pos`, most of `lka-nonatomic`).** Inside a shared library, a DFA artifact's `_match_caps` calls the artifact's own public `_match` through the PLT, an indirect hop of about 5 cycles. On a call that totals about 25 cycles, that hop is the whole difference. This is not a lookaround problem: every DFA artifact built into a shared library pays it. **Fixable:** call a private copy of the function. With the hop removed, `lka-pos` measures x0.70 and `lka-neg` x0.80.
- **Dense `lka-pos` throughput, x1.15.** When matches are dense (10,564 in 256 KB), each match pays about 34 extra cycles. Roughly 20 of those cycles come from a skip check that repeats work the entry check has just done. The rest is the DFA stepping through the 5-byte look-ahead one byte at a time, where the VM compares it in one go. **Mostly fixable** (x1.32 became x1.13 on the dense subject). The small leftover is a minor mismatch.
- **`grow-lb-alnum36` short, x1.011.** This is noise: a 1.9 ns margin with overlapping intervals, and the lever runs fewer instructions. A pinned rerun would settle it.
- **The one real mismatch:** a look-behind that counts hundreds of the same byte, run on a subject that contains exactly such a run. The DFA still walks that run as a chain of lookups, about two to three times. After both fixes, `grow-nlb-x300` short still measures x2.14, all of it on its three `x299/x300/x301` subjects. The only compile-time decline rule that fits ("look-behind reach of 64 bytes or more") would also decline cells that are faster once fixed. **I recommend no decline rule;** if the fixes ship, keep this residue as a known cost.

## Per-cell mechanism

**Method (RUN).**
- **Build.** I extracted the bench pin 6a59f8296 with `git archive` to `$PCREC_TMPDIR/scratch/u3slow/pin` and built `build/pcrec` and `build/pcrec-harness` (`scripts/boxlock run`, nice 19).
- **Compile.** Every cell was compiled with the bench adapter's argv: `-p rx -fcomments --warn-emit-bytes=1 --features all [-e utf8] [--harness=product] [-fno-rev-end]`. The whole form is `(?:P)\z`. Scripts: `u3slow_evidence/scripts/compile_all.sh`.
- **Premise held.** Every artifact's engine/scan stamps match the ledger's columns, and every artifact's emitted-byte count matches the ledger to within the 14-17 bytes of the longer header file name (for example `grow-nlb-x300` 28,434 -> 129,971 against the ledger's 28,418 -> 129,954). No lever artifact was declined at 16,384, which agrees with u3dial's "the size policy declines NONE of the 21 bench patterns".
- **Drivers.** `drv.c` reproduces the bench's `timed_run` modes: search, find-all with the match-start advance and the utf8 advance, and whole-subject. `drvso.c` drives the bench's own `shim.c`, compiled exactly as adapter phase 2 does: `-O2 -std=gnu11 -fPIC -shared -DPB_ARTIFACT=...`, called through `dlsym`.
- **Counters.** `perf stat -e instructions:u,cycles:u,branch-misses:u,L1-dcache-load-misses`, pinned to core 5 with `taskset`, nice 19, under `scripts/watchdog`. The box is shared, so cycles are indicative and instructions and misses are the stable readings. Raw files: `perf_batch.tsv`, `perf_patched.tsv`, `perf_match_shim.tsv`. Profiles: `perf record`/`annotate -l` on `-g` builds.
- **Answers.** For every run, the arm's answers (find-all counts, first match, or whole match per subject) were diffed against the VM twin: 0 differences.
- **Subject sets.** As in the bench: lookflip short = the 48 `subjects/`, large = the 9 `throughput/`; syntax match = the 42 `subjects/`, throughput = the 5 `throughput/`; utf8 throughput = the 7 `throughput/`.

Ratios below are cycles of the lever (or a patched variant) over the VM twin, with the bench's ratio for comparison. Every counter ratio reproduces the bench's direction and rough size (RUN); the `match` cells reproduce it only under the bench's `.so` build, which is itself the finding for Class C.

| cell (bench x) | counters: lever / twin | mechanism | class |
|---|---|---|---|
| `reach-dense` `(?<=(?s).{64})x` short x1.66, large x1.79 | cycles x1.64 / x1.71; instructions x1.07 / x0.90 (RUN) | **Short:** 99% of lever cycles sit in the 3-instruction priming loop (`row = next[row + class[b]]`; `perf annotate`, `rx_search+0xa0`) (RUN). Each search memchr's to the `x` (the req byte), then walks the 64 bytes before it through the priming table: 64 dependent loads at roughly 4-5 cycles each (HAND). The VM's look-behind is a counting loop with no load chain (twin `rx_L4`/`rx_L5`) (RUN read). **Large:** 291,201 matches in the set (RUN), each one a find-all search that re-primes 64 bytes the previous search had already read. The priming table has ONE byte class: the row is `min(k, 64)` (RUN, `prime_facts.tsv`) | A |
| `grow-nlb-x300` `(?<!x{300})c+` short x5.22, large x22.63 | x5.25 / x20.07 (RUN) | **Large:** 64,295 find-all searches per set, one per `c` run in prose (RUN). Each primes the 300 bytes before its handoff `c`: 92% of cycles on the priming line (RUN). The VM: memchr `c`, then the `x{300}` check fails at the first non-`x` byte (HAND). **Short:** 77% priming, 17% the reverse pass (1,202-state reverse machine) (RUN). The priming class "not x" is SYNCHRONIZING: its column is one row, so priming could start at the last non-`x` byte (RUN) | A (+ residue) |
| `grow-lb-a300` `(?<=a{300})c+` short x2.04 | x1.85 (RUN) | 45% priming walk, plus the forward counter stepping an `a` run and the reverse pass (`perf annotate`) (RUN). Large is FASTER (x0.733 bench, x0.75 here) because only 27 matches are found per set, so priming is rare (RUN) | A |
| `grow-lb-alnum36` large x4.54 | x2.65 (file-read overhead dilutes this driver's ratio; the profile is what matters) (RUN) | The entry handoff memchr's to `!` (rare). The forward scan's state-0 skip is then `memchr('a')`, the look-behind literal's FIRST byte. After the first `!`, the rest of 2.6 MB is crossed `a` by `a`: 22% `memchr`, 76% stepping (RUN). The twin is 99.9% one `memchr('!')` (RUN) | B |
| `grow-lb-alnum36` short x1.011 | x1.03 cycles, x0.87 instructions (RUN) | No mechanism to explain: a 36-byte priming walk on 45-byte subjects against a VM 36-byte compare; both are tiny | N |
| `grow-lb-ab64` `(?<=ab{64})b*` large x1.90 | x1.52 (RUN) | The lever's forward scan has NO state-0 skip at all (`RX_DFA_PREFILTER "none"`: `b*` is nullable). After the entry req-run handoff (`b{32}`), each find-all search steps the ~2 KiB of prose to the next motif through the table. The twin re-applies its memchr-based run search on every attempt (70% `memchr`) (RUN). `REQ_HANDOFF "-32"`: the run lies inside the look-behind, K<0 (RUN) | B (K<0) |
| `end-lb-c-z` `(?<=ab)c*\z` large, lever + `-fno-rev-end` x1.85 | x1.90 (RUN) | With rev-end denied, the forward scan's state-0 skip is `memchr('a')`, the look-behind's first byte (common), and the scan returns to state 0 every few bytes. The twin scans the req-run `ab` on the rarer `b` (RUN). `REQ_HANDOFF "-2"`, K<0 (RUN). The shipped lever arm (rev-end on) is x0.000 on this cell | B (K<0) |
| utf8 `asr-lb-varwidth` `(?<=a\|é)x` throughput x21.9 | x20.18 cycles, x15.59 instructions, branch-misses 1.70M vs 17k (RUN) | See the paragraph below this table | B |
| utf8 `asr-lb-neg` `(?<!日)本` throughput x1.42 | x1.42 (RUN) | The entry handoff is the req-run `本`, scanned on its rare last byte 0xAC. The in-scan state-0 skip is `memchr(0xE6)`, the lead byte shared by `日`, `本` and many kanji. The twin's offset-set skip scans 0x9C at offset 1 and verifies 0xE6 (RUN read: twin `rx_ofsskip__body`, lever forward loop). Branch-misses 67k vs 30k (RUN) | B |
| syntax `lkb-neg` `(?<!item )done` throughput x1.42 | x1.39; branch-misses 468k vs 209k (RUN) | In-scan state-0 skip = a scalar loop over `{d, i}` (`i` from the look-behind's `item `); both bytes are common. The twin uses an offset-set prefilter. The whole loss is on `t-lka-dense-256k`: lever 27.7M vs twin 17.5M cycles, while `t-1m` is equal (RUN) | B |
| syntax `lka-neg` match x1.06 | static link: x0.94; bench shim `.so`: x1.04-1.08 cycles, equal instructions (RUN) | Whole-subject `(?:item(?! done))\z`, lever `dfa/cover`. In the `.so`, the DFA's `rx_match_caps` calls `rx_match@plt` (objdump); the twin's has no PLT self-call (RUN). Built with `-fno-semantic-interposition`: x0.80 (RUN) | C |
| syntax `lka-pos` match x1.23-1.36 | static: x0.91; `.so`: x1.11-1.18 (RUN) | The lever's `rx_match` is `return -1;` (`dfa/empty`: `(?= done)` before `\z` cannot match) (RUN read). The measured cost is therefore entirely call overhead, and the PLT hop is the difference. `-fno-semantic-interposition`: 40.8M instructions / 14.7M cycles against the twin's 69.7M / 21.0M, i.e. x0.70 (RUN) | C |
| syntax `lka-nonatomic` match x1.53-1.57 | `.so`: x1.36 (RUN) | PLT hop as above, plus a residual x1.16 after the hop is removed (24.1M vs 20.8M cycles, about 4 cycles per call). The lever's anchored forward scan (with an end view) does a little more per call than the twin's rev-end check on these 42 short subjects (RUN, HAND for the attribution) | C + N |
| syntax `lka-pos` throughput x1.15-1.18 | x1.11 (RUN) | The whole loss is on `t-lka-dense-256k` (10,564 matches): x1.32 there, x1.00 on the other subjects (`.so`, RUN). About 34 extra cycles per match. Per search: req-run handoff (memchr `m` + 8-byte compare), then `rx_ofsskip` re-tests the same position, then 9 DFA steps through `item done` (RUN read). Removing the redundant entry skip: x1.13 on the dense subject (RUN, variant `noofs`). Not primed (look-ahead only), so not class B | D |

**utf8 `asr-lb-varwidth` (x21.9).**
- **Where the loss is (RUN).** Splitting by subject (`run_cell.sh`, 200 iterations per subject) puts all of it on subjects that contain an `x`: `t-64k-lat` x20.1 and `t-64k-asc` x5.8. `t-64k-cyr` and `t-64k-cjk` hold no `x`, so both arms stop at the entry memchr and read x0.96-1.00.
- **Why the lever is slow.** After the entry handoff to the first `x`, the in-scan state-0 skip is `can_begin_match` = {`a`, 0xC3}, run as a scalar byte loop, not a memchr. Those are the first bytes of the look-behind's two branches.
- **How dense the skip set is (RUN).** 11.5% of `t-64k-lat`'s bytes are `a` or 0xC3; 6.3% of `t-64k-asc`'s. The utf8 set's own manifest calls 0xC3 the "near-universal lead byte" of Latin-1-Supplement text.
- **What it costs.** Every hit steps the DFA one or two bytes and drops back to state 0. That gives 15.6x the twin's instructions and 1.70M branch-misses against 17k (RUN). The twin runs `memchr('x')` everywhere and checks the two-branch look-behind only at each `x`.
- **With the class B fix.** After re-handoff, the lever is x1.10 overall and x0.88 on `t-64k-lat` (RUN).
- **Why it is the largest after x22.6.** The skip set is both dense in this text and scanned by a scalar loop, and the rare handoff byte is never used again after the first hit.

## Classes

**A. The priming walk: a fixed W-step dependent table chain at every primed seed.**
- **Cells.** `reach-dense` S/L, `grow-nlb-x300` S/L, `grow-lb-a300` S.
- **Where it is emitted (RUN).** One emitter, `seed_emit_primed` (src/gen/emit_dfa.c, AXIS D's `primed` row, forward and reverse branches). It produces 2-3 priming loops per lever artifact: the search start, the anchored match-here entry, and the retry (`prime_facts.tsv`, column `prime_loops`).
- **What it costs (HAND, from the RUN profiles).** The walk always covers `[from - W, from)`, with no early exit. Each step is a load that depends on the previous one, about 4-7 cycles a byte.
- **When the lever loses.** When searches are frequent relative to bytes scanned: dense find-all, or short subjects.

**B. Re-seeding prefilter rows are declined on a primed machine, so the scan's skip-ahead after the entry is the weakest form.**
- **Cells.** `grow-lb-alnum36` L, `grow-lb-ab64` L, `end-lb-c-z` L (`-fno-rev-end`), utf8 `asr-lb-varwidth` T and `asr-lb-neg` T, syntax `lkb-neg` T.
- **The mechanism (RUN read).** `decline_rows[PCREC_DSITE_RESEED]` declines on `DFACT_PRIMED` (src/ir/dfa.c). Every NEXT row that re-seeds carries `CAND_DECLINE_RESEED` (7 rows: `run-pinned-bounded`, `run-pinned`, `offset-set-bounded`, `offset-set`, `handoff-reentry`, `first-memchr-bounded`, `first-class-bounded`), plus the window site `PCREC_DSITE_WINDOW_RESEED`: 8 sibling sites (grep, RUN).
- **What is left.** A primed (look-behind) scan falls to `memchr` or `byte-class` on the product's start set, which is the LOOK-BEHIND's first bytes, or to no skip at all. Meanwhile the req byte or run that the entry handoff uses (`REQ_HANDOFF "0"` on alnum36/varwidth/asr-lb-neg/lkb-neg; RUN) is used only once.
- **This was planned.** It is the DECLINE outcome that checkers.md 3.10 accepted on purpose: "never wrong, only possibly slower ... A DECLINE column becomes PRIME ... when a moved bench cell loses to its VM-forced twin for want of that site (the trigger, read in U3's timing check)". This bench is that trigger.

**C. A DFA artifact's public entries call each other through the PLT in a `-fPIC` shared object.**
- **Cells.** syntax `lka-neg` M, `lka-pos` M, most of `lka-nonatomic` M.
- **Not a lookaround or DFA-algorithm issue.** It bites here because the lever moves a pattern from the VM, whose `_match_caps` calls a static `rx_match_anchored`, to the DFA, whose `_match_caps` calls the exported `_match`.
- **Sibling sites (RUN, grep + objdump):**
  - `emit_anchored_match_caps_def` (src/gen/emit_comb.c), `_match_caps` -> `_match`;
  - `emit_iter.c`'s step body, which uses `g->searchfn` when there is no `__find`; `rx_next`/`rx_next_n` -> `rx_search@plt` on DFA artifacts;
  - `emit_controllers`' `__one_local` -> `_next` (both engines);
  - `fwd_in` INERT (`_in` -> plain).

**D. Per-match constant cost on a dense, unprimed look-ahead.**
- **Cell.** syntax `lka-pos` T.
- **The mechanism.** The redundant entry `rx_ofsskip` costs about 20 cycles per match: the req-run handoff has just verified 8 bytes at that very position. The DFA then steps the 9-byte `item done` as a chain, about 13 cycles.

**N.** `grow-lb-alnum36` S, and the about 4-cycle-per-call residue of `lka-nonatomic` M.

## Fixable

Every fix below was tested as a **hand patch of the emitted C** (`u3slow_evidence/scripts/patch.py`; sample diffs in `u3slow_evidence/patches/`), not as a compiler change.
- **Answers.** Answer-identical to the VM twin on the bench subjects, and on a fuzz of 20,000-30,000 records per variant: 0 differing records in every row, including variants whose fuzz produced 2,014-10,049 matching records (`fuzz_summary.tsv`) (RUN).
- **Fuzz caveat (RUN).** The `fz_lit.bin` rows for `grow-lb-a300` and `grow-lb-alnum36` found 0 matches, so they test nothing. Those two cells were re-fuzzed with `fz_grow.bin`: 6,758 and 2,014 matching records, 0 differing.

| fix | cell | twin-relative cycles: lever -> patched (RUN, `perf_patched.tsv`) |
|---|---|---|
| A: sync-prime / counter fold | `reach-dense` S / L | x1.64 -> x0.89 / x1.71 -> x0.21 |
| A | `grow-nlb-x300` L / S | x20.07 -> x0.87 / x5.25 -> x2.60 (with B: x2.14) |
| A | `grow-lb-a300` S | x1.85 -> x1.10 (with B: x0.99) |
| B: re-handoff + prime | `grow-lb-alnum36` L | x2.65 -> x0.82 (with A: x0.69) |
| B | `grow-lb-ab64` L | x1.52 -> x0.96 |
| B | `end-lb-c-z` L (`-fno-rev-end`) | x1.90 -> x1.01 |
| B | utf8 `asr-lb-varwidth` T | x20.18 -> x1.10 |
| B | utf8 `asr-lb-neg` T | x1.42 -> x0.68 |
| B | syntax `lkb-neg` T | x1.39 -> x0.90 |
| C: no PLT self-call (`-fno-semantic-interposition` as the stand-in) | `lka-pos` / `lka-neg` / `lka-nonatomic` M | x1.11 -> x0.70 / x1.04 -> x0.80 / x1.36 -> x1.16 (`.so` runs, RUN) |
| D: no entry skip after a verified handoff | `lka-pos` T, dense subject | x1.32 -> x1.13 |

**A: fix shapes and the facts they rest on.**
- **Defect class.** The priming walk is a fixed-length dependent chain with no early exit. It breaks nothing in the answer; it is a cost shape.
- **Fix shape 1, SYNC-PRIME.**
  - Scan BACK from the seed position for the latest byte whose class is SYNCHRONIZING. A class is synchronizing when its column of `prime_fwd_next` holds one row for every row.
  - Start the forward walk just after that byte, from that row.
  - The backward scan is a plain byte test with no load chain, and on prose it stops at the first byte.
  - Fact relied on (RUN, `prime_facts.tsv`): every grower's priming machine has a sync class covering 221-255 of 256 bytes.
- **Fix shape 2, COUNTER FOLD.** A priming machine with ONE class (`reach-dense`: `single_class=True`) is a pure counter. Its row is `after[min(k, W)]`, an O(1) table lookup.
- **Where it lands.** Both shapes go in `seed_emit_primed`, the one emitter. They should be applied to its reverse branch too (HAND).
- **Cost caveat (RUN).** On subjects where the W bytes are all non-sync, the backward scan adds W cheap steps. `grow-lb-alnum36` S (the literal is non-sync) went x1.03 -> x1.14. A real fix would take the shortcut only where it can pay, for example when the sync mass is large (HAND).
- **The remaining loss.** `grow-nlb-x300` S stays at x2.14: 154M against 31M cycles on the three `grow-x29{9}/30{0,1}-c` subjects, 0.86x on the other 45 subjects (RUN). The 300-byte run is still walked as a chain in the prime, in the forward counter and in the reverse pass. See Mismatch.

**B: fix shape and the facts it rests on.**
- **Defect class.** The reseed rows are DECLINED on primed machines (the planned DECLINE->PRIME trigger), and the fallback skip scans the look-behind's start bytes.
- **Fix shape.** The reseed becomes a PRIMED reseed: at the landing, call the shared priming walk over `[landing - W, landing)`, exactly what the entry's `seed_emit_primed` does, as 3.10 itself describes.
- **What the experiment tested.** My variant `--rehand` restarts the search at the state-0 point: entry handoff, then prime, then seed. That is the `handoff-reentry` row with a primed reseed. The other six declined rows (offset-set, run-pinned, the hat) would follow the same shape. Their gain was not measured separately (HAND).
- **Cost.** The primed reseed pays the class A walk at every landing, so A and B compound. A makes each B landing cheap.
- **Soundness boundary.** This is what the fix relies on, and it is open.
  - **K >= 0.** The re-entry rests on the existing `handoff-reentry` argument (state 0 with no accept recorded means a fresh search) plus priming. `alnum36`, `varwidth`, `asr-lb-neg`, `lkb-neg`, `a300` and `nlb-x300` are at `REQ_HANDOFF "0"` (RUN).
  - **K < 0.** `ab64` is at -32 and `end-lb-c-z` with rev-end denied is at -2 (RUN). There `req_k_reentry_sound` declines the re-entry for a stated hazard: a match "in flight in the start state", witness `(?<=foobar)\d*x`. My restart gave identical answers on those two cells: bench subjects plus 30,000 fuzz records each, 4,808 and 5,928 of them matching (RUN). On the hazard's own witness, under the lever with a hand restart, it also answered like the twin (`6-9 8-13 6-7 7-9`) (RUN). So the control did NOT reach the hazard.
  - **Conclusion.** No experiment here proves the K<0 case sound. Whether a primed product machine, which carries the look-behind in its state, still has that hazard is a design question for the fix's critic round. The K>=0 cells do not depend on it.

**C: fix shape.**
- **Defect class.** An intra-artifact call goes through an interposable public symbol.
- **Fix shape (HAND).** Emit each entry's body once with internal linkage (`static`, or a hidden alias), and have the public entries call that. The VM already does this (`rx_match_caps` -> `rx_match_anchored`).
- **Sibling sites.** Four emitter sites (listed under Classes).
- **Contract cost (HAND).** This changes emitted scaffolding, so it is an abi bump plus an identity re-pin (D76/D94). Caller-observable behaviour is unchanged.
- **Not U3-specific.** Every DFA artifact in a shared library pays it today; the floor control `#` (`dfa/cover` on both arms) carries it on both sides, which is why it reads x1.000.

**D: fix shape.**
- **Defect class.** The entry skip is redundant after a handoff that verified a run pinned at the match start (K82 K=0).
- **Fix shape.** Skip the state-0 skip at `scan_position == handoff_position`. The `noofs` variant does this, with identical answers (RUN).
- **What remains.** About 13 cycles per match: the DFA confirming a literal look-ahead byte by byte. That is minor.

## Mismatch

The only mismatch residue is the long counted look-behind on a subject holding exactly such a run (`grow-x299/300/301-c`): `grow-nlb-x300` S, x2.14 after A+B (RUN). The VM checks `x{300}` once, as a compare loop. The DFA walks the run as a dependent chain in the prime, the forward counter and the reverse pass (`perf annotate` of the `both` variant: 57% prime, 31% reverse) (RUN).
- **A fix for it would be a special case (HAND).** A "counter-run fold" (a run of one class through an increment-saturating column advances the row by `min(k, W - r)`) would remove it, but only for counted single-class repetitions. By the house rule, that is BOONIES unless measured need appears.

**Compile-time decline predicate tested: P1 = "the priming reach W >= 64".**
- **How W was read.** From each lever artifact's priming loop (`prime_facts.tsv` plus the 15 lookflip patterns; RUN). W: `reach-dense` 64, `grow-*` 36/65/300/300, `layered-k4` 3, every `end-*` 2 or none, syntax at most 5, utf8 at most 3.
- **SLOWER cells it declines: 6 of 16.** `reach-dense` S/L, `grow-nlb-x300` S/L, `grow-lb-a300` S, `grow-lb-ab64` L.
- **SLOWER cells it misses: 10 of 16.** `grow-lb-alnum36` S/L (W=36), `end-lb-c-z` L norevend (W=2), and all 7 quick cells (W at most 5).
- **FASTER cells it wrongly declines: 2 of 29** lever-arm FASTER cell-regimes: `grow-lb-a300` L x0.733 and `grow-lb-ab64` S x0.861. It keeps 0 of 0 rev-end movers wrongly (W=2/none: all 16 kept), `layered-k4` (W=3) both regimes, and all 9 faster quick cells.
- **W >= 100 instead:** declines 3 SLOWER (`grow-nlb-x300` S/L, `grow-lb-a300` S) and 1 FASTER (`grow-lb-a300` L).
- **After fixes A+B:** P1's six hits measure x0.89, x0.21, x2.14, x0.87, x0.99 and x0.96 (RUN). It would then decline five cells that the DFA wins or ties, to save one.

**Recommendation.** Do not add a mismatch predicate. Fix A and B, and accept the counted-run residue. If the flip has to go out before the fixes, P1 is the best compile-time decline available. It catches the four worst pinned cells (x22.6, x5.2, x2.0, x1.9) at the cost of two mild wins. It cannot catch class B (W is small there).

This agrees with u3dial (read, not repeated): 10 of the 16 SLOWER cells sit below any cell budget, and no budget separates slower from faster. The budget is the wrong lever for these mechanisms.

## Noise and reruns

- **`grow-lb-alnum36` short, x1.011.** Noise-level: the ledger gives a 1.9 ns margin and overlapping intervals; here the lever runs fewer instructions (x0.87) and x1.03 cycles (RUN). **To settle:** a pinned rerun of lookflip `grow-lb-alnum36` short, lever vs twin, same window.
- **The quick (scratch-tier, inconclusive-load) cells.** The counters confirm the direction of all 7 (RUN). For `lka-neg` and `lka-pos` match, the direction depends on the build: lever faster when statically linked, slower in the bench's `.so`. That dependence is the class C mechanism, not noise. **To settle as timing of record:** after a class C fix, a pinned syntax `match` run of the 4 lka/lkb rows.
- **`lka-nonatomic` match residue (x1.16, about 4 cycles per call).** Minor. A pinned rerun after the class C fix would say whether it survives.
- **This lane's numbers are counter readings on a shared box, not timing of record.** If fixes A-D are built, the bench's lookflip + syntax + utf8 quick cells, rerun pinned against the patched pin, are the verdict.

## STATE AT HANDOFF

OWED: none

- **Status.** Analysis complete. The report and evidence are committed on `lane/u3slow`. Nothing under `src/`, `cli/` or `lib/` was changed. No runs are owed.
- **Rulings.** The rulings file `docs/dev/lanes/u3slow_rulings.md` was empty at every read (last read before the commit): no R-n was applied.
- **Box.** All runs finished before 11:00 EST on 2026-12-09, under `scripts/boxlock` for the builds. Every perf run was pinned to core 5, nice 19, under `scripts/watchdog`.
- **Scratch.** `$PCREC_TMPDIR/scratch/u3slow/` (pin build, artifacts `art/`, `art2/`, `xart/`, fuzz outputs), not committed.
- **Evidence** (`docs/dev/lanes/u3slow_evidence/`):
  - `scripts/`: every script and driver used;
  - `perf_batch.tsv`: lever/twin counters for every cell;
  - `perf_patched.tsv`: the patched variants;
  - `perf_match_shim.tsv`: the bench-shim `.so` match cells;
  - `fuzz_summary.tsv`: answer identity;
  - `stamps.tsv`, `prime_facts.tsv`, `skip_facts.tsv`: per-artifact facts;
  - `patches/`: four sample emitted-C diffs.
- **Not done.** The six other reseed rows of class B were not measured individually. Class A was not applied to the reverse priming branch. No compiler-level prototype was written (no build go).
- **Open design question for a fix round.** Is `req_k_reentry_sound`'s K<0 decline still needed on a primed product machine? (Fixable, class B, soundness boundary.)
