# r244 crit-flipcand-design2 (design RE-CHECK) process record
- 18:30 coordinator start. Round dir absent -> created.
- FREEZE: subject docs/design/dfa_engine/flipcand_design.md rev 2 @ db8055fe8 (lane/flipdes2 head b2cf8fc37 adds only the
  lane report + history index). Rev 1 (r242) = 9a46a5f24; doc-only diff in R/subject/rev1_to_rev2.diff.
  Build commit: main HEAD 8d086dcd2 (= lane base merge). Rulings freeze decisions/plan @ 8d086dcd2 (D211, D212).
  Client spans_arch.md d4bf8bb0a unchanged (origin/lane/memfn-spans last touch = d4bf8bb0a).
  Code drift 5db3bfe8b..8d086dcd2 over src lib cli memfn tests scripts: EMPTY.
- Review tree worktrees/crit-flipcand-design2 @ 8d086dcd2, denylisted files removed (flipdesign_report.md, journal,
  FRESH, wake, owner), nice make -j2 rc=0.
- Kit: r242's kit copied + repointed; r242 sound tools copied to R/prev (repointed). Sanity: cmp.sh SAME on
  (?<=ab)d|xd and a utf8 pattern; splice ['bx'] SAME, ['b','a'] DIFF (r242 F1 reproduces on the real artifact).
- anchor_map_rev2.tsv: RM-7's req.c item functions bind S3372, S3373, S3376, S3377, S3378 (not in the design's RM-7
  "Checks" text, which names req_pres_spans' C26 rows): handed to ready.
- FREEZE NOTE: the author's drill/C-T5/C-T6 scripts live in scratch/flipdes2/ (launcher-denied); my own attempt to
  inspect drill.py's write paths was refused by the permission classifier. NOT re-run. Soundness re-derives.
- 18:33 launched 3 critics in one message (synchronous fan-out, unnamed): sound opus 10.4 min, 45 tools, 3 findings
  (+ r242 status); ready opus 9.7 min, 67 tools, 8 findings; ruling sonnet 4.6 min, 43 tools, 5 findings. All files
  CRITIC COMPLETE + lanecheck .done. All final replies LOST (expected). No resend/nudge.
- Compiles ~200 of 1,050, all before 18:45; no timing; nothing deferred to 01:00.
- Verification inline: SOUND-1 and SOUND-3(i) one-call splice repros reproduce; facts.h _stated, emit_dfa.c 5076-5093,
  C-b1/metric quotes, anchor map rows. 0 REFUTED.
- Scope slip: ready wrote and removed one temp file under /tmp (mandate says round dir only). No harm; noted in draft.
- Freeze drift at hand-back: main 39349f6ef (r243 filing only). None.
- Draft review.md 18:47; ~14 min from launch to draft. Review worktree pruned (wtprune --force).

## Process observations
- The ruled focus (soundness beyond the 17 arms) produced exactly the shape r242's lesson 2 predicted: findings are
  SILENCES of the rule text (unbounded piece/wall, mixed-sign entry), not errors in it. Several ruled families had no
  landmark site at T at all ((?i) prefixes, three single-byte lookbehind branches): a pre-launch ff.sh check of each
  ruled family would have let the brief swap them for reachable shapes.
- The anchor map built at setup over RM-7's moved functions became READY-1 directly.
- A 3-critic re-check was enough: no overlap between lenses (brief scopes by r242 id worked).
## Proposed changes
- Soundness row: per-piece-kind drill of the description builder's arms the text does not name (draft lesson 1).
- Readiness row: drill constructed outcomes through EVERY frozen rule over them (draft lesson 3).
- COMMON: before briefing a ruled family list, run ff.sh on one member of each and replace families with no PRE site.
## Framework notes
- Re-check rounds scoped by the previous round's ids (per-lens id list + a `## r242 status` section) give the manager a
  per-id status table for free and kept 3 critics disjoint.
