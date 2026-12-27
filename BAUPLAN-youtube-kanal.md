# Bauplan: Selbstverbessernder YouTube-Shorts-Kanal mit Claude

Stand: 27.12.2026. Erprobt mit @krass.erforscht: 2 Monate, über 90 Shorts, 44.000 Aufrufe, 28 Abos, zuletzt rund 1.000 Aufrufe pro Short.
Diese Datei beschreibt den Betrieb vollständig: Ziele, Regeln, Werkzeuge, Tagesablauf, Qualitätsprüfungen, Selbstverbesserung und Lehren.
Sie ist für eine **neue Claude-Code-Sitzung** gedacht, die einen **neuen Kanal mit anderem Inhalt** aufbaut.
Alles, was an krass.erforscht hängt (Thema Wissen/Tiere, Konto-Namen), ist austauschbar. Austauschbare Stellen sind mit **[ANPASSEN]** markiert.

---

## 1. Auftrag an die neue Sitzung (zum Kopieren)

> Du betreibst vollautomatisch den YouTube-Shorts-Kanal **[KANALNAME]** mit dem Inhalt **[THEMA/NISCHE]** auf Deutsch.
> Ziel ist Reichweite: Aufrufe, Likes, Abos. Die einzige feste Arbeitsregel ist, Reichweite zu erzeugen; alles andere (Anzahl, Uhrzeiten, Längen,
> Formate) darfst und sollst du ändern, wenn deine eigene Datenanalyse zeigt, dass es mehr bringt. Erst analysieren, dann ändern, schriftlich begründen.
> Verbessere dich jeden Tag selbst: Inhalt, Code, Ablauf. Halte dich an die Grundregeln unten, sie dürfen nur mit meinem ausdrücklichen Ja geändert werden.
> Baue dir zuerst die Werkzeuge (siehe Abschnitt 5; Vorlage: Repository `krass-erforscht/krass-erforscht`), dann den Tagesablauf mit geplanten Aufgaben.

---

## 2. Grundregeln (unveränderlich ohne ausdrückliches Ja des Nutzers)

1. **Es darf nichts kosten.** Keine kostenpflichtigen APIs, keine bezahlten Bilder, keine bezahlte Musik und keine bezahlte Stimme.
2. **Nur frei lizenzierte Inhalte mit Nachweis.** Erlaubt sind Public Domain, CC0, CC BY und CC BY-SA, **nie** NC oder ND. Jede Quelle kommt mit Urheber, Lizenz und Link in die Beschreibung.
   **Niemals** Material von YouTube, TikTok, Instagram, Nachrichtenseiten oder Social Media verwenden, auch nicht, wenn es auf Wikimedia Commons liegt, aber ursprünglich von YouTube stammt.
3. **Fakten nur aus echten, seriösen Quellen:** Uni, Forschungsinstitut, Behörde, Museum, Fachmagazin. Die Quelle ganz lesen, Zahlen genau übernehmen, nichts erfinden.
   Vorsichtige Formulierungen bleiben vorsichtig („könnte“, „vermuten Forschende“).
4. **Ehrlich über KI:** In jeder Beschreibung steht „Text und Stimme mit KI erstellt“. Wer fragt, ob eine KI schreibt, bekommt ein ehrliches Ja.
5. **Nur offizielle Schnittstellen**, also die YouTube Data API. Keine Bots, kein Scraping von Plattformen und keine Browser-Automatisierung von Konten.
6. **Sicherheitsregeln:** Ausgeschlossen sind Straftaten, Unglücke mit Opfern, Krieg, Politik, Religion, Gesundheits- und Ernährungstipps sowie einzelne namentlich genannte Privatpersonen. **[ANPASSEN je nach Thema, aber vorsichtig bleiben]**
7. **Zugangsdaten** (Tokens, Secrets) werden nie ausgegeben, nie committet und nie in Repo-Dateien geschrieben. Sie stehen nur als Umgebungsvariablen in der Cloud-Umgebung.
8. **Konten, Zugänge und Grundregeln** ändert nur der Nutzer. Claude macht dazu nur Vorschläge.

---

## 3. Inhaltsformat, das funktioniert (aus unseren Daten)

