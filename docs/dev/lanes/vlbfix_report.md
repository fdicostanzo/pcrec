# Lane vlbfix: review r146's fixes on [VLOOKBEHIND] stage 2

Lane vlbfix (opus), 2026-12-02. Branch `lane/vlbfix`, cut from `lane/vlbbuild`
991640768. The compiler code is complete at e0ab37515. The one later code
commit is 5735e0684, a test-script re-key from main's triage round (below). Review: docs/dev/reviews/2026-12-02-r146-vlbcode.md, with its manager
rulings. Build go: owner 2026-12-01 ("lookaround-pause-lift: confirm") plus
vlbbuild's own go.

## STATE AT HANDOFF

- **Done.** All 18 FIX-NOW items are applied, plus COMPLEXITY-4 option (b),
  whose grep proof HELD. Also done:
  - the CONTRACT-3 text and the identity exception;
  - the 7 disputed perr cells;
  - U28, K168 and K169, plus the K167 re-cut and the K162 addendum;
  - both DOC items;
  - the plan children and triggers, and the branch-reset gap-5 note.
- **No STOP fired.** No pre-existing pattern changed its answer. The identity
  sweeps against 991640768 read 0 movers and 0 asymmetric in every stream and
  every cell (see GATES). COMPLEXITY-4's proof
  held. No item needed a design decision.
- **No abi event.** No item moves emitted text. The sweeps below are the
  check.
- **Rulings file:** `docs/dev/lanes/vlbfix_rulings.md` was empty at every
  checkpoint (the last re-read was after the triage round). The last
  R-n is: none.
- **IDs:** no new sabotage rows. S3768-S3775 are unused, because every SAB
  item was a correction to an existing row. K168 and K169 are filed.
- **Tracker files** (`known_issues.md`, `plan.md`, `upstream_issues.md`):
  - I checked out main's copies first, then edited them in commit bdbdb5fb3.
  - Main is 190 commits past this branch's base, and vlbbuild never touched
    these files. So the landing merge sees changes on one side only.
  - K167 existed on main only, so this step was needed.
OWED: none (the owed runs are queued and dispatched, not waited on, as the brief directs).

- **Owed runs are queued and dispatched; none was waited on** (see GATES and
  CLOUD RUNS). The first batch was cancelled after sweep2's red, and the gates
  were re-queued as batch b202612021230471747148 at 5735e0684.
  - The local mech jobs archive HEAD when they start. If one starts after
    this report's commit, it measures a tree that differs from 5735e0684
    only by this report file.

## TRIAGE (main's message, 2026-12-02)

1. **sweep2 RED (`202-vlbfix-b202612021144383076084.sweep2`, rc 1). Not an
   identity failure.** Every cell and stream read `movers=0 asymmetric=0`.
   The red is two of the instrument's PINNED TAG FLOORS:
   - `lowsize`/`lowboth` byte, `emit-ir-auto` streams: `no-callout 44 < 45`;
   - `lowboth` byte, `-fno-prefilter`: `no-dfa-overflow 1 < 3`.

   Both sides fail them identically: side a is BASE 991640768, which is
   vlbbuild. `scripts/emit_sweep.py`'s pins are the same on main and on this
   branch's base, and main's own sweep2 (gfu2fix) is green. So the floor drop
   comes from vlbbuild's tree, not from these fixes. Which corpus pattern
   crossed the lowered caps is NOT diagnosed: my probe of 11153e36e against
   991640768 queued behind a 28,000 s axes job, and I stopped it. A floor
   re-pin by the instrument's own `--emit-pins` procedure is owed at the
   landing. The re-queued sweep2 runs with `--no-variant-floor`: identity
   only, floors printed and waived. It still exits nonzero on any mover.
