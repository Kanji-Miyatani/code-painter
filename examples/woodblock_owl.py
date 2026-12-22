"""木版・リノカット: 墨1色と黄1色。明暗は、彫る線の幅と間隔だけでつくる"""
from shapes import *
from woodblock import *


def scene(seed=1, Z=None):
    s = Block(800, 1000, seed, Z, paper=(247, 243, 233)); r = s.r; page = (s.x > 44) & (s.x < 756) & (s.y > 44) & (s.y < 956); cx = 400
    t = np.linspace(0, 6.283, 40, endpoint=False); egg = lambda y, a, b, k=.0: np.stack([cx + a * np.cos(t) * (1 + k * np.sin(t)), y + b * np.sin(t)], 1)
    moon = s.mask(blob(r, 520, 270, 205, 14, .006), wobble=0); body = s.mask(egg(560, 178, 262, -.10)); head = s.mask(np.array([(232, 236), (300, 292), (400, 300), (500, 292), (568, 236), (588, 380), (560, 470), (480, 524), (400, 536), (320, 524), (240, 470), (212, 380)]), wobble=2, size=24)
    # 背景: 月を中心にした輪を彫る。月から離れるほど線が細く、黒が残る
    d = np.hypot(s.x - 520, s.y - 270); K = s.carve(d + 7 * s.noise(150), .60 + .42 * ramp(200, 560, d) , 13) & ~moon
    # 羽: 下から順に重ね、先の丸い羽を1枚ずつ、縁と平行に彫る
    F = [dict(P=np.stack([x + 33 * np.sin(np.pi * h**.62) * np.where(np.arange(26) < 13, 1, -1), y + 84 * h], 1), a=(x, y), b=(x, y + 84)) for j, y in enumerate(range(738, 440, -43)) for n in [6 + j % 2] for i in range(n) for x in [cx + (i - (n - 1) / 2) * 52 + r.normal(0, 2)] for h in [np.r_[np.linspace(0, 1, 13), np.linspace(1, 0, 13)]]]
    f = s.parts(F, gap=3.4); lit = ramp(620, 200, s.x + .25 * s.y); q = s.carve(f.u * 84 + 150 * f.v**2, 1.02 - .66 * lit * ramp(.40, .85, f.u), 9) & f.mask; K = np.where(body, q, K)
    for sg in (-1, 1):                                                       # 翼は長い羽を縦に
        W = s.ribbon(*[([(cx + sg * (168 - 18 * i), 470 + 16 * i), (cx + sg * (206 - 26 * i), 620), (cx + sg * (128 - 24 * i), 800 + 14 * i)], [16, 46, 10]) for i in range(4)], gap=3.4, wobble=.6); K = np.where(W.mask, s.carve(W.u * 330 + np.abs(W.v) * 26, .92 - (.40 if sg < 0 else .12), 9) & (np.abs(W.v) > .06), np.where(s.close(W.mask, 3) & ~W.mask, 0, K))
    # 顔: 目を中心に放射状に彫る
    eyes = [(326, 392), (474, 392)]; e = np.minimum(*[np.hypot(s.x - x, s.y - y) for x, y in eyes]); a = np.where(s.x < cx, np.arctan2(s.y - 392, s.x - 326), np.arctan2(s.y - 392, s.x - 474))
    K = np.where(head, s.carve(a * 34, .50 + .45 * ramp(70, 120, e) + .10 * s.noise(50), 6.8) | (e > 104 + 4 * s.noise(20)) & (s.carve(s.y - .5 * np.abs(s.x - cx), .80, 9)), K); K = np.where(e < 58, e > 50, K); iris = (e < 47); K = np.where(iris, (e < 24) & (np.hypot((s.x - cx + 8 * np.sign(cx - s.x)) * 0 + e, 0) < 24), K)
    for x, y in eyes: K &= ~(np.hypot(s.x - x + 9, s.y - y + 10) < 7)
    beak = s.mask([(382, 420), (400, 408), (418, 420), (404, 474), (396, 474)], wobble=.8); K = np.where(s.close(beak, 5) | (edt(~beak) < 4 * s.Z), beak & (s.x > 398), K)
    # 止まり木と足
    log = s.mask([(30, 806), (250, 792), (520, 806), (770, 786), (770, 862), (540, 872), (260, 858), (30, 872)], wobble=3, size=30); K = np.where(log, s.carve(s.y + 9 * s.noise((160, 40)), .42 + .55 * ramp(800, 866, s.y), 8), np.where(edt(~log) < 4 * s.Z, 0, K)); toe = s.mask(*[blob(r, cx + sg * 62 + (i - 1) * 25, 812, 17, 9, .05, 1.5) for sg in (-1, 1) for i in range(3)]); K = np.where(edt(~toe) < 3.5 * s.Z, toe & (s.form(toe) > .28), K)
    s.paint((moon & ~body & ~head | iris) & page, grain=.16, goma=.25, shift=1.2, yellow=.75, orange=.22)
    s.paint(K.astype(bool) & page | s.chatter(moon & ~body & ~head & page, 16, .3, 12), grain=.05, baren=.05, goma=.10, shift=0, ink=1.05)
    return s
