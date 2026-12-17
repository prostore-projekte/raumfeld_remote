# -*- coding: utf-8 -*-
"""
player.py - Spielt eine Warteschlange nacheinander auf einem Renderer ab.

Die Wiedergabe laeuft in einem eigenen Thread. Die GUI bekommt ueber
Rueckruf-Funktionen Bescheid (diese werden aus dem Thread aufgerufen -
die GUI muss sie also thread-sicher behandeln).
"""

from __future__ import annotations

import random
import threading
import time
from typing import Callable

from .quellen import Titel
from .protokoll import protokoll
from .stream_server import StreamServer
from .upnp import Renderer, avt, avt_aktionen, baue_didl, hole_wiedergabe_info, hole_zustand


class Wiedergabe:
    """Steuert Warteschlange, Weiterschalten, Pause und Stop."""

    def __init__(self, renderer: Renderer, server: StreamServer, eigene_ip: str,
                 bei_titel: Callable[[int, int, str], None],
                 bei_meldung: Callable[[str], None],
                 bei_ende: Callable[[], None], praefix: str = "",
                 neu_verbinden: Callable[[], Renderer | None] | None = None) -> None:
        self.renderer = renderer
        # Liefert nach Standby/Portwechsel den neuen Lautsprecher (None = nicht erreichbar)
        self.neu_verbinden = neu_verbinden
        # Praefix fuer die Stream-Nummern: mehrere Wiedergaben (eine pro Lautsprecher)
        # teilen sich einen Stream-Server und duerfen sich nicht ueberschreiben.
        self.praefix = praefix
        self.server = server
        self.eigene_ip = eigene_ip
        self.bei_titel = bei_titel      # (index, gesamt, titel)
        self.bei_meldung = bei_meldung  # (text)
        self.bei_ende = bei_ende        # Warteschlange komplett durchgelaufen

        self._titel: list[Titel] = []
        self._index = 0
        self._ende = False              # True = Thread soll sich beenden
        self._sprung: int | None = None  # gewuenschter Zielindex (Weiter/Zurueck)
        self._wecker = threading.Event()  # weckt die Warte-Schleife sofort auf
        self._thread: threading.Thread | None = None
        # True, solange der aktuelle Titel noch vorbereitet wird (Anzeige "wird vorbereitet")
        self.vorbereitung = False
        # Eigene Zeitmessung fuer den Fortschritt (die Box kennt bei Live-Streams keine Laenge
        # und meldet oft keine Position): Beginn = erste Meldung PLAYING, Pausen werden abgezogen
        self._titel_seit: float | None = None
        self._pause_seit: float | None = None
        self._pausen = 0.0
        # Ersatz-Pause fuer Boxen ohne "Pause": Stelle merken, stoppen, spaeter dort neu starten
        self._angehalten: int | None = None   # Sekunde, an der angehalten wurde
        self._ab = 0                          # Startsekunde fuer den naechsten Start

    # ------------------------------------------------------------------ API
    def starte(self, titel: list[Titel], mischen: bool = False) -> None:
        """Startet die Wiedergabe der Liste ab dem ersten Titel."""
        self._titel = list(titel)
        if mischen:
            random.shuffle(self._titel)
        self._index = 0
        self._ende = False
        self._sprung = None
        self._wecker.clear()
        # Dem Server mitteilen, welche Nummer zu welcher Quelle gehoert.
        # Nur die eigenen Eintraege (mit Praefix) ersetzen, andere Wiedergaben behalten ihre.
        if self.praefix:
            for alt in [k for k in self.server.quellen if k.startswith(self.praefix)]:
                del self.server.quellen[alt]
            self.server.quellen.update({f"{self.praefix}{i}": t.quelle
                                        for i, t in enumerate(self._titel)})
        else:
            self.server.quellen = {str(i): t.quelle for i, t in enumerate(self._titel)}
        self._thread = threading.Thread(target=self._lauf, daemon=True)
        self._thread.start()
        threading.Thread(target=self._nahtlos_pruefen, daemon=True).start()

    def anhaengen(self, titel: list[Titel]) -> None:
        """
        Haengt weitere Titel hinten an die laufende Warteschlange an
        (z. B. den Rest einer grossen Playlist, der im Hintergrund nachgeladen wurde).
        """
        start = len(self._titel)
        # Erst dem Server die neuen Nummern mitteilen, dann die Liste verlaengern -
        # so kann der Wiedergabe-Thread nie einen Titel ohne Server-Eintrag erreichen.
        self.server.quellen.update({f"{self.praefix}{start + i}": t.quelle
                                    for i, t in enumerate(titel)})
        self._titel.extend(titel)

    @property
    def warteschlange(self) -> tuple[list[str], int]:
        """Anzeigenamen aller Titel und Index des aktuellen Titels (fuer die Web-Oberflaeche)."""
        return [t.titel for t in self._titel], self._index

    @property
    def dienste(self) -> list[str]:
        """Herkunft (Dienst) jedes Titels der Warteschlange, in derselben Reihenfolge."""
        return [t.dienst for t in self._titel]

    @property
    def dienst_aktuell(self) -> str:
        """Dienst des Titels, der gerade an der Reihe ist (leer, wenn unbekannt)."""
        return self._titel[self._index].dienst if 0 <= self._index < len(self._titel) else ""

    @property
    def quelle_aktuell(self) -> str:
        """Quelle (Link) des Titels, der gerade an der Reihe ist (leer, wenn unbekannt)."""
        return self._titel[self._index].quelle if 0 <= self._index < len(self._titel) else ""

    @property
    def laeuft(self) -> bool:
        """True, solange der Wiedergabe-Thread arbeitet."""
        return bool(self._thread and self._thread.is_alive() and not self._ende)

    def _nahtlos_pruefen(self) -> None:
        """
        Diagnose fuers Protokoll: Bietet die Box SetNextAVTransportURI an? Damit liesse sich der
        naechste Titel schon waehrend des laufenden uebergeben (Wechsel ohne Pause). Nur Anzeige,
        das Abspielen aendert sich dadurch nicht.
        """
        aktionen = avt_aktionen(self.renderer)
        if aktionen is None:
            protokoll(f"  Diagnose {self.renderer.name}: Aktionsliste der Box nicht lesbar.")
            return
        ja = "SetNextAVTransportURI" in aktionen
        protokoll(f"  Diagnose {self.renderer.name}: SetNextAVTransportURI "
                  f"{'wird angeboten' if ja else 'wird NICHT angeboten'} "
                  f"(Aktionen: {', '.join(sorted(aktionen)) or '–'})")

    def springe_zu(self, index: int) -> None:
        """Springt direkt zu einem Titel der Warteschlange (Klick in der Liste)."""
        if 0 <= index < len(self._titel):
            self._sprung = index
            self._wecker.set()

    def naechster(self) -> None:
        self._sprung = self._index + 1
        self._wecker.set()

    def voriger(self) -> None:
        self._sprung = max(0, self._index - 1)
        self._wecker.set()

    def pause(self) -> None:
        try:
            avt(self.renderer, "Pause")
        except RuntimeError as exc:
            if "not supported" not in str(exc):
                raise
            # Die Box lehnt "Pause" fuer unseren Stream ab -> Stelle merken und stoppen.
            # Merker VOR dem Stop setzen, sonst haelt die Warteschleife das fuer das Titelende.
            self._angehalten = self.fortschritt.get("position") or 0
            avt(self.renderer, "Stop")
        if self._pause_seit is None:
            self._pause_seit = time.monotonic()

    def fortsetzen(self) -> None:
        if self._angehalten is not None:
            # Ersatz-Pause: denselben Titel ab der gemerkten Sekunde neu starten
            self._ab, self._angehalten = self._angehalten, None
            self._sprung = self._index
            self._wecker.set()
            return
        avt(self.renderer, "Play", Speed=1)
        if self._pause_seit is not None:
            self._pausen += time.monotonic() - self._pause_seit
            self._pause_seit = None

    @property
    def fortschritt(self) -> dict:
        """
        Fortschritt des aktuellen Titels fuer die Anzeige:
          position  - gespielte Sekunden (eigene Messung) oder None, solange noch nicht gestartet
          dauer     - Laenge in Sekunden (aus den Titeldaten) oder None
          gesendet  - bisher an die Box gesendete Bytes dieses Titels (fliessen Daten?)
        """
        if not (0 <= self._index < len(self._titel)):
            return {"position": None, "dauer": None, "gesendet": 0}
        position = None
        if self._titel_seit is not None:
            ende = self._pause_seit or time.monotonic()
            position = max(0, int(ende - self._titel_seit - self._pausen))
        return {"position": position,
                "dauer": self.server.dauern.get(self._titel[self._index].quelle),
                "gesendet": self.server.gesendet.get(f"{self.praefix}{self._index}", 0)}

    def beenden(self) -> None:
        """Stoppt Wiedergabe und Thread (blockiert hoechstens wenige Sekunden)."""
        self._ende = True
        self._wecker.set()
        try:
            avt(self.renderer, "Stop")
        except (RuntimeError, OSError):
            pass
        if self._thread and self._thread.is_alive() \
                and self._thread is not threading.current_thread():
            self._thread.join(timeout=5)

    # ------------------------------------------------------------- Intern
    def _lauf(self) -> None:
        """Hauptschleife: Titel fuer Titel abspielen."""
        natuerliches_ende = True
        while not self._ende and 0 <= self._index < len(self._titel):
            titel = self._titel[self._index]
            self._sprung = None
            ab, self._ab = self._ab, 0   # gilt nur fuer diesen einen Start
            self._angehalten = None
            self._titel_seit, self._pause_seit, self._pausen = None, None, 0.0   # Zeitmessung neu
            self.bei_titel(self._index, len(self._titel), titel.titel)

            url = f"http://{self.eigene_ip}:{self.server.port}/stream/{self.praefix}{self._index}.mp3"
            if ab:
                url += f"?ab={ab}"   # Stream-Server ueberspringt die ersten Sekunden
            # Titeldaten vorab ermitteln (falls nicht schon im Hintergrund geschehen):
            # Dann liefert der Stream sofort Daten, sobald der Lautsprecher ihn abruft.
            # Ohne Vorbereitung wartet die Box 10-20 s auf die ersten Daten.
            # Naechsten Titel gleichzeitig vorbereiten (parallel), damit auch "Weiter" schnell geht
            if self._index + 1 < len(self._titel):
                self.server.vorbereiten_im_hintergrund(self._titel[self._index + 1].quelle)
            self.vorbereitung = True
            try:
                self.server.vorbereiten(titel.quelle)
            finally:
                self.vorbereitung = False
            if self._ende:
                break      # waehrenddessen Stop gedrueckt
            if self._sprung is not None:
                self._wecker.clear()
                self._index = self._sprung   # waehrenddessen Weiter/Zurueck gedrueckt
                continue
            if titel.quelle in self.server.nicht_verfuegbar:
                # Geloescht/privat: gar nicht erst an den Lautsprecher geben (spart ~50 s Wartezeit)
                self.bei_meldung(f"„{titel.titel}“ ist nicht mehr verfügbar – übersprungen.")
                self._index += 1
                continue
            try:
                try:
                    self._titel_uebergeben(titel.titel, url)
                except (RuntimeError, OSError):
                    # Box weg (Standby, neuer Port)? Neu verbinden und denselben Titel noch einmal
                    neu = self.neu_verbinden() if self.neu_verbinden else None
                    if neu is None:
                        raise
                    self.renderer = neu
                    self._titel_uebergeben(titel.titel, url)
                self._abruf_pruefen(f"{self.praefix}{self._index}", url)
            except (RuntimeError, OSError) as exc:
                if "nicht erreichbar" in str(exc):
                    # Nicht die ganze Warteschlange durchprobieren
                    self.bei_meldung(f"Wiedergabe abgebrochen: {exc}")
                    natuerliches_ende = False
                    break
                self.bei_meldung(f"Fehler bei „{titel.titel}“: {exc}")
                self._index += 1
                continue

            ergebnis = self._warte_auf_ende(f"{self.praefix}{self._index}", ab=ab)
            if ergebnis == "stopp":
                natuerliches_ende = False
                break
            if ergebnis == "sprung" and self._sprung is not None:
                self._index = self._sprung
                continue
            if ergebnis == "nicht_gestartet":
                self.bei_meldung(f"„{titel.titel}“ startete nicht – nächster Titel.")
            self._index += 1

        if natuerliches_ende and not self._ende:
            self.bei_ende()

    def _titel_uebergeben(self, titel: str, url: str) -> None:
        """Gibt einen Titel an den Lautsprecher und startet ihn."""
        try:
            avt(self.renderer, "Stop")   # alte Wiedergabe beenden
        except RuntimeError:
            pass
        avt(self.renderer, "SetAVTransportURI", CurrentURI=url,
            CurrentURIMetaData=baue_didl(titel, url))
        avt(self.renderer, "Play", Speed=1)

    def _box_werte_protokollieren(self) -> None:
        """Diagnose: einmal pro Titel ins Protokoll, welche Position/Laenge die Box selbst meldet."""
        try:
            info = hole_wiedergabe_info(self.renderer)
            protokoll(f"  {self.renderer.name} meldet: Position {info.get('position')} s, "
                      f"Länge {info.get('dauer')} s, Titel „{info.get('titel') or '–'}“")
        except (RuntimeError, OSError):
            pass   # nur Diagnose

    def _abruf_pruefen(self, nummer: str, url: str, sekunden: float = 10.0) -> None:
        """
        Prueft nach einigen Sekunden, ob der Lautsprecher den Stream wirklich
        abgerufen hat. Wenn nicht, erreicht er den PC nicht (Firewall, Routing,
        falsche IP-Adresse) - dann laeuft die Anzeige weiter, aber es ist nichts zu hoeren.
        """
        def pruefen() -> None:
            if not self._ende and self.server.abrufe.get(nummer, 0) == 0:
                protokoll(f"✗ Lautsprecher hat {url} nach {sekunden:.0f} s nicht abgerufen")
                self.bei_meldung("Der Lautsprecher hat den Stream nicht abgerufen – "
                                 f"erreicht er den PC? Firewall/Port prüfen. URL: {url}")
        zeitgeber = threading.Timer(sekunden, pruefen)
        zeitgeber.daemon = True
        zeitgeber.start()

    def _warte_auf_ende(self, nummer: str = "", start_timeout: float = 45.0, ab: int = 0) -> str:
        """
        Wartet, bis der Titel zu Ende ist.
        Rueckgabe: "ende" | "sprung" | "stopp" | "nicht_gestartet"
        """
        gestartet = False
        beginn = time.monotonic()
        letzter_zustand = None  # fuer das Protokoll: nur Wechsel melden
        while True:
            # Wartet bis zu 2 s; kehrt sofort zurueck, wenn Weiter/Stop gedrueckt wird
            if self._wecker.wait(2.0):
                self._wecker.clear()
                if self._ende:
                    return "stopp"
                if self._sprung is not None:
                    return "sprung"
            if self._angehalten is not None:
                continue   # Ersatz-Pause: STOPPED ist gewollt, nicht das Titelende
            try:
                zustand = hole_zustand(self.renderer)
            except (RuntimeError, OSError):
                continue  # kurzer Netzwerk-Haenger - weiter abfragen
            # Nur Zustandswechsel protokollieren (Abfrage laeuft alle 2 s)
            if zustand != letzter_zustand:
                protokoll(f"  Zustand {self.renderer.name}: {zustand or '(leer)'}")
                letzter_zustand = zustand
            if zustand == "PLAYING":
                gestartet = True
                if self._titel_seit is None:
                    self._titel_seit = time.monotonic() - ab   # ab jetzt hoerbar (ab = Startsekunde)
                    self._box_werte_protokollieren()
            elif gestartet and zustand in ("STOPPED", "NO_MEDIA_PRESENT"):
                return "ende"
            elif not gestartet and (time.monotonic() - beginn > start_timeout
                                    or nummer in self.server.leer):
                # Zeit abgelaufen, oder der Stream endete ohne Daten (kein Grund, weiter zu warten)
                return "nicht_gestartet"
