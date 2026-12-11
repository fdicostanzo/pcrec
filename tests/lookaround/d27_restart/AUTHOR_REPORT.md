# restartd27 (D27 blind author, sonnet) — author's report, transcribed by the manager

Cases: 305 (ms/ns/mc) over 76 blocks (68 distinct patterns) in combined/empty/long/lookahead/lookbehind/mid.rxt; generator + runners tools/sweep.py (checkrxt.py deleted at r219: run.sh checks every case); `pcrec --list-source` accepts all six.
Failures: 0 on build/pcrec (default) and pcrec-harness --harness=product (lever), cell build = main cf8cf3980.
Exhaustive sweep: every subject over {a,b,c} to length 6, every start offset, plus find-all, ~547k checks per configuration (default, lever, --engine=vm): 0. Random sweep 150 subjects/pattern (10-600 bytes), ~136k checks/config: 0.
Control: an oracle blind to text before the start offset disagreed 32,575 times, all on lookbehind patterns (the sweep sees its target class).
--engine=dfa refuses every lookaround pattern.
Alphabet {a,b,c}: smallest with overlapping starts, period-2/3 repeats and a poison letter; \b patterns use {a,b,space}.
Oracle: python3 re, re.search(s, pos) (lookbehind sees text before pos); find-all per match_api.md §3.1, not finditer. Variable-width lookbehind alternatives expressed as disjunctions on the oracle side; inexpressible cases dropped.
Not covered: UTF-8, \n in subjects, empty subject, captures, -i.
Driver: the author's own on rx_search/rx_next_pos (the cell's run.sh lives outside the cell).
DISCLOSURE: injected at spawn: user CLAUDE.md, pcrec root CLAUDE.md, MEMORY.md index titles, git status with five commit subjects (titles only mention lookbehind topics). Nothing on the scan-restart implementation. Read nothing outside the cell.
