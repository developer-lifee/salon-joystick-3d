"""Utilidades probadas para escenas Blender 5.x (bpy). El arnés ya las deja disponibles: no hace falta importarlas.
Todas resuelven errores que ya ocurrieron (números de LECCIONES.md entre corchetes)."""
import bpy, math
from mathutils import Vector

# ------------------------------------------------------------------ tiempo y curvas (todo es función del cuadro)
def cl(x, a=0., b=1.): return max(a, min(b, x))
def lerp(a, b, u): return a + (b - a) * u
def prog(f, f0, dur): return cl((f - f0) / max(dur, 1e-6))            # 0→1 entre f0 y f0+dur
def suave(u): u = cl(u); return u * u * (3 - 2 * u)                  # ease in-out
def sale(u): u = cl(u); return 1 - (1 - u) ** 3                       # ease out
def entra(u): u = cl(u); return u ** 3                                # ease in
def rebote(u, s=1.7): u = cl(u) - 1; return u * u * ((s + 1) * u + s) + 1
def cuadro(seg, fps=30): return int(round(seg * fps))                 # segundo de la voz → cuadro


# ------------------------------------------------------------------ color y materiales
def lin(h, a=1.0):
    """'#RRGGBB' (sRGB, como en el brief) → color LINEAL para Blender [14]."""
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4) for x in c) + (a,)


def material(nombre, color, rugoso=.5, emision=0.0, imagen=None, escala_img=None, metal=0.0, sss=0.0):
    """Principled con nombres de sockets de Blender 5 [3]. emision ≤ 2 en superficies grandes, ≤ 6 en puntos [6]."""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color); b.inputs["Roughness"].default_value = rugoso; b.inputs["Metallic"].default_value = metal
    if sss: b.inputs["Subsurface Weight"].default_value = sss
    if emision: b.inputs["Emission Color"].default_value = lin(color); b.inputs["Emission Strength"].default_value = emision
    if imagen:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(imagen, check_existing=True)
        if escala_img:
            tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (escala_img,) * 3
            nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], t.inputs[0]); t.projection = "BOX"
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1
        nt.links.new(t.outputs["Color"], mx.inputs[6]); mx.inputs[7].default_value = lin(color); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


def material_imagen(nombre, ruta, emision=0.0):
    """Material para un plano con imagen (p. ej. TEX/factura.png) con transparencia."""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(ruta, check_existing=True)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if emision: nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emision
    b.inputs["Roughness"].default_value = .8
    return m


# ------------------------------------------------------------------ objetos
def _col(): return bpy.context.scene.collection


def _fin(o, nombre, mat, loc, rot, padre, suave_):
    o.name = nombre; o.location = loc; o.rotation_euler = rot
    if padre: o.parent = padre
    if mat: o.data.materials.append(mat)
    if suave_:
        for p in o.data.polygons: p.use_smooth = True
    return o