2. **vlbbuild's cloud axes reds (run 46915801915).**
   - **inlookaround_self.rxt:109, :119, :126** (`-fno-req-run`,
     `-fno-start-set`). Cause: stage 2's build. vlbbuild added one header line
     to the file, which moved Group I's line-keyed allowances (:108, :117,
     :124) off their cases. The give-ups themselves are the documented
     recursion-loop class: main's build and 991640768 give the same harness
     results under both flags. This branch had the same red.
   - FIXED in 5735e0684 by changing the key form, not by adding rows. Group
     I's six keys become TEXT keys (`file@pattern ... :: case`), the mechanism
     `giveup1_text_id` already uses for sr_depth.rxt. That mechanism was built
     after trailgc's header shift caused the same red (rule 7: no third row
     for one cause).
   - Checks: the lookup admits :109/:118/:119/:125/:126 on the current file
     and refuses :120; `tests/axes/giveup1_key_check.sh` passes 4/4.
   - Cloud axes is re-dispatched at 5735e0684.
   - **vlb2_match.rxt:527** (`--harness=no-min-width`; `(a{65535})(?<=\1)x`
     on 65,539 `a`s). NOT FIXED, REPORTED. The cell is new with stage 2, but
     the give-up is not stage 2's:
     - the lookbehind-free twin `(a{65535})x` on the same subject also gives
       up under that arm, on this build and on main's build;
     - without the minimum-width stop, every start reads up to 65,535
       characters, which is quadratic in the subject.

     So it is the arm's own class, and the allowlist has no
     `--harness=no-min-width` row today. The choice is the manager's: either
     a first allowance row for "no-min-width on a long subject under a huge
     counted repeat" (the case text key), or a shorter subject in the cell.
     This branch still has it.

## FIXES

Commits are on lane/vlbfix, oldest first:

| commit | items |
|---|---|
| 0d9eccd31 | COMPLEXITY-6 + STRUCTURE-6 |
| 5f7df76df | COMPLEXITY-4 (b) + witnesses |
| 6692f6f43 | S-3, S-8, the S170/S172 re-anchors |
| 3bb46fb3f | S-7, the K35 comment set, C-5 |
| a00ca3b27 | S-10 |
| 0600b7599 | CONTRACT-1..4, the CONTRACT-3 identity exception and CHANGELOG |
| bafdd6a45 | the 7 perr cells |
| bdbdb5fb3 | trackers |
| 0413db422 | SAB-1..8, SAB-3's judge line, U28 |
| e0ab37515 | PINS-5, COMPLEXITY-2 |

### COMPLEXITY-6 + STRUCTURE-6: one pending-lookbehind driver

`lj_judge_pending(cx, sub, final)` is now the one driver both timings call
(src/parse/mod_lookaround.c):
1. It collects the pending lookbehinds in visit order, each with a sequence
   number.
2. It runs one `qsort` by (offset, sequence).
3. It builds the judge. At the final timing it also takes the group table and
   numbers the groups.
4. It walks each pending lookbehind in order.

The parse hook calls it with `final=false`. `pcrec_postresolve` is now one
call, to `pcrec_lookaround_judge_pending(cx, root)`. Deleted:
- `pr_count`, `pr_collect`, the LjPend insertion sort;
- `lj_judge_at_parse`;
- `pcrec_lookaround_judge_begin` and `pcrec_lookaround_fix_widths`.

The ORDER contract still holds. S172 is re-anchored to the qsort line: the
plant deletes the sort, so visit order is judged. S170 is re-anchored to the
driver's final call.

### COMPLEXITY-4, option (b): the describe route stops early

When no lookbehind is pending, `--count-groups` stops before
`pcrec_callgraph_build` (src/core/compile.c, the `pcrec_lookaround_any_pending`
test).

**The grep proof held.** The describe route's inputs are fixed: default
options, `byte`, and no defs, compose or emit_in. Under those inputs, none of
the passes the stop skips refuses anything cli.md §2.13 owes:
- callgraph refuses only delivering calls. Those need .rxt defs, and
  `(?&=n)` naming a group is refused at parse.
- select_engine refuses only on an engine override, prefilter flags or the
  island row, and the island row is impossible under byte.
