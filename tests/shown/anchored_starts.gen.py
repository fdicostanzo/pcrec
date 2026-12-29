"""Spec of anchored_starts.rxt: python3 -I tests/lib/p2gen.py tests/shown/anchored_starts.gen.py > tests/shown/anchored_starts.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = ("# Start anchors on some branches, look-arounds, never-matching branches and possessive ends.\n"
        "# Patterns shown to the owner (tests/shown/CLAUDE.md). Generated from the .gen.py beside this file;\n"
        "# every expectation is libpcre2 10.46's.\n")
A30 = 'a' * 30
ROWS = [
    (r'(?>abc)d', 'abcd', 'abc abd', {'more': ['ababcd', 'abcabcd', (1, 'abcd abcd'), (4, 'abcd'), A30]}),
    # byte only: it matches the empty string at the end of every text (p2gen.py counts no empty match under utf8)
    (r'^a|(?:b|c)*+$', 'bcbc', 'bcbcx', {'pre': '-', 'post': '', 'enc': (None,),
     'more': ['a-bc', 'x a', 'abcx', (1, 'a'), (1, 'abc'), (2, 'ab'), A30]}),
    (r'((?<=\W)x)', 'x', 'ax', {'more': ['x', ' x', 'xx x', (1, ' x'), (1, 'ax x'), 'éx €x', A30 + 'x']}),
    (r'(?:^|x)[a-z]*;', 'xab;', 'xab', {'pre': '-', 'more': ['ab;', ';', 'a1;', (1, 'ab;'), (1, 'xab;'), A30, A30 + ';']}),
    (r'(?:^|,)[a-c]+\d', ',abc1', ',abd1', {'pre': '-', 'more': ['ab1', 'xab1', ',1', (1, 'ab1'), (1, 'ab1,c2'), A30, A30 + '1']}),
    (r'\G(?!(b+)+#)a(?=(@))', 'a@', 'a#', {'pre': '', 'sep': '', 'more': [' a@', 'ba@', (1, ' a@'), (1, 'a@a@'), (2, 'a@a@'), 'b' * 30, 'b' * 30 + '#', A30, A30 + '@']}),
    (r'^a|(?!)b', 'a', 'b', {'pre': '', 'more': ['ab', 'ba', (1, 'aa'), (1, 'ab'), A30]}),
    (r'(?!)a', 'b', 'a', {'more': ['aaa', (1, 'aa'), A30]}),
    (r'x(\w+)@[a-z]+[a-z]{3}(?=([.!]))', 'xuser@example.', 'xuser@abc.', {'more': [
        'x@abcd!', 'xu@abcd', 'xu@abcd!', (4, 'xu@abcd! xv@wxyz.'), 'x' + A30, 'x' + A30 + '@' + A30, 'x' + A30 + '@' + A30 + '!']}),
    (r'^([a-z]+\s)+(?=(\d\d))', 'ab cd 12', 'ab cd 1', {'pre': '', 'more': ['ab 12', ' ab 12', 'ab12', (1, 'ab 12'), A30, A30 + ' ' + A30, A30 + ' 12']}),
    (r'(?:^a)?^b', 'ab', 'a b', {'pre': '', 'more': ['b', 'xb', 'xab', 'aab', (1, 'ab'), (1, 'b'), A30]}),
    (r'(a|b|c)+d', 'abcd', 'abc', {'more': ['d', 'ad bd', 'abxcd', (1, 'abcd'), (4, 'abcd'), A30, A30 + 'd']}),
    (r'(?:(b|c)|^\b)*ba{1,3}.*+$', 'bcbaaa', 'bcbx', {'pre': '-', 'post': '', 'more': [
        ',a', 'ba', 'cbaz', 'ba\n', 'ba\nx', (1, 'ba'), (1, 'xcba'), 'b' * 30, ',a' * 30]}),
    (r'(?:^|\s)#(\w+)$', ' #tag', ' #tag!', {'pre': '-', 'post': '', 'more': [
        '#t', 'x#t', '#', '#t\n', '#a #b', (1, '#t'), (1, ' #t'), A30, '#' + A30, 'a' * 3000]}),
    (r'(?s)(?:^|\n)BEGIN(.*)$', 'BEGIN one\ntwo', 'xBEGIN', {'pre': '-\n', 'post': '', 'more': [
        'BEGIN', 'BEGIN\n', 'BEGI', ' BEGIN', (1, 'BEGIN'), (1, '\nBEGIN x'), A30]}),
    (r'(?:^|,).*?\d\b', ',ab1', ',ab1c', {'pre': '-', 'more': ['1', 'a1 b', 'x,9', 'a1b,c2', (1, 'a1,b2'), (1, 'a1'), A30, A30 + '1']}),
    (r'(?:^|\b)"[^é]*=', 'a"k=', '"k', {'more': ['"=', ' "k=', '"é="=', 'é"k=', (1, '"a="b='), (1, 'a"='), '"' + A30, '"' + A30 + '=']}),
    (r'([a-z]+@{3})$', 'ab@@@', 'ab@@', {'pre': '-', 'post': '', 'more': [
        'a@@@', '@@@', 'a@@@@', 'a@@@\n', 'a@@@ b@@@', (1, 'ab@@@'), (3, 'ab@@@'), A30, A30 + '@@@']}),
    (r'[A-Za-z0-9]', 'Z', '_-!', {'more': ['a', '0', '@[`{/:', 'é€', (1, 'ab'), (2, 'ab'), ' ' * 30 + '9']}),
    (r'x(ab)c{2,5}y', 'xabccy', 'xabcy', {'more': ['xabcccccy', 'xabccccccy', 'xabccccc', (1, 'xabccy'), (4, 'xabccy xabcccy'), 'xab' + 'c' * 30 + 'y', A30]}),
    # 2026-12-27
    (r'(?:^,)ab$', ',ab', 'xab', {'pre': '', 'post': '', 'more': [' ,ab', ',ab\n', ',abc', (1, ',ab'), (1, 'x,ab')]}),
    (r'^abc|x+$', 'abc', 'abd', {'pre': '', 'more': ['zz xx', 'xx a', 'xabc', (1, 'abc'), (1, 'xxx'), (1, 'abcx')]}),
    (r'(?:^|,)a', ',a', 'xa', {'pre': '-', 'more': ['a', ' a', (1, 'a'), (1, 'a,a'), (2, 'a,a')]}),
    (r'(?!)', 'a', 'b', {'c': 'never matches: every expectation is n', 'more': [(1, 'ab')]}),
    (r'(\A|\s)@(\w+)\z', '@ab', 'a@ab', {'post': '', 'more': ['@ab', '@ab ', '@ab\n', (1, ' @ab'), (1, '@ab'), (2, ' @a @b')]}),
    (r'^#x|\n(?m:^)#\w+$', '\n#ab', '\n #ab', {'pre': '-', 'post': '', 'more': [
        '#x', 'a#x', '-\n#a b', '\n#ab\n', (1, '#x'), (1, '\n#ab'), (2, '\n#a\n#b')]}),
    # searched in one pass, forward and back (tuning.md §2.64), and the starts that keep the older scan
    (r'(?:^|\W)foo', ' foo', ' fo', {'more': ['foo foo', 'xfoo', 'foofoo ,foo']}),
    (r'(?:^|,)foo', ',foo', ', foo', {'more': ['foo,foo', 'xfoo', ',fo' * 200 + ',foo']}),
    (r'^\w+', 'ab1', ' ab', {'pre': '', 'po': 1, 'more': ['ab cd', '\nab']}),
    (r'(?<=ab)c|^d', 'abc', 'acd', {'more': ['d', 'dabc', 'abd', (1, 'dabc')]}),
    (r'(?<=ab)c|\Ad', 'abc', 'acd', {'more': ['d', 'dabc', 'abd', (1, 'dabc'), (1, 'dd')]}),
    (r'(?<!ab)c|^d', 'ac', 'abc', {'pre': '-', 'more': ['d', 'c', 'dc', 'abd', 'abcc', (1, 'dc'), (2, 'abc'), (1, 'dd')]}),
    (r'(?=ab)(?<=ab)a|^d', 'd', 'ab', {'pre': '', 'po': 1, 'more': ['abab', 'dab', 'xd', (1, 'dd'), (2, 'abab')]}),
    (r'^#a|\s#b', ' #b', ' #a', {'po': 1, 'more': ['#a', '#a #b', 'x#b', '\n#a\n#b']}),
    (r'(?:^|,)[^,\n]*', ',ab', 'ab', {'more': ['ab,cd,,e', ',', '\n,a', (1, 'ab,cd')]}),
    (r'(?<=key=)[a-z]+[^#]*d[^#]*;(?:$|^)', 'key=ad;', 'key=ad;x',
     {'post': '', 'more': ['key=ab ;' * 100, 'key=ab ' * 100 + 'd;', 'key=ab ' * 100 + 'd#']}),
    (r'(?:^|\Gz|(?<=y))[a-z]+[^#]*\d', 'yab1', 'yab#1', {'po': 1, 'more': ['ab1', 'zab1', (1, 'xzab1'), 'ay' * 100 + '#1']}),
    (r'(?m)^a[^q]*q$', '\nabq', '\nabqx', {'post': '', 'more': ['aq', 'ab\n' * 100 + 'q', 'ab\n' * 100 + 'q#', 'x\naq\naq']}),
    (r'(?m)^abc', '\nabc', ' abc', {'more': ['abc', 'abc\nabc', '\nab\nabc']}),
]
BLOCKS = blocks(ROWS, 'all')
for b in BLOCKS:
    # an empty field is an empty match: p2gen counts none under utf8
    if b['p'] == r'(?:^|,)[^,\n]*' and b['e'] == 'utf8':
        b['mg'] = []
