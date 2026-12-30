#!/usr/bin/env python3
"""Turn the new-releases TikTok slides (1080x1920) into a short reel.

Usage: python3 reel.py OUT/tiktok out.mp4 [--cover 2.6] [--track 2.6] [--end 2.2]

Each slide holds for its time with a slow push-in, joined by quick crossfades.
The video has a silent audio track: music is added on Instagram's side
(Buffer metadata.instagram.audio from search_instagram_audio), which is licensed.
Frame 0 is the cover slide, so thumbnailOffset 0 gives the branded grid tile.
"""
import argparse, glob, os, subprocess

FPS, XF = 30, 0.35


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('slides'); ap.add_argument('out')
    ap.add_argument('--cover', type=float, default=2.6)
    ap.add_argument('--track', type=float, default=2.6)
    ap.add_argument('--end', type=float, default=2.2)
    a = ap.parse_args()
    import re
    num = lambda f: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', os.path.basename(f))]
    fs = sorted(glob.glob(os.path.join(a.slides, '*.jpg')) + glob.glob(os.path.join(a.slides, '*.png')), key=num)  # 2 before 10
    if len(fs) < 3:
        raise SystemExit('need at least 3 slides')
    durs = [a.cover] + [a.track] * (len(fs) - 2) + [a.end]
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for f, d in zip(fs, durs):
        cmd += ['-loop', '1', '-t', str(d + XF), '-i', f]
    total = sum(durs) + XF
    cmd += ['-f', 'lavfi', '-t', str(total), '-i', 'anullsrc=r=48000:cl=stereo']
    parts = []
    for i, d in enumerate(durs):
        n = int((d + XF) * FPS)
        # gentle push-in: 1.00 -> 1.04 over the slide (first frame of slide 0 unzoomed = clean cover)
        parts.append(f"[{i}:v]scale=1080:1920,setsar=1,fps={FPS},"
                     f"zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS},"
                     f"trim=duration={d + XF},setpts=PTS-STARTPTS[s{i}]")
    chain, prev, off = [], 's0', 0.0
    for i in range(1, len(durs)):
        off += durs[i - 1]
        chain.append(f"[{prev}][s{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]")
        prev = f'x{i}'
    fc = ';'.join(parts + chain) + f";[{prev}]format=yuv420p[v]"
    cmd += ['-filter_complex', fc, '-map', '[v]', '-map', f'{len(fs)}:a', '-t', str(total),
            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-c:a', 'aac', '-b:a', '128k',
            '-movflags', '+faststart', a.out]
    subprocess.run(cmd, check=True)
    print(f'{a.out}: {len(fs)} slides, {total:.1f}s')


if __name__ == '__main__':
    main()
