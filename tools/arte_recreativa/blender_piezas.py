# Plasma Requiem: modelos 3D y render de las piezas (nave, módulo, enemigos, jefe).
# Uso: blender -b --factory-startup -P tools/arte_recreativa/blender_piezas.py -- <carpeta_salida> [pieza...]
# Saca PNG RGBA a varias veces el tamaño final; tools/arte_recreativa/rehacer.py los pasa a píxel de Amiga.
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Euler

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = ARGS[0] if ARGS else "build/arte_recreativa/render"
SOLO = set(ARGS[1:])
os.makedirs(OUT, exist_ok=True)

PPU = 10.0          # píxeles finales por unidad de Blender
ELEV = 30.0         # la cámara mira un poco desde arriba: se ve el lomo
GIRO = 8.0          # y un poco desde delante


# ---------------------------------------------------------------- escena
def nueva_escena():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 48
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    sc.view_settings.exposure = 0.0
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    # mundo: degradado como de estudio para que el metal tenga qué reflejar
    w = bpy.data.worlds.new("mundo")
    sc.world = w
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    mr = nt.nodes.new('ShaderNodeMapRange')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    mr.inputs['From Min'].default_value = -1.0
    mr.inputs['From Max'].default_value = 1.0
    nt.links.new(mr.outputs['Result'], ramp.inputs['Fac'])
    els = ramp.color_ramp.elements
    els[0].position = 0.0; els[0].color = (0.05, 0.01, 0.06, 1)
    els[1].position = 1.0; els[1].color = (0.9, 0.55, 0.25, 1)
    e = els.new(0.47); e.color = (0.10, 0.04, 0.16, 1)
    e = els.new(0.53); e.color = (0.55, 0.85, 1.0, 1)
    e = els.new(0.62); e.color = (0.12, 0.10, 0.22, 1)
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.45
    nt.links.new(bg.outputs['Background'], out.inputs['Surface'])
    luces()
    return sc


