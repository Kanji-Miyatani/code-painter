# code-painter

**画像生成AIを使わず、短いコードだけで絵を描く** Claude 用スキル。水彩画・油絵・木版画に対応します。

**カメラと太陽を1つ決めてから描く**ので、遠近・影・立体感がそろいます。そのうえで、水と顔料が紙の上で乾く様子、筆の毛が絵の具を引きずる跡、版木の木目とずれを、画材ごとに計算します。画材別の見本10枚は、どれも21〜44行（1行は長め）の Python です。

*An agent skill that paints watercolors, oil paintings and woodblock prints with short Python scenes. One camera and one sun set the perspective, light and shadows; small simulations of pigment in water, bristles dragging wet paint, and carved blocks on washi do the rest. No image-generation model, no stock assets.*

| | |
|---|---|
| ![丘の家](examples/watercolor_farmhouse.webp) | ![山と湖](examples/watercolor_mountains.webp) |
| ![夕方の海](examples/oil_sea.webp) | ![月夜の入江](examples/woodblock_moon.webp) |

## モデルごとの出力

同じ依頼文を、Claude の3つのモデル（**Haiku 5.5・Sonnet 5.6・Opus 5.6**）に1回ずつ描かせた結果です（2026年12月）。人の手直しは入れていません。画像の下のリンクから、モデルが書いたコードをそのまま読めます。

### 「夏の海辺の、丘の上に立つ灯台を水彩画で描いて」

| Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
|:---:|:---:|:---:|
| <img src="examples/models/lighthouse_haiku.webp" width="270" alt="灯台（Haiku 5.5）"> | <img src="examples/models/lighthouse_sonnet.webp" width="270" alt="灯台（Sonnet 5.6）"> | <img src="examples/models/lighthouse_opus.webp" width="270" alt="灯台（Opus 5.6）"> |
| [コード 53行・3.8KB](examples/models/lighthouse_haiku.py)、5回描画 | [コード 136行・9.7KB](examples/models/lighthouse_sonnet.py)、4回描画 | [コード 69行・11.2KB](examples/models/lighthouse_opus.py)、5回描画 |

### 「窓辺に置いた青い水差しと赤い林檎を油絵で描いて」

| Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
|:---:|:---:|:---:|
| <img src="examples/models/jug_haiku.webp" width="270" alt="水差しと林檎（Haiku 5.5）"> | <img src="examples/models/jug_sonnet.webp" width="270" alt="水差しと林檎（Sonnet 5.6）"> | <img src="examples/models/jug_opus.webp" width="270" alt="水差しと林檎（Opus 5.6）"> |
| [コード 40行・3.2KB](examples/models/jug_haiku.py)、3回描画 | [コード 87行・7.1KB](examples/models/jug_sonnet.py)、4回描画 | [コード 56行・10.0KB](examples/models/jug_opus.py)、6回描画 |

### 「雪の降る日の五重塔を、浮世絵風の木版画で描いて」

| Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
|:---:|:---:|:---:|
| <img src="examples/models/pagoda_haiku.webp" width="270" alt="五重塔（Haiku 5.5）"> | <img src="examples/models/pagoda_sonnet.webp" width="270" alt="五重塔（Sonnet 5.6）"> | <img src="examples/models/pagoda_opus.webp" width="270" alt="五重塔（Opus 5.6）"> |
| [コード 45行・2.9KB](examples/models/pagoda_haiku.py)、3回描画 | [コード 179行・13.5KB](examples/models/pagoda_sonnet.py)、3回描画 | [コード 67行・13.2KB](examples/models/pagoda_opus.py)、4回描画 |

### 比べてわかること

| | Haiku 5.5 | Sonnet 5.6 | Opus 5.6 |
|---|---|---|---|
| 3枚にかかった時間 | 約10分 | 約17分 | 約31分 |
| コードの合計 | 10KB | 30KB | 34KB |
| 絵の違い | 形は単純で、物が少ない。塔は平らな正面向き | 物が多く、細部まで描く。塔は正面向き | 塔を斜めから立体で組み、影の落ち方まで計算する |
| 向きそうな場面 | 小さなカット、色や構図の案出し | 記事やサイトの挿絵 | 絵を主役として見せるとき |

- 1題につき1回だけの結果です。同じモデルでも、毎回この出来になるとは限りません。
- 時間は、3つのモデルを4コアの1台で同時に動かしたときの値です。単独で動かす場合とは変わります。「回描画」は、下描きから仕上げまでに描くコマンドを動かした回数で、エラーで止まった回も含みます。
- 描かせた後に、下の空が塔に透ける不具合と木版の遅さを道具側で直しました。その後、油絵の筆跡と色のむらも改良しました。画像は、モデルが書いたコードを変えずに、いまの版で描き直したものです。実行したときの絵と目立って違うのは、塔が白くなった Haiku 5.5 の灯台と、筆跡と色が変わった水差しの3枚です。

