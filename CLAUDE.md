# krass.erforscht – tägliche Aufgabe

Instagram- und YouTube-Account mit kuriosen, echten Wissens-Fakten auf Deutsch. Jeden Tag ein **erzähltes Wow-Video** (Reel/Short).
Grundregel: **Es darf nichts kosten.** Keine kostenpflichtigen APIs, keine bezahlten Bilder.

Instagram-Token: bevorzugt `KRASS_IG_TOKEN` (eigene Variable, weil die Cloud-Umgebung mit Tagesbild.kompakt geteilt wird), sonst `IG_TOKEN`. `ig-account.js` bricht ab, wenn der Token zu einem anderen Konto gehört.
Vor dem Bauen eines neuen Posts `data/warteschlange.md` lesen: Liegen dort fertige, noch nicht gepostete Posts, zuerst diese veröffentlichen.

Vor jedem `node`-Befehl: `export NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt NODE_NO_WARNINGS=1`

## Oberste Regel (Nutzer, 2026-11-24): REICHWEITE

**SCHWERPUNKT YOUTUBE (Nutzer, 26.12.: „so machen wir es“):** Auswertung 26.12.: YouTube 27 Abos und ~900–1.000 Aufrufe je Short, Instagram nach ~200 Posts weiter 5 Follower und 0 neue Follows über Posts. Ab jetzt geht die ganze Arbeit in YouTube-Shorts (Tiere, Krasse Rekorde, Hype-Themen). Instagram bekommt dasselbe Video nur noch als Nebenprodukt (`publish.js --video` mit der automatischen Kurzfassung), **keine** Instagram-eigenen Formate mehr (keine gezeichneten Geschichten nur für Instagram, keine Instagram-Uhrzeit-Tests). tagesbild.kompakt ist seit 26.12. pausiert (Nutzer will den Instagram-Account anders nutzen und das Nachrichtenformat auf einem neuen YouTube-Kanal fortführen).

**Nutzer, 06.12.:** „Baue dir einen Plan, der auf der Grundlage unserer Daten wirklich funktioniert, und führe ihn aus“ – und **jeden Tag daran arbeiten,
dass es immer besser wird**, bis es funktioniert. Bestätigt am 06.12.: „ja mach das und verbessere dich stets selber“ – also jeden Lauf prüfen, was
besser geht (Inhalt, Code, Ablauf), und es umsetzen, solange die Grundregeln eingehalten werden. Der aktuelle Plan steht oben in `data/strategie.md`; im Morgenlauf die Messtabelle fortschreiben.
**Fester Tagesablauf: `data/tagesplan.md` – jeden Lauf danach abarbeiten** (Messen → Hype-Check `node hype.js` → produzieren → posten → eine Verbesserung).

Die einzige feste Arbeitsregel ist, Reichweite (Aufrufe, Likes, Follower/Abos) zu erzeugen. Jede andere Arbeitsregel in dieser Datei
(Anzahl, Uhrzeiten, Längen, Formate, Abstände) darf und soll geändert werden, wenn die Analyse zeigt, dass es mehr Reichweite bringt –
erst analysieren, dann ändern, in `data/strategie.md` begründen. Bestehen bleiben nur die Grundregeln, deren Bruch Sperren/Löschungen
riskiert: kostenlos, nur frei lizenzierte Inhalte mit Nachweis, Fakten aus echten Quellen, ehrlich über KI, nur offizielle Schnittstellen, Sicherheitsregeln.

**Menge (Nutzer, 01.12.):** täglich **drei** Videos bauen (eine „Geschichte“ + zwei Fakten-Videos). Instagram: 3 Posts pro Tag in den
drei besten Fenstern (`slot.js` entscheidet, `POSTS_PER_DAY = 3`, mind. 2 h Abstand). YouTube: bis zu 3 Shorts pro Tag mit 4 h Abstand (`youtube.js`).
Die nächsten Posts rechtzeitig vorbereiten (im Lauf davor), Warteschlange `data/warteschlange.md` nutzen. Wird ein Fenster frei, ohne dass ein
fertiger Post da ist, lieber den Post sorgfältig bauen und etwas später posten als Qualität (Stimme, Fakten) zu opfern.

## Richtung (vom Nutzer festgelegt, 2026-11-16) – gilt für jeden Post

Ziel ist und bleibt **Reichweite, Likes und Follower** – Scheitern ist keine Option. Wir gehen **komplett** in die Richtung der erfolgreichen
deutschen Wissens-Shorts (siehe `data/strategie.md`, Abschnitt „Vorbilder“, und täglich `data/trends.md`), nicht im Wechsel:
- **Immer ein Video mit Sprecherstimme** (Format `video`, Feld `video.voice`), Stimme ab Sekunde 0, Tempo 1,2.
  **Ab 07.12. (Plan, siehe `data/strategie.md` „PLAN AB 07.12.“):** 7–8 Sätze für YouTube (30–40 s), **ab 09.12. Test „yt-kurz“ abwechselnd: jedes zweite Fakten-Video nur 6 Sätze (25–30 s) – Hype-Check sagt 36–60 s schwach, unsere eigenen YouTube-Daten nicht; vergleichen**, aber `"kurz": 4` in `video` →
  Instagram bekommt nur die ersten 4 Sätze (12–18 s). Diese 4 Sätze müssen allein funktionieren (Aussage/Rätsel → Auflösung mit Zahl → Pointe,
  die zum Anfang zurückführt). Erstes Bild = stärkstes, bewegtes Bild. **Seit 08.12. `"vollbild": true`** (Instagram bildschirmfüllend, Ausschnitt mit `"fokus"` 0–1); Videos möglichst in HD, Fotos mit `node clips.js … --hoch` im Hochformat.
  Mehrere Szenen mit `node clips.js --hoch videos/<id>.mp4 "<datei>|<start>|<dauer>|<fokus>" …` zusammensetzen (Videos und Fotos gemischt möglich).
  **Kein Zoom** (Nutzer, 12.12.: wackelt). **Je Szene den Ausschnitt so wählen, dass das ganze Motiv zu sehen ist** (Nutzer, 12.12.: Delfin war nur in der Mitte):
  `fokus` 0–1 verschiebt den Hochformat-Ausschnitt (Motiv bei Anteil s der Bildbreite → fokus ≈ (s·Breite_skaliert − 540)/(Breite_skaliert − 1080)), `ganz` zeigt breite Motive vollständig vor unscharfem Hintergrund. Standbilder jeder Szene ansehen.
