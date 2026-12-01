# Tiles, fondos con parallax y una escena animada del juego de acción (pixel art por código, sin Blender).
import math, os, sys, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte_recreativa'))
from pix import Spr, rgba, hx, PAL, RI, RAMPS
import pix
from heroe import heroe, bicho
from marcador import glifo

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
SW, SH, HUD = 320, 256, 20
R = np.random.default_rng(7)


def rampa(*c):
    return [hx(x) for x in c]


PIEDRA = rampa('141826', '222a3a', '34404e', '4a5a64', '6a7c7e', '98a89c')
MUSGO = rampa('0e2014', '1a3a1c', '2e5a22', '4a8028', '78a832', 'b4d24a')
BRONCE = rampa('2a140a', '5a2e10', '8a5218', 'c08428', 'e8bc4a', 'fff0a0')
PIEDRA2 = rampa('1c1a26', '2e2c3a', '444450', '5e625c', '80887a', 'b0b49c')
CRISTAL = rampa('200a30', '4a1470', '8a28b0', 'c45ae0', 'f0a8ff', 'ffffff')
FUEGO = rampa('3a0800', '901a00', 'e04a00', 'ff9a10', 'ffe060', 'fffff0')
# rampas nuevas para pix (follaje y lejanos)
for nombre, r in (('hoja', ['08140e', '102a18', '1c4222', '2c6028', '4a8430']),
                  ('hojal', ['1a1430', '24204a', '302e5e', '3e4070']),
                  ('luna', ['2a1a3a', '5a3a6a', '9a6a8a', 'd8a8a0', 'fff0d0']),
                  ('cris', ['200a30', '4a1470', '8a28b0', 'c45ae0', 'f0a8ff', 'ffffff']),
                  ('moneda', ['3a1a00', '8a4a00', 'd08a10', 'ffd040', 'fffff0'])):
    pix.RI[nombre] = list(range(len(PAL), len(PAL) + len(r)))
    for i, c in enumerate(r):
        PAL.append(hx(c)); pix.RAMP_OF.append(nombre); pix.POS_OF.append(i)


# ---------------------------------------------------------------- tiles (16x16, en índices de su rampa)
def bloque(w, h, rng):
    a = np.full((h, w), 3)
    a[0, :] = 4; a[:, 0] = 4; a[0, 0] = 5
    a[-1, :] = 1; a[:, -1] = 1; a[-1, -1] = 0
    a[-2, 1:-1] = np.minimum(a[-2, 1:-1], 2)
    for _ in range(rng.integers(1, 4)):          # poros con brillo arriba a la izquierda
        y, x = rng.integers(2, h - 2), rng.integers(2, w - 2)
        a[y, x] = 1; a[y - 1, x - 1] = 4
    if rng.random() < 0.5:                       # grieta
        y, x = rng.integers(1, h - 2), rng.integers(2, w - 3)
        for _ in range(rng.integers(3, 6)):
            if 0 < y < h - 1 and 0 < x < w - 1:
                a[y, x] = 1
                if y + 1 < h - 1:
                    a[y + 1, x] = max(a[y + 1, x], 3)
            y += rng.integers(0, 2); x += rng.choice([-1, 1])
    return a


def tile_piedra(semilla):
    rng = np.random.default_rng(semilla)
    t = np.zeros((16, 16), int)
    t[0:8, 0:16] = bloque(16, 8, rng)
    t[8:16, 0:8] = bloque(8, 8, rng)
    t[8:16, 8:16] = bloque(8, 8, rng)
    if semilla % 3 == 0:
        t[8:16, 0:16] = bloque(16, 8, rng)
    return [PIEDRA[i] for i in range(6)], t


def a_rgb(rampa_, t):
    return np.array(rampa_, np.uint8)[t]


def tile_musgo(semilla, abajo=False, ramp=None):
    rng = np.random.default_rng(semilla + 100)
    _, t = tile_piedra(semilla)
    rgb = a_rgb(ramp or PIEDRA, t)
    if abajo:
        return rgb
    for x in range(16):
        h = 3 + int(1.5 + 1.5 * math.sin(x * 0.9 + semilla)) + (rng.integers(2, 6) if rng.random() < 0.2 else 0)
        for y in range(h):
            k = 4 if y == 0 else (3 if y < 2 else 2)
            if y == h - 1:
                k = 1
            rgb[y, x] = MUSGO[k]
        if rng.random() < 0.3:
            rgb[0, x] = MUSGO[5]
    return rgb


