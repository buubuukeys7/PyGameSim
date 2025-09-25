#!/usr/bin/env python3
import sys
import argparse
import json
import random
from typing import List
from Ball import Ball

try:
    import pygame
except Exception:
    print("Pygame is required to run this script. Install it with: pip install pygame", file=sys.stderr)
    raise

# -------------------------- Default Config --------------------------
DEFAULT_CONFIG = {
    "window": {"width": 800, "height": 600},
    "gravity": 1500.0,            # pixels per second^2
    "bounce_coefficient": 0.7,   # 0.0 - 1.0
    "num_balls": 5,
    "ball_radius_range": [8, 20],
    "colors": [
        [231, 76, 60],    # red
        [46, 204, 113],   # green
        [52, 152, 219],   # blue
        [241, 196, 15],   # yellow
        [155, 89, 182],   # purple
        [230, 126, 34],   # orange
        [26, 188, 156],   # turquoise
    ],
    "background_color": [30, 30, 30],
    "fps": 60,
    "spawn_spacing": 5
}


# -------------------------- Helpers --------------------------
def clamp(v, a, b):
    return max(a, min(b, v))

def parse_args():
    parser = argparse.ArgumentParser(description="Bouncing Balls Simulation")
    parser.add_argument("--config", type=str, help="Path to JSON config file")
    parser.add_argument("--num-balls", type=int)
    parser.add_argument("--gravity", type=float)
    parser.add_argument("--bounce", type=float)
    parser.add_argument("--width", type=int)
    parser.add_argument("--height", type=int)
    parser.add_argument("--fps", type=int)
    parser.add_argument("--seed", type=int)
    return parser.parse_args()

def load_config(path: str):
    with open(path, 'r') as f:
        return json.load(f)

def generate_balls(config: dict, width: int, seed: int = None) -> List[Ball]:
    rng = random.Random(seed)
    balls = []
    colors = [tuple(c) for c in config.get('colors', DEFAULT_CONFIG['colors'])]
    radius_min, radius_max = config.get('ball_radius_range', DEFAULT_CONFIG['ball_radius_range'])
    num = config.get('num_balls', DEFAULT_CONFIG['num_balls'])
    restitution = config.get('bounce_coefficient', DEFAULT_CONFIG['bounce_coefficient'])

    placed_positions = []
    id_counter = 1
    attempts = 0
    while len(balls) < num and attempts < num * 200:
        r = rng.randint(radius_min, radius_max)
        x = rng.randint(r, width - r)
        y = rng.randint(r + 5, r + 60)
        ok = all(abs(px - x) >= (pr + r + config.get('spawn_spacing', DEFAULT_CONFIG['spawn_spacing']))
                 for (px, pr) in placed_positions)
        if ok:
            c = rng.choice(colors)
            ball = Ball(x=float(x), y=float(y), vy=0.0, radius=r, color=c, restitution=restitution, id=id_counter)
            balls.append(ball)
            placed_positions.append((x, r))
            id_counter += 1
        attempts += 1

    while len(balls) < num:
        r = rng.randint(radius_min, radius_max)
        x = rng.randint(r, width - r)
        y = rng.randint(r + 5, r + 60)
        c = rng.choice(colors)
        ball = Ball(x=float(x), y=float(y), vy=0.0, radius=r, color=c, restitution=restitution, id=id_counter)
        balls.append(ball)
        id_counter += 1

    return balls

# -------------------------- Main Simulation --------------------------
def run_simulation(cfg: dict):
    pygame.init()
    width = cfg['window']['width']
    height = cfg['window']['height']
    fps = cfg.get('fps', DEFAULT_CONFIG['fps'])
    gravity = cfg.get('gravity', DEFAULT_CONFIG['gravity'])
    bounce = cfg.get('bounce_coefficient', DEFAULT_CONFIG['bounce_coefficient'])

    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption('Bouncing Balls Simulation - PRD Implementation')
    clock = pygame.time.Clock()

    bg_color = tuple(cfg.get('background_color', DEFAULT_CONFIG['background_color']))
    ground_y = height

    balls = generate_balls(cfg, width, seed=cfg.get('seed', None))

    paused = False
    show_info = True
    font = pygame.font.SysFont('Consolas', 16)

    running = True
    while running:
        dt_ms = clock.tick(fps)
        dt = dt_ms / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_i:
                    show_info = not show_info
                elif event.key == pygame.K_c:
                    balls.append(spawn_single_ball(cfg, width))
                elif event.key == pygame.K_r:
                    balls = generate_balls(cfg, width, seed=cfg.get('seed', None))
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, _ = event.pos
                balls.append(spawn_single_ball(cfg, width, spawn_x=mx))

        if not paused:
            for b in balls:
                b.update(dt, gravity, ground_y)

        screen.fill(bg_color)
        pygame.draw.line(screen, (200, 200, 200), (0, ground_y - 1), (width, ground_y - 1), 2)

        for b in balls:
            b.draw(screen)

        if show_info:
            info_lines = [
                f'Balls: {len(balls)}  |  Gravity: {gravity:.1f} px/s^2  |  Bounce: {bounce:.2f}  |  FPS: {fps}',
                'Space: Pause | C: spawn ball | Click: spawn at cursor | R: reset | I: toggle info | Esc: quit'
            ]
            y = 6
            for line in info_lines:
                surf = font.render(line, True, (220, 220, 220))
                screen.blit(surf, (8, y))
                y += surf.get_height() + 4

        pygame.display.flip()

    pygame.quit()

def spawn_single_ball(cfg: dict, width: int, spawn_x: int = None) -> Ball:
    rmin, rmax = cfg.get('ball_radius_range', DEFAULT_CONFIG['ball_radius_range'])
    r = random.randint(rmin, rmax)
    x = spawn_x if spawn_x else random.randint(r, width - r)
    y = r + 5
    colors = [tuple(c) for c in cfg.get('colors', DEFAULT_CONFIG['colors'])]
    c = random.choice(colors)
    restitution = cfg.get('bounce_coefficient', DEFAULT_CONFIG['bounce_coefficient'])
    return Ball(x=float(x), y=float(y), vy=0.0, radius=r, color=c, restitution=restitution)

def merge_config(base: dict, override: dict) -> dict:
    merged = dict(base)
    for k, v in override.items():
        if isinstance(v, dict) and k in merged and isinstance(merged[k], dict):
            merged[k] = dict(merged[k])
            merged[k].update(v)
        else:
            merged[k] = v
    return merged

def main():
    args = parse_args()
    cfg = dict(DEFAULT_CONFIG)
    cfg['window'] = dict(DEFAULT_CONFIG['window'])

    if args.config:
        try:
            file_cfg = load_config(args.config)
            cfg = merge_config(cfg, file_cfg)
        except Exception as e:
            print(f"Failed to load config {args.config}: {e}", file=sys.stderr)
            sys.exit(1)

    if args.width: cfg['window']['width'] = args.width
    if args.height: cfg['window']['height'] = args.height
    if args.gravity is not None: cfg['gravity'] = args.gravity
    if args.bounce is not None: cfg['bounce_coefficient'] = clamp(args.bounce, 0.0, 1.0)
    if args.num_balls is not None: cfg['num_balls'] = args.num_balls
    if args.fps is not None: cfg['fps'] = args.fps
    if args.seed is not None: cfg['seed'] = args.seed

    run_simulation(cfg)

if __name__ == '__main__':
    main()
