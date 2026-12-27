# r64cut report: walk_vector.md rev 2, cut to placement (A)

Lane r64cut (opus), 2026-12-26, branch `lane/r64cut` cut from `lane/memfn-r64` @ 29e9a9b83. Design only: no edit under `src/`, `cli/`, `lib/` or `memfn/src/`. Deliverable: `docs/design/memfn/walk_vector.md` rev 2 and this report. Evidence: `docs/dev/lanes/r64cut_evidence/`.

## Summary

Rev 2 of `walk_vector.md` cuts the design to placement (A), as the owner ruled (D240) and main answered (`memfn/docs/requests.md`, "R-64: `vector-loop-placement` ANSWERED" and "R-64 rev 1: the kit's five questions, by slug"). The window search's byte loop becomes ONE always-inline file-scope function per E-find WALK site, `<H>wv`, at every layer. Its `__body` holds today's loop text byte for byte: the parameters keep the site's names S, N, C, so the kit renders the row below's `find` text into it unchanged and adds `return C;`. The vector rows (q16 NEON, w16 SSE2, w32 AVX2) are level bodies of that same function, H1's shared kernel (vany.c's, generalised). Each returns exactly the value the OFF loop leaves, for every input.

**A correction to a number main and the brief quote.** Rev 1 counted machine code moving on 139 of 143 census patterns. Its splice also rewrote the test (`s[i]` over positions), so that count was not of (A)'s wrapping. Re-counted for rev 2's text (`r64cut_evidence/a1_census.py`, 143 patterns, Mac arm64): gcc-16 -O2 moves on **52 of 143**, Apple clang -O2 on **9 of 143**, and answers are identical on 143 of 143. This agrees with main's hand test on every pattern the two share: gcc moves on `\d{8}`, `\d{16}`, `([.!?])\s`, `([[:upper:]]{2})\b` and `\b(\d{4})\b`, and does not move on `([^a-z ])`; clang moves on none of them. The cause, read from `\d{8}`: gcc no longer joins the walk with the candidate loop, so a stepped byte costs 8 instructions where it cost 11. The timing still comes first, because those patterns move.

**One question was raised and answered during the lane:** `vector-loop-wrapper-abi`. I recommended no abi step at the wrapper, by D207. The kit manager took that as rulings R1. Main then confirmed it (rulings R2, precedent K262). The wrapper lands as a (B) re-pin at the same abi; the abi step comes with the vector rows' new `MEMFN_FORMS` values.

## What was cut

- (B), (B') and (C) are one line each in a "not taken" list (§3.6), each citing D240. Their arms are gone from §4 (loads table: OFF, (A) at OFF, (A) at q16), §6 (S5663/S5664 withdrawn; S5658 reworded to "a level row admitted at OFF"), §7, §9 (U0 and U0' deleted) and §10.
- §3.4-§3.6 of rev 1 (four placements, the bytes comparison between them, the NEED-conditional recommendation) are replaced by §3.4 "Placement (A), worked fully" and §3.5 "What the default move costs, counted".
- Rev 1's G3 (two arms on the NEED) becomes one goal: the default moves once, by the wrapper, timed.
- The register and roadmap tables keep only (A)'s dispositions. Row 61 is added: corrected at `wf_b_walk`, still open at `pf_walk`.
- Kept: §2 (premise), §3.2 HOMES H1-H5 (H1 gains the offset column; H3's OVER is the wrapper's body), §3.3, the vany-shape loop and its prototype table, Tables 1-2's reach figures (now stated as (A)'s reach), §11 Evidence (extended).

## Placement (A) stated

