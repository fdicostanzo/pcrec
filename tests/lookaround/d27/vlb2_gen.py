#!/usr/bin/env python3
"""vlb2_gen.py -- regenerates the stage-2 lookbehind D27 cells (blinded author, lane vlbd27).

Writes, next to this file: vlb2_match.rxt, vlb2_refuse.rxt, vlb2_oracle.tsv.
Oracle: libpcre2 10.46 (system libpcre2-8 via ctypes; no pcre2test, no bindings), python3 re where it
can compile the pattern, and HAND derivations (marked) where libpcre2 refuses a pattern pcrec is
promised to accept.  Re-run with a different build to refresh the "today" column:

    python3 vlb2_gen.py [PATH-TO-build/pcrec]     (default: <cell>/build/pcrec)

Scratch (compiled artifacts) goes under $PCREC_TMPDIR/scratch/vlbd27/ (default /var/tmp/pcrec-pcrec).
"""
import ctypes, os, re, subprocess, sys, tempfile, hashlib, itertools
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CELL = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
BIN = sys.argv[1] if len(sys.argv) > 1 else os.path.join(CELL, 'build', 'pcrec')
TMP = os.environ.get('PCREC_TMPDIR') or '/var/tmp/pcrec-pcrec'
SCR = os.path.join(TMP, 'scratch', 'vlbd27', 'gen')
os.makedirs(SCR, exist_ok=True)

# ---------------------------------------------------------------- libpcre2 via ctypes
L = ctypes.CDLL('libpcre2-8.so.0')
SZ = ctypes.c_size_t
L.pcre2_compile_8.restype = ctypes.c_void_p
L.pcre2_compile_8.argtypes = [ctypes.c_char_p, SZ, ctypes.c_uint32, ctypes.POINTER(ctypes.c_int),
                              ctypes.POINTER(SZ), ctypes.c_void_p]
L.pcre2_match_data_create_from_pattern_8.restype = ctypes.c_void_p
L.pcre2_match_data_create_from_pattern_8.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
L.pcre2_match_8.restype = ctypes.c_int
L.pcre2_match_8.argtypes = [ctypes.c_void_p, ctypes.c_char_p, SZ, SZ, ctypes.c_uint32, ctypes.c_void_p,
                            ctypes.c_void_p]
L.pcre2_get_ovector_pointer_8.restype = ctypes.POINTER(SZ)
L.pcre2_get_ovector_pointer_8.argtypes = [ctypes.c_void_p]
L.pcre2_pattern_info_8.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p]
L.pcre2_get_error_message_8.argtypes = [ctypes.c_int, ctypes.c_char_p, SZ]
L.pcre2_code_free_8.argtypes = [ctypes.c_void_p]
L.pcre2_match_data_free_8.argtypes = [ctypes.c_void_p]
UNSET = (1 << 64) - 1
CASELESS, UTF = 0x8, 0x80000


class P2:
    """a compiled libpcre2 pattern, or the compile error (err, offset)"""
    def __init__(self, pat, utf=False, ci=False):
        pb = pat.encode('utf-8')
        err = ctypes.c_int(0); off = SZ(0)
        opts = (UTF if utf else 0) | (CASELESS if ci else 0)
        self.code = L.pcre2_compile_8(pb, len(pb), opts, ctypes.byref(err), ctypes.byref(off), None)
        self.err = None; self.off = None; self.msg = None; self.lb = None
        if not self.code:
            self.err = err.value; self.off = off.value
            buf = ctypes.create_string_buffer(256)
            L.pcre2_get_error_message_8(err.value, buf, 256)
            self.msg = buf.value.decode()
        else:
            lb = ctypes.c_uint32(0)
            L.pcre2_pattern_info_8(self.code, 15, ctypes.byref(lb))
            self.lb = lb.value
            nc = ctypes.c_uint32(0)
            L.pcre2_pattern_info_8(self.code, 4, ctypes.byref(nc))
            self.ncap = nc.value
            self.md = L.pcre2_match_data_create_from_pattern_8(self.code, None)

    def match(self, subj, start=0):
        """-> None (nomatch) | list of (s,e)/None per group | 'ERR n'"""
        sb = subj if isinstance(subj, bytes) else subj.encode('utf-8')
        rc = L.pcre2_match_8(self.code, sb, len(sb), start, 0x40000000 if False else 0, self.md, None)
        if rc == -1:
            return None
        if rc < 0:
            return 'ERR %d' % rc
        ov = L.pcre2_get_ovector_pointer_8(self.md)
        out = []
        # number of groups = rc (highest set group + 1); report up to rc
        for i in range(rc):
            s, e = ov[2 * i], ov[2 * i + 1]
            out.append(None if s == UNSET else (s, e))
        return out


# ---------------------------------------------------------------- the cell catalogue
MATCH = []    # dicts
REFUSE = []   # dicts
COUNTG = []   # --count-groups rows


def esc_subj(b):
    if isinstance(b, str):
        b = b.encode('utf-8')
    o = []
    for c in b:
        ch = chr(c)
        if ch == '"': o.append('\\"')
        elif ch == '\\': o.append('\\\\')
        elif 32 <= c < 127: o.append(ch)
        else: o.append('\\x%02x' % c)
    return ''.join(o)


def short(b, n=44):
    s = esc_subj(b)
    if len(s) <= n:
        return s
    return s[:n - 12] + '...(len %d)' % len(b if isinstance(b, bytes) else b.encode('utf-8'))


def m(promise, pat, subs=(), enc='byte', ci=False, auto=None, groups=False, hand=None, note='',
      lb=None, sp=None, divergence=None):
    """a match block.  subs: curated subjects (str) or (startpos, str).  auto: alphabet for auto-picked
    subjects.  hand: {subject: (s,e)|None} for cells libpcre2 cannot answer (pcrec-only acceptance)
    or answers differently (divergence)."""
    MATCH.append(dict(promise=promise, pat=pat, subs=list(subs), enc=enc, ci=ci, auto=auto, groups=groups,
                      hand=hand, note=note, lb=lb, divergence=divergence))


def r(promise, pat, shape, off=None, enc='byte', note='', pcre2_expected=None, latent=False, args=None):
    """a refusal block.  shape: unbounded | contains | dupname | cap | ceiling | var | refnum"""
    REFUSE.append(dict(promise=promise, pat=pat, shape=shape, off=off, enc=enc, note=note, latent=latent))


# ===== P1 a reference counts the length of its group: positions ================================
P = 'P1-position'
m(P, r'(a|bc)(?<=\1)x', ['bcx', 'ax', 'abcx', 'x', 'bcbcx', 'bx'], groups=True, lb=2, note='before the lookbehind, varying group')
m(P, r'(a)(?<=\1)x', ['aax', 'ax', 'x', 'bax'], groups=True, lb=1)
m(P, r'(a{300})(?<=\1)x', ['a' * 300 + 'x', 'a' * 299 + 'x', 'a' * 301 + 'x', 'x'], lb=300)
m(P, r'(a)(?<=\1|b{300})x', ['ax', 'b' * 300 + 'x', 'bx'], lb=300)
m(P, r'(a)?(?<=\1)x', ['ax', 'x', 'bx', 'aax'], groups=True, lb=1, note='optional group: unset -> reference fails')
m(P, r'(?<=(a|bc)\1)x', ['aax', 'bcbcx', 'abx', 'ax', 'bcax', 'abcx'], groups=True, lb=4, note='group inside, reference after it')
m(P, r'(?<=(a)\1)x', ['aax', 'ax', 'aaax'], groups=True, lb=2)
m(P, r'(?<=\1(a))x', ['aax', 'ax', 'x', 'aaax'], lb=2, note='reference before its group inside the lookbehind: unset, so never matches')
m(P, r'(?<=\1)(a)', ['aa', 'a', 'ba'], lb=1, note='forward reference, group not yet set: fails')
m(P, r'(?<=\g{+1})(a)x', ['aax', 'ax'], lb=1)
m(P, r'(?<=\1)(a{300})x', ['a' * 600 + 'x', 'a' * 300 + 'x'], lb=300)
m(P, r'(?:(?<=\1)b|(a))+', ['aab', 'b', 'ab', 'aabb', 'aaa'], groups=True, note='forward reference that IS set, by an earlier iteration')
m(P, r'(?:(?<=\1)(?:c|bc)|(a|b))+', ['abcc', 'bbc', 'aabc'], groups=True, note='forward reference to a varying group, via the loop')
m(P, r'(a|bc)(?<=\1\1)x', ['aax', 'bcbcx', 'abcx', 'ax'], note='two references add')
m(P, r'(?<=\1a)(?:(b)|c)+x', ['bbax', 'cax'], note='reference before the group, other letters')

