"""立体の下描き。カメラと太陽を1つ置き、家・道・影・地形を正しい遠近と光で画面へ写す。

単位はメートル。X:右  Y:奥行き  Z:高さ（地面が0）。太陽の向き sun は「光の来る方向」。
"""
from sheet import *
from shapes import PROFILES


class View:
    """s:画面  horizon:地平線のy  eye:目の高さ  f:画角（大きいほど望遠）  cx:正面のx"""

    def __init__(v, s, horizon, eye=1.6, f=1.1, cx=None, sun=(-.7, -.35, .62)):
        v.s, v.h, v.eye, v.k, v.cx = s, horizon, eye, f * s.lw, s.lw / 2 if cx is None else cx; v.sun = np.array(sun, float) / np.linalg.norm(sun); v.light = (v.sun[0], -v.sun[2], -v.sun[1])      # light: 同じ太陽を、form・lumps・Lathe の (左右, 上下, 手前) で
        with np.errstate(divide='ignore'): v.Y = np.where(s.y > horizon + .5, v.k * eye / np.maximum(s.y - horizon, .5), 1e4).astype('float32')     # 画素ごとの、地面の奥行きと左右の位置
        v.X = (s.x - v.cx) * v.Y / v.k; v.ground = s.y > horizon

    def __call__(v, X, Y, Z=0.):
        """立体の点 → 画面の点"""
        Y = np.maximum(np.asarray(Y, float), .15); return np.stack(np.broadcast_arrays(v.cx + v.k * np.asarray(X, float) / Y, v.h - v.k * (np.asarray(Z, float) - v.eye) / Y), -1)

    def px(v, Y, size): return v.k * size / Y                       # 奥行き Y にある物の、画面での大きさ

    def stand(v, x, y):
        """画面の点 (x, y) を足元とする、地面の (X, Y)"""
        Y = v.k * v.eye / max(y - v.h, .5); return (x - v.cx) * Y / v.k, Y

    def tilt(v, Y, z0=0., z1=0.):
        """奥行き Y にある筒の、底(高さ z0)と上端(高さ z1)の楕円のつぶれ具合。Lathe の tilt に渡す"""
        return (v.eye - z0) / Y, (v.eye - z1) / Y

    def lay(v, pts): return [tuple(v(*p)) for p in pts]             # 3次元の点の列 → 多角形

    def road(v, line, width):
        """地面の帯（道・川）。line:(X,Y) の列、width:メートル。戻り値は多角形"""
        C = smooth(line, 12); t = np.gradient(C, axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; N = np.stack([-t[:, 1], t[:, 0]], 1) * np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, np.size(width)) if np.size(width) > 1 else [0, 1], np.ravel(width) if np.size(width) > 1 else [width, width])[:, None] / 2
        return np.concatenate([v(*(C + N).T), v(*(C - N).T)[::-1]])

    def shadow(v, pts, z=0.):
        """立体の点が、太陽の反対側の地面（高さ z）に落とす影（凸な多角形）"""
        P = np.array([p if len(p) == 3 else (*p, 0) for p in pts], float); k = np.maximum(P[:, 2] - z, 0) / v.sun[2]; Q = v(P[:, 0] - v.sun[0] * k, np.maximum(P[:, 1] - v.sun[1] * k, .3), z); return _hull(Q)

    def shade(v, x, y, w, h, rough=.35):
        """(x, y) に立つ木が地面に落とす影（木漏れ日の穴つき）。w:茂みの幅 h:木の高さ（メートル）"""
        s = v.s; q = v.sun[:2] / v.sun[2]; L = np.hypot(*q); a = v.X - x + q[0] * h * .62; b = v.Y - y + q[1] * h * .62; e = q / (L + 1e-9); p = a * e[0] + b * e[1]; t = a * e[1] - b * e[0]; n = s.noise((46, 9), 4, .65)
        crown = (p / (w * .5 * max(L, .7)))**2 + (t / (w * .5))**2 + rough * n < 1; p0 = (v.X - x) * -e[0] + (v.Y - y) * -e[1]; stem = (np.abs((v.X - x) * e[1] - (v.Y - y) * e[0]) < w * .035) & (p0 > 0) & (p0 < h * .5 * L); return (crown & (n > -1.35) | stem) & v.ground

    def house(v, x, y, w, d, h, rot=0., roof=.55, eave=.35, z=0.):
        """切妻の家。(x, y):手前の角ではなく床の中心  w:軒に沿った長さ  d:奥行き（妻側）  h:軒の高さ  roof:屋根の高さ（d に対する割合）  rot:回転  z:床の高さ（丘の上なら L['z'](x, y)）。
        戻り値 (面の列, 影の多角形)。面は奥から順の dict(name, P=多角形, shade=0明〜1暗, at)。name は wall / gable / roof。
        face['at'](u0, v0, u1, v1) は壁の中の四角（窓・戸口。0〜1、v は下から上）"""
        c, q = math.cos(rot), math.sin(rot); T = lambda a, b, t: (x + a * c - b * q, y + a * q + b * c, z + t); a, b, H, o = w / 2, d / 2, h + d * roof, eave; F = []
        for n, (n1, n2), pts, box in [('wall', (0, -1), [(-a, -b, 0), (a, -b, 0), (a, -b, h), (-a, -b, h)], None), ('wall', (0, 1), [(a, b, 0), (-a, b, 0), (-a, b, h), (a, b, h)], None),
                                      ('gable', (1, 0), [(a, -b, 0), (a, b, 0), (a, b, h), (a, 0, H), (a, -b, h)], 1), ('gable', (-1, 0), [(-a, b, 0), (-a, -b, 0), (-a, -b, h), (-a, 0, H), (-a, b, h)], 1)]:
            N = np.array([n1 * c - n2 * q, n1 * q + n2 * c, 0]); m = np.mean([T(*p) for p in pts], 0)
            if N @ (m - np.array([0, 0, v.eye])) >= 0: continue
            p0, p1 = np.array(T(*pts[0])), np.array(T(*pts[1])); at = lambda u0, v0, u1, v1, p0=p0, p1=p1: v.lay([(*(p0 + (p1 - p0) * u)[:2], z + t * h) for u, t in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
            F.append(dict(name=n, P=v.lay([T(*p) for p in pts]), shade=float(np.clip(.9 - .95 * max(0, N @ v.sun), 0, 1)), at=at, far=m[1]))
        F.sort(key=lambda t: -t['far'])
        for sg in (1, -1):
            pts = [(-a - o, sg * (b + eave), h - eave * roof * 2), (a + o, sg * (b + eave), h - eave * roof * 2), (a + o, 0, H + .04), (-a - o, 0, H + .04)]; n = np.array([0, sg * roof * 2, 1.]) / math.hypot(1, roof * 2); N = np.array([-n[1] * q, n[1] * c, n[2]]); m = np.mean([T(*p) for p in pts], 0)
            if N @ (m - np.array([0, 0, v.eye])) < 0: F.append(dict(name='roof', P=v.lay([T(*p) for p in pts]), shade=float(np.clip(.9 - .95 * max(0, N @ v.sun), 0, 1)), at=None, far=m[1]))
        return F, v.shadow([T(i * a, j * b, t) for i in (-1, 1) for j, t in ((-1, 0), (1, 0), (-1, h), (1, h), (0, H))], z)

    def land(v, Z, x=(-60, 60), y=(5, 200), base=None):
        """地形。Z:高さの格子（行=奥行き、手前から）。戻り値 dict(mask, shade 0明〜1暗, far 0手前〜1奥, dist, z(X, Y)=その場所の高さ, at(X, Y, h)=その上 h メートルの画面の点)。山・丘・砂丘に"""
        s = v.s; n, m = Z.shape; ys = np.geomspace(*y, n); xs = np.linspace(*x, m); gx = np.gradient(Z, xs, axis=1); gy = np.gradient(Z, ys, axis=0); L = np.sqrt(1 + gx**2 + gy**2); lam = (-gx * v.sun[0] - gy * v.sun[1] + v.sun[2]) / L
        cx = (np.arange(s.w) / s.Z - v.cx) / v.k; I = (cx[None] * ys[:, None] - xs[0]) / (xs[-1] - xs[0]) * (m - 1); J = np.repeat(np.arange(n)[:, None], s.w, 1); smp = lambda a: map_coordinates(a, [J, I], order=1, mode='nearest')
        S = (v.h - v.k * (smp(Z) - v.eye) / ys[:, None]) * s.Z; M = np.minimum.accumulate(S, 0); lit = smp(lam); K = np.empty((s.h, s.w), int); row = np.arange(s.h)
        for c in range(s.w): K[:, c] = np.searchsorted(-M[:, c], -row - .5)                                   # 手前から見て、その高さに最初に届く奥行き
        ok = (K < n) & (row[:, None] < (v.h + v.k * v.eye / ys[0]) * s.Z) & (smp(Z)[K.clip(0, n - 1), np.arange(s.w)[None]] > 1e-3 * Z.max()); K = K.clip(0, n - 1); sh = np.clip(.95 - 1.05 * lit[K, np.arange(s.w)[None]], 0, 1).astype('float32'); high = lambda X, Y: float(map_coordinates(Z, [[np.interp(Y, ys, np.arange(n))], [np.interp(X, xs, np.arange(m))]], order=1)[0]); return dict(z=high, at=lambda X, Y, h=0.: tuple(v(X, Y, high(X, Y) + h)), mask=ok, shade=sh * ok, far=(K / (n - 1)).astype('float32'), dist=ys[K].astype('float32'))

    def mound(v, x, y, R, h, rough=.12):
        """中心 (x, y)、半径 R、高さ h（メートル）のなだらかな丘・岬・砂丘。戻り値は land と同じ"""
        n, m = 160, 320; Y0, Y1 = max(3., y - 1.15 * R), y + 1.15 * R; a, b = np.meshgrid(np.linspace(-1.15, 1.15, m), (np.geomspace(Y0, Y1, n) - y) / R); w = v.s.noise((m * .22, n * .3), 3, .5, (n, m)); q = np.hypot(a, b) + rough * .6 * w
        return v.land((h * np.cos(np.pi / 2 * np.clip(q, 0, 1))**1.3 * (1 + rough * v.s.noise((m * .12, n * .16), 3, .5, (n, m)))).clip(0), (x - 1.15 * R, x + 1.15 * R), (Y0, Y1))

    def peaks(v, tops=((0, .5, 1.),), rough=.5, n=200, m=460):
        """山の高さの格子（0〜1）。tops:(左右 -1〜1, 奥行き 0〜1, 高さ) の列。尾根と谷が頂から放射状に流れ落ちる。高さ（メートル）を掛けて land に渡す"""
        a, b = np.meshgrid(np.linspace(-1, 1, m), np.linspace(0, 1, n)); r = v.s.r; N = lambda k: v.s.noise((m * k, n * k * 1.4), 4, .55, (n, m)); w, w2 = N(.10), N(.035); o = np.zeros((n, m))
        for x, y, h in tops:
            dx, dy = (a - x) / (.62 * h**.7), (b - y) / (.50 * h**.7); q = np.hypot(dx, dy) + .03 * w; t = np.arctan2(dy, dx); g = sum(c * np.abs(np.sin((k + .5 * r.integers(0, 3)) * t + r.uniform(0, 3.1) + .55 * w * (.4 + q))) for k, c in ((2, .5), (4, .32), (8, .18)))
            o = np.maximum(o, h * (np.clip(1 - q, 0, 1)**1.15 + rough * (.55 - g) * np.clip(q * 2.2, 0, 1) * np.clip(1.15 - q, 0, 1) + rough * .035 * w2 * (q < 1)))
        return np.maximum(0, o).astype('float32')


class Lathe(Parts):
    """回転体: 水差し・壺・瓶・コップ・椀・樽・塔・灯台・煙突。果物は turned の方がよい。口と底が正しい楕円になり、帯も窓も丸みに沿う。Parts としてそのまま塗れる。
    (x, base): 底の楕円の中心  h: 高さ  shape: PROFILES の名前か、上から下への半幅の列（高さに対する割合）
    tilt: 楕円のつぶれ具合（0で真横、.2〜.35で机の上の物）。(底, 上端) の組なら v.tilt(…) の戻り値
    .shade 陰0明〜1暗（影の側の縁に照り返しつき）  .mouth 口の中  .rim 口の縁  .u 底0→上端1  .v 左-1→右1"""

    def __init__(o, s, x, base, h, shape, tilt=.24, light=(-.6, -.5, .6), wobble=.8):
        p = np.asarray(PROFILES[shape] if isinstance(shape, str) else shape, float); C = smooth(np.stack([np.linspace(1, 0, len(p)), p], 1), 8)[::-1]; T, W = C[:, 0], np.maximum(C[:, 1], 1e-3) * h
        k = tilt if isinstance(tilt, (tuple, list)) else (tilt, tilt); o.s, o.x, o.base, o.h = s, x, base, h; o._R = lambda t: np.interp(t, T, W); o._k = lambda t: k[0] + (k[1] - k[0]) * np.clip(t, 0, 1); o._w = wobble; t = ((base - s.y) / h).clip(0, 1); X = s.x - x
        for _ in range(12): R = o._R(t); q = np.sqrt(np.clip(1 - (X / R)**2, 0, 1)); t = .4 * t + .6 * np.clip((base - s.y + o._k(t) * R * q) / h, 0, 1)
        g = np.linspace(0, 1, 80); side = np.concatenate([np.stack([x + o._R(g), base - h * g], 1), np.stack([x - o._R(g), base - h * g], 1)[::-1]]); top = o.ring(1); m = s.mask(side, o.ring(0), top, wobble=wobble)
        o.solid = True                                                      # 固い物: 最初に塗るとき、下の絵を自動で抜く
        super().__init__(m.astype(int), t.astype('float32') * m, np.clip(X / o._R(t), -1, 1).astype('float32') * m); up = -np.gradient(W, T * h + 1e-9 * np.arange(len(T)))[np.abs(T[:, None] - g).argmin(0)]; up = np.interp(t, g, up); n = 1 / np.sqrt(1 + up**2); L = np.array(light, float) / np.linalg.norm(light); v = np.clip(X / o._R(t), -1, 1)
        sh = .60 - .62 * n * (v * L[0] - up * L[1] + np.sqrt(1 - v * v) * L[2]); o.shade = (np.clip(sh - .16 * ramp(.72, 1, -v * np.sign(L[0] or -1)) * (sh > .5), 0, 1) * m).astype('float32'); open_ = k[1] > 0 and W[-1] > .02 * h
        o.flow = np.arctan(-o._k(t) * v / np.sqrt(np.maximum(1 - v * v, .04))).astype('float32') + .10 * s.noise(120)                    # 油絵の筆は、輪に沿って横へ回る
        o.mouth = s.mask(o.ring(1, .90), wobble=wobble * .5) if open_ else np.zeros_like(m); o.rim = s.mask(top, wobble=wobble * .5) & ~o.mouth if open_ else o.mouth

    def ring(o, u, k=1.):
        """高さ u の輪（多角形）。中身の水面などに。k で縮める"""
        a = np.linspace(0, 2 * np.pi, 60, endpoint=False); R = o._R(u) * k; return np.stack([o.x + R * np.cos(a), o.base - o.h * u + R * o._k(u) * np.sin(a)], 1)

    def band(o, u0, u1):
        """高さ u0〜u1 の帯。丸みに沿って曲がる（縞・たが・柄）"""
        return o.mask & (o.u >= u0) & (o.u < u1) & ~o.mouth & ~o.rim

    def patch(o, a0, u0, a1, u1):
        """側面の四角（窓・戸口・ラベル）。a は回り込み -1左端〜0正面〜1右端、u は高さ"""
        a = np.arcsin(o.v) * 2 / np.pi; return o.band(u0, u1) & (a >= a0) & (a < a1)

    def handle(o, u0=.30, u1=.85, out=.30, w=.075, side=1):
        """取っ手の形。側面の高さ u0 と u1 をつなぐ。out: 張り出し w: 太さ（高さに対する割合） side: 右1 / 左-1"""
        X = lambda u, e=0.: o.x + side * (o._R(u) + e * o.h); Y = lambda u: o.base - o.h * u; d = u1 - u0; return o.s.strokes([smooth([(X(u0) - side * w * o.h * .5, Y(u0)), (X(u0, out * .55), Y(u0 + .04 * d)), (X((u0 + u1) / 2, out), Y(u0 + .55 * d)), (X(u1, out * .85), Y(u1 - .02 * d)), (X(u1) - side * w * o.h * .5, Y(u1 - .06 * d))], 10)], w * o.h, w * o.h * .9) & ~o.mask


def _hull(Q):
    """点を囲む凸な多角形"""
    P = sorted(map(tuple, np.asarray(Q, float))); o = []
    for S in (P, P[::-1]):
        h = []
        for p in S:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        o += h[:-1]
    return np.array(o)