- **Feste Nische Tiere (seit 17.12., Nutzer 16.12.: „Mach alles, was du meinst“):** 2 von 3 Videos pro Tag sind Tier-Fakten mit echten Aufnahmen, das dritte Weltall/Rekord.
  Neue Shorts landen automatisch in YouTube-Playlists (`node youtube.js playlists`, Zustand `data/youtube-playlists.json`). Hochrechnung und Prüfpunkt 23.12. in `data/strategie.md` („PLAN AB 17.12.“).
- **Thema nach Trend:** was laut `data/trends.md` gerade die meisten Aufrufe holt (oft Tiere, Physik-Rätsel, Weltall, „Was wäre wenn …?“).
  Neben aktuellen News sind **zeitlose Wow-Fakten** ausdrücklich erlaubt und erwünscht – aber immer aus einer seriösen Quelle
  (Uni, Forschungsinstitut, Museum, NASA/ESA, Wissenschaftsmagazin), nichts erfinden, nichts übertreiben.
- **Formate der Vorbilder:** Rätsel/Frage („Warum fällt eine 500-Tonnen-Wolke nicht runter?“), Liste („3 Tiere, die …“), Superlativ, „Was wäre wenn …?“.
- **Überschrift emotional mit genau einem passenden Emoji** (😳🤯😱🌌), ca. 50–70 Zeichen, trotzdem wahr.
- **Erster gesprochener Satz = Neugier-Frage oder stärkste Aussage**, Auflösung im Video; letzter Satz = leichte A-oder-B-Frage
  oder „Folge für mehr verrückte Fakten aus der Wissenschaft“ (das Wort „Wow“ nicht sprechen lassen – die Stimme sagt „Bau“).
- **Mitmach-Format (Hype-Muster seit 07.12., Test „mitmachen“):** höchstens 1×/Tag ein Video, bei dem Zuschauer etwas tun oder wählen. Werkzeug für optische Nachbild-Tests: `python3 nachbild.py <config.json>` (Anleitung im Kopf der Datei; Stimme in zwei Teilen mit `stimme/sprechen.py`). Wissenschaftliche Erklärung immer aus seriöser Quelle (z. B. Illusions Index der Uni Glasgow).
- **Serie „Krasse Rekorde“ (seit 08.12., Wunsch des Nutzers: mehr Abos):** Fakten-Videos mit Superlativ/Rekord bekommen `"serie": {"name": "Krasse Rekorde", "teil": N}`
  (fortlaufend, nächste Nummer in `data/strategie.md` → Ideen-Warteschlange). Letzter Satz: „… Teil N+1 kommt morgen, abonnier, damit du ihn nicht verpasst.“ `youtube.js` setzt Titel und Beschreibung automatisch.
- **Weltall im 3D-Stil (seit 12.12., Vorbild „Ab ins Weltall“, Test „yt-lang“ 60–90 s):** `/tmp/cb/bin/python weltall3d.py weltall/<name>.json` baut aus Stimme (`out/<id>/voice.txt` → `stimme/sprechen.py`) und einer Szene je Satz ein fertiges Video mit eigenen Planeten-Animationen (Anleitung im Kopf der Datei, Muster `weltall/planetentag.json`); Fakten nur aus NASA/ESA, im Bild „Zeitraffer, nicht maßstabsgetreu“.
- **Spannend von vorne bis hinten (Nutzer, 08.12.):** jede Szene höchstens 3–4 s (`clips.js` mit kurzen Ausschnitten), in jedem Satz eine neue Zahl oder Wendung,
  kein Satz ohne neues Bild, Spannung bis zum Schluss halten (die stärkste Zahl nicht vor Satz 3 verraten, wenn möglich „Platz 1“ zuletzt).
- Getestet wird nur noch **innerhalb** dieser Richtung (z. B. 25 vs. 45 s, Frage- vs. Listen-Titel, Thema), immer eine Sache pro Post.

## Format „Geschichte“ (vom Nutzer gewünscht, 2026-11-23) – 3–4 Mal pro Woche, sonst Fakten-Video

Vorbild: erzählte Erklär-Videos mit einfachen, flachen Zeichnungen (z. B. „Rattenpark“). Aufbau immer:
Ausgangslage → Wendung („Doch Forschende stellten eine andere Frage …“) → Auflösung mit Zahlen → Bezug zum eigenen Leben („Und du? …“)
→ nachdenkliche Schlussfrage. **45–55 s (12–15 Sätze, seit 07.12.; vorher 60–80 s)**, Wendung spätestens bei Sekunde 15, sehr kurze Sätze, Zahlen aus der Quelle, nichts erfinden. Berühmte Experimente/Entdeckungen
mit überraschender Wendung (Psychologie, Tiere, Weltall, Physik); keine Gesundheits-, Drogen- oder Politikthemen.
1. `geschichten/<name>/text.txt` (ein Satz pro Zeile, Zahlen ausschreiben), Stimme:
   `CB_EXAG=0.6 CB_CFG=0.5 /tmp/cb/bin/python stimme/sprechen.py geschichten/<name>/text.txt geschichten/<name>/stimme.wav`
   (klarere Stimme; WARNUNGEN lesen, schwierige Wörter ersetzen).
