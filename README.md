# Knuckle Meridian
An original one-on-one fighting game for the Sega Master System (1 MB, Sega mapper). Homebrew, not licensed by or connected to Sega.

All art starts as 3D polygons: `tools/fighters.py` (models), `poses.py` (44 poses each), `arenas.py` (six 360-degree arenas plus floors from 64 camera angles) and `extras.py` (title, portraits) are ray traced by `tools/tracer.c`, then reduced to SMS colours and tiles by `quant.py`, `qarena.py` and `pack.py`. Music is in `tools/music.py`. The game is `src/main.c`.

## Build
Needs Python 3 with numpy and Pillow, gcc, SDCC 4.2 and devkitSMS (SMSlib, PSGlib, crt0, ihx2sms) in `~/.devkitsms`.

    mkdir -p build gen shots
    gcc -O3 -march=native -ffast-math -shared -fPIC tools/tracer.c -o build/tracer.so -lm
    python3 tools/arenas.py && python3 tools/qarena.py && python3 tools/extras.py && python3 tools/pack.py
    ./build.sh

## Controls
1 jab, 2 high kick, forward+1 heavy, down+1 launcher, forward+2 thrust, down+2 sweep, hold up to jump then 1 or 2 dive kick,
1+2 signature. Hold back to guard, down-back to guard low, tap up or down to sidestep (keep holding to circle), tap left or right twice to dash.
Strings: 1,1,1 / 1,1,2 / 1,2. PAUSE pauses.

`player/` is the browser player. Its Z80 core is by Nicolas Allemand (MIT, see LICENSE.z80).

## Sound
Music and effects are driven by interrupts, one tick per video frame: from the scanline interrupt at line 151 during fights, and from the frame interrupt everywhere else. See `music_tick` and `fast_isr` in `src/main.c`.
