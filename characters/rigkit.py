"""Little Heroes character kit. Runs inside Blender (see build.py).

Bodies are described as soft blobs that melt together, so each character is one smooth
skin. Every blob belongs to a bone, which also gives the skin weights.
Coordinates are the game's: +Y up, +Z toward the player, +X the character's left.
"""
import base64, json, math
import numpy as np
import bpy, bmesh
import openvdb as vdb
from mathutils import Matrix, Vector

A = lambda *v: np.array(v, dtype=float)

# ---------- blobs (signed distance) ----------
def rotm(deg):
    x, y, z = [math.radians(d) for d in deg]
    return np.array(Matrix.Rotation(x, 3, 'X') @ Matrix.Rotation(y, 3, 'Y') @ Matrix.Rotation(z, 3, 'Z'))

def ell(bone, c, r, k=.18, rot=None):
    c, r = A(*c), A(*r) if hasattr(r, '__len__') else A(r, r, r)
    R = rotm(rot) if rot else None
    def f(p):
        q = p - c
        if R is not None: q = q @ R
        k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1)
        return np.where(k1 < 1e-9, -r.min(), k0 * (k0 - 1) / np.maximum(k1, 1e-9))
    return dict(bone=bone, f=f, k=k)

def cone(bone, a, b, ra, rb, k=.15):
    a, b = A(*a), A(*b); ab = b - a; L = ab @ ab
    def f(p):
        t = np.clip((p - a) @ ab / L, 0, 1)
        return np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (ra + (rb - ra) * t)
    return dict(bone=bone, f=f, k=k)

def mirror(b):
    f0 = b['f']; m = A(-1, 1, 1)
    return dict(bone=b['bone'].replace('L', 'R'), f=lambda p: f0(p * m), k=b['k'])

def both(*bl): return [x for b in bl for x in (b, mirror(b))]

def field(blobs, cuts=()):
    def f(p):
        d = None
        for b in blobs:
            e = b['f'](p)
            if d is None: d = e; continue
            h = np.clip(.5 + .5 * (d - e) / b['k'], 0, 1); d = d * (1 - h) + e * h - b['k'] * h * (1 - h)
        for b in cuts:
            e = -b['f'](p); h = np.clip(.5 + .5 * (e - d) / b['k'], 0, 1); d = d * (1 - h) + e * h + b['k'] * h * (1 - h)
        return d
    return f

def grad(f, p, e=.004):
    g = np.stack([f(p + e * np.eye(3)[i]) - f(p - e * np.eye(3)[i]) for i in range(3)], 1) / (2 * e)
    return g, g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)

def snap(f, p, n=6):
    p = p.copy()
    for _ in range(n):
        g, _u = grad(f, p); p -= np.clip(f(p)[:, None] * g / np.maximum((g * g).sum(1, keepdims=True), .2), -.05, .05)
    return p

def weights(blobs, bones, p, tau=.1):
    names = [b[0] for b in bones]; D = np.full((len(p), len(names)), 9.)
    for b in blobs: i = names.index(b['bone']); D[:, i] = np.minimum(D[:, i], b['f'](p))
    W = np.exp(-(D - D.min(1, keepdims=True)) / tau); W[W < .03] = 0
    return W / W.sum(1, keepdims=True)

