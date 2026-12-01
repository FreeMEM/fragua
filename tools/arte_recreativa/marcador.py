"""Plasma Requiem: la letra propia del marcador (5x7, trazo de 2 píxeles y esquinas en chaflán) y la franja de arriba."""
import numpy as np

# colores 1-15 del marcador (24 bits, AGA)
COLORES = {
    1: 0x08061A, 2: 0x16103A, 3: 0x3A2F6A, 4: 0x8A7CD0,          # fondo y filetes
    5: 0xFFFFFF, 6: 0xD8F4FF, 7: 0x8EE6FF, 8: 0x39B8F0, 9: 0x1A6AD0, 10: 0x0E2A70,   # letra grande (degradado)
    11: 0xFFD040, 12: 0xFF7A18,                                    # rótulos ámbar
    13: 0xFF3060,                                                   # vidas, aviso
    14: 0x40FFD0, 15: 0x0A8A80,                                     # barra de carga
}

LETRA = {
    '0': ".###.|##.##|##.##|##.##|##.##|##.##|.###.", '1': ".##..|###..|.##..|.##..|.##..|.##..|####.",
    '2': "####.|...##|...##|.###.|##...|##...|#####", '3': "####.|...##|...##|.###.|...##|...##|####.",
    '4': "##.##|##.##|##.##|#####|...##|...##|...##", '5': "#####|##...|##...|####.|...##|...##|####.",
    '6': ".###.|##...|##...|####.|##.##|##.##|.###.", '7': "#####|...##|..##.|..##.|.##..|.##..|.##..",
    '8': ".###.|##.##|##.##|.###.|##.##|##.##|.###.", '9': ".###.|##.##|##.##|.####|...##|...##|.###.",
    'A': ".###.|##.##|##.##|#####|##.##|##.##|##.##", 'B': "####.|##.##|##.##|####.|##.##|##.##|####.",
    'C': ".####|##...|##...|##...|##...|##...|.####", 'D': "####.|##.##|##.##|##.##|##.##|##.##|####.",
    'E': "#####|##...|##...|####.|##...|##...|#####", 'F': "#####|##...|##...|####.|##...|##...|##...",
    'G': ".####|##...|##...|##.##|##.##|##.##|.####", 'H': "##.##|##.##|##.##|#####|##.##|##.##|##.##",
    'I': "####.|.##..|.##..|.##..|.##..|.##..|####.", 'J': "...##|...##|...##|...##|##.##|##.##|.###.",
    'K': "##.##|##.##|##.#.|####.|##.##|##.##|##.##", 'L': "##...|##...|##...|##...|##...|##...|#####",
    'M': "#...#|##.##|#####|#.#.#|##.##|##.##|##.##", 'N': "##..#|###.#|#####|##.##|##.##|##.##|##.##",
    'O': ".###.|##.##|##.##|##.##|##.##|##.##|.###.", 'P': "####.|##.##|##.##|####.|##...|##...|##...",
    'Q': ".###.|##.##|##.##|##.##|##.##|##.#.|.##.#", 'R': "####.|##.##|##.##|####.|##.##|##.##|##.##",
    'S': ".####|##...|##...|.###.|...##|...##|####.", 'T': "#####|.##..|.##..|.##..|.##..|.##..|.##..",
    'U': "##.##|##.##|##.##|##.##|##.##|##.##|.###.", 'V': "##.##|##.##|##.##|##.##|##.##|.###.|..#..",
    'W': "##.##|##.##|##.##|##.##|#####|##.##|#...#", 'X': "##.##|##.##|.###.|..#..|.###.|##.##|##.##",
    'Y': "##.##|##.##|##.##|.###.|.##..|.##..|.##..", 'Z': "#####|...##|..##.|.##..|##...|##...|#####",
    '-': ".....|.....|.....|####.|.....|.....|.....", ':': ".....|.##..|.##..|.....|.##..|.##..|.....",
    '.': ".....|.....|.....|.....|.....|.##..|.##..", ' ': ".....|.....|.....|.....|.....|.....|.....",
    '!': ".##..|.##..|.##..|.##..|.##..|.....|.##..", ',': ".....|.....|.....|.....|.##..|.##..|.#...",
}


def glifo(c):
    return np.array([[ch == '#' for ch in fila] for fila in LETRA[c].split('|')], bool)


