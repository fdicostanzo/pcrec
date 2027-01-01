#!/usr/bin/env python3
"""tests/mixed/mixed_set.py -- [FEATURE-MIX] the shared set of real-looking patterns that mix the features, `&` among them.

  mixed_set.py --gen DIR        write DIR/<section>.rxt, every answer from libpcre2 (needs 10.46); `--gen tests/mixed` after an edit
  mixed_set.py --list [KIND..]  one line a row that holds every KIND named (a leading `-` = does not hold it; no KIND = all):
                                name, pcrec options (features included), pattern in --list-source escapes, kinds. Tab-separated.
                                For a timing or a count over the set. PCREC names the compiler (default build/pcrec): the kinds
                                that are search routes are read off its own listing.
ROWS is the set: add a row here, `--gen tests/mixed`, commit both, then scripts/regen_pins.py. A row whose pattern holds the
operator `&` is written with `features all,bool-ops` (`all` leaves that module out), the others with `all`.

libpcre2 has no `&`: `convert` puts each chain `L&F&~G` as `(L)(?Cn)` and the callout n asks libpcre2 whether F, and not G,
matches exactly the captured text (the arm of tests/bool_ops/pages_gen.py). pcrec is asked for no answer anywhere here."""
import ctypes, os, re, subprocess, sys
sys.dont_write_bytecode = True
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
import emit_sweep as ES
ORACLE = '10.46'                                  # the reference libpcre2 (docs/testing.md "The boxes")

