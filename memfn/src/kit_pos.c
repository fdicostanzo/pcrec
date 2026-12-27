/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/kit_pos.c — THE POSITION QUESTIONS (ARV-5, ARV-16): a 256-bit position set's membership, count, first member, shape, members, fullness and maximal ranges (kit_pos_ranges, R-64 U1), its spelling class, the mass of a position multiset (kit_mass, from presence.c), the price of a search for one position (kit_find_cost), the run member pick (kit_run_member) and the run set and its test (kit_run_set, kit_run_at).
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"

int kit_pos_in(const uint8_t s[32], unsigned b) { return s[b >> 3] >> (b & 7) & 1; }

unsigned kit_pos_count(const uint8_t s[32])
{
    unsigned long long w[4];
    memcpy(w, s, sizeof w);             /* every pick asks this of every position */
    return (unsigned)(__builtin_popcountll(w[0]) + __builtin_popcountll(w[1]) +
                      __builtin_popcountll(w[2]) + __builtin_popcountll(w[3]));
}

/* 1: one member (*a); 2: a two-member cube, members *a < *b differing in one
 * bit; 0: neither. */
int kit_pos_shape(const uint8_t s[32], int *a, int *b)
{
    int m[3], k = 0;
    for (unsigned x = 0; x < 256 && k < 3; x++)
        if (kit_pos_in(s, x)) m[k++] = (int)x;
    if (k == 1) { *a = m[0]; *b = -1; return 1; }
    if (k == 2 && __builtin_popcount((unsigned)(m[0] ^ m[1])) == 1) {
        *a = m[0]; *b = m[1];
        return 2;
    }
    return 0;
}

/* THE ONE SPELLING ACCESSOR (kit.h): the position's class by shape(). */
kit_pos_class kit_pos_class_of(const uint8_t set[32])
{
    int a, b;
    switch (kit_pos_shape(set, &a, &b)) {
    case 1:  return KIT_POS_ONE;
    case 2:  return KIT_POS_CUBE;
    default: return KIT_POS_WIDE;
    }
}

/* 1 iff the position has a (T, K) spelling: one member or a cube (kit.h). */
int kit_pos_spelled(const uint8_t set[32])
{
    return kit_pos_class_of(set) != KIT_POS_WIDE;
}

/* The two members of a two-byte set, ascending (any two: PAIR's stop). */
void kit_pos_two(const uint8_t s[32], int m[2])
{
    int k = 0;
    for (unsigned x = 0; x < 256 && k < 2; x++)
        if (kit_pos_in(s, x)) m[k++] = (int)x;
}

int kit_pos_full(const uint8_t s[32])
{
    for (unsigned i = 0; i < 32; i++) if (s[i] != 0xFF) return 0;
    return 1;
}

/* kit.h: THE SET'S RANGES, ascending, the true count. */
unsigned kit_pos_ranges(const uint8_t set[32], uint8_t lo[], uint8_t hi[], unsigned max)
{
    unsigned n = 0;
    for (unsigned a = 0; a < 256; a++) {
        if (!kit_pos_in(set, a)) continue;
        unsigned z = a;
        while (z + 1 < 256 && kit_pos_in(set, z + 1)) z++;
        if (n < max) {
            lo[n] = (uint8_t)a;
            hi[n] = (uint8_t)z;
        }
        n++;
        a = z;
    }
    return n;
}

/* The least member of the position, or -1 for the empty one (kit.h). */
int kit_pos_first(const uint8_t s[32])
{
    for (unsigned b = 0; b < 256; b++)
        if (kit_pos_in(s, b)) return (int)b;
    return -1;
}
/* PRECONDITION: row `tie` (T_MASS_STRETCH at both callers today, kit_run_decide
 * and the verify-NO member; the argument lets a lever move one without the
 * other) is a STRICT
 * order over positions (HIGHER or LOWER) that is invariant under translation: the `after` walk skips every
 * equal-cost position the row does not rank after `after`, so a row answering
 * 0 (EXCHANGE, PARKED, RESEED) would skip them all and the walk would end at
 * pos -1 early. The caller refuses a -1 where it expected a position
 * (translate's ranking does). Positions are keyed by their index j in the
 * run, a translation of a_mass_choose's offsets; the answers agree because
 * the row is such an order. */
kit_member kit_run_member(const uint32_t *rate, kit_pos_at *at, const void *src, unsigned n,
                          kit_cand cand, const kit_member *after, int tie, int price)
{
    kit_pick b = KIT_PICK_NONE;
    for (unsigned j = 0; j < n; j++) {
        uint8_t buf[32];
        const uint8_t *set = at(src, j, buf);
        if (cand == KIT_CAND_EXACT ? kit_pos_count(set) != 1 : !kit_pos_spelled(set)) continue;
        kit_pick c = { (int)j, (int32_t)j, kit_find_cost(rate, set, price) };
        if (after && !kit_pick_takes(&c, after->cost, tie, after->pos))
            continue;                   /* ranked at or before `after` */
        if (kit_pick_takes(&b, c.v, tie, (int32_t)j)) b = c;
    }
    return (kit_member){ b.pos, (uint32_t)b.v };
}


