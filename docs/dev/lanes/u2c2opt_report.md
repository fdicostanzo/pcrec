# u2c2opt report: the OPTIONAL machine's mid-closure budget exit (CHARGE-UNTESTED, optional half)

Lane u2c2opt (opus), design only, 2026-12-03. Branch lane/u2c2opt. The
design of record is docs/design/checkers.md §3.11's new paragraph "The ONE
decline exit, mandatory and optional" (under the size-bound table) and the
updated carried row "CHARGE-UNTESTED, optional half" (now DESIGNED, build
U2c-2). No file under src/, cli/, lib/ or tests/ was edited.

## Premise test

Premise (brief): ONE `subset_charge` helper; a mandatory refusal at the
charge; an optional path tested only at `intern`. **TRUE.**

- `grep -n subset_charge src/ir/dfa.c`: one definition (`static bool
  subset_charge`) and four callers: `idtab_intern` (charged tables: the
  payload and `gchk`), `memo_grow` (charged memos: the product's `tmemo` and
  `temit`), `clo_emit` (the product closure buffer), each as `(void)` (result
  ignored), and `intern`, the one caller that acts on `true` (sets
  `d->overflowed`, returns `PCREC_DFA_DEAD`).
- Inside the helper: the N1 auto budget applies only to `!d->optional`
  (refuses by `pcrec_ctx_fail`); K7's cap: `if (d->optional) return true;`
  else `pcrec_ctx_fail`.
- All three mid-closure charge sites are the product's only (the charged
  `IdTab`s are opened in `prod_open`; `Memo.charged` is set on the product's
  two; `clo_emit` runs on the product walk). So a checker-free optional
  build charges only at `intern`, and no production row admits the product
  today.

## Today

