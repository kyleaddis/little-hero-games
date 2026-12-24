from rigkit import *
from math import sin, cos, pi
S = lambda t, k=1, o=0: sin(2 * pi * (t * k + o))
#      0 skin 1 accent 2 white 3 tongue 4 eye 5 brow 6 belly 7 dark skin 8 mouth 9 blush 10 iris 11 pupil
def pal(skin, acc, belly, dark, iris): return [skin, acc, 0xffffff, 0xff7aa8, 0xffffff, 0x3a2318, belly, dark, 0x6a1a2e, 0xff8fa8, iris, 0x120812]

def eyes(P, bones, e, r, look=.0):
    """two big glossy eyes at +-e, painted with an iris, a pupil and two shines"""
    for s in (1, -1): P.append(attach(ball((e[0] * s, e[1], e[2]), (r, r * 1.16, r * .8), 4, 14, 10, .55), bones, 'eyeL' if s > 0 else 'eyeR'))
    x = e[0] - r * .08; z = e[2] + r * .72
    return [[4, 1, x, e[1] - r * .04, z, r * .74, r * .88, r * .5, 10], [4, 1, x, e[1] - r * .05, z + .01, r * .55, r * .68, r * .45, 11],
            [4, 2, -r * .26, r * .36, r * .8, r * .25, r * .28, r * .45, 2], [4, 2, r * .24, -r * .36, r * .8, r * .12, r * .13, r * .45, 2]]

def grin(y, z, w, cover, x=0):
    """an open smile: a dark oval with a tongue, its top half painted back over"""
    return [[0, 0, x, y, z, w, w * .95, .3, 8], [0, 0, x, y - w * .62, z, w * .62, w * .42, .3, 3], [0, 0, x, y + w * .62, z, w * 1.5, w * .62, .32, cover]]

def clips(front=('armL', 'armR'), tails=(), ears=(), extra=None, sit=True):
    """shared moves; each critter names the bones it has"""
    x = extra or (lambda m, t: {})
    def merge(d, m, t): d.update(x(m, t)); return d
    def blink(t, at=.9): return .12 if at < t < at + .06 else 1
    def tail(d, t, a, k=1):
        for i, b in enumerate(tails): d[b] = dict(r=(0, 0 if i < 0 else a * S(t, k, -.12 * i), 0))
    def idle(t):
        b = S(t, 2); e = blink(t); d = dict(body=dict(s=(1 + .02 * b, 1 - .025 * b, 1 + .02 * b)), head=dict(r=(2 * S(t, 2, .2), 5 * S(t), 5 * S(t, 1, .2))), eyeL=dict(s=(1, e, 1)), eyeR=dict(s=(1, e, 1)))
        tail(d, t, 16, 4)
        for i, b_ in enumerate(ears): d[b_] = dict(r=(3 * b, 0, (4 if i == 0 else -4) * S(t, 2, .1)))
        return merge(d, 'idle', t)
    def scared(t):   # "over here, help!"
        k = S(t, 4); d = dict(body=dict(r=(0, 0, 3 * k), p=(.012 * S(t, 8), 0, 0)), head=dict(r=(-7, 16 * S(t), 3 * k)), eyeL=dict(s=(1.08, 1.1, 1)), eyeR=dict(s=(1.08, 1.1, 1)))
        tail(d, t, 5, 6)
        for i, b_ in enumerate(ears): d[b_] = dict(r=(-12, 0, (-9 if i == 0 else 9) + 3 * k))
        for i, b_ in enumerate(front): s = 1 if i == 0 else -1; d[b_] = dict(r=(-30 - 14 * S(t, 2, .25 * i), 0, s * 14))
        return merge(d, 'scared', t)
    def happy(t):
        h = abs(sin(2 * pi * t)); q = (1 - h) ** 4; d = dict(root=dict(p=(0, .16 * h, 0)), body=dict(s=(1 + .09 * q, 1 - .12 * q + .05 * h, 1 + .09 * q), r=(0, 0, 5 * S(t))), head=dict(r=(-8 * h, 0, -9 * S(t))), eyeL=dict(s=(1, .35, 1)), eyeR=dict(s=(1, .35, 1)))
        tail(d, t, 32, 3)
        for i, b_ in enumerate(ears): d[b_] = dict(r=(-16 * h, 0, (20 if i == 0 else -20) * h))
        for i, b_ in enumerate(front): s = 1 if i == 0 else -1; d[b_] = dict(r=(-60 * h - 15, 0, s * 18 * h))
        return merge(d, 'happy', t)
    return dict(idle=(2.6, 32, idle, True), scared=(1.2, 24, scared, True), happy=(.8, 16, happy, True))

