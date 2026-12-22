"""エンジンの性質を確かめる: python -m pytest tests -q"""
import os
import sys

import numpy as np
from scipy.ndimage import gaussian_filter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from shapes import PROFILES, blob, crown, disc as disc_, flower, leaf, trumpet, turned  # noqa: E402
from oil import Canvas  # noqa: E402
from space import Lathe, View  # noqa: E402
from watercolor import PIGMENTS, Sheet, density, edt, ramp  # noqa: E402
from woodblock import WOOD, Block  # noqa: E402


def disc(s, x=100, y=100, R=60): return (s.x - x)**2 + (s.y - y)**2 < R * R


def test_same_seed_same_picture():
    a, b = (Sheet(200, 200, 3, 1).paint(np.ones((200, 200)), 'wash', bloom=2, cobalt=.3).D for _ in range(2)); assert np.allclose(a, b)


def test_composition_does_not_depend_on_scale():
    lo, hi = Sheet(300, 200, 5, .5), Sheet(300, 200, 5, 2); a, b = lo.noise(60), hi.noise(60)[2::4, 2::4]; assert np.corrcoef(a[:len(b), :b.shape[1]].ravel(), b[:len(a), :a.shape[1]].ravel())[0, 1] > .97
    assert np.allclose(lo.r.random(4), hi.r.random(4))


def test_pigment_is_conserved():
    s = Sheet(200, 200, 1, 1); m = disc(s); s.paint(m, gran=0, rose=.3); assert abs(s.D[..., 1].sum() / (m.sum() * .3 * density((236, 92, 138))[1]) - 1) < .02


def test_pigment_gathers_at_the_edge():
    s = Sheet(200, 200, 1, 1); m = disc(s); s.paint(m, gran=0, rose=.3); d = edt(m); mid = s.D[d > 25, 1].mean()
    assert s.D[m & (d <= 1), 1].mean() > 1.15 * mid and s.D[(d > 3) & (d <= 6), 1].mean() < .97 * mid                    # 縁の線は濃く、そのすぐ内側は薄くなる


def test_water_stays_inside():
    s = Sheet(200, 200, 1, 1); m = disc(s); s.paint(m, 'wet', inside=m, rose=.3); assert s.D[~m].max() == 0 and s.D[m].max() > 0


def test_soft_field_fades_without_a_cut():
    s = Sheet(200, 200, 1, 1); s.paint(ramp(20, 180, s.x), 'soft', gran=0, rose=.5); row = s.D[100, :, 1]; assert np.abs(np.diff(row)).max() < .012


def test_coarse_wash_keeps_a_smooth_outline():
    s = Sheet(200, 200, 1, 1); m = disc(s); s.paint(m, 'wash', gran=0, cobalt=.4); assert s.D[~m].max() == 0 and s.D[m & (edt(m) < 1.5), 1].min() > .4 * s.D[edt(m) > 25, 1].mean()


def test_ribbon_follows_the_curve():
    s = Sheet(200, 200, 1, 1); b = s.ribbon(([(20, 100), (100, 60), (180, 100)], [30, 30, 30]), wobble=0); assert b.u[100, 24] < .1 < .4 < b.u[62, 100] < .6 and np.sign(b.v[52, 100]) != np.sign(b.v[72, 100])


def test_parts_and_form():
    s = Sheet(200, 200, 2, 1); o, core = flower(s.r, 100, 100, 60); f = s.parts(o); assert f.n == 5 and 0 < f.pick([1, 2, 3, 4, 5]).max() <= 5
    sh = s.form(s.mask(blob(s.r, 100, 100, 60))); assert sh[70, 70] < sh[135, 135]


def test_alpha_roundtrip():
    s = Sheet(200, 200, 1, 1); m = disc(s); s.paint(m, hide=.9, gran=0, rose=.3); im = np.asarray(s.image(alpha=True), float); a = im[..., 3:] / 255; back = im[..., :3] * a + 255 * (1 - a); want = np.asarray(s.image(), float)
    assert im[5, 5, 3] == 0 and np.abs(back - want)[m].mean() < 6 and float(ramp(0, 1, .5)) == .5


# ---- 水彩: かすれと、乾く前に差す色 ----
def test_dry_brush_leaves_paper_white():
    s = Sheet(200, 200, 1, 1); s.paint(np.ones((200, 200)), 'dry', skip=.5, cobalt=.5); assert .25 < (s.D[..., 0] < .02).mean() < .75