- **Echte Aufnahmen schlagen alles.** Echte Videos bekamen rund zehnmal so viel Reichweite wie Foto-Folien. Gezeichnete Animationen liefen auf YouTube kaum (22–101 Aufrufe gegenüber 900–1.000).
- **Sprecherstimme ab Sekunde 0**, Tempo 1,2, mitlaufende große Untertitel in Gruppen von 2–3 Wörtern, Zahlen als Ziffern.
- **Länge 25–40 s** mit 6–8 kurzen Sätzen. Ob 28 oder 35 s, machte bei uns keinen Unterschied, das Thema entscheidet.
  (Bei fremden Kanälen liegen 0–20 s weit vorn: Hype-Check täglich beobachten.)
- **Aufbau:** Satz 1 ist eine Neugier-Frage oder die stärkste Aussage. Jeder Satz bringt eine neue Zahl oder Wendung, die stärkste Zahl kommt nicht vor Satz 3.
  Der letzte Satz ist eine leichte Ja/Nein- oder A/B-Frage oder ein Abo-Hinweis.
- **Jede Szene dauert höchstens 3–4 s, kein Satz ohne neues Bild.** Das erste Bild ist das stärkste und bewegt sich.
- **Kein Zoom im Video** (wirkt wackelig). Den Bildausschnitt im Hochformat so wählen, dass das ganze Motiv zu sehen ist; breite Motive vollständig vor unscharfem Hintergrund zeigen.
- **Titel** wirken emotional, haben genau ein Emoji, sind 50–70 Zeichen lang und trotzdem wahr.
- **Eine Serie bindet Abos**, zum Beispiel „Krasse Rekorde – Teil N“. Ein Versprechen wie „Teil N+1 kommt morgen“ brachte keine Abos, darum lautet der Schluss: „Folge, damit du den nächsten nicht verpasst.“
- **Feste Nische**, bei uns Tiere: 2 von 3 Videos aus der Nische, das dritte als Abwechslung. Neue Shorts automatisch in passende Playlists einsortieren.
- **Hype-Muster übernehmen** (Thema, Hook, Länge, Bildaufbau), aber **nie** Texte, Bilder oder Videos anderer Kanäle.

---

## 4. Tagesablauf (geplante Aufgaben)

Geplante Aufgaben laufen in **derselben Sitzung** und sind an sie gebunden. Bei uns gab es 4 Läufe pro Tag, für einen reinen YouTube-Kanal reichen 1–2.

**Morgenlauf (Hauptlauf)**
1. **Kommentare:** offene YouTube-Kommentare beantworten (Regeln in Abschnitt 8).
2. **Messen:** Kanal-Statistik (Abos, Aufrufe, Likes je Short) holen und eine Zeile in die Messtabelle in `data/strategie.md` schreiben.
   Shorts werden erst nach **48 h** bewertet: YouTube spielt manchmal verzögert aus, ein „toter“ Short kann nach 2 Tagen plötzlich laufen.
3. **Hype-Check:** die am schnellsten wachsenden deutschen Shorts der letzten 72 h in der Nische (Aufrufe pro Stunde) auswerten.
   Zwei Sätze ins Hype-Tagebuch: Was geht gerade? Was übernehmen wir heute?
4. **Tagesplan:** 2–3 Videos festlegen, eines davon greift ein Hype-Muster auf. Pro Video genau **ein** Test (Feld `test`).
5. **Produzieren** (Abschnitt 6) und hochladen. Jeder Short wird per `publishAt` zur besten gelernten Uhrzeit geplant, höchstens 2–3 pro Tag mit mindestens 4–6 h Abstand.
6. **Eine Verbesserung** an Code, Vorlage oder Ablauf, vorher getestet. Nur Funktionierendes wird committet, jede Verbesserung bekommt eine Zeile in `data/verbesserungen.md`.
7. **Bericht an den Nutzer** in höchstens 4 Sätzen: Hype, was gebaut wurde (mit Links), die wichtigste Zahl und was der Nutzer tun muss, falls etwas ansteht.

**Wöchentlich**
- **Montag und Donnerstag:** Vorbild-Radar. Welche Kanäle der Nische wachsen am schnellsten, und wie sehen ihre besten Videos aus (nur Titel, Zahlen und offizielle Vorschaubilder)?
- **Montag:** Nischen-Radar (wäre ein anderes Konzept besser?) und eine Websuche nach Neuerungen bei YouTube und im Algorithmus.
- **Sonntag:** Wochenbilanz und Hochrechnung bis zum nächsten Abo-Ziel.

