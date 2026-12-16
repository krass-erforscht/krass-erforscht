# Erzählte Geschichten-Videos im Stil einfacher, flacher Erklär-Animationen (Format „Geschichte“, ab 2026-11-23).
#   python3 geschichte.py geschichten/<id>/szenen.json
# Erwartet im selben Ordner: stimme.wav + stimme.json (aus stimme/sprechen.py, ein Satz pro Zeile in text.txt).
# Zeichnet alle Bilder selbst (keine fremden Motive, keine Lizenzfragen), legt Untertitel Wort für Wort darüber
# und mischt Stimme (Tempo 1,2) mit leiser, frei lizenzierter Musik.
#
# szenen.json: { "musik": "<datei>", "musikNachweis": "...", "szenen": [ { "ab": <Satznummer>, "els": [ {typ, ...}, ... ] }, ... ] }
# Jede Szene beginnt mit dem Satz „ab“ und läuft bis zur nächsten Szene. Elemente:
#   tisch, kind, erwachsene, marshmallow, tuer, zaehler, uhr, text, balken, gruppe, kreuz, haken, stifte, sticker, frage, linien (Asch-Test), schimpanse, touchscreen, pferd, karte, trichter (Pech-Tropfen), hammer, kamera, dunkel, sonne, stab, brunnen, erde (Eratosthenes), kuehlschrank, becher, thermometer (Mpemba), ratte, labyrinth (Rosenthal), hund, spielzeug (Chaser), kiste, origami (IKEA-Effekt)
#   gemeinsame Felder: x, y (Mitte, 1080×1920), s (Größe), rein (0–1: wann es in der Szene erscheint), nach [x, y] (Bewegung)
import json, math, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SPEED, LEAD, ZOOM = 1080, 1920, 30, 1.2, 0.15, 1.25
SUB_Y, SUB_TOP = 1660, 1560   # Untertitel-Bereich: Zeichnungen dürfen nicht unter SUB_TOP reichen
SHORT = len(sys.argv) > 2 and sys.argv[2] == 'short'   # YouTube: unten liegt die Beschreibung → alles höher und kleiner
if SHORT: ZOOM, SUB_Y, SUB_TOP = 1.0, 1300, 1235
BG, INK, WHITE = (38, 40, 43), (232, 232, 228), (255, 255, 255)
BLUE, PURPLE, ORANGE, RED, GREEN, SKIN = (90, 170, 235), (190, 110, 235), (240, 140, 60), (230, 80, 80), (90, 200, 120), (235, 200, 170)
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
font = lambda s: ImageFont.truetype(FB, int(s))
ease = lambda p: 1 - (1 - max(0, min(1, p))) ** 3
import numpy as np, random
ROOT = os.path.dirname(os.path.abspath(__file__))

spec_path = sys.argv[1]
d = os.path.dirname(spec_path)
spec = json.load(open(spec_path))
times = json.load(open(os.path.join(d, 'stimme.json')))
for t in times: t['start'] = t['start'] / SPEED + LEAD; t['end'] = t['end'] / SPEED + LEAD
total = times[-1]['end'] + 1.6

scenes = spec['szenen']
HELL = spec.get('thema') == 'hell'          # helles Papier-Design (für die Open-Peeps-Figuren, ab 24.11.)
if HELL: BG, INK = (244, 239, 230), (38, 38, 44)
for i, sc in enumerate(scenes):
    sc['t0'] = 0 if i == 0 else times[sc['ab']]['start'] - 0.15
for i, sc in enumerate(scenes):
    sc['t1'] = scenes[i + 1]['t0'] if i + 1 < len(scenes) else total

# ---------- Zeichen-Bausteine ----------
def kind(dr, x, y, s, e, p):
    c = tuple(e.get('farbe', ORANGE))
    dr.rounded_rectangle((x - 45 * s, y - 20 * s, x + 45 * s, y + 90 * s), 30 * s, fill=c)            # Körper
    dr.ellipse((x - 50 * s, y - 120 * s, x + 50 * s, y - 20 * s), fill=SKIN)                           # Kopf
    dr.chord((x - 52 * s, y - 125 * s, x + 52 * s, y - 50 * s), 180, 360, fill=(110, 75, 50))          # Haare
    ey = y - 70 * s
    for dx in (-18, 18): dr.ellipse((x + dx * s - 6 * s, ey - 6 * s, x + dx * s + 6 * s, ey + 6 * s), fill=(40, 40, 40))
    m = e.get('mund', 'neutral')
    if m == 'froh': dr.arc((x - 18 * s, y - 60 * s, x + 18 * s, y - 35 * s), 10, 170, fill=(60, 40, 40), width=int(4 * s))
    elif m == 'traurig': dr.arc((x - 18 * s, y - 50 * s, x + 18 * s, y - 30 * s), 190, 350, fill=(60, 40, 40), width=int(4 * s))
    else: dr.line((x - 12 * s, y - 45 * s, x + 12 * s, y - 45 * s), fill=(60, 40, 40), width=int(4 * s))

def erwachsene(dr, x, y, s, e, p):
    dr.rounded_rectangle((x - 60 * s, y - 40 * s, x + 60 * s, y + 170 * s), 25 * s, fill=WHITE)       # Kittel
    dr.line((x, y - 30 * s, x, y + 160 * s), fill=(200, 200, 200), width=int(3 * s))
    for dx in (-25, 25): dr.rectangle((x + dx * s - 10 * s, y + 170 * s, x + dx * s + 10 * s, y + 250 * s), fill=(60, 60, 70))
    dr.ellipse((x - 48 * s, y - 140 * s, x + 48 * s, y - 44 * s), fill=SKIN)
    dr.chord((x - 52 * s, y - 148 * s, x + 52 * s, y - 80 * s), 180, 360, fill=(70, 50, 40))
    for dx in (-17, 17): dr.ellipse((x + dx * s - 5 * s, y - 100 * s, x + dx * s + 5 * s, y - 90 * s), fill=(40, 40, 40))
    dr.arc((x - 15 * s, y - 85 * s, x + 15 * s, y - 62 * s), 10, 170, fill=(60, 40, 40), width=int(4 * s))
    if e.get('haende') == 'leer':
        for sx in (-1, 1): dr.ellipse((x + sx * 85 * s - 16 * s, y + 40 * s, x + sx * 85 * s + 16 * s, y + 72 * s), fill=SKIN)
        dr.line((x - 60 * s, y + 10 * s, x - 85 * s, y + 45 * s), fill=WHITE, width=int(22 * s))
        dr.line((x + 60 * s, y + 10 * s, x + 85 * s, y + 45 * s), fill=WHITE, width=int(22 * s))

def tisch(dr, x, y, s, e, p):
    w = e.get('w', 520) * s
    dr.rectangle((x - w / 2, y, x + w / 2, y + 22 * s), fill=(150, 105, 70))
    for dx in (-w / 2 + 30 * s, w / 2 - 30 * s): dr.rectangle((x + dx - 10 * s, y + 22 * s, x + dx + 10 * s, y + 220 * s), fill=(120, 85, 55))

def marshmallow(dr, x, y, s, e, p):
    n = e.get('n', 1)
    dr.ellipse((x - 90 * s, y + 18 * s, x + 90 * s, y + 46 * s), fill=(210, 210, 215))                # Teller
    for i in range(n):
        ox = (i - (n - 1) / 2) * 70 * s
        dr.rounded_rectangle((x + ox - 30 * s, y - 30 * s, x + ox + 30 * s, y + 25 * s), 18 * s, fill=(252, 250, 245), outline=(220, 215, 205), width=int(3 * s))

def tuer(dr, x, y, s, e, p):
    auf = e.get('auf', 0) * ease(p * 2)
    dr.rectangle((x - 90 * s, y - 230 * s, x + 90 * s, y + 230 * s), fill=(25, 25, 28))
    dr.polygon([(x - 90 * s, y - 230 * s), (x - 90 * s + 180 * s * (1 - auf * .7), y - 230 * s + 25 * s * auf),
                (x - 90 * s + 180 * s * (1 - auf * .7), y + 230 * s - 25 * s * auf), (x - 90 * s, y + 230 * s)], fill=(110, 80, 60))

def zaehler(dr, x, y, s, e, p):
    v = e['von'] + (e['bis'] - e['von']) * ease(p * e.get('tempo', 1.4))
    c = tuple(e.get('farbe', BLUE))
    txt = (f"{v:,.0f}".replace(',', '.') if e.get('fmt') != 'min' else f"{int(v)}:{int((v % 1) * 60):02d}") + e.get('einheit', '')
    full = (f"{e['bis']:,.0f}".replace(',', '.') if e.get('fmt') != 'min' else txt) + e.get('einheit', '')
    bw = max(150 * s, dr.textlength(e['titel'], font=font(32 * s)) / 2 + 30 * s, dr.textlength(full, font=font(62 * s)) / 2 + 30 * s)
    dr.rounded_rectangle((x - bw, y - 95 * s, x + bw, y + 95 * s), 22 * s, fill=(28, 30, 34))
    dr.text((x, y - 50 * s), e['titel'], font=font(32 * s), fill=(200, 200, 200), anchor='mm')
    dr.text((x, y + 30 * s), txt, font=font(62 * s), fill=c, anchor='mm')

