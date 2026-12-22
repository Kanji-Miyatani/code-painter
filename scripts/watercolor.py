"""透明水彩の描画エンジン。

紙の上で水が広がり、顔料を運び、乾いて縁や紙の谷に残るまでを計算して塗り重ねる。
"""
import numpy as np
from numba import njit, prange
from PIL import Image
from scipy.ndimage import gaussian_filter

from sheet import *

# 絵の具: 濃さ1で紙に塗ったときの色と、紙の谷に沈む強さ（粒状化）
PIGMENTS = dict(
    rose=((236, 92, 138), .10), pink=((246, 128, 150), .08), coral=((246, 140, 112), .08), red=((214, 48, 40), .08),
    madder=((176, 34, 70), .10), orange=((244, 142, 44), .08), yellow=((250, 208, 62), .06), ochre=((222, 166, 70), .13),
    sienna=((172, 92, 52), .19), umber=((92, 62, 54), .21), leaf=((128, 182, 82), .14), sap=((132, 142, 66), .16),
    green=((58, 122, 88), .17), teal=((40, 140, 146), .18), cerulean=((92, 172, 216), .30), cobalt=((78, 128, 206), .25),
    ultra=((58, 66, 138), .30), violet=((132, 96, 176), .16), grey=((120, 118, 140), .20), ink=((52, 50, 62), .13))

DEEP = 2.6       # 紙にしみた絵の具の濃さの上限

# 塗り方。水が乾くまでの時間と、縁に顔料が溜まる強さの組
MODES = dict(
    glaze=dict(steps=190, evap=.0058, edge=3.6, spread=.05, gran=.42),                                 # 乾いた紙に塗る。縁がくっきり残る
    wet=dict(steps=260, evap=.0042, edge=0., spread=.09, coarse=2, blur=9., thick=.8),                   # 濡れた紙に置く。輪郭が溶ける
    wash=dict(steps=430, evap=.0022, edge=0., spread=.10, coarse=3, gran=.30, rough=.02),      # 空や背景の広い塗り
    dab=dict(steps=90, evap=.0125, edge=2.2, spread=.05),                                      # 点や細い線。すぐ乾く
    soft=dict(steps=0, evap=.006, edge=0., spread=0., gran=.6),                                # 流さず式どおりの濃さで置く。小さなぼかし影
    dry=dict(steps=0, evap=.006, edge=0., spread=0., gran=.3, skip=.5))                        # ドライブラシ。水を切った筆で、紙の山だけに乗せる


@njit(parallel=True, fastmath=True, cache=True)
def _flow(w, G, dep, k, h, mask, steps, spread, evap, edge, settle, tau, grav):
    """w:水 G:水に溶けた顔料 dep:紙に残った顔料 k:しみ込みやすさ h:紙の高さ tau:水が次へ進むのに要る量"""
    H, W = w.shape
    n = G.shape[2]
    eps = 1e-3
    fx = np.zeros((H, W), np.float32); fy = np.zeros((H, W), np.float32)
    cx = np.zeros((H, W, n), np.float32); cy = np.zeros((H, W, n), np.float32)
    dry = np.zeros((H, W), np.uint8)
    for _ in range(steps):
        for y in prange(H):
            for x in range(W):
                dry[y, x] = 1 if (mask[y, x] <= 0 or w[y, x] <= eps) else 0
                for ax in range(2):
                    y2 = y + ax; x2 = x + 1 - ax; f = 0.; a = w[y, x]
                    ok = y2 < H and x2 < W and mask[y, x] > 0 and mask[min(y2, H - 1), min(x2, W - 1)] > 0
                    b = w[y2, x2] if ok else 0.
                    wet = ok and (a > eps or b > eps)
                    if wet:
                        u = (k[y, x] + k[y2, x2]) * .5 * ((a + h[y, x]) - (b + h[y2, x2]) + (grav if ax == 1 else 0.) * min(a, b))
                        up = a if u > 0 else b; dn = b if u > 0 else a
                        if dn <= eps and up < tau[y, x]: u = 0.
                        f = min(max(u * up, -.22 * up), .22 * up)
                    for c in range(n):
                        q = 0.
                        if wet:
                            ca = G[y, x, c] / a if a > eps else 0.; cb = G[y2, x2, c] / b if b > eps else 0.
                            q = f * (ca if f > 0 else cb) + spread * min(a, b) * (ca - cb)
                        if ax == 0: cx[y, x, c] = q
                        else: cy[y, x, c] = q
                    if ax == 0: fx[y, x] = f
                    else: fy[y, x] = f
        for y in prange(H):
            for x in range(W):
                if mask[y, x] <= 0: continue
                w[y, x] += (fx[y, x - 1] if x > 0 else 0.) - fx[y, x] + (fy[y - 1, x] if y > 0 else 0.) - fy[y, x]
                for c in range(n):
                    G[y, x, c] = max(0., G[y, x, c] + (cx[y, x - 1, c] if x > 0 else 0.) - cx[y, x, c] + (cy[y - 1, x, c] if y > 0 else 0.) - cy[y, x, c])
                    s = settle * G[y, x, c]; G[y, x, c] -= s; dep[y, x, c] += s
                e = 0
                if y > 0 and dry[y - 1, x]: e += 1
                if y < H - 1 and dry[y + 1, x]: e += 1
                if x > 0 and dry[y, x - 1]: e += 1
                if x < W - 1 and dry[y, x + 1]: e += 1
                w[y, x] -= evap * (1. + edge * e)
                if w[y, x] <= eps:
                    w[y, x] = 0.
                    for c in range(n): dep[y, x, c] += G[y, x, c]; G[y, x, c] = 0.


