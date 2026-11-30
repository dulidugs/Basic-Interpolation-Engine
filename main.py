import pygame
from math import pi, cos, sin
from random import randint
import vectors
from asteroids_model import Ship, Asteroid, BlackHole
from frame_controller import FrameController
from interpolation import get_draw_state

width, height = 800, 800
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 160, 0)
LIGHT_GRAY = (240, 240, 240)

HZ_LIST = [1, 2, 3, 5, 8, 10, 15, 20, 30, 60]
FPS_LIST = [15, 30, 60]
SLOW_LIST = [1.0, 0.5, 0.25, 0.1]


def to_pixels(x, y):
    return (width / 2 + width * x / 20, height / 2 - height * y / 20)


def draw_poly_at(screen, model, x, y, angle, color=BLACK, fill=False):
    rotated = [vectors.rotate2d(angle, v) for v in model.points]
    points = [to_pixels(*vectors.add((x, y), v)) for v in rotated]
    if fill:
        pygame.draw.polygon(screen, color, points, 0)
    else:
        pygame.draw.lines(screen, color, True, points, 2)


def main():
    pygame.init()
    screen = pygame.display.set_mode([width, height])
    pygame.display.set_caption("Slow motion interpolation")
    font = pygame.font.SysFont(None, 20)
    clock = pygame.time.Clock()

    ship = Ship()
    ship.x, ship.y = 6, 3
    black_hole = BlackHole(0.1)
    black_holes = [black_hole]
    asteroids = [Asteroid() for _ in range(10)]
    for ast in asteroids:
        ast.x = randint(-9, 9)
        ast.y = randint(-9, 9)
    everything = asteroids + [ship, black_hole]

    fc = FrameController()
    mode = "linear"       # none / linear / hermite
    naive = False
    hz_i, slow_i, fps_i = 3, 0, 1
    thrust = 2

    done = False
    while not done:
        clock.tick(fc.render_fps)
        frame_ms = clock.get_time()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                done = True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: mode = "none"
                if event.key == pygame.K_2: mode = "linear"
                if event.key == pygame.K_3: mode = "hermite"
                if event.key == pygame.K_n: naive = not naive
                if event.key == pygame.K_q:
                    hz_i = max(0, hz_i - 1)
                    fc.set_physics_hz(HZ_LIST[hz_i])
                if event.key == pygame.K_w:
                    hz_i = min(len(HZ_LIST) - 1, hz_i + 1)
                    fc.set_physics_hz(HZ_LIST[hz_i])
                if event.key == pygame.K_s:
                    slow_i = (slow_i + 1) % len(SLOW_LIST)
                    fc.slow_factor = SLOW_LIST[slow_i]
                if event.key == pygame.K_f:
                    fps_i = (fps_i + 1) % len(FPS_LIST)
                    fc.render_fps = FPS_LIST[fps_i]
                if event.key == pygame.K_UP:
                    pass

        keys = pygame.key.get_pressed()

        def update_once(ms):
            for obj in everything:
                obj.save_state()
            if keys[pygame.K_LEFT]:
                ship.rotation_angle += ms * (2 * pi / 1000)
            if keys[pygame.K_RIGHT]:
                ship.rotation_angle -= ms * (2 * pi / 1000)
            thrust_vec = (0, 0)
            if keys[pygame.K_UP]:
                thrust_vec = vectors.to_cartesian((thrust, ship.rotation_angle))
            elif keys[pygame.K_DOWN]:
                thrust_vec = vectors.to_cartesian((-thrust, ship.rotation_angle))
            for ast in asteroids:
                ast.move(ms, (0, 0), black_holes)
            ship.move(ms, thrust_vec, black_holes)

        if naive:
            update_once(frame_ms * fc.slow_factor)
            alpha = 1.0
            draw_mode = "none"
        else:
            fc.add_time(frame_ms)
            while fc.need_step():
                update_once(fc.step_ms())
                fc.consume_step()
            alpha = fc.alpha()
            draw_mode = mode

        screen.fill(WHITE)
        for obj in everything:
            x, y, a = get_draw_state(obj, alpha, draw_mode, fc.step_ms())
            if obj is black_hole:
                draw_poly_at(screen, obj, x, y, a, BLACK, fill=True)
            elif obj is ship:
                draw_poly_at(screen, obj, x, y, a, BLACK)
            else:
                draw_poly_at(screen, obj, x, y, a, GREEN)


        lines = [
            "mode: %s   naive: %s" % (mode, naive),
            "physics_hz: %d   render_fps: %d   slow: %.2f" % (fc.physics_hz, fc.render_fps, fc.slow_factor),
            "alpha: %.2f" % alpha,
            "1/2/3 mode  N naive  Q/W hz  S slow  F fps",
        ]
        for i, text in enumerate(lines):
            screen.blit(font.render(text, True, BLACK), (5, 5 + i * 16))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()