#!/usr/bin/env python3
"""tests/factproof/fact_proof.py [--pin] -- [FACT-PROOF] what pcrec states about a pattern, proved for every text it matches.

`--emit-facts` states what each match must have (a byte, its distance, a run, a length, first bytes, places of groups), and
searches skip text on the strength of it. Each statement is put as a filter: `A&~CLAIM` matches the texts of A the claim is
false for, and when that program is proved to match nothing (the fact `never_matches`, value `empty-machine`) the statement
holds for ALL texts. The method: docs/dev/devmethods/intersection_in_tests.md section 1. Population: every pattern of the
.rxt corpus with its own options (tests/startset/startset_lib.py), the shared set of tests/mixed/ among them.

Per claim: proved; WRONG (some text breaks it), shown with a shortest text and what libpcre2 (else python) says of that text;
too large; cannot be said (why). Beside each proved claim its twins are asked, the same filter for a false fact, one twin for
each bound of the claim that can be wrong on its own (another byte; a distance, a length, a place one off): a claim whose
twins do not all read `some` means a filter that no longer asks that much (some twins are true too: a distance is an upper
bound). Red: any WRONG; a compiler that dies (by signal, sanitizer, or an exit that is no refusal of its own); a claim pcrec
refuses to read; a kind or a total under its floor in floors.tsv; a reason for not asking or not saying with no line there.
`--pin` prints that file's lines from today's counts.

WHAT IT CANNOT JUDGE. The proof is made by pcrec's own parser, NFA and DFA builder: a bug there can answer its own question.
`width` and `never_matches` are read off the NFA the proof starts from; the bytes, first bytes and group places come from
the syntax tree and are judged by another road. A fact that is true but weaker than it could be is not seen. Patterns with a lookaround, `\\b`, a call or a VM construct cannot stand beside
`&` (more than half of the corpus, counted by reason), and under utf8 most facts count bytes where a filter counts characters.
libpcre2's answers over the corpus stay the judge of matches.

Env: PCREC (states the facts and proves them); FACTS_PCREC (another compiler whose facts are judged, PCREC proving);
JOBS (default: the cores this process may use; the output does not depend on it); EVERY=K (one pattern in K, no floors);
ONLY=TEXT (the patterns whose file:line holds TEXT, no floors)."""
import collections, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, 'tests/startset'), os.path.join(ROOT, 'tests/mixed')]
import startset_lib as L, mixed_set as M
ES = M.ES                                          # scripts/emit_sweep.py: the tree's one judge of a compiler's exit (K187)
BIN = os.path.abspath(os.environ.get('PCREC', os.path.join(ROOT, 'build/pcrec')))
FACTS = os.path.abspath(os.environ.get('FACTS_PCREC', BIN))
JOBS = int(os.environ.get('JOBS') or len(os.sched_getaffinity(0)))
EVERY, ONLY = int(os.environ.get('EVERY') or 1), os.environ.get('ONLY', '')
SHOWN = 40                                         # WRONG lines that get a shortest text: a claim written wrongly gives thousands
KINDS = ('byte', 'distance', 'run', 'width', 'first', 'group', 'dead')
X = lambda b: '\\x%02x' % b
CLS = lambda bs: '[' + ''.join(map(X, bs)) + ']'

# ---- the question ----
class Died(Exception):
    """The compiler neither answered nor refused."""

def run(exe, args, pat):
    r = subprocess.run([exe, *args, '--pattern', pat], capture_output=True, timeout=120)
    if ES.compile_verdict(r.returncode, r.stderr) == 'failure':
        raise Died('the compiler died (%s) on %r' % (ES.compile_failure_cause(r.returncode, r.stderr), pat.decode('latin-1')))
    return r

# A setting verb stands only at a pattern's start: it moves before the `^(?:` and `(?:` that a question wraps round it.
VERB = r'(\(\*(?:UTF8?|UCP|CR|LF|CRLF|ANYCRLF|ANY|NUL|NOTEMPTY\w*|NO_\w+|BSR_\w+|LIMIT_\w+=\d+)\))'
LEADING = re.compile(r'^((?:\^\(\?:|\(\?:)*)(%s+)' % VERB)

def ask(pat, args):
    """`empty` (proved: no text), `some`, or `refused: ..`. Asked of `^(?:PAT)` first, the same answer with a smaller machine."""
    a = ask1('^(?:%s)' % pat, args)
    return ask1(pat, args) if a.startswith('refused') and TOO_LARGE.search(a) else a
