#!/usr/bin/env python3
"""Weltall-Video im 3D-Stil selbst erzeugen (Probe seit 12.12., Vorbild „Ab ins Weltall“, Wunsch des Nutzers).

Aufruf:  /tmp/cb/bin/python weltall3d.py <szenen.json>
  szenen.json: {"post": "<post-id>", "szenen": [ {"box": "9,9 STUNDEN", "koerper": [ {...}, ... ]}, ... ]}
  – genau eine Szene pro Satz in out/<post-id>/voice.txt (Stimme vorher mit stimme/sprechen.py aufnehmen → voice.wav + voice.json).
  Körper: {"tex": "jupiter", "x": 0.5, "y": 0.47, "r": 0.33, "tage": 0.41, "neigung": 3, "ringe": false,
           "sonne": false, "zoom": [1.0, 1.08], "umlauf": null}
    tex = Name in textures/2k_<tex>.jpg (Solar System Scope, CC BY 4.0), x/y = Mitte (Anteil von Breite/Höhe),
    r = Radius (Anteil der Breite), tage = Drehdauer in Erdentagen (negativ = rückwärts), neigung = Achsneigung in Grad,
    sonne = leuchtet selbst, zoom = Radius-Faktor am Anfang/Ende der Szene,
    umlauf = {"cx":0.5,"cy":0.47,"rx":0.33,"ry":0.12,"sek":6} lässt den Körper auf einer Ellipse kreisen.
  Drehgeschwindigkeit im Bild: eine Erddrehung = SEK_PRO_TAG Sekunden (Zeitraffer, so steht es auch klein im Bild).
Ergebnis: out/<post-id>/video-reel.mp4 (Instagram) und video-short.mp4 (YouTube) – fertig mit Stimme (Tempo 1,2),
Untertitel Wort für Wort, blauem Schlagwort-Kasten, Musik (video-music.json für den Nachweis), danach stimmcheck.py laufen lassen.
Alles kostenlos: eigene Berechnung (numpy) statt Bildgenerator, Texturen CC BY 4.0 mit Nachweis.
"""
import sys, os, json, math, subprocess, difflib, re
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SPEED = 1.2            # Sprechtempo wie bei allen anderen Videos
SEK_PRO_TAG = 8.0      # Zeitraffer: eine Erddrehung dauert im Bild 8 s
FONT = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
FONT_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
LICHT = np.array([-0.62, -0.30, 0.72]); LICHT /= np.linalg.norm(LICHT)

TEX = {}
def tex(name):
    if name not in TEX:
        im = Image.open(f'textures/2k_{name}.jpg').convert('RGB')
        TEX[name] = np.asarray(im, dtype=np.float32) / 255.0
    return TEX[name]

