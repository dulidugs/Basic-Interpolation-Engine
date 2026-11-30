import pygame
from math import cos, sin, sqrt, pi
from collections import deque
from asteroids_model import PolygonModel, BlackHole
from frame_controller import FrameController
from interpolation import get_draw_state
from main import to_pixels, draw_poly_at, width, height

R = 6.0
OMEGA_LIST = [1.0, 2.0, 3.0, 4.0]
HZ_LIST = [1, 2, 3, 5, 8, 10, 15, 20, 30, 60]
SLOW_LIST = [1.0, 0.5, 0.25, 0.1]
FPS_LIST = [15, 30, 60]

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
BLUE = (0, 0, 255)
RED = (255, 0, 0)


def make_body(omega):
    b = PolygonModel([(0.3, 0), (-0.2, 0.2), (-0.2, -0.2)])
    b.x = R
    b.y = 0
    b.vx = 0
    b.vy = omega * R
    b.rotation_angle = pi / 2
    b.angular_velocity = omega
    b.save_state()
    return b


def set_exact(body, phase, omega):
    body.x = R * cos(phase)
    body.y = R * sin(phase)
    body.vx = -R * omega * sin(phase)
    body.vy = R * omega * cos(phase)
    body.rotation_angle = phase + pi / 2


def radius_error(x, y):
    return abs(sqrt(x * x + y * y) - R)


def run():
    pygame.init()
    screen = pygame.display.set_mode([width, height])
    pygame.display.set_caption("Orbit test: linear (blue) vs hermite (red)")
    font = pygame.font.SysFont(None, 22)
    clock = pygame.time.Clock()

    fc = FrameController()
    hz_i, slow_i, fps_i, om_i = 2, 0, 2, 2
    fc.set_physics_hz(HZ_LIST[hz_i])
    fc.render_fps = FPS_LIST[fps_i]

    mode = "exact"
    omega = OMEGA_LIST[om_i]
    body = make_body(omega)
    bh = BlackHole(omega * omega)
    phase = 0.0

    trail_lin = deque(maxlen=120)
    trail_her = deque(maxlen=120)
    samples = deque(maxlen=30)
    max_lin = 0.0
    max_her = 0.0

    def restart():
        nonlocal body, bh, phase, max_lin, max_her
        body = make_body(omega)
        bh = BlackHole(omega * omega)
        phase = 0.0
        max_lin = 0.0
        max_her = 0.0
        trail_lin.clear()
        trail_her.clear()
        samples.clear()

    done = False
    while not done:
        clock.tick(fc.render_fps)
        frame_ms = clock.get_time()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                done = True
            if event.type == pygame.KEYDOWN:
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
                if event.key == pygame.K_o:
                    om_i = (om_i + 1) % len(OMEGA_LIST)
                    omega = OMEGA_LIST[om_i]
                    restart()
                if event.key == pygame.K_e:
                    mode = "engine" if mode == "exact" else "exact"
                    restart()
                if event.key == pygame.K_c:
                    max_lin = 0.0
                    max_her = 0.0
                    trail_lin.clear()
                    trail_her.clear()
                if event.key == pygame.K_r:
                    restart()

        fc.add_time(frame_ms)
        while fc.need_step():
            h = fc.step_ms()
            body.save_state()
            if mode == "exact":
                phase += omega * h / 1000
                set_exact(body, phase, omega)
            else:
                body.move(h, (0, 0), [bh])
            samples.append((body.x, body.y))
            fc.consume_step()

        alpha = fc.alpha()
        lx, ly, la = get_draw_state(body, alpha, "linear", fc.step_ms())
        hx, hy, ha = get_draw_state(body, alpha, "hermite", fc.step_ms())
        trail_lin.append((lx, ly))
        trail_her.append((hx, hy))

        err_lin = radius_error(lx, ly)
        err_her = radius_error(hx, hy)
        err_sam = radius_error(body.x, body.y)
        max_lin = max(max_lin, err_lin)
        max_her = max(max_her, err_her)

        theta = omega * fc.step_ms() / 1000
        pred_lin = R * (1 - cos(theta / 2))

        screen.fill(WHITE)
        cx, cy = to_pixels(0, 0)
        pygame.draw.circle(screen, GRAY, (int(cx), int(cy)), int(R * width / 20), 1)

        if len(trail_lin) > 1:
            pygame.draw.lines(screen, BLUE, False, [to_pixels(*p) for p in trail_lin], 1)
        if len(trail_her) > 1:
            pygame.draw.lines(screen, RED, False, [to_pixels(*p) for p in trail_her], 1)

        for p in samples:
            px, py = to_pixels(*p)
            pygame.draw.circle(screen, BLACK, (int(px), int(py)), 4)

        draw_poly_at(screen, body, lx, ly, la, BLUE)
        draw_poly_at(screen, body, hx, hy, ha, RED)

        lines = [
            "mode: %s  omega: %.1f  theta/step: %.2f rad" % (mode, omega, theta),
            "physics_hz: %d  render_fps: %d  slow: %.2f" % (fc.physics_hz, fc.render_fps, fc.slow_factor),
            "radius err  linear: %.3f  hermite: %.3f  sample: %.3f" % (err_lin, err_her, err_sam),
            "max err     linear: %.3f  hermite: %.3f" % (max_lin, max_her),
            "predicted linear max (exact mode): %.3f" % pred_lin,
            "Q/W hz  S slow  F fps  O omega  E mode  C clear  R reset",
        ]
        for i, text in enumerate(lines):
            screen.blit(font.render(text, True, BLACK), (5, 5 + i * 18))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    run()