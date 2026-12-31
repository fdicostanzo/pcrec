#!/usr/bin/env python3
"""tests/captures/split_check.py -- [ENG-TDFA] U4d: the VM-FREE SEARCH (docs/spec/tuning.md 2.63), the artifact whose search ends
at the DFA's answer while its match-here entries stay the VM's (docs/design/dfa_engine/fixcap_design.md section 4).

THE TEXT, over every distinct corpus pattern (byte and utf8) and split_cases.tsv. Two compiles each: pcrec's default (B) and
`-fno-vm-free-search` (D).
  denied     D is never a split
  not split  B is D's text wherever RX_VM_SEARCH is not "dfa"
  here       on a split, every function a match-here entry reaches, and every table and macro it names, is D's text
  edge       on a split, no function the search entries reach takes an `rx_ctx` (the match-here entries and the VM's program
             take one), so a search cannot give up; `_next` and `_next_n` reach one through `__retry` alone
  floor      where the reverse pass has its floor, `search_from` is the floor from that line on: only the pass's bound reads it
  stamps     every VM stamp is D's, but the few that describe the VM's search; the scan's stamps are the group-free twin's
  kept scan  TEMPORARY (D257): where the twin takes the window search and no place of the match admits at most two byte values,
             the split keeps the forward scan, the twin's own with that search and the landmark walk denied; anywhere else it is
             the twin's search. Which patterns those are is asked of libpcre2 (place_model.py), not of pcrec
THE MOVERS (the design's 4.7): the corpus patterns whose default text is not the denied one are those that should move, by a
MODEL that is not pcrec's: docs/design/dfa_engine/dfa_captures/fixcap_fact.py reads the pattern with its own parser and says
whether every group is at a fixed place. It is asked where D's own stamps leave only that open: a VM artifact because of a
group, the `--no-captures` twin a DFA artifact, a prefilter of the pattern's own language. Anywhere else nothing may move.
split_model.tsv holds, by hand, what the model and its own hand table do not read; a pattern neither reads is a FAIL.
Those conditions are the compiler's own word, and a defect ahead of the switch changes both texts alike, so nothing would move and
nothing be asked. split_unasked.tsv therefore holds every VM pattern with a group that the model calls fixed and that was NOT
asked, with the stamp that kept it out; the set must be equal (--unasked FILE writes what was found).
THE ANSWERS: every split pattern, in both artifacts B and D (D's search is the VM's, which few other checks ask of these patterns),
against libpcre2, as fixed_check.py asks a DFA artifact (search from every start, match-here,
find-all by one and by three; every group; nothing written where there is no match).
THE WITNESSES, split_cases.tsv: one row or more per condition of the design's 4.1, per finish and per reader (4.7). Each row says
which form it must take; its `stamps` must hold, and with a check build (--check-build) it must compile there to the same text,
with the records its `records` column names.
THE SEARCH ALONE (--entries BIN, split_entries.c): an artifact that exports the search and no iterator answers as the denied form
does from every start, those past the end and inside a character too.
GIVE-UPS: a row of the `no-give-up` arm holds a text on which D's search gives up and the split's answers as libpcre2 does.

Usage: split_check.py PCREC HARNESS WORKDIR [--check-build BIN] [--entries BIN] [--only text,movers,answers,cases] [-j N]
HARNESS is asked only for a row of split_cases.tsv with a `--harness=` option. `movers` needs libpcre2 (the model's file loads it).
Env: CC, GENCFLAGS, PCRE2_CFLAGS, PCRE2_LIBS. Prints PASS:/FAIL: lines and the trailer; exit 1 on a FAIL."""
import argparse, collections, os, re, shlex, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import place_model  # noqa: E402  (how many byte values a place admits, by libpcre2)
import fixed_check as F  # noqa: E402  (the corpus walk, the subjects, the libpcre2 side, the comparison)
from fixed_check import ok, bad  # noqa: E402
DENY = '-fno-vm-free-search'
# what the compile of 2026-12-29 gives, less a margin: a fall means the population was lost
FLOOR = {'split': 540, 'utf8': 70, 'vm': 2000, 'floor': 60, 'moves': 540, 'matched': 0.9, 'cases': 58, 'kept': 17}
# the stamps that describe the VM's search, and what a split writes there
SEARCH_VM = {'VM_SEARCH', 'VM_RESEED', 'VM_PRUNE_CEILING'}
# D257: the most byte values a place may admit for the window search to look for them
NARROW = 2
SCAN_ALONE = ['--memfn=no-window-search', '-fno-landmark-walk']
# patterns whose landmark lies in a group, so the walk back from it that their group-free twin has is not built
MOST_INSIDE = 4
FAIL_LINES = 5
# how the reverse pass's bound reads the floor
FLOOR_READ = re.compile(r'if \(search_from \? rx_reverse_accepts|subject\[search_from - 1\]|\w*position (?:>|<=|==) search_from\b|size_t reverse_floor = search_from;')


