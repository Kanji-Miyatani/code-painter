"""窓辺の青い水差しと赤い林檎。光は窓（左の奥）から。影は手前右へのび、明るい窓と日の当たる台で青と赤を挟む"""
from oil import *
from shapes import *
from space import Lathe


def scene(seed=1, Z=None):
    s = Canvas(1200, 900, seed, Z, ground=dict(sienna=1, ultra=.3), tone=.5); r = s.r; L = (-.80, -.46, .38); D = np.array([.52, .25]); top, front = 606, 852
    x, y = s.x, s.y; rect = lambda a, b, c, d: s.mask([(a, b), (c, b), (c, d), (a, d)], wobble=.6)
    ray = lambda a, b=top: [(a, b), (a + D[0] / D[1] * (front - b), front)]                                    # 台の上を走る光の筋
    # 外: 空・遠い丘・木立・芝生。輪郭をなじませ、台の光より少し暗く。筆の向きはそろえて静かに
    out = y < top; fl = .75 + .12 * s.noise(220); K = dict(size=(58, 32), edge=.35, load=.6, flow=fl); hy = 330 + 26 * s.noise((240, 60)); ty = 300 + 120 * np.cos((x - 60) / 95) + 26 * s.noise((60, 40)); ty2 = 385 - 150 * np.exp(-((x - 560) / 105)**2) - 45 * np.exp(-((x - 415) / 42)**2) + 30 * s.noise((46, 40)); w = out & (x < 730)
    s.paint(w, white=1.1, cerulean=.26 + .22 * ramp(300, 0, y), cobalt=.05, yellow=.10 * ramp(120, 330, y)); s.paint(w & (y > hy), white=.85, cobalt=.34, sap=.16, violet=.08); s.paint(w & (y > 470 + 10 * s.noise(90)), white=.80, yellow=.42, sap=.34, leaf=.14)
    for T, a in ((ty2, .85), (ty, 1.)): m = w & (y > T) & (y < 500 + 12 * s.noise(60)); d = ramp(T - 20, T + 150, y + .45 * (x % 330) - 60); s.paint(m, **{**K, 'size': (44, 24)}, sap=.54 * a, white=.78 - .34 * d, yellow=.34 * (1 - d), cobalt=.22 * d, umber=.16 * d); s.touch([[(q, u), (q + r.normal(4, 9), u + r.normal(9, 6))] for q, u in s.within(m * ramp(.6, .1, d), 26)], r.uniform(13, 26, 26), load=.6, white=.7, yellow=.5, sap=.3)
    s.paint(w & (y > 494) & (y < 530), size=(20, 12), flow=0., edge=.4, load=.6, sap=.6, cobalt=.25, white=.45)
    # 壁とカーテン: 壁は静かな暖かい暗がり。布は窓に近い側だけ明るい
    s.paint(out & (x > 900), size=(70, 40), flow=1.25, load=.6, umber=.62, ochre=.34, cobalt=.26, madder=.06, white=.16 + .26 * ramp(1260, 900, x + .3 * y))
    cur = s.mask(smooth([(724, -20), (722, 200), (728, 420), (720, 612)]).tolist() + smooth([(1010, 618), (985, 430), (962, 220), (975, -20)]).tolist(), wobble=2); k = (x - 724) / (1 + .00035 * y); fold = .5 + .5 * np.sin(k / 15.5 + 1.1 * np.sin(k / 47) + .35 * s.noise((70, 500))); near = ramp(1000, 730, x)
    s.paint(cur, size=(34, 18, 10), flow=1.57 + .04 * s.noise(200), white=.24 + .85 * fold * (.45 + .55 * near) + .22 * near, ochre=.26, umber=.34 * (1 - fold) + .14 * (1 - near), cobalt=.24 * (1 - fold), coral=.05)
    # 窓枠: 逆光なので灰色。外からの光が縁だけを照らす
    for a, b, c, d, fl in ((664, -10, 732, 620, 1.57), (233, -10, 269, 620, 1.57), (-10, 236, 235, 264, 0.), (267, 236, 668, 264, 0.), (-10, -10, 732, 34, 0.)): s.paint(rect(a, b, c, d), size=(18, 9), flow=fl, edge=0, white=.62, cobalt=.20, umber=.30, ochre=.08)
    s.touch([[(270, 40), (271, 230)], [(270, 270), (271, 600)], [(4, 265), (228, 265)], [(274, 265), (660, 265)]], 5, white=1, yellow=.14, taper=.8); s.touch([[(232, 36), (232, 232)], [(232, 268), (232, 600)], [(664, 36), (664, 600)], [(4, 236), (228, 236)], [(274, 236), (656, 236)]], 4, umber=.7, ultra=.3, white=.12, taper=.8)
    # 台: 日なたは暖かい白、枠の影は寒色
    sill = (y >= top) & (y < front); sun = s.mask([(-300, front), (-300, top)] + ray(664), wobble=2) & ~s.mask(ray(228) + ray(272)[::-1], wobble=2); sun = s.blur(sun & sill, 5); far = ramp(front, top, y)
    s.paint(y > top - 3, size=(54, 28), flow=.02 * s.noise(200), white=.46 + .06 * far, umber=.34, cobalt=.30, ochre=.24)
    s.paint(s.blur(sun, 1) > .5, size=(46, 24), flow=.03 * s.noise(200), edge=.12, white=1.15, ochre=.22, yellow=.12, coral=.05 + .06 * s.noise(90))
    s.paint(y > front, size=(34, 18), flow=0., edge=.02, umber=.62, sienna=.22, cobalt=.30, white=.20 + .10 * ramp(1100, 200, x)); s.touch([[(q, front + r.normal(0, 1)), (q + 170, front + r.normal(0, 1))] for q in range(10, 1180, 190)], 7, white=1, yellow=.16, ochre=.12)
    # 水差し: 注ぎ口・胴・取っ手
    jx, jy, H = 640, 742, 430; prof = (.150, .128, .120, .140, .200, .262, .288, .284, .250, .200, .165); J = Lathe(s, jx, jy, H, prof, tilt=(.30, .15), light=L); w0 = .150 * H; yt = jy - H
    lip = s.mask(smooth([(jx - w0 * .3, yt - 9), (jx - w0 - 8, yt - 13), (jx - w0 - 36, yt - 17), (jx - w0 - 24, yt + 12), (jx - w0 + 4, yt + 52), (jx - w0 + 14, yt + 92), (jx - w0 * .2, yt + 40)], closed=True), wobble=.6)
    hp = smooth([(jx + 40, jy - .885 * H), (jx + 108, jy - .925 * H), (jx + 170, jy - .85 * H), (jx + 182, jy - .70 * H), (jx + 158, jy - .55 * H), (jx + 98, jy - .43 * H)]); hr = s.ribbon((hp, np.interp(np.linspace(0, 1, len(hp)), (0, .25, .8, 1), (40, 31, 27, 36)))); han = hr.mask
    def drop(cx, cy, h, half):                                                                                  # 立っている物の影を台に寝かせる
        t = np.linspace(0, 1, len(half)); w = np.array(half)[::-1] * h; C = np.array([cx, cy]) + np.outer(t * h, D); return np.concatenate([C - np.outer(w, (1, 0)), (C + np.outer(w, (1, 0)))[::-1]])
    A, B = (432, 816, 93, -.09), (938, 784, 80, .17); ah = (.20, .40, .54, .56, .46, .26)                       # 林檎: x, 底のy, 半径, 傾き
    def apl(a, b, R, q):                                                                                         # 肩が張り、底がすぼみ、上がくぼむ
        z = np.linspace(0, 2 * np.pi, 72, endpoint=False); X, Y = np.sin(z), -np.cos(z); u = R * 1.02 * X * (1 - .20 * np.clip(Y + .15, 0, 1)**1.3); w = R * 1.04 * Y + R * np.where(Y < 0, .20, -.06) * np.exp(-(X / .32)**2); c, k = np.cos(q), np.sin(q); return np.stack([a + u * c - w * k, b - R * .97 + u * k + w * c], 1)
    apple = [apl(*A), apl(*B)]
    sj = (s.mask(drop(jx, jy - 8, H, prof), wobble=2) | s.mask(blob(r, jx + 10, jy - 6, .19 * H, flat=.3, rough=.02)) | (s.mask(np.array(smooth([(jx + 40 + q * 1.0, jy + e) for q, e in ((150, 48), (208, 66), (250, 88), (215, 98), (160, 90))], closed=True))) & (y > jy))) & sill; sa = s.mask(*[drop(a, b - 14, 1.95 * h, ah) for a, b, h, _ in (A, B)], *[blob(r, a + 8, b - 11, h * .72, flat=.26, rough=.02) for a, b, h, _ in (A, B)], wobble=1.5) & sill
    s.paint(sj | sa, size=(30, 16, 9), flow=.35, edge=.18, ultra=.42, umber=.42, cobalt=.18, madder=.06 + .14 * sa, white=.34 + .16 * ramp(jy, front, y))
    t = np.clip(.35 * J.shade + .65 * (ramp(-.80, .62, J.v + .06 * s.noise(90)) - .16 * ramp(.70, 1, J.v)) + .10 * ramp(-.88, -1, J.v), 0, 1); warm = np.exp(-(((x - 520) / 70)**2 + ((y - 690) / 60)**2)); blue = lambda t, e=0.: dict(cobalt=.80 - .25 * t, ultra=.12 + .90 * t, teal=.24, umber=.55 * ramp(.55, 1, t), white=1.15 * ramp(.62, .02, t) + .05 + e, cerulean=.25 * ramp(.5, 0, t))
    hs = s.form(hr, light=L); s.paint(hr, size=(16, 9), edge=.04, flow=s.along(hr), **blue(.25 + .7 * hs)); s.paint(J, size=(50, 26, 12), flow=1.57 + .12 * s.noise(120), edge=.03, **{**blue(t), 'madder': .5 * warm * ramp(.2, .6, t)})
    ls = ramp(jx - w0 - 40, jx - w0 * .2, x); s.paint(lip, size=(14, 8), edge=.02, **blue(.15 + .55 * ls)); s.paint(J.mouth, size=(12, 7), flow=0., edge=0, ultra=.9, umber=.8, cobalt=.25, white=.10 * ramp(jx - 20, jx + 60, x)); s.paint(J.rim, size=8, edge=0, cobalt=.55, white=.75 - .45 * ramp(jx - 60, jx + 70, x), cerulean=.2)
    s.paint(J.band(.655, .69), size=7, edge=0, white=1. - .72 * t, cobalt=.24, ultra=.30 * t, ochre=.10); s.glaze(J.mask * ramp(.22, .0, J.u) * ramp(.1, .7, t), ultra=.30, umber=.30)
    for a0, u0, a1, u1 in ((-.80, .44, -.66, .60), (-.62, .43, -.44, .60)): s.paint(J.patch(a0, u0, a1, u1), size=7, edge=0, flow=1.50, white=1, cerulean=.24, cobalt=.06)
    # 林檎: 赤は濁らせず、陰は茜と群青。くぼみは黄緑
    for (a, b, R, q), P, stem in zip((B, A), apple[::-1], (24, -22)):
        m = s.mask(P, wobble=.8); sh = np.clip(.45 * s.form(m, light=L) + .60 * ramp(-.45, .95, ((x - a) * .80 + (y - b + R) * .52) / R) + .04 * s.noise(30) - .14 * ramp(.86, 1.02, np.hypot(x - a, y - b + R) / R), 0, 1); cx, cy = a + q * R * .72, b - R * 1.70; e = np.hypot((x - cx) / (R * .74), (y - cy) / (R * .50)); g = ramp(1.25, .45, e + .20 * s.noise(18)); bl = ramp(a, a - R, x) if a > jx else ramp(a + R * .3, a + R, x)
        lon = lambda z, f0, f1: smooth([(a + q * R * (.7 - f) + R * .96 * np.sin(z) * np.sin(f), b - R * .92 - R * .88 * np.cos(f) + R * .16 * (1 - abs(np.sin(z)))) for f in np.linspace(f0, f1, 4)])           # 軸から底へ回る筋
        s.paint(m, size=(38, 20, 9), edge=.03, red=(1. - .40 * sh) * (1 - .80 * g), orange=.26 * ramp(.45, 0, sh), madder=1.3 * ramp(.25, .80, sh), ultra=.50 * ramp(.55, 1, sh) + .16 * bl * sh, white=.24 * ramp(.36, 0, sh), yellow=1.5 * g * (1 - .6 * sh), leaf=.55 * g, ochre=.35 * g)
        s.touch([lon(z, .75 + r.uniform(0, .15), r.uniform(1.1, 1.5)) for z in r.uniform(-1.2, .1, 6)], 3.5, 'dry', load=.4, orange=.8, yellow=.4, red=.6)
        s.paint(s.mask(blob(r, cx, cy + 1, R * .25, flat=.36)), size=8, edge=.15, umber=.7, sap=.45, ochre=.3, madder=.25); st = smooth([(cx, cy + 4), (cx + stem * .25, cy - R * .20), (cx + stem, cy - R * .50)]); s.touch([[tuple(q) for q in np.asarray(st)[i:i + 3]] for i in range(0, len(st) - 1, 2)] * 2, 9, load=1.2, taper=1, umber=1, sienna=.35, ultra=.35); s.touch([[tuple(q - (2, 0)) for q in np.asarray(st)[4:]]], 3, load=.7, ochre=.8, white=.6)
    # 隣の色を引きずり、決めの光を数えるほど
    s.paint(sill & (sun > .5) & ~sj & ~sa & ~J.mask & ~s.mask(*apple), 'dry', size=9, length=7, cover=.25, flow=.03, white=.9, cerulean=.25, coral=.2)
    s.touch([smooth([(jx - 104, jy - 246), (jx - 109, jy - 222), (jx - 108, jy - 196)])], 13, load=1.15, white=1, cerulean=.10); s.touch([[(jx - 50, jy - 372), (jx - 45, jy - 336)], [(jx - w0 - 28, yt - 10), (jx - w0 - 8, yt - 7)]], 8, white=1, cerulean=.14)
    s.touch([[(a - R * .62, b - R * 1.18), (a - R * .50, b - R * 1.42)] for a, b, R, _ in (A, B)], [17, 13], load=1.2, white=1, yellow=.14); s.touch([[(A[0] - 77, A[1] - 84), (A[0] - 77, A[1] - 66)]], 7, white=1, coral=.3)
    return s
