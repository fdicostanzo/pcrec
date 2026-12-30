# tests/shown -- every pattern shown to the owner

Purpose: a permanent answer test for each example pattern a manager put in front of the owner and that no other corpus
held as a whole pattern (the owner, 2026-12-25). A new one goes here (or in its module's directory) as a ROWS line.

## Files

- shown_spec.py -- expands a row (pattern, matching fragment, near miss, options) into byte and utf8 blocks.
- `<theme>.gen.py` -> `<theme>.rxt` -- spec and generated corpus (`python3 -I tests/lib/p2gen.py`); edit the spec.
  - unicode_props -- `\p{..}`; non_ascii -- literal non-ASCII classes; words -- `\b`, `\w`, UCP
  - backrefs; literals_alt; fields (dates, ids, log fields); long_text (long subjects and traps)
  - lookaround -- lookaround, `\K`, recursion
  - search_loops -- the patterns the search-loop study named (digits runs, line ends, the bench's syslog line)
  - k266_empty_ways -- the three K266 loops (a body that passes a place empty two ways, with a reference)
  - refused -- the `(?<0>...)` family (design only): `perr` with the offset
  - anchored_starts -- `^` on some branches, `\G`, never-matching and possessive branches, the rest of the 2026-12-26 list
  - repeats -- the patterns shown on 2026-12-26/27 (line ends, required bytes, caseless letters) with their repeating texts; lazy loops with a minimum of 8
  - small_shapes -- the short patterns of 2026-12-27 (alternatives with `^`, `{0}` groups under U1, self-references, the byte-needed shapes with a near and a far text)
  - recent_shapes -- the patterns of 2026-12-27/28 (capitals before a comma, tags, quoted strings, key=value, self-references under `{3,}+` (U33), a recursion no text matches)
  - group_shapes -- the patterns of 2026-12-29 (groups that move, groups inside a lookahead, optional lookbehinds)

Expectations are libpcre2's; a block with `oracle none U29:`/`U32:` asks it another way (tests/lib/p2gen.py, `orc`).
`scripts/mentioned_patterns.py` lists patterns mentioned and held nowhere. Engines and captures: `make test-axes` sweeps these files like the rest of the corpus.
The 30-`a` subject of `(?=([a-z]+)+@)a` is tests/known_fail/req_lookahead_byte.rxt. `(a)&a` has no libpcre2 answer:
it is held by tests/bool_ops_d27 (make_cases.py, the 'fixed' group).