class Art:
    """One artifact: its text, stamps and functions."""
    def __init__(self, text):
        self.text = text
        self.st = dict(re.findall(r'^#define RX_(\w+) +(.*?)\s*$', text, re.M))
        self._f = None

    @property
    def split(self): return self.st.get('VM_SEARCH') == '"dfa"'

    @property
    def code(self):
        """The text without comments and string bodies."""
        return re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])+\'', ' ', self.text, flags=re.S)

    @property
    def funcs(self):
        """name -> (parameters, body) of every function defined in the text."""
        if self._f is None:
            c = re.sub(r'__attribute__\s*\(\((?:[^()]|\([^()]*\))*\)\)', ' ', self.code)
            self._f = {}
            for m in re.finditer(r'^(?!#)([A-Za-z_][^;{}=]*?)\b(\w+)\s*\(([^;{}]*)\)\s*\{', c, flags=re.M):
                d, i = 1, m.end()
                while d and i < len(c):
                    d += (c[i] == '{') - (c[i] == '}')
                    i += 1
                if m[2] not in ('if', 'for', 'while', 'switch'): self._f.setdefault(m[2], (m[3], c[m.end():i]))
        return self._f

    def reach(self, roots, stop=()):
        """The functions reached from `roots`, a function being reached where its name is read: through a call or a pointer."""
        f = self.funcs
        todo = [r for r in roots if r in f]
        seen = set(todo)
        while todo:
            for b in set(re.findall(r'\b[A-Za-z_]\w*\b', f[todo.pop()][1])) & set(f):
                if b not in seen and b not in stop:
                    seen.add(b)
                    todo.append(b)
        return seen

    def data(self, names):
        """The file-level tables, constants and macros the functions `names` read, by name."""
        c, f = self.code, self.funcs
        words = set()
        for n in names: words |= set(re.findall(r'\b[A-Za-z_]\w*\b', f[n][0] + f[n][1]))
        out = {m[2]: m[0] for m in re.finditer(r'^static const ([^;={}()]*?)\b(\w+)(?:\[[^\]]*\])* *= *(?:\{.*?\}|[^;{]*);', c, re.M | re.S)
               if m[2] in words}
        out.update({m[1]: m[0] for m in re.finditer(r'^#define (\w+)(?:\\\n|[^\n])*', self.text, re.M) if m[1] in words})
        return out


HAND = ('rx_match', 'rx_match_caps', 'rx_match_in', 'rx_match_caps_in')
SEARCH = ('rx_search', 'rx_search_in', 'rx__find')


