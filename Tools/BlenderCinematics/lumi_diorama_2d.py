"""Cinemática 2D Diorama 'Estilo Frutinovelas' (26 s = 624 cuadros a 24 fps) con toon3d.py.
4 actos con cortes dinámicos, expresiones de ojos, chispas, vórtice del submundo y cristales:
  Acto I   (0-144,  0-6s):   El Precio de la Sombra (Lumi apunta, duda y dispara rayo purificador)
  Acto II  (144-312, 6-13s):  La Ruptura (12 placas Vantablack + 16 chispas caen al vórtice; núcleo renace en oro)
  Acto III (312-480, 13-20s): El Pulso del Chrono-Core (3 ondas arcoíris cruzan el Portal y encienden el Salón)
  Acto IV  (480-624, 20-26s): El Nuevo Guardián (Alas de Fotón ascienden frente al amanecer dorado)
"""
import math, os, random, sys
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toon3d
from toon3d import Kit, clamp, lerp, rampa, seno, cub, pop

args = sys.argv[sys.argv.index("--") + 1:]
OUT_DIR = args[0]
FRAMES_ARG = args[1] if len(args) > 1 else "todo"

k = Kit({"escala": 0.65, "samples": 6}, cielo="#0B1528", sol_dir=(-.45, -.75, 1.0))
sc = k.sc
sc.render.resolution_x = int(1280 * 0.65)
sc.render.resolution_y = int(720 * 0.65)
sc.render.fps = 24
k.cam_d.lens = 38
k.cam_d.sensor_fit = 'HORIZONTAL'
k.cam_d.sensor_width = 36

# Materiales Toon + Emisivos
m_tierra1 = k.toon("Tierra1", "#1B2840", sombra=.68)
m_tierra2 = k.toon("Tierra2", "#101828", sombra=.65)
m_piso    = k.toon("Piso", "#263B5E", sombra=.74)
m_agua    = k.plano("Agua", "#1078A8", fuerza=1.15)
m_vortice = k.plano("Vortice", "#6A18CC", fuerza=1.8)
m_lumi    = k.toon("Lumi", "#1CE848", sombra=.75)
m_cresta  = k.plano("Cresta", "#30F2FF", fuerza=1.7)
m_visor   = k.toon("Visor", "#101420", sombra=.70)
m_ojo     = k.plano("Ojo", "#FFFFFF", fuerza=2.4)
m_ala     = k.plano("Ala", "#55F6FF", fuerza=1.55, alfa=0.84)
m_umbra   = k.toon("Umbra", "#282E42", sombra=.65)
m_placa   = k.toon("Placa", "#141722", sombra=.60)
m_nuc_mal = k.plano("NucMal", "#C438FF", fuerza=2.8)
m_nuc_ok  = k.plano("NucOk", "#FFD84D", fuerza=3.0)
m_haz     = k.plano("Haz", "#35F6FF", fuerza=3.2)
m_chispa  = k.plano("Chispa", "#FFE26A", fuerza=3.2)
m_marco   = k.toon("Marco", "#D0DCEB", sombra=.78)
m_espejo  = k.plano("Espejo", "#2298D8", fuerza=1.15)
m_chrono  = k.plano("Chrono", "#78FAFF", fuerza=2.9)
m_onda_m  = k.plano("OndaMag", "#FF4AD8", fuerza=2.6)
m_onda_g  = k.plano("OndaOro", "#FFD24A", fuerza=2.6)
m_sol     = k.plano("Sol", "#FFD666", fuerza=2.5)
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

def diorama_isla(pref, cx, cy, tam=7.0):
    objs = [
        k.caja(f"{pref}_E1", cx - tam, cy - tam, -1.3, cx + tam, cy + tam, -0.5, m_tierra2),
        k.caja(f"{pref}_E2", cx - tam - .2, cy - tam - .2, -0.5, cx + tam + .2, cy + tam + .2, 0.0, m_tierra1),
        k.caja(f"{pref}_Piso", cx - tam - .3, cy - tam - .3, 0.0, cx + tam + .3, cy + tam + .3, 0.25, m_piso),
    ]
    return k.grupo(f"{pref}_Isla", (cx, cy, 0), objs)

