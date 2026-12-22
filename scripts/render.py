"""場面ファイル（scene(seed, Z) -> Sheet を定義した .py）を描く。

  下描きを並べて見る : python render.py scene.py --seeds 1-4
  全体と拡大を1枚で : python render.py scene.py --seeds 2 --z 1.4 --crop .5,0,1,.5 --crop 0,.6,.4,1
  明暗だけを確かめる : python render.py scene.py --seeds 2 --value   （5段階の明度の図を右に並べる）
  仕上げを書き出す   : python render.py scene.py --seeds 2 --out art.webp [--width 1600 --quality 82 --alpha --paper 255,248,234]
"""
import argparse
import importlib.util
import os
import subprocess
import sys
import time


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a = p.add_argument
    a('scene'); a('--seeds', default='1-4', help='例 1-4 / 2,5,7'); a('--z', type=float, help='倍率（下描き0.6 / 仕上げ1.5）'); a('--crop', action='append', default=[], help='左,上,右,下 を0〜1で。くり返し指定できる'); a('--value', action='store_true', help='明度を5段階にした図を添える'); a('--out', help='仕上げの出力先 .webp/.png')
    a('--width', type=int); a('--quality', type=int, default=82); a('--alpha', action='store_true'); a('--paper', help='紙の色 r,g,b'); a('--view', type=int, default=1100, help='確認画像の横幅'); a('--jobs', type=int); a('--_one', help=argparse.SUPPRESS); o = p.parse_args()
    seeds = [n for t in o.seeds.split(',') for n in (range(int(t.split('-')[0]), int(t.split('-')[-1]) + 1))]; paper = tuple(map(int, o.paper.split(','))) if o.paper else None; z = o.z or (1.5 if o.out else .6)
    here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.dirname(os.path.abspath(o.scene))]; stem = os.path.splitext(os.path.abspath(o.scene))[0]

    def draw(seed):
        sp = importlib.util.spec_from_file_location('scene_', o.scene); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m.scene(seed, z)
    look = lambda s: s.image(**(dict(paper=paper) if paper else getattr(s, 'preview', {})))

    def report(s, im):                                              # 描き上がりを数字で講評する
        import numpy as np
        for n, t in list(dict.fromkeys(s.hints))[:5]: print(f'  講評 {n}行目: {t}')
        a = np.asarray(im.convert('RGB').resize((240, max(1, 240 * im.height // im.width))), 'float32'); lo, hi = np.percentile(a @ (.30, .59, .11) / 2.55, (3, 97)); v = (np.ptp(a, axis=2) > 145).mean()
        if hi - lo < 35: print(f'  講評 明暗の幅が狭い（{lo:.0f}〜{hi:.0f}）。見せ場の隣に、いちばん暗い形を足す')
        if v > .25: print(f'  講評 鮮やかな色が画面の{v:.0%}を占める。広い面には補色か umber を1〜3割混ぜる')
    if o._one:                                                      # 子プロセス: 1枚だけ描く
        s = draw(int(o._one)); im = look(s); im.save(f'{stem}.{o._one}.tmp.png'); os.environ.get('CP_REPORT') and report(s, im); return
    t = time.time()
    from PIL import Image
    if os.path.exists(stem + '.view.jpg'): os.remove(stem + '.view.jpg')      # 失敗したときに古い画像を見ない
    crop = lambda im, b: (lambda q: im.crop((int(q[0] * im.width), int(q[1] * im.height), int(q[2] * im.width), int(q[3] * im.height))))([float(v) for v in b.split(',')])

    def five(im):                                                   # 目を細めて見た明暗
        from PIL import ImageFilter
        g = im.convert('L').filter(ImageFilter.GaussianBlur(im.width / 160)); return g.point(lambda v: min(4, v // 51) * 55 + 18).convert('RGB')

    def view(ims):                                                  # 確認画像を1枚にまとめる
        c = {1: 1, 2: 2, 4: 2}.get(len(ims), 3); w = o.view // c; h = max(w * i.height // i.width for i in ims); W = Image.new('RGB', (w * c, h * -(-len(ims) // c)), 'white')
        for i, im in enumerate(ims): W.paste(im.resize((w - 4, max(1, (w - 4) * im.height // im.width)), Image.LANCZOS), (i % c * w, i // c * h))
        W.save(stem + '.view.jpg', quality=88); print(f'{stem}.view.jpg {W.width}x{W.height} seeds={seeds} {time.time() - t:.0f}s')
    if o.out:
        try: s = draw(seeds[0])
        except Exception:
            if os.path.exists(o.out): print(f'失敗。{o.out} は前に描いた絵のまま', file=sys.stderr)
            raise
        s.save(o.out, o.width, o.quality, alpha=o.alpha, paper=paper); im = look(s); view([im] + [crop(im, b) for b in o.crop] + ([five(im)] if o.value else [])); report(s, im); return
    cpu = os.cpu_count() or 2; jobs = min(len(seeds), o.jobs or max(1, cpu // 2)); env = dict(dict(NUMBA_NUM_THREADS=str(max(1, cpu // jobs))), **os.environ); q = list(seeds); run = []; bad = []
    while q or run:                                                 # seed ごとに別プロセスで並列に描く
        while q and len(run) < jobs: s = q.pop(0); run.append((s, subprocess.Popen([sys.executable, os.path.abspath(__file__), o.scene, '--z', str(z), '--_one', str(s)] + (['--paper', o.paper] if o.paper else []), env=dict(env, CP_REPORT='1' if s == seeds[0] else ''), stderr=subprocess.PIPE, text=True)))
        for s, c in list(run):
            if c.poll() is not None: run.remove((s, c)); bad += [c.stderr.read()] if c.returncode else []
        time.sleep(.1)
    if bad: sys.exit('\n'.join(bad[0].strip().splitlines()[-6:]))   # 同じ誤りを何度も出さない
    ims = []
    for s in seeds: f = f'{stem}.{s}.tmp.png'; ims.append(Image.open(f).convert('RGB')); os.remove(f)
    view([crop(im, b) for im in ims for b in o.crop] if o.crop and len(seeds) > 1 else ims + [crop(ims[0], b) for b in o.crop] + ([five(i) for i in ims] if o.value else []))


if __name__ == '__main__': main()
