"""Buzzing Blends reel builder (v2: hook-first).

The video opens straight on the footage with a short hook line on screen.
The branded cover is frame 0 only (1/30 s, not noticeable in playback) so it is
the grid thumbnail (Buffer: thumbnailOffset 0). Instagram ignores end-of-video
thumbnail offsets, so --coverlast is not recommended.

Usage:
  python3 reel.py --src clip.mov --start 12.8 --dur 8.2 --still 18.6 \
    --hook "Rodigan reloading this at Hit & Run" \
    --title "DAVID RODIGAN" --venue "DEPOT MAYFIELD" \
    --line "20 Years of Hit & Run · 10 December 2026" \
    --track "JAEL & Sister Nancy – Nancy Junglist" --out outdir [--smooth]

Outputs outdir/reel.mp4, outdir/cover.jpg, outdir/hook.png and prints the
thumbnail offset in ms.
"""
import argparse, io, os, subprocess, json
import numpy as np, cairosvg
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, '..', 'newreleases', 'fonts')
LOGO = os.path.join(HERE, '..', 'newreleases', 'logo.svg')
Y = '#F7C300'; K = '#111111'; C = '#F4F1EA'; L = '#D3D1C7'
W, H = 1080, 1920


def U(sz):
    f = ImageFont.truetype(os.path.join(FONTS, 'Unbounded.ttf'), sz); f.set_variation_by_axes([800]); return f


def S(sz, w=600):
    f = ImageFont.truetype(os.path.join(FONTS, 'SpaceGrotesk.ttf'), sz); f.set_variation_by_axes([w]); return f


def logo(w):
    svg = open(LOGO).read().replace('<rect width="600" height="600" fill="#111111"/>', '').replace(
        'width="600" height="600" viewBox="0 0 600 600"', 'width="440" height="300" viewBox="80 140 440 300"')
    h = round(w * 300 / 440)
    return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=svg.encode(), output_width=w, output_height=h))).convert('RGBA')


def wrap(d, text, f, maxw):
    out, cur = [], ''
    for w in text.split():
        n = (cur + ' ' + w).strip()
        if d.textlength(n, font=f) <= maxw: cur = n
        else:
            if cur: out.append(cur)
            cur = w
    out.append(cur); return out


def grade(im):
    """Cover-only grade: crushed blacks, +contrast, +colour, no sharpening."""
    a = np.asarray(im.convert('RGB')).astype(float) / 255
    a = np.clip((a - 0.06) / 0.94, 0, 1) ** 1.12
    im = Image.fromarray((a * 255).astype('uint8'))
    im = ImageEnhance.Contrast(im).enhance(1.18)
    return ImageEnhance.Color(im).enhance(1.35)


def pill(im, y=1546):
    d = ImageDraw.Draw(im); lg = logo(84)
    tw = d.textlength('BUZZING BLENDS', font=U(30))
    d.rounded_rectangle((60, y, 60 + 28 + lg.width + 18 + tw + 34, y + 84), 42, fill=K)
    im.paste(lg, (88, y + 14 - 14), lg)
    d.text((88 + lg.width + 18, y + 42), 'BUZZING BLENDS', font=U(30), fill=C, anchor='lm')


def cover(still, title, venue, line, track, out, nograde=False):
    g = (lambda x: x.convert('RGB')) if nograde else grade
    im = g(Image.open(still)).resize((W, H), Image.LANCZOS) if Image.open(still).size != (W, H) else g(Image.open(still))
    d = ImageDraw.Draw(im)
    x0, y0, pad, mw = 60, 220, 40, W - 120 - 80
    tf = U(78)
    while d.textlength(title, font=tf) > mw and tf.size > 40: tf = U(tf.size - 2)
    rows = [(title, tf, C, tf.size + 20), (venue.upper(), S(40, 700), Y, 54)]
    for t in [line, 'Track ID: ' + track]:
        for ln in wrap(d, t, S(34, 500), mw): rows.append((ln, S(34, 500), C, 46))
    h = sum(r[3] for r in rows) + 2 * pad
    d.rounded_rectangle((x0, y0, W - x0, y0 + h), 18, fill=K)
    y = y0 + pad
    for t, f, col, adv in rows:
        d.text((x0 + pad, y), t, font=f, fill=col); y += adv
    pill(im)
    im.convert('RGB').save(out, quality=94)


