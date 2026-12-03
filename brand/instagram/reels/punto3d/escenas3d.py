"""Reel «El punto» v2 en Blender (Cycles, Metal). Sin interfaz:

  blender -b -P escenas3d.py -- estilo_gancho     cuadro de estilo: «5.447» hecho de hojas apiladas, la esfera de separador
  blender -b -P escenas3d.py -- estilo_tribai     cuadro de estilo: estudio apagado, teléfono con Tribai real, la esfera es «enviar»
  blender -b -P escenas3d.py -- estilo_trama      cuadro de estilo: 6.420 esferas con el tamaño de la galería de bustos, luz rasante
  ... -- <escena> --previa                        32 muestras al 50 %

Dirección de arte: estudio de producto. Protagonista = una esfera teal (#00d7ca) brillante. Papel, laca negra, marfil.
Salida: out/<escena>/NNNN.png. Tipografía plana (cabeceras) se superpone luego en 2D para que quede nítida.
Reutiliza la receta de ../../simbolo/tres_d.py (Cycles Metal, AgX, desenfoque de movimiento, cámara con sensor vertical).
"""
import math, os, random, sys, time
from pathlib import Path
import bpy, bmesh
from mathutils import Vector, Matrix

D = Path(__file__).resolve().parent
IG = D.parent.parent                                   # brand/instagram
FUENTE = IG / "panteon/assets/RethinkSans-Medium.ttf"
PANT = IG / "panteon/assets/pantallas"
GALERIA = IG / "dia-d-reglas/mj-bn/galeria.jpg"
W, H, FPS = 1080, 1920, 30
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIA = "--previa" in ARGS
MUESTRAS = int(os.environ.get("MUESTRAS", 32 if PREVIA else 160))


def lin(hexa):
    """#rrggbb sRGB → RGB lineal (Blender trabaja en lineal)."""
    c = [int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)


TEAL, IVORY, INK = lin("#00d7ca"), lin("#f6f2ec"), lin("#0c0c0b")


# ------------------------------------------------------------------ base
def limpiar(fondo=(0.8, 0.78, 0.74), fuerza_mundo=0.3):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "METAL"; pr.refresh_devices()
    for d in pr.devices: d.use = d.type == "METAL"
    sc.cycles.device = "GPU"; sc.cycles.samples = MUESTRAS
    sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.resolution_percentage = 50 if PREVIA else 100
    sc.render.fps = FPS
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "Standard"      # colores de marca exactos (el AgX lava el teal en las luces)
    sc.view_settings.look = "None"; sc.view_settings.exposure = 0.0
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
    w = bpy.data.worlds.new("Mundo"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (*fondo, 1); bg.inputs[1].default_value = fuerza_mundo
    return sc


def principled(nombre, color, rug=0.5, coat=0.0, metal=0.0, emis=0.0, emis_color=None):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1); p.inputs["Roughness"].default_value = rug
    p.inputs["Metallic"].default_value = metal; p.inputs["Coat Weight"].default_value = coat
    p.inputs["Coat Roughness"].default_value = 0.04
    if emis:
        p.inputs["Emission Color"].default_value = (*(emis_color or color), 1); p.inputs["Emission Strength"].default_value = emis
    return m


def esfera_teal(brillo=1.2):
    """La protagonista: laca teal con barniz y algo de luz propia (en lo oscuro sube `brillo`)."""
    return principled("EsferaTeal", TEAL, rug=0.12, coat=1.0, emis=brillo, emis_color=TEAL)


def emisivo(nombre, color, fuerza):
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*color, 1); e.inputs[1].default_value = fuerza
    nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0]); return m


def pantalla(nombre, imagen, fuerza=1.0):
    """Material de pantalla: la captura real como luz (no la ilumina el estudio, brilla ella)."""
    m = bpy.data.materials.new(nombre); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(str(imagen)); tx.interpolation = "Cubic"
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs[1].default_value = fuerza
    nt.links.new(tx.outputs["Color"], e.inputs[0]); nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m, tx.image


