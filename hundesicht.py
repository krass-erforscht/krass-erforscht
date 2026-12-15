#!/usr/bin/env python3
"""„So sieht dein Hund die Welt“ – Farbsicht-Simulation als Clip (seit 15.12.).

Aufruf:  python3 hundesicht.py <foto.jpg> <ziel.mp4> [dauer=3.4] [fokus=0.5]
Ergebnis: 1080×1920-Clip ohne Ton: erst das normale Foto, dann wischt eine Linie von links nach rechts und dahinter
erscheint die Hunde-Ansicht (Beschriftung „So siehst du“ / „So sieht dein Hund“). Danach wie gewohnt mit clips.js zusammensetzen.

Wissenschaftliche Grundlage: Hunde haben zwei Zapfentypen (Gipfel ca. 429 und 555 nm, Neitz, Geist & Jacobs 1989, Visual Neuroscience)
und reagieren in Farbtests wie rot-grün-farbenblinde Menschen (Siniscalchi et al. 2017, Royal Society Open Science).
Simuliert wird deshalb eine Deuteranopie (Matrix nach Machado, Oliveira & Fernandes 2009, Schweregrad 1,0) im linearen RGB-Raum.
Das ist eine Annäherung – im Bild und in der Caption als „Simulation“ kennzeichnen.
"""
import sys, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
DEUT = np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]])

def lin(a): return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)
def srgb(a): return np.where(a <= 0.0031308, a * 12.92, 1.055 * np.clip(a, 0, None) ** (1 / 2.4) - 0.055)

def hund(img):
    a = np.asarray(img, dtype=np.float32) / 255.0
    l = lin(a) @ DEUT.T
    return Image.fromarray((np.clip(srgb(np.clip(l, 0, 1)), 0, 1) * 255).astype(np.uint8))

def portrait(img, fokus):
    s = max(W / img.width, H / img.height)
    img = img.resize((int(img.width * s + 0.5), int(img.height * s + 0.5)), Image.LANCZOS)
    x = int((img.width - W) * fokus); y = (img.height - H) // 2
    return img.crop((x, y, x + W, y + H))

def chip(text):
    f = ImageFont.truetype(FONT, 50); b = f.getbbox(text)
    im = Image.new('RGBA', (b[2] - b[0] + 44, b[3] - b[1] + 30), (31, 111, 209, 235))
    ImageDraw.Draw(im).text((22 - b[0], 15 - b[1]), text, font=f, fill=(255, 255, 255)); return im

def main():
    src, out = sys.argv[1], sys.argv[2]
    dauer = float(sys.argv[3]) if len(sys.argv) > 3 else 3.4
    fokus = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
    normal = portrait(Image.open(src).convert('RGB'), fokus); hs = hund(normal)
    a, b = np.asarray(normal), np.asarray(hs)
    du, hd = chip('So siehst du'), chip('So sieht dein Hund')
    sim = ImageFont.truetype(FONT, 26)
    ff = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    n = int(dauer * FPS)
    for i in range(n):
        u = i / max(1, n - 1)
        x = int(np.clip((u - 0.25) / 0.45, 0, 1) * W)      # Wischlinie: ab 25 % der Szene, fertig bei 70 %
        fr = a.copy(); fr[:, :x] = b[:, :x]
        im = Image.fromarray(fr).convert('RGBA'); d = ImageDraw.Draw(im)
        if 0 < x < W: d.rectangle([x - 3, 0, x + 3, H], fill=(255, 255, 255, 255))
        lab = hd if x > W / 2 else du
        im.alpha_composite(lab, (W // 2 - lab.width // 2, 470))
        if x > 0: d.text((24, H - 360), 'Simulation (Rot-Grün)', font=sim, fill=(255, 255, 255, 200))
        ff.stdin.write(np.asarray(im.convert('RGB')).tobytes())
    ff.stdin.close(); ff.wait()
    print(f'{out} ({dauer} s)')

if __name__ == '__main__':
    main()