def hacer_lumi(pref, x, y, z):
    cuerpo = k.esfera(f"{pref}_C", 0.42, m_lumi)
    cuerpo.scale = (0.95, 0.95, 1.15); cuerpo.location = (x, y, z + 0.52)
    cab = k.esfera(f"{pref}_H", 0.31, m_lumi)
    cab.scale = (1.0, 0.95, 0.95); cab.location = (x, y, z + 1.15)
    cresta = k.caja(f"{pref}_Cr", x - .06, y - .12, z + 1.38, x + .06, y + .22, z + 1.64, m_cresta, linea=False)
    visor = k.caja(f"{pref}_Vis", x - .19, y - .30, z + 1.06, x + .19, y - .18, z + 1.25, m_visor)
    oL = k.esfera(f"{pref}_OL", .048, m_ojo, linea=False); oL.location = (x - .09, y - .31, z + 1.16)
    oR = k.esfera(f"{pref}_OR", .048, m_ojo, linea=False); oR.location = (x + .09, y - .31, z + 1.16)
    bL = k.caja(f"{pref}_BL", x - .52, y - .08, z + .45, x - .38, y + .08, z + .88, m_lumi)
    bR = k.caja(f"{pref}_BR", x + .38, y - .25, z + .55, x + .52, y + .05, z + .92, m_lumi)
    alaL = k.caja(f"{pref}_AL", x - 1.05, y + .18, z + .65, x - .28, y + .26, z + 1.06, m_ala, linea=False)
    alaR = k.caja(f"{pref}_AR", x + .28, y + .18, z + .65, x + 1.05, y + .26, z + 1.06, m_ala, linea=False)
    raiz = k.grupo(f"{pref}_Raiz", (x, y, z), [cuerpo, cab, cresta, visor, oL, oR, bL, bR, alaL, alaR])
    return raiz, cab, oL, oR, bR, alaL, alaR

# ==============================================================================
# SET 1 (X = 0): ACTOS I & II (EL PRECIO DE LA SOMBRA + LA RUPTURA AL SUBMUNDO)
# ==============================================================================
isla1 = diorama_isla("S1", 0, 0, 7.2)
agua1 = k.caja("S1_Agua", -3.8, -0.8, 0.21, 3.8, 4.6, 0.28, m_agua, linea=False, bisel=False)
bpy.ops.mesh.primitive_torus_add(major_radius=1.4, minor_radius=0.07, major_segments=32, minor_segments=8)
vortice1 = bpy.context.active_object; vortice1.name = "Vortice1"; vortice1.data.materials.append(m_vortice)
vortice1.location = (1.7, 1.6, 0.30)
cols1 = [k.caja(f"S1_Col{i}", cx - .35, cy - .35, 0.25, cx + .35, cy + .35, 4.0, m_marco)
         for i, (cx, cy) in enumerate([(-5.2, -1.8), (5.2, -1.8), (-5.2, 4.8), (5.2, 4.8)])]

lumi1, l1_cab, l1_oL, l1_oR, l1_bR, l1_aL, l1_aR = hacer_lumi("L1", -2.3, -2.1, 0.25)
lumi1.rotation_euler = (0, 0, -0.62)

# Umbra con ojos violeta y 12 placas Vantablack
u_torso = k.caja("U_T", 1.3, 1.3, 0.65, 2.1, 1.9, 1.78, m_umbra)
u_cab = k.esfera("U_H", 0.35, m_umbra); u_cab.location = (1.7, 1.6, 2.08)
u_oL = k.esfera("U_OL", 0.045, m_nuc_mal, linea=False); u_oL.location = (1.60, 1.28, 2.10)
u_oR = k.esfera("U_OR", 0.045, m_nuc_mal, linea=False); u_oR.location = (1.80, 1.28, 2.10)
u_mal = k.esfera("U_Mal", 0.27, m_nuc_mal, linea=False); u_mal.location = (1.62, 1.44, 1.25)
u_ok  = k.esfera("U_Ok", 0.30, m_nuc_ok, linea=False); u_ok.location = (1.62, 1.44, 1.25)
umbra_raiz = k.grupo("Umbra_Raiz", (1.7, 1.6, 0.25), [u_torso, u_cab, u_oL, u_oR, u_mal, u_ok])
umbra_raiz.rotation_euler = (0, 0, 2.52)

