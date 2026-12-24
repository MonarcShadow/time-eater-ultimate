# Changelog

## 0.10.0
Grieta del Tiempo: rutas alternativas al estilo de Unleashed Project. Las altas son más rápidas, las bajas más lentas y las secretas llevan premio.
- **Sección 10, ruta alta de globos:** homing a un globo de Rooftop Run; en lo alto del rebote, una fila de light dash que va recta y se curva hasta quedar vertical; tres globos más y un riel por encima de los tejados y del desafío aéreo hasta el tejado de llegada.
- **Sección 2, pozo entre paredes:** en un callejón a la derecha de la avenida se sube 14 m saltando entre dos paredes. Desde arriba, un riel pasa por encima de todo el tramo 2D.
- **Sección 7, rampa de trucos frente al tanque:** con boost llegas al lomo del tanque y lo cruzas por arriba con paneles; sin boost caes a la rampa normal. Los trucos no cambian a dónde llegas.
- **Sección 9, puente que se derrumba:** trozos de calle de Crisis City que caen al pisarlos. Con boost los cruzas; si no, caes a una calle de abajo que vuelve con dos resortes.
- **Sección 11, cañón:** si aciertas la pulsación te dispara a una plataforma alta y a un riel que acorta la sección hasta la tirolina; si fallas, sigues por la avenida.
- **Sección 1, cresta secreta:** un resorte escondido en la hierba te lanza a una cresta por fuera de las colinas.
- **Sección 15, ruta alta final:** polea o resorte, aro de impulso, dos globos y un riel por encima de la S y de la avenida hasta la recta de la meta.
- **Sección 13:** globos con aros de anillos en el pozo del planeo.
- **Sección 14:** quickstep por una tubería con tropiezos que hay que esquivar.
- **Sección 4:** cadenas de tres aros de impulso sobre el mar.
- **Sección 5:** la ruta alta de la autopista tiene dos paneles de grind más, porque no era más rápida que la de abajo.
- **5 anillos rojos:** en la cresta (1), la cueva (3), el riel de las azoteas (8), el riel de globos (10) y el riel final (15). Los de los rieles se cogen saltando. El escenario es de un jefe y no los trae: si dan problemas, `ANILLOS_ROJOS = 0`.
- **Ajustes nuevos** en `ajustes.conf` (cada ruta se quita con su interruptor a 0):
  - globos: `GLOBOS_RUTA`, `GLOBO_SUBIDA`, `GLOBO_VELOCIDAD`, `GLOBO_REBOTE`, `GLOBO_LD_RADIO`, `GLOBO_LD_VERTICAL`, `GLOBO_CADENA` y `GLOBO_SEPARACION`;
  - interruptores: `S1_CRESTA`, `S2_PAREDES`, `S7_TRUCOS`, `S9_DERRUMBE`, `S11_CANON`, `S13_GLOBOS`, `S14_TUBERIA` y `S15_RUTA_ALTA`;
  - resorte de la cresta: `S1_RESORTE_VELOCIDAD` y `S1_RESORTE_INCLINACION`;
  - rampa de trucos: `TRUCOS_BOOST`, `TRUCOS_NORMAL` y `TRUCOS_GIRO`;
  - cañón: `CANON_FUERZA`, `CANON_FUERZA_FALLO`, `CANON_GIRO` y `CANON_ALTO`;
  - anillos rojos: `ANILLOS_ROJOS`.

## 0.9.0
Grieta del Tiempo (ahora con 15 secciones: hay una nueva entre la 3 y la autopista, y de la 4 en adelante todas suben un número):
- **Sección 4 nueva, Mar abierto:** unos 1,5 km corriendo sobre el mar de Seaside Hill (~30 s), de islote en islote, con filas de anillos para recargar el boost, paneles en los islotes y algún DashRing.
  - **Si te frenas y te hundes,** bajas a un fondo marino a 36 m, con ruinas hundidas y burbujas de aire.
  - **Para salir,** antes de cada islote hay una escalera de ruinas con resortes y una rampa que sale del agua.
  - **Checkpoint** en el islote del medio.
