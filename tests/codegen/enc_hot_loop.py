#!/usr/bin/env python3
"""DD12a(i): no decision about the encoding is taken inside the emitted hot
loop (D58, DD-12 (7)). Run by run_encoding_checks.sh, which reads the output.

    enc_hot_loop.py PCREC ROOT PATTERNS.b64 ENTRIES.tsv WORKDIR PROCS

THE COMPARISON. Two artifacts of one pattern, `-e byte` and `-e utf8`, are
compared as C text, comments dropped, after the encoding-owned regions are
taken out of both (excise). Three rules make a legitimate difference, and each
is a rule here, never a list of patterns:

1. THE BYTE RATES (findings.md §2¶7, D123). The shipped analysis answers
   `byte-rate` under `byte` only, so every choice made by rate (which necessary
   byte or run position is searched, the pre-check's shape, the prefilter's
   form, a cover search's jump) may differ between the two. That is a
   difference of RATES, not of encoding, so it is REMOVED AT THE SOURCE and
   nothing about it is normalized: each shipped artifact is compared with the
   other encoding's compile UNDER THE SAME RATES.
     rated    shipped byte     against  utf8 under the shipped rates
     unrated  shipped utf8     against  byte under uniform rates, which is what
              NONE means to a reader (findings.md §4); skipped where the
              shipped utf8 text is already the rated one's.
   `<PREFIX>_FINDINGS` is held to it: the rated pair carries one digest.
   COMPARE's NONE answer ("no density claim") is the one that uniform rates do
   not give. It decides whether a pre-check hands its start over and whether
   the scan re-enters it (tuning.md §2.29¶7, §2.41), so an unrated pair that
   differs is asked once more with no handoff on either side. That excuses one
   direction only, the one NONE explains (utf8 hands over, byte does not), and
   only for lines some byte artifact emits.
2. THE START GATE (K50, `pcrec_startgate_needed`). A pattern that can match
   empty needs a gate under utf8 that keeps a match off a continuation byte.
   Acceptance then depends on the next byte, so the utf8 machine has one more
   byte class, and the table forms that follow from it (an end view, accept by
   class, no stop row). Admitted only where the utf8 artifact carries the
   offset-0 rule and the byte one does not, libpcre2 says the pattern can match
   empty, no number moved but a machine's own (off_machine), the two carry the
   same stamps, and a line only one side has is one that SOME artifact of the
   other encoding emits in this run (`vocab`).
3. A WIDER ALPHABET (widens_under_utf8). `.`, `[^a]`, `\\p{..}` name characters
   above 0x7F, so the utf8 machine is another automaton. Its text is NOT
   compared, and the PASS line says how many; its answers are §8.5's. One
   selection is held: utf8 may drop the pre-check (`dominated`) where byte
   keeps it only if its scan is another one, which answers presence itself.

A REMOVED REGION IS BOUNDED BY WHAT IT MAY CONTAIN, never by where it ends: a
guard is exactly the boundary test, a round-up follows the move it rounds, a
dropped function holds listed lines only. Anything else stays and is compared.
"""
import base64
import ctypes
import ctypes.util
import difflib
import multiprocessing
import os
import re
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

PCREC, ROOT, PATTERNS, ENTRIES, WORK, PROCS = sys.argv[1:7] if len(sys.argv) > 6 else [''] * 6
sys.path.insert(0, os.path.join(ROOT, 'tests', 'lib'))


def die(msg):
    raise RuntimeError("EXTRACT-FAIL " + msg)


# ---------------------------------------------------------------------------
# The seam's entry table (enc_entry_list.c): one row per (backend, entry),
# `backend id inline|outline stands-for boundary syms...`. A counter KEY is the
# entry a row STANDS FOR (byte's UCP caseless compare substitutes for the plain
# one), named by the symbol every row of the key defines. Symbols are keyed by
# (backend, symbol): one map for both backends let a byte artifact's region
# pass under a symbol only the utf8 rows still listed (S1989).
# ---------------------------------------------------------------------------
def read_seam(path):
    rows = []
    for ln in open(path):
        f = ln.rstrip('\n').split('\t')
        rows.append({'backend': f[0], 'id': f[1], 'inline': f[2] == 'inline',
                     'stands': f[3], 'syms': f[5].split()})
    if not rows:
        die("the seam reader's table is empty")
    bykey = {}
    for r in rows:
        bykey.setdefault(r['stands'], []).append(set(r['syms']))
    # a key none of whose rows names a symbol keeps its own hex id, and the
    # derived floor reports the row as never reached, by name
    name = {k: sorted(set.intersection(*s) or set.union(*s) or {k})[0]
            for k, s in bykey.items()}
    sym2key, backends_of = {}, {}
    for r in rows:
        backends_of.setdefault(name[r['stands']], set()).add(r['backend'])
        for sym in r['syms']:
            if sym2key.setdefault((r['backend'], sym), name[r['stands']]) != name[r['stands']]:
                die("symbol %s is defined under two keys in backend %s" % (sym, r['backend']))
    keys = sorted(set(name.values()))
    for k in ('next_pos', 'valid_upto'):
        if k not in keys:
            die("the seam reader lists no %s entry" % k)
    return rows, keys, sym2key, {k for k, b in backends_of.items() if len(b) == 1}


