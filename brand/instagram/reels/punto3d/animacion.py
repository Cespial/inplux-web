"""Reel «El punto» v2 · animación por bloques en Blender. Cuadros globales a 30 fps (un tiempo = 15 cuadros).

  blender -b -P animacion.py -- <bloque> [--previa] [--cuadros a,b,c]
  bloques: gancho (0–74) · saludo (75–149) · buscadores (150–326, incluye el giro) · asistentes (327–428)
           productos (429–599) · final (600–935: cuenta, trama y firma) · todos

--previa: EEVEE al 50 % (aprobar ritmo e ideas). Sin --previa: Cycles al 100 % con desenfoque de movimiento.
--cuadros: solo esos cuadros globales (pruebas). Salida: out/previa/NNNN.png o out/final/NNNN.png.
Transición entre bloques: la cámara se mete en la esfera al final de uno y sale de ella al empezar el siguiente.
Lo procedural (fichas que se levantan, esferas que se multiplican y forman la trama) se calcula con numpy en un
manejador de cambio de cuadro, así funciona igual en EEVEE y en Cycles.
"""
import math, random, sys, time
from pathlib import Path
import bpy, bmesh
import numpy as np
from mathutils import Vector, Matrix

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import escenas3d as E  # noqa: E402  (materiales, luces, texto; no ejecuta nada al importarse)

ARGS = E.ARGS
PREVIA = E.PREVIA
SOLO = None
if "--cuadros" in ARGS:
    SOLO = [int(v) for v in ARGS[ARGS.index("--cuadros") + 1].split(",")]
FPS = 30
OUT = D / ("out/previa" if PREVIA else "out/final")
TEAL, IVORY, INK, lin = E.TEAL, E.IVORY, E.INK, E.lin

BLOQUES = {"gancho": (0, 74), "saludo": (75, 149), "buscadores": (150, 326), "asistentes": (327, 428),
           "productos": (429, 599), "final": (600, 935)}


# ------------------------------------------------------------------ tiempo y curvas
def cl(v, a=0.0, b=1.0): return min(b, max(a, v))
def seg(t, a, b): return cl((t - a) / (b - a))
def lerp(a, b, k): return a + (b - a) * k
def eo(k): return 1 - (1 - k) ** 3
def ei(k): return k ** 3
def eio(k): return 4 * k ** 3 if k < .5 else 1 - (-2 * k + 2) ** 3 / 2
def back(k, s=1.7): k = cl(k); return 1 + (s + 1) * (k - 1) ** 3 + s * (k - 1) ** 2
def rebote(t, t0, alto, amort=6.0, frec=14.0):
    return 0.0 if t < t0 else abs(math.sin((t - t0) * frec)) * math.exp(-(t - t0) * amort) * alto


def tiempo(sc):
    return (sc.frame_current + sc.frame_subframe) / FPS


# ------------------------------------------------------------------ base de cada bloque
def base(fondo, fuerza):
    sc = E.limpiar(fondo=fondo, fuerza_mundo=fuerza)
    if PREVIA:
        sc.render.engine = "BLENDER_EEVEE"
        sc.eevee.taa_render_samples = 24
        try: sc.eevee.use_raytracing = True
        except AttributeError: pass
        sc.render.resolution_percentage = 50
    return sc


