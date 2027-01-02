/* tests/core/alloc_check.c — [REVW.U] THE ALLOCATION-FAILURE INJECTOR'S
 * CHECK DRIVER (lens 5's R1, judged LOCAL — see tests/core/alloc_inject.h).
 *
 * THE PROPERTY UNDER AUDIT (src/core/NOTES.md's own rule): *"pcrec is a
 * LIBRARY, and aborting kills the CALLER's process."*
 *
 *   For every N in 1..K (K measured per witness, below), a build in
 *   which the Nth malloc/calloc/realloc/strdup call returns NULL must
 *   answer pcrec_compile() with a DIAGNOSED error (rc == -1, a non-empty
 *   message) — never abort(), never a signal, never success — must give back
 *   every block and every open file, and must leave the next compile what it
 *   would have been.
 *
 * The calls failed are the four, plus the libc ones that allocate on their
 * own account (`strndup`, `realpath`, `fopen`, `opendir`: `errno` ENOMEM).
 *
 * WHY ANSWER-LEVEL COVERAGE CANNOT SEE IT. The closest existing section,
 * tests/resource/run_resource_tests.sh section 2, is blind for reasons
 * enumerated in lens 8's F6 and this file does not repeat: it is skipped
 * on darwin, its verdict arm accepts a BUDGET refusal as if it were an
 * allocation failure, and even repaired an `RLIMIT_AS` ceiling fails
 * whichever allocation happens to cross the line — nothing steers it to
 * a CHOSEN site. This file's counter is a steering wheel; a limit is a
 * wall.
 *
 * THIS FILE DOES NOT LINK THE INJECTED HEADER. `tests/core/
 * alloc_inject.h` is `-include`d into the SEPARATE `build-alloc/` tree
 * this file's own driver script compiles — never into this TU — so the
 * four `pcrec_inject_*` functions DEFINED here call the REAL libc
 * allocators, and this file's own bookkeeping (the pipe, `waitpid`,
 * `memset`) is never redirected.
 *
 * ISOLATION IS BY `fork()`, ONE CHILD PER TRIAL. `abort()`/SIGABRT/
 * SIGSEGV are exactly the outcomes under audit, so the sweep cannot run
 * in-process — a single crashing trial would take the whole sweep and
 * every later N with it. Each child gets a fresh `call_n = 0` right
 * after `fork()`, so the counter always starts at the SAME point a
 * direct `pcrec_compile()` call would.
 *
 * WITNESSES, AND WHY A FIXED SET RATHER THAN AN EXHAUSTIVE SWEEP OF EVERY
 * COMPILE PATH IN THE TREE. `K` (allocations per compile) is unbounded
 * in principle; the tier budget (R0.4: one gcc invocation and one
 * process spawn per SUBJECT, no per-case `pcrec`/`gcc` call) forbids
 * driving this through a corpus. This is therefore a deliberate,
 * NAMED exception (R1's own residual): a fixed small K, measured per
 * witness by a "never fail" profiling run rather than guessed, over a
 * fixed witness set —
 *
 *   W1  a plain DFA compile                       ("[a-z]+")
 *   W2  the VM CURSOR RUNG — F1's own reaching sequence
 *       (lens 8: "reached by any VM-engine pattern with a deterministic
 *       repeat over a class sequence")                 ("[a-z]{2,10}")
 *   W3  module `unicode-props` under `-e utf8`          ("\\p{L}")
 *   W4  the [ART-SIZE] SIZE-TERM LADDER — seven internal attempts, the
 *       one mechanism K60 names that W1-W3 structurally cannot reach
 *       ([K60MEAS]; see the witness table at the bottom of this file)
 *   W5  the FORCE LOOP's arm: `pcrec_emit_facts` on "(?:a?){700}" with the
 *       failing allocation INSIDE a forced fact derivation — its own
 *       property (rc 0 + one `decline:force-failed` row), its own driver
 *       `w5_run()`; see the [W5] block above `main`
 *       (and, since K99, every trial after the loop is diagnosed too)
 *   W10 [K99] THE LISTINGS built outside a compile, the two public ones and
 *       the internal ones the CLI prints: NULL with a message, never a
 *       signal, never a text; `w10_run()`. [K227] its analysis rows,
 *       a `pcrec_compile` reading an analysis file among them, hold every
 *       NULL to a non-empty message. [K226] its rows are also what reaches
 *       every function lib/pcrec.h declares (`public_entries`), each
 *       allocation failed alone and with every later one, and every arena
 *       allocation made under a landing (`pcrec_arena_run`) in its own right
 *       [K234] Its file calls also fail with the errors of `w10_errnos`: each
 *       refuses by name, but the calls of file_call_fallbacks.tsv, which
 *       answer whole.
 *       An ALLOCATION with an answer of its own is a row of
 *       alloc_fallbacks.tsv, here and in W1-W4, W6, W9, W12-W14: every call
 *       of its function is a trial, in a sampled sweep too, and passes only
 *       with the whole answer and the line it was to keep said at once.
 *   W11 [K234] a process at its descriptor limit; `w11_run()`
 *   W12, W13 THE SECOND RUN of a one-pass compile (src/core/compile.c
 *       `compile_fitted`), under `--harness=first-run-over`: a first run that
 *       ended, and one whose artifact is held while the second runs
 *   W14 the same with no lever, `-fno-one-pass-caret` its control: the held
 *       artifact of a pattern with `^` on one branch, with what it says (`CompileRun.says`)
 *   W6  the COMPOUND WALK: nested part compiles whose heap results the
 *       arena owns ("^abc|x+$"; [K155], its row's comment)
 *   W7  [ARENA-SCOPES] THE ARENA WINDOW, over each of W1-W4 and W6: a second
 *       counter (`arena_n`) of ARENA allocations made inside a WINDOW, each
 *       a trial point failed through the arena's real failure path. An
 *       arena allocation that fits its block takes no malloc, so W1-W6's
 *       malloc counter cannot fail it where it matters (how K163 and the
 *       `uprops_produce` strand hid). The windows: a scope is open on the
 *       allocating arena (`pcrec_arena_open_p`), or the arena's Ctx is LENT
 *       to a nested part compile (`pcrec_ctx_lent_p`, F4: its own row over
 *       W6, empty by construction after the K163 fix, so an INFO line and
 *       never a PASS; every lent point is a trial), or a HAND-KEPT arena is
 *       live (Ctx-bound, not its Ctx's own `&cx->arena`, not a scope's
 *       child, holding a block). The hook is the test link's alone:
 *       `-Wl,--wrap=pcrec_arena_alloc,--wrap=pcrec_arena_free` (both links:
 *       tests/core/run_alloc_tests.sh and tests/resource/run_resource_tests.sh);
 *       nothing under src/ is edited. Its control (the SEEN gate,
 *       docs/design/arena_scopes.md "Tests and sabotage") is the planted
 *       witness `W7 control`, a hand-kept arena stranded on purpose, which
 *       every trial must read as STRANDED.
 *       THE STRIDE (lane arenabuild2, ruling R-1): every point in the
 *       hand-kept window is a trial; a point in the scope window ONLY is a
 *       trial every W7_SCOPE_STRIDE-th (4) of them, the first included.
 *       Measured at R-1: W7/W3 runs 535 trials (9 hand-kept + 526 of 2,102
 *       scope-window points), against 2,111 unstrided at F1.
 *       THE MEMO EXCLUSION (a recorded design deviation, ruling R-1): the
 *       DFA memo arena is not hand-kept. Its premise, that compile_driver
 *       frees it on EVERY arrival, refusals included, is BOUND here: every
 *       child of every witness (malloc and arena trials, the profiling pass)
 *       exits 6, a FAIL, if a memo arena still holds a block when the
 *       compile returns (sabotage S3603 drops one of those frees).
 *
 * [K60FIX] (2026-09-18, lane k60fix, docs/dev/decisions.md D109): W4's own
 * mechanism (the [ART-SIZE] ladder catch absorbing a genuine pcrec_ctx_nomem) is
 * FIXED at the recovery point — W4 is expected to PASS (0 absorptions,
 * single-shot and sustained both) on any tree carrying the fix, and a W4
 * FAIL here is a real regression. W1 and W3's absorptions were a SEPARATE
 * mechanism (emit_state_legend's silent degradation, src/gen/emit_dfa.c —
 * see tests/core/CLAUDE.md's own [K60FIX] note) that this fix could not
 * reach by construction.
 *
 * [D105] (2026-09-18, lane d105, same day): that separate mechanism is
 * fixed too — the legend's raw allocations are DELETED, not rerouted — so
 * W1 and W3 read 0 absorptions as well and **every witness in this file is
 * expected to PASS**. K60 is closed in both its classes; any FAIL here is
 * now a real regression, whichever witness it names.
 *
 * [D110] (2026-09-18, lane allocpins, Frank's ruling) THE POPULATION
 * EXPECTATION IS A FLOOR NOW, NOT AN EQUALITY PIN. [REVW.2]'s wave 2
 * slices A+C moved W4's population 158 -> 162 by two byte-neutral,
 * size-neutral refactors — the measured evidence that an equality pin
 * re-pins on ordinary allocation-shape churn no caller can observe, not
 * only on the K35 hazard (a population falling toward empty) it exists to
 * catch. Each witness's `min_total` is now HALF its measured population at
 * ruling time, so a legitimate refactor's incidental movement has wide
 * margin and a real collapse still trips it. The absorption count is
 * UNCHANGED — still exact, in both directions, since both K60 classes are
 * closed and any absorption anywhere is a regression. See the `Witness`
 * struct's own comment and `docs/dev/decisions.md` D110.
 *
 * — not a `--source` target (composing a real `.rxt` definitions file
 * inside a pure C driver adds machinery this check does not need to
 * demonstrate the property again through a fourth, structurally
 * identical path: `pcrec_compile_defs` shares `compile_driver` with
 * `pcrec_compile` end to end, so the discipline IS the same code for
 * both).
 *
 * VERDICT PER TRIAL, via the child's exit status:
 *   0    diagnosed failure (rc == -1, err.msg non-empty)   -- PASS
 *   2    pcrec_compile SUCCEEDED despite the forced failure -- FAIL
 *   5    diagnosed, but the same compile run again is another -- FAIL
 *   10   answered whole by a fallback of alloc_fallbacks.tsv, its line said -- PASS
 *   11, 12  such a call was refused; its line was lost        -- FAIL
 *   3    rc == -1 but err.msg was EMPTY (a failure with no diagnostic)
 *                                                            -- FAIL
 *   WIFSIGNALED  abort()/SIGSEGV/etc                        -- FAIL,
 *        reported by signal number (SIGABRT=6 is the K7 shape verbatim)
 *
 * ============================================================= [K60MEAS]
 * THREE MODES, AND THE DEFAULT IS UNCHANGED (lane k60meas, 2026-09-18,
 * docs/dev/k60_measurement.md). `make test`'s own caller
 * (tests/resource/run_resource_tests.sh section 2b) runs this binary with
 * NO ARGUMENTS and greps its output, so the argument-free behaviour and
 * every verdict string it prints are exactly what they were.
 *
 *   (no args)      SINGLE-SHOT: fail exactly the Nth allocation, let every
 *                  later one succeed. What K60 was found with.
 *   --sustained    SUSTAINED: fail the Nth allocation AND EVERY ALLOCATION
 *                  AFTER IT. The decisive experiment. Single-shot cannot
 *                  tell "the compile degraded gracefully under memory
 *                  pressure" from "the next allocation happened to
 *                  succeed", because in single-shot mode it always does.
 *                  Under sustained failure there is no later allocation to
 *                  get lucky with, so an absorption that SURVIVES is a real
 *                  fallback path and an absorption that COLLAPSES into a
 *                  refusal was luck.
 *   --both         both sweeps, plus the per-witness comparison table.
 *
 *   --decline      [CHECKERS] U2c-2 W8 alone (the setjmp-memory gate, below):
 *                  single-shot over the DECLINE WINDOW only.
 *
 *   --sites        (modifier) print one line per NON-PASSING trial naming
 *                  the `file:line` of the allocation that was forced to
 *                  fail — the injector's own `__FILE__`/`__LINE__`
 *                  pass-through (tests/core/alloc_inject.h). This is what
 *                  turns "15 of 72 were absorbed" into "these 15 sites
 *                  were absorbed", which is the only form a mechanism can
 *                  be attributed from.
 */

#include "../lib/nodump.h"   /* [CRASH-MARKERS] forked trial children may die by signal on purpose (K7) */
#include <ctype.h>
#include <dirent.h>
#include <errno.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdarg.h>
#include <unistd.h>
#include <malloc.h>
#include <signal.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <sys/wait.h>

/* core/internal.h (not just pcrec.h): pcrec_enabled_set_spec, the W3
 * witness's feature-gate installer, has no public entry. */
#include "core/internal.h"

/* ==== the injector's own state — REAL allocators, this TU is never
 * compiled with alloc_inject.h ==== */
static long long call_n = 0;
static long long fail_at = 0;   /* 0 = never fail (the profiling pass) */
/* [K60MEAS] SUSTAINED: fail `fail_at` and everything after it. */
static int sustained = 0;
/* [K60MEAS] the FIRST forced failure's own call site, reported to the
 * parent over the trial pipe. First, not last: in sustained mode every
 * later allocation fails too, and the site that matters is the one the
 * compile first had to cope with. */
static char fail_site[96];
/* [K155] THE LIVE HEAP of the injected tree: every block its malloc/calloc/
 * realloc/strdup handed out, less every one its free gave back, counted in
 * `malloc_usable_size` (the same block measured on both sides). A compile
 * that returns -1 must leave it where it started: a nonzero balance is a
 * block stranded by the refusal's longjmp. */
static long long live_bytes = 0;
/* K226 streams and directories the injected tree opened and has not closed. */
static int live_files = 0;
/* THE POOL. A trial is a child that shares nothing, so up to `jobs` run at a
 * time (PROCS, else the processors online, at most 8), and each is read in the order it was
 * started: the output is the serial run's. */
enum { JOBS_MAX = 8 };
static int jobs = 1;
/* What a run left behind: 0, or the bytes (1 for an open file alone). */
static long long left_behind(void) { return live_bytes ? live_bytes : live_files; }

/* [W5] THE ALLOCATION-SITE TRACE, off except in W5's three profiling passes:
 * every call's `__FILE__`/`__LINE__` in order, so two runs of the same
 * pattern can be diffed by the SITES of their allocations. `call_n` is the
 * 1-based index into it. */
#define TRACE_CAP 32768   /* the longest traced call is the listing of a compile that runs twice, ~16,100 */
static int trace_on = 0;
static const char *tr_file[TRACE_CAP];
static int tr_line[TRACE_CAP];

/* THE DECLARED FALLBACKS: the calls whose failure is answered whole, by the
 * function that makes them. `file_fb` is file_call_fallbacks.tsv, `alloc_fb`
 * alloc_fallbacks.tsv; `met` counts the trials so answered, `line` is the one
 * place of an `alloc_fb` row's call (-1: it has two). */
typedef struct { char file[96], func[64]; long long met; int line; } Fallback;
typedef struct { const char *name; Fallback row[8]; int n; } FallbackTable;
static FallbackTable file_fb = { .name = "file_call_fallbacks.tsv" };
static FallbackTable alloc_fb = { .name = "alloc_fallbacks.tsv" };
/* Per allocation of the last traced run, the `alloc_fb` row it is under (0: none). */
static unsigned char alloc_row[TRACE_CAP + 1];
/* Per allocation of the last traced run: was it made between a run's forcing of its
 * facts and the end of its listing, and in which such stretch, 1 on (0: none)? */
static unsigned char list_run[TRACE_CAP + 1];
static int listing = 0, nlisting = 0;   /* the stretch that is open (0: none); how many there were */
/* .. and was it made by a fact that only the listing asks? */
static unsigned char list_ask[TRACE_CAP + 1];
static int asking = 0;
const char *pcrec_inject_func = "";
static int fallback_row(const FallbackTable *t, const char *file)
{
    for (int i = 0; i < t->n; i++) {
        const size_t n = strlen(file), k = strlen(t->row[i].file);
        if (n >= k && !strcmp(file + (n - k), t->row[i].file) && !strcmp(pcrec_inject_func, t->row[i].func))
            return i + 1;
    }
    return 0;
}

/* WHAT IS SAID on stderr from `say_start` to `say_end`, kept in a file. The
 * part printed between the forced failure and the injected tree's next call is
 * `said_from`..`said_to` (-1: no failure, or no next call yet). */
static FILE *say_file;
static int say_was = -1;       /* the stderr set aside, while it is kept */
static off_t said_from = -1, said_to = -1;
static void say_start(void)
{
    fflush(stderr);
    said_from = said_to = -1;
    /* Not the C library's nameless-file call: that one writes under /tmp whatever
     * TMPDIR says (K287). */
    const char *dir = getenv("TMPDIR");
    char path[4096];
    int fd = -1;
    say_file = NULL;
    errno = ENOENT;      /* what is said below when TMPDIR is unset */
    if (dir && *dir && (size_t)snprintf(path, sizeof path, "%s/tmp.XXXXXX", dir) < sizeof path)
        fd = mkstemp(path);
    if (fd >= 0) {
        unlink(path);
        say_file = fdopen(fd, "w+");
    }
    say_was = dup(2);
    if (!say_file || say_was < 0 || dup2(fileno(say_file), 2) < 0) {
        printf("FAIL: cannot keep what is said on stderr: %s\n", strerror(errno));
        fflush(stdout);
        _exit(126);
    }
}
static void said_mark(void)
{
    if (said_from >= 0 && said_to < 0) said_to = lseek(2, 0, SEEK_CUR);
}
static char *say_end(void)
{
    fflush(stderr);
    said_mark();
    const off_t n = lseek(2, 0, SEEK_CUR);
    char *text = malloc((size_t)n + 1);
    const ssize_t got = text ? pread(2, text, (size_t)n, 0) : -1;
    dup2(say_was, 2);
    close(say_was);
    say_was = -1;
    fclose(say_file);
    if (got != (ssize_t)n) { free(text); return NULL; }
    text[n] = 0;
    return text;
}
/* What the last traced run said, nothing failing. */
static char *ref_said;
/* Did the failed call's line come out? `said` is a trial's: a whole line at
 * once, and the rest what `ref_said` holds, less that line where it is there
 * too (it is not, where the line is about an artifact that did not ship). */
