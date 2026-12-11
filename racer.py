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

HIGHSCORE_DATEI = os.path.expanduser("~/.zx81_racer_highscore.txt")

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

def zeige_anleitung(stdscr, highscore):
    stdscr.nodelay(False)
    stdscr.erase()
    
    stdscr.addstr(1, 5, "==== ZX81 R A C E R ====")
    stdscr.addstr(3, 2, f"STRECKENREKORD: {highscore} M")
    stdscr.addstr(5, 2, "SPIELREGELN:")
    stdscr.addstr(7, 2, "- LENKE DEINEN WAGEN (H) MIT")
    stdscr.addstr(8, 4, "DEN PFEILTASTEN LINKS/RECHTS")
    stdscr.addstr(9, 4, "(ODER MIT [5] UND [8]).")
    stdscr.addstr(11, 2, "- BLEIBE AUF DER STRASSE UND")
    stdscr.addstr(12, 4, "WEICHE GEGENVERKEHR (V) AUS.")
    stdscr.addstr(14, 2, "- JE WEITER DU KOMMST,")
    stdscr.addstr(15, 4, "DESTO SCHNELLER WIRD ES!")
    stdscr.addstr(19, 2, "[LEERTASTE] ZUM STARTEN...")
    stdscr.refresh()
    
    while True:
        taste = stdscr.getch()
        if taste == 32:
            spiele_ton(660, 0.08)
            break
            
    stdscr.nodelay(True)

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
    zeige_anleitung(stdscr, highscore)

    while True:
        stdscr.nodelay(True)
        
        # Startwerte der Strecke (21 sichtbare Zeilen unter der Statuszeile)
        strassen_breite = 14
        links = 9
        strasse = []
        for _ in range(21):
            strasse.append((links, links + strassen_breite, None))
            
        auto_x = links + strassen_breite // 2
        auto_y = 19
        richtung = 0
        distanz = 0
        crash = False
        
        curses.flushinp()
        
        while not crash:
            stdscr.erase()
            
            # Statuszeile
            stdscr.addstr(0, 0, f"DISTANZ:{distanz}M   REKORD:{highscore}M")
            
            # Straße und Gegenverkehr zeichnen
            for idx, (l, r, hindernis) in enumerate(strasse):
                zeile = idx + 1
                stdscr.addstr(zeile, l, "█")
                stdscr.addstr(zeile, r, "█")
                if hindernis is not None:
                    stdscr.addstr(zeile, hindernis, "V")
                    
            # Eigenes Rennauto (Blockgrafik-Optik) zeichnen
            stdscr.addstr(auto_y, auto_x, "H")
            stdscr.refresh()
            
            # Eingaben prüfen (Pfeiltasten oder klassische ZX81-Tasten 5 & 8)
            taste = stdscr.getch()
            if taste in (curses.KEY_LEFT, ord('5'), ord('a'), ord('A')):
                auto_x -= 1
            elif taste in (curses.KEY_RIGHT, ord('8'), ord('d'), ord('D')):
                auto_x += 1
                
            # Kollisionsprüfung an der aktuellen Position des Autos
            akt_links, akt_rechts, akt_hindernis = strasse[auto_y - 1]
            if auto_x <= akt_links or auto_x >= akt_rechts or auto_x == akt_hindernis:
                crash = True
                break
                
            # Neue Straßenzeile oben berechnen
            if random.random() < 0.35:
                richtung = random.choice([-1, 0, 1])
            links = max(1, min(30 - strassen_breite, links + richtung))
            
            # Ab 150m wird die Straße langsam enger
            if distanz > 0 and distanz % 150 == 0 and strassen_breite > 8:
                strassen_breite -= 1
                
            # Gelegentlich Gegenverkehr (V) auf die Fahrbahn setzen
            neues_hindernis = None
            if distanz > 15 and random.random() < 0.14:
                neues_hindernis = random.randint(links + 1, links + strassen_breite - 1)
                
            # Straße nach unten scrollen
            strasse.pop()
            strasse.insert(0, (links, links + strassen_breite, neues_hindernis))
            
            # Nach dem Scrollen erneut auf Frontalzusammenstoß prüfen
            akt_links, akt_rechts, akt_hindernis = strasse[auto_y - 1]
            if auto_x <= akt_links or auto_x >= akt_rechts or auto_x == akt_hindernis:
                crash = True
                break
                
            distanz += 1
            
            # Tiefes 8-Bit-Motorengeräusch (Tonhöhe steigt leicht mit dem Tempo)
            if distanz % 2 == 0:
                spiele_ton(65 + min(60, distanz // 8), 0.03)
                
            # Tempo steigert sich langsam mit der zurückgelegten Strecke
            tempo = max(0.035, 0.10 - (distanz * 0.00015))
            time.sleep(tempo)

        # Crash-Animation & -Sound
        stdscr.addstr(auto_y, auto_x, "X")
        stdscr.addstr(10, 10, "*** CRASH! ***")
        stdscr.refresh()
        for freq in (150, 110, 75, 50):
            spiele_ton(freq, 0.08)
            time.sleep(0.08)
        time.sleep(1.0)

        # Highscore prüfen und speichern
        neuer_rekord = False
        if distanz > highscore:
            highscore = distanz
            speichere_highscore(highscore)
            neuer_rekord = True

        # Endbildschirm
        stdscr.erase()
        stdscr.addstr(7, 5, f"STRECKE: {distanz} METER")
        if neuer_rekord:
            stdscr.addstr(9, 5, "*** NEUER REKORD! ***")
        else:
            stdscr.addstr(9, 5, f"REKORD:  {highscore} METER")
        stdscr.addstr(13, 4, "NOCHMAL? [J] = JA / [N] = ENDE")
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
 
