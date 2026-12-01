"""Plasma Requiem: efectos calculados con numpy (rayo cargado, explosiones, balas de sprite de hardware).

Devuelven color en coma flotante y alfa 0..1; al pasarlos a la paleta el alfa se trama (un píxel sí y otro no en
los bordes del halo), que es como se hacía la transparencia sin mezcla en el Amiga.
"""
import math
import numpy as np
from comun import ruido_fbm, desenfocar

BLANCO = np.array([1.0, 1.0, 1.0])
CIAN = np.array([0.35, 0.95, 1.0])
AZUL = np.array([0.1, 0.45, 1.0])
VIOLETA = np.array([0.35, 0.15, 0.9])


def _rampa(t, paradas):
    """Color por tramos: paradas = [(t, rgb), ...] crecientes."""
    t = np.clip(t, 0, 1)
    out = np.zeros(t.shape + (3,))
    for (t0, c0), (t1, c1) in zip(paradas[:-1], paradas[1:]):
        m = (t >= t0) & (t <= t1)
        f = ((t - t0) / max(t1 - t0, 1e-6))[m][:, None]
        out[m] = np.asarray(c0) * (1 - f) + np.asarray(c1) * f
    return out


def _rayo_perfil(dy, x, fase, P, grosor=1.0):
    """Intensidad del rayo a distancia dy del eje (px), periódica en x con periodo P."""
    k = 2 * math.pi / P
    onda = 1 + 0.12 * np.sin(k * 2 * x + fase) + 0.08 * np.sin(k * 5 * x - fase * 2)
    nucleo = np.exp(-(dy / (4.2 * grosor * onda)) ** 2)
    interior = np.exp(-(dy / (10.5 * grosor * onda)) ** 2)
    halo = np.exp(-(dy / (14.0 * grosor)) ** 2)
    # hebras de plasma que se trenzan alrededor del eje
    hebras = np.zeros_like(dy)
    for j, (a, f) in enumerate(((6.0, 3), (9.0, 2), (4.0, 5))):
        yc = a * grosor * np.sin(k * f * x + fase * (1 + j) + j * 2.1)
        hebras = np.maximum(hebras, np.exp(-((dy - yc) / 1.1) ** 2) * (0.75 - 0.15 * j))
    return nucleo, interior, halo, hebras


def rayo_cuerpo(fase, largo=64, alto=40):
    """Tramo del rayo que se repite: periódico en x (los tramos casan uno tras otro)."""
    y, x = np.mgrid[0:alto, 0:largo].astype(np.float64)
    dy = y - (alto - 1) / 2
    nu, inn, ha, he = _rayo_perfil(dy, x, fase, largo)
    i = np.clip(nu * 1.0 + inn * 0.55 + he * 0.6, 0, 1)
    col = _rampa(i, [(0, AZUL * 0.8), (0.2, AZUL), (0.45, CIAN), (0.8, [0.8, 1, 1]), (1, BLANCO)])
    alfa = np.clip(np.maximum(i * 1.6, ha * 0.85), 0, 1)
    col = np.where((ha > i * 1.5)[..., None], AZUL * 0.7 + CIAN * 0.2, col)
    return col, alfa


