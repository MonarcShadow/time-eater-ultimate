# 10. Persecución desincronizada: tejados de Rooftop Run que colapsan como Sky Sanctuary (~20 s)
from base import *  # noqa: F401,F403


def tejados(n, primero=0, enemigos=False, calle=None):
    """Tejados de 26 m separados por huecos de 7 m que se saltan sin ayuda.
    calle (0.8.3) = (i, j): bajo el hueco que sigue al tejado i no hay vacío sino una calle de Spagonia CALLE_BAJADA m
    más abajo (ruta lenta para quien se cae), que sigue bajo los tejados y sube por el hueco que sigue al tejado j."""
    inicio_calle = None
    for i in range(primero, primero + n):
        t = carretera(26, ancho=14, mat="euc" if i % 2 == 0 else "ssz", muros=0.5, mat_muro="cte")
        anillos(4, 20, cada=4, tramo=t)
        if i % 2 == 1:
            with en(t, 6):
                dash_panel(0)
        elif enemigos:
            with en(t, 15):
                enemigo("euc" if i % 4 == 0 else "cte", 0, 3 if i % 4 == 0 else -3)
        with en(t, 13):
            decorado(0, -10, -20, (16, 4, 18), "euc")                         # fachadas de Spagonia
            decorado(0, 12, -22, (20, 8, 16 + 3 * (i % 5)), "euc")             # casas vecinas más bajas, con chimenea
            decorado(4, 12, -6 + 3 * (i % 5), (1.4, 1.4, 3), "cte")
        with en(t, 21):
            decorado(0, 5.6 if i % 2 else -5.6, 0, (1.2, 1.2, 2.6), "cte")    # chimenea en el borde del tejado
        # rampa en el borde (0.7.4): yendo rápido (panel o boost) lanza al tejado siguiente sin saltar.
        # 8 m de ancho y centrada: quedan 3 m a cada lado para saltar normal. Altura y ángulo en ajustes.conf
        # (a 45° se salía demasiado alto, prueba de la 0.7.4).
        alto_rampa = AJUSTES["RAMPA_TEJADO_ALTO"]
        largo_rampa = alto_rampa / math.tan(math.radians(max(5.0, min(80.0, AJUSTES["RAMPA_TEJADO_ANGULO"]))))
        with en(t, 26 - largo_rampa):
            cuna(0, 0, largo_rampa, 8, alto_rampa, "cte")
        if i == 0:
            with en(t, 1):
                costura(14)
        if calle and calle[0] <= i <= calle[1]:
            if i == calle[0]:
                inicio_calle = (K.x, K.y, K.z, K.th)
            suelo_muerte(0, 7, ancho=40, profundidad=CALLE_BAJADA + 25)      # por debajo de la calle
        else:
            suelo_muerte(0, 7, ancho=40, profundidad=18)
        K.avanzar(7)
        sumar_tiempo(7 / VEL["3d"], 7)
    if inicio_calle:
        calle_spagonia(inicio_calle, (calle[1] - calle[0]) * 33.0)


CALLE_BAJADA = AJUSTES["CALLE_BAJADA"]


def calle_spagonia(inicio, hasta_subida):
    """Ruta lenta bajo los tejados (0.8.3): calle de 12 m, CALLE_BAJADA m bajo el borde del hueco donde se cae, desde
    10 m antes de ese hueco hasta pasado el hueco de subida ('hasta_subida' m después). Con dos enemigos de tierra y
    anillos. Para volver: un resorte en la calle lleva a una repisa bajo el hueco de subida y otro resorte en la repisa
    saca por el hueco; en el aire se avanza hasta el tejado siguiente."""
    guardado = (K.x, K.y, K.z, K.th, K.pend)
    K.x, K.y, K.z, K.th = inicio
    RAMALES_POR_RESORTE.add("s10_calle")                                      # vuelve con los dos resortes
    try:
        with ramal("s10_calle", -10.0, 0.0, -CALLE_BAJADA, tipo="baja"):
            largo = 10.0 + hasta_subida + 7.0 + 8.0
            t = carretera(largo, ancho=12, mat="euc", muros=2.5, mat_muro="cte")
            anillos(14, hasta_subida - 4, cada=4, tramo=t)
            for s, lado in ((10.0 + hasta_subida * 0.35, 3), (10.0 + hasta_subida * 0.7, -3)):
                with en(t, s):
                    enemigo("euc", 0, lado)
            for s in range(20, int(largo) - 10, 30):                          # faroles y ropa tendida
                with en(t, s):
                    tubo((0, 5.4, 0), (0, 5.4, 4.5), 0.15, "cte", n=6)
                    visual(0, 0, 8.0, (0.3, 11.0, 0.05), "cte")
            x_sub = 10.0 + hasta_subida                                       # inicio del hueco de subida
            with en(t, x_sub - 14.0):
                super_anillo(0, 0, 1.2)                                       # 0.9.0: premio de la ruta lenta
            with en(t, x_sub - 7.0):
                resorte_vertical(0, 0, 0, velocidad=AJUSTES["CALLE_RESORTE"], mantener=4)
            # repisa bajo el hueco (tope a media altura) con el segundo resorte
            with en(t, x_sub):
                plataforma(0.5, 0, CALLE_BAJADA / 2, 5.0, 8.0, alto=1.0, mat="cte")
                resorte_vertical(3.0, 0, CALLE_BAJADA / 2, velocidad=AJUSTES["CALLE_RESORTE"], mantener=4)
            suelo_muerte(-12, largo + 14, ancho=40, profundidad=25)
            sumar_tiempo(3.5)                       # 0.10.0: la caída (18 m) y los dos resortes para volver
    finally:
        K.x, K.y, K.z, K.th, K.pend = guardado


