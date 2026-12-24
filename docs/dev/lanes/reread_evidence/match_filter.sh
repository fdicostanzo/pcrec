#!/usr/bin/env bash
# match_filter.sh PCREC -- the anchored entry <prefix>_match where it is answered by a whole search: subject loads of one failing
# call at 0, at n and 4n (loads_drv's instrument). Verdict OK when the first pattern reads the text and the control does not.
set -u
P=$1; H=$(dirname "$(readlink -f "$0")"); D=$(mktemp -d -p "${PCREC_TMPDIR:-/var/tmp/pcrec-$(id -un)}")
cat > "$D/m.c" <<'C'
#include "rx.h"
#include <stdio.h>
#include <string.h>
#include <stdint.h>
static unsigned char s[65536]; static unsigned long long T;
#define H(k) void __asan_load##k##_noabort(uintptr_t a) { T += a - (uintptr_t)s < sizeof s ? k : 0; } void __asan_store##k##_noabort(uintptr_t a) {}
H(1) H(2) H(4) H(8) H(16)
void __asan_loadN_noabort(uintptr_t a, size_t k) { T += a - (uintptr_t)s < sizeof s ? k : 0; } void __asan_storeN_noabort(uintptr_t a, size_t k) {} void __asan_handle_no_return(void) {}
#undef memchr
void *memchr(const void *p, int c, size_t n) { const unsigned char *q = p; for (; n--; q++) { T++; if (*q == (unsigned char)c) return (void *)q; } return 0; }
int main(void) { memset(s, 'x', sizeof s); for (size_t n = 16384; n <= 65536; n *= 4) { rx_ctx c = { .subject = s, .len = n, .pos = 1 }; T = 0; rx_match(&c); printf("%llu ", T); } puts(""); }
C
one() {
  timeout 20 "$P" -p rx --features all -o "$D/rx.c" --pattern "$1" || exit 2
  gcc -O0 -w -fno-pie -no-pie -fsanitize=kernel-address --param asan-instrumentation-with-call-threshold=0 --param asan-stack=0 --param asan-globals=0 -fno-builtin-memchr -c "$D/rx.c" -o "$D/rx.o"
  gcc -O1 -w -fno-builtin -no-pie -I"$D" "$D/m.c" "$D/rx.o" -o "$D/m"; "$D/m"
}
a=$(one '(?:^|b)[a-c]+\d'); b=$(one 'b[a-c]+\d')
echo "(?:^|b)[a-c]+\\d  one rx_match: $a"; echo "b[a-c]+\\d  one rx_match: $b"
set -- $a $b
if [ "$2" -gt 60000 ] && [ "$4" -lt 100 ]; then echo "match_filter: OK (the search answers for the whole text)"; else echo "match_filter: FAIL"; exit 1; fi
