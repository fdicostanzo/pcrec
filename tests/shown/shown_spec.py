"""Shared row expansion for tests/shown/*.gen.py (run by tests/lib/p2gen.py).

A row is (pattern, FRAG, NEAR[, opts]): FRAG matches the pattern, NEAR nearly
does. Every row becomes a byte block and a utf8 block, each with: FRAG in the
middle of a text, the same beside 2-, 3- and 4-byte characters, NEAR, the empty
text, and a global (find-all) count over several FRAGs. libpcre2 answers all of
it (p2gen.py). opts: pre/post (text around FRAG; '' for an anchored pattern),
sep (between the FRAGs of the count), f (features), more (extra subjects),
mg (extra count subjects), orc (tests/lib/p2gen.py's, with `enc` naming the
only encoding it applies to), b (a FRAG in Latin-1 letters, added to the byte block
where the utf8 FRAG's bytes are not letters), enc (encodings), c (comment),
empty (the pattern can match nothing: p2gen.py cannot count those in utf8)."""


def blocks(rows, feat=None):
    out = []
    for row in rows:
        p, frag, near = row[:3]
        o = row[3] if len(row) > 3 else {}
        pre, post = o.get('pre', '-- '), o.get('post', ' --')
        sep = o.get('sep', ' ; ')
        wide = ('é€\U0001F600 ' if pre else '') + frag + (' é€\U0001F600' if post else '')
        subs = [pre + frag + post, wide, near, ''] + o.get('more', [])
        mg = [sep.join([frag] * 3)] + o.get('mg', [])
        for enc in o.get('enc', (None, 'utf8')):
            s, m = subs, mg
            if enc is None and 'b' in o:
                lf = o['b'].encode('latin-1')
                s = subs + [pre.encode() + lf + post.encode()]
                m = mg + [sep.encode().join([lf] * 3)]
            if enc and o.get('empty'):
                m = []
            orc = o.get('orc', {})
            out.append(dict(orc=orc if orc.get('enc', enc) == enc else {}, c=o.get('c', ''), p=p, e=enc, f=o.get('f', feat), s=s, mg=m,
                            # python re (verify_rxt.py) reads a subject as Latin-1: it cannot check utf8 blocks,
                            # non-ASCII patterns, or (po) a row where its wider \w differs from PCRE2's
                            po=int(enc == 'utf8' or not p.isascii() or o.get('po', 0))))
    return out