P = 'P1-chain'
m(P, r'(a)(\1)(?<=\2)x', ['aax', 'aaax', 'ax', 'x'], groups=True, lb=1)
m(P, r'(a)(b\1)(?<=\2)x', ['abax', 'abx', 'aabax'], groups=True, lb=2)
m(P, r'(a|bc)(d\1)(?<=\2)x', ['adax', 'bcdbcx', 'adbcx', 'bcdax'], groups=True, lb=3)
m(P, r'((a|bc)\2)(?<=\1)x', ['aax', 'bcbcx', 'abcx', 'bcbcbcx'], groups=True, lb=4)
m(P, r'(?<=(a|bc)(d\1))x', ['adax', 'bcdbcx', 'adbcx'], groups=True, lb=5)
m(P, r'(a|bc)(\1)(?<=\2)x', ['aax', 'bcbcx', 'abcx'], groups=True, lb=2)
m(P, r'(\2)(\3)(a)(?<=\1)x', ['aax', 'x', 'ax'], lb=1, note='forward chain, unset at its turn: never matches')
m(P, r'(\2)?(\3)?(a|bc)(?<=\1)x', ['aax', 'bcx', 'x'], lb=2)
m(P, r'(?<=\1)(\2)(\3)(a)x', ['aax', 'ax'], lb=1)
m(P, r'(a{300})(\1)(?<=\2)x', ['a' * 600 + 'x', 'a' * 300 + 'x', 'a' * 601 + 'x'], lb=300)
m(P, r'(a\2)?(b)(?<=\1)x', ['abx', 'bbx', 'bx'], lb=2)
m(P, r'(a|\2)(b)(?<=\1)x', ['abx', 'bx', 'aabx'], lb=1)
m(P, r'(b\2)(a)(?<=\1)x', ['bax', 'abx'], lb=2)
m(P, r'(a|\3)(b|\1)(c)(?<=\3)x', ['abcx', 'acx', 'bcx', 'cx', 'aabcx'], groups=True, lb=1, note='a cycle the lookbehind does not reach')
m(P, r'(a(?2))(b){0}(?<=\1)x', ['abx', 'ax', 'bx', 'aabx'], groups=True, lb=2)
m(P, r'(?:(a)|b(\1)){2}(?<=\2)x', ['abax', 'aabax', 'bbx'], note='reference into a group set by an earlier iteration')

P = 'P1-call'
m(P, r'(a)(\1)(?<=(?2))x', ['aaax', 'aax', 'ax'], groups=True, lb=1)
m(P, r'(a)(?(DEFINE)(?<g>\1b))(?<=(?&g))x', ['abx', 'aabx', 'ax'], lb=2, note='(?&g) = \\1b ends in b, group 1 ends in a: never matches')
m(P, r'(?(DEFINE)(?<g>a\2))(b)(?<=(?&g))x', ['abx', 'aabx', 'bx'], groups=True, lb=2)
m(P, r'(?(DEFINE)(?<g>a\2))(b|cd)(?<=(?&g))x', ['abx', 'acdx', 'cdx', 'abcdx'], lb=3)
m(P, r'(b)(?(DEFINE)(?<g>a\1))(?<=(?&g))x', ['abx', 'bx', 'abbx'], lb=2)
m(P, r'(?(DEFINE)(?<g>\2))(a)(?<=(?&g))x', ['aax', 'ax', 'x'], lb=1)
m(P, r'(?<=(?1))(a(?2){0})(b)x', ['abx', 'aabx', 'bx'], lb=1)
m(P, r'(a)(?<=(?1))x', ['aax', 'ax', 'x'], lb=1)
m(P, r'(a)(?<=\1(?1))x', ['aaax', 'aax', 'ax'], lb=2)
m(P, r'(a|bc)(?<=\1(?1))x', ['bcbcx', 'aax', 'abcx', 'bcax'], lb=4)
m(P, r'(?:(a|bc)(\1|b)){2}(?<=(?2))x', ['aabbcbcx'], note='call + chain inside a loop, hand-shaped subject')

# ===== P2 sums, cap and ceiling at the boundary =========================================
P = 'P2-sum-boundary'
m(P, r'(a{1,255})(?<=\1)x', ['a' * 255 + 'x', 'a' * 256 + 'x', 'ax', 'a' * 254 + 'x'], lb=255)
m(P, r'(a{1,127})(?<=\1\1)x', ['aax', 'a' * 254 + 'x', 'a' * 10 + 'x'], lb=254)
m(P, r'(a{65535})(?<=\1)x', ['a' * 65535 + 'x', 'a' * 65534 + 'x'], lb=65535)
m(P, r'(a{30000})(?<=\1\1)x', ['a' * 60000 + 'x', 'a' * 30000 + 'x'], lb=60000)
m(P, r'(a{200})(?<=\1\1)x', ['a' * 400 + 'x', 'a' * 200 + 'x', 'a' * 399 + 'x'], lb=400)
m(P, r'(a|bc)(?<=\1{2})x', ['aax', 'bcbcx', 'abcx', 'ax'], lb=4)
m(P, r'(a|bc)(?<=\1?)x', ['ax', 'bcx', 'x', 'bx'], lb=2)
m(P, r'()(?<=\1a)x', ['ax', 'x', 'aax'], lb=1)
m(P, r'(a{0})(?<=\1)x', ['x', 'ax'], lb=0)
m(P, r'(a?)(?<=\1)x', ['ax', 'x', 'aax'], groups=True, lb=1)
m(P, r'(a|bc)(\1\1)(\2\2)(\3\3)(\4\4)(\5\5)(\6\6)(?<=\7)x', ['a' * 127 + 'x', 'a' * 126 + 'x'],
  lb=128, note='doubling chain whose varying length stays under 255 (group 7: 64..128)')

# ===== P3 an unset group fails the reference ============================================
P = 'P3-unset'
m(P, r'(?:(a)|b)(?<=\1)x', ['ax', 'bx', 'abx'], groups=True)
m(P, r'(a)|b(?<=\1)x', ['a', 'bx', 'b', 'ba'])
m(P, r'(?:(a)|(b))(?<=\2)x', ['bx', 'ax'])
m(P, r'(?:(a)|b)(?<!\1)x', ['bx', 'ax', 'aax'], note='a reference to an unset group fails, so the NEGATIVE lookbehind succeeds (libpcre2 decides)')

# ===== P4 matching: order, caseless, spellings, polarity =================================
P = 'P4-spelling'
for sp in [r'\1', r'\g1', r'\g{1}', r'\g{-1}']:
    m(P, r'(a|bc)(?<=%s)x' % sp, ['bcx', 'ax', 'abcx', 'x'], lb=2, note='spelling %s' % sp)
m(P, r'(?<=\g{+1})(a|bc)x', ['bcx', 'ax'], lb=2, note='spelling \\g{+1}, forward')
for sp in [r'\k<n>', r"\k'n'", r'\k{n}', r'(?P=n)', r'\g{n}']:
    m(P, r'(?<n>a|bc)(?<=%s)x' % sp, ['bcx', 'ax', 'abcx', 'x'], lb=2, note='spelling %s' % sp)
m(P, r'(?P<n>a|bc)(?<=\k<n>)x', ['bcx', 'ax', 'x'], lb=2, note='(?P<n>) group spelling')
m(P, r"(?'n'a|bc)(?<=\g{n})x", ['bcx', 'ax', 'x'], lb=2)

