---
name: code-painter
license: MIT
description: 画像生成AIを使わず、短いPythonコードだけで絵を描くスキル。水彩画・油絵・木版画（浮世絵風の多色摺り、リノカット）に対応し、にじみ、筆跡と絵の具の厚み、木目やぼかしを、画材ごとのエンジンが計算して出す。花・木・風景・静物・動物などのイラスト、Webサイトのヒーロー画像や背景、挿絵、OGP用の絵、透過素材を「描いて」「水彩っぽく」「油絵風に」「版画みたいに」「浮世絵風で」「手描き風に」「イラストがほしい」と頼まれたとき、画像生成やストック素材を使えない・使いたくないとき、SVGやCSSで描いた絵が不自然・下手と言われたときは、必ずこのスキルを使うこと。Paint watercolors, oil paintings, woodblock prints and linocuts with short Python code instead of an image-generation model (hero art, backgrounds, spot illustrations, transparent assets), keeping the code and output tokens small.
---

# code-painter

短い「場面ファイル」を書いて絵を描く。質感は画材ごとのエンジンが計算するので、考えるのは **形・光・明暗・塗る順番** だけでよい。図形にぼかしやノイズを後からかけて「○○風」に似せない。それが、コードで描いた絵が不自然になる一番の原因である。

## 画材を選ぶ

| 画材 | 向く絵 | 読む説明 | 見本（`examples/`） |
|---|---|---|---|
| 水彩 `watercolor` | 淡い・軽い・余白を生かす。花、風景、Webの背景 | `references/watercolor.md` | `watercolor_farmhouse`（風景・全部入り）`_cherry_branch`（花と枝）`_cherry_tree`（木）`_mountains`（水面）`_persimmons`（静物）`_goldfish`（動物） |
| 油絵 `oil` | 重い・濃い・光が強い。静物、夕景、肖像ふうの物 | `references/oil.md` | `oil_lemons`（静物）`oil_sea`（風景） |
| 木版 `woodblock` | 平らな色面と線。和の風景、図案、単色のロゴ絵 | `references/woodblock.md` | `woodblock_moon`（多色摺り）`woodblock_owl`（リノカット） |

指定がなければ水彩。

## 進め方（往復は4〜5回まで）

トークンの大半は、コードの量ではなく往復の回数と読み込みで消える。次の形を守る。

- **読むのは、使う画材の説明1つと、題材の近い見本1つだけ。** 1つのコマンドでまとめて開く。エンジンのソースとほかの資料は、困るまで開かない。
- **「書く→描く→見る」を1回の返答にまとめる。** 場面ファイルの保存と `render.py` の実行を1つのコマンドにし、同じ返答の中で続けて `.view.jpg` を開く。
- **直しは、見つけた所を全部まとめて1回で。** 形が悪いだけなら、コードを触らず seed を変える。
- **書き出した後に微調整を重ねない。** 使う大きさで見て気にならない粗は残す。手描きの絵にも粗はある。

| 往復 | すること |
|---|---|
| 1 | 下の「描く前に決める」を済ませ、場面ファイルを書いて `--seeds 1-3` |
| 2〜3 | `--seeds 2 --z 1.4 --value --crop …` で、明暗・全体・拡大を1枚で見て直す |
| 4 | `--out` で書き出す。確認画像も同時にできる |

```bash
S=<この SKILL.md があるフォルダ>/scripts   # 初回だけ: pip install -r $S/../requirements.txt
python $S/render.py my.py --seeds 1-3                                              # 下描きを1枚に並べる → my.view.jpg
python $S/render.py my.py --seeds 2 --z 1.4 --value --crop .5,0,1,.5 --crop 0,.6,.4,1   # 全体・拡大・5段階の明暗
python $S/render.py my.py --seeds 2 --out art.webp --width 1600                    # 仕上げ（--width を省くと場面と同じ幅）。--alpha で透過
```

1つのコマンドで描くのは1枚にする。大きい絵や油絵の仕上げは1〜2分かかることがあるので、制限時間は300秒に。構図は倍率で変わらないので、下描きで選んだ番号がそのまま仕上げになる。