static int said_at_once(char *said)
{
    if (!said || !ref_said || said_from < 0 || said_to <= said_from || said[said_to - 1] != '\n') return 0;
    const size_t n = (size_t)(said_to - said_from), at = (size_t)said_from;
    char *line = strndup(said + at, n);
    memmove(said + at, said + at + n, strlen(said + at + n) + 1);
    int right = line && !strcmp(said, ref_said);
    for (const char *p = ref_said; line && !right && (p = strstr(p, line)); p++) {
        const size_t before = (size_t)(p - ref_said);
        right = !strncmp(said, ref_said, before) && !strcmp(said + before, p + n);
    }
    free(line);
    return right;
}

static void count_call(void)
{
    call_n++;
    said_mark();
}

static int inject_should_fail(const char *file, int line)
{
    if (trace_on && call_n >= 1 && call_n <= TRACE_CAP) {
        tr_file[call_n - 1] = file;
        tr_line[call_n - 1] = line;
        const int row = fallback_row(&alloc_fb, file);
        alloc_row[call_n] = (unsigned char)row;
        list_run[call_n] = (unsigned char)listing;
        list_ask[call_n] = (unsigned char)asking;
        if (row) {
            int *at = &alloc_fb.row[row - 1].line;
            *at = !*at || *at == line ? line : -1;
        }
    }
    if (!fail_at) return 0;
    if (call_n < fail_at) return 0;
    if (!sustained && call_n != fail_at) return 0;
    if (!fail_site[0]) {
        const char *base = strrchr(file, '/');
        snprintf(fail_site, sizeof fail_site, "%s:%d", base ? base + 1 : file, line);
        if (say_was >= 0) said_from = lseek(2, 0, SEEK_CUR);
    }
    errno = ENOMEM;
    return 1;
}

/* K234 a FILE call of the injected tree: one more call that can fail for want
 * of memory, and the call numbered `file_fail_at` among the file calls alone
 * fails with `file_errno`. */
static long long file_n = 0, file_fail_at = 0;
static int file_errno = 0;
/* Per file call of the last unfailed run (`file_trace`) the `file_fb` row it
 * is under, 0 for none. */
#define FILE_CAP 4096
static int file_trace = 0;
static unsigned char file_row[FILE_CAP + 1];
static int file_call_fails(const char *file, int line)
{
    count_call();
    if (file_trace && file_n < FILE_CAP) file_row[file_n + 1] = (unsigned char)fallback_row(&file_fb, file);
    if (++file_n != file_fail_at) return inject_should_fail(file, line);
    errno = file_errno;
    return 1;
}

/* [K155] THE LIVE BLOCKS' OWN ALLOCATION SITES, in a small open-addressed
 * table (pointer -> the `file:line` that allocated it): what --sites prints
 * for each stranded trial. (The filed-stranding table that excused named
 * places, with its allocation-stack recording, is deleted: its last row,
 * K155's `target_headers_render`, closed at [ARENA-SCOPES] F3, and a table
 * no row can reach is a check of nothing, learnings.md section 3.) */
#define LIVE_CAP 65536
static int show_sites = 0;   /* --sites */
typedef struct { void *p; const char *file; int line; } LiveEnt;
static LiveEnt live_tab[LIVE_CAP];
static size_t live_slot(void *p)
{
    size_t h = ((size_t)p >> 4) * 2654435761u % LIVE_CAP;
    while (live_tab[h].p && live_tab[h].p != p) h = (h + 1) % LIVE_CAP;
    return h;
}
static void live_note(void *p, const char *file, int line)
{
    if (!p) return;
    size_t h = live_slot(p);
    live_tab[h].p = p; live_tab[h].file = file; live_tab[h].line = line;
}

/* [K155] is `p` a block this injector counted (review r96 CHECK-6)? A
 * block libc returned on its own (`realpath(.., NULL)`, a FILE's buffer)
 * was never added, so its free must not lower the balance: subtracting it
 * could cancel a real stranded block of the same size. */
static int live_tracked(void *p)
{
    return p && live_tab[live_slot(p)].p == p;
}
static void live_forget(void *p)
{
    if (!p) return;
    size_t h = live_slot(p);
    if (!live_tab[h].p) return;
    /* backward-shift delete keeps every probe chain whole */
    live_tab[h].p = NULL;
    for (size_t j = (h + 1) % LIVE_CAP; live_tab[j].p; j = (j + 1) % LIVE_CAP) {
        LiveEnt e = live_tab[j];
        live_tab[j].p = NULL;
        live_tab[live_slot(e.p)] = e;
    }
}

/* Empties the table, in the parent, before a sweep's children are forked: a
 * child inherits nothing, and need not clear the whole table itself. */
static void live_reset(void)
{
    memset(live_tab, 0, sizeof live_tab);
    live_bytes = 0;
    live_files = 0;
}

/* [K155] counts a block the real allocator returned into the live heap */
static void *live_add_at(void *p, const char *file, int line)
{
    if (p) live_bytes += (long long)malloc_usable_size(p);
    live_note(p, file, line);
    return p;
}
#define live_add(p) live_add_at((p), file, line)

/* [ARENA-SCOPES] W7 THE ARENA WINDOW (see the header): the arena-trial
 * counter, the trial to fail, and the live HAND-KEPT arenas. */
static long long arena_n = 0;
static long long arena_fail_at = 0;   /* 0 = never fail */
/* W9 internal: the attempts' own arena allocations, and the one that raises. */
static int counting_internal = 0, internal_ctxs = 0;
static long long internal_n = 0, internal_at = 0;
static int arena_mode = 0;            /* this sweep's trial points are W7's */
#define HK_CAP 64
static const Arena *hk[HK_CAP];
static int hk_n = 0;
/* R-1: a point in the scope window only is a trial every W7_SCOPE_STRIDE-th
 * time (the first included). Why 4: F1's unstrided W7 ran 2,112 trials in
 * 58 s against the design's budget of 2,000; the scope window's points all
 * fail inside the same few minimize tables, so every 4th still reaches each
 * table, and the hand-kept window (the strands W7 exists to find) is kept
 * whole. */
#define W7_SCOPE_STRIDE 4
static long long scope_pt_n = 0;
/* [K163] F4: this sweep's trial points are the LENT window's only (the
 * allocating arena's Ctx is lent to a nested part compile), every one a trial */
static int lent_only = 0;
/* [r163 R-2] W5 eol: count (and fail) only the arena allocations made while
 * a SUB-PARSE is open (`Ctx.psave`), the window `pcrec_eol_tail` opens inside
 * the forced `end_mark` derivation. */
static int sub_only = 0;
/* K226 W10's arena trials: only the allocations made under a landing. */
static int land_only = 0;
/* R-1: the live DFA memo arenas (a block taken, not yet freed). */
static const Arena *mm[HK_CAP];
static int mm_n = 0;

static void hk_forget(const Arena *a)
{
    for (int i = 0; i < hk_n; i++)
        if (hk[i] == a) { hk[i] = hk[--hk_n]; break; }
    for (int i = 0; i < mm_n; i++)
        if (mm[i] == a) { mm[i] = mm[--mm_n]; break; }
}

/* The Ctx's DFA memo arena (`cx->dfa_memo`, S7). */
static int is_memo(const Arena *a)
{
    return a->cx && a->cx->dfa_memo && a == &a->cx->dfa_memo->arena;
}

/* A HAND-KEPT arena: Ctx-bound, not its Ctx's own `&cx->arena`, not a
 * scope's child (the registry frees those), and not the Ctx's DFA memo
 * (`cx->dfa_memo`, S7: compile_driver frees it by hand on EVERY arrival, the
 * handler's included, so it cannot strand; its window would span the whole
 * compile and multiply W7's population for trials that cannot fail). */
static int hand_kept(const Arena *a)
{
    return a->cx && a != &a->cx->arena && !a->child && !is_memo(a);
}

void *__real_pcrec_arena_alloc(Arena *a, size_t sz);
void __real_pcrec_arena_free(Arena *a);

/* Every arena allocation from outside arena.c lands here (the test link's
 * --wrap): inside a window it is a W7 trial point, failed on the chosen
 * trial through the real failure path; a hand-kept arena's first block
 * opens the hand-kept window. */
void *__wrap_pcrec_arena_alloc(Arena *a, size_t sz)
{
    /* K226: a failure here would have nowhere to go but `abort()`. */
    if (!a->cx && !a->land) {
        fflush(stdout);
        fprintf(stderr, "FAIL: an arena allocation (%zu bytes) on an arena with no compile and no landing: "
                "its owner allocates outside `pcrec_arena_run` (K226)\n", sz);
        _exit(9);
    }
    if (counting_internal && a->cx && a == &a->cx->arena) {
        if (!a->head) internal_ctxs++;     /* an attempt's first block */
        if (++internal_n == internal_at)
            pcrec_ctx_fail(a->cx, 0, "internal error: planted in " PCREC_PREFIX_PLACEHOLDER
                           "_match at arena allocation %lld", internal_at);
    }
    int lent = pcrec_ctx_lent_p(a->cx);
    if (land_only ? a->land != NULL
        : sub_only ? a->cx && a->cx->psave
        : lent_only ? lent
                  : hk_n > 0 || lent || (pcrec_arena_open_p(a) && scope_pt_n++ % W7_SCOPE_STRIDE == 0)) {
        arena_n++;
        if (arena_fail_at && arena_n == arena_fail_at) {
            if (!fail_site[0])
                snprintf(fail_site, sizeof fail_site, "arena window trial %lld", arena_n);
            pcrec_arena_nomem(a);
        }
    }
    ABlock *h0 = a->head;
    void *p = __real_pcrec_arena_alloc(a, sz);
    if (!h0 && a->head && hand_kept(a) && hk_n < HK_CAP)
        hk[hk_n++] = a;
    if (!h0 && a->head && is_memo(a) && mm_n < HK_CAP)
        mm[mm_n++] = a;
    return p;
}

/* A hand-kept arena's release closes its window; a memo's leaves the list. */
void __wrap_pcrec_arena_free(Arena *a)
{
    hk_forget(a);
    __real_pcrec_arena_free(a);
}

void *pcrec_inject_malloc_at(size_t sz, const char *file, int line)
{
    count_call();
    if (inject_should_fail(file, line)) return NULL;
    return live_add(malloc(sz));
}
void *pcrec_inject_calloc_at(size_t n, size_t sz, const char *file, int line)
{
    count_call();
    if (inject_should_fail(file, line)) return NULL;
    return live_add(calloc(n, sz));
}
void *pcrec_inject_realloc_at(void *p, size_t sz, const char *file, int line)
{
    count_call();
    if (inject_should_fail(file, line)) return NULL;
    int tracked = live_tracked(p);
    long long old = tracked ? (long long)malloc_usable_size(p) : 0;
    live_forget(p);   /* before the call: `p` is not read after it */
    void *np = realloc(p, sz);
    if (!np) { if (tracked) live_note(p, file, line); return NULL; }   /* `p` still live */
    live_bytes -= old;
    return live_add(np);
}
char *pcrec_inject_strdup_at(const char *s, const char *file, int line)
{
    count_call();
    if (inject_should_fail(file, line)) return NULL;
    return live_add(strdup(s));
}
void pcrec_inject_free_at(void *p, const char *file, int line)
{
    (void)file; (void)line;
    said_mark();
    if (live_tracked(p)) live_bytes -= (long long)malloc_usable_size(p);
    live_forget(p);
    free(p);
}

char *pcrec_inject_strndup_at(const char *s, size_t n, const char *file, int line)
{
    count_call();
    if (inject_should_fail(file, line)) return NULL;
    return live_add(strndup(s, n));
}
char *pcrec_inject_realpath_at(const char *path, char *buf, const char *file, int line)
{
    if (file_call_fails(file, line)) return NULL;
    char *r = realpath(path, buf);
    return buf ? r : live_add(r);
}
FILE *pcrec_inject_fopen_at(const char *path, const char *mode, const char *file, int line)
{
    if (file_call_fails(file, line)) return NULL;
    FILE *f = fopen(path, mode);
    if (f) live_files++;
    return f;
}
int pcrec_inject_fclose_at(FILE *f, const char *file, int line)
{
    (void)file; (void)line;
    live_files--;
    return fclose(f);
}
DIR *pcrec_inject_opendir_at(const char *path, const char *file, int line)
{
    if (file_call_fails(file, line)) return NULL;
    DIR *d = opendir(path);
    if (d) live_files++;
    return d;
}
int pcrec_inject_closedir_at(DIR *d, const char *file, int line)
{
    (void)file; (void)line;
    live_files--;
    return closedir(d);
}
struct dirent *pcrec_inject_readdir_at(DIR *d, const char *file, int line)
{
    return file_call_fails(file, line) ? NULL : readdir(d);
}
int pcrec_inject_stat_at(const char *path, struct stat *st, const char *file, int line)
{
    return file_call_fails(file, line) ? -1 : stat(path, st);
}
int pcrec_inject_lstat_at(const char *path, struct stat *st, const char *file, int line)
{
    return file_call_fails(file, line) ? -1 : lstat(path, st);
}

static int pass_n, fail_n;
static void ok(const char *fmt, ...)
{
    va_list ap; va_start(ap, fmt);
    printf("PASS: "); vprintf(fmt, ap); printf("\n");
    va_end(ap);
    pass_n++;
}
static void bad(const char *fmt, ...)
{
    va_list ap; va_start(ap, fmt);
    fprintf(stderr, "FAIL: "); vfprintf(stderr, fmt, ap); fprintf(stderr, "\n");
    va_end(ap);
    fail_n++;
}

typedef struct {
    const char *name;
    const char *pattern;
    int encoding;      /* PCREC_ENC_* */
    int enable_unicode_props;
    int force_engine;  /* 0 = auto (pcrec_default_options' default); else PCREC_ENGINE_* */
    /* [D105] "Every forced failure was diagnosed" on its own is a claim a
     * check can satisfy by not reaching the compile at all (K35 — count the
     * population, fail on an empty one).
     *
     * [D110] (2026-09-18, lane allocpins, Frank's ruling) `min_total` IS A
     * FLOOR, not an equality pin. D105's own two-day life measured the
     * hazard the OTHER way first: [REVW.2]'s wave 2 slices A+C moved W4's
     * population 158 -> 162 by two BYTE-NEUTRAL, SIZE-NEUTRAL refactors
     * (pcrec_sb_fragf's fragment retirement changing the arena-call SHAPE, not
     * the compile's observable behaviour) — an equality pin re-pins on
     * every such refactor whether or not anything a caller can see moved,
     * which is a tax on the whole tree's future allocation-shape churn, not
     * evidence of anything. K35's actual hazard is a population that FALLS
     * — to zero (the witness stopped reaching the compile) or partway (some
     * of what it swept quietly stopped being swept) — never one that RISES
     * or holds; a check that also fires on a rise is asserting a property
     * ("this witness's shape never changes") nobody needs and every
     * legitimate refactor violates. So the floor is set at HALF the
     * measured population at the time of this ruling — low enough that an
     * ordinary refactor's incidental movement (four allocations out of 162,
     * measured) does not approach it, high enough that an empty or
     * near-empty population (the actual hazard) still trips it. See D110
     * for the ruling and the measured brittleness it answers.
     *
     * Success is no answer to a failed allocation on any row (K60, K228),
     * so no count of them is allowed or stated. */
    long long   min_total;
    /* [ARENA-SCOPES] a PLANTED witness runs this instead of pcrec_compile
     * (the W7 control); it returns the compile-shaped rc and fills `err` */
    int (*run)(pcrec_error *err);
    /* W7: every trial must read STRANDED (the control that can fail) */
    int expect_all_stranded;
    /* [K163] W7's LENT window alone (F4): population 0 by construction on
     * the fixed tree (0 trials prints an INFO line, never a PASS: K35). It is
     * NOT a pre-fix control anyone can repeat (the BASE tree has no lent
     * window to read). It is a control by sabotage S3654: the member back AND
     * walk_part's refusal neutered, where it sweeps and FAILS (r110 B2). */
    int lent_window;
    /* [CHECKERS] U2c-2 W8: sweep only the DECLINE WINDOW, the allocations
     * between an OPTIONAL DFA build's entry (its decline frame's arming) and
     * its decline, measured by the profiling pass (`__wrap_pcrec_build_dfa`) */
    int decline_window;
    /* W9: `--unroll=K` (0: the default), and the text a compile that is
     * refused with every allocation succeeding must hold (NULL: it compiles).
     * The text is the reach control: only the probe's answer writes it. */
    int unroll_k;
    const char *refused;
    /* A compile that runs twice: W12, W13 (1) under `--harness=first-run-over`,
     * W14 (2) as it stands. The reach control is the population: more
     * allocations than the compile that runs once (SECOND_RUN_DENIED). */
    int second_run;
    /* W13, W14: at most this many trials, spread evenly over the allocations, the
     * first included (0: every allocation is one) */
    int max_trials;
} Witness;
#define SECOND_RUN_DENIED (-1)   /* W14's control */

/* [K60MEAS] what a child hands back: the profiling total (mode 0 only) and
 * the forced failure's own call site. One fixed-size record, one write,
 * one read — a pipe protocol a reader can check by eye. */
typedef struct {
    long long total;
    long long leaked;   /* [K155] the live heap's balance after the compile */
    long long win_lo, win_hi;   /* W8: the decline window (-1: none) */
    char      site[96];
} ChildReport;

/* K293 The stretches of a compile in which a listing is made, one a run: from the
 * forcing of its facts to the check behind the listing's hook. */
