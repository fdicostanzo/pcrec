/* fold.c — THE ASCII CASE-FOLD PARTITION, as one object ([M6.5.2], D23).
 *
 * WHY IT EXISTS AT ALL, and it is not tidiness. Until this module, pcrec's
 * caseless fold had exactly one consumer: `cls_casefold` in src/parse/parse.c,
 * which WIDENS a 32-byte class bitmap at parse time so the emitted matcher has
 * no flag, no branch and no `tolower()` in it (D23's rule that an option
 * compiles away). A CASELESS BACKREFERENCE cannot fold at parse time — its
 * operand is subject text nobody has seen yet — so the fold has to exist a
 * second time, in the ENCODING RESIDUAL entry `$_span_match_caseless`
 * (src/enc/enc_byte.c), which is TEXT compiled by someone else's toolchain.
 *
 * TWO SPELLINGS OF ONE FACT WITH NOTHING BETWEEN THEM is the shape this
 * project keeps cataloguing, and R32 E8 named it here: the first draft said
 * the module would "reuse the same table as `\b`", which is not available —
 * `cls_casefold` is a bitmap WIDENER, not a byte-to-byte map, and nothing in
 * src/enc/ can call a `static` function in src/parse anyway.
 *
 * SO THE FOLD BECOMES A TABLE, and the table is what the AGREEMENT CHECK reads.
 * `cls_casefold` derives its widening from it (so the parse-time fold IS this
 * table by construction), and `tests/backrefs/fold_agreement_check.c` walks all
 * 65,536 byte pairs asserting that the SHIPPED residual entry — compiled out of
 * an artifact pcrec actually emitted, not out of this file — induces exactly
 * the partition this table does. That is a control with two independent
 * sources, which is the only kind this project counts. Sabotage row S116
 * moves the residual's fold by one byte and the check goes red.
 *
 * WHAT IS IN IT — MEASURED, not assumed (backrefs_design.md §4.1, axis A over
 * all 256 bytes against libpcre2 10.46's 8-bit NON-UTF build): a caseless
 * backreference compare folds EXACTLY the 52 ASCII letters, each with exactly
 * one partner, and NO non-ASCII byte folds at all — 0xB5, 0xDF and 0xFF do
 * not. Axis A' re-measured the same 256 bytes against the SHIPPED compiler's
 * class fold and found ZERO disagreements, so this table is pcrec's existing
 * behaviour written down rather than a new decision.
 *
 * ASCII-ONLY IS DELIBERATE and D23's scope note says why: in the C locale
 * bytes >= 0x80 have no case. A `tolower()` in the emitted artifact would be
 * LOCALE-DEPENDENT at the CALLER's run time, in a locale pcrec does not
 * control, and an artifact whose answers change with `setlocale` is not the
 * self-contained matcher APPROACH promises. UTF-8's fold is a different
 * question with a different answer (one-to-many foldings, partners of
 * different byte lengths) and belongs to M5's backend, whose residual entry
 * replaces the byte one's body without the emitter changing a character.
 *
 * [M5.0 stage 4] THE FILE NOW HOLDS TWO FOLDS, AND THE SECOND ONE IS WHY THE
 * FIRST ONE'S SHAPE SURVIVED. DD-1 (`utf8_design.md` §4) adds Unicode default
 * SIMPLE case folding for the `utf8` encoding; it does NOT widen this table,
 * and the paragraph above is the reason — libpcre2's 8-bit non-UTF build folds
 * 0xE9 to nothing, so `byte` and `utf8` genuinely disagree about Latin-1 and
 * neither fold is the other's restriction. Both are published as `PcrecFold`
 * objects (internal.h), the ENCODING names which one it uses, and
 * `cls_casefold` has no encoding test in it. The measured claim that ties them
 * — the Unicode relation restricted to ASCII is exactly this table's 26 pairs
 * — is asserted by `tests/backrefs/fold_agreement_check.c` rather than assumed
 * here, because it is a fact about a vendored file that a version bump can
 * move, and a version bump must not move `byte`'s answers silently. */

#include "core/internal.h"

/* `pcrec_ascii_fold[c]` is c's CASE PARTNER — the other member of its fold
 * class — or c itself when it has none. A PARTNER map rather than a
 * representative map because that is the form both consumers want: the class
 * widener sets the partner's bit, and an equality test is
 * `x == y || pcrec_ascii_fold[x] == y`.
 *
 * Written out rather than computed in a loop, because a table someone can READ
 * is the point: the check that matters is against the EMITTED residual, and a
 * generator here would be a third spelling to keep in step. */
