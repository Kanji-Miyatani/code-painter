"""油絵の描画エンジン。

1本ずつの筆を、毛の筋・絵の具の減り・下の色を拾う混ざりまで計算して置く。
絵の具には厚みがあり、最後に斜めの光を当てて盛り上がりを見せる。
"""
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter

from sheet import *

# 絵の具（チューブから出した色）。水彩と同じ名前で、白だけ加わる
PIGMENTS = {k: density(v) for k, v in dict(
    white=(250, 246, 236), rose=(206, 62, 104), pink=(240, 158, 162), coral=(238, 124, 92), red=(200, 36, 30), madder=(126, 22, 44), orange=(236, 120, 30), yellow=(250, 204, 44), ochre=(206, 152, 66),
    sienna=(138, 64, 34), umber=(74, 52, 40), leaf=(134, 166, 62), sap=(82, 98, 40), green=(26, 92, 72), teal=(20, 104, 116), cerulean=(74, 152, 192), cobalt=(42, 84, 168), ultra=(34, 38, 106),
    violet=(88, 52, 116), grey=(124, 120, 120), ink=(30, 28, 34)).items()}

# 筆づかい。load:絵の具の量 length:筆幅の何倍引くか bristle:毛筋の強さ broken:一筆ごとの色のずれ（全体の強さ） mixed:一筆の中に残る混ざりむら dryout:筆の終わりのかすれ pick:下の色を拾う強さ cover:埋める割合
# ratio:混ぜる割合の狂い value:明るさの差 residue:筆に残った前の絵の具 warm:割合と関係なく暖色・寒色へ振れる分 uneven:一筆ごとの絵の具の量の差 hug:向きの場への寄り方 ridge:両わきと抜きに寄る盛り上がり steal:隣の色を拾いに行く距離（筆幅に対する倍率） tooth:布目と前の層の凹凸への引っかかり。どれも既定で足り、ふだんは渡さない
COMMON = dict(ratio=3.6, value=2.6, residue=4.2, warm=.35, mixed=.10, dryout=.75, uneven=.38, hug=.16, ridge=1., steal=1., tooth=1.)
MODES = dict(
    brush=dict(load=.50, length=3.6, bristle=.62, broken=.095, pick=.012, cover=1.15, turn=.30),            # ふつうの筆
    thin=dict(load=.28, length=5., bristle=.35, broken=.05, pick=.004, cover=1.3, turn=.35),              # 薄く溶いた下塗り。布目が見える
    dry=dict(load=.17, length=4.5, bristle=.9, broken=.05, pick=.002, cover=.6, turn=.12),                # かすれ。下の色が筋の間に残る
    knife=dict(load=1.05, length=2.2, bristle=.10, broken=.07, pick=.022, cover=.9, turn=.40),            # ナイフ。平らで縁が立つ
    soft=dict(load=.30, length=3.2, bristle=.25, broken=.015, pick=.03, cover=1.6, turn=.2))             # なじませる。境目をぼかす


