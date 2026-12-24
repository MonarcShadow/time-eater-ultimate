# Herramientas comunes del generador de "Grieta del Tiempo": geometría (Malla), cursor del recorrido, carreteras,
# objetos del set data, plantillas de enemigos, checkpoints, cámara de planeo y estimación del tiempo de juego.
# Lo usan generar.py y cada sección (secciones/sNN_*.py) con "from base import *".
#
# Ejes: Blender X/Y = plano horizontal, Z = arriba. Juego: (x, y, z) = (bx, bz, -by).
# Rumbo θ (Blender, desde +X hacia +Y). Yaw del juego φ = 90° + θ (comprobado: yaw 90 = avanzar hacia +X).
import json
import math
import os
import re
import sys

import bpy

_COMUN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "comun")
if _COMUN not in sys.path:
    sys.path.insert(0, _COMUN)
from plantillas_objetos import PLANTILLAS  # noqa: E402

# ----------------------------------------------------------------------------------------------
# Ajustes editables a mano: ajustes.conf (líneas "NOMBRE = valor", comentarios con #)
# ----------------------------------------------------------------------------------------------
AJUSTES_POR_DEFECTO = {
    "HOMING_ALCANCE_3D": 32.0,     # m; el juego trae 21.1
    "HOMING_ALCANCE_2D": 20.0,     # m; el juego trae 13.5
    "GIRO_CAMARA_RELOJ": 180.0,    # grados; planeo de la sección 12 ("casi ideal" en la prueba de la 0.7.2)
    "GIRO_CAMARA_PLANEO": 135.0,   # grados; planeo final (sección 13)
    "MARGEN_CAMBIO_2D": 40.0,      # m libres de huecos y enemigos a cada lado de un cambio 3D<->2D (~2 s corriendo)
    "INICIO_SECCION": 0.0,         # 0 = salida original; N = checkpoint de la sección N (solo para pruebas)
    "RAMPA_TEJADO_ALTO": 1.2,      # m; cuña en el borde de los tejados de la sección 10
    "RAMPA_TEJADO_ANGULO": 25.0,   # grados de esa cuña (a 45° se salía demasiado alto, 0.7.4)
    "GIMMICKS_NUEVOS": 1.0,        # 1 = JumpPole, Pulley, WallJumpBlock e IronPole; 0 = sin ellos
    "BARRA_GIRO_LARGO": 6.0,       # m; PoleLen de la IronPole3D de la sección 3
    "BARRA_GIRO_ALTO": 3.0,        # m sobre la pista
    "BARRA_GIRO_LADO": 3.0,        # m a la izquierda del eje donde va su extremo (la barra crece hacia la derecha)
    "CAMARA_2D_DISTANCIA": 17.0,   # m; cámara de los tramos 2D (los originales usan 15-20)
    "CAMARA_2D_PITCH": 10.0,       # grados mirando hacia abajo
    "CAMARA_2D_ALTURA": 1.5,       # m por encima de Sonic (TargetOffset_Up)
    "CAMARA_2D_GIRO": 0.0,         # grados de corrección del Yaw si la cámara no queda de lado
    "LOOP_RADIO": 30.0,            # m; loop de la sección 1 (10 hasta la 0.7.10, 15 hasta la 0.7.15)
    "LOOP_MURO_ALTO": 12.0,        # m de la pared invisible entre la entrada y la salida del loop (máx. 0,4 × radio)
    # cámara de los loops = primer loop de ghz200 (ObjCameraPan 122609 + ChangeVolumeCamera 122608)
    "LOOP_CAMARA_ADELANTO": 37.0,  # m de la cámara antes del centro del volumen
    "LOOP_CAMARA_ALTO": 1.0,       # m sobre el suelo de la cámara y del centro del volumen
    "LOOP_CAMARA_DISTANCIA": 10.0,
    "LOOP_CAMARA_FOVY": 45.0,
    "LOOP_CAMARA_VOL_LARGO": 50.0,
    "LOOP_CAMARA_VOL_ANCHO": 8.0,
    "LOOP_CAMARA_VOL_ALTO": 14.0,
    "LOOP_CAMARA_PRIORIDAD": 1.0,
    "LOOP_CAMARA_EASE": 0.6,
    "LOOP_CAMARA_MODO": 2.0,       # 2: en el centro del loop (0.8.2); 1: al costado (0.8.1); 0: frontal (0.7.17)
    "AGUA_SHADER_ORIGINAL": 1.0,
    "PARED_AUTORUN_VELOCIDAD": 45.0,  # m/s forzados en la subida por la pared de la sección 6 (0.8.3)
    "TORRE_AUTORUN": 50.0,         # m/s del AutorunStartSimpleCollision al pie de la torre de la sección 12 (euc200: 50)
    "TORRE_ALTO_S12": 160.0,       # m de pared de la torre del reloj (sección 12); 0 = sin subida (como en la 0.8.2)
    "TORRE_ARO_VELOCIDAD": 25.0,   # FirstSpeed de los RainbowRing de arriba de las subidas por la pared (euc200: 79)
    "TORRE_ARO_INCLINACION": 20.0,  # grados desde la vertical hacia adelante con que lanzan esos aros
    "TORRE_ECHASER": 1.0,          # 1 = E-Chasers persiguiendo por la pared de la torre (como en euc200)
    "TORRE_CAMARA_PITCH": -60.0,   # cámara de la subida: desde abajo mirando hacia arriba (euc200: -60)
    "TORRE_CAMARA_DISTANCIA": 6.0,  # m (euc200: 4)
    "MAR_LARGO": 1500.0,           # m de mar de la sección 4 (0.9.0)
    "MAR_PROFUNDIDAD": 36.0,       # m del fondo marino bajo la superficie
    "MAR_RESORTE": 32.0,           # velocidad de los resortes de las escaleras submarinas
    "MAR_AGUA_PASO": 1.0,          # 1 = volumen de agua de Seaside Hill (inside02) bajo la superficie; 0 = sin él
    "MAR_BURBUJAS": 1.0,           # 1 = SshBubble (burbujas de aire) en las escaleras submarinas
    "FONDO": 1.0,                  # 1 = fondo no interactivo (siluetas lejanas por sección, 0.9.0)
    "FONDO_DENSIDAD": 1.0,         # multiplica el número de piezas del fondo
    "FONDO_NIEBLA_LEJOS": 0.0,     # m de la niebla del escenario (0 = la original de bpc, 5000)
    "SECRETO_SPRINGFAKE": 1.0,     # 1: los resortes secretos son SpringFake (disimulados); 0: Spring normal
    "SECRETO_RESORTE": 32.0,       # velocidad del resorte secreto de la sección 8 (al riel de las azoteas)
    "CALLE_BAJADA": 18.0,          # m de la calle de la sección 10 bajo los tejados (ruta al caer, 0.8.3)
    "CALLE_RESORTE": 30.0,         # velocidad de los dos resortes para volver de la calle a los tejados   # 1: el agua usa el material original de Seaside Hill (0.8.2); 0: textura plana
    "LOOP_CAMARA_CENTRO_FUERA": -1.0,  # m por fuera del borde derecho de la pista en el modo 2 (<0: medio ancho)
    "LOOP_AUTORUN_VELOCIDAD": 60.0,  # m/s forzados por el AutorunStartCollision del loop (0.8.1)
    "RIEL_SECRETO_ANGULO": 20.0,   # grados a la izquierda del frente donde empieza el riel secreto (0.7.10: 45)
    "RIEL_SECRETO_ALTO": 14.0,     # m sobre la explanada del inicio del riel secreto (0.7.10: 9,5)
    "RIEL_CAMARA_PITCH": 85.0,     # grados: cámara cenital del riel secreto (euc200 usa 85-89 en el riel de la torre)
    "RIEL_CAMARA_DISTANCIA": 6.0,  # m (euc200: 4-5)
    "LIGHT_DASH_SEPARACION": 1.1,  # m entre anillos de light dash (pla204: 1,13; con 1,5-2 m Sonic no seguía las curvas)
    "LIGHT_DASH_GIRO_MAX": 6.0,    # grados máximos de giro entre dos anillos seguidos (pla204: 5,9)
    "LIGHT_DASH_HUECO": 50.0,      # m del hueco del desafío aéreo de la sección 10 (con 24 se cruzaba con air boost)
    "LIGHT_DASH_REBOTE": 4.0,      # m del primer anillo de la sección 10 sobre el tercer Spinner (rebote del homing)
    "LIGHT_DASH_ESPIRAL_RADIO": 4.0,  # m de radio de la espiral de light dash de la sección 10 (0.7.17)
    "GLOBOS_RUTA": 1.0,            # 1 = ruta alta de globos de la sección 10 (0.10.0); 0 = sin ella
    "GLOBO_SUBIDA": 20.0,          # UpSpeed de los globos (Balloon; euc200: 20 en 3D, 25 en 2D)
    "GLOBO_VELOCIDAD": 20.0,       # SpeedMin/SpeedMax: velocidad hacia adelante al rebotar (euc200: 20)
    "GLOBO_REBOTE": 7.0,           # m que sube Sonic al rebotar en un globo (se calibra en el juego)
    "GLOBO_LD_RADIO": 14.0,        # m del radio de la curva del light dash hacia arriba (>= 12,4 con 1,1 m y 6°)
    "GLOBO_LD_VERTICAL": 18.0,     # m del tramo vertical del light dash
    "GLOBO_CADENA": 3.0,           # globos después del light dash, hasta el riel
    "GLOBO_SEPARACION": 14.0,      # m en horizontal entre esos globos (cada uno 5 m más alto)
    "ANILLOS_ROJOS": 1.0,          # 1 = 5 anillos rojos (RedMedal) en las rutas secretas; 0 = sin ellos
    "S1_CRESTA": 1.0,              # 1 = ruta secreta de la cresta de la sección 1 (0.10.0)
    "S1_RESORTE_VELOCIDAD": 36.0,  # resorte disimulado inclinado que lanza a la cresta
    "S1_RESORTE_INCLINACION": 35.0,  # grados desde la vertical hacia la izquierda
    "S2_PAREDES": 1.0,             # 1 = ruta alta de la sección 2: pozo de salto entre paredes y riel sobre el 2D
    "S7_TRUCOS": 1.0,              # 1 = rampa de trucos frente al tanque de la sección 7 (con boost, al lomo)
    "TRUCOS_BOOST": 70.0,          # ImpulseSpeedOnBoost de la rampa de trucos (UP separa boost y normal: 71/31)
    "TRUCOS_NORMAL": 30.0,         # ImpulseSpeedOnNormal
    "TRUCOS_GIRO": 180.0,          # grados de giro del objeto (180 como el JumpBoard; si lanza hacia atrás, 0)
    "S9_DERRUMBE": 1.0,            # 1 = suelos que se derrumban en la avenida de la sección 9 (ruta baja debajo)
    "S11_CANON": 1.0,              # 1 = cañón (SelectCanon) de la sección 11 hacia el atajo
    "CANON_FUERZA": 30.0,          # ShotForce si se acierta (euc200: 30)
    "CANON_FUERZA_FALLO": 13.0,    # ShotForce_Fail (euc200: 13)
    "CANON_GIRO": 0.0,             # grados de giro del cañón si dispara hacia otro lado
    "CANON_ALTO": 14.0,            # m de la plataforma del atajo sobre la avenida
    "S13_GLOBOS": 1.0,             # 1 = columna de globos con anillos en el pozo del planeo final
    "S14_TUBERIA": 1.0,            # 1 = quickstep por una tubería con tropiezos en la sección 14
    "S15_RUTA_ALTA": 1.0,          # 1 = ruta alta final de la sección 15 (globos, aros y riel)
}


def leer_ajustes(ruta=os.path.join(os.path.dirname(os.path.abspath(__file__)), "ajustes.conf")):
    ajustes = dict(AJUSTES_POR_DEFECTO)
    leidos = set()
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            for n, linea in enumerate(f, 1):
                linea = linea.split("#", 1)[0].strip()
                if not linea:
                    continue
                if "=" not in linea:
                    print(f"TEU_AVISO ajustes.conf línea {n}: falta '=' ({linea})")
                    continue
                clave, valor = (p.strip() for p in linea.split("=", 1))
                try:
                    ajustes[clave] = float(valor)
                    leidos.add(clave)
                except ValueError:
                    print(f"TEU_AVISO ajustes.conf línea {n}: '{valor}' no es un número")
    for clave in AJUSTES_POR_DEFECTO:
        if clave not in leidos:
            print(f"TEU_AVISO ajustes.conf no define {clave}: se usa {AJUSTES_POR_DEFECTO[clave]:g}")
    return ajustes


AJUSTES = leer_ajustes()

# ----------------------------------------------------------------------------------------------
# Materiales: gris para el recorrido, un color por zona para las "intrusiones", costura morada y blanco
# ----------------------------------------------------------------------------------------------
COLORES = {
    "gris":    ((0.42, 0.42, 0.45), (0.30, 0.30, 0.33)),
    "ghz":     ((0.25, 0.70, 0.25), (0.55, 0.35, 0.15)),   # Green Hill: verde / tierra
    "cpz":     ((0.75, 0.20, 0.70), (0.25, 0.30, 0.55)),   # Chemical Plant: Mega Mack / metal
    "ssz":     ((0.90, 0.90, 0.85), (0.40, 0.75, 0.75)),   # Sky Sanctuary: mármol / turquesa
    "sph":     ((0.10, 0.12, 0.35), (0.85, 0.75, 0.20)),   # Speed Highway: noche / luces
    "cte":     ((0.85, 0.45, 0.15), (0.30, 0.30, 0.30)),   # City Escape: naranja / asfalto
    "ssh":     ((0.20, 0.55, 0.90), (0.85, 0.80, 0.60)),   # Seaside Hill: mar / arena
    "csc":     ((0.85, 0.15, 0.05), (0.20, 0.10, 0.08)),   # Crisis City: lava / ceniza
    "euc":     ((0.55, 0.35, 0.20), (0.80, 0.65, 0.30)),   # Rooftop Run: tejas / oro
    "pla":     ((0.60, 0.90, 0.10), (0.35, 0.35, 0.40)),   # Planet Wisp: lima / fábrica
    "costura": ((0.55, 0.05, 0.85), (0.95, 0.40, 1.00)),   # tejido del Time Eater
    "blanco":  ((0.97, 0.97, 0.97), (0.85, 0.85, 0.88)),   # White Space / color comido
    "agua":    ((0.10, 0.45, 0.85), (0.15, 0.55, 0.90)),   # agua (0.8.2: material propio, shader original en el juego)
}
# 0.8.0: texturas originales del juego (texturas.json; las extrae scripts/extraer_texturas.ps1 a TEU_TEXTURAS). Cada
# material con textura tiene tres variantes: suelo (caras horizontales), "_pared" (caras verticales) y "_grieta" (suelo
# con grietas moradas propias, en GRIETA_PORCENTAJE % de las caras de suelo). Sin los originales, cuadriculados propios.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "texturas.json"), encoding="utf-8") as _f:
    TEXTURAS = json.load(_f)["materiales"]
GRIETA_PORCENTAJE = 18
# 0.8.2: "variantes": false (el agua) = una sola textura en todas las caras, sin pared ni grietas
ORDEN_MATS = list(COLORES) + [f"{m}_{v}" for m in TEXTURAS if TEXTURAS[m].get("variantes", True)
                              for v in ("pared", "grieta")]
FONDO_ALFA = (0.16, 0.16, 0.18)     # 0.8.2: color sobre el que se mezclan las texturas con transparencia (ventanas)
MATS = {}
ZONAS = ("ghz", "cpz", "ssz", "sph", "cte", "ssh", "csc", "euc", "pla")