void __real_pcrec_facts_force_all(Ctx *cx);
void __wrap_pcrec_facts_force_all(Ctx *cx)
{
    listing = ++nlisting;
    asking = 1;
    __real_pcrec_facts_force_all(cx);
    asking = 0;
}
void __real_pcrec_scope_check_closed(Arena *a);
void __wrap_pcrec_scope_check_closed(Arena *a)
{
    listing = 0;
    __real_pcrec_scope_check_closed(a);
}

/* [CHECKERS] U2c-2 W8 THE DECLINE WINDOW (the owner's setjmp-memory
 * direction, 2026-12-03: "If you're putting another setjmp path be sure the
 * memory management is solid"). An OPTIONAL DFA build arms a DECLINE frame
 * (src/core/frame.c) and a decline jumps to it; between the two, every
 * allocation the build makes (the Dfa's `st`/`tab`, arena blocks) is one
 * this sweep fails, and a failure there must land in the compile's FAIL
 * frame, diagnosed, nothing stranded (the frame never absorbs it: K60's
 * class, D109 addendum). The window is the call counter around the LAST
 * optional build that returned `overflowed`, read through a link-time wrap
 * of `pcrec_build_dfa` (`-Wl,--wrap=pcrec_build_dfa` in both links of this
 * file); nothing under src/ is edited. */
static long long dw_lo = -1, dw_hi = -1;
void __real_pcrec_build_dfa(Ctx *cx, Nfa *nfa, Dfa *d, bool prune, bool reverse,
                            int maxstates, int maxcells, int root, bool optional);
void __wrap_pcrec_build_dfa(Ctx *cx, Nfa *nfa, Dfa *d, bool prune, bool reverse,
                            int maxstates, int maxcells, int root, bool optional)
{
    long long lo = call_n;
    __real_pcrec_build_dfa(cx, nfa, d, prune, reverse, maxstates, maxcells, root, optional);
    if (optional && d->overflowed) { dw_lo = lo; dw_hi = call_n; }
}

/* The witness's options. */
static pcrec_options witness_options(const Witness *w)
{
    pcrec_options opt;
    pcrec_default_options(&opt);
    /* [REL-1.11]: pcrec_compile() resolves gating from opt.features per
     * call now, not from src/parse/enabled.c's process-global -- this
     * witness's own module request rides that field directly instead of
     * a separate pcrec_enabled_set_spec() call the compile would no
     * longer see. */
    if (w->enable_unicode_props) opt.features = "unicode-props";
    opt.encoding = w->encoding;
    if (w->force_engine) opt.engine = w->force_engine;
    opt.unroll_k = w->unroll_k;
    opt.warn_emit_bytes = 0;   /* thousands of children, one warning each */
    if (w->second_run == SECOND_RUN_DENIED) opt.flags |= PCREC_NO_ONE_PASS_CARET;
    return opt;
}

static int witness_compile(const Witness *w, const pcrec_options *opt,
                           pcrec_output *out, pcrec_error *err)
{
    if (w->second_run != 1) return pcrec_compile(w->pattern, opt, out, err);
    PcrecHarnessOptions h;
    memset(&h, 0, sizeof h);
    h.first_run_over = true;
    return pcrec_harness_compile(w->pattern, opt, &h, out, err);
}

/* What the witness's compile answers with no failure: its artifact, or its
 * refusal's text. The parent takes `ref_text` before a sweep; a child whose
 * compile failed for want of memory must still get the same one after it. */
static char *ref_text;
static char *witness_answer(const Witness *w)
{
    const pcrec_options opt = witness_options(w);
    pcrec_output out = { 0 };
    pcrec_error err = { 0 };
    fail_at = arena_fail_at = 0;
    const int rc = witness_compile(w, &opt, &out, &err);
    char *text = strdup(rc == 0 ? out.c_src : err.msg);
    if (rc == 0) pcrec_output_free(&out);
    return text;
}

/* One CHILD attempt: N == 0 means "never fail" (the profiling pass);
 * N > 0 forces the Nth allocation to return NULL (and, under `sustained`,
 * every allocation after it). */
static void child_attempt(const Witness *w, long long n, int sust, int fd)
{
    /* the failed call has a declared fallback */
    const int fallback = n > 0 && !arena_mode && ref_text && n <= TRACE_CAP && alloc_row[n];
    /* the lever says its line in every child: thousands of them (not by
     * `freopen`, which may buffer the stream that `said_from` measures) */
    if (w->second_run) {
        const int nowhere = open("/dev/null", O_WRONLY);
        if (nowhere < 0 || dup2(nowhere, 2) < 0) _exit(126);
        close(nowhere);
    }
    fail_at = arena_mode ? 0 : n;
    arena_fail_at = arena_mode ? n : 0;
    arena_n = 0;
    hk_n = 0;
    scope_pt_n = 0;
    lent_only = w->lent_window;
    mm_n = 0;
    sustained = sust;
    call_n = 0;
    live_bytes = 0;
    live_files = 0;
    dw_lo = dw_hi = -1;
    fail_site[0] = 0;

    const pcrec_options opt = witness_options(w);
    pcrec_output out; memset(&out, 0, sizeof out);
    pcrec_error err; memset(&err, 0, sizeof err);
    if (fallback) say_start();
    int rc = w->run ? w->run(&err) : witness_compile(w, &opt, &out, &err);
    const int as_ref = fallback && rc == 0 && !strcmp(out.c_src, ref_text);
    const int said = fallback && said_at_once(say_end());
    long long total = arena_mode ? arena_n : call_n;
    /* [K155] the caller's output goes back before the balance is read: on
     * either answer the compile must leave the live heap where it found it */
    if (rc == 0 && !w->run) pcrec_output_free(&out);

    ChildReport rep;
    memset(&rep, 0, sizeof rep);
    rep.total = total;
    const long long left = left_behind();
    rep.leaked = left;
    rep.win_lo = dw_lo;
    rep.win_hi = dw_hi;
    memcpy(rep.site, fail_site, sizeof rep.site);

    if (live_bytes && show_sites)
        for (size_t h = 0; h < LIVE_CAP; h++)
            if (live_tab[h].p)
                printf("  LIVE %s N=%lld block %zu bytes from %s:%d\n", w->name, n,
                       malloc_usable_size(live_tab[h].p), live_tab[h].file,
                       live_tab[h].line);
    if (fd >= 0) { ssize_t wr = write(fd, &rep, sizeof rep); (void)wr; }
    fflush(stdout);
    if (n == 0) {
        /* profiling pass: the total is the report; the compile must succeed
         * and give back every block, the memo's included */
        const int as_said = w->refused ? rc == -1 && strstr(err.msg, w->refused) : rc == 0;
        _exit(as_said && !left && !mm_n ? 0 : 1);
    }
    /* R-1: the memo exclusion's premise, on every arrival */
    if (mm_n) _exit(6);

    if (rc == 0 && !as_ref)
        _exit(2);   /* forced failure at N was not on the path taken -- success is fine, but flag it for the caller to note */
    if (rc == 0 && !said) _exit(12);
    if (rc != 0 && fallback && !sust) _exit(11);
    if (rc != 0 && !err.msg[0]) _exit(3);
    /* r304 UNROLL-1: a refusal that blames the pattern is not a diagnosis */
    if (rc != 0 && !w->run && !strstr(err.msg, "out of memory")) {
        if (show_sites) { printf("  TEXT %s N=%lld: %s\n", w->name, n, err.msg); fflush(stdout); }
        _exit(7);
    }
    /* [K155] diagnosed, but a block was stranded (4) */
    if (left) _exit(4);
    if (ref_text) {
        char *again = witness_answer(w);
        if (!again || strcmp(again, ref_text)) _exit(5);
    }
    _exit(rc == 0 ? 10 : 0);
}

/* W8: the decline window the last profiling pass measured (-1: none). */
static long long prof_lo = -1, prof_hi = -1;

/* Measure K: the total allocation count over a run where nothing fails.
 * Returns -1 on any anomaly (the profiling compile itself must succeed). */
static long long profile(const Witness *w)
{
    int pipefd[2];
    if (pipe(pipefd) != 0) return -1;
    fflush(stdout);   /* a child must not inherit (and re-print) the parent's buffer */
    fflush(stderr);
    pid_t pid = fork();
    if (pid < 0) { close(pipefd[0]); close(pipefd[1]); return -1; }
    if (pid == 0) {
        close(pipefd[0]);
        child_attempt(w, 0, 0, pipefd[1]);
        _exit(127);   /* unreachable */
    }
    close(pipefd[1]);
    ChildReport rep;
    memset(&rep, 0, sizeof rep);
    ssize_t r = read(pipefd[0], &rep, sizeof rep);
    close(pipefd[0]);
    int status;
    waitpid(pid, &status, 0);
    if (r != (ssize_t)sizeof rep) return -1;
    if (!(WIFEXITED(status) && WEXITSTATUS(status) == 0)) return -1;
    prof_lo = rep.win_lo;
    prof_hi = rep.win_hi;
    return rep.total;
}

/* One trial at a chosen N. Returns the child's classification:
 *   0 = diagnosed cleanly, 2 = succeeded anyway, 3 = failed silently,
 *   5 = diagnosed, and the next compile is another one,
 *   7 = refused with a text that is not the allocation failure's,
 *   10 = answered whole by the fallback alloc_fallbacks.tsv declares, its line
 *   said, 11 = refused there, 12 = answered whole there and the line is lost,
 *   100+signum = killed by a signal, -1 = wait() anomaly.
 * `site_out` (optional) receives the forced allocation's own file:line. */
typedef struct { pid_t pid; int fd; } Trial;
static Trial trial_start(const Witness *w, long long n, int sust)
{
    const Trial none = { -1, -1 };
    int pipefd[2];
    if (pipe(pipefd) != 0) return none;
    fflush(stdout);   /* a child must not inherit (and re-print) the parent's buffer */
    fflush(stderr);
    pid_t pid = fork();
    if (pid < 0) { close(pipefd[0]); close(pipefd[1]); return none; }
    if (pid == 0) {
        close(pipefd[0]);
        child_attempt(w, n, sust, pipefd[1]);
        _exit(127);   /* unreachable */
    }
    close(pipefd[1]);
    return (Trial){ pid, pipefd[0] };
}
static int trial_end(Trial t, char *site_out, size_t site_cap, long long *leaked_out)
{
    if (t.pid < 0) return -1;
    ChildReport rep;
    memset(&rep, 0, sizeof rep);
    ssize_t r = read(t.fd, &rep, sizeof rep);
    close(t.fd);
    if (leaked_out) *leaked_out = r == (ssize_t)sizeof rep ? rep.leaked : 0;
    if (site_out && site_cap) {
        /* A child killed by a signal never wrote its report — say so rather
         * than leaving the caller a stale or empty string. */
        snprintf(site_out, site_cap, "%s",
                 r == (ssize_t)sizeof rep && rep.site[0] ? rep.site : "(no report)");
    }
    int status;
    waitpid(t.pid, &status, 0);
    if (WIFEXITED(status)) return WEXITSTATUS(status);
    if (WIFSIGNALED(status)) return 100 + WTERMSIG(status);
    return -1;
}

/* [K60MEAS] one sweep's tally, so the two modes can be compared rather
 * than merely printed one after the other. */
typedef struct {
    long long total, n_succeeded, n_silent, n_signalled, n_anomaly;
    long long n_other, first_other_n; /* 7: another diagnosis than out of memory */
    long long n_next, first_next_n;   /* 5: the next compile differs */
    long long n_fell;                 /* 10: a declared fallback's right answer */
    long long n_fbbad, first_fbbad_n, first_fbbad_code;   /* 11, 12 */
    long long n_memo, first_memo_n;   /* R-1: a DFA memo arena live at return */
    long long first_succeeded_n, first_silent_n, first_signal_n, first_signal_code;
    /* [K155] diagnosed refusals that stranded heap: how many, the first N,
     * its byte balance and the forced allocation's site */
    long long n_leaked, first_leaked_n, first_leaked_bytes;
    char      first_leaked_site[96];
} Tally;


/* The trials of a sweep over from..to, ascending: every `step`th call, and
 * with `aimed` each call under a row of alloc_fallbacks.tsv besides, which no
 * sampling may miss, and each made for a listing (K293). */
static long long *trial_list(long long from, long long to, long long step, int aimed, long long *count)
{
    long long *n = malloc((size_t)(to - from + 2) * sizeof *n);   /* never none */
    *count = 0;
    if (!n) return NULL;
    for (long long i = from; i <= to; i++)
        if ((i - from) % step == 0 ||
            (aimed && i <= TRACE_CAP && (alloc_row[i] || list_run[i]))) n[(*count)++] = i;
    return n;
}

/* Returns 0 if the profiling pass failed (nothing was swept). */
static int sweep_mode(const Witness *w, int sust, Tally *t)
{
    memset(t, 0, sizeof *t);
    t->first_succeeded_n = t->first_silent_n = t->first_signal_n = -1;
    t->first_leaked_n = -1;
    t->first_signal_code = -1;

    free(ref_text);
    free(ref_said);
    memset(alloc_row, 0, sizeof alloc_row);
    memset(list_run, 0, sizeof list_run);
    memset(list_ask, 0, sizeof list_ask);
    listing = nlisting = asking = 0;
    trace_on = 1; call_n = 0;
    say_start();
    ref_text = w->run ? NULL : witness_answer(w);
    ref_said = say_end();
    trace_on = 0;
    const long long traced = call_n;
    live_reset();
    long long total = profile(w);
    if (total == 0 && w->lent_window)
        return 1;   /* [K163] the empty lent window: report() prints its INFO line */
    if (total <= 0) {
        bad("%s: profiling pass did not succeed cleanly (K=%lld; a failed compile, or one that left heap live after pcrec_output_free) -- cannot sweep", w->name, total);
        return 0;
    }
    if (!w->run && !arena_mode && (total != traced || total > TRACE_CAP)) {
        bad("%s: %lld allocations, %lld in the traced run (it holds %d): the trace names other calls than the trials fail",
            w->name, total, traced, TRACE_CAP);
        return 0;
    }
    t->total = total;
    long long n_from = 1, n_to = total;
    if (w->decline_window) {
        /* W8: no optional build declined in the profiling pass is a witness
         * that stopped reaching its window (K35): a FAIL, never a sweep of
         * nothing */
        if (prof_lo < 0 || prof_hi <= prof_lo) {
            bad("%s: the profiling pass saw NO optional DFA build decline (window %lld..%lld): "
                "the witness no longer reaches the decline frame", w->name, prof_lo, prof_hi);
            return 0;
        }
        n_from = prof_lo + 1;
        n_to = prof_hi;
        t->total = n_to - n_from + 1;
        printf("INFO: %s: decline window = allocations %lld..%lld of %lld\n",
               w->name, n_from, n_to, total);
    }

    /* Full histogram, not just the first miss: "succeeded anyway" and
     * "killed by a signal" are DIFFERENT findings (K7's abort() class vs.
     * a masked-retry class) and a reader must be able to tell which
     * population is which without re-running the sweep by hand. */
    /* W8: every allocation site in the window, with its trial count (the
     * gate's "every allocation on the path, by file:line") */
    enum { DW_SITES = 64 };
    char dw_site[DW_SITES][96];
    long long dw_cnt[DW_SITES];
    int dw_n = 0;
    Trial run[JOBS_MAX];
    const long long step = w->max_trials ? (n_to - n_from) / w->max_trials + 1 : 1;
    long long count, started = 0;
    long long *const at = trial_list(n_from, n_to, step, !arena_mode, &count);
    if (!at) { bad("%s: no memory for the list of trials", w->name); return 0; }
    if (step > 1) {
        t->total = count;
        printf("INFO: %s: every %lldth of %lld allocations is a trial, and %lld with a declared fallback besides\n",
               w->name, step, total, count - ((n_to - n_from) / step + 1));
    }
    for (long long i = 0; i < count; i++) {
        const long long n = at[i];
        char site[96];
        long long leaked = 0;
        for (; started < count && started < i + jobs; started++)
            run[started % jobs] = trial_start(w, at[started], sust);
        int code = trial_end(run[i % jobs], site, sizeof site, &leaked);
        if (w->decline_window) {
            int k = 0;
            while (k < dw_n && strcmp(dw_site[k], site)) k++;
            if (k == dw_n && dw_n < DW_SITES) {
                snprintf(dw_site[dw_n], sizeof dw_site[dw_n], "%s", site);
                dw_cnt[dw_n++] = 0;
            }
            if (k < dw_n) dw_cnt[k]++;
        }
        if (code == 10) { t->n_fell++; alloc_fb.row[alloc_row[n] - 1].met++; continue; }
        if (code != 0 && show_sites)
            printf("  SITE %s mode=%s N=%lld code=%d at %s%s\n",
                   w->name, sust ? "sustained" : "single", n, code, site,
                   code == 4 ? " (stranded heap)" : "");
        if (code == 0) continue;
        if (code == 4) {
            if (t->first_leaked_n < 0) {
                t->first_leaked_n = n;
                t->first_leaked_bytes = leaked;
                snprintf(t->first_leaked_site, sizeof t->first_leaked_site, "%s", site);
            }
            t->n_leaked++;
            continue;
        }
        if (code == 2) { t->n_succeeded++; if (t->first_succeeded_n < 0) t->first_succeeded_n = n; }
        else if (code == 3) { t->n_silent++; if (t->first_silent_n < 0) t->first_silent_n = n; }
        else if (code == 7) { if (!t->n_other++) t->first_other_n = n; }
        else if (code == 11 || code == 12) { if (!t->n_fbbad++) { t->first_fbbad_n = n; t->first_fbbad_code = code; } }
        else if (code == 5) { if (!t->n_next++) t->first_next_n = n; }
        else if (code == 6) { t->n_memo++; if (!t->first_memo_n) t->first_memo_n = n; }
        else if (code >= 100) { t->n_signalled++; if (t->first_signal_n < 0) { t->first_signal_n = n; t->first_signal_code = code - 100; } }
        else t->n_anomaly++;
    }
    free(at);
    for (int k = 0; k < dw_n; k++)
        printf("INFO: %s: window site %s x%lld\n", w->name, dw_site[k], dw_cnt[k]);
    return 1;
}

