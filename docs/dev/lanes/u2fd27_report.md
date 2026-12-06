# u2fd27 report: D27 spec-first tests of lookarounds hosted as checker products

## Disclosure

Injected at spawn: the session-root CLAUDE.md (the pcrec project file, plus the user-level global one), the memory index (MEMORY.md) and the git-status snapshot (branch, clean, five recent commit subjects; one names `checkers_d27_extract.md`). I read nothing outside the cell: the only files read were `docs/design/checkers_d27_extract.md`, `docs/spec/limits.md` (grep'd for the size-cap ladder, one hit used to judge F1), `docs/spec/rxt_format.md` and `docs/spec/facts_listing.md` (grep only) and the cell's own tests. `src/` paths were not seen in any spec sentence I read, apart from a trailing `owner src/facts/kset.c` column in the `--emit-facts` output of the harness binary (a debug listing). None of it shaped a cell. u2fd27_rulings.md was empty at every re-read (start, before each long run, before this report).

## Promises tested

- P1 lever test-only: build/pcrec refuses `--harness=product` (exit 1, no output); the default harness artifact equals build/pcrec's artifact byte for byte (6 patterns, flag mixes). Group P1.
- P2 admission: ~200 hosted shapes (bounded repeat spellings `{n}` `{n,m}` `{0,m}` `?` lazy, empty bodies, mixed-length alternations, classes, `.` with/without (?s), `\d\w\s` and negations, caseless, escapes, `(?x)`), and the one-char-set bodies that are `dfa` both ways. Groups P2/P3, P2/P3-onech.
- P3 answers: every cell compares `[start,end)` with libpcre2 10.46 over generated subjects (literal-run witnesses, random strings, exhaustive short ones) and 2-3 start offsets each, in both modes; includes several lookarounds, sequences, alternatives, groups under host repeats `+ * ? {2,5}` lazy, hosted beside non-hosted branches. Groups P2/P3, P3-neighbour (hosted beside possessives, `\G`, `\A`, DEFINE, which are DFA-able anyway).
- P4 inadmissible (capture, nested lookaround, assertions `^ $ \b \B \A \z \Z \G`, atomic, possessive, unbounded repeats incl. lazy, backref, subroutine, recursion): engine `vm` under lever and default, libpcre2's answers. Groups P4, P4/P5-mixed.
- P5 admitted lookaround beside another VM reason (capture outside, atomic outside, backref, subroutine, `\K`): stays `vm`. Group P5. (Possessives, `\G`, `\A`, DEFINE outside are not VM reasons in the default compile, so they are tested as P3-neighbour instead.)
- P6 start offsets: lookbehind reach across `from` and the subject start, lookahead at the subject end, empty matches and re-search from each position of 10 subjects x 11 empty-match patterns. Groups P6, P6-empty.
- P7 UTF: 1-4 byte characters on every side of the lookaround, `.` counting, classes, negated classes, `\x{}` escapes, caseless folding (Greek sigma forms, sharp s, long s, Kelvin sign), non-UTF contrast, `--ucp`, `-i` combinations. Groups P7, P7-byte, P7-ucp, P7-ci.
- P8 never-match: 27 patterns; facts `never_matches=empty-machine` (default `no`) and `RX_DFA_SCAN "empty"` for the two named patterns, and the same inferred for any pattern that libpcre2 never matches on a 20-subject probe set. Group P8.
- P9 size: the extract's pattern for every N in 4..40, `--engine=auto` and `--engine=dfa`, plus answer checks on each artifact and the default contrast at N=32. Group P9.
- P10 shape A: 20 start-anchor-beside-lookbehind patterns with default engine, `--engine=dfa` refusal and offsets; the lookahead and one-char-body no-exclusion shapes. Group P10.
- P11 shape B: 34 placements of `\b`/`\B` (before, after, between, inside groups, alternation arms, doubled, with `(?m) (?s) (?i)`) under `-e utf8 --ucp`, each refused; and the same with `(?aW)`, without `--ucp`, byte `--ucp`, byte plain (all hosted `dfa` with libpcre2's answers); non-hosted one-char body beside `\b` compiles. Groups P11, P11-ok.
- P12 default unchanged: `a(?=bc)` vm with `(\?=...)` why at offset 1, `--engine=dfa` refusal, one-char bodies dfa, `--engine=vm|auto|dfa` forced forms. Group P12.
- Section 4 refusals (with and without lever; libpcre2 refuses too): 23 patterns. Groups R, R-edge (the `{255}` / `{256}` / `{1,255}` / `{0,256}` edges, which both accept).
- S1 divergence: `{0}` sections in lookbehinds, 12 shapes; answers compared with libpcre2 on the rewritten pattern where libpcre2 refuses. Group S1.

## Cells

One row per check in `tests/checkers_d27/cells.tsv` (engine/refusal rows have subject `<engine>`; answer rows have the subject escaped). Total 136,171 (far above the 1.5-4k aim: every pattern gets ~30 subjects x up to 3 offsets x 2 modes; the run takes about 4 min on 4 workers). Counts, group: cells / not holding.

P1 7/0; P2/P3 34,438/0; P2/P3-onech 5,764/0; P3-neighbour 2,184/0; P4 15,328/0; P4/P5-mixed 1,452/0; P5 4,346/0; P6 562/0; P6-empty 880/0; P7 15,334/0; P7-byte 2,886/0; P7-ucp 2,174/0; P7-ci 4,344/0; P8 4,868/2; P9 4,666/10; P10 6,942/3; P11 256/0; P11-ok 25,950/0; P12 1,098/0; R 46/0; R-edge 642/0; S1 2,004/0.

`.rxt` file not written: `docs/spec/rxt_format.md` has no production that carries the lever (the lever is accepted by `build/pcrec-harness` only, and `.rxt` sources are compiled by `build/pcrec`, which refuses it), so a `.rxt` could only test the default.

Mechanics: 188 answer cells are "both error": libpcre2 returns -52 (recursion loop) for `(?=(?R))a` and `(?<=a)(?=(?R))b`, pcrec returns its give-up code (g-3); counted as holding (both refuse to answer), listed here so it is not hidden.

Reading choices made (each is where the extract can be read two ways; none contradicts a spec file): a body that is one single-character set is not "hosted" so it is dfa in both modes and I do not expect `vm` for it; `RX_ENGINE_WHY`/refusal offsets for P10 are accepted if equal to the lookbehind's offset or the anchor's; for `\K`, verbs, conditionals, callouts: pcrec refuses or does not implement them (outside the lever's remit), so they are not P4/P5 cells.

## Findings

All three are single clusters; each double-checked by hand against the build and libpcre2.

F1 (P9; 10 cells, N=22..31): under the lever, `--engine=auto` REFUSES a hosted pattern that the default compiles. Pattern `(?<=[^a]{N})a|(?<=[^b]{N})b|(?<=[^c]{N})c|d`, N=24 (same for every N in 22..31):
- lever, `--engine=auto` (default engine choice): exit 1, `pcrec: pattern too large: 1452068 bytes of emitted C source (limit 1000000, ~241 KB .o). Lower a repeat count, try --unroll=1, or raise --max-emit-bytes ...(pattern offset 0)`; `--size-cap=degrade` does not help. With `--max-emit-bytes=4000000 --max-emit-code-bytes=4000000` it compiles as `dfa`.
- default: exit 0, `vm`. libpcre2: compiles.
- N<=21 compiles `dfa` (size warning allowed); N>=32 compiles `vm` with `dfa overflowed: >32000 states at pattern offset 0`, as promised.
Breaks P9: "over the cap with --engine=auto the compile does not fail" / "no new limit": there is a band of N between the emitted-size cap and the 32000-state cap where a hosted DFA artifact is refused instead of falling back to `vm`. The ladder in limits.md 3.3.4 says the prefilter retry "never applies where the DFA is the engine", so the lever's pattern has no fallback in this band. Two- and one-branch variants (`(?<=[^a]{N})a|(?<=[^b]{N})b`, N up to 100) are fine, so the minimal known witness is the extract's three-branch pattern.

F2 (P8; 2 cells, reading-dependent): `(?<=ab)(?<!b)c` can never match (after `ab` the previous character is `b`; libpcre2 answers nomatch on every subject and offset I probed), is hosted (`dfa`) and answers nomatch everywhere, but its fact is `never_matches` = `no` (the P8 text says the fact reads `empty-machine` for a pattern "whose lookaround makes a match impossible") and `RX_DFA_SCAN` is `unanchored`, not `empty`. The two named patterns and the other contradiction patterns in the table (`(?<=a)(?<!a)b`, `(?=a)(?!a)`, `(?!)` ...) do read `empty-machine`/`empty`. If P8 means only the named class, this is not a break; the manager should rule.

F3 (P10; 3 cells): `^(?=ab)(?<=ab)a` (a start anchor, a hosted lookahead and a hosted lookbehind): the engine is `vm` as promised and answers are libpcre2's, but `RX_ENGINE_WHY` is `(\?=...) at pattern offset 1` and the `--engine=dfa` refusal reads `pcrec: (?=...) requires the VM engine, which --engine=dfa excludes (pattern offset 1)`, in both lever and default. P10 promises the lookbehind is named (`(\?<=...)`) with N the offset of the lookbehind or the anchor (here 7 or 0); it names the lookahead at 1. Low severity: the offset is of the earliest excluding construct, which is a consistent reading; the break is the name.

No cell showed a wrong answer: every answer cell under both modes equals libpcre2 (S1 exempt rows compare against the rewritten pattern).

## Today vs promise

136,171 cells; 136,156 hold; 15 do not (F1 10, F2 2, F3 3). Zero answer mismatches against libpcre2 10.46 in either mode. Every promised engine, every refusal (P9 over-cap with `--engine=dfa`, P10, P11, section 4), every offset in the P11 refusals, the P8 facts for the two named patterns, the P1 lever refusal and the P12 default identity hold.

## How to re-run

`python3 tests/checkers_d27/gen.py [PATH/build]` (default `../../build` relative to the cell; needs `pcrec-harness` and `pcrec` there, gcc, python3, libpcre2-8.so.0). Options: `--only PREFIX` (a promise-id prefix, e.g. `--only P9`), `-j N` workers (default 4), env `U2F_SCRATCH` for the work directory. Rewrites `cells.tsv`, `findings.tsv`, `summary.txt` beside the script. Exit 0 iff every cell holds (today: exit 1 with 15). Run under `nice -n 19`; the whole run is about 4 minutes, P9's 74 compiles about 1 minute of that.

## STATE AT HANDOFF

u2fd27_rulings.md empty; no ruling applied.

Live-process check (`grep -l u2fd27 /proc/[0-9]*/environ`): no output (no live process of mine references the scratch dir); nothing to kill.