ROWS, ENTRY_KEYS, SYM2KEY, ONE_SIDED = read_seam(ENTRIES) if ENTRIES else ([], [], {}, set())

# ---------------------------------------------------------------------------
# THE ENCODING-OWNED REGIONS, each excised from both texts and COUNTED; the
# caller floors every counter. Anchors are statement shapes, never comments:
# the verbosity axis deletes a comment ([EMIT-VERB]).
# ---------------------------------------------------------------------------
# An entry's definition: a column-0 line whose declarator is `rx_<sym>` or
# `rx__<sym>` after any return-type tokens. An out-of-line entry's body is the
# static `rx__<sym>`; the exported `rx_<sym>` is its one-line `forwarder`.
SIG_RE = {b: re.compile(r'^(?:[A-Za-z_]\w*[ \t*]+)+rx_(_?)(%s)\s*[\(\[]'
                        % '|'.join(sorted((re.escape(s) for bb, s in SYM2KEY if bb == b),
                                          key=len, reverse=True)))
          for b in sorted({r['backend'] for r in ROWS})}
TWINNED = {b: frozenset(s for r in ROWS if r['backend'] == b and not r['inline']
                        for s in r['syms']) for b in SIG_RE}
TWIN_PREAMBLE = ('static', '#endif', '__attribute__((noclone))',
                 '#if __has_attribute(noclone)', '# define __has_attribute(x) 0',
                 '#ifndef __has_attribute')
POS = r'(?:\(\*pos\)|(?:ctx(?:->|\.))?\w+)'


def boundary(at):
    """The text of "position `at` is a character boundary", and nothing more."""
    return r'%s >= %s \|\| \(%s\[%s\] & 0xC0\) != 0x80' % (at, POS, POS, at)


# [K50] the caller's start position must be a character boundary.
STARTPOS_RE = re.compile(r'^\s*if \(!\((%s) == 0 \|\| %s\)\) return PCREC_ERR_STARTPOS;$' % (POS, boundary(r'\1')))
# [K50] ENG_ATTEMPT's own boundary skip.
ATTEMPT_RE = re.compile(r'^\s*if \(start > search_from && !\(%s\)\) continue;$' % boundary('start'))
# [K73] a nullable pattern's offset-0 rule, one per caller-facing body.
ZERO_RE = re.compile(r'^\s*if \((%s) == 0 && !\(%s\)\) (?:do \1\+\+; while \(!\(%s\)\);|return -1;|continue;)$'
                     % (POS, boundary(r'\1'), boundary(r'\1')))
# tuning.md §2.41, match_api.md §6.3.7¶11: a start the search MOVED to (a
# handoff, a landmark re-entry) is rounded up to a character start. The
# statement goes alone, and only right after a move of the same variable; the
# move is compared.
ROUND_RE = re.compile(r'^\s*while \(!\((\w+) >= %s \|\| \(%s\[\1\] & 0xC0\) != 0x80\)\) \1\+\+;$' % (POS, POS))
# At K = 0 the round-up is the block's only statement, so byte emits no block.
MOVE0_RE = re.compile(r'^\s*if \(handoff_position - search_from > 0\) \{$')
# [K49] the retry advance after the loop's end guard: one byte, then over the
# continuation bytes. The block's other statements are compared.
ADVANCE_RE = re.compile(r'^\s*if \(attempt_position >= (?:subject_length|attempt_max)\) return 0;$')
ADVANCE_ON = ['while (attempt_position < subject_length',
              '&& (subject[attempt_position] & 0xC0) == 0x80) attempt_position++;']