def _cuadriculado(ca, cb, n=128):
    import numpy as np
    y, x = np.mgrid[0:n, 0:n]
    par = (((x // (n // 8)) + (y // (n // 8))) % 2).astype(bool)
    pix = np.ones((n, n, 4), dtype=np.float32)
    pix[..., :3] = np.where(par[..., None], np.array(ca, dtype=np.float32), np.array(cb, dtype=np.float32))
    return pix


def _grietas(pix, semilla):
    """Grietas moradas propias sobre una textura (0.8.0): ramas que avanzan quebradas, con un núcleo morado brillante y
    un halo que tiñe el fondo (como el tejido del Time Eater). Se repiten sin cortes (todo en módulo n)."""
    import numpy as np
    rng = np.random.default_rng(semilla)
    n = pix.shape[0]
    esc = n / 512
    halo = np.zeros((n, n), dtype=np.float32)
    nucleo = np.zeros((n, n), dtype=np.float32)
    ramas = [(float(rng.uniform(0, n)), float(rng.uniform(0, n)), float(rng.uniform(0, 2 * math.pi)), 3.0 * esc + 1)
             for _ in range(2)]
    total = len(ramas)
    while ramas:
        x, y, ang, grosor = ramas.pop()
        for _ in range(int(n * 0.35)):
            ang += float(rng.normal(0, 0.3))
            x, y = (x + math.cos(ang) * 2) % n, (y + math.sin(ang) * 2) % n
            r = int(grosor * 3)
            for dy in range(-r, r + 1):
                for dx in range(-r, r + 1):
                    d = math.hypot(dx, dy)
                    yy, xx = int(y + dy) % n, int(x + dx) % n
                    halo[yy, xx] = max(halo[yy, xx], 1 - d / (r + 0.5))
                    if d <= grosor * 0.6:
                        nucleo[yy, xx] = 1.0
            if grosor > 1.2 and total < 7 and rng.random() < 0.02:
                total += 1
                ramas.append((x, y, ang + float(rng.choice((-1, 1))) * float(rng.uniform(0.6, 1.2)), grosor * 0.65))
            if rng.random() < 0.004:
                break
    morado = np.array((0.55, 0.05, 0.85), dtype=np.float32)
    brillo = np.array((0.95, 0.55, 1.0), dtype=np.float32)
    out = pix.copy()
    out[..., :3] = out[..., :3] * (1 - 0.65 * halo[..., None]) + morado * 0.65 * halo[..., None]
    out[..., :3] = np.where(nucleo[..., None] > 0, brillo, out[..., :3])
    return out


def crear_materiales(salida):
    import numpy as np
    carpeta_tex = os.environ.get("TEU_TEXTURAS", "")
    usadas = 0
    for nombre in ORDEN_MATS:
        base_m, _, variante = nombre.partition("_")
        if base_m not in COLORES or nombre in COLORES:
            base_m, variante = nombre, ""
        pix = None
        cfg = TEXTURAS.get(base_m)
        if cfg and carpeta_tex:
            ref = cfg["pared" if variante == "pared" else "suelo"].split("/")[1]
            ruta = os.path.join(carpeta_tex, ref + ".png")
            if os.path.exists(ruta):
                src = bpy.data.images.load(ruta)
                pix = np.array(src.pixels[:], dtype=np.float32).reshape(src.size[1], src.size[0], 4)
                # 0.8.2: el material es opaco; sin mezclar, bajo los píxeles transparentes salía basura (ventanas de sph)
                alfa = pix[..., 3:4]
                pix[..., :3] = pix[..., :3] * alfa + np.array(FONDO_ALFA, dtype=np.float32) * (1 - alfa)
                pix[..., 3] = 1.0
                bpy.data.images.remove(src)
                usadas += 1
        if pix is None:
            ca, cb = COLORES[base_m]
            if variante == "pared":
                ca, cb = tuple(c * 0.8 for c in ca), tuple(c * 0.8 for c in cb)
            pix = _cuadriculado(ca, cb)
        if variante == "grieta":
            pix = _grietas(pix, sum(map(ord, base_m)))
        alto, ancho_px = pix.shape[:2]
        img = bpy.data.images.new(f"teu_{nombre}_dif", ancho_px, alto)
        img.pixels = pix.ravel()
        img.filepath_raw = os.path.join(salida, f"teu_{nombre}_dif.png")
        img.file_format = "PNG"
        img.save()
        m = bpy.data.materials.new(f"teu_{nombre}")
        if m.node_tree is None:
            m.use_nodes = True
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = img
        m.node_tree.links.new(t.outputs["Color"], m.node_tree.nodes.get("Principled BSDF").inputs["Base Color"])
        MATS[nombre] = m


# ----------------------------------------------------------------------------------------------
# Constructor de geometría: una sola malla con índice de material por cara
# ----------------------------------------------------------------------------------------------
class Malla:
    def __init__(self):
        self.v, self.f, self.mat, self.uv = [], [], [], []

    def cara(self, pts, mat, uvs=None, hacia=None, variante=None):
        """Cara de 3 o 4 vértices. 'hacia' = punto hacia el que debe mirar la normal (invierte el orden si hace falta).
        variante (0.8.2): None = según la normal; "suelo" = textura de suelo (con grietas); "liso" = suelo sin grietas;
        "pared" = textura de pared."""
        pts = list(pts)
        uvs = list(uvs) if uvs else None
        if hacia is not None:
            ax, ay, az = (pts[1][k] - pts[0][k] for k in range(3))
            bx, by, bz = (pts[2][k] - pts[0][k] for k in range(3))
            n = (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)
            if sum(n[k] * (hacia[k] - pts[0][k]) for k in range(3)) < 0:
                pts.reverse()
                if uvs:                                   # 0.8.2: las UV dadas acompañan a sus vértices
                    uvs.reverse()
        i = len(self.v)
        self.v += pts
        self.f.append(tuple(range(i, i + len(pts))))
        mat, uvs = self._material_y_uv(pts, mat, uvs, variante)
        self.mat.append(ORDEN_MATS.index(mat))
        self.uv.append(uvs)

    @staticmethod
    def _material_y_uv(pts, mat, uvs, variante=None):
        """0.8.0: con textura original, las caras verticales usan la variante "_pared" y algunas de suelo la "_grieta"
        (elegidas por la posición: siempre las mismas). UV: las dadas (en unidades de 4 m) se escalan a los metros por
        repetición de la textura; sin UV, proyección plana en el plano de la cara (horizontal a lo largo y vertical
        hacia arriba en las paredes), desplazada cerca de 0 (los UV de media precisión pierden detalle lejos de 0)."""
        nx = ny = nz = 0.0
        for a, b in zip(pts, pts[1:] + pts[:1]):           # normal de Newell
            nx += (a[1] - b[1]) * (a[2] + b[2])
            ny += (a[2] - b[2]) * (a[0] + b[0])
            nz += (a[0] - b[0]) * (a[1] + b[1])
        ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / ln, ny / ln, nz / ln
        cfg = TEXTURAS.get(mat)
        metros = cfg["metros"] if cfg else 4.0
        if cfg and cfg.get("variantes", True):
            if variante == "pared" or (variante is None and abs(nz) < 0.55):
                mat = mat + "_pared"
            elif variante != "liso":
                c = [sum(p[k] for p in pts) / len(pts) for k in range(3)]
                h = ((int(math.floor(c[0] / 4)) * 73856093) ^ (int(math.floor(c[1] / 4)) * 19349663)
                     ^ (int(math.floor(c[2])) * 83492791))
                if h % 100 < GRIETA_PORCENTAJE:
                    mat = mat + "_grieta"
        if uvs:
            # 0.8.2: desplazadas cerca de 0 con un entero (la repetición no cambia; los UV de media precisión perdían
            # detalle lejos de 0 en las carreteras largas)
            f = 4.0 / metros
            uv = [(u * f, v * f) for u, v in uvs]
            u0, v0 = math.floor(min(u for u, _ in uv)), math.floor(min(v for _, v in uv))
            return mat, [(u - u0, v - v0) for u, v in uv]
        if abs(nz) < 0.9:                                   # e1 horizontal dentro del plano, e2 hacia arriba
            e1 = (-ny, nx, 0.0)
        else:
            e1 = tuple(pts[1][k] - pts[0][k] for k in range(3))
        l1 = math.sqrt(sum(c * c for c in e1)) or 1.0
        e1 = tuple(c / l1 for c in e1)
        e2 = (ny * e1[2] - nz * e1[1], nz * e1[0] - nx * e1[2], nx * e1[1] - ny * e1[0])
        if abs(nz) < 0.9 and e2[2] < 0:
            e2 = tuple(-c for c in e2)
        uv = [(sum(p[k] * e1[k] for k in range(3)) / metros, sum(p[k] * e2[k] for k in range(3)) / metros) for p in pts]
        u0, v0 = math.floor(min(u for u, _ in uv)), math.floor(min(v for _, v in uv))
        return mat, [(u - u0, v - v0) for u, v in uv]

    def quad(self, a, b, c, d, mat, uvs=None):
        self.cara([a, b, c, d], mat, uvs)

    def prisma(self, p0, p1, radio, mat, n=10, tapas=True):
        """Cilindro de n lados entre dos puntos cualesquiera (tuberías, columnas, agujas)."""
        d = [p1[k] - p0[k] for k in range(3)]
        largo = math.sqrt(sum(c * c for c in d)) or 1.0
        d = [c / largo for c in d]
        ref = (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)
        u = [d[1] * ref[2] - d[2] * ref[1], d[2] * ref[0] - d[0] * ref[2], d[0] * ref[1] - d[1] * ref[0]]
        lu = math.sqrt(sum(c * c for c in u))
        u = [c / lu for c in u]
        w = [d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0]]

        def anillo(p):
            return [tuple(p[k] + radio * (math.cos(2 * math.pi * j / n) * u[k] + math.sin(2 * math.pi * j / n) * w[k])
                          for k in range(3)) for j in range(n)]
        a, b = anillo(p0), anillo(p1)
        vueltas = max(1.0, round(2 * math.pi * radio / 4))
        for j in range(n):
            k = (j + 1) % n
            medio = tuple((a[j][m] + a[k][m] + b[j][m] + b[k][m]) / 4 for m in range(3))
            eje = tuple((p0[m] + p1[m]) / 2 for m in range(3))
            fuera = tuple(2 * medio[m] - eje[m] for m in range(3))
            u0, u1 = vueltas * j / n, vueltas * (j + 1) / n
            self.cara([a[j], a[k], b[k], b[j]], mat, [(u0, 0), (u1, 0), (u1, largo / 4), (u0, largo / 4)], hacia=fuera,
                      variante="pared")
        if tapas:
            for anillo_, centro, otro in ((a, p0, p1), (b, p1, p0)):
                fuera = tuple(2 * centro[m] - otro[m] for m in range(3))
                for j in range(n):
                    self.cara([tuple(centro), anillo_[j], anillo_[(j + 1) % n]], mat, hacia=fuera, variante="liso")

    def disco(self, centro, radio, normal, mat, n=20, grosor=0.6):
        """Disco (prisma corto) con el eje en la dirección 'normal'."""
        ln = math.sqrt(sum(c * c for c in normal))
        h = [c / ln * grosor / 2 for c in normal]
        self.prisma(tuple(centro[k] - h[k] for k in range(3)), tuple(centro[k] + h[k] for k in range(3)), radio, mat, n)

    def caja(self, centro, tam, rumbo, mat):
        """Caja orientada: centro (x,y,z de la base), tam (largo, ancho, alto), rumbo en radianes."""
        cx, cy, cz = centro
        L, W, H = tam
        c, s = math.cos(rumbo), math.sin(rumbo)

        def p(u, v, w):
            return (cx + u * c - v * s, cy + u * s + v * c, cz + w)
        P = [p(u, v, w) for w in (0, H) for v in (-W / 2, W / 2) for u in (-L / 2, L / 2)]
        # índices: 0..3 abajo (u-,v-),(u+,v-),(u-,v+),(u+,v+); 4..7 arriba
        caras = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (1, 3, 7, 5), (3, 2, 6, 7), (2, 0, 4, 6)]
        for cara in caras:
            pts = [P[k] for k in cara]
            self.quad(*pts, mat)                     # UV planas por cara (0.8.0)

    def objeto(self, nombre, col):
        me = bpy.data.meshes.new(nombre)
        me.from_pydata(self.v, [], self.f)
        for m in ORDEN_MATS:
            me.materials.append(MATS[m])
        for poly, mi in zip(me.polygons, self.mat):
            poly.material_index = mi
        uvl = me.uv_layers.new(name="UVMap")
        for poly, uvs in zip(me.polygons, self.uv):
            for li, uv in zip(poly.loop_indices, uvs):
                uvl.data[li].uv = uv
        me.validate()
        me.update()
        ob = bpy.data.objects.new(nombre, me)
        col.objects.link(ob)
        return ob


SOLIDO = Malla()      # recorrido + decoración sólida (visual y colisión)
SOLO_VISUAL = Malla()  # rieles de grind, costuras, ventanas, agua (sin colisión)
MUERTE = Malla()       # suelos de muerte bajo los huecos (solo colisión, tag DEAD)
DANO = Malla()         # zonas que hacen daño, p. ej. lava (solo colisión, tag DAMAGE)
INVISIBLE = Malla()    # paredes invisibles (solo colisión, tag ROCK; 0.7.16: muro en medio del loop)
ULTIMO_ANCHO = [12.0]  # ancho final de la última carretera (0.7.16: los tramos 2D toman ese ancho)
# Agua para correr encima con el boost (solo colisión). Copia el cuerpo sea02 de ssh200.phy.hkx (material 2 agua
# profunda + swa_col_player 10; tag AGUAHONDA, que construir_nivel.ps1 añade a los del HavokConverter.ini): con panel o
# boost se cruza (prueba de la 0.7.5). Descartadas: sea01 (material 12 + 5) mata aunque se vaya con boost (0.7.4);
# inside02 (material 14 + 23) no mata pero se atraviesa: es agua para nadar dentro (servirá para el tanque de CPZ).
# 0.9.0: cada cuerpo de agua va en su propio objeto (Havok trata el agua como envolvente convexa: varios trozos en un
# mismo objeto se unirían). Tags: AGUAHONDA (correr encima) y AGUAPASO (inside02, 14 + 23: se entra sin morir; es el
# volumen bajo el mar de la sección 4).
TAGS_AGUA = {"B": "AGUAHONDA", "PASO": "AGUAPASO"}
AGUA_CUERPOS = []      # (Malla, tag)
FONDO = Malla()        # 0.9.0: fondo no interactivo (sin colisión), en su propio objeto
ARCHIVOS_ENEMIGOS_EXTRA = set()   # archivos de enemigos que no son de la tabla ENEMIGOS (p. ej. EnemyEChaser)


def cuerpo_agua(variante="B"):
    """Malla nueva para un cuerpo de agua (se exporta como objeto aparte con el tag de la variante)."""
    m = Malla()
    AGUA_CUERPOS.append((m, TAGS_AGUA[variante]))
    return m
GUIAS = []             # (nombre, ID) de las splines guía (tirolinas): se declaran en Stage.stg.xml como <Guide>
OBJETOS = []           # (xml) set data
CURVAS = []            # (nombre, [[puntos riel 1], [puntos riel 2]?])
QUICKSTEPS = []        # nombres de splines @QS (se declaran en Stage.stg.xml como SingleForward)
# Para comprobar el margen alrededor de los cambios 3D<->2D (el homing se corta al cruzar uno, prueba de la 0.7.2).
# Puntos en Blender; sección en la que se colocaron.
CAMBIOS_2D = []        # (x, y, z, sección)
PUNTOS_ENEMIGO = []    # (x, y, z, sección, tipo)
TRAMOS_MUERTE = []     # ((x, y, z) inicio, (x, y, z) fin, sección): bordes de los huecos (a la altura del recorrido)
SID = [910000]
MIN_Z = [0.0]


def nuevo_id():
    SID[0] += 1
    return SID[0]


# ----------------------------------------------------------------------------------------------
# Recorrido: un "cursor" que avanza dejando carretera
# ----------------------------------------------------------------------------------------------
class Cursor:
    def __init__(self):
        self.x, self.y, self.z, self.th = 0.0, 0.0, 0.0, 0.0
        self.pend = 0.0          # pendiente del suelo en el punto actual (radianes, + = cuesta arriba)

    def frame(self, adelante=0.0, lado=0.0, arriba=0.0):
        c, s = math.cos(self.th), math.sin(self.th)
        return (self.x + adelante * c - lado * s, self.y + adelante * s + lado * c, self.z + arriba)

    def avanzar(self, d, dz=0.0):
        self.x += d * math.cos(self.th)
        self.y += d * math.sin(self.th)
        self.z += dz
        registrar_eje(d)


K = Cursor()


# ----------------------------------------------------------------------------------------------
# Secciones, tiempo estimado y control de solapes
# ----------------------------------------------------------------------------------------------
# Velocidades medias (m/s) por tipo de tramo. Calibradas para que la versión de 8 secciones (0.6.x, ~1,5 km)
# dé ~55 s, que es lo que tardó el usuario ("menos de 60 s"). Se recalibran con cada prueba.
VEL = {"rapido": 50.0, "3d": 35.0, "plataformas": 15.0, "2d": 12.0, "grind": 45.0}
RITMO = ["3d"]
SECCIONES = []          # [nombre, segundos, metros]
EJE = []                # (x, y, z, s_total, índice_sección) muestras del eje del recorrido
S_TOTAL = [0.0]
PM_ID = [0]
INICIOS_SECCION = []    # (punto Blender del checkpoint, rumbo) de cada sección, en orden


RAMAL = [None]          # 0.8.3: nombre del ramal (ruta alternativa) que se está construyendo, o None
EJE_RAMAL = []          # (x, y, z, s_ramal, nombre) muestras del eje de los ramales


EJE_MARCA = [-1]         # 0.10.0: último punto de EJE al que ya se le asignó tiempo
T_TOTAL = [0.0]          # 0.10.0: tiempo estimado acumulado (cada punto de EJE lleva el suyo en el índice 5)
RAMAL_TIEMPO = {}        # 0.10.0: segundos estimados de cada ramal
RAMAL_TIPO = {}          # 0.10.0: "alta" (debe ahorrar tiempo), "baja" (debe costarlo) o "secreta"


def registrar_eje(d):
    if RAMAL[0]:                                    # los ramales no cuentan en el recorrido principal (0.8.3)
        s_r = EJE_RAMAL[-1][3] + abs(d) if EJE_RAMAL and EJE_RAMAL[-1][4] == RAMAL[0] else abs(d)
        EJE_RAMAL.append((K.x, K.y, K.z, s_r, RAMAL[0]))
        return
    S_TOTAL[0] += abs(d)
    EJE.append((K.x, K.y, K.z, S_TOTAL[0], len(SECCIONES) - 1, T_TOTAL[0]))


def ritmo(tipo):
    """Tipo de los tramos que siguen (para la estimación de tiempo): rapido, 3d, plataformas, 2d, grind."""
    RITMO[0] = tipo


def sumar_tiempo(segundos, metros=0.0):
    if RAMAL[0]:
        RAMAL_TIEMPO[RAMAL[0]] = RAMAL_TIEMPO.get(RAMAL[0], 0.0) + segundos
        return
    if SECCIONES:
        SECCIONES[-1][1] += segundos
        SECCIONES[-1][2] += metros
    # el tiempo del tramo se reparte, según la distancia, entre los puntos del eje añadidos desde la última llamada
    i0 = EJE_MARCA[0]
    t0 = T_TOTAL[0]
    T_TOTAL[0] += segundos
    if EJE and i0 < len(EJE) - 1:
        s0 = EJE[i0][3] if i0 >= 0 else 0.0
        s1 = EJE[-1][3]
        for i in range(max(0, i0 + 1), len(EJE)):
            f = (EJE[i][3] - s0) / (s1 - s0) if s1 > s0 else 1.0
            EJE[i] = EJE[i][:5] + (t0 + segundos * f,)
    elif EJE:
        EJE[-1] = EJE[-1][:5] + (T_TOTAL[0],)
    EJE_MARCA[0] = len(EJE) - 1


def seccion(nombre, checkpoint=True):
    """Empieza una sección: la anota para el informe de tiempo y pone un checkpoint (PointMarker) 6 m antes,
    sobre el final de la carretera anterior."""
    if SECCIONES and checkpoint:
        punto_control(-6)
    # salida de prueba (ajustes.conf: INICIO_SECCION); la de la sección 1 en la salida original (x 2), no detrás de la
    # pared del inicio (0.7.11)
    INICIOS_SECCION.append((K.frame(-6 if SECCIONES else 2, 0, 0.1), K.th))
    SECCIONES.append([nombre, 0.0, 0.0])
    ritmo("3d")


def informe_tiempo():
    total = 0.0
    for nombre, seg, metros in SECCIONES:
        total += seg
        print(f"TEU_TIEMPO {nombre}: {seg:.0f} s ({metros:.0f} m)")
    print(f"TEU_TIEMPO_TOTAL {total:.0f} s, {sum(s[2] for s in SECCIONES):.0f} m")
    if total < 300:
        print(f"TEU_AVISO tiempo estimado {total:.0f} s < 300 s")
    return total


def comprobar_solapes(dist_h=30.0, dist_v=22.0, separacion=150.0):
    """Avisa si el recorrido pasa cerca de sí mismo (dos puntos del eje a menos de dist_h en horizontal y dist_v en
    vertical, separados más de 'separacion' metros de recorrido)."""
    celdas = {}
    for p in EJE:
        celdas.setdefault((int(p[0] // dist_h), int(p[1] // dist_h)), []).append(p)
    avisos = set()
    for (cx, cy), pts in celdas.items():
        vecinos = [q for dx in (-1, 0, 1) for dy in (-1, 0, 1) for q in celdas.get((cx + dx, cy + dy), [])]
        for p in pts:
            for q in vecinos:
                if q[3] - p[3] > separacion and math.hypot(p[0] - q[0], p[1] - q[1]) < dist_h and abs(p[2] - q[2]) < dist_v:
                    avisos.add((SECCIONES[p[4]][0] if p[4] >= 0 else "?", SECCIONES[q[4]][0] if q[4] >= 0 else "?"))
    for a, b in sorted(avisos):
        print(f"TEU_AVISO solape: '{a}' pasa cerca de '{b}'")
    return len(avisos)


def seccion_actual():
    return SECCIONES[-1][0] if SECCIONES else "?"


def _dist_segmento(p, a, b):
    """Distancia horizontal de p al segmento a-b, y diferencia de altura con el punto más cercano."""
    ax, ay = b[0] - a[0], b[1] - a[1]
    l2 = ax * ax + ay * ay
    t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * ax + (p[1] - a[1]) * ay) / l2))
    q = (a[0] + ax * t, a[1] + ay * t, a[2] + (b[2] - a[2]) * t)
    return math.hypot(p[0] - q[0], p[1] - q[1]), abs(p[2] - q[2])


def comprobar_margen_2d(dist_v=25.0):
    """Avisa de enemigos o huecos (suelos de muerte) a menos de MARGEN_CAMBIO_2D m en horizontal de un cambio
    3D<->2D: un homing attack que cruza el cambio de modo se cancela (prueba de la 0.7.2)."""
    margen = AJUSTES["MARGEN_CAMBIO_2D"] - 0.5      # tolerancia: el primer hueco de tramo_2d cae justo en el margen
    n = 0
    for cx, cy, cz, sec in CAMBIOS_2D:
        for ex, ey, ez, sec_e, tipo in PUNTOS_ENEMIGO:
            d = math.hypot(ex - cx, ey - cy)
            if d < margen and abs(ez - cz) < dist_v:
                print(f"TEU_AVISO margen 2D: {tipo} ({sec_e}) a {d:.0f} m de un cambio de modo ({sec})")
                n += 1
        for a, b, sec_m in TRAMOS_MUERTE:
            d, dz = _dist_segmento((cx, cy, cz), a, b)
            if d < margen and dz < dist_v:
                print(f"TEU_AVISO margen 2D: hueco ({sec_m}) a {d:.0f} m de un cambio de modo ({sec})")
                n += 1
    print(f"TEU_MARGEN_2D {len(CAMBIOS_2D)} cambios de modo, margen {margen:g} m, {n} avisos")
    return n


class Tramo:
    """Muestras (x, y, z, rumbo, s) del eje de un tramo de carretera, para colocar objetos sobre él."""

    def __init__(self, muestras):
        self.m = muestras
        self.largo = muestras[-1][4]

    def estado(self, s):
        s = max(0.0, min(self.largo, s))
        for a, b in zip(self.m, self.m[1:]):
            if a[4] <= s <= b[4]:
                t = (s - a[4]) / (b[4] - a[4]) if b[4] > a[4] else 0.0
                return tuple(a[i] + (b[i] - a[i]) * t for i in range(4))
        return self.m[-1][:4]

    def pendiente(self, s):
        """Ángulo de la pendiente en s (radianes, + = cuesta arriba)."""
        a, b = self.estado(max(0.0, s - 1.0)), self.estado(min(self.largo, s + 1.0))
        return math.atan2(b[2] - a[2], math.hypot(b[0] - a[0], b[1] - a[1]))


class en:
    """with en(tramo, s): coloca temporalmente el cursor en el punto s del tramo (sobre la carretera)."""

    def __init__(self, tramo, s):
        self.t, self.s = tramo, s

    def __enter__(self):
        self.guardado = (K.x, K.y, K.z, K.th, K.pend)
        K.x, K.y, K.z, K.th = self.t.estado(self.s)
        K.pend = self.t.pendiente(self.s)
        return K

    def __exit__(self, *exc):
        K.x, K.y, K.z, K.th, K.pend = self.guardado


class ramal:
    """with ramal("s4_alta", adelante, lado, arriba, giro_grados): ruta alternativa (0.8.3). Pone el cursor en ese
    punto (respecto al cursor actual; dentro de 'with en(tramo, s)' se puede partir de cualquier punto de un tramo) y
    al salir lo devuelve a donde estaba. Lo que se construye dentro no suma tiempo ni metros a la sección, no cambia el
    ancho de referencia de los 2D y su eje va a EJE_RAMAL: comprobar_solapes no lo compara con la ruta principal (los
    ramales pasan por encima o por debajo a propósito); comprobar_ramales avisa si se mete DENTRO de ella."""

    def __init__(self, nombre, adelante=0.0, lado=0.0, arriba=0.0, giro_grados=0.0, tipo=None):
        self.nombre, self.d = nombre, (adelante, lado, arriba, giro_grados)
        if tipo:
            RAMAL_TIPO[nombre] = tipo

    def __enter__(self):
        self.guardado = (K.x, K.y, K.z, K.th, K.pend, ULTIMO_ANCHO[0], RITMO[0], RAMAL[0])
        x, y, z = K.frame(*self.d[:3])
        K.x, K.y, K.z, K.th, K.pend = x, y, z, K.th + math.radians(self.d[3]), 0.0
        RAMAL[0] = self.nombre
        EJE_RAMAL.append((x, y, z, 0.0, self.nombre))
        return K

    def __exit__(self, *exc):
        K.x, K.y, K.z, K.th, K.pend, ULTIMO_ANCHO[0], RITMO[0], RAMAL[0] = self.guardado


RAMALES_POR_RESORTE = set()   # ramales de caída que vuelven a la ruta con resortes (no se exige que acaben en ella)


def marcar_ramal(p):
    """Anota un punto absoluto (p. ej. el final de una plataforma) en el eje del ramal que se está construyendo."""
    if RAMAL[0]:
        ult = [e for e in EJE_RAMAL if e[4] == RAMAL[0]]
        s_r = (ult[-1][3] + math.dist(p, ult[-1][:3])) if ult else 0.0
        EJE_RAMAL.append((p[0], p[1], p[2], s_r, RAMAL[0]))


def comprobar_ramales(dist_h=9.0, dist_v=3.0, margen=35.0):
    """Avisa si un ramal se mete dentro de la ruta principal (a menos de dist_h en horizontal y dist_v en vertical),
    fuera de sus primeros y últimos 'margen' metros (donde sale de ella y vuelve a ella)."""
    largos = {}
    for _, _, _, s_r, n in EJE_RAMAL:
        largos[n] = max(largos.get(n, 0.0), s_r)
    avisos = set()
    minimo = {}                       # distancia horizontal mínima al eje principal a menos de dist_v de altura
    for x, y, z, s_r, n in EJE_RAMAL:
        if s_r < margen or s_r > largos[n] - margen:
            continue
        for q in EJE:
            d = math.hypot(x - q[0], y - q[1])
            if abs(z - q[2]) < dist_v and d < minimo.get(n, (1e9, 0))[0]:
                minimo[n] = (d, s_r)
            if d < dist_h and abs(z - q[2]) < dist_v:
                avisos.add((n, SECCIONES[q[4]][0] if q[4] >= 0 else "?"))
    for n, sec in sorted(avisos):
        print(f"TEU_AVISO ramal '{n}' se mete en la ruta principal ({sec})")
    # 0.9.0: cada ramal debe volver a la ruta principal: su último punto a <= 15 m en horizontal y <= 3 m de altura de
    # un punto del eje (los de caída, en RAMALES_POR_RESORTE, vuelven con resortes)
    ultimos = {}
    for x, y, z, s_r, n in EJE_RAMAL:
        if s_r >= ultimos.get(n, (-1.0,))[0]:
            ultimos[n] = (s_r, x, y, z)
    for n, (_, x, y, z) in sorted(ultimos.items()):
        if n in RAMALES_POR_RESORTE:
            continue
        d = float("inf")                       # distancia a los segmentos del eje (un avance largo es un solo punto)
        for a_, b_ in zip(EJE, EJE[1:]):
            dh, dv = _dist_segmento((x, y, z), a_, b_)
            if dv <= 3.0:
                d = min(d, dh)
        if d > 15.0:
            print(f"TEU_AVISO ramal '{n}' no vuelve a la ruta principal (su final queda a {d:.0f} m)")
            avisos.add((n, "final"))
    # 0.10.0 (regla de Unleashed Project): la ruta alta ahorra >= 1 s y el 15 %, y la baja cuesta >= 2 s, frente al tramo
    # principal que sustituye (entre los puntos del eje más cercanos a su salida y a su final)
    def t_eje(p):
        return min(EJE, key=lambda q: math.dist(p, q[:3]))[5]
    primeros = {}
    for x, y, z, s_r, n in EJE_RAMAL:
        if n not in primeros or s_r < primeros[n][0]:
            primeros[n] = (s_r, (x, y, z))
    tiempos = []
    for n in largos:
        tipo = RAMAL_TIPO.get(n, "baja" if n in RAMALES_POR_RESORTE else "alta")
        t_r = RAMAL_TIEMPO.get(n, largos[n] / VEL["3d"])
        t_p = max(0.0, t_eje(ultimos[n][1:]) - t_eje(primeros[n][1]))
        dif = t_p - t_r
        tiempos.append(f"{n} ({tipo}) {t_r:.1f} s frente a {t_p:.1f} s")
        umbral = max(1.0, 0.15 * t_p)
        if tipo == "alta" and dif < umbral:
            print(f"TEU_AVISO ramal '{n}' (ruta alta) solo ahorra {dif:.1f} s (mínimo {umbral:.1f}: 1 s y el 15 %)")
            avisos.add((n, "tiempo"))
        elif tipo == "baja" and -dif < 2.0:
            print(f"TEU_AVISO ramal '{n}' (ruta baja) solo cuesta {-dif:.1f} s (mínimo 2)")
            avisos.add((n, "tiempo"))
    print("TEU_RAMALES_TIEMPO " + ", ".join(tiempos))
    print(f"TEU_RAMALES {len(largos)} ramales: " + ", ".join(
        f"{n} {l:.0f} m (a {minimo.get(n, (float('inf'), 0))[0]:.0f} m del eje en su metro "
        f"{minimo.get(n, (0, 0))[1]:.0f})" for n, l in largos.items()))
    return len(avisos)


def _triangulos(malla):
    """Triángulos (numpy, n × 3 × 3) de una Malla (las caras de 4 vértices se parten en dos)."""
    import numpy as np
    v = np.array(malla.v, dtype=float)
    tris = []
    for f in malla.f:
        for k in range(1, len(f) - 1):
            tris.append((f[0], f[k], f[k + 1]))
    return v[np.array(tris)] if tris else np.zeros((0, 3, 3))


def _dist_punto_triangulos(p, T):
    """Distancia de p a cada triángulo de T (n × 3 × 3), vectorizada (Ericson, Real-Time Collision Detection 5.1.5)."""
    import numpy as np
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    ab, ac, ap = b - a, c - a, p - a
    d1, d2 = (ab * ap).sum(1), (ac * ap).sum(1)
    bp = p - b
    d3, d4 = (ab * bp).sum(1), (ac * bp).sum(1)
    cp = p - c
    d5, d6 = (ab * cp).sum(1), (ac * cp).sum(1)
    va = d3 * d6 - d5 * d4
    vb = d5 * d2 - d1 * d6
    vc = d1 * d4 - d3 * d2
    den = va + vb + vc
    den = np.where(np.abs(den) < 1e-12, 1e-12, den)
    v_ = vb / den
    w_ = vc / den
    q = a + ab * v_[:, None] + ac * w_[:, None]                     # dentro de la cara
    # regiones de vértices y aristas
    m = (d1 <= 0) & (d2 <= 0)
    q[m] = a[m]
    m = (d3 >= 0) & (d4 <= d3)
    q[m] = b[m]
    m = (d6 >= 0) & (d5 <= d6)
    q[m] = c[m]
    m = (vc <= 0) & (d1 >= 0) & (d3 <= 0)
    t = d1 / np.where(np.abs(d1 - d3) < 1e-12, 1e-12, d1 - d3)
    q[m] = (a + ab * t[:, None])[m]
    m = (vb <= 0) & (d2 >= 0) & (d6 <= 0)
    t = d2 / np.where(np.abs(d2 - d6) < 1e-12, 1e-12, d2 - d6)
    q[m] = (a + ac * t[:, None])[m]
    m = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0)
    t = (d4 - d3) / np.where(np.abs((d4 - d3) + (d5 - d6)) < 1e-12, 1e-12, (d4 - d3) + (d5 - d6))
    q[m] = (b + (c - b) * t[:, None])[m]
    return np.sqrt(((p - q) ** 2).sum(1))