# ---------- pets ----------
def pet(kind):
    ear_at = dict(dog=(.36, 1.42, .0), cat=(.27, 1.5, .02), bunny=(.17, 1.52, -.02))[kind]
    bones = [('root', None, (0, 0, 0)), ('body', 'root', (0, .15, 0)), ('head', 'body', (0, .9, .04)), ('eyeL', 'head', (.19, 1.26, .42)), ('eyeR', 'head', (-.19, 1.26, .42)),
             ('earL', 'head', ear_at), ('earR', 'head', (-ear_at[0], *ear_at[1:])), ('armL', 'body', (.2, .6, .22)), ('armR', 'body', (-.2, .6, .22)), ('tail1', 'body', (0, .42, -.4)), ('tail2', 'tail1', (0, .62, -.66))]
    blobs = [ell('body', (0, .46, -.06), (.41, .42, .44)), ell('body', (0, .7, .06), (.31, .32, .31), .16), ell('head', (0, 1.22, .06), (.5, .43, .43), .07), ell('head', (0, 1.07, .4), (.25, .17, .18), .12)]
    blobs += both(ell('head', (.26, 1.08, .24), (.2, .17, .19), .12), ell('body', (.31, .25, -.12), (.19, .26, .28), .1), ell('body', (.36, .09, .17), (.13, .09, .2), .07), cone('armL', (.19, .6, .24), (.2, .16, .36), .13, .12, .08), ell('armL', (.2, .1, .42), (.135, .1, .16), .07))
    P = []; D = [[0, 0, 0, .5, .36, .26, .34, .2, 6]]
    if kind == 'dog':
        blobs += [cone('tail1', (0, .4, -.42), (0, .66, -.68), .11, .1, .08), cone('tail2', (0, .66, -.68), (0, .95, -.74), .1, .06, .05)]
        D += [[0, 0, 0, 1.03, .5, .3, .2, .24, 6], [0, 0, -.22, 1.32, .36, .23, .26, .22, 7], [0, 0, 0, 1.5, .25, .07, .3, .4, 6], [0, 1, .2, .06, .45, .2, .1, .2, 6], [0, 0, 0, .98, -.76, .1, .12, .12, 6]]
        col = pal(0xe0a765, 0x8a5730, 0xfff0d8, 0xa86c3c, 0x4a2a12)
    elif kind == 'cat':
        blobs += [cone('tail1', (0, .3, -.4), (0, .5, -.76), .1, .1, .08), cone('tail2', (0, .5, -.76), (.0, 1.02, -.8), .1, .085, .05)]
        blobs += both(cone('earL', (.27, 1.48, .02), (.38, 1.92, .0), .17, .03, .06))
        D += [[0, 0, 0, 1.03, .5, .28, .17, .24, 6], [0, 1, .325, 1.66, .16, .07, .15, .1, 9], [0, 0, 0, 1.62, .22, .04, .15, .22, 7], [0, 1, .13, 1.62, .22, .035, .11, .22, 7],
              [0, 1, .5, 1.2, -.02, .2, .035, .1, 7], [0, 1, .5, 1.07, -.02, .2, .035, .1, 7], [0, 0, 0, .78, -.42, .35, .045, .3, 7], [0, 0, 0, .58, -.5, .35, .045, .22, 7], [0, 0, 0, .72, -.8, .2, .05, .2, 7], [0, 0, 0, .98, -.8, .2, .14, .2, 6], [0, 1, .2, .06, .45, .2, .1, .2, 6]]
        col = pal(0xffa94d, 0xffffff, 0xfff0d8, 0xe87a1e, 0x3f7a2a)
    else:
        blobs += [ell('tail1', (0, .32, -.52), .17, .05)]
        D += [[0, 1, .22, 1.9, .06, .065, .29, .1, 9], [0, 0, 0, 1.03, .52, .27, .16, .2, 6], [0, 0, 0, .3, -.6, .3, .3, .2, 6]]
        col = pal(0xc9b8e4, 0xffb3c6, 0xffffff, 0xa892cc, 0x5a3a8a)
    spec = dict(name=kind, bones=bones, blobs=blobs, box=((-.85, -.06, -1.05), (.85, 2.35, .8)), pal=col, eye=(.19, 1.27, .4))
    P.insert(0, skin(spec, 3000, .022)); D += eyes(P, bones, spec['eye'], .15)
    D += [[0, 1, .33, 1.1, .4, .08, .055, .14, 9]] + grin(.985, .56, .085, 6) + ([[0, 0, 0, .975, .56, .028, .034, .2, 2]] if kind == 'bunny' else [])
    spec['decals'] = D
    P.append(attach(ball((0, 1.13, .57), (.075, .052, .045) if kind == 'dog' else (.05, .036, .035), 11 if kind == 'dog' else 9, 10, 6), bones, 'head'))
    if kind == 'dog':
        for s in (1, -1): P.append(attach(ball((.47 * s, 1.2, .02), (.1, .3, .19), 1, 12, 9, .8, (0, 0, 14 * s)), bones, 'earL' if s > 0 else 'earR'))
        P.append(attach(ring((0, .86, .05), (.31, .3), .05, 5, .5), bones, 'body')); spec['pal'][5] = 0xe63946
        P.append(attach(ball((0, .77, .38), (.075, .075, .03), 1, 10, 6, .5), bones, 'body'))
        for q in P[-1:]: q['pid'][:] = 7; spec['pal'][7] = 0xa86c3c
    if kind == 'bunny':
        for s in (1, -1): P.append(attach(ball((.215 * s, 1.88, -.04), (.13, .44, .085), 0, 16, 14, .8, (-5, 0, -8 * s)), bones, 'earL' if s > 0 else 'earR'))
    if kind == 'cat':
        P.append(attach(ring((0, .86, .05), (.31, .3), .045, 5, .5), bones, 'body')); spec['pal'][5] = 0x2a9d8f
        for s in (1, -1):
            for a in (12, -8): P.append(attach(ball((.4 * s, 1.05 + a * .003, .46), (.17, .008, .008), 5, 4, 4, 0, (0, -18 * s, a * s)), bones, 'head')); P[-1]['pid'][:] = 11
    spec['clips'] = clips(tails=('tail1', 'tail2'), ears=('earL', 'earR'))
    return spec, P

