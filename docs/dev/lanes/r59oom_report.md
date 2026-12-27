# r59oom — the kit's out-of-memory answer (R-59, K222)

Lane r59oom (opus), branch lane/r59oom, cut from lane/memfn-r59 at 4e52ae77d.
Brief: the manager's LANE r59oom message (2026-12-26). The owner's go is quoted
there: "proceed on both items".

## Fix

**The mechanism: one return value, `MF_NOMEM` (-2), at every kit entry that
allocates outside the caller's arena.** It is declared in memfn/include/memfn.h
under "THE OUT-OF-MEMORY ANSWER", next to the entry points' totality paragraph.
It is a nonzero value distinct from every refusal (-1), and it says the C heap
refused a block the kit takes for itself. It says nothing about the site and is
not a kit defect. The caller reports that it ran out of memory (pcrec:
`pcrec_ctx_nomem`).

I chose a return value over the two other shapes the brief allowed, for three
reasons:

- **A reply field** would exist only on `mf_wreply`. `mf_form_hash` and
  `mf_define` have no reply struct, so it would be a window-only special case.
- **Taking the heap from the caller's arena** would grow the art's arena on a
  PURE ask (plan_frame.md §2.2: "a phase-1 ask allocates on the heap only").
  The purity harness counts that and refuses it (arm_fixtures `pur_ask`). It
  would also change pcrec's message without main's mapping, which the brief's
  EXCEPTION forbids.
- **The return value** is one form for every entry. Every caller that tests
  for nonzero reads every failure exactly as before: pcrec compiles and
  behaves the same until main maps the value.

Which entries answer `MF_NOMEM`:

- `mf_wdecide`, every call kind (NONE, DEFINE, EMIT).
  - window_ask.c: the heap allocator is now a `wd_heap` with a sticky `oom`
    flag. The ask answers `MF_NOMEM` FIRST, whatever the plan code concluded
    from the NULL it was handed. Several paths read a NULL as "the define
    would refuse" (window_frame.c `*why = "out of memory"; return -1`).
  - No reply and no caller rows are written then: the reply test reads
    `!hp.oom`.
- `mf_form_hash` and `mf_form_hash_text` (formhash.c).
  - `_text` changes from `void` to `int`. On `MF_NOMEM` it writes `out[0] = 0`
    and never a hash of the part that fitted.
  - The scratch arena keeps its block cap (`full`, -1) apart from a refused
    block (`oom`, `MF_NOMEM`).
  - The kit.h test entries pass it through: `mf_form_site_text`, `_split`,
    `_includes` and `_hash_cls`.
- `mf_define` and `mf_emit`, in an MF_TRACE build only. These are the
  define-time query's re-ask storage (compose.c) and the window agreement's
  storage (`wf_agree`, which gains an `int *nomem` out-parameter).
  - The new `kit_nomem(art, who)` (kit_kb.c) sets the sticky error
    "mf_define: out of memory" and returns `MF_NOMEM`.
  - `mf_emit` now returns `define_sel`'s value as it stands; it was flattened
    to -1.

**Interface version:** no step. `MF_SITE_ABI`, `MF_CLASS_V` and `MF_VOCAB` are
unchanged. `MF_SITE_ABI` is "layout and meaning of every struct below", and no
struct, field or field meaning moved. The new value is a return code. The
`void` to `int` change of `mf_form_hash_text` still compiles for every caller
that ignores the result (tests/memfn/arm_fixtures.c does). No pcrec byte moves
(see Validation), so this is not a pcrec abi event (D207).

**Spec:** no docs/spec/ hunk. Without the mapping nothing a pcrec caller sees
changes. With it, the compile says "out of memory", which is already the
contract for any allocation failure (match_api.md §8.1). The kit's contract
text is in memfn.h; memfn/NOTES.md's R-28 bar now says a refused heap block is
`MF_NOMEM`.

**Re-anchored:** S3250 (tests/mech/sabotages/S3250_framed_ask_writes_rows_then_refuses.sh).
Its anchor line in window_ask.c gained `!hp.oom &&`. The intent is unchanged:
the plant still writes rows before the refusal.

## Class

**CLASS:** a kit reply that cannot say "out of memory", so its reader guesses
(K222). The house rule it breaks is coding.md §1.1, every allocation failure
routes through `pcrec_ctx_nomem`, applied at the kit boundary. The boundary is
memfn/NOTES.md "The boundary with pcrec" and R-28's bar.

