#!/usr/bin/env python3
"""Compara o PNG original com a renderização do vetor (canal verde) e resume o erro."""
import sys
import trace
a = trace.read_png(sys.argv[1]); b = trace.read_png(sys.argv[2])
w, h = a[0], a[1]
assert (b[0], b[1]) == (w, h), (b[0], b[1])
bad = tot = 0
cells = {}
for y in range(h):
    ra, rb = a[3][y][1::a[2]], b[3][y][1::b[2]]
    for x in range(w):
        d = abs(ra[x] - rb[x])
        tot += d
        if d > 60:
            bad += 1
            cells[(x // 98, y // 98)] = cells.get((x // 98, y // 98), 0) + 1
ink = sum(1 for y in range(h) for g in a[3][y][1::a[2]] if g < 200)
print(f"erro médio {tot / (w * h):.3f}/255 · pixels divergentes {bad} ({100 * bad / ink:.2f}% da área de tinta)")
print("piores células (98px):", sorted(cells.items(), key=lambda kv: -kv[1])[:6])
