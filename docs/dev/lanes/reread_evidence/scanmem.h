/* scanmem.h -- PROTOTYPE of the exact scan memory (docs/design/search_reread.md). For a fixed subject a
 * deterministic scan that stands in the same state at the same position has the same future. A scan
 * leaves marks (position, state, what it found after that) at distances 64, 256, 1024.. from where it began; a
 * later scan that meets a mark in the same state takes the recorded answer and stops. The scan's loop is not
 * touched: only its bound is the next mark instead of the subject's end. Reverse passes likewise, per end. */
#include <stddef.h>
#pragma GCC diagnostic ignored "-Wmisleading-indentation"
#ifndef SM_K
#define SM_K 12
#endif
#define SM_GAP 64
#define SM_NONE ((size_t)-1)
typedef struct { size_t pos, acc, land; unsigned st; } SmF;
typedef struct { size_t pos, min; unsigned st; } SmR;
typedef struct { int nf, nr; size_t end, s0, s1; SmF f[SM_K]; SmR r[SM_K]; } ScanMem;
#ifndef SM_USER
ScanMem sm_mem;
#else
__attribute__((weak)) ScanMem sm_mem;   /* the artifact's, where it has one */
#endif
static inline size_t sm_min(size_t a, size_t b) { return a < b ? a : b; }
#define SM_RESET() (sm_mem.nf = sm_mem.nr = 0, sm_mem.end = sm_mem.s0 = SM_NONE)
/* the first mark past `at`; marks behind it are spent */
static inline size_t sm_next(size_t at) { for (int i = 0; i < sm_mem.nf; i++) if (sm_mem.f[i].pos > at) return sm_mem.f[i].pos; sm_mem.nf = 0; return SM_NONE; }
/* Marks count from where the scan began, whatever the start search skips: what a later scan re-reads up to the next
 * mark is then at most a few times what this one advanced.
 * A scan sets one bound; the rest is set up at its first mark, 64 bytes in, which most scans never reach. */
#define SM_FWD_VARS SmF sm_p[SM_K]; int sm_np, sm_h, sm_armed = 0; size_t sm_base, sm_gap, scan_stop
#define SM_FWD_AT(from, n) sm_base = (from); scan_stop = sm_min(n, sm_base + SM_GAP); if (__builtin_expect(sm_mem.nf, 0)) scan_stop = sm_min(scan_stop, sm_next(from))
#define SM_FWD_OPEN(from, n) SM_FWD_VARS; SM_FWD_AT(from, n)
#define SM_ARM() if (!sm_armed) { sm_armed = 1; sm_np = sm_h = 0; sm_gap = SM_GAP; }
#define SM_FWD_STOP(n) scan_stop = sm_min(n, sm_base + sm_gap); if (sm_h < sm_mem.nf) scan_stop = sm_min(scan_stop, sm_mem.f[sm_h].pos)
/* at scan_stop <= scan_position < n; `break`s the scan when an earlier scan's future is this one's */
#define SM_FWD_MARK(n, LV) { SM_ARM() while (sm_h < sm_mem.nf && sm_mem.f[sm_h].pos < scan_position) sm_h++; \
    if (sm_h < sm_mem.nf && sm_mem.f[sm_h].pos == scan_position) { \
        if (sm_mem.f[sm_h].st == (unsigned)forward_state) { if (sm_mem.f[sm_h].acc != SM_NONE) { last_accept_position = sm_mem.f[sm_h].acc; \
            if (sm_mem.f[sm_h].land != SM_NONE) LV = sm_mem.f[sm_h].land; } break; } sm_h++; } \
    if (scan_position >= sm_base + sm_gap) { if (sm_np < SM_K) { sm_p[sm_np].pos = scan_position; sm_p[sm_np++].st = (unsigned)forward_state; } while (sm_base + sm_gap <= scan_position) sm_gap *= 4; } \
    SM_FWD_STOP(n); }
#define SM_FWD_CLOSE(LV) if (__builtin_expect(sm_armed, 0)) { SmF sm_t[SM_K]; int k = 0; \
    if (sm_np || sm_h) { for (int i = sm_h; i < sm_mem.nf; i++) sm_t[k++] = sm_mem.f[i]; if (sm_np + k > SM_K) sm_np = SM_K - k; \
    for (int i = 0; i < sm_np; i++) { sm_mem.f[i] = sm_p[i]; sm_mem.f[i].acc = last_accept_position != SM_NONE && last_accept_position >= sm_p[i].pos ? last_accept_position : SM_NONE; \
        sm_mem.f[i].land = LV >= sm_p[i].pos ? LV : SM_NONE; } \
    for (int i = 0; i < k; i++) sm_mem.f[sm_np + i] = sm_t[i]; sm_mem.nf = sm_np + k; } }
/* reverse: marks in descending position, all for the end `sm_mem.end` */
#define SM_REV_STOP(from) { rewind_stop = (from); if (sm_g && (from) + sm_g < rewind_position) rewind_stop = (from) + sm_g; }
#define SM_REV_OPEN(from) size_t rewind_stop = (from), sm_g = 0; int sm_over = 0, sm_r = 0; \
    if (match_end_position - (from) > SM_GAP) { sm_r = 1; sm_g = SM_GAP; if (sm_mem.end != match_end_position) { sm_mem.end = match_end_position; sm_mem.nr = 0; } \
    while (sm_mem.nr && sm_mem.r[sm_mem.nr - 1].pos < (from)) sm_mem.nr--; \
    if (sm_mem.nr) { SmR *q = &sm_mem.r[sm_mem.nr - 1]; rewind_position = q->pos; reverse_state = q->st; match_start_position = q->min; sm_over = rx_reverse_is_dead(reverse_state); } \
    while ((from) + sm_g * 4 < rewind_position) sm_g *= 4; if ((from) + sm_g >= rewind_position) sm_g = 0; SM_REV_STOP(from) }
#define SM_REV_PUT() if (sm_r) { if (sm_mem.nr == SM_K) { for (int i = 1; i < SM_K; i++) sm_mem.r[i - 1] = sm_mem.r[i]; sm_mem.nr--; } \
    sm_mem.r[sm_mem.nr].pos = rewind_position; sm_mem.r[sm_mem.nr].st = (unsigned)reverse_state; sm_mem.r[sm_mem.nr++].min = match_start_position; }
#define SM_REV_MARK(from) { SM_REV_PUT(); do sm_g = sm_g > SM_GAP ? sm_g / 4 : 0; while (sm_g && (from) + sm_g >= rewind_position); SM_REV_STOP(from); }
