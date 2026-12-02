"""Arnés de render: mismo entorno y mismos ajustes para cualquier escena (sea de Claude, DeepSeek u otro modelo).

  blender -b -P arnes.py -- <escena.py> <salida> <todo | 15,40,60> <muestras> <base>
  PCT=25 blender -b -P arnes.py -- escena.py prueba/c 15,40,60,85,110,140 4 .     (prueba rápida → prueba/c + prueba/hoja.png)

La escena recibe ya definidos: ASSETS, TEX (carpetas bajo <base>), FPS=30, NF (cuadros; por defecto 150, o NF=… en el entorno)
y todo utiles_bl.py (material, esfera, caja, gltf, camara, mirar, luz, tres_puntos, lin, prog, suave…).
Contrato: def animar(f) y bpy.context.scene.camera. Opcional: PROTAGONISTA = [objetos raíz] para el chequeo de encuadre.
Mensajes: ERROR_CONSTRUCCION / ERROR_CONTRATO / ERROR_CUADRO f / AVISO_ENCUADRE f … / CUADRO f s / FIN"""
import bpy, sys, os, time, traceback

A = sys.argv[sys.argv.index("--") + 1:]
ESC, OUT, FRS, SPP, BASE = A[0], A[1], A[2], int(A[3]), os.path.abspath(A[4])
NF = int(os.environ.get("NF", "150"))
bpy.ops.wm.read_factory_settings(use_empty=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import utiles_bl
G = {k: v for k, v in vars(utiles_bl).items() if not k.startswith("_")}
G.update(ASSETS=os.path.join(BASE, "assets"), TEX=os.path.join(BASE, "tex"), FPS=30, NF=NF, __name__="escena", __file__=ESC)
try:
    exec(compile(open(ESC).read(), ESC, "exec"), G)
except Exception:
    print("ERROR_CONSTRUCCION\n" + traceback.format_exc(), flush=True); sys.exit(1)
sc = bpy.context.scene
if "animar" not in G or sc.camera is None:
    print("ERROR_CONTRATO: falta def animar(f) o bpy.context.scene.camera", flush=True); sys.exit(1)

# ---- ajustes fijos (la escena no debe tocarlos)
sc.render.fps = 30; sc.frame_start = 0; sc.frame_end = NF - 1
r = sc.render; r.engine = "CYCLES"; sc.cycles.device = "CPU"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences
    for tipo in ("METAL", "OPTIX", "CUDA", "HIP", "ONEAPI"):
        try: pr.compute_device_type = tipo
        except Exception: continue
        pr.get_devices()
        if any(d.type == tipo for d in pr.devices):
            for d in pr.devices: d.use = True
            sc.cycles.device = "GPU"; break
except Exception: pass
sc.cycles.samples = SPP; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .04; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4; sc.cycles.transparent_max_bounces = 8
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.resolution_x = int(os.environ.get("RES_X", "1280")); r.resolution_y = int(os.environ.get("RES_Y", "720")); r.resolution_percentage = int(os.environ.get("PCT", "50"))
r.use_persistent_data = True; r.image_settings.file_format = "PNG"; r.use_motion_blur = False
try: sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
bpy.app.handlers.frame_change_pre.clear()
bpy.app.handlers.frame_change_pre.append(lambda s, d=None: G["animar"](s.frame_current))

os.makedirs(OUT, exist_ok=True)
todo = FRS == "todo"
fs = [f for f in range(NF) if f == 0 or int(f * .8) != int((f - 1) * .8)] if todo else [int(x) for x in FRS.split(",")]  # 24 de cada 30
prot = G.get("PROTAGONISTA") or []
for f in fs:
    p = f"{OUT}/f{f:05d}.png"
    if todo and os.path.exists(p): continue
    try:
        t0 = time.time(); sc.frame_set(f)
        if prot:
            dentro, alto, tapado = utiles_bl.en_cuadro(sc.camera, prot)
            if dentro < .6 and alto < .7: print(f"AVISO_ENCUADRE {f}: solo {dentro:.0%} del protagonista está en cuadro y ocupa {alto:.0%} del alto (¿cámara mal apuntada? errores 1 y 5)", flush=True)
            if alto < .15: print(f"AVISO_ENCUADRE {f}: el protagonista ocupa {alto:.0%} del alto (muy lejos)", flush=True)
            if tapado: print(f"AVISO_ENCUADRE {f}: algo tapa al protagonista desde la cámara (¿cámara detrás de una pared? error 4)", flush=True)
        r.filepath = p; bpy.ops.render.render(write_still=True)
        print(f"CUADRO {f} {time.time() - t0:.1f}s", flush=True)
    except Exception:
        print(f"ERROR_CUADRO {f}\n" + traceback.format_exc(), flush=True)

# ---- hoja de revisión (solo en pruebas): cuadros en hilera, 270×480 cada uno, en <salida>/../hoja.png
if not todo:
    import numpy as np, glob
    tiras = []
    for f in fs:
        ruta = f"{OUT}/f{f:05d}.png"
        if not os.path.exists(ruta): tiras.append(np.zeros((480, 270, 4), np.float32)); continue
        im = bpy.data.images.load(ruta); w, h = im.size; px = np.array(im.pixels[:], np.float32).reshape(h, w, 4)
        yi = (np.arange(480) * h / 480).astype(int); xi = (np.arange(270) * w / 270).astype(int); tiras.append(px[yi][:, xi])
    hoja = np.concatenate(tiras, axis=1); hh, ww = hoja.shape[:2]
    out = bpy.data.images.new("hoja", ww, hh); out.pixels = hoja.ravel(); out.filepath_raw = os.path.join(os.path.dirname(OUT.rstrip("/")), "hoja.png")
    out.file_format = "PNG"; out.save(); print("HOJA", out.filepath_raw, "· segundos:", ", ".join(f"{f / 30:.1f}" for f in fs), flush=True)
print("FIN", flush=True)
