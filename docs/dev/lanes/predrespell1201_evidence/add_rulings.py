#!/usr/bin/env python3
"""predrespell1201: add a `rulings:` item to each details entry a 2026-12-01 syntax ruling tags.

Run from the worktree root: python3 -I -B <this dir>/add_rulings.py [--apply]
Reads the record docs/design/plan_row_bodies/COND-FAMILY.md from the entry "2026-12-01 OWNER RULING —
rx-text-boundary" to its end; for each entry whose title says RULING, its words are the LAST "His words, verbatim:"
paragraph up to "Class:" (joined onto one line, verbatim), and each tag on its `tags:` line (plus EXTRA below) gets
`- 2026-12-01 "<words>" (record: "<title>")` appended to its details entry's `rulings:` field, once (an item whose
record title is already cited there is not added again). A retired tag is mapped to its successor (MOVED).
"""
import re
import sys

REC = 'docs/design/plan_row_bodies/COND-FAMILY.md'
DET = {'core': 'docs/design/predicates/core_details.md', 'lib': 'docs/design/predicates/library_details.md',
       'parked': 'docs/design/predicates/parked_details.md'}
START = '### 2026-12-01 OWNER RULING — rx-text-boundary'
MOVED = {'lib/control/peek': 'core/patterns/lookaround/ahead', 'lib/structural/sorted': 'lib/structural/sort'}
EXTRA = {'words-and-strings': ['lib/builtin/options/names'],
         'options take ANY pattern': ['lib/builtin/options/names'],
         'one-strictness-control': ['lib/builtin/options/names'],
         'statement-end': ['core/spellings/syntax-summary'],
         'ellipsis-sequence': ['core/spellings/syntax-summary'],
         'program-comments': ['core/spellings/syntax-summary']}


def entries():
    text = open(REC, encoding='utf-8').read()
    text = text[text.index(START):]
    for block in re.split(r'\n(?=### )', text):
        title = block.split('\n', 1)[0][4:].strip()
        if 'RULING' not in title:
            continue
        tags = re.search(r'^tags:(.*)$', block, re.M).group(1).split()
        parts = block.split('His words, verbatim:')
        if len(parts) < 2:
            continue
        words = parts[-1].split('\nClass:')[0].strip()
        words = ' '.join(words.split())
        if words.startswith('"') and words.endswith('"'):
            words = words[1:-1]
        for key, extra in EXTRA.items():
            if key in title:
                tags = tags + extra
        yield title, words, [MOVED.get(t, t) for t in tags]


def main():
    apply = '--apply' in sys.argv
    files = {k: open(v, encoding='utf-8').read().split('\n') for k, v in DET.items()}
    added = 0
    missing = []
    for title, words, tags in entries():
        for tag in dict.fromkeys(tags):
            L = files[tag.split('/')[0]]
            heads = [i for i, l in enumerate(L) if l.startswith('## %s — ' % tag)]
            if not heads:
                missing.append((title[:60], tag))
                continue
            i = heads[0]
            j = i + 1
            while j < len(L) and not L[j].startswith('## '):
                j += 1
            body = '\n'.join(L[i:j])
            if '(record: "%s")' % title in body:
                continue
            r = [k for k in range(i, j) if L[k].startswith('rulings:')]
            if not r:
                missing.append((title[:60], tag + ' (no rulings: field)'))
                continue
            k = r[0] + 1
            while k < j and not re.match(r'^(rejected|readings|evidence|history|slugs):', L[k]):
                k += 1
            L.insert(k, '- 2026-12-01 "%s" (record: "%s")' % (words, title))
            added += 1
    for t, tag in missing:
        print('not a details entry (a section or no entry): %s  <- %s' % (tag, t))
    if apply:
        for k, v in DET.items():
            open(v, 'w', encoding='utf-8').write('\n'.join(files[k]))
    print('add_rulings: %d items %s' % (added, 'written' if apply else '(dry run)'))


if __name__ == '__main__':
    main()
