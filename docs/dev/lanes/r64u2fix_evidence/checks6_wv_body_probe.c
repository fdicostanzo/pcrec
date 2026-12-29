#define main g2_gen_main
#include "g2_win_gen.c"
#undef main
int main(void)
{
    /* a body that stopped walking, then a later file-scope function with a loop */
    const char *ft = "static size_t g2w1_mf1_wv__body(const unsigned char *s, size_t n, size_t c)\n{\n    return c;\n}\n\n"
                     "static int later(void)\n{\n    int k = 0; while (k < 3) k++; size_t g2w1_mf1_k = 0; (void)g2w1_mf1_k; return k;\n}\n";
    size_t l;
    const char *b = wv_body(ft, &l);
    int bounded = span_has(b, l, "while (") || span_has(b, l, "_k = ");
    int unbounded = strstr(strstr(ft, "_wv__body("), "while (") != NULL;
    printf("stopped body: bounded scan counts a walk %d, the unbounded scan (before r411) %d\n", bounded, unbounded);
    const char *ft2 = "static size_t g2w1_mf1_wv__body(const unsigned char *s, size_t n, size_t c)\n{\n    while (c < n && !(s[c] == 48)) c++; \n    return c;\n}\n";
    b = wv_body(ft2, &l);
    printf("walking body: bounded scan counts a walk %d\n", span_has(b, l, "while ("));
    return !(bounded == 0 && unbounded == 1 && span_has(b, l, "while ("));
}
