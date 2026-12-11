import curses
import math
import os 
import random
import subprocess
import tempfile
import time
import wave

HIGHSCORE_DATEI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "highscore.txt")

def lade_highscore():
    """Liest den gespeicherten Rekord aus der Textdatei."""
    if os.path.exists(HIGHSCORE_DATEI):
        try:
            with open(HIGHSCORE_DATEI, "r", encoding="utf-8") as f:
                return int(f.read().strip())
        except ValueError:
            return 0
    return 0

def speichere_highscore(neuer_rekord):
    """Speichert den neuen Rekord dauerhaft ab."""
    with open(HIGHSCORE_DATEI, "w", encoding="utf-8") as f:
        f.write(str(neuer_rekord))

def spiele_ton(frequenz, dauer):
    """Erzeugt eine rohe 8-Bit-Rechteckwelle (typischer ZX81-Piepton) und spielt sie ab."""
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
    """Zeigt die Startseite im ZX81-Stil und wartet auf die Leertaste."""
    stdscr.nodelay(False)
    stdscr.erase()
    
    stdscr.addstr(2, 4, "=== ZX81 FLIEGENFAENGER ===")
    stdscr.addstr(4, 2, f"AKTUELLER REKORD: {highscore} PKT")
    stdscr.addstr(7, 2, "SPIELREGELN:")
    stdscr.addstr(9, 2, "- FANGE DIE FLIEGE (*) IN")
    stdscr.addstr(10, 4, "10 RUNDEN MIT DER ZUNGE.")
    stdscr.addstr(12, 2, "- VOLLTREFFER:   +10 PUNKTE")
    stdscr.addstr(13, 2, "- STREIFSCHUSS:  +5  PUNKTE")
    stdscr.addstr(15, 2, "- DRUECKE EINE BELIEBIGE")
    stdscr.addstr(16, 4, "TASTE ZUM ZUSCHNAPPEN.")
    stdscr.addstr(20, 2, "[LEERTASTE] ZUM STARTEN...")
    stdscr.refresh()
    
    while True:
        taste = stdscr.getch()
        if taste == 32:  # 32 ist der ASCII-Code für die Leertaste (Space)
            spiele_ton(660, 0.08)
            break
            
    stdscr.nodelay(True)

def main(stdscr):
    curses.curs_set(0)
    
    # Prüfen, ob das Terminal groß genug ist
    hoehe, breite = stdscr.getmaxyx()
    if hoehe < 23 or breite < 32:
        stdscr.nodelay(False)
        stdscr.addstr(0, 0, f"Terminal zu klein ({breite}x{hoehe}).")
        stdscr.addstr(1, 0, "Bitte auf mindestens 32x24 vergroessern!")
        stdscr.getch()
        return

    # ZX81 Schwarz-auf-Weiß Farben einrichten
    curses.start_color()
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_WHITE)
    stdscr.bkgd(' ', curses.color_pair(1))

    highscore = lade_highscore()
    zeige_anleitung(stdscr, highscore)

    punkte = 0

    for runde in range(1, 11):
        x = 1
        d = 1
        f = random.randint(5, 24)
        
        curses.flushinp()
        
        while True:
            stdscr.erase()
            
            # Statuszeile & Frosch mit Unicode-Blockgrafik
            stdscr.addstr(0, 0, f"R:{runde}/10  PKT:{punkte}  HI:{highscore}")
            stdscr.addstr(19, f - 1, "▗ ▖")
            stdscr.addstr(20, f - 1, "(O)")
            stdscr.addstr(21, f - 2, "▟▀ ▀▙")
            
            # Fliege zeichnen
            stdscr.addstr(5, x, "*")
            stdscr.refresh()
            
            if stdscr.getch() != -1:
                break
                
            x += d
            if x > 29 or x < 2:
                d = -d
                spiele_ton(180, 0.03)
                
            time.sleep(0.06)

        # Zunge hochschnellen lassen
        for z in range(18, 4, -1):
            stdscr.addstr(z, f, "I")
            stdscr.refresh()
            spiele_ton(300 + (19 - z) * 45, 0.02)
            time.sleep(0.015)

        # Treffer berechnen & passenden Sound abspielen
        abstand = abs(x - f)
        if abstand == 0:
            punkte += 10
            stdscr.addstr(10, 8, "TREFFER! +10")
            stdscr.refresh()
            spiele_ton(880, 0.08)
            time.sleep(0.09)
            spiele_ton(1320, 0.15)
        elif abstand == 1:
            punkte += 5
            stdscr.addstr(10, 8, "TREFFER! +5")
            stdscr.refresh()
            spiele_ton(660, 0.15)
        else:
            stdscr.addstr(10, 8, "DANEBEN!")
            stdscr.refresh()
            spiele_ton(130, 0.25)
            
        time.sleep(1.4)

    # Highscore prüfen und ggf. aktualisieren
    neuer_rekord = False
    if punkte > highscore:
        highscore = punkte
        speichere_highscore(highscore)
        neuer_rekord = True

    # Endstand anzeigen
    stdscr.erase()
    stdscr.addstr(8, 5, f"ENDSTAND: {punkte} PUNKTE")
    if neuer_rekord:
        stdscr.addstr(10, 5, "*** NEUER REKORD! ***")
    else:
        stdscr.addstr(10, 5, f"REKORD:   {highscore} PUNKTE")
    stdscr.addstr(13, 5, "TASTE ZUM BEENDEN...")
    stdscr.refresh()
    
    # Schluss-Fanfare (als Tuple für sauberes Kopieren)
    fanfare = (523, 659, 784, 1046)
    for ton in fanfare:
        spiele_ton(ton, 0.1)
        time.sleep(0.11)

    stdscr.nodelay(False)
    curses.flushinp()
    stdscr.getch()

if __name__ == "__main__":
    curses.wrapper(main)
