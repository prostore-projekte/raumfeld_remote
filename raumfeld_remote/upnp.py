# -*- coding: utf-8 -*-
"""
upnp.py - Geraetesuche (SSDP) und Steuerung (UPnP/SOAP) fuer Raumfeld-Lautsprecher.

Unterschied zum Linux-Skript:
  Unter Windows hat ein PC oft mehrere Netzwerkadapter (WLAN, LAN, VPN,
  WSL, Hyper-V ...). Ein einzelner Multicast-Socket sendet dann gern ueber
  den falschen Adapter. Darum wird die Suche hier ueber JEDE lokale
  IPv4-Adresse einzeln gesendet.

Suche ueber Netzgrenzen (Router/VPN):
  Multicast (239.255.255.250) wird von Routern und VPN-Tunneln normalerweise
  NICHT weitergeleitet. Fuer andere Subnetze (z. B. 192.168.20.0/24) wird
  deshalb zusaetzlich eine Unicast-M-SEARCH an jede einzelne Adresse des
  Netzes geschickt (UDP-Port 1900). Ob ein Geraet darauf antwortet, haengt
  von seiner Firmware ab (UPnP 1.1 sieht es vor).
"""

from __future__ import annotations

import ipaddress
import re
import socket
import threading
from concurrent.futures import ThreadPoolExecutor
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from xml.sax.saxutils import escape as xml_escape

from .protokoll import protokoll

# Multicast-Adresse/Port fuer SSDP (im UPnP-Standard festgelegt)
SSDP_ADDR = ("239.255.255.250", 1900)

# Wir suchen "MediaRenderer" = Geraete, die Medien abspielen koennen
ST_MEDIA_RENDERER = "urn:schemas-upnp-org:device:MediaRenderer:1"

# UPnP-Dienste: AVTransport (Play/Stop/...) und RenderingControl (Lautstaerke)
SERVICE_AVTRANSPORT = "urn:schemas-upnp-org:service:AVTransport:1"
SERVICE_RENDERING = "urn:schemas-upnp-org:service:RenderingControl:1"

# XML-Namespace der Geraetebeschreibung
NS_DEVICE = "{urn:schemas-upnp-org:device-1-0}"


@dataclass
class Renderer:
    """Ein UPnP-MediaRenderer (z. B. ein Raumfeld-Lautsprecher)."""
    name: str                  # Anzeigename, z. B. "Stereo Cubes"
    location: str              # URL der Geraetebeschreibung (XML)
    host: str                  # IP-Adresse des Geraets
    avtransport_url: str       # SOAP-Endpunkt fuer Play/Stop/...
    rendering_url: str | None  # SOAP-Endpunkt fuer Lautstaerke (falls vorhanden)
    udn: str = ""              # eindeutige Geraete-Kennung (uuid:...), bleibt bei Portwechsel gleich

    @property
    def kennung(self) -> str:
        """Stabile Kennung zum Wiedererkennen (z. B. fuer "ausgeblendet"): UDN, sonst Host + Pfad."""
        if self.udn:
            return self.udn
        teile = urllib.parse.urlparse(self.location)
        return f"{teile.hostname}{teile.path}"


# ---------------------------------------------------------------------------
# Netzwerk-Hilfen
# ---------------------------------------------------------------------------

def lokale_ipv4_adressen() -> list[str]:
    """
    Ermittelt alle brauchbaren lokalen IPv4-Adressen dieses PCs.
    Loopback (127.x) und Link-Local (169.254.x) werden ausgelassen.
    """
    adressen: set[str] = set()

    # 1) Alle Adressen, die zum Rechnernamen gehoeren
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            adressen.add(info[4][0])
    except OSError:
        pass

    # 2) Die Adresse der Standardroute (UDP-connect sendet kein Paket)
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("192.0.2.1", 9))  # Testadresse, wird nicht wirklich erreicht
            adressen.add(s.getsockname()[0])
    except OSError:
        pass

    brauchbar = {a for a in adressen
                 if not a.startswith("127.") and not a.startswith("169.254.")}
    return sorted(brauchbar)


