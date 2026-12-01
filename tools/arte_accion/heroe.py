# El protagonista (armadura con cañón en el brazo) y un enemigo, con sus ciclos de animación.
import math, sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from pix import Spr, rgba, RI

W, H, SUELO = 48, 48, 46


def pierna(cad, ang, dobla, largo=(8.5, 8.5)):
    rx, ry = cad
    rod = (rx + largo[0] * math.sin(ang), ry + largo[0] * math.cos(ang))
    a2 = ang - dobla
    tob = (rod[0] + largo[1] * math.sin(a2), rod[1] + largo[1] * math.cos(a2))
    return rod, tob


def dibuja_pierna(s, cad, rod, tob, punta, detras):
    sg = -0.35 if detras else 0.0
    s.capsula(cad, rod, 3.6, 3.0, 'suit', sg)
    s.capsula(rod, tob, 3.0, 2.6, 'arm', sg)
    s.elipse(rod[0] + 0.6, rod[1], 2.4, 2.2, 'acc', sg)            # rodillera
    # bota: del tobillo hacia delante, inclinada con la pisada
    pie = (tob[0] + 4.2 * math.cos(punta), tob[1] + 4.2 * math.sin(punta))
    s.capsula((tob[0] - 0.5, tob[1] + 0.3), pie, 3.0, 2.2, 'arm', sg - 0.1)
    s.capsula((tob[0] - 1.5, tob[1] + 2.4), (pie[0] + 0.5, pie[1] + 2.0), 1.0, 1.0, 'gun', sg)   # suela