const unsigned char pcrec_ascii_fold[256] = {
    0x00,0x01,0x02,0x03,0x04,0x05,0x06,0x07,0x08,0x09,0x0a,0x0b,0x0c,0x0d,0x0e,0x0f,
    0x10,0x11,0x12,0x13,0x14,0x15,0x16,0x17,0x18,0x19,0x1a,0x1b,0x1c,0x1d,0x1e,0x1f,
    0x20,0x21,0x22,0x23,0x24,0x25,0x26,0x27,0x28,0x29,0x2a,0x2b,0x2c,0x2d,0x2e,0x2f,
    0x30,0x31,0x32,0x33,0x34,0x35,0x36,0x37,0x38,0x39,0x3a,0x3b,0x3c,0x3d,0x3e,0x3f,
    /* 0x40..0x5f: '@' then 'A'..'Z' fold to 'a'..'z', then '[' .. '_' */
    0x40,0x61,0x62,0x63,0x64,0x65,0x66,0x67,0x68,0x69,0x6a,0x6b,0x6c,0x6d,0x6e,0x6f,
    0x70,0x71,0x72,0x73,0x74,0x75,0x76,0x77,0x78,0x79,0x7a,0x5b,0x5c,0x5d,0x5e,0x5f,
    /* 0x60..0x7f: '`' then 'a'..'z' fold to 'A'..'Z', then '{' .. DEL */
    0x60,0x41,0x42,0x43,0x44,0x45,0x46,0x47,0x48,0x49,0x4a,0x4b,0x4c,0x4d,0x4e,0x4f,
    0x50,0x51,0x52,0x53,0x54,0x55,0x56,0x57,0x58,0x59,0x5a,0x7b,0x7c,0x7d,0x7e,0x7f,
    /* 0x80..0xff: no byte >= 0x80 has a case in the C locale (D23), and
     * libpcre2's 8-bit non-UTF build folds none of them — MEASURED. */
    0x80,0x81,0x82,0x83,0x84,0x85,0x86,0x87,0x88,0x89,0x8a,0x8b,0x8c,0x8d,0x8e,0x8f,
    0x90,0x91,0x92,0x93,0x94,0x95,0x96,0x97,0x98,0x99,0x9a,0x9b,0x9c,0x9d,0x9e,0x9f,
    0xa0,0xa1,0xa2,0xa3,0xa4,0xa5,0xa6,0xa7,0xa8,0xa9,0xaa,0xab,0xac,0xad,0xae,0xaf,
    0xb0,0xb1,0xb2,0xb3,0xb4,0xb5,0xb6,0xb7,0xb8,0xb9,0xba,0xbb,0xbc,0xbd,0xbe,0xbf,
    0xc0,0xc1,0xc2,0xc3,0xc4,0xc5,0xc6,0xc7,0xc8,0xc9,0xca,0xcb,0xcc,0xcd,0xce,0xcf,
    0xd0,0xd1,0xd2,0xd3,0xd4,0xd5,0xd6,0xd7,0xd8,0xd9,0xda,0xdb,0xdc,0xdd,0xde,0xdf,
    0xe0,0xe1,0xe2,0xe3,0xe4,0xe5,0xe6,0xe7,0xe8,0xe9,0xea,0xeb,0xec,0xed,0xee,0xef,
    0xf0,0xf1,0xf2,0xf3,0xf4,0xf5,0xf6,0xf7,0xf8,0xf9,0xfa,0xfb,0xfc,0xfd,0xfe,0xff
};

/* ---- [M5.0 stage 4] the two folds as PcrecFold objects ------------------ */

#include "fold_tables.inc"      /* GENERATED: pcrec_ucd_fold_links */

/* THE WALK IS OVER THE RELATION, NOT OVER THE SET, in both instances, and
 * that is the property the `partners` contract states rather than an
 * optimisation either one chose. The alternative — iterate the set's members
 * and look each up — is O(|set|) on a set that can hold 1.1M code points
 * (`(?i)[\x{0}-\x{10FFFF}]` is a legal pattern), while the relation's domain
 * is 52 entries here and 2,938 there whatever the pattern says. It is also
 * what the pre-stage-4 spelling of `cls_casefold` already did, so the byte
 * arm below is that loop moved, not rewritten. The two walks over the Unicode
 * links visit only the links inside the set's intervals (`fold_link_in`): a
 * caseless literal is a set of one, and probing all 2,938 for each was most
 * of what a caseless word cost to parse. */

static void ascii_partners(const PcrecCpSet *in, PcrecCpSet *out)
{
    for (unsigned c = 0; c < 256; c++)
        if (pcrec_ascii_fold[c] != c && pcrec_cpset_has(in, c))
            pcrec_cpset_add(out, pcrec_ascii_fold[c], pcrec_ascii_fold[c]);
}

#define FOLD_NLINKS (sizeof pcrec_ucd_fold_links / sizeof *pcrec_ucd_fold_links)

/* The index of the first fold link at or above `cp`, or FOLD_NLINKS. Binary
 * search: the generator emits the links sorted by `cp` and nothing else may
 * write them. */
static size_t fold_link_first(unsigned cp)
{
    size_t lo = 0, hi = FOLD_NLINKS;
    while (lo < hi) {
        size_t mid = lo + (hi - lo) / 2;
        if (pcrec_ucd_fold_links[mid].cp < cp) lo = mid + 1;
        else hi = mid;
    }
    return lo;
}

