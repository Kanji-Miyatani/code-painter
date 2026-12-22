"""雪の五重塔: 藍の天ぼかし、朱の軸部、反った軒と屋根の雪、蛇の目傘を朱の一点に"""
from shapes import *
from woodblock import *


def scene(seed=1, Z=None):
    s = Block(1000, 1340, seed, Z); r = s.r; cx = 548; gy = 1140
    S = lambda p: smooth(p, 8)
    M = lambda P: s.mask(P, wobble=.5)
    rect = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    snow = lambda m: s.D.__setitem__(m, 0)
    buf = {}
    def ink(P, w=1.5, closed=True):
        """墨線はためて、まとめて1版で摺る（速さのため）"""
        Q = list(map(tuple, P)); Q = Q + Q[:1] if closed else Q
        buf.setdefault(w, []).append(Q)
    def flush():
        L = None
        for w, paths in buf.items():
            m = s.strokes(paths, w, w * .8); L = m if L is None else L | m
        if L is not None: s.key(L, lines=True)
        buf.clear()
    def plate(polys, ln=1.3, **pig):
        m = s.mask(*polys, wobble=.5); s.paint(m, over=True, grain=0, baren=0, **pig)
        if ln:
            for P in polys: ink(P, ln)
        return m
    def cap(pts, depth, key=True):
        """線の上に積もる雪。pts: 雪の下端"""
        C = S(pts); bump = depth * (1 + .25 * np.sin(C[:, 0] / 17 + r.uniform(0, 6)))
        t = np.linspace(0, 1, len(C)); top = np.stack([C[:, 0], C[:, 1] - bump * np.clip(np.sin(math.pi * t) * 3, .25, 1)], 1)
        m = M(np.concatenate([C, top[::-1]])); snow(m)
        if key: ink(np.concatenate([C, top[::-1]]), 1.4)
        return m

    # --- 空: 藍の天ぼかしと、地平の薄墨 ---
    sky = s.y < gy
    s.paint(sky, grain=.24, baren=.08, cerulean=.22, grey=.30)
    s.paint(sky, grain=.28, baren=.09, ultra=.95 * ramp(620, 0, s.y + 26 * s.noise(220)), ink=.25 * ramp(330, 0, s.y))
    s.paint(sky, grain=.18, grey=.30 * ramp(700, 1000, s.y))

    # --- 遠景の杉木立（墨線なし） ---
    def cedar(x, base, h, w):
        P = [(x, base - h)]
        for k in range(1, 8): P += [(x + w * k / 7, base - h + h * k / 7.6), (x + w * k / 11, base - h + h * k / 7.6 - 6)]
        P += [(x + w * .8, base), (x - w * .8, base)]
        for k in range(7, 0, -1): P += [(x - w * k / 11, base - h + h * k / 7.6 - 6), (x - w * k / 7, base - h + h * k / 7.6)]
        return P
    far = [(x + r.normal(0, 12), gy - 30 + r.normal(0, 8), r.uniform(150, 260)) for x in np.arange(10, 1010, 52)]
    f1 = s.mask(*[cedar(x, b, h, h * .22) for x, b, h in far], wobble=1.5) | ((s.y > gy - 90) & sky)
    s.paint(f1, over=True, grain=.14, cerulean=.30, grey=.35, teal=.12)
    s.D[f1] *= 1 - .8 * ramp(gy - 150, gy - 10, s.y)[f1][:, None] if s.D.ndim == 3 else 1
    near = [(60, gy, 420), (130, gy + 6, 300), (935, gy, 470), (862, gy + 8, 290), (1000, gy, 330)]
    for x, b, h in near:
        m = M(cedar(x, b, h, h * .2)); s.paint(m, over=True, grain=.2, teal=.45, ultra=.45, grey=.3)
        for k in range(1, 8):
            y = b - h + h * k / 7.6; w = h * .2 * k / 7
            cap([(x - w * .95, y - 1), (x - w * .5, y - 7), (x, y - 15), (x + w * .5, y - 7), (x + w * .95, y - 1)], 10, False)

    # --- 雪の地面 ---
    ground = s.mask(np.concatenate([S([(-10, gy - 16), (200, gy - 30), (420, gy - 8), (700, gy - 14), (1010, gy - 34)]), [(1010, 1350), (-10, 1350)]]), wobble=1)
    snow(ground); s.paint(ground, grain=.12, cerulean=.30 * ramp(1220, 1340, s.y), grey=.06)

    # --- 基壇 ---
    base = M(rect(cx - 208, gy - 52, cx + 208, gy + 4)); s.paint(base, over=True, grain=.14, grey=.55, umber=.15)
    s.key(base); s.key(s.strokes([[(x, gy - 52), (x, gy + 4)] for x in range(cx - 160, cx + 180, 64)], 1.3, 1.3), lines=True)
    stair = M([(cx - 48, gy - 52), (cx + 48, gy - 52), (cx + 66, gy + 6), (cx - 66, gy + 6)]); s.paint(stair, over=True, grey=.3); s.key(stair)
    for k in range(5): cap([(cx - 48 - 3.6 * k, gy - 42 + 11 * k), (cx, gy - 42 + 11 * k), (cx + 48 + 3.6 * k, gy - 42 + 11 * k)], 6, False)
    for a, b in ((cx - 212, cx - 58), (cx + 58, cx + 212)): cap([(a, gy - 50), ((a + b) / 2, gy - 51), (b, gy - 50)], 14)

    flush()
    # --- 塔: 下の層から順に ---
    eave = [960, 815, 682, 560, 447]; W = [286, 260, 236, 214, 194]; bw = [142, 122, 106, 92, 80]; hh = [74, 68, 62, 57, 54]
    bottom = [gy - 52] + [eave[i] - hh[i] + 6 for i in range(4)]
    for i in range(5):
        E, w, b, h, yb = eave[i], W[i], bw[i], hh[i], bottom[i]
        body = s.mask(rect(cx - b, E - 4, cx + b, yb), wobble=.5); s.paint(body, over=True, grain=.2, red=.78, orange=.30)
        xs = [cx - b, cx - b * .38, cx + b * .38, cx + b]; top_ = E + 26; lo = yb - (6 if i == 0 else 20)
        plate([rect(cx - b * .38 + 9, top_, cx + b * .38 - 9, lo)], 1.4, sienna=.55, umber=.55, ink=.2)
        wins = [(a + 10, c - 10) for a, c in ((xs[0], xs[1]), (xs[2], xs[3]))]
        plate([rect(a, top_ + 3, c, lo - 10) for a, c in wins], 1.4, teal=.55, ultra=.35, grey=.2)
        for a, c in wins:
            for x in np.arange(a + 7, c - 3, 7.5): ink([(x, top_ + 3), (x, lo - 10)], 1.6, False)
        ink([(cx, top_), (cx, lo)], 1.5, False)
        plate([rect(x - 6, E, x + 6, yb) for x in xs], 1.2, red=.9, orange=.2, umber=.12)
        s.paint(s.mask(rect(cx - b, E - 4, cx + b, E + 20)), grain=0, baren=0, umber=.55, ultra=.25)      # 軒下の影
        plate([[(x - 13, E + 6), (x + 13, E + 6), (x + 7, E + 16), (x + 5, E + 27), (x - 5, E + 27), (x - 7, E + 16)] for x in np.linspace(cx - b, cx + b, 7)], 1.1, red=.85, orange=.25)
        if i:  # 欄干
            ry = yb - 24; a = b + 20
            rails = s.strokes([[(cx - a - 8, ry), (cx + a + 8, ry)], [(cx - a, ry + 13), (cx + a, ry + 13)]], 6, 6) | s.strokes([[(x, ry - 4), (x, yb + 2)] for x in np.linspace(cx - a, cx + a, 9)], 5, 5)
            s.paint(rails, over=True, grain=0, baren=0, red=.9, orange=.2, umber=.15)
            snow(s.strokes([[(cx - a - 8, ry - 4), (cx + a + 8, ry - 4)]], 5, 5))
            ink([(cx - a - 8, ry - 7), (cx + a + 8, ry - 7)], 1.0, False); ink([(cx - a - 8, ry + 3), (cx + a + 8, ry + 3)], 1.0, False)
        flush()
        # 屋根
        tw = (bw[i + 1] + 24) if i < 4 else 34; top = E - h
        under = S([(cx - w, E - 26), (cx - w * .80, E - 5), (cx - w * .48, E + 3), (cx, E + 4), (cx + w * .48, E + 3), (cx + w * .80, E - 5), (cx + w, E - 26)])
        upR = S([(cx + w + 3, E - 36), (cx + w * .80, E - 30), (cx + (tw + w * .62) / 2, top + h * .30), (cx + tw, top)])
        upL = upR.copy(); upL[:, 0] = 2 * cx - upL[:, 0]
        outline = np.concatenate([under, upR, upL[::-1]])
        roof = s.mask(outline, wobble=.5); s.paint(roof, over=True, grain=.16, ultra=.6, ink=.55); ink(outline, 2.2)
        tails = []
        for x in np.linspace(cx - w * .86, cx + w * .86, int(w / 9)):
            y = np.interp(x, under[:, 0], under[:, 1]); tails.append(rect(x - 2.6, y + 3, x + 2.6, y + 12))
        plate(tails, 0, ochre=.6, orange=.4, umber=.25)
        line = under.copy(); line[:, 1] -= 17 + 2.5 * np.sin(line[:, 0] / 9) + 2 * np.sin(line[:, 0] / 23 + i)
        line = line[(line[:, 0] > cx - w + 8) & (line[:, 0] < cx + w - 8)]
        ur = upR[::-1].copy(); ur[:, 1] -= 7; ul = upL.copy(); ul[:, 1] -= 7
        P = np.concatenate([line, ur[::-1][1:], ul[::-1][1:]]); sn = s.mask(P, wobble=.5); snow(sn); ink(P, 1.6)
        s.paint(sn * ramp(E - 46, E - 10, s.y), grain=0, baren=0, cerulean=.24, grey=.05)
        ribs = [S([(cx + u * tw, top + 5), (cx + u * (tw + w * .46) / 2 * 1.04, top + h * .42), (cx + u * w * .80, E - 26)]) for u in (-1, -.6, -.2, .2, .6, 1)]
        s.paint(s.strokes(ribs, 1.6, .7, swell=1) & sn, grain=0, baren=0, ink=.35, line=True)
        ends, bells = [], []
        for g in (-1, 1):
            tx, ty = cx + g * (w + 2), E - 31
            ends.append([(tx - g * 16, ty - 2), (tx + g * 6, ty - 11), (tx + g * 3, ty + 7), (tx - g * 14, ty + 9)])
            ink([(tx - g * 8, ty + 8), (tx - g * 8, ty + 22)], 1.2, False)
            bells.append([(tx - g * 8 - 5, ty + 22), (tx - g * 8 + 5, ty + 22), (tx - g * 8 + 7, ty + 35), (tx - g * 8 - 7, ty + 35)])
        plate(ends, 0, ink=.85); plate(bells, 1.0, ochre=.7, umber=.55)
        flush()

    # --- 相輪 ---
    t = eave[4] - hh[4]
    plate([rect(cx - 36, t - 22, cx + 36, t + 2), blob(r, cx, t - 24, 24, 12, .02, flat=.55)], 1.5, umber=.6, ink=.55)
    cap([(cx - 36, t - 20), (cx - 30, t - 22), (cx - 22, t - 22)], 7, False); cap([(cx + 22, t - 22), (cx + 30, t - 22), (cx + 36, t - 20)], 7, False)
    plate([rect(cx - 4, t - 260, cx + 4, t - 30)], 0, ink=.85)
    rings, tops = [], []
    for k in range(9):
        y = t - 50 - k * 17; a = 30 - k * 1.7
        rings.append([(cx - a, y - 3), (cx - a * .5, y - 6), (cx + a * .5, y - 6), (cx + a, y - 3), (cx + a * .5, y + 3), (cx - a * .5, y + 3)])
        tops.append([(cx - a * .8, y - 5), (cx - a * .4, y - 9), (cx + a * .4, y - 9), (cx + a * .8, y - 5)])
    for g in (-1, 1): rings.append(S([(cx, t - 205), (cx + g * 24, t - 214), (cx + g * 12, t - 222), (cx + g * 28, t - 236), (cx + g * 10, t - 238), (cx + g * 14, t - 252), (cx, t - 246)]))
    rings += [blob(r, cx, t - 262, 9, 10, .02), blob(r, cx, t - 278, 7, 10, .02)]
    plate(rings, 1.0, umber=.6, ink=.55, ochre=.3); snow(s.mask(*tops, wobble=.5)); flush()

    # --- 石灯籠（右手前） ---
    lx, ly = 850, 1262
    parts = [rect(lx - 30, ly - 22, lx + 30, ly), rect(lx - 12, ly - 100, lx + 12, ly - 22), [(lx - 38, ly - 116), (lx + 38, ly - 116), (lx + 24, ly - 98), (lx - 24, ly - 98)], rect(lx - 26, ly - 158, lx + 26, ly - 116), [(lx - 56, ly - 156), (lx - 20, ly - 184), (lx + 20, ly - 184), (lx + 56, ly - 156)], blob(r, lx, ly - 192, 12, 10, .02)]
    for P in parts: m = s.mask(P, wobble=.5); s.paint(m, over=True, grain=0, baren=0, grey=.65, umber=.25, goma=.3); ink(P, 1.8)
    flush()
    plate([rect(lx - 13, ly - 150, lx + 13, ly - 124)], 1.4, yellow=.8, orange=.35)
    cap([(lx - 56, ly - 160), (lx - 28, ly - 176), (lx, ly - 186), (lx + 28, ly - 176), (lx + 56, ly - 160)], 17); cap([(lx - 34, ly), (lx, ly - 2), (lx + 34, ly)], 9, False)

    # --- 蛇の目傘の人 ---
    px, py = 232, 1272
    for dx in (-7, 16): s.paint(M([(px + dx - 6, py - 30), (px + dx + 5, py - 30), (px + dx + 7, py), (px + dx - 9, py + 2)]), over=True, ink=.9)
    coat = M(S([(px - 8, py - 128), (px - 30, py - 110), (px - 36, py - 66), (px - 44, py - 24), (px, py - 18), (px + 38, py - 25), (px + 28, py - 72), (px + 26, py - 112), (px + 8, py - 128), (px - 8, py - 128)]))
    s.paint(coat, over=True, grain=.14, ultra=.85, ink=.45); s.key(coat)
    s.key(s.strokes([S([(px - 4, py - 112), (px - 10, py - 70), (px - 16, py - 26)]), S([(px + 14, py - 108), (px + 6, py - 76), (px + 24, py - 66)])], 1.5, 1), lines=True)
    obi = M([(px - 33, py - 83), (px + 27, py - 87), (px + 28, py - 72), (px - 35, py - 68)]); s.paint(obi, over=True, ochre=.7); s.key(obi, 1.2)
    hair = M(blob(r, px - 3, py - 136, 17, 12, .03)); s.paint(hair, over=True, ink=.95)
    nape = M([(px - 9, py - 126), (px + 4, py - 126), (px + 3, py - 116), (px - 8, py - 116)]); s.paint(nape, over=True, coral=.25, ochre=.2)
    s.paint(M(rect(px - 19, py - 145, px + 8, py - 141)), over=True, red=.9)
    s.key(s.strokes([[(px + 20, py - 96), (px - 2, py - 172)]], 3.2, 3.2), lines=True)
    um = M(np.concatenate([S([(px - 104, py - 126), (px - 70, py - 172), (px - 4, py - 196), (px + 62, py - 176), (px + 96, py - 130)]), S([(px + 96, py - 130), (px + 48, py - 141), (px - 4, py - 138), (px - 58, py - 137), (px - 104, py - 126)])]))
    s.paint(um, over=True, grain=.16, red=.95, orange=.15)
    ring = s.mask(S([(px - 74, py - 146), (px - 40, py - 173), (px - 4, py - 180), (px + 34, py - 174), (px + 68, py - 149), (px + 30, py - 160), (px - 4, py - 162), (px - 40, py - 158)])); snow(ring & um)
    s.key(um, 2.2); s.key(s.strokes([[(px - 4, py - 194), (px + a, py - 137 + abs(a) * .09)] for a in (-82, -55, -28, 0, 28, 55, 80)], 1.2, 1.0), lines=True, ink=.6)
    cap([(px - 62, py - 171), (px - 34, py - 189), (px - 4, py - 196), (px + 28, py - 188), (px + 56, py - 174)], 9)
    s.paint(s.strokes([[(px + a, py + 14 + b), (px + a + 16, py + 12 + b)] for a, b in ((34, 8), (72, 24), (108, 26), (-52, 14))], 7, 5), cerulean=.45, grey=.2)
    s.key(s.strokes([S([(30, 1205), (110, 1196), (170, 1203)]), S([(430, 1238), (540, 1222), (660, 1232)]), S([(690, 1296), (790, 1284), (900, 1290), (975, 1278)])], 1.5, 1, swell=1), lines=True, ink=.45)

    # --- 左上の雪の松 ---
    limb = [([(-20, 215), (90, 228), (170, 205), (262, 232)], 24, 5), ([(80, 226), (130, 290), (205, 312)], 13, 4), ([(40, 216), (90, 150), (160, 128)], 11, 4)]
    br, e = s.branch(limb, wobble=1.); s.paint(br, over=True, grain=.3, umber=.65, ink=.5); s.key(br, 1.6)
    flush()
    for x, y, R in ((262, 232, 62), (188, 204, 52), (205, 314, 54), (120, 288, 46), (160, 126, 56), (80, 146, 50), (40, 222, 46)):
        fan = s.mask([(x + R * math.cos(a), y - R * .55 * math.sin(a)) for a in np.linspace(-.1, 3.24, 20)] + [(x, y + 8)])
        s.paint(fan, over=True, grain=0, baren=0, green=.6, ultra=.45, ink=.2)
        s.paint(s.strokes([[(x, y + 6), (x + R * 1.12 * math.cos(a), y - R * .62 * math.sin(a) + 3)] for a in np.linspace(-.2, 3.34, 21)], 1.5, .6), grain=0, baren=0, ink=.9, line=True)
        cap([(x - R * .9, y - 8), (x - R * .45, y - R * .28), (x, y - R * .32), (x + R * .45, y - R * .28), (x + R * .9, y - 8)], R * .34); flush()

    flush()
    # --- 降る雪（大小2段） ---
    for n, size in ((430, 2.5), (140, 4.3), (32, 6.4)):
        xy = np.stack([r.uniform(0, 1000, n), r.uniform(0, 1340, n)], 1); snow(s.dabs(xy, size, .2, 1.))

    seal = M(rect(910, 70, 944, 124)); snow(seal); s.paint(seal & ~s.strokes([[(917, 83), (937, 83)], [(927, 77), (927, 117)], [(917, 97), (937, 97)], [(917, 113), (937, 113)]], 2.4, 2.4), goma=.4, red=1)
    return s.frame(30)
