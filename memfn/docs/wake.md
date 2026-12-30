# memfn kit — wake-up brief

Rewritten 2026-12-29 ~23:40 by the kit session (Mac, /Users/claude/pcrec), before a likely compaction. The kit runs on the Mac; timing verdicts are on the Linux dev box, in windows main places.

## Who you are
The kit manager (`/pcrec-memfn-manager`).
- **Ledger branch:** lane/memfn-r64 (worktrees/memfn-r64). It holds the journal, responses, wake and the kit's filed reviews; push it after each commit.
- **Main:** session pcrec-main at `bridge:session_01EedbhbAh33FcqxLKuEZtEg`. Reply to every message in one line.
- **Heartbeat:** cron 46178422 (`17,47`). The waits list is worktrees/.mgr/waiting_on.kit.
- **On the Mac:** strict with `CC=gcc-16` (plain clang stops on gcc's `noipa`); the suite lock is the FILE worktrees/.mac-suite.lock. Never `cd X && ...` (a hook blocks it); use `(cd X && ...)` or `git -C`. Never pkill -f or pgrep -f. Run `make -s test-plan-lint` before EVERY ledger commit: a plan.md line cite (PL14) has twice turned the PR check red.

## STATE
- **R-62:** landed on main 12-29 (PR #13 merged).
- **R-66:** withdrawn (D246).
- **R-64 U1:** on main.
- **R-64 U2** (the walk function in the DEFAULT output): REJECTED by timing (u2time HOLD; the u2cause hypotheses PARTIAL or REFUTED). lane/memfn-r64u2p's predecessor lane/memfn-r64u2 is kept as reference only.
- **Owner D240 addendum 1:** the walk is a named MACRO by default, and the function exists only under a vector level. **Addendum 2** (main, walk-macro-cap-edge = (a)): a default form that adds text may move a pattern near the size cap onto rung 4b; the spec says so; the cap's accounting is unchanged.
- **R-64 U2' (the macro default): LANDED on main 12-29** (merge 43146529c, in c18bf8e29; PR #14).
  - Design walk_vector.md rev 4.1 (r414). Code review r415. Every fix is in.
  - Censuses PASS 8/8 cells; no default timing.
  - Main did F16, the search_kit clause and S3912. The cloud full suite runs on c18bf8e29, and main reports any red that is the kit's.
- **R-64 U3 (the vector rows): STARTING.** Lane r64u3 runs in worktrees/r64u3, branch lane/memfn-r64u3, cut from c18bf8e29.
  - Scope: walk_vector.md rev 4.1 §6's U3 row and §3.4.4. It covers the level rows, mask writers, kernel columns, level denies, stamps, the fit test, and §0.5 (b)'s brackets and redefinition. It also covers the abi ritual (new MEMFN_FORMS values) and the spec hunks (limits §8.3¶1, match_api §6.3.10¶8 and ¶15, tuning §2.43¶4).
  - The narrow C18 amendment (main ACCEPTED it, option P): exactly `#undef NAME` + `#define NAME(params) C = <stem>wv(..)` for the site's own NAME, with the detector `^\s*#` and `#include` only for an admitted level's header. Legs (b), (c) and (d) as rev 4.1 words them. Sabotage rows S5892-S5898 are main's ids; S5666 comes back.
  - The TIMING: U3 is timed against TODAY'S inline loop (D210; the function's cost lies inside the verdict). The rule is FROZEN before any data. Main places the job after 01:00 on a night of its own order.
  - Box note: nothing computes on the dev box 00:55-02:00 on 12-30.
- **OWED:**
  - the IDENT_MEMFN class commit for span-loop, span-vector and span-vector-q16 (held by the S5845 population check);
  - pruning delivered worktrees with scripts/wtprune (r62build, r64u2, r64rev4, r64u2p, memfn-r62 and others);
  - the r414/r415 process lessons, proposed to main for the critic skill (count REAL artifacts an exemption reaches; keep arm basenames equal; grep a claim's stem).

## Lessons (12-29)
- A lane in a long foreground poll does not answer pings: read its artifacts (log mtimes, commits) before declaring it dead.
- Merging main can bring main's own stale pins: ask main before triaging a post-merge red.
- Two lanes never share a worktree: wait for the hand-back.
- A census rule anchored to an OLD bundle goes vacuous when main moves the text: re-take the reference at today's tree (U2NOW).