def rayo_punta(fase, lado=48):
    """La cabeza del rayo: bola de plasma con picos."""
    y, x = np.mgrid[0:lado, 0:lado].astype(np.float64)
    cx, cy = lado * 0.42, (lado - 1) / 2
    dx, dy = x - cx, y - cy
    r = np.hypot(dx, dy)
    a = np.arctan2(dy, dx)
    pico = 1 + 0.25 * np.maximum(0, np.cos(a * 7 + fase * 2)) ** 6 + 0.18 * np.maximum(0, np.cos(a * 11 - fase * 3)) ** 8
    rr = r / pico
    i = np.exp(-(rr / 7.0) ** 2) * 1.2 + np.exp(-(rr / 14.0) ** 2) * 0.5
    # lo que entra por la izquierda: el rayo que llega
    nu, inn, ha, he = _rayo_perfil(dy, x, fase, 64)
    cola = (x < cx) * np.clip(nu + inn * 0.55 + he * 0.6, 0, 1)
    i = np.maximum(i, cola)
    col = _rampa(np.clip(i, 0, 1), [(0, VIOLETA * 0.6), (0.25, AZUL), (0.55, CIAN), (0.85, [0.8, 1, 1]), (1, BLANCO)])
    halo = np.exp(-(rr / 20.0) ** 2) * (1 + 0.3 * np.cos(a * 5 + fase))
    halo = np.maximum(halo, (x < cx) * np.exp(-(dy / 15.0) ** 2))
    alfa = np.clip(np.maximum(i * 1.5, halo * 0.95), 0, 1)
    col = np.where((halo > i)[..., None], AZUL * 0.55 + VIOLETA * 0.3, col)
    return col, alfa


def rayo_boca(fase, ancho=32, alto=48):
    """El fogonazo en la punta de la nave: estrella de rayos blanca y cian."""
    y, x = np.mgrid[0:alto, 0:ancho].astype(np.float64)
    cx, cy = 10, (alto - 1) / 2
    dx, dy = x - cx, y - cy
    r = np.hypot(dx, dy) + 1e-6
    a = np.arctan2(dy, dx)
    rayos = np.maximum(0, np.cos(a * 6 + fase * 1.7)) ** 18 * np.exp(-r / 16)
    rayos += np.maximum(0, np.cos(a * 4 - fase)) ** 30 * np.exp(-r / 22) * 0.8
    bola = np.exp(-(r / (6 + 1.5 * math.sin(fase))) ** 2) * 1.3
    nu, inn, ha, he = _rayo_perfil(dy, x, fase, 64)
    cuerpo = (x > cx) * np.clip(nu + inn * 0.55 + he * 0.6, 0, 1)
    i = np.clip(bola + rayos * 1.4 + cuerpo, 0, 1)
    col = _rampa(i, [(0, VIOLETA * 0.6), (0.25, AZUL), (0.55, CIAN), (0.85, [0.8, 1, 1]), (1, BLANCO)])
    halo = np.exp(-(r / 13) ** 2) + (x > cx) * np.exp(-(dy / 15.0) ** 2)
    alfa = np.clip(np.maximum(i * 1.6, halo * 0.9), 0, 1)
    col = np.where((halo * 0.9 > i * 1.6)[..., None], AZUL * 0.55 + VIOLETA * 0.3, col)
    return col, alfa


FUEGO = [(0.0, [0.1, 0.03, 0.12]), (0.18, [0.32, 0.06, 0.2]), (0.35, [0.75, 0.1, 0.08]), (0.55, [1.0, 0.42, 0.05]),
         (0.75, [1.0, 0.8, 0.25]), (0.9, [1.0, 0.97, 0.75]), (1.0, [1, 1, 1])]


