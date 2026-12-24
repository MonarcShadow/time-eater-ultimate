# 5. Autopista entre nubes (nueva en 0.7.0): carretera nocturna de Speed Highway flotando sobre las nubes de
# Sky Sanctuary, con Spinners, nubes que rebotan hacia anillos, un riel y letreros en 2D (~25 s)
from base import *  # noqa: F401,F403


def farolas(t, cada=20):
    for k, s in enumerate(range(5, int(t.largo), cada)):
        with en(t, s):
            lado = 10.5 if k % 2 else -10.5
            tubo((0, lado, 0), (0, lado, 7), 0.3, "sph", n=6)
            decorado(0, lado * 0.9, 7, (1.2, 2.5, 0.4), "sph")
            visual(0, -lado * 1.6, -14, (14, 10, 3), "ssz")     # nubes de Sky Sanctuary bajo la autopista


def nubes_bonus(t, posiciones, lado=7.0):
    for s in posiciones:
        with en(t, s):
            nube(0, lado, 0.5)
            for h in (6, 9, 12):
                obj("Ring", CAMPOS_RING, 0, lado, h)


def ruta_alta(t_recta, t_curva, lado=-6.0, alto=12.0):
    """Ruta alta por riel (0.8.3): por el carril derecho de la recta sale un riel bajo con un panel de grind que sube
    a 'alto' m en 40 m, sigue por encima de la recta y de la curva a la derecha (con anillos) y baja a la carretera al
    final de la curva. Más rápida que abajo (grind a 60) y sin enemigos. Las farolas llegan a 7,4 m: el riel pasa
    por encima."""
    def perfil_recta(s):
        return 0.6 + (alto - 0.6) * suave((s - 8.0) / 40.0)

    def perfil_curva(s):
        return alto + (0.5 - alto) * suave((s - 115.0) / 35.0)
    pts = puntos_tramo(t_recta, 8.0, t_recta.largo, lado, perfil_recta)
    pts += puntos_tramo(t_curva, 0.0, 150.0, lado, perfil_curva)[1:]
    riel_grind("s5_ruta_alta@GR", pts)
    largo = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    registrar_ramal("s5_ruta_alta", pts, tipo="alta", segundos=largo / 70.0)
    for s in (0.0, 2.5, 5.0):                             # 0.9.0: anillos guía hacia el principio del riel
        with en(t_recta, s):
            obj("Ring", CAMPOS_RING, 0, lado, 0.8)
    medio = pts[len(pts) // 2]
    super_anillo(0, pos=(medio[0], medio[1], medio[2] + 1.4))       # premio sobre el tramo alto
    rumbo = math.atan2(pts[1][1] - pts[0][1], pts[1][0] - pts[0][0])
    grind_dash(tuple(a + (b - a) * 0.4 for a, b in zip(pts[0], pts[1])), giro=rumbo - K.th)
    # 0.10.0: dos paneles más a 75 en el tramo alto: la ruta alta debe ahorrar >= 2 s (regla de Unleashed Project)
    for f in (0.33, 0.66):
        i = int(len(pts) * f)
        a, b = pts[i], pts[i + 1]
        grind_dash(tuple(x + (y - x) * 0.5 for x, y in zip(a, b)), velocidad=75,
                   giro=math.atan2(b[1] - a[1], b[0] - a[0]) - K.th)
    for k, p in enumerate(pts[12:-10:2]):                 # anillos sobre el tramo alto
        obj("Ring", CAMPOS_RING, pos=(p[0], p[1], p[2] + 1.0))


def construir():
    seccion("5 Autopista entre nubes")
    costura(18)
    ritmo("rapido")
    t = carretera(60, ancho=18, mat="sph", muros=1.0)
    farolas(t)
    with en(t, 15):
        dash_panel(0)
    anillos(20, 55, cada=5, tramo=t)
    t = carretera(160, ancho=18, giro_grados=30, mat="sph", muros=1.0, muro_der=3.0)    # curva a la izquierda, sin paneles
    farolas(t)
    for s, lado in ((40, 4), (100, -4)):
        with en(t, s):
            enemigo("sph", 0, lado)
    anillos(10, 150, cada=8, tramo=t)
    t = carretera(120, ancho=18, mat="sph", muros=1.0)
    t_recta = t
    farolas(t)
    for s in (10, 60):
        with en(t, s):
            dash_panel(0, -3)
    nubes_bonus(t, (30, 90))
    with en(t, 75):
        enemigo("sph", 0, -4)
    t = carretera(160, ancho=18, giro_grados=-30, mat="sph", muros=1.0, muro_izq=3.0)  # curva a la derecha, sin paneles
    farolas(t)
    ruta_alta(t_recta, t)
    with en(t, 80):
        enemigo("ssz", 0, 3)
    anillos(10, 150, cada=8, tramo=t)
    ritmo("3d")
    t = carretera(30, ancho=16, mat="sph")
    # riel de la autopista: baja 10 m sobre las nubes
    # 66 m: margen sin huecos antes del cambio a 2D. Loop vertical de radio 8 a mitad del riel (nuevo en 0.7.7)
    t = riel("s5_riel", 120, 10, plataforma_final=66, mat="ssz", vuelta=8, desplazamiento=4)
    anillos(5, 30, cada=5, tramo=t)
    # letreros en 2D
    t = tramo_2d("s5_2d", (0, 1.5, 3.0, 1.5, 0, 1.5, 0), mats=("sph", "ssz"), mat_salida="ssz", enemigos="sph")
    t = carretera(150, ancho=16, mat="ssz", muros=0.8)
    for s, zona, lado in ((50, "ssz", 4), (100, "sph", -4)):
        with en(t, s):
            enemigo(zona, 0, lado)
    nubes_bonus(t, (70, 120), lado=-6)
    anillos(10, 140, cada=7, tramo=t)
    for s in (25, 75, 125):
        with en(t, s):
            tubo((0, 13, -18), (0, 13, 9), 2.0, "ssz", n=8)
