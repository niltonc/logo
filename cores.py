#!/usr/bin/env python3
"""Paleta da ellas — fonte única das cores para todos os scripts do kit.

A marca se organiza em torno de um par: logo em Rosé Seda sobre fundo Vinho Profundo.
Três cores vêm dos códigos escritos no post de referência; as outras três foram medidas nos
pixels da imagem (brilho do cetim, rosado das linhas, rosado do logo sobre o vinho).
"""

VINHO_PROFUNDO = "#3A0A14"
VINHO_ELEGANTE = "#6B0F22"
RUBI_CETIM = "#8F212E"
BLUSH = "#E6BBBB"
ROSE_SEDA = "#EFDAD4"
OFF_WHITE = "#F8F6F4"
PRETO, BRANCO = "#000000", "#FFFFFF"

# nome, HEX, origem, uso
PALETA = [
    ("Vinho Profundo", VINHO_PROFUNDO, "código do post", "Fundo da marca"),
    ("Vinho Elegante", VINHO_ELEGANTE, "código do post", "Fundo de apoio, detalhes"),
    ("Rubi Cetim", RUBI_CETIM, "medida no brilho do cetim", "Destaques pontuais"),
    ("Blush", BLUSH, "medida nas linhas e estrelas", "Fios, ícones, texto de apoio"),
    ("Rosé Seda", ROSE_SEDA, "medida no logo sobre o vinho", "Logo e texto sobre o vinho"),
    ("Off White", OFF_WHITE, "código do post", "Fundo claro"),
]
HEX = {nome: hx for nome, hx, _, _ in PALETA}

# (cor do logo, fundo, observação) — a primeira é a combinação principal da marca
COMBINACOES = [
    ("Rosé Seda", "Vinho Profundo", "principal"),
    ("Rosé Seda", "Vinho Elegante", "apoio"),
    ("Vinho Profundo", "Rosé Seda", "invertida"),
    ("Vinho Profundo", "Off White", "fundo claro"),
]


def rgb(hx):
    return tuple(int(hx[i:i + 2], 16) for i in (1, 3, 5))


def cmyk(hx):
    """Conversão simples, sem perfil de cor: só referência."""
    r, g, b = (v / 255 for v in rgb(hx))
    k = 1 - max(r, g, b)
    if k >= 1:
        return 0, 0, 0, 100
    return tuple(round(100 * v) for v in ((1 - r - k) / (1 - k), (1 - g - k) / (1 - k), (1 - b - k) / (1 - k), k))


def contraste(a, b):
    """Razão de contraste WCAG entre duas cores HEX."""
    def lum(hx):
        f = lambda v: v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
        r, g, bl = (f(v / 255) for v in rgb(hx))
        return 0.2126 * r + 0.7152 * g + 0.0722 * bl
    hi, lo = sorted([lum(a), lum(b)], reverse=True)
    return (hi + 0.05) / (lo + 0.05)


if __name__ == "__main__":
    for nome, hx, _, uso in PALETA:
        print(f"{nome:15s} {hx}  RGB {rgb(hx)}  CMYK {cmyk(hx)}  {uso}")
    for a, b, obs in COMBINACOES:
        print(f"{a} sobre {b}: {contraste(HEX[a], HEX[b]):.1f}  ({obs})")
    for a, b in [("Blush", "Vinho Profundo"), ("Blush", "Vinho Elegante"), ("Rosé Seda", "Rubi Cetim"), ("Rubi Cetim", "Off White"),
                 ("Vinho Elegante", "Off White"), ("Vinho Elegante", "Rosé Seda"), ("Off White", "Vinho Profundo")]:
        print(f"{a} sobre {b}: {contraste(HEX[a], HEX[b]):.1f}")
    print("branco sobre Vinho Profundo:", round(contraste(BRANCO, VINHO_PROFUNDO), 1), "| branco sobre Vinho Elegante:", round(contraste(BRANCO, VINHO_ELEGANTE), 1))
