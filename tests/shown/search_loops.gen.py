"""Spec of search_loops.rxt: python3 -I tests/lib/p2gen.py tests/shown/search_loops.gen.py > tests/shown/search_loops.rxt"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shown_spec import blocks  # noqa: E402

HEAD = "# Patterns named by the search-loop study (docs/dev/lanes/findwhy_report.md) and shown to the owner.\n# (tests/shown/CLAUDE.md). Generated from the .gen.py beside this file;\n# every expectation is libpcre2 10.46's.\n"
# The bench's syslog line: SYSLOGBASE of logstash-patterns-core (patterns/legacy/grok-patterns, Apache-2.0,
# retrieved 2026-09-16) with its macros written out; pcrec-bench capability `wild-logparse-syslogbase-expanded`.
SYSLOG = (
    r'(?<timestamp>(?:\b(?:[Jj]an(?:uary|uar)?|[Ff]eb(?:ruary|ruar)?|[Mm](?:a|ä)?r(?:ch|z)?|[Aa]pr(?:il)?|'
    r'[Mm]a(?:y|i)?|[Jj]un(?:e|i)?|[Jj]ul(?:y|i)?|[Aa]ug(?:ust)?|[Ss]ep(?:tember)?|[Oo](?:c|k)?t(?:ober)?|'
    r'[Nn]ov(?:ember)?|[Dd]e(?:c|z)(?:ember)?)\b) +(?:(?:(?:0[1-9])|(?:[12][0-9])|(?:3[01])|[1-9])) (?:(?!'
    r'<[0-9])(?:(?:2[0123]|[01]?[0-9])):(?:(?:[0-5][0-9]))(?::(?:(?:(?:[0-5]?[0-9]|60)(?:[:.,][0-9]+)?)))('
    r'?![0-9]))) (?:(?:<(?<facility>\b(?:[0-9]+)\b).(?<priority>\b(?:[0-9]+)\b)>) )?(?<logsource>(?:(?:(?:'
    r'(?:(?:((([0-9A-Fa-f]{1,4}:){7}([0-9A-Fa-f]{1,4}|:))|(([0-9A-Fa-f]{1,4}:){6}(:[0-9A-Fa-f]{1,4}|((25[0'
    r'-5]|2[0-4]\d|1\d\d|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3})|:))|(([0-9A-Fa-f]{1,4}:){5}((('
    r':[0-9A-Fa-f]{1,4}){1,2})|:((25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}'
    r')|:))|(([0-9A-Fa-f]{1,4}:){4}(((:[0-9A-Fa-f]{1,4}){1,3})|((:[0-9A-Fa-f]{1,4})?:((25[0-5]|2[0-4]\d|1'
    r'\d\d|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}))|:))|(([0-9A-Fa-f]{1,4}:){3}(((:[0-9A-Fa-f]{1'
    r',4}){1,4})|((:[0-9A-Fa-f]{1,4}){0,2}:((25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d\d|[1'
    r'-9]?\d)){3}))|:))|(([0-9A-Fa-f]{1,4}:){2}(((:[0-9A-Fa-f]{1,4}){1,5})|((:[0-9A-Fa-f]{1,4}){0,3}:((25['
    r'0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}))|:))|(([0-9A-Fa-f]{1,4}:){1}('
    r'((:[0-9A-Fa-f]{1,4}){1,6})|((:[0-9A-Fa-f]{1,4}){0,4}:((25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)(\.(25[0-5]|2'
    r'[0-4]\d|1\d\d|[1-9]?\d)){3}))|:))|(:(((:[0-9A-Fa-f]{1,4}){1,7})|((:[0-9A-Fa-f]{1,4}){0,5}:((25[0-5]|'
    r'2[0-4]\d|1\d\d|[1-9]?\d)(\.(25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)){3}))|:)))(%.+)?)|(?:(?<![0-9])(?:(?:[0'
    r'-1]?[0-9]{1,2}|2[0-4][0-9]|25[0-5])[.](?:[0-1]?[0-9]{1,2}|2[0-4][0-9]|25[0-5])[.](?:[0-1]?[0-9]{1,2}'
    r'|2[0-4][0-9]|25[0-5])[.](?:[0-1]?[0-9]{1,2}|2[0-4][0-9]|25[0-5]))(?![0-9]))))|(?:\b(?:[0-9A-Za-z][0-'
    r'9A-Za-z-]{0,62})(?:\.(?:[0-9A-Za-z][0-9A-Za-z-]{0,62}))*(\.?|\b))))) (?:(?<program>[\x21-\x5a\x5c\x5'
    r'e-\x7e]+)(?:\[(?<pid>\b(?:[1-9][0-9]*)\b)\])?):'
)
ROWS = [
    (r'\d{4}', '2026', '202 6', {'mg': ['12345678 123 1234']}),
    (r'\d{8}', '20261226', '2026122 6', {'mg': ['1234567812345678 1234567']}),
    (r'(\d)(\d)(\d)', '123', '12 3', {'mg': ['1234567 12 3']}),
    (r'([[:upper:]]{2})\b', 'USA', 'Us USa', {'mg': ['AB CD ABC ABc'], 'po': 1}),
    (r'([.!?])\s', 'End. ', 'a.b !x', {'mg': ['a. b! c? d.e']}),
    (r'\b(\w\w)\b', 'to', 'a the', {'mg': ['to be or not to be']}),
    (r'^\d{5}(-\d{4})?$', '12345-6789', '12345-678', {'pre': '', 'post': '', 'more': ['12345', '12345\n', '123456']}),
    (r'(?:(x)){0}a(?1)b', 'axb', 'ab a xb', {'mg': ['axb ab axb axxb']}),
    (r'(?m).$', 'z', '\n\n', {'post': '', 'more': ['a\nbc\n\nd'], 'mg': ['ab\ncd\n\ne']}),
    (r'^(?>(?:kern|user|mail|daemon|auth|syslog|cron)\.(?:emerg|alert|crit|err|warning|notice|info|debug)): (.*)$',
     'daemon.err: disk full', 'daemon.error: disk full', {'pre': '', 'post': '', 'more': ['cron.info: ', 'x cron.info: y']}),
    (SYSLOG, 'Dec 26 08:55:06 web1 sshd[4242]:', 'Dec 26 08:55 web1 sshd', {'sep': '\n', 'more': ['Oct 11 22:14:15 10.0.0.7 su:']}),
]
BLOCKS = blocks(ROWS, 'all')
