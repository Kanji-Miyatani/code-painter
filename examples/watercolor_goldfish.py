"""金魚: 曲がった胴と尾を ribbon で作り、ひれの筋と鱗は座標 u・v の式で描く"""
from shapes import *
from watercolor import *


def fish(s, x, y, a, k, tone, bend):
    """頭が (x, y)、体の向き a、大きさ k。tone: 紅白の割合  bend: 泳いで曲がる量（尾へ行くほど大きく曲がる）"""
    r = s.r; q = np.arange(0, 640.); w = a + bend * np.sin(np.clip(q / 330, 0, 1.6) * 1.5)**2 - bend * 1.5 * ramp(250, 620, q); cx, cy = np.cumsum(np.cos(w)), np.cumsum(np.sin(w))                      # 背骨の曲線
    def T(P): P = np.array(P, float); c = P[:, 0].clip(0); g = lambda e: np.interp(c, q, e); return np.stack([x + k * (g(cx) + np.minimum(P[:, 0], 0) * math.cos(a) - P[:, 1] * np.sin(g(w))), y + k * (g(cy) + np.minimum(P[:, 0], 0) * math.sin(a) + P[:, 1] * np.cos(g(w)))], 1)
    f = lambda P, w: (T(P), np.array(w) * k); b = s.ribbon(f([(-4, 0), (10, 0), (48, 0), (98, 0), (150, 0), (196, 0), (236, 0)], [22, 50, 74, 84, 62, 34, 20]), wobble=.6)
    lobes = [s.ribbon(f(P, w), wobble=2., size=40) for P, w in (([(214, -4), (268, -44), (350, -86), (440, -84), (520, -40)], [12, 58, 92, 74, 6]), ([(214, 4), (266, 46), (342, 92), (424, 104), (500, 74)], [12, 58, 88, 70, 6]), ([(212, 0), (290, -8), (380, 6), (470, 22), (560, 10)], [12, 66, 96, 70, 5]))]
    fins = s.ribbon(f([(64, 34), (96, 72), (140, 100), (176, 104)], [18, 46, 38, 5]), f([(64, -34), (92, -74), (134, -104), (172, -112)], [18, 46, 38, 5]), f([(150, 22), (178, 46), (212, 58)], [12, 28, 5]), f([(150, -22), (178, -44), (212, -54)], [12, 28, 5]), gap=0, wobble=1.4, size=34)
    veil = np.any([l.mask for l in lobes], 0) | fins.mask; every = b.mask | veil
    s.paint(s.shift(every, 34, 52) * (.45 + .55 * s.shift(b.mask, 34, 52)), 'wet', blur=6, cobalt=.30, ultra=.26); s.lift(b.mask, .97); s.lift(veil, .80)                        # 水底の影。ひれは水の色を少し透かす
    for p in (*lobes, fins):                                                              # 薄い布を1枚ずつ重ねる。重なりとひだが濃くなる
        fold = .5 + .5 * np.sin(p.v * 4.2 + 2.2 * p.u + p.ids * 1.7); ray = np.abs(np.sin(p.v * 13 + .8 * s.noise(60))); s.paint(p.mask, gran=.2, coral=.10 + .22 * (1 - p.u)**2 + .10 * fold, red=.26 * np.exp(-p.u / .2), rose=.05 * fold); s.paint(p.mask * ramp(.30, .0, ray) * ramp(1, .3, p.u), 'soft', red=.20, coral=.10)
    sh = s.form(b, depth=1.2); red = ramp(-.2, .12, s.noise(60 * k) + tone); light = ramp(.34, .10, np.abs(b.v + .22)) * ramp(.03, .2, b.u) * ramp(.95, .6, b.u)
    s.paint(b.mask, steps=240, gran=.25, orange=red * (.60 - .3 * light), red=red * (.22 + .62 * sh) * (1 - .7 * light), madder=red * .40 * ramp(.55, 1, sh), violet=(1 - red) * .22 * sh, cobalt=(1 - red) * .16 * sh)
    i, j = b.u * 24, b.v * 5.5; d = np.hypot((i + .5 * (np.floor(j) % 2)) % 1 - .1, j % 1 - .5); s.paint(b.mask * ramp(.28, .40, b.u) * ramp(.95, .8, b.u) * ramp(.12, .0, np.abs(d - .52)) * ramp(.9, .5, light), 'soft', madder=.26 * red + .06, violet=.05)   # 鱗
    s.paint(b.mask * ramp(.022, .0, np.abs(b.u - .25 - .06 * b.v**2)) * ramp(.2, .6, np.abs(b.v)), 'soft', madder=.6); s.lift(s.blur(b.mask * light * ramp(.0, .6, s.noise(16)), 1), .5); u = s.ribbon(f([(70, 0), (110, -3), (158, 2)], [3, 13, 3]), wobble=1); s.paint(u.mask, red=.5, madder=.35)           # えら・背の照り・背びれ
    for sg in (-1, 1): e = T([(17, 25 * sg)])[0]; s.paint(s.mask(blob(r, *e, 7.5 * k, 9, .04), wobble=0), 'dab', over=True, orange=.4, madder=.35); s.paint(s.mask(blob(r, *e, 5. * k, 9, .03), wobble=0), 'dab', ink=1.6); s.lift(s.mask(blob(r, e[0] - 2 * k, e[1] - 2 * k, 1.5 * k), wobble=0), .95)


def scene(seed=1, Z=None):
    s = Sheet(1200, 800, seed, Z); r = s.r; deep = ramp(100, 900, s.x * .55 + s.y * .8 + 150 * s.noise(300))
    s.paint(1, 'wash', bloom=10, gran=.18, cerulean=.10 + .42 * deep, teal=.05 + .24 * deep * ramp(-1, 1.3, s.noise(200)), cobalt=.22 * deep * ramp(-.4, 1.6, s.noise(170)))
    net = np.minimum(np.abs(s.noise(120, 2)), np.abs(s.noise(140, 2))); s.lift(s.blur(ramp(.055, .0, net), 1.5) * ramp(-.4, 1.2, s.noise(220)) * deep, .5)                                                                  # 水面の光の網
    pads = [(1110, 60, 150), (930, 10, 96), (70, 770, 130)]; P = []
    for x, y, R in pads: t = np.linspace(.22, 6.06, 40) + r.uniform(0, 6.28); P.append(np.concatenate([[(x, y)], np.stack([x + np.cos(t) * R * (1 + .02 * np.sin(9 * t)), y + np.sin(t) * R * .94], 1)]))
    m = s.mask(*P); s.paint(s.shift(m, 18, 30) & ~m, 'wet', blur=5, cobalt=.28, ultra=.14); s.lift(m, .95); vein = np.zeros_like(s.x); rad = vein.copy()
    for x, y, R in pads: d = np.hypot(s.x - x, s.y - y) / R; on = d < 1.05; vein = np.where(on, ramp(.10, .0, np.abs(np.sin(np.arctan2(s.y - y, s.x - x) * 6.5))) * ramp(1, .2, d), vein); rad = np.where(on, d, rad)
    n = s.noise(60); s.paint(m, leaf=.5 + .1 * n, green=(.10 + .42 * rad + .10 * n).clip(0), sap=.2, teal=.12 * ramp(0, 1.5, n)); s.lift(m * vein, .5)
    fish(s, 330, 330, -.35, 1.05, .25, .75); fish(s, 905, 560, math.pi - .30, .86, 1.6, .7)
    return s
