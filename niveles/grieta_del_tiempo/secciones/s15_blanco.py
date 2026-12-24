# 15. Blanco: White Space, todo desteñido; meta frente al ojo del Time Eater (~15 s)
from base import *  # noqa: F401,F403

FINAL = [None]


def ruta_alta_final(t_s1, t_s2, t_av, t_meta):
    """Ruta alta final (0.10.0, un gimmick de cada era): al principio de la S, a la izquierda, una polea (UpReel) y un
    resorte suben a una plataforma a 12 m; un aro de impulso lanza hacia dos globos y, desde el último, un riel a 20 m
    pasa por encima de la S y de la avenida y acaba al principio de la recta de la meta. En el riel, el último anillo
    rojo (se coge saltando)."""
    if AJUSTES["S15_RUTA_ALTA"] < 0.5:
        return
    LADO = 7.0
    with en(t_s1, 6):
        polea_sube(0, LADO, 0, largo=8.0)                                    # sube y suelta delante de la plataforma
        resorte_inclinado(4, LADO + 5.5, 0, velocidad=34, inclinacion=-15, falso=False)   # o el resorte del costado
        with ramal("s15_alta", 2, LADO, 12.0, tipo="alta"):
            t = carretera(14, ancho=8, mat="blanco", muros=0.4)
            anillos(2, 10, cada=2.5, tramo=t)
            sumar_tiempo(2.0)
            aro_impulso(-2, 0, 1.6, velocidad=35)                            # al borde de la plataforma
            globo(24, 0, 5.0)
            globo(38, 0, 9.0)
            inicio = K.frame(42, 0, 6.0)
    pts = [inicio]
    pts += puntos_tramo(t_s1, 6 + 2 + 14 + 42 + 20, t_s1.largo, LADO * 0.5, 20.0)
    pts += puntos_tramo(t_s2, 0.0, t_s2.largo, 0.0, 20.0)[1:]
    pts += puntos_tramo(t_av, 0.0, t_av.largo, 0.0, lambda s: 20.0 + (10.0 - 20.0) * suave((s - t_av.largo + 50) / 50))[1:]
    # baja por la recta de la meta por el lado izquierdo (lado 9: lejos de la aguja, a -6, y del aro, a 5) y acaba
    # 0,5 m sobre el suelo a 10 m del GoalRing
    for k in range(1, 17):
        s = 64.0 * k / 16
        x, y, z, th = t_meta.estado(s)
        f = suave(s / 56.0)
        lado = 9.0 * suave(s / 30.0)
        pts.append((x - lado * math.sin(th), y + lado * math.cos(th), z + 10.0 + (0.5 - 10.0) * f))
    # del globo (a 9 m) al riel (a 20 m): el primer tramo sube; se suaviza con un punto intermedio
    p0, p1 = pts[0], pts[1]
    pts.insert(1, tuple(p0[j] + (p1[j] - p0[j]) * 0.5 for j in range(2)) + (p0[2] + (p1[2] - p0[2]) * 0.7,))
    riel_grind("s15_riel_alto@GR", pts)
    grind_dash(tuple(a + (b - a) * 0.5 for a, b in zip(pts[1], pts[2])), velocidad=60,
               giro=math.atan2(pts[2][1] - pts[1][1], pts[2][0] - pts[1][0]) - K.th)
    for f in (0.3, 0.6):                                                    # paneles a 75, como en la autopista
        i = int(len(pts) * f)
        a, b = pts[i], pts[i + 1]
        grind_dash(tuple(x + (y - x) * 0.5 for x, y in zip(a, b)), velocidad=75,
                   giro=math.atan2(b[1] - a[1], b[0] - a[0]) - K.th)
    for p in pts[3:-3:3]:
        obj("Ring", CAMPOS_RING, pos=(p[0], p[1], p[2] + 1.0))
    p = pts[len(pts) * 2 // 3]
    anillo_rojo(pos=(p[0], p[1], p[2] + 3.5))
    largo = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    registrar_ramal("s15_alta", pts, segundos=largo / 70.0 + 1.6)                  # dos globos


def construir():
    seccion("15 Blanco")
    # fragmentos en 2D (nuevo en 0.7.0): trozos blancos de las zonas flotando en el vacío
    t = carretera(40, ancho=16, mat="blanco", muros=0.4)
    with en(t, 10):
        arco_costura(16)
    tramo_2d("s15_2d", (0, 1.5, 3.0, 1.5, 3.0, 4.5, 3.0, 1.5, 0), mats=("blanco", "gris"), mat_salida="blanco", enemigos="euc")
    # 0.9.0 (zona 3D más larga): fragmentos flotantes de las 9 zonas a los lados de una curva en S, antes de la avenida
    tramos_s = []
    for k, giro in enumerate((20, -20)):
        t = carretera(120, ancho=18, giro_grados=giro, mat="blanco", muros=0.4)
        tramos_s.append(t)
        for i in range(5):
            with en(t, 12 + i * 22):
                zona = ZONAS[(i + 4 * k) % len(ZONAS)]
                decorado(0, 15 if i % 2 else -15, 3 + (i % 3) * 2, (5, 5, 4), zona if i < 2 else "blanco", 20 * i)
        with en(t, 60):
            enemigo("euc", 0, 3 if k else -3)
        anillos(10, 110, cada=6, tramo=t)
    # avenida blanca (nuevo en 0.7.0): las 9 zonas desteñidas a los lados y paneles para el último sprint
    ritmo("rapido")
    t = carretera(220, ancho=22, mat="blanco", muros=0.4)
    t_av = t
    for i, zona in enumerate(ZONAS):
        with en(t, 15 + i * 22):
            lado = 16 if i % 2 else -16
            decorado(0, lado, -2, (8, 6, 6 + (i % 3) * 4), zona if i < 3 else "blanco")   # el color se va comiendo
            if i % 3 == 0:
                costura(22)
    for s in (10, 80, 150):
        with en(t, s):
            dash_panel(0)
    # 0.8.3: plataformas que van y vienen de un lado a otro de la avenida, con anillos encima
    for s, lado in ((45, 1), (115, -1), (185, 1)):
        with en(t, s):
            plataforma_movil(0, 8 * lado, 3.0, tipo="lanzadera", hasta=(0, -8 * lado, 3.0), velocidad=5, espera=1)
            for h in (5.0, 6.5):
                obj("Ring", CAMPOS_RING, 0, 0, h)
    anillos(20, 210, cada=7, tramo=t)
    ritmo("3d")
    t = carretera(90, ancho=26, mat="blanco", muros=0.4)
    ruta_alta_final(tramos_s[0], tramos_s[1], t_av, t)
    costura(26, -88)
    for i, zona in enumerate(ZONAS):                                          # piezas quietas y desteñidas de las 9 zonas
        lado = -22 if i % 2 else 22
        decorado(-85 + i * 9, lado, 2 + (i % 3) * 3, (5, 5, 5), "blanco", 25 * i)
        tubo((-82 + i * 9, -lado * 1.3, -4), (-82 + i * 9, -lado * 1.3, 6 + (i % 4) * 4), 1.5, "blanco", n=8)
    riel_grind("s15_aguja@GR", [K.frame(-80, -6, 0.35), K.frame(-38, -6, 0.35)])  # la aguja del reloj
    tubo((-38, -6, 0.1), (-34, -6, 0.1), 0.5, "costura", solido=False, n=6)   # punta de la aguja
    anillos(-80, -45, cada=5, lado=5)
    aro_impulso(-38, 5)                                                       # DashRing (orientación confirmada en 0.6.0)
    adelante_v = (math.cos(K.th), math.sin(K.th), 0.0)                        # el ojo del Time Eater: disco morado con pupila blanca
    SOLIDO.disco(K.frame(34, 0, 22), 16, adelante_v, "costura", n=20, grosor=2)
    SOLO_VISUAL.disco(K.frame(32.6, 0, 22), 6, adelante_v, "blanco", n=16, grosor=0.4)
    SOLO_VISUAL.disco(K.frame(32.2, 0, 22), 2.5, adelante_v, "sph", n=12, grosor=0.4)
    obj("GoalRing", "<GroundOffset>0</GroundOffset><IsCastShadow>true</IsCastShadow><IsMessageOn>false</IsMessageOn><Radius>4</Radius>"
        f"<Range>200</Range>{xyz('ResultPosition', a_juego(K.frame(-20, 0, 0)))}<SENumber>6</SENumber>",
        -20, 0, 2.3, q=q_yaw())           # el GoalRing solo lleva giro horizontal (vertical por defecto)
    FINAL[0] = K.frame(0, 0, 0)