def ask1(pat, args):
    pat = LEADING.sub(r'\2\1', pat)
    r = run(BIN, [*args, '--no-captures', '--emit-facts'], pat.encode('latin-1'))
    if r.returncode: return 'refused: ' + r.stderr.decode('latin-1').strip().split('\n')[0].replace('pcrec: ', '', 1)
    m = re.search(rb'\tnever_matches\t.*?\t(?:yes|no)\t([\w-]+)\t', r.stdout)
    if not m: raise SystemExit('fact_proof: a listing without a never_matches row for %r' % pat)
    return {b'empty-machine': 'empty', b'no': 'some'}[m.group(1)]
TOO_LARGE = re.compile(r'DFA states|too large|too complex|budget')

def shortest(pat, args):
    """A shortest text of `pat`, by the same question: its length by halving, then each byte by halving the byte set."""
    has = lambda f: ask('(?:%s)&%s' % (pat, f), args) == 'some'
    hi = 0
    while not has('(?s-i:.{0,%d})' % hi):
        hi = 2 * hi or 1
        if hi > 4096: return None
    lo = hi // 2 if hi > 1 else hi - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if has('(?s-i:.{0,%d})' % mid): hi = mid
        else: lo = mid
    got, order = b'', sorted(range(256), key=lambda b: (not chr(b).isalnum() or b > 126, not 32 < b < 127, b))
    for i in range(hi):
        s = order
        while len(s) > 1:
            h = s[:len(s) // 2]
            s = h if has('(?s-i:%s%s.{%d})' % (''.join(map(X, got)), CLS(h), hi - i - 1)) else s[len(s) // 2:]
        got += bytes(s[:1])
    return got

# ---- the claims: (kind, filter, its twins, test of one text without pcrec), or (kind, None, why, None) ----
# One writer a kind; a twin is the same writer's filter for a FALSE fact, so a filter written too weakly loses its twins. A
# claim with two bounds has a twin for each.
def has_byte(b): return '~(?s-i:.*%s.*)' % X(b)
def within(b, k): return '~(?s-i:[^%s]{0,%d}%s.*)' % (X(b), k, X(b))
def has_run(sets): return '~(?s-i:.*%s.*)' % ''.join(map(CLS, sets))
def length(lo, hi): return '~(?s-i:.{%d,%s})' % (lo, '' if hi is None else hi)
def begins(s): return '~(?-i:%s(?s-i:.*)|)' % CLS(s)
def place(ends, a, b):
    N = r'[^\x01\x02]'
    return '~' + {'SS': r'%s{%d}\x01%s{%d}\x02%s*' % (N, a, N, b - a, N), 'EE': r'%s*\x01%s{%d}\x02%s{%d}' % (N, N, b - a, N, -b),
                  'SE': r'%s{%d}\x01%s*\x02%s{%d}' % (N, a, N, N, -b)}[ends]

def claims(f, utf):
    v = {k: r['value'] for k, r in f.items() if r['status'] == 'derived'}
    char = lambda bs: not utf or all(b < 128 for b in bs)
    if v.get('req_set', 'none') != 'none':
        for b in map(int, re.split('[, ]+', v['req_set'])):
            if char([b]): yield 'byte', has_byte(b), (has_byte(1),), lambda t, b=b: b in t
            else: yield 'byte', None, 'part of a character', None
    if v.get('req_set_maxoff', 'none') != 'none':
        for b, k in (m.split(':') for m in v['req_set_maxoff'].split(',')):
            if k == 'unbounded': continue
            b, k = int(b), int(k)
            if utf: yield 'distance', None, 'counted in bytes', None
            else: yield 'distance', within(b, k), (within(b, k - 1) if k else within(1, k),), lambda t, b=b, k=k: 0 <= t.find(b) <= k
    r = v.get('req_whole_run', 'none')
    if r not in ('none', ''):
        mk = re.fullmatch('((?:[0-9a-f]{2})+)/((?:[0-9a-f]{2})+)', r)                         # value/mask, two hex digits a place
        if mk:
            r = ''.join('[' + ''.join('%02x' % b for b in range(256) if b & m == x) + ']' for x, m in zip(*map(bytes.fromhex, mk.groups())))
        toks = re.findall(r'\[[^\]]*\]|[0-9a-f]{2}', r)
        sets = [bytes(b for a, z in re.findall('([0-9a-f]{2})(?:-([0-9a-f]{2}))?', t) for b in range(int(a, 16), int(z or a, 16) + 1)) for t in toks]
        if ''.join(toks) != r: yield 'run', None, 'spelling not read: ' + r, None
        elif not all(map(char, sets)): yield 'run', None, 'part of a character', None
        elif v.get('req_landmark_maxoff', 'none').startswith('-'): yield 'run', None, 'begins before the match', None
        else:
            yield ('run', has_run(sets), (has_run(sets + [b'\x01']), has_run([b'\x01'] + sets)),
                   lambda t, s=sets: any(all(t[i + j] in x for j, x in enumerate(s)) for i in range(len(t) - len(s) + 1)))
    m = re.fullmatch(r'\[(\d+),(\d+|inf)[\])]', v.get('width', ''))
    if not m and v.get('width', 'none') != 'none': yield 'width', None, 'spelling not read: ' + v['width'], None
    if m:
        lo, hi = int(m.group(1)), None if m.group(2) == 'inf' else int(m.group(2))
        if utf: yield 'width', None, 'counted in bytes', None
        else: yield ('width', length(lo, hi), (length(lo + 1, None if hi is None else max(hi, lo + 1)),)      # the lower bound
                     + ((length(min(lo, hi - 1), hi - 1),) if hi else ()),                                   # the upper one
                     lambda t: lo <= len(t) and (hi is None or len(t) <= hi))
    if v.get('start_set', 'none') not in ('none', 'nullable') and ':' not in v['start_set']: yield 'first', None, 'spelling not read: ' + v['start_set'], None
    if ':' in v.get('start_set', ''):
        _, s = L.set_of(v['start_set']); s = sorted(s)
        if utf: yield 'first', None, 'a set of bytes', None
        elif s: yield 'first', begins(s), (begins(s[1:] or [1]),), lambda t, s=s: not t or t[0] in s

def groups(p):
    """[(open index, length of the opening, close index)] of the capture groups of `p`; None where this small reader is unsure."""
    if re.search(r'\(\?[a-zA-Z^-]*n|\\[QE]|\(\*|\(\?#', p): return None
    out, st, i = [], [], 0
    try:
        while i < len(p):
            c = p[i]
            if c == '\\': i += 1
            elif c == '[': i = M.class_end(p, i)
            elif p.startswith('(?(', i) and p[i + 3] != '?': st.append(None); i = p.index(')', i)     # a condition is no group
            elif c == '(':
                m = re.match(r"\(\?P?<[A-Za-z_]\w*>|\(\?'\w+'|\((?!\?)", p[i:])
                st.append([i, m.end(), None] if m else None)
                if m: out.append(st[-1])
            elif c == ')':
                g = st.pop()
                if g: g[2] = i
            i += 1
    except (IndexError, ValueError): return None
    return None if st else out

def group_claims(p, f, utf):
    """As claims(), with the pattern first: the group stands between the marks 01 and 02, and the claim gives their places."""
    r = f.get('group_offsets', {}).get('value', 'none')
    if not r.startswith('g'): return
    gs = groups(p)
    for it in r.split(';'):
        if re.fullmatch(r'g\d+=dead', it):                                                    # no text holds the mark
            n = int(it[1:-5])
            if not gs or n > len(gs): yield p, 'dead', None, 'groups not read', None; continue
            o, l, c = gs[n - 1]
            yield p[:o] + r'(?:\x01(?:' + p[o + l:c] + r')\x02)' + p[c + 1:], 'dead', r'(?s-i:.*\x01.*)', (), lambda t: 1 not in t; continue
        if '=tracked' in it: continue                                                         # says nothing about the place
        m = re.fullmatch(r'g(\d+)=([SE])([+-]\d+)?\.\.([SE])([+-]\d+)?', it)
        if not m: yield p, 'group', None, 'spelling not read: ' + it, None; continue
        n, a, b, ends = int(m.group(1)), int(m.group(3) or 0), int(m.group(5) or 0), m.group(2) + m.group(4)
        why = ('counted in bytes' if utf else 'groups not read' if not gs or n > len(gs) or ends == 'ES' else
               'a repeat stands on the group' if p[gs[n - 1][2] + 1:gs[n - 1][2] + 2] in tuple('{*+?') else None)
        if why: yield p, 'group', None, why, None; continue
        o, l, c = gs[n - 1]
        marks = r'[^\x01\x02]*\x01[^\x01\x02]*\x02[^\x01\x02]*'
        da, db = (1 if ends[0] == 'S' else -1), (1 if ends[1] == 'S' else -1)                  # one place further from its end
        off = [(x, y) for x, y in ((a, b + db), (a + da, b)) if ends == 'SE' or x <= y]         # the end alone, the start alone
        def holds(t, a=a, b=b, ends=ends):
            i, j = t.find(1), t.find(2) - 1; e = len(t) - 2
            return (i, j) == (a if ends[0] == 'S' else e + a, b if ends[1] == 'S' else e + b)
        yield p[:o] + r'(?:\x01(?:' + p[o + l:c] + r')\x02)' + p[c + 1:], 'group', marks + '&' + place(ends, a, b), tuple(marks + '&' + place(ends, *xy) for xy in off), holds

# ---- one pattern ----
def plain(p):
    """`&` and `~` are characters without the module: escaped outside classes and escapes; None beside a `\\Q`."""
    if not re.search('[&~]', p): return p
    if r'\Q' in p: return None
    out, i = '', 0
    while i < len(p):
        c, j = p[i], i + 1
        if c == '\\': j = i + 2
        elif c == '[':
            try: j = M.class_end(p, i) + 1
            except IndexError: return None
        t = p[i:j]
        out += '\\' + t if t in ('&', '~') and p[i - 2:i] != '(?' else t
        i = j
    return out

def judge(pat, args, text, holds):
    """What stands against the fact, without pcrec: does libpcre2 (else python) match the whole text, and does the fact hold of it?"""
    utf, who, yes = '--encoding=utf8' in args, 'python', None
    opts = [o for o, a in (('i', '-i'), ('u', '--ucp'), ('utf8', '--encoding=utf8')) if a in args]
    p2cb, _ = M.load_oracle()
    try:
        if p2cb:
            who, o = 'libpcre2', M.Oracle(p2cb, pat, opts)
            yes = o(text, 0, o.whole) is not None
        elif not utf: yes = re.fullmatch(pat.encode('latin-1'), text, re.I if '-i' in args else 0) is not None
    except (Exception, SystemExit) as e: return 'the text is not judged (%s)' % str(e)[:80]
    if yes is None: return 'the text is not judged'
    if not yes: return '%s does NOT match this text: look at the proof, not the fact' % who
    return '%s matches this text, and the fact is %s' % (who, 'true of it: the claim is written wrongly' if holds(text) else 'false of it')

def show(w):
    """The line of a WRONG claim, with its shortest text."""
    i, p, opts, kind, (h, good, args, holds) = w
    try: t = None if '--encoding=utf8' in args else shortest('(?:%s)&%s' % (h, good), args)
    except Died as e: return 'WRONG %s  %r %s  %s: %s  searching for a text, %s' % (i, p, opts, kind, good, e)
    return 'WRONG %s  %r %s  %s: %s  %s' % (i, p, opts, kind, good, 'no shortest text (utf8, or over 4096 bytes)' if t is None else
                                            'shortest text %r: %s' % (t, judge(h, args, t, holds)))

def one(b):
    """[(id, pattern, options, kind, answer, twins' answer, what show() needs of a WRONG)] of one corpus pattern."""
    try: return rows_of(b)
    except Died as e: return [(b['id'], b['pattern'].decode('latin-1'), ' '.join(b['args']), 'died', str(e), '', None)]

def rows_of(b):
    p, args, out = b['pattern'].decode('latin-1'), list(b['args']), []
    row = lambda kind, a, twin='', ask_of=None: out.append((b['id'], p, ' '.join(b['args']), kind, a, twin, ask_of))
    r = run(FACTS, [*args, '--emit-facts'], b['pattern'])
    if r.returncode: row('-', 'the pattern itself is refused'); return out
    args = [a for a in args if not a.startswith('--engine')]
    own = args[args.index('--features') + 1] if '--features' in args else 'std1'
    if '--features' in args: i = args.index('--features'); del args[i:i + 2]
    args += ['--features', ('' if own == 'none' else own + ',') + 'modifiers,bool-ops,conditionals']
    q = p if 'bool-ops' in own.split(',') else plain(p)
    if q is None: row('-', 'a plain `&` or `~` this reader does not escape'); return out
    base = ask('(?:%s)&(?s-i:.*)' % q, args)
    if base != 'some': row('-', 'matches nothing' if base == 'empty' else base); return out
    f, _ = L.facts(r.stdout.decode('latin-1'))
    utf = '--encoding=utf8' in args
    for h, kind, good, bad, holds in [(q, *c) for c in claims(f, utf)] + list(group_claims(q, f, utf)):
        if good is None: row(kind, 'cannot be said: ' + bad); continue
        a = ask('(?:%s)&%s' % (h, good), args)
        if a == 'empty' and kind == 'group' and ask('(?:%s)&%s' % (h, good.split('&')[0]), args) != 'some':
            row(kind, 'cannot be said: the marks leave no text'); continue
        tw = []
        if a == 'empty':
            tw = [ask('(?:%s)&%s' % (h, x), args) for x in bad]
            if kind == 'dead': tw = [ask(r'(?:(?:%s)|\x01)&%s' % (h, good), args)]           # the same filter, beside a text that is the mark
        twin = next((t for t in tw if t != 'some'), 'some') if tw else ''
        row(kind, a, twin, (h, good, args, holds) if a == 'some' else None)
    if not out: row('-', 'states nothing that is asked')
    return out

REASONS = (('a lookaround or \\b', 'lookaround or word'), ('a call', 'subroutine'), ('a VM construct', 'needs the VM'), ('a line anchor', 'multiline'),
           ('\\G', r'\\G'), ('an anchor on some paths only', 'some paths|on every'), ('size', TOO_LARGE.pattern),
           ('its nesting inside the wrapper', 'deeply nested'), ('a comment or a \\Q that runs into the wrapper', r'missing closing \) for group'))
def reason(a):
    if not a.startswith('refused'): return a
    return next(('`&` refuses ' + n for n, rx in REASONS if re.search(rx, a)), a)       # an unmatched refusal keeps its own text: red

def main(pin):
    blocks, _ = L.corpus_blocks(BIN, ROOT)
    blocks = [b for b in blocks if ONLY in b['id']][::EVERY]
    count, wrong, asked, broken = collections.Counter(), [], collections.Counter(), []
    with ThreadPoolExecutor(JOBS) as ex:
        for rows in ex.map(one, blocks):
            for i, p, opts, kind, a, twin, ask_of in rows:
                if kind == 'died': broken.append('DIED %s  %r %s: %s' % (i, p, opts, a)); continue
                if kind == '-': count['not asked', reason(a)] += 1; continue
                what = {'empty': 'proved', 'some': 'WRONG'}.get(a) or ('too large' if TOO_LARGE.search(a) and a[0] == 'r' else 'cannot be said' if a[0] == 'c' else 'refused')
                count[kind, what] += 1
                if what == 'cannot be said': count['cannot be said', a[16:]] += 1
                if what == 'refused': broken.append('REFUSED CLAIM %s  %r %s  %s: %s' % (i, p, opts, kind, a[:120]))
                if what == 'WRONG': wrong.append((i, p, opts, kind, ask_of))
                if what == 'proved' and twin: count['twin ' + kind, 'reads some' if twin == 'some' else 'also true' if twin == 'empty' else 'too large'] += 1
                if what in ('proved', 'WRONG'): asked[i] = 1
            if any(r[0].startswith('tests/mixed/') and r[4] == 'empty' for r in rows): count['mixed set', 'patterns with a proved claim'] += 1
        fails = list(ex.map(show, wrong[:SHOWN])) + broken
    fails += ['WRONG %s  %r %s  %s: %s' % (*w[:4], w[4][1]) for w in wrong[SHOWN:]]
    count['patterns', 'with a claim answered'] = len(asked)
    if pin:
        for (a, b), n in sorted(count.items()):
            if b in ('proved', 'reads some') or a in ('patterns', 'mixed set'): print('floor\t%s\t%s\t%d' % (a, b, n * 98 // 100))
            elif a in ('not asked', 'cannot be said'): print('reason\t%s\t%s\t%d' % (a, b, n))
        return 0
    print('%d patterns; facts of %s' % (len(blocks), 'the compiler that proves them' if FACTS == BIN else FACTS))
    print('%-10s' % 'kind' + ''.join('%16s' % w for w in ('proved', 'WRONG', 'too large', 'refused', 'cannot be said')))
    for k in KINDS: print('%-10s' % k + ''.join('%16d' % count[k, w] for w in ('proved', 'WRONG', 'too large', 'refused', 'cannot be said')))
    for (a, b), n in sorted(count.items(), key=lambda x: (x[0][0], -x[1], x[0][1])):
        if a not in KINDS: print('%-16s %6d  %s' % (a, n, b))
    if EVERY == 1 and not ONLY:
        table = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'floors.tsv')) if l.strip() and l[0] != '#']
        for w, a, b, n in table:
            if w == 'floor' and (count[a, b] < int(n) or not count[a, b]): fails.append('FLOOR %s, %s: %d, floor %s' % (a, b, count[a, b], n))
        known = {(a, b) for w, a, b, _ in table if w == 'reason'}
        fails += ['REASON not in floors.tsv: %d %s: %s' % (n, a, b) for (a, b), n in count.items()
                  if a in ('not asked', 'cannot be said') and (a, b) not in known]
    else: print('a part of the corpus: floors not compared')
    for l in fails: print('FAIL: ' + l, file=sys.stderr)
    print('checks passed: %d\nchecks failed: %d' % (sum(count[k, 'proved'] for k in KINDS), len(fails)))
    return bool(fails)

sys.exit(main(sys.argv[1:] == ['--pin']))
