"""満開の木: 花の塊を球の集まりとして光を当て、明・中・影の3つの形で塗る。枝は花の切れ間にだけ見せる"""
from shapes import *
from watercolor import *


def scene(seed=1, Z=None):
    s = Sheet(900, 860, seed, Z); r = s.r; bx, by = 440, 800
    B = [b for x, y, w, h, n in ((300, 330, 390, 300, 24), (560, 300, 420, 340, 26), (430, 190, 380, 230, 18), (700, 420, 250, 180, 12), (190, 440, 230, 150, 10)) for b in crown(r, x, y, w, h, n, .19)]
    C, c = s.lumps(B, rough=.42, size=9); a, d = s.values(c, (.44, .63), 3.5, 60, C); n = s.noise(70); gap = C & (s.noise(34, 3) > 1.15) & (s.y > 400)
    # 幹と枝: 根元から花の中へ。花の切れ間と下側だけに現れる
    L = [([(bx, by), (bx - 10, 730), (bx + 8, 660), (bx - 4, 590)], 66, 46)]
    for q, l, w in ((-2.45, 330, 28), (-1.95, 360, 27), (-1.45, 380, 27), (-1.0, 340, 26), (-.62, 330, 24)): L += grow(r, bx - 2, 604, q, l, w)[0]
    b, e = s.branch(L, .06, .03); root = s.mask(smooth([(bx - 92, by + 16), (bx - 44, by - 2), (bx - 32, by - 50), (bx + 32, by - 50), (bx + 50, by - 4), (bx + 104, by + 18), (bx + 40, by + 8), (bx - 20, by + 14)], 6, True)); e = np.where(root & ~b, ramp(bx - 60, bx + 50, s.x), e) + .08 * n; b |= root
    # 地面の影と散った花びら
    g = s.mask(blob(r, bx + 90, by + 14, 250, 16, .16, .11), wobble=5, size=18); s.paint(g, hide=.5, ragged=.6, violet=.20, cobalt=.16, sap=.05); s.paint(s.dabs(np.stack([r.normal(bx + 40, 170, 260), r.normal(by + 16, 11, 260)], 1), 2.6, .35, .5), 'dab', hide=.8, rose=.30)
    show = b & (~C | gap | (s.y > 520 + 20 * s.noise(24))); show = s.tidy(show, 420); s.paint(show, hide=1, gran=.5, sienna=.14 + .16 * e, umber=.16 + .16 * e, ultra=.08 + .24 * e); s.paint(show & (e + .16 * s.noise(20) > .58), gran=.4, ultra=.30, umber=.32)
    # 花: 光の面はほとんど紙の白。中間は桃、影は青紫へ寄せる
    F = C & ~(show & (s.y > 520)) & ~(gap & b); s.paint(F, hide=.95, ragged=.3, gran=.2, rose=.07, coral=.05 * ramp(-1, 1, n)); s.paint(a & F, gran=.2, ragged=.2, rose=.19 + .04 * n, violet=.04, coral=.03); s.paint(d & F, gran=.25, rose=.13, violet=.10, cobalt=.05, coral=.03)
    # 花の粒: 境目と縁にだけ。面の中には打たない
    rim = s.blur(C, 9) * (1 - s.blur(C, 9)) * 4; s.paint(s.dabs(s.within(rim * ramp(1, .4, c), 360), 4.2, .5), 'dab', hide=.9, rose=.13, coral=.05); edge = s.blur(a, 7) * (1 - s.blur(a, 7)) * 4; s.paint(s.dabs(s.within(edge * F, 420), 3.4, .5) & F, 'dab', rose=.24, madder=.05); s.paint(s.dabs(s.within(s.blur(d, 5) * F, 260), 2.8, .45) & F, 'dab', rose=.16, violet=.08)
    s.paint(s.dabs(np.stack([r.uniform(120, 860, 26), r.uniform(560, 790, 26)], 1), 3., .3, .6) & ~b, 'dab', hide=.9, rose=.22); return s
