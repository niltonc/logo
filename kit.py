#!/usr/bin/env python3
"""ellas — soie & soi · arquivos-mestre do kit.

Parte do logo oficial (oficial/logo-oficial.png, vetorizado em oficial/contornos.json) e o mantém intacto:
nome, coração e assinatura cursiva ficam exatamente onde estão na imagem.
Gera em ./kit/01-mestres/, só com formas preenchidas (sem traços, sem texto, sem fontes):
  ellas-logo-principal.svg   nome + coração + assinatura "soie & soi"
  ellas-logo-nome.svg        nome + coração (para tamanhos pequenos)
  ellas-monograma.svg        e + coração (avatar / selo)
  ellas-monograma-e.svg      só o e (favicon e tamanhos mínimos)
e a paleta (kit/paleta.svg).  Uso: python3 kit.py
"""
import json
import math
import os

from atual_vetor import bbox, path_d, r

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "kit")
MASTERS = os.path.join(KIT, "01-mestres")
DATA = json.load(open(os.path.join(HERE, "oficial", "contornos.json")))

ROSA = "#E6A9B5"       # cor principal (a do logo)
VINHO = "#9C4458"      # rosa profundo: textos, tamanhos pequenos
CARVAO = "#2A1E22"     # neutro escuro
SEDA = "#FBF4F1"       # neutro claro

BASE = 911.5           # linha de base do nome, em pixels da imagem oficial


def shifted(cs, dx=0.0, dy=0.0, k=1.0, ox=0.0, oy=0.0):
    """Copia contornos aplicando escala k em torno de (ox, oy) e depois translação."""
    out = []
    for c in cs:
        segs = [[(v - (ox if i % 2 == 0 else oy)) * k + (ox if i % 2 == 0 else oy) + (dx if i % 2 == 0 else dy)
                 for i, v in enumerate(s)] for s in c["segs"]]
        xs = [s[i] for s in segs for i in (0, 2, 4, 6)]
        ys = [s[i] for s in segs for i in (1, 3, 5, 7)]
        out.append({"bbox": [min(xs), min(ys), max(xs), max(ys)], "segs": segs})
    return out


def svg_doc(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {r(w)} {r(h)}" width="{r(w)}" height="{r(h)}" '
            f'role="img" aria-labelledby="title">\n  <title id="title">{title.replace("&", "&amp;")}</title>\n{body}\n</svg>\n')


def compose(name, title, groups, H=256, pad=0.07, square=False, color=ROSA):
    """groups: [(id, contornos)] em pixels da imagem oficial; ajusta tudo ao canvas, sem deformar."""
    x0, y0, x1, y1 = bbox([c for _, cs in groups for c in cs])
    bw, bh = x1 - x0, y1 - y0
    if square:
        W = 256
        K = min(W * (1 - 2 * pad) / bw, H * (1 - 2 * pad) / bh)
    else:
        K = H * (1 - 2 * pad) / bh
        W = math.ceil(bw * K + 2 * pad * H)
    dx = (W - bw * K) / 2 - x0 * K
    dy = (H - bh * K) / 2 - y0 * K
    body = [f'  <path id="{gid}" fill="{color}" fill-rule="evenodd" d="{path_d(cs, K, dx, dy)}"/>' for gid, cs in groups]
    os.makedirs(MASTERS, exist_ok=True)
    with open(os.path.join(MASTERS, name), "w", encoding="utf-8") as fh:
        fh.write(svg_doc(W, H, title, "\n".join(body)))
    print("wrote", name, f"{W}x{H}")


def palette():
    sw = [("Rosa ellas", ROSA, CARVAO), ("Vinho rosé", VINHO, "#FFFFFF"), ("Seda", SEDA, CARVAO), ("Carvão", CARVAO, "#FFFFFF")]
    body = []
    for i, (name, hx, ink) in enumerate(sw):
        x = 24 + i * 232
        stroke = ' stroke="#E7DCD8" stroke-width="1"' if hx == SEDA else ""
        body.append(f'  <rect x="{x}" y="24" width="216" height="216" rx="14" fill="{hx}"{stroke}/>')
        body.append(f'  <text x="{x + 20}" y="196" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" font-size="20" font-weight="600" fill="{ink}">{name}</text>')
        body.append(f'  <text x="{x + 20}" y="222" font-family="-apple-system, Helvetica Neue, Arial, sans-serif" font-size="16" fill="{ink}">{hx}</text>')
    with open(os.path.join(KIT, "paleta.svg"), "w", encoding="utf-8") as fh:
        fh.write(svg_doc(24 + 4 * 232 + 8, 264, "ellas — paleta de cores", "\n".join(body)))
    print("wrote paleta.svg")


def main():
    cs = DATA["contours"]
    tag = [c for c in cs if c["bbox"][1] > 1000]                                   # assinatura cursiva
    heart = [c for c in cs if c["bbox"][0] > 1800 and 780 < c["bbox"][1] < 1000]   # coração
    word = [c for c in cs if c["bbox"][3] <= BASE + 2]                             # ellas
    e = [c for c in word if c["bbox"][2] <= 556]
    assert len(heart) == 1 and len(word) == 6 and len(e) == 2 and len(tag) == len(cs) - 7, (len(heart), len(word), len(e), len(tag))

    # o logo, exatamente como na imagem oficial
    compose("ellas-logo-principal.svg", "ellas — soie & soi", [("nome", word), ("coracao", heart), ("assinatura", tag)])
    compose("ellas-logo-nome.svg", "ellas", [("nome", word), ("coracao", heart)], pad=0.09)

    # monograma: o e do nome + o coração como ponto final
    ex1 = bbox(e)[2]
    hx0, hy0, hx1, hy1 = bbox(heart)
    ha = shifted(shifted(heart, k=1.15, ox=hx0, oy=hy1), dx=(ex1 + 11) - hx0, dy=(BASE + 10) - hy1)
    compose("ellas-monograma.svg", "ellas — monograma", [("e", e), ("coracao", ha)], square=True, pad=0.13)
    compose("ellas-monograma-e.svg", "ellas — monograma (tamanhos mínimos)", [("e", e)], square=True, pad=0.12)
    palette()


if __name__ == "__main__":
    main()
