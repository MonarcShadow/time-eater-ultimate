# 4. Mar abierto (nueva en 0.9.0): ~1,5 km corriendo sobre el mar de Seaside Hill, de islote en islote, recogiendo
# anillos para el boost (~30 s de agua). Si Sonic se frena y se hunde, cae a un fondo marino a MAR_PROFUNDIDAD m
# (ruinas de Seaside Hill y tuberías de Chemical Plant hundidas, dentro de un volumen de agua inside02 que no mata)
# y sube por una escalera de ruinas con resortes y burbujas de aire hasta la rampa que sale al islote siguiente.
from base import *  # noqa: F401,F403

LARGO = AJUSTES["MAR_LARGO"]
PROF = AJUSTES["MAR_PROFUNDIDAD"]
TRAMO = 150.0           # m entre el principio de dos islotes (desde cualquier punto, la salida queda a <= 150 m)
ISLOTE = 18.0           # largo del islote sobre la ruta
PIEZAS = 7              # trozos de agua por tramo (los 4 primeros giran, los 3 últimos van rectos hacia la salida)
ANCHO_AGUA = 40.0       # colisión para correr (casi todo el ancho del fondo marino)
ANCHO_MAR = 300.0       # plano visual del mar (sin colisión)
ANCHO_FONDO = 44.0


class altura:
    """with altura(dz): sube o baja el cursor temporalmente (para colocar cosas bajo el agua con las funciones de base)."""

    def __init__(self, dz):
        self.dz = dz

    def __enter__(self):
        K.z += self.dz
        return K

    def __exit__(self, *exc):
        K.z -= self.dz


def burbuja(adelante, lado, arriba):
    """SshBubble (campos de ssh200): suelta burbujas de aire. Necesita ssh_cmn (nivel.json, archivos_extra)."""
    if AJUSTES["MAR_BURBUJAS"] >= 0.5:
        obj("SshBubble", "<GroundOffset>0</GroundOffset><Interval>5</Interval><IsCastShadow>false</IsCastShadow>"
            "<LifeTime>6</LifeTime><PhaseTime>0</PhaseTime><Range>40</Range>", adelante, lado, arriba, q=(1.0, 0.0, 0.0, 0.0))


def salida_submarina():
    """Escalera del fondo marino a la superficie, DETRÁS del cursor (que está al principio del islote o de la playa):
    resorte en el fondo, cinco escalones de ruinas (uno con resorte), burbujas y una rampa de 34 m que sale del agua
    justo al borde del islote."""
    resorte = AJUSTES["MAR_RESORTE"]
    with altura(-14.0):
        cuna(-34, 0, 34, 10, 14, "ssh")                       # rampa de -14 m hasta la superficie
    # (u inicio, z tope, lado, largo) de cada escalón; columnas de ruinas hasta el fondo
    pasos = ((-84, -32, 3, 8), (-74, -28, -3, 8), (-64, -20, 3, 8), (-54, -17, -3, 8), (-44, -14, 0, 10))
    for i, (u, z, lado, largo) in enumerate(pasos):
        plataforma(u, lado, z, largo, 8, alto=PROF + z + 0.5, mat="ssh" if i % 2 == 0 else "cpz")
        anillos(u + 2, u + largo - 2, cada=2, lado=lado, arriba=z + 1.0)
    with altura(-PROF):
        resorte_vertical(-89, 3, 0, velocidad=resorte * 0.85, mantener=4)   # del fondo al primer escalón
    resorte_vertical(-68, -3, -28, velocidad=resorte, mantener=4)           # del segundo al tercero (8 m)
    burbuja(-70, -3, -28)
    burbuja(-50, -3, -17)
    with altura(-PROF):
        burbuja(-110, 0, 0.5)


def decoracion_fondo(largo):
    """Ruinas hundidas a los lados del tramo: columnas rotas de Seaside Hill, una tubería de Chemical Plant tumbada
    y algas (solo visuales)."""
    with altura(-PROF):
        for u, lado, alto in ((-largo * 0.8, 15, 9), (-largo * 0.55, -14, 6), (-largo * 0.25, 16, 12)):
            tubo((u, lado, 0), (u, lado, alto), 1.4, "ssh", n=8)
        tubo((-largo * 0.7, -17, 1.5), (-largo * 0.35, -15, 1.5), 1.5, "cpz", n=10)
        for k in range(8):
            u = -largo * (k + 0.5) / 8
            lado = (-1) ** k * (8 + 3 * (k % 3))
            visual(u, lado, 0, (0.4, 0.4, 3 + k % 4), "ghz")


