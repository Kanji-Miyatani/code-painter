"""雪の五重塔（木版・浮世絵風）。空は雪の日の灰青、塔の壁は朱、屋根は墨。屋根の雪と降る雪は紙の白を残す"""
from shapes import *
from woodblock import *


def scene(seed=1, Z=None):
    s = Block(1000, 800, seed, Z); r = s.r; base = 705; cx = 500; ground = 650
    # 遠山（雪をかぶり、線は引かず色面だけ）と、雪原の影
    far = s.mask(ridge(r, 1000, 600, 80, 240, ground), wobble=.8, size=30)
    sky = (s.y < ground) & ~far
    s.paint(sky, grain=.22, cerulean=.16, grey=.18 + .30 * ramp(180, ground, s.y))
    s.paint(sky, grain=.26, ultra=.14 * ramp(120, 0, s.y), cobalt=.08)
    s.paint(far, grain=.14, grey=.34, teal=.14)
    shadow = s.mask(blob(r, cx + 30, base + 6, 240, rough=.05, flat=.07))
    s.paint(shadow & (s.y >= ground), grain=.1, grey=.22, ultra=.10)
    # 五重塔: 段ごとに、壁は細く、屋根は小さく。軒の端は反らせる
    ROOF, BODY, SNOW = [], [], []; yb = base
    for i in range(5):
        bw = 230 * .8 ** i; bh = 58 - 5 * i; W = bw * 1.8 + 18; H = 40 - 4 * i; yr = yb - bh
        body = s.mask([(cx - bw / 2, yb), (cx + bw / 2, yb), (cx + bw / 2, yr), (cx - bw / 2, yr)], wobble=.4)
        top = [(cx - W / 2, yr - 26), (cx - W * .36, yr - H * .55), (cx - W * .12, yr - H), (cx + W * .12, yr - H), (cx + W * .36, yr - H * .55), (cx + W / 2, yr - 26)]
        ROOF.append(s.mask(np.concatenate([smooth(top, 8), [(cx + W / 2, yr), (cx - W / 2, yr)]]), wobble=.5))
        SNOW.append(s.mask(np.concatenate([smooth(top, 8), smooth([(x, y + 7) for x, y in top], 8)[::-1]]), wobble=.3))
        BODY.append(body); yb = yr - H + 8
    top_y = yb + 8
    # 屋根は墨。雪は屋根の上の紙の白を残す
    for m in ROOF: s.paint(m, grain=.1, ink=.82, ultra=.2)
    for m in SNOW: s.D[m] = 0
    # 壁は朱。右側を陰に
    for m in BODY: s.paint(m, over=True, grain=.12, red=.74, umber=.30 * ramp(cx - 20, cx + 90, s.x), madder=.12)
    # 相輪（てっぺんの飾り）と影
    mast = s.mask([(cx - 3, top_y + 6), (cx + 3, top_y + 6), (cx + 3, top_y - 84), (cx - 3, top_y - 84)], wobble=.3)
    s.paint(mast, grain=.1, ink=.9)
    for yy, rr in ((top_y - 24, 16), (top_y - 46, 11), (top_y - 66, 7)):
        s.paint(s.mask(blob(r, cx, yy, rr, 10, .04, .45)), grain=.08, ink=.9)
    # 降る雪は紙の白い点。空の中だけ
    P = np.zeros_like(sky)
    for m in ROOF + BODY: P |= m
    open_sky = sky & ~P & ~s.strokes([[(cx, top_y + 6), (cx, top_y - 90)]], 14, 14)   # 塔の上や壁には雪を降らせない
    s.D[s.dabs(s.within(open_sky, 170), 2.6, vary=.35)] = 0
    s.D[s.dabs(s.within(open_sky, 36), 4.2, vary=.3)] = 0
    # 雪原の陰と、塔の墨線
    for m in ROOF + BODY: s.key(m, w=1.9)
    s.key(s.strokes([[(cx - 280 + 110 * i, ground + 40 + 5 * i), (cx - 180 + 110 * i, ground + 46 + 5 * i)] for i in range(4)], 1.2, 1.0), lines=True, ink=.5)
    return s.frame(24)
