# Ledesta Visuals - Episode 1 assembly.
# Opening (OUR GUY, Happy Bridge) -> six original cartoons (rumble music) -> closing (LD Intro audio).
# The cartoons are shown 1:1, never scaled, redrawn or re-lettered: only fades are applied.
import sys, subprocess, importlib.util, numpy as np
from PIL import Image, ImageDraw, ImageFont
import os
D = os.environ.get('LEDESTA_WORK', '/tmp/ledesta-work').rstrip('/') + '/'      # workspace with anim/cut, fonts, audio, <episode>/src
E = D + os.environ.get('LEDESTA_EP', 'ep1') + '/'                                 # this episode's folder
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'                           # the skill's scripts folder
MUSIC = os.environ.get('LEDESTA_MUSIC', D + 'audio/show-music_option-2.wav')     # background bed under the cartoons
W, H, FPS = 1920, 1080, 30

# ---- opening: reuse the approved animation's frame function directly (no re-encode) ----
spec = importlib.util.spec_from_file_location('la', HERE + 'late_arrival_v2.py')
la = importlib.util.module_from_spec(spec); spec.loader.exec_module(la)
OPEN = la.DUR                                   # 17.1 s
STAGE = np.array(la.STAGE, np.float32)

# ---- cartoons, in display-list order, with seconds on screen ----
CARTOONS = [('c01', 12), ('c06', 20), ('c20', 15), ('c03', 13), ('c12', 22), ('c08', 13)]
img = {k: np.asarray(Image.open(E + f'src/{k}.png').convert('RGB'), np.float32) for k, _ in CARTOONS}
for k, a in img.items(): assert a.shape == (H, W, 3), k
MAIN = sum(d for _, d in CARTOONS)              # 88 s
XF = 0.8                                        # crossfade length

