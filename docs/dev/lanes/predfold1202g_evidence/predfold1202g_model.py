#!/usr/bin/env python3
r"""predfold1202g_model.py -- lane predfold1202g's evidence, the NEW CHAIN HEAD (successor of predfold1202f_model.py).

Cut b077f6219 (lane/pred-rev28). Premise (verified at the cut): pred_doc_lint "failed 0"; predfold1202f_model
"12 checks, 1 failed (SUCC1202F)". The respell is commit RESPELL below (respell.py --apply, nothing else).

Checks (one sabotage plant per check, PREDFOLD1202G_SABOTAGE=sN; most plants on the documents' text in memory):
  SUCC1202G     predfold1202f_model.py re-run (its census.out restored after, a historical file): every FAIL line
                declared, by its own text, in predfold1202g_succ_decl.tsv (with its reason); none declared but not
                seen; its last line as declared.                                     plant s1: an undeclared FAIL
  CENSUS1202G   the moved names in code spans of the six files, at the cut and now, by THIS file's scanner: OLD (a
                moved name standing alone, no home in front) and NEW (`sys.import`, `date.days`, ...); every OLD left
                classified: DETAILS (any details-file span), QUOTE (inside a prose double quote), DEF (`NAME(…) :=`),
                USER (a name the piece binds), WARNNAME (`pcrec.warn.<state>`), KEEP (respell.py's list, by span);
                none UNLISTED in a base file; no doubled home (`sys.sys.`). Writes census.out.
                                                                  plant s2 (document): `sys.options.on(` put back to `options.on(`
  MODULE1202G   every library piece has one `module:` line, none `?`, equal to modules.tsv; for a piece whose
                heading is a list of names each name's home, from the RECORD's asked table (parsed here from the
                record text), equals the module line or is said in the piece; a heading prefix matches its module;
                every READING row names a name the table did not place, and the core default-set piece lists it.
                                                                  plant s3 (document): `range`'s module made `pcrec.text`
  NOGOBACK1202G the two lines "Into A's choices" and the three earlier lines of core/patterns/no-go-back PARSED: each
                program parenthetical compared with the program declared run (PROGRAMS), translated (`::` ->
                `(*SKIP)`, `..` -> nothing), run through libpcre2, every printed WHOLE / SEARCHED / FIND-ALL compared;
                the piece says `::` forbids going back INTO A's choices; no base sentence says WHOLE never changes.
                                                                  plant s4 (document): `abc`@1 made `abc`@0
  CITES1202G    the three record entries of the range cited (`(record: "<title>")`) in the details entry of EVERY tag
                their record `tags:` line gives; the ruling with his words verbatim; the no-go-back and sequence-mark
                RULING entries also at core/patterns/no-go-back.           plant s5 (document): one citation dropped
  ATOMIC1202G   every `(?>A)B` line of the six files marked the manager's equation, corrected 2026-12-02; no base line
                equates `::` with atomic.                                  plant s6 (document): `::` called atomic
  R1_1202G      the respell moves no answer: every line the respell commit changed equals its cut line once the homes
                are taken off (`sys.`/`date.`/`file.`/`text.` before a moved name); every base answer line now, homes
                taken off, was an answer line at the cut, but the two new no-go-back lines.  plant s7 (document): an answer altered
  R2_1202G      no name clash: under `{*} := pcrec` the bare names (the first level, the manager's placements, the
                eight sub-namespace names) are distinct, and no family or `sys` member shares a spelling with a bare
                name or another family's member (from the record's table).  plant s8: `left` added to the family `text`
  R3_1202G      `{*} := pcrec.sys` brings exactly five names: the library pieces whose module is `pcrec.sys` name
                exactly `import`, `export`, `options`, `warn`, `eval`; the core says so.
                                                                  plant s9 (document): `param`'s module made `pcrec.sys`
  HELD1202G     the NOT RULED slugs (brief) counted in the base files at the cut and now: unchanged; `(*COMMIT)`,
                `(*PRUNE)` only parked or refused.                         plant s10: one slug written in
  LINT1202G     pred_doc_lint ends "failed 0".                             plant s11: the verdict line replaced
Verdict: the last line `predfold1202g_model: N checks, F failed`; exit non-zero iff F > 0.
Run from the worktree root: timeout 900 python3 -I -B <this file>
"""
import importlib.util, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
LANES = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(LANES, 'rxmodel_evidence'))
import pcre2h as P  # noqa: E402
CUT, RESPELL = 'b077f6219', '6191fc890'
SAB = set(os.environ.get('PREDFOLD1202G_SABOTAGE', '').split(',')) - {''}
def sab(n): return n in SAB or 'all' in SAB
def R(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def G(rev, p): return subprocess.run(['git', '-C', ROOT, 'show', '%s:%s' % (rev, p)], capture_output=True, text=True, check=True).stdout
def norm(t): return ' '.join(t.split())
DP = 'docs/design/predicates/'
NAMES = ('core', 'library', 'parked', 'core_details', 'library_details', 'parked_details')
BASE = ('core', 'library', 'parked')
NOW = {n: R(DP + n + '.md') for n in NAMES}
OLD = {n: G(CUT, DP + n + '.md') for n in NAMES}
REC = R('docs/design/plan_row_bodies/COND-FAMILY.md')
T1 = '2026-12-02 MANAGER — `A :: B` of 2026-11-17 was not atomic: my equation corrected (his question)'
T2 = '2026-12-02 OWNER RULING — pcrec-first-level: adopt (a short first level; `sys` and families one level down)'
T3 = '2026-12-02 MANAGER — predfold1202f merged; a told statement of mine WITHDRAWN (`::` does change WHOLE answers)'
TN = "2026-12-02 OWNER RULING — no-go-back: yes (PCRE's (*SKIP) at the written point); spelling lean `::`, with `..` for the sequence"
TS = '2026-12-02 OWNER RULING — sequence-mark: `..` the sequence, `::` no-go-back, no spacing rule'
LAST_IN_RANGE = T3
NGB = 'core/patterns/no-go-back'
RESULTS = []
def check(name, ok, detail=''):
    RESULTS.append((name, ok)); print('%s %s%s' % ('PASS' if ok else 'FAIL', name, (': ' + detail) if detail else ''))
def piece(text, tag):
    m = re.search(r'^### .*\[' + re.escape(tag) + r'\].*$', text, re.M); assert m, tag
    e = text.find('\n### ', m.end()); e2 = text.find('\n## ', m.end())
    ends = [x for x in (e, e2) if x >= 0]; return text[m.start():min(ends) if ends else len(text)]
def entry(det, tag):
    m = re.search(r'^## ' + re.escape(tag) + ' — ', det, re.M)
    if not m: return None
    e = det.find('\n## ', m.end()); return det[m.start():e if e > 0 else len(det)]
def field(seg, name):
    k = seg.find('\n%s:' % name)
    if k < 0: return ''
    ks = [x for x in (seg.find('\n' + f + ':', k + 1) for f in ('rulings', 'rejected', 'readings', 'evidence', 'history')) if x > k]
    return seg[k:min(ks) if ks else len(seg)]
def recblock(title):
    i = REC.index('### ' + title); j = REC.find('\n### ', i + 1); return REC[i:j if j > 0 else len(REC)]

# ---------- code spans and program text (this file's own scanner, predfold1202f's) ----------
def code_spans(text):
    """(line number, offset, span text) of inline code spans outside fences; a span may wrap onto the next line."""
    out, fence, buf, start, off, pos = [], False, None, 0, 0, 0
    for i, ln in enumerate(text.split('\n'), 1):
        if ln.lstrip().startswith(('```', '~~~')): fence = not fence; buf = None; pos += len(ln) + 1; continue
        if fence: pos += len(ln) + 1; continue
        if buf is not None and (not ln.strip() or ln.lstrip().startswith(('- ', '#'))): buf = None
        parts = ln.split('`'); col = 0
        for k, seg in enumerate(parts):
            if k == 0:
                if buf is not None: buf += '\n' + seg
                col += len(seg); continue
            if buf is None: buf, start, off = '', i, pos + col
            else: out.append((start, off, buf)); buf = None
            col += 1
            if buf is not None: buf += seg
            col += len(seg)
        pos += len(ln) + 1
    return out
def program_text(span):
    """span with rx literal text and string text blanked (holes `${…}` in rx are program text again)."""
    out, st, i = [], ['P'], 0
    while i < len(span):
        c, m = span[i], st[-1]
        if m == 'P':
            if c == '/': st.append('R'); out.append(' ')
            elif c == '"': st.append('S'); out.append(' ')
            elif c == '}' and len(st) > 1: st.pop(); out.append(' ')
            else: out.append(c)
            i += 1; continue
        if c == '\\': out.append('  '); i += 2; continue
        if m == 'R' and span.startswith('${', i): st.append('P'); out.append('  '); i += 2; continue
        if (m == 'R' and c == '/') or (m == 'S' and c == '"'): st.pop()
        out.append(' '); i += 1
    return ''.join(out)[:len(span)]

# ---------- the record's asked table (parsed from the record, not from the documents) ----------
def record_table():
    t = norm(recblock(T2))
    a = t[t.index('FIRST LEVEL'):t.index('plus the sub-namespace names')]
    first = set(re.findall(r'`([^`]+)`', a)); first = {w for x in first for w in x.split()}
    today = set(re.findall(r'`(\w+)`', t[t.index('plus the sub-namespace names'):t.index('as today')]))
    s = t[t.index('`sys`:'):]; s = s[:s.index(';')]
    sysm = set(re.findall(r'`(\w+)`', s)) - {'sys'}
    fam = {}
    f = t[t.index('families `date`'):t.index('one level of families')]
    for m in re.finditer(r'`(\w+)`(?: \(([^)]*)\))?', f):
        fam[m.group(1)] = set(re.findall(r'`(\w+)`', m.group(2) or ''))
    return first, today, sysm, fam
FIRST, TODAY, SYSM, FAM = record_table()
HOMES = {**{n: 'sys' for n in SYSM}, **{n: f for f, ms in FAM.items() for n in ms}}
SUBNS = TODAY | {'sys'} | set(FAM)

# ---------- SUCC1202G ----------
def succ():
    m = os.path.join(LANES, 'predfold1202f_evidence', 'predfold1202f_model.py')
    co = os.path.join(LANES, 'predfold1202f_evidence', 'census.out')
    keep = open(co, 'rb').read()
    try:
        p = subprocess.run([sys.executable, '-I', '-B', m], cwd=ROOT, capture_output=True, text=True, timeout=900)
    finally:
        open(co, 'wb').write(keep)
    out = p.stdout.rstrip('\n').split('\n')
    fails = [l for l in out if l.startswith('FAIL ')]
    if sab('s1'): fails.append('FAIL PLANTED: an undeclared FAIL line')
    decl = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'predfold1202g_succ_decl.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    want = {d[1]: d[2] for d in decl if d[0] == 'FAIL'}
    last = [d[1] for d in decl if d[0] == 'LAST']
    und = [f for f in fails if f not in want]; stale = [w for w in want if w not in fails]
    noreason = [w for w, r in want.items() if not r.strip()]
    print('   predfold1202f_model.py rc %d; last line: %s' % (p.returncode, out[-1]))
    print('   FAIL lines %d: declared %d, undeclared %d, declared but not seen %d' % (len(fails), len(want), len(und), len(stale)))
    for u in und: print('   UNDECLARED: %s' % u[:300])
    for s in stale: print('   NOT SEEN: %s' % s[:300])
    ok = not und and not stale and not noreason and last == [out[-1]] and (p.returncode != 0) == bool(fails)
    check('SUCC1202G', ok, '%d FAIL lines, all declared by their text (last: %s)' % (len(fails), out[-1]) if ok else '%d undeclared, %d not seen, last %s' % (len(und), len(stale), out[-1]))

# ---------- CENSUS1202G ----------
MOVED = sorted(HOMES, key=len, reverse=True)
OLDTOK = re.compile(r'(?<![\w.$@<>\-])(pcrec\.)?(' + '|'.join(MOVED) + r')\b(?!-)')
NEWTOK = re.compile(r'(?<![\w.$@<>\-])(?:pcrec\.)?(sys|date|file|text)\.(' + '|'.join(MOVED) + r')\b')
def keep_list():
    spec = importlib.util.spec_from_file_location('rs1202g', os.path.join(HERE, 'respell.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m.KEEP
def quoted_at(text):
    """offsets inside a prose double quote (outside code spans), tracked per paragraph."""
    inq = bytearray(len(text) + 1); q = incode = False; pos = 0
    for ln in text.split('\n'):
        s = ln.lstrip()
        if not ln.strip() or s.startswith(('- ', '#', '|')) or re.match(r'^[a-z]+:', ln):
            q = False; incode = False if not ln.strip() or s.startswith('#') else incode
        for k, c in enumerate(ln):
            if c == '`': incode = not incode
            elif c == '"' and not incode: q = not q
            inq[pos + k] = q
        pos += len(ln) + 1
    return inq
def piece_bounds(text):
    hs = [m.start() for m in re.finditer(r'^#{2,3} ', text, re.M)] + [len(text)]
    return list(zip(hs, hs[1:]))
HAND = {  # (file, span) -> reason: a moved name written without its home ON PURPOSE in this fold's own sentences
    ('core', 'options.on(…)'): "under `{*} := pcrec.sys` (the control names bare), or the compile error of a name one level down written bare",
    ('core', 'export(…)'): 'under `{*} := pcrec.sys` (the control names bare)',
    ('core', 'options'): 'the member named as not bare under `{*} := pcrec` (core/modules/default-set/members)',
    ('library', 'eval'): 'the member or the option named (`sys.eval` bare only under `{*} := pcrec.sys`; the `eval` switch of `sys.options`)',
}
def census_one(name, text, keep):
    inq = quoted_at(text); bounds = piece_bounds(text)
    cls = dict.fromkeys(('DETAILS', 'QUOTE', 'DEF', 'USER', 'WARNNAME', 'KEEP', 'MEMBER', 'HAND', 'UNLISTED'), 0)
    rows, old, new, dbl = [], 0, 0, 0
    for ln, off, sp in code_spans(text):
        pg = program_text(sp)
        new += sum(1 for m in NEWTOK.finditer(pg))
        dbl += len(re.findall(r'\b(sys|date|file|text)\.(sys|date|file|text)\.', pg))
        for m in OLDTOK.finditer(pg):
            old += 1; nm = m.group(2)
            pb = next((t[a:b] for a, b in [bounds[i] for i in range(len(bounds))] for t in [text] if a <= off < b), '')
            if name.endswith('_details'): c = 'DETAILS'
            elif (name, '`%s`' % sp) in keep: c = 'KEEP'
            elif sp == nm and re.search(r'`(pcrec\.)?%s`|family `%s`' % (HOMES[nm], HOMES[nm]), text.split('\n')[ln - 1]): c = 'MEMBER'
            elif (name, sp) in HAND: c = 'HAND'
            elif inq[off]: c = 'QUOTE'
            elif m.group(1) and re.match(r'pcrec\.warn\.(?!off\b|on\b|error\b)\w', pg[m.start():]): c = 'WARNNAME'
            elif not m.group(1) and re.match(r'\s*(\([^()]*\))?\s*:=', pg[m.end():]): c = 'DEF'
            elif re.search(r'(?<![\w.])' + nm + r'\s*(\([^()]*\))?\s*:=', pb) and not (name == 'library' and re.search(r'^### [^\n]*\b' + nm + r'\b[^\n]*\[lib/', pb)): c = 'USER'
            else: c = 'UNLISTED'
            cls[c] += 1; rows.append((ln, c, nm, sp.replace('\n', ' ')[:120]))
    return rows, cls, old, new, dbl
def census():
    now = dict(NOW); keep = keep_list()
    if sab('s2'): now['library'] = now['library'].replace('`sys.options.on("dot-all")`', '`options.on("dot-all")`', 1)
    bad, lines = [], ['# predfold1202g census: the moved names (pcrec-first-level) in code spans per file, at the cut and now: OLD',
                      '# (no home in front), NEW (`sys.`, `date.`, `file.`, `text.` in front); every OLD left with its class (CENSUS1202G rules)']
    tot = [0, 0, 0, 0]
    for n in NAMES:
        _, c0, o0, n0, _ = census_one(n, OLD[n], keep)
        rows, c1, o1, n1, d1 = census_one(n, now[n], keep)
        tot = [tot[0] + o0, tot[1] + o1, tot[2] + n0, tot[3] + n1]
        lines.append('%s.md: OLD %d -> %d; NEW %d -> %d; doubled homes %d; OLD now by class: %s' % (n, o0, o1, n0, n1, d1, ', '.join('%s %d' % kv for kv in c1.items() if kv[1])))
        print('   ' + lines[-1])
        if c1['UNLISTED']: bad.append('%s: %d unlisted' % (n, c1['UNLISTED']))
        if d1: bad.append('%s: %d doubled homes' % (n, d1))
        lines += ['  %s.md:%d\t%s\t%s\t%s' % (n, a, c, nm, sp) for a, c, nm, sp in rows]
    lines.insert(2, '# totals: OLD %d -> %d; NEW %d -> %d' % tuple(tot))
    print('   totals: OLD %d -> %d; NEW %d -> %d' % tuple(tot))
    for r in [l for l in lines if '\tUNLISTED\t' in l][:5]: print('   ' + r)
    if not sab('s2'):
        open(os.path.join(HERE, 'census.out'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    check('CENSUS1202G', not bad, 'every remaining old spelling classified (census.out); none unlisted in a base file; no doubled home' if not bad else str(bad))

# ---------- MODULE1202G ----------
def lib_pieces(text):
    out = []
    for m in re.finditer(r'^### (.*?)   \[(lib/[a-z/\-]+)\].*$', text, re.M):
        body = piece(text, m.group(2))
        mods = re.findall(r'^module: (.*)$', body, re.M)
        out.append((m.group(2), m.group(1), mods, body))
    return out
def module_check():
    lib = NOW['library']
    if sab('s3'): lib = lib.replace('see: core/values/comparisons lib/counting/some\nmodule: pcrec\n', 'see: core/values/comparisons lib/counting/some\nmodule: pcrec.text\n', 1) if 'see: core/values/comparisons lib/counting/some\nmodule: pcrec\n' in lib else re.sub(r'(### range   \[lib/sets/range\][^#]*?\nmodule: )pcrec\n', r'\1pcrec.text\n', lib, count=1)
    rows = {l.split('\t')[0]: l.rstrip('\n').split('\t')[1:] for l in open(os.path.join(HERE, 'modules.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')}
    ds = norm(piece(NOW['core'], 'core/modules/default-set'))
    bad, nnames = [], 0
    pcs = lib_pieces(lib)
    if set(rows) != {t for t, _, _, _ in pcs}: bad.append('modules.tsv and the pieces differ: %s' % (set(rows) ^ {t for t, _, _, _ in pcs}))
    for tag, name, mods, body in pcs:
        if len(mods) != 1 or mods[0] == '?': bad.append('%s: module lines %s' % (tag, mods)); continue
        mod = mods[0]
        if tag in rows and rows[tag][0] != mod: bad.append('%s: module %s, modules.tsv %s' % (tag, mod, rows[tag][0]))
        if not re.fullmatch(r'[a-z_][\w.]*(, [a-z_][\w.]*)*', name): continue
        for k, nm in enumerate(x.strip() for x in name.split(',')):
            nnames += 1
            parts = nm.split('.')
            leaf = parts[1] if parts[0] in SUBNS and len(parts) > 1 else parts[0]
            prefix = parts[0] if parts[0] in SUBNS and len(parts) > 1 else ''
            if leaf in HOMES: want = 'pcrec.' + HOMES[leaf]
            elif prefix in TODAY or prefix == 'json': want = 'pcrec.' + prefix
            elif leaf in FIRST: want = 'pcrec'
            else:
                want = 'pcrec' if 'READING' in rows.get(tag, ['', ''])[1] else None
                if want is None: bad.append('%s: %s placed by nobody' % (tag, nm)); continue
                if '`%s`' % leaf not in ds and leaf not in ('pcrec',): bad.append('%s: reading placement %s not listed in default-set' % (tag, leaf))
            if prefix and 'pcrec.' + prefix != want and not (prefix == 'sys' and want == 'pcrec.sys'): bad.append('%s: heading prefix %s vs home %s' % (tag, nm, want))
            if want != mod and not ('`%s`' % leaf in norm(body) and want.split('.')[-1] in norm(body)): bad.append('%s: %s home %s, module line %s' % (tag, nm, want, mod))
            if (prefix and leaf in HOMES and prefix != HOMES[leaf]) or (not prefix and leaf in HOMES): bad.append('%s: heading %s lacks its home' % (tag, nm))
    for tag, (mod, src) in rows.items():
        if src.startswith('READING'):
            nm = re.match(r'READING: (\w+)', src)
            if nm and (nm.group(1) in FIRST or nm.group(1) in HOMES): bad.append('%s: READING for a name the table placed (%s)' % (tag, nm.group(1)))
    print('   record table: first level %d names; as today %s; sys %s; families %s' % (len(FIRST), sorted(TODAY), sorted(SYSM), {k: sorted(v) for k, v in FAM.items()}))
    check('MODULE1202G', not bad, '%d library pieces, every module line filled and equal to modules.tsv; %d heading names homed by the record table or a listed reading' % (len(pcs), nnames) if not bad else str(bad[:6]))

# ---------- NOGOBACK1202G ----------
COND = r'(?(<h>)(?<=[0-4]x)|)'
PROGRAMS = {
    r'/(?:(?<=a)(?<h>\d))?x/ :: (h ?: <5)': r'(?:(?<=a)(?<h>\d))?x(*SKIP)' + COND,
    r'/(?:(?<=a)(?<h>\d))?x/ & (h ?: <5)': r'(?:(?<=a)(?<h>\d))?x' + COND,
    r'/a|ab/ :: "c"': r'(?:a|ab)(*SKIP)c',
    r'/a|ab/ .. "c"': r'(?:a|ab)c',
}
def translate(prog):
    m = re.fullmatch(r'/(.*)/ (::|&|\.\.) (.*)', prog)
    if not m: return None
    a, op, b = m.groups()
    rb = COND if b == '(h ?: <5)' else (re.escape(b[1:-1]) if re.fullmatch(r'"[^"]*"', b) else None)
    if rb is None: return None
    a = '(?:%s)' % a if '|' in a else a
    return '%s%s%s' % (a, '(*SKIP)' if op == '::' else '', rb)
def answers(pcre, line):
    rx = P.Pcre(pcre); out = []
    w = re.search(r'WHOLE (.*?) / SEARCHED', line).group(1)
    for s, v in re.findall(r'`([^`]*)` (HOLDS|FAILS)', w):
        out.append(('WHOLE', s, v, 'HOLDS' if rx.whole(s) else 'FAILS'))
    m = re.search(r'SEARCHED `([^`]*)` (FAILS|`([^`]*)`@(\d+))', line)
    r = rx.search(m.group(1)); got = 'FAILS' if r is None else '`%s`@%d' % (m.group(1)[r[0]:r[1]], r[0])
    out.append(('SEARCHED', m.group(1), m.group(2), got))
    m = re.search(r'FIND-ALL `([^`]*)` \[(.*?)\] \(`', line)
    got = ', '.join('`%s`@%d' % (m.group(1)[i:j], i) for i, j, _ in rx.findall(m.group(1)))
    out.append(('FIND-ALL', m.group(1), m.group(2), got))
    return out
def nogoback():
    core = NOW['core']
    if sab('s4'): core = core.replace("SEARCHED `xabc` `abc`@1", "SEARCHED `xabc` `abc`@0", 1)
    pc = piece(core, NGB); bad, n = [], 0
    ls = [l for l in pc.split('\n') if 'WHOLE ' in l and 'SEARCHED' in l and 'FIND-ALL' in l]
    into = [l for l in ls if l.startswith("Into A's choices")]
    if len(ls) != 5 or len(into) != 2: bad.append('%d answer lines (5 expected), %d "Into A\'s choices" (2 expected)' % (len(ls), len(into)))
    for l in ls:
        prog = re.search(r'\(`([^`]*)`\)\s*$', l).group(1)
        if prog not in PROGRAMS: bad.append('program not declared: ' + prog); continue
        if translate(prog) != PROGRAMS[prog]: bad.append('translation %r != run %r' % (translate(prog), PROGRAMS[prog]))
        for mode, s, want, got in answers(PROGRAMS[prog], l):
            n += 1
            if want != got: bad.append('%s %s on %r: printed %s, libpcre2 %s' % (prog, mode, s, want, got))
    if not all('`abc`' in l and 'WHOLE `abc`' in l for l in into): bad.append('the witness subject `abc` not in both lines')
    if "forbids going back INTO A's own choices" not in norm(pc): bad.append('the piece does not say `::` forbids going back into A')
    for nm in BASE:
        for l in NOW[nm].split('\n'):
            if re.search(r'WHOLE (answers? )?never changes|never changes a WHOLE', l): bad.append('%s says WHOLE never changes: %s' % (nm, l[:80]))
    check('NOGOBACK1202G', not bad, '5 printed lines (2 new, on `abc`), %d answers re-run through libpcre2 %s, programs equal to the run; the piece states it; no WHOLE-never sentence' % (n, P.version()) if not bad else str(bad))

# ---------- CITES1202G ----------
def rec_entries_in_range():
    heads = re.findall(r'^### (.*)$', REC, re.M)
    i, j = heads.index(T1), heads.index(LAST_IN_RANGE)
    return heads[i:j + 1]
def cites():
    det = {'core': NOW['core_details'], 'lib': NOW['library_details'], 'parked': NOW['parked_details']}
    if sab('s5'): det['lib'] = det['lib'].replace('(record: "%s")' % T2, '(record: "x")', 1)
    bad, n = [], 0
    rng = rec_entries_in_range()
    if rng != [T1, T2, T3]: bad.append('range is %s' % rng)
    want = [(t, re.search(r'^tags: (.*)$', recblock(t), re.M).group(1).split()) for t in rng] + [(TN, [NGB]), (TS, [NGB])]
    for t, tags in want:
        for tag in tags:
            e = entry(det[tag.split('/')[0]], tag)
            item = [l for l in field(e or '', 'rulings').split('\n') if '(record: "%s")' % t in l]
            if not item: bad.append('not at %s: %s' % (tag, t[:50])); continue
            if t == T2 and '"pcrec-first-level: adopt"' not in item[0]: bad.append('his words not verbatim at %s' % tag); continue
            if t == T1 and '"for your "history A :: B" did you mean we were discussing it as atomic?"' not in item[0]: bad.append('his question not verbatim at %s' % tag); continue
            n += 1
    check('CITES1202G', not bad, '%d record entries in range (%s .. %s) and the two RULING entries at %s cited at all %d tags' % (len(rng), rng[0][:24], rng[-1][:24], NGB, n) if not bad else str(bad))

# ---------- ATOMIC1202G ----------
def atomic():
    docs = dict(NOW)
    if sab('s6'): docs['core'] = docs['core'].replace('- Not atomic: an atomic part', '- `::` is atomic: an atomic part', 1)
    bad, n = [], 0
    for nm, t in docs.items():
        for i, l in enumerate(t.split('\n'), 1):
            if '(?>A)B' in l:
                n += 1
                if "manager's equation" not in l or 'corrected 2026-12-02' not in l: bad.append('%s.md:%d' % (nm, i))
    for nm in BASE:
        for l in docs[nm].split('\n'):
            if '::' in l and re.search(r'`::`[^.;]*\b(is|means) (an )?atomic\b', l): bad.append('base equates :: with atomic: ' + l[:80])
    check('ATOMIC1202G', not bad, "%d `(?>A)B` lines, each marked the manager's equation, corrected; no base line equates `::` with atomic" % n if not bad else str(bad))

# ---------- R1_1202G ----------
def unhome(t):
    t = re.sub(r'\bpcrec\.(sys|date|file|text)\.(?=(%s)\b)' % '|'.join(MOVED), 'pcrec.', t)
    return re.sub(r'(?<![\w.$@<>\-])(sys|date|file|text)\.(?=(%s)\b)' % '|'.join(MOVED), '', t)
def answer_lines(t): return [l for l in t.split('\n') if ('WHOLE ' in l and ('SEARCHED' in l or 'modes:' in l)) or (': modes:' in l and 'WHOLE ' not in l)]
def r1():
    bad, changed = [], 0
    for n in NAMES:
        a = G(CUT, DP + n + '.md').split('\n'); b = G(RESPELL, DP + n + '.md').split('\n')
        if len(a) != len(b): bad.append('%s: line count moved' % n); continue
        for x, y in zip(a, b):
            if x == y: continue
            changed += 1
            if unhome(y) != x: bad.append('%s: a line moved beyond the homes: %s' % (n, y[:80]))
    core = NOW['core']
    if sab('s7'): core = core.replace('WHOLE `abc` FAILS, `ac` HOLDS', 'WHOLE `abc` HOLDS, `ac` HOLDS', 1)
    new2 = {l for l in answer_lines(core) if l.startswith("Into A's choices")}
    nlines = 0
    for n in BASE:
        old = set(answer_lines(OLD[n]))
        now = answer_lines(core if n == 'core' else NOW[n]); nlines += len(now)
        extra = [l for l in now if unhome(l) not in old and l not in new2]
        if extra: bad.append('%s: %d answer lines not at the cut: %s' % (n, len(extra), extra[0][:90]))
    check('R1_1202G', not bad, 'SUPPORTED: %d lines changed by the respell commit, each by the homes only; all %d base answer lines now were answer lines at the cut (homes off) but the 2 new no-go-back lines' % (changed, nlines) if not bad else str(bad))

# ---------- R2_1202G ----------
READ_FIRST = ('enumerate', 'each', 'each_group', 'where', 'where_group', 'list_of', 'left_of', 'limited', 'param', 'everything')
def r2():
    fam = {k: set(v) for k, v in FAM.items()}
    if sab('s8'): fam['text'].add('left')
    fam['sys'] = set(SYSM); fam['json'] |= {'row', 'string'}
    bare = list(FIRST) + list(READ_FIRST) + sorted(SUBNS)
    bad = []
    dup = {x for x in bare if bare.count(x) > 1}
    if dup: bad.append('bare names twice: %s' % sorted(dup))
    members = [(f, m) for f, ms in fam.items() for m in ms]
    for f, m in members:
        if m in bare: bad.append('%s.%s shares a spelling with a bare name' % (f, m))
        others = [g for g, n in members if n == m and g != f]
        if others: bad.append('%s.%s also in %s' % (f, m, others))
    users = sum(len(re.findall(r'(?<![\w.`])(date|text|file|sys|json)(\([^()]*\))? := `', NOW[n])) for n in BASE)
    params = sum(len(re.findall(r'\w\((?:[^()]*, )?(text|file|date|sys)(?:, [^()]*)?\) :=', NOW[n])) for n in BASE)
    print('   bare under `{*} := pcrec`: %d names (%d first level, %d the manager\'s placements, %d sub-namespaces); %d members below' % (len(bare), len(FIRST), len(READ_FIRST), len(SUBNS), len(members)))
    print('   not a clash of the table: printed-program bindings of a family name (`date := ...` etc.) %d, heads with such a parameter %d (they hide it, the shadow rule)' % (users, params))
    check('R2_1202G', not bad, 'SUPPORTED: %d bare names distinct; no member of `sys` or a family shares a spelling with a bare name or another member' % len(bare) if not bad else str(bad))

# ---------- R3_1202G ----------
def r3():
    lib = NOW['library']
    if sab('s9'): lib = re.sub(r'(### param   \[lib/records/param\][^\n]*\n[^\n]*\n)module: pcrec\n', r'\1module: pcrec.sys\n', lib, count=1)
    names = set()
    for tag, name, mods, body in lib_pieces(lib):
        if mods == ['pcrec.sys']:
            if re.fullmatch(r'[a-z_][\w.]*(, [a-z_][\w.]*)*', name):
                names |= {x.strip().split('.')[1] if x.strip().startswith('sys.') else x.strip() for x in name.split(',')}
            else:
                names.add('(%s)' % tag)
    named = {x for x in names if not x.startswith('(')}
    noname = sorted(x for x in names if x.startswith('('))
    bad = []
    if named != SYSM: bad.append('pcrec.sys pieces name %s, the table %s' % (sorted(named), sorted(SYSM)))
    if '`{*} := pcrec.sys` gives the control names bare' not in norm(piece(NOW['core'], 'core/modules/default-set')): bad.append('core default-set does not say it')
    check('R3_1202G', not bad, 'SUPPORTED: the pcrec.sys pieces name exactly %s (pieces under them, no name of their own: %s); the core says so' % (sorted(named), ', '.join(noname)) if not bad else str(bad))

# ---------- HELD1202G ----------
HELD = ('bare-label-pattern', 'namespace-construction', 'tuple-parts', 'zero-bound-alone', 'restriction-limit-spelling', 'explicit default is written inside a computed value', '(*COMMIT)', '(*PRUNE)')
def held():
    base = {n: NOW[n] for n in BASE}
    if sab('s10'): base['core'] = base['core'] + '\nnamespace-construction\n'
    moved = []
    for h in HELD:
        a = sum(OLD[n].count(h) for n in base); b = sum(t.count(h) for t in base.values())
        if h in ('(*COMMIT)', '(*PRUNE)'):
            if not all(re.search(r'parked|refused', t[m.start():m.start() + 160]) for t in base.values() for m in re.finditer(re.escape(h), t)): moved.append(h + ' not parked')
        elif a != b: moved.append((h, a, b))
    check('HELD1202G', not moved, 'NOT RULED phrases unchanged in the base files; `(*COMMIT)`, `(*PRUNE)` only parked or refused' if not moved else str(moved))

# ---------- LINT1202G ----------
def lint():
    p = subprocess.run([sys.executable, '-I', 'scripts/pred_doc_lint.py'], cwd=ROOT, capture_output=True, text=True, timeout=600)
    last = p.stdout.rstrip('\n').split('\n')[-1]
    if sab('s11'): last = 'pred_doc_lint: checks passed 1, failed 1'
    check('LINT1202G', last.endswith('failed 0') and p.returncode == 0, last)

for name, f in (('SUCC1202G', succ), ('CENSUS1202G', census), ('MODULE1202G', module_check), ('NOGOBACK1202G', nogoback),
                ('CITES1202G', cites), ('ATOMIC1202G', atomic), ('R1_1202G', r1), ('R2_1202G', r2), ('R3_1202G', r3),
                ('HELD1202G', held), ('LINT1202G', lint)):
    print('== ' + name); f()
failed = [n for n, ok in RESULTS if not ok]
print('predfold1202g_model: %d checks, %d failed%s' % (len(RESULTS), len(failed), ' (%s)' % ', '.join(failed) if failed else ''))
sys.exit(1 if failed else 0)
