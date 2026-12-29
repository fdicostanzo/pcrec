#!/usr/bin/env python3
"""mentioned_patterns.py TRANSCRIPT TREE... -- the patterns a manager's messages
mention that no corpus holds (the owner, 2026-12-27: add every pattern
mentioned). Reads a session transcript (.jsonl), takes each `backticked` piece
and each line of an untagged (or text) fenced block of the assistant's own text
(not a subagent's) that looks like a pattern, and
drops those that are a whole pattern of some `.rxt` under a TREE's tests/.
Prints the date first mentioned, the pattern, and pcrec's refusal where it
does not compile (byte and utf8). Report only: it adds nothing.

  --pcrec BIN   the binary that lists corpora and compiles (default: build/pcrec)
  --selftest    run on a small made-up transcript and tree

"Looks like a pattern" is a heuristic: expect some noise, and a pattern written
without any metacharacter (`abc`) is not seen."""
import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import emit_sweep  # noqa: E402

# Code, paths, commands and prose pieces. Each is a shape of the WHOLE piece (or
# of a space-delimited word of it) where it can be: a fragment test once dropped
# `a.b`, `[A-Z]+`, `foo(bar)+`, `(?::a)` and `a(?==)` (review r406, B-1).
NOT_PATTERN = re.compile(
    r'^-{1,2}\w|\s--?\w'                                        # an option
    r'|^[\w-]*$'                                                # a word
    r'|^[\w.-]*/[\w./-]*$|^v?\d+(\.\d+)+$'                      # a path, a version
    r'|^[\w./*-]*[\w*-]\.(c|h|md|py|sh|tsv|rxt|def)(:[\d-]+)?$' # a file
    r'|^[A-Za-z_]{3,}\((?!\?)[^()]*\)$'                         # a call
    r'|^\w*_[A-Z]\w*$'                                          # a macro
    r'|^\[[A-Z]{2,}[A-Z0-9._:-]*\]$'                            # a plan tag
    r'|^(make|git) |\bscripts/|&&|; |^#|^<\w|(^|\s)\$\(|^/[a-z-]+( |$)'         # a command
    r'|\s==|==\s|^\w+==\S|^[\w./-]+::\w+|\s->|->\s|^\w+->\w|^[\w.]+\s*=\s')  # code
PATTERN = re.compile(r'\\[a-zA-Z0-9.$]|\(\?|\[[^\]]+\]|[)\]\w.][*+?](?!\w*=)|\{,?\d|^\^|\$$|\w\|\w|\)\|'
                     r'|(?<!\w)\w\.\w(?!\w)|\\[|()\[\]*+?{}^]|\(\*|^\(.*\)')
CODE_FENCE = ('sh', 'bash', 'shell', 'console', 'c', 'python', 'py', 'diff', 'json', 'make')


def pieces(text):
    """Candidate pieces of one message: each `backticked` piece outside a fence,
    and each line (cut at runs of two spaces) of a fence that is not tagged as code."""
    fence = None
    for line in text.split('\n'):
        st = line.strip()
        if st.startswith('```'):
            fence = None if fence is not None else st[3:].strip().lower()
        elif fence is None:
            for m in re.findall(r'(?<!`)`([^`\n]+)`(?!`)', line):
                # inside a Markdown table a `|` of the pattern is written `\|`
                yield m.replace('\\|', '|') if st.startswith('|') else m
        elif fence not in CODE_FENCE:
            yield from re.split(r'\s{2,}', st.strip('`'))


def mentioned(transcript):
    """{pattern: date first mentioned}."""
    seen = {}
    with open(transcript, encoding='utf-8', errors='replace') as f:
        for line in f:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get('type') != 'assistant' or d.get('isSidechain'):
                continue
            content = d.get('message', {}).get('content')
            for b in content if isinstance(content, list) else []:
                if not (isinstance(b, dict) and b.get('type') == 'text'):
                    continue
                for c in pieces(b['text']):
                    if c and len(c) <= 90 and not NOT_PATTERN.search(c) and PATTERN.search(c):
                        seen.setdefault(c, d.get('timestamp', '')[:10])
    return seen