# ---------- mesh pieces: dict(v, n, f, pid, ow, W) ----------
def skin(spec, tris, vox=.05):
    f = field(spec['blobs'], spec.get('cuts', ())); lo, hi = A(*spec['box'][0]), A(*spec['box'][1])
    n = np.ceil((hi - lo) / vox).astype(int); ax = [lo[i] + vox * np.arange(n[i]) for i in range(3)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)
    d = np.concatenate([f(c) for c in np.array_split(P, 20)]).reshape(n)
    grid = vdb.FloatGrid(9.); grid.copyFromArray(np.clip(d, -9, 8.9)); v, q = grid.convertToQuads(0.)
    me = bpy.data.meshes.new('skin'); me.from_pydata((v * vox + lo).tolist(), [], q.tolist())
    ob = bpy.data.objects.new('skin', me); bpy.context.collection.objects.link(ob)
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / (2 * len(q)))
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); ev.calc_loop_triangles()
    v = np.array([x.co[:] for x in ev.vertices]); t = np.array([x.vertices[:] for x in ev.loop_triangles])
    bpy.data.objects.remove(ob)
    v = snap(f, v)
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); deg = np.bincount(e[:, 0], minlength=len(v))[:, None]
    for _ in range(4):   # relax slivers, then pull back onto the surface
        m_ = np.zeros_like(v); np.add.at(m_, e[:, 0], v[e[:, 1]]); v = snap(f, v + .5 * (m_ / deg - v), 3)
    _g, nr = grad(f, v)
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    if (fn * nr[t].mean(1)).sum() < 0: t = t[:, ::-1]
    return dict(v=v, n=nr, f=t, pid=np.zeros(len(v), int), ow=np.ones(len(v)), W=weights(spec['blobs'], spec['bones'], v))

def ball(c, r, pid, seg=12, ring=8, ow=0., rot=None, shape=None):
    c, r = A(*c), A(*r) if hasattr(r, '__len__') else A(r, r, r); R = rotm(rot) if rot else np.eye(3)
    V = [A(0, 1, 0)]
    for i in range(1, ring):
        th = math.pi * i / ring
        V += [A(math.sin(th) * math.sin(2 * math.pi * j / seg), math.cos(th), math.sin(th) * math.cos(2 * math.pi * j / seg)) for j in range(seg)]
    V.append(A(0, -1, 0)); V = np.array(V); F = []
    at = lambda i, j: 1 + (i - 1) * seg + j % seg
    for j in range(seg):
        F += [(0, at(1, j), at(1, j + 1)), (len(V) - 1, at(ring - 1, j + 1), at(ring - 1, j))]
        for i in range(1, ring - 1): F += [(at(i, j), at(i + 1, j), at(i + 1, j + 1)), (at(i, j), at(i + 1, j + 1), at(i, j + 1))]
    N = V / r
    if shape == 'claw':   # egg that comes to a soft point at +Y, base at the origin
        t = (V[:, 1] + 1) / 2; w = np.sqrt(np.maximum(1 - V[:, 1] ** 2, 0)) ; w = np.minimum(w, 1.05 * (1 - t) ** .75)
        ang = np.arctan2(V[:, 0], V[:, 2]); N = np.stack([np.sin(ang) / r[0], np.where(t < .15, -.6, .5) / r[1], np.cos(ang) / r[2]], 1)
        V = np.stack([np.sin(ang) * w, t, np.cos(ang) * w], 1); V[0], V[-1] = A(0, 1, 0), A(0, 0, 0); N[0], N[-1] = A(0, 1, 0), A(0, -1, 0)
    N = N / np.linalg.norm(N, axis=1, keepdims=True); nv = len(V)
    return dict(v=(V * r) @ R.T + c, n=N @ R.T, f=np.array(F), pid=np.full(nv, pid), ow=np.full(nv, ow), W=None)

def ring(c, R, r, pid, ow=.5, seg=20, tube=6, tilt=0):
    V, N, F = [], [], []; T = rotm((tilt, 0, 0))
    for i in range(seg):
        for j in range(tube):
            a, b = 2 * math.pi * i / seg, 2 * math.pi * j / tube; d = A(math.sin(a), 0, math.cos(a)); n = d * math.cos(b) + A(0, math.sin(b), 0)
            V.append(T @ (d * A(R[0], 1, R[1]) + n * r) + A(*c)); N.append(T @ n)
            k = lambda i, j: (i % seg) * tube + j % tube
            F += [(k(i, j), k(i + 1, j), k(i + 1, j + 1)), (k(i, j), k(i + 1, j + 1), k(i, j + 1))]
    V, N, F = np.array(V), np.array(N), np.array(F)
    if (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]) * N[F[:, 0]]).sum() < 0: F = F[:, ::-1]
    return dict(v=V, n=N, f=F, pid=np.full(len(V), pid), ow=np.full(len(V), ow), W=None)