/* The verdict lines. UNCHANGED WORDING in single-shot mode — section 2b of
 * tests/resource/run_resource_tests.sh greps 'KILLED THE PROCESS BY SIGNAL'
 * out of this output, and `make alloc`'s own driver counts '^PASS'/'^FAIL'
 * lines. The sustained mode's lines carry a ` [sustained]` tag so the two
 * sweeps are never confused in one log. */
static void report(const Witness *w, const Tally *t, int sust)
{
    const char *tag = sust ? " [sustained]" : "";
    long long bad_n = t->n_succeeded + t->n_silent + t->n_signalled
                    + t->n_anomaly + t->n_leaked + t->n_memo + t->n_other + t->n_next + t->n_fbbad;
    /* [K163] the lent window on the fixed tree: no trial point exists, which
     * is a reading, never a PASS (K35); a nonzero population is judged below
     * like any other (a stranded trial is the K163 class back) */
    if (w->lent_window && t->total == 0) {
        printf("INFO: %s%s: 0 trial points (the lent window is empty by construction after F4: "
               "a control only under sabotage S3654, not a gate)\n", w->name, tag);
        return;
    }
    /* [ARENA-SCOPES] the W7 control: a planted strand every trial must SEE */
    if (w->expect_all_stranded) {
        if (t->total >= w->min_total && t->n_leaked == t->total)
            ok("%s%s: all %lld trial(s) read STRANDED (the planted hand-kept arena): the window SEES a stranded arena",
               w->name, tag, t->total);
        else
            bad("%s%s: the planted strand was NOT seen: %lld trial(s), %lld read stranded (floor %lld): "
                "the hand-kept window or the stranded-heap property is blind",
                w->name, tag, t->total, t->n_leaked, w->min_total);
        return;
    }
    /* [D110] THE POPULATION FLOOR, checked before any verdict: a witness
     * that stopped reaching the compile, or whose allocation shape
     * collapsed, reports "every forced failure was diagnosed" over a
     * population that is no longer the one this check was written to sweep
     * (K35). It is a FLOOR, not an equality pin — set at half the measured
     * population, below which is exactly the hazard (an empty or shrunken
     * sweep) and above which is ordinary refactor churn this check has no
     * opinion about. See the [D110] comment on `min_total`'s own field. */
    if (t->total < w->min_total)
        bad("%s%s: the swept POPULATION fell BELOW its floor -- %lld forced allocations, floor %lld. "
            "Either this witness stopped reaching what it was written to sweep (K35 -- lower the "
            "floor only if that is wrong) or a real collapse in the compile's allocation shape needs "
            "investigating before any floor is touched",
            w->name, tag, t->total, w->min_total);
    if (bad_n == 0) {
        ok("%s%s: every one of %lld forced allocation failures was diagnosed (rc == -1, \"out of memory\"), never abort/signal/success, no stranded heap or open file, and the next compile is unchanged",
           w->name, tag, t->total - t->n_fell);
        if (t->n_fell)
            ok("%s%s: %lld more were answered whole by a fallback alloc_fallbacks.tsv declares, each line said at once",
               w->name, tag, t->n_fell);
        return;
    }
    if (t->n_fbbad)
        bad("%s%s: %lld of %lld forced allocations have a fallback in alloc_fallbacks.tsv and did not get its answer "
            "-- first at N=%lld: %s", w->name, tag, t->n_fbbad, t->total, t->first_fbbad_n,
            t->first_fbbad_code == 11 ? "refused" : "answered whole, but WHAT WAS TO BE SAID IS LOST or another text");
    if (t->n_signalled) {
        bad("%s%s: %lld of %lld forced allocations KILLED THE PROCESS BY SIGNAL (K7's abort() class) -- first at N=%lld, signal %lld",
            w->name, tag, t->n_signalled, t->total, t->first_signal_n, t->first_signal_code);
    }
    if (t->n_succeeded)
        bad("%s%s: %lld of %lld forced allocations were SUCCEEDED THROUGH anyway -- first at N=%lld (pcrec_compile returned 0 despite the Nth allocation call returning NULL)",
            w->name, tag, t->n_succeeded, t->total, t->first_succeeded_n);
    if (t->n_next)
        bad("%s%s: after %lld of %lld forced allocation failures the same compile, run again with none, gave another answer -- first at N=%lld",
            w->name, tag, t->n_next, t->total, t->first_next_n);
    if (t->n_silent) {
        bad("%s%s: %lld of %lld forced allocations were diagnosed with an EMPTY message -- first at N=%lld (rc == -1, err.msg[0] == 0)",
            w->name, tag, t->n_silent, t->total, t->first_silent_n);
    }
    if (t->n_other)
        bad("%s%s: %lld of %lld forced allocations were reported as SOMETHING ELSE than out of memory -- first at N=%lld: "
            "a landing ahead of compile_driver's FIT_L_BROKEN block answered the arrival (r304 UNROLL-1)",
            w->name, tag, t->n_other, t->total, t->first_other_n);
    if (t->n_memo && w->lent_window)
        bad("%s%s: %lld of %lld forced allocations through the LENT outer channel returned with the part's inner "
            "compile STRANDED (a DFA memo arena still holding a block; first N=%lld): the K163 strand -- a nested "
            "part compile allocated through the enclosing compile's error channel, so its failure landed at the "
            "OUTER recovery point and skipped the inner teardown. Sabotage S3654 plants exactly this",
            w->name, tag, t->n_memo, t->total, t->first_memo_n);
    else if (t->n_memo)
        bad("%s%s: %lld of %lld forced allocations returned with a DFA memo arena still holding a block (first N=%lld): "
            "compile_driver did not free cx->dfa_memo on that arrival, the premise of W7's memo exclusion (R-1)",
            w->name, tag, t->n_memo, t->total, t->first_memo_n);
    if (t->n_anomaly) {
        bad("%s%s: %lld of %lld forced allocations produced a wait() anomaly", w->name, tag, t->n_anomaly, t->total);
    }
    if (t->n_leaked) {
        /* [K155] the rule this reads: a builder live across a refusal is
         * arena-backed (src/core/NOTES.md); a heap one strands its block
         * on the longjmp. Rerun with --sites for every N's forced site. */
        bad("%s%s: %lld of %lld forced allocations were diagnosed but STRANDED HEAP -- first at N=%lld, "
            "%lld bytes still live after pcrec_compile returned -1 (forced failure at %s): a heap "
            "block was live across the refusal's longjmp",
            w->name, tag, t->n_leaked, t->total, t->first_leaked_n, t->first_leaked_bytes,
            t->first_leaked_site);
    }
}

/* ======================================================================
 * [W5] THE FORCE LOOP'S ARM — `pcrec --emit-facts`, an allocation failure
 * INSIDE a forced fact derivation (docs/design/dec_fallback.md §4.2, B0
 * deliverable 10; critB1 MAJOR-3).
 *
 * THE PROPERTY. Each FORCED ask (one only the listing made, after the
 * artifact and every stamp exist) runs under its OWN FAIL frame (r163 R-2:
 * src/facts/facts.c `pf_force_one`; before r163 it was compile.c's `forcing`
 * fit row, ahead of the K60 nomem row): a failure inside it becomes
 * `decline:force-failed` on that one fact and the loop goes on, so
 * `pcrec_emit_facts` still answers (non-NULL text) with exactly that row. W1-
 * W4 cannot reach the arm — they drive pcrec_compile(), which never forces —
 * and no corpus compile does either, so before W5 the arm had no witness.
 *
 * WHERE THE FAILING ALLOCATION MUST LAND, AND HOW THIS FILE KNOWS IT DID.
 * Forced derivations allocate only through the arena (src/facts/kset.c's
 * `pcrec_kset_walk`, four arena allocations of ~13n bytes), and the arena
 * only reaches malloc when its current block has no room — so whether a
 * given pattern's force loop allocates AT ALL is a property of the pattern,
 * found by probing (the witness pattern below), not of the fact. The loop's
 * allocations are located WITHOUT reading the output under test, by
 * DIFFING THE SITE TRACES of two profiling passes of the same pattern:
 *   (hook-less)  pcrec_compile_driver, facts_hook == NULL: the force loop is
 *                skipped (compile.c `if (facts_hook) pcrec_facts_force_all`);
 *   (hooked)     the same call with a no-op recording hook: the force loop
 *                runs, and the hook's entry gives the allocation count there.
 * The two traces (file:line of every allocation, in order) are identical up
 * to the first allocation of the force loop; that index d is the loop's
 * first call and `hooked_at - hookless_K` is its length L (the render-prefix
 * allocations after the loop are in both traces, which is why the two total
 * counts alone cannot place the loop). Trials N in [d, d+L) are IN the loop;
 * the control shares nothing with the listing text, and a THIRD pass
 * (pcrec_emit_facts itself) is cross-checked to reproduce the hooked trace
 * through the loop, so the numbering the trials use is the one measured.
 *
 *   in-loop trials   (N in [d, d+L))   must return text carrying EXACTLY ONE
 *                    `decline:force-failed` row. Anything else is a FAIL: NULL
 *                    (the per-ask frame did not receive the failure —
 *                    design §4.4 S-F0), text without the row, a signal.
 *   margin before    (the 6 calls before d: the compile's own last
 *                    allocations) must be DIAGNOSED (NULL + message): W1-W4's
 *                    own contract, so a regression that moves the arm's
 *                    reach upstream reads here.
 *   after the loop   (render prefix + the listing's own row rendering):
 *                    every trial is DIAGNOSED (NULL + message; a detached
 *                    buffer that cannot grow is refused, K99), and none shows
 *                    a force-failed row (a failure there is not a forced ask).
 *   FLOOR (K35)      the loop must contain at least W5_MIN_INLOOP calls. L is
 *                    1 for the chosen pattern (measured), so the floor is
 *                    the measured value, not half: below 1 there is nothing
 *                    left to assert. The floor applies to the population
 *                    actually asserted: if NO candidate reaches, the witness
 *                    FAILS here, loudly, rather than passing over an empty
 *                    population.
 *
 * WHICH PATTERN. Whether `(?:a?){N}`'s forced loop opens an arena block
 * depends on where N's arena usage falls against a block boundary, which
 * every change to the compiler's arena traffic shifts (kit unit M6 moved it:
 * {700} went from L=1 to L=0 while {600},{750} reached and {650},{690},{710},
 * {800} did not -- docs/dev/lanes/w5fix_report.md). A constant picked once is
 * therefore a coin that comes up again at the next shift ([MECH-REACH]). So
 * the witness MEASURES: w5_pick tries w5_counts in order, profiles each with
 * the hook-less/hooked pair above, and takes the first with L >= W5_MIN_INLOOP;
 * only when none reaches does it fail. The chosen pattern is printed.
 * Single-shot only: SUSTAINED mode would also fail the listing's own
 * rendering allocations after the loop, which is not a forced ask.
 * ====================================================================== */

#define W5_MARGIN     6
#define W5_MIN_INLOOP 1
#define W5_MIN_TOTAL  100   /* about half of the measured 190 ({600}; 220 at {700} before M6) */
/* The witness pattern is `(?:a?){N}` for the first N in this list whose forced
 * derivation allocates (see "WHICH PATTERN" above); w5_pattern is set by
 * w5_run. */
static const int w5_counts[] = { 700, 600, 750, 500, 900, 1000, 400, 1200, 300, 1500 };
static char w5_pattern_buf[48];
static const char *w5_pattern = "(?:a?){700}";
/* [r163 R-2] THE W5 ROWS. Row 0 is the malloc sweep below over the
 * `(?:a?){N}` family. Row 1, `eol`, is the forced `end_mark` derivation's
 * SUB-PARSE (`pcrec_eol_tail` re-enters the parser on `\Z`'s definition)
 * under --engine=vm, where no pass asks `end_mark`: every ARENA allocation
 * made while that sub-parse is open fails in turn (`sub_only`), and each
 * must answer with exactly one `decline:force-failed` row, on `end_mark`.
 * Arena allocations, not mallocs, because the sub-parse opens a block only
 * when one happens to fill there (a coin no fixed pattern keeps). The
 * per-ask frame's landing restores the parse context (the `parse-context`
 * row); under `make asan` nothing reads through a dead stack frame or a
 * stranded pointer. */
typedef struct {
    const char *name, *family;  /* `family` is a printf format with one %d */
    int         engine;         /* 0 = auto; else PCREC_ENGINE_* */
    const char *want_fact;      /* NULL: any fact */
} W5Row;
static const W5Row w5_rows[] = {
    { "W5 (force loop, --emit-facts)", "(?:a?){%d}", 0, NULL },
    { "W5 eol (end_mark's sub-parse in the force loop, --engine=vm)", "abc$",
      PCREC_ENGINE_VM, "end_mark" },
};
#define W5_EOL_MIN 3   /* the sub-parse's arena allocations, floor (K35); measured value printed */
static const W5Row *w5_row = &w5_rows[0];

typedef struct { long long n; const char *f[TRACE_CAP]; int l[TRACE_CAP]; } Trace;
static Trace tr_hookless, tr_hooked, tr_emit;
static long long hooked_at = -1;

static void w5_hook(Ctx *cx, PcrecListing *out)
{
    (void)cx; (void)out;
    hooked_at = call_n;
}

static void w5_save(Trace *t)
{
    t->n = call_n < TRACE_CAP ? call_n : TRACE_CAP;
    memcpy(t->f, tr_file, (size_t)t->n * sizeof t->f[0]);
    memcpy(t->l, tr_line, (size_t)t->n * sizeof t->l[0]);
}

static int w5_same(const Trace *a, const Trace *b, long long i)
{
    return a->l[i] == b->l[i] && !strcmp(a->f[i], b->f[i]);
}

/* mode 0 = hook-less driver, 1 = hooked driver, 2 = pcrec_emit_facts.
 * In-process (a profiling pass never fails, so there is nothing to
 * isolate). Returns the total allocation count, or -1 on any anomaly. */
static long long w5_profile(int mode, Trace *t)
{
    pcrec_options o;
    pcrec_default_options(&o);
    o.header_name = NULL;
    if (w5_row->engine) o.engine = w5_row->engine;
    pcrec_error err; memset(&err, 0, sizeof err);
    fail_at = 0; sustained = 0; call_n = 0; trace_on = 1; hooked_at = -1;
    int ok_run;
    if (mode == 2) {
        char *txt = pcrec_emit_facts(w5_pattern, &o, NULL, NULL, NULL, 0, &err);
        ok_run = txt != NULL;
        free(txt);
    } else {
        pcrec_output out; memset(&out, 0, sizeof out);
        ok_run = pcrec_compile_driver(w5_pattern, &o, &out, &err, NULL, NULL, NULL,
                                      mode == 1 ? w5_hook : NULL, NULL, NULL) == 0;
        if (ok_run) pcrec_output_free(&out);
    }
    trace_on = 0;
    long long total = call_n;
    if (!ok_run || total <= 0 || total > TRACE_CAP) return -1;
    w5_save(t);
    return total;
}

/* [r165 R-2] THE ABSENT VALUE: read after the force loop by the facts
 * hook of a second, identical driver run (the same allocation fails: the
 * `sub_only` count restarts), `end_mark` cached `absent` must hold its EMPTY
 * value, never the failed derivation's partial one (the per-ask landing
 * left `ntails 1, complete true, tail` at r165). -1 = not absent, 0 = empty,
 * 1 = a partial value. */
static int em_partial = -1;

static void em_hook(Ctx *cx, PcrecListing *out)
{
    (void)out;
    const PatFacts *pf = &cx->job->pf;
    const EndMark *em = &pf->end_mark;
    em_partial = pf->why[PF_END_MARK].status != PF_ST_ABSENT ? -1
               : em->ntails != 0 || em->complete || em->tail || em->body ? 1 : 0;
}

/* One trial: the Nth allocation of a real pcrec_emit_facts fails.
 * Child verdicts: 20 = text with exactly one force-failed row,
 * 21 = text without it, 22 = NULL + message, 23 = NULL, no message,
 * 24 = (the `eol` row) 20, but `end_mark` kept a partial value (r165 R-2).
 * `*on_want` (optional) is set when the one row is the row's `want_fact`. */
static int w5_trial(long long n, char *site_out, size_t site_cap, int *on_want)
{
    int pipefd[2];
    if (pipe(pipefd) != 0) return -1;
    fflush(stdout);   /* a child must not inherit (and re-print) the parent's buffer */
    fflush(stderr);
    pid_t pid = fork();
    if (pid < 0) { close(pipefd[0]); close(pipefd[1]); return -1; }
    if (pid == 0) {
        close(pipefd[0]);
        if (sub_only) { arena_fail_at = n; arena_n = 0; fail_at = 0; }
        else fail_at = n;
        sustained = 0; call_n = 0; fail_site[0] = 0; trace_on = 0;
        pcrec_options o; pcrec_default_options(&o);
        if (w5_row->engine) o.engine = w5_row->engine;
        pcrec_error err; memset(&err, 0, sizeof err);
        char *txt = pcrec_emit_facts(w5_pattern, &o, NULL, NULL, NULL, 0, &err);
        int code, want = 0;
        if (txt) {
            int rows = 0;
            const char *row = NULL;
            for (const char *p = txt; (p = strstr(p, "decline:force-failed")); p++) { rows++; row = p; }
            code = rows == 1 ? 20 : 21;
            if (rows == 1 && w5_row->want_fact) {
                /* the row's line: `<encoding>\t<fact>\t...` */
                const char *ls = row;
                while (ls > txt && ls[-1] != '\n') ls--;
                const char *f = strchr(ls, '\t');
                size_t wl = strlen(w5_row->want_fact);
                want = f && strncmp(f + 1, w5_row->want_fact, wl) == 0 && f[1 + wl] == '\t';
            }
        } else {
            code = err.msg[0] ? 22 : 23;
        }
        if (code == 20 && sub_only) {
            pcrec_output out; memset(&out, 0, sizeof out);
            arena_n = 0; em_partial = -1;
            memset(&err, 0, sizeof err);
            if (pcrec_compile_driver(w5_pattern, &o, &out, &err, NULL, NULL, NULL,
                                     em_hook, NULL, NULL) == 0)
                pcrec_output_free(&out);
            if (em_partial != 0) code = 24;
        }
        ChildReport rep; memset(&rep, 0, sizeof rep);
        rep.total = code;
        rep.win_lo = want;
        memcpy(rep.site, fail_site, sizeof rep.site);
        ssize_t wr = write(pipefd[1], &rep, sizeof rep); (void)wr;
        _exit(0);
    }
    close(pipefd[1]);
    ChildReport rep; memset(&rep, 0, sizeof rep);
    ssize_t r = read(pipefd[0], &rep, sizeof rep);
    close(pipefd[0]);
    int status;
    waitpid(pid, &status, 0);
    if (site_out && site_cap)
        snprintf(site_out, site_cap, "%s", r == (ssize_t)sizeof rep && rep.site[0] ? rep.site : "(no report)");
    if (on_want) *on_want = r == (ssize_t)sizeof rep && rep.win_lo == 1;
    if (WIFSIGNALED(status)) return 100 + WTERMSIG(status);
    if (r != (ssize_t)sizeof rep || !WIFEXITED(status)) return -1;
    return (int)rep.total;
}

