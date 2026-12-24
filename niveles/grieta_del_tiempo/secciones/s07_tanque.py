# 7. Tanque en la playa (nueva en 0.7.0): ruinas de Seaside Hill con un tanque químico hundido de Chemical Plant.
# En la fase 2 el tanque se llenará de agua (tramo bajo el agua con burbujas de aire). (~25 s)
from base import *  # noqa: F401,F403


def lomo_tanque(t_antes, t_bajada, t_salida):
    """Ruta alta (0.10.0, como las rampas de trucos de Unleashed Project): una AdlibTrickJump en el centro antes del
    tanque. En Generations los trucos no cambian a dónde se llega; lo cambia el boost: con boost (TRUCOS_BOOST) se
    llega al lomo del tanque, que empieza 26 m más adelante y 5 m por encima del borde, y se cruza por arriba con
    paneles; sin boost (TRUCOS_NORMAL) se cae a unos metros, en la rampa que baja al tanque (ruta normal).
    El lomo acaba 10 m pasada la salida del tanque y se cae 5 m a la carretera."""
    if AJUSTES["S7_TRUCOS"] < 0.5:
        return
    with en(t_antes, t_antes.largo - 6):
        rampa_trucos(0, 0)
    z_borde = t_antes.estado(t_antes.largo)[2]
    with en(t_bajada, 20):
        with ramal("s7_lomo", 0, 0, z_borde + 5.0 - K.z, tipo="alta"):
            ritmo("rapido")
            t = carretera(40 + 80 + 60 + 10, ancho=12, mat="cpz", mat_muro="cpz", muros=0.8)
            for s in (10, 60, 110, 160):
                with en(t, s):
                    dash_panel(0)
            anillos(4, 186, cada=6, tramo=t)
            for s in range(15, 180, 30):                                 # remaches del lomo
                with en(t, s):
                    visual(0, 0, 0.03, (1.0, 12.0, 0.05), "cpz")
            # (el vuelo desde la rampa queda antes del principio del ramal: no se cuenta)
            marcar_ramal(K.frame(4.0, 0, -5.0))                          # cae a la carretera de salida


def construir():
    seccion("7 Tanque en la playa")
    costura(16)
    t = carretera(120, ancho=16, giro_grados=30, mat="ssh", muros=0.6, muro_der=3.0)   # curva a la izquierda
    for s in range(0, 121, 30):
        with en(t, s):
            visual(0, 0, -2.5, (32, 120, 0.2), "agua")
    with en(t, 60):
        enemigo("ssh", 0, 3)
    anillos(10, 110, cada=6, tramo=t)
    t = carretera(30, ancho=16, mat="ssh")
    # puentes rotos de las ruinas: plataformas separadas por huecos que se saltan sin ayuda
    plataformas_3d(6, largo=16, hueco=6, ancho=12, mats=("ssh", "ssz"), dz=(0, 1.0, -1.0), enemigos="ssh")
    t = carretera(40, ancho=16, mat="ssh")
    t_antes = t
    for k in range(4):
        with en(t, 10 * k):
            visual(0, 0, -6, (12, 60, 0.2), "agua")
    # el tanque químico hundido: rampa abajo, fondo largo, rampa arriba (muros altos de metal)
    t = carretera(60, ancho=16, dz=-8, mat="cpz", mat_muro="cpz", muros=3)
    t_bajada = t
    anillos(10, 50, cada=5, tramo=t)
    t = carretera(80, ancho=16, mat="cpz", mat_muro="cpz", muros=4)
    for s, lado in ((30, -4), (55, 4)):
        with en(t, s):
            enemigo("cpz", 0, lado)
    for s in (10, 40, 70):
        with en(t, s):
            tubo((0, 10.5, 0), (0, 10.5, 9), 1.2, "cpz")
            tubo((0, -10.5, 0), (0, -10.5, 9), 1.2, "cpz")
            visual(0, 0, 9, (3, 22, 0.4), "cpz")                    # aros del tanque
    anillos(5, 75, cada=5, tramo=t, lado=-3)
    t = carretera(60, ancho=16, dz=8, mat="cpz", mat_muro="cpz", muros=3)
    t = carretera(60, ancho=14, mat="ssh")
    lomo_tanque(t_antes, t_bajada, t)
    with en(t, 6):                                    # fuera del margen del cambio a 2D (a 48 m)
        enemigo("ssh", 0, -3)
    tramo_2d("s7_2d", (0, 1.5, 0, 1.5, 3.0, 1.5), mats=("cpz", "ssh"), tubos="cpz", mat_salida="ssh", enemigos="cpz")