class Sheet(Base):
    """1枚の紙。D:光を吸う量（塗るほど増える） A:下の絵を隠す割合（透過書き出し用）"""

    def __init__(s, w, h, seed=1, Z=None):
        super().__init__(w, h, seed, Z)
        s.D = np.zeros((s.h, s.w, 3), 'float32'); s.A = np.zeros((s.h, s.w), 'float32')
        rp = np.random.default_rng([seed, 9]); g = lambda q: (lambda a: a / a.std())(gaussian_filter(rp.standard_normal((s.h, s.w)).astype('float32'), q))
        q = max(.4, s.Z / 1.4); p = .85 * g(.62 * q) + .55 * g(1.25 * q) + .26 * g(3.6 * q) + .12 * g(9. * q); p /= p.std(); s.paper = p / np.sqrt(1 + .35 * p * p)      # 紙の凹凸（正が山、負が谷）

    # ---- 塗る -------------------------------------------------------------
    preview = dict(paper=(250, 246, 236))

    def paint(s, m, mode='glaze', hide=0., bloom=0, inside=None, into=None, flow=0., over=False, layers=1, ragged=0., **kw):
        """絵の具名=濃さ で塗る。濃さは数でも画像でもよい。例: s.paint(m, rose=.2, violet=.1*shade)
        m が小数の画像なら、その値が濃さに掛かる。
        mode: glaze / wet / wash / dab / soft / dry   hide: 透過書き出しで下を隠す割合
        bloom: 生乾きに落とす水滴の数
        into: 乾く前に差す別の色。dict(m=形, at=.3, 絵の具=濃さ)。at は乾き具合で、小さいほど広がる。列にすると何度も差せる
        flow: dry の筆の向き(ラジアン)。layers の筆の向きは dirn   skip: dry で紙の白が残る割合
        inside: この形の外へは水が出ない（中はぼかし、輪郭だけくっきりさせるとき）
        over: True なら、下の絵を紙の白へ戻してから塗る（手前に重なる物）
        layers: 2〜4 で、乾かしては一部にだけ塗り重ねる。形の中に、乾いた縁と色の段が残る（広い面・木立・岩・影に）
        ragged: 0〜1。輪郭の所々で筆がかすれ、紙の目が白く残る（速い筆の縁）"""
        if getattr(m, 'solid', False): over, m.solid = True, False         # 回転体の1回目は、下の絵を抜いてから
        m = m.mask if isinstance(m, Parts) else m
        o = dict(MODES[mode]); pig = {k: kw.pop(k) for k in list(kw) if k in PIGMENTS}; dirn = kw.pop('dirn', None); o.update(kw); m = np.asarray(m, 'float32') * np.ones((s.h, s.w), 'float32')
        b = o.pop('blur', 0); skip = o.pop('skip', None)
        if b: m = s.blur(m, b)
        if ragged:                                                        # 縁の一部だけ、紙の谷に絵の具が届かない
            d = edt(m > .3) / s.Z; t = 13 * ragged * ramp(-.1, 1.1, s.noise(70)); m = m * np.clip((d - t * (.45 - .42 * s.paper - .25 * s.noise((26, 5), 2))) * s.Z + .5, 0, 1)
        if layers > 1:
            base = m; full = base > .3; ys, xs = np.nonzero(full.any(1))[0], np.nonzero(full.any(0))[0]; k = dict(mode=mode, inside=inside, **{a: b for a, b in o.items() if a not in MODES[mode] or b != MODES[mode][a]})
            s.paint(base, bloom=bloom, into=into, hide=hide, over=over, **{a: np.asarray(v) * .55 for a, v in pig.items()}, **k)
            if len(ys):
                e = max(16., min(ys[-1] - ys[0], xs[-1] - xs[0]) / s.Z * .42)
                a0 = s.r.uniform(-.7, .7) if dirn is None else dirn
                for j in range(layers - 1):                                   # 太い筆で数画ずつ。重なった所が一段濃くなる
                    c = s.within(full * ramp(-1.2, .8, s.noise(e * 1.4)), 9 - 2 * j); L = e * s.r.uniform(.5, 1.1, len(c)); a = a0 + s.r.normal(0, .28, len(c)); b = s.r.normal(0, .12, len(c))
                    q = s.strokes([smooth([(x + l * t * math.cos(k) - l * h * (t * t - .3) * math.sin(k), y + l * t * math.sin(k) + l * h * (t * t - .3) * math.cos(k)) for t in (-1, -.4, .2, 1)], 6) for (x, y), l, k, h in zip(c, L, a, b)], e * (.42 - .10 * j), e * .16, wobble=2.2, swell=.35); q = s.fade(q & full, ramp(.1, .9, s.noise(e)), min(14, e * .2)); s.paint(base * q, 'glaze', inside=inside, steps=130, evap=.0085, edge=5., **{a: np.asarray(v) * (.62 / (layers - 1) + .12) for a, v in pig.items()})
            return s
        if skip is not None:                                              # 紙の山と筆の筋にだけ乗せる
            v = s.y * math.cos(flow) - s.x * math.sin(flow); i = ((v - v.min()) * .55).astype(int); z = np.random.default_rng([s._seed, 3, s._calls]).standard_normal(int(i.max()) + 2); t = .5 + .30 * s.paper + .16 * z[i] + .14 * s.noise(34); m = m * ramp(skip - .10, skip + .14, t)
        reg = m > .004; f = m * reg                                       # m の値はそのまま濃さに掛かる。薄い所で急に切れない
        if inside is not None: reg = reg & (np.asarray(inside) > .02); f = f * reg
        if over: s.lift(s.close(reg, 3), .97)
        if hide: s.A = np.maximum(s.A, s.blur(np.clip(f, 0, 1), .5) * hide)
        if not pig: return s
        dr = None
        if bloom:
            dr = np.zeros((s.h, s.w), 'float32')
            for x, y in s.within(reg, int(bloom)): R = s.r.uniform(.018, .06) * min(s.lw, s.lh); dr += 1.3 * np.exp(-((s.x - x)**2 + ((s.y - y) * 1.15)**2) / R**2)
        late = []
        for d in ([into] if isinstance(into, dict) else into or []):
            d = dict(d); q = np.asarray(d.pop('m'), 'float32'); at = d.pop('at', .3); w = 26 * (1 - at)**2                    # 濡れているほど、水に押されて枝分かれしながら広がる
            if w > 2: a, b_ = s.noise(max(18, w)), s.noise(max(18, w)); yy, xx = np.mgrid[0:s.h, 0:s.w].astype('float32'); q = s.blur(map_coordinates(q, [yy + a * w * s.Z, xx + b_ * w * s.Z], order=1, mode='nearest'), w * .30)
            q = q * reg; late.append((at, q, {k: np.clip(q * v, 0, None) for k, v in d.items()}))
        s._wash(reg, {k: np.clip(f * v, 0, None) for k, v in pig.items()}, dr, late=late, **o); return s

    def _wash(s, reg, paint, drops, steps, evap, edge, spread, coarse=1, gran=1., rough=.03, settle=.004, tau=.2, grav=0., perm=.16, vary=.45, thick=0., late=()):
        if not reg.any(): return
        ys, xs = np.nonzero(reg.any(1))[0], np.nonzero(reg.any(0))[0]; q = 8
        y0, y1, x0, x1 = max(0, ys[0] - q), min(s.h, ys[-1] + q), max(0, xs[0] - q), min(s.w, xs[-1] + q); B = (slice(y0, y1), slice(x0, x1)); h0, w0 = y1 - y0, x1 - x0   # 塗る範囲だけ計算
        cut = lambda a: np.array(a[B], 'float32') if coarse == 1 else np.array(Image.fromarray(np.asarray(a[B], 'float32')).resize((max(1, w0 // coarse), max(1, h0 // coarse)), Image.BOX))
        names = list(dict.fromkeys([*paint, *(k for _, _, d in late for k in d)])); late = sorted(late, key=lambda t: t[0])
        ms = (cut(reg) > .5).astype('float32'); w = ms.copy(); sh = w.shape; G = np.stack([cut(paint[k]) if k in paint else np.zeros_like(ms) for k in names], 2) * ms[..., None]; dep = np.zeros_like(G); slow = 1 / (1 + (G.sum(2) / thick)**2) if thick else 1.
        pp = cut(s.paper) if coarse == 1 else np.zeros_like(w); k0 = perm * np.exp(vary * s.noise(14 / coarse + 3, 3, .6, sh) + .35 * pp); t = np.clip(tau * (1 + .7 * s.noise(9, 3, .6, sh)), .02, 3).astype('float32')
        lim = lambda: np.clip(k0 * slow, .01, .21 / max(1., float(w.max()))).astype('float32'); k = lim()                                # 水が多いほど流れを抑えないと格子模様が出る
        done = 0
        while done < steps:
            if drops is not None and done >= steps * .5: w += cut(drops) * ms; k = lim(); drops = None
            while late and done >= steps * late[0][0]:                                                                            # 乾く前に別の色を差す。濃い絵の具ほど動かない
                _, q, d = late.pop(0); q = cut(q) * ms; w += .30 * q
                for n_, p in d.items(): G[..., names.index(n_)] += cut(p) * ms
                slow = 1 / (1 + (G.sum(2) / .8)**2); k = lim()
            _flow(w, G, dep, k, (pp * rough).astype('float32'), ms, 20, spread, evap, edge, settle, t, grav); done += 20
            if drops is None and not late and w.max() <= 0: break                                                                              # 乾いたら終わり
        dep += G
        if coarse > 1:                                                                                                            # 元の細かさへ戻し、形の縁は細かい方に合わせ直す
            up = lambda a: np.asarray(Image.fromarray(a).resize((w0, h0), Image.BICUBIC)); near = np.maximum(gaussian_filter(ms, 1.), 1e-4)
            dep = np.stack([up(np.where(ms > 0, dep[..., c], gaussian_filter(dep[..., c], 1.) / near)) for c in range(dep.shape[2])], 2).clip(0) * reg[B][..., None]
        gm = (gran * (.35 + .95 * ramp(-1.1, 1.1, s.noise(80, 2))))[B]                                                               # 粒立ちは、水の溜まり方しだいで場所ごとに違う
        for c, name in enumerate(names):
            rgb, g = PIGMENTS[name]; g = g * gm; s.D[B] += (dep[..., c] * np.exp(-g * s.paper[B] - g * g * .4))[..., None] * density(rgb)

    def pencil(s, paths, dark=.85, w=1.35):
        """鉛筆の下描き（最初に呼ぶ。透明な絵の具の下に透けて残る）。paths は点の列の列。形から起こすなら s.pencil(s.trace(m))"""
        im, d = s._canvas(); r = np.random.default_rng([s._seed, 13, s._calls]); s._calls += 1
        for P in paths:
            P = s._pt(smooth(P, 3)); n = len(P) - 1; p = r.uniform(.55, 1.) * (.62 + .38 * np.sin(np.linspace(.35, 2.9, n + 1) + r.normal(0, .4))) * (1 + .12 * gaussian_filter(r.standard_normal(n + 1), 2))
            for i in range(n): d.line([P[i], P[i + 1]], fill=int(255 * min(1, max(.1, p[i]))), width=max(1, int(round(w * s.Z * (.7 + .5 * p[i])))))
        a = gaussian_filter(np.asarray(im, 'float32') / 255, .38 * s.Z); s.D += (a * np.clip(.62 + .55 * s.paper, 0, 1.3) * dark * 1.5)[..., None] * np.array([1., 1., .94], 'float32'); return s

    def blot(s, m, amount=.45, size=16):
        """生乾きの絵の具を紙や布で押さえて吸い取った、まだらな明るみ。花びら・果実・雲・岩の光の側に"""
        t = .55 * s.noise(size, 4, .7) + .30 * s.paper + .35 * s.noise(size * 3); return s.lift(np.asarray(m, 'float32') * ramp(-.35, .9, t), amount)

    def scrape(s, paths, w0=2., w1=.8, amount=.85):
        """乾いた絵の具を小刀で引っかいて、紙の白を出す。光る草・水のきらめき・枝"""
        return s.lift(s.strokes(paths, w0, w1, swell=.7) * np.clip(.75 + .5 * s.paper, 0, 1), amount)

    def margin(s, size=22, rough=2.2):
        """絵のまわりに塗り残しの余白を残す（最後に呼ぶ）。縁は筆の止まった跡でふぞろいになる"""
        d = np.minimum(np.minimum(s.x, s.lw - s.x), np.minimum(s.y, s.lh - s.y)); q = d + rough * (.8 * s.noise(170, 2) + .5 * s.noise(24, 2) * ramp(-.2, 1.2, s.noise(120)) + .3 * s.paper); return s.lift(ramp(size + .8, size - .8, q), 1.)

    def reflect(s, y, m=None, amount=.8, ripple=5., blur=3.):
        """y より下の水面（m で限れる）に、上の絵をさかさに写す。濡れた紙の上のようにぼけ、手前ほど横に崩れる"""
        yy, xx = np.mgrid[0:s.h, 0:s.w].astype('float32'); d = (s.y - y).clip(0); u = 2 * y * s.Z - yy + s.noise((60, 5), 2) * ripple * s.Z * ramp(0, 60, d); u2 = xx + s.noise((90, 7), 2) * ripple * 1.6 * s.Z * ramp(0, 120, d); on = ramp(0, 2, s.y - y) * (1 if m is None else np.asarray(m, 'float32')); g = np.exp(-.16 * s.paper)
        for c in range(3): s.D[..., c] += on * amount * g * s.blur(map_coordinates(s.blur(s.D[..., c], blur), [u, u2], order=1, mode='nearest'), 1.)
        return s

    def lift(s, m, amount=.8):
        """絵の具を抜いて紙の白へ戻す（マスキング液・拭き取り）。後から明るい物を描く場所に使う"""
        s.D *= (1 - np.clip(np.asarray(m, 'float32') * amount, 0, 1))[..., None]; return s

    # ---- 書き出す ---------------------------------------------------------
    def image(s, paper=None, alpha=False):
        """alpha=False: 白い紙に描いた絵（ページでは multiply で重ねる）。paper=(r,g,b) で紙の色。alpha=True: 透過"""
        T = np.exp(-DEEP * (1 - np.exp(-(s.D / DEEP) - .45 * (s.D / DEEP)**3)))
        if not alpha:
            gy, gx = np.gradient(gaussian_filter(s.paper, .5 * s.Z)); c = np.array(paper or (255, 255, 255), 'float32') * (1 + (np.clip(-.016 * (gx * .6 + gy * .8) * s.Z, -.03, .03)[..., None] + .006 * s.paper[..., None] if paper else 0)); return Image.fromarray((np.clip(T * c, 0, 255) + .5).astype('uint8'))
        P = np.asarray(paper or (255, 252, 246), 'float32') / 255; mn = T.min(2); a = 1 - (1 - s.A) * mn; h = (1 - s.A)[..., None]
        rgb = np.clip((T * (1 - h) * P + h * (T - mn[..., None])) / np.maximum(a, 1e-3)[..., None], 0, 1); return Image.fromarray((np.concatenate([rgb, a[..., None]], 2) * 255 + .5).astype('uint8'), 'RGBA')
