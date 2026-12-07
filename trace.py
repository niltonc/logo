#!/usr/bin/env python3
"""Vetoriza o logo atual (PNG) em curvas de Bézier — Python puro, sem dependências.

PNG → mapa de tinta → contornos (marching squares, sub-pixel) → cantos → ajuste de cúbicas (Schneider).
Uso: python3 trace.py atual/logo-atual.png atual/contornos.json [erro_px]
"""
import json
import math
import struct
import sys
import zlib

sys.setrecursionlimit(10000)


def read_png(path):
    data = open(path, "rb").read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "não é PNG"
    pos, idat, plte, trns = 8, b"", b"", b""
    while pos < len(data):
        ln, typ = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
        if typ == b"IHDR":
            w, h, bd, ct, _, _, il = struct.unpack(">IIBBBBB", chunk)
        elif typ == b"IDAT":
            idat += chunk
        elif typ == b"PLTE":
            plte = chunk
        elif typ == b"tRNS":
            trns = chunk
        elif typ == b"IEND":
            break
    assert bd == 8 and il == 0 and ct in (0, 2, 3, 4, 6), "formato PNG não suportado"
    bpp = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(idat)
    stride = w * bpp
    rows, prev, i = [], bytearray(stride), 0
    for _y in range(h):
        f = raw[i]; i += 1
        line = bytearray(raw[i:i + stride]); i += stride
        if f == 1:
            for x in range(bpp, stride):
                line[x] = (line[x] + line[x - bpp]) & 255
        elif f == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif f == 3:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif f == 4:
            for x in range(stride):
                a = line[x - bpp] if x >= bpp else 0
                b = prev[x]
                c = prev[x - bpp] if x >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        rows.append(line)
        prev = line
    # normaliza para RGB composto sobre branco (paleta e transparência incluídas)
    if ct == 3:
        pal = []
        for i in range(len(plte) // 3):
            a = trns[i] if i < len(trns) else 255
            pal.append(bytes(255 - (255 - c) * a // 255 for c in plte[3 * i:3 * i + 3]))
        rows = [bytearray(b"".join(pal[i] for i in line)) for line in rows]
        bpp = 3
    elif ct in (4, 6):
        out = []
        for line in rows:
            o = bytearray()
            for x in range(0, len(line), bpp):
                a = line[x + bpp - 1]
                px = line[x:x + bpp - 1] if ct == 6 else bytes([line[x]]) * 3
                o += bytes(255 - (255 - c) * a // 255 for c in px)
            out.append(o)
        rows, bpp = out, 3
    return w, h, bpp, rows


def ink_map(w, h, bpp, rows):
    """Tinta 0..1 a partir do canal verde (rosa sobre branco), com borda de 1 px vazia."""
    gi = 1 if bpp >= 3 else 0
    gmin = min(min(r[gi::bpp]) for r in rows)
    span = max(1, 255 - gmin)
    v = [[0.0] * (w + 2)]
    for r in rows:
        v.append([0.0] + [min(1.0, (255 - g) / span) for g in r[gi::bpp]] + [0.0])
    v.append([0.0] * (w + 2))
    return v, gmin


SEG = {1: [("L", "B")], 2: [("B", "R")], 3: [("L", "R")], 4: [("T", "R")], 5: [("T", "L"), ("B", "R")],
       6: [("T", "B")], 7: [("T", "L")], 8: [("T", "L")], 9: [("T", "B")], 10: [("T", "R"), ("L", "B")],
       11: [("T", "R")], 12: [("L", "R")], 13: [("B", "R")], 14: [("L", "B")]}


def contours(v, th=0.5):
    H, W = len(v), len(v[0])
    adj = {}
    pts = {}

    def edge(kind, x, y):
        key = (kind, x, y)
        if key not in pts:
            if kind == "h":
                a, b = v[y][x], v[y][x + 1]
                t = (th - a) / (b - a)
                pts[key] = (x + t - 1, y - 1)          # -1: desfaz a borda
            else:
                a, b = v[y][x], v[y + 1][x]
                t = (th - a) / (b - a)
                pts[key] = (x - 1, y + t - 1)
        return key

    for y in range(H - 1):
        r0, r1 = v[y], v[y + 1]
        for x in range(W - 1):
            idx = (8 if r0[x] >= th else 0) | (4 if r0[x + 1] >= th else 0) | (2 if r1[x + 1] >= th else 0) | (1 if r1[x] >= th else 0)
            if idx == 0 or idx == 15:
                continue
            for a, b in SEG[idx]:
                ks = []
                for s in (a, b):
                    if s == "T": ks.append(edge("h", x, y))
                    elif s == "B": ks.append(edge("h", x, y + 1))
                    elif s == "L": ks.append(edge("v", x, y))
                    else: ks.append(edge("v", x + 1, y))
                adj.setdefault(ks[0], []).append(ks[1])
                adj.setdefault(ks[1], []).append(ks[0])
    loops, seen = [], set()
    for start in adj:
        if start in seen:
            continue
        loop, prev, cur = [], None, start
        while True:
            seen.add(cur)
            loop.append(pts[cur])
            nxt = [n for n in adj[cur] if n != prev]
            if not nxt:
                break
            n = nxt[0]
            if n == start:
                break
            if n in seen:
                break
            prev, cur = cur, n
        if len(loop) >= 8:
            loops.append(loop)
    return loops


# ───────────── ajuste de curvas (Schneider, "Graphics Gems") ─────────────
def sub(a, b): return (a[0] - b[0], a[1] - b[1])
def add(a, b): return (a[0] + b[0], a[1] + b[1])
def mul(a, s): return (a[0] * s, a[1] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1]
def norm(a):
    ln = math.hypot(a[0], a[1]) or 1.0
    return (a[0] / ln, a[1] / ln)


def bez(b, t):
    mt = 1 - t
    return (mt ** 3 * b[0][0] + 3 * mt * mt * t * b[1][0] + 3 * mt * t * t * b[2][0] + t ** 3 * b[3][0],
            mt ** 3 * b[0][1] + 3 * mt * mt * t * b[1][1] + 3 * mt * t * t * b[2][1] + t ** 3 * b[3][1])


def chord(pts):
    u = [0.0]
    for i in range(1, len(pts)):
        u.append(u[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    tot = u[-1] or 1.0
    return [x / tot for x in u]


def gen(pts, u, t1, t2):
    p0, p3 = pts[0], pts[-1]
    c00 = c01 = c11 = x0 = x1 = 0.0
    for i, t in enumerate(u):
        mt = 1 - t
        b0, b1, b2, b3 = mt ** 3, 3 * mt * mt * t, 3 * mt * t * t, t ** 3
        a1, a2 = mul(t1, b1), mul(t2, b2)
        c00 += dot(a1, a1); c01 += dot(a1, a2); c11 += dot(a2, a2)
        tmp = sub(pts[i], add(mul(p0, b0 + b1), mul(p3, b2 + b3)))
        x0 += dot(a1, tmp); x1 += dot(a2, tmp)
    det = c00 * c11 - c01 * c01
    seg = math.hypot(p3[0] - p0[0], p3[1] - p0[1])
    if abs(det) > 1e-12:
        al = (x0 * c11 - x1 * c01) / det
        ar = (c00 * x1 - c01 * x0) / det
    else:
        al = ar = 0
    if al < seg * 1e-3 or ar < seg * 1e-3 or al > seg * 3 or ar > seg * 3:
        al = ar = seg / 3
    return [p0, add(p0, mul(t1, al)), add(p3, mul(t2, ar)), p3]


def max_err(pts, b, u):
    worst, split = 0.0, len(pts) // 2
    for i in range(1, len(pts) - 1):
        p = bez(b, u[i])
        d = (p[0] - pts[i][0]) ** 2 + (p[1] - pts[i][1]) ** 2
        if d > worst:
            worst, split = d, i
    return worst, split


def reparam(pts, b, u):
    out = []
    d1 = [mul(sub(b[i + 1], b[i]), 3) for i in range(3)]
    d2 = [mul(sub(d1[i + 1], d1[i]), 2) for i in range(2)]
    for p, t in zip(pts, u):
        q = bez(b, t)
        mt = 1 - t
        q1 = (mt * mt * d1[0][0] + 2 * mt * t * d1[1][0] + t * t * d1[2][0], mt * mt * d1[0][1] + 2 * mt * t * d1[1][1] + t * t * d1[2][1])
        q2 = (mt * d2[0][0] + t * d2[1][0], mt * d2[0][1] + t * d2[1][1])
        num = (q[0] - p[0]) * q1[0] + (q[1] - p[1]) * q1[1]
        den = q1[0] ** 2 + q1[1] ** 2 + (q[0] - p[0]) * q2[0] + (q[1] - p[1]) * q2[1]
        out.append(min(1.0, max(0.0, t - num / den)) if abs(den) > 1e-12 else t)
    return out


def fit(pts, t1, t2, err):
    if len(pts) == 2:
        d = math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]) / 3
        return [[pts[0], add(pts[0], mul(t1, d)), add(pts[1], mul(t2, d)), pts[1]]]
    u = chord(pts)
    b = gen(pts, u, t1, t2)
    e, split = max_err(pts, b, u)
    if e < err * err:
        return [b]
    if e < (err * 4) ** 2:
        for _ in range(6):
            u = reparam(pts, b, u)
            b = gen(pts, u, t1, t2)
            e, split = max_err(pts, b, u)
            if e < err * err:
                return [b]
    split = max(1, min(len(pts) - 2, split))
    w = max(1, min(4, split, len(pts) - 1 - split))
    tc = norm(sub(pts[split - w], pts[split + w]))
    return fit(pts[:split + 1], t1, tc, err) + fit(pts[split:], mul(tc, -1), t2, err)


def resample(loop, step=1.5):
    """Reamostra o laço fechado em passo uniforme (remove o serrilhado da grade)."""
    n = len(loop)
    out, acc = [], 0.0
    for i in range(n):
        a, b = loop[i], loop[(i + 1) % n]
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        while acc <= d:
            t = acc / d if d else 0
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            acc += step
        acc -= d
    return out


def smooth(loop, passes=2):
    n = len(loop)
    for _ in range(passes):
        loop = [((loop[i - 1][0] + 2 * loop[i][0] + loop[(i + 1) % n][0]) / 4,
                 (loop[i - 1][1] + 2 * loop[i][1] + loop[(i + 1) % n][1]) / 4) for i in range(n)]
    return loop


def corners(loop, k=6, ang=46):
    n = len(loop)
    turn = []
    for i in range(n):
        a = norm(sub(loop[i], loop[(i - k) % n]))
        b = norm(sub(loop[(i + k) % n], loop[i]))
        turn.append(math.degrees(math.acos(max(-1.0, min(1.0, dot(a, b))))))
    res = []
    for i in range(n):
        if turn[i] >= ang and all(turn[i] >= turn[(i + j) % n] for j in range(-k, k + 1)):
            if not res or (i - res[-1]) > k:
                res.append(i)
    return res


def fit_loop(raw, err):
    loop = smooth(resample(raw), 2)
    n = len(loop)
    if n < 12:
        return None
    cs = corners(loop)
    is_corner = set(cs)
    brk = list(cs)
    if len(brk) < 2:                      # contorno liso: quebra nos extremos
        ext = {min(range(n), key=lambda i: loop[i][0]), max(range(n), key=lambda i: loop[i][0]),
               min(range(n), key=lambda i: loop[i][1]), max(range(n), key=lambda i: loop[i][1])}
        brk = sorted(set(brk) | ext)
    segs = []
    m = len(brk)
    for j in range(m):
        a, b = brk[j], brk[(j + 1) % m]
        idx = list(range(a, b + 1)) if b > a else list(range(a, n)) + list(range(0, b + 1))
        pts = [loop[i] for i in idx]
        if len(pts) < 2:
            continue
        kk = min(3, len(pts) - 1)
        t1 = norm(sub(pts[kk], pts[0])) if a in is_corner else norm(sub(loop[(a + 4) % n], loop[(a - 4) % n]))
        t2 = norm(sub(pts[-1 - kk], pts[-1])) if b in is_corner else norm(sub(loop[(b - 4) % n], loop[(b + 4) % n]))
        segs += fit(pts, t1, t2, err)
    return segs



def straighten(segs, tol=0.55, axis=0.02):
    """Transforma cúbicas quase retas em retas exatas e alinha as quase horizontais/verticais."""
    segs = [[list(p) for p in s] for s in segs]
    n = len(segs)
    for i, s in enumerate(segs):
        p0, p3 = s[0], s[3]
        dx, dy = p3[0] - p0[0], p3[1] - p0[1]
        ln = math.hypot(dx, dy)
        if ln < 6:
            continue
        dev = max(abs((c[0] - p0[0]) * dy - (c[1] - p0[1]) * dx) / ln for c in (s[1], s[2]))
        if dev > tol:
            continue
        ax = 0 if abs(dx) < axis * ln else (1 if abs(dy) < axis * ln else None)   # 0: vertical (x igual), 1: horizontal
        if ax is not None:
            avg = (p0[ax] + p3[ax]) / 2
            prv, nxt = segs[(i - 1) % n], segs[(i + 1) % n]
            for pt, d in ((prv[3], avg - p0[ax]), (prv[2], avg - p0[ax]), (nxt[0], avg - p3[ax]), (nxt[1], avg - p3[ax])):
                pt[ax] += d
            p0[ax] = p3[ax] = avg
        s[1] = [p0[0] + (p3[0] - p0[0]) / 3, p0[1] + (p3[1] - p0[1]) / 3]
        s[2] = [p0[0] + (p3[0] - p0[0]) * 2 / 3, p0[1] + (p3[1] - p0[1]) * 2 / 3]
    return segs


def area(loop):
    s = 0.0
    for i in range(len(loop)):
        a, b = loop[i], loop[(i + 1) % len(loop)]
        s += a[0] * b[1] - b[0] * a[1]
    return s / 2


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    err = float(sys.argv[3]) if len(sys.argv) > 3 else 0.7
    w, h, bpp, rows = read_png(src)
    v, gmin = ink_map(w, h, bpp, rows)
    loops = contours(v)
    out = []
    for lp in loops:
        segs = fit_loop(lp, err)
        if not segs:
            continue
        segs = straighten(segs)
        xs = [p[0] for p in lp]; ys = [p[1] for p in lp]
        out.append({"bbox": [round(min(xs), 2), round(min(ys), 2), round(max(xs), 2), round(max(ys), 2)],
                    "area": round(area(lp), 1),
                    "segs": [[round(c, 2) for p in s for c in p] for s in segs]})
    out.sort(key=lambda c: -abs(c["area"]))
    mid = rows[h // 2]
    json.dump({"width": w, "height": h, "contours": out}, open(dst, "w"))
    print(f"{w}x{h} · canal verde mín {gmin} · {len(out)} contornos · {sum(len(c['segs']) for c in out)} curvas")
    for c in out[:40]:
        print("  bbox", c["bbox"], "área", c["area"], "curvas", len(c["segs"]))
