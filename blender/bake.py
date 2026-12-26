import sys, os, time; sys.path.insert(0, os.path.dirname(__file__))
import bpy, dunia
AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/') + '/'; OUT = AKAR + 'blender/bake/'; os.makedirs(OUT, exist_ok=True)
s, M, O = dunia.bangun(); SPP = int(sys.argv[sys.argv.index('--') + 1]); PCT = float(sys.argv[sys.argv.index('--') + 2])
s.cycles.samples = SPP; s.cycles.max_bounces = 5; s.cycles.use_denoising = True; s.cycles.sample_clamp_indirect = 2; s.render.bake.margin = 6
TEX = dict(ki=2048, ka=2048, undakan=2048, tembok=2048, meru=2048, lentera=1024, tanah=1024)
def pilih(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
import bmesh
from mathutils.bvhtree import BVHTree
def buang_tersembunyi(o, belakang):
    bm = bmesh.new(); bm.from_mesh(o.data); bvh = BVHTree.FromBMesh(bm)
    for cut in (1, 1, 1, 1):
        es = {e for f in bm.faces if len(f.verts) == 4 and abs(f.normal.z) > .95 for e in f.edges if e.calc_length() > .5}
        if not es: break
        bmesh.ops.subdivide_edges(bm, edges=list(es), cuts=cut, use_grid_fill=True)
    bm.normal_update(); mati = []
    for f in bm.faces:
        n = f.normal; c = f.calc_center_median()
        if belakang and n.y > .6 or n.z < -.95 and c.z < .05: mati.append(f); continue
        ok = False
        for q in [c] + [c + (v.co - c) * .86 for v in f.verts]:
            h = bvh.ray_cast(q + n * .003, n, 60)
            if h[0] is None or h[1].dot(n) < 0: ok = True; break
        if not ok: mati.append(f)
    a = len(bm.faces); bmesh.ops.delete(bm, geom=mati, context='FACES'); print('BAKE buang', o.name, a, '->', len(bm.faces)); bm.to_mesh(o.data); bm.free()
for k in TEX: buang_tersembunyi(O[k], k in ('ki', 'ka', 'tembok', 'undakan', 'meru'))
bpy.context.view_layer.update()
for k, o in O.items():
    t = time.time(); pilih(o)
    if k in TEX:
        o.data.uv_layers.new(name='UVMap'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.0015, area_weight=0); bpy.ops.object.mode_set(mode='OBJECT')
        n = int(TEX[k] * PCT); im = bpy.data.images.new('bake_' + k, n, n, float_buffer=False)
        for m in o.data.materials:
            nd = m.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = im; nd.name = 'BAKE'; m.node_tree.nodes.active = nd
        bpy.ops.object.bake(type='COMBINED', target='IMAGE_TEXTURES')
        im.filepath_raw = OUT + k + '.png'; im.file_format = 'PNG'; im.save()
        for m in o.data.materials: m.node_tree.nodes.remove(m.node_tree.nodes['BAKE'])
    else:
        ca = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); o.data.color_attributes.active_color = ca
        sp = s.cycles.samples; s.cycles.samples = max(48, sp); bpy.ops.object.bake(type='COMBINED', target='VERTEX_COLORS'); s.cycles.samples = sp
    print('BAKE', k, round(time.time() - t, 1), flush=True)
# ekspor: bahan sederhana, tekstur dipasang di three.js
for k, o in O.items():
    m = bpy.data.materials.new('x_' + k); m.use_nodes = True
    if k not in TEX:
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color'])
        w = o.data.attributes.get('warna'); 
        if w: o.data.attributes.remove(w)
    o.data.materials.clear(); o.data.materials.append(m); o.name = k
    for p in o.data.polygons: p.material_index = 0
bpy.ops.object.select_all(action='DESELECT')
for o in O.values(): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=AKAR + 'blender/dunia-mentah.glb', use_selection=True, export_format='GLB', export_normals=False, export_image_format='NONE', export_vertex_color='MATERIAL', export_animations=False)
import json; json.dump(dunia.LAMPU, open(AKAR + 'situs/aset/lampu.json', 'w')); print('SELESAI')