# section -> rows of (name, pattern, options, texts). Options: i (-i), u (--ucp), utf8, dfa (--engine=dfa: a listing's row
# carries it, a `.rxt` block cannot say it, so the corpus runs that row on the VM and the axis `--engine=dfa` on the DFA).
# In section `refused` the last field is the offset of pcrec's refusal: libpcre2 accepts the pattern with its filters.
ROWS = {
 # `&` as people would write it, beside anchors, looks, counts and repeats
 'filters': [
  ('word-not-keyword', r'\b(?:[a-z_]\w*&~(?:if|else|for|while|return))\b', '', ['if (x) whilst y', 'return', 'while whilst']),
  ('password', r'^(?:\S{8,64}&.*\d.*&.*[A-Z].*&.*[a-z].*)$', '', ['Secr3tpass', 'secretpass', 'S3c', 'Secr3t pass']),
  ('error-line-not-retry', r'(?m:^)(?:.*&.*ERROR.*&~.*(?:retry|timeout).*)(?m:$)', '', ['ERROR retry 1\nERROR disk\n', 'ok\n']),
  ('one-comment', r'/\*(?:(?s:.*)&~(?s:.*\*/.*))\*/', '', ['x /* a */ y /* b */', '/* a\n * b */', '/* a']),
  ('two-fields-one-x', r'^(?:[^,]*,[^,]*&.*x.*)$', '', ['a,x\n', 'a,xb', 'a,\nx', 'x,', 'a,b\n']),
  ('fields-from-here', r'\G(?:[^,]*,[^,]*&~.*x.*)\n', '', ['a,b\n', 'a,x\n', 'a,\nx\n', 'ab\n']),
  ('line-with-a-word-not-noise', r'^(?:.*(?:error|warning|fatal|panic|timeout|refused|denied|failed).*&~.*(?:abc|def|ghi|jkl|mno|pqr).*)$', '', ['an error\n', 'a fatal abc', 'panicc jk\n', 'none']),
  ('blank-lines-not-one-space', r'^(?:[ \n]*&~ )$', '', ['  \n\n', ' ', ' \n', '\n', ' a\n']),
  ('from-here-digits-with-seven', r'\G(?:[0-9\n]*&(?s:.)*7(?s:.)*)$', '', ['1\n7\n', '12\n', '7', '7\na']),
  ('quoted-with-token', r'"(?:[^"\n]*&.*token.*)"', '', ['"a" "my token 1"', '"tok"']),
  ('date-not-zero', r'\b(?:(\d{4})-(\d\d)-(\d\d)&~0000.*&~.{5}00.*)\b', '', ['0000-01-01 2026-12-31', '2026-00-10']),
  ('request-not-asset', r'(GET|PUT) (?:/\S*&~\S*\.(?:png|css))(?= )', '', ['GET /a.png HTTP PUT /b/c HTTP', 'GET /x.css ']),
  ('ipv4-part', r'(?<!\d)(?:\d{1,3}&~0\d+&~(?:2[6-9]\d|25[6-9]|[3-9]\d\d))(?!\d)', '', ['256 255', '01 999 0', '1234']),
  ('mac-no-zero-pair', r'(?:(?:[0-9a-f]{2}&~00):){5}[0-9a-f]{2}', '', ['00:11:22:33:44:55:66', 'aa:00:22:33:44:55']),
  ('pairs-not-secret', r'(?:(?:\w+&~(?:password|secret))=\w+;?)+', '', ['a=1;password=2;b=3', 'user=me;id=7', '=']),
  ('sql-word', r'\b(?:[a-z]+&~(?:select|from|where)&.*o.*)\b', 'i', ['SELECT foo FROM bar', 'WHERE Col', 'FROM']),
  ('x-header', r'(?:[A-Za-z-]+&(?i:x-).*): \w+', '', ['X-Id: 7', 'Host: a', 'a x-b: c']),
  ('two-number-forms', r'(?:\d+&~0.+)|(?:0x[0-9a-f]+&.{3,10})', '', ['007 0x1f', '0x 12', 'x']),
  ('first-choice-refused', r'(?:cat|category|cats|dog)&~cat', '', ['cat category', 'cats', 'cat', 'hotdog']),
  ('lazy-tag-long', r'<(?:.+?&.{3,})>', '', ['<a> <bcd>', '<ab>']),
  ('mail-length', r'(?<![\w.])(?:[\w.]+@[\w.]+&.{6,20})(?![\w.])', '', ['a@b.c me@site.org', 'x@y.z']),
  ('needs-far-z', r'(?:[a-z0-9]+:[a-z0-9:]+&.*z.*)#', '', ['ab:cd# ab:cz#', 'ab:cd#']),
  ('not-ing-full-stop', r'(?:[a-z]+&~.*ing)\.', '', ['running. ran.', 'sing.', 'ing']),
  ('even-digits', r'x(?:\d*&(?:\d\d)*)y', '', ['x1y x12y', 'xy', 'x123y']),
  ('list-from-start', r'\G(?:\d+&~13),?', '', ['12,13', '12,14,13', 'a1']),
  ('settings-not-hash', r'^(?!#)(?:\w+=.*&~.*secret.*)$', '', ['name=x', '#name=x', 'k=secret', 'k=']),
  ('slug', r'^(?:[a-z0-9-]{3,16}&~-.*&~.*-&~.*--.*)$', '', ['my-post-1', '-my-post', 'my--post', 'ab']),
  ('call-not-if', r'^\s*(?:\w+&~(?:if|for))\s*\(', '', ['  run (x)', '  if (x)', 'for(;;)', 'x']),
  ('words-then-end', r'^(?:(?:[a-z]+&~end)\s)*end$', '', ['a b end', 'end', 'a end end', 'a b']),
  ('list-two-to-four', r'(?:(?:[a-z]{2,8}&~(?:foo|bar)),){2,4}', '', ['ab,cd,ef,gh,ij,', 'ab,foo,cd,ee,', 'ab,']),
  ('byte-not-zero', r'(?:[01]{8}&~0{8})', '', ['0000000010', '00000000', '1111111']),
  ('not-number-is', r'(?:\w+&~\d+)(?= is )', '', ['12 is a, it is b', '12 is ']),
  ('id-after-name', r'(?<=id=)(?:\d+&~0.*)', '', ['id=07 id=70', 'id=0', 'ix=7']),
  ('price-not-zero', r'(?<=\$)(?:\d+&~0+)', '', ['$00 $05', '0 $0']),
  ('not-the-before-stop', r'(?<!no )(?:[a-z]+&~the)(?=\.)', '', ['no way. the. end.', 'the', 'no a.']),
  ('not-all-digits', r'(?=\d)(?:\w+&~\d+)', '', ['12 3d', '12', 'd']),
  ('two-digits-first', r'(?=\d{2})(?:\w+&~\d+)', '', ['1a 12a', '1a 12']),
  ('open-date', r'^(?:.*&~.*\t.*)$', '', ['a b', 'a\tb', '']),
  ('lazy-until-not-dots', r'^(?:.+?&~\.+):', '', ['..:a:', 'ab:c:', '...:', ':']),
  ('comment-line-first-word', r'(?m:^)(?:\S+&~#.*)(?= )', '', ['#a b\nc d', '# x', 'abc']),
 ],
 # every search the compiler has, with `&` and without
 'routes': [
  ('window-and', r'(?:[a-f]\d&~[d-f]\d)', '', ['d1 c2', 'e5', 'c']),
  ('window-and-version', r'v(?:\d&~0)\.\d', '', ['v0.1 v1.0', 'v0.9', 'v1.']),
  ('window-and-code', r'(?:E\d{3}&~E0..)', '', ['E012 E120', 'E099', 'E12']),
  ('window', r'foo\d\d', '', ['foo1 foo12', 'fo12', 'foo1']),
  ('window-hex-colour', r'#[0-9a-f]{6}', 'i', ['#12345 #A0b1C2', '#12345g', '']),
  ('landmark-and-mail', r'\w+@(?:\w+&~.*test.*)\.com', '', ['me@mytest.com me@home.com', 'a@test.com', '@b.com']),
  ('landmark-and-setting', r'\w+=(?:\d+&~0.*)', '', ['a=01 b=10', 'a=0', '=5']),
  ('landmark', r'\w+@\w+\.com', '', ['a@b.org c@d.com', '@d.com', 'a@.com']),
  ('landmark-setting', r'[a-z]+=[a-z]+', '', ['1=a b=c', '=', 'a=']),
  ('end-and', r'(?:\w+\.log&~tmp.*)$', '', ['a tmp.log\n', 'a b.log', 'tmp', 'x.log y']),
  ('end-and-no-pair', r'(?:[ab]+&~.*ab.*)$', '', ['aab', 'abba', 'b\n', 'c']),
  ('end', r'\w+\.txt\z', '', ['a.txt b.txt', 'a.txt\n', '.txt']),
  ('walk-and', r'^(?:\w+=\w+&~debug=.*)$', '', ['level=3', 'debug=1', 'a=b c', 'xdebug=1']),
  ('walk-and-number', r'^(?:\d{1,3}&~0\d+)', '', ['12345', '012', '0', 'a1']),
  ('walk', r'^\w+\s*=\s*\w+$', '', ['a = b', ' a=b', 'a==b']),
  ('walk-lines', r'(?m:^)\s*#.*(?m:$)', '', ['a\n  # b\nc', 'a # b']),
  ('plain-and-loglevel', r'\[(\d\d):(\d\d)\] (?:.*&~.*DEBUG.*)', '', ['[12:30] DEBUG x\n[12:31] up', '[1:2] x']),
  ('plain', r'\bERROR\b.*', '', ['xERROR ERROR a\nb', 'ERRORS']),
  ('plain-caseless', r'\b(?:warn|error)(?:ing)?\b', 'i', ['Forewarn WARNING', 'errors']),
  ('list-item-from-start', r'\G\d+,?', '', ['12,13', 'a1']),
  ('lazy-attribute', r'\w+=".*?"', '', ['<a b="c" d="e">', 'b="c']),
  ('blank-or-not', r'^[ \t]*(?!\S)', '', ['  \n', ' x', '']),
  ('not-before-unit', r'\b\d+\b(?! ?(?:px|em))', '', ['12px 3 em 4', '5 px']),
  ('split-pieces', r'(?:[a-z]+ ){2,3}\d', '', ['a b c d 1', 'a 1']),
  ('never-and', r'(?:\d{4}&.{5})', '', ['12345', '']),
  ('never-and-whole', r'^(?:a+&b+)$', '', ['a', 'b', '']),
  ('never', r'\d{4}\b(?=:)(?=;)', '', ['1234:;', '']),
 ],
 # groups at fixed places and groups that move
 'groups': [
  ('date', r'(\d{4})-(\d\d)-(\d\d)', '', ['12026-12-31', '2026-1-1']),
  ('date-dfa', r'(\d{4})-(\d\d)-(\d\d)', 'dfa', ['12026-12-31', '2026-1-1']),
  ('time-and', r'(?:(\d\d):(\d\d)&~24:..&~99.*)', '', ['24:00 23:59', '99:10']),
  ('version-and', r'v(?:(\d)\.(\d)&~0\.0)', '', ['v0.0 v0.1', 'v0.0']),
  ('version-and-window', r'v(\d&~0)\.(\d)', '', ['v0.1 v2.3', 'v0.0']),
  ('phone-and-at-end', r'(?:(\d{3})-(\d{4})&~555-.*)$', '', ['555-1234', '1 212-5555\n', '212-55555']),
  ('colour', r'#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})\b', 'i', ['#aabbccd #A0B1C2', '#abc']),
  ('setting-moves', r'(\w+)=(\d+)', 'dfa', ['ab=1x c=23', '=1', 'a=b']),
  ('version-moves', r'(\d+)\.(\d+)\.(\d+)', 'dfa', ['1.2 10.20.30', '1..2']),
  ('two-words-move', r'^(\w+)\s+(\w+)$', 'dfa', ['ab  cd', 'ab', 'a b c']),
  ('json-number-moves', r'"([^"]*)"\s*:\s*(\d+)', 'dfa', ['{"a": "b", "n" : 12}', '"a":x']),
  ('unit-moves', r'(?<!\w)(\d{1,4})(px|em)(?!\w)', 'dfa', ['12345px 12em', 'a1px', '3emx']),
  ('request', r'(GET|POST) (/\S*) HTTP/1\.[01]', '', ['PUT / HTTP/1.1\nGET /a HTTP/1.0', 'GET a HTTP/1.1']),
  ('double-letter', r'(\w)\1', '', ['abccd', 'abc']),
  ('balanced', r'\((?:[^()]|(?R))*\)', '', ['f(a(b)c', '(()', ')(']),
  ('atomic-word-digit', r'^(?>[a-z]+)\d', '', ['abc1', 'abc', '1']),
 ],
 # characters beyond ASCII, and (*UCP)
 'unicode': [
  ('russian-word-and', r'(?<![а-я])(?:[а-я]+&~(?:и|или))(?![а-я])', 'utf8', ['или да', 'и нет', 'и']),
  ('accent-length-and', r'(?:[a-zé]{2,6}&.*é.*)', 'utf8 i', ['ab CAFÉS', 'cafe', 'é']),
  ('russian-end-and', r'(?:[а-я]+&~нет)\z', 'utf8', ['да нет', 'нет да', 'да\n']),
  ('quoted-long-and', r'(?:"[^"]*"&.{4,})', 'utf8', ['"é" "éé"', '"é"']),
  ('digits-after-accent-and', r'é(?:\d+&~0)', 'utf8', ['é0 é10', 'e1', 'é0']),
  ('accent-group', r'(é|è)(\d\d)', 'utf8', ['é1 è12', 'e12']),
  ('digits-accent-moves', r'(\d+)é', 'utf8 dfa', ['12 345é', 'é']),
  ('accent-lookbehind', r'(?<=é )\w+', 'utf8', ['e ab é cd', 'é']),
  ('ucp-word-and', r'(*UCP)(?:\w+&~\d+)', '', ['12 ab', b'\xe9 b', '12']),
  ('ucp-short-and', r'(*UCP)(?:\w{1,3}&~\d+)', '', ['1234 a', '12']),
  ('ucp-two-digits', r'(*UCP)(?<!\d)\d{2}(?!\d)', '', ['123 45', '1']),
  ('caseless-accent', r'(?:é|ü)\w{2}', 'utf8 i', ['Éab', 'Üa', 'eab']),
  ('ucp-flag-word', r'\b\w+\b', 'u utf8', ['- été', '--']),
 ],
 # refused because of the `&`, each for a different reason: listed here, never dropped
 'refused': [
  ('moving-groups-and', r'(?:(\w+)=(\d+)&.{5,})', '', 3),
  ('possessive-over-and', r'(?:[a-z]+&~end)*+;', '', 16),
  ('ucp-boundary-and', r'(*UCP)\b(?:\w+&~\d+)\b', 'utf8', 6),
 ],
}

