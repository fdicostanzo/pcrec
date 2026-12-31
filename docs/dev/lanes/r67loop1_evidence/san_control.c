#include <stdint.h>
int main(int c,char**v){char *p=(char*)(uintptr_t)-8; p += c*16; return p!=0;}
