# Ledesta Visuals - distribution export.
# 1) Renders the landscape and vertical pictures ONCE each into lossless masters.
# 2) Builds one audio master (uniform -2 dB so peaks stay under -1 dBTP; music otherwise untouched).
# 3) Encodes every delivery file from those masters (no generation loss between versions).
# Cartoons are never redrawn or re-lettered: 16:9 originals pixel-for-pixel in landscape,
# the artist's own 4:5 originals pixel-for-pixel in vertical.
import sys, os, subprocess, importlib.util, numpy as np
from PIL import Image, ImageDraw, ImageFilter
import os
D = os.environ.get('LEDESTA_WORK', '/tmp/ledesta-work').rstrip('/') + '/'      # workspace with anim/cut, fonts, audio, <episode>/src
E = D + os.environ.get('LEDESTA_EP', 'ep1') + '/'                                 # this episode's folder
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'                           # the skill's scripts folder
MUSIC = os.environ.get('LEDESTA_MUSIC', D + 'audio/show-music_option-2.wav')     # background bed under the cartoons
OUT = E + 'deliverables/'
WORK = E + 'work/'
os.makedirs(OUT, exist_ok=True); os.makedirs(WORK, exist_ok=True)
spec = importlib.util.spec_from_file_location('ep', HERE + 'build_ep1.py')
ep = importlib.util.module_from_spec(spec); spec.loader.exec_module(ep)
la, FPS = ep.la, ep.FPS
OPEN, MAIN, CLOSE, TOTAL, XF = ep.OPEN, ep.MAIN, ep.CLOSE, ep.TOTAL, ep.XF
NAME = 'Ledesta-Visuals-Ep01'
VW, VH = 1080, 1920

def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def mix(a, b, u): return a + (b - a) * u

# ---------------- vertical (9:16) picture ----------------
STAGE = np.array(la.STAGE, np.float32)
# opening: a gentle virtual camera follows OUR GUY across the landscape stage
CAM = [(0, 960), (3.0, 960), (3.76, 1320), (4.6, 1320), (5.3, 1000), (7.76, 1000), (8.2, 960), (99, 960)]
def cam(t):
    for (t0, x0), (t1, x1) in zip(CAM, CAM[1:]):
        if t0 <= t < t1: return x0 + (x1 - x0) * ease((t - t0) / (t1 - t0))
    return 960
CW = 1200                                   # landscape window, shown at 0.9 scale -> 1080 x 972
BH = 972
feather = np.ones((BH, 1), np.float32)
for i in range(70): feather[i] = feather[-1 - i] = ease(i / 70)
def v_open(t):
    land = la.frame(t)                      # the approved animation frame (PIL, 1920x1080)
    x0 = int(round(cam(t) - CW / 2)); x0 = max(0, min(1920 - CW, x0))
    band = np.asarray(land.crop((x0, 0, x0 + CW, 1080)).resize((1080, BH), Image.LANCZOS), np.float32)
    fr = np.empty((VH, VW, 3), np.float32); fr[:] = STAGE
    y = (VH - BH) // 2
    fr[y:y + BH] = STAGE + (band - STAGE) * feather[:, :, None]
    return fr

# cartoons: the 4:5 originals (1080x1350) placed 1:1 on their own paper colour
VMAP = {'c01': 'v01', 'c06': 'v06', 'c20': 'v20', 'c03': 'v03', 'c12': 'v12', 'c08': 'v08', 'c15': 'v15', 'c21': 'v21'}
vimg = {}
for k, _ in ep.CARTOONS:
    a = np.asarray(Image.open(E + f'src/{VMAP[k]}.png').convert('RGB'), np.float32)
    assert a.shape == (1350, 1080, 3), k
    c = np.empty((VH, VW, 3), np.float32); c[:] = a[2, 2]; c[285:285 + 1350] = a
    vimg[k] = c

