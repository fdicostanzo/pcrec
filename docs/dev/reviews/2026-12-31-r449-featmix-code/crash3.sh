#!/usr/bin/env bash
for a in "$@"; do case "$a" in *foobar*'&'*) kill -SEGV $$;; esac; done
exec /var/tmp/pcrec-pcrec/scratch/crit-featmix-code/borrow.658c33ab/build/pcrec "$@"
