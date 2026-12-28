#!/usr/bin/env python3
"""Makes pretty/width_tables.blood: which characters take no column on a terminal, and which take two.
usage: gen/width.py > pretty/width_tables.blood
From Python's copy of the Unicode Character Database (unicodedata): no column for the general categories Me, Mn and Cf but U+00AD, and for the
medial vowels and final consonants of Hangul, U+1160 to U+11FF; two for East_Asian_Width W and F. Unassigned characters in the planes 2 and 3 and in the
blocks of ideographs are W by the rule in EastAsianWidth.txt; unicodedata knows it."""
import sys, unicodedata as U
none = lambda c: (U.category(chr(c)) in ('Me', 'Mn', 'Cf') and c != 0xAD) or 0x1160 <= c <= 0x11FF
wide = lambda c: U.east_asian_width(chr(c)) in 'WF'
def table(name, what, f):
    v = []; c = 0xA0
    while c < 0x110000:
        if f(c):
            e = c
            while e + 1 < 0x110000 and f(e + 1): e += 1
            v += [c, e]; c = e
        c += 1
    print(f'/// {what}\nconst {name}: [u32; {len(v)}] = [')
    for i in range(0, len(v), 12): print('    ' + ', '.join(f'0x{x:x}' for x in v[i:i + 12]) + (',' if i + 12 < len(v) else ']'))
print(f'''/// Made by gen/width.py from the Unicode Character Database {U.unidata_version}; do not edit.
///
/// Copyright (c) 1991-2023 Unicode, Inc. All rights reserved. Distributed under the Terms of Use in https://www.unicode.org/copyright.html
/// (Unicode License v3). In each table: the first and the last character of every range.
namespace bgit.pretty
''')
table('NARROW', 'Characters without a column of their own.', none); print()
table('WIDE', 'Characters that take two columns.', wide)
