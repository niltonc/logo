#!/usr/bin/env python3
"""ellas — soie & soi · gerador dos conceitos de logo (SVG, sem dependências).

Todas as letras são construídas por geometria própria (nenhuma fonte é usada).
Uso: python3 build.py   -> escreve os arquivos em ./concepts/
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "concepts")
INK = "#111111"


def r(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class G:
    """Path builder: desenha em coordenadas 'de tipo' (y para cima, linha de base em 0,
    altura-x = 100) e converte para o espaço do SVG."""

    def __init__(self, ox, oy, k):
        self.ox, self.oy, self.k = ox, oy, k
        self.d = []

    def xy(self, x, y):
        return self.ox + self.k * x, self.oy - self.k * y

    def pt(self, x, y):
        px, py = self.xy(x, y)
        return f"{r(px)} {r(py)}"

    def M(self, x, y):
        self.d.append("M" + self.pt(x, y)); return self

    def L(self, x, y):
        self.d.append("L" + self.pt(x, y)); return self

    def C(self, a, b, c, d, e, f):
        self.d.append("C" + self.pt(a, b) + " " + self.pt(c, d) + " " + self.pt(e, f)); return self

    def A(self, rad, large, ccw, x, y):
        self.d.append(f"A{r(rad * self.k)} {r(rad * self.k)} 0 {large} {0 if ccw else 1} " + self.pt(x, y))
        return self

    def Z(self):
        self.d.append("Z"); return self

    def out(self):
        return " ".join(self.d)


# ───────────────────────── letras monolineares (esqueletos) ─────────────────────────
def m_e(g, x, term=-38):
    a = math.radians(term)
    g.M(x, 50).L(x + 100, 50).A(50, 1, True, x + 50 + 50 * math.cos(a), 50 + 50 * math.sin(a))
    return 100


def m_l(g, x, asc=170):
    g.M(x, 0).L(x, asc)
    return 0


def m_a(g, x):
    g.M(x + 100, 50).A(50, 1, True, x, 50).A(50, 1, True, x + 100, 50)
    g.M(x + 100, 100).L(x + 100, 0)
    return 100


def m_o(g, x):
    g.M(x + 100, 50).A(50, 1, True, x, 50).A(50, 1, True, x + 100, 50)
    return 100


S_PTS = [(60, 80), (54, 93, 44, 100, 32, 100), (16, 100, 5, 90, 5, 75), (5, 60, 18, 54, 32, 50),
         (46, 46, 59, 40, 59, 25), (59, 10, 47, 0, 31, 0), (19, 0, 8, 7, 3, 20)]


def m_s(g, x):
    g.M(x + S_PTS[0][0], S_PTS[0][1])
    for c in S_PTS[1:]:
        g.C(x + c[0], c[1], x + c[2], c[3], x + c[4], c[5])
    return 62


def m_i(g, x):
    g.M(x, 0).L(x, 100)
    return 0


def m_amp(g, x):
    g.M(x + 82, 0).L(x + 31, 60)
    g.C(x + 24, 68, x + 20, 76, x + 20, 83).C(x + 20, 93, 28 + x, 100, x + 39, 100)
    g.C(x + 50, 100, x + 58, 93, x + 58, 83).C(x + 58, 71, x + 47, 63, x + 34, 55)
    g.C(x + 18, 45, x + 5, 38, x + 5, 24).C(x + 5, 10, x + 17, 0, x + 33, 0)
    g.C(x + 54, 0, x + 72, 18, x + 82, 48)
    return 82


def loops(g, x1, asc=186, gap=62, lw=30, tail_in=40, tail_out=40):
    """Dois 'l' cursivos num único traço contínuo (a fita / o fio de seda).
    x1 = posição da haste do primeiro l. Devolve (x_inicio, x_fim)."""
    x0 = x1 - tail_in
    g.M(x0, 0)
    x = x1
    for n in range(2):
        start = x0 if n == 0 else x - gap + 24
        # subida até o extremo direito do laço
        g.C(start + 26, 0, x + lw, 66, x + lw, asc - 46)
        # topo do laço
        g.C(x + lw, asc - 16, x + lw * 0.62, asc, x + lw * 0.38, asc)
        g.C(x + lw * 0.12, asc, x, asc - 12, x, asc - 30)
        # haste
        g.L(x, 34)
        g.C(x, 12, x + 10, 0, x + 24, 0)
        x += gap
    xe = x - gap + 24 + tail_out
    g.L(xe, 0)
    return x0, xe


# ───────────────────────── traço de espessura variável (alto contraste) ─────────────────────────
def catmull(pts):
    """Curva suave (Catmull-Rom → Bézier cúbica) por uma lista de pontos SVG."""
    out = []
    n = len(pts)
    for i in range(n - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, n - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        out.append(f"C{r(c1[0])} {r(c1[1])} {r(c2[0])} {r(c2[1])} {r(p2[0])} {r(p2[1])}")
    return " ".join(out)


def arc_samples(cx, cy, rad, a0, a1, step=12):
    n = max(2, int(abs(a1 - a0) / step) + 1)
    res = []
    sgn = 1 if a1 > a0 else -1
    for i in range(n):
        u = i / (n - 1)
        a = math.radians(a0 + (a1 - a0) * u)
        res.append((cx + rad * math.cos(a), cy + rad * math.sin(a), -math.sin(a) * sgn, math.cos(a) * sgn, u))
    return res


def bez_samples(segs, per=7):
    """segs: [(x0,y0), (c1x,c1y,c2x,c2y,x,y), ...]"""
    res = []
    p0 = segs[0]
    total = len(segs) - 1
    for si, c in enumerate(segs[1:]):
        p1, p2, p3 = (c[0], c[1]), (c[2], c[3]), (c[4], c[5])
        for j in range(per + (1 if si == total - 1 else 0)):
            t = j / per
            mt = 1 - t
            x = mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0]
            y = mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]
            dx = 3 * mt * mt * (p1[0] - p0[0]) + 6 * mt * t * (p2[0] - p1[0]) + 3 * t * t * (p3[0] - p2[0])
            dy = 3 * mt * mt * (p1[1] - p0[1]) + 6 * mt * t * (p2[1] - p1[1]) + 3 * t * t * (p3[1] - p2[1])
            ln = math.hypot(dx, dy) or 1
            res.append((x, y, dx / ln, dy / ln, (si + t) / total))
        p0 = p3
    return res


def ribbon(g, samples, wfun, inner=0.5):
    """Contorno preenchido de um traço com espessura variável. inner = fração da espessura
    que vai para o lado esquerdo do sentido do traço."""
    left, right = [], []
    for (x, y, tx, ty, u) in samples:
        nx, ny = -ty, tx
        w = wfun(u, nx, ny)
        left.append(g.xy(x + nx * w * inner, y + ny * w * inner))
        right.append(g.xy(x - nx * w * (1 - inner), y - ny * w * (1 - inner)))
    right.reverse()
    d = f"M{r(left[0][0])} {r(left[0][1])} " + catmull(left)
    d += f" L{r(right[0][0])} {r(right[0][1])} " + catmull(right) + " Z"
    return d


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def c_e(g, x, T, t, rot=False):
    """'e' de alto contraste (eixo vertical). rot=True gira 180° → vira o 'a'."""
    paths = []
    cx, cy = x + 50, 50

    def tr(px, py):
        return (2 * cx - px, 2 * cy - py) if rot else (px, py)

    # barra (fio)
    gb = G(g.ox, g.oy, g.k)
    h = t * 0.5
    corners = [(x + 3, 50), (x + 92, 50), (x + 92, 50 + t), (x + 3, 50 + t)]
    c0 = tr(*corners[0]); gb.M(*c0)
    for c in corners[1:]:
        gb.L(*tr(*c))
    gb.Z(); paths.append(gb.out())

    # arco: começa rente à base da barra e vai até 322° (anti-horário)
    A0 = 0.0
    sm = arc_samples(cx, cy, 50, A0, 322, step=11.5)
    if rot:
        sm = [(2 * cx - px, 2 * cy - py, -tx, -ty, u) for (px, py, tx, ty, u) in sm]

    def w(u, nx, ny):
        ang = A0 + u * (322 - A0)
        k = abs(nx) ** 1.7
        if ang < 90:
            k *= 0.86
        if ang > 250:                      # terminal inferior: afina até virar fio
            k *= 1 - smooth(250, 300, ang)
        return t + (T - t) * k

    paths.append(ribbon(g, sm, w, inner=0.62))
    return paths, 100


def c_a(g, x, T, t):
    """'a' de dois andares, alto contraste: haste + arco superior num traço, bojo noutro."""
    sx = 72                                   # eixo da haste
    top = [(x + sx, 0), (x + sx, 20, x + sx, 40, x + sx, 60),
           (x + sx, 86, x + 58, 100, x + 40, 100), (x + 26, 100, x + 15, 93, x + 9, 80)]
    sm = bez_samples(top, per=10)

    def w1(u, nx, ny):
        k = abs(nx) ** 1.7
        k *= 1 - smooth(0.52, 0.74, u)
        return t * 1.05 + (T - t) * k

    bowl = [(x + sx + 2, 50), (x + 62, 56, x + 50, 59, x + 37, 59), (x + 17, 59, x + 4, 47, x + 4, 29),
            (x + 4, 11, x + 16, 0, x + 34, 0), (x + 50, 0, x + 64, 8, x + sx + 2, 22)]
    sb = bez_samples(bowl, per=8)

    def w2(u, nx, ny):
        return t + (T * 0.9 - t) * abs(nx) ** 1.8 * smooth(0.12, 0.4, u) * (1 - smooth(0.6, 0.88, u))

    return [ribbon(g, sm, w1, inner=0.5), ribbon(g, sb, w2, inner=0.5)], sx + T / 2


def c_s(g, x, T, t):
    segs = [(x + S_PTS[0][0], S_PTS[0][1])] + [(x + c[0], c[1], x + c[2], c[3], x + c[4], c[5]) for c in S_PTS[1:]]
    sm = bez_samples(segs, per=5)

    def w(u, nx, ny):
        k = math.exp(-((u - 0.5) / 0.165) ** 2)
        return t * 1.05 + (T * 0.97 - t) * k

    return [ribbon(g, sm, w, inner=0.5)], 62


def c_l(g, x, T, asc):
    gl = G(g.ox, g.oy, g.k)
    gl.M(x, 0).L(x + T, 0).L(x + T, asc).L(x, asc).Z()
    return [gl.out()], T


# ───────────────────────── montagem dos arquivos ─────────────────────────
def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {r(w)} {r(h)}" width="{r(w)}" height="{r(h)}" '
            f'role="img" aria-labelledby="title">\n  <title id="title">{title.replace("&", "&amp;")}</title>\n{body}\n</svg>\n')


def stroke(d, w, cap="round", gid=None):
    return (f'  <path{" id=" + chr(34) + gid + chr(34) if gid else ""} fill="none" stroke="{INK}" stroke-width="{r(w)}" '
            f'stroke-linecap="{cap}" stroke-linejoin="round" d="{d}"/>')


def fill(d, gid=None):
    return f'  <path{" id=" + chr(34) + gid + chr(34) if gid else ""} fill="{INK}" d="{d}"/>'


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
        fh.write(content)
    print("wrote", name)


def tagline(cx, base, k, sw, track=58):
    """'soie & soi' monolinear, centrado em cx. Devolve lista de elementos SVG."""
    seq = [("s", 62), ("o", 100), ("i", 0), ("e", 100), (" ", 34), ("&", 82), (" ", 34), ("s", 62), ("o", 100), ("i", 0)]
    total = sum(wd for _, wd in seq) + track * (len(seq) - 1)
    x = 0
    g = G(cx - total * k / 2, base, k)
    dots = []
    for ch, wd in seq:
        if ch == "s": m_s(g, x)
        elif ch == "o": m_o(g, x)
        elif ch == "e": m_e(g, x)
        elif ch == "&": m_amp(g, x)
        elif ch == "i":
            m_i(g, x)
            dx, dy = g.xy(x, 138)
            dots.append(f'  <circle cx="{r(dx)}" cy="{r(dy)}" r="{r(sw * 0.72)}" fill="{INK}"/>')
        x += wd + track
    return [stroke(g.out(), sw, cap="round", gid="tagline")] + dots, total * k


# ── Conceito A · Laço: o duplo l é uma fita contínua ──
def concept_a():
    # símbolo
    k = 1.0
    g = G(0, 0, k)
    x0, xe = loops(g, 0, asc=186, gap=66, lw=36, tail_in=42, tail_out=14)
    wd = xe - x0
    k = 176 / 186
    g = G(128 - (x0 + xe + 8) / 2 * k, 218, k)
    loops(g, 0, asc=186, gap=66, lw=36, tail_in=42, tail_out=14)
    write("a-symbol.svg", svg(256, 256, "ellas — símbolo Laço", stroke(g.out(), 15, gid="symbol")))

    # assinatura
    k = 0.86
    sw = 6.4
    pad = 40
    g = G(pad, 172, k)
    x = 0
    x += m_e(g, x)
    x1 = x + 62
    _, xe = loops(g, x1, asc=188, gap=60, lw=30, tail_in=44, tail_out=6)
    xe += 14
    x = xe + 20
    x += m_a(g, x)
    x += 34
    x += m_s(g, x)
    W = math.ceil(pad * 2 + x * k)
    tag, _ = tagline(W / 2, 232, 0.17, 2.3)
    write("a-lockup.svg", svg(W, 256, "ellas — soie & soi · Laço", "\n".join([stroke(g.out(), sw, gid="wordmark")] + tag)))


# ── Conceito B · Onda: o e com barra de seda/mar ──
def wave_e(g, x, amp=6.5, term=-40):
    """'e' cuja barra é uma onda; tudo num só traço (a barra sobe e vira o anel)."""
    a = math.radians(term)
    q = 25
    g.M(x, 50)
    g.C(x + q * 0.75, 50 + amp * 1.9, x + q * 1.25, 50 + amp * 1.9, x + 50, 50)
    g.C(x + 100 - q * 1.25, 50 - amp * 1.9, x + 100 - q * 0.6, 50 - amp * 1.9, x + 100, 50)
    g.A(50, 1, True, x + 50 + 50 * math.cos(a), 50 + 50 * math.sin(a))
    return 100


def concept_b():
    k = 1.76
    g = G(128 - 50 * k, 128 + 50 * k, k)
    wave_e(g, 0)
    write("b-symbol.svg", svg(256, 256, "ellas — símbolo Onda", stroke(g.out(), 21, gid="symbol")))

    k = 0.92
    sw = 8.6
    pad = 44
    g = G(pad, 166, k)
    x = 0
    x += wave_e(g, x); x += 40
    x += m_l(g, x, 164); x += 42
    x += m_l(g, x, 164); x += 40
    x += m_a(g, x); x += 42
    x += m_s(g, x)
    W = math.ceil(pad * 2 + x * k)
    tag, tw = tagline(W / 2, 228, 0.17, 2.4, track=66)
    write("b-lockup.svg", svg(W, 256, "ellas — soie & soi · Onda", "\n".join([stroke(g.out(), sw, gid="wordmark")] + tag)))


# ── Conceito C · Reflexo: alto contraste; dois l — um pleno, um fio ──
def concept_c():
    T, t = 21, 4.2
    k = 1.8
    g = G(128 - 49.6 * k, 128 + 50 * k, k)
    ps, _ = c_e(g, 0, T, t)
    write("c-symbol.svg", svg(256, 256, "ellas — símbolo Reflexo", "\n".join(fill(p) for p in ps)))

    k = 0.9
    pad = 44
    g = G(pad, 170, k)
    parts = []
    x = 0
    ps, wd = c_e(g, x, T, t); parts += ps; x += wd + 36
    ps, wd = c_l(g, x, T * 0.95, 172); parts += ps; x += wd + 27
    ps, wd = c_l(g, x, t * 1.45, 172); parts += ps; x += wd + 34
    ps, wd = c_a(g, x, T, t); parts += ps; x += wd + 26
    ps, wd = c_s(g, x, T, t); parts += ps; x += wd
    W = math.ceil(pad * 2 + x * k)
    tag, _ = tagline(W / 2, 230, 0.17, 2.2, track=70)
    write("c-lockup.svg", svg(W, 256, "ellas — soie & soi · Reflexo", "\n".join([fill(p) for p in parts] + tag)))


if __name__ == "__main__":
    concept_a()
    concept_b()
    concept_c()
