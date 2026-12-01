"""Plasma Requiem: rehace todo el arte del matamarcianos (paletas, piezas, tiles, mapas, maquetas y la hoja).

    blender -b --factory-startup -P tools/arte_recreativa/blender_piezas.py -- build/arte_recreativa/render
    python3 tools/arte_recreativa/rehacer.py [carpeta_maquetas]

Lee los render de Blender de build/arte_recreativa/render y escribe en examples/recreativa/arte/ los IFF ILBM (8
planos, CMAP de 256 con la paleta de la escena, FRJA de Forja con el ancho del fotograma) y los PNG.
"""
import os
import sys
import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from comun import (REPARTO, rango, kmedias, a_oklab, cuantizar, lab_a_rgb8, bayer, escribir_ilbm, escribir_fmap,
                   guardar_png)
import piezas
import fondos
import efectos
import marcador

RAIZ = os.path.normpath(os.path.join(AQUI, '..', '..'))
RENDER = os.path.join(RAIZ, 'build', 'arte_recreativa', 'render')
ARTE = os.path.join(RAIZ, 'examples', 'recreativa', 'arte')
MAQ = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RAIZ, 'build', 'arte_recreativa')
os.makedirs(ARTE, exist_ok=True)
os.makedirs(MAQ, exist_ok=True)

PAL = np.zeros((256, 3), np.uint8)          # la paleta del juego (la de la fase; el jefe cambia 192-239)


def hexrgb(v):
    return np.array([(v >> 16) & 255, (v >> 8) & 255, v & 255], np.uint8)


for i, v in marcador.COLORES.items():
    PAL[i] = hexrgb(v)

# ------------------------------------------------------------------ copper: degradado del color 0 por líneas
DEGRADADO = [(0, (0.02, 0.01, 0.05)), (16, (0.03, 0.02, 0.07)), (90, (0.12, 0.04, 0.17)), (150, (0.3, 0.08, 0.24)),
             (176, (0.42, 0.1, 0.22)), (200, (0.62, 0.17, 0.18)), (225, (0.45, 0.1, 0.14)), (255, (0.22, 0.05, 0.1))]


def copper0():
    out = np.zeros((256, 3), np.uint8)
    for y in range(256):
        for (y0, c0), (y1, c1) in zip(DEGRADADO[:-1], DEGRADADO[1:]):
            if y0 <= y <= y1:
                k = (y - y0) / max(1, y1 - y0)
                out[y] = np.round((np.array(c0) * (1 - k) + np.array(c1) * k) * 255)
    return out


COPPER0 = copper0()

# ------------------------------------------------------------------ piezas de Blender
def cargar_serie(prefijo, n):
    return [piezas.cargar(RENDER, '%s_%d' % (prefijo, i)) for i in range(n)]


print('piezas...')
NAVE = [[piezas.cargar(RENDER, 'nave_%d_%d' % (i, l)) for l in range(3)] for i in range(5)]
MODULO = cargar_serie('modulo', 8)
VELO = cargar_serie('velo', 6)
ERIZO = cargar_serie('erizo', 8)
LARVA = cargar_serie('larva', 4)
GALEON = cargar_serie('galeon', 2)
JEFE = {n: piezas.cargar(RENDER, 'jefe_' + n) for n in
        ['cuerpo', 'corazon_0', 'corazon_1', 'corazon_2', 'mandibula_arriba_0', 'mandibula_arriba_1',
         'mandibula_abajo_0', 'mandibula_abajo_1', 'tentaculo', 'garra', 'todo']}

print('efectos...')
RAYO_BOCA = [efectos.rayo_boca(f * 1.57) for f in range(4)]
RAYO_CUERPO = [efectos.rayo_cuerpo(f * 1.57) for f in range(4)]
RAYO_PUNTA = [efectos.rayo_punta(f * 1.57) for f in range(4)]
EXPLO = [efectos.explosion(t, 64, 3) for t in np.linspace(0.04, 0.95, 8)]
EXPLO_P = [efectos.explosion(t, 32, 11, 12) for t in np.linspace(0.05, 0.9, 6)]

print('fondos...')
TECHO, TECHO_M, TECHO_S = fondos.roca(10, True)
SUELO, SUELO_M, SUELO_S = fondos.roca(20, False)
PARED = fondos.pared()
LEJ, LEJ_A, LEJ_F = fondos.lejano()