rng = random.Random(42)
placas = []
for idx in range(12):
    ang = idx * (2 * math.pi / 12)
    ox, oy, oz = math.cos(ang) * 0.45, math.sin(ang) * 0.36, 0.85 + (idx % 3) * 0.35
    pl = k.caja(f"Placa_{idx}", 1.7 + ox - .15, 1.6 + oy - .08, 0.25 + oz - .18,
                1.7 + ox + .15, 1.6 + oy + .08, 0.25 + oz + .18, m_placa)
    placas.append((pl, Vector((1.7 + ox, 1.6 + oy, 0.25 + oz)), Vector((math.cos(ang), math.sin(ang), rng.uniform(0.3, 0.9)))))

chispas = []
for idx in range(16):
    ch = k.esfera(f"Chispa_{idx}", 0.065, m_chispa, linea=False)
    dir_v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.3, 1.4))).normalized()
    chispas.append((ch, dir_v * rng.uniform(2.2, 4.8)))

haz1 = k.cil("Haz1", 0, 0, 1.0, 0.08, 1.0, m_haz, seg=16, linea=False)
set1 = k.grupo("Set1", (0, 0, 0), [isla1, agua1, vortice1, lumi1, umbra_raiz, haz1] + cols1 + [p[0] for p in placas] + [c[0] for c in chispas])

# ==============================================================================
# SET 2 (X = 80): ACTO III — EL PULSO DEL CHRONO-CORE Y CRISTALES
# ==============================================================================
isla2 = diorama_isla("S2", 80, 0, 7.2)
mL = k.caja("S2_ML", 80 - 2.7, 3.5, 0.25, 80 - 2.2, 4.1, 4.6, m_marco)
mR = k.caja("S2_MR", 80 + 2.2, 3.5, 0.25, 80 + 2.7, 4.1, 4.6, m_marco)
mT = k.caja("S2_MT", 80 - 2.8, 3.45, 4.5, 80 + 2.8, 4.15, 5.0, m_marco)
esp2 = k.caja("S2_Esp", 80 - 2.2, 3.72, 0.30, 80 + 2.2, 3.88, 4.5, m_espejo, linea=False, bisel=False)
arcos2 = [k.caja(f"S2_Arc{i}", 80 + cx - .3, 5.2, 0.25, 80 + cx + .3, 5.8, 4.8, m_arco[i % 4])
          for i, cx in enumerate((-5.2, -3.8, -2.8, 2.8, 3.8, 5.2))]
cristales2 = [k.esfera(f"S2_Cris{i}", 0.22, [m_chrono, m_onda_m, m_onda_g][i], linea=False)
              for i in range(3)]
for i, cr in enumerate(cristales2):
    cr.location = (80 + (-3.2 + i * 3.2), 1.6, 1.4)

lumi2, l2_cab, l2_oL, l2_oR, l2_bR, l2_aL, l2_aR = hacer_lumi("L2", 80, -1.6, 0.25)
lumi2.rotation_euler = (0, 0, math.pi)
chrono2 = k.esfera("Chrono2", 0.32, m_chrono, linea=False); chrono2.location = (80, -0.9, 2.05)

ondas2 = []
for oi, omat in enumerate((m_chrono, m_onda_m, m_onda_g)):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.055, major_segments=36, minor_segments=10)
    oo = bpy.context.active_object; oo.name = f"Onda2_{oi}"; oo.data.materials.append(omat)
    for f_ in oo.data.polygons: f_.use_smooth = True
    oo.location = (80, -0.9, 2.05); oo.rotation_euler = (math.pi / 2, 0, 0)
    ondas2.append(oo)