def uhr(dr, x, y, s, e, p):
    r = 110 * s
    dr.ellipse((x - r, y - r, x + r, y + r), fill=(250, 250, 245), outline=(80, 80, 80), width=int(8 * s))
    m = e['von'] + (e['bis'] - e['von']) * ease(p * 1.3)
    a = math.radians(m * 6 - 90)
    dr.line((x, y, x + math.cos(a) * r * .8, y + math.sin(a) * r * .8), fill=RED, width=int(8 * s))
    dr.ellipse((x - 10 * s, y - 10 * s, x + 10 * s, y + 10 * s), fill=(40, 40, 40))

def text(dr, x, y, s, e, p):
    f = font(e.get('gr', 60) * s)
    dr.text((x, y), e['t'], font=f, fill=tuple(e.get('farbe', INK)), anchor='mm', align='center', spacing=int(e.get('gr', 60) * s * 0.35))

def balken(dr, x, y, s, e, p):
    hmax = e.get('h', 600) * s
    for i, (lab, val, col) in enumerate(e['werte']):
        bx = x + (i - (len(e['werte']) - 1) / 2) * 260 * s
        h = hmax * val / e['max'] * ease(p * 1.6 - i * 0.25)
        dr.rectangle((bx - 80 * s, y - h, bx + 80 * s, y), fill=tuple(col))
        dr.text((bx, y + 50 * s), lab, font=font(40 * s), fill=INK, anchor='mm')
        if h > 0: dr.text((bx, y - h - 45 * s), e['fmt'].format(val * min(1, ease(p * 1.6 - i * .25))), font=font(56 * s), fill=tuple(col), anchor='mm')

def gruppe(dr, x, y, s, e, p):
    n, c = e.get('n', 14), tuple(e.get('farbe', ORANGE))
    for i in range(n):
        if ease(p * 3) * n < i: break
        gx, gy = x + (i % 7 - 3) * 62 * s, y + (i // 7) * 110 * s
        dr.ellipse((gx - 22 * s, gy - 70 * s, gx + 22 * s, gy - 26 * s), fill=SKIN)
        dr.rounded_rectangle((gx - 22 * s, gy - 22 * s, gx + 22 * s, gy + 30 * s), 12 * s, fill=c)

def kreuz(dr, x, y, s, e, p):
    k = ease(p * 4) * 70 * s
    dr.line((x - k, y - k, x + k, y + k), fill=RED, width=int(18 * s)); dr.line((x - k, y + k, x + k, y - k), fill=RED, width=int(18 * s))

def haken(dr, x, y, s, e, p):
    k = ease(p * 4)
    dr.line([(x - 70 * s, y), (x - 20 * s, y + 50 * s * k), (x + 80 * s * k, y - 70 * s * k)], fill=GREEN, width=int(18 * s), joint='curve')

def stifte(dr, x, y, s, e, p):
    for i, c in enumerate([RED, BLUE, GREEN, ORANGE, PURPLE]):
        bx = x + (i - 2) * 34 * s
        dr.rectangle((bx - 12 * s, y - 90 * s, bx + 12 * s, y + 60 * s), fill=c)
        dr.polygon([(bx - 12 * s, y - 90 * s), (bx + 12 * s, y - 90 * s), (bx, y - 125 * s)], fill=SKIN)

def sticker(dr, x, y, s, e, p):
    for i, c in enumerate([ORANGE, BLUE, PURPLE]):
        cx = x + (i - 1) * 110 * s; r = 55 * s
        pts = [(cx + math.cos(math.radians(a)) * (r if a % 72 == 0 else r * .45), y + math.sin(math.radians(a)) * (r if a % 72 == 0 else r * .45)) for a in range(-90, 270, 36)]
        dr.polygon(pts, fill=c)

def frage(dr, x, y, s, e, p):
    dr.text((x, y), '?', font=font(260 * s), fill=tuple(e.get('farbe', ORANGE)), anchor='mm')

JAM = [(200, 40, 60), (240, 140, 60), (150, 60, 160), (230, 190, 60), (90, 160, 80), (120, 40, 40)]
def glaeser(dr, x, y, s, e, p):
    """Marmeladengläser: n Stück in Reihen (spalten), erscheinen nacheinander. Unterkante bei y."""
    n, sp = e.get('n', 6), e.get('spalten', 6)
    shown = int(n * min(1, ease(p * 3)) + 0.999)
    for i in range(shown):
        r, c = divmod(i, sp); gx = x + (c - (sp - 1) / 2) * 78 * s; gy = y - r * 110 * s
        col = JAM[i % len(JAM)]
        dr.rounded_rectangle((gx - 28 * s, gy - 80 * s, gx + 28 * s, gy), 10 * s, fill=col, outline=(40, 40, 44), width=int(4 * s))
        dr.rectangle((gx - 31 * s, gy - 98 * s, gx + 31 * s, gy - 80 * s), fill=(240, 235, 225), outline=(40, 40, 44), width=int(4 * s))
        dr.rectangle((gx - 18 * s, gy - 58 * s, gx + 18 * s, gy - 30 * s), fill=(250, 248, 240))

def bildschirm(dr, x, y, s, e, p):
    """Fernseher mit vielen Kacheln (Streaming-Auswahl), Kacheln laufen langsam durch."""
    w, h = 520 * s, 320 * s
    dr.rounded_rectangle((x - w / 2 - 16 * s, y - h / 2 - 16 * s, x + w / 2 + 16 * s, y + h / 2 + 16 * s), 18 * s, fill=(40, 40, 44))
    dr.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(25, 28, 40))
    off = (p * 300 * s) % (110 * s)
    for r in range(3):
        for c in range(6):
            tx = x - w / 2 + 15 * s + c * 110 * s - off; ty = y - h / 2 + 20 * s + r * 100 * s
            if tx + 95 * s < x - w / 2 or tx > x + w / 2: continue
            col = JAM[(r * 6 + c) % len(JAM)]
            dr.rectangle((max(tx, x - w / 2), ty, min(tx + 95 * s, x + w / 2), ty + 80 * s), fill=col)
    dr.rectangle((x - 60 * s, y + h / 2 + 16 * s, x + 60 * s, y + h / 2 + 40 * s), fill=(40, 40, 44))

def kasse(dr, x, y, s, e, p):
    """Kasse (Unterkante bei y)."""
    dr.rounded_rectangle((x - 150 * s, y - 120 * s, x + 150 * s, y), 16 * s, fill=(90, 95, 110), outline=(40, 40, 44), width=int(5 * s))
    dr.rounded_rectangle((x - 110 * s, y - 230 * s, x + 110 * s, y - 130 * s), 12 * s, fill=(60, 64, 78), outline=(40, 40, 44), width=int(5 * s))
    dr.rectangle((x - 90 * s, y - 215 * s, x + 90 * s, y - 150 * s), fill=(140, 220, 160))
    dr.text((x, y - 183 * s), e.get('t', '1,99 €'), font=font(44 * s), fill=(30, 60, 40), anchor='mm')

def ball(dr, x, y, s, e, p):
    """Basketball; mit bahn [[x,y],…] fliegt er zwischen den Punkten hin und her (Bogen)."""
    pts = e.get('bahn')
    if pts:
        seg = p * e.get('paesse', 6); i = int(seg) % (len(pts) - 1 if len(pts) > 1 else 1); f = seg % 1
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        x = W / 2 + ((ax + (bx - ax) * f) - W / 2) * ZOOM; y = (850 if SHORT else 950) + ((ay + (by - ay) * f - math.sin(f * math.pi) * 120) - 950) * ZOOM
    r = 34 * s
    dr.ellipse((x - r, y - r, x + r, y + r), fill=(235, 130, 40), outline=(40, 40, 44), width=int(4 * s))
    dr.line((x - r, y, x + r, y), fill=(40, 40, 44), width=int(3 * s)); dr.line((x, y - r, x, y + r), fill=(40, 40, 44), width=int(3 * s))
    dr.arc((x - r * 1.6, y - r, x - r * 0.2, y + r), -60, 60, fill=(40, 40, 44), width=int(3 * s))
    dr.arc((x + r * 0.2, y - r, x + r * 1.6, y + r), 120, 240, fill=(40, 40, 44), width=int(3 * s))