static long long w5_first_diff(void)
{
    long long d = 1;
    while (d <= tr_hookless.n && d <= tr_hooked.n && w5_same(&tr_hookless, &tr_hooked, d - 1)) d++;
    return d;
}

static void w5_run_row(void)
{
    const char *nm = w5_row->name;
    long long k_less = 0, k_hook = 0, hooked_n = 0, k_emit = 0, L = 0;
    int tried = 0;
    for (size_t c = 0; c < sizeof w5_counts / sizeof w5_counts[0]; c++) {
        snprintf(w5_pattern_buf, sizeof w5_pattern_buf, w5_row->family, w5_counts[c]);
        w5_pattern = w5_pattern_buf;
        k_less = w5_profile(0, &tr_hookless);
        k_hook = w5_profile(1, &tr_hooked);
        hooked_n = hooked_at;
        tried++;
        L = k_less > 0 && k_hook > 0 && hooked_n > 0 ? hooked_n - k_less : 0;
        if (L >= W5_MIN_INLOOP) break;
        printf("NOTE: %s: candidate '%s' does not reach the arm (loop allocates %lld time(s)); trying the next\n",
               nm, w5_pattern, L);
    }
    k_emit = w5_profile(2, &tr_emit);
    if (k_less <= 0 || k_hook <= 0 || k_emit <= 0 || hooked_n <= 0) {
        bad("%s: a profiling pass did not succeed cleanly (hookless K=%lld, hooked K=%lld, emit K=%lld, hook entry %lld) -- cannot place the loop",
            nm, k_less, k_hook, k_emit, hooked_n);
        return;
    }
    /* d: 1-based index of the first call where the hooked trace leaves the
     * hook-less one. L: the loop's length. */
    long long d = w5_first_diff();
    if (L < W5_MIN_INLOOP) {
        bad("%s: none of the %d candidate patterns (last '%s') makes the force loop allocate (floor %d) -- this witness stopped reaching the arm (K35): extend w5_counts or find a pattern whose forced derivation opens an arena block",
            nm, tried, w5_pattern, W5_MIN_INLOOP);
        return;
    }
    printf("NOTE: %s: using pattern '%s' (candidate %d of %d; loop length L=%lld)\n",
           nm, w5_pattern, tried, (int)(sizeof w5_counts / sizeof w5_counts[0]), L);
    /* The numbering cross-check: the emit_facts pass reproduces the hooked
     * trace through the loop (same pre-loop allocations, same loop). */
    for (long long i = 0; i < d - 1 + L && i < tr_emit.n; i++)
        if (!w5_same(&tr_emit, &tr_hooked, i)) {
            bad("%s: pcrec_emit_facts's allocation trace diverges from the hooked driver's at call %lld -- the loop's numbering cannot be trusted", nm, i + 1);
            return;
        }
    if (k_emit < W5_MIN_TOTAL)
        bad("%s: the swept POPULATION fell BELOW its floor -- %lld allocations, floor %d (K35)", nm, k_emit, W5_MIN_TOTAL);

    long long lo = d > W5_MARGIN ? d - W5_MARGIN : 1;
    long long n_in = 0, in_bad = 0, margin_bad = 0, post_total = 0, post_sig = 0,
              post_other = 0, post_forcefail = 0;
    for (long long n = lo; n <= k_emit; n++) {
        char site[96];
        int code = w5_trial(n, site, sizeof site, NULL);
        int in = n >= d && n < d + L;
        if (in) {
            n_in++;
            if (code != 20) {
                in_bad++;
                bad("%s: N=%lld is IN the force loop (failing site %s) and the listing %s -- expected rc 0 with exactly one `decline:force-failed` row (code %d)",
                    nm, n, site,
                    code == 22 ? "was REFUSED (NULL + message: the per-ask FAIL frame did not receive it)"
                  : code == 23 ? "failed with an EMPTY message"
                  : code == 21 ? "answered WITHOUT a force-failed row"
                  : code >= 100 ? "KILLED THE PROCESS BY SIGNAL" : "had a wait() anomaly",
                    code);
            } else if (show_sites) {
                printf("  SITE %s N=%lld in-loop at %s -> force-failed row\n", nm, n, site);
            }
        } else if (n < d) {
            if (code != 22) {
                margin_bad++;
                bad("%s: N=%lld (pre-loop margin, site %s) was not DIAGNOSED (code %d; 22 = NULL + message)", nm, n, site, code);
            }
        } else {
            post_total++;
            if (code >= 100) post_sig++;
            else if (code == 20) post_forcefail++;
            else if (code != 22) post_other++;
        }
    }
    if (post_forcefail)
        bad("%s: %lld post-loop trial(s) showed a force-failed row -- a failure outside the loop must never be reported as a forced ask's", nm, post_forcefail);
    /* [K99] the listing's own rendering, after the loop: its buffers belong
     * to no compile, and until K99 9 of these 11 trials aborted. */
    if (post_sig || post_other || post_total < 1)
        bad("%s: of the %lld post-loop (render-prefix + listing-rendering) trials, %lld were killed by a signal and %lld misbehaved -- expected NULL and a message on every one",
            nm, post_total, post_sig, post_other);
    else
        ok("%s: every one of the %lld post-loop (render-prefix + listing-rendering) trials was diagnosed",
           nm, post_total);
    if (!in_bad && !margin_bad && !post_forcefail && n_in >= W5_MIN_INLOOP)
        ok("%s: of %lld in-loop forced allocation failure(s) (calls %lld..%lld of %lld, pattern '%s'), every one answered rc 0 with exactly one `decline:force-failed` row; %lld pre-loop margin trials diagnosed",
           nm, n_in, d, d + L - 1, k_emit, w5_pattern, (long long)(d - lo));
}

/* Row `eol`: the population is the sub-parse's arena allocations in a
 * profiling child (no failure), counted by the `sub_only` wrap; each is then
 * failed in its own child. */
static void w5_eol_run(void)
{
    const char *nm = w5_row->name;
    w5_pattern = w5_row->family;
    sub_only = 1;
    int n_sub;
    /* the profiling count: a run that fails nothing, in-process */
    {
        pcrec_options o; pcrec_default_options(&o);
        o.engine = w5_row->engine;
        pcrec_error err; memset(&err, 0, sizeof err);
        arena_fail_at = 0; arena_n = 0; fail_at = 0;
        char *txt = pcrec_emit_facts(w5_pattern, &o, NULL, NULL, NULL, 0, &err);
        n_sub = txt ? (int)arena_n : -1;
        free(txt);
    }
    if (n_sub < W5_EOL_MIN) {
        bad("%s: the sub-parse window holds %d arena allocation(s), floor %d -- the forced end_mark derivation no longer re-enters the parser on '%s' (K35)",
            nm, n_sub, W5_EOL_MIN, w5_pattern);
        sub_only = 0;
        return;
    }
    int bad_n = 0;
    for (int n = 1; n <= n_sub; n++) {
        int on = 0;
        int code = w5_trial(n, NULL, 0, &on);
        if (code != 20 || !on) {
            bad_n++;
            bad("%s: sub-parse arena allocation %d of %d failed and the listing %s (code %d) -- expected rc 0 with exactly one `decline:force-failed` row, on end_mark",
                nm, n, n_sub,
                code == 20 ? "marked ANOTHER fact" : code == 22 ? "was REFUSED"
              : code == 24 ? "kept the failed derivation's PARTIAL end_mark value, or the second run did not cache it absent (r165 R-2)"
              : code == 21 ? "answered without exactly one force-failed row"
              : code >= 100 ? "KILLED THE PROCESS BY SIGNAL" : "misbehaved", code);
        }
    }
    if (!bad_n)
        ok("%s: every one of the %d arena allocations inside the sub-parse ('%s') failed in turn answered rc 0 with exactly one `decline:force-failed` row, on end_mark, its cached value the EMPTY one (r165 R-2)",
           nm, n_sub, w5_pattern);
    sub_only = 0;
    arena_fail_at = 0;
}

/* [K99] W10: EVERY OTHER ENTRY. The texts the library builds OUTSIDE a
 * compile, by a buffer no compile owns (the two public ones, the internal
 * ones the CLI prints), and the compiles that read files. Each allocation of
 * each is failed in turn, in a child, alone and (--both, --sustained) with
 * every one after it; and
 * so is each arena allocation made under a landing, which a malloc count
 * reaches only where a block happens to fill (K226). The answer is NULL (with
 * "out of memory" where the entry has a `pcrec_error`), never a signal and
 * never a text, the whole one included: a failure that was swallowed on the
 * way to the right answer is swallowed on the way to a wrong one too; nothing stays allocated or open; and
 * the same entry asked again answers what it always did. */
static pcrec_error w10_err;
static int w10_dissent;
static RxtSource *w10_src;
static char *w10_rxt(void)      { return pcrec_rxt_source_tsv(w10_src); }
static char *w10_syntax(void)   { return pcrec_syntax_tsv(0); }
static char *w10_defs(void)     { return pcrec_definitions_tsv(0); }
static char *w10_name(void)     { return pcrec_find_list_name("default", NULL, &w10_err); }
static char *w10_canon(void)    { return pcrec_find_list_view("default", NULL, "canonical", &w10_err); }
static char *w10_decoded(void)  { return pcrec_find_list_view("default", NULL, "decoded", &w10_err); }
static char *w10_explain(void)  { return pcrec_syntax_explain("(?=", 0, &w10_dissent, &w10_err); }
static char *w10_probe(void)    { return pcrec_probe_ask("result", "\\K", &w10_err); }
static char *w10_meas(void)     { return pcrec_meas_list(NULL, NULL, NULL, &w10_err); }
static char *w10_callouts(void)
{
    pcrec_options o; pcrec_default_options(&o);
    o.features = "all";
    return pcrec_list_callouts("a(?C1)b(?C2)c", &o, NULL, NULL, "rx", &w10_err);
}
static char *w10_subst(void)
{
    PcrecSubstOptions o = { "rx", "rx.h", PCREC_ENC_BYTE, true };
    pcrec_output out = { 0 };
    if (pcrec_subst_compile("[$1]", 4, &o, &out, &w10_err) != 0) return NULL;
    pcrec_inject_free_at(out.h_src, __FILE__, __LINE__);
    return out.c_src;
}
/* The analysis-file fixtures (review r312 F1, F3): an `-I` directory holding
 * one bundle that includes the built-in `default`, and a source that names it
 * on a target; and a source that draws definitions from a library, which has
 * an `include` of its own. Written by w10_fixtures(), removed at the end of
 * w10_run(). */
static const char w10_bundle[] =
    "analysis incd\n"
    "    include <default>\n"
    "    freq\n"
    "        question q\n"
    "        reader byte-rate\n"
    "        analyzer authored\n"
    "        encoding bytes\n"
    "        serves byte-rate when utf8 via unigram\n"
    "        row 20 703\n"
    "        row 2e 14\n"
    "        row 51 5\n"
    "        row 64 4003\n"
    "        provenance\n"
    "            source authored\n"
    "            retrieved 2026-10-17\n";
static const char w10_target[] =
    "config c\n  analysis incd\n\ntarget t = one with c\n\n"
    "pattern a(b|c)+d\nname one\nm \"abd\" 0 3\n";
static const char w10_entry[] =
    "lib \"l.rxt\"\ninclude \"f.rxt\"\n\ntarget t = one\n\n"
    "pattern (?&two)x|c\nname one\nfeatures all\nm \"bx\" 0 2\n";
static const char w10_lib[] = "include \"g.rxt\"\n\npattern b+\nname two\nm \"b\" 0 1\n";
/* the same library, by a spelling so long that its lines resolve from the real
 * path of its directory (`line_dir`) */
#define DOTS "././././././././././././././././././././././././././././././././"
static const char w10_far[] =
    "lib \"" DOTS DOTS DOTS DOTS DOTS "l.rxt\"\n\ntarget t = one\n\n"
    "pattern (?&two)x|c\nname one\nfeatures all\nm \"bx\" 0 2\n";
static const char w10_frag_f[] = "pattern c|d\nname three\nm \"c\" 0 1\n";
static const char w10_frag_g[] = "pattern z\nname four\nm \"z\" 0 1\n";
/* A file that two directories of a search hold, and one that shadows a
 * built-in table: a directory that could not be asked is not one without it. */
static const char w10_search[] =
    "lib \"dd.rxt\"\n\ntarget t = one\n\npattern x(?&dd)y\nname one\nfeatures all\nm \"xay\" 0 3\n";
static const char w10_dd_a[] = "pattern a+\nname dd\nm \"a\" 0 1\n";
static const char w10_dd_b[] = "pattern b+\nname dd\nm \"b\" 0 1\n";
static const struct { const char *file, *text; } w10_files[] = {
    { "w.rxt", w10_far },
    { "s.rxt", w10_search }, { "la/dd.rxt", w10_dd_a }, { "lb/dd.rxt", w10_dd_b },
    { "incd.rxt", w10_bundle }, { "t.rxt", w10_target }, { "e.rxt", w10_entry },
    { "l.rxt", w10_lib }, { "f.rxt", w10_frag_f }, { "g.rxt", w10_frag_g },
};
enum { W10_NFILES = sizeof w10_files / sizeof w10_files[0] };
static char w10_dir[400], w10_target_path[480], w10_entry_path[480], w10_far_path[480];
static const char *w10_incdirs[] = { w10_dir, NULL };
static const char *const w10_subdirs[] = { "la", "lb", "sh" };
enum { W10_NSUB = sizeof w10_subdirs / sizeof w10_subdirs[0] };
static char w10_sub[W10_NSUB][480], w10_search_path[480], w10_shadow_path[500];
static const char *w10_libdirs[] = { w10_sub[0], w10_sub[1], NULL };
static const char *w10_shadirs[] = { w10_sub[2], NULL };

static int w10_write(const char *path, const char *text)
{
    FILE *f = fopen(path, "w");
    if (!f) return -1;
    const int bad_w = fputs(text, f) < 0;
    return fclose(f) || bad_w ? -1 : 0;
}

static int w10_fixtures(void)
{
    const char *td = getenv("TMPDIR");
    snprintf(w10_dir, sizeof w10_dir, "%s/alloc_check.d.XXXXXX", td && *td ? td : "/var/tmp");
    if (!mkdtemp(w10_dir)) return -1;
    snprintf(w10_target_path, sizeof w10_target_path, "%s/t.rxt", w10_dir);
    snprintf(w10_entry_path, sizeof w10_entry_path, "%s/e.rxt", w10_dir);
    snprintf(w10_search_path, sizeof w10_search_path, "%s/s.rxt", w10_dir);
    snprintf(w10_far_path, sizeof w10_far_path, "%s/w.rxt", w10_dir);
    for (size_t i = 0; i < W10_NSUB; i++) {
        snprintf(w10_sub[i], sizeof w10_sub[i], "%s/%s", w10_dir, w10_subdirs[i]);
        if (mkdir(w10_sub[i], 0700)) return -1;
    }
    /* the bundle under the name of a built-in one */
    static char shadow[sizeof w10_bundle];
    snprintf(w10_shadow_path, sizeof w10_shadow_path, "%s/log.rxt", w10_sub[2]);
    snprintf(shadow, sizeof shadow, "analysis log\n%s", strchr(w10_bundle, '\n') + 1);
    if (w10_write(w10_shadow_path, shadow)) return -1;
    for (size_t i = 0; i < W10_NFILES; i++) {
        char path[480];
        snprintf(path, sizeof path, "%s/%s", w10_dir, w10_files[i].file);
        if (w10_write(path, w10_files[i].text)) return -1;
    }
    return 0;
}

static char *w10_file(void)
{
    return pcrec_find_list_file(w10_target_path, w10_incdirs, NULL, &w10_err);
}
static char *w10_included(void) { return pcrec_find_list_view("incd", w10_incdirs, "decoded", &w10_err); }
/* a listing with part-layout rows: its text is spliced from a second buffer */
static char *w10_facts(void)
{
    pcrec_options o; pcrec_default_options(&o);
    return pcrec_emit_facts("a(b|c)+d", &o, NULL, NULL, NULL, 0, &w10_err);
}
/* A listing of a compile that runs twice (src/core/compile.c `compile_fitted`): the
 * first run's artifact is held with its listing until the second has one too, and one
 * of the two ships. What the compile says of its size is read where the trial or the
 * sweep keeps it, and goes nowhere else. */
