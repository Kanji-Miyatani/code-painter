"""木版・多色摺り: 雪の日の五重塔。暗い空と白い雪原、雪の積もった藍鼠色の屋根と松"""
from shapes import *
from woodblock import *

CX = 400.


def roof_top(t, yt, rh):
    """屋根の上端の曲線。中央が高く、軒先が反り上がる"""
    return yt - rh * (1 - np.abs(t)**1.8) - 18 * np.abs(t)**7


def pine_tier(cx, base, half, drop=10.):
    """松の一段: 頂点から広がり、裾が波打つ"""
    t = np.linspace(-1, 1, 70); apex = base - 1.25 * half; j = np.random.default_rng(int(abs(base) * 7)).normal(0, 1, 70)
    bottom = np.stack([cx + half * (t + .04 * j), base + drop * np.abs(np.sin(t * np.pi * 3.5 + .7 * j[:1])) * (.6 + .4 * np.abs(j))], 1)
    return np.concatenate([[(cx, apex)], bottom])


def scene(seed=1, Z=None):
    s = Block(800, 1100, seed, Z); r = s.r; X, Y = s.x, s.y
    k = 1.2; yb0 = 985.; hz = 800.
    bws = [170, 136, 110, 90, 72]; bhs = [110, 90, 78, 68, 60]; rhs = [46, 40, 34, 30, 26]; ews = [150, 124, 102, 84, 70]
    st = []; yb = yb0
    for i in range(5):                                     # 下から順に、体と屋根の位置を決める
        bw, bh, rh, ew = bws[i], bhs[i] * k, rhs[i] * k, ews[i]
        yt = yb - bh; rid = yt - rh
        st.append(dict(bw=bw, yb=yb, yt=yt, rh=rh, ew=ew, ridge=rid)); yb = rid + 4
    top = st[-1]['ridge']

    # 空: 上は濃い藍、地平へ向けて淡く
    sky = Y < hz
    s.paint(sky, grain=.16, cerulean=.40, grey=.10)
    s.paint(sky, grain=.20, cobalt=.9 * ramp(560, 120, Y), ultra=.55 * ramp(300, 0, Y))
    # 遠くの雪山
    for c, hh, w, a in ((180, 230, 300, .45), (640, 190, 300, .35)):
        hill = s.mask(ridge(r, 800, hz - 40, hh, w, hz + 20), wobble=.8, size=20)
        s.paint(hill, over=True, teal=.25 * a, cobalt=.35 * a + .1 * ramp(hz, hz - 150, Y))
    # 雪原
    ground = Y >= hz
    s.paint(ground, grain=.05, cerulean=.10 * ramp(hz + 150, hz, Y))

    pg = np.zeros((s.h, s.w), bool)
    for i, d in enumerate(st):
        bw, yb_, yt_, ew, rh = d['bw'], d['yb'], d['yt'], d['ew'], d['rh']
        bh = yb_ - yt_
        t = np.linspace(-1, 1, 50)
        ridge_top = np.stack([CX + t * ew, roof_top(t, yt_, rh)], 1)
        under = np.array([(CX + ew, yt_ - 14), (CX + ew * .8, yt_ - 4), (CX + bw / 2 + 10, yt_ + 6),
                          (CX - bw / 2 - 10, yt_ + 6), (CX - ew * .8, yt_ - 4), (CX - ew, yt_ - 14)])
        roof = s.mask(np.concatenate([ridge_top, under]), wobble=.6, size=10)
        body = s.mask([(CX - bw / 2, yb_), (CX + bw / 2, yb_), (CX + bw / 2 - 3, yt_ + 4), (CX - bw / 2 + 3, yt_ + 4)], wobble=.5)
        pg |= roof | body

        # 白壁: 右側を少し濃く。軒の影が落ちる所は墨を薄く
        s.paint(body, over=True, ochre=.16, sienna=.30 * ramp(CX - bw / 2, CX + bw / 2, X), grain=.12)
        s.paint(body & (Y < yt_ + 16), umber=.20)
        # 柱
        for xc in np.linspace(-bw / 2 + 12, bw / 2 - 12, 4):
            col = s.mask([(CX + xc - 3, yt_ + 8), (CX + xc + 3, yt_ + 8), (CX + xc + 3, yb_ - 2), (CX + xc - 3, yb_ - 2)], wobble=.3)
            s.paint(col, umber=.5)
        # 戸口・窓
        if i == 0:
            door = s.mask([(CX - bw * .14, yb_ - 2), (CX + bw * .14, yb_ - 2), (CX + bw * .14, yb_ - bh * .7), (CX - bw * .14, yb_ - bh * .7)], wobble=.4)
            s.paint(door, over=True, ink=.9)
        else:
            win = s.mask([(CX - bw * .10, yb_ - bh * .30), (CX + bw * .10, yb_ - bh * .30), (CX + bw * .10, yb_ - bh * .72), (CX - bw * .10, yb_ - bh * .72)], wobble=.4)
            s.paint(win, over=True, ink=.8)

        # 屋根: 藍鼠色。上の縁に雪を残す（紙の白）
        s.paint(roof, over=True, grey=.30, ultra=.42 + .18 * ramp(CX + ew, CX - ew, X), ink=.08)
        s.paint(roof & (Y > yt_ - 2), ink=.22)
        yy = np.interp(X.ravel(), CX + t * ew, roof_top(t, yt_, rh)).reshape(X.shape)
        s.D[roof & (Y < yy + 8)] = 0
        s.key(roof, w=2.6); s.key(body, w=2.8)

    # 相輪: 九輪と宝珠。朱を一点
    mast = s.mask([(CX - 4, top + 4), (CX + 4, top + 4), (CX + 3, top - 160), (CX - 3, top - 160)], wobble=.3)
    rings = [blob(r, CX, top - 12 - j * 15, 22 - j * 1.4, n=14, rough=.03, flat=.32) for j in range(9)]
    spire = s.mask(*rings, wobble=.4) | mast
    s.paint(spire, over=True, umber=.45, grey=.2)
    fin = s.mask(blob(r, CX, top - 172, 12, n=10, rough=.05, flat=1.3), wobble=.3)
    s.paint(fin, over=True, red=.9)
    s.key(spire, w=2.0); pg |= spire | fin

    # 基壇: 石
    bw0, yb0_ = st[0]['bw'], st[0]['yb']
    plat = s.mask([(CX - bw0 / 2 - 44, yb0_), (CX + bw0 / 2 + 44, yb0_), (CX + bw0 / 2 + 60, yb0_ + 40), (CX - bw0 / 2 - 60, yb0_ + 40)], wobble=.5)
    shadow = s.shift(plat, 34, 10) & ~plat & (Y > hz)
    s.paint(shadow, grain=.2, cerulean=.30, cobalt=.20)
    s.paint(plat, over=True, grey=.36, umber=.16); s.D[plat & (Y < yb0_ + 6)] = 0
    s.key(plat, w=2.4); pg |= plat

    # 松: 三段目まで。雪は段の上に白く残す
    px, pb = 668., 1000.
    trunk = s.mask([(px - 7, pb), (px + 7, pb), (px + 4, 560), (px - 4, 560)], wobble=.4)
    s.paint(trunk, over=True, umber=.55, grain=.2)
    fol = np.zeros((s.h, s.w), bool)
    for j, (base, half) in enumerate(((905, 112), (808, 96), (718, 80), (640, 60), (578, 42))):
        f = s.mask(pine_tier(px + (j % 2 - .5) * 8, base, half * r.uniform(.9, 1.08), drop=16), wobble=1.6, size=10)
        fol |= f
        s.paint(f, over=True, sap=.40, teal=.10, umber=.10 * ramp(px - 60, px + 60, X), grain=.14)
        for _ in range(4):                                  # 雪の塊
            sx, sy = px + r.uniform(-half * .6, half * .6), base - half * r.uniform(.9, 1.2) * .45
            s.D[s.mask(blob(r, sx, sy, r.uniform(7, 11), n=9, rough=.1, flat=.45), wobble=.5) & f] = 0
    s.key(fol & ~trunk, w=2.0, ink=.85)

    # 降る雪: 空と雪原の白い点（塔と松の上は避ける）
    field = ((Y < hz) & ~pg & ~fol).astype('float32')
    flakes = s.dabs(s.within(field, 320), size=1.7, vary=.45)
    s.D[flakes & ~pg & ~fol] = 0

    # 雪原の風紋: 墨の細い線を数本
    lines = s.strokes([smooth([(a, b), (a + l * .3, b - 3), (a + l * .7, b + 2), (a + l, b)], 6)
                       for a, b, l in zip(r.uniform(-20, 560, 14), hz + 60 + 230 * r.random(14), r.uniform(60, 160, 14))], 2.0, 1.4, swell=1)
    s.key(lines & ~pg & ~fol & (Y > hz), lines=True, ink=.45)
    return s
