#!/usr/bin/env bash
# \G from beyond the end and near SIZE_MAX, ASan, subject buffer of exactly n bytes.  sm.sh PCREC OUTDIR
P=$1 D=$2; mkdir -p "$D"
cat > "$D/drv.c" <<'C'
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "g.h"
int main(void)
{
    const char *T[] = { "", "a", "abb", "aaaaa", "foobar", "b", "ab abb ab\n" };
    long calls = 0, bad = 0;
    for (size_t t = 0; t < sizeof T / sizeof *T; t++) {
        size_t n = strlen(T[t]);
        unsigned char *s = malloc(n ? n : 1);
        memcpy(s, T[t], n);
        const size_t at[] = { n + 1, n + 2, n + 3, SIZE_MAX, SIZE_MAX - 1, SIZE_MAX - 2, SIZE_MAX - 8 };
        for (size_t k = 0; k < sizeof at / sizeof *at; k++) {
            ptrdiff_t caps[RX_NCAPS][2];
            rx_ctx c = { .subject = s, .len = n, .pos = at[k] };
            calls += 2;
            if (rx_search(n ? s : s + 1, n, at[k], caps) != 0) bad++;
            if (!n) c.subject = s + 1;
            if (rx_match(&c) != -1) bad++;
        }
        free(s);
    }
    printf("calls %ld wrong %ld\n", calls, bad);
    return bad != 0;
}
C
fail=0; i=0
while IFS= read -r pat; do
    for e in "" --engine=dfa --no-captures; do
        i=$((i+1))
        "$P" -p rx --features all $e -o "$D/g.c" --pattern "$pat" >/dev/null 2>&1 || { echo "refused $e $pat"; continue; }
        gcc -O1 -fsanitize=address -w -I"$D" "$D/drv.c" "$D/g.c" -o "$D/run" || { echo "BUILD FAIL $e $pat"; fail=1; continue; }
        r=$(gnutimeout 60 "$D/run" 2>&1) || { echo "FAIL $e $pat: $(printf '%s' "$r" | head -3)"; fail=1; continue; }
        echo "ok $e $pat: $r"
    done
done <<'P'
\G
\Ga*
(?:\G|^)a*
\G(a)*
\G(?!b)
(?<=b)\G
\Gfoo|bar
^a*
(?m)^foobar
(?m:^)([^\n ]{2,})?(\W{2}|ab{2}\b)*(b)(?=a)
P
echo "sm: fail=$fail"