def lokale_ip_zu(ziel_ip: str) -> str:
    """
    Eigene IP, ueber die das Ziel erreichbar ist (wichtig bei mehreren
    Adaptern: genau diese Adresse muss der Lautsprecher fuer den Stream nutzen).
    """
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect((ziel_ip, 9))
        return s.getsockname()[0]


# ---------------------------------------------------------------------------
# 1) Suche per SSDP
# ---------------------------------------------------------------------------

# Obergrenze fuer die Unicast-Suche: mehr Adressen pro Netz werden nicht
# angefragt (Schutz vor versehentlich riesigen Netzen wie 10.0.0.0/8).
MAX_UNICAST_ADRESSEN = 1024


def netz_adressen(netze: list[str]) -> list[str]:
    """
    Wandelt Netzangaben wie "192.168.20.0/24" oder "192.168.20.145" in eine
    Liste einzelner Host-Adressen um. Ungueltige Angaben werden ignoriert.
    """
    adressen: list[str] = []
    for angabe in netze:
        angabe = angabe.strip()
        if not angabe:
            continue
        try:
            # strict=False: auch "192.168.20.5/24" wird als Netz 192.168.20.0/24 akzeptiert
            netz = ipaddress.ip_network(angabe, strict=False)
        except ValueError:
            continue
        if netz.version != 4:
            continue
        # Einzelne Adresse (/32) hat keine hosts() -> direkt uebernehmen
        hosts = list(netz.hosts()) or [netz.network_address]
        for ip in hosts[:MAX_UNICAST_ADRESSEN]:
            if str(ip) not in adressen:
                adressen.append(str(ip))
    return adressen


