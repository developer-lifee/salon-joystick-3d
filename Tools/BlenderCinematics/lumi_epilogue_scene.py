"""Cinemática Epílogo de Lumi (15 s = 450 cuadros a 30 fps) usando kit-blender-primerazo.
Tres actos en sets separados 80 m [Lección 13]:
  Acto I  (0-150):   La Redención de Umbra (coraza Vantablack se rompe y cae al submundo; núcleo dorado renace)
  Acto II (150-300): El Pulso del Chrono-Core cruza el Portal Espejo e ilumina el Salón Arcoíris
  Acto III(300-450): El Nuevo Guardián (Lumi con Alas de Fotón ante el amanecer restaurado)
"""
import math

mundo("#0B1020", .22)
cam = camara("Camara", lente=42)

# ---- Materiales (colores sRGB convertidos con lin() vía material() [14], emisión <= 6 [6])
m_suelo_osc = material("SueloOscuro", "#0A1424", rugoso=.08, metal=.35)
m_agua = material("AguaPiscina", "#083048", rugoso=.04, metal=.2)
m_lumi = material("LumiCuerpo", "#10E840", rugoso=.22, emision=1.2)
m_cresta = material("LumiCresta", "#00E5FF", rugoso=.15, emision=2.6)
m_visor = material("LumiVisor", "#0B1622", rugoso=.1)
m_ojo = material("LumiOjo", "#E8FFFF", rugoso=.1, emision=3.5)
m_vantablack = material("Vantablack", "#1B1E2E", rugoso=.26, metal=.55)
m_nucleo_mal = material("NucleoSombra", "#B030FF", rugoso=.15, emision=5.2)
m_nucleo_bien = material("NucleoLuz", "#FFD447", rugoso=.12, emision=5.5)
m_haz = material("HazLaser", "#2EF2FF", rugoso=.1, emision=4.8)
m_chrono = material("ChronoCore", "#66F8FF", rugoso=.08, emision=4.5)
m_marco = material("MarcoPortal", "#C8D6E8", rugoso=.18, metal=.85)
m_espejo = material("PortalEspejo", "#1878A8", rugoso=.03, metal=.9, emision=0.9)
m_arco = [
    material("Arco0", "#FF3B5C", rugoso=.2, emision=2.2),
    material("Arco1", "#FFB830", rugoso=.2, emision=2.2),
    material("Arco2", "#28E878", rugoso=.2, emision=2.2),
    material("Arco3", "#6088FF", rugoso=.2, emision=2.2),
]
m_ala = material("AlaFoton", "#38F2FF", rugoso=.12, emision=2.8)
m_sol = material("SolAmanecer", "#FFD060", rugoso=.2, emision=4.2)
m_terraza = material("Terraza", "#1A2438", rugoso=.12, metal=.4)


def construir_lumi(prefijo, loc):
    raiz = nulo(f"{prefijo}_raiz", loc)
    cuerpo = esfera(f"{prefijo}_cuerpo", m_lumi, (0, 0, .55), (.38, .38, .44), padre=raiz)
    cabeza = esfera(f"{prefijo}_cabeza", m_lumi, (0, 0, 1.15), (.30, .28, .28), padre=raiz)
    cresta = caja(f"{prefijo}_cresta", m_cresta, (0, .05, 1.48), (.10, .34, .18), padre=raiz, bisel=.02)
    visor = caja(f"{prefijo}_visor", m_visor, (0, -.22, 1.16), (.34, .14, .14), padre=raiz, bisel=.02)
    esfera(f"{prefijo}_ojoL", m_ojo, (-.09, -.29, 1.17), (.045, .03, .045), padre=raiz)
    esfera(f"{prefijo}_ojoR", m_ojo, (.09, -.29, 1.17), (.045, .03, .045), padre=raiz)
    brazoL = caja(f"{prefijo}_brazoL", m_lumi, (-.44, -.08, .68), (.12, .12, .42), (0.3, 0, 0), padre=raiz, bisel=.02)
    brazoR = caja(f"{prefijo}_brazoR", m_lumi, (.44, -.12, .72), (.12, .12, .42), (0.6, 0, 0), padre=raiz, bisel=.02)
    alaL = caja(f"{prefijo}_alaL", m_ala, (-.38, .25, .86), (.62, .05, .28), (0, .25, .35), padre=raiz, bisel=.01)
    alaR = caja(f"{prefijo}_alaR", m_ala, (.38, .25, .86), (.62, .05, .28), (0, -.25, -.35), padre=raiz, bisel=.01)
    return raiz, brazoR, alaL, alaR


