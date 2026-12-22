
- 2026-11-12: Video-Reel Platin: erster Versuch „Video-Verarbeitung: ERROR“, zweiter Versuch klappte → automatische Wiederholung eingebaut.

- 2026-11-14: Abend- und Spät-Lauf fielen aus (Neustart der Sitzung) – der vorbereitete Mars-Post wurde nicht veröffentlicht. Er erscheint stattdessen am 15.11. im gewählten Fenster.

- 2026-11-16: jsDelivr lieferte das Repository (über 500 MB) nicht mehr aus → Venus-Reel zweimal „ERROR“. Umstellung: Videos über GitHub Pages (docs/v/<id>/), danach klappte es.

## 2026-11-19 – Instagram-Token ungültig
Mittagslauf: Graph-API meldet „The user has not authorized application …“ (Code 190). Der Token wurde widerrufen (App-Berechtigung in Instagram entfernt, Passwortänderung o. Ä.), nicht abgelaufen.
Kommentare und Posten auf Instagram blockiert. Post 2026-11-19-baertierchen ist fertig gerendert. Nutzer um neuen Token gebeten.
Gelöst 19.11.: Nutzer hat neuen Token eingetragen, Zugriff getestet.

## 2026-11-19 abends – IG_TOKEN gehört plötzlich zu tagesbild.kompakt
Nach dem Bärtierchen-Post (17:03, korrekt auf krass.erforscht) stand in `IG_TOKEN` der Token von @tagesbild.kompakt.
Ursache: Beide Projekte teilen die Cloud-Umgebung „Standar“ und dieselbe Variable. Kein falscher Post entstanden.
Lösung: Skripte lesen jetzt zuerst `KRASS_IG_TOKEN`; `ig-account.js` bricht ab, wenn der Token nicht zu @krass.erforscht gehört
(publish, comments, insights). comments.js überspringt gelöschte/unlesbare Posts statt abzubrechen. Nutzer muss KRASS_IG_TOKEN anlegen.
Gelöst 21.11.: IG_TOKEN gehört wieder zu krass.erforscht (getestet).

## 2026-11-21 abends – IG_TOKEN wieder tagesbild.kompakt
Um 15:08 korrekt (krass.erforscht), um 17:15 enthalten IG_TOKEN und KLARTEXT_IG_TOKEN denselben tagesbild-Token. Kein falscher Post (Kontoprüfung). Video zum manuellen Hochladen an Nutzer geschickt.
Außerdem: slot.js sprang nachmittags von „abends“ auf „morgens“ (neue Statistik) → Tagesentscheidung wird jetzt gespeichert.

## 2026-11-22 – Spät-Lauf kam 11 Stunden zu spät an
Die geplante Aufgabe „spät“ (20:45) wurde erst am 23.11. um 07:46 zugestellt. Knallkrebs daher nicht gepostet, auf 23.11. verschoben.

