#!/usr/bin/env python3
"""Etiquetas, sacolas e caixas da ellas, nos tamanhos P, M e G.

Gera em kit/05-embalagens/ a arte de cada peça em SVG e PDF, no tamanho real em milímetros e com
3 mm de sangria. O logo entra sempre a partir dos mestres do kit, sem alteração: só é posicionado,
redimensionado por igual e pintado numa das cores aprovadas.
Uso: python3 embalagens.py
"""
import math
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "kit")
OUT = os.path.join(KIT, "05-embalagens")
sys.path.insert(0, os.path.join(HERE, "..", ".claude", "skills", "logo-design", "scripts"))

import cores  # noqa: E402  (paleta única do kit)

VINHO, VINHO_ELEGANTE, ROSE, BLUSH = cores.VINHO_PROFUNDO, cores.VINHO_ELEGANTE, cores.ROSE_SEDA, cores.BLUSH
VINHO_SOMBRA, BLUSH_SOMBRA = "#2A060D", "#C59A9A"   # só nas prévias, para dar volume
SANGRIA = 3.0

# ---- medidas (mm) -------------------------------------------------------------------------------
ETIQUETA = {"w": 50, "h": 90, "furo_d": 4, "furo_y": 9}
TAMANHOS = ["P", "M", "G"]
# sacola: largura × altura × lateral; "logo" = largura do logo principal na frente
SACOLAS = {
    "P": {"w": 180, "h": 240, "lateral": 80, "logo": 126},
    "M": {"w": 260, "h": 320, "lateral": 100, "logo": 160},
    "G": {"w": 320, "h": 420, "lateral": 120, "logo": 186},
}
# caixa tampa e fundo: largura × profundidade × altura; "logo" = largura do logo principal na tampa
CAIXAS = {
    "P": {"w": 160, "d": 120, "h": 50, "logo": 100},
    "M": {"w": 240, "d": 180, "h": 60, "logo": 136},
    "G": {"w": 320, "d": 240, "h": 80, "logo": 172},
}


# ---- logo a partir dos mestres ------------------------------------------------------------------
def _mestre(nome):
    with open(os.path.join(KIT, "01-mestres", nome), encoding="utf-8") as fh:
        ds = re.findall(r'<path[^>]*\sd="([^"]+)"', fh.read())
    nums = [float(n) for d in ds for n in re.findall(r"-?\d+\.?\d*", d)]
    xs, ys = nums[0::2], nums[1::2]
    return ds, (min(xs), min(ys), max(xs), max(ys))


MESTRES = {k: _mestre(f) for k, f in {
    "principal": "ellas-logo-principal.svg", "nome": "ellas-logo-nome.svg",
    "monograma": "ellas-monograma.svg", "e": "ellas-monograma-e.svg"}.items()}


def logo(versao, cor, cx, cy, largura):
    """O logo centrado em (cx, cy) com a largura dada (mm). Escala uniforme, cor única."""
    ds, (x0, y0, x1, y1) = MESTRES[versao]
    s = largura / (x1 - x0)
    tx, ty = cx - largura / 2 - x0 * s, cy - (y1 - y0) * s / 2 - y0 * s
    paths = "".join(f'<path d="{d}"/>' for d in ds)
    return f'<g transform="translate({tx:.3f} {ty:.3f}) scale({s:.5f})" fill="{cor}" fill-rule="evenodd">{paths}</g>'


def altura_logo(versao, largura):
    _, (x0, y0, x1, y1) = MESTRES[versao]
    return largura * (y1 - y0) / (x1 - x0)


# ---- letras de tamanho (P, M, G) construídas em traço fino, já em contorno ------------------------
T = 8.0  # espessura do traço numa altura de 100


def _g():
    a = math.radians(-42)
    ox, oy = 50 + 50 * math.cos(a), 50 + 50 * math.sin(a)
    ix, iy = 50 + (50 - T) * math.cos(a), 50 + (50 - T) * math.sin(a)
    r = 50 - T
    return [f"M{ox:.2f} {oy:.2f} A50 50 0 1 0 100 50 L{100 - T:.2f} 50 A{r} {r} 0 1 1 {ix:.2f} {iy:.2f} Z",
            f"M56 50 H{100 - T + 1:.2f} V{50 + T} H56 Z"]


def _m():
    w, d = 88.0, 8.6
    c = w / 2
    return [f"M0 0 H{T} V100 H0 Z", f"M{w - T} 0 H{w} V100 H{w - T} Z",
            f"M0 0 H{d} L{c + d / 2} 100 H{c - d / 2} Z", f"M{w} 0 H{w - d} L{c - d / 2} 100 H{c + d / 2} Z"]


