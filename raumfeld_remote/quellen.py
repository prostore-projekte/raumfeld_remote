# -*- coding: utf-8 -*-
"""
quellen.py - Eingaben (YouTube-URL, Playlist, Suchbegriff, Datei) in eine
Titel-Warteschlange umwandeln, plus Hilfen rund um yt-dlp und ffmpeg.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

# Unter Windows verhindert dieses Flag, dass fuer jeden Hilfsprozess
# (yt-dlp, ffmpeg) kurz ein schwarzes Konsolenfenster aufpoppt.
KEIN_FENSTER = getattr(subprocess, "CREATE_NO_WINDOW", 0)


@dataclass
class Titel:
    """Ein Eintrag der Warteschlange."""
    quelle: str   # YouTube-URL, "ytsearch1:..." oder lokaler Dateipfad
    titel: str    # Anzeigename
    dienst: str = ""   # Herkunft fuer die Anzeige: "YouTube", "YouTube Music", "Tidal", "Datei", ...


# ---------------------------------------------------------------------------
# Externe Programme finden
# ---------------------------------------------------------------------------

def _programm_ordner() -> Path:
    """Ordner der Anwendung (bei PyInstaller: Ordner der .exe)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


def finde_programm(name: str) -> str | None:
    """
    Sucht ein Programm (z. B. 'ffmpeg', 'yt-dlp'):
      1. im Unterordner 'tools' neben der Anwendung
      2. im PATH des Systems
    Rueckgabe: vollstaendiger Pfad oder None.
    """
    endung = ".exe" if os.name == "nt" else ""
    lokal = _programm_ordner() / "tools" / (name + endung)
    if lokal.is_file():
        return str(lokal)
    return shutil.which(name)


def cookie_argumente(browser: str, datei: str) -> list[str]:
    """
    Baut die yt-dlp-Argumente fuer die Anmeldung bei YouTube.
      - cookies.txt hat Vorrang (stabiler als der Browser-Zugriff)
      - sonst Cookies direkt aus dem Browser lesen
    """
    if datei and os.path.isfile(datei):
        return ["--cookies", datei]
    if browser and browser != "keiner":
        return ["--cookies-from-browser", browser]
    return []


def js_runtime_argumente() -> list[str]:
    """
    yt-dlp braucht fuer YouTube eine JavaScript-Laufzeit, um die "Signature"-
    und "n"-Aufgaben von YouTube zu loesen. Ohne sie liefert YouTube nur
    Vorschaubilder ("Requested format is not available").
    Liegt deno.exe im Ordner tools (oder im PATH), wird es yt-dlp ausdruecklich
    mitgegeben. Die Loeser-Skripte (yt-dlp-ejs) sind laut yt-dlp-Hilfe in der
    offiziellen yt-dlp.exe enthalten.
    """
    deno = finde_programm("deno")
    return ["--js-runtimes", f"deno:{deno}"] if deno else []


# ---------------------------------------------------------------------------
# Titel-Liste aufbauen
# ---------------------------------------------------------------------------

def youtube_vorschaubild(quelle: str) -> str:
    """
    Adresse des YouTube-Vorschaubilds (320x180) zu einer Quelle wie
    "https://www.youtube.com/watch?v=<ID>" oder "https://youtu.be/<ID>". Sonst "".
    Wird als Ersatz angezeigt, wenn die Box selbst kein Cover meldet (bei unseren Streams
    meldet sie keins). Es wird nichts heruntergeladen - nur die Adresse gebildet.
    """
    treffer = re.search(r"(?:[?&]v=|youtu\.be/)([\w-]{11})(?![\w-])", quelle or "")
    return f"https://i.ytimg.com/vi/{treffer.group(1)}/mqdefault.jpg" if treffer else ""


