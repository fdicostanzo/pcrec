#!/usr/bin/env python3
"""predfix141_model.py -- lane predfix141's evidence (review r141's fixes), the NEW CHAIN HEAD (r141 C24).

Checks (each has one sabotage plant, PREDFIX141_SABOTAGE=sN or =all):
  P2RUN141    every example line predrespell1201 certified (its 10 rows, re-run on the live text) and every example
              line this lane added or respelled, RUN: python3 -I `re` by the hand translation in each row; the computed
              answers, formatted as printed, must appear in the named file verbatim.   plant s1: a TRANSLATION perturbed
  R1LOOP141   "A loop that can match empty" through libpcre2 10.46, the LABEL read through a PER-PASS MARKER group
              (r141 C1's general form: the label is the last pass's own; a pass sets it iff the capture starts at or
              after the pass's marker); both `?:` and `:` must equal the printed line; the bullet's "PCRE's capture
              keeps `7`" is the carried capture, checked too.       plant s2: the label read as PCRE's carried capture
  XBRACE141   PCRE's own `x{}` is literal text (C5's bullet), libpcre2.     plant s3: the claim inverted
  ANSWERS141  every mode line's ANSWER part, base files, branch point ab8ba7598 vs now: each new or gone answer is
              DECLARED in predfix141_answers_decl.tsv (RUN = a P2RUN141 row or R1LOOP141; RESPELL = the program
              text inside the line respelled, the answer unchanged; MOVED = reported); undeclared or stale fails.
                                                                                   plant s4: a declaration dropped
  NAMEGRID141 predrespell1201's read grid on the live text (each cell decided by a sentence standing in core.md) plus
              the spellings this lane touched (`<-date` read by path, `{year}` as a value, `${{}}`, `@h[k]` in
              parked.md), each decided by a sentence that must stand verbatim.     plant s5: a deciding sentence removed
  CENSUS141   census141.py exits 0: OLD rows derived from the ruling entries' as-put text, every remaining occurrence
              classed.                                                             plant s6: a census reasons row dropped
  ELIDE141    elide.py (dry run) finds no prose `..`/`...` left in a code span (r141 C18).  plant s7: one planted
  CITES141    the fixed add_rulings.py (dry run) adds 0 items and finds 0 RULING entries without words (r141 C15's
              general form: every RULING entry of the 2026-12-01 range cited).      plant s8: one citation removed
  BLOCKS141   blocks/blocks_check.py exits 0 (r141 C23).                            plant s9: a covering row dropped
  SUCCESSOR141 the chain: predfix141_succ_decl.tsv declares, as the MANAGER'S RULING (r141 C24), the RETIREMENT of
              the successor chain before predrespell1201 (predfold1201_model.py and the 30 models it re-runs) and the
              SUPERSESSION of predrespell1201_model.py by this model (its live-text checks re-run above, R1LOOP
              re-pointed). NON-DECLARABLE CLASSES APPLY TRANSITIVELY: any declared line, in this file or in a
              predecessor's declaration file, holding case-insensitive `traceback`, `UNDECLARED` or `NOT AS DECLARED`
              fails unless the model owning it is in the retired set.          plant s10: a traceback declared here
Verdict: the last line `predfix141_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import collections, os, re, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
BASEREV = 'ab8ba7598'
SAB = set(os.environ.get('PREDFIX141_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
DOC = lambda f: open(os.path.join(ROOT, 'docs/design/predicates', f), encoding='utf-8').read()
RESULTS = []
def check(name, ok, detail=''):
    RESULTS.append((name, ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', name, (': ' + detail) if detail else ''))

# ---------- the mode drivers (predrespell1201's, restated) ----------
def modes(acc, whole, srch, fa):
    W = [(w, bool([j for j in acc(w, 0) if j == len(w)])) for w in whole]
    def first(s, pos):
        for i in range(pos, len(s) + 1):
            js = acc(s, i)
            if js: return (i, js[0])
        return None
    out, pos = [], 0
    while pos <= len(fa):
        r = first(fa, pos)
        if r is None: break
        out.append(r); pos = r[1] if r[1] > r[0] else r[1] + 1
    return W, (srch, first(srch, 0)), (fa, out)
def fmt(W, S, F):
    a = 'WHOLE ' + ', '.join('`%s` %s' % (w, 'HOLDS' if ok else 'FAILS') for w, ok in W)
    s, r = S; b = 'SEARCHED `%s` ' % s + ('FAILS' if r is None else '`%s`@%d' % (s[r[0]:r[1]], r[0]))
    f, rs = F; c = 'FIND-ALL `%s` [' % f + ', '.join('`%s`@%d' % (f[i:j], i) for i, j in rs) + ']'
    return a + ' / ' + b + ' / ' + c
def longest(pat, test=lambda m: True):
    rx = re.compile(pat)
    def acc(s, i):
        return [j for j in range(len(s), i - 1, -1) if (lambda m: m and test(m))(rx.fullmatch(s, i, j))]
    return acc
def first_end(pat):
    rx = re.compile(pat)
    def acc(s, i):
        m = rx.match(s, i); out = [m.end()] if m else []
        if rx.fullmatch(s, i) and len(s) not in out: out.append(len(s))
        return out
    return acc

# (label or '' for an unlabelled line, file, translation (python re), acceptor kind, whole, searched, find-all, how)
ROWS = [
 # predrespell1201's ten rows, re-run on the live text
 ('The ampersand is text', 'core.md', r'[a-z]+&[a-z]+', 'first', ['x&y', 'ab'], '1 ab&cd x&y', '1 ab&cd x&y', '/[a-z]+&[a-z]+/: `&` a PCRE literal'),
 ('The trailing flags', 'core.md', r'(?i)abc', 'first', ['ABC', 'xy'], 'ABC xAbc abc', 'ABC xAbc abc', '/abc/i as (?i)abc'),
 ('The unspecified maximum', 'core.md', r'\d{3,}', 'first', ['1', '12', '1234', '12345'], '1 12345678 123', '1 12345678 123', 'rx.digit{3,_} as \\d{3,}'),
 ('Its labels through a label', 'core.md', r'(?=[0-4])\d\d', 'first', ['37', '73'], 'x73 37', '37 73 56', '[p = ^/(?<d>\\d)/] ... /\\d\\d/ & (p.d: <5)'),
 ('The label over `|`', 'core.md', r'a|b', ('longest', lambda m: m.group(0) == 'b'), ['b', 'a'], 'xab', 'ab b', '[x = /a/ | /b/] & (x: "b")'),
 ('One alternative labelled', 'core.md', r'\d\d', ('longest', lambda m: int(m.group(0)) < 20), ['25', '13'], '25', '25 13', 'ab.l set only by alternative 1'),
 ('An exact count', 'core.md', r'(?:\d){0,}', 'first', ['', '12', '123', '123456'], 'x1234567', '1234567 12', 'E(rx.digit, _) = {0,}'),
 ('An element with no label', 'core.md', r'x|y', 'first', ['x', 'y', 'z'], 'zy', 'xzy', '{a = /x/, /y/}'),
 ('The width unspecified', 'library.md', r'\d|0*\d', 'first', ['5', '005', '50'], 'x 007 a', '007 5 x9', 'padded_to(rx.digit, _) as /\\d|0*\\d/'),
 ('With a step', 'library.md', r'\d+', ('longest', lambda m: m.group(0) in {'2', '4', '6', '8', '10'}), ['8', '10', '7', '04'], 'x13 6', '10 3 04 12', '/\\d+/ & range(2, 10, 2)'),
 # this lane's new or respelled lines
 ('', 'library.md', r'8|12', 'first', ['12', '6'], 'x12 8', '8 12 6', '/${math.mul({"2", "3"}, 4)}/ is (?:8|12) (r141 C20, new)'),
 ('', 'core.md', r'a(?!)|b', 'first', ['a', 'b'], 'ab', 'a b ab', '/a${{}}|b/ is a(?!)|b (C17 respell of ${[]})'),
 ('', 'core.md', r'a(?!)|b', 'first', ['ax', 'b'], 'axb', 'ax b', '/a[${{}}x]|b/ is a(?!)|b (C17 respell)'),
 ('', 'core.md', r'10|1', 'first', ['10', '1'], 'x10', '10 1 101', 'c := {"9", "0"}: (?:10|1) (C17 respell)'),
 ('', 'core.md', r'[a-m]', 'first', ['b', 'x', 'n'], '-xb', 'b x n a', 'lo := {"a", "x"}: x-m removed, [a-m] (C17 respell)'),
]
def acceptor(pat, kind):
    if sab('s1') and pat == r'[a-z]+&[a-z]+': pat = r'[a-z]+'          # plant s1: a translation perturbed
    return first_end(pat) if kind == 'first' else longest(pat, kind[1])
def p2run():
    bad = []
    for lab, f, pat, kind, wh, sr, fa, how in ROWS:
        ans = fmt(*modes(acceptor(pat, kind), wh, sr, fa))
        got = ('%s: %s' % (lab, ans)) if lab else ans
        ok = got in DOC(f) if lab else any(l.startswith(ans + ' (') for l in DOC(f).split('\n'))
        print('   %-4s %-28s %s' % ('ok' if ok else 'BAD', lab or '(unlabelled)', how))
        if not ok: bad.append((lab or how, got))
    check('P2RUN141', not bad, '%d rows; not as printed: %s' % (len(ROWS), bad or 'none'))

def r1loop():
    line = [l for l in DOC('core.md').split('\n') if l.startswith('A loop that can match empty:')][0]
    res = {}; cap7 = {}
    def label(ctx):
        h, p = ctx.span('h'), ctx.span('p')                 # p: the per-pass marker, an empty group at each pass start
        if sab('s2'): return ctx.get('h')                     # plant s2: the carried capture read as the label
        if h is None or p is None or h[0] < p[0]: return None
        return ctx.get('h')
    for kind in ('?:', ':'):
        def entry(ctx, kind=kind):
            h = label(ctx)
            return (kind == '?:') if h is None else int(h) < 5
        rx = P.Pcre(r'(?:(?<p>)(?<h>\d)?)*x(?C"e")', {'e': entry})
        def acc(s, i):
            r = rx.match(s, i, P.PCRE2_ANCHORED); return [r[1]] if r else []
        whole = ['x', '3x', '7x', '73x']
        if kind == '?:': res[kind] = fmt(*modes(acc, whole, '7x 3x', '7x 3x x'))
        else: res[kind] = 'with `:` WHOLE ' + ', '.join('`%s` %s' % (w, 'HOLDS' if rx.whole(w) else 'FAILS') for w in whole)
        print('   libpcre2 %s label %s: %s' % (P.version(), kind, res[kind]))
    def capseen(ctx): cap7['h'] = ctx.get('h'); return True
    P.Pcre(r'(?:(?<p>)(?<h>\d)?)*x(?C"c")', {'c': capseen}).whole('7x')
    print('   libpcre2 the carried capture on `7x`: h = %r' % cap7.get('h'))
    same = ('A loop that can match empty: ' + res['?:']) in line and res[':'] in line
    bullet = "the label is the last pass's, PCRE's trailing empty pass, which left it unset" in ' '.join(DOC('core.md').split()) and cap7.get('h') == '7'
    print('   the printed line %s libpcre2\'s label; the bullet %s' % ('EQUALS' if same else 'DIFFERS FROM', 'holds' if bullet else 'DOES NOT HOLD'))
    check('R1LOOP141', same and bullet, 'the label certified through a per-pass marker' if same and bullet else 'refuted')

def xbrace():
    rx = P.Pcre(r'x{}')
    lit = bool(rx.whole('x{}')) and not rx.whole('x')
    if sab('s3'): lit = not lit
    claim = "PCRE's own `x{}` is" in ' '.join(DOC('core.md').split())
    print('   libpcre2 `x{}`: whole `x{}` %s, whole `x` %s; the sentence stands: %s' % (bool(rx.whole('x{}')), bool(rx.whole('x')), claim))
    check('XBRACE141', lit and claim, 'literal text, as printed' if lit and claim else 'NOT as printed')

def answers(t):
    out = collections.Counter()
    for l in t.split('\n'):
        if re.search(r'\b(WHOLE|SEARCHED|FIND-ALL)\b', l) and 'modes:' not in l:
            m = re.match(r'^(.*?\])\s*\(', l) or re.match(r'^(.*?FIND-ALL `[^`]*` \[[^\]]*\])', l)
            out[m.group(1) if m else l] += 1
        elif re.match(r'^[^ -].*modes: ', l):
            out[l.split(' (`')[0]] += 1
    return out
def answers_check():
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfix141_answers_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    if sab('s4'): decl = decl[1:]
    und, seen = [], set()
    for f in ('core.md', 'library.md', 'parked.md'):
        b = answers(subprocess.run(['git', '-C', ROOT, 'show', '%s:docs/design/predicates/%s' % (BASEREV, f)], capture_output=True, text=True).stdout)
        a = answers(DOC(f))
        for side, ks in (('NEW', a - b), ('GONE', b - a)):
            for k in ks:
                d = [x for x in decl if x[0] == f and x[1] == side and k.startswith(x[2])]
                if not d: und.append((f, side, k[:100]))
                for x in d: seen.add(tuple(x[:3]))
    stale = [x[:3] for x in decl if tuple(x[:3]) not in seen]
    for u in und: print('   undeclared: %s' % (u,))
    tally = collections.Counter(x[3] for x in decl)
    check('ANSWERS141', not und and not stale, 'declared %s; undeclared %d; stale %s' % (dict(tally), len(und), stale or 'none'))

SENT = {
 'cond': 'reads the last pass\'s own labels', 'absent': 'A test on an absent label fails', 'text': 'a label is read `$x`',
 'array': 'every setting, in order', 'index1': '1-based everywhere, as PCRE\'s group numbers are',
 'past': 'past the array\'s end is an absent value', 'num': '`$1` reads label 1 as `$x` reads a name, `@1` its array of settings',
 'bare': 'a bare numeral left of `:` is a compile error naming `$1`', 'zero': '`$0` in a condition names the match so far',
 'zeroarr': 'a group question or an index on `$0` is a compile error',
 # this lane's touched spellings
 'ref': 'A label reference is declared in the head, `<-date`: the body reads that label by the name and its labels by paths (`date.year`)',
 'onearr': '`{year}` as a value is a one-element array',
 'empty': 'An empty array `${{}}` is each position\'s several-values rule with no members',
 'pindex': 'or a program the index `@h[k]` cannot write',
}
def namegrid():
    core = ' '.join(DOC('core.md').split()); parked = ' '.join(DOC('parked.md').split())
    if sab('s5'): core = core.replace(SENT['past'], '')
    subj = {'none': 'x', 'one': '3,x', 'two': '3,7,x'}
    settings = {k: re.findall(r'(\d),', v) for k, v in subj.items()}
    def cell(sp, occ):
        st = settings[occ]; last = st[-1] if st else None
        if sp in ('(h: <5)', '($1: <5)'):
            return ['cond'] + (['num'] if '$1' in sp else []) + (['absent'] if not st else []), ('HOLDS' if last is not None and int(last) < 5 else 'FAILS')
        if sp in ('$h', '$1'): return ['text'] + (['num'] if sp == '$1' else []) + (['absent'] if not st else []), (repr(last) if st else 'absent')
        if sp in ('@h', '@1'): return ['array'] + (['num'] if sp == '@1' else []), repr(st)
        if sp == '@h[2]': return ['index1'] + (['past'] if len(st) < 2 else []), (repr(st[1]) if len(st) >= 2 else 'absent')
        if sp == '(1: <5)': return ['bare'], 'compile error naming `$1`'
        if sp == '$0': return ['zero'], repr(subj[occ])
        if sp in ('@0', '@0[1]'): return ['zeroarr'], 'compile error'
        if sp == '<-d, d.h': return ['ref'], (repr(last) if st else 'absent')
        if sp == '{h}': return ['onearr'], "['h'] (the name, one element)"
        if sp == '${{}}': return ['empty'], 'never matches'
        if sp == '@h[k] (parked)': return ['pindex'], 'the index form'
        return None, None
    kinds = {'(h: <5)': 'condition', '($1: <5)': 'condition', '$h': 'text', '$1': 'text', '@h': 'array', '@1': 'array',
             '@h[2]': 'index', '(1: <5)': 'condition', '$0': 'text', '@0': 'array', '@0[1]': 'index',
             '<-d, d.h': 'reference', '{h}': 'value', '${{}}': 'hole', '@h[k] (parked)': 'index'}
    und = []
    for sp, kind in kinds.items():
        for occ in ('none', 'one', 'two'):
            need, val = cell(sp, occ)
            miss = [n for n in (need or []) if SENT[n] not in (parked if n == 'pindex' else core)]
            if need is None or miss: und.append((sp, occ, miss))
            print('   %-15s %-9s %-4s on `%s`: %-28s %s' % (sp, kind, occ, subj[occ], val, 'UNDECIDED ' + str(miss) if (need is None or miss) else 'by ' + ','.join(need)))
    check('NAMEGRID141', not und, '%d spellings x 3 occurrences; undecided %s' % (len(kinds), und or 'none'))

def run(args, env=None):
    p = subprocess.run([sys.executable, '-I', '-B'] + args, cwd=ROOT, capture_output=True, text=True, env=env)
    return p.returncode, p.stdout.rstrip('\n').split('\n')
def census():
    env = dict(os.environ); env.pop('CENSUS141_PLANT', None)
    if sab('s6'): env['CENSUS141_PLANT'] = 'row'
    rc, out = run([os.path.join(HERE, 'census141.py')], env)
    print('   ' + out[-1])
    check('CENSUS141', rc == 0, 'census141.py exit %d' % rc)

def elide():
    import importlib.util
    spec = importlib.util.spec_from_file_location('elide141', os.path.join(HERE, 'elide.py')); E = importlib.util.module_from_spec(spec); spec.loader.exec_module(E)
    files = E.FILES
    if sab('s7'):
        d = tempfile.mkdtemp(prefix='elide141-', dir=os.environ.get('PCREC_TMPDIR', '/var/tmp/pcrec-%s' % os.environ.get('USER', 'x')))
        src = os.path.join(ROOT, files[1]); dst = os.path.join(d, 'library.md')
        open(dst, 'w', encoding='utf-8').write(open(src, encoding='utf-8').read() + '\nplanted `options.on(..)`\n')
        files = [os.path.join(ROOT, files[0]), dst, os.path.join(ROOT, files[2])]
    else:
        files = [os.path.join(ROOT, f) for f in files]
    E.FILES = files
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): E.scan(False)
    last = buf.getvalue().rstrip('\n').split('\n')[-1]; n = int(re.search(r'elide: (\d+) spans changed', last).group(1))
    print('   ' + last)
    check('ELIDE141', n == 0, '%d prose ellipses left in code spans' % n)

def cites():
    if sab('s8'):
        d = tempfile.mkdtemp(prefix='cites141-', dir=os.environ.get('PCREC_TMPDIR', '/var/tmp/pcrec-%s' % os.environ.get('USER', 'x')))
        for sub in ('docs/design/plan_row_bodies', 'docs/design/predicates'): os.makedirs(os.path.join(d, sub))
        shutil.copy(os.path.join(ROOT, 'docs/design/plan_row_bodies/COND-FAMILY.md'), os.path.join(d, 'docs/design/plan_row_bodies'))
        for f in ('core_details.md', 'library_details.md', 'parked_details.md'):
            t = open(os.path.join(ROOT, 'docs/design/predicates', f), encoding='utf-8').read()
            if f == 'core_details.md':
                t = re.sub(r'\n- 2026-12-01 "numeral-as-label: adopt[^\n]*', '', t, count=1)
            open(os.path.join(d, 'docs/design/predicates', f), 'w', encoding='utf-8').write(t)
        p = subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, 'add_rulings.py')], cwd=d, capture_output=True, text=True)
        rc, out = p.returncode, p.stdout.rstrip('\n').split('\n')
    else:
        rc, out = run([os.path.join(HERE, 'add_rulings.py')])
    m = re.search(r'add_rulings: (\d+) items .*no words: (\d+)', out[-1]); added, nowords = int(m.group(1)), int(m.group(2))
    print('   ' + out[-1])
    check('CITES141', rc == 0 and added == 0 and nowords == 0, 'every RULING entry of the range cited (%d to add, %d without words)' % (added, nowords))

def blocks():
    B = os.path.join(HERE, 'blocks')
    if sab('s9'):
        d = tempfile.mkdtemp(prefix='blocks141-', dir=os.environ.get('PCREC_TMPDIR', '/var/tmp/pcrec-%s' % os.environ.get('USER', 'x')))
        for f in ('blocks_check.py', 'needs_waivers.tsv'): shutil.copy(os.path.join(B, f), d)
        L = open(os.path.join(B, 'blocks.tsv'), encoding='utf-8').read().split('\n')
        open(os.path.join(d, 'blocks.tsv'), 'w', encoding='utf-8').write('\n'.join(l for l in L if not l.startswith('noblock\tlib/math\t')))
        B = d
    rc, out = run([os.path.join(B, 'blocks_check.py'), '--root', ROOT])
    print('   ' + out[-1])
    check('BLOCKS141', rc == 0, 'blocks_check exit %d' % rc)

NONDECL = re.compile(r'traceback|undeclared|not as declared', re.I)
def successor():
    lanes = os.path.join(HERE, '..')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfix141_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    if sab('s10'): decl.append(['DECLARED', 'predfix141_model.py', 'FAIL X: Traceback (most recent call last)', 'planted'])
    retired = set(); bad = []
    for kind, model, what, why in decl:
        if kind in ('RETIRED', 'SUPERSEDED'):
            retired.add(model)
            if not os.path.exists(os.path.join(lanes, model)): bad.append('the %s model %s does not exist' % (kind, model))
            if 'manager' not in why.lower(): bad.append('%s %s not declared as the manager\'s ruling' % (kind, model))
        if NONDECL.search(what) or (kind == 'DECLARED' and NONDECL.search(why)):
            bad.append('a non-declarable class declared here: %s' % what[:80])
    # transitively: every predecessor declaration file's lines
    for f, owner in (('predrespell1201_evidence/predrespell1201_succ_decl.tsv', 'predrespell1201_evidence/predrespell1201_model.py'),
                     ('predfold1201_evidence/predfold1201_succ_decl.tsv', 'predfold1201_evidence/predfold1201_model.py')):
        for l in open(os.path.join(lanes, f), encoding='utf-8'):
            if l.startswith('#') or not l.strip(): continue
            if NONDECL.search(l):
                ok = owner in retired
                print('   %s: a non-declarable class (%s) in %s: %s' % ('covered by the retirement' if ok else 'NOT COVERED', NONDECL.search(l).group(0), f.split('/')[-1], l.strip()[:90]))
                if not ok: bad.append('%s: %s' % (f, l.strip()[:80]))
    for kind, model, what, why in decl: print('   %-10s %s: %s' % (kind, model, what[:110]))
    check('SUCCESSOR141', not bad, '%d declarations; retired %d; problems %s' % (len(decl), len(retired), bad or 'none'))

print('== P2RUN141: example lines run'); p2run()
print('== R1LOOP141: "A loop that can match empty", the label through a per-pass marker'); r1loop()
print('== XBRACE141: PCRE\'s x{}'); xbrace()
print('== ANSWERS141: every answer that moved since %s, declared' % BASEREV); answers_check()
print('== NAMEGRID141: spelling x occurrences x read kind'); namegrid()
print('== CENSUS141: the old-spelling census, rows from the as-put tables'); census()
print('== ELIDE141: no prose ellipsis in a code span'); elide()
print('== CITES141: every RULING entry cited'); cites()
print('== BLOCKS141: the building-blocks checker'); blocks()
print('== SUCCESSOR141: the chain head\'s declarations'); successor()
nf = [n for n, ok in RESULTS if not ok]
print('predfix141_model: %d checks, %d failed%s' % (len(RESULTS), len(nf), (' (' + ', '.join(nf) + ')') if nf else ''))
sys.exit(1 if nf else 0)
