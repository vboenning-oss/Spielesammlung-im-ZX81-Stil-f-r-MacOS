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

HIGHSCORE_DATEI = os.path.expanduser("~/.zx81_wintergames_highscore.txt")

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

def zeichne_berge(stdscr, start_zeile=1):
    """Zeichnet ein klassisches ZX81-Alpenpanorama in den Hintergrund."""
    panorama = (
        "      ▲            ▲      ▲     ",
        "     / \\    ▲     / \\    / \\    ",
        "    /▒▓▒\\  / \\   /▒▓▒\\  /▒▓▒\\   ",
        "   /▒▒▓▓▓\\/▒▓▒\\ /▒▒▓▓▓\\/▒▒▓▓▓\\  ",
    )
    for idx, zeile in enumerate(panorama):
        if start_zeile + idx < 22:
            stdscr.addstr(start_zeile + idx, 0, zeile[:32])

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
    zeichne_berge(stdscr, 1)
    stdscr.addstr(6, 3, "=== ZX81 WINTER GAMES ===")
    stdscr.addstr(8, 2, f"GESAMTREKORD: {highscore} PKT")
    stdscr.addstr(10, 2, "1. RIESENSLALOM  [LINKS/RECHTS]")
    stdscr.addstr(11, 2, "2. SKISPRINGEN   [SPACE + PFEILE]")
    stdscr.addstr(12, 2, "3. BIATHLON      [Y/X + SPACE]")
    stdscr.addstr(13, 2, "4. EISSCHNELLLAUF [Y/X RHYTHMUS]")
    stdscr.addstr(16, 2, "  T   T    *    *    T   T")
    stdscr.addstr(19, 2, "[LEERTASTE] ZUM STARTEN...")
    stdscr.refresh()
    warte_auf_space(stdscr)

