#include <stdlib.h>
int main(int c,char**v){char *p=malloc(4); int r=p[c+3]; free(p); return r;}
