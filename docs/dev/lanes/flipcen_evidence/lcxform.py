#!/usr/bin/env python3
"""flipcen CENSUS hand-edit: apply a stated LC (left context window) to the PRE site of a DEFAULT emitted matcher.
usage: lcxform.py IN.c OUT.c LCJSON      LCJSON = list (offset -1, -2, ...) of lists of byte values.
Two site shapes of today's emission (both found in the artifact):
  BYTE site: the two `memchr(...)` landmark expressions (entry handoff, in-loop re-landmark) become rx_lc_find(), which
             rejects a hit c unless c >= W and every s[c+d] is in S_d, and searches on from c+1 (the hit the site returns
             is the first hit that passes: H2's obligation).
  RUN site:  rx_reqrun__body's `return cand;` (the verified run hit) becomes `if (rx_lc_ok(subject, cand)) return cand;`.
The edit moves bytes ONLY at those sites (checked by the caller with a diff stat)."""
import re, sys, json
src = open(sys.argv[1]).read(); lc = json.load(open(sys.argv[3])) if sys.argv[3].endswith('.json') else json.loads(sys.argv[3])
W = len(lc)
tabs = ''.join('static const unsigned char rx_lc%d[256] = {%s};\n' % (i, ','.join('1' if b in set(s) else '0' for b in range(256))) for i, s in enumerate(lc))
chk = ' && '.join('rx_lc%d[s[c - %d]]' % (i, i + 1) for i in range(W))
helper = tabs + 'static inline int rx_lc_ok(const unsigned char *s, size_t c) { return c >= %d && %s; }\n' % (W, chk)
m = re.compile(r'\(\{ const void \*rx_mf1_q = subject_length > (\w+) \? memchr\(subject \+ \1, (\d+), subject_length - \1\) : NULL; rx_mf1_q \? \(size_t\)\(\(const unsigned char \*\)rx_mf1_q - \(const unsigned char \*\)subject\) : subject_length; \}\)')
out = src
if m.search(src):
    lm = m.search(src).group(2)
    helper += ('static inline size_t rx_lc_find(const unsigned char *s, size_t n, size_t from)\n{\n'
               '    for (;;) {\n        const void *q = n > from ? memchr(s + from, %s, n - from) : NULL;\n'
               '        if (!q) return n;\n        size_t c = (size_t)((const unsigned char *)q - s);\n'
               '        if (rx_lc_ok(s, c)) return c;\n        from = c + 1;\n    }\n}\n') % lm
    out, k = m.subn(lambda mm: 'rx_lc_find(subject, subject_length, %s)' % mm.group(1), out)
    sys.stderr.write('byte site: %d memchr expressions replaced\n' % k)
else:
    a = out.index('static inline size_t rx_reqrun__body'); b = out.index('static inline size_t rx_reqrun(', a)
    body = out[a:b]
    assert body.count('return cand;') == 1, body.count('return cand;')
    body = body.replace('return cand;', '{ if (rx_lc_ok(subject, cand)) return cand; }')
    out = out[:a] + body + out[b:]
    sys.stderr.write('run site: reqrun body edited\n')
out = out.replace('#include <string.h>\n', '#include <string.h>\n' + helper, 1)
open(sys.argv[2], 'w').write(out)
