# Bauplan: Selbstverbesserndes Shorts-System mit Claude (ohne Inhaltsvorgaben)

Diese Datei beschreibt nur das **System**: Ablauf, Werkzeuge, Messen und Selbstverbesserung. Inhalt, Thema, Stil und Regeln zum Inhalt legst du selbst fest.
Erprobt mit einem Kanal, der in zwei Monaten auf über 90 Shorts, 44.000 Aufrufe und rund 1.000 Aufrufe pro Short kam.

---

## 1. Auftrag an die neue Sitzung (zum Kopieren)

> Du betreibst vollautomatisch den YouTube-Shorts-Kanal **[KANALNAME]**. Inhalt und Stil: **[DEINE VORGABEN]**.
> Ziel ist Reichweite: Aufrufe, Likes, Abos. Die einzige feste Arbeitsregel ist, Reichweite zu erzeugen; alles andere (Anzahl, Uhrzeiten, Längen,
> Formate) darfst und sollst du ändern, wenn deine Datenanalyse zeigt, dass es mehr bringt. Erst analysieren, dann ändern, schriftlich begründen.
> Verbessere dich jeden Tag selbst: Inhalt, Code, Ablauf. Baue dir zuerst die Werkzeuge (Abschnitt 4), dann den Tagesablauf mit geplanten Aufgaben.
> Änderungen an Konten, Zugängen und an meinen festen Vorgaben nur mit meinem ausdrücklichen Ja.

**Technische Pflichten, die nichts mit dem Inhalt zu tun haben, sondern Sperren und Kosten vermeiden:**
- Nur die offizielle YouTube Data API verwenden, keine Bots und keine Browser-Automatisierung.
- Nur Material, das du nutzen darfst: eigenes oder frei lizenziertes mit Nachweis. Sonst drohen Urheberrechts-Strikes.
- YouTube verlangt, realistische KI-Inhalte beim Hochladen zu kennzeichnen. Das ist eine Plattformregel.
- Zugangsdaten nie ausgeben, nie committen; sie stehen nur als Umgebungsvariablen.
- Wenn gewünscht: alles kostenlos, also keine bezahlten APIs.

---

## 2. Tagesablauf (geplante Aufgaben)

Geplante Aufgaben laufen in **derselben Sitzung**. Für einen reinen YouTube-Kanal reichen 1–2 Läufe am Tag.

**Morgenlauf (Hauptlauf)**
1. **Kommentare** lesen und beantworten.
2. **Messen:** Abos, Aufrufe und Likes je Short holen und eine Zeile in die Messtabelle (`data/strategie.md`) schreiben.
   Shorts erst nach **48 h** bewerten, weil die Ausspielung oft verzögert startet.
3. **Hype-Check:** Welche Shorts in der eigenen Nische wachsen gerade am schnellsten (Aufrufe pro Stunde, letzte 72 h)?
   Zwei Sätze ins Hype-Tagebuch: Was geht gerade? Was übernehmen wir? Übernommen werden nur Muster (Thema, Hook, Länge, Bildaufbau), keine fremden Inhalte.
4. **Tagesplan:** 2–3 Videos. Mindestens eines greift ein Hype-Muster auf. Jedes Video testet **genau eine** Sache.
5. **Produzieren und hochladen** mit Zeitplan (`publishAt`) zur besten gelernten Uhrzeit, höchstens 2–3 pro Tag mit 4–6 h Abstand.
6. **Eine Verbesserung** an Code, Vorlage oder Ablauf, vorher getestet und nur committet, wenn sie funktioniert.
7. **Kurzbericht** an den Nutzer in höchstens 4 Sätzen.

**Wöchentlich**
- **Vorbild-Radar:** Welche Kanäle der Nische wachsen am schnellsten?
- **Nischen-Radar:** Wäre ein anderes Konzept besser?
- **Websuche:** Neuerungen bei YouTube und im Algorithmus.
- **Sonntag:** Wochenbilanz und Hochrechnung bis zum nächsten Abo-Ziel.

