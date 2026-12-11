#!/usr/bin/env python3
import curses
import math
import os
import subprocess
import sys
import tempfile
import time
import wave

HIGHSCORE_DATEI = os.path.expanduser("~/.zx81_mini_gta_highscore.txt")

# Zeichen-Legende für die Maps:
# # = Betonblock (█), % = Schraffierter Block (▓), $ = Heller Block (▒)
# ~ = Wasser/Gräfte (~), T = Baum/Palme (T), + = Kirchturm/Kaktus (+) -> Feste Hindernisse!
# . = Park/Kirchplatz (·), = = Dorfstraße/Brücke (=) -> Frei befahrbar!
# S = Start, K = Komplize (I), H = Hauptquartier (H) direkt am Gebäuderand

LEVELS = (
    (
        "LIBERTY CITY",
        28,
        (
            "################################",
            "#S     %%%%%%          ######  #",
            "#      %%%%%%   ....   ######  #",
            "#  ##           ....           #",
            "#  ##   $$$$$$         %%%%%%  #",
            "#       $$$$$$         %%%%%%  #",
            "#  ....        ######          #",
            "#####          ######      K   #",
            "#####   %%%%%          ######  #",
            "#       %%%%%   ....   ######  #",
            "#  $$$          ....           #",
            "#  $$$  #############  %%%%%%  #",
            "#       #############  %%%%%%  #",
            "#  ....        ######          #",
            "#  ######              $$$$$$  #",
            "#  ######  ##########  $$$$$$  #",
            "#          ##########          #",
            "#  %%%%%%              ######  #",
            "#  %%%%%%H             ######  #",
            "################################",
        ),
    ),
    (
        "VICE CITY",
        26,
        (
            "################################",
            "~~~S   T     $$$$$$      T     #",
            "~~~~         $$$$$$            #",
            "~~~~~   T              %%%%%%  #",
            "~~~~~~       $$$$$$    %%%%%%  #",
            "~~~~~~~  T   $$$$$$            #",
            "~~~~~~                 $$$$$$  #",
            "~~~~~   T   %%%%%%%%   $$$$$$  #",
            "~~~~        %%%%%%%%           #",
            "~~~  K   T             %%%%%%  #",
            "~~~~        $$$$$$$$   %%%%%%  #",
            "~~~~~   T   $$$$$$$$           #",
            "~~~~~~                 $$$$$$  #",
            "~~~~~~~  T   %%%%%%    $$$$$$  #",
            "~~~~~~       %%%%%%            #",
            "~~~~~   T              %%%%%%  #",
            "~~~~         $$$$$$    %%%%%%  #",
            "~~~   T      $$$$$$            #",
            "~~~      T        ######H      #",
            "################################",
        ),
    ),
    (
        "SAN ANTONIO",
        25,
        (
            "################################",
            "#S     %            %     +    #",
            "#  %%  %  ########  %  %%%%%%  #",
            "#  %%     ########     %%%%%%  #",
            "#  %%%%%%    +     %%%%%%      #",
            "#          %%%%%%          %%  #",
            "#########  %%%%%%  %%%%%%  %%  #",
            "#   +      %%%%%%  %%%%%%      #",
            "#  %%%%%%          %%%%%%  %%  #",
            "#  %%%%%%  ######          %%  #",
            "#          ######  %%%%%%      #",
            "#  %%%%%%  ######  %%%%%%  %%  #",
            "#  %%%%%%          %%%%%%  %%  #",
            "#     +    %%%%%%  %%%%%%  %%  #",
            "#########  %%%%%%          +   #",
            "#          %%%%%%  %%%%%%  %%  #",
            "#  %%%%%%  ######  %%%%%%  %%  #",
            "#  %%%%%%  ######          +   #",
            "#       K  ######H             #",
            "################################",
        ),
    ),
    (
        "SAN FIERRO",
        24,
        (
            "################################",
            "#S     $$$$$   ~~   $$$$$   K  #",
            "#      $$$$$   ~~   $$$$$      #",
            "#  %%%         ==         %%%  #",
            "#  %%%   $$$$  ~~  $$$$   %%%  #",
            "#        $$$$  ~~  $$$$        #",
            "#  %%%%%       ~~       %%%%%  #",
            "#  %%%%%  $$$  ~~  $$$  %%%%%  #",
            "#         $$$  ==  $$$         #",
            "#  $$$$$       ~~       $$$$$  #",
            "#  $$$$$  %%%  ~~  %%%  $$$$$  #",
            "#         %%%  ~~  %%%         #",
            "#  %%%%%       ~~       %%%%%  #",
            "#  %%%%%  $$$  ==  $$$  %%%%%  #",
            "#         $$$  ~~  $$$         #",
            "#  $$$$$       ~~       $$$$$  #",
            "#  $$$$$  %%%  ~~  %%%  $$$$$  #",
            "#         %%%  ~~  %%%         #",
            "#              ~~       ######H#",
            "################################",
        ),
    ),
    (
        "LOS SANTOS",
        24,
        (
            "################################",
            "#S    T    %   ..   %    T     #",
            "#  $$$$$$  %   ..   %  %%%%%%  #",
            "#  $$$$$$              %%%%%%  #",
            "#       T      $$              #",
            "%%%%%%   $$$$$$$$$$$$$$   %%%%%%",
            "#              $$              #",
            "#  $$$$$$  %   ..   %  %%%%%%  #",
            "#  $$$$$$  %   ..   %  %%%%%%  #",
            "#              K       T       #",
            "~~~~~~   %%%%%%%%%%%%%%   $$$$$$",
            "~~~~~~~        %%         $$$$$$",
            "~~~~~~~~  T    %%   ..         #",
            "~~~~~~~~~           ..   %%%%%%#",
            "~~~~~~~~  T    $$        %%%%%%#",
            "~~~~~~~        $$   T          #",
            "~~~~~~   $$$$      $$$$$$  T   #",
            "~~~~~    $$$$      $$$$$$      #",
            "~~~~   T          ######H      #",
            "################################",
        ),
    ),
    (
        "VELEN (GER)",
        25,
        (
            "################################",
            "#S   T      ........      T    #",
            "#  $$$$$    ........    %%%%%  #",
            "#  $$$$$                %%%%%  #",
            "#        T    .++.    T        #",
            "#  %%%%%     .++++.     $$$$$  #",
            "#  %%%%%     .+%%+.     $$$$$  #",
            "#            .+%%+.            #",
            "#================================#",
            "#================================#",
            "#            ......         K  #",
            "#  $$$$$   T        T   %%%%%  #",
            "#  $$$$$                %%%%%  #",
            "#         ~~~~====~~~~         #",
            "#  T      ~~~~    ~~~~      T  #",
            "#         ~~~~    ~~~~         #",
            "#  %%%%%  ~~~~~~~~~~~~  $$$$$  #",
            "#  %%%%%                $$$$$  #",
            "#      T          ######H      #",
            "################################",
        ),
    ),
)

