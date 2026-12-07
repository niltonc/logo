#!/usr/bin/env python3
"""Acesso aos contornos vetorizados do logo atual (atual/contornos.json)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "atual", "contornos.json")))


def r(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def select(x0=-1e9, y0=-1e9, x1=1e9, y1=1e9):
    """Contornos cujo bbox está inteiro dentro da janela dada (coordenadas do PNG original)."""
    return [c for c in DATA["contours"] if c["bbox"][0] >= x0 and c["bbox"][1] >= y0 and c["bbox"][2] <= x1 and c["bbox"][3] <= y1]


def path_d(cs, k=1.0, dx=0.0, dy=0.0):
    out = []
    for c in cs:
        segs = c["segs"]
        out.append(f"M{r(segs[0][0] * k + dx)} {r(segs[0][1] * k + dy)}")
        for s in segs:
            if (abs(s[2] - (s[0] + (s[6] - s[0]) / 3)) < 0.02 and abs(s[3] - (s[1] + (s[7] - s[1]) / 3)) < 0.02
                    and abs(s[4] - (s[0] + (s[6] - s[0]) * 2 / 3)) < 0.02 and abs(s[5] - (s[1] + (s[7] - s[1]) * 2 / 3)) < 0.02):
                out.append(f"L{r(s[6] * k + dx)} {r(s[7] * k + dy)}")
            else:
                out.append("C" + " ".join(f"{r(s[i] * k + dx)} {r(s[i + 1] * k + dy)}" for i in (2, 4, 6)))
        out.append("Z")
    return " ".join(out)


def bbox(cs):
    return (min(c["bbox"][0] for c in cs), min(c["bbox"][1] for c in cs), max(c["bbox"][2] for c in cs), max(c["bbox"][3] for c in cs))


WORD = lambda: select(y1=660, x1=1300)          # "ellas"
HEART = lambda: select(x0=1270, y0=540, y1=670)  # coração
TAG = lambda: select(y0=700)                     # assinatura cursiva original

if __name__ == "__main__":
    d = path_d(DATA["contours"])
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {DATA["width"]} {DATA["height"]}" width="{DATA["width"]}" height="{DATA["height"]}">\n'
           f'  <title>ellas — logo atual vetorizado</title>\n  <path fill="#E6A9B5" fill-rule="evenodd" d="{d}"/>\n</svg>\n')
    open(os.path.join(HERE, "atual", "logo-atual-vetor.svg"), "w", encoding="utf-8").write(svg)
    print("wrote atual/logo-atual-vetor.svg", len(svg), "bytes;", "word", bbox(WORD()), "heart", bbox(HEART()))
