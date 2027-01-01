#!/usr/bin/env python3
"""tests/lib/p2gen.py SPEC.gen.py > FILE.rxt -- writes `.rxt` blocks whose
expectations come from libpcre2 (tests/lib/p2probe.c), never from pcrec.

Lane langfix2 wrote K122-K127's corpora with it; lane langfix3 moved it here
from the lane's gitignored scratch so they can be re-derived. Each corpus's
SPEC sits beside it as `<name>.gen.py`; regenerating one reproduces the
committed file byte for byte against libpcre2 10.46, the reference oracle on
the Linux dev box (docs/testing.md "The boxes").

SPEC defines HEAD (the file's leading comment) and BLOCKS, a list of
dict(c=comment, p=pattern,
orc=dict(why=TEXT, pre=VERB, byte=1) for a case where libpcre2's default answer is wrong (below), f=features, fl=flags, e=encoding, eng=engine,
bg=steps for `budget steps=`, gu=[(code, subject)] for pcrec's own give-ups,
po=1 for `# pcre2-only`, s=[subjects] or 'perr', mg=[subjects]). A subject is
a str/bytes, or (startpos, subject). limit=1 raises libpcre2's match limit
(a subject it otherwise gives up on). An `mg` subject's count is libpcre2's
global iteration, asked of the probe one search at a time from each match's
end (after an empty match, first the non-empty match there, then the next
position; refused under utf8, where that step is not one byte). A `perr` block (optional `off`: the refusal offset) asserts libpcre2 refuses it too
(`ok=1`: libpcre2 accepts it, for pcrec's documented capability refusals).

An `orc` block writes `oracle none TEXT` and takes its expectations from
libpcre2 asked another way: with `pre` (a start verb) before the pattern,
and/or, `byte=1`, without UTF on the same bytes (equal to UTF only while no
quantifier or class touches a non-ASCII character), and/or `ask=PATTERN`,
another pattern with the same answers and groups (U1, where no option helps:
the `{0}` item's inside replaced; python `re` on the shown pattern must
agree, `ask_check`). TEXT names the upstream
entry (docs/dev/upstream_issues.md) that says why.

The probe is built on demand into build/p2gen/ (gitignored) with plain `gcc`
and `-lpcre2-8`; the headers it compiles against are the oracle's version."""
import os
import re
import runpy
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'tests', 'lib', 'p2probe.c')
PROBE = os.path.join(ROOT, 'build', 'p2gen', 'p2probe')


def probe():
    if not os.path.exists(PROBE) or os.path.getmtime(PROBE) < os.path.getmtime(SRC):
        os.makedirs(os.path.dirname(PROBE), exist_ok=True)
        subprocess.run(['gcc', '-O1', '-o', PROBE, SRC, '-lpcre2-8'], check=True)
    return PROBE


def esc(b):
    o = ''
    for x in b:
        c = chr(x)
        if 0x20 <= x < 0x7f and c not in '"\\':
            o += c
        else:
            o += '\\x%02x' % x
    return o


def mg_count(exe, opts, pb, sb):
    """libpcre2's global count over `sb` (rxt_format.md §1.7.1) for a pattern
    from the start: search on from each match's end, and after an empty match
    ask first for a non-empty one there (the module header)."""
    pos, n, retry = 0, 0, ''
    while pos <= len(sb):
        t = subprocess.run([exe, opts, pb.hex(), '%s%d:%s' % (retry, pos, sb.hex())],
                           capture_output=True, text=True).stdout.split('\n')[1].split()
        if t[0] != 'M':
            if not retry:
                break
            retry, pos = '', pos + 1
            continue
        empty = t[2] == t[1]
        assert not (empty and 'u' in opts), ('mg on an empty match', pb, sb)
        n, pos, retry = n + 1, int(t[2]), 'r' if empty else ''
    return n


