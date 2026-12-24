# Puts the generated models and their browser runtime into ../little-heroes-3d.html, between the <characters> markers.
import os, re
here = os.path.dirname(os.path.abspath(__file__)); rd = lambda f: open(os.path.join(here, f)).read()
p = os.path.join(here, '..', 'little-heroes-3d.html'); s = open(p).read()
a = s.index('\n', s.index('// <characters>')) + 1; b = s.index('// </characters>')
s = s[:a] + rd('models.js').strip() + '\n' + rd('runtime.js').strip() + '\n' + s[b:]
open(p, 'w').write(s); print('game', len(s) // 1024, 'KB')
