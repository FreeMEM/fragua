"""Plasma Requiem: escenario de la fase 1, "Entrañas de hierro" (cueva orgánica-biomecánica), y el fondo lejano.

Todo se calcula periódico (se repite en horizontal cada 256 píxeles y la pared cada 128 en los dos ejes), a 2x, con
un campo de alturas y luces de colores; luego se reduce a píxel. Devuelve colores en coma flotante y máscaras.
"""
import numpy as np
from comun import ruido_fbm, celdas, desenfocar, normales, reducir

S = 2                     # sobremuestreo
ANCHO = 256               # periodo horizontal del techo, el suelo y el fondo lejano (16 tiles)


def _luz(n, d):
    d = np.asarray(d, np.float64)
    d = d / np.linalg.norm(d)
    return np.clip((n * d).sum(-1), 0, 1)


def _spec(n, d, e):
    d = np.asarray(d, np.float64)
    h = d / np.linalg.norm(d) + np.array([0, 0, 1.0])
    h /= np.linalg.norm(h)
    return np.clip((n * h).sum(-1), 0, 1) ** e


def _borde(semilla, base, amp):
    """Contorno periódico de la roca (en píxeles a 2x): ondas suaves y gotas (estalactitas)."""
    rng = np.random.default_rng(semilla)
    W = ANCHO * S
    x = np.arange(W) / W * 2 * np.pi
    e = base * S + amp * S * (0.55 * np.sin(x + rng.random() * 6) + 0.3 * np.sin(3 * x + rng.random() * 6)
                              + 0.15 * np.sin(5 * x + rng.random() * 6))
    xs = np.arange(W)
    for _ in range(7):
        c = rng.random() * W
        w = (6 + rng.random() * 10) * S
        h = (8 + rng.random() * 14) * S
        dx = np.abs(xs - c); dx = np.minimum(dx, W - dx)
        e += h * np.exp(-(dx / w) ** 2)
    return e


def _distancia(e, H, arriba):
    """Distancia (a 2x) al contorno y = e(x); positiva dentro de la roca."""
    W = len(e)
    y = np.arange(H)[:, None].astype(np.float64)
    R = 36 * S
    d = np.full((H, W), 1e9)
    for dx in range(-R, R + 1, 2):
        ee = np.roll(e, -dx)[None, :]
        d = np.minimum(d, np.sqrt(dx * dx + (y - ee) ** 2))
    dentro = (y < e[None, :]) if arriba else (y > e[None, :])
    return np.where(dentro, d, -d), dentro