## 描く前に決める

1. **見せ場を1か所。** いちばん明るい所といちばん暗い所を、そこで隣り合わせる。細部・硬い縁・鮮やかな色もそこに集め、離れるほど省く。主役は大きく、画面の高さの4〜6割を占めさせる。複数なら一部を重ねてひとまとまりにし、大きさと間隔をそろえない。
2. **明暗を先に。** 目を細めたとき、明・中・暗の3つの大きなかたまりに見えること。`--value` の図で確かめる。色が良くても明暗が平らなら弱い絵になる。いちばん暗い色の面積はいちばん小さく。
3. **光の向き**（既定は左上）。影は黒で作らず寒色で。影の中は明るさの差を小さく保つ。
4. **縁を4種まぜる。** 硬い・柔らかい・消える・かすれる。明るさの近い所どうしは縁を消し、見せ場は硬くする。
5. **奥から手前へ。** 奥は淡く・青く・ぼかし、手前は濃く・暖かく・大きな筆跡で。

## 場面ファイル

```python
from shapes import *
from watercolor import *          # または oil / woodblock

def scene(seed=1, Z=None):
    s = Sheet(1000, 800, seed, Z); r = s.r      # 油絵なら Canvas、木版なら Block
    a = s.mask(blob(r, 400, 420, 150)); b = s.mask(blob(r, 560, 480, 120))
    s.paint(a, sap=.5)                          # 奥の物
    s.paint(b, over=True, red=.6)               # 手前の物。over=True で下の色を消してから塗る
    return s
```

座標・長さは論理px。`s.x` `s.y` は座標の画像、`s.r` は乱数。絵の具は `s.paint(形, 名前=濃さ, …)` で塗り、**濃さには数でも画像でも入る**。陰・むら・ぼかしはこの式で作る。水彩と木版は色が透けるので、**奥の物に重なる手前の物には必ず `over=True`** を付ける（影や重ね塗りには付けない）。絵の具の名前は3画材で共通: `rose pink coral red madder orange yellow ochre sienna umber leaf sap green teal cerulean cobalt ultra violet grey ink`（油絵だけ `white` もある）。

### 形を作る（3画材に共通）

真偽の形どうしは `&` `|` `~`（`a & ~b`、`a & (s.y < 300)`）、`ramp` `form` `noise` などの小数の画像は `*`（`a * ramp(.4, .9, sh)`）。`&` と小数を混ぜるとエラーになる。

| 関数 | 働き |
|---|---|
| `s.mask(P1, P2, …, wobble=1.4, size=12)` | 多角形（点の列。`blob` などの戻り値もそのまま）をいくつでも。合わせて1つの形になる。`size` を大きくすると震えがゆるやか。窓・建物など直線の物は `wobble=.5` |
| `s.strokes(paths, w0, w1, swell=0)` / `s.dabs(xy, size, vary=.45, flat=.8)` | 線（`swell=1` で筆の入り抜き）/ 筆先の点々 |
| `s.within(field, n)` | field の濃い所ほど多く、n 個の点を散らす |
| `s.parts([dict(P=輪郭, a=付け根, b=先端)…], gap=2)` | 重なる部品を1回で塗る。`.mask .u .v .ids .n .pick(部品ごとの値)`。u は付け根0→先端1、ids は1から（0は外） |
| `s.under(f, w=8)` | 前の部品が後ろの部品に落とす影（0〜1）。花びら・葉・羽が重なる境目は、これを濃さに足すと1枚ずつ見える |
| `s.ribbon((中心線, 全幅の列)…, gap=2, wobble=1)` | 曲がった帯（胴・尾・ひれ・リボン・長い葉）。u は曲線に沿い、v は端で±1 |
| `s.branch([(点, 根元の太さ, 先の太さ)…], knot=.12, rough=.05)` | 枝・幹。戻り値は `(形, 影の側0〜1)` |
| `s.form(m, light=(-.5,-.7,.6))` | 丸みの陰（0明〜1暗）。parts や ribbon をそのまま渡せる |
| `s.fade(m, where, size=16)` | where が1の所だけ縁を溶かす（消える縁） |
| `s.cast(m, dx=.7, flat=.25)` | 机や地面に落ちる影。物1つずつ、**物を塗る前に全部**置く。`dx` は光の反対側へ（右が正）。物の近くほど濃い |
| `s.noise(size)` / `s.blur(m, size)` / `s.shift(m, dx, dy)` | むら（平均0・分散1、`(横, 縦)` で細長く）/ ぼかし / 壁や水底に落ちる影用のずらし |
| `s.contour(m)` / `s.close(m, size)` / `s.tidy(m, area, inside)` | 縁からの距離 / 隙間を埋めた全体の形 / 切れ端を消す |
| `ramp(a, b, x)` / `smooth(P, k, closed)` / `edt(m)` | a→b で0→1（逆向き可）/ 曲線 / 内側の距離（実px。`/ s.Z` で論理px） |