def ssdp_suche(timeout: float = 3.0, zusatz_netze: list[str] | None = None) -> list[str]:
    """
    Sendet eine SSDP-M-SEARCH-Anfrage ueber alle lokalen Adapter und
    sammelt die LOCATION-URLs der antwortenden MediaRenderer.

    zusatz_netze: Netze ausserhalb des eigenen Subnetzes (z. B. hinter
    einem VPN). Dorthin geht die Anfrage per Unicast an jede Adresse.
    """
    anfrage = (
        "M-SEARCH * HTTP/1.1\r\n"
        f"HOST: {SSDP_ADDR[0]}:{SSDP_ADDR[1]}\r\n"
        'MAN: "ssdp:discover"\r\n'
        "MX: 2\r\n"
        f"ST: {ST_MEDIA_RENDERER}\r\n"
        "\r\n"
    ).encode("ascii")

    # Pro lokaler IP ein eigener Socket, der an diese IP gebunden ist
    sockets: list[socket.socket] = []
    for ip in lokale_ipv4_adressen():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
            s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
            # Ausgehenden Multicast-Verkehr ueber genau diesen Adapter schicken
            s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_IF,
                         socket.inet_aton(ip))
            s.bind((ip, 0))
            s.settimeout(0.3)
            sockets.append(s)
        except OSError:
            continue  # Adapter nicht nutzbar -> ueberspringen

    # Fallback: wenn keine Adresse ermittelt wurde, Standard-Socket verwenden
    if not sockets:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        s.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
        s.settimeout(0.3)
        sockets.append(s)

    # Zweimal senden - UDP kann verloren gehen
    for _ in range(2):
        for s in sockets:
            try:
                s.sendto(anfrage, SSDP_ADDR)
            except OSError:
                pass

    # Unicast-Suche in weiteren Netzen: eigener, nicht gebundener Socket,
    # damit Windows die Route (z. B. ueber den VPN-Adapter) selbst waehlt.
    ziele = netz_adressen(zusatz_netze or [])
    sendefehler: list[str] = []   # Diagnose: z. B. "Netz nicht erreichbar" (keine Route)
    if ziele:
        uni = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        uni.settimeout(0.3)
        sockets.append(uni)
        alt_host = f"HOST: {SSDP_ADDR[0]}:{SSDP_ADDR[1]}".encode("ascii")
        for _ in range(2):
            for ip in ziele:
                # Bei Unicast nennt HOST die Zieladresse (UPnP 1.1)
                einzel = anfrage.replace(alt_host, f"HOST: {ip}:{SSDP_ADDR[1]}".encode("ascii"))
                try:
                    uni.sendto(einzel, (ip, SSDP_ADDR[1]))
                except OSError as exc:
                    # z. B. Netz nicht erreichbar -> merken und naechste Adresse
                    if len(sendefehler) < 3:
                        sendefehler.append(f"{ip}: {exc}")

    locations: list[str] = []
    absender: set[str] = set()   # Diagnose: IP-Adressen, von denen Antworten kamen
    ende = time.monotonic() + timeout
    while time.monotonic() < ende:
        for s in sockets:
            try:
                daten, addr = s.recvfrom(65507)
            except (socket.timeout, OSError):
                continue
            absender.add(addr[0])
            for zeile in daten.decode("utf-8", errors="replace").split("\r\n"):
                schluessel, trenner, wert = zeile.partition(":")
                if trenner and schluessel.strip().lower() == "location":
                    url = wert.strip()
                    if url not in locations:
                        locations.append(url)
    for s in sockets:
        s.close()

    # Diagnose ins Protokoll: hilft bei "Geraete im anderen Netz werden nicht gefunden"
    if ziele:
        aus_zusatz = sorted(ip for ip in absender if ip in set(ziele))
        protokoll(f"Suche in weiteren Netzen ({', '.join(zusatz_netze or [])}): "
                  f"{len(ziele)} Adressen angefragt, Antworten von "
                  f"{', '.join(aus_zusatz) if aus_zusatz else 'keiner Adresse'}.")
        for fehler in sendefehler:
            protokoll(f"✗ Anfrage nicht gesendet ({fehler}) – fehlt eine Route/VPN zum Netz?")
        if not aus_zusatz and not sendefehler:
            protokoll("Hinweis: Aus den weiteren Netzen kam keine Antwort. Mögliche Ursachen: "
                      "Firewall blockiert eingehende UDP-Antworten, Router/VPN filtert UDP-Port 1900, "
                      "oder die Geräte antworten nicht auf Unicast. Abhilfe: Gerät per URL fest eintragen.")
    return locations


def renderer_laden(location: str) -> Renderer | None:
    """Laedt die Geraetebeschreibung und liest die Steuer-URLs aus."""
    try:
        with urllib.request.urlopen(location, timeout=5) as antwort:
            xml_daten = antwort.read()
        wurzel = ET.fromstring(xml_daten)
    except (urllib.error.URLError, OSError, ET.ParseError):
        return None

    # Basis-URL fuer relative controlURLs
    basis = wurzel.findtext(f"{NS_DEVICE}URLBase") or location
    name = wurzel.findtext(f".//{NS_DEVICE}friendlyName") or "Unbekannt"

    avt_url = None
    rc_url = None
    for dienst in wurzel.iter(f"{NS_DEVICE}service"):
        typ = (dienst.findtext(f"{NS_DEVICE}serviceType") or "").strip()
        ctrl = (dienst.findtext(f"{NS_DEVICE}controlURL") or "").strip()
        if not ctrl:
            continue
        voll = urllib.parse.urljoin(basis, ctrl)
        if typ.startswith("urn:schemas-upnp-org:service:AVTransport:"):
            avt_url = voll
        elif typ.startswith("urn:schemas-upnp-org:service:RenderingControl:"):
            rc_url = voll

    if not avt_url:
        return None
    host = urllib.parse.urlparse(location).hostname or ""
    udn = (wurzel.findtext(f".//{NS_DEVICE}UDN") or "").strip()
    return Renderer(name=name, location=location, host=host,
                    avtransport_url=avt_url, rendering_url=rc_url, udn=udn)


