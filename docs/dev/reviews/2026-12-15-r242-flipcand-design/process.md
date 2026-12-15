# r242 crit-flipcand-design (design mode) process record
- 17:58 coordinator start. Launcher's dir crit-flipcand/ NOT EMPTY (an earlier round's files, 13:59) -> used crit-flipcand-design/; told main.
- FREEZE: subject docs/design/dfa_engine/flipcand_design.md @ 9a46a5f24 (rev 1; branch lane/flipdes1 head de29f3e87 adds only the lane report).
  Build commit: main HEAD 5db3bfe8b. Rulings freeze: decisions/plan @ d29d4d37f (= in 5db3bfe8b). Client: spans_arch.md @ d4bf8bb0a (origin/lane/memfn-spans, ancestor ok).
  Design's T = 921f1eac6; `git diff --stat 921f1eac6 5db3bfe8b -- src lib cli memfn tests scripts` EMPTY (no code drift T -> build tree).
- Review tree worktrees/crit-flipcand-design @ 5db3bfe8b, denylisted files deleted, nice make -j2 rc=0 (~1 min).
- Evidence re-run: C-T5 seedcensus.py over scratch/fliparch2/ek -> reproduces (266 primed; best 0:14, 1-31:229, 32-127:17, 128-191:1, 192+:5; tables 3). .coord/ct5.out
- Kit: p2all (libpcre2 10.46), drv.c/pc.sh/relink.sh/cmp.sh, anchor_map.tsv (12 rows over 10 moved functions).
- 18:03 launched 5 critics in one message (Agent tool here is synchronous-only: no background, no names; ran in parallel).
  sound opus 11.0 min, 45 tools, 4 findings; ready opus 9.1 min, 80 tools, 12; estate opus 6.6 min, 52 tools, 4;
  ruling opus 9.6 min, 61 tools, 13+addendum; meas sonnet 2.1 min, 9 tools, 7. All files CRITIC COMPLETE + lanecheck DONE
  (.done records). All 5 final replies LOST (expected). No resend/nudge needed. No denied-file leak reported.
- Verification inline (one-call oracle repros + quote/code reads): SOUND-1/2 facts + p2all; READY-7 code; ESTATE-1 script
  re-run reproduces; READY-4 awk line; D168 add.4 text; x1.010 absent from D-rows. 0 REFUTED.
- Freeze drift at hand-back: main bc1e010bd (r240/r241 filings only); no src/tests/decisions/plan change. None.
- Draft review.md 18:20. ~17 min from launch to draft.
- NOTE FOR THE FILER: critic texts in review/ cite `plan.md:N` (PL14); strip/replace with tags before commit.

## Process observations
- Overlap: RM-1 dual naming found by ready AND ruling (unprompted; neither brief named it). Member-byte multi-position
  found by sound (by drill) AND ready (by code read): two routes, one root (F1). Acceptable: different evidence.
- meas (sonnet, 9 tool calls) reasoned from text only; its findings are real but none measured (no timing allowed).
- Round dir collision at launch (crit-flipcand held r237's arch round).
## Proposed changes
- See review.md "Lessons" 1-3 (sibling-note id collisions to one lens; byte-keyed per-position fact drill; design dir name).
## Framework notes
- Synchronous fan-out worked: 5 critics in parallel, coordinator blocked ~11 min, no polling needed; nested final replies
  all lost but the pre-created file + CRITIC COMPLETE marker carried every result.