All numbers from a scratch probe (never committed:
`$PCREC_TMPDIR/scratch/u2c2opt/optprobe.c`, compiled against the worktree's
`build/libpcrec.a` with product_check's flags). It runs `pcrec_compile_driver`
in a forked child under `set_cap(2000000000)` (tests/lib/heapcap.h, the
decline row's mechanism) with a hook that points every lookaround at the
product test row (product_check's `chk_row`), builds the forward product NFA,
wraps it, and builds ONE site: `opt` = `pcrec_bs_match_here` (optional) on
`anch_start`, `mand` = `pcrec_bs_search` (mandatory). Pattern:
`(?:(?=a{1}b)|)...(?:(?=a{k}b)|)a`. Command per cell:

    nice -n 19 scripts/watchdog -s 120 -m 4g -c 120 -S u2c2opt -- \
        $PCREC_TMPDIR/scratch/u2c2opt/optprobe K opt|mand 2000000000

(with `PCREC_DFA_BUILD_TRACE=1` for the trace lines.)

| k | mandatory (search) | optional (match-here) |
|---|---|---|
| 8 | built, 20 states, 3 MB | built, 20 states, 3 MB |
| 12 | built, 28 states, 7 MB | built, 28 states, 7 MB |
| 16 | built, 36 states, 0.17 s, 67 MB | built, 36 states, 0.10 s, 67 MB |
| 18 | built, 40 states, 1.34 s, 259 MB | built, 40 states, 0.63 s, 259 MB |
| 20 | K7 refuses, 0.17 s, 178 MB | declined at `intern`: trace `interned=0 charged=116389636 overflowed`, 2.13 s, 660 MB |
| 21 | (not run) | builds the closure to 1,320 MB, then declines (4.29 s) |
| 22 | K7 refuses, 0.20 s, 226 MB | **"out of memory compiling this pattern"** under the 2 GB bound, 1.92 s, 1,797 MB |
| 26 | K7 refuses, 0.19 s, 227 MB | **"out of memory"**, 1.95 s, 1,803 MB |

Readings: the mandatory half (r153 FIX-NOW) holds at ~227 MB; the optional
half overshoots K7's 48,000,000 by 2.42x at k = 20 inside the FIRST closure
(`interned=0`), and from k = 22 it never reaches `intern` within 2 GB. So 22
is the least k at which an optional row goes red today under the child bound,
the same floor as the existing `DECLINE_MIN_K`.

## Design

**Design sentence.** A decline is a non-local exit to the code that owns the
decision: every cap a DFA build can overflow calls ONE decline function
(`ctx_decline` widened to the state cap, K7 and the N1 budget), which writes
[SEL-1]'s record and then, for a MANDATORY machine, `pcrec_ctx_fail`s to
`compile_driver`'s `setjmp` as today, and for an OPTIONAL machine `longjmp`s
to that build's own catch (a `jmp_buf` armed by `pcrec_build_dfa` only while
an optional machine builds), which sets `d->overflowed` and returns.

Answers to the brief's five questions:

1. **The closure's exit.** `longjmp`, to a build-scoped `jmp_buf` (not
   `cx->jb`), armed in a thin wrapper around `pcrec_build_dfa`'s body so no
   local crosses it (coding.md §1.4; spelled `if (setjmp(...))`, D109). What
   is freed: nothing needs to be. Checked, not assumed: `d->st`
   (`realloc` into a temporary, assigned at once) and `d->tab` (`free` then
   `malloc`, assigned at once) are Dfa-owned and freed by `job_cleanup` or the
   Dfa's next build on both exits; everything else the build allocates is
   arena (`grep -n "scope_\|sb_scratch\|arena_hold" src/ir/dfa.c`: none; no
   `malloc`/`free` after `pcrec_build_dfa`'s start); the build writes no
   `Ctx` field except `subset_elems` (kept, by design) and the overflow
   record (saved/restored by compile.c around the optional site, as today);
   `cx->build_site` is restored by `pcrec_build_min_dfa` after the wrapper
   returns. Checker builds are mandatory and run BEFORE the host's
   `pcrec_build_dfa`, so optional builds never nest; arming over an armed
   catch, or an optional decline with none armed, is an internal error.
2. **The partial view.** None is observed (next section).
3. **One exit for both.** Yes: one decline function, one record, the only
   difference being whose catch (the compile's or the build's). This
   DELETES the optional return-path plumbing rather than adding a parallel
   mechanism: `ctx_decline`'s and `intern`'s record-and-return arms,
   `ctx_collect`/`ctx_atoms`/`island_atoms`' `bool` returns and the three
   `if (!...) return` callers, `island_atoms`' two `d->overflowed` tests, the
   worklist's `if (d->overflowed) return`; `subset_charge` becomes `void`
   and the four call sites plain calls. `Dfa.overflowed` stays (its callers
   read it).
4. **Witnesses.** Section "Witnesses and plants".
5. **Answers.** Cannot change: a declined optional machine takes its row's
   `next` (match-here: the search-and-filter `_match`; revend: today's
   machines; landmark: the POST row's decline), answer-identical by that
   row's contract. The SET of declines moves in one corner only: the cap
   crossed in a closure followed by no `intern` (a dead closure, or the
   build's last); today that over-cap optional machine is kept, under the
   design it declines (stamp/artifact may move, answers not). Unreachable on
   today's tree (only product closures charge mid-closure; no row admits the
   product), so the build is byte-identical by construction.

**Alternative rejected: a return path.** On an optional overflow each growth
site would stop growing and return a dead id, and the walk drains. About
nine sites each need a dead-id handling (`gchk_step`'s id has no dead value
and indexes a table), any reader that misses `d->overflowed` interns a
TRUNCATED view (checkers.md §3.1 and dfa.c's own "never a truncated list or
partition"), and the product walk gains a test on its hot path (r154
CHECKER-FREE-COST's concern). It is a second mechanism beside the mandatory
refusal; the longjmp is the same mechanism with the owner's catch.

**Standing questions** (docs/design/CLAUDE.md). Measurement regime:
RELEVANT; the pin is a resource witness in a forked child under its own
allocation bound (r154 DECLINE-ROW), plus a trace `charged=` read.
Independent control: RELEVANT; the pin's verdict comes from the allocator
bound and from `build_trace` in dfamemo.c, neither of which is the decline
function under test, so the plant (remove the jump) cannot also disarm the
witness. What moves when data is regenerated: NOT RELEVANT (no data set).

## Partial view

None is ever observed; the whole optional build declines cleanly, exactly as
at `intern`, only earlier. The interrupted closure's view lists (`VBuf`), the
`Prod` tables (payload, `gchk`) and the memos are arena scratch no reader
reaches after the catch. `d` holds the states interned before the charge
(zero on this family: k = 20 declines with `interned=0`), and nothing reads
them: `build_trace` prints `minimized=-1`, `pcrec_build_min_dfa` neither
minimizes nor memoizes an overflowed build, and every optional-site caller
(compile.c's match-here gate, revend, landmark) reads only `d->overflowed`.
The charge itself is kept in `cx->subset_elems` (the memory was spent), now
bounded by the cap plus one charge instead of unbounded.

## Witnesses and plants

- **Optional decline pin** (product_check, the build lane's row): the k
  family at k = 26 (the mandatory row's pattern; `DECLINE_MIN_K` = 22 binds
  this row too, and 22 is measured above as the least k red today) built in
  the hook through an OPTIONAL row only (match-here; through the driver's
  own order the mandatory search refuses first and hides it), in the forked
  child under the 2 GB bound. PASS iff the build returns `overflowed` and
  the compile completes (rc 0). Today: red ("out of memory", 1,803 MB).
- **Bound-independent half** (for the Mac, where RLIMIT_DATA is not
  enforced): the optional site's trace `charged=` at decline stays under
  the cap plus one charge. The build lane measures the post-fix margin at
  k = 20/22/26 and pins it; today k = 20's 116,389,636 (2.42x the cap) is red.
- **Plant idea 1** (id taken by the build lane): the decline function's
  optional arm RETURNS (today's record-and-continue) instead of jumping; the
  k = 26 optional row goes red.
- **Plant idea 2, the K60 twin** (optional): the catch armed on `cx->jb`
  instead of its own `jmp_buf`, so an allocation failure inside an optional
  build would read as a decline; witnessed by the same row under a child
  bound below the decline's own spend, which must report the allocation
  failure, never rc 0.

## Doc hunk

docs/design/checkers.md, commit ca0a9ea62 (plus this report's commit):

- §3.11 table, the k-optional row's last cell: "NOT an exit yet ... (PLAN,
  below)" becomes "(DESIGNED, the ONE decline exit below the table; build
  U2c-2; its own pin: the same family through an optional row)".
- §3.11, a new paragraph before "The count instrument": "The ONE decline
  exit, mandatory and optional" (design sentence, the four consequences,
  partial view, answers, witnesses with today's numbers, the open ruling).
- Carried table: the row is now "CHARGE-UNTESTED, optional half, DESIGNED,
  build U2c-2", with a one-line design summary and the open ruling.

**Open for a ruling, slug `build-catch`:** the design adds a SECOND
`setjmp`. select_engine.c's comment above `forces_dfa_overflow` ("exactly
one `setjmp` ... not adding a second recovery point around the DFA build")
and decisions.md (D109's "one recovery point"; an earlier D entry's "compile.c
holds the only `setjmp`") state there is one. The second receives only an
optional build's DECLINES (a selection outcome), never a refusal or an
allocation failure, so D109's K60 class is excluded by construction; the
build lane updates those readers (found by grep: `one .setjmp\|only .setjmp\|single .setjmp\|one recovery point`). Recommendation: accept; the
return-path alternative is the parallel, truncation-prone mechanism.

## STATE AT HANDOFF

STATE: done (design only)
Last ruling applied: none (u2c2opt_rulings.md empty at every check).
OWED: none
Branch lane/u2c2opt: WIP commit ca0a9ea62 (checkers.md) + the report commit.
Scratch (not committed): $PCREC_TMPDIR/scratch/u2c2opt/optprobe.c, its
binary, hunk.py, make.log.
Open question: `build-catch` (above).