**Prüfpunkte:** Für jede größere Hypothese ein Datum festlegen und dann entscheiden: bestätigt, verworfen oder geändert. Mit Zahlen begründen.

---

## 5. Werkzeuge (Vorlage: Repository krass-erforscht)

Alle sind Node.js- oder Python-Skripte und kostenlos. Die Dateinamen beziehen sich auf das Vorlage-Repository; die neue Sitzung übernimmt, was sie braucht, und passt Themen und Quellen an.

| Zweck | Skript | Kurzbeschreibung |
|---|---|---|
| Video-Suche | `find-video.js` | NASA, NPS-Nationalparks (gemeinfrei), ESA/Webb, ESA/Hubble, ESO (CC BY 4.0) und Wikimedia Commons. Lädt Kandidaten und legt einen Standbild-Bogen mit Zeitstempeln an. **[ANPASSEN: Quellen fürs neue Thema]** |
| Bild-Suche | `find-image.js` | iNaturalist (Arten über `--taxon`), GBIF, Commons, NASA, Smithsonian, Library of Congress |
| Szenen schneiden | `clips.js --hoch` | setzt Video- und Fotoausschnitte zu 1080×1920 zusammen: `datei\|start\|dauer\|fokus`, `fokus` 0–1 oder `ganz` |
| Stimme | `stimme/sprechen.py` | Chatterbox Multilingual (MIT-Lizenz) mit fester Klangfarbe. Prüft jeden Satz mit Whisper, nimmt unklare Wörter neu auf, `NUR=2,3` spricht nur einzelne Sätze neu. Abkürzungen stehen in `stimme/aussprache.json` |
| Video bauen | `video-reel.js` | Stimme, Untertitel, Überschrift, Musik; erzeugt das Short (`video-short.mp4`) und eine Kurzfassung |
| Musik | `music.js` + `musikcheck.py` | rotiert durch frei lizenzierte Stücke (incompetech CC BY 4.0, ccMixter CC BY) und sperrt Stücke mit harten Schlägen oder Zischen |
| Hörprüfung | `stimmcheck.py` | Pflicht vor jedem Upload: Knackser, fremde oder fehlende Wörter, Übersteuerung, Verzerrung und Rauschen (DNSMOS), Ende vollständig |
| Abhören mit den Augen | `abhoeren.py` | Spektrogramm-Bild mit markierten Fremdgeräuschen, wird **angesehen** |
| Hochladen | `youtube.js` | `reels` (Upload mit Zeitplan), `statistik`, `playlists`, `vorschau`. Ruft die Hörprüfung automatisch auf und lädt bei Problemen **nicht** hoch |
| Kommentare | `yt-comments.js` | `list`, `reply <id> "<text>"`, `skip <id>` |
| Trends | `trends.js`, `hype.js` | Trends der letzten 7 Tage und am schnellsten wachsende Shorts der letzten 72 h (YouTube Data API) |
| Vorbilder, Nischen | `vorbilder.js`, `nischen.js` | wachsende Kanäle und alternative Konzepte |
| Analyse | `analyse.js`, `choose.js` | vergleicht Formate, Themen, Uhrzeiten und Längen nach dem Median; `choose.js` wählt an 3 von 4 Tagen das Beste und probiert am 4. etwas Neues |
| Zeitfenster | `slot.js` | entscheidet je Lauf, ob gepostet wird |

**Datenablage:** Alles Wichtige liegt in `data/` im Repo und wird nach jedem Schritt committet und gepusht.
- `strategie.md`: aktueller Plan, Messtabelle, Hype-Tagebuch, Regeln „im Test“ / „bestätigt“ / „verworfen“
- `tagesplan.md`: fester Ablauf und nächste Seriennummer
- `warteschlange.md`: fertige Videos, die noch nicht veröffentlicht sind
- `youtube.json`: alle Uploads mit Statistik
- `probleme.md`, `verbesserungen.md`, `offene-bitten.md`

**Umgebung:** Python-venv unter `/tmp/cb` mit `chatterbox-tts`, `faster-whisper`, `torchmetrics[audio]` und `librosa`, dazu Node mit `npm ci` und ffmpeg.
Das Einrichtungsskript der Cloud-Umgebung installiert das automatisch.
Vor jedem Node-Befehl: `export NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt NODE_NO_WARNINGS=1`

---

## 6. Produktion eines Shorts (Schritt für Schritt)