def sterne():
    """Sternenhimmel: Milchstraßen-Textur dunkel + einzelne helle Sterne, etwas größer als das Bild (für langsames Schwenken)."""
    im = Image.open('textures/2k_stars_milky_way.jpg').convert('RGB').resize((W + 400, int((W + 400) * 1024 / 2048) * 2))
    a = np.asarray(im, dtype=np.float32) / 255.0 * 0.55
    a = np.vstack([a, a[::-1]])[:H + 200, :, :] if a.shape[0] < H + 200 else a[:H + 200]
    rng = np.random.default_rng(7)
    for _ in range(260):
        y, x = rng.integers(0, a.shape[0]), rng.integers(0, a.shape[1]); b = rng.uniform(0.4, 1.0)
        a[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = np.maximum(a[max(0, y - 1):y + 2, max(0, x - 1):x + 2], b * 0.5)
        a[y, x] = b
    # leichter blauer Verlauf wie bei den Vorbildern
    grad = np.linspace(0.10, 0.02, a.shape[0])[:, None, None] * np.array([0.35, 0.5, 1.0])[None, None, :]
    return np.clip(a + grad, 0, 1)

def kugel(img, k, t, szene_t):
    """Zeichnet einen texturierten, beleuchteten Planeten (orthografische Projektion) in img."""
    zoom = k.get('zoom', [1.0, 1.0]); f = zoom[0] + (zoom[1] - zoom[0]) * szene_t
    R = k['r'] * W * f
    cx, cy = k['x'] * W, k['y'] * H
    if k.get('umlauf'):
        u = k['umlauf']; a = 2 * math.pi * t / u['sek']
        cx, cy = u['cx'] * W + u['rx'] * W * math.cos(a), u['cy'] * H + u['ry'] * W * math.sin(a)
    x0, x1 = int(max(0, cx - R - 2)), int(min(W, cx + R + 2)); y0, y1 = int(max(0, cy - R - 2)), int(min(H, cy + R + 2))
    if x1 <= x0 or y1 <= y0: return
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    nx, ny = (xs + 0.5 - cx) / R, (ys + 0.5 - cy) / R
    d2 = nx * nx + ny * ny; inside = d2 < 1.0
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    # Achsneigung: Bild um die Blickachse drehen
    g = math.radians(k.get('neigung', 0)); cg, sg = math.cos(g), math.sin(g)
    ax, ay = nx * cg + ny * sg, -nx * sg + ny * cg
    tage = k.get('tage', 1.0)
    phase = 0.0 if not tage else 2 * math.pi * t / (abs(tage) * SEK_PRO_TAG) * (1 if tage > 0 else -1)
    phase += k.get('start', 0.0)
    lon = (np.arctan2(ax, nz) + phase) % (2 * math.pi)
    lat = np.arcsin(np.clip(-ay, -1, 1))
    T = tex(k['tex']); th, tw = T.shape[:2]
    u = (lon / (2 * math.pi) * (tw - 1)).astype(np.int32); v = ((0.5 - lat / math.pi) * (th - 1)).astype(np.int32)
    col = T[v, u]
    if k.get('sonne'):
        shade = 1.05 - 0.25 * (1 - nz)[..., None]       # Randverdunklung
        col = np.clip(col * shade * 1.15, 0, 1)
    else:
        l = k.get('licht', LICHT)
        dot = nx * l[0] + ny * l[1] + nz * l[2]
        shade = np.clip(dot * 1.05, 0, 1) ** 0.8 * 0.97 + 0.03
        rim = (1 - nz) ** 3 * 0.35                        # Atmosphären-Saum
        col = np.clip(col * shade[..., None] + rim[..., None] * np.array(k.get('saum', [0.45, 0.65, 1.0])) * np.clip(dot + 0.3, 0, 1)[..., None], 0, 1)
    # weiche Kante
    alpha = np.clip((1 - np.sqrt(d2)) * R * 1.2, 0, 1)[..., None] * inside[..., None]
    sub = img[y0:y1, x0:x1]
    sub[:] = sub * (1 - alpha) + col * alpha

def glanz(img, k, szene_t, staerke=0.55):
    """Leuchten um Sonne/Planet (vor dem Planeten gezeichnet)."""
    zoom = k.get('zoom', [1.0, 1.0]); f = zoom[0] + (zoom[1] - zoom[0]) * szene_t
    R = k['r'] * W * f; cx, cy = k['x'] * W, k['y'] * H
    rr = R * (2.6 if k.get('sonne') else 1.35)
    x0, x1 = int(max(0, cx - rr)), int(min(W, cx + rr)); y0, y1 = int(max(0, cy - rr)), int(min(H, cy + rr))
    if x1 <= x0 or y1 <= y0: return
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2) / R
    farbe = np.array([1.0, 0.75, 0.3]) if k.get('sonne') else np.array(k.get('saum', [0.45, 0.65, 1.0]))
    g = np.clip(1 - (d - 1) / (rr / R - 1), 0, 1) ** 2.2 * (d > 0.98) * (staerke if not k.get('sonne') else 0.95)
    img[y0:y1, x0:x1] = np.clip(img[y0:y1, x0:x1] + g[..., None] * farbe * 0.6, 0, 1)

def ringe(img, k, szene_t, vorne):
    """Saturnringe: flache Ellipse, hintere Hälfte vor dem Planeten zeichnen, vordere danach."""
    zoom = k.get('zoom', [1.0, 1.0]); f = zoom[0] + (zoom[1] - zoom[0]) * szene_t
    R = k['r'] * W * f; cx, cy = k['x'] * W, k['y'] * H
    rin, rout, incl = 1.24, 2.27, 0.32
    x0, x1 = int(max(0, cx - R * rout)), int(min(W, cx + R * rout)); y0, y1 = int(max(0, cy - R * rout * incl - 2)), int(min(H, cy + R * rout * incl + 2))
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g = math.radians(k.get('neigung', 0)); cg, sg = math.cos(g), math.sin(g)
    dx, dy = (xs - cx) / R, (ys - cy) / R
    ux, uy = dx * cg + dy * sg, -dx * sg + dy * cg
    r = np.sqrt(ux ** 2 + (uy / incl) ** 2)
    m = (r > rin) & (r < rout) & ((uy > 0) if vorne else (uy <= 0))
    if not vorne:   # hinterer Teil wird vom Planeten verdeckt
        m &= (dx ** 2 + dy ** 2) > 1.0
    ring = np.asarray(Image.open('textures/2k_saturn_ring_alpha.png').convert('RGBA'), dtype=np.float32)[0] / 255.0
    idx = np.clip(((r - rin) / (rout - rin) * (ring.shape[0] - 1)).astype(np.int32), 0, ring.shape[0] - 1)
    c = ring[idx]; a = c[..., 3] * m * 0.9
    hell = 0.85 if vorne else 0.6
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a[..., None]) + (c[..., :3] * hell) * a[..., None]

