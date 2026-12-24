# 2. Calle sobre las ruinas: City Escape + Sky Sanctuary + Egg Fighters de Rooftop Run (~30 s)
from base import *  # noqa: F401,F403


ALTO_POZO = 14.0


def pozo_paredes(t_av):
    """Ruta alta (0.10.0, como los saltos entre paredes de Savannah Citadel): un callejón a la derecha del principio
    de la avenida con un pozo de salto en pared (bloque colgado detrás, pared delante, WallJumpBlock en las dos caras,
    lo probado en 2D desde la 0.7.5, más el TriangleJumpCollision de Unleashed Project) que sube ALTO_POZO m.
    Devuelve el punto de salida del riel (encima de la pared) o None."""
    if AJUSTES["S2_PAREDES"] < 0.5:
        return None
    LADO = -11.0
    with en(t_av, 0):
        K.x, K.y, K.z = K.frame(0, LADO, 0)
        with ramal("s2_paredes", 0, 0, 0, tipo="alta"):
            plataforma(-2, 0, 0, 22, 4, alto=2, mat="cte")                              # suelo del callejón
            plataforma(2, 0, ALTO_POZO + 3, 4, 4, alto=ALTO_POZO - 0.5, mat="cte")      # bloque colgado (3,5..)
            plataforma(14, 0, ALTO_POZO, 6, 4, alto=ALTO_POZO + 2, mat="cte")           # pared delantera y techo
            plataforma(6, 2.25, ALTO_POZO + 3, 8, 0.5, alto=ALTO_POZO + 3, mat="ssz")   # paredes del pozo
            plataforma(-2, -2.25, ALTO_POZO + 3, 22, 0.5, alto=ALTO_POZO + 3, mat="ssz")
            anillos(-1, 4, cada=1.5, arriba=0.8)
            if gimmicks_activos():
                panel_pared(14 - 0.05, 0.05, ALTO_POZO - 0.05, 3.0, mira_atras=True)
                panel_pared(6 + 0.05, 3.55, ALTO_POZO + 2.95, 3.0, mira_atras=False)
            salto_triangulo(10, 0, 0, 8, 4, ALTO_POZO + 3)
            for h in (4, 8, 12):
                obj("Ring", CAMPOS_RING, 10, 0, h)
            marcar_ramal(K.frame(10, 0, ALTO_POZO))
            sumar_tiempo(4.0)                                                           # saltos en el pozo
            return K.frame(17, 0, ALTO_POZO + 0.5)


def riel_sobre_2d(inicio, t_av, t_recta, e0, t_salida):
    """Riel de la ruta alta de la sección 2 (0.10.0): desde lo alto del pozo sube a 16 m sobre la avenida, la sigue,
    se abre a LADO_2D m (fuera de los activadores y de la cámara del 2D, que miden 30 m de ancho) y pasa por encima del
    tramo 2D hasta la carretera de salida, donde acaba 0,5 m sobre el suelo. Se salta el 2D entero."""
    ALTO, LADO_2D = 16.0, -21.0

    def alto_av(s):
        return 14.5 + (ALTO - 14.5) * suave((s - 17.0) / 15.0)
    pts = [inicio]
    pts += puntos_tramo(t_av, 22.0, t_av.largo, -6.0, alto_av)[1:]
    # recta: del lado -6 al LADO_2D (puntos_tramo no admite un lado variable: se calcula a mano)
    for k in range(1, 16):
        s = t_recta.largo * k / 15
        x, y, z, th = t_recta.estado(s)
        lado = -6.0 + (LADO_2D + 6.0) * suave(s / t_recta.largo)
        pts.append((x - lado * math.sin(th), y + lado * math.cos(th), z + ALTO))
    x0, y0, z0, th0 = e0
    xs, ys, zs, ths = t_salida.estado(0.0)
    largo_2d = math.hypot(xs - x0, ys - y0)
    n = max(2, int(largo_2d / 6.0))
    for k in range(1, n + 1):
        f = k / n
        x, y = x0 + (xs - x0) * f, y0 + (ys - y0) * f
        z = z0 + (zs - z0) * f + ALTO - 2.0 * f
        pts.append((x - LADO_2D * math.sin(th0), y + LADO_2D * math.cos(th0), z))
    for s in (6.0, 10.0, 14.0, 18.0, 22.0, 26.0, 30.0, 34.0, 38.0):
        x, y, z, th = t_salida.estado(s)
        f = suave((s - 6.0) / 32.0)
        lado = LADO_2D + (-3.0 - LADO_2D) * f
        pts.append((x - lado * math.sin(th), y + lado * math.cos(th), z + (ALTO - 2.0) + (0.5 - ALTO + 2.0) * f))
    for s in (41.0, 44.0):
        x, y, z, th = t_salida.estado(s)
        pts.append((x + 3.0 * math.sin(th), y - 3.0 * math.cos(th), z + 0.5))
    riel_grind("s2_riel_paredes@GR", pts)
    grind_dash(tuple(a + (b - a) * 0.5 for a, b in zip(pts[1], pts[2])), velocidad=60,
               giro=math.atan2(pts[2][1] - pts[1][1], pts[2][0] - pts[1][0]) - K.th)
    for p in pts[3:-3:3]:
        obj("Ring", CAMPOS_RING, pos=(p[0], p[1], p[2] + 1.0))
    with en(t_salida, 46):
        super_anillo(0, -3, 1.2)
    largo = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    registrar_ramal("s2_paredes", pts, tipo="alta", segundos=largo / 55.0)


