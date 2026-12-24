# 14. Eco del pasado (nueva en 0.7.0): al salir del pozo, la colina de la sección 1 vuelve desteñida (blanco y gris),
# como un recuerdo que el Time Eater ya se comió: mismas colinas, tuberías y plataformas 2D, con las curvas al revés. (~25 s)
from base import *  # noqa: F401,F403


def construir():
    seccion("14 Eco del pasado")
    t = carretera(60, ancho=14, mat="blanco", mat_muro="gris")
    with en(t, 20):
        arco_costura(14)
    anillos(25, 55, cada=5, tramo=t)
    # la curva de la colina, pero hacia el otro lado
    t = carretera(110, ancho=14, giro_grados=45, mat="blanco", mat_muro="gris", muro_der=3.0)
    with en(t, 55):
        tubo((0, -16, -6), (0, -16, 12), 5.0, "gris", n=12)
    with en(t, 30):
        decorado(0, -14, -6, (20, 6, 9), "blanco")
    anillos(10, 100, cada=5, tramo=t)
    for k, dz in enumerate((6, -6, 5, -5)):
        t = carretera(45, ancho=16, dz=dz, mat="blanco", mat_muro="gris")
        anillos(8, 38, cada=5, tramo=t, lado=4 if k % 2 else -4)
        with en(t, 25):
            enemigo("ghz" if k % 2 == 0 else "cpz", 0, -4 if k % 2 else 4)
        if k % 2 == 1:
            with en(t, 12):
                tubo((0, -14, -6), (0, -14, 11), 2.0, "gris")
                tubo((0, -14, 11), (0, 14, 11), 2.0, "gris")
                tubo((0, 14, 11), (0, 14, -6), 2.0, "gris")
        with en(t, 30):
            decorado(0, 18 if k % 2 else -18, -8, (30, 8, 12 + 2 * k), "blanco")
    # 0.9.0 (zona 3D más larga): las tuberías de Chemical Plant desteñidas, en S (giro neto 0)
    for k, giro in enumerate((25, -25)):
        t = carretera(100, ancho=16, giro_grados=giro, mat="blanco", mat_muro="gris", muros=1.0)
        for s in (20, 60):
            with en(t, s):
                tubo((0, 13 if k else -13, -8), (0, 13 if k else -13, 14), 2.5, "gris", n=10)
                tubo((0, 13 if k else -13, 14), (0, 0, 14), 2.5, "gris", n=10)
        with en(t, 40):
            enemigo("cpz" if k else "ghz", 0, 3 if k else -3)
        anillos(8, 92, cada=6, tramo=t, lado=3 if k else -3)
    if AJUSTES["S14_TUBERIA"] >= 0.5:
        # 0.10.0: tubería de Chemical Plant desteñida en quickstep (3 carriles), con tropiezos (StumbleCollision de
        # euc200) en los carriles que hay que esquivar, como los tramos de boost de Dragon Road
        carretera(20, ancho=16, mat="blanco", mat_muro="gris")
        t = quickstep("s14_qs", 200, dz=-10, mat="blanco", mat_muro="gris")
        for s in range(6, 200, 12):                                   # aros de la tubería (solo visuales)
            with en(t, s):
                tubo((0, -9, -1), (0, -9, 9), 0.6, "gris", solido=False, n=6)
                tubo((0, 9, -1), (0, 9, 9), 0.6, "gris", solido=False, n=6)
                tubo((0, -9, 9), (0, 9, 9), 0.6, "gris", solido=False, n=6)
        for s, lado in ((30, -4), (50, 4), (70, 0), (90, 4), (110, -4), (130, 0), (150, -4), (165, 4)):
            with en(t, s):
                tropiezo(0, lado, largo=6.0, ancho=2.5)
                visual(0, lado, 0.06, (6.0, 2.5, 0.06), "cpz")            # mancha que avisa del tropiezo
        for s in (15, 60, 100, 140):
            anillos(s, s + 10, cada=2.5, tramo=t)
    t = carretera(36, ancho=14, mat="blanco")         # 36 m: el último Lander queda fuera del margen del cambio a 2D
    t = tramo_2d("s14_2d", (0, 1.5, 3.0, 1.5, 0, 1.5, 3.0, 1.5), mats=("blanco", "gris"), tubos="gris", mat_salida="blanco", enemigos="euc")
    # vuelta al rumbo: curva a la derecha
    t = carretera(110, ancho=16, giro_grados=-45, mat="blanco", mat_muro="gris", muro_izq=3.0)
    anillos(10, 100, cada=6, tramo=t)
    with en(t, 60):
        enemigo("ghz", 0, 3)
    carretera(30, ancho=16, mat="blanco")