def roca(semilla, arriba=True, alto=80):
    """Techo (arriba=True) o suelo de la cueva: devuelve (rgb, máscara de roca, sombra que echa sobre la pared)."""
    W, H = ANCHO * S, alto * S
    base = 44 if arriba else alto - 44
    e = _borde(semilla, base if arriba else base, 12)
    if not arriba:
        e = 2 * base * S - e     # el suelo sube hacia el centro
    d, dentro = _distancia(e, H, arriba)
    dp = d / S                   # distancia en píxeles finales
    # volumen: canto redondeado (tubo de radio 16) y, más dentro, carne con bultos
    r0 = 16.0
    t = np.clip(dp / r0, 0, 1)
    h = np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1)) * 10
    f1, f2 = celdas(H, W, 34, semilla + 1, (1.0, 1.3))
    bultos = np.clip(1 - f1 / (22 * S), 0, 1) ** 0.7 * 9
    surco = np.clip((f2 - f1) / (4 * S), 0, 1)
    bultos = bultos * (0.35 + 0.65 * surco)
    fb = ruido_fbm(H, W, 3.2, semilla + 2)
    fino = ruido_fbm(H, W, 1.6, semilla + 3)
    h = h + bultos * t + fb * 4 + fino * 0.5
    # tubos de hierro que siguen el contorno, con abrazaderas cada 32 píxeles
    metal = np.zeros((H, W), bool)
    xs = np.arange(W)[None, :] / S
    for d0, w in ((7.0, 2.6), (19.0, 3.4)):
        u = (dp - d0) / w
        en = (np.abs(u) < 1) & (np.sin(xs * 2 * np.pi * (3 if d0 < 10 else 2) / ANCHO + d0) > -0.35)
        tubo = np.sqrt(np.clip(1 - u * u, 0, 1)) * w * 1.1
        abraz = ((xs + d0 * 3) % 32 < 4) & en
        tubo = tubo + abraz * 1.4
        h = np.where(en & dentro, np.maximum(h, h * 0.4 + tubo + 9), h)
        metal |= en & dentro
    # vetas de lava en los surcos y botones de neón
    vena = 1 - np.abs(2 * ruido_fbm(H, W, 2.6, semilla + 4) - 1)
    lava = (vena > 0.955) & dentro & ~metal & (dp > 6) & (surco < 0.55)
    neon = np.zeros((H, W), bool)
    rng = np.random.default_rng(semilla + 5)
    yy, xx = np.mgrid[0:H, 0:W]
    for _ in range(6):
        cx, cy = rng.random() * W, None
        col = int(cx) % W
        # el botón va en el tubo de dentro, a lo largo del contorno
        fila = np.argmin(np.abs(dp[:, col] - 19.0) + (~dentro[:, col]) * 1e3)
        cy = fila
        dx = np.abs(xx - cx); dx = np.minimum(dx, W - dx)
        rr = np.sqrt(dx ** 2 + (yy - cy) ** 2) / S
        neon |= rr < 2.6
        h = np.where(rr < 2.6, h + np.sqrt(np.clip(1 - (rr / 2.6) ** 2, 0, 1)) * 3, h)
    h = desenfocar(h, 1)
    n = normales(h, 0.9)
    # luces: clave rosada desde arriba a la izquierda, lava roja desde abajo, cian desde la derecha
    up = -1 if arriba else 1
    clave = _luz(n, (-0.45, -0.7, 0.55))
    lava_l = _luz(n, (0.15, 0.85, 0.5))
    cian = _luz(n, (0.85, -0.1, 0.5))
    ao = np.clip(1 - (desenfocar(h, 6) - h) * 0.12, 0.25, 1)
    prof = np.clip(1 - np.clip(dp - 18, 0, 60) / 70, 0.35, 1)
    # albedo: carne violeta con manchas magenta y zonas casi negras
    mancha = ruido_fbm(H, W, 2.4, semilla + 6)
    alb = np.stack([0.42 + 0.25 * mancha, 0.14 + 0.06 * mancha, 0.42 + 0.1 * mancha], -1)
    alb = alb * (0.65 + 0.35 * fb[..., None])
    alb_m = np.array([0.32, 0.34, 0.42])
    alb = np.where(metal[..., None], alb_m, alb)
    col = (alb * (clave[..., None] * np.array([0.95, 0.82, 0.9]) * 0.95
                  + lava_l[..., None] * np.array([1.0, 0.3, 0.12]) * (0.85 if arriba else 0.35) * (1 - 0.7 * t[..., None])
                  + cian[..., None] * np.array([0.25, 0.75, 1.0]) * 0.4
                  + np.array([0.12, 0.06, 0.16])) * ao[..., None])
    esp = np.where(metal, 1.0, 0.35)
    col += esp[..., None] * (_spec(n, (-0.45, -0.7, 0.55), np.where(metal, 30, 14))[..., None] * np.array([1.0, 0.9, 0.95])
                             + _spec(n, (0.15, 0.85, 0.5), 20)[..., None] * np.array([1.0, 0.4, 0.15]) * 0.8
                             + _spec(n, (0.85, -0.1, 0.5), 30)[..., None] * np.array([0.3, 0.9, 1.0]) * 0.8)
    col *= prof[..., None]
    # emisivos y su resplandor
    brillo = np.zeros((H, W, 3))
    brillo[lava] = (1.0, 0.45, 0.08)
    brillo[neon] = (0.3, 1.0, 1.0)
    halo = np.stack([desenfocar(brillo[..., i], 3) for i in range(3)], -1)
    col = col + halo * 1.2 * dentro[..., None]
    col = np.where(lava[..., None], np.array([1.0, 0.62, 0.18]) * (0.7 + 0.3 * vena[..., None]), col)
    col = np.where(neon[..., None], np.array([0.55, 1.0, 1.0]), col)
    # sombra que la roca echa sobre la pared de detrás (fuera de la roca, cerca del contorno)
    sombra = np.clip(1 - np.clip(-dp, 0, 14) / 14, 0, 1) * (~dentro)
    rgb = reducir(np.clip(col, 0, 1.2), S)
    masc = reducir(dentro.astype(float), S) > 0.5
    return np.clip(rgb, 0, 1), masc, reducir(sombra, S)


