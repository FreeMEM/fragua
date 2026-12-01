# Fragua, capa 2: plan y bitácora

Rama `nodos` (worktree `.worktrees/nodos`). Diseño de partida: `docs/JUEGOS_DISENO.md` de Forja (secciones 1b y 7).
Fragua es el producto estrella junto a Forja (usuario, 2026-11-17): API cuidada y documentada en castellano e
inglés, ejemplos que luzcan, medidas en las máquinas de verdad y todo lo que el editor de escenas de Forja va a
necesitar (formato de escena, propiedades exportadas, plantilla de juego, ayuda y autocompletado).

## Decisiones de esta capa

1. **Un solo struct `Node` para todos los tipos.** Dash no deja bajar de una interfaz a su struct, así que si cada
   tipo fuera un struct distinto, `get_node("Jugador/Arma")` no daría acceso a sus campos. `Node` lleva lo común
   (nombre, hijos, padre `weak`, posición, grupos, señales) y un campo por tipo que solo se rellena en los nodos de
   ese tipo: `n.body`, `n.sprite`, `n.shape`, `n.area`, `n.map`, `n.camera`, `n.label`, `n.timer`, `n.audio`,
   `n.particles`. `get_node` devuelve un `Node` con todo a mano.
2. **Interfaces para el comportamiento:** `Script` (`_ready`, `_process`, `_physics_process`, `_signal`) es lo que
   cumple el código del usuario y también cada comportamiento listo. Un nodo tiene un script (`n.script`) y una
   lista de comportamientos (`n.behaviors`), como GameMaker y Construct.
3. **Señales sin funciones:** las lambdas de Dash no ven variables locales, así que `n.emit("hit", dato)` pone la
   señal en una cola y, una vez por fotograma, cada nodo conectado (`a.connect("hit", b)`) la recibe en
   `_signal(b, "hit", a, dato)`, en su script y en sus comportamientos.
4. **Paso fijo de 50 Hz** (60 en NTSC): `_physics_process` una vez por fotograma de vídeo; si el juego se retrasa,
   dos o tres veces antes de pintar.
5. **Coordenadas enteras en píxeles** para la posición; velocidades y restos en `Fixed` (16.16), en el cuerpo.
6. **Dibujo con rectángulos sucios:** la pantalla guarda un fondo (el mapa de tiles y el marcador). Cada cosa
   pintada apunta su rectángulo en el búfer donde se pintó, y al volver a ese búfer se repone el fondo solo ahí.
7. **Cámara por pantallazos.** Dash no tiene scroll de hardware, y repintar el mapa entero cuesta más de un
   fotograma. La cámara salta de pantalla en pantalla (como Rick Dangerous o Prince of Persia).
8. **Escenas, forma B:** un `.escena` (JSON) que Forja convierte en un `.dash` normal. Fragua define el formato y
   trae el conversor de referencia (`tools/escena.py`), que usan las pruebas y los ejemplos.
9. **Programar sin programar:** comportamientos listos con propiedades, propiedades exportadas descritas en
   `api/fragua.json` (tipo, valor por defecto, rango, ayuda en los dos idiomas) y eventos con acciones guardados en
   la escena, que el conversor pasa a código Dash legible.

## Fases y pasos (cada paso se comprueba)

### A. Árbol de nodos (hecho si pasa `tests/nodos.dash`)
- A1. `Node`: `add_child`, `remove_child`, `queue_free`, `get_node("a/b")`, `..`, `find`, grupos, ids.
- A2. El árbol (`tree`): `run(raiz)`, `_ready` de hijos antes que del padre, `_process(delta)`,
  `_physics_process` a paso fijo, `quit()`, `change_scene(raiz)` al acabar el fotograma.
- A3. Señales: `emit`, `connect`, `disconnect`, cola repartida una vez por fotograma.

### B. Dibujo
- B1. Sprite (BOB, imagen de Forja) y sprite de hardware (`hardware`), con rectángulos sucios por búfer.
- B2. AnimatedSprite: animaciones con nombre, fotogramas y velocidad; señal `animation_finished`.
- B3. TileMap: un `.fmap` del editor de mapas de Forja pintado en el fondo; capa de choques.
- B4. Camera: sigue a un nodo por pantallazos, con límites; los nodos `ui` no se mueven con ella.
- B5. Label: texto en el fondo (barato) o encima en cada fotograma; enlazado a una variable del juego.
- B6. Recorte: nada se pinta fuera de la pantalla (`bob_paste` no recorta).

### C. Física y choques
- C1. Shape: caja o círculo, hija de un Body o un Area.
- C2. Body cinemático: `move_and_slide()` con el mapa (sólido, plataforma de un sentido, escalera, daño y
  pendientes) y con otros cuerpos sólidos; `on_floor`, `on_wall`, `on_ceiling`; rebote.
- C3. Ayudas de movimiento: gravedad, aceleración hacia una velocidad, rozamiento, salto.
- C4. Area: `body_entered`, `body_exited`, `area_entered`; capas y máscaras de bits, como Godot.

### D. Tiempo, sonido y efectos
- D1. Timer (`timeout`), AudioPlayer (efecto en un canal; música MOD), partículas sencillas, tweens.

### E. Comportamientos listos (structs que cumplen `Script`)
Platformer, EightWay, Bullet, Follow, Patrol, BounceEdges, Wrap, DestroyOffscreen, Health, Pickup, Draggable,
Blink. Cada uno con sus propiedades exportadas en `api/fragua.json`.

### F. Escenas y eventos sin código
- F1. Formato `.escena` (JSON), con nodos, propiedades, scripts, comportamientos, escenas dentro de escenas y
  eventos con acciones. Documento: `docs/ESCENAS.md`.
- F2. `tools/escena.py`: `.escena` → `.dash` legible (lo que hará Forja). Instanciar varias veces.
- F3. Variables del juego (`game_add("score", 10)`) y acciones (`sumar`, `sonar`, `destruir`, `cambiar escena`...).

### G. Ejemplos, pruebas y medidas
- G1. Plataformas con `.fmap`, jugador, enemigos de una escena, monedas con señales, cámara y marcador.
- G2. Pong con nodos.
- G3. Pruebas en FS-UAE, A1200 y A500, con `./dash` y con `./dash --gcc`.
- G4. Medidas a velocidad real: nodos y sprites que caben a 50 Hz.

### H. Para Forja
- H1. `api/fragua.json`: funciones, nodos, propiedades exportadas, señales y comportamientos, con ayuda en
  castellano e inglés. `tools/gen_referencia.py` saca de ahí `docs/REFERENCIA.md` y `docs/REFERENCE.en.md`; de ahí
  también saldrán la ayuda y el autocompletado de Forja.
- H2. Plantilla de juego (`plantilla/`): escena principal, jugador y un nivel.
- H3. README en los dos idiomas.

