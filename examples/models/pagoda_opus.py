"""雪の五重塔: 四角い塔を立体のまま組み、斜めから見る。朱は塔に、藍は空に、白は紙のまま残す"""
from shapes import *
from woodblock import *
from space import *


def scene(seed=1, Z=None):
    s = Block(1000, 1450, seed, Z); r = s.r; hz = 940; v = View(s, hz, eye=7, f=2.25, cx=585); y0 = 80; x, y = s.x, s.y; ls = np.linspace
    co, si = np.cos(.56), np.sin(.56); N = dict(A=((-si, -co), (co, -si)), B=((co, -si), (si, co)))                 # 塔の2つの面: A 正面（左向き）, B 右の側面
    def p(f, a, w, z): n, t = N[f]; return tuple(v(w * (n[0] + a * t[0]), y0 + w * (n[1] + a * t[1]), z))             # 面 f の左右 a(-1〜1)、中心から w、高さ z (m) → 画面
    quad = lambda f, a0, a1, w, z0, z1, w1=None: [p(f, a0, w, z0), p(f, a1, w, z0), p(f, a1, w1 or w, z1), p(f, a0, w1 or w, z1)]
    hard = dict(wobble=.4); red = lambda d=0.: dict(coral=.72, red=.30, umber=.10 + .30 * d, ultra=.22 * d)
    # 空: 藍鼠の地に天ぼかし、裾は霞
    ground = y > 1104 + 7 * s.noise((300, 60)); sky = ~ground; s.paint(sky, grain=.26, cobalt=.22, grey=.26); s.paint(sky, grain=.30, baren=.09, ultra=.90 * ramp(700, 0, y + 16 * s.noise(220))**1.3, umber=.10 * ramp(500, 0, y))
    # 奥の杉木立: 2段、裾は霞に消す
    def cedar(a, b, h, w):
        k = ls(0, 1, 13); L = [(a + g * (w * u**.85 * (1 if j % 2 else .62) * r.uniform(.85, 1.12)), b - h + h * u + (5 if j % 2 else -3)) for g in (-1, 1) for j, u in enumerate(k)]; return L[:13] + L[13:][::-1]
    for n, h0, h1, k in ((17, 220, 360, .40), (15, 120, 230, .72)):
        T = s.mask(*[cedar(a, 1112, h, h * .17) for a, h in zip(ls(-10, 1010, n) + r.normal(0, 16, n), r.uniform(h0, h1, n))], wobble=1.5); s.paint(T, over=True, grain=.14, teal=.5 * k * ramp(1112, 960, y), ultra=.75 * k * ramp(1112, 930, y), grey=.30 * k); s.D[s.dabs(s.within(T & ~s.shift(T, 5, 9) & (y < 1060), 200), 5, flat=.45)] = 0
    # 雪の地面と基壇
    s.D[ground] = 0; s.paint(ground, grain=.10, cobalt=.24 * ramp(1330, 1450, y + 20 * s.noise(160)) + .12 * ramp(1180, 1104, y)); drift = [(smooth(q), g) for q, g in (([(-20, 1212), (180, 1190), (420, 1222), (700, 1262)], (640, 380)), ([(420, 1352), (700, 1300), (1020, 1310)], (430, 700)), ([(-20, 1384), (240, 1356), (460, 1392), (700, 1440)], (640, 380)))]
    for q, g in drift: d = y - np.interp(x, q[:, 0], q[:, 1]) - 2 * s.noise(40); s.paint(ground & (d > 0), grain=.1, cobalt=.28 * ramp(48, 0, d) * ramp(*g, x))
    for f, d in (('A', 0), ('B', 1)): m = s.mask(quad(f, -1, 1, 5.3, 0, 1.0), **hard); s.paint(m, over=True, grain=.2, grey=.42 + .2 * d, ultra=.14 + .2 * d); s.key(m, 1.6); s.key(s.strokes([[p(f, a, 5.3, .05), p(f, a, 5.3, .95)] for a in ls(-.75, .75, 5)] + [[p(f, -1, 5.3, .5), p(f, 1, 5.3, .5)]], 1., 1.), lines=True, ink=.6)
    top = s.mask([p('A', -1, 5.5, 1.), p('A', 1, 5.5, 1.), p('B', 1, 5.5, 1.), p('B', 1, 5.2, 1.5), p('A', 1, 5.2, 1.5), p('A', -1, 5.2, 1.5)], wobble=1.2, size=16); s.D[top] = 0; s.key(top, 1.5)
    for j in range(4): m = s.mask([p('A', a, 5.3 + .45 * (4 - j), z) for a, z in ((-.24, .25 * j), (.24, .25 * j), (.24, .25 * j + .25), (-.24, .25 * j + .25))], **hard); s.paint(m, over=True, cobalt=.12 + .05 * (j % 2), grey=.10); s.key(m, 1.1)
    # 塔: 5層をまとめて版にする。壁→建具→柱→組物→朱の軒→瓦→雪の屋根→高欄
    B = (3.4, 3.1, 2.8, 2.5, 2.2); E = (5.7, 10.2, 14.6, 18.9, 23.1); O = (6.9, 6.4, 5.9, 5.4, 5.0); FL = [1.2] + [q + 1.95 for q in E[:4]]; F = [(f, b, e, o, z0, e - 1.45, i) for i, (b, e, o, z0) in enumerate(zip(B, E, O, FL)) for f in 'BA']; side = [1, 0] * 5
    pt = lambda Ps: s.parts([dict(P=np.array(P), a=P[0], b=P[len(P) // 2]) for P in Ps], gap=0)
    W = pt([quad(f, -1, 1, b, z0 - .3, e - .4) for f, b, e, o, z0, wz, i in F]); d = W.pick(side); s.paint(W, over=True, grain=.08, ochre=.10, cobalt=.30 * d, grey=.16 * d)
    bay = lambda f, b, z0, wz, a0, a1, u0, u1: quad(f, a0, a1, b, z0 + u0 * (wz - z0), z0 + u1 * (wz - z0)); win = s.mask(*[bay(f, b, z0, wz, *g, .25, .85) for f, b, e, o, z0, wz, i in F for g in ((-.86, -.44), (.44, .86))], **hard); door = s.mask(*[bay(f, b, z0, wz, -.27, .27, 0, .88) for f, b, e, o, z0, wz, i in F], **hard)
    s.paint(win, over=True, green=.55, teal=.25, ultra=.3 * d); s.paint(door, over=True, umber=.62, sienna=.40, ultra=.35 * d); s.key(s.strokes([bay(f, b, z0, wz, a, a, .25, .85)[1:3] for f, b, e, o, z0, wz, i in F for g in (-.65, .65) for a in g + ls(-.16, .16, 5)] + [bay(f, b, z0, wz, 0, 0, 0, .88)[1:3] for f, b, e, o, z0, wz, i in F], 1.1, 1.1), lines=True)
    C = s.mask(*[quad(f, a - .055, a + .055, b, z0 - .2, wz) for f, b, e, o, z0, wz, i in F for a in (-.945, -.355, .355, .945)], *[quad(f, -1, 1, b, z + q, z + w) for f, b, e, o, z0, wz, i in F for z, q, w in ((wz, -.22, .05), (z0, -.05, .14))], **hard); s.paint(C, over=True, **red(d)); s.key(C, 1.1)
    K = pt([quad(f, -1, 1, b + .1, wz, e - .35, b + 1.5) for f, b, e, o, z0, wz, i in F]); d = K.pick(side); s.paint(K, over=True, umber=.55 + .2 * d, coral=.45, ultra=.30 + .2 * d)                 # 組物の暗がり
    m = s.strokes([L for f, b, e, o, z0, wz, i in F for a in ls(-.91, .91, 7) for L in ([p(f, a, b + .15 + 1.2 * u, wz + .1 + .8 * u) for u in (0, .5, 1)], [p(f, a - .09, b + .75, wz + .55), p(f, a + .09, b + .75, wz + .55)], [p(f, a - .13, b + 1.2, wz + .92), p(f, a + .13, b + 1.2, wz + .92)])], 4.6, 4.6); s.paint(m, over=True, **red(.6 * d)); s.key(m, .9)
    cz = lambda a: .80 * abs(a)**2.6; eave = lambda f, o, e, dz: [p(f, a, o, e + dz + cz(a)) for a in ls(-1, 1, 27)]; TW = [(b + .55, 1.95) for b in B[1:]] + [(.45, 3.5)]
    m = pt([eave(f, o, e, -.06) + eave(f, o, e, -.62)[::-1] for f, b, e, o, z0, wz, i in F]); s.paint(m, over=True, **red(.8 * m.pick(side))); s.key(m, 1.2); s.D[s.dabs(np.array([p(f, a, o, e - .44 + cz(a)) for f, b, e, o, z0, wz, i in F for a in ls(-.985, .985, 31)]), 5.2, vary=.1)] = 0
    m = pt([eave(f, o, e, .20) + eave(f, o, e, -.14)[::-1] for f, b, e, o, z0, wz, i in F]); s.paint(m, over=True, ink=.45, ultra=.45); s.key(m, 1.1); t = ls(0, 1, 10); q = lambda a, u, e, i: e + TW[i][1] * u**1.35 + cz(a) * (1 - u)**2 + .22 * (1 - u)
    lump = lambda n: np.convolve(r.normal(0, .11, n + 4), np.ones(3) / 1.7, 'same')[2:-2]; S = pt([[p(f, a, o + .06, q(a, 0, e, i) - .08 + g) for a, g in zip(ls(-1, 1, 41), lump(41))] + [p(f, 1, o + (TW[i][0] - o) * u, q(1, u, e, i)) for u in t] + [p(f, -1, o + (TW[i][0] - o) * u, q(-1, u, e, i)) for u in t[::-1]] for f, b, e, o, z0, wz, i in F]); d = S.pick(side)
    yt, yb = S.pick([p(f, 0, TW[i][0], q(0, 1, e, i))[1] for f, b, e, o, z0, wz, i in F]), S.pick([p(f, 0, o, e)[1] for f, b, e, o, z0, wz, i in F]); s.paint(S, over=True, grain=.1, cobalt=.30 * d + .36 * np.clip((yt + .55 * (yb - yt) - y) / (.55 * (yb - yt) + 2), 0, 1), grey=.10 * d); s.key(S, 1.9)
    s.key(s.strokes([[p(f, a, o + (TW[i][0] - o) * u, q(a, u, e, i) - .02) for u in (.03, .03 + g)] for f, b, e, o, z0, wz, i in F for a, g in zip(ls(-.93, .93, 24), r.uniform(-.10, .20, 24)) if g > .03], 1.3, .6), lines=True, ink=.6)
    rail = lambda w, z: [p('A', -1.04, w, z), p('A', 1, w, z), p('B', 1.04, w, z)]; m = s.strokes([rail(B[i] + .72, FL[i] + z) for i in range(1, 5) for z in (.12, .42, .78)] + [[p(f, a, B[i] + .72, FL[i] - .1), p(f, a, B[i] + .72, FL[i] + .88)] for i in range(1, 5) for f in 'AB' for a in (-1, -.5, 0, .5, 1)], 3.4, 3.4, wobble=.3); s.paint(m, over=True, **red()); s.key(m, .9)
    # 相輪: 露盤・伏鉢・九輪・水煙・宝珠
    ax = lambda z, w=0.: (v(w, y0, z)[0], v(w, y0, z)[1]); el = lambda z, w, h: [(ax(z, w * np.cos(a))[0], ax(z + h * np.sin(a))[1]) for a in ls(0, 6.283, 26)[:-1]]
    sp = s.mask([ax(26.3, -.62), ax(26.3, .62), ax(27.2, .62), ax(27.2, -.62)], el(27.5, .55, .42), [ax(27.4, -.09), ax(27.4, .09), ax(35., .05), ax(35., -.05)], *[el(28.5 + .47 * i, .86 - .045 * i, .13) for i in range(9)], smooth([ax(32.7, -.12), ax(33.2, -.55), ax(34.2, -.10), ax(34.9), ax(34.2, .10), ax(33.2, .55), ax(32.7, .12)], closed=True), el(34.9, .17, .17), el(35.35, .13, .18), **hard)
    s.paint(sp, over=True, ochre=.62, umber=.16, sap=.16); s.key(sp, 1.2); cap = s.mask([ax(27.1, -.72), ax(27.1, .72), ax(27.42, .5), ax(27.42, -.5)], wobble=.8); s.D[cap] = 0; s.key(cap, 1.2)
    # 右手前の石灯籠
    a, b, h = 868, 1322, 172; T = lambda *P: [(a + X * h, b - q * h) for X, q in P]; G = [T((-.24, 0), (.24, 0), (.20, .10), (-.20, .10)), T((-.085, .10), (.085, .10), (.075, .46), (-.075, .46)), T((-.12, .46), (.12, .46), (.21, .56), (-.21, .56)), T((-.13, .56), (.13, .56), (.13, .74), (-.13, .74)), T((-.33, .74), (.33, .74), (.12, .90), (-.12, .90))]
    m = s.mask(*G, **hard); s.paint(m, over=True, grain=.25, grey=.55, ultra=.18 + .22 * ramp(a - 10, a + 40, x)); g = s.mask(T((-.065, .59), (.065, .59), (.065, .71), (-.065, .71)), **hard); s.paint(g, over=True, yellow=.75, orange=.25)
    s.key(pt(G), 1.7)
    s.key(g, 1.2); c = s.mask(smooth(T((-.38, .75), (-.33, .86), (-.14, .98), (-.05, 1.05), (.05, 1.05), (.14, .98), (.33, .86), (.38, .75), (0, .79)), closed=True), smooth(T((-.24, .10), (0, .17), (.24, .10), (0, .08)), closed=True), wobble=1.); s.D[c] = 0; s.paint(c, cobalt=.30 * ramp(a, a + 60, x)); s.key(c, 1.8)
    # 傘の人: 足跡をたどって塔へ
    a, b, h = 412, 1318, 104; T = lambda *P: [(a + X * h, b - q * h) for X, q in P]; m = s.mask(T((-.13, .74), (.12, .75), (.19, .40), (.17, .08), (-.17, .08), (-.19, .40)), wobble=.5); s.paint(m, over=True, ultra=.85, cobalt=.3); s.key(m, 1.4); o = s.mask(T((-.165, .50), (.165, .50), (.17, .39), (-.17, .39)), **hard); s.paint(o, over=True, ochre=.6, coral=.2); s.key(o, 1.)
    s.paint(s.mask(T((-.13, .08), (-.03, .08), (-.03, 0), (-.14, 0)), T((.03, .08), (.13, .08), (.14, .02), (.04, .02)), **hard), over=True, umber=.8, ink=.3); d = ls(3.28, 6.14, 25); rim = lambda k: [(k * .62 * np.cos(q) + .03, .76 - .46 * k * np.sin(q)) for q in d]; um = s.mask(T(*rim(1.), *[(X, .76 - .05 * abs(np.sin(X * 18))) for X in ls(.62, -.58, 17)]), **hard); s.paint(um, over=True, ochre=.62, coral=.30, umber=.12); s.key(um, 1.7)
    s.key(s.strokes([smooth(T((.03, 1.22), (.03 + .42 * X, 1.10), (.03 + .62 * X, .78 + .12 * (1 - abs(X))))) for X in ls(-.85, .85, 7)], 1.1, 1.1) & um, lines=True); c = s.mask(smooth(T((-.44, 1.02), (-.25, 1.19), (.03, 1.27), (.32, 1.18), (.47, 1.03), (.22, 1.08), (.03, 1.04), (-.18, 1.09)), closed=True), wobble=.8); s.D[c] = 0; s.key(c, 1.4)
    ft = [(412 - 26 * np.sin(q * 1.9) - 40 * q + (6 + 5 * q) * (-1)**j, 1334 + 104 * q) for j, q in enumerate(ls(0, 1.05, 11))]; s.paint(s.mask(*[blob(r, X, Y, 5 + 5 * (Y - 1330) / 110, flat=.5) for X, Y in ft]), cobalt=.5, ultra=.2)
    # 左手前の松: 雪を載せた枝が画面を縁どる
    limb = [([(52, 1470), (70, 1240), (60, 1010), (84, 800), (68, 600), (84, 430)], 70, 22), ([(80, 860), (170, 812), (262, 822)], 26, 7), ([(70, 1060), (150, 1030), (236, 1050)], 24, 7), ([(72, 640), (150, 588), (232, 592)], 24, 6), ([(80, 450), (150, 400), (206, 396)], 18, 6), ([(84, 440), (40, 370), (-20, 350)], 18, 6)]; br, e = s.branch(limb, wobble=1.)
    s.D[br] = 0; s.paint(br, grain=.3, umber=.45 + .4 * e, sienna=.35, ultra=.25 * e); s.key(br, 2.3); s.key(s.strokes([[(q, w), (q + r.normal(8, 4), w + r.normal(12, 4))] for q, w in s.within(br, 60)], 1.6, .8), lines=True, ink=.7); c = br & ~s.shift(br, -9, 3) & (s.noise((26, 70)) > -.35) & (x > 60) & (y > 460); s.D[c] = 0; s.key(s.tidy(c, 60, None), 1.2)
    tf = [(q + r.normal(0, 6), w + r.normal(0, 5), R) for q, w, R in ((270, 812, 50), (206, 796, 56), (140, 806, 52), (240, 1046, 48), (176, 1024, 54), (122, 1040, 46), (236, 588, 46), (176, 574, 54), (112, 596, 50), (206, 394, 42), (150, 384, 52), (92, 402, 50), (30, 352, 54), (84, 330, 48), (20, 604, 50), (16, 838, 52), (22, 1050, 50))]
    tf = sorted(tf, key=lambda k: k[1]); u = ls(-1, 1, 15); pad = pt([[(q + R * math.cos(t) * k, w + 4 - R * .72 * math.sin(t) * k) for t, k in zip(ls(-.35, 3.49, 27), 1 + .09 * (-1.)**np.arange(27))] for q, w, R in tf]); s.paint(pad, over=True, grain=.1, green=.60, teal=.2, ultra=.50 * np.clip((y - pad.pick([w - .3 * R for q, w, R in tf])) / 32, 0, 1))
    s.key(s.strokes([[(q + 5 * math.cos(t), w + 4 - 4 * math.sin(t)), (q + R * k * math.cos(t), w + 4 - R * .74 * k * math.sin(t))] for q, w, R in tf for t, k in zip(ls(-.34, 3.48, 27), r.uniform(.88, 1.05, 27))], 1.5, .8), lines=True)
    c = pt([[(q + R * .86 * k, w - R * .30 - R * .52 * np.sqrt(max(1 - k * k, 0)) * r.uniform(.93, 1.06)) for k in u] + [(q + R * .86 * k, w - R * .30 + R * .16 * np.sin(k * 7 + q) * (1 - k * k) + R * .10 * (1 - k * k)) for k in u[::-1]] for q, w, R in tf]); s.paint(c, over=True, cobalt=.28 * np.clip((x - c.pick([q for q, w, R in tf])) / 50, 0, 1)); s.key(c, 1.6)
    # 降る雪: 大きさを3段に。落款
    far = s.close(s.mask([p('A', -1, 6.9, 1.), p('B', 1, 6.9, 1.), p('B', 1, 5., 24.), v(0, y0, 35.4), p('A', -1, 5., 24.)]), 3); fall = (.4 + .6 * (y < 1120)) * (1 - .72 * far)
    for n, w in ((420, 3.4), (190, 5.4), (34, 8.0)): s.D[s.dabs(s.within(fall, n), w, vary=.25, flat=.88)] = 0
    m = s.mask([(912, 92), (950, 92), (950, 222), (912, 222)], wobble=1); s.D[m] = 0; k = s.strokes([[(920, 112), (942, 112)], [(931, 104), (931, 146)], [(921, 128), (941, 128)], [(918, 146), (944, 146)], [(920, 170), (942, 170)], [(924, 162), (924, 208)], [(938, 162), (938, 208)], [(920, 190), (942, 190)], [(918, 208), (944, 208)]], 2.4, 2.4); s.paint(m & ~k, goma=.4, red=1)
    return s.frame(26)
