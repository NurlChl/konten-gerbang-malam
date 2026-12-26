import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import bpy, dunia
AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/') + '/'; os.makedirs(AKAR + 'blender/cek', exist_ok=True)
s, M, O = dunia.bangun()
for k, o in O.items(): print('MESH', k, len(o.data.polygons), len(o.data.vertices))
bpy.ops.wm.save_as_mainfile(filepath=AKAR + 'blender/dunia.blend')
s.cycles.samples = 24; s.cycles.use_denoising = True; s.render.resolution_x = 1280; s.render.resolution_y = 720
for n, a in dict(hero=((0, -23, 3.2), (0, 7, 6.6), 33), dalam=((0, 8.5, 4.3), (0, 25, 9.5), 26)).items():
    dunia.kamera(*a, name=n); s.render.filepath = f'{AKAR}blender/cek/{n}.png'; bpy.ops.render.render(write_still=True)
