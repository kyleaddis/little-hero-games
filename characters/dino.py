from rigkit import *
from math import sin, cos, pi
S = lambda t, k=1, o=0: sin(2 * pi * (t * k + o))

def dino():
    bones = [('root', None, (0, 0, 0)), ('body', 'root', (0, .85, -.05)), ('head', 'body', (0, 1.85, .2)), ('jaw', 'head', (0, 2.06, .5)),
             ('eyeL', 'head', (.33, 2.66, .8)), ('eyeR', 'head', (-.33, 2.66, .8)), ('brow', 'head', (0, 2.95, .95)),
             ('armL', 'body', (.72, 1.55, .35)), ('armR', 'body', (-.72, 1.55, .35)),
             ('legL', 'root', (.55, .72, .0)), ('legR', 'root', (-.55, .72, .0)),
             ('tail1', 'body', (0, .85, -.85)), ('tail2', 'tail1', (0, .62, -1.4)), ('tail3', 'tail2', (0, .62, -1.95))]
    blobs = [ell('body', (0, .98, -.05), (1.02, .84, 1.0)), ell('body', (0, 1.4, -.02), (.78, .75, .78), .3), ell('body', (0, 1.85, .12), (.52, .5, .5), .25),
             cone('tail1', (0, .88, -.75), (0, .6, -1.4), .58, .36, .35), cone('tail2', (0, .6, -1.4), (0, .62, -1.98), .36, .21, .1), cone('tail3', (0, .62, -1.98), (0, .92, -2.4), .21, .09, .08),
             ell('head', (0, 2.42, .4), (.76, .6, .68), .16), ell('head', (0, 2.3, .98), (.58, .32, .56), .22)]
    blobs += both(ell('head', (.33, 2.72, .66), (.25, .26, .24), .14), ell('head', (.19, 2.5, 1.36), (.12, .1, .12), .12),
                  ell('legL', (.6, .55, .02), (.44, .52, .5), .16), ell('legL', (.64, .17, .3), (.36, .18, .48), .14),
                  cone('armL', (.7, 1.55, .35), (.98, 1.22, .72), .2, .15, .12), ell('armL', (1.02, 1.17, .8), (.19, .18, .2), .08))
    blobs += [ell('jaw', (0, 1.92, .93), (.5, .17, .52), .1, (12, 0, 0))]
    cuts = [ell('jaw', (0, 2.06, 1.1), (.52, .09, .56), .05, (6, 0, 0))]
    spec = dict(name='dino', bones=bones, blobs=blobs, cuts=cuts, box=((-1.5, -.15, -2.7), (1.5, 3.3, 1.9)), preview=[0x5cc85c, 0xff8c42, 0xffffff, 0xff7aa8, 0xffffff, 0x2a4a2a])
    # pid: 0 skin  1 accent  2 white  3 tongue  4 eye  5 brow
    P = [skin(spec, 3600)]
    for s in (1, -1):
        P.append(attach(ball((.34 * s, 2.71, .77), (.27, .32, .22), 4, 20, 14, .7), bones, 'eyeL' if s > 0 else 'eyeR'))
        P.append(attach(ball((.34 * s, 3.03, .93), (.2, .055, .07), 5, 8, 6, 0, (0, 0, 20 * s)), bones, 'brow'))
        for a in (-.2, 0, .2): P.append(spike(spec, ((.64 + a) * s, .12, .8), (.085, .2, .085), 2, .5, (a * s * .7, .1, 1), .3, 'legL' if s > 0 else 'legR'))
        for a in (-.09, .09): P.append(spike(spec, ((1.03 + a) * s, 1.1, 1.0), (.05, .13, .05), 2, .4, (a * s * 2, -.35, 1), .3, 'armL' if s > 0 else 'armR', 6))
        P.append(attach(ball((.2 * s, 2.13, 1.38), (.06, .13, .05), 2, 8, 5, 0, (180, 0, 0), 'claw'), bones, 'head'))
    P.append(attach(ball((0, 2.0, 1.02), (.27, .07, .34), 3, 12, 8, 0, (10, 0, 0)), bones, 'jaw'))
    for (y, z, h) in ((3.1, .1, .42), (2.75, -.35, .56), (2.15, -.6, .68), (1.55, -1.0, .7), (1.15, -1.45, .56), (1.0, -1.85, .42), (.98, -2.2, .3)):
        P.append(spike(spec, (0, y, z), (h * .2, h, h * .62), 1, .8, None, .22))
    # paint: ellipsoids in the rest pose. [target pid, mirrored, centre, radii, colour slot]
    #   colour slots: 0 skin 1 accent 2 white 3 tongue 4 eye 5 brow 6 belly 7 dark skin 8 mouth 9 blush 10 iris 11 pupil
    spec['eye'] = (.34, 2.71, .77)   # 'mirrored = 2' paint is placed relative to this, the same way round on both eyes
    spec['decals'] = [[0, 0, 0, 1.0, .85, .64, .92, .62, 6], [0, 0, 0, 2.05, 1.12, .53, .12, .62, 8],
        [0, 1, .95, 1.45, -.35, .24, .24, .3, 7], [0, 1, .8, 1.85, -.35, .15, .15, .3, 7], [0, 1, 1.05, 1.0, -.5, .17, .17, .3, 7], [0, 1, .5, 2.1, -.45, .16, .16, .3, 7], [0, 1, .45, 1.1, -1.35, .16, .16, .3, 7], [0, 1, .5, 2.75, -.1, .14, .14, .2, 7],
        [0, 1, .17, 2.55, 1.47, .055, .045, .09, 7], [0, 1, .62, 2.28, .88, .15, .1, .2, 9],
        [4, 1, .315, 2.69, .99, .195, .235, .14, 10], [4, 1, .31, 2.685, 1.01, .135, .175, .12, 11],
        [4, 2, -.07, .1, .22, .062, .07, .12, 2], [4, 2, .06, -.1, .22, .03, .033, .12, 2]]
    def idle(t):
        b = S(t); return dict(body=dict(s=(1 + .02 * b, 1 - .025 * b, 1 + .02 * b)), head=dict(r=(2.5 * S(t, 1, .15), 0, 3 * S(t, 1, .4)), p=(0, -.03 * b, 0)), jaw=dict(r=(4 + 4 * S(t, 2), 0, 0)),
            armL=dict(r=(9 * S(t, 2), 0, 6 * b)), armR=dict(r=(-9 * S(t, 2), 0, -6 * b)), tail1=dict(r=(0, 9 * S(t), 0)), tail2=dict(r=(3 * b, 12 * S(t, 1, -.12), 0)), tail3=dict(r=(5 * b, 14 * S(t, 1, -.24), 0)))
    def walk(t):
        l, r = S(t), -S(t); up = abs(cos(2 * pi * t))
        leg = lambda q, c: dict(r=(-30 * q, 0, 0), p=(0, .17 * max(0, c), 0))
        return dict(body=dict(p=(.05 * S(t, 1, .25), .1 * up, 0), r=(3, 5 * l, 5 * S(t, 1, .25))), head=dict(r=(-4 + 5 * S(t, 2), -5 * l, -4 * S(t, 1, .25))), jaw=dict(r=(5, 0, 0)), legL=leg(l, cos(2 * pi * t)), legR=leg(r, -cos(2 * pi * t)),
            armL=dict(r=(26 * l, 0, 0)), armR=dict(r=(26 * r, 0, 0)), tail1=dict(r=(0, -13 * l, 0)), tail2=dict(r=(0, -15 * S(t, 1, -.12), 0)), tail3=dict(r=(6 * up, -17 * S(t, 1, -.24), 0)))
    def chomp(t):
        o = .5 + .5 * cos(2 * pi * t); return dict(body=dict(s=(1 + .03 * (1 - o), 1 - .04 * (1 - o), 1)), head=dict(r=(-15 * o + 4, 0, 0)), jaw=dict(r=(34 * o - 7, 0, 0)), eyeL=dict(s=(1, .62 + .38 * o, 1)), eyeR=dict(s=(1, .62 + .38 * o, 1)),
            armL=dict(r=(-38 - 12 * o, -14, 0)), armR=dict(r=(-38 - 12 * o, 14, 0)), tail1=dict(r=(-6 * o, 0, 0)), tail2=dict(r=(-10 * o, 0, 0)))
    def hit(t):
        k = math.exp(-3.2 * t) * (1 - t); w = k * cos(3 * pi * t)
        return dict(body=dict(r=(-17 * w, 0, 0), s=(1 + .15 * w, 1 - .17 * w, 1 + .1 * w)), head=dict(r=(-24 * w, 0, 9 * w)), jaw=dict(r=(26 * k, 0, 0)), eyeL=dict(s=(1, 1 - .8 * k, 1)), eyeR=dict(s=(1, 1 - .8 * k, 1)),
            armL=dict(r=(-60 * k, 0, 45 * k)), armR=dict(r=(-60 * k, 0, -45 * k)), tail1=dict(r=(26 * w, 0, 0)))
    def happy(t):
        h = abs(sin(pi * t * 2)); q = 1 - h; w = S(t, 2); return dict(root=dict(p=(0, .5 * h, 0)), body=dict(r=(0, 0, 6 * S(t)), s=(1 + .1 * q ** 4, 1 - .13 * q ** 4 + .04 * h, 1 + .1 * q ** 4)), head=dict(r=(-9 * h, 0, -8 * S(t))), jaw=dict(r=(16, 0, 0)), eyeL=dict(s=(1, .3, 1)), eyeR=dict(s=(1, .3, 1)),
            armL=dict(r=(-105, 0, 22 + 16 * w)), armR=dict(r=(-105, 0, -22 + 16 * w)), legL=dict(r=(16 * h, 0, 0)), legR=dict(r=(16 * h, 0, 0)), tail1=dict(r=(-10 * h, 20 * S(t), 0)), tail2=dict(r=(-10 * h, 24 * S(t, 1, -.1), 0)))
    spec['clips'] = dict(idle=(2.2, 16, idle, True), walk=(.8, 12, walk, True), chomp=(.36, 8, chomp, True), hit=(.5, 12, hit, False), happy=(.9, 16, happy, True))
    return spec, P
