# Curso: un juego de motos con Forja y Fragua

Este curso hace paso a paso **Voltio**, el juego de motos de `examples/moto`, desde un cajón vacío hasta el juego
terminado. Los dibujos se hacen en Sprites, los niveles en Mapas y las escenas en Escenas, las tres extensiones de
Forja. El código que se escribe a mano son unas 400 líneas de Dash: cinco scripts cortos y `Main`.

Cada capítulo dice qué se hace en Forja, trae el código que toca y cuenta qué se ve al probar. Las capturas son de
Forja en un Amiga emulado (AmigaOS 3.2 con tarjeta gráfica) y del juego en un A1200.

[English](moto.en.md)

## Índice

0. [Qué vamos a hacer](#0-qué-vamos-a-hacer)
1. [El proyecto y los ajustes del juego](#1-el-proyecto-y-los-ajustes-del-juego)
2. [La moto, en Sprites](#2-la-moto-en-sprites)
3. [El tileset: LEDs y dibujos de neón](#3-el-tileset-leds-y-dibujos-de-neón)
4. [El nivel, en Mapas](#4-el-nivel-en-mapas)
5. [La escena del nivel: la moto y la cámara](#5-la-escena-del-nivel-la-moto-y-la-cámara)
6. [El rival](#6-el-rival)
7. [Choques, vidas y vuelta a la carretera](#7-choques-vidas-y-vuelta-a-la-carretera)
8. [El marcador](#8-el-marcador)
9. [Sonido](#9-sonido)
10. [Título y fin de partida](#10-título-y-fin-de-partida)
11. [Las tres etapas y la carrera](#11-las-tres-etapas-y-la-carrera)
12. [Probar en el Amiga](#12-probar-en-el-amiga)
13. [El código entero](#13-el-código-entero)

## 0. Qué vamos a hacer

Una carrera de motos vista de lado. Todo son luces sobre negro: el suelo y las letras son LEDs (puntos encendidos
con un halo), y las motos, los coches y los autobuses son tubos de neón, cada uno de su color.

![El título de Voltio](img/moto/juego_titulo.png)

Corres contra un rival rojo hasta la meta de cada etapa. Las rampas te lanzan por encima de coches, autobuses y
hoyos; hay que aterrizar con la moto recta o te estrellas. Los caballitos dan puntos. Hay tres etapas y tres vidas,
y el rival es un poco más rápido en cada etapa. Si llega antes que tú, pierdes una vida.

![Saltando un autobús](img/moto/juego_autobus.png)

Mandos: derecha acelera, izquierda frena, arriba (o el disparo) levanta la rueda de delante; en el aire, arriba y
abajo giran la moto. Esc vuelve al título.

Qué hace falta:

- **Forja** con sus extensiones Sprites, Mapas y Escenas, y la orden `Escena` de Fragua junto a Escenas (el paquete
  de Forja ya las trae).
- **Fragua** en el Amiga: el cajón `fragua` con `fragua.dash` y `src/`.
- **Dash** 2.18 o posterior. Forja compila con la orden `dash` del Amiga; en el PC, `./dash` y `./dash --gcc`.
- Un A1200 o un emulador. Los editores van más cómodos en una pantalla grande (tarjeta gráfica); el juego es para
  un A1200 sin más.

Lo que tendrá el cajón del juego al acabar:

| Fichero | Qué es | Dónde se hace |
|---|---|---|
| `moto.forja` | El proyecto | Forja |
| `juego.fragua`, `juego.dash` | Los ajustes del juego: pantalla de scroll y paleta LED | Escenas |
| `player.iff`, `rival.iff` | Las motos: 8 fotogramas de 48 x 48 | Sprites |
| `car.iff`, `bus.iff`, `lamp.iff`, `logo.iff`, `gameover.iff`, `youwin.iff` | Coche, autobús, farola y rótulos | Sprites |
| `tiles.iff` | El tileset: 50 tiles de LEDs y los dibujos de arriba cortados en tiles | Mapas |
| `level1.fmap` a `level3.fmap` | Las tres etapas | Mapas |
| `title.fmap`, `gameover.fmap`, `win.fmap` | Las pantallas del título y del final | Mapas |
| `player.escena`, `rival.escena`, `hud.escena`, `level1.escena` a `level3.escena`, `title.escena`, `gameover.escena`, `win.escena` | Las escenas (y su `.dash`, que escribe Escenas) | Escenas |
| `crash.8svx`, `land.8svx`, `start.8svx`, `finish.8svx` | Los efectos de sonido | Fuera de Forja (capítulo 9) |
| `voltio.dash` | Los scripts y `Main` | El editor de Forja |
| `shots.dash` | Capturas para este curso (no hace falta para jugar) | El editor de Forja |

## 1. El proyecto y los ajustes del juego

### El cajón y el primer programa

El juego va en `fragua/examples/moto`, como el ejemplo, y por eso importa Fragua con `import "../../fragua.dash"`.
Si lo pones en otro sitio, cambia esa ruta en `voltio.dash` y en `juego.dash`.

Haz el cajón `moto` desde el Workbench o con `MakeDir`. En Forja, Proyecto > Nuevo (Amiga-N), escribe esto y
guárdalo como `voltio.dash` en ese cajón:

```dash
import "../../fragua.dash"

Main
    s = open_screen(320, 256, 4, "Voltio")
    close_screen(s)
end
```

Ejecutar (Amiga-E) lo compila, abre una pantalla y la cierra. Aún no hace nada más.

> Proyecto > Nuevo proyecto... hace un cajón con una plantilla, pero ninguna usa Fragua. Por eso aquí se empieza con
> el cajón y el programa, y el proyecto se hace después.

### El proyecto

Con `voltio.dash` abierto, Proyecto > Propiedades del proyecto... Como el cajón no tiene proyecto, Forja pregunta si
hace `moto.forja`. Di que sí (Hacerlo). En la página General, el fichero principal ya es `voltio.dash`; pon el tipo
Juego y pulsa Guardar.

![Propiedades del proyecto](img/moto/proyecto_propiedades.png)

Desde ahora Compilar, Ejecutar y F5 de Escenas compilan `voltio.dash`, esté delante el fichero que esté.

### Los ajustes del juego

Voltio necesita dos cosas de la pantalla:

- **Scroll de hardware.** Cada etapa mide cientos de tiles de largo. La pantalla de scroll enseña 320 x 256 de un
  bitmap más ancho y la cámara lo mueve píxel a píxel. El marcador va debajo, quieto.
- **La paleta LED.** Negro y cinco colores (verde, cian, rojo, amarillo y rosa), cada uno en tres tonos: el halo, el
  encendido y el centro casi blanco. Con ella se pintan los LEDs y el neón.

Los ajustes están en Escenas, en el menú Juego, y se guardan en el cajón de una escena. Así que primero hace falta
una escena: en Forja, Amiga-B y elige Escena. Sale la ventana de Escenas con una escena vacía. Guárdala (Amiga-S)
como `level1.escena` en el cajón del juego; la llenaremos en el capítulo 5.

Ahora Juego > Ajustes del juego...: Pantalla, **Scroll de hardware**; Paleta, **LED**; Aceptar.

![Los ajustes del juego](img/moto/escenas_ajustes.png)

Escenas guarda los ajustes en `juego.fragua` y escribe `juego.dash`, con la función `game_screen`:

```dash
# Lo escribe el editor de escenas de Forja con los ajustes del juego (Juego > Ajustes del juego, que se guardan
# en juego.fragua). Se vuelve a escribir al cambiarlos: tus cambios aquí se pierden.

import "../../fragua.dash"

# La pantalla del juego: de scroll de hardware. Enseña 320 x 256 de un bitmap más ancho y la cámara la mueve
# píxel a píxel por el primer mapa (TileMap), tan largo como sea. El marcador va debajo de la vista.
func game_screen(title: String) -> Screen
    s = open_scroll_screen(320, 256, 4)
    if s == nil
        return nil
    end
    # la paleta LED: el 0 negro y tres tonos (halo, encendido y centro) de cada color
    led_palette([0x40FF40, 0x00C8FF, 0xFF3030, 0xFFD000, 0xFF40E0])
    set_view(0, 0, 320, 232)
    set_hud_color(0)
    return s
end
```

Y cambia `voltio.dash` en el editor de Forja (Amiga-Z lo deshace): importa `juego.dash` y abre la pantalla con
`game_screen`. El título sale del que tenía `open_screen`:

```dash
import "../../fragua.dash"
import "juego.dash"

Main
    s = game_screen("Voltio")
    close_screen(s)
end
```

Al ejecutarlo se abre la pantalla del juego, negra, y se cierra.

## 2. La moto, en Sprites

La moto es un BOB de 48 x 48 con 8 fotogramas. Cada fotograma es la moto girada 10 grados más, de 20 grados con el
morro abajo a 50 grados con el morro arriba. Fragua elige el fotograma según el ángulo de la moto (el
comportamiento Motorbike, capítulo 5).

En Forja, Amiga-B y elige BOB. En la página Tamaño de Sprites: ancho 48, alto 48 y 16 colores (4 planos). En la
página Dibujo, el botón **Paleta LED** pone la paleta de Fragua, y el pincel **Neón** (la tecla M cambia de pincel)
pinta con el lápiz, la línea y la caja un tubo de neón: centro casi blanco, el color y un halo tenue. El color que
elijas dice de qué color es el tubo: el cian, para el jugador.

![La moto en Sprites, con el pincel de neón](img/moto/sprites_moto.png)

Dibuja la moto recta: las dos ruedas (círculos de radio 5 con los ejes a 24 píxeles), el bastidor, la horquilla y
el manillar, y el piloto con su casco. La rueda de atrás va con su eje en 14, 31: Fragua pone la moto en el sitio
donde esa rueda toca el suelo, y la escena del capítulo 5 corre el dibujo -14, -36 para que cuadre.

Para los demás fotogramas: D duplica el fotograma, y con la piel de cebolla (O) se ve el de antes en tenue para
girar el dibujo encima. Las flechas van de un fotograma a otro. El orden es -20, -10, 0, 10, 20, 30, 40 y 50 grados:
el tercero es la moto recta.

![La piel de cebolla al girar la moto](img/moto/sprites_cebolla.png)

Guarda la moto como `player.iff`. El rival es la misma moto en rojo: guárdala otra vez como `rival.iff` y cambia el
color (con el relleno, o dibujándola de nuevo en rojo).

> Girar a mano ocho fotogramas lleva su rato. Los del ejemplo los hizo `tools/recursos.py moto` con los mismos
> trazos y el mismo pincel (la función `moto_fotograma`). Si lo prefieres, copia `player.iff` y `rival.iff` del
> ejemplo.

## 3. El tileset: LEDs y dibujos de neón

El nivel es un mapa de tiles de 16 x 16. Su tileset, `tiles.iff`, tiene dos partes:

- **50 tiles de LEDs**: diez por color, uno por cada tipo de choque (sólido, plataforma, escalera, daño, rampa que
  sube, rampa que baja y las cuatro medias cuestas). Son rejillas de LEDs con la forma de su choque.
- **Los dibujos de neón**, cortados en tiles: el coche, el autobús, la farola y los rótulos del título, de "GAME
  OVER" y de "YOU WIN".

### Los tiles de LEDs

En Forja, Amiga-B y elige Mapa. El mapa nuevo tiene tiles de 16; en la página Mapa, pon 14 de alto (el ancho se
alarga en el capítulo 4). En la página Mapa de Mapas, **Tileset de LEDs...** pide dónde guardarlo: `tiles.iff`, en el cajón del
juego. Hace los 50 tiles con la paleta LED, se los pone al mapa y le añade una capa de choques. Desde ahora, pintar
un tile de LEDs pone también su choque ("Choques a la vez", en la página Tiles).

![El tileset de LEDs recién hecho](img/moto/mapas_tileset_led.png)

### Los dibujos de neón

El coche, el autobús y los rótulos son más grandes que un tile. Se dibujan en Sprites como una imagen entera y Mapas
los corta en tiles:

| Fichero | Tamaño | Tiles | Color |
|---|---|---|---|
| `car.iff` | 48 x 16 | 3 | amarillo |
| `bus.iff` | 64 x 32 | 4 x 2 | rosa |
| `lamp.iff` | 16 x 48 | 1 x 3 | cian tenue y una luz amarilla |
| `logo.iff` | 288 x 48 | 18 x 3 | VOLTIO, una letra de cada color |
| `gameover.iff` | 288 x 48 | 18 x 3 | GAME OVER, en rojo |
| `youwin.iff` | 288 x 48 | 18 x 3 | YOU WIN, amarillo, verde y cian |

En Sprites, Amiga-B, BOB del tamaño de la tabla, Paleta LED y pincel Neón. El coche es una carrocería de líneas, la
raya de las ventanillas y dos ruedas:

![El coche en Sprites](img/moto/sprites_coche.png)

Y el rótulo del título, una letra de cada color:

![El rótulo VOLTIO en Sprites](img/moto/sprites_rotulo.png)

De vuelta en Mapas, página Mapa, **Añadir una imagen...** pide un dibujo, lo corta en tiles de 16 (de izquierda a
derecha y de arriba abajo) y los añade al final del tileset, que se guarda. Añádelos en el orden de la tabla: así
los números de los tiles son los del ejemplo (el coche, del 51 al 53; el autobús, del 54 al 61; la farola, del 62
al 64; los rótulos, desde el 65, el 119 y el 173).

![El coche, cortado en tiles](img/moto/mapas_anadir_imagen.png)

El dibujo entero queda copiado: con la herramienta Elegir (S), un clic en una celda y Amiga-V lo pega ahí. Los
tiles también se pintan de uno en uno con el lápiz.

> Los dibujos usan la misma paleta que el tileset (la paleta LED): Mapas copia los números de color tal cual.

Con los seis dibujos, el tileset tiene 226 tiles:

![El tileset entero](img/moto/mapas_tileset.png)

### Los choques de un dibujo

"Choques a la vez" pone el choque de los tiles de LEDs, pero no el de los dibujos: un coche puede ser un obstáculo y
un rótulo no. En la página Capas, elige la capa de choques y enséñala (el botón `oo` de su fila). Con ella elegida,
la página Tiles ofrece los tipos de choque en vez de los tiles: **Sólido**, y una caja (B) encima del coche. La capa de choques se ve como una trama de colores: el sólido, en rojo;
las rampas, con su forma.

![El coche, sólido en la capa de choques](img/moto/mapas_choques_coche.png)

## 4. El nivel, en Mapas

La etapa 1 mide 230 x 14 tiles. La carretera va en las filas 12 y 13 (la parte de arriba, en y = 192). Encima van
las rampas, los coches, las farolas y la meta.

![El nivel 1 en Mapas](img/moto/mapas_nivel.png)

Con un nivel largo ayudan estas cosas de Mapas:

- **Ancho x 2** (página Mapa) alarga el mapa; el ancho también se cambia con - y +.
- El **minimapa**, debajo de la vista, enseña el nivel entero: un clic lleva la vista ahí. Alt + flechas va al
  principio o al final; Mayúsculas + flechas, de pantalla en pantalla.
- **Tramos**: la herramienta Elegir (S) elige un trozo arrastrando. Amiga-C lo copia con todas sus capas y sus
  objetos, Amiga-D lo repite justo a la derecha (otra vez, otra copia), Amiga-I lo inserta corriendo el resto y
  Supr lo vacía.

Así se hace la etapa por trozos. Uno con 12 columnas de carretera, la rampa y un coche detrás; otro con una colina;
otro con un hoyo. Se copian y se repiten, y luego se cambian a mano.

![Un tramo elegido: carrerilla, rampa y coche](img/moto/mapas_tramo.png)

Las piezas, en tiles (la `c` es el color, 0 verde):

- **Carretera**: el tile 1 (sólido verde) en las filas 12 y 13. Una caja (B) lo pinta de una vez.
- **Rampa**: el tile 5 (rampa que sube) en la fila 11, encima de la carretera. La de los autobuses tiene dos
  columnas: un 5 en la fila 11 y, en la siguiente, un 5 en la fila 10 con un 1 debajo.
- **Colina**: medias cuestas, el 7 y el 8 para subir y el 9 y el 10 para bajar; con su cima de tile 1.
- **Joroba**: un 5, la cima de tile 1 y un 6.
- **Coche**: tres columnas de carretera y el coche pegado encima (fila 11), dos columnas después de la rampa; sus
  choques, sólidos. **Autobús**: igual, en las filas 10 y 11, tras una rampa de dos filas.
- **Hoyo**: columnas sin nada, tras una rampa.
- **Farolas**: el dibujo de 3 tiles en las filas 9 a 11, sin choque.
- **Meta**: dos columnas del tile 34 (el de daño amarillo, que parece una bandera de cuadros) en las filas 6 a 11.
  Pinta la meta con "Choques a la vez" apagado, o vacía después sus choques: es solo un dibujo.

Las rampas, cuestas y sólidos de la capa de choques son lo que Fragua usa para la física. Con la capa de choques a
la vista se ve qué es cada cosa:

![Los choques del nivel 1](img/moto/mapas_choques.png)

### Los objetos

En la página Objetos, un clic pone un objeto de la clase elegida: **jugador** en la columna 3, **rival** en la 6
(los dos en la fila 12, sobre la carretera) y **puerta** donde está la meta. El juego busca los objetos por su
clase. Mapas las enseña en castellano, pero las guarda en inglés, como la API de Fragua: `player`, `rival` y `door`.
Son los nombres que usan las escenas y el código.

![El objeto del jugador, elegido](img/moto/mapas_objetos.png)

La meta, al final de la etapa:

![La meta del nivel 1](img/moto/mapas_meta.png)

Guarda el mapa como `level1.fmap`. Las etapas 2 y 3 se hacen igual en el capítulo 11.

## 5. La escena del nivel: la moto y la cámara

Una escena es un árbol de nodos, como en Godot. Escenas la guarda en un `.escena` y la convierte en un `.dash` que la
monta: `level1.escena` da `level1.dash` con la función `scene_level1()`. Ese `.dash` no se edita: se cambia la
escena y Escenas lo escribe otra vez.

### La moto: player.escena

Una escena nueva (Amiga-B en Escenas). Su raíz es un Node2D: el sitio de la moto, donde su rueda de atrás toca el
suelo. Guárdala como `player.escena`: la raíz pasa a llamarse Player. En el inspector, página Prop.:

- `z_index` 2 (se pinta encima del rival).
- `groups`: `player`.

En Recursos, página Imág., elige `player.iff` y **Poner**: añade un Sprite2D con la moto. Llámalo Picture (F2) y en
el inspector pon `x` e `y` a 0 (un clic en el `*` de una fila vuelve al valor de fábrica) y `offset` a `-14 -36`.

![player.escena](img/moto/escenas_player.png)

Página Comp., **+ Comportamiento**, **Motorbike**. Motorbike es la moto entera: gas, freno, marchas solas, caballitos,
saltos desde lo alto de las rampas, aterrizajes y choques, y el fotograma según el ángulo. Lleva los mandos
("right", "left", "up") si `player` está marcado. Dos cambios:

- `wheelbase` 24: los ejes del dibujo están a 24 píxeles.
- `max_pitch` 55: un caballito de más de 55 grados se cae hacia atrás.

![Motorbike en el inspector](img/moto/escenas_motorbike.png)

### El nivel: level1.escena

Abre `level1.escena`. Su raíz se llama Level1; en el ejemplo, Level (F2 para renombrar). Dentro:

- **Road**: en Recursos, página Mapas, `level1.fmap` y Poner. Es un TileMap; pon `x` e `y` a 0. Su fila
  `spawn` (objetos del mapa) dice qué escena se pone en el sitio de cada objeto: escribe `{"player":
  "player.escena"}` (Return, el texto y Return).
- **Camera**: + Nodo, Camera2D. `target` (sigue a): escribe `Player`. Ese nodo no está en el árbol porque lo pone el
  mapa al cargar, en su objeto `player`. `limits`: `map` (los del primer mapa, ya puesto). `offset_x` 80: mira 80 píxeles
  por delante de la moto. `smooth` 4: recorre un cuarto del camino en cada imagen.

![El TileMap y sus objetos](img/moto/escenas_road.png)

![La cámara](img/moto/escenas_camara.png)

Escenas escribe esto con las dos escenas (lo que hará también con las demás):

```dash
# Generated by Fragua (tools/escena.py) from player.escena: edit the scene, not this file.

# The scene Player: a new tree each call
func scene_player() -> Node
    n1 = new_node2d("Player", 0, 0)
    n1.set_z_index(2)
    n1.add_to_group("player")
    b2 = Motorbike()
    b2.wheelbase = 24
    b2.max_pitch = 55
    n1.add_behavior(b2)
    n3 = new_sprite2d("Picture", image_cached("player.iff"), 0, 0)
    n3.sprite.ox = -14
    n3.sprite.oy = -36
    n1.add_child(n3)
    return n1
end
```

```dash
# Generated by Fragua (tools/escena.py) from level1.escena: edit the scene, not this file.

import "player.dash"

# The scene Level1: a new tree each call
func scene_level1() -> Node
    n1 = new_node("Level")
    n2 = new_tilemap("Road", "level1.fmap")
    if n2 == nil
        Print "Fragua: the map level1.fmap (or its tileset) does not load"
        return n1
    end
    n1.add_child(n2)
    for o in map_objects(n2, "player")
        s = scene_player()
        s.set_pos(map_object_x(n2, o), map_object_y(n2, o))
        n1.add_child(s)
    end
    n3 = new_camera2d("Camera")
    n3.camera.offset_x = 80
    n3.camera.smooth = 4
    n1.add_child(n3)
    n3.camera.target = n1.get_node("Player")
    if fragua_first_map(n1) != nil
        n3.camera.limit_w = map_pixel_width(fragua_first_map(n1))
        n3.camera.limit_h = map_pixel_height(fragua_first_map(n1))
    end
    return n1
end
```

En el ejemplo, las dos escenas tienen más cosas, que llegan en los capítulos que vienen: el script `Rider`, las
chispas y los eventos de la moto; el rival y el marcador del nivel, y su script `Race`.

### Probar

`Main`, de momento, juega la etapa 1:

```dash
import "../../fragua.dash"
import "juego.dash"
import "level1.dash"

Main
    s = game_screen("Voltio")
    run(scene_level1())
    close_screen(s)
end
```

F5 en Escenas guarda las escenas, las pasa a Dash y le pide a Forja que compile y ejecute. La moto sale de la
columna 3, con la cámara detrás, y salta la primera rampa. Para salir, el botón Parar de Forja (Esc llega en el
capítulo 10).

## 6. El rival

El rival es otra moto, sin jugador: Motorbike sin `player` mantiene una velocidad (`ai_speed`) y se endereza sola en
el aire.

Guarda `player.escena` como `rival.escena` (Escena > Guardar como...) y cambia:

- La raíz: Rival, `z_index` 1, `groups` `rival`.
- Picture: `image` `rival.iff`.
- Motorbike: `player` sin marcar, `ai_speed` 3.4.

![Motorbike del rival](img/moto/escenas_rival.png)

En `level1.escena`, la fila `spawn` del mapa pasa a ser `{"player": "player.escena", "rival":
"rival.escena"}`. El mapa pone una moto roja en el objeto `rival`.

![La escena del nivel](img/moto/escenas_nivel.png)

Al probar, las dos motos salen a la vez y el rival tira por delante. Aún no hay ganador: eso es el capítulo 11.

## 7. Choques, vidas y vuelta a la carretera

Motorbike avisa con señales: `took_off` (despegó), `landed` (aterrizó bien), `gear` (cambió de marcha), `crashed`
(se estrelló, con el motivo) y `respawned` (volvió a la carretera). Las señales se atienden con **eventos**, sin
código, o en un script.

### Las chispas

En `player.escena`, + Nodo, **Particles2D**, llamado Sparks: `x` 12, `y` -10, `amount` 14, `pen` 6 (el centro
cian), `lifetime` 30, `speed` 40, `gravity` 3, `size` 2 y `one_shot` marcado. Igual en `rival.escena`, con `pen` 9
(el centro rojo).

### Los eventos

Página Event. de la raíz de `player.escena`. **+ Evento** abre una fila para escribir el evento en JSON: la señal y
sus acciones. Return lo pone; una fila de evento vaciada lo quita.

![Escribiendo un evento](img/moto/escenas_evento_nuevo.png)

> La hoja de eventos con listas para elegir llegará más adelante. Hoy se escriben así, y Escenas comprueba que cada
> acción existe: si no, dice cuáles hay (`add`, `set`, `sound`, `music`, `destroy`, `emit`, `damage`, `spawn`,
> `play`, `start`, `show`, `hide`, `change_scene`, `quit`, `code`).

La moto del jugador lleva dos:

```json
{"signal": "crashed", "actions": [{"do": "start", "target": "Sparks"}, {"do": "add", "var": "lives", "value": -1}]}
```

```json
{"signal": "landed", "actions": [{"do": "add", "var": "score", "value": 50}]}
```

Al estrellarse suelta las chispas y quita una vida; al aterrizar bien suma 50 puntos. `lives` y `score` son
**variables del juego** (`game_add`, `game_get`, `game_set`): el marcador las enseña sin más. El rival solo lleva el
de las chispas.

### Rider: volver a la carretera

Una moto estrellada se queda quieta hasta que alguien llama a `respawn`. Eso, los puntos de los caballitos y una moto
atascada contra un coche (que no puede subirlo) son cosa de un script, `Rider`, para las dos motos. En la página
Script de la raíz de `player.escena` y de `rival.escena`, escribe `Rider`.

Un script es un struct de Dash con la interfaz `Script`: `ready` al entrar en el árbol, `process` en cada imagen,
`physics_process` en cada paso de física (50 por segundo) y `on_signal` con cada señal. Los cuatro, aunque estén
vacíos.

Arriba de `voltio.dash`, tras los `import`, van las constantes y variables que usan los scripts (este es el bloque
entero; algunas se usan en los capítulos que vienen):

```dash
const ROAD_Y = 192                # the top of the road (row 12 of the maps)
const STAGES = 3

# the LED colours of led_palette (juego.dash), three pens each
const GREEN = 0
const CYAN = 1
const RED = 2
const YELLOW = 3
const PINK = 4

var demo: Bool = false
var crashes: Int = 0              # the player's, for the demo's line
var race_finish: Int = 1          # the finish line's x in this stage (Race), for the bar
var message: String = ""          # what the bar says instead of its gauges (say)
var message_time: Int = 0
```

`safe_x` busca dónde volver: el primer sitio tras la moto con cuatro columnas de carretera llana (sin coche, rampa,
colina ni hoyo). `ground_y` de Fragua da la altura del suelo en una x:

```dash
# Where a bike comes back after a crash: the first place after x with four columns of road (not a car, a ramp,
# a hill or a hole)
func safe_x(x: Int) -> Int
    c = x / 16 + 2
    while c < x / 16 + 300
        if ground_y(c * 16 + 8, 0) == ROAD_Y and ground_y(c * 16 + 24, 0) == ROAD_Y and ground_y(c * 16 + 40, 0) == ROAD_Y and ground_y(c * 16 + 56, 0) == ROAD_Y
            return c * 16 + 8
        end
        c = c + 1
    end
    return x
end
```

Y `Rider`:

```dash
# A rider (player.escena and rival.escena): after a crash it blinks for a second and comes back on the road
# further on. The player's wheelies score; a bike stuck against a car (too slow to climb it) crashes.
struct Rider: Script
    wait: Int = 0                 # frames until it comes back
    wheelie: Int = 0              # steps on the back wheel
    stuck: Int = 0                # steps standing still
    steps: Int = 0                # (the demo's clock)

    func ready(n: Node)
        n.always_active = true    # (the rival goes on also far from the camera)
    end

    func process(n: Node, delta: Int)
        if self.wait > 0
            self.wait = self.wait - delta
            n.visible = (self.wait / 4) % 2 == 0
            if self.wait <= 0
                n.visible = true
                send_signal(n, "respawn", n, safe_x(n.x))
                b = motorbike_of(n)
                b.speed = Fixed(2)
            end
        end
    end

    func physics_process(n: Node)
        b = motorbike_of(n)
        if b == nil or b.crashed
            return
        end
        player = n.is_in_group("player")
        if player and demo
            # the demo's hands: gas, a wheelie now and then, the nose down in the air
            self.steps = self.steps + 1
            t = self.steps
            action_force("right", true)
            action_force("up", b.on_ground and t % 200 > 120 and t % 200 < 150)
            action_force("down", not b.on_ground and b.pitch > Fixed(8))
        end
        if player and b.on_ground and b.pitch > Fixed(12)
            self.wheelie = self.wheelie + 1
            if self.wheelie % 10 == 0
                game_add("score", 10)
            end
        end
        if b.on_ground and b.speed < Fixed(0.2) and (action_pressed("right") or not player)
            self.stuck = self.stuck + 1
            if self.stuck > 50
                self.stuck = 0
                b.crash(n, CRASH_WALL)
            end
        else
            self.stuck = 0
        end
    end

    func on_signal(n: Node, name: String, from: Node, data: Int)
        if name == "crashed"
            self.wait = 50
            if n.is_in_group("player")
                crashes = crashes + 1
            end
        end
    end
end
```

- `crashed` pone 50 imágenes (un segundo) de espera; mientras, la moto parpadea.
- Acabada la espera, la señal `respawn` la vuelve a poner en la carretera, en `safe_x`, con algo de velocidad.
  `motorbike_of(n)` da el Motorbike de un nodo, para leer y cambiar su velocidad, su ángulo (`pitch`) o si toca el
  suelo (`on_ground`).
- Cada 10 pasos sobre la rueda de atrás con más de 12 grados, 10 puntos.
- Un segundo parada contra algo, con el gas, cuenta como choque contra un muro.
- Lo de `demo` es el modo que juega solo (capítulo 12).

Con el `Main` del capítulo 5 y tres vidas al empezar, el juego compila ya con estos cambios:

```dash
import "../../fragua.dash"
import "juego.dash"
import "level1.dash"

# ... (las constantes y variables, safe_x y Rider, como arriba)

Main
    s = game_screen("Voltio")
    game_set("lives", 3)
    run(scene_level1())
    close_screen(s)
end
```

Al probar: si aterrizas torcido, chispas, la moto parpadea y vuelve más adelante.

![Un choque](img/moto/juego_choque.png)

## 8. El marcador

El marcador va debajo de la vista: la pantalla de scroll enseña el mapa en las 232 líneas de arriba (`set_view`, en
`juego.dash`) y las 24 de abajo se quedan quietas. Fragua pinta ahí los nodos de la interfaz.

### hud.escena

Escena nueva, `hud.escena`, con la raíz Hud (un Node basta). Dentro, dos **Label**:

- Score: `x` 4, `y` 235, `bind` `score` (enseña esa variable del juego) y `led` 3 (letras de LEDs amarillas).
- Lives: `x` 304, `y` 235, `bind` `lives`, `led` 1 (cian).

![El marcador en Escenas](img/moto/escenas_hud.png)

En `level1.escena`, el botón **Escena** (debajo del árbol) pone otra escena dentro: `hud.escena`. Es una instancia
llamada Hud.

### El script Hud

La raíz de `hud.escena` lleva el script `Hud`. Pinta lo que no son textos: una motito de neón delante de las vidas y,
en medio, dos barras lisas (la velocidad, y lo que lleva recorrido el jugador con una marca roja para el rival) o un
mensaje en letras de LEDs grandes (`say`):

```dash
# The score bar (hud.escena): its labels show the score and the lives; this draws the bike before the lives and,
# in the middle, a message (say) or two plain bars: the speed and how far the player (and the rival) are
const BAR_X = 100
const BAR_W = 144

struct Hud: Script
    version: Int = -1             # the background it painted on (fragua_tree.bg_version)
    shown: String = "?"
    speed: Int = -1
    went: Int = -1
    rival_went: Int = -1
    player: Node = nil
    rival: Node = nil

    func ready(n: Node)
    end

    func process(n: Node, delta: Int)
        s = fragua_screen
        if self.version != fragua_tree.bg_version
            # the background was drawn again: what does not change
            self.version = fragua_tree.bg_version
            self.shown = "?"
            s.background_start()
            neon_circle(266, 247, 3, CYAN)
            neon_circle(288, 247, 3, CYAN)
            neon_lines([266, 247, 274, 241, 284, 241, 288, 247], CYAN, false)
            neon_lines([274, 241, 279, 236, 284, 238], CYAN, false)
            s.background_end()
        end
        if message_time > 0
            message_time = message_time - delta
            if message_time <= 0
                message = ""
            end
        end
        if message != self.shown
            self.shown = message
            self.speed = -1
            self.went = -1
            s.background_start()
            gfx_pen(0)
            gfx_rect(BAR_X - 2, 233, BAR_X + BAR_W + 1, 255)
            if message != ""
                led_grid(4, 2)                # (big LEDs, like the labels')
                led_text(BAR_X + (BAR_W - led_text_width(message)) / 2, 235, message, PINK)
                led_grid(4, 1)
            end
            s.background_end()
        end
        if message != "" or fragua_tree.frames % 4 != 0
            return
        end
        if self.player == nil
            self.player = get_tree_root().get_node("Player")
            self.rival = get_tree_root().get_node("Rival")
        end
        b = motorbike_of(self.player)
        speed = Int(b.speed * BAR_W / b.top_speed)
        went = self.player.x * BAR_W / race_finish
        rival_went = self.rival.x * BAR_W / race_finish
        if went > BAR_W
            went = BAR_W
        end
        if rival_went > BAR_W - 2
            rival_went = BAR_W - 2
        end
        if speed != self.speed or went != self.went or rival_went != self.rival_went
            s.background_start()
            if speed != self.speed
                self.speed = speed
                gfx_pen(led_pen(YELLOW, LED_HALO))
                gfx_rect(BAR_X, 237, BAR_X + BAR_W - 1, 242)
                if speed > 0
                    gfx_pen(led_pen(YELLOW, LED_LIT))
                    gfx_rect(BAR_X, 237, BAR_X + speed - 1, 242)
                end
            end
            self.went = went
            self.rival_went = rival_went
            gfx_pen(led_pen(PINK, LED_HALO))
            gfx_rect(BAR_X, 247, BAR_X + BAR_W - 1, 252)
            if went > 0
                gfx_pen(led_pen(PINK, LED_LIT))
                gfx_rect(BAR_X, 247, BAR_X + went - 1, 252)
            end
            gfx_pen(led_pen(RED, LED_CORE))
            gfx_rect(BAR_X + rival_went, 245, BAR_X + rival_went + 1, 254)
            s.background_end()
        end
    end

    func physics_process(n: Node)
    end

    func on_signal(n: Node, name: String, from: Node, data: Int)
    end
end
```

- `background_start` y `background_end` pintan en el fondo de la pantalla, que se guarda: se pinta una vez y no hay
  que repintarlo en cada imagen. `fragua_tree.bg_version` cambia cuando el fondo se pinta de nuevo (otra escena).
- Las barras solo se pintan si han cambiado, y una imagen de cada cuatro: es lo que más cuesta del marcador.
- `led_pen(color, tono)` da el lápiz de un color LED: `LED_HALO`, `LED_LIT` o `LED_CORE`.

Al probar: los puntos abajo a la izquierda y las vidas abajo a la derecha, en LEDs, y las barras en medio.

## 9. Sonido

Forja no tiene editor de sonido. Los efectos son ficheros 8SVX: hazlos con tu programa de sonido del Amiga, o copia
los del ejemplo (los hizo `tools/recursos.py moto`). En Escenas se ven en Recursos, página Son.:

![Los sonidos del cajón](img/moto/escenas_sonidos.png)

| Fichero | Cuándo |
|---|---|
| `crash.8svx` | La moto del jugador se estrella |
| `land.8svx` | Aterriza bien |
| `start.8svx` | Empieza una etapa (el script `Race`) |
| `finish.8svx` | El jugador llega a la meta (`Race`) |

En los eventos de `player.escena`, una acción `sound` en cada uno:

```json
{"signal": "crashed", "actions": [{"do": "start", "target": "Sparks"}, {"do": "sound", "file": "crash.8svx"}, {"do": "add", "var": "lives", "value": -1}]}
```

```json
{"signal": "landed", "actions": [{"do": "sound", "file": "land.8svx"}, {"do": "add", "var": "score", "value": 50}]}
```

![Los eventos del jugador](img/moto/escenas_eventos.png)

### El motor

Motorbike hace el ruido del motor: una onda corta en bucle, más aguda cuanto más deprisa giran las vueltas. Sus
propiedades:

- `engine`: el canal de sonido (0 a 3); -1, sin motor. El jugador, el 0; el rival, el 1.
- `engine_volume`: 44 el jugador y 24 el rival.

El script `Race` (capítulo 11) sube el volumen del canal 1 cuando el rival está cerca: así se oye que te alcanza.

Así queda la moto del jugador; Escenas escribe con ella el `player.dash` de abajo:

```json
{
  "fragua": 1,
  "name": "Player",
  "root": {
    "type": "Node2D",
    "name": "Player",
    "props": {
      "z_index": 2
    },
    "groups": [
      "player"
    ],
    "script": "Rider",
    "behaviors": [
      {
        "type": "Motorbike",
        "props": {
          "wheelbase": 24,
          "max_pitch": 55,
          "engine": 0,
          "engine_volume": 44
        }
      }
    ],
    "events": [
      {
        "signal": "crashed",
        "actions": [
          {
            "do": "start",
            "target": "Sparks"
          },
          {
            "do": "sound",
            "file": "crash.8svx"
          },
          {
            "do": "add",
            "var": "lives",
            "value": -1
          }
        ]
      },
      {
        "signal": "landed",
        "actions": [
          {
            "do": "sound",
            "file": "land.8svx"
          },
          {
            "do": "add",
            "var": "score",
            "value": 50
          }
        ]
      }
    ],
    "children": [
      {
        "type": "Sprite2D",
        "name": "Picture",
        "props": {
          "image": "player.iff",
          "offset": [
            -14,
            -36
          ]
        }
      },
      {
        "type": "Particles2D",
        "name": "Sparks",
        "props": {
          "x": 12,
          "y": -10,
          "amount": 14,
          "pen": 6,
          "lifetime": 30,
          "speed": 40,
          "gravity": 3,
          "size": 2,
          "one_shot": true
        }
      }
    ]
  }
}
```

```dash
# Generated by Fragua (tools/escena.py) from player.escena: edit the scene, not this file.

# The events of Player in the scene Player
struct PlayerEvents: Script
    fired: Int = 0                # events that happened

    func ready(n: Node)
    end

    func process(n: Node, delta: Int)
    end

    func physics_process(n: Node)
    end

    func on_signal(n: Node, name: String, from: Node, data: Int)
        other = node_by_id(data)
        if name == "crashed"
            target = n.get_node("Sparks")
            target.start()
            play_sound("crash.8svx")
            game_add("lives", -1)
            self.fired = self.fired + 1
        end
        if name == "landed"
            play_sound("land.8svx")
            game_add("score", 50)
            self.fired = self.fired + 1
        end
    end
end

# The scene Player: a new tree each call
func scene_player() -> Node
    n1 = new_node2d("Player", 0, 0)
    n1.set_z_index(2)
    n1.add_to_group("player")
    n1.script = Rider()
    b2 = Motorbike()
    b2.wheelbase = 24
    b2.max_pitch = 55
    b2.engine = 0
    b2.engine_volume = 44
    n1.add_behavior(b2)
    n1.add_behavior(PlayerEvents())
    n3 = new_sprite2d("Picture", image_cached("player.iff"), 0, 0)
    n3.sprite.ox = -14
    n3.sprite.oy = -36
    n1.add_child(n3)
    n4 = new_particles2d("Sparks", 12, -10, 14, 6)
    n4.particles.lifetime = 30
    n4.particles.speed = 40
    n4.particles.gravity = 3
    n4.particles.size = 2
    n4.particles.one_shot = true
    n1.add_child(n4)
    return n1
end
```

## 10. Título y fin de partida

### Los mapas de las pantallas

Tres mapas pequeños, con el mismo tileset:

- `title.fmap`, 30 x 14: la carretera y el rótulo VOLTIO (los 18 x 3 tiles desde el 65) en las filas 2 a 4, más un
  objeto `rival` en la columna 0.
- `gameover.fmap` y `win.fmap`, 20 x 14: la carretera y su rótulo (desde el 119 y desde el 173) en las filas 4 a 6.

Con el dibujo copiado tras "Añadir una imagen...", Amiga-V pega el rótulo entero de una vez.

### title.escena

Raíz Title con el script `Title`, y dentro:

- Logo: TileMap de `title.fmap`, con `spawn` `{"rival": "rival.escena"}`. El rival pasa por delante del rótulo una y
  otra vez.
- Fire: Label en 8, 235 con `text` `PUSH FIRE` y `led` 4 (rosa).
- Hi: Label en 196, 235 con `bind` `hi`, `prefix` `HI ` y `led` 3: el récord.

![El título en Escenas](img/moto/escenas_titulo.png)

### gameover.escena y win.escena

Raíz GameOver (y Win) con el script `EndScreen`:

- Letters: TileMap de `gameover.fmap` (o `win.fmap`).
- Score: Label en 74, 235, `bind` `score`, `prefix` `SCORE `, `led` 3.
- Wait: un **Timer** con `wait` 400 (8 segundos), `one_shot` y `autostart`. Su evento vuelve al título solo:

```json
{"signal": "timeout", "actions": [{"do": "change_scene", "scene": "title.escena"}]}
```

![El Timer de GAME OVER y su evento](img/moto/escenas_gameover.png)

### Los scripts

`Title` hace parpadear PUSH FIRE, devuelve el rival al principio cuando sale por la derecha y empieza la partida con
el disparo: pone a cero los puntos, tres vidas y la etapa 1. Esc sale del juego.

```dash
# The title (title.escena): the rival rides past the neon letters again and again; fire starts a game
struct Title: Script
    t: Int = 0

    func ready(n: Node)
    end

    func process(n: Node, delta: Int)
        capture()
        self.t = self.t + delta
        fire = n.get_node("Fire")
        if (self.t / 25) % 2 == 0
            fire.set_text("PUSH FIRE")
        else
            fire.set_text("")
        end
        rival = n.get_node("Rival")
        if rival.x > 400
            send_signal(rival, "respawn", rival, 8)
        end
        if action_just_pressed("quit")
            quit()
        elif action_just_pressed("fire") or (demo and self.t > 100)
            game_set("score", 0)
            game_set("lives", 3)
            game_set("stage", 1)
            change_scene(scene_level1())
        end
    end

    func physics_process(n: Node)
    end

    func on_signal(n: Node, name: String, from: Node, data: Int)
    end
end
```

`EndScreen` para los motores y, pasado un segundo, el disparo o Esc vuelven al título sin esperar al Timer:

```dash
# The end of a game (gameover.escena and win.escena): their Timer goes back to the title by itself; fire, sooner
struct EndScreen: Script
    t: Int = 0

    func ready(n: Node)
        sound_stop(0)
        sound_stop(1)
    end

    func process(n: Node, delta: Int)
        capture()
        self.t = self.t + delta
        if self.t > 50 and (action_just_pressed("fire") or action_just_pressed("quit"))
            change_scene(scene_title())
        end
    end

    func physics_process(n: Node)
    end

    func on_signal(n: Node, name: String, from: Node, data: Int)
    end
end
```

`capture()` es de `shots.dash`, que saca capturas del juego para este curso (capítulo 12). Copia `shots.dash` del
ejemplo e impórtalo en `voltio.dash`; sin `ENV:VOLTIO_SHOTS` no hace nada.

Ahora `Main` empieza por el título:

```dash
import "../../fragua.dash"
import "juego.dash"
import "title.dash"
import "level1.dash"
import "gameover.dash"
import "win.dash"
import "shots.dash"

# ... (las constantes y variables, safe_x, Rider, Hud, Title y EndScreen, como arriba)

Main
    s = game_screen("Voltio")
    game_set("hi", 0)
    run(scene_title())
    close_screen(s)
end
```

Al probar: el título, PUSH FIRE parpadeando y el rival pasando. El disparo lleva a la etapa 1.

## 11. Las tres etapas y la carrera

### Las etapas 2 y 3

En Mapas, `level2.fmap` (300 columnas) y `level3.fmap` (380), con las mismas piezas y más difíciles: la 2, el
puerto, con autobuses y un hoyo; la 3, la autopista, con filas de coches y autobuses y dos hoyos. Lo rápido es
abrir `level1.fmap`, Guardar como..., alargar con Ancho x 2 y repetir tramos (Amiga-D).

![La etapa 3, entera en el minimapa](img/moto/mapas_nivel3.png)

`level2.escena` y `level3.escena` son copias de `level1.escena` (Guardar como...) con su mapa en Road.

### Race

La raíz de cada etapa lleva el script `Race`, que lleva la carrera:

- Al empezar busca la meta (el objeto `door` del mapa), hace al rival un poco más rápido en cada etapa (3,5 en la
  primera, 3,7 en la segunda, 3,9 en la tercera), dice "STAGE n" y suena `start.8svx`.
- Si el jugador llega a la meta: 1000 puntos, `finish.8svx` y "FINISH". Si llega antes el rival: una vida menos y
  "TOO SLOW". Sin vidas: "GAME OVER".
- Tres segundos después, `next` elige la escena: la etapa siguiente, la misma si no la pasaste, `gameover.escena` sin
  vidas o `win.escena` tras la tercera. Antes guarda el récord.
- Esc vuelve al título.

```dash
# A stage (the root of level1-3.escena): who gets to the finish line first, and what comes next
struct Race: Script
    state: Int = 0                # 0 racing, 1 the player finished, 2 the rival did, 3 no lives left
    wait: Int = 0
    player: Node = nil
    rival: Node = nil

    func ready(n: Node)
        self.player = n.get_node("Player")
        self.rival = n.get_node("Rival")
        road = n.get_node("Road")
        race_finish = map_pixel_width(road)
        for o in map_objects(road, "door")
            race_finish = map_object_x(road, o)
        end
        stage = game_get("stage")
        # the rival is a bit faster in each stage
        motorbike_of(self.rival).ai_speed = Fixed(33 + 2 * stage) / 10
        say("STAGE #{stage}", 100)
        play_sound("start.8svx")
    end

    func process(n: Node, delta: Int)
        capture()
        if action_just_pressed("quit")
            change_scene(scene_title())
            return
        end
        if self.wait > 0
            self.wait = self.wait - delta
            if self.wait <= 0
                self.next()
            end
            return
        end
        if game_get("lives") <= 0
            self.over(3, "GAME OVER")
        elif self.player.x >= race_finish
            game_add("score", 1000)
            play_sound("finish.8svx")
            self.over(1, "FINISH")
        elif self.rival.x >= race_finish
            game_add("lives", -1)
            self.over(2, "TOO SLOW")
        end
        # the rival's engine sounds louder when it is near
        if fragua_tree.frames % 10 == 0
            d = self.player.x - self.rival.x
            if d < 0
                d = 0 - d
            end
            v = 32 - d / 12
            if v < 0
                v = 0
            end
            sound_volume(1, v)
        end
    end

    func over(state: Int, text: String)
        self.state = state
        self.wait = 150
        say(text, 150)
    end

    func next()
        if game_get("score") > game_get("hi")
            game_set("hi", game_get("score"))
        end
        stage = game_get("stage")
        if self.state == 1
            stage = stage + 1
            game_set("stage", stage)
        end
        if game_get("lives") <= 0
            change_scene(scene_gameover())
        elif stage > STAGES
            change_scene(scene_win())
        else
            change_scene(stage_scene(stage))
        end
    end

    func physics_process(n: Node)
    end

    func on_signal(n: Node, name: String, from: Node, data: Int)
    end
end
```

Arriba de `voltio.dash`, `say` (el mensaje del marcador) y `stage_scene` (la escena de una etapa):

```dash
# The bar says text for so many frames
func say(text: String, frames: Int)
    message = text
    message_time = frames
end

# The scene of a stage
func stage_scene(k: Int) -> Node
    if k == 2
        return scene_level2()
    elif k == 3
        return scene_level3()
    end
    return scene_level1()
end
```

En `level1.escena` a `level3.escena`, la página Script de la raíz: `Race`. Y `Main` queda así, con `import` de todas
las escenas:

```dash
import "../../fragua.dash"
import "juego.dash"
import "title.dash"
import "level1.dash"
import "level2.dash"
import "level3.dash"
import "gameover.dash"
import "win.dash"
import "shots.dash"
```

```dash
Main
    demo = env_get("FRAGUA_DEMO") != ""
    s = game_screen("Voltio")
    if s == nil
        Print "voltio: the screen does not open"
    else
        if cpu_model() < 68020
            set_frame_rate(25)            # a 68000: 25 pictures a second (the physics stays at 50 steps)
        end
        if demo
            fragua_tree.stop_after = 1500
        end
        shots_start()
        game_set("hi", 0)
        run(scene_title())
        sound_stop(0)
        sound_stop(1)
        t = fragua_tree
        if demo
            Print "voltio: #{t.frames} frames, stage #{game_get("stage")}, score #{game_get("score")}, lives #{game_get("lives")}, crashes #{crashes}, lost #{t.lost}, work #{t.work / t.frames} ms a frame (at most #{t.worst}), physics #{t.ms_physics / t.frames}, process #{t.ms_process / t.frames}, draw #{t.ms_draw / t.frames}"
        end
        close_screen(s)
    end
end
```

`set_frame_rate(25)` en un 68000: 25 imágenes por segundo, con la física a 50 pasos. Lo de `demo` y `shots_start` es
para las pruebas y las capturas.

Este es ya el juego entero: `voltio.dash` es el del capítulo 13.

![GAME OVER](img/moto/juego_fin.png)

## 12. Probar en el Amiga

### Desde Forja

F5 en Escenas guarda las escenas, las pasa a Dash con la orden `Escena`, y Forja compila `voltio.dash` y lo
ejecuta. El juego empieza por el título, en su pantalla:

![Voltio con F5](img/moto/jugando.png)

Se para con Esc en el título, o con Parar en Forja. Escenas vuelve delante y dice cuánto se jugó; la salida de
Forja, cómo acabó el programa:

![Forja tras parar el juego](img/moto/forja_salida.png)

> En el Amiga de las capturas (emulado, un 68040 con JIT), de F5 a jugar pasan unos 5 segundos. En un A1200 sin más,
> compilar un juego de Fragua con la orden `dash` pasa de 10 minutos: ahí conviene compilar en el PC.

### Desde el PC

```
cd fragua/examples/moto
python3 ../../tools/escena.py *.escena      # si cambiaste escenas fuera de Forja
~/dash/dash --gcc voltio.dash -o Voltio       # (con la ruta de tu Dash)
```

`./dash --gcc` pasa por C y gcc, y el juego va más rápido que con `./dash` (el compilador directo, que no necesita
gcc).

### A1200 y A500

En un A1200 sin memoria Fast, Voltio gasta 16-17 ms por imagen (5 de física y 7-8 de dibujo) con los dos caminos:
cabe en los 20 ms de una imagen a 50 por segundo. Pierde alguna imagen al cambiar de escena (cargar un mapa lleva
hasta 0,4 s).

En un A500 juega, pero lento: el programa pone 25 imágenes por segundo en un 68000, y aun así gasta unos 79 ms por
imagen (40 de física y 22 de dibujo), unas 12 imágenes por segundo. Para un A500 habría que quitar trabajo: un solo
motor, menos cosas en el marcador o el rival más sencillo.

### El modo demo y las capturas

Con `SetEnv FRAGUA_DEMO 1` el juego juega solo 1500 imágenes (acelera, hace caballitos y baja el morro en el aire) y
al acabar dice lo que midió:

```
voltio: 1500 frames, stage 3, score ..., lives ..., crashes ..., lost ..., work 16 ms a frame ...
```

`tests/todas.sh` de Fragua lo usa para probar Voltio en el emulador por los dos caminos. `shots.dash` saca capturas
con `ENV:VOLTIO_SHOTS` ("cada desde hasta", en imágenes) en el cajón de `ENV:VOLTIO_DIR`:

```dash
# Pictures of the game for the course and its video (not needed to play): with ENV:VOLTIO_SHOTS = "every from to"
# (in frames), a PNG every so many frames from one frame to another, in the directory of ENV:VOLTIO_DIR (the
# game's by default), with screen_save_png. Meanwhile the game takes one physics step each frame however long the
# picture takes, so the pictures make a smooth video at 50 a second. ENV:VOLTIO_FRAMES: how many frames the demo
# plays (1500 if not).

var shot_every: Int = 0
var shot_from: Int = 0
var shot_to: Int = 0
var shot_n: Int = 0
var shot_dir: String = ""

func shots_start()
    f = env_get("VOLTIO_FRAMES")
    if f != "" and fragua_tree.stop_after > 0
        fragua_tree.stop_after = Int(f)
    end
    v = env_get("VOLTIO_SHOTS")
    if v == ""
        return
    end
    p = str_split(v, " ")
    if p.length < 3
        return
    end
    shot_every = Int(p[0])
    shot_from = Int(p[1])
    shot_to = Int(p[2])
    shot_dir = env_get("VOLTIO_DIR")
    fragua_tree.max_steps = 1
    if fragua_tree.stop_after == 0 or fragua_tree.stop_after <= shot_to
        fragua_tree.stop_after = shot_to + 1    # (it ends after the last picture)
    end
end

# Called by the scenes' scripts each frame
func capture()
    t = fragua_tree.frames
    if shot_every > 0 and t >= shot_from and t <= shot_to and (t - shot_from) % shot_every == 0
        n = "#{shot_n}"
        while n.length < 5
            n = "0" + n
        end
        screen_save_png(shot_dir + "v" + n + ".png")
        shot_n = shot_n + 1
    end
end
```

## 13. El código entero

`voltio.dash`, tal como está en `examples/moto`:

```dash
# VOLTIO: a side-view motorbike race in lights on black, made with Forja and Fragua.
#
# Ride to the finish line of each stage before the red rival does. Ramps throw you over cars and buses; land with
# the bike level or you crash. Three stages, three lives.
#   Right: gas. Left: brake. Up (or fire): wheelie; in the air, up and down turn the bike. Esc: back to the title.
#
# How it is made (the course, docs/tutorial/moto.md, goes through it step by step):
#   - juego.fragua and juego.dash: Forja's game settings (a hardware scroll screen and the LED palette).
#   - tiles.iff: the tileset. Its LED tiles come from Forja's Maps ("LED tileset": one per collision kind and
#     colour), the cars, buses, lamps and the neon signs (the title, GAME OVER, YOU WIN) from Sprites' neon brush.
#   - player.iff, rival.iff: the bikes, a frame every 10 degrees, drawn with the neon brush.
#   - level1.fmap, level2.fmap, level3.fmap, title.fmap, gameover.fmap, win.fmap: Forja's Maps. Each level has
#     its road (with ramps and slopes), its collision layer and the objects "player", "rival" and "door" (the
#     finish line).
#   - The scenes (*.escena, made in Forja's Scenes; their .dash are written from them): player and rival (a node
#     with the Motorbike behaviour and its picture), hud (the score bar), level1-3 (the map, which makes the bikes
#     from its objects, the camera and the bar), title, gameover and win.
#   - This file: the scripts the scenes name (Rider, Race, Hud, Title, EndScreen) and Main.
#   - tools/recursos.py moto makes the pictures, maps and sounds again, the way Forja's tools draw them.
#
# With ENV:FRAGUA_DEMO it plays by itself for 1500 frames and prints what it measured (for the tests).

import "../../fragua.dash"
import "juego.dash"
import "title.dash"
import "level1.dash"
import "level2.dash"
import "level3.dash"
import "gameover.dash"
import "win.dash"
import "shots.dash"

const ROAD_Y = 192                # the top of the road (row 12 of the maps)
const STAGES = 3

# the LED colours of led_palette (juego.dash), three pens each
const GREEN = 0
const CYAN = 1
const RED = 2
const YELLOW = 3
const PINK = 4

var demo: Bool = false
var crashes: Int = 0              # the player's, for the demo's line
var race_finish: Int = 1          # the finish line's x in this stage (Race), for the bar
var message: String = ""          # what the bar says instead of its gauges (say)
var message_time: Int = 0

# The bar says text for so many frames
func say(text: String, frames: Int)
    message = text
    message_time = frames
end

# The scene of a stage
func stage_scene(k: Int) -> Node
    if k == 2
        return scene_level2()
    elif k == 3
        return scene_level3()
    end
    return scene_level1()
end

# Where a bike comes back after a crash: the first place after x with four columns of road (not a car, a ramp,
# a hill or a hole)
func safe_x(x: Int) -> Int
    c = x / 16 + 2
    while c < x / 16 + 300
        if ground_y(c * 16 + 8, 0) == ROAD_Y and ground_y(c * 16 + 24, 0) == ROAD_Y and ground_y(c * 16 + 40, 0) == ROAD_Y and ground_y(c * 16 + 56, 0) == ROAD_Y
            return c * 16 + 8
        end
        c = c + 1
    end
    return x
end

# A rider (player.escena and rival.escena): after a crash it blinks for a second and comes back on the road
# further on. The player's wheelies score; a bike stuck against a car (too slow to climb it) crashes.
struct Rider: Script
    wait: Int = 0                 # frames until it comes back
    wheelie: Int = 0              # steps on the back wheel
    stuck: Int = 0                # steps standing still
    steps: Int = 0                # (the demo's clock)

    func ready(n: Node)
        n.always_active = true    # (the rival goes on also far from the camera)
    end

    func process(n: Node, delta: Int)
        if self.wait > 0
            self.wait = self.wait - delta
            n.visible = (self.wait / 4) % 2 == 0
            if self.wait <= 0
                n.visible = true
                send_signal(n, "respawn", n, safe_x(n.x))
                b = motorbike_of(n)
                b.speed = Fixed(2)
            end
        end
    end

    func physics_process(n: Node)
        b = motorbike_of(n)
        if b == nil or b.crashed
            return
        end
        player = n.is_in_group("player")
        if player and demo
            # the demo's hands: gas, a wheelie now and then, the nose down in the air
            self.steps = self.steps + 1
            t = self.steps
            action_force("right", true)
            action_force("up", b.on_ground and t % 200 > 120 and t % 200 < 150)
            action_force("down", not b.on_ground and b.pitch > Fixed(8))
        end
        if player and b.on_ground and b.pitch > Fixed(12)
            self.wheelie = self.wheelie + 1
            if self.wheelie % 10 == 0
                game_add("score", 10)
            end
        end
        if b.on_ground and b.speed < Fixed(0.2) and (action_pressed("right") or not player)
            self.stuck = self.stuck + 1
            if self.stuck > 50
                self.stuck = 0
                b.crash(n, CRASH_WALL)
            end
        else
            self.stuck = 0
        end
    end

    func on_signal(n: Node, name: String, from: Node, data: Int)
        if name == "crashed"
            self.wait = 50
            if n.is_in_group("player")
                crashes = crashes + 1
            end
        end
    end
end

# A stage (the root of level1-3.escena): who gets to the finish line first, and what comes next
struct Race: Script
    state: Int = 0                # 0 racing, 1 the player finished, 2 the rival did, 3 no lives left
    wait: Int = 0
    player: Node = nil
    rival: Node = nil

    func ready(n: Node)
        self.player = n.get_node("Player")
        self.rival = n.get_node("Rival")
        road = n.get_node("Road")
        race_finish = map_pixel_width(road)
        for o in map_objects(road, "door")
            race_finish = map_object_x(road, o)
        end
        stage = game_get("stage")
        # the rival is a bit faster in each stage
        motorbike_of(self.rival).ai_speed = Fixed(33 + 2 * stage) / 10
        say("STAGE #{stage}", 100)
        play_sound("start.8svx")
    end

    func process(n: Node, delta: Int)
        capture()
        if action_just_pressed("quit")
            change_scene(scene_title())
            return
        end
        if self.wait > 0
            self.wait = self.wait - delta
            if self.wait <= 0
                self.next()
            end
            return
        end
        if game_get("lives") <= 0
            self.over(3, "GAME OVER")
        elif self.player.x >= race_finish
            game_add("score", 1000)
            play_sound("finish.8svx")
            self.over(1, "FINISH")
        elif self.rival.x >= race_finish
            game_add("lives", -1)
            self.over(2, "TOO SLOW")
        end
        # the rival's engine sounds louder when it is near
        if fragua_tree.frames % 10 == 0
            d = self.player.x - self.rival.x
            if d < 0
                d = 0 - d
            end
            v = 32 - d / 12
            if v < 0
                v = 0
            end
            sound_volume(1, v)
        end
    end

    func over(state: Int, text: String)
        self.state = state
        self.wait = 150
        say(text, 150)
    end

    func next()
        if game_get("score") > game_get("hi")
            game_set("hi", game_get("score"))
        end
        stage = game_get("stage")
        if self.state == 1
            stage = stage + 1
            game_set("stage", stage)
        end
        if game_get("lives") <= 0
            change_scene(scene_gameover())
        elif stage > STAGES
            change_scene(scene_win())
        else
            change_scene(stage_scene(stage))
        end
    end

    func physics_process(n: Node)
    end

    func on_signal(n: Node, name: String, from: Node, data: Int)
    end
end

# The score bar (hud.escena): its labels show the score and the lives; this draws the bike before the lives and,
# in the middle, a message (say) or two plain bars: the speed and how far the player (and the rival) are
const BAR_X = 100
const BAR_W = 144

struct Hud: Script
    version: Int = -1             # the background it painted on (fragua_tree.bg_version)
    shown: String = "?"
    speed: Int = -1
    went: Int = -1
    rival_went: Int = -1
    player: Node = nil
    rival: Node = nil

    func ready(n: Node)
    end

    func process(n: Node, delta: Int)
        s = fragua_screen
        if self.version != fragua_tree.bg_version
            # the background was drawn again: what does not change
            self.version = fragua_tree.bg_version
            self.shown = "?"
            s.background_start()
            neon_circle(266, 247, 3, CYAN)
            neon_circle(288, 247, 3, CYAN)
            neon_lines([266, 247, 274, 241, 284, 241, 288, 247], CYAN, false)
            neon_lines([274, 241, 279, 236, 284, 238], CYAN, false)
            s.background_end()
        end
        if message_time > 0
            message_time = message_time - delta
            if message_time <= 0
                message = ""
            end
        end
        if message != self.shown
            self.shown = message
            self.speed = -1
            self.went = -1
            s.background_start()
            gfx_pen(0)
            gfx_rect(BAR_X - 2, 233, BAR_X + BAR_W + 1, 255)
            if message != ""
                led_grid(4, 2)                # (big LEDs, like the labels')
                led_text(BAR_X + (BAR_W - led_text_width(message)) / 2, 235, message, PINK)
                led_grid(4, 1)
            end
            s.background_end()
        end
        if message != "" or fragua_tree.frames % 4 != 0
            return
        end
        if self.player == nil
            self.player = get_tree_root().get_node("Player")
            self.rival = get_tree_root().get_node("Rival")
        end
        b = motorbike_of(self.player)
        speed = Int(b.speed * BAR_W / b.top_speed)
        went = self.player.x * BAR_W / race_finish
        rival_went = self.rival.x * BAR_W / race_finish
        if went > BAR_W
            went = BAR_W
        end
        if rival_went > BAR_W - 2
            rival_went = BAR_W - 2
        end
        if speed != self.speed or went != self.went or rival_went != self.rival_went
            s.background_start()
            if speed != self.speed
                self.speed = speed
                gfx_pen(led_pen(YELLOW, LED_HALO))
                gfx_rect(BAR_X, 237, BAR_X + BAR_W - 1, 242)
                if speed > 0
                    gfx_pen(led_pen(YELLOW, LED_LIT))
                    gfx_rect(BAR_X, 237, BAR_X + speed - 1, 242)
                end
            end
            self.went = went
            self.rival_went = rival_went
            gfx_pen(led_pen(PINK, LED_HALO))
            gfx_rect(BAR_X, 247, BAR_X + BAR_W - 1, 252)
            if went > 0
                gfx_pen(led_pen(PINK, LED_LIT))
                gfx_rect(BAR_X, 247, BAR_X + went - 1, 252)
            end
            gfx_pen(led_pen(RED, LED_CORE))
            gfx_rect(BAR_X + rival_went, 245, BAR_X + rival_went + 1, 254)
            s.background_end()
        end
    end

    func physics_process(n: Node)
    end

    func on_signal(n: Node, name: String, from: Node, data: Int)
    end
end

# The title (title.escena): the rival rides past the neon letters again and again; fire starts a game
struct Title: Script
    t: Int = 0

    func ready(n: Node)
    end

    func process(n: Node, delta: Int)
        capture()
        self.t = self.t + delta
        fire = n.get_node("Fire")
        if (self.t / 25) % 2 == 0
            fire.set_text("PUSH FIRE")
        else
            fire.set_text("")
        end
        rival = n.get_node("Rival")
        if rival.x > 400
            send_signal(rival, "respawn", rival, 8)
        end
        if action_just_pressed("quit")
            quit()
        elif action_just_pressed("fire") or (demo and self.t > 100)
            game_set("score", 0)
            game_set("lives", 3)
            game_set("stage", 1)
            change_scene(scene_level1())
        end
    end

    func physics_process(n: Node)
    end

    func on_signal(n: Node, name: String, from: Node, data: Int)
    end
end

# The end of a game (gameover.escena and win.escena): their Timer goes back to the title by itself; fire, sooner
struct EndScreen: Script
    t: Int = 0

    func ready(n: Node)
        sound_stop(0)
        sound_stop(1)
    end

    func process(n: Node, delta: Int)
        capture()
        self.t = self.t + delta
        if self.t > 50 and (action_just_pressed("fire") or action_just_pressed("quit"))
            change_scene(scene_title())
        end
    end

    func physics_process(n: Node)
    end

    func on_signal(n: Node, name: String, from: Node, data: Int)
    end
end

Main
    demo = env_get("FRAGUA_DEMO") != ""
    s = game_screen("Voltio")
    if s == nil
        Print "voltio: the screen does not open"
    else
        if cpu_model() < 68020
            set_frame_rate(25)            # a 68000: 25 pictures a second (the physics stays at 50 steps)
        end
        if demo
            fragua_tree.stop_after = 1500
        end
        shots_start()
        game_set("hi", 0)
        run(scene_title())
        sound_stop(0)
        sound_stop(1)
        t = fragua_tree
        if demo
            Print "voltio: #{t.frames} frames, stage #{game_get("stage")}, score #{game_get("score")}, lives #{game_get("lives")}, crashes #{crashes}, lost #{t.lost}, work #{t.work / t.frames} ms a frame (at most #{t.worst}), physics #{t.ms_physics / t.frames}, process #{t.ms_process / t.frames}, draw #{t.ms_draw / t.frames}"
        end
        close_screen(s)
    end
end
```

Los `.dash` de las escenas los escribe Escenas (o `tools/escena.py`) y están en el mismo cajón. Para seguir:
`docs/REFERENCIA.md` (la API de Fragua), `docs/ESCENAS.md` (el formato de las escenas) y los demás ejemplos.
