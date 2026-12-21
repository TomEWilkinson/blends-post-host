"""Buzzing Blends 'This weekend' carousel builder.
Usage: python3 build.py weekend.json OUTDIR  -> OUTDIR/ig/*.jpg (1080x1350) and OUTDIR/tiktok/*.jpg (1080x1920)
See weekend-2026-12-17.json in the repo for the data format.
"""
import os, sys, json
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'newreleases'))
import importlib.util
REEL = '--reel' in sys.argv  # video version: no SWIPE pill or page counter
if REEL: sys.argv.remove('--reel')
spec = importlib.util.spec_from_file_location('nr', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'newreleases', 'build.py'))
src = open(spec.origin).read().split("cfg=json.load")[0]
ns = {'__file__': spec.origin}; exec(src, ns); ns['REEL'] = False  # keep the new-releases header text out
U, S, W, H, MX, MW = ns['U'], ns['S'], ns['W'], ns['H'], ns['MX'], ns['MW']
Y, K, C, G, L = ns['Y'], ns['K'], ns['C'], ns['G'], ns['L']
topbar, stripes, pill, wrap, fit = ns['topbar'], ns['stripes'], ns['pill'], ns['wrap'], ns['fit']
if REEL:
    _tb, _st = topbar, stripes
    topbar = lambda im, d, t: _tb(im, d, '')
    stripes = lambda d, y, swipe=True: _st(d, y, swipe=False)


def gpill(d, x_right, y, text, sz=20):
    f = S(sz); w = d.textlength(text, font=f) + 28
    d.rounded_rectangle((x_right - w, y, x_right, y + sz + 16), (sz + 16) / 2, outline=Y, width=2)
    d.text((x_right - 14, y + (sz + 16) / 2), text, font=f, fill=Y, anchor='rm')
    return w


def cover(cfg, n):
    im = Image.new('RGB', (W, H), K); d = ImageDraw.Draw(im); topbar(im, d, f"1/{n}")
    y = 150
    t = cfg.get('title', 'THIS WEEKEND')
    f = fit(d, t, U, 110, MW); d.text((MX, y), t, font=f, fill=C); y += f.size + 8
    rf = fit(d, cfg['range'], U, 44, MW); d.text((MX, y), cfg['range'], font=rf, fill=Y); y += 80
    for day in cfg['days']:
        d.text((MX, y), day['label'].upper(), font=S(26, 700), fill=G); y += 38
        for e in day['picks']:
            h = 62
            if e.get('here'):
                d.rounded_rectangle((MX - 16, y - 8, W - MX + 16, y + h + 2), 14, fill=Y)
                tc, vc = K, K
            else:
                tc, vc = C, G
            gw = gpill(d, W - MX, y + 4, e['genre'].upper()) if not e.get('here') else 0
            if e.get('here'):
                t = "WE'LL BE HERE"; tf = S(20, 700); tw = d.textlength(t, font=tf) + 26
                d.rounded_rectangle((W - MX - tw, y + 4, W - MX, y + 40), 18, fill=K)
                d.text((W - MX - tw / 2, y + 22), t, font=tf, fill=Y, anchor='mm'); gw = tw
            tmax = MW - gw - 20
            d.text((MX, y), e['name'], font=fit(d, e['name'], lambda s: S(s, 700), 30, tmax), fill=tc)
            d.text((MX, y + 34), e['venue'], font=fit(d, e['venue'], lambda s: S(s, 500), 22, tmax), fill=vc)
            y += h + 12
        y += 8
    if cfg.get('note'):
        d.text((MX, y + 4), cfg['note'], font=fit(d, cfg['note'], lambda s: S(s, 500), 26, MW), fill=G)
    stripes(d, H - 150)
    return im


