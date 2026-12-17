"""
Zugriff auf den Webdienst des Raumfeld-Hosts (Port 47365).

Wozu: Der Host legt den virtuellen Lautsprecher eines Raums beim Wechsel in den Standby und
zurueck NEU an (neue Kennung, neuer Port). Die alte Adresse antwortet dann nicht mehr. Ueber
den Host laesst sich der Raum aufwecken und die aktuelle Adresse erfragen.

Die Befehle sind nicht offiziell dokumentiert. Vorbild: der Raumfeld-Provider von
Music Assistant (getZones, listDevices, leaveStandby, connectRoomsToZone).
"""

from __future__ import annotations

import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass

from .protokoll import protokoll

HOST_PORT = 47365


@dataclass
class Raum:
    """Ein Raum, wie ihn der Host in getZones meldet."""
    name: str
    udn: str
    standby: bool      # True, wenn der Raum (manuell oder automatisch) schlaeft
    in_zone: bool      # False = kein virtueller Lautsprecher vorhanden


def _abrufen(ip: str, pfad: str, timeout: float = 5.0) -> str | None:
    """GET auf den Host (Weiterleitungen folgt urllib selbst). None bei jedem Fehler."""
    try:
        with urllib.request.urlopen(f"http://{ip}:{HOST_PORT}/{pfad}", timeout=timeout) as antwort:
            return antwort.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, OSError, ValueError):
        return None


def zonen_lesen(xml: str) -> list[Raum]:
    """Macht aus der getZones-Antwort eine Raumliste (leer, wenn sie nicht lesbar ist)."""
    try:
        wurzel = ET.fromstring(xml)
    except ET.ParseError:
        return []
    raeume: list[Raum] = []
    for pfad, in_zone in (("zones/zone/room", True), ("unassignedRooms/room", False)):
        for element in wurzel.iterfind(pfad):
            name, udn = element.get("name"), element.get("udn")
            if name and udn:
                standby = "STANDBY" in (element.get("powerState") or "").upper()
                raeume.append(Raum(name, udn, standby, in_zone))
    return raeume


def host_finden(ips: list[str]) -> tuple[str, list[Raum]] | None:
    """Probiert die bekannten Geraete-IPs durch, bis eine als Raumfeld-Host antwortet."""
    for ip in dict.fromkeys(i for i in ips if i):
        xml = _abrufen(ip, "getZones", timeout=3.0)
        raeume = zonen_lesen(xml) if xml else []
        if raeume:
            return ip, raeume
    return None


def geraete_adressen(ip: str) -> list[str]:
    """Aktuelle Geraete-URLs laut Host (listDevices)."""
    xml = _abrufen(ip, "listDevices")
    if not xml:
        return []
    try:
        wurzel = ET.fromstring(xml)
    except ET.ParseError:
        return []
    return [g.get("location") for g in wurzel.iter("device") if g.get("location")]


def raum_zu(name: str, raeume: list[Raum]) -> Raum | None:
    """
    Findet den Raum zu einem Lautsprechernamen. Der physische Lautsprecher heisst meist
    "Speaker <Raum>" (Annahme aus dem Protokoll: "Speaker Buero" neben "Buero").
    """
    gesucht = name.removeprefix("Speaker ").strip().lower()
    return next((r for r in raeume if r.name.strip().lower() == gesucht), None)


def wecken(ips: list[str], name: str) -> str | None:
    """
    Weckt den Raum zum Lautsprecher und sorgt dafuer, dass er einer Zone angehoert
    (sonst gibt es keinen virtuellen Lautsprecher). Rueckgabe: IP des Hosts oder None.
    """
    treffer = host_finden(ips)
    if treffer is None:
        protokoll(f"Aufwecken: kein Raumfeld-Host auf Port {HOST_PORT} gefunden.")
        return None
    ip, raeume = treffer
    raum = raum_zu(name, raeume)
    if raum is None:
        protokoll(f"Aufwecken: Der Host kennt keinen Raum zu „{name}“.")
        return ip
    kennung = urllib.parse.quote(raum.udn, safe="")
    if raum.standby:
        ok = _abrufen(ip, f"leaveStandby?roomUDN={kennung}", timeout=10.0) is not None
        protokoll(f"Aufwecken: {raum.name} aus dem Standby – {'gesendet' if ok else 'fehlgeschlagen'}")
    if not raum.in_zone:
        ok = _abrufen(ip, f"connectRoomsToZone?roomUDNs={kennung}", timeout=10.0) is not None
        protokoll(f"Aufwecken: Zone für {raum.name} {'angelegt' if ok else 'nicht angelegt'}")
    return ip
