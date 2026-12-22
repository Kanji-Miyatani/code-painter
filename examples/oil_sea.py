"""油絵・風景: ナイフと厚塗りで、夕方の海の照り返し"""
from oil import *
from shapes import *


def scene(seed=1, Z=None):
    s = Canvas(1200, 800, seed, Z, ground=dict(sienna=1, orange=.5), tone=.6); r = s.r; hz = 430; sun = (760, 350); d = np.hypot((s.x - sun[0]) * .75, s.y - sun[1]) + 26 * s.noise(110); glow = np.exp(-d / 170); high = ramp(hz, 0, s.y + 30 * s.noise(200))
    # 空: 太陽から離れるほど青く。筆は太陽を囲むように
    ring = np.arctan2(s.y - sun[1], s.x - sun[0]) + math.pi / 2; lean = .5 * np.arctan2(glow * np.sin(2 * ring), glow * np.cos(2 * ring) + .35) + .12 * s.noise(160)
    s.paint(s.y < hz + 6, size=(66, 34), flow=lean, white=.55 + .5 * glow, yellow=1.0 * glow, orange=.75 * glow * (1 - glow) * 2, coral=.55 * ramp(.75, .1, high) * (1 - glow), violet=.22 * (1 - glow), cobalt=.75 * high, ultra=.25 * high**2)
    cl = ramp(.35, 1.2, s.noise((330, 60)) + .3 * high - 1.2 * np.exp(-d / 60)) * (s.y < hz - 40); under = ramp(260, 40, np.abs(s.x - sun[0])) * ramp(120, 320, s.y); s.paint(cl > .35, size=(34, 18), flow=.10 * s.noise(200), edge=.4, violet=.6, ultra=.25, white=.45, coral=.9 * under, orange=.5 * under)
    s.paint(s.mask(blob(r, *sun, 27, 10, .03)), size=(20, 12), load=1.1, broken=.02, white=1, yellow=.42)
    # 海: 横の筆。奥は細く、手前は大きく。照り返しは太陽の真下だけ
    path = np.exp(-((s.x - sun[0]) / (46 + .42 * (s.y - hz).clip(0)))**2); near = ramp(hz, 800, s.y); band = .5 + .5 * np.clip(s.noise((230, 13)), -1, 1)
    s.paint(s.y > hz, size=20, flow=0., teal=.5 + .3 * band, ultra=.55 + .5 * near, violet=.28, white=.35 * (1 - near) + .16 * band, coral=.55 * path)
    s.paint(s.y > hz + 60, size=17, flow=.05 * s.noise(120), length=5.5, cover=.8, teal=.6, ultra=.65, green=.25 * near, white=.34 * band, violet=.2, coral=.35 * path); s.paint((s.y > hz + 8) & (band > .55), 'dry', size=9, length=7, flow=.03 * s.noise(90), cover=.45, cerulean=.7, white=.5, violet=.3, coral=.8 * path)
    y = hz + 8 + 360 * r.random(330)**1.5; x = sun[0] + r.normal(0, 1, 330) * (16 + .24 * (y - hz)); k = (y - hz) / 370; s.touch([[(a - l, b), (a, b + r.normal(0, 1.5)), (a + l, b)] for a, b, l in zip(x, y, np.exp(r.normal(2.5, .5, 330)) * (.6 + 1.5 * k))], (2.6 + 5.5 * k) * np.exp(r.normal(0, .3, 330)), load=.8, broken=.12, dryout=1.1, white=1, yellow=.5 + .3 * k.mean(), orange=.15 + .5 * ramp(20, 150, np.abs(s.x - sun[0])))
    # 岩: 暗部は薄く、太陽側の縁だけ厚く
    x = np.linspace(-20, 440, 40); j = lambda q: q * (1 + np.convolve(r.normal(0, .22, 46), np.ones(7) / 7, 'valid')); x2 = np.linspace(980, 1220, 40)
    rk = s.mask(np.concatenate([np.stack([x, 806 - j(215 * ((440 - x) / 460)**.62)], 1), [(-20, 830)]]), np.concatenate([np.stack([x2, 806 - j(120 * ((x2 - 980) / 240)**.6)], 1), [(1220, 830)]]), wobble=3); e = np.clip(np.gradient(s.blur(rk, 5), axis=0) * 60, 0, 1)
    s.paint(rk, size=(38, 22), flow=.9 + .5 * s.noise(70), umber=.8, ultra=.7, madder=.25, ochre=.10); s.paint(rk & (e > .30), size=12, flow=.2 + .3 * s.noise(60), cover=.6, load=.9, orange=.6, ochre=.6, white=.45, coral=.4)
    foam = rk ^ s.wobble(s.blur(rk, 9) > .10, 4, 22); s.paint(foam & (s.y > 640), 'dry', size=11, flow=.04, white=1, coral=.3, cobalt=.2)
    return s
