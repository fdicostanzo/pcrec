"""Spec of small_shapes.rxt: python3 -I tests/lib/p2gen.py tests/shown/small_shapes.gen.py > tests/shown/small_shapes.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = ("# Short patterns shown to the owner on 2026-12-27 and held by no other file (tests/shown/CLAUDE.md).\n"
        "# Generated from the .gen.py beside this file; every expectation is libpcre2 10.46's.\n")


def orc(why, verb):
    return {'why': why, 'pre': verb}


U31 = orc('U31: libpcre2 default start optimization; expectations are (*NO_START_OPT)', '(*NO_START_OPT)')
U30 = orc('U30: libpcre2 default auto-possessification; expectations are (*NO_AUTO_POSSESS)', '(*NO_AUTO_POSSESS)')
# U1: a `{0}` item holding `^` or a leading `.*` anchors libpcre2's whole pattern. No option helps for `^`, so libpcre2
# is asked the same pattern with the never-entered inside replaced; `(^){0}b` it answers rightly by itself.
def u1(ask):
    return {'why': 'U1: libpcre2 anchors on a {0} item; expectations are those of ' + ask, 'ask': ask}


U1_DOT = orc('U1: libpcre2 anchors on a {0} item; expectations are (*NO_DOTSTAR_ANCHOR)', '(*NO_DOTSTAR_ANCHOR)')
FAR = 'a' * 2000
# `po`: python re's \w and \W differ from PCRE2's on the multi-byte characters shown_spec puts beside a fragment,
# and it refuses a reference to the group it stands in.
PO = {'po': 1}
# a tuple in `more` is (start offset, text)
ROWS = [
    (r'^\w+', 'ab1_', ' ab', dict(PO, pre='', more=['a', '\nab', (1, 'ab')])),
    (r'(?:^|,)foo', ',foo', ';foo', {'more': ['foo', 'xfoo', 'x,fo', (1, 'foo'), (1, ',foo')]}),
    (r'(?:^|\W)foo', ' foo', 'xfoo', dict(PO, more=['foo', ';foo', '_foo', (1, 'foo'), (1, ' foo')])),
    (r'(?:b+|(?m:^))((?i:k)*+)\1', 'bbkk', 'xk',
     {'more': ['kk', 'kK', 'bkK', 'bk', 'x\nkk', 'kkkk', (1, 'kk'), (1, 'bbkk'),
              (1, 'xbbk')]}),  # xbbk from 1: K265's wrong answer, in both encodings (r407 F1)
    (r'1*(?:a)?+1', '11a1', 'a', {'orc': U30, 'po': 1, 'more': ['1', '11', '1a1', '111', 'a1', '1a', (1, '11')]}),
    (r'1*', '111', 'a', {'more': ['a11', '1a1', (1, '111')]}),
    (r'((?:a|\1*)b)', 'ab', 'a', {'orc': U31, 'po': 1, 'more': ['b', 'bb', 'aab', 'ba', (1, 'ab')]}),
    (r'(a|\1?)x', 'ax', 'a', {'orc': U31, 'po': 1, 'more': ['x', 'aax', 'xx', 'xa', (1, 'ax')]}),
    (r'(|^){0}b', 'b', 'a', {'orc': u1('(|x){0}b'), 'more': ['ab', 'bb', (1, 'bb')]}),
    (r'(^){0}b', 'b', 'a', {'more': ['ab', 'bb', (1, 'bb')]}),
    (r'(?:a|^){0}b', 'b', 'a', {'orc': u1('b'), 'more': ['ab', 'bb', (1, 'ab')]}),
    (r'(|.*?k){0}b', 'b', 'k', {'orc': U1_DOT, 'more': ['kb', 'ab', 'bkb', (1, 'bkb')]}),
    (r'(?:(|.*?k){0})b', 'b', 'k', {'orc': U1_DOT, 'more': ['abab', 'kb', 'ab', (1, 'bkb')]}),
    (r'<(\w*)>.*</\1>', '<em>hi</em>', '<em>hi</b>',
     dict(PO, more=['<></>', '<a></a>', '<a><b></a>', '<a></a></a>', '<ab></a>', '<a></ab>', '<a>\n</a>'])),
    (r'(?<=ab)c|^d', 'abc', 'ac', {'more': ['d', 'xd', 'c', 'x\nd', 'dabc', (2, 'abc'), (1, 'dd'), (1, 'abd')]}),
    (r'(?<!ab)c|^d', 'xc', 'abc', {'more': ['c', 'd', 'xd', 'x\nd', 'abcxc', (2, 'abc'), (1, 'dd'), (1, 'xc')]}),
    (r'(?<=ab)c|\Ad', 'abc', 'ac', {'more': ['d', 'xd', 'c', 'x\nd', 'dabc', (2, 'abc'), (1, 'dd'), (1, 'abd')]}),
    (r'(?=ab)(?<=ab)a|^d', 'abab', 'ab',
     {'more': ['d', 'xd', 'ababab', 'aba', 'x\nd', (2, 'abab'), (3, 'abab'), (1, 'dd')]}),
    # `key=ad` is the text a short form of it was shown on
    (r'(?<=key=)[a-z]+[^#]*d[^#]*;(?:$|^)', 'key=abd;', 'key=abd;x',
     {'post': '', 'more': ['key=ad', 'key=ad;', 'key=d;', 'key=ab;', 'key=a#d;', 'kex=ad;', 'key=ad;\n',
                           'key=add;d;', 'key=' + FAR + 'd;', 'key=' + FAR, (4, 'key=ad;'), (5, 'key=ad;')]}),
    # the needed byte met at once, far off, and missing
    (r't[a-z]+\d', 'ta1', 'ta',
     {'more': ['ta1' + 'x' * 2000, 't' + FAR + '1', 't' + FAR, 't1', 'ta' + ' ' * 2000 + '1'],
      'mg': ['t' + FAR + '1 ta1']}),
    (r'q[^;]*;', 'qa;', 'qa',
     {'more': ['q;', 'q;' + 'x' * 2000, 'q' + FAR + ';', 'q' + FAR, ';q', 'q' * 2000], 'mg': ['q' + FAR + '; q;']}),
    (r'a+', 'aaa', 'b',
     {'more': ['a', 'a' + 'x' * 2000, 'x' * 2000 + 'a', 'x' * 2000, FAR], 'mg': ['a' + 'x' * 2000 + 'a']}),
    (r'.*=\d', 'k=5', 'k=x', {'more': ['=1', 'a=1=2', 'a=1=x', '=', '5=', 'x\nk=5', '=a' * 1000 + '=1', '=a' * 1000]}),
    (r'foo(bar)+', 'foobarbar', 'fooba',
     {'more': ['foobar', 'foo', 'foofoobar', 'foobarba', 'fobar', (1, 'foobar')]}),
]
BLOCKS = blocks(ROWS, 'all')
for b in BLOCKS:
    # 1* matches empty at every place without a 1: p2gen counts no empty match under utf8.
    if b['p'] == r'1*' and b['e'] == 'utf8':
        b['mg'] = []
    if b['p'] == r'(?:b+|(?m:^))((?i:k)*+)\1' and b['e'] == 'utf8':
        b['mg'] = []
BLOCKS += [dict(c='no such group: libpcre2 refuses it (error 115) and so does pcrec, which names offset 0 (no offset asked)' if e is None else '',
                p='\\1', f='all', s='perr', e=e) for e in (None, 'utf8')]
