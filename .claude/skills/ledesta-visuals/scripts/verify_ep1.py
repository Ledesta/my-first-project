# Checks every delivery file: format, sizes, audio peaks, and the cartoon/poem pixels against the originals.
import subprocess, json, glob, os, numpy as np, importlib.util
from PIL import Image
import os
D = os.environ.get('LEDESTA_WORK', '/tmp/ledesta-work').rstrip('/') + '/'      # workspace with anim/cut, fonts, audio, <episode>/src
E = D + os.environ.get('LEDESTA_EP', 'ep1') + '/'                                 # this episode's folder
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'                           # the skill's scripts folder
MUSIC = os.environ.get('LEDESTA_MUSIC', D + 'audio/show-music_option-2.wav')     # background bed under the cartoons
spec = importlib.util.spec_from_file_location('ep', HERE + 'build_ep1.py'); ep = importlib.util.module_from_spec(spec); spec.loader.exec_module(ep)
TXT16 = {'c06': (990, 190, 1600, 760), 'c01': (940, 530, 1640, 840), 'c20': (290, 870, 1700, 970), 'c03': (990, 100, 1830, 400),
         'c12': (500, 860, 1660, 1025), 'c08': (1160, 400, 1800, 660)}
def probe(f):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', f], capture_output=True, text=True).stdout)
    v = [s for s in j['streams'] if s['codec_type'] == 'video'][0]; a = [s for s in j['streams'] if s['codec_type'] == 'audio'][0]
    return j['format'], v, a
def grab(f, t, w, h, scale=None):
    vf = ['-vf', f'scale={scale}:flags=area'] if scale else []
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', f, '-frames:v', '1'] + vf + ['-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3).astype(float)
def psnr(a, b): m = ((a - b) ** 2).mean(); return 99 if m == 0 else 10 * np.log10(255 ** 2 / m)
def peaks(f):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = [l for l in out.splitlines() if l.strip().startswith('I:')][-1].split()[1]
    P = [l for l in out.splitlines() if l.strip().startswith('Peak:')][-1].split()[1]
    return float(I), float(P)
for f in sorted(glob.glob(E + 'deliverables/*.mp4')):
    fmt, v, a = probe(f); w, h = int(v['width']), int(v['height'])
    I, P = peaks(f)
    print(f"\n{os.path.basename(f)}\n  {float(fmt['size'])/1e6:.1f} MB, {float(fmt['duration']):.1f} s, {w}x{h}, {v['codec_name']} {v['profile']} {v['pix_fmt']} "
          f"{v.get('color_space')}, {eval(v['r_frame_rate'])} fps, video {int(v.get('bit_rate',0))/1e6:.2f} Mb/s | {a['codec_name']} {a['sample_rate']} Hz "
          f"{int(a.get('bit_rate',0))//1000} kb/s | loudness {I} LUFS, true peak {P} dBTP")
    s = ep.OPEN; worst = 99
    for k, d in ep.CARTOONS:
        t = s + d / 2
        if h == 1920:
            o = np.asarray(Image.open(E + f'src/v{k[1:]}.png').convert('RGB'), float); fr = grab(f, t, w, h)[285:285 + 1350]
            q = psnr(fr, o)
        else:
            o = np.asarray(Image.open(E + f'src/{k}.png').convert('RGB'), float)
            fr = grab(f, t, 1920, 1080, '1920:1080' if w == 3840 else None)
            x0, y0, x1, y1 = TXT16[k]; q = psnr(fr[y0:y1, x0:x1], o[y0:y1, x0:x1])
        worst = min(worst, q); s += d
        print(f"    {k}: text/artwork match {q:.1f} dB")
    print(f"  worst cartoon match: {worst:.1f} dB  ->  {'PASS' if worst >= 38 else 'CHECK'}")