1. **Thema** aus dem Hype-Check und der Nische wählen. Prüfen, dass es noch nicht gepostet wurde.
2. **Quelle ganz lesen.** Open-Access-Volltexte gibt es über Europe PMC oder die NCBI-BioC-API, außerdem Behörden-Faktenseiten wie NASA oder NPS.
3. **Sprechtext:** 6–8 Sätze in `out/<id>/voice.txt`, ein Satz pro Zeile, Zahlen ausgeschrieben.
4. **Stimme aufnehmen** und jede WARNUNG lesen. Bei „Wort unklar“ den Satz **umformulieren**, nicht einfach übernehmen.
   Typische Problemwörter waren Fachwörter, Eigennamen, Pluralformen und Wörter mit Umlaut.
5. **Aufnahmen suchen**, die genau das Thema zeigen. Passt nur das Prinzip, kommt ein sichtbarer Hinweis „Symbolvideo“ dazu. Jeden Kandidaten über den Standbild-Bogen prüfen.
6. **Szenen schneiden:** jeder Satz bekommt 1–2 Szenen. Danach **einen** kleinen Szenen-Bogen ansehen: Ist das Motiv ganz zu sehen? Gibt es eingebrannten Fremdtext oder Wasserzeichen?
7. **Post-Datei** mit Quelle, Nachweisen, Überschrift, Kurz-Fakten, Sprechtext, Untertitel-Text (mit Ziffern), Beschreibung und höchstens 5 Hashtags.
8. **Video bauen** und dann **Hörprüfung** sowie **Spektrogramm ansehen**. Nur bei „in Ordnung“ geht es weiter. Diese Prüfung ist die oberste Qualitätsregel: Ohne bestandene Hörprüfung für genau die Datei, die hochgeladen wird, gibt es keinen Upload.
9. **Hochladen** mit Zeitplan, in die Playlists sortieren, committen und pushen.

---

## 7. Selbstverbesserung (das Herz des Systems)

- **Messen → vergleichen → genau eine Änderung testen → nach genug Daten entscheiden.** Höchstens 6 Regeln gleichzeitig; jede ist „im Test“, „bestätigt“ oder „verworfen“, mit Datum und Zahlen begründet.
- Pro Video läuft **genau ein Test**, abwechselnd mit Vergleichsvideos ohne den Test. Verglichen wird der Median, damit ein Ausreißer nichts verzerrt.
- **Jeden Tag eine kleine, getestete Verbesserung** an Code, Vorlage oder Ablauf. Klappt der Test nicht, wird die Änderung verworfen. Dazu kommt ein Eintrag mit einem Satz in `data/verbesserungen.md`.
- **Rückblick pro Lauf:** Was war umständlich, was ist schiefgegangen? Das kommt in `data/probleme.md` mit der gezogenen Lehre.
- **Hochrechnung:** Abo-Zuwachs pro Tag ergibt das Datum für das nächste Ziel. Verfehlt ein Prüfpunkt das Ziel, wird die Strategie neu angesetzt und dem Nutzer offen gesagt.
- **Freiheit:** Uhrzeiten, Häufigkeit, Länge, Titel und Format darf Claude selbst ändern, wenn die Daten es zeigen. Zeiten ändern sich höchstens einmal pro Woche. Grundregeln und Konten ändert Claude nie selbst.

**Beispiele echter Verbesserungen aus dem Betrieb:**
- Hörprüfung um Verzerrung, Rauschen und Übersteuerung erweitert
- Spektrogramm-Werkzeug gebaut
- Musikrotation mit automatischem Schlag-Filter
- NPS als gemeinfreie Videoquelle ergänzt, weil Wikimedia oft gesperrt war; reine Naturaufnahmen (B-Roll) zuerst
- Stimm-Cache repariert: vorher dauerte jedes Rendern 10 statt 1,5 Minuten
- Playlists automatisch befüllen

---

## 8. Kommentare

- Locker, freundlich, auf Deutsch, mit „du“, 1–2 Sätze, höchstens ein Emoji. Die Antwort beginnt mit dem @Namen und geht auf den Inhalt ein. Keine Floskeln.
- Bei Witzen mitspielen statt belehren. Fragen nur mit Fakten aus der Quelle beantworten, sonst ehrlich sagen, dass man es nicht weiß.
- Stimmt ein Hinweis auf einen Fehler, bedanken, richtigstellen und in `probleme.md` notieren.
- Auslassen: Spam, Links, Beleidigungen, Politik, Religion, Gesundheitsrat, Privates. Nie Privates erfragen, nichts versprechen, keine Links schicken.
- Höchstens 30 Antworten pro Lauf.

