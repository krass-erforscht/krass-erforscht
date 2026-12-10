# Verbesserungen

Hier hält die App fest, was sie selbst verbessert hat (Datum, ein Satz).

- 2026-10-29: Bildsuche findet bei iNaturalist jetzt die richtige Art (vorher kamen bei „Salamandra salamandra“ Kröten und andere Salamander).
- 2026-10-29: Videosuche wartet bei überlastetem Wikimedia länger und versucht Downloads erneut.
- 2026-10-30: Fotos lassen sich auf Folien jetzt vergrößern („size“), damit Motive aus der unteren Bildhälfte über dem Text sichtbar sind.
- 2026-11-01: Video-Reels: das Video wird automatisch so skaliert, dass es nicht mehr von den eingeblendeten Fakten überdeckt wird (vor allem bei quadratischen Videos).
- 2026-11-02: Bildsuche kann jetzt auch einzelne, ausdrücklich frei lizenzierte Bilder per Adresse übernehmen (z. B. NASA Earth Observatory), mit Lizenzprüfung.
- 2026-11-02: Formatwahl zählt veröffentlichte Posts statt nur ausgewertete – sonst wäre „Bilder“ (unter 30 Konten) ewig als ungetestet wiederholt worden.
- 2026-11-05: Videosuche wartet zwischen Wikimedia-Downloads kurz – im Test kamen 3 von 3 Videos an statt 1 von 3.
- 2026-11-06: Anleitung: Spektrum-Artikel sind hier nicht lesbar – nur mit lesbarer Zweitquelle verwenden; scinexx-Volltext steht im Feed.
- 2026-11-07: Neues Werkzeug bilder-video.js: macht aus 1–4 Standbildern ein Video mit Zoom, Beschriftung und Überblendung (vorher jedes Mal von Hand, einmal mit Fehler).
- 2026-11-08: Auswahl nutzt den Median statt des Durchschnitts, damit ein einzelner viraler Post (Dino-Blut: 3.318 Konten) die Entscheidungen nicht verzerrt.

