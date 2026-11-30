"""Lumi: Ray Tracing Laser — 3D Epilogue Cutscene for Blender 5.3.0
Usage:
  blender -b -P render_lumi_epilogue.py -- <out_dir> <test|all>
"""
import bpy
import math
import os
import random
import sys
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:]
OUT_DIR = argv[0]
MODE = argv[1] if len(argv) > 1 else "all"
os.makedirs(OUT_DIR, exist_ok=True)

FPS = 24
TOTAL_FRAMES = 360  # 15.0 seconds


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def smoothstep(x):
    x = clamp(x)
    return x * x * (3.0 - 2.0 * x)


def lerp(a, b, t):
    return a + (b - a) * t


def lerp3(a, b, t):
    return (lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t))


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = TOTAL_FRAMES
scene.render.fps = FPS
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"

engines = [e.identifier for e in scene.render.bl_rna.properties["engine"].enum_items]
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in engines else ("BLENDER_EEVEE" if "BLENDER_EEVEE" in engines else engines[0])

eevee = scene.eevee
if hasattr(eevee, "taa_render_samples"):
    eevee.taa_render_samples = 24
if hasattr(eevee, "use_raytracing"):
    eevee.use_raytracing = True
if hasattr(eevee, "use_ssr"):
    eevee.use_ssr = True

# Rich contrast, zero wash-out
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - High Contrast"
except Exception:
    pass
scene.view_settings.exposure = -0.55

# Sky shader with horizon gradient (dark midnight -> warm golden sunset/sunrise)
world = bpy.data.worlds.new("LumiWorld")
scene.world = world
wnt = world.node_tree
wnt.nodes.clear()
w_out = wnt.nodes.new("ShaderNodeOutputWorld")
w_bg = wnt.nodes.new("ShaderNodeBackground")
w_tex = wnt.nodes.new("ShaderNodeTexCoord")
w_sep = wnt.nodes.new("ShaderNodeSeparateXYZ")
w_ramp = wnt.nodes.new("ShaderNodeValToRGB")
w_ramp.color_ramp.elements[0].position = 0.0
w_ramp.color_ramp.elements[0].color = (0.04, 0.02, 0.09, 1.0)  # horizon
w_ramp.color_ramp.elements[1].position = 0.45
w_ramp.color_ramp.elements[1].color = (0.008, 0.012, 0.035, 1.0)  # zenith
wnt.links.new(w_tex.outputs["Generated"], w_sep.inputs["Vector"])
wnt.links.new(w_sep.outputs["Z"], w_ramp.inputs["Fac"])
wnt.links.new(w_ramp.outputs["Color"], w_bg.inputs["Color"])
wnt.links.new(w_bg.outputs["Background"], w_out.inputs["Surface"])