def rows():
    for sec, rs in ROWS.items():
        for name, pat, opts, texts in rs: yield sec, name, pat, opts.split(), texts

# ---- reading a pattern: groups, classes and escapes are stepped over ----
OPEN = re.compile(r"\((?:\?(?:[:=!>|]|<[=!]|P?<\w+>|[a-z^-]*:))?")
def close_of(s, i):
    """The index of the `)` of the group opening at s[i]."""
    d = 0
    while True:
        c = s[i]
        if c == '\\': i += 1
        elif c == '[': i = class_end(s, i)
        elif c == '(': d += 1
        elif c == ')':
            d -= 1
            if not d: return i
        i += 1
def class_end(s, i):
    i += 1 + (s[i + 1] == '^'); i += s[i] == ']'
    while s[i] != ']':
        k = s.find(':]', i + 2) if s.startswith('[:', i) else -1
        i = k + 2 if k > 0 else i + 1 + (s[i] == '\\')
    return i
def split_top(s, sep):
    out, i, at = [], 0, 0
    while i < len(s):
        c = s[i]
        if c == '\\': i += 1
        elif c == '[': i = class_end(s, i)
        elif c == '(': i = close_of(s, i)
        elif c == sep: out.append(s[at:i]); at = i + 1
        i += 1
    return out + [s[at:]]

