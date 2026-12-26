"""Render detail Cycles: potongan transparan (dahan, ilalang) dan galeri (kamboja, lentera, kolam) versi redup + terang."""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(__file__))
import bpy, dunia
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; MANA = A[0].split(','); PCT = int(A[1]); SPP = int(A[2])
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/') + '/' + 'blender/detail/'; os.makedirs(OUT, exist_ok=True); rr = random.Random(9)

def lampu(kind, loc, tgt, col, e, size=1.0):
    d = bpy.data.lights.new('l', kind); d.color = col; d.energy = e
    if kind == 'AREA': d.size = size
    elif kind == 'SUN': d.angle = .02
    else: d.shadow_soft_size = size
    o = bpy.data.objects.new('l', d); o.location = loc; bpy.context.scene.collection.objects.link(o)
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def render(nama, w, h, alpha=False):
    s = bpy.context.scene; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = PCT; s.render.film_transparent = alpha
    s.cycles.samples = SPP; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.sample_clamp_indirect = 3
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA' if alpha else 'RGB'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.filepath = OUT + nama + '.png'; bpy.ops.render.render(write_still=True); print('JADI', nama, flush=True)

def dunia_kosong(col=(.05, .11, .17), k=.5):
    s = dunia.reset(); M = dunia.materials(); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = k; return s, M

