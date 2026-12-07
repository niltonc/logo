#!/usr/bin/env python3
"""Monta a pasta site/ com a apresentação pronta para hospedar (GitHub + Vercel).

Copia kit/04-apresentacao/apresentacao.html para site/index.html, acrescenta o que uma página
pública precisa (idioma, ajuste para celular, ícone, pedido para não aparecer em buscadores)
e leva junto os ícones e a página da paleta (site/paleta.html). Rode de novo sempre que algo mudar.
Uso: python3 publicar.py
"""
import hashlib
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "kit")
SITE = os.path.join(HERE, "site")

HEAD = (
    '<meta name="viewport" content="width=1340">'
    '<meta name="robots" content="noindex, nofollow">'
    '<meta name="description" content="ellas — soie &amp; soi. Identidade visual: logo, versões, cores e embalagens.">'
    '<meta name="theme-color" content="#3A0A14">'
    '<link rel="icon" href="favicon.ico?v=@V@" sizes="48x48">'
    '<link rel="icon" href="favicon.svg?v=@V@" type="image/svg+xml">'
    '<link rel="apple-touch-icon" href="apple-touch-icon.png?v=@V@">'
    # os slides têm 1280 px fixos: em janelas mais estreitas, a página encolhe para caber
    '<script>addEventListener("DOMContentLoaded",function(){function f(){document.body.style.zoom='
    'Math.min(1,document.documentElement.clientWidth/1340)}f();addEventListener("resize",f)})</script>'
)
ICONES = ["favicon.ico", "favicon.svg", "apple-touch-icon.png"]


def main():
    os.makedirs(SITE, exist_ok=True)
    with open(os.path.join(KIT, "04-apresentacao", "apresentacao.html"), encoding="utf-8") as fh:
        doc = fh.read()
    # o navegador guarda o favicon por muito tempo; o ?v= muda quando o ícone muda e força a troca
    with open(os.path.join(KIT, "03-icones-web", "favicon.ico"), "rb") as fh:
        v = hashlib.md5(fh.read()).hexdigest()[:8]
    charset = "<meta charset='utf-8'>"
    assert charset in doc and "<html lang='en'>" in doc, "o cabeçalho da apresentação mudou"
    doc = doc.replace("<html lang='en'>", "<html lang='pt-BR'>", 1).replace(charset, charset + HEAD.replace("@V@", v), 1)
    with open(os.path.join(SITE, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(doc)
    for nome in ICONES:
        shutil.copyfile(os.path.join(KIT, "03-icones-web", nome), os.path.join(SITE, nome))
    # a página única da paleta vai junto, em /paleta.html
    with open(os.path.join(KIT, "paleta.html"), encoding="utf-8") as fh:
        pal = fh.read()
    extra = ('<meta name="robots" content="noindex, nofollow"><link rel="icon" href="favicon.ico?v=@V@" sizes="48x48">'
             '<link rel="icon" href="favicon.svg?v=@V@" type="image/svg+xml">').replace("@V@", v)
    with open(os.path.join(SITE, "paleta.html"), "w", encoding="utf-8") as fh:
        fh.write(pal.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + extra, 1))
    with open(os.path.join(SITE, "robots.txt"), "w", encoding="utf-8") as fh:
        fh.write("User-agent: *\nDisallow: /\n")
    print("site/ atualizado:", ", ".join(sorted(f for f in os.listdir(SITE) if not f.startswith("."))))


if __name__ == "__main__":
    main()