@njit(cache=True, fastmath=True)
def _brush(C, T, A, tooth, allow, seen, P, i0, i1, W, col, load, B, ends, flat, pick, rel, rnd, M, mixv, press, dry, tab, ridge, z1, press_in):
    """P:(筆,点,2) 実px  B:(筆,毛) 毛の高さ  C:色(光を吸う量) T:厚み A:塗られた割合
    M:(筆,毛) 混ざり残り mixv:(筆,3) その色の向き press:(筆,3) 入り・抜きの細り、中ほどの揺れ dry:(筆) 終わりまでに減る絵の具 tab:毛先の震え"""
    H, Wd = T.shape; K = B.shape[1]; bc = np.empty((K, 3), np.float32); ld = np.empty(K, np.float32); st = .62
    for i in range(P.shape[0]):
        a, b = i0[i], i1[i]
        if b <= a: continue
        L = 0.
        for k in range(a, b): L += np.hypot(P[i, k + 1, 0] - P[i, k, 0], P[i, k + 1, 1] - P[i, k, 1])
        if L < 1.: continue
        hw = W[i] * .5; nb = min(K, max(3, int(W[i] / rel)))
        for q in range(nb):
            ld[q] = load[i]
            for c in range(3): bc[q, c] = max(0., col[i, c] * (1. + .16 * (B[i, q] - .5) * (1. - flat)) + mixv[i, c] * M[i, q])
        d = 0.; k = a; seg = np.hypot(P[i, k + 1, 0] - P[i, k, 0], P[i, k + 1, 1] - P[i, k, 1]); s0 = 0.
        while d < L:
            while d > s0 + seg and k < b - 1: s0 += seg; k += 1; seg = np.hypot(P[i, k + 1, 0] - P[i, k, 0], P[i, k + 1, 1] - P[i, k, 1])
            f = min(1., (d - s0) / (seg + 1e-6)); x = P[i, k, 0] + (P[i, k + 1, 0] - P[i, k, 0]) * f; y = P[i, k, 1] + (P[i, k + 1, 1] - P[i, k, 1]) * f
            k0 = max(a, k - 1); k2 = min(b, k + 2)                                                                           # 節での向きをならし、曲がり目に筋を出さない
            tx = (P[i, k + 1, 0] - P[i, k0, 0]) / (k + 1 - k0) * (1 - f) + (P[i, k2, 0] - P[i, k, 0]) / (k2 - k) * f; ty = (P[i, k + 1, 1] - P[i, k0, 1]) / (k + 1 - k0) * (1 - f) + (P[i, k2, 1] - P[i, k, 1]) / (k2 - k) * f
            n = np.hypot(tx, ty) + 1e-6; nx = -ty / n; ny = tx / n; u = d / L
            hw = W[i] * .5 * (1. - press[i, 0] * max(0., 1. - u / .22)**2 - press[i, 1] * max(0., (u - .6) / .4)**1.6 + press[i, 2] * np.sin(u * 5.3 + i)); v = -hw
            while v <= hw:
                px = int(x + nx * v + .5); py = int(y + ny * v + .5); r = v / hw; v += st
                if px < 0 or py < 0 or px >= Wd or py >= H or seen[py, px] == i + 1: continue
                if allow[py, px] <= 0: continue
                z = (r + 1.) * .5 * nb - .5; q = int(max(0., min(nb - 1., z))); q2 = min(nb - 1, q + 1); z = min(1., max(0., z - q)); e = ends[i, q] * (1 - z) + ends[i, q2] * z; bb = B[i, q] * (1 - z) + B[i, q2] * z
                bb = .5 + (bb - .5) * min(1.3, max(0., .35 + .75 * tab[(i * 29 + (q // 3) * 53 + int(d / z1 / 9.)) % 4001]))                 # 溝は、筆の途中で消えたり出たりする
                c0 = rnd[i] * (1. - np.sqrt(max(0., 1. - r * r))); sh = hw * min(1., L / (3.6 * hw)); g0 = d - sh * (c0 + (1 - flat) * .30 * e + flat * .06 * e); g1 = L - d - sh * (c0 + (1 - flat) * 1.1 * e + flat * .12 * e); gg = min(g0, g1)
                if gg <= 0: continue
                seen[py, px] = i + 1
                g = min(ld[q], .42); a1, a2 = tab[(q * 61 + i * 17) % 4001], tab[(q * 7 + i * 5 + int(d / rel * .13) * 131) % 4001]                       # 毛先の震え。畝がとぎれて細かく立つ
                h = ld[q] + g * ((1.3 * (bb - .5) if flat < .5 else 0.) + (1. - .6 * flat) * (.46 * a1 + .30 * a2))                                      # 溝の深さには限りがある。厚く盛っても、深く彫れるわけではない
                cov = (h * (1. - .30 * r * r) * 2.6 + tooth[py, px] * press_in[i] + .12) / .30                                                # 絵の具が足りない所は、布目と前の筆の高い所にだけ付く
                cov = max(0., min(1., cov)) * min(1., gg / 1.4) * min(1., (hw + .5 - abs(v - st)) / 1.2) * min(1., allow[py, px])            # 縁は1〜2画素かけて薄くする
                w_ = min(1., gg / 1.4) * min(1., (hw + .5 - abs(v - st)) / 1.2) * min(1., allow[py, px])
                stain = w_ * max(0., min(.62, h * 1.7 - .22)); cov_ = max(cov, stain)                                         # 布目の奥にも、油を含んだ色がにじんで届く
                if cov_ <= 0: continue
                for c in range(3): old = C[py, px, c]; C[py, px, c] = old + (bc[q, c] - old) * cov_; bc[q, c] += (old - bc[q, c]) * pick * A[py, px]
                side = 1 if r > 0 else 0; g = tab[(i * 37 + side * 997 + int(d / z1 / 9.)) % 4001] + .8 * tab[(i * 13 + side * 499 + int(d / z1 / 31.)) % 4001]     # 縁の盛り上がりは、とぎれとぎれに立つ
                rim = 1. + ridge * h * (max(0., g + .1) * 1.9 * np.exp(-(hw - abs(r) * hw) / (1.0 * z1)) + 2.2 * np.exp(-gg / (1.1 * z1)) * (1. if g1 < g0 else .25))                       # 押しのけられた絵の具が、両わきと抜きに鋭く寄る
                T[py, px] = T[py, px] * (1. - .62 * cov) + cov * h * rim; A[py, px] += (1. - A[py, px]) * cov_
            for q in range(nb): ld[q] *= 1. - st * dry[i] * (.5 + 1.2 * u) / L
            d += st


class Canvas(Base):
    """1枚の画布。C:色（光を吸う量） T:絵の具の厚み A:塗られた割合"""

    def __init__(s, w, h, seed=1, Z=None, ground='sienna', tone=.42, weave=.55):
        """ground: 有色下地の絵の具（辞書なら混色） tone: 下地の濃さ  weave: 布目の強さ"""
        super().__init__(w, h, seed, Z); rp = np.random.default_rng([seed, 9]); g = lambda a, b: gaussian_filter(rp.standard_normal((s.h, s.w)).astype('float32'), (a, b)); p = max(2.6, 2.9 * s.Z)
        yy, xx = np.mgrid[0:s.h, 0:s.w].astype('float32'); n1, n2 = g(9 * s.Z, 1.2), g(1.2, 9 * s.Z); n1, n2 = n1 / n1.std(), n2 / n2.std()
        a, b = np.abs(np.cos(np.pi * (xx / p + .10 * n1))), np.abs(np.cos(np.pi * (yy / p + .10 * n2))); over = .5 + .5 * np.sign(np.cos(np.pi * np.floor(xx / p + .5)) * np.cos(np.pi * np.floor(yy / p + .5)))
        n3 = g(1.6 * s.Z, 1.6 * s.Z); n3 = n3 / n3.std(); s.cloth = np.clip(np.maximum(np.maximum(a * (.62 + .38 * over + .10 * n1), b * (1 - .38 * over + .10 * n2)), .50 + .22 * n3), 0, 1).astype('float32'); s.weave = weave   # 織り目のすき間は、所々しか開いていない
        base = s.mix(**(ground if isinstance(ground, dict) else {ground: 1})) if ground else 0; v = s.noise(150); v2 = g(.9, 7 * s.Z); s.C = (np.ones((s.h, s.w, 3), 'float32') * density((244, 238, 224)) + base * (tone * (1 + .16 * v + .5 * v2 / v2.std() * .16) * (1.12 - .24 * s.cloth))[..., None]).astype('float32')
        s.T = np.zeros((s.h, s.w), 'float32'); s.A = np.zeros((s.h, s.w), 'float32'); s._pal = dict(ground) if isinstance(ground, dict) else {ground or 'umber': 1.}; s._drift = np.stack([s.noise(170) * .7 + s.noise(48, 2) * .7, s.noise(210) * .7 + s.noise(60, 2) * .7], 2).astype('float32')     # 絵の具を練り直すたびの、混ぜ加減のゆるやかな移り

    def mix(s, **pig):
        """混色。割合（数でも画像でもよい）で混ぜた色"""
        t = sum(np.asarray(v, 'float32') for v in pig.values()); o = sum(np.asarray(v, 'float32')[..., None] * PIGMENTS[k] for k, v in pig.items()); return o / np.maximum(t, 1e-4)[..., None]

    def along(s, m, wave=90, around=False):
        """筆の向き。形があれば輪郭に沿って回り、輪郭から遠い所はゆるく揺れる。
        Parts / ribbon は付け根から先へ（葉・花びら・胴）。around=True なら部品ごとに輪郭を回る（果実）"""
        w = s.noise(wave) * .42 + s.noise(wave * 3) * .38
        if isinstance(m, Parts) and around: I = m.ids; e = np.zeros(I.shape, bool); e[:, 1:] |= I[:, 1:] != I[:, :-1]; e[1:] |= I[1:] != I[:-1]; m = m.mask & ~e
        if isinstance(m, Parts): gy, gx = np.gradient(gaussian_filter(m.u, 1.)); return np.where(m.mask, np.arctan2(gy, gx), w)
        m = np.asarray(m, 'float32') * np.ones((s.h, s.w), 'float32')
        if m.min() > .5: return w
        d = edt(m > .5); R = max(4., np.percentile(d[d > 0], 95) if d.max() > 0 else 4.); gy, gx = np.gradient(gaussian_filter(np.minimum(d, R * .9), R * .18)); k = np.hypot(gx, gy); t = np.arctan2(gx, -gy); k = np.clip(k / .5, 0, 1) * np.where(d > 0, .12 + .88 * np.exp(-(d / (R * .42))**2), 0)   # 縁では輪郭に沿い、中ほどは向きをほどく
        return .5 * np.arctan2(k * np.sin(2 * t) + (1 - k) * np.sin(2 * w), k * np.cos(2 * t) + (1 - k) * np.cos(2 * w))

    def paint(s, m, mode='brush', size=30, flow=None, edge=.18, order=True, detail=.10, over=True, **kw):
        """絵の具名=割合 で混ぜた色を、筆で埋める。割合は数でも画像でもよい（陰や色の移りは式で書く）。
        size: 筆幅。(48, 20, 9) のように渡すと、大きい筆で全体を置き、細い筆は形がまだ合っていない所だけに入れる
        flow: 筆の向き（角度。数か画像）。省くと形に沿う   edge: 形からのはみ出し（筆幅に対する割合。0でぴったり、大きいほど縁が消える）
        mode: brush / thin / dry / knife / soft   detail: 細い筆を入れる色の差のしきい値   over: ほかの画材と書き方をそろえるためだけの引数（油絵はいつも下を隠す）"""
        o = dict(COMMON, **MODES[mode]); pig = {k: kw.pop(k) for k in list(kw) if k in PIGMENTS}; o.update(kw); one = np.ones((s.h, s.w), 'float32'); pig = {k: np.asarray(v, 'float32') * one for k, v in pig.items()}; goal = s.mix(**pig)
        M = (m.mask if isinstance(m, Parts) else np.asarray(m, 'float32') * one > .5); th = np.asarray(getattr(m, 'flow', None) if flow is None and hasattr(m, 'flow') else s.along(m) if flow is None else flow, 'float32') * one; sizes = size if isinstance(size, (tuple, list)) else (size,)
        if not M.any(): return s
        area = float(M.mean()); o['amp'] = min(1., max(.65, (.06 / area)**.22))                                                  # 空や壁のような広い面ほど、よく練った色で静かに塗る
        out = edt(~M) / s.Z; ins = edt(M) / s.Z
        for j, w in enumerate(sizes):
            g = w * math.sqrt(.42 * o['length'] / 2.2 / o['cover']); ny, nx = int(s.lh / g) + 2, int(s.lw / g) + 2; q = np.stack(np.meshgrid(np.arange(nx), np.arange(ny)), -1).reshape(-1, 2) * g + s.r.uniform(-.62, .62, (nx * ny, 2)) * g; f = goal
            if w > 3: f = np.stack([gaussian_filter(goal[..., c], w * .16 * s.Z) for c in range(3)], 2)
            keep = s._at(M, q) & (s._at(ins, q) > min(w * .22, ins.max() * .35))
            if j: err = np.abs(np.exp(-f) - np.exp(-np.stack([gaussian_filter(s.C[..., c], w * .25 * s.Z) for c in range(3)], 2))).max(2); keep &= s._at(err, q) > detail * s.r.uniform(.6, 1.5, len(q))
            lay = lambda q: s._lay(q, None, w, np.where(s._at(M, (p := q + s.r.normal(0, .42 * w * o['steal'], q.shape)))[:, None], s._at(f, p), s._at(f, q)), np.stack([s._at(v, q) for v in pig.values()], 1), np.stack([PIGMENTS[k] for k in pig]), th, np.clip(edge * w * s.Z - out * s.Z + .5, 0, 1), order, o)     # 少し隣の色を拾う
            if keep.any(): lay(q[keep])
            if j == 0 and o['cover'] >= 1 and mode != 'thin':                                                                    # 下地がまとまって見える穴だけ、もう一筆でふさぐ。小さなすき間は残す
                h = max(g * .45, 5.); q = np.stack(np.meshgrid(np.arange(int(s.lw / h) + 1), np.arange(int(s.lh / h) + 1)), -1).reshape(-1, 2) * h + s.r.uniform(0, h, (int(s.lw / h + 1) * int(s.lh / h + 1), 2)); q = q[s._at(M, q) & (s._at(ins, q) > w * .12) & (s._at(gaussian_filter(s.A, max(1., .07 * w) * s.Z), q) < .55)]
                if len(q): lay(q)
        for k, v in pig.items():
            if k != 'white': s._pal[k] = s._pal.get(k, 0) + area * float(v[M].mean())
        return s

    def touch(s, paths, width=8, mode='brush', **kw):
        """一筆ずつ置く。paths は点の列の列（点が1つなら短いひと押し）。ハイライト・枝・草など、数を絞った決めの筆に
        width: 太さ。数1つか、一筆に1つずつの列   taper: 終わりの太さの割合（.3 で先細り）"""
        if np.ndim(width) and len(width) != len(paths): raise ValueError(f'touch の太さは一筆に1つずつ渡す（筆 {len(paths)} 本に対して太さ {len(width)} 個）。一筆の中で細くするなら taper=.3')
        o = dict(dict(COMMON, mixed=.06, dryout=.6, uneven=.15, tooth=.7), **dict(MODES[mode], broken=.03, pick=.004)); pig = {k: kw.pop(k) for k in list(kw) if k in PIGMENTS}; w1 = kw.pop('taper', 1.); o.update(kw); one = np.ones((s.h, s.w), 'float32'); pig = {k: np.asarray(v, 'float32') * one for k, v in pig.items()}; goal = s.mix(**pig); K = 14; Q = []; o = dict(dict(rag=1.1, round=.45 if mode != 'knife' else .2, point=1.5), **o)
        for P in paths:
            P = np.atleast_2d(np.asarray(P, float))
            if len(P) == 1: a = s.r.uniform(-.7, .3); P = np.concatenate([P - np.array([[math.cos(a), math.sin(a)]]) * width * .6, P + np.array([[math.cos(a), math.sin(a)]]) * width * .6])
            C = smooth(P, 8); l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))]); t = np.linspace(0, l[-1], K); Q.append(np.stack([np.interp(t, l, C[:, 0]), np.interp(t, l, C[:, 1])], 1))
        if Q: Q = np.array(Q); w = np.asarray(width, float) * np.ones(len(Q)); s._lay(Q[:, K // 2], Q, w, s._at(goal, Q[:, K // 2]), np.stack([s._at(v, Q[:, K // 2]) for v in pig.values()], 1), np.stack([PIGMENTS[k] for k in pig]), None, np.ones((s.h, s.w), 'float32'), False, o)
        return s

    def glaze(s, m, **pig):
        """乾いた絵の具の上に、透明な色を薄くかける。影を深くする・全体の色をまとめる。例: s.glaze(sh, madder=.1, ultra=.15)"""
        m = np.asarray(m.mask if isinstance(m, Parts) else m, 'float32') * np.ones((s.h, s.w), 'float32')
        for k, v in pig.items(): s.C += (m * np.asarray(v, 'float32'))[..., None] * PIGMENTS[k] * (1.1 - .2 * s.cloth)[..., None]
        return s

    def _at(s, a, q):
        i = np.clip((q * s.Z).astype(int), 0, (s.w - 1, s.h - 1)); return a[i[:, 1], i[:, 0]]

    def _lay(s, q, Q, w, col, W, Kp, th, allow, order, o):
        n = len(q); K = 14; r = s.r; w = np.asarray(w, float) * (r.uniform(.72, 1.18, n) if Q is None else 1.) * np.ones(n); i0, i1 = np.zeros(n, int), np.full(n, K - 1)
        lum = np.exp(-col.mean(1)); load = o['load'] * (.70 + .65 * lum) * np.exp(r.normal(-.04, o['uneven'], n))                       # 暗い色は薄く、明るい色は厚く
        wk = np.maximum(W, 0); wk = wk / np.maximum(wk.sum(1, keepdims=True), 1e-4); cb = wk @ Kp; far = np.sqrt((wk[..., None] * (Kp[None] - cb[:, None])**2).sum((1, 2))); far = (.3 / np.maximum(far, .3))**.7; dev = lambda e: np.einsum('nk,nkc->nc', np.clip(e, -1.8, 1.8) * wk, Kp[None] - cb[:, None]) * far[:, None]           # 混ぜる割合が少し狂ったときの、色の動き。白と青のように離れた色ほど、よく練る
        b = o['broken'] * o.get('amp', 1.); N = lambda *a: np.clip(r.standard_normal(a), -1.8, 1.8); dr = s._at(s._drift, q) @ np.stack([np.cos(np.arange(len(Kp)) * 2.4), np.sin(np.arange(len(Kp)) * 2.4)])   # 近くの筆は、同じ練りの絵の具を使う
        pk, pw = np.stack([PIGMENTS[k] for k in s._pal]), np.array(list(s._pal.values())); res = pk[r.choice(len(pk), n, p=pw / pw.sum())]; res = res * (cb.mean(1) / res.mean(1))[:, None]                      # 筆に残った、前の絵の具（明るさは変えない）
        mv = (dev(N(n, len(Kp))) * o['ratio'] + (res - cb) * .35 * far[:, None] + N(n, 1) * o['warm'] * np.array([-.62, .06, .80]) * (.3 + cb.mean(1, keepdims=True))) * o['mixed'] * min(1.5, o['broken'] / .08)                                         # 一筆の中に混ざりきらずに残る色
        col = np.clip(col + b * (o['ratio'] * (.8 * dev(N(n, len(Kp))) + .6 * dev(dr)) - o['value'] * N(n, 1) * (.15 + col) * np.array([1.18, 1., .66]) + o['residue'] * far[:, None] * np.abs(N(n, 1)) * (res - cb) + o['warm'] * N(n, 1) * np.array([-.62, .06, .80]) * (.3 + cb.mean(1, keepdims=True))), 0, 4)   # 一筆ごとの色のずれ。明るい筆ほど、少し暖かい
        if Q is None:                                                                                                   # 向きの場をたどって筆の通り道をつくる
            L = w * o['length'] * np.exp(r.normal(-.05, .32, n)) / (K - 1); Q = np.zeros((n, K, 2)); mid = K // 2; Q[:, mid] = q; t0 = s._at(th, q) + r.normal(0, o['turn'], n); flip = np.where(r.random(n) < .5, 0, np.pi) if order is not None else 0
            for sg, rng in ((1, range(mid + 1, K)), (-1, range(mid - 1, -1, -1))):
                p, t = q.copy(), t0.copy()
                for k in rng:
                    p = p + sg * np.stack([np.cos(t), np.sin(t)], 1) * L[:, None]; a = s._at(th, p); d = np.angle(np.exp(2j * (a - t))) / 2; t = t + np.clip(d, -o['hug'], o['hug']); Q[:, k] = p
                    stop = (s._at(allow, p) <= 0) & ((i1 == K - 1) if sg > 0 else (i0 == 0))
                    if sg > 0: i1 = np.where(stop & (i1 == K - 1), k, i1)
                    else: i0 = np.where(stop & (i0 == 0), k, i0)
            back = flip > 0; Q[back] = Q[back][:, ::-1]; i0, i1 = np.where(back, K - 1 - i1, i0), np.where(back, K - 1 - i0, i1)
            if order: k = np.argsort(lum + r.normal(0, .22, n)); q, Q, w, col, mv, load, i0, i1 = q[k], Q[k], w[k], col[k], mv[k], load[k], i0[k], i1[k]   # 暗い色から明るい色へ
        N = 40; B = gaussian_filter(r.standard_normal((n, N)), (0, .75)); B = np.clip(.5 + o['bristle'] * .32 * B / B.std(), 0, 1.3).astype('float32'); E = np.clip(np.abs(gaussian_filter(r.standard_normal((n, N)), (0, .9))) * 1.1 * o.get('rag', 1.), 0, 1).astype('float32')
        MX = gaussian_filter(r.standard_normal((n, N)), (0, 2.6)); MX = (MX / MX.std()).astype('float32'); pr = np.stack([r.uniform(.05, .5, n), r.uniform(0, .55, n) * o.get('point', 1.), r.normal(0, .06, n)], 1).astype('float32'); dy = np.clip(r.normal(o['dryout'], .25, n), .1, 1.6).astype('float32'); tab = np.clip(r.standard_normal(4001), -1.7, 2.2).astype('float32')
        Tb = gaussian_filter(s.T, 2.2 * s.Z); tooth = ((s.cloth - 1) * (1 - np.minimum(.62, Tb * .75)) * 1.75 + np.clip(s.T - Tb, -.5, .5) * 1.5).astype('float32')           # 筆が触れる高さ: 布目と、前の層の凹凸
        _brush(s.C, s.T, s.A, tooth, allow.astype('float32'), np.zeros((s.h, s.w), np.int32), (Q * s.Z).astype('float32'), i0, i1, (w * s.Z).astype('float32'), col.astype('float32'), load.astype('float32'), B, E, 1. if o['bristle'] < .15 else 0., o['pick'] / s.Z**2, 1.25 * s.Z, (o.get('round', .25) * np.exp(r.normal(.25, .6, n))).clip(0, 1.4).astype('float32'), MX, mv.astype('float32'), pr, dy, tab, o['ridge'], s.Z, (np.clip(w / 18, .28, 1) * o['tooth']).astype('float32'))                 # 細い筆は布目の奥まで届くので、線がとぎれにくい

    def image(s, paper=None, alpha=False, light=(-.62, -.70), relief=1.):
        """斜め上からの光で、絵の具の盛り上がりと布目を見せる"""
        from PIL import Image
        h = (gaussian_filter(s.T, .36 * s.Z) * 2.6 + gaussian_filter(s.T, 1.5 * s.Z) * .6) * s.Z + s.cloth * s.weave * np.exp(-1.0 * s.T) * s.Z * 1.0; gy, gx = np.gradient(h); d = (gx * light[0] + gy * light[1]) * .46 * relief / s.Z**.5
        shade = 1 + np.where(d > 0, .42, .62) * np.tanh(d); gloss = np.clip(np.tanh(d) - .42, 0, 1)**2 * .28; R = np.clip(np.exp(-s.C) * shade[..., None] + gloss[..., None], 0, 1)
        if alpha: return Image.fromarray((np.concatenate([R, np.clip(s.A * 1.4, 0, 1)[..., None]], 2) * 255 + .5).astype('uint8'), 'RGBA')
        return Image.fromarray((R * 255 + .5).astype('uint8'))
