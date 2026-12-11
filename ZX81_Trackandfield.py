#!/usr/bin/env python3
import curses
import math
import os
import random
import subprocess
import sys
import tempfile
import time
import wave

HIGHSCORE_DATEI = os.path.expanduser("~/.zx81_fuenfkampf_highscore.txt")

def lade_highscore():
    if os.path.exists(HIGHSCORE_DATEI):
        try:
            with open(HIGHSCORE_DATEI, "r", encoding="utf-8") as f:
                return int(f.read().strip())
        except Exception:
            return 0
    return 0

def speichere_highscore(neuer_rekord):
    try:
        with open(HIGHSCORE_DATEI, "w", encoding="utf-8") as f:
            f.write(str(neuer_rekord))
            f.flush()
            os.fsync(f.fileno())
    except Exception:
        pass

def spiele_ton(frequenz, dauer):
    samplerate = 22050
    anzahl_samples = int(samplerate * dauer)
    fd, pfad = tempfile.mkstemp(suffix=".wav")
    os.close(fd)
    with wave.open(pfad, 'w') as wav_datei:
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
        stderr=subprocess.DEVNULL
    )

def zeichne_stadion(stdscr, start_zeile=1):
    """Zeichnet Flutlichtmasten, olympisches Feuer und Zuschauertribuene."""
    kulisse = (
        "  [###]        *         [###]  ",
        "    |         ( )          |    ",
        "  ▒▒▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▒▒  ",
        "  ▓▓▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▓▓  ",
    )
    for idx, zeile in enumerate(kulisse):
        if start_zeile + idx < 22:
            stdscr.addstr(start_zeile + idx, 0, zeile[:32])

def zeichne_laeufer(stdscr, y_fuss, x, schritt):
    """Zeichnet einen kleinen zweizeiligen ZX81-Athleten in Bewegung."""
    if 1 <= x <= 29:
        stdscr.addstr(y_fuss - 1, x, "O")
        stdscr.addstr(y_fuss, x, "/\\" if schritt % 2 == 0 else "||")

def warte_auf_space(stdscr):
    stdscr.nodelay(False)
    curses.flushinp()
    while True:
        if stdscr.getch() == 32:
            spiele_ton(660, 0.08)
            break
    stdscr.nodelay(True)

def zeige_startbildschirm(stdscr, highscore):
    stdscr.erase()
    zeichne_stadion(stdscr, 1)
    stdscr.addstr(6, 4, "=== ZX81 FUENFKAMPF ===")
    stdscr.addstr(8, 2, f"GESAMTREKORD: {highscore} PKT")
    stdscr.addstr(10, 2, "1. 100M SPRINT   [Y/X]")
    stdscr.addstr(11, 2, "2. WEITSPRUNG    [Y/X + SPACE]")
    stdscr.addstr(12, 2, "3. SPEERWURF     [Y/X + SPACE]")
    stdscr.addstr(13, 2, "4. 110M HUERDEN  [Y/X + SPACE]")
    stdscr.addstr(14, 2, "5. HOCHSPRUNG    [SPACE]")
    stdscr.addstr(16, 2, "TIPP: Y/Z & X IM WECHSEL!")
    stdscr.addstr(19, 2, "[LEERTASTE] ZUM STARTEN...")
    stdscr.refresh()
    warte_auf_space(stdscr)