- 2026-12-06: Drei Stimmaufnahmen gleichzeitig sprengten den Speicher (eine wurde abgebrochen). Höchstens zwei sprechen.py-Läufe parallel starten.
- 2026-12-07: youtube.js baute beim Hochladen das fertige Mitmach-Video (nachbild.py) mit video-reel.js neu (Stimme neu aufgenommen, falscher Musiknachweis). Behoben: Posts mit "art": "mitmachen" werden nicht neu gebaut.
- 2026-12-11: Stimme hängte an einen Satz ein Kunstgeräusch an („Gas Hallen“), die Satzprüfung in sprechen.py meldete trotzdem 1.0 – erst das Abhören des fertigen Videos fand es. → Abhören des ganzen Videos bleibt Pflicht; Idee: sprechen.py soll zusätzliche Wörter nach dem Satzende als Fehler werten. Außerdem: Wikimedia blockte heute fast durchgehend (429), viele CC-Videos dort stammen von YouTube (nach unserer Regel tabu) – Ausweichen auf iNaturalist-Fotos.
- 2026-12-13: Ganzer Tag ausgefallen – die geplanten Läufe (morgens bis spät) kamen wegen Neustarts des Sitzungs-Workers erst am 14.12. an; keine Posts am 13.12. Teil 8 der Serie wurde am 14.12. nachgebaut und erscheint pünktlich auf YouTube.
- 2026-12-14: Wikimedia Commons blockierte stundenlang alle Video-Downloads (HTTP 429, auch upload.wikimedia.org). Ausweg: Openverse-API (CC-Fotos von Flickr) und NASA-Quellen. Idee: Openverse fest in find-image.js aufnehmen.
- 2026-12-15 (Hinweis des Nutzers: „mehrmals verzerrte Stimme, Rauschen“): Ursachen-Suche. Gefunden: Die Weltall-3D-Videos (Planetentag 12.12., Planetensprung 14.12., Sonne 15.12.) waren **übersteuert** (bis zu 855 Samples am Anschlag) – weltall3d.py mischte ohne Lautheits-Ausgleich/Limiter. Die alte Hörprüfung prüfte nur Knackser, Wörter und das Ende, nicht Übersteuerung, Verzerrung oder Rauschen. Außerdem hatten Chaser und Gepard (10.12., vor Einführung der Prüfung) Knackser. Behoben: Limiter in weltall3d.py und video-reel.js, Prüfung um Übersteuerung, DNSMOS-Qualität und vernuschelte Stellen erweitert; Planetensprung auf YouTube durch geprüfte Fassung ersetzt. Bereits veröffentlicht und nicht austauschbar: Sonne (IG + YouTube), Planetentag (IG + YouTube), Planetensprung (IG).
- 2026-12-16: Mit dem neuen Spektrogramm („Abhören mit den Augen“) gefunden: Die **Soundeffekte der gezeichneten Geschichten** (Ticken beim Zähler, „falsch“-Summer beim Kreuz, Wusch) sind grelle Geräusche bis 16 kHz – betroffen u. a. Ratten (08.12.), Chaser (10.12.), IKEA (15.12.). Außerdem übersteuert: Nachbild-Test (07.12.). Soundeffekte sind ab sofort aus; die Hörprüfung meldet solche Geräusche jetzt automatisch.

## 18.12.: YouTube spielt seit 16.12. mittags fast nichts mehr aus
- Pinguin (16.12. 11:00) 646 Aufrufe – danach praktisch null: Saturnsturm 4 (16.12. 15:00), Hundesicht 1, Grönlandhai 2 (20 h), Planetentag 3, Sonnenrekord 0.
- Kanal gesamt +109 Aufrufe in 24 h (sonst > 1.000/Tag); auch ältere Videos wachsen nicht mehr (Pinguin 645 → 646).
- API: Kanal öffentlich, `longUploadsStatus: allowed`, Videos „processed/public“, keine Einschränkung sichtbar. Ursache unbekannt (Verwarnung/Hinweis nur in YouTube Studio sichtbar).
- Nutzer gebeten, YouTube Studio (Glocke, „Kanal“ → Funktionen/Status, E-Mail) zu prüfen. Bis dahin: Uploads laufen weiter, keine Löschungen/Neu-Uploads mehr (am 16.12. abends zwei öffentliche Videos gelöscht und neu hochgeladen – möglicher, aber zeitlich nicht passender Auslöser).

- **19.12. Auflösung:** Kein Sperr-/Strafproblem. Die Shorts vom 16.–18.12. wurden nur verzögert ausgespielt (Grönlandhai 2 → 1.107 Aufrufe, Planetentag 3 → 321, Sonnenrekord 0 → 266, Hundesicht 1 → 346; Abos 16 → 24). Lehre: neue Shorts erst nach 48 h bewerten.

## 22.12.: Wiederstart nach Pause (19.–21.12.) ging schief
- Die Wiedereinschalt-Aufgabe lief am 21.12. in einer frischen Sitzung ohne Werkzeug zum Ändern geplanter Aufgaben und konnte nichts einschalten. Meine eigene Erinnerung in dieser Sitzung (die das Werkzeug hat) hatte ich gelöscht, um doppelte Arbeit zu vermeiden.
- Lehre: Wiedereinschalten nach Pausen immer per Erinnerung in **dieser** Sitzung (send_later), nie per frischer Sitzung. Am 22.12. von Hand wieder eingeschaltet.
- **22.12.:** YouTube-Shorts vom 19./20.12. bei 0–15 Aufrufen (Status normal). Vermutung: Löschen/Neuhochladen am 16. und 18.12. → Regel: keine YouTube-Videos mehr löschen oder ersetzen (`youtube.js ersetzen` nicht mehr nutzen). Nachprüfen 24.12.