`walk_vector.md` §3.4:
- **Names and signature:** `<H>wv__body`, `<H>wv__<stamp>` per level (U3 only), and the selector `<H>wv`. All are `static inline __attribute__((always_inline)) size_t f(const unsigned char *S, size_t N, size_t C)`; `__body` is also `unused`, as V's is. `<H>` = `<prefix>_mf<handle>_`.
- **Where it is emitted:** E-find's define (`wf_find_define`), at file scope, through the DEFINE sink. That sink already carries V's span functions and D-hors's table. Rendered by `memfn/src/window_find.c` (`wf_b_walk_fn`, `wf_b_walk_fn_define`). `ren_search_row` gains a `define` column, with the stream rows' column as the precedent. The selector is written by `kit_selector`.
- **The call** at every layer: `C = <H>wv(S, N, C); `. It is the same line at OFF and ON.
- **The OFF body:** `wf_b_walk`'s piece byte for byte, then `return C;`. The `\d{8}` text is in §3.4.2. The brief's stop rule ("(A) cannot keep the OFF body byte-identical in the function's interior") does not fire.
- **The contract:** the loop's exactly. The least C' >= C with P(C') < N and T(C'); else N - d where P(C) < N; else C.
- **How the levels supply bodies** (§3.4.4): the kernel at q = C + d. It falls to the next level and finally to `__body` on its entry test, and returns hit - d or N - d, which is the OFF value at every input. Only the selector's call line differs between OFF and ON, and that is the existing replaced-call-line aside. No SIMD-only line goes inside a function body.
- **Row and deny:** row `B-walk-fn`, first among the WALK rows, with R-62's predicate opening reused. Deny `walk-vector`, `MF_L_SCALAR`, live at both settings, following `span-vector`'s precedent. Level denies `walk-vector-{q16,w16,w32}` are `MF_L_SIMD`. There is no stamp at OFF.
- **E-stmt (§3.4.6):** the signature is frame-free, pf_walk is the d = 0 case, and the shared kernel is vany's (r390 F8). It is not designed here. It follows on when captures step 4 ([ENG-TDFA]) is switched on.

## Build units re-cut

`walk_vector.md` §9, in main's order:
- **U1 (kit, 0 bytes):** the (form, level) relation, `prefix_holds` generalised, vany's mask-writer and offset columns, the shared tables, and the S5660 fixture. The check is the identity sweep OFF and ON, 0 movers. If R-62 has landed, its predicate opening is reused. If it has not, U1 builds the opening exactly as walk_table.md designs it.
- **U2 (the wrapper, its own landing):**
  - the row, the function, the define column and the deny `walk-vector`;
  - the generalised wrap identity check, which extends `span_vector_identity.py` per form rather than copying it;
  - the movers census with a K35 floor;
  - S5665-S5667;
  - the spec hunks: registry.md §6¶8a/¶8b and tuning.md §2.43¶3c;
  - a (B) re-pin at the same abi plus every pin its bytes move, with no abi step (rulings R2);
  - a timing by a rule frozen first (§7.1), then code critic r391 and the full cloud suite.

  If R-62 has landed, `__body` is B-walk-table's text where that row holds, its table is written first, and S5667 is live. If not, R-62 later enters as a body of the function.
- **U3 (the vector rows as bodies):**
  - U3.1: the level rows, the ops, the level denies, the stamps, and the abi bump with its grep ritual;
  - U3.2: G2;
  - U3.3: sabotage, with a cloud run and a Mac run;
  - U3.4: the rule and the timing, both layers;
  - U3.5: the gates.

  The yardstick is the wrapped OFF artifact: R-62's body where it holds, else the wrapped B-walk.

## pcrec hunks (D239, D240)

`walk_vector.md` §9.4 lists every pcrec-side hunk by unit, each with the grep that found it. **No hold exception is needed** (main 22:55, `vector-loop-hold`).
- **U2:**
  - no `src/` hunk;
  - registry.md §6¶8a/¶8b and tuning.md §2.43¶3c;
  - the (B) pin in `tests/codegen/run_recursion_identity.sh`;
  - `scripts/emit_sweep.py` floors;
  - `tests/axes/memfn_arm.py` and `tests/ci/cloud_axes_shards.tsv`;
  - the readers of `B-walk`/`RB_WALK`: `tests/memfn/renderer_rows.tsv`, `purity_rows.tsv`, `stream_support.tsv`, `decider_census.tsv`, `d27_frame/d27_frame.c` (blinded, re-cut) and sabotages S2982 and S2992;
  - `tests/memfn/span_vector_identity.py`, generalised;
  - the `.rxt`/size pins if they move.
- **U3:**
  - the abi number's readers. `git grep -n -I -w 121 -- src tests docs/spec lib cli scripts memfn/src memfn/tests | grep -i abi` gives 11 lines at this tree, plus `abi_changelog.md`;
  - match_api.md §6.3.10, limits.md §8.3, tuning.md §2.43 and registry.md §6;
  - the `SIMD_GUARDED_BYTES` readers.
- **At no unit:** no StrBuf hunk, no sink member and no `MF_SITE_ABI` step.

## Timing rule shape for the wrapper