def daun_dekat(M):
    m = M['daun']; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'warna'
    c = dunia._mul(nt, at.outputs['Color'], dunia._ramp(nt, dunia._noise(nt, 7), [(.3, (.6, .7, .7)), (.7, (1.3, 1.2, .9))])); nt.links.new(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .38
    b.inputs['Transmission Weight'].default_value = .12; dunia._bump(nt, b, dunia._noise(nt, 24), .25, .01)

def halus(o):
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = 1; m.render_levels = 1; return o

def dahan():
    s, M = dunia_kosong(k=.35)
    daun_dekat(M); halus(dunia.pohon('d', M, (-2.75, 0, -1.15), 4.0, 21, (1, .90, .80), 5, 1.75, Vector((.93, 0, .36)).normalized(), True))
    dunia.kamera((0, -7, .30), (0, 0, .30), 50); lampu('SUN', (3, 6, 5), (0, 0, 0), (1, .78, .5), 5); lampu('AREA', (-2, -5, 3), (-.5, 0, .3), (.62, .82, 1), 420, 2.5); lampu('POINT', (-2.0, -1.4, -1.2), (0, 0, 0), (1, .42, .13), 110, .2)
    render('dahan', 1500, 1000, True)

def ilalang():
    s, M = dunia_kosong(k=.30); m, nt, b = dunia._mat('helai'); b.inputs['Base Color'].default_value = (.10, .16, .07, 1); b.inputs['Roughness'].default_value = .55; M['helai'] = m
    m, nt, b = dunia._mat('malai'); b.inputs['Base Color'].default_value = (.78, .66, .52, 1); b.inputs['Roughness'].default_value = .8; M['malai'] = m
    k = dunia.Kelompok('i', M)
    def helai(x, y, L, lean, w, mat='helai'):
        i = k.slot(mat); a = rr.uniform(-.5, .5); P = []
        for q in range(12):
            t = q / 11; c = Vector((x + lean * L * t ** 1.9, y + a * L * t * t * .5, L * (t - .30 * abs(lean) * t ** 3))); ww = w * (1 - t) ** .7 + .0008
            P.append((k.bm.verts.new(c + Vector((-ww, 0, 0))), k.bm.verts.new(c + Vector((ww, 0, 0)))))
        for p, q in zip(P, P[1:]):
            f = k.bm.faces.new((p[0], p[1], q[1], q[0])); f.material_index = i; f.smooth = True
        return c
    for _ in range(1500):
        x = rr.uniform(-2.7, 2.7); r = math.exp(-((x + .9) / 1.5) ** 2); helai(x, rr.uniform(-.6, .8), rr.uniform(.35, .75) + r * rr.uniform(.2, .75), rr.gauss(.12, .34), rr.uniform(.003, .008))
    for _ in range(26):
        x = rr.gauss(-.7, 1.05); L = rr.uniform(1.25, 2.15); lean = rr.uniform(.05, .32); pts = [Vector((x + lean * L * t ** 2, 0, L * t)) for t in [q / 14 for q in range(15)]]; y = rr.uniform(-.4, .5)
        for p in pts: p.y = y
        k.tube(pts, lambda t: .0055 * (1 - .5 * t), 'helai', 5); mi = k.slot('malai'); e = pts[-1]; d = (pts[-1] - pts[-2]).normalized(); PL = rr.uniform(.30, .46)
        for j in range(330):
            t = rr.random(); c = e + d * PL * (t - .15); c.x += lean * .35 * t * t; c.z -= .10 * t * t; a = rr.uniform(0, 6.28); ln = .075 * math.sin(math.pi * (t * .9 + .08)) + .012
            n = (Vector((math.cos(a), math.sin(a), .0)) * .75 + d * .9).normalized(); sd = n.cross(Vector((0, 1, 0))).normalized() * .0016
            f = k.bm.faces.new([k.bm.verts.new(c - sd), k.bm.verts.new(c + sd), k.bm.verts.new(c + n * ln)]); f.material_index = mi
    k.done(); dunia.kamera((0, -8.6, 1.02), (0, 0, 1.02), 52); lampu('SUN', (4, 7, 4), (0, 0, 0), (1, .80, .52), 7); lampu('AREA', (-4, -3, 3), (0, 0, .8), (.5, .75, 1), 150, 2); render('ilalang', 1600, 900, True)

def langit_bulan(pos, r):
    """langit malam yang terlihat kamera + cakram bulan"""
    s = bpy.context.scene; m = bpy.data.materials.new('bln'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); g = nt.nodes.new('ShaderNodeTexCoord')
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.1; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .62; nt.links.new(g.outputs['Object'], n.inputs[0]); c = dunia._ramp(nt, n.outputs['Fac'], [(.36, (.42, .19, .07)), (.52, (1, .62, .30)), (.75, (1, .80, .50))])
    nt.links.new(c, e.inputs[0]); e.inputs[1].default_value = .75; nt.links.new(e.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1, location=pos); b = bpy.context.object; b.scale = (r, r, r); b.data.materials.append(m)
    for p in b.data.polygons: p.use_smooth = True
    b.visible_diffuse = False; b.visible_shadow = False; return b

def sorot_terang(loc, tgt, e):
    """versi terang: lentera penonton mendekat"""
    return lampu('AREA', loc, tgt, (1, .60, .28), e, .7)

def galeri(nama):
    s, M, O = dunia.bangun(); w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.035, .095, .14, 1); w.inputs[1].default_value = .42
    e = next(n for n in M['cahaya'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); e.inputs['Emission Color'].default_value = (1, .36, .07, 1); e.inputs['Emission Strength'].default_value = 1.7
    for o in list(s.objects):
        if o.type == 'LIGHT' and o.data.type == 'SPOT': o.data.energy *= .75
    if nama == 'kamboja':
        daun_dekat(M)
        for k in ('penjor_ki', 'penjor_ka'): bpy.data.objects.remove(O[k])
        langit_bulan((13.5, 60, 26), 6.2); halus(dunia.pohon('dekat', M, (-1.55, -9.6, 2.0), 2.1, 33, (1, .86, .76), 4, 2.9, Vector((.80, .05, .60)).normalized(), True)); c = dunia.kamera((0, -13.6, 2.75), (-.22, -9.6, 3.22), 55)
        c.data.dof.use_dof = True; c.data.dof.focus_distance = 4.0; c.data.dof.aperture_fstop = 1.1; lampu('AREA', (-2.5, -12.5, 4.5), (-.6, -9.6, 3), (.6, .8, 1), 26, 1); L = sorot_terang((.9, -12.2, 2.6), (-.4, -9.6, 3), 75); R = (1500, 980)
    elif nama == 'lentera':
        c = dunia.kamera((.35, -5.3, 1.75), (2.25, -1.45, 1.92), 46); c.data.dof.use_dof = True; c.data.dof.focus_distance = 4.35; c.data.dof.aperture_fstop = 2.0; L = sorot_terang((.6, -3.6, 2.7), (2.5, -1.4, 1.5), 60); R = (900, 640)
    else:
        for k in ('ki', 'ka', 'undakan', 'penjor_ki', 'penjor_ka', 'pohon_ki', 'pohon_ka'): bpy.data.objects.remove(O[k])
        langit_bulan((13, 70, 25), 6.0); m, nt, b = dunia._mat('air'); b.inputs['Base Color'].default_value = (.004, .012, .016, 1); b.inputs['Roughness'].default_value = .03; b.inputs['Specular IOR Level'].default_value = 1; mp = nt.nodes.new('ShaderNodeNewGeometry')
        dunia._bump(nt, b, dunia._noise(nt, .9, 4), .10, .09); bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 12, dunia.ZT + .06)); a = bpy.context.object; a.scale = (34, 16.5, 1); a.data.materials.append(m)
        k = dunia.Kelompok('apung', M); k.slot('bunga'); lay = k.bm.verts.layers.float_color.new('warna')
        for _ in range(26):
            y = 5.0 + 7 * rr.random() ** 1.6; x = rr.uniform(-1, 1) * (1.0 + (y - 4) * .55); dunia.bunga(k.bm, Matrix.Translation((x, y, dunia.ZT + .085)) @ Matrix.Rotation(rr.uniform(0, 6), 4, 'Z') @ Matrix.Rotation(rr.uniform(-.15, .15), 4, 'X'), rr.uniform(.10, .16), lay, 0, (1, .45, .32) if rr.random() < .5 else (1, .9, .8))
        halus(k.done()); c = dunia.kamera((-.4, 3.2, 3.5), (.6, 25, 6.4), 27); L = sorot_terang((0, 3.4, 5.2), (0, 7.2, 2.4), 90); R = (900, 640)
    L.hide_render = True; render(nama + '-redup', *R, True); L.hide_render = False; w.inputs[1].default_value = .9; s.view_settings.exposure = .55; render(nama + '-terang', *R, True)

for q in MANA: {'dahan': dahan, 'ilalang': ilalang}.get(q, lambda q=q: galeri(q))()
print('SELESAI')