- facts, possessify, revdet and mrl raise internal errors only.
- postresolve has nothing pending.
- callout_sites runs its refusals before the stop.

The proof is written into compile_driver's header.

Other changes in this item:
- cli.md §2.13¶1 gains one sentence on the cost.
- The `--help` text (cli/main.c) and the --count-groups comment are fixed.
- Probes after the fix:
  - `(a)(?<=\1)x` prints 1;
  - `(?<=(?1))(a+)` and `((?<=(?1))a)` refuse as before;
  - `a(b)(c(d))` prints 3.

### STRUCTURE-3, -8, -10 and -7

- **S-3:** the group table's write-only `minw`/`cwmax` columns are deleted
  (internal.h, callgraph.c).
- **S-8:** `lj_dupname` sizes `seen` from the new `pcrec_group_count(tab)`.
- **S-10 (option a):**
  - tests/mrl/cwmax_check.c now sweeps the production pair,
    `pcrec_lbw_lo/hi(a, NULL)`, together with the global `pcrec_cwmax`. Both
    upper readings go through the sabotage channel.
  - `pcrec_cwmin` and its `wm_global_min` mode are deleted.
  - Every reader's comment is updated: mrl.c, internal.h, facts/widths.c,
    kset.c, mod_lookaround.c, src/opt/CLAUDE.md, tests/mrl/CLAUDE.md,
    run_mrl_tests.sh §8.
  - `run_mrl_tests.sh` passes: CHECK 1 and CHECK 2 each have 0 violations,
    and all three sabotages are caught.
- **S-7:** `lb_sentence` reads the first-match table `lb_rows[]`, with three
  rows:
  - dupname;
  - branch reset (latent, returns false);
  - re-entry.

  When no row matches, it falls back to `la_widths`, and the internal error is
  kept for LBW_OK.

### The K35 comment set (S-1, -2, -5, -11) and C-5

Every site r146 lists is fixed:
- internal.h: the call-graph "FOUR THINGS" comment, `pcrec_postresolve`'s
  customer, order and not-a-no-op comments, `u.look.widths`/`at`, `lb_max`;
- compile.c's two comments;
- run_recursion_identity.sh:53;
- facts.h [BOUND-ENCODINGS], which now lists the followed column as the
  fifth encoding;
- `cg_minw_publish` renamed to `cg_publish` in callgraph.c, emit_vm.c and the
  line 2 of S318 and S319;
- postresolve.c's header;
- mod_lookaround.c's port header and its "EVERY REFUSAL HERE BUT ONE"
  comment;
- atomic.c:566;
- callgraph.c's file header;
- cli/main.c.

C-5 (DOC): the judging walk's cost comment now reads
O((Dlook + Dgroup)·N + R + C). The §6.2.2 design text waits for the next
revision, as ruled.

### CONTRACT-1..4 and CHANGELOG (docs/spec/pattern_language.md)

- **§7.4¶5 gains two things.**
  - The zero-width class stated by its text: "a `{0}` item counts as one
    character". It is refused, as libpcre2 refuses it, with these examples:
    `(?<=(?:a{0})*b)x`, and through a reference `(a{0})(?<=\1*b)x`. Both were
    measured: pcrec @0/@6, libpcre2 err 125 @0/@6.
  - The error-135 sentence, widened to cover lookbehinds with and without
    backreferences. The example is 2002 copies of `(?<=a)x`: pcrec compiles
    it, libpcre2 gives err 135 @14007. The FRAMES clause follows: "With the
    cap raised it compiles, and the matcher gives up with `PCREC_ERR_FRAMES`
    (§4.6) on every subject."
- **§9¶2a.** The error-135 clause no longer says "through backreferences".
  The DEFINE-in-lookbehind divergence now reads "breaks any lookbehind rule
  of §7.4¶5 and §7.4¶5c", with three examples. Each was measured on both
  sides (libpcre2 COMPILE OK, pcrec refuses):
  - `(?<=a(?(DEFINE)(?<=b+)))x`;
  - `(?<=a(?(DEFINE)(?<=b{1,300})))x` @15;
  - `(?<=a(?(DEFINE)(?<=(?R))))x` @15.
