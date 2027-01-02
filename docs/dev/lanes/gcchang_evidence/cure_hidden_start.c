int next (void);

#define JUMP \
  switch (next ()) \
    { \
    case 0: goto l0; case 1: goto l1; case 2: goto l2; case 3: goto l3; \
    case 4: goto l4; case 5: goto l5; case 6: goto l6; case 7: goto l7; \
    case 8: goto l8; case 9: goto l9; case 10: goto l10; case 11: goto l11; \
    case 12: goto l12; case 13: goto l13; case 14: goto l14; case 15: goto l15; \
    case 16: goto l16; case 17: goto l17; \
    }

int
f (void)
{
  int x = 1;
  __asm__ ("" : "+r" (x));
  if (next ()) { JUMP }
  x = 2;
  JUMP
  return x;
l0: JUMP return x;
l1: JUMP return x;
l2: JUMP return x;
l3: JUMP return x;
l4: JUMP return x;
l5: JUMP return x;
l6: JUMP return x;
l7: JUMP return x;
l8: JUMP return x;
l9: JUMP return x;
l10: JUMP return x;
l11: JUMP return x;
l12: JUMP return x;
l13: JUMP return x;
l14: JUMP return x;
l15: JUMP return x;
l16: JUMP return x;
l17: JUMP return x;
}