PX_PRO_M = 180   # Maßstab der Sprung-Figur: 1 m = 180 Pixel (Figur 1,7 m groß)

def springer(fr, sp, t, szene_start):
    """Strichfigur, die auf einer Oberfläche (sp["boden"] = y-Pixel) immer wieder sp["h"] Meter hoch springt,
    mit gestrichelter Linie und Höhenangabe am höchsten Punkt. Gleiche Flugzeit für alle Höhen (nur Anschauung, kein Zeitmaßstab)."""
    d = ImageDraw.Draw(fr); boden = sp.get('boden', 1380); x = W // 2 + int(sp.get('dx', 0))
    hpx = sp['h'] * PX_PRO_M; zyklus = 1.9; tt = (t - szene_start) % zyklus
    if 0.35 <= tt <= 1.55:                       # in der Luft: Parabel
        u = (tt - 0.35) / 1.2; y_off = 4 * hpx * u * (1 - u); hocke = 0
    else:
        y_off = 0; hocke = 14 if tt < 0.35 and tt > 0.12 else 0
    gross = 1.7 * PX_PRO_M; fuss = boden - y_off
    kopf_r = gross * 0.11; huefte = fuss - gross * 0.48 + hocke; schulter = fuss - gross * 0.80 + hocke
    w = 11; weiss = (255, 255, 255, 255)
    # Linie + Beschriftung am Gipfel
    gipfel = boden - hpx
    for xx in range(x - 260, x + 260, 34): d.line([(xx, gipfel), (xx + 18, gipfel)], fill=(255, 225, 77, 230), width=5)
    lab = textbild(sp.get('label', ''), 46, FONT, (255, 225, 77))
    fr.alpha_composite(lab, (x + 200, int(gipfel - lab.height + 8)))
    # Figur
    d.line([(x, huefte), (x, schulter)], fill=weiss, width=w)
    beine = 26 if y_off > 0 else 34
    d.line([(x, huefte), (x - beine, fuss)], fill=weiss, width=w); d.line([(x, huefte), (x + beine, fuss)], fill=weiss, width=w)
    arm = -60 if y_off > 0 else 30
    d.line([(x, schulter + 20), (x - 55, schulter + 20 + arm)], fill=weiss, width=w); d.line([(x, schulter + 20), (x + 55, schulter + 20 + arm)], fill=weiss, width=w)
    d.ellipse([x - kopf_r, schulter - 2 * kopf_r - 6, x + kopf_r, schulter - 6], outline=weiss, width=w)