HINDERNIS_ZEICHEN = {
    "#": "█",
    "%": "▓",
    "$": "▒",
    "~": "~",
    "T": "T",
    "+": "+",
}

DEKO_ZEICHEN = {
    ".": "·",
    "=": "=",
}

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
    stdscr.addstr(1, 5, "=== ZX81 MINI GTA ===")
    stdscr.addstr(3, 2, f"REKORD: {highscore} PKT")
    stdscr.addstr(5, 2, "DEIN AUFTRAG (6 ORTE):")
    stdscr.addstr(7, 2, "1. FAHRE DEINEN WAGEN (0) ZUM")
    stdscr.addstr(8, 5, "KOMPLIZEN (I) UND HOLE IHN.")
    stdscr.addstr(10, 2, "2. BRINGE IHN RECHTZEITIG ZUM")
    stdscr.addstr(11, 5, "HAUPTQUARTIER (H)!")
    stdscr.addstr(13, 2, "STEUERUNG: PFEILTASTEN / WASD")
    stdscr.addstr(14, 2, "AUTOMATIKBREMSE BEIM LOSLASSEN")
    stdscr.addstr(15, 2, "DU HAST 3 LEBEN GEGEN CRASHS!")
    stdscr.addstr(19, 2, "[LEERTASTE] ZUM STARTEN...")
    stdscr.refresh()
    while True:
        if stdscr.getch() == 32:
            spiele_ton(660, 0.08)
            break
    stdscr.nodelay(True)

