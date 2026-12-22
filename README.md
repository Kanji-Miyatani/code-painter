# code-painter

**画像生成AIを使わず、短いコードだけで絵を描く** Claude 用スキル。水彩画・油絵・木版画に対応します。

水と顔料が紙の上で乾く様子、筆の毛が絵の具を引きずる跡、版木の木目とずれを、画材ごとに計算します。だから、にじみも筆跡もぼかしも、描き込まなくても出てきます。画材別の見本10枚は、どれも20〜34行（1行は長め、2〜5KB）の Python です。

*An agent skill that paints watercolors, oil paintings and woodblock prints with short Python scenes (the ten samples by medium are 20–34 longish lines, 2–5 KB each). No image-generation model, no stock assets: small simulations of pigment in water, bristles dragging wet paint, and carved blocks on washi do the work.*

## 頼み方と出力例

ふつうの言葉で頼むだけです。下の5枚は、このスキルを持たせたエージェントに、依頼文と保存場所などの作業条件だけを渡して描かせたものです。

| | |
|---|---|
| ![雨の太鼓橋](examples/gallery/woodblock_bridge.webp) | ![朝顔](examples/gallery/watercolor_morning_glory.webp) |
| 「雨の日の太鼓橋と傘をさした人の、浮世絵風の多色摺り木版画」<br>[コード 72行](examples/gallery/woodblock_bridge.py) | 「朝顔の水彩画を描いて。サイトの背景に使うので、文字を載せる余白もほしい」<br>[コード 55行](examples/gallery/watercolor_morning_glory.py) |

| | | |
|---|---|---|
| ![ひまわり](examples/gallery/oil_sunflowers.webp) | ![五重塔](examples/gallery/woodblock_pagoda.webp) | ![洋梨](examples/gallery/oil_pears.webp) |
| 「青い花瓶に生けたひまわり3輪の油絵」<br>[コード 61行](examples/gallery/oil_sunflowers.py) | 「雪の日の五重塔を、浮世絵風の木版画で描いて」<br>[コード 117行](examples/gallery/woodblock_pagoda.py) | 「窓辺に置いた洋梨3つの油絵を描いて」<br>[コード 31行](examples/gallery/oil_pears.py) |

エージェントが書いたコードには手を加えず、画像だけを最新版で描き直しています。依頼文では大きさと形式（WebP）も指定しました。出来は毎回同じではありません。朝顔・洋梨・五重塔は、スキルを直しながら2〜3回描かせた最後の1枚です。

ここから下は、画材ごとの見本です。スキルは、題材の近い1つを読んで参考にします。

## 水彩

| | |
|---|---|
| ![丘の家](examples/watercolor_farmhouse.webp) | ![桜の枝](examples/watercolor_cherry_branch.webp) |
| [`watercolor_farmhouse.py`](examples/watercolor_farmhouse.py) | [`watercolor_cherry_branch.py`](examples/watercolor_cherry_branch.py) |
| ![朝もやの湖](examples/watercolor_mountains.webp) | ![金魚](examples/watercolor_goldfish.webp) |
| [`watercolor_mountains.py`](examples/watercolor_mountains.py) | [`watercolor_goldfish.py`](examples/watercolor_goldfish.py) |
| ![柿](examples/watercolor_persimmons.webp) | ![満開の木](examples/watercolor_cherry_tree.webp) |
| [`watercolor_persimmons.py`](examples/watercolor_persimmons.py) | [`watercolor_cherry_tree.py`](examples/watercolor_cherry_tree.py) |

## 油絵

| | |
|---|---|
| ![レモンと青い壺](examples/oil_lemons.webp) | ![夕方の海](examples/oil_sea.webp) |
| [`oil_lemons.py`](examples/oil_lemons.py) | [`oil_sea.py`](examples/oil_sea.py) |