P = 'P4-polarity'
m(P, r'(a|bc)(?<!\1)x', ['bcax', 'ax', 'bcx', 'x'], note='negative at once after the group: never matches')
m(P, r'(a|bc)(?<*\1)x', ['bcbcx', 'bcx', 'abcx'], groups=True, note='non-atomic positive; extract: bcbcx -> [2-5), group 1 [2-4)')
m(P, r'(a|bc)(?<!\1\1)x', ['bcx', 'bcbcx', 'ax', 'aax'], groups=True)
m(P, r'(a)(?<!b\1)x', ['ax', 'bax', 'abax'], groups=True)
m(P, r'(a|bc)(?<!b\1)x', ['ax', 'bax', 'bcx', 'bbcx'])
m(P, r'(a|bc)(*plb:\1)x', ['bcx', 'ax', 'x'], note='alpha spelling of positive lookbehind')
m(P, r'(a|bc)(*positive_lookbehind:\1)x', ['bcx', 'ax', 'x'])
m(P, r'(a|bc)(*nlb:\1)x', ['bcx', 'ax'])
m(P, r'(a|bc)(*negative_lookbehind:\1)x', ['bcx', 'ax'])
m(P, r'(a|bc)(*naplb:\1)x', ['bcbcx', 'bcx', 'abcx'], groups=True)
m(P, r'(a|bc)(*non_atomic_positive_lookbehind:\1)x', ['bcbcx', 'bcx'], groups=True)
m(P, r'(a)(?<=b\1)(?=x)', ['bax', 'ax'], note='lookahead after it')
m(P, r'(a)(?<=(?<!c)\1)x', ['ax', 'cax', 'bax'], note='nested lookbehind of the other polarity')
m(P, r'(a)(b)(?<=(?<=\1)b)x', ['abx', 'bbx', 'aabx'], groups=True, note='nested lookbehind holding a reference, inside a lookbehind')
m(P, r'(a)(?<=\1(?<=\1))x', ['aax', 'ax'], note='nested lookbehind AFTER the reference')
m(P, r'(a|bc)(?<=(?<=a)\1|x\1)y', ['aay', 'bcy', 'xbcy', 'aby'], note='alternation of different lengths with nested lookbehind')
m(P, r'(a|bc)(?<=x\1|y\1)z', ['xaz', 'ybcz', 'abcz', 'xbcz'])
m(P, r'(?<=(a|bc)|\1x)y', ['ay', 'bcy', 'xy', 'axy'], note='reference in a later alternative sees an unset group from the first alternative')

P = 'P4-startpos'
m(P, r'(a)(?<=\1)x', [(1, 'aax'), (2, 'aax'), (0, 'aax')], note='explicit start offsets')
m(P, r'(a)(?<=b\1)x', [(0, 'bax'), (1, 'bax'), (2, 'bax')], note='the lookbehind reads before the start offset')
m(P, r'(a|bc)(?<=\1)x', [(1, 'bcx'), (2, 'bcx'), (0, 'bcx')])

P = 'P4-caseless'
m(P, r'(?i)(a|bc)(?<=\1)x', ['BCx', 'Ax', 'bCx', 'bcX', 'ABCX', 'bx'], groups=True, note='extract: BCx -> [0-3)')
m(P, r'(a|bc)(?<=\1)x', ['BCx', 'bcx', 'bcX'], ci=True, note='flags i spelling of the same')
m(P, r'(?i)(a)(?<=\1)x', ['aAx', 'AAx', 'Aax'], groups=True)
m(P, r'(?i)(a|bc)(?<=\1\1)x', ['aAx', 'bCBcx', 'bcBcx'], groups=True)
m(P, r'(?i)(?<=(a|bc)\1)x', ['aAx', 'bcBCx', 'bcBc'])
m(P, r'(a|bc)(?<=\1)x', ['BCx', 'bcx', 'bCx'], note='no caseless: the reference is exact')

# ===== P5 DEFINE contributes nothing; {0} counts 0 =============================================
P = 'P5-define-zero'
m(P, r'(?<=a(?(DEFINE)(?<g>b+)))x', ['ax', 'abx', 'bx'], lb=1)
m(P, r'(?<=a(?(DEFINE)b+))x', ['ax', 'abx'], lb=1)
m(P, r'(?<=a(?(DEFINE)(?<g>(?&g)b)))x', ['ax', 'bx'], lb=1)
m(P, r'(?<=(?(DEFINE)a+)x)y', ['xy', 'ay', 'y'], lb=1)
m(P, r'(a(?(DEFINE)(?<g>b+)))(?<=\1)x', ['ax', 'abx', 'aax'], lb=1)
m(P, r'(?<=(?1))(a(?(DEFINE)(b+)))x', ['ax', 'aax', 'abx'], lb=1)
m(P, r'(a(?(DEFINE)(?<g>\1)))(?<=\1)x', ['ax', 'aax'], lb=1)
m(P, r'((?<=x(?(DEFINE)\1))a)', ['xa', 'a', 'ya'], lb=1)
m(P, r'((?<=x(?(DEFINE)(?1)))a)', ['xa', 'a'], lb=1)
m(P, r'(a(?(DEFINE)(?<g>b{40000}c{40000})))(?<=\1)x', ['ax', 'aax'], lb=1)
m(P, r'(a)(?<=\1{0}x)y', ['axy', 'xy', 'ay'], lb=1, note='{0}: counts 0 chars; (a) then needs x before y: never')
m(P, r'(?<=(?:a{0,2}){0}x)y', ['xy', 'y', 'ay', 'axy'], lb=1)
m(P, r'(?<=(?:a{1,300}){0}x|b{1,2})y', ['xy', 'by', 'bby', 'bbby', 'y'], lb=2)
m(P, r'(a{1,300})(?<=\1{0}x|b{1,2})y', ['ay', 'axy', 'abby'], lb=2)
m(P, r'(?<=(?:a{30000}){0}(?:b{30000}){0}(?:c{30000}){0}x)y', ['xy', 'y'], lb=1)
m(P, r'(?<=(?:a{30000}b{35535}){0}x)y', ['xy', 'y'], lb=1, note='35535: libpcre2 accepts too')
m(P, r'(?<=a(?:b){0})x', ['ax', 'abx', 'x'], lb=1)
m(P, r'(?<=(?:ab){0}c)x', ['cx', 'abx'], lb=1)

P = 'P5-lookahead-call-not-followed'
m(P, r'(a(?=\1)|b)(?<=\1)x', ['bbx', 'aax', 'bx', 'ax', 'abx'], groups=True, lb=1)
m(P, r'(a(?=\1))(?<=\1)x', ['ax', 'aax'], lb=1)
m(P, r'(a(?=(?1)))(?<=\1)x', ['ax', 'aax', 'aaax'], lb=1)
m(P, r'(a(?=\2))(b\1)?(?<=\1)x', ['ax', 'aabax', 'abax'], lb=1)
m(P, r'(a(?<=b(?=\1)))x', ['ax', 'bax', 'abx'], lb=1, note='RUN today: lookahead inside nested lookbehind')
m(P, r'(a)(?<=a(?=\1))x', ['ax', 'aax', 'bx'], lb=1, note='RUN today')
m(P, r'(a(?<=\2))(b)(?<=\1)x', ['abx', 'aabx', 'x'], lb=1, note='nested lookbehind that does not reach its own group')
m(P, r'(a)(b(?<=\1))(?<=\2)x', ['abx', 'aabx', 'x'], lb=1)
m(P, r'(?<=\2)(a)(b(?<=\1))x', ['abx', 'aabx', 'x'], lb=1)
m(P, r'((?<=\2))(a(?=\1))', ['a', 'aa', 'x'], lb=1)
m(P, r'((?<=(?2)))(a(?=(?1)))', ['a', 'x'], lb=1, note='libpcre2 gives a recursion-loop error on aa, so that subject is left out')
m(P, r'((?=(?<=\2)))(a(?=\1))', ['a', 'aa', 'x'], lb=1)
m(P, r'((?<=\2))(a(?(DEFINE)(?<=\1)))', ['a', 'aa'], lb=1)
m(P, r'((?<=(?2)))(a(?(DEFINE)(?<=(?1))))', ['a', 'aa'], lb=1)
m(P, r'(?J)(?<n>a)(?<n>b)?(?<=x(?=\k<n>))y', ['ay', 'xy', 'aby', 'axy'], lb=1, note='RUN today: a duplicated name under a lookahead')
m(P, r'(?J)(?<n>a)(?<n>b)?(?<=x(?(DEFINE)\k<n>))y', ['ay', 'xy', 'aby', 'axy'], lb=1, note='RUN today: a duplicated name under a DEFINE')
m(P, r'(?J)(?<n>a)|(?<n>bc)(?<=\1)x', ['a', 'bcx', 'bx', 'cbcx', 'bc'], lb=1, note='numbered reference to a duplicated-name group is NOT refused (lb 1)')

# ===== P6 stage-1 baselines that must keep holding (RUN today) ================================
P = 'P6-baseline-stage1'
m(P, r'(?<=(?:)*a)x', ['ax', 'x'], hand={'ax': (1, 2), 'x': None}, lb=1,
  note='stage-1 divergence: pcrec accepts, libpcre2 refuses; hand: the zero-width repeat counts 0')
