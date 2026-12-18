"""Buzzing Blends clash finder carousel (Nov 2026 house format: rooms as rows, time left to right).
Usage: python3 build.py clash.json OUTDIR -> OUTDIR/ig/*.jpg (1080x1350) and OUTDIR/tiktok/*.jpg (1080x1920)
clash.json: {"event","date","venue","doors","credit":"@whp_mcr",
  "rooms":[{"name","sets":[["Artist","HH:MM","HH:MM"],...]}],
  "pages":[{"label":"EARLY","from":"17:00","to":"20:00"},...],   # max 4 hours per page
  "clashes":[{"time","names":[...]}]}
"""
import os, sys, json
from PIL import Image, ImageDraw
spec_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'newreleases', 'build.py')
ns = {'__file__': spec_path}; exec(open(spec_path).read().split("cfg=json.load")[0], ns)
U, S, W, H, MX, MW = ns['U'], ns['S'], ns['W'], ns['H'], ns['MX'], ns['MW']
Y, K, C, G, L = ns['Y'], ns['K'], ns['C'], ns['G'], ns['L']
wrap, fit, logo = ns['wrap'], ns['fit'], ns['logo']
BLOCK = '#2c2c29'; EDGE = '#3c3c38'; SHADE = '#1b1b19'
BAR_H = 150; GX = 225; COLW = 205; ROW0 = 262; ROWH = 225; ROWGAP = 0


def m(t):
    h, mm = map(int, t.split(':')); v = h * 60 + mm
    return v + 1440 if h < 12 else v  # times after midnight sort after the evening


def bar(im, d, title, counter):
    d.rectangle((0, 0, W, BAR_H), fill=Y)
    f = fit(d, title, U, 60, W - 2 * MX - 120)
    d.text((MX, BAR_H / 2 + 4), title, font=f, fill=K, anchor='lm')
    d.text((W - 44, BAR_H / 2 + 4), counter, font=S(30, 700), fill=K, anchor='rm')


def footer(im, d, cfg, note):
    y = 1222
    if note: d.text((MX, y), note, font=S(25, 600), fill=Y, anchor='lm')
    d.text((MX, y + 50), f"Set times via {cfg['credit']}", font=S(25, 500), fill=G, anchor='lm')
    t = '@buzzingblends'; f = S(29, 700); tw = d.textlength(t, font=f)
    d.text((W - 44, y + 50), t, font=f, fill=C, anchor='rm')
    lg = logo(66); im.paste(lg, (int(W - 44 - tw - 16 - 66), int(y + 50 - lg.height / 2)), lg)


