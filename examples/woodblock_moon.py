"""木版・多色摺り: 月夜の入江。1回の paint が版木1枚、最後に墨線の主版を摺る"""
from shapes import *
from woodblock import *


def scene(seed=1, Z=None):
    s = Block(1200, 800, seed, Z); r = s.r; hz = 520; moon = s.mask(blob(r, 800, 215, 92, 12, .008), wobble=0)
    # 空と海: 天ぼかし・水平線のぼかし。月は彫り抜いて紙の色を残す
    hill = [s.mask(np.concatenate([np.stack([(x := np.linspace(-20, 1220, 160)), hz - h * np.exp(-((x - c) / w)**2) * (1 + .10 * np.sin(x / 31 + c)) - 12 * np.abs(np.sin(x / 57 + c))], 1), [(1220, hz), (-20, hz)]]), wobble=.8, size=20) for c, w, h in ((330, 250, 170), (1050, 210, 105))]
    land = hill[0] | hill[1]; sky = (s.y < hz) & ~moon & ~land; s.paint(sky, grain=.22, cerulean=.34, grey=.12); s.paint(sky, grain=.26, baren=.09, ultra=.95 * ramp(330, 0, s.y + 14 * s.noise(200)), cobalt=.25 * ramp(420, 120, s.y))
    s.paint(sky, grain=.1, coral=.42 * ramp(hz - 130, hz, s.y)); s.paint(moon, grain=.08, yellow=.24)
    for m, c in zip(hill, (.85, .55)): s.paint(m, grain=.12, ultra=c * ramp(hz - 10, hz - 150, s.y), teal=.30 * c)
    sea = s.y >= hz; s.paint(sea, grain=.18, cobalt=.26, teal=.16); s.paint(sea, grain=.2, ultra=.85 * ramp(620, 800, s.y) + .35 * ramp(hz + 40, hz, s.y))
    # 帆掛け船
    boats = [(610, 575, 1.), (470, 548, .62), (985, 600, 1.25)]; T = lambda P, x, y, k: [(x + a * k, y + b * k) for a, b in P]
    sail = s.parts([dict(P=T([(-34, -112), (30, -108), (38, -16), (-40, -20)], *b), a=(b[0], b[1] - 110 * b[2]), b=(b[0], b[1] - 16 * b[2])) for b in boats], gap=0); hull = s.mask(*[T([(-58, -8), (-30, -2), (34, -2), (66, -14), (48, 14), (-40, 14)], *b) for b in boats], wobble=.5); s.D[sail.mask | hull] = 0
    s.paint(sail, grain=.1, ochre=.12 + .35 * ramp(.55, 1, sail.u)); s.paint(hull, sienna=.7, umber=.3); s.key(sail); s.key(hull)
    s.key(s.strokes([T([(-20 + 14 * i, -108), (-22 + 15 * i, -20)], *b) for b in boats for i in range(1, 4)], 1.3, 1.3), lines=True)
    s.key(s.strokes([smooth([(a, b), (a + l * .3, b - 4), (a + l * .65, b + 3), (a + l, b)], 6) for a, b, l in zip(r.uniform(-60, 1150, 52), hz + 16 + 262 * r.random(52)**.8, r.uniform(40, 190, 52))], 2.1, 1.7, swell=1) & ~sail.mask & ~hull, lines=True, ink=.7)
    # 手前の松: 枝、葉の塊の色版、放射状の針葉の墨線
    limb = [([(-30, 190), (130, 215), (270, 180), (420, 232), (560, 205)], 46, 9), ([(150, 212), (230, 292), (345, 318), (440, 372)], 22, 6), ([(300, 188), (350, 118), (440, 84)], 17, 6), ([(60, 204), (90, 110), (170, 60)], 20, 6)]; b, e = s.branch(limb, wobble=1.)
    tuft = [(x + r.normal(0, 7), y + r.normal(0, 5), r.uniform(46, 66)) for x, y in ((560, 196), (500, 214), (436, 222), (380, 208), (440, 366), (380, 338), (320, 306), (250, 292), (440, 80), (392, 100), (346, 128), (170, 56), (128, 84), (92, 122), (210, 186), (290, 172))]
    pad = s.mask(*[np.array([(x + R * math.cos(t) * k, y + 5 - R * math.sin(t) * k * .8) for t, k in zip(np.linspace(-.12, 3.26, 23), 1 + .10 * (-1.)**np.arange(23))] + [(x, y + R * .2)]) for x, y, R in tuft], wobble=.6); s.D[b | pad] = 0
    s.paint(b & ~pad, grain=.3, umber=.35 + .4 * e, sienna=.35); s.key(b & ~pad, 2.4); s.paint(pad, grain=.1, green=.55, leaf=.25); s.paint(pad, ultra=.55 * ramp(-.3, .9, s.noise(60)))
    s.key(s.strokes([[(x + 5 * math.cos(t), y - 4 * math.sin(t)), (x + R * k * math.cos(t), y + 3 - R * k * .8 * math.sin(t))] for x, y, R in tuft for t, k in zip(np.linspace(-.1, 3.24, 27), r.uniform(.86, 1.04, 27))], 1.6, .8), lines=True)
    seal = s.mask([(1118, 694), (1148, 694), (1148, 744), (1118, 744)], wobble=1); s.D[seal] = 0; s.paint(seal & ~s.strokes([[(1125, 707), (1141, 707)], [(1133, 701), (1133, 737)], [(1125, 722), (1141, 722)], [(1125, 736), (1141, 736)]], 2.2, 2.2), goma=.4, red=1)
    return s.frame(24)