def disziplin_sprint(stdscr):
    stdscr.erase()
    zeichne_stadion(stdscr, 1)
    stdscr.addstr(6, 4, "DISZIPLIN 1: 100M SPRINT")
    stdscr.addstr(8, 2, "HAEMMERE ABWECHSELND AUF")
    stdscr.addstr(9, 2, "[Y] (ODER Z) UND [X]!")
    stdscr.addstr(15, 2, "[LEERTASTE] FUER STARTBLOCK...")
    stdscr.refresh()
    warte_auf_space(stdscr)

    stdscr.erase()
    zeichne_stadion(stdscr, 1)
    stdscr.addstr(10, 7, "AUF DIE PLAETZE...")
    stdscr.refresh()
    spiele_ton(440, 0.1)
    time.sleep(0.8)
    stdscr.addstr(10, 7, "FERTIG...         ")
    stdscr.refresh()
    spiele_ton(440, 0.1)
    time.sleep(random.uniform(0.6, 1.4))
    spiele_ton(880, 0.25)

    distanz = 0.0
    letzte_taste = None
    start_zeit = time.time()

    while distanz < 100.0:
        zeit = time.time() - start_zeit
        stdscr.erase()
        stdscr.addstr(0, 0, f"100M SPRINT   ZEIT: {zeit:.2f} S")
        zeichne_stadion(stdscr, 2)

        # Tartanbahn und Ziellinie
        pos = min(27, int((distanz / 100.0) * 27))
        stdscr.addstr(10, 1, "----------------------------")
        stdscr.addstr(13, 1, "============================")
        stdscr.addstr(11, 29, "█")
        stdscr.addstr(12, 29, "█")
        zeichne_laeufer(stdscr, 12, 1 + pos, int(distanz))

        stdscr.addstr(16, 2, f"STRECKE: {int(distanz)} / 100 M")
        stdscr.refresh()

        taste = stdscr.getch()
        if taste in (ord('y'), ord('Y'), ord('z'), ord('Z')) and letzte_taste != 'L':
            distanz += 1.65
            letzte_taste = 'L'
            spiele_ton(220, 0.02)
        elif taste in (ord('x'), ord('X')) and letzte_taste != 'R':
            distanz += 1.65
            letzte_taste = 'R'
            spiele_ton(260, 0.02)
        time.sleep(0.02)

    end_zeit = time.time() - start_zeit
    punkte = max(100, int(1000 - (end_zeit - 9.5) * 140))
    stdscr.erase()
    zeichne_stadion(stdscr, 1)
    stdscr.addstr(8, 4, f"ZIEL! ZEIT: {end_zeit:.2f} SEK")
    stdscr.addstr(10, 4, f"PUNKTE: +{punkte}")
    stdscr.addstr(16, 2, "[LEERTASTE] WEITER...")
    stdscr.refresh()
    warte_auf_space(stdscr)
    return punkte

def disziplin_weitsprung(stdscr):
    stdscr.erase()
    zeichne_stadion(stdscr, 1)
    stdscr.addstr(6, 4, "DISZIPLIN 2: WEITSPRUNG")
    stdscr.addstr(8, 2, "1. ANLAUF MIT [Y/Z] UND [X]")
    stdscr.addstr(10, 2, "2. VOR DEM BALKEN (█) MIT")
    stdscr.addstr(11, 5, "[LEERTASTE] ABSPRINGEN!")
    stdscr.addstr(16, 2, "[LEERTASTE] FUER ANLAUF...")
    stdscr.refresh()
    warte_auf_space(stdscr)

    pos = 1.0
    tempo = 0.0
    letzte_taste = None
    balken = 18
    abgesprungen = False

    while pos < balken + 1.5:
        stdscr.erase()
        stdscr.addstr(0, 0, f"WEITSPRUNG   TEMPO: {int(tempo*100)}%")
        zeichne_stadion(stdscr, 2)

        # Anlaufbahn, weißer Balken und Sandgrube
        stdscr.addstr(13, 1, "=" * balken + "█" + "░" * 11)
        zeichne_laeufer(stdscr, 12, int(pos), int(pos * 2))
        stdscr.refresh()

        taste = stdscr.getch()
        if taste == 32 and pos > 5:
            abgesprungen = True
            break
        elif taste in (ord('y'), ord('Y'), ord('z'), ord('Z')) and letzte_taste != 'L':
            tempo = min(1.0, tempo + 0.09)
            letzte_taste = 'L'
            spiele_ton(240, 0.02)
        elif taste in (ord('x'), ord('X')) and letzte_taste != 'R':
            tempo = min(1.0, tempo + 0.09)
            letzte_taste = 'R'
            spiele_ton(280, 0.02)

        pos += 0.15 + tempo * 0.45
        tempo = max(0.0, tempo - 0.015)
        time.sleep(0.03)

    stdscr.erase()
    zeichne_stadion(stdscr, 1)
    if not abgesprungen or pos > balken:
        stdscr.addstr(8, 6, "*** UEBERGETRETEN! ***")
        stdscr.addstr(10, 6, "WEITE: 0.00 M (0 PKT)")
        spiele_ton(130, 0.3)
        punkte = 0
    else:
        abstand_balken = balken - pos
        genauigkeit = max(0.5, 1.0 - (abstand_balken * 0.08))
        weite = round(4.5 + (tempo * 4.4 * genauigkeit), 2)
        punkte = int(weite * 110)
        for step in range(1, 8):
            stdscr.erase()
            zeichne_stadion(stdscr, 2)
            stdscr.addstr(13, 1, "=" * balken + "█" + "░" * 11)
            bogen_y = 12 - int(math.sin((step / 7.0) * math.pi) * 4)
            zeichne_laeufer(stdscr, bogen_y, balken + step, 0)
            stdscr.refresh()
            spiele_ton(400 + step * 50, 0.03)
            time.sleep(0.06)
        stdscr.addstr(7, 5, f"SPRUNGWEITE: {weite:.2f} M")
        stdscr.addstr(9, 5, f"PUNKTE: +{punkte}")

    stdscr.addstr(16, 2, "[LEERTASTE] WEITER...")
    stdscr.refresh()
    warte_auf_space(stdscr)
    return punkte

