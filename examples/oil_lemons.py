"""油絵・静物: 有色下地 → 大きな明暗 → 固有色 → 少ない筆数の決めの光"""
from oil import *
from shapes import *


def scene(seed=1, Z=None):
    s = Canvas(1000, 800, seed, Z, ground=dict(sienna=1, ultra=.25), tone=.5); r = s.r; top = 500; lit = ramp(1050, 60, s.x + .5 * s.y + 60 * s.noise(200))
    # 奥の壁は薄く暗く、向きをばらして。机は横に引く
    s.paint(s.y < top + 10, 'thin', size=70, umber=.6, teal=.5, ultra=.3); s.paint(s.y < top, size=(62, 34), broken=.05, teal=.35, umber=.45, ochre=.30 * lit, grey=.5 * lit, white=.55 * lit**2)
    s.paint(s.y > top - 4, size=(60, 30), flow=.03 * s.noise(200), white=.35 + .9 * lit, ochre=.30, cobalt=.42 * (1 - lit), madder=.10)
    # 壺: 左右対称の輪郭を回し、横断面の位置 k で陰をつくる
    h = np.linspace(0, 1, 40); w = np.interp(h, [0, .05, .13, .22, .5, .8, 1], [60, 64, 44, 58, 118, 104, 66]); w = np.convolve(np.pad(w, 3, 'edge'), np.ones(7) / 7, 'valid'); cy = 210 + 350 * h
    jar = s.mask(np.concatenate([np.stack([335 - w, cy], 1), np.stack([335 + w, cy], 1)[::-1]]), wobble=1); k = np.clip((s.x - 335) / np.interp(s.y, cy, w), -1, 1); sh = np.clip(ramp(-.5, .75, k + .10 * s.noise(120)) - .25 * ramp(.75, 1, k), 0, 1)
    fr = [(560, 560, 92, -.25), (720, 610, 88, .5), (455, 640, 80, .15)]; P = []
    for x, y, R, a in fr: t = np.linspace(0, 6.283, 40, endpoint=False); q = R * (1 + .26 * np.exp(-(np.angle(np.exp(1j * t)) / .26)**2) + .14 * np.exp(-(np.angle(np.exp(1j * (t - math.pi))) / .24)**2)); u, v = np.cos(t) * q * 1.06, np.sin(t) * q * .82; P.append(dict(P=np.stack([x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)], 1), a=(x - R, y), b=(x + R, y)))
    f = s.parts(P, gap=0); fs = s.form(f, light=(-.6, -.6, .5))
    # 落ち影: 物の色を少し含んだ寒色。物に近いほど濃い
    cast = (s.shift(jar, 120, 60) | s.shift(f.mask, 56, 34)) & (s.y > top + 26) & ~jar & ~f.mask; s.paint(cast, size=(30, 16), flow=.12, edge=.4, ultra=.55, umber=.45, madder=.12, white=.30 + .25 * ramp(500, 900, s.x))
    s.paint(jar, size=(54, 28, 14), flow=np.arctan2(1, k * np.interp(s.y, cy, np.gradient(w, cy))) + .10 * s.noise(110), broken=.055, cobalt=.75 - .2 * sh, ultra=.15 + .9 * sh, teal=.25, umber=.55 * ramp(.6, 1, sh), white=.75 * ramp(.55, 0, sh))
    s.paint(s.mask(np.stack([335 + 58 * np.cos(h * 6.4), 214 + 13 * np.sin(h * 6.4)], 1)), size=11, flow=0., ultra=1, umber=.8, ink=.3)
    s.paint(f, size=(38, 20, 10), flow=s.along(f, around=True), yellow=1 - .55 * fs, white=.42 * ramp(.5, 0, fs), ochre=.25 + .8 * fs, sap=.75 * ramp(.35, .9, fs), orange=.25 * ramp(.3, .6, fs), umber=.35 * ramp(.75, 1, fs), coral=.35 * ramp(.6, .95, fs))
    # 最後に、光を数えるほどだけ厚く置く
    s.touch([[(268, 330), (254, 372), (252, 420)]], 20, load=1.0, white=1, cerulean=.22); s.touch([[(300, 226), (322, 228)]], 7, load=1., white=1, cerulean=.3)
    s.touch([[(x - R * .42, y - R * .36), (x - R * .22, y - R * .44)] for x, y, R, a in fr], [17, 13, 11], load=1.2, white=1, yellow=.16)
    return s