m(P, r'(?<=a|bc)x', ['ax', 'bcx', 'cx'], lb=2, note='stage 1: alternation of different lengths')
m(P, r'(?<=a{1,3})x', ['ax', 'aaax', 'x', 'bx'], lb=3)
m(P, r'^(?(DEFINE)(?<g>a|ab))ab(?<=(?&g))$', ['ab', 'a', 'abab'], lb=2, note='stage-1: a call to different fixed lengths')
m(P, r'^(?:(?<g>a|ab)){0}ab(?<=(?&g))$', ['ab', 'a'], lb=2)

# ===== P7 divergences from libpcre2 (pcrec's answer, hand-derived) ===============================
P = 'P7-divergence'
m(P, r'((?:)*)(?<=\1)x', ['x', 'ax', 'xx'], hand={'x': (0, 1), 'ax': (1, 2), 'xx': (0, 1)},
  note='5.1: group with a zero-width unbounded repeat counts 0; libpcre2 err 125; hand: group empty')
m(P, r'((?:)*a)(?<=\1)x', ['ax', 'x', 'aax'], hand={'ax': (0, 2), 'x': None, 'aax': (1, 3)}, note='5.1')
m(P, r'(a(?:\b)*)(?<=\1)x', ['ax', 'x', 'a x'], hand={'ax': (0, 2), 'x': None, 'a x': None},
  note='5.1: \\b between a and x is no boundary, so (?:\\b)* matches nothing; a x has a space')
m(P, r'(?<=(?:a{30000}b{35536}){0}x)y', ['xy', 'y', 'ay'], hand={'xy': (1, 2), 'y': None, 'ay': None},
  note='5.2: libpcre2 err 187; pcrec applies the ceiling to the length, {0} counts 0')
m(P, r'(a{40000}b{40000})(?<=\1{0}x)y', ['xy', 'y'], hand={'xy': None, 'y': None},
  note='5.2: libpcre2 err 187. group then lookbehind x then y: the group ends in b, so x never precedes; hand: no subject matches (compile-only promise)')
m(P, r'(a(?:b{40000}c{40000}){0})(?<=\1)x', ['ax', 'aax', 'x'], hand={'ax': (0, 2), 'aax': (1, 3), 'x': None},
  note='5.2: libpcre2 err 187; lb 1; hand')
m(P, r'(?<=\ba{1,2})x', [(3, 'baax')], hand={'baax': None}, divergence='5.3',
  note='5.3 byte mode: nomatch for both engines (derived: no boundary before the a run)')
m(P, r'(?<=\ba{1,2})x', [(3, 'baax')], enc='utf8', hand={'baax': None}, divergence='5.3',
  note='5.3 UTF: libpcre2 clips backward reads at startpos-lb and answers [3-4); pcrec does not clip, so it answers like byte mode (nomatch). The extract sentence does not say whose answer is [3-4): see FINDINGS')

# ===== P8 UTF / characters ====================================================================
P = 'P8-utf'
m(P, '(é|ab)(?<=\\1)x', ['éx', 'abx', 'aéx', 'ébx'], enc='utf8', groups=True, lb=2, note='2-byte capture; lengths in characters')
m(P, '(日本)(?<=\\1)x', ['日本x', '日x', 'x'], enc='utf8', lb=2, note='3-byte characters')
m(P, '(?<=(é)\\1)x', ['ééx', 'éx', 'éééx'], enc='utf8', groups=True, lb=2)
m(P, r'(.)(?<=\1)x', ['éx', '日x', '\U0001d11ex', 'ax', 'x'], enc='utf8', groups=True, lb=1, note='1..4-byte one-character group')
m(P, r'(.{2})(?<=\1)x', ['é日x', '\U0001d11eéx', 'ax'], enc='utf8', groups=True, lb=2)
m(P, r'(.)(\1)(?<=\2)x', ['ééx', 'é日x', '日日x'], enc='utf8', groups=True, lb=1)
m(P, '(é|日本)(?<=\\1\\1)x', ['ééx', '日本日本x', 'é日本x'], enc='utf8', lb=4)
m(P, r'(?i)(k)(?<=\1)x', ['kKx', 'kKx', 'Kkx', 'Kkx', 'x'], enc='utf8', groups=True, lb=1,
  note='extract: kKx -> [1-3) chars; KELVIN SIGN folds to k')
m(P, r'(?i)(s)(?<=\1)x', ['sſx', 'ſsx', 'ssx', 'SSx'], enc='utf8', groups=True, lb=1, note='LONG S folds to s')
m(P, '(?i)(é)(?<=\\1)x', ['Éx', 'éx', 'éÉx'], enc='utf8', groups=True, lb=1)
m(P, '(?i)(é|bc)(?<=\\1\\1)x', ['éÉx', 'Ééx', 'bcBCx'], enc='utf8', lb=4)
m(P, r'(.)(?<=\1)x', ['éx', 'ax', '日x'], ci=True, enc='utf8', note='flags i + utf8')
m(P, r'(?<=\1)(.)x', ['ééx', 'aax'], enc='utf8', note='forward, UTF: unset fails')
m(P, r'(?:(.)|b)(?<=\1)x', ['éx', 'bx', 'ébx'], enc='utf8', groups=True, note='unset in UTF mode')
m(P, '(é)(?<=b\\1)x', [(0, 'béx'), (1, 'béx'), (3, 'béx')], enc='utf8', note='startpos is in bytes (0, 1 and 3 are character boundaries)')

# ===== P9 chains: no complexity limit ===========================================================
P = 'P9-chain'


def Dk(k):
    return '()' + ''.join('(\\%d\\%d)' % (j, j) for j in range(1, k)) + '(?<=\\%d)x' % k


def Sk(k):
    return '(a)' + ''.join('(\\%d)' % j for j in range(1, k)) + '(?<=\\%d)x' % k


for k in (3, 20, 100, 2000):
    m(P, Dk(k), ['x', 'ax', 'y', 'xx'], lb=0, note='D(%d): zero-width doubling chain' % k)
for k in (2001, 5000):
    m(P, Dk(k), ['x', 'ax', 'y', 'xx'], lb=0, hand={'x': (0, 1), 'ax': (1, 2), 'y': None, 'xx': (0, 1)},
      note='D(%d): libpcre2 err 135 (too complicated); pcrec accepts; hand-derived: every group is empty' % k)
for k in (3, 20):
    m(P, Sk(k), ['a' * k + 'x', 'a' * (k - 1) + 'x', 'a' * (k + 1) + 'x', 'x'], lb=1, note='S(%d): single-reference chain' % k)
m(P, Sk(2000), ['a' * 2000 + 'x', 'a' * 1999 + 'x'], lb=1, note='S(2000): libpcre2 accepts')
m(P, Sk(2001), ['a' * 2001 + 'x', 'a' * 2000 + 'x', 'a' * 2002 + 'x'],
  hand={'a' * 2001 + 'x': (0, 2002), 'a' * 2000 + 'x': None, 'a' * 2002 + 'x': (1, 2003)}, lb=1,
  note='S(2001): libpcre2 err 135; pcrec accepts; hand: each group matches one a, group 2001 = a')

# ===== refusals ================================================================================
P = 'R-unbounded'
r(P, r'(a+)(?<=\1)x', 'unbounded', 4)
r(P, r'(a+)(b\1)(?<=\2)x', 'unbounded')
r(P, r'(a|bc)(?<=\1{2,})x', 'unbounded')
r(P, r'(a*)(?<=\1)x', 'unbounded')
r(P, r'(a{2,})(?<=\1)x', 'unbounded')
r(P, r'(a)(?<=\1+)x', 'unbounded')
r(P, r'(?<=\1*)(a)', 'unbounded')
r(P, r'(a)(?<=\1|b+)x', 'unbounded', 3, note='stage-1 reason kept (RUN today)')
r(P, r'(a(?1)?)(?<=\1)x', 'unbounded')
r(P, r'(?<=(a\1))x', 'unbounded')
r(P, r'(a|b\1)(?<=\1)x', 'unbounded')
r(P, r'(a\1?)x(?<=\1)', 'unbounded')
r(P, r'(a|\2)(b|\1)(?<=\1)x', 'unbounded')
r(P, r'(a\2)?(b\1)?(?<=\1)x', 'unbounded')
r(P, r'(a(?2)?)(b\1)(?<=\2)x', 'unbounded')
r(P, r'(?(DEFINE)(?<g>a\2))(b+)(?<=(?&g))x', 'unbounded')
r(P, r'(?(DEFINE)(?<g>a\1))(?<=(?&g))x', 'unbounded')
r(P, r'(?(DEFINE)(?<g>\1))(a)(?<=(?&g))x', 'unbounded', note='g IS group 1')
r(P, r'(?<=(a(?2)))x(b\1)?', 'unbounded')
r(P, r'(?<=a+|${v})x', 'unbounded', 0, note='pcrec-only: an alternative unbounded without the variable')
r(P, r'(a)(?<=\1|b{1,2}|c+)x', 'unbounded', 3)
r(P, r'(a)(?<=(?:\1)+)x', 'unbounded')

