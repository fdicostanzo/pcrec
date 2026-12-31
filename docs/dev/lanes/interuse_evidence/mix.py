#!/usr/bin/env python3
"""mix.py TREE WORKDIR OUT.tsv -- the pattern set of docs/dev/devmethods/intersection_in_tests.md section 6: `&` beside other features.
Each row: compiled by pcrec and gcc, run on its texts, and compared with libpcre2 (a callout judges each filter: the arm of
tests/bool_ops/pages_gen.py), whole match and groups. Writes the scan route, DFA table form and size of each artifact."""
import contextlib, io, os, re, subprocess, sys
TREE, WD, OUT = sys.argv[1:4]
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(TREE, 'tests/bool_ops'), os.path.join(TREE, 'studies/andspike')]
with contextlib.redirect_stdout(io.StringIO()): import pages_gen as G
import ctypes, p2cb
BIN = os.environ['PCREC']
F = lambda *f: [list(f)]
IN, OUT_ = (lambda p: (False, p)), (lambda p: (True, p))
# kind | pattern | options | libpcre2 host, (?Cn) after chain n's own group | filters | texts | number of the pattern's groups in the host
ROWS = [
 ('filter list, \\b outside', r'\b(?:[a-z_]\w*&~(?:if|else|for|while|return))\b', [], r'\b([a-z_]\w*)(?C1)\b', F(OUT_('(?:if|else|for|while|return)')), ['if (x)', 'return', 'while whilst'], []),
 ('three filters, ^ and $ outside', r'^(?:\S{8,64}&.*\d.*&.*[A-Z].*&.*[a-z].*)$', [], r'^(\S{8,64})(?C1)$', F(IN(r'.*\d.*'), IN('.*[A-Z].*'), IN('.*[a-z].*')), ['Secr3tpass', 'secretpass', 'S3c'], []),
 ('(?m) anchors outside', r'(?m:^)(?:.*&.*ERROR.*&~.*(?:retry|timeout).*)(?m:$)', [], r'(?m:^)(.*)(?C1)(?m:$)', F(IN('.*ERROR.*'), OUT_('.*(?:retry|timeout).*')), ['ERROR retry 1\nERROR disk\n', 'ok\n'], []),
 ('delimited, not containing', r'/\*(?:(?s:.*)&~(?s:.*\*/.*))\*/', [], r'/\*((?s:.*))(?C1)\*/', F(OUT_(r'(?s:.*\*/.*)')), ['x /* a */ y /* b */', '/* a'], []),
 ('quoted text, required word', r'"(?:[^"\n]*&.*token.*)"', [], r'"([^"\n]*)(?C1)"', F(IN('.*token.*')), ['"a" "my token 1"', '"tok"'], []),
 ('fixed-place group, counted', r'\b(?:(\d{4})-(\d\d)-(\d\d)&~0000.*&~.{5}00.*)\b', [], r'\b((\d{4})-(\d\d)-(\d\d))(?C1)\b', F(OUT_('0000.*'), OUT_('.{5}00.*')), ['0000-01-01 2026-12-31', '2026-00-10'], [2, 3, 4]),
 ('group before, `&` after', r'(GET|PUT) (?:/\S*&~\S*\.(?:png|css))(?= )', [], r'(GET|PUT) (/\S*)(?C2)(?= )', [None, [OUT_(r'\S*\.(?:png|css)')]], ['GET /a.png HTTP PUT /b/c HTTP', 'GET /x.css '], [1]),
 ('byte range, IPv4 part', r'(?<!\d)(?:\d{1,3}&~0\d+&~(?:2[6-9]\d|25[6-9]|[3-9]\d\d))(?!\d)', [], r'(?<!\d)(\d{1,3})(?C1)(?!\d)', F(OUT_(r'0\d+'), OUT_(r'(?:2[6-9]\d|25[6-9]|[3-9]\d\d)')), ['256 255', '01 999 0'], []),
 ('counted repeat of an `&`', r'(?:(?:[0-9a-f]{2}&~00):){5}[0-9a-f]{2}', [], r'(?:([0-9a-f]{2})(?C1):){5}[0-9a-f]{2}', F(OUT_('00')), ['00:11:22:33:44:55:66', 'aa:00:22:33:44:55'], []),
 ('unbounded repeat of an `&`', r'(?:(?:\w+&~(?:password|secret))=\w+;?)+', [], r'(?:(\w+)(?C1)=\w+;?)+', F(OUT_('(?:password|secret)')), ['a=1;password=2;b=3', 'user=me;id=7'], []),
 ('caseless, -i', r'\b(?:[a-z]+&~(?:select|from|where)&.*o.*)\b', ['-i'], r'\b([a-z]+)(?C1)\b', F(OUT_('(?:select|from|where)'), IN('.*o.*')), ['SELECT foo FROM bar', 'WHERE Col'], []),
 ('caseless part inside a filter', r'(?:[A-Za-z-]+&(?i:x-).*): \w+', [], r'([A-Za-z-]+)(?C1): \w+', F(IN('(?i:x-).*')), ['X-Id: 7', 'Host: a'], []),
 ('alternation of chains', r'(?:\d+&~0.+)|(?:0x[0-9a-f]+&.{3,10})', [], r'(?:(\d+)(?C1)|(0x[0-9a-f]+)(?C2))', [[OUT_('0.+')], [IN('.{3,10}')]], ['007 0x1f', '0x 12'], []),
 ('literal alternation as the left side', r'(?:cat|category|cats|dog)&~cat', [], r'(cat|category|cats|dog)(?C1)', F(OUT_('cat')), ['cat category', 'cats', 'cat'], []),
 ('lazy left side, length filter', r'<(?:.+?&.{3,})>', [], r'<(.+?)(?C1)>', F(IN('.{3,}')), ['<a> <bcd>', '<ab>'], []),
 ('least and greatest length', r'(?<![\w.])(?:[\w.]+@[\w.]+&.{6,20})(?![\w.])', [], r'(?<![\w.])([\w.]+@[\w.]+)(?C1)(?![\w.])', F(IN('.{6,20}')), ['a@b.c me@site.org', 'x@y.z'], []),
 ('needed byte far from the start', r'(?:[a-z0-9]+:[a-z0-9:]+&.*z.*)#', [], r'([a-z0-9]+:[a-z0-9:]+)(?C1)#', F(IN('.*z.*')), ['ab:cd# ab:cz#', 'ab:cd#'], []),
 ('text after the `&`', r'(?:[a-z]+&~.*ing)\.', [], r'([a-z]+)(?C1)\.', F(OUT_('.*ing')), ['running. ran.', 'sing.'], []),
 ('can match empty', r'x(?:\d*&(?:\d\d)*)y', [], r'x(\d*)(?C1)y', F(IN(r'(?:\d\d)*')), ['x1y x12y', 'xy'], []),
 ('\\G beside an `&`', r'\G(?:\d+&~13),?', [], r'\G(\d+)(?C1),?', F(OUT_('13')), ['12,13', 'a1'], []),
 ('UTF-8 letters', r'(?<![а-я])(?:[а-я]+&~(?:и|или))(?![а-я])', ['-e', 'utf8'], r'(?<![а-я])([а-я]+)(?C1)(?![а-я])', F(OUT_('(?:и|или)')), ['или да', 'и нет'], []),
 ('UTF-8, caseless, a length in characters', r'(?:[a-zé]{2,6}&.*é.*)', ['-e', 'utf8', '-i'], r'([a-zé]{2,6})(?C1)', F(IN('.*é.*')), ['ab CAFÉS', 'cafe'], []),
 ('no text at all', r'(?:\d{4}&.{5})', [], r'(\d{4})(?C1)', F(IN('.{5}')), ['12345', ''], []),
]

