#!/usr/bin/env python3
"""tests/captures/span_store_check.py -- a span's end is stored as unsigned, and what that is for
(docs/design/dfa_engine/capture_repairs.md section 1): gcc then never joins a match's start and end into one 16-byte store,
which the next search's read of the end would wait for. That the C is legal is the language's business; that it HELPS is a
property of gcc, so it is read from gcc's own output, for each witness below (one for each way a search ends).

  text      every span end the DFA success writer wrote, and the step's read of it, has the unsigned form, and the VM's own
            texts do not. Asked on every machine
  warnings  -Wconversion says nothing about the stores, from CC and from clang (SKIP without a clang): the artifact has the
            warnings of the same text with signed ends and no more, none at all in a DFA artifact (the VM's program has its
            own: a counted loop's work charge). The control, the stored value's cast taken out, must add some
  joins     at -O2 and -O3 no function the DFA writer's spans pass through holds an instruction that packs two registers
            into a vector. The control, the same text with a signed end, must show one in each witness marked `joined`:
            else the detector or the witness has gone blind
  reload    no store of a span's slot is followed by a load of it. The control, the step reading signed, must show one in
            RELOAD's witness
The last two read gcc's assembly for a machine whose first argument is in %rdi, and SKIP under any other compiler or
machine. The controls were measured with gcc 15; under another gcc
each must show its fault in one witness at least, not in every one. The reload control that shows none under another gcc
says nothing about the check, so that check is a SKIP and not a PASS (the joins control that shows none is a FAIL).

Usage: span_store_check.py PCREC   (run by run_span_store.sh). Env: CC, SPAN_CLANG (default clang), JOBS.
Prints PASS:/FAIL:/SKIP: lines and the trailer (passed, failed, skipped); exit 1 on a FAIL."""
import collections, os, re, shlex, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

CC = shlex.split(os.environ.get('CC') or 'gcc')
CLANG = os.environ.get('SPAN_CLANG', 'clang')
# the form of an artifact -> the options that give it: a VM-free search (docs/spec/tuning.md 2.63), a DFA artifact with
# groups, one without, and the VM's own search
ARGS = {'split': [], 'groups': ['--engine=dfa'], 'plain': [], 'vm': ['-fno-vm-free-search']}
W = collections.namedtuple('W', 'form pattern scan start joined what')
WITNESSES = [
    W('split', '(dog|cat|bird|fish)', 'unanchored', 'reverse-pass', True, 'one group, the start from a reverse pass'),
    W('split', '(ab|cd)(ef|gh)', 'unanchored', 'end-minus-width', True, 'two groups, the start from the width'),
    W('split', '((?<=foo)bar)', 'unanchored', 'end-minus-width', True, 'one group behind a lookbehind'),
    W('split', '(a(b(c)d)e)', 'cover', 'attempt-start', True, 'three groups, the cover walk'),
    W('split', '((a|b)(c|d)(e|f))', 'cover', 'attempt-start', True, 'four groups, the cover walk'),
    W('split', '([a-z]+)', 'unanchored', 'landing', True, 'the start where the scan landed'),
    W('split', '([a-z]+)$', 'rev-end', 'reverse-pass', True, 'read back from the end of the text'),
    W('split', r'(\d+)x', 'landmark-walk', 'reverse-pass', False, 'walked back from a landmark'),
    W('groups', '(dog|cat|bird|fish)', 'unanchored', 'reverse-pass', True, 'a DFA artifact with a group'),
    W('groups', '(a?)', 'unanchored', 'pinned', True, 'a pinned start, and the find-all retry'),
    W('groups', '(a)(b)(c)(d)', 'cover', 'attempt-start', True, 'four groups, and the match-here delegate'),
    W('groups', '^(ab)', 'attempt', 'attempt-start', False, 'the per-start attempt loop'),
    W('plain', r'\z', 'rev-end', 'reverse-pass', True, 'an empty match: one value twice'),
    W('plain', r'\b', 'unanchored', 'end-minus-width', True, 'an empty match: one value twice'),
    W('plain', '(?:a||b)', 'unanchored', 'pinned', False, 'empty or not; the reload'),
    W('plain', '^|$', 'compound', 'compound', True, 'a compound artifact: two searches under one'),
]
RELOAD = '(?:a||b)'
# the VM writes and reads its own spans
VM = W('vm', '(dog|cat|bird|fish)', 'unanchored', 'reverse-pass', False, "the VM's search")

UNSIGNED = 'unsigned __PTRDIFF_TYPE__'
LVALUE = '*(%s *)&' % UNSIGNED
JOIN = re.compile(r'\t(?:v?punpcklqdq|v?movhps|v?pinsrq|v?unpcklpd|v?movlhps|v?movhpd|v?punpckhqdq|vpermt2q|vpermi2q'
                  r'|vinserti128|vinsertf128)\t')
