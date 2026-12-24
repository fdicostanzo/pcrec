/* tests/memfn/mass_check.c -- span_pick units 1b and 1c (lanes sp1b, sp1c): the
 * GOLDEN VALUES of the kit's one mass primitive, `kit_mass`, its one
 * run-position-to-set conversion `kit_run_set` and the run member
 * `kit_run_member` (memfn/src/presence.c, window.c; span_pick.md rev 5.2
 * §Staging, units 1b and 1c), and the NORMAL FORM refusal at the kit's input
 * boundary they rely on (kit_presence_check, D187).
 *
 *   masschk            one `ok   <case>` or `FAIL: <case>: got G, want W` line
 *                      per check, then `checks passed: N` / `checks failed: M`;
 *                      exit 1 on any failure.
 *
 * Run by tests/memfn/run_finder.sh (`make test-memfn-finder`), which floors the
 * passed count. White-box (it includes the kit's internal header, as
 * proven_check.c does): these entries are internal to the kit.
 *
 * What it holds:
 *   NONE  the declared NONE row (no rates): floor(k x 1e6 / 256) over the
 *         multiset's member count k, taken ONCE (k = 1, 3, 6, 16, 256; 16
 *         one-byte positions are 62,500, not 16 x 3,906 = 62,496);
 *   MULTI a byte repeated across positions is counted at each (`zzzzzzz~J`'s
 *         window), under NONE and under rates: a set-shaped primitive (the
 *         union of the positions) reads less;
 *   CAP   capped (KIT_MASS_CAP, 1e6) vs uncapped (KIT_MASS_SUM), under rates
 *         and under NONE past 256 members; and the cap taken once over the
 *         TOTAL of two or more rated positions;
 *   RUN   kit_run_set: a run position's set is {x : (x & mask) == run}, a
 *         byte outside its mask the EMPTY set (the vocabulary's formula, never
 *         the cube run | f);
 *   MEMBER kit_run_member: the least mass, ties to the HIGHER position
 *         (T_MASS_STRETCH), `exact` keeping one-member positions only, and
 *         `after` walking the whole order (translate's ranking);
 *   PRICE kit_find_cost: the mass times the member count at price 2, the mass
 *         at price 1; the member order and the run decision's walk at both;
 *         kit_find_price's switch and mf_search_price's (the host's reading);
 *   NORMAL kit_presence_check refuses a presence RUN byte outside its mask and
 *         accepts the same span in normal form (its control: the refusal is
 *         not firing on every run).
 *
 * THE CONTROL. Every expected value is a LITERAL derived by hand in its
 * comment from the rate tables' formulas below (rate1[b] = 1000 + b, rate2[b]
 * = 5000, rate3[b] = 1 for b < 2, else 1000 + b), never computed here and never through another kit function. */
#include <stdio.h>
#include <string.h>

#include "../../memfn/src/kit.h"

static int passed, failed;
static uint32_t rate1[256], rate2[256], rate3[256];

static void expect(const char *name, uint32_t got, uint32_t want)
{
    if (got == want) {
        printf("ok   %s\n", name);
        passed++;
    } else {
        printf("FAIL: %s: got %u, want %u\n", name, got, want);
        failed++;
    }
}

/* A set position over `members` (its bitset is the input, not the oracle). */
static void set_of(uint8_t set[32], const char *members)
{
    memset(set, 0, 32);
    for (; *members; members++)
        set[(unsigned char)*members >> 3] |= (uint8_t)(1u << ((unsigned char)*members & 7));
}

/* A set position over the bytes lo..hi. */
static void range_of(uint8_t set[32], unsigned lo, unsigned hi)
{
    memset(set, 0, 32);
    for (unsigned b = lo; b <= hi; b++) set[b >> 3] |= (uint8_t)(1u << (b & 7));
}

/* A one-byte position. */
static void byte_of(uint8_t set[32], unsigned b)
{
    range_of(set, b, b);
}

/* The run member's reader of consecutive sets (as window.c's). */
static const uint8_t *sets_at(const void *src, unsigned j, uint8_t buf[32])
{
    (void)buf;
    return (const uint8_t *)src + 32u * j;
}

