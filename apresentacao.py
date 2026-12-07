#!/usr/bin/env python3
"""Gera a apresentação do kit em português.

Usa o presentation_board.py da skill logo-design sem alterá-lo: os rótulos fixos (em inglês)
são traduzidos no HTML final e em cada slide antes de virar PNG.
Uso: python3 apresentacao.py
"""
import base64
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "..", ".claude", "skills", "logo-design", "scripts")
sys.path.insert(0, SKILL)
import presentation_board as pb  # noqa: E402
import render_png  # noqa: E402
sys.path.insert(0, HERE)
import embalagens as emb  # noqa: E402

PT = [
    (">What we heard<", ">O que ouvimos<"), (">The brief<", ">O briefing<"), (" · in use<", " · em uso<"),
    (">Shopping bag<", ">Sacola<"), (">Packaging<", ">Embalagem<"), (">Social profile<", ">Perfil nas redes<"),
    (">Storefront / signage<", ">Fachada<"), (">Business cards<", ">Cartão de visita<"),
    (">Laptop sticker<", ">Adesivo / selo<"), (">Tote bag<", ">Ecobag<"), (">Next steps<", ">Como usar<"), (">Notes<", ">Resumo<"),
    ("<b>Alex Morgan</b><br>Founder<br>alex@ellas.com", "<b>Seu nome</b><br>Cargo<br>contato"),
]


def tr(text):
    for a, b in PT:
        text = text.replace(a, b)
    return text


def patch_file(path):
    with open(path, encoding="utf-8") as fh:
        t = fh.read()
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(tr(t))


_shot = render_png.screenshot_html


def shot(html_path, out, w, h):
    patch_file(html_path)
    return _shot(html_path, out, w, h)


render_png.screenshot_html = shot

CORES = [
    # nome, HEX, RGB, CMYK aproximado, uso, cor do texto sobre a amostra, variação do logo mostrada sobre ela
    ("Rosa ellas", "#E6A9B5", "230 · 169 · 181", "0 · 27 · 21 · 10", "Cor do logo; tamanhos grandes e fundos", "#2A1E22", "white"),
    ("Vinho rosé", "#9C4458", "156 · 68 · 88", "0 · 56 · 44 · 39", "Logo pequeno, textos e detalhes", "#FFFFFF", "white"),
    ("Seda", "#FBF4F1", "251 · 244 · 241", "0 · 3 · 4 · 2", "Fundo claro e embalagens", "#2A1E22", "mono-9c4458"),
    ("Carvão", "#2A1E22", "42 · 30 · 34", "0 · 29 · 19 · 84", "Textos longos e fundo escuro", "#FFFFFF", "mono-e6a9b5"),
]


def img(kit_dir, *parts):
    with open(os.path.join(kit_dir, *parts), "rb") as fh:
        return "data:image/svg+xml;base64," + base64.b64encode(fh.read()).decode("ascii")


def frame(kicker, title, idea, body, brand_line, page):
    return (f'<section class="slide"><div class="kicker">{kicker}</div><h2>{title}</h2><p class="idea">{idea}</p>'
            f'{body}<div class="foot"><span>{brand_line}</span><span>{page}</span></div></section>')


SEDA, ROSA, VINHO, CARVAO = "#FBF4F1", "#E6A9B5", "#9C4458", "#2A1E22"
TILE = "border-radius:14px;display:flex;align-items:center;justify-content:center;"


def versions_slide(kit_dir, brand_line, page):
    """As quatro versões, cada uma com quando usar e o tamanho mínimo."""
    items = [
        ("ellas-logo-principal.svg", "Principal", "Nome, coração e assinatura. Para tamanhos grandes.", "Mínimo: 400 px ou 80 mm de largura", "max-height:150px"),
        ("ellas-logo-nome.svg", "Nome", "Sem a assinatura. Para aplicações pequenas.", "Mínimo: 64 px ou 15 mm de largura", "max-height:118px"),
        ("ellas-monograma.svg", "Monograma", "O e com o coração. Avatar, selo, etiqueta e lacre.", "Mínimo: 24 px ou 6 mm", "max-height:150px"),
        ("ellas-monograma-e.svg", "Monograma e", "Só o e. Favicon e tamanhos mínimos.", "Mínimo: 16 px ou 4 mm", "max-height:150px"),
    ]
    cells = []
    for f, name, use, minimum, size in items:
        cells.append(
            f'<div><div style="{TILE}background:{SEDA};height:186px"><img src="{img(kit_dir, "01-mestres", f)}" alt="" style="{size};max-width:78%"></div>'
            f'<div style="margin-top:10px;font-size:17px;font-weight:650">{name}</div>'
            f'<div style="font-size:14px;margin-top:3px;line-height:1.4">{use} <span style="color:var(--muted)">{minimum}</span></div></div>')
    body = f'<div style="display:grid;grid-template-columns:1fr 1fr;gap:18px 26px;margin-top:14px">{"".join(cells)}</div>'
    return frame("Versões", "As quatro versões do logo", "Cada tamanho tem a sua versão: quando uma deixa de ser legível, entra a seguinte.", body, brand_line, page)