def avt_aktionen(renderer: Renderer) -> set[str] | None:
    """
    Liest aus der Dienstbeschreibung (SCPD) der Box, welche AVTransport-Aktionen sie anbietet,
    z. B. {"Play", "Stop", "SetNextAVTransportURI", ...}. None, wenn sich das nicht lesen laesst.
    Wird nur zur Diagnose genutzt (kann die Box nahtlos zum naechsten Titel wechseln?).
    """
    try:
        with urllib.request.urlopen(renderer.location, timeout=5) as antwort:
            wurzel = ET.fromstring(antwort.read())
        basis = wurzel.findtext(f"{NS_DEVICE}URLBase") or renderer.location
        for dienst in wurzel.iter(f"{NS_DEVICE}service"):
            if (dienst.findtext(f"{NS_DEVICE}serviceType") or "").strip().startswith(
                    "urn:schemas-upnp-org:service:AVTransport:"):
                scpd = (dienst.findtext(f"{NS_DEVICE}SCPDURL") or "").strip()
                if not scpd:
                    return None
                with urllib.request.urlopen(urllib.parse.urljoin(basis, scpd), timeout=5) as a2:
                    beschreibung = ET.fromstring(a2.read())
                # Jede <action> der SCPD hat ein <name>; Namensraum (service-1-0) wird ignoriert
                return {(n.text or "").strip()
                        for aktion in beschreibung.iter() if aktion.tag.split("}")[-1] == "action"
                        for n in aktion if n.tag.split("}")[-1] == "name"}
    except (urllib.error.URLError, OSError, ET.ParseError):
        return None
    return None


# Portbereich fuer die Neusuche: Die Geraete-URLs der Raumfeld-Boxen lagen bisher im
# dynamischen Bereich (z. B. :60092, :54631) und aendern sich offenbar bei einem Neustart
# der Box (Annahme aus zwei Beobachtungen, nicht dokumentiert).
PORT_BEREICH = (49152, 65535)


def port_neu_suchen(alte_url: str, bereich: tuple[int, int] = PORT_BEREICH,
                    parallel: int = 256, verbindungs_timeout: float = 0.5) -> Renderer | None:
    """
    Sucht eine bekannte Box, deren Geraete-URL nicht mehr antwortet, unter neuem Port:
      1. TCP-Verbindungsversuch auf jeden Port des Bereichs am selben Host (parallel)
      2. auf offenen Ports dieselbe Beschreibungsdatei abrufen (Pfad enthaelt die UUID der Box,
         z. B. /6fd00320-....xml) - so wird garantiert dieselbe Box gefunden
    Dauer: geschlossene Ports antworten sofort, sonst bis ca. 16384 / parallel * Timeout
    (bei den Standardwerten etwa 30 s). Rueckgabe: Renderer mit neuer URL oder None.
    """
    teile = urllib.parse.urlparse(alte_url)
    host, pfad = teile.hostname, teile.path
    if not host or not pfad or pfad == "/":
        return None
    gefunden: list[Renderer] = []
    fertig = threading.Event()   # Abbruch, sobald die Box gefunden ist

    def pruefen(port: int) -> None:
        if fertig.is_set() or port == teile.port:
            return
        try:
            with socket.create_connection((host, port), timeout=verbindungs_timeout):
                pass
        except OSError:
            return   # Port zu oder nicht erreichbar
        r = renderer_laden(f"{teile.scheme}://{host}:{port}{pfad}")
        if r is not None:
            gefunden.append(r)
            fertig.set()

    beginn = time.monotonic()
    with ThreadPoolExecutor(max_workers=parallel) as pool:
        # map() verbraucht die Ergebnisse nicht -> list() erzwingt das Abwarten
        list(pool.map(pruefen, range(bereich[0], bereich[1] + 1)))
    dauer = time.monotonic() - beginn
    if gefunden:
        protokoll(f"Box unter neuem Port gefunden ({dauer:.0f} s): {gefunden[0].name} → {gefunden[0].location}")
        return gefunden[0]
    protokoll(f"Box {host} unter keinem Port {bereich[0]}–{bereich[1]} gefunden ({dauer:.0f} s) – ausgeschaltet?")
    return None