- **Subidas corriendo por la pared, como la torre del reloj de Rooftop Run:** al pie, modo Forward con control de gravedad y velocidad automática; por la pared, 3 carriles de quickstep; arriba, aros que te lanzan por encima del borde.
  - **Sección 12 (Dentro del reloj):** antes del pozo se sube 160 m por la cara de la torre, perseguido por E-Chasers. Desde arriba siguen el planeo y el riel secreto, que ahora pasa más lejos de la pared.
  - **Sección 6 (ruta de la pared):** usa la misma receta en lugar del cuarto de tubo en modo dash.
- **Rieles:** ningún riel empieza ni acaba metido en el suelo o en una pared.
  - Los de la autopista y los tejados empezaban 6 m encima de la carretera: ahora empiezan justo después.
  - El riel secreto de las azoteas acaba sobre el escalón, no dentro.
- **Rutas alternativas:** anillos guía a la entrada de la ruta alta y de la pared, y un SuperRing (10 anillos) al final de cada ruta alternativa y secreta.
- **Zonas 3D más largas:**
  - sección 8: azoteas con tres saltos;
  - sección 9: avenida en llamas;
  - sección 14: tuberías desteñidas;
  - sección 15: fragmentos flotantes.
- **Fondo del escenario:** siluetas sin colisión a 40–600 m del recorrido, con las texturas de cada zona: colinas y palmeras, edificios de City Escape, acantilados, islotes con faro, rascacielos sobre las nubes, chimeneas y engranajes, ruinas en llamas, tejados de Spagonia, cúpulas, fragmentos desteñidos. La calle de Spagonia tiene fachadas.
- **Ajustes nuevos** en `ajustes.conf`:
  - torre: `TORRE_ALTO_S12` (0 quita la subida), `TORRE_AUTORUN`, `TORRE_ARO_VELOCIDAD`, `TORRE_ARO_INCLINACION`, `TORRE_ECHASER`, `TORRE_CAMARA_PITCH` y `TORRE_CAMARA_DISTANCIA`;
  - mar: `MAR_LARGO`, `MAR_PROFUNDIDAD`, `MAR_RESORTE`, `MAR_AGUA_PASO` y `MAR_BURBUJAS`;
  - fondo: `FONDO`, `FONDO_DENSIDAD` y `FONDO_NIEBLA_LEJOS`.
  - `INICIO_SECCION` usa la numeración nueva: 4 es el mar y 12 la torre.

## 0.8.2
Grieta del Tiempo:
- **Cámara del loop:** ahora está en el centro del loop (a media altura y a mitad del largo), medio camino por fuera del borde derecho, y gira mirando a Sonic (`LOOP_CAMARA_MODO = 2`).
- **Agua visible:** material propio, con el material original del mar de Seaside Hill (olas y reflejos). Antes salía con la textura de roca del camino y no se distinguía. Si se ve mal, `AGUA_SHADER_ORIGINAL = 0` deja una textura azul plana.
- **Texturas que encajan:**
  - El loop usa una sola textura a lo largo de la pista; antes alternaba suelo, pared y grietas, y giraba 90°.
  - En las curvas, cada borde de la carretera tiene su propio largo.
  - Los UV quedan cerca de 0, así no pierden detalle en tramos largos.
  - Las rampas usan siempre la textura de suelo, y los tubos la de pared.
  - Las ventanas de Speed Highway ya no muestran basura.
- **Plataformas móviles:**
  - lanzaderas sobre el agua en la sección 3, para cruzar sin boost;
  - ascensores con anillos en el jardín (sección 10);
  - plataformas que cruzan la avenida blanca (sección 14).
