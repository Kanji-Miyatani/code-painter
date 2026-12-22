"""よく使う形。どれも論理座標の点の列、または parts() にそのまま渡せる部品の列を返す"""
import math

import numpy as np
from scipy.ndimage import gaussian_filter

from sheet import smooth


def blob(r, x, y, R, n=10, rough=.12, flat=1.):
    """いびつな丸（果実・石・雲・葉のかたまり）"""
    q = np.linspace(0, 2 * np.pi, n, endpoint=False) + r.uniform(0, 1); k = R * (1 + r.normal(0, rough, n)); return smooth(np.stack([x + np.cos(q) * k, y + np.sin(q) * k * flat], 1), 6, True)


PROFILES = dict(  # 上から下への半幅（高さを1として）
    pear=(.02, .13, .17, .19, .25, .34, .39, .37, .25, .04), apple=(.10, .34, .50, .56, .56, .52, .43, .28, .10), lemon=(.03, .12, .29, .37, .38, .35, .25, .10, .03), egg=(.02, .20, .30, .36, .39, .39, .34, .22, .02),
    vase=(.17, .13, .12, .18, .28, .34, .34, .29, .22, .18), jar=(.20, .19, .30, .40, .43, .42, .38, .31, .24), bottle=(.055, .05, .05, .055, .13, .16, .16, .16, .16, .15), bowl=(.95, .93, .88, .78, .62, .42, .40), cup=(.40, .39, .38, .37, .35, .32, .24))


def turned(x, bottom, H, profile, lean=0., wide=1.):
    """左右対称の物（果物・壺・瓶・器）の輪郭。bottom は底の y、H は高さ。profile は PROFILES の名前か、上から下への半幅の列（高さに対する割合）。lean で傾ける(ラジアン)"""
    p = np.asarray(PROFILES[profile] if isinstance(profile, str) else profile, float); n = len(p); C = smooth(np.stack([np.linspace(0, 1, n), p], 1), 8); h, w = C[:, 0], np.maximum(C[:, 1], 0) * wide
    X, Y = np.concatenate([w, -w[::-1]]) * H, (np.concatenate([h, h[::-1]]) - 1) * H; return np.stack([x + X * math.cos(lean) - Y * math.sin(lean), bottom + X * math.sin(lean) + Y * math.cos(lean)], 1)


def ridge(r, w, y, height, size, base):
    """山の稜線から base までの多角形"""
    x = np.linspace(-20, w + 20, 240); n = sum(a * np.interp(x, np.linspace(-20, w + 20, max(4, int(w / z) + 2)), r.normal(0, 1, max(4, int(w / z) + 2))) for a, z in ((1, size), (.32, size * .36), (.12, size * .12)))
    Y = y - height * (n - n.min()) / (np.ptp(n) + 1e-6); return np.concatenate([np.stack([x, Y], 1), [(w + 20, base), (-20, base)]])


def leaf(r, x, y, L, a, width=.36, bend=.16, heart=False):
    """葉の部品。a は先端の向き(ラジアン、上は -π/2)。heart=True でハート形（朝顔・すみれ・つた。width は .9 前後）"""
    if heart:
        t = np.linspace(0, 2 * np.pi, 40, endpoint=False); h = 13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t); U = (5 - h) / 22 * L; V = np.sin(t)**3 * L * width / 2 * r.uniform(.92, 1.08) + r.normal(0, bend * .4) * U * np.clip(U / L, 0, 1)
        ca, sa = math.cos(a), math.sin(a); return dict(P=np.stack([x + U * ca - V * sa, y + U * sa + V * ca], 1), a=(x, y), b=(x + ca * L, y + sa * L))
    t = np.linspace(0, 1, 14); w = L * width / 2 * np.sin(np.pi * t**.85)**1.1; c = r.normal(0, bend) * L * np.sin(np.pi * t); ca, sa = math.cos(a), math.sin(a); U = np.concatenate([t, t[::-1]]) * L
    V = np.concatenate([c - w, (c + w * r.uniform(.55, 1.))[::-1]]); return dict(P=np.stack([x + U * ca - V * sa, y + U * sa + V * ca], 1), a=(x, y), b=(x + ca * L, y + sa * L))


def _facing(d):
    z = np.asarray(d, float); z = z / np.linalg.norm(z); t = np.array([0, 1., 0]) if abs(z[1]) < .9 else np.array([1., 0, 0]); x = np.cross(t, z); x /= np.linalg.norm(x); return np.stack([x, np.cross(z, x), z], 1)