def oracle(host, chains, opts, own, subj):
    """The first match and the pattern's groups by libpcre2; group numbers of `host`, `own` the ones the pattern has too."""
    flags = G.MATCHES_ALL | (0x00000008 if '-i' in opts else 0) | (0x00080000 if 'utf8' in opts else 0)          # PCRE2_CASELESS, PCRE2_UTF: for the filters too
    codes = [c and [(n, p2cb.Code(p, flags)) for n, p in c] for c in chains]
    def callout(blk):
        g = blk.callout_number; ov = blk.offset_vector
        t = ctypes.string_at(blk.subject, blk.subject_length)[ov[2 * g]:ov[2 * g + 1]]
        return int(any((c.match(t, 0, G.MATCH_WHOLE)[0] > 0) == n for n, c in codes[g - 1]))
    rc, ov = p2cb.Code(host, flags).match(subj.encode(), 0, 0, callout)
    return None if rc <= 0 else [tuple(ov[0])] + [tuple(ov[g]) for g in own]

MAIN = '''
#include <stdio.h>
#include <string.h>
int main(int c, char **v) {
    ptrdiff_t g[RX_NCAPS][2]; (void)c;
    int rc = rx_search((const unsigned char *)v[1], strlen(v[1]), 0, g);
    printf("%d", rc);
    if (rc == 1) for (int i = 0; i < RX_NCAPS; i++) printf(" %td,%td", g[i][0], g[i][1]);
    return 0; }
'''

def main():
    bad, out = 0, []
    for i, (kind, pat, opts, host, chains, subs, own) in enumerate(ROWS):
        c, x = f'{WD}/mix{i}.c', f'{WD}/mix{i}'
        a = ['-p', 'rx', '-o', c, '--features', 'all,bool-ops', *opts, '--pattern', pat]
        r = subprocess.run([BIN, *a], capture_output=True, text=True)
        if r.returncode: print('REFUSED', kind, pat, r.stderr.strip()[:150]); bad += 1; continue
        open(c, 'a').write(MAIN)
        subprocess.run(['gcc', '-O1', '-w', '-o', x, c], check=True)
        src = open(c).read()
        st = {m.group(1): m.group(2) for m in re.finditer(r'#define RX_(DFA_SCAN|DFA_TABLE|DFA_PREFILTER|NCAPS|REQ_BYTE) "?([\w-]+)"?', src)}
        ans = []
        for s in subs:
            got = subprocess.run([x, s], capture_output=True, text=True).stdout.split()
            mine = [tuple(map(int, g.split(','))) for g in got[1:]] if got[0] == '1' else None
            if got[0] not in '01' or (mine and len(mine) != 1 + len(own)): print('ODD', kind, got); bad += 1; continue
            if host:
                want = oracle(host, chains, opts, own, s)
                if want != mine: print('DIFFER', kind, pat, repr(s), 'libpcre2', want, 'pcrec', mine, got); bad += 1
            ans.append(f'{s!r} -> ' + ('none' if not mine else ' '.join('%d,%d' % t for t in mine)))
        out.append('\t'.join([kind, pat, ' '.join(opts), '; '.join(ans), st.get('DFA_SCAN', '-'), st.get('DFA_TABLE', '-'), str(len(src)), 'libpcre2' if host else 'by hand']))
    open(OUT, 'w').write('#kind\tpattern\toptions\tanswers\tscan\ttable\tbytes of C\tanswer checked by\n' + '\n'.join(out) + '\n')
    print(len(out), 'rows compiled and run,', bad, 'bad')
if __name__ == '__main__': main()
