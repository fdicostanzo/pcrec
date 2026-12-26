#!/bin/sh
# r64des site map: every tracked file (lane reports, reviews, journals and
# history excluded: records, not readers) naming each contract item the three
# Q-1 options move. Usage: sitemap.sh WORKTREE
W=$1
for q in 'replaced call' 's8-3-p1' '§8\.3¶1' 's6-3-10-p8' 'SIMD_GUARDED_BYTES' 'MF_SITE_ABI' \
         'simd_open' 'B-walk' 'RB_WALK' 'span-vector' 'wf_ren_check' 'wf_tables_check' 'MEMFN_FORMS'; do
  L=$(git -C "$W" grep -l -e "$q" -- . ':!docs/dev/lanes' ':!docs/dev/reviews' ':!docs/dev/dev_journal.md' \
      ':!docs/dev/history' ':!memfn/docs/journal.md' ':!memfn/docs/responses.md' ':!memfn/docs/requests.md')
  printf '== %s: %s files\n' "$q" "$(printf '%s\n' "$L" | grep -c .)"
  printf '%s\n' "$L" | sed 's/^/   /'
done
