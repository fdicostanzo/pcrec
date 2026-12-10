/* SOUND-1 shape check: gcc-16 -O2 -march=armv8-a -S hoist_s.c; count instructions between the loop label and its back-branch */
#define ARM_INL 1
#define HARN 1
#define main f0_main
#include "f0.c"
int e1(const unsigned char *s, size_t c) { return r1_1000(s, c); }
int e2(const unsigned char *s, size_t c) { return r2_1000(s, c); }