def hook_png(text, out):
    """Hook line in a yellow box, upper third (clear of IG top bar and caption area)."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = U(58); maxw = W - 2 * 90 - 2 * 34
    lines = wrap(d, text.upper(), f, maxw)
    while (len(lines) > 3 or any(d.textlength(l, font=f) > maxw for l in lines)) and f.size > 34:
        f = U(f.size - 2); lines = wrap(d, text.upper(), f, maxw)
    lh = int(f.size * 1.22); bh = lh * len(lines) + 2 * 26
    bw = max(d.textlength(l, font=f) for l in lines) + 2 * 34
    x0 = (W - bw) / 2; y0 = 330
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 20, fill=Y)
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + 26 + i * lh + lh / 2), l, font=f, fill=K, anchor='mm')
    im.save(out)


def main():
    ap = argparse.ArgumentParser()
    for a in ['src', 'hook', 'title', 'venue', 'line', 'track', 'out']: ap.add_argument('--' + a, required=True)
    ap.add_argument('--start', type=float, default=0); ap.add_argument('--dur', type=float, required=True)
    ap.add_argument('--still', type=float, required=True, help='time (s) in src of the cover frame')
    ap.add_argument('--hookdur', type=float, default=0, help='seconds the hook stays on screen (0 = whole clip)')
    ap.add_argument('--nograde', action='store_true', help='keep the cover still\'s original colours (no contrast/colour boost)')
    ap.add_argument('--stillimg', default=None, help='use this image file as the cover still (e.g. a cleaned-up frame)')
    ap.add_argument('--coversrc', default=None, help='take the cover still from this clip instead of --src')
    ap.add_argument('--coverlast', action='store_true', help='put the cover at the end instead of frame 0 (Instagram ignores end thumbnails)')
    ap.add_argument('--smooth', action='store_true', help='light denoise for crunchy phone footage')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    still = os.path.join(a.out, 'still.png'); cov = os.path.join(a.out, 'cover.jpg'); hk = os.path.join(a.out, 'hook.png')
    if a.stillimg: Image.open(a.stillimg).convert('RGB').save(still)
    else: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a.still), '-i', a.coversrc or a.src, '-frames:v', '1', still], check=True)
    cover(still, a.title, a.venue, a.line, a.track, cov, a.nograde)
    hook_png(a.hook, hk)
    d = a.dur; hd = a.hookdur or d
    vf = 'scale=1080:1920:flags=bicubic:force_original_aspect_ratio=increase,crop=1080:1920' + (',hqdn3d=3:3:4:4' if a.smooth else '') + ',setsar=1,fps=30'
    fc = (f'[0:v]{vf}[b];[b][1:v]overlay=0:0:shortest=1:enable=\'lt(t,{hd:.2f})\',format=yuv420p[v];'
          f'[0:a]aresample=48000,loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st={d-0.4:.2f}:d=0.4[a];'
          f'[2:v]scale=1080:1920,setsar=1,format=yuv420p,fps=30[c];'
          + ('[c][3:a][v][a]concat=n=2:v=1:a=1[ov][oa]' if not a.coverlast else '[v][a][c][3:a]concat=n=2:v=1:a=1[ov][oa]'))
    out = os.path.join(a.out, 'reel.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a.start), '-t', f'{d:.2f}', '-i', a.src, '-loop', '1', '-i', hk,
                    '-loop', '1', '-framerate', '30', '-t', '0.0334', '-i', cov, '-f', 'lavfi', '-t', '0.0334', '-i', 'anullsrc=r=48000:cl=stereo',
                    '-filter_complex', fc, '-map', '[ov]', '-map', '[oa]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out], check=True)
    dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out]).decode())
    print(json.dumps({'reel': out, 'cover': cov, 'duration_s': round(dur, 3), 'thumbnailOffset_ms': int((dur - 0.02) * 1000) if a.coverlast else 0}))


if __name__ == '__main__':
    main()
