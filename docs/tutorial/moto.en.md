# Course: a motorbike game with Forja and Fragua

This course builds **Voltio**, the motorbike game in `examples/moto`, step by step, from an empty drawer to the
finished game. The pictures are drawn in Sprites, the levels in Maps and the scenes in Scenes, Forja's three
extensions. The code written by hand is about 400 lines of Dash: five short scripts and `Main`.

Each chapter says what to do in Forja, gives the code it needs and tells you what you should see when you try it.
The screenshots show Forja on an emulated Amiga (AmigaOS 3.2 with a graphics card), with its menus in Spanish; this
text gives the English names. The game ones come from an A1200.

[Español](moto.md)

## Contents

0. [What we are making](#0-what-we-are-making)
1. [The project and the game settings](#1-the-project-and-the-game-settings)
2. [The bike, in Sprites](#2-the-bike-in-sprites)
3. [The tileset: LEDs and neon drawings](#3-the-tileset-leds-and-neon-drawings)
4. [The level, in Maps](#4-the-level-in-maps)
5. [The level scene: the bike and the camera](#5-the-level-scene-the-bike-and-the-camera)
6. [The rival](#6-the-rival)
7. [Crashes, lives and back on the road](#7-crashes-lives-and-back-on-the-road)
8. [The score bar](#8-the-score-bar)
9. [Sound](#9-sound)
10. [Title and game over](#10-title-and-game-over)
11. [Three stages and the race](#11-three-stages-and-the-race)
12. [Trying it on the Amiga](#12-trying-it-on-the-amiga)
13. [The whole code](#13-the-whole-code)

## 0. What we are making

A motorbike race seen from the side. Everything is lights on black: the ground and the letters are LEDs (lit dots
with a soft glow around them), and the bikes, cars and buses are neon tubes, each in its own colour.

![Voltio's title screen](img/moto/juego_titulo.png)

You race a red rival to the finish line of each stage. Ramps throw you over cars, buses and holes; land with the bike
level or you crash. Wheelies score. There are three stages and three lives, and the rival gets a little faster in
each stage. If it gets there first, you lose a life.

![Jumping a bus](img/moto/juego_autobus.png)

Controls: right is gas, left is brake, up (or fire) lifts the front wheel; in the air, up and down turn the bike. Esc
goes back to the title.

What you need:

- **Forja** with its Sprites, Maps and Scenes extensions, and Fragua's `Escena` command next to Scenes (Forja's
  package already has them).
- **Fragua** on the Amiga: the `fragua` drawer with `fragua.dash` and `src/`.
- **Dash** 2.18 or later. Forja compiles with the Amiga's `dash` command; on the PC, `./dash` and `./dash --gcc`.
- An A1200 or an emulator. The editors are more comfortable on a big screen (a graphics card); the game itself is for
  a plain A1200.

What the game's drawer will hold at the end:

| File | What it is | Made in |
|---|---|---|
| `moto.forja` | The project | Forja |
| `juego.fragua`, `juego.dash` | The game settings: a scroll screen and the LED palette | Scenes |
| `player.iff`, `rival.iff` | The bikes: 8 frames of 48 x 48 | Sprites |
| `car.iff`, `bus.iff`, `lamp.iff`, `logo.iff`, `gameover.iff`, `youwin.iff` | Car, bus, street lamp and signs | Sprites |
| `tiles.iff` | The tileset: 50 LED tiles and the drawings above cut into tiles | Maps |
| `level1.fmap` to `level3.fmap` | The three stages | Maps |
| `title.fmap`, `gameover.fmap`, `win.fmap` | The title and end screens | Maps |
| `player.escena`, `rival.escena`, `hud.escena`, `level1.escena` to `level3.escena`, `title.escena`, `gameover.escena`, `win.escena` | The scenes (and their `.dash`, written by Scenes) | Scenes |
| `crash.8svx`, `land.8svx`, `start.8svx`, `finish.8svx` | The sound effects | Outside Forja (chapter 9) |
| `voltio.dash` | The scripts and `Main` | Forja's editor |
| `shots.dash` | Screenshots for this course (not needed to play) | Forja's editor |

## 1. The project and the game settings

### The drawer and the first program

The game lives in `fragua/examples/moto`, like the example, which is why it imports Fragua with
`import "../../fragua.dash"`. If you put it somewhere else, change that path in `voltio.dash` and in `juego.dash`.

Make the `moto` drawer from the Workbench or with `MakeDir`. In Forja, Project > New (Amiga-N), type this and save it
as `voltio.dash` in that drawer:

```dash
import "../../fragua.dash"

Main
    s = open_screen(320, 256, 4, "Voltio")
    close_screen(s)
end
```

Run (Amiga-E) compiles it, opens a screen and closes it. It does nothing else yet.

> Project > New project... makes a drawer from a template, but none of them uses Fragua. That is why we start with
> the drawer and the program here, and make the project afterwards.

### The project

With `voltio.dash` open, Project > Project properties... The drawer has no project yet, so Forja asks whether to make
`moto.forja`. Say yes (Make it). On the General page the main file is already `voltio.dash`; set the type to Game and
press Save.

![Project properties](img/moto/proyecto_propiedades.png)

From now on Compile, Run and Scenes' F5 all compile `voltio.dash`, whatever file is in front.

### The game settings

Voltio needs two things from its screen:

- **Hardware scroll.** Each stage is hundreds of tiles long. The scroll screen shows 320 x 256 of a wider bitmap and
  the camera moves it pixel by pixel. The score bar sits below, still.
- **The LED palette.** Black and five colours (green, cyan, red, yellow and pink), each in three shades: the glow,
  the lit dot and an almost white core. LEDs and neon are painted with it.

The settings live in Scenes, in the Game menu, and are saved in a scene's drawer. So you need a scene first: in
Forja, Amiga-B and pick Scene. The Scenes window opens with an empty scene. Save it (Amiga-S) as `level1.escena` in
the game's drawer; we fill it in chapter 5.

Now Game > Game settings...: Screen, **Hardware scroll**; Palette, **LED**; OK.

![The game settings](img/moto/escenas_ajustes.png)

Scenes saves the settings in `juego.fragua` and writes `juego.dash`, with the `game_screen` function (its comments
are in Spanish: Forja writes them in the language of its catalog):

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

It also changes `voltio.dash` in Forja's editor (Amiga-Z undoes it): it imports `juego.dash` and opens the screen
with `game_screen`. The title is the one `open_screen` had:

```dash
import "../../fragua.dash"
import "juego.dash"

Main
    s = game_screen("Voltio")
    close_screen(s)
end
```

Running it opens the game's screen, black, and closes it.

## 2. The bike, in Sprites

The bike is a 48 x 48 BOB with 8 frames. Each frame turns the bike 10 degrees more, from 20 degrees nose down to 50
degrees nose up. Fragua picks the frame from the bike's angle (the Motorbike behaviour, chapter 5).

In Forja, Amiga-B and pick BOB. On Sprites' Size page: width 48, height 48 and 16 colours (4 planes). On the Draw
page, the **LED palette** button sets Fragua's palette, and the **Neon** brush (the M key switches brushes) makes the
pencil, the line and the box paint a neon tube: an almost white core, the colour and a faint glow. The colour you pick
says which colour the tube is: cyan, for the player.

![The bike in Sprites, with the neon brush](img/moto/sprites_moto.png)

Draw the bike level: two wheels (circles of radius 5 with their axles 24 pixels apart), the frame, the fork and
handlebar, and the rider with a helmet. The back wheel's axle goes at 14, 31: Fragua places the bike where that wheel
touches the ground, and the scene in chapter 5 shifts the picture by -14, -36 to match.

For the other frames: D duplicates the frame, and onion skin (O) shows the previous one faintly so you can draw the
turned bike over it. The arrows move between frames. The order is -20, -10, 0, 10, 20, 30, 40 and 50 degrees: the
third one is the level bike.

![Onion skin while turning the bike](img/moto/sprites_cebolla.png)

Save the bike as `player.iff`. The rival is the same bike in red: save it again as `rival.iff` and change the colour
(with the fill, or by drawing it again in red).

> Turning eight frames by hand takes a while. The example's frames were made by `tools/recursos.py moto` with the same
> strokes and the same brush (the `moto_fotograma` function). If you like, copy `player.iff` and `rival.iff` from the
> example.

## 3. The tileset: LEDs and neon drawings

The level is a map of 16 x 16 tiles. Its tileset, `tiles.iff`, has two parts:

- **50 LED tiles**: ten per colour, one for each kind of collision (solid, platform, ladder, damage, ramp up, ramp
  down and the four half slopes). They are grids of LEDs in the shape of their collision.
- **The neon drawings**, cut into tiles: the car, the bus, the street lamp and the signs for the title, "GAME OVER"
  and "YOU WIN".

### The LED tiles

In Forja, Amiga-B and pick Map. The new map has 16-pixel tiles; on the Map page, set the height to 14 (the width
grows in chapter 4). On Maps' Map page, **LED tileset...** asks where to save it: `tiles.iff`, in the game's drawer.
It makes the 50 tiles with the LED palette, gives them to the map and adds a collision layer. From now on, painting
an LED tile also sets its collision ("Collisions too", on the Tiles page).

![The LED tileset, just made](img/moto/mapas_tileset_led.png)

### The neon drawings

The car, the bus and the signs are bigger than a tile. You draw them in Sprites as one picture and Maps cuts them
into tiles:

| File | Size | Tiles | Colour |
|---|---|---|---|
| `car.iff` | 48 x 16 | 3 | yellow |
| `bus.iff` | 64 x 32 | 4 x 2 | pink |
| `lamp.iff` | 16 x 48 | 1 x 3 | dim cyan and a yellow light |
| `logo.iff` | 288 x 48 | 18 x 3 | VOLTIO, each letter in another colour |
| `gameover.iff` | 288 x 48 | 18 x 3 | GAME OVER, in red |
| `youwin.iff` | 288 x 48 | 18 x 3 | YOU WIN, yellow, green and cyan |

In Sprites, Amiga-B, a BOB of the size in the table, LED palette and the Neon brush. The car is a body of lines, the
window line and two wheels:

![The car in Sprites](img/moto/sprites_coche.png)

And the title sign, each letter in another colour:

![The VOLTIO sign in Sprites](img/moto/sprites_rotulo.png)

Back in Maps, Map page, **Add a picture...** asks for a drawing, cuts it into 16-pixel tiles (left to right, top to
bottom) and adds them at the end of the tileset, which is saved. Add them in the order of the table: that way the
tile numbers are the example's (the car, 51 to 53; the bus, 54 to 61; the lamp, 62 to 64; the signs, from 65, 119
and 173).

![The car, cut into tiles](img/moto/mapas_anadir_imagen.png)

The whole drawing is left copied: with the Select tool (S), a click on a cell and Amiga-V pastes it there. You can
also paint the tiles one by one with the pencil.

> The drawings use the same palette as the tileset (the LED palette): Maps copies the colour numbers as they are.

With the six drawings the tileset has 226 tiles:

![The whole tileset](img/moto/mapas_tileset.png)

### A drawing's collisions

"Collisions too" sets the collision of the LED tiles, but not of the drawings: a car may be an obstacle and a sign is
not. On the Layers page, pick the collision layer and show it (the `oo` button on its row). With it picked, the Tiles
page offers the kinds of collision instead of the tiles: **Solid**, and a box (B) over the car. The collision layer
shows as a coloured pattern: solid in red, ramps with their shape.

![The car, solid on the collision layer](img/moto/mapas_choques_coche.png)

## 4. The level, in Maps

Stage 1 is 230 x 14 tiles. The road takes rows 12 and 13 (its top at y = 192). On top go the ramps, cars, street
lamps and the finish line.

![Level 1 in Maps](img/moto/mapas_nivel.png)

These parts of Maps help with a long level:

- **Width x 2** (Map page) makes the map longer; the width also changes with - and +.
- The **minimap**, below the view, shows the whole level: a click takes the view there. Alt + arrows go to the start
  or the end; Shift + arrows, a screen at a time.
- **Stretches**: the Select tool (S) picks a piece by dragging. Amiga-C copies it with all its layers and objects,
  Amiga-D repeats it right after (again, another copy), Amiga-I inserts it pushing the rest along, and Del clears it.

That way the stage is built in pieces. One with 12 columns of road, the ramp and a car behind it; another with a hill;
another with a hole. You copy them, repeat them, and then change them by hand.

![A picked stretch: run-up, ramp and car](img/moto/mapas_tramo.png)

The pieces, in tiles (green is colour 0):

- **Road**: tile 1 (green solid) on rows 12 and 13. A box (B) paints it in one go.
- **Ramp**: tile 5 (ramp up) on row 11, on top of the road. The buses' ramp has two columns: a 5 on row 11 and, in
  the next column, a 5 on row 10 with a 1 below it.
- **Hill**: half slopes, 7 and 8 going up and 9 and 10 going down, with a top of tile 1.
- **Bump**: a 5, a top of tile 1 and a 6.
- **Car**: three columns of road and the car pasted on top (row 11), two columns after the ramp; its collisions,
  solid. **Bus**: the same on rows 10 and 11, after a ramp two rows high.
- **Hole**: empty columns after a ramp.
- **Street lamps**: the 3-tile drawing on rows 9 to 11, without collision.
- **Finish line**: two columns of tile 34 (yellow damage, which looks like a chequered flag) on rows 6 to 11. Paint it
  with "Collisions too" off, or clear its collisions afterwards: it is only a picture.

The ramps, slopes and solids on the collision layer are what Fragua's physics uses. With the collision layer shown
you can see what each thing is:

![Level 1's collisions](img/moto/mapas_choques.png)

### The objects

On the Objects page, a click places an object of the chosen kind: **player** on column 3, **rival** on column 6 (both
on row 12, on the road) and **door** at the finish line. The game finds objects by their kind. Maps shows the kinds
in the language of its catalog, but always saves them in English, like Fragua's API: `player`, `rival` and `door`.
Those are the names the scenes and the code use.

![The player's object, picked](img/moto/mapas_objetos.png)

The finish line, at the end of the stage:

![Level 1's finish line](img/moto/mapas_meta.png)

Save the map as `level1.fmap`. Stages 2 and 3 are made the same way in chapter 11.

## 5. The level scene: the bike and the camera

A scene is a tree of nodes, as in Godot. Scenes saves it in an `.escena` file and turns it into a `.dash` that builds
it: `level1.escena` gives `level1.dash` with the function `scene_level1()`. That `.dash` is not edited: you change the
scene and Scenes writes it again.

### The bike: player.escena

A new scene (Amiga-B in Scenes). Its root is a Node2D: the bike's position, where its back wheel touches the ground.
Save it as `player.escena`: the root becomes Player. In the inspector, Prop. page:

- `z_index` 2 (drawn over the rival).
- `groups`: `player`.

In Resources, Pict. page, pick `player.iff` and **Put**: it adds a Sprite2D with the bike. Call it Picture (F2) and in
the inspector set `x` and `y` to 0 (a click on a row's `*` puts back the default) and `offset` to `-14 -36`.

![player.escena](img/moto/escenas_player.png)

Beh. page, **+ Behaviour**, **Motorbike**. Motorbike is the whole bike: gas, brake, automatic gears, wheelies, jumps
off the top of ramps, landings and crashes, and the frame for its angle. It takes the controls ("right", "left", "up")
when `player` is ticked. Two changes:

- `wheelbase` 24: the drawing's axles are 24 pixels apart.
- `max_pitch` 55: a wheelie of more than 55 degrees falls over backwards.

![Motorbike in the inspector](img/moto/escenas_motorbike.png)

### The level: level1.escena

Open `level1.escena`. Its root is called Level1; in the example, Level (F2 renames it). Inside:

- **Road**: in Resources, Maps page, `level1.fmap` and Put. It is a TileMap; set `x` and `y` to 0. Its `spawn` row
  (map objects) says which scene goes where each object is: type `{"player": "player.escena"}` (Return, the text and
  Return).
- **Camera**: + Node, Camera2D. `target`: type `Player`. That node is not in the tree because the map puts it in
  when it loads, on its `player` object. `limits`: `map` (the first map's, already set). `offset_x` 80: it looks 80
  pixels ahead of the bike. `smooth` 4: it covers a quarter of the way each frame.

![The TileMap and its objects](img/moto/escenas_road.png)

![The camera](img/moto/escenas_camara.png)

With these two scenes Scenes writes this (as it will with all the others):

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

In the example both scenes have more, which comes in the next chapters: the bike's `Rider` script, sparks and events;
the level's rival, score bar and `Race` script.

### Trying it

For now `Main` plays stage 1:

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

F5 in Scenes saves the scenes, turns them into Dash and asks Forja to compile and run. The bike starts on column 3
with the camera behind it, and jumps the first ramp. To get out, Forja's Stop button (Esc arrives in chapter 10).

## 6. The rival

The rival is another bike with no player: Motorbike without `player` keeps a speed (`ai_speed`) and levels itself in
the air.

Save `player.escena` as `rival.escena` (Scene > Save as...) and change:

- The root: Rival, `z_index` 1, `groups` `rival`.
- Picture: `image` `rival.iff`.
- Motorbike: `player` unticked, `ai_speed` 3.4.

![The rival's Motorbike](img/moto/escenas_rival.png)

In `level1.escena`, the map's `spawn` row becomes `{"player": "player.escena", "rival": "rival.escena"}`. The map
puts a red bike on the `rival` object.

![The level scene](img/moto/escenas_nivel.png)

When you try it, both bikes start together and the rival pulls ahead. There is no winner yet: that is chapter 11.

## 7. Crashes, lives and back on the road

Motorbike tells what happens with signals: `took_off`, `landed` (a good landing), `gear` (changed gear), `crashed`
(with the reason) and `respawned` (back on the road). Signals are handled with **events**, with no code, or in a
script.

### The sparks

In `player.escena`, + Node, **Particles2D**, called Sparks: `x` 12, `y` -10, `amount` 14, `pen` 6 (the cyan core),
`lifetime` 30, `speed` 40, `gravity` 3, `size` 2 and `one_shot` ticked. The same in `rival.escena`, with `pen` 9 (the
red core).

### The events

Events page of `player.escena`'s root. **+ Event** opens a row to type the event in JSON: the signal and its actions.
Return sets it; emptying an event's row removes it.

![Typing an event](img/moto/escenas_evento_nuevo.png)

> An event sheet with lists to pick from will come later. For now they are typed like this, and Scenes checks that
> each action exists; if not, it lists the ones there are (`add`, `set`, `sound`, `music`, `destroy`, `emit`,
> `damage`, `spawn`, `play`, `start`, `show`, `hide`, `change_scene`, `quit`, `code`).

The player's bike has two:

```json
{"signal": "crashed", "actions": [{"do": "start", "target": "Sparks"}, {"do": "add", "var": "lives", "value": -1}]}
```

```json
{"signal": "landed", "actions": [{"do": "add", "var": "score", "value": 50}]}
```

A crash throws the sparks and takes a life; a good landing adds 50 points. `lives` and `score` are **game variables**
(`game_add`, `game_get`, `game_set`): the score bar shows them with no extra code. The rival only has the sparks one.

### Rider: back on the road

A crashed bike stays put until something calls `respawn`. That, the points for wheelies and a bike stuck against a
car (too slow to climb it) are the job of a script, `Rider`, for both bikes. On the Script page of the root of
`player.escena` and `rival.escena`, type `Rider`.

A script is a Dash struct with the `Script` interface: `ready` when it enters the tree, `process` every frame,
`physics_process` every physics step (50 a second) and `on_signal` with each signal. All four, even when empty.

At the top of `voltio.dash`, after the `import` lines, go the constants and variables the scripts use (this is the
whole block; some are used in later chapters):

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

`safe_x` finds where to come back: the first place after the bike with four columns of flat road (no car, ramp, hill
or hole). Fragua's `ground_y` gives the height of the ground at an x:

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

And `Rider`:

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

- `crashed` sets a wait of 50 frames (one second); meanwhile the bike blinks.
- When the wait is over, the `respawn` signal puts it back on the road at `safe_x`, with some speed.
  `motorbike_of(n)` gives a node's Motorbike, to read and change its speed, its angle (`pitch`) or whether it touches
  the ground (`on_ground`).
- Every 10 steps on the back wheel at more than 12 degrees, 10 points.
- One second stuck against something with the gas on counts as hitting a wall.
- The `demo` part is the mode that plays by itself (chapter 12).

With chapter 5's `Main` and three lives to start with, the game compiles with these changes:

```dash
import "../../fragua.dash"
import "juego.dash"
import "level1.dash"

# ... (the constants and variables, safe_x and Rider, as above)

Main
    s = game_screen("Voltio")
    game_set("lives", 3)
    run(scene_level1())
    close_screen(s)
end
```

When you try it: land crooked and you get sparks, the bike blinks and comes back further on.

![A crash](img/moto/juego_choque.png)

## 8. The score bar

The score bar sits below the view: the scroll screen shows the map on the top 232 lines (`set_view`, in `juego.dash`)
and the bottom 24 stay still. Fragua draws the interface nodes there.

### hud.escena

A new scene, `hud.escena`, with the root Hud (a plain Node is enough). Inside, two **Label** nodes:

- Score: `x` 4, `y` 235, `bind` `score` (shows that game variable) and `led` 3 (yellow LED letters).
- Lives: `x` 304, `y` 235, `bind` `lives`, `led` 1 (cyan).

![The score bar in Scenes](img/moto/escenas_hud.png)

In `level1.escena`, the **Scene** button (under the tree) puts another scene inside: `hud.escena`. It is an
instance called Hud.

### The Hud script

The root of `hud.escena` has the `Hud` script. It draws what is not text: a little neon bike in front of the lives
and, in the middle, two plain bars (the speed, and how far the player has gone with a red mark for the rival) or a
message in big LED letters (`say`):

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

- `background_start` and `background_end` paint on the screen's background, which is kept: it is drawn once and need
  not be drawn again each frame. `fragua_tree.bg_version` changes when the background is drawn afresh (another scene).
- The bars are only drawn when they change, and one frame in four: they are the dearest part of the bar.
- `led_pen(colour, shade)` gives an LED colour's pen: `LED_HALO`, `LED_LIT` or `LED_CORE`.

When you try it: the points bottom left and the lives bottom right, in LEDs, and the bars in the middle.

## 9. Sound

Forja has no sound editor. The effects are 8SVX files: make them with your Amiga sound program, or copy the
example's (made by `tools/recursos.py moto`). Scenes shows them under Resources, Snd. page:

![The drawer's sounds](img/moto/escenas_sonidos.png)

| File | When |
|---|---|
| `crash.8svx` | The player's bike crashes |
| `land.8svx` | It lands well |
| `start.8svx` | A stage starts (the `Race` script) |
| `finish.8svx` | The player reaches the finish line (`Race`) |

In `player.escena`'s events, a `sound` action in each:

```json
{"signal": "crashed", "actions": [{"do": "start", "target": "Sparks"}, {"do": "sound", "file": "crash.8svx"}, {"do": "add", "var": "lives", "value": -1}]}
```

```json
{"signal": "landed", "actions": [{"do": "sound", "file": "land.8svx"}, {"do": "add", "var": "score", "value": 50}]}
```

![The player's events](img/moto/escenas_eventos.png)

### The engine

Motorbike makes the engine noise: a short looped wave, higher the faster the engine turns. Its properties:

- `engine`: the sound channel (0 to 3); -1, no engine. The player, 0; the rival, 1.
- `engine_volume`: 44 for the player and 24 for the rival.

The `Race` script (chapter 11) turns channel 1 up when the rival is near: you hear it catching up.

This is the player's bike now; from it Scenes writes the `player.dash` below:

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

## 10. Title and game over

### The screens' maps

Three small maps with the same tileset:

- `title.fmap`, 30 x 14: the road and the VOLTIO sign (the 18 x 3 tiles from 65) on rows 2 to 4, and a `rival`
  object on column 0.
- `gameover.fmap` and `win.fmap`, 20 x 14: the road and their sign (from 119 and from 173) on rows 4 to 6.

With the drawing copied after "Add a picture...", Amiga-V pastes the whole sign at once.

### title.escena

Root Title with the `Title` script, and inside:

- Logo: a TileMap of `title.fmap`, with `spawn` `{"rival": "rival.escena"}`. The rival rides past the sign again and
  again.
- Fire: a Label at 8, 235 with `text` `PUSH FIRE` and `led` 4 (pink).
- Hi: a Label at 196, 235 with `bind` `hi`, `prefix` `HI ` and `led` 3: the high score.

![The title in Scenes](img/moto/escenas_titulo.png)

### gameover.escena and win.escena

Root GameOver (and Win) with the `EndScreen` script:

- Letters: a TileMap of `gameover.fmap` (or `win.fmap`).
- Score: a Label at 74, 235, `bind` `score`, `prefix` `SCORE `, `led` 3.
- Wait: a **Timer** with `wait` 400 (8 seconds), `one_shot` and `autostart`. Its event goes back to the title by
  itself:

```json
{"signal": "timeout", "actions": [{"do": "change_scene", "scene": "title.escena"}]}
```

![The GAME OVER Timer and its event](img/moto/escenas_gameover.png)

### The scripts

`Title` blinks PUSH FIRE, sends the rival back to the start when it leaves on the right, and starts a game with fire:
score to zero, three lives and stage 1. Esc quits the game.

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

`EndScreen` stops the engines and, after a second, fire or Esc go back to the title without waiting for the Timer:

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

`capture()` comes from `shots.dash`, which takes screenshots of the game for this course (chapter 12). Copy
`shots.dash` from the example and import it in `voltio.dash`; without `ENV:VOLTIO_SHOTS` it does nothing.

Now `Main` starts with the title:

```dash
import "../../fragua.dash"
import "juego.dash"
import "title.dash"
import "level1.dash"
import "gameover.dash"
import "win.dash"
import "shots.dash"

# ... (the constants and variables, safe_x, Rider, Hud, Title and EndScreen, as above)

Main
    s = game_screen("Voltio")
    game_set("hi", 0)
    run(scene_title())
    close_screen(s)
end
```

When you try it: the title, PUSH FIRE blinking and the rival riding past. Fire takes you to stage 1.

## 11. Three stages and the race

### Stages 2 and 3

In Maps, `level2.fmap` (300 columns) and `level3.fmap` (380), with the same pieces and harder: stage 2, the harbour,
with buses and a hole; stage 3, the motorway, with rows of cars and buses and two holes. The quick way is to open
`level1.fmap`, Save as..., make it longer with Width x 2 and repeat stretches (Amiga-D).

![Stage 3, whole on the minimap](img/moto/mapas_nivel3.png)

`level2.escena` and `level3.escena` are copies of `level1.escena` (Save as...) with their own map in Road.

### Race

The root of each stage has the `Race` script, which runs the race:

- At the start it finds the finish line (the map's `door` object), makes the rival a bit faster in each stage (3.5
  in the first, 3.7 in the second, 3.9 in the third), says "STAGE n" and plays `start.8svx`.
- If the player reaches the finish line: 1000 points, `finish.8svx` and "FINISH". If the rival gets there first: one
  life less and "TOO SLOW". With no lives left: "GAME OVER".
- Three seconds later, `next` picks the scene: the next stage, the same one if you did not pass it, `gameover.escena`
  with no lives or `win.escena` after the third. First it keeps the high score.
- Esc goes back to the title.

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

At the top of `voltio.dash`, `say` (the score bar's message) and `stage_scene` (a stage's scene):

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

In `level1.escena` to `level3.escena`, the root's Script page: `Race`. And `Main` ends up like this, importing every
scene:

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

`set_frame_rate(25)` on a 68000: 25 frames a second, with the physics at 50 steps. The `demo` and `shots_start` parts
are for the tests and the screenshots.

This is the whole game now: `voltio.dash` is the one in chapter 13.

![GAME OVER](img/moto/juego_fin.png)

## 12. Trying it on the Amiga

### From Forja

F5 in Scenes saves the scenes, turns them into Dash with the `Escena` command, and Forja compiles `voltio.dash` and
runs it. The game starts with the title, on its own screen:

![Voltio with F5](img/moto/jugando.png)

It stops with Esc on the title, or with Stop in Forja. Scenes comes back to the front and says how long you played;
Forja's output says how the program ended:

![Forja after stopping the game](img/moto/forja_salida.png)

> On the Amiga in the screenshots (emulated, a 68040 with JIT), it takes about 5 seconds from F5 to playing. On a
> plain A1200, compiling a Fragua game with the `dash` command takes over 10 minutes: there, compile on the PC.

### From the PC

```
cd fragua/examples/moto
python3 ../../tools/escena.py *.escena      # if you changed scenes outside Forja
~/dash/dash --gcc voltio.dash -o Voltio       # (with the path to your Dash)
```

`./dash --gcc` goes through C and gcc, and the game runs faster than with `./dash` (the direct compiler, which needs
no gcc).

### A1200 and A500

On an A1200 with no Fast memory, Voltio spends 16-17 ms a frame (5 of physics and 7-8 of drawing) with either
compiler: it fits in the 20 ms of a frame at 50 a second. It drops a frame now and then when the scene changes
(loading a map takes up to 0.4 s).

On an A500 it plays, but slowly: the program asks for 25 frames a second on a 68000, and even so it spends about 79 ms
a frame (40 of physics and 22 of drawing), some 12 frames a second. An A500 version would need less work: a single
engine, less in the score bar or a simpler rival.

### Demo mode and screenshots

With `SetEnv FRAGUA_DEMO 1` the game plays by itself for 1500 frames (gas, wheelies, nose down in the air) and at the
end prints what it measured:

```
voltio: 1500 frames, stage 3, score ..., lives ..., crashes ..., lost ..., work 16 ms a frame ...
```

Fragua's `tests/todas.sh` uses it to test Voltio in the emulator with both compilers. `shots.dash` takes screenshots
with `ENV:VOLTIO_SHOTS` ("every from to", in frames) into the drawer in `ENV:VOLTIO_DIR`:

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

## 13. The whole code

`voltio.dash`, as it is in `examples/moto`:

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

The scenes' `.dash` files are written by Scenes (or `tools/escena.py`) and live in the same drawer. To go on:
`docs/REFERENCE.en.md` (Fragua's API), `docs/ESCENAS.md` (the scene format, in Spanish) and the other examples.