def parse_level(map_daten):
    waende = {}
    deko = {}
    start_pos = (1, 1)
    komplize_pos = (10, 10)
    hq_pos = (20, 15)
    for y, zeile in enumerate(map_daten):
        for x, zeichen in enumerate(zeile[:32]):
            if zeichen in HINDERNIS_ZEICHEN:
                waende[(x, y)] = HINDERNIS_ZEICHEN[zeichen]
            elif zeichen in DEKO_ZEICHEN:
                deko[(x, y)] = DEKO_ZEICHEN[zeichen]
            elif zeichen == "S":
                start_pos = (x, y)
            elif zeichen == "K":
                komplize_pos = (x, y)
            elif zeichen == "H":
                hq_pos = (x, y)
    return waende, deko, start_pos, komplize_pos, hq_pos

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
        punkte = 0
        leben = 3
        game_over_grund = None

        for level_idx, (stadt, zeit_limit, map_daten) in enumerate(LEVELS, start=1):
            waende, deko, (auto_x, auto_y), komplize_pos, hq_pos = parse_level(map_daten)
            komplize_an_bord = False
            rest_zeit = float(zeit_limit)
            letzter_tick = time.time()
            tick_zaehler = 0

            stdscr.nodelay(True)
            curses.flushinp()

            while True:
                jetzt = time.time()
                delta = jetzt - letzter_tick
                letzter_tick = jetzt
                rest_zeit -= delta
                tick_zaehler += 1

                if rest_zeit <= 0:
                    rest_zeit = 0.0
                    game_over_grund = "ZEIT ABGELAUFEN!"
                    break

                # Eingaben verarbeiten (Automatikbremse: nur Bewegung bei Tastendruck)
                dx, dy = 0, 0
                taste = stdscr.getch()
                if taste in (curses.KEY_UP, ord('w'), ord('W'), ord('7')):
                    dx, dy = 0, -1
                elif taste in (curses.KEY_DOWN, ord('s'), ord('S'), ord('6')):
                    dx, dy = 0, 1
                elif taste in (curses.KEY_LEFT, ord('a'), ord('A'), ord('5')):
                    dx, dy = -1, 0
                elif taste in (curses.KEY_RIGHT, ord('d'), ord('D'), ord('8')):
                    dx, dy = 1, 0

                # Tastaturpuffer leeren, damit das Auto beim Loslassen sofort steht
                curses.flushinp()

                # Fahrzeug bewegen und Wandkollision prüfen
                if dx != 0 or dy != 0:
                    ziel_x = auto_x + dx
                    ziel_y = auto_y + dy
                    if (ziel_x, ziel_y) in waende:
                        leben -= 1
                        spiele_ton(110, 0.22)
                        stdscr.addstr(auto_y + 2, auto_x, "X")
                        stdscr.addstr(1, 0, f"CRASH! NOCH {leben} LEBEN!         ")
                        stdscr.refresh()
                        time.sleep(0.55)
                        letzter_tick = time.time()
                        if leben <= 0:
                            game_over_grund = "ALLE 3 LEBEN VERLOREN!"
                            break
                    else:
                        auto_x, auto_y = ziel_x, ziel_y
                        spiele_ton(85, 0.025)

                # Prüfen, ob Komplize eingesammelt wurde
                if not komplize_an_bord and (auto_x, auto_y) == komplize_pos:
                    komplize_an_bord = True
                    spiele_ton(660, 0.08)
                    time.sleep(0.08)
                    spiele_ton(990, 0.12)
                    letzter_tick = time.time()

                # Prüfen, ob HQ mit Komplize erreicht wurde
                if komplize_an_bord and (auto_x, auto_y) == hq_pos:
                    level_bonus = 200 + int(rest_zeit * 40) + (leben * 50)
                    punkte += level_bonus
                    stdscr.erase()
                    stdscr.addstr(7, 4, f"{stadt} GESCHAFFT!")
                    stdscr.addstr(9, 4, f"RESTZEIT: {rest_zeit:.1f} SEK")
                    stdscr.addstr(11, 4, f"BONUS:    +{level_bonus} PKT")
                    stdscr.refresh()
                    for ton in (523, 659, 784):
                        spiele_ton(ton, 0.09)
                        time.sleep(0.1)
                    time.sleep(1.5)
                    break

                # Spielfeld zeichnen
                stdscr.erase()
                ziel_text = "ZIEL: HQ (H)" if komplize_an_bord else "HOLE KOMPLIZE(I)"
                stdscr.addstr(0, 0, f"L:{level_idx}/6 ZEIT:{int(math.ceil(rest_zeit)):02d} {ziel_text}")
                stdscr.addstr(1, 0, f"{stadt:<15} LBN:{leben} PKT:{punkte}")

                for wy in range(20):
                    for wx in range(32):
                        if (wx, wy) in waende:
                            stdscr.addstr(wy + 2, wx, waende[(wx, wy)])
                        elif (wx, wy) in deko:
                            stdscr.addstr(wy + 2, wx, deko[(wx, wy)])

                # Hauptquartier (H) immer sichtbar; blinkt, sobald Komplize an Bord ist
                if not komplize_an_bord:
                    stdscr.addstr(hq_pos[1] + 2, hq_pos[0], "H")
                    if tick_zaehler % 6 != 0:
                        stdscr.addstr(komplize_pos[1] + 2, komplize_pos[0], "I")
                else:
                    if tick_zaehler % 6 != 0:
                        stdscr.addstr(hq_pos[1] + 2, hq_pos[0], "H")

                # Auto zeichnen
                stdscr.addstr(auto_y + 2, auto_x, "0")
                stdscr.refresh()

                # Warnton bei knapper Zeit
                if rest_zeit < 5.0 and tick_zaehler % 8 == 0:
                    spiele_ton(440, 0.03)

                time.sleep(0.08)

            if game_over_grund is not None:
                stdscr.erase()
                stdscr.addstr(8, 4, f"*** {game_over_grund} ***")
                stdscr.addstr(10, 4, f"ORT: {stadt}")
                stdscr.refresh()
                for ton in (200, 150, 100):
                    spiele_ton(ton, 0.15)
                    time.sleep(0.16)
                time.sleep(1.2)
                break

        # Highscore prüfen und speichern
        neuer_rekord = False
        if punkte > highscore:
            highscore = punkte
            speichere_highscore(highscore)
            neuer_rekord = True

        stdscr.erase()
        if game_over_grund is None:
            stdscr.addstr(5, 3, "ALLE 6 ORTE GEMEISTERT!")
        else:
            stdscr.addstr(5, 7, "MISSION GESCHEITERT")
        stdscr.addstr(8, 5, f"ENDSTAND: {punkte} PUNKTE")
        if neuer_rekord:
            stdscr.addstr(10, 5, "*** NEUER REKORD! ***")
        else:
            stdscr.addstr(10, 5, f"REKORD:   {highscore} PUNKTE")
        stdscr.addstr(14, 2, "NOCHMAL? [J] = JA / [N] = ENDE")
        stdscr.refresh()

        fanfare = (523, 659, 784, 1046) if game_over_grund is None else (330, 262, 196)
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
