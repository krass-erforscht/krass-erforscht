# Offene Bitten an den Nutzer

Was die App vom Nutzer braucht, seit wann, und wann zuletzt erinnert wurde.

## 2026-11-08: Kommentare echter Follower sind über die Schnittstelle unsichtbar
Die Meta-App läuft im Entwicklungsmodus; dann liefert Instagram nur Kommentare von eingetragenen Testern. Der Dino-Post hat 1 Kommentar, die App sieht ihn nicht.
Lösung: App Review bei Meta für erweiterten Zugriff auf instagram_business_manage_comments, dann App auf „Live“ stellen. Bis dahin Kommentare bitte in der Instagram-App selbst beantworten.
Zuerst gefragt: 2026-11-08. Nächste Erinnerung frühestens: 2026-11-11.
Status 2026-11-08: Nutzer will freischalten. Seiten (docs/datenschutz.html, docs/datenloeschung.html), App-Symbol und Anleitung (docs/meta-freischaltung.md) liegen bereit. Wartet auf Nutzer: GitHub Pages, Meta-Einstellungen, App-Prüfung.
Sobald der Nutzer einen Testkommentar meldet: den Kommentar beantworten. Nach Freigabe + neuem Token: Kommentar unter dem Dino-Post beantworten.

- Instagram-Token: seit 22.11. eigene Variable KRASS_IG_TOKEN (getestet, gehört zu krass.erforscht) – erledigt.
- 2026-11-24: Direktnachrichten-Berechtigung – war schon vorhanden, Stichwort-Antwort gebaut (erledigt).

- 2026-12-07 (optional): Für einen echten Instagram-Trend-Scan (Hashtag-Suche, Zahlen fremder Konten) müsste der Account mit einer Facebook-Seite verknüpft und eine Meta-App mit Facebook-Login eingerichtet werden. Nur auf Wunsch des Nutzers; bis dahin YouTube als Trend-Spiegel.
- **18.12.:** YouTube Studio prüfen (Benachrichtigungen, E-Mail, youtube.com/features „Kanalstatus und Funktionen“) – seit 16.12. mittags fast keine Aufrufe mehr. Status: erledigt 19.12. (hat sich von selbst gelöst, verzögerte Ausspielung).
- **26.12.: erledigt** – Nutzer hat KRASS_IG_TOKEN und KLARTEXT_IG_TOKEN erneuert (frische Test-Sitzung: beide gültig, 60 Tage → ca. 24.02.2027). Erinnerung für 17.02.2027 geplant. Hinweis: Diese Dauersitzung hat noch den alten Wert in der Umgebung; schlägt Instagram hier fehl, für den Lauf den Ersatz-Token aus dem Scratchpad nehmen (nicht ins Repo).
- **26.12.:** Schwerpunkt YouTube (Nutzer). tagesbild.kompakt-Aufgaben (morgens, mittags, spät neu, Wochen-Check neu) pausiert. Offen: neuer YouTube-Kanal für das Nachrichtenformat (Nutzer legt Kanal an, dann OAuth-Zugang); Gewinnspiel-Idee für den Instagram-Account nicht automatisierbar (siehe Nachricht).
