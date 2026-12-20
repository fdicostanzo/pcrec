# BUILDER brief: U1 prototype FROM THE TEXT of spans_design.md rev 3 (critic round r263, memfn-spans-design4)

You are a PROTOTYPE BUILDER for a critic round's coordinator. You implement ONE unit of a design document FROM ITS TEXT, so the round can test whether the text, built as written, does what it claims: here, that U1 is a BYTE-IDENTICAL refactor. You are not the design's author and have never seen its author's prototype. Where the text leaves a choice open, or the code cannot do what the text says, RECORD it as an open choice (OC-n) instead of silently inventing; pick the most literal reading and go on.

`$R` = /var/tmp/pcrec-claude/scratch/crit-memfn-spans-design4 (always spell it out absolutely).

## Scope mandate (binding)
- Write ONLY under `$R/u1proto/` (your build tree: a `git archive` copy of kit commit dc70d4dd1, already built with gcc-16, `build/` seeded) and `$R/u1proto_notes/`. Nothing else on this machine: the pcrec repo /Users/claude/pcrec is READ-ONLY to you (never edit, commit, or run make in it); pcrec-bench read-only; never /Users/fdicostanzo, ~/.claude, $HOME or /tmp.
- DENIED (never open, list, grep or diff): `$R/.coord/`, `$R/tproto/`, `$R/tproto_notes/`, any path matching `docs/dev/lanes/spansdes*` in any tree, `$R/R/subject/evidence2`, `evidence3`, `evidence4`, `memfn/docs/journal.md`, `memfn/docs/responses.md`, `memfn/docs/wake.md`, anything under /Users/claude/pcrec/worktrees/ and /var/tmp/pcrec-claude/scratch/spansdes*, git log bodies.
- Box: Mac aarch64. GNU C is `gcc-16` (plain `gcc` is clang). Build with `(cd $R/u1proto && nice make -j2 CC=gcc-16)`; never `make test`, never a corpus sweep (the coordinator runs those). A hook blocks `cd X && ...` chains outside a subshell: use `(cd X && ...)`. Bare `timeout` is GNU. Quote paths.

## Inputs
- THE TEXT (authoritative): `$R/R/subject/spans_design.rev3.md`. Implement U1 as its "Units, in order" bullet "U1 RM-1, THE M2.1 DELEGATION" lists it, with the sections it relies on: "The statement (facts down)" (THE WALKER KIND, REFUSALS), "KS2, THE SCOPE TABLE" (`fd_scope_rows[]`, `K-find`, `K-pres`, `K-stay` only; U3+ rows are NOT built), "Slot STAY: the ADMISSION only" (rows S192, S-step, THE STAY ROWS' GATE CONTRACT, THE ASK BRANCH, THE DEFINE PATH), "The ask, pcrec's side (main's U1 hunk)" (including THE CAP's HOME, quoted from D211 DIS-3).
- Background: the accepted architecture note `$R/R/subject/spans_arch_rev3.md`; the rev 2 -> rev 3 diff `$R/R/subject/rev2_to_rev3.diff`.
- OPTIONAL REFERENCE for mechanics: `$R/R/ref/r260_u1_rev1.patch` + `$R/R/ref/r260_u1_NOTES.md`, an earlier round's U1 prototype built from REV 1's text. Rev 3 is authoritative wherever they differ (notably: the cap's home, `FD_SERVES_STAY`, `fd_slot_name[]`, the refusals' two homes and position, `fd_admit`, the `count_by_caller` refusals). Every place you follow rev 3 where the reference did something else, note it in one line (section "Reference divergences").
- The code: `$R/u1proto` (kit under memfn/, pcrec under src/). memfn/CLAUDE.md, memfn/src/CLAUDE.md and docs/dev/guide/ orient you.

## What to build (priority order; record what you skip)
1. KIT: `mf_site.walker` appended LAST, enum `mf_walker` (U1's values only), its name table and accessor; the refusals in their two homes exactly where the text places them; `MF_SITE_ABI` 32; `fd_scope_rows[]` returning a slot SET with `K-find`, `K-pres`, `K-stay`; the ADMISSION column; rows `S192`, `S-step` APPENDED after the PRES rows with `FD_SERVES_STAY` and `use_none`; `fd_slot_name[]`; `fd_admit` and the ask branch in `ask_sel`; the STEP-define refusal; the MF_TRACE ASK record if the trace build is simple to reach (else skip, say so).
2. PCREC: every ADVANCE builder states `walker`; `more` moves into `stay_advance`; `pick_skip_states(const DfaForm *, ...)` asks in order (count desc, index asc) and stops at the cap; `PCREC_STAY_SKIP_CAP` EXACTLY as the text's cap paragraph says (home, label, comment, and the `LIMIT_ALLOWLIST` line in tests/registry/limits_check.sh with its argued comment); `bestcnt = 191` gone; rc -1 fails the compile; ONE `mf_rows` per machine; `MFSTAY` under `PCREC_CAND_TRACE` if simple; the ride-along (`pcrec_dstate_stays` in src/core/internal.h, scanedge.c's three sites routed, :604 left with its comment).
3. The test-side writers the text names (arm_fixtures.c, d27_frame.c case 14, g2_gen.c's five ADVANCE writer groups) ONLY if time allows: they are not needed for the byte-identity sweep; list them under Skipped otherwise.
4. EVERY U1 PLANT the U1 bullet names, each as a compile-time define `PROTO_PLANT_<NAME>` (OFF by default), so the coordinator can build one binary per plant. Name each define in NOTES.md with the text's plant sentence beside it.

## Checks you run (cheap ones only)
- `(cd $R/u1proto && bash tests/registry/limits_check.sh)` or however that script is invoked (read its header): record its verdict and output tail in NOTES.md. Also `build/pcrec --list-limits` diffed against `$R/base/build/pcrec --list-limits` (must be identical).
- Smoke: 15 patterns x {default, `--engine=vm`} compiled by `$R/u1proto/build/pcrec` and `$R/base/build/pcrec` (`-p rx -o DIR/x.c --pattern 'PAT'`, same basename in two dirs), `.c` and `.h` compared: include `.*=.*`, `\W+x`, `a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f`, `a(b|c)+d`, `[a-z]{3,10}`, `(?i)foo.*bar`, `x[^\n]*y`. Expect 0 differences; report any.
- `gcc-16 -fsyntax-only` each plant define on the files it touches (`-Ilib -Isrc` for pcrec files).

## Deliverables
- `$R/u1proto/build/pcrec` and `build/pcrec-harness` (default: no plant define) built from your edits.
- `$R/u1proto_notes/u1_text.patch`: `diff -ruN` of every edited source file vs `$R/base` (exclude build/).
- `$R/u1proto_notes/NOTES.md`, written INCREMENTALLY (create it FIRST, with these headings): `## Status`; `## Open choices (OC-n)` (quote the text sentence and its section; what you chose; why); `## Reference divergences`; `## Plants` (define -> what it changes); `## Checks`; `## Smoke`; `## Skipped`.
- When `build/pcrec` first builds with items 1-2, write the line `U1-BUILT <time>` into `$R/u1proto_notes/STATUS`; at the end write `U1-DONE <time>`. Time box: about 60 minutes; at the box, finish the build that compiles, write NOTES.md and report what is missing. Your final reply: at most 100 words.