def renderer_suchen(timeout: float = 3.0, zusatz_netze: list[str] | None = None,
                    bekannte_urls: list[str] | None = None) -> list[Renderer]:
    """
    Suche + Beschreibung laden; nach Namen sortiert.

    bekannte_urls: Geraete-URLs, die direkt abgefragt werden (z. B. manuell
    eingetragene oder zuletzt benutzte Lautsprecher). So erscheinen Geraete
    auch dann, wenn sie auf keine SSDP-Anfrage antworten.
    """
    locations = ssdp_suche(timeout, zusatz_netze)
    for url in bekannte_urls or []:
        if url and url not in locations:
            locations.append(url)
    gefunden: list[Renderer] = []
    direkt = set(bekannte_urls or [])
    for loc in locations:
        r = renderer_laden(loc)
        if r is None and loc in direkt:
            # Diagnose: gemerkte/eingetragene Adresse antwortet nicht (Box aus, IP/Port geaendert?)
            protokoll(f"Gemerktes Gerät nicht erreichbar: {loc}")
        # Doppelte vermeiden (gleiches Geraet unter mehreren URLs)
        if r and all(x.avtransport_url != r.avtransport_url for x in gefunden):
            gefunden.append(r)
    return sorted(gefunden, key=lambda r: r.name.lower())


# ---------------------------------------------------------------------------
# 2) Steuerung per SOAP
# ---------------------------------------------------------------------------

# Fehlercodes aus der UPnP-Spezifikation (AVTransport:1 und allgemeine UPnP-Fehler).
# Aus dem Gedaechtnis eingetragen, nicht gegen die Spezifikation geprueft - die Box
# liefert meist selbst eine Beschreibung, die dann Vorrang hat.
UPNP_FEHLERCODES = {
    401: "Ungültige Aktion", 402: "Ungültige Argumente", 501: "Aktion fehlgeschlagen",
    701: "Wechsel nicht möglich (Transition not available)", 702: "Kein Inhalt",
    703: "Lesefehler", 704: "Format nicht abspielbar", 705: "Transport gesperrt",
    714: "Ungültiger MIME-Typ", 715: "Box ist belegt (Content busy)",
    716: "Ressource nicht gefunden", 718: "Ungültige InstanceID",
}


def upnp_fehlertext(antwort: str) -> str:
    """
    Macht aus der Fehlerantwort einer Box (SOAP-Fault) einen lesbaren Text, z. B.
    'Fehler 714: Ungültiger MIME-Typ'. Frueher wurde die XML-Antwort nach 300 Zeichen
    abgeschnitten - genau vor dem <errorCode>, sodass die Ursache im Protokoll fehlte.
    Laesst sich die Antwort nicht lesen, kommt ihr Anfang (nur Text, ohne Tags) zurueck.
    """
    try:
        wurzel = ET.fromstring(antwort)
        werte = {e.tag.split("}")[-1]: (e.text or "").strip() for e in wurzel.iter()}
    except ET.ParseError:
        werte = {}
    code, beschreibung = werte.get("errorCode", ""), werte.get("errorDescription", "")
    if code or beschreibung:
        if not beschreibung and code.isdigit():
            beschreibung = UPNP_FEHLERCODES.get(int(code), "")
        return f"Fehler {code or '?'}" + (f": {beschreibung}" if beschreibung else "")
    # Fallback: Tags entfernen und kuerzen
    return re.sub(r"<[^>]+>", " ", antwort).strip()[:200] or "(leere Antwort)"