- 2026-11-09: YouTube angebunden: Video-Reels gehen zusätzlich als YouTube Short raus; Kurz-Doku-Baukasten (doku.js) mit Sprecherstimme und automatischer Stimmprüfung; abgeschnittenes Doku-Ende behoben. Montags-Check Instagram: nichts Neues seit den bekannten 2026-Änderungen (Teilen per DM, Speichern, Wiedergabezeit zählen am meisten).
- 2026-11-12: publish.js versucht ein Reel nach einem Instagram-Verarbeitungsfehler automatisch ein zweites Mal (und ruft die Datei vorher beim CDN ab). Post-Vorbereitung im früheren Lauf eingeführt, damit späte Posts pünktlich erscheinen.
- 2026-11-13: Folien trennen Zahl und Einheit nicht mehr („100 %“, „235 ms“ bleiben zusammen). Reels: Texte in sicherer Zone für YouTube/Instagram.
- 2026-11-16: Videos für Instagram kommen jetzt über GitHub Pages statt jsDelivr (Hinweis von Tagesbild.kompakt).
- 2026-11-17: find-video.js zählt Kandidaten weiter (v2, v3 …), statt bei einem zweiten Aufruf für denselben Post das erste Video zu überschreiben.
- 2026-11-18: choose.js testet „zum Weiterlernen“ jetzt die am wenigsten erprobte Option statt einer zufälligen – vorher kam zweimal hintereinander das schon 7-mal getestete, schwächste Fenster „mittags“ dran.
- 2026-11-19: Kontoprüfung vor jedem Instagram-Zugriff (ig-account.js) und eigene Variable KRASS_IG_TOKEN – verhindert Posts auf dem falschen Konto; comments.js bricht bei gelöschten Posts nicht mehr ab.
- 2026-11-20: render.js, reel.js und video-reel.js nutzen den festen Browser-Pfad /opt/pw-browsers/chromium_headless_shell (mit altem Pfad als Rückfall) – nach einem Neustart mit neuer Browserversion brach das Rendern sonst ab.
- 2026-11-21: slot.js merkt sich die Tagesentscheidung (data/slot-heute.json), damit neue Statistiken im Laufe des Tages das Posting-Fenster nicht mehr verschieben.
- 2026-11-22: Stimmprüfung strenger (Wörter mit Umlaut müssen exakt erkannt werden, bis zu 6 Versuche) und Satzende wird erst nach dem echten Ausklingen geschnitten – Schlusssätze wurden vorher manchmal abgeschnitten (Hinweis des Nutzers). Doku-Stimme jetzt ebenfalls 1,2-fach schnell.
- 2026-11-23: slot.js postet sofort, wenn der letzte Instagram-Post über 30 Stunden zurückliegt (verpasste oder verspätete Läufe führten zu 4 Tagen Pause).
- 2026-11-23: Neues Format „Geschichte“ (geschichte.py): selbst gezeichnete Erklär-Animationen mit klarerer Stimme, Untertitel im eigenen Bereich, Klick-Filter; 15-ms-Blenden zwischen Sätzen in sprechen.py.
- 2026-11-24: „Kommentiere QUELLE“ → automatische Direktnachricht mit der Originalquelle (comments.js stichwort), Hinweis in jeder Beschreibung.
- 2026-11-26: Stimmprüfung erkennt Zahlwörter mit „Komma“, „km“ und Bindestrich-Wörter richtig (weniger Fehlalarme, falsche Fassungen werden nicht mehr bevorzugt).
- 2026-12-01: slot.js erlaubt bis zu 3 Instagram-Posts pro Tag (Wunsch des Nutzers); Memo speichert jetzt alle weiteren Fenster des Tages.
- 2026-12-01: youtube.js: geplante Shorts zählen mit ihrer Freischalt-Zeit (vorher Upload-Zeit → Gorilla und Saturn nur 2 h auseinander); neuer Befehl `verschieben <post-id>`.
- 2026-12-02: video-reel.js: feste Musik per "musik" im Video-Feld (z. B. "Day of Chaos"), weil die Automatik „Kitchen Noise“ unter ein Tier-Video legte.
- 2026-12-03: geschichte.py: neue Bausteine `schimpanse` (sitzend, tippt optional) und `touchscreen` (Zahlen → weiße Quadrate → angetippt) für Tier- und Experiment-Geschichten; mit Ayumu-Geschichte getestet.
- 2026-12-04: geschichte.py: neue Bausteine `pferd` (klopft, Scheuklappen) und `karte` (Zahl/verdeckt); mit der Hans-Geschichte getestet. Hintergrund-Sprachaufnahmen brauchen bei parallelen Läufen >30 min → lange Aufnahmen mit längerem Zeitlimit starten.
- 2026-12-05: Neue Geschichten-Bausteine `trichter` (Pech-Tropfen mit wachsendem/fallendem Tropfen, Becherglas, Glasglocke), `hammer` (Schlag mit Splittern), `kamera` (Aufnahme-Punkt, aus-schaltbar) und `dunkel` (Stromausfall) für Physik-Experimente.
- 2026-12-06: Neue Geschichten-Bausteine `sonne` (mit parallelen Strahlen), `stab` (Schatten + Winkel), `brunnen` (Licht bis zum Grund), `erde` (zwei Stäbe mit Winkel im Mittelpunkt); Zähler zeigen große Zahlen jetzt mit Tausenderpunkt und passen die Kastenbreite an die Endzahl an.
- 2026-12-06: `video-reel.js` kann jetzt eine kurze Instagram-Fassung aus derselben Aufnahme schneiden (`"kurz": n` = nur die ersten n Sätze), YouTube behält die volle Länge. Getestet am Wasser-Post (18,1 s statt 39,3 s, Schlusssatz vollständig).
- 2026-12-06: Neues Skript `hype.js` (Aufrufe pro Stunde deutscher Wissens-Shorts der letzten 72 h, Titel-Muster, Längen, Titelbild-Bogen) und fester Tagesablauf `data/tagesplan.md`.
- 2026-12-07: Neues Werkzeug `nachbild.py`: baut Mitmach-Videos „Starre auf den Punkt“ (Farb-Negativ mit Countdown → Schwarz-Weiß → Original) aus einem frei lizenzierten Foto und zwei Sprachteilen – erstes eigenes Hype-Format (Test „mitmachen“).
- 2026-12-07: `geschichte.py` um Kühlschrank, Schale (mit Dampf und Gefrieren) und Thermometer erweitert; `youtube.js` setzt den Videonachweis nicht doppelt.
- 2026-12-07: Neues Skript `nischen.js` (Nischen-Radar: was schaffen kleine Kanäle je Themen-Nische?) – Grundlage für die Frage, ob ein anderes Account-Konzept besser wäre.
- 2026-12-08: Reels bildschirmfüllend (Test „vollbild“, `video.vollbild`, Ausschnitt `video.fokus`), Farb-Emojis in Überschriften repariert (vorher kaputtes Zeichen), find-video.js lädt 1080p/720p statt 480p, clips.js baut in 1920×1080.
- 2026-12-08: find-image.js/find-video.js fragen Wikimedia Commons in zwei kleinen Schritten ab (Suche, dann Bildinfos) – die kombinierte Abfrage wurde dauerhaft mit „zu viele Anfragen“ (429) abgelehnt.
- 2026-12-08: `geschichte.py`: neue Bausteine Ratte (mit Etikett, Laufen, Anstupsen) und Labyrinth.
- 2026-12-08: clips.js mit begrenzter Bitrate (crf 23, max. 6 Mbit/s) – 1080p-Clips wurden sonst über 60 MB groß (GitHub-Warnung).
- 2026-12-08: Serie „Krasse Rekorde“ für YouTube (`serie` im Post → Titel „… | Krasse Rekorde Teil N“, Hinweis auf den nächsten Teil am Anfang der Beschreibung).
- 2026-12-08: Musik-Prüfung aller veröffentlichten Videos: 28× Kevin MacLeod (CC BY 4.0), 2× Netlabel „Genetic Trance“ (CC0, vom Label selbst so veröffentlicht) – alles erlaubt. Drei riskante, nie benutzte Einträge aus der Musikbibliothek entfernt (u. a. „Puppy Love“, vermutlich falsch als CC0 hochgeladener Hit); music.js nimmt aus dem Internet Archive nur noch offizielle Netlabel-Veröffentlichungen.
- 2026-12-08 (nachgeschärft nach Hinweis der tagesbild.kompakt-Sitzung): Internet Archive als Musikquelle ganz gesperrt – nur noch incompetech (CC BY 4.0) und ccMixter (CC BY ohne NC/ND); Archiv-Einträge in music/library.json als „gesperrt“ markiert.
- 2026-12-10: find-video.js speichert zu jedem Kandidaten eine .json mit Urheber, Lizenz und Seite – Nachweise müssen nicht mehr extra bei Wikimedia abgefragt werden (dort oft „zu viele Anfragen“).
- 2026-12-10: stimme/sprechen.py erkennt vorhandene Sätze am Text statt an der Position (`NUR=auto` spricht nur geänderte/neue Sätze neu) – Sätze dürfen jetzt gelöscht oder umgestellt werden, ohne alles neu aufzunehmen (getestet an der Chaser-Geschichte).