def eggcup(r, top, zig, pid=2, teeth=9, ow=.8):
    """the shell a baby hatched from: a bowl with a cracked zigzag rim"""
    seg = teeth * 2; prof = [(.35, 0), (.75, .06), (.98, .3), (1.04, .62), (1.0, 1.)]; V, N, F = [], [], []
    for wall in (1, -1):
        base = len(V)
        for k, (w, h) in enumerate(prof):
            for i in range(seg):
                a = 2 * math.pi * i / seg; y = h * top + (zig * (1 if i % 2 else -1) if k == 4 else 0); q = w * (1 if wall > 0 else .93)
                V.append(A(math.sin(a) * q * r[0], y + (.03 if wall < 0 and k < 4 else 0), math.cos(a) * q * r[1])); N.append(wall * A(math.sin(a), (h - .55) * 1.2, math.cos(a)))
        for k in range(4):
            for i in range(seg):
                a, b, c, d = base + k * seg + i, base + k * seg + (i + 1) % seg, base + (k + 1) * seg + (i + 1) % seg, base + (k + 1) * seg + i
                F += [(a, b, c), (a, c, d)] if wall > 0 else [(a, c, b), (a, d, c)]
    V, N = np.array(V), np.array(N); N /= np.linalg.norm(N, axis=1, keepdims=True); o = np.full(len(V), ow); o[len(V) // 2:] = 0
    return dict(v=V, n=N, f=np.array(F), pid=np.full(len(V), pid), ow=o, W=None)

def attach(piece, bones, bone=None, spec=None, at=None):
    names = [b[0] for b in bones]; n = len(piece['v'])
    if bone: W = np.zeros((n, len(names))); W[:, names.index(bone)] = 1
    else: W = np.repeat(weights(spec['blobs'], bones, at[None]), n, 0)
    piece['W'] = W; return piece

def align(d, up=(0, 1, 0)):
    """rotation matrix whose +Y is d, thin axis (+X) sideways"""
    y = d / np.linalg.norm(d); x = np.cross(y, A(0, 0, 1)); x = A(1, 0, 0) if abs(y[0]) < .3 else x / np.linalg.norm(x)
    x = x - y * (x @ y); x /= np.linalg.norm(x); return np.stack([x, y, np.cross(x, y)], 1)

def spike(spec, near, size, pid, ow=.8, out=None, sink=.12, bone=None, seg=8):
    """a claw or plate standing on the skin nearest to `near`"""
    f = field(spec['blobs']); p = snap(f, A(*near)[None], 25); _g, n = grad(f, p); d = A(*out) if out else n[0]
    b = ball((0, 0, 0), size, pid, seg, 5, ow, shape='claw'); R = align(d)
    b['v'] = b['v'] @ R.T + p[0] - d / np.linalg.norm(d) * size[1] * sink; b['n'] = b['n'] @ R.T
    return attach(b, spec['bones'], bone, spec, p[0])

# ---------- export ----------
b64 = lambda a: base64.b64encode(a.tobytes()).decode()

def pack(spec, pieces):
    off = 0; F = []
    for p in pieces: F.append(p['f'] + off); off += len(p['v'])
    v, n, W = [np.concatenate([p[k] for p in pieces]) for k in ('v', 'n', 'W')]; F = np.concatenate(F)
    pid, ow = np.concatenate([p['pid'] for p in pieces]), np.concatenate([p['ow'] for p in pieces])
    top = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, top, 1)
    if w.shape[1] < 4: top, w = [np.pad(a, ((0, 0), (0, 4 - a.shape[1]))) for a in (top, w)]
    w = w / w.sum(1, keepdims=True); wi = np.floor(w * 255).astype(int); wi[:, 0] += 255 - wi.sum(1); top[wi == 0] = 0
    s = np.abs(v).max(); assert len(v) < 65536
    names = [b[0] for b in spec['bones']]
    clips = {}
    for name, (dur, nk, fn, loop) in spec['clips'].items():
        poses = [fn(i / (nk if loop else nk - 1)) for i in range(nk)]; tr = {}
        for b in sorted({b for p in poses for b in p}, key=names.index):
            for ch, dv, sc in (('r', 0, 10), ('p', 0, 1000), ('s', 1, 1000)):
                vals = [[round(x * sc) for x in p.get(b, {}).get(ch, (dv,) * 3)] for p in poses]
                if any(x != dv * sc for q in vals for x in q): tr.setdefault(str(names.index(b)), {})[ch] = [x for q in vals for x in q]
        clips[name] = dict(d=dur, n=nk, l=int(loop), t=tr)
    print(f"MODEL {spec['name']}: {len(v)} verts, {len(F)} tris, {len(names)} bones")
    return dict(s=round(float(s), 5), p=b64((v / s * 32767).round().astype('<i2')), n=b64((n * 127).round().astype('i1')), i=b64(F.astype('<u2')),
                b=b64(top.astype('u1')), w=b64(wi.astype('u1')), c=b64(pid.astype('u1')), o=b64((ow * 255).round().astype('u1')),
                bones=[[b[0], names.index(b[1]) if b[1] else -1, *b[2]] for b in spec['bones']], clips=clips, decals=spec['decals'], eye=spec['eye'], pal=spec.get('pal')), v, F, n, pid, W

