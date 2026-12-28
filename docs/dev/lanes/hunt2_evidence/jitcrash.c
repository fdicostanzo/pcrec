/* jitcrash.c : libpcre2 10.46 alone, no pcrec. gcc -o jitcrash jitcrash.c -lpcre2-8 ; ./jitcrash OPTIONS(hex) EXTRA(0 interpreter, 1 JIT) PATTERN TEXT */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
int main(int c, char **v)
{
    int e; PCRE2_SIZE o; pcre2_code *p = pcre2_compile((PCRE2_SPTR)v[3], PCRE2_ZERO_TERMINATED, strtoul(v[1], 0, 16), &e, &o, NULL); if (!p) return printf("refused %d\n", e), 1;
    int j = atoi(v[2]) ? pcre2_jit_compile(p, PCRE2_JIT_COMPLETE) : 0; size_t n = strlen(v[4]);
    char *m = mmap(NULL, 12288, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0); mprotect(m + 8192, 4096, PROT_NONE); char *s = m + 8192 - n; memcpy(s, v[4], n);
    pcre2_match_data *d = pcre2_match_data_create(20, NULL); int r = pcre2_match(p, (PCRE2_SPTR)s, n, 0, PCRE2_NO_UTF_CHECK, d, NULL);
    printf("jit_compile %d match %d\n", j, r); return 0;
}