npass = nfail = nskip = 0


def ok(m):
    global npass
    npass += 1
    print('PASS: ' + m)


def bad(m):
    global nfail
    nfail += 1
    print('FAIL: ' + m)


def skip(m):
    global nskip
    nskip += 1
    print('SKIP: ' + m)


def emit(exe, w):
    r = subprocess.run([exe, *ARGS[w.form], '-p', 'rx', '--features', 'all', '-o', '-', '--pattern', w.pattern],
                       capture_output=True, text=True, encoding='latin-1', timeout=60)
    if r.returncode: raise SystemExit('FAIL: span-store: %s does not compile: %s' % (w.pattern, r.stderr[:300]))
    return r.stdout


def cc(compiler, args, text):
    """(exit code, assembly, messages) of one compile to assembly"""
    r = subprocess.run([*compiler, *args, '-std=gnu11', '-S', '-o', '-', '-x', 'c', '-'], input=text, capture_output=True,
                       text=True, encoding='latin-1', timeout=300)
    return r.returncode, r.stdout, r.stderr


def body(text, name):
    """The emitted body of one function, '' where there is none."""
    m = re.search(r'^[^\n;#]*\b%s\((?:[^;{}]*)\)\n\{\n(.*?)^\}' % re.escape(name), text, re.S | re.M)
    return m[1] if m else ''


def functions(asm):
    return {m[1]: m[2] for m in re.finditer(r'\n(\w[\w.]*):\n(.*?)\n\t\.size\t\1,', asm, re.S)}


def joins(asm, w):
    """The functions with a join, less those that hold a match-here entry whose spans the DFA writer does not write: the
    VM's own, and the copy the search-and-filter form makes (of a compound artifact: its `^` part's, whose search gcc writes
    into these two entries since that search is short)."""
    if w.scan == 'compound': skip = ('rx_match_caps', 'rx_match_caps_in').__contains__
    else: skip = lambda n: (w.form == 'split' or w.scan == 'attempt') and n.startswith(('rx_match', 'rx__match'))
    return sorted(n for n, b in functions(asm).items() if JOIN.search(b) and not skip(n))


def reloads(asm):
    """Stores of a register followed within three lines by a load of the same place, the stack's own apart."""
    lines, n = asm.split('\n'), 0
    for i, l in enumerate(lines):
        m = re.match(r'\tmovq\t%\w+, (\S*\(%\w+\))$', l)
        if m and '%rsp' not in m[1] and any(x.startswith('\tmovq\t%s, %%' % m[1]) for x in lines[i + 1:i + 4]): n += 1
    return n


def signed(text): return text.replace(LVALUE, '')
def signed_step(text):
    b = body(text, 'rx__step')
    return text.replace(b, signed(b)) if b else text
def uncast(text): return text.replace('= (%s)(' % UNSIGNED, '= (')


def check_text(texts):
    n = 0
    for w, t in texts.items():
        why = []
        for k, want in (('SCAN', w.scan), ('START', w.start)):
            m = re.search(r'^#define RX_DFA_%s "([^"]*)"' % k, t, re.M)
            if not m or m[1] != want: why.append('RX_DFA_%s is %s, the witness is for %s' % (k, m and m[1], want))
        if (w.form == 'split') != ('\n#define RX_VM_SEARCH "dfa"' in t): why.append('not a %s artifact' % w.form)
        # the DFA writer's text: all of a DFA artifact but the search-and-filter copy, the scan of a VM artifact
        dfa = '\n#define RX_ENGINE "dfa"' in t
        mine = t if dfa else body(t, 'rx_prefilter')
        stores = len(re.findall(re.escape(LVALUE) + r'capture_spans(?:_out)?\[\d+\]\[1\] = \(%s\)\(' % UNSIGNED, mine))
        starts = len(re.findall(r'capture_spans(?:_out)?\[\d+\]\[0\] = ', mine))
        plain = re.findall(r'(?<!&)\bcapture_spans(?:_out)?\[\d+\]\[1\] = ', mine)
        if plain or not stores or stores != starts: why.append('%d starts, %d ends stored as unsigned, %d not' % (starts, stores, len(plain)))
        step, own = body(t, 'rx__step'), dfa or w.form == 'split'
        reads = (step.count(LVALUE + 'c[0][1]'), len(re.findall(r'(?<!&)\bc\[0\]\[1\]', step)))
        if reads != ((2, 0) if own else (0, 2)): why.append('the step reads the end %d times as unsigned and %d times as signed' % reads)
        if not dfa and LVALUE in t.replace(mine, '').replace(step, ''): why.append('the unsigned form stands in a text of the VM')
        if why: bad('text: %s %s: %s' % (w.form, w.pattern, '; '.join(why)))
        else: n += 1
    if n == len(texts): ok('text: %d artifacts: every end the DFA writer stores is unsigned, the step reads it alike, the VM\'s texts have neither' % n)