def disziplin_speerwurf(stdscr):
    stdscr.erase()
    zeichne_stadion(stdscr, 1)
    stdscr.addstr(6, 4, "DISZIPLIN 3: SPEERWURF")
    stdscr.addstr(8, 2, "1. ANLAUF MIT [Y/Z] UND [X]")
    stdscr.addstr(10, 2, "2. VOR DER LINIE (█) MIT")
    stdscr.addstr(11, 5, "[LEERTASTE] ABWERFEN!")
    stdscr.addstr(16, 2, "[LEERTASTE] FUER START...")
    stdscr.refresh()
    warte_auf_space(stdscr)

    pos = 1.0
    tempo = 0.0
    letzte_taste = None
    linie = 19
    geworfen = False

    while pos < linie + 1.0:
        stdscr.erase()
        stdscr.addstr(0, 0, f"SPEERWURF    KRAFT: {int(tempo*100)}%")
        zeichne_stadion(stdscr, 2)
        stdscr.addstr(13, 1, "=" * linie + "█" + "·" * 10)
        zeichne_laeufer(stdscr, 12, int(pos), int(pos * 2))
        if int(pos) + 1 <= 30:
            stdscr.addstr(11, int(pos) + 1, "─")
        stdscr.refresh()

        taste = stdscr.getch()
        if taste == 32 and pos > 5:
            geworfen = True
            break
        elif taste in (ord('y'), ord('Y'), ord('z'), ord('Z')) and letzte_taste != 'L':
            tempo = min(1.0, tempo + 0.085)
            letzte_taste = 'L'
            spiele_ton(250, 0.02)
        elif taste in (ord('x'), ord('X')) and letzte_taste != 'R':
            tempo = min(1.0, tempo + 0.085)
            letzte_taste = 'R'
            spiele_ton(290, 0.02)

        pos += 0.15 + tempo * 0.42
        tempo = max(0.0, tempo - 0.015)
        time.sleep(0.03)

    stdscr.erase()
    zeichne_stadion(stdscr, 1)
    if not geworfen or pos > linie:
        stdscr.addstr(8, 6, "*** UEBERGETRETEN! ***")
        stdscr.addstr(10, 6, "WEITE: 0.00 M (0 PKT)")
        spiele_ton(130, 0.3)
        punkte = 0
    else:
        linie_bonus = max(0.6, 1.0 - ((linie - pos) * 0.06))
        weite = round(45.0 + (tempo * 48.0 * linie_bonus), 2)
        punkte = int(weite * 11)
        for step in range(1, 11):
            stdscr.erase()
            zeichne_stadion(stdscr, 2)
            stdscr.addstr(13, 1, "=" * linie + "█" + "·" * 10)
            zeichne_laeufer(stdscr, 12, linie - 1, 1)
            speer_y = 11 - int(math.sin((step / 10.0) * math.pi) * 5)
            stdscr.addstr(speer_y, linie + step, "/" if step < 6 else "\\")
            stdscr.refresh()
            spiele_ton(500 + step * 40, 0.03)
            time.sleep(0.05)
        stdscr.addstr(7, 5, f"WURFWEITE: {weite:.2f} M")
        stdscr.addstr(9, 5, f"PUNKTE: +{punkte}")

    stdscr.addstr(16, 2, "[LEERTASTE] WEITER...")
    stdscr.refresh()
    warte_auf_space(stdscr)
    return punkte

