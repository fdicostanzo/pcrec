# r241 flagmap process record (coordinator)
- 17:54 freeze: subject docs/design/flag_demote_map.md @ 86c98b051 (lane/flagmap); map cites 85e96ba59; build commit main 5db3bfe8b.
  85e96ba59..5db3bfe8b differs only in docs/dev/decisions.md (+D211), decisions_owners.tsv, dev_journal.md: no code drift.
  Rulings frozen at 5db3bfe8b (decisions d29d4d37f, plan 85e96ba59-era). D195 decisions.md:10250; plan row [FLAG-DEMOTE].
  Manager's Q1-Q7 + MIN_BITS rulings homed in the subject (last section). No earlier review.
- Review worktree worktrees/crit-flagmap @ 5db3bfe8b, denied files git-rm'd (flagprep_report, dev_journal, FRESH); built nice -j2 rc 0 (~1 min).
- Spellings checked: --list-axes, -fno-possessify, --harness=no-compound, --emit-facts all rc 0.
- Notes for drafting (coordinator-noticed, not given to critics): plan row "next:" says "bit 55 reserved by the kit" vs map's release;
  D195 "an abi event where rx_info's kept-flag set changes" vs map "NO abi bump"; plan "First step" says "axes table gets a harness-spelling column" vs map reusing cli_flag.
- Lenses: premise (sonnet), slots = slot tracing + ruling + standing questions (opus), contract (opus), checks = check adequacy (opus).
- 17:56 launched 4 critics in one message (unnamed): premise sonnet, slots/contract/checks opus.
  Returns: premise 6 min (9 ids), contract 9 min (8), slots 9 min (15), checks 11.5 min (12). All files complete + lanecheck .done;
  all 4 final replies lost (expected); files were the delivery.
- 18:08 verified inline (12 quote/count claims, all HOLD; no REFUTED); no verifier agent. Freeze drift: none.
- 18:10 review worktree pruned (wtprune --force; diff saved worktrees/.wtprune.force/crit-flagmap-20261215T181055.diff = the denied-file git rm's).
- 18:10 draft review.md: 44 ids -> 23 consolidated; answer-level F1, F2 (+ F5 silent risk); rulings F9 amend, F14, F16.

## Process observations
- Overlap concentrated on tagged-key consumers (F1 x2, F2 x3, F3 x2, F4 x2): no lens owned "every consumer of a key";
  SLOTS, CONTRACT and CHECKS each walked the axes.def X-macro includers. Cheap, but one owner would free time.
- The coordinator's pre-brief notes (abi sentence, bit 55, spelling column) were re-found blind by SLOTS.
- PREMISE (sonnet) right-sized: 6 min, all counts re-run, found the cand_select gap (F5).

## Proposed changes
- Skill §4/§5: when a design re-encodes KEYS of a declared table (tag bit, second word, type change), COMMON names the
  census command for every X-macro includer of that table and assigns "every consumer of a key" to ONE lens with the
  four-primitive drill (OR-into-mask, per-bit walk, whole-key compare, single-bit assert). (r241: F1/F3/F4 x2, F2 x3.)
- Check-adequacy lens: for a demotion/rename of CLI spellings, ask which gate derives its arms from what the shipped
  binary accepts, and require an ARM MANIFEST (r241 F6: 50 -> 29 identity-gate axis arms, unseen).

## Framework notes
- A mostly-mechanical map still carried a mechanism-level defect in its one new primitive; 4 lenses was the right size.
