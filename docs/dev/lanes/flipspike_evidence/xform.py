#!/usr/bin/env python3
"""flipspike hand-spike transforms of a DEFAULT (DFA-hosted) handoff-shaped matcher.
usage: xform.py IN.c OUT.c VARIANTS   (VARIANTS: letters from A B D E, e.g. "B" or "BD")
Each variant is a mechanical text edit of the emitted rx__search/rx__find handoff loop:
 A  peek + short-gap walk: before the in-loop memchr, test subject[scan]==LM; on a landmark at most W
    bytes ahead, WALK the gap from the real state instead of re-priming (exact: walking is the definition)
 B  pre-verify: before priming at a landmark p, reject it when no prime row can make the landmark step
    leave {0, dead} given the byte at p-1 (table rx_pv[256], derived from the seed/next tables)
 D  resumable SWAR byte search for the landmark byte, block mask kept across candidates (scalar, D210)
 E  skip from every SEED-IMAGE state (the states priming can produce), not only state 0
"""
import re, sys

src = open(sys.argv[1]).read()
var = sys.argv[3]

def arr(name):
    m = re.search(r'static const unsigned (?:short|char) ' + name + r'\[(\d+)\] = \{(.*?)\};', src, re.S)
    return [int(x) for x in re.findall(r'\d+', m.group(2))]

cls = arr('rx_forward_byte_class')
nxt = arr('rx_forward_next_state')
acc = arr('rx_forward_is_accepting')
seed = arr('rx_forward_primed_seed_state')
ncls = int(re.search(r'forward_prime_row \* (\d+) \+', src).group(1))
LM = int(re.search(r'landmark_position = \(\{ const void \*rx_mf1_q = subject_length > scan_position \? memchr\(subject \+ scan_position, (\d+),', src).group(1))
W = int(re.search(r'size_t low = at > (\d+) \?', src).group(1))
DEAD = 65535
step = lambda s, c: nxt[s + c]
seedimg = sorted(set(seed) | {0})
nrows = len(seed) // ncls

extra = []
if 'B' in var:
    pcls = arr('rx_prime_fwd_class'); pnext = arr('rx_prime_fwd_next'); psync = arr('rx_prime_fwd_sync')
    pn = int(re.search(r'row = rx_prime_fwd_next\[row \* (\d+) \+', src).group(1))
    prows = len(pnext) // pn
    def rows_after(b):
        if psync[b]: return {psync[b] - 1}
        return {pnext[r * pn + pcls[b]] for r in range(prows)} | {pnext[0 * pn + pcls[b]]}
    pv = []
    for b in range(256):
        live = 0
        for r in rows_after(b):
            s = seed[r * ncls + cls[b]]
            if s == DEAD: continue
            t = step(s, cls[LM])
            if t not in (0, DEAD) or acc[t]: live = 1
        pv.append(live)
    t0 = step(0, cls[LM]); pv0 = int(t0 not in (0, DEAD) or acc[t0])
    extra.append('static const unsigned char rx_pv[256] = {%s};\n#define rx_PV0 %d\n' % (','.join(map(str, pv)), pv0))
    sys.stderr.write('B: pv live bytes=%d pv0=%d\n' % (sum(pv), pv0))
if 'E' in var:
    sk = [0] * len(acc)
    for s in seedimg:
        if s != DEAD and s < len(acc) and not acc[s]: sk[s] = 1
    extra.append('static const unsigned char rx_skipst[%d] = {%s};\n' % (len(sk), ','.join(map(str, sk))))
    sys.stderr.write('E: skip states=%s of %d\n' % ([s for s in range(len(sk)) if sk[s]], len(acc)))
if 'D' in var:
    extra.append(r'''
typedef struct { size_t base; uint64_t mask; } rx_rs;
static inline __attribute__((always_inline)) size_t rx_rs_find(const unsigned char *s, size_t n, size_t from, rx_rs *st)
{
    if (from - st->base < 8) {
        uint64_t m = st->mask & (~0ULL << ((from - st->base) * 8));
        if (m) return st->base + (__builtin_ctzll(m) >> 3);
        from = st->base + 8;
    }
    const uint64_t rep = 0x0101010101010101ULL * %d, lo7 = 0x7f7f7f7f7f7f7f7fULL;
    while (from + 8 <= n) {
        uint64_t w; memcpy(&w, s + from, 8); w ^= rep;
        uint64_t m = ~(((w & lo7) + lo7) | w | lo7);
        if (m) { st->base = from; st->mask = m; return from + (__builtin_ctzll(m) >> 3); }
        from += 8;
    }
    st->base = (size_t)-16; st->mask = 0;
    for (; from < n; from++) if (s[from] == %d) return from;
    return n;
}
''' % (LM, LM))

