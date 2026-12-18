"""Buzzing Blends clash finder carousel.
Usage: python3 build.py clash.json OUTDIR -> OUTDIR/ig/*.jpg (1080x1350) and OUTDIR/tiktok/*.jpg (1080x1920)
clash.json: {"event","date","venue","start":"17:00","end":"03:00","split":"22:00",
  "rooms":[{"name","sets":[["Artist","HH:MM","HH:MM"],...]}],
  "clashes":[{"time","title","names":[...]}], "prompt"}
"""
import os, sys, json
from PIL import Image, ImageDraw
spec_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'newreleases', 'build.py')
ns = {'__file__': spec_path}; exec(open(spec_path).read().split("cfg=json.load")[0], ns)
U, S, W, H, MX, MW = ns['U'], ns['S'], ns['W'], ns['H'], ns['MX'], ns['MW']
Y, K, C, G, L = ns['Y'], ns['K'], ns['C'], ns['G'], ns['L']
topbar, stripes, pill, wrap, fit = ns['topbar'], ns['stripes'], ns['pill'], ns['wrap'], ns['fit']
BLOCK = '#232320'; LINE = '#2f2f2c'


def mins(t, start):
    h, m = map(int, t.split(':')); v = h * 60 + m
    s = mins_abs(start)
    return v - s if v >= s else v + 1440 - s


def mins_abs(t):
    h, m = map(int, t.split(':')); return h * 60 + m


def grid(im, d, cfg, t0, t1, y0, y1, big):
    rooms = cfg['rooms']; ax = 74 if big else 64
    gx0 = MX - 30 + ax; gx1 = W - MX + 30; gap = 10
    cw = (gx1 - gx0 - gap * (len(rooms) - 1)) / len(rooms)
    # room headers
    hf = S(26 if big else 22, 700)
    for i, r in enumerate(rooms):
        x = gx0 + i * (cw + gap)
        d.rounded_rectangle((x, y0, x + cw, y0 + 44), 22, fill=Y)
        d.text((x + cw / 2, y0 + 22), r['name'].upper(), font=hf, fill=K, anchor='mm')
    gy0 = y0 + 60
    s0, s1 = mins(t0, cfg['start']), mins(t1, cfg['start'])
    ppm = (y1 - gy0) / (s1 - s0)
    Yp = lambda m: gy0 + (m - s0) * ppm
    # hour lines
    for m in range(s0, s1 + 1, 60):
        y = Yp(m); hh = (mins_abs(cfg['start']) + m) // 60 % 24
        d.line((gx0 - 6, y, gx1, y), fill=LINE, width=2)
        d.text((MX - 30, y), f"{hh:02d}:00", font=S(20 if big else 17, 600), fill=G, anchor='lm')
    for i, r in enumerate(rooms):
        x = gx0 + i * (cw + gap)
        for name, a, b in r['sets']:
            ma, mb = mins(a, cfg['start']), mins(b, cfg['start'])
            if mb <= s0 or ma >= s1: continue
            ca, cb = max(ma, s0), min(mb, s1)
            ya, yb = Yp(ca) + 3, Yp(cb) - 3
            d.rounded_rectangle((x, ya, x + cw, yb), 10, fill=BLOCK)
            d.rectangle((x, ya + 6, x + 5, yb - 6), fill=Y)
            pad = 14; tw = cw - pad - 10; bh = yb - ya
            tf = S(20 if big else 16, 600); th = (tf.size + 8)
            # name: biggest size that fits in <=3 lines and the block height
            sz = 34 if big else 26
            while sz > 15:
                f = U(sz); lines = wrap(d, name.upper(), f, tw)
                if all(d.textlength(l, font=f) <= tw for l in lines) and len(lines) * sz * 1.18 + th + 14 <= bh and len(lines) <= 3: break
                sz -= 1
            else:
                # sliver: one line, name only
                if bh >= 24:
                    f = fit(d, name.upper(), U, min(20, int(bh - 8)), tw, minsz=10)
                    d.text((x + pad, (ya + yb) / 2), name.upper(), font=f, fill=C, anchor='lm')
                continue
            yy = ya + 10
            for l in lines: d.text((x + pad, yy), l, font=f, fill=C); yy += sz * 1.18
            cut = (' ←' if ma < s0 else '') + (' →' if mb > s1 else '')
            d.text((x + pad, yy + 2), f"{a}–{b}{cut}", font=tf, fill=Y)


def header(d, cfg, title, sub):
    y = 150
    f = fit(d, title, U, 92, MW); d.text((MX, y), title, font=f, fill=C); y += f.size + 12
    d.text((MX, y), sub, font=fit(d, sub, lambda s: S(s, 600), 32, MW), fill=Y); y += 52
    return y


def grid_slide(cfg, t0, t1, title, sub, i, n, big):
    im = Image.new('RGB', (W, H), K); d = ImageDraw.Draw(im); topbar(im, d, f"{i}/{n}")
    y = header(d, cfg, title, sub)
    grid(im, d, cfg, t0, t1, y + 10, H - 150 - 30, big)
    stripes(d, H - 150)
    return im


def clash_slide(cfg, i, n):
    im = Image.new('RGB', (W, H), K); d = ImageDraw.Draw(im); topbar(im, d, f"{i}/{n}")
    y = 150
    f = fit(d, 'BIGGEST CLASHES', U, 76, MW); d.text((MX, y), 'BIGGEST CLASHES', font=f, fill=Y); y += f.size + 34
    for c in cfg['clashes']:
        x, _ = pill(d, MX, y, c['time'], filled=True, sz=26)
        d.text((x + 6, y + 28), c['title'], font=fit(d, c['title'], lambda s: S(s, 700), 30, W - MX - x - 6), fill=C, anchor='lm')
        y += 70
        nf = S(28, 600)
        for k, (nm, room) in enumerate(c['names']):
            d.text((MX + 4, y), nm, font=nf, fill=C)
            d.text((W - MX, y), room, font=S(24, 500), fill=G, anchor='ra')
            y += 39
        y += 22
    p = cfg['prompt']; pf = S(32, 700)
    lines = wrap(d, p, pf, MW - 48); bh = 30 + len(lines) * 46 + 14
    by = max(y + 4, H - 150 - 30 - bh)
    d.rounded_rectangle((MX, by, W - MX, by + bh), 20, outline=Y, width=3)
    for k, l in enumerate(lines): d.text((MX + 24, by + 22 + k * 46), l, font=pf, fill=Y)
    stripes(d, H - 150, swipe=False)
    return im


def main():
    cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
    os.makedirs(f'{out}/ig', exist_ok=True); os.makedirs(f'{out}/tiktok', exist_ok=True)
    n = 4; sub = f"{cfg['event']} · {cfg['date']}"
    slides = [
        ('1-clashfinder', grid_slide(cfg, cfg['start'], cfg['end'], 'CLASH FINDER', sub, 1, n, False)),
        ('2-early', grid_slide(cfg, cfg['start'], cfg['split'], f"{cfg['start']}–{cfg['split']}", sub, 2, n, True)),
        ('3-late', grid_slide(cfg, cfg['split'], cfg['end'], f"{cfg['split']}–{cfg['end']}", sub, 3, n, True)),
        ('4-clashes', clash_slide(cfg, 4, n)),
    ]
    for name, im in slides:
        im.save(f'{out}/ig/{name}.jpg', quality=94)
        c = Image.new('RGB', (1080, 1920), K); c.paste(im, (0, 285)); c.save(f'{out}/tiktok/{name}.jpg', quality=94)
    print('built', len(slides))


if __name__ == '__main__':
    main()
