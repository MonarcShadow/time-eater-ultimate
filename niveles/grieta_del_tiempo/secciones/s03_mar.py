# 3. Mar en llamas: Seaside Hill + lava de Crisis City + tornado (~20 s)
from base import *  # noqa: F401,F403


def mar(t, cada=26):
    """Placa de mar de Seaside Hill bajo la pista (visual)."""
    for s in range(0, int(t.largo) + 1, cada):
        with en(t, s):
            visual(0, 0, -2.5, (30, 150, 0.2), "agua")                        # 0.8.2: material de agua


CUEVA = [None]


def pared_falsa(tramo):
    """Ruta secreta 2 (0.8.4, como los muros rompibles de los originales y de Unleashed Project): en este tramo el
    muro derecho de 3 m es solo visual y se atraviesa. Una grieta morada lo delata. Guarda en CUEVA dónde empieza la
    cueva (fuera del borde, a mitad del tramo)."""
    for s in range(0, int(tramo.largo), 2):
        x0, y0, z0, th0 = tramo.estado(s)
        x1, y1, z1, th1 = tramo.estado(min(tramo.largo, s + 2))
        a = (x0 + 17 * math.sin(th0), y0 - 17 * math.cos(th0), z0)
        b = (x1 + 17 * math.sin(th1), y1 - 17 * math.cos(th1), z1)
        for orden in ((a, b), (b, a)):                                   # dos caras, como los muros normales
            p, q = orden
            SOLO_VISUAL.quad(p, q, (q[0], q[1], q[2] + 3.0), (p[0], p[1], p[2] + 3.0), "ssh", None)
    with en(tramo, tramo.largo / 2):
        visual(0, -16.8, 0.5, (0.6, 0.1, 2.0), "costura")                # la grieta que lo delata
        CUEVA[0] = (K.x, K.y, K.z, K.th)


def cueva_secreta(inicio, destino, rumbo_destino):
    """La cueva tras la pared falsa (0.8.4): pasillo de roca con techo, un tramo de agua con lanzaderas (como las de
    Seaside Hill), anillos, y una salida que vuelve a la ruta tras el hueco de la rampa (más corta que la curva y la
    rampa). Ramal: no suma tiempo."""
    guardado = (K.x, K.y, K.z, K.th, K.pend)
    K.x, K.y, K.z, K.th = inicio
    try:
        with ramal("s3_cueva", 0, -21.5, 0, -10, tipo="secreta"):
            carretera(6, ancho=10, mat="ssh", mat_muro="ssz", muros=3.0, muro_izq=0)   # entrada desde la curva
            t = carretera(18, ancho=10, mat="ssh", mat_muro="ssz", muros=3.0)
            anillos(4, 22, cada=3, tramo=t)
            agua(0, 30, ancho=10, variante="B")
            plataforma_movil(1.5, 0, 0.3, tipo="lanzadera", hasta=(28.5, 0, 0.3), velocidad=4, espera=1.5)
            anillos(2, 28, cada=3, arriba=0.8)
            K.avanzar(30)
            t2 = carretera(10, ancho=10, mat="ssh", mat_muro="ssz", muros=3.0)
            with en(t2, 5):
                super_anillo(0, 0, 1.2)                                  # 0.9.0: premio de la ruta secreta
                anillo_rojo(3.5, 0, 1.5)                                 # 0.10.0
            # salida al aire libre, sin muros: termina sobre el aterrizaje de la rampa
            t3 = carretera_hacia(destino, rumbo_destino, ancho=10, mat="ssh", muros=0, tangente_fin=10.0)
            anillos_en(t3, 6, t3.largo - 8, 5)
            for tt in (t, t2):                                          # techo de roca (solo visual) cada 6 m
                for s in range(0, int(tt.largo) + 1, 6):
                    with en(tt, s):
                        visual(0, 0, 7.0, (2.5, 14.0, 1.2), "ssh")
            with en(t, 0):
                for s in range(0, 54, 6):                                # el techo también sobre el agua
                    visual(24 + s, 0, 7.0, (2.5, 14.0, 1.2), "ssh")
    finally:
        K.x, K.y, K.z, K.th, K.pend = guardado


