#!/usr/bin/env python3
"""tests/core/scan_asks_check.py -- [CHOICE-TIES] every reader of "what does the scan prove" is shown to read it.

src/gen/scan_asks.def is the list of the readers (`pcrec_scan_says`, src/gen/emit_dfa.c). For each one a pattern is
given here with the TRUTH written by hand, and three compiles are compared (`build/pcrec-harness`, whose
`--harness=scan-ask=READER:yes|no` gives that one reader an answer):
  plain    what the compiler does;
  truth    the reader is given the hand-written truth: the output must be the plain one, byte for byte;
  wrong    the reader is given the other answer: the output must hold the witness's line, which plain does not.
So a reader that stopped asking, one that asks another question, and an answer that is no longer the truth are
each red. A reader without a witness is red, and a witness that names no reader is red: a new row of the .def
owes its witness. NEITHER compile is run on a text: a wrong answer makes a wrong matcher on purpose.
WHAT IT CANNOT SEE: a place that reads the machine's erasures or `fit.prefilter_collapsed` for itself and never
became a reader; [scan-raw] below lists the few that may, by file and count, and any other is red.
  scan_asks_check.py TREE   (PCREC: the sibling pcrec-harness is run, default TREE/build)"""
import os, re, subprocess, sys

TREE = sys.argv[1]
H = os.environ.get('PCREC', os.path.join(TREE, 'build', 'pcrec')) + '-harness'
COLL = '-fprefilter-collapse'
SPLIT = r"FINISH rows disagree with the window"   # the two halves of one boundary, one of them lied to
# reader: (truth, pattern, options, a line only the wrong answer writes)
WITNESS = {
    'vm-window':        [('no', '(?>(ab)|a)c$', [], SPLIT), ('yes', '(a)$', ['-fno-vm-free-search'], SPLIT)],
    'projection':       [('no', 'a++a', [], SPLIT), ('yes', '(a|b\\n)$', ['-fno-vm-free-search'], SPLIT)],
    'jump-gstart':      [('yes', r'(?:\Gab|x)(cat)\w{0,3}dog', [], r'RX_REQ_HANDOFF "1"'),
                         ('no', r'(?>\Ga|b)c', [], r'RX_REQ_HANDOFF "none"')],
    'jump':             [('yes', '(ab){3}@', [COLL], r'RX_REQ_HANDOFF "0"'),
                         ('no', 'z(?=(a))', [], r'RX_REQ_HANDOFF "none"')],
    'one-attempt':      [('yes', '^(a|ab){3}@', [COLL], r'RX_REQ_WHY "one-attempt"'),
                         ('no', '^(a+)+@', [], r'RX_REQ_WHY "emitted"'),
                         # a wider span, no count loosened: "is the span wider" answers otherwise
                         ('no', '^(?>(ab)|a)c', [], r'RX_REQ_WHY "emitted"')],
    'end-marks':        [('no', '(?>(a)|b\\n?)$', ['--emit-ir'], r'^rev-end-form\toverflow')],
    'size-retry':       [('no', '(a{1,40}b){420}', [], r"note: the emitted-size cap forced a smaller artifact: dropped"),
                         # the same with a wider span (the lookahead)
                         ('no', '(a{1,40}b){420}(?=(c))', [], r"note: the emitted-size cap forced a smaller artifact: dropped")],
    'size-warning':     [('no', '(a)b', ['--warn-emit-bytes=1'], r'prefilter language count-collapsed'),
                         ('yes', '(ab){3}@', [COLL, '--warn-emit-bytes=1'], r'prefilter language exact'),
                         ('no', '(?>(ab)|a)c', ['--warn-emit-bytes=1'], r'prefilter language count-collapsed')],
    'dominated':        [('yes', '(a)$', ['-fno-vm-free-search'], r'RX_REQ_WHY "emitted"'), ('no', 'z(?=(a))', [], r'RX_REQ_WHY "dominated"')],
    # a split told its machine is inexact is the guard's internal error
    'split-search':     [('yes', '(a)$', [], r'runs a scan that accepts more than the pattern')],
    'listing-span':     [('no', '(?>ab|a)c', ['--emit-facts'], r'^byte\tprefilter\tmatch\tyes\texact'),
                         ('yes', '(a)b', ['--emit-ir'], r'^prefilter-span\twider')],
    'listing-needs':    [('no', 'z(?=(a))', ['--emit-facts'], r'^byte\tprefilter\twider\tyes\texact'),
                         # the loop leaves after one `ab`, though another way round holds two
                         ('no', '(ab){2}?c', [COLL, '--emit-facts'], r'^byte\tprefilter\twider\tyes\tloosened'),
                         # no run is stated: the byte `a` alone is what the scan does not need
                         ('no', '(?=(a))[ax].*y', ['--emit-facts'], r'^byte\tprefilter\twider\tyes\texact'),
                         ('yes', '(?>ab|a)c', ['--emit-ir'], r'^prefilter-refuses\tno')],
    'listing-loosened': [('no', '(?>ab|a)c', ['--emit-ir'], r'^prefilter\tyes-collapsed'),
                         ('yes', '(ab){3}@', [COLL, '--emit-facts'], r'^byte\tprefilter\twider\tno\texact')],
}
# [scan-raw] the raw records' uses outside the accessor: file -> (uses of `fit.prefilter_collapsed`, of `nfa.erased`)
RAW = {
    'src/core/compile.c': (1, 3),     # the write; the marked machines, built beside the search's
    'src/gen/emit_dfa.c': (2, 3),     # the accessor's three answers; the trace build's compare of the two
    'src/gen/emit_vm.c':  (0, 1),     # the stamp RX_VM_PREFILTER_LANG, off the machine itself
    'src/gen/lmwalk.c':   (0, 1),     # the landmark walk's own cut of the pattern
    'src/gen/known.c':    (0, 1),     # cover's C4: a DFA finisher's own NFA, where SPAN is yes by routing
    'src/opt/mark_finish.c': (0, 1),  # a finish's own NFA, which no scan reads: an approximation declines the finish
}
npass = nfail = 0