def disziplin_huerden(stdscr):
    stdscr.erase()
    zeichne_stadion(stdscr, 1)
    stdscr.addstr(6, 3, "DISZIPLIN 4: 110M HUERDEN")
    stdscr.addstr(8, 2, "LAUFE MIT [Y/Z] UND [X].")
    stdscr.addstr(10, 2, "SPRINGE UEBER DIE HUERDEN (╥)")
    stdscr.addstr(11, 2, "MIT DER [LEERTASTE]!")
    stdscr.addstr(16, 2, "[LEERTASTE] FUER START...")
    stdscr.refresh()
    warte_auf_space(stdscr)

    distanz = 0.0
    letzte_taste = None
    sprung_timer = 0
    huerden = [20, 42, 64, 86]
    umgeworfen = 0
    start_zeit = time.time()

    while distanz < 110.0:
        zeit = time.time() - start_zeit
        stdscr.erase()
        stdscr.addstr(0, 0, f"110M HUERDEN  ZEIT: {zeit:.1f}S")
        zeichne_stadion(stdscr, 2)

        spieler_x = 5
        spieler_y_fuss = 10 if sprung_timer > 0 else 12
        stdscr.addstr(13, 1, "=" * 30)
        zeichne_laeufer(stdscr, spieler_y_fuss, spieler_x, int(distanz))

        for h in list(huerden):
            rel_x = int(h - distanz) + spieler_x
            if 1 <= rel_x <= 30:
                stdscr.addstr(12, rel_x, "╥")
            if abs(h - distanz) < 0.9:
                if sprung_timer == 0:
                    umgeworfen += 1
                    spiele_ton(140, 0.12)
                    distanz += 1.2
                huerden.remove(h)

        stdscr.addstr(16, 2, f"STRECKE: {int(distanz)}/110M  FEHLER: {umgeworfen}")
        stdscr.refresh()

        taste = stdscr.getch()
        if taste == 32 and sprung_timer == 0:
            sprung_timer = 7
            spiele_ton(520, 0.05)
        elif taste in (ord('y'), ord('Y'), ord('z'), ord('Z')) and letzte_taste != 'L':
            distanz += 1.6
            letzte_taste = 'L'
            spiele_ton(220, 0.02)
        elif taste in (ord('x'), ord('X')) and letzte_taste != 'R':
            distanz += 1.6
            letzte_taste = 'R'
            spiele_ton(260, 0.02)

        if sprung_timer > 0:
            sprung_timer -= 1
            distanz += 0.45

        time.sleep(0.03)

    end_zeit = time.time() - start_zeit + (umgeworfen * 0.8)
    punkte = max(100, int(1000 - (end_zeit - 11.0) * 90))
    stdscr.erase()
    zeichne_stadion(stdscr, 1)
    stdscr.addstr(7, 4, f"ZEIT (INKL. STRAFE): {end_zeit:.2f}S")
    stdscr.addstr(9, 4, f"UMGEWORFENE HUERDEN: {umgeworfen}")
    stdscr.addstr(11, 4, f"PUNKTE: +{punkte}")
    stdscr.addstr(16, 2, "[LEERTASTE] WEITER...")
    stdscr.refresh()
    warte_auf_space(stdscr)
    return punkte

