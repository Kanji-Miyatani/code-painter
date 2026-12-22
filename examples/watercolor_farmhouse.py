"""丘の家: 紙の白・縁の溶かし方・乾く前に差す色・かすれで、見せ場を1か所に絞る"""
from shapes import *
from watercolor import *


def scene(seed=1, Z=None):
    s = Sheet(1200, 800, seed, Z); r = s.r; hz = 470
    # 1段目(紅茶): 空と遠い丘。家と雲は紙の白で残す
    roof, side, front = [(560, 372), (748, 356), (796, 430), (604, 450)], [(604, 446), (792, 428), (792, 508), (604, 520)], [(604, 446), (562, 376), (522, 456), (526, 518), (604, 520)]
    annex = [(792, 452), (872, 446), (874, 506), (792, 508)]; house = s.mask(roof, side, front, annex, [(790, 442), (872, 430), (886, 456), (796, 462)], wobble=.8)
    cloud = ramp(-.2, 1.1, s.noise((360, 150)) + ramp(330, 120, s.y) * .5 - .2); s.paint((s.y < hz + 30) * ramp(-.1, 1, cloud + .12) * ramp(hz + 30, 60, s.y), 'wash', bloom=5, inside=~house, gran=.25, cerulean=.42, cobalt=.20); s.paint((s.y < hz) * ramp(120, hz, s.y) * (1 - cloud), 'wash', inside=~house, coral=.11, ochre=.10, violet=.06)
    hill = s.mask(ridge(r, 1200, hz - 20, 120, 420, hz + 30)); s.paint(s.fade(hill, ramp(hz - 60, hz + 20, s.y), 24) * 1., 'wet', blur=2, inside=~house, cobalt=.22, violet=.14, leaf=.08)
    # 2段目(牛乳): 野原。上ほど淡い黄緑、手前ほど暖かく濃い。乾く前に別の緑を差す
    y0 = hz + 16 + 16 * np.sin(s.x / 210) + 6 * s.noise(160); near = ramp(hz, 800, s.y); field = (s.y > y0) & ~house; path = s.mask(np.concatenate([smooth([(650, 520), (628, 566), (560, 612), (520, 660), (470, 830)], 8), smooth([(690, 830), (636, 690), (650, 620), (680, 572), (672, 520)], 8)]), wobble=4, size=40)
    s.paint(field & ~path, steps=300, evap=.0036, yellow=.22 * (1 - near) + .06, leaf=.30, ochre=.10 + .34 * near, into=[dict(m=s.mask(*[blob(r, x, y, R, 9, .2, .30) for x, y, R in zip(r.uniform(0, 1200, 9), r.uniform(560, 800, 9), r.uniform(60, 130, 9))]), at=.25, sap=.42, sienna=.12)])
    s.paint(s.fade(path, ramp(560, 760, s.y), 16), 'wet', blur=2, ochre=.16, coral=.05, violet=.04 + .14 * near); s.paint(path & (s.y > 600), 'dry', skip=.66, flow=-1.1, sienna=.30, violet=.12)
    # 3段目(クリーム): 家の後ろの木立。家の白い屋根に最も暗い緑をぶつけ、右へ離れるほど淡く溶かす
    tree = s.mask(*[blob(r, x, y, R, 11, .13, .95) for x, y, R in ((505, 350, 96), (440, 412, 74), (610, 296, 98), (700, 300, 84), (800, 352, 80), (890, 402, 62), (972, 432, 46), (380, 452, 44))], [(360, 440), (1000, 440), (1010, hz + 40), (350, hz + 36)], wobble=6, size=22) & ~house; away = ramp(150, 420, np.abs(s.x - 650)); g = s.noise(70); t = s.fade(tree, ramp(.35, .9, away) * ramp(-1, .6, s.noise(120)), 14)
    s.lift(tree, .9); s.paint(t, steps=260, inside=~house, sap=.42 * (1 - .4 * away), green=(.40 + .16 * g).clip(0) * (1 - .55 * away), ochre=.14 * away, into=[dict(m=s.dabs(s.within(tree * (1 - away), 26), 24, .4), at=.2, ultra=.52, umber=.25), dict(m=s.dabs(s.within(tree * ramp(420, 250, s.y), 16), 19, .4), at=.35, yellow=.40, leaf=.30)])
    s.lift(s.dabs(s.within(tree & (s.y < 400), 26), 5, .5) & tree, .55); s.paint(s.dabs(s.within(s.blur(tree, 10) * ramp(.9, .3, s.blur(tree, 10)), 90), 5, .6) & ~house, 'dab', sap=.45, green=.25)
    # 家: 光の面は紙の白のまま。陰の面だけを1回で塗り、下の縁は草へ溶かす
    shade = s.mask(front, wobble=.6); s.paint(s.fade(shade, ramp(490, 525, s.y), 8), steps=220, cobalt=.24, violet=.22, coral=.10 * ramp(440, 520, s.y)); s.paint(s.mask(roof, [(790, 442), (872, 430), (886, 456), (796, 462)], wobble=.8), 'dry', skip=.36, flow=-.08, coral=.42, sienna=.16); s.paint(s.mask([(600, 448), (796, 430), (796, 439), (602, 459)], wobble=.6), 'dab', violet=.34, cobalt=.22)
    s.paint(s.mask([(650, 468), (674, 466), (674, 490), (650, 492)], [(716, 461), (738, 459), (738, 484), (716, 486)], [(552, 470), (572, 472), (572, 519), (552, 518)], [(826, 466), (842, 465), (842, 484), (826, 485)], wobble=.8), 'dab', ultra=.6, umber=.7)
    s.paint(s.mask([(604, 516), (880, 502), (980, 530), (720, 556)], wobble=5, size=30) & field, 'wet', blur=3, green=.30, violet=.30)
    # 仕上げ(バター、ごく少量): かすれた草、杭、鳥
    s.paint(field & ~path & (s.y > 620) & (s.noise((260, 60)) > .1), 'dry', skip=.60, flow=-.12, sienna=.34, sap=.34); b = [(150 + 62 * i, 640 - 13 * i + r.normal(0, 3), 62 - 5.5 * i) for i in range(6)]
    s.paint(s.strokes([[(x, y), (x + r.normal(0, 2), y - h)] for x, y, h in b], 7, 5, wobble=1) | s.strokes([smooth([(b[i][0], b[i][1] - b[i][2] * k), ((b[i][0] + b[i + 1][0]) / 2, (b[i][1] + b[i + 1][1]) / 2 - b[i][2] * k + 6), (b[i + 1][0], b[i + 1][1] - b[i + 1][2] * k)]) for i in range(5) for k in (.45, .85)], 1.7, 1.5), 'dab', umber=.75, ultra=.35)
    s.paint(s.strokes([smooth([(x, y), (x + r.normal(0, 7), y - h * .6), (x + r.normal(6, 9), y - h)]) for x, y, h in zip(r.normal(170, 130, 70), r.uniform(690, 812, 70), r.uniform(26, 74, 70))], 2.6, .8), 'dab', umber=.45, sap=.5); s.paint(s.strokes([[(a, c), (a + 8, c - 5), (a + 16, c + 1)] for a, c in r.normal((960, 190), (70, 30), (4, 2))], 1.8, 1.4), 'dab', ink=.7)
    return s
