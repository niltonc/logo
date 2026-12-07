#!/usr/bin/env python3
"""ellas — soie & soi · refino do logo atual (rodada 2).

Parte do logo atual vetorizado (atual/contornos.json) e gera, em ./refino/:
  atual-*     o logo de hoje, como está (referência "antes")
  r1-*        Restauro   — mesma marca, vetor limpo, assinatura corrigida e legível
  r2-*        Refino     — + coração assentado como ponto final, respiro entre e/l, assinatura na largura do nome
  r3-*        Essencial  — sem coração, assinatura discreta
Uso: python3 build_refino.py
"""
import math
import os

import atual_vetor as A
import build as B

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "refino")
ROSA = "#E6A9B5"
r = A.r

BASE = 635.2            # linha de base do nome no PNG original
WORD_R = 1298.3         # borda direita do "s"


def is_e(c):
    return c["bbox"][2] <= 386.5


def shifted(cs, dx=0.0, dy=0.0, k=1.0, ox=0.0, oy=0.0):
    """Copia contornos aplicando escala k em torno de (ox, oy) e depois translação."""
    out = []
    for c in cs:
        segs = []
        for s in c["segs"]:
            segs.append([(v - (ox if i % 2 == 0 else oy)) * k + (ox if i % 2 == 0 else oy) + (dx if i % 2 == 0 else dy)
                         for i, v in enumerate(s)])
        xs = [s[i] for s in segs for i in (0, 2, 4, 6)]
        ys = [s[i] for s in segs for i in (1, 3, 5, 7)]
        out.append({"bbox": [min(xs), min(ys), max(xs), max(ys)], "segs": segs})
    return out


def tagline(x0, x1, base, k, sw, track=None):
    """'soie & soi' em traço monolinear. track=None → justifica entre x0 e x1; senão centra."""
    seq = [("s", 62), ("o", 100), ("i", 0), ("e", 100), (" ", 40), ("&", 82), (" ", 40), ("s", 62), ("o", 100), ("i", 0)]
    glyphs = sum(wd for _, wd in seq)
    n = len(seq) - 1
    if track is None:
        track = ((x1 - x0) / k - glyphs) / n
        start = x0
    else:
        start = (x0 + x1) / 2 - (glyphs + track * n) * k / 2
    g = B.G(start, base, k)
    x = 0
    dots = []
    for ch, wd in seq:
        if ch == "s": B.m_s(g, x)
        elif ch == "o": B.m_o(g, x)
        elif ch == "e": B.m_e(g, x)
        elif ch == "&": B.m_amp(g, x)
        elif ch == "i":
            B.m_i(g, x)
            dx, dy = g.xy(x, 140)
            dots.append((dx, dy, sw * 0.74))
        x += wd + track
    return g.out(), dots


def svg_doc(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {r(w)} {r(h)}" width="{r(w)}" height="{r(h)}" '
            f'role="img" aria-labelledby="title">\n  <title id="title">{title.replace("&", "&amp;")}</title>\n{body}\n</svg>\n')


def compose(name, title, shapes, tag=None, height=256, pad=0.06, square=False):
    """shapes: contornos em coordenadas do PNG; tag: (d, dots, sw) idem. Ajusta tudo ao canvas."""
    x0, y0, x1, y1 = A.bbox(shapes)
    if tag:
        d, dots, sw, (tx0, ty0, tx1, ty1) = tag
        x0, y0, x1, y1 = min(x0, tx0), min(y0, ty0), max(x1, tx1), max(y1, ty1)
    bw, bh = x1 - x0, y1 - y0
    if square:
        W = H = 256
        k = min(W * (1 - 2 * pad) / bw, H * (1 - 2 * pad) / bh)
    else:
        H = height
        k = H * (1 - 2 * pad) / bh
        W = math.ceil(bw * k + 2 * pad * H)
    dx = (W - bw * k) / 2 - x0 * k
    dy = (H - bh * k) / 2 - y0 * k
    body = [f'  <path id="marca" fill="{ROSA}" fill-rule="evenodd" d="{A.path_d(shapes, k, dx, dy)}"/>']
    if tag:
        body.append(f'  <g id="assinatura" transform="translate({r(dx)} {r(dy)}) scale({r(k)})">')
        body.append(f'    <path fill="none" stroke="{ROSA}" stroke-width="{r(sw)}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/>')
        for (cx, cy, cr) in dots:
            body.append(f'    <circle cx="{r(cx)}" cy="{r(cy)}" r="{r(cr)}" fill="{ROSA}"/>')
        body.append("  </g>")
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(svg_doc(W, H, title, "\n".join(body)))
    print("wrote", name, f"{W}x{H}")


def main():
    word, heart, old_tag = A.WORD(), A.HEART(), A.TAG()
    e = [c for c in word if is_e(c)]
    rest = [c for c in word if not is_e(c)]

    # ── Atual (antes) ──
    compose("atual-lockup.svg", "ellas — logo atual", word + heart + old_tag)
    compose("atual-symbol.svg", "ellas — logo atual (quadrado)", word + heart + old_tag, square=True)

    # ── R1 · Restauro: tudo como está; assinatura corrigida, centrada ──
    k, sw = 0.64, 10.0
    d, dots = tagline(0, 1372, 800, k, sw, track=70)
    tb = (200, 800 - 140 * k - sw, 1172, 800 + sw)
    compose("r1-lockup.svg", "ellas — soie & soi · Restauro", word + heart, (d, dots, sw, tb))
    compose("r1-symbol.svg", "ellas — Restauro (quadrado)", word + heart, square=True)

    # ── R2 · Refino: respiro e|l, coração assentado na linha de base, assinatura na largura do nome ──
    e2 = shifted(e, dx=-9)
    hx0, hy0, hx1, hy1 = A.bbox(heart)
    hk = 0.92
    h2 = shifted(heart, k=hk, ox=hx0, oy=hy1)                 # reduz ancorando no canto inferior esquerdo
    h2 = shifted(h2, dx=12, dy=(BASE + 5) - hy1)              # ponta 5 px abaixo da base (compensação ótica)
    left = A.bbox(e2)[0]
    k, sw = 0.68, 10.5
    d, dots = tagline(left + 6, WORD_R - 6, 806, k, sw)
    tb = (left, 806 - 140 * k - sw, WORD_R, 806 + sw)
    compose("r2-lockup.svg", "ellas — soie & soi · Refino", e2 + rest + h2, (d, dots, sw, tb))
    # avatar: e + coração como ponto final
    ex0, ey0, ex1, ey1 = A.bbox(e)
    ha = shifted(heart, k=1.15, ox=hx0, oy=hy1)
    ha = shifted(ha, dx=(ex1 + 8) - hx0, dy=(BASE + 7) - hy1)
    compose("r2-symbol.svg", "ellas — monograma e + coração", e + ha, square=True, pad=0.13)

    # ── R3 · Essencial: sem coração; assinatura menor e centrada ──
    k, sw = 0.56, 9.0
    d, dots = tagline(left, WORD_R, 790, k, sw, track=96)
    tb = (150, 790 - 140 * k - sw, 1150, 790 + sw)
    compose("r3-lockup.svg", "ellas — soie & soi · Essencial", e2 + rest, (d, dots, sw, tb))
    compose("r3-symbol.svg", "ellas — monograma e", e, square=True, pad=0.14)


if __name__ == "__main__":
    main()