def soap_aufruf(control_url: str, service_typ: str, aktion: str,
                argumente: dict[str, object]) -> dict[str, str]:
    """Fuehrt eine UPnP-Aktion aus und gibt die Antwortwerte als Dict zurueck."""
    args_xml = "".join(f"<{k}>{xml_escape(str(v))}</{k}>"
                       for k, v in argumente.items())
    body = (
        '<?xml version="1.0" encoding="utf-8"?>'
        '<s:Envelope xmlns:s="http://schemas.xmlsoap.org/soap/envelope/" '
        's:encodingStyle="http://schemas.xmlsoap.org/soap/encoding/">'
        "<s:Body>"
        f'<u:{aktion} xmlns:u="{service_typ}">{args_xml}</u:{aktion}>'
        "</s:Body></s:Envelope>"
    ).encode("utf-8")

    anfrage = urllib.request.Request(
        control_url, data=body, method="POST",
        headers={"Content-Type": 'text/xml; charset="utf-8"',
                 "SOAPACTION": f'"{service_typ}#{aktion}"'})
    try:
        with urllib.request.urlopen(anfrage, timeout=10) as antwort:
            antwort_xml = antwort.read()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"UPnP-Aktion {aktion} fehlgeschlagen "
                           f"(HTTP {exc.code}): {upnp_fehlertext(detail)}") from exc
    except (urllib.error.URLError, OSError) as exc:
        raise RuntimeError(f"Lautsprecher nicht erreichbar: {exc}") from exc

    ergebnis: dict[str, str] = {}
    wurzel = ET.fromstring(antwort_xml)
    for elem in wurzel.iter():
        if elem.tag.endswith(f"{aktion}Response"):
            for kind in elem:
                ergebnis[kind.tag.split("}")[-1]] = kind.text or ""
            break
    return ergebnis


# Zuletzt protokollierter Fehler je (Adresse, Abfrage): gleiche Fehler nicht alle 3 s wiederholen
_gemeldete_fehler: dict[tuple[str, str], str] = {}


def avt(renderer: Renderer, aktion: str, **argumente) -> dict[str, str]:
    """
    Kurzform fuer AVTransport-Aufrufe (InstanceID ist immer 0).
    Befehle und Fehler werden protokolliert; die staendige Zustandsabfrage
    (GetTransportInfo) nicht, damit das Protokoll lesbar bleibt.
    """
    # Staendige Abfragen (Zustand, Titelanzeige) nicht protokollieren
    leise = aktion in ("GetTransportInfo", "GetPositionInfo")
    if not leise:
        # Nur kurze Werte zeigen (Metadaten-XML waere zu lang)
        kurz = {k: v for k, v in argumente.items() if k != "CurrentURIMetaData"}
        protokoll(f"→ {renderer.name}: {aktion} {kurz if kurz else ''}")
    try:
        ergebnis = soap_aufruf(renderer.avtransport_url, SERVICE_AVTRANSPORT, aktion,
                               {"InstanceID": 0, **argumente})
    except RuntimeError as exc:
        schluessel = (renderer.location, aktion)
        if not leise or _gemeldete_fehler.get(schluessel) != str(exc):
            protokoll(f"✗ {renderer.name}: {aktion} fehlgeschlagen: {exc}"
                      + (" (weitere gleiche Meldungen werden unterdrückt)" if leise else ""))
        if leise:
            _gemeldete_fehler[schluessel] = str(exc)
        raise
    if leise and _gemeldete_fehler.pop((renderer.location, aktion), None):
        protokoll(f"✓ {renderer.name}: antwortet wieder")
    if not leise:
        protokoll(f"← {renderer.name}: {aktion} OK")
    return ergebnis


def hole_zustand(renderer: Renderer) -> str:
    """Aktueller Zustand: PLAYING, PAUSED_PLAYBACK, STOPPED, TRANSITIONING ..."""
    return avt(renderer, "GetTransportInfo").get("CurrentTransportState", "")


def setze_lautstaerke(renderer: Renderer, lautstaerke: int) -> None:
    """Setzt die Lautstaerke (0-100)."""
    if not renderer.rendering_url:
        raise RuntimeError("Dieses Gerät bietet keine Lautstärkeregelung per UPnP an.")
    lautstaerke = max(0, min(100, int(lautstaerke)))
    soap_aufruf(renderer.rendering_url, SERVICE_RENDERING, "SetVolume",
                {"InstanceID": 0, "Channel": "Master", "DesiredVolume": lautstaerke})