def suelo(mat, tam=60):
    bpy.ops.mesh.primitive_plane_add(size=tam, location=(0, 0, 0)); ob = bpy.context.active_object
    ob.name = "Suelo"; ob.data.materials.append(mat); return ob


def esfera(nombre, centro, r, mat, seg=64):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=centro)
    ob = bpy.context.active_object; ob.name = nombre; ob.data.materials.append(mat)
    bpy.ops.object.shade_smooth(); return ob


def area(nombre, pos, mira, energia, tam, color=(1, 1, 1), visible=False):
    l = bpy.data.lights.new(nombre, "AREA"); l.energy = energia; l.shape = "RECTANGLE"
    l.size, l.size_y = tam; l.color = color
    ob = bpy.data.objects.new(nombre, l); bpy.context.collection.objects.link(ob); ob.location = pos
    ob.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); ob.visible_camera = visible
    return ob


def sol(nombre, elev, azim, energia, angulo=2.0, color=(1, 1, 1)):
    l = bpy.data.lights.new(nombre, "SUN"); l.energy = energia; l.angle = math.radians(angulo); l.color = color
    ob = bpy.data.objects.new(nombre, l); bpy.context.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90 - elev), 0, math.radians(azim)); return ob


def camara(sc, objetivo, tilt, azim, alto_vis, lente=50, fstop=None, foco=None):
    """Cámara a `tilt` grados de la vertical, girada `azim` en Z, viendo `alto_vis` de alto en el objetivo."""
    cd = bpy.data.cameras.new("Cam"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36.0; cd.lens = lente
    cd.clip_start = 0.01; cd.clip_end = 500
    cam = bpy.data.objects.new("Cam", cd); bpy.context.collection.objects.link(cam); sc.camera = cam
    d = alto_vis * lente / 36.0; th, ph = math.radians(tilt), math.radians(azim)
    o = Vector(objetivo)
    cam.location = o + Vector((math.sin(th) * math.sin(ph), -math.sin(th) * math.cos(ph), math.cos(th))) * d
    cam.rotation_euler = (o - cam.location).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = (Vector(foco or objetivo) - cam.location).length
    return cam


def texto_malla(s, tam=1.0, nombre="Texto"):
    """Texto Rethink Sans como malla plana (cara en z=0), con su caja para posicionar."""
    cu = bpy.data.curves.new(nombre, "FONT"); cu.body = s; cu.size = tam
    cu.font = bpy.data.fonts.load(str(FUENTE)); cu.resolution_u = 6
    ob = bpy.data.objects.new(nombre, cu); bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    bpy.ops.object.convert(target="MESH"); ob.select_set(False)
    xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]
    return ob, (min(xs), max(xs), min(ys), max(ys))


def rendir(sc, out, cuadro=0):
    out.mkdir(parents=True, exist_ok=True); sc.frame_set(cuadro)
    sc.render.filepath = str(out / f"{cuadro:04d}.png"); t0 = time.time()
    bpy.ops.render.render(write_still=True); print(f"  {out.name} {cuadro}  {time.time() - t0:.0f} s", flush=True)


# ------------------------------------------------------------------ materiales de la casa
def papel():
    m = principled("Papel", lin("#fbfaf6"), rug=0.62)
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Subsurface Weight"].default_value = 0.08; p.inputs["Subsurface Radius"].default_value = (0.02, 0.02, 0.02)
    return m


def cartulina():
    """Cartulina negra: las cifras del gancho son pilas de documentos en tinta (contraste de la referencia)."""
    return principled("Cartulina", lin("#161514"), rug=0.48, coat=0.15)