def v_cartoon(t):
    s = 0.0; C = ep.CARTOONS
    for i, (k, dur) in enumerate(C):
        if t < s + dur or i == len(C) - 1:
            a = vimg[k]; u = t - s
            if i == 0 and u < XF: return mix(np.broadcast_to(STAGE, a.shape), a, ease(u / XF))
            if i > 0 and u < XF / 2: return mix(vimg[C[i - 1][0]], a, 0.5 + 0.5 * ease(u / (XF / 2)))
            if i < len(C) - 1 and u > dur - XF / 2: return mix(a, vimg[C[i + 1][0]], 0.5 * ease((u - (dur - XF / 2)) / (XF / 2)))
            return a
        s += dur

# closing cards, vertical layout (originals pasted 1:1 except the photo, which is only downscaled)
CREAM, DARK, GOLD = ep.CREAM, ep.DARK, ep.GOLD
v1 = Image.new('RGB', (VW, VH), CREAM)
wm = Image.open(E + 'src/logo_wordmark.png').convert('RGB').crop((520, 170, 1400, 850))   # the wordmark itself, uncut
v1.paste(wm, ((VW - wm.width) // 2, (VH - wm.height) // 2))
v2 = Image.new('RGB', (VW, VH), CREAM)
ph = Image.open(E + 'src/piano.jpg').convert('RGB').resize((960, 640), Image.LANCZOS)
py = 520
ImageDraw.Draw(v2).rectangle((60 - 10, py - 10, 60 + 960 + 9, py + 640 + 9), fill=(255, 251, 242), outline=(214, 200, 172))
v2.paste(ph, (60, py))
d = ImageDraw.Draw(v2)
def ctext(dr, y, s, f, fill):
    w = dr.textlength(s, font=f); dr.text(((VW - w) / 2, y), s, font=f, fill=fill)
ctext(d, 1250, 'Written and Produced by', ep.font('CGi.ttf', 50, 500), (92, 78, 60))
ctext(d, 1320, 'Dereje Desta', ep.font('CG.ttf', 110, 600), GOLD)
d.line(((VW - 260) / 2, 1480, (VW + 260) / 2, 1480), fill=GOLD, width=2)
v3 = Image.new('RGB', (VW, VH), DARK)
v3.paste(Image.open(E + 'src/logo_round_la.png').convert('RGB'), (140, 460))
ctext(ImageDraw.Draw(v3), 1330, 'Ledesta.com', ep.font('CG.ttf', 72, 500), (178, 139, 62))
VCARDS = [np.asarray(c, np.float32) for c in (v1, v2, v3)]

def v_close(t):
    for i, (a, b) in enumerate(ep.CARD_T):
        if t < b or i == 2:
            cur = VCARDS[i]; u = t - a
            if i == 0 and u < XF: cur = mix(vimg[ep.CARTOONS[-1][0]], cur, ease(u / XF))
            if i > 0 and u < XF: cur = mix(VCARDS[i - 1], cur, ease(u / XF))
            if i == 2 and t > CLOSE - 1.2: cur = mix(cur, np.zeros(3, np.float32), ease((t - (CLOSE - 1.2)) / 1.2))
            return cur

def vframe(t):
    if t < OPEN: return v_open(t)
    if t < OPEN + MAIN: return v_cartoon(t - OPEN)
    return v_close(t - OPEN - MAIN)

# ---------------- render lossless picture masters ----------------
def render(fn, w, h, path):
    n = int(round(TOTAL * FPS))
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS),
                          '-i', '-', '-c:v', 'libx264rgb', '-qp', '0', '-preset', 'veryfast', path], stdin=subprocess.PIPE)
    cache = {}
    for i in range(n):
        f = fn(i / FPS); key = id(f)
        if key in cache and cache[key][0] is f: b = cache[key][1]
        else:
            b = np.clip(f + 0.5, 0, 255).astype(np.uint8).tobytes()
            if any(f is v for v in list(ep.img.values()) + ep.CARDS + list(vimg.values()) + VCARDS): cache[key] = (f, b)
        p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0

