# Estilo serio: soldado de proporciones adultas con fusil pesado y un rastrero biomecánico.
import math, sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pix import Spr, rgba, RI

W, H, SUELO = 56, 64, 62
G = 0.18   # desgaste


def pierna(cad, ang, dobla, l1=11.5, l2=11.5):
    rod = (cad[0] + l1 * math.sin(ang), cad[1] + l1 * math.cos(ang))
    a2 = ang - dobla
    tob = (rod[0] + l2 * math.sin(a2), rod[1] + l2 * math.cos(a2))
    return rod, tob


def dibuja_pierna(s, cad, rod, tob, punta, detras):
    sg = -0.45 if detras else 0.0
    s.capsula(cad, rod, 3.9, 3.0, 'oliva', sg, grano=G)                      # muslo (tela)
    s.capsula((cad[0] + 0.8, cad[1] + 2), (rod[0] + 0.6, rod[1] - 2.5), 2.6, 2.0, 'acero', sg, grano=G)  # placa del muslo
    s.capsula(rod, tob, 3.1, 2.4, 'oliva', sg, grano=G)                      # espinilla
    s.capsula((rod[0] + 0.9, rod[1] + 1.5), (tob[0] + 0.7, tob[1] - 3), 2.2, 1.6, 'acero', sg + 0.05, grano=G)  # greba
    s.elipse(rod[0] + 1.0, rod[1] + 0.2, 2.3, 2.2, 'acero', sg + 0.1, grano=G)   # rodillera
    pie = (tob[0] + 4.6 * math.cos(punta), tob[1] + 4.6 * math.sin(punta))
    s.capsula((tob[0] - 0.8, tob[1] + 0.8), pie, 2.9, 2.2, 'cuero', sg, grano=G)   # bota
    s.capsula((tob[0] - 1.8, tob[1] + 2.7), (pie[0] + 0.8, pie[1] + 2.2), 1.0, 1.0, 'negro', sg)   # suela


