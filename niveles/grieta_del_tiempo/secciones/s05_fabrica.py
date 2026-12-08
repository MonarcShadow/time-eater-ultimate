# 5. Fábrica dentro de la torre: Planet Wisp + Rooftop Run + Chemical Plant (2D, subida) (~30 s)
from base import *  # noqa: F401,F403


R_PARED = 10.0          # radio de las dos curvas de la subida por la pared
VERTICAL = 4.0          # metros de pared vertical entre las curvas (subida total: 2 radios + esto = 24 m)


def perfil_pared(paso=10):
    """Puntos (u, w) del recorrido de la subida (u adelante, w arriba) y la normal hacia el lado de Sonic: cuarto de tubo
    cóncavo, pared vertical y borde convexo, que acaba en horizontal hacia adelante a 2R + VERTICAL de altura."""
    r = R_PARED
    pts = []
    for k in range(paso + 1):                                    # cóncava: centro (0, r)
        a = math.pi / 2 * k / paso
        pts.append(((r * math.sin(a), r - r * math.cos(a)), (-math.sin(a), math.cos(a))))
    pts.append(((r, r + VERTICAL), (-1.0, 0.0)))                  # vertical
    for k in range(1, paso + 1):                                 # convexa: centro (2r, r + VERTICAL)
        b = math.pi / 2 * k / paso
        pts.append(((2 * r - r * math.cos(b), r + VERTICAL + r * math.sin(b)), (-math.cos(b), math.sin(b))))
    return pts


def subida_pared(ancho=8.0, mat="euc"):
    """Ruta de la pared (0.8.3): desde el cursor (sobre un carril de 'ancho' m), cuarto de tubo, pared vertical y borde
    convexo, todo sólido de 1 m de grosor, con una spline @DP de dos rieles en modo dash (como el loop) y un
    AutorunStartCollision para que la velocidad alcance aunque no se use el boost."""
    perfil = perfil_pared()

    def P(u, w, v):
        return K.frame(u, v, w)
    largo_arco = [0.0]
    for (a, _), (b, _) in zip(perfil, perfil[1:]):
        largo_arco.append(largo_arco[-1] + math.dist(a, b))
    for i in range(len(perfil) - 1):
        (u0, w0), n0 = perfil[i]
        (u1, w1), n1 = perfil[i + 1]
        nm = ((n0[0] + n1[0]) / 2, (n0[1] + n1[1]) / 2)
        um, wm = (u0 + u1) / 2, (w0 + w1) / 2
        lado_sonic = P(um + nm[0] * 3, wm + nm[1] * 3, 0)
        detras = P(um - nm[0] * 3, wm - nm[1] * 3, 0)
        h = ancho / 2
        pista = [P(u0, w0, -h), P(u1, w1, -h), P(u1, w1, h), P(u0, w0, h)]
        e0 = (u0 - n0[0], w0 - n0[1])
        e1 = (u1 - n1[0], w1 - n1[1])
        dorso = [P(*e0, -h), P(*e1, -h), P(*e1, h), P(*e0, h)]
        s0, s1 = largo_arco[i] / 4, largo_arco[i + 1] / 4
        SOLIDO.cara(pista, mat, [(s0, -h / 4), (s1, -h / 4), (s1, h / 4), (s0, h / 4)], hacia=lado_sonic, variante="liso")
        SOLIDO.cara(dorso, mat, hacia=detras, variante="pared")
        for v in (-h, h):
            fuera = P(um, wm, v * 3)
            SOLIDO.cara([P(u0, w0, v), P(u1, w1, v), P(*e1, v), P(*e0, v)], mat, hacia=fuera, variante="pared")
    alto = 2 * R_PARED + VERTICAL
    rieles = []
    for v in (-(ancho / 2 - 1), ancho / 2 - 1):
        rieles.append([P(-16, 0, v), P(-8, 0, v)] + [P(u + n[0] * 0.0, w, v) for (u, w), n in perfil]
                      + [P(2 * R_PARED + 8, alto, v), P(2 * R_PARED + 16, alto, v)])
    CURVAS.append(("s5_pared@DP", rieles))
    for (u, w), n in perfil[2:-2]:                                # anillos 1 m sobre la pista
        obj("Ring", CAMPOS_RING, pos=P(u + n[0], w + n[1], 0))
    cambio_modo("ChangeMode_3DtoDash", -12, ancho=ancho + 4, alto=25, extra=EXTRA_DASH)
    vel = AJUSTES["PARED_AUTORUN_VELOCIDAD"]
    obj("AutorunStartCollision", f"<Collision_Height>25</Collision_Height><Collision_Width>{ancho + 4:g}</Collision_Width>"
        "<EaseTime>1</EaseTime><GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow>"
        f"<IsForceToGround>false</IsForceToGround><KeepTime>{largo_arco[-1] / vel + 1.5:.2f}</KeepTime><Range>100</Range>"
        f"<Speed>{vel:g}</Speed><ToPathEaseTime>0.4</ToPathEaseTime><Type>0</Type>", -10.0, 0.0, 0.0, q=q_yaw())
    obj("AutorunFinishCollision", f"<Collision_Height>25</Collision_Height><Collision_Width>{ancho + 4:g}</Collision_Width>"
        "<GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow><Range>100</Range>",
        2 * R_PARED + 10, 0.0, alto, q=q_yaw())
    cambio_modo("ChangeMode_3DtoDash", 2 * R_PARED + 12, salida=True, ancho=ancho + 4, alto=25, extra=EXTRA_DASH,
                arriba=alto)
    return alto


def construir():
    seccion("5 Fábrica dentro de la torre")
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
        with ramal("s5_pared", 0, 18, 0):
            carretera(38, ancho=18, ancho_final=8, mat="pla", muros=2.5, muro_der=0)
            t_c = carretera(40, ancho=8, mat="euc", muros=2.5)                    # con muro: la torre queda a 1 m
            for s in (6, 22):
                with en(t_c, s):
                    dash_panel(0)
            anillos(8, 30, cada=4, tramo=t_c)
            alto = subida_pared()
            plataforma(2 * R_PARED, 0, alto, 36, 8, alto=1.5, mat="euc")             # arriba, hasta pasar la pared
            plataforma(2 * R_PARED + 6, -7, alto, 30, 6, alto=1.5, mat="euc")        # al pasillo (borde izq. 8)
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
    curva_recta("s5_2d@SV", -12, 50, rieles=(-10.0, 10.0))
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
    tramo_2d("s5_2d_b", (0, -1.5, -3.0, -1.5, -3.0, -4.5, -3.0, -4.5), mats=("pla", "cpz"), tubos="cpz", mat_salida="pla", enemigos="pla")