def cam_nueva(sc, lente=60, fstop=None):
    cd = bpy.data.cameras.new("Cam"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36.0; cd.lens = lente
    cd.clip_start = 0.01; cd.clip_end = 500
    if fstop: cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new("Cam", cd); bpy.context.collection.objects.link(cam); sc.camera = cam
    return cam


def poner(cam, objetivo, tilt, azim, alto, foco=None):
    """Cámara a `tilt` grados de la vertical, girada `azim`, viendo `alto` unidades de alto en el objetivo."""
    cd = cam.data; d = alto * cd.lens / 36.0
    th, ph = math.radians(tilt), math.radians(azim); o = Vector(objetivo)
    cam.location = o + Vector((math.sin(th) * math.sin(ph), -math.sin(th) * math.cos(ph), math.cos(th))) * d
    cam.rotation_euler = (o - cam.location).to_track_quat("-Z", "Y").to_euler()
    if cd.dof.use_dof: cd.dof.focus_distance = (Vector(foco or objetivo) - cam.location).length


def emision(mat, fuerza):
    mat.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = fuerza


def rendir(sc, f0, f1, manejador):
    """Registra el manejador (pre-cambio de cuadro) y renderiza los cuadros globales f0..f1 (o los de --cuadros)."""
    bpy.app.handlers.frame_change_pre.clear()
    bpy.app.handlers.frame_change_pre.append(lambda s, *_: manejador(s))
    OUT.mkdir(parents=True, exist_ok=True)
    sc.frame_start, sc.frame_end = f0, f1
    lista = [f for f in (SOLO or range(f0, f1 + 1)) if f0 <= f <= f1]
    t0 = time.time()
    for f in lista:
        sc.frame_set(f)
        sc.render.filepath = str(OUT / f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        if f % 15 == 0 or SOLO: print(f"  {f}  {time.time() - t0:.0f} s", flush=True)


# ------------------------------------------------------------------ mallas instanciadas con numpy
class Nube:
    """Muchas copias de una malla plantilla en un solo objeto: cada cuadro se reescriben los vértices
    (posición, escala por eje y giro en X por copia). Mucho más rápido que miles de objetos."""

    def __init__(self, nombre, plantilla_bm, n, mats):
        self.tv = np.array([v.co[:] for v in plantilla_bm.verts], dtype=np.float32)
        tf = [[v.index for v in f.verts] for f in plantilla_bm.faces]; plantilla_bm.free()
        self.nv, self.n, self.nf = len(self.tv), n, len(tf)
        largos = np.array([len(f) for f in tf]); plano = np.concatenate(tf)
        F = (plano[None, :] + (np.arange(n) * self.nv)[:, None]).ravel()
        me = bpy.data.meshes.new(nombre)
        me.vertices.add(n * self.nv); me.loops.add(len(F)); me.loops.foreach_set("vertex_index", F.astype(np.int32))
        me.polygons.add(n * self.nf)
        me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(np.tile(largos, n))[:-1]]).astype(np.int32))
        me.update(calc_edges=True)
        me.polygons.foreach_set("use_smooth", np.ones(n * self.nf, dtype=bool))
        self.me = me
        self.ob = bpy.data.objects.new(nombre, me); bpy.context.collection.objects.link(self.ob)
        for m in mats: me.materials.append(m)
        self.color = me.color_attributes.new("lift", "FLOAT_COLOR", "POINT")

    def material_por_copia(self, idx):
        self.me.polygons.foreach_set("material_index", np.repeat(np.asarray(idx, dtype=np.int32), self.nf))

    def poner(self, pos, esc, giro_x=None, valor=None):
        v = self.tv[None, :, :] * esc[:, None, :]
        if giro_x is not None:
            c, s = np.cos(giro_x)[:, None], np.sin(giro_x)[:, None]
            y, z = v[:, :, 1].copy(), v[:, :, 2].copy()
            v[:, :, 1], v[:, :, 2] = y * c - z * s, y * s + z * c
        v = v + pos[:, None, :]
        self.me.vertices.foreach_set("co", v.astype(np.float32).ravel())
        if valor is not None:
            col = np.repeat(np.asarray(valor, dtype=np.float32), self.nv)
            self.color.data.foreach_set("color", np.stack([col, col, col, np.ones_like(col)], 1).ravel())
        self.me.update()


def mat_con_lift(nombre, base_hex, rug=0.6, teal_emis=1.2):
    """Material que vira a teal (y brilla) según el atributo de color «lift» de cada copia."""
    m = E.principled(nombre, lin(base_hex), rug=rug); nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "lift"
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*lin(base_hex), 1); mix.inputs[7].default_value = (*TEAL, 1)
    nt.links.new(at.outputs["Fac"], mix.inputs[0]); nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Emission Color"].default_value = (*TEAL, 1)
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = teal_emis
    nt.links.new(at.outputs["Fac"], mul.inputs[0]); nt.links.new(mul.outputs[0], p.inputs["Emission Strength"])
    return m


def telefono_(imagen, ancho=0.74, cuerpo_hex="#121212", fuerza=0.55):
    """Teléfono de laca negra con la captura real (1170×2532) como pantalla: (vacío padre, ancho, alto, grosor)."""
    an = ancho; sh = an * 2532 / 1170; gr = 0.07
    g = bpy.data.objects.new("Tel_" + Path(imagen).stem, None); bpy.context.collection.objects.link(g)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, gr / 2)); cu = bpy.context.active_object
    cu.scale = (an + 0.07, sh + 0.1, gr); bpy.ops.object.transform_apply(scale=True)
    bv = cu.modifiers.new("Bisel", "BEVEL"); bv.width = 0.06; bv.segments = 6
    cu.data.materials.append(E.principled("Laca", lin(cuerpo_hex), rug=0.18, coat=1.0)); bpy.ops.object.shade_smooth()
    cu.parent = g
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, gr + 0.001)); scr = bpy.context.active_object
    scr.scale = (an, sh, 1); bpy.ops.object.transform_apply(scale=True)
    mat, _ = E.pantalla("Pant_" + Path(imagen).stem, imagen, fuerza); scr.data.materials.append(mat)
    uv = scr.data.uv_layers.active
    for poly in scr.data.polygons:
        for li in poly.loop_indices:
            co = scr.data.vertices[scr.data.loops[li].vertex_index].co
            uv.data[li].uv = (co.x / an + .5, co.y / sh + .5)
    scr.parent = g
    return g, an, sh, gr


