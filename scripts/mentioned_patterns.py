#!/usr/bin/env python3
"""mentioned_patterns.py TRANSCRIPT TREE... -- the patterns a manager's messages
mention that no corpus holds (the owner, 2026-12-27: add every pattern
mentioned). Reads a session transcript (.jsonl), takes each `backticked` piece
of the assistant's own text (not a subagent's) that looks like a pattern, and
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

# code, paths, commands and prose pieces
NOT_PATTERN = re.compile(r'^-|^[\w./-]+$|\.(c|h|md|py|sh|tsv|rxt|def)\b|--|==|[a-z_]{3,}\(|_[A-Z]|\bmake |\bgit '
                         r'|scripts/|&&|; |^#|^\[[A-Z]|=\s|^<|\$\(|^/|::|->')
PATTERN = re.compile(r'\\[a-zA-Z0-9.$]|\(\?|\[[^\]]+\]|[)\]\w][*+?](?!\w*=)|\{\d|^\^|\$$|\w\|\w')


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
                for m in re.findall(r'(?<!`)`([^`\n]+)`(?!`)', b['text']):
                    c = m.replace('\\|', '|')     # a `|` inside a Markdown table
                    if len(c) <= 90 and not NOT_PATTERN.search(c) and PATTERN.search(c):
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
                say('`held+` is in a corpus, `x{2,3}y` is not, nor `y{2,1}` nor `p\\|q`; `make test`, `src/a.c`, `word`'),
                say('`side+` is a subagent\'s', isSidechain=True),
                say('`user+` is the user\'s', type='user'),
                'not json']) + '\n')
        got = report(pcrec, t, [d])
    names = [p for _, p, _ in got]
    want = ['x{2,3}y', 'p|q', 'y{2,1}']
    ok = (names == want and [w == '' for _, _, w in got] == [True, True, False]
          and all(date == '2026-01-02' for date, _, _ in got))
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