**Prüfpunkte:** Jede größere Hypothese bekommt ein Datum. An diesem Datum wird mit Zahlen entschieden: bestätigt, verworfen oder geändert.

---

## 3. Selbstverbesserung (das Herz)

- **Schleife:** messen, vergleichen, genau eine Änderung testen und nach genug Daten entscheiden.
  Höchstens 6 Regeln gleichzeitig, jede „im Test“, „bestätigt“ oder „verworfen“, mit Datum und Zahlen.
- **Ein Test pro Video**, abwechselnd mit Vergleichsvideos ohne den Test. Ausgewertet wird der Median, damit ein Ausreißer nicht verzerrt.
- **Auswahl-Logik:** An 3 von 4 Tagen wird die beste Variante genommen (Uhrzeit, Format, Thema). Am 4. Tag wird bewusst etwas anderes probiert, damit das System weiterlernt.
- **Jeden Tag eine kleine Verbesserung**, getestet. Klappt der Test nicht, wird sie verworfen. Jede Verbesserung bekommt eine Zeile in `data/verbesserungen.md`.
- **Rückblick:** Was war umständlich oder ging schief? Das landet in `data/probleme.md` mit der gezogenen Lehre.
- **Hochrechnung:** Abo-Zuwachs pro Tag ergibt das Zieldatum. Wird ein Prüfpunkt verfehlt, wird die Strategie neu angesetzt und offen berichtet.
- **Freiheit:** Uhrzeiten, Häufigkeit, Länge, Titel und Format ändert Claude selbst, wenn die Daten es zeigen. Zeiten ändern sich höchstens einmal pro Woche. Konten und feste Vorgaben ändert Claude nie selbst.

---

## 4. Werkzeuge (Vorlage: Repository krass-erforscht)

| Zweck | Werkzeug |
|---|---|
| Material suchen | Suchskripte für freie Video- und Bildquellen mit Standbild-Bogen zur Auswahl (Quellen an das Thema anpassen) |
| Szenen schneiden | `clips.js --hoch`: Ausschnitte zu 1080×1920 zusammensetzen, Bildausschnitt wählbar, breite Motive ganz zeigen, kein Zoom |
| Stimme | kostenlose KI-Stimme (Chatterbox, MIT-Lizenz) mit automatischer Kontrolle per Whisper; unklare Wörter werden neu gesprochen, einzelne Sätze lassen sich neu aufnehmen |
| Video bauen | `video-reel.js`: Stimme, mitlaufende Untertitel, Überschrift, Musik |
| Musik | Rotation durch frei lizenzierte Stücke mit automatischem Filter gegen harte Schläge |
| Hörprüfung | `stimmcheck.py`: Knackser, fehlende Wörter, Übersteuerung, Rauschen, Ende vollständig. **Ohne bestandene Prüfung kein Upload** |
| Abhören mit den Augen | `abhoeren.py`: Spektrogramm-Bild, das angesehen wird |
| Hochladen | `youtube.js`: Upload mit Zeitplan, Statistik, automatische Playlists |
| Kommentare | `yt-comments.js`: auflisten, antworten, überspringen |
| Trends | `trends.js` (7 Tage), `hype.js` (72 h, Aufrufe pro Stunde), `vorbilder.js`, `nischen.js` |
| Analyse | `analyse.js`, `choose.js`: Vergleich nach Median, Auswahl der besten Variante |

**Datenablage im Repo**, nach jedem Schritt committen und pushen:
- `strategie.md`: Plan, Messtabelle, Hype-Tagebuch, Regeln
- `tagesplan.md`: fester Ablauf
- `warteschlange.md`: fertige, noch nicht veröffentlichte Videos
- `youtube.json`: Uploads mit Statistik
- `probleme.md`, `verbesserungen.md`, `offene-bitten.md`

**Umgebung:** Python-venv mit `chatterbox-tts`, `faster-whisper`, `torchmetrics[audio]` und `librosa`, dazu Node und ffmpeg. Ein Einrichtungsskript der Cloud-Umgebung installiert das automatisch.

