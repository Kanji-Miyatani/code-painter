"""夏の海辺、丘の上の灯台。空と海は淡く、灯台の白を残して影だけを青と紫で。手前の岩は濃く、奥ほど淡く"""
from shapes import *
from watercolor import *
from space import *


def scene(seed=1, Z=None):
    s = Sheet(1200, 800, seed, Z); r = s.r; hz = 400
    v = View(s, hz, eye=1.6, f=1.1, cx=600, sun=(-.72, -.30, .62)); near = ramp(hz, 800, s.y)
    # 丘と灯台（高さ20m、丘の上）。灯台の上に、ランプ室と屋根
    L = v.mound(16, 125, 46, 9, rough=.10); X0, Y0, H = 16., 115., 20.
    g = L['z'](X0, Y0); bx, by = L['at'](X0, Y0); tx, ty = L['at'](X0, Y0, H)
    T = Lathe(s, bx, by, v.px(Y0, H), np.linspace(.12, .2, 8), tilt=v.tilt(Y0, g, g + H), light=v.light)
    G = Lathe(s, tx, ty, v.px(Y0, 3.2), [.5, .5, .5, .5], tilt=v.tilt(Y0, g + H, g + H + 3.2), light=v.light)
    R = Lathe(s, G.x, G.base - G.h, v.px(Y0, 1.6), [0., .55, .8, 1.], tilt=v.tilt(Y0, g + H + 3.2, g + H + 4.8), light=v.light)
    m = L['mask']; water = v.ground & ~m
    rocks = s.mask(*[blob(r, x, y, R_, rough=.14, flat=.55) for x, y, R_ in ((150, 735, 85), (330, 782, 110), (30, 770, 60))])
    cs = s.cast(np.asarray(T))                                    # 灯台の影。物を塗る前に置く
    cr = s.cast(rocks, dx=.5)
    # 空: 上は濃く、地平線は淡く。雲の頭は紙の白、雲の底だけ灰色
    sky = (s.y < hz)
    cl = [(x + a * w, y - b * w * .3, w * q, w * q * .55, 0) for x, y, w in ((230, 150, 170), (560, 90, 210), (980, 170, 150)) for a, b, q in zip(r.normal(0, .6, 8), r.uniform(-.2, 1, 8), r.uniform(.3, .5, 8))]
    C, c = s.lumps(cl, rough=.35, size=26, light=(-.4, -.8, .3))
    s.paint(sky & ~C, 'wash', cerulean=.10 + .34 * ramp(hz, 0, s.y), cobalt=.06 + .12 * ramp(hz, 0, s.y), ochre=.04)
    s.paint(C * ramp(.5, .95, c), 'wet', blur=8, grey=.22, violet=.10)
    # 海: 手前ほど濃く、沖は淡い。日の道の白い筋は引っかき
    s.paint(water, 'wash', cerulean=.12 + .18 * near, cobalt=.06 + .16 * near, gran=.12)
    s.paint(water & (s.noise((120, 6), 3, .6) + .9 * near > 1.05), 'dry', skip=.4, flow=0, cobalt=.14)
    s.scrape([[(a, c_), (a + w_, c_ + r.normal(0, 1))] for a, c_, w_ in zip(r.uniform(300, 520, 46), r.uniform(430, 760, 46), r.uniform(18, 60, 46))], 1.6, .8)
    # 丘: 日なたは黄土と黄緑、陰は青と茶
    mid, dark = s.values(L['shade'], (.46, .66), 3, 30, m)
    s.paint(m, gran=.22, yellow=.12, ochre=.18 + .12 * near, sap=.26)
    s.paint(mid & m, ragged=.3, sap=.18, umber=.10)
    s.paint(dark & m, ragged=.25, ultra=.26, umber=.24, green=.10)
    # 灯台の影を丘へ落とす（淡く、輪郭は保つ）
    s.paint(cs * m, layers=2, cobalt=.22, violet=.16, sienna=.06)
    # 岩: 手前で最も濃い。影は青紫
    s.paint(cr * ~rocks, layers=2, ultra=.22, sienna=.08)
    rsh = s.form(rocks)
    s.paint(rocks, over=True, sienna=.05 + .06 * (1 - rsh), umber=.06, ultra=.08 + .30 * rsh, violet=.08 * rsh)
    s.pencil(s.trace(rocks, keep=.5))
    # 灯台: 白を残し、陰だけ。赤い帯2本。窓と扉。屋根は濃い灰茶
    s.pencil(s.trace(T, keep=.85))
    dk = ramp(.42, .72, T.shade)                                   # 太陽の側は白を残し、右の陰だけ青紫
    s.paint(T, 'wet', blur=2, inside=np.asarray(T), cerulean=.02 + .50 * dk, violet=.26 * dk, sienna=.03 + .05 * dk)
    s.paint(T.band(.52, .64), over=True, madder=.20, red=.42 + .26 * T.shade, sienna=.04)
    s.paint(T.band(.22, .30), over=True, madder=.20, red=.42 + .26 * T.shade, sienna=.04)
    s.paint(T.patch(-.12, .72, .12, .82), over=True, ultra=.70, umber=.20)
    s.paint(T.patch(-.20, 0, .20, .14), over=True, umber=.50, ultra=.24)
    s.paint(G, over=True, yellow=.48, orange=.12, cerulean=.10 * G.shade)
    s.paint(R, over=True, grey=.22, umber=.26 + .30 * R.shade, violet=.10 * R.shade)
    s.lift(s.mask(G.ring(.5, .95)), .9)
    return s.margin(22)