## 画材ごとの見本

スキルは、題材の近い1つを読んで参考にします。

### 水彩

| | |
|---|---|
| ![丘の家](examples/watercolor_farmhouse.webp) | ![桜の枝](examples/watercolor_cherry_branch.webp) |
| [`watercolor_farmhouse.py`](examples/watercolor_farmhouse.py) | [`watercolor_cherry_branch.py`](examples/watercolor_cherry_branch.py) |
| ![山と湖](examples/watercolor_mountains.webp) | ![金魚](examples/watercolor_goldfish.webp) |
| [`watercolor_mountains.py`](examples/watercolor_mountains.py) | [`watercolor_goldfish.py`](examples/watercolor_goldfish.py) |
| ![柿](examples/watercolor_persimmons.webp) | ![満開の木](examples/watercolor_cherry_tree.webp) |
| [`watercolor_persimmons.py`](examples/watercolor_persimmons.py) | [`watercolor_cherry_tree.py`](examples/watercolor_cherry_tree.py) |

### 油絵

| | |
|---|---|
| ![レモンと青い壺](examples/oil_lemons.webp) | ![夕方の海](examples/oil_sea.webp) |
| [`oil_lemons.py`](examples/oil_lemons.py) | [`oil_sea.py`](examples/oil_sea.py) |

### 木版画

| | |
|---|---|
| ![月夜の入江（多色摺り）](examples/woodblock_moon.webp) | ![ふくろう（リノカット）](examples/woodblock_owl.webp) |
| [`woodblock_moon.py`](examples/woodblock_moon.py) | [`woodblock_owl.py`](examples/woodblock_owl.py) |

## 入れ方

Claude Code なら、スキルの置き場所に clone するだけです。

```bash
git clone https://github.com/Kanji-Miyatani/code-painter ~/.claude/skills/code-painter
pip install -r ~/.claude/skills/code-painter/requirements.txt
```

あとは「朝顔の水彩画をサイトの背景用に描いて」「りんごの油絵がほしい」「波の絵を浮世絵風で」のように頼みます。Claude が [`SKILL.md`](SKILL.md) を読んで進めます。

## 手で使う

```bash
python scripts/render.py examples/oil_lemons.py --seeds 1-4                          # 下描き4枚を1枚に並べる
python scripts/render.py examples/oil_lemons.py --seeds 1 --value                    # 5段階の明暗の図を添える
python scripts/render.py examples/oil_lemons.py --seeds 1 --out art.webp --width 1600 # 仕上げ
```

```python
from shapes import *
from watercolor import *

def scene(seed=1, Z=None):
    s = Sheet(1000, 800, seed, Z); r = s.r
    s.paint(ramp(600, 80, s.y + 80 * s.noise(240)), 'wash', bloom=6, cerulean=.4)       # 空
    m = s.mask(blob(r, 500, 420, 150, rough=.05)); sh = s.form(m)                       # 形と、輪郭から求めた陰
    s.paint(s.cast(m), 'wet', blur=3, cobalt=.25, violet=.2)                            # 地面に落ちる影
    s.paint(m, over=True, yellow=.5 * (1 - sh), orange=.5 + .3 * sh, red=.4 * sh)       # 下の色を消してから塗る
    return s
```

形を作る関数と絵の具の名前は、3つの画材で共通です。描くたびに、直した方がよい所が `講評 24行目: …` のように表示されます。

## ふつうの「○○風」と違うところ

「水彩風に」「油絵風に」と頼むと、たいていは図形にぼかしとノイズをかけたコードになります。ここでは次のように作っています。

**デッサン（3画材に共通）**
1. **絵の前に、カメラと太陽を1つ置く** — 家・道・柵・影をメートルで決めて画面へ写すので、遠近と光が食い違わない
2. **山は高さの格子に光を当て、日陰の形を取り出す** — 雪山の尾根も岩の影も、線を引かずに出る
3. **木・雲・満開の花は、球の集まりとして光を当てる** — 点を何千打っても出ない量感が、球30個で出る
4. **明暗を、大きな形にまとめてから塗る** — 画家が目を細めて見る作業にあたり、CGの陰影に見えない
5. **水差しや塔は回転体として作る** — 口の楕円、丸みに沿う縞、取っ手まで正しくつながる
6. **花を立体で組んで投影し、魚は背骨の曲線に沿わせる** — 同じ形が並ばず、動きが出る

**手で描いた跡（3画材に共通）**