def monogram_slide(kit_dir, brand_line, page):
    """O monograma em destaque: grande, em escala real e nos seus usos."""
    v = lambda *parts: img(kit_dir, "02-variacoes", *parts)
    big = (f'<div style="{TILE}background:{SEDA};height:430px"><img src="{img(kit_dir, "01-mestres", "ellas-monograma.svg")}" alt="" style="height:330px"></div>')
    ladder = "".join(
        f'<div style="text-align:center"><div style="height:70px;display:flex;align-items:flex-end;justify-content:center">'
        f'<img src="{src}" alt="" style="width:{px}px;height:{px}px"></div><div style="font-size:12px;color:var(--muted);margin-top:6px">{px} px{note}</div></div>'
        for px, src, note in [(64, v("monograma", "ellas-monograma-mono-9c4458.svg"), ""), (32, v("monograma", "ellas-monograma-mono-9c4458.svg"), ""),
                              (24, v("monograma", "ellas-monograma-mono-9c4458.svg"), ""), (16, v("monograma-e", "ellas-monograma-e-mono-9c4458.svg"), " · só o e")])
    white = v("monograma", "ellas-monograma-white.svg")
    uses = [
        (f'<img src="{v("monograma", "ellas-monograma-app-icon.svg")}" alt="" style="width:112px;height:112px">', "Ícone de app"),
        (f'<div style="{TILE}width:112px;height:112px;border-radius:50%;background:{ROSA}"><img src="{white}" alt="" style="width:78px"></div>', "Avatar"),
        (f'<div style="{TILE}width:112px;height:112px;border-radius:50%;background:{VINHO}"><img src="{white}" alt="" style="width:78px"></div>', "Selo / lacre"),
        (f'<div style="{TILE}width:112px;height:112px;border-radius:50%;background:{CARVAO}"><img src="{v("monograma", "ellas-monograma-mono-e6a9b5.svg")}" alt="" style="width:78px"></div>', "Etiqueta"),
    ]
    uses_html = "".join(f'<div style="text-align:center">{h}<div style="font-size:13px;color:var(--muted);margin-top:8px">{lbl}</div></div>' for h, lbl in uses)
    right = (f'<div><div style="font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)">Em tamanho real</div>'
             f'<div style="display:flex;gap:34px;align-items:flex-end;margin-top:6px">{ladder}</div>'
             f'<div style="font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin-top:44px">Onde usar</div>'
             f'<div style="display:flex;gap:26px;margin-top:14px">{uses_html}</div>'
             f'<p style="font-size:15px;line-height:1.5;margin-top:34px;max-width:520px">O e é o do próprio nome e o coração é o ponto final do logo, um pouco maior e mais perto, para os dois lerem como uma peça só.</p></div>')
    body = f'<div style="display:grid;grid-template-columns:430px 1fr;gap:54px;margin-top:14px;align-items:start">{big}{right}</div>'
    return frame("Monograma", "e + coração", "A versão do logo para quando o nome inteiro não cabe.", body, brand_line, page)