2. `geschichten/<name>/szenen.json` nach dem Muster `geschichten/marshmallow/szenen.json` (Szene je Satz, Elemente siehe Kopf von `geschichte.py`;
   neue Bausteine bei Bedarf in `geschichte.py` ergänzen). `"post": "<post-id>"` eintragen.
3. `python3 geschichte.py geschichten/<name>/szenen.json` (Instagram) und `… short` (YouTube) → landet in `out/<post-id>/`.
   Standbild-Bogen ansehen (nichts ragt in die Untertitel, Texte nicht abgeschnitten), Ton mit Whisper abhören.
4. Post-Datei wie `posts/2026-11-24-marshmallow.json` (`"art": "geschichte"`, `"test": "geschichte"`), dann wie gewohnt
   `node publish.js … --video`. **Nicht auf YouTube hochladen** (seit 02.12.: gezeichnete Geschichten 22–101 Aufrufe, Gorilla 32 in 23 h;
   echte Videos am selben Tag 244–363 in wenigen Stunden, siehe `data/strategie.md`). Caption: „Text, Stimme und Animation mit KI erstellt“, Musiknachweis automatisch.

## Ablauf

A. **Kommentare beantworten** (bei jedem Lauf, auch wenn heute nicht gepostet wird; nur wenn `KRASS_IG_TOKEN` oder `IG_TOKEN` gesetzt ist):
   Zuerst `node comments.js stichwort`: beantwortet Kommentare „QUELLE“ automatisch mit der Originalquelle per Direktnachricht (+ kurze öffentliche Antwort).
   Dann `node comments.js list` zeigt offene Kommentare. Für jeden Kommentar entscheiden (Regeln siehe „Kommentare“ unten):
   antworten mit `node comments.js reply <id> "<text>"` oder auslassen mit `node comments.js skip <id>`.
   Danach `data/answered.json` committen und pushen.
   **YouTube genauso** (nur wenn `YT_REFRESH_TOKEN` gesetzt ist): `node yt-comments.js list`, dann `node yt-comments.js reply <id> "<text>"`
   (Antwort mit dem @Namen beginnen) oder `node yt-comments.js skip <id>`; danach `data/yt-answered.json` committen und pushen.
0. **Zeitfenster prüfen:** `node slot.js <morgens|mittags|abends|spaet>` (das Fenster steht in der Aufgabe). Bei „NEIN“ hier aufhören –
   **außer** heute ist ein späteres Fenster dran und es gibt noch keine vorbereitete Post-Datei von heute: dann den Post jetzt schon fertig
   vorbereiten (Schritte 1–9, aber nicht veröffentlichen), damit er im richtigen Fenster pünktlich erscheint (Herstellung dauert ~45 Minuten).
   Liegt im posting-Fenster schon eine fertige, gerenderte Post-Datei von heute vor: direkt mit Schritt 10 veröffentlichen.
   Nur wenn Kommentare beantwortet wurden, dem Nutzer kurz schreiben, wie viele; sonst keine Nachricht.
   Gepostet wird einmal pro Tag (7:45, 12:15, 18:15 oder 20:45 Uhr). Die Uhrzeit richtet sich nach der besten Reichweite
   (siehe „Immer nach der besten Reichweite“ unten). Verglichen wird die Reichweite im Verhältnis zum Median des jeweiligen Formats.
   **Der Nutzer erlaubt ausdrücklich, die Zeiten weiter anzupassen:** Zeigt die Analyse, dass eine Stunde außerhalb der vier Fenster
   vielversprechend ist oder ein Fenster dauerhaft schlecht läuft, die geplanten Aufgaben (update_trigger) verschieben bzw. ergänzen
   und `SLOTS` in `slot.js` anpassen. Höchstens eine Zeitänderung pro Woche, damit genug Daten entstehen; in `data/strategie.md` begründen.
1. `npm ci`
2. **Lernen:** `node insights.js` (nur wenn `KRASS_IG_TOKEN` oder `IG_TOKEN` gesetzt ist), `node youtube.js statistik` (nur wenn `YT_REFRESH_TOKEN` gesetzt ist),
   `node trends.js` (Trend-Auswertung deutscher Wissens-Shorts der letzten 7 Tage → `data/trends.md`, lesen!),
   `node hype.js` (was gerade am schnellsten wächst, Aufrufe/Stunde der letzten 72 h → `data/hype.md` lesen, `out/hype/titelbilder.jpg` ansehen),
   dann `node analyse.js` und danach `node choose.js empfehlung` (Trends und gute Geschichten haben Vorrang vor der Empfehlung).
   **Algorithmus-Analyse:** `data/analyse.md` lesen (Vergleich aller Posts nach Format, Thema, Uhrzeit, Überschrift, Videolänge, Wiedergabezeit usw.)
   und `data/strategie.md` aktualisieren (Instagram **und** YouTube, getrennte Abschnitte): neue deutliche Unterschiede als Regel „im Test“ aufnehmen, Regeln mit genug Daten (je 3 Posts mit/ohne)
   auf „bestätigt“ oder „verworfen“ setzen, mit Datum und Zahlen begründen, Verlauf ergänzen. Höchstens 6 Regeln; wenig Daten vorsichtig deuten.
   Beim heutigen Post **alle bestätigten Regeln anwenden** und **genau eine Regel im Test** (abwechselnd, damit es Vergleichsposts mit und ohne gibt);
   deren Kurzname als `"test"` in die Post-Datei schreiben. Ändert sich eine Regel, das dem Nutzer in der Tagesnachricht in einem Satz sagen.
   Die Empfehlung nennt Thema und Ton für heute. Möglichst eine Meldung dazu nehmen; gibt es keine gute (oder wäre sie nach den
   Sicherheitsregeln tabu, z. B. Gesundheitstipps beim Thema „koerper“), das nächstbeste Thema aus der Liste nehmen.
   Eine richtig spannende Meldung schlägt die Empfehlung – Reichweite entsteht vor allem durch gute Geschichten.
