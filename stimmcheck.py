#!/usr/bin/env python3
"""Hörprüfung eines fertigen Videos VOR dem Posten (Wunsch des Nutzers, 11.12.: „immer prüfen, ob die Stimme ohne Probleme läuft –
manchmal ist ein Abhaken oder ein Ton zu hören, der da nicht reingehört“).

  /tmp/cb/bin/python stimmcheck.py <video.mp4> <post.json | text.txt> [--kurz N]

Prüft:
  1. Knackser/Klicks: plötzliche, sehr kurze Sprünge im Ton (typisch an harten Schnitten).
  2. Fremde Wörter/Geräusche: was die Spracherkennung hört, aber nicht im Text steht (z. B. „Gas Hallen“ nach einem Satz).
  3. Fehlende Wörter: Textstellen, die in der Aufnahme nicht vorkommen.
  4. Ende: letztes Wort vollständig und danach mindestens 0,5 s Ruhe.
Ausgabe: Bericht; Rückgabewert 0 = in Ordnung, 1 = Problem gefunden (dann NICHT posten).
Bei Klicks: /tmp/cb/bin/python stimmcheck.py --reparieren out/<id>/voice.wav (bzw. geschichten/<name>/stimme.wav), Video neu bauen, erneut prüfen.
Bei fremden/fehlenden Wörtern: Satz umformulieren und neu aufnehmen (NUR=auto).
"""
import json, re, subprocess, sys, tempfile, os, difflib
import numpy as np

ZAHL = {'null': 0, 'eins': 1, 'ein': 1, 'eine': 1, 'zwei': 2, 'drei': 3, 'vier': 4, 'fünf': 5, 'sechs': 6, 'sieben': 7, 'acht': 8, 'neun': 9, 'zehn': 10}

def norm(t):
    t = re.sub(r'[\u00a0\u202f\u2009]', ' ', t.lower().replace('ß', 'ss'))   # schmale/feste Leerzeichen in Zahlen wie „300 000“
    t = re.sub(r'(\d)[.,](\d)', r'\1\2', t)                # 9,58 / 1.022 → 958 / 1022
    t = re.sub(r'(\d) (\d{3})\b', r'\1\2', t)             # „300 000“ (so schreibt Whisper große Zahlen) → 300000
    t = re.sub(r'[^a-zäöü0-9 ]+', ' ', t)
    return [w for w in t.split() if w]

def expected(path, kurz):
    if path.endswith('.json'):
        p = json.load(open(path)); v = p.get('video', {})
        lines = v.get('voice') or []; alt = v.get('voiceText') or lines
    else:
        lines = [l.strip() for l in open(path, encoding='utf-8') if l.strip()]; alt = lines
    if kurz: lines, alt = lines[:kurz], alt[:kurz]
    return ' '.join(lines), ' '.join(alt)

def load_audio(video, sr=16000):
    tmp = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vn', '-ac', '1', '-ar', str(sr), tmp], check=True)
    import soundfile as sf
    a, sr = sf.read(tmp); os.remove(tmp)
    return a.astype(np.float32), sr

def clicks(a, sr):
    """Hörbare Knackser: ein Sprung von Sample zu Sample, der entweder absolut sehr groß ist (≥ 0,5 – in Sprache kommen
    höchstens ≈ 0,35 vor) oder deutlich größer als der Ton in den 10 ms davor und danach (Klick in ruhiger Umgebung).
    Harte Konsonanten (p, t, k) liegen darunter (geeicht am 11.12. mit echten Videos und eingebauten Test-Klicks)."""
    d = np.abs(np.diff(a))
    cand = np.where(d >= 0.15)[0]
    out, last = [], -1.0
    g, w = int(sr * 0.002), int(sr * 0.012)
    for i in cand:
        t = i / sr
        if t - last < 0.15: continue
        pre = np.abs(a[max(0, i - w):max(0, i - g)]).max(initial=0)
        post = np.abs(a[i + g:i + w]).max(initial=0)
        # Konsonanten-Explosion (t, k, p nach kurzer Pause) wird sofort von Stimme gefolgt – ein Klick steht allein:
        # in den 20–80 ms danach bleibt es leise
        after = a[i + int(sr * 0.02):i + int(sr * 0.08)]
        isoliert = after.size and np.sqrt(np.mean(after ** 2)) < 0.012
        if d[i] >= 0.5 or (d[i] > 2.5 * max(pre, post, 1e-4) and isoliert):
            out.append(round(t, 2)); last = t
    return out

