import vectors
from math import pi, sqrt, cos, sin
from random import randint, uniform

BOUND = 10

class PolygonModel():
    def __init__(self, points):
        self.points = points
        self.rotation_angle = 0
        self.gravity = 0
        self.x = 0
        self.y = 0
        self.vx = 0
        self.vy = 0
        self.angular_velocity = 0

        self.prev_x = 0
        self.prev_y = 0
        self.prev_angle = 0
        self.prev_vx = 0
        self.prev_vy = 0
        self.bounced = False

    def save_state(self):
        self.prev_x = self.x
        self.prev_y = self.y
        self.prev_angle = self.rotation_angle
        self.prev_vx = self.vx
        self.prev_vy = self.vy
        self.bounced = False

    def move(self, milliseconds, thrust_vector=(0, 0), gravity_sources=[]):
        ax, ay = thrust_vector
        if len(gravity_sources) > 0:
            gx, gy = gravitational_field(gravity_sources, self.x, self.y)
            ax += gx
            ay += gy

        self.vx += ax * milliseconds / 1000
        self.vy += ay * milliseconds / 1000

        dx = self.vx * milliseconds / 1000.0
        dy = self.vy * milliseconds / 1000.0
        self.x, self.y = vectors.add((self.x, self.y), (dx, dy))

        if (self.x < -BOUND and self.vx < 0) or (self.x > BOUND and self.vx > 0):
            self.vx = -self.vx
            self.bounced = True
        if (self.y < -BOUND and self.vy < 0) or (self.y > BOUND and self.vy > 0):
            self.vy = -self.vy
            self.bounced = True

        self.rotation_angle += self.angular_velocity * milliseconds / 1000.0


class Ship(PolygonModel):
    def __init__(self):
        super().__init__([(0.5, 0), (-0.25, 0.25), (-0.25, -0.25)])


class Asteroid(PolygonModel):
    def __init__(self):
        sides = randint(5, 9)
        vs = [vectors.to_cartesian((uniform(0.5, 1.0), 2 * pi * i / sides))
              for i in range(0, sides)]
        super().__init__(vs)
        self.vx = uniform(-1, 1)
        self.vy = uniform(-1, 1)
        self.angular_velocity = uniform(-pi / 2, pi / 2)


class BlackHole(PolygonModel):
    def __init__(self, gravity):
        vs = [vectors.to_cartesian((0.5, 2 * pi * i / 20)) for i in range(0, 20)]
        super().__init__(vs)
        self.gravity = gravity


def gravitational_field(sources, x, y):
    fields = [vectors.scale(source.gravity, (source.x - x, source.y - y))
              for source in sources]
    return vectors.add(*fields)