def gorilla(dr, x, y, s, e, p):
    """Gorilla(kostüm), Füße bei (x, y); trommeln=true → Fäuste trommeln vor der Brust."""
    D, D2, F = (52, 52, 58), (38, 38, 44), (150, 135, 125)
    o = (40, 40, 44)
    # Beine (kurz, kräftig)
    for sx in (-1, 1): dr.rounded_rectangle((x + sx * 70 * s - 38 * s, y - 200 * s, x + sx * 70 * s + 38 * s, y), 30 * s, fill=D2)
    # Rumpf: breite Schultern, schmalere Hüfte
    dr.polygon([(x - 170 * s, y - 470 * s), (x + 170 * s, y - 470 * s), (x + 110 * s, y - 170 * s), (x - 110 * s, y - 170 * s)], fill=D)
    dr.ellipse((x - 175 * s, y - 520 * s, x + 175 * s, y - 400 * s), fill=D)
    dr.ellipse((x - 80 * s, y - 420 * s, x + 80 * s, y - 250 * s), fill=(80, 78, 84))   # Brust
    # Kopf
    dr.ellipse((x - 80 * s, y - 650 * s, x + 80 * s, y - 490 * s), fill=D)
    dr.ellipse((x - 58 * s, y - 600 * s, x + 58 * s, y - 505 * s), fill=F)
    dr.rounded_rectangle((x - 60 * s, y - 612 * s, x + 60 * s, y - 590 * s), 10 * s, fill=D2)   # Stirnwulst
    for dx in (-24, 24): dr.ellipse((x + dx * s - 9 * s, y - 588 * s, x + dx * s + 9 * s, y - 570 * s), fill=(20, 20, 20))
    dr.ellipse((x - 22 * s, y - 560 * s, x + 22 * s, y - 535 * s), fill=(95, 82, 78))
    dr.arc((x - 20 * s, y - 545 * s, x + 20 * s, y - 520 * s), 20, 160, fill=(40, 30, 30), width=int(4 * s))
    # Arme
    if e.get('trommeln'):
        hop = math.sin(NOW * 20) * 22 * s
        for sx in (-1, 1):
            hx, hy = x + sx * 45 * s, y - 360 * s + sx * hop
            dr.line([(x + sx * 160 * s, y - 470 * s), (x + sx * 175 * s, y - 330 * s), (hx, hy)], fill=D, width=int(62 * s), joint='curve')
            dr.ellipse((hx - 38 * s, hy - 34 * s, hx + 38 * s, hy + 34 * s), fill=D2, outline=o, width=int(3 * s))
    else:
        sw = math.sin(NOW * 6) * 12 * s if e.get('nach') else 0
        for sx in (-1, 1):
            hx, hy = x + sx * 195 * s + sx * sw, y - 150 * s
            dr.line([(x + sx * 160 * s, y - 470 * s), (x + sx * 200 * s, y - 300 * s), (hx, hy)], fill=D, width=int(62 * s), joint='curve')
            dr.ellipse((hx - 38 * s, hy - 32 * s, hx + 38 * s, hy + 32 * s), fill=D2, outline=o, width=int(3 * s))

def handy(dr, x, y, s, e, p):
    """Smartphone mit leuchtendem Bildschirm (Mitte x, y)."""
    dr.rounded_rectangle((x - 95 * s, y - 180 * s, x + 95 * s, y + 180 * s), 26 * s, fill=(40, 40, 44))
    dr.rounded_rectangle((x - 80 * s, y - 155 * s, x + 80 * s, y + 150 * s), 14 * s, fill=(110, 180, 245))
    for i in range(4): dr.rounded_rectangle((x - 60 * s, y - 130 * s + i * 70 * s, x + 60 * s, y - 80 * s + i * 70 * s), 8 * s, fill=(240, 245, 250))

def linien(dr, x, y, s, e, p):
    """Asch-Linientest: links Karte mit Vergleichslinie, rechts Karte mit A, B, C (B ist gleich lang).
    markiert: "A"/"B"/"C" → Buchstabe farbig umkreist (farbe), erscheint ab rein."""
    pal = (250, 248, 242); edge = (40, 40, 44)
    cw, ch = 200 * s, 380 * s
    lx, rx = x - 230 * s, x + 110 * s
    dr.rounded_rectangle((lx - cw / 2, y - ch / 2, lx + cw / 2, y + ch / 2), 18 * s, fill=pal, outline=edge, width=int(5 * s))
    dr.rounded_rectangle((rx - 190 * s, y - ch / 2, rx + 190 * s, y + ch / 2), 18 * s, fill=pal, outline=edge, width=int(5 * s))
    base = y + ch / 2 - 80 * s
    dr.line((lx, base, lx, base - 220 * s), fill=edge, width=int(14 * s))
    for i, (lab, L) in enumerate([('A', 150), ('B', 220), ('C', 290)]):
        bx = rx + (i - 1) * 115 * s
        top = base - L * s * ease(p * 3 - i * 0.2)
        dr.line((bx, base, bx, top), fill=edge, width=int(14 * s))
        dr.text((bx, base + 45 * s), lab, font=font(46 * s), fill=edge, anchor='mm')
    m = e.get('markiert')
    if m:
        i = 'ABC'.index(m); bx = rx + (i - 1) * 115 * s
        dr.ellipse((bx - 38 * s, base + 8 * s, bx + 38 * s, base + 84 * s), outline=tuple(e.get('farbe', ORANGE)), width=int(8 * s))

def schimpanse(dr, x, y, s, e, p):
    """Sitzender Schimpanse, Unterkante bei (x, y); tippt=true → rechter Arm zeigt nach rechts oben (auf einen Bildschirm);
    jung=true → kleiner Kopf-Körper-Unterschied (Kind); spiegeln=true → tippt nach links."""
    B, B2, F, o = (92, 64, 46), (70, 48, 34), (222, 190, 160), (40, 40, 44)
    m = -1 if e.get('spiegeln') else 1
    dr.ellipse((x - 150 * s, y - 330 * s, x + 150 * s, y), fill=B)                                    # Rumpf
    dr.ellipse((x - 70 * s, y - 250 * s, x + 70 * s, y - 60 * s), fill=(120, 90, 68))                 # Bauch
    for sx in (-1, 1): dr.ellipse((x + sx * 110 * s - 70 * s, y - 70 * s, x + sx * 110 * s + 70 * s, y + 10 * s), fill=B2)  # Füße
    hy = y - 400 * s
    for sx in (-1, 1): dr.ellipse((x + sx * 105 * s - 38 * s, hy - 40 * s, x + sx * 105 * s + 38 * s, hy + 40 * s), fill=F, outline=B, width=int(10 * s))  # Ohren
    dr.ellipse((x - 105 * s, hy - 110 * s, x + 105 * s, hy + 95 * s), fill=B)                          # Kopf
    dr.ellipse((x - 75 * s, hy - 70 * s, x + 75 * s, hy + 85 * s), fill=F)                             # Gesicht
    dr.rounded_rectangle((x - 78 * s, hy - 62 * s, x + 78 * s, hy - 38 * s), 12 * s, fill=(160, 120, 95))  # Brauenwulst
    blink = (NOW + x * 0.01) % 3.1 < 0.12
    for dx in (-30, 30):
        if blink: dr.line((x + dx * s - 11 * s, hy - 15 * s, x + dx * s + 11 * s, hy - 15 * s), fill=(20, 20, 20), width=int(5 * s))
        else: dr.ellipse((x + dx * s - 11 * s, hy - 27 * s, x + dx * s + 11 * s, hy - 4 * s), fill=(30, 22, 18))
    dr.ellipse((x - 55 * s, hy + 15 * s, x + 55 * s, hy + 80 * s), fill=(235, 208, 180))               # Schnauze
    for dx in (-12, 12): dr.ellipse((x + dx * s - 5 * s, hy + 25 * s, x + dx * s + 5 * s, hy + 35 * s), fill=(70, 50, 40))
    dr.arc((x - 28 * s, hy + 38 * s, x + 28 * s, hy + 68 * s), 15, 165, fill=(70, 45, 35), width=int(5 * s))
    # Arme
    dr.line([(x - m * 125 * s, y - 260 * s), (x - m * 170 * s, y - 130 * s), (x - m * 120 * s, y - 40 * s)], fill=B, width=int(58 * s), joint='curve')
    if e.get('tippt'):
        reach = ease(p * 3)
        hx, hy2 = x + m * (170 + 130 * reach) * s, y - (260 + 120 * reach) * s
        dr.line([(x + m * 125 * s, y - 260 * s), (x + m * 210 * s, y - 280 * s), (hx, hy2)], fill=B, width=int(58 * s), joint='curve')
        dr.ellipse((hx - 30 * s, hy2 - 30 * s, hx + 30 * s, hy2 + 30 * s), fill=B2)
    else:
        dr.line([(x + m * 125 * s, y - 260 * s), (x + m * 170 * s, y - 130 * s), (x + m * 120 * s, y - 40 * s)], fill=B, width=int(58 * s), joint='curve')

