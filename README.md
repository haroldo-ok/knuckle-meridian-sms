# Knuckle Meridian
An original one-on-one fighting game for the Sega Master System (1 MB, Sega mapper). Homebrew, not licensed by or connected to Sega.

All art starts as 3D polygons: `tools/fighters.py` (models), `poses.py` (75 poses each), `arenas.py` (six 360-degree arenas plus floors from 64 camera angles) and `extras.py` (title, portraits) are ray traced by `tools/tracer.c`, then reduced to SMS colours and tiles by `quant.py`, `qarena.py` and `pack.py`. Music is in `tools/music.py`. The game is `src/main.c`.

## Build
Needs Python 3 with numpy and Pillow, gcc, SDCC 4.2 and devkitSMS (SMSlib, PSGlib, crt0, ihx2sms) in `~/.devkitsms`.

    mkdir -p build gen shots
    gcc -O3 -march=native -ffast-math -shared -fPIC tools/tracer.c -o build/tracer.so -lm
    python3 tools/arenas.py && python3 tools/qarena.py && python3 tools/extras.py && python3 tools/pack.py
    ./build.sh

## Controls
1 jab, 2 high kick, forward+1 heavy, down+1 launcher, forward+2 thrust, down+2 sweep, back+2 guard break,
forward+1+2 throw (1 at once to escape, crouch to avoid), 1+2 signature, hold up to jump then 1 or 2 dive kick.
Hold back to guard, down-back to guard low, tap up or down to sidestep (keep holding to circle), tap left or right
twice to dash, press 1 as you land for a quick recovery. Every fighter has private strings: see `chains` in `src/data.h`.
PAUSE pauses: 1 carries on, up quits, and in training 2 changes the partner.

## Modes
Arcade, versus, survival, time attack and training. CPU personalities are the `styles` table in `src/data.h`.

`player/` is the browser player. Its Z80 core is by Nicolas Allemand (MIT, see LICENSE.z80).

## Sound
The announcer is synthesised with eSpeak NG by `tools/voice.py` (needs `pip install espeakng-loader`).
Music and effects are driven by interrupts, one tick per video frame: from the scanline interrupt at line 151 during fights, and from the frame interrupt everywhere else. See `music_tick` and `fast_isr` in `src/main.c`.

## Game Gear version (`gg/`)
`KnuckleMeridian.gg` is a native Game Gear build, 1 MB. `gg/src/main.c` is its engine; moves, stats, CPU styles, models, poses,
music and voices are shared with the Master System version. Its art is rendered again for the 160x144 window: fighters and
arenas at three quarter size, with backgrounds in the 4,096-colour palette.

    python3 gg/tools/gfx.py arenas && python3 gg/tools/gfx.py quant && python3 gg/tools/gfx.py extras
    python3 gg/tools/pack_gg.py && gg/build.sh && python3 gg/tools/page_gg.py

START pauses. Exhibition (pick both fighters, play the CPU) replaces two-player versus: there is no link-cable play.
Tests: `GG=1 node gg/tests.js`, `gg/tiles_test.js`, `gg/moves_test.js`, `gg/modes_test.js`, and `smstest KnuckleMeridian.gg gg/play.txt`.