static char *w10_facts_twice(const char *pattern, int enc)
{
    pcrec_options o; pcrec_default_options(&o);
    o.encoding = enc;
    o.features = "all";
    const int mine = say_was < 0;
    if (mine) say_start();
    char *t = pcrec_emit_facts(pattern, &o, NULL, NULL, NULL, 0, &w10_err);
    if (mine) free(say_end());
    return t;
}
static char *w10_facts_held(void)    { return w10_facts_twice("(?:^|\\s)\\p{L}+\\d", PCREC_ENC_UTF8); }
static char *w10_facts_dropped(void) { return w10_facts_twice("(?:^|x)[ab]*a[ab]{12}c", PCREC_ENC_BYTE); }
/* a template whose case region is written through the utf8 helpers */
static char *w10_region(void)
{
    PcrecSubstOptions o = { "rx", "rx.h", PCREC_ENC_UTF8, true };
    pcrec_output out = { 0 };
    if (pcrec_subst_compile("\\U$1\\E", 6, &o, &out, &w10_err) != 0) return NULL;
    pcrec_inject_free_at(out.h_src, __FILE__, __LINE__);
    return out.c_src;
}
/* The public compile with `o`; its `.c`, the header given back. */
static char *w10_pcrec_compile(const char *pattern, const pcrec_options *o)
{
    pcrec_output out = { 0 };
    if (pcrec_compile(pattern, o, &out, &w10_err) != 0) return NULL;
    pcrec_inject_free_at(out.h_src, __FILE__, __LINE__);
    return out.c_src;
}
/* K227: reading an analysis file from `analysis_dirs` */
static char *w10_compile(void)
{
    pcrec_options o; pcrec_default_options(&o);
    o.analysis = "incd";
    o.analysis_dirs = w10_incdirs;
    return w10_pcrec_compile("abc", &o);
}
/* the same from the caller's own text, which outranks a directory */
static char *w10_compile_source(void)
{
    pcrec_options o; pcrec_default_options(&o);
    o.analysis = "incd";
    o.analysis_source = w10_bundle;
    o.analysis_source_len = sizeof w10_bundle - 1;
    o.header_name = "rx.h";
    return w10_pcrec_compile("abc", &o);
}
/* the file read again by each attempt of the unroll ladder: a trial whose
 * read ran out of memory is not a factor that does not fit */
static const char w10_nest[] = "(((((((ab|c){7}){7}){7}){7}){7}){7}){7}";
static char *w10_compile_ladder(void)
{
    pcrec_options o; pcrec_default_options(&o);
    o.engine = PCREC_ENGINE_VM;
    o.analysis = "incd";
    o.analysis_dirs = w10_incdirs;
    return w10_pcrec_compile(w10_nest, &o);
}
/* the same of the caller's own text */
static char *w10_ladder_source(void)
{
    pcrec_options o; pcrec_default_options(&o);
    o.engine = PCREC_ENGINE_VM;
    o.analysis = "incd";
    o.analysis_source = w10_bundle;
    o.analysis_source_len = sizeof w10_bundle - 1;
    return w10_pcrec_compile(w10_nest, &o);
}
/* an analysis file that shadows a built-in one */
static char *w10_compile_shadow(void)
{
    pcrec_options o; pcrec_default_options(&o);
    o.analysis = "log";
    o.analysis_dirs = w10_shadirs;
    return w10_pcrec_compile("abc", &o);
}
/* a measurement set read from a file, and its listing */
static char w10_set_path[600];
static char *w10_compile_set(void)
{
    pcrec_options o; pcrec_default_options(&o);
    o.measures = w10_set_path;
    return w10_pcrec_compile("abc", &o);
}
/* the same, read again by each attempt of the unroll ladder */
static char *w10_ladder_set(void)
{
    pcrec_options o; pcrec_default_options(&o);
    o.engine = PCREC_ENGINE_VM;
    o.measures = w10_set_path;
    return w10_pcrec_compile(w10_nest, &o);
}
static char *w10_meas_set(void) { return pcrec_meas_list(w10_set_path, NULL, "canonical", &w10_err); }
/* what a file operand runs: the entry, its fragments and its library read and
 * resolved, the target compiled with the definitions it calls */
static char *w10_build_src(RxtSource *src, const char *const *dirs, size_t ndirs)
{
    RxtTarget *ts = NULL;
    size_t nt = 0;
    pcrec_output out = { 0 };
    if (src && pcrec_rxt_source_resolve(src, dirs, ndirs, &ts, &nt, &w10_err) == 0 && nt == 1) {
        pcrec_options o; pcrec_default_options(&o);
        o.features = "all";
        (void)pcrec_compile_defs(ts[0].pattern, &o, ts[0].defs, NULL, &out, &w10_err);
    }
    pcrec_rxt_source_free(src);
    return out.c_src;
}
static char *w10_build_of(const char *path, const char *const *dirs, size_t ndirs)
{
    return w10_build_src(pcrec_rxt_source_parse(path, &w10_err, NULL), dirs, ndirs);
}
static char *w10_build(void)  { return w10_build_of(w10_entry_path, NULL, 0); }
static char *w10_build_far(void) { return w10_build_of(w10_far_path, NULL, 0); }
/* a library that two `--lib-path` directories hold: the first one's is built */
static char *w10_found(void)  { return w10_build_of(w10_search_path, w10_libdirs, 2); }
/* `--include-block`'s graph: the fragment it names, by its real path */
static char *w10_reach(void)
{
    RxtSource *src = pcrec_rxt_source_parse(w10_entry_path, &w10_err, NULL);
    const RxtReach *g = src ? pcrec_rxt_reach_fragments(src, &w10_err) : NULL;
    StrBuf sb = { 0 };
    for (size_t i = 0; g && i < g->n; i++) pcrec_sb_printf(&sb, "%s %s\n", g->e[i].kind, g->e[i].to_real);
    pcrec_rxt_source_free(src);
    return g ? pcrec_sb_take_err(&sb, &w10_err) : NULL;
}

/* `entry`: the function of lib/pcrec.h the row drives, or NULL. `files`: the
 * file calls it makes, at least: measured 2026-12-23, less the entries a
 * directory may give before the one looked for. A row of 0 makes none. `most`:
 * at most this many trials a mode, spread evenly (0: every allocation is one),
 * beside every allocation made for a listing. `lists`: how many runs of the entry
 * write a listing; `ships`: which of them ships, 1 on. */
typedef struct { const char *name; char *(*fn)(void); int has_err; const char *entry; int files; int most; int lists; int ships; } W10Row;
static const W10Row w10_rows[] = {
    { "pcrec_find_list_file",   w10_file,              1, NULL, 23, 0, 0, 0 },
    { "pcrec_find_list_view decoded, included", w10_included, 1, NULL, 22, 0, 0, 0 },
    { "pcrec_emit_facts with parts", w10_facts,        1, NULL, 0, 0, 1, 1 },
    { "pcrec_emit_facts, the first of two runs ships", w10_facts_held, 1, NULL, 0, 200, 2, 1 },
    { "pcrec_emit_facts, the second of two runs ships", w10_facts_dropped, 1, NULL, 0, 200, 2, 2 },
    { "pcrec_subst_compile, utf8 case region", w10_region, 1, NULL, 0, 0, 0, 0 },
    { "pcrec_compile with an analysis file", w10_compile, 1, "pcrec_compile", 20, 0, 0, 0 },
    { "pcrec_compile with an analysis text", w10_compile_source, 1, "pcrec_compile", 0, 0, 0, 0 },
    { "pcrec_compile, an analysis file in the unroll ladder", w10_compile_ladder, 1, "pcrec_compile", 140, 0, 0, 0 },
    { "pcrec_compile with a measurement set file", w10_compile_set, 1, "pcrec_compile", 2, 0, 0, 0 },
    { "pcrec_compile, an analysis text in the unroll ladder", w10_ladder_source, 1, "pcrec_compile", 0, 0, 0, 0 },
    { "pcrec_compile, a measurement set file in the unroll ladder", w10_ladder_set, 1, "pcrec_compile", 14, 0, 0, 0 },
    { "pcrec_compile, an analysis file that shadows a built-in one", w10_compile_shadow, 1, "pcrec_compile", 11, 0, 0, 0 },
    { "a file operand's build", w10_build,             1, NULL, 20, 0, 0, 0 },
    { "a build whose library has a long spelling", w10_build_far, 1, NULL, 14, 0, 0, 0 },
    { "a build whose library two directories hold", w10_found, 1, NULL, 10, 0, 0, 0 },
    { "pcrec_rxt_reach_fragments", w10_reach,          1, NULL, 9, 0, 0, 0 },
    { "pcrec_limits_tsv (public)",      pcrec_limits_tsv,      0, "pcrec_limits_tsv", 0, 0, 0, 0 },
    { "pcrec_cpu_targets_tsv (public)", pcrec_cpu_targets_tsv, 0, "pcrec_cpu_targets_tsv", 0, 0, 0, 0 },
    { "pcrec_axes_tsv",         pcrec_axes_tsv,        0, NULL, 0, 0, 0, 0 },
    { "pcrec_rxt_schema_tsv",   pcrec_rxt_schema_tsv,  0, NULL, 0, 0, 0, 0 },
    { "pcrec_syntax_tsv",       w10_syntax,            0, NULL, 0, 0, 0, 0 },
    { "pcrec_definitions_tsv",  w10_defs,              0, NULL, 0, 0, 0, 0 },
    { "pcrec_syntax_verbs",     pcrec_syntax_verbs,    0, NULL, 0, 0, 0, 0 },
    { "pcrec_syntax_families",  pcrec_syntax_families, 0, NULL, 0, 0, 0, 0 },
    { "pcrec_syntax_explain",   w10_explain,           1, NULL, 0, 0, 0, 0 },
    { "pcrec_probe_ask",        w10_probe,             1, NULL, 0, 0, 0, 0 },
    { "pcrec_list_callouts",    w10_callouts,          1, NULL, 0, 0, 1, 1 },
    { "pcrec_emit_support",     pcrec_emit_support,    0, NULL, 0, 0, 0, 0 },
    { "pcrec_subst_compile",    w10_subst,             1, NULL, 0, 0, 0, 0 },
    { "pcrec_find_list_names",  pcrec_find_list_names, 0, NULL, 0, 0, 0, 0 },
    { "pcrec_find_list_name",   w10_name,              1, NULL, 0, 0, 0, 0 },
    { "pcrec_find_list_view canonical", w10_canon,     1, NULL, 0, 0, 0, 0 },
    { "pcrec_find_list_view decoded",   w10_decoded,   1, NULL, 0, 0, 0, 0 },
    { "pcrec_meas_list",        w10_meas,              1, NULL, 0, 0, 0, 0 },
    { "pcrec_meas_list of a file", w10_meas_set,       1, NULL, 2, 0, 0, 0 },
    { "pcrec_rxt_source_tsv",   w10_rxt,               0, NULL, 0, 0, 0, 0 },
};

/* The entries that allocate nothing, so have nothing to fail: each is called
 * with every allocation failing, and must make none. */
static void w10_defaults(void) { pcrec_options o; pcrec_default_options(&o); }
static void w10_free(void)
{
    pcrec_output out = { 0 };
    pcrec_output_free(&out);
}
static const struct { const char *entry; void (*fn)(void); } w10_none[] = {
    { "pcrec_default_options", w10_defaults },
    { "pcrec_output_free",     w10_free },
};

/* A file of this tree, from this file's own path. */
static void tree_path(char *buf, size_t size, const char *rel)
{
    const char *me = __FILE__, *base = strrchr(me, '/');
    snprintf(buf, size, "%.*s/../../%s", base ? (int)(base - me) : 1, base ? me : ".", rel);
}

/* Every function lib/pcrec.h declares is driven by a row above: a name
 * followed by a parenthesis, outside comments and preprocessor lines. A new
 * entry has to be given a row before this passes again. */
static void public_entries(void)
{
    enum { MIN_ENTRIES = 5 };
    char path[600], prev = '\n';
    static char text[1 << 20];
    tree_path(path, sizeof path, "lib/pcrec.h");
    FILE *f = fopen(path, "r");
    const size_t n = f ? fread(text, 1, sizeof text - 1, f) : 0;
    if (f) fclose(f);
    if (!n || n == sizeof text - 1) { bad("public entries: cannot read %s whole", path); return; }
    text[n] = 0;
    int seen = 0, undriven = 0;
    for (const char *p = text; *p; ) {
        if (!strncmp(p, "/*", 2)) {
            const char *e = strstr(p + 2, "*/");
            if (!e) break;
            p = e + 2;
        } else if (!strncmp(p, "//", 2) || (*p == '#' && prev == '\n')) {
            while (*p && *p != '\n') p += p[0] == '\\' && p[1] ? 2 : 1;
        } else if (isalpha((unsigned char)*p) || *p == '_') {
            const char *s = p;
            while (isalnum((unsigned char)*p) || *p == '_') p++;
            const size_t len = (size_t)(p - s);
            prev = 'a';
            const char *q = p;
            while (isspace((unsigned char)*q)) q++;
            if (*q != '(' || strncmp(s, "pcrec_", 6)) continue;
            int hit = 0;
            for (size_t i = 0; i < sizeof w10_rows / sizeof w10_rows[0]; i++)
                hit |= w10_rows[i].entry && strlen(w10_rows[i].entry) == len && !strncmp(w10_rows[i].entry, s, len);
            for (size_t i = 0; i < sizeof w10_none / sizeof w10_none[0]; i++)
                hit |= strlen(w10_none[i].entry) == len && !strncmp(w10_none[i].entry, s, len);
            seen++;
            if (hit) continue;
            undriven++;
            bad("public entries: lib/pcrec.h declares %.*s and no W10 row drives it through failing allocations", (int)len, s);
        } else {
            if (!isblank((unsigned char)*p)) prev = *p;
            p++;
        }
    }
    if (seen < MIN_ENTRIES)
        bad("public entries: only %d function(s) found in lib/pcrec.h (floor %d): the reading is broken", seen, MIN_ENTRIES);
    else if (!undriven)
        ok("public entries: each of the %d functions lib/pcrec.h declares is driven through failing allocations", seen);
    for (size_t i = 0; i < sizeof w10_none / sizeof w10_none[0]; i++) {
        fail_at = 1; sustained = 1; call_n = 0;
        w10_none[i].fn();
        fail_at = 0; sustained = 0;
        if (call_n) bad("public entries: %s allocates (%lld calls): give it a W10 row", w10_none[i].entry, call_n);
    }
}

/* How a W10 trial fails its allocation. */
typedef enum { W10_ONE, W10_REST, W10_ARENA, W10_FILE, W10_NMODES } W10Mode;
static int w10_rest = 0;   /* the sustained sweep was asked for */
static const char *const w10_mode[] = { "alone", "with every later one", "under a landing", "as a file call" };
/* K234 what W10_FILE fails each file call with, in turn: errors that say
 * nothing about whether the file is there. The refusal names the reason after
 * the path; want of memory is one of them, and no fallback answers for it. */
static const int w10_errnos[] = { EACCES, ELOOP, EIO, EMFILE, ENOMEM };
enum { W10_NERRNO = sizeof w10_errnos / sizeof w10_errnos[0] };
/* An arena sweep of more points than this is strided down to it. */
#define W10_ARENA_TRIALS 500

/* One trial: 0 NULL, diagnosed; 1 the whole text, the failure swallowed; 2 a SHORT or different
 * text; 3 NULL with no message; 4 something left allocated or open; 5 the
 * entry's next answer is another one; 7 NULL with a message that is not the
 * allocation's; 9 an arena
 * allocation with no landing; 10 the whole text, by the fallback that
 * file_call_fallbacks.tsv or alloc_fallbacks.tsv declares for the call; 11 NULL
 * from such a call; 12 whole, but the line an alloc_fallbacks.tsv call was to
 * say is lost; 13 a fact that only the listing asks failed, and the text is right (`ask_said`);
 * 100+sig killed; -1 anomaly. */
/* A fact that only the listing asks failed in run `run`: does `t` say so as it has to
 * (facts_listing.md §5¶1)? One row of the text that ships says it; where the run's
 * artifact is dropped, no row of the text is about it. */
static int ask_said(const char *t, const char *want, int run, int ships)
{
    const char *row = strstr(t, "decline:force-failed");
    return run == ships ? row && !strstr(row + 1, "decline:force-failed") : !strcmp(t, want);
}
static pid_t w10_start(const W10Row *r, W10Mode mode, long long n, const char *want)
{
    fflush(stdout);
    fflush(stderr);
    pid_t pid = fork();
    if (pid < 0) return -1;
    if (pid == 0) {
        memset(&w10_err, 0, sizeof w10_err);
        fail_site[0] = 0;
        fail_at = mode == W10_ARENA || mode == W10_FILE ? 0 : n;
        file_n = 0;
        file_fail_at = mode == W10_FILE ? 1 + (n - 1) / W10_NERRNO : 0;
        file_errno = w10_errnos[(n - 1) % W10_NERRNO];
        const int fallback = mode == W10_FILE && file_errno != ENOMEM && file_row[file_fail_at];
        const int ask = mode == W10_ONE && list_ask[n] ? list_run[n] : 0;
        const int says = (mode == W10_ONE || mode == W10_REST) && alloc_row[n];
        char why[128];
        snprintf(why, sizeof why, "%s%s", mode == W10_FILE ? ": cannot be read: " : "",
                 mode == W10_FILE && file_errno != ENOMEM ? strerror(file_errno) : "out of memory");
        arena_fail_at = mode == W10_ARENA ? n : 0;
        land_only = 1; arena_n = 0;
        sustained = mode == W10_REST; call_n = 0; trace_on = 0;
        if (says) say_start();
        char *t = r->fn();
        fail_at = arena_fail_at = file_fail_at = 0; sustained = 0;
        const int said = says && said_at_once(say_end());
        int code = 0;
        if (t && ask) code = ask_said(t, want, ask, r->ships) ? 13 : 2;
        else if (t) code = strcmp(t, want) ? 2 : fallback || said ? 10 : says ? 12 : 1;
        else if (fallback || (says && mode == W10_ONE)) code = 11;
        else if (r->has_err && !w10_err.msg[0]) code = 3;
        else if (r->has_err && !strstr(w10_err.msg, why))
            code = 7;
        pcrec_inject_free_at(t, __FILE__, __LINE__);
        if (code == 7 || code == 11) fprintf(stderr, "  TEXT W10 %s N=%lld: %s\n", r->name, n, w10_err.msg);
        if (code == 0 || code == 10 || code == 13) {
            const int as_was = code;
            if (left_behind()) {
                code = 4;
                for (size_t h = 0; h < LIVE_CAP; h++)
                    if (live_tab[h].p)
                        fprintf(stderr, "  LIVE W10 %s N=%lld: from %s:%d\n", r->name, n, live_tab[h].file, live_tab[h].line);
            } else {
                char *again = r->fn();
                code = again && !strcmp(again, want) ? as_was : 5;
            }
        }
        _exit(code);
    }
    return pid;
}
static int w10_end(pid_t pid)
{
    int status;
    if (pid < 0) return -1;
    waitpid(pid, &status, 0);
    if (WIFSIGNALED(status)) return 100 + WTERMSIG(status);
    return WIFEXITED(status) ? WEXITSTATUS(status) : -1;
}