def pferd(dr, x, y, s, e, p):
    """Pferd von der Seite (schaut nach rechts, spiegeln=true → links), Hufe bei y. klopft=true → rechter Vorderhuf klopft;
    scheuklappen=true → schwarze Klappe am Auge; nickt=true → Kopf bewegt sich leicht."""
    m = -1 if e.get('spiegeln') else 1
    B, D, MN, o = (165, 110, 70), (130, 85, 52), (70, 45, 30), (60, 40, 28)
    X = lambda dx: x + m * dx * s
    by = y - 250 * s
    # Beine (hinten zuerst, dann vorne); Vorderbein rechts klopft
    tap = (abs(math.sin(NOW * 7)) * 60 * s) if e.get('klopft') else 0
    for dx, lift, col in ((-120, 0, D), (-90, 0, B), (95, 0, D), (130, tap, B)):
        dr.rounded_rectangle((min(X(dx - 16), X(dx + 16)), by + 40 * s - lift, max(X(dx - 16), X(dx + 16)), y - lift), 10 * s, fill=col)
        dr.rectangle((min(X(dx - 18), X(dx + 18)), y - 22 * s - lift, max(X(dx - 18), X(dx + 18)), y - lift), fill=(50, 40, 35))
    # Schweif
    dr.line([(X(-190), by - 40 * s), (X(-235), by + 40 * s), (X(-225), by + 150 * s)], fill=MN, width=int(26 * s), joint='curve')
    # Rumpf
    dr.ellipse((min(X(-200), X(190)), by - 90 * s, max(X(-200), X(190)), by + 90 * s), fill=B)
    # Hals
    nod = math.sin(NOW * 2.2) * 10 * s if e.get('nickt', True) else 0
    hx, hy = X(250), by - 260 * s + nod
    dr.polygon([(X(110), by - 60 * s), (X(190), by + 10 * s), (X(275), hy + 20 * s), (X(205), hy - 30 * s)], fill=B)
    dr.line([(X(120), by - 70 * s), (X(215), hy - 40 * s)], fill=MN, width=int(24 * s))   # Mähne
    # Kopf (länglich, nach unten vorne), etwas größer gezeichnet
    k = 1.4
    H = lambda dx, dy: (X(205 + (dx - 205) * k), hy + dy * k * s)
    dr.polygon([H(205, -40), H(270, -55), H(345, 55), H(325, 95), H(275, 90), H(215, 20)], fill=B)
    (a1, b1), (a2, b2) = H(290, 50), H(350, 100)
    dr.ellipse((min(a1, a2), b1, max(a1, a2), b2), fill=(150, 98, 62))   # Maul
    dr.polygon([H(220, -40), H(235, -95), H(255, -45)], fill=D)            # Ohr
    ex, ey = H(262, -5)
    if e.get('scheuklappen'):
        (a1, b1), (a2, b2) = H(235, -30), H(292, 26)
        dr.rounded_rectangle((min(a1, a2), b1, max(a1, a2), b2), 8 * s, fill=(30, 30, 34))
    else:
        dr.ellipse((ex - 12 * s, ey - 12 * s, ex + 12 * s, ey + 12 * s), fill=(30, 25, 20))
    nx, ny = H(322, 73)
    dr.ellipse((nx - 6 * s, ny - 6 * s, nx + 6 * s, ny + 6 * s), fill=(60, 40, 30))                 # Nüster

def karte(dr, x, y, s, e, p):
    """Spielkarte/Tafel mit Zahl oder Text (t); verdeckt=true → Rückseite mit Muster."""
    w, h = 170 * s, 240 * s
    dr.rounded_rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), 18 * s, fill=(250, 248, 242), outline=(40, 40, 44), width=int(6 * s))
    if e.get('verdeckt'):
        dr.rounded_rectangle((x - w / 2 + 16 * s, y - h / 2 + 16 * s, x + w / 2 - 16 * s, y + h / 2 - 16 * s), 10 * s, fill=tuple(e.get('farbe', BLUE)))
    else:
        dr.text((x, y), str(e.get('t', '7')), font=font(110 * s), fill=tuple(e.get('farbe', INK)), anchor='mm')