# [FINDALL-NEXT] the iterator's bind check is the startpos prologue run once.
BIND_DEF_RE = re.compile(r'^static int rx__bind_checks\(')
BIND_CALL_RE = re.compile(r'^\s*int r = rx__bind_checks\(')
BIND_BODY_RE = re.compile(r'^\s*(?:[{}]|return 0;)$')
# The search body is `rx_search`/`rx_search_run` on a byte artifact and
# `rx__find` behind a prologue wrapper on a utf8 one: the wrapper goes, the
# body's head gets one name, and the body is compared.
SEARCH = r'(?:rx_search|rx_search_run|rx__search|rx__search_run|rx__find)\('
SEARCH_HEAD_RE = re.compile(r'^(?:static\s+)?(?:inline\s+)?(?:__attribute__\(\(\w+\)\)\s+)*int\s+' + SEARCH)
SEARCH_CALL_RE = re.compile(r'^(\s*r = )' + SEARCH)
WRAPPER_RE = re.compile(r'^\s*(?:[{}]|return rx__find\(subject, subject_length, search_from, [\w, ]+\);)$')
SEARCH_BOUNDS_RE = re.compile(r'^    if \(search_from > subject_length\) return 0;$')
# [OPT-ENDWIN] the start-window clamp, declined under a multi-byte encoding
# (match_api.md §6.3.7¶3); held to its stamp in endwin_faults.
ENDWIN_IF_RE = re.compile(r'^\s*if \(subject_length > \d+ULL && search_from < subject_length - \d+ULL\)$')
ENDWIN_SET_RE = re.compile(r'^\s*search_from = subject_length - \d+ULL;$')
# match_api.md [4¶10], row 10: a callee's length must also end
# on a character boundary. The clause goes; the line stays.
CALLEE_RE = re.compile(r'^(\s*if \(\(size_t\)r > subject_length - (\w+)) \|\| !\(\2 \+ \(size_t\)r >= '
                       r'subject_length \|\| \(subject\[\2 \+ \(size_t\)r\] & 0xC0\) != 0x80\)(\) .*)$')
# [VAR] `var_valid` is a utf8-only entry, and so is its call.
VARVALID_CALL_RE = re.compile(r'^\s*if \(!rx__?var_valid\(run->var_value\[\d+\], run->var_length\[\d+\]\)\)$')
VARVALID_RET_RE = re.compile(r'^\s*return PCREC_ERR_UNSET_VAR;$')
# One-line values that name the encoding or follow from a rule above.
VALUE_RES = {
    'encoding': re.compile(r'^(\s*\.encoding = )\d+(,\s*)$'),
    'startpos_stamp': re.compile(r'^(#define RX_STARTPOS_GUARD ")(?:guarded|permissive)(")$'),
    'utf_check_stamp': re.compile(r'^(#define RX_UTF_CHECK ")(?:inert|off|whole)(")$'),
    'end_window_stamp': re.compile(r'^(#define RX_END_WINDOW ")(?:none|\d+)(")$'),
    # the size of the DFA this encoding's build tried and gave up
    'engine_why_size': re.compile(r'^(#define RX_ENGINE_WHY "dfa over the emitted-size cap: |'
                                  r'\s*\.engine_why = "dfa over the emitted-size cap: )\d+( bytes .*)$'),
    # a count of text that is itself compared
    'program_bytes': re.compile(r'^(#define RX_VM_PROGRAM_BYTES )\d+(ULL)$'),
    'findings_stamp': re.compile(r'^(#define RX_FINDINGS "|\s*\.findings = ")[^"]*(",?)$'),
}
REGIONS = ('advance', 'startpos_guard', 'startpos_attempt', 'start_zero', 'round_up',
           'end_window', 'callee_boundary', 'var_valid_call', 'forwarder', 'bind_checks', 'search_split'
           ) + tuple(VALUE_RES)

C_TEXT_RE = re.compile(r'''"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*\'''')


def brace_delta(line):
    """Block depth change of one C line; a brace in a literal is pattern text."""
    code = C_TEXT_RE.sub('', line)
    return code.count('{') - code.count('}')


