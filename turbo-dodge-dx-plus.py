import json
import math
import os
import random
import sys

import pygame

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HIGHSCORE_FILE = os.path.join(BASE_DIR, "highscore.txt")
SAVE_FILE = os.path.join(BASE_DIR, "garage_save.json")

WIDTH, HEIGHT = 640, 780
FPS = 60
ROAD_LEFT, ROAD_RIGHT = 135, 585
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT
LANES = [
    ROAD_LEFT + ROAD_WIDTH * (1 / 6),
    ROAD_LEFT + ROAD_WIDTH * (3 / 6),
    ROAD_LEFT + ROAD_WIDTH * (5 / 6),
]
PLAYER_Y = HEIGHT - 140
CAR_W, CAR_H = 48, 82

BG_COLOR = (9, 13, 22)
NITRO_PLAYER_COLOR = (0, 245, 212)
TRAFFIC_NORMAL = (255, 77, 109)
TRAFFIC_FAST = (155, 93, 229)
TRAFFIC_WEAVER = (255, 159, 28)
HAZARD_COLOR = (251, 191, 36)
ORB_COLOR = (0, 187, 249)
SHIELD_COLOR = (46, 235, 168)
MAGNET_COLOR = (255, 214, 102)

# (name, top_mph, color, grip_blend, nitro_drain_mult, score_mult, unlock_cost)
CARS = [
    ("Ford Model T", 45, (71, 85, 105), 0.17, 1.25, 0.85, 0),
    ("Citroen 2CV", 70, (148, 163, 184), 0.19, 1.18, 0.90, 120),
    ("VW Beetle", 81, (226, 232, 240), 0.21, 1.12, 0.95, 220),
    ("Land Rover S1", 80, (74, 124, 89), 0.20, 1.15, 0.95, 320),
    ("Austin Mini", 85, (220, 38, 38), 0.30, 1.08, 1.00, 450),
    ("Toyota Hilux", 110, (100, 116, 139), 0.22, 1.05, 1.05, 600),
    ("Mazda MX-5", 135, (239, 68, 68), 0.33, 0.98, 1.10, 800),
    ("DeLorean DMC-12", 130, (203, 213, 225), 0.24, 0.95, 1.15, 1050),
    ("Honda Civic", 150, (59, 130, 246), 0.29, 0.95, 1.15, 1300),
    ("VW Golf GTI", 155, (248, 113, 113), 0.30, 0.93, 1.20, 1600),
    ("BMW E30 M3", 146, (147, 197, 253), 0.32, 0.92, 1.20, 1950),
    ("Jaguar E-Type", 150, (22, 163, 74), 0.27, 0.92, 1.25, 2350),
    ("Aston DB5", 155, (156, 163, 175), 0.26, 0.90, 1.25, 2800),
    ("Porsche 911", 205, (250, 204, 21), 0.34, 0.86, 1.35, 3400),
    ("Ferrari 250 GTO", 174, (225, 29, 72), 0.31, 0.88, 1.35, 4100),
    ("Countach", 186, (251, 191, 36), 0.28, 0.86, 1.40, 4900),
    ("Ferrari F40", 201, (239, 68, 68), 0.33, 0.83, 1.50, 5800),
    ("McLaren F1", 240, (245, 158, 11), 0.36, 0.78, 1.65, 7000),
    ("Bugatti Veyron", 253, (14, 165, 233), 0.35, 0.74, 1.80, 8500),
]

DIFFICULTIES = [
    ("EASY", 5.2, 13.5, 58, 28, 0.06, 460.0, 1.45, (46, 235, 168)),
    ("NORMAL", 7.0, 17.5, 46, 20, 0.16, 360.0, 1.05, (56, 189, 248)),
    ("HARD", 8.8, 21.0, 38, 16, 0.26, 280.0, 0.85, (251, 191, 36)),
    ("INSANE", 10.6, 25.0, 31, 13, 0.38, 210.0, 0.70, (255, 77, 109)),
]

THEMES = [
    ("NIGHT", (19, 26, 42), (0, 245, 212), (51, 65, 85)),
    ("SYNTH", (28, 16, 48), (244, 114, 182), (91, 58, 130)),
    ("DAWN", (18, 34, 46), (251, 191, 36), (64, 96, 112)),
]


def load_highscore():
    try:
        with open(HIGHSCORE_FILE, "r", encoding="utf-8") as f:
            return max(0, int(f.read().strip()))
    except (OSError, ValueError):
        return 0


def save_highscore(value):
    try:
        with open(HIGHSCORE_FILE, "w", encoding="utf-8") as f:
            f.write(str(int(value)))
    except OSError:
        pass


def load_garage_save():
    default = {"credits": 0, "unlocked": [0], "cheats_used": False}
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        credits = max(0, int(data.get("credits", 0)))
        unlocked = sorted(
            {
                int(i)
                for i in data.get("unlocked", [0])
                if isinstance(i, int) and 0 <= i < len(CARS)
            }
            | {0}
        )
        return {
            "credits": credits,
            "unlocked": unlocked,
            "cheats_used": bool(data.get("cheats_used", False)),
        }
    except (OSError, ValueError, TypeError):
        return default


def save_garage_save(save_data):
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(save_data, f, indent=2)
    except OSError:
        pass


