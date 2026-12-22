"""夏の海辺、岬の丘に立つ白い灯台。白い塔を濃い青空で挟み、入道雲は光の側へ逃がす"""
from shapes import *
from watercolor import *
from space import *


def scene(seed=1, Z=None):
    s = Sheet(1200, 820, seed, Z); r = s.r; hz = 520; v = View(s, hz, eye=8, f=1.1, cx=560, sun=(-.80, -.14, .58)); near = ramp(hz, 820, s.y)
    TX, TY = 21, 92; hill = v.mound(22, 100, 48, 15.5); M = hill['mask']; g = float(hill['z'](TX, TY)); at = hill['at']
    # 灯台: 胴・回廊・灯室・屋根を、同じ奥行きと高さから積む
    def drum(z, h, shape): x, y = v(TX, TY, z); return Lathe(s, x, y, v.px(TY, h), [a / h for a in shape], tilt=v.tilt(TY, z, z + h), light=v.light, wobble=.4)
    shaft = drum(g - .4, 18.4, (1.75, 1.85, 2.0, 2.25, 2.7)); gal = drum(g + 17.6, .9, (2.75, 2.75, 2.2)); room = drum(g + 18.5, 2.7, (1.45, 1.45, 1.45)); cap = drum(g + 21.1, 1.9, (.12, .8, 1.35, 1.75)); tip = v.lay([(TX, TY, g + 22.8), (TX, TY, g + 24.)])
    rail = [v.lay([(TX + 2.7 * np.sin(a), TY - 2.7 * np.cos(a), g + 18.4 + q) for a in np.linspace(-1.5, 1.5, 13)]) for q in (.55, 1.1)]
    HX, HY = 12.6, 86.5; hz0 = float(hill['z'](HX, HY)) - .3; F, _ = v.house(HX, HY, 7.5, 5, 2.9, rot=.32, roof=.55, z=hz0); HS = s.mask(*[f['P'] for f in F], wobble=.5); TW = shaft.mask | gal.mask | room.mask | cap.mask; W = HS | TW
    # 影は光の筋が丘に当たる点まで追う
    def foot(X, Y, z):
        for q in np.linspace(0, 45, 180):
            if z - q * .58 <= hill['z'](X + .80 * q, Y + .14 * q): break
        return at(X + .80 * q, Y + .14 * q)
    tsh = s.mask([foot(TX, TY + 2.1, g + q) for q in range(0, 23, 2)] + [foot(TX, TY - 2.1, g + q) for q in range(22, -1, -2)], wobble=1.5) & M
    co, si = np.cos(.32), np.sin(.32); hsh = s.mask(*[[foot(HX + x * co - y * si, HY + x * si + y * co, hz0 + z) for x, y, z in L] for L in (((3.7, -2.5, 0), (3.7, -2.5, 2.9), (3.7, 0, 5.6), (3.7, 2.5, 2.9), (3.7, 2.5, 0)), ((-3.7, -2.5, 0), (3.7, -2.5, 0), (3.7, -2.5, 2.9), (-3.7, -2.5, 2.9)))], wobble=1) & M
    # 丘の道・浜・波打ちぎわ・手前の砂丘
    P = smooth([(2, 52.5), (11, 58), (21, 65), (24.5, 73), (17.5, 80), (20, 89)]); d = np.gradient(P, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1) / np.hypot(*d.T)[:, None] * np.linspace(1.35, .75, len(P))[:, None]; path = s.mask([at(*p) for p in P + n] + [at(*p) for p in (P - n)[::-1]], wobble=1.2) & M & ~W
    line = smooth([(-9, 96), (-10.5, 80), (-13, 62), (-13.4, 50), (-14, 41), (-17, 31)]); shore = lambda k: v.lay([(x + k * (1 + .35 * np.sin(y * .21 + 2 * k)), y, 0) for x, y in line])
    sea = (s.y > hz) & s.mask([(0, hz), (620, hz)] + shore(0) + [(-40, 860)], wobble=2, size=50) & ~M; dune = s.mask(smooth([(380, 830), (520, 786), (700, 752), (900, 700), (1060, 676), (1230, 640)]).tolist() + [(1230, 850), (380, 850)], wobble=5, size=30); sand = (s.y > hz) & ~sea & ~M & ~dune
    s.pencil(s.trace(s.parts([dict(P=f['P'], a=f['P'][0], b=f['P'][2]) for f in F], gap=0), keep=.9, over=.2) + s.trace(shaft, keep=.95) + s.trace(gal, keep=.8) + s.trace(cap, keep=.9) + s.trace(M, keep=.4) + s.trace(path, keep=.4))
    # 空と入道雲: 頭は紙の白、底は平ら。青は塔の後ろで最も濃く
    cl = crown(r, 300, 305, 430, 330, 40) + crown(r, 110, 405, 330, 170, 22) + crown(r, 520, 440, 300, 110, 16); C, c = s.lumps(cl, rough=.22, size=26, light=(-.6, -.7, .4)); C = s.tidy(C & (s.y < 494 + 6 * s.noise(80)), 900, None)
    s.paint(ramp(hz + 10, 40, s.y) * (s.y < hz + 2), 'wash', inside=~C & ~W, cerulean=.34, cobalt=.16); s.paint(s.fade((s.y < hz) & ~C, ramp(250, 470, s.y) + .3 * ramp(.3, 1.2, s.noise(120)), 24) * ramp(330, 1000, s.x + 200 * ramp(300, 0, s.y)), 'wet', blur=3, gran=.2, inside=~W & ~C, cobalt=.52, cerulean=.24, umber=.04)
    a, b = s.values(c, (.44, .68), 5, 90, C); s.paint(C * ramp(380, 480, s.y), 'wet', blur=10, coral=.08, ochre=.06); s.paint(a & ~W, 'wet', blur=4, inside=C, cobalt=.16, violet=.08, grey=.06); s.paint(s.fade(b & ~W, ramp(300, 470, s.y), 14), layers=2, inside=C, cobalt=.14, violet=.10, grey=.08)
    # 海: 水平線は濃く、浅瀬は緑、波がしらは紙の白
    foam = np.zeros_like(sea)
    for k, w in ((-1.4, .7), (-5.2, .8), (-10.5, .7)): foam |= s.mask(shore(k) + shore(k - w * 1.6)[::-1], wobble=2.5, size=16) & (s.noise((60, 14)) > -.7 + .25 * abs(k) / 5)
    glint = s.noise((60, 5)) > 1.35 + .5 * near; deep = ramp(700, hz, s.y + .25 * (s.x - 150)); wet = sea & ~foam & ~glint
    s.paint(s.mask(ridge(r, 330, hz + 1, 22, 120, hz + 2)) & (s.y < hz), cobalt=.30, violet=.12); s.paint(wet, layers=2, dirn=0, gran=.2, teal=.20 + .1 * deep, cerulean=.24, cobalt=.12 + .55 * deep, umber=.05 * deep)
    s.paint(wet & (s.noise((90, 7)) + .5 * deep > .9), ragged=.3, cobalt=.34, teal=.16); s.paint(s.shift(foam, 2, 6) & wet, 'wet', blur=1.5, inside=sea, teal=.22, cobalt=.12)
    # 砂浜: 波ぎわだけ湿って濃い
    damp = s.mask(shore(-.4) + shore(1.9)[::-1], wobble=3, size=40) & sand; s.paint(sand, gran=.3, ochre=.20, coral=.06, yellow=.05); s.paint(damp, 'wet', blur=2, inside=sand, sienna=.20, violet=.16, ochre=.1); s.paint(sand & (s.noise((90, 9)) + .6 * near > 1.2), 'dry', skip=.5, sienna=.18, violet=.12)
    # 丘: 日なた → 中 → 影。右の斜面を大きく陰に沈め、塔の白を支える
    G = M & ~path & ~W; q = hill['shade'] + .05 * s.noise((60, 26)) + .22 * ramp(780, 1200, s.x + .7 * (s.y - 430) + 40 * s.noise((120, 50))); a, b = s.values(q, tuple(np.quantile(q[M], (.58, .84))), 4, 120, M)
    s.lift(M & ~W, .95); s.paint(G, gran=.2, ragged=.15, yellow=.24, sap=.30, leaf=.06, into=dict(m=G & (s.noise(80) > .9), at=.35, yellow=.22, ochre=.08)); s.paint(a & G, sap=.36, green=.14, cobalt=.05, umber=.04); s.paint(b & G, ragged=.2, sap=.24, ultra=.22, umber=.12)
    s.paint(G & (s.noise((34, 9)) > 1.35), ragged=.4, sap=.30, umber=.08); s.paint(path, ochre=.15, coral=.05); s.paint(path & ~s.shift(path, -3, 3), 'dab', violet=.2, sienna=.22); s.paint((tsh | hsh) & G, sap=.32, ultra=.36, umber=.16); s.paint((tsh | hsh) & path, violet=.28, cobalt=.24)
    # 低い茂み: 奥ほど小さく。影は右へ
    for X, Y, w, h in ((-9, 88, 9, 2.4), (3, 82, 5, 1.8), (31, 84, 8, 2.6), (36, 74, 9, 3), (8, 68, 5, 1.7), (30, 62, 6, 2.2)):
        x, y = at(X, Y); w, h = v.px(Y, w), v.px(Y, h); s.paint(s.mask(blob(r, x + .3 * w, y + 2, .62 * w, flat=.2)) & G, sap=.3, ultra=.3, umber=.12); K, k = s.lumps(crown(r, x, y - h * .5, w, h, 11), rough=.4, size=8, light=v.light); K &= ~W; a, b = s.values(k, (.36, .58), 3, 20, K)
        s.paint(K, over=True, ragged=.25, yellow=.20, sap=.42, green=.05); s.paint(a, sap=.36, green=.2, umber=.08); s.paint(b, ultra=.36, umber=.28, green=.14)
    # 岬の先の岩と砕ける波
    R, k = s.lumps(crown(r, 262, 618, 190, 66, 12) + crown(r, 160, 642, 80, 32, 5) + crown(r, 385, 648, 100, 40, 6), rough=.3, size=14, light=v.light); R = s.tidy(R, 300, None); a, b = s.values(k, (.40, .58), 3, 24, R); s.paint(R, over=True, sienna=.12, ochre=.14, grey=.12); s.paint(a, sienna=.18, ultra=.22, grey=.12); s.paint(b, umber=.55, ultra=.5)
    s.lift(s.fade(s.mask(blob(r, 165, 662, 74, flat=.12, rough=.3), blob(r, 285, 656, 115, flat=.08, rough=.3)), ramp(.2, 1., s.noise((26, 10))), 3), .85)
    # 塔: 光の側は紙のまま、影の側に空の青。回廊の下をいちばん暗く
    s.lift(TW, 1.); t = shaft.shade; s.paint(shaft.mask * ramp(.30, .85, t), 'soft', cobalt=.46, violet=.22, grey=.10); s.paint(shaft.mask & (t > .66), cobalt=.16, violet=.12, sienna=.06); s.paint(shaft.band(.93, .985), 'dab', cobalt=.34, violet=.16, umber=.14); s.paint(gal.mask * (.25 + .75 * gal.shade), 'dab', cobalt=.34, violet=.2)
    s.paint(room, over=True, teal=.35, ultra=.40 + .3 * room.shade, umber=.45); s.lift(room.patch(-.62, .08, -.30, .92), .85); s.paint(cap, over=True, coral=.55, red=.30, madder=.55 * cap.shade, umber=.35 * cap.shade); s.paint(s.strokes([tip], 3, 1.4) | s.strokes(rail + [[a, b] for a, b in zip(v.lay([(TX + 2.7 * np.sin(i), TY - 2.7 * np.cos(i), g + 18.4) for i in np.linspace(-1.5, 1.5, 9)]), v.lay([(TX + 2.7 * np.sin(i), TY - 2.7 * np.cos(i), g + 19.5) for i in np.linspace(-1.5, 1.5, 9)]))], 1.5, 1.5, wobble=.3), 'dab', umber=.6, ultra=.5)
    s.paint(shaft.patch(-.25, .70, .02, .77) | shaft.patch(-.25, .40, .0, .465) | shaft.patch(-.28, .0, .06, .125), 'dab', ultra=.6, umber=.75)
    # 家（塔より手前）
    for f in F:
        m = s.mask(f['P'], wobble=.5); d = f['shade']; s.lift(m, 1.); s.paint(m, **(dict(coral=.40 + .1 * d, sienna=.30 + .4 * d) if f['name'] == 'roof' else dict(cobalt=.40 * (d > .5), violet=.20 * (d > .5), ochre=.05)))
    w = [f for f in F if f['name'] != 'roof']; s.paint(s.mask(*[f['at'](*z) for f in w for z in (((.14, .34, .30, .70), (.44, 0, .58, .74), (.72, .34, .88, .70)) if f['name'] == 'wall' else ((.36, .36, .62, .74),))], wobble=.4), 'dab', ultra=.55, umber=.7)
    s.paint(s.dabs(s.within(s.shift(W, 0, 5) & G, 60), 5, .5), 'dab', sap=.5, umber=.2)
    # 手前の砂丘: 草と浜昼顔。濃く暖かく、大きな筆で
    s.paint(dune, over=True, ragged=.3, ochre=.12, sap=.34 + .3 * near, sienna=.08, into=dict(m=dune & (s.noise(60) > .5), at=.35, yellow=.3)); s.paint(dune & (s.noise((80, 26)) + ramp(720, 830, s.y) > .7), ragged=.4, sap=.42, ultra=.18, umber=.20)
    gr = lambda n, x, w, h: [smooth([(a, y), (a + r.normal(4, 6), y - k * .6), (a + r.normal(k * .3, 10), y - k)]) for a, k in zip(r.uniform(x - w, x + w, n), r.uniform(*h, n)) for y in [np.interp(a, (380, 700, 1060, 1230), (840, 775, 712, 680)) + r.uniform(0, 90)]]
    s.paint(s.strokes(gr(130, 900, 320, (30, 84)), 3.4, .8), 'dab', sap=.56, green=.1, umber=.10); s.paint(s.strokes(gr(60, 1040, 170, (50, 120)), 4, .8), 'dab', sap=.6, ultra=.26, umber=.22); s.scrape(gr(40, 960, 250, (30, 80)), 2.2, .9)
    for x, y, R, fc in ((806, 770, 25, (-.3, -.5, 1)), (858, 752, 19, (.5, -.5, .8)), (744, 788, 21, (-.6, -.6, .7)), (1022, 742, 27, (-.2, -.5, 1)), (1082, 764, 20, (.5, -.4, .9))):
        p, k = trumpet(r, x, y, R, fc); f = s.parts(p, gap=.8); star = 1 - .8 * ramp(.5, 1, np.abs(f.v) / (.73 * f.u + .02)); s.paint(f, over=True, rose=.55 * ramp(.2, .9, f.u) * star, coral=.12 * f.u * star); s.paint(s.dabs([k['base']], 3.5), 'dab', yellow=.5, ochre=.2)
    for x, y, k in ((640, 235, 1.), (700, 190, .8), (586, 292, .62)): s.paint(s.strokes([smooth([(x - 22 * k, y - 3 * k), (x - 10 * k, y - 9 * k), (x, y), (x + 12 * k, y - 11 * k), (x + 25 * k, y - 8 * k)])], 2.4 * k, 1, swell=1), 'dab', grey=.7, ink=.2)
    # 道を上る人: 白い服と麦わら帽子。塔の大きさの物差し
    X, Y = 20.4, 64.6; x, y = at(X, Y); h = v.px(Y, 1.65); s.paint(s.mask([(x + 2, y - 2), (x + h * .9, y - 1), (x + h * .9, y + 2), (x + 2, y + 3)], wobble=.6), 'dab', violet=.35, sap=.2)
    bd = s.mask([(x - h * .11, y - h * .80), (x + h * .10, y - h * .80), (x + h * .22, y - h * .2), (x - h * .2, y - h * .2)], wobble=.4); s.paint(s.strokes([[(x - h * .06, y - h * .25), (x - h * .08, y)], [(x + h * .06, y - h * .25), (x + h * .1, y - h * .02)]], 3, 2.4), 'dab', over=True, sienna=.5); s.lift(bd, 1.); s.paint(bd * ramp(x - h * .05, x + h * .15, s.x), 'dab', cobalt=.4, violet=.2); s.paint(s.mask(blob(r, x, y - h * .9, h * .085)), 'dab', over=True, umber=.7, sienna=.3); s.paint(s.mask(blob(r, x, y - h * .96, h * .19, flat=.32)), 'dab', over=True, ochre=.6, yellow=.2)
    return s.margin(24)