def check_split(d, b, twin):
    """What is wrong with the split `b` beside the denied artifact `d`: a list of strings."""
    out = []
    hd, hb = d.reach(HAND), b.reach(HAND)
    if hd != hb: out.append('here: other functions: %s' % sorted(hd ^ hb))
    else:
        for n in sorted(hd):
            if d.funcs[n] != b.funcs[n]: out.append('here: %s differs' % n)
        x, y = d.data(hd), b.data(hb)
        for n in sorted(set(x) | set(y)):
            if x.get(n) != y.get(n): out.append('here: %s differs' % n)
    if 'rx_match_caps' not in hb or not any('rx_ctx' in b.funcs[n][0] for n in hb): out.append('here: no match-here entry read')
    r = b.reach(SEARCH)
    if 'rx_search' not in r or 'rx_prefilter' not in r: out.append('edge: the search or the scan was not read')
    out += ['edge: a search reaches %s' % n for n in sorted(r) if 'rx_ctx' in b.funcs[n][0]]
    r = b.reach(('rx_next', 'rx_next_n'), stop=('rx__retry',))
    out += ['edge: find-all reaches %s beside the retry' % n for n in sorted(r) if 'rx_ctx' in b.funcs[n][0]]
    body = b.funcs.get('rx_prefilter', ('', ''))[1].split('\n')
    at = [i for i, l in enumerate(body[:-1]) if re.search(r'^ *search_from = \w+;$', l) and 'last_accept_position == (size_t)-1' in body[i + 1]]
    b.floor = bool(at)
    for l in body[at[-1] + 1:] if at else []:
        if 'search_from' in l and not FLOOR_READ.search(l): out.append('floor: read after it: ' + l.strip())
    for k in sorted(set(d.st) | set(b.st)):
        if (k.startswith(('VM_', 'ENGINE', 'STEP_', 'WORK_', 'RESUME_', 'FAST_', 'TRAIL')) or k in ('NCAPS',)) and k not in SEARCH_VM and d.st.get(k) != b.st.get(k):
            out.append('stamps: %s is %s, was %s' % (k, b.st.get(k), d.st.get(k)))
    if b.st.get('VM_RESEED') != '"exact"': out.append('stamps: VM_RESEED is %s' % b.st.get('VM_RESEED'))
    if b.st.get('VM_PRUNE_CEILING') != d.st.get('VM_PRUNE_CEILING') and b.st.get('VM_PRUNE_CEILING') != '"prefilter-window"':
        out.append('stamps: VM_PRUNE_CEILING is %s' % b.st.get('VM_PRUNE_CEILING'))
    if b.st.get('VM_PREFILTER') != '"hybrid"': out.append('stamps: VM_PREFILTER is %s' % b.st.get('VM_PREFILTER'))
    if not re.search(r'\.match_form = NULL|/\* *match_form *\*/ *NULL', b.text): out.append('stamps: match_form is not NULL')
    # a landmark inside a group is not walked back from (the groups' twin has none there): the scan both shapes had before
    b.inside = twin is not None and twin.st.get('DFA_SCAN') == '"landmark-walk"' and b.st.get('DFA_SCAN') == d.st.get('DFA_SCAN') != '"landmark-walk"'
    if twin is not None and twin.st.get('ENGINE') == '"dfa"' and not b.inside:
        for k in sorted(set(twin.st) | set(b.st)):
            if (k in ('DFA_SCAN', 'DFA_START', 'DFA_PREFILTER', 'END_WINDOW') or k.startswith('REQ_')) and twin.st.get(k) != b.st.get(k):
                out.append('stamps: %s is %s, the group-free twin has %s' % (k, b.st.get(k), twin.st.get(k)))
    return out


class T(F.Tools):
    def __init__(self, pcrec, harness, work, trace):
        super().__init__(pcrec, work)
        self.harness, self.trace = harness, trace
        self.places = True   # False without libpcre2: which patterns keep the forward scan is then not asked

    def art(self, exe, opts, pat, args=(), err=None):
        """The Art of one compile, or the message of its refusal."""
        a = [exe, '-p', 'rx', '--features', 'all', '-o', '-', *args]
        a += (['-e', 'utf8'] if 'u' in opts else []) + (['-i'] if 'i' in opts else []) + (['--ucp'] if 'p' in opts else [])
        r = subprocess.run(a + ['--pattern', pat], capture_output=True, timeout=self.t_cc)
        if err is not None: err.append(r.stderr.decode('utf8', 'replace'))
        return Art(r.stdout.decode('latin-1')) if r.returncode == 0 else r.stderr.decode('utf8', 'replace').strip()

    def drive(self, name, art, opts, subs):
        """fixed_drv.c's lines for one artifact, or what went wrong."""
        d = os.path.join(self.work, name)
        os.makedirs(d, exist_ok=True)
        with open(d + '/rx.c', 'w', encoding='latin-1') as f: f.write(art.text)
        r = subprocess.run(self.cc + self.cflags + ['-DART="%s/rx.c"' % d, '-o', d + '/drv', os.path.join(HERE, 'fixed_drv.c')],
                           capture_output=True, text=True, timeout=self.t_cc)
        if r.returncode: return 'does not build: ' + r.stderr[:600]
        r = subprocess.run([d + '/drv', opts], input=F.feed(subs), capture_output=True, text=True, timeout=self.t_run)
        return r.stdout.split('\n')[:-1] if r.returncode == 0 else 'the matcher ended with %d: %s' % (r.returncode, r.stderr[:600])