def disziplin_hochsprung(stdscr):
    stdscr.erase()
    zeichne_stadion(stdscr, 1)
    stdscr.addstr(6, 4, "DISZIPLIN 5: HOCHSPRUNG")
    stdscr.addstr(8, 2, "1. [LEERTASTE] STARTET ANLAUF.")
    stdscr.addstr(10, 2, "2. DRUECKE IM RICHTIGEN MOMENT")
    stdscr.addstr(11, 5, "ERNEUT [LEERTASTE] FUER")
    stdscr.addstr(12, 5, "DEN ABSPRUNG UEBER DIE LATTE!")
    stdscr.addstr(16, 2, "[LEERTASTE] BEREIT...")
    stdscr.refresh()
    warte_auf_space(stdscr)

    hoehe_cm = 190
    beste_hoehe = 0
    versuche = 3

    while versuche > 0 and hoehe_cm <= 240:
        stdscr.erase()
        zeichne_stadion(stdscr, 1)
        stdscr.addstr(7, 4, f"AKTUELLE HOEHE: {hoehe_cm} CM")
        stdscr.addstr(9, 4, f"VERBLEIBENDE VERSUCHE: {versuche}")
        stdscr.addstr(15, 4, "[LEERTASTE] FUER ANLAUF...")
        stdscr.refresh()
        warte_auf_space(stdscr)

        latte_x = 22
        sprung_punkt = 18
        pos = 2
        geschafft = False
        tempo = max(0.025, 0.065 - (hoehe_cm - 190) * 0.0007)

        while pos < latte_x + 2:
            stdscr.erase()
            stdscr.addstr(0, 0, f"HOCHSPRUNG: {hoehe_cm} CM  VERS.: {versuche}")
            zeichne_stadion(stdscr, 2)
            stdscr.addstr(14, 1, "=" * 21 + "█" + "░" * 8)
            stdscr.addstr(10, latte_x, "T")
            stdscr.addstr(11, latte_x, "|")
            stdscr.addstr(12, latte_x, "|")
            stdscr.addstr(13, latte_x, "|")
            zeichne_laeufer(stdscr, 13, pos, pos)
            stdscr.refresh()

            if stdscr.getch() == 32:
                toleranz = max(1, 3 - (hoehe_cm - 190) // 20)
                if abs(pos - sprung_punkt) <= toleranz:
                    geschafft = True
                    break

            pos += 1
            spiele_ton(200 + pos * 15, 0.02)
            time.sleep(tempo)

        stdscr.erase()
        if geschafft:
            beste_hoehe = hoehe_cm
            sprung_bogen = (11, 9, 8, 9, 11, 13)
            for step, y_pos in enumerate(sprung_bogen):
                stdscr.erase()
                zeichne_stadion(stdscr, 2)
                stdscr.addstr(14, 1, "=" * 21 + "█" + "░" * 8)
                stdscr.addstr(10, latte_x, "T")
                stdscr.addstr(11, latte_x, "|")
                stdscr.addstr(12, latte_x, "|")
                stdscr.addstr(13, latte_x, "|")
                stdscr.addstr(y_pos, sprung_punkt + step + 1, "O")
                stdscr.refresh()
                spiele_ton(500 + step * 90, 0.04)
                time.sleep(0.07)
            stdscr.addstr(6, 6, f"UEBERSPRUNGEN: {hoehe_cm} CM!")
            hoehe_cm += 10
            versuche = 3
            time.sleep(1.2)
        else:
            versuche -= 1
            zeichne_stadion(stdscr, 1)
            stdscr.addstr(9, 7, "*** GERISSEN! ***")
            spiele_ton(130, 0.25)
            time.sleep(1.2)

    punkte = beste_hoehe * 4
    stdscr.erase()
    zeichne_stadion(stdscr, 1)
    stdscr.addstr(8, 4, f"BESTHOEHE: {beste_hoehe} CM")
    stdscr.addstr(10, 4, f"PUNKTE: +{punkte}")
    stdscr.addstr(16, 2, "[LEERTASTE] ZUR SIEGEREHRUNG")
    stdscr.refresh()
    warte_auf_space(stdscr)
    return punkte

def main(stdscr):
    curses.curs_set(0)
    hoehe, breite = stdscr.getmaxyx()
    if hoehe < 23 or breite < 32:
        stdscr.nodelay(False)
        stdscr.addstr(0, 0, f"Terminal zu klein ({breite}x{hoehe}).")
        stdscr.addstr(1, 0, "Bitte auf mindestens 32x24 vergroessern!")
        stdscr.getch()
        return

    curses.start_color()
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)
    stdscr.bkgd(' ', curses.color_pair(1))

    highscore = lade_highscore()
    zeige_startbildschirm(stdscr, highscore)

    while True:
        p1 = disziplin_sprint(stdscr)
        p2 = disziplin_weitsprung(stdscr)
        p3 = disziplin_speerwurf(stdscr)
        p4 = disziplin_huerden(stdscr)
        p5 = disziplin_hochsprung(stdscr)

        gesamt = p1 + p2 + p3 + p4 + p5
        neuer_rekord = False
        if gesamt > highscore:
            highscore = gesamt
            speichere_highscore(highscore)
            neuer_rekord = True

        stdscr.erase()
        zeichne_stadion(stdscr, 1)
        stdscr.addstr(6, 5, "=== SIEGEREHRUNG ===")
        stdscr.addstr(8, 3, f"1. SPRINT:     {p1} PKT")
        stdscr.addstr(9, 3, f"2. WEITSPRUNG: {p2} PKT")
        stdscr.addstr(10, 3, f"3. SPEERWURF:  {p3} PKT")
        stdscr.addstr(11, 3, f"4. HUERDEN:    {p4} PKT")
        stdscr.addstr(12, 3, f"5. HOCHSPRUNG: {p5} PKT")
        stdscr.addstr(14, 3, f"GESAMT:        {gesamt} PKT")
        if neuer_rekord:
            stdscr.addstr(16, 3, "*** NEUER REKORD! ***")
        else:
            stdscr.addstr(16, 3, f"REKORD:        {highscore} PKT")
        stdscr.addstr(19, 2, "NOCHMAL? [J] = JA / [N] = ENDE")
        stdscr.refresh()

        fanfare = (523, 659, 784, 1046)
        for ton in fanfare:
            spiele_ton(ton, 0.1)
            time.sleep(0.11)

        stdscr.nodelay(False)
        curses.flushinp()
        while True:
            antwort = stdscr.getch()
            if antwort in (ord('j'), ord('J')):
                spiele_ton(660, 0.08)
                break
            elif antwort in (ord('n'), ord('N')):
                spiele_ton(330, 0.1)
                time.sleep(0.12)
                return

if __name__ == "__main__":
    sys.stdout.write("\x1b[8;24;35t")
    sys.stdout.flush()
    time.sleep(0.1)
    curses.wrapper(main)