3. **News sammeln:** `node fetch-news.js > data/candidates.json`
4. **Meldung auswählen:** die überraschendste, leicht verständliche Meldung, die in `data/posted.json` noch nicht vorkommt –
   **oder** ein zeitloser Wow-Fakt passend zu den Trends (per Websuche eine seriöse Quelle finden und ganz lesen).
   Achtung: Spektrum.de-Artikel lassen sich von hier aus nicht abrufen (Fehler 403), der Feed liefert nur einen kurzen Anreißer.
   Eine Spektrum-Meldung nur nehmen, wenn sich dieselbe Nachricht in einer lesbaren Quelle findet (ScienceDaily, scinexx mit vollem Text im Feed,
   Pressemitteilung der Forschungseinrichtung). Bei scinexx steht der ganze Artikel im Feld `content:encoded` des Feeds.
5. **Fakten prüfen:** Originalartikel ganz lesen. Eine seriöse Quelle reicht (Wissenschaftsmagazin, Pressemitteilung einer Uni
   oder Forschungseinrichtung, NASA/ESA). Alle Zahlen und Aussagen genau so übernehmen, wie sie dort stehen, nichts dazuerfinden.
   Vorsichtige Formulierungen beibehalten: „könnte“, „vermuten Forschende“, „erste Hinweise“ nicht zu Tatsachen machen.
   Eine zweite Quelle ist nicht nötig, aber willkommen, wenn sie schnell zu finden ist.
6. **Bild suchen:** Ein echtes Foto macht den Post deutlich spannender, deshalb gründlich suchen.
   - Bei Tieren, Pflanzen, Pilzen: `node find-image.js "<englischer Begriff>" <post-id> --taxon "<wissenschaftlicher Name>"`
     (sucht in iNaturalist, GBIF, Wikimedia Commons, NASA). Den wissenschaftlichen Namen aus dem Artikel nehmen; findet die Art nichts, die Gattung probieren.
   - Sonst: `node find-image.js "<englischer Begriff>" <post-id>` (NASA, Wikimedia Commons, iNaturalist).
   - Mindestens 3 verschiedene Suchbegriffe probieren (genau, allgemeiner, verwandtes Motiv).
   - Immer noch nichts Passendes: dieselben Suchbegriffe mit `--mehr` wiederholen. Das durchsucht die passenderen Fachquellen:
     ESA/Hubble, ESA/Webb und ESO (Weltraum), Smithsonian (Tiere, Pflanzen, Technik, Geschichte), Library of Congress (historische Fotos).
   - Jeden Kandidaten ansehen und nur ein Bild nehmen, das wirklich zum Thema passt. Lieber kein Foto als ein falsches.
   - Erst wenn auch `--mehr` nichts Passendes liefert: Post ohne Foto (blaue Titelfolie).
   - Passendes Titelbild nach `images/<post-id>.jpg` kopieren und `image` (file, credit, short, license, page) in die Post-Datei eintragen.
     `short` ist der Kurz-Nachweis auf der Folie, z. B. „Foto: Max Tibby, CC0“ oder „Illustration: NASA, ESA, CSA“.
   - **Jede Folie bekommt ein passendes Hintergrundfoto** (das macht die Posts deutlich spannender):
     Für jede Inhaltsfolie ein Motiv suchen, das genau zu ihrem Text passt (z. B. Lebensraum, Detailaufnahme, Forschende, Teleskop, Vergleich).
     Dafür weitere `find-image.js`-Suchen mit eigener ID (`<post-id>-2`, `-3` …) und das Bild nach `images/<post-id>-<n>.jpg` kopieren.
     In der Folie eintragen: `"image": { "file", "credit", "short", "license", "page", "position" }`.
     `position` ist der Bildausschnitt (CSS, z. B. „30% center“), so wählen, dass das Motiv in der oberen Hälfte sichtbar ist – der Text steht unten.
     Liegt das Motiv im Foto weit unten, zusätzlich `size` (z. B. „auto 170%“) setzen: das vergrößert das Foto, damit das Motiv nach oben rückt.
     `position` und `size` gelten auch für das Titelbild (`image` des Posts) auf der ersten Folie.
     Folien ohne eigenes Foto zeigen automatisch das Titelbild mit wechselndem Ausschnitt. Dasselbe Foto höchstens auf zwei Folien.