def convert(pat):
    """(host, chains, own): libpcre2's pattern; per callout (its capture group, [(negated, filter)]); the pattern's own groups."""
    kinds, chains = [], []                                    # one entry a capture group, in opening order: own or not
    def body(s): return '|'.join(chain(a) for a in split_top(s, '|'))
    def chain(a):
        parts = split_top(a, '&')
        if len(parts) == 1: return seq(a)
        # Shapes this conversion would answer wrongly (spec, match_api.md 7.13): stop, never write a wrong expected answer.
        if parts[0].startswith('~') or re.search(r'[$^]|\\[AzZ]', re.sub(r'\[\^?\]?(?:\\.|[^]\\])*\]|\\[^AzZ]', 'x', parts[0])):
            raise SystemExit('a first operand that is a complement or holds an anchor is not converted: ' + pat)
        if any('&' in re.sub(r'\\.|\[\^?\]?(?:\\.|[^]\\])*\]|\(\?&', 'x', f) for f in parts[1:]):
            raise SystemExit('a filter that holds a grouped `&` is not converted: ' + pat)
        kinds.append(False); n = len(chains) + 1
        chains.append((len(kinds), [(f[0] == '~', f.lstrip('~')) for f in parts[1:]]))
        return '(%s)(?C%d)' % (seq(parts[0]), n)
    def seq(s):
        out, i = '', 0
        while i < len(s):
            c = s[i]
            if c == '\\': j = i + 2; out += s[i:j]
            elif c == '[': j = class_end(s, i) + 1; out += s[i:j]
            elif c == '(':
                j = close_of(s, i) + 1
                if s[i + 1] == '*' or s.startswith('(?R', i): out += s[i:j]
                else:
                    o = OPEN.match(s, i).group()
                    if o == '(' or re.match(r'\(\?P?<\w', o): kinds.append(True)
                    out += o + body(s[i + len(o):j - 1]) + ')'
            else: j = i + 1; out += c
            i = j
        return out
    host = body(pat)
    if chains and re.search(r'\\[1-9]', pat): raise SystemExit('a back reference beside `&` would be renumbered: ' + pat)
    return host, chains, [g for g, own in enumerate(kinds, 1) if own]

