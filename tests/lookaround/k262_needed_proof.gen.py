HEAD='''# tests/lookaround/k262_needed_proof.rxt -- K262 (lane k262, 2026-12-25): the
# needed-byte test is dropped behind a DFA scan only where that scan itself
# refuses a text without the needed bytes. The scan in front of the VM erases a
# lookaround, so it can accept such a text; the attempts then backtrack through
# the step budget, and the search gave up where the answer is no match.
#
# Every block carries `budget steps=10000`, so a dropped test is a give-up here
# in microseconds; the texts are short enough for libpcre2's default limits.
# A pattern whose needed byte the text HOLDS (`^(?=([a-z]+)+@)a`: the needed
# byte is `a`) still gives up and is not here.
#
# Generated: python3 tests/lib/p2gen.py tests/lookaround/k262_needed_proof.gen.py
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe).
'''
F = 'all'
A = 'a' * 18
LR = 'a' * 13 + 'qxjzqxj@eeeee'
def every(s): return [(i, s) for i in range(len(s) + 1)]
def b(c, p, s): return dict(c=c, p=p, f=F, bg=10000, po=1, s=s)
STARTS = every(A) + ['a@', 'xa@', (1, 'xa@'), (1, 'aa@'), 'a@' + A, '']
BLOCKS = [
 b('THE WITNESS: the needed run `a@` reaches into the second lookahead; both\nlookaheads are erased from the scan. Every start.',
   '^(?=([a-z]+)+@)a(?=(@))', STARTS),
 b('`\\A`, and `\\G`, whose one start is the caller\'s: the test must not move it.',
   '\\A(?=([a-z]+)+@)a(?=(@))', STARTS),
 b('', '\\G(?=([a-z]+)+@)a(?=(@))', STARTS),
 b('A negative lookahead erased.', '^(?!([a-z]+)+#)a(?=(@))', STARTS),
 b('CONTROL, no anchor: the test was always there.', '(?=([a-z]+)+@)a(?=(@))', STARTS),
 b('The needed run is held by ONE branch of the scan only (both orders): the proof\nkeeps what the two paths share.',
   '^(?=([ab]+)+#)[ab]*(?:a|[ab](?<=(a)))@', every('a' * 17 + 'b@') + ['aaa@', 'aa@#']),
 b('', '^(?=([ab]+)+#)[ab]*(?:[ab](?<=(a))|a)@', every('a' * 17 + 'b@') + ['aaa@', 'aa@#']),
 b('The same with the stronger path first: only here does a proof that keeps the\nfirst path claim too much (review r377 F2).',
   '^(?=([ab]+)+#)[ab]*(?:[ab](?<=(a))|[ab]*a)a@', every('a' * 15 + 'ba@') + ['aaa@', 'aa@#']),
 b('THE BACKWARD SCAN (`$`): it asks for no test of its own, and reads `@` where\nthe needed run is `@` and a newline.',
   '(?:a+)+(?=([ab]*a)+b)(@)$(?=(\\n))', every(A + '@') + ['aa@\n']),
 b('', '([a-z]+)+@$(?=(\\n))', every(A + '@') + [A + '@\n', (3, A + '@\n')]),
 b('A NEEDED RUN OVER 8 BYTES (review r377 F1): the whole run is tested, not the\nwindow the scan proves already. Behind the backward scan, and behind one start.',
   '([a-z]+)+qxjzqxj@eeeee$(?=(\\n))', every(LR) + [LR + '\n']),
 b('', '^(?=([a-z]+)+%)[a-z]*zqxjzqxjeeeeeeee(?=(ee))', every('aazqxjzqxjeeeeeeee')),
 b('The issue\'s negative form with a long run.',
   '^(?!([a-z]+)+#)a[a-z]*qxjzqxj@eeeee(?=(@))', every(LR)),
 b('THE TEST IN FRONT of a scan that tries every start: it too tests the whole run.',
   '(?=([a-z]+)+%)[a-z]*zqxjzqxjeeeeeeee(?=(ee))', every('aazqxjzqxjeeeeeeee')),
 b('', '([a-z]+)+qxjzqxj@eeeee(?=(\\n))', every(LR) + [LR + '\n', 'a' + LR + '\n']),
 b('CONTROL: an atomic group is erased too, and the scan still needs the `@`.',
   '^(?>([a-z]+)+)@', every(A) + ['ab@', A + '@']),
 b('CONTROL: an erased lookahead that says nothing of the needed run.',
   '^(?=([a-z]+)+@)a@', every(A) + ['a@', 'ab@']),
 dict(b('THE SAME UNDER utf8, the needed run ending in a two-byte character.',
   '^(?=([a-z]+)+é)a(?=(é))', every(A) + ['aé', 'xaé', 'aaé']), e='utf8'),
 dict(b('', '([a-z]+)+é$(?=(\\n))', every(A) + [A + 'é', A + 'é\n', (3, A + 'é\n')]), e='utf8'),
 b('A BYTE THE SCAN PROVES BESIDE ONE IT DOES NOT (review r379 A): these ended in an\ninternal error, or gave up where the `s` or the `@` is missing.',
   'Z([a-z]+)+(?<=(s))(?=(\\n))', every('Z' + A + '\n') + ['Z' + A + 's\n', 'Zaas']),
 b('', 'Z([a-z]+)+[a-z](?<=(s))(?=(@))', every('Z' + A) + ['Zaas@', 'Zaasb@', 'Zaas']),
 b('THE TEST STANDS BEHIND A SCAN THAT IS ONE memchr (review r379 B), and is still\nasked: the scan accepts, the run is missing.',
   'Z([a-z]+)+\\s[A-Z]{3}(?=(\\d))', every('Z' + A + ' ABC') + ['Z' + A + ' ABC7', 'xZa ABC7 ']),
 b('', '"(\\w+)[a-z]{3}(?=([.!]))', ['"' + A, '"' + A + '.', '"aaa.', '"aaaa.', 'aaaa!"', '"a "bbbb!']),
 b('', 'Z(a|bc|de)+[a-z]{8}(?=([0-9]))', ['Z' + A, 'Z' + A + '7', 'Zabcdeabcdefg7', 'Zaaaaaaaa7', 'aaaaaaaaaaaaa7']),
 b('THE TEST BEHIND THE SCAN reads from the first start the scan leaves; the needed\nrun `Zx[a-z]` begins before it, in the lookbehind.',
   '(?<=Zx)([a-z]+)+@$(?=(\\n))', every('Zxa@\n') + ['aaZxbc@\n', 'Zx@\n', (2, 'Zxabc@\n'), (4, 'Zxabc@\n')] + every(A + '@\n')[:3]),
 b('', '(?<=Zx)@$(?=(\\n))', ['Zx@\n', (2, 'Zx@\n'), (3, 'Zx@\n'), 'aZx@', 'x@\n']),
 b('A RUN OF CLASSES ONLY, too dear to search for ahead of the scan: tested behind it.',
   '([a-z]+)+[0-9]{3}(?=(\\d))', every(A + '123') + [A + '1234', 'a12b1234']),
]
# The refused shape of r379 A as a grid: a byte, a repeat, a class, an erased
# lookbehind. The opt-in sweep (k262_giveup_sweep.py) draws the same shape.
GRID = [(h, r, c, l) for h in 'Z"@' for r in ('(\\w+)', '[ab]+', '(a|bs|de)+', '\\w{2,}', '(?:[a-z]b?)+')
        for c in ('', '[a-z]', '[a-z]{3}') for l in 'sa']
BLOCKS += [b('r379 A, the grid of the refused shape.' if not i else '', '%s%s%s(?<=(%s))' % (h, r, c, l),
             [h + 'aabbaa', h + 'aabbas', h + 'bbabdes', 'aas' + h, h + 'bbbbbb', h + 'sbas ' + h + 'aaa'])
           for i, (h, r, c, l) in enumerate(GRID)]
