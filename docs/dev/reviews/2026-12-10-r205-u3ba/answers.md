# CRITIC answers: u3ba (r205)

## Findings

### ANSWERS-1 — the window premise's stated mechanism ("the priming machine is MINIMIZED") is false; the premise holds by a different argument, and the unminimized table costs SYNC its applicability on some patterns
CONFIRMED (doc/design; speed, minor). Effort: small (doc) / moderate (the speed half is a design choice, not a bug). Blast radius: the design text at checkers_rev12.2.md:1417 and :1426; no answer moves.

Design, 1417: "the priming machine is MINIMIZED (`site=priming-forward` on PCREC_DFA_BUILD_TRACE), so equal futures are one row." Design, 1426: "the PRIMING machine, which is a built, minimized machine (`site=priming-forward` on PCREC_DFA_BUILD_TRACE)".
- The code says otherwise. `prime_walk_body` (src/ir/dfa.c:1830-1915 at 77f4d6101) interns UNPROJECTED tuples of checker states reachable from the start tuple and never minimizes them. The trace line the design cites says so itself: src/opt/dfamemo.c:384-385, "`interned` and `minimized` are its rows (it is not minimized)". Its `minimized=` field prints `nfa->prime->nrows`, the same number as `interned=`.
- The premise still holds, but for a different reason. Each consumed checker is the minimized DFA of Σ*·X with X at most w_c <= `before` bytes (`checker_build`, dfamemo.c:314-373). Such a DFA's state depends only on the last w_c bytes. A tuple is equal iff every component is equal, so the tuple row depends only on the last `before` bytes. The design should state THAT argument: componentwise definiteness of minimized suffix checkers, not minimization of the priming table.
- RUN, an independent pair-walk check of the emitted tables (my `answers/premise.py`, parsing `rx_prime_<side>_next`, `row * K` and the `before` bound out of the subject artifact): 66 walked priming tables over the patterns below gave PREMISE OK on all of them. The largest were W = 300 at 301 and 1,495 rows, and W = 12 at 25 rows under utf8.
- The speed consequence. A Moore refinement of each forward table, starting from the partition by the row's content in EVERY primed seed table that reads it (the consumer's observation; `answers/minim.py`), found 7 of 47 forward tables non-minimal for their consumer: `(?<=a.)b(?<=[^c]b)` 8->5, `(?<=ab)(?<!cb)c` 5->3, `(?<=ab)c(?<=bc)` 5->3, `(?<!abc)(?<=bc)a` 6->4, `(?:(?<=ab)|(?<=zb))c` 5->3, `(?<=[\s\S]{300})x|(?<=!a{3})x` 1495->1484, and `(?<=a(?s).{2})(?<=[ab]{2})x` 16->8.
  - On the last of these the raw table has NO synchronizing class, so the trace reads `DFABUILD site=priming-forward interned=16 ... minimized=16 ncell=3 ... prime=walk built` and the emitted walk is the plain 3-step chain. Its consumer quotient (8 rows) has a synchronizing class (the bytes outside [ab]), so SYNC would apply if the facts were read off a minimized table.
  - Likewise `(?<=ab)c(?<=bc)`: raw sync classes [0,1], quotient [0,1,3].
  - Repro: `kit/emit.sh subject OUT '(?<=a(?s).{2})(?<=[ab]{2})x' --harness=product; python3 -I answers/minim.py OUT/rx.c` prints `fwd rows 16 blocks 8 ... raw-sync [] quotient-sync [0]`.
- Fix shape: (a) DOC: restate the premise's ground as above and drop "MINIMIZED" at 1417 and 1426. (b) Optionally, as a named, unbuilt unlock (D77): minimize the priming table against its seed-column readers before the facts are read; it shrinks the table and widens SYNC. No bench cell is known to need it.

## PROBED-AND-HELD

- THE ANSWER QUESTION, RUN. 87 patterns, 303,077 subjects. Every subject was compiled with `--harness=product` in BOTH trees (BASE 1cd28a9ea and SUBJECT 77f4d6101) and driven by one driver (`answers/drv.c`) at three entries:
  - `rx_search` from EVERY start offset (only char starts under utf8);
  - `rx_match_caps` (the match-here entry) at EVERY offset;
  - the `rx_next` find-all from 0.
  Results:
  - BASE lever vs SUBJECT lever: 0 differing lines on all 87.
  - SUBJECT `rx_search`-every-offset vs libpcre2 10.46 (`kit/oracle ... o`): 0 diffs on all 87.
  - `rx_next` vs the kit oracle's find-all loop: 0 diffs on 86. On `(?=ab)|a` there were 888 diffs, and that is the KIT's loop, not a defect. The kit loop restarts at e+1 after an empty match. rx_next does PCRE2's NOTEMPTY_ATSTART retry (`ab` -> `0 0;0 1`, as pcre2test /g gives). BASE has the same output.
  - BASE lever vs libpcre2: also 0. No BASE-lever wrong answer was found, so there is no NOTE.
  - Logs: `answers/bat1..5.out`, per-pattern artifacts under `answers/r/<id>/`.