PECH = (30, 26, 24)
def trichter(dr, x, y, s, e, p):
    """Pech-Tropfen-Versuch: Stativ mit Trichter voller Pech, darunter ein Becherglas (Unterkante bei y).
    tropfen: 0–1 Größe des hängenden Tropfens (wachsen=true → wächst während der Szene); faellt: 0–1 → ab da fällt er;
    unten: Zahl der Tropfen im Glas; glocke=true → Glasglocke darüber; offen=false → Trichter unten noch zu."""
    gl = (120, 160, 190)
    dr.rectangle((x - 230 * s, y - 14 * s, x + 230 * s, y + 10 * s), fill=(110, 90, 70))                  # Fuß
    dr.rectangle((x - 210 * s, y - 760 * s, x - 196 * s, y - 14 * s), fill=(110, 110, 115))               # Stange
    dr.rectangle((x - 210 * s, y - 610 * s, x - 40 * s, y - 596 * s), fill=(110, 110, 115))               # Arm
    top, mid, bot = y - 720 * s, y - 560 * s, y - 470 * s
    dr.polygon([(x - 150 * s, top), (x + 150 * s, top), (x + 14 * s, mid), (x - 14 * s, mid)], fill=PECH, outline=gl, width=int(6 * s))
    dr.rectangle((x - 14 * s, mid, x + 14 * s, bot), fill=PECH if e.get('offen', True) else (200, 200, 200), outline=gl, width=int(4 * s))
    by0 = y - 240 * s                                                                                    # Becherglas
    dr.rectangle((x - 110 * s, by0, x + 110 * s, y - 14 * s), outline=gl, width=int(6 * s))
    for i in range(e.get('unten', 0)):
        cx = x + ((i % 4) - 1.5) * 46 * s; cy = y - 40 * s - (i // 4) * 40 * s
        dr.ellipse((cx - 26 * s, cy - 20 * s, cx + 26 * s, cy + 22 * s), fill=PECH)
    t = e.get('tropfen', 0)
    if e.get('wachsen'): t = t + (1 - t) * ease(p * 1.1)
    fa = e.get('faellt')
    dy = 0
    if fa is not None and p >= fa:
        dy = min(1, ((p - fa) / max(0.05, 1 - fa)) ** 2 * 3) * (by0 - bot + 170 * s)
    if t > 0.02:
        r = 34 * s * t
        if dy == 0: dr.polygon([(x - 12 * s, bot), (x + 12 * s, bot), (x + r * .8, bot + 40 * s * t), (x - r * .8, bot + 40 * s * t)], fill=PECH)
        cy = bot + 40 * s * t + r * .6 + dy
        if cy < y - 40 * s: dr.ellipse((x - r, cy - r, x + r, cy + r), fill=PECH)
    if e.get('glocke'):
        dr.arc((x - 260 * s, y - 900 * s, x + 260 * s, y - 380 * s), 180, 360, fill=gl, width=int(6 * s))
        dr.line((x - 260 * s, y - 640 * s, x - 260 * s, y - 14 * s), fill=gl, width=int(6 * s))
        dr.line((x + 260 * s, y - 640 * s, x + 260 * s, y - 14 * s), fill=gl, width=int(6 * s))

def hammer(dr, x, y, s, e, p):
    """Hammer schlägt auf einen Pechbrocken (Brocken-Mitte bei x, y); danach zerspringt er in Splitter."""
    hit = e.get('schlag', 0.35)
    k = ease(p / hit) if p < hit else 1
    a = math.radians(-70 + 70 * k)                                    # Drehung um den Griff-Endpunkt rechts
    px, py = x + 330 * s, y - 40 * s
    def R(dx, dy): return (px + dx * math.cos(a) - dy * math.sin(a), py + dx * math.sin(a) + dy * math.cos(a))
    if p < hit:
        dr.polygon([(x - 120 * s, y + 40 * s), (x - 90 * s, y - 50 * s), (x + 40 * s, y - 70 * s), (x + 120 * s, y + 40 * s)], fill=PECH)
    else:
        q = ease((p - hit) * 4)
        for i, (dx, dy) in enumerate([(-1, -1), (1, -1.3), (-1.4, .2), (1.5, .1), (.2, -1.6), (-.4, .4), (.6, .5)]):
            cx, cy = x + dx * 120 * s * q, y + dy * 110 * s * q + 30 * s
            sz = (38 - i * 3) * s
            dr.polygon([(cx - sz, cy + sz * .6), (cx - sz * .3, cy - sz), (cx + sz, cy - sz * .2), (cx + sz * .5, cy + sz * .8)], fill=PECH)
    dr.polygon([R(0, -14 * s), R(-300 * s, -14 * s), R(-300 * s, 14 * s), R(0, 14 * s)], fill=(160, 110, 60))
    dr.polygon([R(-280 * s, -60 * s), R(-370 * s, -60 * s), R(-370 * s, 60 * s), R(-280 * s, 60 * s)], fill=(120, 124, 132))

def kamera(dr, x, y, s, e, p):
    """Videokamera auf Stativ (Füße bei y); aus: 0–1 → ab da aus (kein roter Punkt, dunkles Objektiv)."""
    off = e.get('aus') is not None and p >= e['aus']
    for dx in (-90, 0, 90): dr.line((x, y - 220 * s, x + dx * s, y), fill=(90, 90, 95), width=int(10 * s))
    dr.rounded_rectangle((x - 130 * s, y - 360 * s, x + 110 * s, y - 220 * s), 18 * s, fill=(60, 62, 68))
    dr.polygon([(x - 130 * s, y - 330 * s), (x - 200 * s, y - 370 * s), (x - 200 * s, y - 210 * s), (x - 130 * s, y - 250 * s)], fill=(45, 47, 52))
    dr.ellipse((x - 225 * s, y - 330 * s, x - 175 * s, y - 250 * s), fill=(20, 20, 24) if off else (90, 150, 210))
    if not off and int(NOW * 2) % 2 == 0: dr.ellipse((x + 60 * s, y - 345 * s, x + 90 * s, y - 315 * s), fill=RED)

def dunkel(dr, x, y, s, e, p):
    """Stromausfall: ab ab (0–1) wird das Bild oberhalb der Untertitel dunkel."""
    if p >= e.get('ab', 0.4): dr.rectangle((0, 0, W, SUB_TOP - 20), fill=(18, 18, 22))

SUN = (250, 200, 60)
def sonne(dr, x, y, s, e, p):
    """Sonne mit Strahlen; strahlen: Liste von Winkeln (Grad, 90 = senkrecht nach unten) für lange parallele Lichtstrahlen
    (laenge), die von der Sonne ausgehen und mit der Szene wachsen."""
    r = 70 * s
    for a in range(0, 360, 30):
        b = math.radians(a + NOW * 20)
        dr.line((x + math.cos(b) * r * 1.2, y + math.sin(b) * r * 1.2, x + math.cos(b) * r * 1.6, y + math.sin(b) * r * 1.6), fill=SUN, width=int(8 * s))
    dr.ellipse((x - r, y - r, x + r, y + r), fill=SUN)
    L = e.get('laenge', 700) * s * ease(p * 2)
    for i, dx in enumerate(e.get('strahlen_x', [])):
        dr.line((x + dx * s, y + r, x + dx * s, y + r + L), fill=(250, 210, 90), width=int(6 * s))

def stab(dr, x, y, s, e, p):
    """Senkrechter Stab (Fuß bei x, y) mit Schatten nach rechts (schatten: Länge, wächst mit der Szene) auf einer Bodenlinie;
    winkel=true → zeigt den Winkel zwischen Stab und Sonnenstrahl als Bogen mit Beschriftung."""
    h = 300 * s
    dr.line((x - 260 * s, y, x + 260 * s, y), fill=(150, 120, 80), width=int(8 * s))
    sl = e.get('schatten', 0) * s * ease(p * 2)
    if sl > 1: dr.polygon([(x, y - 12 * s), (x + sl, y - 4 * s), (x + sl, y + 8 * s), (x, y + 8 * s)], fill=(60, 60, 70))
    dr.line((x, y, x, y - h), fill=(120, 80, 40), width=int(14 * s))
    if e.get('winkel') and sl > 1:
        dr.line((x + sl, y, x - sl * 0.2, y - h * 1.2), fill=(250, 200, 60), width=int(6 * s))     # Strahl über Stabspitze
        dr.arc((x - 90 * s, y - h - 90 * s, x + 90 * s, y - h + 90 * s), 90 - 25, 90, fill=RED, width=int(6 * s))
        dr.text((x + 110 * s, y - h + 40 * s), e.get('label', '7,2°'), font=font(54 * s), fill=RED, anchor='lm')

def brunnen(dr, x, y, s, e, p):
    """Brunnen im Querschnitt (Oberkante bei x, y); licht=true → Sonnenlicht fällt bis auf den Grund (füllt sich mit der Szene)."""
    w, d = 120 * s, 420 * s
    dr.rectangle((x - w - 60 * s, y, x + w + 60 * s, y + d + 40 * s), fill=(200, 170, 120))
    dr.rectangle((x - w, y, x + w, y + d), fill=(40, 50, 70))
    dr.rectangle((x - w, y + d - 50 * s, x + w, y + d), fill=(60, 110, 170))
    if e.get('licht'):
        k = ease(p * 2)
        dr.rectangle((x - w * .7, y - 60 * s, x + w * .7, y + (d - 10 * s) * k), fill=(250, 220, 110))
    for i in range(4):
        dr.line((x - w - 60 * s, y + i * 110 * s, x - w, y + i * 110 * s), fill=(160, 130, 90), width=int(4 * s))
        dr.line((x + w, y + 55 * s + i * 110 * s, x + w + 60 * s, y + 55 * s + i * 110 * s), fill=(160, 130, 90), width=int(4 * s))

def erde(dr, x, y, s, e, p):
    """Erdkugel (Mitte x, y) mit zwei Stäben (Syene oben, Alexandria daneben), deren Verlängerungen sich im Mittelpunkt
    treffen (mitte: 0–1 → ab da Linien zur Mitte und Winkel); strahlen=true → parallele Sonnenstrahlen von oben."""
    r = 300 * s
    dr.ellipse((x - r, y - r, x + r, y + r), fill=(90, 150, 210), outline=(50, 90, 140), width=int(6 * s))
    dr.chord((x - r * .7, y - r * .9, x + r * .2, y + r * .1), 200, 340, fill=(120, 180, 110))
    a1, a2 = math.radians(-90), math.radians(-90 - 22)
    for a in (a1, a2):
        bx, by = x + math.cos(a) * r, y + math.sin(a) * r
        dr.line((bx, by, x + math.cos(a) * (r + 70 * s), y + math.sin(a) * (r + 70 * s)), fill=(120, 80, 40), width=int(10 * s))
    m = e.get('mitte')
    if m is not None and p >= m:
        for a in (a1, a2): dr.line((x, y, x + math.cos(a) * r, y + math.sin(a) * r), fill=RED, width=int(5 * s))
        dr.arc((x - 90 * s, y - 90 * s, x + 90 * s, y + 90 * s), -90 - 22, -90, fill=RED, width=int(8 * s))
        dr.text((x - 110 * s, y - 60 * s), '7,2°', font=font(56 * s), fill=(255, 255, 255), anchor='mm')
    if e.get('strahlen'):
        for dx in (-140, -60, 0, 60):
            dr.line((x + dx * s, y - r - 260 * s, x + dx * s, y - r - 260 * s + 200 * s * ease(p * 2)), fill=(250, 200, 60), width=int(6 * s))
    for k, (a, t) in enumerate(((a1, e.get('name1', 'Syene')), (a2, e.get('name2', 'Alexandria')))):
        tx, ty = x + math.cos(a) * (r + 130 * s), y + math.sin(a) * (r + 130 * s)
        if e.get('namen', True): dr.text((tx + (90 if k == 0 else -120) * s, ty), t, font=font(40 * s), fill=INK, anchor='mm')


ICE = (190, 225, 245)
def kuehlschrank(dr, x, y, s, e, p):
    """Kühlschrank (Unterkante bei x, y); offen=true → Tür offen, innen Fächer; inhalt: Liste von Becher-Elementen
    (relativ zur Mitte, dx/dy), die im Fach stehen; eng=true → Fächer voll mit Kartons (kaum Platz)."""
    w, h = 230 * s, 640 * s
    dr.rounded_rectangle((x - w, y - h, x + w, y), 30 * s, fill=(235, 238, 242), outline=(60, 64, 70), width=int(6 * s))
    if e.get('offen'):
        dr.rounded_rectangle((x - w + 25 * s, y - h + 25 * s, x + w - 25 * s, y - 25 * s), 18 * s, fill=(200, 225, 240))
        for k in (1, 2): dr.line((x - w + 25 * s, y - h + k * h / 3, x + w - 25 * s, y - h + k * h / 3), fill=(150, 170, 190), width=int(6 * s))
        if e.get('eng'):
            for k, c in enumerate([(220, 120, 90), (240, 200, 90), (120, 170, 120), (180, 120, 200)]):
                bx = x - w + 60 * s + k * 95 * s
                dr.rectangle((bx, y - h + h / 3 - 120 * s, bx + 80 * s, y - h + h / 3 - 6 * s), fill=c)
                dr.rectangle((bx + 5 * s, y - 25 * s - 140 * s, bx + 85 * s, y - 25 * s), fill=c)
        for b in e.get('inhalt', []):
            becher(dr, x + b.get('dx', 0) * s, y - h + 2 * h / 3 - 6 * s, b.get('s', 0.7) * s, b, p)
    else:
        dr.line((x - w, y - h * 0.62, x + w, y - h * 0.62), fill=(60, 64, 70), width=int(5 * s))
        for yy in (y - h * 0.8, y - h * 0.4): dr.rounded_rectangle((x + w - 50 * s, yy - 50 * s, x + w - 32 * s, yy + 50 * s), 8 * s, fill=(150, 155, 160))

def becher(dr, x, y, s, e, p):
    """Schale mit Eis-Mischung (Unterkante bei x, y). heiss=true → Dampf; temp: Beschriftung („100 °C“);
    frieren: [start, ende] (0–1 der Szene) → Eis wächst in dieser Zeit von oben; gefroren=true → schon fest (mit Haken optional)."""
    w, h = 110 * s, 120 * s
    c = tuple(e.get('farbe', (245, 235, 210)))
    k = 1.0 if e.get('gefroren') else 0.0
    if 'frieren' in e:
        a, b = e['frieren']; k = max(0, min(1, (p - a) / max(0.01, b - a)))
    dr.polygon([(x - w, y - h), (x + w, y - h), (x + w * .75, y), (x - w * .75, y)], fill=(90, 150, 210), outline=(50, 90, 140))
    dr.ellipse((x - w, y - h - 22 * s, x + w, y - h + 22 * s), fill=c, outline=(50, 90, 140), width=int(4 * s))
    if k > 0:
        dr.ellipse((x - w * k, y - h - 22 * s * k, x + w * k, y - h + 22 * s * k), fill=ICE)
        for i in range(int(6 * k)):
            a2 = i * 1.05 + 0.3
            dr.line((x, y - h, x + math.cos(a2) * w * .8 * k, y - h + math.sin(a2) * 18 * s * k), fill=WHITE, width=int(3 * s))
    if e.get('heiss') and k < 0.3:
        for i, dx in enumerate((-45, 0, 45)):
            ph = (NOW * 1.3 + i * 0.33) % 1
            pts = [(x + dx * s + math.sin((ph + j * .12) * 9) * 14 * s, y - h - 40 * s - (ph * 120 + j * 22) * s) for j in range(5)]
            dr.line(pts, fill=(200, 200, 205), width=int(7 * s), joint='curve')
    if e.get('temp'):
        col = RED if e.get('heiss') else BLUE
        dr.text((x, y + 55 * s), e['temp'], font=font(48 * s), fill=col, anchor='mm')
    if e.get('name'):
        dr.text((x, y + (110 if e.get('temp') else 55) * s), e['name'], font=font(40 * s), fill=INK, anchor='mm')

def thermometer(dr, x, y, s, e, p):
    """Thermometer (Mitte x, y): Säule fällt von von bis bis (°C) während der Szene; zeigt den Wert daneben."""
    h = 420 * s
    v = e['von'] + (e['bis'] - e['von']) * ease(p * e.get('tempo', 1.2))
    lo, hi = e.get('min', -20), e.get('max', 100)
    dr.rounded_rectangle((x - 26 * s, y - h / 2, x + 26 * s, y + h / 2), 26 * s, fill=WHITE, outline=(80, 80, 80), width=int(5 * s))
    dr.ellipse((x - 48 * s, y + h / 2 - 30 * s, x + 48 * s, y + h / 2 + 66 * s), fill=RED if v > 0 else BLUE)
    top = y + h / 2 - (v - lo) / (hi - lo) * (h - 40 * s)
    dr.rectangle((x - 12 * s, top, x + 12 * s, y + h / 2), fill=RED if v > 0 else BLUE)
    dr.text((x + 70 * s, top), f"{v:.0f} °C", font=font(52 * s), fill=INK, anchor='lm')


FUR = (170, 165, 160)
def ratte(dr, x, y, s, e, p):
    """Laborratte (Mitte x, y, Blick nach rechts; spiegeln=true → links). etikett: Schild darüber („schlau“/„dumm“, Farbe farbe);
    lauf=true → wackelt beim Laufen; schubs=true → ein Finger stupst sie von hinten an."""
    d = -1 if e.get('spiegeln') else 1
    bob = math.sin(NOW * 14) * 6 * s if e.get('lauf') else 0
    y = y + bob
    dr.line([(x - d * 95 * s, y + 10 * s), (x - d * 150 * s, y - 10 * s), (x - d * 200 * s, y + 25 * s)], fill=(230, 160, 170), width=int(7 * s), joint='curve')  # Schwanz
    dr.ellipse((x - 100 * s, y - 45 * s, x + 60 * s, y + 40 * s), fill=FUR)                               # Körper
    hx = x + d * 70 * s
    dr.polygon([(hx - d * 25 * s, y - 35 * s), (hx + d * 65 * s, y + 5 * s), (hx - d * 25 * s, y + 30 * s)], fill=FUR)  # Kopf
    dr.ellipse((hx + d * 55 * s - 9 * s, y - 4 * s, hx + d * 55 * s + 9 * s, y + 14 * s), fill=(230, 140, 150))  # Nase
    dr.ellipse((hx - 30 * s, y - 60 * s, hx + 4 * s, y - 26 * s), fill=(230, 170, 175), outline=FUR, width=int(6 * s))  # Ohr
    dr.ellipse((hx + d * 18 * s - 6 * s, y - 14 * s, hx + d * 18 * s + 6 * s, y - 2 * s), fill=(30, 30, 30))   # Auge
    for fx in (-60, 20): dr.line((x + fx * s, y + 35 * s, x + fx * s - d * 8 * s, y + 55 * s), fill=(230, 160, 170), width=int(6 * s))
    if e.get('etikett'):
        t = e['etikett']; f = font(44 * s); tw = dr.textlength(t, font=f)
        c = tuple(e.get('farbe', GREEN))
        dr.line((x, y - 50 * s, x, y - 110 * s), fill=(120, 90, 60), width=int(6 * s))
        dr.rounded_rectangle((x - tw / 2 - 22 * s, y - 175 * s, x + tw / 2 + 22 * s, y - 105 * s), 14 * s, fill=c)
        dr.text((x, y - 140 * s), t, font=f, fill=WHITE, anchor='mm')
    if e.get('schubs'):
        k = 0.5 + 0.5 * math.sin(NOW * 9)
        fx = x - d * (130 + 30 * k) * s
        dr.rounded_rectangle((fx - d * 90 * s, y - 20 * s, fx, y + 10 * s), 14 * s, fill=SKIN)

def labyrinth(dr, x, y, s, e, p):
    """Labyrinth von oben (Mitte x, y); eine kleine Ratte läuft mit der Szene den Weg ab (tempo: Anteil des Wegs pro Szene, ziel=true → Käse)."""
    w = 380 * s
    dr.rectangle((x - w, y - w, x + w, y + w), fill=(235, 228, 210), outline=(90, 70, 50), width=int(10 * s))
    walls = [(-1, -0.5, 0.5, -0.5), (-0.5, 0, 1, 0), (-1, 0.5, 0.5, 0.5), (0.5, -1, 0.5, -0.5), (-0.5, 0.5, -0.5, 1)]
    for a, b, c2, d2 in walls: dr.line((x + a * w, y + b * w, x + c2 * w, y + d2 * w), fill=(90, 70, 50), width=int(10 * s))
    path = [(-0.75, -0.8), (0.25, -0.8), (0.25, -0.25), (-0.75, -0.25), (-0.75, 0.25), (0.75, 0.25), (0.75, 0.8), (0, 0.8)]
    if e.get('ziel', True):
        cx, cy = x + 0 * w, y + 0.8 * w
        dr.polygon([(cx - 40 * s, cy + 25 * s), (cx + 40 * s, cy + 25 * s), (cx + 40 * s, cy - 15 * s)], fill=(250, 200, 60))
    k = min(1, ease(p * e.get('tempo', 1.0))) * (len(path) - 1)
    i = min(int(k), len(path) - 2); f = k - i
    px = path[i][0] + (path[i + 1][0] - path[i][0]) * f; py = path[i][1] + (path[i + 1][1] - path[i][1]) * f
    dr.ellipse((x + px * w - 28 * s, y + py * w - 18 * s, x + px * w + 28 * s, y + py * w + 18 * s), fill=FUR)
    dr.line((x + px * w - 28 * s, y + py * w, x + px * w - 60 * s, y + py * w + 10 * s), fill=(230, 160, 170), width=int(4 * s))


def hund(dr, x, y, s, e, p):
    """Border Collie (Pfoten bei y, Mitte x, Blick nach rechts; spiegeln=true → links). lauf=true → wippt; maul: Farbe eines Spielzeugs im Maul;
    denkt=true → Gedankenblase mit Fragezeichen; wedelt immer mit dem Schwanz."""
    d = -1 if e.get('spiegeln') else 1
    bob = abs(math.sin(NOW * 9)) * 10 * s if e.get('lauf') else 0
    y = y - bob
    BLK, WHT = (35, 35, 40), (245, 245, 240)
    wag = math.sin(NOW * 12) * 25
    tx = x - d * 120 * s
    dr.line([(tx, y - 150 * s), (tx - d * 50 * s, y - 210 * s - wag * s)], fill=BLK, width=int(18 * s))          # Schwanz
    for lx in (-85, -55, 55, 85):                                                                                   # Beine
        dr.rounded_rectangle((x + d * lx * s - 11 * s, y - 110 * s, x + d * lx * s + 11 * s, y), 8 * s, fill=BLK if abs(lx) == 85 else WHT)
    dr.ellipse((x - 130 * s, y - 200 * s, x + 130 * s, y - 90 * s), fill=BLK)                                       # Körper
    dr.ellipse((x + d * 40 * s - 55 * s, y - 185 * s, x + d * 40 * s + 55 * s, y - 95 * s), fill=WHT)               # weiße Brust
    hx, hy = x + d * 135 * s, y - 230 * s
    dr.ellipse((hx - 62 * s, hy - 55 * s, hx + 62 * s, hy + 55 * s), fill=BLK)                                     # Kopf
    dr.polygon([(hx - 8 * s, hy - 50 * s), (hx + 8 * s, hy - 50 * s), (hx + d * 75 * s, hy + 18 * s), (hx + d * 75 * s, hy + 40 * s), (hx, hy + 52 * s)], fill=WHT)  # Blesse/Schnauze
    for ex in (-38, 38): dr.polygon([(hx + ex * s - 22 * s, hy - 40 * s), (hx + ex * s + 22 * s, hy - 40 * s), (hx + ex * s + d * 8 * s, hy - 95 * s)], fill=BLK)  # Ohren
    dr.ellipse((hx + d * 78 * s - 12 * s, hy + 14 * s, hx + d * 78 * s + 12 * s, hy + 36 * s), fill=(20, 20, 20))  # Nase
    dr.ellipse((hx + d * 28 * s - 9 * s, hy - 12 * s, hx + d * 28 * s + 9 * s, hy + 6 * s), fill=(60, 40, 25))      # Auge
    if e.get('maul'):
        c = tuple(e['maul']); dr.ellipse((hx + d * 60 * s - 26 * s, hy + 32 * s, hx + d * 60 * s + 26 * s, hy + 84 * s), fill=c, outline=(40, 40, 40), width=int(3 * s))
    if e.get('denkt'):
        bx, by = hx + d * 40 * s, hy - 210 * s
        for k, r in enumerate((12, 20)): dr.ellipse((hx + d * (20 + k * 15) * s - r * s, hy - (95 + k * 40) * s - r * s, hx + d * (20 + k * 15) * s + r * s, hy - (95 + k * 40) * s + r * s), fill=WHITE, outline=INK, width=int(3 * s))
        dr.ellipse((bx - 75 * s, by - 60 * s, bx + 75 * s, by + 60 * s), fill=WHITE, outline=INK, width=int(4 * s))
        dr.text((bx, by), e.get('gedanke', '?'), font=font(70 * s), fill=ORANGE, anchor='mm')

TOYS = [(230, 80, 80), (90, 170, 235), (240, 200, 60), (90, 200, 120), (190, 110, 235), (240, 140, 60)]
def spielzeug(dr, x, y, s, e, p):
    """Haufen bunter Spielzeuge (Unterkante y): n Stück erscheinen nacheinander; neu: Index eines Spielzeugs, das blinkt (das unbekannte);
    namen=true → kleine Namensschilder über den ersten drei."""
    n = e.get('n', 12); shown = int(n * min(1, ease(p * 2.5)) + 0.999)
    rnd = random.Random(7)
    for i in range(shown):
        r, c = divmod(i, 6); gx = x + (c - 2.5) * 95 * s + rnd.uniform(-15, 15) * s; gy = y - r * 85 * s - 40 * s
        col = TOYS[i % len(TOYS)]; kind = i % 3
        if e.get('neu') == i and int(NOW * 4) % 2: col = WHITE
        if kind == 0: dr.ellipse((gx - 38 * s, gy - 38 * s, gx + 38 * s, gy + 38 * s), fill=col, outline=(40, 40, 40), width=int(3 * s))           # Ball
        elif kind == 1: dr.ellipse((gx - 46 * s, gy - 16 * s, gx + 46 * s, gy + 16 * s), fill=col, outline=(40, 40, 40), width=int(3 * s))        # Frisbee
        else:
            dr.ellipse((gx - 38 * s, gy - 38 * s, gx + 38 * s, gy + 38 * s), outline=col, width=int(16 * s))                                          # Ring
    if e.get('namen'):
        for i, t in enumerate(e.get('namen_liste', ['Ball', 'Frisbee', 'Ring'])[:3]):
            gx = x + (i - 2.5) * 95 * s; dr.text((gx, y - 140 * s - (i % 2) * 40 * s), t, font=font(30 * s), fill=INK, anchor='mm')

ZPOS = [(-190, -110), (170, -120), (-60, -10), (210, 80), (-200, 110), (30, -130), (120, 10), (-170, 0), (0, 110)]
def touchscreen(dr, x, y, s, e, p):
    """Touchscreen mit Zahlen (zahlen: Liste, z. B. [2,3,5,8,9]); maske: 0–1 → ab diesem Szenenanteil weiße Quadrate;
    getippt: 0–1 → ab da werden die Quadrate der Reihe nach angetippt (grüner Rand)."""
    w, h = 560 * s, 390 * s
    dr.rounded_rectangle((x - w / 2 - 18 * s, y - h / 2 - 18 * s, x + w / 2 + 18 * s, y + h / 2 + 18 * s), 20 * s, fill=(40, 40, 44))
    dr.rectangle((x - w / 2, y - h / 2, x + w / 2, y + h / 2), fill=(15, 18, 24))
    dr.rectangle((x - 50 * s, y + h / 2 + 18 * s, x + 50 * s, y + h / 2 + 60 * s), fill=(40, 40, 44))
    zs = e.get('zahlen', [2, 3, 5, 8, 9]); mk = e.get('maske'); gt = e.get('getippt')
    shown = min(len(zs), int(ease(p * 4) * len(zs) + 0.999)) if e.get('nacheinander') else len(zs)
    for i, z in enumerate(zs[:shown]):
        dx, dy = ZPOS[(z - 1) % len(ZPOS)]
        cx, cy = x + dx * s * 1.1, y + dy * s * 1.1
        if mk is not None and p >= mk:
            col = (255, 255, 255)
            n_tip = 0 if gt is None or p < gt else int((p - gt) / max(0.01, 1 - gt) * len(zs) * 1.3) + 1
            dr.rectangle((cx - 34 * s, cy - 34 * s, cx + 34 * s, cy + 34 * s), fill=col,
                         outline=GREEN if i < n_tip else col, width=int(8 * s))
        else:
            dr.text((cx, cy), str(z), font=font(78 * s), fill=WHITE, anchor='mm')

# Open-Peeps-Figur (assets/figuren/<name>-<gesicht>.png, CC0): Füße bei (x, y), Höhe h; spricht=true → Mund bewegt sich,
# solange die Stimme spricht; blinzelt alle paar Sekunden. gesicht: neutral | froh | traurig | staunen; spiegeln=true
FIG = {}
def kiste(dr, x, y, s, e, p):
    """Schlichte schwarze Aufbewahrungskiste (Unterkante bei y); "teile": true = noch flach in Einzelteilen."""
    if e.get('teile'):
        for i, (dx, dy, w, h) in enumerate([(-170, -40, 200, 26), (40, -40, 200, 26), (-170, -90, 200, 26), (40, -90, 200, 26), (-80, -140, 260, 26)]):
            dr.rectangle((x + dx * s, y + dy * s, x + (dx + w) * s, y + (dy + h) * s), fill=(45, 45, 52), outline=(20, 20, 24), width=int(3 * s))
        for dx in (-140, -60, 30, 110): dr.ellipse((x + dx * s, y - 18 * s, x + (dx + 14) * s, y - 4 * s), fill=(190, 190, 200))
        return
    w, h = 300 * s, 210 * s
    dr.polygon([(x - w / 2, y - h), (x - w / 2 + 60 * s, y - h - 50 * s), (x + w / 2 + 60 * s, y - h - 50 * s), (x + w / 2, y - h)], fill=(70, 70, 80), outline=(20, 20, 24))
    dr.polygon([(x + w / 2, y - h), (x + w / 2 + 60 * s, y - h - 50 * s), (x + w / 2 + 60 * s, y - 50 * s), (x + w / 2, y)], fill=(35, 35, 42), outline=(20, 20, 24))
    dr.rectangle((x - w / 2, y - h, x + w / 2, y), fill=(50, 50, 58), outline=(20, 20, 24), width=int(4 * s))
    dr.rounded_rectangle((x - 40 * s, y - h / 2 - 12 * s, x + 40 * s, y - h / 2 + 12 * s), 10 * s, fill=(25, 25, 30))
    if e.get('preis'): dr.text((x, y - h - 110 * s), e['preis'], font=font(70 * s), fill=tuple(e.get('farbe', (240, 140, 60))), anchor='mm')

def origami(dr, x, y, s, e, p):
    """Gefalteter Papiervogel (Kranich, Mitte bei x/y); "schief": true = krumpelige Anfänger-Version."""
    c = tuple(e.get('farbe', (235, 120, 150))); d = tuple(max(0, v - 50) for v in c)
    j = (lambda v: v + (18 if e.get('schief') else 0) * s)
    dr.polygon([(x - 160 * s, y - 20 * s), (x, y - j(140)), (x + 20 * s, y + 10 * s)], fill=c, outline=d)
    dr.polygon([(x + 20 * s, y + 10 * s), (x + 150 * s, y - j(120)), (x + 40 * s, y + 40 * s)], fill=d, outline=d)
    dr.polygon([(x - 160 * s, y - 20 * s), (x - 210 * s, y - j(110)), (x - 130 * s, y - 10 * s)], fill=c, outline=d)
    dr.polygon([(x - 40 * s, y + 20 * s), (x + 40 * s, y + 40 * s), (x, y + 70 * s)], fill=d)
    if e.get('preis'): dr.text((x, y - 210 * s), e['preis'], font=font(66 * s), fill=tuple(e.get('pfarbe', (240, 140, 60))), anchor='mm')

def fig_img(name, mood, h, flip):
    key = (name, mood, int(h), flip)
    if key not in FIG:
        im = Image.open(os.path.join(ROOT, 'assets/figuren', f'{name}-{mood}.png')).convert('RGBA')
        im = im.crop(im.getbbox()); im = im.resize((max(1, int(im.width * h / im.height)), int(h)), Image.LANCZOS)
        FIG[key] = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    return FIG[key]
def speaking(now): return any(t['start'] <= now < t['end'] for t in times)
def figur(dr, x, y, s, e, p):
    mood = e.get('gesicht', 'neutral'); now = NOW
    seed = hash(e.get('name', '')) % 97
    if e.get('spricht') and speaking(now) and int(now * 7 + seed) % 2: mood = 'spricht'
    elif (now + seed * 0.37) % 3.3 < 0.12: mood = 'zu'
    im = fig_img(e['name'], mood, e.get('h', 700) * s, e.get('spiegeln', False))
    CANVAS.paste(im, (int(x - im.width / 2), int(y - im.height)), im)

DRAW = {k: v for k, v in globals().items() if k in 'kind erwachsene tisch marshmallow tuer zaehler uhr text balken gruppe kreuz haken stifte sticker frage figur glaeser bildschirm kasse ball gorilla handy linien schimpanse touchscreen pferd karte trichter hammer kamera dunkel sonne stab brunnen erde kuehlschrank becher thermometer ratte labyrinth hund spielzeug kiste origami'.split()}

# ---------- Untertitel: 2–3 Wörter, mittig, Wort für Wort zeitlich verteilt ----------
chunks = []
for t in times:
    words = t['text'].split()
    groups, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == 3 or w[-1] in '.,:?!': groups.append(cur); cur = []
    if cur: groups.append(cur)
    n = sum(len(g) for g in groups); pos = t['start']
    for g in groups:
        dur = (t['end'] - t['start']) * len(g) / n
        chunks.append((pos, pos + dur, ' '.join(g))); pos += dur

def subtitle(dr, now):
    for a, b, txt in chunks:
        if a <= now < b:
            size = 74
            while size > 40 and dr.textlength(txt, font=font(size)) > W - 80: size -= 4
            f = font(size)
            dr.text((W / 2, SUB_Y), txt, font=f, fill=(30, 30, 34) if HELL else WHITE, anchor='mm', stroke_width=6, stroke_fill=WHITE if HELL else (20, 20, 22))
            return

# ---------- Rendern ----------
out = os.path.join(d, 'bild-short.mp4' if SHORT else 'bild.mp4')
proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                         '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
frames = int(total * FPS)
prev_last, cur_scene, last_im = None, None, None
for fi in range(frames):
    now = fi / FPS; NOW = now
    sc = next(s for s in scenes if s['t0'] <= now < s['t1'] or s is scenes[-1])
    if sc is not cur_scene: prev_last, cur_scene = last_im, sc
    p_scene = (now - sc['t0']) / max(0.1, sc['t1'] - sc['t0'])
    im = Image.new('RGB', (W, H), tuple(sc.get('bg', BG)))
    CANVAS = im
    dr = ImageDraw.Draw(im)
    for e in sc['els']:
        start = e.get('rein', 0)
        if p_scene < start: continue
        p = (p_scene - start) / max(0.05, 1 - start)
        x, y = e.get('x', W / 2), e.get('y', 900)
        if 'nach' in e: x, y = x + (e['nach'][0] - x) * ease(p * 1.5), y + (e['nach'][1] - y) * ease(p * 1.5)
        x, y = W / 2 + (x - W / 2) * ZOOM, (850 if SHORT else 950) + (y - 950) * ZOOM   # alles etwas größer, Bildmitte bleibt
        pop = ease((now - (sc['t0'] + start * (sc['t1'] - sc['t0']))) * 4)   # kurzes Hereinwachsen
        DRAW[e['typ']](dr, x, y + (1 - pop) * 30, e.get('s', 1) * ZOOM * (0.85 + 0.15 * pop), e, p)
    # langsamer Kamera-Zoom (bis 5 %) in jeder Szene – wirkt lebendiger als ein starres Bild
    z = 1 + 0.05 * ease(p_scene)
    if z > 1.001:
        cw, ch = W / z, SUB_TOP / z; cx, cy = W / 2, SUB_TOP * 0.5
        im.paste(im.crop((int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))).resize((W, SUB_TOP), Image.BILINEAR), (0, 0))
    # weiche Überblendung in den ersten 0,25 s einer neuen Szene
    if prev_last is not None and now - sc['t0'] < 0.25:
        im = Image.blend(prev_last, im, (now - sc['t0']) / 0.25); dr = ImageDraw.Draw(im)
    last_im = im.copy()
    # Einstiegsfrage groß in der ersten Sekunde (Hook)
    if spec.get('hook') and now < 2.2:
        a = ease(now * 4); hy = 260 if not SHORT else 200
        dr.text((W / 2, hy + (1 - a) * 40), spec['hook'], font=font(76), fill=(30, 30, 34) if HELL else WHITE, anchor='mm', align='center',
                spacing=20, stroke_width=8, stroke_fill=WHITE if HELL else (20, 20, 22))
    dr.rectangle((0, SUB_TOP, W, H), fill=tuple(sc.get('bg', BG)))
    subtitle(dr, now)
    proc.stdin.write(im.tobytes())
