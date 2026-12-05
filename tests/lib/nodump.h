/* tests/lib/nodump.h -- [CRASH-MARKERS] a test program that DIES ON PURPOSE
 * (a trap, a guard-page fault, a forced abort whose signal the check reads)
 * marks itself non-dumpable at start-up, so the kernel does not hand the
 * death to the system crash handler (apport writes one /var/crash report per
 * crashing binary path, and our test binaries live at fresh temp paths).
 * The signal is still delivered and still reads as the same wait status; only
 * the core hand-off is skipped. Linux only; elsewhere it is empty.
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
#ifdef __linux__
#include <sys/prctl.h>
__attribute__((constructor)) static void pcrec_tests_nodump(void)
{
    prctl(PR_SET_DUMPABLE, 0, 0, 0, 0);
}
#endif
#endif
