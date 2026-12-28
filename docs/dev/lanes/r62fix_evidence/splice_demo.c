#include <stdio.h>
#include <stdlib.h>
static void at(void) { fprintf(stderr, "MFTRACE REACH demo\n"); }
int main(void) { atexit(at); for (int i = 0; i < 400; i++) printf("g2_win_gen: line %03d padding padding padding\n", i); return 0; }