def texto(s, alto2=False, degradado=(11, 11, 11, 12, 12, 12, 12), sombra=10):
    """Índices de un texto (5x7 o, con alto2, 5x14), con degradado por filas y sombra abajo a la derecha."""
    h = 14 if alto2 else 7
    w = len(s) * 6
    out = np.zeros((h + 1, w + 1), np.uint8)
    for i, c in enumerate(s):
        g = glifo(c)
        if alto2:
            g = np.repeat(g, 2, 0)
        ys, xs = np.nonzero(g)
        if sombra:
            out[ys + 1, xs + i * 6 + 1] = np.where(out[ys + 1, xs + i * 6 + 1] == 0, sombra, out[ys + 1, xs + i * 6 + 1])
        out[ys, xs + i * 6] = np.array(degradado)[ys]
    return out


GRANDE = (5, 5, 6, 6, 7, 7, 7, 8, 8, 8, 9, 9, 9, 9)
CIAN_P = (6, 7, 7, 8, 8, 9, 9)
AMBAR = (11, 11, 11, 12, 12, 12, 12)

VIDA = ["..##.....",
        ".#####...",
        "#########",
        ".#####...",
        "..##....."]


def pega(dst, src, x, y):
    h, w = src.shape
    m = src > 0
    dst[y:y + h, x:x + w][m] = src[m]


def franja(puntos=158720, record=500000, vidas=3, carga=0.7):
    """La franja del marcador, 320x16, en los colores 1-15."""
    f = np.zeros((16, 320), np.uint8)
    f[:, :] = 1
    f[0:8, :] = np.where(np.arange(320)[None, :] % 2 == 0, 1, 1)
    f[13:15, :] = 2
    f[15, :] = 3
    f[15, ::4] = 4
    pega(f, texto("1UP", degradado=AMBAR), 4, 1)
    for i in range(vidas):
        v = np.array([[13 if ch == '#' else 0 for ch in fila] for fila in VIDA], np.uint8)
        v[1, 1:6] = np.where(v[1, 1:6] > 0, 5, 0)
        pega(f, v, 4 + i * 7, 9)
    pega(f, texto("%07d" % puntos, True, GRANDE), 28, 0)
    pega(f, texto("CARGA", degradado=CIAN_P), 88, 4)
    # barra de carga con muescas cada 8 píxeles
    x0, x1 = 122, 230
    f[3, x0:x1] = 4
    f[12, x0:x1] = 3
    f[3:13, x0] = 4
    f[3:13, x1 - 1] = 3
    lleno = int((x1 - x0 - 4) * carga)
    f[5:11, x0 + 2:x0 + 2 + lleno] = 15
    f[5:8, x0 + 2:x0 + 2 + lleno] = 14
    f[5, x0 + 2:x0 + 2 + lleno] = 6
    f[5:11, x0 + 1 + lleno:x0 + 3 + lleno] = 5
    for x in range(x0 + 9, x1 - 2, 8):
        f[5:11, x] = np.where(f[5:11, x] > 0, 2, 2)
    pega(f, texto("HI", degradado=AMBAR), 244, 1)
    pega(f, texto("%07d" % record, True, GRANDE), 270, 0)
    return f


def logo(s="PLASMA REQUIEM", esc=3):
    """Rótulo grande en cromo (para la hoja y el título): letra ampliada con degradado propio (RGB)."""
    g = texto(s, False, degradado=(1, 2, 3, 4, 5, 6, 7), sombra=0)
    h, w = g.shape
    big = np.repeat(np.repeat(g, esc, 0), esc, 1)
    out = np.zeros((h * esc, w * esc, 4))
    ys = np.arange(h * esc)[:, None] / (7 * esc)
    paradas = [(0.0, (1.0, 1.0, 1.0)), (0.35, (0.75, 0.85, 1.0)), (0.5, (0.2, 0.3, 0.6)), (0.55, (1.0, 0.5, 0.15)),
               (0.8, (1.0, 0.85, 0.4)), (1.0, (0.6, 0.2, 0.1))]
    col = np.zeros((h * esc, 3))
    for (t0, c0), (t1, c1) in zip(paradas[:-1], paradas[1:]):
        m = (ys[:, 0] >= t0) & (ys[:, 0] <= t1)
        k = ((ys[m, 0] - t0) / (t1 - t0))[:, None]
        col[m] = np.array(c0) * (1 - k) + np.array(c1) * k
    m = big > 0
    out[..., :3] = col[:, None, :]
    out[..., 3] = m
    return out