def disziplin_slalom(stdscr):
    stdscr.erase()
    zeichne_berge(stdscr, 1)
    stdscr.addstr(6, 3, "DISZIPLIN 1: RIESENSLALOM")
    stdscr.addstr(8, 2, "FAHRE ZWISCHEN DEN TOREN")
    stdscr.addstr(9, 2, "(I   I) HINDURCH!")
    stdscr.addstr(11, 2, "STEUERUNG: PFEILE LINKS/RECHTS")
    stdscr.addstr(12, 2, "ODER [5] UND [8].")
    stdscr.addstr(16, 2, "[LEERTASTE] FUER START...")
    stdscr.refresh()
    warte_auf_space(stdscr)

    spieler_x = 15
    tore_anzahl = 15
    tor_breite = 7
    tor_links = 12
    tore_geschafft = 0
    fehler = 0
    start_zeit = time.time()
    aktive_tore = []

    for step in range(tore_anzahl * 5 + 10):
        stdscr.erase()
        stdscr.addstr(0, 0, f"SLALOM  TORE:{tore_geschafft}/{tore_anzahl}  FEHL:{fehler}")

        stdscr.addstr(1, 0, "   ▲      ▲          ▲      ▲   ")
        stdscr.addstr(2, 0, "  /▒\\    /▓\\        /▒\\    /▓\\  ")
        for ty_rand in range(3, 21, 3):
            stdscr.addstr(ty_rand, 0, "T")
            stdscr.addstr(ty_rand, 31, "T")

        hat_tor = (step % 5 == 0) and (step // 5 < tore_anzahl)
        if hat_tor:
            tor_links = max(3, min(27 - tor_breite, tor_links + random.choice([-4, -3, 3, 4])))
            aktive_tore.append([3, tor_links])

        for tor in list(aktive_tore):
            ty, tl = tor
            if 3 <= ty <= 21:
                stdscr.addstr(ty, tl, "I")
                stdscr.addstr(ty, tl + tor_breite, "I")
            if ty == 18:
                if tl < spieler_x < tl + tor_breite:
                    tore_geschafft += 1
                    spiele_ton(660, 0.04)
                else:
                    fehler += 1
                    spiele_ton(140, 0.12)
            tor[0] += 1
            if tor[0] > 21:
                aktive_tore.remove(tor)

        stdscr.addstr(18, spieler_x, "V")
        stdscr.refresh()

        taste = stdscr.getch()
        if taste in (curses.KEY_LEFT, ord('5'), ord('a'), ord('A')):
            spieler_x = max(2, spieler_x - 2)
        elif taste in (curses.KEY_RIGHT, ord('8'), ord('d'), ord('D')):
            spieler_x = min(29, spieler_x + 2)
        curses.flushinp()

        time.sleep(0.085)

    end_zeit = time.time() - start_zeit + (fehler * 1.5)
    punkte = max(100, int(1000 - fehler * 80))
    stdscr.erase()
    zeichne_berge(stdscr, 1)
    stdscr.addstr(7, 4, f"ZIEL! ZEIT: {end_zeit:.1f} SEK")
    stdscr.addstr(9, 4, f"TORFEHLER:  {fehler}")
    stdscr.addstr(11, 4, f"PUNKTE:     +{punkte}")
    stdscr.addstr(16, 2, "[LEERTASTE] WEITER...")
    stdscr.refresh()
    warte_auf_space(stdscr)
    return punkte

def disziplin_skispringen(stdscr):
    stdscr.erase()
    zeichne_berge(stdscr, 1)
    stdscr.addstr(6, 3, "DISZIPLIN 2: SKISPRINGEN")
    stdscr.addstr(8, 2, "1. AM SCHANZENTISCH MIT")
    stdscr.addstr(9, 5, "[LEERTASTE] ABSPRINGEN!")
    stdscr.addstr(11, 2, "2. IN DER LUFT BALANCE MIT")
    stdscr.addstr(12, 5, "[LINKS/RECHTS] HALTEN!")
    stdscr.addstr(14, 2, "3 VERSUCHE - DER BESTE ZAEHLT!")
    stdscr.addstr(17, 2, "[LEERTASTE] ZUM START...")
    stdscr.refresh()
    warte_auf_space(stdscr)

    beste_weite = 0.0

    for versuch in range(1, 4):
        stdscr.erase()
        zeichne_berge(stdscr, 1)
        stdscr.addstr(7, 5, f"VERSUCH {versuch} VON 3")
        stdscr.addstr(9, 5, f"AKTUELLE BESTWEITE: {beste_weite:.1f} M")
        stdscr.addstr(15, 2, "[LEERTASTE] AUF DEN BALKEN...")
        stdscr.refresh()
        warte_auf_space(stdscr)

        absprung_punkt = 11
        abgesprungen = False
        absprung_genauigkeit = 0.0
        curses.flushinp()

        for x in range(1, 14):
            stdscr.erase()
            stdscr.addstr(0, 0, f"VERSUCH {versuch}/3   BEST: {beste_weite:.1f} M")
            stdscr.addstr(1, 14, "▲        ▲    ▲   ")
            stdscr.addstr(2, 13, "/▒\\      /▓\\  /▒\\  ")
            stdscr.addstr(3, 12, "/▒▒▓\\    /▓▓▓\\/▒▒▓\\ ")
            for sx in range(1, 12):
                stdscr.addstr(3 + sx // 2, sx, "\\")
            stdscr.addstr(8, 11, "=")
            y_pos = 2 + x // 2
            stdscr.addstr(y_pos, x, "O")
            stdscr.refresh()

            if stdscr.getch() == 32 and x >= 5:
                abgesprungen = True
                absprung_genauigkeit = max(0.5, 1.0 - abs(absprung_punkt - x) * 0.12)
                spiele_ton(880, 0.1)
                break

            spiele_ton(200 + x * 25, 0.02)
            time.sleep(0.11)

        if not abgesprungen:
            stdscr.erase()
            zeichne_berge(stdscr, 1)
            stdscr.addstr(8, 5, "*** ABSPRUNG VERPASST! ***")
            stdscr.addstr(10, 5, "WEITE: UNGUELTIG")
            spiele_ton(120, 0.3)
            time.sleep(1.3)
            continue

        balance = 0
        weite = 65.0
        gestuerzt = False
        curses.flushinp()

        for idx, flug_x in enumerate(range(12, 30)):
            stdscr.erase()
            if idx % 3 == 1:
                balance += random.choice([-1, 1])

            taste = stdscr.getch()
            if taste in (curses.KEY_LEFT, ord('5'), ord('a'), ord('A')):
                balance -= 1
            elif taste in (curses.KEY_RIGHT, ord('8'), ord('d'), ord('D')):
                balance += 1

            anzeige_links = "<" * max(0, -balance)
            anzeige_rechts = ">" * max(0, balance)
            stdscr.addstr(0, 0, f"BALANCE: {anzeige_links:>4}|{anzeige_rechts:<4} ({versuch}/3)")
            stdscr.addstr(1, 14, "▲        ▲    ▲   ")
            stdscr.addstr(2, 13, "/▒\\      /▓\\  /▒\\  ")
            stdscr.addstr(3, 12, "/▒▒▓\\    /▓▓▓\\/▒▒▓\\ ")
            for sx in range(1, 12):
                stdscr.addstr(3 + sx // 2, sx, "\\")
            stdscr.addstr(8, 11, "=")

            for hx in range(13, 31):
                hy = min(21, 9 + (hx - 13) // 2)
                stdscr.addstr(hy, hx, "\\")

            springer_y = min(20, 7 + (flug_x - 12) // 2)
            symbol = "O" if abs(balance) <= 1 else ("/" if balance > 1 else "\\")
            stdscr.addstr(springer_y, flug_x, symbol)
            stdscr.refresh()

            if abs(balance) > 4:
                gestuerzt = True
                break

            weite += 3.2 * absprung_genauigkeit
            spiele_ton(450 + (flug_x - 12) * 20, 0.025)
            time.sleep(0.11)

        stdscr.erase()
        zeichne_berge(stdscr, 1)
        if gestuerzt:
            stdscr.addstr(8, 6, "*** STURZ BEI LANDUNG! ***")
            stdscr.addstr(10, 6, "WEITE: UNGUELTIG")
            spiele_ton(120, 0.3)
        else:
            weite = round(weite, 1)
            stdscr.addstr(7, 5, f"GESTANDEN: {weite:.1f} M!")
            if weite > beste_weite:
                beste_weite = weite
                stdscr.addstr(9, 5, "*** NEUE BESTWEITE! ***")
                spiele_ton(880, 0.15)
            else:
                stdscr.addstr(9, 5, f"BESTWEITE BLEIBT: {beste_weite:.1f} M")
                spiele_ton(660, 0.12)
        time.sleep(1.4)

    punkte = int(beste_weite * 8)
    stdscr.erase()
    zeichne_berge(stdscr, 1)
    stdscr.addstr(7, 4, f"BESTE WEITE: {beste_weite:.1f} M")
    stdscr.addstr(9, 4, f"PUNKTE:      +{punkte}")
    stdscr.addstr(16, 2, "[LEERTASTE] WEITER...")
    stdscr.refresh()
    warte_auf_space(stdscr)
    return punkte

def disziplin_biathlon(stdscr):
    stdscr.erase()
    zeichne_berge(stdscr, 1)
    stdscr.addstr(6, 4, "DISZIPLIN 3: BIATHLON")
    stdscr.addstr(8, 2, "3X LOIPE (60M) & 2X SCHIESSEN:")
    stdscr.addstr(10, 2, "1. LAUFEN: [Y/Z] & [X] WECHSEL")
    stdscr.addstr(11, 2, "2. SCHIESSEN: LIEGEND & STEHEND")
    stdscr.addstr(12, 5, "MIT [LEERTASTE] TREFFEN!")
    stdscr.addstr(16, 2, "[LEERTASTE] FUER START...")
    stdscr.refresh()
    warte_auf_space(stdscr)

    gesamt_treffer = 0
    scheiben_pos = (6, 10, 14, 18, 22)
    start_zeit = time.time()

    for runde in range(1, 4):
        distanz = 0.0
        letzte_taste = None
        curses.flushinp()

        while distanz < 60.0:
            zeit = time.time() - start_zeit
            stdscr.erase()
            stdscr.addstr(0, 0, f"LOIPE {runde}/3     ZEIT: {zeit:.1f}S")
            zeichne_berge(stdscr, 2)
            stdscr.addstr(7, 2, "T      T          T      T")
            pos = min(28, int((distanz / 60.0) * 28))
            stdscr.addstr(12, 1, "~" * 30)
            stdscr.addstr(11, 1 + pos, "K")
            stdscr.addstr(15, 2, f"RUNDE {runde}: {int(distanz)} / 60 M")
            stdscr.refresh()

            taste = stdscr.getch()
            if taste in (ord('y'), ord('Y'), ord('z'), ord('Z')) and letzte_taste != 'L':
                distanz += 2.0
                letzte_taste = 'L'
                spiele_ton(220, 0.02)
            elif taste in (ord('x'), ord('X')) and letzte_taste != 'R':
                distanz += 2.0
                letzte_taste = 'R'
                spiele_ton(260, 0.02)
            time.sleep(0.02)

        if runde < 3:
            scheiben = [True, True, True, True, True]
            visier_x = 4
            visier_dir = 1
            schuesse = 5
            runden_treffer = 0
            anschlag = "LIEGEND" if runde == 1 else "STEHEND"
            visier_tempo = 0.055 if runde == 1 else 0.038

            curses.flushinp()
            while schuesse > 0 and any(scheiben):
                stdscr.erase()
                stdscr.addstr(0, 0, f"{anschlag} ({runde}/2)   SCHUSS:{schuesse}")
                zeichne_berge(stdscr, 2)
                stdscr.addstr(8, 3, "==========================")
                for idx, sx in enumerate(scheiben_pos):
                    stdscr.addstr(9, sx, "O" if scheiben[idx] else "X")
                stdscr.addstr(11, visier_x, "^")
                stdscr.addstr(15, 2, f"TREFFER AKTUELL: {runden_treffer}/5")
                stdscr.refresh()

                if stdscr.getch() == 32:
                    schuesse -= 1
                    getroffen = False
                    for idx, sx in enumerate(scheiben_pos):
                        if scheiben[idx] and visier_x == sx:
                            scheiben[idx] = False
                            runden_treffer += 1
                            gesamt_treffer += 1
                            getroffen = True
                            spiele_ton(990, 0.09)
                            break
                    if not getroffen:
                        spiele_ton(150, 0.12)
                    time.sleep(0.15)
                    curses.flushinp()

                visier_x += visier_dir
                if visier_x >= 25 or visier_x <= 4:
                    visier_dir = -visier_dir
                time.sleep(visier_tempo)

            time.sleep(0.4)

    fehler = 10 - gesamt_treffer
    strafzeit = fehler * 3.0
    gesamt_zeit = (time.time() - start_zeit) + strafzeit
    punkte = max(100, int(1000 - (gesamt_zeit - 18.0) * 28))

    stdscr.erase()
    zeichne_berge(stdscr, 1)
    stdscr.addstr(6, 4, f"TREFFER: {gesamt_treffer} VON 10")
    stdscr.addstr(8, 4, f"STRAFZEIT: +{strafzeit:.0f} SEK")
    stdscr.addstr(10, 4, f"GESAMTZEIT: {gesamt_zeit:.1f} SEK")
    stdscr.addstr(12, 4, f"PUNKTE: +{punkte}")
    stdscr.addstr(16, 2, "[LEERTASTE] WEITER...")
    stdscr.refresh()
    warte_auf_space(stdscr)
    return punkte

def disziplin_eisschnelllauf(stdscr):
    stdscr.erase()
    zeichne_berge(stdscr, 1)
    stdscr.addstr(6, 2, "DISZIPLIN 4: EISSCHNELLLAUF")
    stdscr.addstr(8, 2, "LAUFE 500M IM RHYTHMUS MIT")
    stdscr.addstr(9, 2, "[Y/Z] UND [X] IM WECHSEL!")
    stdscr.addstr(11, 2, "ACHTUNG: DOPPELT DRUECKEN")
    stdscr.addstr(12, 2, "LAESST DICH AUSRUTSCHEN!")
    stdscr.addstr(16, 2, "[LEERTASTE] FUER START...")
    stdscr.refresh()
    warte_auf_space(stdscr)

    distanz = 0.0
    letzte_taste = None
    stolper_timer = 0
    start_zeit = time.time()

    while distanz < 500.0:
        zeit = time.time() - start_zeit
        stdscr.erase()
        stdscr.addstr(0, 0, f"500M EISBAHN   ZEIT: {zeit:.2f} S")
        zeichne_berge(stdscr, 2)
        stdscr.addstr(7, 1, "▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓▓")
        pos = min(28, int((distanz / 500.0) * 28))
        stdscr.addstr(12, 1, "-" * 30)
        if stolper_timer > 0:
            stdscr.addstr(11, 1 + pos, "*")
            stdscr.addstr(14, 6, "AUSGERUTSCHT!")
            stolper_timer -= 1
        else:
            stdscr.addstr(11, 1 + pos, "S" if int(distanz) % 2 == 0 else "s")
        stdscr.addstr(16, 2, f"STRECKE: {int(distanz)} / 500 M")
        stdscr.refresh()

        taste = stdscr.getch()
        if stolper_timer == 0:
            if taste in (ord('y'), ord('Y'), ord('z'), ord('Z')):
                if letzte_taste != 'L':
                    distanz += 7.5
                    letzte_taste = 'L'
                    spiele_ton(300, 0.02)
                else:
                    stolper_timer = 10
                    spiele_ton(130, 0.15)
            elif taste in (ord('x'), ord('X')):
                if letzte_taste != 'R':
                    distanz += 7.5
                    letzte_taste = 'R'
                    spiele_ton(350, 0.02)
                else:
                    stolper_timer = 10
                    spiele_ton(130, 0.15)
        else:
            curses.flushinp()

        time.sleep(0.025)

    end_zeit = time.time() - start_zeit + 28.0
    punkte = max(100, int(1000 - (end_zeit - 35.0) * 65))
    stdscr.erase()
    zeichne_berge(stdscr, 1)
    stdscr.addstr(7, 4, f"500M ZEIT: {end_zeit:.2f} SEK")
    stdscr.addstr(9, 4, f"PUNKTE:    +{punkte}")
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
        p1 = disziplin_slalom(stdscr)
        p2 = disziplin_skispringen(stdscr)
        p3 = disziplin_biathlon(stdscr)
        p4 = disziplin_eisschnelllauf(stdscr)

        gesamt = p1 + p2 + p3 + p4
        neuer_rekord = False
        if gesamt > highscore:
            highscore = gesamt
            speichere_highscore(highscore)
            neuer_rekord = True

        stdscr.erase()
        zeichne_berge(stdscr, 1)
        stdscr.addstr(6, 5, "=== SIEGEREHRUNG ===")
        stdscr.addstr(8, 3, f"1. SLALOM:       {p1} PKT")
        stdscr.addstr(9, 3, f"2. SKISPRINGEN:  {p2} PKT")
        stdscr.addstr(10, 3, f"3. BIATHLON:     {p3} PKT")
        stdscr.addstr(11, 3, f"4. EISBAHN:      {p4} PKT")
        stdscr.addstr(13, 3, f"GESAMT:          {gesamt} PKT")
        if neuer_rekord:
            stdscr.addstr(15, 3, "*** NEUER REKORD! ***")
        else:
            stdscr.addstr(15, 3, f"REKORD:          {highscore} PKT")
        stdscr.addstr(18, 2, "NOCHMAL? [J] = JA / [N] = ENDE")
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
