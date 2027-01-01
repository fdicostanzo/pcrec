/* r70 ans: every match of one artifact over a fixed subject set, each subject ending at a guard page (PROT_NONE right
 * after its last byte), printed as one digest line.  cc -O2 -I<dir of rx.h> -DRXC='"rx.c"' ans.c -o ans; ./ans [utf8]
 * Subjects: every string of 0 to 3 TOKENS over ALPHA (a token is one byte, or one 2-byte UTF-8 letter), then 300 seeded
 * strings of 4 to 300 tokens; a find-all from 0 (the next start is the match's end, or one past an empty match).
 * Output: `subjects N matches M digest D` (FNV-1a over every subject's index, rc and spans). */
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
#include RXC

static const char *ALPHA[] = { "a", "b", "c", "z", "x", "q", "A", "B", "Z", "Q", "0", "1", "9", " ", "\t", ".", "!", "?",
                               ",", ";", ":", "@", "#", "<", ">", "_", "=", "-", "%", "\xc3\xa9", "\xc3\x89" };
#define NALPHA (sizeof ALPHA / sizeof ALPHA[0])
static uint64_t h = 1469598103934665603ull;
static void mix(uint64_t v) { for (int i = 0; i < 8; i++) { h ^= (v >> (8 * i)) & 0xff; h *= 1099511628211ull; } }
static unsigned char *page_end;   /* the first byte of the guard page */
static long nsub, nmatch;

static void run(const unsigned char *src, size_t n)
{
    unsigned char *s = page_end - n;
    memcpy(s, src, n);
    static ptrdiff_t sp[RX_NCAPS > 0 ? RX_NCAPS : 1][2];
    mix((uint64_t)nsub++);
    for (size_t p = 0; p <= n;) {
        int rc = rx_search(s, n, p, sp);
        mix((uint64_t)(int64_t)rc);
        if (rc <= 0) break;
        nmatch++;
        for (int k = 0; k < RX_NCAPS; k++) { mix((uint64_t)sp[k][0]); mix((uint64_t)sp[k][1]); }
        p = sp[0][1] > sp[0][0] ? (size_t)sp[0][1] : (size_t)sp[0][0] + 1;
    }
}

int main(int argc, char **argv)
{
    int utf8 = argc > 1 && !strcmp(argv[1], "utf8");
    size_t na = utf8 ? NALPHA : NALPHA - 2;           /* the byte encodings take one-byte tokens only */
    long pg = sysconf(_SC_PAGESIZE);
    size_t room = (size_t)pg * 4;
    unsigned char *m = mmap(NULL, room + (size_t)pg, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANON, -1, 0);
    if (m == MAP_FAILED || mprotect(m + room, (size_t)pg, PROT_NONE)) { perror("mmap"); return 2; }
    page_end = m + room;
    unsigned char buf[1024];
    for (size_t len = 0; len <= 3; len++) {
        size_t total = 1;
        for (size_t i = 0; i < len; i++) total *= na;
        for (size_t c = 0; c < total; c++) {
            size_t n = 0, x = c;
            for (size_t i = 0; i < len; i++) { const char *t = ALPHA[x % na]; x /= na; memcpy(buf + n, t, strlen(t)); n += strlen(t); }
            run(buf, n);
        }
    }
    uint64_t r = 0x7070202612310001ull;
    for (int k = 0; k < 300; k++) {
        r ^= r << 13; r ^= r >> 7; r ^= r << 17;
        size_t len = 4 + r % 297, n = 0;
        for (size_t i = 0; i < len && n + 2 < sizeof buf; i++) {
            r ^= r << 13; r ^= r >> 7; r ^= r << 17;
            /* letters most of the time, so runs and landmarks both occur */
            const char *t = ALPHA[(r >> 8) % 4 ? (r >> 16) % 10 : (r >> 16) % na];
            memcpy(buf + n, t, strlen(t)); n += strlen(t);
        }
        run(buf, n);
    }
    printf("subjects %ld matches %ld digest %016llx\n", nsub, nmatch, (unsigned long long)h);
    return 0;
}