def excise(text, backend, label):
    """(the code lines without the encoding-owned regions, counts, symbols seen)."""
    counts = dict.fromkeys(tuple(ENTRY_KEYS) + REGIONS, 0)
    seen = set()
    lines = code_lines(text)
    out = []
    i, n = 0, len(lines)

    def close_of(j, what):
        """The line after the block whose lone `{` is at or after line j."""
        while j < n and lines[j].strip() != '{':
            j += 1
        depth, j = 1, j + 1
        while j < n and depth > 0:
            depth += brace_delta(lines[j])
            j += 1
        if depth != 0:
            die("%s: unbalanced braces for %s" % (label, what))
        return j

    def body_is(j, end, rx):
        """Do the lines of a dropped function hold nothing but `rx` and the guard?"""
        return all(rx.match(ln) or SEARCH_BOUNDS_RE.match(ln) or STARTPOS_RE.match(ln) for ln in lines[j:end])

    def drop_preamble():
        while out and out[-1].strip() in TWIN_PREAMBLE:
            out.pop()

    while i < n:
        line = lines[i]
        nxt = lines[i + 1] if i + 1 < n else ''
        for k, rx in VALUE_RES.items():
            m = rx.match(line)
            if m:
                out.append(m.group(1) + 'V' + m.group(2))
                counts[k] += 1
                break
        else:
            m = None
        if m:
            i += 1
            continue
        if BIND_DEF_RE.match(line):
            end = close_of(i, 'the bind check')
            if body_is(lines.index('{', i), end, BIND_BODY_RE):
                counts['bind_checks'] += 1
                i = end
                continue
        if line == '    {' and BIND_CALL_RE.match(nxt) and lines[i + 3:i + 4] == ['    }']:
            counts['bind_checks'] += 1
            i += 4
            continue
        if SEARCH_BOUNDS_RE.match(line):
            counts['search_split'] += 1
            i += 1
            continue
        m = SEARCH_CALL_RE.match(line)
        if m:
            out.append(m.group(1) + 'rx__BODY(' + line[m.end():])
            i += 1
            continue
        m = SEARCH_HEAD_RE.match(line)
        if m:
            j = i
            while j < n and ';' not in lines[j] and lines[j].strip() != '{':
                j += 1
            if j < n and lines[j].strip() == '{':
                end = close_of(i, 'the search entry')
                if body_is(j, end, WRAPPER_RE):
                    drop_preamble()
                    counts['search_split'] += 1
                    i = end
                    continue
                if out and out[-1].strip() == 'static':
                    out.pop()
                out.append('int rx__BODY(' + line[m.end():])
                i += 1
                continue
        m = SIG_RE[backend].match(line)
        if m:
            name = m.group(2)
            if name in TWINNED[backend] and not m.group(1):
                key = 'forwarder'
            else:
                if name in TWINNED[backend]:
                    drop_preamble()
                seen.add(name)
                key = SYM2KEY[(backend, name)]
            counts[key] += 1
            i = close_of(i, 'rx_' + name)
            continue
        if ADVANCE_RE.match(line) and nxt.strip() == 'attempt_position++;':
            out.append(line)
            i += 4 if [ln.strip() for ln in lines[i + 2:i + 4]] == ADVANCE_ON else 2
            counts['advance'] += 1
            continue
        one = next((k for k, rx in (('startpos_guard', STARTPOS_RE), ('start_zero', ZERO_RE),
                                    ('startpos_attempt', ATTEMPT_RE), ('round_up', ROUND_RE))
                    if rx.match(line)), None)
        if one == 'round_up' and not re.match(r'^\s*%s [-+]?= .*;$' % ROUND_RE.match(line).group(1), lines[i - 1]):
            one = None
        if one:
            counts[one] += 1
            i += 1
            continue
        if (MOVE0_RE.match(line) and ROUND_RE.match(nxt) and lines[i + 2].strip() == '} else'
                and lines[i + 3].strip() == 'handoff_position = search_from;'):
            counts['round_up'] += 1
            i += 4
            continue
        if ENDWIN_IF_RE.match(line) and ENDWIN_SET_RE.match(nxt):
            counts['end_window'] += 1
            i += 2
            continue
        m = CALLEE_RE.match(line)
        if m:
            out.append(m.group(1) + m.group(3))
            counts['callee_boundary'] += 1
            i += 1
            continue
        if VARVALID_CALL_RE.match(line) and VARVALID_RET_RE.match(nxt):
            counts['var_valid_call'] += 1
            i += 2
            continue
        out.append(line)
        i += 1
    return out, counts, seen


# ---------------------------------------------------------------------------
# The bars.
# ---------------------------------------------------------------------------
COMMENT_RE = re.compile(r'''"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|/\*.*?\*/|//[^\n]*''', re.S)


def code_lines(text):
    """The text's code lines: comments dropped (never inside a literal: a
    pattern's own `//` stays), blank lines dropped."""
    text = COMMENT_RE.sub(lambda m: m.group(0) if m.group(0)[0] in '"\'' else ' ', text)
    return [ln.rstrip() for ln in text.split('\n') if ln.strip()]


TABLE_RE = re.compile(r'^[\s\d,-]+$')
NUM_RE = re.compile(r'\b0x[0-9A-Fa-f]+|\d+')


DIR_RE = re.compile(r'(?<![a-z])(?:forward|reverse|anchored)(?![a-z])|(?:rewind|scan)_position')


def shapes(lines):
    """Lines with every number read as N, the machine's direction as D (one
    emitter writes all three) and table rows dropped: what is left of a machine
    when its size is taken away."""
    return [DIR_RE.sub('D', NUM_RE.sub('N', ln.strip())) for ln in lines if not TABLE_RE.match(ln)]


# The numbers a table-driven machine's size decides: a state, a row's width, a
# table's length, a table's serial.
MACHINE_RE = re.compile(r'(?<=_state == )-?\d+|(?<=_state = )-?\d+(?=;)|(?<=\bs / )\d+|(?<=\bs \* )\d+|'
                        r'(?<=\)s >= )\d+|(?<=\[)\d+(?=\] = \{)|(?<=_row \* )\d+|(?<=\) \* )\d+|'
                        r'(?<= : )-?\d+(?=;$)|(?<=_scan)\d+')


