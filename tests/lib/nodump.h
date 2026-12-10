/* tests/lib/nodump.h -- [CRASH-MARKERS] a test program that DIES ON PURPOSE
 * (a trap, a guard-page fault, a forced abort whose signal the check reads)
 * marks itself non-dumpable at start-up, so the kernel does not hand the
 * death to the system crash handler (apport writes one /var/crash report per
 * crashing binary path, and our test binaries live at fresh temp paths).
 * In a plain build the signal is still delivered and still reads as the same
 * wait status; only the core hand-off is skipped. Linux only; elsewhere it is
 * empty.
 *
 * SANITIZER BUILDS STEP ASIDE. A non-dumpable process changes a sanitizer's
 * death path: UBSan with abort_on_error=1 exits 1 instead of dying by SIGABRT
 * (measured, gcc 15: rc 134 dumpable, rc 1 non-dumpable), so a check reading
 * that death (tests/code/run_code_tests.sh trap_row's other-signal control)
 * would read a different status. So this header does nothing when
 * PCREC_SANITIZED is defined (the ONE define: the Makefile's UBSAN_CFLAGS,
 * ASAN_CFLAGS and SAN_CFLAGS carry it, and they feed both GENCFLAGS and
 * SANFLAGS; GCC has no ubsan macro of its own) or GCC's own
 * __SANITIZE_ADDRESS__/__SANITIZE_THREAD__ is set. The cost is apport noise
 * under a sanitizer run, which is not the plain-build case it exists for.
 *
 * Use: `#include "../lib/nodump.h"` in a driver we own, or
 * `-include $ROOT/tests/lib/nodump.h` on the compile line of a GENERATED
 * main. A marker that merely says "this line was reached" does not use this:
 * it ends with _exit(N) and a distinct code the caller reads.
 *
 * Not for code that must dump (a sanitizer run wanting a core, a crash being
 * debugged): compile that without it. */
#ifndef PCREC_TESTS_NODUMP_H
#define PCREC_TESTS_NODUMP_H
#if defined(__linux__) && !defined(PCREC_SANITIZED) && !defined(__SANITIZE_ADDRESS__) && !defined(__SANITIZE_THREAD__)
#include <sys/prctl.h>
__attribute__((constructor)) static void pcrec_tests_nodump(void)
{
    prctl(PR_SET_DUMPABLE, 0, 0, 0, 0);
}
#endif
#endif
