#!/usr/bin/env python3
"""tests/codegen/table_stamp_check.py PCREC ROOT | --decls N FILE... --
<PREFIX>_DFA_TABLE against
the transition tables in the artifact's text (K233; match_api.md section
6.3.4 paragraphs 7 to 9), run by run_dfa_stamps.sh.

The value is derived here from the emitted DECLARATIONS alone, for every
stamped prefix of the artifact (a compound's parts each carry their own stamp),
and compared with the `#define`. A machine is seen by its table
(`<p>_<machine>_next_state[`, `<p>_<fn>_f_nxt[` / `_r_nxt[` of the character
walk) or, where the uniform fold dropped the table, by its state typedef; the
cell or state type gives the encoding. The find-all retry machine is not the
scan's (paragraph 7) and is skipped.

This is the suite's one reader of the stamp. Two forms. `PCREC ROOT` compiles
two populations: the named witnesses, with the expected value written here, and
the corpus patterns that hold `(*UCP)`, at `-e utf8`, where the character walk
lives. `--decls N FILE...` reads what run_dfa_stamps.sh's corpus sweep wrote, one
`@@ pattern` block per artifact with a DFA scan holding its stamp and table
declaration lines; N is how many the sweep counted, and both "none" and a
table-carrying value must occur."""
import concurrent.futures as cf
import glob
import os
import re
import subprocess
import sys

DECLS = sys.argv[1] == '--decls'
PCREC, ROOT = (None, None) if DECLS else (sys.argv[1], sys.argv[2])
UTF8 = ('-e', 'utf8')
# pattern, extra options, stamped prefix, RX_DFA_SCAN, table value, folds
WITNESSES = [
    (r'(*UCP)x\B', UTF8, 'RX', 'char-step', 'indexed', '0'),
    (r'(*UCP)(?:x\B)?', UTF8, 'RX', 'char-step', 'indexed', '0'),
    (r'a(b|c)+d', UTF8 + ('--no-captures',), 'RX', 'unanchored', 'premultiplied', None),
    (r'^abc', UTF8, 'RX', 'attempt', 'none', '0'),
    (r'^x|a$(?=\n)', (), 'RX__Q', 'rev-end', 'indexed', '0'),
    (r'^x|a$(?=\n)', (), 'RX__F', 'attempt', 'none', '0'),
]
CHARSTEP_FLOOR = 20   # 25 of the corpus on 2026-12-23
bad = []


def compiled(pat, args):
    r = subprocess.run([PCREC, '-p', 'rx', '--features', 'all', *args, '-o', '-',
                        '--pattern', pat], capture_output=True, timeout=60)
    return r.returncode, r.stdout.decode('latin-1'), r.stderr.decode('latin-1')


def stamps(text, macro):
    return dict(re.findall(r'^#define (RX(?:__[A-Z0-9]+)?)_%s "?([^"\n]*)"?$' % macro, text, re.M))


def implied(text, up):
    p, forms = re.escape(up.lower()), {}
    for typ, m in re.findall(r'^typedef (int|unsigned) %s_([a-z]+)_state;$' % p, text, re.M):
        forms[m] = 'premultiplied' if typ == 'unsigned' else 'indexed'
    for typ, m in re.findall(r'^ *static const (unsigned )?short %s_([a-z]+)_next_state\[' % p, text, re.M):
        forms[m] = 'premultiplied' if typ else 'indexed'
    for m in re.findall(r'^ *static const [a-z ]+ %s_((?:search|prefilter)_[fr])_nxt\[' % p, text, re.M):
        forms[m] = 'indexed'
    forms.pop('retry', None)
    vals = set(forms.values())
    return 'none' if not vals else vals.pop() if len(vals) == 1 else 'mixed'


def agree(what, text):
    """Every stamped prefix but a compound's shell; returns how many."""
    n = 0
    for up, said in stamps(text, 'DFA_TABLE').items():
        if said == 'compound':
            continue
        n += 1
        got = implied(text, up)
        if got != said:
            bad.append('%s: %s_DFA_TABLE says "%s", the tables in the text are "%s"' % (what, up, said, got))
    return n


def check_decls(expected, files):
    n = none = 0
    for f in files:
        with open(f, encoding='latin-1', newline='\n') as fh:
            blocks = ('\n' + fh.read()).split('\n@@ ')[1:]
        for block in blocks:
            pat, _, text = block.partition('\n')
            said = stamps(text, 'DFA_TABLE')
            if 'RX' not in said:
                bad.append('%r: no RX_DFA_TABLE on an artifact with a DFA scan' % pat)
            agree(repr(pat), text)
            n += 1
            none += said.get('RX') == 'none'
    if n != expected:
        bad.append('read %d artifacts, the sweep counted %d with a DFA scan' % (n, expected))
    if not 0 < none < n:
        bad.append('%d of %d artifacts have no numeric table: both sides must be populated' % (none, n))
    for b in bad:
        print('TABLE-STAMP ' + b)
    print('table stamp over the corpus: %d DFA scans (%d with no numeric table), %d disagree'
          % (n, none, len(bad)))
    sys.exit(1 if bad else 0)


if DECLS:
    check_decls(int(sys.argv[2]), sys.argv[3:])

for pat, args, up, scan, table, folds in WITNESSES:
    what = '%s %s' % (pat, ' '.join(args))
    rc, text, err = compiled(pat, args)
    if rc:
        bad.append('%s: did not compile: %s' % (what, err.strip()[:200]))
        continue
    agree(what, text)
    got = [stamps(text, m).get(up) for m in ('DFA_SCAN', 'DFA_TABLE', 'DFA_UNIFORM_FOLDS')]
    if got[:2] != [scan, table] or (folds is not None and got[2] != folds):
        bad.append('%s: %s stamps scan/table/folds %s, expected %s' % (what, up, got, [scan, table, folds]))

pats = set()
for f in glob.glob(os.path.join(ROOT, 'tests', '**', '*.rxt'), recursive=True):
    with open(f, 'rb') as fh:
        pats |= {l[8:].rstrip(b'\n') for l in fh if l.startswith(b'pattern ') and b'(*UCP)' in l}
walks = checked = 0
with cf.ThreadPoolExecutor(int(os.environ.get('PROCS') or 2)) as ex:
    pats = sorted(pats)
    for pat, (rc, text, _) in zip(pats, ex.map(lambda p: compiled(p, UTF8), pats)):
        if rc:
            continue
        checked += agree(repr(pat), text)
        walks += stamps(text, 'DFA_SCAN').get('RX') == 'char-step'
if walks < CHARSTEP_FLOOR:
    bad.append('only %d corpus patterns take the character walk at -e utf8 (floor %d)' % (walks, CHARSTEP_FLOOR))
for b in bad:
    print('TABLE-STAMP ' + b)
print('table stamp: %d witnesses, %d scans of %d (*UCP) corpus patterns at -e utf8 (%d character walks), %d disagree'
      % (len(WITNESSES), checked, len(pats), walks, len(bad)))
sys.exit(1 if bad else 0)