def variations_slide(kit_dir, brand_line, page):
    """Cada versão nas quatro cores, sobre o fundo em que é aprovada."""
    cols = [("Rosa", "mono-e6a9b5", "#FFFFFF", True), ("Vinho rosé", "mono-9c4458", SEDA, False), ("Preto", "black", "#FFFFFF", True), ("Branco", "white", CARVAO, False)]
    rows = [("logo-principal", "ellas-logo-principal", "max-height:104px"), ("logo-nome", "ellas-logo-nome", "max-height:82px"), ("monograma", "ellas-monograma", "max-height:96px")]
    head = "".join(f'<div style="font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)">{name}</div>' for name, *_ in cols)
    cells = []
    for folder, base, size in rows:
        for _name, variant, bg, border in cols:
            b = "border:1px solid #E9E4DF;" if border else ""
            cells.append(f'<div style="{TILE}{b}background:{bg};height:142px"><img src="{img(kit_dir, "02-variacoes", folder, f"{base}-{variant}.svg")}" alt="" style="{size};max-width:72%"></div>')
    body = (f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px 16px;margin-top:10px">{head}{"".join(cells)}</div>')
    return frame("Variações", "Uma cor de cada vez", "O logo é sempre de uma cor só. Estas são as quatro permitidas, nos fundos em que funcionam.", body, brand_line, page)


def palette_slide(kit_dir, brand_line, page):
    """Slide de cores: cada amostra traz o logo na versão aprovada para aquele fundo."""
    cells = []
    for name, hx, rgb, cmyk, use, ink, variant in CORES:
        logo = os.path.join(kit_dir, "02-variacoes", "logo-nome", f"ellas-logo-nome-{variant}.svg")
        with open(logo, "rb") as fh:
            src = "data:image/svg+xml;base64," + base64.b64encode(fh.read()).decode("ascii")
        border = "border:1px solid #E7DCD8;" if hx == "#FBF4F1" else ""
        cells.append(
            f'<div><div style="background:{hx};{border}border-radius:14px;height:250px;display:flex;align-items:center;'
            f'justify-content:center"><img src="{src}" alt="" style="width:74%"></div>'
            f'<div style="margin-top:16px;font-size:19px;font-weight:650">{name}</div>'
            f'<div style="font-size:15px;margin-top:6px;line-height:1.55">HEX {hx}<br>RGB {rgb}<br>CMYK {cmyk}</div>'
            f'<div style="font-size:14px;margin-top:8px;color:var(--muted);line-height:1.4">{use}</div></div>')
    return (f'<section class="slide"><div class="kicker">Cores</div><h2>Paleta</h2>'
            f'<p class="idea">O rosa é a cor do logo. As outras três dão apoio: contraste, fundo e texto.</p>'
            f'<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:22px;margin-top:26px">{"".join(cells)}</div>'
            f'<p class="muted" style="margin-top:22px;max-width:900px;font-size:13px">CMYK aproximado, sem perfil de cor: peça prova à gráfica antes de imprimir em quantidade.</p>'
            f'<div class="foot"><span>{brand_line}</span><span>{page}</span></div></section>')


SOMBRA = "filter:drop-shadow(0 3px 9px rgba(42,30,34,.17))"
ROTULO = "font-size:13px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted)"


def _notas(titulo, linhas):
    itens = "".join(f'<li style="margin-top:9px">{linha}</li>' for linha in linhas)
    return (f'<div><div style="{ROTULO}">{titulo}</div>'
            f'<ul style="margin:8px 0 0;padding-left:18px;font-size:14.5px;line-height:1.45">{itens}</ul></div>')


def _pecas(itens, alinhar="flex-end", gap=44):
    """Fila de peças na mesma escala: (svg, largura em px, nome, medida/uso)."""
    cells = "".join(
        f'<div style="width:{w}px"><div style="{SOMBRA}">{svg}</div>'
        f'<div style="font-size:16px;font-weight:650;margin-top:14px">{nome}</div>'
        f'<div style="font-size:13px;color:var(--muted);margin-top:3px;line-height:1.4;white-space:nowrap">{leg}</div></div>'
        for svg, w, nome, leg in itens)
    return f'<div style="display:flex;gap:{gap}px;align-items:{alinhar}">{cells}</div>'


def tags_slide(kit_dir, brand_line, page):
    """Etiqueta de roupa: frente e os três versos, em 96 px por polegada (tamanho real na tela)."""
    px = 96 / 25.4
    e = emb.ETIQUETA
    itens = [(emb.previa_etiqueta("frente")[2], round(e["w"] * px), "Frente", "igual nas três")]
    itens += [(emb.previa_etiqueta("verso", t)[2], round(e["w"] * px), f"Verso {t}", "tamanho da peça") for t in emb.TAMANHOS]
    notas = _notas("Medidas e uso", [
        f'{e["w"]} × {e["h"]} mm, com furo de {e["furo_d"]} mm para o cordão.',
        "Frente em rosa ellas, com o nome em branco.",
        "Verso em seda: a letra do tamanho em vinho rosé e o monograma no pé.",
        "O espaço livre do verso é para o adesivo de preço e código de barras.",
        "Sugestão: cartão fosco de 300 g e cordão vinho rosé.",
    ])
    body = f'<div style="display:grid;grid-template-columns:auto 1fr;gap:56px;margin-top:22px;align-items:start">{_pecas(itens, gap=30)}{notas}</div>'
    return frame("Etiquetas", "Etiqueta P, M e G", "Uma frente só e um verso para cada tamanho de peça.", body, brand_line, page)


def bags_slide(kit_dir, brand_line, page):
    px = 0.80
    usos = {"P": "peças avulsas", "M": "conjuntos e biquínis", "G": "pijamas, robes e presentes"}
    itens = []
    for t in emb.TAMANHOS:
        m = emb.SACOLAS[t]
        w, _h, svg = emb.previa_sacola(t)
        itens.append((svg, round(w * px), f"Sacola {t}", f'{m["w"] // 10} × {m["h"] // 10} × {m["lateral"] // 10} cm<br>{usos[t]}'))
    notas = _notas("Como é", [
        "Papel rosa ellas por fora, com o logo principal em branco na frente e no verso.",
        "Laterais e fundo lisos, na mesma cor.",
        "Alça em cordão ou gorgorão vinho rosé.",
        "Medidas em largura × altura × lateral. Ajuste às medidas padrão da sua gráfica.",
    ])
    body = f'<div style="display:grid;grid-template-columns:auto 1fr;gap:50px;margin-top:4px;align-items:end">{_pecas(itens, gap=40)}{notas}</div>'
    return frame("Sacolas", "Sacola P, M e G", "O rosa do logo vira a cor da sacola; o logo aparece em branco.", body, brand_line, page)


def boxes_slide(kit_dir, brand_line, page):
    px = 0.98
    usos = {"P": "peças avulsas", "M": "conjuntos e biquínis", "G": "pijamas, robes e presentes"}
    itens = []
    for t in emb.TAMANHOS:
        m = emb.CAIXAS[t]
        w, _h, svg = emb.previa_caixa(t)
        itens.append((svg, round(w * px), f"Caixa {t}", f'{m["w"] // 10} × {m["d"] // 10} × {m["h"] // 10} cm<br>{usos[t]}'))
    notas = _notas("Como é", [
        "Caixa de tampa e fundo. Tampa em seda, com o logo principal em rosa.",
        "Fundo em rosa ellas, liso.",
        "Por dentro, papel de seda fechado com o selo do monograma.",
        "Medidas em largura × profundidade × altura. Ajuste às medidas padrão da sua gráfica.",
    ])
    body = f'<div style="display:grid;grid-template-columns:auto 1fr;gap:50px;margin-top:30px;align-items:end">{_pecas(itens, gap=40)}{notas}</div>'
    return frame("Caixas", "Caixa P, M e G", "Ao abrir a sacola rosa, a caixa clara traz o logo como ele é: rosa sobre fundo claro.", body, brand_line, page)


def add_slides(out, kit_dir, slides_dir, builders):
    """Insere os slides extras antes do último, renumera e gera os PNGs correspondentes."""
    with open(out, encoding="utf-8") as fh:
        doc = fh.read()
    secs = re.findall(r'<section class="slide.*?</section>', doc, flags=re.S)
    last = secs[-1]
    n = len(secs)
    brand_line = re.search(r'<div class="foot"><span>(.*?)</span>', last).group(1)
    extra = [build(kit_dir, brand_line, n + i) for i, build in enumerate(builders)]
    new_last = last.replace(f"<span>{n}</span></div></section>", f"<span>{n + len(extra)}</span></div></section>")
    assert new_last != last
    doc = doc.replace(last, "\n".join(extra) + "\n" + new_last)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(doc)
    head = doc[:doc.index("<body")]
    solo = "<style>body{margin:0;background:#fff}.slide{margin:0;box-shadow:none;min-height:800px}</style>"
    for num, sec in enumerate(extra + [new_last], n):
        tmp = os.path.join(slides_dir, f"_tmp-{num}.html")
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(f"{head}{solo}<body>{sec}</body></html>")
        try:
            _shot(tmp, os.path.join(slides_dir, f"slide-{num:02d}.png"), 1280, 800)
            print("wrote", f"slide-{num:02d}.png")
        finally:
            os.unlink(tmp)


if __name__ == "__main__":
    d = os.path.join(HERE, "kit", "04-apresentacao")
    out = os.path.join(d, "apresentacao.html")
    sys.argv = ["presentation_board.py", os.path.join(d, "spec.json"), "-o", out, "--png-dir", os.path.join(d, "slides")]
    pb.main()
    patch_file(out)
    add_slides(out, os.path.join(HERE, "kit"), os.path.join(d, "slides"),
               [versions_slide, monogram_slide, variations_slide, palette_slide, tags_slide, bags_slide, boxes_slide])
