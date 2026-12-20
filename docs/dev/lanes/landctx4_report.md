# landctx4 report: R-55 design rev 3 (fixing review r253)

Lane landctx4 (opus), 2026-12-19, branch lane/landctx4. Subject: docs/design/memfn/landctx_design.md, rev 2 -> rev 3,
following the kit manager's ruling at the end of docs/dev/reviews/2026-12-19-r253-memfn-landctx3-design.md. Build
tree T = 6c2473822; the branch carries no code change past T (`git -C /Users/claude/pcrec/worktrees/landctx4 diff
--stat 6c2473822 HEAD -- src memfn cli lib` prints nothing). Built once with `make CC=gcc-16 -j10` (rc 0). Every
command below was run from the worktree root, with scratch at /var/tmp/pcrec-claude/scratch/landctx4.

PREMISE TEST (r253 PFX-1): HOLDS. `build/pcrec --features all -fcomments -p rx -o $SC/item.c --pattern
'(?<=item )done'` (rc 0, abi 116), then `grep -n 'NECESSARY-RUN SEARCH\|rx_reqrun__body\|^static inline size_t'
$SC/item.c`: the comment is at :183 (`run_comment`), `rx_reqrun__body` at :189 and the selector `rx_reqrun` at :203
(both `fn_define`'s). The comment's bytes come before the FUNC's on the same sink. The design of record does not
contradict the brief.

## Finding map

| r253 | disposition | where rev 3 fixes it |
|---|---|---|
| PFX-1 | FIX-NOW | Shape (i), as ruled. A new block, THE FUNC DEFINE'S TWO HALVES, sets out `ofs_fn_decide` (the walks, `fn_rungs`, rung names, and from LC-1b the `pc` ask that writes `site_rec.pc`; it writes no sink byte) and `ofs_fn_render` (today's tail of `fn_define`), plus `fn_plan` on the caller's stack. `ofs_fn_define` and `ofs_fn_define_at` keep their signatures and run decide then render. THE BYTE-IDENTITY STATEMENT covers every caller found by `grep -n 'fn_define\(_at\)\?(art' memfn/src/*.c`: precheck.c:274, ofsskip.c:962 (`ofsskip_define`), window_find.c:289 (`b_fn_define`) and the two wrappers. THE EVALUATION ORDER step 4 lists `run_comment` as a reader and gives the emission order of every writer on both sinks. Also: "Today" PREMISE TEST 4, the LC-0 row of Units, and plants `pctx-split-order` (LC-0) and `pctx-comment-before-decide` |
| PFX-2 | FIX-NOW | A new block, THE ASK POPULATION: `pc` is asked only where `kit_pres_landmark >= 0` and that entry has w >= 1. P1 becomes the ask's precondition, so the walk has rows P2-P4. Every other entry with w >= 1 gets PCTX `why=role` without an ask. Also step 5, the CHOICE-table bullet, `pctx-pc-reask` ("none elsewhere"), and a new plant `pctx-ask-everywhere` |
| PFX-3 | FIX-NOW | Q-10 is re-derived at FUNCTION granularity (stated, with the reason: S24 says "named, not edited"). It now lists 42 site edits / 38 sites by unit; ONE is mapped by name (`MF_SITE_ABI`, S24 column (b)). The recommendation is resized: an ADDENDUM to flipcand_arch.md's S24 row, not three ride-alongs |
| PFX-4 | FIX-NOW | "The readers raised": `wf_at`'s two declaration lines move from window.h to kit.h at LC-0. Each position uses one `kb` temporary. verify_chain's table branch reads the same index temporary. Its RUN branch is a named one-off |
| PFX-5 | FIX-NOW | "The readers raised" names the MEMBERSHIP family: three choosers (`wf_member_of`, `member_test`, verify_chain) over the leaf `kit_set_test`. `set_at` is verify_chain's chooser extracted, so it is not a fourth. It is not `wf_member` because there is no plan. The family is named in Q-7's register row and in THE BOUND'S HOMES |
| PFX-6 | FIX-NOW | One signature per helper, with `art` and the `kb` temporaries (`set_at(art, o, ...)`, `kit_ctx_chain(art, o, ...)`, `kit_back_bound(&bnd, ...)`). The render section uses the same calls |
| PFX-7 | FIX-NOW | "The statement": the cut cannot fire (w + L <= 40), and the kept `len > MF_WSPAN_POS` refusal is the guard. LC-1a's memfn.h hunk rewords `mf_run_reply`'s indexes and `n` as OWN positions and L. Updated to match: "Notes to main" and the unit 4 row |
| PFX-8 | DOC | (a) THE FLOOR: the FN_BODY cell is read inside the decide half; the `mf_use` re-check is the precheck row's only. (b) window_text.c:158/:160 in THE BOUND'S HOMES and Q-7. (c) finder.c:880 `kit_wspan_at` source. (d) TEXT FACTS: the PC1 clause for the scan-less branch |
| CHECKS-1 | FIX-NOW | THE ORACLE reads THREE answer replies; the VERIFIED MEMBER SET (`mem[]`) is added. The ASSIGN oracle statement gains "every verified member other than the landmark occurs in `[lo, n)`" for both landmark kinds. Also "The ASSIGN semantics", standing question 2, and `pctx-rest-leak` |
| CHECKS-2 | FIX-NOW | A new block, THE REACH COUNTERS' SOURCE: the `G2SITE` trace join (`d3_pass`) supplies the ARMS record (member landmark), the BODY-slot record (BODY rows) and the PREFIX-slot record (rung). No reply field is added, as ruled. `pctx-no-every-pos` and P4's fallback read the same counter |
| CHECKS-3 | FIX-NOW | A new block, THE COMMENTS-OPEN RENDER: a second define through a comments-open sink for each widened run-landmark site and its w = 0 twin, outside the hash-pinned stream. It runs a PC2 byte compare and a PC1-form check per `run_comment` branch, with a per-(form, branch) reach floor. Plants: `pctx-comment-pc2` (red on the PC2 compare), `pctx-comment-before-decide` (red on the PC1 check) and `pctx-cmt-closed` (red on the reach floor) |
| CHECKS-4 | FIX-NOW | Check (f) is `test-memfn-d27frame`: red on a crossed floor, re-measured by the file's own method, neonk5 precedent. Decided: `no-pres-ctx` joins run_presence.sh's deny list at unit 4, not LC-1b. Also standing question 3 |
| CHECKS-5 | FIX-NOW | THE EXPECTED CHOICE reads the RUNG reply (the trace's PREFIX-slot record per `G2SITE`) at every target pass. "In EVERY pass" now holds, and rev 2's "not derived at SIMD" sentence is withdrawn. The detector is plant `pctx-rung-by-target` (EXACT at the SIMD pass plus the PCTX compare) |
| CHECKS-6 | FIX-NOW | Goals G2: "C-b1's census carries 16 patterns; LC is stated on 14, and B1 states it on 11" |
| CHECKS-7 | FIX-NOW | Q-9 re-counts row 46's cells: 5 `*_row_contract`s, and 5 enumerators plus the four unwalked window tables. It names the TAKEN condition: a missed pass on a wanted table, wanted window-table REACH, or six passes |
| CHECKS-8 | FIX-NOW | THE PC2 IDENTITY GATE's causes gain `why=body`. Witnesses: `fn-mfind` under a new `mfind` lever state of the new stream, and `fn-every-pos` under the fallback. A reach count is kept. If unreached, the report must say so |
| F11 reading | ruled line | "What moves bytes, abi and spec": the FLAGGED bullet becomes "RULED (kit manager, 2026-12-19: deny-ROW spec hunks at LC-1b, D80; EFFECT hunks at unit 4)" |

## Revision summary

- The one design change is PFX-1's chosen shape (i). `fn_define` splits at LC-0 into a decide half and a render half.
  `precheck_define` calls decide BEFORE `run_comment` and render AFTER it, so `run_comment` reads the `pc` decision
  from `site_rec.pc` instead of preceding it. The other two callers (the OFS FIND arm and window `b_fn_define`) go
  through the unchanged `ofs_fn_define`/`ofs_fn_define_at`, which run decide then render back to back. They are
  byte-identical by construction and never ask `pc`. The one reordered caller crosses only `run_comment`, which reads
  no state the decide half writes and writes no trace, while the decide half writes no sink byte. Both facts carry
  commands at T in PREMISE TEST 4. The LC-0 gate adds emit_sweep's `-fcomments` arm, the `(?<=item )done`
  `-fcomments` artifact, the witnesses' trace streams and plant `pctx-split-order`.
- The ask population is defined (PFX-2). Before unit 4 the corpus asks `pc` nowhere.
- On the checks side:
  - three oracle replies (CHECKS-1);
  - one reach source, the `G2SITE` trace join (CHECKS-2);
  - a comments-open render with its plants (CHECKS-3);
  - the rung reply at every pass (CHECKS-5);
  - the `why=body` cause (CHECKS-8);
  - check (f) (CHECKS-4).
- Text: the helper signatures and their `kb` temporaries, `wf_at` visibility, the membership family, the unreachable
  cut, the reply's own-position wording, Q-9's re-count, Q-10's re-derivation, CHECKS-6's count, the PFX-8 nits, and the
  F11 ruled line.
- Every r251/r252 fix is kept. The rev 2 phrases that rev 3 replaces were checked by `grep -n 'once per site with a
  landmark\|exactly TWO\|two kit PICKS\|155-158'` (0 stale hits).
- docs/design/memfn/CLAUDE.md's index line now reads "PROPOSED rev 3, r253 fixes".

## Open questions

No new open question. Rev 3 re-sizes two of main's existing ones:
- Q-10 (main): the recommendation is now an ADDENDUM to flipcand_arch.md's S24 row, listing R-55's 38 sites by unit.
  flipcand_arch.md is main's file, so the text is proposed in the note and main files it, or rules otherwise, before
  LC-0's build go.
- Q-9 (main): the answer now re-counts row 46 and [ARV-8-REACH-TABLES] and names the TAKEN condition. Main edits both
  files.

Still open as in rev 2, for main after the re-check: Q-1, Q-2, Q-3, Q-4 and Q-7. Q-7's row now also names the
membership family. Q-8 goes to the owner.

One build item this design now asks of LC-1b: the RUNG-reply join column (CHECKS-5) and the comments-open render
(CHECKS-3). Both are S-sized G2 harness work, and the note names them as such.

## STATE AT HANDOFF

STATE: done. Rev 3 and this report are committed on lane/landctx4. The rulings file
docs/dev/lanes/landctx4_rulings.md was empty at every re-read: before each commit, and before this report. Last entry
applied: none.
Validation: design and measure only.
- One build (`make CC=gcc-16 -j10`, rc 0) and one compile for the premise test (`-fcomments` on `(?<=item )done`).
  Everything else was greps over the tree at T.
- Fewer than 50 compiles, so the Mac suite lock was not taken.
- No jobs were queued. No worktree was reused with pending jobs.
- `make -s test-spec-history` (checks passed: 11, failed: 0, rc 0) and `make -s test-plan-lint` (45 plants, 2 checks
  passed, rc 0), both run on the rev 3 text before this commit.
OWED: none