# ==============================================================================
# SET 1 (X = 0): LA REDENCIÓN DE UMBRA
# ==============================================================================
set1 = nulo("Set1", (0, 0, 0))
plano("S1_Piso", m_suelo_osc, (0, 0, 0), 26, 26, padre=set1)
plano("S1_Agua", m_agua, (0, 2.2, .02), 8.5, 6.5, padre=set1)
for sx in (-4.8, 4.8):
    for sy in (-1.5, 5.5):
        caja(f"S1_Col_{sx}_{sy}", m_marco, (sx, sy, 2.2), (.65, .65, 4.4), padre=set1, bisel=.04)

lumi1, l1_brazoR, l1_alaL, l1_alaR = construir_lumi("Lumi1", (-2.1, -1.6, 0))
lumi1.parent = set1
lumi1.rotation_euler = (0, 0, -0.58)
visible(l1_alaL, False); visible(l1_alaR, False)

umbra_raiz = nulo("Umbra_raiz", (1.6, 2.0, 0), padre=set1)
umbra_raiz.rotation_euler = (0, 0, 2.55)
umbra_torso = caja("Umbra_torso", m_vantablack, (0, 0, .95), (.78, .50, 1.05), padre=umbra_raiz, bisel=.05)
umbra_cabeza = esfera("Umbra_cabeza", m_vantablack, (0, 0, 1.72), (.32, .32, .36), padre=umbra_raiz)
nucleo_sombra = esfera("Umbra_nucleo_mal", m_nucleo_mal, (0, -.12, 1.02), (.26, .26, .26), padre=umbra_raiz)
nucleo_luz = esfera("Umbra_nucleo_bien", m_nucleo_bien, (0, -.12, 1.02), (.28, .28, .28), padre=umbra_raiz)
visible(nucleo_luz, False)

# 6 placas de coraza Vantablack que estallan y caen al submundo
placas = []
offsets_placas = [
    (-.46, -.22, 1.10), (.46, -.22, 1.10),
    (-.38, .24, 1.25), (.38, .24, 1.25),
    (0, -.32, .85), (0, .28, 1.65)
]
for idx, off in enumerate(offsets_placas):
    p = caja(f"Placa_{idx}", m_vantablack, off, (.34, .18, .44), padre=umbra_raiz, bisel=.03)
    placas.append((p, Vector(off)))

haz1 = cilindro("Haz1", m_haz, (0, 0, 1.0), radio=.06, alto=1.0, padre=set1)
luz("S1_Key", "AREA", (-3.5, -4.5, 4.0), 170, "#8FF8FF", 2.0, (0, .5, 1.0)).parent = set1
luz("S1_Fill", "AREA", (4.5, -2.5, 2.8), 80, "#FFC880", 2.2, (1.5, 2.0, 1.0)).parent = set1
s1_luz_umbra = luz("S1_UmbraGlow", "POINT", (1.6, 1.6, 1.2), 65, "#A040FF", 1.2)
s1_luz_umbra.parent = set1
luz("S1_UmbraRim", "AREA", (3.2, 4.2, 2.8), 180, "#A8C8FF", 2.0, (1.6, 2.0, 1.0)).parent = set1

