"""金魚: 曲がった胴と尾を ribbon で作り、ひれの筋と鱗は座標 u・v の式で描く"""
from shapes import *
from watercolor import *


def fish(s, x, y, a, k, tone):
    """頭が (x, y)、体の向き a、大きさ k。tone: 紅白の割合"""
    r = s.r; T = lambda P: np.stack([x + k * (np.array(P)[:, 0] * math.cos(a) - np.array(P)[:, 1] * math.sin(a)), y + k * (np.array(P)[:, 0] * math.sin(a) + np.array(P)[:, 1] * math.cos(a))], 1)
    body = (T([(-6, 0), (4, 1), (44, 4), (100, 6), (160, -4), (215, -26)]), np.array([8, 40, 76, 88, 52, 16]) * k); f = lambda P, w: (T(P), np.array(w) * k)
    tail = s.ribbon(f([(190, -18), (260, -66), (340, -92), (430, -84)], [10, 60, 84, 12]), f([(190, -16), (270, -30), (360, -26), (450, 14)], [10, 58, 88, 12]), f([(190, -14), (262, 4), (330, 46), (384, 110)], [10, 56, 80, 12]), gap=1.2, wobble=2.6, size=46)
    fins = s.ribbon(f([(62, 34), (84, 70), (116, 104)], [16, 40, 10]), f([(62, -28), (74, -64), (100, -100)], [16, 40, 10]), f([(136, 20), (158, 44), (186, 60)], [10, 26, 6]), f([(136, -20), (150, -46), (176, -66)], [10, 26, 6]), gap=1.2, wobble=1.6, size=40)
    b = s.ribbon(body, wobble=.6); every = b.mask | tail.mask | fins.mask
    s.paint(s.shift(every, 26, 40), 'wet', blur=5, cobalt=.22, ultra=.14); s.lift(s.close(every, 4), .97)                       # 水底の影。体の下は紙の白まで抜く
    for p in (tail, fins):
        ray = np.abs(np.sin(p.v * (9 + 3 * p.ids) + 1.2 * s.noise(60))); s.paint(p.mask, coral=.34 * (1 - p.u)**1.3 + .06, red=.30 * np.exp(-p.u / .22), rose=.05 + .05 * s.noise(40))
        s.paint(p.mask * (1 - p.u)**.7 * ramp(.35, .0, ray), 'soft', red=.34, coral=.14)
    sh = s.form(b); red = ramp(-.25, .1, s.noise(70 * k) + tone); s.lift(b.mask, .9)
    s.paint(b.mask, steps=240, orange=red * (.42 + .2 * sh), red=red * (.34 + .5 * sh), violet=(1 - red) * .16 * sh, cobalt=(1 - red) * .12 * sh)
    i, j = b.u * 26, b.v * 6; q = np.hypot((i + .5 * (np.floor(j) % 2)) % 1 - .1, j % 1 - .5); s.paint(b.mask * ramp(.3, .42, b.u) * ramp(.92, .8, b.u) * ramp(.1, .0, np.abs(q - .52)), 'soft', madder=.20 * red + .05, violet=.06)   # 鱗
    s.paint(b.mask * ramp(.025, .0, np.abs(b.u - .27 - .05 * b.v**2)) * ramp(1, .7, np.abs(b.v)), 'soft', madder=.4); s.lift(b.mask * ramp(.22, .05, np.abs(b.v + .3)) * ramp(.1, .3, b.u) * ramp(.8, .5, b.u), .28)            # えらと背の光
    for sg in (-1, 1): e = T([(24, 30 * sg)])[0]; s.lift(s.mask(blob(r, *e, 8.5 * k, 9, .04)), .9); s.paint(s.mask(blob(r, *e, 8.5 * k, 9, .04), wobble=0), 'dab', orange=.3, sienna=.3); s.paint(s.mask(blob(r, *e, 5.4 * k, 9, .03), wobble=0), 'dab', ink=1.6); s.lift(s.mask(blob(r, e[0] - 2 * k, e[1] - 2 * k, 1.6 * k), wobble=0), .95)


def scene(seed=1, Z=None):
    s = Sheet(1200, 800, seed, Z); r = s.r; deep = ramp(100, 900, s.x * .55 + s.y * .8 + 150 * s.noise(300))
    s.paint(1, 'wash', bloom=10, gran=.18, cerulean=.10 + .42 * deep, teal=.05 + .24 * deep * ramp(-1, 1.3, s.noise(200)), cobalt=.22 * deep * ramp(-.4, 1.6, s.noise(170)))
    net = np.minimum(np.abs(s.noise(120, 2)), np.abs(s.noise(140, 2))); s.lift(s.blur(ramp(.055, .0, net), 1.5) * ramp(-.4, 1.2, s.noise(220)) * deep, .5)                                                                  # 水面の光の網
    pads = [(1110, 60, 150), (930, 10, 96), (70, 770, 130)]; P = []
    for x, y, R in pads: t = np.linspace(.22, 6.06, 40) + r.uniform(0, 6.28); P.append(np.concatenate([[(x, y)], np.stack([x + np.cos(t) * R * (1 + .02 * np.sin(9 * t)), y + np.sin(t) * R * .94], 1)]))
    m = s.mask(*P); s.paint(s.shift(m, 18, 30) & ~m, 'wet', blur=5, cobalt=.28, ultra=.14); s.lift(m, .95); vein = np.zeros_like(s.x); rad = vein.copy()
    for x, y, R in pads: d = np.hypot(s.x - x, s.y - y) / R; on = d < 1.05; vein = np.where(on, ramp(.10, .0, np.abs(np.sin(np.arctan2(s.y - y, s.x - x) * 6.5))) * ramp(1, .2, d), vein); rad = np.where(on, d, rad)
    n = s.noise(60); s.paint(m, leaf=.5 + .1 * n, green=(.10 + .42 * rad + .10 * n).clip(0), sap=.2, teal=.12 * ramp(0, 1.5, n)); s.lift(m * vein, .5)
    fish(s, 470, 250, .16, 1.12, .1); fish(s, 800, 640, math.pi + .12, .92, 1.6)
    return s