def tile_bronce():
    """Losa de bronce con un glifo grabado (círculo y ojo)."""
    rgb = np.array(BRONCE, np.uint8)[np.full((16, 16), 2)]
    yy, xx = np.mgrid[0:16, 0:16]
    rgb[0, :] = BRONCE[4]; rgb[:, 0] = BRONCE[4]; rgb[15, :] = BRONCE[0]; rgb[:, 15] = BRONCE[0]
    rgb[1, 1:15] = BRONCE[3]; rgb[14, 1:15] = BRONCE[1]
    d = np.hypot(xx - 7.5, yy - 7.5)
    rgb[(d > 4.6) & (d < 5.6)] = BRONCE[0]
    rgb[(d > 5.6) & (d < 6.3) & (yy > xx)] = BRONCE[4]
    rgb[(np.abs(yy - 7.5) < 1) & (np.abs(xx - 7.5) < 3)] = BRONCE[1]
    rgb[7, 7] = CRISTAL[4]; rgb[7, 8] = CRISTAL[3]
    return rgb


# ---------------------------------------------------------------- fondos
def cielo():
    paradas = [(0, '0c0c2a'), (40, '1c1448'), (80, '3a1c5c'), (115, '702a6c'), (145, 'b04468'),
               (170, 'e07050'), (190, 'f8b060'), (236, 'f8b060')]
    a = np.zeros((SH - HUD, SW, 3), np.uint8)
    for (y0, c0), (y1, c1) in zip(paradas, paradas[1:]):
        c0, c1 = np.array(hx(c0)), np.array(hx(c1))
        for y in range(y0, min(y1, SH - HUD)):
            t = (y - y0) / (y1 - y0)
            # bandas de 4 líneas como el copper, con una línea de trama entre banda y banda
            tb = math.floor(t * 6) / 6
            col = c0 + (c1 - c0) * tb
            a[y, :] = col
            if (y % 4) == 3 and t < 0.98:
                sig = c0 + (c1 - c0) * min(1, tb + 1 / 6)
                a[y, 0::2] = sig
    return a


def planeta(r, anillo=True):
    s = Spr(int(r * 3.2), int(r * 2.4))
    cx, cy = s.w / 2, s.h / 2
    if anillo:
        s.elipse(cx, cy, r * 1.55, r * 0.32, 'hojal', -0.2, rim=False, ang=-0.25)
    s.elipse(cx, cy, r, r, 'luna', 0.0)
    # surcos del planeta
    for k, dy in enumerate((-0.45, -0.1, 0.3)):
        s.capsula((cx - r * 0.8, cy + r * dy), (cx + r * 0.8, cy + r * dy + 1), 1.0, 1.0, 'luna', -0.6 + 0.1 * k)
    if anillo:   # parte de delante del anillo
        im = s.acabar()
        s2 = Spr(s.w, s.h); s2.c = im.copy()
        ys, xs = np.mgrid[0:s.h, 0:s.w]
        u = ((xs - cx) * math.cos(-0.25) + (ys - cy) * math.sin(-0.25))
        v = (-(xs - cx) * math.sin(-0.25) + (ys - cy) * math.cos(-0.25))
        e = (u / (r * 1.55)) ** 2 + (v / (r * 0.32)) ** 2
        m = (e < 1) & (e > 0.55) & (v > 0)
        s2.c[m] = pix.RI['luna'][3]
        s2.c[(e < 1) & (e > 0.55) & (v > 0) & (e > 0.85)] = pix.RI['luna'][2]
        return s2.c
    return s.acabar()


def sierra(ancho, base, amp, semilla, rugosidad):
    rng = np.random.default_rng(semilla)
    fases = rng.random(6) * 6.28
    x = np.arange(ancho)
    y = base + sum(amp / (k + 1) ** rugosidad * np.sin(2 * math.pi * (k + 1) * x / ancho * (1 + k) + fases[k])
                   for k in range(5))
    return y.astype(int)