- **Rutas alternativas:**
  - **Sección 4, ruta alta:** un riel grind por el carril derecho sube a 12 m y pasa por encima de la recta y de la curva.
  - **Sección 5, por la pared:** al final de la nave, por la izquierda, un carril rodea la torre por fuera y sube 24 m por la pared, con velocidad automática, hasta el pasillo de arriba. La escalera 2D sigue siendo la ruta lenta.
  - **Sección 9, al caer:** si te caes en los huecos de los tejados 2 a 4, llegas a una calle de Spagonia 18 m más abajo, con enemigos. Dos resortes te devuelven a los tejados.
- **Rutas secretas** (con ideas del Unleashed Project):
  - **Sección 7:** un resorte disimulado junto al muro derecho, al empezar la bajada, lanza a un riel de azoteas. El riel se salta el escalón de 8 m.
  - **Sección 3:** a mitad de la curva grande, el muro derecho es falso (lo delata una grieta morada). Detrás hay una cueva con agua y una lanzadera que sale después del hueco de la rampa.
- Ajustes nuevos en `ajustes.conf`: `LOOP_CAMARA_MODO`, `LOOP_CAMARA_CENTRO_FUERA`, `AGUA_SHADER_ORIGINAL`, `CALLE_BAJADA`, `CALLE_RESORTE`, `PARED_AUTORUN_VELOCIDAD`, `SECRETO_SPRINGFAKE` y `SECRETO_RESORTE`.

## 0.8.1
Grieta del Tiempo:
- **Loop automático (sección 1):** como los de City Escape, al entrar Sonic va a velocidad fija toda la vuelta (`LOOP_AUTORUN_VELOCIDAD`, 60). Antes, sin boost, frenaba en lo más alto.
- **Cámara del loop:** ahora va al costado y se ve el loop entero con Sonic siempre a la vista. Antes, en la bajada, la pista lo tapaba. Con `LOOP_CAMARA_LATERAL = 0` vuelve la cámara frontal.
- **Sección 2:** la rampa lanza igual con boost que sin boost (65,1).
- **Desafío aéreo (sección 9):** la espiral se cierra al final y los últimos anillos van rectos apuntando al aro de impulso, sin pasar de 6° de giro entre anillos. Antes, Sonic salía de lado hacia el vacío.

## 0.8.0
Grieta del Tiempo:
- **Texturas originales:** cada zona usa texturas de su propio escenario.
  - Pasto a cuadros y roca de Green Hill, rejillas y paneles de Chemical Plant, piedra de Sky Sanctuary, asfalto y edificios con ventanas de Speed Highway, calles y ladrillo de City Escape, piedra de Seaside Hill, asfalto roto de Crisis City, adoquines de Rooftop Run y máquinas de Planet Wisp.
  - El suelo y las paredes llevan una textura distinta cada uno.
- **Grietas moradas (propias):** alrededor de 1 de cada 5 trozos de suelo tiene grietas moradas brillantes del Time Eater.
- Las texturas se sacan de los archivos del juego al construir (`scripts/extraer_texturas.ps1`). No están en el repositorio, solo dentro del mod.

## 0.7.17
Grieta del Tiempo:
- **Loop (sección 1):** la pared invisible pasa de 12 a 25 m (`LOOP_MURO_ALTO`, como mucho 0,85 × radio), así que ya no se puede saltar por encima subiendo despacio sin el panel.
- **Cámara del loop:** se aleja en proporción al radio (74 m con radio 30) y su volumen cubre el loop entero. Antes se acababa a mitad de la subida y la cámara saltaba de golpe detrás de Sonic.
- **Tramos 2D:** las plataformas vuelven a su ancho anterior (6 m; la barra y el pozo 8; la salida 14; los escalones de la torre 6, con una fila de 3 resortes).
  - El activador y la franja del 2D siguen midiendo lo que la carretera.
  - Antes de cada 2D hay un embudo de 30 m con paredes, como el de la sección 1, para llegar centrado.
- **Sección 2:** la rampa hacia la isla tiene un 5 % más de fuerza (llegaba justo al borde).
- **Desafío aéreo (sección 9):** la fila de light dash es ahora una espiral que gira como mucho ~5° entre anillos. Su radio se ajusta con `LIGHT_DASH_ESPIRAL_RADIO`, y si el hueco no da para 2 vueltas se alarga.