/* THE MASS of a position multiset: the summed byte rates of every member
 * byte of every listed position, a byte repeated across positions counted at
 * each (a run window's `zzzzzzz~J` sums z seven times; a union set would
 * count it once and move the window). `cap` KIT_MASS_CAP caps the sum at 1e6
 * (pcrec_find_set_mass's arithmetic), KIT_MASS_SUM leaves it (PICK's
 * position mass, pcrec_find_pick / run_rank). The sets are positions, never
 * cubes (D187): normal form is a CHECKED fact at the input boundary
 * (kit_presence_check refuses a presence run byte outside its mask), so a
 * run's set and the cube pcrec meant are the same bytes.
 *
 * THE NONE ROW (span_pick.md rev 5.2 [rev5.1 R2], D186 add. 2): with no rates
 * handed, the mass is the uniform rate's over the multiset's member count k,
 * floor(k x 1e6 / 256), taken ONCE over the whole count (16 bytes: 62,500,
 * not 16 x 3,906 = 62,496); so the rules rank by member count and their own
 * tie rows break an equal count. Its density readers (HORS_MIN, MARGIN) are
 * the named exception (span_pick.md §The tables), and so is P2's dominance
 * compare (kit_pres_picks): it reads the raw rate table, so under NONE it
 * answers "not dominated" where this row's equal counts would answer yes. */
uint32_t kit_mass(const uint32_t *rate, const uint8_t *set, unsigned n, kit_mass_cap cap)
{
    unsigned long long m = 0, k = 0;
    for (unsigned i = 0; i < n; i++, set += 32)
        for (unsigned j = 0; j < 32; j++)
            for (unsigned v = set[j]; v; v &= v - 1) {
                k++;
                if (rate) m += rate[8 * j + (unsigned)__builtin_ctz(v)];
            }
    uint32_t t = rate ? (uint32_t)m : (uint32_t)(k * 1000000u / 256u);
    return cap == KIT_MASS_CAP && t > 1000000u ? 1000000u : t;
}

/* THE PRICE'S NUMBERS, their one home, in ten-millionths of a CPU cycle a byte
 * of text (so a hit's share in ppm times 199 is 19.9 cycles times the share).
 * MEASURED 2026-12-24 on the dev box (Ryzen 7 7700X, gcc 15.2 -O2, glibc
 * memchr): cycles:u over the 522 programs of PAIR's 261 timed cells, a least
 * squares fit (docs/dev/lanes/pairwhy_evidence/price.py; pairwhy_report.md "A
 * price that would have ranked them"; the owner's ruling D221 addendum 3). The
 * walk's number rests on three cells of one pattern whose set is rare, and
 * says no more than "about one cycle a byte"; a hit of it was not separable
 * and takes the pair's. Not in it: what starting a search costs, and a search
 * that ends at its first hit. */
enum {
    PRICE_STREAM   = 410000,    /* one memchr passing over one byte: 0.041   */
    PRICE_WALK     = 11000000,  /* the table walk over one byte: 1.1         */
    PRICE_HIT_ONE  = 199,       /* one hit of a one-byte search: 19.9        */
    PRICE_HIT_MORE = 248        /* one hit of a pair's, or of a walk: 24.8   */
};

/* What a search costs for a position of `members` bytes that together make up
 * `ppm` millionths of the text (memfn.h): in cycles at MF_PRICE_CYCLES, else
 * the share itself. Saturates, so an order at the top is a tie and never a
 * wrap. */
uint32_t mf_search_cost(int price, uint32_t ppm, unsigned members)
{
    if (price != MF_PRICE_CYCLES) return ppm;
    uint64_t c = members <= 1 ? PRICE_STREAM + (uint64_t)ppm * PRICE_HIT_ONE
                              : (members == 2 ? 2 * PRICE_STREAM : PRICE_WALK) +
                                    (uint64_t)ppm * PRICE_HIT_MORE;
    return c > UINT32_MAX ? UINT32_MAX : (uint32_t)c;
}

/* The cost of a search for the one position `set` at `price` (kit.h). */
uint32_t kit_find_cost(const uint32_t *rate, const uint8_t set[32], int price)
{
    return mf_search_cost(price, kit_mass(rate, set, 1, KIT_MASS_SUM), kit_pos_count(set));
}

int mf_search_price(const char *opts)
{
    return kit_opt_denied(opts, "pair-price") ? MF_PRICE_RATE : MF_PRICE_CYCLES;
}

int kit_find_price(const mf_site *s)
{
    return mf_search_price(s->opts);
}

void kit_run_set(const mf_term *t, unsigned j, uint8_t set[32])
{
    unsigned mask = t->mask ? t->mask[j] : 0xFFu;
    memset(set, 0, 32);
    for (unsigned b = 0; b < 256; b++)
        if ((b & mask) == t->run[j]) set[b >> 3] |= (uint8_t)(1u << (b & 7));
}

/* The run member's reader of a RUN term (`src`): position j as its set. */
const uint8_t *kit_run_at(const void *src, unsigned j, uint8_t buf[32])
{
    kit_run_set(src, j, buf);
    return buf;
}
