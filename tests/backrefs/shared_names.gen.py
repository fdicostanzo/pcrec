HEAD = r"""# tests/backrefs/shared_names.rxt -- two or more references to a name that
# several groups share, and the answer checked (review r308 F3, lane slowfix).
#
# All references to one name hold ONE list of groups, and the pass that makes a
# repeat possessive keeps what that list adds up to (`Fq.list`,
# src/opt/possessify.c). Two wrong versions of that memo gave wrong answers
# without a message and passed every other test: the kept sum used without the
# reference's own caseless fold (S5138), and a sum kept half way, at a group
# that refers to its own name, read as the whole (S5143). Every pattern either
# version got wrong in the search is a block here; `shared_names_search.py`
# beside this file is that search. The composed case, where the list is also
# re-based, is `duprefs` in tests/definitions.
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe). Regenerate: python3 tests/lib/p2gen.py tests/backrefs/shared_names.gen.py
"""
F = 'backrefs,modifiers,named-groups'
BLOCKS = [
 dict(c='The witness: `a+` may not be possessive before `(?i:\\k<n>)`, which can start with `a`.', p='(?J)(?<n>A)(?<n>Ab)?a+(?i:\\k<n>)[aB]+(?i:\\k<n>)', f=F, po=1,
      s=['Aaaaa', 'Aaaa', 'AaaaBa', 'Aaa', 'AbaAbaab']),
 dict(c='Its caseful mirror: here `a+` can be possessive.', p='(?J)(?<n>A)(?<n>Ab)?a+\\k<n>[aB]+\\k<n>', f=F, po=1,
      s=['Aaaaa', 'AaAaA', 'AaaABBA', 'AaAA']),
 dict(c='The same with the caseful reference read first.', p='(?J)(?<n>A)(?<n>Ab)?a+\\k<n>[aB]+(?i:\\k<n>)', f=F, po=1,
      s=['AaAaa', 'AaAaA', 'AaAa']),
 dict(c='Two references to a name of two groups, the second group unset or set.', p='(z)(?:(?J)(q)(?<a>x)(?<a>y)?(?:\\k<a>c)(?:\\k<a>e))b', f=F, po=1,
      s=['zqxxcxeb', 'zqxyxcxeb', 'zqxyycyeb']),
 dict(c='Found by the search, wrong without the fold (S5138).', p='(?J)(?<n>b)(?<n>a){0}B?(?i:\\k<n>)[Ab]*\\k<n>?', f=F, po=1,
      s=['bB', 'zbBA', 'b', 'B']),
 dict(c='', p='(?J)(?<n>a|b)?(?<n>b)B{1,3}(?i:\\k{n})B*(?i:\\k<n>)', f=F, po=1,
      s=['bBBb', 'zbBBbA', 'bBB', 'BBb']),
 dict(c='', p='(?J)(?<n>a|b){0}(?<n>a)?A+(?i:\\k<n>).+(?:\\k{n}|B)', f=F, po=1,
      s=['aAAaa', 'zaAAaaA', 'aAAa', 'AAaa']),
 dict(c='', p='(?J)(?<n>bA){0}(?<n>b|a)A{1,3}(?i:\\k<n>)[aB]*\\k<n>', f=F, po=1,
      s=['aAAa', 'zaAAaA', 'aAA', 'AAa']),
 dict(c='', p='(?J)(?<n>[ab])?(?<n>b|B)A*(?i:\\k<n>)b{1,3}(?i:\\k<n>)', f=F, po=1,
      s=['abAba', 'zabAbaA', 'abAb', 'bAba']),
 dict(c='', p='(?J)(?<n>b)?(?<n>[ab]){0}B*(?i:\\k<n>)(?i:a)*(?i:\\k<n>)', f=F, po=1,
      s=['bBb', 'zbBbA', 'bB', 'Bb']),
 dict(c='', p='(?J)(?<n>a|b)(?<n>b?B)?(?<n>B|B)A*(?i:\\k{n})(?i:a)+\\k{n}?', f=F, po=1,
      s=['aBAa', 'zaBAaA', 'aBA', 'BAa']),
 dict(c='', p='(?J)(?<n>A){0}(?<n>B)?(?<n>A|A){0}b*(?i:(?P=n))[aB]{1,3}\\k{n}?', f=F, po=1,
      s=['Bba', 'zBbaA', 'Bb', 'ba']),
 dict(c='', p='(?J)(?<n>B|a)(?<n>Ba)?(?<n>AA)?a*\\k<n>b*(?i:\\k{n})B?(?-i:(?P=n))', f=F, po=1,
      s=['BBbB', 'zBBbBA', 'BBb', 'BbB']),
 dict(c='', p='(?J)(?<n>B?a)(?<n>b?a(?-i:\\k{n}))?A?(?i:(?P=n))b?\\k{n}?b+(?i:\\k{n})', f=F, po=1,
      s=['aAba', 'zaAbaA', 'aAb', 'Aba']),
 dict(c='', p='(?J)(?<n>a?b)?(?<n>A(?:(?i:(?P=n)))?){0}B*(?i:\\k<n>)[Ab]+(?:(?P=n)|b)', f=F, po=1,
      s=['bBbb', 'zbBbbA', 'bBb', 'Bbb']),
 dict(c='', p='(?J)(?<n>b)?(?<n>[ab])?(?<n>b?b(?P=n)?)(?<n>a)?A+(?i:\\k<n>)A?(?i:(?P=n))', f=F, po=1,
      s=['abAAa', 'zabAAaA', 'abAA', 'bAAa']),
 dict(c='', p='(?J)(?<n>[Ab]\\k<n>?)(?<n>[Ab](?i:\\k{n})){0}a+\\k<n>[aB]?(?i:\\k<n>)A{1,3}(?P=n)?', f=F, po=1,
      s=['babBA', 'zbabBAA', 'babB', 'abBA']),
 dict(c='', p='(?J)(?<n>B?B)?(?<n>[aB])?(?<n>B){0}[Ab]?(?i:\\k{n})a*(?-i:\\k{n})(?i:a)*(?i:(?P=n))', f=F, po=1,
      s=['aAaa', 'zaAaaA', 'aAa', 'Aaa']),
 dict(c='', p='(?J)(?<n>[ab]){0}(?<n>a|a)(?<n>B(?:(?i:(?P=n)))?)A+(?i:\\k<n>)B*(?P=n)?(?i:a)*(?:(?P=n)|a)', f=F, po=1,
      s=['aBAAa', 'zaBAAaA', 'aBAA', 'BAAa']),
 dict(c='', p='(?J)(?<n>a)(?<n>[aB])?(?<n>a(?:(?i:\\k<n>))?){0}(?<n>B|a).+\\k<n>?[Ab]?(?i:(?P=n))a{1,3}(?P=n)?', f=F, po=1,
      s=['aaaAa', 'zaaaAaA', 'aaaA', 'aaAa']),
 dict(c='Found by the search, wrong when a half-read list counts as read (S5143).', p='(?J)(?<n>bA){0}(?<n>aA(?:(?P=n))?)(?<n>b|b(?-i:\\k<n>))A*(?i:\\k<n>)A?\\k{n}?', f=F, po=1, fl='i',
      s=['aabaa', 'zaabaaA', 'aaba', 'abaa']),
 dict(c='', p='(?J)(?<n>a)?(?<n>A(?:(?-i:\\k{n}))?)(?<n>(?:(?i:\\k{n})|a?a)){0}(?<n>a)?[Ab]*(?P=n)[Ab]+(?i:\\k{n})', f=F, po=1,
      s=['AAba', 'zAAbaA', 'AAb', 'Aba']),
 dict(c='', p='(?J)(?<n>AA(?:\\k{n}|b))?(?<n>A(?:(?-i:(?P=n)))?)?(?<n>A|B(?P=n)?)(?<n>B|B)?[aB]?(?:(?P=n)|b)b{1,3}\\k<n>', f=F, po=1,
      s=['BBbB', 'zBBbBA', 'BBb', 'BbB']),
 dict(c='', p='(?J)(?<n>b){0}(?<n>(?:(?i:\\k<n>)|Ab)){0}(?<n>(?:(?P=n)?|A))(?i:a){1,3}(?i:\\k{n})a+(?i:\\k<n>)[aB]?(?i:(?P=n))', f=F, po=1,
      s=['aa', 'zaaA', 'a']),
 dict(c='', p='(?J)(?<n>b){0}(?<n>Bb(?:\\k{n}?)?)?(?<n>(?:(?i:\\k{n})|A?A)){0}(?<n>a|B(?:\\k{n})?)?(?i:a)?(?i:\\k<n>)a+(?i:\\k<n>)B*\\k{n}', f=F, po=1,
      s=['aaaaa', 'zaaaaaA', 'aaaa']),
 dict(c='', p='(?J)(?<n>B(?:\\k<n>|B))?(?<n>aa){0}(?<n>(?:(?-i:(?P=n))|B?a)){0}(?<n>[Ab](?:(?i:(?P=n)))?)[Ab]{1,3}(?-i:\\k<n>)b+\\k<n>B*(?P=n)?', f=F, po=1,
      s=['bbbbb', 'zbbbbbA', 'bbbb']),
]