`shapes.py`（角度は右が0、上が `-math.pi/2`。`ridge` `leaf` `disc` など関数と同じ名前の変数を作らない）: `blob(r,x,y,R,n=10,rough=.12,flat=1)` `ridge(r,w,y,height,size,base)` は輪郭。**果物や器は `turned(x, 底のy, 高さ, 'pear', lean=0)`** で正しい比率の輪郭が出る（`pear apple lemon egg vase jar bottle bowl cup`。ほかの物は、上から下への半幅の列を高さに対する割合で渡す）。`leaf(r,x,y,L,a,width=.36)` は部品1つ（`s.parts([leaf(…), leaf(…)])`。朝顔やすみれのハート形は `width=.9, heart=True`）、`bud(r,x,y,R,a)` は部品の列。`flower(r,x,y,R,face=(0,0,1),n=5,width=.9,tip='notch|round|point',layers=1)` は花びらの分かれた花、`trumpet(r,x,y,R,face,n=5)` はつながったラッパ形の花（朝顔・ペチュニア・桔梗）で、どちらも `(部品の列, 芯)`。花びらの多い花（ひまわり・菊）は `flower(…, n=15, width=.4, opening=-.35, tip='point', layers=2)`、芯の円盤は `s.mask(disc(芯, .38))`。R はおよそ半径、`face` は花の向き（`(0,0,1)` が正面、`(.5,-.3,1)` で少し右上、`(.9,-.4,.3)` でほぼ横向き）、`芯['base']` は茎の付く点。`線, 先端 = stamens(r,芯)`、`grow(r,x,y,angle,length,width,depth=2)` は `(枝の列, 枝先の点)`。

## どの画材でも起きる失敗

- **平らな1色はシールに見える。** 濃さに `s.form` か `s.noise` を必ず掛ける。
- **影がないと物が浮く。** 机や地面の影は `s.cast(m)`（水彩なら `'wet', blur=3`、油絵なら `edge=.4`）、壁の影は `s.shift(m, …) & ~m`。
- **同じ向き・大きさ・間隔のくり返しは判で押したように見える。** 3つともばらす。
- **線や枝を途中で切らない。** 茂みの中で濃さを薄れさせる。茎・軸・柄は、実や花の輪郭の外まで伸ばす。
- **草花はつるや枝を先に1本引く。** `v = smooth(…)` の点 `v[k]` から茎を出し、`芯['base']` へつなぐ。茎 → 葉 → 花の順に、葉と花は `over=True` で重ねる。木も、幹 → 葉の順に。
- **机に置く物の底は、机の奥の線より手前（下）に。** 線に重なると浮いて見える。奥の物ほど底の位置を高くする。
- **題材の決め手を2つ書き出してから形にする。** 朝顔なら「つながった丸い縁」と「白い筋」、塔なら「反った軒」と「屋根に積もる雪」。それが目立つ大きさで描く。
- **つなぎ目が見えるとき**（胴と尾など）は、後ろの部品を手前の内側から生やし、手前を後に塗る。

これで直らない見た目は `references/troubleshooting.md`。新しい描き方を作るときだけ `references/techniques.md`。