def comprobar_rieles(inicio=10.0, fin=4.0, pegado=0.25, radio_sonic=0.45, alto_sonic=(0.4, 1.4)):
    """0.9.0: avisa si el principio (primeros 'inicio' m) o el final (últimos 'fin' m) de un riel de grind (@GR) está
    superpuesto con el terreno sólido: una cara a menos de 'pegado' m de la spline (el riel queda dentro o encima
    del suelo o de una pared) o dentro del espacio que ocupa Sonic sobre el riel (cilindro de 'radio_sonic' m entre
    'alto_sonic' m por encima). El suelo bajo el riel a 0,35 m (riel()) no cuenta."""
    import numpy as np
    T = _triangulos(SOLIDO)
    tmin, tmax = T.min(1), T.max(1)
    avisos = 0
    n = 0
    for nombre, rieles in CURVAS:
        if "@GR" not in nombre:
            continue
        for pts in rieles:
            n += 1
            largos = [0.0]
            for a, b in zip(pts, pts[1:]):
                largos.append(largos[-1] + math.dist(a, b))
            total = largos[-1]

            def punto(s_):
                for (a, b), l0, l1 in zip(zip(pts, pts[1:]), largos, largos[1:]):
                    if l0 <= s_ <= l1:
                        t = (s_ - l0) / (l1 - l0) if l1 > l0 else 0.0
                        return np.array([a[k] + (b[k] - a[k]) * t for k in range(3)])
                return np.array(pts[-1], dtype=float)
            for extremo, s0, s1 in (("empieza", 0.0, min(inicio, total)), ("acaba", max(0.0, total - fin), total)):
                muestras = [punto(s0 + (s1 - s0) * k / 20) for k in range(21)]
                caja_min = np.min(muestras, 0) - 2.0
                caja_max = np.max(muestras, 0) + 2.0
                sel = np.all(tmax >= caja_min, 1) & np.all(tmin <= caja_max, 1)
                Ts = T[sel]
                if not len(Ts):
                    continue
                peor = None
                for k, q in enumerate(muestras):
                    d = _dist_punto_triangulos(q, Ts).min()
                    if d < pegado:
                        peor = peor or (f"a {d:.2f} m del terreno", s0 + (s1 - s0) * k / 20)
                    for h in np.linspace(alto_sonic[0], alto_sonic[1], 4):
                        d2 = _dist_punto_triangulos(q + np.array([0.0, 0.0, h]), Ts).min()
                        if d2 < radio_sonic:
                            peor = peor or (f"terreno a {d2:.2f} m del cuerpo de Sonic ({h:.1f} m sobre el riel)",
                                            s0 + (s1 - s0) * k / 20)
                            break
                if peor:
                    avisos += 1
                    print(f"TEU_AVISO riel '{nombre}' {extremo} superpuesto: {peor[0]} en su metro {peor[1]:.1f}")
    print(f"TEU_RIELES {n} rieles de grind revisados, {avisos} avisos")
    return avisos


def plataforma_movil(adelante, lado=0.0, arriba=0.0, tipo="lanzadera", hasta=None, velocidad=4.0, espera=2.0,
                     amplitud=2.5, ciclo=0.3):
    """Plataforma móvil GeneralFloor (0.8.3; el escenario bpc ya trae dos, así que su modelo carga). Campos de los
    originales:
      tipo "lanzadera" (ssh200: MoveType 2, MoveTypeGeneral 2): va y vuelve entre su posición y 'hasta'
        (adelante, lado, arriba respecto al cursor), a 'velocidad', esperando 'espera' s en cada extremo.
      tipo "vaiven" (bpc/euc200: MoveType 1): sube y baja 'amplitud' m, 'ciclo' vueltas por segundo."""
    pos = K.frame(adelante, lado, arriba)
    pj = a_juego(pos)
    if tipo == "lanzadera":
        destino = a_juego(K.frame(*hasta))
        mov = (f"<MoveType>2</MoveType><MoveTypeGeneral>2</MoveTypeGeneral><MoveVel>{velocidad:g}</MoveVel>"
               f"<OnFloorTime>{espera:g}</OnFloorTime>")
        lista = f"<PositionList>{xyz('Position0', destino)}</PositionList>"
        amp, cic = 0.64, 0.5
    else:
        mov = "<MoveType>1</MoveType><MoveTypeGeneral>0</MoveTypeGeneral><MoveVel>5</MoveVel><OnFloorTime>1.5</OnFloorTime>"
        lista = "<PositionList />"
        amp, cic = amplitud, ciclo
    campos = (f"<Amplitude>{amp:g}</Amplitude><AttachOffsetX>0</AttachOffsetX><AttachOffsetY>0</AttachOffsetY>"
              "<AttachOffsetZ>0</AttachOffsetZ><AttachTarget /><BeginEdge>false</BeginEdge>"
              f"<Cycle>{cic:g}</Cycle><FallPointIndex>-1</FallPointIndex><FallPointTime>-0.1</FallPointTime>"
              "<FallTime>0</FallTime><FloorSize>1</FloorSize><FloorType>0</FloorType><ForceGrid>false</ForceGrid>"
              "<Gravity>45</Gravity><GroundOffset>0</GroundOffset><InitOffset>0</InitOffset><IsBreakable>false</IsBreakable>"
              "<IsCastShadow>true</IsCastShadow><IsEnableFall>false</IsEnableFall><IsMessageON>false</IsMessageON>"
              "<IsRelativePosition>true</IsRelativePosition><IsReverse>false</IsReverse><IsWallJump>false</IsWallJump>"
              f"{xyz('LightFieldOffset', pj)}<ModelInterval>3</ModelInterval><ModelNum>1</ModelNum>{mov}"
              f"<Phase>0</Phase>{lista}<RailDir>0</RailDir><Range>100</Range><Ratio>0</Ratio><ResetTime>10</ResetTime>"
              "<StartByNotify>false</StartByNotify><UsePointFloor>false</UsePointFloor><UseStartSE>false</UseStartSE>"
              "<VisibleRail>false</VisibleRail><WaitShakeTime>-0.1</WaitShakeTime>")
    return obj("GeneralFloor", campos, pos=pos, q=(1.0, 0.0, 0.0, 0.0))


def carretera(largo, ancho=12.0, dz=0.0, giro_grados=0.0, muros=1.2, mat="gris", mat_muro=None, paso=4.0, grosor=2.0,
              muro_izq=None, muro_der=None, ancho_final=None, muro_solido=False):
    """Tramo de carretera desde el cursor: largo (m), desnivel total dz, giro total (curva suave). Devuelve un Tramo.
    muro_izq / muro_der (altura en m) permiten un muro distinto por lado; izquierda = lado +, derecha = lado −.
    ancho_final (0.7.12): el ancho pasa de 'ancho' a 'ancho_final' a lo largo del tramo (embudo).
    muro_solido (0.7.12): muros como cajas de 1 m de grosor por fuera del borde en lugar de caras dobles (en el mismo
    plano, a gran velocidad se atravesaban)."""
    alturas_muro = {1: muros if muro_izq is None else muro_izq, -1: muros if muro_der is None else muro_der}
    a_fin = ancho if ancho_final is None else ancho_final
    n = max(1, int(math.ceil(largo / paso)))
    giro = math.radians(giro_grados)
    secciones = []
    for i in range(n + 1):
        secciones.append((K.x, K.y, K.z, K.th, i * largo / n))
        if i < n:
            K.th += giro / n / 2
            K.avanzar(largo / n, dz / n)
            K.th += giro / n / 2
    sumar_tiempo(largo / VEL[RITMO[0]], largo)
    mm = mat_muro or mat
    s_der = s_izq = 0.0                       # 0.8.2: largo recorrido por cada borde (en las curvas no es el mismo)
    for (x0, y0, z0, t0, s0), (x1, y1, z1, t1, s1) in zip(secciones, secciones[1:]):
        def borde(x, y, z, t, lado, h):
            return (x - lado * math.sin(t), y + lado * math.cos(t), z + h)
        w0 = ancho + (a_fin - ancho) * s0 / largo                                    # ancho en cada extremo
        w1 = ancho + (a_fin - ancho) * s1 / largo
        a, b = borde(x0, y0, z0, t0, -w0 / 2, 0), borde(x1, y1, z1, t1, -w1 / 2, 0)
        c, d = borde(x1, y1, z1, t1, w1 / 2, 0), borde(x0, y0, z0, t0, w0 / 2, 0)
        sd1, si1 = s_der + math.dist(a, b), s_izq + math.dist(d, c)
        uvs = [(s_der / 4, -w0 / 8), (sd1 / 4, -w1 / 8), (si1 / 4, w1 / 8), (s_izq / 4, w0 / 8)]
        s_der, s_izq = sd1, si1
        SOLIDO.quad(a, b, c, d, mat, uvs)                                            # superficie
        ab, bb = borde(x0, y0, z0, t0, -w0 / 2, -grosor), borde(x1, y1, z1, t1, -w1 / 2, -grosor)
        cb, db = borde(x1, y1, z1, t1, w1 / 2, -grosor), borde(x0, y0, z0, t0, w0 / 2, -grosor)
        SOLIDO.quad(db, cb, bb, ab, mat)                                             # fondo
        SOLIDO.quad(ab, bb, b, a, mat)                                               # lateral izq.
        SOLIDO.quad(c, cb, db, d, mat)                                               # lateral der.
        for signo, alto_muro in alturas_muro.items():
            if not alto_muro:
                continue
            p0, p1 = borde(x0, y0, z0, t0, signo * w0 / 2, 0), borde(x1, y1, z1, t1, signo * w1 / 2, 0)
            if muro_solido:                          # caja de 1 m de grosor por fuera del borde, desde el fondo
                e0, e1 = borde(x0, y0, z0, t0, signo * (w0 / 2 + 0.5), 0), borde(x1, y1, z1, t1, signo * (w1 / 2 + 0.5), 0)
                largo_s = math.hypot(e1[0] - e0[0], e1[1] - e0[1])
                SOLIDO.caja(((e0[0] + e1[0]) / 2, (e0[1] + e1[1]) / 2, min(e0[2], e1[2]) - grosor),
                            (largo_s + 0.3, 1.0, alto_muro + grosor + abs(e1[2] - e0[2])),
                            math.atan2(e1[1] - e0[1], e1[0] - e0[0]), mm)
                continue
            q0, q1 = borde(x0, y0, z0, t0, signo * w0 / 2, alto_muro), borde(x1, y1, z1, t1, signo * w1 / 2, alto_muro)
            SOLIDO.quad(p0, p1, q1, q0, mm)          # dos caras: se ve y colisiona desde ambos lados
            SOLIDO.quad(p1, p0, q0, q1, mm)
    MIN_Z[0] = min(MIN_Z[0], min(sec[2] for sec in secciones) - grosor)
    ULTIMO_ANCHO[0] = a_fin
    return Tramo(secciones)


def fondo_rectangular(largo, ancho, mat, alto_fondo=2.5, alto_lados=1.2, mat_muro=None):
    """Terreno DETRÁS del cursor (inicio del nivel): losa de largo × ancho m y 2 m de grosor, con paredes laterales
    que prolongan las de la carretera (alto_lados) y una pared al fondo (alto_fondo), todas cajas de 1 m de grosor
    por fuera del borde. 0.7.14: rectangular (el semicírculo de la 0.7.13 podía dar problemas de textura). No mueve
    el cursor."""
    mm = mat_muro or mat
    plataforma(-largo, 0, 0, largo, ancho, alto=2.0, mat=mat)
    for signo in (1, -1):                                 # laterales (1 m más largas para cerrar las esquinas)
        x, y, z = K.frame(-largo / 2 - 0.5, signo * (ancho / 2 + 0.5), -2.0)
        SOLIDO.caja((x, y, z), (largo + 1.0, 1.0, alto_lados + 2.0), K.th, mm)
    x, y, z = K.frame(-largo - 0.5, 0, -2.0)              # fondo
    SOLIDO.caja((x, y, z), (1.0, ancho + 2.0, alto_fondo + 2.0), K.th, mm)
    MIN_Z[0] = min(MIN_Z[0], z)


def plataforma(adelante, lado, arriba, largo, ancho, alto=2.0, mat="gris", rumbo=None):
    x, y, z = K.frame(adelante + largo / 2, lado, arriba - alto)
    SOLIDO.caja((x, y, z), (largo, ancho, alto), K.th if rumbo is None else rumbo, mat)
    MIN_Z[0] = min(MIN_Z[0], z)


def decorado(adelante, lado, arriba, tam, mat, rumbo_extra=0.0):
    """Bloque de 'intrusión' de otra zona (sólido)."""
    x, y, z = K.frame(adelante, lado, arriba)
    SOLIDO.caja((x, y, z), tam, K.th + math.radians(rumbo_extra), mat)


def visual(adelante, lado, arriba, tam, mat, rumbo_extra=0.0):
    """Bloque solo visual (sin colisión): costuras, charcos, ventanas, agua."""
    x, y, z = K.frame(adelante, lado, arriba)
    SOLO_VISUAL.caja((x, y, z), tam, K.th + math.radians(rumbo_extra), mat)


def tubo(desde, hasta, radio, mat, solido=True, n=10):
    """Cilindro entre dos puntos dados en el marco del cursor: (adelante, lado, arriba)."""
    (SOLIDO if solido else SOLO_VISUAL).prisma(K.frame(*desde), K.frame(*hasta), radio, mat, n)


def costura(ancho, adelante=0.0):
    """Franja morada del Time Eater cruzando la pista (visual), con dos postes: marca la unión entre dos eras."""
    visual(adelante, 0, 0.03, (1.2, ancho, 0.02), "costura")
    for lado in (-ancho / 2 - 0.5, ancho / 2 + 0.5):
        tubo((adelante, lado, -1), (adelante, lado, 5), 0.35, "costura", solido=False, n=6)


def arco_costura(ancho, adelante=0.0, alto=6.0):
    """Arco morado sobre la pista (sólido): portal entre dos eras."""
    decorado(adelante, 0, alto, (2, ancho, 1), "costura")
    decorado(adelante, -ancho / 2 - 0.5, 0, (2, 1, alto), "costura")
    decorado(adelante, ancho / 2 + 0.5, 0, (2, 1, alto), "costura")


def charco_dano(adelante, lado, largo, ancho, mat="csc"):
    """Mancha que hace daño (lava, Mega Mack): placa visual fina + colisión @DAMAGE un poco más alta."""
    visual(adelante, lado, 0.02, (largo, ancho, 0.04), mat)
    x, y, z = K.frame(adelante, lado, 0.0)
    DANO.caja((x, y, z), (largo * 0.9, ancho * 0.9, 0.12), K.th, "gris")


def cuna(adelante, lado, largo, ancho, alto, mat):
    """Cuña sólida (rampa) que sube de 0 a 'alto' a lo largo de 'largo' hacia adelante. Con largo = alto, 45°."""
    def p(u, v, w):
        return K.frame(adelante + u, lado + v, w)
    a0, b0 = p(0, -ancho / 2, 0), p(0, ancho / 2, 0)
    a1, b1 = p(largo, -ancho / 2, 0), p(largo, ancho / 2, 0)
    a2, b2 = p(largo, -ancho / 2, alto), p(largo, ancho / 2, alto)
    dentro = p(largo * 0.66, 0, alto * 0.33)
    for cara in ([a0, a2, b2, b0], [a1, b1, b2, a2], [a0, b0, b1, a1], [a0, a1, a2], [b0, b2, b1]):
        fuera = tuple(2 * sum(q[k] for q in cara) / len(cara) - dentro[k] for k in range(3))
        SOLIDO.cara(cara, mat, hacia=fuera, variante="suelo" if cara[0] is a0 and cara[1] is a2 else "pared")


def agua(adelante, largo, ancho=20.0, variante="B", profundidad=12.0, muerte=True, cuerpo=None):
    """Tramo de agua para cruzar corriendo con el boost: colisión de agua 0,2 m bajo la pista, placa azul visual y suelo
    de muerte debajo (sin boost, Sonic se hunde). Ver TAGS_AGUA. 0.9.0: muerte=False quita el suelo de muerte (el mar de
    la sección 4 tiene debajo un fondo marino); cuerpo = Malla de cuerpo_agua() para juntar varios tramos seguidos."""
    x, y, z = K.frame(adelante + largo / 2, 0, -0.2)
    (cuerpo or cuerpo_agua(variante)).caja((x, y, z - 0.5), (largo, ancho, 0.5), K.th, "ssh")
    # 0.8.2: material propio "agua" (desde la 0.8.0 salía con la textura de roca del camino y no se distinguía) y la
    # superficie 0,07 m bajo la pista
    visual(adelante + largo / 2, 0, -0.09, (largo, ancho, 0.04), "agua")
    if muerte:
        suelo_muerte(adelante, largo, ancho=ancho + 20, profundidad=profundidad)


def suelo_muerte(adelante, largo, ancho=30.0, profundidad=15.0):
    x, y, z = K.frame(adelante + largo / 2, 0, -profundidad)
    MUERTE.caja((x, y, z - 1), (largo, ancho, 1.0), K.th, "gris")
    MIN_Z[0] = min(MIN_Z[0], z - 1)
    TRAMOS_MUERTE.append((K.frame(adelante, 0, 0), K.frame(adelante + largo, 0, 0), seccion_actual()))


# ----------------------------------------------------------------------------------------------
# Objetos (XML del set data). Posiciones en el sistema del juego.
# ----------------------------------------------------------------------------------------------
def a_juego(p):
    return (p[0], p[2], -p[1])


def q_yaw(th_extra=0.0):
    phi = math.pi / 2 + K.th + th_extra
    return (math.cos(phi / 2), 0.0, math.sin(phi / 2), 0.0)   # w, x, y, z


def q_superficie(th_extra=0.0):
    """Giro horizontal + inclinación del suelo en el cursor (K.pend), para objetos apoyados en pendientes.
    q = q_Y(yaw) * q_X(alfa): el eje Z local (frente del objeto) pasa a tener componente vertical -sin(alfa).
    Con el frente hacia adelante alfa = -pendiente; con el objeto girado 180° (th_extra = pi), alfa = +pendiente."""
    phi = math.pi / 2 + K.th + th_extra
    alfa = -K.pend * math.cos(th_extra)
    c1, s1, c2, s2 = math.cos(phi / 2), math.sin(phi / 2), math.cos(alfa / 2), math.sin(alfa / 2)
    return (c1 * c2, c1 * s2, s1 * c2, -s1 * s2)


def xyz(tag, p):
    return f"<{tag}><x>{p[0]:.3f}</x><y>{p[1]:.3f}</y><z>{p[2]:.3f}</z></{tag}>"


def rot(q):
    return f"<Rotation><w>{q[0]:.6f}</w><x>{q[1]:.6f}</x><y>{q[2]:.6f}</y><z>{q[3]:.6f}</z></Rotation>"


def obj(tipo, campos, adelante=0.0, lado=0.0, arriba=0.0, q=None, pos=None):
    p = a_juego(pos if pos else K.frame(adelante, lado, arriba))
    q = q or q_yaw()
    sid = nuevo_id()
    OBJETOS.append(f"  <{tipo}>{campos}{xyz('Position', p)}{rot(q)}<SetObjectID>{sid}</SetObjectID></{tipo}>")
    return sid                       # SetObjectID asignado, para enlazar objetos entre sí (p. ej. volumen de cámara -> cámara)


CAMPOS_RING = ("<GroundOffset>0</GroundOffset><InitDisp>false</InitDisp><IsCastShadow>true</IsCastShadow>"
               "<IsLightSpeedDashTarget>false</IsLightSpeedDashTarget><IsReset>false</IsReset><Range>80</Range>"
               "<ResetTime>0</ResetTime><TreasureSearchHideType>0</TreasureSearchHideType>")


CAMPOS_RING_DASH = CAMPOS_RING.replace("<IsLightSpeedDashTarget>false", "<IsLightSpeedDashTarget>true")