def explosion(t, lado=64, semilla=3, chispas=26):
    """Fotograma de explosión en t (0..1): bola de fuego con turbulencia, onda de choque y chispas."""
    y, x = np.mgrid[0:lado, 0:lado].astype(np.float64)
    c = (lado - 1) / 2
    dx, dy = x - c, y - c
    r = np.hypot(dx, dy)
    a = np.arctan2(dy, dx)
    esc = lado / 64
    R = (6 + 22 * t ** 0.55) * esc
    n1 = ruido_fbm(lado, lado, 2.6, semilla)
    n2 = ruido_fbm(lado, lado, 2.2, semilla + 1)
    n = n1 * (1 - t) + n2 * t
    turb = (n - 0.5) * 0.9
    dens = np.clip(1 - r / (R * (1 + turb)), 0, 1)
    # al avanzar, el centro se vacía en humo y la bola se rompe en jirones
    hueco = np.clip((t - 0.45) * 2, 0, 1)
    dens = dens * (1 - hueco * np.exp(-(r / (R * 0.55)) ** 2)) * (1 - hueco * 0.5 * (n < 0.45))
    calor = np.clip(dens * (1.35 - 1.1 * t) + (n - 0.5) * 0.3, 0, 1)
    col = _rampa(calor, FUEGO)
    alfa = np.clip(dens * 2.2, 0, 1)
    # onda de choque (los primeros fotogramas)
    if t < 0.5:
        ro = (8 + 46 * t) * esc
        onda = np.exp(-((r - ro) / (1.4 * esc)) ** 2) * (1 - t * 2)
        m = onda > 0.35
        col[m & (alfa < 0.6)] = [0.75, 0.9, 1.0]
        alfa = np.maximum(alfa, (onda > 0.35) * 1.0)
    # chispas: trazos rectos desde el centro
    rng = np.random.default_rng(semilla + 7)
    if t < 0.85:
        for _ in range(chispas):
            ang = rng.random() * 2 * math.pi
            v = (0.6 + rng.random() * 0.6) * lado * 0.5
            r1 = v * min(1, t * 1.6 + 0.15)
            r0 = max(0, r1 - (4 + 8 * (1 - t)) * esc)
            for s in np.linspace(r0, r1, 12):
                px, py = int(round(c + math.cos(ang) * s)), int(round(c + math.sin(ang) * s))
                if 0 <= px < lado and 0 <= py < lado:
                    k = (s - r0) / max(r1 - r0, 1e-6)
                    col[py, px] = [1.0, 0.85 + 0.15 * k, 0.4 + 0.6 * k]
                    alfa[py, px] = 1.0
    return col, alfa


# ------------------------------------------------------------------ balas (sprites de hardware: 3 colores + transparente)
def _disco(lado, r, c=None):
    y, x = np.mgrid[0:lado, 0:lado].astype(np.float64)
    c = (lado - 1) / 2 if c is None else c
    return np.hypot(x - c, y - c) <= r


def bala_enemiga(f):
    """8x8, 4 fotogramas: bola rosa-naranja que late. Índices 0..3 (0 transparente)."""
    late = [3.6, 3.9, 3.6, 3.3][f]
    out = np.zeros((8, 8), np.uint8)
    out[_disco(8, late)] = 1
    out[_disco(8, late - 1.1)] = 2
    out[_disco(8, late - 2.4, 3.0)] = 3
    return out


def disparo_jugador(f):
    """16x6, 2 fotogramas: saeta cian."""
    out = np.zeros((6, 16), np.uint8)
    out[1:5, 2:15] = 1
    out[2:4, 0:16] = 2
    out[2:4, 6 + f * 2:15] = 3
    out[1, 13:15] = 2
    out[4, 13:15] = 2
    return out


def chispa(f):
    """8x8, 4 fotogramas: estrella que se encoge."""
    out = np.zeros((8, 8), np.uint8)
    largo = [3, 4, 3, 2][f]
    for d in range(-largo, largo + 1):
        out[3 + d if 0 <= 3 + d < 8 else 3, 3] = 1
        out[3, 3 + d if 0 <= 3 + d < 8 else 3] = 1
    if f < 3:
        for d in (-1, 1):
            out[3 + d, 3 + d] = 1
            out[3 + d, 3 - d] = 1
    out[2:5, 3] = np.maximum(out[2:5, 3], 2)
    out[3, 2:5] = np.maximum(out[3, 2:5], 2)
    out[3, 3] = 3
    return out


def acido(f):
    """8x8, 4 fotogramas: gota verde (la escupe la larva)."""
    out = np.zeros((8, 8), np.uint8)
    out[_disco(8, 3.2 + 0.3 * (f % 2))] = 1
    out[_disco(8, 2.0)] = 2
    out[2:4, 2:4] = 3
    return out