7. **形から、手の線を起こす** — 輪郭をとぎれさせ、少しずらす。塗りとの食い違いが、下描きの跡に見える
8. **塗り残し・拭き取り・引っかき・画面の余白** — 描ききらない所を、道具として用意した
9. **倍率を変えても構図が変わらない乱数** — 小さい下描きで選んだ番号が、そのまま仕上げになる
10. **描き上がりを、行番号つきで自動講評する** — 線の透けや明暗の弱さを知らせるので、見落としが減る

**水彩**

11. **質感を描かず、乾かす** — 水の広がりと蒸発を計算し、縁の線やにじみを結果として出す
12. **絵の具ごとに別々に運び、「光を吸う量」で足す** — 茶と青が乾く間に分かれ、何層重ねても紙の光が透ける
13. **番号画像で、何百枚の花びらを1回で塗る** — 1pxほどの紙の白が水をせき止め、1枚ずつ別々に乾く
14. **塗り重ねを、太い筆の数画で作る** — 形の中に、筆を止めた乾いた縁が残る

**油絵**

15. **色の合っていない所にだけ、細い筆を入れる** — 描き込む所と省く所の差が、指示しなくても出る
16. **色のずれを、混ぜる割合の狂いとして作る** — 空は明るい筆ほど白っぽく、茶の壁は明るい筆ほど鮮やかになり、筆に残った前の絵の具が画面の色をまとめる
17. **厚みを別に持ち、最後に光を当てる** — 明るい所ほど厚く、暗い所ほど薄い
18. **筆跡をそろえない** — 毛の溝はとぎれ、進むほどかすれ、薄い所は布目と前の筆の凹凸に引っかかる

**木版**

19. **1回の塗りを、版木1枚として扱う** — 木目とずれが版ごとに食い違い、刷り物らしくなる
20. **墨線を形から起こす** — 塗りと線が必ず合い、太さは筆のように変わる
21. **明暗を彫り跡の幅に変える** — 座標を変えるだけで、月の輪にも羽にも木の幹にもなる

理由と詳しい仕組みは [`references/techniques.md`](references/techniques.md)、見た目の不具合と直し方は [`references/troubleshooting.md`](references/troubleshooting.md) にあります。

## トークンはどれだけ減るか

水彩で、同じ依頼（金魚2匹、1200×800のWebP）を、同じモデル（Opus 5.6）の別々のエージェントに、スキルなしとありで1回ずつ描かせた結果です。

| | スキルなし | スキルあり | 差 |
|---|---|---|---|
| 書いたコード | 343行・22.5KB | 83行・9.3KB | −59%（容量） |
| 最初の1枚を出すまでの出力トークン | 26,201 | 11,346 | −57% |
| 出力トークンの合計 | 34,313 | 22,598 | −34% |
| モデルの呼び出し回数 | 6回 | 11回 | 増えた |
| 入力トークンの合計（キャッシュ読み込みを含む） | 約74万 | 約131万 | 増えた |

- **減るのは、書くコードと出力トークンです。** 入力は、呼び出しのたびに会話全体を読み直すため、手直しの往復が多いほど増えます。この計測では1回の呼び出しごとに約9万トークン以上を読み直しており、その大半は計測環境がもともと持つ文脈でした。
- **料金が安くなるとは限りません。** 入力・キャッシュ・出力の単価と、往復の回数しだいです。
- 絵の出来は、どちらも良好でした。スキルがないと描けない、というものではありません。
- 題材1つ、各1回だけの計測で、ばらつきは調べていません。計測したのは公開前の版（水彩だけの頃）です。その後、デッサンの道具を加えて説明書は長くなっており、いまの版では計測していません。金魚の見本は渡さずに計測しました。

## 苦手なこと

- 人の顔や手、文字、正確な製品図。形の誤りがそのまま目立つ
- 写真のような描写
- 銅版画・リトグラフ・シルクスクリーン。版画は木版とリノカットだけに対応

## 開発

```bash
pip install -r requirements.txt pytest
python -m pytest tests -q
```

絵の具は `scripts/` の各画材ファイルの `PIGMENTS`、輪郭は `scripts/shapes.py`、カメラ・太陽・立体は `scripts/space.py`、形と陰の道具は `scripts/sheet.py`。見た目が変わる変更には、`examples/` の描き直しを添えてください。

## ライセンス

[MIT License](LICENSE)。見本の画像とコードも含みます。商用でも、著作権表示と許諾文を残せば、利用・改変・再配布ができます。

- 描いた絵の使い道に、このリポジトリからの制限はありません。
- 使っているライブラリ（NumPy、SciPy、Pillow、Numba）は同梱していません。それぞれのライセンス（BSD系、Pillow は MIT-CMU）に従ってください。