def off_machine(sa, sb):
    """The utf8 lines whose shape the byte side has and whose numbers, a
    machine's own aside, it does not."""
    def masked(lines):
        return [DIR_RE.sub('D', MACHINE_RE.sub('N', ln.strip())) for ln in lines if not TABLE_RE.match(ln)]
    ma, mb = masked(sa), masked(sb)
    have, shape = set(ma), set(shapes(sa))
    return sorted({ln for ln in mb if ln not in have and shapes([ln])[0] in shape})


# WIDENS_UNDER_UTF8, from the PATTERN TEXT (independent of anything pcrec
# computes): does some item name a character above 0x7F? A dot, a negated class
# or shorthand, `\h`/`\v`/`\R`/`\X`, a property; a code at or above 0x80; under
# `(*UCP)` a word, digit or space item; under `(?i)` an `s` or a `k`, whose case
# partners are U+017F and U+212A.
WIDENING_ESCAPES = set('DSWHVNhvRXpP')
UCP_ESCAPES = set('wdsbB')
CODE_RE = re.compile(r'\\x\{([0-9A-Fa-f]+)\}|\\x([0-9A-Fa-f]{2})|\\o\{([0-7]+)\}|\\([0-3][0-7]{2})')
FLAGS_RE = re.compile(r'\(\?\^?([a-zA-Z]*)(?:-([a-zA-Z]*))?([:)])')


def widens_under_utf8(pat):
    ucp = '(*UCP)' in pat
    caseless, stack = False, []
    i, n, in_class, prev = 0, len(pat), False, None
    lo = None       # a class range's first character, until its last is read

    def folds(lo, hi):
        return caseless and any(lo <= c <= hi for c in 'sSkK')

    while i < n:
        c = pat[i]
        m = CODE_RE.match(pat, i)
        if m:
            code = next(int(g, b) for g, b in zip(m.groups(), (16, 16, 8, 8)) if g)
            if code >= 0x80:
                return True
            if folds(lo or chr(code), chr(code)):
                return True
            i, prev, lo = m.end(), None if lo else chr(code), None
            continue
        if c == '\\':
            e = pat[i + 1:i + 2]
            if e and (e in WIDENING_ESCAPES or (ucp and e in UCP_ESCAPES)):
                return True
            if lo and not e.isalnum() and folds(lo, e):
                return True
            i, prev, lo = i + 2, None if lo or e.isalnum() else e, None
            continue
        if in_class:
            if c == ']':
                in_class = False
            elif c == ':' and pat[i - 1] == '[' and (ucp or pat[i + 1:i + 2] == '^'):
                return True
            elif c == '-' and prev and not lo and pat[i + 1:i + 2] not in ('', ']'):
                lo = prev
                i += 1
                continue
            elif folds(lo or c, c):
                return True
            prev, lo = None if lo else c, None
        elif c == '[':
            in_class, prev = True, None
            if pat[i + 1:i + 2] == '^':
                return True
            if pat[i + 1:i + 2] == ']':
                i += 1
        elif c == '.':
            return True
        elif c == '(':
            m = FLAGS_RE.match(pat, i)
            if m and m.group(3) == ')':
                caseless = 'i' in m.group(1) or (caseless and 'i' not in (m.group(2) or ''))
                i = m.end()
                continue
            stack.append(caseless)
            if m:
                caseless = 'i' in m.group(1) or (caseless and 'i' not in (m.group(2) or ''))
                i = m.end()
                continue
        elif c == ')':
            caseless = stack.pop() if stack else False
        elif folds(c, c):
            return True
        i += 1
    return False


def stamp(text, name):
    m = re.search(r'^#define RX_%s "([^"]*)"$' % name, text, re.M)
    return m.group(1) if m else None


def endwin_faults(text, counts, side):
    """[OPT-ENDWIN] a clamp is present iff the stamp names a window."""
    w = stamp(text, 'END_WINDOW')
    if w is None or counts['end_window_stamp'] != 1:
        return ['%s END_WINDOW stamp not exactly 1' % side]
    if (counts['end_window'] > 0) != (w != 'none'):
        return ['%s END_WINDOW stamp "%s" but %d clamp(s)' % (side, w, counts['end_window'])]
    return []


def _pcre2():
    try:
        lib = ctypes.CDLL(ctypes.util.find_library('pcre2-8') or 'libpcre2-8.so.0')
    except OSError:
        return None
    lib.pcre2_compile_8.restype = ctypes.c_void_p
    lib.pcre2_compile_8.argtypes = [ctypes.c_char_p, ctypes.c_size_t, ctypes.c_uint32,
                                    ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_size_t),
                                    ctypes.c_void_p]
    lib.pcre2_pattern_info_8.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p]
    lib.pcre2_code_free_8.argtypes = [ctypes.c_void_p]
    return lib


PCRE2 = _pcre2()