def test_charged_colour_spreads_more_when_wetter():
    def reach(at): s = Sheet(200, 200, 1, 1); s.paint(disc(s, R=80), leaf=.2, gran=0, into=dict(m=disc(s, R=20), at=at, madder=.6)); return ((s.D[..., 1] > 1.4 * np.median(s.D[disc(s, R=70), 1])) & disc(s, R=70)).sum()
    assert reach(.05) > 1.15 * reach(.7)


# ---- 油絵 ----
def test_oil_reaches_the_mixed_colour():
    s = Canvas(200, 200, 1, 1); s.paint(np.ones((200, 200)), size=(40, 20), broken=0, cobalt=1, white=1); want = np.exp(-s.mix(cobalt=1, white=1)); got = np.exp(-s.C[30:170, 30:170]); assert np.abs(np.median(got, (0, 1)) - want).max() < .05 and s.A.mean() > .9


def test_oil_stays_inside_with_edge_zero_and_repeats():
    a, b = (Canvas(200, 200, 2, 1) for _ in range(2))
    for s in (a, b): s.paint(disc(s), size=(30, 12), edge=0, red=1)
    assert np.allclose(a.C, b.C) and a.A[edt(~disc(a)) > 1.5].max() == 0 and a.A[disc(a)].mean() > .85


def test_oil_lights_are_thicker_than_darks():
    s = Canvas(300, 200, 1, 1); s.paint(s.x < 150, size=20, white=1); s.paint(s.x >= 150, size=20, umber=1, ultra=1); assert s.T[:, 20:130].mean() > 1.3 * s.T[:, 170:280].mean()


# ---- 木版 ----
def test_carved_tone_matches_the_black_area():
    s = Block(300, 300, 1, 1); got = [s.carve(s.y, t, 10).mean() for t in (.25, .5, .75)]; assert np.abs(np.array(got) - (.25, .5, .75)).max() < .07


def test_blocks_register_and_bokashi_fades():
    s = Block(300, 300, 1, 1); m = disc(s, 150, 150, 80); s.paint(m, grain=0, baren=0, ultra=ramp(230, 70, s.y)); on = s.A > .5
    assert (on ^ m).sum() < .06 * m.sum() and s.D[95, 150, 0] > 2 * s.D[190, 150, 0]


def test_key_line_follows_the_outline():
    s = Block(300, 300, 1, 1); m = disc(s, 150, 150, 80); L = s.outline(m, 3); assert L[~(np.abs(np.hypot(s.x - 150, s.y - 150) - 80) < 5)].sum() == 0 and 1.2 < L.sum() / (2 * np.pi * 80) < 5


# ---- 手前に重ねる ----
def test_over_hides_what_is_below():
    for K in (Sheet, Block):
        a, b = K(200, 200, 1, 1), K(200, 200, 1, 1); a.paint(np.ones((200, 200)), ultra=.8); m = disc(a)
        for s in (a, b): s.paint(m, over=True, yellow=.5)
        inner = edt(m) > 12; assert np.abs(a.D[inner].mean(0) - b.D[inner].mean(0)).max() < .06


def test_trumpet_is_one_disc_with_a_tube_behind():
    front, side = (trumpet(np.random.default_rng(1), 200, 200, 100, f) for f in ((0, 0, 1), (1, -.4, .2))); s = Sheet(400, 400, 1, 1); m = s.parts(front[0], gap=0).mask
    assert len(front[0]) == 5 and len(side[0]) == 6 and .85 < m.sum() / (np.pi * 100**2) < 1.15 and np.hypot(side[1]['base'][0] - 200, side[1]['base'][1] - 200) > 90


# ---- 重なりの影・芯・太さ ----
def test_under_darkens_only_the_part_behind():
    s = Sheet(200, 200, 1, 1); sq = lambda a, b: dict(P=np.array([(a, 40), (b, 40), (b, 160), (a, 160)], float), a=(a, 100), b=(b, 100)); f = s.parts([sq(40, 120), sq(100, 170)], gap=0); d = s.under(f, 8)
    assert d[100, 96] > .5 and d[100, 110] < .1 and d[100, 60] < .05 and d[~f.mask].max() == 0


def test_disc_follows_the_flower():
    P = disc_(flower(np.random.default_rng(1), 200, 200, 100, (1, 0, .3))[1], .4); assert np.ptp(P[:, 1]) > 2 * np.ptp(P[:, 0])


def test_touch_explains_a_wrong_width():
    s = Canvas(100, 100, 1, 1); s.touch([[(20, 50), (80, 50)], [(20, 70), (80, 70)]], [6, 9], white=1)
    try: s.touch([[(20, 50), (80, 50)]], [6, 9, 3], white=1); raise AssertionError
    except ValueError as e: assert 'taper' in str(e)