# ---------- baby dinos, still in their shells ----------
def baby(kind):
    long = kind == 'long'; up = .62 if long else 0; hz = .22 if long else .1
    hd = lambda x, y, z: (x, y + up, z + hz - .1)
    bones = [('root', None, (0, 0, 0)), ('body', 'root', (0, .2, 0)), ('neck', 'body', (0, .8, .05)), ('head', 'neck', hd(0, 1.0, .06)), ('eyeL', 'head', hd(.18, 1.32, .4)), ('eyeR', 'head', hd(-.18, 1.32, .4)),
             ('armL', 'body', (.34, .72, .2)), ('armR', 'body', (-.34, .72, .2)), ('tail1', 'body', (0, .4, -.4)), ('tail2', 'tail1', (0, .5, -.72))]
    blobs = [ell('body', (0, .48, -.02), (.45, .44, .46)), ell('head', hd(0, 1.24, .08), (.42, .36, .38), .1), ell('head', hd(0, 1.12, .4), (.29, .19, .24), .12), cone('tail1', (0, .4, -.36), (0, .5, -.74), .24, .13, .12), cone('tail2', (0, .5, -.74), (0, .76, -.98), .13, .05, .05)]
    blobs += [cone('neck', (0, .78, .05), hd(0, 1.05, .1), .25 if not long else .2, .22 if not long else .16, .16)]
    blobs += both(cone('armL', (.33, .74, .2), (.44, .62, .44), .1, .085, .06), ell('head', hd(.09, 1.2, .59), (.06, .05, .05), .06))
    skin_, acc = dict(rex=(0x74d95f, 0xff8c42), trike=(0x62bcf7, 0xffd23f), long=(0xffa85a, 0x8a5ae0))[kind]
    dk = dict(rex=0x4fae3e, trike=0x3d8fd0, long=0xe07f2c)[kind]
    spec = dict(name=kind, bones=bones, blobs=blobs, box=((-.85, -.06, -1.2), (.85, 2.4, 1.)), pal=pal(skin_, acc, 0xfff1cf, dk, dict(rex=0x2b5a1a, trike=0x1d3f6b, long=0x6b3a10)[kind]), eye=hd(.18, 1.32, .33))
    P = [skin(spec, 1700, .03)]; D = [[0, 0, 0, .55, .42, .28, .36, .25, 6]] + eyes(P, bones, spec['eye'], .145)
    X, Y, Z = hd(0, 1.0, .58); D += [[0, 0, X, Y, Z, .13, .09, .2, 8], [0, 0, X, Y - .055, Z, .08, .045, .2, 3], [0, 0, X, Y + .075, Z, .2, .06, .22, 0]]
    X, Y, Z = hd(.3, 1.12, .34); D += [[0, 1, X, Y, Z, .075, .05, .16, 9]]; X, Y, Z = hd(.075, 1.22, .64); D += [[0, 1, X, Y, Z, .025, .02, .06, 7]]
    X, Y, Z = hd(.3, 1.45, -.1); D += [[0, 1, X, Y, Z, .08, .07, .15, 7], [0, 1, .42, .72, -.12, .09, .1, .15, 7], [0, 1, .2, .6, -.52, .08, .08, .2, 7]]
    spec['decals'] = D
    if kind == 'trike':
        c = hd(0, 1.38, -.14); P.append(attach(ball(c, (.6, .5, .09), 1, 22, 12, .9, (-14, 0, 0)), bones, 'head'))
        for k in range(7): a = radians(-78 + 26 * k); q = (c[0] + .57 * sin(a), c[1] + .47 * cos(a), c[2] - .1 * cos(a)); P.append(attach(ball(q, (.085, .085, .07), 0, 8, 6, .7), bones, 'head'))
        for s in (1, -1): P.append(spike(spec, hd(.17 * s, 1.58, .28), (.055, .26, .055), 2, .6, (.15 * s, 1, .55), .15, 'head'))
        P.append(spike(spec, hd(0, 1.28, .66), (.045, .15, .045), 2, .5, (0, .7, 1), .15, 'head'))
    else:
        for q, h in ((hd(0, 1.62, .0), .22), (hd(0, 1.45, -.26), .24), ((0, .98 + up * .6, -.18 + up * .1), .24), ((0, .72, -.5), .2)): P.append(spike(spec, q, (h * .24, h, h * .62), 1, .7, None, .2))
    if kind == 'rex': 
        for s in (1, -1): P.append(attach(ball(hd(.09 * s, 1.04, .585), (.025, .055, .02), 2, 6, 4, 0, (180, 0, 0), 'claw'), bones, 'head'))
    P.append(attach(eggcup((.56, .6), .42, .07), bones, 'root'))
    neck = (lambda m, t: dict(neck=dict(r=(5 * S(t, 1, .1), 0, (9 if m == 'happy' else 6) * S(t))))) if long else None
    spec['clips'] = clips(tails=('tail1', 'tail2'), extra=neck)
    return spec, P