def text_of(t, opts, pat, args=()):
    """(what is wrong, the split artifact or None, the class, Move) of one pattern."""
    # pcrec itself takes no `--harness=` option
    exe = t.harness if any(x.startswith('--harness=') for x in args) else t.pcrec
    d, b = t.art(exe, opts, pat, [DENY, *args]), t.art(exe, opts, pat, args)
    x, z = (r.text if isinstance(r, Art) else r for r in (d, b))
    twin = t.art(exe, opts, pat, ['--no-captures', *args]) if isinstance(d, Art) and (d.st.get('ENGINE') == '"vm"' or x != z) else None
    res, kept = form_of(d, b, twin, x, z), False
    if res[1] is not None and isinstance(twin, Art) and twin.st.get('DFA_SCAN') == '"cover"':
        # before the twin is held to the split: the kept scan has another twin (D257)
        n = place_model.places(opts, pat) if t.places else None
        kept = min(n) > NARROW if n else not t.places and b.st.get('DFA_SCAN') != '"cover"'
        if kept:
            alone = t.art(exe, opts, pat, ['--no-captures', *SCAN_ALONE, *args])
            res = form_of(d, b, alone, x, z)
            if not isinstance(alone, Art): res[0].append('kept scan: the twin with both searches denied is refused: %.80s' % alone)
        if t.places and not n: res[0].append('kept scan: place_model.py finds no match of it')
    if res[1] is not None: b.kept = kept
    return *res, move_of(d, twin, x != z), d


# did the default text move against the denied one; is only "are the groups at fixed places" open (else nothing may move); groups;
# on a VM artifact that is not asked, the stamp that says why
Move = collections.namedtuple('Move', 'moved asked groups kept_out')
def move_of(d, twin, moved):
    if not isinstance(d, Art): return Move(moved, False, 0, None)
    s = d.st
    out = None
    if s.get('ENGINE') != '"vm"': out = 'not a VM artifact'
    elif 'capture group' not in s.get('ENGINE_WHY', ''): out = 'ENGINE_WHY names no group'
    elif not isinstance(twin, Art) or twin.st.get('ENGINE') != '"dfa"': out = 'the group-free twin is no DFA'
    elif s.get('VM_PREFILTER') != '"hybrid"': out = 'VM_PREFILTER %s, ENGINE_SEL %s' % (s.get('VM_PREFILTER'), s.get('ENGINE_SEL'))
    elif s.get('VM_PREFILTER_LANG') != '"exact"': out = 'VM_PREFILTER_LANG %s' % s.get('VM_PREFILTER_LANG')
    return Move(moved, out is None, int(s.get('NCAPS', '1')) - 1, out if s.get('ENGINE') == '"vm"' else None)


def form_of(d, b, twin, x, z):
    """(what is wrong, the split artifact or None, the class) from the two artifacts and their texts."""
    why = ['denied: the denied artifact is a split'] if isinstance(d, Art) and d.split else []
    if not isinstance(b, Art) or not isinstance(d, Art):
        return why + (['not split: the default and the denied compile do not end alike: %.80s / %.80s' % (z, x)] if x != z else []), None, 'refused'
    if not b.split:
        cls = 'vm' if 'VM_SEARCH' in b.st else 'dfa'
        # the design's one exception (4.5): the machine with the lookarounds in it proves that nothing matches, so the
        # DFA answers that alone, as it does for the group-free twin
        if cls == 'dfa' and 'VM_SEARCH' in d.st: return why + ([] if b.st['DFA_SCAN'] == '"empty"' else ['not split: a DFA artifact']), None, 'empty'
        return why + (['not split: it is not the denied artifact'] if x != z else []), None, cls
    return why + check_split(d, b, twin if isinstance(twin, Art) else None), b, 'split'