def heroe(estado, f):
    s = Spr(W, H)
    if estado == 'corre':
        n = 12
        ph = 2 * math.pi * f / n
        piernas = []
        for k, desf in ((0, 0.0), (1, math.pi)):
            p = ph + desf
            ang = 0.55 * math.sin(p) + 0.08
            dobla = 0.25 + 1.0 * max(0.0, math.cos(p)) ** 1.3
            punta = 0.35 * math.sin(p - 0.6)
            piernas.append((ang, dobla, punta))
        incl = 0.16
        brazo = 0.18 * math.sin(ph)
        bote = 0.0
    elif estado == 'quieto':
        n = 8
        ph = 2 * math.pi * f / n
        piernas = [(0.22, 0.25, 0.0), (-0.12, 0.15, 0.0)]
        incl = 0.03
        brazo = 0.0
        bote = 0.6 * (1 - math.cos(ph)) / 2
    else:   # salta: 0-3 sube recogiendo, 4-5 cae estirando
        n = 6
        r = [0.6, 1.0, 1.0, 0.8, 0.3, 0.0][f]
        piernas = [(0.5 + 0.6 * r, 0.4 + 1.6 * r, 0.3), (-0.1 + 0.4 * r, 0.2 + 1.3 * r, 0.5)]
        incl = 0.1
        brazo = -0.15 * r
        bote = 0.0
    cad = [22.0, 27.0 + bote]
    # el pie más bajo toca el suelo (salvo al saltar)
    pos = [pierna(cad, a, d) for a, d, _ in piernas]
    if estado != 'salta':
        baja = max(t[1] for _, t in pos) + 3.4
        cad[1] += SUELO - baja
        pos = [pierna(cad, a, d) for a, d, _ in piernas]
    else:
        cad[1] -= 3
        pos = [pierna(cad, a, d) for a, d, _ in piernas]
    cx, cy = cad
    pecho = (cx + 9 * math.sin(incl) + 1, cy - 9.5 * math.cos(incl))
    hombro = (pecho[0] - 0.5, pecho[1] - 0.5)
    # orden: pierna de detrás, brazo de detrás, tronco, cabeza, pierna de delante, brazo de delante con el cañón
    (rod1, tob1), (rod0, tob0) = pos[1], pos[0]
    dibuja_pierna(s, (cx - 1, cy), rod1, tob1, piernas[1][2], True)
    codo_b = (hombro[0] - 2 + 3 * math.sin(-brazo), hombro[1] + 6)
    s.capsula((hombro[0] - 1.5, hombro[1]), codo_b, 2.6, 2.3, 'suit', -0.4)
    s.capsula(codo_b, (codo_b[0] + 5, codo_b[1] - 0.5), 2.3, 2.3, 'arm', -0.4)
    s.capsula((cx, cy + 0.5), pecho, 4.8, 6.4, 'suit')
    s.elipse(pecho[0] + 1.6, pecho[1] + 1.0, 6.6, 5.6, 'arm', 0.1)           # coraza
    s.capsula((pecho[0] - 2, pecho[1] + 5.5), (pecho[0] + 5.5, pecho[1] + 4.5), 1.0, 1.0, 'arm', -0.3)  # borde de la coraza
    s.elipse(pecho[0] + 4.6, pecho[1] + 1.6, 1.5, 1.3, 'vis', 0.3)          # luz del pecho
    s.capsula((cx - 4, cy + 0.5), (cx + 4.5, cy - 0.2), 2.0, 2.0, 'acc')   # cinturón
    s.elipse(cx + 0.5, cy + 0.3, 1.4, 1.4, 'gun', 0.4)                       # hebilla
    s.capsula((pecho[0] - 5.5, pecho[1] + 1), (pecho[0] - 5.0, pecho[1] + 7), 2.4, 2.0, 'gun', -0.2)  # mochila
    cab = (pecho[0] + 1.2, pecho[1] - 7.2 + 0.3 * math.sin(2 * math.pi * f / n) * (estado == 'corre'))
    s.elipse(cab[0], cab[1], 5.8, 5.5, 'arm', 0.05)                          # casco
    s.capsula((cab[0] - 4.5, cab[1] - 3.5), (cab[0] - 7.5, cab[1] - 5.5), 1.3, 0.6, 'acc')   # cresta
    s.elipse(cab[0] + 2.6, cab[1] + 0.8, 3.1, 1.7, 'vis', 0.15 + 0.15 * math.sin(2 * math.pi * f / n))  # visor
    s.px(cab[0] + 3, cab[1] + 0.2, 'vis', 4)
    dibuja_pierna(s, (cx + 1, cy), rod0, tob0, piernas[0][2], False)
    codo = (hombro[0] + 1.5, hombro[1] + 6.0 + 1.5 * brazo)
    mano = (codo[0] + 5.5, codo[1] - 0.8)
    s.capsula((hombro[0] - 1, hombro[1] + 1), codo, 2.8, 2.5, 'suit')
    s.capsula(codo, mano, 2.7, 2.5, 'arm')
    s.elipse(hombro[0] - 1.2, hombro[1] + 0.4, 4.2, 3.6, 'acc', 0.05)          # hombrera
    s.capsula((hombro[0] - 4, hombro[1] - 1.5), (hombro[0] + 1.5, hombro[1] - 2.6), 0.9, 0.9, 'acc', 0.4)  # filo de la hombrera
    s.capsula((mano[0] - 1, mano[1]), (mano[0] + 10, mano[1] - 0.4), 3.3, 2.6, 'gun')     # cañón
    s.capsula((mano[0] + 2, mano[1] + 1.6), (mano[0] + 8, mano[1] + 1.4), 0.7, 0.7, 'gun', -0.5)  # ranura
    s.capsula((mano[0] + 1, mano[1] - 2.6), (mano[0] + 6, mano[1] - 2.8), 1.1, 1.1, 'vis', 0.2)  # célula
    s.elipse(mano[0] + 10.2, mano[1] - 0.4, 1.4, 2.6, 'acc', 0.1)              # boca
    return s.acabar()