def letras(s, tam, grosor, mat):
    """Texto extruido separado en piezas sueltas, ordenadas de izquierda a derecha: [(objeto, x_centro)]."""
    ob, caja = E.texto_malla(s, tam, "T_" + s)
    for o in bpy.context.view_layer.objects: o.select_set(False)
    so = ob.modifiers.new("Grosor", "SOLIDIFY"); so.thickness = grosor; so.offset = 1.0
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier="Grosor")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="LOOSE"); bpy.ops.object.mode_set(mode="OBJECT")
    piezas = [o for o in bpy.context.selected_objects if o.name.startswith("T_")]
    for o in piezas: o.select_set(False)
    res = []
    for o in piezas:
        o.data.materials.clear(); o.data.materials.append(mat)
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        bpy.ops.object.origin_set(type="ORIGIN_GEOMETRY", center="BOUNDS"); o.select_set(False)
        res.append((o, o.location.copy()))
    res.sort(key=lambda p: p[1].x)
    return res, caja


# ================================================================== 1 · GANCHO (0–74)
def gancho():
    f0, f1 = BLOQUES["gancho"]
    sc = base(lin("#e9e3d9"), 0.2)
    E.suelo(E.principled("SueloMarfil", lin("#e6dfd3"), rug=0.85))
    tam = 1.0; n, gr, hu = 26, 0.0062, 0.0021
    cinco, c5 = E.texto_malla("5", tam, "Cinco"); resto, c4 = E.texto_malla("447", tam, "Resto")
    hueco = 0.27 * tam; ancho = (c5[1] - c5[0]) + hueco + (c4[1] - c4[0]); x0 = -ancho / 2
    cinco.location = (x0 - c5[0], -0.35, 0); resto.location = (x0 + (c5[1] - c5[0]) + hueco - c4[0], -0.35, 0)
    p, pt = E.cartulina(), E.papel_impreso("#161514", "#4a4743")
    hojas = E.pila_de_hojas(cinco, n, gr, hu, 0.0035, p, pt, 3) + E.pila_de_hojas(resto, n, gr, hu, 0.0035, p, pt, 7)
    base_z = [h.location.z for h in hojas]; base_r = [h.rotation_euler.z for h in hojas]
    capa = [i % n for i in range(len(hojas))]
    r = 0.085; sep_x = x0 + (c5[1] - c5[0]) + hueco / 2; sy = -0.35 + r * 0.9
    mat_e = E.esfera_teal(0.25); esf = E.esfera("Punto", (sep_x, sy, r), r, mat_e)
    E.area("Clave", (-3.0, 2.2, 3.0), (0, -0.2, 0), 380, (1.4, 1.0), (1.0, 0.97, 0.92))
    E.area("Relleno", (2.6, -2.4, 1.6), (0, 0, 0.1), 14, (2.5, 2.5), (0.92, 0.95, 1.0))
    E.area("Filo", (0.6, 3.2, 0.7), (0, 0, 0.1), 160, (4.0, 0.3))
    cam = cam_nueva(sc, 70, 2.8)

    def cuadro(s):
        t = tiempo(s)
        # las hojas caen una tras otra y arman el número (0–0,8 s); al caer la esfera, tiemblan
        for h, z, rz, c in zip(hojas, base_z, base_r, capa):
            ti = 0.03 * c; k = eo(seg(t, ti, ti + 0.22))
            h.hide_render = t < ti
            h.location.z = z + (1 - k) * 0.5
            h.rotation_euler.z = rz + (1 - k) * 0.35 + math.sin(c * 1.7 + t * 40) * 0.012 * math.exp(-max(0, t - 1.0) * 7) * (t > 1.0)
        # la esfera flota, cae al separador en 1,0 s (golpe) y rebota
        if t < 0.55: z = 1.15 + 0.04 * math.sin(t * 9)
        elif t < 1.0: z = lerp(1.15, r, ei(seg(t, 0.55, 1.0)))
        else: z = r + rebote(t, 1.0, 0.22)
        esf.location = (sep_x, sy, z)
        # cámara: empuje lento; de 2,0 a 2,5 s se mete en la esfera
        k = ei(seg(t, 2.0, 2.5))
        obj = Vector((-0.06, -0.62, 0.05)).lerp(Vector((sep_x, sy, r)), eio(seg(t, 1.9, 2.5)))
        poner(cam, obj, lerp(32, 22, k), 0, lerp(lerp(4.3, 4.0, seg(t, 0, 2.0)), 0.32, k), foco=(sep_x, sy, r))
    rendir(sc, f0, f1, cuadro)