def anillos(desde, hasta, cada=2.5, lado=0.0, arriba=0.8, tramo=None, dash=False):
    """Fila de anillos. Con tramo, 'desde'/'hasta' son distancias sobre el tramo (siguen curvas y pendientes).
    dash=True: anillos para el light speed dash (IsLightSpeedDashTarget), siempre a LIGHT_DASH_SEPARACION (0.7.10)."""
    campos = CAMPOS_RING_DASH if dash else CAMPOS_RING
    if dash:
        cada = AJUSTES["LIGHT_DASH_SEPARACION"]
    d = desde
    while d <= hasta + 1e-6:
        if tramo:
            with en(tramo, d):
                obj("Ring", campos, 0, lado, arriba)
        else:
            obj("Ring", campos, d, lado, arriba)
        d += cada


def puntos_light_dash(control, fantasmas=None):
    """Puntos de una fila de light dash (ver fila_light_dash) y su giro máximo en grados, sin crear objetos (0.8.1)."""
    """Fila curva de anillos de light dash (0.7.10), con las medidas de Planet Wisp (pla204): 'control' son puntos
    (adelante, lado, arriba) del cursor; se interpola una curva Catmull-Rom y se remuestrea a LIGHT_DASH_SEPARACION.
    Avisa si dos anillos seguidos giran más de LIGHT_DASH_GIRO_MAX (con giros mayores Sonic sale recto).
    fantasmas (0.7.17): (antes, después), puntos de control fuera de la fila que solo marcan la tangente de los extremos;
    sin ellos, los extremos se prolongan en línea recta."""
    ctl = [K.frame(*c) for c in control]
    # extremos prolongados en línea recta (0.7.17): duplicados, la curva se doblaba de golpe en el primer y el último anillo
    if fantasmas:
        ext = [K.frame(*fantasmas[0])] + ctl + [K.frame(*fantasmas[1])]
    else:
        ext = ([tuple(2 * a - b for a, b in zip(ctl[0], ctl[1]))] + ctl
               + [tuple(2 * a - b for a, b in zip(ctl[-1], ctl[-2]))])
    densos = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(40):
            t = k / 40
            densos.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                       + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(3)))
    densos.append(ctl[-1])
    sep = AJUSTES["LIGHT_DASH_SEPARACION"]
    puntos, acum = [densos[0]], 0.0                 # remuestreo exacto por longitud de arco (0.7.17)
    for a, b in zip(densos, densos[1:]):
        tramo = math.dist(a, b)
        while acum + tramo >= sep and tramo > 1e-9:
            f = (sep - acum) / tramo
            a = tuple(a[j] + (b[j] - a[j]) * f for j in range(3))
            puntos.append(a)
            tramo, acum = math.dist(a, b), 0.0
        acum += tramo
    giro_max = 0.0
    for a, b, c in zip(puntos, puntos[1:], puntos[2:]):
        u = [b[j] - a[j] for j in range(3)]
        v = [c[j] - b[j] for j in range(3)]
        cos = sum(x * y for x, y in zip(u, v)) / max(1e-9, math.hypot(*u) * math.hypot(*v))
        giro_max = max(giro_max, math.degrees(math.acos(max(-1.0, min(1.0, cos)))))
    return puntos, giro_max


def fila_light_dash(control, fantasmas=None):
    """Fila curva de anillos de light dash (0.7.10): ver puntos_light_dash."""
    puntos, giro_max = puntos_light_dash(control, fantasmas)
    if giro_max > AJUSTES["LIGHT_DASH_GIRO_MAX"]:
        print(f"TEU_AVISO light dash ({seccion_actual()}): giro de {giro_max:.1f}° entre anillos (máx. {AJUSTES['LIGHT_DASH_GIRO_MAX']:g})")
    for p in puntos:
        obj("Ring", CAMPOS_RING_DASH, pos=p)
    return puntos


def dash_panel(adelante, lado=0.0, velocidad=100):
    obj("DashPanel", "<GroundOffset>0</GroundOffset><IsCastShadow>true</IsCastShadow><IsChangeCameraWhenChangePath>false</IsChangeCameraWhenChangePath>"
        "<IsChangePath>false</IsChangePath><IsConstantStartVelocity>true</IsConstantStartVelocity><IsInvisible>false</IsInvisible>"
        f"<IsTo3D>false</IsTo3D><IsUseDelayCamera>true</IsUseDelayCamera><OutOfControl>0.5</OutOfControl><Range>100</Range>"
        f"<Speed>{velocidad}</Speed><SpeedMax>60</SpeedMax><SpeedMin>30</SpeedMin>", adelante, lado, 0.0, q=q_superficie())


def resorte_vertical(adelante, lado=0.0, arriba=0.0, velocidad=30, a_3d=False, mantener=5):
    obj("Spring", "<AimDirection>0</AimDirection><BaseRotation>0</BaseRotation><DebugShotTimeLength>2</DebugShotTimeLength>"
        f"<FirstSpeed>{velocidad}</FirstSpeed><GroundOffset>0</GroundOffset><IsBreak>false</IsBreak><IsCastShadow>true</IsCastShadow>"
        "<IsChangeCameraWhenPathChange>true</IsChangeCameraWhenPathChange><IsHomingAttackEnable>false</IsHomingAttackEnable>"
        "<IsLongBase>false</IsLongBase><IsPathChange>false</IsPathChange><IsSideSet>false</IsSideSet>"
        "<IsStartVelocityConstant>true</IsStartVelocityConstant><IsWallWalk>false</IsWallWalk><IsWithBase>false</IsWithBase>"
        f"<IsYawUpdate>false</IsYawUpdate><KeepVelocityDistance>{mantener}</KeepVelocityDistance><MotionType>0</MotionType>"
        "<OutOfControl>0.4</OutOfControl><Range>60</Range><m_IsConstantFrame>false</m_IsConstantFrame>"
        "<m_IsConstantPosition>true</m_IsConstantPosition><m_IsMonkeyHunting>false</m_IsMonkeyHunting>"
        f"<m_IsStopBoost>false</m_IsStopBoost><m_IsTo3D>{'true' if a_3d else 'false'}</m_IsTo3D>"
        "<m_MonkeyTarget><x>0</x><y>0</y><z>0</z></m_MonkeyTarget>",
        adelante, lado, arriba, q=(1.0, 0.0, 0.0, 0.0))


def rampa_salto(adelante, lado=0.0, boost=50, normal=35, angulo=0):
    """JumpBoard. angulo = AngleType del juego: 0 = rampa tendida, 1 = rampa empinada.
    Calibrado en el juego: hueco de 28 m -> 60/60 ángulo 0; hueco de 22 m (a una isla) -> 68/62 ángulo 1 llegaba justo
    al borde, 71,4/65,1 en la 0.7.17; 0.8.1: 65,1/65,1 (con boost se pasaba)."""
    obj("JumpBoard", f"<AngleType>{angulo}</AngleType><GroundOffset>0</GroundOffset>"
        f"<ImpulseSpeedOnBoost>{boost}</ImpulseSpeedOnBoost><ImpulseSpeedOnNormal>{normal}</ImpulseSpeedOnNormal>"
        "<IsCastShadow>false</IsCastShadow><IsTo3D>false</IsTo3D><LookBack>false</LookBack><OutOfControl>1.5</OutOfControl>"
        "<Range>60</Range><RigidBody>true</RigidBody>", adelante, lado, 0.0,
        q=q_superficie(math.pi))      # el frente del JumpBoard es el contrario al del DashPanel (probado en 0.4.0)


def aro_impulso_inclinado(adelante, lado=0.0, arriba=1.6, velocidad=30, bajada_grados=40.0, mantener=5):
    """DashRing que lanza hacia adelante y hacia ABAJO 'bajada_grados'. Su frente es -Z local (como aro_impulso):
    q = q_Y(yaw + 180°) · q_X(alfa); el frente -Z queda con componente vertical +sin(alfa), así que alfa = -bajada."""
    phi = math.pi / 2 + K.th + math.pi
    alfa = -math.radians(bajada_grados)
    c1, s1, c2, s2 = math.cos(phi / 2), math.sin(phi / 2), math.cos(alfa / 2), math.sin(alfa / 2)
    obj("DashRing", f"<FirstSpeed>{velocidad}</FirstSpeed><GroundOffset>0</GroundOffset><IsCastShadow>true</IsCastShadow>"
        "<IsChangeCameraWhenChangePath>false</IsChangeCameraWhenChangePath><IsChangePath>false</IsChangePath>"
        f"<IsHeadToVelocity>false</IsHeadToVelocity><IsTo3D>false</IsTo3D><KeepVelocityDistance>{mantener}</KeepVelocityDistance>"
        "<OutOfControl>0.5</OutOfControl><Range>60</Range>", adelante, lado, arriba, q=(c1 * c2, c1 * s2, s1 * c2, -s1 * s2))


def aro_impulso(adelante, lado=0.0, arriba=1.6, velocidad=25):
    """DashRing. Su frente es -Z local, como el JumpBoard (probado en 0.5.0: con el giro del DashPanel lanzaba hacia atrás)."""
    obj("DashRing", f"<FirstSpeed>{velocidad}</FirstSpeed><GroundOffset>0</GroundOffset><IsCastShadow>true</IsCastShadow>"
        "<IsChangeCameraWhenChangePath>false</IsChangeCameraWhenChangePath><IsChangePath>false</IsChangePath>"
        "<IsHeadToVelocity>false</IsHeadToVelocity><IsTo3D>false</IsTo3D><KeepVelocityDistance>5</KeepVelocityDistance>"
        "<OutOfControl>0.5</OutOfControl><Range>60</Range>", adelante, lado, arriba, q=q_yaw(math.pi))


# ----------------------------------------------------------------------------------------------
# Enemigos de las 9 zonas (plantillas copiadas de los actos originales: niveles/comun/plantillas_objetos.py)
# ----------------------------------------------------------------------------------------------
# zona -> (tipo de objeto, altura sobre el suelo, archivos de EnemyArchiveTree que necesita)
ENEMIGOS = {
    "ghz": ("EnemyMotora3D", 0.0, ["EnemyMotora"]),
    "cpz": ("EnemyLander3D", 0.0, ["EnemyLander"]),
    "ssz": ("EnemyEggRobo3D", 1.0, ["EnemyEggRobo"]),
    "sph": ("EnemySpinner", 2.5, ["EnemySpinner"]),
    "cte": ("EnemyGunHunter3D", 0.0, ["EnemyGunHunter"]),
    "ssh": ("EnemyPawnLance3D", 0.0, ["EnemyEPawnCommon", "EnemyEPawnSSH"]),
    "csc": ("EnemyTaker3D", 3.0, ["EnemyTaker"]),       # vuelan; a 0 m quedaba hundido (0.7.0), a 2 m algo bajo (0.7.1)
    "euc": ("EnemyEFighter3D", 0.0, ["EnemyEFighter"]),
    "pla": ("EnemyPawnPla3D", 0.0, ["EnemyEPawnCommon", "EnemyEPawnPLA"]),
}
# Si un enemigo cierra el juego, se quita su zona de aquí y se reconstruye: sus apariciones pasan a ser Egg Fighters
# (confirmados en el juego). nivel.json debe listar los archivos de los enemigos activos ("enemigos").
ENEMIGOS_ACTIVOS = set(ENEMIGOS)
CAMPOS_EFIGHTER = (
    "<ActionRange>100</ActionRange><AttackRange>4.5</AttackRange><BarrelID><SetObjectID>0</SetObjectID></BarrelID>"
    "<ChaserManagerID><SetObjectID>0</SetObjectID></ChaserManagerID><GroundOffset>0</GroundOffset><IsAimTarget>false</IsAimTarget>"
    "<IsArrivalEffect>true</IsArrivalEffect><IsCastShadow>true</IsCastShadow><IsDamageFromOnlyPlayer>true</IsDamageFromOnlyPlayer>"
    "<IsPlayFindMotion>true</IsPlayFindMotion><Range>200</Range><SearchType>1</SearchType>"
    "<Target><x>0</x><y>0</y><z>0</z></Target><WayPointA><x>0</x><y>0</y><z>0</z></WayPointA><WayPointB><x>0</x><y>0</y><z>0</z></WayPointB>"
    "<m_AttackMoveSpeedRatio>1</m_AttackMoveSpeedRatio><m_ChargeTime>0.5</m_ChargeTime><m_ChaserModeVelocity>5</m_ChaserModeVelocity>"
    "<m_FindMotionType>1</m_FindMotionType><m_IsAllRangeSearch>false</m_IsAllRangeSearch><m_IsAttack>true</m_IsAttack>"
    "<m_IsChaseAfter>false</m_IsChaseAfter><m_IsChaserMode>false</m_IsChaserMode><m_IsForceSmartTurn>false</m_IsForceSmartTurn>"
    "<m_IsPushBarrelMode>false</m_IsPushBarrelMode><m_IsPushBarrelOnce>false</m_IsPushBarrelOnce><m_IsPushDirRight>true</m_IsPushDirRight>"
    "<m_IsRestrictMove>false</m_IsRestrictMove><m_LostTime>10</m_LostTime><m_MoveSpeedRatio>1</m_MoveSpeedRatio>"
    "<m_PushBarrelSpanTime>2</m_PushBarrelSpanTime><m_SeekSpanTime>3</m_SeekSpanTime><m_TurnAccel>4</m_TurnAccel><m_WaitTime>0.3</m_WaitTime>")
PLANTILLAS.setdefault("EnemyEFighter3D", CAMPOS_EFIGHTER)
ZONAS_USADAS = set()


def enemigo(zona, adelante=0.0, lado=0.0, arriba=None, pos=None):
    """Enemigo de la zona indicada, mirando hacia Sonic. Los puntos de patrulla (WayPointA/B) de la plantilla se
    sustituyen por la posición del enemigo (en los originales eran su propia posición).
    arriba: altura sobre el cursor (por defecto, la de la tabla ENEMIGOS). pos: punto Blender exacto (ignora el resto)."""
    if zona not in ENEMIGOS_ACTIVOS:
        zona = "euc"
    tipo, alto, _ = ENEMIGOS[zona]
    if arriba is not None:
        alto = arriba
    ZONAS_USADAS.add(zona)
    pb = pos if pos else K.frame(adelante, lado, alto)
    PUNTOS_ENEMIGO.append((pb[0], pb[1], pb[2], seccion_actual(), tipo))
    p = a_juego(pb)
    campos = PLANTILLAS[tipo]
    for wp in ("WayPointA", "WayPointB"):
        m = re.search(f"<{wp}><x>([^<]*)</x><y>([^<]*)</y><z>([^<]*)</z></{wp}>", campos)
        if m and any(float(v) != 0.0 for v in m.groups()):
            campos = campos.replace(m.group(0), xyz(wp, p))
    return obj(tipo, campos, adelante, lado, alto, q=q_yaw(math.pi), pos=pos)


def egg_fighter(adelante, lado=0.0):
    """Egg Fighter de Rooftop Run (confirmado en el juego en la 0.6.1)."""
    return enemigo("euc", adelante, lado)


def archivos_enemigos():
    """Archivos de EnemyArchiveTree que necesitan los enemigos colocados (para comprobar nivel.json)."""
    return sorted({a for z in ZONAS_USADAS for a in ENEMIGOS[z][2]} | ARCHIVOS_ENEMIGOS_EXTRA)


# ----------------------------------------------------------------------------------------------
# Gimmicks y otros objetos
# ----------------------------------------------------------------------------------------------
def punto_control(adelante=0.0):
    """Checkpoint (PointMarker) atravesando la pista. Campos de ghz200; PointMarkerID correlativo."""
    PM_ID[0] += 1
    campos = re.sub(r"<PointMarkerID>\d+</PointMarkerID>", f"<PointMarkerID>{PM_ID[0]}</PointMarkerID>", PLANTILLAS["PointMarker"])
    return obj("PointMarker", campos, adelante, 0.0, 0.0, q=q_yaw())


def nube(adelante, lado=0.0, arriba=1.0, velocidad=24):
    """Nube de Sky Sanctuary (SszCloud): rebota hacia arriba. Requiere ssz_cmn + SonicSsz (confirmado en el laboratorio)."""
    return obj("SszCloud", "<AimDirection>0</AimDirection><Attenuation>0.5</Attenuation><CatchTime>0.2</CatchTime>"
               f"<FirstSpeed>{velocidad}</FirstSpeed><GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow><IsVisible>true</IsVisible>"
               "<IsYawUpdate>false</IsYawUpdate><KeepVelocityDistance>0</KeepVelocityDistance><LifeTime>0</LifeTime>"
               "<OutOfControl>0</OutOfControl><Range>100</Range><Size>2</Size>", adelante, lado, arriba, q=(1.0, 0.0, 0.0, 0.0))


def plataforma_giratoria(adelante, lado=0.0, arriba=4.0, velocidad=1.2):
    """Plataforma giratoria de Sky Sanctuary (SszRollingFloor). Requiere ssz_cmn (confirmado en el laboratorio)."""
    return obj("SszRollingFloor", "<AttachOffsetX>0</AttachOffsetX><AttachOffsetY>0</AttachOffsetY><AttachOffsetZ>0</AttachOffsetZ>"
               "<AttachTarget /><CameraID_0><SetObjectID>0</SetObjectID></CameraID_0><EnterEaseTime_0>0</EnterEaseTime_0>"
               "<FloorType>0</FloorType><GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow><IsMessageOn>false</IsMessageOn>"
               f"<LeaveEaseTime_0>0</LeaveEaseTime_0><Phase>0</Phase><PoleType>2</PoleType><Range>200</Range><Speed>{velocidad}</Speed>",
               adelante, lado, arriba, q=(1.0, 0.0, 0.0, 0.0))


def cambio_bgm(adelante, cue=0):
    """ChangeBGMCollision cruzando la pista (campos de cte200). Experimento 0.7.2: en el slot de jefe la música solo
    sonaba tras reiniciar; al cruzarlo con IsResetOnFront se intenta forzar el arranque del tema del escenario."""
    return obj("ChangeBGMCollision", "<Collision_Height>30</Collision_Height><Collision_Width>30</Collision_Width>"
               f"<CueIDOnBack>{cue}</CueIDOnBack><CueIDOnFront>{cue}</CueIDOnFront><GroundOffset>0</GroundOffset>"
               "<IsCastShadow>false</IsCastShadow><IsResetOnBack>false</IsResetOnBack><IsResetOnFront>true</IsResetOnFront>"
               "<LerpTimeBack>0.5</LerpTimeBack><LerpTimeFront>0.5</LerpTimeFront><Range>100</Range>",
               adelante, 0.0, 0.0, q=q_yaw())


def grind_dash(pos_blender, velocidad=60, giro=0.0):
    # OutOfControl 0.25 como en cpz200/csc200/pla200: con 2.5 (de ghz200) Sonic no podía saltar en el riel y seguía
    # sin control unos segundos al salir (prueba de la 0.7.1). giro: radianes respecto al rumbo del cursor.
    obj("GrindDashPanel", "<GroundOffset>0</GroundOffset><IsCastShadow>true</IsCastShadow><IsFront>true</IsFront>"
        f"<IsStartVelocityConstant>true</IsStartVelocityConstant><OutOfControl>0.25</OutOfControl><Range>100</Range><Speed>{velocidad}</Speed>",
        pos=pos_blender, q=q_yaw(giro))


def cambio_modo(tipo, adelante, salida=False, ancho=30, alto=40, extra="", arriba=0.0, cambiar_camara=True):
    """Trigger de cambio de modo. Cruzarlo en su dirección activa el modo; un trigger girado 180° (salida)
    se cruza 'por detrás' y devuelve al modo 3D normal."""
    p = K.frame(adelante, 0, arriba)
    if tipo == "ChangeMode_3Dto2D":
        CAMBIOS_2D.append((p[0], p[1], p[2], seccion_actual()))
    pj = a_juego(p)
    destino = (pj[0], pj[1] - 5.0, pj[2])
    q = q_yaw(math.pi if salida else 0.0)
    campos = (f"<Collision_Height>{alto}</Collision_Height><Collision_Width>{ancho:g}</Collision_Width><GroundOffset>0</GroundOffset>"
              f"<IsCastShadow>true</IsCastShadow><Range>100</Range>{xyz('TargetDirection', destino)}"
              f"<m_IsChangeCamera>{'true' if cambiar_camara else 'false'}</m_IsChangeCamera><m_IsEnableFromBack>true</m_IsEnableFromBack>"
              f"<m_IsEnableFromFront>true</m_IsEnableFromFront>{extra}")
    obj(tipo, campos, adelante, 0, arriba, q=q)


def a_2d(adelante, salida=False, arriba=0.0, ancho_camino=0.0):
    """ancho_camino (0.7.16): el activador cubre siempre todo el camino (30 m como mínimo)."""
    cambio_modo("ChangeMode_3Dto2D", adelante, salida, arriba=arriba, ancho=max(30.0, ancho_camino + 4.0),
                extra="<m_IsAutoChange2DPath>true</m_IsAutoChange2DPath><m_IsPadCorrect>true</m_IsPadCorrect><m_PathEaseTime>0.5</m_PathEaseTime>")


def a_quickstep(adelante, salida=False):
    cambio_modo("ChangeMode_3DtoForward", adelante, salida, ancho=40,
                extra="<Template>3</Template><m_CurveCorrectionForce>1</m_CurveCorrectionForce><m_DashPathSideMoveRate>0.6</m_DashPathSideMoveRate>"
                      "<m_IsEnableAirBoost>false</m_IsEnableAirBoost><m_IsGravityControl>false</m_IsGravityControl>"
                      "<m_IsLimitEdge>false</m_IsLimitEdge><m_IsReverseCameraEnable>false</m_IsReverseCameraEnable>"
                      "<m_PathCorrectionForce>1</m_PathCorrectionForce>")


def curva_recta(nombre, desde, hasta, rieles=None, arriba=0.0):
    """Spline recta a lo largo del rumbo actual. rieles=(±m) crea dos rieles (@SV)."""
    puntos = []
    for lado in (rieles if rieles else (0.0,)):
        puntos.append([K.frame(desde, lado, arriba), K.frame(hasta, lado, arriba)])
    CURVAS.append((nombre, puntos))


class Tramos:
    """Varios tramos seguidos vistos como uno: en(s) coloca el cursor en el metro s del conjunto (0.8.3, al partir la
    nave y el pasillo para abrir sus muros a la ruta de la pared)."""

    def __init__(self, *tramos):
        self.tramos = tramos
        self.largo = sum(t.largo for t in tramos)

    def en(self, s):
        for t in self.tramos:
            if s <= t.largo or t is self.tramos[-1]:
                return en(t, s)
            s -= t.largo


def anillos_en(conj, desde, hasta, cada):
    s = desde
    while s <= hasta:
        with conj.en(s):
            obj("Ring", CAMPOS_RING, 0, 0, 0.8)
        s += cada