def pared(semilla=40, lado=128):
    """Pared del fondo de la cueva: periódica en los dos ejes, oscura y de poco contraste (que se lean los BOBs)."""
    W = H = lado * S
    f1, f2 = celdas(H, W, 18, semilla, (1.0, 1.0))
    bultos = np.clip(1 - f1 / (26 * S), 0, 1) ** 1.5
    junta = np.clip((f2 - f1) / (9 * S), 0, 1) ** 0.7
    fb = ruido_fbm(H, W, 3.0, semilla + 1)
    h = bultos * 9 * junta + fb * 6 + ruido_fbm(H, W, 1.8, semilla + 2) * 0.4
    # tendones que bajan ondulando (periódicos: casan arriba y abajo)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    for x0, fase, a in ((20, 0.0, 6), (84, 2.0, 8)):
        xc = (x0 + a * np.sin(yy / H * 2 * np.pi * 2 + fase)) * S
        dx = np.abs(xx - xc); dx = np.minimum(dx, W - dx)
        u = dx / (3.5 * S)
        h = np.where(u < 1, np.maximum(h, h * 0.5 + np.sqrt(np.clip(1 - u * u, 0, 1)) * 5 + 3), h)
    h = desenfocar(h, 1)
    n = normales(h, 0.8)
    clave = _luz(n, (-0.45, -0.7, 0.55))
    rojo = _luz(n, (0.1, 0.9, 0.4))
    cian = _luz(n, (0.9, -0.2, 0.4))
    ao = np.clip(1 - (desenfocar(h, 5) - h) * 0.15, 0.3, 1)
    alb = np.stack([0.24 + 0.1 * fb, 0.1 + 0.04 * fb, 0.3 + 0.08 * fb], -1)
    col = alb * (clave[..., None] * np.array([0.75, 0.6, 0.85]) * 0.75 + rojo[..., None] * np.array([0.9, 0.25, 0.2]) * 0.45
                 + cian[..., None] * np.array([0.2, 0.55, 0.9]) * 0.35 + 0.1) * ao[..., None]
    col += _spec(n, (-0.45, -0.7, 0.55), 16)[..., None] * np.array([0.35, 0.25, 0.4]) * 0.5
    # esporas que brillan, pocas
    rng = np.random.default_rng(semilla + 9)
    for _ in range(5):
        cx, cy = rng.random() * W, rng.random() * H
        dx = np.abs(xx - cx); dx = np.minimum(dx, W - dx)
        dy = np.abs(yy - cy); dy = np.minimum(dy, H - dy)
        rr = np.sqrt(dx ** 2 + dy ** 2) / S
        col += (np.clip(1 - rr / 5, 0, 1) ** 2)[..., None] * np.array([0.2, 0.5, 0.45]) * 0.8
        col = np.where((rr < 1.2)[..., None], np.array([0.5, 1.0, 0.85]), col)
    return np.clip(reducir(col, S), 0, 1)


