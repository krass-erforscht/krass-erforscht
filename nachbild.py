#!/usr/bin/env python3
"""Mitmach-Video „Nachbild“ (Hype-Muster „Hat's bei dir geklappt?“): Farb-umgekehrtes Foto mit Punkt + Countdown,
dann dasselbe Foto in Schwarz-Weiß → das Gehirn malt es kurz farbig aus. Danach das Original zum Vergleich.

  python3 nachbild.py <config.json>

config.json:
 { "bild": "images/x.jpg", "out": "out/<post-id>", "starren": 20,
   "punkt": [0.5, 0.45],            # Lage des Punkts (Anteil von Breite/Höhe im fertigen 1080x1920-Bild)
   "fokus": [0.5, 0.5],             # Bildausschnitt (Mitte des Zuschnitts, Anteil)
   "teil1": "out/<id>/teil1.wav", "teil2": "out/<id>/teil2.wav",   # Stimme (sprechen.py), Teil 2 beginnt mit dem Umschalten
   "grau_saetze": 2,                # so viele Sätze von Teil 2 bleibt das S/W-Bild, danach Original
   "untertitel1": [..Sätze Teil 1..], "untertitel2": [..Sätze Teil 2..],
   "nachweis": "Foto: … (CC BY), Farben verändert" }
Ergebnis: <out>/video-reel.mp4 (Instagram) und <out>/video-short.mp4 (YouTube, identisch) + Standbild-Bogen <out>/bogen.jpg
"""
import json, os, subprocess, sys, textwrap
from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps

W, H, FPS, TEMPO = 1080, 1920, 30, 1.2
cfg = json.load(open(sys.argv[1]))
out = cfg['out']; os.makedirs(out, exist_ok=True)
tmp = os.path.join(out, 'nachbild-tmp'); os.makedirs(tmp, exist_ok=True)
F = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)

def cover(img, fx, fy):
    s = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = min(max(0, round(img.width * fx - W / 2)), img.width - W)
    y = min(max(0, round(img.height * fy - H / 2)), img.height - H)
    return img.crop((x, y, x + W, y + H))

orig = cover(Image.open(cfg['bild']).convert('RGB'), *cfg.get('fokus', [0.5, 0.5]))
neg = ImageEnhance.Color(ImageOps.invert(orig)).enhance(1.5)
grau = ImageEnhance.Contrast(ImageOps.grayscale(orig).convert('RGB')).enhance(1.1)
px, py = [round(a * b) for a, b in zip(cfg.get('punkt', [0.5, 0.45]), (W, H))]

def text_box(d, txt, y, size, fill='white', box=(0, 0, 0, 170), width=22):
    f = F(size); lines = textwrap.wrap(txt, width)
    lh = round(size * 1.2); h = lh * len(lines)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f); x = (W - tw) / 2; yy = y + i * lh
        if box: d.rounded_rectangle((x - 22, yy - 8, x + tw + 22, yy + lh + 4), 16, fill=box)
        d.text((x, yy), ln, font=f, fill=fill, stroke_width=3 if not box else 0, stroke_fill='black')
    return h

def frame(base, oben=None, unten=None, zahl=None, punkt=True):
    im = base.copy().convert('RGBA'); ov = Image.new('RGBA', im.size); d = ImageDraw.Draw(ov)
    if punkt:
        d.ellipse((px - 22, py - 22, px + 22, py + 22), fill='white'); d.ellipse((px - 14, py - 14, px + 14, py + 14), fill='black')
    if oben: text_box(d, oben, 150, 64, box=(0, 0, 0, 185), width=20)
    if zahl is not None:
        d.ellipse((W / 2 - 80, 300, W / 2 + 80, 460), fill=(0, 0, 0, 190), outline='white', width=6)
        f = F(96); tw = d.textlength(str(zahl), font=f); d.text((W / 2 - tw / 2, 322), str(zahl), font=f, fill='white')
    if unten: text_box(d, unten, 1440, 52, box=(0, 0, 0, 175), width=26)
    f = F(22); n = cfg.get('nachweis', ''); d.text((W - 30 - d.textlength(n, font=f), H - 60), n, font=f, fill=(255, 255, 255, 220))
    return Image.alpha_composite(im, ov).convert('RGB')