def titel_liste_aufbauen(eingaben: list[str], cookie_args: list[str],
                         einzeln: bool = False, bis: int | None = None,
                         ab: int | None = None) -> tuple[list[Titel], list[str]]:
    """
    Wandelt Eingaben in Titel um.
      - Lokale Datei  -> ein Titel
      - URL           -> ein oder mehrere Titel (Playlists werden aufgeloest)
      - Freitext      -> YouTube-Suche, erster Treffer
    einzeln=True: Bei 'watch?v=..&list=..' nur den einen Titel nehmen.
    bis/ab: nur Playlist-Eintraege bis bzw. ab dieser Nummer (1-basiert, wie bei yt-dlp).
            Damit laesst sich der Anfang einer grossen Playlist schnell laden und der Rest spaeter.

    Rueckgabe: (Titel-Liste, Liste von Fehlermeldungen)
    """
    ytdlp = finde_programm("yt-dlp")
    titel_liste: list[Titel] = []
    fehler: list[str] = []

    for eintrag in eingaben:
        eintrag = eintrag.strip().strip('"')
        if not eintrag:
            continue

        # Lokale Datei?
        pfad = os.path.expanduser(eintrag)
        if os.path.isfile(pfad):
            titel_liste.append(Titel(os.path.abspath(pfad), os.path.basename(pfad), "Datei"))
            continue

        # Spotify-Links koennen yt-dlp nicht (DRM) -> klare Meldung statt Raetselraten
        if "open.spotify.com" in eintrag or eintrag.startswith("spotify:"):
            fehler.append("Spotify-Links bitte im Reiter „Spotify“ verwenden.")
            continue

        if ytdlp is None:
            fehler.append("yt-dlp wurde nicht gefunden (siehe Reiter „Einstellungen“).")
            break

        # Herkunft merken: Links von music.youtube.com gelten als "YouTube Music",
        # alles andere (auch Suchbegriffe) als "YouTube"
        dienst = "YouTube Music" if "music.youtube.com" in eintrag else "YouTube"

        # Kein Link -> als Suchbegriff behandeln
        if "://" not in eintrag:
            eintrag = f"ytsearch1:{eintrag}"

        befehl = [ytdlp, "--flat-playlist", "--ignore-errors", "--no-warnings",
                  # --encoding utf-8: sonst gibt yt-dlp unter Windows Sonderzeichen in der
                  # Konsolen-Kodierung aus und Titel enthalten "?"-Ersatzzeichen
                  "--encoding", "utf-8",
                  "--print", "%(id)s\t%(title)s", *cookie_args, *js_runtime_argumente()]
        if einzeln:
            befehl.append("--no-playlist")
        if bis:
            befehl += ["--playlist-end", str(bis)]
        if ab:
            befehl += ["--playlist-start", str(ab)]
        befehl.append(eintrag)

        proc = subprocess.run(befehl, capture_output=True, text=True,
                              encoding="utf-8", errors="replace",
                              creationflags=KEIN_FENSTER)
        gefunden = 0
        for zeile in proc.stdout.splitlines():
            video_id, _, name = zeile.partition("\t")
            if video_id:
                titel_liste.append(Titel(
                    f"https://www.youtube.com/watch?v={video_id}",
                    name or video_id, dienst))
                gefunden += 1
        if not gefunden:
            meldung = proc.stderr.strip().splitlines()
            fehler.append(f"Nichts gefunden für „{eintrag}“. "
                          f"{meldung[-1] if meldung else ''}".strip())
    return titel_liste, fehler


# ---------------------------------------------------------------------------
# Favoriten: Namensvorschlag und Vorschaubild
# ---------------------------------------------------------------------------

def _bild_waehlen(thumbnails: list | None, mindestbreite: int = 160) -> str | None:
    """
    Waehlt aus der Bilderliste von yt-dlp ein kleines, aber nicht zu winziges Bild:
    das schmalste mit mindestens 'mindestbreite' Pixeln, sonst das groesste vorhandene.
    Nur http(s)-Adressen kommen in Frage.
    """
    kandidaten = [t for t in (thumbnails or [])
                  if isinstance(t, dict) and str(t.get("url", "")).startswith(("http://", "https://"))]
    if not kandidaten:
        return None
    mit_breite = [t for t in kandidaten if isinstance(t.get("width"), int)]
    passend = sorted((t for t in mit_breite if t["width"] >= mindestbreite),
                     key=lambda t: t["width"])
    if passend:
        return passend[0]["url"]
    if mit_breite:
        return max(mit_breite, key=lambda t: t["width"])["url"]
    return kandidaten[-1]["url"]       # ohne Groessenangabe: yt-dlp sortiert aufsteigend


