#!/bin/bash
# Spec-first tests of module bool-ops (`&`, `&~`): docs/spec/pattern_language.md
# 7.13.  Compiles each pattern of cases.tsv once, runs its subjects and compares
# with the expected answers, which were written without looking at pcrec's.
#
# `make test-bool-ops-d27`. Written by a spec-first author (D27, lane andd27, 2026-12-23) who read
# neither src/ nor tests/; lane bool7dfix wired it and changed what review r309 ruled.
#
# Environment: PCREC (build/pcrec), CC (gcc), GENCFLAGS (-O1), SANFLAGS, JOBS (cores),
#              CASES (cases.tsv beside this file), PCREC_TMPDIR (scratch).
# Output: one PASS/FAIL line per pattern, in file order whatever JOBS is, the
# failing cases under it, then the count line.  Exit 1 on any failure, on a
# count that is not the pinned one (PINNED below) and on a worker that dies.
#
# The columns of cases.tsv: pattern (raw text), options, mode, subject
# (\n \t \\ \xHH), expected, the sentence that decides it.  The modes:
#   search[@K]  <p>_search from K:        "start,end" or "-"
#   all         <p>_next to the end:      spans, or "-"; <p>_next_n must agree
#   match@K     <p>_match at K:           the length, or "-"; _match_caps must agree
#   MODE/r      the same, or the refusal that names the atomic group or the
#               possessive quantifier (7.13p4)
#   stamp       NAME=VALUE or NAME!=VALUE in the artifact
#   refuse      "OFFSET REGEX": exit 1, no file, the message; OFFSET * is any
set -u
here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd) || exit 1
. "$here/../../scripts/tmpdir.sh"
. "$here/../lib/timeout_bin.sh"
export TIMEOUT_BIN SANFLAGS="${SANFLAGS:-}"
export PCREC="${PCREC:-$here/../../build/pcrec}" CC="${CC:-gcc}" GENCFLAGS="${GENCFLAGS--O1}"
export JOBS="${JOBS:-$(nproc)}" CASES="${CASES:-$here/cases.tsv}"
exec python3 -I - <<'EOF'
import concurrent.futures as cf
import os
import re
import shlex
import subprocess
import sys
import tempfile

