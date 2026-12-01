# vlbd27 report: D27 blinded cells for lookbehind stage 2 (backreferences in lookbehinds)

Author: sonnet lane vlbd27, working in the cell only. Source of the promise: `docs/design/vlb_d27_extract.md`
(rev 5.4 cut). Nothing below was derived from `src/`, `tests/` or git history (none were opened).

## Deliverables (all under the cell)
- `tests/lookaround/d27/vlb2_match.rxt`: 169 blocks, 535 cases (m/n/ms/ns, `gp` group lines on 38 blocks).
- `tests/lookaround/d27/vlb2_refuse.rxt`: 107 `perr` blocks, each tagged `shape=` and `offset=`.
- `tests/lookaround/d27/vlb2_oracle.tsv`: one row per case (pattern, subject, expected, oracle, today observed, holds-today Y/N).
  Also 8 `--count-groups` rows (TSV only: the .rxt format has no directive for it).
- `tests/lookaround/d27/vlb2_gen.py`: the generator. `python3 vlb2_gen.py [PATH/build/pcrec]` rewrites all three files and
  refreshes the "today" column against any build, so the manager can re-run it after stage 2 lands. It needs the system
  libpcre2-8 (ctypes) and gcc. By block count that is 276 cells (535 + 107 + 8 = 650 individual checks).

## PROMISES (my reading of the extract, each with its cell group)
1. P1 A reference inside a lookbehind counts its group's length at both ends (min and max); fixed group = fixed length.
   Positions: before the lookbehind, inside it after its group, inside it before its group (unset), forward, chained in either
   order, through a call, through a DEFINE (`P1-position`, `P1-chain`, `P1-call`).
2. P2 Sums add against the 255 cap and the 65535 ceiling; boundary accepts at 255 / 254 (127x2) / 65535 / 60000 / 400 / 128
   (the 64..128 doubling chain), refusals just past them (`P2-sum-boundary`, `R-cap-ceiling`).
3. P3 An unset group fails the reference (`P3-unset`, plus the forward and optional-group cells).
4. P4 Matching: farthest start first, caseless compares caselessly, every reference spelling, every polarity (`?<=`, `?<!`, `?<*`,
   alpha spellings), start offsets, nested lookbehinds (`P4-*`).
5. P5 A DEFINE body contributes nothing; `{0}` counts 0 characters but its body still counts for boundedness; a reference or call
   written directly in a lookahead is not followed (`P5-define-zero`, `P5-lookahead-call-not-followed`).
6. P6 Stage-1 baselines keep holding (`P6-baseline-stage1`).
7. P7 The stated divergences are pcrec's answer: zero-width unbounded repeat counts 0 (5.1), the ceiling is applied to the length
   with `{0}` counting 0 (5.2), D142 UTF start-position (5.3), stage-1 call to different fixed lengths (5.4), DEFINE-nested
   lookbehind refused (5.5) (`P7-divergence`, `R-first-fault-offset`).
8. P8 UTF: lengths in characters, 1 to 4 byte captures, caseless Kelvin/long-s folding (`P8-utf`).
9. P9 No complexity limit: `D(k)` and `S(k)` compile and match at k = 3, 20, 100, 2000, 2001 (D also 5000) (`P9-chain`).
10. Refusals, each with SHAPE and OFFSET: unbounded (`R-unbounded`), contains-the-lookbehind (`R-contains`), by-name duplicated
    name (`R-dupname`), reference in a `(?|` pattern (`R-branchreset-latent`, refused today for a different reason), cap and
    ceiling, never "unbounded" for a finite length (`R-cap-ceiling`), variable or consuming callout, shape 5 (`R-var-callout`),
    the first fault in written order including nested/DEFINE/cycle rules (`R-first-fault-offset`), a reference to a missing group
    is the reference error, not a lookbehind refusal.
11. `--count-groups` refuses with the same diagnostic as a compile (`P-countgroups`).

## CELLS
Blocks / cases per promise group (match groups, then refusals):
P1-position 15/55, P1-chain 16/52, P1-call 11/33, P2-sum-boundary 11/32, P3-unset 4/12, P4-spelling 12/44, P4-polarity 18/55,
P4-startpos 3/9, P4-caseless 6/21, P5-define-zero 18/49, P5-lookahead-call-not-followed 17/53, P6-baseline-stage1 5/14,
P7-divergence 8/19, P8-utf 15/50, P9-chain 10/37; R-unbounded 32, R-contains 16, R-dupname 9, R-branchreset-latent 7 (latent),
R-cap-ceiling 12, R-var-callout 6, R-first-fault-offset 25; P-countgroups 8 (TSV).

