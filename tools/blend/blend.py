#!/usr/bin/env python3
"""Buzzing Blends 'Album x Album' blend video.

Layout (1080x1920):
  top     : album art A  x  album art B, titles, BPM/key chips
  middle  : rekordbox scrolling waveforms (cropped from the screen recording)
  bottom  : overhead deck footage (synced to the screen-recording audio)
Audio comes from the screen recording (clean master out) by default; set "audio": "deck" to use the
phone's own mic instead (sounds like the room, and is naturally in sync with the deck footage).

Usage: python3 blend.py spec.json
spec = {
  "deck": "IMG_0201.MOV", "deck_crop": [x, y, w, h], "deck_offset": 3.05,   # deck time = screen time + offset
  "screen": "2026-11-14_18-48-59.mov", "wave_crop": [928, 628, 1600, 280],
  "start": 10, "dur": 30,
  "a": {"title": "...", "artist": "...", "art": "art_a.jpg", "bpm": "130", "key": "11A"},
  "b": {...},
  "out": "blend.mp4"
}
"deck_transpose": 2 rotates a sideways deck clip 90 degrees anticlockwise first (1 = clockwise); a string is used
as a raw ffmpeg filter instead, e.g. "hflip,vflip" to turn a clip filmed from behind the decks the right way up.
deck_crop is in the deck video's displayed (rotated) pixels and should have the 1080:950 aspect.

v2 layout ("layout": "v2", Jan 2027): clip length set per blend (no fixed rule: a short cut around the
transition for some, the whole mix when the build-up is the hook, as Tom decided 1 Jan 2027), hook text in a white box
up top, small art chips instead of big album art, thin waveform strip, decks as the main picture.
Extra keys: "hook": "Rate this blend 1-10 👇" (emoji are dropped: the font has none).
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'reel'))
from reel import U, S, logo, wrap, Y, K, C, L, W, H  # noqa: E402

ART_Y, ART = 150, 400
WAVE_Y, WAVE_H = 760, 196
DECK_Y, DECK_H = 970, 950


def overlay(a, b, out):
    im = Image.new('RGBA', (W, H), K)
    d = ImageDraw.Draw(im)
    # transparent windows for waveform + deck
    im.paste((0, 0, 0, 0), (0, WAVE_Y, W, WAVE_Y + WAVE_H))
    im.paste((0, 0, 0, 0), (0, DECK_Y, W, H))
    xs = (60, W - 60 - ART)
    for x, t in zip(xs, (a, b)):
        art = Image.open(t['art']).convert('RGB').resize((ART, ART), Image.LANCZOS)
        m = Image.new('L', (ART, ART), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, ART, ART), 22, fill=255)
        im.paste(art, (x, ART_Y), m)
        y = ART_Y + ART + 26
        for ln in wrap(d, t['title'], U(30), ART)[:2]:
            d.text((x, y), ln, font=U(30), fill=C); y += 40
        d.text((x, y + 4), t['artist'], font=S(26), fill=L); y += 46
        chip = f"{t['bpm']} BPM · {t['key']}"
        cw = d.textlength(chip, font=S(24, 700)) + 32
        d.rounded_rectangle((x, y + 6, x + cw, y + 48), 21, outline=Y, width=2)
        d.text((x + 16, y + 27), chip, font=S(24, 700), fill=Y, anchor='lm')
    # the big x
    d.text((W // 2, ART_Y + ART // 2), '×', font=U(120), fill=Y, anchor='mm')
    # logo pill over the deck footage
    lg = logo(64); tw = d.textlength('BUZZING BLENDS', font=U(24))
    px, py = 40, DECK_Y + 28
    d.rounded_rectangle((px, py, px + 22 + lg.width + 14 + tw + 28, py + 64), 32, fill=K)
    im.paste(lg, (px + 22, py + 1), lg)
    d.text((px + 22 + lg.width + 14, py + 32), 'BUZZING BLENDS', font=U(24), fill=C, anchor='lm')
    im.save(out)


V2 = dict(WAVE_Y=560, WAVE_H=130, DECK_Y=720)


def overlay_v2(a, b, hook, out):
    im = Image.new('RGBA', (W, H), K)
    d = ImageDraw.Draw(im)
    im.paste((0, 0, 0, 0), (0, V2['WAVE_Y'], W, V2['WAVE_Y'] + V2['WAVE_H']))
    im.paste((0, 0, 0, 0), (0, V2['DECK_Y'], W, V2['DECK_Y'] + DECK_H))
    # hook box
    hook = ''.join(ch for ch in hook if ord(ch) < 0x2000).strip()
    f = U(54); lines = wrap(d, hook, f, W - 200)
    lh = 68; bh = lh * len(lines) + 44; bw = max(d.textlength(l, font=f) for l in lines) + 72
    x0 = (W - bw) / 2; y0 = 150
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 24, fill='#FFFFFF')
    for i, l in enumerate(lines):
        d.text((W / 2, y0 + 22 + i * lh + lh / 2), l, font=f, fill=K, anchor='mm')
    # track chips: art + title/artist, A x B
    y = y0 + bh + 44; A = 110; half = (W - 120) // 2
    for x, t in ((60, a), (60 + half + 40, b)):
        art = Image.open(t['art']).convert('RGB').resize((A, A), Image.LANCZOS)
        m = Image.new('L', (A, A), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, A, A), 14, fill=255)
        im.paste(art, (x, y), m)
        tx = x + A + 18; tw = half - 40 - A - 18
        tf = U(30)
        while d.textlength(t['title'], font=tf) > tw and tf.size > 18: tf = U(tf.size - 2)
        d.text((tx, y + 18), t['title'], font=tf, fill=C)
        af = S(24)
        while d.textlength(t['artist'], font=af) > tw and af.size > 14: af = S(af.size - 1)
        d.text((tx, y + 60), t['artist'], font=af, fill=L)
    d.text((W // 2 + 10, y + A // 2), '×', font=U(64), fill=Y, anchor='mm')
    same = a['bpm'] == b['bpm'] and a['key'] == b['key']
    info = f"Both {a['bpm']} BPM · {a['key']}" if same else f"{a['bpm']} · {a['key']}  →  {b['bpm']} · {b['key']}"
    d.text((W // 2, V2['WAVE_Y'] - 28), info, font=S(28, 700), fill=Y, anchor='mm')
    # logo pill under the deck
    lg = logo(64); tw2 = d.textlength('BUZZING BLENDS', font=U(24))
    px, py = 40, V2['DECK_Y'] + DECK_H + 40
    d.rounded_rectangle((px, py, px + 22 + lg.width + 14 + tw2 + 28, py + 64), 32, fill=K, outline=Y, width=2)
    im.paste(lg, (px + 22, py + 1), lg)
    d.text((px + 22 + lg.width + 14, py + 32), 'BUZZING BLENDS', font=U(24), fill=C, anchor='lm')
    im.save(out)


def main():
    s = json.load(open(sys.argv[1]))
    base = os.path.splitext(s['out'])[0]
    ov = base + '-overlay.png'
    v2 = s.get('layout') == 'v2'
    if v2: overlay_v2(s['a'], s['b'], s.get('hook', 'Rate this blend 1-10'), ov)
    else: overlay(s['a'], s['b'], ov)
    WY, WH, DY = (V2['WAVE_Y'], V2['WAVE_H'], V2['DECK_Y']) if v2 else (WAVE_Y, WAVE_H, DECK_Y)
    dx, dy, dw, dh = s['deck_crop']; wx, wy, ww, wh = s['wave_crop']
    st, du = s['start'], s['dur']
    fc = (f"color=c={K}:s={W}x{H}:r=30:d={du}[bg];"
          f"[0:v]{(s['deck_transpose'] + ',' if isinstance(s['deck_transpose'], str) else 'transpose=' + str(s['deck_transpose']) + ',') if s.get('deck_transpose') is not None else ''}crop={dw}:{dh}:{dx}:{dy},scale={W}:{DECK_H},fps=30,setsar=1,setpts=PTS-STARTPTS[deck];"
          f"[1:v]crop={ww}:{wh}:{wx}:{wy},scale={W}:{WH},fps=30,setsar=1,setpts=PTS-STARTPTS[wave];"
          f"[bg][deck]overlay=0:{DY}:shortest=1[v1];[v1][wave]overlay=0:{WY}:shortest=1[v2];"
          f"[v2][2:v]overlay=0:0,format=yuv420p[v];"
          f"[{'0' if s.get('audio') == 'deck' else '1'}:a]loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:d=0.3,afade=t=out:st={du - 0.6}:d=0.6,aresample=48000[a]")
    cmd = ['ffmpeg', '-v', 'error', '-y',
           '-ss', str(st + s['deck_offset']), '-t', str(du), '-i', s['deck'],
           '-ss', str(st), '-t', str(du), '-i', s['screen'],
           '-loop', '1', '-t', str(du), '-i', ov,
           '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-t', str(du),
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-c:a', 'aac', '-b:a', '192k',
           '-movflags', '+faststart', s['out']]
    subprocess.run(cmd, check=True)
    print(json.dumps({'out': s['out'], 'overlay': ov, 'thumbnailOffset_ms': 0}))


if __name__ == '__main__':
    main()
