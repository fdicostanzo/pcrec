HEAD='''# tests/lookaround/k262_needed_proof.rxt -- K262: a search that would give up
# asks first whether the rest of the text lacks a byte or the run every match
# contains; if so the answer is no match. The scan in front of the VM erases a
# lookaround, so it can accept such a text, and the attempts then backtrack
# through the step budget.
#
# Every block carries `budget steps=10000`, so a question not asked is a give-up
# here in microseconds; the texts are short enough for libpcre2's default limits.
# A `gu` line is a give-up that must stand: the text holds all that is needed.
#
# Generated: python3 tests/lib/p2gen.py tests/lookaround/k262_needed_proof.gen.py
# EVERY EXPECTATION BUT THE `gu` LINES WAS PRODUCED BY libpcre2 10.46
# (tests/lib/p2gen.py over p2probe).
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
 b('`\\A`, and `\\G`, whose one start is the caller\'s.',
   '\\A(?=([a-z]+)+@)a(?=(@))', STARTS),
 b('', '\\G(?=([a-z]+)+@)a(?=(@))', STARTS),
 b('A negative lookahead erased.', '^(?!([a-z]+)+#)a(?=(@))', STARTS),
 b('CONTROL, no anchor: here a test in front of the scan answers already.', '(?=([a-z]+)+@)a(?=(@))', STARTS),
 b('The needed run is held by ONE branch of the scan only (both orders).',
   '^(?=([ab]+)+#)[ab]*(?:a|[ab](?<=(a)))@', every('a' * 17 + 'b@') + ['aaa@', 'aa@#']),
 b('', '^(?=([ab]+)+#)[ab]*(?:[ab](?<=(a))|a)@', every('a' * 17 + 'b@') + ['aaa@', 'aa@#']),
 b('The same with the stronger path first.',
   '^(?=([ab]+)+#)[ab]*(?:[ab](?<=(a))|[ab]*a)a@', every('a' * 15 + 'ba@') + ['aaa@', 'aa@#']),
 b('THE BACKWARD SCAN (`$`) reads `@` where the needed run is `@` and a newline.',
   '(?:a+)+(?=([ab]*a)+b)(@)$(?=(\\n))', every(A + '@') + ['aa@\n']),
 b('', '([a-z]+)+@$(?=(\\n))', every(A + '@') + [A + '@\n', (3, A + '@\n')]),
 b('A NEEDED RUN OVER 8 BYTES (review r377 F1): the whole run is asked for, not a\nwindow of it. Behind the backward scan, and behind one start.',
   '([a-z]+)+qxjzqxj@eeeee$(?=(\\n))', every(LR) + [LR + '\n']),
 b('', '^(?=([a-z]+)+%)[a-z]*zqxjzqxjeeeeeeee(?=(ee))', every('aazqxjzqxjeeeeeeee')),
 b('The issue\'s negative form with a long run.',
   '^(?!([a-z]+)+#)a[a-z]*qxjzqxj@eeeee(?=(@))', every(LR)),
 b('A scan that tries every start.',
   '(?=([a-z]+)+%)[a-z]*zqxjzqxjeeeeeeee(?=(ee))', every('aazqxjzqxjeeeeeeee')),
 b('', '([a-z]+)+qxjzqxj@eeeee(?=(\\n))', every(LR) + [LR + '\n', 'a' + LR + '\n']),
 b('CONTROL: an atomic group is erased too, and the scan still needs the `@`.',
   '^(?>([a-z]+)+)@', every(A) + ['ab@', A + '@']),
 b('CONTROL: an erased lookahead that says nothing of the needed run.',
   '^(?=([a-z]+)+@)a@', every(A) + ['a@', 'ab@']),
 dict(b('THE SAME UNDER utf8, the needed run ending in a two-byte character.',
   '^(?=([a-z]+)+é)a(?=(é))', every(A) + ['aé', 'xaé', 'aaé']), e='utf8'),
 dict(b('', '([a-z]+)+é$(?=(\\n))', every(A) + [A + 'é', A + 'é\n', (3, A + 'é\n')]), e='utf8'),
 b('A BYTE THE SCAN PROVES BESIDE ONE IT DOES NOT (review r379 A): the `s` or the\n`@` is missing.',
   'Z([a-z]+)+(?<=(s))(?=(\\n))', every('Z' + A + '\n') + ['Z' + A + 's\n', 'Zaas']),
 b('', 'Z([a-z]+)+[a-z](?<=(s))(?=(@))', every('Z' + A) + ['Zaas@', 'Zaasb@', 'Zaas']),
 b('THE SCAN IS ONE memchr (review r379 B): it accepts, the run is missing.',
   'Z([a-z]+)+\\s[A-Z]{3}(?=(\\d))', every('Z' + A + ' ABC') + ['Z' + A + ' ABC7', 'xZa ABC7 ']),
 b('', '"(\\w+)[a-z]{3}(?=([.!]))', ['"' + A, '"' + A + '.', '"aaa.', '"aaaa.', 'aaaa!"', '"a "bbbb!']),
 b('', 'Z(a|bc|de)+[a-z]{8}(?=([0-9]))', ['Z' + A, 'Z' + A + '7', 'Zabcdeabcdefg7', 'Zaaaaaaaa7', 'aaaaaaaaaaaaa7']),
 b('THE NEEDED RUN `Zx[a-z]` BEGINS BEFORE THE MATCH, in the lookbehind.',
   '(?<=Zx)([a-z]+)+@$(?=(\\n))', every('Zxa@\n') + ['aaZxbc@\n', 'Zx@\n', (2, 'Zxabc@\n'), (4, 'Zxabc@\n')] + every(A + '@\n')[:3]),
 b('', '(?<=Zx)@$(?=(\\n))', ['Zx@\n', (2, 'Zx@\n'), (3, 'Zx@\n'), 'aZx@', 'x@\n']),
 b('A RUN OF CLASSES ONLY, too dear to search for ahead of the scan.',
   '([a-z]+)+[0-9]{3}(?=(\\d))', every(A + '123') + [A + '1234', 'a12b1234']),
 b('THE QUESTION READS FROM THE ATTEMPT THAT GAVE UP, not from the text\'s or the\ncall\'s first byte: what is needed stands before it only.',
   '(?m)^(?=([a-z]+)+@)a(?=(@))', every('aa@\n' + A) + ['a@\n' + A]),
 b('', '\\G(?=([a-z]+)+@)a(?=(@))', every('a@' + A)[1:]),
 dict(b('EVERY NEEDED BYTE IS ASKED FOR, not the run alone: the `#` is missing from the\nattempt on, the run `@@@` is there.',
   '(?m)^([a-z]+)+#[0-9]+@@@', ['#\n' + A + '%1@@@', '#\n' + A + '#1@@@']), eng='vm'),
 dict(b('A GIVE-UP STANDS where the rest of the text holds all that is needed: the run\n`Zx[a-z]` begins in the lookbehind, before the attempt (libpcre2 with a raised\nlimit finds a match at 2).',
   '(?<=Zx)([a-z]+)+(?<=(b)aa)', ['Zxbaa', 'baa']), gu=[('steps', 'Zxbaa' + A)]),
 dict(b('A SECOND SHAPE of the same: a bounded repeat in the body and a needed byte\n(`z`) beside the run (libpcre2 with a raised limit matches the long text at 2).',
   '(?<=Qj)([a-z]{1,2})+(?<=(x)yz)', ['Qjxyz', 'jxyz']), gu=[('steps', 'Qjxyz' + 'a' * 24)]),
 dict(b('The needed byte is the `a`; the lookahead\'s `@` is not known to be needed\n([REQ-LOOKAHEAD-BYTE]).',
   '^(?=([a-z]+)+@)a', ['a@', 'b']), gu=[('steps', A)]),
]
# The refused shape of r379 A as a grid: a byte, a repeat, a class, an erased
# lookbehind. The opt-in sweep (k262_giveup_sweep.py) draws the same shape.
GRID = [(h, r, c, l) for h in 'Z"@' for r in ('(\\w+)', '[ab]+', '(a|bs|de)+', '\\w{2,}', '(?:[a-z]b?)+')
        for c in ('', '[a-z]', '[a-z]{3}') for l in 'sa']
BLOCKS += [b('r379 A, the grid of the refused shape.' if not i else '', '%s%s%s(?<=(%s))' % (h, r, c, l),
             [h + 'aabbaa', h + 'aabbas', h + 'bbabdes', 'aas' + h, h + 'bbbbbb', h + 'sbas ' + h + 'aaa'])
           for i, (h, r, c, l) in enumerate(GRID)]
