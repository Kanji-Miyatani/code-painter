"""朝顔の水彩: つながったラッパ形の花、ハート形の葉、つる。左は文字の余白"""
from shapes import *
from watercolor import *


def heart(r, x, y, L, a):
    """ハート形の葉。付け根から2枚の葉を少し開いて組む"""
    return [leaf(r, x, y, L, a - .42, width=.5), leaf(r, x, y, L * .92, a + .42, width=.5)]


def bloom(s, r, x, y, R, face, tone):
    """ラッパ形の花。喉は濃く、縁へ向かって淡く、部品の境目は紙の白い筋になる"""
    p, core = trumpet(r, x, y, R, face)
    f = s.parts(p, gap=1.2)
    star = 1 - .75 * ramp(.55, 1, np.abs(f.v) / (.73 * f.u + .02))       # 白い筋
    rim = s.mask(*[q['P'] for q in p]) & (s.contour(f.mask) < 3.5 * s.Z)                   # つながった縁の細い線
    sh = s.form(f)
    s.paint(f.mask, over=True, cobalt=tone * ramp(.2, .8, f.u) * star, violet=.3 * f.u * star + .06 * sh)
    s.paint(f.mask & (sh > .45), 'wet', blur=2, inside=f.mask, ultra=.08 + .08 * tone)
    s.paint(f.mask & (f.u > .55) & (s.noise(40) > .1), 'wet', blur=3, inside=f.mask, rose=.09)   # 縁の桃色みで単調さを避ける
    s.paint(rim & (s.noise(30) > -.2), 'dab', ultra=.22, violet=.1)
    return f, core


def scene(seed=1, Z=None):
    s = Sheet(1200, 800, seed, Z); r = s.r
    # 紙の空気: 上の右寄りだけ淡い空色。左は白く空けて文字の余白にする
    s.paint(ramp(640, 40, s.y + 90 * s.noise(260)) * ramp(260, 900, s.x), 'wash', bloom=6,
            cerulean=.2 * ramp(-1, 1.5, s.noise(200)), cobalt=.05)

    # つる（右下から花へ）
    v = smooth([(1215, 790), (1090, 690), (985, 640), (905, 560), (850, 470), (800, 400), (745, 330), (700, 300)])
    curl = smooth([(905, 560), (930, 520), (915, 490), (885, 500), (892, 528)], closed=False)
    s.paint(s.strokes([v, curl], 5, 2.6), 'dab', sap=.5, umber=.15)

    # 奥の葉（花の後ろ）
    L1 = heart(r, 1010, 610, 175, -2.5) + heart(r, 1150, 430, 150, -1.0) + heart(r, 745, 520, 150, -2.2) + heart(r, 640, 430, 120, -2.9)
    f1 = s.parts(L1, gap=2)
    sh1 = s.form(f1)
    s.paint(f1.mask, leaf=.45 + .25 * s.noise(40) + .25 * sh1, sap=.22, teal=.12 * sh1)
    s.paint(f1.mask & (sh1 > .5), 'wet', blur=2, inside=f1.mask, umber=.12)

    # 奥の花（横向き、淡く）と つぼみ
    f_back, _ = bloom(s, r, 700, 200, 84, (-.9, .15, .55), .2)

    # 手前の大きな花（見せ場）: 喉を濃く、縁を淡く
    f_main, core = bloom(s, r, 900, 330, 158, (.3, -.25, 1), .42)
    st, tips = stamens(r, core)
    s.paint(s.strokes(st, 1, .8), 'dab', violet=.3)
    s.paint(s.dabs(tips, 2.2, .3), 'dab', ochre=.8, madder=.3)

    # 2つめの花（右上、やや小さく）
    f2, core2 = bloom(s, r, 1080, 140, 104, (-.5, -.4, .9), .45)

    return s