P = 'R-contains'
r(P, r'(a(?<=\1))x', 'contains', 2)
r(P, r'(a(?<=\1)|b)x', 'contains')
r(P, r'(?<=(a(?<=\1)))x', 'contains', 6)
r(P, r'((?<=\2)a)(b(?1))?x', 'contains')
r(P, r'((?<=(?1))a)x', 'contains', 1)
r(P, r'(a(?(DEFINE)(?<g>(?<=\1)b)))x', 'contains', 17)
r(P, r'(a(?=(?<=\1)))x', 'contains', 5)
r(P, r'((?=(?<=\2)))(a(?=(?<=\1)))', 'contains', 4)
r(P, r'((?=(?<=(?2))))(a(?=(?<=(?1))))', 'contains', 4)
r(P, r'((?<=\2))(a(?=(?=(?<=\1))))', 'contains', 1)
r(P, r'((?<=\2))(a(?=(?(DEFINE)(?<=\1))))', 'contains', 1)
r(P, r'(?<=(?R))x', 'contains', note='call to the whole pattern, which contains the lookbehind')
r(P, r'((?<=(?2))a)(b|(?1))', 'contains')
r(P, r'((?<=(?1))a)', 'contains', 1)
r(P, r'((?<=(?2)))(a(?<=(?1)))', 'contains', 1, note='call inside a lookbehind nested in it')

P = 'R-dupname'
r(P, r'(?J)(?:(?<n>a)|(?<n>b))(?<=\k<n>)x', 'dupname')
r(P, r'(?J)(?<n>a)(?<n>a)?(?<=\k<n>)x', 'dupname', note='same widths: still refused')
r(P, r'(?J)(?<n>a)(?<n>b)?(?(DEFINE)(?<g>\k<n>))(?<=(?&g))x', 'dupname')
r(P, r'(?J)(?<n>a)(?<n>b)?(c\k<n>)(?<=\3)x', 'dupname', 27)
r(P, r'(?J)(?<n>a)(?<n>b)?(?<=\k<n>)x', 'dupname')
r(P, r"(?J)(?<n>a)(?<n>b)?(?<=\k'n')x", 'dupname')
r(P, r'(?J)(?<n>a)(?<n>b)?(?<=(?P=n))x', 'dupname')
r(P, r'(?J)(?<n>a)(?<n>b)?(?<=\g{n})x', 'dupname')

P = 'R-branchreset-latent'
r(P, r'(?|(a)|(b))(?<=\1)x', 'reset', latent=True, note='today refused for module branch-reset (a different reason); the promise is for the day (?| is built. shape not asserted')
r(P, r'(a)(?<=\1)(?|b|c)x', 'reset', latent=True)
r(P, r'(?|(a)|(bc))(?(DEFINE)(?<g>\1))(?<=(?&g))x', 'reset', 31, latent=True)
r(P, r'(?|(a)|(bc))(d\1)(?<=\2)x', 'reset', 17, latent=True)
r(P, r'(?<=(?|(a)|(b+))(?1))x', 'reset', 0, latent=True)
r(P, r'(?<=(?|(a)|(b(?<=c+)))d+(?1))x', 'reset', 13, latent=True)
r(P, r'(?<=(?|(a)|(b{40000}))c{30000}(?1))x', 'ceiling', 0, latent=True)

P = 'R-cap-ceiling'
r(P, r'(a{1,128})(?<=\1\1)x', 'cap', note='stage-1 reason kept')
r(P, r'(a{300})(?<=\1|b{1,2})x', 'cap')
r(P, r'(a{1,256})(?<=\1)x', 'cap')
r(P, r'(a)(?(DEFINE)(?<g>\1{1,300}))(?<=(?&g))x', 'cap')
r(P, r'(a{65535})(?<=\1b)x', 'ceiling')
r(P, r'(a{40000})(?<=\1\1)x', 'ceiling')
r(P, r'(a{65535})(\1\1)(\2\2)(?<=\3)x', 'ceiling', 22)
r(P, r'(a{65535})(\1\1)(?<=\2)x', 'ceiling', note='true length 131070')
r(P, r'(?<=(?:(?:a{65535}){65535}){65535})x', 'ceiling', 0, note='finite past 2^40 with no reference; today says unbounded, which the promise forbids')
r(P, r'(a|bc)(\1\1)(\2\2)(\3\3)(\4\4)(\5\5)(\6\6)(\7\7)(?<=\8)x', 'cap', note='doubling chain past 255 is refused for the cap, not for complexity')
r(P, r'(a{1,127})(?<=\1\1\1)x', 'cap', note='3*127 = 381 > 255')
r(P, r'(?<=a{30000}b{40000})x', 'ceiling', 0, note='stage-1 ceiling baseline, no reference')

P = 'R-var-callout'
r(P, r'(${v})(?<=\1)x', 'var', 6, note="r146 ruling: @6, extract §2 'at the lookbehind's own offset'")
r(P, r'(a)(?<=\1${v})x', 'var', 3)
r(P, r'(${v})(?<=(?1))x', 'var', 6, note="r146 ruling: @6, extract §2 'at the lookbehind's own offset'")
r(P, r'(?(DEFINE)(?<g>${v}))(?<=(?&g))x', 'var')
r(P, r'(?<=${v})x', 'var', 0)
r(P, r'(?<=a(?C"c,consume"))x', 'var', 0, note='a consuming callout, direct')

P = 'R-first-fault-offset'
r(P, r'(a(?<=b(?<=\1)))x', 'contains', 7, note='inner fault written first')
r(P, r'(?J)(?<n>a)(?<n>b)?(?<=c(?<=\k<n>))x', 'dupname', 24)
r(P, r'(a(?<=b(?<=(?1))))x', 'contains', 7)
r(P, r'(?<=x(a(?<=b(?<=\1))))y', 'contains', 12)
r(P, r'(?<=b(?<=(a\1)))x', 'unbounded', 5)
r(P, r'(?<=(?<=c+)a{1,300})x', 'unbounded', 4)
r(P, r'(a(?<=b+(?<=(?1))))x', 'unbounded', 2, note='OUTER fault written first')
r(P, r'(a)(?<=b+(?<=\1+))x', 'unbounded', 3)
r(P, r'(?<=b+(?<=c+))x', 'unbounded', 0)
r(P, r'(?<=b+|(?<=c+))x', 'unbounded', 0)
r(P, r'(?<=a{60000}b{6000}(?<=c+))x', 'ceiling', 0)
r(P, r'(?<=a{1,300}(?<=c+))x', 'unbounded', 12, note='the 255 limit waits for the alternatives: the inner is reported')
r(P, r'(?J)(?<=\3)(?<n>a)(?<n>b)?(c(?<=\k<n>))x', 'dupname', 28, note='met in a reached group')
r(P, r'(?<=\1)(c(?<=\1))x', 'contains', 9)
r(P, r'(?<=\1b+)(c(?<=\1))x', 'contains', 11, note="r146 ruling: shape not promised (extract §2's last paragraph, §6); the offset is; pcrec's shape recorded")
r(P, r'((?<=\2))(a(?<=\1))', 'contains', 1)
r(P, r'(?<=\1)(b(?<=\2))(c(?<=\1))x', 'contains', 19, note='the third')
r(P, r'(?<=a(?(DEFINE)(?<=b+))c+)x', 'unbounded', 0, note='a lookbehind inside DEFINE is judged after its holder: the holder (c+) first')
r(P, r'(?<=a(?(DEFINE)(?<=b+)))x', 'unbounded', 15, note='5.5: libpcre2 ACCEPTS; pcrec refuses (RUN today @15)')
r(P, r'(?<=a(?(DEFINE)(?<g>(?<=b+))))x(?&g)', 'unbounded', 20, note="5.5: libpcre2 accepts and answers wrongly; pcrec refuses at the inner lookbehind (r146 ruling: @20, extract §5 class 5 'at the inner lookbehind's offset')")
r(P, r'(?<=(x(?<=\2)))(b\1)y', 'contains', 6, note='cycle through a group holding a nested lookbehind (the inner)')
r(P, r'(?<=(x\2(?<=c+)))(b\1)y', 'unbounded', 0, note='the outer, unbounded')
r(P, r'(a)(?<=\2)x', 'refnum', 7, note="a reference to a group that does not exist: the reference error, not a lookbehind refusal (libpcre2 err 115 @8; r146 ruling: pcrec's reference error at the escape, extract §2, pattern_language.md §7.3¶3)")
r(P, r'(a)(?<=\g{3})x', 'refnum', 7, note="r146 ruling: the reference error at the escape (libpcre2 @11), extract §2, pattern_language.md §7.3¶3")
r(P, r'(?<=\k<nope>)x', 'refnum', 4, note="unknown group name (r146 ruling: the reference error at the escape, libpcre2 @7; extract §2, pattern_language.md §7.3¶3)")