def construir():
    seccion("3 Mar en llamas")
    costura(14)
    # pasarela recta sobre el mar con dos tramos de agua de 30 m que se cruzan corriendo con panel o boost (0.7.4;
    # agua de Seaside Hill sea02, confirmada en la 0.7.5, ver base.AGUA). Pawns con lanza y dos manchas de lava.
    def postes(t, *ss):
        for s in ss:
            with en(t, s):
                tubo((0, 14, -3), (0, 14, 8), 1.4, "ssh", n=8)
                tubo((0, -14, -3), (0, -14, 8), 1.4, "ssh", n=8)

    for n, (largo, enemigos_s) in enumerate(((40, (12,)), (40, (10,)))):
        t = carretera(largo, ancho=20, mat="ssh", muros=0.6)
        mar(t)
        for s in enemigos_s:
            with en(t, s):
                enemigo("ssh", 0, -4 if n == 0 else 4)
        anillos(6, largo - 2, cada=6, tramo=t)
        postes(t, largo - 10)
        with en(t, largo - 8):
            dash_panel(0)                                   # coger velocidad antes del agua
        ritmo("rapido")
        agua(0, 30, ancho=20, variante="B")
        anillos(2, 28, cada=3, arriba=0.8)
        # 0.8.3: lanzadera sobre el agua por el lado (como las de Seaside Hill), para cruzar sin boost
        lado_l = 7.0 if n == 0 else -7.0
        plataforma_movil(1.5, lado_l, 0.3, tipo="lanzadera", hasta=(28.5, lado_l, 0.3), velocidad=4, espera=2)
        visual(-0.1, 0, 0.03, (0.4, 20, 0.02), "costura")   # marca del inicio del agua
        K.avanzar(30)
        sumar_tiempo(30 / VEL["rapido"], 30)
        ritmo("3d")
    t = carretera(60, ancho=20, mat="ssh", muros=0.6)
    mar(t)
    with en(t, 40):
        enemigo("ssh", 0, -3)
    for s, lado in ((15, 5), (45, -6)):
        with en(t, s):
            charco_dano(0, lado, 8, 5)
    anillos(5, 55, cada=6, tramo=t)
    postes(t, 30)
    # barra de giro (IronPole3D, nuevo en 0.7.6): hueco de 18 m con la barra en el centro, 3 m por encima; el borde de
    # llegada está 4 m más alto. Homing a la barra, girar y salir con salto. Con GIMMICKS_NUEVOS = 0, hueco de 7 m.
    if gimmicks_activos():                                  # largo, altura y lado en ajustes.conf (BARRA_GIRO_*)
        barra_giro(9, arriba=AJUSTES["BARRA_GIRO_ALTO"], largo=AJUSTES["BARRA_GIRO_LARGO"], lado=AJUSTES["BARRA_GIRO_LADO"])
        anillos(-4, 6, cada=2.5, arriba=1.5)
        suelo_muerte(0, 18, ancho=40, profundidad=15)
        K.avanzar(18, 4.0)
        sumar_tiempo(18 / VEL["3d"] + 1.5, 18)
    else:
        suelo_muerte(0, 7, ancho=40, profundidad=15)
        K.avanzar(7)
        sumar_tiempo(7 / VEL["3d"], 7)
    t = carretera(20, ancho=20, mat="ssh", muros=0.6)
    mar(t)
    # curva a la izquierda sin paneles y con muro exterior (derecho) de 3 m; después, recta con panel y rampa
    # 0.8.4: la curva va en tres tramos; en el del medio (s 60-74) el muro derecho es falso (solo visual): por ahí se
    # entra a la cueva secreta
    g = 35.0 / 130.0
    t_c1 = carretera(60, ancho=34, giro_grados=60 * g, mat="ssh", mat_muro="ssh", muros=0.6, muro_der=3.0)
    t_c2 = carretera(14, ancho=34, giro_grados=14 * g, mat="ssh", mat_muro="ssh", muros=0.6, muro_der=0.0)
    t_c3 = carretera(56, ancho=34, giro_grados=56 * g, mat="ssh", mat_muro="ssh", muros=0.6, muro_der=3.0)
    t = Tramos(t_c1, t_c2, t_c3)
    for tt in (t_c1, t_c2, t_c3):
        mar(tt)
    pared_falsa(t_c2)
    for s, lado in ((20, -6), (45, 8), (70, -3), (95, 10), (118, -8)):           # manchas de lava de Crisis City: hacen daño
        with t.en(s):
            charco_dano(0, lado, 10, 7)
    for s, lado in ((35, 13), (85, -14), (120, 12)):                             # pilares de las ruinas (uno ya sin color)
        with t.en(s):
            tubo((0, lado, -3), (0, lado, 10), 1.6, "blanco" if s == 120 else "ssh", n=8)
            decorado(0, lado, 10, (4.5, 4.5, 1), "blanco" if s == 120 else "ssh")
    with t.en(110):                                                            # tornado de Crisis City
        for k in range(6):
            tubo((0, -36, -10 + k * 11), (2 * math.sin(k), -36 + 2 * math.cos(k), 1 + k * 11), 3 + k * 1.6, "csc", solido=False, n=9)
    with t.en(80):
        decorado(0, 30, -10, (6, 6, 25), "ghz")                                 # puente de Green Hill arrastrado
    anillos_en(t, 10, 125, 6)
    t = carretera(50, ancho=34, mat="ssh", muros=0.6)                           # recta final: panel y rampa alineados
    mar(t, 30)
    anillos(5, 30, cada=5, tramo=t)
    with en(t, 32):
        dash_panel(0)
    with en(t, 47):
        rampa_salto(0, boost=60, normal=60)                                     # calibrada para el hueco de 28 m
    suelo_muerte(0, 40, ancho=50, profundidad=20)
    K.avanzar(28)
    cueva_secreta(CUEVA[0], K.frame(-3, -4, 0), K.th)
    # aterrizaje y costa en llamas (nuevo en 0.7.0): curva con Takers de Crisis City, luego ruinas en 2D
    t = carretera(40, ancho=20, mat="ssh", muros=0.6)
    mar(t)
    t = carretera(160, ancho=20, giro_grados=-30, mat="csc", mat_muro="ssh", muros=0.6, muro_izq=3.0)
    mar(t, 32)
    for s, lado in ((40, 4), (100, -4)):
        with en(t, s):
            enemigo("csc", 0, lado)
    for s, lado in ((60, -6), (125, 5)):
        with en(t, s):
            charco_dano(0, lado, 8, 5)
    anillos(10, 150, cada=7, tramo=t)
    with en(t, 80):
        for k in range(5):
            tubo((0, 40, -10 + k * 11), (2 * math.cos(k), 40 + 2 * math.sin(k), 1 + k * 11), 3 + k * 1.4, "csc", solido=False, n=9)
    t = carretera(30, ancho=16, mat="ssh")
    tramo_2d("s3_2d", (0, 1.5, 0, 1.5, 0), mats=("ssh", "csc"), mat_salida="ssh", enemigos="ssh")