def carretera_hacia(destino, rumbo_final, ancho=10.0, paso=4.0, tangente_fin=None, **kw):
    """Carretera desde el cursor hasta 'destino' (punto Blender) llegando con 'rumbo_final' (radianes), por una curva
    de Bézier en planta y desnivel repartido (0.8.4, para que un ramal vuelva a la ruta principal). kw = el resto de
    parámetros de carretera(). tangente_fin: metros de la tangente de llegada (por defecto 0,4 × la distancia; más
    corta = llega más de costado). Devuelve un Tramos."""
    p0, p3 = (K.x, K.y), (destino[0], destino[1])
    cuerda = math.hypot(p3[0] - p0[0], p3[1] - p0[1])
    c = 0.4 * cuerda
    p1 = (p0[0] + c * math.cos(K.th), p0[1] + c * math.sin(K.th))
    cf = c if tangente_fin is None else tangente_fin
    p2 = (p3[0] - cf * math.cos(rumbo_final), p3[1] - cf * math.sin(rumbo_final))

    def b(t):
        m = 1 - t
        return tuple(m ** 3 * p0[k] + 3 * m * m * t * p1[k] + 3 * m * t * t * p2[k] + t ** 3 * p3[k] for k in range(2))
    densos = [b(k / 400) for k in range(401)]
    largo = sum(math.dist(a, q) for a, q in zip(densos, densos[1:]))
    n = max(2, int(math.ceil(largo / paso)))
    # puntos a igual distancia por longitud de arco
    objetivo, acum, pts = [largo * k / n for k in range(n + 1)], 0.0, [densos[0]]
    i = 1
    for a, q in zip(densos, densos[1:]):
        d = math.dist(a, q)
        while i <= n and acum + d >= objetivo[i] - 1e-9:
            f = (objetivo[i] - acum) / d if d else 0.0
            pts.append((a[0] + (q[0] - a[0]) * f, a[1] + (q[1] - a[1]) * f))
            i += 1
        acum += d
    while len(pts) < n + 1:
        pts.append(p3)
    dz_total = destino[2] - K.z
    tramos = []
    for k in range(n):
        a, q = pts[k], pts[k + 1]
        rumbo = math.atan2(q[1] - a[1], q[0] - a[0]) if k < n - 1 else rumbo_final
        giro = math.degrees((rumbo - K.th + math.pi) % (2 * math.pi) - math.pi)
        # el giro de carretera() se reparte a mitad antes y mitad después del avance
        tramos.append(carretera(math.dist(a, q), ancho=ancho, dz=dz_total / n, giro_grados=giro, paso=paso, **kw))
    K.x, K.y, K.th = destino[0], destino[1], rumbo_final          # sin error acumulado
    return Tramos(*tramos)


def resorte_falso(adelante, lado=0.0, arriba=0.0, velocidad=30, mantener=6):
    """SpringFake (0.8.4): resorte disimulado de los originales (sph200, pla200) y de Unleashed Project, que lo pone
    casi siempre junto a la recompensa secreta. Campos de pla200. Con SECRETO_SPRINGFAKE = 0, un Spring normal."""
    if AJUSTES["SECRETO_SPRINGFAKE"] < 0.5:
        return resorte_vertical(adelante, lado, arriba, velocidad=velocidad, mantener=mantener)
    return obj("SpringFake", "<AimDirection>0</AimDirection><DebugShotTimeLength>2</DebugShotTimeLength>"
               f"<FirstSpeed>{velocidad:g}</FirstSpeed><GroundOffset>0</GroundOffset><IsBreak>false</IsBreak>"
               "<IsCastShadow>false</IsCastShadow><IsChangeCameraWhenPathChange>false</IsChangeCameraWhenPathChange>"
               "<IsHomingAttackEnable>false</IsHomingAttackEnable><IsPathChange>false</IsPathChange>"
               "<IsSideSet>false</IsSideSet><IsStartVelocityConstant>true</IsStartVelocityConstant>"
               "<IsWallWalk>false</IsWallWalk><IsYawUpdate>false</IsYawUpdate>"
               f"<KeepVelocityDistance>{mantener:g}</KeepVelocityDistance><MotionType>0</MotionType>"
               "<OutOfControl>1.05</OutOfControl><Range>100</Range><m_IsConstantFrame>false</m_IsConstantFrame>"
               "<m_IsConstantPosition>true</m_IsConstantPosition><m_IsMonkeyHunting>false</m_IsMonkeyHunting>"
               "<m_IsStopBoost>false</m_IsStopBoost><m_IsTo3D>false</m_IsTo3D>"
               "<m_MonkeyTarget><x>0</x><y>0</y><z>0</z></m_MonkeyTarget>",
               adelante, lado, arriba, q=(1.0, 0.0, 0.0, 0.0))


def puntos_tramo(tramo, s0, s1, lado=0.0, alto=0.0, paso=4.0):
    """Puntos absolutos (Blender) sobre un tramo, de s0 a s1, a 'lado' m del eje y 'alto' m sobre la carretera (número
    o función de s). Para rieles y anillos de los ramales (0.8.3)."""
    n = max(1, int(math.ceil(abs(s1 - s0) / paso)))
    pts = []
    for k in range(n + 1):
        s_k = s0 + (s1 - s0) * k / n
        x, y, z, th = tramo.estado(s_k)
        h = alto(s_k) if callable(alto) else alto
        pts.append((x - lado * math.sin(th), y + lado * math.cos(th), z + h))
    return pts


def registrar_ramal(nombre, puntos, tipo=None, segundos=None):
    """Anota en EJE_RAMAL un ramal hecho con puntos absolutos (rieles), para el informe y comprobar_ramales.
    segundos (0.10.0): tiempo estimado del ramal (por defecto, su largo a la velocidad de grind)."""
    if tipo:
        RAMAL_TIPO[nombre] = tipo
    largo = sum(math.dist(a, b) for a, b in zip(puntos, puntos[1:]))
    RAMAL_TIEMPO[nombre] = RAMAL_TIEMPO.get(nombre, 0.0) + (segundos if segundos is not None else largo / VEL["grind"])
    s_r = 0.0
    for i, p in enumerate(puntos):
        if i:
            s_r += math.dist(p, puntos[i - 1])
        EJE_RAMAL.append((p[0], p[1], p[2], s_r, nombre))


def suave(t):
    """Smoothstep entre 0 y 1."""
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def riel_grind(nombre, puntos):
    CURVAS.append((nombre, [puntos]))
    for a, b in zip(puntos, puntos[1:]):        # barra visible del riel (sin colisión)
        dx, dy, dz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        largo = math.hypot(dx, dy)
        if abs(dz) > largo:                     # tramo muy empinado (loop): cilindro en cualquier dirección
            SOLO_VISUAL.prisma((a[0], a[1], a[2] - 0.2), (b[0], b[1], b[2] - 0.2), 0.09, "costura", n=6, tapas=False)
            continue
        n = max(1, int(largo / 2))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            # barra fina con la cara superior 0,10 m bajo la spline (Sonic apoya los pies en la spline)
            c = (a[0] + dx * (t0 + t1) / 2, a[1] + dy * (t0 + t1) / 2, a[2] + dz * (t0 + t1) / 2 - 0.25)
            SOLO_VISUAL.caja(c, (largo / n + 0.05, 0.15, 0.15), math.atan2(dy, dx), "costura")


# ----------------------------------------------------------------------------------------------
# Patrones de recorrido reutilizables
# ----------------------------------------------------------------------------------------------
def embudo_2d(ancho_terreno, mat):
    """0.7.17: franja ancha + terreno estrecho + embudo 3D. Devuelve (franja, embudo_hecho). La franja (rieles @SV y
    activador) mide lo que la carretera anterior (0.7.16: con ±1 m, entrando por un borde la cámara pasaba a 2D y Sonic
    seguía en 3D). El terreno 2D vuelve a su ancho (6-8 m; ancho se veía raro, prueba de la 0.7.16) y, para que Sonic
    llegue centrado, un embudo 3D de 30 m con paredes sólidas de 4 m lleva del ancho de la carretera al del terreno,
    como en la sección 1 (probado). El cambio a 2D va entonces al final del embudo (cambio = -1)."""
    franja = ULTIMO_ANCHO[0]
    if franja > ancho_terreno + 0.5:
        carretera(30, ancho=franja, ancho_final=ancho_terreno, muros=4, muro_solido=True, mat=mat)
        return franja, True
    return max(franja, ancho_terreno), False


def tramo_2d(nombre, alturas, mats=("gris", "gris"), largo_plat=9.0, hueco=5.0, ancho=6.0, tubos=None,
             resortes=(), ancho_salida=14, mat_salida="gris", enemigos=None, cambio=-12.0, cambio_ghz=False):
    """Tramo de plataformas en 2D (patrón de la sección 1, probado en el juego). Se llama al final de una carretera
    recta de al menos 20 m: el cambio a 2D va 12 m antes del final; la vuelta a 3D, 8 m dentro de la carretera de
    salida (30 m), que esta función también crea. alturas: altura de cada plataforma respecto al suelo (subidas de
    1,5 m como máximo, o un resorte en 'resortes' = índices de plataforma). Devuelve el Tramo de salida.
    enemigos: zona (o None): un enemigo en el centro de cada plataforma y un Spinner volando sobre cada hueco, para
    poder encadenar homing attacks (pedido en la prueba de la 0.7.1; en 2D están bien así, prueba de la 0.7.11).
    cambio (0.7.12): posición del cambio a 2D respecto al cursor (por defecto 12 m antes del final de la carretera
    anterior). cambio_ghz: trigger con los campos del que hay al pie del último loop de ghz200 (32012), que pasa del
    modo dash a 2D a 2,8 m de la salida del dash.
    Margen (0.7.3): un homing que cruza el cambio de modo se cancela, así que la primera plataforma empieza con una
    pista de MARGEN_CAMBIO_2D - 12 m sin enemigos, la última mide MARGEN - 8 m y no lleva enemigo, y la carretera de
    salida mide 8 + MARGEN m (lo que pongan las secciones encima debe ir más allá; generar.py lo comprueba).
    ancho: de las plataformas (6 m). La franja de la ruta @SV y el activador miden lo que la carretera anterior, con
    un embudo 3D delante si es más ancha (embudo_2d, 0.7.17)."""
    margen = AJUSTES["MARGEN_CAMBIO_2D"]
    franja, con_embudo = embudo_2d(ancho, mats[0])
    if con_embudo:
        cambio = -1.0
    ritmo("2d")
    if cambio_ghz:
        cambio_modo("ChangeMode_3Dto2D", cambio, ancho=10, alto=15,
                    extra="<m_IsAutoChange2DPath>true</m_IsAutoChange2DPath><m_IsPadCorrect>true</m_IsPadCorrect>"
                          "<m_PathEaseTime>1</m_PathEaseTime>", cambiar_camara=False)
    else:
        a_2d(cambio, ancho_camino=franja)
    n = len(alturas)
    entrada = max(0.0, margen + cambio)                       # pista de entrada (parte de la primera plataforma)
    largo_final = max(largo_plat + 3.0, margen - 8.0)       # última plataforma (hasta el cambio de vuelta a 3D)
    huecos_salvavidas = {1, n - 3} if n >= 4 else set()      # el segundo y el penúltimo hueco
    largos = [largo_plat] * n
    largos[0] += entrada
    largos[-1] = largo_final + (entrada if n == 1 else 0.0)
    total = sum(largos) + (n - 1) * hueco
    curva_recta(f"{nombre}@SV", cambio - 5, total + 20, rieles=(-franja / 2, franja / 2))
    camara_2d(cambio, total + 8, min(alturas) - 25, max(alturas) + 30)
    if n > 1:                                               # suelo de muerte solo entre el primer y el último hueco
        suelo_muerte(largos[0], total - largos[0] - largos[-1], profundidad=15 + max(alturas))
    x = 0.0
    for i, h in enumerate(alturas):
        largo = largos[i]
        plataforma(x, 0, h, largo, ancho, alto=3, mat=mats[i % len(mats)])
        anillos(x + 2, x + largo - 2, cada=2.0, arriba=h + 0.8)
        if i in resortes:
            resorte_vertical(x + largo - 1.5, 0, h, velocidad=26)
        if tubos:
            tubo((x + largo - largo_plat / 2, 0, h - 16), (x + largo - largo_plat / 2, 0, h - 3.1), 1.8, tubos)
        if enemigos:
            if i < n - 1:                                   # en el centro de la parte normal de la plataforma
                enemigo(enemigos, x + largo - largo_plat / 2, 0, arriba=h + ENEMIGOS[enemigos][1])
                enemigo("sph", x + largo + hueco / 2, 0, arriba=max(h, alturas[i + 1]) + 4.0)
        if i in huecos_salvavidas and gimmicks_activos():
            # JumpPole de salvavidas (0.7.7): pegado a la cara de la plataforma siguiente, bajo su borde. Si Sonic cae
            # por el hueco lo coge, gira y sale hacia arriba. Un pilar prolonga la cara 3 m hacia abajo como pared.
            x_sig, h_sig = x + largo + hueco, alturas[i + 1]
            plataforma(x_sig, 0, h_sig - 3.0, 2.0, ancho, alto=3.0, mat=mats[(i + 1) % len(mats)])
            barra_acrobacia(x_sig - 1.0, 0, h_sig - 3.5)
        x += largo + hueco
    x -= hueco
    K.avanzar(x, alturas[-1])          # la carretera de salida va a la altura de la última plataforma
    extra = entrada + largo_final - (largo_plat + 3.0)      # pistas planas: se recorren corriendo
    sumar_tiempo((x - extra) / VEL["2d"] + extra / VEL["3d"], x)
    ritmo("3d")
    a_2d(8, salida=True, ancho_camino=franja)
    return carretera(8 + margen, ancho=ancho_salida, mat=mat_salida)


def plataformas_3d(n, largo=18.0, hueco=7.0, ancho=10.0, mats=("gris",), dz=(0.0,), muerte=25.0, enemigos=None):
    """Serie de plataformas flotantes en 3D separadas por huecos que se saltan sin ayuda (7 m a velocidad normal).
    dz: cambio de altura al pasar a cada plataforma (cíclico; ±1,5 m como máximo).
    enemigos: zona o None. Con zona (0.7.12): solo voladores, un Spinner sobre cada hueco y otro sobre la mitad de la
    última plataforma (1 por plataforma). Los de tierra salían despedidos con el homing y destruían al siguiente,
    lo que cortaba la cadena de homing (prueba de la 0.7.11)."""
    ritmo("plataformas")
    total = n * largo + (n - 1) * hueco
    suelo_muerte(-2, total + 4, ancho=40, profundidad=muerte)
    for i in range(n):
        if i:
            if enemigos:                     # Spinner volando sobre el hueco: enlaza el homing entre plataformas
                enemigo("sph", hueco / 2, 0, arriba=max(0.0, dz[i % len(dz)]) + 4.0)   # +4 desde la 0.7.13
            K.avanzar(hueco, dz[i % len(dz)])
            sumar_tiempo(hueco / VEL["plataformas"], hueco)
        t = carretera(largo, ancho=ancho, mat=mats[i % len(mats)], muros=0)
        anillos(4, largo - 4, cada=3, tramo=t)
        if enemigos and i == n - 1:          # Spinner sobre la mitad de la última plataforma
            with en(t, largo / 2):
                enemigo("sph", 0, 0, arriba=4.0)
    ritmo("3d")


def camara_pan(adelante, lado, arriba, distancia=6.0, fovy=45.0):
    """ObjCameraPan fija en un punto que mira a Sonic (CameraPositionMode 1, campos de ghz200). Devuelve su ID."""
    return obj("ObjCameraPan", f"<CameraPositionMode>1</CameraPositionMode><Distance>{distancia:g}</Distance><Ease_Time_Enter>0</Ease_Time_Enter>"
               f"<Ease_Time_Leave>0</Ease_Time_Leave><FaceType>0</FaceType><Fovy>{fovy:g}</Fovy><GroundOffset>0</GroundOffset>"
               "<IsCameraView>false</IsCameraView><IsCastShadow>false</IsCastShadow><IsCollision>false</IsCollision>"
               "<IsControllable>false</IsControllable><OffsetPitch>0</OffsetPitch><OffsetYaw>0</OffsetYaw><Radius>1</Radius>"
               "<Range>10100</Range><Target><SetObjectID>0</SetObjectID></Target><TargetOffset_Front>0</TargetOffset_Front>"
               "<TargetOffset_Right>0</TargetOffset_Right><TargetOffset_Up>0</TargetOffset_Up><TargetOffset_Vel>0</TargetOffset_Vel>"
               "<TargetPositionFix><x>0</x><y>0</y><z>0</z></TargetPositionFix><Target_Type>0</Target_Type>"
               "<VelOffsetXYZ>0</VelOffsetXYZ><ZRot>0</ZRot>", adelante, lado, arriba, q=(1.0, 0.0, 0.0, 0.0))


LOOP_RADIO_REF = 15.0   # radio con el que se probaron los valores LOOP_CAMARA_* (0.7.11-0.7.15)


def camara_loop(adelante, lado_entrada, lado_salida, arriba, radio=None, ancho=10.0):
    """Cámara de un loop como el PRIMER loop de ghz200 (0.7.11, a petición del usuario; la 0.7.10 copiaba el último):
    una ObjCameraPan (122609: CameraPositionMode 1, Distance 10, Fovy 45) en el eje, a ras de suelo y 37 m antes del
    centro de su ChangeVolumeCamera (122608: 50 m en el sentido de la marcha × 8 × 14, Priority 1, Ease 0,6), que está
    a la misma altura que la cámara. Aquí el volumen se centra en el loop ('adelante') y todo sale de ajustes.conf
    (LOOP_CAMARA_*), con los valores de ghz200 por defecto."""
    a = AJUSTES
    # en el eje de llegada, como en ghz200 (centrado entre entrada y salida, el volumen de 8 m dejaba fuera la entrada)
    eje = lado_entrada
    if radio is None:                    # riel de la sección 5: valores tal cual
        z = arriba + a["LOOP_CAMARA_ALTO"]
        id_pan = camara_pan(adelante - a["LOOP_CAMARA_ADELANTO"], eje, z, distancia=a["LOOP_CAMARA_DISTANCIA"],
                            fovy=a["LOOP_CAMARA_FOVY"])
        volumen_camara(id_pan, adelante, eje, z, a["LOOP_CAMARA_VOL_LARGO"], a["LOOP_CAMARA_VOL_ANCHO"],
                       a["LOOP_CAMARA_VOL_ALTO"], entrar=a["LOOP_CAMARA_EASE"], salir=a["LOOP_CAMARA_EASE"],
                       prioridad=int(a["LOOP_CAMARA_PRIORIDAD"]))
        return
    # 0.7.17: con radio 30 el volumen de 14 m de alto se acababa a mitad de la subida y la cámara volvía de golpe
    # detrás de Sonic. Cámara escalada (más lejos y más alta, se ve el loop entero) y volumen que cubre todo el loop
    # (de −(r+10) a r+5: no toca el volumen de la cámara 2D, que empieza ~41 m después) y los dos carriles.
    s = max(1.0, radio / LOOP_RADIO_REF)
    modo = int(round(a["LOOP_CAMARA_MODO"]))
    derecha = -1.0 if lado_salida >= lado_entrada else 1.0       # lado + = izquierda; la salida va a la izquierda
    if modo == 2:
        # 0.8.2 (petición del usuario): en el centro del loop (en profundidad y altura), desplazada a la derecha medio
        # ancho de pista por fuera del borde del carril de entrada; la ObjCameraPan gira mirando a Sonic.
        fuera = a["LOOP_CAMARA_CENTRO_FUERA"]
        if fuera < 0:
            fuera = ancho / 2
        id_pan = camara_pan(adelante, lado_entrada + derecha * (ancho / 2 + fuera), arriba + radio,
                            distancia=a["LOOP_CAMARA_DISTANCIA"], fovy=a["LOOP_CAMARA_FOVY"])
    elif modo == 1:
        # 0.8.1: desde delante, en la bajada se veía el dorso de la pista y Sonic quedaba tapado. Al costado (lado de la
        # entrada), a la altura del centro y a la distancia en que el loop entero cabe en el campo de visión.
        d = (radio + 8.0) / math.tan(math.radians(a["LOOP_CAMARA_FOVY"]) / 2)
        lado_cam = lado_entrada - d if lado_salida >= lado_entrada else lado_entrada + d
        id_pan = camara_pan(adelante, lado_cam, arriba + radio, distancia=a["LOOP_CAMARA_DISTANCIA"],
                            fovy=a["LOOP_CAMARA_FOVY"])
    else:
        z = arriba + a["LOOP_CAMARA_ALTO"] * s
        id_pan = camara_pan(adelante - a["LOOP_CAMARA_ADELANTO"] * s, eje, z, distancia=a["LOOP_CAMARA_DISTANCIA"],
                            fovy=a["LOOP_CAMARA_FOVY"])
    x0, x1 = adelante - radio - 10.0, adelante + radio + 5.0
    largo = max(a["LOOP_CAMARA_VOL_LARGO"], x1 - x0)
    ancho_v = max(a["LOOP_CAMARA_VOL_ANCHO"], abs(lado_salida - lado_entrada) + ancho + 8.0)
    alto_v = max(a["LOOP_CAMARA_VOL_ALTO"], 2 * radio + 8.0)
    volumen_camara(id_pan, (x0 + x1) / 2, (lado_entrada + lado_salida) / 2, arriba + alto_v / 2 - 4.0, largo, ancho_v,
                   alto_v, entrar=a["LOOP_CAMARA_EASE"], salir=a["LOOP_CAMARA_EASE"],
                   prioridad=int(a["LOOP_CAMARA_PRIORIDAD"]))


EXTRA_DASH = ("<Template>1</Template><m_CurveCorrectionForce>0</m_CurveCorrectionForce><m_IsLimitEdge>true</m_IsLimitEdge>"
              "<m_IsReverseCameraEnable>false</m_IsReverseCameraEnable><m_PathCorrectionForce>0.5</m_PathCorrectionForce>")