def papel_impreso(base="#fbfaf6", tinta="#b9b3a9"):
    """Hoja de encima: renglones como de documento (bandas en coordenadas de objeto)."""
    m = papel(); m.name = "PapelImpreso"; nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    p.inputs["Subsurface Weight"].default_value = 0.0
    co = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(co.outputs["Object"], sep.inputs[0])
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = 60
    nt.links.new(sep.outputs["Y"], mul.inputs[0])
    fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"; nt.links.new(mul.outputs[0], fr.inputs[0])
    lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = 0.28
    nt.links.new(fr.outputs[0], lt.inputs[0])
    # renglones cortados a trozos para que parezcan palabras
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 9
    nt.links.new(co.outputs["Object"], nz.inputs["Vector"])
    gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.42
    nt.links.new(nz.outputs["Fac"], gt.inputs[0])
    y = nt.nodes.new("ShaderNodeMath"); y.operation = "MULTIPLY"; nt.links.new(lt.outputs[0], y.inputs[0]); nt.links.new(gt.outputs[0], y.inputs[1])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*lin(base), 1); mix.inputs[7].default_value = (*lin(tinta), 1)
    nt.links.new(y.outputs[0], mix.inputs[0]); nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    return m


def pila_de_hojas(malla_base, n, grosor, hueco, desorden, mat, mat_tapa, semilla=3):
    """Apila `n` copias delgadas de la silueta: el número queda hecho de hojas, con el canto a la vista."""
    random.seed(semilla); hojas = []
    for i in range(n):
        ob = malla_base.copy(); ob.data = malla_base.data.copy(); bpy.context.collection.objects.link(ob)
        bm = bmesh.new(); bm.from_mesh(ob.data)
        r = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        bmesh.ops.translate(bm, vec=(0, 0, grosor), verts=[e for e in r["geom"] if isinstance(e, bmesh.types.BMVert)])
        bm.to_mesh(ob.data); bm.free()
        ob.location = (malla_base.location.x + random.uniform(-desorden, desorden),
                       malla_base.location.y + random.uniform(-desorden, desorden), i * (grosor + hueco))
        ob.rotation_euler = (0, 0, random.uniform(-1, 1) * math.radians(1.1))
        ob.data.materials.clear(); ob.data.materials.append(mat_tapa if i == n - 1 else mat)
        bev = ob.modifiers.new("Bisel", "BEVEL"); bev.width = grosor * 0.35; bev.segments = 2
        hojas.append(ob)
    bpy.data.objects.remove(malla_base)
    return hojas


# ------------------------------------------------------------------ cuadros de estilo
def estilo_gancho():
    """«5.447»: cada cifra es una pila de hojas; la esfera es el separador de miles y descansa en el suelo."""
    sc = limpiar(fondo=lin("#e9e3d9"), fuerza_mundo=0.2)
    suelo(principled("SueloMarfil", lin("#e6dfd3"), rug=0.85))
    tam = 1.0; n, gr, hu = 26, 0.0062, 0.0021
    cinco, c5 = texto_malla("5", tam, "Cinco"); resto, c4 = texto_malla("447", tam, "Resto")
    hueco = 0.27 * tam
    ancho = (c5[1] - c5[0]) + hueco + (c4[1] - c4[0])
    x0 = -ancho / 2
    cinco.location = (x0 - c5[0], -0.35, 0); resto.location = (x0 + (c5[1] - c5[0]) + hueco - c4[0], -0.35, 0)
    p, pt = cartulina(), papel_impreso("#161514", "#4a4743")
    pila_de_hojas(cinco, n, gr, hu, 0.0035, p, pt, 3)
    pila_de_hojas(resto, n, gr, hu, 0.0035, p, pt, 7)
    r = 0.085
    sep_x = x0 + (c5[1] - c5[0]) + hueco / 2
    esfera("Punto", (sep_x, -0.35 + r * 0.9, r), r, esfera_teal(0.25))
    # luz: softbox grande arriba-izquierda-atrás (sombras hacia cámara-derecha) + relleno frío + filo
    # clave más chica y más baja: sombra definida y larga hacia la derecha-abajo
    area("Clave", (-3.0, 2.2, 3.0), (0, -0.2, 0), 380, (1.4, 1.0), (1.0, 0.97, 0.92))
    area("Relleno", (2.6, -2.4, 1.6), (0, 0, 0.1), 14, (2.5, 2.5), (0.92, 0.95, 1.0))
    area("Filo", (0.6, 3.2, 0.7), (0, 0, 0.1), 160, (4.0, 0.3))
    # cifras en el tercio alto: el pie queda libre para «documentos»
    camara(sc, (-0.06, -0.62, 0.05), tilt=32, azim=0, alto_vis=4.3, lente=70, fstop=2.8, foco=(sep_x, -0.3, r))
    rendir(sc, D / "out/estilo_gancho")