def model(root):
    """verdict(opts, pattern, groups) -> True where every group is at a fixed place, False, or None for what is not read."""
    os.environ['SPIKE_DIR'] = os.path.join(root, 'studies/dfacap_spike')
    sys.path.insert(0, os.path.join(root, 'docs/design/dfa_engine/dfa_captures'))
    import fixcap_fact as M
    theirs = M.load_hand(os.path.join(os.path.dirname(M.__file__), 'fixcap_hand.tsv'))
    hand = {}
    for l in open(os.path.join(HERE, 'split_model.tsv'), encoding='utf8'):
        if l.startswith('#') or not l.strip(): continue
        o, says, pat, _ = l.rstrip('\n').split('\t')
        hand[o, pat.encode('utf8')] = {'moves': True, 'stays': False}[says]

    def verdict(opts, pat, groups, asked=True):
        if asked and (opts, pat) in hand: return hand.pop((opts, pat))
        utf = 'u' in opts
        # the model's class escapes and names are ASCII's: under UCP in utf8 their members have several lengths
        if utf and ('p' in opts or b'(*UCP)' in pat) and re.search(rb'\\[dDwWsSbB]|\[:', pat): return None
        try:
            tree, n = M.parse(pat, 'i' if 'i' in opts else '', utf)
            if n != groups: return None
            return all(f[0] in ('dead', 'fixed') for f in M.group_facts(tree, n, utf, None))
        except (M.tdfa.Unsupported, RecursionError, ValueError):   # ValueError: a node it parses and has no width for, a call
            h = theirs.get(pat.decode('latin-1').encode('unicode_escape').decode())
            return None if h is None else all(f[0] in ('dead', 'fixed') for f in M.parse_render(h['groups']))
    return verdict, hand


def unasked(found, write):
    """The patterns kept from the model's question that it calls fixed, against split_unasked.tsv; True when they are the same."""
    if write:
        with open(write, 'w', encoding='utf8') as f: f.writelines(x + '\n' for x in sorted(found))
    want = {l.rstrip('\n') for l in open(os.path.join(HERE, 'split_unasked.tsv'), encoding='utf8') if l.strip() and not l.startswith('#')}
    for what, rows in (('kept out and not listed', sorted(found - want)), ('listed and no longer kept out so', sorted(want - found))):
        for x in rows[:FAIL_LINES]: bad('movers: split_unasked.tsv: %s: %s' % (what, x.replace('\t', ' ')))
        if len(rows) > FAIL_LINES: bad('movers: split_unasked.tsv: %s: %d more' % (what, len(rows) - FAIL_LINES))
    return found == want


def movers(root, rows, res, write=None):
    verdict, hand = model(root)
    n, wrong, unread, out = collections.Counter(), [], [], set()
    for (o, p), m in zip(rows, res):
        if not m.asked:
            if m.kept_out and m.groups and verdict(o, p, m.groups, False):
                out.add('%s\t%s\t%s' % (o, m.kept_out, p.decode('latin-1').encode('unicode_escape').decode()))
            if m.moved: wrong.append('%s %r moves, and its groups are not all that is in the way' % (o, p))
            continue
        v = verdict(o, p, m.groups)
        n['asked'] += 1
        if v is None: unread.append('%s %r (%s)' % (o, p, 'moves' if m.moved else 'stays'))
        elif v != m.moved: wrong.append('%s %r %s, the model says it %s' % (o, p, *(('moves', 'stays') if m.moved else ('stays', 'moves'))))
        else: n['moves' if v else 'stays'] += 1
    for w in wrong[:FAIL_LINES]: bad('movers: ' + w)
    if len(wrong) > FAIL_LINES: bad('movers: %d more' % (len(wrong) - FAIL_LINES))
    if hand: bad('movers: split_model.tsv names what is not asked: %r' % sorted(hand)[:5])
    same = unasked(out, write)
    if unread: bad('movers: %d of %d patterns are read by neither the model nor split_model.tsv: %s' % (len(unread), n['asked'], '; '.join(unread[:20])))
    elif n['moves'] < FLOOR['moves']: bad('movers: only %d patterns that move were asked of the model, floor %d' % (n['moves'], FLOOR['moves']))
    elif not wrong and not hand and same:
        ok('movers: %d patterns move and %d stay as the model says; %d more it calls fixed were not asked, each for its listed stamp' %
           (n['moves'], n['stays'], len(out)))


