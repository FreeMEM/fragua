"""Plasma Requiem: lo común del arte (paleta AGA, cuantizar, tramado, ruido periódico, IFF ILBM y FMAP)."""
import struct
import numpy as np
from PIL import Image

# ------------------------------------------------------------------ reparto de la paleta AGA (256 colores)
# índice: (primero, cuántos, para qué)
REPARTO = {
    'fondo0':   (0, 1, 'color 0: transparente; el copper pinta en él el degradado del cielo línea a línea'),
    'marcador': (1, 15, 'marcador de recreativa (franja de arriba, 16 líneas)'),
    'cueva':    (16, 80, 'escenario cercano: techo, suelo y pared de la cueva (tiles de 16x16)'),
    'lejano':   (96, 32, 'fondo lejano del parallax (franja propia del copper); se recarga por franjas'),
    'jugador':  (128, 64, 'nave, módulo, rayo cargado, disparos del jugador y explosiones (BOBs)'),
    'enemigos': (192, 48, 'enemigos pequeños y grandes (BOBs); con el jefe se carga aquí su paleta'),
    'sprites':  (240, 16, 'sprites de hardware (BPLCON4: banco 240): balas enemigas, disparo corto y chispas'),
}


def rango(grupo):
    a, n, _ = REPARTO[grupo]
    return a, n


# ------------------------------------------------------------------ color: OKLab
def _lin(c):
    c = np.asarray(c, np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def _srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def a_oklab(rgb):
    """rgb 0..1 (sRGB) -> OKLab, en la última dimensión."""
    l = _lin(rgb)
    M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929],
                   [0.2119034982, 0.6806995451, 0.1073969566],
                   [0.0883024619, 0.2817188376, 0.6299787005]])
    lms = np.cbrt(l @ M1.T)
    M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468],
                   [1.9779984951, -2.4285922050, 0.4505937099],
                   [0.0259040371, 0.7827717662, -0.8086757660]])
    return lms @ M2.T


def de_oklab(lab):
    M2i = np.array([[1.0, 0.3963377774, 0.2158037573],
                    [1.0, -0.1055613458, -0.0638541728],
                    [1.0, -0.0894841775, -1.2914855480]])
    lms = (lab @ M2i.T) ** 3
    M1i = np.array([[4.0767416621, -3.3077115913, 0.2309699292],
                    [-1.2684380046, 2.6097574011, -0.3413193965],
                    [-0.0041960863, -0.7034186147, 1.7076147010]])
    return _srgb(lms @ M1i.T)


# ------------------------------------------------------------------ paleta por k-medias
def kmedias(muestras, k, pesos=None, iters=30, semilla=1, fijos=None):
    """Colores (OKLab) que mejor resumen las muestras. `fijos`: colores que se quedan sí o sí."""
    rng = np.random.default_rng(semilla)
    X = np.asarray(muestras, np.float64)
    if len(X) > 120000:
        sel = rng.choice(len(X), 120000, replace=False, p=None if pesos is None else pesos / pesos.sum())
        X = X[sel]
        pesos = None
    w = np.ones(len(X)) if pesos is None else np.asarray(pesos, np.float64)
    nf = 0 if fijos is None else len(fijos)
    C = [] if fijos is None else [np.asarray(f) for f in fijos]
    # k-medias++
    if not C:
        C.append(X[rng.integers(len(X))])
    d = np.min(((X[:, None, :] - np.array(C)[None]) ** 2).sum(-1), axis=1)
    while len(C) < k:
        p = d * w
        C.append(X[rng.choice(len(X), p=p / p.sum())])
        d = np.minimum(d, ((X - C[-1]) ** 2).sum(-1))
    C = np.array(C)
    for _ in range(iters):
        idx = cercano(X, C)
        for j in range(nf, k):
            m = idx == j
            if m.any():
                C[j] = (X[m] * w[m, None]).sum(0) / w[m].sum()
    return C


def cercano(X, C):
    """Índice del color de C más cercano a cada fila de X (por trozos para no gastar memoria)."""
    out = np.empty(len(X), np.int32)
    for a in range(0, len(X), 65536):
        b = X[a:a + 65536]
        out[a:a + 65536] = np.argmin(((b[:, None, :] - C[None]) ** 2).sum(-1), axis=1)
    return out


BAYER4 = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0


def bayer(h, w, ox=0, oy=0):
    y = (np.arange(h)[:, None] + oy) % 4
    x = (np.arange(w)[None, :] + ox) % 4
    return BAYER4[y, x]


def cuantizar(rgb, pal_lab, trama=0.0, ox=0, oy=0):
    """rgb (h, w, 3) 0..1 -> índices en pal_lab. trama: fuerza del tramado ordenado (0 = sin trama)."""
    h, w, _ = rgb.shape
    lab = a_oklab(rgb.reshape(-1, 3))
    if trama > 0:
        t = (bayer(h, w, ox, oy).reshape(-1) - 0.5) * trama
        lab[:, 0] += t  # la trama mueve la luminosidad: reparte el error entre dos vecinos de la paleta
    return cercano(lab, pal_lab).reshape(h, w)