def estilo_tribai():
    """Estudio apagado: teléfono con la captura real de app.tribai.co; la esfera ocupa el botón de enviar y alumbra."""
    sc = limpiar(fondo=(0.0, 0.0, 0.0), fuerza_mundo=0.0)
    suelo(principled("SueloNegro", lin("#0f0f0e"), rug=0.32, coat=0.3))
    # teléfono: cuerpo de laca negra con bisel, pantalla con la captura (1170 × 2532)
    an, al, gr = 0.74, 0.74 * 2532 / 1170 + 0.06, 0.07
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, gr / 2)); cuerpo = bpy.context.active_object
    cuerpo.scale = (an + 0.05, al + 0.05, gr); bpy.ops.object.transform_apply(scale=True)
    bev = cuerpo.modifiers.new("Bisel", "BEVEL"); bev.width = 0.06; bev.segments = 8
    cuerpo.data.materials.append(principled("Laca", lin("#121212"), rug=0.18, coat=1.0)); bpy.ops.object.shade_smooth()
    sw, sh = an - 0.02, an * 2532 / 1170 - 0.02 * 2532 / 1170
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, gr + 0.001)); scr = bpy.context.active_object
    scr.scale = (sw, sh, 1); bpy.ops.object.transform_apply(scale=True)
    mat, _ = pantalla("Tribai", PANT / "tribai-movil-2026-11-11.png", 0.55); scr.data.materials.append(mat)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.uv.smart_project(); bpy.ops.object.mode_set(mode="OBJECT")
    # UV exacta: el plano unitario ya viene con UV 0–1; smart_project la rota, así que la rehago
    for poly in scr.data.polygons:
        for li in poly.loop_indices:
            v = scr.data.vertices[scr.data.loops[li].vertex_index].co
            scr.data.uv_layers.active.data[li].uv = (v.x / sw + .5, v.y / sh + .5)
    tel = [cuerpo, scr]
    piv = bpy.data.objects.new("Telefono", None); bpy.context.collection.objects.link(piv)
    for o in tel: o.parent = piv
    piv.rotation_euler = (0, 0, math.radians(-14)); piv.location = (0.15, 0, 0)
    # el botón «enviar» de la captura está en (335/390, 338/844) desde arriba-izquierda
    bx, by = (335 / 390 - .5) * sw, (.5 - 338 / 844) * sh
    p_local = Vector((bx, by, gr + 0.09))
    p = piv.matrix_world @ p_local if False else (Matrix.Translation(piv.location) @ Matrix.Rotation(piv.rotation_euler.z, 4, "Z")) @ p_local
    esfera("Punto", p, 0.065, esfera_teal(2.2))
    # cuatro fuentes (las fichas de la pantalla): hojas que flotan arriba-atrás, unidas a la esfera con hilos de luz
    fuentes = ["Estatuto Tributario", "Doctrina DIAN", "Jurisprudencia", "Normograma DIAN"]
    hilo = emisivo("Hilo", TEAL, 3.0); pap = papel(); tinta = principled("Tinta", INK, rug=0.6)
    gris = principled("Renglon", lin("#c9c3b9"), rug=0.7)
    sitios = [(-0.45, 0.85, 0.85, -16), (0.15, 1.2, 1.05, -5), (0.85, 1.15, 0.98, 7), (1.35, 0.8, 0.8, 18)]
    for i, (f, (hx, hy, hz, giro)) in enumerate(zip(fuentes, sitios)):
        g = bpy.data.objects.new("Hoja" + str(i), None); bpy.context.collection.objects.link(g)
        bpy.ops.mesh.primitive_plane_add(size=1); h = bpy.context.active_object
        h.scale = (0.38, 0.5, 1); bpy.ops.object.transform_apply(scale=True); h.data.materials.append(pap)
        so = h.modifiers.new("Grosor", "SOLIDIFY"); so.thickness = 0.004; h.parent = g
        t, c = texto_malla(f.upper(), 0.036, "Rot" + str(i)); t.data.materials.append(tinta); t.parent = g
        t.location = (-(c[1] - c[0]) / 2 - c[0], 0.17, 0.004)
        for k in range(6):
            bpy.ops.mesh.primitive_plane_add(size=1); ren = bpy.context.active_object
            ancho = 0.28 if k % 3 else 0.2
            ren.scale = (ancho, 0.011, 1); ren.location = (-0.14 + ancho / 2, 0.08 - k * 0.055, 0.004)
            ren.data.materials.append(gris); ren.parent = g
        g.location = (hx, hy, hz)
        g.rotation_euler = (math.radians(42), math.radians(giro * 0.3), math.radians(giro))
        bpy.context.view_layer.update()
        ancla = g.matrix_world @ Vector((0, -0.25, 0))
        cu = bpy.data.curves.new("Hilo" + str(i), "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.003
        sp = cu.splines.new("BEZIER"); sp.bezier_points.add(1); a, b = sp.bezier_points
        a.co, b.co = p, ancla
        a.handle_left_type = a.handle_right_type = b.handle_left_type = b.handle_right_type = "FREE"
        a.handle_right = p + Vector((0, 0.15, 0.45)); a.handle_left = p - Vector((0, 0.15, 0.45))
        b.handle_left = ancla + Vector((0, -0.25, -0.3)); b.handle_right = ancla - Vector((0, -0.25, -0.3))
        hob = bpy.data.objects.new("Hilo" + str(i), cu); bpy.context.collection.objects.link(hob); cu.materials.append(hilo)
    luz = bpy.data.lights.new("LuzPunto", "POINT"); luz.energy = 25; luz.color = TEAL; luz.shadow_soft_size = 0.06
    lo = bpy.data.objects.new("LuzPunto", luz); bpy.context.collection.objects.link(lo); lo.location = p
    area("Clave", (0.5, -1.5, 3.0), (0.3, 0.9, 0.9), 60, (2.0, 1.2), (1.0, 0.97, 0.93))
    area("Filo", (-2.5, 2.5, 1.2), (0, 0, 0.2), 90, (3, 0.4), (0.85, 0.9, 1.0))
    camara(sc, (0.45, 0.55, 0.45), tilt=46, azim=-8, alto_vis=4.1, lente=60, fstop=2.8, foco=p)
    rendir(sc, D / "out/estilo_tribai")


def estilo_trama():
    """6.420 esferas en rejilla; su radio sale del brillo de la galería de bustos. Luz rasante con sombras largas."""
    sc = limpiar(fondo=(0, 0, 0), fuerza_mundo=0.0)
    suelo(principled("SueloNegro", (0.0, 0.0, 0.0), rug=1.0))
    img = bpy.data.images.load(str(GALERIA)); iw, ih = img.size
    import numpy as np
    buf = np.empty(iw * ih * 4, dtype=np.float32); img.pixels.foreach_get(buf)       # rápido (no pixels[:])
    px = buf.reshape(ih, iw, 4)[::-1, :, 0]                                            # fila 0 = arriba
    cols, filas, cel = 60, 107, 0.1
    ew = 2100 / 1080 * cols * cel; esc = ew / iw
    ex = (640 / 1080) * cols * cel - 1417 * esc; ey = (600 / 1920) * filas * cel - 800 * esc
    I, J = np.meshgrid(np.arange(cols), np.arange(filas))
    x, y = I * cel + cel / 2, J * cel + cel / 2                                        # y hacia abajo, como la imagen
    u, v = ((x - ex) / esc).astype(int), ((y - ey) / esc).astype(int)
    dentro = (u >= 0) & (u < iw) & (v >= 0) & (v < ih)
    b = np.zeros_like(x); b[dentro] = px[v[dentro], u[dentro]]
    b = np.clip((b - .06) / .94, 0, 1) ** 1.1 * (1 - np.clip((y - 6.7) / 1.3, 0, 1))    # pie oscuro para el texto (desde 1.200 px de 1.920)
    r = np.where(b > .04, cel * 0.49 * np.sqrt(b), cel * 0.055)
    X, Y = (x - cols * cel / 2).ravel(), (-(y - filas * cel / 2)).ravel(); r = r.ravel()
    k = int(np.argmin((x.ravel() - 4.3) ** 2 + (y.ravel() - 7.0) ** 2)); prot = (X[k], Y[k])
    fondo_pt = (r.reshape(-1) <= cel * 0.056)
    X, Y, r, fondo_pt = np.delete(X, k), np.delete(Y, k), np.delete(r, k), np.delete(fondo_pt, k)
    # una esfera plantilla repetida con numpy: vértices escalados y desplazados, caras con índice corrido
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=1.0)
    tv = np.array([vv.co[:] for vv in bm.verts], dtype=np.float32)
    tf = [[vv.index for vv in f.verts] for f in bm.faces]; bm.free()
    nv, n = len(tv), len(X)
    V = (tv[None, :, :] * r[:, None, None] + np.stack([X, Y, r], 1)[:, None, :]).reshape(-1, 3)
    largos = np.array([len(f) for f in tf]); plano_f = np.concatenate(tf)
    F = (plano_f[None, :] + (np.arange(n) * nv)[:, None]).ravel()
    me = bpy.data.meshes.new("Trama")
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(len(F)); me.loops.foreach_set("vertex_index", F.astype(np.int32))
    me.polygons.add(n * len(tf))
    inicios = (np.concatenate([[0], np.cumsum(np.tile(largos, n))[:-1]])).astype(np.int32)
    me.polygons.foreach_set("loop_start", inicios)
    me.update(calc_edges=True); me.validate()
    me.polygons.foreach_set("material_index", np.repeat(fondo_pt.astype(np.int32), len(tf)))
    ob = bpy.data.objects.new("Trama", me); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(principled("Blanco", lin("#fbf9f5"), rug=0.3, coat=0.4, emis=0.12, emis_color=lin("#fbf9f5")))
    ob.data.materials.append(principled("FondoPunto", lin("#1d1c1b"), rug=0.7))
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), dtype=bool))
    esfera("Punto", (prot[0], prot[1], cel * 0.55), cel * 0.55, esfera_teal(4.0))
    sol("Rasante", 18, -58, 7.0, angulo=1.0, color=(1.0, 0.96, 0.9))
    area("Cenital", (0, 0, 12), (0, 0, 0), 300, (12, 18), (0.85, 0.9, 1.0))
    camara(sc, (0, 0, 0), tilt=14, azim=-4, alto_vis=filas * cel * 0.98, lente=85, fstop=6.0, foco=(0, 1.0, 0))
    rendir(sc, D / "out/estilo_trama")


ESCENAS = {"estilo_gancho": estilo_gancho, "estilo_tribai": estilo_tribai, "estilo_trama": estilo_trama}
if __name__ == "__main__":
    for a in [a for a in ARGS if not a.startswith("--")] or list(ESCENAS):
        print("==", a, flush=True); ESCENAS[a]()