### I. Las herramientas para hacer un juego de motos de lado, y el curso (pedido del usuario, 17 y 30/11)
Lo que pide el usuario no es solo el juego: son **las herramientas de Forja y Fragua para que cualquiera pueda
hacer un juego así**. El juego y el curso son la prueba de que las herramientas sirven. Juego original (nombre,
gráficos, sonidos y niveles propios) de una moto que corre de lado, hace caballitos y salta coches y autobuses, como
los de 8 bits de los 80; no una copia de Wheelie. Estética: pocos colores vivos que parezcan LEDs encendidos (brillo
sobre negro), píxel grueso, vista lateral limpia. Curso en castellano e inglés con todo el código y las imágenes.
Referencia de estilo del usuario (30/11, captura de Wheelie): fondo negro; el terreno y los rellenos son una rejilla
de puntos sueltos, cada punto como un LED encendido (punto vivo con un halo más tenue, separado de los vecinos por
negro); siluetas de la moto en blanco de contorno; marcador abajo con barras de color lisas y letras gruesas. Se
copia la idea de "pantalla de LEDs", no los dibujos ni el nombre.
La moto (30/11): hecha de líneas finas como en el Spectrum, pero que parezcan tubos de neón: trazo con el centro
casi blanco, el color vivo alrededor y un resplandor tenue por fuera. Fragua tendrá dibujo "neón" de líneas y
contornos (por código y como pincel en Sprites).
Los enemigos y obstáculos (30/11): igual que la moto, de líneas de neón, pero cada uno en otro color.

Orden (cada paso se comprueba en el emulador y deja algo usable):
- I1. **Dash, scroll de hardware**: desplazamiento fino (BPLCON1) y grueso (punteros de planos y módulo) de una
  pantalla más ancha que la visible, con el copper; `bob_paste` que recorte; pegar con máscara rápido (blitter
  programado o `asm`). Sin esto no hay scroll largo y suave en un A1200 sin RTG.
- I2. **Fragua, lo de un juego de vehículos** (hecho el 2026-12-01, rama `vehiculos`: ver la bitácora): `Camera2D` en modo scroll con I1; física de vehículo (marchas,
  aceleración, frenada, caballito con el ángulo de la moto, aterrizar bien o estrellarse según velocidad y ángulo),
  rampas y pendientes en el `TileMap`, obstáculos que se generan al avanzar, un rival que corre a la vez, sonido de
  motor con el tono según la velocidad, una paleta "LED" (pocos colores muy vivos sobre negro, cada uno con su tono
  tenue para el halo) y el relleno "de LEDs": pintar formas, tiles y textos como rejilla de puntos con halo (a mano en
  Sprites/Mapas y por código, `led_fill`/`led_text` o como se llame en la API).
- I3. **Forja, la extensión "Escenas"** según `forja/docs/ESCENAS_UX.md`, fases 0 a 4: el formato, árbol e
  inspector, la vista, recursos e instancias (sprites y mapas de las extensiones), y comportamientos. Con ella se
  hace el juego sin escribir código para lo básico.
- I4. **Mapas para niveles largos de lado** (lo de lado, hecho el 2026-12-01 en Forja, rama `mapas-moto`: ver la
  bitácora): un nivel muy ancho, cómodo de editar (desplazar, copiar tramos, marcar rampas y obstáculos); y luego
  tiles en rombo para el isométrico (decidido el 17/11; sin hacer).
- I5. **El juego, hecho con Forja** (hecho el 2026-12-01, rama `moto`: ver la bitácora): `examples/moto/` en Fragua,
  **Voltio**, montado con la extensión Escenas, los editores de sprites y mapas y el mínimo de código, con todas las
  imágenes y sonidos.
- I6. **El curso** (hecho el 2026-12-01, rama `curso`: ver la bitácora): [`docs/tutorial/moto.md`](tutorial/moto.md)
  y [`moto.en.md`](tutorial/moto.en.md), un capítulo por paso, con capturas de Forja, todo el código y las imágenes,
  desde proyecto nuevo hasta el juego terminado.

- I7. **Lo que le faltó a Forja para hacer la moto entera sin salir de ella** (pedido del usuario, 01/12): una
  extensión "Sonidos" (editor de efectos y de muestras 8SVX: generar con forma de onda, envolvente, tono que sube o
  baja y ruido, como el motor, el choque y el salto de Voltio; recortar, volumen, probar en Paula y guardar), y en
  Sprites girar y voltear un fotograma (girar N grados con vista previa, generar varios fotogramas girados de una
  vez, voltear en horizontal y vertical) para no dibujar a mano los 8 de la moto. Luego el curso de Voltio deja de
  decir "no se puede en Forja".

### I+. Después de la moto: un matamarcianos de lado de recreativa (pedido del usuario, 30/11)
La moto, sin complicarse mucho (lo dijo el usuario). Al acabarla, un matamarcianos de scroll lateral, al estilo de
R-Type pero ORIGINAL (nombre, naves, enemigos, niveles y música propios), muy espectacular y con aire de recreativa
(NeoGeo, Sega): armas láser enormes que ocupen mucha pantalla, explosiones grandes, jefes grandes, mucho color. Pide
a Fragua y Dash: scroll de parallax en varias capas (dual playfield y copper), muchos BOBs y sprites de hardware
multiplexados, rayos largos que se dibujan rápido (blitter de líneas y rellenos), partículas, temblor de pantalla y
destellos con el copper, y sonido con varios canales a la vez. Se hace con Forja y Fragua, como la moto.

Estilo (01/12, el usuario con capturas de un tráiler moderno de un matamarcianos como referencia; solo el nivel de
acabado, nada de sus dibujos): "los gráficos más elaborados", lo más cerca de eso que dé un Amiga. Fondos orgánicos y
biomecánicos con textura y volumen, no colores planos; naves y enemigos con sombreado metálico y luces, como
prerrenderizados; el rayo cargado enorme, con núcleo blanco, degradado cian y halo; explosiones de muchas chispas;
luces de colores en el escenario. AGA de 8 planos (256 colores) con paletas por franja del copper. Arte hecho: ver la
bitácora "arte de I+" (Plasma Requiem).

