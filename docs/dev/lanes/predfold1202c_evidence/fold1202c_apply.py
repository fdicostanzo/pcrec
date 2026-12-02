#!/usr/bin/env python3
"""predfold1202c: the document edits as applied (record only; refuses to run twice: each `old` must occur once).
Run from the worktree root: python3 -I -B <this dir>/fold1202c_apply.py
Applied once; then two hand fixes (in the report): the optional-general history line moved after predfold1202b's, and
the default-set history line joined onto one line. The parked piece and its details entry were appended by heredoc."""
import sys
P = 'docs/design/predicates/'
MGR = '2026-12-02 MANAGER — predfold1202b merged; consequences of optional-general told; the lane\'s questions settled'
DOM = '2026-12-02 OWNER RULING — absent-domain: (a), the values the label really takes in the pattern'
WORDS = 'absent domain: set (a). this is part of the functionality we need to build. applying a lookaround over a pattern to get the final pattern. ultimately, thats what the intersection operation is.'
MOVE = ('`module: %s` became `module: pcrec.%s` (one module tree, `pcrec` the only predeclared name, as `rx` did; SETTLED by '
        'the manager from default-imports (a), record "' + MGR + '"); no printed answer moved')
E = [
 # ---- item 1: absent-domain cited at its second tag ----
 ('core_details.md',
  '- 2026-12-01 "optional general: agree with lean (a). also: pcrec.rx ?" (record: "2026-12-01 OWNER RULING — optional-general: (a), refined: `?:` = absent parts may be any value their group could match, decided once at compile time")\nrejected:\n- (b) single labels only',
  '- 2026-12-01 "optional general: agree with lean (a). also: pcrec.rx ?" (record: "2026-12-01 OWNER RULING — optional-general: (a), refined: `?:` = absent parts may be any value their group could match, decided once at compile time")\n- 2026-12-02 "' + WORDS + '" (record: "' + DOM + '"); the domain of "any value their group could match" (core/conditions/form/optional-entry)\nrejected:\n- (b) single labels only'),
 ('core_details.md',
  '- 2026-12-01 (lane predfold1202b): optional-general ruled (a) as refined: open to ruled.',
  '- 2026-12-02 (lane predfold1202c): absent-domain (a) cited here too (its record entry tags this piece); a bullet names the domain\'s home; the general form "an absent part stands for a set D" parked (parked/ideas/absent-set, review r142 GENFORM-7).\n- 2026-12-01 (lane predfold1202b): optional-general ruled (a) as refined: open to ruled.'),
 ('core.md',
  '- With `?:` there is no mark on a label to generalise, so `h+` / `h*` do not arise and `(a?, b)` is not a form (the\n  manager\'s thought (b) on optional-place).\nmodes: n/a (the form;',
  '- With `?:` there is no mark on a label to generalise, so `h+` / `h*` do not arise and `(a?, b)` is not a form (the\n  manager\'s thought (b) on optional-place).\n- "Any value their group could match" is the label\'s DOMAIN, ruled (absent-domain): the values it holds in some\n  match of the pattern, conditions excluded (core/conditions/form/optional-entry). One form over a default, `?:` and\n  the plain entry: parked/ideas/absent-set.\nmodes: n/a (the form;'),
 # ---- item 2: math, assert, json into pcrec ----
 ('library.md',
  '`pcrec` where his ruling homes the name (the counting family, `range`, `export`); `pcrec.rx` for the rx parts (one\nmodule tree, `pcrec` the only predeclared name: the manager\'s answer to his "pcrec.rx ?"); a member module of\n`pcrec` by its own name (`assert`, `math`, `json`, `eval`); `?`',
  '`pcrec` where his ruling homes the name (the counting family, `range`, `export`); `pcrec.rx` for the rx parts (one\nmodule tree, `pcrec` the only predeclared name: the manager\'s answer to his "pcrec.rx ?"); `pcrec.math`,\n`pcrec.assert`, `pcrec.json` as `rx` (settled by the manager from default-imports (a)); `eval` its own module\n(lib/builtin/eval); `?`'),
 ('library.md', 'The arithmetic calls, members of `math` in the standard module (`pcrec.math`); their meaning is core/values/arithmetic.',
  'The arithmetic calls, members of `pcrec.math` (`math` bare under `{*} := pcrec`); their meaning is core/values/arithmetic.'),
 ('library.md', 'module: math\n', 'module: pcrec.math\n'),
 ('library.md', 'Compile-time checks over sets, written as effect statements.',
  'Compile-time checks over sets, written as effect statements; members of `pcrec.assert` (`assert` bare under `{*} := pcrec`).'),
 ('library.md', 'module: assert\ndefined: native (a compile-time check', 'module: pcrec.assert\ndefined: native (a compile-time check'),
 ('library.md', '- Reached by `assert := import("assert")`; a failed assertion is a compile error naming it.',
  '- Reached through `pcrec`: `pcrec.assert.same(…)`, or `assert.same(…)` under `{*} := pcrec` (`{assert} := pcrec`\n  for it alone); a failed assertion is a compile error naming it.'),
 ('library.md', 'module: assert\ndefined: ?', 'module: pcrec.assert\ndefined: ?'),
 ('library.md', "The `json` module's members, as the draft's JSONL example uses them.",
  "The `pcrec.json` module's members (`json` bare under `{*} := pcrec`), as the draft's JSONL example uses them."),
 ('library.md', 'module: json\n', 'module: pcrec.json\n'),
 ('core.md',
  '  `pcrec.rx`, told under default-imports; every other provided name, the manager\'s reading (b));',
  '  `pcrec.rx`, told under default-imports, and `pcrec.math`, `pcrec.assert`, `pcrec.json` likewise, settled by the\n  manager; every other provided name, the manager\'s reading (b));'),
 ('core.md',
  '  to his "pcrec.rx ?", told under default-imports).\nmodes: n/a',
  '  to his "pcrec.rx ?", told under default-imports). `math`, `assert` and `json` live there the same way\n  (`pcrec.math.add`, `math.add` under the line; settled by the manager from default-imports (a)).\nmodes: n/a'),
 ('core_details.md',
  '- 2026-12-01 (lane predfold1202b): the rx parts live in `pcrec` (`pcrec.rx`), one module tree (the manager\'s answer to "pcrec.rx ?").',
  '- 2026-12-01 (lane predfold1202b): the rx parts live in `pcrec` (`pcrec.rx`), one module tree (the manager\'s answer to "pcrec.rx ?").\n- 2026-12-02 (lane predfold1202c): `math`, `assert`, `json` live in `pcrec` as `rx` does (`pcrec.math`, ...), the\n  SETTLED item folded (record "' + MGR + '"); no printed program respelled: every one assumes `{*} := pcrec`\n  (census: docs/dev/lanes/predfold1202c_evidence/census.tsv).'),
]
LD = [('## lib/math/arithmetic — ', MOVE % ('math', 'math')), ('## lib/assert/assert — ', (MOVE % ('assert', 'assert')) + '; "Reached by `assert := import(\\"assert\\")`" became reached through `pcrec`'),
      ('## lib/assert/each — ', MOVE % ('assert', 'assert')), ('## lib/json/members — ', MOVE % ('json', 'json'))]
def main():
    T = {f: open(P + f, encoding='utf-8').read() for f in ('core.md', 'library.md', 'core_details.md', 'library_details.md')}
    for f, old, new in E:
        n = T[f].count(old)
        if n != 1: sys.exit('%s: %d occurrences of %r' % (f, n, old[:60]))
        T[f] = T[f].replace(old, new)
    L = T['library_details.md'].split('\n')
    for head, line in LD:
        i = [k for k, l in enumerate(L) if l.startswith(head)][0]
        j = i + 1
        while j < len(L) and not L[j].startswith('## '): j += 1
        while L[j - 1].strip() == '': j -= 1
        L.insert(j, '- 2026-12-02 (lane predfold1202c): ' + line.replace('\\"', '"') + '.')
    T['library_details.md'] = '\n'.join(L)
    for f, t in T.items(): open(P + f, 'w', encoding='utf-8').write(t)
    print('applied %d edits + %d history lines' % (len(E), len(LD)))
main()