def refusal(pcrec, pattern):
    """'' when it compiles under byte or utf8, else the message's start."""
    err = ''
    for enc in ([], ['-e', 'utf8']):
        try:
            r = subprocess.run([pcrec, '-p', 'rx', '--features', 'all', *enc, '-o', '-', '--pattern', pattern],
                               capture_output=True, timeout=60)
        except subprocess.TimeoutExpired:
            return 'no answer in 60 s'
        if r.returncode == 0:
            return ''
        err = r.stderr.decode(errors='replace').strip()[:90]
    return err


def report(pcrec, transcript, trees):
    """[(date, pattern, refusal)], the compiling ones first."""
    held = set()
    for tree in trees:
        for _, row in emit_sweep.corpus_rows(pcrec, tree, 60):
            held.add(emit_sweep.decode_escape(row['pattern']))
    seen = mentioned(transcript)
    new = [p for p in seen if p.encode() not in held]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        rows = [(seen[p], p, why) for p, why in zip(new, pool.map(lambda p: refusal(pcrec, p), new))]
    return sorted(rows, key=lambda r: r[2] != '')


def selftest(pcrec):
    def say(text, **kw):
        return json.dumps(dict({'type': 'assistant', 'timestamp': '2026-01-02T03:04:05Z',
                                'message': {'content': [{'type': 'text', 'text': text}]}}, **kw))

    tmp = os.environ.get('PCREC_TMPDIR') or '/var/tmp/pcrec-%d' % os.getuid()
    os.makedirs(tmp, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=tmp) as d:
        os.mkdir(os.path.join(d, 'tests'))
        with open(os.path.join(d, 'tests', 'held.rxt'), 'w') as f:
            f.write('pattern held+\nm "held" 0 4\n')
        t = os.path.join(d, 't.jsonl')
        with open(t, 'w') as f:
            f.write('\n'.join([
                say('`held+` is in a corpus, `x{2,3}y` is not, nor `y{2,1}`; `make test`, `src/a.c`, `word`, `main()`,'
                    ' `[REQ-BYTE]`, `RX_MAX_N`, `a->b`, `x = 1`'),
                say('| table | `p\\|q` |\nprose `lit\\|pipe`'),
                say('`[A-Za-z0-9]\\b`, `a.b`, `.*x`, `(a)|(b)`, `x{,3}`, `a\\.c`, `foo(bar)+`, `abc(?=d)`, `(?::a)`, `a(?==)`'),
                say('```\nfen+ced   fen?ced2\n```\n```sh\nsh+ell\n```'),
                say('`side+` is a subagent\'s', isSidechain=True),
                say('`user+` is the user\'s', type='user'),
                'not json']) + '\n')
        got = report(pcrec, t, [d])
    names = {p: why == '' for _, p, why in got}
    want = ['x{2,3}y', 'y{2,1}', 'p|q', 'lit\\|pipe', '[A-Za-z0-9]\\b', 'a.b', '.*x', '(a)|(b)', 'x{,3}', 'a\\.c',
            'foo(bar)+', 'abc(?=d)', '(?::a)', 'a(?==)', 'fen+ced', 'fen?ced2']
    ok = (sorted(names) == sorted(want) and [p for p in names if not names[p]] == ['y{2,1}']
          and got[-1][1] == 'y{2,1}' and all(date == '2026-01-02' for date, _, _ in got))
    print('mentioned_patterns selftest: %s' % ('PASS' if ok else 'FAIL, got %r' % got))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--pcrec', default=os.path.join(HERE, '..', 'build', 'pcrec'))
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('transcript', nargs='?')
    ap.add_argument('trees', nargs='*')
    a = ap.parse_args()
    if a.selftest:
        return selftest(a.pcrec)
    if not a.transcript or not a.trees:
        ap.error('a transcript and at least one tree')
    rows = report(a.pcrec, a.transcript, a.trees)
    for date, p, why in rows:
        print(date, repr(p), '   ## ' + why if why else '')
    print('%d mentioned pattern(s) in no corpus' % len(rows))
    return 0


if __name__ == '__main__':
    sys.exit(main())