def _bild_zu_video(video_id: str | None) -> str | None:
    """
    Vorschaubild eines YouTube-Videos aus der Video-ID (320x180). Gebraeuchliches, aber nicht
    offiziell dokumentiertes URL-Muster - Annahme: es bleibt stabil.
    """
    if video_id and len(video_id) == 11:
        return f"https://i.ytimg.com/vi/{video_id}/mqdefault.jpg"
    return None


def _sauberer_text(wert) -> str | None:
    """Text aus yt-dlp-Daten; leer und 'NA' gelten als 'nicht vorhanden'."""
    text = str(wert or "").strip()
    return None if text in ("", "NA", "None") else text


def favorit_vorschlag(eingabe: str, cookie_args: list[str], einzeln: bool = False) -> dict:
    """
    Schlaegt Name und Vorschaubild fuer einen Favoriten vor.

    Rueckgabe: {"name": str | None, "bild": str | None}. 'name' ist None, wenn nichts Sinnvolles
    gefunden wurde - dann soll der Benutzer selbst einen waehlen. Fehler fuehren nie zu einer
    Ausnahme, sondern zu {"name": None, "bild": None}.

    Reihenfolge fuer den Namen:
      - lokale Datei        -> Dateiname (kein Bild)
      - Suchbegriff         -> der Suchbegriff selbst (Bild: erster Treffer)
      - Playlist-Link       -> Name der Playlist (Bild: Playlist-Bild, sonst erstes Video)
      - Einzelvideo/-titel  -> Titel des Videos
    Spotify-/Tidal-Links kennt yt-dlp nicht - dort kommt nichts zurueck.
    """
    eingabe = eingabe.strip().strip('"')
    leer = {"name": None, "bild": None}
    if not eingabe:
        return leer

    pfad = os.path.expanduser(eingabe)
    if os.path.isfile(pfad):
        return {"name": os.path.basename(pfad), "bild": None}
    if "open.spotify.com" in eingabe or eingabe.startswith("spotify:") or "tidal.com" in eingabe:
        return leer

    ytdlp = finde_programm("yt-dlp")
    if ytdlp is None:
        return leer
    ist_suche = "://" not in eingabe
    ziel = f"ytsearch1:{eingabe}" if ist_suche else eingabe

    # -J = ganze Info als JSON; --playlist-end 1 haelt es klein (nur der erste Eintrag)
    befehl = [ytdlp, "-J", "--flat-playlist", "--playlist-end", "1", "--ignore-errors",
              "--no-warnings", "--encoding", "utf-8", *cookie_args, *js_runtime_argumente()]
    if einzeln:
        befehl.append("--no-playlist")
    befehl.append(ziel)
    try:
        proc = subprocess.run(befehl, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", creationflags=KEIN_FENSTER, timeout=60)
        info = json.loads(proc.stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return leer
    if not isinstance(info, dict):
        return leer

    erster = (info.get("entries") or [None])[0]
    erster = erster if isinstance(erster, dict) else {}
    # Bild des ersten Videos (auch als Ersatz, falls die Playlist kein eigenes Bild hat)
    bild_video = (_bild_waehlen(erster.get("thumbnails")) or _sauberer_text(erster.get("thumbnail"))
                  or _bild_zu_video(_sauberer_text(erster.get("id"))))

    if info.get("_type") == "playlist" and not ist_suche:
        return {"name": _sauberer_text(info.get("title")) or _sauberer_text(erster.get("title")),
                "bild": _bild_waehlen(info.get("thumbnails")) or bild_video}
    if info.get("_type") == "playlist":      # Suchergebnis: der Suchbegriff ist der Name
        return {"name": eingabe, "bild": bild_video}
    # Einzelvideo (z. B. bei "Nur diesen Titel")
    return {"name": _sauberer_text(info.get("title")),
            "bild": (_bild_waehlen(info.get("thumbnails")) or _sauberer_text(info.get("thumbnail"))
                     or _bild_zu_video(_sauberer_text(info.get("id"))))}
