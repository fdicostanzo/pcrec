# r397 memfn-r62-code: coordinator process record

## Freeze (2026-12-27 09:59)
- SUBJECT lane/memfn-r62 = a378f77ce (rev-parsed; matches the handed tip). BASE = 5128e5c23 (= origin/main at freeze; the lane merged it at 152a93640). Local main is feb75f7a4 (BEHIND origin/main by the libmem/r398/r399 commits; not used).
- Rulings frozen at 5128e5c23: D238 (decisions.md:10883), R-62 + VERDICT (memfn/docs/requests.md:1259ff), r387 (docs/dev/reviews/2026-12-26-r387-loopmend-design.md). Lane rulings R4/R5 quoted by the launcher (their file denied).
- Design walk_table.md unchanged by the subject (still says floor 4; the VERDICT moved it to 6).

## Setup
- 09:50 round dir created; review worktree added detached at a378f77ce; denied lane files git-rm'd from it. BASE = git archive 5128e5c23, built clean.
- 09:51 both built (gcc-16, -j4), ~1 min.
- 09:54 11 plant trees (S5750-S5759 + S9901 negwalk) built, all edits ok. Kit written and checked (findall vs libpcre2 ctypes oracle agree).
- 09:54 jobs.sh took worktrees/.mac-suite.lock (was free). Movers sweep: 293 c-default movers, 0 c-vm, 0 composition (matches the lane's 293).
- 09:56 mech (11 rows) started under the lock.
- Pre-existing CLI behaviour noticed while writing the deny wrapper: a second --memfn= REPLACES the first (last wins); not R-62's; the kit's deny wrapper merges.

## Agents
| agent | model | launched | lanecheck DONE | file | notes |
|---|---|---|---|---|---|
| emit | opus | 09:59 | 10:10 (~11 min) | complete, 0 findings | ~620 compiles, 170 configs, both guards; strong held list |
| checks | opus | 09:59 | 10:29 (~30 min) | complete, CHECKS-1..5, PENDING on S9901 FAIL text | asked the coordinator "about 10:20" for per-row g2win FAILs via a file (checks/s9901_fails.txt); that message never reached me (nested delivery). mech deleted per-row logs (no KEEP), so its question was unanswerable from jobs/ |
| contract | opus | 09:59 | 10:05 (~7 min) | complete, CONTRACT-1..2 | ~370 compiles (over the ~300 budget, for the 170-row basis check: worth it) |
| struct | sonnet | 09:59 | 10:02 (~4 min) | complete, STRUCT-1..8 | structural read only |
- All four agent final replies were "ended without delivering a report" (expected for nested agents); the files were the delivery.
- 10:3x coordinator: verified CONTRACT-1/2, STRUCT-1/2/3/4 inline; S9901 answer check (80 random cases vs libpcre2, 0 bad) refutes STRUCT-5's "missed find" premise; mech2 (KEEP=1) queued for the per-row FAIL text + coordinator plants S9902-S9905 (CHECKS-3, CHECKS-4 a-c); run_rows.sh with the R7w/B-walk-table line deleted (CHECKS-1).
- 10:50 mech2 done (KEEP=1): every row caught by its named check; S9901 neg_walk 37 (ruling 2 holds); S9902-S9905 caught.
- 11:14 jobs chain done: G2 BASE/SUBJECT failure lists identical; cloud population rc=0; lock released.
- 11:15 freeze drift re-diffed: lane +1 report-only commit (25addf0c3); main +D242/R-66, both consistent with rulings (1)/(4). Draft complete ~11:20 (about 1.5 h after freeze).
- No verifier agent: every CONFIRMED finding was a quote/grep claim or a one-call repro; the coordinator verified inline and settled the plant claims with mech2.

## Per lens
| lens | raised | verified | severity | overlaps |
|---|---|---|---|---|
| emit | 0 | - | - | its held list covers ruling (1) answers |
| checks | 5 | 1 confirmed by run, 1 by reading, 1 refuted, 1 caught-by-nets, 1 answered | maintenance/doc | CHECKS-5 and STRUCT-5 meet at ruling (2) |
| contract | 2 | 2 | doc | none |
| struct | 8 | 6 hold, 2 refuted | maintenance/design/doc | STRUCT-5 vs CHECKS-5 |

## Process observations
- The first mech run cost the round its central evidence: no KEEP, and on the Mac every g2win row is ANOMALY (red clean tree), so "which check fired" was lost; the checks critic waited 10 min and handed back PENDING. A KEEP=1 run from the start would have answered it before the critic ended.
- The checks critic's request to the coordinator (a file it asked me to write, ~10:20) never reached me: nested SendMessage is lost both ways. A REQUEST-file protocol polled by the coordinator would close that.
- Critic runtimes: struct 4 min, contract 7, emit 11, checks 30. The opus emit lens found nothing in 620 compiles: on a 3-line-per-mover change with a deny sweep, a sonnet emit lens plus the coordinator's sweeps would likely have sufficed.
- Struct (sonnet) produced two refuted claims (STRUCT-3, STRUCT-5) that a single kit.sh probe would have killed; its brief said "structural read only" in effect. Briefs for a sonnet structure lens could require one probe per answer-risk claim.

## Proposed changes
- skill §3.2 (Mac facts): "Run the coordinator's mech with KEEP=1 and post each row's FAIL lines beyond the clean tree's into STATUS (the Mac's red clean g2win arm makes every row ANOMALY)." (obs. 1)
- COMMON template: "A request to the coordinator goes in `<lens>/REQUEST` (one line); never wait on a reply." Coordinator monitors `*/REQUEST`. (obs. 2)
- COMMON template, any lens: "A claim of answer risk (a missed find, a wrong read) carries a kit probe or is SUSPECTED." (obs. 4)

## Framework notes
- The coordinator pattern worked as intended where the coordinator owned the heavy jobs: plants for a critic's PROPOSED rows (S9902-S9905) turned four suspicions into verdicts in one batch, which no read-only critic could do. Where it failed was the channel back from critic to coordinator: findings travel as files, requests must too.
