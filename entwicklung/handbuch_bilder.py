"""
handbuch_bilder.py - erzeugt die Bilder fuer das Handbuch (raumfeld_remote/web/handbuch/*.png).

Die Bilder entstehen aus der echten Oberflaeche. Damit keine echten Geraete, Konten oder
Titel zu sehen sind, werden die Antworten des Dienstes durch Beispieldaten ersetzt
(Max Mustermann, 192.0.2.x). Ein Test-Dienst mit leerem Datenordner genuegt:

    RAUMFELD_REMOTE_DATEN=/tmp/rf_test python -m raumfeld_remote.dienst --port 8093 --daten /tmp/rf_test
    (einmalig im Browser http://127.0.0.1:8093 ein Passwort setzen - hier: testpasswort1)
    python entwicklung/handbuch_bilder.py http://127.0.0.1:8093 testpasswort1

Benoetigt: playwright (+ chromium) und pillow.
"""
import io
import json
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ADRESSE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8093"
PASSWORT = sys.argv[2] if len(sys.argv) > 2 else "testpasswort1"
ZIEL = Path(__file__).resolve().parent.parent / "raumfeld_remote" / "web" / "handbuch"
ZIEL.mkdir(parents=True, exist_ok=True)


def farbbild(seed: int, breite: int = 320, hoehe: int = 180) -> bytes:
    """Bunter Farbverlauf als Platzhalter fuer Cover/Vorschaubilder (keine echten Titelbilder)."""
    im = Image.new("RGB", (breite, hoehe))
    r0, g0, b0 = (40 + seed * 53) % 160, (70 + seed * 97) % 160, (120 + seed * 31) % 140
    for x in range(breite):
        for y in range(hoehe):
            im.putpixel((x, y), (r0 + x // 4, g0 + y // 4, b0 + (x + y) // 8))
    puffer = io.BytesIO()
    im.save(puffer, "PNG")
    return puffer.getvalue()


TITEL = ["Morning Light", "Blue Harbour", "Slow River", "Northern Lights", "Paper Boats", "Quiet Streets", "Open Window"]


def zustand(echt: dict) -> dict:
    z = json.loads(json.dumps(echt))
    z["programme"] = {"ffmpeg": True, "yt-dlp": True, "deno": True}   # Hinweis "Programm fehlt" nicht zeigen
    z["boxen"] = [
        {"id": "http://192.0.2.10:60092/a.xml", "name": "Wohnzimmer", "host": "192.0.2.10", "laeuft": True, "pausiert": False,
         "titel": "Blue Harbour  (2/7)", "meldung": "", "gestartet_von": "Max Mustermann",
         "warteschlange": TITEL, "dienste": ["YouTube Music"] * 7, "dienst": "YouTube Music", "index": 1,
         "cover_ersatz": "https://i.ytimg.com/vi/EXAMPLE00001/mqdefault.jpg", "vorbereitung": False,
         "fortschritt": {"position": 75, "dauer": 213, "gesendet": 3800000},
         "jetzt": {"zustand": "PLAYING", "titel": "", "interpret": "", "album": "", "cover": "", "position": None, "dauer": None}},
        {"id": "http://192.0.2.11:60092/b.xml", "name": "Küche", "host": "192.0.2.11", "laeuft": False, "pausiert": False,
         "titel": "", "meldung": "", "gestartet_von": "", "warteschlange": [], "dienste": [], "dienst": "", "index": 0,
         "vorbereitung": False, "fortschritt": {}, "jetzt": {"zustand": "STOPPED"}},
    ]
    return z


PROTOKOLL = [
    "09:14:02 Web-Oberfläche v0.23.0 auf Port 8766",
    "09:14:07 Lautsprechersuche fertig: 2 Gerät(e) gefunden.",
    "09:14:09 yt-dlp-Update: yt-dlp is up to date",
    "09:20:31 192.0.2.50: Abspielen auf Wohnzimmer: https://music.youtube.com/playlist?list=EXAMPLE",
    "09:20:44 → Wohnzimmer: SetAVTransportURI {'CurrentURI': 'http://192.0.2.5:8765/stream/w1_0.mp3'}",
    "09:20:44 ← Wohnzimmer: SetAVTransportURI OK",
    "09:20:44 → Wohnzimmer: Play {'Speed': 1}",
    "09:20:45 GET /stream/w1_0.mp3 von 192.0.2.10",
    "09:20:50   Zustand Wohnzimmer: PLAYING",
    "09:24:31   -> 10868 KB an 192.0.2.10 gesendet",
]


def main() -> None:
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1100, "height": 800})
        pg.route("https://i.ytimg.com/**", lambda r: r.fulfill(body=farbbild(1), content_type="image/png"))
        pg.route("https://resources.tidal.com/**", lambda r: r.fulfill(body=farbbild(len(r.request.url)), content_type="image/png"))
        pg.goto(ADRESSE + "/login")
        pg.fill("input[type=password]", PASSWORT)
        pg.keyboard.press("Enter")
        pg.wait_for_url(ADRESSE + "/")
        echt = pg.evaluate("fetch('/api/zustand').then(r=>r.json())")
        einst = pg.evaluate("fetch('/api/einstellungen').then(r=>r.json())")
        einst.update(
            favoriten=[{"name": "Essential Jazz", "url": "https://music.youtube.com/playlist?list=EXAMPLE1"},
                       {"name": "Focus Mix", "url": "https://music.youtube.com/playlist?list=EXAMPLE2"}],
            playlists=[{"id": "pl1", "name": "Abends", "eintraege": [
                {"dienst": "youtube", "wert": "https://music.youtube.com/playlist?list=EXAMPLE1", "name": "Essential Jazz"},
                {"dienst": "tidal", "wert": "t1", "name": "Chill Mix"},
                {"dienst": "spotify", "wert": "s1", "name": "Rock Classics"}]},
                       {"id": "pl2", "name": "Morgens", "eintraege": [
                           {"dienst": "tidal", "wert": "favoriten", "name": "♥ Meine Titel"}]}],
            ruhezeiten=[{"tage": [0, 1, 2, 3, 4, 5, 6], "von": "22:00", "bis": "07:00"}],
            such_netze=["192.0.2.0/24"], spotify_client_id="")
        # Die Seite holt alles regelmaessig neu; alle Antworten durch Beispieldaten ersetzen
        pg.route("**/api/zustand", lambda r: r.fulfill(json=zustand(echt)))
        pg.route("**/api/einstellungen", lambda r: r.fulfill(json=einst) if r.request.method == "GET" else r.continue_())
        pg.route("**/api/lautstaerke*", lambda r: r.fulfill(json={"wert": 35}))
        pg.route("**/api/protokoll*", lambda r: r.fulfill(json={"zeilen": [[i + 1, z] for i, z in enumerate(PROTOKOLL)]}))
        pg.route("**/api/tidal", lambda r: r.fulfill(json={"verfuegbar": True, "angemeldet": True, "benutzer": "Max Mustermann", "anmeldung": None, "qualitaet": "LOSSLESS"}))
        pg.route("**/api/tidal/playlists", lambda r: r.fulfill(json={"playlists": [
            {"id": "favoriten", "name": "♥ Meine Titel (Favoriten)", "anzahl": None, "bild": ""},
            {"id": "t1", "name": "Chill Mix", "anzahl": 42, "bild": "https://resources.tidal.com/images/a/1/160x160.jpg"},
            {"id": "t2", "name": "Morning Coffee", "anzahl": 18, "bild": "https://resources.tidal.com/images/b/2/160x160.jpg"},
            {"id": "t3", "name": "Road Trip", "anzahl": 64, "bild": "https://resources.tidal.com/images/c/3/160x160.jpg"}]}))
        pg.route("**/api/spotify", lambda r: r.fulfill(json={"client_id": True, "angemeldet": True, "anmeldung_laeuft": False}))
        pg.route("**/api/spotify/playlists", lambda r: r.fulfill(json={"playlists": [
            {"id": "s1", "name": "Rock Classics", "anzahl": 50}, {"id": "s2", "name": "Discover Weekly", "anzahl": 30}]}))
        pg.route("**/api/spotify/geraete", lambda r: r.fulfill(json={"geraete": [{"id": "g1", "name": "Wohnzimmer-Lautsprecher", "aktiv": True}]}))
        pg.reload()
        pg.wait_for_timeout(3000)

        def bild(name, ziel):
            pg.locator(ziel).screenshot(path=str(ZIEL / f"{name}.png"))
            print("OK", name)

        # --- Uebersicht mit nummerierten Markierungen
        pg.evaluate("""() => {
          const marken = [["#geraetChip",1],["#btnProtokoll",2],["#btnEinstellungen",3],["#btnHandbuch",4],["#cover",5],["#titel",6],
                          [".transport",7],["#lautstaerke",8],["#schlange",9],["#dienste",10]];
          for (const [sel, nr] of marken) {
            const e = document.querySelector(sel), r = e.getBoundingClientRect();
            const m = document.createElement("div"); m.className = "__marke"; m.textContent = nr;
            m.style.cssText = `position:absolute;z-index:99;left:${r.left + scrollX - 8}px;top:${r.top + scrollY - 10}px;width:22px;height:22px;`
              + "border-radius:50%;background:#d6336c;color:#fff;font:700 13px/22px sans-serif;text-align:center;box-shadow:0 1px 4px rgba(0,0,0,.4)";
            document.body.appendChild(m);
          }
        }""")
        pg.screenshot(path=str(ZIEL / "uebersicht.png"), clip={"x": 0, "y": 55, "width": 1100, "height": 560})
        print("OK uebersicht")
        pg.evaluate("document.querySelectorAll('.__marke').forEach(e => e.remove())")

        bild("player", "#playerKarte")
        bild("warteschlange", "#schlangeKarte")
        bild("dienste", "#dienste")

        # --- Dienste
        pg.click(".dienst[data-dienst=tidal]")
        pg.wait_for_selector("#tiPlaylist .eintrag")
        pg.click("#tiPlaylist .eintrag >> nth=1")
        bild("tidal", ".dienst[data-dienst=tidal]")
        pg.click(".dienst[data-dienst=spotify]")
        pg.wait_for_selector("#spPlaylist option", state="attached")
        bild("spotify", ".dienst[data-dienst=spotify]")
        pg.click(".dienst[data-dienst=playlists]")
        pg.wait_for_timeout(400)
        bild("playlists", ".dienst[data-dienst=playlists]")
        pg.click("#plListe .favorit button >> nth=1")
        pg.wait_for_selector("#plQuelle optgroup", state="attached")
        bild("playlist-dialog", "#plDialog")
        pg.keyboard.press("Escape")
        pg.click(".dienst[data-dienst=youtube] .dienstkopf")
        pg.wait_for_timeout(400)
        bild("youtube", ".dienst[data-dienst=youtube]")

        # --- Fenster (hoher Bildschirm, damit der ganze Inhalt ohne Scrollen ins Bild passt)
        pg.set_viewport_size({"width": 1100, "height": 1500})
        pg.click("#btnEinstellungen")
        pg.wait_for_timeout(500)
        bild("einstellungen-lautsprecher", "#einstDialog")
        pg.click(".reiter button[data-reiter=konten]")
        pg.wait_for_timeout(300)
        bild("einstellungen-konten", "#einstDialog")
        pg.click(".reiter button[data-reiter=allgemein]")
        pg.wait_for_timeout(300)
        bild("einstellungen-allgemein", "#einstDialog")
        pg.keyboard.press("Escape")
        pg.click("#btnProtokoll")
        pg.wait_for_timeout(500)
        bild("protokoll", "#protokollDialog")
        br.close()
    # PNGs verkleinern (weniger Platz im Installer): Palette statt Vollfarbe
    for datei in ZIEL.glob("*.png"):
        im = Image.open(datei).convert("RGB")
        im.quantize(colors=128, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(datei, optimize=True)
    print("Fertig:", sum(f.stat().st_size for f in ZIEL.glob("*.png")) // 1024, "KB insgesamt")


if __name__ == "__main__":
    main()
