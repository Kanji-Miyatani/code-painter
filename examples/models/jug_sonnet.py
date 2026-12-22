from shapes import *
from oil import *
from space import Lathe


def scene(seed=1, Z=None):
    s = Canvas(1200, 800, seed, Z, ground=dict(sienna=1, ultra=.25), tone=.5); r = s.r
    back = 556; front = 728; light = (-.72, -.50, .48)
    L = ramp(1100, 100, s.x + .45 * s.y + 70 * s.noise(220))
    win = (s.x < 800) & (s.y < back - 24)
    wall = (s.x >= 800) & (s.y < back)
    # inner wall: warm dark, lighter near window
    s.paint(wall, 'thin', size=70, umber=.8, ultra=.35, sienna=.2)
    s.paint(wall, size=(58, 30), flow=1.45 + .25 * s.noise(200), broken=.05, umber=.65, teal=.30, ochre=.22 + .5 * ramp(1100, 800, s.x), white=.10 + .30 * ramp(1150, 800, s.x))
    # outside: sky and soft garden
    s.paint(win, size=(56, 30), flow=-.45 + .08 * s.noise(300), broken=.008, mixed=.1, warm=.6, white=1.3, cerulean=.10 + .16 * ramp(380, 0, s.y), yellow=.03 + .06 * ramp(60, 380, s.y))
    garden = s.mask(np.concatenate([smooth([(0, 330), (90, 270), (170, 320), (250, 350), (340, 300), (430, 345), (520, 380), (640, 320), (720, 290), (800, 315)]), [(800, back), (0, back)]]), wobble=8, size=20) & win
    s.paint(garden, size=(38, 20), edge=.45, broken=.12, sap=.28, leaf=.22, cerulean=.18, white=.75 + .2 * s.noise(60))
    low = garden & (s.y + 45 * s.noise(80) > 420)
    s.paint(low, size=(30, 16), edge=.45, broken=.15, sap=.55, teal=.18, ochre=.2, white=.40)
    s.touch([[(x, y), (x + r.uniform(4, 12), y - r.uniform(3, 9))] for x, y in zip(r.uniform(10, 780, 90), r.uniform(320, 480, 90))], 13, load=1., yellow=.3, leaf=.3, white=.9)
    s.paint(win & (s.y > 500), size=(24, 12), flow=0., edge=.3, ochre=.3, white=.9, cobalt=.12)
    # window frame and mullions (backlit, cool)
    def bar(pts, lit=0.):
        m = s.mask(pts, wobble=.6); d = pts[1][0] - pts[0][0] < pts[2][1] - pts[1][1]
        s.paint(m, size=(20, 10), flow=1.571 if d else 0., edge=0, broken=.03, white=.62 + lit, ochre=.18, cobalt=.20 - lit * .2, umber=.10)
        return m
    bar([(0, 0), (34, 0), (34, back), (0, back)])
    bar([(296, 0), (324, 0), (324, back - 20), (296, back - 20)])
    bar([(34, 196), (770, 196), (770, 220), (34, 220)])
    bar([(766, 0), (822, 0), (822, back), (766, back)], .2)
    s.paint(s.mask([(822, 0), (846, 0), (846, back), (822, back)], wobble=.6), size=12, flow=1.571, edge=0, umber=.8, ultra=.3, white=.12)
    bar([(0, back - 34), (822, back - 34), (822, back - 4), (0, back - 4)], .1)
    for x0, x1 in ((322, 326), (34, 39)):
        s.paint(s.mask([(x0, 0), (x1, 0), (x1, back - 34), (x0, back - 34)]), size=5, flow=1.571, edge=0, umber=.5, cobalt=.4, white=.45)
    # linen curtain at the right
    cur = s.mask(np.concatenate([smooth([(1010, -10), (1000, 170), (950, 330), (1010, 450), (975, 620), (990, 690)]), [(1210, 700), (1210, -10)]]), wobble=3)
    fold = np.sin((s.x - 0.10 * s.y + 25 * s.noise(160)) / 21)
    s.paint(cur, size=(40, 20), flow=1.66, edge=.1, broken=.04, ochre=.14, umber=.05 + .22 * ramp(.1, -.9, fold), white=.65 + .9 * ramp(-.4, 1, fold), cobalt=.20 * ramp(.2, -1, fold))
    # sill: top and front face
    top = (s.y >= back - 6) & (s.y < front)
    s.paint(top, size=(56, 28), flow=.02 * s.noise(200), edge=0, broken=.06, white=.25 + .95 * L, ochre=.45, sienna=.14 + .12 * (1 - L), cobalt=.20 * (1 - L))
    face = s.y >= front
    s.paint(face, size=(44, 22), flow=0., edge=0, broken=.05, sienna=.6, umber=.5 + .25 * (1 - L), ochre=.3, white=.10 + .2 * L)
    s.paint(s.mask([(0, front - 2), (1200, front - 2), (1200, front + 7), (0, front + 7)], wobble=.5), size=7, flow=0., edge=0, broken=.04, white=.8, ochre=.4, sienna=.08)
    s.touch([[(0, front + 16), (1200, front + 16)]], 5, umber=1, ultra=.4)

    # jug
    JX, JB, JH = 520, 674, 420
    jug = Lathe(s, JX, JB, JH, [.175, .150, .122, .125, .165, .235, .285, .300, .280, .225, .175, .185], tilt=(.14, .11), light=light)
    ytop = JB - JH
    spout = s.mask(smooth([(JX - 62, ytop + 2), (JX - 104, ytop - 8), (JX - 120, ytop - 4), (JX - 92, ytop + 22), (JX - 66, ytop + 52), (JX - 50, ytop + 40)], 5, True), wobble=.6) & ~jug.mouth
    handle = jug.handle(.40, .93, .25, .068)
    # apples
    A = [(352, 700, 128, -.20), (712, 690, 140, .15), (838, 660, 116, -.08), (650, 724, 108, .5)]
    ap = [s.mask(turned(x, b, h, 'apple', lean=ln), wobble=.8) for x, b, h, ln in A]
    # cast shadows first
    for m, dx in [(jug.mask | handle, .75)] + [(a, .8) for a in ap]:
        s.paint(s.cast(m, dx=dx, flat=.22) * top, size=(30, 14), flow=.05, edge=.25, cover=1., load=.8, umber=.75, ultra=.55, madder=.15, sienna=.2, white=.12)

    sh = jug.shade
    s.paint(handle, size=(16, 8), edge=0, cobalt=.6, ultra=.6, umber=.3, white=.1)
    lit, dk = ramp(.52, .10, sh), ramp(.30, .72, sh)
    s.paint(jug, size=(46, 24, 11), edge=0, broken=.025, cobalt=.9 - .5 * dk, ultra=.2 + .7 * dk, umber=.65 * dk + .3 * ramp(.75, 1, sh), ink=.25 * dk, cerulean=.45 * lit, teal=.15 * lit, white=1.3 * lit + .12 * (1 - dk))
    s.paint(spout, size=(18, 9), flow=.7, edge=0, cobalt=.8, ultra=.3, white=.35)
    s.paint(jug.mouth, size=14, flow=0., edge=0, ultra=1, umber=.9, ink=.2)
    s.paint(jug.rim, size=6, edge=0, cobalt=.6, white=.55)
    s.touch([[tuple(p) for p in jug.ring(u)[2:28]] for u in (.20,)], 6, ultra=1, umber=.5)
    s.touch([[(JX + a, ytop + 6), (JX + a * .9, ytop + 11)] for a in (-60,)], 6, white=1, cerulean=.3)
    s.touch([smooth([(JX - 118, ytop - 5), (JX - 95, ytop - 6), (JX - 64, ytop + 4)])], 5, load=1.2, white=1, cerulean=.3)
    # reflected window on the glaze
    s.touch([smooth([(JX - 74, JB - 210), (JX - 89, JB - 165), (JX - 85, JB - 112)])], 21, load=1.3, white=1, cerulean=.18)
    s.touch([smooth([(JX - 49, JB - 204), (JX - 58, JB - 164), (JX - 56, JB - 130)])], 8, load=1.2, white=1, cerulean=.3)
    s.touch([[(JX - 33, ytop + 70), (JX - 35, ytop + 112)]], 8, load=1.1, white=1, cerulean=.35)
    s.touch([smooth([(JX + 106, JB - 160), (JX + 108, JB - 110), (JX + 86, JB - 66)])], 9, cobalt=.6, teal=.3, white=.45)
    s.touch([smooth([tuple(p) for p in [(jug.x + jug._R(.93) + 12, JB - .945 * JH), (JX + 140, JB - .89 * JH), (JX + 168, JB - .75 * JH)]])], 5, white=.8, cobalt=.6)

    for k, ((x, b, h, ln), m) in enumerate(zip(A, ap)):
        f = s.form(m, light=light)
        lit, dk = ramp(.55, .05, f), ramp(.34, .70, f)
        s.paint(m, size=(30, 16, 8), edge=0, broken=.04, red=1 - .55 * dk, orange=1.0 * lit, yellow=1.2 * lit**1.5 * (.4 + ramp(-.3, 1, s.noise(30))), white=.18 * lit, madder=.12 + 1.0 * dk, ultra=.45 * dk, umber=.45 * ramp(.6, .9, f))
        cy = b - h * .93; s.touch([[(x - 18 + ln * 30, cy + 5), (x + ln * 30, cy + 10), (x + 16 + ln * 30, cy + 5)]], 8, madder=1, umber=.6)
        s.touch([smooth([(x + ln * 30, cy + 9), (x + ln * 50 + 3, cy - 12), (x + ln * 60 + 12, cy - 26)])], 6, umber=1, sienna=.4)
        s.touch([[(x - h * .30, b - h * .66), (x - h * .17, b - h * .73)]], h * .085, load=1.3, white=1, yellow=.2)
        s.touch([smooth([(x + h * .36, b - h * .30), (x + h * .25, b - h * .14), (x + h * .08, b - h * .08)])], 5, orange=.6, red=.5, white=.2)
    lf = s.parts([leaf(r, 850, 548, 62, -.35, width=.5)]); s.paint(lf, size=(10, 5), flow=-.35, edge=0, sap=.9, ultra=.2, ochre=.3, white=.1); s.touch([[(852, 548), (904, 529)]], 3, leaf=.6, yellow=.4, white=.4)
    return s