# ---------- an editable copy in the .blend ----------
C = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))   # game axes -> Blender axes
def to_blend(spec, v, F, pid, W, x):
    me = bpy.data.meshes.new(spec['name']); me.from_pydata([C @ Vector(p) for p in v], [], F.tolist()); me.shade_smooth()
    ob = bpy.data.objects.new(spec['name'], me); bpy.context.collection.objects.link(ob)
    for i, col in enumerate(spec.get('preview') or spec['pal']):
        m = bpy.data.materials.new(f"{spec['name']}-{i}"); m.diffuse_color = (*[((col >> s & 255) / 255) ** 2.2 for s in (16, 8, 0)], 1); me.materials.append(m)
    for p in me.polygons: p.material_index = int(min(pid[p.vertices[0]], len(me.materials) - 1))
    arm = bpy.data.armatures.new(spec['name'] + 'Rig'); rig = bpy.data.objects.new(spec['name'] + 'Rig', arm); bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for n, par, h in spec['bones']:
        b = arm.edit_bones.new(n); b.head = C @ Vector(h); b.tail = b.head + Vector((0, 0, .25)); b.roll = 0
        if par: b.parent = arm.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    for i, (n, *_r) in enumerate(spec['bones']):
        g = ob.vertex_groups.new(name=n)
        for j in np.nonzero(W[:, i] > .02)[0]: g.add([int(j)], float(W[j, i]), 'REPLACE')
    ob.parent = rig; ob.modifiers.new('Rig', 'ARMATURE').object = rig; rig.location.x = x
    rig.animation_data_create(); first = None
    for name, (dur, nk, fn, loop) in spec['clips'].items():
        act = bpy.data.actions.new(f"{spec['name']}-{name}"); act.use_fake_user = True; rig.animation_data.action = act; first = first or act
        for i in range(nk + int(loop)):
            pose = fn((i % nk) / (nk if loop else nk - 1)); fr = 1 + i * dur * 24 / (nk if loop else nk - 1)
            for n in {b for k in range(nk) for b in fn(k / nk)}:
                pb = rig.pose.bones[n]; q = pose.get(n, {}); M = arm.bones[n].matrix_local.to_3x3(); rx, ry, rz = [math.radians(a) for a in q.get('r', (0, 0, 0))]
                R = Matrix.Rotation(rx, 3, 'X') @ Matrix.Rotation(ry, 3, 'Y') @ Matrix.Rotation(rz, 3, 'Z')
                pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (M.inverted() @ C @ R @ C.inverted() @ M).to_quaternion()
                pb.location = M.inverted() @ C @ Vector(q.get('p', (0, 0, 0))); s = q.get('s', (1, 1, 1)); pb.scale = s
                for ch in ('rotation_quaternion', 'location', 'scale'): pb.keyframe_insert(ch, frame=fr)
    if first: rig.animation_data.action = first