def match_empty(pat):
    """libpcre2's MATCHEMPTY: False only where it proves the pattern cannot
    match empty; None where it cannot say (no library, a pattern it refuses)."""
    if PCRE2 is None:
        return None
    raw = pat.encode('latin-1')
    err, off, val = ctypes.c_int(), ctypes.c_size_t(), ctypes.c_uint32()
    code = PCRE2.pcre2_compile_8(raw, len(raw), 0, ctypes.byref(err), ctypes.byref(off), None)
    if not code:
        return None
    rc = PCRE2.pcre2_pattern_info_8(code, 13, ctypes.byref(val))   # PCRE2_INFO_MATCHEMPTY
    PCRE2.pcre2_code_free_8(code)
    return bool(val.value) if rc == 0 else None


# ---------------------------------------------------------------------------
# One pattern.
# ---------------------------------------------------------------------------
RATED, FLAT = 'rated', 'flat'
NO_HANDOFF = ('-fno-req-handoff',)


def analyses(where):
    """The shipped rates, declared for both encodings, and uniform rates."""
    text = subprocess.run([PCREC, '--list-analysis', 'default', '--view=canonical'],
                          capture_output=True, text=True, check=True).stdout
    both = text.replace('when byte via', 'when byte,utf8 via')
    if both == text:
        die("the shipped analysis no longer declares `serves byte-rate when byte via`")
    for name, count in ((RATED, None), (FLAT, '1')):
        body = both.replace('analysis default', 'analysis ' + name)
        if count:
            body = re.sub(r'(?m)^(\s*row [0-9a-f]{2}) \d+$', r'\1 ' + count, body)
        with open(os.path.join(where, name + '.rxt'), 'w') as f:
            f.write(body)


def emit(pat, enc, where, analysis=None, extra=()):
    out = os.path.join(where, 'rx.c')
    extra = list(extra)
    if pat.startswith(DENY_TAG):
        pat, extra = pat[len(DENY_TAG):], extra + ['-fno-long-lookaround-dfa']
    if analysis:
        extra += ['--analysis', analysis, '-I', os.path.join(WORK, 'an')]
    r = subprocess.run([PCREC, '--features', 'all'] + extra +
                       ['-e', enc, '-p', 'rx', '-o', out, '--pattern', pat],
                       capture_output=True, timeout=60)
    if r.returncode != 0:
        return None
    with open(out, encoding='latin-1') as f:
        return f.read()


def compare(pat, name, tb, tu, rec):
    """One pair: (same, code lines byte, code lines utf8); faults go to rec."""
    nb, cb, sb = excise(tb, 'byte', 'byte ' + pat)
    nu, cu, su = excise(tu, 'utf8', 'utf8 ' + pat)
    rec['seen_byte'] |= sb
    rec['seen_utf8'] |= su
    for k in cb:
        rec['counts'][k] = rec['counts'].get(k, 0) + cb[k] + cu[k]
    bad = rec['bad']
    for k in ('next_pos', 'valid_upto', 'encoding', 'startpos_stamp', 'utf_check_stamp'):
        if (cb[k], cu[k]) != (1, 1):
            bad.append('%s not exactly 1 per side (byte %d, utf8 %d)' % (k, cb[k], cu[k]))
    for k in ENTRY_KEYS:
        if (cb[k] > 0) != (cu[k] > 0) and k not in ONE_SIDED:
            bad.append('asymmetric entry %s (byte %d, utf8 %d)' % (k, cb[k], cu[k]))
    if cb['advance'] != cu['advance'] and not rec['wide']:
        bad.append('asymmetric advance (byte %d, utf8 %d)' % (cb['advance'], cu['advance']))
    for side, c in (('byte', cb), ('utf8', cu)):
        if c['var_valid_call'] and not c['var_valid']:
            bad.append('%s calls var_valid but defines none' % side)
    # regions the byte backend has no text for
    for k in ('startpos_attempt', 'start_zero', 'round_up', 'callee_boundary', 'bind_checks',
              'var_valid_call'):
        if cb[k]:
            bad.append('the byte artifact carries %d %s region(s)' % (cb[k], k))
    bad += endwin_faults(tb, cb, 'byte') + endwin_faults(tu, cu, 'utf8')
    if stamp(tu, 'END_WINDOW') != 'none':
        bad.append('END_WINDOW "%s" under utf8, which declines it' % stamp(tu, 'END_WINDOW'))
    # the empty engine (a pattern proven never to match) writes no offset-0 rule
    rec['gated'] = cu['start_zero'] > 0 or stamp(tu, 'DFA_SCAN') == 'empty'
    return nb == nu, nb, nu


