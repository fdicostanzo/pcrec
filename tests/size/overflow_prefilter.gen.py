# tests/size/overflow_prefilter.gen.py -- the spec of tests/size/overflow_prefilter.rxt:
#   python3 tests/lib/p2gen.py tests/size/overflow_prefilter.gen.py > tests/size/overflow_prefilter.rxt
HEAD = '''# tests/size/overflow_prefilter.rxt -- K278: patterns whose DFA has too many
# states and whose smaller prefilter, kept after that, is over an emitted-size
# limit at every `--tune` position. The first five were refused; they ship
# without the prefilter (docs/spec/limits.md §8.4¶5a). The last three are their
# neighbours that always fitted. The rows taken are
# tests/codegen/run_fallback_table.sh's (seq-ovfpfd*).'''
AB = 'ab' * 8
FIVE = ('x[ab]*a[ab]{15}y|z[ab]*a' + '[ab]' * 11 + 'w|v[cd]*c' + '[cd]' * 11 + 'w|u[ef]*e' + '[ef]' * 11 +
        'w|mnop0123456789ABCDEF')
MNOP = 'mnop0123456789ABCDEF'
FIVES = [MNOP + 'q', MNOP, 'x' + 'a' * 16 + 'yq', 'x' + 'b' + 'a' * 15 + 'yq', '..zb' + 'a' + 'ab' * 5 + 'bwq', 'vc' + 'd' * 11 + 'wq',
         'vd' + 'd' * 11 + 'wq', 'uffe' + 'fe' * 5 + 'ew' + MNOP + 'q', 'x' + 'b' * 40 + 'a' + AB[:15] + 'yq', 'q', '']
BLOCKS = [
    dict(c='two capitalised words, a comma between', p=r'\p{Lu}\p{L}{1,80}, \p{Lu}\p{L}{1,80}', f='unicode-props', e='utf8',
         s=['Anna, Bert', 'anna, Bert', 'x Anna, Bert.', 'Anna Bert', 'Anna, bert', 'A, Bert', 'Änne, Öse', 'Жук, Яма!',
            'B' + 'a' * 80 + ', Cd', 'B' + 'a' * 81 + ', Cd', 'Ab, C' + 'd' * 90, 'aBc, De', 'Ab, Cd, Ef', '']),
    dict(c='two words captured, a mark between if any', p=r'(\p{L}{1,80})\p{P}? (\p{Lu}\p{L}{1,80})', f='unicode-props', e='utf8',
         s=['ein Haus', 'nein, Paul', 'nein,, Paul', 'ein haus', 'ß» Éa', '1 Ab', 'a1b Cd',
            'k' * 80 + '; Zu', 'k' * 81 + '; Zu', 'a B', '']),
    dict(c='letters, digits, an at sign, letters', p=r'(\p{L}{1,64})\p{N}{1,64}@(\p{L}{1,64})', f='unicode-props', e='utf8',
         s=['ab12@cd', 'ab@cd', '12@cd', 'x ä٣@я!', 'ab12@', 'a' * 64 + '7@z', 'a' * 65 + '7@z', 'a' + '7' * 64 + '@z',
            'a' + '7' * 65 + '@z', 'a1b2@c3', '']),
    dict(c='five long branches, captured, repeated', p='(' + FIVE + ')+q', s=FIVES),
    dict(c='the same without the group', p='(?:' + FIVE + ')+q', s=FIVES),
    dict(c='neighbour: 11 after the last a', p=r'(a|b)*a(?:a|b){11}',
         s=['a' * 12, 'b' * 12, 'bba' + 'ab' * 6, 'xa' + 'b' * 11 + 'x', 'a' * 11, 'a' * 30, '']),
    dict(c='neighbour: 13 after the last a', p=r'(a|b)*a(?:a|b){13}',
         s=['a' * 14, 'b' * 14, 'bba' + 'ab' * 7, 'xa' + 'b' * 13 + 'x', 'a' * 13, '']),
    dict(c='neighbour: a field, 12 after the last a', p=r'(?:^|,)(a|b)*a(?:a|b){12}',
         s=['a' * 13, 'x,a' + 'b' * 12, 'xa' + 'b' * 12, ',b,ba' + 'ab' * 6, 'a' * 12, '']),
]
