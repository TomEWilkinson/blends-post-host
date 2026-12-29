"""Buzzing Blends meme reels: own footage + caption text, built from parts.

python3 meme.py spec.json
spec: {"out": "x.mp4", "parts": [
   {"src": path, "start": s, "dur": d, "text": "...",
    "fx": "none"|"black"|"shake", "audio": "keep"|"mute"|"stutter",
    "transpose": 0|1|2, "pill": false to skip the logo (optional)} ...]}
Text sits in a white box in the upper third; a 'black' part is a plain card with
big centred text. Parts are concatenated, loudness-normalised and faded out.
"""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'reel'))
from reel import U, wrap, pill, W, H, K, C  # noqa
from PIL import Image, ImageDraw

def text_png(text, out, card=False, show_pill=True):
    im = Image.new('RGBA', (W, H), (17, 17, 17, 255) if card else (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if text:
        f = U(72 if card else 56); maxw = W - 2 * 90 - 2 * 36
        lines = wrap(d, text, f, maxw)
        while (len(lines) > (5 if card else 4) or any(d.textlength(l, font=f) > maxw for l in lines)) and f.size > 34:
            f = U(f.size - 2); lines = wrap(d, text, f, maxw)
        lh = int(f.size * 1.25)
        if card:
            y = H / 2 - lh * len(lines) / 2
            for i, l in enumerate(lines):
                d.text((W / 2, y + i * lh + lh / 2), l, font=f, fill=C, anchor='mm')
        else:
            bh = lh * len(lines) + 2 * 28
            bw = max(d.textlength(l, font=f) for l in lines) + 2 * 36
            x0 = (W - bw) / 2; y0 = 300
            d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 22, fill='#FFFFFF')
            for i, l in enumerate(lines):
                d.text((W / 2, y0 + 28 + i * lh + lh / 2), l, font=f, fill=K, anchor='mm')
    if show_pill: pill(im)
    im.save(out)

def render_part(p, i, tmp):
    png = os.path.join(tmp, f't{i}.png'); text_png(p.get('text', ''), png, p.get('fx') == 'black', p.get('pill', True))
    out = os.path.join(tmp, f'p{i}.mp4'); dur = p['dur']
    a = p.get('audio', 'keep')
    if p.get('fx') == 'black':
        cmd = ['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', str(dur), '-i', png,
               '-f', 'lavfi', '-t', str(dur), '-i', 'anullsrc=r=48000:cl=stereo',
               '-filter_complex', '[0:v]fps=30,format=yuv420p,setsar=1[v]', '-map', '[v]', '-map', '1:a']
    else:
        tr = f"transpose={p['transpose']}," if p.get('transpose') else ''
        v = f"[0:v]{tr}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,setsar=1,setpts=PTS-STARTPTS"
        if p.get('fx') == 'shake':
            v += (",loop=loop=-1:size=4:start=0,trim=duration=%s,setpts=PTS-STARTPTS,"
                  "crop=iw*0.9:ih*0.9:iw*0.05+iw*0.04*sin(t*47):ih*0.05+ih*0.035*cos(t*39),scale=%d:%d" % (dur, W, H))
        v += '[b];[b][1:v]overlay=0:0,format=yuv420p[v]'
        if a == 'keep': au = '[0:a]aresample=48000,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[a]'
        elif a == 'stutter': au = ('[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:0.12,asetpts=PTS-STARTPTS,'
                                   f'aloop=loop=-1:size=5760,atrim=0:{dur},volume=1.4[a]')
        else: au = f'anullsrc=r=48000:cl=stereo,atrim=0:{dur}[a]'
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(p['start']), '-t', str(dur), '-i', p['src'], '-i', png,
               '-filter_complex', v + ';' + au, '-map', '[v]', '-map', '[a]']
    cmd += ['-t', str(dur), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-c:a', 'pcm_s16le', out]
    subprocess.run(cmd, check=True); return out

def main():
    spec = json.load(open(sys.argv[1])); tmp = tempfile.mkdtemp()
    parts = [render_part(p, i, tmp) for i, p in enumerate(spec['parts'])]
    total = sum(p['dur'] for p in spec['parts'])
    ins = sum([['-i', x] for x in parts], [])
    n = len(parts); cc = ''.join(f'[{i}:v][{i}:a]' for i in range(n))
    fc = f"{cc}concat=n={n}:v=1:a=1[v][a0];[a0]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,afade=t=out:st={total-0.4:.2f}:d=0.4[a]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', spec['out']], check=True)
    print(json.dumps({'out': spec['out'], 'duration_s': round(total, 2)}))

if __name__ == '__main__':
    main()
