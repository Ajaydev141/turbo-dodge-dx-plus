TURBO DODGE DX+

===============



A fast-paced Pygame arcade driving game with a 19-car garage (Ford Model T

to Bugatti Veyron), credit progression, difficulty tiers, boss roadblock

waves, an RPM/MPH gauge, synthesized sound effects, and cheat codes—no

external image or audio files required.





FEATURES

--------

- 19-Car Garage Roster: Progress from the Ford Model T (~45 mph) up to the

  Bugatti Veyron (~253 mph), each with unique paint, handling/grip, nitro

  efficiency, and score multipliers.

- Difficulty Tiers: Choose from EASY, NORMAL, HARD, or INSANE to tune

  traffic speed, spawn density, weaver frequency, and nitro regen.

- Boss Roadblock Waves: Every 350m, a 2-lane barricade forces you into the

  open lane with a warning banner and awards bonus score/credits when cleared.

- Powerups & EMP Blast: Grab Nitro orbs, Shields, and Magnets, or spend 50%

  nitro to trigger an EMP shockwave that clears nearby traffic and barricades.

- Juice & Dynamic Themes: Segmented RPM/MPH gauge, speed lines, particle

  bursts, screen shake, floating score popups, synthesized tone SFX, and

  automatic NIGHT / SYNTH / DAWN theme cycling.

- Local Save Data: Tracks your high score (highscore.txt) and garage

  unlocks/credits (garage_save.json).





SETUP & RUN

-----------

1. python3 -m venv .venv

2. source .venv/bin/activate

3. pip install -r requirements.txt

4. python turbo_dodge_dx.py





CONTROLS

--------

- A / D or Left / Right : Steer lanes (or cycle cars in the garage)

- 1 / 2                 : Previous / next car in the garage

- F                     : Cycle difficulty on the garage screen

- Enter / Space         : Start race or unlock selected car (in the garage)

- Space                 : Nitro boost (while racing)

- E                     : EMP blast (costs 50% nitro)

- P                     : Pause / Resume

- M                     : Mute / Unmute SFX

- C                     : Open cheat code bar

- R                     : Restart after crashing

- Esc                   : Quit





CHEAT CODES

-----------

Press C to open the cheat bar (or type the code directly on the keyboard):

- UNLOCKALL : Unlock all 19 cars

- CREDITS   : Add +5000 CR

- TURBO     : Refill nitro to 100% and fire a free EMP blast

- SHIELD    : Grant Shield + Magnet

- GOD       : Toggle invulnerability on/off





REQUIREMENTS

------------

- Python 3

- pygame>=2.5.0