def loop(nombre, radio=10.0, ancho=10.0, desplazamiento=14.0, mat="gris"):
    """Loop de terreno (0.7.7, sin probar): una vuelta vertical completa desde el final de una carretera, con
    desplazamiento lateral para que la salida no choque con la entrada. Sonic va guiado por una spline @DP de dos rieles
    (modo dash: ChangeMode_3DtoDash a la entrada y, girado, a la salida; campos de ghz200). El cursor sale desplazado
    al costado con el mismo rumbo. Conviene llegar con paneles de dash."""
    n = 48

    def lateral(a):
        return desplazamiento * (1 - math.cos(a / 2)) / 2          # 0 → desplazamiento sin tirones

    def p(a, v=0.0, sobre=0.0):
        r = radio - sobre                                           # sobre > 0: hacia el centro (encima de la pista)
        return K.frame(r * math.sin(a), lateral(a) + v, radio - r * math.cos(a))

    # sólido de 1 m de grosor (0.7.9): en la 0.7.8 cada cara estaba duplicada en el mismo plano con la normal invertida
    # y con boost parecía que se atravesaba el suelo
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        am = (a0 + a1) / 2
        centro = p(am, 0, radio)                                    # centro del loop a esa altura del recorrido
        fuera = p(am, 0, -radio)
        pista = [p(a0, -ancho / 2), p(a1, -ancho / 2), p(a1, ancho / 2), p(a0, ancho / 2)]
        dorso = [p(a0, -ancho / 2, -1), p(a1, -ancho / 2, -1), p(a1, ancho / 2, -1), p(a0, ancho / 2, -1)]
        # 0.8.2: la pista con una sola textura de suelo y la u a lo largo (antes alternaba suelo/pared/grietas y giraba
        # 90° arriba y abajo); el dorso y los laterales, de pared
        u0, u1 = radio * a0 / 4, radio * a1 / 4
        uv_pista = [(u0, -ancho / 8), (u1, -ancho / 8), (u1, ancho / 8), (u0, ancho / 8)]
        SOLIDO.cara(pista, mat, uv_pista, hacia=centro, variante="liso")   # la pista (cara hacia el centro)
        SOLIDO.cara(dorso, mat, hacia=fuera, variante="pared")      # el dorso, 1 m más afuera
        for v in (-ancho / 2, ancho / 2):                           # laterales
            lado_pt = p(am, v * 3, 0)
            SOLIDO.cara([p(a0, v), p(a1, v), p(a1, v, -1), p(a0, v, -1)], mat, hacia=lado_pt, variante="pared")
    rieles = []
    for v in (-(ancho / 2 - 1), ancho / 2 - 1):
        pts = [K.frame(-8, v, 0)] + [p(2 * math.pi * k / n, v) for k in range(n + 1)] + [K.frame(8, desplazamiento + v, 0)]
        rieles.append(pts)
    CURVAS.append((f"{nombre}@DP", rieles))
    # pared invisible (0.7.16) en el plano medio del loop, entre el carril de entrada y el de salida: sin ella se
    # saltaba de uno a otro sin dar la vuelta. 0.7.17: tope 0,85 × radio (antes 0,4; con 12 m se saltaba por encima
    # subiendo despacio sin panel): el borde de la pista solo llega al plano medio en a ≈ 89° (z ≈ radio), y a
    # 0,85 × radio queda a 6,7 m de lado (la pared está a d/2 = 7). 0,3 m de grosor: no se puede quedar encima.
    alto_muro = min(AJUSTES["LOOP_MURO_ALTO"], 0.85 * radio)
    x0, x1 = -radio - 5.0, radio + 2.0
    xc, yc, zc = K.frame((x0 + x1) / 2, desplazamiento / 2, -2.0)
    INVISIBLE.caja((xc, yc, zc), (x1 - x0, 0.3, alto_muro + 2.0), K.th, "gris")
    camara_loop(0.0, 0.0, desplazamiento, 0.0, radio=radio, ancho=ancho)
    cambio_modo("ChangeMode_3DtoDash", -6, ancho=ancho + 6, alto=25, extra=EXTRA_DASH)
    # 0.8.1: loop automático, como los de City Escape (AutorunStartCollision/FinishCollision de cte200): sin boost Sonic
    # frenaba arriba. Velocidad forzada durante toda la vuelta, siguiendo la spline @DP.
    vel = AJUSTES["LOOP_AUTORUN_VELOCIDAD"]
    obj("AutorunStartCollision", f"<Collision_Height>25</Collision_Height><Collision_Width>{ancho + 6:g}</Collision_Width>"
        "<EaseTime>1</EaseTime><GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow>"
        f"<IsForceToGround>false</IsForceToGround><KeepTime>{2 * math.pi * radio / vel + 1.5:.2f}</KeepTime><Range>100</Range>"
        f"<Speed>{vel:g}</Speed><ToPathEaseTime>0.4</ToPathEaseTime><Type>0</Type>", -5.0, 0.0, 0.0, q=q_yaw())
    obj("AutorunFinishCollision", f"<Collision_Height>25</Collision_Height><Collision_Width>{ancho + 6:g}</Collision_Width>"
        "<GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow><Range>100</Range>",
        7.0, desplazamiento, 0.0, q=q_yaw())
    K.x -= desplazamiento * math.sin(K.th)
    K.y += desplazamiento * math.cos(K.th)
    registrar_eje(0.0)
    sumar_tiempo(2 * math.pi * radio / VEL["rapido"], 2 * math.pi * radio)
    cambio_modo("ChangeMode_3DtoDash", 6, salida=True, ancho=ancho + 6, alto=25, extra=EXTRA_DASH)


def quickstep(nombre, largo, dz=0.0, ancho=16, mat="gris", mat_muro=None):
    """Tramo de quickstep (3 carriles a 4 m) cuesta abajo/arriba. Entrada a -5 m y salida 20 m antes del final.
    Devuelve el Tramo. Los obstáculos van centrados en los carriles (lado -4, 0, 4)."""
    ritmo("rapido")
    a_quickstep(-5)
    t = carretera(largo, ancho=ancho, dz=dz, mat=mat, mat_muro=mat_muro)
    muestras = [float(s) for s in range(0, int(largo) + 1, 25)]
    if largo - muestras[-1] > 1.0:
        muestras.append(float(largo))
    CURVAS.append((f"{nombre}@QS", [[t.estado(s)[:3] for s in muestras]]))
    QUICKSTEPS.append(f"{nombre}@QS")
    with en(t, largo - 20):
        a_quickstep(0, salida=True)
    ritmo("3d")
    return t


def riel(nombre, largo, caida, plataforma_final=40, ancho=14, mat="gris", vuelta=None, desplazamiento=4.0):
    """Riel de grind sobre el vacío desde el final de una carretera: baja 'caida' m en 'largo' m.
    vuelta: radio de un loop vertical a mitad del riel (o None). Crea la carretera de llegada (sin paneles, para frenar)."""
    # 0.9.0: empieza 1 m pasado el final de la carretera (hasta la 0.8.2 empezaba 6 m antes, tumbado sobre ella:
    # comprobar_rieles lo daba como superpuesto con el suelo)
    p0 = K.frame(1.0, 0, 0.35)
    p1 = K.frame(largo * 0.45, 0, -caida * 0.4)
    p2 = K.frame(largo, 0, -caida)
    if vuelta:
        # loop vertical en p1 (0.7.7): círculo de radio 'vuelta' que avanza 0 m y se desplaza 'desplazamiento' m al
        # costado (para no cruzarse consigo mismo); el resto del riel sigue desplazado. Panel de grind justo antes.
        x1 = largo * 0.45
        pts_loop = []
        for k in range(1, 32):
            a = 2 * math.pi * k / 32
            suave = (1 - math.cos(a / 2)) / 2                   # 0 → 1 sin tirones
            pts_loop.append(K.frame(x1 + vuelta * math.sin(a), desplazamiento * suave, -caida * 0.4 + vuelta * (1 - math.cos(a))))
        p2 = K.frame(largo, desplazamiento, -caida)
        puntos = [p0, p1] + pts_loop + [K.frame(x1 + 0.5, desplazamiento, -caida * 0.4 - 0.1), p2]
        f = (x1 - 8 - 1) / (x1 - 1)                             # 8 m antes del loop, sobre el riel
        grind_dash(tuple(a + (b - a) * f for a, b in zip(p0, p1)))
        camara_loop(x1, 0.0, desplazamiento, -caida * 0.4)   # cámara del primer loop de ghz200 (0.7.11)
    else:
        puntos = [p0, p1, p2]
    riel_grind(f"{nombre}@GR", puntos)
    grind_dash(tuple(a + (b - a) * 0.1 for a, b in zip(p0, p1)))
    suelo_muerte(4, largo - 5, ancho=40, profundidad=caida + 17)
    K.avanzar(largo - 2, -caida - 0.35)
    sumar_tiempo(largo / VEL["grind"], largo)
    return carretera(plataforma_final, ancho=ancho, mat=mat)


# ----------------------------------------------------------------------------------------------
# Gimmicks nuevos de la 0.7.4 (campos copiados de los originales; sin probar todavía en el juego).
# Con GIMMICKS_NUEVOS = 0 en ajustes.conf no se colocan JumpPole, Pulley ni WallJumpBlock.
# ----------------------------------------------------------------------------------------------
# ----------------------------------------------------------------------------------------------
# 0.9.0: subida corriendo por la pared, como la torre del reloj de Rooftop Run (euc200, x -399 z -1369: modo Forward
# con control de gravedad, autorun a 50, quickstep de 3 carriles por la pared, E-Chasers y RainbowRing arriba)
# ----------------------------------------------------------------------------------------------
def q_mul(a, b):
    """Producto de cuaterniones (w, x, y, z)."""
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return (w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
            w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2)


Q_ARRIBA = (0.707107, -0.707107, 0.0, 0.0)   # caja tumbada que se cruza hacia ARRIBA (Z local -> +Y del juego)


def q_arriba():
    """Activadores que se cruzan subiendo (como el AutorunFinishSimpleCollision de la torre de euc200)."""
    return q_mul(q_yaw(), Q_ARRIBA)


def q_lanzar(arriba_grados):
    """Giro de un DashRing / RainbowRing (frente -Z local) que lanza hacia adelante y 'arriba_grados' hacia arriba
    (misma fórmula que aro_impulso_inclinado con bajada = -arriba)."""
    phi = math.pi / 2 + K.th + math.pi
    alfa = math.radians(arriba_grados)
    c1, s1, c2, s2 = math.cos(phi / 2), math.sin(phi / 2), math.cos(alfa / 2), math.sin(alfa / 2)
    return (c1 * c2, c1 * s2, s1 * c2, -s1 * s2)


def superficie_perfil(perfil, ancho, mat, grosor=1.0, tapa_final=True):
    """Superficie sólida de 'grosor' m que sigue un perfil [((u, w), (nu, nw)), ...] (u adelante, w arriba; n = normal
    hacia el lado de Sonic), de 'ancho' m centrada en el eje. Pista lisa con UV a lo largo, dorso, laterales y tapa
    en el último punto (0.8.3 subida_pared, generalizado en la 0.9.0)."""
    def P(u, w, v):
        return K.frame(u, v, w)
    largo_arco = [0.0]
    for (a, _), (b, _) in zip(perfil, perfil[1:]):
        largo_arco.append(largo_arco[-1] + math.dist(a, b))
    h = ancho / 2
    for i in range(len(perfil) - 1):
        (u0, w0), n0 = perfil[i]
        (u1, w1), n1 = perfil[i + 1]
        nm = ((n0[0] + n1[0]) / 2, (n0[1] + n1[1]) / 2)
        um, wm = (u0 + u1) / 2, (w0 + w1) / 2
        lado_sonic = P(um + nm[0] * 3, wm + nm[1] * 3, 0)
        detras = P(um - nm[0] * 3, wm - nm[1] * 3, 0)
        e0 = (u0 - n0[0] * grosor, w0 - n0[1] * grosor)
        e1 = (u1 - n1[0] * grosor, w1 - n1[1] * grosor)
        s0, s1 = largo_arco[i] / 4, largo_arco[i + 1] / 4
        SOLIDO.cara([P(u0, w0, -h), P(u1, w1, -h), P(u1, w1, h), P(u0, w0, h)], mat,
                    [(s0, -h / 4), (s1, -h / 4), (s1, h / 4), (s0, h / 4)], hacia=lado_sonic, variante="liso")
        SOLIDO.cara([P(*e0, -h), P(*e1, -h), P(*e1, h), P(*e0, h)], mat, hacia=detras, variante="pared")
        for v in (-h, h):
            SOLIDO.cara([P(u0, w0, v), P(u1, w1, v), P(*e1, v), P(*e0, v)], mat, hacia=P(um, wm, v * 3), variante="pared")
    if tapa_final:
        (u, w), n = perfil[-1]
        e = (u - n[0] * grosor, w - n[1] * grosor)
        fuera = P(u - n[1] * 3 - n[0] * grosor / 2, w + n[0] * 3 - n[1] * grosor / 2, 0)
        SOLIDO.cara([P(u, w, -h), P(*e, -h), P(*e, h), P(u, w, h)], mat, hacia=fuera, variante="liso")
    return largo_arco[-1]


FORWARD_TORRE = ("<Template>0</Template><m_CurveCorrectionForce>1</m_CurveCorrectionForce>"
                 "<m_DashPathSideMoveRate>0.6</m_DashPathSideMoveRate><m_IsEnableAirBoost>false</m_IsEnableAirBoost>"
                 "<m_IsGravityControl>true</m_IsGravityControl><m_IsLimitEdge>true</m_IsLimitEdge>"
                 "<m_IsReverseCameraEnable>false</m_IsReverseCameraEnable><m_PathCorrectionForce>1</m_PathCorrectionForce>")