# ---------- aliens ----------
def alien(kind):
    ant = dict(zib=[(0, 1.36, 0)], pip=[(.22, 1.32, 0), (-.22, 1.32, 0)], bloo=[])[kind]
    bones = [('root', None, (0, 0, 0)), ('body', 'root', (0, .12, 0)), ('head', 'body', (0, .62, 0)), ('eyeL', 'head', (.21, .98, .4)), ('eyeR', 'head', (-.21, .98, .4)), ('armL', 'body', (.45, .68, .08)), ('armR', 'body', (-.45, .68, .08))]
    bones += [('ant%d' % i, 'head', a) for i, a in enumerate(ant)]
    blobs = [ell('body', (0, .46, 0), (.5, .42, .46)), ell('head', (0, .92, .0), (.5, .46, .45), .3)]
    blobs += both(ell('body', (.25, .1, .1), (.18, .12, .22), .08), cone('armL', (.45, .68, .08), (.74, .52, .22), .1, .09, .08), ell('armL', (.78, .5, .24), .115, .05))
    if kind == 'bloo': blobs += both(cone('head', (.34, 1.2, -.02), (.52, 1.46, -.04), .13, .07, .08)) + [cone('head', (0, 1.3, -.04), (0, 1.6, -.06), .13, .07, .08)]
    cols = dict(zib=(0x74dc5c, 0xffd23f, 0xd6ffc2, 0x4cae3a, 0x2a6a1a), pip=(0xff93cb, 0xfff275, 0xffe3f2, 0xe066a8, 0x7a1f55), bloo=(0x74aeff, 0xc77dff, 0xdcebff, 0x4a80e0, 0x1d3f8b))[kind]
    e = dict(zib=(0, .98, .36), pip=(.2, .98, .36), bloo=(.23, .92, .36))[kind]; r = dict(zib=.25, pip=.165, bloo=.135)[kind]
    spec = dict(name=kind, bones=bones, blobs=blobs, box=((-1.0, -.06, -.7), (1.0, 1.8, .7)), pal=pal(*cols), eye=e)
    P = [skin(spec, 1500, .03)]; D = [[0, 0, 0, .4, .4, .3, .27, .25, 6]]
    if kind == 'zib':   # one big eye
        P.append(attach(ball(e, (r, r * 1.08, r * .75), 4, 18, 12, .6), bones, 'eyeL'))
        D += [[4, 0, 0, .97, .52, .175, .2, .14, 10], [4, 0, 0, .967, .54, .115, .14, .12, 11], [4, 0, -.07, 1.06, .53, .055, .06, .12, 2], [4, 0, .07, .88, .53, .028, .03, .12, 2]]
    else: D += eyes(P, bones, e, r)
    if kind == 'bloo':
        c = (0, 1.16, .34); P.append(attach(ball(c, (r, r * 1.16, r * .8), 4, 14, 10, .55), bones, 'head'))
        D += [[4, 0, 0, c[1], c[2] + r * .72, r * .74, r * .88, r * .5, 10], [4, 0, 0, c[1], c[2] + r * .74, r * .55, r * .68, r * .45, 11], [4, 0, -r * .26, c[1] + r * .36, c[2] + r * .8, r * .25, r * .28, r * .45, 2]]
    D += grin(.66, .46, .1, 0) + [[0, 1, .36, .78, .34, .08, .055, .16, 9], [0, 1, .46, .95, -.2, .09, .1, .15, 7], [0, 1, .25, 1.18, -.34, .1, .1, .15, 7], [0, 1, .3, .5, -.38, .12, .11, .15, 7]]
    if kind == 'bloo': D += [[0, 1, .53, 1.48, -.04, .13, .13, .13, 1], [0, 0, 0, 1.62, -.06, .13, .13, .13, 1]]
    for i, a in enumerate(ant):
        lean = 0 if kind == 'zib' else (-16 if a[0] > 0 else 16); top = A(*a) + rotm((0, 0, lean)) @ A(0, .36, 0)
        P.append(attach(ball(tuple(A(*a) + rotm((0, 0, lean)) @ A(0, .16, 0)), (.035, .22, .035), 0, 7, 6, .6, (0, 0, lean)), bones, 'ant%d' % i)); P.append(attach(ball(tuple(top), .105, 1, 12, 8, .7), bones, 'ant%d' % i))
    spec['decals'] = D
    spec['clips'] = clips(ears=[], extra=lambda m, t: {**{'ant%d' % i: dict(r=(12 * S(t, 2 if m != 'scared' else 4), 0, 10 * S(t, 2, .2 + .3 * i))) for i in range(len(ant))},
        **({'armL': dict(r=(0, 0, 8 * S(t, 2))), 'armR': dict(r=(0, 0, -8 * S(t, 2, .1)))} if m == 'idle' else {'armL': dict(r=(-20, 0, 62 + 24 * S(t, 2))), 'armR': dict(r=(-20, 0, -62 + 24 * S(t, 2)))})})
    return spec, P

