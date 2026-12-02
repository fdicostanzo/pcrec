# predrespell1201: whole-span overrides for respell.py (exact old span text -> new text, with the reason).
# Loaded by respell.py with exec; each ov(old, new, why).
ov('some(@d, S) := !occurs.none(@d, S)', 'some(@d, S) := at_least(@d, S, 1)',
   'counting-family-home drops `none`; `some` keeps a body in the language over the native `at_least`')
ov('< <= > >= ==', '< <= > >=', 'number-or-text-literal: `==` dropped (the list of comparison marks)')