def test_turned_stands_on_its_base_with_the_given_height():
    for k in PROFILES: P = turned(200, 300, 100, k); assert abs(np.ptp(P[:, 1]) - 100) < 1 and abs(P[:, 1].max() - 300) < 1 and abs(P[:, 0].mean() - 200) < 1e-6


def test_part_coordinates_stay_small_outside_the_shape():
    s = Sheet(900, 600, 1, 1); f = s.parts([leaf(s.r, 600, 400, 90, .1, .44)]); assert f.u.max() < 1.3 and f.u.min() > -.3 and np.abs(f.v).max() < .6
    s.paint(f.mask, 'wet', blur=2, sap=.1 + .1 * f.u); d = s.D[..., 0] / density(PIGMENTS['sap'][0])[0]; assert d.max() < .4


def test_cast_shadow_starts_at_the_base_and_leans_away_from_the_light():
    s = Sheet(400, 300, 1, 1); m = s.mask(turned(150, 240, 150, 'pear'), wobble=0); c = s.cast(m); on = c > 0; ys, xs = np.nonzero(on)
    assert not (on & m).any() and xs.max() > 230 and ys.max() < 250 and c[ys, xs][xs < 190].mean() > c[ys, xs][xs > 230].mean() > .5
    assert np.nonzero(s.cast(m, -.7) > 0)[1].min() < 70


def test_trumpet_throat_is_closed_and_tube_stays_behind():
    p, k = trumpet(np.random.default_rng(3), 200, 200, 100, (-.4, -.3, 1)); s = Sheet(400, 400, 1, 1); f = s.parts(p, gap=0); assert f.ids[int(k['y']), int(k['x'])] > 1 and p[0]['z'] < -100


def test_heart_leaf_has_lobes_behind_its_base():
    p = leaf(np.random.default_rng(1), 100, 100, 80, 0., .9, heart=True)['P']; assert p[:, 0].min() < 80 and 170 < p[:, 0].max() < 190 and 60 < np.ptp(p[:, 1]) < 85


def test_trace_goes_around_the_shape_at_any_scale():
    for Z in (.6, 1.5):
        s = Sheet(300, 300, 1, Z); L = s.trace(disc(s, 150, 150, 80), keep=1.); q = np.concatenate(L); d = np.hypot(q[:, 0] - 150, q[:, 1] - 150)
        assert len(L) > 1 and abs(np.median(d) - 80) < 4 and np.ptp(q[:, 0]) > 140 and np.ptp(q[:, 1]) > 140


def test_pencil_shows_on_the_paper_and_margin_clears_the_border():
    s = Sheet(300, 300, 1, 1); s.pencil([[(60, 150), (240, 150)]]); assert s.D[140:161, 100:200].max() > .4 and s.D[:100].max() == 0
    s.paint(1, 'wash', red=.4); s.margin(20); assert s.D[:8].max() < .02 and s.D[150, 60:240].mean() > .1


def test_layers_leave_steps_inside_the_shape():
    m = lambda s: s.mask([(40, 40), (260, 40), (260, 260), (40, 260)], wobble=0); q = []
    for n in (1, 3): s = Sheet(300, 300, 2, 1); s.paint(m(s), layers=n, gran=0, umber=.5); q.append(s.blur(s.D.mean(2), 3)[60:240, 60:240].std())
    assert q[1] > 2 * q[0]


def test_ragged_edge_breaks_only_near_the_outline():
    s = Sheet(300, 300, 1, 1); m = s.mask([(40, 40), (260, 40), (260, 260), (40, 260)], wobble=0); s.paint(m, ragged=1., gran=0, red=.5); D = s.D.sum(2); rim = m & (edt(m) < 8); assert (D[rim] < .02).mean() > .05 and (D[edt(m) > 25] > .1).all()


def test_ink_has_a_floor_and_frame_leaves_a_margin():
    s = Block(300, 300, 1, 1); s.paint(1, ink=3); assert 25 < np.asarray(s.image()).mean() < 75
    s.frame(24); assert np.asarray(s.image())[:10].mean() > 190


