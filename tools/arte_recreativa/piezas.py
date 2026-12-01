"""Plasma Requiem: los render de Blender pasados a píxel (tamaño final, máscara de 1 bit, nitidez)."""
import os
import numpy as np
from PIL import Image
from comun import reducir, desenfocar

SOBRE = {'nave': 8, 'modulo': 8, 'polilla': 8, 'erizo': 8, 'larva': 8, 'galeon': 6, 'jefe': 5,
         'jefe_tentaculo': 8, 'jefe_garra': 8}


def sobremuestreo(nombre):
    for k in sorted(SOBRE, key=len, reverse=True):
        if nombre.startswith(k):
            return SOBRE[k]
    return 8


def cargar(carpeta, nombre, umbral=0.42, nitidez=0.6, contraste=1.08):
    """Devuelve (rgb float h x w x 3, máscara bool) al tamaño final."""
    k = sobremuestreo(nombre)
    im = np.asarray(Image.open(os.path.join(carpeta, nombre + '.png')).convert('RGBA'), np.float64) / 255
    a = im[..., 3:4]
    pm = im[..., :3] * a
    a2 = reducir(a, k)
    c2 = reducir(pm, k) / np.maximum(a2, 1e-4)
    # nitidez: máscara de desenfoque sobre lo reducido
    bl = np.stack([desenfocar(c2[..., i], 1, False) for i in range(3)], -1)
    c2 = np.clip(c2 + (c2 - bl) * nitidez, 0, 1)
    c2 = np.clip((c2 - 0.5) * contraste + 0.5, 0, 1)
    m = a2[..., 0] > umbral
    # borde: los píxeles del contorno, un poco más oscuros (se leen mejor sobre el fondo cargado)
    v = m.copy()
    vec = np.zeros_like(m)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        vec |= ~np.roll(np.roll(m, dy, 0), dx, 1)
    borde = m & vec
    c2[borde] *= 0.72
    return c2, m
