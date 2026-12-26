"""WENGI - dunia 3D (Harian 47). Semua geometri prosedural, 1 unit = 1 m, kamera melihat ke +Y."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise
R = random.Random(47)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    s.view_settings.view_transform = 'Standard'
    return s

# ---------- material ----------
def _mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    return m, nt, b

def _box_uv(nt):
    """koordinat bata yang benar di sisi mana pun (x|y, z)"""
    g = nt.nodes.new('ShaderNodeNewGeometry'); sn = nt.nodes.new('ShaderNodeSeparateXYZ'); sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(g.outputs['True Normal'], sn.inputs[0]); nt.links.new(g.outputs['Position'], sp.inputs[0])
    a = nt.nodes.new('ShaderNodeMath'); a.operation = 'ABSOLUTE'; nt.links.new(sn.outputs['X'], a.inputs[0])
    c = nt.nodes.new('ShaderNodeMath'); c.operation = 'GREATER_THAN'; c.inputs[1].default_value = .6; nt.links.new(a.outputs[0], c.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'FLOAT'
    nt.links.new(c.outputs[0], mx.inputs[0]); nt.links.new(sp.outputs['X'], mx.inputs[2]); nt.links.new(sp.outputs['Y'], mx.inputs[3])
    cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(mx.outputs[0], cb.inputs[0]); nt.links.new(sp.outputs['Z'], cb.inputs[1])
    return cb.outputs[0], g

def _noise(nt, scale, detail=6, vec=None, rough=.6):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
    if vec is None:
        g = nt.nodes.new('ShaderNodeNewGeometry'); vec = g.outputs['Position']
    nt.links.new(vec, n.inputs['Vector']); return n.outputs['Fac']

def _ramp(nt, fac, stops):
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for el, (p, c) in zip(e, stops): el.position = p; el.color = (*c, 1)
    nt.links.new(fac, r.inputs[0]); return r.outputs[0]

def _mul(nt, a, b, f=1.0, mode='MULTIPLY'):
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = mode; m.inputs[0].default_value = f
    nt.links.new(a, m.inputs[6]); nt.links.new(b, m.inputs[7]); return m.outputs[2]

def _bump(nt, b, h, strength, dist, prev=None):
    n = nt.nodes.new('ShaderNodeBump'); n.inputs['Strength'].default_value = strength; n.inputs['Distance'].default_value = dist
    nt.links.new(h, n.inputs['Height'])
    if prev: nt.links.new(prev, n.inputs['Normal'])
    nt.links.new(n.outputs[0], b.inputs['Normal']); return n.outputs[0]

def materials():
    M = {}
    m, nt, b = _mat('bata'); vec, _ = _box_uv(nt)
    t = nt.nodes.new('ShaderNodeTexBrick'); nt.links.new(vec, t.inputs['Vector'])
    t.inputs['Scale'].default_value = 1; t.inputs['Brick Width'].default_value = .34; t.inputs['Row Height'].default_value = .105; t.inputs['Mortar Size'].default_value = .009; t.inputs['Mortar Smooth'].default_value = .3
    t.inputs['Color1'].default_value = (.46, .135, .06, 1); t.inputs['Color2'].default_value = (.27, .07, .035, 1); t.inputs['Mortar'].default_value = (.06, .035, .028, 1); t.inputs['Bias'].default_value = -.1
    col = _mul(nt, t.outputs['Color'], _ramp(nt, _noise(nt, .9), [(.3, (.35, .35, .38)), (.7, (1.1, 1.05, 1))]))
    col = _mul(nt, col, _ramp(nt, _noise(nt, 14), [(.25, (.65, .65, .65)), (.75, (1.15, 1.15, 1.15))]))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .88
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; nt.links.new(t.outputs['Fac'], inv.inputs[1])
    p = _bump(nt, b, inv.outputs[0], .9, .02); _bump(nt, b, _noise(nt, 30), .35, .01, p); M['bata'] = m

    m, nt, b = _mat('paras')
    col = _ramp(nt, _noise(nt, 2.2, 9), [(.25, (.13, .14, .13)), (.5, (.33, .32, .29)), (.8, (.52, .49, .43))])
    col = _mul(nt, col, _ramp(nt, _noise(nt, .7), [(.35, (.45, .55, .45)), (.62, (1, 1, 1))]))
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .92
    p = _bump(nt, b, _noise(nt, 9, 10, rough=.7), .7, .03); _bump(nt, b, _noise(nt, 60), .3, .006, p); M['paras'] = m

    m, nt, b = _mat('ijuk')
    g = nt.nodes.new('ShaderNodeNewGeometry'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (26, 26, 2.2); nt.links.new(g.outputs['Position'], mp.inputs[0])
    s = _noise(nt, 1, 8, mp.outputs[0], .7)
    nt.links.new(_ramp(nt, s, [(.3, (.012, .012, .014)), (.7, (.085, .07, .058))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .8
    _bump(nt, b, s, 1, .05); M['ijuk'] = m

    m, nt, b = _mat('kayu'); nt.links.new(_ramp(nt, _noise(nt, 6), [(.3, (.10, .035, .015)), (.7, (.24, .09, .035))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; M['kayu'] = m
    m, nt, b = _mat('emas'); b.inputs['Base Color'].default_value = (.75, .42, .10, 1); b.inputs['Metallic'].default_value = .6; b.inputs['Roughness'].default_value = .38; M['emas'] = m
    m, nt, b = _mat('cahaya'); b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (1, .50, .16, 1); b.inputs['Emission Strength'].default_value = 3.2; M['cahaya'] = m
    m, nt, b = _mat('kulit'); nt.links.new(_ramp(nt, _noise(nt, 5), [(.3, (.10, .085, .07)), (.7, (.30, .26, .21))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; M['kulit'] = m
    m, nt, b = _mat('daun'); b.inputs['Base Color'].default_value = (.045, .14, .06, 1); b.inputs['Roughness'].default_value = .5; M['daun'] = m
    m, nt, b = _mat('bunga'); 
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'warna'; nt.links.new(at.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; b.inputs['Subsurface Weight'].default_value = .25; b.inputs['Subsurface Radius'].default_value = (.02, .01, .006); M['bunga'] = m
    m, nt, b = _mat('janur'); b.inputs['Base Color'].default_value = (.72, .58, .22, 1); b.inputs['Roughness'].default_value = .6; M['janur'] = m
    m, nt, b = _mat('tanah'); nt.links.new(_ramp(nt, _noise(nt, 1.5, 9), [(.3, (.015, .022, .012)), (.7, (.05, .07, .03))]), b.inputs['Base Color']); _bump(nt, b, _noise(nt, 8), .8, .06); b.inputs['Roughness'].default_value = 1; M['tanah'] = m
    return M

# ---------- geometri ----------
class Kelompok:
    """kumpulkan banyak bentuk jadi satu mesh"""
    def __init__(s, name, M): s.name = name; s.M = M; s.bm = bmesh.new(); s.slots = []
    def slot(s, m):
        if m not in s.slots: s.slots.append(m)
        return s.slots.index(m)
    def box(s, cx, cy, z, w, d, h, m, bev=.0, rot=0):
        n0 = len(s.bm.faces); g = bmesh.ops.create_cube(s.bm, size=1)['verts']
        mx = Matrix.Translation((cx, cy, z + h / 2)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Diagonal((w, d, h, 1))
        bmesh.ops.transform(s.bm, matrix=mx, verts=g); i = s.slot(m)
        for v in g:
            for f in v.link_faces: f.material_index = i
        if bev:
            r = bmesh.ops.bevel(s.bm, geom=list({e for v in g for e in v.link_edges}), offset=min(bev, w * .3, d * .3, h * .3), segments=1, affect='EDGES', material=i)
            for v in r['verts']:
                for f in v.link_faces: f.material_index = i
    def prism(s, pts, depth, mx, m):
        """poligon di bidang XZ, tebal ke Y"""
        i = s.slot(m)
        a = [s.bm.verts.new(mx @ Vector((x, -depth / 2, z))) for x, z in pts]; b = [s.bm.verts.new(mx @ Vector((x, depth / 2, z))) for x, z in pts]
        n = len(pts); f = [s.bm.faces.new(a), s.bm.faces.new(b[::-1])] + [s.bm.faces.new((a[k], b[k], b[(k + 1) % n], a[(k + 1) % n])) for k in range(n)]
        for q in f: q.material_index = i
    def ring(s, rings, m, cap=True, smooth=False):
        i = s.slot(m); vs = [[s.bm.verts.new(p) for p in r] for r in rings]; n = len(vs[0])
        for a, b in zip(vs, vs[1:]):
            for k in range(n):
                f = s.bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k])); f.material_index = i; f.smooth = smooth
        if cap:
            for r in (vs[0][::-1], vs[-1]):
                f = s.bm.faces.new(r); f.material_index = i
    def tube(s, pts, rad, m, seg=8):
        rings = []; up = Vector((0, 0, 1))
        for k, p in enumerate(pts):
            t = (Vector(pts[min(k + 1, len(pts) - 1)]) - Vector(pts[max(k - 1, 0)])).normalized()
            a = t.cross(up if abs(t.z) < .95 else Vector((1, 0, 0))).normalized(); b = t.cross(a); r = rad(k / (len(pts) - 1)) if callable(rad) else rad
            rings.append([Vector(p) + (a * math.cos(q) + b * math.sin(q)) * r for q in [2 * math.pi * j / seg for j in range(seg)]])
        s.ring(rings, m, smooth=True)
    def done(s, loc=(0, 0, 0)):
        bmesh.ops.recalc_face_normals(s.bm, faces=s.bm.faces)
        me = bpy.data.meshes.new(s.name); s.bm.to_mesh(me); s.bm.free()
        for m in s.slots: me.materials.append(s.M[m])
        ob = bpy.data.objects.new(s.name, me); ob.location = loc; bpy.context.scene.collection.objects.link(ob); return ob

def nyala(h, lean=.25, isi=1.0):
    """profil ukiran sudut (simbar): sulur api bertakik dengan ujung melingkar"""
    L, Rr = [], []; n = 18
    for k in range(n):
        t = k / n; w = (.40 * (1 - t) ** .75 * (1 + .16 * abs(math.sin(t * math.pi * 3.5))) - .03) * h * isi; c = lean * h * t ** 2
        L.append((c - w * .95, t * h * isi)); Rr.append((c + w, t * h * isi))
    tip = [(lean * h * 1.02 - .01 * h, h * isi * .985), (lean * h * 1.35, h * isi * 1.06), (lean * h * 1.18 + .02 * h, h * isi * .95)]
    return L + tip + Rr[::-1]

def simbar(k, h, lean, tebal, mx, m='paras'):
    k.prism(nyala(h, lean), tebal, mx, m)
    for f in (-1, 1):
        for q, tb in ((.72, .5), (.42, .55)):
            k.prism(nyala(h, lean, q), .05, mx @ Matrix.Translation((0, f * (tebal * .5 + .02 + (.04 if q < .5 else 0)), h * .05)), 'bata' if q > .5 else m)

X0 = 2.05; ZT = 2.4; YG = 6.8
def gerbang(s, M):
    k = Kelompok('gerbang_' + ('ka' if s > 0 else 'ki'), M); z = ZT
    T = [(5.3, 3.7, 2.7), (4.35, 3.1, 1.45), (3.55, 2.65, 1.25), (2.8, 2.25, 1.08), (2.1, 1.85, .95), (1.5, 1.5, .82), (.95, 1.15, .72)]
    def b(w, d, h, m, ins=0, bev=.02):
        """balok yang rata di sisi dalam gerbang"""
        nonlocal z; k.box(s * (X0 + w / 2), YG, z, w, d, h, m, bev); z += h
    b(5.9, 4.3, .35, 'paras'); b(5.65, 4.05, .22, 'bata'); b(5.8, 4.2, .16, 'paras')
    for i, (w, d, h) in enumerate(T):
        z0 = z; b(w - .16, d - .16, h, 'bata', bev=0)
        # pilaster dan panel relief di depan-belakang
        for f in (-1, 1):
            y = YG + f * (d - .16) / 2; pw = max(.16, w * .11)
            for px in (pw / 2, w - .16 - pw / 2): k.box(s * (X0 + px), y, z0, pw, .16, h, 'bata' if i % 2 else 'paras', .012)
            if w > 1.6:
                cw = w * .46; ch = h * .68; cx = s * (X0 + (w - .16) / 2); cz = z0 + h * .14
                k.box(cx, y, cz, cw, .10, ch, 'paras', .015); k.box(cx, y + f * .05, cz + ch * .1, cw * .82, .08, ch * .8, 'bata', .01)
                q = min(cw, ch) * .62; simbar(k, q, 0, .12, Matrix.Translation((cx, y + f * .10, cz + ch * .17)))
                for sg in (-1, 1): simbar(k, q * .62, .5, .10, Matrix.Translation((cx + sg * q * .42, y + f * .09, cz + ch * .17)) @ Matrix.Diagonal((sg, 1, 1, 1)))
        # pelipit (kornis) bertingkat
        for e, hh, mm in ((.02, .07, 'paras'), (.16, .08, 'bata'), (.30, .09, 'paras'), (.44, .10, 'bata'), (.56, .11, 'paras'), (.30, .07, 'bata')): b(w - .16 + e / 2, d - .16 + e, hh, mm, bev=.012)
        # simbar di sudut luar dan tengah
        H = .95 - i * .085; xo = X0 + w - .05
        for f in (-1, 1):
            yy = YG + f * d / 2 * .92
            simbar(k, H, .38, .16, Matrix.Translation((s * (xo - .16), yy, z - .05)) @ Matrix.Diagonal((s, 1, 1, 1)))
            simbar(k, H * .62, 0, .14, Matrix.Translation((s * (X0 + w * .5), yy, z - .05)))
        simbar(k, H, .38, .16, Matrix.Translation((s * (xo + .02), YG, z - .05)) @ Matrix.Rotation(0, 4, 'Z') @ Matrix.Diagonal((s, 1, 1, 1)))
    # mahkota
    for w, h in ((.62, .16), (.44, .3), (.54, .1), (.32, .34), (.4, .08)): b(w, w, h, 'paras')
    k.ring([[Vector((s * (X0 + .2) + r * math.cos(a), YG + r * math.sin(a), z + zz)) for a in [j * math.pi / 5 for j in range(10)]] for r, zz in ((.17, 0), (.2, .12), (.12, .3), (.035, .72))], 'emas')
    return k.done()

def undakan(M):
    k = Kelompok('undakan', M); n = 14
    for i in range(n): k.box(0, -1.2 + i * .42 + 3, 0, 4.4, 6 - i * 0.0, (i + 1) * ZT / n, 'paras', .015) if False else k.box(0, -1.0 + i * .42 + (4.9 - i * .42) / 2, i * ZT / n, 4.3, 4.9 - i * .42 + .3, ZT / n, 'paras', .018)
    for s in (-1, 1):
        x = s * 2.55
        for j in range(5):
            y = -1.0 + j * 1.18; h = .55 + j * .5; k.box(x, y + .55, 0, .62, 1.2, h, 'bata'); k.box(x, y + .55, h, .8, 1.3, .12, 'paras', .02)
        k.box(x, -1.45, 0, 1.0, 1.0, .3, 'paras', .03); k.box(x, -1.45, .3, .78, .78, .95, 'bata'); k.box(x, -1.45, 1.25, 1.0, 1.0, .14, 'paras', .03)
    k.box(0, 16, ZT - .02, 4.2, 21, .05, 'paras', .01)
    for i in range(18): k.box(0, 6 + i * 1.15, ZT + .02, 3.9, 1.05, .03, 'paras', .015)
    k.box(0, 4.75, 0, 60, .5, ZT - .02, 'paras')
    return k.done()

def tanah(M):
    k = Kelompok('tanah', M); k.box(0, 18.5, ZT - .3, 60, 27.2, .3, 'tanah'); k.box(0, -8, -.3, 60, 26, .3, 'tanah'); return k.done()

def tembok(M):
    k = Kelompok('tembok', M)
    for s in (-1, 1):
        for i in range(5):
            x = s * (8.6 + i * 3.6); k.box(x + s * 1.3, YG, ZT, 3.6, .7, .3, 'paras', .02); k.box(x + s * 1.3, YG, ZT + .3, 3.6, .5, 1.45, 'bata'); k.box(x + s * 1.3, YG - .27, ZT + .55, 2.1, .08, .9, 'paras', .02); k.box(x + s * 1.3, YG - .31, ZT + .65, 1.85, .08, .7, 'bata')
            for e, h, m, dz in ((.62, .1, 'paras', 1.75), (.82, .1, 'bata', 1.85), (1.0, .12, 'paras', 1.95), (.7, .12, 'bata', 2.07), (.4, .14, 'paras', 2.19)): k.box(x + s * 1.3, YG, ZT + dz, 3.6, e, h, m, .01)
            px = x + s * 3.1; k.box(px, YG, ZT, .95, .95, 2.35, 'bata'); k.box(px, YG, ZT + 2.35, 1.2, 1.2, .14, 'paras', .02); k.box(px, YG, ZT + 2.49, .8, .8, .3, 'bata'); k.box(px, YG, ZT + 2.79, 1.0, 1.0, .1, 'paras', .02)
            simbar(k, .8, 0, .5, Matrix.Translation((px, YG, ZT + 2.86)))
    return k.done()

def meru(M):
    k = Kelompok('meru', M); Y = 25; z = ZT
    for w, h, m in ((8.4, .4, 'paras'), (7.8, .5, 'bata'), (8.0, .16, 'paras'), (6.6, .5, 'bata'), (6.9, .18, 'paras')): k.box(0, Y, z, w, w, h, m, .02); z += h
    for i in range(6): k.box(0, Y - 4.5 + i * .3, ZT, 2.2, 1.0, .29 * (i + 1), 'paras', .015)
    zb = z; k.box(0, Y, z, 3.7, 3.7, 2.5, 'kayu')
    for sx in (-1, 1):
        for sy in (-1, 1): k.box(sx * 2.45, Y + sy * 2.45, z, .22, .22, 2.6, 'kayu', .02); k.box(sx * 2.45, Y + sy * 2.45, z, .42, .42, .3, 'paras', .02); k.box(sx * 2.45, Y + sy * 2.45, z + 2.25, .5, .5, .16, 'emas', .02)
    # pintu dan kisi bercahaya
    k.box(0, Y - 1.87, z + .1, 1.5, .1, 2.2, 'emas', .02); k.box(0, Y - 1.93, z + .15, 1.2, .06, 2.02, 'cahaya')
    k.box(0, Y - 1.97, z + .15, .07, .05, 2.02, 'kayu')
    for j in range(1, 6): k.box(0, Y - 1.965, z + .15 + j * .337, 1.2, .03, .035, 'kayu')
    for j in (-1, 1): k.box(j * .3, Y - 1.965, z + .15, .035, .03, 2.02, 'kayu')
    for sx in (-1, 1):
        k.box(sx * 1.28, Y - 1.87, z + .8, .72, .08, 1.2, 'emas', .01); k.box(sx * 1.28, Y - 1.92, z + .87, .58, .05, 1.06, 'cahaya')
        for j in range(4): k.box(sx * 1.28 + (j - 1.5) * .15, Y - 1.96, z + .87, .035, .04, 1.06, 'kayu')
    z += 2.45; n = 7
    for i in range(n):
        w = 7.6 - i * .82; h = 1.32 - i * .055; nk = .62 - i * .03; seg = 12
        def ring(hw, zz, sag=0, rr=.0):
            r = []
            for sd in range(4):
                for j in range(seg):
                    u = -1 + 2 * j / seg; x, y = [(u, -1), (1, u), (-u, 1), (-1, -u)][sd]
                    c = (abs(x) * abs(y)) ** 3; r.append(Vector((x * hw, Y + y * hw, zz + sag * c + noise.noise((x * 5 * hw, y * 5 * hw, zz * 3)) * .035)))
            return r
        hw = w / 2; top = (w - .82) / 2 * .52
        rs = [ring(hw * .72, z + .1), ring(hw * .97, z - .08, .16), ring(hw, z + .02, .18), ring(hw * .985, z + .20, .18)]
        for q in range(1, 9):
            t = q / 8; rs.append(ring(hw * .985 + (top - hw * .985) * (t ** .82), z + .20 + (h - .2) * t ** 1.18, .18 * (1 - t)))
        k.ring(rs, 'ijuk', smooth=True); k.box(0, Y, z - .12, w * .8, w * .8, .16, 'kayu', .01)
        z += h
        if i < n - 1:
            nw = top * 2 * 1.02; k.box(0, Y, z - .1, nw, nw, nk + .1, 'kayu'); k.box(0, Y, z + .02, nw * 1.12, nw * 1.12, .09, 'emas', .01); k.box(0, Y - nw / 2 - .02, z + .16, nw * .55, .05, nk * .55, 'cahaya')
            z += nk - .1
    k.ring([[Vector((r * math.cos(a), Y + r * math.sin(a), z + zz)) for a in [j * math.pi / 6 for j in range(12)]] for r, zz in ((.35, -.1), (.42, .1), (.2, .3), (.26, .5), (.12, .75), (.03, 1.5))], 'emas', smooth=True)
    return k.done()

LAMPU = []
def lentera(M):
    k = Kelompok('lentera', M)
    def satu(x, y, z, s=1.0):
        for w, h, m in ((.5, .12, 'paras'), (.22, .5, 'paras'), (.5, .09, 'paras')): k.box(x, y, z, w * s, w * s, h * s, m, .012); z += h * s
        k.box(x, y, z + .02 * s, .3 * s, .3 * s, .32 * s, 'cahaya')
        for sx in (-1, 1):
            for sy in (-1, 1): k.box(x + sx * .18 * s, y + sy * .18 * s, z, .06 * s, .06 * s, .36 * s, 'paras')
        LAMPU.append((x, y, z + .18 * s)); z += .36 * s
        k.ring([[Vector((x + sx * r * s, y + sy * r * s, z + zz * s)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for r, zz in ((.2, 0), (.42, .02), (.40, .1), (.2, .26), (.07, .36), (.07, .5))], 'paras')
    for s in (-1, 1):
        satu(s * 2.55, -1.45, 1.39)
        for y in (10.5, 15, 19.5): satu(s * 2.7, y, ZT, 1.15)
        satu(s * 9.6, 1.2, 0, 1.35); satu(s * 13.4, 3.0, 0, 1.2)
    return k.done()

def bunga(bm, mx, r, lay, slot, tint=(1, .93, .82)):
    """kamboja: lima kelopak saling tumpuk, pangkal kuning"""
    for i in range(5):
        a = i * 2 * math.pi / 5; ro = Matrix.Rotation(a, 4, 'Z'); g = []
        for u in range(6):
            t = u / 5; w = r * .43 * math.sin(math.pi * min(1, t * .88 + .10)) ** .75; L = r * t; row = []
            for v in range(5):
                q = v / 4 * 2 - 1; zz = r * (.18 * math.sin(t * 1.9) + .10 * q * (1 - t * .4) + .07 * q * q - .20 * t ** 3)
                p = mx @ ro @ Vector((q * w + r * .10 * t * t, L, zz)); vv = bm.verts.new(p); c = min(1, max(0, (t - .16) / .42)); y = (1.0, .50, .045)
                vv[lay] = (*[y[j] * (1 - c) + tint[j] * c for j in range(3)], 1); row.append(vv)
            g.append(row)
        for A, B in zip(g, g[1:]):
            for v in range(4):
                f = bm.faces.new((A[v], A[v + 1], B[v + 1], B[v])); f.material_index = slot; f.smooth = True

def daun(bm, mx, L, lay, slot):
    g = []; hue = 1 + 2.2 * abs(math.sin(L * 9973))
    for u in range(7):
        t = u / 6; w = L * .17 * math.sin(math.pi * (t * .93 + .04)) ** .8
        g.append([bm.verts.new(mx @ Vector((q * w, L * t, L * (.05 * abs(q) + .18 * t - .34 * t * t)))) for q in (-1, 0, 1)])
        for i, v in enumerate(g[-1]): v[lay] = (.05 * hue, .15, .06, 1) if i != 1 else (.20, .30, .10, 1)
    for A, B in zip(g, g[1:]):
        for v in range(2):
            f = bm.faces.new((A[v], A[v + 1], B[v + 1], B[v])); f.material_index = slot; f.smooth = True

def pohon(name, M, loc, H=6.0, seed=1, tint=(1, .93, .82), depth=6, scale_fl=1.0, start=None, rapat=False):
    rr = random.Random(seed); k = Kelompok(name, M); k.slot('kulit'); lay = k.bm.verts.layers.float_color.new('warna'); bi = k.slot('bunga'); di = k.slot('daun'); tips = []
    def cab(p, d, L, r, n):
        pts = [Vector(p)]; dd = d.copy()
        for i in range(5):
            dd = (dd + Vector((rr.uniform(-.12, .12), rr.uniform(-.12, .12), .07))).normalized(); pts.append(pts[-1] + dd * L / 5)
        k.tube(pts, lambda t: r * (1 - .28 * t), 'kulit', 7 if r < .06 else 11)
        if rapat:
            nf = len(k.bm.faces); bmesh.ops.create_icosphere(k.bm, subdivisions=2, radius=r * .80, matrix=Matrix.Translation(pts[-1])); k.bm.faces.ensure_lookup_table()
            for f in k.bm.faces[nf:]: f.material_index = 0; f.smooth = True
        if n == 0: tips.append((pts[-1], dd, r)); return
        m = 3 if rr.random() < .42 else 2; a0 = rr.uniform(0, 6.28); ax = dd.orthogonal().normalized()
        for i in range(m):
            nd = (Matrix.Rotation(a0 + i * 6.283 / m + rr.uniform(-.3, .3), 3, dd) @ ax); cab(pts[-1], (dd * .78 + nd * rr.uniform(.5, .78)).normalized(), L * rr.uniform(.68, .86), r * .70, n - 1)
    cab((0, 0, -.2), start or Vector((rr.uniform(-.15, .15), 0, 1)).normalized(), H * .30, H * .036, depth - 1)
    for p, d, r in tips:
        q = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); base = Matrix.Translation(p) @ q
        for i in range(rr.randint(4, 7)):
            daun(k.bm, base @ Matrix.Rotation(rr.uniform(0, 6.28), 4, 'Z') @ Matrix.Rotation(rr.uniform(.1, .9), 4, 'X'), H * rr.uniform(.055, .085) * scale_fl, lay, di)
        if rr.random() < .8:
            for i in range(rr.randint(2, 5)):
                o = Matrix.Translation((rr.uniform(-1, 1) * H * .02 * scale_fl, rr.uniform(-1, 1) * H * .02 * scale_fl, H * rr.uniform(.008, .03) * scale_fl)); bunga(k.bm, base @ o @ Matrix.Rotation(rr.uniform(-.7, .7), 4, 'X') @ Matrix.Rotation(rr.uniform(-.7, .7), 4, 'Y') @ Matrix.Rotation(rr.uniform(0, 6), 4, 'Z'), H * rr.uniform(.015, .021) * scale_fl, lay, bi, tint)
    ob = k.done(loc); return ob

def penjor(M, s):
    k = Kelompok('penjor_' + ('ka' if s > 0 else 'ki'), M); P = []
    for i in range(40):
        t = i / 39; P.append(Vector((s * (8.4 - 3.9 * max(0, t - .45) ** 1.7 * 2.6), 0.6 - .5 * t, 11.0 * math.sin(min(1.0, t * 1.0) * 1.72) / math.sin(1.57) * (1 if t < .92 else 1))))
    k.tube(P, lambda t: .085 * (1 - .8 * t), 'kayu', 8)
    for i in range(6, 40):
        p = P[i]
        for sg in (-1, 1):
            L = .55 * (1 - i / 60); k.prism([(0, 0), (.06, -.02), (.16 * sg + .05, -L), (.05, -L * .8)] if sg > 0 else [(0, 0), (-.05, -L * .8), (-.21, -L), (-.06, -.02)], .012, Matrix.Translation(p) @ Matrix.Rotation(R.uniform(-.7, .7), 4, 'Z'), 'janur')
    e = P[-1]; z = e.z; k.tube([e, e - Vector((0, 0, .5))], .012, 'kayu', 5)
    for i in range(9):
        w = [.05, .14, .24, .30, .24, .14, .1, .22, .05][i]; zz = z - .5 - i * .17
        k.prism([(-w, 0), (0, .12), (w, 0), (0, -.16)], .02, Matrix.Translation((e.x, e.y, zz)), 'janur'); k.prism([(-w, 0), (0, .12), (w, 0), (0, -.16)], .02, Matrix.Translation((e.x, e.y, zz)) @ Matrix.Rotation(1.57, 4, 'Z'), 'janur')
    return k.done()

def cahaya():
    s = bpy.context.scene; w = bpy.data.worlds.new('malam'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.055, .13, .20, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .30
    def L(kind, name, loc, col, e, tgt=None, size=1, spot=None):
        d = bpy.data.lights.new(name, kind); d.color = col; d.energy = e
        if kind == 'AREA': d.size = size
        elif kind == 'SUN': d.angle = .03
        else: d.shadow_soft_size = size
        if spot: d.spot_size = spot; d.spot_blend = .8
        o = bpy.data.objects.new(name, d); o.location = loc; s.collection.objects.link(o)
        if tgt is not None: o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return o
    L('SUN', 'bulan', (22, 34, 26), (1, .80, .55), 2.4, (0, 6, 3))
    L('SUN', 'langit_depan', (-14, -26, 22), (.40, .66, 1), .55, (0, 6, 5))
    H = (1, .43, .13)
    for x, y, z in LAMPU: L('POINT', 'lamp', (x, y, z + .0), H, 60, size=.12)
    for sd in (-1, 1):
        for x in (3.0, 5.4): L('SPOT', 'sorot', (sd * x, YG - 3.6, ZT + .15), H, 1500, (sd * (x - .4), YG - .6, ZT + 6), .15, 1.15)
        L('POINT', 'dalam', (sd * 1.2, YG + .2, ZT + .5), H, 90, size=.2)
        L('SPOT', 'meru', (sd * 4.6, 19.2, ZT + .3), H, 2600, (sd * .8, 25, ZT + 8), .2, 1.2)
    L('POINT', 'ruang', (0, 22.4, ZT + 3.0), H, 240, size=.4)

def bangun():
    s = reset(); M = materials(); O = dict(ki=gerbang(-1, M), ka=gerbang(1, M), undakan=undakan(M), tanah=tanah(M), tembok=tembok(M), meru=meru(M), lentera=lentera(M))
    O['pohon_ki'] = pohon('pohon_ki', M, (-10.2, 2.6, 0), 6.6, 11, (1, .90, .80)); O['pohon_ka'] = pohon('pohon_ka', M, (10.6, 3.0, 0), 7.2, 5, (1, .42, .30))
    O['penjor_ki'] = penjor(M, -1); O['penjor_ka'] = penjor(M, 1); cahaya(); return s, M, O

def kamera(loc, tgt, lens=36, name='kam'):
    c = bpy.data.cameras.new(name); o = bpy.data.objects.new(name, c); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); c.lens = lens; c.clip_end = 500; bpy.context.scene.camera = o; return o