/* `cp`'s next fold-class member, or `cp` when it has none. */
static unsigned ucd_fold_next(unsigned cp)
{
    size_t i = fold_link_first(cp);
    return i < FOLD_NLINKS && pcrec_ucd_fold_links[i].cp == cp
               ? pcrec_ucd_fold_links[i].next : cp;
}

/* The first link at or after `i` whose code point is in `in`, or FOLD_NLINKS.
 * `*k` is the caller's interval cursor, 0 to start. Both lists are sorted, so
 * a walk by this function visits the members' links in ascending order and
 * searches once per interval: a one-letter set costs one search, not a probe
 * of every link. */
static size_t fold_link_in(const PcrecCpSet *in, int *k, size_t i)
{
    for (; *k < in->n && i < FOLD_NLINKS; ++*k) {
        pcrec_cpset_visit(in);              /* one link looked at */
        if (pcrec_ucd_fold_links[i].cp < in->iv[*k].lo)
            i = fold_link_first(in->iv[*k].lo);
        if (i < FOLD_NLINKS && pcrec_ucd_fold_links[i].cp <= in->iv[*k].hi) return i;
    }
    return FOLD_NLINKS;
}

/* The Unicode fold relation's partner function: for each fold-link table entry
 * present in `in`, walks its orbit (bounded by PCREC_FOLD_MAX_ORBIT, matching
 * the table generator's own promise) adding every OTHER member of the cycle to
 * `out` -- see the comment above for why this walks the relation's domain
 * rather than the set's members. */
static void ucd_partners(const PcrecCpSet *in, PcrecCpSet *out)
{
    int k = 0;
    for (size_t i = 0; (i = fold_link_in(in, &k, i)) < FOLD_NLINKS; i++) {
        unsigned cp = pcrec_ucd_fold_links[i].cp, m;
        int guard = 0;
        /* Walk the cycle back to `cp`, adding every OTHER member. The bound is
         * belt to the generator's braces: it asserts no class exceeds
         * PCREC_FOLD_MAX_ORBIT, and a cycle that did not close would otherwise
         * be an infinite loop inside a library rather than a diagnosed one. */
        for (m = pcrec_ucd_fold_links[i].next;
             m != cp && guard < PCREC_FOLD_MAX_ORBIT;
             m = ucd_fold_next(m), guard++)
            pcrec_cpset_add(out, m, m);
    }
}

/* [UCP] The Unicode simple fold RESTRICTED to pairs whose both members are
 * Latin-1 (<= 0xFF): PCRE2_UCP without PCRE2_UTF (ucp_design.md §1.5, [S]
 * §B.3) — the 26 ASCII pairs plus the 30 of U+00C0..U+00DE / U+00E0..U+00FE.
 * DERIVED from `ucd_partners`' own table rather than listed, so the byte tier
 * cannot disagree with the utf8 fold about a pair both can see; a member
 * whose only partners are outside Latin-1 (µ, ÿ, ß) folds to nothing. */
static void latin1_partners(const PcrecCpSet *in, PcrecCpSet *out)
{
    int k = 0;
    for (size_t i = 0; (i = fold_link_in(in, &k, i)) < FOLD_NLINKS; i++) {
        unsigned cp = pcrec_ucd_fold_links[i].cp, m;
        int guard = 0;
        if (cp > 0xFFu) break;
        for (m = pcrec_ucd_fold_links[i].next;
             m != cp && guard < PCREC_FOLD_MAX_ORBIT;
             m = ucd_fold_next(m), guard++)
            if (m <= 0xFFu) pcrec_cpset_add(out, m, m);
    }
}

/* [K94] THE LATIN-1 FOLD AS A REPRESENTATIVE MAP, for the one consumer that
 * folds SUBJECT text at match time: the byte backend's UCP caseless span
 * compare. `c`'s fold class restricted to Latin-1, named by its least member
 * (c itself when the restriction is a singleton: µ, ß, ÿ). Two bytes are
 * caselessly equal under `latin1_partners` exactly when their
 * representatives are equal, and it walks the SAME links, so the match-time
 * fold cannot disagree with the class fold about a pair either can see. */
unsigned pcrec_fold_latin1_rep(unsigned c)
{
    unsigned rep = c, m;
    int guard = 0;
    for (m = ucd_fold_next(c); m != c && guard < PCREC_FOLD_MAX_ORBIT;
         m = ucd_fold_next(m), guard++)
        if (m <= 0xFFu && m < rep) rep = m;
    return rep;
}

const PcrecFold pcrec_fold_ascii      = { "ascii", ascii_partners };
const PcrecFold pcrec_fold_ucd_simple = { "ucd-simple", ucd_partners };
const PcrecFold pcrec_fold_latin1     = { "latin1", latin1_partners };
