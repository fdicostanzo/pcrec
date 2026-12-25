#!/bin/sh
# usage: asan_forms.sh SET PROGRAM DIR : ASan build of the study forms (exact-size buffers, answers compared with today), to DIR/asanf/SET/PROGRAM/x TEXT..
D=$3; E=$(dirname "$(realpath "$0")"); P=$D/$1/$2; O=$D/asanf/$1/$2; mkdir -p $O
forms=$(sed -n 's/^V(\(.*\))$/\1/p' $P/list.h | grep -v '^vm_\|^trial_search')
for f in $forms; do s=${f%_search}; s=${s%_s}; timeout 100 gcc -O1 -g -w -fsanitize=address -c $P/$s.c -o $O/$s.o || exit 1; done
{ for f in $forms; do echo "int $f(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);"; done
echo "typedef int(*F)(const unsigned char*,size_t,size_t,ptrdiff_t(*)[2]);static F T[]={$(echo $forms | tr ' ' ',')};static const char*N[]={$(for f in $forms; do printf '"%s",' $f; done)};"; } > $O/h.h
timeout 100 gcc -O1 -g -w -fsanitize=address -include stddef.h -I$O $E/asan_forms.c $O/*.o -o $O/x