# ---------- pterodactyl ----------
def ptero():
    bones = [('root', None, (0, 0, 0)), ('body', 'root', (0, 0, 0)), ('head', 'body', (0, .16, .5)), ('jaw', 'head', (0, .28, .92)), ('eyeL', 'head', (.2, .46, .78)), ('eyeR', 'head', (-.2, .46, .78)),
             ('wingL', 'body', (.28, .1, .15)), ('wingR', 'body', (-.28, .1, .15)), ('tipL', 'wingL', (1.15, .16, .12)), ('tipR', 'wingR', (-1.15, .16, .12)), ('legL', 'body', (.18, -.25, -.45)), ('legR', 'body', (-.18, -.25, -.45))]
    blobs = [ell('body', (0, 0, -.05), (.42, .38, .7)), ell('head', (0, .4, .68), (.36, .32, .36), .12), cone('head', (0, .38, .92), (0, .3, 1.62), .17, .035, .1), cone('jaw', (0, .24, .9), (0, .17, 1.42), .1, .03, .05), cone('body', (0, 0, -.6), (0, .04, -1.08), .17, .05, .1)]
    blobs += both(cone('wingL', (.25, .1, .22), (1.15, .18, .28), .13, .085, .1), cone('tipL', (1.15, .18, .28), (2.05, .1, -.18), .085, .04, .05), ell('wingL', (.75, .1, -.05), (.62, .06, .42), .1), ell('tipL', (1.4, .12, -.06), (.6, .05, .34), .08, (0, 22, 0)),
                  cone('legL', (.18, -.22, -.42), (.24, -.3, -.88), .1, .065, .07))
    spec = dict(name='ptero', bones=bones, blobs=blobs, box=((-2.25, -.6, -1.3), (2.25, .95, 1.8)), pal=pal(0x5cc85c, 0xff8c42, 0xffe2a8, 0x429a42, 0x2b5a1a), eye=(.2, .5, .84))
    P = [skin(spec, 2300, .035)]; D = [[0, 0, 0, -.3, .1, .3, .22, .6, 6], [0, 0, 0, .28, 1.6, .5, .4, .56, 1], [0, 1, 1.05, .1, -.3, .85, .3, .36, 6], [0, 1, .28, .3, .9, .09, .06, .12, 9]] + eyes(P, bones, spec['eye'], .15)
    P.append(spike(spec, (0, .72, .5), (.07, .62, .19), 1, .8, (0, .55, -1), .12, 'head'))
    for s in (1, -1):
        for a in (-.05, .05): P.append(attach(ball(((.25 + a) * s, -.32, -.98), (.03, .03, .09), 1, 6, 4, .3), bones, 'legL' if s > 0 else 'legR'))
    spec['decals'] = D
    def flap(a, off):
        def fn(t):
            w, v = S(t), S(t, 1, -.16); return dict(body=dict(p=(0, -.1 * w, 0), r=(3 * v, 0, 0)), head=dict(r=(-4 * v, 0, 0), p=(0, .03 * w, 0)), jaw=dict(r=(off, 0, 0)), wingL=dict(r=(0, 0, a * w + 6)), wingR=dict(r=(0, 0, -a * w - 6)), tipL=dict(r=(0, 0, a * .8 * v)), tipR=dict(r=(0, 0, -a * .8 * v)), legL=dict(r=(8 * v, 0, 0)), legR=dict(r=(8 * v, 0, 0)),
                **(dict(eyeL=dict(s=(1, .35, 1)), eyeR=dict(s=(1, .35, 1))) if off < 5 else {}))
        return fn
    spec['clips'] = dict(idle=(.7, 14, flap(34, 13), True), happy=(.36, 10, flap(44, 2), True))
    return spec, P

radians = math.radians
CRITTERS = [lambda k=k: pet(k) for k in ('dog', 'cat', 'bunny')] + [lambda k=k: baby(k) for k in ('rex', 'trike', 'long')] + [lambda k=k: alien(k) for k in ('zib', 'pip', 'bloo')] + [ptero]