def test_oil_colour_shifts_follow_the_mixed_pigments():
    chroma = lambda a: a.max(2) - a.min(2)
    def link(**pig): s = Canvas(400, 400, 1, 1); s.paint(1, size=24, broken=.15, residue=0, warm=0, **pig); a = np.stack([gaussian_filter(np.exp(-s.C)[50:350, 50:350, c], 4) for c in range(3)], 2); return np.corrcoef(a.mean(2).ravel(), chroma(a).ravel())[0, 1]
    assert link(cobalt=1, white=1.5) < -.3 and link(umber=1, ochre=1) > .3      # 空は明るい筆ほど白っぽく、茶の壁は明るい筆ほど鮮やか


def test_wide_oil_areas_are_calmer_and_keep_no_bare_patches():
    def spread(wide, seed): s = Canvas(600, 600, seed, .8); s.paint(1 if wide else (abs(s.x - 300) < 72) & (abs(s.y - 300) < 72), size=16, cobalt=1, white=1, ochre=.5); w = (slice(196, 284),) * 2; return np.stack([gaussian_filter(np.exp(-s.C[..., c]), 3) for c in range(3)], 2)[w].std((0, 1)).mean()
    assert np.mean([spread(True, i) for i in range(4)]) < .85 * np.mean([spread(False, i) for i in range(4)])
    for i in range(4): s = Canvas(400, 400, i, 1); s.paint(1, size=30, white=1, cobalt=.3); assert gaussian_filter(s.A, 4)[30:370, 30:370].min() > .3


def test_oil_furrows_break_up_and_strokes_differ_in_light():
    s = Canvas(500, 300, 1, 1); s.paint(1, size=30, flow=0., broken=0, white=1); h = (s.T - gaussian_filter(s.T, 3))[40:260, 40:460]; assert (h[:, :-10] * h[:, 10:]).mean() < .25 * h.var()
    s = Canvas(400, 400, 1, 1); s.paint(1, size=24, grey=1, white=1); a = np.exp(-s.C)[50:350, 50:350].mean(2); assert .028 < gaussian_filter(a, 5).std() < .06


def test_thin_oil_catches_on_the_weave_and_smooth_settings_calm_it():
    s = Canvas(300, 300, 1, 1); s.paint(1, 'thin', size=30, load=.15, umber=1); a, c = s.A[30:270, 30:270], s.cloth[30:270, 30:270]; assert np.corrcoef(a.ravel(), c.ravel())[0, 1] > .5
    f = lambda **k: (lambda q: q.paint(1, size=24, grey=1, white=1, **k) and gaussian_filter(np.exp(-q.C)[50:250, 50:250].mean(2), 5).std())(Canvas(300, 300, 1, 1)); assert f(uneven=.1, steal=.2, broken=.03) < .6 * f()


def test_view_puts_farther_things_higher_and_smaller():
    s = Sheet(600, 400, 1, 1); v = View(s, 160, eye=1.6, f=1.); a, b = v(0, 8), v(0, 30); assert a[1] > b[1] > 160 and abs(v(0, 12, 1.6)[1] - 160) < 1e-6 and v.px(8, 1) > 3 * v.px(30, 1)
    y, x = 300, 420; X, Y = float(v.X[y, x]), float(v.Y[y, x]); assert np.allclose(v(X, Y), (x, y), atol=1.5)


def test_house_shows_only_facing_sides_and_shades_away_from_the_sun():
    s = Sheet(800, 500, 1, 1); v = View(s, 220, eye=1.8, sun=(-.8, -.2, .5)); F, sh = v.house(0, 25, 9, 6, 3, rot=-.6); d = {f['name']: f['shade'] for f in F}; assert set(d) == {'wall', 'gable', 'roof'} and len([f for f in F if f['name'] != 'roof']) == 2 and d['gable'] > d['wall'] + .3
    assert sh[:, 0].max() > max(np.array(f['P'])[:, 0].max() for f in F if f['name'] != 'roof')                 # 光は左から。影は右へ伸びる


def test_lumps_are_lit_from_the_light_side():
    s = Sheet(500, 500, 1, 1); m, t = s.lumps(crown(s.r, 250, 250, 320, 300), light=(-.7, -.5, .5)); assert t[m & (s.x < 180)].mean() + .12 < t[m & (s.x > 320)].mean()
    a, b = s.values(t, (.4, .65), 4, 60, m); assert a[b].mean() > .97 and .1 < b[m].mean() < a[m].mean() < .95


