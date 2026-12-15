# Fresh knowledge — current issues, timestamped

Detail beyond summary level about CURRENT issues, kept a few working weeks. Not rewritten per session (unlike
wake.md), not permanent (unlike the journal). Add at the bottom: `- YYYY-MM-DD HH:MM — text (refs)`.
An entry older than 21 days is promoted into a summary or deleted (`scripts/summary_lint.py --drift` names them).

- 2026-12-14 17:20 — U3 step 4 (lookaround default flip) LANDED, main 9d90cb691 (merge 0ee804f35); cloud full suite green except mech's 8 stale rows (re-aimed at the deny) and the kit-known S3061. ~24 further rows' witnesses would be stronger under the deny: optional. ([CHECKERS], r232)
- 2026-12-14 17:25 — [UTF8-RATE] census: ~500 of 13,157 -e utf8 compiles move their scan byte; a repertoire-only UCD table does NOT fix K189 `(?<=é)x`, only a usage-weighted one does. Owner question utf8-weighting OPEN (lean: repertoire + rarest-byte-of-the-character, untested).
- 2026-12-15 03:10 — bench O-128 answered in I-190: flip default vs deny, 48 faster / 13 slower of 64 moved; reach-dense x1.093 a 4th class (early reject lost); run-nlb-ab-cd4 x3.075 widens class 3. ([U3-REBENCH] first window read; row stays open, [FLIP-LOSSES])
- 2026-12-15 05:20 — [ENG-TDFA] U2 LANDED 0fc9a6b73 (one DFA success writer, byte-identical C; r233 F1 closed by S4538). Next U3, the fact, dark: feature lane tdfau3. U4 carries r233 F2 and F10. (docs/design/dfa_engine/fixcap_design.md §9)
- 2026-12-15 09:30 — owner "flip-losses: agree": one row [FLIP-LOSSES]; at 13:20 started as the OPTIMIZATION lane of the three-lane model (feature, opt, admin), D86 reaffirmed.
- 2026-12-15 10:30 — CI red at 999d834f0: run_arm_floors.sh in neither tests/lib/san_scripts.txt nor tests/lib/san_excluded.txt (TT-9); fixed 81ef08c3e. Lesson: a sized critic round runs make test-codegen when a change adds a test script.
- 2026-12-15 10:36 — jitloss ruled: the 15 search-cost cells stay evidence on [OPT-A]; [FLIP-LOSSES] not widened. Kit search sites call glibc memchr (SIMD inside), relevant to D210 readings. (docs/dev/lanes/jitloss_report.md)
- 2026-12-15 13:43 — flipspike: (b) pre-verify VALIDATED (k+1-byte window; one-byte form WRONG on `(?<=ab)c?d`), (E) skip from every seed state VALIDATED; (a), (d) REFUTED ((d) repeats walk-vs-V1); (c) WEAK to [OPT-A]. Next: architecture note for (b)+(E). (docs/dev/lanes/flipspike_report.md)
- 2026-12-15 13:43 — owner on labels: a label = a backreference without a recorded capture, regular when the group is finite = [BACKREF-FINITE]; syntax lean an optional `&` (docs/dev/pred/from_main.md M-21; pred_mapping.md).
- 2026-12-15 13:45 — lane sumtier building this summary tier (docs/summary/, scripts/summary_lint.py); process edits proposed in docs/dev/lanes/sumtier_report.md, not yet applied.
- 2026-12-15 14:30 — review r235 (flipcand, arch note for (b)+(E)): NOT ACCEPTED, revise (on main 99287bba9); rev 2 is next.
- 2026-12-15 16:00 — review r236 (sumtier): READY WITH LISTED FIXES; lane sumfix applies them (13 accuracy fixes, [U3-REBENCH] plan row STATE corrected to started, four lint fixes).