def textbild(text, groesse, font=FONT, farbe=(255, 255, 255), kasten=None, pad=(26, 14), schatten=True):
    fnt = ImageFont.truetype(font, groesse)
    bb = fnt.getbbox(text); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    im = Image.new('RGBA', (tw + 2 * pad[0] + 20, th + 2 * pad[1] + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kasten:
        d.rectangle([10, 10, 10 + tw + 2 * pad[0], 10 + th + 2 * pad[1]], fill=kasten)
        d.rectangle([14, 14 + th + 2 * pad[1], 14 + tw + 2 * pad[0], 16 + th + 2 * pad[1]], fill=(10, 40, 90, 255))
    elif schatten:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((10 + pad[0] - bb[0], 10 + pad[1] - bb[1] + 3), text, font=fnt, fill=(0, 0, 0, 230))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im)
    d.text((10 + pad[0] - bb[0], 10 + pad[1] - bb[1]), text, font=fnt, fill=farbe)
    return im

def wortzeiten(wav, saetze, voice_json):
    """Wortzeiten (in Sekunden der Originalaufnahme): Whisper-Wörter je Satzfenster, auf die echten Wörter verteilt."""
    from faster_whisper import WhisperModel
    m = WhisperModel('small', device='cpu', compute_type='int8')
    import tempfile, soundfile as sf
    tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', wav, '-ac', '1', '-ar', '16000', tmp], check=True)
    a, _ = sf.read(tmp); os.remove(tmp)
    segs, _ = m.transcribe(a.astype(np.float32), language='de', word_timestamps=True)
    ww = [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]
    out = []
    for s, v in zip(saetze, voice_json):
        echt = s.split()
        drin = [w for w in ww if w[0] >= v['start'] - 0.15 and w[1] <= v['end'] + 0.25]
        if len(drin) == len(echt):
            out += [(a, b, e) for (a, b, _), e in zip(drin, echt)]
        else:   # Anzahl weicht ab → nach Buchstaben verteilen
            n = sum(len(e) + 2 for e in echt); t = v['start']; dauer = v['end'] - v['start']
            for e in echt:
                d = dauer * (len(e) + 2) / n; out.append((t, t + d, e)); t += d
    return out

def main():
    cfg = json.load(open(sys.argv[1]))
    pid = cfg['post']; od = f'out/{pid}'
    saetze = [l.strip() for l in open(f'{od}/voice.txt', encoding='utf-8') if l.strip()]
    vj = json.load(open(f'{od}/voice.json'))
    szenen = cfg['szenen']
    assert len(szenen) == len(saetze) == len(vj), f'{len(szenen)} Szenen, {len(saetze)} Sätze, {len(vj)} Zeiten – müssen gleich sein'
    anzeige = cfg.get('untertitel') or saetze           # Untertitel mit Ziffern (wie voiceText)
    lead = 0.15
    dauer = vj[-1]['end'] / SPEED + lead + 0.9
    wz = wortzeiten(f'{od}/voice.wav', anzeige, vj)
    grenzen = [v['start'] / SPEED + lead for v in vj] + [dauer]
    grenzen[0] = 0.0
    bg = sterne()
    box_cache, wort_cache = {}, {}
    fuss = textbild(cfg.get('fuss', 'Texturen: Solar System Scope (CC BY 4.0) · Zeitraffer, nicht maßstabsgetreu'), 20, FONT_B, (235, 235, 235))
    marke = textbild('@krass.erforscht', 28, FONT_B, (235, 235, 235))
    roh = f'{od}/weltall-roh.mp4'
    ff = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', roh], stdin=subprocess.PIPE)
    n = int(dauer * FPS)
    for i in range(n):
        t = i / FPS
        si = max(j for j in range(len(szenen)) if grenzen[j] <= t)
        sz = szenen[si]; st = (t - grenzen[si]) / max(0.1, grenzen[si + 1] - grenzen[si])
        oy = int(100 + 80 * math.sin(t / 9)); ox = int(200 + 150 * math.sin(t / 13))
        img = bg[oy:oy + H, ox:ox + W].copy()
        for k in sz['koerper']:
            glanz(img, k, st)
        # Körper auf der Umlaufbahn „hinter“ dem Zentrum (obere Bahnhälfte) zuerst zeichnen, damit sie verdeckt werden
        hinten = lambda k: bool(k.get('umlauf')) and math.sin(2 * math.pi * t / k['umlauf']['sek']) < 0
        for k in sorted(sz['koerper'], key=lambda k: 0 if hinten(k) else 1):
            if k.get('ringe'): ringe(img, k, st, False)
            kugel(img, k, t, st)
            if k.get('ringe'): ringe(img, k, st, True)
        fr = Image.fromarray((img * 255).astype(np.uint8)).convert('RGBA')
        # Schlagwort-Kasten (springt beim Szenenwechsel kurz auf)
        if sz.get('box'):
            if sz['box'] not in box_cache: box_cache[sz['box']] = textbild(sz['box'], 64, FONT, (255, 255, 255), kasten=(31, 111, 209, 255))
            b = box_cache[sz['box']]; s = min(1.0, 0.75 + (t - grenzen[si]) * 2.5)
            bb = b.resize((max(1, int(b.width * s)), max(1, int(b.height * s))))
            fr.alpha_composite(bb, (W // 2 - bb.width // 2, int(H * 0.215) - bb.height // 2))
        # Untertitel: ein Wort (kurze Wörter zu zweit) unter dem Planeten
        tt = (t - lead) * SPEED
        akt = [w for w in wz if w[0] - 0.05 <= tt <= w[1] + 0.12]
        if akt:
            j = wz.index(akt[-1]); wort = wz[j][2]
            if len(wort) <= 3 and j + 1 < len(wz) and wz[j + 1][0] - wz[j][1] < 0.3: wort = wort + ' ' + wz[j + 1][2]
            if wort not in wort_cache:
                hl = bool(re.search(r'\d', wort))
                wort_cache[wort] = textbild(wort, 74, FONT, (255, 225, 77) if hl else (255, 255, 255))
            wi = wort_cache[wort]
            fr.alpha_composite(wi, (W // 2 - wi.width // 2, int(H * cfg.get('untertitel_y', 0.74)) - wi.height // 2))
        if sz.get('springer'): springer(fr, sz['springer'], t, grenzen[si])
        for k in sz['koerper']:          # "markieren": gelber Ring um sehr kleine Körper (z. B. die Erde neben der Sonne)
            if k.get('markieren'):
                d = ImageDraw.Draw(fr); cx, cy = k['x'] * W, k['y'] * H; rr = 34
                d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(255, 225, 77, 255), width=5)
                lab = textbild(k['markieren'], 40, FONT, (255, 225, 77)); fr.alpha_composite(lab, (int(cx - lab.width / 2), int(cy + rr + 4)))
        fr.alpha_composite(marke, (26, H - 330))
        fr.alpha_composite(fuss, (26, H - 330 + marke.height - 6))
        ff.stdin.write(np.asarray(fr.convert('RGB')).tobytes())
        if i % 300 == 0: print(f'  Bild {i}/{n}', flush=True)
    ff.stdin.close(); ff.wait()
    # Ton: Stimme (Tempo 1,2) + leise Musik, wie video-reel.js
    musik = cfg.get('musik_datei'); mj = cfg.get('musik_json')
    # erst den Ton als WAV mischen, dann zum Bild legen (in einem Schritt kam am 12.12. nur 0,02 s Ton heraus)
    ton = f'{od}/weltall-ton.wav'; vt = f'{od}/weltall-stimme.wav'
    # Stimme auf Tempo 1,2 bringen und DANACH Knackser entfernen (das Zeitstrecken kann neue Klicks erzeugen, Befund 12.12.)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', f'{od}/voice.wav', '-af',
                    f'atempo={SPEED},adelay={int(lead*1000)},aresample=44100,apad=pad_dur={dauer:.2f}', '-ac', '1', '-t', f'{dauer:.2f}', vt], check=True)
    subprocess.run([sys.executable, 'stimmcheck.py', '--reparieren', vt], check=True)
    cmd = ['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', vt]
    fil = '[0:a]pan=stereo|c0=c0|c1=c0[voc]'
    if musik:
        cmd += ['-i', musik]
        fil += f';[1:a]atrim=0:{dauer:.2f},volume=0.07,afade=t=in:d=0.6,afade=t=out:st={dauer-1.2:.2f}:d=1.2,aformat=sample_rates=44100:channel_layouts=stereo[mus];[voc][mus]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5:LRA=11,alimiter=limit=0.89:level=false[a]'  # seit 15.12.: ohne Lautheits-Ausgleich übersteuerte die Mischung (Verzerrung)
    else:
        fil += ';[voc]loudnorm=I=-15:TP=-1.5:LRA=11,alimiter=limit=0.89:level=false[a]'
    subprocess.run(cmd + ['-filter_complex', fil, '-map', '[a]', '-ar', '44100', '-t', f'{dauer:.2f}', ton], check=True)
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-loglevel', 'error', '-i', roh, '-i', ton, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '160k', '-t', f'{dauer:.2f}', f'{od}/video-reel.mp4'], check=True)
    os.remove(ton); os.remove(vt)
    subprocess.run(['cp', f'{od}/video-reel.mp4', f'{od}/video-short.mp4'], check=True)
    if mj: json.dump(mj, open(f'{od}/video-music.json', 'w'), ensure_ascii=False, indent=1)
    json.dump({'version': 3, 'weltall3d': True}, open(f'{od}/video-layout.json', 'w'))
    os.remove(roh)
    print(f'fertig: {od}/video-reel.mp4 ({dauer:.1f} s) – jetzt stimmcheck.py laufen lassen')

if __name__ == '__main__':
    main()
