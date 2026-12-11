#!/usr/bin/env python3
import curses
import math
import os
import subprocess
import sys
import tempfile
import time
import wave

# Deine 7 bestehenden Spieldateien direkt einbinden
import Fliegenfaenger
import racer
import ZX81_Trackandfield
import zx81gta
import zx81gtap
import zx81wintergames
import zx81cliffdiving

SPIELE = (
    ("1. FLIEGENFAENGER", Fliegenfaenger.main, "~/.fliegenfaenger_highscore.txt", "PKT"),
    ("2. GRAND PRIX RACER", racer.main, "~/.zx81_racer_highscore.txt", "M"),
    ("3. TRACK & FIELD", ZX81_Trackandfield.main, "~/.zx81_fuenfkampf_highscore.txt", "PKT"),
    ("4. MINI GTA (CLASSIC)", zx81gta.main, "~/.zx81_mini_gta_highscore.txt", "PKT"),
    ("5. MINI GTA (POLIZEI)", zx81gtap.main, "~/.zx81_mini_gta_highscore.txt", "PKT"),
    ("6. WINTER GAMES", zx81wintergames.main, "~/.zx81_wintergames_highscore.txt", "PKT"),
    ("7. CLIFF DIVING", zx81cliffdiving.main, "~/.zx81_cliffdiving_highscore.txt", "PKT"),
)

MENUE_MELODIE = (
    (523, 0.16), (659, 0.16), (784, 0.16), (1046, 0.32),
    (784, 0.16), (1046, 0.32), (0, 0.16),
    (587, 0.16), (698, 0.16), (880, 0.16), (1175, 0.32),
    (880, 0.16), (1175, 0.32), (0, 0.16),
    (659, 0.16), (784, 0.16), (988, 0.16), (1318, 0.32),
    (1175, 0.16), (1046, 0.16), (880, 0.16), (784, 0.32),
    (659, 0.24), (587, 0.24), (523, 0.48), (0, 0.40),
)

def lade_rekord(pfad_kurz):
    pfad = os.path.expanduser(pfad_kurz)
    if os.path.exists(pfad):
        try:
            with open(pfad, "r", encoding="utf-8") as f:
                return int(f.read().strip())
        except Exception:
            return 0
    return 0

