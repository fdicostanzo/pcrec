/* oracle_all PATTERN [utf] < subjects : libpcre2-8 FIND-ALL (pcre2test /g semantics: after an empty
   match retry at the same offset with NOTEMPTY_ATSTART|ANCHORED, else advance one character),
   every match "s e" joined by ';', "-" if none. */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <string.h>
int main(int argc, char **argv) {
    int en; PCRE2_SIZE eo; int utf = argc > 2 && !strcmp(argv[2], "utf"); uint32_t opt = utf ? PCRE2_UTF : 0;
    pcre2_code *re = pcre2_compile((PCRE2_SPTR)argv[1], PCRE2_ZERO_TERMINATED, opt, &en, &eo, NULL);
    if (!re) { fprintf(stderr, "compile error %d at %zu\n", en, (size_t)eo); return 2; }
    pcre2_match_data *md = pcre2_match_data_create_from_pattern(re, NULL);
    static char line[1 << 20];
    while (fgets(line, sizeof line, stdin)) {
        size_t n = strlen(line); if (n && line[n-1] == '\n') line[--n] = 0;
        size_t start = 0; int any = 0; uint32_t flags = 0;
        for (;;) {
            if (start > n) break;
            int r = pcre2_match(re, (PCRE2_SPTR)line, n, start, flags, md, NULL);
            if (r < 0) {
                if (flags == 0) break;
                /* empty match retry failed: advance one character */
                flags = 0; start++;
                if (utf) while (start < n && (line[start] & 0xC0) == 0x80) start++;
                continue;
            }
            PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md);
            printf("%s%zu %zu", any ? ";" : "", (size_t)ov[0], (size_t)ov[1]); any = 1;
            start = ov[1];
            flags = (ov[0] == ov[1]) ? (PCRE2_NOTEMPTY_ATSTART | PCRE2_ANCHORED) : 0;
        }
        printf(any ? "\n" : "-\n");
    }
    return 0;
}