# ===== P10 a {0} section is width 0 inside a lookbehind (the owner's ruling 2026-12-02,
# "zero-count-accept: width"; lane vlbfix2, NOT the blinded author). libpcre2 refuses every
# pattern here (err 125, its lexical bound); pcrec accepts more (pattern_language.md §7.4). Hand
# oracle: python re on the pattern where it compiles, else on the {0}-deleted reduction.
P = 'P10-zero-count'
m(P, r'(?<=(?:a{0})*b)x', ['bx', 'abx', 'x', 'axbx', 'b'], hand={'bx': (1, 2), 'abx': (2, 3), 'x': None, 'axbx': (3, 4), 'b': None},
  note='a {0} body under * is width 0')
m(P, r'(?<=a(?:b*){0}c)x', ['acx', 'abcx', 'cx', 'xacx'], hand={'acx': (2, 3), 'abcx': None, 'cx': None, 'xacx': (3, 4)},
  note='a(?:b*){0}c is effectively ac')
m(P, r'(?<=(?:a+){0}x)y', ['xy', 'y', 'axy', 'ay'], hand={'xy': (1, 2), 'y': None, 'axy': (2, 3), 'ay': None},
  note='unbounded body under {0}; no reference')
m(P, r'(?<=a(?:b+){0})x', ['ax', 'abx', 'x'], hand={'ax': (1, 2), 'abx': None, 'x': None},
  note='unbounded body under {0}, last item')
m(P, r'(a+)(?<=\1{0}x)y', ['axy', 'ay', 'xy', 'aaxy'], hand={'axy': None, 'ay': None, 'xy': None, 'aaxy': None},
  note='a reference under {0}: width 0')
m(P, r'((?:a+){0}b)(?<=\1)x', ['bx', 'abx', 'x', 'bbx'], hand={'bx': (0, 2), 'abx': (1, 3), 'x': None, 'bbx': (1, 3)},
  note='cycle-free reference to a group holding an unbounded {0} body')
m(P, r'((?:a+){0}b)(?<=(?1))x', ['bx', 'abx', 'x', 'bbx'], hand={'bx': (0, 2), 'abx': (1, 3), 'x': None, 'bbx': (1, 3)},
  note='the call twin')
m(P, r'(a(?1){0})(?<=\1)x', ['ax', 'aax', 'x', 'bax'], hand={'ax': (0, 2), 'aax': (1, 3), 'x': None, 'bax': (1, 3)},
  note='a self-call under {0}: group 1 has width 1, no cycle')
m(P, r'(a\1{0})(?<=\1)x', ['ax', 'aax', 'x', 'bax'], hand={'ax': (0, 2), 'aax': (1, 3), 'x': None, 'bax': (1, 3)},
  note='a self-reference under {0}')
m(P, r'(a(?1){0})(?<=(?1))x', ['ax', 'aax', 'x', 'bax'], hand={'ax': (0, 2), 'aax': (1, 3), 'x': None, 'bax': (1, 3)},
  note='the call twin')
m(P, r'(?(DEFINE)(?<g>a(?&g){0}))(?<=(?&g))x', ['ax', 'x', 'bx', 'aax'], hand={'ax': (1, 2), 'x': None, 'bx': None, 'aax': (2, 3)},
  note='a DEFINE group calling itself under {0}')
m(P, r'(a(?2){0})(b(?2)?){0}(?<=\1)x', ['ax', 'aax', 'x', 'bax'], hand={'ax': (0, 2), 'aax': (1, 3), 'x': None, 'bax': (1, 3)},
  note='a recursive group reached only under {0}')
m(P, r'(a(?1)?)(?<=(?1){0}x)y', ['axy', 'ay', 'xy', 'aaxy'], hand={'axy': None, 'ay': None, 'xy': None, 'aaxy': None},
  note='an unbounded call under {0}')
m(P, r'(?<=(?:\1+){0}x)(b)y', ['xby', 'by', 'axby', 'xy'], hand={'xby': (1, 3), 'by': None, 'axby': (2, 4), 'xy': None},
  note='a forward reference under {0}')
m(P, r'((?<=x(?:\1){0})a)', ['xa', 'a', 'bxa', 'xxa'], hand={'xa': (1, 2), 'a': None, 'bxa': (2, 3), 'xxa': (2, 3)},
  note='a reference to the enclosing group under {0}: no re-entry')
m(P, r'(?J)(?<n>a)(?<n>b)?(?<=x(?:\k<n>){0})y', ['axy', 'abxy', 'ay', 'xy'], hand={'axy': None, 'abxy': None, 'ay': None, 'xy': None},
  note='a reference by a duplicated name under {0}')

# --count-groups rows (cli.md 2.13): (pattern, expected) -- expected is 'N' (count) or 'refuse:SHAPE'
COUNTG.extend([
    (r'(a)(?<=(?1)|b+)x', 'refuse:unbounded'),
    (r'(a|bc)(?<=\1)x', '1'),
    (r'(a)(\1)(?<=\2)x', '2'),
    (r'(a+)(?<=\1)x', 'refuse:unbounded'),
    (r'(a(?<=\1))x', 'refuse:contains'),
    (r'(a{1,128})(?<=\1\1)x', 'refuse:cap'),
    (r'(?J)(?<n>a)(?<n>b)?(?<=\k<n>)x', 'refuse:dupname'),
    (r'(${v})(?<=\1)x', 'refuse:var'),
])

# ---------------------------------------------------------------- shapes -> today's sentence keywords
KEYS = {
    'unbounded': ['bounded length'],
    'contains': ['group that contains it'],
    'dupname': ['duplicated group name'],
    'cap': ['255'],
    'ceiling': ['65535'],
    'var': ['depends on a variable'],
    'reset': [],
    'refnum': ['reference'],
}
LB_RE = re.compile(r'\(\?<[=!*]|\(\*(?:plb|nlb|naplb|positive_lookbehind|negative_lookbehind|non_atomic_positive_lookbehind):')


# ---------------------------------------------------------------- run
def run_pcrec(args, timeout=120):
    try:
        p = subprocess.run([BIN] + args, capture_output=True, timeout=timeout)
        return p.returncode, (p.stdout + p.stderr).decode('utf-8', 'replace')
    except subprocess.TimeoutExpired:
        return 124, 'TIMEOUT'


def observe_match(cell, idx):
    """today's build: compile; if accepted, gcc + run every subject.  -> (verdict, {subject_key: text})"""
    pat = cell['pat']
    args = ['--features', 'all', '--emit-main', '-o', os.path.join(SCR, 'c%d.c' % idx), '--pattern', pat]
    if cell['enc'] == 'utf8': args += ['-e', 'utf8']
    if cell['ci']: args += ['-i']
    rc, msg = run_pcrec(args)
    if rc != 0:
        return 'refused: ' + msg.strip().replace('pcrec: ', '', 1)[:150], None
    exe = os.path.join(SCR, 'c%d' % idx)
    g = subprocess.run(['gcc', '-O0', '-w', '-o', exe, os.path.join(SCR, 'c%d.c' % idx)], capture_output=True)
    if g.returncode != 0:
        return 'gcc failed', None
    res = {}
    for sub in cell['cases']:
        sp, subj = sub['sp'], sub['subj']
        if sp:
            res[(sp, subj)] = 'startpos unsupported by emit-main'
            continue
        p = subprocess.run([exe, subj], capture_output=True, timeout=60)
        out = p.stdout.decode().strip()
        res[(sp, subj)] = out
    for f in ('c%d.c' % idx, 'c%d.h' % idx, 'c%d' % idx):
        try: os.unlink(os.path.join(SCR, f))
        except OSError: pass
    return 'compiled', res