# ==============================================================================
# SET 2 (X = 80): EL PULSO DEL CHRONO-CORE Y EL PORTAL ESPEJO
# ==============================================================================
set2 = nulo("Set2", (80, 0, 0))
plano("S2_Piso", m_suelo_osc, (0, 0, 0), 30, 30, padre=set2)
# Portal Espejo gigante en Y = 4.2
caja("S2_MarcoL", m_marco, (-2.6, 4.2, 2.5), (.45, .5, 5.0), padre=set2, bisel=.04)
caja("S2_MarcoR", m_marco, (2.6, 4.2, 2.5), (.45, .5, 5.0), padre=set2, bisel=.04)
caja("S2_MarcoTop", m_marco, (0, 4.2, 5.0), (5.65, .55, .45), padre=set2, bisel=.04)
plano("S2_Espejo", m_espejo, (0, 4.2, 2.5), 4.7, 4.6, (math.pi / 2, 0, 0), padre=set2)
for i, cx in enumerate((-5.2, -3.6, 3.6, 5.2)):
    caja(f"S2_ArcoCol_{i}", m_arco[i], (cx, 6.5, 2.6), (.55, .55, 5.2), padre=set2, bisel=.05)

lumi2, l2_brazoR, l2_alaL, l2_alaR = construir_lumi("Lumi2", (0, -1.2, 0))
lumi2.parent = set2
lumi2.rotation_euler = (0, 0, math.pi)  # mirando hacia +Y (el Portal Espejo)
visible(l2_alaL, False); visible(l2_alaR, False)
chrono2 = esfera("ChronoCore2", m_chrono, (0, -0.7, 1.85), (.28, .28, .36), padre=set2)
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.055, major_segments=48, minor_segments=12)
pulso_anillo = bpy.context.active_object
pulso_anillo.name = "PulsoAnillo"
pulso_anillo.parent = set2
pulso_anillo.location = (0, -0.7, 1.85)
pulso_anillo.rotation_euler = (math.pi / 2, 0, 0)
pulso_anillo.data.materials.append(m_chrono)
for p in pulso_anillo.data.polygons: p.use_smooth = True
luz("S2_Key", "AREA", (-3.0, -4.5, 4.2), 160, "#70E8FF", 2.0, (0, 2.5, 2.0)).parent = set2
luz("S2_Fill", "AREA", (3.5, -3.0, 2.5), 75, "#FFE0A0", 2.0, (0, 2.5, 1.5)).parent = set2

# ==============================================================================
# SET 3 (X = 160): EL NUEVO GUARDIÁN (AMANECER)
# ==============================================================================
set3 = nulo("Set3", (160, 0, 0))
plano("S3_Piso", m_terraza, (0, 0, 0), 34, 34, padre=set3)
caja("S3_Pedestal", m_marco, (0, 0, .25), (2.4, 2.4, .5), padre=set3, bisel=.06)
esfera("S3_Sol", m_sol, (0, 16.0, 4.2), (3.4, 3.4, 3.4), padre=set3)
for i, cx in enumerate((-6.0, -3.5, 3.5, 6.0)):
    caja(f"S3_Faro_{i}", m_arco[i], (cx, 9.0, 2.0), (.5, .5, 4.0), padre=set3, bisel=.04)

lumi3, l3_brazoR, l3_alaL, l3_alaR = construir_lumi("Lumi3", (0, 0, .5))
lumi3.parent = set3
lumi3.rotation_euler = (0, 0, math.pi)
luz("S3_SolLuz", "AREA", (0, 8.0, 5.5), 190, "#FFD888", 3.5, (0, 0, 1.4)).parent = set3
luz("S3_Fill", "AREA", (-3.5, -4.0, 3.0), 85, "#80E8FF", 2.0, (0, 0, 1.2)).parent = set3

# PROTAGONISTA para chequeo de encuadre automático en arnes.py [18]
PROTAGONISTA = [lumi1, lumi2, lumi3]


