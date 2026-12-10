#!/usr/bin/env python3
r"""predfold1202d (carried from predfix142_evidence, unchanged there; widened for the manager's R-1, 2026-12-02, see
WIDENED below), before it predfix142 (copied from predfix141_evidence, fixed again for review r142 RULING-1; r141 C15 before it): add a `rulings:` item to each details entry a 2026-12-01 syntax ruling tags.

Run from the worktree root: python3 -I -B <this dir>/add_rulings.py [--apply]
Reads the record docs/design/plan_row_bodies/COND-FAMILY.md from the entry "2026-12-01 OWNER RULING —
rx-text-boundary" to its end; for each entry whose title says RULING, its words are the LAST "His words, verbatim:"
paragraph up to "Class:" (joined onto one line, verbatim; the phrase is matched across a line wrap,
`His\s+words,\s+verbatim:`, the r141 C15 fix: two entries wrapped it and were silently skipped; and the QUOTE
BOUNDARY, the r142 RULING-1 fix: when the words open with `"`, they end at the closing `"` that is followed by the
entry's `Class:` (inline or on the next line) or by the paragraph's end, so a `Class:` written on the quote's own
line, and the manager's text after it, never enter the owner-quote field), and each tag on its `tags:` line (plus EXTRA below) gets
`- 2026-12-01 "<words>" (record: "<title>")` appended to its details entry's `rulings:` field, once (an item whose
record title is already cited there is not added again). A retired tag is mapped to its successor (MOVED).
A RULING entry with no words is REPORTED (`no words:`) and makes the run exit 1, never skipped silently.
WIDENED (predfold1202d, R-1): the words opener is "His words" with an optional qualifier up to ", verbatim" and an
optional parenthesised source before the colon (and its quote's close `". Class:`, a full stop before the class) (`His words to main, verbatim (docs/dev/pred/from_main.md M-6):`,
the M-6 entry's form); an item's date is its entry title's date (it was the literal 2026-12-01); NOWORDS is reset
at each entries() call (a caller that runs entries() and then main() counted every word-less entry twice: the
"no words: 2" of predfold1202c_model's DOMAIN1202C was ONE entry, the M-6 one, read twice).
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


NOWORDS = []
OPENER = r'His\s+words(?:\s+[^,:\n"]{1,40}?)?,\s+verbatim(?:\s*\([^)\n]*\))?:'


def quote(tail):
    """The owner's words after "His words, verbatim:": the quoted text up to its closing quote (r142 RULING-1)."""
    flat = ' '.join(tail.split('\nClass:')[0].split())
    m = re.match(r'"(.*?)"\.?(?=\s+Class:|\s*$)', ' '.join(tail.split()), re.S)   # predfold1202d: `". Class:` too
    if m:
        return m.group(1)
    if flat.startswith('"') and flat.endswith('"'):
        return flat[1:-1]
    return flat


def entries():
    del NOWORDS[:]
    text = open(REC, encoding='utf-8').read()
    text = text[text.index(START):]
    for block in re.split(r'\n(?=### )', text):
        title = block.split('\n', 1)[0][4:].strip()
        if 'RULING' not in title:
            continue
        tags = re.search(r'^tags:(.*)$', block, re.M).group(1).split()
        parts = re.split(OPENER, block)
        if len(parts) < 2:
            NOWORDS.append(title)
            continue
        words = quote(parts[-1])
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
            L.insert(k, '- %s "%s" (record: "%s")' % (title[:10], words, title))
            added += 1
            print('add: %s  <- %s' % (tag, title[:90]))
    for t, tag in missing:
        print('not a details entry (a section or no entry): %s  <- %s' % (tag, t))
    if apply:
        for k, v in DET.items():
            open(v, 'w', encoding='utf-8').write('\n'.join(files[k]))
    for t in NOWORDS:
        print('no words: a RULING entry with no "His words, verbatim:" paragraph: %s' % t)
    print('add_rulings: %d items %s; RULING entries with no words: %d' % (added, 'written' if apply else '(dry run)', len(NOWORDS)))
    return 1 if NOWORDS else 0


if __name__ == '__main__':
    sys.exit(main())