def lejano(semilla=70, alto=96):
    """Fondo lejano (franja de parallax): agujas, arcos y una cúpula de costillas a contraluz del horizonte."""
    W, H = ANCHO * S, alto * S
    rng = np.random.default_rng(semilla)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    dist = np.full((H, W), 1e9)     # distancia con signo a las formas (negativa dentro), en px a 2x
    nx = np.zeros((H, W))           # "normal" horizontal para dar volumen de cilindro
    capa = np.zeros((H, W))         # 0 = cerca, 1 = lejos (más bruma)

    def pon(dd, ndx, lejos):
        nonlocal dist, nx, capa
        m = dd < dist
        dist = np.where(m, dd, dist)
        nx = np.where(m, ndx, nx)
        capa = np.where(m, lejos, capa)

    def dxp(cx):
        d = xx - cx
        return (d + W / 2) % W - W / 2

    # agujas lejanas y cercanas
    for i in range(14):
        cx = rng.random() * W
        lejos = 1.0 if i < 8 else 0.4
        alto_a = (30 + rng.random() * 55) * S * (0.7 if lejos > 0.5 else 1.0)
        base_w = (5 + rng.random() * 7) * S * (0.7 if lejos > 0.5 else 1.0)
        dx = dxp(cx)
        tope = H - alto_a
        frac = np.clip((yy - tope) / alto_a, 0, 1)
        ancho = base_w * (0.15 + 0.85 * frac ** 0.7)
        # anillos: la aguja se ensancha cada tanto (vértebras)
        ancho = ancho * (1 + 0.25 * (np.sin(yy / (5 * S) + i) > 0.6))
        dd = np.where(yy >= tope, np.abs(dx) - ancho, 1e9)
        pon(dd, np.clip(dx / np.maximum(ancho, 1), -1, 1), lejos)
    # arcos (costillas gigantes)
    for i in range(3):
        cx = rng.random() * W
        r = (40 + rng.random() * 25) * S
        g = (3 + rng.random() * 2) * S
        cy = H + r * 0.15
        dx = dxp(cx)
        rr = np.sqrt(dx ** 2 + (yy - cy) ** 2)
        dd = np.abs(rr - r) - g
        pon(dd, np.clip((rr - r) / g, -1, 1) * 0.6, 0.7)
    # cúpula de costillas
    cx = W * 0.62
    dx = dxp(cx)
    rr = np.sqrt((dx / 1.6) ** 2 + (yy - H) ** 2)
    dd = rr - 34 * S
    pon(dd, np.clip(dx / (34 * S * 1.6), -1, 1), 0.55)
    dentro = dist < 0
    # luz: contraluz rojo-anaranjado desde el horizonte (abajo), cian frío arriba, bruma con la altura y la capa
    nz = np.sqrt(np.clip(1 - nx ** 2, 0, 1))
    altura = 1 - yy / H
    borde_l = np.clip(nx, 0, 1) ** 2 * 0.5 + np.clip(-nx, 0, 1) ** 3 * 0.9
    base = np.array([0.13, 0.07, 0.2])
    col = base[None, None] * (0.6 + 0.4 * nz[..., None])
    col = col + borde_l[..., None] * np.array([1.0, 0.35, 0.2]) * (0.4 + 0.6 * (1 - altura))[..., None]
    col = col + np.clip(nx, 0, 1)[..., None] ** 4 * np.array([0.2, 0.6, 0.9]) * 0.35 * altura[..., None]
    # bruma: lo lejano se aclara hacia el color del cielo
    bruma = np.array([0.33, 0.12, 0.3])
    col = col * (1 - 0.55 * capa[..., None]) + bruma * 0.55 * capa[..., None]
    # ventanas encendidas
    luces = (ruido_fbm(H, W, 0.5, semilla + 3) > 0.83) & dentro & (capa < 0.8) & (np.abs(nx) < 0.6)
    col = np.where(luces[..., None], np.array([1.0, 0.75, 0.3]), col)
    # abajo, todo se funde en la bruma del horizonte
    fundido = np.clip((yy / H - 0.62) / 0.38, 0, 1)
    col = col * (1 - fundido[..., None]) + np.array([0.42, 0.1, 0.22]) * fundido[..., None]
    rgb = np.clip(reducir(col, S), 0, 1)
    alfa = reducir(dentro.astype(float), S)
    fund = reducir(fundido, S)
    return rgb, alfa, fund