def reparieren(wav):
    """Klicks in der Sprachaufnahme leise schalten. Seit 15.12.: weiche Kosinus-Blende (20 ms aus, 8 ms Stille, 8 ms ein) statt
    eines 10-ms-Lochs – sonst entstand am Rand des Lochs manchmal ein neuer Klick (Satzenden mit hartem Schnitt).
    Bis zu 3 Durchgänge, bis keine Klicks mehr gefunden werden. Klicks stehen in Pausen/Satzenden, hörbar geht nichts verloren."""
    import soundfile as sf
    a, sr = sf.read(wav)
    alle = []
    for _ in range(3):
        tmp = tempfile.mktemp(suffix='.wav')        # gemessen wird wie bei der Prüfung mit 16 kHz (dafür sind die Schwellen geeicht)
        sf.write(tmp, a, sr)
        tmp16 = tempfile.mktemp(suffix='.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-ac', '1', '-ar', '16000', tmp16], check=True)
        m16, _ = sf.read(tmp16); os.remove(tmp); os.remove(tmp16)
        ks = clicks(m16.astype(np.float32), 16000)
        if not ks: break
        for t in ks:
            i = int(t * sr); aus, still, ein = int(sr * 0.020), int(sr * 0.008), int(sr * 0.008)
            lo, hi = max(0, i - aus), min(len(a), i + still + ein)
            env = np.ones(hi - lo)
            k = i - lo
            env[:k] = 0.5 * (1 + np.cos(np.linspace(0, np.pi, k))) if k > 0 else env[:k]
            env[k:k + still] = 0
            r = hi - lo - k - still
            if r > 0: env[k + still:] = 0.5 * (1 - np.cos(np.linspace(0, np.pi, r)))
            a[lo:hi] = (a[lo:hi].T * env).T
        alle += ks
    sf.write(wav, a, sr)
    print(f'{len(alle)} Klick(s) entfernt in {wav}: {alle}')

