"""木版・多色摺り: 雨の太鼓橋を渡る人。灰と藍の濃淡だけで雨の景色をつくり、朱は傘の一点に取っておく"""
from shapes import *
from woodblock import *


def scene(seed=1, Z=None):
    s = Block(1200, 800, seed, Z); r = s.r; shore = 486
    # 空: 上端の黒いぼかしと、岸ぎわのもや
    s.paint(s.y < shore, grain=.2, cerulean=.16, grey=.22 * ramp(shore, 120, s.y)); s.paint(s.y < shore, grain=.28, baren=.08, ultra=.75 * ramp(230, 0, s.y + 16 * s.noise(200)), ink=.45 * ramp(120, 0, s.y))
    # 遠景: 墨線を引かず、裾をもやに溶かす
    far = s.mask(ridge(r, 1200, 420, 120, 420, shore), wobble=.8, size=20); s.paint(far, grain=.14, cobalt=.40 * ramp(shore - 20, 320, s.y), grey=.2 * ramp(shore - 20, 320, s.y))
    wood = s.mask(*[blob(r, x, shore - 8 - 26 * k, 34 * k, 9, .16, 1.15) for x, k in zip(np.r_[np.linspace(700, 1230, 20), np.linspace(-20, 210, 9)] + r.normal(0, 8, 29), r.uniform(.6, 1.35, 29))], [(690, shore), (720, shore - 14), (1230, shore - 14), (1230, shore)], [(-30, shore), (-30, shore - 14), (215, shore - 12), (240, shore)]) & (s.y < shore)
    s.paint(wood, grain=.14, teal=.45 * ramp(shore + 6, shore - 70, s.y), ultra=.35 * ramp(shore, shore - 80, s.y), grey=.2)
    # 川
    sea = s.y >= shore; s.paint(sea, grain=.2, cobalt=.20, teal=.14); s.paint(sea, grain=.24, ultra=.85 * ramp(610, 800, s.y + 10 * s.noise(200)) + .30 * ramp(shore + 40, shore, s.y))
    # 橋の形。deck(x) が床の高さ
    cx, half = 630, 455; deck = lambda x: 372 + 205 * ((np.asarray(x, float) - cx) / half)**2; X = np.linspace(cx - half, cx + half, 90)
    band = lambda a, b, dx=0, X=X: np.concatenate([np.stack([X + dx, deck(X) + a], 1), np.stack([X + dx, deck(X) + b], 1)[::-1]]); posts = np.linspace(cx - half + 8, cx + half - 8, 13)
    rail = lambda dx, dy, w: s.mask(band(-66 + dy, -57 + dy, dx), band(-36 + dy, -30 + dy, dx), *[[(x + dx - w, deck(x) + dy - 72), (x + dx + w, deck(x) + dy - 72), (x + dx + w, deck(x) + dy + 4), (x + dx - w, deck(x) + dy + 4)] for x in posts], wobble=.5)
    legs = lambda dx, dy, w: s.mask(*[[(x + dx - w, deck(x) + 20), (x + dx + w, deck(x) + 20), (x + dx + w * 1.15 + b, y + dy), (x + dx - w * 1.15 + b, y + dy)] for x, y, b in ((375, 668, -10), (545, 684, -4), (715, 684, 4), (885, 668, 10))], *[[(a + dx, y + dy), (c + dx, y + dy), (c + dx, y + dy + 9), (a + dx, y + dy + 9)] for a, c, y in ((352, 398, 588), (512, 748, 520), (512, 748, 598), (862, 908, 588))], wobble=.6)
    # 川面に落ちる橋脚の影
    ref = s.mask(*[[(x - w, y), (x + w, y), (x + w + 6 * math.sin(y / 9 + x), y + 9), (x - w + 6 * math.sin(y / 7 + x), y + 9)] for x0, y0 in ((365, 668), (541, 684), (719, 684), (895, 668)) for y in range(y0, 790, 13) for x, w in [(x0 + r.normal(0, 3), 15 * r.uniform(.5, 1.3))]], wobble=1.); s.paint(ref, grain=.12, ultra=.5 * ramp(800, 670, s.y), ink=.2)
    # 両岸
    bank = s.mask(smooth([(-30, 560), (90, 566), (205, 580), (262, 640), (240, 715), (130, 780), (-30, 830)], 8, True), smooth([(1230, 556), (1120, 562), (1040, 580), (1004, 622), (1040, 690), (1140, 742), (1230, 770)], 8, True), wobble=1.5, size=16); s.D[bank] = 0
    s.paint(bank, grain=.2, ochre=.35, leaf=.30); s.paint(bank, grain=.16, green=.65 * ramp(600, 760, s.y + 14 * s.noise(70)), ultra=.3 * ramp(640, 790, s.y)); s.key(bank, 2.2)
    gr = [(x, y) for x, y in zip(np.r_[r.uniform(-10, 235, 26), r.uniform(1035, 1200, 20)], r.uniform(585, 745, 46))]
    s.key(s.strokes([[(x + 4 * d, y), (x + 9 * d + 2, y - q * .6), (x + 15 * d + 5, y - q)] for x, y in gr for d in (-1, -.3, .4, 1) for q in [r.uniform(14, 26)]], 2, .8) & bank, lines=True, ink=.8)
    path = s.mask(*[smooth([(630 + g * q, y) for q, y in ((440, 574), (560, 584), (670, 598), (670, 646), (560, 622), (440, 610))], 6, True) for g in (-1, 1)], wobble=1.2); s.D[path & bank] = 0; s.paint(path & bank, grain=.12, ochre=.22, grey=.12); s.key(path & bank, 1.4)
    # 橋: 奥の欄干と橋脚 → 床 → 人 → 手前の欄干
    br, bl = rail(12, -20, 3.4), legs(16, -26, 6); s.D[br | bl] = 0; s.paint(br | bl, grain=.12, sienna=.45, umber=.5, grey=.3); s.key(br | bl, 1.5)
    fl = legs(0, 0, 9); s.D[fl] = 0; s.paint(fl, grain=.2, sienna=.45, umber=.35 + .5 * ramp(520, 420, s.y) + .4 * ramp(610, 690, s.y)); s.key(fl, 2.2)
    floor = s.mask(np.concatenate([np.stack([X + 12, deck(X) - 20], 1), np.stack([X, deck(X)], 1)[::-1]]), wobble=.5); beam = s.mask(band(0, 24), wobble=.5); s.D[floor | beam] = 0
    s.paint(floor, grain=.12, ochre=.28); s.key(floor, 1.6); s.key(s.strokes([[(x, deck(x)), (x + 12, deck(x) - 20)] for x in np.linspace(cx - half + 6, cx + half - 6, 62)], 1.2, 1.2), lines=True)
    s.paint(beam, grain=.22, sienna=.55, ochre=.3, umber=.45 * ramp(6, 24, s.y - deck(s.x))); s.key(beam, 2.6)
    # 人: 足もと(0,0)・背丈150。向かい風へ少し前かがみ
    px = 588; py = float(deck(px)) - 9; k = 1.2; T = lambda P: [(px + a * k, py + b * k) for a, b in P]; C = lambda P, n=6: T(smooth(P, n, True))
    foot = s.mask(C([(-20, -4), (-8, -8), (-4, -26), (4, -26), (4, -5), (-6, 0)]), C([(12, -4), (22, -10), (18, -28), (28, -28), (32, -8), (24, 0)]), wobble=.4); face = s.mask(C([(-22, -136), (-24, -128), (-27, -122), (-22, -118), (-20, -110), (-8, -108), (0, -118), (0, -136)]), wobble=.3); hand = s.mask(C([(-44, -96), (-36, -100), (-32, -92), (-40, -86)]), wobble=.3)
    geta = s.mask(T([(-24, 0), (8, -2), (8, 3), (-24, 5)]), T([(10, 0), (36, -3), (36, 2), (10, 4)]), wobble=.3)
    robe = s.mask(C([(-14, -112), (6, -114), (20, -98), (22, -70), (30, -40), (38, -18), (14, -22), (-8, -14), (-24, -20), (-16, -50), (-18, -84)]), wobble=.6); sleeve = s.mask(C([(-8, -106), (8, -100), (6, -78), (2, -50), (-14, -48), (-16, -72), (-36, -84), (-40, -94)]), wobble=.6)
    obi = s.mask(T([(-19, -84), (22, -80), (23, -64), (-18, -68)]), wobble=.4) & robe & ~sleeve; hair = s.mask(C([(-20, -138), (-6, -148), (8, -140), (14, -128), (6, -116), (-4, -114), (-8, -128)]), wobble=.4)
    for m in (foot, face, hand): s.D[m] = 0; s.paint(m, grain=.05, ochre=.10, coral=.12); s.key(m, 1.4)
    s.paint(geta, umber=.9, ink=.4)
    for m, a in ((robe, .35), (sleeve, .22)): s.D[m] = 0; s.paint(m, grain=.12, ultra=a + .75 * ramp(py - 70, py - 18, s.y), cobalt=.35); s.key(m, 2.2)
    s.D[obi] = 0; s.paint(obi, grain=.08, yellow=.45, ochre=.35); s.key(obi, 1.6); s.key(hair, lines=True); s.key(s.strokes([T([(-19, -128), (-14, -127)]), T([(-19, -133), (-13, -133)]), T([(-6, -112), (-14, -98), (-15, -86)]), T([(26, -20), (22, -48), (14, -66)])], 1.5, .8), lines=True)
    # 傘: 頂点から骨を張り、白い輪（蛇の目）を彫り残す
    ang = -.30; ca, sa = math.cos(ang), math.sin(ang); ux, uy = px - 24 * k, py - 142 * k; U = lambda a, b: (ux + a * ca - b * sa, uy + a * sa + b * ca); th = np.linspace(math.pi, 0, 15)
    rib = lambda t, e: U(102 * math.cos(t) * math.sin(e * 1.45) / math.sin(1.45), -54 + 54 * (1 - math.cos(e * 1.45)) / (1 - math.cos(1.45)) + 15 * math.sin(t) * e)
    s.key(s.strokes([[U(0, -60), U(0, 66)]], 4, 4), lines=True)
    ring = lambda a, b: s.mask([rib(t, a) for t in th] + [rib(t, b) for t in th[::-1]], wobble=.3)
    top = s.mask([rib(math.pi, e) for e in np.linspace(0, 1, 14)] + [p for a, b in zip(th[:-1], th[1:]) for p in (rib(a, 1), rib((a + b) / 2, .965))] + [rib(0, e) for e in np.linspace(1, 0, 14)], wobble=.4); s.D[top] = 0
    s.paint(top & ~ring(.52, .72), grain=.1, red=.95, orange=.2); s.key(top, 2.6); s.key(s.strokes([[rib(t, e) for e in np.linspace(.02, 1, 9)] for t in th[1:-1]], 1.5, 1.2), lines=True); s.key(s.mask([U(-5, -52), U(5, -52), U(4, -65), U(-4, -65)], wobble=.3), lines=True)
    fr = rail(0, 0, 4.5); s.D[fr] = 0; s.paint(fr, grain=.16, sienna=.6, ochre=.35, umber=.15); s.key(fr, 2.2)
    cap = s.mask(*[blob(r, x, deck(x) - 78, 8.5, 12, .02, 1.1) for x in posts[::3]], wobble=.3); s.D[cap] = 0; s.paint(cap, teal=.7, ultra=.5); s.key(cap, 2.)
    # 橋のたもとの石積み
    st = s.parts([dict(P=np.array(blob(r, 630 + g * q, y, z, 9, .07, .72)), a=(630 + g * q, y - z), b=(630 + g * q, y + z)) for g in (-1, 1) for q, y, z in ((470, 606, 25), (430, 604, 23), (392, 612, 20), (488, 632, 24), (446, 632, 26), (404, 636, 23), (368, 640, 17))], gap=0); s.D[st.mask] = 0
    s.paint(st, grain=.14, grey=.45, teal=.12, ultra=.45 * st.u**2); s.key(st, 2.2)
    # 波紋と流れ
    w = [(x, y) for x, y in zip(r.uniform(270, 1190, 46), shore + 24 + 280 * r.random(46)**.8)]; free = sea & ~(bank | st.mask | fl | bl | beam | fr | br | floor)
    s.key(s.strokes([smooth([(x + q * (10 + (y - shore) * .11) * math.cos(t), y + q * (2.5 + (y - shore) * .03) * math.sin(t)) for t in np.linspace(a, a + 4.6, 10)], 3) for x, y in w[:26] for a in [r.uniform(0, 6)] for q in (1, .5)], 1.7, 1.3) & free, lines=True, ink=.7)
    s.key(s.strokes([smooth([(x, y), (x + l * .3, y - 3), (x + l * .65, y + 3), (x + l, y)], 6) for x, y in w[26:] for l in [r.uniform(50, 160)]], 2.4, 2, swell=1) & free, lines=True, ink=.7)
    # 手前の柳: 向かい風に流れる枝と葉
    b, e = s.branch([([(-40, 640), (20, 470), (34, 300), (70, 150), (50, -30)], 74, 44), ([(40, 260), (120, 130), (230, 60), (330, -10)], 26, 10), ([(60, 160), (150, 40), (190, -30)], 20, 8)], wobble=1.4); s.D[b] = 0
    s.paint(b, grain=.14, umber=.35 + .5 * e, grey=.4); s.key(b, 3.)
    s.key(s.strokes([smooth([(x + (300 - y) * .13, y), (x + (300 - y) * .13 - q * .02 + r.normal(0, 3), y + q * .5), (x + (300 - y) * .13 - q * .13, y + q)], 5) for x, y, q in zip(np.tile([4, 26, 48], 7) + r.normal(0, 5, 21), np.linspace(70, 540, 21), r.uniform(50, 130, 21))], 2.4, 1.4, swell=1) & b, lines=True)
    st = [smooth([(x, y), (x + .08 * l, y + .3 * l), (x + .20 * l, y + .65 * l), (x + .42 * l, y + l)], 14) for x, y, l in zip(np.linspace(-20, 345, 24) + r.normal(0, 9, 24), r.uniform(-40, 40, 24), r.uniform(190, 420, 24) * np.linspace(1, .62, 24))]
    lv = s.mask(*[leaf(r, *q[i], r.uniform(24, 36), .95 + r.choice([-.45, .45]) + r.normal(0, .15), .26)['P'] for q in st for i in range(3, len(q), 2)], wobble=.3); s.D[lv] = 0
    s.paint(lv, grain=.1, leaf=.45, green=.40); s.paint(lv, green=.5 * ramp(-.4, .8, s.noise(70)), ultra=.45 * ramp(-.1, 1, s.noise(70))); s.key(s.strokes(st, 1.8, 1.), lines=True)
    # 雨: 細い斜めの線。長さと傾きを少しずつ変える
    n = 240; a = r.uniform(-260, 1200, n); c = r.uniform(-120, 760, n); l = r.uniform(90, 330, n); g = .30 + r.normal(0, .018, n)
    s.key(s.strokes([[(x, y), (x + q * m, y + q)] for x, y, q, m in zip(a, c, l, g)], 1., .7), lines=True, ink=.40)
    seal = s.mask([(1132, 40), (1162, 40), (1162, 88), (1132, 88)], wobble=1); s.D[seal] = 0; s.paint(seal & ~s.strokes([[(1139, 53), (1155, 53)], [(1147, 47), (1147, 81)], [(1139, 67), (1155, 67)], [(1139, 81), (1155, 81)]], 2.4, 2.4), goma=.4, red=1)
    return s