def make_tone(freq_start, freq_end, duration_s, volume=0.18):
    if not pygame.mixer.get_init():
        return None
    sample_rate = 22050
    n_samples = int(sample_rate * duration_s)
    buf = bytearray()
    phase = 0.0
    for i in range(n_samples):
        t = i / max(1, n_samples - 1)
        freq = freq_start + (freq_end - freq_start) * t
        phase += 2.0 * math.pi * freq / sample_rate
        envelope = (1.0 - t) ** 1.4
        sample = int(math.sin(phase) * 32767 * volume * envelope)
        buf += sample.to_bytes(2, byteorder="little", signed=True)
    return pygame.mixer.Sound(buffer=bytes(buf))


def draw_car(surface, cx, cy, color, is_player=False, boosting=False, shielded=False):
    x = cx - CAR_W / 2
    y = cy - CAR_H / 2
    rect = pygame.Rect(x, y, CAR_W, CAR_H)

    if is_player:
        glow_color = NITRO_PLAYER_COLOR if boosting else color
        glow_rect = rect.inflate(14, 14)
        glow_surf = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
        pygame.draw.rect(
            glow_surf, (*glow_color, 55), glow_surf.get_rect(), border_radius=16
        )
        surface.blit(glow_surf, glow_rect.topleft)

    pygame.draw.rect(surface, color, rect, border_radius=12)

    glass = (15, 23, 42)
    pygame.draw.rect(surface, glass, (x + 8, y + 15, CAR_W - 16, 17), border_radius=4)
    pygame.draw.rect(
        surface, glass, (x + 10, y + CAR_H - 26, CAR_W - 20, 12), border_radius=3
    )

    if is_player:
        pygame.draw.rect(
            surface, (255, 255, 230), (x + 7, y + 2, 9, 5), border_radius=2
        )
        pygame.draw.rect(
            surface, (255, 255, 230), (x + CAR_W - 16, y + 2, 9, 5), border_radius=2
        )
    else:
        pygame.draw.rect(
            surface, (255, 210, 210), (x + 7, y + CAR_H - 7, 9, 5), border_radius=2
        )
        pygame.draw.rect(
            surface,
            (255, 210, 210),
            (x + CAR_W - 16, y + CAR_H - 7, 9, 5),
            border_radius=2,
        )

    if is_player and shielded:
        shield_rect = rect.inflate(26, 24)
        pygame.draw.ellipse(surface, SHIELD_COLOR, shield_rect, width=3)


def draw_rpm_gauge(
    surface,
    speed,
    diff_cfg,
    car_cfg,
    boosting,
    nitro,
    magnet_timer,
    border_color,
    font_lbl,
    font_val,
):
    _, base_speed, max_speed, *_ = diff_cfg
    _, top_mph, car_color, *_ = car_cfg

    panel = pygame.Rect(16, 72, 102, HEIGHT - 96)
    pygame.draw.rect(surface, (14, 20, 34), panel, border_radius=12)
    pygame.draw.rect(surface, (42, 56, 82), panel, width=2, border_radius=12)

    lbl = font_lbl.render("RPM", True, (148, 163, 184))
    surface.blit(lbl, lbl.get_rect(center=(panel.centerx, panel.top + 22)))

    span = max(1.0, max_speed - base_speed)
    speed_norm = max(0.0, min(1.0, (speed - base_speed) / span))
    rpm = min(8800, int(1400 + speed_norm * 5800 + (1500 if boosting else 0)))
    rpm_ratio = max(0.0, min(1.0, (rpm - 1000) / 7800))

    bar_x = panel.left + 26
    bar_y = panel.top + 52
    bar_w = 50
    bar_h = panel.height - 190

    pygame.draw.rect(
        surface, (25, 34, 54), (bar_x, bar_y, bar_w, bar_h), border_radius=8
    )

    segments = 24
    gap = 3
    seg_h = (bar_h - gap * (segments - 1)) / segments
    active_segs = int(rpm_ratio * segments)
    for i in range(active_segs):
        frac = i / segments
        if frac < 0.65:
            col = border_color
        elif frac < 0.85:
            col = car_color
        else:
            col = TRAFFIC_NORMAL
        sy = bar_y + bar_h - (i + 1) * seg_h - i * gap
        pygame.draw.rect(
            surface, col, (bar_x + 4, sy, bar_w - 8, seg_h), border_radius=2
        )

    rpm_txt = font_val.render(f"{rpm}", True, (248, 250, 252))
    surface.blit(rpm_txt, rpm_txt.get_rect(center=(panel.centerx, bar_y + bar_h + 24)))

    mph = int((top_mph * (0.45 + 0.55 * speed_norm)) * (1.18 if boosting else 1.0))
    mph_txt = font_lbl.render(
        f"{mph} MPH", True, border_color if boosting else (148, 163, 184)
    )
    surface.blit(mph_txt, mph_txt.get_rect(center=(panel.centerx, bar_y + bar_h + 46)))

    m_rect = pygame.Rect(panel.left + 16, panel.bottom - 62, panel.width - 32, 12)
    pygame.draw.rect(surface, (25, 34, 54), m_rect, border_radius=5)
    m_ratio = max(0.0, min(1.0, magnet_timer / 420.0))
    if m_ratio > 0:
        pygame.draw.rect(
            surface,
            MAGNET_COLOR,
            (
                m_rect.left + 2,
                m_rect.top + 2,
                int((m_rect.width - 4) * m_ratio),
                m_rect.height - 4,
            ),
            border_radius=4,
        )
    m_lbl = font_lbl.render(
        "MAG", True, MAGNET_COLOR if m_ratio > 0 else (100, 116, 139)
    )
    surface.blit(m_lbl, m_lbl.get_rect(center=(panel.centerx, m_rect.top - 10)))

    n_rect = pygame.Rect(panel.left + 16, panel.bottom - 30, panel.width - 32, 14)
    pygame.draw.rect(surface, (25, 34, 54), n_rect, border_radius=6)
    fill_w = int((n_rect.width - 4) * max(0.0, min(1.0, nitro / 100.0)))
    if fill_w > 0:
        pygame.draw.rect(
            surface,
            ORB_COLOR,
            (n_rect.left + 2, n_rect.top + 2, fill_w, n_rect.height - 4),
            border_radius=4,
        )