def islote(k, total):
    """Islote de roca de ISLOTE m (columna hasta el fondo) con un panel de dash, una palmera y anillos. El del medio
    lleva un checkpoint."""
    plataforma(0, 0, 0, ISLOTE, 16, alto=PROF + 0.5, mat="ssh")
    visual(ISLOTE / 2, 0, -0.36, (ISLOTE + 4.0, ANCHO_MAR, 0.04), "agua")      # el mar sigue alrededor del islote
    dash_panel(ISLOTE * 0.55)
    tubo((ISLOTE / 2, 6, 0), (ISLOTE / 2 + 0.6, 6, 7), 0.35, "ghz", solido=False, n=6)
    visual(ISLOTE / 2 + 0.6, 6, 7, (5, 1.2, 0.3), "ghz")
    visual(ISLOTE / 2 + 0.6, 6, 7, (1.2, 5, 0.3), "ghz")
    anillos(3, ISLOTE - 3, cada=3)
    if k == total // 2:
        punto_control(4)
    if k % 3 == 2:
        enemigo("sph", ISLOTE / 2, -4 if k % 2 else 4, arriba=4.0)        # Spinner volando: enlaza un homing


def tramo_mar(k, giro, fondo_pts, s_total):
    """Un tramo de agua de TRAMO - ISLOTE m desde el cursor, con su volumen de agua de paso y el fondo marino."""
    sup = cuerpo_agua("B")
    paso = cuerpo_agua("PASO") if AJUSTES["MAR_AGUA_PASO"] >= 0.5 else None
    largo_p = (TRAMO - ISLOTE) / PIEZAS
    ritmo("rapido")
    for i in range(PIEZAS):
        g = math.radians(giro / 4) if i < 4 else 0.0
        K.th += g / 2
        agua(0, largo_p + 1.0, ancho=ANCHO_AGUA, muerte=False, cuerpo=sup)
        # el mar abierto alrededor: piezas solapadas (en las curvas se abren cuñas en el borde exterior) a dos alturas
        # alternas para que no parpadeen
        visual(largo_p / 2, 0, -0.30 - 0.03 * (i % 2), (largo_p + 14.0, ANCHO_MAR, 0.04), "agua")
        x, y, z = K.frame(largo_p / 2, 0, -PROF)
        if paso is not None:
            paso.caja((x, y, z), (largo_p + 1.0, ANCHO_FONDO, PROF - 1.0), K.th, "ssh")
        SOLIDO.caja((x, y, z - 2.0), (largo_p + 1.5, ANCHO_FONDO, 2.0), K.th, "ssh")      # fondo marino
        fondo_pts.append(K.frame(0, 0, -PROF))
        d = 0.0
        while d < largo_p - 0.5:                                    # anillos en zigzag (recargan el boost)
            obj("Ring", CAMPOS_RING, d, 4.0 * math.sin(2 * math.pi * (s_total[0] + d) / 60.0), 0.8)
            d += 5.0
        if i == 3 and k % 2 == 1:                                    # 0.10.0: cadena de 3 DashRing cada ~300 m
            for d in (0.0, 20.0, 40.0):
                aro_impulso(d - 10.0, 0, 1.6, velocidad=45)
        K.avanzar(largo_p)
        sumar_tiempo(largo_p / VEL["rapido"], largo_p)
        s_total[0] += largo_p
        K.th += g / 2
    MIN_Z[0] = min(MIN_Z[0], K.z - PROF - 2.0)


def construir():
    seccion("4 Mar abierto")
    costura(18)
    # playa de salida: arena de Seaside Hill y un panel para entrar al agua con velocidad
    t = carretera(70, ancho=20, mat="ssh", muros=0.6)
    anillos(10, 50, cada=5, tramo=t)
    with en(t, 58):
        dash_panel(0)
    n = max(2, int(round(LARGO / TRAMO)))
    giros = [16.0 * (-1) ** k for k in range(n)]                     # S suaves; el giro neto es 0 (el rumbo del
    giros[0] = 8.0                                                   # pozo final está comprobado)
    giros[-1] = -sum(giros[:-1])
    fondo_pts = [K.frame(0, 0, -PROF)]
    s_total = [0.0]
    for k in range(n):
        tramo_mar(k, giros[k], fondo_pts, s_total)
        salida_submarina()
        decoracion_fondo(TRAMO - ISLOTE)
        if k < n - 1:
            islote(k, n)
            K.avanzar(ISLOTE)
            sumar_tiempo(ISLOTE / VEL["rapido"], ISLOTE)
            s_total[0] += ISLOTE
    ritmo("3d")
    # playa de llegada (la última salida submarina sube a su borde)
    t = carretera(60, ancho=20, mat="ssh", muros=0.6)
    anillos(8, 40, cada=5, tramo=t)
    with en(t, 30):
        enemigo("ssh", 0, -4)
    fondo_pts.append(K.frame(-50, 0, 0))                             # el ramal vuelve a la ruta por la rampa
    registrar_ramal("s4_fondo", fondo_pts, tipo="caida")
    carretera(30, ancho=16, mat="ssh")