def is_and(pat): return bool(convert(pat)[1])
def features(pat): return 'all,bool-ops' if is_and(pat) else 'all'
def args(pat, opts):
    a = {'i': '-i', 'u': '--ucp', 'utf8': '--encoding=utf8', 'dfa': '--engine=dfa'}
    return [a[o] for o in opts] + ['--features', features(pat)]

# ---- the answers ----
class Oracle:
    def __init__(self, p2cb, pat, opts):
        host, chains, self.own = convert(pat)
        f = p2cb.NO_OPT | (p2cb.CASELESS if 'i' in opts else 0) | (p2cb.UTF if 'utf8' in opts else 0)
        f |= 0x00020000 if 'u' in opts or pat.startswith('(*UCP)') else 0                                    # PCRE2_UCP
        enc = 'utf-8'
        self.whole = p2cb.ANCHORED | 0x20000000                                                             # PCRE2_ENDANCHORED
        self.code = p2cb.Code(host.encode(enc), f)
        self.chains = [(g, [(n, p2cb.Code(p.encode(enc), f)) for n, p in fs]) for g, fs in chains]
    def __call__(self, b, at=0, how=0):
        """[(start, end) of the match, then of each own group (None: unset)], or None."""
        def callout(blk):
            g, fs = self.chains[blk.callout_number - 1]
            s, e = blk.offset_vector[2 * g], blk.offset_vector[2 * g + 1]
            t = ctypes.string_at(blk.subject, blk.subject_length)[s:e]
            return int(any((c.match(t, 0, self.whole)[0] > 0) == neg for neg, c in fs))
        rc, ov = self.code.match(b, at, how, callout if self.chains else None)
        if rc < -1: raise SystemExit('libpcre2 gave up (%d) on %r' % (rc, self.code.pat))
        return [ov[g] for g in [0] + self.own] if rc > 0 else None
    def count(self, b):
        """The find-all count (docs/spec/rxt_format.md 1.7): on from a match's end, one character past an empty one's start."""
        n, at = 0, 0
        while at <= len(b):
            m = self(b, at)
            if not m: break
            s, e = m[0]; n += 1; at = e if e > s else s + 1
            while e == s and at < len(b) and self.code.utf and 0x80 <= b[at] < 0xC0: at += 1
        return n

