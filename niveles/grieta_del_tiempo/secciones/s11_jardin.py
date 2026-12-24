# 11. Jardín de cristal (nueva en 0.7.0): fábrica-jardín de Planet Wisp con ruinas de Sky Sanctuary; alterna 3D,
# un 2D largo, plataformas giratorias de adorno y un quickstep entre cristales (~30 s)
from base import *  # noqa: F401,F403


def cristales(t, cada=18):
    for k, s in enumerate(range(6, int(t.largo), cada)):
        with en(t, s):
            lado = 13 if k % 2 else -13
            tubo((0, lado, -2), (1.5, lado * 1.15, 9 + (k % 3) * 3), 1.2, "pla", n=5)
            decorado(0, -lado * 1.2, -6, (5, 5, 7), "ssz")


def atajo_canon(t_av, t_curva, t_llegada):
    """Atajo (0.10.0, como los cañones de Jungle Joyride en Unleashed Project): un SelectCanon a la derecha del
    principio de la avenida. Si se acierta la pulsación dispara fuerte (CANON_FUERZA) hacia una plataforma CANON_ALTO
    m más arriba, de la que sale un riel que pasa por encima de la avenida, de los islotes y de la curva y acaba en
    la carretera de la tirolina. Si se falla (CANON_FUERZA_FALLO) cae a la avenida: ruta normal."""
    if AJUSTES["S11_CANON"] < 0.5:
        return
    ALTO = AJUSTES["CANON_ALTO"]
    LADO = -6.0
    with en(t_av, 10):
        canon(0, LADO, 0.5)
        obj("Ring", CAMPOS_RING, -3, LADO, 1.0)
        obj("Ring", CAMPOS_RING, -6, LADO, 1.0)
    with en(t_av, 26):
        with ramal("s11_canon", 0, LADO, ALTO, tipo="alta"):
            t = carretera(22, ancho=10, mat="pla", mat_muro="ssz", muros=0.6)
            anillos(4, 20, cada=4, tramo=t)
            sumar_tiempo(2.0)                                         # el cañón
            inicio = K.frame(1.0, 0, 0.35)
    pts = [inicio]
    pts += puntos_tramo(t_av, 50.0, t_av.largo, LADO, ALTO + 0.35)[1:]
    x0, y0, z0, th0 = t_av.estado(t_av.largo)
    x1, y1, z1, th1 = t_curva.estado(0.0)
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 6.0))
    for k in range(1, n):
        f = k / n
        pts.append((x0 + (x1 - x0) * f - LADO * math.sin(th0), y0 + (y1 - y0) * f + LADO * math.cos(th0),
                    z0 + (z1 - z0) * f + ALTO + 0.35))
    pts += puntos_tramo(t_curva, 0.0, t_curva.largo, LADO,
                        lambda s: ALTO + 0.35 + (2.0 - ALTO) * suave((s - t_curva.largo + 50.0) / 50.0))
    for s in (4.0, 8.0, 12.0):
        x, y, z, th = t_llegada.estado(s)
        h = 2.0 + (0.5 - 2.0) * (s - 4.0) / 8.0
        pts.append((x - LADO * 0.5 * math.sin(th), y + LADO * 0.5 * math.cos(th), z + h))
    riel_grind("s11_riel_canon@GR", pts)
    grind_dash(tuple(a + (b - a) * 0.5 for a, b in zip(pts[0], pts[1])), velocidad=60,
               giro=math.atan2(pts[1][1] - pts[0][1], pts[1][0] - pts[0][0]) - K.th)
    for p in pts[3:-3:3]:
        obj("Ring", CAMPOS_RING, pos=(p[0], p[1], p[2] + 1.0))
    with en(t_llegada, 16):
        super_anillo(0, -3, 1.2)
    largo = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    registrar_ramal("s11_canon", pts, segundos=largo / 55.0)


def construir():
    seccion("11 Jardín de cristal")
    costura(16)
    t = carretera(160, ancho=16, giro_grados=-30, mat="pla", mat_muro="ssz", muros=1.0, muro_izq=3.0)  # curva a la derecha
    cristales(t)
    for s, lado in ((50, 3), (110, -3)):
        with en(t, s):
            enemigo("pla", 0, lado)
    anillos(10, 150, cada=7, tramo=t)
    t = carretera(40, ancho=14, mat="pla")
    t = tramo_2d("s11_2d", (0, 1.5, 3.0, 4.5, 3.0, 1.5, 3.0, 1.5, 0, 1.5), mats=("pla", "ssz"), mat_salida="ssz", enemigos="pla")
    # pozo de salto en pared en 2D (nuevo en 0.7.4): se sube 14 m rebotando entre dos paredes de Planet Wisp
    carretera(30, ancho=14, mat="ssz")
    pozo_pared_2d("s11_pared", alto=14, mat="pla", mat_panel="cpz")
    t = carretera(120, ancho=18, mat="ssz", muros=0.8)
    t_av = t
    cristales(t, 24)
    for s, lado in ((35, 7), (85, -7)):
        with en(t, s):
            plataforma_giratoria(0, lado, 4)
    for s, zona, lado in ((55, "sph", 0), (100, "ssz", 3)):
        with en(t, s):
            enemigo(zona, 0, lado)
    anillos(10, 110, cada=6, tramo=t)
    # 0.8.3: ascensores de Planet Wisp (vaivén vertical) con anillos arriba, junto a los bordes
    for s, lado in ((20, -6), (70, 6)):
        with en(t, s):
            plataforma_movil(0, lado, 1.0, tipo="vaiven", amplitud=3.0, ciclo=0.25)
            for h in (7.5, 9.0, 10.5):
                obj("Ring", CAMPOS_RING, 0, lado, h)
    plataformas_3d(4, largo=16, hueco=6, ancho=10, mats=("pla", "ssz"), dz=(0, 1.0, -1.0), enemigos="pla")
    t = carretera(100, ancho=16, giro_grados=30, mat="ssz", muros=1.0, muro_der=3.0)   # curva a la izquierda
    t_curva = t
    cristales(t, 25)
    anillos(10, 90, cada=6, tramo=t)
    # tirolina (nuevo en 0.7.4): 60 m bajando 15 m entre dos invernaderos
    t = carretera(20, ancho=16, mat="pla")
    atajo_canon(t_av, t_curva, t)
    tirolina("s11_tirolina", 60, 15, llegada=30, ancho=16, mat="pla")
    t = quickstep("s11_qs", 200, dz=-15, mat="pla", mat_muro="ssz")
    for s, lado in ((35, -4), (55, 4), (75, 0), (95, -4), (115, 4), (135, 0), (160, -4)):   # cristales en los carriles
        with en(t, s):
            tubo((0, lado, 0), (0, lado, 2.2), 1.0, "pla", n=5)
    for s in (15, 85, 150):
        anillos(s, s + 10, cada=2.5, tramo=t)
    carretera(40, ancho=16, mat="ssz")
