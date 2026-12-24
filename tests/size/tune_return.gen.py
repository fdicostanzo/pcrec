# tests/size/tune_return.gen.py -- the spec of tests/size/tune_return.rxt:
#   python3 tests/lib/p2gen.py tests/size/tune_return.gen.py > tests/size/tune_return.rxt
HEAD = '''# tests/size/tune_return.rxt -- K244: patterns only `--tune=min-size` fits.
#
# At the default position each artifact is over an emitted-size limit after
# every row of the size-cap ladder, so the compile is run again, first at
# min-size and that artifact ships (docs/spec/tuning.md §5.5¶2). These
# cells hold its answers; which position shipped, the note and the refusals
# are tests/codegen/run_tune_dial.sh §7's.'''
W3 = 'eins zwei drei '
BLOCKS = [
    dict(c='three words of letters', p=r'(?:\p{L}{1,50} ){3}', f='unicode-props', e='utf8',
         s=[W3, '12 ' + W3 + 'x', 'eins zwei drei', 'eins  zwei drei vier ', 'ä ö ü ', 'Я и ты ', 'a' * 50 + ' b c ',
            'a' * 51 + ' b c ', 'a b ' + 'c' * 51 + ' ', '', '日本 語 文 ']),
    dict(c='two words, then a capital', p=r'(?:\p{L}{1,80} ){2}\p{Lu}', f='unicode-props', e='utf8',
         s=['der grosse Wald', 'der grosse wald', 'x y Ä', 'x y ä', '1 der grosse Ω', 'b' * 80 + ' c D', 'b' * 81 + ' c D', '']),
    dict(c='a whole word, then punctuation', p=r'\b\p{L}{1,160}\b\p{P}', f='unicode-props,assertions', e='utf8',
         s=['ein Wort.', 'ein Wort', 'x1y, z!', 'é»', 'Ж—', '_a.', 'q' * 160 + ';', 'q' * 161 + ';']),
    dict(c='a captured word, then a capital', p=r'(\p{L}{1,160}) \p{Lu}', f='unicode-props', e='utf8',
         s=['das Haus', 'das haus', 'ß É', '1 A', '7x A', 'k' * 160 + ' Z', 'k' * 161 + ' Z']),
]
