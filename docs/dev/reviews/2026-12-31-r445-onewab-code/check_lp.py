import sys,re
S='/var/tmp/pcrec-pcrec/scratch/crit-onewab-code/borrow.9113eeb3/'
src=open(S+'tests/core/label_printers_check.py').read().replace("sys.exit(main())","pass")
g={'__name__':'x','__file__':S+'tests/core/label_printers_check.py'}
exec(compile(src,'lp','exec'),g)
cases={
'control: plain':'static void w2(B *b)\n{\n    printf(b, "q%d:\\n", s);\n}\n',
'attribute after params':'static void w2(B *b) __attribute__((noinline))\n{\n    printf(b, "q%d:\\n", s);\n}\n',
'attribute before':'static __attribute__((noinline)) void w2(B *b)\n{\n    printf(b, "q%d:\\n", s);\n}\n',
'colon in another call':'static void w2(B *b)\n{\n    printf(b, "q%d", s);\n    puts(b, ":\\n");\n}\n',
'%s: name argument':'static void w2(B *b)\n{\n    printf(b, "%s:\\n", name(s));\n}\n',
'colon in the argument':'static void w2(B *b)\n{\n    printf(b, "%s\\n", colon(s));\n}\n',
'format table at file level':'static const char *const F[] = { "q%d:\\n", "p%d:\\n" };\nstatic void w2(B *b)\n{\n    printf(b, F[k], s);\n}\n',
'macro format':'#define LAB "q%d:\\n"\nstatic void w2(B *b)\n{\n    printf(b, LAB, s);\n}\n',
'adjacent literals':'static void w2(B *b)\n{\n    printf(b, "q%d" ":\\n", s);\n}\n',
'label then blank and text':'static void w2(B *b)\n{\n    printf(b, "q%d: goto x;\\n", s);\n}\n',
'label then if':'static void w2(B *b)\n{\n    printf(b, "q%d:\\n    if (a) b;\\n", s);\n}\n',
'label then if same line':'static void w2(B *b)\n{\n    printf(b, "q%d: if (%s) {\\n", s);\n}\n',
'label then while no semicolon':'static void w2(B *b)\n{\n    printf(b, "q%d: while (at < end)\\n", s);\n}\n',
'label then format':'static void w2(B *b)\n{\n    printf(b, "q%d: %s", s, t);\n}\n',
'tab indent':'static void w2(B *b)\n{\n    printf(b, "\\tq%d:\\n", s);\n}\n',
'label after brace':'static void w2(B *b)\n{\n    printf(b, "} q%d:\\n", s);\n}\n',
'indent %s no blank':'static void w2(B *b)\n{\n    printf(b, "%sq%d:\\n", ind, s);\n}\n',
'%*s indent':'static void w2(B *b)\n{\n    printf(b, "%*sq%d:\\n", 4, "", s);\n}\n',
'%02d':'static void w2(B *b)\n{\n    printf(b, "q%02d:\\n", s);\n}\n',
'%zu':'static void w2(B *b)\n{\n    printf(b, "q%zu:\\n", s);\n}\n',
'PRId':'static void w2(B *b)\n{\n    printf(b, "q%" PRId32 ":\\n", s);\n}\n',
'case per state (switch loop)':'static void w2(B *b)\n{\n    printf(b, "case %d:\\n", s);\n}\n',
'computed goto table':'static void w2(B *b)\n{\n    printf(b, "&&q%d,", s);\n}\n',
'char putc colon':'static void w2(B *b)\n{\n    printf(b, "q%d", s); putc(b, 58);\n}\n',
}
for n,t in cases.items():
    r=g['judge']({'src/gen/x.c':t},'')[0]
    print('%-34s %s'%(n,'SEEN '+r[0][13:60] if r else 'unseen'))