## 0.7.16
Grieta del Tiempo:
- **Loop (sección 1):** el radio pasa de 15 a 30 m. Una pared invisible entre el carril de entrada y el de salida impide saltar de uno a otro sin dar la vuelta. Se ajusta con `LOOP_RADIO` y `LOOP_MURO_ALTO`.
- **Tramos 2D:** la franja en la que Sonic queda fijado al 2D (la separación de los dos rieles de la ruta `@SV`) medía 2 m. Ahora mide lo mismo que la carretera de entrada (14 a 20 m), igual que las plataformas, así que el 2D fija la profundidad aunque se entre por un borde.
  - En la torre de la sección 5, los escalones miden 20 m, con una fila de resortes a lo ancho.
  - El activador del 2D cubre siempre todo el camino.

## 0.7.15
Grieta del Tiempo:
- **Desafío aéreo (sección 9):** el tercer Spinner está 3 m más bajo, así que el rebote del homing deja a Sonic a la altura de la fila de light dash. La distancia se ajusta con `LIGHT_DASH_REBOTE`.

## 0.7.14
Grieta del Tiempo:
- **Inicio del nivel:** el terreno de detrás de la salida es rectangular (el semicírculo podía dar problemas de textura). Las paredes laterales se prolongan hasta una pared al fondo, para no caer por detrás.
- **Desafío aéreo (sección 9):**
  - todo el borde del tejado tiene resortes iguales, así que se rebota directamente al llegar;
  - ahora hay 3 Spinners, más separados (a 20, 25 y 20 m);
  - la fila de light dash empieza justo encima del tercero.

## 0.7.13
Grieta del Tiempo:
- **Salida del loop:** el terreno después del loop es más largo, con una recta y un embudo de 30 m con paredes sólidas. El paso a 2D ocurre donde termina el embudo, con Sonic ya centrado.
- **Torre 2D de la sección 5:** la pared del lado de la cámara queda detrás de la cámara (según `CAMARA_2D_DISTANCIA`) y ya no tapa la subida con resortes.
- **Inicio del nivel:** detrás de la salida hay 12 m más de terreno, que terminan en un semicírculo con pretil. La cámara empieza detrás de Sonic.
- **Plataformas 3D:** los Spinners están 1 m más bajos.

## 0.7.12
Grieta del Tiempo:
- **Salida del loop (sección 1):** el paso a 2D ocurre justo al pie del loop, como en el último loop del Green Hill original. El terreno de salida es un embudo que se estrecha hasta el ancho de las plataformas 2D, con paredes sólidas a los lados: ya no se cae al vacío.
- **Plataformas 3D:** sin enemigos de tierra, que salían despedidos con el homing y rompían la cadena. Ahora hay un Spinner volando por plataforma.
- **Plataformas 2D:** vuelven a tener los enemigos de la 0.7.10.

## 0.7.11
Grieta del Tiempo:
- **Loop de Green Hill (sección 1):** más grande (radio de 15 m en lugar de 10) y su bajada lleva directo al tramo 2D. La cámara vuelve a ser la del primer loop del Green Hill original. Sus valores originales están en `ajustes.conf` (`LOOP_*`) para retocarlos.
- **Pared detrás de la salida del nivel:** si corres hacia atrás al empezar, ya no caes al vacío.
- **Plataformas 2D:** menos enemigos, uno por plataforma y dos de vez en cuando (cada 3 a 5 plataformas). Ya no hay Spinners sobre cada hueco (`ENEMIGOS_2D_*`).
- **Riel secreto de la torre:** empieza casi de frente y más alto, y los dos Spinners que llevan a él están más separados, así que se ven al encadenarlos (`RIEL_SECRETO_*`).

