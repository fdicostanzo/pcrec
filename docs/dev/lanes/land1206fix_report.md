# land1206fix report: r178b closure fixes (branch lane/land1206fix, cut from lane/land1206 c57bf3ff1)

## Summary
All FIX-NOW rulings of r178b (manager rulings 2 and 3) applied; no src/, cli/, lib/ or memfn/src/ edit. Premise reproduced before any fix
(old scanner + old section 8: mutants argstop_semi and tpl_first_word SURVIVE; the helper forced TMPDIR to the root over a caller scratch dir).
After the fixes both mutant sets kill every non-equivalent mutant and the simd_floor leak is gone. Sabotage ids S4370-S4379: none used.

## Fixes by finding id
- SCAN-1: tests/lib/pcrec_tmproot.py keeps a caller TMPDIR that is already under the root (realpath), replaces an unset or outside one (incl. `..` escape). New drill in run_gen_timeout_tests.sh section 8 (6 caller shapes). tests/lib/CLAUDE.md updated.
- CHECK-1 residue: landing_census.py, arch_blind_check.py, form_checks.py import the helper. Scanner: any `dir=` whose value (cut at its comma / closing paren) mentions TMPDIR, None or gettempdir is a site; plants for `a or environ.get("TMPDIR")`, `get("TMPDIR","/tmp")`, `get("TMPDIR",None)`, `(None)`, `environ["TMPDIR"]`, `a if a else None`, `getenv("TMPDIR", gettempdir())`, nested inside os.path.join; passing plants `dir=base, prefix=None`, `dir=base) or None`.
- SCAN-2: tmp_value treats any `${TMPDIR<op>...}` as TMPDIR-built and recurses into `${VAR<op>DEFAULT}` defaults (also as -p values); plants `${TMPDIR%/}`, `${TMPDIR:=/tmp}`, `${R:-${TMPDIR:-/tmp}}`, `${R:=${TMPDIR:-/tmp}}`, `${R:-${S:-/tmp/y}}`. Live instance tests/spec_mod0/run_spec_mod0.sh now sources scripts/tmpdir.sh (census 2235 files, 428 sites mentions, allowlist empty).
- SCAN-3: attached `-pVALUE` / `-dpVALUE` read like `-p VALUE`; passing plants `-p"$root"`, `-p/var/tmp/x`, `-dp"${ROOT:-/var/x}"`, `-p "${R%/}"`; catching plants `-p"$TMPDIR"`, `-dp/tmp/x`.
- CHECK-4: two plants `d=$(mktemp -d >"$f"; cp -p "$r" y)` and `d=$(mktemp "${TMPDIR:-/tmp}/x.XXXXXX" 2> "$e")`.
- WDSLOW-1: watchdog.test sig_case failure branch kills the watchdog pid alone (`kill -KILL`) and the marker child via find_marker + safekill; verified with a watchdog mutant (child-kill removed): clean `FAIL` lines, `20/22 passed` summary, no stray sleep.
- WDSLOW-2: cloud_slow.test cases: clamp half (GH_TO 3 / BUDGET 4.5: 3 gh calls, 3.5-5.6 s), floor half (GH_TO 2 / BUDGET 4.3: shim call log must hold 3 calls, shim now logs every call to $D/calls), default budget (6 hanging views, 16-22 s, under gestalt's 25 s).
- WDSLOW-3: 8 declared runs, 6th slow and found, 7th/8th slow silent (kills MAXRUNS 5, 7, 9).
- WDSLOW-4: scripts/cloud_slow: measured >= step limit -> half the step limit, shown `(limit Lm)`. Drill cases for measured > limit (kind `over`) and measured == limit (kind `eq`, kills a `>` guard). [CLOUD-SLOW] row in docs/dev/plan_completed.md, scripts/gestalt comment and scripts/INDEX.md cite r178b ruling 3 (row also records ruling 4's heartbeat-margin limit).

## Mutation gates
- Scanner: mutate2.py (critic's, run against the worktree scanner and the worktree's own section 8 extracted into scratch): 98 mutants, 94 killed, 4 survivors, all equivalent: first_hit_only_sh (only the first site per file decides the hit, later sites are filtered by the same rooting), root_le (`<=`: a site and the rooting line cannot start at the same column), resolve_dot (`os.path.join(dir, "./x")` == `join(dir, "x")`), p_any (after the new attached branch every `-..p<char>` word is already handled, the unanchored test adds nothing). Plus 6 hand mutants of the new code (recursion, TMPDIR brace, close-paren, bracket depth, default ops x2): all killed; a 7th (nested brace cut) was equivalent, so the loop was deleted instead.
- cloud_slow: 20 mutants (the critic's 14 re-applied to the new file, plus guard_off, guard_gt, maxruns5/7, bud_noclampfloor, threshold mutants cap_limit, half_to_third, mid_only, twox, twox_only, twox_only_nomw): 20/20 killed. nobudget, nobudget2, budget30, maxruns9 (the r178b survivors) now killed.
- Premise: old scanner survivors argstop_semi (later command's `-p` after `;`) and tpl_first_word (word after the template) confirmed non-equivalent against the old drill, killed by the new plants.

## Validation
- `make strict`: clean. `make -s test-plan-lint`: 2/2. `make test-gentimeout`: 25 checks, 0 failed (census 2235 files, 428 mentions, drill + new pcrec_tmproot floor check).
- scripts/tests/watchdog.test: 21/21. scripts/tests/cloud_slow.test: 30/30.
- `make test-memfn-simdfloor` (tests/memfn/run_simd_floor.sh): 24628 passed, 0 failed; no `simdfloor.`/`o0ctl.` dir left in the root (leak gone). Before the fix the helper forced TMPDIR over run_simd_floor.sh's `TMPDIR="$WORK"` (reproduced with the old helper: dir landed in the root).
- No full make test (manager queues it).

## STATE AT HANDOFF
OWED: none
Rulings file: no R-n entries applied (none present). Work committed on lane/land1206fix; owed runs: none. Not done by design (outside rulings): r178b DOC/NOTED items (docstring "mutation-tested" wording, "sites" = mentions wording, GF-9 residue files).