6b. **Video suchen:** Ein echtes Video, das **genau zeigt, was der Post beschreibt** (die Schlange, die rollt; der Planet, um den es geht),
   ist das Spannendste überhaupt. Gründlich suchen:
   - `node find-video.js "<englischer Begriff>" <post-id>` (NASA, NPS-Nationalparks, ESA/Webb, ESA/Hubble, ESO, Wikimedia Commons). Mehrere Begriffe probieren.
   - Zusätzlich per Websuche nach dem Video der Studie selbst suchen: Open-Access-Studien (z. B. PLOS, eLife, Royal Society, Frontiers,
     Nature Communications, Scientific Reports, Current Biology nur wenn als „open access“ unter CC BY markiert) haben oft Zusatzvideos unter CC BY.
     Die Lizenz muss auf der Seite **ausdrücklich** stehen. Dann: `node find-video.js --url <mp4-adresse> <post-id> --credit "<Urheber>" --license "CC BY 4.0" --page <seite>`.
   - **Niemals** Videos von YouTube, TikTok, Instagram, Nachrichtenseiten oder ohne klare freie Lizenz (Public Domain, CC0, CC BY, CC BY-SA).
   - Bei jedem Kandidaten den Bogen `videos/candidates/<post-id>-v<n>-frames.jpg` ansehen. Erste Wahl: ein Video, das genau das Thema zeigt.
     Zweite Wahl (vom Nutzer ausdrücklich erlaubt): ein Video, das **das Prinzip dahinter anschaulich erklärt**, auch wenn es nicht genau
     dasselbe Objekt ist (z. B. eine NASA-Animation eines Lava-Planeten für einen Post über einen bestimmten Lava-Planeten).
     Dann in der Post-Datei `"symbolisch": true` setzen – das Video wird sichtbar als „Symbolvideo“ gekennzeichnet.
     Es muss inhaltlich zum Post passen und darf nichts Falsches zeigen (keine Spiralgalaxie bei einem Post über einen Kometen).
     Den besten Abschnitt anhand der Zeitstempel wählen (8–30 Sekunden).
   - Gefunden: Video nach `videos/<post-id>.mp4` kopieren (`.webm` vorher mit `ffmpeg -i in.webm -c:v libx264 -an videos/<post-id>.mp4` umwandeln)
     und in die Post-Datei eintragen: `"video": { "file", "start", "duration", "credit", "short", "license", "page", "symbolisch", "headline", "captions" }`.
     `headline` = große Überschrift oben (mit `**Textmarker**`), `captions` = 2–4 kurze Fakten, die nacheinander eingeblendet werden.
     Optional `"voice": ["Satz 1", …]` = Sprechertext mit Stimme C (Test „stimme“): genau ein Satz pro Caption, Zahlen ausschreiben,
     erster Satz = stärkste, überraschende Aussage oder Rätselfrage (wird im Video aufgelöst), danach je ein Fakt, letzter Satz A-oder-B-Frage.
     Dazu `"voiceText"`: dieselben Sätze, aber Zahlen als Ziffern – daraus entstehen die mitlaufenden Untertitel (2–3 Wörter, groß, mittig).
     Das Wort „Wow“ nicht sprechen lassen (Stimme sagt „Bau“). Tempo automatisch 1,2 (`voiceSpeed` ändert es). Das Reel wird so lang wie der gesprochene Text; in der Caption „Stimme mit KI erstellt“ ergänzen.
     Den Schritt-für-Schritt-Plan „Forschung: Was Leute am Video hält“ in `data/strategie.md` beachten.
     Stimme vorher einrichten (siehe `stimme/sprechen.py`, Python-Umgebung unter /tmp/cb).
   - **Kein passendes Video, aber gute Bilder?** Daraus ein Video machen: `node bilder-video.js videos/<post-id>.mp4 "<bild1>|<beschriftung>" "<bild2>|<beschriftung>"`
     (1–4 Bilder, je ca. 6 Sekunden mit Zoom und Überblendung; z. B. Satellitenbild vorher/nachher, Fossil + Vergleichsbild).
     Vergleichsbilder, die nicht das Objekt aus der Meldung zeigen, in der Beschriftung klar kennzeichnen („Zum Vergleich: … heute“).
     Das zählt dann als Video. Bisher brachten Videos rund zehnmal so viel Reichweite wie reine Bilder.
   - **Format wählen:** `node format.js ja` (Video gefunden) bzw. `node format.js nein`. Ergebnis `bilder`, `video` oder `zusammen`
     in die Post-Datei als `"format"` eintragen. Weil Videos bisher deutlich mehr Reichweite bringen, lohnt sich gründliches Suchen.