# ================================================================== 2 · SALUDO (75–149)
def saludo():
    f0, f1 = BLOQUES["saludo"]
    sc = base(lin("#e9e3d9"), 0.2)
    E.suelo(E.principled("SueloMarfil", lin("#e6dfd3"), rug=0.85))
    laca = E.principled("LacaNegra", lin("#141413"), rug=0.35, coat=0.6)
    tam = 0.62
    l1, c1 = letras("Hola,", tam, 0.09, laca)
    l2, c2 = letras("somos INPLUX", tam, 0.09, laca)
    x0 = -(c2[1] - c2[0]) / 2 - 0.12
    for o, loc in l1: o.location = (loc.x + x0, loc.y + 0.55, loc.z)
    for o, loc in l2: o.location = (loc.x + x0, loc.y - 0.35, loc.z)
    L1 = [(o, o.location.copy()) for o, _ in l1]; L2 = [(o, o.location.copy()) for o, _ in l2]
    r = 0.085
    fin1 = Vector((max(o.location.x for o, _ in L1) + 0.16, 0.55 - 0.18 + r, r))  # tras la coma
    fin2 = Vector((max(o.location.x for o, _ in L2) + 0.16, -0.35 - 0.2 + r, r))   # punto final de «INPLUX.»
    ini = Vector((x0 - 0.35, 0.55 - 0.18 + r, r))
    mat_e = E.esfera_teal(0.25); esf = E.esfera("Punto", ini, r, mat_e)
    E.area("Clave", (-3.0, 2.2, 3.0), (0, -0.2, 0), 380, (1.4, 1.0), (1.0, 0.97, 0.92))
    E.area("Relleno", (2.6, -2.4, 1.6), (0, 0, 0.1), 14, (2.5, 2.5), (0.92, 0.95, 1.0))
    cam = cam_nueva(sc, 60, 4.0)
    ALTO_LEJOS = (c2[1] - c2[0] + 0.5) * 16 / 9 * 1.15     # que quepa «somos INPLUX.» con aire

    def ruta(t):
        if t < 3.0: return ini.lerp(fin1, eio(seg(t, 2.5, 3.0)))
        if t < 3.4: return fin1
        a = Vector((x0 - 0.2, fin2.y, r))
        if t < 3.7:   # salta a la segunda línea
            k = seg(t, 3.4, 3.7); p = fin1.lerp(a, eio(k)); p.z += 0.45 * 4 * k * (1 - k); return p
        return a.lerp(fin2, eio(seg(t, 3.7, 4.45)))

    def cuadro(s):
        t = tiempo(s); p = ruta(t)
        if t > 4.45: p = p + Vector((0, 0, rebote(t, 4.45, 0.12)))
        esf.location = p
        esf.rotation_euler.y = (p.x - ini.x) / r                                      # rueda
        for lista, sale in ((L1, 4.75), (L2, 4.8)):
            for i, (o, loc) in enumerate(lista):
                tp = next((tt / 100 for tt in range(250, 460) if ruta(tt / 100).x >= loc.x - 0.05 and abs(ruta(tt / 100).y - loc.y) < 0.6), 4.5)
                k = back(seg(t, tp - 0.05, tp + 0.2)); ko = ei(seg(t, sale + i * 0.012, sale + i * 0.012 + 0.18))
                o.location.z = loc.z - (1 - k) * 0.12 - ko * 0.12
                o.hide_render = k <= 0.001 or ko >= 0.999
        # cámara: sale de la esfera (2,5–2,9) y se aleja; al final vuelve a meterse en ella
        ka = eo(seg(t, 2.5, 2.95)); kz = ei(seg(t, 4.55, 5.0))
        obj_lejos = Vector((-0.12, 0.05, 0.05))
        obj = p.lerp(obj_lejos, ka).lerp(p, eio(seg(t, 4.45, 5.0)))
        alto = lerp(lerp(0.32, ALTO_LEJOS, ka), 0.32, kz)
        poner(cam, obj, lerp(22, 30, ka) * (1 - kz) + 22 * kz, 0, alto, foco=p)
    # precálculo del paso de la esfera por cada letra (lento si se hace cada cuadro)
    rendir(sc, f0, f1, cuadro)


