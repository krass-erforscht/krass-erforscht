#!/usr/bin/env python3
"""Video „abhören“ (seit 16.12., Wunsch des Nutzers: „überlege dir etwas, wie du ein Video anhören kannst“).

Aufruf:  /tmp/cb/bin/python abhoeren.py <video.mp4> [ausgabe-ordner]
Liefert zwei Dinge, die zusammen mit stimmcheck.py vor jedem Post angeschaut werden:
 1. <ordner>/<name>-spektrogramm.png – der Ton als Bild („Hören mit den Augen“), 10 s pro Zeile, 0–16 kHz.
    So sieht man: Knackser = senkrechte helle Striche über alle Höhen; Rauschen/Zischen = heller Schleier oben
    (über 6 kHz) auch in Sprechpausen; Übersteuerung/Verzerrung = verschmierte Obertöne und rote Markierungen
    „CLIP“; Brummen = waagerechte Linie ganz unten; Pausen sollten dunkel sein.
    Rote Striche unten = Stellen am Anschlag, gelbe Striche = Stellen, die das Geräusch-Modell meldet.
 2. Geräusch-Erkennung mit dem Audio Spectrogram Transformer (MIT, trainiert auf Googles AudioSet, läuft lokal und kostenlos):
    je 1-s-Fenster die Wahrscheinlichkeit für Rauschen, statisches Rauschen, Verzerrung, weißes/rosa Rauschen,
    Knistern, Klicken, Brummen, Summen. Ausgabe der auffälligen Stellen; Exit-Code 1, wenn eine Stelle über der Grenze liegt.
"""
import sys, os, subprocess, tempfile, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont

STOER = {'Noise': 0.30, 'Static': 0.20, 'Distortion': 0.20, 'White noise': 0.20, 'Pink noise': 0.20, 'Crackle': 0.20,
         'Clicking': 0.30, 'Hum': 0.25, 'Mains hum': 0.20, 'Buzz': 0.25, 'Environmental noise': 0.30}
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

def lade(f, sr):
    tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f, '-vn', '-ac', '1', '-ar', str(sr), tmp], check=True)
    import soundfile as sf
    a, _ = sf.read(tmp); os.remove(tmp); return a.astype(np.float32)

def farbe(v):
    """0..1 → schwarz-lila-orange-gelb (ähnlich 'inferno')."""
    stops = np.array([[0, 0, 0], [40, 10, 90], [140, 30, 110], [230, 90, 40], [250, 230, 100], [255, 255, 230]], float)
    x = np.clip(v, 0, 1) * (len(stops) - 1); i = np.minimum(x.astype(int), len(stops) - 2); t = (x - i)[..., None]
    return (stops[i] * (1 - t) + stops[i + 1] * t).astype(np.uint8)