# ---------------- audio master ----------------
GAIN_DB = -2.0
def audio_master(path):
    hb, rb, it = D + 'audio/happy-bridge.mp3', MUSIC, D + 'audio/intro.mp3'
    fc = (f"[0:a]aresample=48000,atrim=0:{OPEN},asetpts=N/SR/TB,afade=t=out:st={OPEN-0.45}:d=0.45[a0];"
          f"[1:a]aresample=48000,atrim=0:{MAIN},asetpts=N/SR/TB,afade=t=in:d=0.6,afade=t=out:st={MAIN-1.5}:d=1.5[a1];"
          f"[2:a]aresample=48000,atrim=0:{CLOSE},asetpts=N/SR/TB,afade=t=in:d=0.4,afade=t=out:st={CLOSE-2.5}:d=2.5[a2];"
          f"[a0][a1][a2]concat=n=3:v=0:a=1,volume={GAIN_DB}dB[a]")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', hb, '-i', rb, '-i', it, '-filter_complex', fc, '-map', '[a]',
                    '-c:a', 'pcm_s24le', '-ar', '48000', '-ac', '2', path], check=True)

# ---------------- delivery encodes ----------------
COMMON_V = ['-c:v', 'libx264', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-r', str(FPS),
            '-x264-params', 'keyint=60:min-keyint=30:bframes=2:open-gop=0',
            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
def encode(vsrc, asrc, out, vf, vopts, abitrate):
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', vsrc, '-i', asrc, '-map', '0:v', '-map', '1:a',
           '-vf', vf] + COMMON_V + vopts + ['-c:a', 'aac', '-b:a', abitrate, '-ar', '48000', '-ac', '2',
           '-movflags', '+faststart', '-metadata', 'title=Ledesta Visuals - Episode 1',
           '-metadata', 'artist=Dereje Desta', '-metadata', 'comment=ledesta.com', '-shortest', out]
    subprocess.run(cmd, check=True)

TO709 = 'scale=out_color_matrix=bt709:out_range=tv'
JOBS = {
    '4k':     ('L', f'{NAME}_4K-Master_YouTube.mp4',
               'scale=3840:2160:flags=neighbor:out_color_matrix=bt709:out_range=tv',
               ['-crf', '12', '-preset', 'slow', '-tune', 'stillimage', '-level', '5.1'], '320k'),
    'social': ('L', f'{NAME}_1080p_Social.mp4', TO709,
               ['-crf', '15', '-preset', 'slow', '-tune', 'stillimage', '-level', '4.2', '-maxrate', '16M', '-bufsize', '32M'], '256k'),
    'share':  ('L', f'{NAME}_1080p_Share-Compressed.mp4', TO709,
               ['-crf', '21', '-preset', 'veryslow', '-tune', 'stillimage', '-level', '4.1', '-maxrate', '5M', '-bufsize', '10M'], '160k'),
    'vertical': ('V', f'{NAME}_Vertical-9x16_Shorts-Reels.mp4', TO709,
               ['-crf', '15', '-preset', 'slow', '-tune', 'stillimage', '-level', '4.2', '-maxrate', '16M', '-bufsize', '32M'], '256k'),
}

if __name__ == '__main__':
    steps = sys.argv[1:] or ['stills', 'masters', 'encode']
    if 'stills' in steps:
        for s in (2.6, 3.9, 4.9, 11.9, 14.5, 16.2, 114.5):
            Image.fromarray(np.clip(vframe(s) + 0.5, 0, 255).astype(np.uint8)).save(WORK + f'v_{s}.png')
    if 'masters' in steps:
        audio_master(WORK + 'audio_master.wav')
        render(ep.frame, 1920, 1080, WORK + 'picture_landscape_lossless.mkv')
        render(vframe, VW, VH, WORK + 'picture_vertical_lossless.mkv')
    if 'encode' in steps:
        for key, (kind, fn, vf, vo, ab) in JOBS.items():
            src = WORK + ('picture_landscape_lossless.mkv' if kind == 'L' else 'picture_vertical_lossless.mkv')
            encode(src, WORK + 'audio_master.wav', OUT + fn, vf, vo, ab); print('encoded', fn)
        # covers / thumbnails (plain frames from the video, no added text)
        Image.fromarray(np.clip(ep.frame(3.9) + 0.5, 0, 255).astype(np.uint8)).save(OUT + f'{NAME}_Thumbnail_16x9.jpg', quality=92)
        Image.fromarray(np.clip(vframe(3.9) + 0.5, 0, 255).astype(np.uint8)).save(OUT + f'{NAME}_Cover_9x16.jpg', quality=92)