def observe_refuse(cell, idx):
    args = ['--features', 'all', '-o', os.path.join(SCR, 'r%d.c' % idx), '--pattern', cell['pat']]
    if cell['enc'] == 'utf8': args += ['-e', 'utf8']
    rc, msg = run_pcrec(args)
    for f in ('r%d.c' % idx, 'r%d.h' % idx):
        try: os.unlink(os.path.join(SCR, f))
        except OSError: pass
    return rc, msg.strip()


def charspan(subj_b, s, e):
    try:
        return '%d-%d' % (len(subj_b[:s].decode('utf-8')), len(subj_b[:e].decode('utf-8')))
    except UnicodeDecodeError:
        return '?'


def fmt_span(x):
    return 'nomatch' if x is None else '[%d-%d)' % x


def build_matches():
    """compute expectations for MATCH; fills cell['cases'] = [{sp, subj, exp, groups, oracle}]"""
    for cell in MATCH:
        utf = cell['enc'] == 'utf8'
        p2 = P2(cell['pat'], utf=utf, ci=cell['ci'])
        cell['p2'] = p2
        cases = []
        seen = set()

        def add(sp, subj):
            key = (sp, subj)
            if key in seen: return
            seen.add(key)
            cases.append(dict(sp=sp, subj=subj))
        for s in cell['subs']:
            if isinstance(s, tuple): add(s[0], s[1])
            else: add(0, s)
        # auto-picked subjects
        if cell['auto'] and p2.code:
            alpha = cell['auto']
            ms, ns = [], []
            for L_ in range(1, 6):
                for t in itertools.product(alpha, repeat=L_):
                    sj = ''.join(t)
                    res = p2.match(sj)
                    (ms if res else ns).append(sj)
                    if len(ms) >= 2 and len(ns) >= 2 and L_ >= 3: break
            for sj in ms[:2] + ns[-2:]: add(0, sj)
        # expectation
        for c in cases:
            subj = c['subj']
            sb = subj.encode('utf-8')
            hand = cell['hand']
            if hand is not None and subj in hand:
                c['exp'] = hand[subj]; c['groups'] = None
                c['oracle'] = 'hand'
                if p2.code:
                    c['oracle'] = 'hand+pcre2-differs'
                continue
            if not p2.code:
                c['exp'] = 'NOORACLE'; c['oracle'] = 'none (libpcre2 err %d, no hand)' % p2.err; c['groups'] = None
                continue
            res = p2.match(sb, c['sp'])
            if isinstance(res, str):
                c['exp'] = res; c['groups'] = None; c['oracle'] = 'pcre2'
                continue
            c['exp'] = None if res is None else res[0]
            c['groups'] = res
            c['oracle'] = 'pcre2'
            # python re cross-check, only for ASCII byte-mode cells it can compile
            if cell['enc'] == 'byte' and cell['pat'].isascii() and c['sp'] == 0 and subj.isascii() and not re.search(r'\\[0-9]{2,}', cell['pat']):
                try:
                    flags = re.ASCII | (re.IGNORECASE if cell['ci'] else 0)
                    pr = re.compile(cell['pat'], flags)
                    mm = pr.search(subj)
                    py = None if mm is None else mm.span()
                    c['py'] = 'agree' if py == c['exp'] else 'DISAGREE %s' % (fmt_span(py),)
                except (re.error, RecursionError, OverflowError):
                    c['py'] = 'n/a'
            else:
                c['py'] = 'n/a'
        cell['cases'] = cases


