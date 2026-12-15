# lint.md — critic check-adequacy, summary_lint (r236 lens 2)
Plants: /var/tmp/pcrec-pcrec/scratch/crit-sumtier/lint/plants.sh, plants2.sh (clone of lane/sumtier at 9db1db1d3).

## Findings

LINT-1 CONFIRMED (low-med, effort S) — verified sha that is a commit but NOT an ancestor of HEAD passes with no RED; it produces spurious drift.
Plant H: orphan-branch commit sha as `verified:`. Observed rc=0, "WARNING drift ... memfn/docs/requests.md, ..." (five unrelated paths, from `sha..HEAD` over unrelated history). Check only `cat-file -e`. Fix: `git merge-base --is-ancestor sha HEAD` as a RED.

LINT-2 CONFIRMED (low, effort S) — the `verified:` date is never checked against the sha (commit date) or against today. Plant K: date 2027-01-01 with a valid sha: rc=0, no output. Date is decorative, so a hand-typed wrong date is invisible.

LINT-3 CONFIRMED (low, effort S) — a summary citing nothing passes green. Plant F: prose-only summary with valid header and INDEX line: rc=0, "checks passed 157". It can never drift, so it is unfreshable by construction. Suggest RED or a warning for zero resolved references.

LINT-4 CONFIRMED (low, effort S) — false RED inside code spans and fenced blocks: references are scanned on every line verbatim. Plant E: an example `[NOSUCHTAG]`, `D99999`, and a fenced `[FENCEDTAG] docs/nope/x.md` gave 4 REDs. A summary cannot quote a hypothetical tag or a path pattern. Either document (CLAUDE.md in docs/summary) or skip fences/code spans.

LINT-5 CONFIRMED (low, noise) — whitespace-only change to an anchor drifts. Plant J: double space inside D206 addendum text: drift on both citing summaries. Comparison is raw text; normalizing whitespace (`" ".join(split())`) per line would remove false drift from reflows. Arguably correct for a strict reader; the owner should say.

LINT-6 CONFIRMED (low, noise/precision) — D addenda are not separate anchors: any change to any D206 addendum drifts every summary citing any D206 form. Plant C: edited addendum 1 only; captures_tdfa.md (cites `D206 add. 4` only) and checkers_lookaround.md (D206, add. 3) both drifted, and the reported key "D206 add. 4" names a change that was not in add. 4. Header documents "whole entry" as intended; but the cheap fix (scope `add. N` refs to the addendum bullet `**D206 addendum N`) is available, since addenda are bullets in the owner TSV.

LINT-7 SUSPECTED (low, effort S) — d_addendum_exists accepts the owners TSV OR the heading regex; the TSV is a generated derived file (doc_census --emit) and can lag decisions.md, so a deleted addendum still resolves until the TSV is regenerated. Not planted (needs a stale TSV); the CLAUDE.md rule forces TSV regeneration in the same commit, so risk is small. Also the bullet form `- **D206 addendum 2` is not matched by the heading regex, so only the TSV vouches for bullet addenda — a second source nobody counts.

## Wiring (sub-part 2)
Red reaches make: Makefile `test-doc-lint` runs `bash tests/doc_lint/run_doc_lint.sh`; section 7 captures rc and also requires the trailer regex (`checks passed [1-9][0-9]*, failed 0`, non-empty population) and for selftest `N cases, 0 failed`; any miss increments `fail`; script ends `[ "$fail" -eq 0 ]`. Real-tree run exits 1 on RED (plant C2, D2, E, G, I all rc=1). Drift stays rc=0 (C, D, H, J, L rc=0). `--drift` mode always rc=0 even with RED, by design, and gestalt turns a RED/nonzero/missing trailer into a visible row (`unavailable`/`red`); runtime 0.2 s vs 2 s gestalt timeout. CI uses fetch-depth 0, so is_commit/rev..HEAD work there (a shallow clone would RED every summary; not an issue today). One residual: the doc-lint step is in `make test`, so real-docs RED also breaks CI on any push that moves a cited anchor to nothing — intended.

## PROBED-AND-HELD
- Plan tag only inside another row's text (plant A: [ZZTAGA] in a row body): RED, caught (resolves by row id only).
- Plan tag existing only in plan_completed.md (plant B, [M0.1]): resolves, green. Intended (completed rows are real); not a defect.
- `D206 add. 9` nonexistent addendum: RED (C2). Addendum text change with main text unchanged: drift caught (C), whole entry compared.
- Spec heading renamed, number kept (D): drift caught, rc=0. Heading renumbered so §2.57 vanishes (D2): RED.
- Nonexistent sha (G): RED. Malformed FRESH date 2026-13-45, missing time, (I): RED each; `* ` bullets and indented bullets are ignored silently (not a defect, outside the format).
- FRESH age boundary: 21 days no warning, 22 days warns (L), exact.
- Drift of working-tree (uncommitted) anchor change: compared against tree.read(None), so covered by design.

CRITIC COMPLETE