def main():
    if len(sys.argv) != 2: raise SystemExit(__doc__)
    exe = sys.argv[1]
    texts = {w: emit(exe, w) for w in WITNESSES + [VM]}
    mine = {w: texts[w] for w in WITNESSES}
    with ThreadPoolExecutor(int(os.environ.get('JOBS') or 4)) as pool:
        check_text(texts)
        # ---- warnings
        for compiler in (CC, [CLANG]):
            if not shutil.which(compiler[0]):
                skip('warnings: no %s here' % compiler[0])
                continue
            def said(x):
                rc, _, msg = cc(compiler, ['-O1', '-Wconversion', '-Wsign-conversion'], x)
                return -1 if rc else len(re.findall(r'\[-W(?:[\w-]*-)?conversion\]', msg))
            r = list(zip(mine, *(pool.map(said, [f(t) for t in mine.values()]) for f in (str, signed, uncast))))
            loud = [(w, now, was) for w, now, was, _ in r if now < 0 or now > was or (now and w.form != 'split')]
            for w, now, was in loud[:5]: bad('warnings: %s: %s %s: %d, with signed ends %d' % (compiler[0], w.form, w.pattern, now, was))
            quiet = [w.pattern for w, now, _, without in r if without <= now]
            if quiet: bad('warnings: %s says nothing more where the cast on the stored value is gone: %s' % (compiler[0], quiet))
            if not loud and not quiet:
                ok('warnings: %s: the stores of %d artifacts are silent under -Wconversion (%d artifacts wholly); without the cast each warns'
                   % (compiler[0], len(r), sum(x[1] == 0 for x in r)))
        # ---- the machine code
        ver = subprocess.run([*CC, '--version'], capture_output=True, text=True).stdout
        major = subprocess.run([*CC, '-dumpversion'], capture_output=True, text=True).stdout.split('.')[0].strip()
        first = cc(CC, ['-O2'], 'long f(long *a) { return *a; }\n')[1]      # does the reader know this assembly?
        if 'clang' in ver or 'Free Software Foundation' not in ver or '(%rdi)' not in first:
            for name in ('joins', 'reload'):
                skip('%s: %s is not a GNU gcc whose assembly this check reads' % (name, CC[0]))
        else:
            jobs = [(w, t, o) for w, t in mine.items() for o in ('-O2', '-O3')]
            def one(j):
                w, t, o = j
                out = []
                for x in (t, signed(t), signed_step(t)):
                    rc, asm, msg = cc(CC, [o, '-w'], x)
                    if rc: raise SystemExit('FAIL: span-store: %s does not build: %s' % (w.pattern, msg[:300]))
                    out.append((joins(asm, w), reloads(asm), len(functions(asm))))
                return out
            res = list(zip(jobs, pool.map(one, jobs)))
            strict = major == '15'
            wrong = [(w, o, r[0][0]) for (w, _, o), r in res if r[0][0]]
            for w, o, f in wrong[:5]: bad('joins: gcc %s %s: %s %s: two registers are packed in %s' % (major, o, w.form, w.pattern, ', '.join(f)))
            few = [w.pattern for (w, _, _), r in res if r[0][2] < 5]
            if few: bad('joins: fewer than five functions read in the assembly of %s' % few)
            seen = {(w, o) for (w, _, o), r in res if r[1][0]}
            want = {(w, o) for w, _, o in jobs if w.joined}
            blind = sorted('%s %s' % (w.pattern, o) for w, o in want - seen)
            if (strict and blind) or not seen: bad('joins: the control, a signed end, shows no join under gcc %s in: %s' % (major, ', '.join(blind)))
            elif not wrong and not few: ok('joins: gcc %s: none in %d compiles; with a signed end %d of the %d that should have one do' % (major, len(res), len(want & seen), len(want)))
            wrong = [(w, o, r[0][1]) for (w, _, o), r in res if r[0][1]]
            for w, o, n in wrong[:5]: bad('reload: gcc %s %s: %s %s: %d stores of a slot are read back' % (major, o, w.form, w.pattern, n))
            back = [w.pattern for (w, _, _), r in res if r[2][1]]
            if strict and RELOAD not in back: bad('reload: the control, a step that reads signed, reads no slot back in %s' % RELOAD)
            elif not wrong and not back: skip('reload: the control shows nothing under gcc %s' % major)
            elif not wrong: ok('reload: gcc %s: no slot is read back in %d compiles; with a step that reads signed: %s' % (major, len(res), ', '.join(sorted(set(back)))))
    print('checks passed: %d\nchecks failed: %d\nchecks skipped: %d' % (npass, nfail, nskip))
    return 1 if nfail else 0


if __name__ == '__main__':
    sys.exit(main())
