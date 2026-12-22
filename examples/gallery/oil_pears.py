"""油絵・静物: 窓辺の洋梨3つ。左の窓から光、窓枠・窓台・机・洋梨の順に奥から手前へ"""
from oil import *
from shapes import *


def scene(seed=1, Z=None):
    s = Canvas(1000, 800, seed, Z, ground=dict(sienna=1, ultra=.25), tone=.5); r = s.r
    lit = ramp(900, 80, s.x + 40 * s.noise(200))                      # 窓の左からの光
    # 壁: 光の届く所は明るく、隅は暗く
    s.paint(s.y < 470, size=(62, 34), broken=.05, umber=.6, sienna=.35, teal=.15, ochre=.45 * lit, grey=.15 * lit, white=.5 * lit**2)
    # 窓: 外の明るい空と、木の窓枠
    win = s.mask([(70, 60), (420, 60), (420, 440), (70, 440)], wobble=.5)
    s.paint(win, size=(50, 26), flow=0., cerulean=.25, white=.9 - .2 * s.y / 440, yellow=.1)
    frame = s.mask([(60, 50), (430, 50), (430, 58), (60, 58)], wobble=.4) | s.mask([(60, 436), (430, 436), (430, 448), (60, 448)], wobble=.4) | s.mask([(60, 50), (68, 50), (68, 448), (60, 448)], wobble=.4) | s.mask([(412, 50), (420, 50), (420, 448), (412, 448)], wobble=.4) | s.mask([(236, 60), (246, 60), (246, 440), (236, 440)], wobble=.4)
    s.paint(frame, size=(30, 14), flow=1.57, umber=.6, ochre=.25, white=.25 * lit)
    # 窓台と机: 横に引く
    s.paint(s.y > 440, size=(60, 30), flow=0., white=.12 + .45 * lit, ochre=.3, umber=.35 + .2 * (1 - lit), cobalt=.35 * (1 - lit))
    # 洋梨: 奥から順に。底は机の上の線より下
    pears = [dict(x=250, b=652, H=270, w=1.0, c=.55), dict(x=790, b=668, H=255, w=.95, c=.6), dict(x=520, b=724, H=372, w=1.05, c=0.)]
    for p in pears:
        m = s.mask(turned(p['x'], p['b'], p['H'], 'pear', lean=0., wide=p['w'])); sh = s.form(m, light=(-.5, -.7, .6))
        cast = (s.shift(m, 55, 14) & ~m) & (s.y > p['b'] - 14)
        s.paint(cast, size=(28, 14), edge=.4, ultra=.35, umber=.6, teal=.25, white=.12 + .1 * lit)
        s.paint(m, size=(40, 20, 10), yellow=.85 - .3 * sh, sap=.35 + .3 * sh, leaf=.15 + .2 * sh, ochre=.3 + .3 * sh, madder=.14 * ramp(.3, .9, 1 - sh), umber=.2 + .35 * ramp(.45, 1, sh), teal=.15 * ramp(.6, 1, sh), white=.85 * ramp(.6, 0, sh) * (.25 + .75 * lit))
        x0, b0, H0 = p['x'], p['b'], p['H']
        s.touch([[(x0 + 4, b0 - H0 - 4), (x0 + 14, b0 - H0 - 30)]], 5, load=1., umber=.9, sienna=.3)
        s.touch([[(x0 - .3 * p['w'] * 90, b0 - H0 * .62), (x0 - .3 * p['w'] * 90 + 6, b0 - H0 * .50)]], 10, load=.7, white=.6, yellow=.35, taper=.5)
    # 決めの光: 手前の梨の左肩に、少なく厚く
    s.touch([[(478, 612), (462, 640)]], 14, load=1.0, white=.9, yellow=.3, taper=.6)
    s.touch([[(250, 520), (246, 560)]], 7, load=1.0, white=1, cerulean=.1)
    return s