def lab_a_rgb8(pal_lab):
    return np.clip(np.round(de_oklab(np.asarray(pal_lab)) * 255), 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ ruido periódico (se repite: tiles que casan)
def ruido_fbm(h, w, beta=2.0, semilla=0, kmin=1.0):
    """Ruido de espectro 1/f^beta, periódico en los dos ejes (sale por FFT). Devuelve 0..1."""
    rng = np.random.default_rng(semilla)
    fy = np.fft.fftfreq(h)[:, None] * h
    fx = np.fft.fftfreq(w)[None, :] * w
    f = np.sqrt(fx ** 2 + fy ** 2)
    f[0, 0] = 1
    amp = 1.0 / np.maximum(f, kmin) ** (beta / 2)
    amp[0, 0] = 0
    fase = np.exp(2j * np.pi * rng.random((h, w)))
    n = np.real(np.fft.ifft2(amp * fase))
    n -= n.min()
    return n / n.max()


def celdas(h, w, n, semilla=0, aspecto=(1.0, 1.0)):
    """Ruido de Worley periódico: distancia al punto más cercano (F1) y al segundo (F2), en píxeles."""
    rng = np.random.default_rng(semilla)
    px = rng.random(n) * w
    py = rng.random(n) * h
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    f1 = np.full((h, w), 1e9)
    f2 = np.full((h, w), 1e9)
    for i in range(n):
        dx = np.abs(xx - px[i]); dx = np.minimum(dx, w - dx) * aspecto[0]
        dy = np.abs(yy - py[i]); dy = np.minimum(dy, h - dy) * aspecto[1]
        d = np.sqrt(dx * dx + dy * dy)
        f2 = np.where(d < f1, f1, np.minimum(f2, d))
        f1 = np.minimum(f1, d)
    return f1, f2


def desenfocar(a, r=1, periodico=True):
    """Caja de radio r repetida tres veces (casi gaussiana), periódica."""
    for _ in range(3):
        acc = np.zeros_like(a)
        for d in range(-r, r + 1):
            acc += np.roll(a, d, 0)
        a = acc / (2 * r + 1)
        acc = np.zeros_like(a)
        for d in range(-r, r + 1):
            acc += np.roll(a, d, 1)
        a = acc / (2 * r + 1)
    return a


def normales(hf, fuerza=1.0):
    gx = (np.roll(hf, -1, 1) - np.roll(hf, 1, 1)) * 0.5 * fuerza
    gy = (np.roll(hf, -1, 0) - np.roll(hf, 1, 0)) * 0.5 * fuerza
    n = np.stack([-gx, -gy, np.ones_like(hf)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def reducir(a, k):
    """Media de bloques k x k (de alta resolución a píxel final)."""
    h, w = a.shape[:2]
    return a[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k, *a.shape[2:]).mean((1, 3))


# ------------------------------------------------------------------ IFF
def _byterun1(fila):
    out = bytearray()
    i, n = 0, len(fila)
    while i < n:
        j = i
        while j + 1 < n and fila[j + 1] == fila[i] and j - i < 127:
            j += 1
        if j > i:
            out += bytes([(257 - (j - i + 1)) & 255, fila[i]])
            i = j + 1
        else:
            j = i
            while j < n and j - i < 128 and not (j + 2 < n and fila[j] == fila[j + 1] == fila[j + 2]):
                j += 1
            out += bytes([j - i - 1]) + bytes(fila[i:j])
            i = j
    return bytes(out)


def _trozo(id_, datos):
    return id_.encode('latin-1') + struct.pack('>I', len(datos)) + datos + (b'\0' if len(datos) & 1 else b'')


def escribir_ilbm(ruta, idx, paleta, ancho_fotograma=None, velocidad=6, agarre=(0, 0), planos=8, comprimir=True):
    """idx (h, w) de índices 0..255, paleta (256, 3) uint8. Con ancho_fotograma, trozo FRJA de Forja (tira de BOB)."""
    idx = np.asarray(idx, np.uint8)
    h, w = idx.shape
    fila = (w + 15) // 16 * 2
    bmhd = struct.pack('>HHhhBBBBHBBhh', w, h, 0, 0, planos, 2, 1 if comprimir else 0, 0, 0, 44, 44,
                       max(w, 320), max(h, 256))
    cmap = bytes(np.asarray(paleta, np.uint8)[:2 ** planos].reshape(-1))
    cuerpo = bytearray()
    pad = np.zeros((h, fila * 8), np.uint8)
    pad[:, :w] = idx
    for y in range(h):
        for p in range(planos):
            bits = np.packbits((pad[y] >> p) & 1)
            cuerpo += _byterun1(bytes(bits)) if comprimir else bytes(bits)
    datos = b'ILBM' + _trozo('BMHD', bmhd) + _trozo('CMAP', cmap)
    datos += _trozo('GRAB', struct.pack('>hh', *agarre))
    if ancho_fotograma:
        datos += _trozo('FRJA', ('1 0 %d %d' % (ancho_fotograma, velocidad)).encode())
    datos += _trozo('BODY', bytes(cuerpo))
    open(ruta, 'wb').write(b'FORM' + struct.pack('>I', len(datos)) + datos)


def escribir_fmap(ruta, celdas_, tileset, lado=16, nombre='cueva'):
    """Mapa de tiles como tilemap_save de Dash: celdas (h, w), 1 = primer tile del tileset, 0 = vacío."""
    c = np.asarray(celdas_, np.uint16)
    h, w = c.shape
    partes = _trozo('MHDR', struct.pack('>HHHHH', 1, w, h, lado, 1)) + _trozo('TSET', tileset.encode('latin-1'))
    nb = nombre.encode('latin-1')
    cab = bytes([0, 1, len(nb)]) + nb
    if len(cab) & 1:
        cab += b'\0'
    partes += _trozo('LAYR', cab + c.astype('>u2').tobytes())
    open(ruta, 'wb').write(b'FORM' + struct.pack('>I', 4 + len(partes)) + b'FMAP' + partes)


def guardar_png(ruta, idx, paleta, escala=1):
    im = Image.fromarray(np.asarray(idx, np.uint8), 'P')
    pal = np.zeros((256, 3), np.uint8)
    pal[:len(paleta)] = paleta
    im.putpalette(bytes(pal.reshape(-1)))
    if escala > 1:
        im = im.resize((im.width * escala, im.height * escala), Image.NEAREST)
    im.save(ruta)