def check_pattern(pat):
    where = os.path.join(WORK, 'w%d' % os.getpid())
    os.makedirs(where, exist_ok=True)
    rec = {'pat': pat.replace(DENY_TAG, ''), 'kind': 'none', 'counts': {}, 'bad': [], 'pairs': [],
           'seen_byte': set(), 'seen_utf8': set(), 'vocab': set(), 'uvocab': set()}
    byte = emit(pat, 'byte', where)
    if byte is None:
        return rec
    utf8 = emit(pat, 'utf8', where)
    if utf8 is None:
        rec['kind'] = 'byte-only'
        return rec
    # [COMPOUND] a compound's parts carry their own regions; tests/compound/ G2.
    if is_compound(byte) or is_compound(utf8):
        rec['kind'] = 'compound'
        return rec
    rec['kind'] = 'pair'
    wide = rec['wide'] = widens_under_utf8(rec['pat'])
    utf8_rated = emit(pat, 'utf8', where, RATED)
    if utf8_rated is None:
        rec['bad'].append('utf8 does not compile under the shipped rates')
        return rec
    fb, fr, fu = (stamp(t, 'FINDINGS') for t in (byte, utf8_rated, utf8))
    if fb != (fr or '').replace(RATED + ':', 'default:') or fu != ('byte-rate=none' if fb else ''):
        rec['bad'].append('FINDINGS byte "%s", utf8 rated "%s", utf8 "%s": not one digest and none'
                          % (fb, fr, fu))
    if wide and (stamp(byte, 'REQ_WHY'), stamp(utf8_rated, 'REQ_WHY')) == ('emitted', 'dominated') \
            and stamp(byte, 'DFA_SCAN') == stamp(utf8_rated, 'DFA_SCAN'):
        rec['bad'].append('REQ_WHY "emitted" under byte, "dominated" under utf8, by the same scan')
    value = VALUE_RES['findings_stamp']
    pairs = [('rated', byte, utf8_rated)]
    if [ln for ln in utf8.split('\n') if not value.match(ln)] != \
            [ln for ln in utf8_rated.split('\n') if not value.match(ln)]:
        pairs.append(('unrated', emit(pat, 'byte', where, FLAT), utf8))
    for name, tb, tu in pairs:
        if tb is None:
            rec['bad'].append('byte does not compile under uniform rates')
            continue
        same, a, b = compare(rec['pat'], name, tb, tu, rec)
        rec['vocab'].update(shapes(a))
        rec['uvocab'].update(shapes(b))
        if not same and name == 'unrated' and not wide and not rec['gated']:
            # COMPARE's NONE: ask the pair again with no start handed over
            t2 = emit(pat, 'byte', where, FLAT, NO_HANDOFF), emit(pat, 'utf8', where, None, NO_HANDOFF)
            if None not in t2:
                s2, a2, b2 = compare(rec['pat'], name, *t2, rec)
                if not s2:
                    a, b = a2, b2
                elif stamp(tb, 'REQ_HANDOFF') == 'none' != stamp(tu, 'REQ_HANDOFF'):
                    name = 'nohandoff'
        p = {'name': name, 'same': same}
        rec['pairs'].append(p)
        if same or wide:
            continue
        sa, sb = shapes(a), shapes(b)
        p.update(data=sa == sb, new=sorted(set(sb) - set(sa)), lost=sorted(set(sa) - set(sb)),
                 stamps=sorted(set(filter(DEFINE_RE.match, a)) ^ set(filter(DEFINE_RE.match, b))),
                 off=off_machine(a, b) if rec['gated'] else [],
                 diff=[d for d in difflib.unified_diff(sa, sb, lineterm='', n=0)
                       if d[:3] not in ('---', '+++') and d[:2] != '@@'][:12])
    if rec['gated'] and not wide and any(not p['same'] for p in rec['pairs']):
        rec['empty'] = match_empty(rec['pat'])
    return rec


DEFINE_RE = re.compile(r'^#define RX_\w+ ')
# A COMPILER FAULT THIS CHECK FOUND (docs/dev/lanes/k50fix_report.md): under the
# start gate `$|a` loses the memchr skip that `\z|a` keeps. The gate does not
# need that: two states are kept apart by a next byte the `$` view never meets.
# Exempt BY NAME and for exactly these stamps; the caller fails when a named
# pattern no longer shows them, so the exemption goes with the fault.
GATE_LOSES_MEMCHR = ['$|a', '$|\\n']
MEMCHR_LOST = sorted('#define RX_%s "%s"' % kv for kv in (
    ('DFA_PREFILTER', 'memchr-bounded'), ('DFA_PREFILTER', 'none'), ('MEMFN_LIBC', 'memchr'), ('MEMFN_LIBC', 'none')))
DENY_TAG = "\x01deny:"      # compiled under -fno-long-lookaround-dfa
# What no corpus pattern reaches: the backward decoder, and the byte rows of the
# retried lookbehind under the denial. The seam floor names a row that loses its
# last pattern; its witness goes here. So do class ranges with an escaped end,
# which hold an `s` or a `k` (widens_under_utf8).
WITNESSES = [r'(*UCP)\b\w+\b', r'(?i)[A-\x5a]q', r'(?i)[\x72-t]q',
             DENY_TAG + '(?<=a{1,2}|b)x', DENY_TAG + '(?<!a{1,2}|b)x']


