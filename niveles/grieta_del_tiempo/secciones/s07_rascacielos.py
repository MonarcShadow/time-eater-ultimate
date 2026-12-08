# 7. Rascacielos invertido: Speed Highway + fachada de Chemical Plant + cascada de Green Hill (~20 s)
from base import *  # noqa: F401,F403


def riel_azoteas(t_bajada, t_llano, lado=-4.0, alto=12.0):
    """Ruta secreta 1 (0.8.4, como los SpringFake de Unleashed Project junto a la recompensa): un resorte disimulado
    junto al muro derecho, al empezar la bajada, lanza a un riel de azoteas 'alto' m sobre la fachada. Baja con ella,
    pasa por encima del llano y del escalón de 8 m (el resorte del llano) y deja a Sonic sobre la plataforma de
    arriba: se salta el escalón y lleva una fila de anillos."""
    with en(t_bajada, 18):
        resorte_falso(0, lado - 1.0, 0, velocidad=AJUSTES["SECRETO_RESORTE"], mantener=6)
    pts = puntos_tramo(t_bajada, 22.0, t_bajada.largo, lado, alto)
    fin = puntos_tramo(t_llano, 0.0, t_llano.largo, lado, lambda s: alto - (alto - 9.0) * suave(s / t_llano.largo))
    pts += fin[1:]
    x, y, z, th = t_llano.estado(t_llano.largo)                         # 10 m sobre la plataforma del escalón
    for d in (4.0, 8.0, 10.0):
        pts.append((x + d * math.cos(th) - lado * math.sin(th), y + d * math.sin(th) + lado * math.cos(th),
                    z + 9.0 - 0.2 * d))
    riel_grind("s7_riel_azoteas@GR", pts)
    registrar_ramal("s7_secreto_azoteas", pts)
    for p in pts[2:-3:2]:
        obj("Ring", CAMPOS_RING, pos=(p[0], p[1], p[2] + 1.0))
    for p in pts[3:-3:12]:                                              # antenas de las azoteas (sin colisión)
        SOLO_VISUAL.prisma((p[0], p[1] - 2.5, p[2] - 6), (p[0], p[1] - 2.5, p[2] + 3), 0.12, "sph", n=4)


def construir():
    seccion("7 Rascacielos invertido")
    t = carretera(15, ancho=14, mat="sph")
    with en(t, 12):
        costura(14)
    ritmo("rapido")
    t = carretera(150, ancho=14, dz=-60, mat="cpz", mat_muro="sph")          # bajada empinada por la "fachada"
    for s in range(6, 150, 12):
        with en(t, s):
            for lado in (-8.6, 8.6):
                visual(0, lado, -1.0, (5, 0.3, 2.4), "sph")
    for s in (40, 100):
        with en(t, s):
            tubo((0, -14, -20), (0, -14, 6), 4.0, "cpz", n=12)
    for s in (10, 50, 90, 130):
        with en(t, s):
            dash_panel(0)
    anillos(20, 140, cada=8, tramo=t)
    for s in (30, 80, 125):
        with en(t, s):
            decorado(0, -9, 0, (1.5, 1.5, 4), "sph")
    with en(t, 110):
        decorado(0, 20, -60, (14, 6, 50), "ghz")                              # cascada de Green Hill al costado
        visual(0, 16.9, -58, (8, 0.3, 48), "ssh")
    t_bajada = t
    ritmo("3d")
    t_llano = carretera(35, ancho=14, mat="ghz")
    riel_azoteas(t_bajada, t_llano)
    resorte_vertical(-3, 0, 0, velocidad=42, mantener=8)                      # escalón de 8 m (calibrado en el juego)
    plataforma(0, 0, 8, 30, 14, alto=8, mat="sph")
    K.avanzar(30)
    K.z += 8
    sumar_tiempo(2, 30)

    # segunda fachada (nuevo en 0.7.0): quickstep cuesta abajo entre ventanas y tanques, con coches en los carriles
    t = quickstep("s7_qs", 200, dz=-30, mat="sph", mat_muro="cpz")
    for s, lado in ((35, 4), (55, -4), (80, 0), (100, 4), (125, -4), (145, 0), (160, 4)):
        with en(t, s):
            decorado(0, lado, 0, (3.5, 2.2, 1.6), "sph")
    for s in (20, 70, 115, 170):
        anillos(s, s + 10, cada=2.5, tramo=t, lado=-4 if s % 2 else 4)
    for s in range(10, 200, 20):
        with en(t, s):
            for lado in (-9, 9):
                visual(0, lado, 1.0, (6, 0.3, 3), "sph")
    for s in (60, 140):
        with en(t, s):
            tubo((0, 15, -25), (0, 15, 8), 4.0, "cpz", n=12)
    t = carretera(70, ancho=16, mat="cpz")
    for s, zona, lado in ((5, "cte", 4), (15, "cpz", -4)):     # fuera del margen del cambio a 2D (a 58 m)
        with en(t, s):
            enemigo(zona, 0, lado)
    # bajada en 2D por los andamios de la fachada
    tramo_2d("s7_2d", (0, -1.5, -3.0, -1.5, -3.0, -4.5, -6.0), mats=("sph", "cpz"), tubos="cpz", mat_salida="sph", enemigos="sph")