- **The identity sentence** (vlookbehind.md §6.2.9 "abi and identity") gains
  ONE counted exception, the CONTRACT-3 class. It records the manager's
  not-an-R-3-STOP ruling: libpcre2 also refuses the class (err 125), the
  design ruled the lexical rule, and 0 of 6,198 corpus patterns are in it.
- **CHANGELOG [Unreleased] Changed:** one line saying that class is now
  refused.

### COMPLEXITY-1, -2, -3

- **C-1:** K167's CLASS and fix shape are re-cut to the measured class, and so
  is the tests/known_fail/vlb2_chain_emit_size.rxt header:
  - VM emission is pre-existing and linear: about 440 B per group and about
    715 B per reference.
  - The lookbehind adds about 1.9 KB.
  - gcc -O1 takes 19.86 s for S(2000) and 51 s for D(2000).
  - The FRAMES give-up is now in the entry.
  - PINS-1 (split the file per cell, and add a live mid-size cell) is now
    part of K167's fix shape.
- **C-2:** `VLB2_TOPS = {"vlb2/manylbrev.G": 16000}` in
  tests/growth/run_growth.py, with one sentence in tests/growth/CLAUDE.md.
  The critic measured 2.93 s and 1.29 GB at 16000, under the runner's 3g RSS
  limit.
- **C-3:** a K162 addendum: the memory term is a limit failure, with a 6.6 GB
  watchdog kill at n = 8000.

### SAB-1..8 (row text and witnesses)

Every plant was re-measured with `tools/review/plant.sh` against my HEAD.

- **SAB-1 (S3695).**
  - The detector is now gate 7, and the outcome is the no-rule
    internal-error default.
  - The dead witnesses are replaced with cycle-free ones:
    `((?:a+){0}b)(?<=\1)x` @12 and `((?:a+){0}b)(?<=(?1))x` @12, plus the
    kept `(?<=(?:a+){0}x)y` @0.
  - All three move to the internal error on the plant.
  - The REACH probe labels each witness (W1/W2/W3).
- **SAB-2 (S3702):** the detector is now gate 7, and the outcome is the
  internal error @12. It does not compile.
- **SAB-3 (S3701):**
  - The row now says the plant crashes: SIGSEGV, rc 139, verified.
  - vlb_accept.py's `pcrec_judge` returns `"CRASH"` when rc < 0 or rc >= 128,
    and main counts it `bad`.
  - The clean run still matches both pins: `total=472 both=255 divergent=31
    pcre2only=4 bad=0` and the `vlb_accept2` line, unchanged.
- **SAB-4 (S3703):** the witnesses are labelled `W1:`/`W2:`, so each needs
  its own EXPECT line.
- **SAB-5 (S3709):** the text now says @8, the nested lookbehind (the plant
  prints 8).
- **SAB-6 (S1455):** the second witness now reads as the internal error @19,
  as re-measured.
- **SAB-7 (DOC, S3706 header):** gate 7's row `(a{65535})(\1\1)(?<=\2)x`,
  which pins "(this one has 131070) (pattern offset 16)", catches SV15's
  second plant (the clamp at 65536).
- **SAB-8 (S3711):**
  - SAB_REACH builds gate 10(a)'s own witness: k = 2000, 21,787 bytes.
  - It compiles that witness with gate 10(a)'s raised caps.
  - It expects `len 21787` and `define rx_VALID_LB 0`.

Every edited row's REACH probe passes on the clean build: S3695, S3701, S3702,
S3703, S3706, S3709, S3711.

### PINS-5 (tests/startset/vmhat_diff.py)

- The skip line now prints the DISTINCT count.
- An unsharded run FAILs unless that count equals `LONG_DISTINCT_PIN`:
  - vm 4: vlb2_match.rxt's own subjects of 30,001, 60,001, 65,535 and 65,536
    bytes, none pre-existing;
  - dfa 0.