def capa_lejana():
    """Montañas y agujas de templos, violeta con filo de luz del lado del sol (izquierda)."""
    w = SW * 2
    a = np.zeros((SH - HUD, w, 4), np.uint8)
    cresta = sierra(w, 150, 26, 3, 0.8)
    for x0, ancho, alto in ((60, 10, 60), (250, 14, 80), (420, 8, 50), (540, 12, 70)):
        for x in range(x0 - ancho, x0 + ancho):
            top = 150 - alto + abs(x - x0) * alto // ancho // 2
            cresta[x] = min(cresta[x], top)
    cuerpo, filo, sombra = hx('3a2252'), hx('8a4a7a'), hx('2a1840')
    for x in range(w):
        a[cresta[x]:, x, :3] = cuerpo
        a[cresta[x]:, x, 3] = 255
        a[cresta[x], x, :3] = filo
        if cresta[x - 1] > cresta[x]:          # ladera que mira al sol
            a[cresta[x]:cresta[x] + 3, x, :3] = filo
        elif cresta[x - 1] < cresta[x] and x % 2:
            a[cresta[x] + 1:cresta[x] + 6, x, :3] = sombra
    # niebla en la base: trama que aclara
    niebla = np.array(hx('a05070'))
    for y in range(180, SH - HUD):
        m = ((np.arange(w) + y) % 2 == 0) if y < 196 else np.ones(w, bool)
        a[y, m, :3] = niebla
    return a


def capa_media():
    """Selva: copas redondas sombreadas y columnas rotas, en tonos fríos."""
    w = SW * 2
    s = Spr(w, SH - HUD)
    rng = np.random.default_rng(11)
    for x in range(0, w, 80):              # columnas
        x1 = x + rng.integers(10, 50)
        alto = rng.integers(40, 90)
        s.capsula((x1, 200 - alto), (x1, 236), 6, 6, 'hojal', -0.1, rim=False)
        s.elipse(x1, 200 - alto, 9, 3, 'hojal', 0.2, rim=False)
    for i in range(70):                    # copas
        x = rng.integers(0, w); y = 170 + rng.integers(-25, 30)
        r = rng.integers(8, 18)
        s.elipse(x, y, r * 1.2, r, 'hoja', -0.15)
    for x in range(0, w, 3):
        s.capsula((x, 205), (x, 236), 4, 4, 'hoja', -0.5, rim=False)
    im = s.acabar()
    # que repita en horizontal: copia el principio al final
    return rgba(im)


# ---------------------------------------------------------------- nivel
MAPA = [
    "................................................................................",
    "................................................................................",
    "................................................................................",
    "................................................................................",
    "................................................................................",
    "................................................................................",
    "........................................BBB.....................................",
    "..................MMMM..................PPP.............MMMMM...................",
    "..................PPPP........................................................ ",
    "..........B...................MMM.....................................B.........",
    "MMMMMMMMMMPMMMMMMM......MMMMMMPPPMMMMMMMMMMMMMM....MMMMMMMMMMMMMMMMMMPMMMMMMMMMM",
    "PPPPPPPPPPPPPPPPPP......PPPPPPPPPPPPPPPPPPPPPPP....PPPPPPPPPPPPPPPPPPPPPPPPPPPPPP",
    "PPPPPPPPPPPPPPPPPP~~~~~~PPPPPPPPPPPPPPPPPPPPPPP~~~~PPPPPPPPPPPPPPPPPPPPPPPPPPPPPP",
    "PPPPPPPPPPPPPPPPPP~~~~~~PPPPPPPPPPPPPPPPPPPPPPP~~~~PPPPPPPPPPPPPPPPPPPPPPPPPPPPPP",
]
MAPA = [f.replace(" ", ".")[:80].ljust(80, ".") for f in MAPA]
MAPA.append(MAPA[-1].replace("~", "P"))
SUELO_Y = HUD + 10 * 16 + 16    # la fila 10 está a y = 10*16 de la zona de juego