def petal(r, turn, L, W, rise0, rise1, cup=.2, tip='notch'):
    """花びら1枚の立体の輪郭と中心線。rise は付け根と先の反り上がり(ラジアン)"""
    u = np.linspace(0, 1, 13); ph = rise0 + (rise1 - rise0) * u**.8; rr = L * .07 + np.concatenate([[0], np.cumsum(np.cos(ph[1:]))]) * L / 12; z = np.concatenate([[0], np.cumsum(np.sin(ph[1:]))]) * L / 12
    w = W * (.13 + .87 * np.sin(np.pi * u**1.15 * .86)**1.15) * .5
    if tip == 'notch': w[-1], w[-2] = W * r.uniform(.17, .26), W * r.uniform(.33, .40)
    if tip == 'point': w = W * .5 * (.12 + .88 * np.sin(np.pi * u**.9)**.9) * (1 - u**6)
    side = lambda sg: (lambda q: np.stack([rr, sg * q, z + cup * q**2 / W], 1))(w * (1 + r.normal(0, .09)) * (1 + gaussian_filter(r.normal(0, .10, 13), 1.2)))
    A, B = side(1), side(-1); cut = r.choice([.07, .10, .14]) if tip == 'notch' else -.02; mid = [[rr[-1] - cut * L if cut > 0 else rr[-1] + .02 * L, 0, np.interp(1 - max(cut, 0), u, z)]]
    ca, sa = math.cos(turn), math.sin(turn); Q = np.array([[ca, -sa, 0], [sa, ca, 0], [0, 0, 1]]).T; return np.concatenate([A, mid, B[::-1]]) @ Q, np.stack([rr, 0 * rr, z], 1) @ Q


def flower(r, x, y, R, face=(0, 0, 1), n=5, width=.9, opening=None, tip='notch', layers=1):
    """花を立体で組み、face の向き（zが手前）から見た花びらの部品を奥から順に返す。戻り値: 部品の列, 芯の情報"""
    Q = _facing(face); op = r.uniform(.05, .42) if opening is None else opening; o = []; t0 = r.uniform(0, 6.283)
    for l in range(layers):
        for i in range(n):
            O, M = petal(r, t0 + (i + l * .5) * 2 * math.pi / n + r.normal(0, .08), R * r.uniform(.92, 1.06) * (1 - .16 * l), R * width * r.uniform(.92, 1.08), op + .5 + .35 * l, op - r.uniform(0, .35) + .3 * l, r.uniform(-.1, .5), tip)
            O, M = O @ Q.T, M @ Q.T; o.append(dict(P=smooth(O[:, :2], 3, True) + (x, y), a=tuple(M[0, :2] + (x, y)), b=tuple(M[-1, :2] + (x, y)), z=l * R + (M[:, 2].mean() if Q[2, 2] < .75 else r.normal(0, .1) * R)))
    return sorted(o, key=lambda p: p['z']), dict(x=x, y=y, R=R, Q=Q, open=op, front=Q[2, 2], base=(x - .2 * R * Q[0, 2], y - .2 * R * Q[1, 2]))


def trumpet(r, x, y, R, face=(0, 0, 1), n=5, depth=1.3, frill=.05):
    """花びらがつながったラッパ形の花（朝顔・ペチュニア・桔梗・百合の筒）。戻り値は flower と同じ（部品の列, 芯の情報）。
    部品は筒1つと、喉から縁へ広がる n 枚。parts の隙間が、そのまま喉から伸びる白い筋になる"""
    Q = _facing(face); t0 = r.uniform(0, 6.283); o = []; T = lambda a, q, z: np.stack([np.cos(a) * q, np.sin(a) * q, z + 0 * a], 1) * R @ Q.T; w = math.pi / n
    f = r.normal(0, frill * .5, n)
    for i in range(n):
        c = t0 + 2 * w * i; a = np.linspace(c - w, c + w, 15); g = (a - c) / w; e = 1 + f[i] * (1 - np.abs(g)) + frill * np.cos(g * math.pi) + gaussian_filter(r.normal(0, .02, 15), 1) * (1 - g**4)
        s = np.linspace(0, 1, 8)[:-1]; z = lambda q: -.42 * (1 - q)**1.6; A = np.concatenate([T(c - w + 0 * s, s, z(s)), T(a, e, 0.), T(c + w + 0 * s, s, z(s))[::-1]])
        o.append(dict(P=A[:, :2] + (x, y), a=tuple(T(np.array([c]), 0., z(0.))[0, :2] + (x, y)), b=tuple(T(np.array([c]), 1., 0.)[0, :2] + (x, y)), z=A[:, 2].mean()))
    B = T(np.zeros(1), 0., -depth)[0]; U = Q[:2, 2]; m = np.hypot(*U) + 1e-6; N = np.array([-U[1], U[0]]) / m; I = T(np.zeros(1), 0., -.30)[0]
    if m > .2: o.append(dict(P=np.stack([I[:2] + N * .24 * R, I[:2] * .5 + B[:2] * .5 + N * .13 * R, B[:2] + N * .07 * R, B[:2] - N * .07 * R, I[:2] * .5 + B[:2] * .5 - N * .13 * R, I[:2] - N * .24 * R]) + (x, y), a=tuple(B[:2] + (x, y)), b=tuple(I[:2] + (x, y)), z=-9 * R if Q[2, 2] > 0 else 9 * R))     # 正面から見れば筒は花の裏
    return sorted(o, key=lambda p: p['z']), dict(x=x + I[0], y=y + I[1], R=R, Q=Q, open=.9, front=Q[2, 2], base=(x + B[0], y + B[1]))