def esc(b): return ''.join(chr(x) if 32 <= x < 127 and x not in b'"\\' else '\\x%02x' % x for x in b)

def python_agrees(pat, opts, answers):
    """python `re` gives the same answers, so tests/harness/verify_rxt.py may check the block too."""
    if set(opts) - {'i', 'dfa'} or is_and(pat): return False
    try: r = re.compile(pat, re.I if 'i' in opts else 0)
    except re.error: return False
    for b, m in answers:
        p = r.search(b.decode('latin-1'))
        if (p and [p.span(g) for g in range(r.groups + 1)]) != (m and [g or (-1, -1) for g in m]): return False
    return True

def load_oracle():
    """The callout binding on the reference libpcre2, or None with a reason."""
    os.environ.setdefault('ANDSPIKE_PCRE2', 'libpcre2-8.so.0')
    sys.path.insert(0, os.path.join(ROOT, 'studies/andspike'))
    try: import p2cb
    except OSError as e: return None, 'libpcre2-8 cannot be loaded: %s' % e
    v = p2cb.version()
    return (p2cb, v) if v.startswith(ORACLE + ' ') else (None, 'libpcre2 %s is not the reference %s' % (v, ORACLE))

def generate(p2cb):
    """{section: the text of its .rxt file}"""
    out = {s: ['# [FEATURE-MIX] the shared set of patterns that mix the features: section %s.' % s,
               '# GENERATED by tests/mixed/mixed_set.py --gen (answers from libpcre2, a callout judging each `&` filter); edit that, not this.']
           for s in ROWS}
    for sec, name, pat, opts, texts in rows():
        o = Oracle(p2cb, pat, opts); o.code.utf = 'utf8' in opts
        l = out[sec]
        head = ['pattern ' + pat, 'features ' + features(pat)] + (['encoding utf8'] if 'utf8' in opts else [])
        if sec == 'refused': l += ['', '# mixed: ' + name, '# pcre2-only'] + head + ['perr %d' % texts]; continue
        ans = [(b, o(b)) for b in (t if isinstance(t, bytes) else t.encode() for t in texts)]
        l += ['', '# mixed: ' + name] + ([] if python_agrees(pat, opts, ans) else ['# pcre2-only']) + head
        fl = ''.join(x for x in opts if x in 'iu')
        l += ['flags ' + fl] if fl else []
        for b, m in ans:
            if not m: l.append('n "%s"' % esc(b)); continue
            l.append('m "%s" %d %d' % ((esc(b),) + m[0]))
            l += ['g %d %d %d' % ((k,) + (g or (-1, -1))) for k, g in enumerate(m[1:], 1)]
        l.append('mc "%s" %d' % (esc(ans[0][0]), o.count(ans[0][0])))
    return {s: '\n'.join(l) + '\n' for s, l in out.items()}