def times(wav):
    t = json.load(open(wav.rsplit('.', 1)[0] + '.json'))
    return [(a['start'] / TEMPO, a['end'] / TEMPO) for a in t] if isinstance(t[0], dict) else [(a / TEMPO, b / TEMPO) for a, b in t]

def dur(wav):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', wav])) / TEMPO

T = cfg.get('starren', 20); lead = 0.3
t1, t2 = times(cfg['teil1']), times(cfg['teil2'])
d2 = dur(cfg['teil2']); total = T + d2 + 0.8
u1, u2 = cfg['untertitel1'], cfg['untertitel2']
grau_ende = T + t2[cfg.get('grau_saetze', 2) - 1][1] + 0.6

def sub_at(t):
    if t < T:
        for (a, b), s in zip(t1, u1):
            if lead + a - 0.1 <= t < lead + b + 0.3: return s
        return None
    for (a, b), s in zip(t2, u2):
        if T + a - 0.1 <= t < T + b + 0.3: return s
    return None

# Einzelbilder nur bei Änderung erzeugen, dann per concat-Liste
segs, last, key0, start = [], None, None, 0.0
step = 0.1
t = 0.0
while t < total - 1e-6:
    if t < T: key = ('neg', T - int(t), sub_at(t))
    elif t < grau_ende: key = ('grau', None, sub_at(t))
    else: key = ('orig', None, sub_at(t))
    if key != key0:
        if key0 is not None: segs.append((key0, t - start))
        key0, start = key, t
    t = round(t + step, 3)
segs.append((key0, total - start))
lst = []
for i, ((art, zahl, sub), dauer) in enumerate(segs):
    if art == 'neg': im = frame(neg, 'Nur auf den Punkt schauen!', sub, zahl)
    elif art == 'grau': im = frame(grau, 'JETZT! Siehst du Farbe?', sub)
    else: im = frame(orig, 'So sieht er wirklich aus', sub, punkt=False)
    p = os.path.join(tmp, f'f{i:03d}.png'); im.save(p); lst.append(f"file '{os.path.abspath(p)}'\nduration {dauer:.3f}")
lst.append(f"file '{os.path.abspath(p)}'")
open(os.path.join(tmp, 'liste.txt'), 'w').write('\n'.join(lst))

a1 = f"[0:a]atempo={TEMPO},adelay={int(lead*1000)}|{int(lead*1000)}[a1]"
a2 = f"[1:a]atempo={TEMPO},adelay={int(T*1000)}|{int(T*1000)}[a2]"
ziel = os.path.join(out, 'video-reel.mp4')
mix, stumm = os.path.join(tmp, 'ton.wav'), os.path.join(tmp, 'bild.mp4')
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', cfg['teil1'], '-i', cfg['teil2'],
                '-filter_complex', f"{a1};{a2};[a1][a2]amix=inputs=2:duration=longest:normalize=0,apad[a]",
                '-map', '[a]', '-t', f'{total:.2f}', '-ar', '44100', mix], check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'liste.txt'),
                '-t', f'{total:.2f}', '-r', str(FPS), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', stumm], check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', stumm, '-i', mix, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', ziel], check=True)
subprocess.run(['cp', ziel, os.path.join(out, 'video-short.mp4')], check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', ziel, '-vf', f'fps=1/{max(1, total/12):.2f},scale=270:-1,tile=6x2', '-frames:v', '1', os.path.join(out, 'bogen.jpg')], check=True)
print(f'Nachbild-Video: {ziel} ({total:.1f} s, Umschalten bei {T} s, Original ab {grau_ende:.1f} s)')
