# critic SOUND: r308 slowwalks

## Findings

No answer, byte, diagnostic or trust verdict was found to differ from BASE.

### SOUND-1 CONFIRMED (class: maintenance, a missing test) — no test reads a shared member list twice AND checks the answer
- Where: src/opt/possessify.c:887-917 (`q->list`: the sum is kept BEFORE the caseless fold and every reference folds its own copy). A wrong order there loses matches, and nothing in tests/ would say so.
- Input: plant SOUND-nofold (SOUND/nofold.sh, tree plants/SOUND-nofold): a known list goes straight to `done`, without `bref_fold`. Pattern `(?J)(?<n>A)(?<n>Ab)?a+(?i:\k<n>)[aB]+(?i:\k<n>)`, `--features all --engine=vm`, subject `Aaaaa`.
- Expected (libpcre2, and SUBJECT): match (0,5). Observed with the plant: no match. On SOUND/c.jsonl (190 patterns) the plant moves 63 files and gives 11 patterns a wrong answer; SUBJECT gives 0.
- Reach of the present tests: of 8,416 `pattern` lines in tests/**/*.rxt(in), 80 declare a name twice and 0 of them refer to such a name twice. The 13 .py/.sh files under tests/ I scanned that write `(?J)` have no single line with two references to one name (a line scan: a pattern put together from pieces is not seen); tests/resource builds N references but counts steps only; tests/possessify has no `(?J)`. Rows S5111-S5121 all name the suite `resource` only. I did not run the suites on the plant.
- So the corpus byte sweep says nothing about K216's shared lists either: it holds no pattern that shares one between references.
- Fix (small): an .rxt block or two in tests/backrefs with the pattern above and its caseful mirror, plus one sabotage row (the plant). Blast radius: tests only. BASE has the same gap, but there each reference was summed on its own.

### SOUND-2 CONFIRMED (class: doc) — src/parse/rxt_compose.c:980-981 says "`br_name_run` sorts its own run rather than trusting the walk"
- `br_name_run` no longer sorts: it returns the run in declaration order (mod_named_groups.c `ng_record`). One comment; not in BASE as an error.

## PROBED-AND-HELD
- Patterns, diff.py --all (bytes vs BASE and spans vs libpcre2): 2,750 random (?J) patterns, two names each held by 2+ groups, references caseful/(?i:)/(?-i:), possessive and atomic neighbours, own-group, forward, `(?&name)`, lookbehinds; engines vm and auto, -i, utf8, ucp, --no-captures; subjects over {a,b,A,B} to length 4 or 5. MOVED 0, ANSWER_BAD 0 over 1,868 compared; 850 refused on both sides with equal text; 1,519 had a possessive verdict.
- reach_search, unit: both trees' rxt_source.c in one process (SOUND/unit): 300,000 random graphs, 2-9 files, 1-20 lines, cycles, repeated lines, root reached again: every verdict edge, every reported chain (room 64 and room 3) equal; both equal an independent reachability model (433,404 unpinned, 179,918 pinned, 735,364 unreached files).
- That model check also ran with the walk's `calloc` made to fail (20,000 graphs): SUBJECT and BASE both answer "unpinned, the first line" for every file but the root, unreached ones too: fails closed.
- Callers of `pcrec_rxt_reach_unpinned`: one (mod_code.c:288). Its graph comes from `pcrec_rxt_source_resolve` (`defs->reach`, set after the verify call returned 0) or `cli_include_block` (main.c:2926, verify next line, exit on failure). No edge is added after a verify. A graph never judged answers unpinned.
- Whole invocations with real files (SOUND/graph.py): 910 random graphs (60 of them of an early shape that mostly refused in the head), 2-8 files, lib and include mixed, cycles, diamonds, repeated lines, `./`, a symlinked directory, a symlinked file, absolute paths, upper-case, wrong and missing pins, missing files; file operand, --list-callouts, --include-block. rc, stderr, stdout and files: MOVED 0. In the 700-graph run: 72 accepted with code emitted, 61 compiles refused for an unpinned line (30 through --include-block, 9 naming an include line in file mode), 27 listings with code of which 11 show a refusal; 173 --include-block cases stopped at "not a file ... include lines reach". Sensitivity: plant S1763 moves 8 of 150.
- .rxt definitions (SOUND/gend.py, 420): duplicate names, own-group, forward and (?i:) references, 1-2 targets, several sites, delivering calls, exports, a lib file, --engine=vm, --no-captures: MOVED 0 (158 compiled, 262 refused with equal text, mostly delivery and lookbehind rules).
- Prefix clash: 110 invocations of 2-6 operands (same file twice, `./` spelling, several clashes, --target): MOVED 0; about 60 of them report a clash.
- Config set: 110 files of 2-7 configs with diamonds, repeated list members and accumulating `pcrec` lines: MOVED 0 (80 built). Two config rows with one name cannot meet: a duplicate is refused at parse (rxt_source.c:2495), a lib's configs are not read by the root's targets, and a fragment may hold no config.
- Caseful and caseless references to one name after a possessifiable repeat (SOUND/c.jsonl, 190 patterns, all subjects over {a,b,A,B} to length 6): SUBJECT bytes equal BASE; 1,037,590 calls against libpcre2, 0 differ.
- By reading: `group_names` is swapped with `named_groups` at every sub-parse. `pcrec_eol_tail` (definitions.c:463) enters one WITHOUT clearing it, which would write into the saved copy's shared slots, but its text is the registry's `\Z` row and declares no name. The composer's delivered rows go to `named_groups` only, after the last read of `group_names`. No keyed map outlives an arena release (emit_vm.c:4816 is the only release in a pass; it holds none).
- `cg_wedges` lists: a lookbehind that reaches a duplicated name is refused, so the skip can only move refusals; none moved.

NOT TESTED: `Ctx` retries under a small memory limit; files changed on disk during a run. Cost: about 12,000 compiles, 1 tree build (plus shared objects for the unit check).

## End
CRITIC COMPLETE