**Sibling count:** `grep -n 'calloc\|malloc(\|realloc' memfn/src/*.c` gives 14
lines in 3 files: window_ask.c 5, formhash.c 7, compose.c 1. One line does not
match the grep as written: compose.c's `calloc(` sits on line 1454 inside an
initializer, and it is counted. Those 14 lines are 9 distinct allocation sites.
No `strdup`, `strndup`, `asprintf` or `posix_memalign` exists in the kit.

| site | serves | could it say OOM before? | after |
|---|---|---|---|
| window_ask.c `wd_alloc` (calloc), the ask's working state | `mf_wdecide` NONE/DEFINE/EMIT; `wf_agree` (MF_TRACE) | NO: -1, the same as a refusal. pcrec's `window_reply_ask` and `req_run_at` said "internal error: the memfn kit refused ...". This is K222's instance (alloc_check W1/W3) | `MF_NOMEM` (sticky `wd_heap.oom`, answered first) |
| window_ask.c `wf_agree` 6 callocs (ra/rh plan lists) | `mf_define`/`mf_emit`, MF_TRACE only | NO: kit_fail "the window family's phase-1 reply differs ... at `(out of memory)`", a DISAGREEMENT, -1 | `MF_NOMEM`, error "mf_define: out of memory" |
| compose.c `qr.proof` calloc (the define-time query's re-ask) | `mf_define`/`mf_emit`, MF_TRACE only | half: -1 with the text "mf_define: out of memory"; pcrec's `kit_check` still says internal error | `MF_NOMEM` via `kit_nomem` |
| formhash.c `nb_put` realloc (normalization and sink buffers) | `mf_form_hash`, `mf_form_hash_text`, the kit.h form test entries | NO, and WORSE in `mf_form_hash_text`: SILENT, a hash of the part that fitted (a wrong answer, `void`). In `fh_render`: -1, which the contract reads as "names no form" | `MF_NOMEM`; `_text` writes no hash |
| formhash.c `fh_alloc` realloc (the block table) | the same | NO: set `full`, -1, the same as the 4,096-block cap | `oom`, `MF_NOMEM` (the cap stays -1) |
| formhash.c `fh_alloc` calloc (a block) | the same | NO: a NULL handed to the kit's own entries in a scratch art, -1 | `MF_NOMEM` |
| formhash.c `fh_vprintf` malloc (a line over 512 B) | the same | NO: via `nbuf.oom`, -1 | `MF_NOMEM` |
| formhash.c `fh_work` calloc | the same | NO: -1 | `MF_NOMEM` |
| formhash.c span-list callocs (`st_set`, `st_tab`) | the same | NO: -1 | `MF_NOMEM` |

No pcrec compile path calls `mf_form_hash`. Its callers are
tests/memfn/arm_fixtures.c and the cards tooling (memfn/tests/span_forms). So
alloc_check could never see its rows; tests/memfn/run_nomem.sh does.

**Boundary of the class, not changed (named so):** the kit's ~29
`->alloc(` call sites on the CALLER's arena, and its `kb` text buffers on that
arena, are outside R-59's "outside the caller's arena". About 50 kit_fail
"out of memory" texts back them. pcrec's arena never returns NULL: it routes
its own failure through `pcrec_ctx_nomem` (memfn.h `mf_arena`). So they cannot
be reached from pcrec. A stand-alone caller's NULL there is still -1 with
"out of memory" in `mf_art_error`. memfn.h says so. Giving those `MF_NOMEM`
too would mean carrying the value through every internal `return -1` of the
define path, and nothing measured needs it yet (D77). `mf_ask` belongs here:
it allocates on the art's arena (its documented residue), never on the heap.

## Validation

All runs were on the Mac (aarch64, gcc-16), in /Users/claude/pcrec/worktrees/r59oom.

- `make CC=gcc-16`: built clean. `make CC=gcc-16 strict`: "whole tree compiles
  clean with -Werror -Wshadow". `build/libpcrec_mftrace.a` (`-DMF_TRACE`)
  builds with no warning.
- **The kit-side witness** (new): `bash tests/memfn/run_nomem.sh`, run by
  `make test-memfn-link`, which is a `make test` section.
  - It builds the kit twice: plain, and `-DMF_TRACE`. Every memfn/src file is
    compiled `-include tests/memfn/nomem_inject.h`.
  - For each case it refuses every heap call of the clean path once. Each
    refusal must answer `MF_NOMEM` exactly, write no caller rows (sentinel),
    strand no block (live count), and leave the next clean call's answer
    unchanged.
  - Plain build, 38 checks passed, 0 failed:

    | case | heap calls |
    |---|---|
    | ask-none | 4 |
    | ask-define | 15 |
    | form-hash | 24 |
    | hash-text | 4 |
    | define | 0 |
    | emit | 0 |

    A plain define or emit takes no heap (its storage is the caller's arena).
  - Trace build, 48 checks passed, 0 failed: define 26 and emit 26, each
    refusal `MF_NOMEM` with an "out of memory" error.
  - The walk over memfn/src is pinned by name (`kit_src_c`, 39). The heap-call
    counts are floored (K35).
  - `make CC=gcc-16 test-memfn-link`: 13 passed, 0 failed (C15, C16, R-28, the
    probe, R-59).
- **The six plants** (Plants below) were each applied in the worktree, run
  through `tests/memfn/run_nomem.sh`, then reverted with `git checkout`. Each
  one reads red, with 10, 4, 4, 8, 4 and 2 FAIL lines. Plants and logs:
  docs/dev/lanes/r59oom_evidence/plants/. `scripts/borrowtree` refuses on this
  Mac, so I could not use it ("/var/tmp/pcrec-claude: Not a directory (a link,
  or not there)": /var/tmp is a symlink to /private/var/tmp here). That is a
  finding for main.
- `python3 scripts/m6read_check_sab_anchors.py`: rc 0 after the S3250
  re-anchor. It was rc 1 before: S3250's anchor was not found.
- `PCREC_CAND_TRACE` with the mapping applied: emit_dfa.c `-fsyntax-only` is
  clean.
- **alloc_check** (`make alloc`): CANNOT RUN ON DARWIN, at the starting tip and
  after. tests/core/alloc_check.c line 196 `#include <malloc.h>` fails:
  "No such file or directory", "alloc: FAILED TO BUILD alloc_check.c", rc 2.
  The log is docs/dev/lanes/r59oom_evidence/alloc_mac_before.log. Ruling R1
  accepted this. A finding for main: alloc_check.c, its `<malloc.h>` include
  at line 196. The Linux commands and their expected results are under
  STATE AT HANDOFF.

**Tip against base (R2).** The same commands were run, on this Mac, at the
base 4e52ae77d and at the tip:
- Base: a `git archive` export under scratch/r59oom/, given a local
  `git init` so the tree listers see a repository, built CC=gcc-16.
- Tip: the worktree.
- PROCS=2 for both, outside the suite lock. r61art held the lock, and then
  r63fix did.

The red lines were normalized (temp and tree paths dropped) and diffed. The
comparisons are in docs/dev/lanes/r59oom_evidence/basecmp/.

| suite | base verdict | tip verdict | red lines that differ |
|---|---|---|---|
| `make CC=gcc-16` | rc 0 | rc 0 | none |
| `make strict` | rc 0 | rc 0 ("whole tree compiles clean") | none |
| test-registry | rc 0 (219/0) | rc 0 (219/0) | none |
| test-memfn-link | rc 0 (12/0) | rc 0 (13/0, + the R-59 line) | none: one PASS more |
| test-rxtsource | rc 2: C3 (global.rxt line 964, `\B` on '', python 3.9.6), K255 ('/var/tmp' vs /private/var/tmp), and C1 legs A!=B, B!=C | rc 2: C3, K255 | none new. Base's extra C1 pair is the base tree's own location under /var/tmp (paths in the dumps); the tip has a subset of base's reds |
| test-codegen | rc 2: K100 (python 3.9 has no `(?>`), SABCOMPILE (S-U11 pc4_check, S3602 alloc_check no recipe, S3912 gcc-16 -Werror src/ir/dfa.c:2417), the twins/empty-.text cells (`[literal/dfa/byte] empty .text` and 34 like it, `[twins-plant]`, `[twins-population]`) | rc 2: the same lines | none (identical). TT-9 was red on the tip's first run (run_nomem.sh unlisted). I fixed it (san_excluded.txt) and it is green on this run |
| test-resource | rc 2: K260 (ld has no --wrap), F6(b) (alloc_check.c, `<malloc.h>`), ALTNF stair 600 over 320m | rc 2: K260, F6(b) | none new; the tip has a subset of base's reds |

**Heavy legs, under the Mac suite lock** (owner r59oom, taken 22:26 and
released after the base G2):

| suite | base verdict | tip verdict | red lines that differ |
|---|---|---|---|
| `make test-memfn-g2` | rc 2, checks passed 70,249,053, failed 10: floor default/head 64 loops 5 < 7 (window, both legs), population kernels 40 < 96 (find-any), sites 160 < 384 (one-member), (b) rows never chosen fn/mfind-w16 and fn/mfind-w32 | rc 2, the same counts and the same lines | none (identical; docs/dev/lanes/r59oom_evidence/basecmp/test-memfn-g2.cmp) |
| `PCREC_BOXLOCK=0 python3 scripts/emit_sweep.py --ref 4e52ae77d` | (the reference side) | `emit_sweep: DONE rc=0`, all 22 stream lines `movers=0 asymmetric=0` (population 8,858 per corpus stream), 762 s | 0 movers (docs/dev/lanes/r59oom_evidence/emit_sweep_tip.txt) |

The G2 reds are the Mac's: the SIMD-off arm64 host reaches fewer w16/w32
kernels and loop forms than the floors' Linux x86_64 measurement. They are
the same at base.

## Patch for main

The patch is docs/dev/lanes/r59oom_evidence/main_mapping.diff (83 lines,
src/gen/emit_dfa.c and src/gen/memfn_sites.c). It maps every pcrec caller of a
heap-backed kit entry, which is four sites:

- `window_reply_ask`: `mf_wdecide` DEFINE.
- The `PCREC_CAND_TRACE` re-ask in `ofs_site_define`. Here an `MF_NOMEM` is
  out of memory, not "asked-plan-differs".
- `req_run_at`: the cover row's NONE ask. Its `bool refused` holds the rc now.
- `kit_check` (memfn_sites.c): the one funnel for every
  `mf_define`/`mf_emit`/`mf_use`/`mf_call`/`mf_defined` result. Under pcrec it
  can only reach `MF_NOMEM` in an MF_TRACE kit, but the funnel is the
  general place.

Each site becomes `if (rc == MF_NOMEM) pcrec_ctx_nomem(cx);` ahead of its
existing internal-error fail. Applied in the worktree, the patch passed
`make CC=gcc-16`, `make CC=gcc-16 strict`, the MF_TRACE library build, and the
emit_dfa.c `-DPCREC_CAND_TRACE` syntax check. Then I reverted it: the branch
carries no src/ change.

I could not run alloc_check with the patch applied: it does not build on
Darwin (R1). The expected result on Linux: exit 8 and its NOTE lines ("failed
in the memfn kit's window ask and read ...", and the W10 NOTE) are gone. The
2,432 forced failures each in W1 and W3 that read "internal error: the memfn
kit refused" now read "out of memory".

Main's other edits come with this patch, and none is mine:

- tests/core/alloc_check.c: its `kit_nomem` matcher (`strstr(site,
  "window_ask.c")`, near line 550), exit 8 and the NOTEs can go.
- K222 closes.
- **S5213 loses its witness.** K222's own entry says so: the kit's failure is
  the only internal error alloc_check can raise inside a compound part. With
  the mapping it reads `PCREC_CAUSE_NOMEM`, so S5213's plant, which swallows
  `PCREC_CAUSE_INTERNAL` only, should read UNDETECTED. That row needs another
  witness.

## Plants

Proposed sabotage rows, one per reply path that could fall back to "no form"
or to an unflagged -1. Each plant is a literal BEFORE/AFTER, and each was run
by hand and read red (Validation). The suite is `tests/memfn/run_nomem.sh`.
The matrix has no arm for test-memfn-link today
(tests/mech/run_sabotage_matrix.sh lists `memfnfinder` but nothing that runs
run_link_checks.sh). So each row needs an arm that runs run_nomem.sh and
scores its `checks failed:` lines; adding one is main's or the matrix owner's
choice. The diffs are docs/dev/lanes/r59oom_evidence/plants/p1..p6.diff.

- **S-TBD-1** (p1), memfn/src/window_ask.c, `wdecide_framed`: drop the
  `if (hp.oom) { ...; return MF_NOMEM; }` block after `wd_free(&hp);`.
  Breaks: the framed ask answers -1 for OOM. Detector: ask-define, "heap call
  1 of 15 refused, the entry answered -1", 10 FAIL.
- **S-TBD-2** (p2), window_ask.c, `mf_wdecide` NONE: drop the
  `if (hp.oom) { /* R-59, as the framed body */ ... }` block. Breaks: the
  NONE ask answers -1. Detector: ask-none, 4 FAIL.
- **S-TBD-3** (p3), memfn/src/formhash.c, `fh_alloc`: drop
  `    else a->oom = 1;`. Breaks: a refused scratch block reads as a kit
  refusal (-1). Detector: form-hash, "heap call 3 of 24 ... answered -1",
  4 FAIL.
- **S-TBD-4** (p4), formhash.c, `mf_form_hash_text`:
  `int nomem = a.oom || line.oom;` becomes `int nomem = 0;`. Breaks: the hash
  of the part that fitted is written, answer 0 (the old silent wrong hash).
  Detector: form-hash and hash-text "answered 0", 8 FAIL.
- **S-TBD-5** (p5), memfn/src/compose.c, `define_sel` (MF_TRACE): the
  `kit_nomem(art, "mf_define")` after `wf_agree` becomes
  `kit_fail(art, "mf_define: out of memory")`. Breaks: the text is right and
  the answer is -1 (the pre-fix shape). Detector: the trace build's
  define/emit, 4 FAIL.
- **S-TBD-6** (p6), compose.c, `mf_emit`: `if (rc) return rc;` becomes
  `if (rc) return -1;`. Breaks: mf_emit flattens the define's `MF_NOMEM`.
  Detector: the trace build's emit, 2 FAIL.

## STATE AT HANDOFF

STATE: done, delivered on lane/r59oom (tip: the commit that carries this report).
RULINGS: R1 through R4 applied; R4 is the file's last entry. Per R4, tip G2 and emit_sweep ran on the Mac under the suite lock, which I took at 22:26 and have released (Validation). For R3: I had built my own base tree before it arrived, and r61art's base_verdicts.txt did not exist. For R1: alloc_check is not run on Darwin; its Linux commands are below.
OWED: none. The Linux checks below are main's at merge: alloc_check (R1), the mech rows, and the full suite. None of them is queued by this lane.

The Linux commands for main (dev box, in a checkout of lane/r59oom), with
what each should show:

1. Kit only, the premise and the after:
   `make -j16 && make alloc`. Expect alloc_check's exit 8 and its NOTE lines
   ("... failed in the memfn kit's window ask and read ..."), exactly as at
   4e52ae77d. Without main's mapping pcrec still reads MF_NOMEM as nonzero,
   so it still says internal error (R1).
2. With the mapping:
   `git apply docs/dev/lanes/r59oom_evidence/main_mapping.diff && make -j16 && make alloc`.
   Expect no exit 8 and no kit NOTE (neither the W1/W3 NOTE nor W10's).
   The 2,432 failures each in W1 and W3 read "out of memory".
   `alloc: every forced allocation failure was diagnosed, not aborted`
   appears only once alloc_check.c drops its `kit_nomem` exception (main's
   edit, near line 550). Until then the matcher still keys on the old text
   and simply no longer matches.
3. `make test-memfn-link`: 13 passed / 0 failed, with the R-59 line.
4. The re-anchored row: `bash tests/mech/run_sabotage_matrix.sh S3250`.
   Expect DETECTED (memfnfinder).
5. `make test-memfn-g2` on Linux. Expect it green, the floors held (on the Mac
   it is red at base and tip alike; see Validation).
6. After the mapping: `bash tests/mech/run_sabotage_matrix.sh S5213`.
   Expect UNDETECTED (it loses its witness, see Patch for main).
7. `make test` (the full suite, the manager's at merge).

Not mine, seen in passing:
- `python3 -I scripts/summary_lint.py --drift` names docs/summary/search_kit.md
  (memfn/docs/requests.md moved since 6107fc014) and 4 other summaries. None
  of it was caused by this lane.
- scripts/borrowtree does not run on the Mac (/var/tmp is a symlink).
- tests/core/alloc_check.c does not build on Darwin (`<malloc.h>`, line 196).