static const char *w10_said(int code)
{
    return code >= 100 ? "KILLED THE PROCESS BY SIGNAL"
         : code == 1 ? "answered whole as if nothing had failed"
         : code == 2 ? "returned a SHORT or different text as if whole"
         : code == 3 ? "returned NULL with no message"
         : code == 4 ? "left a block allocated or a file open"
         : code == 5 ? "answered differently when asked again"
         : code == 7 ? "returned NULL with a message that does not name the reason"
         : code == 11 ? "refused, where a declared fallback has an answer for the call"
         : code == 12 ? "answered whole, but WHAT THE CALL WAS TO SAY IS LOST or another text"
         : code == 9 ? "allocated from an arena with no landing" : "had a wait() anomaly";
}

static void w10_sweep(const W10Row *r)
{
    memset(&w10_err, 0, sizeof w10_err);
    fail_at = arena_fail_at = 0; sustained = 0; call_n = 0; trace_on = 1;
    land_only = 1; arena_n = 0; file_n = file_fail_at = 0; file_trace = 1;
    memset(alloc_row, 0, sizeof alloc_row);
    memset(list_run, 0, sizeof list_run);
    memset(list_ask, 0, sizeof list_ask);
    listing = nlisting = asking = 0;
    free(ref_said);
    say_start();
    char *want = r->fn();
    ref_said = say_end();
    trace_on = file_trace = 0;
    const long long k = call_n, ka = arena_n, kf = file_n * W10_NERRNO;
    if (!want || k < 1 || k > TRACE_CAP) {
        bad("W10 %s: the unfailed run gave %s in %lld allocations (trace holds %d): %s", r->name,
            want ? "a text" : "NULL", k, TRACE_CAP, w10_err.msg);
        pcrec_inject_free_at(want, __FILE__, __LINE__);
        return;
    }
    int listed = 0;     /* the runs whose listing allocates, which are then trials */
    for (long long i = 1; i <= k; i++) if (list_run[i] > listed) listed++;
    if (nlisting != r->lists || listed != r->lists)
        bad("W10 %s: %d runs write a listing, %d of them with an allocation, and the row says %d", r->name, nlisting, listed, r->lists);
    const long long nf = kf / W10_NERRNO;
    if (nf < r->files || nf > FILE_CAP || (nf && !r->files))
        bad("W10 %s: the row makes %lld file calls and its figure is %d (0: none; else at least, and at most %d)", r->name, nf, r->files, FILE_CAP);
    live_reset();
    long long diag = 0, wrong = 0, trials = 0, fell = 0, asked = 0;
    for (int m = 0; m < W10_NMODES; m++) {
        if (m == W10_REST && !w10_rest) continue;
        const long long top = m == W10_ARENA ? ka : m == W10_FILE ? kf : k;
        const long long most = r->most ? r->most : m == W10_ARENA ? W10_ARENA_TRIALS : 0;
        const long long step = most ? 1 + top / most : 1;
        const int calls = m == W10_ONE || m == W10_REST;
        long long count;
        long long *const at = trial_list(1, top, step, calls, &count);
        if (!at) { bad("W10 %s: no memory for the list of trials", r->name); return; }
        pid_t run[JOBS_MAX];
        long long started = 0;
        for (long long i = 0; i < count; i++) {
            const long long n = at[i];
            for (; started < count && started < i + jobs; started++)
                run[started % jobs] = w10_start(r, (W10Mode)m, at[started], want);
            const int code = w10_end(run[i % jobs]);
            trials++;
            if (code == 0) diag++;
            else if (code == 13) asked++;
            else if (code == 10) {
                fell++;
                (calls ? &alloc_fb.row[alloc_row[n] - 1] : &file_fb.row[file_row[1 + (n - 1) / W10_NERRNO] - 1])->met++;
            }
            else if (wrong++ < 8)
                bad("W10 %s: allocation %lld of %lld (%s:%d) failed %s and the entry %s (code %d)", r->name, n, top,
                    m == W10_ARENA ? "arena" : m == W10_FILE ? strerror(w10_errnos[(n - 1) % W10_NERRNO]) : tr_file[n - 1],
                    m == W10_ARENA || m == W10_FILE ? 0 : tr_line[n - 1],
                    w10_mode[m], w10_said(code), code);
        }
        free(at);
    }
    pcrec_inject_free_at(want, __FILE__, __LINE__);
    if (!diag)
        bad("W10 %s: none of %lld trials was a diagnosed failure -- the sweep reached no buffer (K35)", r->name, trials);
    else if (wrong)
        bad("W10 %s: %lld of %lld trials misbehaved", r->name, wrong, trials);
    else
        ok("W10 %s: %lld allocations (%lld more under a landing, %lld file calls by %d errors) failed in %lld trials: %lld diagnosed, %lld answered whole by a declared fallback and no other, %lld of a fact that only the listing asks, 0 killed, nothing left behind",
           r->name, k, ka, nf, W10_NERRNO, trials, diag, fell, asked);
}

/* W11's library row: the source is read first, so that the limit is met where
 * the library is, in the search's first directory. */
static RxtSource *w11_src;
static char w11_lib_path[500];
static void w11_parse(void)
{
    snprintf(w11_lib_path, sizeof w11_lib_path, "%s/dd.rxt", w10_sub[0]);
    w11_src = pcrec_rxt_source_parse(w10_search_path, &w10_err, NULL);
}
static char *w11_found(void) { return w10_build_src(w11_src, w10_libdirs, 2); }

/* K234 A PROCESS AT ITS DESCRIPTOR LIMIT, met for real: the limit from 3 (none
 * free) up, until the entry answers. Every answer is the right file's text or a
 * refusal that names the file (`path`) and the limit; the search that a later directory, or the
 * built-in store, could answer is where another file's text would show. */
static void w11_run(void)
{
    enum { LIMITS = 16 };   /* the entry holds one file at a time */
    static const struct { const char *name; char *(*fn)(void); const char *path; void (*before)(void); } rows[] = {
        { "an analysis file that shadows a built-in one", w10_compile_shadow, w10_sub[2], NULL },
        { "a library that two directories hold", w11_found, w11_lib_path, w11_parse },
        { "a measurement set file", w10_compile_set, w10_set_path, NULL },
        { "a file operand's build", w10_build, w10_entry_path, NULL },
    };
    for (size_t i = 0; i < sizeof rows / sizeof rows[0]; i++) {
        int refused = 0, answered = 0, wrong = 0;
        if (rows[i].before) rows[i].before();
        char *want = rows[i].fn();
        /* the refusal, from the path's end (a long path is cut in its middle) */
        char said[200];
        const size_t np = strlen(rows[i].path);
        snprintf(said, sizeof said, "%s: cannot be read: %s", rows[i].path + (np > 50 ? np - 50 : 0), strerror(EMFILE));
        if (!want) { bad("W11 %s: the unlimited run gave no text: %s", rows[i].name, w10_err.msg); continue; }
        for (int lim = 3; lim < LIMITS && !answered && !wrong; lim++) {
            fflush(stdout);
            fflush(stderr);
            const pid_t pid = fork();
            if (pid == 0) {
                struct rlimit rl = { (rlim_t)lim, (rlim_t)lim };
                memset(&w10_err, 0, sizeof w10_err);
                if (rows[i].before) rows[i].before();
                if (setrlimit(RLIMIT_NOFILE, &rl) != 0) _exit(3);
                const char *t = rows[i].fn();
                if (t) _exit(strcmp(t, want) ? 2 : 0);
                fprintf(stderr, "  TEXT W11 %s, limit %d: %s\n", rows[i].name, lim, w10_err.msg);
                _exit(strstr(w10_err.msg, said) ? 1 : 4);
            }
            const int code = w10_end(pid);
            if (code == 0) answered = 1;
            else if (code == 1) refused++;
            else {
                wrong = 1;
                bad("W11 %s: with %d descriptors the entry %s (code %d)", rows[i].name, lim,
                    code == 2 ? "returned ANOTHER file's text" : code == 4 ? "refused without naming the file and the reason"
                                                               : "had an anomaly", code);
            }
        }
        pcrec_inject_free_at(want, __FILE__, __LINE__);
        if (wrong) continue;
        if (!refused || !answered)
            bad("W11 %s: %d limits refused and %d answered: the row no longer meets the limit (K35)", rows[i].name, refused, answered);
        else
            ok("W11 %s: refused by name at %d descriptor limits, then the same text", rows[i].name, refused);
    }
}

/* A measurement set file: the first the store's own index lists. */
static int w10_first_set(void)
{
    char index[600], line[400], id[64], rev[16], rel[120];
    int got = 0;
    tree_path(index, sizeof index, "measure_store/index.tsv");
    FILE *f = fopen(index, "r");
    while (f && !got && fgets(line, sizeof line, f))
        got = line[0] != '#' && sscanf(line, "%63[^\t]\t%15[^\t]", id, rev) == 2;
    if (f) fclose(f);
    if (!got) return -1;
    snprintf(rel, sizeof rel, "measure_store/%s/%s/set.tsv", id, rev);
    tree_path(w10_set_path, sizeof w10_set_path, rel);
    return 0;
}

/* The rows of a fallback table; -1 where it cannot be read whole. */
static int read_fallbacks(FallbackTable *t)
{
    char path[600], line[600], rel[80];
    snprintf(rel, sizeof rel, "tests/core/%s", t->name);
    tree_path(path, sizeof path, rel);
    FILE *f = fopen(path, "r");
    if (!f) return -1;
    while (fgets(line, sizeof line, f)) {
        if (line[0] == '#') continue;
        if (t->n == (int)(sizeof t->row / sizeof t->row[0]) ||
            sscanf(line, "%95[^\t]\t%63[^\t]\t", t->row[t->n].file, t->row[t->n].func) != 2) {
            fclose(f);
            return -1;
        }
        t->n++;
    }
    fclose(f);
    return 0;
}

/* Every row of a table answered at least one trial, and a row of `alloc_fb` one place's. */
static void fallbacks_met(const FallbackTable *t)
{
    for (int i = 0; i < t->n; i++) {
        const Fallback *f = &t->row[i];
        if (!f->met)
            bad("%s: %s of %s is listed and no trial is answered by it", t->name, f->func, f->file);
        else if (f->line < 0)
            bad("%s: %s of %s allocates in two places, and one row speaks for one", t->name, f->func, f->file);
        else
            ok("%s: %s of %s answered %lld trials whole", t->name, f->func, f->file, f->met);
    }
}

static void w10_run(void)
{
    if (w10_fixtures() != 0) { bad("W10: cannot write the fixtures under %s", w10_dir); return; }
    if (w10_first_set() != 0) { bad("W10: measure_store/index.tsv lists no set"); return; }
    /* the `.rxt` listing's source, parsed outside the failing window */
    w10_src = pcrec_rxt_source_parse(w10_entry_path, &w10_err, NULL);
    if (!w10_src) { bad("W10: the .rxt fixture did not parse: %s", w10_err.msg); return; }
    public_entries();
    for (size_t i = 0; i < sizeof w10_rows / sizeof w10_rows[0]; i++) w10_sweep(&w10_rows[i]);
    fallbacks_met(&file_fb);
    fallbacks_met(&alloc_fb);
    w11_run();
    land_only = 0;
    pcrec_rxt_source_free(w10_src);
    for (size_t i = 0; i < W10_NFILES; i++) {
        char path[480];
        snprintf(path, sizeof path, "%s/%s", w10_dir, w10_files[i].file);
        unlink(path);
    }
    unlink(w10_shadow_path);
    for (size_t i = 0; i < W10_NSUB; i++) rmdir(w10_sub[i]);
    rmdir(w10_dir);
}

static void w5_run(void)
{
    w5_row = &w5_rows[0];
    w5_run_row();
    w5_row = &w5_rows[1];
    w5_eol_run();
}

/* [ARENA-SCOPES] THE W7 CONTROL (the SEEN gate's (i)): a hand-kept arena
 * (Ctx-bound, not the Ctx's own) takes a block, then an arena allocation W7
 * fails while it is live; the longjmp skips its free, exactly
 * `uprops_produce`'s shape. Every trial must read STRANDED: a window or a
 * stranded-heap property that cannot see this cannot see the real one. */
static Ctx w7_cx;
static Arena w7_tmp;
static int w7_plant(pcrec_error *err)
{
    memset(&w7_cx, 0, sizeof w7_cx);
    memset(&w7_tmp, 0, sizeof w7_tmp);
    w7_cx.err = err;
    w7_cx.arena.cx = &w7_cx;
    if (setjmp(w7_cx.jb)) {
        pcrec_arena_free(&w7_cx.arena);   /* the teardown: w7_tmp is not its */
        return -1;
    }
    w7_tmp.cx = &w7_cx;
    (void)pcrec_arena_alloc(&w7_tmp, 16);       /* the hand-kept block */
    (void)pcrec_arena_alloc(&w7_cx.arena, 16);  /* a W7 trial point */
    pcrec_arena_free(&w7_tmp);
    pcrec_arena_free(&w7_cx.arena);
    return 0;
}

/* W7's compile rows: a malloc witness whose compile has a NONEMPTY window.
 * Measured at F1: W1, W2, W4 and W6 have none (their minimize merges
 * nothing and they hold no hand-kept arena), so they have no row (a row of
 * population 0 is a gate that passes by emptiness, K35); W3 has its
 * windows in minimize's scope and `uprops_produce`'s (F6: a scope on the attempt
 * arena, so the class constructor's allocations are scope-window points). `min_total`
 * is half the population measured after F6 (528, from `ALLOC_ARGS=--w7-only make alloc`, lane f2f6; 535 at R-1,
 * lane arenabuild2, when the hand-kept `uprops_produce` window was in it; D110). */
#define W7_ROWS \
    { "W7/W3 (unicode-props/utf8)", "\\p{L}", PCREC_ENC_UTF8, 1, 0, 264, NULL, 0, 0, 0, 0, NULL, 0, 0 }, \


#define W9_NEST "(((((((ab|c){7}){7}){7}){7}){7}){7}){7}"

/* W9 INTERNAL: AN INTERNAL ERROR IS THE COMPILE'S ANSWER IN EVERY PHASE.
 * `pcrec_ctx_fail` is called with one, from an arena allocation, at
 * W9_POINTS points spread over a compile: the one with the probe, the
 * default one, whose unroll ladder drops a trial that is refused, and a
 * compound's, whose walk drops a part that declines (K235). Each must
 * return -1 and that text; a "too large" or a shipped artifact is a landing
 * or a trial catch that took it for a verdict on the pattern. The planted text
 * names an identifier by the prefix placeholder, and the answer must hold the
 * caller's prefix there (K240's other half). The unplanted
 * compile's own count of attempts is the reach control: the points must span
 * more than one (the first alone hides nothing). */
enum { W9_POINTS = 60 };
static void w9_internal_run(void)
{
    static const struct { const char *name, *pattern; int engine, unroll_k, rc, attempts; } rows[] = {
        { "W9 internal (the probe at K=1)", W9_NEST, PCREC_ENGINE_VM, 8, -1, 2 },
        { "W9 internal (the ladder's trials)", W9_NEST, PCREC_ENGINE_VM, 0, 0, 3 },
        { "W9 internal (the compound's two parts)", "^abc|x+$", PCREC_ENGINE_AUTO, 0, 0, 3 },
    };
    for (size_t r = 0; r < sizeof rows / sizeof rows[0]; r++) {
        long long total = 0, wrong = 0, first = 0, asked = 0;
        char msg[256] = "";
        for (long long p = 0; p <= W9_POINTS; p++) {
            const long long at = p ? 1 + (p - 1) * (total - 1) / (W9_POINTS - 1) : 0;
            pcrec_options o;
            pcrec_default_options(&o);
            o.engine = rows[r].engine;
            o.unroll_k = rows[r].unroll_k;
            o.prefix = "myfn";
            pcrec_output out;
            pcrec_error err;
            memset(&out, 0, sizeof out);
            memset(&err, 0, sizeof err);
            internal_at = at; internal_n = 0; internal_ctxs = 0;
            counting_internal = 1;
            const int rc = pcrec_compile(rows[r].pattern, &o, &out, &err);
            counting_internal = 0;
            if (rc == 0) pcrec_output_free(&out);
            if (!p) {
                total = internal_n;
                if (rc != rows[r].rc || internal_ctxs < rows[r].attempts || total < W9_POINTS) {
                    bad("%s: unplanted, rc %d (expected %d), %d attempt(s) (at least %d), %lld arena allocations: "
                        "the witness no longer reaches a second attempt", rows[r].name, rc, rows[r].rc,
                        internal_ctxs, rows[r].attempts, total);
                    break;
                }
                continue;
            }
            asked++;
            static const char want[] = "internal error: planted in myfn_match at ";
            if (rc == -1 && !strncmp(err.msg, want, sizeof want - 1)) continue;
            if (!wrong++) { first = at; snprintf(msg, sizeof msg, "%s", rc == 0 ? "(it compiled)" : err.msg); }
        }
        if (!asked) continue;
        if (wrong)
            bad("%s: %lld of %lld internal errors were not the compile's answer -- first at arena allocation %lld "
                "of %lld: %s", rows[r].name, wrong, asked, first, total, msg);
        else
            ok("%s: each of %lld internal errors over %lld arena allocations is the compile's answer",
               rows[r].name, asked, total);
    }
}