# ---- the kinds: a pattern's text says what it is written with, pcrec's listing which search it takes ----
def listing(pcrec, pat, opts):
    r = subprocess.run([pcrec, *args(pat, opts), '--emit-facts', '--pattern', pat.encode()], capture_output=True, timeout=120)
    if ES.compile_verdict(r.returncode, r.stderr) == 'failure':
        raise SystemExit('mixed_set: the compiler died (%s) on %r' % (ES.compile_failure_cause(r.returncode, r.stderr), pat))
    if r.returncode: return None
    v = {}
    for l in r.stdout.decode().split('\n'):
        c = l.split('\t')
        if len(c) == 3: v[c[1]] = c[2].strip('"')
        elif len(c) == 9: v[c[1]] = c[6]
    return v

SCAN = {'cover': 'search-window', 'landmark-walk': 'search-landmark', 'rev-end': 'search-from-end', 'attempt': 'search-one-start',
        'unanchored': 'search-plain', 'empty': 'search-none'}
def looks(pat):
    """The lookarounds of `pat`: ahead or behind, one character wide or longer."""
    out = set()
    for m in re.finditer(r'(?<!\\)\(\?(<?)[=!]', pat):
        one = re.fullmatch(r'\\?.|\[[^]]*\]', pat[m.end():close_of(pat, m.start())], re.S)
        out.add('look%s-%s' % ('behind' if m.group(1) else 'ahead', 'one' if one else 'longer'))
    return out

def kinds(pcrec, pat, opts):
    host, chains, own = convert(pat)
    v = listing(pcrec, pat, opts)
    if v is None: return {'refused'} | ({'and'} if chains else set())
    bare = re.sub(r'\\.|\[\^?\]?[^]]*\]', 'x', pat)                                    # no escapes, no classes
    k = looks(pat)
    def when(name, yes):
        if yes: k.add(name)
    when('and', chains); when('filter-in', any(not n for _, fs in chains for n, _ in fs)); when('filter-out', any(n for _, fs in chains for n, _ in fs))
    when('several-filters', any(len(fs) > 1 for _, fs in chains))
    when('caret', bare.startswith('^')); when('dollar', bare.endswith('$')); when('line-anchor', '(?m:' in bare)
    when('from-start-G', r'\G' in pat); when('word-boundary', r'\b' in pat)
    when('counted', re.search(r'\{\d', bare)); when('unlimited', re.search(r'(?<!\()[*+]|\{\d+,\}', bare.replace('(*', '(')))
    when('repeated-group', re.search(r'\)[*+?{]', bare)); when('alternatives', '|' in bare); when('lazy', re.search(r'[*+?}]\?', bare))
    when('caseless', 'i' in opts or '(?i' in bare); when('utf8', 'utf8' in opts); when('ucp', 'u' in opts or '(*UCP)' in pat)
    go = v['group_offsets']
    when('groups-fixed', own and 'tracked' not in go and go != 'none'); when('groups-moving-dfa', 'tracked' in go and v['RX_ENGINE'] == 'dfa')
    when('engine-vm', v['RX_ENGINE'] == 'vm')
    when('can-be-empty', v['nullable'] == 'yes'); when('needed-byte', v['RX_REQ_BYTE'] != 'none')
    if 'RX_DFA_SCAN' in v: k.add(SCAN.get(v['RX_DFA_SCAN'], 'search-' + v['RX_DFA_SCAN']))
    return k

def escaped(pat): return ES.encode_escape(pat.encode())

def main(av):
    if av[:1] == ['--gen'] and len(av) == 2:
        p2cb, why = load_oracle()
        if not p2cb: raise SystemExit('mixed_set: ' + why)
        for s, t in generate(p2cb).items():
            with open(os.path.join(av[1], s + '.rxt'), 'w', encoding='utf-8') as f: f.write(t)
    elif av[:1] == ['--list']:
        pcrec, n = os.environ.get('PCREC', os.path.join(ROOT, 'build/pcrec')), 0
        for _, name, pat, opts, _ in rows():
            k = kinds(pcrec, pat, opts)
            if all((w[1:] not in k) if w[0] == '-' else (w in k) for w in av[1:]):
                n += 1; print(name, ' '.join(args(pat, opts)), escaped(pat), ' '.join(sorted(k)), sep='\t')
        if not n: raise SystemExit('mixed_set: no row holds ' + ' '.join(av[1:]))
    else: raise SystemExit(__doc__)

if __name__ == '__main__': main(sys.argv[1:])
