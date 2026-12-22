import sys, os, importlib, glob, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sets; from sets import *
F = {}
for m in ('c1', 'c2', 'c3', 'c4', 'c5'):
    if os.path.exists(os.path.join(HERE, m + '.py')): F.update({k: v for k, v in vars(importlib.import_module(m)).items() if k.startswith('L') and k[1:4].isdigit()})
if __name__ == '__main__':
    a = sys.argv[1:]; nm, D, w, h, spp, fr, out = a[0], float(a[1]), int(a[2]), int(a[3]), int(a[4]), a[5], a[6]
    s = reset(w, h, spp); s.render.fps = FPS; F[nm](D); s.frame_start, s.frame_end = 1, max(2, int(round(D*FPS))); s.render.use_motion_blur = True; s.render.motion_blur_shutter = .4; s.cycles.max_bounces = 3
    for f in (range(*map(int, fr.split(':'))) if ':' in fr else [int(1 + float(x)*D*FPS) for x in fr.split(',')]):
        t = time.time(); s.frame_set(f); s.render.filepath = f'{out}/{nm}_{f:04d}.jpg'; bpy.ops.render.render(write_still=True); print('RT', nm, f, round(time.time() - t, 1), flush=True)