def construir():
    seccion("2 Calle sobre las ruinas")
    costura(14)
    t = carretera(20, ancho=16, mat="cte")
    with en(t, 6):
        egg_fighter(0, 3.5)
    t = quickstep("s2_qs", 200, dz=-25, mat="cte", mat_muro="ssz")
    for s, lado in ((30, -4), (50, 4), (70, 0), (90, -4), (105, 4), (120, 0), (140, -4), (155, 4)):   # "autos" por carril
        with en(t, s):
            decorado(0, lado, 0, (3.5, 2.2, 1.6), "cte")
    for s in (15, 60, 100, 130, 170):
        anillos(s, s + 10, cada=2.5, tramo=t)
    for s in (40, 110, 180):                                     # columnas de las ruinas de Sky Sanctuary a los lados
        with en(t, s):
            tubo((0, -11, -20), (0, -11, 10), 2.0, "ssz", n=8)
            tubo((8, 11, -20), (8, 11, 14), 2.0, "ssz", n=8)
    for k, s in enumerate(range(10, 200, 24)):                   # fachadas de City Escape cosidas a trozos de ruina blanca
        with en(t, s):
            for lado in (-17, 17):
                alto_e = 14 + ((k * 7 + (3 if lado > 0 else 0)) % 5) * 4
                decorado(0, lado, -8, (18, 8, 8 + alto_e), "cte")
                decorado(0, lado, alto_e, (12, 6, 5), "ssz")
                visual(0, lado - (4.1 if lado > 0 else -4.1), 3, (10, 0.1, 4), "sph")   # ventanas iluminadas
    with en(t, 186):
        dash_panel(0)
    with en(t, 197):
        rampa_salto(0, boost=65.1, normal=65.1, angulo=1)        # hueco de 22 m: 68/62 llegaba justo al borde; 0.8.1: con boost igual que sin boost
    # islas de asfalto sobre las nubes (huecos entre islas)
    suelo_muerte(0, 120, ancho=40, profundidad=25)
    K.avanzar(22)
    ritmo("plataformas")
    for i in range(3):
        t = carretera(18, ancho=12, mat="cte" if i % 2 == 0 else "ssz", muros=0)
        anillos(4, 14, cada=2.5, tramo=t)
        with en(t, 9):
            decorado(0, 0, -12, (10, 8, 10), "ssz")                # ruina flotante bajo la isla
            tubo((0, -7.5, -30), (0, -7.5, 4), 1.2, "ssz", n=8)    # columna rota a un lado
            visual(-9.6, 3, -1.5, (1.5, 3, 1.2), "cte", 20)        # trozos de asfalto desprendidos (sin colisión)
            visual(9.8, -2, -2.5, (1.2, 2.5, 1.0), "cte", -15)
        K.avanzar(9)
    ritmo("3d")
    t = carretera(25, ancho=14, mat="ssz")
    with en(t, 10):
        egg_fighter(0, -3)
    with en(t, 18):
        egg_fighter(0, 3)

    # plaza de ruinas (nuevo en 0.7.0): Egg Robos de Sky Sanctuary, nubes que rebotan hacia anillos (opcionales)
    # y una plataforma giratoria de adorno a un lado. Nada de esto hace falta para avanzar.
    t = carretera(120, ancho=24, giro_grados=20, mat="ssz", muros=0.8, muro_der=3.0)
    anillos(10, 110, cada=6, tramo=t)
    for s, lado in ((30, 5), (70, -5), (100, 5)):
        with en(t, s):
            enemigo("ssz", 0, lado)
    for s in (40, 58):
        with en(t, s):
            nube(0, -8, 0.5)
            for h in (6, 9, 12):
                obj("Ring", CAMPOS_RING, 0, -8, h)
    with en(t, 85):
        plataforma_giratoria(0, 8, 4)
    for s in (20, 60, 100):
        with en(t, s):
            tubo((0, 14, -20), (0, 14, 12), 2.2, "ssz", n=8)
            decorado(0, 14, 12, (6, 6, 1.5), "ssz")
    # avenida de City Escape con GunHunters
    t = carretera(100, ancho=16, giro_grados=-20, mat="cte", mat_muro="cte", muro_izq=3.0)
    t_av = t
    inicio_riel = pozo_paredes(t_av)
    for s, lado in ((35, -4), (75, 4)):
        with en(t, s):
            enemigo("cte", 0, lado)
    anillos(10, 90, cada=5, tramo=t)
    for k, s in enumerate(range(8, 100, 20)):
        with en(t, s):
            for lado in (-15, 15):
                if k == 0 and lado < 0 and inicio_riel:                    # 0.10.0: ahí va el callejón del pozo
                    continue
                decorado(0, lado, -6, (16, 6, 16 + (k * 5) % 12), "cte")
    t = carretera(60, ancho=16, mat="cte")
    t_recta = t
    with en(t, 5):                                    # fuera del margen del cambio a 2D (a 48 m)
        enemigo("euc", 0, 3)
    e0 = (K.x, K.y, K.z, K.th)
    # 2D sobre las ruinas
    t_salida = tramo_2d("s2_2d", (0, 1.5, 0, 1.5, 3.0, 1.5, 0), mats=("ssz", "cte"), mat_salida="ssz", enemigos="ssz")
    if inicio_riel:
        riel_sobre_2d(inicio_riel, t_av, t_recta, e0, t_salida)