# ================================================================== 3+4 · BUSCADORES y GIRO (150–326)
def buscadores():
    f0, f1 = BLOQUES["buscadores"]
    sc = base(lin("#e9e3d9"), 0.2)
    mundo = sc.world.node_tree.nodes["Background"]
    E.suelo(E.principled("SueloMarfil", lin("#e6dfd3"), rug=0.85))
    # 5.447 fichas reales (una por documento del corpus) alrededor de un teléfono con laudos.co
    pw, ph = 0.13, 0.17; cols = 61
    xs, ys = [], []
    i = 0
    while len(xs) < 5447:
        c, f = i % cols, i // cols; i += 1
        x, y = (c - cols / 2) * pw, (f - 46) * ph
        if abs(x) < 0.62 and abs(y) < 1.05: continue                                  # hueco del teléfono
        xs.append(x); ys.append(y)
    XY = np.stack([xs, ys], 1).astype(np.float32); N = len(XY)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    nube = Nube("Fichas", bm, N, [mat_con_lift("Ficha", "#fbfaf6", 0.62, 1.4)])
    tel, an, sh, gr = telefono_(E.PANT / "laudos-movil-2026-11-11.png", ancho=0.9, fuerza=0.9)
    r = 0.085
    mat_e = E.esfera_teal(0.25); esf = E.esfera("Punto", (0, -2, 0.3), r, mat_e)
    luz_p = bpy.data.lights.new("LuzPunto", "POINT"); luz_p.color = TEAL; luz_p.shadow_soft_size = 0.05
    lp = bpy.data.objects.new("LuzPunto", luz_p); bpy.context.collection.objects.link(lp)
    clave = E.area("Clave", (-3.0, 2.2, 4.0), (0, -0.2, 0), 900, (2.4, 1.8), (1.0, 0.97, 0.92))
    rel = E.area("Relleno", (2.6, -3.4, 2.6), (0, 0, 0.1), 60, (3.5, 3.5), (0.92, 0.95, 1.0))
    # interruptor del giro: una pastilla gris bajo la esfera
    bpy.ops.mesh.primitive_cube_add(size=1); pista = bpy.context.active_object
    pista.scale = (0.5, 0.24, 0.05); bpy.ops.object.transform_apply(scale=True)
    bvp = pista.modifiers.new("Bisel", "BEVEL"); bvp.width = 0.115; bvp.segments = 10
    pista.data.materials.append(E.principled("Pista", lin("#d9d2c6"), rug=0.4, coat=0.5)); bpy.ops.object.shade_smooth()
    cam = cam_nueva(sc, 50, 3.5)
    esc = np.array([pw * 0.86, ph * 0.86, 0.008], dtype=np.float32)

    def ruta(t):
        """La esfera es la lupa: recorre el archivo en S y termina sobre el teléfono."""
        k = seg(t, 5.0, 9.4)
        return Vector((math.sin(k * math.pi * 2.2) * 2.6 * (1 - k), lerp(-6.5, 0.0, eio(k)), 0.32))

    def cuadro(s):
        t = tiempo(s)
        p = ruta(t)
        # giro (10,3–10,9): la esfera baja a la pastilla y se desliza; el estudio se apaga
        kg = eio(seg(t, 10.15, 10.35)); kd = eio(seg(t, 10.45, 10.6)); ko = eio(seg(t, 10.5, 10.9))
        if t > 10.1:
            p = Vector((lerp(0, -0.25, kg) + kd * 0.5, lerp(0, -1.45, kg), lerp(0.32, 0.17, kg)))
        esf.location = p; lp.location = p + Vector((0, 0, 0.02))
        pista.location = (0, -1.45, 0.025 if t > 10.15 else -1)
        pista.scale = (1, 1, 1) if t > 10.15 else (0.001, 0.001, 0.001)
        pista.scale = Vector((1, 1, 1)) * back(seg(t, 10.15, 10.32))
        clave.data.energy = 900 * (1 - ko); rel.data.energy = 60 * (1 - ko); mundo.inputs[1].default_value = 0.2 * (1 - ko)
        emision(mat_e, lerp(0.25, 2.5, ko)); luz_p.energy = lerp(0.0, 25.0, ko)
        # fichas: las cercanas a la lupa se levantan, se inclinan hacia la cámara y viran a teal
        dist = np.hypot(XY[:, 0] - p.x, XY[:, 1] - p.y) if t < 10.1 else np.full(N, 9.0)
        lift = np.clip(1 - dist / 0.75, 0, 1) ** 2 * (t < 10.1)
        pos = np.column_stack([XY, 0.004 + lift * 0.16]).astype(np.float32)
        nube.poner(pos, np.tile(esc, (N, 1)), giro_x=-lift * 0.9, valor=lift)
        # cámara: vuela detrás de la lupa; 9,4–10,0 sube y muestra el archivo entero; 10,0 baja al interruptor
        ka = eo(seg(t, 5.0, 5.45))
        k_sube = eio(seg(t, 9.35, 9.95)); k_baja = eio(seg(t, 9.95, 10.3))
        obj = p + Vector((0, 0.35, -0.3))
        alto = lerp(0.32, 2.6, ka)
        obj = obj.lerp(Vector((0, -0.6, 0)), k_sube); alto = lerp(alto, 13.5, k_sube)
        obj = obj.lerp(Vector((0, -1.45, 0.1)), k_baja); alto = lerp(alto, 1.6, k_baja)
        tilt = lerp(lerp(24, 48, ka), 8, k_sube); tilt = lerp(tilt, 30, k_baja)
        kz = ei(seg(t, 10.7, 10.9)); alto = lerp(alto, 0.32, kz); obj = obj.lerp(p, kz)
        poner(cam, obj, tilt, 0, alto, foco=p)
    rendir(sc, f0, f1, cuadro)


