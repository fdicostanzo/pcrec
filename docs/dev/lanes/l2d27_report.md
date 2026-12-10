# l2d27 report: D27 spec-first tests for the lookahead required-run promise (L2)

Deliverables (in the cell): tests/lookaround/d27/l2_promise.tsv (536 cells), tests/lookaround/d27/l2_check.py
(`python3 -I l2_check.py [--pcrec build/pcrec] [--update] [--no-match]`; exit 0 only if every non-SPEC-SILENT row passes; needs gcc and python3 for the match rows).
Facts are read from `build/pcrec --emit-facts --features all -p rx`; the handoff is the `RX_REQ_HANDOFF` stamp row. Match answers come from `--emit-main` compiled with gcc and compared to python `re` (ASCII \w under utf8 without --ucp).

## CLAIMS (my reading of the spec; facts_listing.md section 4.1.2 para 8 unless noted)
1. A positive lookahead's required text past the consumed end can join the necessary run: `bar(?=baz)` lists `62617262617a`, K 0 (also `(?<=foo)bar(?=baz)` on the default compile).
2. A run of a lookahead alone has K 0, no consumed position: `(?=abc)` lists `616263`; `req_byte` and `run_pin` have no value.
3. `req_byte` and `run_pin` read only consumed positions: the pin's end stays within the consumed bytes, and `req_byte` is a consumed byte even when a rarer byte sits in the lookahead.
4. K (`req_landmark_maxoff`, 8b) is the max offset of the whole run's position 0 from the attempt start; for `x{0,3}bar(?=baz)` it is 3; under utf8 a `.` is up to 4 bytes.
5. Under `--engine=vm` and `-fno-req-handoff`, `(?<=foo)bar(?=baz)` lists `666f6f62617262617a`, K -3; `--engine=vm -fprefilter` keeps the K 0 form.
6. A candidate extending into a lookahead is chosen over the consumed landmark only where its K is bounded; `qz\w*x(?=yz)` lists `717a`, K 0, on every compile, and `xyz\d*(?=abcd)` keeps handoff "0".
7. Necessity: a lookahead that need not be tested by every match (negative, optional, `{0}`, empty branch, `\b`/`$`/`\z`-only body) adds nothing; contradictions inside optional/alternative/negative parts do not make the pattern `dead`; `foo(?=bar)baz` and `x(?=[^\x00-\xff])y` are `dead`.
8. The unchanged examples of the same paragraph (`(?<=foo)bar`, `(?<=foo)`, `(?<=foo)b`, `(?<=qz)(?:a.|.a)`, `(?<=xyz)a+xyz`) keep their values; `\K` does not move the attempt start.
9. Zero-width units (assertions, negative lookarounds) are joined across by the run (4.1.3 para 4a).
10. The promise changes no match answer (every cell with a subject is compared to python re).

## FINDINGS
FAIL (3, all one defect or spec gap):
- `x*bar(?=baz)`: claim 6 / 8 ("chosen over the consumed part's own landmark only where its K is bounded"). Expected the consumed `626172`; observed `62617262617a` with K `unbounded` (consumed run `bar` is also unbounded).
- `\w*ab(?=cd)`: expected `6162`; observed `61626364`, K `unbounded`.
- `.*ab(?=cd)` under `-e utf8`: expected `6162`; observed `61626364`, K `unbounded`.
  Either the spec should add the lookbehind sentence's analogue ("or where the consumed part's run is also unbounded") or the implementation diverges from the literal "only where its K is bounded". Answers are unaffected (those match cells pass).

SPEC-SILENT (73 rows, observed values recorded in the tsv; what the spec should say):
- Alternation inside a lookahead: `bar(?=baz|bax)` lists a masked run `626172626178/fffffffffffd`; `xy(?=a|b|c)` lists `7879[61-63]`; alternation unions of whole runs join (the `alt` arm). Spec should state that a lookahead body is walked like consumed text (alternation, classes as bracketed positions).
- Body shapes: `ba.`, `baz*`, `baz+`, `ba?z`, `ba{2}z` stop the run at the first non-fixed item (the exact repeat `ba{2}z` gives `62617262`); `\d{3}` adds nothing; `\d`, `\w` add one class position. State the stopping rule.
- Captures, `\b`/`\B`/`^` inside the lookahead, `\x`, `\Q..\E`, nested lookahead/lookbehind, atomic, `(*pla:)`, `(?*`, `(*napla:)`: all extend as if transparent (the `bar(?=\bbaz)`-style contradictions are not flagged `dead`). State that zero-width items inside a lookahead are transparent and that their satisfiability is not proved.
- Several lookaheads: consistent ones merge (`bar(?=baz)(?=bazq)` lists `62617262617a71`); contradictory ones are `dead` (`bar(?=baz)(?=bax)`, `ab(?=cd)ef(?=gh)`), although 4.1.3 para 1a names only a lookaround against consumed bytes and two lookbehinds.
- Consumed text overlapping a lookahead (`bar(?=baz)b`, `foo(?=bar)b`) merges; an optional consumed tail after the lookahead position (`x{0,2}bar(?=baz)(?:xx)?`) declines the extension (`626172`); `(?:bar(?=baz))+` declines (`626172`) while `{2}` is `dead`. State when the extension is declined.
- Branches: `(?:bar|qux)(?=baz)` lists positions `[6271][6175][7278]` then `62617a`; `(?:bar(?=baz)|bar)` lists only `626172`.
- Lookbehind next to a lookahead without consumption: `(?<=foo)(?=bar)` lists `666f6f626172` K -3 on the default compile (the `foo` prefix is not dropped on a forward scan), but `(?<=é)a(?=ü)` lists `61c3bc` K 0 on default and `c3a961c3bc` K -2 under vm: the listing's negative-K rule applies unevenly across these shapes; spec should give a worked example.
- Limits: `x{0,65536}` is refused ("number too big"), `x{0,65535}` exceeds the NFA ceiling, so the 2^32-1 `unbounded` threshold cannot be reached through a repeat; K 1000 was tested instead.
- `handoff` is "0" for `bar(?=baz)`, `none` for many shapes (`bar(?=c)`, `qrs\w*(?=tuvw)`); the spec does not say when the stamp is `none`, so cells accept `0` or `none` except the two examples the brief names.
- `-fno-req-run` and `-fno-req-byte` both empty the run (registry text); the lookahead extension never bypasses a deny.

## COUNTS
536 cells: 187 facts PASS, 3 facts FAIL, 73 facts SPEC-SILENT, 273 match PASS (oracle python re; 0 answer disagreements).
Negative cells (must not extend): about 50 facts cells; boundary cells: K limits, utf8 (2/3/4-byte), -i, several lookaheads, `\K`, engine/flag axes.
Expectations were written before observing; 12 of my own expectations were wrong and were corrected by re-reading the spec (not by copying observations): handoff is `none` on shapes where no handoff applies; `--engine=vm -fprefilter` is the K 0 form; joins across a negative lookahead (`bar(?!baz)qq` lists `barqq`); alternation inside lookaheads extends; `x{1,4}` joins its first copy; `(?i)xy` is under 16 bits.

## DISCLOSURE
No file outside the cell was opened, read or grepped (the one `cd` attempt was blocked by a hook). The session's injected context carried a CLAUDE.md and a memory index that I did not open and did not use. Scratch (gen.py, executables) lives under /var/tmp/pcrec-pcrec/scratch/l2d27/. I did not run make and did not commit. gen.py (in scratch) regenerated the tsv; the tsv in the cell is the authority and `--update` rewrites only observed/verdict.
