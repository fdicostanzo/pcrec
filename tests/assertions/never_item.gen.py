HEAD='''# tests/assertions/never_item.rxt -- K263 (lane k263, 2026-12-25): a
# possessive or atomic item whose body holds a floor anchor after a byte
# (`c\\G`), or a floor anchor in every branch, so that past the search start
# it can never match. Every pattern here was REFUSED with an internal error:
# the split compound's part `q` (the pattern with its floor anchors killed)
# kept the cut the whole pattern had lost, and a cut needs the VM.
#
# The five spellings K263 names, then one pattern per (context, cut) shape of
# tests/compound/check_cut_parts.py's population that the compiler before the
# fix refused (491 patterns, each in both encodings; `--list-refused`).
#
# Generated: python3 tests/lib/p2gen.py tests/assertions/never_item.gen.py
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe). Every block carries `# pcre2-only` (python has no `\\G` and no
# start position for `^`); tests/assertions/verify_pcre2.py re-verifies them.
'''
S = ['', 'a', 'c', 'ca', 'ac', 'aab', 'xacd', (1, 'ca'), (1, 'aab'), (2, 'abca')]
NAMED = ['(?:c\\G)?+', '(?:c^)?+', '(?:c\\G)*+', 'a(?:c^)?+', '(?>(?:c\\G)?)']
SWEPT = [
 ('byte', '(?:c\\G)?+'),
 ('utf8', '(?:c\\A)*+'),
 ('byte', '(?:\\Gc){0,2}+'),
 ('utf8', '(?:c^|\\Gb)++'),
 ('byte', '(?>(?:c^)?)'),
 ('utf8', '(?>(?:c^d)*)'),
 ('byte', '(c^|\\Gb)?+'),
 ('utf8', '(?>(\\xe9^)?)'),
 ('byte', 'a(?:c\\A)?+'),
 ('utf8', 'a(?:^c)*+'),
 ('byte', 'a(?:^a|^b){0,2}+'),
 ('utf8', 'a(?>(?:c\\G)?)'),
 ('byte', 'a(?>(?:c^d)*)'),
 ('utf8', 'a(\\Gc)?+'),
 ('byte', 'a(?>(\\xe9^)?)'),
 ('utf8', '(?:c\\A)?+a'),
 ('byte', '(?:c\\G)*+a'),
 ('utf8', '(?:c\\A){0,2}+a'),
 ('byte', '(?>(?:c\\G)?)a'),
 ('utf8', '(?>(?:c\\A)*)a'),
 ('byte', '(c\\G)?+a'),
 ('utf8', '(?>(c\\A)?)a'),
 ('byte', '^a|(?:c^)?+'),
 ('utf8', '^a|(?:c^d)*+'),
 ('byte', '^a|(?:c^|\\Gb){0,2}+'),
 ('utf8', '^a|(?>(?:\\xe9^)?)'),
 ('byte', '^a|(?>(?:c\\A)*)'),
 ('utf8', '^a|(^c)?+'),
 ('byte', '^a|(?>(^a|^b)?)'),
 ('utf8', '(?:c\\G)?+|a$'),
 ('byte', '(?:c^d)*+|a$'),
 ('utf8', '(?:\\Gc){0,2}+|a$'),
 ('byte', '(?>(?:\\xe9^)?)|a$'),
 ('utf8', '(?>(?:c^)*)|a$'),
 ('byte', '(^c)?+|a$'),
 ('utf8', '(?>(c^|\\Gb)?)|a$'),
 ('byte', '((?:c\\G)?+)a'),
 ('utf8', '((?:c\\A)*+)a'),
 ('byte', '((?:c\\G){0,2}+)a'),
 ('utf8', '((?>(?:c\\A)?))a'),
 ('byte', '((?>(?:c\\G)*))a'),
 ('utf8', '((c\\A)?+)a'),
 ('byte', '((?>(c\\G)?))a'),
 ('utf8', '(?:a(?:c\\A)?+)+'),
 ('byte', '(?:a(?:c\\G)*+)+'),
 ('utf8', '(?:a(?:c\\A){0,2}+)+'),
 ('byte', '(?:a(?>(?:c\\G)?))+'),
 ('utf8', '(?:a(?>(?:c\\A)*))+'),
 ('byte', '(?:a(c\\G)?+)+'),
 ('utf8', '(?:a(?>(c\\A)?))+'),
 ('byte', '(?<=a)(?:c\\G)?+b'),
 ('utf8', '(?<=a)(?:c\\A)*+b'),
 ('byte', '(?<=a)(?:c\\G){0,2}+b'),
 ('utf8', '(?<=a)(?>(?:c\\A)?)b'),
 ('byte', '(?<=a)(?>(?:c\\G)*)b'),
 ('utf8', '(?<=a)(c\\A)?+b'),
 ('byte', '(?<=a)(?>(c\\G)?)b'),
 ('utf8', '(?:a(?:c\\A)?+|b)*$'),
 ('byte', '(?:a(?:c\\G)*+|b)*$'),
 ('utf8', '(?:a(?:c\\A){0,2}+|b)*$'),
 ('byte', '(?:a(?>(?:c\\G)?)|b)*$'),
 ('utf8', '(?:a(?>(?:c\\A)*)|b)*$'),
 ('byte', '(?:a(c\\G)?+|b)*$'),
 ('utf8', '(?:a(?>(c\\A)?)|b)*$'),
 ('byte', 'a*(?:^a|^b)?+$'),
 ('utf8', 'a*(?:c\\G)*+$'),
 ('byte', 'a*(?:c^d){0,2}+$'),
 ('utf8', 'a*(?>(?:\\Gc)?)$'),
 ('byte', 'a*(?>(?:\\xe9^)*)$'),
 ('utf8', 'a*(c^)?+$'),
 ('byte', 'a*(?>(^c)?)$'),
]
ROWS = [('byte', p) for p in NAMED] + [r for r in SWEPT if r[1] not in NAMED]
BLOCKS = [dict(c='The five spellings K263 names.' if i == 0 else
               'One per refused shape.' if i == len(NAMED) else '',
               p=p, f='all', po=1, s=S, **({'e': 'utf8'} if e == 'utf8' else {}))
          for i, (e, p) in enumerate(ROWS)]