proc.stdin.close(); proc.wait()

# ---------- Ton ----------
# „Klare“ Stimme (Wunsch des Nutzers 23.11.): Dumpfes raus, Präsenz rein, Kompressor – wie bei Radio-/YouTube-Sprechern
KLAR = ('adeclick,highpass=f=90,equalizer=f=250:t=q:w=1.2:g=-2,equalizer=f=3000:t=q:w=1.5:g=3.5,'
        'acompressor=threshold=-18dB:ratio=2.5:attack=20:release=150:makeup=2,adeclick')   # sanft: schneller Kompressor erzeugte Knackser
final = os.path.join(d, 'video-short.mp4' if SHORT else 'video.mp4')
# Soundeffekte (selbst erzeugt, assets/sfx): Wusch beim Szenenwechsel, Plopp beim Erscheinen, Ticken bei Zählern/Uhren,
# Ding beim Haken, Brummen beim Kreuz – leise unter der Stimme
def sfx(name):
    import wave
    w = wave.open(os.path.join(ROOT, 'assets/sfx', name + '.wav'))
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
    return a.reshape(-1, w.getnchannels()).mean(1)
SR = 48000; track = np.zeros(int((total + 2) * SR), np.float32); last_pop = -1
def put(name, t, vol):
    a = sfx(name) * vol
    f = min(len(a), int(SR * 0.006)); a[:f] *= np.linspace(0, 1, f)   # 6 ms weicher Einstieg: harte Effekt-Anfänge klangen wie Knackser (15.12.)
    i = int(t * SR); track[i:i + len(a)] += a[:max(0, len(track) - i)]
