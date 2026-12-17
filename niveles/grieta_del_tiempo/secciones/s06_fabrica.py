# 6. Fábrica dentro de la torre: Planet Wisp + Rooftop Run + Chemical Plant (2D, subida) (~30 s)
from base import *  # noqa: F401,F403


# 0.9.0: la ruta de la pared usa subida_torre (base.py), la receta de la torre del reloj de euc200: modo Forward con
# control de gravedad, autorun, quickstep por la pared y RainbowRing arriba (hasta la 0.8.2: cuarto de tubo + borde
# convexo en modo dash con una spline @DP).
R_PARED = 6.0           # radio del cuarto de tubo al pie de la pared
ALTO_PARED = 24.0       # metros hasta el pasillo de arriba


def construir():
    seccion("6 Fábrica dentro de la torre")
    costura(16)
    # nave de la fábrica (nuevo en 0.7.0): Pawns de Planet Wisp entre cintas transportadoras y prensas
    # 0.8.3: la nave va en dos tramos; en los últimos 38 m no tiene muro izquierdo: por ahí sale la ruta de la pared
    t_a = carretera(112, ancho=18, mat="pla", mat_muro="euc", muros=2.5)
    t_b = carretera(38, ancho=18, mat="pla", mat_muro="euc", muros=2.5, muro_izq=0)
    t = Tramos(t_a, t_b)
    for s, lado in ((40, 4), (80, -4), (120, 3)):
        with t.en(s):
            enemigo("pla", 0, lado)
    for s in range(15, 150, 30):
        with t.en(s):
            visual(0, 7.5, 0.02, (20, 2.5, 0.05), "pla")           # cintas transportadoras (adorno)
            decorado(0, -12, 0, (6, 4, 10), "pla")                  # máquinas a un lado
            decorado(0, 0, 14, (4, 18, 1.2), "euc")                 # vigas del techo
    anillos_en(t, 10, 140, 6)
    # ruta de la pared (0.8.3, alternativa a la escalera 2D): por la izquierda de la nave a un carril que rodea la
    # torre por fuera (más allá de su pared del fondo, a lado 11-13) y sube 24 m por la pared hasta el pasillo de
    # arriba. Carril en lado 14-22 (centro 18).
    with en(t_b, 0):
        with ramal("s6_pared", 0, 18, 0):
            for k in range(5):                                  # 0.9.0: anillos guía desde la nave hacia la salida
                obj("Ring", CAMPOS_RING, 3 + 4 * k, -8 + 2 * k, 0.8)
            carretera(38, ancho=18, ancho_final=8, mat="pla", muros=2.5, muro_der=0)
            t_c = carretera(40, ancho=8, mat="euc", muros=2.5)                    # con muro: la torre queda a 1 m
            for s in (6, 22):
                with en(t_c, s):
                    dash_panel(0)
            anillos(8, 30, cada=4, tramo=t_c)
            alto = subida_torre("s6_pared", ALTO_PARED, ancho=8.0, mat="euc", radio=R_PARED,
                                velocidad=AJUSTES["PARED_AUTORUN_VELOCIDAD"], salida=9.0)
            plataforma(R_PARED, 0, alto, 50, 8, alto=1.5, mat="euc")                # arriba, hasta pasar la pared
            plataforma(26, -7, alto, 30, 6, alto=1.5, mat="euc")                    # al pasillo (borde izq. 8)
            super_anillo(40, 0, alto + 1.2)                                         # recompensa de la ruta
            marcar_ramal(K.frame(56, -7, alto))
    # suelo de entrada a la torre: embudo de 18 a 6 m (0.7.17) para llegar centrado a los escalones de 6 m. Paredes de
    # 2,5 m: el cambio a 2D va 8 m antes del final y, con CAMARA_2D_DISTANCIA 20, unas de 4 m taparían a Sonic
    carretera(30, ancho=18, ancho_final=6, mat="euc", muros=2.5, muro_solido=True)

    # torre (probada en el juego): escalera hacia adelante en 2D con resortes
    plataforma(0, 0, 0, 34, 10, alto=2, mat="euc")                # suelo de la torre bajo la escalera (si caes, vuelves al resorte)
    # paredes de la torre. La del lado de la cámara 2D (lado −) va más allá de la cámara (0.7.13: a −12 tapaba la
    # subida con CAMARA_2D_DISTANCIA = 20), con una losa de suelo hasta ella para no caer antes del cambio a 2D
    lado_cam = -(AJUSTES["CAMARA_2D_DISTANCIA"] + 4)
    decorado(-15, lado_cam, 0, (30, 2, 45), "euc")
    plataforma(-30, (-10 + lado_cam) / 2, 0, 30, -10 - lado_cam + 1, alto=2, mat="euc")
    decorado(-15, 12, 0, (30, 2, 45), "euc")
    decorado(17, 12, 0, (34, 2, 45), "euc")                       # la pared del fondo sigue a lo largo de la escalera
    costura(18, -29)
    izq = (-math.sin(K.th), math.cos(K.th), 0.0)
    for ad, alt, radio, mat_e in ((-24, 8, 5, "euc"), (-12, 19, 7, "pla"), (-2, 9, 4, "pla"),
                                  (8, 30, 6, "euc"), (18, 14, 5, "cpz"), (26, 38, 4, "euc")):
        lados = (lado_cam + 1.3, 10.7) if ad < 0 else (10.7,)              # engranajes del reloj / de la fábrica en las paredes
        for lado in lados:
            SOLO_VISUAL.disco(K.frame(ad + (3 if lado > 0 else 0), lado, alt), radio, izq, mat_e, n=12, grosor=0.5)
    # 0.7.16: la franja 2D (rieles @SV) mide 20 m: con rieles a ±1 m, entrando por un lado la cámara pasaba a 2D pero
    # Sonic seguía moviéndose en 3D. 0.7.17: escalones de nuevo de 6 m (a 20 se veían raros), con el embudo delante y
    # una fila de 3 resortes a lo ancho.
    a_2d(-8, ancho_camino=20)
    curva_recta("s6_2d@SV", -12, 50, rieles=(-10.0, 10.0))
    FILA = (-2, 0, 2)
    for lado in FILA:
        resorte_vertical(-4, lado, 0, velocidad=26)
    escalones = [(0, 6, 8), (6, 12, 8), (12, 18, 8), (18, 24, 14)]           # (inicio, altura, largo)
    for i, (ini, h, largo) in enumerate(escalones):
        plataforma(ini, 0, h, largo, 6, alto=1.2, mat="pla" if i % 2 == 0 else "cpz")
        anillos(ini + 1, ini + largo - 1, cada=2.0, arriba=h + 1.0)
        if i < len(escalones) - 1:
            ultimo = i == len(escalones) - 2
            for lado in FILA:
                resorte_vertical(ini + 2, lado, h, velocidad=32 if ultimo else 26, mantener=7 if ultimo else 5)
    decorado(26, 0, 31, (6, 6, 1.5), "pla")                                   # "prensa" de Planet Wisp sobre la salida
    a_2d(40, salida=True, arriba=24, ancho_camino=20)                                          # salida a 3D ya en la carretera de arriba
    K.avanzar(32)
    K.z += 24
    sumar_tiempo(10, 60)                                                      # la subida en 2D

    # pasillo de engranajes en lo alto (nuevo en 0.7.0) y bajada en 2D por las máquinas
    # 0.8.3: los primeros 34 m sin muro izquierdo, por donde llega la ruta de la pared
    t = Tramos(carretera(34, ancho=16, mat="euc", mat_muro="pla", muros=1.5, muro_izq=0),
               carretera(146, ancho=16, mat="euc", mat_muro="pla", muros=1.5))
    for s, zona, lado in ((50, "euc", -3), (95, "pla", 3), (140, "euc", 3)):
        with t.en(s):
            enemigo(zona, 0, lado)
    for s in range(20, 180, 40):
        with t.en(s):
            if s > 34:
                SOLO_VISUAL.disco(K.frame(0, 11, 6), 5, (-math.sin(K.th), math.cos(K.th), 0.0), "euc", n=12, grosor=0.5)
            tubo((0, -10, -12), (0, -10, 8), 1.5, "cpz")
    anillos_en(t, 10, 170, 6)
    t = carretera(30, ancho=16, mat="pla")
    tramo_2d("s6_2d_b", (0, -1.5, -3.0, -1.5, -3.0, -4.5, -3.0, -4.5), mats=("pla", "cpz"), tubos="cpz", mat_salida="pla", enemigos="pla")