- Measured on a two-block manifest: "12 own subjects ... (4 distinct)", and
  no pin FAIL.

### The 7 disputed perr cells (tests/lookaround/d27/)

Each cell is corrected in three places, each carrying the extract sentence it
cites: `vlb2_gen.py`, the `# tag` line in `vlb2_refuse.rxt` (with a citing
comment), and `vlb2_oracle.tsv`.

| cell | change | cited sentence |
|---|---|---|
| R077, R079 | var @5 → @6 | extract §2, "at the lookbehind's own offset" |
| R102 | @0 → @20 | extract §5 class 5, "at the inner lookbehind's offset" |
| R097 | shape unbounded → contains, @11 kept | shape not promised: extract §2's last paragraph, §6 |
| R105, R106, R107 | refnum @8/@11/@7 → @7/@7/@4 | the reference error at the escape: extract §2, pattern_language.md §7.3¶3 |

The harness passes `vlb2_refuse.rxt`: 107 passed, 0 failed.

### Trackers

- **upstream_issues.md U28.** It carries the manager's text verbatim, cites
  rxt_format.md §3¶3, and counts the 244 marks: 132 in vlb2_match, 107 in
  vlb2_refuse, 5 in known_fail.
- **K168**, with repro commands and numbers re-measured on this tree:
  - `(?<=a(?(DEFINE)(?<=bcd)))x`: pcrec LB 3, libpcre2 1;
  - `(ab|b)(?<=\1a(?(DEFINE)(?<=\g{1}bc)))x`: 4 vs 3.

  The match_api §9.4¶2 text waits for the K fix.
- **K169.** Its repro corrects the attribution, measured here.
  - `run.sh --dump` prints the text as written, so it is not the defect.
  - The two decoders that read `\xHH` as a latin-1 character are:
    - tests/rxtsource/esc_decode.py `decode_quoted`, which gives
      `c3 83 c2 a9 61` where pcrec's `--list-source` gives `c3 a9 61`;
    - tests/harness/verify_rxt.py `parse_quoted`, which returns `'Ã©a'`.
- **plan.md [VLOOKBEHIND] children** (`plan_lint`: 0 violations):
  - `[VLB-PERR-PIN]`: spec gap 1, rxt_format.md §1.5¶6;
  - `[VLB-WIDTH-EDGES]`: STRUCTURE-9's trigger;
  - `[VLB-FOLLOWED-GENERAL]`: STRUCTURE-4+12's three triggers;
  - `[VLB-REFUSE-WHY]`: PINS-3.

  One row line says where the rest live:
  - CONTRACT-5 is K168;
  - COMPLEXITY-3 is a K162 addendum;
  - PINS-1 rides K167;
  - K169 is owned here.
- **[BRANCH-RESET].** Its status line now carries the gap-5 note.

## GATES

| gate | result |
|---|---|
| make strict | GREEN: "whole tree compiles clean with -Werror -Wshadow" |
| sab-anchor check | GREEN: 1460 rows (1524 anchor sites), all anchors resolve; all runner plants apply |
| tests/mrl/run_mrl_tests.sh (S-10) | rc 0; CHECK 1/2 0 violations; sabotages zero/unbounded/swap each caught |
| vlb_accept.py (gate 3) after SAB-3 | unchanged pins, `bad=0` |
| harness on vlb2_refuse.rxt | 107 pass, 0 fail |
| identity sweep BASE 991640768 vs e0ab37515, four streams | GREEN: box job `201-vlbfix-b202612021144383076084.sweep1`, 0 movers |
| identity sweep `--variant all` | `202-vlbfix-b202612021144383076084.sweep2` RED, but on pinned TAG FLOORS only. 0 movers and 0 asymmetric in every cell; side a (BASE) fails the floors identically (TRIAGE 1). Re-queued with `--no-variant-floor` |
| axes allowlist re-key (5735e0684) | `giveup1_key_check.sh` 4/4; the lookup admits the six current case lines |
| growth witnesses | see GROWTH WITNESSES; 4/4 PASS on this build, base FAILs two |