def grid_slide(cfg, page, i, n):
    im = Image.new('RGB', (W, H), K); d = ImageDraw.Draw(im)
    bar(im, d, f"CLASH FINDER · {page['label']}", f"{i}/{n}")
    t0, t1 = m(page['from']), m(page['to'])
    # each page stretches its own time range across the full grid width (pages can start off the hour)
    ppm = (W - 35 - GX) / (t1 - t0); X = lambda t: GX + (t - t0) * ppm
    rows = cfg['rooms']; gy1 = ROW0 + len(rows) * ROWH
    # alternating hour shading + time labels (page start, then each full hour)
    marks = [t0] + [h for h in range((t0 // 60 + 1) * 60, t1, 60)]
    for k, t in enumerate(marks):
        x, xe = X(t), X(marks[k + 1] if k + 1 < len(marks) else t1)
        if k % 2 == 0: d.rectangle((x, ROW0 - 8, xe, gy1 + 4), fill=SHADE)
        d.text((x + 10, ROW0 - 30), f"{t // 60 % 24:02d}:{t % 60:02d}", font=S(28, 700), fill=Y, anchor='lm')
    cont_in = cont_out = False
    for r, room in enumerate(rows):
        y0 = ROW0 + r * ROWH
        d.text((40, y0 + ROWH / 2), room['name'].upper(), font=S(26, 700), fill=C, anchor='lm')
        for name, a, b in room['sets']:
            ma, mb = m(a), m(b)
            if mb <= t0 or ma >= t1: continue
            cin, cout = ma < t0, mb > t1
            cont_in |= cin; cont_out |= cout
            xa = X(max(ma, t0)) + 4; xb = X(min(mb, t1)) - 4
            ya, yb = y0 + 6, y0 + ROWH - 6
            cut = cin or cout
            d.rounded_rectangle((xa, ya, xb, yb), 10, fill=BLOCK, outline=Y if cut else EDGE, width=3 if cut else 2)
            if xb - xa < 110:  # narrow stub: vertical label
                lbl = f"{name.upper()}  " + (f"→ {a}" if cout else f"← {b}")
                sz = 24
                while sz > 12 and d.textlength(lbl, font=S(sz, 700)) > ROWH - 40: sz -= 1
                f = S(sz, 700); tl = int(d.textlength(lbl, font=f)) + 4
                t = Image.new('RGBA', (tl, sz + 10), (0, 0, 0, 0)); ImageDraw.Draw(t).text((0, 2), lbl, font=f, fill=C)
                t = t.rotate(90, expand=True)
                im.paste(t, (int((xa + xb) / 2 - t.width / 2), int(yb - 18 - t.height)), t)
                continue
            tw = xb - xa - 22; x = xa + 11
            ttxt = ('← ' if cin else '') + f"{a}–{b}" + (' →' if cout else '')
            tf = S(22, 600)
            tl = [ttxt] if d.textlength(ttxt, font=tf) <= tw else [(('← ' if cin else '') + f"{a}–").strip(), f"{b}" + (' →' if cout else '')]
            yy = ya + 14
            for l in tl: d.text((x, yy), l, font=fit(d, l, lambda s: S(s, 600), 22, tw, 14), fill=Y); yy += 30
            yy += 6
            sz = 27
            while sz > 15:
                f = S(sz, 700); lines = wrap(d, name.upper(), f, tw)
                if all(d.textlength(l, font=f) <= tw for l in lines) and yy - ya + len(lines) * sz * 1.25 <= ROWH - 20: break
                sz -= 1
            for l in lines: d.text((x, yy), l, font=f, fill=C); yy += sz * 1.25
    note = ('← continued   ' if cont_in else '') + ('→ continues on the next slide' if cont_out else '')
    if cont_in and not cont_out: note = '← continued from the previous slide'
    footer(im, d, cfg, note)
    return im


def cover(cfg, n):
    im = Image.new('RGB', (W, H), K); d = ImageDraw.Draw(im)
    lg = logo(80); im.paste(lg, (MX, 70), lg)
    d.text((MX + 98, 70 + 28), 'BUZZING BLENDS', font=U(30), fill=C, anchor='lm')
    d.text((W - MX, 70 + 28), 'MCR · 0161', font=S(30, 700), fill=G, anchor='rm')
    y = 270
    for word, col in (('CLASH', C), ('FINDER', Y)):
        f = U(172); d.text((MX - 6, y), word, font=f, fill=col); y += 174
    y += 32
    t = cfg['event'].upper()
    f = fit(d, t, U, 50, MW); d.text((MX, y), t, font=f, fill=C); y += f.size + 26
    sub = f"{cfg['date_long']} · {cfg['venue']}".upper()
    f = fit(d, sub, lambda s: S(s, 700), 34, MW); d.text((MX, y), sub, font=f, fill=G); y += 70
    nsets = sum(len(r['sets']) for r in cfg['rooms'])
    d.text((MX, y), f"{len(cfg['rooms'])} rooms · {nsets} sets · plan your night", font=S(38, 500), fill=L)
    sy = H - 190; sh = 190
    d.rectangle((0, sy, W, H), fill=Y); bh = 20; gap = (sh - 3 * bh) / 4
    for i in range(3):
        yy = sy + gap + i * (bh + gap); d.rectangle((0, yy, W, yy + bh), fill=K)
    cy = sy + sh / 2
    d.rounded_rectangle((W - MX - 280, cy - 48, W - MX + 10, cy + 48), 48, fill=K)
    d.text((W - MX - 135, cy), 'SWIPE →', font=U(36), fill=Y, anchor='mm')
    return im


def main():
    cfg = json.load(open(sys.argv[1])); out = sys.argv[2]
    os.makedirs(f'{out}/ig', exist_ok=True); os.makedirs(f'{out}/tiktok', exist_ok=True)
    for f in os.listdir(f'{out}/ig'): os.remove(f'{out}/ig/{f}')
    for f in os.listdir(f'{out}/tiktok'): os.remove(f'{out}/tiktok/{f}')
    n = 1 + len(cfg['pages'])
    slides = [('1-cover', cover(cfg, n))]
    for k, p in enumerate(cfg['pages']):
        slides.append((f"{k + 2}-{p['label'].lower()}", grid_slide(cfg, p, k + 2, n)))
    for name, im in slides:
        im.save(f'{out}/ig/{name}.jpg', quality=94)
        c = Image.new('RGB', (1080, 1920), K); c.paste(im, (0, 285)); c.save(f'{out}/tiktok/{name}.jpg', quality=94)
    print('built', len(slides))


if __name__ == '__main__':
    main()