def disc(core, size=.35, rise=.1, n=40):
    """花の向きに合わせた、中心の円盤の輪郭（ひまわり・菊・コスモスの芯）。size は花の半径に対する割合"""
    t = np.linspace(0, 6.283, n, endpoint=False); P = np.stack([np.cos(t) * size, np.sin(t) * size, rise + 0 * t], 1) * core['R'] @ core['Q'].T; return P[:, :2] + (core['x'], core['y'])


def stamens(r, core, n=14, length=.45):
    """おしべの線と先端。戻り値: 線の列, 先端の点の列（横や裏を向いた花では空）"""
    lines, tips = [], []
    if core['front'] < .12: return lines, tips
    for _ in range(n):
        a = r.uniform(0, 6.283); e = core['open'] + r.uniform(.45, 1.1); T = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]) * core['R'] * length * r.uniform(.65, 1.25)
        o = np.array([core['x'], core['y']]); tip = (core['Q'] @ T)[:2] + o; lines.append([o, (core['Q'] @ (T * .55))[:2] + o, tip]); tips.append(tip)
    return lines, tips


def bud(r, x, y, R, a):
    """つぼみの部品。a は先端の向き"""
    o = []; ca, sa = math.cos(a), math.sin(a); t = np.linspace(0, 2 * np.pi, 18, endpoint=False)
    for sh, wd, ln in ((0, .62, 1.), (-.13, .42, .86), (.15, .36, .80))[:r.integers(2, 4)]:
        U = ln * R * (.5 - .5 * np.cos(t)); V = wd * R * .5 * np.sin(t) * (1 - .28 * np.cos(t)) + sh * R; o.append(dict(P=np.stack([x + U * ca - V * sa, y + U * sa + V * ca], 1), a=(x, y), b=(x + ca * R * ln, y + sa * R * ln)))
    return o


def grow(r, x, y, angle, length, width, depth=2, spread=(.4, .85), up=True):
    """枝分かれを伸ばす。branch() に渡せる枝の列と、枝先の点を返す"""
    limbs, tips = [], []

    def go(x, y, a, l, w, k):
        P = [(x, y)]
        for _ in range(4):
            a += r.normal(0, .15); a = min(max(a, -2.8), -.34) if up else a; x += math.cos(a) * l / 4; y += math.sin(a) * l / 4; P.append((x, y))
        limbs.append((P, w, max(1.4, w * .32))); tips.extend(P[2:] if k == 0 else P[3:])
        for i in range(1, 4):
            if k and r.random() < .85: go(*P[i], a + r.choice([-1, 1]) * r.uniform(*spread), l * r.uniform(.42, .64), w * (1 - .55 * i / 4) * r.uniform(.5, .68), k - 1)
    go(x, y, angle, length, width, depth); return limbs, np.array(tips)


def crown(r, x, y, w, h, n=26, size=.20, lean=0.):
    """木の茂みの球の並び（s.lumps に渡す）。(x, y):茂みの中心 w, h:全体の幅と高さ。左右で量が違い、輪郭に大小の出入りがある"""
    o = []; k = r.uniform(.8, 1.2, 5); ph = r.uniform(0, 6.28, 5)
    for i in range(n):
        a = i * 2.39996 + r.normal(0, .3); q = math.sqrt((i + .5) / n); e = 1 + .16 * sum(k[j] * math.sin((j + 2) * a + ph[j]) / (j + 1.5) for j in range(5)); u, v = q * math.cos(a) * e, q * math.sin(a) * e
        R = size * r.uniform(.65, 1.35) * (1.15 - .45 * q); o.append((x + u * w * .42 + lean * v * h * .3, y + v * h * .40, R * w * r.uniform(.95, 1.35), R * w * r.uniform(.70, .95), (1 - q) * w * .22 + v * w * .10))
    return o


def limbs(r, x, base, balls, w, fork=.45, sway=.06):
    """幹と、茂みの球へ伸びる枝（s.branch に渡す）。(x, base):根元 w:根元の太さ fork:枝分かれが始まる高さ（茂みの下端までの割合）"""
    B = np.array([b[:2] for b in balls], float); cx, cy = B.mean(0); low = B[:, 1].max(); y0 = base - (base - low) * fork - (low - cy) * .2; k = r.normal(0, sway, 3) * (base - cy); T = smooth([(x, base), (x + k[0] * .5, (base * 2 + y0) / 3), (x + k[1], y0), ((x + 2 * cx) / 3 + k[2], (y0 + cy) / 2), (cx, cy - (low - cy) * .5)], 8); o = [(T, w, w * .16)]
    for b in B[np.argsort(-B[:, 1])][::2]:
        j = int(np.clip(len(T) * (.42 + .5 * (low - b[1]) / max(low - B[:, 1].min(), 1)), 6, len(T) - 3)); p = T[j]; m = (p + b) / 2 + (r.normal(0, 8), abs(b[0] - p[0]) * .16); o.append(([tuple(p), tuple(m), tuple(b)], w * (.42 - .26 * j / len(T)), w * .06))
    return o
