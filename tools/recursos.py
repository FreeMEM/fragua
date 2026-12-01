#!/usr/bin/env python3
"""Los recursos de los ejemplos de Fragua: imágenes IFF ILBM (como las del editor de sprites de Forja, con su trozo
FRJA), mapas .fmap (como los del editor de mapas de Forja) y sonidos 8SVX, hechos con código.

    python3 tools/recursos.py plataformas examples/plataformas    # el tileset, los sprites, el nivel y los sonidos
    python3 tools/recursos.py iso examples/iso                    # el tileset en rombo y el mapa isométrico
    python3 tools/recursos.py moto examples/moto                  # Voltio: tileset de LEDs y neón, motos, niveles, sonidos

Solo usa la biblioteca estándar.
"""
import math
import os
import struct
import sys


# --- IFF ---

def trozo(tipo, datos):
    t = tipo.encode() + struct.pack(">I", len(datos)) + datos
    return t + (b"\0" if len(datos) & 1 else b"")


def ilbm(ruta, filas, paleta, planos, ancho_fotograma=None, velocidad=0):
    """filas: lista de filas de índices de color; los fotogramas uno al lado del otro"""
    alto = len(filas)
    ancho = len(filas[0])
    fila_bytes = (ancho + 15) // 16 * 2
    bmhd = struct.pack(">HHhhBBBBHBBhh", ancho, alto, 0, 0, planos, 2, 0, 0, 0, 10, 11, ancho, alto)
    cuerpo = bytearray()
    for y in range(alto):
        for p in range(planos):
            fila = bytearray(fila_bytes)
            for x in range(ancho):
                if (filas[y][x] >> p) & 1:
                    fila[x // 8] |= 0x80 >> (x % 8)
            cuerpo += fila
    cmap = b"".join(struct.pack(">BBB", *c) for c in paleta[:1 << planos])
    datos = b"ILBM" + trozo("BMHD", bmhd) + trozo("CMAP", cmap)
    if ancho_fotograma:
        datos += trozo("FRJA", ("1 0 %d %d" % (ancho_fotograma, velocidad)).encode())
    datos += trozo("BODY", bytes(cuerpo))
    with open(ruta, "wb") as f:
        f.write(b"FORM" + struct.pack(">I", len(datos)) + datos)


def fmap(ruta, ancho, alto, tile, tileset, capas, objetos=()):
    """capas: (nombre, tipo, celdas); objetos: (x, y, clase, nombre, sprite)"""
    trozos = [b"MHDR" + struct.pack(">I5H", 10, 1, ancho, alto, tile, len(capas))]
    t = tileset.encode("latin-1")
    trozos.append(b"TSET" + struct.pack(">I", len(t)) + t + (b"\0" if len(t) % 2 else b""))
    for nombre, tipo, celdas in capas:
        n = nombre.encode("latin-1")
        cab = bytes([tipo, 0 if tipo == 1 else 1, len(n)]) + n      # (la de choques, oculta: como la hace Mapas) + (b"\0" if (3 + len(n)) % 2 else b"")
        datos = cab + struct.pack(">%dH" % (ancho * alto), *celdas)
        trozos.append(b"LAYR" + struct.pack(">I", len(datos)) + datos)
    if objetos:
        datos = struct.pack(">H", len(objetos))
        for x, y, clase, nombre, sprite in objetos:
            o = struct.pack(">hh", x, y)
            for s in (clase, nombre, sprite):
                s = s.encode("latin-1")
                o += bytes([len(s)]) + s
            datos += o + (b"\0" if len(o) % 2 else b"")
        trozos.append(b"OBJS" + struct.pack(">I", len(datos)) + datos)
    cuerpo = b"FMAP" + b"".join(trozos)
    with open(ruta, "wb") as f:
        f.write(b"FORM" + struct.pack(">I", len(cuerpo)) + cuerpo)


def svx(ruta, muestras, frecuencia):
    vhdr = struct.pack(">IIIHBBi", len(muestras), 0, 0, frecuencia, 1, 0, 0x10000)
    body = bytes((m + 256) % 256 for m in muestras)
    datos = b"8SVX" + trozo("VHDR", vhdr) + trozo("BODY", body)
    with open(ruta, "wb") as f:
        f.write(b"FORM" + struct.pack(">I", len(datos)) + datos)


# --- dibujar en una rejilla ---

def lienzo(w, h, c=0):
    return [[c] * w for _ in range(h)]


def rect(img, x, y, w, h, c):
    for j in range(y, y + h):
        for i in range(x, x + w):
            if 0 <= j < len(img) and 0 <= i < len(img[0]):
                img[j][i] = c


def pinta(img, x0, y0, dibujo, colores):
    """dibujo: líneas de caracteres; colores: carácter -> índice ('.' transparente)"""
    for j, linea in enumerate(dibujo):
        for i, ch in enumerate(linea):
            if ch in colores:
                img[y0 + j][x0 + i] = colores[ch]


def tira(fotogramas):
    """los fotogramas (rejillas del mismo alto) uno al lado del otro"""
    alto = len(fotogramas[0])
    return [sum((f[y] for f in fotogramas), []) for y in range(alto)]


# --- la paleta de los ejemplos (32 colores) ---

PALETA = [
    (20, 24, 46),     # 0 fondo: azul noche
    (240, 240, 232),  # 1 blanco
    (16, 16, 20),     # 2 negro
    (90, 160, 230),   # 3 cielo
    (60, 120, 200),   # 4 cielo oscuro
    (70, 170, 70),    # 5 hierba
    (40, 120, 50),    # 6 hierba oscura
    (150, 100, 60),   # 7 tierra
    (110, 70, 40),    # 8 tierra oscura
    (190, 80, 60),    # 9 ladrillo
    (130, 50, 40),    # 10 ladrillo oscuro
    (200, 170, 110),  # 11 madera
    (140, 110, 70),   # 12 madera oscura
    (250, 210, 60),   # 13 oro
    (200, 140, 30),   # 14 oro oscuro
    (230, 70, 70),    # 15 rojo
    (250, 200, 160),  # 16 piel
    (50, 90, 200),    # 17 azul
    (30, 50, 130),    # 18 azul oscuro
    (160, 60, 170),   # 19 morado
    (100, 30, 110),   # 20 morado oscuro
    (180, 180, 190),  # 21 gris claro
    (110, 110, 120),  # 22 gris
    (70, 70, 80),     # 23 gris oscuro
    (230, 120, 40),   # 24 naranja
    (130, 200, 240),  # 25 celeste
    (60, 140, 140),   # 26 verde azulado
    (40, 90, 90),     # 27 verde azulado oscuro
    (250, 250, 140),  # 28 amarillo claro
    (90, 60, 120),    # 29 lila oscuro
    (200, 220, 255),  # 30 nube
    (255, 255, 255),  # 31 blanco puro
]


# --- plataformas ---

def tiles_plataformas():
    t = []
    # 1 suelo con hierba
    a = lienzo(16, 16, 7)
    rect(a, 0, 0, 16, 4, 5)
    rect(a, 0, 4, 16, 1, 6)
    for i in range(0, 16, 3):
        a[5 + (i % 4)][i] = 8
        a[11 - (i % 5)][(i + 7) % 16] = 8
    for i in range(0, 16, 2):
        a[0][i] = 6
    t.append(a)
    # 2 tierra
    a = lienzo(16, 16, 7)
    for i in range(0, 16, 3):
        a[(i * 5) % 16][i] = 8
        a[(i * 7 + 3) % 16][(i + 5) % 16] = 8
    t.append(a)
    # 3 ladrillo
    a = lienzo(16, 16, 9)
    for y in (0, 8):
        rect(a, 0, y, 16, 1, 10)
    for y, x in ((0, 0), (0, 8), (8, 4), (8, 12)):
        rect(a, x, y, 1, 8, 10)
    rect(a, 0, 0, 16, 1, 15)
    t.append(a)
    # 4 tablón (plataforma)
    a = lienzo(16, 16, 0)
    rect(a, 0, 0, 16, 5, 11)
    rect(a, 0, 4, 16, 1, 12)
    rect(a, 3, 5, 2, 4, 12)
    rect(a, 11, 5, 2, 4, 12)
    t.append(a)
    # 5 pendiente que sube (/) y 6 que baja (\)
    for sube in (True, False):
        a = lienzo(16, 16, 0)
        for x in range(16):
            alto = x + 1 if sube else 16 - x
            for y in range(16 - alto, 16):
                a[y][x] = 7
            top = 16 - alto
            a[top][x] = 5
            if top + 1 < 16:
                a[top + 1][x] = 5
            if top + 2 < 16:
                a[top + 2][x] = 6
        t.append(a)
    # 7 pinchos
    a = lienzo(16, 16, 0)
    for k in range(4):
        for j in range(8):
            for i in range(-(j // 2), j // 2 + 1):
                x = k * 4 + 2 + i
                if 0 <= x < 16:
                    a[8 + j][x] = 21 if i < 0 else 22
    t.append(a)
    # 8 nube (decorado)
    a = lienzo(16, 16, 0)
    for y in range(16):
        for x in range(16):
            if (x - 8) ** 2 / 64 + (y - 10) ** 2 / 20 < 1 or (x - 6) ** 2 + (y - 6) ** 2 < 14:
                a[y][x] = 30
    t.append(a)
    # 9 arbusto (decorado)
    a = lienzo(16, 16, 0)
    for y in range(16):
        for x in range(16):
            if (x - 8) ** 2 / 60 + (y - 13) ** 2 / 30 < 1:
                a[y][x] = 6 if (x + y) % 5 == 0 else 5
    t.append(a)
    return t


def personaje(fot):
    """el jugador: 16 x 16; fot 0 quieto, 1 y 2 andando, 3 saltando"""
    a = lienzo(16, 16)
    pinta(a, 0, 0, [
        ".....RRRRR......",
        "....RRRRRRRR....",
        "....HHHSSHS.....",
        "...HSHSSSHSSS...",
        "...HSHHSSSHSSS..",
        "...HHSSSSHHHH...",
        ".....SSSSSSS....",
        "....RRBRRR......",
        "...RRRBRRBRRR...",
        "..RRRRBBBBRRRR..",
        "..SSRBYBBYBRSS..",
        "..SSSBBBBBBSSS..",
        "..SSBBBBBBBBSS..",
    ], {"R": 15, "H": 8, "S": 16, "B": 17, "Y": 13})
    piernas = {
        0: ["....BBB..BBB....", "...HHH....HHH...", "..HHHH....HHHH.."],
        1: ["....BBB.BBB.....", "...HHH...HHH....", "........HHHH...."],
        2: [".....BBBBB......", "....HHHHHH......", "...HHHH........."],
        3: ["...BBB....BBB...", "..HHH......HHH..", ".HHH........HHH."],
    }[fot]
    pinta(a, 0, 13, piernas, {"B": 17, "H": 8})
    if fot == 3:
        rect(a, 0, 8, 2, 2, 16)
        rect(a, 14, 8, 2, 2, 16)
    return a


def enemigo(fot):
    a = lienzo(16, 16)
    for y in range(4, 16):
        for x in range(16):
            if (x - 7.5) ** 2 / 60 + (y - 11) ** 2 / 36 < 1:
                a[y][x] = 19 if y < 13 else 20
    rect(a, 4, 7, 3, 3, 1)
    rect(a, 9, 7, 3, 3, 1)
    rect(a, 5 + fot, 8, 1, 2, 2)
    rect(a, 10 + fot, 8, 1, 2, 2)
    if fot == 0:
        rect(a, 2, 15, 4, 1, 2)
        rect(a, 10, 15, 4, 1, 2)
    else:
        rect(a, 4, 15, 4, 1, 2)
        rect(a, 8, 15, 4, 1, 2)
    return a


def moneda(fot):
    a = lienzo(16, 16)
    ancho = [6, 4, 1, 4][fot]
    for y in range(16):
        for x in range(16):
            dx = (x - 7.5) / max(ancho, 0.8)
            dy = (y - 7.5) / 6.5
            if dx * dx + dy * dy < 1:
                a[y][x] = 13 if dx < 0.3 else 14
    if ancho > 2:
        rect(a, 7, 4, 1, 7, 28)
    return a


NIVEL = [
    "............................................................",
    "........ccc............................ccc....c.c.c.........",
    "..##...........ccc......................................ccc.",
    "...............====..........................=====.........",
    "...............................c.c..........................",
    "......ccc...................BBBBBB..................c.......",
    ".....=====.......................................#####......",
    "..........................................cc.....#####......",
    "..................c.....E..............==........#####...E..",
    "............c.c..===...BBBB...........................######",
    "......b.................................................####",
    "..P.............E....../##\\.......E.....b.......E......#####",
    "####################..######^^^#########...######/#########.",
    "####################..##########################//##########",
    "############################################################",
]
NIVEL[0] = "..n.........n..................n...........n...........n...."


def nivel_plataformas():
    alto = len(NIVEL)
    ancho = 60
    deco = [0] * (ancho * alto)
    tiles = [0] * (ancho * alto)
    choques = [0] * (ancho * alto)
    objetos = []
    filas = [f.ljust(ancho, ".")[:ancho] for f in NIVEL]
    for y, fila in enumerate(filas):
        for x, ch in enumerate(fila):
            i = y * ancho + x
            if ch == "#":
                arriba = filas[y - 1][x] if y > 0 else "."
                tiles[i] = 2 if arriba in "#B/\\" else 1
                choques[i] = 1
            elif ch == "B":
                tiles[i] = 3
                choques[i] = 1
            elif ch == "=":
                tiles[i] = 4
                choques[i] = 2
            elif ch == "/":
                tiles[i] = 5
                choques[i] = 5
            elif ch == "\\":
                tiles[i] = 6
                choques[i] = 6
            elif ch == "^":
                tiles[i] = 7
                choques[i] = 4
            elif ch == "n":
                deco[i] = 8
            elif ch == "b":
                deco[i] = 9
            elif ch == "P":
                objetos.append((x * 16, y * 16, "player", "Jugador", ""))
            elif ch == "E":
                objetos.append((x * 16, y * 16, "enemy", "Enemigo", ""))
            elif ch == "c" and (x + y) % 2 == 0:      # one of each two: an A1200 draws about ten BOBs a frame
                objetos.append((x * 16, y * 16, "coin", "Moneda", ""))
    return ancho, alto, [("fondo", 0, deco), ("suelo", 0, tiles), ("choques", 1, choques)], objetos


def sonido_moneda():
    m = []
    for i in range(1800):
        f = 1400 if i < 600 else 2100
        v = 90 * (1 - i / 1800)
        m.append(int(v if (i * f // 8000) % 2 else -v))
    return m


def sonido_salto():
    m = []
    fase = 0.0
    for i in range(2400):
        f = 300 + i * 0.35
        fase += f / 8000
        v = 80 * (1 - i / 2400)
        m.append(int(v * (1 if fase % 1 < 0.5 else -1)))
    return m


def sonido_golpe():
    import random
    r = random.Random(3)
    return [int(r.randint(-100, 100) * (1 - i / 2000)) for i in range(2000)]


def espejo(img):
    return [list(reversed(f)) for f in img]


def plataformas(dir_):
    os.makedirs(dir_, exist_ok=True)
    ilbm(os.path.join(dir_, "tiles.iff"), tira(tiles_plataformas()), PALETA, 5, 16, 0)
    ilbm(os.path.join(dir_, "player.iff"), tira([personaje(i) for i in range(4)] + [espejo(personaje(i)) for i in range(4)]), PALETA, 5, 16, 6)
    ilbm(os.path.join(dir_, "enemy.iff"), tira([enemigo(i) for i in range(2)] + [espejo(enemigo(i)) for i in range(2)]), PALETA, 5, 16, 8)
    ilbm(os.path.join(dir_, "coin.iff"), tira([moneda(i) for i in range(4)]), PALETA, 5, 16, 6)
    ancho, alto, capas, objetos = nivel_plataformas()
    fmap(os.path.join(dir_, "level1.fmap"), ancho, alto, 16, "tiles.iff", capas, objetos)
    svx(os.path.join(dir_, "coin.8svx"), sonido_moneda(), 8000)
    svx(os.path.join(dir_, "jump.8svx"), sonido_salto(), 8000)
    svx(os.path.join(dir_, "hit.8svx"), sonido_golpe(), 8000)


# --- isométrico: tiles en rombo de 32 x 16 ---

def rombo(c1, c2, borde):
    a = lienzo(32, 16)
    for y in range(16):
        media = (y + 1) * 2 if y < 8 else (16 - y) * 2
        for x in range(16 - media, 16 + media):
            a[y][x] = c1 if x < 16 else c2
        a[y][16 - media] = borde
        a[y][16 + media - 1] = borde
    return a


def bloque():
    """un cubo de 32 x 32: la cara de arriba es un rombo, y dos lados"""
    a = lienzo(32, 32)
    top = rombo(21, 21, 22)
    for y in range(16):
        for x in range(32):
            if top[y][x]:
                a[y][x] = top[y][x]
    for y in range(8, 32):
        for x in range(32):
            if a[y][x] == 0:
                d = abs(x - 15.5)
                if y >= 8 + d / 2 and y < 24 + (16 - d) / 2:
                    a[y][x] = 22 if x < 16 else 23
    return a


def iso(dir_):
    os.makedirs(dir_, exist_ok=True)
    hierba = rombo(5, 6, 6)
    agua = rombo(17, 18, 18)
    arena = rombo(11, 12, 12)
    ilbm(os.path.join(dir_, "isotiles.iff"), tira([hierba, agua, arena]), PALETA, 5, 32, 0)
    ilbm(os.path.join(dir_, "block.iff"), bloque(), PALETA, 5, 32, 0)
    pj = lienzo(16, 24)
    pinta(pj, 0, 0, [
        "......RRRR......", ".....RRRRRR.....", ".....SSSSSS.....", ".....SBSSBS.....", ".....SSSSSS.....",
        "......SSSS......", "....BBBBBBBB....", "...BBBBBBBBBB...", "...SBBBBBBBBS...", "...SBBBBBBBBS...",
        "....BBBBBBBB....", "....HHH..HHH....", "....HHH..HHH....", "....HHH..HHH....", "...HHHH..HHHH...",
    ], {"R": 15, "S": 16, "B": 17, "H": 8})
    ilbm(os.path.join(dir_, "hero.iff"), pj, PALETA, 5, 16, 0)
    ancho = alto = 9
    suelo = [0] * (ancho * alto)
    choques = [0] * (ancho * alto)
    for y in range(alto):
        for x in range(ancho):
            v = 1
            if 1 <= x <= 3 and 5 <= y <= 7:
                v = 2
                choques[y * ancho + x] = 1
            elif x == 5 and 3 <= y <= 8:
                v = 3
            suelo[y * ancho + x] = v
    objetos = [(1 * 16, 1 * 16, "player", "Heroe", "")]
    for (x, y) in ((6, 1), (7, 1), (7, 5), (3, 2), (2, 8)):
        objetos.append((x * 16, y * 16, "block", "Bloque", ""))
    fmap(os.path.join(dir_, "iso.fmap"), ancho, alto, 16, "isotiles.iff",
         [("suelo", 0, suelo), ("choques", 1, choques)], objetos)


# --- moto (Voltio): luces sobre negro ---
# Lo que harían las herramientas de Forja: el tileset de LEDs de Mapas (mp_tileset_led: diez tiles por color LED, uno
# por tipo de choque, como led_tile), los coches, autobuses, farolas y el rótulo con el pincel de neón de Sprites
# (como neon_line: centro casi blanco, el color y un halo), las motos (un fotograma cada 10 grados) y los niveles.

LED = [0x40FF40, 0x00C8FF, 0xFF3030, 0xFFD000, 0xFF40E0]
VERDE, CIAN, ROJO, AMARILLO, ROSA = range(5)
SOLIDO, PLATAFORMA, ESCALERA, DANO, SUBE, BAJA, SUBE1, SUBE2, BAJA1, BAJA2 = range(1, 11)


def paleta_led():
    """la de led_palette: negro y tres tonos por color (halo, encendido y centro casi blanco)"""
    p = [(0, 0, 0)]
    for c in LED:
        r, g, b = (c >> 16) & 255, (c >> 8) & 255, c & 255
        p += [(r * 3 // 10, g * 3 // 10, b * 3 // 10), (r, g, b),
              (r + (255 - r) * 3 // 4, g + (255 - g) * 3 // 4, b + (255 - b) * 3 // 4)]
    return p


def altura_choque(k, lx, ts=16):
    """la cuenta de fragua_tile_h"""
    return {SOLIDO: ts, PLATAFORMA: ts, SUBE: lx + 1, BAJA: ts - lx, SUBE1: (lx + 1) // 2, SUBE2: ts // 2 + (lx + 1) // 2,
            BAJA1: ts - lx // 2, BAJA2: (ts - lx) // 2}.get(k, 0)


def tile_led(k, c, ts=16):
    """un tile de LEDs con la forma del tipo de choque k: un LED cada 4 píxeles con su halo en cruz"""
    px = lienzo(ts, ts)
    for y in range(2, ts, 4):
        for x in range(2, ts, 4):
            if k == PLATAFORMA:
                encendido = y < ts // 2
            elif k == ESCALERA:
                encendido = x == 2 or x >= ts - 4 or y % 8 == 2
            elif k == DANO:
                encendido = (x // 4 + y // 4) % 2 == 0
            else:
                encendido = ts - y <= altura_choque(k, x, ts)
            if encendido:
                px[y][x] = 2 + 3 * c
                for hx, hy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= hx < ts and 0 <= hy < ts and px[hy][hx] == 0:
                        px[hy][hx] = 1 + 3 * c
    return px


def tono(px, x, y, t, c):
    """el tono t (1 halo, 2 color, 3 centro) del color LED c, sin apagar uno más encendido (el pincel de neón)"""
    if 0 <= y < len(px) and 0 <= x < len(px[0]):
        v = px[y][x]
        ahora = 0 if v == 0 else (v - 1) % 3 + 1
        if ahora < t:
            px[y][x] = 3 * c + t


def neon_punto(px, x, y, c):
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            d = abs(dx) + abs(dy)
            if d <= 2:
                tono(px, x + dx, y + dy, 3 - d, c)


def neon_linea(px, a, b, c):
    (x0, y0), (x1, y1) = a, b
    n = int(max(abs(x1 - x0), abs(y1 - y0), 1))
    for i in range(n + 1):
        neon_punto(px, round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), c)


def neon_trazo(px, puntos, c, cerrado=False):
    pts = list(puntos) + ([puntos[0]] if cerrado else [])
    for a, b in zip(pts, pts[1:]):
        neon_linea(px, a, b, c)


def neon_circulo(px, cx, cy, r, c, girar=None):
    pts = [(cx + r * math.cos(k * math.pi / 8), cy + r * math.sin(k * math.pi / 8)) for k in range(17)]
    if girar:
        pts = [girar(p) for p in pts]
    neon_trazo(px, pts, c)


def trocear(img, ts=16):
    """una imagen en tiles de ts, fila a fila"""
    return [[fila[x:x + ts] for fila in img[y:y + ts]] for y in range(0, len(img), ts) for x in range(0, len(img[0]), ts)]


def coche():
    """un coche de 48 x 16, amarillo: carrocería, ventanillas y ruedas"""
    a = lienzo(48, 16)
    neon_trazo(a, [(3, 12), (3, 8), (9, 7), (15, 3), (30, 3), (36, 7), (44, 8), (44, 12)], AMARILLO)
    neon_trazo(a, [(16, 7), (29, 7)], AMARILLO)
    neon_trazo(a, [(22, 3), (22, 7)], AMARILLO)
    neon_trazo(a, [(16, 12), (31, 12)], AMARILLO)
    neon_circulo(a, 11, 12, 2, AMARILLO)
    neon_circulo(a, 36, 12, 2, AMARILLO)
    return a


def autobus():
    """un autobús de 64 x 32, rosa: caja, parabrisas, ventanillas, puerta y ruedas"""
    a = lienzo(64, 32)
    neon_trazo(a, [(3, 4), (53, 4), (60, 11), (60, 25), (3, 25)], ROSA, True)
    for x in (7, 18, 29):
        neon_trazo(a, [(x, 9), (x + 7, 9), (x + 7, 15), (x, 15)], ROSA, True)
    neon_trazo(a, [(42, 9), (42, 24)], ROSA)
    neon_trazo(a, [(50, 9), (55, 13)], ROSA)
    neon_circulo(a, 14, 26, 3, ROSA)
    neon_circulo(a, 49, 26, 3, ROSA)
    return a


def farola():
    """una farola de 16 x 48: un poste tenue y la luz arriba"""
    a = lienzo(16, 48)
    for y in range(6, 48):
        a[y][6] = 1 + 3 * CIAN
    for x in range(6, 12):
        a[5][x] = 1 + 3 * CIAN
    neon_punto(a, 12, 7, AMARILLO)
    return a


def rotulo():
    """el rótulo de VOLTIO para el título: 288 x 48, letras de neón de cinco colores"""
    a = lienzo(288, 48)
    letras = [
        (CIAN, [[(2, 4), (19, 43), (36, 4)]]),
        (ROSA, [[(10, 4), (30, 4), (37, 11), (37, 36), (30, 43), (10, 43), (3, 36), (3, 11)]]),
        (AMARILLO, [[(4, 4), (4, 43), (34, 43)]]),
        (VERDE, [[(2, 4), (38, 4)], [(20, 4), (20, 43)]]),
        (ROJO, [[(10, 4), (26, 4)], [(18, 4), (18, 43)], [(10, 43), (26, 43)]]),
        (CIAN, [[(10, 4), (30, 4), (37, 11), (37, 36), (30, 43), (10, 43), (3, 36), (3, 11)]]),
    ]
    x = 4
    for i, (c, trazos) in enumerate(letras):
        ancho = 28 if i == 4 else 40
        for t in trazos:
            cerrado = len(t) > 3
            neon_trazo(a, [(x + px, py) for px, py in t], c, cerrado)
        x += ancho + 8
    return a


NEON_LETRAS = {
    "G": [[(22, 4), (2, 4), (2, 44), (22, 44), (22, 26), (12, 26)]],
    "A": [[(2, 44), (2, 4), (22, 4), (22, 44)], [(2, 24), (22, 24)]],
    "M": [[(2, 44), (2, 4), (12, 22), (22, 4), (22, 44)]],
    "E": [[(22, 4), (2, 4), (2, 44), (22, 44)], [(2, 24), (16, 24)]],
    "O": [[(7, 4), (17, 4), (22, 9), (22, 39), (17, 44), (7, 44), (2, 39), (2, 9), (7, 4)]],
    "V": [[(2, 4), (12, 44), (22, 4)]],
    "R": [[(2, 44), (2, 4), (22, 4), (22, 24), (2, 24)], [(10, 24), (22, 44)]],
    "Y": [[(2, 4), (12, 22), (22, 4)], [(12, 22), (12, 44)]],
    "U": [[(2, 4), (2, 44), (22, 44), (22, 4)]],
    "W": [[(2, 4), (2, 44), (12, 28), (22, 44), (22, 4)]],
    "I": [[(12, 4), (12, 44)], [(6, 4), (18, 4)], [(6, 44), (18, 44)]],
    "N": [[(2, 44), (2, 4), (22, 44), (22, 4)]],
}


def rotulo_texto(texto, colores):
    """un rótulo de neón de 288 x 48 con letras de 24 x 40 (cada 30 píxeles), centrado; colores: uno por letra"""
    a = lienzo(288, 48)
    x = (288 - len(texto) * 30 + 6) // 2
    for i, ch in enumerate(texto):
        for t in NEON_LETRAS.get(ch, []):
            neon_trazo(a, [(x + px, py - 2) for px, py in t], colores[i % len(colores)])
        x += 30
    return a


EJE = (14, 31)       # el eje de atrás en el fotograma; la rueda (radio 5) toca el suelo 5 más abajo


def moto_fotograma(grados, c):
    """la moto y su piloto, girados grados (el morro arriba) alrededor de donde la rueda de atrás toca el suelo"""
    px = lienzo(48, 48)
    cx, cy = EJE[0], EJE[1] + 5
    s, co = math.sin(math.radians(grados)), math.cos(math.radians(grados))

    def g(p):
        dx, dy = p[0] - cx, p[1] - cy
        return (cx + co * dx + s * dy, cy + co * dy - s * dx)
    trazos = [
        [(14, 31), (23, 30), (31, 30), (38, 31)],     # el bastidor, de rueda a rueda, bajo el motor
        [(9, 24), (16, 22), (27, 22), (32, 19)],      # el guardabarros, el asiento y el depósito
        [(38, 31), (34, 16), (30, 15)],               # la horquilla y el manillar
        [(22, 21), (26, 12), (32, 16)],               # el piloto: el cuerpo y el brazo
        [(22, 21), (29, 24), (27, 29)],               # la pierna
    ]
    for t in trazos:
        neon_trazo(px, [g(p) for p in t], c)
    neon_circulo(px, 14, 31, 5, c, g)
    neon_circulo(px, 38, 31, 5, c, g)
    neon_circulo(px, 26, 8, 3, c, g)                # el casco
    return px


def moto_imagen(c):
    return tira([moto_fotograma(a, c) for a in range(-20, 60, 10)])


# los tiles del tileset (el tile n es su fotograma n - 1)
def T_LED(k, c):
    return c * 10 + k


T_COCHE = 51         # 3 tiles
T_BUS = 54           # 4 arriba y 4 debajo
T_FAROLA = 62        # 3, de arriba abajo
T_ROTULO = 65        # 18 x 3
T_GAME_OVER = 119    # 18 x 3
T_YOU_WIN = 173      # 18 x 3


def tileset_moto():
    tiles = [tile_led(k, c) for c in range(5) for k in range(1, 11)]
    tiles += trocear(coche()) + trocear(autobus()) + trocear(farola()) + trocear(rotulo())
    tiles += trocear(rotulo_texto("GAME OVER", [ROJO])) + trocear(rotulo_texto("YOU WIN", [AMARILLO, VERDE, CIAN]))
    return tira(tiles)


class Carretera:
    """un nivel de lado: ALTO filas de tiles de 16, el suelo desde la fila SUELO; la capa de tiles, la de choques y
    los objetos (jugador, rival, meta)"""
    ALTO = 14
    SUELO = 12

    def __init__(self, ancho):
        self.ancho = ancho
        self.tiles = [0] * (ancho * self.ALTO)
        self.choques = [0] * (ancho * self.ALTO)
        self.objetos = []

    def poner(self, x, y, tile, choque):
        if 0 <= x < self.ancho and 0 <= y < self.ALTO:
            self.tiles[y * self.ancho + x] = tile
            self.choques[y * self.ancho + x] = choque

    def columna(self, x, arriba, k=SOLIDO, c=VERDE):
        """el suelo de la columna x desde la fila arriba: el tile de tipo k arriba y sólido debajo"""
        self.poner(x, arriba, T_LED(k, c), k)
        for y in range(arriba + 1, self.ALTO):
            self.poner(x, y, T_LED(SOLIDO, c), SOLIDO)

    def llano(self, x, n, arriba=SUELO):
        for i in range(n):
            self.columna(x + i, arriba)
        return x + n

    def farolas(self, x, n, cada=10):
        """farolas (sin choque) en un tramo llano"""
        for i in range(2, n - 1, cada):
            for j in range(3):
                self.poner(x + i, self.SUELO - 3 + j, T_FAROLA + j, 0)

    def bloque(self, x, y, primero, ancho, alto):
        for j in range(alto):
            for i in range(ancho):
                self.poner(x + i, y + j, primero + j * ancho + i, SOLIDO)

    # los tramos: cada uno empieza en x y devuelve dónde acaba

    def recta(self, x, n, farolas=True):
        self.llano(x, n)
        if farolas:
            self.farolas(x, n)
        return x + n

    def colina(self, x, alto=1, cima=3):
        """una cuesta suave arriba, la cima y otra abajo (alto filas)"""
        f = self.SUELO
        for _ in range(alto):
            self.columna(x, f - 1, SUBE1)
            self.columna(x + 1, f - 1, SUBE2)
            x += 2
            f -= 1
        x = self.llano(x, cima, f)
        for _ in range(alto):
            self.columna(x, f, BAJA2 - 1)
            self.columna(x + 1, f, BAJA2)
            x += 2
            f += 1
        return self.llano(x, 2)

    def joroba(self, x, cima=2):
        """una joroba de rampas cortas: un brinco"""
        self.columna(x, self.SUELO - 1, SUBE)
        x = self.llano(x + 1, cima, self.SUELO - 1)
        self.columna(x, self.SUELO - 1, BAJA)
        return self.llano(x + 1, 2)

    def rampa(self, x, alto=1):
        """una rampa de alto filas (45 grados)"""
        for i in range(alto):
            self.columna(x + i, self.SUELO - 1 - i, SUBE)
            for y in range(self.SUELO - i, self.SUELO):
                self.poner(x + i, y, T_LED(SOLIDO, VERDE), SOLIDO)
        return x + alto

    def coches(self, x, n=1):
        """carrerilla, rampa y n coches seguidos detrás"""
        x = self.recta(x, 12)
        x = self.rampa(x)
        x = self.llano(x, 2)
        for _ in range(n):
            self.llano(x, 3)
            self.bloque(x, self.SUELO - 1, T_COCHE, 3, 1)
            x += 3
        return self.llano(x, 10)

    def autobuses(self, x, n=1, coche_detras=False):
        """carrerilla, rampa de dos filas y n autobuses (y un coche) detrás"""
        x = self.recta(x, 14)
        x = self.rampa(x, 2)
        x = self.llano(x, 2)
        for _ in range(n):
            self.llano(x, 4)
            self.bloque(x, self.SUELO - 2, T_BUS, 4, 2)
            x += 4
        if coche_detras:
            self.llano(x, 3)
            self.bloque(x, self.SUELO - 1, T_COCHE, 3, 1)
            x += 3
        return self.llano(x, 12)

    def hoyo(self, x, n=4):
        """carrerilla, rampa y un hoyo de n columnas"""
        x = self.recta(x, 12)
        x = self.rampa(x)
        return self.llano(x + n, 10)

    def meta(self, x, largo=30):
        """la línea de meta (cuadros de LEDs sin choque, un objeto puerta) y la carretera que sigue"""
        self.llano(x, largo)
        for y in range(self.SUELO - 6, self.SUELO):
            self.poner(x, y, T_LED(DANO, AMARILLO), 0)
            self.poner(x + 1, y, T_LED(DANO, AMARILLO), 0)
        self.objetos.append(((x + 1) * 16, self.SUELO * 16, "door", "Meta", ""))
        self.farolas(x + 2, largo - 2, 8)
        return x + largo

    def guardar(self, ruta):
        fmap(ruta, self.ancho, self.ALTO, 16, "tiles.iff",
             [("carretera", 0, self.tiles), ("choques", 1, self.choques)], self.objetos)


def nivel(tramos, ancho):
    """un nivel: la salida (jugador y rival), los tramos y la meta"""
    m = Carretera(ancho)
    m.objetos += [(3 * 16, 12 * 16, "player", "Jugador", ""), (6 * 16, 12 * 16, "rival", "Rival", "")]
    x = m.recta(0, 14)
    for t in tramos:
        x = t(m, x)
    x = m.meta(x)
    assert x <= ancho, (x, ancho)
    m.llano(x, ancho - x)
    return m


NIVELES = [
    # 1: la calle: colinas y coches
    [lambda m, x: m.colina(m.recta(x, 6)), lambda m, x: m.coches(x), lambda m, x: m.colina(x, 2),
     lambda m, x: m.coches(x), lambda m, x: m.joroba(m.recta(x, 8)), lambda m, x: m.coches(x),
     lambda m, x: m.colina(m.recta(x, 8))],
    # 2: el puerto: autobuses y un hoyo
    [lambda m, x: m.coches(x), lambda m, x: m.autobuses(x), lambda m, x: m.colina(m.recta(x, 6), 2),
     lambda m, x: m.hoyo(x), lambda m, x: m.coches(x, 2), lambda m, x: m.joroba(m.recta(x, 6)),
     lambda m, x: m.autobuses(x), lambda m, x: m.colina(x)],
    # 3: la autopista: filas de coches y autobuses, hoyos
    [lambda m, x: m.coches(x, 2), lambda m, x: m.hoyo(x, 5), lambda m, x: m.autobuses(x, 1, True),
     lambda m, x: m.joroba(m.recta(x, 6), 1), lambda m, x: m.autobuses(x, 2), lambda m, x: m.colina(x, 2),
     lambda m, x: m.hoyo(x, 6), lambda m, x: m.coches(x, 3), lambda m, x: m.autobuses(x)],
]


def pantalla_titulo():
    """el título: el rótulo de neón y una carretera por la que pasa el rival"""
    m = Carretera(30)
    for j in range(3):
        for i in range(18):
            m.poner(1 + i, 2 + j, T_ROTULO + j * 18 + i, 0)
    x = m.recta(0, 30)
    m.objetos.append((0, 12 * 16, "rival", "Rival", ""))
    return m


def pantalla_rotulo(primero):
    """el final: un rótulo de neón (los 18 x 3 tiles desde primero) sobre la carretera"""
    m = Carretera(20)
    for j in range(3):
        for i in range(18):
            m.poner(1 + i, 4 + j, primero + j * 18 + i, 0)
    m.recta(0, 20, False)
    return m


def sonido_motor_choque():
    """el choque: ruido que se apaga, más grave al final"""
    import random
    r = random.Random(11)
    m = []
    v = 0
    for i in range(6000):
        if i % (1 + i // 1500) == 0:
            v = r.randint(-110, 110)
        m.append(int(v * (1 - i / 6000) ** 2))
    return m


def sonido_aterrizar():
    """un golpe corto y grave"""
    m = []
    fase = 0.0
    for i in range(1600):
        f = 140 - i * 0.05
        fase += f / 8000
        m.append(int(90 * (1 - i / 1600) * (1 if fase % 1 < 0.5 else -1)))
    return m


def sonido_meta():
    """la meta: un arpegio que sube"""
    m = []
    fase = 0.0
    for nota in (523, 659, 784, 1047, 1319):
        for i in range(1100):
            fase += nota / 8000
            m.append(int(70 * (1 - i / 1400) * (1 if fase % 1 < 0.5 else -1)))
    return m


def sonido_salida():
    """el pitido de salida"""
    m = []
    for i in range(2400):
        f = 880 if i < 1200 else 1760
        m.append(int(80 * (1 if (i * f // 4000) % 2 else -1) * (1 - (i % 1200) / 1600)))
    return m


def moto(dir_):
    os.makedirs(dir_, exist_ok=True)
    pal = paleta_led()
    ilbm(os.path.join(dir_, "tiles.iff"), tileset_moto(), pal, 4, 16, 0)
    # los dibujos de Sprites que Mapas corta en tiles ("Añadir una imagen..."), en este orden, tras los de LEDs
    for nombre, img in (("car", coche()), ("bus", autobus()), ("lamp", farola()), ("logo", rotulo()),
                        ("gameover", rotulo_texto("GAME OVER", [ROJO])),
                        ("youwin", rotulo_texto("YOU WIN", [AMARILLO, VERDE, CIAN]))):
        ilbm(os.path.join(dir_, nombre + ".iff"), img, pal, 4, len(img[0]), 0)     # (un fotograma, como en Sprites)
    ilbm(os.path.join(dir_, "player.iff"), moto_imagen(CIAN), pal, 4, 48, 0)
    ilbm(os.path.join(dir_, "rival.iff"), moto_imagen(ROJO), pal, 4, 48, 0)
    for i, (tramos, ancho) in enumerate(zip(NIVELES, (230, 300, 380))):
        nivel(tramos, ancho).guardar(os.path.join(dir_, "level%d.fmap" % (i + 1)))
    pantalla_titulo().guardar(os.path.join(dir_, "title.fmap"))
    pantalla_rotulo(T_GAME_OVER).guardar(os.path.join(dir_, "gameover.fmap"))
    pantalla_rotulo(T_YOU_WIN).guardar(os.path.join(dir_, "win.fmap"))
    svx(os.path.join(dir_, "crash.8svx"), sonido_motor_choque(), 8000)
    svx(os.path.join(dir_, "land.8svx"), sonido_aterrizar(), 8000)
    svx(os.path.join(dir_, "finish.8svx"), sonido_meta(), 8000)
    svx(os.path.join(dir_, "start.8svx"), sonido_salida(), 8000)


if __name__ == "__main__":
    que, dir_ = sys.argv[1], sys.argv[2]
    {"plataformas": plataformas, "iso": iso, "moto": moto}[que](dir_)