## 0.7.10
Grieta del Tiempo:
- **Cámara de los loops:** como en el último loop grande de Green Hill. Cámaras fijas a los lados del loop, altas y fuera de la pista, que siguen a Sonic durante la vuelta; al salir vuelve la cámara normal. Se ajusta en `ajustes.conf` (`LOOP_CAMARA_*`).
- **Riel secreto de la torre:** empieza más hacia el frente (en diagonal), con una cámara fija desde arriba como la del riel de la torre de Rooftop Run, para que no tiemble en la espiral (`RIEL_CAMARA_*`).
- **Desafío aéreo (sección 9):** el hueco mide 50 m (antes se cruzaba con un air boost) y la fila de light dash es larga y en S suave, con las medidas de Planet Wisp: un anillo cada 1,1 m y giros suaves (`LIGHT_DASH_*`).

## 0.7.9
Grieta del Tiempo:
- **Loop de Green Hill:** la cámara ahora está como en el primer loop del Green Hill original: fija delante del loop, a media altura, lo muestra de frente. El loop es un sólido con grosor (antes con boost parecía que se atravesaba).
- **Loop del riel (sección 4):** con el mismo plano fijo.
- **Riel secreto de la torre:** ahora empieza encima de la torre y solo se alcanza encadenando homing con el Spinner del centro y uno nuevo al costado.
- **Desafío aéreo (sección 9):** en lugar de la espiral, un resorte, dos Spinners para encadenar homing, una fila recta de light dash y un aro de impulso que te baja al tejado siguiente, donde un panel de dash te lleva al otro lado.

## 0.7.8
Grieta del Tiempo:
- **Loop de Green Hill:** al subir por el loop la cámara pasa a un plano fijo desde el costado que muestra el loop entero, y vuelve detrás de Sonic al salir.
- **Cámara de los tramos 2D** más alejada y algo inclinada para que se vea el suelo. Se ajusta en `ajustes.conf` (`CAMARA_2D_*`).
- **Espiral de light dash** más suave: una vuelta que empieza y termina hacia adelante, con un anillo cada metro.

## 0.7.7
Grieta del Tiempo:
- **Barra de giro centrada:** el juego la coloca desde un extremo. Su largo, altura y posición se ajustan en `ajustes.conf` (`BARRA_GIRO_*`).
- **Barras de salvavidas en los tramos 2D:** dos por tramo, pegadas a la pared bajo el borde de una plataforma. Si caes por el hueco, te agarras y saltas de vuelta.
- **Espiral de light dash** (sección 9): reemplaza la barra suelta; una hélice de anillos sube 10 m sobre un hueco.
- **Loop de Green Hill** (sección 1) y **loop en el riel de la autopista** (sección 4), en prueba.
- **Riel secreto de la torre del reloj** (sección 11): desde el borde izquierdo de la boca, baja en espiral por fuera de la torre y aterriza después del túnel. Es más rápido, pero te saltas el checkpoint nuevo del fondo.

## 0.7.6
Grieta del Tiempo:
- **Paneles de salto en pared:** un panel por pared, a la medida, que cubre toda la cara (antes quedaban zonas sin panel).
- **Agua (sección 3):** los dos tramos usan el agua que funciona (se cruza con panel o boost).
- **Barra de giro** (nueva, sección 3): se llega con homing, Sonic queda girando y sale con altura al pulsar salto. Está sobre un hueco de 18 m, con el borde de llegada 4 m más alto.

## 0.7.5
Grieta del Tiempo:
- **Agua (sección 3):** el primer tipo de agua mataba aunque se fuera con boost; ahora los dos tramos prueban los otros dos tipos del mar de Seaside Hill. Un poste morado marca el primer tramo y dos postes el segundo.
- **Rampas de los tejados:** el ángulo se cambia en `ajustes.conf` (`RAMPA_TEJADO_ANGULO`, ahora 25°; a 45° se salía demasiado alto).
- **Pozo de salto en pared:** los paneles son más pequeños y van más altos; ya no tapan el paso por debajo del bloque.
- **Barra de acrobacia:** ahora está en un tramo 2D (en los niveles originales solo se usan en 2D; en 3D no se cogía).

