"""木版画の描画エンジン。

paint() 1回が版木1枚。木目・ばれんの筋・ぼかし・わずかな版ずれを、刷りごとに紙へ重ねる。
key() は墨線の主版、carve() は彫り跡で明暗をつくる単色の版（リノカット・木口木版）に使う。
"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

from sheet import *

# 水性の絵の具（濃さ1で和紙に摺った色）
PIGMENTS = {k: density(v) for k, v in dict(
    rose=(214, 96, 112), pink=(236, 164, 160), coral=(232, 134, 98), red=(200, 62, 44), madder=(150, 44, 56), orange=(226, 142, 66), yellow=(236, 200, 96), ochre=(206, 164, 96), sienna=(160, 96, 62), umber=(104, 76, 62),
    leaf=(152, 178, 104), sap=(116, 128, 76), green=(70, 116, 92), teal=(58, 122, 128), cerulean=(120, 172, 192), cobalt=(62, 106, 160), ultra=(32, 58, 108), violet=(116, 92, 138), grey=(150, 146, 142), ink=(50, 47, 52)).items()}
WOOD = 5         # wood() 1回が使う乱数の回数
DEEP = 1.95      # 和紙にしみた絵の具の濃さの上限。何版重ねても真っ黒にはならない


class Block(Base):
    """1枚の和紙。D:光を吸う量（版を重ねるほど増える）"""
    shake = (.6, 34)     # 小刀で彫った線は、筆や鉛筆より震えが小さく、ゆるやか

    def __init__(s, w, h, seed=1, Z=None, paper=(238, 226, 202)):
        super().__init__(w, h, seed, Z); s.tone = paper; s.D = np.zeros((s.h, s.w, 3), 'float32'); s.A = np.zeros((s.h, s.w), 'float32'); s.R = np.zeros((s.h, s.w), 'float32'); s.K = np.zeros((s.h, s.w), bool); rp = np.random.default_rng([seed, 9])
        g = lambda q: (lambda a: a / a.std())(gaussian_filter(rp.standard_normal((s.h, s.w)).astype('float32'), q * s.Z)); s.fibre = np.tanh((.6 * g(.7) + .5 * g(2.2) + .4 * g(6)) * .9)
        im, d = s._canvas()                                                                                             # 楮の長い繊維
        for _ in range(int(w * h / 5200)):
            x, y, a, l = rp.uniform(0, w), rp.uniform(0, h), rp.uniform(0, 3.14), rp.uniform(14, 60); t = np.linspace(-1, 1, 7); b = rp.normal(0, .35); d.line(s._pt(np.stack([x + l / 2 * (t * math.cos(a) - b * t * t * math.sin(a)), y + l / 2 * (t * math.sin(a) + b * t * t * math.cos(a))], 1)), fill=int(rp.uniform(60, 200)), width=max(1, int(.7 * s.Z)))
        s.hair = gaussian_filter(np.asarray(im, 'float32') / 255, .5 * s.Z)
        h = lambda a, b: (lambda q: q / q.std())(gaussian_filter(rp.standard_normal((s.h, s.w)).astype('float32'), (a * s.Z, b * s.Z))); s.laid = np.tanh((.75 * h(.42, 1.5) + .55 * h(.45, .45) + .30 * h(.8, 9)) * .8)      # 漉いた紙の細かい目（やや横に流れる）
        s.age = s.noise(260) * .5 + s.noise(70) * .3; s._big, s._mott, s._kept = s.noise(240), s.noise(26, 2), {}

    def _slide(s, a):
        """むらの画像を版ごとにずらして使い回す"""
        r = np.random.default_rng([s._seed, 11, s._calls]); s._calls += 1; return np.roll(a, (int(r.random() * s.lh) * s.h // s.lh, int(r.random() * s.lw) * s.w // s.lw), (0, 1))

    def _keep(s, name, make, calls):
        """小さい部品には、最初に作ったむらをずらして使い回す（毎回作ると遅い）。乱数の進み方は、作り直した場合とそろえる"""
        c = s._calls; s._kept.setdefault(name, None)
        if s._kept[name] is None: s._kept[name] = make()
        s._calls = c; a = s._slide(s._kept[name]); s._calls = c + calls; return a

    def wood(s, pitch=9., knot=1):
        """板目の木目（平均0）。年輪が横に流れ、節のまわりで回り込む"""
        r = np.random.default_rng([s._seed, 5, s._calls]); y = s.y + 26 * s.noise((900, 260)) + 5 * s.noise((420, 60)); f = y / pitch + .9 * s.noise((1400, 50))
        for _ in range(knot): cx, cy, q = r.uniform(.1, .9) * s.lw, r.uniform(.1, .9) * s.lh, r.uniform(26, 60); f = f + np.sign(s.y - cy) * -5.5 * np.exp(-((s.x - cx) / (q * 3.2))**2 - (np.abs(s.y - cy) / q)**1.2)
        v = np.abs((f % 1) * 2 - 1); g = v**2.6 * (.35 + .65 * ramp(-.8, 1.2, s.noise((420, 150)))) + .30 * s.noise((320, 2.4), 2); return (g - g.mean()) / g.std()

    def baren(s, pitch=6.5):
        """ばれんの筋（平均0）。円を描いてこすった弧が重なる"""
        r = np.random.default_rng([s._seed, 6, s._calls]); o = np.zeros((s.h, s.w), 'float32'); t = o + 1e-3; c = 150.
        for j in range(int(s.lh / c) + 2):
            for i in range(int(s.lw / c) + 2):
                x, y = (i + r.uniform(-.4, .4)) * c, (j + r.uniform(-.4, .4)) * c; a, b = r.uniform(0, 6.28), r.uniform(40, 130); X0, X1, Y0, Y1 = (int(v) for v in (max(0, (x - 200) * s.Z), min(s.w, (x + 200) * s.Z), max(0, (y - 200) * s.Z), min(s.h, (y + 200) * s.Z)))
                if X1 <= X0 or Y1 <= Y0: continue
                B = (slice(Y0, Y1), slice(X0, X1)); u, v = s.x[B], s.y[B]; k = np.exp(-((u - x)**2 + (v - y)**2) / (2 * 62**2)); o[B] += k * np.sin(2 * np.pi * np.hypot(u - x - math.cos(a) * b, v - y - math.sin(a) * b) / pitch); t[B] += k
        return o / t * 1.4

    def paint(s, m, grain=.10, baren=.05, goma=0., shift=.7, emboss=.5, over=False, line=False, **pig):
        """版木1枚を摺る。絵の具名=濃さ。濃さを ramp の画像にすると「ぼかし」になる。
        grain: 木目の見え方（背景で .3〜.5） baren: ばれんの筋 goma: ごま摺り（絵の具が粒に残り、紙が透ける） shift: 版ずれ px  emboss: 紙のへこみ  over: True なら、下の色を彫り抜いてから摺る（手前に重なる物）"""
        if getattr(m, 'solid', False): over, m.solid = True, False         # 回転体の1回目は、下の色を彫り抜いてから
        m = np.asarray(m.mask if isinstance(m, Parts) else m, 'float32') * np.ones((s.h, s.w), 'float32'); dx, dy = s.r.normal(0, shift, 2) if shift else (0, 0)
        if shift: m = _roll(m, dx * s.Z, dy * s.Z)
        m = np.clip(gaussian_filter(m, .45 * s.Z**.5), 0, 1); small = line or (m > .02).mean() < .12; one = lambda k, f, n: s._keep(k, f, n) if small else f()
        q = 1 + .05 * one('sheet', lambda: s.noise(120), 1) - .07 * s.fibre
        if grain: q = q + grain * .42 * one('wood', s.wood, WOOD) * (.55 + .45 * ramp(-.9, .9, s._slide(s._big)))                      # 木目は、よく出る所とほとんど見えない所がある
        q = q * (1 + .085 * s.laid) + .05 * s._slide(s._mott) * ramp(.05, .6, m)
        e = 4 * m * (1 - m); q = q + e * (.30 * s.laid + .22 * s.fibre)                                             # ぼかしの途中は、絵の具が紙の目に粒で残る
        if baren: q = q + baren * one('baren', s.baren, 0)
        q = np.clip(q, .15, 1.7)
        if goma: q = q * (1 - goma * ramp(.25, .75, .5 + .32 * s.fibre + .25 * s.noise(3.2, 2)))
        if over: s.D *= (1 - m)[..., None]
        elif pig and not line:                                                                                      # 色版の中ほどに、前の墨線が何本も通っている＝手前の物を抜かずに摺った
            n = (s.K & (s.D.mean(2) > .4) & (edt(m > .9) > 6 * s.Z)).sum() / (1.9 * s.Z**2)
            if n > 60 and (m > .9).sum() < .4 * m.size: s.hint(f'下の墨線が約{n:.0f}px透けて見える。手前の物なら over=True')
        if line: s.K |= m > .5
        elif over: s.K &= m < .5
        for k, v in pig.items(): s.D += (m * q * np.asarray(v, 'float32'))[..., None] * PIGMENTS[k]
        s.A = np.maximum(s.A, m); s.R -= emboss * m * (sum(np.asarray(v, 'float32') for v in pig.values()) > .02 if pig else 1); return s

    def outline(s, m, w=1.9, vary=.6, light=(-.5, -.8)):
        """形の輪郭の墨線。影の側と曲がり目で太り、光の側で細る（筆の肥痩）。Parts は部品どうしの境も線になる。戻り値は形"""
        I = m.ids if isinstance(m, Parts) else (np.asarray(m) > .5).astype(int); e = np.zeros((s.h, s.w), bool); a, b = I[:, 1:] != I[:, :-1], I[1:] != I[:-1]; e[:, 1:] |= a; e[1:] |= b
        f = gaussian_filter((I > 0).astype('float32'), 7 * s.Z); gy, gx = np.gradient(f); n = np.hypot(gx, gy) + 1e-6; side = (gx * light[0] + gy * light[1]) / n * np.clip(n * 24 * s.Z, 0, 1)
        k = np.clip(1 - vary * .9 * side + vary * .75 * s.noise(38, 2), .28, 2.2); return np.clip(gaussian_filter(np.maximum(k * w * s.Z / 2, .5) - np.minimum(edt(~e), 4 * w * s.Z), .5 * s.Z) + .5, 0, 1)

    def key(s, m, w=1.9, ink=.9, **kw):
        """墨線の主版を摺る。m は形・Parts、または線そのもの（strokes の結果を lines=True で）"""
        L = m if kw.pop('lines', False) else s.outline(m, w, kw.pop('vary', .6)); return s.paint(L, grain=.05, baren=0, shift=kw.pop('shift', .25), emboss=.8, ink=ink, line=True, **kw)

    def carve(s, coord, tone, pitch=7., rough=.35):
        """彫り跡で明暗をつくる。coord の等高線に沿って並ぶ線の、墨の残る所を返す。tone: 0=白く彫り抜く 1=黒く残す"""
        c = np.asarray(coord, 'float32') / pitch + .06 * s.noise(30); i = np.floor(c); r = np.random.default_rng([s._seed, 4, s._calls]); j = r.uniform(-1, 1, 4096)[(i.astype(int) % 4096)]
        v = np.abs((c - i) * 2 - 1); t = np.clip(np.asarray(tone, 'float32') + rough * .28 * (s.noise((14, 14)) * .6 + j * .5), 0, 1); return (v < t * 1.08 - .03)

    def chatter(s, m, n=400, flow=0., size=16):
        """広く彫った白地に残る彫り残しの短い筋"""
        q = s.within(m, n); a = np.asarray(flow, 'float32') * np.ones((s.h, s.w), 'float32'); i = np.clip((q * s.Z).astype(int), 0, (s.w - 1, s.h - 1)); t = a[i[:, 1], i[:, 0]] + s.r.normal(0, .12, n); l = size * np.exp(s.r.normal(0, .5, n)) / 2
        return s.strokes([[(x - math.cos(b) * k, y - math.sin(b) * k), (x, y + s.r.normal(0, 1)), (x + math.cos(b) * k, y + math.sin(b) * k)] for (x, y), b, k in zip(q, t, l)], 2.2, 1.2, swell=.8) & (np.asarray(m) > .5)

    def frame(s, margin=26, w=1.6, notch=10):
        """絵のまわりに紙の余白を残し、細い枠線を摺る（最後に呼ぶ）。notch: 四隅のくぼみの半径。0 で直角"""
        a, b, c, d, n = margin, margin, s.lw - margin, s.lh - margin, notch; P = []
        for x, y, t0 in ((a, b, .5), (c, b, 1.), (c, d, 1.5), (a, d, 2.)): P += [(x + n * math.cos(t), y + n * math.sin(t)) for t in np.linspace(t0 * np.pi, (t0 - .5) * np.pi, 7)] if n else [(x, y)]
        m = s.mask(P, wobble=.5, size=60); s.D *= m[..., None]; s.R *= m; s.A = np.ones_like(s.A); return s.key(m, w, vary=.35)

    def image(s, paper=None, alpha=False):
        p = np.array(paper or s.tone, 'float32') * (1 + s.age[..., None] * np.array([.006, .010, .018], 'float32')); T = np.exp(-DEEP * (1 - np.exp(-(s.D / DEEP) - .45 * (s.D / DEEP)**3))); gy, gx = np.gradient(gaussian_filter(s.R, 1.1 * s.Z)); sh = 1 + np.clip((gx * .6 + gy * .8) * .16 * s.Z, -.05, .05) + .014 * s.fibre + .020 * s.laid + .022 * (s.hair - s.hair.mean()) * (1 + 2 * (1 - T.mean(2)))
        R = np.clip(T * p * sh[..., None], 0, 255)
        if alpha: return Image.fromarray((np.concatenate([R, np.clip(s.A, 0, 1)[..., None] * 255], 2) + .5).astype('uint8'), 'RGBA')
        return Image.fromarray((R + .5).astype('uint8'))


def _roll(m, dx, dy):
    from scipy.ndimage import shift
    return shift(m, (dy, dx), order=1, mode='nearest')
