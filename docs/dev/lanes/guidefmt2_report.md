# guidefmt2 report (r225a fixes on lane/guidefmt)

Commits: b527913a5 (a)(b), 82c49654b (c).

- (a) tests/CLAUDE.md and tests/lookaround/CLAUDE.md "editing here" lines name the binding rules.
- (b) check_claudemd_size.sh: subdirectories must be named; whole-token name match; is_converted indent and stale comment fixed; 5 new self-test cases (27 checks pass).
- (c) 25 files, comment citations src/{core,gen,opt,parse}/CLAUDE.md and tests/memfn/CLAUDE.md repointed to NOTES.md (also the S522 plant's allowlist row, which the earlier data fix had left stale). Left alone: src/dump/axes_dump.c:374 (a string literal in dump output), SAB_DOC_FIGURE strings (S216, S64, S65), src/enc/CLAUDE.md prose, studies/ data, docs.
- Gates: check_claudemd_size --all, test-claudemd-size, test-plan-lint, strict, test-codegen green. test-doc-lint RED on the branch only because it is behind main (census regen 93638daa2 absent); merge main first.
- OWED: 200-guidefmt2-test queued (not before 2026-12-12T06:30, behind 300-classjump-dirtime); 200-guidefmt-test cancelled.