## 0.7.4
Grieta del Tiempo:
- **Cámaras de los planeos** ajustadas (giro 180 en los dos pozos). El pozo del reloj ahora mide 195 m (~10 s de planeo) y tiene una flecha morada en el fondo que apunta a la salida.
- **Spinner en el centro de cada planeo**, 5 m por encima de la boca: con un homing desde el borde se cae centrado.
- **Tejados (sección 9):** cada tejado tiene una pequeña rampa a 45° en el borde; yendo rápido (panel o boost) lanza al siguiente.
- **Agua (sección 3):** dos tramos de 30 m de mar que se cruzan corriendo con el boost (dos variantes del agua de Seaside Hill, en prueba).
- **Gimmicks nuevos, en prueba:**
  - anillos de light speed dash sobre un hueco de 24 m (sección 9);
  - barra de acrobacia (sección 9);
  - pozo de salto en pared en 2D (sección 10);
  - tirolina (sección 10).
  - Si alguno cierra el juego, `GIMMICKS_NUEVOS = 0` en `ajustes.conf` los quita.
- **Salida de prueba:** `INICIO_SECCION` en `ajustes.conf` hace aparecer a Sonic en el checkpoint de la sección indicada (0 = salida normal).

## 0.7.3
Grieta del Tiempo:
- **El homing ya no se corta en los cambios entre 3D y 2D:** hay 40 m (unos 2 s) sin huecos ni enemigos antes y después de cada cambio. La distancia se cambia en `ajustes.conf` (`MARGEN_CAMBIO_2D`).
- **Cámara al aterrizar de un planeo:** en el fondo de los dos pozos, la cámara se pone detrás de Sonic mirando al túnel de salida, sin esperar a que se mueva.
- **Planeo de la sección 11:** cámara con giro 180 (probado en la 0.7.2). El pozo final usa −45, en prueba.
- **`RECONSTRUIR_GRIETA.bat`:** después de cambiar `ajustes.conf`, un doble clic reconstruye el nivel y lo copia al juego.

## 0.7.2
Grieta del Tiempo:
- **Rieles:** ahora se puede saltar en el riel y Sonic responde al salir. El panel del riel bloqueaba los controles 2,5 s; ahora 0,25 s, como en los niveles originales.
- **Planeo de la sección 11:** cámara girada 180° más, para que la salida quede delante.
- **Planeo final (sección 12):** pozo de 370 m, unos **20 s de planeo**. Sin las plataformas blancas del centro; los escombros van pegados a las paredes.
- **Más enemigos en las plataformas** para encadenar homing attacks: dos en cada plataforma 3D, uno en cada plataforma 2D y un Spinner volando sobre cada hueco.
- **Homing con más alcance** (solo en este nivel): 32 m en 3D (antes 21) y 20 m en 2D (antes 13,5). Se cambia en `niveles/grieta_del_tiempo/ajustes.conf`, igual que los ángulos de cámara de los planeos.
- **Taker** un metro más alto (3 m).
- **Música (experimento):** un activador al principio intenta que la música suene desde la primera carga. También en el laboratorio.

## 0.7.1
- **Grieta del Tiempo:** arreglado el fallo por el que, a partir de la sección 7, los objetos dejaban de funcionar (anillos, paneles, checkpoints) y no se podía terminar el nivel. El nivel salía del "mundo" de física del juego; ahora el escenario declara un mundo que lo cubre entero, como hace el escenario del Time Eater.
- **Taker** (Crisis City) un poco más alto: ya no queda medio hundido en el suelo (en Grieta y en el laboratorio).