def bicho(f):
    """Escarabajo biomecánico de seis patas, paso en trípode (8 fotogramas)."""
    s = Spr(48, 32)
    ph = 2 * math.pi * f / 8
    bote = 0.5 * math.cos(2 * ph)
    cuerpo = (22, 15 + bote)
    def pata(base, desf, largo, detras):
        p = ph + desf
        sube = max(0.0, math.sin(p)) * 2.5
        pie = (base[0] + 4.5 * math.cos(p) + (base[0] - 22) * 0.35, 29 - sube)
        fuera = 1 if base[0] >= 22 else -1
        rod = (base[0] + fuera * 4 + 0.3 * (pie[0] - base[0]), base[1] - (8 if detras else 1.5) - sube * 0.5)
        sg = -0.45 if detras else 0.0
        g = 1.0 if detras else 0.8
        s.capsula(base, rod, 1.9 * g, 1.5 * g, 'pata', sg)
        s.capsula(rod, pie, 1.5 * g, 0.6, 'pata', sg)
        s.px(rod[0], rod[1] - 1, 'bio', 4 if not detras else 2)
    for bx, d in ((13, 0), (22, math.pi), (31, 0)):
        pata((bx, cuerpo[1] + 2), d + math.pi, 0, True)
    s.elipse(cuerpo[0] - 1, cuerpo[1] + 2, 13, 5, 'pata', -0.1)               # vientre
    s.elipse(cuerpo[0] - 2, cuerpo[1], 13, 8, 'bio', 0.05)                    # caparazón
    for i in range(3):                                                          # surcos entre placas
        x = cuerpo[0] - 8 + i * 6
        for y in range(int(cuerpo[1] - 6 + abs(i - 1)), int(cuerpo[1] + 4)):
            s.px(x + (y - cuerpo[1]) * 0.25, y, 'bio', 1)
    s.elipse(cuerpo[0] - 5, cuerpo[1] - 4, 4.5, 1.6, 'bio', 0.6, ang=-0.2)        # brillo
    for i in range(4):                                                          # púas del lomo
        x = cuerpo[0] - 10 + i * 5
        s.capsula((x, cuerpo[1] - 6 + abs(i - 1.5) * 0.8), (x - 2, cuerpo[1] - 10 + abs(i - 1.5)), 1.0, 0.4, 'bio', 0.4)
    s.elipse(cuerpo[0] + 12, cuerpo[1] + 2, 6, 5, 'bio', 0.0)                 # cabeza
    s.elipse(cuerpo[0] + 14, cuerpo[1] + 1, 1.8, 1.6, 'ojo', 0.3 + 0.2 * math.sin(ph * 2))
    s.elipse(cuerpo[0] + 11, cuerpo[1] + 0, 1.2, 1.1, 'ojo', 0.1)
    s.capsula((cuerpo[0] + 16, cuerpo[1] + 4), (cuerpo[0] + 20, cuerpo[1] + 7 + bote), 1.2, 0.5, 'pata')  # mandíbula
    for bx, d in ((14, math.pi), (23, 0), (32, math.pi)):
        pata((bx, cuerpo[1] + 3), d, 0, False)
    return s.acabar()


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    filas = [('quieto', 8), ('corre', 12), ('salta', 6)]
    ESC = 4
    hoja = Image.new('RGBA', (12 * W * ESC, (len(filas) * H + 32) * ESC), (14, 12, 26, 255))
    for r, (e, n) in enumerate(filas):
        for f in range(n):
            im = rgba(heroe(e, f))
            im.save(os.path.join(out, 'heroe_%s_%02d.png' % (e, f)))
            hoja.alpha_composite(im.resize((W * ESC, H * ESC), Image.NEAREST), (f * W * ESC, r * H * ESC))
    for f in range(8):
        im = rgba(bicho(f))
        im.save(os.path.join(out, 'bicho_%02d.png' % f))
        hoja.alpha_composite(im.resize((48 * ESC, 32 * ESC), Image.NEAREST), (f * 48 * ESC, 3 * H * ESC))
    hoja.save(os.path.join(out, 'hoja_personajes.png'))