def hole_lautstaerke(renderer: Renderer) -> int:
    """Liest die aktuelle Lautstaerke (0-100)."""
    if not renderer.rendering_url:
        raise RuntimeError("Keine Lautstärkeregelung verfügbar.")
    antwort = soap_aufruf(renderer.rendering_url, SERVICE_RENDERING, "GetVolume",
                          {"InstanceID": 0, "Channel": "Master"})
    return int(antwort.get("CurrentVolume", "0") or 0)


def _zeit_in_sekunden(text: str) -> int | None:
    """'0:03:25' oder '00:03:25.000' -> 205; 'NOT_IMPLEMENTED'/leer -> None."""
    try:
        teile = [float(t) for t in text.strip().split(":")]
    except ValueError:
        return None
    if len(teile) != 3:
        return None
    return int(teile[0] * 3600 + teile[1] * 60 + teile[2])


def didl_lesen(didl: str) -> dict[str, str]:
    """
    Liest Titel, Interpret, Album und Cover aus DIDL-Lite-Metadaten.
    Raumfeld/Internetradio liefern den laufenden Titel teils in einem eigenen Feld
    (z. B. "streamContent") - jedes Element mit diesem Namensende wird mitgenommen
    (Annahme, nicht an einer echten Box geprueft).
    """
    werte = {"titel": "", "interpret": "", "album": "", "cover": "", "sender": ""}
    if not didl or not didl.strip().startswith("<"):
        return werte
    try:
        wurzel = ET.fromstring(didl)
    except ET.ParseError:
        return werte
    for element in wurzel.iter():
        name = element.tag.rsplit("}", 1)[-1]          # Namensraum abschneiden
        text = (element.text or "").strip()
        if not text:
            continue
        if name == "title" and not werte["titel"]:
            werte["titel"] = text
        elif name in ("artist", "creator") and not werte["interpret"]:
            werte["interpret"] = text
        elif name == "album" and not werte["album"]:
            werte["album"] = text
        elif name == "albumArtURI" and not werte["cover"]:
            werte["cover"] = text
        elif name.lower().endswith("streamcontent") and text:
            werte["sender"] = werte["titel"]   # bei Radio ist "title" meist der Sendername
            werte["titel"] = text
    return werte


def hole_wiedergabe_info(renderer: Renderer) -> dict:
    """
    Was laeuft gerade auf der Box - egal, wer es gestartet hat (auch die Raumfeld-App)?
    Rueckgabe: zustand, titel, interpret, album, cover, position, dauer (Sekunden oder None), uri.
    """
    zustand = avt(renderer, "GetTransportInfo").get("CurrentTransportState", "")
    pos = avt(renderer, "GetPositionInfo")
    info = didl_lesen(pos.get("TrackMetaData", ""))
    info.update(zustand=zustand,
                position=_zeit_in_sekunden(pos.get("RelTime", "")),
                dauer=_zeit_in_sekunden(pos.get("TrackDuration", "")),
                uri=pos.get("TrackURI", ""))
    return info


def baue_didl(titel: str, stream_url: str) -> str:
    """DIDL-Lite-Metadaten (Titel, Format) - viele Renderer verlangen diese."""
    return (
        '<DIDL-Lite xmlns="urn:schemas-upnp-org:metadata-1-0/DIDL-Lite/" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" '
        'xmlns:upnp="urn:schemas-upnp-org:metadata-1-0/upnp/">'
        '<item id="raumfeldremote" parentID="0" restricted="1">'
        f"<dc:title>{xml_escape(titel)}</dc:title>"
        "<upnp:class>object.item.audioItem.musicTrack</upnp:class>"
        f'<res protocolInfo="http-get:*:audio/mpeg:*">{xml_escape(stream_url)}</res>'
        "</item></DIDL-Lite>"
    )
