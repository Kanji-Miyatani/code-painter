"""油絵・静物: 青い花瓶のひまわり3輪。花は暗い壁に、花瓶は明るい卓に当てて、明暗を上下で入れ替える"""
from oil import *
from shapes import *


def own(f, p, s):
    """部品 p の番号（中ほどの点で最も多い ids）"""
    m = np.array([np.add(p['a'], np.subtract(p['b'], p['a']) * e) for e in np.linspace(.4, .95, 12)]) * s.Z; m = m.astype(int); v = f.ids[np.clip(m[:, 1], 0, f.ids.shape[0] - 1), np.clip(m[:, 0], 0, f.ids.shape[1] - 1)]
    return np.bincount(v[v >= 0] if (v >= 0).any() else [0]).argmax()


def scene(seed=1, Z=None):
    s = Canvas(1000, 1200, seed, Z, ground=dict(sienna=1, ultra=.25), tone=.5); r = s.r; top = 905; cx = 470
    # 壁: 上と右は暗く、左下は暖かく明るい。卓は明るい布
    glow = np.clip(ramp(1050, 120, s.x) * ramp(330, 900, s.y) + .10 * s.noise(220), 0, 1); lit = ramp(1050, 40, s.x + .3 * (s.y - top) + 60 * s.noise(200))
    s.paint(s.y < top + 10, 'thin', size=80, umber=.7, teal=.5, ultra=.4)
    s.paint(s.y < top, size=(74, 40), broken=.06, teal=.42 * (1 - .5 * glow), umber=.55 * (1 - .6 * glow), ultra=.25 * (1 - glow), ochre=.15 + .55 * glow, white=.06 + .62 * glow)
    s.paint(s.y > top - 4, size=(66, 34), flow=.05 * s.noise(200), white=.45 + .85 * lit, ochre=.30, cobalt=.40 * (1 - lit), madder=.12)
    # 花瓶の輪郭
    h = np.linspace(0, 1, 50); w = np.interp(h, [0, .04, .14, .24, .48, .72, .93, 1], [74, 78, 54, 66, 148, 146, 88, 84]); w = np.convolve(np.pad(w, 3, 'edge'), np.ones(7) / 7, 'valid'); cy = 640 + 440 * h
    base = [(cx + 84 * math.cos(t), 1080 + 16 * math.sin(t)) for t in np.linspace(0, math.pi, 14)]
    vase = s.mask(np.concatenate([np.stack([cx + w, cy], 1), base, np.stack([cx - w, cy], 1)[::-1]]), wobble=1); k = np.clip((s.x - cx) / np.interp(s.y, cy, w), -1, 1); sh = np.clip(ramp(-.75, .85, k + .14 * s.noise(90)) - .28 * ramp(.72, 1, k) + .45 * ramp(790, 690, s.y), 0, 1)
    cast = s.mask([(cx - 60, 1070), (cx + 60, 1010), (cx + 250, 985), (cx + 430, 1000), (cx + 500, 1030), (cx + 380, 1070), (cx + 160, 1110), (cx, 1108)], size=60)
    s.paint(cast, size=(40, 20), flow=.05 * s.noise(120), edge=.4, broken=.03, ultra=.5, umber=.5, madder=.08, ochre=.15, white=.22 + .75 * ramp(cx + 80, cx + 520, s.x))
    # 茎と葉（花の後ろ）
    F = [(655, 245, 176, (.30, -.42, 1.)), (715, 575, 168, (.80, .42, .62)), (360, 415, 204, (-.22, .05, 1.))]
    s.touch([smooth(q, 8) for q in ([(490, 690), (560, 520), (640, 300)], [(480, 690), (570, 610), (660, 575)], [(455, 690), (420, 600), (375, 470)])], 17, green=.7, sap=.6, umber=.35)
    L = [leaf(r, *q, bend=.08) for q in ((590, 430, 250, -.12, .5), (470, 560, 250, 2.62, .52), (450, 640, 235, 2.98, .60), (560, 650, 210, .62, .6), (400, 660, 170, 2.25, .62), (505, 650, 175, 1.30, .62))]; lf = s.parts(L, gap=0); ls = np.clip(s.form(lf) + .35 * ramp(300, 800, s.x), 0, 1)
    lip, mouth = (s.mask([(cx + a * math.cos(t), 647 + b * math.sin(t)) for t in np.linspace(0, 6.28, 30)], wobble=.8) for a, b in ((78, 19), (62, 11)))
    s.paint(vase, size=(50, 26, 13), flow=np.arctan2(1, k * np.interp(s.y, cy, np.gradient(w, cy))) + .16 * s.noise(100), broken=.07, edge=.05, cobalt=.8 - .2 * sh, ultra=.2 + .95 * sh, teal=.25 * (1 - sh), umber=.55 * ramp(.6, 1, sh), madder=.10 * sh, white=.72 * ramp(.5, 0, sh))
    s.paint(lip, size=11, flow=0., edge=.05, cobalt=.8, ultra=.15 + .8 * ramp(cx - 40, cx + 70, s.x), white=.75 * ramp(cx + 30, cx - 70, s.x)); s.paint(mouth, size=10, flow=0., ultra=1, umber=.9, ink=.3)
    s.paint(lf, size=(34, 18, 9), flow=s.along(lf), broken=.08, green=.5 + .3 * ls, sap=.65, ultra=.6 * ls, umber=.35 * ls, yellow=.85 * ramp(.6, 0, ls), white=.45 * ramp(.5, 0, ls))
    s.touch([[tuple(p['a'] + (np.array(p['b']) - p['a']) * e + (0, 7 * math.sin(3 * e))) for e in (.12, .4, .72)] for p in L[1:]], 4.5, load=.5, yellow=.8, sap=.6, white=.6, green=.3)
    # 花: 外の花びら→内の花びら→芯
    for i, (x, y, R, face) in enumerate(F):
        P, c = flower(r, x, y, R, face, n=15, width=.40, opening=-.35, tip='point', layers=2)
        for p in P: g = r.uniform(.86, 1.12); p['P'] = np.array(p['a']) + (p['P'] - p['a']) * g; p['b'] = tuple(np.add(p['a'], np.subtract(p['b'], p['a']) * g))
        dim = (.24, .20, 0)[i]; inner = s.parts(P[15:], gap=0); d = ((s.x - x) * .6 + (s.y - y) * .8) / R
        for f, back in ((s.parts(P[:15], gap=0), .30), (inner, 0)):
            q = np.clip(.16 + .30 * d + back + f.pick(r.normal(0, .20, 15)) + .45 * ramp(.5, .1, f.u) + .16 * f.v + .22 * ramp(.55, 1, np.abs(f.v)) + dim, 0, 1)
            s.paint(f, size=(20, 11, 6), flow=s.along(f), edge=.06, broken=.05, yellow=1.15 - .75 * q, orange=.08 + .8 * ramp(.25, .75, q), ochre=.10 + .45 * q, sienna=.9 * ramp(.5, 1, q), madder=.35 * ramp(.7, 1, q), white=.55 * ramp(.42, .05, q))
            if back: s.glaze(s.blur(s.shift(inner.mask, .04 * R, .06 * R), 7) * (f.mask & ~inner.mask), madder=.10, umber=.16)
            # 花びらの境目に暗い橙の線。隠れた所は ids で除く
            at = lambda q: f.ids[int(np.clip(q[1] * s.Z, 0, f.ids.shape[0] - 1)), int(np.clip(q[0] * s.Z, 0, f.ids.shape[1] - 1))]
            for j, p in enumerate(P[:15] if back else P[15:]):
                for sd in (p['P'][6:32:4], p['P'][-7:-33:-4]):
                    e = [tuple(q + (np.array(p['a']) * .5 + np.array(p['b']) * .5 - q) * .06) for q in sd]; e = [q for q in e if at(q) == own(f, p, s)]
                    if len(e) > 2: s.touch([e], 4., load=.4, sienna=.8, orange=1, ochre=.5, madder=.25 if back else .1)
        E = lambda a, t, z=0: np.stack([x + R * a * (c['Q'][0, 0] * np.cos(t) + c['Q'][0, 1] * np.sin(t)) + R * z * c['Q'][0, 2], y + R * a * (c['Q'][1, 0] * np.cos(t) + c['Q'][1, 1] * np.sin(t)) + R * z * c['Q'][1, 2]], -1)
        t = np.linspace(0, 6.283, 40, endpoint=False); disc = s.mask(E(.40, t, .10), wobble=2); ds = s.form(disc)
        s.paint(disc, size=(18, 9), flow=s.along(disc, around=True), umber=1, sienna=.7 * (1 - ds), madder=.3, ultra=.5 * ds, ochre=.35 * ramp(.5, 0, ds))
        g = np.arange(150); a = .385 * np.sqrt((g + 2) / 152); D = E(a, g * 2.39996, .13); hi = D @ (-.6, -.8) + r.normal(0, .12 * R, 150)
        for sel, col in ((a > .30, dict(orange=.8, sienna=.8, yellow=.25)), ((a > .30) & (hi > np.quantile(hi, .6)), dict(yellow=1, orange=.6, white=.15)), (a < .15, dict(sap=.8, ochre=.6, yellow=.2)), ((a > .13) & (a < .30) & (hi > np.quantile(hi, .7)), dict(sienna=1, ochre=.5))): s.touch([[tuple(p + r.normal(0, .012 * R, 2))] for p in D[sel] if r.random() < .72], .042 * R, load=.9, **col)
        # 光の当たる花びらにだけ厚い一筆
        best = [p for p in P[15:] if (np.subtract(p['b'], (x, y)) @ (-.6, -.8)) > .45 * R][:(3, 2, 6)[i]]
        s.touch([[tuple(np.add(p['a'], np.subtract(p['b'], p['a']) * e)) for e in (.58, .74, .9)] for p in best], [r.uniform(7, 12) for _ in best], load=1.2, yellow=1, white=.95 - dim)
    # 落ちた花びらと、花瓶の決めの光
    pt = s.parts([dict(P=np.array(leaf(r, *q, bend=.1)['P']), a=q[:2], b=(q[0] + q[2] * math.cos(q[3]), q[1] + q[2] * math.sin(q[3]))) for q in ((215, 1090, 84, .25, .36), (300, 1140, 70, -.5, .38))], gap=0)
    s.paint(s.shift(pt.mask, 9, 9) & ~pt.mask, size=9, edge=.2, ultra=.5, umber=.5, white=.35); s.paint(pt, size=(14, 7), flow=s.along(pt), yellow=1, orange=.55 * ramp(.6, 0, pt.u), white=.35 * pt.u)
    s.touch([[(cx - 98, 850), (cx - 112, 895), (cx - 108, 945)]], 24, load=1., white=1, cerulean=.22)
    return s
