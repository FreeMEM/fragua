# Pixel art por código para el juego de acción (Turrican II + Black Tiger, original).
# Cada pieza (cápsula, elipse) se pinta a 1x, sin suavizado: luz de arriba a la izquierda cuantizada a una rampa
# de pocos tonos, líneas de separación entre piezas y contorno del color más oscuro de su rampa.
import numpy as np, math
from PIL import Image, ImageDraw


def hx(s):
    s = s.lstrip('#')
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


RAMPS = {
    # armadura: de violeta oscuro a cian casi blanco (tonos que giran, no solo más claro)
    'arm': ['1a1630', '2a3058', '345a84', '4a86a8', '7ab8c8', 'c4ecea'],
    'acc': ['2a0a1a', '6a1426', 'a8262e', 'e0503a', 'ff9a5a', 'ffd8a0'],
    'suit': ['120e1c', '231c30', '342c44', '4a405c'],
    'vis': ['0a2a24', '157a58', '3ad08a', 'a8ffc8', 'f0fff4'],
    'gun': ['16141e', '2c2a3a', '4a4a5e', '74768a', 'aeb0c0', 'e8e8f0'],
    'bio': ['140a18', '2e1236', '52204e', '7e3464', 'b05a78', 'e898a0'],
    'ojo': ['3a0800', 'a02000', 'ff6a00', 'ffd040', 'fffff0'],
    'pata': ['0e0c10', '262030', '403850', '625a70'],
    # estilo serio: menos saturación, más tonos
    'acero': ['08090d', '11141a', '1b2028', '28303a', '3a4550', '52606a', '74828a', 'a4b0b2'],
    'oliva': ['0b0c08', '16180f', '232619', '333626', '474a36', '5e604a', '7a7a60'],
    'oxido': ['140805', '2a1208', '461f0e', '683216', '8c4a20', 'b06c34', 'cc9258'],
    'cuero': ['080707', '110e0e', '1b1716', '272120', '352d2a', '463c37'],
    'rojo': ['1a0000', '440000', '800800', 'c01808', 'ff4a1a', 'ffb090'],
    'hueso': ['0c0a09', '1a1512', '2a221d', '3d3329', '554737', '72624c', '948468', 'bcae8e'],
    'negro': ['050507', '0b0b10', '131219', '1c1a24', '28242f', '36303c'],
}
PAL = [(0, 0, 0)]
RI = {}
RAMP_OF = [None]
POS_OF = [0]
for n, r in RAMPS.items():
    RI[n] = list(range(len(PAL), len(PAL) + len(r)))
    for i, c in enumerate(r):
        PAL.append(hx(c))
        RAMP_OF.append(n)
        POS_OF.append(i)

LUZ = np.array([-0.55, -0.7, 0.62])
LUZ = LUZ / np.linalg.norm(LUZ)
RIM = np.array([0.85, 0.1, 0.25])
RIM = RIM / np.linalg.norm(RIM)


def tono(ramp, sh, rim=None, sesgo=0.0):
    n = len(RI[ramp])
    v = (sh + 0.25 + sesgo) / 1.2
    k = np.clip(np.floor(v * (n - 0.01)), 0, n - 2)      # el tono de arriba se guarda para brillos
    if rim is not None:
        k = np.where(rim > 0.72, np.maximum(k, n - 2), k)
    return np.array(RI[ramp])[k.astype(int)]