Re-queued box jobs at 5735e0684, owner vlbfix, batch b202612021230471747148.
Each stage waits for the one before it to go green, and each exits nonzero on
a red. The first batch's test/mech/reachonly jobs were cancelled.

| key | stage |
|---|---|
| `200-vlbfix-b202612021230471747148.build` | `make -j16` |
| `201-...sweep2` | `--variant all --no-variant-floor`; `emit_sweep.py` exits 1 on any mover |
| `202-...test` | `make test` through `scripts/perfrun`; its verdict reads make's `***` lines |
| `203-...mech1`, `204-...mech2`, `205-...mech3` | mech on the 77 touched rows in three shards; the matrix exits nonzero on an UNDETECTED/UNEXPECTED row or on anomalies over the ceiling |
| `206-...reachonly` | `REACH_ONLY=1` on the 12 edited rows |

How the 77 touched rows were chosen:
- `rows_for.sh` over mod_lookaround.c, postresolve.c, callgraph.c, mrl.c,
  internal.h, cli/main.c, and the changed test scripts and corpus;
- plus every row I edited.

The 75 rows whose only reason is src/core/compile.c are not in the local set.
Their SAB_FILE changed only by the describe stop, which only `--count-groups`
reaches. The cloud mech run below is the full matrix and covers them.

## GROWTH WITNESSES

tests/resource/run_resource_tests.sh, new Section 1d ("vlbgrow"):
- `VLBGROW_CPU` defaults to 1 s.
- CPU and wall over the limit (exits 123/124) go through the load guard;
  exit 122 is a memory failure.

| cell | pattern | expects | this build | base 991640768 |
|---|---|---|---|---|
| lb 32000 | `(a)` + `(?<=\1)y`×N + `(?<=\1+)z` (C-6) | the unbounded refusal @3+8N | 0.05 s | 0.41-0.50 s |
| lb 64000 | same | same | 0.30-0.34 s | 1.83 s: FAIL (CPU) |
| cg 6000 | `--count-groups` on `(a)((?1))…((?N))x` (C-4) | N+1 | 0.00 s / 8-14 MB | 0.30 s / 187 MB |
| cg 12000 | same | same | 0.00 s | ~1.6 s / 718+ MB: FAIL (memory, 122) |

This build passes 4/4 cells. The base binary fails two, as shown. Further
scaling of the C-6 family: N = 128000 takes 0.73 s, linear, against base
16000/32000/64000 at 0.11/0.45/1.83 s. The refusal message at 32000 is
byte-identical to base's (offset 256003).

## CLOUD RUNS

Dispatched with `scripts/cloudrun --owner main --ref e0ab3751521f4eec1ca3ef09e4a6dee21f029ced`:
- `--kind test --name vlbfix-e0ab375` → `cloud/main/test/vlbfix-e0ab375`
- `--kind mech --name vlbfix-e0ab375` → `cloud/main/mech/vlbfix-e0ab375`

Proof (`git ls-remote origin 'refs/heads/cloud/main/*/vlbfix*'`):

    e0ab3751521f4eec1ca3ef09e4a6dee21f029ced	refs/heads/cloud/main/mech/vlbfix-e0ab375
    e0ab3751521f4eec1ca3ef09e4a6dee21f029ced	refs/heads/cloud/main/test/vlbfix-e0ab375

Plus, after main's triage message, `--kind axes --name vlbfix-5735e06 --ref
5735e0684c235526c5b96a372b7e82077b73d4f3` → `cloud/main/axes/vlbfix-5735e06`
(ls-remote: `5735e0684c235526c5b96a372b7e82077b73d4f3
refs/heads/cloud/main/axes/vlbfix-5735e06`). It re-checks the re-keyed
allowances. vlb2_match.rxt:527 will stay red there until the manager rules on
it (TRIAGE 2).

The verdicts reach main as CLOUD-DONE through queuewatch. Nothing waits on
them.
