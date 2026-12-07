#!/usr/bin/env python3
"""Página única da paleta da ellas — referência para futuros designs.

Gera, a partir de cores.py:
  kit/paleta.svg, kit/paleta.png, kit/paleta.pdf   a prancha (uma página)
  kit/paleta.html                                  a mesma página para abrir no navegador, com os códigos
                                                   em texto e as variáveis CSS prontas para copiar
Uso: python3 paleta.py
"""
import os
import subprocess
import sys

import cores
import embalagens as emb  # desenha o logo a partir dos mestres e imprime o PDF

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(HERE, "kit")
FONTE = "-apple-system, 'Helvetica Neue', Arial, sans-serif"
W, H, M, GAP = 1280, 800, 40, 16
INK, MUTED, LINHA = "#2A1216", "#7A6A6C", "#E6DFDB"


def t(x, y, txt, size, fill, weight=400, spacing=0):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return f'<text x="{x:.1f}" y="{y}" font-family="{FONTE}" font-size="{size}" font-weight="{weight}" fill="{fill}"{ls}>{txt}</text>'


def prancha():
    hx = cores.HEX
    sw = (W - 2 * M - 5 * GAP) / 6
    b = [f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>',
         t(M, 62, "PALETA ELLAS", 13, MUTED, 500, 2), t(M, 100, "Cores tiradas do post de referência", 30, INK, 650)]
    for i, (nome, h, origem, uso) in enumerate(cores.PALETA):
        x, y = M + i * (sw + GAP), 132
        borda = f' stroke="{LINHA}" stroke-width="1"' if nome == "Off White" else ""
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{sw:.1f}" height="170" rx="12" fill="{h}"{borda}/>')
        r, g, bl = cores.rgb(h)
        c, m, yy, k = cores.cmyk(h)
        b += [t(x, y + 200, nome, 18, INK, 650), t(x, y + 224, f"HEX {h}", 14, INK),
              t(x, y + 244, f"RGB {r} · {g} · {bl}", 14, INK), t(x, y + 264, f"CMYK {c} · {m} · {yy} · {k}", 14, INK),
              t(x, y + 288, uso, 12.5, MUTED), t(x, y + 306, origem, 12.5, MUTED)]
    b.append(t(M, 492, "COMBINAÇÕES DO LOGO", 13, MUTED, 500, 2))
    tw = (W - 2 * M - 3 * GAP) / 4
    for i, (frente, fundo, obs) in enumerate(cores.COMBINACOES):
        x, y = M + i * (tw + GAP), 510
        borda = f' stroke="{LINHA}" stroke-width="1"' if fundo == "Off White" else ""
        b.append(f'<rect x="{x:.1f}" y="{y}" width="{tw:.1f}" height="170" rx="12" fill="{hx[fundo]}"{borda}/>')
        b.append(emb.logo("nome", hx[frente], x + tw / 2, y + 85, tw * 0.56))
        b.append(t(x, y + 196, f"{frente} sobre {fundo}", 14, INK, 600))
        razao = f"{cores.contraste(hx[frente], hx[fundo]):.1f}".replace(".", ",")
        b.append(t(x, y + 216, f"{obs} · contraste {razao} : 1", 12.5, MUTED))
    b.append(t(M, 776, "A marca se organiza em torno de Rosé Seda sobre Vinho Profundo. CMYK aproximado, sem perfil de cor: peça prova à gráfica.", 12.5, MUTED))
    return "".join(b)


def html(body):
    css = "\n".join(f"  --{nome.lower().replace(' ', '-').replace('é', 'e')}: {hx};" for nome, hx, _, _ in cores.PALETA)
    linhas = "".join(
        f'<tr><td><span class="am" style="background:{hx}"></span>{nome}</td><td><code>{hx}</code></td>'
        f'<td>{" · ".join(map(str, cores.rgb(hx)))}</td><td>{" · ".join(map(str, cores.cmyk(hx)))}</td><td>{uso}</td></tr>'
        for nome, hx, _, uso in cores.PALETA)
    return f"""<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>ellas — paleta de cores</title>
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="theme-color" content="{cores.VINHO_PROFUNDO}">
<style>
:root{{
{css}
}}
body{{margin:0;background:var(--off-white);color:{INK};font:15px/1.5 {FONTE}}}
main{{max-width:1280px;margin:0 auto;padding:24px}}
.prancha{{background:#fff;border-radius:14px;overflow:hidden;box-shadow:0 6px 24px rgba(58,10,20,.10)}}
.prancha svg{{display:block;width:100%;height:auto}}
h2{{font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:{MUTED};font-weight:500;margin:34px 0 10px}}
.tabela{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;background:#fff;border-radius:12px;overflow:hidden;min-width:640px}}
th,td{{text-align:left;padding:10px 14px;border-bottom:1px solid {LINHA};white-space:nowrap}}
th{{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:{MUTED};font-weight:500}}
.am{{display:inline-block;width:18px;height:18px;border-radius:5px;vertical-align:-4px;margin-right:10px;border:1px solid {LINHA}}}
pre{{background:var(--vinho-profundo);color:var(--rose-seda);padding:18px 20px;border-radius:12px;overflow-x:auto;font-size:14px;line-height:1.6;margin:0}}
code{{font-family:ui-monospace,SFMono-Regular,Menlo,monospace}}
</style></head><body><main>
<div class="prancha"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Paleta de cores da ellas">{body}</svg></div>
<h2>Códigos em texto</h2>
<div class="tabela"><table><tr><th>Cor</th><th>HEX</th><th>RGB</th><th>CMYK aproximado</th><th>Uso</th></tr>{linhas}</table></div>
<h2>Variáveis CSS</h2>
<pre><code>:root {{
{css}
}}</code></pre>
</main></body></html>
"""


def main():
    body = prancha()
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
           f'<title>ellas — paleta de cores</title>{body}</svg>\n')
    svg = os.path.join(KIT, "paleta.svg")
    with open(svg, "w", encoding="utf-8") as fh:
        fh.write(doc)
    render = os.path.join(HERE, "..", ".claude", "skills", "logo-design", "scripts", "render_png.py")
    subprocess.run([sys.executable, render, svg, "-o", os.path.join(KIT, "paleta.png"), "--width", str(2 * W), "--height", str(2 * H)],
                   check=True, stdout=subprocess.DEVNULL)
    ok = emb.pdf(doc, round(W * 25.4 / 96, 2), round(H * 25.4 / 96, 2), os.path.join(KIT, "paleta.pdf"))
    with open(os.path.join(KIT, "paleta.html"), "w", encoding="utf-8") as fh:
        fh.write(html(body))
    print("paleta: svg, png, html" + (", pdf" if ok else "  (PDF não gerado)"))


if __name__ == "__main__":
    main()