class Spr:
    def __init__(s, w, h):
        s.w, s.h = w, h
        s.c = np.zeros((h, w), int)
        s.part = np.full((h, w), -1)
        s.n = 0

    def _caja(s, x0, y0, x1, y1):
        x0 = max(0, int(math.floor(x0))); y0 = max(0, int(math.floor(y0)))
        x1 = min(s.w, int(math.ceil(x1)) + 1); y1 = min(s.h, int(math.ceil(y1)) + 1)
        if x1 <= x0 or y1 <= y0:
            return None
        ys, xs = np.mgrid[y0:y1, x0:x1]
        return xs, ys, xs + 0.5, ys + 0.5

    def _pon(s, xs, ys, m, idx, separa=True, grano=0.0):
        if grano and np.ndim(idx):
            h = (xs * 73856093 ^ ys * 19349663 ^ s.n * 83492791) % 1000 / 1000.0
            r = RAMP_OF
            base = np.array([RI[RAMP_OF[i]][0] if i else 0 for i in idx.ravel()]).reshape(idx.shape)
            top = np.array([RI[RAMP_OF[i]][-1] if i else 0 for i in idx.ravel()]).reshape(idx.shape)
            idx = np.where(h < grano * 0.5, np.maximum(base, idx - 1), np.where(h > 1 - grano * 0.35, np.minimum(top - 1, idx + 1), idx))
        s.c[ys[m], xs[m]] = idx[m] if np.ndim(idx) else idx
        s.part[ys[m], xs[m]] = s.n if separa else s.part[ys[m], xs[m]]
        s.n += 1

    def capsula(s, a, b, r0, r1, ramp, sesgo=0.0, rim=True, grano=0.0):
        ax, ay = a; bx, by = b
        R = max(r0, r1)
        c = s._caja(min(ax, bx) - R, min(ay, by) - R, max(ax, bx) + R, max(ay, by) + R)
        if c is None:
            return
        xs, ys, px, py = c
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy or 1e-6
        t = np.clip(((px - ax) * dx + (py - ay) * dy) / L2, 0, 1)
        r = r0 + (r1 - r0) * t
        ox = px - (ax + t * dx); oy = py - (ay + t * dy)
        m = ox * ox + oy * oy <= r * r
        nx = ox / r; ny = oy / r; nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        sh = nx * LUZ[0] + ny * LUZ[1] + nz * LUZ[2]
        rm = nx * RIM[0] + ny * RIM[1] + nz * RIM[2] if rim else None
        s._pon(xs, ys, m, tono(ramp, sh, rm, sesgo), grano=grano)

    def elipse(s, cx, cy, rx, ry, ramp, sesgo=0.0, rim=True, ang=0.0, grano=0.0):
        R = max(rx, ry)
        c = s._caja(cx - R, cy - R, cx + R, cy + R)
        if c is None:
            return
        xs, ys, px, py = c
        ca, sa = math.cos(ang), math.sin(ang)
        u = ((px - cx) * ca + (py - cy) * sa) / rx
        v = (-(px - cx) * sa + (py - cy) * ca) / ry
        m = u * u + v * v <= 1
        nx = u * ca - v * sa; ny = u * sa + v * ca
        nz = np.sqrt(np.clip(1 - u * u - v * v, 0, 1))
        sh = nx * LUZ[0] + ny * LUZ[1] + nz * LUZ[2]
        rm = nx * RIM[0] + ny * RIM[1] + nz * RIM[2] if rim else None
        s._pon(xs, ys, m, tono(ramp, sh, rm, sesgo), grano=grano)

    def poli(s, pts, ramp, k):
        im = Image.new('L', (s.w, s.h), 0)
        ImageDraw.Draw(im).polygon([(x, y) for x, y in pts], fill=1)
        m = np.array(im) > 0
        ys, xs = np.nonzero(m)
        s.c[ys, xs] = RI[ramp][k]
        s.part[ys, xs] = s.n
        s.n += 1

    def px(s, x, y, ramp, k, separa=False):
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h:
            s.c[y, x] = RI[ramp][k]
            if separa:
                s.part[y, x] = s.n
                s.n += 1

    def acabar(s):
        c, p = s.c.copy(), s.part
        h, w = c.shape
        # líneas de separación: un píxel de una pieza de detrás junto a una de delante baja dos tonos
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q = np.full_like(p, -1)
            ys = slice(max(0, dy), h + min(0, dy)); yd = slice(max(0, -dy), h + min(0, -dy))
            xs = slice(max(0, dx), w + min(0, dx)); xd = slice(max(0, -dx), w + min(0, -dx))
            q[yd, xd] = p[ys, xs]
            m = (p >= 0) & (q > p) & (s.c > 0)
            for y, x in zip(*np.nonzero(m)):
                i = s.c[y, x]
                base = RI[RAMP_OF[i]][0]
                c[y, x] = max(base, i - 2)
        # contorno por fuera, con el tono más oscuro de la rampa del vecino
        o = c.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            q = np.zeros_like(c)
            ys = slice(max(0, dy), h + min(0, dy)); yd = slice(max(0, -dy), h + min(0, -dy))
            xs = slice(max(0, dx), w + min(0, dx)); xd = slice(max(0, -dx), w + min(0, -dx))
            q[yd, xd] = c[ys, xs]
            m = (o == 0) & (q > 0)
            for y, x in zip(*np.nonzero(m)):
                o[y, x] = RI[RAMP_OF[q[y, x]]][0]
        return o


def rgba(idx):
    pal = np.array(PAL, np.uint8)
    im = pal[idx]
    a = np.where(idx > 0, 255, 0).astype(np.uint8)
    return Image.fromarray(np.dstack([im, a]), 'RGBA')