def main():
    pygame.init()
    try:
        pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
    except pygame.error:
        pass

    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Turbo Dodge DX+ Garage & Cheats")
    clock = pygame.time.Clock()

    font_hud = pygame.font.SysFont("DejaVu Sans Mono", 12, bold=True)
    font_lbl = pygame.font.SysFont("DejaVu Sans Mono", 12, bold=True)
    font_val = pygame.font.SysFont("DejaVu Sans Mono", 15, bold=True)
    font_pop = pygame.font.SysFont("DejaVu Sans Mono", 19, bold=True)
    font_float = pygame.font.SysFont("DejaVu Sans Mono", 14, bold=True)
    font_title = pygame.font.SysFont("DejaVu Sans Mono", 34, bold=True)
    font_sub = pygame.font.SysFont("DejaVu Sans Mono", 15)

    snd_orb = make_tone(520, 980, 0.14, 0.14)
    snd_shield = make_tone(420, 860, 0.20, 0.15)
    snd_magnet = make_tone(600, 1200, 0.18, 0.14)
    snd_emp = make_tone(900, 120, 0.32, 0.20)
    snd_block = make_tone(320, 140, 0.22, 0.20)
    snd_near = make_tone(740, 620, 0.09, 0.10)
    snd_crash = make_tone(190, 42, 0.38, 0.24)
    snd_unlock = make_tone(500, 1150, 0.24, 0.16)

    highscore = load_highscore()
    save_data = load_garage_save()
    muted = False
    car_idx = 0
    diff_idx = 0
    god_mode = False
    cheat_input_open = False
    cheat_buffer = ""
    typed_history = ""

    def play_snd(snd):
        if snd and not muted:
            snd.play()

    def reset_game(started=True):
        diff_cfg = DIFFICULTIES[diff_idx]
        return {
            "started": started,
            "lane": 1,
            "player_x": LANES[1],
            "score": 0,
            "run_credits": 0,
            "distance": 0.0,
            "combo": 1,
            "combo_timer": 0.0,
            "speed": diff_cfg[1],
            "nitro": 100.0,
            "shield": False,
            "magnet_timer": 0.0,
            "invuln_frames": 0.0,
            "emp_ring": 0.0,
            "hazard_cd": diff_cfg[6],
            "new_best": False,
            "game_over": False,
            "paused": False,
            "shake": 0.0,
            "dash_offset": 0.0,
            "spawn_cd": 0.0,
            "traffic": [],
            "hazards": [],
            "orbs": [],
            "shields": [],
            "magnets": [],
            "particles": [],
            "floaters": [],
            "speed_lines": [
                [
                    random.choice([ROAD_LEFT - 8, ROAD_RIGHT + 8]),
                    random.uniform(0, HEIGHT),
                    random.uniform(22, 55),
                ]
                for _ in range(18)
            ],
            "popup_text": "",
            "popup_color": THEMES[0][2],
            "popup_timer": 0.0,
        }

    state = reset_game(started=False)

    def add_score(base_pts, x=None, y=None, color=(250, 204, 21)):
        car_mult = CARS[car_idx][5]
        pts = max(1, int(base_pts * state["combo"] * car_mult))
        cr = max(1, pts // 4)
        state["score"] += pts
        state["run_credits"] += cr
        save_data["credits"] += cr
        state["combo_timer"] = 240.0
        state["combo"] = (
            min(5, state["combo"] + 1) if base_pts >= 15 else state["combo"]
        )
        if x is not None and y is not None:
            state["floaters"].append(
                {"text": f"+{pts}", "x": x, "y": y, "life": 42.0, "color": color}
            )
        return pts

    def set_popup(text, color):
        state["popup_text"] = text
        state["popup_color"] = color
        state["popup_timer"] = 56.0

    def spawn_particles(x, y, color, count=24):
        for _ in range(count):
            ang = random.uniform(0, math.tau)
            spd = random.uniform(2.0, 9.5)
            state["particles"].append(
                {
                    "x": x,
                    "y": y,
                    "vx": math.cos(ang) * spd,
                    "vy": math.sin(ang) * spd,
                    "life": random.uniform(18, 36),
                    "color": color,
                }
            )

    def trigger_emp(free_cheat=False):
        if not free_cheat and state["nitro"] < 50.0:
            return
        if not free_cheat:
            state["nitro"] -= 50.0
        state["emp_ring"] = 18.0
        state["shake"] = 10.0
        cleared = 0
        kept = []
        for car in state["traffic"]:
            if car["y"] > -40 and abs(car["y"] - PLAYER_Y) < 360:
                spawn_particles(car["x"], car["y"], NITRO_PLAYER_COLOR, 16)
                cleared += 1
            else:
                kept.append(car)
        state["traffic"] = kept
        state["hazards"].clear()
        pts = add_score(
            20 * max(1, cleared), state["player_x"], PLAYER_Y - 50, NITRO_PLAYER_COLOR
        )
        set_popup(f"EMP BLAST +{pts}", NITRO_PLAYER_COLOR)
        play_snd(snd_emp)

    def apply_cheat(code):
        nonlocal god_mode
        code = code.strip().upper()
        if not code:
            return
        save_data["cheats_used"] = True
        if code == "UNLOCKALL":
            save_data["unlocked"] = list(range(len(CARS)))
            save_garage_save(save_data)
            set_popup("CHEAT: ALL CARS UNLOCKED!", SHIELD_COLOR)
            play_snd(snd_unlock)
        elif code == "CREDITS":
            save_data["credits"] += 5000
            save_garage_save(save_data)
            set_popup("CHEAT: +5000 CR!", (250, 204, 21))
            play_snd(snd_unlock)
        elif code == "TURBO":
            state["nitro"] = 100.0
            trigger_emp(free_cheat=True)
            set_popup("CHEAT: FULL NITRO + EMP!", NITRO_PLAYER_COLOR)
        elif code == "SHIELD":
            state["shield"] = True
            state["magnet_timer"] = 420.0
            set_popup("CHEAT: SHIELD + MAGNET!", SHIELD_COLOR)
            play_snd(snd_shield)
        elif code == "GOD":
            god_mode = not god_mode
            set_popup(
                f"CHEAT: GOD {'ON' if god_mode else 'OFF'}",
                MAGNET_COLOR if god_mode else (148, 163, 184),
            )
            play_snd(snd_magnet)
        else:
            set_popup(f"UNKNOWN CODE: {code}", TRAFFIC_NORMAL)

    def lane_clear(lane_idx, min_y=145):
        lx = LANES[lane_idx]
        for group in (
            state["traffic"],
            state["hazards"],
            state["orbs"],
            state["shields"],
            state["magnets"],
        ):
            for item in group:
                if abs(item["x"] - lx) < 12 and item["y"] < min_y:
                    return False
        return True

    def spawn_traffic():
        diff_cfg = DIFFICULTIES[diff_idx]
        weaver_chance = diff_cfg[5]
        free = [i for i in range(3) if lane_clear(i, 155)]
        if not free:
            return
        lane_idx = random.choice(free)
        roll = random.random()
        if roll < weaver_chance:
            kind = "weaver"
        elif roll < weaver_chance + 0.25:
            kind = "fast"
        else:
            kind = "normal"

        target_lane = lane_idx
        if kind == "weaver":
            choices = [i for i in (lane_idx - 1, lane_idx + 1) if 0 <= i <= 2]
            if choices:
                target_lane = random.choice(choices)

        state["traffic"].append(
            {
                "lane": lane_idx,
                "target_lane": target_lane,
                "x": LANES[lane_idx],
                "y": -CAR_H,
                "kind": kind,
                "weaved": False,
                "near_checked": False,
            }
        )

    def spawn_hazard_wave():
        lane_idx = random.randrange(3)
        state["hazards"].append(
            {"lane": lane_idx, "x": LANES[lane_idx], "y": -30, "warn": 70.0}
        )
        set_popup(f"HAZARD LANE {lane_idx + 1}!", HAZARD_COLOR)

    def spawn_pickup():
        free = [i for i in range(3) if lane_clear(i, 180)]
        if not free:
            return
        lane_idx = random.choice(free)
        bonus = 0.08 if diff_idx == 0 else 0.0
        roll = random.random()
        if roll < 0.16 + bonus and not state["shield"]:
            state["shields"].append({"lane": lane_idx, "x": LANES[lane_idx], "y": -24})
        elif roll < 0.30 + bonus and state["magnet_timer"] <= 0:
            state["magnets"].append({"lane": lane_idx, "x": LANES[lane_idx], "y": -24})
        elif roll < 0.72:
            state["orbs"].append({"lane": lane_idx, "x": LANES[lane_idx], "y": -24})

    while True:
        dt_ms = clock.tick(FPS)
        dt = min(3.0, dt_ms / (1000 / FPS))

        diff_cfg = DIFFICULTIES[diff_idx]
        (
            diff_name,
            base_speed,
            max_speed,
            spawn_base,
            spawn_min,
            _,
            hazard_cd,
            regen_mult,
            diff_color,
        ) = diff_cfg
        car_cfg = CARS[car_idx]
        (
            car_name,
            top_mph,
            player_paint,
            grip_blend,
            nitro_drain_mult,
            _,
            unlock_cost,
        ) = car_cfg
        is_unlocked = car_idx in save_data["unlocked"]
        theme_name, road_color, border_color, dash_color = THEMES[
            (state["score"] // 300) % len(THEMES)
        ]

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                save_garage_save(save_data)
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if cheat_input_open:
                    if event.key == pygame.K_ESCAPE:
                        cheat_input_open = False
                        cheat_buffer = ""
                    elif event.key == pygame.K_RETURN:
                        apply_cheat(cheat_buffer)
                        cheat_buffer = ""
                        cheat_input_open = False
                    elif event.key == pygame.K_BACKSPACE:
                        cheat_buffer = cheat_buffer[:-1]
                    elif (
                        event.unicode
                        and event.unicode.isalnum()
                        and len(cheat_buffer) < 16
                    ):
                        cheat_buffer += event.unicode.upper()
                    continue

                if event.key == pygame.K_c:
                    cheat_input_open = True
                    cheat_buffer = ""
                    continue

                if event.unicode and event.unicode.isalpha():
                    typed_history = (typed_history + event.unicode.upper())[-12:]
                    for code in ("UNLOCKALL", "CREDITS", "TURBO", "SHIELD", "GOD"):
                        if typed_history.endswith(code):
                            apply_cheat(code)
                            typed_history = ""
                            break

                if event.key == pygame.K_m:
                    muted = not muted
                elif event.key == pygame.K_ESCAPE:
                    save_garage_save(save_data)
                    pygame.quit()
                    sys.exit()
                elif not state["started"]:
                    if event.key in (pygame.K_1, pygame.K_LEFT, pygame.K_a):
                        car_idx = (car_idx - 1) % len(CARS)
                    elif event.key in (pygame.K_2, pygame.K_RIGHT, pygame.K_d):
                        car_idx = (car_idx + 1) % len(CARS)
                    elif event.key == pygame.K_f:
                        diff_idx = (diff_idx + 1) % len(DIFFICULTIES)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        if is_unlocked:
                            state = reset_game(started=True)
                        elif save_data["credits"] >= unlock_cost:
                            save_data["credits"] -= unlock_cost
                            save_data["unlocked"].append(car_idx)
                            save_garage_save(save_data)
                            set_popup(f"UNLOCKED {car_name}!", SHIELD_COLOR)
                            play_snd(snd_unlock)
                        else:
                            set_popup(f"NEED {unlock_cost} CR!", TRAFFIC_NORMAL)
                elif (
                    event.key == pygame.K_p
                    and state["started"]
                    and not state["game_over"]
                ):
                    state["paused"] = not state["paused"]
                elif (
                    event.key == pygame.K_e
                    and state["started"]
                    and not state["game_over"]
                    and not state["paused"]
                ):
                    trigger_emp(free_cheat=False)
                elif (
                    event.key in (pygame.K_LEFT, pygame.K_a)
                    and state["started"]
                    and not state["game_over"]
                    and not state["paused"]
                ):
                    state["lane"] = max(0, state["lane"] - 1)
                elif (
                    event.key in (pygame.K_RIGHT, pygame.K_d)
                    and state["started"]
                    and not state["game_over"]
                    and not state["paused"]
                ):
                    state["lane"] = min(2, state["lane"] + 1)
                elif event.key == pygame.K_r and state["game_over"]:
                    save_garage_save(save_data)
                    state = reset_game(started=True)

        keys = pygame.key.get_pressed()
        boosting = (
            state["started"]
            and (not state["game_over"])
            and (not state["paused"])
            and (not cheat_input_open)
            and keys[pygame.K_SPACE]
            and state["nitro"] > 1.0
        )

        active_play = (
            state["started"] and (not state["game_over"]) and (not state["paused"])
        )

        if active_play:
            if state["invuln_frames"] > 0:
                state["invuln_frames"] = max(0.0, state["invuln_frames"] - dt)
            if state["magnet_timer"] > 0:
                state["magnet_timer"] = max(0.0, state["magnet_timer"] - dt)
            if state["combo_timer"] > 0:
                state["combo_timer"] = max(0.0, state["combo_timer"] - dt)
                if state["combo_timer"] == 0:
                    state["combo"] = 1

            if boosting:
                state["nitro"] = max(0.0, state["nitro"] - 1.15 * nitro_drain_mult * dt)
                step_speed = state["speed"] * 1.52
            else:
                state["nitro"] = min(100.0, state["nitro"] + 0.25 * regen_mult * dt)
                step_speed = state["speed"]

            prev_km = int(state["distance"] // 50)
            state["distance"] += step_speed * 0.08 * dt
            curr_km = int(state["distance"] // 50)
            if curr_km > prev_km:
                save_data["credits"] += 25
                state["run_credits"] += 25

            target_x = LANES[state["lane"]]
            state["player_x"] += (target_x - state["player_x"]) * (
                1.0 - (1.0 - grip_blend) ** dt
            )
            state["dash_offset"] = (state["dash_offset"] + step_speed * dt) % 96

            for line in state["speed_lines"]:
                line[1] += step_speed * (2.1 if boosting else 1.1) * dt
                if line[1] > HEIGHT + 40:
                    line[1] = -line[2]

            state["spawn_cd"] -= dt
            if state["spawn_cd"] <= 0:
                spawn_traffic()
                spawn_pickup()
                state["spawn_cd"] = max(
                    spawn_min, int(spawn_base - (state["speed"] - base_speed) * 1.4)
                )

            state["hazard_cd"] -= dt
            if state["hazard_cd"] <= 0:
                spawn_hazard_wave()
                state["hazard_cd"] = max(180.0, hazard_cd - state["speed"] * 4.0)

            player_rect = pygame.Rect(
                state["player_x"] - CAR_W * 0.40,
                PLAYER_Y - CAR_H * 0.40,
                CAR_W * 0.80,
                CAR_H * 0.80,
            )

            def handle_hit(hit_x, hit_y, particles_col):
                if god_mode:
                    return False
                if state["shield"]:
                    state["shield"] = False
                    state["invuln_frames"] = 55.0
                    state["shake"] = 8.0
                    spawn_particles(hit_x, hit_y, SHIELD_COLOR, 28)
                    set_popup("SHIELD SAVED!", SHIELD_COLOR)
                    play_snd(snd_block)
                    return False
                if state["invuln_frames"] <= 0:
                    state["game_over"] = True
                    state["shake"] = 14.0
                    spawn_particles(state["player_x"], PLAYER_Y, TRAFFIC_NORMAL, 32)
                    spawn_particles(hit_x, hit_y, particles_col, 20)
                    nonlocal highscore
                    if state["score"] > highscore:
                        highscore = state["score"]
                        state["new_best"] = True
                        save_highscore(highscore)
                    save_garage_save(save_data)
                    play_snd(snd_crash)
                    return True
                return False

            next_traffic = []
            for car in state["traffic"]:
                if car["kind"] == "fast":
                    mult = 1.18
                elif car["kind"] == "weaver":
                    mult = 0.90
                else:
                    mult = 0.78
                car["y"] += step_speed * mult * dt

                if car["kind"] == "weaver" and not car["weaved"] and car["y"] > 170:
                    car["weaved"] = True
                    car["lane"] = car["target_lane"]

                car["x"] += (LANES[car["lane"]] - car["x"]) * (1.0 - (1.0 - 0.12) ** dt)

                if (
                    not car["near_checked"]
                    and car["y"] > PLAYER_Y
                    and abs(car["lane"] - state["lane"]) == 1
                ):
                    car["near_checked"] = True
                    pts = add_score(15, car["x"], PLAYER_Y - 25, player_paint)
                    set_popup(f"CLOSE +{pts}", player_paint)
                    play_snd(snd_near)

                car_rect = pygame.Rect(
                    car["x"] - CAR_W * 0.42,
                    car["y"] - CAR_H * 0.42,
                    CAR_W * 0.84,
                    CAR_H * 0.84,
                )
                if player_rect.colliderect(car_rect):
                    if handle_hit(car["x"], car["y"], player_paint):
                        break
                    continue

                if car["y"] < HEIGHT + CAR_H:
                    next_traffic.append(car)
                else:
                    state["score"] += 10
            state["traffic"] = next_traffic

            next_hazards = []
            for hz in state["hazards"]:
                if hz["warn"] > 0:
                    hz["warn"] = max(0.0, hz["warn"] - dt)
                else:
                    hz["y"] += step_speed * 1.02 * dt
                hz_rect = pygame.Rect(hz["x"] - 26, hz["y"] - 16, 52, 32)
                if hz["warn"] <= 0 and player_rect.colliderect(hz_rect):
                    if handle_hit(hz["x"], hz["y"], HAZARD_COLOR):
                        break
                    continue
                if hz["y"] < HEIGHT + 40:
                    next_hazards.append(hz)
            state["hazards"] = next_hazards

            def move_pickups(group, kind):
                kept = []
                for item in group:
                    item["y"] += step_speed * 0.82 * dt
                    if state["magnet_timer"] > 0:
                        dx = state["player_x"] - item["x"]
                        dy = PLAYER_Y - item["y"]
                        dist = math.hypot(dx, dy)
                        if dist < 250 and dist > 1:
                            pull = (1.0 - dist / 250.0) * 12.0 * dt
                            item["x"] += (dx / dist) * pull
                            item["y"] += (dy / dist) * pull

                    rect = pygame.Rect(item["x"] - 18, item["y"] - 18, 36, 36)
                    if player_rect.colliderect(rect):
                        if kind == "orb":
                            state["nitro"] = min(100.0, state["nitro"] + 35.0)
                            pts = add_score(25, item["x"], item["y"], ORB_COLOR)
                            set_popup(f"NITRO +{pts}", ORB_COLOR)
                            spawn_particles(item["x"], item["y"], ORB_COLOR, 14)
                            play_snd(snd_orb)
                        elif kind == "shield":
                            state["shield"] = True
                            pts = add_score(30, item["x"], item["y"], SHIELD_COLOR)
                            set_popup(f"SHIELD +{pts}", SHIELD_COLOR)
                            spawn_particles(item["x"], item["y"], SHIELD_COLOR, 18)
                            play_snd(snd_shield)
                        elif kind == "magnet":
                            state["magnet_timer"] = 420.0
                            pts = add_score(30, item["x"], item["y"], MAGNET_COLOR)
                            set_popup(f"MAGNET +{pts}", MAGNET_COLOR)
                            spawn_particles(item["x"], item["y"], MAGNET_COLOR, 18)
                            play_snd(snd_magnet)
                        continue
                    if item["y"] < HEIGHT + 30:
                        kept.append(item)
                return kept

            state["orbs"] = move_pickups(state["orbs"], "orb")
            state["shields"] = move_pickups(state["shields"], "shield")
            state["magnets"] = move_pickups(state["magnets"], "magnet")

            if state["score"] > highscore:
                highscore = state["score"]
                state["new_best"] = True

            state["speed"] = min(max_speed, state["speed"] + 0.0032 * dt)

        if not state["paused"]:
            state["particles"] = [
                {
                    **p,
                    "x": p["x"] + p["vx"] * dt,
                    "y": p["y"] + p["vy"] * dt,
                    "vx": p["vx"] * (0.94**dt),
                    "vy": p["vy"] * (0.94**dt),
                    "life": p["life"] - dt,
                }
                for p in state["particles"]
                if p["life"] - dt > 0
            ]
            state["floaters"] = [
                {**f, "y": f["y"] - 1.1 * dt, "life": f["life"] - dt}
                for f in state["floaters"]
                if f["life"] - dt > 0
            ]
            if state["emp_ring"] > 0:
                state["emp_ring"] += 26.0 * dt
                if state["emp_ring"] > 420.0:
                    state["emp_ring"] = 0.0
            if state["popup_timer"] > 0:
                state["popup_timer"] = max(0.0, state["popup_timer"] - dt)
            state["shake"] = max(0.0, state["shake"] - 0.85 * dt)

        shake_x = shake_y = 0.0
        if not state["paused"]:
            shake_x = (
                random.uniform(-state["shake"], state["shake"])
                if state["shake"] > 0
                else 0.0
            )
            shake_y = (
                random.uniform(-state["shake"], state["shake"])
                if state["shake"] > 0
                else 0.0
            )

        # --- DRAW ---
        screen.fill(BG_COLOR)

        for lx, ly, llen in state["speed_lines"]:
            pygame.draw.line(
                screen,
                border_color if boosting else (30, 41, 59),
                (int(lx + shake_x), int(ly)),
                (int(lx + shake_x), int(ly + llen)),
                2 if boosting else 1,
            )

        road_rect = pygame.Rect(ROAD_LEFT + shake_x, 0, ROAD_WIDTH, HEIGHT)
        pygame.draw.rect(screen, road_color, road_rect)
        pygame.draw.line(
            screen,
            border_color,
            (ROAD_LEFT + shake_x, 0),
            (ROAD_LEFT + shake_x, HEIGHT),
            4,
        )
        pygame.draw.line(
            screen,
            border_color,
            (ROAD_RIGHT + shake_x, 0),
            (ROAD_RIGHT + shake_x, HEIGHT),
            4,
        )

        for divider_x in (ROAD_LEFT + ROAD_WIDTH / 3, ROAD_LEFT + ROAD_WIDTH * 2 / 3):
            y = -96 + state["dash_offset"]
            while y < HEIGHT + 60:
                pygame.draw.rect(
                    screen,
                    dash_color,
                    (divider_x - 3 + shake_x, y + shake_y, 6, 46),
                    border_radius=3,
                )
                y += 96

        for hz in state["hazards"]:
            hx, hy = hz["x"] + shake_x, hz["y"] + shake_y
            if hz["warn"] > 0:
                warn_rect = pygame.Rect(hx - 48, 60, 96, 36)
                pygame.draw.rect(screen, (60, 35, 10), warn_rect, border_radius=8)
                pygame.draw.rect(
                    screen, HAZARD_COLOR, warn_rect, width=2, border_radius=8
                )
                w_txt = font_lbl.render("! HAZARD !", True, HAZARD_COLOR)
                screen.blit(w_txt, w_txt.get_rect(center=warn_rect.center))
            else:
                pygame.draw.rect(
                    screen, (120, 72, 12), (hx - 28, hy - 14, 56, 28), border_radius=6
                )
                pygame.draw.rect(
                    screen,
                    HAZARD_COLOR,
                    (hx - 28, hy - 14, 56, 28),
                    width=3,
                    border_radius=6,
                )

        for orb in state["orbs"]:
            ox, oy = orb["x"] + shake_x, orb["y"] + shake_y
            pygame.draw.circle(screen, (0, 110, 160), (int(ox), int(oy)), 18)
            pygame.draw.circle(screen, ORB_COLOR, (int(ox), int(oy)), 12)

        for sh in state["shields"]:
            sx, sy = sh["x"] + shake_x, sh["y"] + shake_y
            pygame.draw.circle(screen, (16, 92, 68), (int(sx), int(sy)), 20)
            pygame.draw.circle(screen, SHIELD_COLOR, (int(sx), int(sy)), 13, width=3)
            pygame.draw.circle(screen, SHIELD_COLOR, (int(sx), int(sy)), 5)

        for mg in state["magnets"]:
            mx, my = mg["x"] + shake_x, mg["y"] + shake_y
            pygame.draw.circle(screen, (112, 84, 16), (int(mx), int(my)), 20)
            pygame.draw.arc(
                screen,
                MAGNET_COLOR,
                (int(mx) - 12, int(my) - 12, 24, 24),
                0,
                math.pi,
                4,
            )
            pygame.draw.rect(screen, MAGNET_COLOR, (int(mx) - 12, int(my), 6, 10))
            pygame.draw.rect(screen, MAGNET_COLOR, (int(mx) + 6, int(my), 6, 10))

        for car in state["traffic"]:
            if car["kind"] == "fast":
                color = TRAFFIC_FAST
            elif car["kind"] == "weaver":
                color = TRAFFIC_WEAVER
            else:
                color = TRAFFIC_NORMAL
            draw_car(screen, car["x"] + shake_x, car["y"] + shake_y, color)

        if state["magnet_timer"] > 0 and state["started"]:
            pygame.draw.circle(
                screen,
                MAGNET_COLOR,
                (int(state["player_x"] + shake_x), int(PLAYER_Y + shake_y)),
                64,
                width=1,
            )

        if state["emp_ring"] > 0:
            pygame.draw.circle(
                screen,
                NITRO_PLAYER_COLOR,
                (int(state["player_x"] + shake_x), int(PLAYER_Y + shake_y)),
                int(state["emp_ring"]),
                width=4,
            )

        blink_skip = (
            state["invuln_frames"] > 0 and (int(state["invuln_frames"]) // 4) % 2 == 0
        )
        if (not state["game_over"] or state["shake"] > 4) and not blink_skip:
            p_color = NITRO_PLAYER_COLOR if boosting else player_paint
            draw_car(
                screen,
                state["player_x"] + shake_x,
                PLAYER_Y + shake_y,
                p_color,
                is_player=True,
                boosting=boosting,
                shielded=state["shield"] or god_mode,
            )

        for p in state["particles"]:
            radius = max(2, int(p["life"] / 5))
            pygame.draw.circle(
                screen,
                p["color"],
                (int(p["x"] + shake_x), int(p["y"] + shake_y)),
                radius,
            )

        for f in state["floaters"]:
            f_surf = font_float.render(f["text"], True, f["color"])
            screen.blit(f_surf, f_surf.get_rect(center=(f["x"], f["y"])))

        draw_rpm_gauge(
            screen,
            state["speed"],
            diff_cfg,
            car_cfg,
            boosting,
            state["nitro"],
            state["magnet_timer"],
            border_color,
            font_lbl,
            font_val,
        )

        pygame.draw.rect(screen, (10, 14, 24), (0, 0, WIDTH, 48))
        cheat_tag = (
            " [GOD]" if god_mode else (" [CHEAT]" if save_data["cheats_used"] else "")
        )
        mute_tag = "MUTE" if muted else "SFX"
        hud_surf = font_hud.render(
            f"PTS {state['score']}  CR {save_data['credits']}  BEST {highscore}  x{state['combo']}  {diff_name}{cheat_tag}  [{mute_tag}]",
            True,
            MAGNET_COLOR if god_mode else (248, 250, 252),
        )
        screen.blit(hud_surf, hud_surf.get_rect(center=(WIDTH // 2 + 45, 24)))

        if state["popup_timer"] > 0:
            pop_surf = font_pop.render(state["popup_text"], True, state["popup_color"])
            screen.blit(
                pop_surf,
                pop_surf.get_rect(center=(ROAD_LEFT + ROAD_WIDTH // 2, PLAYER_Y - 82)),
            )

        if not state["started"]:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((5, 8, 15, 178))
            screen.blit(overlay, (0, 0))

            card = pygame.Rect(50, HEIGHT // 2 - 196, WIDTH - 100, 392)
            pygame.draw.rect(screen, (15, 21, 36), card, border_radius=16)
            pygame.draw.rect(screen, border_color, card, width=3, border_radius=16)

            unlock_str = "OWNED" if is_unlocked else f"LOCKED ({unlock_cost} CR)"
            t1 = font_title.render("TURBO DODGE GARAGE", True, border_color)
            t2 = font_sub.render(
                f"Car ({car_idx + 1}/{len(CARS)}) [1/2]: {car_name} (~{top_mph} mph)",
                True,
                player_paint,
            )
            t3 = font_sub.render(
                f"Status: {unlock_str}   |   Credits: {save_data['credits']} CR",
                True,
                SHIELD_COLOR if is_unlocked else (250, 204, 21),
            )
            t4 = font_sub.render(
                f"Difficulty [F]: {diff_name}   |   Score x{car_cfg[5]:.2f}",
                True,
                diff_color,
            )
            t5 = font_lbl.render(
                "Cheats [C]: UNLOCKALL, CREDITS, TURBO, SHIELD, GOD",
                True,
                (148, 163, 184),
            )
            cta_text = (
                "Press ENTER or SPACE to Race"
                if is_unlocked
                else "Press ENTER to Unlock Car"
            )
            t6 = font_pop.render(cta_text, True, (250, 204, 21))

            screen.blit(t1, t1.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 142)))
            screen.blit(t2, t2.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 84)))
            screen.blit(t3, t3.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 44)))
            screen.blit(t4, t4.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 4)))
            screen.blit(t5, t5.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 54)))
            screen.blit(t6, t6.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 126)))

        if state["paused"]:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((5, 8, 15, 175))
            screen.blit(overlay, (0, 0))

            card = pygame.Rect(90, HEIGHT // 2 - 86, WIDTH - 180, 172)
            pygame.draw.rect(screen, (15, 21, 36), card, border_radius=16)
            pygame.draw.rect(screen, border_color, card, width=3, border_radius=16)

            t1 = font_title.render("PAUSED", True, border_color)
            t2 = font_sub.render("Press P to resume", True, (248, 250, 252))
            screen.blit(t1, t1.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 28)))
            screen.blit(t2, t2.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 32)))

        if state["game_over"]:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((5, 8, 15, 175))
            screen.blit(overlay, (0, 0))

            card = pygame.Rect(80, HEIGHT // 2 - 142, WIDTH - 160, 284)
            pygame.draw.rect(screen, (15, 21, 36), card, border_radius=16)
            pygame.draw.rect(screen, TRAFFIC_NORMAL, card, width=3, border_radius=16)

            t1 = font_title.render("CRASHED!", True, TRAFFIC_NORMAL)
            t2 = font_sub.render(
                f"Score: {state['score']}   +{state['run_credits']} CR   Best: {highscore}",
                True,
                (248, 250, 252),
            )
            t3 = font_sub.render("Press R to restart", True, (148, 163, 184))

            screen.blit(t1, t1.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 82)))
            if state["new_best"]:
                badge = font_lbl.render("NEW BEST!", True, (250, 204, 21))
                screen.blit(
                    badge, badge.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 42))
                )
            screen.blit(t2, t2.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 12)))
            screen.blit(t3, t3.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 72)))

        if cheat_input_open:
            bar = pygame.Rect(130, HEIGHT - 76, WIDTH - 180, 44)
            pygame.draw.rect(screen, (12, 17, 29), bar, border_radius=10)
            pygame.draw.rect(screen, MAGNET_COLOR, bar, width=2, border_radius=10)
            c_txt = font_sub.render(
                f"CHEAT: {cheat_buffer}_  (Enter/Esc)", True, MAGNET_COLOR
            )
            screen.blit(c_txt, c_txt.get_rect(center=bar.center))

        pygame.display.flip()


if __name__ == "__main__":
    main()