def main():
    build_matches()
    # observe in parallel
    def obs_m(ix): return observe_match(MATCH[ix], ix)
    with ThreadPoolExecutor(max_workers=6) as ex:
        mobs = list(ex.map(obs_m, range(len(MATCH))))
        robs = list(ex.map(lambda ix: observe_refuse(REFUSE[ix], ix), range(len(REFUSE))))
    findings = []
    # ---- rxt: matches
    out = []
    out.append('# vlb2_match.rxt -- stage-2 lookbehind (backreference inside a lookbehind): what MATCHES.')
    out.append('# D27 spec-first cells, lane vlbd27: written from docs/design/vlb_d27_extract.md (rev 5.4 cut), NOT from the code.')
    out.append('# Generated by vlb2_gen.py; oracle per case in vlb2_oracle.tsv (libpcre2 10.46 where it answers; HAND where not).')
    out.append('# Every block is a PROMISE to pcrec after stage 2; today most are refused (column "today" in the TSV).')
    out.append('# Spans are BYTE offsets; for -e utf8 cells the character spans are in the TSV and the block comments.')
    out.append('description stage-2 lookbehind references: match cells (D27, blinded author)')
    out.append('tag suite=vlb-stage2, author=d27-blinded')
    out.append('')
    ncases = 0
    tsv = []
    for ix, cell in enumerate(MATCH):
        pat = cell['pat']
        verdict, res = mobs[ix]
        promise = cell['promise']
        py_all = all(c.get('py') == 'agree' for c in cell['cases']) and cell['cases']
        any_hand = any(c['oracle'].startswith('hand') or c['oracle'].startswith('none') for c in cell['cases'])
        out.append('# %s%s' % (promise, (' -- ' + cell['note']) if cell['note'] else ''))
        if cell['p2'].code and cell['p2'].lb is not None:
            out.append('# libpcre2 lb=%d%s' % (cell['p2'].lb, '' if cell['lb'] is None or cell['lb'] == cell['p2'].lb else '  (EXTRACT SAYS %d)' % cell['lb']))
            if cell['lb'] is not None and cell['lb'] != cell['p2'].lb:
                findings.append('lb mismatch %r: extract %s libpcre2 %s' % (pat[:60], cell['lb'], cell['p2'].lb))
        elif not cell['p2'].code:
            out.append('# libpcre2 refuses this pattern: err %d @%d (%s); expectations are hand-derived' % (cell['p2'].err, cell['p2'].off, cell['p2'].msg))
        if any(c['oracle'] == 'hand+pcre2-differs' for c in cell['cases']):
            out.append('# NOTE: libpcre2 ACCEPTS this pattern but its answer differs from pcrec\'s promised one (divergence): hand')
        pe_ascii = all(32 <= ord(ch) < 127 for ch in pat)
        if not py_all:
            out.append('# pcre2-only')
        if pe_ascii:
            out.append('pattern ' + pat)
        else:
            out.append('pattern-esc "%s"' % esc_subj(pat))
        out.append('features all')
        if cell['enc'] == 'utf8': out.append('encoding utf8')
        if cell['ci']: out.append('flags i')
        if any_hand: out.append('oracle none hand-derived, libpcre2 refuses or differs (see vlb2_oracle.tsv)')
        else: out.append('oracle pcre2/10.46')
        for c in cell['cases']:
            subj = c['subj']; sb = subj.encode('utf-8'); sp = c['sp']
            ncases += 1
            ex = c['exp']
            if isinstance(ex, str):
                findings.append('NO EXPECTATION %r on %r: %s' % (pat[:60], short(sb), ex))
                continue
            if ex is None:
                out.append(('ns %d "%s"' % (sp, esc_subj(sb))) if sp else 'n "%s"' % esc_subj(sb))
            else:
                if sp: out.append('ms %d "%s" %d %d' % (sp, esc_subj(sb), ex[0], ex[1]))
                else: out.append('m "%s" %d %d' % (esc_subj(sb), ex[0], ex[1]))
                if cell['groups'] and c.get('groups'):
                    for gi in range(1, cell['p2'].ncap + 1):
                        gsp = c['groups'][gi] if gi < len(c['groups']) else None
                        if gsp is None: out.append('gp %d -1 -1' % gi)
                        else: out.append('gp %d %d %d' % (gi, gsp[0], gsp[1]))
            # tsv
            exs = fmt_span(ex)
            if ex is not None and cell['enc'] == 'utf8':
                exs += ' (chars %s)' % charspan(sb, ex[0], ex[1])
            today = ''
            if verdict != 'compiled':
                today = verdict
                holds = 'N'
            else:
                t = res.get((sp, subj), '?')
                if t.startswith('match '):
                    a, b = t.split()[1:3]
                    t2 = '[%s-%s)' % (a, b)
                elif t == 'nomatch': t2 = 'nomatch'
                else: t2 = t
                today = 'compiled: ' + t2
                holds = 'n/a-startpos' if t2.startswith('startpos') else ('Y' if t2 == fmt_span(ex) else 'N')
            tsv.append(dict(id='M%03d' % (ix + 1), promise=promise, kind='match', enc=cell['enc'] + ('/i' if cell['ci'] else ''),
                            pat=pat if len(pat) < 120 else pat[:100] + '...(len %d)' % len(pat), subj=('@%d ' % sp if sp else '') + short(sb), exp=exs,
                            oracle=c['oracle'] + (('; python-re ' + c['py']) if c.get('py') not in (None, 'n/a') else ''),
                            today=today, holds=holds))
        out.append('')
    open(os.path.join(HERE, 'vlb2_match.rxt'), 'w').write('\n'.join(out) + '\n')
    nmatch_blocks = len(MATCH); nmatch_cases = ncases

    # ---- rxt: refusals
    out = []
    out.append('# vlb2_refuse.rxt -- stage-2 lookbehind: what is REFUSED (perr blocks).')
    out.append('# D27 spec-first cells, lane vlbd27, from docs/design/vlb_d27_extract.md (rev 5.4 cut).')
    out.append('# `perr N` pins the promised pattern OFFSET (rxt_format.md 1.5 para 6). The refusal SHAPE is a `# tag shape=` note')
    out.append('# (wording is not pinned, D26) and the TSV (vlb2_oracle.tsv) states both; vlb2_gen.py re-checks them against a build')
    out.append('# (the "today" column). The offset is pcrec\'s own promise, whatever libpcre2 does; only a latent cell keeps a bare `perr`.')
    out.append('description stage-2 lookbehind references: refusal cells (D27, blinded author)')
    out.append('tag suite=vlb-stage2, author=d27-blinded')
    out.append('')
    for ix, cell in enumerate(REFUSE):
        pat = cell['pat']
        rc, msg = robs[ix]
        p2 = P2(pat, utf=cell['enc'] == 'utf8')
        # expected offset
        off = cell['off']
        lbm = LB_RE.search(pat)
        if off is None:
            if p2.code is None and cell['shape'] != 'refnum':
                off = p2.off
            elif cell['shape'] == 'refnum':
                off = p2.off if p2.code is None else None
            elif lbm:
                off = lbm.start()
        if p2.code is None and cell['off'] is not None and p2.off != cell['off'] and not cell['latent'] and cell['shape'] != 'refnum':
            findings.append('OFFSET MISMATCH extract @%d vs libpcre2 @%d (err %d) for %r' % (cell['off'], p2.off, p2.err, pat[:70]))
        cell['expoff'] = off
        cell['p2'] = p2
        # today
        m_ = re.search(r'pattern offset (\d+)', msg)
        obsoff = int(m_.group(1)) if m_ else None
        if rc == 0:
            today = 'ACCEPTED'; holds = 'N'
        else:
            keys = KEYS.get(cell['shape'], [])
            shape_ok = any(k in msg.lower() for k in [k.lower() for k in keys]) if keys else True
            off_ok = (off is None) or (obsoff == off)
            today = 'refused%s%s: %s' % ('' if shape_ok else ' [shape differs]', '' if off_ok else ' [offset differs: %s]' % obsoff, msg.replace('pcrec: ', '', 1)[:110])
            holds = 'Y' if (shape_ok and off_ok and not cell['latent']) else 'N'
            if cell['latent'] and rc != 0: holds = 'n/a-latent'
        cell['today'] = today
        pe_ascii = all(32 <= ord(ch) < 127 for ch in pat)
        out.append('# %s%s' % (cell['promise'], (' -- ' + cell['note']) if cell['note'] else ''))
        if p2.code is None:
            out.append('# libpcre2 10.46: err %d @%d (%s)' % (p2.err, p2.off, p2.msg))
        else:
            out.append('# libpcre2 10.46 ACCEPTS this pattern (lb %d); pcrec refuses by the promise' % p2.lb)
        out.append('# pcre2-only')
        out.append('pattern ' + pat if pe_ascii else 'pattern-esc "%s"' % esc_subj(pat))
        out.append('features all')
        if cell['enc'] == 'utf8': out.append('encoding utf8')
        pin = off is not None and not cell['latent']
        if pin and p2.code is None and p2.off != off:
            out.append('# both refuse, at different places: the pin is pcrec\'s own offset, @%d' % off)
        out.append('perr %d' % off if pin else 'perr')
        tg = ['shape=%s' % cell['shape']]
        if off is not None and not pin: tg.append('offset=%d' % off)
        if cell['latent']: tg.append('latent')
        out.append('tag ' + ', '.join(tg))
        out.append('oracle ' + ('pcre2/10.46' if p2.code is None else 'none libpcre2 accepts; refusal is pcrec-specific per extract'))
        out.append('')
        tsv.append(dict(id='R%03d' % (ix + 1), promise=cell['promise'], kind='perr', enc=cell['enc'], pat=pat if len(pat) < 120 else pat[:100] + '...(len %d)' % len(pat),
                        subj='-', exp='refuse shape=%s offset=%s' % (cell['shape'], off if off is not None else 'n/a') + (' (latent)' if cell['latent'] else ''),
                        oracle=('pcre2 err %d @%d' % (p2.err, p2.off)) if p2.code is None else 'extract (libpcre2 accepts)',
                        today=today, holds=holds))
    open(os.path.join(HERE, 'vlb2_refuse.rxt'), 'w').write('\n'.join(out) + '\n')

    # ---- count-groups rows (TSV only: the .rxt format has no such directive)
    for ix, (pat, exp) in enumerate(COUNTG):
        rc, msg = run_pcrec(['--features', 'all', '--count-groups', '--pattern', pat])
        msg = msg.strip()
        if exp.startswith('refuse:'):
            shape = exp.split(':')[1]
            ok = rc != 0 and any(k.lower() in msg.lower() for k in KEYS[shape])
            today = ('refused: ' if rc else 'accepted: ') + msg[:110]
        else:
            ok = rc == 0 and msg == exp
            today = ('rc=%d: ' % rc) + msg[:110]
        tsv.append(dict(id='G%03d' % (ix + 1), promise='P-countgroups', kind='count-groups', enc='byte', pat=pat, subj='-',
                        exp=('refuse shape=' + exp.split(':')[1]) if exp.startswith('refuse') else 'prints ' + exp,
                        oracle='extract cli.md 2.13', today=today, holds='Y' if ok else 'N'))

    with open(os.path.join(HERE, 'vlb2_oracle.tsv'), 'w') as f:
        cols = ['id', 'promise', 'kind', 'enc', 'pattern', 'subject', 'expected', 'oracle', 'today_observed', 'holds_today']
        f.write('# vlb2_oracle.tsv -- per case: pattern, subject, expected, oracle used, today\'s observed result (build: %s)\n' % BIN)
        f.write('# oracle: pcre2 = libpcre2 10.46 (system libpcre2-8 via ctypes); python-re agree/n-a = python3 re cross-check where it compiles;\n')
        f.write('#         hand = hand-derived (libpcre2 refuses the pattern, or answers differently by a stated divergence)\n')
        f.write('# spans are byte offsets [start-end); utf8 rows add the character span\n')
        f.write('\t'.join(cols) + '\n')
        for t in tsv:
            f.write('\t'.join(str(t[k]).replace('\t', ' ').replace('\n', ' ') for k in ['id', 'promise', 'kind', 'enc', 'pat', 'subj', 'exp', 'oracle', 'today', 'holds']) + '\n')
    # summary
    from collections import Counter
    print('match blocks %d, match cases %d, perr blocks %d, count-groups rows %d' % (nmatch_blocks, nmatch_cases, len(REFUSE), len(COUNTG)))
    cm = Counter(); co = Counter(); ch = Counter()
    for t in tsv:
        cm[t['promise']] += 1; co[t['oracle'].split(';')[0].split(' err')[0]] += 1; ch[(t['kind'], t['holds'])] += 1
    print('per promise:', dict(cm))
    print('oracle:', dict(co))
    print('holds today:', dict(ch))
    for fnd in findings: print('FINDING:', fnd)


if __name__ == '__main__':
    main()
