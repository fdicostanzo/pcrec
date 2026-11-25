/* SPDX-License-Identifier: 0BSD
 * Provenance: original pcrec-memory-functions text (memfn/PROVENANCE.md).
 *
 * memfn/src/kit_pos.c — THE POSITION QUESTIONS (ARV-5, ARV-16): a 256-bit position set's membership, count, first member, shape, members and fullness, its spelling class, the mass of a position multiset (kit_mass, from presence.c), the run member pick (kit_run_member) and the run set and its test (kit_run_set, kit_run_at).
 */
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "kit.h"

int kit_pos_in(const uint8_t s[32], unsigned b) { return s[b >> 3] >> (b & 7) & 1; }

unsigned kit_pos_count(const uint8_t s[32])
{
    unsigned n = 0;
    for (unsigned i = 0; i < 32; i++) n += (unsigned)__builtin_popcount(s[i]);
    return n;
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

/* The least member of the position, or -1 for the empty one (kit.h). */
int kit_pos_first(const uint8_t s[32])
{
    for (unsigned b = 0; b < 256; b++)
        if (kit_pos_in(s, b)) return (int)b;
    return -1;
}
