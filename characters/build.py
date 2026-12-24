# Rebuild: /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python characters/build.py
import sys, os, json, bpy
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); sys.dont_write_bytecode = True
from rigkit import pack, to_blend
from dino import dino
ALL = [dino]
try:
    from critters import CRITTERS; ALL += CRITTERS
except ImportError: pass
bpy.ops.wm.read_factory_settings(use_empty=True); out = {}
for i, fn in enumerate(ALL):
    spec, pieces = fn(); m, v, F, n, pid, W = pack(spec, pieces); out[spec['name']] = m; to_blend(spec, v, F, pid, W, i * 4.)
js = 'const MODELS = ' + json.dumps(out, separators=(',', ':')) + ';\n'
open(os.path.join(here, 'models.js'), 'w').write(js); print('WROTE', len(js) // 1024, 'KB')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(here, 'characters.blend'), compress=True)
