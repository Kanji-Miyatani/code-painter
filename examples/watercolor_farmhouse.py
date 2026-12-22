"""丘の家: カメラと太陽を1つ決め、家・道・柵・影の形をそこから割り出す。白い壁を、いちばん暗い木立で挟む"""
from shapes import *
from watercolor import *
from space import *


def scene(seed=1, Z=None):
    s = Sheet(1200, 800, seed, Z); r = s.r; hz = 430; v = View(s, hz, eye=2.1, f=1.1, cx=520, sun=(-.72, -.30, .62)); near = ramp(hz, 800, s.y)
    F, hs = v.house(5.2, 33, 9.5, 6, 3.1, rot=-.62, roof=.62); G, _ = v.house(-1.9, 37.5, 4.6, 4, 2.2, rot=-.62, roof=.5); H = s.mask(*[f['P'] for f in F + G], wobble=.6)
    road = s.mask(v.road([(-2.6, 2.5), (-1.2, 6), (.9, 11), (1.9, 17), (1.9, 23), (3.6, 28.6)], (2.5, 2.5, 2.3, 2.0, 1.3)), wobble=2.5, size=40) & ~H
    hill = s.mask(ridge(r, 1200, hz + 4, 92, 380, hz + 14)); hill2 = s.mask(ridge(r, 1200, hz + 4, 44, 210, hz + 14))
    back = [crown(r, x, y, w, h, n) for x, y, w, h, n in ((640, 300, 250, 230, 22), (870, 275, 270, 270, 24), (1050, 345, 210, 165, 16))]; T, t = s.lumps(sum(back, []), size=10); T |= s.mask([(560, 400), (1120, 400), (1140, 446), (540, 446)], wobble=5, size=18)
    B = crown(r, 205, 235, 390, 330, 34, .17); K, k = s.lumps(B, size=11); bough, e = s.branch(limbs(r, 215, 622, B, 34)); ground = v.ground & ~H
    # 鉛筆の当たり
    s.pencil(s.trace(s.parts([dict(P=f['P'], a=f['P'][0], b=f['P'][2]) for f in G + F], gap=0), keep=.95, over=.2) + s.trace(road, keep=.7) + s.trace(hill, keep=.4) + s.trace(K, keep=.2))
    # 空: 雲の頭は紙の白。青は雲の間へ、下ほど暖かく薄く
    cl = [(x + a * w, y - b * w * .34, w * q, w * q * .62, 0) for x, y, w in ((470, 170, 190), (820, 105, 230), (1130, 215, 150), (330, 300, 120)) for a, b, q in zip(r.normal(0, .75, 11), r.uniform(-.2, 1, 11), r.uniform(.22, .48, 11))]; C, c = s.lumps(cl, rough=.35, size=26, light=(-.4, -.8, .3))
    s.paint(1, 'wash', inside=~H, ochre=.05, coral=.07 * ramp(100, hz, s.y)); s.paint(s.fade((s.y < hz) & ~C, ramp(150, 400, s.y) + .4 * ramp(0, 1, s.noise(90)), 20) * ramp(hz + 30, 60, s.y), 'wet', blur=3, gran=.25, inside=~H, cerulean=.42, cobalt=.36); s.paint(C * ramp(.50, .95, c), 'wet', blur=9, inside=~H, grey=.30, violet=.12, ochre=.05)
    # 遠景: 青く、2段だけ
    s.paint(s.fade(hill, ramp(hz - 40, hz + 10, s.y), 16), inside=~H, cobalt=.30, violet=.14, umber=.05); s.paint(s.fade(hill2, ramp(hz - 24, hz + 12, s.y), 12), inside=~H, cobalt=.24, sap=.20, violet=.08)
    # 野原と道: 手前ほど濃く。道は紙に近い色のまま、わだちだけ
    s.paint(ground & ~road, gran=.22, yellow=.10, ochre=.20 + .14 * near, sap=.22 + .30 * near, sienna=.05 * near); s.paint(road, ochre=.12, coral=.05, violet=.06 * near)
    tuft = (s.noise((70, 8), 4, .6) + .8 * near > 1.15) & ground & ~road; s.paint(tuft, ragged=.4, sap=.26 + .2 * near, sienna=.10, green=.08); rut = s.mask(v.road([(-3.2, 2.5), (-1.8, 6), (.35, 11), (1.4, 17), (1.5, 23)], .35), v.road([(-1.9, 2.5), (-.5, 6), (1.5, 11), (2.4, 17), (2.3, 23)], .35), wobble=2); s.paint(rut & road, 'dry', skip=.45, flow=-.9, umber=.30, violet=.12)
    # 奥の木立: 光・中・影の3つの形にまとめ、壁と屋根の後ろを最も暗くする
    a, b = s.values(t, (.40, .62), 4, 70, T); s.lift(T & ~H, .9); s.paint(T & ~H, ragged=.35, sap=.34, yellow=.10, sienna=.10, cobalt=.06); s.paint(a & ~H, sap=.34, green=.18, umber=.10); s.paint(b & ~H, ragged=.2, ultra=.42, umber=.34, green=.14)
    # 家: 日なたの壁は塗らない。陰の壁は地面の照り返しで下が少し暖かい
    for f in G + F:
        m = s.mask(f['P'], wobble=.6); d = f['shade']; s.lift(m, 1.)
        if f['name'] == 'roof': s.paint(m, coral=.34 + .2 * d, sienna=.22 + .5 * d, ragged=.25); s.paint(m, 'dry', skip=.55, flow=.12, sienna=.4, violet=.14)
        elif d > .6: s.paint(m, cobalt=.34, violet=.20, sienna=.06 + .14 * ramp(380, 480, s.y))
        else: s.paint(m & (s.noise((60, 20)) > .7), 'wet', blur=2, inside=m, ochre=.10)
    W = [f for f in F if f['name'] == 'wall'][0]['at']; Q = [f for f in F if f['name'] == 'gable'][0]['at']; w = [f for f in G if f['name'] == 'wall'][0]['at']
    s.paint(s.mask(W(0, .91, 1, 1), W(.10, .74, .24, .80), W(.70, .74, .84, .80), w(0, .89, 1, 1), wobble=.5), 'dab', cobalt=.42, violet=.32, umber=.10); s.paint(s.mask(W(.11, .36, .23, .74), W(.44, 0, .57, .74), W(.71, .36, .83, .74), Q(.38, .38, .60, .76), w(.35, 0, .62, .72), wobble=.5), 'dab', ultra=.65, umber=.85)
    s.lift(s.strokes([W(.17, .36, .17, .74)[1:3], W(.11, .55, .23, .55)[:2], W(.77, .36, .77, .74)[1:3], W(.71, .55, .83, .55)[:2]], 1.8, 1.8), .9)
    # 影: すべて同じ太陽から。くっきりと一度で
    sh = (s.mask(hs, wobble=2) | v.shade(-3.3, 14.4, 4.6, 6.2) | v.shade(-8.2, 5.4, 7, 6.5)) & ground; s.paint(sh & ~road, ragged=.3, ultra=.26, sap=.36, umber=.16); s.paint(sh & road, cobalt=.28, violet=.26, sienna=.08); s.paint(s.shift(H, 0, 5) & ground & ~road, 'dab', sap=.5, umber=.4)
    # 手前の木: 枝を先に、葉は光の側に黄、影の側に青
    s.lift(bough, .9); s.paint(bough, sienna=.16, umber=.24 + .5 * e, ultra=.34 * e); a, b = s.values(k, (.42, .64), 4, 60, K); s.paint(K, over=True, gran=.2, ragged=.35, yellow=.24, sap=.30, sienna=.04); s.paint(K & (s.noise(34) + .8 * k > .55), gran=.2, sap=.16, yellow=.06); s.paint(a, sap=.42, green=.20, umber=.06); s.paint(b, ragged=.2, ultra=.40, umber=.32, green=.16)
    s.paint(s.dabs(s.within(K * ramp(.3, .6, k) * ramp(.8, .6, k), 70), 4, .5), 'dab', sap=.5, umber=.16)
    # 仕上げ: 柵(3.2mおき)、草、鳥
    ps = [(5.0 + .62 * i, 8.0 + 3.2 * i) for i in range(8)]; s.paint(s.strokes([v.lay([(x, y, 0), (x + r.normal(0, .03), y, 1.15)]) for x, y in ps[1:]], 5, 4, wobble=.8) | s.strokes([[tuple(v(*ps[i + j], q)) for j in (0, 1)] for i in range(1, 7) for q in (.5, .98)], 2.6, 2.2), 'dab', umber=.7, ultra=.3)
    g = lambda n, x, w, y0, y1, h: [smooth([(a, y), (a + r.normal(0, 6), y - k * .6), (a + r.normal(6, 9), y - k)]) for a, y, k in zip(r.normal(x, w, n), r.uniform(y0, y1, n), r.uniform(*h, n))]
    s.paint(s.strokes(g(60, 1010, 130, 730, 800, (24, 66)) + g(34, 215, 60, 610, 640, (12, 30)), 2.6, .8), 'dab', umber=.4, sap=.6); s.scrape(g(26, 1010, 130, 730, 795, (20, 50)), 2., .9); s.paint(s.strokes([[(a, c), (a + 8, c - 5), (a + 16, c + 1)] for a, c in r.normal((620, 95), (50, 22), (3, 2))], 1.8, 1.4), 'dab', ink=.6)
    return s.margin(24)