def say(ok, msg):
    global npass, nfail
    npass += ok
    nfail += not ok
    print(('PASS: ' if ok else 'FAIL: ') + 'scan_asks: ' + msg)


def run(pat, opts, force=None):
    q = [] if any(o.startswith('--emit-') for o in opts) else ['-o', '-']
    a = [H, '-p', 'rx', '--features', 'all'] + ([f'--harness=scan-ask={force}'] if force else []) + opts + q
    r = subprocess.run(a + ['--pattern', pat], capture_output=True, timeout=120)
    return r.returncode, (r.stdout + b'\n' + r.stderr).decode('latin-1')


def main():
    text = open(os.path.join(TREE, 'src/gen/scan_asks.def')).read()
    readers = re.findall(r'^PCREC_SCAN_ASK\(\w+,\s*"([^"]+)",\s*(\w+)\)', text, re.M)
    names = [n for n, _ in readers]
    say(len(names) >= 12 and len(set(names)) == len(names), f'{len(names)} readers read from scan_asks.def, no two of one name')
    say(sorted(names) == sorted(WITNESS), 'every reader has its witness and every witness its reader'
        + ''.join(f'; {n}' for n in sorted(set(names) ^ set(WITNESS))))
    for n in names:
        for truth, pat, opts, line in WITNESS.get(n, []):
            who = f"{n}: '{pat}' {' '.join(opts)}".rstrip()
            wrong = 'no' if truth == 'yes' else 'yes'
            plain, t, w = run(pat, opts), run(pat, opts, f'{n}:{truth}'), run(pat, opts, f'{n}:{wrong}')
            say(plain[0] == 0 and t == plain, f'{who}: the truth is "{truth}" (given it, nothing moves)')
            hit = re.compile(line, re.M)
            say(not hit.search(plain[1]) and bool(hit.search(w[1])), f'{who}: told "{wrong}", it writes /{line}/')
    rc, out = run('a', [], 'no-such-reader:yes')
    say(rc != 0 and 'wants READER:yes' in out, 'an unknown reader is refused')
    got = {}
    for d, _, fs in os.walk(os.path.join(TREE, 'src')):
        for f in fs:
            if not f.endswith(('.c', '.h')):
                continue
            p = os.path.join(d, f)
            src = re.sub(r'/\*.*?\*/', '', open(p, errors='replace').read(), flags=re.S)
            c = (len(re.findall(r'fit\.prefilter_collapsed\b', src)), len(re.findall(r'\bnfa(?:\.|->)erased\b(?!\s*\|?=)', src)))
            rel = os.path.relpath(p, TREE)
            if c != (0, 0) and not rel.startswith('src/ir/'):
                got[rel] = c
    say(got == RAW, f'[scan-raw] the raw records are read where they are declared to be: {got}' + ('' if got == RAW else f', want {RAW}'))
    print(f'checks passed: {npass}\nchecks failed: {nfail}')
    return nfail != 0


sys.exit(main())