def luz(nombre, tipo, pos, color, energia, tam=2.0, mira=(0, 0, 0)):
    ld = bpy.data.lights.new(nombre, tipo)
    ld.color = color
    ld.energy = energia
    if tipo == 'AREA':
        ld.size = tam
    ob = bpy.data.objects.new(nombre, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = pos
    d = Vector(mira) - Vector(pos)
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return ob


def luces():
    # clave cálida arriba-delante, borde cian detrás, relleno magenta abajo (el brillo de la lava)
    luz("clave", 'AREA', (6, -8, 10), (1.0, 0.92, 0.8), 1500, 5)
    luz("borde", 'AREA', (-8, 7, 5), (0.25, 0.85, 1.0), 4200, 4)
    luz("abajo", 'AREA', (1, -4, -9), (1.0, 0.18, 0.4), 1600, 5)
    luz("frente", 'AREA', (11, -1, 0), (1.0, 0.55, 0.2), 600, 3)


def camara(u, v, wpx, hpx, k):
    """Cámara ortográfica: el centro (u, v) en el plano de la cámara, wpx x hpx píxeles finales, k de sobremuestreo."""
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("cam")
    cd.type = 'ORTHO'
    cd.ortho_scale = max(wpx, hpx) / PPU
    cd.clip_start = 0.1
    cd.clip_end = 200
    ob = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(ob)
    rot = Euler((math.radians(90 - ELEV), 0, math.radians(GIRO)), 'XYZ')
    ob.rotation_euler = rot
    m = rot.to_matrix()
    derecha = m @ Vector((1, 0, 0))
    arriba = m @ Vector((0, 1, 0))
    atras = m @ Vector((0, 0, 1))
    ob.location = derecha * u + arriba * v + atras * 50
    sc.camera = ob
    sc.render.resolution_x = int(wpx * k)
    sc.render.resolution_y = int(hpx * k)
    sc.render.resolution_percentage = 100
    return ob


def render(nombre):
    p = os.path.join(OUT, nombre + ".png")
    bpy.context.scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print("RENDER", p)


# ---------------------------------------------------------------- materiales
def mat(nombre, base, metal=0.0, rug=0.4, coat=0.0, emi=None, emi_f=0.0, ruido=None, bump=0.0, escala_ruido=6.0):
    m = bpy.data.materials.new(nombre)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs['Base Color'].default_value = (*base, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rug
    b.inputs['Coat Weight'].default_value = coat
    if emi:
        b.inputs['Emission Color'].default_value = (*emi, 1)
        b.inputs['Emission Strength'].default_value = emi_f
    if ruido or bump:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = escala_ruido
        nz.inputs['Detail'].default_value = 8.0
        nz.inputs['Roughness'].default_value = 0.6
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        if ruido:
            ramp = nt.nodes.new('ShaderNodeValToRGB')
            ramp.color_ramp.elements[0].color = (*ruido[0], 1)
            ramp.color_ramp.elements[1].color = (*ruido[1], 1)
            ramp.color_ramp.elements[0].position = 0.35
            ramp.color_ramp.elements[1].position = 0.65
            nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
            nt.links.new(ramp.outputs['Color'], b.inputs['Base Color'])
        if bump:
            bp = nt.nodes.new('ShaderNodeBump')
            bp.inputs['Strength'].default_value = bump
            nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
            nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m


def mat_grietas(nombre, base, brillo, f=8.0, escala=4.0):
    """Metal oscuro con grietas que brillan (vetas de Voronoi)."""
    m = bpy.data.materials.new(nombre)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs['Base Color'].default_value = (*base, 1)
    b.inputs['Metallic'].default_value = 0.9
    b.inputs['Roughness'].default_value = 0.3
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi')
    vo.feature = 'DISTANCE_TO_EDGE'
    vo.inputs['Scale'].default_value = escala
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
    ramp.color_ramp.elements[1].position = 0.06
    ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
    nt.links.new(vo.outputs['Distance'], ramp.inputs['Fac'])
    b.inputs['Emission Color'].default_value = (*brillo, 1)
    nt.links.new(ramp.outputs['Color'], b.inputs['Emission Strength'])
    mul = nt.nodes.new('ShaderNodeMath')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = f
    nt.links.new(ramp.outputs['Color'], mul.inputs[0])
    nt.links.new(mul.outputs[0], b.inputs['Emission Strength'])
    return m


# ---------------------------------------------------------------- geometría
def enlazar(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def malla(nombre, verts, caras, m=None):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(verts, [], caras)
    me.update()
    ob = enlazar(bpy.data.objects.new(nombre, me))
    if m:
        ob.data.materials.append(m)
    return ob


def prim(tipo, m=None, loc=(0, 0, 0), esc=(1, 1, 1), rot=(0, 0, 0), suave=True, **kw):
    f = {'esfera': bpy.ops.mesh.primitive_uv_sphere_add, 'cubo': bpy.ops.mesh.primitive_cube_add,
         'cilindro': bpy.ops.mesh.primitive_cylinder_add, 'cono': bpy.ops.mesh.primitive_cone_add,
         'toro': bpy.ops.mesh.primitive_torus_add, 'ico': bpy.ops.mesh.primitive_ico_sphere_add}[tipo]
    f(location=loc, rotation=[math.radians(a) for a in rot], **kw)
    ob = bpy.context.active_object
    ob.scale = esc
    if m:
        ob.data.materials.append(m)
    if suave:
        for p in ob.data.polygons:
            p.use_smooth = True
    return ob


def subdiv(ob, n=2):
    md = ob.modifiers.new("sub", 'SUBSURF')
    md.levels = n
    md.render_levels = n
    return ob


def bisel(ob, w=0.04):
    md = ob.modifiers.new("bis", 'BEVEL')
    md.width = w
    md.segments = 2
    return ob


def ala(m, puntos, grueso=0.06, y0=0.0):
    """Placa a partir de un contorno en el plano XZ (vista de lado), con grosor en Y."""
    n = len(puntos)
    vs = [(x, y0 - grueso, z) for x, z in puntos] + [(x, y0 + grueso, z) for x, z in puntos]
    caras = [list(range(n)), list(range(2 * n - 1, n - 1, -1))]
    for i in range(n):
        j = (i + 1) % n
        caras.append([i, j, n + j, n + i])
    ob = malla("ala", vs, caras, m)
    bisel(ob, grueso * 0.6)
    return ob


def bola_meta(elems, m, res=0.06, umbral=0.6):
    """Metaballs (formas orgánicas) pasadas a malla."""
    mb = bpy.data.metaballs.new("meta")
    mb.resolution = res
    mb.render_resolution = res
    mb.threshold = umbral
    for e in elems:
        el = mb.elements.new(type=e.get('t', 'BALL'))
        el.co = e['co']
        el.radius = e['r']
        if 'esc' in e:
            el.size_x, el.size_y, el.size_z = e['esc']
        if 'rot' in e:
            el.rotation = Euler([math.radians(a) for a in e['rot']]).to_quaternion()
        if e.get('neg'):
            el.use_negative = True
    ob = enlazar(bpy.data.objects.new("meta", mb))
    ob.data.materials.append(m)
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.convert(target='MESH')
    ob = bpy.context.active_object
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def desplazar(ob, fuerza=0.08, escala=0.6, semilla=0):
    tx = bpy.data.textures.new("tx%d" % semilla, 'CLOUDS')
    tx.noise_scale = escala
    tx.noise_depth = 3
    md = ob.modifiers.new("disp", 'DISPLACE')
    md.texture = tx
    md.strength = fuerza
    md.mid_level = 0.5
    return ob


def grupo(obs, loc=(0, 0, 0), rot=(0, 0, 0), esc=1.0):
    vacio = enlazar(bpy.data.objects.new("grupo", None))
    for o in obs:
        o.parent = vacio
    vacio.location = loc
    vacio.rotation_euler = [math.radians(a) for a in rot]
    vacio.scale = (esc, esc, esc)
    return vacio


# ---------------------------------------------------------------- piezas
def plano(m, puntos, grueso=0.05, z0=0.0, diedro=0.0):
    """Placa a partir de su planta (vista de arriba, XY), con grosor en Z y diedro (grados) según |y|."""
    n = len(puntos)
    t = math.tan(math.radians(diedro))
    vs = [(x, y, z0 + abs(y) * t - grueso) for x, y in puntos] + [(x, y, z0 + abs(y) * t + grueso) for x, y in puntos]
    caras = [list(range(n - 1, -1, -1)), list(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        caras.append([i, j, n + j, n + i])
    ob = malla("plano", vs, caras, m)
    bisel(ob, grueso * 0.7)
    return ob


def nave(alabeo=0.0, llama=0):
    """Alcotán, la nave del jugador: cuña blanca perla con banda teal, bloque de motores y cabina oscura."""
    perla = mat("perla", (0.86, 0.9, 0.98), metal=0.7, rug=0.14, coat=0.8, bump=0.03, escala_ruido=25)
    oscuro = mat("acero", (0.08, 0.09, 0.13), metal=1.0, rug=0.3)
    cromo = mat("cromo", (0.92, 0.92, 0.97), metal=1.0, rug=0.08)
    teal = mat("teal", (0.0, 0.55, 0.65), metal=0.3, rug=0.2, coat=1.0, emi=(0.0, 0.5, 0.6), emi_f=0.4)
    rojo = mat("rojo", (0.85, 0.05, 0.05), metal=0.2, rug=0.2, coat=1.0)
    cabina = mat("cabina", (0.03, 0.12, 0.3), metal=0.5, rug=0.05, coat=1.0, emi=(0.1, 0.5, 1.0), emi_f=0.6)
    azul = mat("llama", (0.2, 0.5, 1.0), emi=(0.1, 0.45, 1.0), emi_f=3.5)
    blanco = mat("nucleo", (1, 1, 1), emi=(0.85, 0.95, 1), emi_f=12)
    obs = []
    obs.append(prim('esfera', perla, loc=(0.1, 0, 0), esc=(1.75, 0.52, 0.42), segments=48, ring_count=24))
    obs.append(prim('cono', perla, loc=(2.05, 0, -0.04), rot=(0, 90, 0), esc=(0.22, 0.2, 0.75), radius1=1, depth=1, vertices=24))
    obs.append(prim('esfera', teal, loc=(-0.1, 0, -0.04), esc=(1.5, 0.54, 0.22)))
    obs.append(prim('esfera', oscuro, loc=(0.2, 0, -0.25), esc=(1.5, 0.42, 0.2)))
    obs.append(prim('esfera', cabina, loc=(0.75, 0, 0.3), esc=(0.62, 0.26, 0.2)))
    obs.append(prim('cilindro', rojo, loc=(1.5, 0, -0.03), rot=(0, 90, 0), esc=(0.3, 0.37, 0.05), vertices=32))
    bloque = prim('cubo', perla, loc=(-1.25, 0, -0.02), esc=(0.65, 0.72, 0.34))
    bisel(bloque, 0.12)
    obs.append(bloque)
    obs.append(prim('cubo', oscuro, loc=(-1.25, 0, -0.02), esc=(0.5, 0.74, 0.12)))
    for s in (1, -1):
        obs.append(plano(perla, [(0.25, 0.4 * s), (-1.15, 1.3 * s), (-1.6, 1.35 * s), (-1.5, 0.4 * s)], 0.05, -0.08, 10))
        obs.append(plano(teal, [(-0.95, 1.15 * s), (-1.12, 1.38 * s), (-1.65, 1.42 * s), (-1.57, 1.15 * s)], 0.055, -0.08, 10))
        obs.append(plano(oscuro, [(1.25, 0.25 * s), (0.85, 0.7 * s), (0.62, 0.7 * s), (0.65, 0.25 * s)], 0.035, -0.15, -8))
        obs.append(prim('esfera', rojo, loc=(-1.55, 1.38 * s, -0.08 + 1.38 * 0.176), esc=(0.08, 0.08, 0.08)))
        # toberas
        y = 0.4 * s
        obs.append(prim('cilindro', oscuro, loc=(-1.95, y, -0.02), rot=(0, 90, 0), esc=(0.27, 0.27, 0.25), vertices=32))
        obs.append(prim('toro', cromo, loc=(-2.07, y, -0.02), rot=(0, 90, 0), major_radius=0.25, minor_radius=0.05))
        obs.append(prim('cilindro', blanco, loc=(-2.08, y, -0.02), rot=(0, 90, 0), esc=(0.19, 0.19, 0.02), vertices=24))
        largo = [0.8, 1.15, 0.95][llama % 3]
        obs.append(prim('cono', azul, loc=(-2.1 - largo / 2, y, -0.02), rot=(0, -90, 0),
                        esc=(0.26, 0.26, largo), radius1=1, depth=1, vertices=16))
        obs.append(prim('cono', blanco, loc=(-2.1 - largo * 0.28, y, -0.02), rot=(0, -90, 0),
                        esc=(0.1, 0.1, largo * 0.55), radius1=1, depth=1, vertices=16))
    obs.append(ala(perla, [(-0.75, 0.28), (-1.45, 0.95), (-1.8, 0.97), (-1.75, 0.28)], 0.045))
    obs.append(ala(rojo, [(-1.4, 0.82), (-1.5, 0.96), (-1.8, 0.98), (-1.78, 0.82)], 0.05))
    grupo(obs, loc=(0.15, 0, 0), rot=(alabeo, 0, 0), esc=1.0)


def modulo(fase=0):
    """Lúa, el módulo que se acopla: anillo de cromo con tres aletas y un núcleo violeta."""
    cromo = mat("cromo", (0.9, 0.9, 0.95), metal=1.0, rug=0.12)
    oscuro = mat("acero", (0.15, 0.12, 0.2), metal=1.0, rug=0.25)
    nucleo = mat("nucleo", (0.05, 0.6, 0.7), rug=0.1, coat=1.0, emi=(0.1, 0.85, 0.9), emi_f=1.4)
    blanco = mat("blanco", (1, 1, 1), emi=(0.85, 1, 1), emi_f=5)
    ang = fase * 360 / 8 / 3
    obs = []
    obs.append(prim('toro', cromo, major_radius=0.85, minor_radius=0.17, major_segments=48, minor_segments=16))
    obs.append(prim('toro', oscuro, major_radius=0.85, minor_radius=0.12, esc=(1, 1, 1.6), major_segments=48, minor_segments=12))
    for i in range(3):
        a = math.radians(ang + i * 120)
        x, y = math.cos(a) * 0.95, math.sin(a) * 0.95
        obs.append(prim('cono', cromo, loc=(x, y, 0), rot=(0, 90, math.degrees(a)), esc=(0.16, 0.08, 0.6), radius1=1, depth=1))
    obs.append(prim('esfera', nucleo, esc=(0.52, 0.52, 0.52)))
    obs.append(prim('esfera', blanco, esc=(0.24, 0.24, 0.24)))
    # el anillo gira de canto hacia la cámara
    grupo(obs, rot=(40, 0, 0), esc=1.15)


def velo(fase=0):
    """Enemigo 1: Velo, medusa biomecánica: campana de carne violeta con aro de cromo, núcleo cian y tentáculos."""
    carne = mat("carne", (0.42, 0.1, 0.45), rug=0.25, coat=1.0,
                ruido=((0.25, 0.03, 0.32), (0.8, 0.25, 0.6)), bump=0.6, escala_ruido=8)
    cromo = mat("cromo", (0.9, 0.9, 0.95), metal=1.0, rug=0.1)
    nucleo = mat("nucleo", (0.3, 1.0, 0.9), emi=(0.25, 1.0, 0.85), emi_f=3 + 2 * math.sin(fase * math.pi / 3))
    tent = mat("tentaculo", (0.6, 0.2, 0.5), rug=0.3, coat=0.8)
    p = math.sin(fase * 2 * math.pi / 6)
    obs = []
    campana = prim('esfera', carne, loc=(0, 0, 0.3), esc=(1.15 + 0.12 * p, 1.15 + 0.12 * p, 0.95 - 0.1 * p),
                   segments=48, ring_count=24)
    desplazar(campana, 0.1, 0.25, 2)
    obs.append(campana)
    obs.append(prim('toro', cromo, loc=(0, 0, -0.15), major_radius=1.1 + 0.12 * p, minor_radius=0.11))
    obs.append(prim('esfera', nucleo, loc=(0.1, -0.5, 0.3), esc=(0.4, 0.4, 0.4)))
    for k in range(5):
        a = k * 2 * math.pi / 5 + 0.3
        x0, y0 = math.cos(a) * 0.8, math.sin(a) * 0.8
        pts = []
        for j in range(4):
            ph = fase * 2 * math.pi / 6 + j * 1.1 + k
            pts.append((x0 + 0.35 * math.sin(ph) + 0.25 * j, y0 * (1 - j * 0.15), -0.2 - j * 0.55))
        obs.append(cable(tent, pts, 0.09))
    for k in range(6):
        a = k * math.pi / 3
        obs.append(prim('cono', cromo, loc=(math.cos(a) * 0.75, math.sin(a) * 0.75, 0.95),
                        esc=(0.08, 0.08, 0.4), radius1=1, depth=1))
    grupo(obs, loc=(0, 0, 0.35), rot=(0, -25, 0), esc=1.05)


def erizo(fase=0):
    """Enemigo 2: mina de hierro con púas de cromo y grietas de magma; gira."""
    nucleo = mat_grietas("grietas", (0.1, 0.09, 0.12), (1.0, 0.22, 0.02), 4, 3.0)
    cromo = mat("cromo", (0.85, 0.88, 0.95), metal=1.0, rug=0.1)
    obs = [prim('ico', nucleo, subdivisions=3, radius=0.8)]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
    guia = bpy.context.active_object
    dirs = [v.co.copy() for v in guia.data.vertices]
    bpy.data.objects.remove(guia)
    for d in dirs:
        d.normalize()
        c = prim('cono', cromo, loc=d * 1.2, esc=(0.17, 0.17, 0.9), radius1=1, depth=1, vertices=12)
        c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        obs.append(c)
    grupo(obs, rot=(30, fase * 360 / 8 / 3, fase * 360 / 8 / 3), esc=1.0)


def larva(fase=0):
    """Enemigo 3: gusano acorazado de segmentos con bandas de cromo; ondula."""
    carne = mat("carne_verde", (0.3, 0.4, 0.08), rug=0.35, coat=0.9,
                ruido=((0.12, 0.25, 0.04), (0.6, 0.7, 0.2)), bump=0.5, escala_ruido=10)
    cromo = mat("cromo", (0.85, 0.85, 0.9), metal=1.0, rug=0.15)
    ojo = mat("ojo", (1.0, 0.1, 0.1), emi=(1.0, 0.1, 0.05), emi_f=12)
    obs = []
    n = 5
    for i in range(n):
        x = 1.0 - i * 0.55
        z = math.sin(fase * math.pi / 2 + i * 1.1) * 0.25
        r = 0.55 - i * 0.06
        s = prim('esfera', carne, loc=(x, 0, z), esc=(r * 1.1, r, r))
        desplazar(s, 0.04, 0.2, i)
        obs.append(s)
        obs.append(prim('toro', cromo, loc=(x - 0.27, 0, z), rot=(0, 90, 0), major_radius=r * 0.9,
                        minor_radius=0.07, esc=(1, 1, 1)))
    for s in (1, -1):
        obs.append(prim('cono', cromo, loc=(1.6, 0.2 * s, -0.1), rot=(0, 70, 25 * s), esc=(0.1, 0.1, 0.6), radius1=1, depth=1))
        obs.append(prim('esfera', ojo, loc=(1.35, 0.28 * s, 0.2), esc=(0.09, 0.09, 0.09)))
    grupo(obs, rot=(0, 0, 180), esc=1.15)


def galeon(fase=0):
    """Enemigo grande: acorazado de hierro azul con aletas de hueso en el lomo, vientre de carne y boca de fuego."""
    casco = mat("casco", (0.22, 0.34, 0.6), metal=0.85, rug=0.3, bump=0.2, escala_ruido=10)
    hueso = mat("hueso", (0.82, 0.74, 0.58), metal=0.3, rug=0.25, coat=0.7, bump=0.2, escala_ruido=18)
    luzm = mat("portilla", (1.0, 0.6, 0.1), emi=(1.0, 0.5, 0.08), emi_f=10)
    boca = mat("boca", (1.0, 0.3, 0.05), emi=(1.0, 0.35, 0.05), emi_f=6 + 6 * fase)
    carne = mat("carne", (0.5, 0.1, 0.2), rug=0.3, coat=0.9, ruido=((0.28, 0.03, 0.1), (0.85, 0.25, 0.35)), bump=0.6)
    cromo = mat("cromo", (0.9, 0.9, 0.95), metal=1.0, rug=0.1)
    motor = mat("motor", (0.4, 1, 0.9), emi=(0.3, 1.0, 0.85), emi_f=8 + fase * 8)
    obs = []
    obs.append(bola_meta([{'co': (0, 0, 0.1), 'r': 1.6, 't': 'ELLIPSOID', 'esc': (2.4, 0.85, 0.7)},
                          {'co': (-2.7, 0, 0.3), 'r': 1.0, 't': 'ELLIPSOID', 'esc': (1.2, 0.85, 0.9)},
                          {'co': (2.7, 0, 0.0), 'r': 0.9, 't': 'ELLIPSOID', 'esc': (1.3, 0.7, 0.6)}], casco, res=0.08))
    v = bola_meta([{'co': (0.2, 0, -0.75), 'r': 1.4, 't': 'ELLIPSOID', 'esc': (2.4, 0.7, 0.5)},
                   {'co': (2.2, 0, -0.7), 'r': 0.8}], carne)
    desplazar(v, 0.12, 0.3, 3)
    obs.append(v)
    for i in range(6):
        x = -2.4 + i * 0.85
        a = ala(hueso, [(0.35, 0), (-0.25, 0), (-0.75, 0.9 - abs(i - 2.5) * 0.12), (-0.45, 0.95 - abs(i - 2.5) * 0.12)], 0.06)
        a.location = (x, 0, 1.0 - abs(i - 2.5) * 0.08)
        obs.append(a)
    for i in range(5):
        obs.append(prim('esfera', luzm, loc=(-1.6 + i * 0.75, -1.05, 0.25), esc=(0.14, 0.08, 0.12)))
        obs.append(prim('toro', cromo, loc=(-1.6 + i * 0.75, -1.02, 0.25), rot=(90, 0, 0), major_radius=0.17, minor_radius=0.04))
    obs.append(prim('esfera', boca, loc=(3.55, -0.2, -0.2), esc=(0.5, 0.45, 0.32)))
    for s in (1, -1):
        obs.append(prim('cono', hueso, loc=(3.7, -0.3, 0.35 * s - 0.2), rot=(0, 90 + 20 * s, 0), esc=(0.15, 0.15, 0.9), radius1=1, depth=1))
        obs.append(prim('cilindro', casco, loc=(-3.7, 0.55 * s, -0.1), rot=(0, 90, 0), esc=(0.38, 0.38, 0.8), vertices=24))
        obs.append(prim('toro', cromo, loc=(-4.1, 0.55 * s, -0.1), rot=(0, 90, 0), major_radius=0.36, minor_radius=0.06))
        obs.append(prim('esfera', motor, loc=(-4.12, 0.55 * s, -0.1), esc=(0.1, 0.3, 0.3)))
    grupo(obs, rot=(0, 0, 180))


def cable(m, puntos, grosor=0.25):
    cu = bpy.data.curves.new("cable", 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = grosor
    cu.bevel_resolution = 4
    sp = cu.splines.new('BEZIER')
    sp.bezier_points.add(len(puntos) - 1)
    for bp, p in zip(sp.bezier_points, puntos):
        bp.co = p
        bp.handle_left_type = bp.handle_right_type = 'AUTO'
    ob = enlazar(bpy.data.objects.new("cable", cu))
    ob.data.materials.append(m)
    return ob


def bulto(m, loc, esc, fuerza=0.15, escala=0.4, semilla=0, seg=48):
    """Esfera deformada con nubes: forma orgánica previsible (en vez de metaballs)."""
    o = prim('esfera', m, loc=loc, esc=esc, segments=seg, ring_count=seg // 2)
    subdiv(o, 1)
    desplazar(o, fuerza, escala, semilla)
    return o


def jefe(pieza="todo", fase=0, abre=0.0):
    """Jefe: la Matriz. Caparazón de hierro con costillas de hueso y una boca de lava donde late un corazón con un
    ojo; dos mandíbulas de hueso con dientes de cromo y cables que se pierden por la derecha."""
    hierro = mat("hierro", (0.2, 0.17, 0.26), metal=1.0, rug=0.42, bump=0.4, escala_ruido=4)
    cromo = mat("cromo", (0.88, 0.88, 0.95), metal=1.0, rug=0.12)
    carne = mat("carne", (0.55, 0.12, 0.3), rug=0.28, coat=1.0,
                ruido=((0.3, 0.03, 0.18), (0.95, 0.35, 0.45)), bump=0.8, escala_ruido=6)
    hueso = mat("hueso", (0.7, 0.6, 0.46), metal=0.3, rug=0.3, coat=0.6, bump=0.35, escala_ruido=12)
    grietas = mat_grietas("grietas", (0.14, 0.05, 0.07), (1.0, 0.25, 0.04), 5, 1.4)
    iris_f = [1.5, 5, 14][fase % 3]
    iris = mat("iris", (1.0, 0.8, 0.15), emi=(1.0, 0.7, 0.1), emi_f=iris_f)
    pupila = mat("pupila", (0.01, 0.0, 0.0), rug=0.05, coat=1.0)
    vaina = mat("vaina", (1.0, 0.3, 0.05), emi=(1.0, 0.3, 0.05), emi_f=6)
    obs = []
    if pieza in ("todo", "cuerpo"):
        c = bulto(hierro, (5.0, 1.0, 0), (4.8, 3.4, 6.0), 0.35, 0.9, 7, 64)
        cut = prim('esfera', grietas, loc=(1.0, -1.6, 0), esc=(3.2, 3.0, 3.5), segments=48, ring_count=24)
        b = c.modifiers.new("hueco", 'BOOLEAN')
        b.operation = 'DIFFERENCE'
        b.object = cut
        cut.hide_render = True
        obs.append(c)
        for i, x in enumerate((2.3, 3.9, 5.5, 7.1)):
            f = math.sqrt(max(0.05, 1 - ((x - 5.0) / 4.8) ** 2))
            t = prim('toro', hueso, loc=(x, 1.0, 0), rot=(0, 90, 0), major_radius=1.0, minor_radius=0.06,
                     major_segments=72, minor_segments=12)
            t.scale = (6.0 * f * 1.03, 3.4 * f * 1.03, 4.5)
            desplazar(t, 0.12, 0.3, 20 + i)
            obs.append(t)
        for s in (1, -1):
            obs.append(bulto(hierro, (1.9, -0.6, 4.6 * s), (1.2, 1.0, 1.0), 0.1, 0.4, 30))
            obs.append(prim('esfera', vaina, loc=(0.9, -1.2, 4.75 * s), esc=(0.35, 0.25, 0.35)))
            for k in range(2):
                obs.append(cable(hierro, [(6.5, -1.0 - k * 0.6, 4.0 * s - k * s), (8.5, -1.8, 5.8 * s - k * 0.8 * s),
                                          (10.5, -1.0 - k, 7.5 * s)], 0.36 - k * 0.08))
    if pieza in ("todo", "corazon"):
        obs.append(bulto(carne, (1.6, -0.4, 0), (2.2, 2.0, 2.4), 0.25, 0.35, 9))
        obs.append(bulto(carne, (2.0, 0.0, 1.6), (1.3, 1.2, 1.2), 0.2, 0.35, 10))
        obs.append(bulto(carne, (2.0, 0.0, -1.6), (1.3, 1.2, 1.2), 0.2, 0.35, 11))
        obs.append(prim('esfera', iris, loc=(0.0, -1.7, 0.0), esc=(1.0, 0.75, 1.0)))
        obs.append(prim('esfera', pupila, loc=(-0.5, -2.1, 0.0), esc=(0.32, 0.3, 0.2 + 0.28 * (fase % 3))))
        for k in range(6):
            a = math.radians(k * 60 + 30)
            obs.append(cable(cromo, [(1.6, -0.4, 0), (0.9 + 0.9 * math.cos(a), -2.0, 2.2 * math.sin(a)),
                                     (0.6 + 0.5 * math.cos(a), -1.9, 2.1 * math.sin(a))], 0.08))
    if pieza in ("todo", "mandibula_arriba", "mandibula_abajo"):
        for s in ((1,) if pieza == "mandibula_arriba" else (-1,) if pieza == "mandibula_abajo" else (1, -1)):
            piezas = []
            nodos = ((0.2, 3.9, 1.5), (-1.7, 3.5, 1.15), (-3.4, 2.9, 0.9), (-4.9, 2.2, 0.65), (-6.1, 1.5, 0.42))
            for k in range(len(nodos) * 2 - 1):
                a, b = nodos[k // 2], nodos[min(k // 2 + 1, len(nodos) - 1)]
                f = 0.5 if k % 2 else 0.0
                x, z, r = [a[j] * (1 - f) + b[j] * f for j in range(3)]
                piezas.append(bulto(hueso, (x, -0.3, z * s), (r * 1.3, r * 0.8, r * 0.75), 0.1, 0.3, 40 + k, 32))
            for k in range(7):
                piezas.append(prim('cono', cromo, loc=(-0.4 - k * 0.78, -0.55, (2.9 - k * 0.22) * s),
                                   rot=(0 if s > 0 else 180, 0, 0), esc=(0.17, 0.17, 0.7), radius1=1, depth=1))
            piezas.append(prim('esfera', vaina, loc=(-2.4, -1.1, 3.4 * s), esc=(0.25, 0.14, 0.18)))
            g = grupo(piezas)
            g.rotation_euler = (0, math.radians(-abre * 15 * s), 0)
            obs.append(g)
    if pieza == "tentaculo":
        obs.append(bulto(hueso, (0, 0, 0), (0.75, 0.6, 0.6), 0.05, 0.3, 13, 32))
        obs.append(prim('toro', cromo, rot=(0, 90, 0), major_radius=0.55, minor_radius=0.1))
    if pieza == "garra":
        obs.append(bulto(hueso, (0, 0, 0), (0.8, 0.65, 0.65), 0.05, 0.3, 14, 32))
        for s in (1, -1):
            obs.append(prim('cono', cromo, loc=(-0.9, 0, 0.35 * s), rot=(0, -90 + 25 * s, 0), esc=(0.2, 0.2, 1.2),
                            radius1=1, depth=1))
        obs.append(prim('esfera', vaina, loc=(-0.5, -0.5, 0), esc=(0.15, 0.1, 0.15)))
    grupo(obs)


# ---------------------------------------------------------------- qué se saca
def tarea(nombre, fn, u, v, w, h, k, **kw):
    if SOLO and not any(nombre.startswith(s) for s in SOLO):
        return
    nueva_escena()
    fn(**kw)
    camara(u, v, w, h, k)
    render(nombre)


ALABEOS = [-38, -18, 0, 18, 38]        # de subir a bajar
for i, a in enumerate(ALABEOS):
    for l in range(3):
        tarea("nave_%d_%d" % (i, l), nave, -0.5, 0, 56, 26, 8, alabeo=a, llama=l)
for f in range(8):
    tarea("modulo_%d" % f, modulo, 0, 0, 28, 28, 8, fase=f)
for f in range(6):
    tarea("velo_%d" % f, velo, 0, 0, 32, 32, 8, fase=f)
for f in range(8):
    tarea("erizo_%d" % f, erizo, 0, 0, 32, 32, 8, fase=f)
for f in range(4):
    tarea("larva_%d" % f, larva, -0.1, 0, 48, 28, 8, fase=f)
for f in range(2):
    tarea("galeon_%d" % f, galeon, 0, 0, 96, 48, 6, fase=f)
# jefe: todo junto (para la hoja) y por piezas, en el mismo encuadre de 176 x 140
for f in range(3):
    tarea("jefe_corazon_%d" % f, jefe, 1.0, 0, 176, 140, 5, pieza="corazon", fase=f)
tarea("jefe_cuerpo", jefe, 1.0, 0, 176, 140, 5, pieza="cuerpo")
for f, a in enumerate((0.0, 1.0)):
    tarea("jefe_mandibula_arriba_%d" % f, jefe, 1.0, 0, 176, 140, 5, pieza="mandibula_arriba", abre=a)
    tarea("jefe_mandibula_abajo_%d" % f, jefe, 1.0, 0, 176, 140, 5, pieza="mandibula_abajo", abre=a)
tarea("jefe_tentaculo", jefe, 0, 0, 20, 20, 8, pieza="tentaculo")
tarea("jefe_garra", jefe, -0.2, 0, 32, 24, 8, pieza="garra")
tarea("jefe_todo", jefe, 1.0, 0, 176, 140, 5, pieza="todo", fase=2)
