def lerp(a, b, t):
    return a + (b - a) * t


def hermite(p0, p1, v0, v1, h_sec, t):
    t2 = t * t
    t3 = t2 * t
    h00 = 2 * t3 - 3 * t2 + 1
    h10 = t3 - 2 * t2 + t
    h01 = -2 * t3 + 3 * t2
    h11 = t3 - t2
    return h00 * p0 + h10 * h_sec * v0 + h01 * p1 + h11 * h_sec * v1


def get_draw_state(obj, alpha, mode, step_ms):
    if mode == "none":
        return obj.x, obj.y, obj.rotation_angle

    angle = lerp(obj.prev_angle, obj.rotation_angle, alpha)

    if mode == "linear" or obj.bounced:
        x = lerp(obj.prev_x, obj.x, alpha)
        y = lerp(obj.prev_y, obj.y, alpha)
        return x, y, angle

    h_sec = step_ms / 1000
    x = hermite(obj.prev_x, obj.x, obj.prev_vx, obj.vx, h_sec, alpha)
    y = hermite(obj.prev_y, obj.y, obj.prev_vy, obj.vy, h_sec, alpha)
    return x, y, angle