def pared_en(y0, alto, ancho=256):
    """La pared repetida, desde la fila y0 del mapa (periodo 128 en los dos ejes)."""
    filas = (np.arange(y0, y0 + alto) % 128)
    return np.tile(PARED, (1, ancho // 128, 1))[filas]


# compuestos de la cueva: techo en las filas 0-4 del mapa, pared en 5-9, suelo en 10-14
TECHO_C = pared_en(0, 80) * (1 - 0.75 * TECHO_S[..., None])
TECHO_C[TECHO_M] = TECHO[TECHO_M]
SUELO_C = pared_en(160, 80) * (1 - 0.75 * SUELO_S[..., None])
SUELO_C[SUELO_M] = SUELO[SUELO_M]


# ------------------------------------------------------------------ paletas por grupos
def muestras(lista):
    """Colores (OKLab) y pesos de una lista de (rgb, máscara o alfa)."""
    X, W = [], []
    for rgb, m in lista:
        m = m if m.dtype == bool else (m > 0.3)
        c = rgb[m].reshape(-1, 3)
        if not len(c):
            continue
        lab = a_oklab(c)
        croma = np.hypot(lab[:, 1], lab[:, 2])
        X.append(lab)
        W.append(1 + 4 * croma + 1.5 * lab[:, 0] ** 2)
    return np.concatenate(X), np.concatenate(W)


def paleta(grupo, lista, fijos=None, semilla=1):
    a, n = rango(grupo)
    X, W = muestras(lista)
    fl = None if fijos is None else a_oklab(np.array(fijos, np.float64))
    C = kmedias(X, n, W, 25, semilla, fl)
    C = C[np.argsort(C[:, 0])]          # de oscuro a claro: la hoja se lee mejor
    PAL[a:a + n] = lab_a_rgb8(C)
    return C


print('paletas...')
todas_nave = [f for fila in NAVE for f in fila]
mod_y_rayo = MODULO + RAYO_BOCA + RAYO_CUERPO + RAYO_PUNTA
P_JUG = paleta('jugador', todas_nave * 2 + MODULO + RAYO_CUERPO + RAYO_PUNTA + EXPLO,
               fijos=[(1, 1, 1), (0.04, 0.02, 0.07)])
P_ENE = paleta('enemigos', VELO + ERIZO + LARVA + GALEON * 3, fijos=[(1, 1, 1), (0.03, 0.02, 0.05)])
P_CUEVA = paleta('cueva', [(TECHO_C, np.ones(TECHO_C.shape[:2], bool)), (SUELO_C, np.ones(SUELO_C.shape[:2], bool)),
                           (PARED, np.ones(PARED.shape[:2], bool)), (SUELO, SUELO_M)], semilla=2)
LEJ_ALFA = np.maximum(LEJ_A, LEJ_F)
P_LEJ = paleta('lejano', [(LEJ, LEJ_ALFA > 0.5)], semilla=3)
# sprites de hardware: 4 parejas de 3 colores (240-255)
SPR = {241: 0x701028, 242: 0xFF6A3A, 243: 0xFFF0B0,     # bala enemiga
       245: 0x1A50D0, 246: 0x40E8FF, 247: 0xFFFFFF,     # disparo del jugador
       249: 0xC03010, 250: 0xFFD030, 251: 0xFFFFE0,     # chispas
       253: 0x0E5A20, 254: 0x8CFF40, 255: 0xF0FFD0}     # ácido
for i, v in SPR.items():
    PAL[i] = hexrgb(v)
PAL_FASE = PAL.copy()
P_JEFE = paleta('enemigos', [JEFE[k] for k in JEFE] + [JEFE['todo']] * 2, fijos=[(1, 1, 1), (0.03, 0.02, 0.05)], semilla=4)
PAL_JEFE = PAL.copy()
PAL[:] = PAL_FASE


# ------------------------------------------------------------------ a índices
def indices(rgb, m, grupo, pal_lab, trama=0.0, alfa_tramada=False):
    a, n = rango(grupo)
    q = cuantizar(rgb, pal_lab, trama) + a
    if alfa_tramada:
        m = m > bayer(*m.shape)
    elif m.dtype != bool:
        m = m > 0.5
    q[~m] = 0
    return q.astype(np.uint8)


print('cuantizar...')
I_NAVE = [[indices(c, m, 'jugador', P_JUG, 0.012) for c, m in fila] for fila in NAVE]
I_MOD = [indices(c, m, 'jugador', P_JUG, 0.012) for c, m in MODULO]
I_BOCA = [indices(c, a, 'jugador', P_JUG, 0.03, True) for c, a in RAYO_BOCA]
I_CUERPO = [indices(c, a, 'jugador', P_JUG, 0.03, True) for c, a in RAYO_CUERPO]
I_PUNTA = [indices(c, a, 'jugador', P_JUG, 0.03, True) for c, a in RAYO_PUNTA]
I_EXP = [indices(c, a, 'jugador', P_JUG, 0.03, True) for c, a in EXPLO]
I_EXPP = [indices(c, a, 'jugador', P_JUG, 0.03, True) for c, a in EXPLO_P]
I_VELO = [indices(c, m, 'enemigos', P_ENE, 0.012) for c, m in VELO]
I_ERIZO = [indices(c, m, 'enemigos', P_ENE, 0.012) for c, m in ERIZO]
I_LARVA = [indices(c, m, 'enemigos', P_ENE, 0.012) for c, m in LARVA]
I_GALEON = [indices(c, m, 'enemigos', P_ENE, 0.012) for c, m in GALEON]
I_JEFE = {k: indices(c, m, 'enemigos', P_JEFE, 0.012) for k, (c, m) in JEFE.items()}
uno = lambda s: np.ones(s.shape[:2], bool)
I_TECHO = indices(TECHO_C, uno(TECHO_C), 'cueva', P_CUEVA, 0.022)
I_SUELO = indices(SUELO_C, uno(SUELO_C), 'cueva', P_CUEVA, 0.022)
I_SUELO_ABIERTO = indices(SUELO, SUELO_M, 'cueva', P_CUEVA, 0.022)
I_PARED = indices(PARED, uno(PARED), 'cueva', P_CUEVA, 0.022)
I_LEJ = indices(LEJ, np.where(LEJ_A > 0.5, 1.0, LEJ_F * 0.999), 'lejano', P_LEJ, 0.03, True)


def sprite(fn, n):
    # fn devuelve 0..3; la pareja usa base+1..base+3
    return [fn(f) for f in range(n)]


def a_pareja(s, base):
    return np.where(s > 0, s + base, 0).astype(np.uint8)


I_BALA = [a_pareja(s, 240) for s in sprite(efectos.bala_enemiga, 4)]
I_DISP = [a_pareja(s, 244) for s in sprite(efectos.disparo_jugador, 2)]
I_CHISPA = [a_pareja(s, 248) for s in sprite(efectos.chispa, 4)]
I_ACIDO = [a_pareja(s, 252) for s in sprite(efectos.acido, 4)]
HUD = marcador.franja()


# ------------------------------------------------------------------ tiles y mapas
def trocear(img):
    h, w = img.shape
    return [img[y:y + 16, x:x + 16] for y in range(0, h, 16) for x in range(0, w, 16)], w // 16, h // 16


class Tileset:
    def __init__(self):
        self.tiles, self.clave = [], {}

    def meter(self, t):
        k = t.tobytes()
        if k not in self.clave:
            self.tiles.append(t)
            self.clave[k] = len(self.tiles)        # 1 = el primero (0 es vacío en FMAP)
        return self.clave[k]

    def tira(self, img):
        ts, cw, ch = trocear(img)
        return np.array([self.meter(t) for t in ts], np.uint16).reshape(ch, cw)


TS = Tileset()
M_TECHO = TS.tira(I_TECHO)
M_PARED = TS.tira(I_PARED)
M_SUELO = TS.tira(I_SUELO)
M_SUELO_AB = TS.tira(I_SUELO_ABIERTO)
TS_LEJ = Tileset()
M_LEJ = TS_LEJ.tira(I_LEJ)


def mapa_cueva(columnas=64):
    m = np.zeros((15, columnas), np.uint16)
    for cx in range(columnas):
        m[0:5, cx] = M_TECHO[:, cx % 16]
        for cy in range(5, 10):
            m[cy, cx] = M_PARED[(cy * 16 % 128) // 16, cx % 8]
        m[10:15, cx] = M_SUELO[:, cx % 16]
    return m


def mapa_abierto(columnas=64):
    m = np.zeros((15, columnas), np.uint16)
    for cx in range(columnas):
        m[10:15, cx] = M_SUELO_AB[:, cx % 16]
    return m


MAPA_CUEVA = mapa_cueva()
MAPA_ABIERTO = mapa_abierto()


# ------------------------------------------------------------------ pantallas
class Pantalla:
    def __init__(self, pal):
        self.idx = np.zeros((256, 320), np.uint8)
        self.pal = pal.copy()

    def pon(self, s, x, y, opaco=False):
        h, w = s.shape
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(320, x + w), min(256, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        src = s[y0 - y:y1 - y, x0 - x:x1 - x]
        dst = self.idx[y0:y1, x0:x1]
        if opaco:
            dst[:] = src
        else:
            dst[src > 0] = src[src > 0]

    def rgb(self):
        out = self.pal[self.idx]
        cero = self.idx == 0
        out[cero] = np.broadcast_to(COPPER0[:, None, :], (256, 320, 3))[cero]
        return out

    def guardar(self, nombre):
        im = Image.fromarray(self.rgb())
        im.resize((960, 768), Image.NEAREST).save(os.path.join(MAQ, nombre + '.png'))
        im.save(os.path.join(ARTE, 'maqueta_' + nombre.split('_')[-1] + '.png'))
        usados = np.unique(self.idx)
        print(nombre, 'colores de la paleta en uso:', len(usados))


def tiles_cueva(p, scroll):
    for cy in range(15):
        for k in range(21):
            wx = scroll + k * 16
            cx = (wx // 16) % MAPA_CUEVA.shape[1]
            x = k * 16 - (scroll % 16)
            t = MAPA_CUEVA[cy, cx]
            p.pon(TS.tiles[t - 1], x, 16 + cy * 16, opaco=True)


def rayo(p, x0, x1, y, f):
    """El rayo cargado de x0 a x1 con su eje en y (fotograma f)."""
    b, c, t = I_BOCA[f], I_CUERPO[f], I_PUNTA[f]
    x = x0 + 22
    while x < x1 - 30:
        p.pon(c, x, y - c.shape[0] // 2)
        x += c.shape[1]
    p.pon(t, x1 - 30, y - t.shape[0] // 2)
    p.pon(b, x0, y - b.shape[0] // 2)


def maqueta_rayo():
    p = Pantalla(PAL_FASE)
    tiles_cueva(p, 37)
    # larvas por el suelo y una fila de velos que atraviesa el rayo
    p.pon(I_LARVA[1], 30, 186)
    p.pon(I_LARVA[3], 236, 194)
    nx, ny = 28, 116
    rayo(p, nx + 62, 300, ny + 13, 1)
    ys = [118, 104, 128, 96, 122]
    for k, x in enumerate((150, 186, 220, 252, 286)):
        p.pon(I_VELO[(k * 2) % 6], x, ys[k] - 4)
    p.pon(I_ERIZO[2], 270, 56)
    p.pon(I_EXPP[1], 168, 104)
    p.pon(I_EXPP[3], 238, 98)
    p.pon(I_NAVE[2][1], nx, ny)
    p.pon(I_MOD[2], nx + 50, ny - 1)
    for (x, y, f) in ((182, 120, 0), (250, 110, 2), (200, 140, 1), (229, 128, 3), (300, 133, 1)):
        p.pon(I_CHISPA[f], x, y)
    for k, (x, y) in enumerate(((140, 70), (126, 84), (112, 98), (262, 168), (248, 172), (234, 176), (210, 60))):
        p.pon(I_BALA[k % 4], x, y)
    p.pon(I_ACIDO[1], 70, 180)
    p.pon(I_ACIDO[2], 80, 170)
    p.pon(HUD, 0, 0, opaco=True)
    p.guardar('recreativa_arte_rayo')
    return p


def maqueta_explosion():
    p = Pantalla(PAL_FASE)
    # cielo: color 0 (degradado del copper); fondo lejano en su franja (líneas 80-175, a 1/4 de velocidad)
    sc = 141
    for k in range(21):
        for cy in range(M_LEJ.shape[0]):
            cx = ((sc // 4) // 16 + k) % 16
            t = M_LEJ[cy, cx]
            p.pon(TS_LEJ.tiles[t - 1], k * 16 - (sc // 4) % 16, 80 + cy * 16)
    for k in range(21):
        for cy in range(10, 15):
            cx = (sc // 16 + k) % MAPA_ABIERTO.shape[1]
            t = MAPA_ABIERTO[cy, cx]
            if t:
                p.pon(TS.tiles[t - 1], k * 16 - sc % 16, 16 + cy * 16)
    p.pon(I_GALEON[1], 196, 60)
    p.pon(I_EXP[2], 150, 96)
    p.pon(I_EXP[4], 186, 80)
    p.pon(I_EXP[1], 210, 112)
    p.pon(I_EXPP[2], 250, 70)
    for k, (x, y) in enumerate(((120, 150), (280, 140), (300, 40), (170, 178))):
        p.pon(I_ERIZO[(k * 3) % 8], x, y)
    for k, (x, y) in enumerate(((268, 132), (252, 128), (236, 124), (130, 60), (118, 66), (106, 72))):
        p.pon(I_BALA[k % 4], x, y)
    nx, ny = 46, 140
    p.pon(I_NAVE[1][2], nx, ny)
    p.pon(I_MOD[5], nx + 64, ny - 22)
    for k in range(5):
        p.pon(I_DISP[k % 2], nx + 64 + k * 24, ny + 10)
        p.pon(I_DISP[(k + 1) % 2], nx + 92 + k * 22, ny - 18)
    for (x, y, f) in ((170, 90, 0), (230, 100, 1), (150, 140, 2), (240, 150, 0), (190, 70, 3), (260, 90, 2)):
        p.pon(I_CHISPA[f], x, y)
    p.pon(HUD, 0, 0, opaco=True)
    p.guardar('recreativa_arte_explosion')
    return p


JEFE_X, JEFE_Y = 150, 66


def jefe_en(p, x, y, f=2, abre=1):
    p.pon(I_JEFE['cuerpo'], x, y)
    p.pon(I_JEFE['corazon_%d' % f], x, y)
    p.pon(I_JEFE['mandibula_arriba_%d' % abre], x, y)
    p.pon(I_JEFE['mandibula_abajo_%d' % abre], x, y)


def maqueta_jefe():
    p = Pantalla(PAL_JEFE)
    tiles_cueva(p, 200)
    # tentáculo: vértebras en curva que salen de abajo del jefe, con la garra
    for k in range(9):
        x = JEFE_X + 70 - k * 11
        y = JEFE_Y + 120 + int(10 * np.sin(k * 0.7)) - k * 2
        p.pon(I_JEFE['tentaculo'], x, y)
    p.pon(I_JEFE['garra'], JEFE_X + 70 - 9 * 11 - 14, JEFE_Y + 120 + int(10 * np.sin(9 * 0.7)) - 18 - 4)
    jefe_en(p, JEFE_X, JEFE_Y)
    # abanico de balas desde el ojo
    ox, oy = JEFE_X + 46, JEFE_Y + 70
    for k in range(9):
        ang = np.radians(150 + k * 7.5)
        for d in (28, 58):
            p.pon(I_BALA[(k + d) % 4], int(ox + np.cos(ang) * d * 1.6), int(oy + np.sin(ang) * d * 1.6))
    nx, ny = 40, 132
    p.pon(I_NAVE[3][0], nx, ny)
    p.pon(I_MOD[1], nx + 52, ny + 2)
    for k in range(4):
        p.pon(I_DISP[k % 2], nx + 80 + k * 26, ny + 12)
    p.pon(I_EXPP[0], ox - 30, oy - 12)
    p.pon(HUD, 0, 0, opaco=True)
    p.guardar('recreativa_arte_jefe')
    return p


print('maquetas...')
maqueta_rayo()
maqueta_explosion()
maqueta_jefe()


# ------------------------------------------------------------------ ficheros para el Amiga
def tira(fotos):
    h = max(f.shape[0] for f in fotos)
    w = max(f.shape[1] for f in fotos)
    out = np.zeros((h, w * len(fotos)), np.uint8)
    for i, f in enumerate(fotos):
        out[:f.shape[0], i * w:i * w + f.shape[1]] = f
    return out, w


def guarda(nombre, fotos, pal, velocidad=4, agarre=(0, 0)):
    img, w = tira(fotos)
    escribir_ilbm(os.path.join(ARTE, nombre + '.iff'), img, pal, w, velocidad, agarre)
    guardar_png(os.path.join(ARTE, nombre + '.png'), img, pal)
    return img


def recorte(img):
    ys, xs = np.nonzero(img)
    return img[ys.min():ys.max() + 1, xs.min():xs.max() + 1], int(xs.min()), int(ys.min())


print('ficheros...')
guarda('nave', [f for fila in I_NAVE for f in fila], PAL_FASE, 3)
guarda('modulo', I_MOD, PAL_FASE, 4)
guarda('velo', I_VELO, PAL_FASE, 5)
guarda('erizo', I_ERIZO, PAL_FASE, 3)
guarda('larva', I_LARVA, PAL_FASE, 6)
guarda('galeon', I_GALEON, PAL_FASE, 6)
guarda('rayo_boca', I_BOCA, PAL_FASE, 2)
guarda('rayo_cuerpo', I_CUERPO, PAL_FASE, 2)
guarda('rayo_punta', I_PUNTA, PAL_FASE, 2)
guarda('explosion', I_EXP, PAL_FASE, 3)
guarda('explosion_pequena', I_EXPP, PAL_FASE, 3)
guarda('balas', [np.pad(s, ((0, 8 - s.shape[0]), (0, 16 - s.shape[1]))) for s in
                 I_BALA + I_DISP[:1] + [np.pad(I_DISP[1][:, :], ((0, 0), (0, 0)))] + I_CHISPA + I_ACIDO], PAL_FASE, 3)
lineas = ['# piezas del jefe: posición de cada una dentro del encuadre de 176x140 (x y)']
for k, img in I_JEFE.items():
    if k == 'todo':
        continue
    r, x, y = recorte(img)
    escribir_ilbm(os.path.join(ARTE, 'jefe_%s.iff' % k), r, PAL_JEFE, r.shape[1], 4, (x, y))
    guardar_png(os.path.join(ARTE, 'jefe_%s.png' % k), r, PAL_JEFE)
    lineas.append('%s %d %d %d %d' % (k, x, y, r.shape[1], r.shape[0]))
open(os.path.join(ARTE, 'jefe.txt'), 'w').write('\n'.join(lineas) + '\n')
guardar_png(os.path.join(ARTE, 'jefe_todo.png'), I_JEFE['todo'], PAL_JEFE)
tiles = np.concatenate(TS.tiles, 1)
escribir_ilbm(os.path.join(ARTE, 'tiles_cueva.iff'), tiles, PAL_FASE, 16, 0)
guardar_png(os.path.join(ARTE, 'tiles_cueva.png'), tiles, PAL_FASE)
tl = np.concatenate(TS_LEJ.tiles, 1)
escribir_ilbm(os.path.join(ARTE, 'tiles_lejano.iff'), tl, PAL_FASE, 16, 0)
guardar_png(os.path.join(ARTE, 'tiles_lejano.png'), tl, PAL_FASE)
escribir_fmap(os.path.join(ARTE, 'cueva.fmap'), MAPA_CUEVA, 'tiles_cueva.iff', 16, 'cueva')
escribir_fmap(os.path.join(ARTE, 'abierto.fmap'), MAPA_ABIERTO, 'tiles_cueva.iff', 16, 'suelo')
escribir_fmap(os.path.join(ARTE, 'lejano.fmap'), M_LEJ, 'tiles_lejano.iff', 16, 'lejano')
escribir_ilbm(os.path.join(ARTE, 'marcador.iff'), HUD, PAL_FASE)
guardar_png(os.path.join(ARTE, 'marcador.png'), HUD, PAL_FASE)
with open(os.path.join(ARTE, 'paleta.txt'), 'w') as f:
    f.write('# Plasma Requiem: paleta AGA de la fase 1 (256 colores de 24 bits). Reparto:\n')
    for g, (a, n, que) in REPARTO.items():
        f.write('#   %3d-%3d  %s\n' % (a, a + n - 1, que))
    f.write('# índice RRGGBB (fase) RRGGBB (con el jefe, solo cambia 192-239)\n')
    for i in range(256):
        f.write('%3d %02X%02X%02X %02X%02X%02X\n' % (i, *PAL_FASE[i], *PAL_JEFE[i]))
    f.write('# copper: color 0 por línea (y RRGGBB)\n')
    for y in range(256):
        f.write('c%3d %02X%02X%02X\n' % (y, *COPPER0[y]))
print('tiles de la cueva:', len(TS.tiles), ' del fondo lejano:', len(TS_LEJ.tiles))


# ------------------------------------------------------------------ hoja con todas las piezas
def a_rgb(img, pal, fondo=(18, 12, 28)):
    out = pal[img].copy()
    out[img == 0] = fondo
    return out


def rotulo(s):
    t = marcador.texto(s.upper(), degradado=marcador.AMBAR)
    return t


class Hoja:
    def __init__(self, ancho=640):
        self.ancho = ancho
        self.filas = []

    def fila(self, titulo, imgs, pal, sep=4):
        self.filas.append((titulo, imgs, pal, sep))

    def pinta(self):
        bloques = []
        for titulo, imgs, pal, sep in self.filas:
            x = y = alto = 0
            pos = []
            for im in imgs:
                h, w = im.shape[:2]
                if x + w > self.ancho - 8 and x > 0:
                    x = 0
                    y += alto + sep
                    alto = 0
                pos.append((x, y))
                x += w + sep
                alto = max(alto, h)
            H = y + alto + 14
            b = np.zeros((H, self.ancho, 3), np.uint8)
            b[:] = (10, 6, 18)
            t = rotulo(titulo)
            tr = a_rgb(t, PAL_FASE, (10, 6, 18))
            b[1:1 + tr.shape[0], 8:8 + tr.shape[1]] = tr
            for im, (x, y) in zip(imgs, pos):
                r = im if im.ndim == 3 else a_rgb(im, pal)
                b[12 + y:12 + y + r.shape[0], 8 + x:8 + x + r.shape[1]] = r
            bloques.append(b)
            bloques.append(np.full((6, self.ancho, 3), (10, 6, 18), np.uint8))
        return np.concatenate(bloques, 0)


print('hoja...')
H = Hoja(640)
lg = marcador.logo('PLASMA REQUIEM', 4)
lgi = (lg[..., :3] * 255).astype(np.uint8)
lgi[lg[..., 3] == 0] = (18, 12, 28)
H.fila('Plasma Requiem: el arte de la fase 1', [lgi], PAL_FASE)
H.fila('La nave, de horquilla: 5 inclinaciones x 3 llamas', [f for fila in I_NAVE for f in fila], PAL_FASE)
H.fila('Lua, el modulo que se acopla', I_MOD, PAL_FASE)
H.fila('Velo', I_VELO, PAL_FASE)
H.fila('Erizo', I_ERIZO, PAL_FASE)
H.fila('Larva', I_LARVA, PAL_FASE)
H.fila('Galeon', I_GALEON, PAL_FASE)
H.fila('La Matriz, el jefe: entera y por piezas', [I_JEFE['todo']] + [recorte(I_JEFE[k])[0] for k in
       ('cuerpo', 'corazon_0', 'corazon_1', 'corazon_2', 'mandibula_arriba_1', 'mandibula_abajo_1', 'tentaculo', 'garra')], PAL_JEFE)
H.fila('Rayo cargado: boca, tramo y punta', I_BOCA + I_CUERPO + I_PUNTA, PAL_FASE)
H.fila('Explosiones', I_EXP + I_EXPP, PAL_FASE)
H.fila('Sprites de hardware: balas, disparo, chispas, acido', [np.kron(s, np.ones((2, 2), np.uint8)) for s in
       I_BALA + I_DISP + I_CHISPA + I_ACIDO], PAL_FASE)
H.fila('Tiles de la cueva: %d de 16x16' % len(TS.tiles), [np.concatenate([np.concatenate(TS.tiles[i:i + 38] + [np.zeros((16, 16), np.uint8)] * (38 - len(TS.tiles[i:i + 38])), 1)
       for i in range(0, len(TS.tiles), 38)], 0)], PAL_FASE)
H.fila('Fondo lejano: %d tiles' % len(TS_LEJ.tiles), [np.concatenate([np.concatenate(TS_LEJ.tiles[i:i + 38] + [np.zeros((16, 16), np.uint8)] * (38 - len(TS_LEJ.tiles[i:i + 38])), 1)
       for i in range(0, len(TS_LEJ.tiles), 38)], 0)], PAL_FASE)
H.fila('Marcador', [HUD], PAL_FASE)
pal_img = np.kron(np.arange(256, dtype=np.uint8).reshape(8, 32), np.ones((10, 18), np.uint8))
pal_rgb = PAL_FASE[pal_img]
H.fila('Paleta AGA de la fase, 32 colores por fila', [pal_rgb], PAL_FASE)
hoja = H.pinta()
Image.fromarray(hoja).resize((hoja.shape[1] * 3, hoja.shape[0] * 3), Image.NEAREST).save(os.path.join(MAQ, 'recreativa_arte_hoja.png'))
Image.fromarray(hoja).save(os.path.join(ARTE, 'hoja.png'))
print('hecho')
