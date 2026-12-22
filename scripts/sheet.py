"""画材に共通の土台。座標・むら・形・陰をつくる道具と、書き出し。

座標・太さ・模様の大きさはすべて「論理px」で書く。実際の解像度は倍率 Z で変わるので、
下描き(Z=0.6)も仕上げ(Z=1.5)も同じコードで描ける。
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt as edt
from scipy.ndimage import find_objects, gaussian_filter, label, map_coordinates, maximum_filter
from scipy.ndimage import shift as _shift
from scipy.spatial import cKDTree


def density(rgb):
    """色を「光を吸う量」へ。足し算で重ねられる"""
    return -np.log(np.clip(np.asarray(rgb, 'float32') / 255, .02, .998))


def ramp(a, b, x):
    """x が a→b のとき 0→1 へなめらかに変わる（a>b なら逆向き）"""
    t = np.clip((np.asarray(x, 'float32') - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Parts:
    """重なり合う部品（花びら・葉・うろこ等）を1枚の番号画像にまとめたもの。何百枚でも1回の塗りで済む"""

    def __init__(s, ids, u, v):
        m = ids > 0; ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]; U, V = np.zeros_like(u), np.zeros_like(v)
        if len(ys):                                                       # 形の外は、近くなら縁の値を延ばし、遠くは0（輪郭をぼかして塗ったときに、縁へ余計な色が乗らない）
            p = 40; B = (slice(max(0, ys[0] - p), ys[-1] + p), slice(max(0, xs[0] - p), xs[-1] + p)); d, (i, j) = edt(~m[B], return_indices=True); U[B], V[B] = np.where(d < p, u[B][i, j], 0), np.where(d < p, v[B][i, j], 0)
        s.ids, s.u, s.v, s.mask, s.n = ids, U, V, m, int(ids.max())   # u:付け根0→先端1  v:中心線からの左右（parts は長さ比、ribbon は端が±1）

    def __array__(s, dtype=None, copy=None): return s.mask.astype(dtype or bool)      # 形としても使える: lift(f)  f & m  ~f  f | g
    def __and__(s, m): return s.mask & np.asarray(m)
    def __or__(s, m): return s.mask | np.asarray(m)
    def __invert__(s): return ~s.mask
    __rand__, __ror__ = __and__, __or__

    def pick(s, values):
        """部品ごとの値を画素へ広げる（値は部品の並び順）"""
        return np.concatenate([[0], np.asarray(values, 'float32')]).astype('float32')[s.ids]


class Base:
    """1枚の画面。論理座標 s.x s.y、乱数 s.r、形をつくる関数を持つ"""
    shake = (1.4, 12)     # 手の震えの大きさと間隔（mask の既定値）

    def __init__(s, w, h, seed=1, Z=None):
        s.Z = float(Z or os.environ.get('WC_Z', 1.4)); s.lw, s.lh = w, h
        s.w, s.h = int(w * s.Z), int(h * s.Z); s.r = np.random.default_rng(seed); s._seed, s._calls, s._inner = seed, 0, 0; s.hints = []
        yy, xx = np.mgrid[0:s.h, 0:s.w].astype('float32'); s.x, s.y = xx / s.Z, yy / s.Z      # 論理座標の画像

    def hint(s, text):
        """描き方の注意を、場面ファイルの行番号つきで控える。render.py が下描きのたびに知らせる"""
        f = sys._getframe(1); here = os.path.dirname(os.path.abspath(__file__))
        while f and os.path.dirname(os.path.abspath(f.f_code.co_filename)) == here: f = f.f_back
        s.hints.append((f.f_lineno if f else 0, text))

    def noise(s, size, octaves=3, gain=.5, _shape=None):
        """なめらかなむら。平均0・分散1、size は模様の大きさ。(横, 縦) で渡すと細長いむら（木目・水面の流れ）。
        乱数は呼び出し順と段ごとに独立なので、倍率 Z を変えても同じ模様になる"""
        H, W = _shape or (s.h, s.w); lh, lw, k0 = (H, W, 1) if _shape else (s.lh, s.lw, s.Z); lx, ly = size if isinstance(size, tuple) else (size, size); o = np.zeros((H, W), 'float32'); a = 1.
        if _shape: s._inner += 1; key = [s._seed, 7, s._inner]
        else: s._calls += 1; key = [s._seed, 8, s._calls]
        for k in range(octaves):
            rk = np.random.default_rng(key + [k]); n, m = int(lh / ly) + 7, int(lw / lx) + 7; j, i = rk.uniform(1, 2, 2) * (ly * k0, lx * k0); X, Y = lx * k0, ly * k0; lx /= 2; ly /= 2
            if max(X, Y) < 2 or (k and min(X, Y) < 2): break
            z = Image.fromarray(rk.standard_normal((n, m)).astype('float32')).resize((int(m * X) + 1, int(n * Y) + 1), Image.BICUBIC)
            o += a * np.asarray(z)[int(j):int(j) + H, int(i):int(i) + W]; a *= gain
        return (o - o.mean()) / (o.std() + 1e-6)

    def blur(s, m, size):
        return gaussian_filter(np.asarray(m, 'float32'), size * s.Z)

    def _canvas(s, mode='L'):
        im = Image.new(mode, (s.w, s.h), 0); return im, ImageDraw.Draw(im)

    def _pt(s, P):
        return [(float(a) * s.Z, float(b) * s.Z) for a, b in P]

    def wobble(s, m, amount=1.4, size=12):
        """手描きの震え。くっきりした形を少し歪ませる"""
        dy, dx = s.noise(size) * amount * s.Z, s.noise(size) * amount * s.Z; yy, xx = np.mgrid[0:s.h, 0:s.w].astype('float32')
        return map_coordinates(np.asarray(m, 'float32'), [yy + dy, xx + dx], order=1, mode='nearest') > .5

    def mask(s, *polys, wobble=None, size=None):
        """多角形（点の列）を塗りの形にする。wobble: 手の震え（省くと画材に合った量）"""
        wobble, size = s.shake[0] if wobble is None else wobble, size or s.shake[1]
        im, d = s._canvas()
        for P in polys: d.polygon(s._pt(P), fill=255)
        m = np.asarray(im) > 127; return s.wobble(m, wobble, size) if wobble else m

    def strokes(s, paths, w0=3., w1=1., wobble=0., swell=0.):
        """線（茎・草・ひげ・筋）。w0→w1 へ細くなる。swell=1 で両端が細く中ほどが太い、筆の入り抜きのある線"""
        im, d = s._canvas()
        for P in paths:
            P = s._pt(P); n = max(1, len(P) - 1)
            for i in range(n): d.line([P[i], P[i + 1]], fill=255, width=max(1, int(round((w0 + (w1 - w0) * i / n) * (1 - swell + swell * math.sin(math.pi * (i + .6) / (n + .2))**.7) * s.Z))))
        m = np.asarray(im) > 127; return s.wobble(m, wobble) if wobble else m

    def dabs(s, xy, size=5., vary=.45, flat=.8, clip=3.):
        """筆先で置いた点々。大きさは対数正規（小さい点が多く、たまに大きい）。size は点ごとの列でもよい（手前ほど大きく、など）"""
        im, d = s._canvas(); q = np.linspace(0, 2 * np.pi, 8, endpoint=False); xy = np.asarray(xy, float).reshape(-1, 2)
        for (x, y), z in zip(xy, np.broadcast_to(np.asarray(size, float), len(xy))):
            R = float(z) * min(clip, math.exp(s.r.normal(0, vary))); k = R * (1 + s.r.normal(0, .2, 8)); a = s.r.uniform(-.6, .6); t = q + s.r.uniform(0, 1)
            U, V = np.cos(t) * k, np.sin(t) * k * flat
            d.polygon(s._pt(smooth(np.stack([x + U * math.cos(a) - V * math.sin(a), y + U * math.sin(a) + V * math.cos(a)], 1), 4, True)), fill=255)
        return np.asarray(im) > 127

    def within(s, field, n):
        """field の濃い所ほど多く、n 個の点を散らす（論理座標）"""
        p = np.clip(np.asarray(field, 'float32'), 0, None).ravel(); c = np.cumsum(p, dtype='float64')
        i = np.searchsorted(c, s.r.uniform(0, c[-1], n)); return np.stack([i % s.w, i // s.w], 1) / s.Z

    def parts(s, items, gap=2.):
        """部品 dict(P=輪郭, a=付け根, b=先端) を奥から順に置く。gap は部品どうしの間に残す紙の白"""
        im, d = s._canvas('I'); ax = [(0, 0, 1, 1)]
        for i, p in enumerate(items, 1):
            P = s._pt(p['P'])
            if gap: d.line(P + [P[0]], fill=0, width=int(round(gap * s.r.uniform(.3, 1.5) * s.Z)))
            d.polygon(P, fill=i); ax.append((*p['a'], *p['b']))
        I = np.asarray(im).astype(int); A = np.array(ax, 'float32'); ax_, ay, bx, by = (A[:, j][I] for j in range(4)); L = (bx - ax_)**2 + (by - ay)**2 + 1e-3
        return Parts(I, ((s.x - ax_) * (bx - ax_) + (s.y - ay) * (by - ay)) / L, ((s.x - ax_) * (by - ay) - (s.y - ay) * (bx - ax_)) / L)

    def ribbon(s, *items, gap=2., wobble=1., size=26):
        """曲がった帯（魚の胴と尾・リボン・細長い葉）。items=(中心線の点, 各点の全幅)。u は曲線に沿って0→1、v は端で±1"""
        im, d = s._canvas('I'); cs = []
        for i, (P, w) in enumerate(items, 1):
            C = smooth(P, 16); w = np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, 16 * (len(w) - 1) + 1), smooth(np.stack([w, w], 1), 16)[:, 0]); t = np.gradient(C, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-6
            N = np.stack([-t[:, 1], t[:, 0]], 1); h = np.maximum(w, .2)[:, None] / 2; O = np.concatenate([C + N * h, (C - N * h)[::-1]]); cs.append((C, N, h[:, 0]))
            if gap: d.line(s._pt(np.concatenate([O, O[:1]])), fill=0, width=int(round(gap * s.Z)))
            d.polygon(s._pt(O), fill=i)
        I = np.asarray(im).astype(int)
        if wobble: dy, dx = s.noise(size) * wobble * s.Z, s.noise(size) * wobble * s.Z; yy, xx = np.mgrid[0:s.h, 0:s.w]; I = I[np.clip(np.rint(yy + dy), 0, s.h - 1).astype(int), np.clip(np.rint(xx + dx), 0, s.w - 1).astype(int)]
        u, v = np.zeros((s.h, s.w), 'float32'), np.zeros((s.h, s.w), 'float32')
        for i, (C, N, h) in enumerate(cs, 1):
            q = np.nonzero(I == i)
            if len(q[0]): X = np.stack([s.x[q], s.y[q]], 1); _, k = cKDTree(C).query(X); u[q] = k / (len(C) - 1); v[q] = np.clip(((X - C[k]) * N[k]).sum(1) / np.maximum(h[k], .5), -1, 1)
        return Parts(I, u, v)

    def shift(s, m, dx, dy):
        """形をずらす（落ち影用）。はみ出した分は消える"""
        return _shift(np.asarray(m, 'float32'), (dy * s.Z, dx * s.Z), order=1, cval=0) > .5

    def cast(s, m, dx=.7, flat=.25):
        """机や地面に落ちる影（物1つずつ）。輪郭を底から横へ倒した形で、物に近いほど濃い（1→.55）。物の内側は除く。
        dx: 影の伸び（正で右。光の反対側へ） flat: 影の奥行き（小さいほど低い目線）"""
        m = np.asarray(m.mask if isinstance(m, Parts) else m, bool); ys = np.nonzero(m.any(1))[0]
        if not len(ys): return m.astype('float32')
        H = max(1, ys[-1] - ys[0]); b = ys[-1] - .07 * H; Y, X = np.mgrid[0:s.h, 0:s.w].astype('float32'); h = np.where(Y > b, (Y - b) * -.5, (b - Y) / flat)
        q = map_coordinates(m.astype('float32'), [b - h, X - dx * h - .05 * H], order=1, cval=0) > .5
        return (q & ~m & (h > -.045 * H)) * (1 - .45 * np.clip(h / H, 0, 1)).astype('float32')

    def close(s, m, size=3):
        """部品の隙間を埋めた全体の形。部品の下を lift するときに使う"""
        return edt(edt(~np.asarray(m, bool)) <= size * s.Z) > size * s.Z

    def under(s, f, w=8):
        """前の部品が、すぐ後ろの部品に落とす影（0〜1）。重なった花びら・葉・羽の境目を見せるときに、濃さへ掛ける"""
        d = sum((maximum_filter(f.ids, max(3, int(w * k * s.Z) | 1)) > f.ids).astype('float32') for k in (.7, 1.3, 2.)) / 3
        return s.blur(d, w * .2) * f.mask * ramp(.45, .8, s.blur(f.mask, 2.5))          # 細い先端には影を置かない

    def contour(s, m):
        """形の縁からの距離（論理px）をなめらかにしたもの。形に沿う筋・彫り跡・木目の座標に使う"""
        d = edt(np.asarray(m.mask if isinstance(m, Parts) else m) > .5); return gaussian_filter(d, max(1., d.max() * .10)).astype('float32') / s.Z

    def trace(s, m, keep=.8, piece=(60, 240), off=2.6, over=.12):
        """形の輪郭を、手で引いた線の列にする（鉛筆の下描き・描き起こしの輪郭・筆の線に）。数画に分かれ、所々とぎれ、少しずれて行き過ぎる。
        keep: 線を引く割合  piece: 一画の長さの範囲  off: 形からのずれ  over: 行き過ぎる割合。Parts は部品ごとに引く"""
        I = m.ids if isinstance(m, Parts) else label(np.asarray(m) > .5)[0]; r = np.random.default_rng([s._seed, 12, s._calls]); s._calls += 1; out = []; k = max(1, int(round(s.Z)))
        for i, b in enumerate(find_objects(I), 1):
            if b is None: continue
            q = gaussian_filter(np.pad(I[b][::k, ::k] == i, 4).astype('float32'), .8) > .5; J, n = label(q)
            if not n: continue
            C = _boundary(J == np.bincount(J.ravel())[1:].argmax() + 1)
            if len(C) < 12: continue
            C = (C - 4.5) * k / s.Z + (b[1].start / s.Z, b[0].start / s.Z); C = np.stack([gaussian_filter(C[:, j], 1.6 / k * s.Z, mode='wrap') for j in (0, 1)], 1); l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.concatenate([C, C[:1]]), axis=0).T))]); T = l[-1]; C = np.concatenate([C, C[:1]]); a = r.uniform(0, T); end = a + T
            while a < end:
                L = min(r.uniform(*piece), T * .9)
                if r.random() < keep:
                    t = np.linspace(a - L * over * r.random(), a + L * (1 + over * r.random()), max(4, int(L / 5))) % T; n_ = len(t); d = r.normal(0, off, 2)[None] + np.cumsum(r.normal(0, off * .12, (n_, 2)), 0)
                    out.append(np.stack([np.interp(t, l, C[:, 0]), np.interp(t, l, C[:, 1])], 1) + d)
                a += L
        return out

    def fade(s, m, where, size=16):
        """縁を部分的に消す。where が 1 の所は溶け、0 の所はくっきり残る（硬い縁・柔らかい縁・消える縁を1つの形の中で混ぜる）"""
        m = np.asarray(m, 'float32'); w = np.clip(np.asarray(where, 'float32'), 0, 1); return m * (1 - w) + np.minimum(1, s.blur(m, size) * ramp(0, .35, s.blur(m, size * .5))) * w

    def branch(s, limbs, knot=.12, rough=.05, wobble=1.5):
        """枝・幹。limbs=[(点の列, 根元の太さ, 先の太さ),…]。戻り値: 形, 影の側(0=光 1=影)"""
        im, d = s._canvas(); su = Image.new('F', (s.w, s.h), 0); ds = ImageDraw.Draw(su)
        for P, w0, w1 in limbs:
            C = smooth(P, 14); n = len(C); l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))]); T = l / l[-1]; w = w0 * (1 - T)**.85 + w1 * T**.6
            for _ in range(max(2, int(l[-1] / 95))): w *= 1 + knot * s.r.uniform(.4, 1.6) * np.exp(-((T - s.r.uniform(0, 1)) * l[-1] / (w0 * .55 + 4))**2)
            t = np.gradient(C, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-6; N = np.stack([-t[:, 1], t[:, 0]], 1); j = lambda: (w * (1 + rough * 1.6 * gaussian_filter(s.r.normal(0, 1, n), 1.1)) / 2)[:, None]
            d.polygon(s._pt(np.concatenate([C + N * j(), (C - N * j())[::-1]])), fill=255); N = np.where((N[:, :1] * .5 + N[:, 1:]) > 0, N, -N)
            for k in range(n - 1):
                for e in np.linspace(-.5, .5, 11): ds.line(s._pt([C[k] + N[k] * w[k] * e, C[k + 1] + N[k + 1] * w[k + 1] * e]), fill=float(e + .5), width=max(1, int(w[k] * s.Z / 8) + 1))
        m = s.wobble(np.asarray(im) > 127, wobble, 18); return m, np.asarray(su) * m

    def form(s, m, light=(-.5, -.7, .6), depth=1.):
        """輪郭だけから丸みの陰を作る。0=明るい 1=暗い。Parts を渡すと部品ごとに丸くする"""
        I = m.ids if isinstance(m, Parts) else label(np.asarray(m) > .5)[0]; o = np.zeros((s.h, s.w), 'float32'); L = np.array(light, float); L /= np.linalg.norm(L)
        for i, b in enumerate(find_objects(I), 1):
            if b is None: continue
            q = np.pad(I[b] == i, 1); t = edt(q); R = t.max(); z = gaussian_filter(np.sqrt(np.clip(1 - (1 - t / R)**2, 0, 1)) * R * depth, max(1., R * .06)); gy, gx = np.gradient(z)
            c = np.clip(.92 - (-gx * L[0] - gy * L[1] + L[2]) / np.sqrt(1 + gx * gx + gy * gy), 0, 1) * q; g = max(1., R * .10)
            o[b] += (gaussian_filter(c, g) / np.maximum(gaussian_filter(q.astype('float32'), g), .05) * q)[1:-1, 1:-1]                    # 細長い形の中心に折れ目を出さない
        return np.clip(o, 0, 1)

    def lumps(s, balls, rough=.30, size=11, light=(-.55, -.65, .5)):
        """もこもこした塊（木の葉・茂み・雲・花の群れ・岩）を、球の集まりとして光を当てる。balls=(x, y, 横半径, 縦半径, 手前へ出る量) の列。
        戻り値 (形, 陰0明〜1暗)。1つずつの球が光の側と影の側を持ち、下の球ほど暗い。rough: 縁の崩れ size: 葉の大きさ"""
        zb = np.full((s.h, s.w), -1e9, 'float32'); sh = np.zeros((s.h, s.w), 'float32'); L = np.array(light, float); L /= np.linalg.norm(L); n = s.noise(size, 3, .7) * rough + s.noise(size * 3.4, 2) * rough * .7; Y = [b[1] for b in balls]; top, bot = min(Y), max(Y) + 1e-3
        for x, y, a, b, z in balls:
            B = (slice(max(0, int((y - b * 1.7) * s.Z)), max(0, int((y + b * 1.7) * s.Z))), slice(max(0, int((x - a * 1.7) * s.Z)), max(0, int((x + a * 1.7) * s.Z)))); u, v = (s.x[B] - x) / a, (s.y[B] - y) / b
            if not u.size: continue
            q = 1 - u * u - v * v + n[B]; w = np.sqrt(np.clip(q, 0, 1.4)); d = z + w * min(a, b); k = (q > 0) & (d > zb[B]); l = np.sqrt(u * u + v * v + w * w) + 1e-3
            t = np.clip(.62 - .60 * (u * L[0] + v * L[1] + w * L[2]) / l + .20 * (y - top) / (bot - top) + .16 * n[B], 0, 1); zb[B] = np.where(k, d, zb[B]); sh[B] = np.where(k, t, sh[B])
        return zb > -1e8, sh

    def values(s, tone, cuts=(.42, .68), size=5, area=60, of=None):
        """明暗の画像を、画家が目を細めて見るように、少ない段の大きな形へまとめる。戻り値は cuts ごとの形（濃い所ほど内側）。
        size: まとめる細かさ（大きいほど単純） area: これより小さい切れ端は捨てる of: この形の中だけ"""
        t = s.blur(tone, size) if of is None else s.blur(tone * of, size) / np.maximum(s.blur(of, size), .05); t = t + .05 * s.noise(size * 2.2, 2); o = []
        for c in cuts: m = (t > c) if of is None else (t > c) & np.asarray(of, bool); m = s.tidy(m, area); m = ~s.tidy(~m, area); o.append(m)
        return o

    def tidy(s, m, area=120, inside=None):
        """小さな切れ端を消す。inside を渡すと、その中に浮かぶ断片だけ残す"""
        I, n = label(m); z = np.bincount(I.ravel()); z[0] = 0
        if not n: return m
        keep = z > area * s.Z**2
        if inside is not None: keep &= np.array([i == z.argmax() or inside[I == i].mean() > .9 if keep[i] else False for i in range(n + 1)])
        return keep[I]

    def save(s, path, width=None, quality=82, **kw):
        """WebP / PNG へ。透過は乗算済みで縮小して縁の色くずれを防ぐ"""
        im = s.image(**kw); width = width or s.lw; size = (int(width), round(width * s.lh / s.lw))
        if im.size != size: im = im.convert('RGBa').resize(size, Image.LANCZOS).convert('RGBA') if im.mode == 'RGBA' else im.resize(size, Image.LANCZOS)
        im.save(path, **(dict(quality=quality, alpha_quality=60, method=6) if str(path).endswith('.webp') else dict(optimize=True))); print(path, *im.size, os.path.getsize(path) // 1024, 'KB'); return s


def _boundary(q):
    """形の外側の輪郭を一周する点の列（画素の境目の辺をつなぐ）"""
    nx = {}
    for (dy, dx), (a, b), (c, d) in (((-1, 0), (0, 0), (1, 0)), ((0, 1), (1, 0), (1, 1)), ((1, 0), (1, 1), (0, 1)), ((0, -1), (0, 1), (0, 0))):
        ys, xs = np.nonzero(q & ~np.roll(q, (-dy, -dx), (0, 1)))
        for y, x in zip(ys.tolist(), xs.tolist()): nx.setdefault((x + a, y + b), []).append((x + c, y + d))
    st = p = min(nx, key=lambda t: (t[1], t[0])); o = []
    while nx.get(p):
        o.append(p); p = nx[p].pop()
        if p == st: break
    return np.array(o, float)


def smooth(P, k=6, closed=False):
    """点の列をなめらかな曲線へ（Catmull-Rom）"""
    P = np.asarray(P, float); n = len(P); o = []; t = (np.arange(k) / k)[:, None]
    for i in range(n if closed else n - 1):
        a, b, c, d = (P[(i + j) % n] if closed else P[min(max(i + j, 0), n - 1)] for j in (-1, 0, 1, 2))
        o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return np.concatenate(o + ([] if closed else [P[-1:]]))
