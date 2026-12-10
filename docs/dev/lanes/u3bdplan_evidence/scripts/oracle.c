/* oracle PATTERN [utf] < subjects (one per line) : libpcre2-8 leftmost match per line, "s e" or "-" */
#define PCRE2_CODE_UNIT_WIDTH 8
#include <pcre2.h>
#include <stdio.h>
#include <string.h>
int main(int argc, char **argv) {
    int en; PCRE2_SIZE eo; uint32_t opt = (argc > 2 && !strcmp(argv[2], "utf")) ? PCRE2_UTF : 0;
    pcre2_code *re = pcre2_compile((PCRE2_SPTR)argv[1], PCRE2_ZERO_TERMINATED, opt, &en, &eo, NULL);
    if (!re) { fprintf(stderr, "compile error %d at %zu\n", en, (size_t)eo); return 2; }
    pcre2_match_data *md = pcre2_match_data_create_from_pattern(re, NULL);
    static char line[1 << 20];
    while (fgets(line, sizeof line, stdin)) {
        size_t n = strlen(line); if (n && line[n-1] == '\n') line[--n] = 0;
        int r = pcre2_match(re, (PCRE2_SPTR)line, n, 0, 0, md, NULL);
        if (r >= 0) { PCRE2_SIZE *ov = pcre2_get_ovector_pointer(md); printf("%zu %zu\n", (size_t)ov[0], (size_t)ov[1]); }
        else printf("-\n");
    }
    return 0;
}