def animar(f):
    # Mostrar solo el set activo [9][13]
    s1 = f < 150
    s2 = 150 <= f < 300
    s3 = f >= 300
    visible(set1, s1); visible(set2, s2); visible(set3, s3)

    if s1:
        visible(l1_alaL, False); visible(l1_alaR, False)
        u_hit = prog(f, 20, 75)
        u_shatter = suave(prog(f, 52, 65))
        u_redeem = suave(prog(f, 75, 45))

        # Haz láser desde Lumi hacia Umbra
        p_ini = Vector((-1.75, -1.15, .88))
        p_fin = Vector((1.6, 2.0, 1.02))
        if 12 <= f <= 95:
            visible(haz1, True)
            v = p_fin - p_ini
            haz1.location = (p_ini + p_fin) * .5
            haz1.rotation_mode = "XYZ"
            haz1.rotation_euler = v.to_track_quat("Z", "Y").to_euler()
            haz1.scale = (1.0 + 0.6 * math.sin(f * .5), 1.0 + 0.6 * math.sin(f * .5), v.length)
        else:
            visible(haz1, False)

        # Placas Vantablack estallan y se hunden en el agua (submundo)
        for idx, (p, off) in enumerate(placas):
            ang = idx * 1.05
            out = Vector((math.cos(ang), math.sin(ang), 0.35)) * (3.2 * u_shatter)
            sink = Vector((0, 0, -2.6 * entra(prog(f, 72, 60))))
            p.location = off + out + sink
            p.rotation_euler = (u_shatter * 2.5, u_shatter * 1.8, u_shatter * 3.1)

        # Umbra se arrodilla ligeramente y su núcleo pasa de sombra a oro
        umbra_raiz.location = (1.6, 2.0, -0.18 * u_redeem)
        show_light = u_redeem > .45
        visible(nucleo_sombra, not show_light)
        visible(nucleo_luz, show_light)
        s1_luz_umbra.data.color = lin("#FFD447" if show_light else "#A040FF")[:3]
        s1_luz_umbra.data.energy = 35 + 45 * u_redeem

        # Cámara plano a dos lateral encuadrando claramente a Lumi y Umbra [5]
        t = suave(prog(f, 0, 149))
        cam.location = Vector((lerp(-4.8, -4.0, t), lerp(-3.8, -3.0, t), lerp(1.95, 1.80, t)))
        mirar(cam, (lerp(-0.2, 0.2, t), lerp(0.2, 0.7, t), 1.0))

    elif s2:
        visible(l2_alaL, False); visible(l2_alaR, False)
        u = suave(prog(f, 150, 149))
        u_pulse = prog(f, 195, 95)

        chrono2.location = (0, -0.7, 1.85 + 0.25 * math.sin(f * .15))
        chrono2.rotation_euler = (0, 0, f * .08)
        if u_pulse > 0:
            visible(pulso_anillo, True)
            rad = 0.4 + 4.8 * sale(u_pulse)
            pulso_anillo.location = (0, lerp(-0.7, 4.4, sale(u_pulse)), 2.2)
            pulso_anillo.scale = (rad, rad, 1.0)
        else:
            visible(pulso_anillo, False)

        # Cámara detrás-lado de Lumi mirando hacia el Portal Espejo y columnas arcoíris
        cam.location = Vector((80 + lerp(-3.6, -2.2, u), lerp(-4.8, -3.5, u), lerp(1.9, 2.35, u)))
        mirar(cam, (80, 2.0, 1.85))

    else:
        # Acto III: Lumi con Alas de Fotón frente al amanecer
        u = suave(prog(f, 300, 149))
        flap = math.sin(f * .18) * .16
        l3_alaL.rotation_euler = (0, .25 + flap, .35)
        l3_alaR.rotation_euler = (0, -.25 - flap, -.35)
        lumi3.location = (0, 0, .5 + 0.12 * math.sin(f * .12))

        # Cámara orbital épica mostrando a Lumi en 3/4 con el sol amaneciendo atrás
        lumi3.rotation_euler = (0, 0, lerp(-0.35, 0.35, u))
        ang = lerp(-0.65, 0.55, u)
        cam.location = Vector((160 + math.sin(ang) * 4.2, -math.cos(ang) * 4.2, lerp(1.55, 2.05, u)))
        mirar(cam, (160, 0.4, 1.35))
