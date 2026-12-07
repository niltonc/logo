#!/usr/bin/env python3
"""Variações de cor e ícones web, a partir dos mestres (kit/01-mestres).

Recria kit/02-variacoes/ e kit/03-icones-web/ do zero. Cada versão do logo sai em Rosé Seda,
Vinho Profundo, preto e branco (SVG e PNG transparente), mais um PNG pronto da combinação
principal: Rosé Seda sobre Vinho Profundo.
Uso: python3 variacoes.py   (depois de python3 kit.py)
"""
import os
import shutil
import subprocess
import sys

import cores

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "kit")
SCRIPTS = os.path.join(HERE, "..", ".claude", "skills", "logo-design", "scripts")
sys.path.insert(0, SCRIPTS)
import render_png  # noqa: E402

M = os.path.join(KIT, "01-mestres")
V = os.path.join(KIT, "02-variacoes")
W = os.path.join(KIT, "03-icones-web")
ROSE, VINHO = cores.ROSE_SEDA, cores.VINHO_PROFUNDO
# pasta, mestre, título, largura do PNG, só as versões de uma cor?
VERSOES = [
    ("logo-principal", "ellas-logo-principal.svg", "ellas — soie & soi", 2000, True),
    ("logo-nome", "ellas-logo-nome.svg", "ellas", 2000, True),
    ("monograma", "ellas-monograma.svg", "ellas — monograma", 1024, False),
    ("monograma-e", "ellas-monograma-e.svg", "ellas — monograma e", 1024, True),
]


def run(*args):
    subprocess.run([sys.executable, *args], check=True, stdout=subprocess.DEVNULL)


def export(master, out, title, png, only=None, extra=()):
    cmd = [os.path.join(SCRIPTS, "export_variants.py"), os.path.join(M, master), "--out-dir", out, "--title", title,
           "--mono", ROSE, "--mono", VINHO, "--png", str(png), *extra]
    if only:
        cmd += ["--only", *only]
    run(*cmd)


def tile_svg(e_svg_path, raio):
    """O "e" em Rosé Seda sobre um quadrado Vinho Profundo: favicon que funciona em aba clara e escura."""
    with open(e_svg_path, encoding="utf-8") as fh:
        t = fh.read()
    inner = t[t.index(">", t.index("<svg")) + 1:t.rindex("</svg>")]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256"><title>ellas</title>'
            f'<rect width="256" height="256" rx="{raio}" fill="{VINHO}"/>'
            f'<g transform="translate(128 128) scale(0.86) translate(-128 -128)">{inner}</g></svg>\n')


def main():
    for d in (V, W):
        shutil.rmtree(d, ignore_errors=True)
    for pasta, master, titulo, png, mono_only in VERSOES:
        out = os.path.join(V, pasta)
        if mono_only:
            export(master, out, titulo, png, only=["black", "white", "mono"])
        else:
            export(master, out, titulo, png, extra=["--icon-bg", VINHO, "--icon-fg", ROSE])
        # a combinação principal, pronta para usar: Rosé Seda sobre Vinho Profundo
        base = master[:-4]
        src = os.path.join(out, f"{base}-mono-{ROSE[1:].lower()}.svg")
        dst = os.path.join(out, f"{base}-rose-seda-sobre-vinho-{png}.png")
        if pasta.startswith("logo"):
            run(os.path.join(SCRIPTS, "render_png.py"), src, "-o", dst, "--width", str(png), "--height", str(png * 5 // 8),
                "--padding", "0.16", "--bg", VINHO)
        else:
            run(os.path.join(SCRIPTS, "render_png.py"), src, "-o", dst, "--size", str(png), "--padding", "0.08", "--bg", VINHO)
        print("variações:", pasta)

    # ícones web: tile vinho com o "e" em rosé
    e_rose = os.path.join(V, "monograma-e", f"ellas-monograma-e-mono-{ROSE[1:].lower()}.svg")
    run(os.path.join(SCRIPTS, "export_variants.py"), os.path.join(M, "ellas-monograma.svg"), "--out-dir", W, "--title", "ellas",
        "--only", "app-icon", "--web-icons", "--icon-bg", VINHO, "--icon-fg", ROSE, "--favicon-source", e_rose)
    # favicon: troca o "e" solto pelo tile, que não depende da cor da aba do navegador
    fav = os.path.join(W, "favicon.svg")
    with open(fav, "w", encoding="utf-8") as fh:
        fh.write(tile_svg(e_rose, 48))
    pngs = []
    for s in (16, 32, 48):
        p = os.path.join(W, f"favicon-{s}.png")
        render_png.render(fav, p, s, s)
        pngs.append(p)
    render_png.write_ico(pngs, os.path.join(W, "favicon.ico"))
    for nome in ("site.webmanifest", "head-snippet.html"):
        p = os.path.join(W, nome)
        with open(p, encoding="utf-8") as fh:
            t = fh.read()
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(t.replace("#E6A9B5", VINHO))
    print("ícones web:", ", ".join(sorted(os.listdir(W))))


if __name__ == "__main__":
    main()
