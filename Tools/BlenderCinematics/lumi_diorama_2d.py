"""Cinemática 2D Cel-Shaded / Diorama (15 s = 360 cuadros a 24 fps) usando toon3d.py de kit-diorama-animal.
Uso:
  blender -b -P lumi_diorama_2d.py -- prueba 45,165,295
  blender -b -P lumi_diorama_2d.py -- final todo
"""
import math, os, sys
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toon3d
from toon3d import Kit, clamp, lerp, rampa, seno, cub, pop

args = sys.argv[sys.argv.index("--") + 1:]
OUT_DIR = args[0]
FRAMES_ARG = args[1] if len(args) > 1 else "todo"

# Configurar Kit en 1280x720 (landscape) con estilo cel-shaded + Freestyle 2D
k = Kit({"escala": 0.65, "samples": 6}, cielo="#0E1A30", sol_dir=(-.45, -.75, 1.0))
sc = k.sc
sc.render.resolution_x = int(1280 * 0.65)
sc.render.resolution_y = int(720 * 0.65)
sc.render.fps = 24
k.cam_d.lens = 36
k.cam_d.sensor_fit = 'HORIZONTAL'
k.cam_d.sensor_width = 36

# Materiales Toon (con sombras nítidas y contorno Freestyle) + Planos Emisivos
m_tierra1 = k.toon("Tierra1", "#1B2840", sombra=.68)
m_tierra2 = k.toon("Tierra2", "#121C2E", sombra=.68)
m_piso    = k.toon("Piso", "#263B5E", sombra=.74)
m_agua    = k.plano("Agua", "#1488B8", fuerza=1.15)
m_lumi    = k.toon("Lumi", "#1CE848", sombra=.75)
m_cresta  = k.plano("Cresta", "#30F2FF", fuerza=1.6)
m_visor   = k.toon("Visor", "#141824", sombra=.70)
m_ojo     = k.plano("Ojo", "#FFFFFF", fuerza=2.2)
m_ala     = k.plano("Ala", "#55F6FF", fuerza=1.45, alfa=0.82)
m_umbra   = k.toon("Umbra", "#282E42", sombra=.65)
m_placa   = k.toon("Placa", "#161924", sombra=.60)
m_nuc_mal = k.plano("NucMal", "#B838FF", fuerza=2.6)
m_nuc_ok  = k.plano("NucOk", "#FFD447", fuerza=2.8)
m_haz     = k.plano("Haz", "#35F6FF", fuerza=3.0)
m_marco   = k.toon("Marco", "#D0DCEB", sombra=.78)
m_espejo  = k.plano("Espejo", "#2298D8", fuerza=1.1)
m_chrono  = k.plano("Chrono", "#78FAFF", fuerza=2.8)
m_sol     = k.plano("Sol", "#FFD666", fuerza=2.4)
m_arco = [
    k.toon("Arco0", "#FF4A6E", sombra=.76),
    k.toon("Arco1", "#FFB838", sombra=.76),
    k.toon("Arco2", "#32E882", sombra=.76),
    k.toon("Arco3", "#648CFF", sombra=.76),
]

import bpy

def mirar(cam, obj):
    cam.rotation_mode = 'XYZ'
    cam.rotation_euler = (Vector(obj) - cam.location).to_track_quat('-Z', 'Y').to_euler()

def vis(obj, flag):
    for o in [obj] + list(obj.children_recursive):
        o.hide_render = not flag
        o.hide_viewport = not flag

def diorama_isla(pref, cx, cy):
    """Bloque de diorama flotante con estratos visibles (estilo kit-diorama-animal)."""
    objs = [
        k.caja(f"{pref}_E1", cx - 6.5, cy - 6.5, -1.2, cx + 6.5, cy + 6.5, -0.45, m_tierra2),
        k.caja(f"{pref}_E2", cx - 6.7, cy - 6.7, -0.45, cx + 6.7, cy + 6.7, 0.0, m_tierra1),
        k.caja(f"{pref}_Piso", cx - 6.8, cy - 6.8, 0.0, cx + 6.8, cy + 6.8, 0.25, m_piso),
    ]
    return k.grupo(f"{pref}_Isla", (cx, cy, 0), objs)

def hacer_lumi(pref, x, y, z):
    cuerpo = k.esfera(f"{pref}_C", 0.42, m_lumi)
    cuerpo.scale = (0.95, 0.95, 1.15); cuerpo.location = (x, y, z + 0.52)
    cab = k.esfera(f"{pref}_H", 0.31, m_lumi)
    cab.scale = (1.0, 0.95, 0.95); cab.location = (x, y, z + 1.15)
    cresta = k.caja(f"{pref}_Cr", x - .06, y - .12, z + 1.38, x + .06, y + .22, z + 1.62, m_cresta, linea=False)
    visor = k.caja(f"{pref}_Vis", x - .18, y - .30, z + 1.07, x + .18, y - .18, z + 1.24, m_visor)
    oL = k.esfera(f"{pref}_OL", .045, m_ojo, linea=False); oL.location = (x - .09, y - .31, z + 1.16)
    oR = k.esfera(f"{pref}_OR", .045, m_ojo, linea=False); oR.location = (x + .09, y - .31, z + 1.16)
    bL = k.caja(f"{pref}_BL", x - .52, y - .08, z + .45, x - .38, y + .08, z + .88, m_lumi)
    bR = k.caja(f"{pref}_BR", x + .38, y - .25, z + .55, x + .52, y + .05, z + .92, m_lumi)
    alaL = k.caja(f"{pref}_AL", x - .95, y + .18, z + .65, x - .28, y + .26, z + 1.02, m_ala, linea=False)
    alaR = k.caja(f"{pref}_AR", x + .28, y + .18, z + .65, x + .95, y + .26, z + 1.02, m_ala, linea=False)
    raiz = k.grupo(f"{pref}_Raiz", (x, y, z), [cuerpo, cab, cresta, visor, oL, oR, bL, bR, alaL, alaR])
    return raiz, alaL, alaR

