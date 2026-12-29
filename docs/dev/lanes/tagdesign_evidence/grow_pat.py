"""the nginx error line with k of its real optional parts (grow.py, cost.py)."""
OF=['client: ([^,\\n]+)','server: ([^,\\n]*)','request: "([^"\\n]*)"','upstream: "([^"\\n]*)"','host: "([^"\\n]*)"','referrer: "([^"\\n]*)"']
NG=lambda k:r'^(\d{4}/\d\d/\d\d \d\d:\d\d:\d\d) \[(\w+)\] (\d+)#(\d+): (?:\*(\d+) )?(.*?)'+''.join('(?:, %s)?'%x for x in OF[:k])+'$'