Oracle split (TSV rows, 650): libpcre2 10.46 answers 503 match cases and 99 refusals (compile error code and offset; it is the
extract's own version); python3 `re` independently agreed on 97 of the match cases it could compile (0 disagreements; it cannot
express a backreference in a lookbehind, so it only covers the stage-1 style cells; the marker `# pcre2-only` is on every other
block, as the format asks); HAND derivation on 32 cases (see below); extract-only on 8 refusals libpcre2 accepts (6 variable/
callout cells, 2 DEFINE-nested lookbehinds); 8 `--count-groups` rows are extract-only too.
No pcre2test and no pcre2 python binding in the cell; libpcre2 was reached by ctypes against the system `libpcre2-8.so.0`
(version 10.46, checked).

Hand-derived cases (marked `oracle none ...` in the .rxt and `hand` in the TSV): `(?<=(?:)*a)x`, the three zero-width
divergence cells (5.1), the three `{0}`-ceiling cells (5.2), the D142 UTF cell (5.3), `D(2001)`, `D(5000)`, `S(2001)`.
Everything else is libpcre2's answer. Every extract-stated span and lb (`PCRE2_INFO_MAXLOOKBEHIND`) I could reproduce was
reproduced: every lb number the extract states (and I set per cell) equals libpcre2's; every `@n` in the extract equals libpcre2's offset;
`D(2000)` is 21787 bytes and accepted, `D(2001)` 21799 bytes and refused @21788 (err 135), `S(2000)` 12900 bytes, `S(2001)`
refused @12896 (all as the extract says).

Today's build (`build/pcrec`, main `98144b86b`), from the TSV:
- 83 of the 535 match cases hold today; they are the compile-today cells (RUN marks, stage-1 baselines, the `{0}`/DEFINE cells).
  Of the 83 cases that compile today none answers wrongly. 428 are refused with the old shape-5 "containing a backreference"
  sentence, 24 with "unbounded" (the `(?<=(?:a+){0}...` family and similar, correct as stage-1 for unrelated cells).
- 107 refusal cells: 16 hold today (shape keyword and offset both match); 7 latent `(?|` cells are refused for the module reason;
  84 do not hold, in three classes: (a) ACCEPTED today where the promise refuses (12: the `{0}` unbounded family, the
  call-twin `(a(?1){0})(?<=(?1))x`, the `{0}` contains/dupname cells, the doubled nested lookahead cell); (b) refused with a
  sentence that is not the promised shape (every contains/dupname/var/cap cell, which today say the shape-5 or unbounded
  sentence); (c) refused with the right shape but another lookbehind's offset: today reads an inner lookbehind first
  (`(?<=b+(?<=c+))x` today @6, promised @0; `(a)(?<=b+(?<=\1+))x` today @9, promised @3; `(?<=\1b+)(c(?<=\1))x` @0 vs @11).
  A rerun of vlb2_gen.py after stage 2 lists exactly which of these still fail.
- All 8 `--count-groups` rows fail today (the stage-1 sentence); the 2 accepting rows need stage 2.

## FINDINGS (ambiguities, contradictions and limits of the extract and of the format)
1. **The `.rxt` `perr` cannot pin shape or offset** (rxt_format.md 1.5 para 6: only "pcrec exits 1"). The promised offsets and
   shapes are in `tag shape=..., offset=...` lines and in the TSV, and are checked only by `vlb2_gen.py`. If the manager wants them
   enforced by `make test`, a harness check against the tags, or a `perr` directive that carries them, is needed. Tag keys
   `shape` and `offset` are not declared in any `vocabulary` line (allowed: undeclared keys are not checked).