def subida_torre(nombre, alto, ancho=10.0, mat="euc", radio=6.0, velocidad=None, echaser=True, cam_fondo=8.0,
                 prioridad_camara=3, grosor=1.0, salida=2.0):
    """Subida corriendo por una pared vertical de 'alto' m que empieza 'radio' m delante del cursor, tras un cuarto de
    tubo cóncavo (0.9.0, receta de la torre del reloj de euc200):
      - al pie: ChangeMode_3DtoForward con control de gravedad (campos de euc200) y AutorunStartSimpleCollision;
      - por la pared: quickstep nombre@QS de 3 carriles a 3 m (dos splines, como quick003@QS), anillos, una cámara
        ObjCameraParallel desde abajo (TORRE_CAMARA_*) y, si mide más de 60 m, E-Chasers (EnemyEChaserManager con un
        EventCollision que los suelta y otro que los para) y un AutorunStartCollision a 60 m/s cerca de arriba;
      - arriba: 3 RainbowRing que lanzan por encima del borde (TORRE_ARO_*), AutorunFinishSimpleCollision y la salida
        del modo Forward, ya pasado el borde.
    salida: metros desde la parte de atrás de la pared hasta la salida del modo Forward (arriba).
    No mueve el cursor: devuelve 'alto'. Arriba, la pared acaba en una tapa plana de 'grosor' m; lo que haya encima
    (plataforma, explanada) lo pone quien la llama, a partir de radio + grosor."""
    vel = velocidad or AJUSTES["TORRE_AUTORUN"]
    r = radio

    def P(u, w, v=0.0):
        return K.frame(u, v, w)
    perfil = []
    for k in range(11):                                   # cuarto de tubo cóncavo: centro (0, r)
        a = math.pi / 2 * k / 10
        perfil.append(((r * math.sin(a), r - r * math.cos(a)), (-math.sin(a), math.cos(a))))
    perfil.append(((r, alto), (-1.0, 0.0)))               # pared vertical
    superficie_perfil(perfil, ancho, mat, grosor)
    # quickstep por la pared: dos splines a los lados (euc200: 7,9 m; PathNum 3, Space 3)
    v_qs = min(4.0, ancho / 2 - 1.0)
    rieles = []
    for v in (-v_qs, v_qs):
        pts = [P(-14, 0, v), P(-7, 0, v)] + [P(u, w, v) for (u, w), _ in perfil[:-1]]
        w = r + 6.0
        while w < alto:
            pts.append(P(r, w, v))
            w += 6.0
        pts += [P(r, alto, v), P(r, alto + 3.0, v)]
        rieles.append(pts)
    CURVAS.append((f"{nombre}@QS", rieles))
    QUICKSTEPS.append((f"{nombre}@QS", 3, 3))
    # al pie: modo Forward con control de gravedad y autorun
    destino = a_juego(P(1.0, -0.4))                       # euc200: 7 m hacia la pared y 1,5 m más abajo
    obj("ChangeMode_3DtoForward", f"<Collision_Height>20</Collision_Height><Collision_Width>{ancho + 8:g}</Collision_Width>"
        "<GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow><Range>100</Range>"
        f"{xyz('TargetDirection', destino)}<m_IsChangeCamera>false</m_IsChangeCamera><m_IsEnableFromBack>true</m_IsEnableFromBack>"
        f"<m_IsEnableFromFront>true</m_IsEnableFromFront>{FORWARD_TORRE}", -6.0, 0.0, 1.0, q=q_yaw())
    obj("AutorunStartSimpleCollision", f"<Collision_Height>27</Collision_Height><Collision_Width>{ancho + 6:g}</Collision_Width>"
        "<GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow><Range>100</Range>"
        f"<Speed>{vel:g}</Speed><Type>0</Type>", -3.0, 0.0, 1.0, q=q_yaw())
    # anillos por la pared, 1,2 m por delante, cambiando de carril cada 3
    k = 0
    w = r + 4.0
    while w < alto - 3.0:
        obj("Ring", CAMPOS_RING, pos=P(r - 1.2, w, (0.0, 3.0, 0.0, -3.0)[(k // 3) % 4]))
        w += 8.0
        k += 1
    # cámara desde abajo (euc200: ObjCameraParallel Pitch -60, Distance 4, volumen de 450 m)
    yaw = (math.degrees(K.th) - 90 + 180) % 360 - 180
    id_cam = obj("ObjCameraParallel", f"<Distance>{AJUSTES['TORRE_CAMARA_DISTANCIA']:g}</Distance><Ease_Time_Enter>0</Ease_Time_Enter>"
                 "<Ease_Time_Leave>0</Ease_Time_Leave><Fovy>60</Fovy><GroundOffset>0</GroundOffset><IsCameraView>false</IsCameraView>"
                 "<IsCastShadow>false</IsCastShadow><IsCollision>false</IsCollision><IsControllable>false</IsControllable>"
                 f"<OffsetPitch>0</OffsetPitch><OffsetYaw>0</OffsetYaw><Pitch>{AJUSTES['TORRE_CAMARA_PITCH']:g}</Pitch><Range>100000</Range>"
                 "<Target><SetObjectID>0</SetObjectID></Target><TargetOffset_Front>0</TargetOffset_Front><TargetOffset_Right>0</TargetOffset_Right>"
                 "<TargetOffset_Up>0</TargetOffset_Up><TargetOffset_Vel>0</TargetOffset_Vel>"
                 "<TargetPositionFix><x>0</x><y>0</y><z>0</z></TargetPositionFix><Target_Type>0</Target_Type>"
                 f"<VelOffsetXYZ>0</VelOffsetXYZ><Yaw>{yaw:.1f}</Yaw><ZRot>0</ZRot>",
                 pos=P(r - 4.0, alto / 2), q=(1.0, 0.0, 0.0, 0.0))
    z0, z1 = r * 0.5, alto + 3.0
    volumen_camara(id_cam, r + 1.0 - cam_fondo / 2, 0.0, (z0 + z1) / 2, cam_fondo + 1.0, ancho + 8, z1 - z0,
                   entrar=0.8, salir=1.0, prioridad=prioridad_camara)
    # E-Chasers (solo en paredes altas, como en euc200)
    if echaser and alto >= 60 and AJUSTES["TORRE_ECHASER"] >= 0.5:
        ARCHIVOS_ENEMIGOS_EXTRA.add("EnemyEChaser")
        id_m = obj("EnemyEChaserManager", "<AirShipID><SetObjectID>0</SetObjectID></AirShipID><GroundOffset>0</GroundOffset>"
                   "<IsCastShadow>false</IsCastShadow><Range>500</Range><m_AttackSpanTime>0.1</m_AttackSpanTime>"
                   "<m_ChaserParam.m_UpVectorByPath>true</m_ChaserParam.m_UpVectorByPath>"
                   "<m_ChaserParam.m_WavingVelocity>180</m_ChaserParam.m_WavingVelocity><m_FlyHeight>4</m_FlyHeight>"
                   "<m_NumChasers>3</m_NumChasers><m_NumSubChasers>0</m_NumSubChasers>",
                   pos=P(-2.0, 0.5), q=q_mul(q_yaw(), (0.0, 0.0, -0.707107, 0.707107)))   # euc200: al pie
        for w_ev, evento in ((r + 14.0, 4), (alto - 12.0, 3)):           # 4: salen; 3: se van (euc200)
            obj("EventCollision", f"<Collision_Height>26</Collision_Height><Collision_Length>10</Collision_Length>"
                f"<Collision_Width>{ancho + 6:g}</Collision_Width><DefaultStatus>0</DefaultStatus><Durability>0</Durability>"
                f"<Event0>{evento}</Event0><Event1>0</Event1><Event2>0</Event2><Event3>0</Event3><GroundOffset>0</GroundOffset>"
                "<IsCastShadow>false</IsCastShadow><Range>10100</Range><Shape_Type>0</Shape_Type>"
                f"<TargetList0><SetObjectID>{id_m}</SetObjectID></TargetList0><TargetList1 /><TargetList2 /><TargetList3 />"
                "<Timer0>0</Timer0><Timer1>0</Timer1><Timer2>0</Timer2><Timer3>0</Timer3>"
                "<Trigger><SetObjectID>0</SetObjectID></Trigger><TriggerType>0</TriggerType>",
                pos=P(r - 1.5, w_ev), q=q_yaw())
    if alto >= 60:                                        # euc200: AutorunStartCollision 60 m/s, 45 m antes de arriba
        obj("AutorunStartCollision", f"<Collision_Height>{ancho + 6:g}</Collision_Height><Collision_Width>{ancho + 6:g}</Collision_Width>"
            "<EaseTime>2</EaseTime><GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow>"
            "<IsForceToGround>false</IsForceToGround><KeepTime>5</KeepTime><Range>100</Range>"
            f"<Speed>{max(vel, 60.0):g}</Speed><ToPathEaseTime>0.5</ToPathEaseTime><Type>0</Type>",
            pos=P(r - 1.5, alto - 40.0), q=q_arriba())
    # arriba: aros que lanzan por encima del borde, fin del autorun y salida del modo Forward
    arriba_g = 90.0 - AJUSTES["TORRE_ARO_INCLINACION"]
    for v in (-2.7, 0.0, 2.7):
        obj("RainbowRing", f"<FirstSpeed>{AJUSTES['TORRE_ARO_VELOCIDAD']:g}</FirstSpeed><GroundOffset>0</GroundOffset>"
            "<IsCastShadow>false</IsCastShadow><IsChangeCameraWhenChangePath>false</IsChangeCameraWhenChangePath>"
            "<IsChangePath>false</IsChangePath><IsHeadToVelocity>false</IsHeadToVelocity><IsTo3D>false</IsTo3D>"
            "<KeepVelocityDistance>3</KeepVelocityDistance><OutOfControl>1</OutOfControl><Range>100</Range>",
            pos=P(r - 1.5, alto - 1.5, v), q=q_lanzar(arriba_g))
    obj("AutorunFinishSimpleCollision", f"<Collision_Height>{ancho + 4:g}</Collision_Height><Collision_Width>{ancho + 4:g}</Collision_Width>"
        "<GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow><Range>100</Range>",
        pos=P(r - 1.5, alto + 0.5), q=q_arriba())
    cambio_modo("ChangeMode_3DtoForward", r + grosor + salida, salida=True, ancho=ancho + 10, alto=30, arriba=alto,
                extra=FORWARD_TORRE)
    # eje del recorrido por la pared (para los informes) y tiempo
    guardado = (K.x, K.y, K.z)
    bx, by, bz = P(r, 0)
    w = r
    while w <= alto:
        K.x, K.y, K.z = bx, by, bz + w
        registrar_eje(6.0)
        w += 6.0
    K.x, K.y, K.z = guardado
    sumar_tiempo(alto / vel + 1.0, alto)
    return alto


def super_anillo(adelante, lado=0.0, arriba=1.0, pos=None):
    """SuperRing (10 anillos; campos de ghz200): recompensa al final de las rutas alternativas (0.9.0)."""
    return obj("SuperRing", "<GroundOffset>0</GroundOffset><IsCastShadow>true</IsCastShadow><Range>100</Range>",
               adelante, lado, arriba, q=(1.0, 0.0, 0.0, 0.0), pos=pos)


def globo(adelante, lado=0.0, arriba=0.0, pos=None):
    """Balloon de Rooftop Run (0.10.0; campos de los globos 3D de euc200, modelo de euc_cmn): se rompe con un homing
    y hace rebotar a Sonic GLOBO_REBOTE m hacia arriba (UpSpeed) y hacia adelante (SpeedMin/SpeedMax)."""
    v = AJUSTES["GLOBO_VELOCIDAD"]
    return obj("Balloon", f"<BalloonColor>{len(OBJETOS) % 3}</BalloonColor><Dimension>1</Dimension>"
               "<GroundOffset>0</GroundOffset><IsCastShadow>true</IsCastShadow>"
               "<IsDefaultPositionRecover>false</IsDefaultPositionRecover><IsGroup>true</IsGroup><Range>100</Range>"
               f"<ReviveTime>5</ReviveTime><SpeedMax>{v:g}</SpeedMax><SpeedMin>{v:g}</SpeedMin>"
               f"<UpSpeed>{AJUSTES['GLOBO_SUBIDA']:g}</UpSpeed>",
               adelante, lado, arriba, q=(1.0, 0.0, 0.0, 0.0), pos=pos)


def resorte_inclinado(adelante, lado=0.0, arriba=0.0, velocidad=30, inclinacion=30.0, falso=True, mantener=4):
    """Spring o SpringFake (0.10.0) inclinado 'inclinacion' grados desde la vertical hacia la izquierda del cursor
    (negativo = hacia la derecha). Gira el eje +Y del juego alrededor del rumbo del cursor: con un ángulo a positivo
    +Y va hacia (sin th, 0, cos th) del juego, que es la derecha del cursor; por eso se usa -inclinacion."""
    a = -math.radians(inclinacion)
    c, s_ = math.cos(K.th), math.sin(K.th)
    eje = (c, 0.0, -s_)                          # rumbo del cursor en coordenadas del juego
    q = (math.cos(a / 2), eje[0] * math.sin(a / 2), eje[1] * math.sin(a / 2), eje[2] * math.sin(a / 2))
    tipo = "SpringFake" if falso and AJUSTES["SECRETO_SPRINGFAKE"] >= 0.5 else "Spring"
    return obj(tipo, "<AimDirection>0</AimDirection><DebugShotTimeLength>2</DebugShotTimeLength>"
               f"<FirstSpeed>{velocidad:g}</FirstSpeed><GroundOffset>0</GroundOffset><IsBreak>false</IsBreak>"
               "<IsCastShadow>false</IsCastShadow><IsChangeCameraWhenPathChange>false</IsChangeCameraWhenPathChange>"
               "<IsHomingAttackEnable>false</IsHomingAttackEnable><IsPathChange>false</IsPathChange>"
               "<IsSideSet>false</IsSideSet><IsStartVelocityConstant>true</IsStartVelocityConstant>"
               "<IsWallWalk>false</IsWallWalk><IsYawUpdate>false</IsYawUpdate>"
               f"<KeepVelocityDistance>{mantener:g}</KeepVelocityDistance><MotionType>0</MotionType>"
               "<OutOfControl>1.05</OutOfControl><Range>100</Range><m_IsConstantFrame>false</m_IsConstantFrame>"
               "<m_IsConstantPosition>true</m_IsConstantPosition><m_IsMonkeyHunting>false</m_IsMonkeyHunting>"
               "<m_IsStopBoost>false</m_IsStopBoost><m_IsTo3D>false</m_IsTo3D>"
               "<m_MonkeyTarget><x>0</x><y>0</y><z>0</z></m_MonkeyTarget>",
               adelante, lado, arriba, q=q)


def rampa_trucos(adelante, lado=0.0):
    """AdlibTrickJump (0.10.0; campos de bpc/euc200 y Unleashed Project). En Generations los trucos NO cambian el
    destino: lo cambia el boost (ImpulseSpeedOnBoost frente a ImpulseSpeedOnNormal; UP los separa, p. ej. 71/31, para
    que con boost se llegue más lejos). Orientación como el JumpBoard (TRUCOS_GIRO)."""
    obj("AdlibTrickJump", "<GroundOffset>0</GroundOffset>"
        f"<ImpulseSpeedOnBoost>{AJUSTES['TRUCOS_BOOST']:g}</ImpulseSpeedOnBoost>"
        f"<ImpulseSpeedOnNormal>{AJUSTES['TRUCOS_NORMAL']:g}</ImpulseSpeedOnNormal>"
        "<IsCastShadow>true</IsCastShadow><IsTo3D>false</IsTo3D><OutOfControl>1</OutOfControl><Range>200</Range>"
        "<SizeType>1</SizeType>", adelante, lado, 0.0, q=q_superficie(math.radians(AJUSTES["TRUCOS_GIRO"])))


def canon(adelante, lado=0.0, arriba=0.0):
    """SelectCanon (0.10.0; campos de euc200): cañón con pulsación. Si se acierta dispara con CANON_FUERZA hacia
    SuccessDir; si se falla, con CANON_FUERZA_FALLO (más corto). Es el único objeto con éxito y fallo (la rampa de
    trucos no tiene campos así). Modelo cmn_obj_scannon (común)."""
    return obj("SelectCanon", "<GroundOffset>0</GroundOffset><InputTmie>1.5</InputTmie><IsCastShadow>false</IsCastShadow>"
               "<OutOfControl>0.25</OutOfControl><OutOfControl_Fail>0.2</OutOfControl_Fail><Range>60</Range>"
               f"<ShotForce>{AJUSTES['CANON_FUERZA']:g}</ShotForce>"
               f"<ShotForce_Fail>{AJUSTES['CANON_FUERZA_FALLO']:g}</ShotForce_Fail>"
               "<SuccessDir>1</SuccessDir>", adelante, lado, arriba, q=q_yaw(math.radians(AJUSTES["CANON_GIRO"])))


def polea_sube(adelante, lado=0.0, arriba=0.0, largo=8.0):
    """UpReel (0.10.0; campos de euc200): polea que sube a Sonic 'largo' m y lo suelta con ImpulseVelocity hacia
    arriba. En ghz200 la posición queda al nivel del suelo de salida."""
    return obj("UpReel", "<GroundOffset>0</GroundOffset><ImpulseVelocity>17</ImpulseVelocity><IsCastShadow>false</IsCastShadow>"
               f"<IsWaitUp>false</IsWaitUp><Length>{largo:g}</Length><OutOfControl>0.3</OutOfControl><Range>100</Range>"
               "<UpSpeedMax>50</UpSpeedMax>", adelante, lado, arriba, q=q_yaw())


def suelo_derrumbe(adelante, lado=0.0, arriba=0.0, giro=0.0):
    """CscBreakRoad (0.10.0; csc200, modelo csc_obj_breakroad de csc_cmn): trozo de calle que se derrumba al pisarlo."""
    return obj("CscBreakRoad", "<GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow><ModelType>0</ModelType>"
               "<Range>500</Range>", adelante, lado, arriba, q=q_yaw(giro))


def tropiezo(adelante, lado=0.0, largo=9.0, ancho=2.0):
    """StumbleCollision (0.10.0; campos de euc200): zona que hace tropezar a Sonic (lo lanza un poco y le quita el
    control 0,4 s). Se esquiva con quickstep."""
    return obj("StumbleCollision", f"<Collision_Height>1</Collision_Height><Collision_Length>{largo:g}</Collision_Length>"
               f"<Collision_Width>{ancho:g}</Collision_Width><DefaultStatus>0</DefaultStatus><GroundOffset>0</GroundOffset>"
               "<IsCastShadow>true</IsCastShadow><LaunchVelocity>10</LaunchVelocity><NoControlTime>0.4</NoControlTime>"
               "<Range>100</Range><Shape_Type>0</Shape_Type>", adelante, lado, 0.5, q=q_yaw())


def salto_triangulo(adelante, lado, arriba, largo, ancho, alto):
    """TriangleJumpCollision (0.10.0; solo en Unleashed Project, campos de su ssz200): volumen donde se permite el
    salto entre paredes. Va junto con WallJumpBlock (probado en el juego), por si Generations no lo usa."""
    return obj("TriangleJumpCollision", f"<Collision_Height>{alto:g}</Collision_Height><Collision_Length>{largo:g}</Collision_Length>"
               f"<Collision_Width>{ancho:g}</Collision_Width><DefaultStatus>0</DefaultStatus><GroundOffset>0</GroundOffset>"
               "<IsTriangleJump>true</IsTriangleJump><Shape_Type>0</Shape_Type>", adelante, lado, arriba, q=q_yaw())


ANILLOS_ROJOS_PUESTOS = [0]


def anillo_rojo(adelante=0.0, lado=0.0, arriba=1.0, pos=None):
    """RedMedal (anillo rojo; campos de los originales, MedalID 0-4, 0.10.0). El slot bpc es un nivel de jefe y no
    los tiene: con ANILLOS_ROJOS = 0 no se ponen."""
    if AJUSTES["ANILLOS_ROJOS"] < 0.5 or ANILLOS_ROJOS_PUESTOS[0] >= 5:
        return None
    mid = ANILLOS_ROJOS_PUESTOS[0]
    ANILLOS_ROJOS_PUESTOS[0] += 1
    return obj("RedMedal", f"<GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow><MedalID>{mid}</MedalID>"
               "<Range>100</Range>", adelante, lado, arriba, q=(1.0, 0.0, 0.0, 0.0), pos=pos)


# ----------------------------------------------------------------------------------------------
# 0.9.0: fondo no interactivo. Siluetas sin colisión en tres franjas de distancia (cerca 40-80 m, media 120-250 m,
# lejos 300-600 m) a los dos lados del eje de cada sección y de algunos ramales, con presets en fondos.json.
# Ninguna pieza queda a menos de FONDO_HOLGURA m en horizontal de un punto del eje (principal o ramal) a una altura
# que la pieza ocupe: no tapan el recorrido ni la cámara 2D (que va a CAMARA_2D_DISTANCIA m).
# ----------------------------------------------------------------------------------------------
FRANJAS = {"cerca": (40.0, 80.0), "media": (120.0, 250.0), "lejos": (300.0, 600.0)}
FONDO_PIEZAS = []      # (x, y, z_base, z_tope, radio, sección o ramal)


def _pieza_fondo(tipo, mat, c, ancho, alto, rumbo, rng):
    """Una silueta de FONDO con la base en c (x, y, z)."""
    x, y, z = c
    if tipo in ("edificio", "roca"):
        FONDO.caja((x, y, z), (ancho, ancho * rng.uniform(0.6, 1.0), alto), rumbo + (rng.uniform(-0.4, 0.4) if tipo == "roca" else 0), mat)
        if tipo == "edificio" and rng.random() < 0.5:     # remate más estrecho arriba
            FONDO.caja((x, y, z + alto), (ancho * 0.5, ancho * 0.4, alto * 0.15), rumbo, mat)
    elif tipo == "colina":
        FONDO.caja((x, y, z), (ancho, ancho * 0.8, alto * 0.6), rumbo, mat)
        FONDO.caja((x, y, z + alto * 0.6), (ancho * 0.6, ancho * 0.5, alto * 0.4), rumbo + 0.3, mat)
    elif tipo in ("columna", "chimenea"):
        FONDO.prisma((x, y, z), (x, y, z + alto), ancho / 2, mat, n=8)
        if tipo == "chimenea":
            FONDO.prisma((x, y, z + alto), (x, y, z + alto * 1.06), ancho * 0.62, mat, n=8)
    elif tipo == "palmera":
        FONDO.prisma((x, y, z), (x, y, z + alto), max(0.6, ancho * 0.06), mat, n=6)
        FONDO.caja((x, y, z + alto), (ancho, ancho * 0.3, 1.0), rumbo, "ghz")
        FONDO.caja((x, y, z + alto), (ancho * 0.3, ancho, 1.0), rumbo, "ghz")
    elif tipo == "engranaje":
        normal = (math.cos(rumbo), math.sin(rumbo), 0.0)
        FONDO.disco((x, y, z + alto), ancho / 2, normal, mat, n=12, grosor=max(1.0, ancho * 0.08))
    elif tipo == "cupula":
        FONDO.prisma((x, y, z), (x, y, z + alto * 0.7), ancho / 2, mat, n=10)
        FONDO.prisma((x, y, z + alto * 0.7), (x, y, z + alto), ancho * 0.32, mat, n=10)
    elif tipo == "isla":                                  # islote bajo con un faro o una palmera
        FONDO.caja((x, y, z), (ancho, ancho * 0.7, alto), rumbo, mat)
        if rng.random() < 0.35:
            FONDO.prisma((x, y, z + alto), (x, y, z + alto + ancho * 0.9), ancho * 0.08, "blanco", n=8)
    elif tipo == "fragmento":                             # trozo flotante (la base es su altura)
        FONDO.caja((x, y, z), (ancho, ancho * rng.uniform(0.4, 0.9), alto), rumbo + rng.uniform(0, math.pi), mat)
    else:
        raise ValueError(f"tipo de pieza de fondo desconocido: {tipo}")


def construir_fondo(ruta_json):
    """Coloca el fondo de cada sección (y de los ramales con preset) a partir de EJE / EJE_RAMAL ya construidos."""
    import random
    if AJUSTES["FONDO"] < 0.5 or not os.path.exists(ruta_json):
        print("TEU_FONDO desactivado")
        return 0
    with open(ruta_json, encoding="utf-8") as f:
        presets = json.load(f)
    holgura = presets.get("holgura", 25.0)
    densidad = max(0.1, AJUSTES["FONDO_DENSIDAD"])
    todos = []                         # ejes densificados: un avance largo (p. ej. un tramo 2D) es un solo segmento
    for eje, clave in ((EJE, 4), (EJE_RAMAL, 4)):
        for a_, b_ in zip(eje, eje[1:]):
            if a_[clave] != b_[clave]:
                continue
            n = max(1, int(math.dist(a_[:3], b_[:3]) // 8.0))
            for k in range(n):
                t = k / n
                todos.append(tuple(a_[i] + (b_[i] - a_[i]) * t for i in range(3)))
        todos += [(e[0], e[1], e[2]) for e in eje]
    celda = 60.0
    rejilla = {}
    for q in todos:
        rejilla.setdefault((int(q[0] // celda), int(q[1] // celda)), []).append(q)

    def libre(x, y, zb, zt, radio, h, h_v):
        alcance = radio + h
        cx, cy = int(x // celda), int(y // celda)
        n = int(alcance // celda) + 1
        for dx in range(-n, n + 1):
            for dy in range(-n, n + 1):
                for q in rejilla.get((cx + dx, cy + dy), ()):
                    if zb - h_v <= q[2] <= zt + h_v and math.hypot(q[0] - x, q[1] - y) < alcance:
                        return False
        return True

    def recorrer(puntos, preset, clave, semilla):
        colocadas = 0
        rng = random.Random(semilla)
        h = preset.get("holgura", holgura)
        h_v = preset.get("holgura_v", 15.0)
        largos = [0.0]
        for a, b in zip(puntos, puntos[1:]):
            largos.append(largos[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
        for franja, piezas in preset.items():
            if franja not in FRANJAS and franja not in ("pegado",):
                continue
            d0, d1 = FRANJAS.get(franja, tuple(preset.get("pegado_distancia", (12.0, 30.0))))
            for pieza in piezas:
                cada = pieza["cada"] / densidad
                s_k = rng.uniform(0, cada)
                while s_k < largos[-1]:
                    i = max(1, next((j for j, l in enumerate(largos) if l >= s_k), len(largos) - 1))
                    a, b = puntos[i - 1], puntos[i]
                    t = (s_k - largos[i - 1]) / max(1e-6, largos[i] - largos[i - 1])
                    px, py, pz = (a[k] + (b[k] - a[k]) * t for k in range(3))
                    rumbo = math.atan2(b[1] - a[1], b[0] - a[0])
                    if abs(b[2] - a[2]) > math.hypot(b[0] - a[0], b[1] - a[1]):   # tramo vertical (subida por la
                        s_k += cada                                                 # pared, planeo): sin fondo
                        continue
                    for lado in pieza.get("lados", (1, -1)):
                        d = rng.uniform(d0, d1)
                        ancho = rng.uniform(*pieza["ancho"])
                        alto = rng.uniform(*pieza["alto"])
                        x = px - lado * d * math.sin(rumbo)
                        y = py + lado * d * math.cos(rumbo)
                        zb = pz + rng.uniform(*pieza.get("base", (-40.0, -40.0)))
                        zt = zb + alto
                        mat = rng.choice(pieza["mats"])
                        if not libre(x, y, zb, zt, ancho * 0.75, h, h_v):
                            continue
                        _pieza_fondo(pieza["tipo"], mat, (x, y, zb), ancho, alto, rumbo, rng)
                        FONDO_PIEZAS.append((x, y, zb, zt, ancho * 0.75, clave))
                        colocadas += 1
                    s_k += cada * rng.uniform(0.7, 1.3)
        return colocadas
    total = 0
    resumen = []
    for i, (nombre, _, _) in enumerate(SECCIONES):
        preset = presets.get("secciones", {}).get(str(i + 1))
        if not preset:
            continue
        pts = [(e[0], e[1], e[2]) for e in EJE if e[4] == i]
        if len(pts) < 2:
            continue
        n = recorrer(pts[::2] + [pts[-1]], preset, nombre, 1000 + i)
        resumen.append(f"{i + 1}:{n}")
        total += n
    for nombre, preset in presets.get("ramales", {}).items():
        pts = [(e[0], e[1], e[2]) for e in EJE_RAMAL if e[4] == nombre]
        if len(pts) < 2:
            continue
        n = recorrer(pts, preset, nombre, sum(map(ord, nombre)))
        resumen.append(f"{nombre}:{n}")
        total += n
    print(f"TEU_FONDO {total} piezas, {len(FONDO.f)} caras ({', '.join(resumen)})")
    return total


def comprobar_fondo(max_caras=60000):
    """Avisa si el fondo pesa demasiado o si alguna pieza quedó cerca de un eje (no debería: construir_fondo las
    descarta) o del lado de la cámara de un tramo 2D a menos de CAMARA_2D_DISTANCIA + 4 m."""
    avisos = 0
    if len(FONDO.f) > max_caras:
        print(f"TEU_AVISO fondo con {len(FONDO.f)} caras (más de {max_caras})")
        avisos += 1
    lim_2d = AJUSTES["CAMARA_2D_DISTANCIA"] + 4.0
    for x, y, zb, zt, radio, clave in FONDO_PIEZAS:
        for cx, cy, cz, sec in CAMBIOS_2D:
            if math.hypot(x - cx, y - cy) - radio < lim_2d and zb - 5 <= cz <= zt + 5:
                print(f"TEU_AVISO fondo ({clave}) a menos de {lim_2d:g} m de un tramo 2D ({sec})")
                avisos += 1
                break
    return avisos


def gimmicks_activos():
    return AJUSTES["GIMMICKS_NUEVOS"] >= 0.5


def barra_acrobacia(adelante, lado=0.0, arriba=2.0):
    """JumpPole (barra de acrobacia, campos de ghz200): Sonic gira en ella y sale alto si salta en el momento justo.
    Solo funciona en 2D: los originales están en planos 2D (ssh200 x ≈ -641, ghz200 x = 2047,5) y en 3D no se cogía
    (prueba de la 0.7.4). Funciona en 2D (0.7.5), pero suelta en el aire es difícil de usar: va junto a una pared, como
    salvavidas en los huecos de tramo_2d (0.7.7)."""
    return obj("JumpPole", "<AddMaxVelocity>0</AddMaxVelocity><AddMinVelocity>0</AddMinVelocity><GroundOffset>0</GroundOffset>"
               "<IsCastShadow>true</IsCastShadow><Range>30</Range>", adelante, lado, arriba, q=q_yaw())


def barra_giro(adelante, arriba=3.0, largo=8.0, lado=0.0):
    """IronPole3D (barra horizontal de ssh200): se llega con homing, Sonic queda girando y sale con altura al pulsar
    salto (confirmado en la 0.7.6). Definida en #SonicActionCommon/#SystemCommon (común). El eje de la barra es el Z
    local: con q_yaw(pi/2) queda cruzada a la pista. Position es UN EXTREMO y la barra crece PoleLen hacia -Z local, es
    decir hacia la derecha de la pista (captura de la prueba de la 0.7.6): con lado = largo / 2 queda centrada."""
    return obj("IronPole3D", "<CameraEaseTimeEnter>0.6</CameraEaseTimeEnter><CameraEaseTimeKeep>0</CameraEaseTimeKeep>"
               "<CameraEaseTimeLeave>1.2</CameraEaseTimeLeave><CameraID><SetObjectID>0</SetObjectID></CameraID>"
               f"<GroundOffset>0</GroundOffset><GuideSide>1</GuideSide><IsCastShadow>true</IsCastShadow><PoleLen>{largo:g}</PoleLen>"
               "<Range>100</Range>", adelante, lado, arriba, q=q_yaw(math.pi / 2))


def barra_2d(nombre, hueco=16.0, subida=3.0, ancho=8.0, mat="gris", mat_llegada=None):
    """Tramo 2D con una barra de acrobacia sobre un hueco. Se llama al final de una carretera recta de al menos 20 m.
    Respeta MARGEN_CAMBIO_2D: entrada plana, hueco con el JumpPole a 3 m del borde y 2 m por encima, plataforma de
    llegada 'subida' m más alta y vuelta a 3D. Devuelve el Tramo de salida."""
    margen = AJUSTES["MARGEN_CAMBIO_2D"]
    franja, con_embudo = embudo_2d(ancho, mat)  # 0.7.17: franja de la carretera, terreno de 8 m y embudo delante
    c0 = -1.0 if con_embudo else -12.0
    ritmo("2d")
    a_2d(c0, ancho_camino=franja)
    entrada = max(10.0, margen + c0)
    llegada = max(12.0, margen - 8.0)
    total = entrada + hueco + llegada
    curva_recta(f"{nombre}@SV", c0 - 5, total + 20, rieles=(-franja / 2, franja / 2))
    camara_2d(c0, total + 8, -25, subida + 30)
    plataforma(0, 0, 0, entrada, ancho, alto=2, mat=mat)
    plataforma(entrada + hueco, 0, subida, llegada, ancho, alto=2 + subida, mat=mat_llegada or mat)
    anillos(2, entrada - 2, cada=2.0)
    anillos(entrada + hueco + 2, total - 2, cada=2.0, arriba=subida + 0.8)
    barra_acrobacia(entrada + 3.0, 0, 2.0)
    suelo_muerte(entrada, hueco, ancho=40, profundidad=18)
    K.avanzar(total, subida)
    sumar_tiempo(total / VEL["2d"] + 1.0, total)
    ritmo("3d")
    a_2d(8, salida=True, ancho_camino=franja)
    return carretera(8 + margen, ancho=14, mat=mat_llegada or mat)


def panel_pared(adelante, z0, z1, ancho, mira_atras):
    """WallJumpBlock (ssh200): panel de salto en pared, visible y sólido, pegado a la cara de un muro, de la altura z0 a
    z1 (sobre el cursor). Convención confirmada en la prueba de la 0.7.5: Position = centro y el panel mide 2 × SizeY de
    alto (y 2 × SizeX de ancho). Su cara útil es -Z local; mira_atras=True: la cara mira hacia Sonic (muro delante);
    False: mira hacia adelante (muro detrás)."""
    return obj("WallJumpBlock", f"<GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow><Range>30</Range>"
               f"<SizeX>{ancho / 2:g}</SizeX><SizeY>{(z1 - z0) / 2:g}</SizeY><SizeZ>0.1</SizeZ>",
               adelante, 0.0, (z0 + z1) / 2, q=q_yaw(0.0 if mira_atras else math.pi))


def tirolina(nombre, largo, caida, alto_cable=2.0, llegada=40, ancho=14, mat="gris"):
    """Tirolina (Pulley, campos de ssz200) desde el final de una carretera: baja 'caida' m en 'largo' m sobre el vacío.
    La spline guía se declara en Stage.stg.xml (<Guide> con <ID>) y el Pulley la usa con PathID = ID. El Pulley va
    2,5 m antes del inicio del cable y 0,8 m por encima, como en ssz200. Crea la carretera de llegada."""
    p0 = K.frame(0.0, 0, alto_cable)
    p1 = K.frame(largo * 0.5, 0, alto_cable - caida * 0.55)
    p2 = K.frame(largo + 3.0, 0, alto_cable - caida)
    id_guia = len(GUIAS) + 1
    GUIAS.append((nombre, id_guia))
    CURVAS.append((nombre, [[p0, p1, p2]]))
    for a, b in ((p0, p1), (p1, p2)):                    # cable visual
        SOLO_VISUAL.prisma((a[0], a[1], a[2] + 1.2), (b[0], b[1], b[2] + 1.2), 0.08, "costura", n=4, tapas=False)
    if gimmicks_activos():
        obj("Pulley", "<EndPosition>3</EndPosition><GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow>"
            "<IsJumpCancel>true</IsJumpCancel><IsPoleAttackInvSide>false</IsPoleAttackInvSide><Length>1</Length>"
            f"<MinInitVel>0</MinInitVel><PathID>{id_guia}</PathID><Range>100</Range><StartPosition>0</StartPosition>",
            -2.5, 0.0, alto_cable + 0.8, q=q_yaw())
    suelo_muerte(2, largo - 2, ancho=40, profundidad=caida + 15)
    K.avanzar(largo, -caida)
    sumar_tiempo(largo / VEL["grind"], largo)
    return carretera(llegada, ancho=ancho, mat=mat)


def pozo_pared_2d(nombre, alto=14.0, ancho=8.0, mat="gris", mat_panel="cpz"):
    """Tramo 2D con un pozo de salto en pared (WallJumpBlock enfrentados, como en ssh200). Se llama al final de una
    carretera recta de al menos 20 m. Respeta MARGEN_CAMBIO_2D: entrada plana, pozo de 8 m entre una pared delantera
    (0..alto) y un bloque trasero colgado (3,5..alto+3, se entra por debajo), plataforma de arriba y vuelta a 3D a la
    altura 'alto'. Sin huecos: si se falla, se vuelve al suelo del pozo. Devuelve el Tramo de salida."""
    margen = AJUSTES["MARGEN_CAMBIO_2D"]
    franja, con_embudo = embudo_2d(ancho, mat)  # 0.7.17: franja de la carretera, terreno de 8 m y embudo delante
    c0 = -1.0 if con_embudo else -12.0
    ritmo("2d")
    a_2d(c0, ancho_camino=franja)
    x_pozo = max(0.0, margen + c0)                         # inicio del pozo (cara del bloque trasero)
    x_pared = x_pozo + 8.0                                  # cara de la pared delantera
    arriba_largo = max(12.0, margen - 8.0) + 2.0           # plataforma de arriba (incluye los 2 m de la pared)
    total = x_pared + arriba_largo
    curva_recta(f"{nombre}@SV", c0 - 5, total + 20, rieles=(-franja / 2, franja / 2))
    camara_2d(c0, total + 8, -25, alto + 30)
    plataforma(0, 0, 0, x_pared, ancho, alto=2, mat=mat)                             # suelo de entrada y del pozo
    plataforma(x_pozo - 4, 0, alto + 3, 4, ancho, alto=alto - 0.5, mat=mat)          # bloque trasero (3,5 .. alto+3)
    plataforma(x_pared, 0, alto, arriba_largo, ancho, alto=alto + 2, mat=mat)       # pared delantera + plataforma de arriba
    anillos(2, x_pozo - 6, cada=2.0)
    anillos(x_pared + 3, total - 3, cada=2.0, arriba=alto + 0.8)
    if gimmicks_activos():
        # un panel por cara, a la medida de la cara (convención en panel_pared; en la 0.7.5 las columnas de paneles
        # pequeños dejaban sin panel la parte baja del bloque trasero y el último metro de la pared delantera)
        panel_pared(x_pared - 0.05, 0.05, alto - 0.05, 3.0, mira_atras=True)
        panel_pared(x_pozo + 0.05, 3.55, alto + 2.95, 3.0, mira_atras=False)
    else:
        for x, z0, z1 in ((x_pared - 0.06, 0.5, alto - 0.3), (x_pozo + 0.06, 3.8, alto + 2.7)):
            visual(x, 0, z0, (0.1, 3.0, z1 - z0), mat_panel)                         # placas de color en las caras
    K.avanzar(total, alto)
    sumar_tiempo(total / VEL["2d"] + 4.0, total)          # ~4 s de saltos en el pozo
    ritmo("3d")
    a_2d(8, salida=True, ancho_camino=franja)
    return carretera(8 + margen, ancho=14, mat=mat)


# ----------------------------------------------------------------------------------------------
# Planeo: ChangeDiveBegin/End + cámara desde arriba
# ----------------------------------------------------------------------------------------------
CAMPOS_DIVE = "<DefaultStatus>0</DefaultStatus><GroundOffset>0</GroundOffset><IsCastShadow>false</IsCastShadow><Shape_Type>0</Shape_Type>"
Q_HORIZONTAL = (0.707107, 0.707107, 0.0, 0.0)           # caja tumbada, como en Chemical Plant


def camara_aterrizaje(centro, fondo_z, dist_salida=30.0, alto=10.0, lado=28.0):
    """Al aterrizar en el fondo del pozo la cámara se queda mirando desde arriba hasta que Sonic se mueve (prueba de
    la 0.7.2). Un volumen en los últimos 'alto' m activa un ObjCameraObjectLook (campos de ghz200) que sigue a Sonic
    (Target 0) mirando a un punto del túnel de salida, que sale en el rumbo actual (K.th) desde el centro. Así la
    cámara queda detrás de Sonic mirando a la salida sin depender de la convención del Yaw. Al entrar en el túnel,
    Sonic sale del volumen y vuelve la cámara normal.
    El objetivo es una ObjCameraParallel sin volumen (nunca se activa, no desaparece como un anillo)."""
    objetivo = (centro[0] + dist_salida * math.cos(K.th), centro[1] + dist_salida * math.sin(K.th), fondo_z + 2.0)
    id_obj = obj("ObjCameraParallel", "<Distance>10</Distance><Ease_Time_Enter>0</Ease_Time_Enter><Ease_Time_Leave>0</Ease_Time_Leave>"
                 "<Fovy>45</Fovy><GroundOffset>0</GroundOffset><IsCameraView>false</IsCameraView><IsCastShadow>false</IsCastShadow>"
                 "<IsCollision>false</IsCollision><IsControllable>false</IsControllable><OffsetPitch>0</OffsetPitch><OffsetYaw>0</OffsetYaw>"
                 "<Pitch>10</Pitch><Range>100000</Range><Target><SetObjectID>0</SetObjectID></Target>"
                 "<TargetOffset_Front>0</TargetOffset_Front><TargetOffset_Right>0</TargetOffset_Right><TargetOffset_Up>0</TargetOffset_Up>"
                 "<TargetOffset_Vel>0</TargetOffset_Vel><TargetPositionFix><x>0</x><y>0</y><z>0</z></TargetPositionFix><Target_Type>0</Target_Type>"
                 "<VelOffsetXYZ>0</VelOffsetXYZ><Yaw>0</Yaw><ZRot>0</ZRot>",
                 pos=objetivo, q=(1.0, 0.0, 0.0, 0.0))
    id_cam = obj("ObjCameraObjectLook", "<Distance>8</Distance><Ease_Time_Enter>0</Ease_Time_Enter><Ease_Time_Leave>0</Ease_Time_Leave>"
                 "<Fovy>50</Fovy><GroundOffset>0</GroundOffset><IsCameraView>false</IsCameraView><IsCastShadow>false</IsCastShadow>"
                 "<IsCollision>false</IsCollision><IsControllable>false</IsControllable><Range>100000</Range>"
                 f"<Target><SetObjectID>0</SetObjectID></Target><TargetObject><SetObjectID>{id_obj}</SetObjectID></TargetObject>"
                 "<TargetOffset_Front>0</TargetOffset_Front><TargetOffset_Right>0</TargetOffset_Right><TargetOffset_Up>0</TargetOffset_Up>"
                 "<TargetOffset_Vel>0</TargetOffset_Vel><TargetOffset_WorldX>0</TargetOffset_WorldX><TargetOffset_WorldY>2</TargetOffset_WorldY>"
                 "<TargetOffset_WorldZ>0</TargetOffset_WorldZ><TargetPositionFix><x>0</x><y>0</y><z>0</z></TargetPositionFix>"
                 "<Target_Type>0</Target_Type><VelOffsetXYZ>0</VelOffsetXYZ><ZRot>0</ZRot>",
                 pos=(centro[0], centro[1], fondo_z + 2.0), q=(1.0, 0.0, 0.0, 0.0))
    obj("ChangeVolumeCamera", f"<Collision_Height>{alto:g}</Collision_Height><Collision_Length>{lado:g}</Collision_Length>"
        f"<Collision_Width>{lado:g}</Collision_Width><DefaultStatus>0</DefaultStatus><Ease_Time_Enter>0.5</Ease_Time_Enter>"
        "<Ease_Time_Leave>1</Ease_Time_Leave><GroundOffset>0</GroundOffset><IsCameraView>false</IsCameraView><IsCastShadow>false</IsCastShadow>"
        "<IsEnableCollision>false</IsEnableCollision><LineType>0</LineType><PositionList /><Priority>0</Priority><Range>300</Range>"
        f"<Shape_Type>0</Shape_Type><Target><SetObjectID>{id_cam}</SetObjectID></Target>",
        pos=(centro[0], centro[1], fondo_z + alto / 2), q=(1.0, 0.0, 0.0, 0.0))


def volumen_camara(id_cam, adelante, lado, arriba, largo, ancho, alto, entrar=1.0, salir=1.0, prioridad=0):
    """ChangeVolumeCamera orientado con el rumbo (q_yaw): Length a lo largo del recorrido, Width lateral, Height
    vertical (misma convención que los triggers de cambio de modo); (adelante, lado, arriba) = centro de la caja."""
    return obj("ChangeVolumeCamera", f"<Collision_Height>{alto:g}</Collision_Height><Collision_Length>{largo:g}</Collision_Length>"
               f"<Collision_Width>{ancho:g}</Collision_Width><DefaultStatus>0</DefaultStatus><Ease_Time_Enter>{entrar:g}</Ease_Time_Enter>"
               f"<Ease_Time_Leave>{salir:g}</Ease_Time_Leave><GroundOffset>0</GroundOffset><IsCameraView>false</IsCameraView>"
               "<IsCastShadow>false</IsCastShadow><IsEnableCollision>false</IsEnableCollision><LineType>0</LineType><PositionList />"
               f"<Priority>{prioridad}</Priority><Range>300</Range><Shape_Type>0</Shape_Type><Target><SetObjectID>{id_cam}</SetObjectID></Target>",
               adelante, lado, arriba, q=q_yaw())


def camara_cenital_anillo(centro, hueco, z0, z1, prioridad=2, recortes=None):
    """Cámara cenital fija sobre un anillo alrededor de 'centro' (0.7.10), como la del riel de la torre del reloj de
    euc200 (ObjCameraParallel Pitch 85-89, Distance 4-5, Fovy 70, volúmenes Priority 1-2): su orientación no depende
    del rumbo de Sonic, así que no tiembla en las curvas del riel. Pitch y distancia en ajustes.conf (RIEL_CAMARA_*).
    Volumen: 8 cajas cuadradas de 2·hueco de lado alineadas con el rumbo, alrededor de un hueco cuadrado de ±hueco que
    deja libre el pozo central (y su cámara de planeo), entre las alturas z0 y z1 (Blender). La parte de arriba de la
    pantalla mira hacia el rumbo del cursor.
    recortes (0.9.0): {(i, j): z_min} sube el suelo de esas cajas (i adelante, j izquierda, en -1/0/1) a z_min, para
    no tapar la subida por la pared de la torre ni la carretera que llega a su pie."""
    yaw = (math.degrees(K.th) - 90 + 180) % 360 - 180
    id_cam = obj("ObjCameraParallel", f"<Distance>{AJUSTES['RIEL_CAMARA_DISTANCIA']:g}</Distance><Ease_Time_Enter>0</Ease_Time_Enter>"
                 "<Ease_Time_Leave>0</Ease_Time_Leave><Fovy>70</Fovy><GroundOffset>0</GroundOffset><IsCameraView>false</IsCameraView>"
                 "<IsCastShadow>false</IsCastShadow><IsCollision>false</IsCollision><IsControllable>false</IsControllable>"
                 f"<OffsetPitch>0</OffsetPitch><OffsetYaw>0</OffsetYaw><Pitch>{AJUSTES['RIEL_CAMARA_PITCH']:g}</Pitch><Range>100000</Range>"
                 "<Target><SetObjectID>0</SetObjectID></Target><TargetOffset_Front>0</TargetOffset_Front><TargetOffset_Right>0</TargetOffset_Right>"
                 "<TargetOffset_Up>-0.2</TargetOffset_Up><TargetOffset_Vel>0</TargetOffset_Vel>"
                 "<TargetPositionFix><x>0</x><y>0</y><z>0</z></TargetPositionFix><Target_Type>0</Target_Type>"
                 f"<VelOffsetXYZ>0</VelOffsetXYZ><Yaw>{yaw:.1f}</Yaw><ZRot>0</ZRot>",
                 pos=(centro[0], centro[1], z1), q=(1.0, 0.0, 0.0, 0.0))
    lado_caja = 2 * hueco
    c, s = math.cos(K.th), math.sin(K.th)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if i == 0 and j == 0:
                continue
            f, l = i * lado_caja, j * lado_caja                    # adelante / izquierda respecto al rumbo
            zi = max(z0, (recortes or {}).get((i, j), z0))
            if zi >= z1:
                continue
            pos = (centro[0] + f * c - l * s, centro[1] + f * s + l * c, (zi + z1) / 2)
            obj("ChangeVolumeCamera", f"<Collision_Height>{z1 - zi:g}</Collision_Height><Collision_Length>{lado_caja:g}</Collision_Length>"
                f"<Collision_Width>{lado_caja:g}</Collision_Width><DefaultStatus>0</DefaultStatus><Ease_Time_Enter>1.2</Ease_Time_Enter>"
                "<Ease_Time_Leave>1</Ease_Time_Leave><GroundOffset>0</GroundOffset><IsCameraView>false</IsCameraView>"
                "<IsCastShadow>false</IsCastShadow><IsEnableCollision>false</IsEnableCollision><LineType>0</LineType><PositionList />"
                f"<Priority>{prioridad}</Priority><Range>300</Range><Shape_Type>0</Shape_Type><Target><SetObjectID>{id_cam}</SetObjectID></Target>",
                pos=pos, q=q_yaw())
    return id_cam


def camara_2d(desde, hasta, z_min=-25.0, z_max=35.0):
    """Cámara de los tramos 2D (0.7.8): la 2D por defecto quedaba muy cerca y no se veía el suelo. ObjCameraParallel que
    sigue a Sonic de lado (como los 2D de ghz200/ssh200: Distance 15-20, Pitch 0-15) con un volumen que cubre el tramo
    entre 'desde' y 'hasta' (metros desde el cursor). Yaw = rumbo + CAMARA_2D_GIRO: deducido de los planeos (la cámara
    mira hacia Yaw + 90°), así mira hacia la izquierda del recorrido y el avance queda a la derecha de la pantalla."""
    yaw = (math.degrees(K.th) + AJUSTES["CAMARA_2D_GIRO"] + 180) % 360 - 180
    id_cam = obj("ObjCameraParallel", f"<Distance>{AJUSTES['CAMARA_2D_DISTANCIA']:g}</Distance><Ease_Time_Enter>0</Ease_Time_Enter>"
                 "<Ease_Time_Leave>0</Ease_Time_Leave><Fovy>45</Fovy><GroundOffset>0</GroundOffset><IsCameraView>false</IsCameraView>"
                 "<IsCastShadow>false</IsCastShadow><IsCollision>false</IsCollision><IsControllable>false</IsControllable>"
                 f"<OffsetPitch>0</OffsetPitch><OffsetYaw>0</OffsetYaw><Pitch>{AJUSTES['CAMARA_2D_PITCH']:g}</Pitch><Range>100000</Range>"
                 "<Target><SetObjectID>0</SetObjectID></Target><TargetOffset_Front>0</TargetOffset_Front><TargetOffset_Right>0</TargetOffset_Right>"
                 f"<TargetOffset_Up>{AJUSTES['CAMARA_2D_ALTURA']:g}</TargetOffset_Up><TargetOffset_Vel>0</TargetOffset_Vel>"
                 "<TargetPositionFix><x>0</x><y>0</y><z>0</z></TargetPositionFix><Target_Type>0</Target_Type>"
                 f"<VelOffsetXYZ>0</VelOffsetXYZ><Yaw>{yaw:.1f}</Yaw><ZRot>0</ZRot>",
                 (desde + hasta) / 2, 0.0, 3.0)
    volumen_camara(id_cam, (desde + hasta) / 2, 0.0, (z_min + z_max) / 2, hasta - desde, 30.0, z_max - z_min)


def flecha_salida(centro, fondo_z, largo=16.0):
    """Flecha plana (solo visual, morada) en el suelo del pozo apuntando al túnel de salida (rumbo K.th). Referencia
    para ajustar el giro de la cámara de planeo: es correcto cuando, durante el planeo, la flecha apunta hacia arriba
    en la pantalla (prueba de la 0.7.3)."""
    c, s = math.cos(K.th), math.sin(K.th)
    z = fondo_z + 0.02
    cuerpo = largo * 0.6
    SOLO_VISUAL.caja((centro[0] - largo * 0.2 * c, centro[1] - largo * 0.2 * s, z), (cuerpo, largo * 0.16, 0.1), K.th, "costura")
    punta = (centro[0] + largo * 0.5 * c, centro[1] + largo * 0.5 * s)
    brazo = largo * 0.35
    for lado in (1, -1):
        a = K.th + math.pi + lado * math.radians(35)
        SOLO_VISUAL.caja((punta[0] + brazo / 2 * math.cos(a), punta[1] + brazo / 2 * math.sin(a), z),
                         (brazo, largo * 0.16, 0.1), a, "costura")


def zona_planeo(centro, prof, r_boca, giro_camara):
    """Planeo en un pozo vertical: centro = punto de la boca (Blender), prof = profundidad hasta el suelo.
    ChangeDiveBegin en la boca, ChangeDiveEndNoEvent a ~10 m del fondo, y un volumen de cámara que activa una cámara
    paralela que mira casi en vertical (como en Chemical Plant / Speed Highway).
    giro_camara: grados (vista desde arriba) sumados a 90° + rumbo. El pozo final usa 135 (confirmado en la 0.6.2);
    con un solo dato no se sabe si sirve para cualquier rumbo, así que cada pozo lleva el suyo."""
    fondo_z = centro[2] - prof
    obj("ChangeDiveBegin", f"<Collision_Height>{2 * r_boca:g}</Collision_Height><Collision_Length>2</Collision_Length>"
        f"<Collision_Width>{2 * r_boca:g}</Collision_Width>{CAMPOS_DIVE}<Range>300</Range>"
        f"<m_DebugCylinderHeight>{prof}</m_DebugCylinderHeight><m_Range>9</m_Range>",
        pos=(centro[0], centro[1], centro[2] - 4), q=Q_HORIZONTAL)
    obj("ChangeDiveEndNoEvent", "<Collision_Height>30</Collision_Height><Collision_Length>3</Collision_Length>"
        f"<Collision_Width>30</Collision_Width>{CAMPOS_DIVE}<Range>100</Range>",
        pos=(centro[0], centro[1], fondo_z + 8.5), q=Q_HORIZONTAL)    # caja de 3 m de grosor: el planeo acaba a ~10 m del suelo
    alto_vol = prof - 12
    yaw = (math.degrees(math.pi / 2 + K.th) + giro_camara + 180) % 360 - 180
    id_cam = obj("ObjCameraParallel", "<Distance>10</Distance><Ease_Time_Enter>0</Ease_Time_Enter><Ease_Time_Leave>0</Ease_Time_Leave>"
                 "<Fovy>50</Fovy><GroundOffset>0</GroundOffset><IsCameraView>false</IsCameraView><IsCastShadow>false</IsCastShadow>"
                 "<IsCollision>false</IsCollision><IsControllable>false</IsControllable><OffsetPitch>0</OffsetPitch><OffsetYaw>0</OffsetYaw>"
                 "<Pitch>85</Pitch><Range>100000</Range><Target><SetObjectID>0</SetObjectID></Target>"
                 "<TargetOffset_Front>0</TargetOffset_Front><TargetOffset_Right>0</TargetOffset_Right><TargetOffset_Up>0</TargetOffset_Up>"
                 "<TargetOffset_Vel>0</TargetOffset_Vel><TargetPositionFix><x>0</x><y>0</y><z>0</z></TargetPositionFix><Target_Type>0</Target_Type>"
                 f"<VelOffsetXYZ>0</VelOffsetXYZ><Yaw>{yaw:.1f}</Yaw><ZRot>0</ZRot>",
                 pos=(centro[0], centro[1], centro[2]), q=(1.0, 0.0, 0.0, 0.0))
    obj("ChangeVolumeCamera", f"<Collision_Height>{alto_vol:g}</Collision_Height><Collision_Length>28</Collision_Length>"
        "<Collision_Width>28</Collision_Width><DefaultStatus>0</DefaultStatus><Ease_Time_Enter>2</Ease_Time_Enter>"
        "<Ease_Time_Leave>1.1</Ease_Time_Leave><GroundOffset>0</GroundOffset><IsCameraView>false</IsCameraView><IsCastShadow>false</IsCastShadow>"
        "<IsEnableCollision>false</IsEnableCollision><LineType>0</LineType><PositionList /><Priority>0</Priority><Range>300</Range>"
        f"<Shape_Type>0</Shape_Type><Target><SetObjectID>{id_cam}</SetObjectID></Target>",
        pos=(centro[0], centro[1], centro[2] - 2 - alto_vol / 2), q=(1.0, 0.0, 0.0, 0.0))
    camara_aterrizaje(centro, fondo_z)
    flecha_salida(centro, fondo_z)
    # Spinner volando en el centro de la boca, 5 m por encima: un homing desde el borde deja caer centrado (0.7.4)
    enemigo("sph", pos=(centro[0], centro[1], centro[2] + 5.0))
    # el planeo dura ~6 s en 110 m con los parámetros del nivel (Sonic.prm.xml de escenario_bpc)
    sumar_tiempo(prof / 18.0, prof)
    return fondo_z