def spektrogramm(a, sr, out, marken_rot, marken_gelb, titel):
    n, hop = 2048, 256
    win = np.hanning(n).astype(np.float32)
    frames = 1 + max(0, (len(a) - n) // hop)
    idx = np.arange(n)[None, :] + hop * np.arange(frames)[:, None]
    S = np.abs(np.fft.rfft(a[idx] * win, axis=1)).T          # freq × zeit
    fmax = 16000; S = S[: int(fmax / (sr / 2) * S.shape[0])]
    db = 20 * np.log10(S + 1e-9); db = np.clip((db - (db.max() - 80)) / 80, 0, 1)
    px_s, zeile_s, hz = 160, 10, 260
    img_cols = int(frames * hop / sr * px_s) + 1
    # auf Bildbreite skalieren
    spec = Image.fromarray(farbe(db[::-1])).resize((img_cols, hz))
    zeilen = int(np.ceil(len(a) / sr / zeile_s))
    W = zeile_s * px_s + 60; H = zeilen * (hz + 34) + 40
    im = Image.new('RGB', (W, H), (20, 20, 24)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, 14)
    d.text((10, 10), titel, font=ImageFont.truetype(FONT, 18), fill=(255, 255, 255))
    for z in range(zeilen):
        x0 = z * zeile_s * px_s; y = 40 + z * (hz + 34)
        im.paste(spec.crop((x0, 0, min(img_cols, x0 + zeile_s * px_s), hz)), (50, y))
        for khz in (0, 4, 8, 12, 16): d.text((4, y + hz - int(khz / 16 * hz) - 8), f'{khz}k', font=f, fill=(180, 180, 180))
        for s in range(zeile_s + 1):
            t = z * zeile_s + s; xx = 50 + s * px_s
            d.line([(xx, y + hz), (xx, y + hz + 6)], fill=(200, 200, 200)); d.text((xx - 6, y + hz + 8), f'{t}s', font=f, fill=(200, 200, 200))
        for t in marken_rot:
            if z * zeile_s <= t < (z + 1) * zeile_s: xx = 50 + (t - z * zeile_s) * px_s; d.line([(xx, y + hz - 18), (xx, y + hz)], fill=(255, 40, 40), width=3)
        for t, lab in marken_gelb:
            if z * zeile_s <= t < (z + 1) * zeile_s:
                xx = 50 + (t - z * zeile_s) * px_s; d.rectangle([xx, y, xx + px_s, y + 4], fill=(255, 220, 0)); d.text((xx + 2, y + 6), lab, font=f, fill=(255, 220, 0))
    im.save(out)

def geraeusche(a16):
    """AST je 1-s-Schritt auf 2-s-Fenstern → Liste (zeit, label, wahrscheinlichkeit) über den Grenzen + Maxima je Label."""
    import torch
    from transformers import ASTFeatureExtractor, ASTForAudioClassification
    name = 'MIT/ast-finetuned-audioset-10-10-0.4593'
    fe = ASTFeatureExtractor.from_pretrained(name); m = ASTForAudioClassification.from_pretrained(name).eval()
    lab2id = {v: int(k) for k, v in m.config.id2label.items()}
    treffer, maxima = [], {k: 0.0 for k in STOER}
    for s0 in range(0, max(1, len(a16) - 16000 + 1), 16000):
        seg = a16[s0:s0 + 32000]
        if len(seg) < 8000: break
        with torch.no_grad():
            p = torch.sigmoid(m(**fe(seg, sampling_rate=16000, return_tensors='pt')).logits)[0]
        for lab, grenze in STOER.items():
            v = float(p[lab2id[lab]]); maxima[lab] = max(maxima[lab], v)
            if v >= grenze: treffer.append((s0 / 16000, lab, v))
    return treffer, maxima

def main():
    vid = sys.argv[1]; od = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(vid)
    os.makedirs(od, exist_ok=True)
    name = os.path.basename(os.path.dirname(vid)) + '-' + os.path.splitext(os.path.basename(vid))[0]
    a44 = lade(vid, 44100); a16 = lade(vid, 16000) if '--modell' in sys.argv else None
    voll = np.flatnonzero(np.abs(a44) > 0.985) / 44100.0
    rot = sorted(set(np.round(voll, 1)))
    # Geräusch-Modell nur auf Wunsch (--modell): am 16.12. getestet – bei Sprache mit kurzen Störungen schlägt es nicht an,
    # die Hochton-Messung (gelb) und das Spektrogramm sind deutlich aussagekräftiger.
    treffer, maxima = geraeusche(a16) if '--modell' in sys.argv else ([], {})
    n, hop = 1024, 441; fr = np.fft.rfftfreq(n, 1 / 44100); band = (fr >= 13500) & (fr <= 16000); w = np.hanning(n)
    for i in range(0, len(a44) - n, hop):
        if 10 * np.log10((np.abs(np.fft.rfft(a44[i:i + n] * w)) ** 2)[band].sum() + 1e-12) > -8: treffer.append((i / 44100, 'Fremdgeräusch', 1.0))
    gelb = [(t, lab) for t, lab, v in treffer]
    png = os.path.join(od, f'{name}-spektrogramm.png')
    spektrogramm(a44, 44100, png, rot, gelb, f'{name}  ·  rot = Übersteuerung ({len(voll)} Stellen)  ·  gelb = Fremdgeräusch (bis 16 kHz)')
    print(f'Spektrogramm: {png}')
    if maxima: print('Geräusch-Modell, Höchstwerte: ' + ', '.join(f'{k} {v:.2f}' for k, v in sorted(maxima.items(), key=lambda x: -x[1])[:6]))
    gezeigt = -9
    for t, lab, v in treffer:
        if t - gezeigt > 0.3: print(f'  AUFFÄLLIG bei {t:.1f} s: {lab}'); gezeigt = t
    if len(voll) > 3: print(f'  AUFFÄLLIG: {len(voll)} Stellen am Anschlag (Übersteuerung)')
    json.dump({'treffer': treffer, 'maxima': maxima, 'uebersteuert': int(len(voll))}, open(os.path.join(od, f'{name}-abhoeren.json'), 'w'))
    sys.exit(1 if treffer or len(voll) > 3 else 0)

if __name__ == '__main__':
    main()