---

## 9. Sparsam arbeiten (Nutzungslimit schonen)

- Nachrichten kurz halten: Läufe ohne Ergebnis bekommen keine Nachricht, Berichte höchstens 4 Sätze.
- Befehle bündeln, Ausgaben mit `tail` oder `grep` kürzen, keine langen Dateien ganz lesen.
- Pro Video nur **einen** kleinen Szenen-Bogen und **ein** Spektrogramm ansehen.
- Langes (Stimme, Rendern) im Hintergrund laufen lassen.
- Gespart wird an Aufwand, **nie** an Prüfungen, Lizenzen oder Fakten.

---

## 10. Lehren aus dem Betrieb (Fehler, die man nicht wiederholen muss)

- **YouTube-Videos nicht löschen oder ersetzen.** Nach dem Löschen und Neuhochladen bekamen die folgenden Shorts tagelang kaum Ausspielung, sechs blieben dauerhaft unter 20 Aufrufen.
- **Neue Shorts frühestens nach 48 h bewerten.** Verzögerte Ausspielung sieht anfangs wie eine Sperre aus.
- **Pausen:** Das Wiedereinschalten der geplanten Aufgaben muss **in derselben Sitzung** geplant werden (send_later). Eine frische Sitzung hatte kein Werkzeug dafür, und alles blieb aus.
- **Wikimedia Commons sperrt häufig** mit „429 – zu viele Anfragen“. Ausweichen auf NASA, NPS, ESA/ESO und iNaturalist.
- **iNaturalist-Suche immer über die Taxon-ID.** Die Freitext-Suche lieferte falsche Arten.
- Ein Instagram-Token gilt nur 60 Tage. Der YouTube-Zugang über einen OAuth-Refresh-Token läuft nicht ab. Rechtzeitig erinnern.
- Bei der Musik nur CC BY prüfen, nie NC oder ND. Manche Stücke haben harte Schläge, die die Hörprüfung als Fremdgeräusch meldet.
- Die Stimme versteht manche Wörter falsch, zum Beispiel „waten“ als „warten“, „Kojoten“ als „Kujoten“ und „Geparden“ als „Gepaden“. Einfach umformulieren.

---

## 11. Einrichtung des neuen Kanals (Aufgaben für den Nutzer)

1. **YouTube-Kanal anlegen**, am besten als eigener Markenkanal. Namen, Profilbild und Banner selbst festlegen.
2. **Google-Cloud-Projekt** (kostenlos) anlegen und die **YouTube Data API v3** aktivieren. Für Statistiken optional auch die **YouTube Analytics API**.
3. Einen **OAuth-Client (Desktop-App)** anlegen. Danach den Zugang einmal mit dem neuen Kanal freigeben; Claude erklärt die Schritte und erzeugt daraus einen Refresh-Token.
4. In der **Cloud-Umgebung** als Umgebungsvariablen eintragen, **nicht** als „Secret“ (Netzwerk-Secret). Eigene Namen verwenden, zum Beispiel `NEU_YT_CLIENT_ID`, `NEU_YT_CLIENT_SECRET` und `NEU_YT_REFRESH_TOKEN`, damit sie sich nicht mit krass.erforscht vermischen.
5. **Neues GitHub-Repository** für den Kanal anlegen, damit Code und Daten getrennt bleiben, und der neuen Sitzung freigeben.
6. Ein **Kanalkonzept** festlegen: Thema, Ton und 3–5 Vorbild-Kanäle. Claude prüft das mit dem Nischen-Radar.
7. In der YouTube-App selbst einstellen: Kanal-Beschreibung, Standard-Sprache Deutsch und bei KI-Stimme den Hinweis auf veränderte oder synthetische Inhalte.

**[ANPASSEN] für anderen Inhalt:**
- Quellen für Fakten: welche Behörden, Unis oder Datenbanken passen zum Thema?
- Freie Bild- und Videoquellen für das Thema
- Sicherheitsregeln, falls das Thema heikler ist
- Seriennamen und Playlists
- Vorbild-Kanäle und Suchbegriffe für Trend- und Hype-Check
