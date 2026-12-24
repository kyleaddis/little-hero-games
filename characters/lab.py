# Builds ../art-lab.html: the characters as they were before Blender (from git) beside the new ones.
import os, re, subprocess
here = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: open(os.path.join(here, f)).read()
g = subprocess.check_output(['git', 'show', '717a489:little-heroes-3d.html'], cwd=here, text=True)
old = g[g.index('// ===== Materials'):g.index('// ===== Scenery props')]
t = rd('lab.template.html')
for k, v in (('OLD', old), ('MODELS', rd('models.js')), ('RUNTIME', rd('runtime.js')), ('CAST', rd('cast.js'))): t = t.replace(f'/*{k}*/', v)
open(os.path.join(here, '..', 'art-lab.html'), 'w').write(t); print('lab', len(t) // 1024, 'KB')
