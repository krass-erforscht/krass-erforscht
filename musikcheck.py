"""Prüft ein Musikstück vorab auf harte Schläge/Zischen, die unter der Stimme als Störgeräusch auffallen
(18.12.: „Day of Chaos“ hatte einen Schlag bis 16 kHz → Hörprüfung PROBLEM).
Aufruf: python3 musikcheck.py <datei> [start] [dauer]  → JSON {"ok": bool, "spitzen": n, "max_db": x}
Gemessen wird wie in der Hörprüfung das Band 13,5–16 kHz, relativ zum Gesamtpegel des Stücks (Musik liegt später ~23 dB unter der Stimme)."""
import sys, json, subprocess, numpy as np
f = sys.argv[1]; start = float(sys.argv[2]) if len(sys.argv) > 2 else 0; dur = float(sys.argv[3]) if len(sys.argv) > 3 else 60
sr = 44100
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-t', str(dur), '-i', f, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
x = np.frombuffer(raw, dtype=np.float32)
if len(x) < sr: print(json.dumps({'ok': False, 'grund': 'zu kurz'})); sys.exit()
fr = int(sr * 0.05); n = len(x) // fr; X = x[:n * fr].reshape(n, fr) * np.hanning(fr)
S = np.abs(np.fft.rfft(X, axis=1)) ** 2; fq = np.fft.rfftfreq(fr, 1 / sr)
hi = 10 * np.log10(S[:, (fq >= 13500) & (fq <= 16000)].sum(1) + 1e-12)
tot = 10 * np.log10(S.sum(1) + 1e-12)
ref = np.median(tot)
rel = hi - ref                     # Hochband-Energie relativ zum typischen Gesamtpegel
jump = hi - np.median(hi)          # plötzliche Spitzen gegenüber dem eigenen Hochband-Grundpegel
spitzen = int(((rel > -24) & (jump > 15)).sum())   # Grenze geeicht 18.12.: Cretaceous Dawn (−21,9) fiel in der Hörprüfung durch, Confused State (−26,4) nicht
print(json.dumps({'ok': spitzen == 0, 'spitzen': spitzen, 'max_rel_db': round(float(rel.max()), 1), 'max_sprung_db': round(float(jump.max()), 1)}))
