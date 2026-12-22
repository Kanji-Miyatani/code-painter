"""窓辺の青い水差しと赤い林檎。光は左の窓から。背景は暗く、水差しの左の縁と林檎の光る側で形を立てる"""
from oil import *
from shapes import *
from space import *


def scene(seed=1, Z=None):
    s = Canvas(1200, 800, seed, Z, ground=dict(sienna=1, ultra=.25), tone=.5); r = s.r
    lit = ramp(800, 0, s.x); desk = 600                       # 窓の側（左）ほど明るい
    # 壁は暗いオーカーと茶。窓は空色、枠は白く
    win = [(70, 50), (440, 50), (440, 440), (70, 440)]
    s.paint(s.y < desk, size=(62, 34), broken=.05, teal=.35, umber=.45, ochre=.30 * lit, grey=.5 * lit, white=.5 * lit**2)
    s.paint(s.mask(win), size=(40, 20), cerulean=.55, teal=.15, white=.55 + .2 * lit)
    s.paint(s.mask([(60, 40), (450, 40), (450, 60), (60, 60)], [(60, 430), (450, 430), (450, 450), (60, 450)], [(60, 40), (80, 40), (80, 450), (60, 450)], [(430, 40), (450, 40), (450, 450), (430, 450)]), size=(20, 10), white=.7, ochre=.2)
    s.paint(s.mask([(250, 50), (262, 50), (262, 440), (250, 440)]), size=8, flow=1.57, umber=.8, white=.3)
    # 窓の下の机（出っ張り）。明るい所は白、奥は青く
    s.paint((s.y >= desk) & (s.y < desk + 38), size=(60, 30), flow=0., white=.35 + .8 * lit, ochre=.3, cobalt=.4 * (1 - lit), madder=.1)
    s.paint(s.y >= desk + 38, size=(60, 30), flow=0., umber=.5, sienna=.4, ultra=.2)
    # 林檎と水差しは、先に落ち影を置く
    A = np.asarray(s.mask(turned(840, desk - 2, 140, 'apple')))
    J = Lathe(s, 470, desk, 330, [.13, .14, .17, .21, .25, .27, .27, .25, .20, .15], tilt=.2, light=(-.7, -.4, .6))
    s.paint(s.cast(np.asarray(J)) * (s.y > desk - 3) * ~np.asarray(J), size=(30, 16), edge=.4, ultra=.55, umber=.5, white=.3)
    s.paint(s.cast(A) * (s.y > desk - 3) * ~A, size=(30, 16), edge=.4, ultra=.55, umber=.5, white=.3)
    # 机の上の影。光（左）と反対の右へ、細く濃く落とす
    sj = s.mask(blob(r, 530, desk + 6, 112, rough=.05, flat=.12)) & (s.y > desk - 2) & ~np.asarray(J)
    sa = s.mask(blob(r, 862, desk + 6, 84, rough=.05, flat=.14)) & (s.y > desk - 2) & ~A
    s.paint(sj | sa, size=(30, 16), flow=0., edge=.3, ultra=.6, umber=.5, white=.2)
    # 水差しの取っ手は、本体の後ろに青く
    s.paint(J.handle(.35, .85, .32, .07, side=1), size=(14, 8), cobalt=.8, ultra=.35)
    # 水差し: 陰は群青と紫、光の側は白を含む青
    s.paint(J, size=(54, 28, 14), flow=1.57 + .12 * s.noise(120), cobalt=.75 - .2 * J.shade, ultra=.15 + .9 * J.shade, teal=.25, umber=.55 * ramp(.6, 1, J.shade), white=.75 * ramp(.55, 0, J.shade))
    s.paint(J.mouth, size=11, flow=0., ultra=1, umber=.8, ink=.3)
    s.paint(J.rim, size=8, cobalt=.4, white=.5)
    s.touch([[(412, 330), (404, 400), (408, 470)]], 18, load=1., white=1, cerulean=.2)
    # 林檎: 赤を基調に、右下を暗く、左上を明るく
    sh = s.form(A, light=(-.6, -.6, .5))
    s.paint(A, size=(40, 20, 10), red=1 - .3 * sh, orange=.4 * (1 - sh), madder=1.1 * sh, ultra=.3 * ramp(.6, 1, sh))
    s.touch([[(440 + 400, 490), (800, 500), (806, 512)]], 11, load=1.1, white=.9, yellow=.2)
    s.touch([[(838, 462), (846, 428)]], 6, load=1., umber=1, ink=.3)
    return s