def headliner(e, i, n):
    im = Image.new('RGB', (W, H), K); d = ImageDraw.Draw(im); topbar(im, d, f"{i}/{n}")
    y = 160
    x, _ = pill(d, MX, y, e['date'].upper(), filled=True, sz=28)
    if e.get('here'):
        pill(d, x, y, "WE'LL BE HERE", filled=False, sz=28)
    y += 90
    sz = 104
    while sz > 50:
        f = U(sz); lines = wrap(d, e['title'].upper(), f, MW)
        if all(d.textlength(l, font=f) <= MW for l in lines) and len(lines) * sz * 1.08 <= 330: break
        sz -= 2
    for l in lines: d.text((MX, y), l, font=f, fill=C); y += int(sz * 1.08)
    y += 14
    if e.get('event'):
        d.text((MX, y), e['event'], font=fit(d, e['event'], lambda s: S(s, 700), 40, MW), fill=Y); y += 58
    for row in e.get('rows', []):
        lab, val = row
        lf = S(26, 700); d.text((MX, y), lab.upper(), font=lf, fill=Y)
        vf = S(30, 500); lines = wrap(d, val, vf, MW - 190)
        for k, l in enumerate(lines): d.text((MX + 190, y - 2 + k * 40), l, font=vf, fill=C)
        y += max(1, len(lines)) * 40 + 10
    if e.get('support'):
        for l in wrap(d, e['support'], S(32, 500), MW): d.text((MX, y), l, font=S(32, 500), fill=L); y += 44
    if e.get('extra'):
        y += 16; bx = e['extra']; f1 = S(26, 700); f2 = S(28, 500)
        lines = wrap(d, bx['text'], f2, MW - 48)
        bh = 30 + 40 + len(lines) * 38 + 20
        d.rounded_rectangle((MX, y, W - MX, y + bh), 18, outline=Y, width=3)
        d.text((MX + 24, y + 22), bx['label'].upper(), font=f1, fill=Y)
        for k, l in enumerate(lines): d.text((MX + 24, y + 66 + k * 38), l, font=f2, fill=C)
        y += bh
    py = H - 150 - 50 - 58
    d.text((MX, py - 56), e['venue'], font=fit(d, e['venue'], lambda s: S(s, 700), 36, MW), fill=C)
    x = MX
    for t in e['pills']:
        x, _ = pill(d, x, py, t.upper(), filled=False, sz=24)
    stripes(d, H - 150)
    return im


def listing(title, items, i, n, last=False, cfg_big=3):
    im = Image.new('RGB', (W, H), K); d = ImageDraw.Draw(im); topbar(im, d, f"{i}/{n}")
    y = 160
    f = fit(d, title.upper(), U, 84, MW); d.text((MX, y), title.upper(), font=f, fill=Y); y += f.size + 40
    big = len(items) <= cfg_big
    for e in items:
        d.text((MX, y), e['when'].upper(), font=S(24, 700), fill=G)
        gpill(d, W - MX, y - 4, e['genre'].upper(), sz=20)
        y += 36
        nf = fit(d, e['name'], lambda s: U(s), 44 if big else 32, MW)
        for l in wrap(d, e['name'], nf, MW)[:2]: d.text((MX, y), l, font=nf, fill=C); y += nf.size + 10
        d.text((MX, y), e['venue'], font=S(28 if big else 24, 600), fill=Y); y += 38 if big else 32
        if big and e.get('note'):
            for l in wrap(d, e['note'], S(28, 500), MW): d.text((MX, y), l, font=S(28, 500), fill=L); y += 38
        y += 34 if big else 18
    stripes(d, H - 150, swipe=not last)
    return im


def main():
    cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
    os.makedirs(f'{out}/ig', exist_ok=True); os.makedirs(f'{out}/tiktok', exist_ok=True)
    n = 1 + len(cfg['headliners']) + 2
    slides = [('1-cover', cover(cfg, n))]
    for k, e in enumerate(cfg['headliners']):
        slides.append((f'{k + 2}-headliner', headliner(e, k + 2, n)))
    slides.append((f'{n - 1}-underground', listing('Underground picks', cfg['underground'], n - 1, n, cfg_big=cfg.get('big_max', 3))))
    slides.append((f'{n}-also-on', listing('Also on', cfg['also'], n, n, last=True)))
    for name, im in slides:
        im.save(f'{out}/ig/{name}.jpg', quality=94)
        c = Image.new('RGB', (1080, 1920), K); c.paste(im, (0, 200)); c.save(f'{out}/tiktok/{name}.jpg', quality=94)
    print('built', len(slides))


if __name__ == '__main__':
    main()
