"""満開の木: 花のかたまり→筆跡→影の3段。枝は花の中へ薄れて消える"""
from shapes import *
from watercolor import *


def scene(seed=1, Z=None):
    s = Sheet(900, 860, seed, Z); r = s.r; bx, by, ty = 430, 810, 610; limbs = [([(bx, by), (bx - 4, 740), (bx + 6, 670), (bx, ty)], 60, 44)]; tips = []
    for a, l, w in ((-2.25, 280, 27), (-1.6, 340, 29), (-1.0, 300, 27), (-2.6, 210, 13), (-.5, 230, 14)): L, t = grow(r, bx, ty + 6, a, l, w); limbs += L; tips.append(t)
    inside = 1 - ((s.x - 445) / 350)**2 - ((s.y - 320) / 275)**2; tips = np.concatenate(tips); tips = tips[((tips[:, 0] - 445) / 350)**2 + ((tips[:, 1] - 320) / 275)**2 < .86]
    puffs = np.concatenate([tips, s.within(inside > .16, 130)]); base = s.dabs(puffs + r.normal(0, 14, puffs.shape), 34, .35, .82, 1.8); base = s.wobble(base, 3, 14); f = s.blur(base, 5)
    low = ramp(-.1, 1, s.form(s.dabs(puffs, 46, .2), depth=.8) + (s.y - 320) / 700 + .12 * s.noise(60)); n = s.noise(70)
    s.paint(np.where(s.noise(90, 2) > .4, f, base), 'glaze', hide=.95, rose=.05 + .14 * low, coral=.10 * (1 - low) * ramp(-1, 1, s.noise(150)), violet=.08 * low * ramp(-.5, 1.7, n))
    # 枝: 上へ行くほど絵の具を薄くし、手前の花で隠す
    b, e = s.branch(limbs, .05, .02); root = s.mask(smooth([(bx - 74, by + 12), (bx - 38, by - 2), (bx - 26, by - 40), (bx + 28, by - 40), (bx + 42, by - 2), (bx + 84, by + 15), (bx + 30, by + 8), (bx - 20, by + 12)], 6, True)); e = np.where(root & ~b, ramp(bx - 60, bx + 50, s.x), e); b |= root
    fade = ramp(400, 590, s.y + 16 * s.noise(26)); d1 = s.dabs(s.within(base * (.35 + low), 1300) + r.normal(0, 3, (1300, 2)), 5.2, .45); b = s.tidy(b & ~(d1 & (s.y < 620)) & (s.y > 390 + 30 * s.noise(34)), 150, base)
    s.paint(d1 & ~(b & (fade > .45)), hide=.9, rose=(.08 + .19 * low + .06 * n).clip(.02), coral=.08 * (1 - low), violet=.05 * low)
    s.paint(s.dabs(s.within(base * low**2, 520), 3.1, .42) & ~(b & (fade > .45)), rose=.24, madder=.10 * ramp(-.5, 1.5, n), violet=.07 * low)
    e = e + .1 * n; s.paint(b, hide=1, gran=.55, sienna=fade * (.13 + .17 * e), ultra=fade * (.07 + .22 * e - .06 * n), umber=fade * .1 * e); s.paint(b & (e + .16 * s.noise(20) > .6), gran=.5, ultra=.21 * fade, umber=.26 * fade)
    g = np.exp(-((s.x - bx - 40) / 190)**2 - ((s.y - by - 14) / 13)**2); s.paint(g + .16 * n > .35, hide=.6, violet=.11 * g, rose=.17 * g); s.paint(s.dabs(np.stack([r.normal(bx + 20, 100, 170), r.normal(by + 14, 7, 170)], 1), 2.2, .3, .5) & ~(b & (s.y < by - 4)), 'dab', hide=.8, rose=.32)
    return s