## 木版画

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
python scripts/render.py examples/oil_lemons.py --seeds 2 --value                    # 5段階の明暗の図を添える
python scripts/render.py examples/oil_lemons.py --seeds 2 --out art.webp --width 1600 # 仕上げ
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

形を作る関数と絵の具の名前は、3つの画材で共通です。

## ふつうの「○○風」と違うところ

「水彩風に」「油絵風に」と頼むと、たいていは図形にぼかしとノイズをかけたコードになります。ここでは次のように作っています。

**共通**
1. **輪郭だけから丸みの陰を作る** — 立体を定義せずに、果物や石へ量感を付ける
2. **曲がった形にも座標を敷く** — 魚の胴や尾に沿った座標を作り、鱗やひれの筋を1本の式で描く
3. **花を立体で組んで投影する** — 横向きもつぼみも同じ関数から出て、同じ形が並ばない
4. **倍率を変えても構図が変わらない乱数** — 小さい下描きで選んだ番号が、そのまま仕上げになる
5. **目を細めて見る代わりの明暗図** — 色に惑わされず、5段階の明暗だけで構図の強さを確かめる

**水彩**

6. **質感を描かず、乾かす** — 水の広がりと蒸発を計算し、縁の線やにじみを結果として出す
7. **絵の具ごとに別々に運び、「光を吸う量」で足す** — 茶と青が乾く間に分かれ、何層重ねても紙の光が透ける
8. **番号画像で、何百枚の花びらを1回で塗る** — 1pxほどの紙の白が水をせき止め、1枚ずつ別々に乾く
9. **乾く前に別の色を差す** — 差す時機と濃さで、広がり方が変わる

**油絵**

10. **色の合っていない所にだけ、細い筆を入れる** — 描き込む所と省く所の差が、指示しなくても出る
11. **毛ごとに色を持つ筆** — 進むほどかすれ、濡れた下の色を拾って筋になる
12. **厚みを別に持ち、最後に光を当てる** — 明るい所ほど厚く、暗い所ほど薄い

**木版**

13. **1回の塗りを、版木1枚として扱う** — 木目とずれが版ごとに食い違い、刷り物らしくなる
14. **墨線を形から起こす** — 塗りと線が必ず合い、太さは筆のように変わる
15. **明暗を彫り跡の幅に変える** — 座標を変えるだけで、月の輪にも羽にも木の幹にもなる

理由と詳しい仕組みは [`references/techniques.md`](references/techniques.md)、見た目の不具合と直し方は [`references/troubleshooting.md`](references/troubleshooting.md) にあります。

## トークンはどれだけ減るか

水彩で、同じ依頼（金魚2匹、1200×800のWebP）を、同じモデルの別々のエージェントに、スキルなしとありで1回ずつ描かせた結果です。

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
- 題材1つ、各1回だけの計測で、ばらつきは調べていません。計測したのは公開前の版（水彩だけの頃）です。その後の変更を含めた計測と、油絵・木版での計測はしていません。金魚の見本は渡さずに計測しました。

## 苦手なこと

- 人の顔や手、文字、正確な製品図。形の誤りがそのまま目立つ
- 写真のような描写
- 銅版画・リトグラフ・シルクスクリーン。版画は木版とリノカットだけに対応

## 開発

```bash
pip install -r requirements.txt pytest
python -m pytest tests -q
```

絵の具は `scripts/` の各画材ファイルの `PIGMENTS`、形は `scripts/shapes.py`、形を作る道具は `scripts/sheet.py`。見た目が変わる変更には、`examples/` の描き直しを添えてください。

## ライセンス

[MIT License](LICENSE)。見本の画像とコードも含みます。商用でも、著作権表示と許諾文を残せば、利用・改変・再配布ができます。

- 描いた絵の使い道に、このリポジトリからの制限はありません。
- 使っているライブラリ（NumPy、SciPy、Pillow、Numba）は同梱していません。それぞれのライセンス（BSD系、Pillow は MIT-CMU）に従ってください。