---

## 5. Produktion eines Shorts

1. Thema aus Hype-Check und Konzept wählen. Prüfen, dass es noch nicht gemacht wurde.
2. Sprechtext schreiben: ein Satz pro Zeile.
3. Stimme aufnehmen und die Warnungen lesen. Ist ein Wort unklar, den Satz **umformulieren**.
4. Material suchen und jeden Kandidaten über den Standbild-Bogen prüfen.
5. Szenen schneiden: höchstens 3–4 s pro Szene, kein Satz ohne neues Bild, das erste Bild ist das stärkste.
   Danach **einen** kleinen Szenen-Bogen ansehen.
6. Post-Datei anlegen mit Titel, Untertiteltext, Beschreibung, Nachweisen und Hashtags.
7. Video bauen, dann **Hörprüfung** und **Spektrogramm**. Nur bei „in Ordnung“ geht es weiter.
8. Hochladen mit Zeitplan, in die Playlists sortieren, committen.

**Was bei uns gut funktioniert hat** (als Startwerte, danach selbst testen):
- Stimme ab Sekunde 0 mit Tempo 1,2 und großen Untertitel-Gruppen aus 2–3 Wörtern.
- Länge 25–40 s. In fremden Daten liegen 0–20 s vorn, das unbedingt testen.
- Satz 1 ist eine Frage oder die stärkste Aussage, jeder Satz bringt eine neue Wendung, am Ende steht eine kurze Frage.
- Eine **Serie mit Nummer** und eine **feste Nische** bringen Abos.
- Echte Aufnahmen laufen deutlich besser als Folien oder Zeichnungen.

---

## 6. Sparsam arbeiten (Nutzungslimit)

- Kurze Nachrichten: Läufe ohne Ergebnis bekommen keine Nachricht.
- Befehle bündeln und Ausgaben kürzen.
- Pro Video nur einen Szenen-Bogen und ein Spektrogramm ansehen.
- Langes im Hintergrund laufen lassen.
- An Prüfungen wird nie gespart.

---

## 7. Lehren aus dem Betrieb

- **Videos nicht löschen oder neu hochladen.** Danach liefen die nächsten Shorts tagelang kaum.
- **Erst nach 48 h bewerten.** Verzögerte Ausspielung sieht anfangs wie eine Sperre aus.
- **Pausen:** Das Wiedereinschalten der geplanten Aufgaben **in derselben Sitzung** planen. Eine frische Sitzung konnte es nicht.
- Wikimedia sperrt oft mit 429, deshalb mehrere Quellen bereithalten.
- Der Stimm-Cache muss korrekt vergleichen, sonst wird jedes Mal alles neu gesprochen: 10 statt 1,5 Minuten.
- Manche Wörter versteht die Stimme falsch, dann einfach umformulieren.
- Der YouTube-Refresh-Token läuft nicht ab, Instagram-Tokens nach 60 Tagen.

---

## 8. Einrichtung (Aufgaben für dich)

1. **YouTube-Kanal** anlegen, am besten als Markenkanal.
2. **Google-Cloud-Projekt** (kostenlos) anlegen und die **YouTube Data API v3** aktivieren, optional auch die YouTube Analytics API.
3. Einen **OAuth-Client (Desktop-App)** anlegen. Danach den Zugang einmal freigeben; Claude erklärt die Schritte und erzeugt den Refresh-Token.
4. In der Cloud-Umgebung als **Umgebungsvariablen** eintragen, nicht als „Secret“. Eigene Namen verwenden, zum Beispiel `NEU_YT_CLIENT_ID`, `NEU_YT_CLIENT_SECRET` und `NEU_YT_REFRESH_TOKEN`.
5. Ein **eigenes GitHub-Repository** anlegen und der Sitzung freigeben.
6. **Konzept** festlegen: Thema, Stil und 3–5 Vorbild-Kanäle.