# ---- closing (14 s): wordmark -> credit -> round logo + ledesta.com ----
CLOSE = 14.0
CREAM = (244, 234, 213); DARK = (40, 34, 28); GOLD = (169, 120, 47)
def font(path, size, wght):
    f = ImageFont.truetype(D + 'fonts/' + path, size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f
# card 1: the original wordmark, pasted pixel for pixel (its background colour is exactly CREAM)
c1 = Image.new('RGB', (W, H), CREAM); c1.paste(Image.open(E + 'src/logo_wordmark.png').convert('RGB'), (0, 60))
# card 2: the original photo (cropped from the card, not redrawn) + the credit line set in type
c2 = Image.new('RGB', (W, H), CREAM)
ph = Image.open(E + 'src/piano.jpg').convert('RGB')                 # Dereje Desta at the piano (original photo)
ph = ph.resize((1065, 710), Image.LANCZOS)                            # downscaled only, never enlarged
px, py = 110, (H - ph.height) // 2
ImageDraw.Draw(c2).rectangle((px - 10, py - 10, px + ph.width + 9, py + ph.height + 9), fill=(255, 251, 242), outline=(214, 200, 172))
c2.paste(ph, (px, py))
d = ImageDraw.Draw(c2); tx = px + ph.width + 95
d.text((tx, 418), 'Written and Produced by', font=font('CGi.ttf', 46, 500), fill=(92, 78, 60))
d.text((tx, 478), 'Dereje Desta', font=font('CG.ttf', 100, 600), fill=GOLD)
d.line((tx + 4, 625, tx + 260, 625), fill=GOLD, width=2)
# card 3: the original round logo, pasted 1:1 on its own dark colour, + the site address
c3 = Image.new('RGB', (W, H), DARK); c3.paste(Image.open(E + 'src/logo_round_la.png').convert('RGB'), ((W - 800) // 2, 50))
f3 = font('CG.ttf', 64, 500); t = 'Ledesta.com'
tw = ImageDraw.Draw(c3).textlength(t, font=f3); ImageDraw.Draw(c3).text(((W - tw) / 2, 900), t, font=f3, fill=(178, 139, 62))
CARDS = [np.asarray(c, np.float32) for c in (c1, c2, c3)]
CARD_T = [(0.0, 4.8), (4.8, 9.6), (9.6, CLOSE)]   # start, end of each card in the closing

TOTAL = OPEN + MAIN + CLOSE

def mix(a, b, u): return a + (b - a) * u
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)

def cartoon_frame(t):           # t from start of main
    s = 0.0
    for i, (k, dur) in enumerate(CARTOONS):
        if t < s + dur or i == len(CARTOONS) - 1:
            a = img[k]; u = t - s
            if i == 0 and u < XF: return mix(STAGE, a, ease(u / XF))          # in from the opening's stage
            if i > 0 and u < XF / 2:                                       # second half of a crossfade
                return mix(img[CARTOONS[i - 1][0]], a, 0.5 + 0.5 * ease(u / (XF / 2)))
            if i < len(CARTOONS) - 1 and u > dur - XF / 2:                 # first half
                return mix(a, img[CARTOONS[i + 1][0]], 0.5 * ease((u - (dur - XF / 2)) / (XF / 2)))
            return a                                                       # the hold: exactly the original
        s += dur

def closing_frame(t):
    for i, (a, b) in enumerate(CARD_T):
        if t < b or i == 2:
            cur = CARDS[i]; u = t - a
            if i == 0 and u < XF: cur = mix(img['c08'], cur, ease(u / XF))
            if i > 0 and u < XF: cur = mix(CARDS[i - 1], cur, ease(u / XF))
            if i == 2 and t > CLOSE - 1.2: cur = mix(cur, np.zeros(3, np.float32), ease((t - (CLOSE - 1.2)) / 1.2))
            return cur

def frame(t):
    if t < OPEN: return np.asarray(la.frame(t), np.float32)
    if t < OPEN + MAIN: return cartoon_frame(t - OPEN)
    return closing_frame(t - OPEN - MAIN)

def audio_cmd(out_video, out):
    hb, rb, it = D + 'audio/happy-bridge.mp3', MUSIC, D + 'audio/intro.mp3'
    fc = (f"[1:a]atrim=0:{OPEN},asetpts=N/SR/TB,afade=t=out:st={OPEN-0.45}:d=0.45[a0];"
          f"[2:a]atrim=0:{MAIN},asetpts=N/SR/TB,afade=t=in:d=0.6,afade=t=out:st={MAIN-1.5}:d=1.5[a1];"
          f"[3:a]atrim=0:{CLOSE},asetpts=N/SR/TB,afade=t=in:d=0.4,afade=t=out:st={CLOSE-2.5}:d=2.5[a2];"
          f"[a0][a1][a2]concat=n=3:v=0:a=1,aresample=48000[a]")
    return ['ffmpeg', '-y', '-loglevel', 'error', '-i', out_video, '-i', hb, '-i', rb, '-i', it,
            '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', out]

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        for s in sys.argv[2:]:
            Image.fromarray(np.clip(frame(float(s)), 0, 255).astype(np.uint8)).save(E + f'still_{s}.png')
        sys.exit()
    out = sys.argv[1]; silent = E + 'video_only.mp4'
    n = int(round(TOTAL * FPS))
    # one pass, two outputs:
    #  A) 4K master: every pixel doubled exactly (nearest neighbour, no smoothing), so the
    #     colour detail stays at full 1080p resolution and upload platforms give it their high-bitrate tier;
    #  B) 1080p share copy at near-lossless quality.
    silent4k = E + 'video_only_4k.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(FPS), '-i', '-',
                          '-filter_complex', '[0:v]split=2[a][b];[a]scale=3840:2160:flags=neighbor:out_color_matrix=bt709,format=yuv420p[v4];[b]scale=out_color_matrix=bt709,format=yuv420p[v2]',
                          '-map', '[v4]', '-c:v', 'libx264', '-crf', '10', '-preset', 'slow', '-tune', 'stillimage', '-profile:v', 'high', '-level', '5.1',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', silent4k,
                          '-map', '[v2]', '-c:v', 'libx264', '-crf', '8', '-preset', 'slow', '-tune', 'stillimage',
                          '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', silent],
                         stdin=subprocess.PIPE)
    cache = {}
    for i in range(n):
        t = i / FPS; f = frame(t)
        key = id(f)
        b = cache.get(key) if any(f is v for v in img.values()) or any(f is c for c in CARDS) else None
        if b is None:
            b = np.clip(f + 0.5 if f.dtype != np.uint8 else f, 0, 255).astype(np.uint8).tobytes()
            if any(f is v for v in img.values()) or any(f is c for c in CARDS): cache[key] = b
        p.stdin.write(b)
    p.stdin.close(); p.wait()
    subprocess.run(audio_cmd(silent, out), check=True)
    subprocess.run(audio_cmd(silent4k, out.replace('.mp4', '-4K.mp4')), check=True)
    print('done', out, TOTAL)