def make_mat(name, base_color=(0.5, 0.5, 0.5, 1.0), roughness=0.4, metallic=0.0,
             emit_color=None, emit_strength=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Coat Weight" in bsdf.inputs and coat > 0:
        bsdf.inputs["Coat Weight"].default_value = coat
        bsdf.inputs["Coat Roughness"].default_value = 0.06
    if "Emission Color" in bsdf.inputs and emit_color is not None:
        bsdf.inputs["Emission Color"].default_value = emit_color
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return m


def add_sphere(name, mat, loc=(0, 0, 0), scale=(1, 1, 1), seg=36):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(12, seg // 2), radius=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    if mat:
        o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def add_box(name, mat, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=2.0, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    if mat:
        o.data.materials.append(mat)
    if bevel > 0:
        bm = o.modifiers.new("Bevel", "BEVEL")
        bm.width = bevel
        bm.segments = 2
        bpy.ops.object.shade_smooth()
    return o


def add_cyl(name, mat, loc=(0, 0, 0), radius=1.0, depth=2.0, rot=(0, 0, 0), verts=36):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if mat:
        o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


def add_torus(name, mat, loc=(0, 0, 0), major=4.0, minor=0.12, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=56, minor_segments=16, major_radius=major, minor_radius=minor, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if mat:
        o.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return o


# Materials (rich, saturated colors with controlled emission)
mat_floor = make_mat("WetObsidianFloor", base_color=(0.015, 0.020, 0.038, 1.0), roughness=0.04, metallic=0.45, coat=0.6)
mat_terrace = make_mat("CrystalTerrace", base_color=(0.04, 0.08, 0.16, 1.0), roughness=0.10, metallic=0.7, coat=0.5)
mat_pillar_dark = make_mat("PillarObsidian", base_color=(0.018, 0.022, 0.04, 1.0), roughness=0.22, metallic=0.75)
mat_neon_cyan = make_mat("NeonCyan", base_color=(0.02, 0.85, 1.0, 1.0), roughness=0.2,
                         emit_color=(0.02, 0.85, 1.0, 1.0), emit_strength=3.8)
mat_neon_magenta = make_mat("NeonMagenta", base_color=(1.0, 0.10, 0.55, 1.0), roughness=0.2,
                            emit_color=(1.0, 0.10, 0.55, 1.0), emit_strength=3.6)

# Lumi materials — rich glowing emerald green slime + cyan crest
mat_lumi_body = make_mat("LumiSlime", base_color=(0.03, 0.78, 0.22, 1.0), roughness=0.10, metallic=0.05,
                         emit_color=(0.04, 0.90, 0.28, 1.0), emit_strength=0.65, coat=0.8)
mat_lumi_crest = make_mat("LumiCrest", base_color=(0.08, 0.88, 1.0, 1.0), roughness=0.12,
                          emit_color=(0.08, 0.88, 1.0, 1.0), emit_strength=2.2, coat=0.5)
mat_eye_white = make_mat("EyeWhite", base_color=(0.95, 0.98, 1.0, 1.0), roughness=0.1,
                         emit_color=(0.8, 0.95, 0.9, 1.0), emit_strength=0.35)
mat_eye_pupil = make_mat("EyePupil", base_color=(0.01, 0.02, 0.03, 1.0), roughness=0.05)

# Umbra materials — pitch-black obsidian plates + glowing core
mat_umbra_armor = make_mat("UmbraArmor", base_color=(0.012, 0.012, 0.022, 1.0), roughness=0.18, metallic=0.9,
                           emit_color=(0.35, 0.05, 0.85, 1.0), emit_strength=0.25, coat=0.4)
mat_umbra_core = make_mat("UmbraCore", base_color=(0.55, 0.08, 1.0, 1.0), roughness=0.1,
                          emit_color=(0.55, 0.08, 1.0, 1.0), emit_strength=4.5)
mat_chrono_beam = make_mat("ChronoBeam", base_color=(0.25, 0.92, 1.0, 1.0), roughness=0.1,
                           emit_color=(0.35, 0.92, 1.0, 1.0), emit_strength=5.5)
mat_horizon_ring = make_mat("HorizonRing", base_color=(1.0, 0.72, 0.15, 1.0), roughness=0.15,
                            emit_color=(1.0, 0.72, 0.15, 1.0), emit_strength=5.0)
mat_mote = make_mat("GoldenMote", base_color=(1.0, 0.82, 0.25, 1.0), roughness=0.1,
                    emit_color=(1.0, 0.82, 0.25, 1.0), emit_strength=4.2)

# Environment
add_box("WetFloor", mat_floor, loc=(0, 0, -0.25), scale=(80, 80, 0.25))
add_cyl("CrystalDais", mat_terrace, loc=(0, -3.5, 0.12), radius=3.2, depth=0.24, verts=48)
add_torus("DaisRim", mat_neon_cyan, loc=(0, -3.5, 0.24), major=3.18, minor=0.05)

for sx in (-1.0, 1.0):
    for py in (-2.0, 4.0, 10.0, 16.0):
        px = sx * 7.8
        add_box(f"Pillar_{sx}_{py}", mat_pillar_dark, loc=(px, py, 4.5), scale=(0.60, 0.60, 4.5), bevel=0.05)
        strip_mat = mat_neon_cyan if int(abs(py)) % 4 == 0 else mat_neon_magenta
        add_box(f"PillarStrip_{sx}_{py}", strip_mat, loc=(px - sx * 0.62, py, 4.5), scale=(0.05, 0.12, 4.2))

rainbow_hex = [
    (1.0, 0.12, 0.22, 1.0),
    (1.0, 0.45, 0.08, 1.0),
    (1.0, 0.82, 0.10, 1.0),
    (0.10, 0.88, 0.35, 1.0),
    (0.08, 0.78, 1.0, 1.0),
    (0.55, 0.18, 1.0, 1.0),
]
for idx, col_rgba in enumerate(rainbow_hex):
    arch_mat = make_mat(f"RainbowArch_{idx}", base_color=col_rgba, roughness=0.2,
                        emit_color=col_rgba, emit_strength=2.4)
    add_torus(f"SanctuaryArch_{idx}", arch_mat,
              loc=(0, 19.0 + idx * 3.8, 0.3),
              major=9.5 + idx * 0.85, minor=0.16,
              rot=(math.radians(90), 0, 0))

# Dark metallic city spires + glowing beacon tops
city_body_mat = make_mat("CitySpireBody", base_color=(0.025, 0.035, 0.07, 1.0), roughness=0.28, metallic=0.8)
city_win_mat = make_mat("CityWindow", base_color=(0.1, 0.75, 1.0, 1.0), roughness=0.2,
                        emit_color=(1.0, 0.75, 0.25, 1.0), emit_strength=0.3)
rng = random.Random(42)
for i in range(26):
    cx = rng.uniform(-36, 36)
    cy = rng.uniform(28, 52)
    if abs(cx) < 5.5:
        cx += 8.0 if cx >= 0 else -8.0
    ch = rng.uniform(4.0, 14.0)
    bw = rng.uniform(0.8, 1.7)
    add_box(f"Spire_{i}", city_body_mat, loc=(cx, cy, ch * 0.5), scale=(bw, bw, ch * 0.5))
    add_box(f"SpireCrown_{i}", city_win_mat, loc=(cx, cy, ch + 0.15), scale=(bw * 0.75, bw * 0.75, 0.18))

# Lumi (foreground hero)
lumi_root = bpy.data.objects.new("LumiRoot", None)
scene.collection.objects.link(lumi_root)
lumi_root.location = (0.0, -3.5, 0.24)

lumi_body = add_sphere("LumiBody", mat_lumi_body, loc=(0, 0, 0.62), scale=(0.74, 0.70, 0.60), seg=36)
lumi_body.parent = lumi_root
lumi_crest = add_sphere("LumiCrest", mat_lumi_crest, loc=(0, -0.05, 1.18), scale=(0.22, 0.32, 0.16), seg=24)
lumi_crest.parent = lumi_root
for sx in (-1.0, 1.0):
    ew = add_sphere(f"LumiEyeW_{sx}", mat_eye_white, loc=(sx * 0.23, 0.58, 0.70), scale=(0.13, 0.08, 0.15), seg=18)
    ew.parent = lumi_root
    ep = add_sphere(f"LumiEyeP_{sx}", mat_eye_pupil, loc=(sx * 0.23, 0.64, 0.70), scale=(0.065, 0.04, 0.085), seg=16)
    ep.parent = lumi_root

# Umbra (Colossal Golem)
umbra_root = bpy.data.objects.new("UmbraRoot", None)
scene.collection.objects.link(umbra_root)
umbra_root.location = (0.0, 5.5, 0.0)

umbra_core = add_sphere("UmbraCore", mat_umbra_core, loc=(0, 0, 2.75), scale=(0.68, 0.68, 0.68), seg=32)
umbra_core.parent = umbra_root

umbra_plates = []
plate_specs = [
    ((0.0, -0.78, 2.75), (0.95, 0.30, 0.85), (0.1, 0, 0)),
    ((0.0, 0.78, 2.75), (0.95, 0.30, 0.85), (-0.1, 0, 0)),
    ((-1.65, 0.0, 3.60), (0.72, 0.65, 0.70), (0.15, -0.35, 0.2)),
    ((1.65, 0.0, 3.60), (0.72, 0.65, 0.70), (0.15, 0.35, -0.2)),
    ((0.0, 0.0, 4.30), (0.58, 0.55, 0.68), (0.0, 0.0, 0.78)),
    ((-2.05, -0.20, 2.25), (0.42, 0.42, 0.88), (0.2, 0.15, 0)),
    ((2.05, -0.20, 2.25), (0.42, 0.42, 0.88), (0.2, -0.15, 0)),
    ((-0.72, 0.0, 1.05), (0.46, 0.46, 0.88), (0, 0.08, 0)),
    ((0.72, 0.0, 1.05), (0.46, 0.46, 0.88), (0, -0.08, 0)),
]
for idx, (loc, sc_xyz, rot_xyz) in enumerate(plate_specs):
    p = add_box(f"UmbraPlate_{idx}", mat_umbra_armor, loc=loc, scale=sc_xyz, rot=rot_xyz, bevel=0.08)
    p.parent = umbra_root
    dir_out = Vector((loc[0], loc[1] - 0.1, max(0.3, loc[2] - 2.3))).normalized()
    umbra_plates.append((p, Vector(loc), Vector(sc_xyz), Vector(rot_xyz), dir_out, idx))

for idx in range(12):
    ang = idx * (2 * math.pi / 12.0)
    r = 2.95
    loc = (math.cos(ang) * r, math.sin(ang) * r, 2.6 + (idx % 3) * 0.7)
    sc_xyz = (0.18, 0.18, 0.55)
    p = add_box(f"UmbraShard_{idx}", mat_umbra_armor, loc=loc, scale=sc_xyz,
                rot=(0.4 * idx, 0.3 * idx, ang), bevel=0.04)
    p.parent = umbra_root
    dir_out = Vector((math.cos(ang), math.sin(ang), 0.75)).normalized()
    umbra_plates.append((p, Vector(loc), Vector(sc_xyz), Vector((0.4 * idx, 0.3 * idx, ang)), dir_out, idx + 20))

# Chrono-Core sky beam (base radius = 1.0) & horizon wave
beam = add_cyl("ChronoBeam", mat_chrono_beam, loc=(0, 5.5, 22.0), radius=1.0, depth=44.0, verts=36)
horizon_ring = add_torus("HorizonRing", mat_horizon_ring, loc=(0, 5.5, 0.32), major=1.2, minor=0.10)

# Floating golden motes
motes = []
for i in range(45):
    mx = rng.uniform(-9.0, 9.0)
    my = rng.uniform(-6.0, 14.0)
    mz = rng.uniform(0.5, 6.5)
    m = add_sphere(f"Mote_{i}", mat_mote, loc=(mx, my, mz), scale=(0.065, 0.065, 0.065), seg=10)
    motes.append((m, Vector((mx, my, mz)), rng.uniform(0.6, 1.8), rng.uniform(0, 6.28)))


def add_point(name, loc, energy, color=(1, 1, 1), radius=0.8):
    ld = bpy.data.lights.new(name, type="POINT")
    ld.energy = energy
    ld.color = color
    ld.shadow_soft_size = radius
    lo = bpy.data.objects.new(name, ld)
    lo.location = loc
    scene.collection.objects.link(lo)
    return ld, lo


def add_sun(name, energy, color, rot_deg):
    ld = bpy.data.lights.new(name, type="SUN")
    ld.energy = energy
    ld.color = color
    lo = bpy.data.objects.new(name, ld)
    lo.rotation_euler = tuple(math.radians(a) for a in rot_deg)
    scene.collection.objects.link(lo)
    return ld, lo


lumi_light, _ = add_point("LumiGlow", (0, -3.5, 1.6), 95.0, (0.15, 1.0, 0.45), 0.7)
lumi_fill, _ = add_point("LumiFrontFill", (-1.5, -6.2, 2.2), 140.0, (0.75, 0.95, 1.0), 1.4)
umbra_light, _ = add_point("UmbraLight", (0, 5.5, 3.0), 280.0, (0.55, 0.15, 1.0), 1.2)
key_sun, _ = add_sun("DawnSun", 0.35, (1.0, 0.78, 0.45), (58, 12, 22))
rim_light, _ = add_point("SanctuaryRim", (0, 14.0, 7.0), 500.0, (0.20, 0.80, 1.0), 2.5)

# Camera + Track-to target
cam_data = bpy.data.cameras.new("CinematicCam")
cam_data.lens = 30.0
cam_obj = bpy.data.objects.new("CinematicCam", cam_data)
scene.collection.objects.link(cam_obj)
scene.camera = cam_obj

cam_target = bpy.data.objects.new("CamTarget", None)
scene.collection.objects.link(cam_target)
track = cam_obj.constraints.new(type="TRACK_TO")
track.target = cam_target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

umbra_armor_bsdf = mat_umbra_armor.node_tree.nodes["Principled BSDF"]
umbra_core_bsdf = mat_umbra_core.node_tree.nodes["Principled BSDF"]
city_win_bsdf = city_win_mat.node_tree.nodes["Principled BSDF"]


def apply_frame(frame):
    redemption = smoothstep((frame - 32) / 105.0)
    beam_rise = smoothstep((frame - 115) / 65.0)
    dawn = smoothstep((frame - 135) / 145.0)

    # Sky horizon & zenith transition
    w_ramp.color_ramp.elements[0].color = (*lerp3((0.03, 0.015, 0.08), (0.85, 0.38, 0.16), dawn), 1.0)
    w_ramp.color_ramp.elements[1].color = (*lerp3((0.008, 0.012, 0.035), (0.10, 0.18, 0.42), dawn), 1.0)
    w_bg.inputs["Strength"].default_value = lerp(0.55, 1.20, dawn)

    # Umbra: obsidian dark plates -> warm golden fissures -> dissolving shards
    armor_emit_col = lerp3((0.28, 0.04, 0.70), (1.0, 0.65, 0.12), redemption)
    umbra_armor_bsdf.inputs["Emission Color"].default_value = (*armor_emit_col, 1.0)
    umbra_armor_bsdf.inputs["Emission Strength"].default_value = lerp(0.06, 0.65, redemption)

    core_col = lerp3((0.50, 0.08, 1.0), (1.0, 0.84, 0.25), redemption)
    umbra_core_bsdf.inputs["Emission Color"].default_value = (*core_col, 1.0)
    umbra_core_bsdf.inputs["Emission Strength"].default_value = lerp(4.0, 8.5, redemption)
    core_sc = 0.68 + 0.34 * redemption
    umbra_core.scale = (core_sc, core_sc, core_sc)
    umbra_core.location = (0, 0, 2.75 + 0.55 * redemption)

    for p, base_loc, base_sc, base_rot, dir_out, idx in umbra_plates:
        explode = smoothstep((frame - (28 + (idx % 7) * 5)) / 100.0)
        float_up = explode * (1.8 + (idx % 4) * 0.65) + 0.14 * math.sin(frame * 0.08 + idx)
        p.location = base_loc + dir_out * (explode * 4.4) + Vector((0, 0, float_up))
        p.rotation_euler = (
            base_rot.x + explode * (0.8 + 0.15 * (idx % 5)),
            base_rot.y + explode * (1.1 - 0.2 * (idx % 3)),
            base_rot.z + explode * 1.4,
        )
        shrink = max(0.05, 1.0 - explode * 0.72)
        p.scale = (base_sc.x * shrink, base_sc.y * shrink, base_sc.z * shrink)
        fade = max(0.0, 1.0 - smoothstep((frame - 145) / 85.0))
        p.visible_camera = fade > 0.08

    # Chrono-Core sky beam & horizon wave
    beam_r = lerp(0.01, 0.62, beam_rise) * (1.0 - 0.45 * smoothstep((frame - 255) / 80.0))
    beam.scale = (beam_r, beam_r, 1.0)
    beam.visible_camera = beam_rise > 0.02

    ring_progress = clamp((frame - 130) / 135.0)
    ring_scale = 1.0 + ring_progress * 32.0
    horizon_ring.scale = (ring_scale, ring_scale, 1.0)
    horizon_ring.visible_camera = 0.01 < ring_progress < 0.98

    city_win_bsdf.inputs["Emission Strength"].default_value = lerp(0.3, 3.2, dawn)
    key_sun.energy = lerp(0.35, 3.2, dawn)
    umbra_light.color = lerp3((0.55, 0.12, 1.0), (1.0, 0.78, 0.28), redemption)
    umbra_light.energy = lerp(280.0, 1100.0, redemption) * (1.0 - 0.35 * dawn)

    # Lumi animation (gentle bounce + turns to face camera/horizon in Act 3)
    hop = abs(math.sin(frame * 0.14)) * 0.16 if frame > 235 else 0.04 * math.sin(frame * 0.12)
    lumi_root.location = (0.0, -3.5, 0.24 + hop)
    squash = 1.0 - 0.05 * math.sin(frame * 0.14)
    lumi_body.scale = (0.74 / math.sqrt(squash), 0.70 / math.sqrt(squash), 0.60 * squash)
    lumi_root.rotation_euler = (0, 0, lerp(0.0, math.radians(150.0), smoothstep((frame - 215) / 50.0)))

    for m, base_p, spd, ph in motes:
        rise = ((frame * 0.025 * spd) % 7.0)
        m.location = (
            base_p.x + 0.35 * math.sin(frame * 0.06 + ph),
            base_p.y + 0.35 * math.cos(frame * 0.05 + ph),
            (base_p.z + rise) % 7.5 + 0.4,
        )
        m.visible_camera = (frame > 30)

    # 3 Continuous Camera Acts
    if frame <= 120:
        # Act 1: Frame Lumi in foreground + Umbra towering ahead
        a = smoothstep((frame - 1) / 119.0)
        cam_obj.location = lerp3((-3.0, -8.4, 2.05), (2.0, -7.8, 2.45), a)
        cam_target.location = lerp3((0.0, 0.8, 1.85), (0.0, 4.2, 2.55), a)
        cam_data.lens = lerp(29.0, 26.0, a)
    elif frame <= 240:
        # Act 2: Sweeping crane up showing Chrono-Core beam + illuminated city & rainbow arches
        a = smoothstep((frame - 121) / 119.0)
        cam_obj.location = lerp3((1.8, -7.2, 2.35), (8.2, -12.0, 7.6), a)
        cam_target.location = lerp3((0.0, 4.5, 2.7), (0.0, 14.0, 4.2), a)
        cam_data.lens = lerp(26.0, 24.0, a)
    else:
        # Act 3: Hero orbit around Lumi on crystal dais overlooking the restored sunrise world
        a = smoothstep((frame - 241) / 119.0)
        ang = lerp(-0.55, 0.45, a)
        cam_obj.location = (math.sin(ang) * 4.5, -3.5 - math.cos(ang) * 4.5, lerp(2.15, 1.70, a))
        cam_target.location = lerp3((0.0, -2.5, 1.15), (0.0, 4.5, 1.5), a)
        cam_data.lens = lerp(28.0, 34.0, a)


test_frames = [60, 180, 300] if MODE == "test" else list(range(1, TOTAL_FRAMES + 1))

for f in test_frames:
    scene.frame_set(f)
    apply_frame(f)
    scene.render.filepath = os.path.join(OUT_DIR, f"frame_{f:04d}.png")
    bpy.ops.render.render(write_still=True)

print("DONE_BLENDER_RENDER", MODE, len(test_frames))
