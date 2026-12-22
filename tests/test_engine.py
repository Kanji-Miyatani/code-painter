"""エンジンの性質を確かめる: python -m pytest tests -q"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
from shapes import PROFILES, blob, disc as disc_, flower, leaf, trumpet, turned  # noqa: E402
from oil import Canvas  # noqa: E402
from watercolor import PIGMENTS, Sheet, density, edt, ramp  # noqa: E402
from woodblock import Block  # noqa: E402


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