# ==============================================================================
# SET 1 (X = 0): LA REDENCIÓN DE UMBRA & SUBMUNDO
# ==============================================================================
isla1 = diorama_isla("S1", 0, 0)
agua1 = k.caja("S1_Agua", -3.4, -0.5, 0.20, 3.4, 4.2, 0.28, m_agua, linea=False, bisel=False)
cols1 = [k.caja(f"S1_Col{i}", cx - .35, cy - .35, 0.25, cx + .35, cy + .35, 3.8, m_marco)
         for i, (cx, cy) in enumerate([(-4.8, -1.5), (4.8, -1.5), (-4.8, 4.5), (4.8, 4.5)])]

lumi1, l1_aL, l1_aR = hacer_lumi("L1", -2.2, -2.0, 0.25)
lumi1.rotation_euler = (0, 0, -0.62)

# Umbra
u_torso = k.caja("U_T", 1.3, 1.3, 0.65, 2.1, 1.9, 1.75, m_umbra)
u_cab = k.esfera("U_H", 0.34, m_umbra); u_cab.location = (1.7, 1.6, 2.05)
u_mal = k.esfera("U_Mal", 0.26, m_nuc_mal, linea=False); u_mal.location = (1.62, 1.45, 1.25)
u_ok  = k.esfera("U_Ok", 0.28, m_nuc_ok, linea=False); u_ok.location = (1.62, 1.45, 1.25)
umbra_raiz = k.grupo("Umbra_Raiz", (1.7, 1.6, 0.25), [u_torso, u_cab, u_mal, u_ok])
umbra_raiz.rotation_euler = (0, 0, 2.52)

placas = []
p_offs = [(-0.48, -0.25, 1.15), (0.48, -0.25, 1.15), (-0.42, 0.25, 1.35), (0.42, 0.25, 1.35), (0, -0.34, 0.85), (0, 0.30, 1.65)]
for idx, (ox, oy, oz) in enumerate(p_offs):
    pl = k.caja(f"Placa_{idx}", 1.7 + ox - .18, 1.6 + oy - .10, 0.25 + oz - .22,
                1.7 + ox + .18, 1.6 + oy + .10, 0.25 + oz + .22, m_placa)
    placas.append((pl, Vector((1.7 + ox, 1.6 + oy, 0.25 + oz))))

haz1 = k.cil("Haz1", 0, 0, 1.0, 0.075, 1.0, m_haz, seg=16, linea=False)
set1 = k.grupo("Set1", (0, 0, 0), [isla1, agua1, lumi1, umbra_raiz, haz1] + cols1 + [p[0] for p in placas])

# ==============================================================================
# SET 2 (X = 80): EL PULSO DEL CHRONO-CORE Y EL PORTAL ESPEJO
# ==============================================================================
isla2 = diorama_isla("S2", 80, 0)
mL = k.caja("S2_ML", 80 - 2.7, 3.5, 0.25, 80 - 2.2, 4.1, 4.6, m_marco)
mR = k.caja("S2_MR", 80 + 2.2, 3.5, 0.25, 80 + 2.7, 4.1, 4.6, m_marco)
mT = k.caja("S2_MT", 80 - 2.8, 3.45, 4.5, 80 + 2.8, 4.15, 5.0, m_marco)
esp2 = k.caja("S2_Esp", 80 - 2.2, 3.72, 0.30, 80 + 2.2, 3.88, 4.5, m_espejo, linea=False, bisel=False)
arcos2 = [k.caja(f"S2_Arc{i}", 80 + cx - .3, 5.2, 0.25, 80 + cx + .3, 5.8, 4.8, m_arco[i])
          for i, cx in enumerate((-4.6, -3.4, 3.4, 4.6))]
lumi2, l2_aL, l2_aR = hacer_lumi("L2", 80, -1.6, 0.25)
lumi2.rotation_euler = (0, 0, math.pi)
chrono2 = k.esfera("Chrono2", 0.30, m_chrono, linea=False); chrono2.location = (80, -0.9, 2.05)

bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.06, major_segments=36, minor_segments=10)
pulso2 = bpy.context.active_object; pulso2.name = "Pulso2"
pulso2.data.materials.append(m_chrono)
for f_ in pulso2.data.polygons: f_.use_smooth = True
pulso2.location = (80, -0.9, 2.05); pulso2.rotation_euler = (math.pi / 2, 0, 0)
set2 = k.grupo("Set2", (80, 0, 0), [isla2, mL, mR, mT, esp2, lumi2, chrono2, pulso2] + arcos2)

# ==============================================================================
# SET 3 (X = 160): EL NUEVO GUARDIÁN (AMANECER)
# ==============================================================================
isla3 = diorama_isla("S3", 160, 0)
ped3 = k.caja("S3_Ped", 160 - 1.3, -1.3, 0.25, 160 + 1.3, 1.3, 0.75, m_marco)
sol3 = k.esfera("S3_Sol", 3.2, m_sol, linea=False); sol3.location = (160, 12.0, 4.0)
faros3 = [k.caja(f"S3_F{i}", 160 + cx - .3, 5.5, 0.25, 160 + cx + .3, 6.1, 4.2, m_arco[i])
          for i, cx in enumerate((-5.0, -3.0, 3.0, 5.0))]
lumi3, l3_aL, l3_aR = hacer_lumi("L3", 160, 0, 0.75)
set3 = k.grupo("Set3", (160, 0, 0), [isla3, ped3, sol3, lumi3] + faros3)


def animar(f):
    s1 = f < 96
    s2 = 96 <= f < 192
    s3 = f >= 192
    vis(set1, s1); vis(set2, s2); vis(set3, s3)

    if s1:
        vis(l1_aL, False); vis(l1_aR, False)
        u_sh = seno(rampa(f, 30, 42))
        u_red = seno(rampa(f, 46, 32))

        p_ini = Vector((-1.75, -1.55, 1.05))
        p_fin = Vector((1.65, 1.55, 1.25))
        if 6 <= f <= 62:
            vis(haz1, True)
            v = p_fin - p_ini
            haz1.location = (p_ini + p_fin) * 0.5
            haz1.rotation_mode = 'XYZ'
            haz1.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
            w = 1.0 + 0.55 * math.sin(f * 0.65)
            haz1.scale = (w, w, v.length)
        else:
            vis(haz1, False)

        # Coraza Vantablack estalla y cae al submundo (por debajo del bloque del diorama)
        for idx, (pl, base_p) in enumerate(placas):
            ang = idx * 1.05
            out = Vector((math.cos(ang), math.sin(ang), 0.45)) * (2.6 * u_sh)
            fall = Vector((0, 0, -3.8 * cub(rampa(f, 42, 45))))
            pl.location = base_p + out + fall
            pl.rotation_euler = (u_sh * 2.2, u_sh * 1.6, u_sh * 2.9)

        show_ok = u_red > 0.45
        vis(u_mal, not show_ok); vis(u_ok, show_ok)
        umbra_raiz.location = (1.7, 1.6, 0.25 - 0.16 * u_red)

        t = seno(rampa(f, 0, 95))
        k.cam.location = Vector((lerp(-6.2, -5.0, t), lerp(-3.6, -2.6, t), lerp(2.5, 2.1, t)))
        mirar(k.cam, (lerp(-0.1, 0.3, t), lerp(-0.1, 0.4, t), 1.15))

    elif s2:
        vis(l2_aL, False); vis(l2_aR, False)
        u = seno(rampa(f, 96, 95))
        u_p = rampa(f, 122, 60)

        chrono2.location = (80, -0.9, 2.05 + 0.22 * math.sin(f * 0.18))
        chrono2.rotation_euler = (0, 0, f * 0.1)
        if u_p > 0:
            vis(pulso2, True)
            rad = 0.35 + 4.4 * (1 - (1 - u_p) ** 3)
            pulso2.location = (80, lerp(-0.9, 4.2, 1 - (1 - u_p) ** 3), 2.2)
            pulso2.scale = (rad, rad, 1.0)
        else:
            vis(pulso2, False)

        k.cam.location = Vector((80 + lerp(-4.4, -2.8, u), lerp(-5.6, -4.4, u), lerp(2.3, 2.7, u)))
        mirar(k.cam, (80, 1.8, 1.9))

    else:
        u = seno(rampa(f, 192, 95))
        flap = math.sin(f * 0.22) * 0.22
        l3_aL.rotation_euler = (0, flap, 0)
        l3_aR.rotation_euler = (0, -flap, 0)
        lumi3.location = (160, 0, 0.75 + 0.12 * math.sin(f * 0.15))
        lumi3.rotation_euler = (0, 0, lerp(-0.35, 0.35, u))

        ang = lerp(-0.62, 0.52, u)
        k.cam.location = Vector((160 + math.sin(ang) * 4.8, -math.cos(ang) * 4.8, lerp(2.0, 2.5, u)))
        mirar(k.cam, (160, 0.5, 1.55))


os.makedirs(OUT_DIR, exist_ok=True)
frames = list(range(288)) if FRAMES_ARG == "todo" else [int(x) for x in FRAMES_ARG.split(",")]
for f in frames:
    animar(f)
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT_DIR, f"f{f:05d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"CUADRO {f}", flush=True)
print("FIN_2D", flush=True)
