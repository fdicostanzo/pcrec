# subdirrule report

## Summary
D205 [DOCS-SUBDIR] written (docs/dev/decisions.md), the one-line rule added to docs/CLAUDE.md, docs/design/CLAUDE.md (a `studies/` bullet moved to NOTES.md for room), docs/dev/CLAUDE.md and lanes/BOILERPLATE.md, and a pre-commit check built and self-tested. `check_claudemd_size.sh --all` passes (488 files); `entry --lint-scripts` passes. scripts/CLAUDE.md (4095/4096) and scripts/tests/CLAUDE.md (12287/12288) have no room, so the new script and test are indexed in scripts/INDEX.md only.

## Rule text
A new doc under docs/design/ or docs/dev/ goes into its family subdirectory. Exceptions: docs/spec/, docs/measurements/, the docs/dev trackers and hand-off files (list in scripts/docs_subdir_allow.txt, found by grepping scripts, .claude and Makefile for docs/dev/ paths, one reason per entry), CLAUDE.md/NOTES.md, and a family of one. docs/guide/ joins when its top-level count passes ~15 (12 today). Owner words recorded verbatim in D205.

## Check
scripts/check_docs_subdir.sh --staged, called from scripts/hooks/pre-commit (step 4, only when the staged set has a top-level docs/design|dev path; the stop rule did not fire). Reads `git diff --cached --name-status -M --diff-filter=ACR`: judges A, C and R whose old path was not in the same top-level dir; additions only, so existing files are grandfathered. Admits a path in the allowlist file or named in env PCREC_FAMILY_OF_ONE. Escape chosen as an env var: pre-commit runs before the commit message exists (a trailer needs a second hook), and --no-verify would also skip the spec and size checks. The refusal names D205, lists existing family dirs and the escape. Hook is opt-in via `make hooks` (D2); never installed here.

## Plants
scripts/tests/docs_subdir.test, 24 checks, scratch repo under the temp root running the hook directly. Refused: add docs/design/x.md, add docs/dev/memo.md, rename into the top level, escape naming only one of two new files, control with an EMPTY allowlist adding owner.md. Accepted: docs/design/fam/x.md, allowlisted owner.md and NOTES.md, rename within the top level, family-of-one escape, modifying an existing top-level file, docs/spec/new.md. Red-before/green-after: a mutant copy of the check with refusal neutered is run through the same plants and the refusal rows must flip (they do); during development the first runs were red (unbound-variable bug in the escape reader, caught by the plants) and then green. Allowlist hygiene row: every entry has a reason.

## STATE AT HANDOFF
Last ruling applied: none (rulings file empty). Branch lane/subdirrule committed; no make test needed (no make target or src touched). Not done: scripts/CLAUDE.md and scripts/tests/CLAUDE.md lines (at their size caps; move text to NOTES.md in a follow-up if wanted). Allowlist covers only files existing today; a tool newly writing a top-level file needs an entry.
