# Tiles, fondos con parallax y una escena animada del juego de acción (pixel art por código, sin Blender).
import math, os, sys, subprocess
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'arte_recreativa'))
from pix import Spr, rgba, hx, PAL, RI, RAMPS
import pix
from serio import heroe, rastrero as bicho
from marcador import glifo

OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
SW, SH, HUD = 320, 256, 20
R = np.random.default_rng(7)


def rampa(*c):
    return [hx(x) for x in c]


PIEDRA = rampa('0c0c10', '17171d', '23232b', '31313a', '44444e', '60606a')
MUSGO = rampa('140805', '2a1208', '461f0e', '683216', '8c4a20', 'b06c34')
BRONCE = rampa('0b0c10', '161a20', '232a32', '323c46', '4a5662', '6a7884')
PIEDRA2 = rampa('0e0c0c', '1a1616', '272020', '352c2a', '483c38', '64544c')
CRISTAL = rampa('200a30', '4a1470', '8a28b0', 'c45ae0', 'f0a8ff', 'ffffff')
FUEGO = rampa('1a0600', '5a1400', 'a03000', 'e06a10', 'ffb040', 'fff0c0')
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
    """Panel de metal con remaches y franja de aviso gastada."""
    t = np.full((16, 16), 2)
    t[0, :] = 3; t[:, 0] = 3; t[15, :] = 0; t[:, 15] = 0; t[1, 1:15] = 4; t[14, 1:15] = 1
    for x, y in ((3, 3), (12, 3), (3, 12), (12, 12)):
        t[y, x] = 5; t[y + 1, x + 1] = 0
    rgb = np.array(BRONCE, np.uint8)[t]
    for x in range(2, 14):
        for y in range(6, 10):
            if ((x + y) // 2) % 2 == 0 and (x * 7 + y * 3) % 5:
                rgb[y, x] = hx('8a6a18') if y < 9 else hx('5a4410')
    return rgb


# ---------------------------------------------------------------- fondos
def cielo():
    paradas = [(0, '040507'), (50, '080a10'), (100, '10131c'), (135, '1e1418'), (160, '3a1612'), (180, '6a2210'),
               (196, '8a3412'), (236, '4a1a10')]
    a = np.zeros((SH - HUD, SW, 3), np.uint8)
    for (y0, c0), (y1, c1) in zip(paradas, paradas[1:]):
        c0, c1 = np.array(hx(c0)), np.array(hx(c1))
        for y in range(y0, min(y1, SH - HUD)):
            t = (y - y0) / (y1 - y0)
            tb = math.floor(t * 6) / 6
            a[y, :] = c0 + (c1 - c0) * tb
            if (y % 4) == 3 and t < 0.98:
                a[y, 0::2] = c0 + (c1 - c0) * min(1, tb + 1 / 6)
    rng = np.random.default_rng(4)                      # nubes de tormenta: franjas oscuras
    for _ in range(14):
        y = rng.integers(10, 120); x = rng.integers(0, SW); w = rng.integers(40, 140)
        for k in range(3):
            xs = np.arange(x + k * 7, x + w - k * 9) % SW
            a[y + k, xs] = (a[y + k, xs] * 0.6).astype(np.uint8)
    return a


def planeta(r, anillo=False):
    """Luna negra en eclipse: disco oscuro con el borde encendido arriba a la izquierda."""
    w = int(r * 2.6)
    a = np.zeros((w, w), int)
    s = Spr(w, w)
    yy, xx = np.mgrid[0:w, 0:w]
    d = np.hypot(xx - w / 2 + 0.5, yy - w / 2 + 0.5)
    ang = np.arctan2(yy - w / 2, xx - w / 2)
    luz = np.cos(ang + 2.35)            # arriba a la izquierda
    s.c[d < r] = RI['negro'][1]
    s.c[(d < r) & (d > r - 2) & (luz > 0.2)] = RI['rojo'][2]
    s.c[(d < r) & (d > r - 1) & (luz > 0.6)] = RI['rojo'][4]
    s.c[(d >= r) & (d < r + 1.2) & (luz > 0.75)] = RI['rojo'][3]
    s.c[(d >= r + 1.2) & (d < r + 2.5) & (luz > 0.85) & ((xx + yy) % 2 == 0)] = RI['rojo'][1]
    return s.c


def sierra(ancho, base, amp, semilla, rugosidad):
    rng = np.random.default_rng(semilla)
    fases = rng.random(6) * 6.28
    x = np.arange(ancho)
    y = base + sum(amp / (k + 1) ** rugosidad * np.sin(2 * math.pi * (k + 1) * x / ancho * (1 + k) + fases[k])
                   for k in range(5))
    return y.astype(int)


def capa_lejana():
    """Megaestructuras: torres y antenas en silueta, filo rojo del lado del horizonte y luces sueltas."""
    w = SW * 2
    a = np.zeros((SH - HUD, w, 4), np.uint8)
    rng = np.random.default_rng(3)
    cresta = np.full(w, 200)
    x = 0
    while x < w:
        ancho = rng.integers(10, 34); alto = rng.integers(40, 130)
        cresta[x:x + ancho] = np.minimum(cresta[x:x + ancho], 200 - alto)
        if rng.random() < 0.4:   # antena
            ax = x + ancho // 2
            cresta[ax:ax + 1] = np.minimum(cresta[ax:ax + 1], 200 - alto - rng.integers(10, 30))
        x += ancho + rng.integers(-6, 10)
    cuerpo, filo = hx('0c0b10'), hx('4a1c14')
    for x in range(w):
        y0 = cresta[x]
        a[y0:, x, :3] = cuerpo; a[y0:, x, 3] = 255
        a[y0, x, :3] = filo
        if x > 0 and cresta[x - 1] > y0:
            a[y0:y0 + 40, x, :3] = hx('1a0e0e')
    for _ in range(160):                                 # ventanas encendidas
        x = rng.integers(0, w); y = rng.integers(cresta[x] + 4, 236) if cresta[x] + 4 < 236 else None
        if y is not None:
            a[y, x, :3] = hx('a04010') if rng.random() < 0.7 else hx('d0a060')
    niebla = np.array(hx('3a1810'))
    for y in range(190, SH - HUD):
        m = ((np.arange(w) + y) % 2 == 0) if y < 204 else np.ones(w, bool)
        a[y, m, :3] = niebla
    return a


def capa_media():
    """Ruina industrial: tuberías, vigas con celosía y cadenas, en tonos fríos y oscuros."""
    w = SW * 2
    s = Spr(w, SH - HUD)
    rng = np.random.default_rng(11)
    for x in range(0, w, 96):                            # torres de vigas
        x1 = x + rng.integers(10, 60); alto = rng.integers(70, 140)
        for lado in (-6, 6):
            s.capsula((x1 + lado, 236 - alto), (x1 + lado, 236), 1.6, 1.6, 'negro', 0.0, rim=False)
        for y in range(236 - alto, 236, 10):
            s.capsula((x1 - 6, y), (x1 + 6, y + 10), 0.8, 0.8, 'negro', -0.2, rim=False)
            s.capsula((x1 + 6, y), (x1 - 6, y + 10), 0.8, 0.8, 'negro', -0.3, rim=False)
        s.capsula((x1 - 10, 236 - alto), (x1 + 10, 236 - alto), 2, 2, 'negro', 0.2, rim=False)
        for k in range(rng.integers(1, 3)):              # cadenas
            cx = x1 + rng.integers(-8, 9); largo = rng.integers(20, 50)
            for y in range(236 - alto + 2, 236 - alto + largo, 3):
                s.elipse(cx, y, 1.0, 1.6, 'acero', -0.5, rim=False)
    for k in range(3):                                   # tuberías largas
        y = 160 + k * 18 + rng.integers(-5, 5)
        s.capsula((0, y), (w, y), 3.5 - k * 0.5, 3.5 - k * 0.5, 'oxido', -0.6, rim=False, grano=0.15)
        for x in range(rng.integers(0, 40), w, rng.integers(50, 90)):
            s.capsula((x, y - 4), (x, y + 4), 1.2, 1.2, 'negro', 0.2, rim=False)
    s.capsula((0, 222), (w, 222), 14, 14, 'negro', -0.6, rim=False)
    return rgba(s.acabar())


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
                t[:] = hx('0e1a10') if fy == 12 else hx('080e08')
                if fy == 12:
                    t[0, :] = hx('6a8a2a'); t[1, :] = hx('2a4a18'); t[2, 0::2] = hx('2a4a18')
                    t[8:, 1::2] = hx('080e08')
                    t[8::2, :] = hx('080e08')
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
                        pon(x + k * rng.integers(-1, 2), fy * 16 - 1 - k // 2, PIEDRA[min(5, 1 + k)])
                if rng.random() < 0.18:                          # cristales
                    sp = Spr(16, 16)
                    for k, (dx, ang, lg) in enumerate(((7, -0.3, 11), (10, 0.35, 8), (4, -0.7, 6), (12, 0.8, 5))):
                        sp.capsula((dx, 15), (dx + lg * 0.6 * math.sin(ang), 15 - lg * 0.25), 1.6, 1.2, 'acero' if k else 'oxido', -0.2 + 0.1 * k, grano=0.2)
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
                    pon(xx, fy * 16 + 16 + k, PIEDRA[0] if k % 3 else PIEDRA[2])
                    if k % 4 == 2:
                        lado = 1 if (k // 4) % 2 else -1
                        pass
    return a


def moneda(f):
    """Crédito: ficha hexagonal de metal con núcleo rojo, que gira."""
    s = Spr(12, 12)
    anch = abs(math.cos(f * math.pi / 8)) * 4.4 + 0.8
    pts = [(6 + anch * math.cos(a), 6 + 4.8 * math.sin(a)) for a in (i * math.pi / 3 + math.pi / 6 for i in range(6))]
    s.poli(pts, 'acero', 4)
    s.poli([(x, y + 0.6) for x, y in pts[:3]], 'acero', 2)
    if anch > 1.8:
        s.elipse(6, 6, anch * 0.4, 1.6, 'rojo', 0.3, rim=False)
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
    s = Spr(14, 5)
    s.capsula((1, 2.5), (12, 2.5), 0.8, 1.3, 'rojo', 0.6, rim=False)
    s.capsula((8, 2.5), (12, 2.5), 0.5, 0.8, 'rojo', 1.5, rim=False)
    return s.acabar()


def destello(f):
    s = Spr(16, 14)
    r = [6, 4.5, 2.5][f]
    s.capsula((3, 7), (3 + r * 2, 7), r * 0.5, r * 0.25, 'rojo', 1.2, rim=False)
    s.capsula((5, 7 - r * 0.6), (5 + r, 7), 0.6, 0.3, 'rojo', 1.0, rim=False)
    s.capsula((5, 7 + r * 0.6), (5 + r, 7), 0.6, 0.3, 'rojo', 1.0, rim=False)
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
    d[0:HUD, :, :3] = hx('08080a')
    d[HUD - 2, :, :3] = hx('2a2a30'); d[HUD - 1, :, :3] = hx('121216')
    img = Image.fromarray(d, img.mode)
    ambar = [hx('c03018')] * 3 + [hx('901808')] * 4
    cian = [hx('e8eaea'), hx('c8ccce'), hx('a8b0b4'), hx('a8b0b4'), hx('80888e'), hx('80888e'), hx('5a6268')]
    img = texto(img, 'PUNTOS', 6, 6, ambar)
    img = texto(img, '%07d' % puntos, 46, 6, cian)
    img = texto(img, 'CR', 136, 6, ambar)
    img = texto(img, '%05d' % oro, 152, 6, cian)
    m = Image.fromarray(np.zeros((1, 1), int).astype(np.uint8))
    mon = rgba(moneda(0))
    img.alpha_composite(mon, (119, 4))
    for i in range(vidas):
        img.alpha_composite(rgba(heroe('quieto', 0)).crop((18, 2, 34, 18)), (250 + i * 18, 2))
    return img


# ---------------------------------------------------------------- escena animada
def main():
    os.makedirs(OUT, exist_ok=True)
    fr = os.path.join(OUT, 'frames'); os.makedirs(fr, exist_ok=True)
    cie = Image.fromarray(np.dstack([cielo(), np.full((SH - HUD, SW), 255, np.uint8)]), 'RGBA')
    pl = rgba(planeta(30))
    lej = Image.fromarray(capa_lejana(), 'RGBA')
    med = capa_media()
    niv = Image.fromarray(nivel_rgb(), 'RGBA')
    HE = {e: [rgba(heroe(e, f)) for f in range(n)] for e, n in (('quieto', 12), ('corre', 16), ('salta', 8))}
    BI = [rgba(bicho(f)) for f in range(12)]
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

    hx_, hy, vy = 70.0, 10 * 16 - 62, 0.0
    agua = [fx for fx, ch in enumerate(MAPA[12]) if ch == '~']
    for f in range(N):
        cam = min(f * 2, len(MAPA[0]) * 16 - SW)
        hx_ = cam + 90
        pies = hy + 62
        bajo = min(suelo(hx_ + 18, pies), suelo(hx_ + 28, pies))
        en_suelo = abs(pies - bajo) < 1 and vy >= 0
        if en_suelo:
            delante = suelo(hx_ + 40, pies)
            if delante < pies - 2 or (delante > pies + 24 and pies >= 10 * 16 - 2):
                vy = -7.2
        vy = min(vy + 0.32, 7)
        hy += vy
        pies = hy + 62
        bajo = min(suelo(hx_ + 18, pies - vy), suelo(hx_ + 28, pies - vy))
        if pies >= bajo and vy >= 0:
            hy = bajo - 62; vy = 0
        en_suelo = vy == 0
        dispara = (f // 6) % 2 == 0 and f % 6 == 0
        if dispara:
            balas.append([hx_ + 44, hy + 30])
        img = Image.new('RGBA', (SW, SH), (0, 0, 0, 255))
        img.alpha_composite(cie, (0, HUD))
        img.alpha_composite(rgba(pl) if not isinstance(pl, Image.Image) else pl, (210 - cam // 32, HUD + 24))
        ox = (cam // 4) % SW
        img.alpha_composite(lej.crop((ox, 0, ox + SW, SH - HUD)), (0, HUD))
        ox = (cam // 2) % SW
        img.alpha_composite(med.crop((ox, 0, ox + SW, SH - HUD)), (0, HUD))
        img.alpha_composite(niv.crop((int(cam), 0, int(cam) + SW, SH - HUD)), (0, HUD))
        d = np.array(img)
        for fx in agua:
            for x in range(fx * 16, fx * 16 + 16):
                sx = int(x - cam)
                if 0 <= sx < SW:
                    v = math.sin(x * 0.45 + f * 0.18) + math.sin(x * 0.13 - f * 0.07)
                    if v > 1.2:
                        d[HUD + 12 * 16 + 4 + int(v * 2), sx, :3] = hx('4a6a20')
                    if v < -1.3:
                        d[HUD + 12 * 16, sx, :3] = hx('0e1a10')
        img = Image.fromarray(d, 'RGBA')
        for i, (mx, my) in enumerate(list(monedas)):
            if abs(mx - hx_ - 22) < 14 and abs(my - hy - 24) < 24:
                monedas.remove((mx, my)); oro += 50; continue
            img.alpha_composite(MO[(f // 3 + i) % 16], (int(mx - cam), HUD + my + int(2 * math.sin(f / 8 + i))))
        for b in bichos:
            if b[1] >= 0:
                b[0] -= 1
                b.append(suelo(b[0] + 24, 0)) if len(b) < 3 else b.__setitem__(2, suelo(b[0] + 24, 9 * 16 - 8))
                img.alpha_composite(BIi[(f // 3) % 12], (int(b[0] - cam), HUD + b[2] - 34))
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
            spr = HE['corre'][(f // 2) % 16]
        else:
            spr = HE['salta'][min(7, max(0, int((vy + 7.2) / 14.4 * 8)))]
        img.alpha_composite(spr, (int(hx_ - cam), HUD + int(hy)))
        if f % 6 < 3 and (f // 6) % 2 == 0:
            img.alpha_composite(DE[f % 6], (int(hx_ - cam) + 42, HUD + int(hy) + 24))
        img = marcador(img, puntos, oro, 3)
        img.convert('RGB').resize((SW * 3, SH * 3), Image.NEAREST).save(os.path.join(fr, '%04d.png' % f))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '50', '-i', os.path.join(fr, '%04d.png'),
                    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', os.path.join(OUT, 'escena_seria.mp4')], check=True)
    print('hecho serio')


if __name__ == '__main__':
    main()
