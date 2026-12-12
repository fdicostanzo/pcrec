# memfn kit — wake-up brief

Rewritten 2026-12-12 ~11:45 by the kit session on the MAC (aarch64, M1 Max), at a pause after NEON V N0-N2 landed on main. ONE kit at a time.

## Who you are
The kit manager (`/pcrec-memfn-manager`). Register first: `scripts/session_role kit`; heartbeat cron `17,47` (prompt: pcrec-manager/monitoring.md §1, OWNER=kit).
- On the Mac: gestalt (/proc, xargs -d), monread and boxqueue are Linux-only; gestalt's "GONE: kit" is a false alarm. The box queue is main's (Linux): send main exact command lists, and main queues them.
- Mac: `gcc-16` = GNU gcc, plain `gcc` = clang. Heavy Mac runs take worktrees/.mac-suite.lock (owner line). Critic COORDINATORS take it for their critics.
- The hook blocks `cd worktrees/... && ...`: use absolute paths, git -C, or a (cd X && ...) subshell.
- `lanewatch --follow` takes ONE name; long lanes need `--quiet-min 240`, and check `ps` before acting on QUIET/CAP.
- Run a plain `make CC=gcc-16` BEFORE `make strict` in a merged tree (strict reads build artifacts; a stale tree reads a false MISMATCH).
- `scripts/check_claudemd_size.sh --all`.
- Review numbers: ASK MAIN. Main merges locally on Linux and pushes later: read origin/main after a fetch.
- NOTE: the post-compact hook injects worktrees/memfn/memfn/docs/wake.md (the stale 11-24 copy). THIS file (worktrees/memfn-r51/memfn/docs/wake.md) is current.

## STATE (12-12 11:45)
- **NEON V N0-N2 is ON MAIN**: merge 08e8d2b4d (PR #4, abi 116), origin/main bc98f6507. All Linux legs green (K1, K2b, K3, K4b, K5b; landing make test 200-neonland-test GREEN). `[responses] done: R-48 N0-N2` is posted and merged. N3 and N4 stay OWED under R-48.
- **The R-50 window split is on main** (done 12-11).
- Kit branches, all pushed, merged up to main bc98f6507: lane/memfn-r51 (ledger, journal, this wake) and lane/memfn-neonv (worktree memfn-neon).
- **Mac bench run of NEON (I-186)**: the owner's ask ("We need to do a bench run for that piece..."), then DEFERRED by him ("one session at a time... a later day we can do the Mac"). A bench session the OWNER starts drives it, pinned to 08e8d2b4d; the x86 I-185 window (12-13) goes first. N4's C6-N card TIMING waits behind it; the N3/N4 BUILDS do not.
- Nothing is running: no kit lanes, no kit queue jobs. The waiting list (worktrees/.mgr/waiting_on.kit) is empty.

## NEXT, in order
1. **N3** (opus lane, off lane/memfn-neonv at main's tip): G2-V and G2-N at arm64, the NEON sabotage rows (ids S4500-S4519 reserved), V2's mech row, CHECK-3/4/5, the stale strict deps (targets.check stamp), region_placed (read it, or use pcrec_memfn_target_has_region, and drop the field), the d27.py re-aim. Plan items: docs/dev/reviews/2026-12-11-r224-memfn-neonn2.md (RULING).
2. **N4** (sonnet, can share N3's lane per the design): MEASURE-1/2/3, EMITTED-1, the cards.py Darwin rows, the P-core placeholder. Build only; its C6-N timing waits for the Mac bench (I-186).
3. **K187** (card tooling): refused vs killed, plus the PRE-EXISTING c6selftest red ("cards: time: a pool was refused; no timing" -> FAIL PREPARE C6 c6_hex32; same 7 rows at a290cb1b5).
4. **S3061**: the run_g2_pres recorder spin under the plant -> DETECTED.
5. **D209 for memfn/**: convert every memfn/ guide to the D209 shape (memfn/src/CLAUDE.md is near 12 KB); pin each directory walker's EXACT count with tests/lib's list_files / pop_pin (countpins landed on main 66fde8715; the kit's walker list is docs/dev/lanes/countpins_report.md and countpins2_report.md on main).
6. **Class-jump rev 3** (R-52, worktree classjump2 -> pushes to lane/memfn-classjump, now at 772a648c1 with L0's outputs in docs/design/memfn/class_jump/out/): fold the r217 RULING (U2 fix-now, U3 plan, F11 text), the 18 partial ids, decide.py's post-run fixes (F7, F9-F13), and the L0 findings (journal 12-12): COMPOSE flips 4c -> 4a; K_MIN 32 (\d) and 64 (V forms); arm 4 is a regime trade at hex and word classes; POS-HEAD only in the range spelling; the FLOOR is 0.267. Owner on Q-2 (verbatim in the journal): "Agree. In particular the test is a range." The COST-BASED spelling rule (one- or two-op tests direct, wider classes table) is the KIT's READING, for rev 3 to TEST with a (?i)a{32} case-pair cell; also check how pcrec routes (?i)a{32}. Then a light re-check, then the BUILD-GO to the owner (with F14). Main's F32: may [COVER-WIDTH-KIT] read L0's cells.
7. Prune the delivered lane worktrees (neonn0/n1/n2/n2fix/neonk5, neonvd..neonvd4, memfn-winsplit, memfn-wsplit, tt6fix, classjump): `scripts/wtprune` dry run, then `--apply`; then `scripts/branchprune`.

## Owner rulings 12-11/12 (verbatim in journal.md)
D209 (guides: purpose, one line per file, NOTES.md; exact walker counts); Q-2 "Agree..."; the Mac bench ask and its deferral.

## Lessons (12-11/12)
- A lane that moves sabotage anchors runs m6read_check_sab_anchors before handing back (n2r224 shipped stale anchors).
- A pre-existing red is proved by running the SAME stage at the pre-change sha (c6base), then filed, not fixed in the change.
- Main moved during the checks, so main tested the MERGE before pushing (landing.md: test the merge when main moved).
- A peer's "agree" covers exactly what was asked: a rule the kit inferred from the owner's questions is recorded as the kit's reading, not his ruling.
