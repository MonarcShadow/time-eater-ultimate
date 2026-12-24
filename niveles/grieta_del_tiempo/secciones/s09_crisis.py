# 9. Crisis al revés (nueva en 0.7.0): calles de Crisis City con lava y Takers, plataformas flotantes sobre la
# lava y colinas a cuadros de Green Hill incrustadas en la ciudad (~25 s)
from base import *  # noqa: F401,F403


HUECO_DERRUMBE = 40.0
BAJADA_DERRUMBE = 16.0


def derrumbe(t_antes):
    """Puente que se derrumba (0.10.0, como los CscBreakRoad de Arid Sands y Jungle Joyride en Unleashed Project):
    un hueco de HUECO_DERRUMBE m en la avenida cubierto por trozos de calle de Crisis City que caen al pisarlos. Con
    boost se cruzan antes de que caigan; si no, se cae a una calle BAJADA_DERRUMBE m más abajo (ruta baja) que vuelve
    por dos resortes y una repisa (como la calle de la sección 10). Si los trozos no aguantan a Sonic, se cae siempre
    a la calle de abajo, que sigue siendo un camino."""
    for k in range(int(HUECO_DERRUMBE / 8)):
        suelo_derrumbe(4 + 8 * k, 0, 0)
    inicio = (K.x, K.y, K.z, K.th)
    guardado = (K.x, K.y, K.z, K.th, K.pend)
    RAMALES_POR_RESORTE.add("s9_derrumbe")
    try:
        with ramal("s9_derrumbe", -10.0, 0.0, -BAJADA_DERRUMBE, tipo="baja"):
            largo = 10.0 + HUECO_DERRUMBE + 12.0
            t = carretera(largo, ancho=14, mat="csc", mat_muro="csc", muros=2.5)
            anillos(12, HUECO_DERRUMBE, cada=4, tramo=t)
            with en(t, 10 + HUECO_DERRUMBE * 0.5):
                enemigo("csc", 0, 3)
                charco_dano(0, -4, 6, 3)
            with en(t, 10 + HUECO_DERRUMBE - 14.0):
                super_anillo(0, 0, 1.2)
                resorte_vertical(6, 0, 0, velocidad=AJUSTES["CALLE_RESORTE"], mantener=4)
            with en(t, 10 + HUECO_DERRUMBE - 6.0):
                plataforma(0.5, 0, BAJADA_DERRUMBE / 2, 5.0, 8.0, alto=1.0, mat="csc")
                resorte_vertical(3.0, 0, BAJADA_DERRUMBE / 2, velocidad=AJUSTES["CALLE_RESORTE"], mantener=4)
            suelo_muerte(-12, largo + 14, ancho=40, profundidad=25)
            sumar_tiempo(3.5)
    finally:
        K.x, K.y, K.z, K.th, K.pend = guardado
    suelo_muerte(0, HUECO_DERRUMBE, ancho=40, profundidad=BAJADA_DERRUMBE + 25)
    K.avanzar(HUECO_DERRUMBE)
    sumar_tiempo(HUECO_DERRUMBE / VEL["rapido"], HUECO_DERRUMBE)


def construir():
    seccion("9 Crisis al revés")
    costura(18)
    t = carretera(140, ancho=18, giro_grados=25, mat="csc", mat_muro="ghz", muros=1.0, muro_der=3.0)   # curva a la izquierda
    for s, lado in ((40, -4), (100, 4)):
        with en(t, s):
            enemigo("csc", 0, lado)
    for s, lado in ((25, 6), (70, -6), (115, 6)):
        with en(t, s):
            charco_dano(0, lado, 7, 4)
    for s in (30, 90):
        with en(t, s):
            decorado(0, -20, -10, (26, 10, 18), "ghz")                        # colina de Green Hill dentro de la ciudad
            decorado(0, 18, -4, (10, 8, 30), "csc")                           # edificio en ruinas
    anillos(10, 130, cada=6, tramo=t)
    if AJUSTES["S9_DERRUMBE"] >= 0.5:
        # 0.10.0: puente que se derrumba entre la curva y la avenida en S
        t = carretera(30, ancho=18, mat="csc", mat_muro="csc", muros=1.0)
        with en(t, 14):
            dash_panel(0)
        anillos(4, 28, cada=4, tramo=t)
        derrumbe(t)
        t = carretera(20, ancho=18, mat="csc", mat_muro="csc", muros=1.0)
    # 0.9.0 (zona 3D más larga): avenida en llamas en S, con manchas de lava, Takers y edificios en ruinas
    for k, giro in enumerate((-20, 20)):
        t = carretera(100, ancho=18, giro_grados=giro, mat="csc", mat_muro="csc", muros=1.0,
                      muro_der=3.0 if giro > 0 else 1.0, muro_izq=3.0 if giro < 0 else 1.0)
        with en(t, 55):
            enemigo("csc", 0, 4 if k else -4)
        for s, lado in ((25, 5 if k else -5), (75, -6 if k else 6)):
            with en(t, s):
                charco_dano(0, lado, 8, 5)
        with en(t, 50):
            decorado(0, 20 if k else -20, -4, (12, 10, 26), "csc")                 # edificio en ruinas
            tubo((0, -15 if k else 15, -10), (2, -14 if k else 14, 18), 3.5, "csc", solido=False, n=9)   # columna de fuego
        anillos(10, 90, cada=6, tramo=t, lado=-3 if k else 3)
    t = carretera(100, ancho=18, giro_grados=-25, mat="csc", muros=1.0, muro_izq=3.0)               # curva a la derecha
    with en(t, 50):
        enemigo("csc", 0, 0)
    for s, lado in ((20, -5), (75, 5)):
        with en(t, s):
            charco_dano(0, lado, 8, 5)
    anillos(10, 90, cada=6, tramo=t, lado=4)
    # plataformas flotantes sobre la lava
    with en(t, 100):
        visual(80, 0, -18, (180, 70, 0.3), "csc")                            # mar de lava (adorno; abajo hay suelo de muerte)
    plataformas_3d(7, largo=16, hueco=7, ancho=10, mats=("csc", "ghz"), dz=(0, 1.5, -1.5), muerte=20, enemigos="csc")
    t = carretera(64, ancho=14, mat="ghz")            # 64 m: margen sin huecos ni enemigos antes del cambio a 2D
    with en(t, 20):
        arco_costura(14)
    tramo_2d("s9_2d", (0, 1.5, 3.0, 1.5, 0), mats=("csc", "ghz"), mat_salida="ghz", enemigos="csc")