out = src
# helpers go right after the first #include <string.h>
out = out.replace('#include <string.h>\n', '#include <string.h>\n#include <stdint.h>\n' + ''.join(extra), 1)

inloop_mc = re.compile(r'landmark_position = (\(\{ const void \*rx_mf1_q = subject_length > scan_position \? memchr\(subject \+ scan_position, \d+, subject_length - scan_position\) : NULL; rx_mf1_q \? \(size_t\)\(\(const unsigned char \*\)rx_mf1_q - \(const unsigned char \*\)subject\) : subject_length; \}\));')
entry_mc = re.compile(r'size_t handoff_position = (\(\{ const void \*rx_mf1_q = subject_length > search_from \? memchr\(subject \+ search_from, \d+, subject_length - search_from\) : NULL; rx_mf1_q \? \(size_t\)\(\(const unsigned char \*\)rx_mf1_q - \(const unsigned char \*\)subject\) : subject_length; \}\));')
assert inloop_mc.search(out) and entry_mc.search(out)

if 'D' in var:
    out = entry_mc.sub('rx_rs rx_st = { (size_t)-16, 0 };\n    size_t handoff_position = rx_rs_find(subject, subject_length, search_from, &rx_st);', out)
    out = inloop_mc.sub('landmark_position = rx_rs_find(subject, subject_length, scan_position, &rx_st);', out)
    srch = lambda frm: 'rx_rs_find(subject, subject_length, %s, &rx_st)' % frm
else:
    srch = lambda frm: '({ const void *rx_mf1_q = subject_length > %s ? memchr(subject + %s, %d, subject_length - %s) : NULL; rx_mf1_q ? (size_t)((const unsigned char *)rx_mf1_q - (const unsigned char *)subject) : subject_length; })' % (frm, frm, LM, frm)

if 'A' in var:
    out = re.sub(r'landmark_position = (rx_rs_find|\(\{ const void \*rx_mf1_q = subject_length > scan_position)',
                 r'landmark_position = (scan_position < subject_length && subject[scan_position] == %d) ? scan_position : \1' % LM, out, count=1)
    out = out.replace('if (landmark_position - scan_position > 0) {', 'if (landmark_position - scan_position > %d) {' % W, 1)

if 'G' in var:
    out = out.replace('if (landmark_position - scan_position > 0) {', 'if (landmark_position - scan_position > 16) {', 1)
if 'P' in var:
    out = re.sub(r'landmark_position = (rx_rs_find|\(\{ const void \*rx_mf1_q = subject_length > scan_position)',
                 r'landmark_position = (scan_position < subject_length && subject[scan_position] == %d) ? scan_position : \1' % LM, out, count=1)

if 'B' in var:
    # pre-verify after the landmark is known, before the jump/prime; also at the entry handoff
    pvloop = ('while (landmark_position > 0 ? !rx_pv[subject[landmark_position - 1]] : !rx_PV0) {\n'
              '                landmark_position = landmark_position + 1 < subject_length ? %s : subject_length;\n'
              '                if (landmark_position >= subject_length) return 0;\n            }\n            ') % srch('landmark_position + 1')
    out = out.replace('if (landmark_position - scan_position > ', pvloop + 'if (landmark_position - scan_position > ', 1)
    out = out.replace('    if (handoff_position >= subject_length) return 0;\n',
                      '    if (handoff_position >= subject_length) return 0;\n'
                      '    while (handoff_position > 0 ? !rx_pv[subject[handoff_position - 1]] : !rx_PV0) {\n'
                      '        handoff_position = handoff_position + 1 < subject_length ? %s : subject_length;\n'
                      '        if (handoff_position >= subject_length) return 0;\n    }\n' % srch('handoff_position + 1').replace('landmark', 'handoff'), 1)

if 'E' in var:
    out = out.replace('if (forward_state == 0 && last_accept_position == (size_t)-1) {', 'if (rx_skipst[forward_state] && last_accept_position == (size_t)-1) {', 1)

open(sys.argv[2], 'w').write(out)
