"""桜の枝: 立体で組んだ花・マスキング・花の間を塗る"""
from shapes import *
from watercolor import *


def scene(seed=1, Z=None):
    s = Sheet(1200, 800, seed, Z); r = s.r
    limbs = [([(1240, 40), (1060, 120), (900, 150), (740, 250), (560, 290), (400, 390)], 40, 5), ([(900, 150), (780, 90), (640, 100), (520, 50)], 16, 4), ([(740, 250), (690, 360), (700, 470)], 14, 3), ([(1060, 120), (1020, 250), (1060, 370)], 15, 3)]
    spots = [(1040, 170, 4), (900, 190, 5), (760, 270, 5), (640, 110, 4), (560, 300, 5), (410, 390, 3), (700, 460, 4), (1050, 360, 4), (520, 60, 2)]
    parts, tone, stems, cores, calyx = [], [], [], [], []
    for x, y, n in spots:
        for a in np.linspace(-1.2, 1.2, n) + r.normal(0, .15, n) + math.pi / 2:
            l, R = r.uniform(44, 84), r.uniform(48, 62); ex, ey = x + math.cos(a) * l, y + math.sin(a) * l * .8 - 8; stems.append(smooth([(x, y), ((x + ex) / 2, (y + ey) / 2 - 7), (ex, ey)]))
            if r.random() < .2: p = bud(r, ex, ey, R * .55, a); calyx.append(blob(r, ex, ey, R * .13)); c = .5
            else:
                v = r.uniform(.15, 1.25); p, core = flower(r, ex, ey, R, (math.cos(a) * (1.25 - v), math.sin(a) * (1.1 - v), v)); cores.append(core); c = r.choice([.03, .06, .11, .2])
            parts += p; tone += [c] * len(p)
    f = s.parts(parts, gap=2.3); F = f.mask.astype('float32')
    # 鉛筆の当たり。空と、湿った紙に置いた奥の花。手前の花は白く抜く
    s.pencil(s.trace(f, keep=.4, piece=(30, 90)), .6, 1.1)
    back = s.mask(*[p['P'] for x, y, n in spots for _ in range(n) for p in flower(r, x + r.normal(0, 60), y + 30 + r.normal(0, 50), r.uniform(36, 54), (r.normal(0, .6), .3, 1))[0]], wobble=0); near = s.blur(F, 14)
    sky = ramp(620, 60, s.y + 90 * s.noise(260)); s.paint(sky, 'wash', bloom=8, cerulean=.42 * ramp(-1.3, 1.5, s.noise(240)) * (1 - .8 * near), cobalt=.24 * ramp(-.2, 2, s.noise(190)) * (1 - .7 * near)); s.lift(back, .5).lift(s.blur(f.mask, .8), .82)
    s.paint(s.fade(back, ramp(-.3, .4, s.noise(70)), 9) * ~f.mask, ragged=.5, rose=.17, coral=.05, violet=.07 * ramp(-.5, 1.5, s.noise(120)))
    # 花びら: 付け根を濃く、縁は乾いて溜まる
    c = f.pick(tone) * (1 + f.pick(r.normal(0, .3, f.n))) + f.pick(r.uniform(.06, .32, f.n)) * np.exp(-(f.u / .3)**2); s.paint(f.mask, rose=c.clip(.012), coral=c * .2, violet=.03 * f.pick(r.uniform(0, 1, f.n)))
    s.paint(f.mask & (s.noise(54, 1) + .9 * np.abs(f.v) - .35 * f.u > .75), rose=.08, violet=.03)
    gap = ~f.mask & (s.blur(F, 12) > .5) & (edt(~f.mask) > 1.9 * s.Z); s.paint(gap, rose=.5 + .15 * s.noise(30), madder=.12, violet=.06)
    # 枝・花柄・がく・おしべ
    b, e = s.branch(limbs); b &= s.blur(F, 1.2) < .35; n = s.noise(44); s.paint(b, sienna=.2 + .5 * e + .14 * n, ultra=.1 + .55 * e - .16 * n, umber=.2 * e); s.paint(b & (e + .2 * s.noise(9) > .62), ultra=.36, umber=.42)
    s.paint(s.strokes(stems, 2.2, 1.8) & (s.blur(F, 1) < .45), 'dab', sap=.5, madder=.3); s.paint(s.mask(*calyx), 'dab', madder=.6, sap=.3)
    st = [stamens(r, k) for k in cores]; s.paint(s.strokes([l for a, _ in st for l in a], 1, .8), 'dab', rose=.36); s.paint(s.dabs([t for _, a in st for t in a], 1.9, .3), 'dab', madder=.75 * ramp(.5, -.4, s.noise(24)), ochre=.9)
    s.paint(s.dabs(np.stack([r.uniform(200, 1100, 26), r.uniform(480, 760, 26)], 1), 4.5, .6, .55) & ~f.mask, rose=.28)
    return s