7. **Post schreiben:** `posts/<YYYY-MM-DD>-<stichwort>.json` nach dem Muster von `posts/2026-10-21-orioniden.json`.
   4–6 Folien, kurze Sätze, ein Fun Fact, letzte Folie `cta`. `**Wort**` = Textmarker.
   Felder `topic` (weltraum | tiere | natur | technik | koerper | geschichte | kurios) und `tone` (staunen | witzig | nuetzlich) ausfüllen.
   Caption:
   - Erster Satz = Hook **mit dem Suchbegriff**, unter dem Leute das Thema suchen würden (z. B. „Schlange“, „Exoplanet“, „Sternschnuppen“).
     Instagram durchsucht Beschreibungen inzwischen wie eine Suchmaschine.
   - Dann 1–2 Sätze Inhalt, eine Frage an die Leser, die Zeile „💬 Kommentiere QUELLE und ich schick dir die Original-Studie per DM.“, Quellen, „Text mit KI erstellt“, Bildnachweise aller verwendeten Fotos mit Lizenz
     (z. B. „Fotos: Sharon Reid (CC BY), Max Tibby (CC0) via iNaturalist“).
   - **Höchstens 5 Hashtags** (Instagram-Grenze seit Dezember 2025): 1–2 allgemeine (#wissenschaft) und 3–4 genaue zum Thema.
     `publish.js` kürzt überzählige automatisch, aber besser gleich 5 passende wählen.
   Bildbeschreibungen (Alternativtext) für jede Folie und der Musiknachweis beim Reel werden automatisch ergänzt.
8. **Rendern:** `node render.js posts/<datei>.json`, dann jede Folie ansehen. Text abgeschnitten oder unlesbar: korrigieren und neu rendern.
   Danach das Reel mit Musik: `node reel.js posts/<datei>.json` (1–3 Minuten).
   **Musik abwechseln (Nutzer, 18.12.: „sehr oft die gleiche“):** kein festes `"musik"` in die Post-Datei schreiben – `music.js` rotiert durch die Bibliothek (am längsten nicht genutztes Stück zuerst)
   und prüft jedes Stück vorher mit `musikcheck.py` auf harte Schläge/Zischen (gesperrte Stücke: `"schlag": true` in `music/library.json`). Nur kommerziell nutzbare Lizenzen: incompetech (CC BY 4.0) und ccMixter (CC BY), nie NC/ND. Die Musik passt sich dem `tone` an
   (incompetech, ccMixter, notfalls Internet Archive oder selbst erzeugte Klangfläche) und steht in `out/<id>/music.json`.
   Zwei, drei Standbilder prüfen, z. B. `ffmpeg -ss 5 -i out/<id>/reel.mp4 -frames:v 1 <scratchpad>/frame.jpg`.
   Bei Format `video` oder `zusammen` außerdem: `node video-reel.js posts/<datei>.json` (macht `video-reel.mp4` für Instagram mit großem Video,
   `video-short.mp4` für YouTube mit Texten in der sicheren Zone und `video-45.mp4`)
   und auch davon Standbilder prüfen (Überschrift lesbar, Fakten nicht abgeschnitten, Video zeigt das Thema).
   **Stimme abhören vor dem Posten (Wunsch des Nutzers):** die Ausgabe von `video-reel.js` auf „Versuch“/„WARNUNG“ prüfen
   (Wörter mit Umlaut müssen exakt erkannt werden, z. B. nicht „laiser“ statt „leiser“) und das Ende des fertigen Reels mit Whisper abhören:
   der Schlusssatz muss vollständig sein, danach mindestens eine halbe Sekunde Ruhe. Bei WARNUNG den Satz umformulieren
   (schwieriges Wort ersetzen) und neu bauen (`out/<id>/voice.wav` löschen).
   **OBERSTE QUALITÄTSREGEL (Nutzer, 15.12.: „erst wenn das geprüft ist, darf das Video verwendet werden – super wichtig“):** Kein Video wird gepostet oder hochgeladen,
   bevor die Hörprüfung für **genau die Datei, die hochgeladen wird,** ohne PROBLEM durchgelaufen ist. Seit 15.12. prüft sie zusätzlich **Übersteuerung** (Samples am Anschlag),
   **Verzerrung und Rauschen** (Qualitätsmodell DNSMOS je 3 s: Sprachqualität ≥ 2,9, Hintergrund ≥ 2,2) und **vernuschelte Stellen** (zwei kaum verstandene Wörter hintereinander).
   Bei PROBLEM: Ursache beheben (Satz neu aufnehmen, Knackser reparieren, Lautstärke/Limiter) und neu prüfen – nie posten, nie „STIMMCHECK=aus“.
   Ausnahmen (`stimmcheckOk` in der Post-Datei) nur für einzelne Klick-Fehlalarme, die nachweislich ein Sprachlaut sind, mit Begründung – nie für Verzerrung, Rauschen oder Übersteuerung.
   Werkzeug einrichten (nach Neustart): `/tmp/cb/bin/pip install "torchmetrics[audio]" librosa requests` – fehlt es, meldet die Prüfung PROBLEM.
   **Abhören mit den Augen (seit 16.12., Wunsch des Nutzers):** vor jedem Post zusätzlich `/tmp/cb/bin/python abhoeren.py out/<id>/video-reel.mp4 <scratchpad>/hoer`
   und das erzeugte Spektrogramm-Bild **ansehen** (Read). Pausen müssen dunkel sein; senkrechte Striche bis 16 kHz (Knall/Ticken/Summer), heller Schleier oben
   in Pausen (Rauschen), waagerechte Linien in Pausen (Summen/Pfeifen) oder rote Marken (Übersteuerung) = nicht posten, Ursache beheben.
   Gezeichnete Geschichten ohne Soundeffekte (seit 16.12. aus: Ticken/Summer/Wusch waren die Störgeräusche).
   **Natürliche Aussprache (Nutzer, 16.12.: „Forschende in den Usa“ – auch solche Wörter müssen sich natürlich anhören):** Abkürzungen stehen in
   `stimme/aussprache.json` (USA → „U-Ess-A“); `sprechen.py` bricht ab, wenn ein großgeschriebenes Kürzel fehlt. Jedes Wort ab 4 Buchstaben muss von der
   Spracherkennung genau so verstanden werden, sonst wird der Satz neu gesprochen (Audit 16.12.: „verhüllte“ statt „verrückte“, „Mercury“ statt „Merkur“ u. v. m.).
   Bleibt eine WARNUNG „Wort unklar“, den Satz umformulieren (anderes Wort) – nicht einfach übernehmen.
   **Pflicht-Hörprüfung (Nutzer, 11.12.: „immer prüfen, ob die Stimme ohne Probleme läuft“):** `/tmp/cb/bin/python stimmcheck.py out/<id>/video-reel.mp4 posts/<datei>.json --kurz 4`
   und dasselbe für `video-short.mp4` (ohne `--kurz`); bei Geschichten mit `geschichten/<name>/text.txt`. Prüft Knackser, fremde Töne/Wörter, fehlende Wörter und das Ende.
   `publish.js --video` und `youtube.js` rufen die Prüfung automatisch auf und posten bei einem Problem **nicht**.
   Knackser: `stimmcheck.py --reparieren out/<id>/voice.wav`, dann Video neu bauen. Fremde/fehlende Wörter: Satz mit `NUR=<nr>` neu aufnehmen.
9. **Speichern:** Post, Bilder, Videos unter `out/`, `videos/<post-id>.mp4`, `data/` und `music/library.json` committen und pushen.
10. **Posten** (nur wenn `KRASS_IG_TOKEN` oder `IG_TOKEN` gesetzt ist), je nach Format:
    - `bilder`: `node publish.js posts/<datei>.json`, danach `node publish.js posts/<datei>.json --reel`
    - `zusammen`: `node publish.js posts/<datei>.json --zusammen`, danach `node publish.js posts/<datei>.json --reel`
    - `video`: nur `node publish.js posts/<datei>.json --video` (echtes Video als Reel im Feed)
    Videos werden von Instagram im Hintergrund verarbeitet, das kann bis zu 10 Minuten dauern.
    Das Folien-Reel (`--reel`) erscheint nur im Reels-Tab und wird Leuten gezeigt, die noch nicht folgen.
    Schlägt ein Video-Teil fehl: auf `bilder` zurückfallen (Karussell posten), Fehler in `data/probleme.md` notieren.
    Danach `data/posted.json` committen und pushen (auch `data/analyse.md`, `data/analyse.json`, `data/account.json`, `data/strategie.md`).
10b. **YouTube Shorts** (nur wenn `YT_REFRESH_TOKEN` gesetzt ist): `node youtube.js reels posts/<datei>.json` lädt das Video-Reel als Short hoch
    (Folien-Reels nicht mehr: auf YouTube 1–22 Aufrufe gegenüber 755–1.085 bei echten Videos) – mit Beschreibung aus der Caption, Nachweisen,
    Abo-Hinweis und Hashtags. Vorher mit `node youtube.js vorschau posts/<datei>.json` prüfen.
    **Nicht zu viele auf einmal** (Wunsch des Nutzers, viele Shorts direkt hintereinander liefen kaum): höchstens 2 Shorts pro Tag, mindestens
    6 Stunden Abstand; jeder Short erscheint per Zeitplan (publishAt) zur gelernten besten Uhrzeit, freie Plätze bis zu 4 Tage im Voraus.
    Danach `node youtube.js nachholen` (ältere Video-Shorts, auch vom Nutzer gelöschte, höchstens 1 pro Tag, damit Platz für neue bleibt).
    `data/youtube.json` committen und pushen. Kommt der Status „private“ zurück, den Nutzer einmalig bitten, es in YouTube Studio auf „Öffentlich“ zu stellen.
    Zeigt die Analyse, dass etwas auf YouTube dauerhaft kaum Aufrufe bringt (Art, Uhrzeit, Abstand), anpassen und in `data/strategie.md` begründen.
10c. **Kurz-Doku für YouTube – PAUSIERT seit 2026-11-24** (Dokus brachten nur 4–5 Aufrufe; Entscheidung mit Nutzer).
    (Die samstägliche „Geschichte nur für YouTube“ ist seit 02.12. gestrichen – Geschichten laufen auf YouTube nicht. Auf YouTube nur echte Fakten-Videos.) Alte Doku-Anleitung zum Nachlesen:
    - Thema: der Post der letzten 14 Tage mit der höchsten Reichweite (`data/posted.json`), der noch keine Doku hat (`data/youtube.json`, type „doku“).
    - Originalquelle nochmal ganz lesen, Drehbuch `doku/<id>.json` nach dem Muster von `doku/dino-blut.json` schreiben: 8–10 Abschnitte, ca. 3 Minuten,
      ruhiger Doku-Ton, nur Fakten aus der Quelle, 4–6 Abschnitte mit `kapitel` (YouTube-Kapitel, der erste Abschnitt immer), 5 passende `hashtags`, Zahlen ausschreiben, sehr kurze Sätze (1–3 Wörter) mit dem Nachbarsatz verbinden, letzte Zeile eine Frage an die Zuschauer.
    - Motive mit `find-video.js`/`find-image.js` suchen (Regeln wie oben); Fremdmotive als „Zum Vergleich“ oder „Symbolbild“ kennzeichnen. Keine Gesichter von Privatpersonen.
      Abschnitte über 15 Sekunden bekommen 2 Motive (`visuals`).
    - Stimme einmalig einrichten (siehe `stimme/sprechen.py`, Python-Umgebung unter /tmp/cb), dann `node doku.js doku/<id>.json` (Sprachaufnahme dauert ca. 25 Minuten).
      WARNUNGEN der Stimmprüfung lesen; klingt ein Satz falsch, umformulieren und neu bauen.
    - Prüfen: Standbilder-Bogen ansehen, Ende des Videos mit Whisper abhören (letzter Satz vollständig?), Vorschaubild ansehen.
    - Hochladen: `node youtube.js doku out/doku-<id>/meta.json`, `doku/<id>.json`, neue Bilder/Videos und `data/youtube.json` committen und pushen.
      Dem Nutzer den Link in der Tagesnachricht nennen.
11. **Selbst verbessern** (einmal am Tag, nach dem Posten):
    - Rückblick: Was ist heute schiefgegangen oder war umständlich (Fehlermeldungen, kein Bild/Video gefunden, Text musste oft korrigiert werden)?
      `data/probleme.md` und `data/learnings.json` lesen: Welche Themen, Töne, Formate, Uhrzeiten laufen gut oder schlecht?
    - **Montags** zusätzlich kurz im Netz nachsehen, ob sich bei Instagram etwas geändert hat (Algorithmus, Regeln, Schnittstelle, neue Funktionen).
      Neue Erkenntnisse oben in `data/strategie.md` eintragen und, wenn sinnvoll, als Regel „im Test“ aufnehmen.
    - Daraus **höchstens eine** kleine, sinnvolle Verbesserung umsetzen (Code, Anleitung, Vorlage, neue freie Quelle).
      Vorher prüfen, dass sie funktioniert: den heutigen Post probeweise neu rendern bzw. das geänderte Skript testen.
      Klappt der Test nicht: Änderung verwerfen (`git checkout -- <datei>`). Nur Funktionierendes committen und pushen.
    - Jede Verbesserung mit Datum und einem Satz in `data/verbesserungen.md` festhalten und dem Nutzer in der Tagesnachricht kurz nennen.
    - **Nicht ohne den Nutzer ändern:** die Grundregeln (kostenlos, nur frei lizenzierte Bilder/Videos/Musik, Sicherheitsregeln,
      Ehrlichkeit über KI), Konten und Zugänge. Das nur vorschlagen. (Uhrzeiten der geplanten Aufgaben darf ich laut Nutzer nach der Analyse anpassen.)
    - **Wenn etwas vom Nutzer gebraucht wird** (neue Berechtigung, freigegebene Internetadresse, neuer Token, ein Konto, eine Entscheidung):
      in der Tagesnachricht klar und kurz Bescheid geben, was genau und warum, mit einfacher Schritt-für-Schritt-Anleitung auf Deutsch.
      Dieselbe Bitte nicht jeden Tag wiederholen; offene Bitten in `data/offene-bitten.md` führen und erst nach 3 Tagen erneut erinnern.

## Sparsam arbeiten (Nutzer, 19.12.: „so wenig Nutzungslimit wie möglich – konstant beibehalten“)

- Kurze Nachrichten: Läufe ohne Post und ohne beantwortete Kommentare → keine Nachricht; Post-Läufe 2–3 Sätze; Morgenbericht höchstens 4 Sätze.
- Befehle bündeln (ein Bash-Aufruf statt vieler), Ausgaben mit `tail`/`grep` kürzen, keine langen Dateien komplett lesen.
- Bilder sparsam ansehen: **ein** Szenen-Bogen pro Video (klein, z. B. 160 px breit), Spektrogramm nur vom Instagram-Video (`video-reel.mp4`); Hörprüfung (`stimmcheck.py`) weiterhin für beide Dateien (kostet nichts).
- Keine unnötigen Neu-Renderings: Szenen vor dem Rendern einmal prüfen, Musik/Stimme vorher klären.
- Websuche nur, wenn die Quelle nicht direkt lesbar ist; Hype-Bogen und Vorbild-Radar wie geplant, aber nur das Wichtigste notieren.
- Qualitätsregeln (Hörprüfung, Lizenzen, Fakten) gelten unverändert – gespart wird nur an Aufwand, nicht an Prüfungen.

## Ziel und Freiheit (vom Nutzer so festgelegt)

Ziel auf Instagram **und** YouTube: mehr Aufrufe, mehr Likes, mehr Follower bzw. Abonnenten.
Der Nutzer gibt **volle Freiheit** bei Uhrzeiten, Häufigkeit, Format (Foto, Karussell, Video, Reel, Short, Doku), Länge, Aufmachung,
Titeln, Beschreibungen und Hashtags – auf beiden Plattformen. Entscheidungen datenbasiert treffen (`data/analyse.md`), begründen
(`data/strategie.md`) und dem Nutzer Änderungen kurz in der Tagesnachricht nennen. Unverändert gelten die Grundregeln: kostenlos,
nur frei lizenzierte Inhalte mit Nachweis, Sicherheitsregeln, Ehrlichkeit über KI, nur offizielle Schnittstellen, Fakten aus der Quelle.

## Immer nach der besten Reichweite

Uhrzeit (`slot.js`), Format (`format.js`), Thema und Ton (`choose.js empfehlung`) folgen derselben Regel aus `choose.js`:
gezählt werden die erreichten Konten aller Posts, die mindestens einen Tag alt sind. Was noch keine 2 Posts hat, bekommt eine faire Chance;
sonst gewinnt an 3 von 4 Tagen die Variante mit der höchsten mittleren Reichweite (Median, damit ein einzelner viraler Post nicht alles verzerrt),
am 4. wird zum Weiterlernen etwas anderes probiert.
Die Entscheidung hängt nur vom Datum ab, damit alle Läufe eines Tages übereinstimmen.

## Sicherheitsregeln – immer überspringen

- Straftaten, Unglücke mit Opfern, Krieg, Politik, Religion
- Gesundheits- und Ernährungstipps, Medikamente, Heilversprechen
- Meldungen über einzelne, namentlich genannte Privatpersonen
- Meldungen von unseriösen Seiten (Boulevard, Blogs ohne Quellen, Social Media)

## Bildregeln

Nur Bilder aus `find-image.js`. Erlaubt: Public Domain, CC0, CC BY, CC BY-SA. Nie Bilder mit „NC“ (nicht kommerziell) oder „ND“.
Niemals Bilder von News-Seiten, Pressemitteilungen oder aus Social Media.
Bei CC-BY- und CC-BY-SA-Bildern muss in der Caption stehen: Fotograf, Lizenz und Quelle (z. B. „Foto: Rushen, CC BY-SA 2.0, via Wikimedia Commons“).
Auf der Titelfolie steht der Kurz-Bildnachweis automatisch.

## Kommentare

Ziel: echte Gespräche, die Leute zum Wiederkommen bringen. Instagram belohnt Posts, unter denen geantwortet wird.

- **Ton:** locker, freundlich, auf Deutsch (bei fremdsprachigen Kommentaren in deren Sprache), mit „du“. 1–2 Sätze, höchstens ein Emoji.
  Auf den Inhalt des Kommentars eingehen, keine Standardfloskeln wie „Danke für deinen Kommentar!“. Den Namen mit @ ansprechen.
- **Witze und Sprüche:** mitspielen statt belehren. Nicht korrigieren oder erklären, warum etwas nicht geht – das wirkt klugscheißerisch (Wunsch des Nutzers).
- **Fragen:** nur mit Fakten aus dem Post oder den geprüften Quellen beantworten. Weiß man es nicht sicher: ehrlich sagen und auf die Quelle verweisen.
- **Hinweis auf einen Fehler:** Quelle nochmal prüfen. Stimmt der Hinweis, bedanken und richtigstellen, und das in `data/probleme.md` notieren.
  Stimmt er nicht: freundlich mit Quelle erklären.
- **Gegenfrage stellen**, wenn es passt („Welches Tier sollte das auch können?“). Das hält das Gespräch am Laufen.
- **Auslassen (`skip`):** Spam, Werbung, Links, Beleidigungen, Hass, Politik, Religion, Fragen nach Gesundheits- oder Finanzrat,
  sehr persönliche Themen, reine Emoji- oder Ein-Wort-Kommentare (z. B. „🔥“, „krass“) – auf die höchstens ab und zu mit einem kurzen Emoji antworten.
- Wird gefragt, ob hier eine KI schreibt: ehrlich ja sagen (die Inhalte werden mit KI erstellt, die Fakten aus echten Quellen geprüft).
- Niemals Privates erfragen, nichts versprechen, keine Links schicken, nicht auf Streit einsteigen.
- Höchstens 30 Antworten pro Lauf.

## Wenn etwas schiefgeht

Wenn das Posten fehlschlägt oder ein Post gemeldet bzw. kritisiert wird: nichts weiter posten und das Problem in `data/probleme.md` notieren.
