"""柿: 輪郭だけから丸みの陰をつくり、塗り重ね・拭き取り・くっきりした落ち影で見せる"""
from shapes import *
from watercolor import *


def scene(seed=1, Z=None):
    s = Sheet(1000, 800, seed, Z); r = s.r; fruit = [(610, 400, 150), (380, 470, 165), (700, 560, 128)]
    f = s.parts([dict(P=blob(r, x, y, R, 9, .035, .86), a=(x, y - R * .8), b=(x, y + R * .8)) for x, y, R in fruit], gap=3); sh = s.form(f, depth=.9); n = s.noise(120)
    s.pencil(s.trace(f, keep=.85, piece=(120, 320)))
    # 背景は、果実の光の側だけに筆を止めた跡を残して置く。落ち影は輪郭をはっきり（右下へ）
    bg = s.mask(blob(r, 400, 330, 330, 13, .16, .66), wobble=5, size=30); s.paint(s.fade(bg, ramp(-.2, .8, s.noise(150)), 30), layers=3, ragged=.8, dirn=-.5, cobalt=.13, umber=.08, sap=.08); s.lift(f.mask, .95)
    cast = s.mask(*[blob(r, x + R * .55, y + R * .74, R, 12, .05, .34) for x, y, R in fruit], wobble=3) & ~f.mask; s.paint(cast, layers=2, dirn=.1, cobalt=.26, violet=.18, sienna=.20)
    # 果実: 黄→橙→赤を一度に濡らして混ぜ、影は形の中だけでぼかし、照りは拭き取る
    w = f.mask
    s.paint(w, steps=260, evap=.004, yellow=.5 * (1 - sh), orange=.52 + .25 * sh + .1 * n, red=.5 * ramp(.3, 1., sh)); s.paint(w * ramp(.42, .95, sh + .10 * s.noise(60)), 'wet', blur=2, inside=w, red=.26, madder=.20, violet=.14)
    s.paint(w & (sh + .16 * s.noise(70) > .62), layers=2, red=.16, madder=.14, green=.06); s.blot(w * ramp(.42, .10, sh), .55, 13); s.lift(s.blur(s.mask(*[blob(r, x - R * .36, y - R * .40, R * .16, 10, .10, .5) for x, y, R in fruit], wobble=2), 1.6), .85)
    s.paint(f.mask & s.dabs(s.within(f.mask, 90), 1.5, .5), 'dab', sienna=.35)
    # へたと軸
    cal = [leaf(r, x, y - R * .66, R * r.uniform(.44, .58), a + r.normal(0, .12), .78, .05) for x, y, R in fruit for a in (-.15, .75, 2.4, 3.3)]
    for p in cal: p['P'][:, 1] = p['a'][1] + (p['P'][:, 1] - p['a'][1]) * .62
    c = s.parts(cal, gap=1.5); s.lift(c.mask, .85); s.paint(c.mask, sap=.55 + .2 * c.u, green=.30 * c.pick(r.uniform(.3, 1.3, c.n)), sienna=.35 * ramp(.6, 1, c.u)); s.paint(c.mask & (np.abs(c.v) < .025), 'dab', umber=.4); s.paint(s.under(c, 7) * c.mask, umber=.3, green=.2)
    b, e = s.branch([([(x, y - R * .64), (x + R * .06, y - R * .85), (x + R * .16, y - R * 1.02)], 13, 10) for x, y, R in fruit]); s.lift(b, .9); s.paint(b, umber=.45 + .5 * e, sienna=.3)
    return s
