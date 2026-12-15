/* spanspike synthetic subjects: deterministic (xorshift64*, fixed seed), byte-identical on every box.
 * Stand-ins for the pcrec-bench capability subjects (absent on the Mac); the Linux job ALSO runs the real
 * bench files. usage: gen_subjects OUTDIR   (writes the four *.syn files)
 *   t-1m.syn            1,048,576 B of English-like prose: words, punctuation, "double" and 'single'
 *                       quotes (always paired, so quoted-delim's spans stay short), a key=value, an a@b and a (word) token now and then, lines of 60-110 bytes
 *   t-tail-txt-1m.syn   the same prose with no quote bytes (quoted-delim's no-candidate regime)
 *   t-hyb-logline-16k.syn  one 16,384-byte syslog line: "kern.info: " + prose without newline + "\n"
 *   t-evil-match-60k.syn   61,440 random lowercase letters (the bench file's stated content) */
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>

static uint64_t st = 0x9E3779B97F4A7C15ULL;
static uint64_t rnd(void) { st ^= st >> 12; st ^= st << 25; st ^= st >> 27; return st * 2685821657736338717ULL; }
static unsigned rn(unsigned n) { return (unsigned)(rnd() % n); }

static const char *W[] = {
    "the", "of", "and", "to", "a", "in", "is", "it", "you", "that", "he", "was", "for", "on", "are", "with",
    "as", "his", "they", "be", "at", "one", "have", "this", "from", "or", "had", "by", "word", "but", "what",
    "some", "we", "can", "out", "other", "were", "all", "there", "when", "up", "use", "your", "how", "said",
    "an", "each", "she", "which", "do", "their", "time", "if", "will", "way", "about", "many", "then", "them",
    "write", "would", "like", "so", "these", "her", "long", "make", "thing", "see", "him", "two", "has",
    "look", "more", "day", "could", "go", "come", "did", "number", "sound", "no", "most", "people", "my",
    "over", "know", "water", "than", "call", "first", "who", "may", "down", "side", "been", "now", "find",
    "any", "new", "work", "part", "take", "get", "place", "made", "live", "where", "after", "back", "little",
    "only", "round", "man", "year", "came", "show", "every", "good", "me", "give", "our", "under", "name",
    "very", "through", "just", "form", "sentence", "great", "think", "say", "help", "low", "line", "differ",
    "turn", "cause", "much", "mean", "before", "move", "right", "boy", "old", "too", "same", "tell", "does",
    "set", "three", "want", "air", "well", "also", "play", "small", "end", "put", "home", "read", "hand",
    "port", "large", "spell", "add", "even", "land", "here", "must", "big", "high", "such", "follow", "act",
    "why", "ask", "men", "change", "went", "light", "kind", "off", "need", "house", "picture", "try", "us",
    "again", "animal", "point", "mother", "world", "near", "build", "self", "earth", "father", "head",
    "stand", "own", "page", "should", "country", "found", "answer", "school", "grow", "study", "still",
    "learn", "plant", "cover", "food", "sun", "four", "between", "state", "keep", "eye", "never", "last",
    "let", "thought", "city", "tree", "cross", "farm", "hard", "start", "might", "story", "saw", "far", "sea",
    "draw", "left", "late", "run", "while", "press", "close", "night", "real", "life", "few", "north",
};
#define NW (sizeof W / sizeof W[0])

static size_t prose(unsigned char *o, size_t n, int quotes, int newlines)
{
    size_t p = 0, line = 0, linemax = 60 + rn(51);
    int cap = 1;
    while (p < n) {
        char tok[64];
        unsigned r = rn(1000);
        const char *w = W[rn(NW)];
        if (r < 4) snprintf(tok, sizeof tok, "%s=%u", w, rn(1000));
        else if (r < 6) snprintf(tok, sizeof tok, "%s@%s", w, W[rn(NW)]);
        else if (quotes && r < 20) snprintf(tok, sizeof tok, "\"%s %s\"", w, W[rn(NW)]);
        else if (quotes && r < 26) snprintf(tok, sizeof tok, "'%s'", w);
        else if (r < 34) snprintf(tok, sizeof tok, "(%s)", w);
        else snprintf(tok, sizeof tok, "%s", w);
        if (cap && tok[0] >= 'a' && tok[0] <= 'z') tok[0] = (char)(tok[0] - 32);
        cap = 0;
        size_t L = strlen(tok);
        for (size_t i = 0; i < L && p < n; i++) o[p++] = (unsigned char)tok[i], line++;
        unsigned q = rn(100);
        if (q < 6 && p < n) { o[p++] = '.'; line++; cap = 1; }
        else if (q < 11 && p < n) { o[p++] = ','; line++; }
        if (p >= n) break;
        if (newlines && line >= linemax) { o[p++] = '\n'; line = 0; linemax = 60 + rn(51); }
        else { o[p++] = ' '; line++; }
    }
    return p;
}

static void put(const char *dir, const char *name, const unsigned char *b, size_t n)
{
    char path[4096];
    snprintf(path, sizeof path, "%s/%s", dir, name);
    FILE *f = fopen(path, "wb");
    if (!f || fwrite(b, 1, n, f) != n) { perror(path); exit(1); }
    fclose(f);
}

int main(int argc, char **argv)
{
    if (argc != 2) { fprintf(stderr, "usage: gen_subjects OUTDIR\n"); return 2; }
    static unsigned char b[1 << 20];
    st = 0x9E3779B97F4A7C15ULL; prose(b, sizeof b, 1, 1); put(argv[1], "t-1m.syn", b, sizeof b);
    st = 0xD1B54A32D192ED03ULL; prose(b, sizeof b, 0, 1); put(argv[1], "t-tail-txt-1m.syn", b, sizeof b);
    st = 0x94D049BB133111EBULL;
    {
        const char *h = "kern.info: ";
        size_t n = 16384, hl = strlen(h);
        memcpy(b, h, hl);
        prose(b + hl, n - hl - 1, 1, 0);
        b[n - 1] = '\n';
        put(argv[1], "t-hyb-logline-16k.syn", b, n);
    }
    st = 0xBF58476D1CE4E5B9ULL;
    for (size_t i = 0; i < 61440; i++) b[i] = (unsigned char)('a' + rn(26));
    put(argv[1], "t-evil-match-60k.syn", b, 61440);
    return 0;
}