def ruta_globos(inicio, llegada):
    """Ruta alta de globos (0.10.0, idea del usuario con los Balloon de Rooftop Run). Sale del primer tejado de la
    segunda tanda, a LADO m del eje: homing a un globo; en lo alto del rebote, una fila de light dash que va recta y se
    curva hacia arriba hasta quedar vertical; GLOBO_CADENA globos más (cada uno GLOBO_SEPARACION m más adelante y 5 m
    más alto) y un riel que pasa por encima de los tejados y del desafío aéreo y acaba sobre el tejado de llegada
    ('llegada', el tramo con el panel de dash). En el riel, un anillo rojo que se coge saltando.
    Si Sonic falla un globo cae al tejado o a la calle de abajo (s10_calle), que ya vuelve sola."""
    if AJUSTES["GLOBOS_RUTA"] < 0.5:
        return
    guardado = (K.x, K.y, K.z, K.th, K.pend)
    K.x, K.y, K.z, K.th = inicio
    try:
        LADO = -5.0
        reb, R = AJUSTES["GLOBO_REBOTE"], AJUSTES["GLOBO_LD_RADIO"]
        vert, sep = AJUSTES["GLOBO_LD_VERTICAL"], AJUSTES["GLOBO_SEPARACION"]
        n_cadena = max(1, int(round(AJUSTES["GLOBO_CADENA"])))
        pts_ramal = [K.frame(0, LADO, 0)]
        for a, h in ((1.0, 1.0), (3.0, 2.2), (5.0, 3.4)):                 # anillos guía en arco hacia el globo
            obj("Ring", CAMPOS_RING, a, LADO, h)
        X1, Z1 = 8.0, 6.0
        globo(X1, LADO, Z1)
        pts_ramal.append(K.frame(X1, LADO, Z1))
        # light dash: recta de 6 m a la altura del rebote, cuarto de círculo de radio R y tramo vertical
        z0, xa = Z1 + reb, X1 + 3.0
        xc = xa + 6.0
        control = [(xa + d, LADO, z0) for d in (0.0, 2.0, 4.0)]
        n_arco = max(6, int(R * math.pi / 2 / 2.0))
        for k in range(n_arco + 1):
            a = (math.pi / 2) * k / n_arco
            control.append((xc + R * math.sin(a), LADO, z0 + R * (1 - math.cos(a))))
        xv, zv = xc + R, z0 + R
        n_v = max(2, int(vert / 2.0))
        control += [(xv, LADO, zv + vert * k / n_v) for k in range(1, n_v + 1)]
        fantasmas = ((xa - 2.0, LADO, z0), (xv, LADO, zv + vert + 2.0))
        fila = fila_light_dash(control, fantasmas)
        pts_ramal += fila[::6]
        largo_ld = sum(math.dist(a, b) for a, b in zip(fila, fila[1:]))
        # cadena de globos hacia el riel (se van abriendo hacia LADO - 5)
        zt = zv + vert
        globos = [(xv + 2.0 + sep * k, LADO - 5.0 * k / max(1, n_cadena - 1), zt + 4.0 + 5.0 * k)
                  for k in range(n_cadena)]
        for g in globos:
            globo(*g)
            pts_ramal.append(K.frame(*g))
        xb, lb, zb = globos[-1]
        # riel: de 2 m antes del último globo (3 m por debajo) hasta 0,5 m sobre el tejado de llegada, en línea recta
        # en planta y con una bajada suave (smoothstep)
        A = K.frame(xb - 2.0, lb, zb - 3.0)
        fin = []
        for s_l, h in ((0.0, 3.0), (3.0, 1.6), (6.0, 0.9), (9.0, 0.6), (12.0, 0.5)):
            x, y, z, th = llegada.estado(s_l)
            fin.append((x + 3.0 * math.sin(th), y - 3.0 * math.cos(th), z + h))   # lado -3
        B = fin[0]
        n = max(4, int(math.dist(A[:2], B[:2]) / 4.0))
        riel = [tuple(A[j] + (B[j] - A[j]) * k / n for j in range(2)) + (A[2] + (B[2] - A[2]) * suave(k / n),)
                for k in range(n)] + fin
        riel_grind("s10_riel_globos@GR", riel)
        grind_dash(tuple(a + (b - a) * 0.5 for a, b in zip(riel[1], riel[2])), velocidad=60)
        medio = len(riel) // 2
        grind_dash(tuple(a + (b - a) * 0.5 for a, b in zip(riel[medio], riel[medio + 1])), velocidad=60)
        for p in riel[3:-4:3]:
            obj("Ring", CAMPOS_RING, pos=(p[0], p[1], p[2] + 1.0))
        p = riel[medio + 3]
        anillo_rojo(pos=(p[0], p[1], p[2] + 3.5))                           # se coge saltando desde el riel
        for k in (n // 3, 2 * n // 3):                                      # campanarios bajo el riel (solo visuales)
            p = riel[k]
            SOLO_VISUAL.caja((p[0], p[1], p[2] - 14.0), (4.0, 4.0, 20.0), K.th, "euc")
            SOLO_VISUAL.prisma((p[0], p[1], p[2] - 4.0), (p[0], p[1], p[2] - 1.5), 2.4, "cte", n=4)
        with en(llegada, 16):
            super_anillo(0, -3, 1.2)
        largo_riel = sum(math.dist(a, b) for a, b in zip(riel, riel[1:]))
        segundos = 8.0 / VEL["3d"] + 0.8 + largo_ld / VEL["rapido"] + 0.8 * n_cadena + largo_riel / 60.0
        registrar_ramal("s10_globos", pts_ramal + riel, tipo="alta", segundos=segundos)
    finally:
        K.x, K.y, K.z, K.th, K.pend = guardado


def construir():
    seccion("10 Persecución desincronizada")
    carretera(20, ancho=14, mat="euc")
    tejados(5, calle=(1, 3))                  # 0.8.3: bajo los huecos de los tejados 1 a 3, la calle (ruta lenta)
    decorado(-40, 25, -15, (30, 8, 6), "ssh")                                 # el mar a la altura de los tejados
    carretera(10, ancho=14, mat="euc", muros=0)
    riel("s10_riel", 90, 8, plataforma_final=60, mat="euc")                     # tejado largo y sin paneles para frenar
    # hueco de 24 m que solo se cruza con el light speed dash (nuevo en 0.7.4): anillos desde 6 m antes del borde
    anillos(-6, 26, arriba=1.2, dash=True)                                     # a LIGHT_DASH_SEPARACION (0.7.10)
    suelo_muerte(0, 24, ancho=40, profundidad=18)
    K.avanzar(24)
    sumar_tiempo(24 / VEL["rapido"], 24)
    # segunda tanda de tejados (nuevo en 0.7.0), con Egg Fighters y GunHunters, y otro riel más largo
    inicio_globos = (K.x, K.y, K.z, K.th)          # 0.10.0: aquí sale la ruta alta de globos (ruta_globos)
    tejados(4, primero=5, enemigos=True)
    # desafío aéreo (0.7.9; antes una espiral de light dash, en la que Sonic salía recto sin girar): resortes en el borde
    # del tejado, Spinners para encadenar homing, fila de anillos de light dash y un aro de impulso que apunta hacia
    # abajo, al tejado de llegada (4 m más alto), donde un panel de dash lleva al otro lado.
    # 0.7.10: la fila de 10 m se cruzaba con un air boost. Hueco de LIGHT_DASH_HUECO y fila en S suave como la del
    # inicio del desafío 4 de Planet Wisp (pla204: anillos a 1,13 m, ≤ 6° por anillo): ±2 m de lado.
    # 0.7.14: los 2 Spinners (a 7 y 13 m) estaban muy juntos. Ahora 3, a 20 m de los resortes, 25 m del primero y
    # 20 m del segundo; la fila empieza 1 m sobre el tercero. Todo el borde lleva resortes iguales (rebota al llegar).
    t = carretera(20, ancho=14, mat="euc", muros=0.5, mat_muro="cte")
    HUECO, SUBIDA = max(90.0, AJUSTES["LIGHT_DASH_HUECO"]), 4.0
    X_RESORTES = -1.5                                       # respecto al final del tejado
    with en(t, 20 + X_RESORTES):
        for lado in (-6, -4, -2, 0, 2, 4, 6):
            resorte_vertical(0, lado, 0, velocidad=30, mantener=6)
    x1 = X_RESORTES + 20.0
    x2, x3 = x1 + 25.0, x1 + 45.0
    enemigo("sph", x1, 0, arriba=11.0)
    enemigo("sph", x2, 0, arriba=13.0)
    # 0.7.15: el tercero, LIGHT_DASH_REBOTE m (4) bajo el primer anillo (+14): con el rebote del homing Sonic sube
    # unos 3 m y queda a la altura de la fila (a 1 m pasaba por encima)
    enemigo("sph", x3, 0, arriba=14.0 - AJUSTES["LIGHT_DASH_REBOTE"])
    # 0.7.17: con LIGHT_DASH_HUECO 250 la S de ±2 m era una recta. Ahora es una espiral (hélice alrededor del eje de
    # avance) de radio LIGHT_DASH_ESPIRAL_RADIO: empieza en lo alto de la vuelta (14 m, sobre el tercer Spinner) y
    # acaba en lo alto, 1 m más abajo, antes del aro. El paso sale del giro máximo: la curvatura de una hélice es
    # R / (R² + c²), con c = paso / 2π, y entre dos anillos (a LIGHT_DASH_SEPARACION) gira curvatura × separación;
    # se deja un 15 % de margen bajo LIGHT_DASH_GIRO_MAX. Si no caben 2 vueltas, el hueco se alarga.
    # 0.8.1: la hélice acababa con ~35° de tangente lateral y Sonic salía disparado al vacío, no al aro. Ahora el eje de
    # la espiral (la línea por lo alto de las vueltas) apunta al centro del aro, el radio se cierra con un smoothstep en
    # el último tramo y los últimos anillos van rectos sobre ese eje. Si algún giro pasa del 85 % de GIRO_MAX se alarga
    # el cierre y, si no basta, el paso.
    R = AJUSTES["LIGHT_DASH_ESPIRAL_RADIO"]
    sep = AJUSTES["LIGHT_DASH_SEPARACION"]
    limite = 0.85 * AJUSTES["LIGHT_DASH_GIRO_MAX"]
    k_max = math.radians(limite) / sep
    paso_min = 2 * math.pi * math.sqrt(max(0.0, R / k_max - R * R))
    RECTA = 3.0 * sep                                       # los últimos anillos, rectos hacia el aro
    if HUECO - 2.0 - x3 < 2 * paso_min + RECTA:
        HUECO = x3 + 2.0 + 2 * paso_min + RECTA
    xa, za = HUECO - 0.5, 12.0                              # centro del aro de impulso
    xf = HUECO - 2.0                                        # último anillo
    xe = xf - RECTA                                         # fin de la hélice (radio 0)

    def eje(x):
        return 14.0 + (za - 14.0) * (x - x3) / (xa - x3)

    def suave(t):
        t = max(0.0, min(1.0, t))
        return t * t * (3 - 2 * t)

    largo_cierre, paso = paso_min, paso_min
    for _ in range(30):
        vueltas = max(1, int((xe - x3) / paso))
        paso_real = (xe - x3) / vueltas
        largo_cierre = min(largo_cierre, xe - x3)

        def espiral(x):
            e = 1.0 - suave((x - (xe - largo_cierre)) / largo_cierre)
            fase = 2 * math.pi * (x - x3) / paso_real
            return (x, R * e * math.sin(fase), eje(x) - R * e * (1 - math.cos(fase)))
        n_ctl = max(8, int((xe - x3) / 2.0))
        control = [espiral(x3 + (xe - x3) * k / n_ctl) for k in range(n_ctl + 1)]
        control += [(x, 0.0, eje(x)) for x in (xe + RECTA / 2, xf)]
        fantasmas = (espiral(x3 - (xe - x3) / n_ctl), (xf + RECTA / 2, 0.0, eje(xf + RECTA / 2)))
        _, giro = puntos_light_dash(control, fantasmas)
        if giro <= limite:
            break
        if largo_cierre < xe - x3 - 1e-6:
            largo_cierre *= 1.25
        else:
            paso *= 1.1
    fila_light_dash(control, fantasmas)
    aro_impulso_inclinado(HUECO - 0.5, 0, 12.0, velocidad=30, bajada_grados=40)
    suelo_muerte(0, HUECO, ancho=40, profundidad=18)
    K.avanzar(HUECO, SUBIDA)
    sumar_tiempo(HUECO / VEL["3d"] + 3.0, HUECO)
    t = carretera(24, ancho=14, mat="ssz", muros=0.5, mat_muro="cte")
    with en(t, 9):
        dash_panel(0)
    ruta_globos(inicio_globos, t)
    anillos(3, 7, cada=2.0, tramo=t)
    carretera(10, ancho=14, mat="euc", muros=0)
    t = riel("s10_riel_b", 110, 10, plataforma_final=50, mat="ssz")
    anillos(10, 40, cada=5, tramo=t)
    tejados(3, primero=9, enemigos=True)                                      # los últimos tejados antes del jardín
    carretera(30, ancho=14, mat="euc")
