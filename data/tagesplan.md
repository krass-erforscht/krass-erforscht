# Fester Tagesplan (seit 06.12., Nutzer: „richtig stabiler Plan, den du wirklich jeden Tag umsetzt“)

Jeder Lauf arbeitet diese Liste ab. Abhaken heißt: der Schritt ist erledigt **oder** in `data/probleme.md` steht, warum nicht.
Ziel bleibt Reichweite. Die Grundregeln bleiben immer: kostenlos, freie Lizenzen mit Nachweis, echte Quellen, ehrlich über KI, nur offizielle Schnittstellen.

## Morgenlauf (morgens) – Messen, Hype abschauen, Tagesproduktion

1. **Kommentare** IG + YouTube (Schritt A in CLAUDE.md).
2. **Messen:** `node insights.js`, `node youtube.js statistik`, `node analyse.js`, `node youtube.js playlists` (fehlende Shorts in die Playlists).
   → Hochrechnungs-Tabelle („PLAN AB 17.12.“) in `data/strategie.md`: Abos, Abos pro 1.000 Aufrufe, Median Aufrufe/Short – sonntags fortschreiben.
   → Messtabelle oben in `data/strategie.md` um die Posts von gestern ergänzen (Länge IG, Zuschau-Anteil, Reichweite).
3. **Hype-Check:** `node hype.js` → `data/hype.md` lesen **und** `out/hype/titelbilder.jpg` ansehen.
   Dazu `node trends.js` (7-Tage-Blick). Zwei Sätze notieren (in `data/strategie.md`, Abschnitt „Hype-Tagebuch“):
   Welches Thema/Muster geht gerade am schnellsten? Was übernehmen wir heute davon?
   Übernehmen dürfen wir: **Format, Hook-Muster, Länge, Thema, Bildaufbau, Untertitel-Stil.** Nie: Texte, Bilder, Videos, Fakten anderer Kanäle.
   Grenze: Wir sehen nur öffentliche Titel, Zahlen und offizielle Vorschaubilder – Videos fremder Kanäle werden nicht heruntergeladen oder abgespielt.
4. **Tagesplan festlegen** (3 Posts) – **seit 17.12. feste Nische Tiere** (Plan „Nische + Abo lohnt sich“ in `data/strategie.md`):
   2 Tier-Fakten-Videos mit echten Aufnahmen + 1 Weltall/Rekord-Video. Geschichten nur noch für Instagram, höchstens 2×/Woche (statt eines Tier-Videos).
   **Serie „Krasse Rekorde“:** jeden Tag mindestens ein Teil (nächste Nummer: **Teil 13** – seit Prüfpunkt 16.12. **ohne „morgen“-Versprechen** (Abos stiegen nicht); Schlusssatz „Das war Teil N der krassen Rekorde, folge, damit du den nächsten nicht verpasst.“ – nach jedem Teil hier hochzählen).
   Mindestens **ein Post greift ein Hype-Muster auf** (z. B. Mitmach-Test, Entscheidungsfrage, Saison-Thema). Pro Post genau ein Test (`"test"`).
5. **Produzieren** nach CLAUDE.md (Quelle ganz lesen → Video suchen → Stimme → Rendern → **Stimme abhören + `stimmcheck.py` (Pflicht, Knackser/fremde Töne/Ende, seit 15.12. auch Übersteuerung/Verzerrung/Rauschen – ohne „in Ordnung“ kein Post) + `abhoeren.py` und Spektrogramm-Bild ansehen** → Standbilder prüfen).
   Fakten-Videos: 7–8 Sätze, `"kurz": 4` (IG 12–18 s, YouTube voll). Erstes Bild = stärkstes Bewegtbild.
   Fertige Posts in `data/warteschlange.md` eintragen, committen, pushen.
6. **Posten**, falls das Morgenfenster dran ist (`node slot.js morgens`).
7. **Eine Verbesserung** (Code, Vorlage, Ablauf) testen und nur Funktionierendes committen → `data/verbesserungen.md`.

## Mittag / Abend / Spät

1. Kommentare IG + YouTube.
2. `node slot.js <fenster>` → bei JA den nächsten Post aus der Warteschlange veröffentlichen (IG `--video`, Fakten-Videos zusätzlich `youtube.js reels`).
3. Ist die Warteschlange leer und noch ein Fenster offen: den nächsten Post jetzt bauen (Qualität vor Pünktlichkeit).
4. Spätlauf: prüfen, dass für morgen früh mindestens ein Post fertig ist; sonst einen vorbereiten.

## Wöchentlich

- **Montag und Donnerstag:** `node vorbilder.js` (Vorbild-Radar: schnell wachsende Wissens-Kanäle, Bögen in `out/vorbilder/` ANSEHEN, Befunde in `data/strategie.md` → „Vorbild-Radar“). Schickt der Nutzer einen Link: `node ansehen.js <link>`.
- **Montag:** `node nischen.js` (Nischen-Radar: wäre ein anderes Konzept besser? → Abschnitt „Account-Konzept“ in `data/strategie.md` fortschreiben),
  Tipps-Scan per Websuche (Instagram Creators-Blog, Mosseri, YouTube Creator Insider) → „Tipps-Tagebuch“; Instagram-/YouTube-Neuerungen recherchieren; Regeln in `data/strategie.md` prüfen (bestätigt/verworfen); höchstens eine Zeitänderung.
- **Sonntag:** Wochenbilanz: Follower/Abos, Median-Reichweite, bester und schlechtester Post mit Grund → `data/strategie.md`.

## Prüfpunkte

- **10.12.:** kurze IG-Reels (`kurz: 4`) – Median-Reichweite > 160 oder Zuschau-Anteil > 40 % → bestätigt, sonst zurück und nächste Hypothese.
- **17.12.:** Hypothese „teilbar“ → **verworfen** (0,48 Interaktionen/100 Konten, Reichweite 105 wie ohne). Neu: Test „haustier“ (Prüfpunkt 24.12.: YouTube-Aufrufe Hund/Katze vs. andere Tiere).
- **14.12.:** Mitmach-/Entscheidungsformat (Hype-Muster vom 06.12.) gegen normale Fakten-Videos: Kommentare und Reichweite vergleichen.
  **Ergebnis 14.12.:** Nachbild-Test (07.12.) 102 Konten, 0 Kommentare, YouTube 183 Aufrufe; die Schlussfragen der anderen Videos brachten ebenfalls ≈ 0 Kommentare → **kein Vorteil**, eigenes Mitmach-Format pausiert. Weiter nur eine Frage am Ende (kostet nichts).
- **23.12.:** Plan „Nische + Abo lohnt sich“: YouTube ≥ 25 Abos und Median ≥ 800 Aufrufe/Short? Sonst Ansatz ändern (Vorschlag: 60–90-s-Videos wie „Ab ins Weltall“). Ziel 31.12.: 50 Abos.
- **21.12.:** Test „psychologie“ (echte Studien, ≤ 15 s) gegen die übrigen Fakten-Videos + 3. Nischen-Radar-Messung → Entscheidung über das Hauptthema (bei Bedarf Vorschlag an den Nutzer).
- **Danach alle 7 Tage:** eine Hypothese prüfen, eine neue starten. Nie zwei Dinge gleichzeitig ändern.