DRIVER = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "m.c"
static int hex(int c) { return c <= '9' ? c - '0' : c - 'a' + 10; }
static void bad(const char *what, long v) { printf("BAD %s %ld\n", what, v); }
int main(void)
{
    static char line[1 << 16];
    while (fgets(line, sizeof line, stdin)) {
        char mode = line[0];
        char *h;
        size_t k = strtoul(line + 1, &h, 10), n = 0, m;
        h++;
        m = strcspn(h, "\n") / 2;
        unsigned char *s = malloc(m ? m : 1);       /* exact size: a sanitizer sees an overread */
        for (; n < m; n++) s[n] = (unsigned char)(hex(h[2 * n]) * 16 + hex(h[2 * n + 1]));
        ptrdiff_t caps[RX_NCAPS][2], two[3 * RX_NCAPS][2];
        if (mode == 's') {
            int r = rx_search(s, n, k, caps), q = rx_search(s, n, k, NULL);
            if (r != q) bad("search with NULL caps", q);
            else if (r == 1) printf("%td,%td\n", caps[0][0], caps[0][1]);
            else if (r == 0) puts("-");
            else bad("search", r);
        } else if (mode == 'm') {
            rx_ctx c;
            memset(&c, 0, sizeof c);
            c.subject = s; c.len = n; c.pos = k;
            ptrdiff_t r = rx_match(&c), q = rx_match_caps(&c, caps);
            if (r != q || (r >= 0 && (caps[0][0] != (ptrdiff_t)k || caps[0][1] != (ptrdiff_t)k + r)))
                bad("match_caps", (long)q);
            else if (r >= 0) printf("%td\n", r);
            else if (r == -1) puts("-");
            else bad("match", (long)r);
        } else {
            rx_iter it = RX_ITER_INIT(s, n), jt = RX_ITER_INIT(s, n);
            size_t have = 0, at = 0, count = 0, limit = 2 * n + 4;
            int differ = 0;
            while (count <= limit && rx_next(&it, caps)) {
                if (at == have) { have = rx_next_n(&jt, two, 3); at = 0; }
                if (at == have || two[at * RX_NCAPS][0] != caps[0][0] || two[at * RX_NCAPS][1] != caps[0][1]) differ = 1;
                at++;
                printf(count++ ? " %td,%td" : "%td,%td", caps[0][0], caps[0][1]);
            }
            if (count > limit) printf(" BAD endless");
            else if (it.rc) printf(" BAD rc %d", (int)it.rc);
            if (differ || at != have || rx_next_n(&jt, two, 3)) printf(" BAD next_n differs");
            puts(count ? "" : "-");
        }
        free(s);
    }
    return 0;
}
'''


PINNED = (306, 1636)      # patterns, cases of the committed cases.tsv


def unesc(t):
    return re.sub(rb'\\(x[0-9a-f]{2}|.)', lambda m: bytes([int(m[1][1:], 16)]) if len(m[1]) == 3 else
                  {b'n': b'\n', b't': b'\t', b'\\': b'\\'}[m[1]], os.fsencode(t))


def run(cmd, **kw):
    return subprocess.run([os.environ['TIMEOUT_BIN'], '120'] + cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)


def one(pat, opts, cases):
    """The failures of one pattern: a list of lines."""
    with tempfile.TemporaryDirectory(dir=os.environ.get('PCREC_TMPDIR') or None) as d:
        out = os.path.join(d, 'm.c')
        p = run([os.environ['PCREC']] + shlex.split(opts) +
                ([] if '--emit-ir' in opts else ['-o', out]) + ['--pattern', pat], stdin=subprocess.DEVNULL)
        msg = os.fsdecode(p.stderr).strip()
        if p.returncode not in (0, 1):
            return ['pcrec exits %d: %s' % (p.returncode, msg)]
        refusals = [c for c in cases if c[2] == 'refuse']
        if refusals:
            fails = []
            for c in refusals:
                off, rx = c[4].split(' ', 1)
                at = re.search(r'offset (\d+)', msg)
                if p.returncode == 0:
                    fails.append('compiled; expected the refusal /%s/' % rx)
                elif os.path.exists(out):
                    fails.append('refused, and wrote a file')
                elif not re.match(r'(?s)(?=.*(?:%s))' % rx if not rx.startswith('(?') else '(?s)' + rx, msg):
                    fails.append('expected /%s/, got: %s' % (rx, msg))
                elif off != '*' and (not at or at[1] != off):
                    fails.append('expected offset %s, got: %s' % (off, msg))
            return fails
        if p.returncode:
            if all(c[2].endswith('/r') for c in cases) and re.search('atomic group|possessive quantifier', msg):
                return []
            return ['refused: ' + msg]
        fails, asks = [], []
        text = open(out, errors='replace').read() + open(out[:-1] + 'h', errors='replace').read()
        for c in cases:
            if c[2] == 'stamp':
                name, op, val = re.fullmatch(r'(\w+)(!?=)(.*)', c[4]).groups()
                m = re.search(r'(?m)^#define %s +"?([^"\n]*)' % name, text)
                if not m or (m[1].strip() == val) != (op == '='):
                    fails.append('expected %s, got %s' % (c[4], m and m[1]))
            else:
                asks.append(c)
        if asks:
            open(os.path.join(d, 'd.c'), 'w').write(DRIVER)
            exe = os.path.join(d, 'd')
            p = run(shlex.split(os.environ['CC']) + shlex.split(os.environ['GENCFLAGS']) +
                    shlex.split(os.environ['SANFLAGS']) +
                    ['-I', d, '-o', exe, os.path.join(d, 'd.c')], stdin=subprocess.DEVNULL)
            if p.returncode:
                return fails + ['the C compiler exits %d: %s' % (p.returncode, os.fsdecode(p.stderr)[:600])]
            lines = ''
            for c in asks:
                mode, _, k = c[2].removesuffix('/r').partition('@')
                lines += '%s%s %s\n' % (mode[0], k or 0, unesc(c[3]).hex())
            p = run([exe], input=lines.encode())
            got = os.fsdecode(p.stdout).splitlines()
            if p.returncode or len(got) != len(asks):
                fails.append('the program exits %d with %d of %d answers: %s'
                             % (p.returncode, len(got), len(asks), os.fsdecode(p.stderr)[:600]))
            for c, g in zip(asks, got):
                if g.strip() != c[4]:
                    fails.append('%s on "%s": expected %s, got %s   [%s]' % (c[2], c[3], c[4], g.strip(), c[5]))
        return fails


def main():
    groups = {}
    with open(os.environ['CASES'], encoding='utf8', errors='surrogateescape') as f:
        for line in f:
            if not line.startswith('#pattern\t') and line != '\n':
                c = line.rstrip('\n').split('\t')
                if len(c) != 6:
                    sys.exit('bad line in the cases file: %r' % line)
                groups.setdefault((c[0], c[1]), []).append(c)
    ran = bad = cases = 0
    sys.stdout.reconfigure(encoding='utf8', errors='backslashreplace')
    with cf.ThreadPoolExecutor(max(1, int(os.environ['JOBS']))) as ex:
        futures = [(k, v, ex.submit(one, *k, v)) for k, v in groups.items()]
        for (pat, opts), v, fu in futures:
            try:
                fails = fu.result()
            except BaseException as e:
                fails = ['the worker died: %r' % e]
            ran += 1
            cases += len(v)
            bad += bool(fails)
            print('%s: %s   {%s} %d cases' % ('FAIL' if fails else 'PASS', pat, opts, len(v)))
            for x in fails:
                print('    ' + x)
            sys.stdout.flush()
    print('bool_ops_d27: %d patterns, %d cases, %d patterns failed' % (ran, cases, bad))
    short = (ran, cases) != PINNED and os.path.basename(os.environ['CASES']) == 'cases.tsv'
    if short:
        print('FAIL: bool_ops_d27: %d patterns and %d cases, pinned %d and %d' % ((ran, cases) + PINNED))
    sys.exit(1 if bad or short or not cases or ran != len(groups) else 0)


main()
EOF