`walk_vector.md` §7.1:
- **Programs:** OLD is `--memfn=no-walk-vector`, byte-identical to the parent by the identity check. NEW is the wrapped default. OLD2 is OLD run again, and is the null's arm. Both -O2 and -O3.
- **Population:** only patterns whose machine code moves are timed. The census is taken per compiler, -O level and box, over the corpus, the bench patterns and a new hash-halved list that includes R-64's six patterns and main's eight. Patterns that do not move are listed, not timed.
- **Texts and figure:** loopmend's, with dense, near, freq and short in the set.
- **Null:** OLD2 against OLD, per text, 95th percentile. For the x86 box, main's tonight run `290-loopmend-timing` (K2 against K) gives one, stated beside the rule's own.
- **Marks:** "no cell over 1.03" is a PROPOSAL, read against that null. Every losing cell is reported with its cause (D233). A pattern the wrapper slows goes to the owner through main (D240).
- **The x86 run:** needs a window main clears. The design names the job and does not run it. The Mac (gcc-16, clang) can only say no.

## Open questions

`walk_vector.md` §10. Answered, each with a one-line record and its source:
- `vector-loop-placement`
- `vector-loop-need`
- `vector-loop-hold`
- `vector-loop-body-line`
- `vector-loop-drift-k` (K264)
- `vector-loop-groups`
- `vector-loop-wrapper-abi` (raised in rev 2, answered by main via rulings R2)

Open, updated for (A):
- `vector-loop-r62-inside` (main, new): if R-62 lands after the wrapper, does its verdict carry over to its text inside the function?
- `vector-loop-mac-verdict` (the owner): U3 only.
- `vector-loop-sse2-row` (kit)
- `vector-loop-floor` (kit): no floor; the wrapper wraps every WALK site.
- `vector-loop-one-member` (kit)
- `vector-loop-layer-axis` (kit manager)

## Charter vs committed

| brief item | committed |
|---|---|
| (1) §3 cut to (A): name, signature, attributes, where emitted, kit file, OFF body byte for byte, levels' bodies; (B)/(B')/(C) one line each citing D240; arms dropped elsewhere | §3.4.1-§3.4.4, §3.6; §4, §6, §7, §9, §10 carry (A) only |
| (2) the function E-stmt's pf_walk/pf_walk_bounded can call later; vany's kernel shared (r390 F8); E-stmt use not designed, trigger captures step 4 | §3.4.6, §3.2 H1, §8 |
| (3) §9 in main's order: U1 0 bytes; the wrapper its own unit and landing (abi per the ruling, readers by grep, (B) re-pins, spec hunks, deny row, frozen-first timing of the default); vector rows; U0/U0' deleted; R-62 landed / not landed per unit | §9.1-§9.3. The wrapper's abi line follows rulings R2 (no step; the grep ritual is at U3) |
| (4) pcrec hunks by grep, no hold exception | §9.4 |
| (5) the wrapper's timing rule shape; only movers timed; main's hand test; 1.03 a proposal against a named null (290-loopmend-timing); losers to the owner; x86 job named, not run | §7.1. Rev 1's 139 of 143 corrected to 52 of 143 (gcc-16 -O2) for rev 2's text, §3.5 |
| (6) answered questions recorded with sources; the five kept, updated, all slugged | §10 |
| (7) header rev 2 with changelog; §11 kept; every today-number with its command | header and changelog; §3.5, §9.4 and §3.2 H5 carry their commands; `r64cut_evidence/` |
| report line in the lanes file list | added to the per-lane history index `docs/dev/history/claude_md/docs__dev__lanes.md` (docs/dev/lanes/CLAUDE.md's rule: "A lane's report MUST be added to the history index"; that CLAUDE.md lists file KINDS, not lanes). `docs/design/memfn/CLAUDE.md`'s line for the note updated to rev 2 |

Runs: the build (`make -s -j4 CC=gcc-16`, seconds) and `a1_census.py` (about 5 minutes of compiles over 143 patterns). There were no heavy runs and nothing is owed.

## STATE AT HANDOFF

- `docs/dev/lanes/r64cut_rulings.md` was re-read before the commit and before this report. The last entry applied is **R2** (`vector-loop-wrapper-abi` ANSWERED by main: no abi step; §10 records it; the switch is dropped from §9).
OWED: none

- STATE: done. Commits are on `lane/r64cut`. `scripts/lanecheck r64cut` was run to DONE. `summary_lint.py --drift` names five summaries drifted by anchors this lane did not move (search_kit.md: requests.md, tuning.md §2.62; pred_mapping.md; testing.md): not this lane's to fix.
- Next step: re-check round r395 on rev 2. After that, U1 can start on the Mac; it is a kit build under the D239 go.
