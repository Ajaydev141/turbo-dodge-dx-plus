# Turbo Dodge DX+

A fast-paced Pygame arcade driving game with a 19-car garage (Model T to Bugatti Veyron), credit progression, difficulty tiers, boss roadblock waves, an RPM/MPH gauge, synthesized sound effects, and cheat codes—no external image or audio files required.

## Features
- **19-Car Garage Roster:** Progress from the Ford Model T (~45 mph) up to the Bugatti Veyron (~253 mph), each with unique paint, handling/grip, nitro efficiency, and score multipliers.
- **Difficulty Tiers:** Choose from `EASY`, `NORMAL`, `HARD`, or `INSANE` to tune traffic speed, spawn density, weaver frequency, and nitro regen.
- **Boss Roadblock Waves:** Every 350m, a 2-lane barricade forces you into the open lane with a warning banner and awards bonus score/credits when cleared.
- **Powerups & EMP Blast:** Grab Nitro orbs, Shields, and Magnets, or spend 50% nitro to trigger an EMP shockwave that clears nearby traffic and barricades.
- **Juice & Dynamic Themes:** Segmented RPM/MPH gauge, speed lines, particle bursts, screen shake, floating score popups, synthesized tone SFX, and automatic `NIGHT` / `SYNTH` / `DAWN` theme cycling.
- **Local Save Data:** Tracks your high score (`highscore.txt`) and garage unlocks/credits (`garage_save.json`).

## Setup & Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python turbo_dodge_dx.py