# ================================================================== 5 · ASISTENTES (327–428)
def asistentes():
    f0, f1 = BLOQUES["asistentes"]
    sc = base((0, 0, 0), 0.0)
    E.suelo(E.principled("SueloNegro", lin("#0f0f0e"), rug=0.32, coat=0.3))
    tel, an, sh, gr = telefono_(E.PANT / "tribai-movil-2026-11-11.png", fuerza=0.55)
    tel.rotation_euler = (0, 0, math.radians(-14)); tel.location = (0.15, 0, 0)
    bpy.context.view_layer.update()
    bx, by = (335 / 390 - .5) * an, (.5 - 338 / 844) * sh
    p = tel.matrix_world @ Vector((bx, by, gr + 0.09))
    mat_e = E.esfera_teal(2.2); esf = E.esfera("Punto", p, 0.065, mat_e)
    luz = bpy.data.lights.new("LuzPunto", "POINT"); luz.energy = 25; luz.color = TEAL; luz.shadow_soft_size = 0.06
    lo = bpy.data.objects.new("LuzPunto", luz); bpy.context.collection.objects.link(lo); lo.location = p
    E.area("Clave", (0.5, -1.5, 3.0), (0.3, 0.9, 0.9), 60, (2.0, 1.2), (1.0, 0.97, 0.93))
    E.area("Filo", (-2.5, 2.5, 1.2), (0, 0, 0.2), 90, (3, 0.4), (0.85, 0.9, 1.0))
    fuentes = ["Estatuto Tributario", "Doctrina DIAN", "Jurisprudencia", "Normograma DIAN"]
    sitios = [(-0.45, 0.85, 0.85, -16), (0.15, 1.2, 1.05, -5), (0.85, 1.15, 0.98, 7), (1.35, 0.8, 0.8, 18)]
    pap = E.papel(); tinta = E.principled("Tinta", INK, rug=0.6); gris = E.principled("Renglon", lin("#c9c3b9"), rug=0.7)
    hilo = E.emisivo("Hilo", TEAL, 3.0)
    hojas, hilos = [], []
    for i, (f, (hx, hy, hz, giro)) in enumerate(zip(fuentes, sitios)):
        g = bpy.data.objects.new("Hoja" + str(i), None); bpy.context.collection.objects.link(g)
        bpy.ops.mesh.primitive_plane_add(size=1); h = bpy.context.active_object
        h.scale = (0.38, 0.5, 1); bpy.ops.object.transform_apply(scale=True); h.data.materials.append(pap)
        so = h.modifiers.new("Grosor", "SOLIDIFY"); so.thickness = 0.004; h.parent = g
        t_, c = E.texto_malla(f.upper(), 0.036, "Rot" + str(i)); t_.data.materials.append(tinta); t_.parent = g
        t_.location = (-(c[1] - c[0]) / 2 - c[0], 0.17, 0.004)
        for k in range(6):
            bpy.ops.mesh.primitive_plane_add(size=1); ren = bpy.context.active_object
            w = 0.28 if k % 3 else 0.2
            ren.scale = (w, 0.011, 1); ren.location = (-0.14 + w / 2, 0.08 - k * 0.055, 0.004)
            ren.data.materials.append(gris); ren.parent = g
        destino = (Vector((hx, hy, hz)), (math.radians(42), math.radians(giro * 0.3), math.radians(giro)))
        hojas.append((g, destino))
        cu = bpy.data.curves.new("Hilo" + str(i), "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.003
        sp = cu.splines.new("BEZIER"); sp.bezier_points.add(1)
        hob = bpy.data.objects.new("Hilo" + str(i), cu); bpy.context.collection.objects.link(hob); cu.materials.append(hilo)
        hilos.append((cu, sp))
    cam = cam_nueva(sc, 60, 2.8)
    llegadas = [12.0, 12.5, 13.0, 13.5]

    def cuadro(s):
        t = tiempo(s)
        esf.location = p + Vector((0, 0, 0.012 * math.sin(t * 7)))
        emision(mat_e, 2.2 + 1.2 * math.exp(-((t * 2) % 1) * 6) * (t > 12))       # late con el pulso
        for (g, (pos, rot)), (cu, sp), tl in zip(hojas, hilos, llegadas):
            k = eo(seg(t, tl - 0.35, tl)); g.hide_render = t < tl - 0.35
            g.location = pos + Vector((0.6, 3.2, 1.6)) * (1 - k)
            g.rotation_euler = (rot[0] + (1 - k) * 1.2, rot[1], rot[2] + (1 - k) * 0.9)
            bpy.context.view_layer.update()
            ancla = g.matrix_world @ Vector((0, -0.25, 0))
            kh = eo(seg(t, tl, tl + 0.25)); a, b = sp.bezier_points
            fin = p.lerp(ancla, kh)
            a.co, b.co = p, fin
            for q in (a, b): q.handle_left_type = q.handle_right_type = "FREE"
            a.handle_right = p + Vector((0, 0.15, 0.45)) * kh; a.handle_left = p
            b.handle_left = fin + Vector((0, -0.25, -0.3)) * kh; b.handle_right = fin
            cu.bevel_depth = 0.003 if kh > 0.01 else 0.0
        ka = eo(seg(t, 10.9, 11.45)); kz = ei(seg(t, 13.95, 14.3))
        obj = p.lerp(Vector((0.45, 0.55, 0.45)), ka).lerp(p, kz)
        poner(cam, obj, lerp(22, 46, ka) * (1 - kz) + 22 * kz, lerp(-8, 4, seg(t, 11, 14)), lerp(lerp(0.32, 4.1, ka), 0.32, kz), foco=p)
    rendir(sc, f0, f1, cuadro)


# ================================================================== 6 · PRODUCTOS (429–599)
PRODUCTOS = ["tribai", "gobia", "laudos", "porkia", "mimotoya"]   # Kelsen espera confirmación de Cristian


def productos():
    f0, f1 = BLOQUES["productos"]
    sc = base((0, 0, 0), 0.0)
    E.suelo(E.principled("SueloNegro", lin("#0f0f0e"), rug=0.3, coat=0.4))
    n = len(PRODUCTOS); R = 1.55
    plato = bpy.data.objects.new("Plato", None); bpy.context.collection.objects.link(plato)
    tops = []
    for i, nom in enumerate(PRODUCTOS):
        tel, an, sh, gr = telefono_(E.PANT / f"{nom}-movil-2026-11-11.png", ancho=0.62, fuerza=0.7)
        a = 2 * math.pi * i / n
        # de pie, mirando hacia afuera, un poco echado hacia atrás
        tel.rotation_euler = (math.radians(78), 0, a)
        tel.location = (math.sin(a) * R, -math.cos(a) * R, 0.02 + (sh + 0.1) / 2 * math.sin(math.radians(78)))
        tel.parent = plato
        tops.append((tel, Vector((0, sh / 2 + 0.05 + 0.08, gr))))
    mat_e = E.esfera_teal(2.0); esf = E.esfera("Punto", (0, -R, 1.2), 0.07, mat_e)
    luz = bpy.data.lights.new("LuzPunto", "POINT"); luz.energy = 18; luz.color = TEAL
    lo = bpy.data.objects.new("LuzPunto", luz); bpy.context.collection.objects.link(lo)
    E.area("Filo1", (-2.6, 1.5, 2.2), (0, 0, 0.6), 160, (0.4, 3.0), (0.85, 0.9, 1.0))
    E.area("Filo2", (2.6, 1.5, 2.2), (0, 0, 0.6), 160, (0.4, 3.0), (1.0, 0.95, 0.9))
    E.area("Clave", (0, -4, 3), (0, -R, 0.6), 40, (2, 1.5))
    cam = cam_nueva(sc, 50, 2.2)
    inicios = [14.6 + i * 1.08 for i in range(n)]

    def cuadro(s):
        t = tiempo(s)
        paso = sum(t >= ti for ti in inicios) - 1; paso = max(0, paso)
        k = eio(seg(t, inicios[paso] - 0.0, inicios[paso] + 0.35)) if paso > 0 else 1.0
        giro = -(2 * math.pi / n) * (paso - 1 + k) if paso > 0 else 0.0
        plato.rotation_euler.z = giro
        bpy.context.view_layer.update()
        tel, top = tops[paso]; arriba = tel.matrix_world @ top
        if paso > 0 and k < 1:
            tel0, top0 = tops[paso - 1]; antes = tel0.matrix_world @ top0
            q = antes.lerp(arriba, k); q.z += 0.5 * 4 * k * (1 - k); esf.location = q
        else:
            esf.location = arriba + Vector((0, 0, rebote(t, inicios[paso] + 0.35, 0.08)))
        if t < 14.6: esf.location = arriba
        lo.location = esf.location + Vector((0, -0.1, 0))
        ka = eo(seg(t, 14.3, 14.8)); kz = ei(seg(t, 19.65, 20.0))
        obj = esf.location.lerp(Vector((0, -R, 0.85)), ka).lerp(esf.location, kz)
        poner(cam, obj, lerp(22, 74, ka) * (1 - kz) + 30 * kz, 0, lerp(lerp(0.3, 2.9, ka), 0.3, kz), foco=esf.location)
    rendir(sc, f0, f1, cuadro)


# ================================================================== 7–9 · CUENTA, TRAMA Y FIRMA (600–935)
def final():
    f0, f1 = BLOQUES["final"]
    sc = base((0, 0, 0), 0.0)
    E.suelo(E.principled("SueloNegro", (0.0, 0.0, 0.0), rug=1.0))
    img = bpy.data.images.load(str(E.GALERIA)); iw, ih = img.size
    buf = np.empty(iw * ih * 4, dtype=np.float32); img.pixels.foreach_get(buf)
    px = buf.reshape(ih, iw, 4)[::-1, :, 0]
    cols, filas, cel = 60, 107, 0.1
    ew = 2100 / 1080 * cols * cel; esc = ew / iw
    ex = (640 / 1080) * cols * cel - 1417 * esc; ey = (600 / 1920) * filas * cel - 800 * esc
    I, J = np.meshgrid(np.arange(cols), np.arange(filas))
    x, y = I * cel + cel / 2, J * cel + cel / 2
    u, v = ((x - ex) / esc).astype(int), ((y - ey) / esc).astype(int)
    den = (u >= 0) & (u < iw) & (v >= 0) & (v < ih)
    b = np.zeros_like(x); b[den] = px[v[den], u[den]]
    b = np.clip((b - .06) / .94, 0, 1) ** 1.1 * (1 - np.clip((y - 6.7) / 1.3, 0, 1))
    r_img = np.where(b > .04, cel * 0.49 * np.sqrt(b), cel * 0.055).ravel().astype(np.float32)
    X = (x - cols * cel / 2).ravel(); Y = (-(y - filas * cel / 2)).ravel()
    k = int(np.argmin((x.ravel() - 4.3) ** 2 + (y.ravel() - 7.0) ** 2)); P = np.array([X[k], Y[k]])
    keep = np.arange(len(X)) != k
    X, Y, r_img, yy = X[keep], Y[keep], r_img[keep], y.ravel()[keep]
    d = np.hypot(X - P[0], Y - P[1]); orden = np.argsort(np.argsort(d))      # rango por cercanía al punto
    fondo_pt = r_img <= cel * 0.056
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=1.0)
    nube = Nube("Trama", bm, len(X), [E.principled("Blanco", lin("#fbf9f5"), rug=0.3, coat=0.4, emis=0.12, emis_color=lin("#fbf9f5")),
                                         E.principled("FondoPunto", lin("#1d1c1b"), rug=0.7)])
    nube.material_por_copia(np.zeros(len(X), dtype=np.int32))
    estado_mat = {"fondo": 0}
    r0 = cel * 0.26
    mat_e = E.esfera_teal(4.0); esf = E.esfera("Punto", (P[0], P[1], cel * 0.55), cel * 0.55, mat_e)
    luz = bpy.data.lights.new("LuzPunto", "POINT"); luz.energy = 6; luz.color = TEAL
    lo = bpy.data.objects.new("LuzPunto", luz); bpy.context.collection.objects.link(lo); lo.location = (P[0], P[1], 0.15)
    rasante = E.sol("Rasante", 18, -58, 7.0, angulo=1.0, color=(1.0, 0.96, 0.9))
    E.area("Cenital", (0, 0, 12), (0, 0, 0), 300, (12, 18), (0.85, 0.9, 1.0))
    cam = cam_nueva(sc, 85, 6.0)
    PASOS = [(20.0, 1), (20.25, 2), (20.5, 4), (20.75, 8), (21.0, 16), (21.5, 64), (22.0, 256), (22.5, 1024), (23.0, 5447), (23.25, len(X) + 1)]
    pos = np.zeros((len(X), 3), dtype=np.float32); pos[:, 0], pos[:, 1] = X, Y
    esc3 = np.zeros((len(X), 3), dtype=np.float32)
    Pv = Vector((P[0], P[1], cel * 0.55))

    def cuadro(s):
        t = tiempo(s)
        n_vis, t_paso = 1, 20.0
        for tp, nn in PASOS:
            if t >= tp: n_vis, t_paso = nn, tp
        n_vis -= 1                                                             # el protagonista ya está
        visible = orden < n_vis
        nuevo = visible & (orden >= max(0, [nn for tp, nn in PASOS if tp < t_paso][-1] - 1 if t_paso > 20.0 else 0))
        pop = np.where(nuevo, back(seg(t, t_paso, t_paso + 0.16)), 1.0)
        r = np.where(visible, r0 * pop, 0.0)
        # ola (23,3–24,5) desde el punto
        if 23.3 < t < 24.6:
            r = r * (1 + 0.9 * np.exp(-((d - 11.0 * (t - 23.3)) ** 2) / (2 * 0.55 ** 2)))
        # se vuelve la galería de bustos (24,35–25,3), de arriba abajo
        km = np.clip((t - (24.35 + 0.55 * yy / (filas * cel))) / 0.45, 0, 1); km = km * km * (3 - 2 * km)
        r = r + (r_img - r) * km * (t > 24.3)
        n_fondo = int(((km > 0.5) & fondo_pt).sum()) if t > 24.3 else 0
        if n_fondo != estado_mat["fondo"]:
            nube.material_por_copia(((km > 0.5) & fondo_pt).astype(np.int32)); estado_mat["fondo"] = n_fondo
        # barrido de luz (27,9–28,9)
        rasante.rotation_euler.z = math.radians(lerp(-58, -15, eio(seg(t, 27.9, 28.9))))
        rasante.data.energy = 7.0 + 5.0 * math.sin(math.pi * seg(t, 27.9, 28.9))
        pos[:, 2] = r; esc3[:, 0] = esc3[:, 1] = esc3[:, 2] = r
        nube.poner(pos, esc3)
        esf.location = Pv + Vector((0, 0, rebote(t, 20.0, 0.05)))
        # cámara: sale de la esfera, sube y se aleja con la cuenta; desde 23,5 queda casi cenital
        k1 = eo(seg(t, 20.0, 20.4)); k2 = eio(seg(t, 20.4, 23.4))
        alto = lerp(lerp(0.3, 1.2, k1), filas * cel * 0.98, k2) * lerp(1.0, 0.965, eio(seg(t, 24.4, 31.2)))
        obj = Pv.lerp(Vector((0, 0, 0)), k2)
        poner(cam, obj, lerp(38, 14, k2), lerp(0, -4, k2), alto, foco=Vector((0, 1.0, 0)).lerp(Pv, 1 - k2))
    rendir(sc, f0, f1, cuadro)


FUNCIONES = {"gancho": gancho, "saludo": saludo, "buscadores": buscadores, "asistentes": asistentes,
             "productos": productos, "final": final}
if __name__ == "__main__":
    pedidos = [a for a in ARGS if not a.startswith("--") and a in FUNCIONES or a == "todos"]
    if "todos" in pedidos: pedidos = list(FUNCIONES)
    for nombre in pedidos:
        print("==", nombre, flush=True); FUNCIONES[nombre]()