def main():
    if len(sys.argv) >= 3 and sys.argv[1] == '--reparieren': reparieren(sys.argv[2]); return
    if len(sys.argv) < 3: print(__doc__); sys.exit(2)
    video, src = sys.argv[1], sys.argv[2]
    kurz = int(sys.argv[sys.argv.index('--kurz') + 1]) if '--kurz' in sys.argv else 0
    text_a, text_b = expected(src, kurz)
    a, sr = load_audio(video)
    dur = len(a) / sr
    from faster_whisper import WhisperModel
    m = WhisperModel('small', compute_type='int8')
    segs, _ = m.transcribe(a, language='de', word_timestamps=True, vad_filter=False)
    words = [w for s in segs for w in (s.words or [])]
    # Whisper zerlegt große Zahlen oft in zwei „Wörter“ („300“ + „.000“) – wieder zusammenfügen
    merged = []
    for w in words:
        if merged and re.match(r'^[.,]\d', w.word.strip()) and re.search(r'\d$', merged[-1][0]):
            merged[-1] = (merged[-1][0] + w.word.strip(), merged[-1][1], w.end)
        else: merged.append((w.word, w.start, w.end))
    heard = [(norm(t), s0, e0) for t, s0, e0 in merged]
    heard_tokens = [(t, s, e) for ts, s, e in heard for t in ts]
    probleme = []

    # 2./3. Abgleich mit beiden Textfassungen (ausgeschriebene Zahlen und Ziffern), die bessere zählt
    def compare(text):
        exp = norm(text); got = [t for t, _, _ in heard_tokens]
        sm = difflib.SequenceMatcher(None, exp, got, autojunk=False)
        extra, missing = [], []
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == 'insert': extra.append((' '.join(got[j1:j2]), heard_tokens[j1][1]))
            elif op == 'delete': missing.append(' '.join(exp[i1:i2]))
            elif op == 'replace':
                # Ersetzungen gleicher Länge sind meist nur andere Schreibweise (Zahlen, Namen) – nur deutlich längere Einschübe melden
                if (j2 - j1) - (i2 - i1) >= 2: extra.append((' '.join(got[j1:j2]), heard_tokens[j1][1]))
                if (i2 - i1) - (j2 - j1) >= 3: missing.append(' '.join(exp[i1:i2]))
        return sm.ratio(), extra, missing
    r1, e1, mi1 = compare(text_a); r2, e2, mi2 = compare(text_b)
    ratio, extra, missing = max((r1, e1, mi1), (r2, e2, mi2), key=lambda x: x[0])
    # ein einzelnes eingeschobenes Füll-/Bindewort ist oft nur Erkennung – Einschübe mit 2+ Wörtern oder am Satzende zählen
    for txt, t in extra:
        if len(txt.split()) >= 2 or t > dur - 3:
            probleme.append(f'Fremde Wörter/Geräusch bei {t:.1f} s: „{txt}“')
    for txt in missing:
        if len(txt.split()) >= 3: probleme.append(f'Fehlt in der Aufnahme: „{txt}“')
    if ratio < 0.8: probleme.append(f'Aufnahme passt schlecht zum Text (Übereinstimmung {ratio:.0%})')

    # 1. Knackser (--ok 33.04,…: von Hand geprüfte Fehlalarme, z. B. ein hartes „b“ – steht mit Begründung in der Post-Datei)
    ok = [float(x) for x in sys.argv[sys.argv.index('--ok') + 1].split(',')] if '--ok' in sys.argv else []
    for t in clicks(a, sr):
        if any(abs(t - o) < 0.1 for o in ok): print(f'  (Klick bei {t:.2f} s ist als geprüfter Fehlalarm eingetragen)'); continue
        probleme.append(f'Knackser/Klick bei {t:.2f} s')

    # 5. Übersteuerung (seit 15.12.: Weltall-Videos waren übersteuert = verzerrt) – jede Häufung von Samples am Anschlag ist ein Fehler
    a44, _ = load_audio(video, 44100)
    voll = np.flatnonzero(np.abs(a44) > 0.985)
    if len(voll) > 3: probleme.append(f'Übersteuert/verzerrt: {len(voll)} Stellen am Anschlag (erste bei {voll[0] / 44100:.2f} s)')

    # 6. Verzerrung/Rauschen in der Sprache: Qualitätsmodell DNSMOS (Microsoft, kostenlos, läuft lokal) je 3-s-Fenster.
    #    SIG = Sprachqualität (Verzerrung, metallischer Klang), BAK = Störgeräusche. Geeicht am 15.12. an 15 Videos:
    #    normale Fenster SIG 3,1–3,6 / BAK 2,5–4,0 (Musik zählt als Hintergrund) → Grenzen mit Abstand darunter.
    try:
        import torch
        from torchmetrics.functional.audio.dnsmos import deep_noise_suppression_mean_opinion_score as dnsmos
        for s0 in range(0, max(1, len(a) - sr * 3 + 1), sr * 3):
            seg = a[s0:s0 + sr * 3]
            if len(seg) < sr * 3: break
            _, sig, bak, _ = dnsmos(torch.tensor(seg), sr, False).tolist()
            # Sprachqualität nur werten, wenn im Fenster überwiegend gesprochen wird (≥ 2 s Wörter) – Pausen senken den Wert ohne Fehler (16.12.)
            sprache = sum(max(0, min(w.end, (s0 + sr * 3) / sr) - max(w.start, s0 / sr)) for w in words)
            if sig < 2.9 and sprache >= 2.0: probleme.append(f'Stimme klingt verzerrt bei {s0 / sr:.0f}–{s0 / sr + 3:.0f} s (Sprachqualität {sig:.2f} < 2,9)')
            if bak < 2.2: probleme.append(f'Rauschen/Störgeräusch bei {s0 / sr:.0f}–{s0 / sr + 3:.0f} s (Hintergrund {bak:.2f} < 2,2)')
    except ImportError:
        probleme.append('Qualitätsmodell fehlt: /tmp/cb/bin/pip install "torchmetrics[audio]" librosa requests')

    # 7. Unverständliche Stellen: zwei Wörter hintereinander, die die Spracherkennung kaum versteht (oft verzerrte/vernuschelte Aufnahme)
    for w1, w2 in zip(words, words[1:]):
        if w1.probability < 0.35 and w2.probability < 0.35:
            probleme.append(f'Unklar/vernuschelt bei {w1.start:.1f} s: „{w1.word.strip()} {w2.word.strip()}“'); break

    # 8. Fremdgeräusche (seit 16.12., im Spektrogramm entdeckt): Ticken, Summer, Wusch-Effekte und Knalle reichen bis 16 kHz,
    #    gesprochene Sprache nur bis ca. 13 kHz. Energie im Band 13,5–16 kHz: saubere Videos max. −17 dB, Videos mit Effekten +6 bis +20 dB.
    n, hop = 1024, 441; fr = np.fft.rfftfreq(n, 1 / 44100); band = (fr >= 13500) & (fr <= 16000); w = np.hanning(n)
    laut = []
    for i in range(0, len(a44) - n, hop):
        e = 10 * np.log10((np.abs(np.fft.rfft(a44[i:i + n] * w)) ** 2)[band].sum() + 1e-12)
        if e > -8: laut.append(i / 44100)
    if laut:
        gruppen = [laut[0]] + [t for p, t in zip(laut, laut[1:]) if t - p > 0.3]
        probleme.append('Fremdgeräusch (Knall/Ticken/Summer, bis 16 kHz) bei ' + ', '.join(f'{t:.1f} s' for t in gruppen[:6]))

    # 4. Ende
    if words:
        last = words[-1].end
        if dur - last < 0.5: probleme.append(f'Ende zu knapp: letztes Wort endet {dur - last:.2f} s vor Schluss')

    print(f'Hörprüfung {os.path.basename(os.path.dirname(video))}/{os.path.basename(video)} ({dur:.1f} s, Übereinstimmung {ratio:.0%})')
    if probleme:
        for p in probleme: print('  PROBLEM:', p)
        sys.exit(1)
    print('  in Ordnung – keine Knackser, keine fremden Geräusche, Ende vollständig')

if __name__ == "__main__":
    main()
