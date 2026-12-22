"""朝もやの山と湖: 遠くほど淡く・青く・ぼかす"""
from shapes import *
from watercolor import *


def scene(seed=1, Z=None):
    s = Sheet(1200, 800, seed, Z); r = s.r; shore = 560
    glow = np.exp(-(((s.x - 780) / 420)**2 + ((s.y - 330) / 190)**2)); up = ramp(400, 40, s.y + 60 * s.noise(220))
    s.paint(1, 'wash', bloom=7, cerulean=.34 * up * ramp(-1.4, 1.4, s.noise(260)), cobalt=.16 * up, coral=.22 * glow, yellow=.20 * glow, violet=.05 * (1 - up))
    for y, h, z, c in ((400, 190, 300, .13), (455, 150, 230, .22), (510, 120, 170, .36)):            # 奥から手前へ
        m = s.mask(ridge(r, 1200, y, h, z, shore), wobble=1.2); mist = ramp(shore + 5, y - h * .4, s.y + 14 * s.noise(90)); v = s.noise(110)
        s.paint(m, hide=0, cobalt=c * mist * (1 + .3 * v), violet=c * .4 * mist, teal=c * .55 * mist * ramp(-1, 1.5, -v)); s.lift(s.blur((s.y > shore - 34) & (s.y < shore + 6), 14), .55)
    # 針葉樹: 左右の岸にだけ立てる
    x = np.concatenate([r.uniform(-10, 330, 34), r.uniform(930, 1210, 26)]); H = np.where(x < 600, 190 - x * .32, 40 + (x - 930) * .42) * r.uniform(.6, 1.1, len(x)); tr = []
    for a, h in zip(x, H.clip(26)):
        k = max(5, int(h / 9)); t = np.linspace(0, 1, k); w = h * .23 * t**.9 * r.uniform(.6, 1.2, k); y = shore + 12 - h * (1 - t); tr.append(np.concatenate([np.stack([a + w * np.where(np.arange(k) % 2, 1, .35), y], 1), np.stack([a - w * np.where(np.arange(k) % 2, .35, 1), y], 1)[::-1]]))
    m = s.mask(*tr, wobble=1.6, size=6); d = s.noise(60); s.paint(m, green=.62 + .2 * d, ultra=.36 - .14 * d, umber=.14)
    # 水面: 空と木を写し、横に拭き取る
    lake = s.y > shore + 8 + 2 * s.noise(80); i = np.clip((2 * (shore + 8) * s.Z - np.mgrid[0:s.h, 0:s.w][0]).astype(int), 0, s.h - 1); ref = m[i, np.arange(s.w)]
    s.paint(lake, 'wash', coarse=2, cobalt=.12 + .16 * ramp(600, 800, s.y), teal=.12 + .05 * s.noise(200), coral=.12 * glow[i, np.arange(s.w)]); s.paint(s.wobble(ref & lake, 5, 16), 'wet', blur=3, green=.34, ultra=.24)
    rip = s.strokes([[(a, b), (a + l, b + r.normal(0, 1.5))] for a, b, l in zip(r.uniform(-50, 1150, 30), shore + 14 + 226 * r.random(30)**1.6, r.uniform(40, 220, 30))], 2.2, 1, wobble=1.2); s.lift(s.blur(rip, .8) * ramp(-1.2, .8, s.noise(50)), .6)
    s.paint(s.strokes([[(a, b), (a + 7, b - 5), (a + 14, b)] for a, b in r.normal((610, 210), (90, 34), (5, 2))], 1.6, 1.4), 'dab', ink=.6)
    return s