int main(void)
{
    for (unsigned b = 0; b < 256; b++) {
        rate1[b] = 1000u + b;
        rate2[b] = 5000u;
        rate3[b] = b < 2 ? 1u : 1000u + b;
    }
    uint8_t abc[32], all[32];
    set_of(abc, "abc");
    memset(all, 0xFF, 32);
    uint8_t p[16][32];

    /* ---- NONE: floor(k x 1e6 / 256) ------------------------------------- */
    byte_of(p[0], 'A');                                 /* k = 1: 1e6/256 = 3906.25 */
    expect("NONE k=1 (one byte)", kit_mass(NULL, p[0], 1, KIT_MASS_SUM), 3906);
    memcpy(p[0], abc, 32);                              /* k = 3: 3e6/256 = 11718.75 */
    expect("NONE k=3 (a set of 3)", kit_mass(NULL, p[0], 1, KIT_MASS_SUM), 11718);
    range_of(p[0], 0x40, 0x41);                         /* 2 */
    range_of(p[1], 0x10, 0x13);                         /* 4 */
    expect("NONE k=6 (two sets, 2 + 4)", kit_mass(NULL, p[0], 2, KIT_MASS_SUM), 23437); /* 23437.5 */
    range_of(p[0], 0x30, 0x3F);                         /* 16 */
    expect("NONE k=16 (one set of 16)", kit_mass(NULL, p[0], 1, KIT_MASS_SUM), 62500);
    for (unsigned i = 0; i < 16; i++) byte_of(p[i], 0x30 + i);
    expect("NONE k=16 (16 one-byte positions: once, not 16 x 3906)",
           kit_mass(NULL, p[0], 16, KIT_MASS_SUM), 62500);
    memcpy(p[0], all, 32);                              /* k = 256: 1e6 exactly */
    expect("NONE k=256 (the full set)", kit_mass(NULL, p[0], 1, KIT_MASS_SUM), 1000000);
    expect("NONE k=256 (the full set, capped)", kit_mass(NULL, p[0], 1, KIT_MASS_CAP), 1000000);

    /* ---- MULTI: a repeated byte counted per position -------------------- */
    for (unsigned i = 0; i < 7; i++) byte_of(p[i], 'z');
    byte_of(p[7], '~');
    byte_of(p[8], 'J');
    /* rates: 7 x (1000 + 122) + (1000 + 126) + (1000 + 74) = 7854 + 2200;
       the union {z, ~, J} would read 1122 + 1126 + 1074 = 3322 */
    expect("MULTI zzzzzzz~J under rates", kit_mass(rate1, p[0], 9, KIT_MASS_SUM), 10054);
    /* NONE: k = 9, 9e6/256 = 35156.25; the union's k = 3 would read 11718 */
    expect("MULTI zzzzzzz~J under NONE", kit_mass(NULL, p[0], 9, KIT_MASS_SUM), 35156);
    byte_of(p[0], 'a');
    memcpy(p[1], abc, 32);                              /* 'a' again inside the set */
    /* 1097 + (1097 + 1098 + 1099) */
    expect("MULTI a byte and a set holding it", kit_mass(rate1, p[0], 2, KIT_MASS_SUM), 4391);

    /* ---- the rates on each position size ---------------------------------- */
    byte_of(p[0], 'z');                                 /* 1000 + 122 */
    expect("rates one byte", kit_mass(rate1, p[0], 1, KIT_MASS_SUM), 1122);
    range_of(p[0], 0x40, 0x41);                         /* 1064 + 1065 */
    expect("rates a set of 2", kit_mass(rate1, p[0], 1, KIT_MASS_SUM), 2129);
    memcpy(p[1], abc, 32);                              /* + 1097 + 1098 + 1099 */
    expect("rates a set of 2 and a set of 3", kit_mass(rate1, p[0], 2, KIT_MASS_SUM), 5423);

    /* ---- CAP: capped vs uncapped ---------------------------------------- */
    memcpy(p[0], all, 32);                              /* 256 x 5000 = 1,280,000 */
    expect("CAP uncapped full set", kit_mass(rate2, p[0], 1, KIT_MASS_SUM), 1280000);
    expect("CAP capped full set", kit_mass(rate2, p[0], 1, KIT_MASS_CAP), 1000000);
    memcpy(p[0], abc, 32);                              /* 3 x 5000, under the cap */
    expect("CAP under the cap, capped", kit_mass(rate2, p[0], 1, KIT_MASS_CAP), 15000);
    memcpy(p[0], all, 32);
    memcpy(p[1], all, 32);                              /* NONE k = 512: 2,000,000 */
    expect("CAP NONE k=512 uncapped", kit_mass(NULL, p[0], 2, KIT_MASS_SUM), 2000000);
    expect("CAP NONE k=512 capped", kit_mass(NULL, p[0], 2, KIT_MASS_CAP), 1000000);

    /* The cap is taken ONCE over the total, never per position (a plant that
     * capped each position's rated sum and summed the capped values reads
     * 2,000,000 / 1,280,000 below). */
    /* p[0], p[1] the full set: 2 x 1,280,000 = 2,560,000 */
    expect("CAP rated two full sets uncapped", kit_mass(rate2, p[0], 2, KIT_MASS_SUM), 2560000);
    expect("CAP rated two full sets capped", kit_mass(rate2, p[0], 2, KIT_MASS_CAP), 1000000);
    range_of(p[0], 0x00, 0x7F);                         /* 128 x 5000 = 640,000 */
    range_of(p[1], 0x80, 0xFF);                         /* 640,000 */
    expect("CAP rated two half sets uncapped (each under 1e6)",
           kit_mass(rate2, p[0], 2, KIT_MASS_SUM), 1280000);
    expect("CAP rated two half sets capped (each under 1e6)",
           kit_mass(rate2, p[0], 2, KIT_MASS_CAP), 1000000);
    memcpy(p[1], abc, 32);                              /* 640,000 + 15,000, still under */
    expect("CAP rated half set and a set, under the cap",
           kit_mass(rate2, p[0], 2, KIT_MASS_CAP), 655000);

    /* ---- RUN: kit_run_set, {x : (x & mask) == run} ------------------------ */
    {
        static const uint8_t run[] = { 'A', 0x10, 'z', 'a' };
        static const uint8_t mask[] = { 0xDF, 0xFC, 0xFF, 0xDF };
        mf_term t;
        memset(&t, 0, sizeof t);
        t.kind = MF_T_RUN;
        t.run = run;
        t.mask = mask;
        t.run_len = 4;
        kit_run_set(&t, 0, p[0]);                       /* 'A','a': 1065 + 1097 */
        expect("RUN a case-folded position", kit_mass(rate1, p[0], 1, KIT_MASS_SUM), 2162);
        kit_run_set(&t, 1, p[0]);                       /* 0x10..0x13: 4 x 1000 + 70 */
        expect("RUN a two-bit-free position", kit_mass(rate1, p[0], 1, KIT_MASS_SUM), 4070);
        kit_run_set(&t, 2, p[0]);                       /* 'z' alone: 1122 */
        expect("RUN an exact position", kit_mass(rate1, p[0], 1, KIT_MASS_SUM), 1122);
        /* 'a' (0x61) has bit 0x20 outside mask 0xDF: no byte x has
           (x & 0xDF) == 0x61, so the set is EMPTY (the cube 'a' | f would
           read 'a' alone: 1097, and NONE 3906) */
        kit_run_set(&t, 3, p[0]);
        expect("RUN a byte outside its mask is the empty set",
               kit_mass(rate1, p[0], 1, KIT_MASS_SUM), 0);
        expect("RUN a byte outside its mask under NONE", kit_mass(NULL, p[0], 1, KIT_MASS_SUM), 0);
        t.mask = NULL;                                  /* NULL mask: exact, 'a' alone */
        kit_run_set(&t, 3, p[0]);
        expect("RUN a NULL mask is exact", kit_mass(rate1, p[0], 1, KIT_MASS_SUM), 1097);
    }

    /* ---- MEMBER: kit_run_member ------------------------------------------- */
    {
        uint8_t r[5][32];
        byte_of(r[0], 'c');                             /* 1099 */
        byte_of(r[1], 'a');                             /* 1097 */
        byte_of(r[2], 'b');                             /* 1098 */
        byte_of(r[3], 'a');                             /* 1097, ties position 1 */
        range_of(r[4], 0x00, 0x00);                     /* 1000: the least, one member */
        kit_member m = kit_run_member(rate1, sets_at, r, 4, KIT_CAND_FINDABLE, NULL, T_MASS_STRETCH, 2);
        /* positions 1 and 3 tie at 1097: the HIGHER (3) takes the tie */
        expect("MEMBER the least mass, a tie to the higher position", (uint32_t)m.pos, 3);
        expect("MEMBER its cost, one byte: a pass and its hits", m.cost, 628303);
        m = kit_run_member(NULL, sets_at, r, 4, KIT_CAND_FINDABLE, NULL, T_MASS_STRETCH, 2);
        /* NONE: every position 3906, so the highest position (3) */
        expect("MEMBER under NONE: the highest position", (uint32_t)m.pos, 3);
        range_of(r[4], 0x00, 0x01);                     /* 2001, but two members */
        range_of(r[3], 0x61, 0x62);                     /* 'a','b': 2195, two members, NOT a
                                                           cube (0x61 ^ 0x62 = 3): WIDE, never a
                                                           FINDABLE candidate (R-38 Part D) */
        m = kit_run_member(rate3, sets_at, r, 5, KIT_CAND_FINDABLE, NULL, T_MASS_STRETCH, 2);
        /* rate3: 0 1099, 1 1097, 2 1098, 3 2195, 4 {0x00,0x01} = 2. In cycles
           4 costs its two passes, 820000 + 496, and 1 costs 628303: 1 */
        expect("MEMBER rate3 all positions, in cycles: the least byte", (uint32_t)m.pos, 1);
        m = kit_run_member(rate3, sets_at, r, 5, KIT_CAND_FINDABLE, NULL, T_MASS_STRETCH, 1);
        expect("MEMBER rate3 all positions, by rate: the two-member least", (uint32_t)m.pos, 4);
        m = kit_run_member(rate3, sets_at, r, 5, KIT_CAND_EXACT, NULL, T_MASS_STRETCH, 2);
        /* exact: positions 3 and 4 are not candidates; 1 (1097) is least */
        expect("MEMBER exact keeps one-member positions only", (uint32_t)m.pos, 1);
        m = kit_run_member(rate1, sets_at, r, 5, KIT_CAND_FINDABLE, NULL, T_MASS_STRETCH, 2);
        /* findable: 0 1099, 1 1097, 2 1098, 4 2001 (3 is wide) -> 1 */
        expect("MEMBER all findable positions", (uint32_t)m.pos, 1);
        /* the whole order from `after`: 1 (1097), 2 (1098), 0 (1099),
           4 (2001), then none: the wide position 3 (2195) is never a
           candidate (part_d.md §2.4 item 1, the scan is findable only) */
        static const int order[] = { 1, 2, 0, 4, -1 };
        kit_member a = { -1, 0 };
        int ok = 1;
        for (unsigned k = 0; k < 5; k++) {
            a = kit_run_member(rate1, sets_at, r, 5, KIT_CAND_FINDABLE, k ? &a : NULL, T_MASS_STRETCH, 2);
            if (a.pos != order[k]) ok = 0;
            if (a.pos < 0) break;
        }
        expect("MEMBER `after` walks the whole order, then none", (uint32_t)ok, 1);
        /* a wide position LIGHTER than every findable one is still no
           candidate (plant p1's shape): 3 a three-member set of rate 1 */
        range_of(r[3], 0x00, 0x02);                     /* {0,1,2}: 3000 under rate1 */
        byte_of(r[4], 'z');                             /* 1122 */
        uint32_t light[256];
        memcpy(light, rate1, sizeof light);
        light[0] = light[1] = light[2] = 1;             /* position 3 sums to 3 */
        m = kit_run_member(light, sets_at, r, 5, KIT_CAND_FINDABLE, NULL, T_MASS_STRETCH, 2);
        expect("MEMBER a lighter wide position is never the member", (uint32_t)m.pos, 1);
        range_of(r[3], 0x61, 0x62);                     /* restore */
        for (unsigned j = 0; j < 4; j++) byte_of(r[j], 'q');      /* four equal masses */
        static const int ties[] = { 3, 2, 1, 0 };
        ok = 1;
        a = (kit_member){ -1, 0 };
        for (unsigned k = 0; k < 4; k++) {
            a = kit_run_member(rate1, sets_at, r, 4, KIT_CAND_FINDABLE, k ? &a : NULL, T_MASS_STRETCH, 2);
            if (a.pos != ties[k]) ok = 0;
        }
        expect("MEMBER `after` on equal masses: higher positions first", (uint32_t)ok, 1);
    }

    /* ---- PRICE: kit_find_cost, a search in cycles (1e-7 a byte of text): the
       passes over the text and the hits, each worked out by hand from tuning.md
       2.60: 410000 a pass, 199 a ppm of hits for one byte, 248 for a pair or
       a table walk, whose pass is 11000000 ------------------------------- */
    {
        uint8_t r[3][32];
        byte_of(r[0], 'a');                             /* 1097 */
        set_of(r[1], "Aa");                             /* 1065 + 1097 = 2162 */
        memcpy(r[2], abc, 32);                          /* 1097 + 1098 + 1099 = 3294 */
        expect("PRICE one member at 2: one pass and its hits", kit_find_cost(rate1, r[0], 2), 628303);
        expect("PRICE one member at 1: its mass", kit_find_cost(rate1, r[0], 1), 1097);
        expect("PRICE a pair at 2: two passes and its dearer hits", kit_find_cost(rate1, r[1], 2), 1356176);
        expect("PRICE a pair at 1: its mass", kit_find_cost(rate1, r[1], 1), 2162);
        expect("PRICE three members at 2: a table walk and its hits", kit_find_cost(rate1, r[2], 2), 11816912);
        expect("PRICE three members at 1: their mass", kit_find_cost(rate1, r[2], 1), 3294);
        /* NONE: floor(2e6 / 256) = 7812 */
        expect("PRICE a pair under NONE at 2", kit_find_cost(NULL, r[1], 2), 2757376);
        expect("PRICE a pair under NONE at 1", kit_find_cost(NULL, r[1], 1), 7812);
        memset(r[2], 0, 32);
        expect("PRICE the empty set at 1", kit_find_cost(rate1, r[2], 1), 0);
        /* a pair of 1000 ppm costs 1068000: a byte of 3306 ppm (1067894) is
           cheaper, one of 3307 (1068093) is not */
        uint32_t pair = mf_search_cost(2, 1000, 2);
        expect("PRICE a pair of 0.1% loses to a byte of 0.3306%", mf_search_cost(2, 3306, 1) < pair, 1);
        expect("PRICE a pair of 0.1% beats a byte of 0.3307%", mf_search_cost(2, 3307, 1) > pair, 1);
        expect("PRICE a cost past 32 bits stops at the top", mf_search_cost(2, 20000000, 2), UINT32_MAX);

        /* A pair RARER than each single byte, dearer than both of them:
           0 {'A','a'} = 1200 (1117600), 1 'q' = 1300 (668700),
           2 'z' = 2500 (907500; "a pair counts double" would put it last) */
        uint32_t rt[256];
        for (unsigned b = 0; b < 256; b++) rt[b] = 9000;
        rt['A'] = rt['a'] = 600;
        rt['q'] = 1300;
        rt['z'] = 2500;
        byte_of(r[1], 'q');
        byte_of(r[2], 'z');
        set_of(r[0], "Aa");
        static const int want[2][4] = { { 0, 1, 2, -1 }, { 1, 2, 0, -1 } };
        for (int price = 1; price <= 2; price++) {
            kit_member a = { -1, 0 };
            int ok = 1;
            for (unsigned k = 0; k < 4; k++) {
                a = kit_run_member(rt, sets_at, r, 3, KIT_CAND_FINDABLE, k ? &a : NULL, T_MASS_STRETCH, price);
                if (a.pos != want[price - 1][k]) ok = 0;
                if (a.pos < 0) break;
            }
            expect(price == 1 ? "PRICE 1 the member order: the pair first" : "PRICE 2 the member order: both bytes, then the pair",
                   (uint32_t)ok, 1);
        }
        /* the RUN DECISION's walk hands the previous answer's cost on */
        kit_run_opts o = { KIT_RUN_WHOLE, T_MASS_STRETCH, 0, 2 };
        kit_run_reply rr = kit_run_decide(rt, o, sets_at, r, 3, NULL);
        expect("PRICE 2 the run decision's scan", rr.scan, 1);
        rr = kit_run_decide(rt, o, sets_at, r, 3, &rr);
        expect("PRICE 2 the run decision's second", rr.has_scan ? rr.scan : 9u, 2);
        rr = kit_run_decide(rt, o, sets_at, r, 3, &rr);
        expect("PRICE 2 the run decision's third", rr.has_scan ? rr.scan : 9u, 0);

        /* the switch, and the price a host reads */
        mf_site s;
        memset(&s, 0, sizeof s);
        expect("PRICE no switch: 2", (uint32_t)kit_find_price(&s), 2);
        s.opts = "no-lone-byte,no-pair-price";
        expect("PRICE under no-pair-price: 1", (uint32_t)kit_find_price(&s), 1);
        expect("PRICE the host's, no string: 2", (uint32_t)mf_search_price(NULL), 2);
        expect("PRICE the host's, an empty string: 2", (uint32_t)mf_search_price(""), 2);
        expect("PRICE the host's, another row denied: 2", (uint32_t)mf_search_price("no-lone-byte"), 2);
        expect("PRICE the host's, denied: 1", (uint32_t)mf_search_price("no-pair-price"), 1);
        expect("PRICE the host's, denied among others: 1", (uint32_t)mf_search_price(s.opts), 1);
    }

    /* ---- RUNFORM: the presence run in SET FORM (R-38 K38-2, MF_SITE_ABI 27;
       the RUN term's mask normal form retired with the RUN term: a set
       position states its members directly), its refusals at the boundary
       (compose.c pres_run_check), each a literal substring of its text --- */
    {
        static mf_wspan w;
        static uint8_t wset[3][32];     /* w's lists, this test's own storage
                                           (MF_SITE_ABI 30) */
        static uint32_t wtab[3];
        static mf_walt a;
        mf_pred span[2];
        memset(span, 0, sizeof span);
        memset(&w, 0, sizeof w);
        memset(wset, 0, sizeof wset);
        w.set = (const uint8_t (*)[32])wset;
        w.table_ref = wtab;
        w.len = 3;
        w.verify = MF_VERIFY_NO;
        w.core = MF_CORE_STATED;
        w.core_len = 3;
        for (unsigned j = 0; j < 3; j++) {
            wset[j][('A' + j) >> 3] |= (uint8_t)(1u << (('A' + j) & 7));
            wset[j][('a' + j) >> 3] |= (uint8_t)(1u << (('a' + j) & 7));
        }
        a = (mf_walt){ MF_ENTRY_NONE, 1, &w };
        span[0].need = MF_REQUIRED;
        span[0].plan_hint = MF_NO_PRED;
        span[0].span_class = MF_SPAN_PRESENCE;
        span[0].nalt = 1;
        span[0].alts = &a;
        span[0].wfloor = MF_WFLOOR_SUBJECT;
        mf_site s;
        memset(&s, 0, sizeof s);
        s.abi = MF_SITE_ABI;
        s.op = MF_OP_ALL_PRESENT;
        s.npspan = 1;
        s.pspans = span;
        s.pres_proof.stated = 1;
        s.pres_proof.byte = -1;
        const char *why = kit_presence_check(&s);
        if (why) printf("note: the set-form run is refused: %s\n", why);
        expect("RUNFORM a set-form presence run is accepted (the control)", why == NULL, 1);
        span[0].omin = -3;                              /* the run's omin may be negative */
        why = kit_presence_check(&s);
        expect("RUNFORM a negative omin on the run is accepted", why == NULL, 1);
        span[0].omin = 0;
        w.verify = MF_VERIFY_YES;
        why = kit_presence_check(&s);
        expect("RUNFORM a verify-YES run is refused",
               why != NULL && strstr(why, "verify fact is NO") != NULL, 1);
        w.verify = MF_VERIFY_NO;
        memset(wset[2], 0, sizeof wset[2]);             /* the LAST position empty */
        why = kit_presence_check(&s);
        expect("RUNFORM an empty set at the LAST position is refused",
               why != NULL && strstr(why, "EMPTY set") != NULL, 1);
        wset[2]['C' >> 3] |= (uint8_t)(1u << ('C' & 7));
        span[0].nterm = 1;                              /* a term beside the statement */
        why = kit_presence_check(&s);
        expect("RUNFORM a run stating a term is refused",
               why != NULL && strstr(why, "states no term") != NULL, 1);
        span[0].nterm = 0;
        span[1] = span[0];                              /* a second run: not last */
        s.npspan = 2;
        why = kit_presence_check(&s);
        expect("RUNFORM a run that is not the LAST span is refused",
               why != NULL && strstr(why, "LAST") != NULL, 1);
    }

    printf("checks passed: %d\n", passed);
    printf("checks failed: %d\n", failed);
    return failed ? 1 : 0;
}