def esfera(nombre, mat, loc=(0, 0, 0), radios=(1, 1, 1), rot=(0, 0, 0), padre=None):
    """Elipsoide con su tamaño YA aplicado [2]: anima .scale como multiplicador (1 = tamaño original)."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1); o = bpy.context.active_object
    o.scale = radios; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _fin(o, nombre, mat, loc, rot, padre, True)


def caja(nombre, mat, loc=(0, 0, 0), dim=(1, 1, 1), rot=(0, 0, 0), padre=None, bisel=0.0):
    """Caja de dimensiones dim (m) con tamaño aplicado [2]."""
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object
    o.scale = dim; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bisel: md = o.modifiers.new("bisel", "BEVEL"); md.width = bisel; md.segments = 3
    return _fin(o, nombre, mat, loc, rot, padre, bool(bisel))


def cilindro(nombre, mat, loc=(0, 0, 0), radio=.1, alto=1.0, rot=(0, 0, 0), padre=None):
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=radio, depth=alto); o = bpy.context.active_object
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _fin(o, nombre, mat, loc, rot, padre, True)


def plano(nombre, mat, loc=(0, 0, 0), ancho=1.0, alto=1.0, rot=(0, 0, 0), padre=None):
    bpy.ops.mesh.primitive_plane_add(size=1); o = bpy.context.active_object
    o.scale = (ancho, alto, 1); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _fin(o, nombre, mat, loc, rot, padre, False)


def nulo(nombre, loc=(0, 0, 0), padre=None):
    """Vacío para articular (hombro, codo, cuello): emparenta la pieza y rota el vacío."""
    e = bpy.data.objects.new(nombre, None); _col().objects.link(e); e.location = loc
    if padre: e.parent = padre
    return e


def gltf(ruta, loc=(0, 0, 0), rz=0.0, escala=1.0, nombre=None):
    """Importa un glTF bajo UNA raíz [10]. Mueve/rota/escala la raíz. El frente del modelo mira a -Y."""
    antes = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ruta)
    r = nulo(nombre or ruta.split("/")[-1].split(".")[0] + "_raiz", loc)
    for o in set(bpy.data.objects) - antes:
        if o.parent is None and o is not r: o.parent = r
    r.rotation_euler = (0, 0, rz); r.scale = (escala,) * 3
    return r


def visible(o, si):
    """Oculta/muestra en render un objeto y sus hijos [9][12]."""
    for x in [o] + list(o.children_recursive): x.hide_render = not si; x.hide_viewport = not si


# ------------------------------------------------------------------ cámara
def camara(nombre="Camara", lente=60):
    """Cámara vertical lista: lente 60 mm, sensor vertical 36 mm, asignada a la escena."""
    d = bpy.data.cameras.new(nombre); d.lens = lente; d.sensor_fit = "VERTICAL"; d.sensor_height = 36; d.clip_start = .05; d.clip_end = 200
    c = bpy.data.objects.new(nombre, d); _col().objects.link(c); bpy.context.scene.camera = c
    return c


def mirar(cam, objetivo):
    """Apunta la cámara al punto objetivo sin rodar el horizonte [1]. Úsala en animar(f) tras mover la cámara."""
    cam.rotation_mode = "XYZ"
    cam.rotation_euler = (Vector(objetivo) - cam.location).to_track_quat("-Z", "Y").to_euler()


def orbita(objetivo, distancia, azimut_grados, altura):
    """Posición de cámara alrededor de un objetivo. azimut 0 = delante (-Y), positivo hacia +X."""
    a = math.radians(azimut_grados); o = Vector(objetivo)
    return Vector((o.x + math.sin(a) * distancia, o.y - math.cos(a) * distancia, o.z + altura))


def distancia_para(alto_m, lente=60, sensor=36, relleno=.6):
    """Distancia a la que un objeto de alto_m ocupa `relleno` del alto del cuadro vertical."""
    return alto_m / relleno * lente / sensor


# ------------------------------------------------------------------ luz y mundo
def mundo(color="#1A1626", fuerza=.25):
    """Fondo. fuerza ≤ 0.3 para que no aplane la luz [15]."""
    w = bpy.data.worlds.new("Mundo"); w.use_nodes = True; bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = lin(color); bg.inputs["Strength"].default_value = fuerza; bpy.context.scene.world = w
    return w


def luz(nombre, tipo="AREA", loc=(0, 0, 3), potencia=150, color="#FFFFFF", tam=1.0, objetivo=None):
    """Luz con valores sensatos [15]. AREA principal 100–200 W, relleno 50–90 W, POINT de lámpara 20–40 W."""
    d = bpy.data.lights.new(nombre, tipo); d.energy = potencia; d.color = lin(color)[:3]
    if tipo == "AREA": d.size = tam
    if tipo in ("POINT", "SPOT"): d.shadow_soft_size = .1 * tam
    o = bpy.data.objects.new(nombre, d); _col().objects.link(o); o.location = loc
    if objetivo is not None: o.rotation_euler = (Vector(objetivo) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def tres_puntos(centro, calido="#FFC88A", frio="#8FB4FF", escala=1.0):
    """Principal cálida (frente-izq), relleno frío (frente-der), contraluz (atrás-arriba) para un personaje en `centro`."""
    c = Vector(centro)
    return (luz("Principal", "AREA", c + Vector((-1.6, -2.0, 1.6)), 160 * escala, calido, 1.2, c),
            luz("Relleno", "AREA", c + Vector((1.8, -1.6, .8)), 60 * escala, frio, 1.5, c),
            luz("Contraluz", "AREA", c + Vector((.4, 1.6, 2.0)), 110 * escala, "#FFFFFF", .8, c))


# ------------------------------------------------------------------ chequeo de encuadre (lo usa el arnés; también puedes llamarlo)
def en_cuadro(cam, objs, escena=None):
    """→ (fracción de esquinas visibles, alto relativo en cuadro 0–1, tapado: bool). Para detectar [1][4][5]."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = escena or bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    pts = []
    for o in objs:
        for x in [o] + list(o.children_recursive):
            if x.type == "MESH" and not x.hide_render: pts += [x.matrix_world @ Vector(v) for v in x.bound_box]
    if not pts: return 0.0, 0.0, False
    pr = [world_to_camera_view(sc, cam, p) for p in pts]
    dentro = sum(1 for p in pr if 0 <= p.x <= 1 and 0 <= p.y <= 1 and p.z > 0) / len(pr)
    ys = [cl(p.y) for p in pr if p.z > 0]; alto = (max(ys) - min(ys)) if ys else 0.0
    cen = sum(pts, Vector()) / len(pts); ori = cam.matrix_world.translation; d = cen - ori
    hit, loc, _, _, ob, _ = sc.ray_cast(dg, ori, d.normalized(), distance=d.length * .98)
    raiz = {x.name for o in objs for x in [o] + list(o.children_recursive)}
    tapado = bool(hit and ob and ob.name not in raiz and (loc - ori).length < d.length * .7)
    return dentro, alto, tapado