2. **5.3 D142 wording is ambiguous about whose answer is `[3-4)`.** Quote: "`(?<=\ba{1,2})x` on `baax` from offset 3 is nomatch
   in byte mode and [3-4) under UTF" after "libpcre2 clips ... and pcrec does not". I ran libpcre2: byte mode nomatch, UTF
   `[3-4)` (so the sentence states libpcre2's two answers). I therefore wrote pcrec's UTF answer as nomatch (no clipping, same as
   byte mode), hand-derived, and marked it `hand+pcre2-differs`. If the owner meant pcrec answers `[3-4)`, that cell is wrong.
   Also: "a reference lookbehind exposes the same class wherever its body reads one character beyond its length" gives no
   example and I could not construct one (a reference needs a group set inside the match, so the lookbehind reads before the
   start only through a non-reference part); no reference cell for 5.3 exists.
3. **Shape of `(?<=(?R))x` and `((?<=(?1))a)x`**: the extract lists them under "refused, as libpcre2 refuses it" (7.4 para 5a)
   without naming the sentence; the table's contains-it row is stated for "a group that CONTAINS" the lookbehind, and the
   whole pattern (group 0) is not a numbered group. I tagged `(?R)` and `(?2)` calls into an enclosing group as `contains`;
   `(?<=(?R))x` is the one that could reasonably be `unbounded`. Today's build says unbounded for all of them.
4. **A finite length over the ceiling says "unbounded" today** (`(?<=(?:(?:a{65535}){65535}){65535})x` @0, and
   `(a)(?(DEFINE)(?<g>\1{1,300}))(?<=(?&g))x` which should say cap): section 6 of the extract promises it never does. This
   is not an ambiguity, it is a today-miss recorded in the TSV (R075, R070).
5. **Latent `(?|` cells have no stated shape**: the extract gives offsets (@31, @17, @0, @13) and "err 187" for one, but not the
   sentence; I tagged them `shape=reset` (not asserted) and `latent`. Today every `(?|` is refused for the module reason, so
   these cells pass for the wrong reason (see TSV `n/a-latent`).
6. **Invalid UTF-8 subjects**: 4. says "Byte mode, UTF-8 and UTF-8 with invalid input: answers equal libpcre2's in each mode"
   but libpcre2's answer for invalid input is an error code (no match span); the `.rxt` match directives cannot state "typed
   error" for bad UTF (`gu` takes only steps/frames/work/recurse/unset-var). No invalid-input cell was written.
7. **Alpha polarity spellings** (`(*plb:`, `(*nlb:`, `(*naplb:` and the long forms) are cited from `pattern_language.md` 2.1,
   which is not in the cell; I took the spellings from the build's `--list-syntax` registry (the build is allowed). Cells are
   written; libpcre2 accepts all of them, and so does today's registry.
8. **Many forward-reference lookbehinds can never match** in a loop-free pattern (an unset group fails): `(?<=\1)(a)`,
   `(\2)(\3)(a)(?<=\1)x`, `(a\2)?(b)(?<=\1)x` and similar from the section 3 table are real compile promises, but their only
   observable result is nomatch. I added loop-shaped positives (`(?:(?<=\1)b|(a))+`, `(?:(?<=\1)(?:c|bc)|(a|b))+`) so the
   forward case also matches somewhere. Not a contradiction, but the table's "lb" column is where those cells have value.
9. **`(?J)(?<n>a)|(?<n>bc)(?<=\1)x` with lb 1** (numbered, not by name) is consistent with libpcre2 and the cell passes the
   oracle, but note the lookbehind sits only in the second alternative, where group 1 is the OTHER alternative's group and so is
   always unset there: it can never match `bcx`. The cell records libpcre2's answer (nomatch); a reader expecting `[0-3)`
   would be wrong. The extract's "numbered reference is not refused" promise is therefore compile-only.
10. Size: `D(5000)` is a 65 KB `pattern` line and `(a{65535})(?<=\1)x` plus subject is 65 KB; the first needs the harness to
    accept very long lines (the extract's D(2000) is 21 KB). Not tested here.
11. `features all` is used on every block (the CLI accepts it; the rxt spec says the list is "names exactly as --list-syntax
    spells them" and does not say `all` is legal in a block line). If the harness rejects it, replace it with
    `lookaround,backrefs,recursion,conditionals,named-groups,modifiers,assertions,vars,callouts,branch-reset`.
12. `# pcre2-only` marks (rxt_format.md 3 para 3) need `upstream_issues.md` entries per the format; I did not (outside the cell).

## DISCLOSURE
- Auto-injected at spawn without my opening them: the repository root `CLAUDE.md`, the user-level `CLAUDE.md`, the memory index
  `MEMORY.md` and a git status snapshot. I did not read the files they point to and used from them only process rules (scratch
  directory, kill rules, no `cd` into worktrees, commit attribution). I did not use any design or implementation fact from them.
- Opened in the cell: `docs/design/vlb_d27_extract.md`, `docs/spec/rxt_format.md` (head, 1.5, 3 and the example sections).
  I did not open `docs/pcre2_compliance.md`.
- Outside the cell but outside the repository: the system `libpcre2-8.so.0` (ctypes) and `/usr/include/pcre2.h` (for constants).
  Ran the cell's prebuilt `build/pcrec` (compile, `--list-source`, `--list-syntax`, `--count-groups`) and gcc on its output.
- Scratch under `/var/tmp/pcrec-pcrec/scratch/vlbd27/`. No `make`, no commit, nothing read or written under `src/`, `tests/`
  (outside this new directory), other docs, git history or other worktrees.