def heroe(estado, f):
    s = Spr(W, H)
    if estado == 'corre':
        n = 16
        ph = 2 * math.pi * f / n
        piernas = []
        for desf in (0.0, math.pi):
            p = ph + desf
            piernas.append((0.5 * math.sin(p) + 0.1, 0.2 + 1.05 * max(0.0, math.cos(p)) ** 1.4, 0.3 * math.sin(p - 0.6)))
        incl, bote = 0.14, 0.0
        mueve = 0.6 * math.sin(2 * ph)
    elif estado == 'quieto':
        n = 12
        ph = 2 * math.pi * f / n
        piernas = [(0.2, 0.18, 0.0), (-0.16, 0.12, 0.0)]
        incl, bote, mueve = 0.02, 0.5 * (1 - math.cos(ph)) / 2, 0.3 * math.sin(ph)
    else:
        n = 8
        r = [0.5, 0.9, 1.0, 1.0, 0.85, 0.6, 0.3, 0.05][f]
        piernas = [(0.45 + 0.55 * r, 0.3 + 1.5 * r, 0.3), (-0.1 + 0.35 * r, 0.2 + 1.2 * r, 0.5)]
        incl, bote, mueve = 0.08, 0.0, -0.8 * r
    cad = [23.0, 36.0 + bote]
    pos = [pierna(cad, a, d) for a, d, _ in piernas]
    if estado != 'salta':
        cad[1] += SUELO - (max(t[1] for _, t in pos) + 3.7)
    else:
        cad[1] -= 4
    pos = [pierna(cad, a, d) for a, d, _ in piernas]
    cx, cy = cad
    pecho = (cx + 13 * math.sin(incl) + 0.5, cy - 13 * math.cos(incl) + 0.3 * mueve)
    hombro = (pecho[0] + 0.5, pecho[1] - 1.5)
    (rod1, tob1), (rod0, tob0) = pos[1], pos[0]
    # pierna de detrás
    dibuja_pierna(s, (cx - 1, cy), rod1, tob1, piernas[1][2], True)
    # mochila y capa de cuero (detrás del tronco)
    s.capsula((pecho[0] - 6.5, pecho[1] - 1), (pecho[0] - 6.0, pecho[1] + 8), 3.2, 2.8, 'acero', -0.35, grano=G)
    s.capsula((pecho[0] - 8.5, pecho[1] + 0), (pecho[0] - 8.0, pecho[1] + 7), 1.0, 1.0, 'oxido', -0.2, grano=G)   # tubo
    # tronco
    s.capsula((cx, cy + 1), pecho, 4.6, 5.8, 'oliva', 0.0, grano=G)
    s.capsula((cx - 3.5, cy + 0.5), (cx + 4.5, cy - 0.5), 2.2, 2.2, 'cuero', 0.0, grano=G)       # cinturón
    for k in range(3):                                                                           # cargadores
        s.capsula((cx - 2 + k * 2.6, cy - 0.5), (cx - 2 + k * 2.6, cy + 2.5), 1.0, 1.0, 'cuero', 0.15)
    s.elipse(pecho[0] + 1.0, pecho[1] + 1.2, 6.2, 6.0, 'acero', 0.0, grano=G)                    # peto
    s.capsula((pecho[0] - 3, pecho[1] + 5.8), (pecho[0] + 5.5, pecho[1] + 5), 1.0, 1.0, 'acero', -0.4)
    s.capsula((pecho[0] + 1, pecho[1] - 2), (pecho[0] + 5, pecho[1] + 2), 0.6, 0.6, 'acero', 0.5)   # canto con brillo
    # cuello y cabeza (casco pequeño, visera de ranura roja, respirador)
    s.capsula((pecho[0] + 0.5, pecho[1] - 4), (pecho[0] + 1.5, pecho[1] - 7), 2.0, 1.8, 'cuero')
    cab = (pecho[0] + 1.8, pecho[1] - 10.3 + (0.4 * math.sin(4 * math.pi * f / n) if estado == 'corre' else 0))
    s.elipse(cab[0], cab[1], 4.3, 4.4, 'acero', 0.0, grano=G)
    s.capsula((cab[0] - 4.2, cab[1] + 0.5), (cab[0] - 3.5, cab[1] + 4), 1.6, 1.4, 'acero', -0.3)   # nuca
    s.capsula((cab[0] + 0.5, cab[1] - 0.2), (cab[0] + 4.4, cab[1] - 0.4), 0.8, 0.8, 'rojo', 0.6 + 0.2 * math.sin(2 * math.pi * f / n), rim=False)
    s.capsula((cab[0] + 2.2, cab[1] + 2.5), (cab[0] + 4.0, cab[1] + 3.2), 1.3, 1.1, 'negro', 0.2)  # respirador
    s.capsula((cab[0] - 1.5, cab[1] - 4.2), (cab[0] + 2.5, cab[1] - 4.4), 0.7, 0.5, 'acero', 0.6)  # canto del casco
    # pierna de delante
    dibuja_pierna(s, (cx + 1, cy), rod0, tob0, piernas[0][2], False)
    # brazos y fusil: las dos manos en el arma, a la altura de la cadera-pecho
    arma_y = pecho[1] + 5.5 + 0.3 * mueve
    culata = (pecho[0] - 1.5, arma_y - 0.5)
    boca = (pecho[0] + 20, arma_y - 0.8)
    mano_d = (pecho[0] + 4, arma_y + 1)
    mano_i = (pecho[0] + 11, arma_y + 1.5)
    codo_d = (hombro[0] - 1.5, hombro[1] + 6)
    s.capsula(hombro, codo_d, 2.6, 2.3, 'oliva', -0.1, grano=G)
    s.capsula(codo_d, mano_d, 2.3, 2.0, 'oliva', -0.1, grano=G)
    s.capsula((culata[0] - 2, culata[1] + 0.5), (pecho[0] + 7, arma_y), 2.2, 2.4, 'acero', -0.25, grano=G)          # culata y cuerpo
    s.capsula((pecho[0] + 6, arma_y - 0.4), (boca[0] - 3, boca[1]), 1.9, 1.5, 'acero', 0.05, grano=G)   # cañón
    s.capsula((pecho[0] + 7, arma_y - 2.6), (pecho[0] + 12, arma_y - 2.8), 1.0, 1.0, 'negro', 0.3)     # mira
    s.px(pecho[0] + 12, arma_y - 2.8, 'rojo', 3)
    s.poli([(pecho[0] + 5, arma_y + 1), (pecho[0] + 8, arma_y + 1), (pecho[0] + 9, arma_y + 6), (pecho[0] + 6.5, arma_y + 6.5)], 'negro', 2)  # cargador
    s.capsula((boca[0] - 4, boca[1]), boca, 2.0, 2.0, 'negro', 0.2)                                      # freno de boca
    s.elipse(hombro[0] + 0.5, hombro[1] + 0.5, 3.9, 3.4, 'acero', 0.05, grano=G)                         # hombrera
    codo_i = (hombro[0] + 4.5, hombro[1] + 6.5)
    s.capsula((hombro[0] + 1, hombro[1] + 1), codo_i, 2.5, 2.2, 'oliva', 0.0, grano=G)
    s.capsula(codo_i, mano_i, 2.2, 2.0, 'oliva', 0.0, grano=G)
    s.elipse(mano_i[0], mano_i[1], 1.8, 1.6, 'cuero', 0.1)
    return s.acabar()