def nivel_rgb():
    h, w = len(MAPA), len(MAPA[0])
    a = np.zeros((h * 16, w * 16, 4), np.uint8)
    for fy, fila in enumerate(MAPA):
        for fx, ch in enumerate(fila):
            sem = fx * 7 + fy * 13
            rp = PIEDRA2 if (fx * 31 + fy * 17) % 7 in (0, 3) else PIEDRA
            if ch == 'M':
                t = tile_musgo(sem % 9, ramp=rp)
            elif ch == 'P':
                t = a_rgb(rp, tile_piedra(sem % 9)[1])
                if fy > 11:   # más hondo, más oscuro
                    t = (t * 0.8).astype(np.uint8)
            elif ch == 'B':
                t = tile_bronce()
            elif ch == '~':
                t = np.zeros((16, 16, 3), np.uint8)
                t[:] = hx('1a3a6a') if fy == 12 else hx('102850')
                if fy == 12:
                    t[0, :] = hx('8ee6ff'); t[1, :] = hx('39a0d0'); t[2, 0::2] = hx('39a0d0')
                    t[8:, 1::2] = hx('102850')
                    t[8::2, :] = hx('102850')
            else:
                continue
            a[fy * 16:fy * 16 + 16, fx * 16:fx * 16 + 16, :3] = t
            a[fy * 16:fy * 16 + 16, fx * 16:fx * 16 + 16, 3] = 255
    rng = np.random.default_rng(5)
    def pon(x, y, c):
        if 0 <= y < a.shape[0] and 0 <= x < a.shape[1]:
            a[y, x, :3] = c; a[y, x, 3] = 255
    for fy, fila in enumerate(MAPA):
        for fx, ch in enumerate(fila):
            arriba = MAPA[fy - 1][fx] if fy else '.'
            abajo = MAPA[fy + 1][fx] if fy + 1 < h else 'P'
            if ch == 'M' and arriba == '.':
                for _ in range(rng.integers(2, 6)):              # matas de hierba
                    x = fx * 16 + rng.integers(0, 16); alto = rng.integers(2, 6)
                    for k in range(alto):
                        pon(x + (k * rng.integers(-1, 2)) // 3, fy * 16 - 1 - k, MUSGO[min(5, 2 + k)])
                if rng.random() < 0.18:                          # cristales
                    sp = Spr(16, 16)
                    for k, (dx, ang, lg) in enumerate(((7, -0.3, 11), (10, 0.35, 8), (4, -0.7, 6), (12, 0.8, 5))):
                        sp.capsula((dx, 15), (dx + lg * math.sin(ang), 15 - lg * math.cos(ang)), 1.8, 0.6, 'cris', 0.1 * k)
                    c = rgba(sp.acabar())
                    ca = np.array(c)
                    m = ca[..., 3] > 0
                    reg = a[fy * 16 - 15:fy * 16 + 1, fx * 16:fx * 16 + 16]
                    if reg.shape[:2] == (16, 16):
                        reg[m] = ca[m]
            if ch in 'MB' and abajo == '.' and rng.random() < 0.6:  # lianas que cuelgan
                x = fx * 16 + rng.integers(2, 14); largo = rng.integers(8, 30)
                for k in range(largo):
                    xx = x + int(1.5 * math.sin(k * 0.35))
                    pon(xx, fy * 16 + 16 + k, MUSGO[1] if k % 3 else MUSGO[2])
                    if k % 4 == 2:
                        lado = 1 if (k // 4) % 2 else -1
                        pon(xx + lado, fy * 16 + 16 + k, MUSGO[3]); pon(xx + 2 * lado, fy * 16 + 15 + k, MUSGO[4])
    return a


def moneda(f):
    s = Spr(12, 12)
    anch = abs(math.cos(f * math.pi / 8)) * 4.6 + 0.6
    s.elipse(6, 6, anch, 4.8, 'moneda', 0.1)
    if anch > 2.5:
        s.capsula((6, 4), (6, 8), 0.8, 0.8, 'moneda', -0.6, rim=False)
    return s.acabar()


def explosion(f, n=14):
    t = f / (n - 1)
    r = 3 + 14 * t ** 0.6
    s = np.zeros((40, 40, 4), np.uint8)
    yy, xx = np.mgrid[0:40, 0:40]
    rng = np.random.default_rng(f)
    d = np.hypot(xx - 20, yy - 20) + rng.random((40, 40)) * 2.5
    calor = np.clip(1 - d / r, 0, 1) * (1.2 - t)
    hueco = d < r * t * 0.85          # se abre por dentro al final
    k = np.clip((calor * 7).astype(int), 0, 5)
    m = (d < r) & ~hueco
    col = np.array(FUEGO, np.uint8)[k]
    s[m, :3] = col[m]; s[m, 3] = 255
    for i in range(8):                  # chispas
        a = i * math.pi / 4 + f * 0.1
        x, y = int(20 + math.cos(a) * r * 1.2), int(20 + math.sin(a) * r * 1.2)
        if 0 <= x < 40 and 0 <= y < 40 and t < 0.8:
            s[y, x] = (*FUEGO[5], 255)
    return Image.fromarray(s, 'RGBA')


def bala(f):
    s = Spr(14, 7)
    s.capsula((2, 3.5), (11, 3.5), 2.4, 3.0, 'vis', 0.3, rim=False)
    s.capsula((4, 3.5), (10, 3.5), 1.0, 1.4, 'vis', 1.0, rim=False)
    return s.acabar()


def destello(f):
    s = Spr(14, 14)
    r = [5.5, 4, 2.5][f]
    s.elipse(7, 7, r, r * 0.8, 'vis', 0.8, rim=False)
    s.elipse(7, 7, r * 0.5, r * 0.4, 'vis', 2, rim=False)
    return s.acabar()


# ---------------------------------------------------------------- marcador
def texto(img, s, x, y, col, sombra=(20, 10, 30)):
    d = np.array(img)
    for i, ch in enumerate(s):
        g = glifo(ch)
        ys, xs = np.nonzero(g)
        for yy, xx in zip(ys, xs):
            d[y + yy + 1, x + i * 6 + xx + 1, :3] = sombra
        for yy, xx in zip(ys, xs):
            c = col[min(yy, len(col) - 1)]
            d[y + yy, x + i * 6 + xx, :3] = c
    return Image.fromarray(d, img.mode)


def marcador(img, puntos, oro, vidas):
    d = np.array(img)
    d[0:HUD, :, :3] = hx('0c0a1a')
    d[HUD - 2, :, :3] = hx('3a2f6a'); d[HUD - 1, :, :3] = hx('16103a')
    img = Image.fromarray(d, img.mode)
    ambar = [hx('ffe080')] * 3 + [hx('ffb030')] * 2 + [hx('e07010')] * 2
    cian = [hx('ffffff'), hx('d8f4ff'), hx('8ee6ff'), hx('8ee6ff'), hx('39b8f0'), hx('39b8f0'), hx('1a6ad0')]
    img = texto(img, 'PUNTOS', 6, 6, ambar)
    img = texto(img, '%07d' % puntos, 46, 6, cian)
    img = texto(img, 'ORO', 136, 6, ambar)
    img = texto(img, '%05d' % oro, 158, 6, cian)
    m = Image.fromarray(np.zeros((1, 1), int).astype(np.uint8))
    mon = rgba(moneda(0))
    img.alpha_composite(mon, (119, 4))
    for i in range(vidas):
        img.alpha_composite(rgba(heroe('quieto', 0)).crop((14, 2, 34, 18)).resize((10, 8), Image.NEAREST), (250 + i * 12, 6))
    return img


# ---------------------------------------------------------------- escena animada
def main():
    os.makedirs(OUT, exist_ok=True)
    fr = os.path.join(OUT, 'frames'); os.makedirs(fr, exist_ok=True)
    cie = Image.fromarray(np.dstack([cielo(), np.full((SH - HUD, SW), 255, np.uint8)]), 'RGBA')
    pl = rgba(planeta(26))
    lej = Image.fromarray(capa_lejana(), 'RGBA')
    med = capa_media()
    niv = Image.fromarray(nivel_rgb(), 'RGBA')
    HE = {e: [rgba(heroe(e, f)) for f in range(n)] for e, n in (('quieto', 8), ('corre', 12), ('salta', 6))}
    BI = [rgba(bicho(f)) for f in range(8)]
    BIi = [b.transpose(Image.FLIP_LEFT_RIGHT) for b in BI]
    MO = [rgba(moneda(f)) for f in range(16)]
    EX = [explosion(f) for f in range(14)]
    BA = rgba(bala(0)); DE = [rgba(destello(f)) for f in range(3)]
    N = 400
    monedas = [(19 * 16 + 4, 6 * 16), (20 * 16 + 4, 6 * 16), (21 * 16 + 4, 6 * 16), (41 * 16 + 2, 4 * 16),
               (57 * 16, 6 * 16), (58 * 16 + 4, 6 * 16), (59 * 16 + 8, 6 * 16), (27 * 16, 8 * 16), (48 * 16, 7 * 16)]
    balas, ex = [], []
    bichos = [[40 * 16, 0], [64 * 16, 0], [74 * 16, 0]]
    puntos, oro = 158720, 1240
    ALTO = len(MAPA) * 16 + 200

    def suelo(x, pies):
        """Arriba del primer tile sólido en la columna x que esté a la altura de los pies o por debajo."""
        fx = int(x) // 16
        if not 0 <= fx < len(MAPA[0]):
            return ALTO
        for fy, fila in enumerate(MAPA):
            if fila[fx] in 'MPB' and fy * 16 >= pies - 3:
                return fy * 16
        return ALTO

    hx_, hy, vy = 70.0, 10 * 16 - 46, 0.0
    agua = [fx for fx, ch in enumerate(MAPA[12]) if ch == '~']
    for f in range(N):
        cam = min(f * 2.2, len(MAPA[0]) * 16 - SW)
        hx_ = cam + 90
        pies = hy + 46
        bajo = min(suelo(hx_ + 18, pies), suelo(hx_ + 28, pies))
        en_suelo = abs(pies - bajo) < 1 and vy >= 0
        if en_suelo:
            delante = suelo(hx_ + 40, pies)
            if delante < pies - 2 or (delante > pies + 24 and pies >= 10 * 16 - 2):
                vy = -7.2
        vy = min(vy + 0.32, 7)
        hy += vy
        pies = hy + 46
        bajo = min(suelo(hx_ + 18, pies - vy), suelo(hx_ + 28, pies - vy))
        if pies >= bajo and vy >= 0:
            hy = bajo - 46; vy = 0
        en_suelo = vy == 0
        dispara = (f // 6) % 2 == 0 and f % 6 == 0
        if dispara:
            balas.append([hx_ + 44, hy + 24])
        img = Image.new('RGBA', (SW, SH), (0, 0, 0, 255))
        img.alpha_composite(cie, (0, HUD))
        img.alpha_composite(pl, (int(200 - cam * 0.03), HUD + 30))
        ox = int(cam * 0.25) % SW
        img.alpha_composite(lej.crop((ox, 0, ox + SW, SH - HUD)), (0, HUD))
        ox = int(cam * 0.5) % SW
        img.alpha_composite(med.crop((ox, 0, ox + SW, SH - HUD)), (0, HUD))
        img.alpha_composite(niv.crop((int(cam), 0, int(cam) + SW, SH - HUD)), (0, HUD))
        d = np.array(img)
        for fx in agua:
            for x in range(fx * 16, fx * 16 + 16):
                sx = int(x - cam)
                if 0 <= sx < SW:
                    v = math.sin(x * 0.45 + f * 0.18) + math.sin(x * 0.13 - f * 0.07)
                    if v > 1.2:
                        d[HUD + 12 * 16 + 4 + int(v * 2), sx, :3] = hx('8ee6ff')
                    if v < -1.3:
                        d[HUD + 12 * 16, sx, :3] = hx('1a3a6a')
        img = Image.fromarray(d, 'RGBA')
        for i, (mx, my) in enumerate(list(monedas)):
            if abs(mx - hx_ - 22) < 14 and abs(my - hy - 24) < 24:
                monedas.remove((mx, my)); oro += 50; continue
            img.alpha_composite(MO[(f // 3 + i) % 16], (int(mx - cam), HUD + my + int(2 * math.sin(f / 8 + i))))
        for b in bichos:
            if b[1] >= 0:
                b[0] -= 0.7
                b.append(suelo(b[0] + 24, 0)) if len(b) < 3 else b.__setitem__(2, suelo(b[0] + 24, 9 * 16 - 8))
                img.alpha_composite(BIi[(f // 4) % 8], (int(b[0] - cam), HUD + b[2] - 30))
        for b in list(balas):
            b[0] += 7
            for bi in bichos:
                if bi[1] >= 0 and len(bi) > 2 and abs(b[0] - bi[0] - 24) < 18 and abs(b[1] - (bi[2] - 16)) < 18:
                    bi[1] -= 1
                    if bi[1] < -0:
                        ex.append([bi[0] + 4, bi[2] - 36, 0]); puntos += 1500; bi[1] = -99
                    balas.remove(b); break
            else:
                if b[0] - cam > SW:
                    balas.remove(b)
                else:
                    img.alpha_composite(BA, (int(b[0] - cam), HUD + int(b[1])))
        for e in list(ex):
            img.alpha_composite(EX[e[2]], (int(e[0] - cam), HUD + e[1]))
            e[2] += 1
            if e[2] >= 14:
                ex.remove(e)
        if en_suelo:
            spr = HE['corre'][(f // 2) % 12]
        else:
            spr = HE['salta'][min(5, max(0, int((vy + 6.6) / 13.2 * 6)))]
        img.alpha_composite(spr, (int(hx_ - cam), HUD + int(hy)))
        if f % 6 < 3 and (f // 6) % 2 == 0:
            img.alpha_composite(DE[f % 6], (int(hx_ - cam) + 40, HUD + int(hy) + 18))
        img = marcador(img, puntos, oro, 3)
        img.convert('RGB').resize((SW * 3, SH * 3), Image.NEAREST).save(os.path.join(fr, '%04d.png' % f))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '50', '-i', os.path.join(fr, '%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', os.path.join(OUT, 'escena.mp4')], check=True)
    print('hecho')


if __name__ == '__main__':
    main()
