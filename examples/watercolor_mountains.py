"""朝の山と湖: 高さの格子に太陽を当て、尾根の日なたと日陰を1枚の影の形で塗り分ける。水面は上の絵をさかさに写す"""
from shapes import *
from watercolor import *
from space import *


def scene(seed=1, Z=None):
    s = Sheet(1200, 800, seed, Z); r = s.r; shore = 520; v = View(s, shore, eye=2, f=1., cx=600, sun=(-.80, -.12, .50)); up = ramp(shore, 60, s.y + 50 * s.noise(220))
    # 空: 山ぎわは暖かい紙の色、上へ行くほど青
    s.paint(1, 'wash', coral=.10 * (1 - up), yellow=.09 * (1 - up)); s.paint(up * ramp(-1.6, .9, s.noise((300, 70)) + .8 * up), 'wet', blur=8, gran=.3, cobalt=.34, cerulean=.22)
    # 奥の山なみ → 主峰。日なたは紙の白を残し、日陰は青紫で一度に
    far = v.land(v.peaks(((-.9, .5, .7), (-.35, .6, .62), (.25, .5, .66), (.85, .5, .9)), .55) * 520, (-2600, 2600), (2600, 5200)); m = far['mask']; a, = s.values(far['shade'], (.50,), 3, 60, m)
    s.lift(m, .8); s.paint(s.fade(m, ramp(shore - 90, shore, s.y), 20), cobalt=.17, violet=.07, coral=.03); s.paint(s.fade(a, ramp(shore - 110, shore - 20, s.y), 16), cobalt=.17, violet=.10)
    L = v.land(v.peaks(((.12, .55, 1.), (-.42, .45, .62), (.62, .40, .60)), .62) * 640, (-1500, 1500), (1100, 2700)); m = L['mask']; low = ramp(300, 500, s.y + 26 * s.noise(50)); a, b = s.values(L['shade'], (.46, .66), 2.5, 30, m)
    s.lift(m, .95); s.pencil(s.trace(m, keep=.5)); s.paint(m, ochre=.10 * low + .02, coral=.05, sap=.12 * low); s.paint(a, cobalt=.34 * (1 - .3 * low), violet=.18, umber=.08 + .10 * low, sap=.12 * low); s.paint(b, ragged=.2, ultra=.24, umber=.16); s.paint(m & ~a & (s.noise((14, 40)) + low > .9), ragged=.5, umber=.16, violet=.08)
    # 山すその森: 高さの違う木を並べ、もやで足元を消す
    def firs(x, base, h, wob=1.2):
        o = []
        for q, y0, k0 in zip(x, base, h):
            n = max(6, int(k0 / 7)); t = np.linspace(.02, 1, n); w = k0 * .19 * t**.85 * r.uniform(.55, 1.25, n); y = y0 - k0 * (1 - t); z = np.arange(n) % 2; o.append(np.concatenate([np.stack([q + w * np.where(z, 1, .30), y + 2 * z], 1), np.stack([q - w * np.where(z, .30, 1), y + 2 * (1 - z)], 1)[::-1]]))
        return s.mask(*o, wobble=wob, size=6)
    x = r.uniform(-10, 1210, 210); y0 = shore - 4 - 26 * np.abs((x - 640) / 600)**1.4; wood = firs(x, y0, r.uniform(20, 38, 210)) | ((s.y > np.interp(s.x, np.sort(x), y0[np.argsort(x)]) - 12) & (s.y < shore)); s.lift(wood, .7); s.paint(s.fade(wood, ramp(shore - 26, shore, s.y), 8), sap=.26, cobalt=.28, violet=.08); s.lift(s.blur((s.y > shore - 16) & (s.y < shore) & (s.noise((160, 8)) > -.4), 7), .45)
    # 手前の岸の針葉樹: いちばん暗い所。左に大きく、右に小さく
    x = np.concatenate([r.uniform(-20, 270, 15), r.uniform(1000, 1220, 9)]); left = x < 600; H = np.where(left, 330 - x * .75, 60 + (x - 1000) * .55) * r.uniform(.62, 1.08, len(x)); base = np.where(left, 536 - .05 * x, 520 + .05 * (x - 1000)); near = firs(x, base, H, 1.6); bank = s.mask([(-20, 512), (150, 516), (310, 524), (392, 532), (250, 552), (-20, 566)], [(930, 526), (1050, 516), (1220, 508), (1220, 548), (1080, 538)], wobble=3, size=16)
    s.lift(near | bank, .85); lit = s.shift(near, -7, 0) & near; s.paint(near, sap=.44, green=.22, ochre=.14, umber=.10); s.paint(near & (s.shift(~near, 9, 3) < .5), ragged=.3, ultra=.46, umber=.40, green=.18); s.paint(bank, layers=2, ochre=.26, umber=.26, sap=.20); s.paint(bank & (s.y > 524 + 6 * s.noise(40)), umber=.36, ultra=.24)
    # 水面: さかさの絵を写し、青を薄くかけ、風の筋を引っかく
    lake = (s.y > shore) & ~bank & ~near; s.lift(lake, 1.); s.reflect(shore, lake, .72); s.paint(lake, 'wash', coarse=2, gran=.2, cobalt=.05 + .20 * ramp(560, 800, s.y), teal=.08, umber=.03)
    rip = s.strokes([[(a, b), (a + l, b + r.normal(0, 1.2))] for a, b, l in zip(r.uniform(150, 1150, 26), shore + 10 + 250 * r.random(26)**1.5, r.uniform(50, 260, 26))], 2., .8, wobble=1); s.lift(rip * ramp(-1, .8, s.noise(40)) * lake, .6)
    s.paint(s.mask(*[blob(r, a, b, q, 8, .15, .42) for a, b, q in ((352, 556, 17), (386, 566, 9), (300, 574, 24))], wobble=1.2), over=True, umber=.75, ultra=.60); s.paint(s.strokes([[(a, b), (a + 8, b - 5), (a + 16, b)] for a, b in r.normal((330, 130), (34, 16), (3, 2))], 1.6, 1.3), 'dab', ink=.6)
    return s.margin(22)