def is_compound(text):
    from compound_art import is_compound as f
    return f(text)


def main():
    pats = [base64.b64decode(ln).decode('latin-1') for ln in open(PATTERNS) if ln.strip()]
    pats = list(dict.fromkeys(pats + WITNESSES))
    os.makedirs(os.path.join(WORK, 'an'), exist_ok=True)
    analyses(os.path.join(WORK, 'an'))
    # an executor, not multiprocessing.Pool, which waits for ever on a worker that died
    with ProcessPoolExecutor(int(PROCS), multiprocessing.get_context('fork')) as pool:
        recs = list(pool.map(check_pattern, pats, chunksize=8))
    report(recs)


def report(recs):
    n = dict.fromkeys(('PATTERNS', 'BYTEONLY', 'COMPOUND', 'STRICT', 'WIDENS', 'WIDENS_DIFFER',
                       'RATED', 'UNRATED', 'NOHANDOFF', 'GATE_DATA', 'GATE_FORM', 'FAULT',
                       'STRICT_BAD', 'GATE_BAD', 'NO_ORACLE', 'MEMCHR_LOST'), 0)
    print('ORACLE=%d' % (PCRE2 is not None))
    vocab, uvocab, seen, counts, finds = set(), set(), {'byte': set(), 'utf8': set()}, {}, []
    for r in recs:
        vocab |= r['vocab']
        uvocab |= r['uvocab']
        seen['byte'] |= r['seen_byte']
        seen['utf8'] |= r['seen_utf8']
        for k, v in r['counts'].items():
            counts[k] = counts.get(k, 0) + v
    for r in recs:
        n['BYTEONLY'] += r['kind'] == 'byte-only'
        n['COMPOUND'] += r['kind'] == 'compound'
        if r['kind'] != 'pair':
            continue
        n['PATTERNS'] += 1
        n['WIDENS' if r['wide'] else 'STRICT'] += 1
        if r['bad']:
            n['FAULT'] += 1
            finds.append('fault pat=[%s]: %s' % (r['pat'], '; '.join(r['bad'])))
        for p in r['pairs']:
            name = p['name']
            n['RATED' if name == 'rated' else 'UNRATED'] += 1
            if r['wide']:
                n['WIDENS_DIFFER'] += not p['same']
            if p['same'] or r['wide']:
                continue
            alien = [ln for ln in p['new'] if ln not in vocab]
            if name == 'nohandoff' and not alien:
                n['NOHANDOFF'] += 1
                continue
            if not r['gated']:
                n['STRICT_BAD'] += 1
                finds.append('strict pat=[%s] (%s): %s' % (r['pat'], name, ' | '.join(p['diff']) or 'numbers'))
                continue
            if r['empty'] is None:
                n['NO_ORACLE'] += 1
            if r['pat'] in GATE_LOSES_MEMCHR and p['stamps'] == MEMCHR_LOST:
                n['MEMCHR_LOST'] += 1
                p['stamps'] = []
            why = [(alien, 'no byte artifact emits: '),
                   ([ln for ln in p['lost'] if ln not in uvocab], 'no utf8 artifact emits: '),
                   (p['off'], "a number that is not the machine's moved: "),
                   (p['stamps'], 'the stamps differ: '),
                   (['libpcre2'] if r['empty'] is False else [], 'it cannot match empty, says ')]
            why = [text + ' | '.join(what[:4]) for what, text in why if what]
            if why:
                n['GATE_BAD'] += 1
                finds.append('gate pat=[%s] (%s): %s' % (r['pat'], name, '; '.join(why)))
            n['GATE_DATA' if p['data'] else 'GATE_FORM'] += 1
    for k, v in n.items():
        print('%s=%d' % (k, v))
    print('VOCAB=%d' % len(vocab))
    print('MEMCHR_NAMED=%d' % len(GATE_LOSES_MEMCHR))
    # the derived floor: every (backend, row) reached on its own side, a row
    # recognised by a symbol no other row of its backend defines
    reached = 0
    for r in ROWS:
        others = {s for o in ROWS if o is not r and o['backend'] == r['backend'] for s in o['syms']}
        if (set(r['syms']) - others or set(r['syms'])) & seen[r['backend']]:
            reached += 1
        else:
            print('ROWMISS %s %s %s' % (r['backend'], r['id'], ' '.join(r['syms'])))
    print('ENTRYROWS=%d' % len(ROWS))
    print('REACHED=%d' % reached)
    for k in tuple(ENTRY_KEYS) + REGIONS:
        print('EXCISED %s=%d' % (k, counts.get(k, 0)))
    for f in finds:
        print('FINDING ' + f)


if __name__ == '__main__':
    main()
