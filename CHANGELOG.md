# Änderungsprotokoll

Alle nennenswerten Änderungen. Versionierung nach [SemVer](https://semver.org/lang/de/):
MAJOR.MINOR.PATCH (Fehlerbehebung/Doku → PATCH, neue Funktion → MINOR).

## 0.25.1 – 17.12.2026
### Behoben
- **Pause** schlug fehl („Action Pause is not supported“): Dann stoppt das Programm jetzt, merkt sich die Stelle und spielt beim Fortsetzen dort weiter (mit ein paar Sekunden Anlaufzeit)

## 0.25.0 – 17.12.2026
### Neu (Dienst)
- **Aufwecken aus dem Standby:** Antwortet ein Lautsprecher beim Abspielen nicht, weckt der Dienst den Raum über den Raumfeld-Host (Port 47365) und sucht seine neue Adresse – ohne Neustart des Dienstes

- Protokoll zeigt je Titel das Quellformat (Codec, Bitrate) und ob der Lautstärkeabgleich aktiv ist

### Behoben
- Nach dem Standby blieb die alte Lautsprecher-Adresse gespeichert („Verbindung verweigert“)
- Das Protokoll füllte sich alle 3 Sekunden mit derselben Fehlermeldung
- War der Lautsprecher weg, wurde die ganze Warteschlange Titel für Titel durchprobiert

## 0.24.1 – 10.12.2026
### Behoben
- Käfer wurde rot, wenn man in der Warteschlange einen Titel anklickte: der Hilfsprozess meldete dabei „Broken pipe“ (normal, weil der alte Stream absichtlich beendet wird). Diese Meldung erscheint jetzt als Hinweis ohne „ERROR“; echte yt-dlp-Fehler bleiben rot

## 0.24.0 – 10.12.2026
### Neu (Web-Oberfläche)
- **Farbschema-Umschalter** 🌓 in der Kopfzeile: automatisch (System) → hell → dunkel; die Wahl wird im Browser gemerkt
  und gilt auch für Anmeldeseite und Handbuch (das Handbuch-Fenster zieht live mit). Der Dunkelmodus per Systemeinstellung bestand schon, ließ sich aber nicht von Hand wählen
- Formularelemente und Scrollleisten folgen dem Schema (`color-scheme`)
- Handbuch: Hinweis zum Farbschema im Kapitel „Überblick“

## 0.23.0 – 10.12.2026
### Geändert (Web-Oberfläche, neues Layout)
- **Player oben**, daneben die **Warteschlange**; darunter die **Dienste nebeneinander** (YouTube, Tidal, Spotify, Meine Playlists).
  Der angeklickte Dienst wird groß, die anderen schrumpfen auf ihren Kopf (auf dem Handy untereinander); die Wahl wird im Browser gemerkt
- **Geräteauswahl** nur noch klein im Player (Anzeige); Wechseln unter ⚙ Einstellungen → Lautsprecher
- **Einstellungen** und **Konten** sind ein gemeinsames Fenster (⚙ oben rechts im Player) mit den Reitern Lautsprecher, Konten, Allgemein;
  „Speichern“ und „Dienst neu starten“ stehen immer sichtbar unten
- **Protokoll** als Fenster hinter dem Käfer 🐞; Fehlermeldungen erkennt man am rot umrandeten Käfer
- **Vorschaubild** des aktuellen Titels links vor dem Namen; meldet die Box kein Cover, wird bei YouTube-Titeln das YouTube-Vorschaubild genommen
  (`cover_ersatz` im Zustand, `quellen.youtube_vorschaubild`)
### Hinzugefügt
- **Handbuch** (? im Player): schwebendes Fenster (verschiebbar, Größe änderbar), das den Player nicht sperrt; mit Suche, Inhaltsverzeichnis und Bildern.
  Auch als eigene Seite unter `/handbuch` (nur angemeldet). Bilder entstehen mit `entwicklung/handbuch_bilder.py` aus der echten Oberfläche (Beispieldaten)
### Behoben
- „Alles kopieren“ im Protokoll-Fenster: Der Umweg ohne Zwischenablage-Schnittstelle (http) legte das Textfeld außerhalb des modalen Fensters ab,
  wo es gesperrt ist; es liegt jetzt im Fenster

## 0.22.0 – 10.12.2026
### Hinzugefügt
- **Eigene Playlists** (Web-Oberfläche, Karte „Eigene Playlists“): Playlists von YouTube (Favoriten oder Link), Tidal
  (inkl. „Meine Titel“) und Spotify zu einer Playlist zusammenfassen. Reihenfolge per ↑/↓, Bearbeiten, Löschen; gilt für
  alle Benutzer. Es werden nur **Verweise** gespeichert – neue Titel in den Playlists der Dienste kommen automatisch dazu
- Abspielen über `POST /api/playlist/abspielen` (`Zentrale.playlist_abspielen`): der erste ladbare Eintrag startet sofort,
  die übrigen werden im Hintergrund eingelesen und angehängt; gleiche Titel aus mehreren Playlists nur einmal; ist ein
  Eintrag nicht lesbar (z. B. Tidal nicht angemeldet), wird er übersprungen und in der Meldung genannt
- Mit „Zufällige Reihenfolge“ wird die Reihenfolge der Einträge gewürfelt; die später angehängten Titel werden gemischt.
  Der zuerst gestartete Eintrag ist in sich gemischt, aber nicht mit den anderen durchmischt
- Neue Einstellung `playlists` (geprüft beim Speichern: Namen gekürzt, unbekannte Dienste verworfen, Kennungen eindeutig)

## 0.21.2 – 08.12.2026
### Hinzugefügt
- Diagnose im Protokoll: Beim Start einer Wiedergabe steht dort, ob die Box `SetNextAVTransportURI` anbietet
  („Diagnose <Box>: SetNextAVTransportURI wird angeboten / wird NICHT angeboten“, mit Liste aller Aktionen).
  Grundlage für die Entscheidung, ob ein nahtloser Titelwechsel ohne Pause möglich ist. Am Abspielen ändert sich nichts

## 0.21.1 – 08.12.2026
### Behoben
- Gelöschte, private oder gesperrte YouTube-Titel („Video unavailable“, „Private video“) werden jetzt sofort übersprungen,
  ohne sie an den Lautsprecher zu geben. Vorher kostete jeder ca. 50 Sekunden Stille (Box wartete auf Daten)
- Endet ein Stream ohne ein einziges Byte, wartet der Player nicht mehr 45 Sekunden auf den Start, sondern geht gleich weiter

## 0.21.0 – 08.12.2026
### Geändert
- **Tidal:** Die Playlist-Auswahl ist jetzt eine Liste mit Vorschaubild („Briefmarke“) statt einer Aufklappliste.
  Klick wählt, erneuter Klick hebt die Wahl auf; ohne Bild erscheint ein Platzhalter (♥ bei „Meine Titel“, sonst ♪).
  Die Bild-Adresse kommt von `tidalapi` (`playlist.image`), ersatzweise aus der Bild-ID gebaut (`tidal.playlist_bild`)

## 0.20.0 – 08.12.2026
### Hinzugefügt
- **Lautstärkeabgleich** (Einstellungen → Stream, standardmäßig an): ffmpeg-Filter `loudnorm` (EBU R128, ca. −16 LUFS)
  gleicht unterschiedlich laut gemasterte Titel an, für alle Quellen. Gilt ab dem nächsten Titel; die Box-Lautstärke bleibt
- **„🔄 Dienst neu starten“** ist jetzt immer in den Einstellungen sichtbar (vorher erst nach einer Port-Änderung)
### Geändert
- Warteschlange: Zeilen heben beim Darüberfahren hervor, Hinweis „Titel anklicken, um direkt dorthin zu springen“
  (das Springen gab es schon, war aber kaum zu erkennen)

## 0.19.1 – 08.12.2026
### Behoben
- Die Seite sprang bei jedem Titelwechsel nach unten zur Warteschlange (`scrollIntoView` scrollte die ganze Seite mit);
  jetzt scrollt nur noch die Liste selbst
- Eine lange Fehlermeldung unter dem Player schob Tasten und Favoriten nach unten: Die Meldung hat jetzt eine feste Zeile
  (Rest per Tooltip)
- Favoriten mit und ohne Vorschaubild hatten unterschiedliche Höhe und saßen schief nebeneinander: jetzt einheitlich

## 0.19.0 – 08.12.2026
### Hinzugefügt
- **Protokoll kopieren:** Knopf „📋 Alles kopieren“ im Protokoll (Web-Oberfläche) legt das ganze Protokoll samt Kopfzeile
  (Version, Zeitpunkt) in die Zwischenablage. Funktioniert auch bei `http://<server>:<port>` (dort gibt es keine
  Zwischenablage-Schnittstelle, es wird ein Umweg genutzt); klappt auch das nicht, steht ein Hinweis zum Markieren da
### Behoben
- Fehlermeldungen der Box bei UPnP-Aktionen waren nach 300 Zeichen abgeschnitten, genau vor dem `errorCode` – die Ursache
  fehlte im Protokoll. Jetzt steht dort z. B. „Fehler 714: Ungültiger MIME-Typ“ (`upnp.upnp_fehlertext()`)

## 0.18.0 – 07.12.2026
### Hinzugefügt
- **Quelle (Dienst) in der Anzeige** (Web-Oberfläche): Unter dem Titel steht „Quelle: …“ für den laufenden Titel,
  neben der Überschrift „Warteschlange“ die Quelle(n) der ganzen Liste. Bei gemischten Warteschlangen trägt jeder
  Eintrag zusätzlich seine eigene Kennzeichnung. Werte: YouTube, YouTube Music (Link von `music.youtube.com`),
  Tidal, Spotify (über YouTube), Datei
- `Titel.dienst` (neues Feld, Standard leer), `Wiedergabe.dienste` / `dienst_aktuell`, im Zustand `dienste` und `dienst`
### Hinweis
- Bei Wiedergabe, die nicht über Raumfeld Remote gestartet wurde (Raumfeld-App, Spotify Connect), ist der Dienst
  unbekannt: dort steht weiter „andere Quelle“ im Status, keine Kennzeichnung
- Desktop-Programm (`gui.py`) noch ohne diese Anzeige

## 0.17.0 – 07.12.2026
### Hinzugefügt
- **Favoriten mit Namensvorschlag und Vorschaubild** (Web-Oberfläche): „☆ Als Favorit“ sucht zuerst den Namen der
  Playlist und ihr Bild (sonst Titel und Bild des ersten Videos, bei einem Suchbegriff der Suchbegriff selbst).
  Der Name ist in einem Dialog vorbelegt und frei änderbar; findet sich nichts Sinnvolles, bleibt das Feld leer.
  Favoriten zeigen ihr Bild als kleine Briefmarke (28 px); ältere Favoriten ohne Bild funktionieren unverändert
- Neue API: `POST /api/favorit/vorschlag` (`quellen.favorit_vorschlag()`, nutzt `yt-dlp -J --flat-playlist`)
### Hinweis
- Das Bild wird vom Browser direkt von YouTube geladen (Adresse im Favoriten gespeichert, ohne Referrer). Ohne
  Internet im Büro-PC bleibt es weg, der Favorit funktioniert trotzdem
- Spotify- und Tidal-Links: kein Vorschlag (yt-dlp kennt sie nicht), Name wie bisher selbst wählen
- Desktop-Programm (`gui.py`) noch ohne diese Funktion

## 0.16.1 – 03.12.2026
### Geändert
- **README neu gegliedert** für Einsteiger: Teil 1 „Einrichten auf dem Server“ Schritt für Schritt (Setup-Datei bei
  GitHub finden und herunterladen, Windows-Warnungen, Installations-Assistent, Passwort, Lautsprecher, Adresse
  weitergeben, Update), Teil 2 „Bedienung im Browser“, „Hilfe bei Problemen“; Technisches gesammelt im Abschnitt
  „Für Administratoren“
### Behoben
- Browser zeigten nach einem Update teils noch die alte Oberfläche: Seiten und API-Antworten werden jetzt nicht mehr
  zwischengespeichert (`Cache-Control: no-store`)

## 0.16.0 – 03.12.2026
### Hinzugefügt
- **Geräte ausblenden:** Knopf 🚫 neben „Suchen“; ausgeblendete Geräte (erkannt an ihrer UPnP-Kennung, auch nach
  Portwechsel) erscheinen nicht mehr in der Liste; wieder einblenden unter ⚙ Einstellungen → Ausgeblendete Geräte
- Diagnose: einmal pro Titel steht im Protokoll, welche Position/Länge die Box selbst meldet
### Behoben
- Fortschrittsbalken blieb bei eigenen Streams leer: Meldete die Box eine Länge, aber eine stehende Position (0:00),
  wurden ihre Werte statt der eigenen Messung verwendet (vermutete Ursache). Jetzt gilt bei eigenen Streams die
  eigene Messung, die Box-Position nur, wenn sie sich wirklich bewegt.

## 0.15.0 – 20.11.2026
### Hinzugefügt
- **Kontrollanzeige** unter dem Titel: grün pulsierend = Box spielt und Daten fließen (übertragene Menge),
  gelb = Problem (Box antwortet nicht, keine Daten seit 15 s, Box startet nicht), grau = startet/wartet
- **Fortschritt bei eigenen Streams:** Länge aus den Titeldaten, Position aus eigener Zeitmessung (Pausen abgezogen) –
  die Box kennt bei Live-Streams keine Länge
### Behoben
- Leerer Fortschrittsbalken wurde angezeigt, obwohl er ausgeblendet sein sollte (CSS überschrieb `hidden`)
- Sonderzeichen in Titeln („�“): yt-dlp gibt jetzt UTF-8 aus (`--encoding utf-8`)

## 0.14.1 – 20.11.2026
### Geändert
- Erster Titel startet früher: Steht er im Link (`watch?v=…`), wird er schon während des Einlesens der Playlist
  vorbereitet; der nächste Titel wird jeweils parallel zum aktuellen vorbereitet (auch ⏭ geht dadurch schneller)
- Anzeige „⏳ Titel wird vorbereitet …“ statt „Spielt“, solange der Titel noch nicht bereit ist

## 0.14.0 – 20.11.2026
### Hinzugefügt
- **Was läuft gerade:** Die Web-Oberfläche liest bei der Box aus, was spielt (Titel, Interpret, Album, Cover,
  Position/Dauer) – auch bei Wiedergabe aus der Raumfeld-App. Abfrage alle 3 s, nur solange jemand die Seite offen hat.
- Bei Wiedergabe aus anderer Quelle steuern ⏮ ⏯ ⏹ ⏭ direkt die Box (UPnP Previous/Pause/Play/Stop/Next)
### Geändert
- Ruhezeiten stoppen jetzt auch Wiedergaben, die nicht über den Dienst gestartet wurden

## 0.13.0 – 20.11.2026
### Hinzugefügt
- **Port-Suche für bekannte Boxen:** Antwortet eine gemerkte oder fest eingetragene Box nicht mehr, sucht der Dienst
  sie am selben Host unter neuem Port (49152–65535, erkannt an derselben Geräte-UUID) und ersetzt die Adresse
  automatisch. Nach einem erfolglosen Versuch 10 Minuten Pause für diese Adresse.

## 0.12.0 – 20.11.2026
### Geändert
- **Schnellerer Start:** Große Playlists starten nach den ersten 25 Titeln, der Rest wird im Hintergrund nachgeladen
- **Schnellerer Titelstart:** yt-dlp ermittelt die Titeldaten vorab (den nächsten Titel schon während der aktuelle
  läuft); beim Abspielen entfällt dann die langsame Auswertung der YouTube-Seite. Gilt für Dienst und Desktop-Programm.

## 0.11.1 – 20.11.2026
### Behoben
- Dienst fand Lautsprecher im anderen Netz (VPN) nicht, die Einzelplatz-Variante schon: Diese fragt die zuletzt
  benutzte und fest eingetragene Box direkt ab, statt nur zu suchen. Der Dienst übernimmt diese Adressen jetzt beim
  ersten Start (gemeinsame und alle Benutzer-Einstellungen) und merkt sich künftig jedes gefundene Gerät
- Protokoll meldet gemerkte Geräte, die nicht antworten

## 0.11.0 – 20.11.2026
### Hinzugefügt
- **Tidal** in der Web-Oberfläche: Anmeldung per Code (link.tidal.com), Playlists, „Meine Titel“, Suche nach
  Interpret/Titel und Tidal-Links; Ton direkt von Tidal (FLAC oder AAC), auf den Boxen als MP3.
  Nutzt die inoffizielle Schnittstelle (`tidalapi`) – kann jederzeit brechen.
- Bereich **🔑 Konten**: YouTube, Spotify und Tidal an einer Stelle; Zugänge bleiben dauerhaft gespeichert
### Geändert
- YouTube- und Spotify-Anmeldung aus den Einstellungen in den Bereich „Konten“ verschoben

## 0.10.0 – 20.11.2026
### Hinzugefügt
- **Ports einstellbar**: Web-Oberfläche und Stream unter ⚙ Einstellungen → Ports, Knopf „Dienst jetzt neu starten“
  (Seite springt danach auf den neuen Port); Installer fragt den Port ab (lautlos: `/WEBPORT=nnnn`)
- Diagnose der Suche im Protokoll: angefragte Adressen, antwortende Geräte, Sendefehler (fehlende Route)
### Geändert
- Standard-Port der Web-Oberfläche **8766** statt 8080 (8080 ist oft schon belegt); bei Updates wird 8080 ersetzt
- Firewall: eine Programmregel „Raumfeld Remote Dienst“ statt zwei Port-Regeln
### Behoben
- Lautsprecher in anderen Netzen wurden vom Dienst nicht gefunden: Die Windows-Firewall verwarf die UDP-Antworten,
  weil es für den Dienst keine Programmfreigabe gab (wahrscheinliche Ursache, siehe HANDOVER)
- Nach dem Speichern geänderter Netze startet die Suche sofort

## 0.9.2 – 20.11.2026
### Geändert
- README: direkter Link zur Setup-EXE (Releases) und neuer Abschnitt „Setup-EXE selbst bauen“
  (GitHub Actions, Artifact `RaumfeldRemote-Setup`, lokale Schritte mit PyInstaller + Inno Setup)

## 0.9.1 – 20.11.2026
### Geändert
- README nach Büro- und Einzelplatz-Variante gegliedert, Projektstand aktualisiert
- HANDOVER: Kurzüberblick, GitHub-Stand, Architektur und offene Punkte auf aktuellen Stand gebracht

## 0.9.0 – 20.11.2026
### Hinzugefügt
- **Spotify in der Web-Oberfläche**: gemeinsames Konto (Client-ID + Anmeldung per eingefügter Rückruf-Adresse),
  Playlists auf einem Raumfeld-Lautsprecher (über YouTube-Suche, normale Warteschlange) oder per Spotify Connect
  inkl. Steuerung; Ruhezeiten sperren Spotify und pausieren Connect
- **Releases**: Bei jedem Stand auf `main` legt der Workflow ein Release `vX.Y.Z` mit der Setup-EXE an
### Geändert
- README: Hinweis, dass `installieren.bat`/`start.bat` nur die Einzelplatz-Variante sind

## 0.8.0 – 20.11.2026
### Hinzugefügt
- **Zentraler Dienst mit Web-Oberfläche** für den Mehrbenutzer-Betrieb im Büro (`raumfeld_remote/zentrale.py`,
  `web.py`, `dienst.py`, `web/*.html`):
  - Zugang mit gemeinsamem Passwort (PBKDF2), Ersteinrichtung nur direkt am Server, Sperre nach Fehlversuchen
  - eine gemeinsame Wiedergabe und Warteschlange pro Lautsprecher, für alle sichtbar; mehrere Lautsprecher parallel
  - **Ruhezeiten** (Wochentage + Uhrzeit, auch über Mitternacht): stoppt laufende Musik, sperrt Abspielen
  - zentrale Einstellungen (Netze, Geräte, Favoriten, Bitrate, YouTube-`cookies.txt`) für alle
  - Protokoll in der Oberfläche; tägliches automatisches `yt-dlp`-Update
- **Installer** (Inno Setup, `installer/`): Programm für alle Benutzer, Windows-Dienst (WinSW), Firewall-Regeln
  8080/8765, abgesicherter Datenordner, Startmenü-Eintrag; lautlose Installation möglich
- GitHub-Workflow baut `RaumfeldRemote-Setup-x.y.z.exe` und testet Installation, Dienst, Web-Oberfläche und
  Deinstallation auf einem Windows-Runner
### Geändert
- `Wiedergabe` (player.py): Stream-Präfix pro Wiedergabe, damit mehrere Lautsprecher sich den Stream-Server teilen;
  Warteschlange abfragbar, Sprung zu einem Titel
- Datenordner per Umgebungsvariable `RAUMFELD_REMOTE_DATEN` wählbar

## 0.7.0 – 19.11.2026
### Behoben
- Kein Ton bei YouTube: `yt-dlp` konnte die JavaScript-Aufgaben von YouTube nicht lösen („Signature/n challenge
  solving failed“, „Requested format is not available“). Jetzt wird die JavaScript-Laufzeit **deno** genutzt
  (`--js-runtimes deno:<Pfad>`)
### Hinzugefügt
- `start.bat` lädt `deno.exe` in den Ordner `tools` und aktualisiert als Administrator `tools\yt-dlp.exe` (`-U`)
- Windows-Paket aus GitHub Actions enthält `deno.exe`
- Reiter Einstellungen zeigt, ob deno gefunden wurde; Hinweis im Protokoll, wenn es fehlt

## 0.6.0 – 19.11.2026
### Hinzugefügt
- Aufklappbares Live-Protokoll unten im Fenster („▸ Protokoll anzeigen“), Hinweis „(Fehler!)“ bei zugeklapptem Protokoll
- Protokolliert werden zusätzlich: UPnP-Befehle an den Lautsprecher mit Ergebnis, Zustandswechsel des Lautsprechers,
  alle Statusmeldungen
### Geändert
- Fehlerausgaben von `yt-dlp`/`ffmpeg` werden zeilenweise mitgelesen (Kennzeichnung, welches Programm meldet)
- Neues Modul `protokoll.py` bündelt das Protokoll (Datei + Anzeige)

## 0.5.0 – 19.11.2026
### Hinzugefügt
- Stream-Protokoll `%APPDATA%\RaumfeldRemote\stream.log`: Abrufe der Lautsprecher, gesendete Datenmenge und
  Fehlermeldungen von `yt-dlp`/`ffmpeg` (wurden bisher verworfen); Schaltfläche „Stream-Protokoll öffnen“
- Meldung in der Statuszeile, wenn der Lautsprecher den Stream 10 Sekunden nach dem Start nicht abgerufen hat
- README: Abschnitt zur Fehlersuche „Anzeige läuft, aber nichts zu hören“
- `start.bat` legt die Firewall-Regel „Raumfeld Remote“ (TCP 8765–8814, Privat/Domäne) an, wenn sie fehlt
  und `start.bat` als Administrator läuft

## 0.4.1 – 19.11.2026
### Behoben
- `start.bat`: Downloads deutlich schneller – nutzt `curl.exe` (mit Fortschrittsbalken), sonst PowerShell ohne
  bremsende Fortschrittsanzeige; Entpacken von ffmpeg ebenfalls ohne Fortschrittsanzeige
- `start.bat`: korrekte Größenangabe für ffmpeg (ca. 200 MB statt 100 MB)

## 0.4.0 – 19.11.2026
### Hinzugefügt
- Terminalserver-Betrieb: Einstellungen „für alle Benutzer“ (`%PROGRAMDATA%\RaumfeldRemote`, anderer Ort per
  `RAUMFELD_REMOTE_GEMEINSAM`), Schaltfläche „Für alle Benutzer speichern“; geteilt werden Netze, Lautsprecher,
  Favoriten, Konten (inkl. Spotify-Anmeldung) und Stream-Optionen
- Benutzereinstellungen speichern nur noch selbst geänderte Werte (gemeinsame Werte werden nicht überdeckt)
- Stream-Server weicht bei belegtem Port automatisch auf den nächsten freien aus (mehrere Sitzungen gleichzeitig)
- `start.bat` prüft Python, `.venv`, Pakete, `yt-dlp` und `ffmpeg` und installiert Fehlendes nach
- Windows-Build testet zusätzlich `start.bat` von einem frischen Stand aus
- Startfehler werden nicht mehr verschluckt: Meldungsfenster und Protokoll `%APPDATA%\RaumfeldRemote\fehler.log`
### Geändert
- Firewall-Befehl gilt für den Port-Bereich 8765–8814 und die Profile „Privat“ und „Domäne“
- Spotify-Token: Schreibfehler (z. B. gemeinsames Token ohne Schreibrechte) führen nicht mehr zum Abbruch

## 0.3.0 – 19.11.2026
### Hinzugefügt
- Lautsprechersuche über Netzgrenzen (Router/VPN): Einstellung „Weitere Netze“ (z. B. `192.168.20.0/24`);
  dorthin wird die SSDP-Anfrage per Unicast an jede Adresse geschickt
- Manuell eingetragene Geräte-URLs werden gespeichert und bei jeder Suche erneut abgefragt,
  ebenso der zuletzt benutzte Lautsprecher
### Geändert
- Hinweistext bei „Nichts gefunden“ nennt die neue Einstellung

## 0.2.0 – 19.11.2026
### Hinzugefügt
- GitHub-Actions-Workflow „Windows-Build“: baut auf Windows `RaumfeldRemote.exe` (PyInstaller), legt `yt-dlp.exe` und
  `ffmpeg.exe` in den Ordner `tools` und stellt alles als Zip zum Download bereit; inklusive Import- und Starttest
- README: Schnellstart mit der fertigen .exe
### Geändert
- `installieren.bat` bevorzugt den Python-Launcher `py`
- `.gitattributes`: `.bat`-Dateien mit Windows-Zeilenenden (CRLF)

## 0.1.1 – 19.11.2026
### Hinzugefügt
- `CLAUDE.md`: Arbeitsanweisungen für Claude (token-sparendes Vorgehen, Code-Regeln, Pflichtschritte)
- `HANDOVER.md`: Übergabedokument mit Stand, Entscheidungen, Teststand und offenen Punkten
### Geändert
- Projekt erstmals ins Git-Repository eingepflegt
- README um Abschnitte „Projektstand“ und „Projektdokumente“ ergänzt
- Versionsnummer auf 0.1.1

## 0.1.0 – erste Version
- Windows-11-Oberfläche (customtkinter) mit Lautsprechersuche per SSDP über alle Netzwerkadapter
- Lautstärkeregler (UPnP RenderingControl) mit Auslesen des aktuellen Werts
- YouTube / YouTube Music: Links, Playlists, Suchbegriffe, lokale Dateien, Favoriten
- Konten: YouTube über Browser-Cookies oder cookies.txt, Spotify per OAuth (PKCE)
- Spotify: Wiedergabe über Spotify Connect oder ersatzweise über YouTube-Suche
- Transport: Zurück / Pause / Stop / Weiter
