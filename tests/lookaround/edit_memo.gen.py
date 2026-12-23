HEAD='''# tests/lookaround/edit_memo.rxt -- [CHECKERS] r305 B7F-2: eight or more
# lookaheads pending at once on one thread. Only from there does the DFA build
# remember what a list of pending lookaheads becomes on a byte (`pay_edit`,
# src/ir/dfa.c, PAY_EDIT_MIN); no other .rxt pattern has more than three. A
# remembered step taken for another byte's gives a wrong answer here
# (sabotage S5073).
#
# Generated: python3 tests/lib/p2gen.py tests/lookaround/edit_memo.gen.py
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe).
'''
NOT3 = ''.join('(?!%s)' % w for w in 'aab aac abb abc bbb bcc cab cbb ccc acb'.split())
S3 = ['acc', 'a', 'ab', 'cc', 'aab', 'abb', 'acb', 'baa', 'bab', 'bca', 'cba', 'cca', 'aca', 'aaa',
      'accb', 'acca', 'bacc', 'baab', 'cacac', 'bcaca', 'cbacc', 'xacc', 'accacc', 'bbabba', '', (1, 'bacc')]
AGE = ''.join('(?!%s)' % w for w in 'aab abab bbab babb bbbb aaaa baab bba abba aabb'.split())
S4 = ['a', 'b', 'ab', 'ba', 'aa', 'bb', 'aab', 'aba', 'abb', 'baa', 'bab', 'bbb', 'aaaa', 'abab', 'abba',
      'baab', 'babb', 'bbbb', 'aaba', 'ababa', 'abbab', 'babab', 'aabbab', 'bbaaab', 'xab', '', (1, 'abab')]
BLOCKS = [
 dict(c='Ten lookaheads before each byte, all of one length.',
      p='(?:' + NOT3 + '[abc])+', f='lookaround', s=S3),
 dict(c='The same with `\\xE1` for `c`: a byte above 127.',
      p='(?:' + NOT3.replace('c', '\\xE1') + '[ab\\xE1])+', f='lookaround',
      s=[t.replace('c', '\xe1').encode('latin-1') if isinstance(t, str) else (t[0], t[1].replace('c', '\xe1').encode('latin-1')) for t in S3]),
 dict(c='Ten after each byte, of lengths 3 and 4: the match may end while they are\npending, so its accept is tentative and ages.',
      p='(?:[ab]' + AGE + ')+', f='lookaround', s=S4),
]