LETRAS = {
    "P": (51.0, [f"M0 0 H24 A27 27 0 0 1 51 27 A27 27 0 0 1 24 54 H{T} V100 H0 Z "
                 f"M{T} {T} H24 A19 19 0 0 1 43 27 A19 19 0 0 1 24 46 H{T} Z"]),
    "M": (88.0, _m()),
    "G": (100.0, _g()),
}


def letra(ch, cor, cx, cy, altura):
    w, ds = LETRAS[ch]
    s = altura / 100.0
    paths = "".join(f'<path d="{d}"/>' for d in ds)
    cx += {"P": 0.035}.get(ch, 0) * altura   # o P pesa para a esquerda: compensação óptica
    return (f'<g transform="translate({cx - w * s / 2:.3f} {cy - altura / 2:.3f}) scale({s:.5f})" fill="{cor}" '
            f'fill-rule="evenodd">{paths}</g>')


def _circ(cx, cy, r):
    return (f"M{cx - r:.3f} {cy:.3f} A{r} {r} 0 0 1 {cx:.3f} {cy - r:.3f} A{r} {r} 0 0 1 {cx + r:.3f} {cy:.3f} "
            f"A{r} {r} 0 0 1 {cx:.3f} {cy + r:.3f} A{r} {r} 0 0 1 {cx - r:.3f} {cy:.3f} Z")


def anel(cx, cy, r, traco, cor):
    return f'<path fill="{cor}" fill-rule="evenodd" d="{_circ(cx, cy, r)} {_circ(cx, cy, r - traco)}"/>'


def fundo(w, h, cor):
    s = SANGRIA
    return f'<rect x="{-s}" y="{-s}" width="{w + 2 * s}" height="{h + 2 * s}" fill="{cor}"/>'


# ---- as peças (coordenadas em mm, origem no canto do corte) --------------------------------------
def etiqueta_frente():
    w, h = ETIQUETA["w"], ETIQUETA["h"]
    return w, h, fundo(w, h, VINHO) + logo("nome", ROSE, w / 2, 50, 34)


def etiqueta_verso(tam):
    w, h = ETIQUETA["w"], ETIQUETA["h"]
    cx = w / 2
    body = (fundo(w, h, ROSE) + anel(cx, 31, 11, 0.4, VINHO) + letra(tam, VINHO, cx, 31, 9.5)
            + logo("monograma", VINHO_ELEGANTE, cx, 80.5, 9))
    return w, h, body


def sacola_frente(tam):
    m = SACOLAS[tam]
    return m["w"], m["h"], fundo(m["w"], m["h"], VINHO) + logo("principal", ROSE, m["w"] / 2, m["h"] * 0.47, m["logo"])


def caixa_tampa(tam):
    m = CAIXAS[tam]
    return m["w"], m["d"], fundo(m["w"], m["d"], VINHO) + logo("principal", ROSE, m["w"] / 2, m["d"] * 0.49, m["logo"])


def svg(w, h, body, titulo, sangria=SANGRIA, px_por_mm=None):
    """SVG da peça. Com sangria, o tamanho vem em mm reais; sem ela, é a prévia no corte."""
    W, H = w + 2 * sangria, h + 2 * sangria
    size = f'width="{W}mm" height="{H}mm"' if px_por_mm is None else f'width="{W * px_por_mm:.1f}" height="{H * px_por_mm:.1f}"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" {size} viewBox="{-sangria} {-sangria} {W} {H}">'
            f'<title>{titulo}</title>{body}</svg>\n')


PECAS = (
    [("etiquetas", "ellas-etiqueta-frente", "Etiqueta — frente", etiqueta_frente())]
    + [("etiquetas", f"ellas-etiqueta-verso-{t.lower()}", f"Etiqueta — verso {t}", etiqueta_verso(t)) for t in TAMANHOS]
    + [("sacolas", f"ellas-sacola-{t.lower()}-frente", f"Sacola {t} — frente e verso", sacola_frente(t)) for t in TAMANHOS]
    + [("caixas", f"ellas-caixa-{t.lower()}-tampa", f"Caixa {t} — tampa", caixa_tampa(t)) for t in TAMANHOS]
)


# ---- prévias (ilustrações para a apresentação; não são arte de impressão) -------------------------
def previa_etiqueta(lado, tam=None):
    """Etiqueta no corte, com o furo vazado."""
    w, h, body = etiqueta_frente() if lado == "frente" else etiqueta_verso(tam)
    r, fy = ETIQUETA["furo_d"] / 2, ETIQUETA["furo_y"]
    clip = (f'<defs><clipPath id="c" clip-rule="evenodd"><path d="M0 0 H{w} V{h} H0 Z {_circ(w / 2, fy, r)}"/></clipPath></defs>'
            f'<g clip-path="url(#c)">{body}</g>')
    return w, h, f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" style="display:block;width:100%">{clip}</svg>'