def rastrero(f):
    """Rastrero biomecánico: caparazón de hueso, carne negra húmeda, cola de vértebras y ranuras rojas."""
    s = Spr(64, 36)
    n = 12
    ph = 2 * math.pi * f / n
    bote = 0.4 * math.cos(2 * ph)
    c = (30, 18 + bote)

    def pata(bx, desf, detras):
        p = ph + desf
        sube = max(0.0, math.sin(p)) * 3
        pie = (bx + 5 * math.cos(p) + (bx - 30) * 0.3, 34 - sube)
        fuera = 1 if bx >= 30 else -1
        rod = (bx + fuera * 4 + 0.3 * (pie[0] - bx), c[1] - (7 if detras else 3) - sube * 0.4)
        sg = -0.5 if detras else 0.0
        s.capsula((bx, c[1] + 2), rod, 1.8, 1.3, 'hueso', sg, grano=G)
        s.capsula(rod, pie, 1.3, 0.5, 'negro', sg + 0.2)
        s.px(rod[0], rod[1] - 1.5, 'hueso', 6 if not detras else 4)        # púa de la rodilla

    for bx, d in ((19, math.pi), (30, 0), (41, math.pi)):
        pata(bx, d, True)
    # cola de vértebras, ondulando
    for i in range(7):
        x = c[0] - 14 - i * 3.2
        y = c[1] - 1 - i * 1.4 + 1.5 * math.sin(ph + i * 0.7)
        s.elipse(x, y, 2.6 - i * 0.25, 2.2 - i * 0.2, 'hueso', -0.1, grano=G)
    s.elipse(c[0], c[1] + 2, 15, 5.5, 'negro', 0.1, grano=G)                 # vientre de carne
    s.elipse(c[0] - 1, c[1] - 1, 14, 7, 'hueso', 0.0, grano=G)               # caparazón
    for i in range(4):                                                         # costillas
        x = c[0] - 9 + i * 5
        s.capsula((x, c[1] - 6 + abs(i - 1.5)), (x + 1.5, c[1] + 3), 0.8, 0.6, 'negro', -0.2)
    s.elipse(c[0] - 4, c[1] - 5, 5, 1.4, 'hueso', 0.7, ang=-0.15)             # brillo húmedo
    s.elipse(c[0] + 15, c[1] + 1, 6.5, 4.5, 'hueso', -0.05, grano=G)          # cráneo alargado
    s.capsula((c[0] + 12, c[1] - 2), (c[0] + 23, c[1] - 5), 2.6, 1.0, 'hueso', 0.05, grano=G)
    for k in range(3):                                                         # ranuras rojas
        s.px(c[0] + 15 + k * 1.6, c[1] - 0.3 + k * 0.3, 'rojo', 3 + (k == 1) + int(1.2 * math.sin(ph * 2) > 0.8))
    s.capsula((c[0] + 17, c[1] + 4), (c[0] + 24, c[1] + 6 + bote), 1.2, 0.5, 'negro', 0.3)      # mandíbula
    for i in range(4):                                                         # dientes
        s.px(c[0] + 18 + i * 1.5, c[1] + 4 + i * 0.4, 'hueso', 6)
    for bx, d in ((20, 0), (31, math.pi), (42, 0)):
        pata(bx, d, False)
    return s.acabar()


if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    filas = [('quieto', 12), ('corre', 16), ('salta', 8)]
    E = 4
    hoja = Image.new('RGBA', (16 * W * E, (3 * H + 40) * E), (10, 10, 14, 255))
    for r, (e, n) in enumerate(filas):
        for f in range(n):
            im = rgba(heroe(e, f))
            im.save(os.path.join(out, 's_heroe_%s_%02d.png' % (e, f)))
            hoja.alpha_composite(im.resize((W * E, H * E), Image.NEAREST), (f * W * E, r * H * E))
    for f in range(12):
        im = rgba(rastrero(f))
        im.save(os.path.join(out, 's_rastrero_%02d.png' % f))
        hoja.alpha_composite(im.resize((64 * E, 36 * E), Image.NEAREST), (f * 64 * E, 3 * H * E))
    hoja.save(os.path.join(out, 'hoja_seria.png'))
