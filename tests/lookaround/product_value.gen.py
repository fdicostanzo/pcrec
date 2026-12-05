HEAD='''# tests/lookaround/product_value.rxt -- [CHECKERS] U2e-2 (c) THE ACCEPT VALUE
# (docs/design/checkers.md, "U2e-2: the emitter", item (c) and gate item 3a):
# the SECOND emitter commit's own file. Every block is a lookaround hosted as
# a checker PRODUCT whose accept ends the match `adist` bytes away from the
# position the scan accepts at: the accept cell carries `1 + adist`, the
# forward scan decodes its last accept once at the end of the scan loop, a
# reverse walk records the least `pos + adist` (the MIN rule), and the
# direct-threaded attempt engine records each view's own distance.
#
# Every cell here needs (c) and no LATER site ((b) RESOLVE, (d) EDGE): the
# lookahead blocks are forward-only or reverse walks with no pending checker
# at the floor; the lookbehind blocks are asked from start 0 only (a start
# above 0 needs (b)'s RESOLVE, and their find-all searches from later starts,
# so they carry no `mg`). Run two ways: by test-corpus like every file here (a
# default compile, the VM answers), and by tests/lookaround/run_product_emit.sh
# under `--harness=product --harness=product-emit --engine=dfa`, which reads
# each block's artifact for its row's REACH.
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe; `mg` counts by the same probe, one search at a time).
'''
F='lookaround'
Y = 'y' * 300
A = 'a' * 300
BLOCKS=[
 dict(c="THE DESIGN'S FORWARD WITNESS (E-1, E-10): the accept after `baz` is the\nmatch ending 3 bytes back; undecoded it answers `3 6`.",
      p='bar(?=baz)', f=F,
      s=['barbaz', 'barbax', 'xbarbaz', 'bazbarbaz', (1, 'xbarbaz'), (2, 'xbarbaz'), (1, 'barbaz')],
      mg=['barbazbarbaz', 'barbarbaz']),
 dict(c='A one-byte match before a two-byte lookahead (E-1: undecoded `2 3`).',
      p='z(?=ab)', f=F,
      s=['zab', 'za', 'zzab', 'abzab', (1, 'zzab'), (2, 'zzab')],
      mg=['zabzab', 'zzabzab']),
 dict(c='An EMPTY match ending before its lookahead, on a reverse-pass artifact\n(the forward decode moves the reverse walk\'s seed; also (a)\'s primed\nreverse column). Its find-all, `(0,0)(0,1)` on `ab`, is an empty match:\nrun_product_emit.sh\'s FINDALL rows carry it.',
      p='(?=ab)|a', f=F,
      s=['ab', 'abab', 'b', 'ba', 'xab', (1, 'abab'), (2, 'abab'), (3, 'abab'), (1, 'ab')]),
 dict(c='A distance above 255 (r167 C2): the forward accept cell is wider than a\nbyte (`short`); a byte cell answers `256 257`.',
      p='x(?=y{300})', f=F,
      s=['x' + Y, 'xx' + Y, 'x' + Y[1:], (1, 'xx' + Y)],
      mg=['x' + Y + 'x' + Y]),
 dict(c='THE ATTEMPT ENGINE (ENG_ATTEMPT): one state ends two matches at two\ndistances, `abcde` through its class view (adist 2) and `abcd` through its\nEND view (adist 0), so a record keyed on the state alone answers one wrong.',
      p='^(?:abcd\\b|ab(?=cd))', f=F + ',assertions',
      s=['abcde', 'abcd', 'abcd e', 'abc', 'abcdx']),
 dict(c='The attempt engine\'s plain record.',
      p='^a(?=bc)', f=F,
      s=['abc', 'ab', 'abcabc', 'xabc']),
 dict(c='THE FORWARD BY-CLASS WIDE TABLE (r168 B6): the accept depends on the next\nbyte\'s class and carries a distance there (the state with views\n`[1 0 0] [1 2 2]`, (j)\'s accept-uniform state).',
      p='abcd\\b|ab(?=cd)d*', f=F + ',assertions',
      s=['abcda', 'abcd', 'abcdd', 'xabcda', (1, 'xabcda')],
      mg=['abcdaabcd']),
 dict(c='THE LANDMARK VERIFY (r168 READY-5b): a landmark walk whose verify machine\nis a `dist` machine; the verify\'s own scan decodes its end.',
      p='[a-z]+@(?=x\\n)x$', f=F,
      s=['ab@x\n', 'ab@x', 'ab@xx\n', (1, 'ab@x\n')]),
 dict(c='THE REVERSE MIN RULE (3.9): the reverse walk meets two accepts, and the\nstart is the least `pos + adist`, not the last position recorded (a\nlast-wins record answers `3 3` on `zca`). From start 0 only.',
      p='(?<=c|zca)a*', f=F,
      s=['zca', 'zcaa', 'ca', 'cza', 'aca']),
 dict(c='A REVERSE distance above 255 (r168 B7): the reverse accept cell is wider\nthan a byte. From start 0 only.',
      p='(?<=a{300})c+', f=F,
      s=[A + 'c', A + 'cc', 'x' + A + 'c', A]),
]
