# sweepfix2 report (r222 F1-F3)
Control expectation re-keyed on the level table (target_expects_text): admits a level -> must write text; no family (generic) -> must write none; family with no level (armv8-a today, writes its family guard) -> free, flips to must-write when a NEON level lands. No row -> old fail-closed rule; dumper parse error -> clean sys.exit.
Shown (scratch plants via monkeypatch wrapper): generic clean rc0; armv8-a real clean rc0; x86-64-v3 text+row blanked rc1; generic planted text rc1; armv8-a with a planted level and no output rc1. emit_sweep.py.test 38/38 PASS (new row), make strict, test-plan-lint clean.
Deviation from the ruling: armv8-a today writes its guard, so "admits none -> expects none" would have failed it; it is left free instead.