def test_land_lights_each_slope_by_its_angle_to_the_sun():
    s = Sheet(600, 400, 1, 1); v = View(s, 300, sun=(-.8, -.1, .5)); H = v.peaks(((0, .5, 1.),)); assert H.min() >= 0 and .7 < H.max() < 1.4
    x = np.linspace(-1, 1, 300); L = v.land(np.tile(1 - np.abs(x), (120, 1)) * 500, (-1500, 1500), (1100, 2700)); m = L['mask']; assert m[:, 300].sum() > 200 and np.nonzero(m)[0].max() <= 301
    g = 500 / 1500; want = [np.clip(.95 - 1.05 * (-q * g * v.sun[0] + v.sun[2]) / np.hypot(1, g), 0, 1) for q in (1, -1)]; got = [L['shade'][m & k].mean() for k in (s.x < 280, s.x > 320)]; assert np.allclose(got, want, atol=.03) and got[0] + .4 < got[1]      # 左の太陽: 左の斜面が日なた


def test_reflection_mirrors_the_picture_below_the_waterline():
    s = Sheet(300, 300, 1, 1); s.paint(s.mask([(100, 60), (160, 60), (160, 150), (100, 150)]), gran=0, umber=.8); s.reflect(150); q = s.D.mean(2); assert q[165:220, 110:150].mean() > .2 and q[165:220, 220:].mean() < .02 and q[262:].mean() < .02


def test_hint_names_the_line_where_key_lines_show_through():
    s = Block(400, 400, 1, 1); s.paint(1, cerulean=.3); s.key(s.mask([(-20, 150), (420, 210), (420, 460), (-20, 460)])); box = s.mask([(120, 100), (280, 100), (280, 300), (120, 300)]); s.paint(box, over=True, red=.5); assert not s.hints
    s = Block(400, 400, 1, 1); s.key(s.mask([(-20, 150), (420, 210), (420, 460), (-20, 460)])); s.paint(box, red=.5); assert len(s.hints) == 1 and 'over=True' in s.hints[0][1] and s.hints[0][0] > 200


def test_lathe_has_round_bands_an_open_mouth_and_a_shadow_side():
    for Z in (.6, 1.5):
        s = Sheet(400, 500, 1, Z); o = Lathe(s, 200, 420, 300, 'vase', tilt=.25); b = o.band(.4, .5); low = lambda x: s.y[b & (np.abs(s.x - x) < 2)].max(); assert low(200) - low(200 + .27 * 300) > 6                  # 帯は手前で下がる
        assert o.mouth.any() and o.shade[o.mask & (s.x < 170)].mean() + .2 < o.shade[o.mask & (s.x > 230)].mean() and not (o.handle() & o.mask).any()
    s = Sheet(400, 500, 1, 1); s.paint(1, 'wash', cobalt=.6); o = Lathe(s, 200, 420, 300, 'vase'); s.paint(o, yellow=.05); s.paint(o, yellow=.05); assert s.D[o.mask].mean() < .2 < s.D[~o.mask].mean()            # 下の青が抜ける
    v = View(s, 300, eye=2.); assert v.tilt(20, 0, 10)[0] > 0 > v.tilt(20, 0, 10)[1] and not Lathe(s, 200, 420, 300, (.1, .15), tilt=v.tilt(20, 0, 10)).mouth.any()                                             # 見上げる塔に口は見えない


def test_things_stand_on_the_hill():
    s = Sheet(600, 400, 1, 1); v = View(s, 260, eye=4, sun=(-.7, -.35, .6)); L = v.mound(10, 95, 45, 14); g = L['z'](10, 95); x, y = L['at'](10, 95); assert 9 < g < 19 and np.allclose((x, y), v(10, 95, g)) and L['mask'][int(y) + 3, int(x)] and not L['mask'][int(y) - 25, int(x)]
    F, _ = v.house(10, 95, 9, 6, 3, z=g); low = max(np.array(f['P'])[:, 1].max() for f in F); assert abs(low - y) < 4 and v.light[0] < 0 and v.light[1] < 0 < v.light[2]                                                   # 家は丘の上に立つ。光は左上・手前


def test_small_blocks_reuse_grain_without_moving_the_random_order():
    a, b = Block(400, 300, 1, 1), Block(400, 300, 1, 1); m = a.mask(blob(a.r, 200, 150, 30)); c = b._calls; b.wood(); assert b._calls - c == WOOD
    b._calls = a._calls; a.paint(m, red=.5, shift=0); n = a._calls; b.paint(1, red=.5, shift=0); assert n == b._calls and a._kept and not b._kept and np.allclose(a.noise(60), b.noise(60))


def test_dabs_take_one_size_per_point():
    s = Sheet(400, 200, 1, 1); d = s.dabs([(100, 100), (300, 100)], [4, 20], vary=0); assert 3 * d[:, :200].sum() < d[:, 200:].sum()