## 0.7.0
**Grieta del Tiempo alargada a unos 5 minutos** (estimación: ~330 s, ~8,9 km; antes ~1,5 km y menos de 60 s). Pasa de 8 a 14 secciones:
1. Colina contaminada: más colinas, islotes y un 2D más largo.
2. Calle sobre las ruinas: plaza de ruinas con nubes que rebotan y una avenida de City Escape.
3. Mar en llamas: pasarela larga sobre el mar (la futura carrera sobre el agua) y costa en llamas.
4. **Autopista entre nubes** (nueva): Speed Highway sobre Sky Sanctuary, con riel y letreros en 2D.
5. Fábrica dentro de la torre: nave de Planet Wisp antes de la torre y bajada en 2D después.
6. **Tanque en la playa** (nueva): puentes rotos de Seaside Hill y un tanque de Chemical Plant (el futuro tramo bajo el agua).
7. Rascacielos invertido: segunda fachada con quickstep y andamios en 2D.
8. **Crisis al revés** (nueva): calles de Crisis City con lava y plataformas flotantes.
9. Persecución desincronizada: el doble de tejados y un segundo riel.
10. **Jardín de cristal** (nueva): Planet Wisp + Sky Sanctuary, con un 2D largo y un quickstep.
11. **Dentro del reloj** (nueva): un primer planeo, más corto y en otra dirección.
12. Caída de las 9 eras (igual).
13. **Eco del pasado** (nueva): la colina del principio, desteñida y con las curvas al revés.
14. Blanco: fragmentos en 2D y una avenida final antes de la meta.

Además:
- **Enemigos de las 9 zonas** (unos 50): Motora, Lander, Egg Robo, Spinner, GunHunter, Pawn de Seaside Hill, Taker, Egg Fighter y Pawn de Planet Wisp.
- **13 checkpoints**, uno al principio de cada sección.
- Nubes y plataformas giratorias de Sky Sanctuary como extras opcionales.
- **Laboratorio:** un enemigo de cada zona nueva, para saber cuál falla si alguno cierra el juego.

## 0.6.2
- **Laboratorio:** arreglado el cierre del juego al saltar en la nube de Sky Sanctuary (faltaba cargar las animaciones de Sonic de esa zona, `SonicSsz`).
- **Grieta del Tiempo:** cámara de planeo girada 135° para mirar hacia la salida del pozo, y transición más suave (2 s).

## 0.6.1
- **Grieta del Tiempo:** cámara de planeo que mira desde arriba durante la caída, para ver los escombros.
- **Grieta del Tiempo:** cuatro Egg Fighters de Rooftop Run en la sección 2 (dos antes de la calle y dos al aterrizar de las islas).
- **Laboratorio:** segundo experimento con objetos de Sky Sanctuary: una nube que hace rebotar (a 95 m) y una plataforma giratoria (a 120 m).

## 0.6.0
- **Nivel laboratorio** en el portal del rival **Shadow**: una pista recta de 170 m para probar cosas arriesgadas sin tocar Grieta del Tiempo.
- Primer experimento: dos **Egg Fighters de Rooftop Run** (a 45 m y 70 m del inicio). Para cargarlos, el escenario se añade al árbol de enemigos del juego.
- Si el laboratorio cierra el juego, basta con no entrar a ese portal; el resto del mod no cambia.

## 0.5.1
- El planeo termina más abajo, a unos 10 m del suelo.
- Segunda rampa con el mismo impulso con y sin boost (antes con boost se pasaba del resorte).
- Aro de impulso de prueba girado: ahora debe lanzar hacia la meta.

## 0.5.0
Grieta del Tiempo, fase B: las 8 secciones con más forma.
- **Cielo**: el de Perfect Chaos en lugar del fondo negro.
- **Costuras moradas** (franja y dos postes) en cada unión entre secciones.
- S1: acantilados de Green Hill, tuberías de Chemical Plant que cruzan sobre la pista, un tanque y charcos de Mega Mack.
- S2: fachadas de City Escape a ambos lados, rematadas con trozos de ruina de Sky Sanctuary; columnas y asfalto desprendido en las islas.
- S3: el mar alrededor de la pista, **manchas de lava que hacen daño**, pilares (uno ya sin color) y un tornado.
- S4: la pared de la torre sigue toda la escalera y lleva engranajes.
- S5: ventanas iluminadas, tanques y agua en la cascada.
- S6: casas vecinas y chimeneas en los tejados.
- S7: escombros repartidos para el planeo lento y anillos en espiral.
- S8: explanada blanca más ancha, columnas desteñidas, aguja más larga y el ojo del Time Eater como disco.
- Prueba: un aro de impulso (DashRing) cerca de la meta, para comprobar su orientación.