def ask_check(b, ncap, sl, lines):
    """An `ask` stand-in answers for the SHOWN pattern, and `oracle none` keeps
    every later check off its block: so python `re` reads the shown pattern
    here and must give the same group count, spans and groups (r407 F2). A
    pattern python cannot read raises: it may not use `ask`."""
    code = 'utf-8' if b.get('e') == 'utf8' else 'latin-1'
    fl = b.get('fl', '')
    assert set(fl) <= {'i'}, ('ask: flags python is not asked with', b['p'], fl)
    rx = re.compile(b['p'], re.I if fl else 0)
    assert rx.groups == ncap, ('ask: group count', b['p'], rx.groups, ncap)
    for (sp, sb), line in zip(sl, lines):
        t = sb.decode(code)
        m = rx.search(t, len(sb[:sp].decode(code)))

        def off(i):
            return i if i < 0 else len(t[:i].encode(code))
        want = [off(i) for g in range(ncap + 1) for i in m.span(g)] if m else None
        got = list(map(int, line.split()[1:]))[:2 * ncap + 2] if line.startswith('M') else None
        assert want == got, ('ask: the stand-in answers otherwise', b['p'], sb, want, got)


def main():
    spec = runpy.run_path(sys.argv[1])
    exe = probe()
    out = [spec.get('HEAD', '')]
    for b in spec['BLOCKS']:
        enc = b.get('e')
        fl = b.get('fl', '')
        opts = ('u' if enc == 'utf8' else '') + ('i' if 'i' in fl else '') + ('L' if b.get('limit') else '')
        orc = b.get('orc', {})
        pb = b['p'].encode()
        if b['c']:
            out.append('\n'.join('# ' + l if l else '#' for l in b['c'].split('\n')))
        if b.get('po'):
            out.append('# pcre2-only')
        out.append('pattern ' + b['p'])
        if b.get('f'):
            out.append('features ' + b['f'])
        if enc:
            out.append('encoding ' + enc)
        if fl:
            out.append('flags ' + fl)
        if b.get('eng'):
            out.append('engine ' + b['eng'])
        if b.get('bg'):
            out.append('budget steps=%d' % b['bg'])
        if orc:
            out.append('oracle none ' + orc['why'])
            pb = (orc.get('pre', '') + orc.get('ask', b['p'])).encode()
            opts = opts.replace('u', '') if orc.get('byte') else opts
        subs = b['s']
        args = []
        sl = []
        if subs != 'perr':
            for s in subs:
                sp = 0
                if isinstance(s, tuple):
                    sp, s = s
                sb = s.encode() if isinstance(s, str) else s
                sl.append((sp, sb))
                args.append('%d:%s' % (sp, sb.hex()))
        r = subprocess.run([exe, opts, pb.hex()] + args,
                           capture_output=True, text=True).stdout.split('\n')
        if subs == 'perr':
            assert r[0].startswith('OK' if b.get('ok') else 'ERR'), (b['p'], r[0])
            out.append('perr %d' % b['off'] if 'off' in b else 'perr')
            out.append('')
            continue
        assert r[0].startswith('OK'), (b['p'], r[0])
        ncap = int(r[0].split()[1])
        if 'ask' in orc:
            ask_check(b, ncap, sl, r[1:])
        for (sp, sb), line in zip(sl, r[1:]):
            t = line.split()
            if t[0] == 'N' or (line == 'E -33' and sp > len(sb)):   # a start beyond the end: libpcre2 refuses the call, pcrec's contract is no match (match_api.md 3.1)
                out.append(('n "%s"' % esc(sb)) if sp == 0
                           else ('ns %d "%s"' % (sp, esc(sb))))
            elif t[0] == 'M':
                v = list(map(int, t[1:]))
                out.append(('m "%s" %d %d' % (esc(sb), v[0], v[1])) if sp == 0
                           else ('ms %d "%s" %d %d' % (sp, esc(sb), v[0], v[1])))
                for g in range(1, ncap + 1):
                    out.append('g %d %d %d' % (g, v[2 * g], v[2 * g + 1]))
            else:
                raise SystemExit('give-up %s %s' % (b['p'], line))
        for code, sb in b.get('gu', []):
            out.append('gu %s "%s"' % (code, esc(sb.encode() if isinstance(sb, str) else sb)))
        for sb in b.get('mg', []):
            sb = sb.encode() if isinstance(sb, str) else sb
            out.append('mg "%s" %d' % (esc(sb), mg_count(exe, opts, pb, sb)))
        out.append('')
    print('\n'.join(out))


if __name__ == '__main__':
    main()