# Soundeffekte seit 16.12. standardmäßig AUS: im Spektrogramm waren Ticken, Summer („falsch“) und Wusch als grelle Störgeräusche
# bis 16 kHz zu sehen – vermutlich die „Töne, die nicht reingehören“, die der Nutzer gehört hat. Nur mit "soundeffekte": true in szenen.json.
EFFEKTE = spec.get('soundeffekte', False)
for k, sc in enumerate(scenes if EFFEKTE else []):
    if k: put('wusch', sc['t0'], 0.35)
    for e in sc['els']:
        t = sc['t0'] + e.get('rein', 0) * (sc['t1'] - sc['t0'])
        if e['typ'] == 'kreuz': put('falsch', t, 0.35)
        elif e['typ'] == 'haken': put('ding', t, 0.3)
        elif e['typ'] in ('zaehler', 'uhr'):
            for j in range(10): put('tick', t + j * 0.11, 0.25)
        elif e.get('rein', 0) > 0 and t - last_pop > 0.3: put('plopp', t, 0.3); last_pop = t
import wave
with wave.open(os.path.join(d, 'sfx.wav'), 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(track, -1, 1) * 32767).astype(np.int16).tobytes())
mus = spec['musik']
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(d, 'stimme.wav'), '-af', f'atempo={SPEED}' + (',' + KLAR if spec.get('stimmeKlar', True) else ''), os.path.join(d, 'stimme-schnell.wav')], check=True)
# Knackser nach dem Zeitstrecken entfernen (seit 15.12., wie in video-reel.js/weltall3d.py)
try: subprocess.run(['/tmp/cb/bin/python', os.path.join(ROOT, 'stimmcheck.py'), '--reparieren', os.path.join(d, 'stimme-schnell.wav')], check=True)
except Exception as e: print('Knackser-Reparatur übersprungen:', e)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-i', os.path.join(d, 'stimme-schnell.wav'), '-stream_loop', '-1', '-i', mus, '-i', os.path.join(d, 'sfx.wav'), '-filter_complex',
                f'[1:a]adelay={int(LEAD*1000)}|{int(LEAD*1000)},aresample=48000,pan=stereo|c0=c0|c1=c0,apad=pad_dur=3[v];'
                f'[2:a]aresample=48000,volume={spec.get("musikLautstaerke", 0.08)},afade=t=in:d=1.5,afade=t=out:st={total-2:.2f}:d=2[m];'
                f'[3:a]aresample=48000,pan=stereo|c0=c0|c1=c0[x];'
                f'[v][m][x]amix=inputs=3:duration=first:normalize=0,atrim=0:{total:.2f},loudnorm=I=-15[a]',
                '-map', '0:v', '-map', '[a]', '-t', f'{total:.2f}', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', final], check=True)
print(f'Geschichte ({total:.1f} s) -> {final}')

# ---------- Für publish.js / youtube.js bereitlegen (out/<post>/video-reel.mp4 bzw. video-short.mp4) ----------
if spec.get('post'):
    import shutil
    o = os.path.join('out', spec['post']); os.makedirs(o, exist_ok=True)
    shutil.copy(final, os.path.join(o, 'video-short.mp4' if SHORT else 'video-reel.mp4'))
    json.dump({'version': 3, 'format': 'geschichte'}, open(os.path.join(o, 'video-layout.json'), 'w'))   # nicht von video-reel.js überschreiben lassen
    m = os.path.basename(spec['musik'])
    json.dump({'credit': spec['musikNachweis'], 'file': spec['musik']}, open(os.path.join(o, 'video-music.json'), 'w'), ensure_ascii=False)
    print(f'-> {o}/' + ('video-short.mp4' if SHORT else 'video-reel.mp4'))