Dash con superpoderes (01/12, el usuario: "dale super poderes a dash, que para eso hacemos este juego. No olvides
el sonido"): todo lo que el juego pida al hardware va a Dash, rápido y sencillo de usar, no a rodeos en el juego.
Lo primero: la pantalla de scroll de 8 planos (lectura 4x de AGA) con el parallax por franjas. Sonido de
recreativa: música MOD (ProTracker) que convive con los efectos (la música cede canales a los efectos por
prioridad), efectos con volumen y tono, mezcla de más de 4 voces por software si cabe en un A1200, y las
herramientas para hacer la música y los efectos (Sonidos en Forja, I7).

Pasos (01/12: el usuario pide hacerlo ya, con su curso y, esta vez, vídeo para las redes sociales). Cada paso se
comprueba en el emulador (A1200 AGA, el mínimo de Fragua; los dos caminos de Dash) y deja algo usable:
- I+1. **Dash** (hecho el 2026-12-01, en main de Dash con el PR #236: ver la bitácora): dual playfield con scroll de cada campo por su lado y parallax por franjas con el copper (BPLCON1
  por línea); sprites de hardware multiplexados (reusar los 8 por franjas de pantalla, a 16 y a 64 píxeles en AGA);
  líneas y rellenos con el blitter para rayos largos; cambiar colores por línea y destellos con el copper; temblor de
  pantalla; sonido en los 4 canales a la vez con prioridades (que un disparo no corte una explosión).
- I+2. **Fragua**: capas de parallax en el árbol (`ParallaxLayer` o lo que encaje con Camera2D), la nave (8
  direcciones, disparo cargado, módulo que se acopla delante o detrás), rayos láser enormes como nodo (largo, grueso,
  que ondulan y rebotan, dibujados con el blitter), conjuntos de balas sin pedir memoria cada vez, partículas y
  explosiones grandes, oleadas de enemigos con trayectorias (`Path`, `Spawner` de la sección J), jefes de varias
  piezas con puntos débiles, temblor de cámara, destellos y mezcla de sonido por canales.
- I+3. **Forja**: lo que haga falta para montarlo sin salir de ella: el paso I7 (extensión Sonidos y girar o voltear
  fotogramas en Sprites), trayectorias de oleadas en Escenas (dibujar el camino sobre la vista), capas de parallax en
  Mapas, BOBs y sprites grandes en Sprites con paletas por franja.
- I+4. **El juego**: `examples/` en Fragua con nombre propio. Dos o tres fases cortas, cada una con su jefe; aire de
  recreativa: mucho color (paleta AGA), láseres que cruzan la pantalla, explosiones que la sacuden, marcador de
  recreativa, pantalla de título con demo y "INSERT COIN" o equivalente propio. Música propia (MOD).
- I+5. **El curso**: `docs/tutorial/<nombre>.md` y `.en.md`, como el de Voltio: un capítulo por paso, todo el código y
  las capturas de Forja.
- I+6. **El vídeo para redes**: grabado del emulador (Forja paso a paso y el juego), con voz o rótulos en castellano
  y en inglés, en horizontal (YouTube) y en vertical corto (Shorts, Reels, TikTok). Música distinta a la de vídeos
  anteriores. Se publica solo con el visto bueno del usuario.
- **Arte** (hecho el 2026-12-01, rama `arte-recreativa`: ver la bitácora): el juego se llama **Plasma Requiem** (lo eligió
  el usuario el 01/12 en lugar de "Ferrumbra"; no hay otro juego con ese nombre). Pantalla AGA de 320x256, 8 planos, 256 colores de 24 bits, repartidos así:

  | Colores | Para qué |
  |---------|----------|
  | 0 | transparente; el copper pinta en él el degradado del cielo, una línea cada vez |
  | 1-15 | marcador (franja de 16 líneas arriba, letra propia) |
  | 16-95 | cueva: techo, suelo y pared (tiles de 16x16) |
  | 96-127 | fondo lejano del parallax (su franja del copper, con sus punteros y su BPLCON1; se puede recargar por franjas) |
  | 128-191 | jugador: nave, módulo, rayo cargado y explosiones (BOBs) |
  | 192-239 | enemigos (BOBs); al llegar el jefe se carga aquí su paleta (no salen enemigos pequeños con él) |
  | 240-255 | sprites de hardware (banco 240 con BPLCON4): 4 parejas de 3 colores para balas, disparo, chispas y ácido |

  Un solo campo de 8 planos (sin dual playfield, que en AGA da 15+15 colores): el parallax va por franjas del copper.
  En las zonas abiertas el fondo lejano tiene su franja (líneas 80-175, a 1/4 de la velocidad) y el suelo cercano
  la suya; lo que queda entre las dos es color 0, el degradado. En la cueva la pared de detrás es parte del mapa.

### I++. Después del matamarcianos: plataformas y acción (pedido del usuario, 30/11)
Un juego ORIGINAL de acción y plataformas con el aspecto y el empaque de Turrican II (niveles grandes con scroll en
todas direcciones, armas potentes, mucho color) y la dinámica de Black Tiger (avanzar explorando, tiendas y mejoras de
armadura y arma, llaves, rescates, salas y caminos que se eligen). Nombre, personajes, niveles y música propios. Pide
a Fragua: scroll en 8 direcciones con mapas grandes, cámara que sigue con margen, inventario y tiendas, guardar la
partida, enemigos con varios comportamientos y paletas ricas (copper por líneas).

### J. Pedidos del diseño de UX de Forja (`docs/ESCENAS_UX.md`), aún por hacer
Comportamientos `GridMove`, `Spawner`, `Path`, `Scroller`, `IsoMove`, `Button`; señal al salir del árbol; clic
sobre un nodo; variable que cambia ("changed"); acciones de mover, poner velocidad, saltar, parar, meter en un
grupo, encender o apagar un comportamiento, sacudir la cámara; guardar y cargar la partida. Hechos ya: `Vehicle`,
`Sine`, `Shooter` (emite `shoot`; la bala la crea un evento con `spawn`).

### K. Para el 3D (MiniGL), más adelante
Los nombres dejan sitio: los nodos 2D llevan el sufijo `2D` (`Node2D`, `Body2D`, `Camera2D`...), el orden de dibujo
es `z_index` (no `z`, que queda para la tercera coordenada) y la proyección es de la escena (`"projection"`), así que
`Node3D`, `Body3D`, `Camera3D` y `"projection": "3d"` caben sin cambiar lo que hay.

## Medidas (2026-11-17, FS-UAE a velocidad real, `./dash --gcc`)

`bench/nodos.sh`: el trabajo de un fotograma (antes de esperar al barrido) con N sprites de 16x16 que rebotan
(Body2D con BounceEdges y un BOB) o con N nodos que solo piensan (un script con `process` y `physics_process`).

| | A1200 (68020 14 MHz, sin Fast) | A500 (68000 7 MHz) |
|---|---:|---:|
| Nada (el bucle, la entrada) | 2,1 ms | 5,5 ms |
| 1 sprite | 4,8 ms | 13,4 ms |
| 5 sprites | 17,2 ms | 53 ms |
| 10 sprites | 35,2 ms | 103 ms |
| 20 sprites | 69,7 ms | 200 ms |
| 10 nodos que piensan | 4,3 ms | 15,8 ms |
| 25 nodos | 7,8 ms | 40,8 ms |
| 50 nodos | 13,8 ms | 77 ms |
| 100 nodos | 36,7 ms | 150 ms |

Lo que cabe en un fotograma de 20 ms (50 Hz): **en A1200, unos 6 sprites BOB o unos 60 nodos que piensan; en
A500, 1 o 2 sprites o unos 10 nodos.** Con `set_frame_rate(25)`, el doble. Cada sprite cuesta unos 2 ms de dibujo
en A1200 (pegar con máscara 1,6 ms y reponer el fondo) y 5 ms en A500: es el sistema
(`BltMaskBitMapRastPort`), no Fragua. Los sprites de hardware no cuestan.

Ejemplos (A1200 real, `--gcc`): Pong con nodos, 13 ms por fotograma; plataformas a 25 por segundo, 39-46 ms por
fotograma con unos 10 sprites a la vista (pierde algún fotograma al cambiar de pantalla, que repinta el fondo).
Con `./dash`, el mismo Pong con nodos gasta 26 ms y plataformas 80.

## Lo que le falta a Dash (con precisión)

Lo nuevo (2026-12-01, del paso I5):
- **`screen_save_png` tarda unos 7 segundos** por una pantalla de 320 x 256 de 4 planos en un A1200 (FS-UAE; el
  juego mide 7,7 s en la imagen que la llama). Para el curso y los vídeos se sacan muchas: vendría bien comprimir
  poco (o nada: zlib nivel 0 o 1) o guardar en IFF ILBM, que no comprime. Caso: `examples/moto/shots.dash` con
  `ENV:VOLTIO_SHOTS "10 0 2500"`.
- **`./dash --gcc` no deja llamar a un método de lo que devuelve otra llamada** en una línea suelta:
  `n.get_node("Sparks").start()` da "no se esperaba `.` aquí" (`./dash` lo compila). Como `f()[0]`, que ya estaba
  apuntado. Las acciones `play`, `start`, `show`, `hide` y `destroy` con `target` de las escenas lo generaban: ahora
  `tools/escena.py` y `tools/escena.dash` lo pasan por una variable (`target = n.get_node(...)`). Caso mínimo:
  `struct A` con `func b() -> A` y `func c()`, y en `Main` `x = A()` y `x.b().c()`.
- Nada más del juego. Lo de abajo del paso I2 está hecho en Dash (PR #232 y #233:
  `scroll_bar`, `scroll_touch`, `bitmap_blit` con el blitter, `gfx_*` que recortan, mapas de hasta 1M celdas,
  objetos más allá de 32767 y `screen_save_png` de una pantalla de scroll); Fragua ya usa `scroll_bar` y
  `scroll_touch`.

Del paso I2 (hecho ya en Dash):
- **Un marcador fijo debajo de una pantalla de scroll.** Hoy el marcador va en el mismo bitmap que se desplaza, así
  que Fragua lo copia en cada imagen a donde está la ventana (`bitmap_blit` de 320 x 24 en 4 planos): 4,3 ms por
  imagen en un A1200 y 5 en un A500, más que pintar las dos motos. Lo de los juegos de siempre es partir la pantalla
  con el copper: en la línea del marcador, los punteros de los planos a otro bitmap y `BPLCON1` a 0. Por ejemplo
  `scroll_screen_open(320, 256, 672, 232, 4)` más `scroll_bar(bitmap, 24)`, o un parámetro con las líneas fijas.
  Caso mínimo: `examples/moto_base` (el `bitmap_blit` de `fragua_scroll_update`, en `src/world.dash`).
- **`bitmap_blit` a una pantalla de scroll es lento:** 2 ms por un bitmap de 56 x 56 en 4 planos en un A1200, lo
  mismo que `bob_paste` con máscara. Una copia sin máscara a un bitmap entrelazado, con el blitter programado (D = A,
  una pasada), debería costar la mitad o menos. Caso: `bitmap_create(1, 56, 56, 4)` y 100 veces
  `bitmap_blit(1, 0, 0, 56, 56, x, 30)` en una pantalla de `scroll_screen_open`.
- **Volver a pintar una columna del mapa de scroll:** para borrar lo que se pintó sin guardar el fondo (partículas,
  una imagen pintada dos veces), Fragua cambia una celda de la columna a otro valor y la devuelve
  (`tilemap_set` solo avisa si cambia). Vendría bien `scroll_touch(x, w)`.
- **`gfx_*` no recorta en un bitmap (grave):** dibujar fuera de un BOB escribe en otra memoria. Caso mínimo (los
  dos caminos, A1200): `bob_create(1, 16, 16, 4)`, `bitmap_draw_to(1)`, `gfx_line(0, 20, 15, 20)` y
  `gfx_circle(8, 30, 4)`: el Amiga se cuelga; lo mismo dentro de los bordes acaba bien. En `moto_base`, el autobús
  dibujado partido en dos filas de tiles salía con trozos de otros colores, hasta dibujarlo entero en una imagen y
  copiarlo. `led.dash` avisa; Dash debería recortar a los bordes del bitmap, como hace `bob_draw`.

Lo de antes. Hechos ya en Dash: el 1 (`bob_paste` programa el blitter), el 2 (`bob_paste` y `bob_draw` recortan) y el
3 (`scroll_screen_open`, `scroll_map`, `scroll_camera`). Por orden de lo que pesaba para Fragua:
1. **Pegar con máscara rápido** (lo que más cuesta): `bob_paste` usa `BltMaskBitMapRastPort`, varias pasadas del
   blitter por plano: 1,6 ms por 16x16 en A1200. Hace falta un `bob_paste` que programe el blitter él mismo
   (`OwnBlitter`, una pasada por plano con minterm 0xCA: A = máscara, B = imagen, C = D = destino) o, para hacerlo
   desde Fragua en `asm`, las direcciones: `bitmap_planes(id)` (los planos de un bitmap o BOB), `bob_mask(id)` (su
   máscara) y `screen_bitmap()` (el búfer escondido de la pantalla). Sin eso no se puede probar la parte caliente
   en `asm`: el ensamblador no ve los bitmaps.
2. **`bob_paste` sin recorte:** pintar fuera de la pantalla escribe en otra memoria (el Pong con nodos pintó
   bolas en el otro búfer). Fragua no pinta lo que no cabe entero; falta un `bob_paste` que recorte, para que los
   sprites entren por el borde.
3. **Scroll de hardware** (para el scroll suave y el tutorial de la moto): una pantalla con un bitmap más ancho que
   la vista y moverla (`screen_scroll(x, y)`, con `ScrollVPort` o con el copper: BPLxPT y BPLCON1), más pintar
   solo la columna de tiles que entra. Sin eso la cámara va por pantallazos.
4. **El camino directo (`./dash`) es mucho más lento que `--gcc`** en código con llamadas: `n.global_x()` 112 µs
   frente a 4, `tilemap_get` 40 µs frente a 2, un paso de física 3 ms frente a 1,7 (A1200, medido con
   `bench`): el mismo juego pierde el doble de fotogramas.
5. **El contador de referencias pesa:** guardar un objeto en una variable local (`b = n.body`) cuesta unos 25 µs
   en un A1200 sin Fast (retain y release). Fragua escribe sus partes calientes sin variables de objetos
   (`fragua_tree.bodies[i].body.solid`); un análisis que no cuente en esos casos lo haría solo.
6. Fallos encontrados (están arriba, en la bitácora): struct sin campos que cuelga al liberarse (**grave**);
   `x.close()` y campos `opened` en `--gcc`; métodos de interfaz con `_` en `./dash`; `step` como nombre en
   `./dash`; `const W` que choca con el runtime en `--gcc`; `f()[0]`; el error de interfaz con la línea de otro
   fichero en `./dash`.
7. **`Func` que devuelva un struct:** un comportamiento `Spawner` o `Shooter` no puede llamar a `scene_bala()`
   guardada en una variable (`Func` solo devuelve `Int`). Por eso `Shooter` emite una señal y un evento crea la
   bala.
8. `mouse_x`/`mouse_y` dan 0 sin ventana: `Draggable` necesita la posición del ratón en una pantalla propia sin
   ventana (sin probar).
9. **Mapas de más de 1024 columnas** (paso I4, 2026-12-01): `tilemap_create`, `tilemap_resize` y `tilemap_load`
   no pasan de 1024 celdas por lado. Para niveles de miles de columnas bastaría un tope de celdas (1024 x 1024 en
   total, por ejemplo) en vez de uno por lado; y la x de los objetos (`WORD` en `_DashMapObject` y en el trozo `OBJS`)
   no pasa de 32767 píxeles: 2047 columnas de 16.
10. `screen_save_png` de una pantalla de `scroll_screen_open` no saca la ventana que se ve (parece que el principio
   del bitmap; sin mirar a fondo): las capturas de un juego con scroll, del emulador.

## Bitácora

### 2026-12-01 (arte de I+, rama `arte-recreativa`)
- **Plasma Requiem**, el arte del matamarcianos, prerrenderizado como los juegos AGA de los 90 y pasado a píxel de Amiga
  con su paleta contada (reparto en la sección I+). En `examples/recreativa/arte/`: IFF ILBM de 8 planos (CMAP de
  256 con la paleta de la escena, FRJA de Forja con el ancho del fotograma y GRAB) y su PNG.
  - Nave de horquilla (`nave`, 56x26, 5 inclinaciones x 3 llamas; el 2026-12-01 sustituye a la primera, Alcotán, porque al usuario le parecía un avión), módulo **Lúa** (`modulo`, 28x28, 8 fotogramas
    girando), enemigos **Velo** (medusa, 32x32, 6), **Erizo** (mina, 32x32, 8) y **Larva** (48x28, 4), el grande
    **Galeón** (96x48, 2) y el jefe **la Matriz** (unos 160x128 por piezas: cuerpo, corazón con el ojo en 3
    fotogramas, dos mandíbulas cerrada y abierta, vértebra de tentáculo y garra; `jefe.txt` da dónde va cada una).
  - Rayo cargado en tres piezas de 4 fotogramas (`rayo_boca`, `rayo_cuerpo` que se repite cada 64 píxeles y
    `rayo_punta`): núcleo blanco, cian, halo azul tramado (transparencia de un píxel sí y otro no). Explosiones de
    64x64 (8 fotogramas, con onda de choque y chispas) y de 32x32 (6). Balas, disparo, chispas y ácido como sprites
    de hardware de 3 colores (`balas`).
  - Fase 1, "Entrañas de hierro": cueva de carne violeta con bultos, tubos de hierro que entran y salen, vetas de
    lava y botones de neón; pared de detrás oscura con tendones. `tiles_cueva` (238 tiles de 16x16: techo, pared,
    suelo y suelo de zona abierta, que casan cada 256 píxeles y la pared cada 128) con `cueva.fmap` y
    `abierto.fmap`; fondo lejano (agujas, arcos y una cúpula a contraluz) en `tiles_lejano` (57) y `lejano.fmap`.
  - Marcador (`marcador`, 320x16) con letra propia de 5x7 (y 5x14 para los puntos), barra de carga y vidas.
  - `paleta.txt`: los 256 colores (de la fase y con el jefe) y el color 0 del copper línea a línea.
  - Maquetas `maqueta_rayo`, `maqueta_explosion` y `maqueta_jefe` (320x256) y `hoja.png` con todas las piezas.
- **Cómo se rehace** (`tools/arte_recreativa/`): `blender -b --factory-startup -P
  tools/arte_recreativa/blender_piezas.py -- build/arte_recreativa/render` (modelos en Python, Cycles, unos 40 s;
  tras `--` se puede pedir solo una pieza: `nave`, `jefe`...) y `python3 tools/arte_recreativa/rehacer.py`
  (numpy y Pillow: reduce los render a píxel con máscara de 1 bit, saca cada paleta por k-medias en OKLab, cuantiza
  con trama ordenada suave, calcula los fondos y los efectos, trocea los tiles sin repetir y monta maquetas, hoja e
  IFF). Los colores de cada grupo salen de sus piezas: si se cambia un modelo, la paleta se rehace sola.
- Falta / ideas: la nave se lee bien pero es pequeña y poco original de silueta; el caparazón del jefe tiene un
  brillo blanco a la derecha; el fondo lejano es tenue; 238 tiles de cueva son unos 60 KB de chip (se puede bajar
  repitiendo tramos del techo y el suelo); faltan pantalla de título con el logo, la fase 2 y sus enemigos, y los
  fotogramas de daño del jefe. Sin probar aún en el emulador: necesita la pantalla de 8 planos con scroll (lo
  primero de I+2 en Dash).

### 2026-12-01 (paso I+1, en Dash, rama `recreativa`)
- **Fusionado** en main de Dash: PR #236 (b44e7c6). El juego se llama **Plasma Requiem**.
  - Pruebas sin emulador: 855 de 855.
  - `make -C dashc test`: todo bien.
  - `compile_all.sh`: 40 de 40.
  - En el emulador (A1200, A500 y A1200 con 3.2): recreativa 14 de 14, scroll 37 de 37, y de la m a la z 903 de 905. Los 2 fallos son de `test_math_fpu`, que ya fallaba.
  - `test_motor3d` agota el tiempo también en main y en la batería entera arrastra a las pruebas que van detrás.
- **Lo de Dash para el matamarcianos**, en los dos caminos (`./dash` y `./dash --gcc`), sobre la pantalla de scroll
  de I1 (`scroll_screen_open`, `scroll_camera`, `scroll_bar`...). Una lista del copper de Dash (dos: una corre mientras
  se escribe la otra en `screen_flip`) a la que salta la de graphics en la línea de encima de la pantalla; lleva
  también el marcador de `scroll_bar`.
  - Dos campos de juego: `scroll_back(bitmap)` (dual playfield; delante 3 planos como mucho, colores 0-7; detrás 3 o
    2, colores 8-15), `scroll_back_set(x, y)` y `scroll_strip(linea, x)` (parallax: hasta 16 franjas).
  - Copper: `scroll_raster(linea, color, 0xRRGGBB)` (hasta 64, exacto en AGA), `scroll_raster_clear()`,
    `scroll_flash(0xRRGGBB, nivel)` (0-255) y `scroll_shake(dx, dy)` (hasta 8 y 16; `scroll_camera` pinta también
    las columnas que enseña).
  - Sprites repartidos: `sprite_mux(ancho)` (los 7 libres; 16, o 32 y 64 en AGA), `sprite_shape(n, bob, fotograma)`
    (colores 1-3 = 17-19; Dash copia 17-19 a las otras parejas) y `sprite_put(n, x, y)` (false si no hay sprite libre
    a esa altura: dibujarla como BOB). En la pantalla de scroll los pone la lista del copper (puntero y posición en
    la línea de antes); en otra, cadenas con `ChangeExtSprite` (más lento).
  - Blitter programado por Dash: `blit_line`, `blit_rect` y `blit_beam(x1, y1, x2, y2, grueso, color)` (recto, un
    rectángulo; inclinado, relleno de áreas a trozos); color 0 borra.
  - `sound_fx(sonido, prioridad)`: canal libre o el de menos prioridad (un disparo no corta una explosión); sobre
    `music_play` toma un canal de la música mientras suena.
- **Ejemplo** `examples/recreativa.dash` de Dash: cueva de neón con scroll, cielo en tres franjas con degradado,
  36 balas de sprites, láser recto y diagonal con destello, temblor y sonido al explotar, marcador fijo.
- **Pruebas**: `tests/test_recreativa.dash` (mira las listas del copper por dentro), `test_recreativa_directo.dash`
  y `test_doc_recreativa.dash`; pasan en A1200 (3.1 y 3.2) y A500 por los dos caminos.
- **Medidas** (FS-UAE, A1200 sin Fast, `--gcc`; el directo igual): la lista del copper cuesta unos 1,4 ms por imagen
  más 0,07 ms por parte de sprite y 0,07 por cambio de color (36 balas y 28 colores: unos 6 ms). El ejemplo: el
  bucle en Dash 10-13 ms por imagen (las 36 `sprite_put` con sus listas, unos 6; los dos láseres y su borrado, 2,7) y
  pierde una imagen de cada cuatro (unas 40 por segundo). Un acceso a memoria de chip cuesta ahí ~1,5 µs: lo que más
  pesa es tocar memoria, no calcular.
- **Para el estilo nuevo (pantalla AGA de 8 planos, 256 colores)**: no cabe aún. `scroll_screen_open(..., 8)` no
  abre ni antes de este paso (I1 solo da hasta lo que graphics hace con lectura 1x); con 8 planos en lores hace falta
  la lectura 2x o 4x (FMODE), y entonces cambian los punteros, el desplazamiento fino (bits altos de BPLCON1) y la
  cuenta de E que usan `scroll_set`, el marcador y la lista de efectos. Lo primero de I+2 en Dash: scroll de 8 planos
  con FMODE 4x y franjas del propio campo (sin dual playfield); las paletas por franja ya van con `scroll_raster`
  (hasta el color 255, con los bancos de BPLCON3).
- Falta / ideas: sprites de 15 colores (parejas acopladas) en el multiplexado; el campo de detrás de 4 planos en AGA
  (los colores del de detrás desde el 16, con los de los sprites movidos); franjas también para el campo de
  delante; captura de pantalla (`screen_save_png`, `tools/amiga/shot.c`) no reconstruye dos campos ni sprites (las
  capturas, de Amiberry). En Amiberry se vio una imagen suelta sin marcador tras redibujarlo (en FS-UAE, vigilando
  las listas imagen a imagen, no sale); sin explicar.

### 2026-12-01 (paso I6, rama `curso`)
- **El curso de Voltio**, en castellano (`docs/tutorial/moto.md`) y en inglés (`docs/tutorial/moto.en.md`): 14
  capítulos, del cajón vacío al juego terminado (proyecto y ajustes del juego, la moto en Sprites, el tileset, el
  nivel en Mapas, la escena del nivel con Motorbike y la cámara, el rival, choques y vidas, el marcador, el sonido,
  título y fin, las tres etapas y la carrera, probar en el Amiga y el código entero). 34 imágenes en
  `docs/tutorial/img/moto/` (las mismas para los dos idiomas): 29 de Forja y 5 del juego. Enlazado desde los README.
- **Hecho de verdad en Forja:** las capturas las saca un usuario de prueba de Forja (`tests/curso_moto.sh` de Forja,
  rama `curso-moto`) que recorre Voltio con Sprites, Mapas y Escenas, hace `moto.forja`, hace el tileset en Mapas y
  juega con F5. El tileset hecho así es el `tiles.iff` del ejemplo, píxel a píxel.
- Lo que no se podía hacer en Forja y se arregló allí: cortar un dibujo grande en tiles ("Añadir una imagen..." en
  Mapas), escribir eventos (la página Event. de Escenas, en JSON; la hoja de eventos sigue pendiente) y las clases de
  objeto (Mapas guardaba "jugador" con Forja en castellano; ahora `player`, como Fragua). "Choques a la vez" ya no
  pone choques raros a un coche.
- Lo que el curso cuenta que no es de Forja: los sonidos (8SVX, de otro programa o de `tools/recursos.py`) y girar
  los 8 fotogramas de la moto, que se hace a mano con la piel de cebolla (los del ejemplo, `tools/recursos.py`).
- `examples/moto`: los seis dibujos de Sprites que forman el tileset (`car.iff`, `bus.iff`, `lamp.iff`, `logo.iff`,
  `gameover.iff`, `youwin.iff`, de `tools/recursos.py`), el proyecto `moto.forja` y la capa de choques de los mapas
  oculta, como la hace Mapas (Fragua no la pinta).
- El código del curso es el del ejemplo. Los `Main` de paso (capítulos 1, 5, 7 y 10) compilan con `./dash` y
  `./dash --gcc` con las escenas de ese momento.

### 2026-12-01 (paso I5, rama `moto`)
- **Voltio** (`examples/moto/`): una carrera de motos de lado contra un rival rojo, en tres etapas cortas (230, 300
  y 380 columnas), con rampas que lanzan sobre coches (amarillos), autobuses (rosas) y hoyos, colinas suaves y
  jorobas, caballitos que puntúan, tres vidas, choque y vuelta a la carretera más adelante, meta, "TOO SLOW" si llega
  antes el rival (que es más rápido en cada etapa), título con el rótulo de neón, fin de partida ("GAME OVER") y de
  juego ("YOU WIN"), récord, sonido de motor (el del jugador y el del rival, que suena más cerca) y efectos (choque,
  aterrizaje, salida y meta). Todo luces sobre negro: suelo y letras de LEDs, motos y vehículos de neón, cada uno de
  su color; el marcador abajo, quieto (`scroll_bar`), con los puntos y las vidas en letras de LEDs y dos barras lisas
  (velocidad, y el avance del jugador con una marca del rival).
- **Cómo se monta, como en Forja:** `juego.fragua` y `juego.dash` (los ajustes del juego de Escenas: pantalla de
  scroll y paleta LED); `tiles.iff` (los tiles de LEDs del "tileset de LEDs" de Mapas y, con el pincel de neón de
  Sprites, coche, autobús, farola y los rótulos del título, "GAME OVER" y "YOU WIN"); `player.iff` y `rival.iff` (8 fotogramas cada 10 grados); seis mapas
  `.fmap` con su capa de choques (rampas y cuestas de Fragua) y los objetos `player`, `rival` y `door` (la meta);
  nueve escenas (`player`, `rival`, `hud`, `level1-3`, `title`, `gameover`, `win`) y sus `.dash` generados por
  `tools/escena.py`. Los mapas hacen las motos con `spawn`; la escena del marcador es una instancia en cada nivel; los
  sonidos del jugador, sus puntos por aterrizar y su vida de menos son eventos sin código; las pantallas del final
  vuelven al título con un `Timer` y un evento. El código a mano, `voltio.dash`: cinco scripts cortos (Rider, Race,
  Hud, Title, EndScreen) y `Main`. `tools/recursos.py moto` hace otra vez las imágenes, mapas y sonidos como los
  dibujan las herramientas de Forja (como `tests/nivel_moto.py` y `moto_escena.py` de Forja).
- **Fragua:** el marcador de una pantalla de scroll va con `scroll_bar` de Dash: se copia a su bitmap solo cuando
  cambia (antes, 4,3 ms por imagen); si no se puede, como antes (`ENV:FRAGUA_NO_BAR` lo fuerza, para probar). Lo
  pintado sin guardar el fondo se borra con `scroll_touch`. `Label` con `led` (letras de LEDs de ese color, 2 x 2
  píxeles, 20 líneas). `motorbike_of(n)` (leer la velocidad, la marcha o el ángulo de la moto de un nodo desde un
  script) y la señal `"respawn"` (data: la x) para Motorbike. Un mapa cargado con solo cuestas suaves (7 a 10) cuenta
  como mapa con pendientes. Al cambiar de escena la cámara vuelve a 0, 0 (una escena sin `Camera2D`, como el título
  tras una partida, salía donde estaba la anterior). Las acciones de eventos con `target` van por una variable (lo de
  `--gcc` de arriba).
- Los choques echan chispas: un `Particles2D` en la escena de cada moto y la acción `start` en el evento `crashed`.
- **Pruebas:** `tests/todas.sh` lleva Voltio en modo demo (juega solo 1500 imágenes: título, etapas 1 y 2 y parte de
  la 3). Pasa en A1200 por los dos caminos; `tests/escena_amiga.sh` (la orden Escena del Amiga) también con las
  escenas de Voltio. Medidas a velocidad real (FS-UAE, A1200 sin Fast): 16-17 ms por imagen
  con `./dash` y con `--gcc` (física 5, dibujo 7-8); pierde imágenes al cambiar de escena (cargar el mapa: hasta 0,4 s)
  y alguna suelta. En A500 (`--gcc`, a 25 imágenes por segundo): 79 ms por imagen (física 40, dibujo 22): unas 12
  imágenes por segundo, juega pero lento; no se persiguió.
- Capturas: `shots.dash` (`ENV:VOLTIO_SHOTS`, `screen_save_png` desde el juego, un paso de física por imagen;
  `ENV:VOLTIO_FRAMES`, cuánto juega la demo). El vídeo y casi todas las capturas, con Amiberry en un Xvfb propio y `ffmpeg -f x11grab` (Amiberry escala 1,908: se recorta 611 x 489 desde 350, 271 y
  se vuelve a 320 x 256 con vecino más cercano).
- Falta: el curso (I6). Ideas sin hacer: el rival no salta con cabeza (va a su velocidad y se endereza), los coches no
  se mueven, no hay música.

### 2026-12-01 (paso I4, en Forja, rama `mapas-moto`)
- **Mapas** (`forja/docs/MAPAS_DISENO.md`, sección 10): niveles de hasta 1024 columnas (el tope de `tilemap_create`)
  con minimapa para ir de un sitio a otro, Alt + flechas, "Ancho x 2"; tramos de todas las capas con sus objetos:
  copiar, cortar, pegar, repetir a la derecha (Amiga-D), insertar y vaciar. La capa de choques tiene las rampas y
  cuestas de aquí (`TILE_SLOPE_*`, del 5 al 10, con la cuenta de `fragua_tile_h`); objetos coche, autobús y rival.
  "Tileset de LEDs": la paleta de `led_palette` y diez tiles por color, uno por tipo de choque, rellenos como
  `led_tile`; con él, pintar un tile pone su choque.
- **Sprites:** paleta LED y pinceles de neón (como `neon_line`: centro, color y halo) y de LEDs (como `led_dot`, en la
  rejilla de `led_grid(4, 1)`), también en el relleno.
- **Escenas:** Motorbike en "¿Qué quieres que haga?"; los ajustes del juego escriben `juego.dash` con
  `game_screen(title)` (pantalla de scroll y paleta LED) y adaptan `main.dash`. F5 juega en RTG una escena con un mapa
  de 600 columnas: la moto (Motorbike sin jugador) va sola y la cámara la sigue con el scroll de hardware.
- Sin hacer: los tiles en rombo para el isométrico.

### 2026-12-01 (paso I2, rama `vehiculos`)
- **Scroll de hardware en el árbol:** `open_scroll_screen(w, h, depth)` abre una pantalla de `scroll_screen_open`
  (bitmap de `w * 2 + 32`) con doble búfer. El primer `TileMap` se une con `scroll_map` y la cámara llama a
  `scroll_camera` en cada imagen; la `Camera2D` sigue píxel a píxel con `offset_x`/`offset_y` y `smooth`. Los sprites
  son BOBs con `bob_draw` (guardan lo que tapan) y `begin()` los quita al revés; lo que se pinta sin guardar
  (partículas, una imagen pintada dos veces en la misma imagen) se borra volviendo a pintar sus columnas del mapa. El
  marcador va debajo de la vista (nodos `ui`, `Label`, lo que se pinte con `background_start`) y se copia en cada
  imagen donde está la ventana. Solo en horizontal; el mapa en 0, 0.
- **El suelo columna a columna** (`src/physics.dash`): `ground_y`, `solid_at`, `tile_height`, las pendientes suaves
  `TILE_SLOPE_UP_LOW/HIGH` y `TILE_SLOPE_DOWN_HIGH/LOW` (7 a 10) y formas propias con `set_tile_shape` (11 a 31).
  `move_and_slide` sigue conociendo solo 5 y 6.
- **Mapas hechos por código** (`src/world.dash`): `new_tilemap_empty`, `map_set`, `map_stamp` (obstáculos que salen
  al avanzar; en la pantalla de scroll se ven al entrar).
- **`Motorbike`** (`src/behaviors.dash`): gas, freno y rozamiento, la cuesta frena y la bajada empuja, marchas
  solas, caballito que se equilibra en `balance` grados y se cae pasado `max_pitch`, despega solo de lo alto de las
  rampas, en el aire `up`/`down` giran la moto (si no, se va enderezando), aterriza bien o se estrella por ángulo
  (`land_angle`) o velocidad (`land_speed`), choca con un muro (deprisa) o se para (despacio), cae en un hoyo. Sin
  jugador mantiene `ai_speed` y se endereza en el aire: es el rival. Señales `took_off`, `landed`, `gear`,
  `crashed` (con el motivo) y `respawned`; `respawn(n, x)`. Sonido de motor: `engine_sound()` (una onda de 32
  muestras hecha aquí) en bucle, con `sound_period` según las vueltas.
- **Luces** (`src/led.dash`): `led_palette` (tres lápices por color: halo, encendido y centro casi blanco),
  `led_grid`, `led_dot`, `led_fill`, `led_poly`, `led_circle`, `led_tile` (la forma del tipo de choque),
  `led_text` (letra de 3 x 5 puntos), `neon_line`, `neon_lines`, `neon_box`, `neon_circle`, `rotate_points`.
- **`examples/moto_base/`**: carretera de 1000 tiles que se hace según avanzan las motos (llanos, colinas, rampas con
  coche o autobús detrás, joroba), la moto cian del jugador, el rival rojo, coches amarillos y autobuses rosas de
  neón, suelo de LEDs verdes y marcador con barra de velocidad, marcha y distancia al rival en LEDs. Demo
  (`FRAGUA_DEMO`): el jugador lo lleva un script que acelera, hace caballitos y baja el morro en el aire.
- **Pruebas:** `tests/vehiculos.dash` (suelo de cada tipo, la moto en llano, rampa, muro despacio y deprisa, caídas,
  caballito, `respawn`; píxeles de LEDs y neón) pasa en A1200 por los dos caminos; `tests/todas.sh` lo incluye, y
  también `moto_base`.
- **Medidas** (FS-UAE a velocidad real, `--gcc`, A1200 sin Fast): unos 16-18 ms por imagen con dos motos, la
  carretera y el marcador: física 2-5, dibujo 8-9 (scroll y columnas 2, marcador 4,3, dos BOBs de 48 x 48 unos 3,5).
  Pierde imágenes de vez en cuando. En A500, 45-73 ms por imagen aun con `set_frame_rate(25)` (el ejemplo lo pone en
  un 68000): unas 15 imágenes por segundo; lo que más pesa es la física de las dos motos y el marcador.
- `tests/todas.sh` con `A500=1`: 0 fallos (A1200 y A500, `./dash` y `./dash --gcc`).
- Vídeo: Amiberry en un Xvfb propio con `SDL_RENDER_DRIVER=software` y `ffmpeg -f x11grab` (FS-UAE en Xvfb salía
  negro; `--screenshot` en serie frena el juego).

### 2026-11-17 (resumen del día)
- Hecho: A (árbol, señales, grupos), B (sprites BOB y de hardware, animaciones, TileMap, cámara por pantallazos,
  Label, ColorRect, recorte), C (cajas y círculos, `move_and_slide` con sólidos, plataformas de un sentido y
  pendientes, cuerpos sólidos, áreas con capas), D (Timer, AudioPlayer, música, partículas, tweens), E (los doce
  comportamientos y `Vehicle`, `Sine`, `Shooter`), F (formato `.escena`, `tools/escena.py`, eventos con acciones),
  G (plataformas con escenas, Pong con nodos, isométrico; `tests/todas.sh`; medidas), H1 (`api/fragua.json` y la
  referencia en los dos idiomas), H3 (README).
- Isométrico de primera: `set_isometric`, mapa de rombos, orden por profundidad, `elevation`, choques en el plano.
- Rendimiento: nodos quietos lejos de la cámara (`set_active_margin`), áreas una vez por fotograma con cajas en
  caché, el mapa de choques en números del árbol, animaciones y entrada a petición, `set_frame_rate(25)` con la
  física a 50.
- Pruebas: `tests/todas.sh` pasa entero en A1200 por los dos caminos (rect, nodos, escenas, Pong, Pong con
  nodos, plataformas, isométrico) y en A500 por los dos (el Pong de la capa 1 con `--gcc`, tras quitar `const W`).
- H2 empezado: `plantilla/plataformas/` (escenas, recursos y un `main.dash` con los scripts). Faltan plantillas
  de otros géneros (cenital, matamarcianos, puzle, isométrico).
- Sin hacer: scroll suave (Dash), AnimationPlayer, luces, guardar partida, los
  comportamientos que pide la UX (J). Una rareza sin resolver: en 2 de unas 6 ejecuciones del isométrico la
  captura salió con basura (sin errores de `--memcheck` y el juego acaba bien); puede ser la captura (`shot.c`)
  con doble búfer o algo pintado fuera: hay que mirarlo.

### 2026-11-17
- Base escrita: `src/node.dash` (Node y sus datos por tipo, interfaz Script), `src/tree.dash` (árbol, grupos,
  señales, bucle), `src/world.dash` (mapas, cámara, etiquetas, dibujo), `src/physics.dash` (cajas, círculos,
  move_and_slide con mapa, plataformas, pendientes y cuerpos sólidos; áreas), `src/extras.dash` (acciones,
  variables del juego, sonido, partículas, tweens).
- Lo de Dash que salió:
  - `./dash --gcc`: `x.close()` dentro de un `if` o de una función da error de sintaxis (lo lee como el `Ventana.close` de las
    ventanas; `compiler/grammar.py`, regla `window_close: ID ".close"`). `./dash` lo compila bien.
  - `./dash`: un error de un struct que no cumple su interfaz sale con la línea de otro fichero (el último
    importado) en vez de la del struct.
  - `./dash --gcc`: un campo que empieza por "open" (`t.opened = true`) da "t is not a Window".
  - **Grave, los dos caminos:** liberar un objeto de un struct sin campos (`struct Oye: Script` con solo
    métodos) cuelga el Amiga. `struct _Dash_Oye {}` mide 0 y `_dash_obj_free` toma `t->size == 0` por un objeto
    de `_dash_rc_alloc` (el de tamaño guardado en un LONG delante de la cabecera): lee `h[-1]` y devuelve a la
    caché un bloque falso. Arreglo: dar tamaño 1 a los structs vacíos o marcar `_dash_any_type` de otra forma.
    Mientras, los scripts de Fragua necesitan al menos un campo. Caso mínimo: un struct vacío con interfaz,
    `a.script = Oye()` y `a.script = nil`.
  - `./dash`: los métodos de interfaz que empiezan por `_` (`_ready`) son privados del módulo: un struct de otro
    fichero no puede cumplir la interfaz ni llamarlos (`Scr no tiene el método _ready`). `--gcc` sí deja. Por eso
    los métodos de `Script` son `ready`, `process`, `physics_process` y `on_signal`, sin guion bajo.
  - `./dash`: `step` no vale como nombre de parámetro (lo toma por el `step` de `for`); `--gcc` sí lo deja.
  - Los builtins nuevos `image_load` y `screen_open` chocaban con la fase 1 de Fragua: ahora son `load_image` y
    `open_screen` (y, por coherencia, `new_image`, `new_clock`, `new_sprite`, `new_group`).
  - `./dash --gcc`: una `const` del programa llamada como una variable del runtime C (`const W = 320`, `const H`)
    sale como `#define W 320` y rompe el C del runtime (`_dash_tilemap_draw` usa `W` y `H`). El Pong con nodos
    usa `WORLD_W` y `WORLD_H`.
  - No se puede indexar lo que devuelve una llamada: `f()[0]` es error de sintaxis en los dos caminos.
