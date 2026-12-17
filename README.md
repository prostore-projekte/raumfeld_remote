# Raumfeld Remote

Mit Raumfeld Remote steuert das ganze Büro die Raumfeld-Lautsprecher (z. B. Teufel Stereo Cubes) **im Browser** –
ohne Raumfeld-App. Musik kommt von YouTube / YouTube Music, Spotify oder Tidal.

So funktioniert es: Das Programm wird **einmal auf dem Server** installiert. Danach öffnen alle Kolleginnen und
Kollegen einfach eine Adresse im Browser (auch am Handy) – auf den Arbeitsplätzen wird nichts installiert.

**Version:** 0.16.1 · Änderungen siehe [CHANGELOG.md](CHANGELOG.md)

**Inhalt**
- [Teil 1: Einrichten auf dem Server](#teil-1-einrichten-auf-dem-server-einmalig-durch-die-it) – einmalig, durch die IT
- [Teil 2: Bedienung im Browser](#teil-2-bedienung-im-browser-für-alle) – für alle
- [Hilfe bei Problemen](#hilfe-bei-problemen)
- [Für Administratoren: technische Details](#für-administratoren-technische-details)

---

## Teil 1: Einrichten auf dem Server (einmalig, durch die IT)

Du brauchst: einen Windows-Server oder -PC, der dauerhaft läuft und die Lautsprecher im Netzwerk erreicht
(z. B. den Terminalserver), und ein **Administrator-Konto** auf diesem Rechner. Alle Schritte direkt **am Server**
(bzw. per Remotedesktop auf dem Server) ausführen.

### Schritt 1: Setup-Datei herunterladen
1. Auf dem Server den Browser öffnen und diese Adresse aufrufen:
   **<https://github.com/prostore-projekte/raumfeld_remote/releases/latest>**
2. Es erscheint eine Seite mit der Überschrift **„Raumfeld Remote v…“** (die neueste Version).
3. Auf dieser Seite nach unten scrollen bis zum Bereich **„Assets“**.
   Falls dort nur eine Zahl steht (z. B. „Assets 3“), einmal darauf klicken, damit die Liste aufklappt.
4. Auf die Datei **`RaumfeldRemote-Setup-…exe`** klicken (z. B. `RaumfeldRemote-Setup-0.16.1.exe`).
   Der Download startet.
   - ⚠️ **Nicht** „Source code (zip)“ oder „Source code (tar.gz)“ nehmen – das ist der Programmcode, kein Installer.
   - Falls der Browser fragt, ob die Datei behalten werden soll: **„Behalten“** wählen
     (in Edge über die drei Punkte neben dem Download).
5. Die Datei liegt danach im Ordner **Downloads**.

### Schritt 2: Installieren
1. Im Ordner **Downloads** die Datei `RaumfeldRemote-Setup-…exe` doppelt anklicken.
2. Windows fragt **„Möchten Sie zulassen, dass durch diese App Änderungen an Ihrem Gerät vorgenommen werden?“** → **Ja**.
   (Fragt Windows nach einem Administrator-Kennwort, dieses eingeben.)
3. Erscheint eine blaue Meldung **„Der Computer wurde durch Windows geschützt“**: auf **„Weitere Informationen“**
   und dann auf **„Trotzdem ausführen“** klicken. (Die Datei ist nicht digital signiert – das ist bei diesem Programm normal.)
4. Der Installations-Assistent startet:
   - **Zielordner:** einfach **Weiter** (Standard: `C:\Program Files\RaumfeldRemote`).
   - **Port der Web-Oberfläche:** **8766** stehen lassen und **Weiter**. (Nur ändern, wenn die IT es sagt.)
   - **Installieren** klicken und warten (ca. 1 Minute).
   - Auf der letzten Seite den Haken bei **„Web-Oberfläche öffnen und Passwort festlegen“** gesetzt lassen und
     **Fertigstellen** klicken.

Der Installer richtet alles Nötige selbst ein: das Programm, einen Windows-Dienst (startet automatisch mit dem
Server), die Freigabe in der Windows-Firewall und einen Startmenü-Eintrag „Raumfeld Remote“.

### Schritt 3: Gemeinsames Passwort festlegen
1. Nach der Installation öffnet sich im Browser die Seite **„Raumfeld Remote einrichten“**.
   (Falls nicht: im Startmenü **„Raumfeld Remote“** anklicken oder im Browser `http://localhost:8766` eingeben.)
2. Ein **Passwort** ausdenken (mindestens 8 Zeichen), zweimal eingeben und **Speichern** klicken.
   Mit diesem Passwort melden sich später **alle** im Büro an.
3. Danach erscheint die Bedienoberfläche.

Hinweis: Das Passwort lässt sich aus Sicherheitsgründen nur **direkt am Server** zum ersten Mal festlegen.

### Schritt 4: Lautsprecher finden
1. Oben in der Oberfläche auf **🔍 Suchen** klicken und kurz warten.
2. Der gewählte Lautsprecher steht klein oben im Player. Ändern: **⚙ → Lautsprecher** (dort auch **🔍 Suchen**) – dort sollten die Lautsprecher stehen (z. B. „Speaker Büro“).
3. **Stehen die Lautsprecher nicht in der Liste**, weil sie in einem anderen Netz hängen (z. B. über VPN):
   - Oben rechts im Player **⚙ Einstellungen** öffnen (Reiter **Lautsprecher**) → bei **„Weitere Netze für die Suche“** das Netz der Lautsprecher eintragen,
     z. B. `192.168.20.0/24` → **Einstellungen speichern**. Die Suche startet dann von selbst.
   - Hilft das nicht: unter **⚙ Einstellungen → „Gerät per URL hinzufügen“** die Geräte-Adresse der Box eintragen
     (sieht etwa so aus: `http://192.168.20.145:54631/….xml`; die IT kennt sie bzw. sie steht im Protokoll).
4. **Falsche Geräte in der Liste** (z. B. ein Fernseher): das Gerät auswählen und auf **🚫** neben „Suchen“ klicken.
   Es verschwindet für alle aus der Liste (rückgängig unter ⚙ Einstellungen → „Ausgeblendete Geräte“).

### Schritt 5: Optional einstellen
Alles im Fenster **⚙ Einstellungen** (oben rechts im Player), gilt für alle:
- **⚙ Einstellungen → Ruhezeiten:** z. B. Montag bis Freitag 21:00–07:00 – dann wird laufende Musik automatisch
  gestoppt und Abspielen gesperrt. **+ Ruhezeit hinzufügen**, Tage anhaken, Zeiten eintragen, **Einstellungen speichern**.
- **Konten (Reiter in den Einstellungen):** Anmeldung bei YouTube, Spotify und Tidal (nur nötig, wenn ihr eigene Playlists/Konten nutzen wollt).
  Siehe [Konten einrichten](#konten-einrichten-spotify-tidal-youtube).

### Schritt 6: Adresse an die Kolleginnen und Kollegen geben
Alle anderen öffnen im Browser: **`http://SERVERNAME:8766`**
- `SERVERNAME` durch den Namen des Servers ersetzen. Den Namen findest du am Server unter
  **Start → Einstellungen → System → Info → Gerätename** (z. B. `TS01` → Adresse `http://TS01:8766`).
- Funktioniert der Name nicht, geht auch die IP-Adresse des Servers, z. B. `http://192.168.10.19:8766`.
- Tipp: Die Adresse als **Lesezeichen** speichern lassen. Dazu das Passwort aus Schritt 3 weitergeben.

### Später: Update auf eine neue Version
Genau wie Schritt 1 und 2: die neueste `RaumfeldRemote-Setup-…exe` herunterladen und ausführen.
Einstellungen, Passwort, Lautsprecher und Konten **bleiben erhalten**. Die Seite im Browser zeigt danach sofort die
neue Version (die Versionsnummer steht oben neben dem Titel).

### Deinstallieren
**Start → Einstellungen → Apps → Installierte Apps → „Raumfeld Remote“ → Deinstallieren.**
Die Einstellungen in `C:\ProgramData\RaumfeldRemote` bleiben dabei erhalten (für eine spätere Neuinstallation).

---

## Teil 2: Bedienung im Browser (für alle)

### Anmelden
1. Im Browser die Adresse öffnen, die du von der IT bekommen hast (z. B. `http://TS01:8766`).
2. Das gemeinsame **Passwort** eingeben → **Anmelden**. Der Browser bleibt 30 Tage angemeldet.

### Musik abspielen (YouTube / YouTube Music)
1. Oben in der Liste den **Lautsprecher** wählen.
2. Bei YouTube oder YouTube Music das gewünschte Lied oder die Playlist öffnen und die **Adresse aus der Adresszeile
   kopieren** (z. B. `https://music.youtube.com/watch?v=…`). Alternativ einfach einen **Suchbegriff** eintippen,
   z. B. „Queen Bohemian Rhapsody“.
3. Den Link bzw. Suchbegriff in das Feld **„Abspielen (YouTube / YouTube Music)“** einfügen und **▶ Abspielen** klicken.
4. Kurz warten: Zuerst steht dort **„⏳ Titel wird vorbereitet …“** (ca. 10 Sekunden), dann **„Box startet …“**,
   dann läuft die Musik. Bitte in dieser Zeit **nicht** auf ⏭ drücken – sonst beginnt das Warten von vorn.
- **Nur diesen Titel:** Bei einem Link aus einer Playlist nur das eine Lied spielen.
- **Zufällige Reihenfolge:** Playlist gemischt abspielen.
- **Eigene Playlists:** Karte „Eigene Playlists“ → „Neue Playlist“: Name vergeben und Playlists von YouTube, Tidal und Spotify hinzufügen, Reihenfolge mit ↑/↓. Abspielen mit „▶“. Neue Titel in den Original-Playlists kommen automatisch dazu.
- **Lautstärkeabgleich:** Einstellungen → Stream. Gleicht laute und leise Titel aneinander an. Bei Bedarf abschalten.
- **Dienst neu starten:** Einstellungen → „🔄 Dienst neu starten“.
- **Protokoll kopieren:** Oben rechts im Player auf den Käfer **🐞** klicken, dann „📋 Alles kopieren“ drücken und den Text zum Beispiel in eine E-Mail einfügen – so lassen sich Fehler schnell weitergeben.
- **Handbuch:** Oben rechts im Player auf **?** klicken. Das Handbuch öffnet sich als kleines Fenster, das den Player nicht verdeckt (verschiebbar), mit Suche und Bildern. Als eigene Seite: `/handbuch`.
- **Farbschema (ab 0.24.0):** Knopf 🌓 oben neben „Abmelden“ – automatisch (System), hell oder dunkel; wird im Browser gemerkt.
- **Aufbau der Seite (ab 0.23.0):** Oben der Player (mit Vorschaubild, gewähltem Lautsprecher und den Symbolen 🐞 ⚙ ?) und daneben die Warteschlange; darunter die Dienste YouTube, Tidal, Spotify und „Meine Playlists“ nebeneinander – der angeklickte wird groß, die anderen werden klein.
- **Quelle:** Unter dem Titel steht, von welchem Dienst er kommt (YouTube, YouTube Music, Tidal, Spotify über YouTube, Datei); neben „Warteschlange“ steht die Quelle der ganzen Liste. Bei Wiedergabe aus der Raumfeld-App ist der Dienst nicht bekannt.
- **☆ Als Favorit:** Speichert den Link als Knopf zum schnellen Wiederabspielen (für alle sichtbar). Der Name der Playlist und ihr kleines Bild werden automatisch vorgeschlagen; den Namen kannst du ändern. Findet sich kein passender Name, wählst du selbst einen. (Bei Spotify- und Tidal-Links gibt es keinen Vorschlag.)

### Was die Anzeige bedeutet
Unter dem Titel steht ein farbiger Punkt:
- 🟢 **grün, pulsierend – „Box spielt · Daten fließen“:** alles in Ordnung.
- ⚪ **grau – „Titel wird vorbereitet“ / „Box startet“:** bitte kurz warten.
- 🟡 **gelb:** es gibt ein Problem (z. B. „Lautsprecher antwortet nicht“) – siehe [Hilfe bei Problemen](#hilfe-bei-problemen).

Der blaue **Balken** zeigt, wie weit das Lied ist (z. B. `1:23 / 3:45`).
Läuft Musik aus der Raumfeld-App, zeigt die Seite das ebenfalls an (mit „andere Quelle“).

### Steuern
- **⏮ ⏯ ⏹ ⏭:** zurück, Pause/Weiter, Stopp, nächstes Lied.
- **Lautstärke:** mit dem Schieberegler.
- **Warteschlange:** Klick auf einen Titel springt direkt dorthin.
- Alle sehen dasselbe: Was eine Person startet, sehen und steuern alle anderen auch.
- Während einer **Ruhezeit** ist Abspielen gesperrt (oben erscheint ein Hinweis).

### Spotify und Tidal
Sind die Konten eingerichtet (siehe Teil 1, Schritt 5), gibt es eigene Bereiche **Spotify** und **Tidal**:
Playlist auswählen (bei Tidal auch Suchbegriff oder Link möglich) → **▶ Abspielen**.

---

## Hilfe bei Problemen

**Lautsprecher im Standby:** Beim Abspielen weckt der Dienst den Raum selbst auf und sucht seine neue Adresse. Das kann bis zu etwa 20 Sekunden zusätzlich dauern.

**Die Seite lässt sich nicht öffnen.**
Adresse prüfen (`http://` am Anfang, `:8766` am Ende). Am Server prüfen, ob der Dienst läuft:
Start → `services.msc` → „Raumfeld Remote“ → Status „Wird ausgeführt“ (sonst rechte Maustaste → **Starten**).

**Der Lautsprecher fehlt in der Liste.**
🔍 Suchen klicken und 10 Sekunden warten. Hilft das nicht: siehe Teil 1, Schritt 4.
War die Box ausgeschaltet oder neu gestartet, findet das Programm sie meist bei der nächsten Suche von selbst wieder
(das kann bis zu 30 Sekunden dauern).

**Es ist nichts zu hören / der Punkt ist gelb.**
1. Ist der richtige Lautsprecher gewählt? Ist die Lautstärke über 0?
2. Ist gerade eine Ruhezeit?
3. ⏹ Stopp und erneut ▶ Abspielen.
4. Hilft das nicht: oben im Player den Käfer **🐞** öffnen und das Protokoll mit „📋 Alles kopieren“ (oder einen Screenshot) an die IT schicken.

**Passwort vergessen.** Siehe [Für Administratoren](#passwort-vergessen).

---

## Für Administratoren: technische Details

### Was der Installer einrichtet
- Programm in `C:\Program Files\RaumfeldRemote` inkl. `yt-dlp`, `ffmpeg`, `deno`
- Windows-Dienst **„Raumfeld Remote“** (WinSW, Konto SYSTEM, Autostart, Neustart bei Absturz)
- Firewall-Regel **„Raumfeld Remote Dienst“** für das Programm (eingehend, Profile Domäne/Privat) – gilt für
  Web-Oberfläche, Stream an die Lautsprecher (TCP 8765) und die Antworten der Lautsprecher bei der Suche
- Datenordner `C:\ProgramData\RaumfeldRemote` (nur SYSTEM und Administratoren): `dienst.json` (Einstellungen,
  Passwort-Hash), `cookies.txt`, `spotify_token.json`, `tidal_sitzung.json`, `stream.log` (Protokoll), `logs\`
- Startmenü-Eintrag „Raumfeld Remote“ für alle Benutzer
- `yt-dlp` wird beim Start des Dienstes und danach täglich automatisch aktualisiert

**Lautlos installieren** (Softwareverteilung): `RaumfeldRemote-Setup-x.y.z.exe /VERYSILENT /SUPPRESSMSGBOXES`
(anderer Port: zusätzlich `/WEBPORT=9000`).

Wichtig: **nicht** den Quellcode-Download mit `installieren.bat`/`start.bat` verwenden – das ist die alte
Einzelplatz-Variante (siehe unten) und richtet keinen Dienst ein.

### Port ändern
**⚙ Einstellungen → Ports** → speichern → **Dienst jetzt neu starten**. Nach ca. 15 Sekunden springt die Seite auf den
neuen Port; die Startmenü-Verknüpfung passt sich an. Die Firewall-Regel gilt für das Programm, also auch für neue Ports.

### Lautsprecher in anderen Netzen (VPN/Router)
- Die normale Suche (SSDP-Multicast) erreicht nur das eigene Netz. Für weitere Netze (⚙ Einstellungen → Lautsprecher → Netzwerk)
  fragt der Dienst jede Adresse einzeln an. Im Protokoll steht, wie viele Adressen angefragt wurden und welche
  geantwortet haben. Raumfeld-Boxen haben im bisherigen Test über VPN **nicht** darauf geantwortet.
- Deshalb merkt sich der Dienst jedes gefundene oder per URL eingetragene Gerät und fragt es bei jeder Suche direkt ab.
  Beim ersten Start übernimmt er auch die Geräte, die sich die Einzelplatz-Variante gemerkt hat.
- Raumfeld-Boxen wechseln nach einem Neustart offenbar den Port ihrer Geräte-Adresse. Antwortet eine gemerkte Box
  nicht mehr, sucht der Dienst sie am selben Rechner unter neuem Port (Ports 49152–65535, bis ca. 30 s) und trägt die
  neue Adresse automatisch ein.

### Konten einrichten (Spotify, Tidal, YouTube)
Alle unter **⚙ Einstellungen → Konten** in der Web-Oberfläche; jeweils **ein gemeinsames Konto für alle**, der Zugang bleibt gespeichert.

**YouTube** (optional, z. B. für eigene Playlists): eine `cookies.txt` (Netscape-Format, z. B. mit der
Browser-Erweiterung „Get cookies.txt LOCALLY“ exportiert) hochladen.

**Spotify:**
1. Auf [developer.spotify.com/dashboard](https://developer.spotify.com/dashboard) eine App anlegen, als Redirect-URI
   `http://127.0.0.1:8888/callback` eintragen, die **Client-ID** kopieren.
2. 🔑 Konten → **Spotify**: Client-ID speichern, **„Bei Spotify anmelden“**.
3. Nach der Anmeldung zeigt der Browser „Seite nicht erreichbar“ (`127.0.0.1:8888`) – das ist richtig. Die komplette
   Adresse aus der Adresszeile kopieren, einfügen, **„Anmeldung abschließen“**.
4. Abspielen: **auf dem Raumfeld-Lautsprecher** (Titelnamen von Spotify, Ton über die YouTube-Suche – Spotify-Ton
   ist kopiergeschützt) oder per **Spotify Connect** (Spotify spielt selbst, nach Kenntnisstand Premium nötig).

**Tidal** (Tidal-Abo nötig):
1. 🔑 Konten → **Tidal** → **„Bei Tidal anmelden“**. Es öffnet sich `link.tidal.com` mit einem Code (geht auch am
   Handy): bei Tidal anmelden und bestätigen. Die Web-Oberfläche merkt die Anmeldung von selbst.
2. Der Ton kommt **direkt von Tidal** (FLAC oder AAC, an die Boxen als MP3).
3. **Wichtig:** Genutzt wird die **inoffizielle** Tidal-Schnittstelle (Bibliothek `tidalapi`). Sie kann sich jederzeit
   ändern, und die Nutzung verstößt vermutlich gegen Tidals Nutzungsbedingungen. Mit einem echten Konto noch
   **nicht getestet**.

Ruhezeiten gelten auch für Spotify (Connect wird pausiert), Tidal und Wiedergaben aus der Raumfeld-App.

### Passwort vergessen
Als Administrator `C:\ProgramData\RaumfeldRemote\dienst.json` öffnen, den Wert `passwort_hash` leeren (`""`),
Dienst neu starten (`services.msc` → „Raumfeld Remote“ → Neu starten) und am Server `http://localhost:8766`
öffnen – dort ein neues Passwort festlegen.

### Wo kommt die Setup-EXE her? (selbst bauen)
Normalerweise nicht nötig. Die Setup-EXE wird von GitHub Actions (Workflow **Windows-Build**, Job `dienst-installer`,
Datei `.github/workflows/windows-build.yml`) auf einem Windows-Rechner gebaut, dort probehalber installiert, geprüft
und wieder deinstalliert.
- **Stand auf `main`** → Release `vX.Y.Z` unter **Releases** (siehe Teil 1, Schritt 1).
- **Jeder andere Lauf** (z. B. ein Pull Request) → Reiter **Actions** → Lauf anklicken → unten bei **Artifacts**
  die Datei **RaumfeldRemote-Setup** herunterladen (Zip mit der Setup-EXE, Anmeldung bei GitHub nötig).
- **Neu bauen ohne Code-Änderung**: **Actions** → **Windows-Build** → **Run workflow**.

Lokal unter Windows bauen (dieselben Schritte wie im Workflow; lokal so noch nicht ausprobiert):
1. Python 3.12 und [Inno Setup 6](https://jrsoftware.org/isinfo.php) installieren.
2. Im Projektordner: `pip install -r requirements-dienst.txt pyinstaller`
3. Dienst bauen:
   `pyinstaller --noconfirm --onedir --name RaumfeldRemoteDienst --add-data "raumfeld_remote/web;raumfeld_remote/web" --hidden-import tidalapi --collect-submodules tidalapi dienst_start.py`
4. Ordner `paket_dienst` anlegen und füllen:
   - Inhalt von `dist\RaumfeldRemoteDienst\` hineinkopieren, dazu `installer\RaumfeldRemote-Dienst.xml`, `README.md`, `CHANGELOG.md`
   - [WinSW-x64.exe v2.12.0](https://github.com/winsw/winsw/releases/tag/v2.12.0) als `paket_dienst\RaumfeldRemote-Dienst.exe` speichern
   - In `paket_dienst\tools\`: `yt-dlp.exe`, `ffmpeg.exe`, `ffprobe.exe`, `deno.exe`
5. Installer erzeugen (Version wie in `raumfeld_remote/__init__.py`):
   `"C:\Program Files (x86)\Inno Setup 6\ISCC.exe" /DAppVersion=0.16.1 installer\raumfeld_remote.iss`
6. Ergebnis: `dist_installer\RaumfeldRemote-Setup-0.16.1.exe`

### Projektstand
- **Desktop-Programm:** unter Windows mit echten Raumfeld-Boxen über VPN getestet – Suche, Lautstärke und Wiedergabe
  laufen (seit 0.7.0 mit `deno` für YouTube).
- **Zentraler Dienst / Web-Oberfläche:** im Büro auf dem Terminalserver mit echten Boxen im Einsatz (Wiedergabe von
  YouTube, Fortschritt, Kontrollanzeige). Installer, Dienst und Web-Oberfläche werden zusätzlich bei jedem Build
  automatisch auf einem Windows-Rechner installiert und geprüft. Mit echtem Spotify- bzw. Tidal-Konto **noch nicht getestet**.
- Details und offene Punkte: [HANDOVER.md](HANDOVER.md).

---

# Einzelplatz-Variante (Desktop-Programm)
Für einen einzelnen PC. Fürs Büro mit mehreren Benutzern bitte die Anleitung oben ([Teil 1](#teil-1-einrichten-auf-dem-server-einmalig-durch-die-it)) verwenden.

## Funktionen
- Lautsprecher im Netzwerk **suchen** (SSDP), Auswahl per Klick, manuelles Hinzufügen per URL
- **Lautstärke** per Regler
- **YouTube / YouTube Music**: Link, Playlist, Suchbegriff oder Datei, Zufallswiedergabe, Favoriten
- **Konten-Menü**: YouTube (Browser-Anmeldung) und Spotify (OAuth)
- Zurück / Pause / Stop / Weiter

## Schnellstart unter Windows (fertige .exe, ohne Python)
1. Auf GitHub im Repository den Reiter **Actions** öffnen → Workflow **Windows-Build** → letzten erfolgreichen Lauf (grüner Haken) anklicken.
2. Unten bei **Artifacts** die Datei **RaumfeldRemote-windows** herunterladen (Anmeldung bei GitHub nötig) und entpacken.
3. `RaumfeldRemote\RaumfeldRemote.exe` starten. `yt-dlp.exe` und `ffmpeg.exe` liegen bereits im Ordner `tools` daneben.
4. Beim ersten Start die Windows-Firewall für **private Netzwerke** zulassen (siehe unten).

Hinweis: Die .exe ist nicht signiert. Windows SmartScreen kann warnen → „Weitere Informationen“ → „Trotzdem ausführen“.
Artefakte werden von GitHub nach einiger Zeit gelöscht (standardmäßig 90 Tage); dann den Workflow über „Run workflow“ neu starten.

## Installation mit Python
`start.bat` ausführen – mehr ist nicht nötig. Beim Start wird geprüft und bei Bedarf nachinstalliert:
1. **Python 3.10+** (fehlt es, wird `winget install Python.Python.3.12` für alle Benutzer versucht;
   ohne winget bitte von python.org installieren, Haken bei „Add python.exe to PATH“)
2. virtuelle Umgebung `.venv` und die Pakete aus `requirements.txt`
3. `yt-dlp.exe` und `ffmpeg.exe` – werden in den Ordner `tools` heruntergeladen, falls sie weder dort noch im PATH liegen
4. `deno.exe` – JavaScript-Laufzeit, die `yt-dlp` für YouTube braucht (ohne sie: „Requested format is not available“, kein Ton)
5. Firewall-Regel „Raumfeld Remote“ (TCP 8765–8814) – wird angelegt, wenn `start.bat` als Administrator läuft
6. Als Administrator aktualisiert `start.bat` außerdem `tools\yt-dlp.exe` (YouTube ändert sich häufig)
   (ffmpeg ca. 200 MB, je nach Leitung einige Minuten)

Ist alles vorhanden, startet das Programm sofort ohne Konsolenfenster. Bei Fehlern bleibt das Fenster mit einer Meldung offen.
Stürzt das Programm beim Start ab, erscheint eine Meldung; der Fehler steht in `%APPDATA%\RaumfeldRemote\fehler.log`.
(`installieren.bat` gibt es weiterhin, wird aber nicht mehr benötigt.)

## Desktop-Programm auf einem Terminalserver (veraltet – besser den zentralen Dienst nutzen)
1. Programmordner an einen gemeinsamen Ort legen, z. B. `C:\Programme\RaumfeldRemote`.
2. Python **für alle Benutzer** installieren („Install for all users“).
3. `start.bat` **einmal als Administrator** ausführen – installiert alles in den Programmordner und legt die
   Firewall-Regel an (ohne sie spielt die Anzeige, aber es ist nichts zu hören).
   Danach starten alle Benutzer über `start.bat` (z. B. per Verknüpfung) ohne Installation.
4. Als Administrator Einstellungen vornehmen (weitere Netze, Lautsprecher, Konten) und im Reiter
   **Einstellungen** auf **„Für alle Benutzer speichern“** klicken.

Einstellungen:
- Gemeinsam: `%PROGRAMDATA%\RaumfeldRemote\einstellungen.json` (anderer Ort per Umgebungsvariable
  `RAUMFELD_REMOTE_GEMEINSAM`, z. B. ein Netzlaufwerk). Normale Benutzer können sie lesen, aber nicht ändern.
- Pro Benutzer: `%APPDATA%\RaumfeldRemote\einstellungen.json` – enthält nur, was ein Benutzer selbst geändert hat;
  diese Werte haben Vorrang vor den gemeinsamen.
- Geteilt werden: Port, Bitrate, weitere Netze, manuell eingetragene Lautsprecher, Favoriten, YouTube-Anmeldung
  (Browser bzw. `cookies.txt`), Spotify-Client-ID und – falls angemeldet – die Spotify-Anmeldung.
- Geteilte Spotify-Anmeldung: alle Benutzer steuern dasselbe Konto; das Token liegt unverschlüsselt und
  für alle lesbar in `%PROGRAMDATA%\RaumfeldRemote\spotify_token.json`.
- YouTube „aus Browser“ liest die Cookies **des jeweiligen Benutzers**. Für ein gemeinsames Konto eine
  `cookies.txt` an einem für alle lesbaren Ort verwenden.
- Jede Sitzung braucht einen eigenen Stream-Port: Ist der eingestellte Port belegt, nimmt das Programm
  automatisch den nächsten freien (bis zu 50 Ports, Standard 8765–8814).
- Die Spotify-Anmeldung nutzt kurzzeitig Port 8888 – zwei Benutzer können sich nicht gleichzeitig anmelden.

## Lautsprecher in einem anderen Netz (Router/VPN)
Die automatische Suche nutzt Multicast; das wird von Routern und VPN-Verbindungen normalerweise nicht weitergeleitet.
Stehen die Lautsprecher in einem anderen Netz (z. B. PC in `192.168.10.0/24`, Lautsprecher in `192.168.20.0/24`):

**Web-Oberfläche:** ⚙ Einstellungen → **Netzwerk** → „Weitere Netze“ `192.168.20.0/24` → speichern → 🔍 Suchen.

**Desktop-Programm:**
1. Reiter **Einstellungen** → **Weitere Netze**: `192.168.20.0/24` eintragen (mehrere mit Komma) → **Speichern**.
2. **Im Netzwerk suchen**. Das Programm fragt dann jede Adresse dieses Netzes einzeln an.
3. Antworten die Lautsprecher darauf nicht (hängt von der Firmware ab), die Geräte-URL manuell eintragen.
   Manuell eingetragene Geräte werden gespeichert und bei jeder Suche wieder abgefragt.

Wichtig: Der Lautsprecher muss den PC umgekehrt auch erreichen (Stream-Port, Standard 8765) –
Routing über das VPN und die Windows-Firewall müssen das zulassen.

## Fehlersuche: Anzeige läuft, aber nichts zu hören
- Ruft der Lautsprecher den Stream 10 Sekunden nach dem Start nicht ab, meldet das Programm das in der Statuszeile
  (mit der Stream-URL). Dann erreicht der Lautsprecher den PC nicht: Firewall-Regel (siehe unten), Routing über das VPN,
  Netzwerkprofil „Öffentlich“.
- **„▸ Protokoll anzeigen“** unten im Fenster klappt ein Live-Protokoll auf: Befehle an den Lautsprecher (→/←),
  dessen Zustand (PLAYING, STOPPED …), Stream-Abrufe, Statusmeldungen und Fehler von `yt-dlp`/`ffmpeg`.
  Bei einem Fehler zeigt die zugeklappte Schaltfläche „(Fehler!)“.
- **Einstellungen → „Stream-Protokoll öffnen“** (`%APPDATA%\RaumfeldRemote\stream.log`) zeigt jeden Abruf des
  Lautsprechers, wie viel gesendet wurde, und die Fehlermeldungen von `yt-dlp` und `ffmpeg`.
  - Kein `GET`-Eintrag → Lautsprecher erreicht den PC nicht.
  - `GET` vorhanden, aber „0 KB gesendet“ → `yt-dlp`/`ffmpeg` scheitern; die Fehlermeldung steht darüber.
    „Signature/n challenge solving failed“ + „Requested format is not available“ → `deno.exe` fehlt oder `yt-dlp`
    ist veraltet: `start.bat` als Administrator ausführen.
  - Daten gesendet, trotzdem still → Lautstärke/Zone in Raumfeld prüfen; ggf. ein anderes Gerät aus der Liste wählen.

## Windows-Firewall
Der Lautsprecher muss den Stream-Server auf dem PC erreichen (Standard: TCP-Port 8765, auf Terminalservern
bis 8814). Beim ersten Start fragt Windows evtl. nach – zulassen. Sonst als Administrator:
```
netsh advfirewall firewall add rule name="Raumfeld Remote" dir=in action=allow protocol=TCP localport=8765-8814 profile=private,domain
```
Das Netzwerk muss als „Privat“ oder „Domäne“ eingestuft sein (nicht „Öffentlich“).

## YouTube-Konto verknüpfen
Reiter **Konten → YouTube**: Browser wählen, in dem du bei YouTube angemeldet bist, dann „Speichern & testen“.
- Nach meinem Kenntnisstand ist **Firefox** am zuverlässigsten. Bei Chrome/Edge kann das Auslesen der Cookies
  an deren Verschlüsselung oder an einer gesperrten Cookie-Datei scheitern (Browser dann schließen).
  Alternative: eine `cookies.txt` exportieren und im Feld darunter auswählen.
- Der Test liest die Playlist „Gefällt mir“. Dass diese Prüfung bei jedem Konto funktioniert, habe ich nicht getestet.
- Öffentliche Links gehen auch ohne Anmeldung.

## Spotify verknüpfen
Spotify-Audio ist DRM-geschützt und lässt sich **nicht** wie YouTube per `yt-dlp` holen. Darum gibt es zwei Wege:

| Weg | Funktionsweise | Voraussetzung |
|---|---|---|
| **Spotify Connect** | Spotify spielt selbst auf dem Lautsprecher, dieses Tool steuert per Web API | Spotify Premium; Lautsprecher muss als Connect-Gerät erscheinen |
| **via YT Music** | Titelnamen werden von Spotify gelesen, dann bei YouTube gesucht und abgespielt | kein Premium nötig; Treffer können abweichen (Live-Versionen, Cover) |

Einrichtung (einmalig):
1. Auf <https://developer.spotify.com/dashboard> eine App anlegen.
2. Als **Redirect URI** exakt `http://127.0.0.1:8888/callback` eintragen.
3. Die **Client-ID** im Reiter *Konten → Spotify* einfügen und „Bei Spotify anmelden“ klicken.

Unsicherheiten (nicht getestet):
- Ob dein Raumfeld-Modell/deine Firmware in der Geräteliste von Spotify erscheint, weiß ich nicht.
- Spotify hat die Web API für Entwickler-Apps mehrfach eingeschränkt. Welche Endpunkte für Playlists
  aktuell erlaubt sind, kann ich nicht sicher sagen. Das Tool probiert `/tracks` und danach `/items`;
  Fehlermeldungen von Spotify erscheinen in der Statuszeile.
- Das Spotify-Token liegt unverschlüsselt in `%APPDATA%\RaumfeldRemote\spotify_token.json`.

## Bekannte Grenzen
- Lautstärke: Ob der Regler pro Lautsprecher oder pro Raumfeld-Zone wirkt, hängt vom gewählten Gerät ab.
- Titelwechsel dauern 1–3 Sekunden (yt-dlp muss erst starten).
- Die Fortschrittsanzeige/Warteschlangenansicht fehlt in Version 0.1.0.
- Dieses Projekt wurde ohne Zugriff auf Windows, echte Raumfeld-Hardware oder ein Spotify-Konto geschrieben.
  Ungetestet ist alles außer Syntaxprüfung und dem MP3-Stream-Server (mit lokaler Datei).

## Optional: eigene .exe
`build_exe.bat` baut mit PyInstaller eine einzelne `RaumfeldRemote.exe` (ungetestet).

## Projektstruktur
```
raumfeld_remote/
  upnp.py           SSDP-Suche, SOAP-Steuerung, Lautstärke
  quellen.py        yt-dlp/ffmpeg finden, Links/Playlists in Titel auflösen
  stream_server.py  HTTP-Server: yt-dlp -> ffmpeg -> MP3
  player.py         Warteschlange, Weiter/Zurück/Pause/Stop
  spotify.py        OAuth (PKCE) und Web-API-Aufrufe
  einstellungen.py  JSON-Einstellungen: gemeinsam (%PROGRAMDATA%) und pro Benutzer (%APPDATA%)
  protokoll.py      Protokoll (Datei + Live-Anzeige)
  zentrale.py       Zentraler Dienst: Lautsprecher, eine Wiedergabe pro Box, Ruhezeiten, Einstellungen
  web.py            Web-Oberfläche/API (Flask), Passwort, Anmeldung
  dienst.py         Startpunkt des Dienstes (waitress)
  web/              HTML-Seiten (Hauptseite, Anmeldung, Ersteinrichtung)
installer/          Inno-Setup-Skript und WinSW-Konfiguration für den Windows-Dienst
dienst_start.py     Startdatei für RaumfeldRemoteDienst.exe
  gui.py            Oberfläche (customtkinter)
start.pyw / start.bat / installieren.bat / build_exe.bat
```

## Projektdokumente
| Datei | Zweck |
|---|---|
| [README.md](README.md) | Diese Anleitung |
| [CHANGELOG.md](CHANGELOG.md) | Änderungsprotokoll mit Versionsnummern |
| [HANDOVER.md](HANDOVER.md) | Übergabe: Stand, Entscheidungen, Teststand, offene Punkte |
| [CLAUDE.md](CLAUDE.md) | Arbeitsanweisungen für Claude Code |

## Rechtlicher Hinweis
Nutzung von YouTube-Inhalten über `yt-dlp` kann gegen die Nutzungsbedingungen von YouTube verstoßen.
Nutzung auf eigene Verantwortung, nur für private Zwecke.