set2 = k.grupo("Set2", (80, 0, 0), [isla2, mL, mR, mT, esp2, lumi2, chrono2] + arcos2 + cristales2 + ondas2)

# ==============================================================================
# SET 3 (X = 160): ACTO IV — EL NUEVO GUARDIÁN (AMANECER)
# ==============================================================================
isla3 = diorama_isla("S3", 160, 0, 7.5)
ped3 = k.caja("S3_Ped", 160 - 1.35, -1.35, 0.25, 160 + 1.35, 1.35, 0.78, m_marco)
sol3 = k.esfera("S3_Sol", 3.5, m_sol, linea=False); sol3.location = (160, 12.5, 4.2)
faros3 = [k.caja(f"S3_F{i}", 160 + cx - .3, 5.5, 0.25, 160 + cx + .3, 6.1, 4.4, m_arco[i])
          for i, cx in enumerate((-5.0, -3.0, 3.0, 5.0))]
lumi3, l3_cab, l3_oL, l3_oR, l3_bR, l3_aL, l3_aR = hacer_lumi("L3", 160, 0, 0.78)
set3 = k.grupo("Set3", (160, 0, 0), [isla3, ped3, sol3, lumi3] + faros3)


def animar(f):
    s1 = f < 312
    s2 = 312 <= f < 480
    s3 = f >= 480
    vis(set1, s1); vis(set2, s2); vis(set3, s3)

    if s1:
        vis(l1_aL, False); vis(l1_aR, False)
        # Acto I (0-144): Tensión y disparo; Acto II (144-312): Ruptura y caída al submundo
        firing = (88 <= f <= 205)
        u_sh = seno(rampa(f, 152, 75))
        u_red = seno(rampa(f, 200, 65))

        # Expresión de ojos de Lumi (entrecerrados al disparar)
        eye_h = 0.55 if (70 <= f <= 190) else 1.0
        l1_oL.scale = (1.0, 1.0, eye_h); l1_oR.scale = (1.0, 1.0, eye_h)

        # Vórtice del submundo gira y pulsa cuando caen las placas
        vortice1.rotation_euler = (0, 0, f * 0.08)
        v_s = 0.6 + 0.9 * seno(rampa(f, 145, 70))
        vortice1.scale = (v_s, v_s, 1.0)

        p_ini = Vector((-1.75, -1.55, 1.05))
        p_fin = Vector((1.65, 1.55, 1.25))
        if firing:
            vis(haz1, True)
            v = p_fin - p_ini
            haz1.location = (p_ini + p_fin) * 0.5
            haz1.rotation_mode = 'XYZ'
            haz1.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
            w = 1.1 + 0.65 * math.sin(f * 0.7)
            haz1.scale = (w, w, v.length)
        else:
            vis(haz1, False)

        for idx, (pl, base_p, dir_out) in enumerate(placas):
            fall = Vector((0, 0, -4.2 * cub(rampa(f, 170, 90))))
            pl.location = base_p + dir_out * (2.9 * u_sh) + fall
            pl.rotation_euler = (u_sh * 2.8, u_sh * 2.1, u_sh * 3.5)

        u_ch = rampa(f, 152, 65)
        if 0 < u_ch < 1:
            vis(chispas[0][0], True)
            for ch, vel in chispas:
                vis(ch, True)
                ch.location = Vector((1.65, 1.55, 1.25)) + vel * u_ch + Vector((0, 0, -2.5 * u_ch * u_ch))
                s_c = max(0.05, 1.0 - u_ch)
                ch.scale = (s_c, s_c, s_c)
        else:
            for ch, _ in chispas: vis(ch, False)

        show_ok = u_red > 0.45
        vis(u_mal, not show_ok); vis(u_ok, show_ok)
        vis(u_oL, not show_ok); vis(u_oR, not show_ok)
        umbra_raiz.location = (1.7, 1.6, 0.25 - 0.22 * u_red)

        # Cortes de cámara estilo Frutinovelas:
        if f < 72:
            # Toma 1: Plano general tenso de ambos
            t = seno(rampa(f, 0, 72))
            k.cam.location = Vector((lerp(-6.4, -5.4, t), lerp(-3.8, -3.2, t), lerp(2.5, 2.2, t)))
            mirar(k.cam, (0.0, 0.1, 1.15))
        elif f < 144:
            # Toma 2: Primer plano dramático a Lumi apuntando
            t = seno(rampa(f, 72, 72))
            k.cam.location = Vector((lerp(-3.5, -3.2, t), lerp(-3.6, -3.3, t), lerp(1.65, 1.58, t)))
            mirar(k.cam, (-2.1, -1.9, 1.25))
        elif f < 228:
            # Toma 3: Plano impacto sobre Umbra y placas estallando
            t = seno(rampa(f, 144, 84))
            k.cam.location = Vector((lerp(-2.0, -0.5, t), lerp(-2.8, -1.8, t), lerp(2.4, 1.9, t)))
            mirar(k.cam, (1.4, 1.3, 1.2))
        else:
            # Toma 4: Umbra redimido con núcleo dorado
            t = seno(rampa(f, 228, 84))
            k.cam.location = Vector((lerp(-4.8, -4.0, t), lerp(-3.2, -2.5, t), lerp(2.0, 1.85, t)))
            mirar(k.cam, (0.4, 0.4, 1.15))

    elif s2:
        vis(l2_aL, False); vis(l2_aR, False)
        u = seno(rampa(f, 312, 168))
        chrono2.location = (80, -0.9, 2.05 + 0.25 * math.sin(f * 0.2))
        chrono2.rotation_euler = (0, 0, f * 0.12)

        for oi, oo in enumerate(ondas2):
            u_p = rampa(f, 336 + oi * 18, 85)
            if u_p > 0:
                vis(oo, True)
                rad = 0.35 + 4.8 * (1 - (1 - u_p) ** 3)
                oo.location = (80, lerp(-0.9, 4.4, 1 - (1 - u_p) ** 3), 2.2)
                oo.scale = (rad, rad, 1.0)
            else:
                vis(oo, False)

        for ci, cr in enumerate(cristales2):
            cr.location = (80 + (-3.2 + ci * 3.2), 1.6, 1.4 + 0.3 * math.sin(f * 0.15 + ci))
            cr.rotation_euler = (0, 0, f * 0.08)

        if f < 366:
            # Primer plano al Chrono-Core elevándose
            t = seno(rampa(f, 312, 54))
            k.cam.location = Vector((80 + lerp(-2.2, -1.8, t), lerp(-3.2, -2.6, t), lerp(2.0, 2.2, t)))
            mirar(k.cam, (80, -0.9, 1.9))
        else:
            # Plano épico viendo las 3 ondas cruzar el Portal Espejo
            t = seno(rampa(f, 366, 114))
            k.cam.location = Vector((80 + lerp(-4.8, -2.8, t), lerp(-5.8, -4.4, t), lerp(2.4, 2.8, t)))
            mirar(k.cam, (80, 1.9, 1.9))

    else:
        u = seno(rampa(f, 480, 144))
        flap = math.sin(f * 0.24) * 0.24
        l3_aL.rotation_euler = (0, flap, 0)
        l3_aR.rotation_euler = (0, -flap, 0)
        ascend = 0.55 * seno(rampa(f, 510, 90))
        lumi3.location = (160, 0, 0.78 + ascend + 0.10 * math.sin(f * 0.16))
        lumi3.rotation_euler = (0, 0, lerp(-0.32, 0.22, u))

        ang = lerp(-0.65, 0.45, u)
        k.cam.location = Vector((160 + math.sin(ang) * 4.8, -math.cos(ang) * 4.8, lerp(1.9, 2.6, u)))
        mirar(k.cam, (160, 0.5, 1.55 + ascend * 0.6))


os.makedirs(OUT_DIR, exist_ok=True)
frames = list(range(624)) if FRAMES_ARG == "todo" else [int(x) for x in FRAMES_ARG.split(",")]
for f in frames:
    animar(f)
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUT_DIR, f"f{f:05d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"CUADRO {f}", flush=True)
print("FIN_2D", flush=True)
