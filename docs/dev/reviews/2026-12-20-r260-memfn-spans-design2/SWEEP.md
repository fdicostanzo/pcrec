# Identity sweep: BASE (kit 6ad97ca86) vs U1 PROTOTYPE (from rev 1 text)

Command: PCREC_BOXLOCK=0 python3 -I proto/tree/scripts/emit_sweep.py --ref-bin base/build/pcrec --bin proto/tree/build/pcrec --tree proto/tree --no-self-check --jobs 4 [--extra-base=-e utf8]

## byte base: DONE rc=0, 0 movers, 0 asymmetric on every stream (11:11 local)
-- stream: c-default --
  population=8091 both_ok(reach)=7421 both_refuse=670 movers=0 asymmetric=0
-- stream: c-vm --
  population=8091 both_ok(reach)=7421 both_refuse=670 movers=0 asymmetric=0
-- stream: emit-ir-vm --
  population=8091 both_ok(reach)=7445 both_refuse=646 movers=0 asymmetric=0
-- stream: facts --
  population=8091 both_ok(reach)=7439 both_refuse=652 movers=0 asymmetric=0
-- stream: emit-ir-auto --
  population=8091 both_ok(reach)=8091 both_refuse=0 movers=0 asymmetric=0
-- stream: emit-ir-auto[-fno-prefilter] --
  population=8091 both_ok(reach)=8091 both_refuse=0 movers=0 asymmetric=0
-- stream: emit-ir-auto[-fprefilter] --
  population=8091 both_ok(reach)=8091 both_refuse=0 movers=0 asymmetric=0
-- stream: emit-ir-auto[-fno-prefilter-collapse] --
  population=8091 both_ok(reach)=8091 both_refuse=0 movers=0 asymmetric=0
-- stream: stderr --
  population=8091 both_ok(reach)=8091 both_refuse=0 movers=0 asymmetric=0
-- stream: composition --
  population=489 both_ok(reach)=40 both_refuse=449 movers=0 asymmetric=0
-- stream: dumps --
  population=7 both_ok(reach)=7 both_refuse=0 movers=0 asymmetric=0
elapsed: 573.2s
emit_sweep: DONE rc=0

## utf8 base: DONE rc=0, 0 movers, 0 asymmetric (11:17 local, 412 s)