def spiele_ton(frequenz, dauer):
    samplerate = 22050
    anzahl_samples = int(samplerate * dauer)
    fd, pfad = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    with wave.open(pfad, "w") as wav_datei:
        wav_datei.setnchannels(1)
        wav_datei.setsampwidth(1)
        wav_datei.setframerate(samplerate)
        daten = bytearray()
        for i in range(anzahl_samples):
            wert = 180 if math.sin(2 * math.pi * frequenz * (i / samplerate)) >= 0 else 75
            daten.append(wert)
        wav_datei.writeframes(daten)
    subprocess.Popen(
        f"afplay '{pfad}' && rm -f '{pfad}'",
        shell=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

def erzeuge_melodie_wav():
    samplerate = 22050
    fd, pfad = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    with wave.open(pfad, "w") as wav_datei:
        wav_datei.setnchannels(1)
        wav_datei.setsampwidth(1)
        wav_datei.setframerate(samplerate)
        daten = bytearray()
        for freq, dauer in MENUE_MELODIE:
            samples = int(samplerate * dauer)
            if freq == 0:
                daten.extend([128] * samples)
            else:
                for i in range(samples):
                    wert = 175 if math.sin(2 * math.pi * freq * (i / samplerate)) >= 0 else 80
                    daten.append(wert)
        wav_datei.writeframes(daten)
    return pfad

def zeige_credits(stdscr):
    stdscr.nodelay(False)
    stdscr.erase()
    stdscr.addstr(1, 4, "=== ZX81 RETRO CREDITS ===")
    stdscr.addstr(3, 1, "──────────────────────────────")
    stdscr.addstr(5, 2, "ENTWICKELT VON:")
    stdscr.addstr(6, 4, "*** VOLKER ***")
    stdscr.addstr(8, 2, "MIT TATKRAEFTIGER HILFE VON:")
    stdscr.addstr(9, 4, "*** GEMINI ***")
    stdscr.addstr(11, 2, "ENTSTEHUNGSZEIT:")
    stdscr.addstr(12, 4, "INNERHALB VON 2 TAGEN!")
    stdscr.addstr(14, 1, "──────────────────────────────")
    stdscr.addstr(16, 2, "7 KLASSIKER IN ECHTER 32X24")
    stdscr.addstr(17, 2, "1K-ZX81 OPTIK & 8-BIT SOUND.")
    stdscr.addstr(20, 2, "[LEERTASTE] ZURUECK ZUM MENU")
    stdscr.refresh()
    while True:
        if stdscr.getch() in (32, 10, 13, ord("c"), ord("C"), ord("q"), ord("Q")):
            spiele_ton(660, 0.08)
            break
    stdscr.nodelay(True)

def main(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    hoehe, breite = stdscr.getmaxyx()
    if hoehe < 22 or breite < 32:
        stdscr.nodelay(False)
        stdscr.addstr(0, 0, f"Terminal zu klein ({breite}x{hoehe}).")
        stdscr.addstr(1, 0, "Bitte auf mindestens 32x24 vergroessern!")
        stdscr.getch()
        return

    curses.start_color()
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)
    stdscr.bkgd(" ", curses.color_pair(1))

    melodie_wav = erzeuge_melodie_wav()
    musik_aktiv = True
    musik_prozess = None
    auswahl = 0
    tick = 0

    def stoppe_musik():
        nonlocal musik_prozess
        if musik_prozess is not None and musik_prozess.poll() is None:
            musik_prozess.terminate()
            musik_prozess.wait()
        musik_prozess = None

    try:
        while True:
            if musik_aktiv:
                if musik_prozess is None or musik_prozess.poll() is not None:
                    musik_prozess = subprocess.Popen(
                        ["afplay", melodie_wav],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                    )
            else:
                stoppe_musik()

            stdscr.erase()
            stdscr.addstr(0, 2, "=== ZX81 KASSETTEN-MENU ===")

            for idx, (titel, _, _, _) in enumerate(SPIELE):
                zeiger = ">" if idx == auswahl else " "
                stdscr.addstr(2 + idx, 0, f"{zeiger} {titel}")

            _, spiel_funktion, hs_pfad, einheit = SPIELE[auswahl]
            rekord = lade_rekord(hs_pfad)
            ton_status = "AN " if musik_aktiv else "AUS"

            stdscr.addstr(10, 0, "-" * 32)
            stdscr.addstr(11, 1, f"REKORD: {rekord:<9} TON:[M]{ton_status}")
            stdscr.addstr(13, 1, "[1-7] START  [C] CREDITS")
            stdscr.addstr(14, 1, "[ENTER] LADEN  [Q] ENDE")

            spule = ("(O)", "(/)", "(-)", "(\\)")[(tick // 2) % 4] if musik_aktiv else "(O)"
            stdscr.addstr(16, 7, "╔════════════════╗")
            stdscr.addstr(17, 7, "║  ZX81 TAPE 7x  ║")
            stdscr.addstr(18, 7, f"║   {spule}===={spule}   ║")
            stdscr.addstr(19, 7, "╚════════════════╝")
            stdscr.refresh()

            taste = stdscr.getch()
            if taste in (curses.KEY_UP, ord("w"), ord("W")):
                auswahl = (auswahl - 1) % len(SPIELE)
                if not musik_aktiv:
                    spiele_ton(520, 0.03)
            elif taste in (curses.KEY_DOWN, ord("s"), ord("S")):
                auswahl = (auswahl + 1) % len(SPIELE)
                if not musik_aktiv:
                    spiele_ton(440, 0.03)
            elif taste in (ord("m"), ord("M")):
                musik_aktiv = not musik_aktiv
            elif taste in (ord("c"), ord("C")):
                spiele_ton(660, 0.07)
                zeige_credits(stdscr)
            elif ord("1") <= taste <= ord("7"):
                auswahl = taste - ord("1")
                stoppe_musik()
                spiele_ton(660, 0.07)
                SPIELE[auswahl][1](stdscr)
                stdscr.nodelay(True)
            elif taste in (10, 13, curses.KEY_ENTER, 32):
                stoppe_musik()
                spiele_ton(660, 0.07)
                spiel_funktion(stdscr)
                stdscr.nodelay(True)
            elif taste in (ord("q"), ord("Q")):
                stoppe_musik()
                spiele_ton(330, 0.1)
                time.sleep(0.12)
                return

            tick += 1
            time.sleep(0.08)
    finally:
        stoppe_musik()
        if os.path.exists(melodie_wav):
            os.remove(melodie_wav)

if __name__ == "__main__":
    sys.stdout.write("\x1b[8;24;35t")
    sys.stdout.flush()
    time.sleep(0.1)
    curses.wrapper(main)
