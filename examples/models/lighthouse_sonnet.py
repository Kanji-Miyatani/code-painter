from shapes import *
from watercolor import *
from space import *


def scene(seed=1, Z=None):
    s = Sheet(1200, 800, seed, Z); r = s.r; hz = 540
    v = View(s, hz, eye=5, f=1.1, cx=600, sun=(-.72, -.35, .60))
    S = smooth
    # hill: grass top and rocky cliff
    top = S([(330, 650), (420, 570), (500, 515), (590, 455), (680, 405), (750, 388), (850, 386), (930, 400), (1030, 392), (1130, 372), (1240, 360)])
    left = [(468, 830), (455, 772), (418, 752), (412, 712), (372, 700), (358, 668)]
    hill = s.mask(np.concatenate([top, [(1240, 830)], left]), wobble=3, size=14)
    cliff_edge = S([(345, 640), (430, 612), (500, 628), (560, 600), (640, 615), (720, 660), (800, 668), (870, 720), (960, 735), (1060, 790), (1100, 830)])
    rock = s.mask(np.concatenate([cliff_edge, [(1100, 830)], left]), wobble=6, size=14) & hill
    grass = hill & ~rock
    # lighthouse
    x0, base, H = 765, 398, 280
    tower = Lathe(s, x0, base, H, [.075, .083, .092, .102, .114, .128, .145], tilt=(-.10, -.22), light=v.light)
    top_y = base - H
    gal = Lathe(s, x0, top_y + 4, 17, [.95 * 1.25, 1.2], tilt=-.24, light=v.light)
    lan = Lathe(s, x0, top_y - 13, 40, [.56, .58], tilt=-.26, light=v.light)
    cap = Lathe(s, x0, top_y - 52, 36, [.04, .10, .35, .62, .80], tilt=-.26, light=v.light)
    rod = s.strokes([[(x0, top_y - 86), (x0, top_y - 110)]], 3.5, 2)
    light_all = tower.mask | gal.mask | lan.mask | cap.mask | rod
    # keeper's house
    wall = s.mask([(838, 340), (940, 340), (940, 396), (838, 396)], wobble=.5)
    side = s.mask([(940, 340), (978, 330), (978, 386), (940, 396)], wobble=.5)
    roof = s.mask([(826, 344), (862, 303), (948, 303), (952, 344)], wobble=.5)
    roofs = s.mask([(948, 303), (988, 326), (980, 334), (940, 344), (952, 344)], wobble=.5)
    house = (wall | side | roof | roofs) & ~light_all
    built = light_all | house
    sea = (s.y > hz) & ~hill & ~built

    # --- sky ---
    cl = []
    for cx, cy, w, hh, n in ((190, 440, 330, 270, 34), (400, 500, 240, 110, 14), (50, 500, 200, 120, 12), (1110, 505, 230, 100, 12)):
        cl += crown(r, cx, cy, w, hh, n, .22)
    C, c = s.lumps(cl, rough=.22, size=18, light=(-.6, -.75, .35))
    C &= (s.y < hz) & ~built
    s.pencil(s.trace(tower.mask, keep=.8) + s.trace(house, keep=.6) + s.trace(hill, keep=.35) + s.trace(C, keep=.15), dark=.6)
    sky = (s.y < hz) & ~C & ~built & ~hill
    g = ramp(hz, 0, s.y)
    s.paint(sky * (.35 + .65 * g), 'wash', bloom=3, gran=.3, cerulean=.55, cobalt=.20)
    s.paint(sky * ramp(.35, 1, g), 'wet', blur=4, inside=sky, cobalt=.45, ultra=.18)
    s.paint(sky * ramp(.75, 1, g), 'wet', blur=4, inside=sky, ultra=.20, cobalt=.10)
    s.paint(C * ramp(.42, .85, c), 'wet', blur=6, inside=C, cobalt=.20, violet=.12, grey=.10)
    s.paint(C * ramp(.68, .98, c), 'wet', blur=4, inside=C, cobalt=.18, violet=.12)
    s.paint(C * ramp(440, 540, s.y), 'wet', blur=5, inside=C, coral=.09, ochre=.08)

    # --- sea ---
    d = ramp(hz, 800, s.y)
    s.paint(sea, 'wash', gran=.2, cerulean=.45, cobalt=.42 - .15 * d, teal=.12 + .4 * d)
    s.paint(sea * ramp(hz + 90, hz, s.y), layers=2, inside=sea, ultra=.42, cobalt=.25)
    waves = sea & (s.noise((90, 5), 3, .6) + .5 * d > .75)
    s.paint(waves, ragged=.3, ultra=.45, teal=.2, umber=.06)
    s.scrape([[(x, y), (x + L, y + r.normal(0, .8))] for x, y, L in zip(r.uniform(0, 420, 150), hz + 6 + r.beta(1.2, 2.2, 150) * 250, r.uniform(5, 26, 150))], 2.2, .5, .9)

    far = s.mask(S([(20, hz + 1), (70, hz - 12), (120, hz - 22), (180, hz - 14), (250, hz - 26), (330, hz - 10), (420, hz + 1)]))
    s.lift(far, .5); s.paint(far, cobalt=.38, violet=.18, sap=.10)

    # --- grass ---
    s.lift(hill & ~built, 1.)
    s.paint(grass & ~built, gran=.25, yellow=.50, sap=.30 + .15 * ramp(420, 700, s.y), leaf=.15)
    slope = grass * ramp(0, 1.2, s.noise((140, 45)) + (s.x - 800) / 260) * ramp(380, 460, s.y) * ~built
    s.paint(slope, layers=2, inside=grass & ~built, sap=.45, green=.20, cobalt=.12)
    deep = grass & (s.noise((70, 30)) + 1.6 * ramp(930, 1180, s.x) + .7 * ramp(520, 700, s.y) > 2.0) & ~built
    s.paint(deep, ragged=.4, green=.30, ultra=.30, umber=.20)
    path = s.mask(np.concatenate([S([(775, 398), (745, 430), (815, 475), (770, 540), (690, 590), (690, 640)]), S([(745, 645), (740, 600), (835, 545), (878, 472), (790, 430), (792, 398)])]), wobble=2) & grass & ~built
    s.lift(path, .92); s.paint(path, ochre=.18, coral=.08); s.paint(path & (s.x > 790 + 0 * s.y) & (s.noise(30) > .2), 'soft', violet=.12, sienna=.06)
    tuft = s.strokes([S([(x, y), (x + r.normal(0, 3), y - k * .6), (x + r.normal(4, 7), y - k)]) for x, y, k in zip(r.uniform(420, 1190, 420), r.uniform(420, 730, 420), r.uniform(6, 20, 420))], 2.6, .6) & grass & ~built & ~path
    s.paint(tuft * ramp(420, 660, s.y), 'dab', sap=.55, green=.2, umber=.2)

    # --- rock ---
    s.paint(rock, gran=.6, ochre=.28, sienna=.12, grey=.10, violet=.06)
    B = []
    for x, y, w, h, n in ((400, 690, 110, 90, 9), (470, 690, 150, 130, 12), (455, 775, 110, 90, 8), (600, 680, 170, 110, 12), (570, 775, 200, 120, 12), (730, 745, 190, 140, 14),
                          (860, 790, 170, 110, 10), (980, 815, 180, 90, 9), (680, 800, 140, 80, 8)):
        B += crown(r, x, y, w, h, n, .25)
    K, k = s.lumps(B, rough=.55, size=26, light=(-.65, -.7, .3))
    K &= rock
    a1, b1 = s.values(k, (.46, .72), 4, 80, K)
    s.paint(a1, ragged=.3, sienna=.26, violet=.30, cobalt=.18)
    s.paint(b1, layers=2, inside=rock, violet=.20, ultra=.40, umber=.40)
    crack = s.strokes([S([(x, y), (x + r.normal(8, 8), y + L * .5), (x + r.normal(12, 12), y + L)]) for x, y, L in zip(r.uniform(400, 1000, 34), r.uniform(640, 770, 34), r.uniform(18, 60, 34))], 3.2, .6, wobble=2) & rock
    s.paint(crack, 'dab', umber=.55, ultra=.4)
    s.paint(rock * ramp(720, 800, s.y), 'wet', blur=4, inside=rock, ultra=.3, umber=.2)
    lip = s.strokes([cliff_edge], 9, 7, wobble=3) & hill
    s.paint(lip & (s.noise(20) > -.5), 'dab', ultra=.3, umber=.4, sap=.3)
    # foam
    shore = [(342, 646), (352, 672), (370, 704), (406, 715), (412, 752), (450, 776), (462, 800)]
    foam = s.mask(*[blob(r, x + r.normal(-6, 8), y + r.normal(0, 7), r.uniform(5, 14), flat=.55, rough=.4) for x, y in S(shore)[::2]], wobble=4, size=8)
    s.lift(foam, 1.); s.paint(foam & (s.noise(9) > .5), 'soft', cerulean=.22)

    # --- lighthouse ---
    s.lift(built, 1.)
    sh = tower.shade
    s.paint(tower.mask * ramp(.28, .9, sh), 'wet', blur=2, inside=tower.mask, cobalt=.30, violet=.22)
    s.paint(tower.mask & (sh > .62), layers=2, inside=tower.mask, cobalt=.22, violet=.18, umber=.08)
    s.paint(tower.mask * ramp(.3, 0, sh), 'soft', yellow=.07, coral=.05)
    for u0, u1 in ((.60, .74),):
        b = tower.band(u0, u1); s.paint(b, over=True, red=.62 + .2 * sh, madder=.1 + .4 * sh, orange=.2 * (1 - sh), ultra=.25 * ramp(.5, .9, sh))
    for a0, u0, a1, u1 in ((-.38, .0, .0, .13), (-.3, .34, -.08, .43), (-.3, .80, -.1, .87)):
        s.paint(tower.patch(a0, u0, a1, u1), 'dab', over=True, ultra=.7, umber=.75)
    s.paint(gal.mask, over=True, ultra=.35 + .4 * gal.shade, umber=.35 + .4 * gal.shade)
    s.paint(lan.mask, over=True, cerulean=.3, ultra=.4 * lan.shade + .15, umber=.35 * lan.shade)
    s.paint(lan.patch(-.6, .15, -.1, .9), 'dab', over=True, yellow=.30, orange=.08)
    bars = s.strokes([[(x0 + a * 24, top_y - 12), (x0 + a * 24, top_y - 54)] for a in (-.95, -.6, -.1, .45, .93)], 2.6, 2.6)
    s.paint(bars, 'dab', over=True, ultra=.6, umber=.8)
    s.paint(cap.mask, over=True, red=.7, madder=.2 + .5 * cap.shade, orange=.15, ultra=.4 * ramp(.4, .85, cap.shade))
    s.paint(rod, 'dab', over=True, ultra=.6, umber=.8)
    rail = s.strokes([[(x0 + a, top_y - 12), (x0 + a, top_y - 31 + 3 * (1 - abs(a) / 38) * 0)] for a in range(-37, 39, 9)] + [S([(x0 - 39, top_y - 28), (x0, top_y - 34), (x0 + 39, top_y - 28)])], 2.2, 2.2)
    s.paint(rail, 'dab', over=True, ultra=.55, umber=.7)

    # --- house ---
    s.paint(side & ~light_all, over=True, cobalt=.32, violet=.25, sienna=.08)
    s.paint(wall & ~light_all, over=True, ochre=.07)
    s.paint((roof) & ~light_all, over=True, red=.40, orange=.30, sienna=.2, ragged=.2); s.paint(roofs & ~light_all, over=True, red=.4, madder=.4, ultra=.25)
    s.paint(s.mask([(838, 344), (940, 344), (940, 352), (838, 352)]), 'dab', cobalt=.4, violet=.3)
    s.paint(s.mask(*[[(a, 358), (a + 15, 358), (a + 15, 377), (a, 377)] for a in (858, 905)], [(882, 366), (896, 366), (896, 396), (882, 396)], [(952, 350), (964, 347), (964, 366), (952, 369)], wobble=.5), 'dab', ultra=.65, umber=.7)
    s.paint(s.mask([(806, 392), (860, 397), (1000, 388), (1040, 398), (870, 410), (808, 404)], wobble=3) & grass & ~house, sap=.4, ultra=.3, umber=.2)

    cast = s.mask([(790, 396), (850, 399), (905, 414), (884, 422), (815, 410), (768, 401)], wobble=3) | s.mask([(940, 397), (978, 386), (1040, 397), (1028, 408), (975, 408)], wobble=3)
    s.paint(cast & grass & ~built, sap=.35, ultra=.34, umber=.16)

    # --- extras: flowers, boat, gulls ---
    fx = np.concatenate([r.normal(1040, 75, 130), r.normal(590, 40, 40)]); fy = np.concatenate([r.normal(668, 34, 130), r.normal(560, 22, 40)])
    fl = s.dabs(np.stack([fx, fy], 1), 3.2, .55) & grass
    s.paint(fl, 'dab', over=True, yellow=.85, orange=.18)
    sail = s.mask([(195, 602), (222, 552), (224, 602)], wobble=.5); jib = s.mask([(228, 560), (245, 602), (228, 602)], wobble=.5)
    s.lift(sail | jib, 1.); s.paint(jib, 'dab', ochre=.12, cobalt=.12)
    s.paint(s.mask([(186, 606), (252, 606), (240, 617), (198, 617)], wobble=.5), 'dab', over=True, red=.5, umber=.5)
    s.paint(s.strokes([[(195, 624), (248, 624)], [(207, 632), (232, 632)]], 2.5, 1.5), 'dab', ultra=.55, umber=.2)
    for x, y, k in ((585, 190, 1.), (640, 235, .7), (545, 250, .55)):
        s.paint(s.strokes([S([(x - 20 * k, y - 1), (x - 9 * k, y - 8 * k), (x, y), (x + 10 * k, y - 9 * k), (x + 22 * k, y - 4 * k)])], 3 * k, 1.5), 'dab', ultra=.5, umber=.7)
    return s.margin(20)