## 0.4.3
- Planeo más lento en el pozo (parámetros de Sonic propios del nivel): la caída dura unos 6 s en vez de menos de 3.
- Primera rampa con un poco más de impulso, para aterrizar encima de la isla.
- Meta más alta: ya no queda parcialmente bajo el suelo.

## 0.4.2
- Arreglo del cierre del juego al entrar en la caída de planeo: el escenario ahora carga las animaciones de planeo de Sonic (`SonicDiving`), que el juego solo cargaba en Chemical Plant, Speed Highway, Planet Wisp y el Egg Dragoon.
- Primera rampa (sección 2): más impulso y ángulo empinado. Segunda rampa (sección 3): más impulso.
- Meta de vuelta a su altura original (se mantiene en vertical).

## 0.4.1
Correcciones de Grieta del Tiempo tras la primera prueba:
- Rampas de salto giradas 180° (ahora lanzan hacia adelante) y meta en vertical.
- Paneles de impulso inclinados según la pendiente del suelo.
- Curvas sin paneles, más abiertas y con muro exterior de 3 m.
- Resorte del escalón (sección 5) y último resorte de la torre con más fuerza.
- Cambios a 2D y de vuelta a 3D lejos de los precipicios.
- Riel de grind visible bajo los pies de Sonic.
- Pozo final: la entrada es un agujero en una explanada, con un tejado largo antes para frenar, y se añade la zona de planeo (caída libre).

## 0.4.0
- **Grieta del Tiempo v0 (caja gris)** en el portal de Perfect Chaos (Acto 2, Sonic moderno): el recorrido completo de las 8 secciones del diseño con geometría simple (~1,4 km). Los bloques de colores marcan qué zona aporta cada pieza.
  1. Colina contaminada (3D + plataformas en 2D) · 2. Calle sobre las ruinas (quickstep cuesta abajo + rampa a islas flotantes) · 3. Mar en llamas (pista ancha en curva + rampa) · 4. Fábrica dentro de la torre (subida en 2D con resortes) · 5. Rascacielos invertido (bajada empinada + escalón con resorte) · 6. Persecución (tejados con huecos + riel de grind) · 7. Caída de las 9 eras (pozo de 110 m) · 8. Blanco (riel corto y meta).
- Solo objetos básicos (anillos, paneles de impulso, resortes, rampas, cambios a 2D/quickstep, meta). Enemigos y gimmicks de cada zona llegan en próximas versiones.

## 0.3.0
- Nivel de prueba moderno en el portal de **Perfect Chaos** (Acto 2, Sonic moderno): un camino recto de 130 m en 3D con dos paneles de impulso, anillos y la meta (GoalRing) a 100 m.
- El nivel de prueba del Death Egg Robot (Acto 1) se mantiene igual (probado: se puede completar, la meta y la puntuación funcionan).

## 0.2.0
- Nivel de prueba "solo un camino" en el portal del **Death Egg Robot** (Acto 1, Sonic clásico): un camino recto de 40 m con 5 anillos y la meta a 25 m del inicio.
- Es una prueba técnica de todo el proceso (Blender → Hedgehog Converter → Havok Converter → juego). El modo difícil del Death Egg Robot sigue siendo el jefe original.

## 0.1.2
- Las actualizaciones ahora se sirven desde la rama `hmm-update` (compatible con Hedge Mod Manager 7.15 y 8).

## 0.1.1
- Versión de prueba para verificar las actualizaciones desde Hedge Mod Manager.

## 0.1.0
- Reinicio del proyecto desde cero (el trabajo anterior está en `legacy/` del repositorio).
- Estructura base del mod y actualizaciones automáticas desde GitHub Releases.