- SHAPES AND SITES REACHED (the subject's own trace field on each run, plus a grep count of `rx_prime_<side>(subject` calls):
  - shapes, counted per priming line: fold 12, sync 60, walk 19;
  - forward: all three shapes;
  - reverse: FOLD (`x+(?=(?s).{4})`, `a+(?!(?s).{2})`, `x*(?=(?s).{3})`), SYNC (`a+(?=baz)`, `(?=ab)|a`, `(?i)a+(?=baz)`, `a+(?=b.c)`, ...), WALK (`x+(?=(?s).a)`, `x*(?=(?s).a)`);
  - both directions in one artifact: `(?<=ab)c+(?=xy)`, `(?<=ab|ba)x+(?=ab|ba)`, `(?<=a..b)c|d(?=b..a)`, utf8 `(?<=[é€]{2})x|x(?=[é€]{2})`;
  - the third forward site (the `retry` machine's `retry_prime_row`) on 6 empty-match patterns (`(?<=ab)c?`, `(?<=(?s).{3})x?`, `(?<=a(?s).{2})x*`, `(?<=ab|xyz)c*`, `(?<!ab)x?`), calls=3 each: one per shape;
  - one-direction-only artifacts: most rows; also `a(?=b|cd)` and `(?<=a)(?<=ab)(?<=(?s).ab)c`, which build a priming table and emit NO walk call (calls=0), 0 diffs.
- WINDOWS. These were covered by exhaustive enumeration over small alphabets: all strings up to length 5-8 (per row), plus 800 random strings up to length 16-20 per pattern:
  - truncated by the subject's start (forward) and by its end (reverse) at every offset;
  - a synchronizing byte at the window's far edge, at its near edge, absent, and two of different rows (e.g. `(?<=[0-9]{2}|[a-z]x)!`, `(?<=b|abc|zzab)z` with three sync classes).
  Large windows used generated subjects of length N-2..2N+3 (`answers/genbig.py`): `(?<=(?s).{1819})x` (FOLD, 1,820 rows, the cells-budget edge), `(?<=[\s\S]{1000})x`, `(?<!(?s).{300})x` (FOLD), `(?<=[a-z]{300})x`, `(?<=[^!]{300})x` (SYNC, 301 rows), `(?<=!(?s).{3}|a{40})x` (WALK, 67 rows), and `(?<=[\s\S]{300})x|(?<=!a{3})x` (WALK, 1,495 rows): 0 diffs. `(?<=(?s).{1820})x` builds a FOLD table and then emits no walk (calls=0), 0 diffs.
- utf8 (`-e utf8`, 13 patterns, multi-byte alphabets é € 😀 and \n): every table was SYNC, with windows of 6-12 bytes; 0 diffs. Includes `(?i)` caseless, look-ahead in reverse, and negative look-arounds. No utf8 pattern I tried produced FOLD or WALK: `(?s).{3}` splits into 12 lead/continuation classes, and `\C` under utf8 is "not implemented yet". So utf8 FOLD/WALK are untested here.
- Also covered: caseless `(?i)` in byte mode (4 patterns); negative look-arounds (12); several look-arounds sharing one table (14, including classes joined across 2-3 checkers).
- FACTS, read and exact against the BASE walk with no premise needed:
  - SYNC: any row steps to `sync[c]` on a byte of class c, so starting at the latest such byte equals the walk from row 0 over [low, at). Mirrored, the reverse scan's FIRST sync byte from `at` is the latest one in right-to-left order.
  - FOLD: `prime_fold_applies` checks `tr[k-1] == k` for every k <= `before` < nrows. The window never holds more than `before` bytes, so `min(k, before)` IS the walk's row. Saturation (`tr[before] == before`) is never read.
  - The sync column is computed over all `nrows` rows, all of which are reachable (interned from the start tuple).
  - The one walk per side is safe: `dfa_prime_of` maps every forward-role machine to `Job.nfa`'s ONE table (and reverse to `Job.rnfa`'s), so `done[rev]` dedups correctly.
- UNREACHABLE drill items, probed:
  - `before` = 1 (the FOLD/SYNC overlap): 5 one-byte look-behinds (`(?<=[ab])c`, `(?<!a)b`, `(?<=(?s).)x`, `(?<=.)x`, `(?<=\C)x`) build NO priming table, so the overlap is moot, as the design says.
  - `before` = -1 (unbounded): 6 variable look-behinds with `+`/`*` and 9 unbounded look-aheads in reverse (`a+(?=b.*c)`, `a+(?=.*z)`, `\w+(?=\s*;)`, ...) build no priming table. The `b < 0` emitter branches (`lo = "0"`, `hi = "subject_length"`) are unexercised by any pattern I found.
  - `before` = 0: not found.
  - `before` = 2: reached (`(?<=(?s)..)x` FOLD, `(?<=ab)c` SYNC, `(?<=a(?s).)b` WALK).
- PREMISE (sub-part b): see ANSWERS-1. The pair walk passed on 66/66 emitted tables; the table is NOT minimized, but its premise holds.
- MINIMUM WITNESS LENGTH reached:
  - every subject of length <= 5 (byte, 4-6 symbol alphabets) or <= 6-8 (2-3 symbol alphabets) exhaustively;
  - random subjects to 16-20 bytes;
  - large-window rows to 2N+3 = 3,641 bytes (N = 1,819).
  The largest small-pattern window was 4 bytes, so every window state, including all truncations, was enumerated.
- Budget used: about 430 pcrec compiles (including 48 failed BASE emits on a harness-script bug, corrected).

## End
CRITIC COMPLETE