def cases():
    """The rows of split_cases.tsv, each a dict."""
    out, head = [], None
    for l in open(os.path.join(HERE, 'split_cases.tsv'), encoding='utf8'):
        if l.startswith('#') or not l.strip(): continue
        x = l.rstrip('\n').split('\t')
        if head is None: head = x; continue
        if len(x) != len(head): raise SystemExit('split_cases.tsv: %d fields, not %d: %s' % (len(x), len(head), l))
        r = dict(zip(head, x))
        r['args'] = [] if r['args'] == '-' else r['args'].split()
        r['subs'] = [] if r['subjects'] == '-' else [
            s.encode('latin-1', 'backslashreplace').decode('unicode_escape').encode('utf8') for s in r['subjects'].split('|')]
        out.append(r)
    return out


def grown(s):
    """`<30*a>` in a subject stands for thirty of them."""
    return re.sub(rb'<(\d+)\*([^>]+)>', lambda m: int(m[1]) * m[2], s)


ALONE = [('byte', '(a)b'), ('utf8', '(é)b'), ('utf8', '(.)b'), ('byte', '(foo)[a-z]*(bar)'), ('byte', '(a)(b)$')]


def search_alone(t, exe):
    """`-Wno-unused-function`: a split that exports the search alone still carries the program its match-here entries would run
    (no option of pcrec asks for such an artifact)."""
    n = 0
    for enc, pat in ALONE:
        out = []
        for form in ('split', 'denied'):
            r = subprocess.run([exe, enc, form, pat], capture_output=True, timeout=t.t_cc)
            f = os.path.join(t.work, 'alone_%s.c' % form)
            with open(f, 'wb') as h: h.write(r.stdout)
            if r.returncode or b'__find' in r.stdout or (b'RX_VM_SEARCH "dfa"' in r.stdout) != (form == 'split'):
                out.append('not the artifact asked for: ' + r.stderr.decode('utf8', 'replace')[:200])
                break
            c = subprocess.run(t.cc + t.cflags + ['-Wno-unused-function', '-DPROBE="%s"' % f, '-o', f[:-2], os.path.join(HERE, 'split_entries.c')],
                               capture_output=True, text=True, timeout=t.t_cc)
            out.append(subprocess.run([f[:-2]], capture_output=True, text=True, timeout=t.t_run).stdout if c.returncode == 0 else c.stderr[:300])
        if len(out) != 2 or out[0] != out[1] or '1,' not in out[0]: bad('search alone: %s %s: %r' % (enc, pat, out)[:600])
        else: n += 1
    if n == len(ALONE): ok('search alone: %d artifacts with no iterator answer as the denied form from every start' % n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pcrec'); ap.add_argument('harness'); ap.add_argument('work')
    ap.add_argument('--check-build')
    ap.add_argument('--entries')
    ap.add_argument('--only', default='text,movers,answers,cases')
    ap.add_argument('--unasked', help='write the rows of split_unasked.tsv as found here')
    ap.add_argument('--list', help='write a line per split corpus pattern here: opts, pattern in hex')
    ap.add_argument('-j', type=int, default=os.cpu_count() or 4)
    a = ap.parse_args()
    t = T(os.path.abspath(a.pcrec), os.path.abspath(a.harness), os.path.abspath(a.work), a.check_build and os.path.abspath(a.check_build))
    only = a.only.split(',')
    t.places = only != ['text'] and place_model.NAME is not None
    with ThreadPoolExecutor(a.j) as pool:
        def bounded(f):
            def g(x):
                try: return f(x)
                except subprocess.TimeoutExpired as e: return 'ran out of time: %s' % e.cmd[0]
            return g

        def ask(tag, rows):
            """rows: (opts, pattern, artifact, subjects); one Verdict each against libpcre2."""
            def one(ir):
                i, (opts, pat, art, subs) = ir
                got = t.drive('%s%d' % (tag, i), art, opts, subs)
                return F.compare(got if isinstance(got, str) else (got, False, None), F.libpcre2(t, opts, pat, subs), subs)
            return [F.Verdict(v, 0, False, 0) if isinstance(v, str) else v for v in pool.map(bounded(one), enumerate(rows))]

        if {'text', 'movers', 'answers'} & set(only):
            pop = {}
            for rel, row in sorted(F.emit_sweep.corpus_rows(t.pcrec, F.ROOT, t.t_cc), key=F.walk_order):
                fl = row['flags']
                pat = F.emit_sweep.decode_escape(row['pattern'])
                if b'\0' in pat: continue
                o = ('u' if row['encoding'].startswith('utf') else '') + ('i' if 'i' in fl else '') + ('p' if 'u' in fl else '')
                pop[o or '-', pat] = None
            subs = {(o, p): s for o, p, s in F.corpus(t)}
            rows = list(pop)
            res = list(pool.map(bounded(lambda r: text_of(t, *r)), rows))
            res = [([r], None, 'refused', Move(False, False, 0, None), None) if isinstance(r, str) else r for r in res]
            n = collections.Counter(x[2] for x in res)
            sp = [(r, x[1]) for r, x in zip(rows, res) if x[1] is not None]
            was = [x[4] for x in res if x[1] is not None]
            if a.list:
                with open(a.list, 'w') as f: f.writelines('%s\t%s\n' % (o, p.hex()) for (o, p), _ in sp)
            by = collections.defaultdict(list)
            for r, (why, *_) in zip(rows, res):
                for w in why: by[w.split(':')[0]].append((r, w))
            for k, v in by.items():
                for r, w in v[:FAIL_LINES]: bad('text: %s %r: %s' % (r[0], r[1], w))
                if len(v) > FAIL_LINES: bad('text: %s: %d more' % (k, len(v) - FAIL_LINES))
            nu, nf = sum('u' in r[0] for r, _ in sp), sum(b.floor for _, b in sp)
            nk = sum(b.kept for _, b in sp)
            ni = [r[1] for r, b in sp if b.inside]
            if len(ni) > MOST_INSIDE: bad('text: %d split patterns have another scan than their group-free twin: %r' % (len(ni), ni))
            got = {'split': len(sp), 'utf8': nu, 'vm': n['vm'], 'floor': nf, 'kept': nk}
            low = {k: v for k, v in got.items() if v < FLOOR[k]}
            if low: bad('text: the population fell: %r, floors %r' % (low, {k: FLOOR[k] for k in low}))
            elif not by:
                ok('text: %d corpus patterns: %d split (%d utf8, %d with a floor in the reverse pass, %d with the forward scan kept), %d on the VM and not split, '
                   '%d DFA artifacts, %d proved to match nothing, %d refused alike' %
                   (len(rows), len(sp), nu, nf, nk, n['vm'], n['dfa'], n['empty'], n['refused']))
            if 'movers' in only: movers(F.ROOT, rows, [x[3] for x in res], a.unasked)
            if 'answers' in only:
                ar = [(o, p, b, F.near(subs.get((o, p), []), o, p)) for (o, p), b in sp]
                ad = [(o, p, d, s) for (o, p, _, s), d in zip(ar, was)]
                v = ask('corpus', ar + ad)
                w = F.report('answers', ar, v[:len(ar)]) + F.report('answers under ' + DENY, ad, v[len(ar):])
                v, vd = v[:len(ar)], v[len(ar):]
                hit = sum(x.matches > 0 for x in v)
                if hit < FLOOR['matched'] * len(ar): bad('answers: of %d patterns only %d matched on a subject' % (len(ar), hit))
                elif not w:
                    ok('answers: %d split patterns, %d subjects, %d matches (%d patterns matched), and the %d artifacts of %s, %d matches: '
                       'every group as libpcre2 has it' %
                       (len(ar), sum(x.nsub for x in v), sum(x.matches for x in v), hit, len(vd), DENY, sum(x.matches for x in vd)))
        if 'cases' in only:
            rows = cases()
            def one(r):
                p = r['pattern'].encode('utf8')
                why, b, cls, *_ = text_of(t, r['opts'], p, r['args'])
                if cls != r['form']: why = why + ['the form is %s, not %s' % (cls, r['form'])]
                b = b or t.art(t.harness, r['opts'], p, r['args'])
                if isinstance(b, str): return why + [b], None
                for kv in [] if r['stamps'] == '-' else r['stamps'].split(';'):
                    k, v = kv.split('=')
                    if b.st.get(k, '').strip('"') != v: why = why + ['%s is %s, not %s' % (k, b.st.get(k), v)]
                # a split's search has no attempt loop: its scan is no retry's edge (entries.c's rank R3)
                if r['arm'] == 'rank' and 'always_inline)) int rx_prefilter(' in b.text:
                    why = why + ['the scan is forced inline, ranked as a retry would re-enter it']
                if t.trace:
                    err = []
                    c = t.art(t.trace, r['opts'], p, r['args'], err)
                    if isinstance(c, str): why = why + ['the check build refuses it: ' + c[-200:]]
                    elif c.text != b.text: why = why + ['the check build writes another text']
                    lines = err[0].split('\n')
                    for x in [] if r['records'] == '-' else r['records'].split(';'):
                        want, x = x[0] != '!', x.lstrip('!').replace(' ', '\t')
                        if want != any(re.search(x, l) for l in lines): why = why + ['%s record %s' % ('no' if want else 'a', x)]
                return why, b
            res = [([x], None) if isinstance(x, str) else x for x in pool.map(bounded(one), rows)]
            wrong = [(r, w) for r, (w, _) in zip(rows, res) if w]
            for r, w in wrong: bad('cases: %s %s %s: %s' % (r['arm'], ' '.join(r['args']), r['pattern'], '; '.join(w[:3])))
            arms = {r['arm'] for r in rows}
            if len(rows) < FLOOR['cases']: bad('cases: only %d rows' % len(rows))
            elif not wrong:
                ok('cases: %d rows in %d arms take the form, the stamps%s they name' %
                   (len(rows), len(arms), ' and the check build\'s records' if t.trace else ''))
            ar = [(r['opts'], r['pattern'].encode('utf8'), b, F.near(r['subs'], r['opts'], r['pattern'].encode('utf8')) if r['arm'] != 'no-give-up' else [grown(s) for s in r['subs']], r)
                  for r, (_, b) in zip(rows, res) if b is not None and r['subs']]
            plain = [x[:4] for x in ar if x[4]['arm'] != 'no-give-up']
            v = ask('case', plain)
            w = F.report('cases', plain, v)
            quiet = [r[1] for r, x in zip(plain, v) if not x.matches and not x.why]
            if quiet: bad('cases: matched on no text: %r' % quiet)
            elif not w: ok('cases: %d patterns, %d subjects, %d matches: every group as libpcre2 has it' %
                           (len(plain), sum(x.nsub for x in v), sum(x.matches for x in v)))
            n = 0
            hard = [x for x in ar if x[4]['arm'] == 'no-give-up']
            for i, (o, p, b, s, r) in enumerate(hard):
                want = F.libpcre2(t, o, p, s)
                got, was = t.drive('hard%d' % i, b, o, s), t.drive('was%d' % i, t.art(t.pcrec, o, p, [DENY, *r['args']]), o, s)
                if isinstance(got, str) or isinstance(was, str) or isinstance(want, str): bad('no-give-up: %r: %s' % (p, next(x for x in (got, was, want) if isinstance(x, str)))); continue
                cols = lambda l: [l.split('|')[k] for k in (0, 2, 3)]
                if [cols(l) for l in got] != [cols(l) for l in want]: bad('no-give-up: %r: the search and find-all are not libpcre2\'s' % p)
                elif not all('rc-' in l.split('|')[0] for l in was): bad('no-give-up: %r: the denied search does not give up, so the row shows nothing' % p)
                else: n += 1
            if n and n == len(hard): ok('no-give-up: %d patterns whose denied search gives up are answered' % n)
            elif not hard: bad('no-give-up: no row')
            if a.entries: search_alone(t, os.path.abspath(a.entries))
    print('checks passed: %d\nchecks failed: %d' % (F.npass, F.nfail))
    return 1 if F.nfail else 0


if __name__ == '__main__':
    sys.exit(main())