def previa_sacola(tam):
    """Sacola de frente, com um pouco da lateral e as alças."""
    m = SACOLAS[tam]
    w, h, g = m["w"], m["h"], m["lateral"]
    dx, dy = g * 0.42, g * 0.16
    al = w * 0.30                     # altura da alça
    top = al + dy + 4
    x1, x2 = w * 0.30, w * 0.70
    alca = lambda ox, oy, cor: (f'<path d="M{x1 + ox:.1f} {top + oy:.1f} C{x1 + ox:.1f} {top + oy - al * 1.25:.1f} '
                                f'{x2 + ox:.1f} {top + oy - al * 1.25:.1f} {x2 + ox:.1f} {top + oy:.1f}" fill="none" '
                                f'stroke="{cor}" stroke-width="{max(2.6, w * 0.013):.1f}" stroke-linecap="round"/>')
    _, _, body = sacola_frente(tam)
    W, H = w + dx + 2, top + h + 2
    return W, H, (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.1f} {H:.1f}" style="display:block;width:100%">'
        f'{alca(dx * 0.75, -dy * 0.75, BLUSH_SOMBRA)}'
        f'<path d="M{w} {top} L{w + dx:.1f} {top - dy:.1f} V{top + h - dy:.1f} L{w} {top + h} Z" fill="{VINHO_SOMBRA}"/>'
        f'<svg x="0" y="{top:.1f}" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'
        f'{alca(0, 0, BLUSH)}</svg>')


def previa_caixa(tam):
    """Caixa vista de cima e de frente: tampa Vinho Profundo com o logo, fundo Vinho Elegante."""
    m = CAIXAS[tam]
    w, d, h = m["w"], m["d"], m["h"]
    aba = h * 0.42                    # altura da aba da tampa
    _, _, body = caixa_tampa(tam)
    borda = 'stroke="#4A1420" stroke-width="0.4"'
    return w + 2, d + h + 2, (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 -1 {w + 2} {d + h + 2}" style="display:block;width:100%">'
        f'<rect x="1.2" y="{d + aba - 0.5:.1f}" width="{w - 2.4}" height="{h - aba + 0.5:.1f}" fill="{VINHO_ELEGANTE}"/>'
        f'<rect x="0" y="{d}" width="{w}" height="{aba:.1f}" fill="{VINHO_SOMBRA}" {borda}/>'
        f'<svg x="0" y="0" width="{w}" height="{d}" viewBox="0 0 {w} {d}">{body}</svg>'
        f'<rect x="0" y="0" width="{w}" height="{d}" fill="none" {borda}/></svg>')


# ---- saída --------------------------------------------------------------------------------------
def pdf(svg_text, w_mm, h_mm, destino):
    """Imprime o SVG em PDF vetorial, com a página no tamanho exato (peça + sangria)."""
    import render_png
    chrome = render_png.find_chrome()
    if not chrome:
        return False
    with tempfile.TemporaryDirectory() as tmp:
        page = os.path.join(tmp, "p.html")
        with open(page, "w", encoding="utf-8") as fh:
            fh.write(f'<!doctype html><meta charset="utf-8"><style>@page{{size:{w_mm}mm {h_mm}mm;margin:0}}'
                     f'html,body{{margin:0;padding:0}}svg{{display:block}}</style>{svg_text}')
        cmd = [chrome, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={os.path.join(tmp, 'u')}",
               "--no-pdf-header-footer", f"--print-to-pdf={destino}", "file://" + page]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90, check=False)
    return os.path.exists(destino)


def main():
    feitos = 0
    for pasta, nome, titulo, (w, h, body) in PECAS:
        d = os.path.join(OUT, pasta)
        os.makedirs(d, exist_ok=True)
        art = svg(w, h, body, f"ellas — {titulo}")
        with open(os.path.join(d, nome + ".svg"), "w", encoding="utf-8") as fh:
            fh.write(art)
        ok = pdf(art, w + 2 * SANGRIA, h + 2 * SANGRIA, os.path.join(d, nome + ".pdf"))
        feitos += 1
        print(f"{pasta}/{nome}: {w} x {h} mm + sangria{'' if ok else '  (PDF não gerado)'}")
    print(feitos, "peças")


if __name__ == "__main__":
    main()
