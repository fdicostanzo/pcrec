#!/usr/bin/env bash
case " $* " in *bool-ops*) kill -SEGV $$;; esac
exec /var/tmp/pcrec-pcrec/scratch/crit-featmix-code/borrow.658c33ab/build/pcrec "$@"