/* [CHECKERS] U2c-2 W8b: the PRODUCT kind of optional decline, which no
 * caller of pcrec_compile reaches (the checker product is dark): a compose
 * hook points every lookaround at a checker-hosted test row and builds the
 * forward product NFA's OPTIONAL match-here machine alone (product_check.c's
 * optional decline row, k = 20, where K7 is crossed MID-CLOSURE). The hook's
 * Nfa/Dfa heap is this driver's and is freed after the driver returns, on
 * both paths (the CALLER-OWNS rule), through the injected free so the live
 * balance sees it. */
static const PcrecLookRow w8_chk_row = {
    "w8-product-test", 0, "test-local (tests/core/alloc_check.c W8b)", NULL,
    LOOK_BUILD_LOOK, LOOK_DFA_CHECKER, LOOK_VM_INLINE, ENGM_VM, LOOK_REACH_WIDTHS,
    0, NULL
};
static Nfa w8_nfa;
static Dfa w8_dfa;
static int w8_ran;
typedef struct { Ast *a[64]; const PcrecLookRow *row[64]; int n; } W8Saved;
static void w8_save(void *ud, const Ast *a)
{
    W8Saved *sv = ud;
    if (a->k != A_LOOK || sv->n == 64) return;
    sv->a[sv->n] = (Ast *)a;
    sv->row[sv->n++] = a->u.look.row;
}
static Ast *w8_hook(Ctx *cx, Ast *root)
{
    if (w8_ran++) return root;
    W8Saved sv = { .n = 0 };
    pcrec_ast_visit(root, w8_save, &sv);
    for (int i = 0; i < sv.n; i++) sv.a[i]->u.look.row = &w8_chk_row;
    pcrec_build_nfa(cx, root, &w8_nfa, false, false, &pcrec_nfa_lower_product, false);
    pcrec_nfa_wrap_unanchored(cx, &w8_nfa, PCREC_WRAP_GATE_COMPILE);
    pcrec_build_min_dfa(cx, &pcrec_bs_match_here, &w8_nfa, &w8_dfa, w8_nfa.anch_start);
    cx->dfa_overflowed = false;
    cx->dfa_overflow_why[0] = 0;
    for (int i = 0; i < sv.n; i++) sv.a[i]->u.look.row = sv.row[i];
    return root;
}
static int w8_product_run(pcrec_error *err)
{
    static const char k20[] =
        "(?:(?=a{1}b)|)(?:(?=a{2}b)|)(?:(?=a{3}b)|)(?:(?=a{4}b)|)(?:(?=a{5}b)|)"
        "(?:(?=a{6}b)|)(?:(?=a{7}b)|)(?:(?=a{8}b)|)(?:(?=a{9}b)|)(?:(?=a{10}b)|)"
        "(?:(?=a{11}b)|)(?:(?=a{12}b)|)(?:(?=a{13}b)|)(?:(?=a{14}b)|)(?:(?=a{15}b)|)"
        "(?:(?=a{16}b)|)(?:(?=a{17}b)|)(?:(?=a{18}b)|)(?:(?=a{19}b)|)(?:(?=a{20}b)|)a";
    pcrec_options o;
    pcrec_default_options(&o);
    o.engine = PCREC_ENGINE_VM;
    o.features = "all";
    pcrec_output out;
    memset(&out, 0, sizeof out);
    memset(&w8_nfa, 0, sizeof w8_nfa);
    memset(&w8_dfa, 0, sizeof w8_dfa);
    w8_ran = 0;
    int rc = pcrec_compile_driver(k20, &o, &out, err, NULL, NULL, w8_hook,
                                  NULL, NULL, NULL);
    pcrec_inject_free_at(w8_nfa.st, __FILE__, __LINE__);
    pcrec_inject_free_at(w8_dfa.st, __FILE__, __LINE__);
    pcrec_inject_free_at(w8_dfa.tab, __FILE__, __LINE__);
    if (rc == 0) pcrec_output_free(&out);
    return rc;
}

int main(int argc, char **argv)
{
    int do_single = 1, do_sustained = 0, w7_only = 0, decline_only = 0, w5_only = 0;
    for (int i = 1; i < argc; i++) {
        if (!strcmp(argv[i], "--sustained")) { do_single = 0; do_sustained = 1; }
        else if (!strcmp(argv[i], "--both")) { do_single = 1; do_sustained = 1; }
        else if (!strcmp(argv[i], "--sites")) { show_sites = 1; }
        else if (!strcmp(argv[i], "--w7-only")) { w7_only = 1; }   /* measuring W7 alone */
        else if (!strcmp(argv[i], "--decline")) { decline_only = 1; }   /* W8 alone */
        else if (!strcmp(argv[i], "--w5-only")) { w5_only = 1; }   /* W5 (both rows) and W10 alone */
        else {
            fprintf(stderr, "usage: %s [--sustained|--both] [--sites] [--w7-only|--decline|--w5-only]\n", argv[0]);
            return 2;
        }
    }

    if (read_fallbacks(&file_fb) != 0 || read_fallbacks(&alloc_fb) != 0) {
        bad("cannot read tests/core/%s or %s", file_fb.name, alloc_fb.name);
        return 1;
    }

    const char *procs = getenv("PROCS");
    const long want_jobs = procs && *procs ? atol(procs) : sysconf(_SC_NPROCESSORS_ONLN);
    jobs = want_jobs < 1 ? 1 : want_jobs > JOBS_MAX ? JOBS_MAX : (int)want_jobs;

    /* every statement after the witness loops that judges the WHOLE run (the
     * K60 table, W5) is gated by this one
     * predicate: --w7-only runs one witness and cannot judge the whole run
     * (r105 CHECKS-5). */
    const int whole_run = !w7_only;
    w10_rest = do_sustained || w5_only;
    if (w5_only) {
        w5_run();
        w10_run();
        printf("\nchecks passed: %d\nchecks failed: %d\n", pass_n, fail_n);
        return fail_n ? 1 : 0;
    }

    static const Witness witnesses[] = {
        /* [D105] W1 and W3 are the LEGEND-CLASS witnesses: every one of
         * their absorptions (15 and 25, docs/dev/k60_measurement.md §2.2)
         * was `emit_state_legend`'s own silent degradation, and the
         * restructuring deleted the path. Both pin ZERO absorbed, so a
         * legend-class absorption — or any other absorption reaching these
         * two — is RED. The totals fell by exactly the deleted allocations:
         * 5 per emitted legend, W1 emitting three machines' worth
         * (72 - 15 = 57) and W3 five across its two attempts
         * (328 - 25 = 303).
         *
         * [D110] `min_total` IS A FLOOR: 28 (half of 57, measured
         * 2026-09-18). See the struct comment for the ruling. */
        { "W1 (DFA)",              "[a-z]+",     PCREC_ENC_BYTE, 0, 0,
          28, NULL, 0, 0, 0, 0, NULL, 0, 0 },
        /* W2 forces --engine=vm: [a-z]{2,10} is capture-free and AUTO
         * selection routes it to the DFA by default (measured -- see
         * docs/dev/lanes/waveu_report.md), which never reaches
         * vm_cursor_rep/scr_test at all. Forcing the engine is what
         * makes this witness actually exercise F1's own reaching
         * sequence rather than a different one.
         *
         * [D110] `min_total` floor: 5 (half of 11). */
        { "W2 (VM cursor rung)",   "[a-z]{2,10}", PCREC_ENC_BYTE, 0, PCREC_ENGINE_VM,
          5, NULL, 0, 0, 0, 0, NULL, 0, 0 },
        /* [D110] `min_total` floor: 151 (half of 303). */
        { "W3 (unicode-props/utf8)", "\\p{L}",   PCREC_ENC_UTF8, 1, 0,
          151, NULL, 0, 0, 0, 0, NULL, 0, 0 },
        /* [K60MEAS] W4 — THE SIZE-TERM LADDER, added because K60 names the
         * ladder's blanket "this K is out" catch as a mechanism and NONE of
         * W1-W3 enters the ladder at all (W1/W3 are DFA-engine artifacts,
         * which the ladder's own `fit.chosen == ENGM_VM` conjunct excludes;
         * W2 is too small to reach the `emit_code` threshold). A mechanism
         * with no witness is a mechanism nobody is measuring.
         *
         * Found by sweeping the shipped corpus with the attempt-counting
         * probe (docs/dev/k60_measurement.md §3) rather than constructed:
         * this is a real corpus pattern, and it runs SEVEN internal attempts
         * (the default, all five ladder rungs, and the final re-emission). */
        /* [D105/K60FIX] W4 is the LADDER class and it is GREEN now: its
         * 108 absorptions were the `[ART-SIZE]` ladder's blanket catch
         * discarding a genuine `pcrec_ctx_nomem`-routed OOM as "this K is out",
         * fixed at the recovery point by lane k60fix (D109). This row
         * pinned 108 while that fix was in flight; the pin going stale-low
         * the moment it landed is the ratchet working as designed, and
         * zero is what it re-pins to. Every witness in this table now pins
         * zero absorbed (since K228 with no field to say otherwise), so any
         * absorption anywhere is a regression.
         *
         * [REVW.2] 2026-09-18 (manager, at the w2b merge): POPULATION MOVED
         * 158 -> 162 by two byte-neutral, size-neutral refactors (wave 2
         * slices A+C) that moved nothing observable — the measurement that
         * produced [D110]'s ruling, below.
         *
         * [D110] (2026-09-18, lane allocpins, Frank's ruling) `min_total`
         * BECOMES A FLOOR, 81 (half of the then-current 162): the 158 -> 162
         * shift above is exactly the ordinary refactor churn a floor is
         * built to absorb without re-pinning, and the actual hazard (K35)
         * is a population falling toward zero, which 81 still catches with
         * wide margin. */
        { "W4 (size-term ladder)",
          "((?:(?:(?:[^a]{1,2}|[^a]??|.{0,2}?)+){0,8}(){2,3}){1,2}){2,3}",
          PCREC_ENC_BYTE, 0, 0,
          81, NULL, 0, 0, 0, 0, NULL, 0, 0 },
        /* [K155] W6 — THE COMPOUND WALK (review r96 GENFORM-1/CHECK-5): a
         * floor arm beside an end-pinned arm admits the `split` compound
         * row, so nested part compiles run and hand their heap `c_src` to
         * the arena (an arena hold, `pcrec_arena_hold`, compound.c). W1-W5
         * never run the walk. Until K228 the walk took a part that ran out of
         * memory for one that refused the pattern: 1,139 of 1,226 single
         * failures shipped the plain artifact. Floor: half of 1008. */
        { "W6 (compound split)",   "^abc|x+$",   PCREC_ENC_BYTE, 0, 0,
          504, NULL, 0, 0, 0, 0, NULL, 0, 0 },
        /* r304 UNROLL-1, W9: THE PROBE. The caller chose `K`, so after the
         * size refusal one more attempt runs at `K` = 1 only to learn whether
         * to name the option. Its landing answered first, and 55 of the 78
         * allocations read "pattern too large". Floor: half of 78. */
        { "W9 (the probe at K=1)", W9_NEST, PCREC_ENC_BYTE, 0, PCREC_ENGINE_VM,
          39, NULL, 0, 0, 0, 8, "try --unroll=1", 0, 0 },
        { "W12 (a first run that ended)", "^(?:(?:a|b)*a(?:a|b){20})?$", PCREC_ENC_BYTE, 0, 0,
          97, NULL, 0, 0, 0, 0, NULL, 1, 0 },
        { "W13 (a first run that is held)", "[ab]*a[ab]{12}c", PCREC_ENC_BYTE, 0, 0,
          100, NULL, 0, 0, 0, 0, NULL, 1, 200 },
        { "W14 (a held one-pass search of `^`)", "(?:^|x)[ab]*a[ab]{12}c", PCREC_ENC_BYTE, 0, 0,
          100, NULL, 0, 0, 0, 0, NULL, 2, 200 },
    };
    const size_t nw = sizeof witnesses / sizeof witnesses[0];

    if (decline_only) {
        /* [CHECKERS] U2c-2 W8, single-shot over each decline window. W8a:
         * a CHECKER-FREE optional decline every default compile can reach
         * (the anchored match-here machine of `[ab]*a[ab]{12}c` passes its
         * 4,096-state cap at `intern`; the search builds, 8,193 states).
         * W8b: the PRODUCT kind, K7 crossed mid-closure (above). Floors: half
         * the measured window (D110): 10 of W8a's 20 trials, 47 of W8b's 94
         * (u2c2 build, re-measured r160; until r160 F-7 both read 1). The
         * gate procedure (this sweep, LSan and valgrind on the in-process
         * optional rows) is docs/testing.md "The setjmp-memory gate". */
        static const Witness w8[] = {
            { "W8a (optional decline, checker-free, state cap)", "[ab]*a[ab]{12}c",
              PCREC_ENC_BYTE, 0, 0, 10, NULL, 0, 0, 1, 0, NULL, 0, 0 },
            { "W8b (optional decline, product, K7 mid-closure)", "",
              PCREC_ENC_BYTE, 0, 0, 47, w8_product_run, 0, 0, 1, 0, NULL, 0, 0 },
        };
        for (size_t i = 0; i < sizeof w8 / sizeof w8[0]; i++) {
            Tally t;
            if (sweep_mode(&w8[i], 0, &t)) report(&w8[i], &t, 0);
        }
        printf("\nchecks passed: %d\n", pass_n);
        printf("checks failed: %d\n", fail_n);
        return fail_n ? 1 : 0;
    }

    Tally single[sizeof witnesses / sizeof witnesses[0]], sust[sizeof witnesses / sizeof witnesses[0]];
    int have_single[sizeof witnesses / sizeof witnesses[0]] = { 0 };
    int have_sust[sizeof witnesses / sizeof witnesses[0]] = { 0 };

    for (size_t i = 0; i < nw && !w7_only; i++) {
        if (witnesses[i].second_run) {
            Witness plain = witnesses[i];
            plain.second_run = plain.second_run == 2 ? SECOND_RUN_DENIED : 0;
            const long long one = profile(&plain), two = profile(&witnesses[i]);
            if (one > 0 && two > one)
                ok("%s: %lld allocations against %lld of one run", witnesses[i].name, two, one);
            else
                bad("%s: %lld allocations against %lld of one run: no second run was made", witnesses[i].name, two, one);
        }
        if (do_single) {
            have_single[i] = sweep_mode(&witnesses[i], 0, &single[i]);
            if (have_single[i]) report(&witnesses[i], &single[i], 0);
        }
        if (do_sustained) {
            have_sust[i] = sweep_mode(&witnesses[i], 1, &sust[i]);
            if (have_sust[i]) report(&witnesses[i], &sust[i], 1);
        }
    }

    /* [ARENA-SCOPES] W7, single-shot: the control first, then the arena
     * window over each compile witness. Each row's own floor and pin. */
    {
        static const Witness w7[] = {
            { "W7 control (planted hand-kept strand)", "", PCREC_ENC_BYTE, 0, 0,
              1, w7_plant, 1, 0, 0, 0, NULL, 0, 0 },
            W7_ROWS
            /* [K163] F4: W7's LENT window over W6's compound walk. On the
             * pre-F4 tree (C0(d), lane arenabuild) its points were the
             * part's forms copy into the outer arena, and failing each
             * stranded the part's compile; after F4 the copy is the part's
             * own heap allocation, so the window is EMPTY by construction
             * (floor 0, an INFO line, never a PASS). Sabotage S3653 restores
             * the copy: the profiling compile refuses on the lent count, so
             * this row never sweeps there; S3654 (the copy back AND the
             * refusal neutered) makes it sweep, and it FAILS (r110 B2). */
            { "W7/W6 lent window (compound split)", "^abc|x+$", PCREC_ENC_BYTE, 0, 0,
              0, NULL, 0, 1, 0, 0, NULL, 0, 0 },
        };
        arena_mode = 1;
        for (size_t i = 0; i < sizeof w7 / sizeof w7[0]; i++) {
            Tally t;
            if (sweep_mode(&w7[i], 0, &t)) report(&w7[i], &t, 0);
        }
        arena_mode = 0;
    }

    if (whole_run && do_single && do_sustained) {
        /* [K60MEAS] THE DECISIVE COMPARISON, printed as data rather than
         * asserted: an absorption count that SURVIVES sustained failure is a
         * fallback path that genuinely does not need the memory; one that
         * COLLAPSES was single-shot luck. */
        printf("\n== [K60] absorption under single-shot vs sustained failure ==\n");
        printf("%-28s %8s %14s %14s\n", "witness", "K", "single", "sustained");
        for (size_t i = 0; i < nw; i++) {
            if (!have_single[i] || !have_sust[i]) continue;
            char a[32], b[32];
            snprintf(a, sizeof a, "%lld (%.1f%%)", single[i].n_succeeded,
                     100.0 * (double)single[i].n_succeeded / (double)single[i].total);
            snprintf(b, sizeof b, "%lld (%.1f%%)", sust[i].n_succeeded,
                     100.0 * (double)sust[i].n_succeeded / (double)sust[i].total);
            printf("%-28s %8lld %14s %14s\n", witnesses[i].name, single[i].total, a, b);
        }
    }

    /* [W5] single-shot only, see its comment block. */
    if (whole_run && do_single) { w5_run(); w9_internal_run(); w10_run(); }

    printf("\nchecks passed: %d\n", pass_n);
    printf("checks failed: %d\n", fail_n);
    return fail_n ? 1 : 0;
}
